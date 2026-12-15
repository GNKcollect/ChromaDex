import math,re,json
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
# ---- Jeux Switch (captures de l'utilisateur) : formes placées comme sur les captures (coordonnées de l'image), réduites par k
def rect(cx,cy,w,h,rot):
  a=math.radians(rot);c,s_=math.cos(a),math.sin(a);P=[(cx+x*c-y*s_,cy+x*s_+y*c) for x,y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]
  return 'M'+'L'.join('%.1f %.1f'%p for p in P)+'Z'
def ray(cx,cy,ang,r0,r1,w):
  a=math.radians(ang);ux,uy=math.cos(a),math.sin(a);px,py=-uy,ux
  return 'M%.1f %.1fL%.1f %.1fL%.1f %.1fZ'%(cx+ux*r0+px*w,cy+uy*r0+py*w,cx+ux*r1,cy+uy*r1,cx+ux*r0-px*w,cy+uy*r0-py*w)
def lens(x1,y1,x2,y2,w):
  """trait de lumière effilé aux deux bouts, de (x1,y1) à (x2,y2), demi-largeur w au milieu"""
  mx,my=(x1+x2)/2,(y1+y2)/2;dx,dy=x2-x1,y2-y1;l=math.hypot(dx,dy) or 1;px,py=-dy/l*w*2,dx/l*w*2
  return 'M%.1f %.1fQ%.1f %.1f %.1f %.1fQ%.1f %.1f %.1f %.1fZ'%(x1,y1,mx+px,my+py,x2,y2,mx-px,my-py,x1,y1)
def shapes(L,k,m=10):
  """L = [(type, x, y, taille, …, opacité facultative)] ; types : s5 étoile, o5 étoile creuse, s4 étincelle, sq carré creux, ry rayon (angle, longueur, demi-largeur) ;
  renvoie (svg, W, H), le dessin recalé en haut à gauche avec une marge m"""
  G={}
  for t,x,y,r,*a in L:
    X,Y,R=x*k,y*k,r*k;op=a[-1] if a and isinstance(a[-1],str) else '';a=[v for v in a if not isinstance(v,str)]
    if t=='s5':d=star5(X,Y,R,a[0] if a else -90,.5,.22);ev=0
    elif t=='o5':d=star5(X,Y,R,a[0],.5,.22)+star5(X,Y,R*.62,a[0],.5,.22);ev=1
    elif t=='s4':d=star4(X,Y,R,a[0] if a else 0,a[1] if len(a)>1 else .12);ev=0
    elif t=='sq':d=rect(X,Y,R*2,a[0]*k*2,a[1])+rect(X,Y,R*2-a[2]*k*2,a[0]*k*2-a[2]*k*2,a[1]);ev=1
    elif t=='ry':d=ray(X,Y,a[0],R,a[1]*k,a[2]*k);ev=0
    elif t=='ln':d=lens(X,Y,a[0]*k,a[1]*k,R);ev=0
    G.setdefault((op,ev),[]).append(d)
  N=[float(v) for d in sum(G.values(),[]) for v in re.findall(r'-?\d+\.?\d*',d)];xs,ys=N[0::2],N[1::2]
  dx,dy=m-min(xs),m-min(ys)
  out=''.join('<path%s%s d="%s"/>'%(' opacity="%s"'%op if op else '',' fill-rule="evenodd"' if ev else '',''.join(v)) for (op,ev),v in G.items())
  return '<g transform="translate(%.1f %.1f)">%s</g>'%(dx,dy,out),round(max(xs)+dx+m),round(max(ys)+dy+m)
# Let's Go (Pikachu) : nuée d'étoiles à 5 branches pâles, quelques étincelles
def glg():
  S=[(95,65,22),(155,62,13),(245,40,10),(200,90,10),(140,128,9),(80,140,15),(110,215,18),(210,165,10),(180,205,14),(245,215,11),(170,250,9),(275,260,10),(300,295,9),(365,300,12),(420,265,11),(470,230,9),(440,180,10),(420,140,12),(460,110,9),(395,95,10),(325,128,9),(360,40,9),(510,30,12),(560,40,16),(600,150,14),(660,175,20),(625,195,16),(600,240,10)]
  L=[('s5',x,y,r,-90+(i*23)%40-20,'.55') for i,(x,y,r) in enumerate(S)]+[('s4',x,y,r,0,.1) for x,y,r in [(235,160,9),(250,145,7),(410,160,8),(395,205,8),(330,190,6)]]
  return shapes(L,.42)
# Épée / Bouclier, étoiles (Ouistempo / Sonistrelle) : grandes étincelles en quadrillage + une étoile à 5 branches
def g8():
  P=[(190,160,70),(300,455,52),(20,455,60),(550,595,55),(440,685,60),(660,740,40),(680,795,45),(870,825,55),(765,955,40),(160,850,35),(265,855,35),(135,900,30),(820,445,45),(765,525,35)]
  return shapes([('s4',x,y,r,0,.07) for x,y,r in P]+[('s5',668,435,55,-100,'.6')],.21)
# Épée / Bouclier, carrés (Galvaran) : carrés lumineux creux, inclinés
def g8c():
  Q=[(755,85,32,40,22,9),(305,85,36,32,-10,9),(715,365,40,16,-8,8),(660,625,58,20,-4,9),(330,690,34,18,6,8),(40,630,30,26,10,8)]
  return shapes([('sq',x,y,w,h,r,t) for x,y,w,h,r,t in Q]+[('s4',x,y,r,a,.35,'.6') for x,y,r,a in [(540,165,10,30),(470,330,8,60),(590,470,7,20),(210,520,8,45),(560,690,9,10)]],.3)
