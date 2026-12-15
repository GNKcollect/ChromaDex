"""Centrage des images fixes 3D (atlas docs/p/xs.png, table XS).
Mesure le contenu visible de chaque image (alpha > 24) et écrit dans docs/index.html
  const XSO={clé:[dx,dy]};  dx = vide à gauche − vide à droite, dy = vide en haut − vide en bas (pixels de l'image)
spr() décale l'image de −d/2 (à l'échelle de la case) pour mettre le Pokémon au milieu de la carte.
À relancer si on refait p/xs.png :  python3 tools/centrage/xs_centre.py  (depuis la racine du dépôt)."""
import re, json, io
from PIL import Image
P = 'docs/index.html'
s = open(P, encoding='utf-8').read()
XS = json.loads(re.search(r'XS=(\{"1".*?\});', s).group(1))
b = open('docs/p/xs.png', 'rb').read()
out = {}
for k, (o, l) in XS.items():
    im = Image.open(io.BytesIO(b[o:o + l])).convert('RGBA'); w, h = im.size
    bb = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
    if not bb: continue
    dx, dy = bb[0] - (w - bb[2]), bb[1] - (h - bb[3])
    # en pixels d'une case de 96 px, arrondi ; on ignore les écarts de moins de 2 px
    fx, fy = round(dx * 96 / w), round(dy * 96 / h)
    if abs(fx) >= 2 or abs(fy) >= 2: out[k] = [fx, fy]
line = 'const XSO=' + json.dumps(out, separators=(',', ':')) + ';/* centrage des images fixes 3D : tools/centrage/xs_centre.py */'
if re.search(r'^const XSO=.*$', s, re.M):
    s = re.sub(r'^const XSO=.*$', lambda m: line, s, count=1, flags=re.M)
else:
    s = s.replace("ANS.x=[PX,'x',1];\n", "ANS.x=[PX,'x',1];\n" + line + "\n", 1)
open(P, 'w', encoding='utf-8').write(s)
print(len(out), 'images décalées')
