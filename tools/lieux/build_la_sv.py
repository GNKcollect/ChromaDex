#!/usr/bin/env python3
"""Fabrique tools/lieux/la_sv.json : Pokémon sauvages de chaque lieu de Légendes Arceus et d'Écarlate / Violet
(PokeAPI n'a pas leurs rencontres). Source : Serebii.net (lu le 18/12/2026).

Usage : python3 build_la_sv.py <dossier Serebii> <dossier CSV PokeAPI> > la_sv.json
  <dossier Serebii>/pg/hisui_<lieu>.shtml   pages Pokéarth de Hisui (https://www.serebii.net/pokearth/hisui/…)
  <dossier Serebii>/<région>.lst            liste « adresse<TAB>nom anglais » des lieux de hisui, paldea, kitakami, terarium
  <dossier Serebii>/sv/<pokémon>            fiches du Pokédex Écarlate / Violet (https://www.serebii.net/pokedex-sv/<pokémon>/)
Noms français : noms du jeu (tools/i18n/ui/p19.json, tirés des textes des jeux), sinon PokeAPI.
Ensuite : python3 la_sv_lieux.py (ajoute tout à docs/lieux.json)."""
import csv, glob, json, os, re, sys, collections
S, D = sys.argv[1], sys.argv[2]
H = os.path.dirname(os.path.abspath(__file__))
norm = lambda s: re.sub(r'^the', '', re.sub(r'[^a-z0-9]', '', s.lower().replace('&eacute;', 'e').replace('é', 'e')))
# noms du jeu (français → anglais)
G = collections.defaultdict(list)
for f, e in json.load(open(os.path.join(H, '..', 'i18n', 'ui', 'p19.json'))).items(): G[norm(e)].append(f)
rd = lambda f: csv.DictReader(open(os.path.join(D, f + '.csv'), encoding='utf-8'))
L = {r['id']: r for r in rd('locations')}
fr, en = {}, {}
for r in rd('location_names'):
    if r['local_language_id'] == '5': fr[r['location_id']] = r['name']
    if r['local_language_id'] == '9': en[r['location_id']] = r['name']
A = {}  # PokeAPI : anglais → français (Hisui 9, Paldea 10, Kitakami 11)
REG = {'9': 'la', '10': 'sv', '11': 'sv'}
API = collections.defaultdict(list)
for i, r in L.items():
    if r['region_id'] in REG and i in en and i in fr:
        A[norm(en[i])] = fr[i]; API[REG[r['region_id']]].append(en[i])
FIX = {'aipomhills': 'Mont des Capumain'}
def nom(e):
    k = norm(e)
    if k in FIX: return FIX[k]
    g = G.get(k)
    if g: return A[k] if len(g) > 1 and A.get(k) in g else g[0]
    if k in A: return A[k]
    raise SystemExit('nom français introuvable : ' + e)
def lst(r): return [l.rstrip('\n').split('\t') for l in open(os.path.join(S, r + '.lst'), encoding='utf-8') if '\t' in l]
OUT = {}
# Légendes Arceus : pages des lieux
la = collections.defaultdict(set)
for u, e in lst('hisui'):
    f = os.path.join(S, 'pg', 'hisui_' + os.path.basename(u).replace("'", ''))
    s = re.sub(r'<script.*?</script>', '', open(f, encoding='latin-1').read(), flags=re.S)
    i = s.find('Wild Pok&eacute;mon')
    if i < 0: continue
    for p in re.findall(r'/legendsarceus/pokemon/small/(\d+)[^"]*\.png"[^>]*class="wildsprite"', s[i:]):
        la[nom(e)].add(int(p))
reg = {nom(e) for u, e in lst('hisui')} | {nom(e) for e in API['la']}
OUT['Légendes Arceus'] = {'region': sorted(reg), 'lieux': {k: sorted(v) for k, v in sorted(la.items())}}
UN = {u: e for r in ('paldea', 'kitakami', 'terarium') for u, e in lst(r)}
# Écarlate / Violet : fiches des Pokémon (lignes « Scarlet » / « Violet »), sans raids Téracristal ni Pokémon Dominants
sv = {'scarlet': collections.defaultdict(set), 'violet': collections.defaultdict(set)}
for f in glob.glob(os.path.join(S, 'sv', '*')):
    s = open(f, encoding='latin-1').read()
    m = re.search(r'<title>[^<]*#(\d+)', s)
    i = s.find('<h2>Locations</h2>')
    if not m or i < 0: continue
    n = int(m.group(1)); j = s.find('Flavor Text', i)
    for c, t in re.findall(r'<td class="(scarlet|violet)"[^>]*>[^<]*</td>\s*<td class="fooinfo"\s*>(.*?)</td>', s[i:j], re.S):
        for line in re.split(r'<br\s*/?>', t):
            if re.match(r'\s*(Tera Raid|Titan)', line): continue
            for u, e in re.findall(r'<a href="(/pokearth/(?:paldea|kitakami|terarium)/[^"]*)">([^<]+)</a>', line):
                sv[c][nom(UN.get(u, e))].add(n)  # nom pris dans la liste des lieux (le texte du lien a parfois une faute)
reg = {nom(e) for r in ('paldea', 'kitakami', 'terarium') for u, e in lst(r)} | {nom(e) for e in API['sv']}
for g, c in (('Écarlate', 'scarlet'), ('Violet', 'violet')):
    OUT[g] = {'region': sorted(reg), 'lieux': {k: sorted(v) for k, v in sorted(sv[c].items())}}
OUT = {'_source': 'Serebii.net (Pokéarth Hisui ; Pokédex Écarlate / Violet, DLC compris), lu le 18/12/2026 ; noms français : textes des jeux, sinon PokeAPI', **OUT}
json.dump(OUT, sys.stdout, ensure_ascii=False, indent=0)
print()
