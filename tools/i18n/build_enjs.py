# Écrit docs/en-data.js à partir de en_terms.json (termes du jeu, build_en.py) et en_ui.json (textes de l'interface, traduits à la main).
import json
g = json.load(open('en_terms.json', encoding='utf8'))
ty = {k: g[k] for k in ["Normal", "Combat", "Poison", "Sol", "Roche", "Insecte", "Spectre", "Acier", "Feu", "Eau", "Plante", "Électrik", "Psy", "Glace", "Dragon", "Ténèbres"]}
ty['Vol'] = 'Flying'; g['Vol'] = 'Fly'  # « Vol » = type Flying, attaque Fly
ty.update({'Normale': 'Normal', 'Attaque': 'Attack', 'Défense': 'Defense', 'Vitesse': 'Speed', 'Cape Plante': 'Plant Cloak', 'Cape Sable': 'Sandy Cloak', 'Cape Déchet': 'Trash Cloak',
  'Mer Ouest': 'West Sea', 'Mer Est': 'East Sea', 'Chaleur': 'Heat', 'Lavage': 'Wash', 'Froid': 'Frost', 'Hélice': 'Fan', 'Tonte': 'Mow', 'Alternative': 'Altered', 'Originelle': 'Origin',
  'Terrestre': 'Land', 'Céleste': 'Sky', 'Raie Rouge': 'Red-Striped', 'Raie Bleue': 'Blue-Striped', 'Printemps': 'Spring', 'Été': 'Summer', 'Automne': 'Autumn', 'Hiver': 'Winter',
  'Avatar': 'Incarnate', 'Totémique': 'Therian', 'Noir': 'Black', 'Blanc': 'White', 'Décidée': 'Resolute'})
import glob
t = {}
for f in sorted(glob.glob('ui/*.json')): t.update(json.load(open(f, encoding='utf8')))
d = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
open('../../docs/en-data.js', 'w', encoding='utf8').write('/* Généré par tools/i18n/build_enjs.py : ne pas modifier à la main. g = termes du jeu (PokeAPI), ty = types et formes, t = interface ({} = partie variable) */\nvar I18N={g:' + d(g) + ',\nty:' + d(ty) + ',\nt:' + d(t) + '};\n')
print(len(g), len(ty), len(t))
