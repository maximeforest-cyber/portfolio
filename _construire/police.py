"""La police « Ecriture », d'après l'écriture de Maxime : python3 _construire/police.py

Refait feuille/polices/ecriture.woff2 et ecriture-gras.woff2 ; reconstruire ensuite (augmenter V).
Chaque lettre et chaque chiffre a trois tracés (a, b, c) qui alternent (règle « calt »),
pour que deux signes voisins ne soient jamais des copies.
"""
import math,random
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
G={}
def g(c,a,*s): G[c]=(a,[[tuple(map(float,p.split(','))) for p in q.split()] for q in s])
BOL='32,33 19,40 5,27 4,9 14,0 26,12 34,37'
g('a',48,BOL+' 34,37 33,13 39,1 49,6')
g('b',40,'13,102 7,60 4,20 12,1 26,3 32,18 25,31 9,25')
g('c',36,'31,33 21,41 8,30 4,12 13,0 26,2 37,9')
g('d',50,'32,33 18,40 4,26 4,8 14,0 27,14 34,34','40,98 35,40 35,10 42,0 51,6')
g('e',37,'0,10 15,15 28,27 25,39 14,38 5,20 10,3 23,0 38,9')
g('f',27,'0,8 17,36 31,84 26,104 17,90 14,30 13,-38 6,-62 0,-50 9,-14 27,8')
g('g',43,BOL+' 34,37 33,0 29,-50 17,-68 5,-56')
g('h',48,'0,6 15,34 29,82 24,104 16,90 11,40 8,0 8,0 15,29 27,40 33,27 33,7 40,0 49,6')
g('ı',20,'4,38 4,11 10,0 20,6'); g('ȷ',22,'12,38 11,-10 7,-54 -4,-68 -14,-54')
g('k',42,'0,6 15,34 27,82 22,102 15,88 10,40 7,0','8,18 22,40 30,32 12,19 24,4 34,0 43,6')
g('l',27,'0,6 15,34 27,80 22,104 14,92 9,50 7,16 13,0 27,8')
g('m',62,'3,38 6,0 6,0 11,29 21,40 26,27 25,0 25,0 31,29 42,40 47,25 47,8 53,0 62,6')
g('n',43,'3,38 6,0 6,0 12,29 23,40 28,26 28,8 34,0 43,6')
g('o',41,'21,40 6,30 4,10 15,0 29,9 32,27 21,40 24,34 33,32 43,35')
g('p',41,'6,40 4,0 1,-64','5,20 15,39 29,36 34,18 24,1 8,4')
g('q',44,BOL+' 34,37 31,-20 28,-66')
g('r',32,'3,38 6,0 6,0 10,25 20,39 32,35')
g('s',32,'0,4 13,20 20,41 20,41 26,18 20,2 5,2')
g('t',28,'14,74 10,32 11,6 18,0 28,6','0,43 27,47')
g('u',46,'4,38 4,12 12,0 24,10 31,38 31,38 31,12 37,0 47,6')
g('v',39,'3,38 6,12 14,0 26,12 29,33 21,37 25,29 40,33')
g('w',55,'3,38 6,10 14,0 23,14 25,36 25,36 27,8 35,0 46,15 48,35 41,36 45,30 56,33')
g('x',42,'2,34 13,40 20,25 14,3 2,5','37,37 25,36 19,17 27,1 42,6')
g('y',43,'4,38 5,14 15,3 27,15 34,38 34,38 32,-10 26,-56 13,-68 2,-55')
g('z',35,'4,37 29,38 29,38 4,2 4,2 34,4')
g('A',49,'4,0 6,50 13,80 13,80 34,81 34,81 38,40 40,0','4,37 40,39')
g('B',46,'8,80 6,0','4,76 26,80 34,62 24,46 8,43 8,43 32,40 39,20 27,2 5,0')
g('C',47,'41,71 27,80 10,60 6,28 17,2 33,0 44,8')
g('D',53,'8,80 6,0','2,77 28,76 45,50 39,14 20,0 4,0')
g('E',42,'38,82 8,78 8,78 6,0 6,0 38,2','6,42 32,44'); g('F',38,'42,86 8,75 8,75 6,0','6,41 31,44')
g('G',50,'41,71 28,80 10,60 6,26 17,2 32,5 40,34 40,34 41,-6','22,33 45,35')
g('H',53,'8,80 6,0','44,81 43,0','6,40 44,43'); g('I',19,'10,80 8,0'); g('J',36,'28,80 27,16 16,0 2,12')
g('K',46,'8,80 6,0','42,78 8,36 8,36 25,18 44,0'); g('L',40,'8,80 6,2 6,2 38,2')
g('M',60,'5,0 8,80 8,80 28,38 28,38 50,81 50,81 52,0'); g('N',53,'6,0 8,80 8,80 41,0 41,0 44,81')
O='29,80 9,62 6,24 23,0 43,18 46,56 29,80 20,78'
g('O',53,O); g('Q',55,O,'30,20 50,-6')
P='1,64 14,81 35,77 36,53 23,39 8,38'
g('P',41,'9,78 6,0',P); g('R',46,'9,78 6,0',P,'16,38 28,18 45,0')
g('S',44,'40,73 26,81 10,69 14,48 33,32 36,11 20,0 3,8'); g('T',46,'0,77 50,82','26,80 22,0')
g('U',55,'8,80 5,20 19,0 37,14 44,80 44,80 43,8 53,3'); g('V',45,'4,80 22,0 22,0 42,81')
g('W',64,'4,80 16,0 16,0 32,60 32,60 46,0 46,0 60,81'); g('X',46,'5,80 40,0','42,80 4,0')
g('Y',44,'4,80 13,50 22,43','42,81 30,40 16,0'); g('Z',46,'5,78 40,80 40,80 4,2 4,2 42,3')
g('0',44,'22,76 7,58 5,22 19,0 34,16 37,52 22,76'); g('1',28,'0,48 16,77 16,77 15,0')
g('2',42,'6,62 18,77 33,66 27,40 5,2 5,2 38,3'); g('3',40,'6,68 20,77 31,64 24,46 12,42 12,42 30,36 32,14 18,0 3,8')
g('4',42,'12,77 4,36 4,36 38,38','31,58 29,0'); g('5',40,'35,77 11,75 11,75 8,45 24,46 34,26 24,3 4,4')
g('6',40,'27,78 10,52 5,20 16,0 31,10 29,32 15,36 6,24'); g('7',38,'4,75 34,76 34,76 14,0','12,38 32,40')
g('8',42,'32,66 18,77 8,63 20,44 34,24 22,0 7,12 14,36 31,54 32,66'); g('9',40,'31,58 20,76 6,62 9,42 24,42 32,62 32,62 29,24 20,0')
g('.',18,'8,1 9,2'); g(',',18,'10,6 3,-14'); g(':',20,'10,34 11,35','9,2 10,3'); g(';',20,'10,34 11,35','10,6 3,-14')
g("'",16,'12,98 6,74'); g('’',16,'12,98 6,74'); g('-',34,'5,25 28,27'); g('/',36,'4,-10 32,90'); g('+',42,'6,28 36,30','21,46 20,12')
g('(',24,'20,94 6,54 8,10 18,-10'); g(')',24,'5,94 18,54 14,10 3,-10'); g('!',20,'12,82 10,24','9,1 10,2'); g('?',36,'5,62 17,78 30,66 24,46 15,36 15,20','14,1 15,2')
g('…',52,'8,1 9,2','25,1 26,2','42,1 43,2'); g('«',42,'20,40 5,22 5,22 18,4','36,40 21,22 21,22 34,4'); g('»',42,'6,40 21,22 21,22 8,4','22,40 37,22 37,22 24,4')
g('@',66,'40,40 26,42 20,24 30,14 40,24 44,44 44,44 42,20 52,18 60,40 48,68 22,68 4,40 10,8 34,-4 52,2'); g('œ',68,'21,40 6,30 4,10 15,0 28,9 31,24 21,40 21,40','31,12 46,16 59,28 56,39 45,38 36,20 41,3 54,0 69,9')
g('_',40,'0,-6 40,-6'); g('&',50,'44,20 28,0 8,6 8,26 28,52 26,74 14,72 14,54 46,2'); g('%',56,'12,76 4,62 14,52 20,66 12,76','46,78 8,0','44,28 36,14 46,2 54,16 44,28')
AC={'´':'-7,53 11,62','`':'-10,63 6,54','^':'-9,53 1,63 1,63 10,54','¨':None}
def acc(n,b,m,x,dy=0):
    a,s=G[b]; e=[['-7,57 -6,58','7,58 8,59']] if m=='¨' else [[AC[m]]]
    G[n]=(a,s+[[(float(u)+x,float(v)+dy) for u,v in (p.split(',') for p in q.split())] for q in e[0]])
