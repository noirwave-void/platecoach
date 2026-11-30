"""Durable owner-scoped repository with row locks and transaction-local JWT claims."""
from contextlib import contextmanager
from dataclasses import asdict
from threading import local
from uuid import UUID

from psycopg.types.json import Jsonb
from .auth import VerifiedIdentity
from .db_context import recommendation_transaction
from .preferences import IndividualState,Grant


class PostgresPreferences:
    def __init__(self, connection_factory):
        self.connection_factory=connection_factory
        self.context=local()

    @contextmanager
    def transaction(self,subject):
        subject=str(UUID(str(subject)))
        existing=getattr(self.context,'active',None)
        if existing:
            if existing['subject']!=subject:
                raise PermissionError('cross-owner nested transaction')
            yield
            return
        with self.connection_factory() as connection:
            # Credentials must never be a privileged session user.
            role=connection.execute("""select
                exists(select 1 from pg_roles where (rolsuper or rolbypassrls)
                       and pg_has_role(session_user,oid,'MEMBER')),
                exists(select 1 from pg_class c join pg_namespace n on n.oid=c.relnamespace
                       where n.nspname='platecoach_private' and c.relname='individual_preference_state'
                       and pg_has_role(session_user,c.relowner,'MEMBER'))
                """).fetchone()
            connection.rollback()
            if any(role):
                raise PermissionError('restricted preference database credentials required')
            with recommendation_transaction(connection,VerifiedIdentity(UUID(subject))):
                connection.execute('set local role platecoach_preference_runtime')
                connection.execute(
                    'insert into platecoach_private.individual_preference_state(user_id) values(%s) on conflict do nothing',
                    (subject,))
                record=connection.execute(
                    'select state,consent from platecoach_private.individual_preference_state where user_id=%s for update',
                    (subject,)).fetchone()
                if record is None:
                    raise PermissionError('owner state unavailable')
                active={'subject':subject,'state':IndividualState(**record[0]),'consent':record[1],
                        'generation_increment':0,'delete':False}
                self.context.active=active
                try:
                    yield
                    if active['delete']:
                        connection.execute('delete from platecoach_private.individual_preference_state where user_id=%s',(subject,))
                    else:
                        connection.execute(
                            'update platecoach_private.individual_preference_state set state=%s,consent=%s,reset_generation=reset_generation+%s,updated_at=now() where user_id=%s',
                            (Jsonb(asdict(active['state'])),Jsonb(active['consent']),active['generation_increment'],subject))
                finally:
                    self.context.active=None

    def active(self,subject):
        active=getattr(self.context,'active',None)
        if active is None or active['subject']!=str(subject):
            raise PermissionError('owner transaction required')
        return active

    def get(self,subject):
        return self.active(subject)['state']

    def reset(self,subject):
        active=self.active(subject)
        active['state']=IndividualState()
        active['generation_increment']+=1

    def read_grant(self,subject):
        with self.transaction(subject):
            consent=self.active(subject)['consent']
            return Grant(**consent) if consent else None

    def set_grant(self,subject,grant):
        """Operator path only. Never expose consent authorization through a user body."""
        with self.transaction(subject):
            self.active(subject)['consent']=asdict(grant)

    def withdraw(self,subject):
        with self.transaction(subject):
            active=self.active(subject)
            active['consent']=None
            self.reset(subject)

    def delete(self,subject):
        with self.transaction(subject):
            self.active(subject)['delete']=True
