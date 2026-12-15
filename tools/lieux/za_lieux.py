"""Ajoute les lieux de Légendes Z-A à docs/lieux.json (PokeAPI n'a pas ses rencontres).
Données : za.json (Pokémon sauvages de chaque lieu, d'après Serebii ; noms français de Poképédia).
À relancer après build_lieux.py :  python3 za_lieux.py   (idempotent)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, '..', '..', 'docs', 'lieux.json')
L = json.load(open(P)); Z = json.load(open(os.path.join(H, 'za.json')))['lieux']
G = 'Légendes Z-A'
ix = {n: k for k, n in enumerate(L['n'])}
for n in Z:
    if n not in ix: ix[n] = len(L['n']); L['n'].append(n)
L['g'][G] = sorted(ix[n] for n in Z)
E = {}
for n, sp in Z.items():
    for p in sp: E.setdefault(str(p), set()).add(ix[n])
L['e'][G] = {p: sorted(s) for p, s in sorted(E.items(), key=lambda x: int(x[0]))}
json.dump(L, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(Z), 'lieux,', len(E), 'espèces')
