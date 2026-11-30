-- Additive, reviewable food catalogue schema. Not applied to any database.
-- Requires the earlier base/auth migration, but remains separate from user-owned tables.

create extension if not exists pgcrypto;

do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'platecoach_catalog_ingest') then
    execute 'create role platecoach_catalog_ingest nologin nosuperuser nocreatedb nocreaterole noinherit nobypassrls';
  end if;
  if exists (
    select 1 from pg_roles
    where rolname = 'platecoach_catalog_ingest'
      and (rolcanlogin or rolsuper or rolcreatedb or rolcreaterole or rolinherit or rolbypassrls)
  ) then
    raise exception 'platecoach_catalog_ingest must remain NOLOGIN, NOINHERIT, NOSUPERUSER and NOBYPASSRLS';
  end if;
end $$;
create table if not exists public.food_catalog_sources (
  source_key text primary key,
  title text not null,
  publisher text not null,
  source_url text not null,
  license_id text not null,
  license_url text not null,
  rights_status text not null default 'review_required'
    check (rights_status in ('review_required', 'approved', 'rejected')),
  permitted_uses jsonb not null default '[]'::jsonb
    check (jsonb_typeof(permitted_uses) = 'array'),
  attribution_text text,
  reviewed_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.food_catalog_versions (
  id uuid primary key default gen_random_uuid(),
  source_key text not null references public.food_catalog_sources(source_key),
  version_key text not null,
  source_release text not null,
  source_sha256 text not null check (source_sha256 ~ '^[0-9a-f]{64}$'),
  normalizer_version text not null,
  status text not null default 'staged'
    check (status in ('staged', 'published', 'retired', 'rejected')),
  imported_at timestamptz not null default now(),
  published_at timestamptz,
  unique (source_key, version_key)
);

create table if not exists public.catalog_foods (
  id uuid primary key default gen_random_uuid(),
  version_id uuid not null references public.food_catalog_versions(id) on delete restrict,
  source_food_id text not null,
  fdc_id bigint,
  name text not null,
  data_type text not null,
  publication_date text,
  category_name text,
  food_class text,
  nutrient_basis text not null check (nutrient_basis = 'foundation_100g_or_percent_edible_portion'),
  provenance jsonb not null default '{}'::jsonb
    check (jsonb_typeof(provenance) = 'object'),
  unique (version_id, source_food_id)
);
create index if not exists catalog_foods_name_idx on public.catalog_foods (lower(name));
create index if not exists catalog_foods_version_idx on public.catalog_foods (version_id);

create table if not exists public.catalog_food_nutrients (
  food_id uuid not null references public.catalog_foods(id) on delete cascade,
  source_nutrient_id text not null,
  source_observation_index integer not null check (source_observation_index >= 0),
  nutrient_name text not null,
  amount numeric not null check (amount >= 0),
  source_basis text not null check (source_basis in ('per_100g_edible_portion', 'percent_of_edible_portion', 'source_basis_review_required')),
  unit text not null,
  source_metadata jsonb not null default '{}'::jsonb check (jsonb_typeof(source_metadata) = 'object'),
  primary key (food_id, source_nutrient_id, source_observation_index)
);

create table if not exists public.catalog_food_portions (
  id uuid primary key default gen_random_uuid(),
  food_id uuid not null references public.catalog_foods(id) on delete cascade,
  source_portion_id text,
  description text,
  portion_amount numeric check (portion_amount is null or portion_amount > 0),
  gram_weight numeric not null check (gram_weight > 0),
  source_metadata jsonb not null default '{}'::jsonb check (jsonb_typeof(source_metadata) = 'object'),
  unique (food_id, source_portion_id)
);

create table if not exists public.catalog_recipes (
  id uuid primary key default gen_random_uuid(),
  version_id uuid not null references public.food_catalog_versions(id) on delete restrict,
  source_recipe_id text not null,
  name text not null,
  locale text,
  servings numeric check (servings is null or servings > 0),
  preparation_state text,
  provenance jsonb not null default '{}'::jsonb
    check (jsonb_typeof(provenance) = 'object'),
  unique (version_id, source_recipe_id)
);
create index if not exists catalog_recipes_name_idx on public.catalog_recipes (lower(name));

create table if not exists public.catalog_recipe_ingredients (
  recipe_id uuid not null references public.catalog_recipes(id) on delete cascade,
  position integer not null check (position >= 0),
  food_id uuid references public.catalog_foods(id) on delete restrict,
  source_ingredient_name text not null,
  quantity numeric check (quantity is null or quantity > 0),
  unit text,
  gram_weight numeric check (gram_weight is null or gram_weight > 0),
  provenance jsonb not null default '{}'::jsonb
    check (jsonb_typeof(provenance) = 'object'),
  primary key (recipe_id, position)
);

alter table public.food_catalog_sources enable row level security;
alter table public.food_catalog_versions enable row level security;
alter table public.catalog_foods enable row level security;
alter table public.catalog_food_nutrients enable row level security;
alter table public.catalog_food_portions enable row level security;
alter table public.catalog_recipes enable row level security;
alter table public.catalog_recipe_ingredients enable row level security;

create policy food_catalog_sources_read_approved
  on public.food_catalog_sources for select to authenticated
  using (rights_status = 'approved');
create policy food_catalog_versions_read_published
  on public.food_catalog_versions for select to authenticated
  using (
    status = 'published'
    and exists (
      select 1 from public.food_catalog_sources s
      where s.source_key = food_catalog_versions.source_key
        and s.rights_status = 'approved'
    )
  );
create policy catalog_foods_read_published
  on public.catalog_foods for select to authenticated
  using (exists (
    select 1 from public.food_catalog_versions v
    where v.id = catalog_foods.version_id and v.status = 'published'
  ));
create policy catalog_food_nutrients_read_published
  on public.catalog_food_nutrients for select to authenticated
  using (exists (
    select 1 from public.catalog_foods f
    join public.food_catalog_versions v on v.id = f.version_id
    where f.id = catalog_food_nutrients.food_id and v.status = 'published'
  ));
create policy catalog_food_portions_read_published
  on public.catalog_food_portions for select to authenticated
  using (exists (
    select 1 from public.catalog_foods f
    join public.food_catalog_versions v on v.id = f.version_id
    where f.id = catalog_food_portions.food_id and v.status = 'published'
  ));
create policy catalog_recipes_read_published
  on public.catalog_recipes for select to authenticated
  using (exists (
    select 1 from public.food_catalog_versions v
    where v.id = catalog_recipes.version_id and v.status = 'published'
  ));
create policy catalog_recipe_ingredients_read_published
  on public.catalog_recipe_ingredients for select to authenticated
  using (exists (
    select 1 from public.catalog_recipes r
    join public.food_catalog_versions v on v.id = r.version_id
    where r.id = catalog_recipe_ingredients.recipe_id and v.status = 'published'
  ));

revoke all on public.food_catalog_sources, public.food_catalog_versions,
  public.catalog_foods, public.catalog_food_nutrients, public.catalog_food_portions,
  public.catalog_recipes, public.catalog_recipe_ingredients from public, anon, authenticated, service_role;
grant select on public.food_catalog_sources, public.food_catalog_versions,
  public.catalog_foods, public.catalog_food_nutrients, public.catalog_food_portions,
  public.catalog_recipes, public.catalog_recipe_ingredients to authenticated;

comment on table public.food_catalog_sources is
  'Operator-maintained source rights and provenance; no production source is seeded by this migration.';
comment on table public.food_catalog_versions is
  'Immutable source snapshot/version metadata; publication requires a separate rights and quality review.';
comment on table public.catalog_foods is
  'Shared catalogue rows; synthetic development fixtures must never be promoted here.';
-- Offline ingestion can stage catalogue-only records. It cannot change source
-- rights status, publish versions, or access user-owned nutrition/workout data.
create policy catalog_sources_ingest_read
  on public.food_catalog_sources for select to platecoach_catalog_ingest using (true);
create policy catalog_sources_ingest_stage
  on public.food_catalog_sources for insert to platecoach_catalog_ingest
  with check (rights_status = 'review_required');
create policy catalog_versions_ingest_read
  on public.food_catalog_versions for select to platecoach_catalog_ingest using (true);
create policy catalog_versions_ingest_stage
  on public.food_catalog_versions for insert to platecoach_catalog_ingest
  with check (status = 'staged');
create policy catalog_foods_ingest_read
  on public.catalog_foods for select to platecoach_catalog_ingest using (true);
create policy catalog_foods_ingest_stage
  on public.catalog_foods for insert to platecoach_catalog_ingest
  with check (exists (
    select 1 from public.food_catalog_versions v
    where v.id = catalog_foods.version_id and v.status = 'staged'
  ));
create policy catalog_food_nutrients_ingest_read
  on public.catalog_food_nutrients for select to platecoach_catalog_ingest using (true);
create policy catalog_food_nutrients_ingest_stage
  on public.catalog_food_nutrients for insert to platecoach_catalog_ingest
  with check (exists (
    select 1 from public.catalog_foods f
    join public.food_catalog_versions v on v.id = f.version_id
    where f.id = catalog_food_nutrients.food_id and v.status = 'staged'
  ));
create policy catalog_food_portions_ingest_read
  on public.catalog_food_portions for select to platecoach_catalog_ingest using (true);
create policy catalog_food_portions_ingest_stage
  on public.catalog_food_portions for insert to platecoach_catalog_ingest
  with check (exists (
    select 1 from public.catalog_foods f
    join public.food_catalog_versions v on v.id = f.version_id
    where f.id = catalog_food_portions.food_id and v.status = 'staged'
  ));
create policy catalog_recipes_ingest_read
  on public.catalog_recipes for select to platecoach_catalog_ingest using (true);
create policy catalog_recipes_ingest_stage
  on public.catalog_recipes for insert to platecoach_catalog_ingest
  with check (exists (
    select 1 from public.food_catalog_versions v
    where v.id = catalog_recipes.version_id and v.status = 'staged'
  ));
create policy catalog_recipe_ingredients_ingest_read
  on public.catalog_recipe_ingredients for select to platecoach_catalog_ingest using (true);
create policy catalog_recipe_ingredients_ingest_stage
  on public.catalog_recipe_ingredients for insert to platecoach_catalog_ingest
  with check (exists (
    select 1 from public.catalog_recipes r
    join public.food_catalog_versions v on v.id = r.version_id
    where r.id = catalog_recipe_ingredients.recipe_id and v.status = 'staged'
  ));

grant usage on schema public to platecoach_catalog_ingest;
grant select, insert on public.food_catalog_sources, public.food_catalog_versions,
  public.catalog_foods, public.catalog_food_nutrients, public.catalog_food_portions,
  public.catalog_recipes, public.catalog_recipe_ingredients to platecoach_catalog_ingest;
