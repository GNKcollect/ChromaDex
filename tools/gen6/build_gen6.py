#!/usr/bin/env python3
"""Données de la 6e génération (X, Y, Rubis Oméga, Saphir Alpha) pour PrismaDex, d'après les CSV PokeAPI (licence BSD).
Usage : node dump.js P BS BSP EV LS MV MVX MVREN FM TY PTG AB4 > app.json
        python3 -I build_gen6.py app.json <dossier csv PokeAPI> > gen6.json
Vérifie d'abord que la méthode retrouve les données actuelles de l'appli (5e gén.) avant d'écrire la 6e."""
import sys, csv, json, unicodedata, re, collections
T = json.load(open(sys.argv[1], encoding='utf8')); D = sys.argv[2]
def rows(f): return list(csv.DictReader(open(f'{D}/{f}.csv', encoding='utf8')))
def nz(s): s = unicodedata.normalize('NFD', str(s).replace('’', "'")); return re.sub(r'[̀-ͯ\s\-\'.]', '', s).lower()
FR, EN = '5', '9'
NS = 721
def names(f, key):
    o = {}
    for r in rows(f):
        if r['local_language_id'] == FR: o[r[key]] = r['name']
    return o
spn = names('pokemon_species_names', 'pokemon_species_id')
# ---- types : TY de l'appli + Fée
tyn = names('type_names', 'type_id')
TY = T['TY'] + ['Fée']
TYI = {nz(n): i for i, n in enumerate(TY)}
tid = {k: TYI[nz(v)] for k, v in tyn.items() if nz(v) in TYI}
cur_t = collections.defaultdict(list)
for r in sorted(rows('pokemon_types'), key=lambda r: int(r['slot'])): cur_t[int(r['pokemon_id'])].append(tid[r['type_id']])
past_t = collections.defaultdict(list)
for r in rows('pokemon_types_past'): past_t[(int(r['pokemon_id']), int(r['generation_id']))].append((int(r['slot']), tid[r['type_id']]))
def types_at(p, g):
    t = cur_t[p]
    for gg in sorted({k[1] for k in past_t if k[0] == p}):
        if gg >= g: return [x for _, x in sorted(past_t[(p, gg)])]
    return t
# ---- stats (ordre PokeAPI 1..6 = PV, Att, Déf, Att. Spé, Déf. Spé, Vit)
cur_s = collections.defaultdict(dict)
for r in rows('pokemon_stats'): cur_s[int(r['pokemon_id'])][int(r['stat_id'])] = int(r['base_stat'])
past_s = collections.defaultdict(dict)
for r in rows('pokemon_stats_past'): past_s[(int(r['pokemon_id']), int(r['stat_id']))][int(r['generation_id'])] = int(r['base_stat'])
def stats_at(p, g):
    o = []
    for s in range(1, 7):
        v = cur_s[p][s]; P_ = past_s.get((p, s), {})
        for gg in sorted(P_):
            if gg >= g: v = P_[gg]; break
        o.append(v)
    return o
# ---- talents
abn = names('ability_names', 'ability_id')
cur_a = collections.defaultdict(dict)
for r in rows('pokemon_abilities'): cur_a[int(r['pokemon_id'])][int(r['slot'])] = r['ability_id']
past_a = collections.defaultdict(lambda: collections.defaultdict(dict))
for r in rows('pokemon_abilities_past'): past_a[int(r['pokemon_id'])][int(r['generation_id'])][int(r['slot'])] = r['ability_id']
def abil_at(p, g):
    a = dict(cur_a[p])
    for gg in sorted(past_a[p]):
        if gg >= g:
            for sl, ab in past_a[p][gg].items():
                if ab: a[sl] = ab
                else: a.pop(sl, None)
            break
    return a
# ---- attaques
mvn = names('move_names', 'move_id')
MOV = {int(r['id']): r for r in rows('moves')}
CHG = collections.defaultdict(list)
for r in rows('move_changelog'): CHG[int(r['move_id'])].append(r)
def move_at(mid, vg):
    """valeurs (type, puissance, PP, précision, priorité, effet %) à la version vg : on part des valeurs actuelles et on défait les changements faits après vg."""
    r = MOV[mid]; v = {k: r[k] for k in ('type_id', 'power', 'pp', 'accuracy', 'priority', 'effect_chance')}
    for c in sorted(CHG[mid], key=lambda c: -int(c['changed_in_version_group_id'])):
        if int(c['changed_in_version_group_id']) > vg:
            for k in v:
                if c.get(k): v[k] = c[k]
    return v
