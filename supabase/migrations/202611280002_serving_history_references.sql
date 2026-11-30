-- Forward-only local draft. Preserve old rows/FKs and every nutrition snapshot.
alter table public.meal_items
  add column serving_release_id uuid,
  add column serving_source_key text,
  add column serving_source_food_id text,
  add constraint meal_items_serving_food_fkey
    foreign key (serving_release_id, serving_source_key, serving_source_food_id)
    references public.serving_foods(release_id, source_key, source_food_id)
    match full on delete restrict,
  add constraint meal_items_serving_exclusive_ck check (
    serving_release_id is null or
    (catalog_food_id is null and catalog_version_id is null and custom_food_id is null)
  );
-- Existing meal source constraint allows the all-legacy-NULL case, so no old
-- constraint or snapshot needs replacement for serving-backed items.
create index meal_items_serving_reference_idx on public.meal_items
  (serving_release_id, serving_source_key, serving_source_food_id)
  where serving_release_id is not null;

alter table public.recommendation_impressions
  add column serving_release_id uuid references public.serving_catalog_releases(id) on delete restrict,
  add constraint recommendation_impressions_serving_owner_key unique(id,user_id,serving_release_id);
alter table public.recommendation_candidates
  alter column catalogue_version_id drop not null,
  add column serving_release_id uuid,
  add column serving_source_key text,
  add column serving_source_food_id text,
  drop constraint recommendation_candidates_candidate_kind_check,
  drop constraint recommendation_candidates_one_kind_ck,
  add constraint recommendation_candidates_kind_ck
    check(candidate_kind in ('food','recipe','serving_food')),
  add constraint recommendation_candidates_source_ck check (
    (candidate_kind='food' and food_id is not null and recipe_id is null
      and catalogue_version_id is not null and serving_release_id is null)
    or (candidate_kind='recipe' and recipe_id is not null and food_id is null
      and catalogue_version_id is not null and serving_release_id is null)
    or (candidate_kind='serving_food' and food_id is null and recipe_id is null
      and catalogue_version_id is null and serving_release_id is not null)
  ),
  add constraint recommendation_candidates_serving_food_fkey
    foreign key(serving_release_id,serving_source_key,serving_source_food_id)
    references public.serving_foods(release_id,source_key,source_food_id)
    match full on delete restrict,
  add constraint recommendation_candidates_serving_impression_fkey
    foreign key(impression_id,user_id,serving_release_id)
    references public.recommendation_impressions(id,user_id,serving_release_id)
    on delete cascade;
create index recommendation_candidates_serving_reference_idx on public.recommendation_candidates
  (serving_release_id,serving_source_key,serving_source_food_id) where serving_release_id is not null;

-- Snapshot writers need catalogue reads; no extra user-table or update grants.
grant select on public.serving_catalog_releases, public.serving_foods to platecoach_nutrition_writer;
drop policy serving_release_read on public.serving_catalog_releases;
create policy serving_release_read on public.serving_catalog_releases
  for select to authenticated,platecoach_recommendation_reader,platecoach_nutrition_writer using (
    (status='published' or (status='retired' and (
      exists(select 1 from public.meal_items m where m.serving_release_id=serving_catalog_releases.id and m.user_id=auth.uid())
    ))) and not exists (
      select 1 from jsonb_array_elements(manifest->'sources') s where not exists (
        select 1 from public.food_catalog_sources r where r.source_key=s->>'source_key' and r.rights_status='approved'))
  );
create policy serving_release_recommendation_history on public.serving_catalog_releases
  for select to authenticated,platecoach_recommendation_reader using (
    status='retired' and exists(select 1 from public.recommendation_impressions i
      where i.serving_release_id=serving_catalog_releases.id and i.user_id=auth.uid())
    and not exists(select 1 from jsonb_array_elements(manifest->'sources') s where not exists (
      select 1 from public.food_catalog_sources r where r.source_key=s->>'source_key' and r.rights_status='approved'))
  );
drop policy serving_food_read on public.serving_foods;
create policy serving_food_read on public.serving_foods
  for select to authenticated,platecoach_recommendation_reader,platecoach_nutrition_writer using (
    exists(select 1 from public.serving_catalog_releases r where r.id=release_id
      and exists(select 1 from jsonb_array_elements(r.manifest->'sources') s where s->>'source_key'=serving_foods.source_key))
    and exists(select 1 from public.food_catalog_sources s
      where s.source_key=serving_foods.source_key and s.rights_status='approved')
    and (exists(select 1 from public.serving_catalog_releases r where r.id=release_id and r.status='published')
      or exists(select 1 from public.meal_items m where m.serving_release_id=serving_foods.release_id
        and m.serving_source_key=serving_foods.source_key and m.serving_source_food_id=serving_foods.source_food_id and m.user_id=auth.uid())
      )
  );
create policy serving_food_recommendation_history on public.serving_foods
  for select to authenticated,platecoach_recommendation_reader using (
    exists(select 1 from public.serving_catalog_releases r where r.id=release_id and r.status='retired'
      and exists(select 1 from jsonb_array_elements(r.manifest->'sources') s where s->>'source_key'=serving_foods.source_key))
    and exists(select 1 from public.food_catalog_sources s where s.source_key=serving_foods.source_key and s.rights_status='approved')
    and exists(select 1 from public.recommendation_candidates c where c.serving_release_id=serving_foods.release_id
      and c.serving_source_key=serving_foods.source_key and c.serving_source_food_id=serving_foods.source_food_id and c.user_id=auth.uid())
  );

-- No new links to retired/staged releases. Unchanged historical references can
-- survive edits/deletes and release rollover; stored totals are never recomputed.
create function public.check_new_serving_reference() returns trigger
language plpgsql security invoker set search_path=pg_catalog,public as $$
begin
  if TG_OP='UPDATE' then
    if row(new.serving_release_id,new.serving_source_key,new.serving_source_food_id)
       is not distinct from row(old.serving_release_id,old.serving_source_key,old.serving_source_food_id) then
      return new;
    end if;
  end if;
  if new.serving_release_id is not null and not exists (
    select 1 from public.serving_foods f join public.serving_catalog_releases r on r.id=f.release_id
    where f.release_id=new.serving_release_id and f.source_key=new.serving_source_key
      and f.source_food_id=new.serving_source_food_id and r.status='published'
  ) then raise exception 'New serving references require a visible published food'; end if;
  return new;
end $$;
revoke all on function public.check_new_serving_reference() from public;
grant execute on function public.check_new_serving_reference()
  to platecoach_nutrition_writer,platecoach_recommendation_reader;
create trigger meal_serving_reference_check before insert or update on public.meal_items
  for each row execute function public.check_new_serving_reference();
create trigger candidate_serving_reference_check before insert or update on public.recommendation_candidates
  for each row execute function public.check_new_serving_reference();

comment on column public.meal_items.serving_release_id is
  'Immutable source release link. Retirement preserves references and stored meal nutrient snapshots; no duplicate normalized food row required.';
