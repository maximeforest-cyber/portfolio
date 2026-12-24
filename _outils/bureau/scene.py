# blender -b -P scene.py -- <dossier> <mode> <largeur> <echant>   (unité : cm)
import bpy,sys,math,random,os,json
from mathutils import Vector,Matrix,Euler
A=sys.argv[sys.argv.index('--')+1:]; D=A[0]; MODE=A[1]; LARG=int(A[2]); ECH=int(A[3])
PORT='port' in MODE; OUVERT='ouvert' in MODE; PRES='pres' in MODE
T=os.path.join(D,'tex')
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
def lin(h): 
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in v)
def mat(nom,coul='#888888',rug=.5,metal=0,**k):
    m=bpy.data.materials.new(nom); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*lin(coul),1); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=metal
    for q,v in k.items(): b.inputs[q].default_value=v
    m['b']=b.name; return m
def bs(m): return m.node_tree.nodes[m['b']]
def img(m,f,vers='Base Color',nc=False,ech=None,rot=0):
    n=m.node_tree.nodes; l=m.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(T,f)); t.interpolation='Cubic'
    if nc: t.image.colorspace_settings.name='Non-Color'
    if ech:
        c=n.new('ShaderNodeTexCoord'); p=n.new('ShaderNodeMapping'); p.inputs['Scale'].default_value=(ech,ech,ech); p.inputs['Rotation'].default_value=(0,0,rot); l.new(c.outputs['Object'],p.inputs[0]); l.new(p.outputs[0],t.inputs[0])
    if vers: l.new(t.outputs[0],bs(m).inputs[vers])
    return t
def relief(m,ech,force,detail=4,dist=.05):
    n=m.node_tree.nodes; l=m.node_tree.links; c=n.new('ShaderNodeTexCoord'); x=n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=ech; x.inputs['Detail'].default_value=detail
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=force; b.inputs['Distance'].default_value=dist
    l.new(c.outputs['Object'],x.inputs['Vector']); l.new(x.outputs[0],b.inputs['Height']); l.new(b.outputs[0],bs(m).inputs['Normal'])
def obj(nom,me,m=None,par=None,loc=(0,0,0),rot=(0,0,0),lisse=False):
    o=bpy.data.objects.new(nom,me); C.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=par
    if m: me.materials.clear(); me.materials.append(m)
    if lisse: me.shade_smooth()
    return o
def vide(loc=(0,0,0),rz=0,par=None):
    o=bpy.data.objects.new('v',None); C.objects.link(o); o.location=loc; o.rotation_euler=(0,0,math.radians(rz)); o.parent=par; return o
def maille(v,f,uv=None):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); me.update()
    if uv:
        u=me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices: u.data[li].uv=uv[me.loops[li].vertex_index]
    return me
def contour(l,h,r,n=8,cx=0,cy=0):
    r=[r]*4 if not isinstance(r,(list,tuple)) else r; P=[]
    for (sx,sy,a0),q in zip(((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)),r):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); P.append((cx+sx*(l/2-q)+q*math.cos(a),cy+sy*(h/2-q)+q*math.sin(a)))
    return P
def dalle(l,h,e,r=.3,ch=.05,n=8,uvdessus=True):
    # plaque arrondie, chanfreinée, base en z=0
    cs=[]
    for q,z in((ch,0),(0,ch),(0,e-ch),(ch*.3,e-ch*.3),(ch,e)):
        rr=[max(x-q,.001) for x in(r if isinstance(r,(list,tuple)) else [r]*4)]
        cs.append([(x,y,z) for x,y in contour(l-2*q,h-2*q,rr,n)])
    N=len(cs[0]); v=[p for c in cs for p in c]; f=[tuple(range(N))[::-1],tuple((len(cs)-1)*N+i for i in range(N))]
    for k in range(len(cs)-1):
        for i in range(N): j=(i+1)%N; f.append((k*N+i,k*N+j,(k+1)*N+j,(k+1)*N+i))
    return maille(v,f,[(x/l+.5,y/h+.5) for x,y,z in v])
def tour(profil,n=48,cotes=None):
    n=cotes or n; v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in profil for i in range(n)]; f=[]
    for k in range(len(profil)-1):
        for i in range(n): j=(i+1)%n; f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(profil)-1)*n+i for i in range(n))); return maille(v,f)
