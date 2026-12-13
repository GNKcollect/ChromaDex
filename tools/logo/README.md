# Logo PrismaDex

Logo en pixel art dessiné par l'auteur de PrismaDex (anciens noms : ShinyDex, puis ChromaDex) : un carnet avec l'étincelle shiny, « PRISMA » en orange et « DEX » de la couleur du carnet.

- `prismadex-fond-sombre.svg` : carnet et « DEX » en #f4f4f4 (pour un fond sombre).
- `prismadex-fond-clair.svg` : carnet et « DEX » en #1b1b1b (pour un fond clair).
- `symbole-fond-*.svg` : le carnet seul, dans un carré.
- Orange : #ff8c1d. Fichiers = exports Illustrator de l'auteur (14/12/2026, nouveau nom PrismaDex). Dans l'appli, le SVG de l'en-tête en est tiré (classes remplacées par `fill`, cadre resserré au contenu : viewBox `62.95 54.87 1825.25 293.59`).

Dans l'appli : le logo est écrit directement dans `docs/index.html` (en-tête `#home .lgo`, `fill="currentColor"` pour le carnet et « DEX », couleur `--logo` en thème sombre, `--ink` en thème clair ; hauteurs 64 / 48 / 40 / 32 px, multiples de 8 pour des pixels nets). Les images de partage le dessinent avec `lgDraw()`.

Icônes (favicon, appli installée, Apple) : `cd tools/logo && node icones.js` (Playwright) réécrit `docs/favicon.png`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png` : carnet blanc + étincelle orange sur fond #1b1b1b.

Favicon `docs/favicon.svg` : tiré de `favicon-fond-blanc.svg` (export de l'auteur), fond transparent, carnet #1b1b1b sur onglet clair et #f4f4f4 sur onglet sombre (`prefers-color-scheme` dans le SVG). `favicon-fond-noir.svg` = la version claire.

**Changer une icône** : monter le `?v=N` des adresses (index.html, confidentialite.html, manifest.webmanifest, `SHELL` de sw.js), sinon navigateurs et appli installée gardent l'ancienne image en cache.
