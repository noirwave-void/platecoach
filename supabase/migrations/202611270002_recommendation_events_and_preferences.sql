-- Forward-only addendum to 202611270001_secure_database_foundation.sql.
-- Local draft only: do not apply until the intended development project's remote
-- history/schema and all migration-chain prerequisites are independently reconciled.
-- This adds no catalogue/training records and does not enable first-party shared training.

do $preflight$
begin
  if to_regclass('public.profiles') is null
     or to_regclass('public.food_catalog_versions') is null
     or to_regclass('public.catalog_foods') is null
     or to_regclass('public.catalog_recipes') is null
     or to_regclass('auth.users') is null then
    raise exception 'Required PlateCoach foundation relations are absent; reconcile the local migration chain first.';
  end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated')
     or not exists (select 1 from pg_roles where rolname = 'platecoach_recommendation_reader') then
    raise exception 'Expected Supabase authenticated and restricted recommender roles are absent.';
  end if;
end
$preflight$;

-- Profiles only exist after the age >= 18 and versioned adult-attestation checks
-- in the preceding foundation migration. Eligibility is therefore derived from
-- those server-validated profile facts; no DOB or redundant mutable status is stored.
create table public.user_food_preferences (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(user_id) on delete cascade,
  preference_kind text not null check (preference_kind in (
    'dietary_pattern', 'allergen_exclusion', 'ingredient_exclusion',
    'cuisine_preference', 'portion_preference'
  )),
  preference_code text not null check (
    preference_code <> '' and preference_code = lower(btrim(preference_code))
  ),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint user_food_preferences_owner_code_key
    unique (user_id, preference_kind, preference_code)
);
create index user_food_preferences_user_kind_idx
  on public.user_food_preferences(user_id, preference_kind);

-- A model/catalogue manifest is external, immutable metadata. Candidate rows pin
-- each item to the precise source snapshot from which its catalogue record came.
alter table public.catalog_foods
  add constraint catalog_foods_id_version_key unique (id, version_id);
alter table public.catalog_recipes
  add constraint catalog_recipes_id_version_key unique (id, version_id);

create table public.recommendation_impressions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(user_id) on delete cascade,
  request_key uuid not null,
  served_at timestamptz not null default now(),
  local_date date not null,
  time_zone text not null check (platecoach_private.is_valid_iana_timezone(time_zone)),
  meal_occasion text not null check (meal_occasion in ('breakfast', 'lunch', 'dinner', 'snack')),
  catalogue_manifest_version text not null check (btrim(catalogue_manifest_version) <> ''),
  feature_schema_version text not null check (btrim(feature_schema_version) <> ''),
  ranking_mode text not null check (ranking_mode in ('trained_model', 'deterministic_fallback')),
  model_version text,
  constraint recommendation_impressions_model_mode_ck check (
    (ranking_mode = 'trained_model' and nullif(btrim(model_version), '') is not null)
    or (ranking_mode = 'deterministic_fallback' and model_version is null)
  ),
  constraint recommendation_impressions_owner_request_key unique (user_id, request_key),
  constraint recommendation_impressions_id_owner_key unique (id, user_id)
);
create index recommendation_impressions_owner_date_idx
  on public.recommendation_impressions(user_id, local_date desc, served_at desc);

create table public.recommendation_candidates (
  id uuid primary key default gen_random_uuid(),
  impression_id uuid not null,
  user_id uuid not null references public.profiles(user_id) on delete cascade,
  rank_position integer not null check (rank_position > 0),
  candidate_kind text not null check (candidate_kind in ('food', 'recipe')),
  catalogue_version_id uuid not null references public.food_catalog_versions(id) on delete restrict,
  food_id uuid,
  recipe_id uuid,
  explanation_reason_codes text[] not null default '{}',
  created_at timestamptz not null default now(),
  constraint recommendation_candidates_one_kind_ck check (
    (candidate_kind = 'food' and food_id is not null and recipe_id is null)
    or (candidate_kind = 'recipe' and recipe_id is not null and food_id is null)
  ),
  constraint recommendation_candidates_position_key unique (impression_id, rank_position),
  constraint recommendation_candidates_id_impression_owner_key unique (id, impression_id, user_id),
  constraint recommendation_candidates_impression_owner_fkey
    foreign key (impression_id, user_id)
    references public.recommendation_impressions(id, user_id) on delete cascade,
  constraint recommendation_candidates_food_version_fkey
    foreign key (food_id, catalogue_version_id)
    references public.catalog_foods(id, version_id) on delete restrict,
  constraint recommendation_candidates_recipe_version_fkey
    foreign key (recipe_id, catalogue_version_id)
    references public.catalog_recipes(id, version_id) on delete restrict,
  constraint recommendation_candidates_reason_codes_ck check (
    array_position(explanation_reason_codes, '') is null
  )
);
create index recommendation_candidates_owner_impression_idx
  on public.recommendation_candidates(user_id, impression_id, rank_position);

