-- Read-only measurement recipe. Not executed in hosted Supabase.
-- Run only in a separately authorized environment after import/index maintenance.
select c.relname,
       pg_table_size(c.oid) as table_including_toast_bytes,
       pg_indexes_size(c.oid) as index_bytes,
       pg_total_relation_size(c.oid) as total_bytes
from pg_class c join pg_namespace n on n.oid=c.relnamespace
where n.nspname='public' and c.relname in (
  'serving_catalog_releases','serving_foods','food_catalog_sources',
  'catalog_foods','catalog_food_nutrients','catalog_food_portions'
);

select status, count(*) from public.serving_catalog_releases group by status;
select release_id, count(*) as foods,
       count(*) filter (where calories_kcal is not null and protein_g is not null
                         and carbohydrate_g is not null and fat_g is not null) as complete
from public.serving_foods group by release_id;
