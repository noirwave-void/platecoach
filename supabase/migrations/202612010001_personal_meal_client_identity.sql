-- Client meal UUIDs make full-session retries idempotent. Ownership remains
-- enforced by the existing composite FK and nutrition-writer RLS policy.
grant insert (id) on public.meals to platecoach_nutrition_writer;
-- A profile display name is user supplied and separate from immutable Auth identity.
alter table public.profiles add column display_name text
  check (display_name is null or length(btrim(display_name)) between 1 and 100);
