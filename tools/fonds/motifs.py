import math,json
def rows2path(R,ox,oy):
  return ''.join('M%d %dh%dv1h-%dz'%(ox+a,oy+y,b-a+1,b-a+1) for y,rs in R.items() for a,b in rs)
def art(lines):
  R={}
  for y,l in enumerate(lines):
    rs=[];x=0
    while x<len(l):
      if l[x]!='.':
        a=x
        while x<len(l) and l[x]!='.':x+=1
        rs.append((a,x-1))
      else:x+=1
    R[y]=rs
  return R,len(lines[0]),len(lines)
# ---- Gen 2 (Cristal) : étincelles en croix, 6 tailles en spirale
G2=[art(s) for s in [
 ['.#.','###','.#.'],
 ['..#..','..#..','#####','..#..','..#..'],
 ['...#...','...#...','..###..','#######','..###..','...#...','...#...'],
 ['....#....','....#....','...###...','..#####..','#########','..#####..','...###...','....#....','....#....'],
 ['.....##.....','.....##.....','....####....','...######...','.##########.','############','############','.##########.','...######...','....####....','.....##.....','.....##.....'],
 ['.......##.......','.......##.......','.......##.......','......####......','......####......','.....######.....','...##########...','################','################','...##########...','.....######.....','......####......','......####......','.......##.......','.......##.......','.......##.......'],
]]
def spiral(b=3.0,th0=1.2,gap=3.0):
  # Spirale d'Archimède r=b*θ (sens horaire, en partant du haut) ; chaque étoile est posée pour que l'écart
  # entre les bords de deux étoiles voisines soit toujours le même (gap), comme dans l'animation de Cristal.
  pt=lambda t:(b*t*math.cos(t-math.pi/2-th0),b*t*math.sin(t-math.pi/2-th0))
  C=[pt(th0)];t=th0
  for i in range(1,len(G2)):
    need=(G2[i-1][1]+G2[i][1])/2+gap;x0,y0=C[-1]
    while math.hypot(pt(t)[0]-x0,pt(t)[1]-y0)<need:t+=0.001
    C.append(pt(t))
  C=[(-x,y) for x,y in C]  # symétrie verticale (miroir gauche-droite), comme sur la photo du Léviator
  P=[(R,round(x-w/2),round(y-h/2),w,h) for (R,w,h),(x,y) in zip(G2,C)]
  mx=min(p[1] for p in P);my=min(p[2] for p in P)
  d=''.join(rows2path(R,x-mx,y-my) for R,x,y,w,h in P)
  W=max(x-mx+w for R,x,y,w,h in P);H=max(y-my+h for R,x,y,w,h in P)
  spiral.guide=(C,mx,my,pt,th0,t)
  return '<path d="%s"/>'%d,W,H
# ---- Gen 3 (Zigzaton) : grandes et petites étoiles RSE
BIG={0:[(7,8)],1:[(6,9)],2:[(6,9)],3:[(6,9)],4:[(6,9)],5:[(0,15)],6:[(1,14)],7:[(3,12)],8:[(4,11)],9:[(4,11)],10:[(4,11)],11:[(3,6),(9,12)],12:[(3,5),(10,12)],13:[(3,3),(12,12)]}
SM={0:[(3,4)],1:[(2,5)],2:[(0,7)],3:[(1,6)],4:[(2,5)],5:[(1,2),(5,6)]}
def g3():
  P=[(BIG,16,16),(BIG,62,6),(SM,45,8),(SM,44,31),(SM,66,29),(SM,23,53),(SM,55,55)]
  mx=min(p[1] for p in P);my=min(p[2] for p in P)
  d=''.join(rows2path(R,x-mx,y-my) for R,x,y in P)
  W=max(x-mx+(16 if R is BIG else 8) for R,x,y in P);H=max(y-my+(14 if R is BIG else 6) for R,x,y in P)
  return '<path d="%s"/>'%d,W,H
# ---- Gen 4 (Mustéflott) : étincelles en losange, cercle resserré
S4,w4,h4=art(['....#....','...###...','...###...','.#######.','#########','.#######.','...###...','...###...','....#....'])
def g4():
  C=[(387,125),(233,156),(527,190),(139,282),(590,335),(148,440),(545,486),(257,555),(413,573)]
  cx=sum(c[0] for c in C)/len(C);cy=sum(c[1] for c in C)/len(C);k=0.55/4.1
  P=[(round((x-cx)*k-w4/2),round((y-cy)*k-h4/2)) for x,y in C]
  mx=min(p[0] for p in P);my=min(p[1] for p in P)
  d=''.join(rows2path(S4,x-mx,y-my) for x,y in P)
  return '<path d="%s"/>'%d,max(x-mx for x,y in P)+w4,max(y-my for x,y in P)+h4
# ---- Gen 5 (Mascaïman) : étoiles à 4 branches inclinées + 2 étincelles à anneau
def star4(cx,cy,R,rot,ri=.2):
  pts=[];s=''
  for k in range(4):
    a=math.radians(rot+90*k);b=math.radians(rot+90*k+45)
    p=(cx+R*math.cos(a),cy+R*math.sin(a));c=(cx+R*ri*math.cos(b),cy+R*ri*math.sin(b));pts.append((p,c))
  s='M%.1f %.1f'%pts[0][0]
  for k in range(4):
    p2=pts[(k+1)%4][0];c=pts[k][1];s+='Q%.1f %.1f %.1f %.1f'%(c[0],c[1],p2[0],p2[1])
  return s+'Z'
