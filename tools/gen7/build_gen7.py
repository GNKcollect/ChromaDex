#!/usr/bin/env python3
"""Données de la 7e génération (Soleil, Lune, Ultra-Soleil, Ultra-Lune) pour PrismaDex, d'après les CSV PokeAPI (licence BSD).
Usage : node ../gen6/dump.js P BS BSP EV LS MV MVX MVREN FM PT MD DXL TY > app.json
        python3 -I build_gen7.py app.json <dossier csv PokeAPI> > gen7.json
        python3 -I ../gen6/inject.py gen7.json
Écrit les tables complètes (espèces 1 à 807) ; PFD = types, stats et talents propres aux formes d'Alola, Plumeline, Lougaroc."""
import sys, csv, json, collections
T = json.load(open(sys.argv[1], encoding='utf8')); D = sys.argv[2]
def rows(f): return list(csv.DictReader(open(f'{D}/{f}.csv', encoding='utf8')))
FR = '5'; NS = 807; OLD = len(T['P'])
def names(f, key): return {r[key]: r['name'] for r in rows(f) if r['local_language_id'] == FR}
num = lambda x: int(x) if x not in ('', None) else 0
spn = names('pokemon_species_names', 'pokemon_species_id')
abn = names('ability_names', 'ability_id')
mvn = names('move_names', 'move_id')
import unicodedata, re
def nz(s): s = unicodedata.normalize('NFD', str(s).replace('’', "'")); return re.sub(r'[\u0300-\u036f\s\-\'.]', '', s).lower()
TYI = {nz(n): i for i, n in enumerate(T['TY'])}
tid = {k: TYI[nz(v)] for k, v in names('type_names', 'type_id').items() if nz(v) in TYI}
ptype = collections.defaultdict(list)
for r in sorted(rows('pokemon_types'), key=lambda r: int(r['slot'])): ptype[r['pokemon_id']].append(tid[r['type_id']])
assert ptype['1'] == T['PT'][0] and ptype['6'] == T['PT'][5], (ptype['1'], T['PT'][0])
stat = collections.defaultdict(dict)
for r in rows('pokemon_stats'): stat[r['pokemon_id']][int(r['stat_id'])] = int(r['base_stat'])
bs = lambda p: [stat[p][s] for s in range(1, 7)]
pab = collections.defaultdict(dict)
for r in rows('pokemon_abilities'): pab[r['pokemon_id']][int(r['slot'])] = abn.get(r['ability_id'], '?')
ab = lambda p: [pab[p][k] for k in sorted(pab[p])]
SP = {r['id']: r for r in rows('pokemon_species')}
PK = {r['id']: r for r in rows('pokemon')}
# ---- espèces 722-807
P, BS, EV, PT = T['P'][:], T['BS'][:], T['EV'][:], T['PT'][:]
assert P[OLD - 1][0] == 721
for n in range(OLD + 1, NS + 1):
    p = str(n); P.append([n, spn[p], ab(p)]); BS.append(bs(p)); EV.append(num(SP[p]['evolves_from_species_id'])); PT.append(ptype[p])
BSP = dict(T['BSP'])
for r in rows('pokemon_stats_past'):
    p = int(r['pokemon_id'])
    if OLD < p <= NS: BSP.setdefault(str(p), []).append([int(r['generation_id']), int(r['stat_id']) - 1, int(r['base_stat'])])
# ---- attaques : nouvelles attaques apprises en 7e gén. (les capacités Z ne sont apprises par personne : écartées)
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
VGB = {17: 14, 18: 15}
PM = [r for r in rows('pokemon_moves') if int(r['version_group_id']) in VGB and int(r['pokemon_id']) <= NS]
learned = {int(r['move_id']) for r in PM}
MVI = {nz(m[0]): i for i, m in enumerate(T['MV'])}
def mv_idx(mid):
    n = mvn.get(str(mid))
    if not n: return None
    if nz(n) in MVI: return MVI[nz(n)]
    for new, old in T['MVREN'].items():
        if nz(new) == nz(n) and nz(old) in MVI: return MVI[nz(old)]
idx_of = {}
for mid in MOV:
    if mid < 10000 and int(MOV[mid]['generation_id']) <= 6:
        i = mv_idx(mid)
        if i is None: print('attaque non trouvée', mid, mvn.get(str(mid)), file=sys.stderr)
        else: idx_of[mid] = i