rev = {nz(v): k for k, v in T['MVREN'].items()}  # ancien nom (appli) → nouveau nom
MVI = {nz(m[0]): i for i, m in enumerate(T['MV'])}
def mv_idx(mid):
    n = mvn.get(str(mid)); 
    if not n: return None
    if nz(n) in MVI: return MVI[nz(n)]
    for new, old in T['MVREN'].items():
        if nz(new) == nz(n) and nz(old) in MVI: return MVI[nz(old)]
    return None
cls = {'1': 0, '2': 1, '3': 2}
num = lambda x: int(x) if x not in ('', None) else 0
# contrôle : les attaques de l'appli = valeurs de Noir 2 / Blanc 2 (version 14)
miss, diff = [], []
idx_of = {}
for mid, r in MOV.items():
    if int(r['generation_id']) > 5 or mid > 10000: continue
    i = mv_idx(mid)
    if i is None: miss.append(mvn.get(str(mid))); continue
    idx_of[mid] = i
    v = move_at(mid, 14); m = T['MV'][i]
    if [tid[v['type_id']], num(v['power']), num(v['accuracy'])] != m[2:5]: diff.append((m[0], m[2:5], [tid[v['type_id']], num(v['power']), num(v['accuracy'])]))
print('attaques non trouvées', miss, 'écarts 5e gén.', len(diff), diff[:8], file=sys.stderr)
# nouvelles attaques de la 6e gén. (ajoutées à la fin de MV)
SN = {1: 'PV', 2: 'Att', 3: 'Déf', 4: 'Att. Spé', 5: 'Déf. Spé', 6: 'Vit', 7: 'Préc.', 8: 'Esq.'}
AIL = {1: 'Paralysie', 2: 'Sommeil', 3: 'Gel', 4: 'Brûlure', 5: 'Empoisonnement', 6: 'Confusion', 7: 'Attraction', 8: 'Piège', 18: 'Vampigraine'}
META = {int(r['move_id']): r for r in rows('move_meta')}
STC = collections.defaultdict(list)
for r in rows('move_meta_stat_changes'): STC[int(r['move_id'])].append((int(r['stat_id']), int(r['change'])))
USER = {'7', '4', '5', '13', '15'}  # cibles : le lanceur / son camp
def effect(mid, v):
    r, m, o = MOV[mid], META.get(mid), []
    pr = int(v['priority'] or 0); dmg = r['damage_class_id'] != '1'
    if m:
        a = int(m['meta_ailment_id'] or 0); ac = int(m['ailment_chance'] or 0)
        if a in AIL: o.append(AIL[a] + (f' {ac} %' if ac and dmg else ''))
        if int(m['flinch_chance'] or 0): o.append(f"Peur {m['flinch_chance']} %")
        if STC[mid]:
            sc = int(m['stat_chance'] or 0); who = 'lanceur' if r['target_id'] in USER else 'cible'
            if dmg and m['meta_category_id'] == '7': who = 'lanceur'
            t = ', '.join(f"{SN[s]} {'+' if c > 0 else '−'}{abs(c)}" for s, c in STC[mid])
            o.append(f'{t} ({who})' + (f' {sc} %' if sc else ''))
        d = int(m['drain'] or 0)
        if d > 0: o.append(f'Drain {d} %')
        if d < 0: o.append(f'Recul {-d} %')
        if int(m['healing'] or 0) > 0: o.append(f"Soin {m['healing']} %")
        if int(m['crit_rate'] or 0) >= 6: o.append('Critique garanti')
        elif int(m['crit_rate'] or 0): o.append('Critique élevé')
        if m['min_hits']: o.append(f"{m['min_hits']}–{m['max_hits']} coups" if m['min_hits'] != m['max_hits'] else f"{m['min_hits']} coups")
    if pr: o.append(f"Priorité {'+' if pr > 0 else '−'}{abs(pr)}")
    return '|'.join(o)
# contrôle des textes d'effet sur les attaques existantes
ok = sum(effect(mid, move_at(mid, 14)) == T['MV'][i][6] for mid, i in idx_of.items())
print('textes d’effet identiques', ok, '/', len(idx_of), file=sys.stderr)
NEWMV, NEWX = [], {}
for mid, r in sorted(MOV.items()):
    if r['generation_id'] != '6' or mid > 10000: continue
    v = move_at(mid, 16); n = mvn[str(mid)]
    NEWMV.append([n, 6, tid[v['type_id']], num(v['power']), num(v['accuracy']), cls[r['damage_class_id']], effect(mid, v)])
    NEWX[n] = num(v['pp']); idx_of[mid] = len(T['MV']) + len(NEWMV) - 1
