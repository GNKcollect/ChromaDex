#!/usr/bin/env python3
"""Étiquettes maison des cartouches Switch (pas de photo des vraies étiquettes) : on garde le bandeau rouge « Nintendo Switch »
et la bande blanche du modèle 3D (modeles/switch.glb, texture 512 × 512 à l'envers), et on remplace l'illustration par
la couleur du jeu + l'illustration officielle shiny de sa mascotte (PokeAPI, other/official-artwork/shiny) + le nom du jeu (police Upheaval de l'appli).
Usage : python3 etiquettes_switch.py <dossier des illustrations n°.png>  → work/m3d/labs_<jeu>.png"""
import sys, json, struct, io, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ART = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__))
b = open(f'{H}/modeles/switch.glb', 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l])
bv = j['bufferViews'][j['images'][0]['bufferView']]; o = 20 + l + 8 + bv.get('byteOffset', 0)
base = Image.open(io.BytesIO(b[o:o + bv['byteLength']])).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)  # à l'endroit
FONT = f'{H}/../../docs/fonts/upheavtt.ttf'
# jeu : (fichier, mascotte, titre (lignes), couleur haut, couleur bas)
J = {'Let’s Go Pikachu': ('letsgopikachu', 25, ["LET'S GO", 'PIKACHU'], '#ffe45c', '#f0a91c'),
     'Let’s Go Évoli': ('letsgoevoli', 133, ["LET'S GO", 'ÉVOLI'], '#e9c58f', '#a8693a'),
     'Épée': ('epee', 888, ['ÉPÉE'], '#59b8ff', '#1c4fae'),
     'Bouclier': ('bouclier', 889, ['BOUCLIER'], '#ff6f8f', '#a3173f'),
     'Diamant Étincelant': ('diamantetincelant', 483, ['DIAMANT', 'ÉTINCELANT'], '#8fb4ff', '#2c3f99'),
     'Perle Scintillante': ('perlescintillante', 484, ['PERLE', 'SCINTILLANTE'], '#ffc3e6', '#b0508e'),
     'Légendes Arceus': ('legendesarceus', 493, ['LÉGENDES', 'ARCEUS'], '#f2e3b3', '#9a7b3f'),
     'Écarlate': ('ecarlate', 1007, ['ÉCARLATE'], '#ff8a5c', '#b51f1f'),
     'Violet': ('violet', 1008, ['VIOLET'], '#c79bff', '#5b2aa5')}
T0, T1 = 128, 452  # zone de l'illustration (lignes, image à l'endroit)
os.makedirs(f'{H}/work/m3d', exist_ok=True)
for g, (fn, sp, tit, c0, c1) in J.items():
    im = base.copy(); w = 512; h = T1 - T0
    bg = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(bg)
    a, z = Image.new('RGB', (1, 1), c0).getpixel((0, 0)), Image.new('RGB', (1, 1), c1).getpixel((0, 0))
    for y in range(h): t = y / (h - 1); d.line([(0, y), (w, y)], fill=tuple(round(a[i] + (z[i] - a[i]) * t) for i in range(3)) + (255,))
    # halo clair derrière la mascotte
    glow = Image.new('L', (w, h), 0); ImageDraw.Draw(glow).ellipse((116, 6, 396, 196), fill=120); glow = glow.filter(ImageFilter.GaussianBlur(40))
    bg.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), glow)
    art = Image.open(f'{ART}/{sp}.png').convert('RGBA'); art = art.crop(art.getbbox()); k = min(270 / art.width, 180 / art.height)
    art = art.resize((round(art.width * k), round(art.height * k)), Image.LANCZOS)
    sh = Image.new('RGBA', art.size, (0, 0, 0, 0)); sh.putalpha(art.getchannel('A').point(lambda v: v * .35)); sh = sh.filter(ImageFilter.GaussianBlur(6))
    x, y = (w - art.width) // 2, 8 + (184 - art.height) // 2
    bg.alpha_composite(sh, (x + 4, y + 6)); bg.alpha_composite(art, (x, y))
    # titre : « POKÉMON » + nom, en blanc cerné de foncé
    d = ImageDraw.Draw(bg); lines = ['POKÉMON'] + tit; sz = [28] + [72 if len(tit) == 1 else 52] * len(tit)
    yy = h - 8 - sum(s + 2 for s in sz)
    for t, s in zip(lines, sz):
        f = ImageFont.truetype(FONT, s); tw = d.textlength(t, font=f)
        while tw > 470: s -= 2; f = ImageFont.truetype(FONT, s); tw = d.textlength(t, font=f)
        d.text(((w - tw) / 2, yy), t, font=f, fill='white', stroke_width=5, stroke_fill=z + (255,)); yy += s + 2
    im.paste(bg, (0, T0))
    ImageDraw.Draw(im).rectangle((0, T1, 511, 511), fill=(250, 250, 250, 255))  # bande blanche sans code
    im.transpose(Image.FLIP_TOP_BOTTOM).convert('RGB').save(f'{H}/work/m3d/labs_{fn}.png')
    print(g, fn)
