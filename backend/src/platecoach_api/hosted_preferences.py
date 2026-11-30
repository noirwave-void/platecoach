"""Hosted composition using the existing restricted connection pools and catalogue repository."""
import os
from .auth import VerifiedIdentity
from .db_context import recommendation_transaction
from .persistent import Repository
from .postgres_preferences import PostgresPreferences
from .preferences import PreferenceService


def create_preference_service(pools):
    with pools['preferences'].connection() as connection:
        with connection.transaction():
            connection.execute('set local role platecoach_preference_runtime')
            row=connection.execute("""select c.relrowsecurity,c.relforcerowsecurity
                from pg_class c join pg_namespace n on n.oid=c.relnamespace
                where n.nspname='platecoach_private' and c.relname='individual_preference_state'""").fetchone()
            if row!=(True,True):
                raise ValueError('Preference storage requires the reviewed RLS migration.')
    def provider(subject,request):
        with pools['recommendation'].connection() as connection:
            with recommendation_transaction(connection,VerifiedIdentity(subject)):
                candidates,context,_=Repository(connection,subject).preference_inputs(request)
                return candidates,context
    repository=PostgresPreferences(pools['preferences'].connection)
    return PreferenceService(provider,repository,mode=os.environ.get('PLATECOACH_PREFERENCE_MODE','disabled'))