print('attaques reliées', len(idx_of), '/', len(T['MV']), file=sys.stderr)
exec(open(__file__.rsplit('/', 1)[0] + '/effect.py', encoding='utf8').read())  # effect(mid, v) : même texte que la 6e gén.
MV, MVX = T['MV'][:], dict(T['MVX'])
cls = {'1': 0, '2': 1, '3': 2}
for mid in sorted(MOV):
    r = MOV[mid]
    if r['generation_id'] != '7' or mid > 10000 or mid not in learned: continue
    v = move_at(mid, 18); n = mvn[str(mid)]
    MV.append([n, 7, tid[v['type_id']], num(v['power']), num(v['accuracy']), cls[r['damage_class_id']], effect(mid, v)])
    MVX[n] = num(v['pp']); idx_of[mid] = len(MV) - 1
print('nouvelles attaques', len(MV) - len(T['MV']), file=sys.stderr)
MD = dict(T['MD'])
for g, vg in (('Soleil', 17), ('Lune', 17), ('Ultra-Soleil', 18), ('Ultra-Lune', 18)):
    d = {}
    for mid, i in idx_of.items():
        if i >= len(T['MV']): continue
        v = move_at(mid, vg); x = [tid[v['type_id']], num(v['power']), num(v['accuracy'])]
        if x != T['MV'][i][2:5]: d[str(i)] = x
    MD[g] = d
print('MD SL', len(MD['Soleil']), 'USUL', len(MD['Ultra-Soleil']), file=sys.stderr)
# ---- attaques apprises : bits 14 = Soleil/Lune, 15 = Ultra-Soleil/Ultra-Lune
learn = collections.defaultdict(lambda: collections.defaultdict(int))
for r in PM:
    i = idx_of.get(int(r['move_id']))
    if i is not None: learn[int(r['pokemon_id'])][i] |= 1 << VGB[int(r['version_group_id'])]
LS = []
for n in range(1, NS + 1):
    m = {}
    if n <= OLD:
        for mk, ids in T['LS'][n - 1]:
            for i in ids: m[i] = mk
    for i, mk in learn[n].items(): m[i] = m.get(i, 0) | mk
    g = collections.defaultdict(list)
    for i, mk in m.items():
        if mk: g[mk].append(i)
    LS.append([[mk, sorted(ids)] for mk, ids in sorted(g.items())])
# ---- formes (seulement celles qu'on peut avoir shiny en 7e gén. : pas de casquettes, totems, Silvallié, Necrozma, Magearna…)
fn = {r['pokemon_form_id']: r['form_name'] for r in rows('pokemon_form_names') if r['local_language_id'] == FR}
FID = {r['identifier']: r for r in rows('pokemon_forms')}
FM, PF = dict(T['FM']), {}
ALOLA = [19, 20, 26, 27, 28, 37, 38, 50, 51, 52, 53, 74, 75, 76, 88, 89, 103, 105]
def addf(sp, items):
    """items = [(clé, identifiant PokeAPI de la forme)] ; la 1re est la forme par défaut (clé '')"""
    FM[str(sp)] = [[k, fn.get(FID[i]['id']) or 'Normale'] for k, i in items]
    for k, i in items[1:]:
        p = FID[i]['pokemon_id']; o = {}
        if ptype[p] != PT[sp - 1]: o['t'] = ptype[p]
        if bs(p) != BS[sp - 1]: o['b'] = bs(p)
        if ab(p) != P[sp - 1][2]: o['a'] = ab(p)
        if o: PF[f'{sp}-{k}'] = o
for sp in ALOLA:
    idn = PK[str(sp)]['identifier']
    assert str(sp) not in FM
    addf(sp, [('', idn), ('alola', idn + '-alola')])
addf(741, [('', 'oricorio-baile'), ('pom-pom', 'oricorio-pom-pom'), ('pau', 'oricorio-pau'), ('sensu', 'oricorio-sensu')])
addf(745, [('', 'lycanroc-midday'), ('midnight', 'lycanroc-midnight'), ('dusk', 'lycanroc-dusk')])
C = ['red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet']
BS[773] = bs(FID['minior-red']['pokemon_id'])  # Météno capturé = noyau (la forme Météore n'existe qu'en combat)
addf(774, [('' if c == 'red' else c, 'minior-' + c) for c in C])
# ---- Pokédex d'Alola : 16 = Soleil/Lune, 21 = Ultra-Soleil/Ultra-Lune
DXL = dict(T['DXL'])
for d in ('16', '21'):
    DXL[d] = [int(r['species_id']) for r in sorted(rows('pokemon_dex_numbers'), key=lambda r: int(r['pokedex_number'])) if r['pokedex_id'] == d]
json.dump({'P': P, 'BS': BS, 'BSP': BSP, 'EV': EV, 'PT': PT, 'MV': MV, 'MVX': MVX, 'MD': MD, 'LS': LS, 'FM': FM, 'PFD': PF, 'DXL': DXL},
          sys.stdout, ensure_ascii=False)
print('espèces', len(P), 'formes', len(FM), 'PF', len(PF), 'Alola', len(DXL['16']), len(DXL['21']), file=sys.stderr)
