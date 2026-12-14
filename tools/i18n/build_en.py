# Noms officiels anglais des termes du jeu, d'après PokeAPI (licence BSD).
# python3 -I build_en.py <tables.json (dump de l'appli)> <dossier csv PokeAPI> <lieux.json>  > en_terms.json
import sys, csv, json, unicodedata, re
T = json.load(open(sys.argv[1], encoding='utf8')); D = sys.argv[2]; LX = json.load(open(sys.argv[3], encoding='utf8'))
def rows(f): return list(csv.DictReader(open(f'{D}/{f}.csv', encoding='utf8')))
def nz(s): s = unicodedata.normalize('NFD', s.replace('’', "'").replace('’', "'")); return re.sub(r'[̀-ͯ\s\-\'.]', '', s).lower()
def table(f, key):
    fr, en = {}, {}
    for r in rows(f):
        if r['local_language_id'] == '5': fr.setdefault(nz(r['name']), r[key])
        if r['local_language_id'] == '9': en[r[key]] = r['name']
    return fr, en
out, miss = {}, []
def put(x, e, kind):
    if not x: return
    if e is None: miss.append((kind, x)); return
    if out.get(x, e) != e: miss.append((kind, x, 'conflit', out[x], e))
    out[x] = e
# Pokémon : par numéro
sp = {r['pokemon_species_id']: r['name'] for r in rows('pokemon_species_names') if r['local_language_id'] == '9'}
for n, x, *_ in T['P']: put(x, sp[str(n)], 'pokemon')
def by(f, key, names, kind, alias={}):
    fr, en = table(f, key)
    for x in names:
        i = fr.get(nz(x)) or fr.get(nz(alias.get(x, '')))
        put(x, en.get(i) if i else None, kind)
old2new = {v: k for k, v in T['MVREN'].items()}  # MVREN = nouveau nom → ancien (celui de l'appli)
by('move_names', 'move_id', [m[0] for m in T['MV']] + T['MV5'], 'move', old2new)
by('ability_names', 'ability_id', T['AB5'], 'ability')
by('nature_names', 'nature_id', T['NAT'], 'nature')
by('type_names', 'type_id', T['TY'], 'type')
by('item_names', 'item_id', T['BALL4'] + list(T['BALL3'].values()), 'ball')
locs = [y for l in T['LOC4'] for y in l] + list(T['LOC3'].values()) + list(T['LOC5'].values()) + LX['n']
by('location_names', 'location_id', locs, 'lieu')
by('version_names', 'version_id', T['GAMES'], 'jeu')
# Absents de PokeAPI ou noms abrégés de l'appli
FIX = {'Cherish Ball': 'Cherish Ball', 'Grotte Ruineman.': 'Ruins of Alph', 'Tunnel Ruineman.': 'Ruins of Alph', 'Ile Nouvellune': 'Newmoon Island',
  'Repaire Rocket': 'Team Rocket HQ', 'Échange': 'Trade', 'Boutique Pokémon': 'Poké Mart', 'Souterrain': 'Underground',
  'HeartGold': 'HeartGold', 'SoulSilver': 'SoulSilver', 'Autre': 'Other', 'Endroit mystér.': 'Mystery Zone',
  'Rencontres aléatoires': 'Random encounters', 'Soft reset': 'Soft reset', 'Pêche': 'Fishing', 'Œuf': 'Egg', 'Œuf (méthode Masuda)': 'Egg (Masuda method)', 'Poké Radar': 'Poké Radar',
  'PV': 'HP', 'Att': 'Atk', 'Déf': 'Def', 'Att. Spé': 'Sp. Atk', 'Déf. Spé': 'Sp. Def', 'Vit': 'Spe', 'Cadeau': 'Gift', 'Distribution': 'Event',
  'Pêche à la chaîne': 'Chain fishing', 'Hordes': 'Horde encounters', 'Safari des Amis': 'Friend Safari', 'Navidex': 'DexNav',
  'Appels à l’aide (SOS)': 'SOS battles', 'Ultra-Brèche': 'Ultra Wormhole'}
for k, v in FIX.items(): out[k] = v
miss = [m for m in miss if m[1] not in FIX and m[0] != 'type']
json.dump(out, sys.stdout, ensure_ascii=False, indent=0, sort_keys=True)
for m in miss: print(*m, sep=' | ', file=sys.stderr)
print(len(out), 'termes,', len(miss), 'manquants', file=sys.stderr)
