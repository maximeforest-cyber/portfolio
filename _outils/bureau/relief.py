import array,math,json,sys
from PIL import Image,ImageFilter
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../feuille/entree/')
for nom,f,nx,ny in(('large','large',800,421),('port','debout',300,600)):
    c=json.load(open(f'cam_{nom}.json')); p=array.array('f'); p.fromfile(open(f'prof_{nom}_{nx}x{ny}.f32','rb'),nx*ny)
    o=c['oeil'];t=c['cible']; v=[a-b for a,b in zip(t,o)]; n=math.sqrt(sum(x*x for x in v)); F=[x/n for x in v]; U=[0,-F[2],F[1]]
    x0,y0,rz,l,h=c['cahier'][:5]; r=math.radians(rz); im=Image.new('L',(nx,ny)); q=im.load(); mx=0; pose={}
    for j in range(ny):
        for i in range(nx):
            d=p[j*nx+i]; a=(2*i/(nx-1)-1)*c['fx']; b=(1-2*j/(ny-1))*c['fy']
            X=o[0]+d*a; Y=o[1]+d*(F[1]+U[1]*b); Z=o[2]+d*(F[2]+U[2]*b); mx=max(mx,Z)
            u,w=(X-x0)*math.cos(r)+(Y-y0)*math.sin(r),-(X-x0)*math.sin(r)+(Y-y0)*math.cos(r)
            q[i,j]=max(0,min(255,round(Z*10))); pose[i,j]=(u,w)
    # le relief déborde d'un cran sur le bois : les bords des objets restent nets quand la caméra bouge
    im=im.filter(ImageFilter.MaxFilter(3 if nom=='port' else 5)); q=im.load()
    for (i,j),(u,w) in pose.items():
        e=max(abs(u)-l/2,abs(w)-h/2)-1.1
        q[i,j]=9 if e<0 else max(q[i,j],round(9-2.6*e)) # sous le cahier, qui s'ouvre en direct ; puis une pente douce
    print(nom,mx); im.save(D+f+'-relief.webp',lossless=True,method=6); im.save(f+'-relief.png')
