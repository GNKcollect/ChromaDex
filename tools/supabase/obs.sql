-- Compteur pour OBS (prismadex.app/obs/<clé>) : à lancer UNE fois par le propriétaire
-- dans Supabase → SQL Editor → New query → coller tout ce fichier → Run.
-- Sans danger si on le relance.
--
-- Fonctionnement :
-- * L'appli crée une ligne (obs_new) et garde chez elle la clé du lien (id) et une clé d'écriture (wk).
-- * À chaque changement d'une shasse, elle écrit les shasses en cours avec la clé d'écriture (obs_set)
--   et les envoie aussi en direct (Realtime Broadcast, canal « obs-<id> ») pour un affichage immédiat.
-- * La page OBS lit la dernière version (obs_get) puis écoute le canal en direct.
-- * Personne ne lit ni n'écrit la table directement : tout passe par ces 4 fonctions.
-- * Contenu : seulement les shasses en cours (Pokémon, jeu, méthode, rencontres, chrono, phases).

create table if not exists public.obs (
  id uuid primary key default gen_random_uuid(),
  wk uuid not null default gen_random_uuid(),
  data jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.obs drop constraint if exists obs_data_size;
alter table public.obs add constraint obs_data_size check (pg_column_size(data) < 16000);
create index if not exists obs_updated on public.obs (updated_at);

alter table public.obs enable row level security;   -- aucune règle : accès direct refusé à tous
revoke all on public.obs from anon, authenticated;

-- Nouveau lien. Fait aussi le ménage : liens inutilisés depuis 90 jours effacés.
-- Garde-fous : au plus 60 nouveaux liens par minute pour tout le site, 10 000 liens en tout, 16 Ko par lien.
create or replace function public.obs_new() returns json
language plpgsql security definer set search_path = '' as $$
declare r public.obs;
begin
  delete from public.obs where updated_at < now() - interval '90 days';
  if (select count(*) from public.obs where created_at > now() - interval '1 minute') >= 60 then
    raise exception 'trop de liens créés, réessaie dans une minute';
  end if;
  if (select count(*) from public.obs) >= 10000 then   -- au plus 10 000 liens (place prise dans la base : 160 Mo au pire)
    raise exception 'trop de liens OBS sur le serveur';
  end if;
  insert into public.obs default values returning * into r;
  return json_build_object('id', r.id, 'wk', r.wk);
end $$;

-- Écrit les shasses (seulement avec la bonne clé d'écriture).
create or replace function public.obs_set(k uuid, w uuid, d jsonb) returns boolean
language plpgsql security definer set search_path = '' as $$
begin
  update public.obs set data = d, updated_at = now() where id = k and wk = w;
  return found;
end $$;

-- Lit les shasses d'un lien (page OBS).
create or replace function public.obs_get(k uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select data from public.obs where id = k;
$$;

-- Supprime un lien (bouton « Supprimer le lien » de l'appli).
create or replace function public.obs_del(k uuid, w uuid) returns boolean
language plpgsql security definer set search_path = '' as $$
begin
  delete from public.obs where id = k and wk = w;
  return found;
end $$;

revoke execute on function public.obs_new(), public.obs_set(uuid, uuid, jsonb), public.obs_get(uuid), public.obs_del(uuid, uuid) from public;
grant execute on function public.obs_new(), public.obs_set(uuid, uuid, jsonb), public.obs_get(uuid), public.obs_del(uuid, uuid) to anon, authenticated;
