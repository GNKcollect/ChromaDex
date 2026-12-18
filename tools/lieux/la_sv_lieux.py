"""Ajoute les lieux de Légendes Arceus et d'Écarlate / Violet à docs/lieux.json (PokeAPI n'a pas leurs rencontres).
Données : la_sv.json (fait par build_la_sv.py, d'après Serebii).
À relancer après build_lieux.py :  python3 la_sv_lieux.py   (idempotent)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, '..', '..', 'docs', 'lieux.json')
L = json.load(open(P)); Z = json.load(open(os.path.join(H, 'la_sv.json')))
ix = {n: k for k, n in enumerate(L['n'])}
for G in ('Légendes Arceus', 'Écarlate', 'Violet'):
    z = Z[G]
    for n in z['region']:
        if n not in ix: ix[n] = len(L['n']); L['n'].append(n)
    L['g'][G] = sorted(ix[n] for n in z['region'])
    E = {}
    for n, sp in z['lieux'].items():
        for p in sp: E.setdefault(str(p), set()).add(ix[n])
    L['e'][G] = {p: sorted(s) for p, s in sorted(E.items(), key=lambda x: int(x[0]))}
    print(G, len(z['region']), 'lieux,', len(E), 'espèces')
# noms qui ne servent plus à aucun jeu : retirés (index renumérotés)
used = sorted({i for v in L['g'].values() for i in v} | {i for g in L['e'].values() for v in g.values() for i in v})
m = {o: k for k, o in enumerate(used)}
L['n'] = [L['n'][o] for o in used]
L['g'] = {g: sorted(m[i] for i in v) for g, v in L['g'].items()}
L['e'] = {g: {p: sorted(m[i] for i in v) for p, v in e.items()} for g, e in L['e'].items()}
json.dump(L, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok')
