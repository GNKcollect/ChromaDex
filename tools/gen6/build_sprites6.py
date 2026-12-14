#!/usr/bin/env python3
"""Sprites de X / Y / Rubis Oméga / Saphir Alpha (modèles 3D animés, PokeAPI/sprites « other/showdown », shiny, face et dos).
Usage : python3 -I build_sprites6.py <dossier des gif> <dossier csv PokeAPI> fm.json > sprites6.json
  <dossier des gif> : f/ b/ (n°.gif et n°-forme.gif), ff/ bf/ (femelles), fx/ bx/ (formes rangées sous 10001.gif…)
Écrit docs/p/x0.gif… (paquets d'animations, ≤ 8 Mo), docs/p/xs.png (1re image de chaque face, carrée, pour la grille)
et sur la sortie : {PX:{clé:[paquet,face_début,face_long,dos_début,dos_long]}, XS:{clé:[début,long]}, ANIMFIX:{xf:…,xb:…}}."""
import sys, os, io, csv, json, re, statistics, collections
import numpy as np
from PIL import Image, ImageSequence
S, D, FMJ = sys.argv[1], sys.argv[2], sys.argv[3]
OUT = os.path.join(os.path.dirname(__file__), '../../docs/p/')
FM = json.load(open(FMJ, encoding='utf8'))
nz = lambda s: s.replace('-', '').lower()
pk = {r['id']: r for r in csv.DictReader(open(f'{D}/pokemon.csv', encoding='utf8'))}
spid = {r['id']: r['identifier'] for r in csv.DictReader(open(f'{D}/pokemon_species.csv', encoding='utf8'))}
def key_of(name, x):
    """clé de l'appli (« 25 », « 25-f », « 479-heat ») d'un fichier, ou None s'il ne sert pas"""
    b = name[:-4]
    if x:  # formes rangées par numéro de Pokémon PokeAPI
        r = pk.get(b); sp = r['species_id']; f = r['identifier'][len(spid[sp]) + 1:]
        if f == 'female': return sp + '-f'
        b = sp + '-' + f
    m = re.fullmatch(r'(\d+)(?:-(.+))?', b); n, f = m.group(1), m.group(2)
    if int(n) > 721: return None
    if not f: return n
    for k, _ in FM.get(n, []):
        if k and nz(k) == nz(f): return n + '-' + k
    return None
files = {}  # clé → {'f': chemin, 'b': chemin}
for d, side, x in (('f', 'f', 0), ('b', 'b', 0), ('fx', 'f', 1), ('bx', 'b', 1), ('ff', 'f', 2), ('bf', 'b', 2)):
    for fn in sorted(os.listdir(os.path.join(S, d))):
        k = key_of(fn, x == 1)
        if k and x == 2: k = k + '-f'
        if k: files.setdefault(k, {})[side] = os.path.join(S, d, fn)
files = {k: v for k, v in files.items() if 'f' in v}
# femelle identique au mâle : pas de clé
for k in [k for k in files if k.endswith('-f') and k[:-2] in files]:
    if all(open(files[k][s], 'rb').read() == open(files[k[:-2]][s], 'rb').read() for s in files[k] if s in files[k[:-2]]): del files[k]
def anal(b):
    im = Image.open(io.BytesIO(b)); fr = []; du = []
    for f in ImageSequence.Iterator(im):
        a = np.array(f.convert('RGBA')); a[a[..., 3] == 0] = 0; fr.append(a); du.append(f.info.get('duration', 0) or 0)
    n = len(fr)
    if n < 2: return None
    f0 = fr[0]; op = f0[..., 3] > 0
    flat = (len(np.unique(f0[op][:, :3], axis=0)) <= 2) if op.any() else True
    eq = [i for i in range(1, n) if (fr[i] == f0).all()]
    dl = int((np.abs(fr[-1].astype(int) - f0.astype(int)).sum(-1) > 0).sum())
    if dl == 0 or flat: return None
    if eq and n - 1 - eq[-1] <= 3: return f't{eq[-1] + 1}'
    med = statistics.median(du[:-1]) or 33; return f'r{round(med) if du[-1] > 2 * med else 0}'
def num(k): n, _, f = k.partition('-'); return (int(n), f)
PX, XS, FIX = {}, {}, collections.defaultdict(list)
lot, buf, xs = 0, bytearray(), bytearray()
def flush():
    global lot, buf
    if buf: open(f'{OUT}x{lot}.gif', 'wb').write(buf); lot += 1; buf = bytearray()
for k in sorted(files, key=num):
    B = {sd: open(files[k][sd], 'rb').read() for sd in ('f', 'b') if sd in files[k]}
    if len(buf) + sum(map(len, B.values())) > 8_000_000: flush()  # face et dos dans le même paquet
    e = [lot]
    for side, b in B.items():
        e += [len(buf), len(b)]; buf += b
        c = anal(b)
        if c: FIX['x' + side].append(f'{k}:{c}')
    PX[k] = e
    # image fixe pour la grille : 1re image, centrée dans un carré d'au moins 96 px
    im = Image.open(files[k]['f']); im.seek(0); a = im.convert('RGBA'); w, h = a.size; s = max(w, h, 96)
    c = Image.new('RGBA', (s, s), (0, 0, 0, 0)); c.paste(a, ((s - w) // 2, (s - h) // 2))
    o = io.BytesIO(); c.quantize(256, method=Image.Quantize.FASTOCTREE) if False else None
    c.save(o, 'PNG', optimize=True); XS[k] = [len(xs), o.tell()]; xs += o.getvalue()
flush()
open(f'{OUT}xs.png', 'wb').write(xs)
json.dump({'PX': PX, 'XS': XS, 'ANIMFIX': {k: ' '.join(v) for k, v in FIX.items()}}, sys.stdout, separators=(',', ':'))
print(len(PX), 'clés,', lot, 'paquets,', len(xs) // 1024, 'Ko d’images fixes', file=sys.stderr)
