# Cartouches 3D

Images des 37 cartouches (vue de 3/4 : `yaw=22&pitch=16`, sans ombre), rangées dans `docs/c/<jeu>.webp`
(recadrées puis réduites à 40 %, WebP qualité 88). Même angle, même lumière et même échelle réelle pour toutes.

| Jeux | Méthode |
|---|---|
| Rouge, Bleu, Jaune, Or, Argent | modèle 3D Game Boy (`modeles/gb.glb`) + étiquette de la photo |
| Diamant, Perle, Platine, HeartGold, SoulSilver, Noire, Blanche, Noire 2, Blanche 2 | modèle 3D carte DS (`modeles/ds.glb`) + étiquette de la photo |
| X, Y, Rubis Oméga, Saphir Alpha, Soleil, Lune, Ultra-Soleil, Ultra-Lune | modèle 3D carte 3DS (`modeles/3ds.glb`) + étiquette de la photo (`etiquettes3ds.py`) |
| Let’s Go Pikachu / Évoli, Épée, Bouclier, Diamant Étincelant, Perle Scintillante, Légendes Arceus, Écarlate, Violet | modèle 3D cartouche Switch (`modeles/switch.glb`) + étiquette des photos envoyées par l’utilisateur (`photos/sw_*`, `etiquettes_switch_photos.py`) |
| Rubis, Saphir, Émeraude, Rouge Feu, Vert Feuille, Cristal | photo redressée mise en volume (contour type), car le modèle GBA trouvé était trop sommaire et Cristal est transparente (Game Boy Color, sans encoche) |

`etiquettes_switch.py` (ancienne étiquette maison : couleur du jeu + mascotte shiny) gardé au cas où ; Légendes Z-A : `photos/sw_legendesza.webp` (coins dans `etiquettes_switch_photos.py`). three.js vient d’unpkg : si le site est bloqué, le servir depuis une copie npm (`page.route`).

## Refaire les images
Dépendances : Python (opencv-python-headless, numpy, Pillow), Node + Playwright. Les pages de rendu chargent three.js 0.170 depuis unpkg.

1. `python3 build.py` : redresse les photos de `photos/` (coins relevés à la main dans `Q`, sur la photo réduite à 800 px) → `work/flat/`, et calcule les contours types (`templates.json`).
2. `python3 finalize.py` : photos en volume (GBA, Cristal) → `work/r_<jeu>/` ; couleurs et translucidité dans `couleurs.json`.
3. `python3 etiquettes.py` : étiquettes pour les modèles 3D → `work/m3d/`.
4. `python3 -m http.server 8090` dans ce dossier, puis :
   - photo en volume : `node batch.js rubis,cristal "yaw=22&pitch=16&s=1100&dist=18&shadow=0"` → `work/out/`
   - Game Boy : `node shot3.js '[["f=modeles/gb.glb&keep=GBA_Cartridge_Yellow&ry=-90&cm=6.5&yaw=22&pitch=16&s=1100&dist=18&shadow=0&lab=work/m3d/lab_rouge.png&col=c82323&body=GBA_Cartridge","work/out/rouge.png"]]'`
     (Or et Argent : ajouter `&met=0.3` pour l'effet pailleté)
   - 3DS : `python3 etiquettes3ds.py`, puis `node shot3.js '[["f=modeles/3ds.glb&rx=90&cm=3.5&yaw=22&pitch=16&s=1100&dist=18&shadow=0&lab=work/m3d/lab3_soleil.png&labmesh=lambert2","work/out/soleil.png"]]'`
   - Switch : `python3 etiquettes_switch_photos.py` (jeux avec photo) et `python3 etiquettes_switch.py <dossier des illustrations PokeAPI other/official-artwork/shiny>`, puis `node shot3.js '[["f=modeles/switch.glb&ry=180&cm=3.1&yaw=22&pitch=16&s=1100&dist=18&shadow=0&lab=work/m3d/labs_epee.png&labmesh=texture_texture_0","work/out/epee.png"]]'`
   - DS : `node shot3.js '[["f=modeles/ds.glb&rx=90&cm=3.5&yaw=22&pitch=16&s=1100&dist=18&shadow=0&lab=work/m3d/lab_diamant.png&labmesh=Object_4&col=2d2d2f&body=Object_[67]","work/out/diamant.png"]]'`
5. Recadrer (zone non transparente), réduire à 40 %, enregistrer en WebP dans `docs/c/`.

## Crédits (licence CC-BY 4.0, à citer dans l'appli)
- Cartouche Game Boy : « GameBoy Cartridges (Pokemon, Zelda, Kirby) » par **c4m5ron** — https://sketchfab.com/3d-models/gameboy-cartridges-pokemon-zelda-kirby-80d1aac44e244074a8afec49eb236405
- Carte DS : « Nintendo DS Cartridge » par **Pcwer** — https://sketchfab.com/3d-models/nintendo-ds-cartridge-364e487e31fd4135b6c6941a0ffaba82
- Carte 3DS : « 3DS Cartridge » par **SGLilac** — https://sketchfab.com/3d-models/3ds-cartridge-e075af04a56f4d31bbd7d92365f1d8fc
- Cartouche Switch : « Nintendo Switch Cartridge » par **crocoman2019** — https://sketchfab.com/3d-models/nintendo-switch-cartridge-94e7c74e664849d490f136cb8acca86a
Modèles modifiés : couleur du plastique et étiquette remplacées.

unpkg.com bloqué ? `npm i three@0.170.0` dans un dossier, lien `work/three` vers `node_modules/three`, et copie de `m3d.html` avec `./three/` dans l’importmap.
