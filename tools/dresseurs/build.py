"""Atlas des sprites de dresseurs (image du profil public).
Liste : dresseurs.json = [[fichier Showdown, nom français (vérifié sur Poképédia), nom anglais, catégorie h/r/m/p/c]].
Sprites : https://play.pokemonshowdown.com/sprites/trainers/<fichier>.png (80 × 80), téléchargés dans raw/dresseurs/.
Sortie : docs/t/dresseurs.webp (16 colonnes) et la table TRN remplacée dans docs/index.html.
Usage : python3 build.py   (télécharge ce qui manque)"""
import json, os, re, urllib.request
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..', 'raw', 'dresseurs'); os.makedirs(R, exist_ok=True)
L = json.load(open(os.path.join(H, 'dresseurs.json')))
C = 16; A = Image.new('RGBA', (C * 80, ((len(L) + C - 1) // C) * 80))
for i, (f, fr, en, c) in enumerate(L):
    p = os.path.join(R, f + '.png')
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request('https://play.pokemonshowdown.com/sprites/trainers/' + f + '.png', headers={'User-Agent': 'Mozilla/5.0'})).read())
    A.paste(Image.open(p).convert('RGBA').resize((80, 80), Image.NEAREST), (i % C * 80, i // C * 80))
out = os.path.join(H, '..', '..', 'docs', 't', 'dresseurs.webp')
A.save(out, lossless=True, method=6)
js = 'const TRN=' + json.dumps([[re.sub(r'-(gen\d+|s|lgpe|professor)$', '', f), fr, en, c] for f, fr, en, c in L], ensure_ascii=False, separators=(',', ':')) + ';'
p = os.path.join(H, '..', '..', 'docs', 'index.html'); s = open(p).read()
assert len(re.findall(r'\nconst TRN=.*?;\n', s)) == 1
s = re.sub(r'\nconst TRN=.*?;\n', lambda m: '\n' + js + '\n', s, count=1); open(p, 'w').write(s)
print('ok', len(L), os.path.getsize(out), 'octets')
