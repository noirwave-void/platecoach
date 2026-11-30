-- Forward-only security and domain foundation.
-- Apply only after the local/remote migration history and current schema are reconciled.
-- This migration defines no passwords, uploads no data, and must be tested locally first.

do $preflight$
declare
  required_name text;
begin
  foreach required_name in array array[
    'public.profiles', 'public.user_food', 'public.meals', 'public.weight_logs',
    'public.workout_sessions', 'public.workout_exercises', 'public.workout_sets',
    'public.food_catalog_sources', 'public.food_catalog_versions', 'public.catalog_foods',
    'public.catalog_food_nutrients', 'public.catalog_food_portions', 'public.catalog_recipes',
    'public.catalog_recipe_ingredients', 'auth.users'
  ] loop
    if to_regclass(required_name) is null then
      raise exception 'Required prior Supabase relation % is missing; reconcile migration history before continuing.', required_name;
    end if;
  end loop;
  if not exists (select 1 from pg_roles where rolname = 'authenticated')
     or not exists (select 1 from pg_roles where rolname = 'anon')
     or not exists (select 1 from pg_roles where rolname = 'service_role') then
    raise exception 'Expected Supabase API roles are missing; this migration is for a Supabase PostgreSQL project.';
  end if;
end
$preflight$;

-- Private, invoker-only timezone validation used by row constraints.
create schema if not exists platecoach_private;
revoke all on schema platecoach_private from public, anon, service_role;
grant usage on schema platecoach_private to authenticated;

create or replace function platecoach_private.is_valid_iana_timezone(zone_name text)
returns boolean
language sql
stable
parallel safe
security invoker
set search_path = ''
as $function$
  select zone_name in ('UTC', 'GMT')
    or (position('/' in zone_name) > 0 and exists (
      select 1 from pg_catalog.pg_timezone_names tz where tz.name = zone_name
    ))
$function$;
revoke all on function platecoach_private.is_valid_iana_timezone(text) from public, anon, service_role;
grant execute on function platecoach_private.is_valid_iana_timezone(text) to authenticated;

-- Approved adult eligibility without collecting date of birth.
alter table public.profiles
  add column adult_eligibility_attested_at timestamptz,
  add column adult_eligibility_attestation_version text,
  add column time_zone text,
  add constraint profiles_age_18_plus check (
    age >= 18
    and adult_eligibility_attested_at is not null
    and nullif(btrim(adult_eligibility_attestation_version), '') is not null
  );
alter table public.profiles
  add constraint profiles_timezone_iana_ck
  check (time_zone is null or platecoach_private.is_valid_iana_timezone(time_zone)) not valid;
comment on column public.profiles.adult_eligibility_attested_at is
  'Timestamp of the user 18+ self-attestation; no date of birth is collected. This is an eligibility gate, not identity verification.';
comment on column public.profiles.adult_eligibility_attestation_version is
  'Version of the displayed eligibility attestation accepted by the user.';
comment on column public.profiles.time_zone is
  'User-selected IANA timezone preference; historical meal and target dates retain their own timezone snapshots.';

-- Composite keys let child rows prove that the referenced parent belongs to the same user.
-- Every user-owned record must also have a profile that passed the 18+ self-attestation gate.
-- This stores no birth date and causes legacy rows without a qualifying profile to fail closed.
alter table public.user_food
  add constraint user_food_profile_owner_fkey foreign key (user_id)
  references public.profiles (user_id) on delete cascade;
alter table public.meals
  add constraint meals_profile_owner_fkey foreign key (user_id)
  references public.profiles (user_id) on delete cascade;
alter table public.weight_logs
  add constraint weight_logs_profile_owner_fkey foreign key (user_id)
  references public.profiles (user_id) on delete cascade;
alter table public.workout_sessions
  add constraint workout_sessions_profile_owner_fkey foreign key (user_id)
  references public.profiles (user_id) on delete cascade;
alter table public.workout_exercises
  add constraint workout_exercises_profile_owner_fkey foreign key (user_id)
  references public.profiles (user_id) on delete cascade;
alter table public.workout_sets
  add constraint workout_sets_profile_owner_fkey foreign key (user_id)
  references public.profiles (user_id) on delete cascade;

alter table public.workout_sessions
  add constraint workout_sessions_id_user_id_key unique (id, user_id);
alter table public.workout_exercises
  add constraint workout_exercises_id_user_id_key unique (id, user_id);
alter table public.workout_exercises
  drop constraint if exists workout_exercises_session_id_fkey;
alter table public.workout_exercises
  add constraint workout_exercises_session_owner_fkey
  foreign key (session_id, user_id)
  references public.workout_sessions (id, user_id) on delete cascade;
alter table public.workout_sets
  drop constraint if exists workout_sets_exercise_id_fkey;
alter table public.workout_sets
  add constraint workout_sets_exercise_owner_fkey
  foreign key (exercise_id, user_id)
  references public.workout_exercises (id, user_id) on delete cascade;

-- Additional composite keys support ownership-safe normalized meal item references.
alter table public.user_food
  add constraint user_food_id_user_id_key unique (id, user_id);
alter table public.catalog_foods
  add constraint catalog_foods_id_version_id_key unique (id, version_id);
alter table public.meals
  add constraint meals_id_user_id_key unique (id, user_id);

-- Goal target history is append-only from application roles. effective_from is an instant;
-- the next version for a user supersedes it. No DOB is collected or stored here.
create table public.user_goal_versions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  effective_from timestamptz not null,
  effective_time_zone text not null,
  effective_local_date date not null,
  goal_id text not null check (goal_id in ('loss', 'maintenance', 'gain')),
  formula_version text not null,
  bmr_kcal numeric(9,2) not null check (bmr_kcal > 0),
  tdee_kcal numeric(9,2) not null check (tdee_kcal > 0),
  calorie_target_kcal numeric(9,2) not null check (calorie_target_kcal > 0),
  protein_target_g numeric(9,2) not null check (protein_target_g >= 0),
  carbohydrate_target_g numeric(9,2) not null check (carbohydrate_target_g >= 0),
  fat_target_g numeric(9,2) not null check (fat_target_g >= 0),
  created_at timestamptz not null default now(),
  constraint user_goal_versions_user_effective_key unique (user_id, effective_from),
  constraint user_goal_versions_id_user_key unique (id, user_id),
  constraint user_goal_versions_timezone_ck
    check (platecoach_private.is_valid_iana_timezone(effective_time_zone)),
  constraint user_goal_versions_local_date_ck
    check ((effective_from at time zone effective_time_zone)::date = effective_local_date),
  constraint user_goal_versions_profile_owner_fkey
    foreign key (user_id) references public.profiles (user_id) on delete cascade
);
comment on table public.user_goal_versions is
  'Immutable server-calculated targets; each version is effective from its UTC instant until the next version for that user. Calculation inputs containing body weight are stored separately.';

