-- PlateCoach Phase 2 schema. Apply with the Supabase SQL editor or Supabase CLI.
create extension if not exists pgcrypto;

create table if not exists public.profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  age integer not null check (age > 0),
  height_cm numeric(6,2) not null check (height_cm > 0),
  weight_kg numeric(6,2) not null check (weight_kg > 0),
  sex text not null check (sex in ('male', 'female')),
  activity_id text not null,
  goal_id text not null check (goal_id in ('loss', 'maintenance', 'gain')),
  target_weight_kg numeric(6,2) check (target_weight_kg is null or target_weight_kg > 0),
  updated_at timestamptz not null default now()
);

create table if not exists public.user_food (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  name text not null,
  calories numeric(8,2) not null check (calories >= 0),
  protein numeric(8,2) not null check (protein >= 0),
  carbs numeric(8,2) not null check (carbs >= 0),
  fat numeric(8,2) not null check (fat >= 0),
  created_at timestamptz not null default now()
);

create table if not exists public.meals (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  meal_date date not null default current_date,
  name text not null,
  items jsonb not null default '[]'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.weight_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  logged_date date not null,
  weight_kg numeric(6,2) not null check (weight_kg > 0),
  created_at timestamptz not null default now(),
  unique (user_id, logged_date)
);

create table if not exists public.workout_sessions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  performed_at timestamptz not null default now(),
  notes text not null default '',
  created_at timestamptz not null default now()
);

create table if not exists public.workout_exercises (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  session_id uuid not null references public.workout_sessions(id) on delete cascade,
  name text not null,
  position integer not null default 0 check (position >= 0)
);

create table if not exists public.workout_sets (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  exercise_id uuid not null references public.workout_exercises(id) on delete cascade,
  position integer not null default 0 check (position >= 0),
  reps integer not null check (reps > 0),
  weight_kg numeric(8,2) not null check (weight_kg >= 0),
  is_drop_set boolean not null default false
);

create index if not exists meals_user_date_idx on public.meals (user_id, meal_date desc);
create index if not exists workouts_user_date_idx on public.workout_sessions (user_id, performed_at desc);
create index if not exists workout_exercises_session_idx on public.workout_exercises (session_id, position);
create index if not exists workout_sets_exercise_idx on public.workout_sets (exercise_id, position);

do $$
declare table_name text;
begin
  foreach table_name in array array['profiles','user_food','meals','weight_logs','workout_sessions','workout_exercises','workout_sets'] loop
    execute format('alter table public.%I enable row level security', table_name);
    execute format('drop policy if exists %I on public.%I', table_name || '_owner_all', table_name);
    execute format(
      'create policy %I on public.%I for all using (auth.uid() = user_id) with check (auth.uid() = user_id)',
      table_name || '_owner_all', table_name
    );
  end loop;
end $$;

grant select, insert, update, delete on public.profiles, public.user_food, public.meals,
  public.weight_logs, public.workout_sessions, public.workout_exercises, public.workout_sets
  to authenticated;
