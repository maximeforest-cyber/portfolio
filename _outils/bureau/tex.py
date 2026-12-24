from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,random
random.seed(4)
def F(n,s): return ImageFont.truetype('tex/'+n+'.ttf',int(s))
MONO='/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'
# ---- couverture 17,6 x 22,6 cm, 100 px/cm
W,H=1760,2260
c=Image.new('RGB',(W,H),(24,48,112)); d=ImageDraw.Draw(c)
d.rectangle((0,0,170,H),fill=(14,27,64))
d.line((172,0,172,H),fill=(8,16,40),width=5)
S=2; e=Image.new('RGBA',(1100*S,600*S),(0,0,0,0)); x=ImageDraw.Draw(e)
x.rounded_rectangle((0,0,1100*S-1,600*S-1),26*S,fill=(250,247,236,255))
x.rounded_rectangle((26*S,26*S,1074*S,574*S),14*S,outline=(196,52,58,255),width=5*S)
x.text((550*S,235*S),'Portfolio',font=F('ecriture-gras',215*S),fill=(27,58,158),anchor='mm')
x.line((190*S,372*S,910*S,372*S),fill=(196,52,58,120),width=3*S)
x.text((550*S,455*S),'Maxime Forest',font=F('ecriture',104*S),fill=(27,58,158),anchor='mm')
e=e.resize((1100,600),Image.LANCZOS)
c.paste(e,(170+(W-170-1100)//2,560),e); c.save('tex/couv.png')
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((170+(W-170-1100)//2,560,170+(W-170-1100)//2+1100,1160),26,fill=255); m.save('tex/couv_m.png')
# ---- ecran 2048x1152
W,H=2048,1152
s=Image.new('RGB',(W,H)); px=s.load()
for y in range(H):
    for xx in range(W):
        r=math.hypot((xx-1450)/1500,(y-500)/900); k=max(0,1-r); px[xx,y]=(int(8+16*k),int(12+40*k),int(28+92*k))
d=ImageDraw.Draw(s)
d.rounded_rectangle((90,120,1010,960),22,fill=(10,14,26),outline=(52,72,120),width=3)
d.rounded_rectangle((90,120,1010,180),22,fill=(26,34,58)); d.rectangle((90,158,1010,180),fill=(26,34,58))
for i,q in enumerate(((255,95,86),(255,189,46),(39,201,63))): d.ellipse((118+i*42,138,142+i*42,162),fill=q)
f=ImageFont.truetype(MONO,35); y=220
for a,b in (('maxime@omen:~$ ','ping forestmaxime-pf.fr'),('','64 octets : temps=9 ms'),('','64 octets : temps=8 ms'),('','2 envoyés, 2 reçus, 0 % perdu'),('',''),('maxime@omen:~$ ','git status'),('','rien à valider'),('',''),('maxime@omen:~$ ','./ouvrir portfolio'),('','ouverture du cahier...')):
    d.text((125,y),a,font=f,fill=(92,224,150)); d.text((125+d.textlength(a,font=f),y),b,font=f,fill=(236,241,255) if a else (150,170,214)); y+=64
d.rectangle((125,y+4,147,y+42),fill=(236,241,255))
# topologie
N={'Internet':(1530,250),'pare-feu':(1530,480),'switch':(1530,710),'serveur':(1240,930),'poste':(1530,960),'Wi-Fi':(1820,930)}
def L(a,b): d.line((*N[a],*N[b]),fill=(96,150,255),width=7)
L('Internet','pare-feu');L('pare-feu','switch')
for q in('serveur','poste','Wi-Fi'): L('switch',q)
f=ImageFont.truetype(MONO,38)
for n,(a,b) in N.items():
    w=d.textlength(n,font=f)/2+34; d.rounded_rectangle((a-w,b-42,a+w,b+42),20,fill=(18,32,74),outline=(120,170,255),width=5); d.text((a,b),n,font=f,fill=(240,245,255),anchor='mm')
d.rectangle((0,1092,W,H),fill=(12,17,34))
for i in range(6): d.rounded_rectangle((830+i*68,1104,870+i*68,1142),9,fill=[(70,130,255),(240,180,60),(90,210,150),(230,90,100),(160,120,250),(200,210,230)][i])
s.save('tex/ecran.png')
# ---- souris vue de dessus 68x124 mm, 12 px/mm (avant en haut)
K=12*2; W,H=68*K,124*K; t=Image.new('RGB',(W,H),(17,17,19)); g=Image.new('RGB',(W,H),0); d=ImageDraw.Draw(t); j=ImageDraw.Draw(g)
p=lambda *a:[tuple(v*K for v in q) for q in a]
N=(3,3,4)
# flancs en caoutchouc
for sg in(1,-1):
    X=lambda v:34+sg*v
    pts=p((X(22),0),(X(23),30),(X(25),62),(X(27),90),(X(22),124),(X(36),124),(X(36),0)); d.polygon(pts,fill=(11,11,12)); d.line(pts[:5],fill=N,width=int(.55*K),joint='curve')
    d.line(p((X(23.4),46),(X(6),51)),fill=N,width=int(.6*K)) # fin des clics
    d.line(p((X(5.6),0),(X(5.6),44)),fill=N,width=int(.7*K))
# pouce
d.polygon(p((7.5,44),(10.3,46),(11,60),(8,60)),fill=(36,36,40),outline=N); d.polygon(p((8,62),(11,62),(11.5,77),(8.6,79)),fill=(36,36,40),outline=N)
d.rounded_rectangle(p((29.4,0),(38.6,54))[0]+p((29.4,0),(38.6,54))[1],3*K,fill=(9,9,10))
d.rounded_rectangle((31*K,41*K,37*K,51*K),2.4*K,fill=(30,30,33),outline=N,width=8)
# logo G
cx,cy,r=34*K,92*K,7.4*K
j.arc((cx-r,cy-r,cx+r,cy+r),20,275,fill=(255,255,255),width=int(3.1*K))
j.rectangle((cx+.6*K,cy-1.5*K,cx+r,cy+1.6*K),fill=(255,255,255)); j.rectangle((cx+r-3.1*K,cy-1.5*K,cx+r,cy+3.2*K),fill=(255,255,255))
t.resize((816,1488),Image.LANCZOS).save('tex/souris.png'); g.resize((816,1488),Image.LANCZOS).save('tex/souris_g.png')
# ---- feuille de TP A4, 60 px/cm
W,H=1260,1782; a=Image.new('RGB',(W,H),(253,253,250)); d=ImageDraw.Draw(a)
for i in range(0,H,15): d.line((0,i,W,i),fill=(233,238,250))
for i in range(0,H,60): d.line((0,i,W,i),fill=(196,206,238),width=2)
for i in range(0,W,60): d.line((i,0,i,H),fill=(208,216,242),width=2)
d.line((240,0,240,H),fill=(226,86,107),width=4)
B=(29,63,168); w=F('ecriture-gras',86); d.text((300,110),'TP réseau',font=w,fill=B,anchor='lm'); d.line((300,166,660,170),fill=(196,40,50),width=6)
w=F('ecriture',52)
for i,q in enumerate(('1. Schéma du réseau','2. VLAN et routage','3. Tests')): d.text((300,240+i*60),q,font=w,fill=B,anchor='lm')
Q={'Internet':(720,560),'Pare-feu':(720,800),'Switch':(720,1040),'VLAN 10':(430,1320),'VLAN 20':(720,1360),'VLAN 30':(1010,1320)}
for u,v in(('Internet','Pare-feu'),('Pare-feu','Switch'),('Switch','VLAN 10'),('Switch','VLAN 20'),('Switch','VLAN 30')): d.line((*Q[u],*Q[v]),fill=B,width=5)
for n,(u,v) in Q.items():
    d.rounded_rectangle((u-118,v-46,u+118,v+46),18,fill=(253,253,250),outline=B,width=5); d.text((u,v),n,font=w,fill=B,anchor='mm')
o=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(o); q.rectangle((292,218,790,262),fill=(255,236,60,140)); a.paste(Image.composite(Image.new('RGB',(W,H),(255,238,90)),a,o.split()[3]),(0,0))
d=ImageDraw.Draw(a); d.text((300,240),'1. Schéma du réseau',font=w,fill=B,anchor='lm')
d.text((860,1560),'ping : OK !',font=F('ecriture-gras',74),fill=(196,40,50),anchor='mm'); a.save('tex/tp.png')
# ---- post-it
a=Image.new('RGB',(600,600),(255,226,92)); d=ImageDraw.Draw(a)
for i,q in enumerate(('Penser','à tester','la sauvegarde')): d.text((300,170+i*125),q,font=F('ecriture-gras',98),fill=(35,45,90),anchor='mm')
a.save('tex/postit.png')