create table public.goal_calculation_inputs (
  id uuid primary key default gen_random_uuid(),
  target_version_id uuid not null,
  user_id uuid not null references auth.users(id) on delete cascade,
  age_at_calculation integer not null check (age_at_calculation >= 18),
  sex text not null check (sex in ('male', 'female')),
  height_cm numeric(6,2) not null check (height_cm > 0),
  weight_kg numeric(6,2) not null check (weight_kg > 0),
  activity_factor numeric(4,3) not null check (activity_factor in (1.200, 1.375, 1.550, 1.725, 1.900)),
  goal_id text not null check (goal_id in ('loss', 'maintenance', 'gain')),
  formula_version text not null,
  recorded_at timestamptz not null default now(),
  constraint goal_calculation_inputs_target_owner_fkey
    foreign key (target_version_id, user_id)
    references public.user_goal_versions (id, user_id) on delete cascade,
  constraint goal_calculation_inputs_target_key unique (target_version_id),
  constraint goal_calculation_inputs_profile_owner_fkey
    foreign key (user_id) references public.profiles (user_id) on delete cascade
);
comment on table public.goal_calculation_inputs is
  'Sensitive target-calculation inputs. Not granted to the recommendation runtime role.';

-- Preserve a meal's explicitly entered local date. Never derive it from database current_date.
alter table public.meals rename column meal_date to local_meal_date;
alter table public.meals alter column local_meal_date drop default;
alter table public.meals add column event_at timestamptz;
alter table public.meals add column time_zone text;
alter table public.meals add column event_offset_seconds integer;
alter table public.meals
  add constraint meals_timezone_iana_ck
  check (time_zone is not null and platecoach_private.is_valid_iana_timezone(time_zone)) not valid;
alter table public.meals
  add constraint meals_event_time_ck
  check (
    (event_at is null and event_offset_seconds is null)
    or (
      event_at is not null
      and event_offset_seconds between -43200 and 50400
      and (event_at at time zone time_zone)::date = local_meal_date
      and extract(epoch from ((event_at at time zone time_zone) - (event_at at time zone 'UTC')))::integer = event_offset_seconds
    )
  ) not valid;
comment on column public.meals.local_meal_date is
  'User-resolved local date for this meal; do not rebucket from current profile timezone.';
comment on column public.meals.event_at is
  'Optional event instant stored as timestamptz (UTC semantics); NULL when the user supplied only a date.';

create table public.meal_items (
  id uuid primary key default gen_random_uuid(),
  meal_id uuid not null,
  user_id uuid not null references auth.users(id) on delete cascade,
  position integer not null check (position >= 0),
  catalog_food_id uuid,
  catalog_version_id uuid,
  custom_food_id uuid,
  food_name_snapshot text not null,
  quantity numeric(10,3) not null check (quantity > 0),
  quantity_unit text not null check (length(btrim(quantity_unit)) > 0),
  gram_weight numeric(10,3) check (gram_weight is null or gram_weight > 0),
  nutrient_basis text not null,
  calories_kcal numeric(10,3) not null check (calories_kcal >= 0),
  protein_g numeric(10,3) not null check (protein_g >= 0),
  carbohydrate_g numeric(10,3) not null check (carbohydrate_g >= 0),
  fat_g numeric(10,3) not null check (fat_g >= 0),
  created_at timestamptz not null default now(),
  constraint meal_items_meal_position_key unique (meal_id, position),
  constraint meal_items_meal_owner_fkey
    foreign key (meal_id, user_id) references public.meals (id, user_id) on delete cascade,
  constraint meal_items_profile_owner_fkey
    foreign key (user_id) references public.profiles (user_id) on delete cascade,
  constraint meal_items_custom_food_owner_fkey
    foreign key (custom_food_id, user_id) references public.user_food (id, user_id)
    on delete set null (custom_food_id),
  constraint meal_items_catalog_version_fkey
    foreign key (catalog_food_id, catalog_version_id)
    references public.catalog_foods (id, version_id) on delete restrict,
  constraint meal_items_one_food_source_ck check (
    (catalog_food_id is not null and catalog_version_id is not null and custom_food_id is null)
    or (catalog_food_id is null and catalog_version_id is null and custom_food_id is not null)
    or (catalog_food_id is null and catalog_version_id is null and custom_food_id is null)
  )
);
comment on table public.meal_items is
  'Normalized user meal items with server-calculated nutrient snapshots and source/version provenance. Direct browser writes are revoked; writes require the scoped FastAPI nutrition service.';
comment on column public.meals.items is
  'Legacy JSON payload retained for data preservation only. It is not authoritative; new nutrition totals and recommendation context must use meal_items.';

-- Date-only weight logs retain their local date and the IANA zone used when entered.
alter table public.weight_logs add column time_zone text;
alter table public.weight_logs
  add constraint weight_logs_timezone_iana_ck
  check (time_zone is not null and platecoach_private.is_valid_iana_timezone(time_zone)) not valid;
comment on column public.weight_logs.logged_date is
  'User-entered local calendar date; do not derive from UTC or a subsequently changed profile timezone.';

-- Workout time is optional when only a date is known. Remove the synthetic now() event default.
alter table public.workout_sessions alter column performed_at drop default;
alter table public.workout_sessions alter column performed_at drop not null;
alter table public.workout_sessions add column local_workout_date date;
alter table public.workout_sessions add column time_zone text;
alter table public.workout_sessions add column event_offset_seconds integer;
alter table public.workout_sessions
  add constraint workout_sessions_event_representation_ck
  check (
    (performed_at is null and local_workout_date is not null and time_zone is null and event_offset_seconds is null)
    or (
      performed_at is not null
      and time_zone is not null
      and platecoach_private.is_valid_iana_timezone(time_zone)
      and event_offset_seconds between -43200 and 50400
      and extract(epoch from ((performed_at at time zone time_zone) - (performed_at at time zone 'UTC')))::integer = event_offset_seconds
      and local_workout_date = (performed_at at time zone time_zone)::date
    )
  ) not valid;

create index user_goal_versions_user_effective_idx
  on public.user_goal_versions (user_id, effective_from desc);
create index meal_items_user_meal_idx on public.meal_items (user_id, meal_id);
create index meals_user_local_date_idx on public.meals (user_id, local_meal_date desc);

-- Keep the existing authenticated owner policy and add ownership-scoped SELECT for the
-- recommender only on nutrition context. Calculation-input, weight and workout tables are excluded.
alter table public.user_goal_versions enable row level security;
alter table public.goal_calculation_inputs enable row level security;
alter table public.meal_items enable row level security;

