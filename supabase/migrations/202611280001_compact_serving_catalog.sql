-- Additive local draft; do not apply to hosted Supabase yet.
-- Full observation tables remain intact. Only this compact projection is served.
create table public.serving_catalog_releases (
  id uuid primary key,
  manifest jsonb not null check (jsonb_typeof(manifest) = 'object'
    and manifest ? 'sources' and jsonb_typeof(manifest->'sources') = 'array'
    and jsonb_array_length(manifest->'sources') > 0),
  expected_foods integer not null check (expected_foods > 0),
  status text not null default 'staged' check (status in ('staged','published','retired')),
  created_at timestamptz not null default now(),
  published_at timestamptz,
  check (status <> 'published' or published_at is not null)
);
create unique index serving_catalog_one_published_idx
  on public.serving_catalog_releases ((status)) where status = 'published';

create table public.serving_foods (
  release_id uuid not null references public.serving_catalog_releases(id),
  source_key text not null references public.food_catalog_sources(source_key),
  source_food_id text not null check (source_food_id ~ '^[0-9]+$'),
  name text not null check (btrim(name) <> ''),
  data_type text not null,
  calories_kcal numeric check (calories_kcal >= 0 and calories_kcal::text not in ('NaN','Infinity','-Infinity')),
  protein_g numeric check (protein_g >= 0 and protein_g::text not in ('NaN','Infinity','-Infinity')),
  carbohydrate_g numeric check (carbohydrate_g >= 0 and carbohydrate_g::text not in ('NaN','Infinity','-Infinity')),
  fat_g numeric check (fat_g >= 0 and fat_g::text not in ('NaN','Infinity','-Infinity')),
  additional_nutrients jsonb not null check (jsonb_typeof(additional_nutrients) = 'object'),
  energy_nutrient_id text,
  portions jsonb not null check (jsonb_typeof(portions) = 'array'),
  provenance jsonb not null check (jsonb_typeof(provenance) = 'object'),
  row_sha256 text not null check (row_sha256 ~ '^[a-f0-9]{64}$'),
  search_document tsvector generated always as (to_tsvector('simple'::regconfig, name)) stored,
  primary key (release_id, source_key, source_food_id)
);
create index serving_foods_search_idx on public.serving_foods using gin(search_document);

-- Publisher is a separate operator boundary. Ingest cannot publish or alter rows.
do $$ begin
  if not exists (select 1 from pg_roles where rolname='platecoach_catalog_publisher') then
    create role platecoach_catalog_publisher nologin nosuperuser nocreatedb nocreaterole noinherit nobypassrls;
  end if;
  if exists (select 1 from pg_roles where rolname='platecoach_catalog_publisher'
             and (rolsuper or rolbypassrls or rolcreatedb or rolcreaterole or rolinherit or rolcanlogin))
     or exists (select 1 from pg_auth_members where member=(select oid from pg_roles where rolname='platecoach_catalog_publisher')) then
    raise exception 'Unsafe catalogue publisher role';
  end if;
end $$;

create function public.check_serving_publication() returns trigger
language plpgsql security invoker set search_path = pg_catalog, public as $$
begin
  if new.status = 'published' and old.status <> 'published' then
    if (select count(*) from public.serving_foods where release_id=new.id) <> new.expected_foods then
      raise exception 'Incomplete serving release';
    end if;
    if jsonb_array_length(new.manifest->'sources') = 0 or exists (
      select 1 from jsonb_array_elements(new.manifest->'sources') s
      where not exists (select 1 from public.food_catalog_sources rights
                        where rights.source_key=s->>'source_key' and rights.rights_status='approved')
    ) then raise exception 'Serving source rights not approved'; end if;
  end if;
  return new;
end $$;
revoke all on function public.check_serving_publication() from public;
grant execute on function public.check_serving_publication() to platecoach_catalog_publisher;
create trigger serving_publication_check before update on public.serving_catalog_releases
  for each row execute function public.check_serving_publication();

alter table public.serving_catalog_releases enable row level security;
alter table public.serving_foods enable row level security;
revoke all on public.serving_catalog_releases, public.serving_foods
  from public, anon, authenticated, service_role;
grant select, insert on public.serving_catalog_releases, public.serving_foods to platecoach_catalog_ingest;
grant usage on schema public to platecoach_catalog_publisher;
grant select on public.food_catalog_sources, public.serving_catalog_releases, public.serving_foods to platecoach_catalog_publisher;
grant update(status,published_at) on public.serving_catalog_releases to platecoach_catalog_publisher;
grant select on public.serving_catalog_releases, public.serving_foods to authenticated, platecoach_recommendation_reader;

create policy serving_source_publisher_read on public.food_catalog_sources
  for select to platecoach_catalog_publisher using (true);
create policy serving_release_ingest_read on public.serving_catalog_releases
  for select to platecoach_catalog_ingest using (true);
create policy serving_release_ingest_insert on public.serving_catalog_releases
  for insert to platecoach_catalog_ingest with check (status='staged');
create policy serving_food_ingest_read on public.serving_foods
  for select to platecoach_catalog_ingest using (true);
create policy serving_food_ingest_insert on public.serving_foods
  for insert to platecoach_catalog_ingest with check (exists (
    select 1 from public.serving_catalog_releases r where r.id=release_id and r.status='staged'));
create policy serving_release_publisher_read on public.serving_catalog_releases
  for select to platecoach_catalog_publisher using (true);
create policy serving_release_publisher_update on public.serving_catalog_releases
  for update to platecoach_catalog_publisher using (true) with check (status in ('published','retired','staged'));
create policy serving_food_publisher_read on public.serving_foods
  for select to platecoach_catalog_publisher using (true);
create policy serving_release_read on public.serving_catalog_releases
  for select to authenticated, platecoach_recommendation_reader using (
    status='published' and not exists (
      select 1 from jsonb_array_elements(manifest->'sources') s where not exists (
        select 1 from public.food_catalog_sources rights
        where rights.source_key=s->>'source_key' and rights.rights_status='approved')));
create policy serving_food_read on public.serving_foods
  for select to authenticated, platecoach_recommendation_reader using (
    exists (select 1 from public.serving_catalog_releases r where r.id=release_id and r.status='published'
      and exists (select 1 from jsonb_array_elements(r.manifest->'sources') s
                  where s->>'source_key'=serving_foods.source_key))
    and exists (select 1 from public.food_catalog_sources rights
                where rights.source_key=serving_foods.source_key and rights.rights_status='approved'));

comment on table public.serving_foods is
  'Per-100g compact projection; NULL means unknown, zero means observed zero. Source version/checksum lives in release manifest. No allergen/ingredient safety assertion. Master observations retained outside serving DB.';
