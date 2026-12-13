# Logo ShinyDex

Logo en pixel art dessiné par l'auteur de ShinyDex : un carnet avec l'étincelle shiny, « SHINY » en orange et « DEX » de la couleur du carnet.

- `shinydex-fond-sombre.svg` : carnet et « DEX » en #f4f4f4 (pour un fond sombre).
- `shinydex-fond-clair.svg` : carnet et « DEX » en #1b1b1b (pour un fond clair).
- `symbole-fond-*.svg` : le carnet seul, dans un carré.
- Orange : #ff8c1d. Les fichiers viennent des exports Illustrator de l'auteur, nettoyés (formes hors du cadre retirées, cadre resserré).

Dans l'appli : le logo est écrit directement dans `docs/index.html` (en-tête `#home .lgo`, `fill="currentColor"` pour le carnet et « DEX », couleur `--logo` en thème sombre, `--ink` en thème clair ; hauteurs 64 / 48 / 40 / 32 px, multiples de 8 pour des pixels nets). Les images de partage le dessinent avec `lgDraw()`.

Icônes (favicon, appli installée, Apple) : `cd tools/logo && node icones.js` (Playwright) réécrit `docs/favicon.svg`, `favicon.png`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png` : carnet blanc + étincelle orange sur fond #1b1b1b.