create policy user_goal_versions_owner_all on public.user_goal_versions
  for all to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy goal_calculation_inputs_owner_all on public.goal_calculation_inputs
  for all to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy meal_items_owner_all on public.meal_items
  for all to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- Create/restrict service roles with no passwords. Passwords, if later needed, must be
-- provisioned out-of-band after local security tests; never place them in migrations.

-- PG17 grants ADMIN membership back to a non-superuser role creator. Only the
-- private schema owner may administer these roles; no automatic inheritance,
-- untrusted incoming members, or extra runtime parent roles are permitted.
create function platecoach_private.is_runtime_admin_edge(parent oid, member_oid oid, grantor_oid oid, inherits boolean)
returns boolean language sql stable security invoker set search_path=pg_catalog as $$
  select not inherits
    and member_oid=(select nspowner from pg_namespace where nspname='platecoach_private')
    and exists(select 1 from pg_roles where oid=member_oid and rolcreaterole)
    and grantor_oid in (member_oid,10)
    and exists(select 1 from pg_roles where oid=parent and rolname in (
      'platecoach_nutrition_writer','platecoach_recommendation_reader','platecoach_catalog_ingest',
      'platecoach_catalog_ingest_login','platecoach_catalog_publisher'))
    and exists(select 1 from pg_auth_members a where a.roleid=parent and a.member=member_oid
      and a.admin_option and not a.inherit_option and a.grantor in (member_oid,10))
$$;
revoke all on function platecoach_private.is_runtime_admin_edge(oid,oid,oid,boolean) from public,anon,authenticated,service_role;

do $roles$
declare
  role_name text;
  role_oid oid;
  ingest_group_oid oid;
  ingest_login_oid oid;
begin
  foreach role_name in array array[
    'platecoach_nutrition_writer', 'platecoach_recommendation_reader'
  ] loop
    select oid into role_oid from pg_roles where rolname = role_name;
    if role_oid is null then
      execute format('create role %I login nosuperuser nocreatedb nocreaterole noinherit nobypassrls noreplication connection limit 5', role_name);
      select oid into role_oid from pg_roles where rolname = role_name;
    else
      if exists (select 1 from pg_authid where oid = role_oid and rolpassword is not null) then
        raise exception 'Role % already has a password; investigate it out-of-band before changing role flags.', role_name;
      end if;
      if exists (select 1 from pg_auth_members m where (member = role_oid or roleid = role_oid)
        and not platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option)) then
        raise exception 'Role % has a role-membership edge; remove/review it out-of-band before continuing.', role_name;
      end if;
      if exists (select 1 from pg_class where relowner = role_oid)
         or exists (select 1 from pg_proc where proowner = role_oid)
         or exists (select 1 from pg_namespace where nspowner = role_oid) then
        raise exception 'Role % owns database objects; ownership must be reviewed before continuing.', role_name;
      end if;
      -- Validate existing attributes below; never normalize an unexpected role.
      -- Non-superuser PG17 administrators cannot ALTER the SUPERUSER attribute,
      -- including redundantly specifying NOSUPERUSER on an already safe role.
    end if;
    if exists (
      select 1 from pg_roles
      where oid = role_oid and (not rolcanlogin or rolconnlimit<>5 or rolsuper or rolcreatedb or rolcreaterole or rolinherit or rolbypassrls or rolreplication)
    ) then
      raise exception 'Role % has unsafe attributes.', role_name;
    end if;
    if exists (select 1 from pg_auth_members m where (member = role_oid or roleid = role_oid)
      and not platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option)) then
      raise exception 'Role % has a role-membership edge.', role_name;
    end if;
  end loop;

  select oid into ingest_group_oid from pg_roles where rolname = 'platecoach_catalog_ingest';
  if ingest_group_oid is null then
    execute 'create role platecoach_catalog_ingest nologin nosuperuser nocreatedb nocreaterole noinherit nobypassrls noreplication';
    select oid into ingest_group_oid from pg_roles where rolname = 'platecoach_catalog_ingest';
  end if;
  if exists (
    select 1 from pg_roles where oid = ingest_group_oid
      and (rolcanlogin or rolsuper or rolcreatedb or rolcreaterole or rolinherit or rolbypassrls or rolreplication)
  ) then
    raise exception 'platecoach_catalog_ingest must remain a non-login, non-inheriting, non-privileged group role.';
  end if;
  if exists (select 1 from pg_class where relowner = ingest_group_oid)
     or exists (select 1 from pg_proc where proowner = ingest_group_oid)
     or exists (select 1 from pg_namespace where nspowner = ingest_group_oid) then
    raise exception 'platecoach_catalog_ingest owns database objects; review ownership before continuing.';
  end if;

  select oid into ingest_login_oid from pg_roles where rolname = 'platecoach_catalog_ingest_login';
  if ingest_login_oid is null then
    execute 'create role platecoach_catalog_ingest_login login nosuperuser nocreatedb nocreaterole noinherit nobypassrls noreplication connection limit 2';
    select oid into ingest_login_oid from pg_roles where rolname = 'platecoach_catalog_ingest_login';
  else
    if exists (select 1 from pg_authid where oid = ingest_login_oid and rolpassword is not null) then
      raise exception 'platecoach_catalog_ingest_login already has a password; review it out-of-band before continuing.';
    end if;
    if exists (select 1 from pg_class where relowner = ingest_login_oid)
       or exists (select 1 from pg_proc where proowner = ingest_login_oid)
       or exists (select 1 from pg_namespace where nspowner = ingest_login_oid) then
      raise exception 'platecoach_catalog_ingest_login owns database objects; review ownership before continuing.';
    end if;
    -- Existing roles must already satisfy the exact safe attributes below.
  end if;
  if exists (
    select 1 from pg_roles where oid = ingest_login_oid
      and (not rolcanlogin or rolconnlimit<>2 or rolsuper or rolcreatedb or rolcreaterole or rolinherit or rolbypassrls or rolreplication)
  ) then
    raise exception 'platecoach_catalog_ingest_login has unsafe role attributes.';
  end if;
  if exists (
    select 1 from pg_auth_members m
    where ((m.member = ingest_group_oid and m.roleid <> ingest_login_oid)
       or (m.roleid = ingest_group_oid and m.member <> ingest_login_oid)
       or (m.member = ingest_login_oid and m.roleid <> ingest_group_oid)
       or m.roleid = ingest_login_oid)
      and not platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option)
  ) then
    raise exception 'Catalogue ingestion login/group has an unexpected membership edge.';
  end if;
  if not exists (select 1 from pg_auth_members where roleid = ingest_group_oid and member = ingest_login_oid) then
    execute 'grant platecoach_catalog_ingest to platecoach_catalog_ingest_login';
  end if;
end
$roles$;