G['i']=(G['ı'][0],G['ı'][1]+[[(7,57),(8,59)]]); G['j']=(G['ȷ'][0],G['ȷ'][1]+[[(13,57),(14,59)]])
for n,b,m,x in [('é','e','´',20),('è','e','`',18),('ê','e','^',18),('ë','e','¨',18),('à','a','`',20),('â','a','^',20),('î','ı','^',5),('ï','ı','¨',5),('ô','o','^',18),('ù','u','`',18),('û','u','^',18)]: acc(n,b,m,x)
acc('É','E','´',24,36);acc('À','A','`',24,34);acc('È','E','`',24,36);acc('Ê','E','^',24,36)
G['ç']=(G['c'][0],G['c'][1]+[[(16,0),(20,-10),(10,-16)]])
# Les chiffres : trois tracés dessinés un par un, boucles mal fermées, hauteurs et penchés différents.
CHIFFRES={
 '0':['28,74 11,68 3,40 9,7 21,0 35,14 38,48 28,74 12,81','18,75 5,53 6,17 20,-3 36,18 37,54 29,73','32,80 14,74 4,46 5,13 17,1 33,7 41,38 35,62 20,70'],
 '1':['1,51 17,78 17,78 14,1','3,57 14,74 14,74 16,-3','0,46 18,80 18,80 13,2'],
 '2':['5,60 17,78 34,68 26,40 4,3 4,3 22,5 39,1','8,66 23,76 32,59 21,33 6,0 6,0 38,6','4,63 14,80 31,73 30,47 7,4 7,4 21,1 37,4'],
 '3':['6,70 21,77 31,63 23,45 11,42 11,42 31,35 32,12 17,-1 2,9','4,65 17,79 32,69 25,49 14,43 14,43 29,38 35,19 22,1 5,5','8,72 24,75 29,59 20,44 10,40 10,40 28,33 30,10 14,-2 1,11'],
 '4':['13,78 3,34 3,34 39,39','32,59 28,-1','10,74 5,38 5,38 37,35','29,55 31,-4','15,80 2,31 2,31 40,36','33,63 27,2'],
 '5':['36,79 11,74 11,74 7,45 25,47 34,25 23,2 3,5','33,74 13,76 13,76 9,43 22,45 36,29 27,5 6,1','37,76 10,77 10,77 8,47 27,46 32,22 19,-1 2,7'],
 '6':['30,81 11,56 3,21 15,-1 33,8 31,32 17,38 8,30','25,75 8,48 6,16 19,1 33,14 27,33 12,33 7,20','27,78 14,58 5,26 12,1 30,4 35,26 22,41 3,24'],
 '7':['3,73 35,78 35,78 24,42 13,-1','11,37 32,41','5,77 33,74 33,74 21,36 16,2','9,41 31,37','2,75 36,76 36,76 27,45 11,-3','14,36 34,43'],
 '8':['35,69 18,79 6,63 21,43 36,21 21,-1 5,12 15,37 32,54 30,64','33,63 21,76 9,66 18,46 33,27 25,1 8,9 12,33 29,52 34,66','27,70 14,75 8,60 23,42 37,18 19,0 4,16 17,39 35,59 27,79'],
 '9':['29,67 18,78 5,62 10,41 25,43 34,72 34,72 31,26 17,-3','30,55 17,74 5,58 12,40 27,47 31,60 31,60 31,22 23,1','33,63 23,77 8,67 8,45 22,40 34,61 34,61 27,28 16,-1']}
