"""Noms des lieux de capture des jeux Switch (import de sauvegarde) -> LOCSW dans docs/index.html.
Source : listes de textes des jeux (fichiers text_<jeu>_<banque>_fr.txt rangés dans PKHeX.Core/Resources/text/locations/
de PKHeX ; ce sont des données, aucun code n'est repris). Usage : python3 build_loc.py <dossier des .txt>
Numéro d'un lieu = banque + n° de ligne (0, 30000, 40000, 60000)."""
import sys,os,json,re
D=sys.argv[1];FAM={'gg':'gg','swsh':'sw','bdsp':'bd','la':'la','sv':'sv','za':'za'}
out={}
for f,k in FAM.items():
  t={}
  for b in ('00000','30000','40000','60000'):
    p=os.path.join(D,f'text_{f}_{b}_fr.txt')
    if not os.path.exists(p):continue
    for i,l in enumerate(open(p,encoding='utf-8-sig').read().split('\n')):
      l=l.strip()
      if not l or l.startswith('－') or l.startswith('[~'):continue
      l=l.replace("'",'’')
      t[int(b)+i]=l
  out[k]=t
js='const LOCSW='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';'
h='docs/index.html';s=open(h,encoding='utf-8').read()
if 'const LOCSW=' in s: s=re.sub(r'const LOCSW=\{.*?\}\};',lambda m:js,s,count=1,flags=re.S)
else: s=s.replace('const GAME8=',js+'\nconst GAME8=',1)
open(h,'w',encoding='utf-8').write(s);print(len(js),{k:len(v) for k,v in out.items()})