-- Target snapshots and their sensitive calculation inputs are append-only. New values
-- must be represented by an effective-dated insert; account deletion still cascades.
-- Remove stale direct grants before re-applying the exact service allowlists.
revoke all on all tables in schema public from platecoach_nutrition_writer;
revoke all on all tables in schema public from platecoach_recommendation_reader;
revoke all on all tables in schema public from platecoach_catalog_ingest;
revoke all on all tables in schema public from platecoach_catalog_ingest_login;
revoke all on all sequences in schema public from platecoach_nutrition_writer;
revoke all on all sequences in schema public from platecoach_recommendation_reader;
revoke all on all sequences in schema public from platecoach_catalog_ingest;
revoke all on all sequences in schema public from platecoach_catalog_ingest_login;
revoke all on all functions in schema public from platecoach_nutrition_writer;
revoke all on all functions in schema public from platecoach_recommendation_reader;
revoke all on all functions in schema public from platecoach_catalog_ingest;
revoke all on all functions in schema public from platecoach_catalog_ingest_login;
revoke create on schema public, auth, platecoach_private from platecoach_nutrition_writer,
  platecoach_recommendation_reader, platecoach_catalog_ingest, platecoach_catalog_ingest_login;

grant usage on schema public, auth to platecoach_nutrition_writer, platecoach_recommendation_reader, platecoach_catalog_ingest;
grant execute on function auth.uid() to platecoach_nutrition_writer, platecoach_recommendation_reader, platecoach_catalog_ingest;
grant usage on schema platecoach_private to platecoach_nutrition_writer;
grant execute on function platecoach_private.is_valid_iana_timezone(text) to platecoach_nutrition_writer;

-- FastAPI nutrition writer: scoped by verified JWT claims/RLS; no workout or weight-log access.
grant select, insert, update on public.profiles to platecoach_nutrition_writer;
grant select, insert, update, delete on public.user_food to platecoach_nutrition_writer;
grant select on public.user_food, public.food_catalog_sources, public.food_catalog_versions,
  public.catalog_foods, public.catalog_food_nutrients, public.catalog_food_portions to platecoach_nutrition_writer;
grant delete on public.meals to platecoach_nutrition_writer;
grant select (id, user_id, local_meal_date, name, created_at, updated_at, event_at, time_zone, event_offset_seconds)
  on public.meals to platecoach_nutrition_writer;
grant insert (user_id, local_meal_date, name, event_at, time_zone, event_offset_seconds),
  update (local_meal_date, name, event_at, time_zone, event_offset_seconds, updated_at)
  on public.meals to platecoach_nutrition_writer;
grant select, insert, update, delete on public.meal_items to platecoach_nutrition_writer;
grant select, insert on public.user_goal_versions, public.goal_calculation_inputs to platecoach_nutrition_writer;

-- Recommendation reader sees only nutrition context and published, approved catalog rows.
grant select on public.user_food, public.meal_items, public.user_goal_versions,
  public.food_catalog_sources, public.food_catalog_versions, public.catalog_foods,
  public.catalog_food_nutrients, public.catalog_food_portions, public.catalog_recipes,
  public.catalog_recipe_ingredients to platecoach_recommendation_reader;
grant select (id, user_id, local_meal_date, name, created_at, updated_at, event_at, time_zone, event_offset_seconds)
  on public.meals to platecoach_recommendation_reader;

-- Catalogue ingestion can stage source/version/food rows only. No update/delete or user-table grants.
grant usage on schema platecoach_private to platecoach_catalog_ingest;
grant select, insert on public.food_catalog_sources, public.food_catalog_versions,
  public.catalog_foods, public.catalog_food_nutrients, public.catalog_food_portions,
  public.catalog_recipes, public.catalog_recipe_ingredients to platecoach_catalog_ingest;

-- Recommender SELECT is separately RLS-scoped to the verified subject.
drop policy if exists profiles_writer_owner_all on public.profiles;
drop policy if exists user_food_writer_owner_all on public.user_food;
drop policy if exists meals_writer_owner_all on public.meals;
drop policy if exists meal_items_writer_owner_all on public.meal_items;
drop policy if exists user_goal_versions_writer_owner_all on public.user_goal_versions;
drop policy if exists goal_calculation_inputs_writer_owner_all on public.goal_calculation_inputs;
drop policy if exists user_food_reader_owner_select on public.user_food;
drop policy if exists meals_reader_owner_select on public.meals;
drop policy if exists meal_items_reader_owner_select on public.meal_items;
drop policy if exists user_goal_versions_reader_owner_select on public.user_goal_versions;

create policy profiles_writer_owner_all on public.profiles
  for all to platecoach_nutrition_writer using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy user_food_writer_owner_all on public.user_food
  for all to platecoach_nutrition_writer using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy meals_writer_owner_all on public.meals
  for all to platecoach_nutrition_writer using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy meal_items_writer_owner_all on public.meal_items
  for all to platecoach_nutrition_writer using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy user_goal_versions_writer_owner_all on public.user_goal_versions
  for all to platecoach_nutrition_writer using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy goal_calculation_inputs_writer_owner_all on public.goal_calculation_inputs
  for all to platecoach_nutrition_writer using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy user_food_reader_owner_select on public.user_food
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);
create policy meals_reader_owner_select on public.meals
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);
create policy meal_items_reader_owner_select on public.meal_items
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);
create policy user_goal_versions_reader_owner_select on public.user_goal_versions
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);

-- Explicitly include rights approval in every catalogue read policy. Do not rely on nested RLS.
drop policy if exists food_catalog_sources_read_approved on public.food_catalog_sources;
drop policy if exists food_catalog_versions_read_published on public.food_catalog_versions;
drop policy if exists catalog_foods_read_published on public.catalog_foods;
drop policy if exists catalog_food_nutrients_read_published on public.catalog_food_nutrients;
drop policy if exists catalog_food_portions_read_published on public.catalog_food_portions;
drop policy if exists catalog_recipes_read_published on public.catalog_recipes;
drop policy if exists catalog_recipe_ingredients_read_published on public.catalog_recipe_ingredients;

create policy food_catalog_sources_read_approved on public.food_catalog_sources
  for select to authenticated, platecoach_recommendation_reader, platecoach_nutrition_writer
  using (rights_status = 'approved');
create policy food_catalog_versions_read_published on public.food_catalog_versions
  for select to authenticated, platecoach_recommendation_reader, platecoach_nutrition_writer
  using (status = 'published' and exists (
    select 1 from public.food_catalog_sources s
    where s.source_key = food_catalog_versions.source_key and s.rights_status = 'approved'
  ));
create policy catalog_foods_read_published on public.catalog_foods
  for select to authenticated, platecoach_recommendation_reader, platecoach_nutrition_writer
  using (exists (
    select 1 from public.food_catalog_versions v
    join public.food_catalog_sources s on s.source_key = v.source_key
    where v.id = catalog_foods.version_id and v.status = 'published' and s.rights_status = 'approved'
  ));