VC={}
for c,q in CHIFFRES.items():
    t=[[tuple(map(float,p.split(','))) for p in k.split()] for k in q];n=len(t)//3
    G[c]=(G[c][0],t[:n]);VC[c+'b']=t[n:2*n];VC[c+'c']=t[2*n:]
for c in list(G):
    a,st=G[c]
    k=.78 if (c.isupper() or c.isdigit()) and c not in 'ÉÀÈÊ' else (.78 if c in 'ÉÀÈÊ' else 1)
    lx=1.0 if k<1 else 1.13
    haut=lambda y:y if y<50 or k<1 else 50+(y-50)*.86
    taille=lambda s:[[(x*lx*(.92 if k<1 else 1),haut(y*k)) for x,y in q] for q in s]
    G[c]=(a*lx,taille(st))
    for v in 'bc':
        if c+v in VC: VC[c+v]=taille(VC[c+v])
def refaire():
    for c,a,q in [('x',46,['3,34 11,39 19,24 27,4 42,5','38,39 24,22 4,0']),('°',24,['12,78 5,70 11,62 18,69 12,78']),('r',36,['2,36 7,0','7,0 10,25 20,38 29,33 31,24']),
      ('p',43,['10,50 7,0 3,-60','6,20 16,38 30,36 34,18 25,2 10,6']),('l',32,['0,6 18,32 33,72 27,92 16,82 10,46 9,14 15,0 32,8']),
      ('b',42,['2,8 14,36 25,76 20,92 11,78 6,30 8,4 22,0 34,16 31,32 20,34'])]: G[c]=(a,[[tuple(map(float,p.split(','))) for p in k.split()] for k in q])
