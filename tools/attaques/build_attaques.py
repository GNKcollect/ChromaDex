#!/usr/bin/env python3
"""Attaques par forme (LSF) et attaques apprises par niveau (docs/niveaux.json) pour PrismaDex, d'après les CSV PokeAPI (BSD).
Usage : tables LS MV MVX MD MVREN FM GBIT TY lues dans la page en français (voir README) > app.json
        python3 -I build_attaques.py app.json <dossier csv PokeAPI> lsf.json ../../docs/niveaux.json
        python3 -I ../gen6/inject.py lsf.json      (remplace LSF, MV, MVX, MD dans index.html)
LSF = {'<n°>-<forme>': [[masque des jeux (bits GBIT), [index MV]], …]} : liste complète des attaques d'une forme régionale /
      alternative (Goupix d'Alola…) qui n'apprend pas les mêmes attaques que la forme normale.
niveaux.json = {'<n°>' ou '<n°>-<forme>': [[masque, [niveau, index MV, niveau, index MV…]], …]} : attaques par montée de niveau
      (niveau 0 = à l'évolution), dans l'ordre du jeu."""
import sys, csv, json, collections, unicodedata, re
T = json.load(open(sys.argv[1], encoding='utf8')); D = sys.argv[2]
def rows(f): return csv.DictReader(open(f'{D}/{f}.csv', encoding='utf8'))
def nz(s): s = unicodedata.normalize('NFD', str(s).replace('’', "'")); return re.sub(r'[̀-ͯ\s\-\'.]', '', s).lower()
MVI = {nz(m[0]): i for i, m in enumerate(T['MV'])}
for new, old in T['MVREN'].items():
    if nz(old) in MVI: MVI.setdefault(nz(new), MVI[nz(old)])
mvn = {r['move_id']: r['name'] for r in rows('move_names') if r['local_language_id'] == '5'}
PMR = list(rows('pokemon_moves'))
# groupes de versions PokeAPI -> bit GBIT de l'appli (DLC rangés avec leur jeu)
VB = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7, 9: 8, 10: 9, 11: 10, 14: 11, 15: 12, 16: 13, 17: 14, 18: 15, 19: 16,
      20: 17, 21: 17, 22: 17, 23: 18, 24: 19, 25: 20, 26: 20, 27: 20, 30: 21}
# ---- attaques des formes absentes de MV (Os Ombre, Kokiyarme…) : ajoutées comme dans ../gen89/build_gen89.py
MOV = {int(r['id']): r for r in rows('moves')}
CHG = collections.defaultdict(list)
for r in rows('move_changelog'): CHG[int(r['move_id'])].append(r)
def move_at(mid, vg):
    r = MOV[mid]; v = {k: r[k] for k in ('type_id', 'power', 'pp', 'accuracy', 'priority', 'effect_chance')}
    for c in sorted(CHG[mid], key=lambda c: -int(c['changed_in_version_group_id'])):
        if int(c['changed_in_version_group_id']) > vg:
            for k in v:
                if c.get(k): v[k] = c[k]
    return v
num = lambda x: int(x) if x not in ('', None) else 0
TYI = {nz(n): i for i, n in enumerate(T['TY'])}
tid = {r['type_id']: TYI[nz(r['name'])] for r in rows('type_names') if r['local_language_id'] == '5' and nz(r['name']) in TYI}
exec(open(__file__.rsplit('/', 1)[0] + '/../gen7/effect.py', encoding='utf8').read())
MV, MVX, MD = T['MV'], T['MVX'], T['MD']
BV = {0: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 14, 12: 15, 13: 16, 14: 17, 15: 18, 16: 19, 17: 20, 18: 23, 19: 24, 20: 25, 21: 30}
NEWMV = []
for mid in sorted(MOV):
    if mid > 10000 or nz(mvn.get(str(mid), '?')) in MVI: continue
    if not any(r['move_id'] == str(mid) and (int(r['pokemon_id']) > 10000 or r['version_group_id'] == '30') and int(r['version_group_id']) in VB for r in PMR): continue
    r = MOV[mid]; v = move_at(mid, 99); n = mvn[str(mid)]
    MV.append([n, int(r['generation_id']), tid[v['type_id']], num(v['power']), num(v['accuracy']), {'1': 0, '2': 1, '3': 2}[r['damage_class_id']], effect(mid, v)])
    MVX[n] = num(v['pp']); MVI[nz(n)] = len(MV) - 1; NEWMV.append(n)
    for g, b in T['GBIT'].items():
        if [1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 6, 6, 7, 7, 7, 8, 8, 8, 9, 9][b] < MV[-1][1]: continue  # jeu plus ancien que l'attaque
        x = move_at(mid, BV[b])
        if x['type_id'] not in tid: continue  # l'attaque n'existe pas encore dans ce jeu
        x = [tid[x['type_id']], num(x['power']), num(x['accuracy'])]
        if x != MV[-1][2:5]: MD.setdefault(g, {})[str(len(MV) - 1)] = x
