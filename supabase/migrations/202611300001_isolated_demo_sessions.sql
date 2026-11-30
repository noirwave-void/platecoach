-- Additive prototype storage only. Does not alter the reviewed migrations,
-- genuine Auth users, application records, catalogue rows or publication state.
-- Apply with owner authorization after checking the existing deployed baseline.
do $$ begin
  if to_regclass('public.serving_foods') is null or to_regclass('public.serving_catalog_releases') is null
     or to_regrole('platecoach_nutrition_writer') is null then
    raise exception 'Complete deployed PlateCoach baseline required before demo storage';
  end if;
  if exists(select 1 from pg_roles where rolname='platecoach_demo_runtime')
     or exists(select 1 from pg_namespace where nspname='platecoach_demo') then
    raise exception 'Demo storage already exists; reconcile migration tracking instead of reapplying';
  end if;
end $$;
create role platecoach_demo_runtime nologin nosuperuser nocreatedb nocreaterole noinherit nobypassrls noreplication;
create schema platecoach_demo;
revoke all on schema platecoach_demo from public,anon,authenticated,service_role;
grant usage on schema platecoach_demo to platecoach_demo_runtime;
create table platecoach_demo.sessions (
  session_hash text primary key check(session_hash ~ '^[a-f0-9]{64}$'),
  payload jsonb not null check(jsonb_typeof(payload)='object' and octet_length(payload::text)<=4000000),
  updated_at timestamptz not null default now(),
  expires_at timestamptz not null default now()+interval '7 days'
);
create index demo_sessions_expiry_idx on platecoach_demo.sessions(expires_at);
alter table platecoach_demo.sessions enable row level security;
alter table platecoach_demo.sessions force row level security;
revoke all on platecoach_demo.sessions from public,anon,authenticated,service_role;
grant select,insert,update,delete on platecoach_demo.sessions to platecoach_demo_runtime;
create policy isolated_demo_session on platecoach_demo.sessions to platecoach_demo_runtime
  using(session_hash=current_setting('platecoach.demo_session',true))
  with check(session_hash=current_setting('platecoach.demo_session',true));
-- Read-only access to the existing rights-approved published catalogue only.
grant usage on schema public to platecoach_demo_runtime;
grant select on public.food_catalog_sources,public.serving_catalog_releases,public.serving_foods to platecoach_demo_runtime;
create policy demo_source_read on public.food_catalog_sources for select to platecoach_demo_runtime using(rights_status='approved');
create policy demo_release_read on public.serving_catalog_releases for select to platecoach_demo_runtime using(
  status='published' and not exists(select 1 from jsonb_array_elements(manifest->'sources') s
    where not exists(select 1 from public.food_catalog_sources r where r.source_key=s->>'source_key' and r.rights_status='approved')));
create policy demo_food_read on public.serving_foods for select to platecoach_demo_runtime using(
  exists(select 1 from public.serving_catalog_releases r where r.id=release_id and r.status='published'
    and exists(select 1 from jsonb_array_elements(r.manifest->'sources') s where s->>'source_key'=serving_foods.source_key))
  and exists(select 1 from public.food_catalog_sources r where r.source_key=serving_foods.source_key and r.rights_status='approved'));
comment on table platecoach_demo.sessions is 'Isolated synthetic presentation state, seven-day access expiry. No real Auth-user rows, genuine application data or shared ML training. Not exposed through PostgREST.';
