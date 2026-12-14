# Étiquettes des cartouches 3DS (X, Y, Rubis Oméga, Saphir Alpha, Soleil, Lune, Ultra-Soleil, Ultra-Lune)
# Coins de l'étiquette relevés à la main sur la photo réduite à 600 px (haut gauche, haut droit, bas droit, bas gauche),
# étiquette redressée puis collée dans l'image du modèle 3DS (modeles/3ds.glb, zone 563–965 × 43–473), encoche du bas gauche gardée.
import os,json,struct,numpy as np,cv2
from PIL import Image
from etiquettes import clean
H=os.path.dirname(os.path.abspath(__file__))+'/';O=H+'work/m3d/';os.makedirs(O,exist_ok=True)
Q={'x':('x.jpg',[(65,58),(503,58),(503,527),(65,527)]),
   'y':('y.jpg',[(76,34),(500,31),(500,494),(82,497)]),
   'rubisomega':('rubisomega.jpg',[(67,120),(370,120),(370,446),(67,446)]),
   'saphiralpha':('saphiralpha.jpg',[(74,68),(497,68),(497,520),(74,520)]),
   'soleil':('soleil.webp',[(68,58),(507,58),(507,532),(68,532)]),
   'lune':('lune.webp',[(79,72),(499,72),(499,526),(79,526)]),
   'ultrasoleil':('ultrasoleil.webp',[(65,58),(507,58),(507,532),(65,532)]),
   'ultralune':('ultralune.webp',[(52,48),(515,48),(515,548),(52,548)])}
X0,Y0,X1,Y1=563,43,966,474
if __name__=='__main__':
  b=open(H+'modeles/3ds.glb','rb').read();l=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+l]);bin0=20+l+8
  bv=j['bufferViews'][j['images'][0]['bufferView']];o=bin0+bv.get('byteOffset',0);open(O+'3ds_atlas.png','wb').write(b[o:o+bv['byteLength']])
  base=Image.open(O+'3ds_atlas.png').convert('RGB');W,Hh=X1-X0,Y1-Y0;S=4
  for n,(f,q) in Q.items():
    im=Image.open(H+'photos/'+f).convert('RGB');w,h=im.size;k=max(w,h)/600
    src=np.float32([(x*k,y*k) for x,y in q]);dst=np.float32([(0,0),(W*S,0),(W*S,Hh*S),(0,Hh*S)])
    lab=cv2.warpPerspective(np.asarray(im),cv2.getPerspectiveTransform(src,dst),(W*S,Hh*S),flags=cv2.INTER_LANCZOS4)
    lab=clean(Image.fromarray(lab)).resize((W,Hh),Image.LANCZOS)
    at=base.copy();m=Image.new('L',(W,Hh),255);from PIL import ImageDraw;ImageDraw.Draw(m).polygon([(0,Hh-24),(0,Hh),(24,Hh)],fill=0)
    at.paste(lab,(X0,Y0),m);at.save(O+'lab3_'+n+'.png')