print('attaques ajoutées', NEWMV, file=sys.stderr)
NS = len(T['LS'])
SPI = {r['id']: r['identifier'] for r in rows('pokemon_species')}
key = {}  # pokemon_id -> clé de l'appli
for r in rows('pokemon'):
    p, sp = int(r['id']), r['species_id']
    if int(sp) > NS: continue
    if p <= 10000: key[p] = sp; continue
    suf = r['identifier'][len(SPI[sp]) + 1:] if r['identifier'].startswith(SPI[sp] + '-') else ''
    ks = [k for k, _ in T['FM'].get(sp, []) if k and (suf == k or suf.startswith(k + '-'))]
    if ks: key[p] = sp + '-' + max(ks, key=len)
UNK = collections.Counter()
allm = collections.defaultdict(lambda: collections.defaultdict(int))
lvl = collections.defaultdict(lambda: collections.defaultdict(list))
for r in PMR:
    p, vg = int(r['pokemon_id']), int(r['version_group_id'])
    if p not in key or vg not in VB: continue
    i = MVI.get(nz(mvn.get(r['move_id'], '?')))
    if i is None: UNK[mvn.get(r['move_id'], r['move_id'])] += 1; continue
    k, b = key[p], VB[vg]
    allm[k][i] |= 1 << b
    if r['pokemon_move_method_id'] == '1':
        lvl[k][b].append((int(r['level'] or 0), int(r['order'] or 0), i))
def grp(m):  # {index: masque} -> [[masque, [index]]]
    g = collections.defaultdict(list)
    for i, mk in m.items(): g[mk].append(i)
    return [[mk, sorted(ids)] for mk, ids in sorted(g.items())]
LSF = {}
for k, m in allm.items():
    if '-' not in k: continue
    base = allm.get(k.split('-')[0], {})
    if dict(m) != dict(base): LSF[k] = grp(m)
NV = {}
for k, by in lvl.items():
    g = collections.defaultdict(int); seq = {}
    for b, L in by.items():
        s = []; seen = set()
        for lv, o, i in sorted(L):
            if (lv, i) in seen: continue
            seen.add((lv, i)); s += [lv, i]
        t = tuple(s); g[t] |= 1 << b
    NV[k] = [[mk, list(t)] for t, mk in sorted(g.items(), key=lambda x: x[1])]
# forme dont la liste par niveau est identique à la forme normale : inutile
for k in [k for k in NV if '-' in k]:
    if NV[k] == NV.get(k.split('-')[0]): del NV[k]
# ---- Légendes Z-A (bit 21) : ajouté à LS (espèces) ; MD = puissance / précision / type propres au jeu
ZB = 1 << 21
for n in range(1, NS + 1):
    add = {i for i, mk in allm.get(str(n), {}).items() if mk & ZB}
    if not add: continue
    m = {}
    for mk, ids in T['LS'][n - 1]:
        for i in ids: m[i] = mk & ~ZB
    for i in add: m[i] = m.get(i, 0) | ZB
    T['LS'][n - 1] = grp(m)
MID = {}
for mid in MOV:
    if mid < 10000 and nz(mvn.get(str(mid), '?')) in MVI: MID.setdefault(MVI[nz(mvn[str(mid)])], mid)
d = {}
for i, mid in MID.items():
    x = move_at(mid, 30)
    if x['type_id'] not in tid: continue
    x = [tid[x['type_id']], num(x['power']), num(x['accuracy'])]
    if x != MV[i][2:5]: d[str(i)] = x
MD['Légendes Z-A'] = d
print('Z-A : espèces', sum(1 for L in T['LS'] if any(mk & ZB for mk, _ in L)), 'MD', len(d), file=sys.stderr)
DXL = T['DXL']
for dx in ('34', '35'):
    DXL[dx] = [int(r['species_id']) for r in sorted(rows('pokemon_dex_numbers'), key=lambda r: int(r['pokedex_number'])) if r['pokedex_id'] == dx]
json.dump({'LSF': LSF, 'MV': MV, 'MVX': MVX, 'MD': MD, 'LS': T['LS'], 'DXL': DXL}, open(sys.argv[3], 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(NV, open(sys.argv[4], 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('attaques absentes de MV (ignorées)', dict(UNK), file=sys.stderr)
print('formes LSF', len(LSF), 'niveaux', len(NV), file=sys.stderr)
