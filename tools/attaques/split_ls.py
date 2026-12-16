#!/usr/bin/env python3
"""Sort les grosses tables d'attaques LS et LSF de docs/index.html vers docs/d/attaques-<empreinte>.json
(chargé à la demande par atLoad(), gardé d'une version à l'autre dans le cache ASSETS du service worker).
Dans la page restent : ATF = nom du fichier, LSP = pour chaque espèce, OU des masques de jeux de LS (sert à spIn()).
Le nom du fichier change dès que son contenu change (empreinte), donc pas besoin de monter ASSETS.

Usage : python3 -I tools/attaques/split_ls.py          (depuis la racine du dépôt ; ne fait rien si c'est déjà fait)
Les outils qui lisent / écrivent LS ou LSF (tools/gen6/dump.js, tools/gen6/inject.py) passent tout seuls par le fichier."""
import json, re, hashlib, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
F = os.path.join(ROOT, 'docs', 'index.html')
D = os.path.join(ROOT, 'docs', 'd')


def span(s, n):
    m = re.search(r'(?:(?:const|let|var) |,)' + n + r'=([\[{])', s)
    if not m: return None
    i = m.end() - 1; d = 0; q = None; j = i
    while j < len(s):
        c = s[j]
        if q:
            if c == '\\': j += 2; continue
            if c == q: q = None
        elif c in '"\'`': q = c
        elif c in '[{': d += 1
        elif c in ']}':
            d -= 1
            if not d: break
        j += 1
    return i, j + 1


def cur_file(s):
    m = re.search(r"const ATF='(d/attaques-[0-9a-f]+\.json)'", s)
    return m and os.path.join(ROOT, 'docs', m.group(1))


def load():
    """Tables actuelles {LS, LSF}, où qu'elles soient."""
    s = open(F, encoding='utf8').read()
    f = cur_file(s)
    if f: return json.load(open(f, encoding='utf8'))
    o = {}
    for n in ('LS', 'LSF'):
        i, j = span(s, n); o[n] = json.loads(s[i:j])
    return o


def save(o):
    """Écrit les tables dans un nouveau fichier et met la page à jour (ATF, LSP)."""
    s = open(F, encoding='utf8').read()
    txt = json.dumps({'LS': o['LS'], 'LSF': o['LSF']}, ensure_ascii=False, separators=(',', ':'))
    h = hashlib.sha256(txt.encode()).hexdigest()[:10]
    os.makedirs(D, exist_ok=True)
    old = cur_file(s)
    name = f'd/attaques-{h}.json'
    open(os.path.join(ROOT, 'docs', name), 'w', encoding='utf8').write(txt)
    if old and os.path.abspath(old) != os.path.join(ROOT, 'docs', name) and os.path.exists(old): os.remove(old)
    lsp = [0] * len(o['LS'])
    for k, L in enumerate(o['LS']):
        for mk, _ in L: lsp[k] |= mk
    head = (f"const ATF='{name}';/* attaques apprenables LS / LSF : fichier chargé à la demande par atLoad() "
            "(tools/attaques/split_ls.py) */\nconst LSP=" + json.dumps(lsp, separators=(',', ':')) +
            ";/* LSP[n°-1] = jeux (bits GBIT) où l’espèce apprend des attaques, donc où elle existe (spIn) */")
    if cur_file(s):
        a = s.index("const ATF='"); b = s.index('\n', s.index('const LSP='))
        s = s[:a] + head + s[b:]
    else:
        i, j = span(s, 'LS'); a = s.rindex('\n', 0, i) + 1
        s = s[:a] + head + s[j + 1:]  # « ; » final retiré avec la table
        i, j = span(s, 'LSF'); a = s.rindex('\n', 0, i) + 1
        s = s[:a] + 'let LS=null,LSF={};' + s[j + 1:]
    open(F, 'w', encoding='utf8').write(s)
    return name


if __name__ == '__main__':
    s = open(F, encoding='utf8').read()
    if cur_file(s): print('déjà fait :', cur_file(s)); sys.exit()
    print('écrit', save(load()))
