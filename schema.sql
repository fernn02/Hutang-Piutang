-- Jalankan di Supabase: SQL Editor > New query > Run
create table if not exists debts (
  id bigint generated always as identity primary key,
  person text not null,
  direction text not null check (direction in ('hutang', 'piutang')),
  amount numeric(14,0) not null check (amount > 0),
  note text default '',
  due_date date,
  is_paid boolean not null default false,
  created_at timestamptz not null default now()
);

-- Untuk tugas/latihan: matikan RLS agar anon key bisa baca-tulis.
-- (Untuk produksi, aktifkan RLS + login.)
alter table debts disable row level security;