create table public.recommendation_feedback (
  id uuid primary key default gen_random_uuid(),
  candidate_id uuid not null,
  impression_id uuid not null,
  user_id uuid not null references public.profiles(user_id) on delete cascade,
  action text not null check (action in (
    'helpful', 'not_helpful', 'saved', 'not_relevant',
    'portion_too_large', 'portion_too_small', 'nutrition_inaccurate',
    'allergen_or_restriction_issue'
  )),
  submitted_at timestamptz not null default now(),
  constraint recommendation_feedback_candidate_owner_fkey
    foreign key (candidate_id, impression_id, user_id)
    references public.recommendation_candidates(id, impression_id, user_id) on delete cascade
);
create index recommendation_feedback_owner_candidate_idx
  on public.recommendation_feedback(user_id, candidate_id, submitted_at desc);

alter table public.user_food_preferences enable row level security;
alter table public.recommendation_impressions enable row level security;
alter table public.recommendation_candidates enable row level security;
alter table public.recommendation_feedback enable row level security;

revoke all on public.user_food_preferences, public.recommendation_impressions,
  public.recommendation_candidates, public.recommendation_feedback
  from public, anon, authenticated, service_role,
       platecoach_nutrition_writer, platecoach_recommendation_reader,
       platecoach_catalog_ingest, platecoach_catalog_ingest_login;

grant select, insert, update, delete on public.user_food_preferences to authenticated;
grant select, delete on public.recommendation_impressions,
  public.recommendation_candidates, public.recommendation_feedback to authenticated;
grant select on public.user_food_preferences, public.recommendation_impressions,
  public.recommendation_candidates, public.recommendation_feedback
  to platecoach_recommendation_reader;
grant insert on public.recommendation_impressions, public.recommendation_candidates,
  public.recommendation_feedback to platecoach_recommendation_reader;

create policy user_food_preferences_owner_all on public.user_food_preferences
  for all to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy user_food_preferences_recommender_select on public.user_food_preferences
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);

create policy recommendation_impressions_owner_select on public.recommendation_impressions
  for select to authenticated using (auth.uid() = user_id);
create policy recommendation_impressions_owner_delete on public.recommendation_impressions
  for delete to authenticated using (auth.uid() = user_id);
create policy recommendation_impressions_recommender_select on public.recommendation_impressions
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);
create policy recommendation_impressions_recommender_insert on public.recommendation_impressions
  for insert to platecoach_recommendation_reader with check (auth.uid() = user_id);

create policy recommendation_candidates_owner_select on public.recommendation_candidates
  for select to authenticated using (auth.uid() = user_id);
create policy recommendation_candidates_owner_delete on public.recommendation_candidates
  for delete to authenticated using (auth.uid() = user_id);
create policy recommendation_candidates_recommender_select on public.recommendation_candidates
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);
create policy recommendation_candidates_recommender_insert on public.recommendation_candidates
  for insert to platecoach_recommendation_reader with check (auth.uid() = user_id);

create policy recommendation_feedback_owner_select on public.recommendation_feedback
  for select to authenticated using (auth.uid() = user_id);
create policy recommendation_feedback_owner_delete on public.recommendation_feedback
  for delete to authenticated using (auth.uid() = user_id);
