"""Tables pour l'import des sauvegardes Switch (Let's Go, Épée/Bouclier, DEPS, Légendes Arceus).
Usage : python3 -I build_tables.py <dossier csv PokeAPI> ../../docs/index.html
Écrit (ou remplace) la ligne `const GW8=…` dans index.html :
  GW8 / GR8 = courbe d'expérience (growth_rate_id) et sexe (gender_rate) des espèces 808 à 1025,
  AB8 = noms français des talents 234 et plus, MV8 = noms français des attaques 729 et plus (id du jeu = id PokeAPI).
Les noms d'attaques doivent exister dans MV (sinon ils sont signalés)."""
import csv,sys,json,re
D,H=sys.argv[1],sys.argv[2]
sp={int(r['id']):r for r in csv.DictReader(open(D+'/pokemon_species.csv',encoding='utf-8'))}
GW=[int(sp[i]['growth_rate_id']) for i in range(808,1026)]
GR=[int(sp[i]['gender_rate']) for i in range(808,1026)]
def names(f,lo):
    n={}
    for r in csv.reader(open(D+'/'+f,encoding='utf-8')):
        if r[0].isdigit() and r[1]=='5' and lo<=int(r[0])<10000: n[int(r[0])]=r[2].replace("'",'’')
    hi=max(n);return [n.get(i,'') for i in range(lo,hi+1)]
AB=names('ability_names.csv',234);MV=names('move_names.csv',729)
html=open(H,encoding='utf-8').read()
mvset=set(re.findall(r'\["([^"]+)",\d',html[html.index('const MV=['):html.index('const MV=[')+400000]))
miss=[x for x in MV if x and x not in mvset]
print('attaques absentes de MV :',len(miss),miss[:80],file=sys.stderr)
line='const GW8='+json.dumps(GW,separators=(',',':'))+',GR8='+json.dumps(GR,separators=(',',':'))+',AB8='+json.dumps(AB,ensure_ascii=False,separators=(',',':'))+',MV8='+json.dumps(MV,ensure_ascii=False,separators=(',',':'))+';'
if '\nconst GW8=' in html: html=re.sub(r'\nconst GW8=[^\n]*',lambda m:'\n'+line,html)
else: print('ligne const GW8 à placer à la main',file=sys.stderr);open('gw8.js','w').write(line)
open(H,'w',encoding='utf-8').write(html)
