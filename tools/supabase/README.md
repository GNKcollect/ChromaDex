# Profils publics (Supabase)

Projet Supabase « PrismaDex » (organisation PrismaDex, offre gratuite, serveur Central EU – Francfort).
Adresse et clé **publique** écrites dans `docs/index.html` (`SBU`, `SBK`). La clé publique est faite pour être visible :
la sécurité repose sur les règles RLS de `schema.sql`. **Ne jamais mettre la clé secrète (`sb_secret_…` / `service_role`) dans le site.**

## Ce que fait l’appli
- Fenêtre « Ton profil » (clic sur la photo) : connexion Google / Discord / Twitch (`sbIn`, retour avec les jetons dans le `#` de l’adresse, `sbHash`), adresse `prismadex.app/u/<adresse>`, chaîne Twitch, cases « Ce qui est visible » (`SBO`, clé `shinydex-pubopt`), Publier / Mettre à jour / Retirer du public / Se déconnecter / Supprimer mon compte (`sbAct`).
- Publication = une ligne de la table `profiles` (`sbPush`) avec une copie choisie des captures (`pubData` : jamais `sv`, `imp`, `ot`, `tr`, ni les shasses). Mise à jour toute seule 8 s après chaque changement (`sbSoon`, appelé par `drvSoon`).
- Page publique : `worker.js` sert l’appli pour `/u/*` ; le 1er script de `<head>` change l’adresse en `/?u=<adresse>` (fichiers relatifs) et pose `RO` + `html.ro` ; `roLoad()` charge le profil (nettoyé par `clS`/`clPS`/`clAV`) à la place des données de la personne qui regarde ; `save`/`saveSV`/`saveHU`/`snap`/`drvSync` ne font rien en `RO` ; seules les actions de `ROK` marchent.

## Mise en place (une seule fois, dans le tableau de bord Supabase)
1. **SQL Editor** → New query → coller `schema.sql` → **Run** (« Success. No rows returned »).
2. **Authentication → URL Configuration**
   - Site URL : `https://prismadex.app`
   - Redirect URLs (Add URL) : `https://prismadex.app/**`, `https://*-prismadex.gnkcollect.workers.dev/**` (adresses d’essai des branches), `http://localhost:8771/**` (tests).
3. **Authentication → Sign In / Providers** : activer chaque service avec son identifiant et son secret. L’adresse de retour à donner à chaque service est :
   `https://aypxcxnsanlpsvrbbvzc.supabase.co/auth/v1/callback`
   - **Google** : console.cloud.google.com, projet « PrismaDex » → API et services → Identifiants → Créer des identifiants → ID client OAuth → Application Web, nom « PrismaDex – Supabase » ; Origines JavaScript : `https://prismadex.app` ; URI de redirection : l’adresse de retour ci-dessus. Copier l’ID client et le code secret dans Supabase (provider Google).
   - **Discord** : discord.com/developers/applications → New Application « PrismaDex » → OAuth2 → Redirects : l’adresse de retour → Save ; copier Client ID et Client Secret (Reset Secret) dans Supabase (provider Discord).
   - **Twitch** : dev.twitch.tv/console/apps → Register Your Application : nom « PrismaDex », OAuth Redirect URL : l’adresse de retour, catégorie « Website Integration », Client Type « Confidential » → Manage : Client ID + New Secret dans Supabase (provider Twitch).

## À savoir
- Offre gratuite : un projet sans aucune requête pendant 7 jours est mis en pause (à relancer à la main dans le tableau de bord). Les visites de profils publics comptent comme activité.
- Les secrets des services (Google, Discord, Twitch) restent dans Supabase, jamais dans le dépôt.
- Tests sans le vrai serveur : faux Supabase dans Playwright (`context.route('https://aypxcxnsanlpsvrbbvzc.supabase.co/**', …)`).

## Relier plusieurs comptes (Google, Discord, Twitch)

Supabase → Authentication → Sign In / Providers → User Signups → activer **Allow manual linking** → Save changes. Sans ça, « Relier » affiche « Relier des comptes n’est pas encore activé. ». Un compte déjà utilisé par un autre profil ne peut pas être relié (supprimer ce profil-là d’abord).

## Mise à jour du 16/12/2026 : plus d’images dans la base
La photo de profil est maintenant un personnage des jeux (aucune image envoyée). Pour que la base refuse aussi toute image envoyée sans passer par l’appli :
1. Supabase → **SQL Editor** → New query.
2. Coller ces 3 lignes (les mêmes qu’à la fin de `schema.sql`) → **Run** (« Success. No rows returned ») :
```sql
update public.profiles set avatar = null where avatar is not null;
alter table public.profiles drop constraint if exists profiles_avatar_check;
alter table public.profiles add constraint profiles_avatar_check check (avatar is null);
```
Sans danger : l’appli envoie déjà toujours `avatar = null`, et on peut relancer ces lignes.

## Compteur pour OBS (à faire une fois, avant de publier la fonctionnalité sur `main`)

L’appli peut afficher une shasse en direct dans OBS (page `prismadex.app/obs/<clé>`, à coller dans une source « Navigateur »). Il faut pour ça une petite table en plus.

1. Supabase → **SQL Editor** → **New query** → coller tout le fichier `tools/supabase/obs.sql` → **Run** (sans danger si on le relance).
2. Supabase → **Project Settings** → **Realtime** : vérifier que **« Allow public access »** (accès public aux canaux) est **activé**. C’est ce qui permet l’affichage instantané (moins d’une seconde). Si c’est coupé, le compteur marche quand même, mais avec 2 à 4 secondes de retard (la page OBS relit la base toutes les 2,5 s).

Ce qui est envoyé : seulement les shasses en cours (Pokémon, jeu, méthode, rencontres, chrono, phases), à chaque changement, sans compte. Chaque lien a une clé d’écriture gardée dans le navigateur de la personne : personne d’autre ne peut changer son compteur. Personne ne peut lire la table directement (tout passe par les fonctions `obs_new`, `obs_set`, `obs_get`, `obs_del`). Les liens inutilisés depuis 90 jours sont effacés tout seuls ; au plus 60 nouveaux liens par minute pour tout le site, 10 000 liens en tout, 16 Ko par lien (place prise dans la base : 160 Mo au pire).
