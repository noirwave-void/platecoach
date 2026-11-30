-- ML-12 forward-only draft. DB workstream must reconcile before hosted execution.
-- Existing explicit dietary preferences and catalogue impression FKs remain authoritative.
create schema if not exists platecoach_private;
do $$
begin
  if not exists(select 1 from pg_roles where rolname='platecoach_preference_runtime') then
    create role platecoach_preference_runtime nologin nosuperuser nobypassrls noinherit nocreaterole nocreatedb noreplication;
  end if;
  if exists(select 1 from pg_roles where rolname='platecoach_preference_runtime'
     and (rolsuper or rolbypassrls or rolinherit or rolcreaterole or rolcreatedb or rolreplication or rolcanlogin))
     or exists(select 1 from pg_auth_members where member='platecoach_preference_runtime'::regrole) then
    raise exception 'Unsafe preference runtime role';
  end if;
end $$;
create table platecoach_private.individual_preference_state (
  user_id uuid primary key references public.profiles(user_id) on delete cascade,
  state jsonb not null default '{"version":0,"events":[],"presentations":{},"model":null}',
  consent jsonb,
  reset_generation bigint not null default 0,
  updated_at timestamptz not null default now(),
  check (jsonb_typeof(state)='object'),
  check (state ?& array['version','events','presentations']),
  check ((state->>'version')::bigint >= 0),
  check (jsonb_typeof(state->'events')='array'),
  check (jsonb_typeof(state->'presentations')='object')
);
alter table platecoach_private.individual_preference_state enable row level security;
alter table platecoach_private.individual_preference_state force row level security;
revoke all on platecoach_private.individual_preference_state from public, authenticated;
grant usage on schema platecoach_private to platecoach_preference_runtime;
grant select,insert,update,delete on platecoach_private.individual_preference_state to platecoach_preference_runtime;
create policy individual_preference_owner on platecoach_private.individual_preference_state
  to platecoach_preference_runtime
  using(user_id = (current_setting('request.jwt.claims',true)::jsonb->>'sub')::uuid)
  with check(user_id = (current_setting('request.jwt.claims',true)::jsonb->>'sub')::uuid);
comment on table platecoach_private.individual_preference_state is
  'Individual-only pairwise model, immutable exposure/feedback snapshots, frozen evaluation and consent. No pooled training. Private backend role only.';