create policy catalog_food_nutrients_read_published on public.catalog_food_nutrients
  for select to authenticated, platecoach_recommendation_reader, platecoach_nutrition_writer
  using (exists (
    select 1 from public.catalog_foods f
    join public.food_catalog_versions v on v.id = f.version_id
    join public.food_catalog_sources s on s.source_key = v.source_key
    where f.id = catalog_food_nutrients.food_id and v.status = 'published' and s.rights_status = 'approved'
  ));
create policy catalog_food_portions_read_published on public.catalog_food_portions
  for select to authenticated, platecoach_recommendation_reader, platecoach_nutrition_writer
  using (exists (
    select 1 from public.catalog_foods f
    join public.food_catalog_versions v on v.id = f.version_id
    join public.food_catalog_sources s on s.source_key = v.source_key
    where f.id = catalog_food_portions.food_id and v.status = 'published' and s.rights_status = 'approved'
  ));
create policy catalog_recipes_read_published on public.catalog_recipes
  for select to authenticated, platecoach_recommendation_reader, platecoach_nutrition_writer
  using (exists (
    select 1 from public.food_catalog_versions v
    join public.food_catalog_sources s on s.source_key = v.source_key
    where v.id = catalog_recipes.version_id and v.status = 'published' and s.rights_status = 'approved'
  ));
create policy catalog_recipe_ingredients_read_published on public.catalog_recipe_ingredients
  for select to authenticated, platecoach_recommendation_reader, platecoach_nutrition_writer
  using (exists (
    select 1 from public.catalog_recipes r
    join public.food_catalog_versions v on v.id = r.version_id
    join public.food_catalog_sources s on s.source_key = v.source_key
    where r.id = catalog_recipe_ingredients.recipe_id and v.status = 'published' and s.rights_status = 'approved'
  ));

-- Ingestion policies permit inserts only into review-required/staged versions.
drop policy if exists catalog_sources_ingest_read on public.food_catalog_sources;
drop policy if exists catalog_sources_ingest_stage on public.food_catalog_sources;
drop policy if exists catalog_versions_ingest_read on public.food_catalog_versions;
drop policy if exists catalog_versions_ingest_stage on public.food_catalog_versions;
drop policy if exists catalog_foods_ingest_read on public.catalog_foods;
drop policy if exists catalog_foods_ingest_stage on public.catalog_foods;
drop policy if exists catalog_food_nutrients_ingest_read on public.catalog_food_nutrients;
drop policy if exists catalog_food_nutrients_ingest_stage on public.catalog_food_nutrients;
drop policy if exists catalog_food_portions_ingest_read on public.catalog_food_portions;
drop policy if exists catalog_food_portions_ingest_stage on public.catalog_food_portions;
drop policy if exists catalog_recipes_ingest_read on public.catalog_recipes;
drop policy if exists catalog_recipes_ingest_stage on public.catalog_recipes;
drop policy if exists catalog_recipe_ingredients_ingest_read on public.catalog_recipe_ingredients;
drop policy if exists catalog_recipe_ingredients_ingest_stage on public.catalog_recipe_ingredients;

create policy catalog_sources_ingest_read on public.food_catalog_sources
  for select to platecoach_catalog_ingest using (true);
create policy catalog_sources_ingest_stage on public.food_catalog_sources
  for insert to platecoach_catalog_ingest with check (rights_status = 'review_required');
create policy catalog_versions_ingest_read on public.food_catalog_versions
  for select to platecoach_catalog_ingest using (true);
create policy catalog_versions_ingest_stage on public.food_catalog_versions
  for insert to platecoach_catalog_ingest with check (status = 'staged');
create policy catalog_foods_ingest_read on public.catalog_foods
  for select to platecoach_catalog_ingest using (true);
create policy catalog_foods_ingest_stage on public.catalog_foods
  for insert to platecoach_catalog_ingest with check (exists (
    select 1 from public.food_catalog_versions v where v.id = catalog_foods.version_id and v.status = 'staged'
  ));
create policy catalog_food_nutrients_ingest_read on public.catalog_food_nutrients
  for select to platecoach_catalog_ingest using (true);
create policy catalog_food_nutrients_ingest_stage on public.catalog_food_nutrients
  for insert to platecoach_catalog_ingest with check (exists (
    select 1 from public.catalog_foods f join public.food_catalog_versions v on v.id = f.version_id
    where f.id = catalog_food_nutrients.food_id and v.status = 'staged'
  ));
create policy catalog_food_portions_ingest_read on public.catalog_food_portions
  for select to platecoach_catalog_ingest using (true);
create policy catalog_food_portions_ingest_stage on public.catalog_food_portions
  for insert to platecoach_catalog_ingest with check (exists (
    select 1 from public.catalog_foods f join public.food_catalog_versions v on v.id = f.version_id
    where f.id = catalog_food_portions.food_id and v.status = 'staged'
  ));
create policy catalog_recipes_ingest_read on public.catalog_recipes
  for select to platecoach_catalog_ingest using (true);
create policy catalog_recipes_ingest_stage on public.catalog_recipes
  for insert to platecoach_catalog_ingest with check (exists (
    select 1 from public.food_catalog_versions v where v.id = catalog_recipes.version_id and v.status = 'staged'
  ));
create policy catalog_recipe_ingredients_ingest_read on public.catalog_recipe_ingredients
  for select to platecoach_catalog_ingest using (true);
create policy catalog_recipe_ingredients_ingest_stage on public.catalog_recipe_ingredients
  for insert to platecoach_catalog_ingest with check (exists (
    select 1 from public.catalog_recipes r join public.food_catalog_versions v on v.id = r.version_id
    where r.id = catalog_recipe_ingredients.recipe_id and v.status = 'staged'
  ));

-- Client may read own meals, but only the server-side nutrition writer may persist meals/items/targets.
revoke insert, update, delete on public.meals from authenticated;
grant select on public.meals to authenticated;
revoke all on public.meal_items, public.user_goal_versions, public.goal_calculation_inputs
  from public, anon, authenticated, service_role;
grant select on public.meal_items, public.user_goal_versions to authenticated;
revoke all on public.goal_calculation_inputs from public, anon, authenticated, service_role;
revoke all on public.weight_logs, public.workout_sessions, public.workout_exercises, public.workout_sets
  from platecoach_nutrition_writer, platecoach_recommendation_reader, platecoach_catalog_ingest;
revoke all on public.goal_calculation_inputs from platecoach_recommendation_reader;
revoke all on public.profiles from platecoach_recommendation_reader;

alter table public.user_goal_versions enable row level security;
alter table public.goal_calculation_inputs enable row level security;
alter table public.meal_items enable row level security;