def cross(cx,cy,R,r):
  P=[]
  for k in range(8):
    a=math.radians(-90+45*k);d=R if k%2==0 else r;P.append('%.1f %.1f'%(cx+d*math.cos(a),cy+d*math.sin(a)))
  return 'M'+'L'.join(P)+'Z'
def ring(cx,cy,r,t):
  return 'M%.1f %.1fa%.1f %.1f 0 1 0 %.1f 0a%.1f %.1f 0 1 0 -%.1f 0Z'%(cx-r,cy,r,r,2*r,r,r,2*r)+'M%.1f %.1fa%.1f %.1f 0 1 0 %.1f 0a%.1f %.1f 0 1 0 -%.1f 0Z'%(cx-r+t,cy,r-t,r-t,2*(r-t),r-t,r-t,2*(r-t))
def g5():
  C=[(165,101,'s'),(302,119,'r'),(85,212,'s'),(355,245,'s'),(138,337,'r'),(273,352,'s')]
  k=.5;mx=min(c[0] for c in C)*k-26;my=min(c[1] for c in C)*k-26
  st='';rg=''
  for x,y,t in C:
    X=x*k-mx;Y=y*k-my
    if t=='s':st+=star4(X,Y,12.5,-72,.2)
    else:st+=cross(X,Y,19,2.2);rg+=ring(X,Y,10,1.8)
  W=max(c[0] for c in C)*k-mx+26;H=max(c[1] for c in C)*k-my+26
  return '<path d="%s"/><path fill-rule="evenodd" d="%s"/>'%(st,rg),round(W),round(H)
# ---- Gen 6 (Wattouat, photo de l'utilisateur) : 8 grandes étoiles à 4 branches en X + 6 petites en +, en cercle
def g6():
  B=[(224,40),(294,46),(164,75),(334,106),(152,146),(320,177),(192,204),(261,216)]
  S=[(129,75),(360,82),(127,170),(355,179),(192,237),(285,241)]
  k=.85;m=14;C=B+S;mx=min(c[0] for c in C)*k-m;my=min(c[1] for c in C)*k-m
  d=''.join(star4(x*k-mx,y*k-my,12*k,45,.12) for x,y in B)+''.join(star4(x*k-mx,y*k-my,7*k,0,.1) for x,y in S)
  W=max(c[0] for c in C)*k-mx+m;H=max(c[1] for c in C)*k-my+m
  return '<path d="%s"/>'%d,round(W),round(H)
# ---- Gen 7 (Rocabot, captures de l'utilisateur) : grande étoile à 5 branches arrondies derrière le Pokémon (plus pâle),
#      étoile moyenne + petite collée en bas à gauche, petite étoile à droite, étincelles à 4 branches autour
def star5(cx,cy,R,rot,ri=.48,t=.2):
  V=[]
  for k in range(10):
    a=math.radians(rot+36*k);r=R if k%2==0 else R*ri;V.append((cx+r*math.cos(a),cy+r*math.sin(a)))
  s=''
  for k in range(0,10,2):
    P=V[k];A=V[k-1];B=V[k+1];a=(P[0]+(A[0]-P[0])*t,P[1]+(A[1]-P[1])*t);b=(P[0]+(B[0]-P[0])*t,P[1]+(B[1]-P[1])*t)
    s+=('M' if not s else 'L')+'%.1f %.1f'%a+'Q%.1f %.1f %.1f %.1f'%(P[0],P[1],b[0],b[1])+'L%.1f %.1f'%B
  return s+'Z'
def g7():
  k=.3;m=10
  big=(490,235,280,-106);mid=[(355,335,62,-100),(402,388,24,-80),(830,312,20,-90)]
  sp=[(330,185,30),(232,265,38),(305,362,26),(88,315,14),(52,395,13),(820,350,15),(740,468,11),(290,90,11),(458,45,12),(640,120,10)]
  E=[(x,y,r) for x,y,r,a in [big]+mid]+sp;mx=min(x-r for x,y,r in E)*k-m;my=min(y-r for x,y,r in E)*k-m
  d0=star5(big[0]*k-mx,big[1]*k-my,big[2]*k,big[3],.5,.22)
  d1=''.join(star5(x*k-mx,y*k-my,r*k,a,.5,.25) for x,y,r,a in mid)
  d2=''.join(star4(x*k-mx,y*k-my,r*k,0,.12) for x,y,r in sp)
  W=max(x+r for x,y,r in E)*k-mx+m;H=max(y+r for x,y,r in E)*k-my+m
  return '<path opacity=".35" d="%s"/><path d="%s"/>'%(d0,d1+d2),round(W),round(H)
out={}
for key,(inner,W,H),k,name in [('g2',spiral(),2,('2e génération','Or, Argent, Cristal')),('g3',g3(),2,('3e génération','Rubis, Saphir, Émeraude, Rouge Feu, Vert Feuille')),('g4',g4(),2,('4e génération','Diamant, Perle, Platine, HeartGold, SoulSilver')),('g5',g5(),1,('5e génération','Noir, Blanc, Noir 2, Blanc 2')),('g6',g6(),1,('6e génération','X, Y, Rubis Oméga, Saphir Alpha')),('g7',g7(),1,('7e génération','Soleil, Lune, Ultra-Soleil, Ultra-Lune'))]:
  gw,gh=W*k,H*k;T=max(320,int(max(gw,gh)*2+48));T=(T+7)//8*8
  out[key]=dict(n=name[0],j=name[1],k=k,t=T,w=W,h=H,o=[[16,16],[16+T//2,16+T//2]],d=inner,px=key not in('g5','g6','g7'))
  print(key,W,H,'tile',T)
json.dump(out,open(__import__('os').path.join(__import__('os').path.dirname(__file__),'motifs.json'),'w'),ensure_ascii=False)
