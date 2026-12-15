#!/usr/bin/env python3
"""Étiquettes des cartouches Switch tirées des photos envoyées par l'utilisateur (photos/sw_<jeu>.*).
Coins de l'étiquette (haut du bandeau rouge → bas de la bande noire du code) relevés à la main sur la photo réduite à 600 px
(haut gauche, haut droit, bas droit, bas gauche) ; étiquette redressée en 512 × 512 (texture du modèle modeles/switch.glb, à l'envers).
Tous les jeux Switch ont maintenant une photo (etiquettes_switch.py = ancienne étiquette maison, gardée au cas où).
Usage : python3 etiquettes_switch_photos.py → work/m3d/labs_<jeu>.png"""
import os, numpy as np, cv2
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)) + '/'; O = H + 'work/m3d/'; os.makedirs(O, exist_ok=True)
Q = {'letsgopikachu': ('sw_letsgopikachu.jpg', [(105, 68), (373, 66), (375, 426), (105, 428)]),
     'letsgoevoli': ('sw_letsgoevoli.jpg', [(241, 192), (376, 190), (380, 351), (243, 353)]),
     'epee': ('sw_epee.jpg', [(38, 52), (370, 52), (370, 500), (38, 500)]),
     'bouclier': ('sw_bouclier.jpg', [(38, 52), (370, 52), (370, 500), (38, 500)]),
     'ecarlate': ('sw_ecarlate.webp', [(122, 62), (462, 62), (462, 490), (122, 490)]),
     'violet': ('sw_violet.png', [(133, 85), (443, 85), (443, 488), (133, 488)]),
     'legendesarceus': ('sw_legendesarceus.webp', [(152, 76), (403, 76), (403, 408), (152, 408)]),
     'perlescintillante': ('sw_perlescintillante.webp', [(162, 62), (462, 62), (462, 497), (162, 497)]),
     'diamantetincelant': ('sw_diamantetincelant.jpg', [(103, 88), (372, 88), (372, 486), (103, 486)]),
     'legendesza': ('sw_legendesza.webp', [(95, 105), (352, 93), (369, 446), (111, 458)])}
N = 512; S = 3
def lab(f, q):
    im = Image.open(H + 'photos/' + f).convert('RGB'); k = max(im.size) / 600
    src = np.float32([(x * k, y * k) for x, y in q]); dst = np.float32([(0, 0), (N * S, 0), (N * S, N * S), (0, N * S)])
    a = cv2.warpPerspective(np.asarray(im), cv2.getPerspectiveTransform(src, dst), (N * S, N * S), flags=cv2.INTER_LANCZOS4)
    return Image.fromarray(a).resize((N, N), Image.LANCZOS)
if __name__ == '__main__':
    for n, (f, q) in Q.items():
        lab(f, q).transpose(Image.FLIP_TOP_BOTTOM).save(O + 'labs_' + n + '.png'); print(n)