-- Replace the older default-PUBLIC owner policies with explicit authenticated policies.
do $owner_policies$
declare
  relation_name text;
  user_relations text[] := array[
    'profiles', 'user_food', 'meals', 'meal_items', 'weight_logs', 'workout_sessions',
    'workout_exercises', 'workout_sets', 'user_goal_versions', 'goal_calculation_inputs'
  ];
begin
  foreach relation_name in array user_relations loop
    execute format('drop policy if exists %I on public.%I', relation_name || '_owner_all', relation_name);
    execute format(
      'create policy %I on public.%I for all to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id)',
      relation_name || '_owner_all', relation_name
    );
  end loop;
end
$owner_policies$;

-- Reviewed PostgreSQL 17 / pg_stat_statements 1.11 exception. Owner-only,
-- invoker catalog predicate: never changes managed objects or grants. Mirrors
-- pgss_guard.py; deployment additionally requires live masking/PostgREST proof.
create function platecoach_private.is_reviewed_monitoring_view(view_oid oid, runtime_role text)
returns boolean language plpgsql stable security invoker
set search_path = pg_catalog
as $monitoring$
declare
  v record; ext record; f pg_catalog.pg_proc%rowtype; role_row record;
  cols text[]; types text[]; actual_cols text[]; actual_types text[];
  function_oid oid; tokens text[] := array[]::text[]; token text; fragment text[];
  pos integer := 2; col text; definition text; input_types oid[];
  expected_modes text[]; expected_args text[]; suffix text[]; parents text[];
  lex constant text := '(?:"(?:[^"]|"")*"|[A-Za-z_][A-Za-z_0-9]*|[().,;])';
begin
  if current_setting('server_version_num')::integer not between 170000 and 179999 then return false; end if;
  select c.*, n.nspname into v from pg_class c join pg_namespace n on n.oid=c.relnamespace where c.oid=view_oid;
  if not found or v.nspname<>'extensions' or v.relkind<>'v'
    or v.relname not in ('pg_stat_statements','pg_stat_statements_info')
    or pg_get_userbyid(v.relowner)<>'postgres' or coalesce(cardinality(v.reloptions),0)<>0 then return false; end if;
  select e.*, n.nspname into ext from pg_depend d join pg_extension e on e.oid=d.refobjid
    join pg_namespace n on n.oid=e.extnamespace where d.classid='pg_class'::regclass
    and d.objid=view_oid and d.deptype='e';
  if not found or ext.extname<>'pg_stat_statements' or ext.extversion<>'1.11'
    or ext.nspname<>'extensions' or pg_get_userbyid(ext.extowner)<>'postgres' then return false; end if;
  if v.relname='pg_stat_statements' then
    cols := array['userid','dbid','toplevel','queryid','query','plans','total_plan_time','min_plan_time','max_plan_time','mean_plan_time','stddev_plan_time','calls','total_exec_time','min_exec_time','max_exec_time','mean_exec_time','stddev_exec_time','rows','shared_blks_hit','shared_blks_read','shared_blks_dirtied','shared_blks_written','local_blks_hit','local_blks_read','local_blks_dirtied','local_blks_written','temp_blks_read','temp_blks_written','shared_blk_read_time','shared_blk_write_time','local_blk_read_time','local_blk_write_time','temp_blk_read_time','temp_blk_write_time','wal_records','wal_fpi','wal_bytes','jit_functions','jit_generation_time','jit_inlining_count','jit_inlining_time','jit_optimization_count','jit_optimization_time','jit_emission_count','jit_emission_time','jit_deform_count','jit_deform_time','stats_since','minmax_stats_since'];
    select array_agg(case when n in ('userid','dbid') then 'oid' when n='toplevel' then 'boolean'
      when n='query' then 'text' when n='wal_bytes' then 'numeric'
      when n like '%stats_since' then 'timestamp with time zone'
      when position('time' in n)>0 then 'double precision' else 'bigint' end order by ord)
      into types from unnest(cols) with ordinality x(n,ord);
    input_types := array['boolean'::regtype::oid];
    expected_modes := array['i'] || array_fill('o'::text,array[49]);
    expected_args := array['showtext'] || cols;
  else
    cols := array['dealloc','stats_reset']; types := array['bigint','timestamp with time zone'];
    input_types := array[]::oid[]; expected_modes := array['o','o']; expected_args := cols;
  end if;
  select array_agg(a.attname::text order by a.attnum),array_agg(format_type(a.atttypid,a.atttypmod) order by a.attnum)
    into actual_cols,actual_types from pg_attribute a where a.attrelid=view_oid and a.attnum>0 and not a.attisdropped;
  if actual_cols is distinct from cols or actual_types is distinct from types then return false; end if;

  -- Strict token grammar, accepting only qualified/unqualified projections of
  -- this sole reviewed function. No casts, predicates, joins, operators, comments
  -- or string literals; quoted identifiers must be exactly lowercase identifiers.
  definition := pg_get_viewdef(view_oid,true);
  if regexp_replace(definition,lex,'','g') ~ '[^[:space:]]' then return false; end if;
  for fragment in select regexp_matches(definition,lex,'g') loop
    token := fragment[1];
    if left(token,1)='"' then
      token := substr(token,2,length(token)-2);
      if not token=any(cols || array['extensions',v.relname::text]) then return false; end if;
    else token := lower(token); end if;
    tokens := array_append(tokens,token);
  end loop;
  if tokens[cardinality(tokens)]=';' then tokens := tokens[1:cardinality(tokens)-1]; end if;
  if tokens[1] is distinct from 'select' then return false; end if;
  foreach col in array cols loop
    if pos>2 then
      if tokens[pos] is distinct from ',' then return false; end if;
      pos := pos+1;
    end if;
    if tokens[pos:pos+1]=array[v.relname::text,'.'] then pos := pos+2; end if;
    if tokens[pos] is distinct from col then return false; end if;
    pos := pos+1;
  end loop;
  if tokens[pos] is distinct from 'from' then return false; end if; pos := pos+1;
  if tokens[pos:pos+1]=array['extensions','.'] then pos := pos+2; end if;
  suffix := array[v.relname::text,'('];
  if v.relname='pg_stat_statements' then suffix := suffix || array['true']; end if;
  suffix := suffix || array[')'];
  if tokens[pos:pos+cardinality(suffix)-1] is distinct from suffix then return false; end if;
  pos := pos+cardinality(suffix);
  if tokens[pos]='as' then pos := pos+1; end if;
  if tokens[pos] is distinct from v.relname::text then return false; end if; pos := pos+1;
  if pos<=cardinality(tokens) then
    suffix := array['('];
    foreach col in array cols loop
      if cardinality(suffix)>1 then suffix := suffix || array[',']; end if;
      suffix := suffix || array[col];
    end loop;
    suffix := suffix || array[')'];
    if tokens[pos:cardinality(tokens)] is distinct from suffix then return false; end if;
    pos := cardinality(tokens)+1;
  end if;
  if pos<>cardinality(tokens)+1 then return false; end if;

  if exists(select 1 from pg_rewrite r join pg_depend d on d.classid='pg_rewrite'::regclass and d.objid=r.oid
    where r.ev_class=view_oid and d.refclassid='pg_class'::regclass and d.refobjid<>view_oid) then return false; end if;
  select min(d.refobjid) into function_oid from pg_rewrite r join pg_depend d
    on d.classid='pg_rewrite'::regclass and d.objid=r.oid
    where r.ev_class=view_oid and d.refclassid='pg_proc'::regclass
    having count(distinct d.refobjid)=1;
  if function_oid is null then return false; end if;
  select * into f from pg_proc where oid=function_oid;
  if f.pronamespace<>v.relnamespace or f.proname<>v.relname or pg_get_userbyid(f.proowner)<>'postgres'
    or f.prolang<>(select oid from pg_language where lanname='c') or f.prosecdef
    or f.probin is distinct from '$libdir/pg_stat_statements'
    or f.prosrc is distinct from (case when v.relname='pg_stat_statements' then 'pg_stat_statements_1_11' else 'pg_stat_statements_info' end)
    or not f.proisstrict or f.provolatile<>'v' or f.proparallel<>'s'
    or f.proretset is distinct from (v.relname='pg_stat_statements')
    or f.prorettype<>'record'::regtype or f.pronargdefaults<>0 or f.proconfig is not null
    or array(select t from unnest(f.proargtypes::oid[]) t) is distinct from input_types
    or array(select format_type(t,null) from unnest(f.proallargtypes) t) is distinct from
      (case when v.relname='pg_stat_statements' then array['boolean'] else array[]::text[] end || types)
    or f.proargnames is distinct from expected_args or f.proargmodes::text[] is distinct from expected_modes
    then return false; end if;
  if not exists(select 1 from pg_depend d where d.classid='pg_proc'::regclass and d.objid=function_oid
      and d.deptype='e' and d.refobjid=ext.oid)
    or exists(select 1 from pg_depend d where d.classid='pg_proc'::regclass and d.objid=function_oid
      and d.refclassid in ('pg_class'::regclass,'pg_proc'::regclass)) then return false; end if;

  if not exists(select 1 from pg_roles where rolname=runtime_role) then return false; end if;
  for role_row in select * from pg_roles where rolname in ('anon','authenticated',runtime_role)
    or rolname like 'platecoach_%' loop
    if role_row.rolsuper or role_row.rolbypassrls or role_row.rolcreaterole or role_row.rolcreatedb or role_row.rolreplication
      or has_schema_privilege(role_row.oid,v.relnamespace,'CREATE')
      or has_function_privilege(role_row.oid,'extensions.pg_stat_statements_reset(oid,oid,bigint,boolean)','EXECUTE')
      then return false; end if;
    with recursive edges as (
      select roleid,array[member,roleid] path from pg_auth_members where member=role_row.oid
      union all select m.roleid,e.path||m.roleid from edges e join pg_auth_members m on m.member=e.roleid
        where not m.roleid=any(e.path))
      select array_agg(distinct r.rolname::text) into parents from edges e join pg_roles r on r.oid=e.roleid;
    if (role_row.rolname in ('anon','authenticated') and coalesce(cardinality(parents),0)>0)
      or exists(select 1 from unnest(parents) parent where left(parent,3)='pg_' or parent in
        ('postgres','supabase_admin','supabase_auth_admin','supabase_storage_admin','service_role','authenticator'))
      then return false; end if;
  end loop;
  return true;
