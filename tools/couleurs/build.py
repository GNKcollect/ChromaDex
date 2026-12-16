"""Empreintes de couleurs shiny / normal pour la détection du shiny par sa couleur (Détection auto).
Pour chaque famille de sprites et chaque espèce : cases de couleur (teinte + clarté) bien plus présentes dans le sprite
shiny que dans le normal (« s ») et l'inverse (« n »). Sprites : dépôt PokeAPI/sprites (versions de chaque jeu ; images
de Pokémon HOME pour la 6e gén. et après). Téléchargés dans raw/couleurs (ignoré par git).
Usage : python3 tools/couleurs/build.py  → docs/d/couleurs-<empreinte>.json + COLF dans docs/index.html"""
import os,io,json,re,hashlib,colorsys,concurrent.futures as cf,urllib.request
from PIL import Image
R='https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/'
FAM={'c':('versions/generation-ii/crystal/',251),'r':('versions/generation-iii/ruby-sapphire/',386),'e':('versions/generation-iii/emerald/',386),
 'f':('versions/generation-iii/firered-leafgreen/',386),'d':('versions/generation-iv/diamond-pearl/',493),'p':('versions/generation-iv/platinum/',493),
 'h':('versions/generation-iv/heartgold-soulsilver/',493),'b':('versions/generation-v/black-white/',649),'x':('other/home/',1025)}
RAW=os.path.join(os.path.dirname(__file__),'../../raw/couleurs')
def get(path):
  f=os.path.join(RAW,path.replace('/','_'))
  if os.path.exists(f):return open(f,'rb').read() or None
  try:b=urllib.request.urlopen(R+path,timeout=30).read()
  except Exception:b=b''
  os.makedirs(RAW,exist_ok=True);open(f,'wb').write(b);return b or None
NB=50
def cbin(r,g,b):
  """même calcul que colBin() dans index.html : 24 teintes × 2 clartés, + gris moyen et blanc ; -1 = ignoré (noir, contours)"""
  h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
  if v<.2:return -1
  if s<.25:return -1 if v<.3 else (48 if v<.75 else 49)
  return int(h*24)%24*2+(0 if v<.6 else 1)
def hist(b):
  im=Image.open(io.BytesIO(b)).convert('RGBA')
  if im.width>128:im=im.resize((128,128*im.height//im.width),Image.NEAREST)
  H=[0]*NB;n=0
  for r,g,bb,a in im.getdata():
    if a<128:continue
    k=cbin(r,g,bb)
    if k<0:continue
    H[k]+=1;n+=1
  return [x/n for x in H] if n>=20 else None
def sig(sp,pre):
  N=get(f'{pre}{sp}.png');S=get(f'{pre}shiny/{sp}.png')
  if not N or not S:return None
  hn,hs=hist(N),hist(S)
  if not hn or not hs:return None
  s=[k for k in range(NB) if hs[k]>=.04 and hs[k]>=2.5*hn[k]+.01]
  n=[k for k in range(NB) if hn[k]>=.04 and hn[k]>=2.5*hs[k]+.01]
  if not s or not n:return ''
  e=lambda L:''.join(chr(48+k) for k in L)
  return e(s)+'|'+e(n)
out={}
with cf.ThreadPoolExecutor(24) as ex:
  for f,(pre,mx) in FAM.items():
    L=list(ex.map(lambda sp:(sp,sig(sp,pre)),range(1,mx+1)))
    out[f]={str(sp):v for sp,v in L if v is not None}
    print(f,len(out[f]),sum(1 for v in out[f].values() if v),flush=True)
js=json.dumps(out,ensure_ascii=False,separators=(',',':'))
hh=hashlib.sha1(js.encode()).hexdigest()[:10]
D=os.path.join(os.path.dirname(__file__),'../../docs/d')
for x in os.listdir(D):
  if x.startswith('couleurs-'):os.remove(os.path.join(D,x))
open(os.path.join(D,f'couleurs-{hh}.json'),'w').write(js)
p=os.path.join(os.path.dirname(__file__),'../../docs/index.html');s=open(p,encoding='utf-8').read()
s=re.sub(r"const COLF='[^']*';",f"const COLF='d/couleurs-{hh}.json';",s)
open(p,'w',encoding='utf-8').write(s);print('ok',hh,len(js))