def lisser(o,a=35):
    o.data.shade_smooth(); m=o.modifiers.new('n','NODES') if False else None
    o.data.set_sharp_from_angle(angle=math.radians(a)); return o
def texte(t,taille,m,par,loc,rot=(0,0,0),ep=0):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=taille; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ep; c.font=POL
    o=bpy.data.objects.new('t',c); C.objects.link(o); c.materials.append(m); o.location=loc; o.rotation_euler=rot; o.parent=par; return o
def fil(pts,r,m,par=None):
    c=bpy.data.curves.new('f','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.resolution_u=24
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('f',c); C.objects.link(o); c.materials.append(m); o.parent=par; return o
POL=bpy.data.fonts.load(os.path.join(T,'lecture-800.ttf'))

# ================= le bureau
bois=mat('bois',rug=.45); t=img(bois,'oak_veneer_04_diff.jpg',None,ech=1/120)
h=bois.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=1.05; h.inputs['Value'].default_value=.82; h.inputs['Hue'].default_value=.512
bois.node_tree.links.new(t.outputs[0],h.inputs['Color']); bois.node_tree.links.new(h.outputs[0],bs(bois).inputs['Base Color'])
r=img(bois,'oak_veneer_04_rough.jpg','Roughness',True,1/120)
nn=img(bois,'oak_veneer_04_nor.jpg',None,True,1/120); q=bois.node_tree.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value=.5
bois.node_tree.links.new(nn.outputs[0],q.inputs['Color']); bois.node_tree.links.new(q.outputs[0],bs(bois).inputs['Normal'])
obj('bureau',maille([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[(0,1,2,3)]),bois)

noir=mat('noir','#1b1c1f',.42,.35); relief(noir,60,.05); noir2=mat('noir2','#0b0b0d',.5); blanc=mat('blanc','#f3f1ea',.35); ceram=mat('ceram','#f4f2ec',.22,**{'Coat Weight':.4})
alu=mat('alu','#c9ccd2',.28,1); caout=mat('caout','#141416',.75); tranche=mat('tranche','#f4f0e4',.9)

# ================= l'OMEN 16
P=vide((0,21.5,0)); L,PR,EP=36.9,24.8,1.75
lisser(obj('base',dalle(L,PR,EP,[.7,.7,.9,.9],.12),noir,P,(0,0,.35)))
Z=.35+EP
creux=mat('creux','#101013',.55,.2)
obj('clavier',dalle(33.6,10.9,.02,.35,.005),creux,P,(0,3.05,Z-.005))
# la grille au dessus du clavier
g=mat('grille','#08080a',.8)
gm=dalle(.62,.13,.02,.06,.004,3)
for j in range(5):
    for i in range(42): obj('g',gm,g,P,((i-20.5)*.8+(.4 if j%2 else 0),9.35+j*.3,Z-.005))
# touches AZERTY, sans pavé numérique, colonne de navigation à droite
def lum(nom,c,f): return mat(nom,'#000000',.5,**{'Emission Color':(*c,1),'Emission Strength':f})
def teinte(x): # bleu -> violet -> cyan, comme l'éclairage par zones
    pts=[(-17,(.02,.55,1)),(-6,(.1,.22,1)),(4,(.42,.12,1)),(11,(.85,.1,.75)),(17,(.15,.5,1))]
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if a<=x<=b: k=(x-a)/(b-a); return tuple(u+(w-u)*k for u,w in zip(p,q))
    return pts[0][1]
lu=[lum('l%d'%i,teinte(-16+i*2),2.6) for i in range(17)]
ha=[lum('h%d'%i,teinte(-16+i*2),.5) for i in range(17)]
touche=mat('touche','#17181b',.5)
U=1.87
rangs=[(['échap']+['F%d'%i for i in range(1,13)]+['suppr','impr','omen'],[1.0]*16,1.05),
 (list('²&é"\'(-è_çà)=')+['retour','inser'],[1]*13+[2,1],1.72),
 (['tab']+list('AZERTYUIOP^$')+['entrée','début'],[1.5]+[1]*12+[1.5,1],1.72),
 (['maj']+list('QSDFGHJKLMù*')+['','fin'],[1.75]+[1]*12+[1.25,1],1.72),
 (['maj','<']+list('WXCVBN,;:!')+['maj','↑','p.↑'],[1.25,1]+[1]*10+[1.75,1,1],1.72),
 (['ctrl','fn','win','alt','','alt gr','ctrl','‹','↓','›'],[1.25,1,1,1.25,6,1.25,1.25,1,1,1],1.72)]
LT=33.2; y=8.25
for noms,ls,ht in rangs:
    y-=ht/2; k=LT/sum(ls); x=-LT/2
    for n,l in zip(noms,ls):
        w=l*k; cx=x+w/2; i=max(0,min(16,round((cx+16)/2)))
        lisser(obj('t',dalle(w-.24,ht-.24,.16,.16,.05,4),touche,P,(cx,y,Z+.03)))
        obj('halo',dalle(w-.12,ht-.12,.02,.2,.005,4),ha[i],P,(cx,y,Z+.012))
        if n: texte(n,.62 if len(n)<2 else .38,lu[i],P,(cx,y,Z+.196))
        x+=w
    y-=ht/2
# pavé tactile, autocollants
obj('pave',dalle(12.6,7.6,.02,.25,.005),mat('bordpave','#2b2c31',.35,.4),P,(-1.4,-7.7,Z-.002)); obj('pave2',dalle(12.45,7.45,.02,.22,.005),mat('pave','#17181b',.3,.3),P,(-1.4,-7.7,Z+.002))
for i,(c,l) in enumerate((('#76b900',2.0),('#c8102e',2.0))): obj('a',dalle(l,1.5,.02,.12,.005),mat('a%d'%i,c,.35,.3),P,(13.2+i*2.5,-10.8,Z)); obj('a',dalle(l-.25,.7,.02,.08,.004),noir2,P,(13.2+i*2.5,-10.55,Z+.008))
# l'écran
E=vide((0,PR/2-.9,Z+.1),0,P); E.rotation_euler=(math.radians(90-24),0,0) ; HE=22.9
lisser(obj('capot',dalle(L,HE,.55,[.8,.8,.3,.3],.1),noir,E,(0,HE/2,-.55)))
obj('cadre',dalle(L-.35,HE-.35,.03,.6,.01),noir2,E,(0,HE/2,0))
ec=mat('ecran','#000000',.25); bs(ec).inputs['Emission Strength'].default_value=1.15; img(ec,'ecran.png','Emission Color')
l,hh=35.4,19.9; obj('dalle',maille([(-l/2,0,0),(l/2,0,0),(l/2,hh,0),(-l/2,hh,0)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]),ec,E,(0,2.05,.045))
texte('OMEN',.75,mat('omen','#8d9099',.4,.6),E,(0,1.05,.035))
for sx in(-1,1): o=lisser(obj('ch',tour([(.42,0),(.42,5)],24),noir,P,(sx*13-2.5,PR/2-.9,Z+.05),(0,math.pi/2,0)))

# ================= le câble réseau, branché à gauche
bleu=mat('cable','#2b6fe0',.42); X=-L/2
fil([(X-1.2,28,1.1),(X-4.5,28.2,.6),(X-8.5,23,.32),(X-12.5,15,.32),(X-20,13.5,.32),(X-34,19,.32),(X-60,12,.32),(X-90,16,.32)],.3,bleu)
obj('rj',dalle(2.2,1.15,.8,.1,.05),mat('rj','#dfe8f5',.12,**{'Transmission Weight':.75}),None,(X-.7,28,.7)); obj('rj2',dalle(1.4,1.0,.75,.25,.1),bleu,None,(X-2.1,28,.72))

# ================= la souris G703
def profil(v): # v : 0 avant, 1 arrière -> demi-largeur, hauteur, en cm
    a=[(0,2.35,1.55),(.06,2.75,2.05),(.2,3.0,2.85),(.4,2.98,3.75),(.6,3.2,4.28),(.75,3.4,4.05),(.88,3.15,3.05),(.96,2.35,1.8),(1,1.2,.75)]
    for (x,w,h),(x2,w2,h2) in zip(a,a[1:]):
        if x<=v<=x2: return x,w,h,x2,w2,h2,a
def cr(v,k):
    a=profil(v)[6]; i=max(j for j in range(len(a)-1) if a[j][0]<=v); p=[a[max(0,min(len(a)-1,i+d))] for d in(-1,0,1,2)]; t=(v-p[1][0])/(p[2][0]-p[1][0])
    m1=(p[2][k]-p[0][k])/max(p[2][0]-p[0][0],1e-6)*(p[2][0]-p[1][0]); m2=(p[3][k]-p[1][k])/max(p[3][0]-p[1][0],1e-6)*(p[2][0]-p[1][0])
    return (2*t**3-3*t*t+1)*p[1][k]+(t**3-2*t*t+t)*m1+(-2*t**3+3*t*t)*p[2][k]+(t**3-t*t)*m2
def souris(loc,rz):
    G=vide(loc,rz); n,q=90,72; v=[];f=[]
    for i in range(n+1):
        u=i/n; w,h=cr(u,1),cr(u,2); yy=6.2-12.4*u
        for j in range(q+1):
            a=math.pi*j/q; c,s=math.cos(a),math.sin(a); e=.62
            x=w*math.copysign(abs(c)**.72,c); z=h*abs(s)**e
            if u<.45 and abs(x)<.5: z-=.34*min(1,(.5-abs(x))*7)*min(1,(.45-u)*12) # la gorge de la molette
            x+=.18*math.sin(u*math.pi)*(1-z/4.5)*(-1 if x<0 else .4)
            v.append((x,yy,z+.12))
    for i in range(n):
        for j in range(q): a=i*(q+1)+j; f.append((a,a+1,a+q+2,a+q+1))
    for i in(0,n): f.append(tuple(i*(q+1)+j for j in range(q+1))[::1 if i==0 else -1])
    me=maille(v,f,[(x/6.9+.5,y/12.45+.5) for x,y,z in v])
    m=mat('souris',rug=.46); img(m,'souris.png'); g=img(m,'souris_g.png',None)
    x=m.node_tree.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(0,0,0,1); x.inputs[7].default_value=(.02,.62,1,1); m.node_tree.links.new(g.outputs[0],x.inputs[0]); m.node_tree.links.new(x.outputs[2],bs(m).inputs['Emission Color']); bs(m).inputs['Emission Strength'].default_value=2.2
    lisser(obj('souris',me,m,G),50)
    ro=obj('molette',tour([(1.0,0),(1.12,.08),(1.12,.52),(1.0,.6)],64),caout,G,(-.3,3.9,2.55),(0,math.pi/2,0)); lisser(ro)
    dent=dalle(.5,.07,.05,.02,.01,2)
    for i in range(44): a=2*math.pi*i/44; obj('d',dent,noir2,G,(0,3.9+1.12*math.cos(a),2.55+1.12*math.sin(a)),(a-math.pi/2,0,0))
    for dx in(-.3,.27): obj('an',tour([(.93,0),(.93,.03)],48),lum('mol',(.02,.62,1),1.6),G,(dx,3.9,2.55),(0,math.pi/2,0))

# ================= stylos et compagnie (couchés le long de y, pointe vers +y)
def couche(loc,rz,rayon): 
    G=vide((loc[0],loc[1],rayon),rz); H=vide((0,0,0),0,G); H.rotation_euler=(-math.pi/2,0,0); return H   # z local -> y
def quatre(H): # stylo quatre couleurs
    lisser(obj('c',tour([(.14,-7.2),(.22,-6.6),(.42,-5.4),(.56,-4.4),(.58,1.2)]),mat('b4','#1f56c4',.25),H)); lisser(obj('c',tour([(.58,1.2),(.6,1.3),(.6,5.6),(.42,6.2)]),blanc,H))
    for a,c in((0,'#1c1c1e'),(90,'#1f56c4'),(180,'#1d9a4b'),(270,'#d32f2f')): a=math.radians(a+45); obj('p',dalle(.22,1.5,.2,.08,.03,3),mat('p'+c,c,.3),H,(.55*math.cos(a),.55*math.sin(a),4.6 if c!='#1f56c4' else 3.9),(math.pi/2,0,a+math.pi/2))
    lisser(obj('b',tour([(.02,6.9),(.25,6.8),(.33,6.55),(.25,6.25)]),blanc,H)); lisser(obj('pt',tour([(.04,-7.6),(.13,-7.2)]),alu,H))
def surligneur(G,c,bouchon=True,debout=False):
    corps=mat('s'+c,c,.32,**{'Coat Weight':.3}); q=vide((0,0,0),0,G)
    lisser(obj('s',dalle(2.6,7.2,1.65,.35,.18),corps,q,(0,-1.6,0))); lisser(obj('s',dalle(2.35,1.0,1.4,.3,.12),noir2,q,(0,2.3,.12)))
    if bouchon: lisser(obj('s',dalle(2.66,3.1,1.72,.35,.2),corps,q,(0,3.9,-.03))); obj('s',dalle(.55,2.6,.2,.1,.04),corps,q,(0,3.6,1.66))
    else: lisser(obj('s',dalle(1.5,1.2,.9,.2,.1),noir2,q,(0,3.2,.35))); lisser(obj('s',dalle(.5,.9,.75,.1,.12),mat('mine'+c,c,.8),q,(0,4.0,.42)))
    obj('s',dalle(1.7,3.6,.02,.15,.004),blanc,q,(0,-2,1.65)); obj('s',dalle(1.7,.5,.03,.05,.004),noir2,q,(0,-.9,1.65))
def crayon(H,c):
    lisser(obj('c',tour([(.4,-6),(.4,7.6)],cotes=6),mat('cr'+c,c,.35,**{'Coat Weight':.4}),H),20)
    lisser(obj('c',tour([(.1,-7.8),(.39,-6)]),mat('boisc','#e3b880',.7),H)); lisser(obj('c',tour([(.02,-8.4),(.1,-7.8)]),mat('minec','#26262a',.5),H))
    lisser(obj('c',tour([(.41,7.6),(.43,7.8),(.43,8.6),(.41,8.7)]),alu,H)); lisser(obj('c',tour([(.38,8.7),(.38,9.5),(.3,9.65)]),mat('gom','#e58a8f',.8),H))
def feutre(H,c,corps='#f3f1ea'):
    lisser(obj('c',tour([(.38,-7),(.42,-6.9),(.42,2.4),(.38,2.5)]),mat('fc'+c,corps,.3),H)); m=mat('fb'+c,c,.3); lisser(obj('c',tour([(.46,2.5),(.47,2.6),(.44,7.0),(.36,7.2)]),m,H)); lisser(obj('c',tour([(.38,-7.3),(.42,-7)]),m,H)); obj('cl',dalle(.24,3.2,.14,.08,.03,3),m,H,(0,.44,5.1),(-math.pi/2,math.pi,0) if False else (math.pi/2,0,math.pi))
def pot(x,y):
    G=vide((x,y,0)); m=mat('potm','#e9e4d8',.55); relief(m,14,.12)
    lisser(obj('pot',tour([(3.7,0),(4.0,.25),(4.15,9.8),(4.05,10),(3.85,10),(3.8,9.8),(3.6,.6),(.01,.55)],72),m,G),40)
    obj('band',tour([(4.09,2.2),(4.13,3.6)],72),mat('band','#1f3f9f',.5),G)
    def pique(az,inc,f,z=8.2,d=1.9):
        a=math.radians(az); H=vide((d*math.cos(a),d*math.sin(a),z),0,G); H.rotation_euler=(Matrix.Rotation(a,3,'Z')@Matrix.Rotation(math.radians(inc),3,'Y')).to_euler(); return f(H)
    pique(20,13,lambda H:crayon(H,'#f0b429')); pique(75,10,lambda H:feutre(H,'#c62839')); pique(135,14,lambda H:feutre(H,'#1f56c4')); pique(190,12,lambda H:crayon(H,'#1f7a4d')); pique(245,14,lambda H:feutre(H,'#17181b','#26272b')); pique(300,12,quatre)
    def deb(H): K=vide((0,0,3),0,H); K.rotation_euler=(math.pi/2,0,0); surligneur(K,'#ff9a3d')
    pique(100,2,deb,7.5,.2)
def tasse(x,y,rz):
    G=vide((x,y,0),rz); m=mat('tas','#24439a',.25,**{'Coat Weight':.6}); lisser(obj('t',tour([(2.6,0),(3.0,.15),(3.9,1.6),(4.15,4),(4.2,8.6),(4.1,8.75),(3.95,8.6),(3.9,4),(3.6,1.4),(.01,1.2)],80),m,G),50)
    lisser(obj('caf',tour([(3.92,7.1),(3.93,7.15)],64),mat('cafe','#2a1408',.08),G)); fil([(4.0,0,7.4),(6.0,0,7.2),(6.7,0,5),(5.8,0,2.7),(3.9,0,2.3)],.5,m,G)
    lisser(obj('ss',tour([(5.3,0),(5.4,.1),(5.4,.5),(5.3,.6)],80),mat('liege','#b98a5a',.9),G)); 
    for o in list(C.objects):
        if o.parent==G and o.name[:2]!='ss': o.location.z+=.6
def plante(x,y,k=1):
    G=vide((x,y,0)); G.scale=(k,)*3; m=mat('ptp','#f2efe7',.6); lisser(obj('p',tour([(4.2,0),(4.6,.3),(5.4,7.6),(5.3,7.9),(5.0,7.9),(4.9,7.2),(.01,7.0)],64),m,G),40)
    obj('terre',tour([(4.9,7.1),(4.7,7.3),(.01,7.5)],40),mat('terre','#3a2a1e',.95),G)
    ve=[mat('v%d'%i,c,.5,**{'Subsurface Weight':.12,'Subsurface Radius':(.3,.6,.2)}) for i,c in enumerate(('#4f8a5b','#5f9c68','#7fb489','#98c79c'))]
    # une feuille charnue
    v=[];f=[];n,q=14,12
    for i in range(n+1):
        u=i/n; w=1.35*math.sin(math.pi*min(1,u**.75*.97+.02))**.8*(1 if u<.97 else .3); 
        for j in range(q): a=2*math.pi*j/q; v.append((w*math.cos(a),u*5.2,.38*w*math.sin(a)+.9*u*u))
    for i in range(n):
        for j in range(q): f.append((i*q+j,i*q+(j+1)%q,(i+1)*q+(j+1)%q,(i+1)*q+j))
    fe=[maille(v,f) for _ in ve]
    for i in range(46):
        a=i*2.39996; s=1-i/46*.78; inc=math.radians(8+i/46*70); k2=min(3,int(i/46*4))
        o=obj('f',fe[k2],ve[k2],G,(0,0,7.6+i*.045),(inc,0,a),True); o.scale=(s,s,s)
def regle(x,y,rz):
    G=vide((x,y,0),rz); obj('r',dalle(3.2,21,.22,.12,.04),mat('regle','#d5d9df',.3,1),G,(0,0,.02)); n=mat('grad','#20242c',.6)
    for i in range(0,201,2): l=.9 if i%100==0 or i%10==0 else (.65 if i%5==0 else .42); obj('g',maille([(-1.55,-10+i*.1-.012,0),(-1.55+l,-10+i*.1-.012,0),(-1.55+l,-10+i*.1+.012,0),(-1.55,-10+i*.1+.012,0)],[(0,1,2,3)]),n,G,(0,0,.245))
    for i in range(0,21,1): texte(str(i),.42,n,G,(-.35,-10+i,.246),(0,0,-math.pi/2))
def postit(x,y,rz):
    G=vide((x,y,0),rz); m=mat('pi',rug=.8); img(m,'postit.png'); obj('p',dalle(7.6,7.6,.7,.02,.01,2),mat('pib','#f5d34a',.85),G)
    v=[];f=[];n=20
    for i in range(n+1):
        for j in range(n+1): u,w=i/n,j/n; b=max(0,(u+(1-w))-1.1); v.append((-3.8+7.6*u,-3.8+7.6*w,.72+.9*b**2.2*1.3))
    for i in range(n):
        for j in range(n): a=i*(n+1)+j; f.append((a,a+n+1,a+n+2,a+1))
    obj('p',maille(v,f,[(q[0]/7.6+.5,q[1]/7.6+.5) for q in v]),m,G,lisse=True)
def gomme(x,y,rz):
    G=vide((x,y,0),rz); lisser(obj('g',dalle(2.3,5.2,1.2,.25,.15),blanc,G)); obj('g',dalle(2.36,3.4,1.26,.2,.05),mat('etui','#2450b5',.6),G,(0,-.8,-.02)); obj('g',dalle(2.37,.7,1.27,.2,.05),mat('etui2','#d43b45',.6),G,(0,.4,-.02))
def trombones(x,y):
    for i,(dx,dy,ro) in enumerate(((-1.6,1.2,20),(1.2,1.7,-50),(.3,-1.6,75))):
        G=vide((x+dx,y+dy,.07),ro); c=[(.35,-1.1),(.35,.9),(0,1.3),(-.35,.9),(-.35,-1.2),(0,-1.55),(.25,-1.3),(.25,.5),(0,.8),(-.22,.5),(-.22,-.8)]
        fil([(a,b,0) for a,b in c],.05,mat('tr%d'%i,('#2f6be0','#d43b45','#c9ccd2')[i],.3,.6),G)
def usb(x,y,rz):
    G=vide((x,y,0),rz); lisser(obj('u',dalle(1.8,4,.8,.3,.12),noir2,G)); obj('u',dalle(1.2,1.3,.45,.05,.03),alu,G,(0,2.5,.18)); obj('u',dalle(.3,.3,.03,.14,.005),lum('led',(.05,1,.3),4),G,(0,-1.3,.8))

def carnets(x,y,rz):
    for i,(l,h,e,c,a,dx) in enumerate(((21,29,1.6,'#b98f62',0,0),(17.5,24.5,1.3,'#2f7f78',7,-.8),(12.5,18,1.1,'#ece6d8',-9,.6))):
        z=sum((1.6,1.3,1.1)[:i]); G=vide((x+dx,y,z),rz+a); m=mat('carn%d'%i,c,.7); relief(m,30,.15,3,.04)
        lisser(obj('c',dalle(l-.4,h-.4,e-.02,.3,.02),tranche,G)); lisser(obj('c',dalle(l,h,.16,.5,.05),m,G,(0,0,e-.17)))
        if i==2: obj('el',dalle(.5,h+.1,.06,.02,.01),mat('elas','#24439a',.7),G,(l/2-1.6,0,e-.02))
def telephone(x,y,rz):
    G=vide((x,y,0),rz); lisser(obj('t',dalle(7.2,14.9,.8,1.0,.12),mat('tel','#2a2d34',.3,.7),G)); obj('t',dalle(6.95,14.65,.02,.9,.005),mat('vitre','#050608',.05),G,(0,0,.795)); obj('t',dalle(.35,.35,.01,.17,.002),noir2,G,(0,6.7,.816))

# feuille de TP sous le rabat du cahier
def feuilletp(x,y,rz):
    m=mat('tp',rug=.85); img(m,'tp.png'); v=[];f=[];n=24
    for i in range(n+1):
        for j in range(n+1): u,w=i/n,j/n; v.append((21*(u-.5),29.7*(w-.5),.04+.5*max(0,(1-u)+w-1.55)**2))
    for i in range(n):
        for j in range(n): a=i*(n+1)+j; f.append((a,a+n+1,a+n+2,a+1))
    obj('tp',maille(v,f,[(q[0]/21+.5,q[1]/29.7+.5) for q in v]),m,vide((x,y,0),rz),lisse=True)

# ================= le cahier : 17,6 x 22,6, tourné de 3°
CX,CY,RZ,CL,CH=0,-8.6,3,17.6,22.6; EPC=1.3
K=vide((CX,CY,0),RZ); cv=mat('couv',rug=.62); img(cv,'couv.png'); relief(cv,45,.12,3,.03)
page=mat('page','#ffffff',.85)
rr=[.55,.12,.12,.55]
lisser(obj('dos',dalle(CL,CH,.14,rr,.04),mat('dosc','#162c68',.62),K,(0,0,.03)))
obj('pages',dalle(CL-.5,CH-.6,EPC-.3,[.45,.05,.05,.45],.01),tranche,K,(-.1,0,.16))
if not OUVERT:
    lisser(obj('couv',dalle(CL,CH,.14,rr,.04),cv,K,(0,0,EPC-.14))); lisser(obj('tr',tour([(.55,-CH/2+.1),(.55,CH/2-.1)],32),mat('dosl','#0f1d45',.7),K,(-CL/2+.35,0,EPC/2),(math.pi/2,0,0))).scale=(.75,1.17,1)
else:
    obj('haut',dalle(CL-.5,CH-.6,.02,[.45,.05,.05,.45],.004),page,K,(-.1,0,EPC-.15))
    # la couverture posée à gauche, avec sa garde
    lisser(obj('couv',dalle(CL,CH,.14,[.12,.55,.55,.12],.04),mat('ext','#162c68',.62),K,(-CL-.05,0,.05))); obj('garde',dalle(CL-.5,CH-.6,.02,[.05,.45,.45,.05],.004),mat('garde','#f1eee3',.85),K,(-CL+.1,0,.19))
    lisser(obj('tr',tour([(.55,-CH/2+.1),(.55,CH/2-.1)],32),mat('dosl','#0f1d45',.7),K,(-CL/2,0,.35),(math.pi/2,0,0))).scale=(.9,.6,1)

# ================= la mise en place
feuilletp(-22.5,-9,-7)
if not PORT:
    souris((28.5,15.5,0),-6); pot(31,34); tasse(-33,27,200); plante(-37,45,1.1); carnets(56,30,-7); telephone(-47,3,9)
    H=couche((12.2,-8.6),-4,.6); quatre(H)
    surligneur(vide((16.3,-9.6,0),-9),'#ffe500'); surligneur(vide((20.0,-9.4,0),-3),'#ff5fa2'); surligneur(vide((23.7,-9.9,0),-6),'#35d6c1',False)
    postit(35.5,-3,-9); regle(49,-7,-5); gomme(35,-14.5,24); trombones(-35.5,7); usb(40,14,-20); crayon(couche((-38.5,-15),9,.38),'#f0b429')
else:
    souris((13,-28.5,0),-8); pot(-10,56); plante(9.5,59,1); quatre(couche((11.6,-8),-3,.6)); surligneur(vide((15,-8.6,0),-6),'#ffe500'); surligneur(vide((18.4,-9,0),-4),'#ff5fa2')
    postit(-13.5,-33,8); surligneur(vide((1.2,-27.5,0),62),'#35d6c1',False); regle(-1,-37,82); gomme(16.5,-41,24); crayon(couche((6,-32.5),68,.38),'#f0b429')

# ================= la lumière
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; bg=next(x for x in n if x.type=='BACKGROUND'); e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(os.path.join(T,'studio.hdr')); w.node_tree.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.35
def aire(loc,vers,l,h,p,c):
    a=bpy.data.lights.new('a','AREA'); a.shape='RECTANGLE'; a.size=l; a.size_y=h; a.energy=p; a.color=c; o=bpy.data.objects.new('a',a); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(vers)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
aire((-130,95,120),(0,5,0),46,60,520000,(1,.94,.85)); aire((120,-60,150),(0,0,0),140,140,75000,(.88,.94,1))

# ================= la caméra, son cadrage, la carte de profondeur
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co; cam.clip_end=1000; cam.clip_start=1
if PORT: cible=Vector((0,5.5,2)); inc=66; dist=168; fx=math.tan(math.radians(9.2)); asp=9/18
else: cible=Vector((0,12.6,3)); inc=63; dist=168; fx=.4465; asp=1.9
a=math.radians(inc); co.location=cible+Vector((0,-math.cos(a),math.sin(a)))*dist; co.rotation_euler=(cible-co.location).to_track_quat('-Z','Y').to_euler()
fy=fx/asp; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=18/fx
S.render.resolution_x=round(LARG); S.render.resolution_y=round(LARG/asp); S.render.resolution_percentage=100
bpy.context.view_layer.update()
V=co.matrix_world.inverted()
def proj(p): q=V@Vector(p); return (q.x/-q.z/fx*.5+.5, q.y/-q.z/fy*.5+.5)
M=K.matrix_world
coins=[proj(M@Vector((x,y,z))) for x in(-CL*1.5-1.2,CL/2+1) for y in(-CH/2-1,CH/2+1) for z in(0,2.4)]
cadre=[max(0,min(c[0] for c in coins)),max(0,min(c[1] for c in coins)),min(1,max(c[0] for c in coins)),min(1,max(c[1] for c in coins))]
if PRES:
    S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_min_y,S.render.border_max_x,S.render.border_max_y=cadre
json.dump(dict(cible=list(cible),oeil=list(co.location),fx=fx,fy=fy,cadre=cadre,cahier=[CX,CY,RZ,CL,CH,EPC]),open(os.path.join(D,'cam_%s.json'%('port' if PORT else 'large')),'w'))
if 'prof' in MODE:
    import array
    dg=bpy.context.evaluated_depsgraph_get(); nx,ny=LARG,round(LARG/asp); out=array.array('f'); R=co.matrix_world.to_3x3(); O=co.location
    for j in range(ny):
        for i in range(nx):
            d=R@Vector(((2*i/(nx-1)-1)*fx,(1-2*j/(ny-1))*fy,-1)); ok,p,*_=S.ray_cast(dg,O,d); out.append((p-O).dot(R@Vector((0,0,-1))) if ok else 0)
    out.tofile(open(os.path.join(D,'prof_%s_%dx%d.f32'%('port' if PORT else 'large',nx,ny)),'wb'))
else:
    S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=ECH; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.transparent_max_bounces=8; c.sample_clamp_indirect=6
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.32
    S.render.threads_mode='FIXED'; S.render.threads=14
    S.render.image_settings.file_format='PNG'; S.render.filepath=os.path.join(D,MODE+'.png'); bpy.ops.render.render(write_still=True)
print('FINI',MODE)
