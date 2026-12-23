"""Les formes du dessin au stylo (routeur, pare-feu, switch...), en SVG."""
B='#1d3fa8';R='#b32121';N='#20283f'
P=lambda d,c=B,w=2.6,f='none':f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{f}"/>'
def T(x,y,s,c=B,z=24,w=600,a='start',r=0): return f'<text x="{x}" y="{y}" fill="{c}" font-size="{z}" font-weight="{w}" text-anchor="{a}"'+(f' transform="rotate({r} {x} {y})"' if r else '')+f'>{s}</text>'
W='#fff'
def fl(x,y,X,Y,c=B,w=2.6,t=8):
    import math
    a=math.atan2(Y-y,X-x);q=lambda d:(X-t*math.cos(a+d),Y-t*math.sin(a+d));u,v=q(.55),q(-.55)
    return P(f'M{x} {y} L{X} {Y} M{u[0]:.1f} {u[1]:.1f} L{X} {Y} L{v[0]:.1f} {v[1]:.1f}',c,w)
def routeur(x,y,k=1,c=B):
    a,h,b=52*k,20*k,30*k
    s=P(f'M{x-a} {y-b/2} L{x-a} {y+b/2} A{a} {h} 0 0 0 {x+a} {y+b/2} L{x+a} {y-b/2}',c,f=W)+f'<ellipse cx="{x}" cy="{y-b/2}" rx="{a}" ry="{h}" stroke="{c}" stroke-width="2.6" fill="{W}"/>'
    z=y-b/2
    return s+fl(x-8*k,z-3*k,x-34*k,z-8*k,c,2.2,8*k)+fl(x+34*k,z-8*k,x+9*k,z-3*k,c,2.2,8*k)+fl(x-34*k,z+8*k,x-9*k,z+3*k,c,2.2,8*k)+fl(x+8*k,z+3*k,x+34*k,z+8*k,c,2.2,8*k)
def mur(x,y,k=1,c=B):
    w,h=100*k,66*k;X,Y=x-w/2,y-h/2;s=P(f'M{X} {Y} h{w} v{h} h{-w} Z',c,f=W);d=''
    for r in range(1,4): d+=f'M{X} {Y+h/4*r} h{w} '
    for r in range(4):
        for i in range(1,4): d+=f'M{X+w/3.5*(i-(.5 if r%2 else 0))} {Y+h/4*r} v{h/4} '
    return s+P(d,c,2)
def switch(x,y,k=1,c=B,n=6):
    w,h=120*k,40*k;X,Y=x-w/2,y-h/2;s=P(f'M{X} {Y} h{w} v{h} h{-w} Z M{X} {Y} l{14*k} {-14*k} h{w} l{-14*k} {14*k} M{X+w+14*k} {Y-14*k} v{h} l{-14*k} {14*k}',c,f=W);d=''
    for i in range(n): d+=f'M{X+10*k+i*(w-14*k)/n} {Y+14*k} h{(w-14*k)/n*.62} v{13*k} h{-(w-14*k)/n*.62} Z '
    return s+P(d,c,2)
def tour(x,y,k=1,c=B):
    w,h=52*k,84*k;X,Y=x-w/2,y-h/2
    return P(f'M{X} {Y} h{w} v{h} h{-w} Z M{X+w} {Y} l{12*k} {-10*k} h{-w} l{-12*k} {10*k} M{X+w+12*k} {Y-10*k} v{h} l{-12*k} {10*k}',c,f=W)+P(f'M{X+9*k} {Y+14*k} h{w-18*k} M{X+9*k} {Y+25*k} h{w-18*k} M{X+9*k} {Y+36*k} h{w-18*k}',c,2)+f'<circle cx="{x}" cy="{Y+h-18*k}" r="{5*k}" stroke="{c}" stroke-width="2.2" fill="none"/>'
def nas(x,y,k=1,c=B):
    w,h=96*k,66*k;X,Y=x-w/2,y-h/2;s=P(f'M{X} {Y} h{w} v{h} h{-w} Z',c,f=W)
    return s+P(''.join(f'M{X+8*k+i*21*k} {Y+9*k} h{15*k} v{h-18*k} h{-15*k} Z ' for i in range(4)),c,2)
def pc(x,y,k=1,c=B):
    return P(f'M{x-42*k} {y-34*k} h{84*k} v{52*k} h{-84*k} Z',c,f=W)+P(f'M{x-8*k} {y+18*k} l-4 {14*k} M{x+8*k} {y+18*k} l4 {14*k} M{x-28*k} {y+33*k} h{56*k}',c)
def portable(x,y,k=1,c=B):
    return P(f'M{x-36*k} {y-32*k} h{72*k} v{46*k} h{-72*k} Z M{x-36*k} {y+14*k} l{-18*k} {20*k} h{108*k} l{-18*k} {-20*k}',c,f=W)
def nuage(x,y,k=1,c=B):
    q=lambda *a:' '.join(str(round(v*k+(x if i%2==0 else y),1)) for i,v in enumerate(a))
    return P(f'M{q(-72,26)} C{q(-122,24,-112,-18,-74,-16)} C{q(-74,-54,-12,-62,2,-36)} C{q(28,-62,82,-48,74,-16)} C{q(118,-14,118,26,74,26)} Z',c,f=W)
L=lambda x,y,X,Y,c=B:P(f'M{x} {y} Q{(x+X)/2+5} {(y+Y)/2-5} {X} {Y}',c)
SOU=lambda x,y,w,c=R:P(f'M{x} {y} q{w*.3} 5 {w*.55} 0 t{w*.45} -1',c,2.2)
D=lambda x,y,X,Y,c=B:P(f'M{x} {y} Q{(x+X)/2+5} {(y+Y)/2-5} {X} {Y}',c,2.2).replace('<path','<path class="tirets"')
