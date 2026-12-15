#!/usr/bin/env python3
"""Données des 8e et 9e générations (Let's Go Pikachu / Évoli, Épée / Bouclier, Diamant Étincelant / Perle Scintillante,
Légendes Pokémon : Arceus, Écarlate / Violet) pour PrismaDex, d'après les CSV PokeAPI (licence BSD).
Usage : node ../gen6/dump.js P BS BSP EV LS MV MVX MVREN FM PFD PT MD DXL TY > app.json
        python3 -I build_gen89.py app.json <dossier csv PokeAPI> > gen89.json
        python3 -I ../gen6/inject.py gen89.json
Espèces 808 à 1025, attaques des 8e et 9e gén. apprises dans ces jeux, bits de LS 16 à 20, formes régionales
(Galar, Hisui, Paldea) et formes propres aux nouvelles espèces, Pokédex régionaux."""
import sys, csv, json, collections, unicodedata, re
T = json.load(open(sys.argv[1], encoding='utf8')); D = sys.argv[2]
def rows(f): return list(csv.DictReader(open(f'{D}/{f}.csv', encoding='utf8')))
FR = '5'; NS = 1025; OLD = len(T['P'])
def names(f, key): return {r[key]: r['name'] for r in rows(f) if r['local_language_id'] == FR}
num = lambda x: int(x) if x not in ('', None) else 0
spn = names('pokemon_species_names', 'pokemon_species_id')
abn = names('ability_names', 'ability_id'); abn.setdefault('315', 'Commande Spéciale')
mvn = names('move_names', 'move_id')
def nz(s): s = unicodedata.normalize('NFD', str(s).replace('’', "'")); return re.sub(r'[̀-ͯ\s\-\'.]', '', s).lower()
TYI = {nz(n): i for i, n in enumerate(T['TY'])}
tid = {k: TYI[nz(v)] for k, v in names('type_names', 'type_id').items() if nz(v) in TYI}
ptype = collections.defaultdict(list)
for r in sorted(rows('pokemon_types'), key=lambda r: int(r['slot'])): ptype[r['pokemon_id']].append(tid[r['type_id']])
stat = collections.defaultdict(dict)
for r in rows('pokemon_stats'): stat[r['pokemon_id']][int(r['stat_id'])] = int(r['base_stat'])
bs = lambda p: [stat[p][s] for s in range(1, 7)]
pab = collections.defaultdict(dict)
for r in rows('pokemon_abilities'): pab[r['pokemon_id']][int(r['slot'])] = abn.get(r['ability_id'], '?')
ab = lambda p: [pab[p][k] for k in sorted(pab[p])]
SP = {r['id']: r for r in rows('pokemon_species')}
PK = {r['id']: r for r in rows('pokemon')}
assert T['P'][OLD - 1][0] == OLD == 807
P, BS, EV, PT = T['P'][:], T['BS'][:], T['EV'][:], T['PT'][:]
for n in range(OLD + 1, NS + 1):
    p = str(n); P.append([n, spn[p], ab(p)]); BS.append(bs(p)); EV.append(num(SP[p]['evolves_from_species_id'])); PT.append(ptype[p])
BSP = dict(T['BSP'])
for r in rows('pokemon_stats_past'):
    p = int(r['pokemon_id'])
    if OLD < p <= NS: BSP.setdefault(str(p), []).append([int(r['generation_id']), int(r['stat_id']) - 1, int(r['base_stat'])])
# ---- attaques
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
VGB = {19: 16, 20: 17, 23: 18, 24: 19, 25: 20}  # LGPE, EB, DEPS, LPA, EV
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
    if mid < 10000 and int(MOV[mid]['generation_id']) <= 7:
        i = mv_idx(mid)
        if i is not None: idx_of[mid] = i
        elif mid in learned: print('attaque ajoutée (7e gén., pas encore dans MV)', mid, mvn.get(str(mid)), file=sys.stderr)
exec(open(__file__.rsplit('/', 1)[0] + '/../gen7/effect.py', encoding='utf8').read())
MV, MVX = T['MV'][:], dict(T['MVX'])
cls = {'1': 0, '2': 1, '3': 2}
for mid in sorted(MOV):
    r = MOV[mid]
    if mid > 10000 or mid not in learned or mid in idx_of: continue
    v = move_at(mid, 99); n = mvn[str(mid)]
    MV.append([n, int(r['generation_id']), tid[v['type_id']], num(v['power']), num(v['accuracy']), cls[r['damage_class_id']], effect(mid, v)])
    MVX[n] = num(v['pp']); idx_of[mid] = len(MV) - 1