refaire()
V={'g':[[tuple(map(float,p.split(','))) for p in k.split()] for k in ['36,33 22,41 6,27 4,9 16,0 30,12 38,37','38,37 37,0 33,-46 20,-66 8,-54 16,-28 34,-6 48,8']],
 'x':[[tuple(map(float,p.split(','))) for p in k.split()] for k in ['2,33 12,40 21,20 30,2 45,7','42,41 22,19 3,-3']],
 'e':[[tuple(map(float,p.split(','))) for p in '2,12 20,18 32,30 24,41 9,32 6,10 20,0 40,8'.split()]],
 't':[[tuple(map(float,p.split(','))) for p in k.split()] for k in ['15,72 13,34 13,2','2,50 30,56']]}
def lisse(p):
    out=[]
    for k in range(len(p)-1):
        a=p[k-1] if k else p[0];b,c=p[k],p[k+1];d=p[k+2] if k+2<len(p) else c
        n=max(2,int(math.dist(b,c)/4))
        for i in range(n):
            t=i/n; al=.5
            out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    return out+[p[-1]]
def bande(pts,w):
    L=[];R=[];n=len(pts)
    for i,(x,y) in enumerate(pts):
        a,b=pts[max(0,i-1)],pts[min(n-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1
        r=w/2*(1+.05*math.sin(i*.35));nx,ny=-dy/l*r,dx/l*r;L.append((x+nx,y+ny));R.append((x-nx,y-ny))
    def cap(c,p,q):
        a0=math.atan2(p[1]-c[1],p[0]-c[0]);r=math.dist(c,p);return [(c[0]+r*math.cos(a0-math.pi*k/7),c[1]+r*math.sin(a0-math.pi*k/7)) for k in range(1,7)]
    return L+cap(pts[-1],L[-1],R[-1])+R[::-1]+cap(pts[0],R[0],L[0])
S=9.4
def bouge(st,rnd,f=1):
    """Un signe retracé à la main : chaque point bouge un peu, un coin ou une jonction reste joint."""
    sx,sy,sk,oy=1+f*rnd.uniform(-.05,.05),1+f*rnd.uniform(-.07,.06),f*rnd.uniform(-.07,.09),f*rnd.uniform(-2,2);d={}
    def p(x,y):
        if (x,y) not in d: d[x,y]=(x*sx+y*sk+f*rnd.uniform(-1.3,1.3),y*sy+oy+f*rnd.uniform(-1.3,1.3))
        return d[x,y]
    return [[p(*u) for u in q] for q in st]
def dessin(st,w,rnd=None):
    pen=TTGlyphPen(None)
    if rnd: sx,sy,sk=1+rnd.uniform(-.08,.08),1+rnd.uniform(-.09,.07),rnd.uniform(-.09,.07);oy=rnd.uniform(-3.5,3.5)
    for q in st:
        if rnd: q=[((x*sx+y*sk+rnd.uniform(-.8,.8)),y*sy+oy+rnd.uniform(-.8,.8)) if True else 0 for x,y in q]
        # garder les coins confondus apres le tremblement
        if rnd:
            src=q
        q=[(x+y*.015,y) for x,y in q]
        seg=[[q[0]]]
        for i in range(1,len(q)):
            if math.dist(q[i],q[i-1])<(2.4 if rnd else .01) and 1<=i<len(q)-1 and i>1: seg.append([seg[-1][-1]])
            else: seg[-1].append(q[i])
        for s in seg:
            if len(s)<2: continue
            b=bande(lisse(s),w);pen.moveTo(tuple(round(v*S) for v in b[0]))
            for p in b[1:]: pen.lineTo(tuple(round(v*S) for v in p))
            pen.closePath()
    gl=pen.glyph()
    if gl.numberOfContours>0: gl.flags[0]|=0x40
    return gl
def police(nom,w,fic):
    rnd=random.Random(7);ordre=['.notdef','space'];cm={32:'space',160:'space'};gl={'.notdef':TTGlyphPen(None).glyph(),'space':TTGlyphPen(None).glyph()};mt={'.notdef':(400,0),'space':(int(38*S),0)}
    base=[]
    for c,(a,s) in G.items():
        n='u%04X'%ord(c);cm[ord(c)]=n;ordre.append(n);mt[n]=(round(a*S),0)
        if c.isupper() or c.isdigit():
            # un tirage par signe, le même en maigre et en gras ; les minuscules gardent le leur
            r2=random.Random('stylo'+c);f=1.35 if c.isdigit() else 1.35
            gl[n]=dessin(bouge(s,r2,f*.8),w)
            for v in 'bc':
                ordre.append(n+'.'+v);gl[n+'.'+v]=dessin(bouge(VC.get(c+v,s),r2,f),w);mt[n+'.'+v]=(round(a*S*r2.uniform(.98,1.04)),0)
            base.append(n);continue
        gl[n]=dessin(s,w)
        if c.isalpha() and c.islower():
            for v in 'bc':
                ordre.append(n+'.'+v);gl[n+'.'+v]=dessin(V.get(c,s) if v=='b' else s,w,rnd);mt[n+'.'+v]=(round(a*S*rnd.uniform(.97,1.06)),0)
            base.append(n)
    fb=FontBuilder(1000,isTTF=True);fb.setupGlyphOrder(ordre);fb.setupCharacterMap(cm);fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({n:(mt[n][0],getattr(gl[n],'xMin',0) or 0) for n in ordre});fb.setupHorizontalHeader(ascent=1060,descent=-740)
    fb.setupNameTable({'familyName':'Ecriture','styleName':nom});fb.setupOS2(sTypoAscender=1060,sTypoDescender=-740,usWinAscent=1060,usWinDescent=740,usWeightClass=700 if nom=='Bold' else 400);fb.setupPost()
    A='['+' '.join(base)+']';B='['+' '.join(n+'.b' for n in base)+']';C='['+' '.join(n+'.c' for n in base)+']'
    P='['+' '.join('u%04X'%ord(c) for c in ".,:/-'’")+']'  # l'alternance continue après un point (adresses IP)
    addOpenTypeFeaturesFromString(fb.font,f"feature calt {{ sub {A} {A}' by {B}; sub {B} {A}' by {C}; sub {A} {P} {A}' by {B}; sub {B} {P} {A}' by {C}; }} calt;")
    fb.font.flavor='woff2'
    fb.save(fic+'.woff2')
if __name__=='__main__':
    P=Path(__file__).resolve().parent.parent/'feuille/polices'
    police('Regular',8,str(P/'ecriture'));police('Bold',9.6,str(P/'ecriture-gras'))