# Diamant Étincelant / Perle Scintillante (Baudrive) : gerbe de rayons + étincelles autour du Pokémon
def gbd():
  c=(1390,420);R=[(-150,520,9),(-125,640,10),(-105,330,7),(-80,300,8),(-62,420,9),(-40,560,10),(-20,280,7),(15,240,7),(35,380,9),(60,310,8),(100,330,9),(150,300,7),(190,560,10),(205,250,7)]
  L=[('ry',c[0],c[1],30,a,l,w,'.45') for a,l,w in R]
  L+=[('s4',x,y,r,0,.1) for x,y,r in [(1310,295,40),(1450,270,45),(1560,380,45),(1240,420,35),(1520,520,35),(1280,560,30),(1405,610,40),(1560,250,25),(1690,430,25),(1150,330,20),(1330,720,20),(1600,700,20),(1180,570,15),(1630,330,18),(1340,180,15)]]
  return shapes(L,.2)
# Légendes Arceus (Zorua) : étoiles à 5 branches, étincelles et traits de lumière
def gla():
  L=[('s5',x,y,r,a) for x,y,r,a in [(1085,330,38,-80),(915,395,30,-100),(840,310,25,-90),(1045,255,18,-75),(930,215,17,-95),(1075,480,15,-85),(1120,155,8,-90)]]
  L+=[('s4',x,y,r,0,.1) for x,y,r in [(850,235,14),(855,405,16),(1060,370,13),(1090,430,15),(1060,455,10),(990,300,9)]]
  L+=[('ry',x,y,4,a,l,2.2,'.5') for x,y,a,l in [(1060,240,-34,120),(965,165,-105,70),(870,345,160,80),(1000,450,60,60)]]
  return shapes(L,.32)
# Écarlate / Violet (Lestombaile) : étoiles creuses, étincelles irisées
def gev():
  L=[('o5',x,y,r,a) for x,y,r,a in [(770,45,32,-100),(685,165,26,-80),(615,265,24,-95),(580,335,21,-85),(850,290,24,-100),(890,230,22,-75)]]
  L+=[('s4',x,y,r,0,.08) for x,y,r in [(570,200,45),(800,185,36),(780,300,30),(865,305,24),(745,125,30),(905,380,18)]]
  return shapes(L,.34)
# Légendes Z-A (image officielle de Xerneas shiny, photos/za-xerneas.jpg) : étoiles à 5 branches jaunes, étincelles cyan, traits de lumière en gerbe
def gza():
  L=[('s5',x,y,r,a) for x,y,r,a in [(792,327,16,-95),(1015,240,12,-85),(1150,417,19,-100),(1112,437,10,-80),(867,474,11,-90),(797,572,21,-95),(1132,605,23,-85)]]
  L+=[('s4',x,y,r,0,.1) for x,y,r in [(872,312,13),(847,370,12),(1117,350,13),(1062,367,7),(775,465,15),(762,420,5),(897,405,4),(892,500,8),(842,522,6),(1080,482,15),(1185,450,7),(1167,515,5),(1125,540,15),(920,559,6),(1002,569,5),(1020,582,4),(855,600,7),(1060,612,8),(1067,632,8),(945,630,14),(862,645,6)]]
  L+=[('s4',x,y,3,45,.3) for x,y in [(802,465),(815,468),(827,461),(1085,537),(1092,540),(1100,540)]]
  L+=[('ln',x1,y1,3,x2,y2,'.5') for x1,y1,x2,y2 in [(752,370,825,397),(775,402,820,412),(742,527,820,502),(827,287,865,322),(1125,475,1220,487),(975,592,975,687),(1010,620,1030,687)]]
  return shapes(L,.34)
out={}
for key,(inner,W,H),k,name in [('g2',spiral(),2,('2e génération','Or, Argent, Cristal')),('g3',g3(),2,('3e génération','Rubis, Saphir, Émeraude, Rouge Feu, Vert Feuille')),('g4',g4(),2,('4e génération','Diamant, Perle, Platine, HeartGold, SoulSilver')),('g5',g5(),1,('5e génération','Noir, Blanc, Noir 2, Blanc 2')),('g6',g6(),1,('6e génération','X, Y, Rubis Oméga, Saphir Alpha')),('g7',g7(),1,('7e génération','Soleil, Lune, Ultra-Soleil, Ultra-Lune')),('lg',glg(),1,('Let’s Go','Let’s Go Pikachu, Let’s Go Évoli')),('g8',g8(),1,('8e génération (étoiles)','Épée, Bouclier')),('g8c',g8c(),1,('8e génération (carrés)','Épée, Bouclier')),('bd',gbd(),1,('DEPS','Diamant Étincelant, Perle Scintillante')),('la',gla(),1,('Légendes Arceus','Légendes Arceus')),('g9',gev(),1,('9e génération','Écarlate, Violet')),('za',gza(),1,('Légendes Z-A','Légendes Z-A'))]:
  gw,gh=W*k,H*k;T=max(320,int(max(gw,gh)*2+48));T=(T+7)//8*8
  out[key]=dict(n=name[0],j=name[1],k=k,t=T,w=W,h=H,o=[[16,16],[16+T//2,16+T//2]],d=inner,px=key in('g2','g3','g4'))
  print(key,W,H,'tile',T)
json.dump(out,open(__import__('os').path.join(__import__('os').path.dirname(__file__),'motifs.json'),'w'),ensure_ascii=False)