print('nouvelles attaques', len(MV) - len(T['MV']), file=sys.stderr)
MD = dict(T['MD'])
GV = (('Let’s Go Pikachu', 19), ('Let’s Go Évoli', 19), ('Épée', 20), ('Bouclier', 20), ('Diamant Étincelant', 23),
      ('Perle Scintillante', 23), ('Légendes Arceus', 24), ('Écarlate', 25), ('Violet', 25))
for g, vg in GV:
    d = {}
    for mid, i in idx_of.items():
        v = move_at(mid, vg); x = [tid[v['type_id']], num(v['power']), num(v['accuracy'])]
        if x != MV[i][2:5]: d[str(i)] = x
    MD[g] = d
print('MD', {g: len(MD[g]) for g, _ in GV}, file=sys.stderr)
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
# ---- formes
fn = {r['pokemon_form_id']: r['form_name'] for r in rows('pokemon_form_names') if r['local_language_id'] == FR}
FID = {r['identifier']: r for r in rows('pokemon_forms')}
FM, PF = dict(T['FM']), dict(T['PFD'])
def addf(sp, items, keep=False):
    """items = [(clé, identifiant PokeAPI de la forme)] ; la 1re est la forme par défaut (clé '')"""
    old = FM.get(str(sp), [])
    if old and not keep: raise SystemExit(f'forme déjà là : {sp}')
    L = old[:] if old else [[items[0][0], fn.get(FID[items[0][1]]['id']) or 'Normale']]
    for k, i in items[1:]:
        L.append([k, fn.get(FID[i]['id']) or k])
        p = FID[i]['pokemon_id']; o = {}
        if ptype[p] != PT[sp - 1]: o['t'] = ptype[p]
        if bs(p) != BS[sp - 1]: o['b'] = bs(p)
        if ab(p) != P[sp - 1][2]: o['a'] = ab(p)
        if o: PF[f'{sp}-{k}'] = o
    FM[str(sp)] = L
idn = lambda sp: PK[str(sp)]['identifier']
GALAR = [52, 77, 78, 79, 80, 83, 110, 122, 144, 145, 146, 199, 222, 263, 264, 554, 555, 562, 618]
HISUI = [58, 59, 100, 101, 157, 211, 215, 503, 549, 570, 571, 628, 705, 706, 713, 724]
def reg(sp, r):  # identifiant PokeAPI de la forme régionale (darmanitan-galar-standard…)
    L = [i for i, x in FID.items() if x['pokemon_id'] and PK[x['pokemon_id']]['species_id'] == str(sp) and '-' + r in i and x['is_battle_only'] == '0']
    return min(L, key=len)
for sp in GALAR: addf(sp, [('', idn(sp)), ('galar', reg(sp, 'galar'))], keep=True)
for sp in HISUI: addf(sp, [('', idn(sp)), ('hisui', reg(sp, 'hisui'))], keep=True)
addf(194, [('', 'wooper'), ('paldea', 'wooper-paldea')])
addf(128, [('', 'tauros'), ('paldea-combat-breed', 'tauros-paldea-combat-breed'), ('paldea-blaze-breed', 'tauros-paldea-blaze-breed'),
           ('paldea-aqua-breed', 'tauros-paldea-aqua-breed')])
addf(550, [('', 'basculin-red-striped'), ('white-striped', 'basculin-white-striped')], keep=True)
addf(849, [('', 'toxtricity-amped'), ('low-key', 'toxtricity-low-key')])
addf(925, [('', 'maushold-family-of-four'), ('family-of-three', 'maushold-family-of-three')])
addf(931, [('', 'squawkabilly-green-plumage'), ('blue-plumage', 'squawkabilly-blue-plumage'),
           ('yellow-plumage', 'squawkabilly-yellow-plumage'), ('white-plumage', 'squawkabilly-white-plumage')])
addf(978, [('', 'tatsugiri-curly'), ('droopy', 'tatsugiri-droopy'), ('stretchy', 'tatsugiri-stretchy')])
addf(982, [('', 'dudunsparce-two-segment'), ('three-segment', 'dudunsparce-three-segment')])
# ---- Pokédex régionaux
DXL = dict(T['DXL'])
for d in ('26', '27', '28', '29', '30', '31', '32', '33'):
    DXL[d] = [int(r['species_id']) for r in sorted(rows('pokemon_dex_numbers'), key=lambda r: int(r['pokedex_number'])) if r['pokedex_id'] == d]
json.dump({'P': P, 'BS': BS, 'BSP': BSP, 'EV': EV, 'PT': PT, 'MV': MV, 'MVX': MVX, 'MD': MD, 'LS': LS, 'FM': FM, 'PFD': PF, 'DXL': DXL},
          sys.stdout, ensure_ascii=False)
print('espèces', len(P), 'formes', len(FM), 'PF', len(PF), {d: len(DXL[d]) for d in ('26', '27', '28', '29', '30', '31', '32', '33')}, file=sys.stderr)