# MD : différences 6e gén. (type, puissance, précision) pour les attaques existantes
MD6 = {}
for g, vg in (('X', 15), ('Y', 15), ('Rubis Oméga', 16), ('Saphir Alpha', 16)):
    d = {}
    for mid, i in idx_of.items():
        if i >= len(T['MV']): continue
        v = move_at(mid, vg); x = [tid[v['type_id']], num(v['power']), num(v['accuracy'])]
        if x != T['MV'][i][2:5]: d[str(i)] = x
    MD6[g] = d
print('nouvelles attaques', len(NEWMV), 'MD X', len(MD6['X']), 'MD ROSA', len(MD6['Rubis Oméga']), file=sys.stderr)
# ---- attaques apprises (LS) : bits 12 = X/Y, 13 = ROSA ; contrôle sur Noir/Blanc (10) et N2/B2 (11)
VGB = {11: 10, 14: 11, 15: 12, 16: 13}
learn = collections.defaultdict(lambda: collections.defaultdict(int))  # espèce → index MV → masque
for r in rows('pokemon_moves'):
    p, vg = int(r['pokemon_id']), int(r['version_group_id'])
    if p > NS or vg not in VGB: continue
    i = idx_of.get(int(r['move_id']))
    if i is None: continue
    learn[p][i] |= 1 << VGB[vg]
bad = 0
for n in range(1, 650):
    old = {}
    for mk, ids in T['LS'][n-1]:
        for i in ids: old[i] = mk
    a = {i for i, mk in old.items() if mk & (3 << 10)}; b = {i for i, mk in learn[n].items() if mk & (3 << 10)}
    if a != b: bad += 1
print('LS 5e gén. différents', bad, '/ 649', file=sys.stderr)
LS = []
for n in range(1, NS + 1):
    m = {}
    if n <= 649:
        for mk, ids in T['LS'][n-1]:
            for i in ids: m[i] = mk
    for i, mk in learn[n].items():
        m[i] = m.get(i, 0) | (mk & (3 << 12))
    g = collections.defaultdict(list)
    for i, mk in m.items():
        if mk: g[mk].append(i)
    LS.append([[mk, sorted(ids)] for mk, ids in sorted(g.items())])
# ---- espèces 650-721
SP = {int(r['id']): r for r in rows('pokemon_species')}
P_new, BS_new, EV_new = [], [], []
for n in range(650, NS + 1):
    a = cur_a[n]; P_new.append([n, spn[str(n)], [abn[a[k]] for k in sorted(a)]])
    BS_new.append(stats_at(n, 99)); EV_new.append(num(SP[n]['evolves_from_species_id']))
BSP_new = {}
for (p, s), G in past_s.items():
    if 650 <= p <= NS:
        for g, v in G.items(): BSP_new.setdefault(str(p), []).append([g, s - 1, v])
PT = [types_at(n, 6) for n in range(1, NS + 1)]
PTG = dict(T['PTG'])
for n in range(1, 650):
    if types_at(n, 5) != PT[n-1]: PTG.setdefault(str(n), []).append([5, types_at(n, 5)])
# ---- formes
fn = {}
for r in rows('pokemon_form_names'):
    if r['local_language_id'] == FR and r['form_name']: fn[r['pokemon_form_id']] = r['form_name']
FMN = {}
for sp in (666, 669, 670, 671, 676, 710, 711, 720):
    L = [r for r in rows('pokemon_forms') if r['identifier'].split('-')[0] == SP[sp]['identifier'] and r['introduced_in_version_group_id'] in ('15', '16') and r['is_battle_only'] == '0']
    L.sort(key=lambda r: (int(r['is_default']) * -1 if int(r['pokemon_id']) == sp else 0, int(r['form_order'])))
    out = []
    for r in L:
        k = '' if not out else r['form_identifier']
        out.append([k, fn.get(r['id'], r['form_identifier'])])
    FMN[str(sp)] = out
FMN['493'] = T['FM']['493'][:-1] + [['fairy', 'Fée'], T['FM']['493'][-1]]
# ---- Pokédex régionaux
DXN = collections.defaultdict(list)
for r in sorted(rows('pokemon_dex_numbers'), key=lambda r: int(r['pokedex_number'])):
    if r['pokedex_id'] in ('12', '13', '14', '15'): DXN[r['pokedex_id']].append(int(r['species_id']))
json.dump({'TY': TY, 'PT': PT, 'PTG': PTG, 'P': P_new, 'BS': BS_new, 'EV': EV_new, 'BSP': BSP_new, 'MV': NEWMV, 'MVX': NEWX, 'MD': MD6,
           'LS': LS, 'FM': FMN, 'DXL': DXN}, sys.stdout, ensure_ascii=False)
