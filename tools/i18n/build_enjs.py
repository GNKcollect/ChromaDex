# Écrit docs/en-data.js à partir de en_terms.json (termes du jeu, build_en.py) et en_ui.json (textes de l'interface, traduits à la main).
import json
g = json.load(open('en_terms.json', encoding='utf8'))
ty = {k: g[k] for k in ["Normal", "Combat", "Poison", "Sol", "Roche", "Insecte", "Spectre", "Acier", "Feu", "Eau", "Plante", "Électrik", "Psy", "Glace", "Dragon", "Ténèbres", "Fée"]}
ty['Vol'] = 'Flying'; g['Vol'] = 'Fly'  # « Vol » = type Flying, attaque Fly
ty.update({'Forme d’Alola': 'Alolan Form', 'Style Flamenco': 'Baile Style', 'Style Pom-Pom': 'Pom-Pom Style', 'Style Hula': 'Pa’u Style', 'Style Buyō': 'Sensu Style',
  'Forme Diurne': 'Midday Form', 'Forme Nocturne': 'Midnight Form', 'Forme Crépusculaire': 'Dusk Form', 'Noyau Rouge': 'Red Core', 'Noyau Orange': 'Orange Core',
  'Noyau Jaune': 'Yellow Core', 'Noyau Vert': 'Green Core', 'Noyau Bleu': 'Blue Core', 'Noyau Indigo': 'Indigo Core', 'Noyau Violet': 'Violet Core'})
ty.update({'Forme de Galar': 'Galarian Form', 'Forme de Hisui': 'Hisuian Form', 'Forme de Paldea': 'Paldean Form',
  'Forme de Paldea (Race Combative)': 'Paldean Form (Combat Breed)', 'Forme de Paldea (Race Flamboyante)': 'Paldean Form (Blaze Breed)', 'Forme de Paldea (Race Aquatique)': 'Paldean Form (Aqua Breed)',
  'Motif Blanc': 'White-Striped', 'Mode Normal': 'Standard Mode', 'Forme Aigüe': 'Amped Form', 'Forme Grave': 'Low Key Form', 'Famille de Quatre': 'Family of Four', 'Famille de Trois': 'Family of Three',
  'Plumage Vert': 'Green Plumage', 'Plumage Bleu': 'Blue Plumage', 'Plumage Jaune': 'Yellow Plumage', 'Plumage Blanc': 'White Plumage',
  'Forme Courbée': 'Curly Form', 'Forme Affalée': 'Droopy Form', 'Forme Raide': 'Stretchy Form', 'Forme Double': 'Two-Segment Form', 'Forme Triple': 'Three-Segment Form'})
ty.update({'Normale': 'Normal', 'Attaque': 'Attack', 'Défense': 'Defense', 'Vitesse': 'Speed', 'Cape Plante': 'Plant Cloak', 'Cape Sable': 'Sandy Cloak', 'Cape Déchet': 'Trash Cloak',
  'Mer Ouest': 'West Sea', 'Mer Est': 'East Sea', 'Chaleur': 'Heat', 'Lavage': 'Wash', 'Froid': 'Frost', 'Hélice': 'Fan', 'Tonte': 'Mow', 'Alternative': 'Altered', 'Originelle': 'Origin',
  'Terrestre': 'Land', 'Céleste': 'Sky', 'Raie Rouge': 'Red-Striped', 'Raie Bleue': 'Blue-Striped', 'Printemps': 'Spring', 'Été': 'Summer', 'Automne': 'Autumn', 'Hiver': 'Winter',
  'Avatar': 'Incarnate', 'Totémique': 'Therian', 'Noir': 'Black', 'Blanc': 'White', 'Décidée': 'Resolute',
  'Motif Floraison': 'Meadow Pattern', 'Motif Blizzard': 'Icy Snow Pattern', 'Motif Banquise': 'Polar Pattern', 'Motif Glace': 'Tundra Pattern', 'Motif Continent': 'Continental Pattern',
  'Motif Verdure': 'Garden Pattern', 'Motif Monarchie': 'Elegant Pattern', 'Motif Métropole': 'Modern Pattern', 'Motif Rivage': 'Marine Pattern', 'Motif Archipel': 'Archipelago Pattern',
  'Motif Sécheresse': 'High Plains Pattern', 'Motif Sable': 'Sandstorm Pattern', 'Motif Delta': 'River Pattern', 'Motif Cyclone': 'Monsoon Pattern', 'Motif Mangrove': 'Savanna Pattern',
  'Motif Zénith': 'Sun Pattern', 'Motif Soleil Levant': 'Ocean Pattern', 'Motif Jungle': 'Jungle Pattern', 'Motif Fantaisie': 'Fancy Pattern', 'Motif Poké Ball': 'Poké Ball Pattern',
  'Fleur Rouge': 'Red Flower', 'Fleur Jaune': 'Yellow Flower', 'Fleur Orange': 'Orange Flower', 'Fleur Bleue': 'Blue Flower', 'Fleur Blanche': 'White Flower',
  'Forme Sauvage': 'Natural Form', 'Coupe Cœur': 'Heart Trim', 'Coupe Étoile': 'Star Trim', 'Coupe Diamant': 'Diamond Trim', 'Coupe Demoiselle': 'Debutante Trim',
  'Coupe Madame': 'Matron Trim', 'Coupe Monsieur': 'Dandy Trim', 'Coupe Reine': 'La Reine Trim', 'Coupe Kabuki': 'Kabuki Trim', 'Coupe Pharaon': 'Pharaoh Trim',
  'Taille Normale': 'Average Size', 'Taille Mini': 'Small Size', 'Taille Maxi': 'Large Size', 'Taille Ultra': 'Super Size',
  'Hoopa Enchaîné': 'Hoopa Confined', 'Hoopa Déchaîné': 'Hoopa Unbound'})
import glob
t = {}
for f in sorted(glob.glob('ui/*.json')): t.update(json.load(open(f, encoding='utf8')))
d = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
open('../../docs/en-data.js', 'w', encoding='utf8').write('/* Généré par tools/i18n/build_enjs.py : ne pas modifier à la main. g = termes du jeu (PokeAPI), ty = types et formes, t = interface ({} = partie variable) */\nvar I18N={g:' + d(g) + ',\nty:' + d(ty) + ',\nt:' + d(t) + '};\n')
print(len(g), len(ty), len(t))
