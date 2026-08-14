-- ============================================================
-- App de finanzas Uber / InDriver — Supabase Schema
-- Ejecutar en el SQL Editor del mismo proyecto de Supabase
-- que usa nexum-web (comparte las credenciales VITE_SUPABASE_*).
--
-- Requiere Supabase Auth (email + contraseña) habilitado en
-- Authentication > Providers > Email. Cada usuario autenticado
-- solo puede ver y modificar sus propios registros (RLS).
-- ============================================================

-- 1. Ingresos diarios por plataforma
create table if not exists conductor_ingresos (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  fecha date not null,
  plataforma text not null check (plataforma in ('uber', 'indriver')),
  monto numeric(10,2) not null check (monto >= 0),
  nota text,
  created_at timestamptz default now()
);

-- 2. Gastos diarios por categoría
create table if not exists conductor_gastos (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  fecha date not null,
  categoria text not null check (categoria in ('Gasolina', 'Mantenimiento', 'Comida', 'Peajes', 'Lavado', 'Otro')),
  monto numeric(10,2) not null check (monto >= 0),
  nota text,
  created_at timestamptz default now()
);

-- 3. Índices para las consultas por usuario + rango de fechas
create index if not exists conductor_ingresos_user_fecha_idx on conductor_ingresos (user_id, fecha desc);
create index if not exists conductor_gastos_user_fecha_idx on conductor_gastos (user_id, fecha desc);

-- 4. Row Level Security: cada usuario solo ve y edita lo suyo
alter table conductor_ingresos enable row level security;
alter table conductor_gastos enable row level security;

create policy "conductor_ingresos_select_own" on conductor_ingresos
  for select using (auth.uid() = user_id);
create policy "conductor_ingresos_insert_own" on conductor_ingresos
  for insert with check (auth.uid() = user_id);
create policy "conductor_ingresos_update_own" on conductor_ingresos
  for update using (auth.uid() = user_id);
create policy "conductor_ingresos_delete_own" on conductor_ingresos
  for delete using (auth.uid() = user_id);

create policy "conductor_gastos_select_own" on conductor_gastos
  for select using (auth.uid() = user_id);
create policy "conductor_gastos_insert_own" on conductor_gastos
  for insert with check (auth.uid() = user_id);
create policy "conductor_gastos_update_own" on conductor_gastos
  for update using (auth.uid() = user_id);
create policy "conductor_gastos_delete_own" on conductor_gastos
  for delete using (auth.uid() = user_id);
