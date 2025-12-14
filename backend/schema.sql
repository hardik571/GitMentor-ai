-- Enable UUID extension if not enabled
create extension if not exists "uuid-ossp";

-- 1. USERS TABLE (Extends Supabase Auth)
-- This table automatically updates when a user signs up via Supabase Auth
create table public.profiles (
  id uuid references auth.users not null primary key,
  email text,
  full_name text,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Trigger to create a profile entry when a new user signs up
create or replace function public.handle_new_user() 
returns trigger as $$
begin
  insert into public.profiles (id, email, full_name)
  values (new.id, new.email, new.raw_user_meta_data->>'full_name');
  return new;
end;
$$ language plpgsql security definer;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure public.handle_new_user();


-- 2. ANALYSIS HISTORY TABLE
create table public.analysis_history (
  id uuid default uuid_generate_v4() primary key,
  user_id uuid references auth.users(id) not null,
  repo_url text not null,
  score integer,
  summary text,
  roadmap jsonb,  -- Stores the roadmap steps as a JSON array
  status text default 'pending', -- 'pending', 'completed', 'failed'
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- 3. ANALYSIS METRICS TABLE
create table public.analysis_metrics (
  id uuid default uuid_generate_v4() primary key,
  analysis_id uuid references public.analysis_history(id) on delete cascade not null,
  metric_name text not null,
  metric_value text, -- Can store numbers as text or use a variant type if needed
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Row Level Security (RLS) Policies (Basic)

-- Profiles
alter table public.profiles enable row level security;
create policy "Public profiles are viewable by everyone." on public.profiles for select using (true);
create policy "Users can update own profile." on public.profiles for update using (auth.uid() = id);

-- Analysis History
alter table public.analysis_history enable row level security;
create policy "Users can view own analysis history." on public.analysis_history for select using (auth.uid() = user_id);
create policy "Users can insert own analysis." on public.analysis_history for insert with check (auth.uid() = user_id);

-- Analysis Metrics
alter table public.analysis_metrics enable row level security;
create policy "Users can view metrics linked to their analysis." on public.analysis_metrics for select using (
  exists (
    select 1 from public.analysis_history 
    where id = analysis_metrics.analysis_id 
    and user_id = auth.uid()
  )
);