create policy recommendation_feedback_recommender_select on public.recommendation_feedback
  for select to platecoach_recommendation_reader using (auth.uid() = user_id);
create policy recommendation_feedback_recommender_insert on public.recommendation_feedback
  for insert to platecoach_recommendation_reader with check (auth.uid() = user_id);

-- Verify the new per-user relations are protected, and the recommender remains a
-- non-owner, non-bypass runtime role with no workout/weight/recovery privileges.
do $audit$
declare
  relation_name text;
  role_oid oid;
begin
  foreach relation_name in array array[
    'user_food_preferences', 'recommendation_impressions',
    'recommendation_candidates', 'recommendation_feedback'
  ] loop
    if not exists (
      select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace
      where n.nspname = 'public' and c.relname = relation_name and c.relrowsecurity
    ) then
      raise exception 'RLS is not enabled for public.%', relation_name;
    end if;
    if not exists (
      select 1 from pg_policies p where p.schemaname = 'public' and p.tablename = relation_name
        and p.roles && array['authenticated']::name[]
        and p.cmd in ('ALL', 'SELECT', 'DELETE')
        and coalesce(p.qual, '') ilike '%auth.uid%'
    ) then
      raise exception 'An owner-scoped authenticated policy is missing for public.%', relation_name;
    end if;
    if not exists (
      select 1 from pg_policies p where p.schemaname = 'public' and p.tablename = relation_name
        and p.roles && array['platecoach_recommendation_reader']::name[]
        and p.cmd in ('SELECT', 'ALL')
        and coalesce(p.qual, '') ilike '%auth.uid%'
    ) then
      raise exception 'An owner-scoped recommendation SELECT policy is missing for public.%', relation_name;
    end if;
    if relation_name <> 'user_food_preferences' and not exists (
      select 1 from pg_policies p where p.schemaname = 'public' and p.tablename = relation_name
        and p.roles && array['platecoach_recommendation_reader']::name[]
        and p.cmd in ('INSERT', 'ALL')
        and coalesce(p.with_check, '') ilike '%auth.uid%'
    ) then
      raise exception 'An owner-scoped recommendation INSERT policy is missing for public.%', relation_name;
    end if;
  end loop;

  select oid into role_oid from pg_roles where rolname = 'platecoach_recommendation_reader';
  if role_oid is null or exists (
    select 1 from pg_roles where oid = role_oid
      and (rolsuper or rolbypassrls or rolinherit or rolcreatedb or rolcreaterole)
  ) then
    raise exception 'The recommender role is missing or has a privileged role attribute.';
  end if;
  if exists (select 1 from pg_auth_members m where (member = role_oid or roleid = role_oid)
       and not platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option))
     or exists (select 1 from pg_class where relowner = role_oid)
     or exists (select 1 from pg_proc where proowner = role_oid)
     or exists (select 1 from pg_namespace where nspowner = role_oid) then
    raise exception 'The recommender role has role membership or owns database objects.';
  end if;
  foreach relation_name in array array[
    'weight_logs', 'workout_sessions', 'workout_exercises', 'workout_sets'
  ] loop
    if has_table_privilege(role_oid, format('public.%I', relation_name), 'SELECT')
       or has_table_privilege(role_oid, format('public.%I', relation_name), 'INSERT')
       or has_table_privilege(role_oid, format('public.%I', relation_name), 'UPDATE')
       or has_table_privilege(role_oid, format('public.%I', relation_name), 'DELETE') then
      raise exception 'The recommender role has a direct effective privilege on public.%.', relation_name;
    end if;
  end loop;
end
$audit$;

comment on table public.user_food_preferences is
  'User-controlled nutrition preferences and hard exclusions. Eligibility status is derived from the attested adult profile; no DOB is stored.';
comment on table public.recommendation_impressions is
  'User-owned record of a served recommendation slate, with timezone, local date, catalogue manifest, feature schema and ranking/model version. Not a consumption event.';
comment on table public.recommendation_candidates is
  'Candidate position and catalogue source version for one served slate; omission or non-selection is not negative feedback.';
comment on table public.recommendation_feedback is
  'Explicit user-submitted action only. These rows are personal context and are not Release 1 shared-model training data.';