end
$monitoring$;
revoke all on function platecoach_private.is_reviewed_monitoring_view(oid,text) from public,anon,authenticated,service_role;

-- Fail closed on missing RLS or missing owner predicates for every user-owned relation.
do $audit$
declare
  relation_name text;
  service_role_name text;
  required_user_tables text[] := array[
    'profiles', 'user_food', 'meals', 'meal_items', 'weight_logs', 'workout_sessions',
    'workout_exercises', 'workout_sets', 'user_goal_versions', 'goal_calculation_inputs'
  ];
begin
  foreach relation_name in array required_user_tables loop
    if not exists (
      select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace
      where n.nspname = 'public' and c.relname = relation_name and c.relrowsecurity
    ) then
      raise exception 'RLS is not enabled on user-owned table public.%', relation_name;
    end if;
    if not exists (
      select 1 from pg_policies p
      where p.schemaname = 'public' and p.tablename = relation_name
        and p.roles && array['authenticated']::name[]
        and p.cmd = 'ALL'
        and coalesce(p.qual, '') ilike '%auth.uid%'
        and coalesce(p.with_check, '') ilike '%auth.uid%'
    ) then
      raise exception 'Authenticated CRUD must have both auth.uid()-scoped USING and WITH CHECK policies on public.%', relation_name;
    end if;
    if exists (
      select 1 from pg_policies p
      where p.schemaname = 'public' and p.tablename = relation_name
        and p.roles && array['authenticated']::name[]
        and ((p.cmd in ('ALL','SELECT','UPDATE','DELETE') and coalesce(p.qual, '') not ilike '%auth.uid%')
          or (p.cmd in ('ALL','INSERT','UPDATE') and coalesce(p.with_check, '') not ilike '%auth.uid%'))
    ) then
      raise exception 'An authenticated policy on public.% lacks an owner predicate.', relation_name;
    end if;
  end loop;

  if has_table_privilege('platecoach_recommendation_reader', 'public.profiles', 'SELECT')
     or has_table_privilege('platecoach_recommendation_reader', 'public.goal_calculation_inputs', 'SELECT') then
    raise exception 'Recommendation reader can access profile/calculation inputs.';
  end if;
  if exists (
    select 1 from pg_attribute a
    where a.attrelid in ('public.profiles'::regclass, 'public.goal_calculation_inputs'::regclass)
      and a.attnum > 0 and not a.attisdropped
      and has_column_privilege('platecoach_recommendation_reader', a.attrelid, a.attnum, 'SELECT')
  ) then
    raise exception 'Recommendation reader has a column-level profile/calculation-input grant.';
  end if;
  foreach relation_name in array array['weight_logs','workout_sessions','workout_exercises','workout_sets'] loop
    foreach service_role_name in array array[
      'platecoach_nutrition_writer', 'platecoach_recommendation_reader', 'platecoach_catalog_ingest',
      'platecoach_catalog_ingest_login'
    ] loop
      if has_table_privilege(service_role_name, format('public.%I', relation_name), 'SELECT')
         or has_table_privilege(service_role_name, format('public.%I', relation_name), 'INSERT')
         or has_table_privilege(service_role_name, format('public.%I', relation_name), 'UPDATE')
         or has_table_privilege(service_role_name, format('public.%I', relation_name), 'DELETE')
         or has_table_privilege(service_role_name, format('public.%I', relation_name), 'TRUNCATE')
         or has_table_privilege(service_role_name, format('public.%I', relation_name), 'REFERENCES')
         or has_table_privilege(service_role_name, format('public.%I', relation_name), 'TRIGGER')
         or exists (
           select 1 from pg_attribute a
           where a.attrelid = to_regclass(format('public.%I', relation_name))
             and a.attnum > 0 and not a.attisdropped
             and (has_column_privilege(service_role_name, a.attrelid, a.attnum, 'SELECT')
               or has_column_privilege(service_role_name, a.attrelid, a.attnum, 'INSERT')
               or has_column_privilege(service_role_name, a.attrelid, a.attnum, 'UPDATE')
               or has_column_privilege(service_role_name, a.attrelid, a.attnum, 'REFERENCES'))
         ) then
        raise exception 'Service role % has an effective privilege on protected relation public.%.', service_role_name, relation_name;
      end if;
    end loop;
  end loop;
  if has_table_privilege('platecoach_catalog_ingest', 'public.meals', 'SELECT')
     or has_table_privilege('platecoach_catalog_ingest', 'public.user_goal_versions', 'SELECT') then
    raise exception 'Catalog ingestion role can access user-owned nutrition records.';
  end if;
  foreach relation_name in array array[
    'profiles','user_food','meals','meal_items','weight_logs','workout_sessions',
    'workout_exercises','workout_sets','user_goal_versions','goal_calculation_inputs'
  ] loop
    if has_table_privilege('platecoach_catalog_ingest', format('public.%I', relation_name), 'SELECT')
       or has_table_privilege('platecoach_catalog_ingest', format('public.%I', relation_name), 'INSERT')
       or has_table_privilege('platecoach_catalog_ingest', format('public.%I', relation_name), 'UPDATE')
       or has_table_privilege('platecoach_catalog_ingest', format('public.%I', relation_name), 'DELETE')
       or has_table_privilege('platecoach_catalog_ingest', format('public.%I', relation_name), 'TRUNCATE')
       or exists (
         select 1 from pg_attribute a
         where a.attrelid = to_regclass(format('public.%I', relation_name))
           and a.attnum > 0 and not a.attisdropped
           and (has_column_privilege('platecoach_catalog_ingest', a.attrelid, a.attnum, 'SELECT')
             or has_column_privilege('platecoach_catalog_ingest', a.attrelid, a.attnum, 'INSERT')
             or has_column_privilege('platecoach_catalog_ingest', a.attrelid, a.attnum, 'UPDATE'))
       ) then
      raise exception 'Catalogue ingestion role has effective access to user-owned table public.%.', relation_name;
    end if;
  end loop;

  -- Deny all application views; only exact, reviewed extension monitoring objects
  -- with safe effective role privileges may retain their existing PUBLIC grants.
  foreach service_role_name in array array[
    'platecoach_nutrition_writer', 'platecoach_recommendation_reader', 'platecoach_catalog_ingest',
    'platecoach_catalog_ingest_login'
  ] loop
    if exists (
      select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace
      where n.nspname = 'public' and c.relowner = (select oid from pg_roles where rolname = service_role_name)
        and c.relkind in ('r','p','v','m','f','S')
    ) then
      raise exception 'Service role % owns a public application relation.', service_role_name;
    end if;
    if exists (
      select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace
      where n.nspname not in ('pg_catalog','information_schema','pg_toast') and c.relkind in ('v','m')
        and has_table_privilege(service_role_name, c.oid, 'SELECT')
        and not platecoach_private.is_reviewed_monitoring_view(c.oid, service_role_name)
    ) then
      raise exception 'Service role % can read a public view/materialized view; review for privileged indirect access.', service_role_name;
    end if;
    if exists (
      select 1 from pg_proc p join pg_namespace n on n.oid = p.pronamespace
      where n.nspname not in ('pg_catalog','information_schema','pg_toast') and p.prosecdef
        and not (n.nspname = 'auth' and p.proname = 'uid')
        and has_function_privilege(service_role_name, p.oid, 'EXECUTE')
    ) then
      raise exception 'Service role % can execute an application SECURITY DEFINER function.', service_role_name;
    end if;
    if exists (
      select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace
      where n.nspname not in ('pg_catalog','information_schema','pg_toast')
        and c.relkind in ('r','p','v','m','f')
        and lower(n.nspname || '.' || c.relname) ~ '(workout|weight|recovery|fatigue|soreness|sleep)'
        and (has_table_privilege(service_role_name, c.oid, 'SELECT')
          or has_table_privilege(service_role_name, c.oid, 'INSERT')
          or has_table_privilege(service_role_name, c.oid, 'UPDATE')
          or has_table_privilege(service_role_name, c.oid, 'DELETE')
          or exists (
            select 1 from pg_attribute a
            where a.attrelid = c.oid and a.attnum > 0 and not a.attisdropped
              and (has_column_privilege(service_role_name, c.oid, a.attnum, 'SELECT')
                or has_column_privilege(service_role_name, c.oid, a.attnum, 'INSERT')
                or has_column_privilege(service_role_name, c.oid, a.attnum, 'UPDATE'))
          ))
    ) then
      raise exception 'Service role % can access a workout/weight/recovery-like relation.', service_role_name;
    end if;
    if exists (
      select 1 from pg_namespace n
      where n.nspname not in ('pg_catalog','information_schema','pg_toast')
        and has_schema_privilege(service_role_name, n.oid, 'CREATE')
    ) then
      raise exception 'Service role % can create objects in an application schema.', service_role_name;
    end if;
    if exists (
      select 1 from pg_trigger t
      join pg_class c on c.oid = t.tgrelid
      join pg_namespace n on n.oid = c.relnamespace
      join pg_proc p on p.oid = t.tgfoid
      where not t.tgisinternal and n.nspname = 'public' and p.prosecdef
        and (has_table_privilege(service_role_name, c.oid, 'INSERT')
          or has_table_privilege(service_role_name, c.oid, 'UPDATE')
          or has_table_privilege(service_role_name, c.oid, 'DELETE'))
    ) then
      raise exception 'Service role % can invoke a SECURITY DEFINER trigger on a writable public relation.', service_role_name;
    end if;
  end loop;
end
$audit$;

comment on column public.profiles.age is
  'Age in completed years; database rejects new or modified values below 18. Date of birth is not collected by this schema.';
comment on column public.workout_sessions.performed_at is
  'Known event instant only; NULL when the user records a date without an exact time.';

