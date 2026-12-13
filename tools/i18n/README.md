# Version anglaise de ChromaDex

L'appli est écrite en français. En anglais, `docs/en-data.js` (dictionnaire) et `docs/en.js` (moteur) traduisent **à l'affichage** tout ce que la page montre : textes, infobulles (`title`), `placeholder`, `aria-label`, textes dessinés dans les images de partage (canvas) et listes de saisie (talents, attaques, lieux).
Les **données restent en français** (captures, parties, shasses, export .json, Google Drive) : un appareil en français et un en anglais partagent les mêmes données. Au moment d'enregistrer une capture, les champs Talent, Attaques et Lieu tapés en anglais sont remis en français (`I18N.back`).

## Langue
- Clé `shinydex-lang` (`fr` / `en`). Sans choix : anglais si le navigateur n'est pas en français **et** qu'aucune donnée ChromaDex n'existe encore (les utilisateurs actuels restent en français).
- Interrupteur à drapeaux `#lgb` (`data-act="lang"`) à côté de l'interrupteur nuit / jour : enregistre la langue et recharge la page.
- `LG` (langue, petit script en tête de page), `LGL` (`en-US` / `fr-FR`, dates et nombres).

## Fichiers
- `build_en.py` : noms officiels anglais des termes du jeu (Pokémon, attaques, talents, natures, types, balls, lieux, jeux) tirés des CSV de PokeAPI (licence BSD), par numéro ou par nom français. Corrections à la main dans `FIX`. Les noms d'attaques d'avant la 8e génération passent par `MVREN`.
  `python3 -I build_en.py <tables.json> <dossier csv PokeAPI> ../../docs/lieux.json > en_terms.json`
  (`tables.json` = `P`, `MV`, `AB5`, `NAT`, `TY`, `BALL3/4`, `LOC3/4/5`, `MVREN`, `MV5`, `GAMES` lus dans la page avec Playwright.)
- `ui/*.json` : textes de l'interface traduits à la main, `{"texte français": "English text"}`.
- `build_enjs.py` : écrit `docs/en-data.js` (`g` = termes du jeu, `ty` = types et formes, `t` = interface). **À relancer après chaque modification** de `ui/*.json` ou `en_terms.json`.

## Écrire une traduction
- La clé = le texte **exactement** comme affiché, espaces multiples réduits à un seul, espaces insécables remplacés par des espaces, sans espace au début ni à la fin.
- `{}` = partie variable (nombre, nom…), remise dans l'ordre ; `{0}`, `{1}` pour changer l'ordre (« {} décembre {} » → « December {0}, {1} »). La partie variable est elle-même traduite (nom de jeu, de Pokémon…).
- Un texte coupé par du gras (`<b>`) ou un lien = plusieurs morceaux, chacun traduit à part.
- Pluriels : une clé par forme (« 1 capture sans date… », « {} captures sans date… »).
- Ce qui n'est pas trouvé en entier est découpé en phrases, puis en morceaux de liste (« · », « , », « / »). Un texte non traduit reste en français, rien ne casse.

## Vérifier
Script Playwright : ouvrir la page avec `localStorage['shinydex-lang']='en'`, ouvrir chaque fenêtre, puis lire `I18N.miss` (textes vus mais non traduits ; les mots anglais ou saisis par l'utilisateur y apparaissent aussi, ce n'est pas grave).

**Nouveau texte dans l'appli (nouvelle fonctionnalité, note de mise à jour `NEWS`, page Bienvenue `WEL`) : ajouter sa traduction dans `ui/*.json` puis relancer `build_enjs.py`.**
