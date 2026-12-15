-- PrismaDex : profils publics (à coller une fois dans Supabase → SQL Editor → Run).
-- Une ligne par compte. Seul ce que la personne publie est ici ; tout le reste reste dans son navigateur.
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  slug text not null unique check (slug ~ '^[a-z0-9][a-z0-9_-]{2,23}$'),
  name text not null check (char_length(name) between 1 and 40),
  avatar text check (avatar is null), -- plus jamais d’image envoyée (16/12/2026) : colonne gardée vide
  twitch text check (twitch is null or twitch ~ '^[A-Za-z0-9_]{3,25}$'),
  data jsonb not null default '{}'::jsonb check (octet_length(data::text) < 1500000),
  public boolean not null default false,
  updated_at timestamptz not null default now()
);

alter table public.profiles enable row level security;

-- Lecture : tout le monde voit les profils publiés ; chacun voit le sien.
drop policy if exists "profils lisibles" on public.profiles;
create policy "profils lisibles" on public.profiles for select
  using (public or (select auth.uid()) = id);
-- Écriture : chacun ne crée, modifie et supprime que sa propre ligne.
drop policy if exists "creer le sien" on public.profiles;
create policy "creer le sien" on public.profiles for insert to authenticated
  with check ((select auth.uid()) = id);
drop policy if exists "modifier le sien" on public.profiles;
create policy "modifier le sien" on public.profiles for update to authenticated
  using ((select auth.uid()) = id) with check ((select auth.uid()) = id);
drop policy if exists "supprimer le sien" on public.profiles;
create policy "supprimer le sien" on public.profiles for delete to authenticated
  using ((select auth.uid()) = id);

revoke all on public.profiles from anon, authenticated;
grant select on public.profiles to anon, authenticated;
grant insert, update, delete on public.profiles to authenticated;

-- Date de mise à jour posée par le serveur (pas par le navigateur).
create or replace function public.profiles_touch() returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at = now(); return new; end $$;
drop trigger if exists profiles_touch on public.profiles;
create trigger profiles_touch before insert or update on public.profiles
  for each row execute function public.profiles_touch();

-- « Supprimer mon compte » : efface le compte de la personne connectée (et son profil, par cascade).
create or replace function public.delete_me() returns void language sql security definer set search_path = '' as $$
  delete from auth.users where id = (select auth.uid());
$$;
revoke execute on function public.delete_me() from public, anon;
grant execute on function public.delete_me() to authenticated;

-- 16/12/2026 : plus aucune image envoyée par les utilisateurs (photo de profil = personnage des jeux).
-- Pour une base déjà créée : vide la colonne avatar et la bloque (sans danger si on relance).
update public.profiles set avatar = null where avatar is not null;
alter table public.profiles drop constraint if exists profiles_avatar_check;
alter table public.profiles add constraint profiles_avatar_check check (avatar is null);

-- 15/12/2026 (audit) : garde-fou côté serveur sur l'adresse du profil public (le site refuse déjà ces mots).
-- À lancer par le propriétaire dans l'éditeur SQL de Supabase (sans danger si on relance).
alter table public.profiles drop constraint if exists profiles_slug_words;
alter table public.profiles add constraint profiles_slug_words
  check (slug !~* '(nazi|hitler|nigg|negre|fagg|pedo|porn|salope|connard|encule|putain|bougnoul)') not valid;
