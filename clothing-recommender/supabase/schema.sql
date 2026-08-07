-- Supabase Postgres Schema and RLS Policies for Clothing Recommender
-- Run this in your Supabase SQL Editor

-- 1. Create Tables
create table if not exists profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  name text,
  gender text,
  age int,
  role text default 'user' check (role in ('user','admin')),
  created_at timestamptz default now()
);

create table if not exists products (
  id bigint generated always as identity primary key,
  product_name text not null,
  category text,
  brand text,
  color text,
  size text,
  price numeric(10,2),
  description text,
  image_url text,
  created_at timestamptz default now()
);

create table if not exists purchase_history (
  id bigint generated always as identity primary key,
  user_id uuid references auth.users(id) on delete cascade,
  product_id bigint references products(id) on delete cascade,
  purchase_date timestamptz default now()
);

create table if not exists wishlist (
  id bigint generated always as identity primary key,
  user_id uuid references auth.users(id) on delete cascade,
  product_id bigint references products(id) on delete cascade,
  created_at timestamptz default now(),
  unique (user_id, product_id)
);

create table if not exists ratings (
  id bigint generated always as identity primary key,
  user_id uuid references auth.users(id) on delete cascade,
  product_id bigint references products(id) on delete cascade,
  rating smallint check (rating between 1 and 5),
  created_at timestamptz default now(),
  unique (user_id, product_id)
);

create table if not exists interactions (
  id bigint generated always as identity primary key,
  user_id uuid references auth.users(id) on delete cascade,
  product_id bigint references products(id) on delete cascade,
  interaction_type text check (interaction_type in ('view','click','search')),
  created_at timestamptz default now()
);

-- 2. Enable Row Level Security (RLS)
alter table profiles enable row level security;
alter table wishlist enable row level security;
alter table ratings enable row level security;
alter table purchase_history enable row level security;
alter table interactions enable row level security;
alter table products enable row level security;

-- 3. Define Policies
-- Profiles: users manage their own rows
create policy "own profile" on profiles for select using (auth.uid() = id);
create policy "update own profile" on profiles for update using (auth.uid() = id);

-- Wishlist: users manage their own items
create policy "own wishlist" on wishlist for all using (auth.uid() = user_id);

-- Ratings: users manage their own ratings
create policy "own ratings" on ratings for all using (auth.uid() = user_id);

-- Purchase History: users can read their own purchases
create policy "own purchase history" on purchase_history for select using (auth.uid() = user_id);

-- Interactions: users manage their own interaction logs
create policy "own interactions" on interactions for all using (auth.uid() = user_id);

-- Products: everyone can read, only admins can write
create policy "public read products" on products for select using (true);
create policy "admin write products" on products for insert with check (
  exists (select 1 from profiles where id = auth.uid() and role = 'admin')
);
create policy "admin update products" on products for update using (
  exists (select 1 from profiles where id = auth.uid() and role = 'admin')
);
create policy "admin delete products" on products for delete using (
  exists (select 1 from profiles where id = auth.uid() and role = 'admin')
);

-- Trigger to automatically create a profile entry when a new user signs up via Supabase Auth
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer set search_path = public
as $$
begin
  insert into public.profiles (id, name)
  values (new.id, new.raw_user_meta_data->>'name');
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure public.handle_new_user();
