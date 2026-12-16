#!/usr/bin/env python3
"""Remplace des tables de docs/index.html : python3 -I inject.py valeurs.json (objet {NOM: valeur})."""
import json, re, sys
F = __file__.rsplit('/', 1)[0] + '/../../docs/index.html'
s = open(F, encoding='utf8').read()
def span(n):
    m = re.search(r'(?:(?:const|let|var) |,)' + n + r'=([\[{])', s)
    if not m: raise SystemExit('introuvable : ' + n)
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
V = json.load(open(sys.argv[1], encoding='utf8'))
for n, v in V.items():
    if n in ('LS', 'LSF') and "const ATF='" in s: continue  # dans docs/d/attaques-….json, voir plus bas
    i, j = span(n); s = s[:i] + json.dumps(v, ensure_ascii=False, separators=(',', ':')) + s[j:]
open(F, 'w', encoding='utf8').write(s)
if ('LS' in V or 'LSF' in V) and "const ATF='" in s:
    import importlib.util
    sp = importlib.util.spec_from_file_location('split_ls', __file__.rsplit('/', 1)[0] + '/../attaques/split_ls.py')
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    o = m.load(); o.update({k: V[k] for k in ('LS', 'LSF') if k in V}); print('attaques :', m.save(o))
