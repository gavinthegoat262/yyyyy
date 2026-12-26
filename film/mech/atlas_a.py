"""CINDER: a hulking brawler of cooled lava. Big fractured basalt slabs hang on a dark hydraulic frame; a molten fissure burns in the chest.
Every plate is a bent sheet with a chamfered rim (sheet/wrap); the frame underneath fills every joint."""
import numpy as np,math
SCALE=1.17
JOINTS={'LeftArm':(.95,.25,0),'LeftForeArm':(.12,-.13,0),'LeftHand':(.10,-.1,.12),'Neck':(0,-.35,.35)}
ROCK,FRAME,CORE,EYE,WARM,RUST,SEAM,SEAMR,HOT,SCAR,SEAML=1,2,3,4,5,6,7,8,9,10,11
ZONES={ROCK:dict(kind='matte',col=('#a39fac','#6d6976','#514d5a')),FRAME:dict(kind='dark',col=('#3a363f','#26232b','#17151b')),
 CORE:dict(kind='glow',group='core',col=('#ffc65a','#ff7a1e','#5e2614')),EYE:dict(kind='glow',group='eyes',col=('#fff0b0','#ff8a2a','#3a2020')),
 WARM:dict(kind='matte',col=('#9c908a','#6f6460','#4a4242')),RUST:dict(kind='matte',col=('#dd7436','#a94a22','#632a1b')),
 SEAM:dict(kind='glow',group='core',col=('#ff9a3c','#ff6414','#4a2018')),SEAMR:dict(kind='glow',group='core',col=('#ff9a3c','#ff6414','#4a2018')),SEAML:dict(kind='glow',group='core',col=('#ff9a3c','#ff6414','#4a2018')),
 HOT:dict(kind='glow',group='core',col=('#fff2c4','#ffa63c','#7a3216')),SCAR:dict(kind='matte',col=('#c9c0bd','#968d8c','#5d5557'))}
HS,HO=1.3,np.array([0,.5,.5]);PS,PO=.8,np.array([.45,.42,0])  # how far the head is pushed up and forward out of the collar; pauldron size and offset
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
# ---------------------------------------------------------------- plate tools
def sheet(K,bone,zone,V,F,o=(0,0,0),t=.22,bev=.07,**k):
    """a bent armour plate: V outer corners, F facets, o a point on the inner side, t thickness, bev chamfer round the rim"""
    V=np.asarray(V,float);o=np.asarray(o,float);G=[];N=np.zeros_like(V);W=np.zeros_like(V)
    for f in F:
        q=V[list(f)];n=sum(np.cross(q[i]-q[0],q[i+1]-q[0]) for i in range(1,len(f)-1));f=tuple(f)
        if n@(q.mean(0)-o)<0: f=f[::-1];n=-n
        G.append((f,unit(n)));N[list(f)]+=unit(n)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;E={(f[i],f[(i+1)%len(f)]):n for f,n in G for i in range(len(f))};B=[e for e in E if e[::-1] not in E]
    for a,b in B: w=unit(np.cross(V[b]-V[a],E[a,b]));W[a]+=w;W[b]+=w
    r=np.linalg.norm(W,axis=1,keepdims=True);W=np.where(r>.3,W/np.maximum(r,.3),0);m=len(V);b=min(bev,t*.8)
    P=np.concatenate([V,V-N*b+W*b,V-N*t+W*b*.7]);Q=[f for f,_ in G]+[tuple(i+2*m for i in f[::-1]) for f,_ in G]
    for a,c in B: Q+=[(c,a,a+m,c+m),(c+m,a+m,a+2*m,c+2*m)]
    return K.add(bone,zone,P,Q,**k)
def wrap(K,bone,zone,cols,rows,roof=False,**k):
    """a plate wrapped round a limb: cols (x,z) section, rows [(scale, [y per column] or y)] ; roof closes the first row"""
    n=len(cols);V=[]
    for r in rows:
        s,y=r[:2];dx,dz=r[2] if len(r)>2 else(0,0);y=[y]*n if np.isscalar(y) else y
        V+=[(c[0]*s+dx,y[i],c[1]*s+dz) for i,c in enumerate(cols)]
    F=[(a*n+i,a*n+i+1,(a+1)*n+i+1,(a+1)*n+i) for a in range(len(rows)-1) for i in range(n-1)]
    if roof: F.append(tuple(range(n)))
    ym=np.mean([v[1] for v in V]);k.setdefault('o',(0,ym+(1. if roof else 0),0));return sheet(K,bone,zone,V,F,**k)
def rod(K,bone,zone,p,q,r,r2=None,seg=8,**k):
    p,q=np.asarray(p,float),np.asarray(q,float);y=unit(q-p);x=unit(np.cross(y,[.3,.2,1]));z=np.cross(x,y);r2=r if r2 is None else r2;a=np.linspace(0,2*np.pi,seg,False);c=lambda e,R:[e+(x*math.cos(i)+z*math.sin(i))*R for i in a];k.setdefault('smooth',True)
    return K.loft(bone,zone,[c(p,r*.8),c(p+y*.04,r),c(q-y*.04,r2),c(q,r2*.8)],**k)
def bar(K,bone,zone,p,q,w,h,up=(0,0,1),tw=1.,th=1.,bev=.05,**k):
    """chamfered bar from p to q; w across, h along 'up'; tw, th taper the far end"""
    p,q,up=(np.asarray(v,float) for v in(p,q,up));y=unit(q-p);u=unit(up-y*(up@y));s=np.cross(y,u);P=[]
    for e,a,b in((p,w/2,h/2),(p+y*bev,w/2,h/2),(q-y*bev,w/2*tw,h/2*th),(q,w/2*tw,h/2*th)):
        f=bev if e is p or e is q else 0
        for i,j in((1,1),(1,-1),(-1,-1),(-1,1)): P+=[e+s*i*(a-f)+u*j*(b-bev-f*.5),e+s*i*(a-bev-f*.5)+u*j*(b-f)]
    return K.hull(bone,zone,P,**k)
def shard(K,bone,zone,base,tip,**k): return K.hull(bone,zone,list(base)+[tip],**k)
def piston(K,bone,p,q,r=.16,**k):
    p,q=np.asarray(p,float),np.asarray(q,float);rod(K,bone,FRAME,p,p+(q-p)*.62,r,**k);rod(K,bone,SCAR,p+(q-p)*.55,q,r*.55,**k)
def both(f,L=None,R=None):
    """an arm or leg part that differs left and right (damage, or its own glow zone)"""
    f('Left',**(L or {}));f('Right',**(R or {}))
def grow(K,i,bone,s,d):
    """scale and move (in the bone's own frame) everything on it that was added since face i"""
    o,B=K.frame(bone);d=B@np.asarray(d,float);f=lambda P:o+(P-o)*s+d;seen=set()
    for j in range(i,len(K.F)):
        q=K.F[j][0]
        if K.bone[q]==bone: K.V[j]=f(K.V[j]);seen.add(K.part[q])
    for p in seen: K.info[p]['c']=f(K.info[p]['c'])
    for n,(b,p) in list(K.pts.items()):
        if b==bone: K.pts[n]=(b,f(p))
def crack(K,bone,zone,pts,w,d,lv=0,lift=.03,**k):
    """a tapered sliver laid on the armour: pts zigzag line (bone coordinates), d direction to look along, lv damage level whose surface it sits on"""
    o,B=K.frame(bone);d=unit(d);c=K.__dict__.setdefault('_tri',{})
    if (bone,lv) not in c:
        T=[]
        for q,f in zip(K.V,K.F):
            i=K.info[K.part[f[0]]]
            if K.bone[f[0]]==bone and not i.get('mark') and (not i['dmg'] or i['dmg'][0]<=lv<=i['dmg'][1]) and i['hand']!='open': p=(q-o)@B;T+=[(p[0],p[j],p[j+1]) for j in range(1,len(p)-1)]
        c[bone,lv]=np.array(T)
    T=c[bone,lv];a,e1,e2=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0];n=np.cross(e1,e2);R=[];pts=np.asarray(pts,float);m=len(pts)-1;Q=[]
    for i in range(m): Q+=[(pts[i]+(pts[i+1]-pts[i])*j/3,(i+j/3)/m) for j in range(3)]
    Q.append((pts[-1],1.));H=[]
    for p,u in Q:
        s=p-d*8;h=np.cross(d,e2);D=(e1*h).sum(1);D=np.where(np.abs(D)<1e-9,1e-9,D);x=((s-a)*h).sum(1)/D;g=np.cross(s-a,e1);y=(g@d)/D;t=(g*e2).sum(1)/D;ok=(x>=0)&(y>=0)&(x+y<=1)&(t>0)
        if ok.any(): i=np.flatnonzero(ok)[np.argmin(t[ok])];N=unit(n[i]);H.append((s+d*t[i],-N if N@d>0 else N,u,t[i]))
    q=np.median([h[3] for h in H]) if H else 0;H=[h[:3] for h in H if abs(h[3]-q)<.45 and abs(h[1]@d)>.25]
    if len(H)<3: return
    for i,(p,N,u) in enumerate(H):
        g=unit(H[min(i+1,len(H)-1)][0]-H[max(i-1,0)][0]);v=np.cross(N,g);r=w*(.06+min(1,3.2*u,2.*(1-u)))*(1+.35*(-1)**(i//2))/2;R.append([p+v*r-N*.03,p+N*lift,p-v*r-N*.03,p-N*.09])
    j=len(K.info);K.loft(bone,zone,R,**k)
    for i in K.info[j:]: i['mark']=True
def bite(K,bone,p,r,seed=0,**k):
    """a chipped corner: a ragged dark lump that eats into the rim of a plate"""
    q=np.random.RandomState(seed).normal(size=(9,3));K.hull(bone,FRAME,np.asarray(p)+q/np.linalg.norm(q,axis=1,keepdims=True)*r,**k)
# ---------------------------------------------------------------- the machine
def build(K):
    torso(K);i=len(K.F);head(K);grow(K,i,'Head',HS,HO);hips(K);arm(K);i=len(K.F);hand(K);[grow(K,i,b,1.2,(0,0,0)) for b in('LeftHand','RightHand')];leg(K);foot(K);damage(K)
def torso(K):
    B='Spine1';O=(0,.2,-.2)
    K.hull(B,FRAME,[(x*s,y,z) for s in(-1,1) for x,y,z in((1.2,2.05,1.0),(2.3,1.75,.7),(2.35,.2,1.2),(1.5,-1.35,1.15),(.6,.9,1.55),(.6,-1.1,1.45),(2.3,1.6,-1.1),(1.7,-1.3,-1.),(1.,2.1,-1.1))])
    # the fissure: molten lens, hot heart, dark aperture blades
    K.hull(B,CORE,[(0,1.6,1.5),(.95,.35,1.5),(-.95,.35,1.5),(.5,-.5,1.5),(-.5,-.5,1.5),(0,-1.2,1.5),(0,.35,2.),(0,-.2,1.95),(0,1.,1.8)])
    K.hull(B,HOT,[(0,.95,1.85),(.36,.33,1.9),(-.36,.33,1.9),(0,-.45,1.9),(0,.33,2.12)])
    for y,a in((.92,-.12),(.02,.16)): bar(K,B,FRAME,(-.95,y+a,2.1),(.95,y-a,2.1),.13,.3,(0,0,1))
    # breast slabs: upper overlaps lower, both broken off along the fissure
    U=[(.2,1.78,1.72),(1.35,2.25,1.25),(2.6,2.15,.85),(2.98,1.1,1.45),(2.3,.2,1.72),(1.45,.3,2.3),(.78,-.05,2.5),(.5,.95,2.5),(1.65,1.02,2.32),(.92,.42,2.62)]
    sheet(K,B,ROCK,U,[(0,1,2,3,8,7),(7,8,5,6,9),(8,3,4,5)],O,.4,.1);X=[(-x,y,z) for x,y,z in U];sheet(K,B,ROCK,X,[(0,1,2,3,8,7),(7,8,5,6,9),(8,3,4,5)],O,.4,.1,dmg=(0,1))
    sheet(K,B,ROCK,[(-.32,1.83,1.55),(-1.35,2.25,1.25),(-2.6,2.15,.85),(-2.98,1.1,1.45),(-2.5,.62,1.55),(-2.05,.8,1.95),(-1.75,.62,2.05),(-1.3,.98,2.3),(-.98,.86,2.32),(-.62,1.12,2.38)],[(0,1,2,3,9),(9,3,4,5,6,7,8)],O,.4,.08,dmg=(2,3))
    sheet(K,B,ROCK,[(-.82,.66,2.62),(-1.0,.58,2.6),(-1.38,.70,2.5),(-1.72,.36,2.28),(-2.02,.52,2.08),(-2.36,.34,1.75),(-2.2,.1,1.74),(-1.45,.18,2.34),(-1.1,.08,2.46)],[(0,1,2,3,7,8),(3,4,5,6,7)],O,.4,.08,dmg=(2,3))
    K.hull(B,CORE,[(-.5,1.1,1.5),(-2.5,.8,1.3),(-2.5,.4,1.3),(-.5,.4,1.6),(-.5,.75,2.0),(-1.6,.75,1.85),(-1.6,.5,1.85)],dmg=(2,3))
    D=[(.95,.4,2.2),(.6,-.3,2.25),(.8,-.5,2.2),(.12,-1.35,1.75),(.9,-1.65,1.55),(1.6,-1.25,1.4),(2.35,.4,1.45),(1.45,-.45,2.0)]
    sheet(K,B,WARM,D,[(0,1,2,7),(2,3,4,7),(4,5,7),(0,7,5,6)],O,.35,.08,sym=True)
    # ribs under the arm, in two slabs
    sheet(K,B,ROCK,[(2.4,.8,1.35),(1.6,-1.25,1.25),(2.75,1.0,.1),(1.85,-1.5,.05),(2.45,1.0,-1.2),(1.6,-1.3,-1.15)],[(0,1,3,2),(2,3,5,4)],(0,0,0),.3,.08,sym=True)
    # keystone at the throat
    sheet(K,B,ROCK,[(-.42,1.95,1.75),(.42,1.95,1.75),(.3,1.4,2.3),(0,.95,2.45),(-.3,1.4,2.3)],[(0,1,2,4),(4,2,3)],O,.3,.07)
    # shoulder yoke and collar: the head sits down inside it
    sheet(K,B,ROCK,[(1.05,2.3,1.35),(1.35,2.6,.4),(1.0,2.75,-.7),(2.65,2.05,.95),(3.0,2.2,-.1),(2.6,2.0,-1.1),(1.2,2.0,1.5)],[(0,1,4,3,6),(1,2,5,4)],(1,1,0),.35,.09,sym=True)
    # back: spine shards, two slab blades, exhaust stacks
    sheet(K,B,ROCK,[(.25,2.35,-1.45),(1.6,2.2,-1.5),(2.45,1.7,-1.3),(2.2,.0,-1.65),(1.0,-1.2,-1.6),(.25,-.6,-1.85),(.3,1.1,-2.0),(1.5,.9,-2.05)],[(0,1,7,6),(1,2,3,7),(6,7,4,5),(7,3,4)],(0,.3,0),.35,.09,sym=True)
    K.hull(B,ROCK,[(-.3,2.4,-1.4),(.3,2.4,-1.4),(-.34,1.2,-1.8),(.34,1.2,-1.8),(-.2,-1.5,-1.5),(.2,-1.5,-1.5),(0,2.7,-1.75),(0,1.1,-2.5),(0,-1.8,-1.75)])
    for s in(1,-1):
        p=np.array([1.3*s,.9,-1.95]);q=np.array([1.75*s,2.95,-2.3]);bar(K,B,ROCK,p,q,1.05,.95,(0,0,1),.85,.85,.18);bar(K,B,FRAME,p+(q-p)*.9,p+(q-p)*1.06,.66,.6,(0,0,1),1,1,.1);bar(K,B,SEAM,p+(q-p)*1.04,p+(q-p)*1.075,.46,.4,(0,0,1),1,1,.03);K.point('ventL' if s>0 else 'ventR',B,p+(q-p)*1.1)
    K.point('core',B,(0,.33,2.2));K.point('chest',B,(0,.4,2.6));K.point('back',B,(0,.8,-2.4))
    # waist: ribbed frame with two chevron belly plates and side pistons
    K.lathe('Spine',FRAME,[(1.1,-1.3),(1.35,-1.1),(1.35,-.6),(1.2,-.5),(1.35,-.4),(1.4,.1),(1.25,.2),(1.45,.3),(1.6,.8),(1.3,1.0)],'y',(0,0,.05),16,(1.,.85),smooth=False)
    K.lathe('LowerBack',FRAME,[(1.0,-1.1),(1.35,-.9),(1.35,-.4),(1.2,-.3),(1.35,-.2),(1.35,.4),(1.2,.5),(1.3,.6),(1.2,1.1)],'y',(0,0,.05),16,(1.,.85),smooth=False)
    for b,w0,w1,y0,y1,z in(('Spine',1.5,1.25,1.0,-.95,1.55),('LowerBack',1.2,1.15,.75,-.8,1.5)): sheet(K,b,ROCK,[(0,y0,z),(w0,y0+.1,z-.7),(w0+.12,y0,-.4),(w1+.12,y1+.3,-.4),(w1,y1+.2,z-.6),(0,y1-.15,z+.05)],[(0,1,4,5),(1,2,3,4)],(0,0,0),.3,.08,sym=True)
    for s in(1,-1): piston(K,'Spine',(1.1*s,-1.3,-.95),(1.4*s,.7,-1.05),.22)
def head(K):
    H='Head';O=(0,.3,-.1);m=lambda V,q:[(x*q,y,z) for x,y,z in V]
    K.lathe('Neck',FRAME,[(.8,-.7),(1.0,-.5),(1.0,-.2),(.85,-.1),(.98,.05),(.98,.45),(.82,.55),(.95,.7),(.95,1.1),(.7,1.3)],'y',(0,.05,.25),12,smooth=False);K.ball(H,FRAME,(0,-.15,-.2),.8,14)
    K.hull(H,FRAME,[(s*x,y,z) for s in(1,-1) for x,y,z in((.62,-.4,.85),(.66,.85,.8),(.62,.95,-.7),(.78,.0,-.75),(.4,-.55,.9),(.34,.5,1.02),(.8,.1,.55))])
    # skull: three basalt shingles stepping back from the brow, each broken to a point
    sheet(K,H,ROCK,[(0,.98,1.32),(.42,1.12,1.05),(.8,1.10,.45),(.9,1.12,-.12),(.62,1.32,-.1),(.34,1.38,-.46),(0,1.32,-.18),(.3,1.32,.45),(0,1.30,.5)],[(0,1,7,8),(1,2,3,4,7),(8,7,4,5,6)],O,.2,.05,sym=True)
    sheet(K,H,ROCK,[(0,1.26,.0),(.5,1.2,-.05),(.88,.96,-.1),(.96,.84,-.82),(.6,1.12,-.76),(.26,1.28,-1.2),(0,1.18,-.84)],[(0,1,4,5,6),(1,2,3,4)],O,.2,.05,sym=True)
    sheet(K,H,ROCK,[(0,1.05,-.6),(.8,.8,-.55),(.9,.2,-.6),(.62,.0,-1.05),(0,.1,-1.25),(0,.8,-1.2),(.55,.7,-1.1)],[(0,1,6,5),(1,2,3,6),(5,6,3,4)],O,.2,.05,sym=True)
    # brow: two heavy slabs falling to the nose in a V, their outer ends broken off high
    BR=[(.05,.60,1.66),(.07,.86,1.52),(.56,1.20,1.30),(1.0,1.36,.78),(1.12,.92,.62),(.70,.80,1.42),(1.32,1.38,.0),(1.14,1.02,.02)]
    BF=[(0,1,2,5),(2,3,4,5),(3,6,7,4)]
    sheet(K,H,ROCK,BR,BF,(0,.8,-.3),.36,.06,tag='browL');sheet(K,H,ROCK,m(BR,-1),BF,(0,.8,-.3),.36,.06,tag='browR',dmg=(0,1))
    sheet(K,H,ROCK,m([(.05,.60,1.66),(.07,.86,1.52),(.44,1.12,1.36),(.54,.98,1.42),(.46,.90,1.48),(.60,.78,1.45)],-1),[(0,1,2,3,4,5)],(0,.8,-.3),.36,.06,dmg=(2,3))
    K.hull(H,FRAME,[(s*x,y,z) for s in(1,-1) for x,y,z in((.86,.3,.8),(1.0,1.0,.6),(1.0,1.0,-.3),(.86,.2,-.4),(.3,.2,1.08),(.3,.9,1.08))])
    # eyes: narrow slits deep in the socket, a heavy lower lid under each
    K.prism(H,EYE,[(.17,.38),(.62,.52),(.92,.72),(.80,.74),(.2,.52)],.12,'z',(0,0,1.12),.015,sym=True)
    sheet(K,H,ROCK,[(.14,.22,1.42),(.70,.40,1.28),(1.04,.60,.62),(1.06,.05,.58),(.82,.02,1.08),(.42,-.05,1.34),(.16,.0,1.42)],[(0,1,4,5,6),(1,2,3,4)],O,.2,.03,sym=True)
    K.hull(H,ROCK,[(-.12,.66,1.5),(.12,.66,1.5),(-.15,.02,1.35),(.15,.02,1.35),(0,.66,1.64),(0,.10,1.56),(0,.0,1.50)])
    # furnace mouth: slits of light behind the underbite
    K.hull(H,SEAM,[(s*x,y,z) for s in(1,-1) for x,y,z in((.1,.06,1.62),(.1,-.35,1.62),(.62,.1,1.36),(.66,-.35,1.32),(.7,.1,1.1),(.7,-.3,1.1))]);[bar(K,H,FRAME,(x,-.4,z),(x,.03,z),.09,.12,(0,0,1),sym=True) for x,z in((.14,1.67),(.34,1.60),(.54,1.50))]
    # jaw: a bowl of rock that juts out past the brow, its upper edge broken into teeth
    J=[(0,-.13,1.84),(.14,-.15,1.83),(.24,-.17,1.80),(.36,-.20,1.74),(.46,-.24,1.68),(.62,-.32,1.56),(.76,-.36,1.42),(.88,-.16,1.22),(.94,-.08,1.0),(1.10,.24,.42),(1.16,.30,.05),(1.14,-.42,.02),(.90,-.76,.75),(.52,-.92,1.36),(0,-.98,1.56),(.70,-.52,1.56),(0,-.56,1.96)]
    sheet(K,H,WARM,J,[(0,1,2,3,4,5,15,16),(16,15,13,14),(5,6,7,8,12,13,15),(8,9,10,11,12)],(0,-.3,-.2),.24,.05,sym=True)
    sheet(K,H,ROCK,[(-.26,-.60,1.98),(.26,-.60,1.98),(.34,-.92,1.56),(0,-1.08,1.46),(-.34,-.92,1.56)],[(0,1,2,3,4)],(0,-.3,0),.14,.05)
    # jaw hinge
    K.cyl(H,FRAME,(1.08,.32,-.28),.36,.26,'x',14,sym=True);K.cyl(H,ROCK,(1.2,.32,-.28),.22,.14,'x',8,sym=True)
    for s in(1,-1):
        for j in range(3): K.box(H,FRAME,(s*(1.13-.0*j),-.12,.55-.2*j),(.06,.28,.09),.01)
    K.point('eyeL',H,(.5,.53,1.25));K.point('eyeR',H,(-.5,.53,1.25));K.point('jaw',H,(0,-.3,2.));K.point('mouth',H,(0,-.1,1.8))
def hips(K):
    B='Hips'
    K.hull(B,FRAME,[(s*x,y,z) for s in(1,-1) for x,y,z in((1.3,.9,.7),(1.3,.9,-.8),(1.35,-.2,.6),(1.35,-.2,-.7),(.5,-1.1,.5),(.5,-1.1,-.6))])
    sheet(K,B,ROCK,[(0,1.05,1.5),(1.5,1.2,.95),(1.75,.5,.2),(1.2,-.35,.9),(.5,-.75,1.25),(0,-1.45,1.1),(0,-.1,1.75)],[(0,1,3,6),(1,2,3),(3,4,5,6)],(0,0,0),.4,.1,sym=True)
    sheet(K,B,ROCK,[(0,1.1,-1.3),(1.5,1.2,-.95),(1.7,.4,-.6),(1.0,-.7,-1.25),(0,-1.2,-1.2),(0,.1,-1.65)],[(0,1,2,3,5),(5,3,4)],(0,0,0),.35,.1,sym=True)
def arm(K):
    L='LeftArm';n=K.len(L)
    for b in(L,): K.ball(b,FRAME,(0,0,0),1.05,sym=True);rod(K,b,FRAME,(0,0,0),(0,n,0),.55,.5,sym=True);K.ball('LeftForeArm',FRAME,(0,0,0),.78,sym=True);K.cyl('LeftForeArm',FRAME,(0,0,0),.5,2.,'x',14,sym=True)
    piston(K,L,(.1,.7,.62),(.1,2.45,.5),.17,sym=True);piston(K,L,(.1,.7,-.62),(.1,2.45,-.5),.17,sym=True)
    wrap(K,L,ROCK,[(-.55,.75),(.45,.95),(1.0,.1),(.45,-.95),(-.55,-.75)],[(1.05,1.0),(1.,[1.9,2.2,2.45,2.2,1.9])],t=.3,sym=True)
    # pauldron: two broken shells, set low and wide of the head; the cap tears off at level 2
    i0=len(K.F);C=[(-.25,1.75),(1.4,1.75),(2.5,.2),(1.45,-1.7),(-.25,-1.75)];a=dict(dmg=(2,3));R='RightArm'
    both(lambda s,**k:wrap(K,s+'Arm',ROCK,C,[(.55,-1.45,(.35,0)),(.97,-.85,(.1,0)),(1.0,[.35,.95,.45,1.0,.3])],True,t=.34,bev=.11,**k),R=dict(dmg=(0,1)))
    both(lambda s,**k:wrap(K,s+'Arm',ROCK,C,[(.88,-.3),(.86,[1.35,1.9,2.3,1.95,1.3])],t=.3,bev=.1,**k),R=dict(dmg=(0,1)));wrap(K,R,ROCK,C,[(.9,[1.0,.72,1.1,.6,.9]),(.86,[1.35,1.9,1.7,1.95,1.3])],t=.3,bev=.09,**a)
    sheet(K,R,ROCK,[(.3,-1.45,1.0),(1.0,-1.4,1.0),(1.45,-.9,1.72),(.0,-.8,1.7),(-.25,.1,1.78),(.3,-.1,1.79),(.55,.3,1.80),(1.0,-.35,1.80),(1.5,-.1,1.78)],[(0,1,2,3),(3,2,8,7,6,5,4)],(0,-.3,0),.32,.08,**a)
    sheet(K,R,ROCK,[(-.2,-.9,-1.7),(.6,-1.0,-1.72),(.95,-.4,-1.74),(.5,-.1,-1.76),(.7,.35,-1.78),(-.25,.2,-1.79)],[(0,1,2,3,4,5)],(0,-.3,0),.32,.08,**a)
    K.lathe(R,FRAME,[(.7,-1.15),(1.15,-.95),(1.45,-.5),(1.3,-.42),(1.55,-.3),(1.62,.05),(1.45,.12),(1.45,.22),(1.62,.3),(1.62,.8),(1.4,.95)],'y',(.25,0,0),12,(1.,.95),smooth=False,**a)
    for z in(-.9,0,.9): piston(K,R,(1.25,-.95,z*.7),(1.95,.9,z),.17,**a)
    wrap(K,R,SEAMR,[(-.2,1.45),(1.2,1.4),(2.05,.2),(1.2,-1.4),(-.2,-1.45)],[(1.0,.5),(1.0,[.7,.62,.8,.6,.7])],t=.08,bev=.02,**a)
    for b in('LeftArm',R): grow(K,i0,b,PS,PO)
    K.point('shoulderL','LeftArm',(1.8,0,.2));K.point('shoulderR','RightArm',(1.8,0,.2));K.point('elbowL','LeftForeArm',(0,0,0));K.point('elbowR','RightForeArm',(0,0,0))
    F='LeftForeArm';E=[(-.35,1.5),(1.1,1.35),(1.85,.05),(1.1,-1.3),(-.35,-1.4)];I=[(-.1,-1.3),(-1.15,-.85),(-1.25,.8),(-.1,1.35)]
    K.loft(F,FRAME,[[(x*s,y,z*s) for x,z in E+I[1:3]] for y,s in((.3,.6),(.9,.82),(2.6,.9),(3.15,.72))],sym=True)
    both(lambda s,**k:wrap(K,s+'ForeArm',ROCK,E,[(.72,[.35,.1,-.95,.1,.35],(.15,0)),(1.12,[1.95,2.2,1.85,2.25,1.95])],t=.34,bev=.09,**k),R=dict(dmg=(0,1)))
    F2='RightForeArm'
    sheet(K,F2,ROCK,[(-.1,.35,.95),(.85,.1,.83),(1.27,-.95,.04),(.85,.1,-.8),(1.0,.75,1.12),(1.5,.6,.05),(1.0,.8,-1.08),(.45,.95,1.22),(1.15,1.25,.85),(1.4,.95,.4),(1.6,1.35,-.1),(1.2,1.0,-.7)],[(0,1,4,7),(1,2,5,4),(2,3,6,5),(7,4,8),(4,5,10,9,8),(5,6,11,10)],(0,.8,0),.3,.08,**a)
    for z,x in((.62,1.05),(-.05,1.35),(-.68,1.05)): piston(K,F2,(x,.7,z),(x+.1,2.75,z*1.15),.19,**a)
    wrap(K,F2,SEAMR,E,[(.95,1.58),(.95,1.74)],t=.1,bev=.02,**a)
    for y in(1.3,1.95): wrap(K,F2,FRAME,E,[(.9,y),(.92,y+.22)],t=.2,bev=.04,**a)
    both(lambda s,**k:wrap(K,s+'ForeArm',WARM,E,[(1.0,1.5),(1.12,[2.85,3.05,3.3,3.1,2.85])],t=.3,bev=.09,**k),R=dict(dmg=(0,1)));wrap(K,F2,WARM,E,[(1.02,[2.3,2.05,2.45,1.95,2.2]),(1.12,[2.85,3.05,3.0,3.1,2.85])],t=.3,bev=.08,**a)
    wrap(K,F,ROCK,I,[(.8,.55),(1.0,1.2),(1.0,2.3),(.9,[2.9,2.7,2.8,2.9])],t=.25,bev=.08,sym=True)
def hand(K):
    H='LeftHand'
    K.ball(H,FRAME,(0,0,0),.8,sym=True);rod(K,H,FRAME,(0,-.6,0),(0,.6,0),.7,sym=True);K.box(H,FRAME,(0,.75,0),(1.1,1.3,2.),.2,sym=True)
    sheet(K,H,ROCK,[(.55,-.15,.95),(.62,-.1,-.95),(.62,1.12,-1.12),(.62,1.2,1.12),(.98,.35,.1),(.92,1.3,.05)],[(0,1,4),(1,2,5,4),(3,0,4,5)],(-1,.6,0),.35,.08,sym=True)
    for b,z in(('LeftHand',SEAML),('RightHand',SEAMR)): K.hull(b,z,[(x,y,q) for q in(-.98,1.0) for x,y in((.5,1.2),(.74,1.22),(.76,1.36),(.5,1.36))])
    Z=(.84,.29,-.27,-.81);W=(.55,.57,.55,.5)
    for i,(z,w) in enumerate(zip(Z,W)):
        k=dict(sym=True,hand='fist');y=(1.62,1.72,1.68,1.55)[i]
        bar(K,H,ROCK,(.72,y-.08,z),(-.72,y+.02,z),w,.72,(0,1,0),1,.9,.1,**k);bar(K,H,ROCK,(-.72,y+.2,z*.98),(-.78,y-1.0,z*.95),w*.95,.5,(1,0,0),1,.9,.08,**k);K.hull(H,ROCK,[(.62,y-.32,z-w*.42),(.62,y-.32,z+w*.42),(.62,y+.34,z-w*.42),(.62,y+.34,z+w*.42),(.98,y-.05,z-w*.2),(.98,y-.05,z+w*.2)],**k)
        k['hand']='open';a=math.radians((7,2,-3,-9)[i]);p=np.array([.15,1.35,z]);b=0
        for j,(l,c) in enumerate(((.95,12),(.8,24),(.62,26))):
            b+=c;r=math.radians(b);d=np.array([-math.sin(r),math.cos(r)*math.cos(a),math.cos(r)*math.sin(a)]);u=np.array([math.cos(r),math.sin(r),0]);q=p+d*l*(1,1.1,1.05,.88)[i];K.ball(H,FRAME,p,.25,8,**k);bar(K,H,ROCK,p+d*.08,q,w*.94*(1-.06*j),.56-.07*j,u,.92,.62 if j==2 else .92,.08,**k);p=q
    k=dict(sym=True,hand='fist');K.ball(H,FRAME,(-.1,.45,1.0),.42,8,**k);bar(K,H,ROCK,(-.05,.35,1.2),(-.55,1.15,1.25),.6,.66,(0,0,1),1,.9,.1,**k);bar(K,H,ROCK,(-.6,1.0,1.25),(-1.12,1.4,.35),.56,.5,(0,1,0),.9,.8,.09,**k)
    k['hand']='open';K.ball(H,FRAME,(-.1,.45,1.0),.42,8,**k);bar(K,H,ROCK,(-.1,.4,1.05),(-.4,1.05,1.7),.6,.6,(1,0,0),1,.95,.1,**k);K.ball(H,FRAME,(-.4,1.05,1.7),.26,8,**k);bar(K,H,ROCK,(-.4,1.05,1.7),(-.75,1.8,2.0),.54,.5,(1,0,0),.9,.7,.09,**k)
    for s in('L','R'): K.point('fist'+s,{'L':'Left','R':'Right'}[s]+'Hand',(0,1.9,0));K.point('palm'+s,{'L':'Left','R':'Right'}[s]+'Hand',(-.7,.8,0))
def leg(K):
    T='LeftUpLeg';n=K.len(T);K.ball(T,FRAME,(0,0,0),1.0,sym=True);rod(K,T,FRAME,(0,0,0),(0,n,0),.85,.7,12,sym=True)
    C=[(-.72,-.85),(-.92,.15),(-.75,1.1),(.3,1.65),(1.45,1.05),(1.8,-.2),(1.15,-1.4),(-.1,-1.5)]
    wrap(K,T,ROCK,C,[(.88,[1.7,1.3,1.0,.45,-.25,-.65,-.1,1.2]),(1.02,1.5),(.8,[3.1,3.1,3.3,3.45,3.55,3.75,3.4,3.1])],t=.4,bev=.11,sym=True)
    G='LeftLeg';n=K.len(G);K.ball(G,FRAME,(0,0,0),1.12,sym=True);K.cyl(G,FRAME,(0,0,0),.85,2.35,'x',14,sym=True);K.cyl(G,ROCK,(1.18,0,0),.5,.24,'x',8,sym=True,smooth=False)
    K.loft(G,FRAME,[[(x*s,y,z*s) for x,z in((-.85,-.7),(-.75,.65),(0,1.0),(.95,.65),(1.05,-.7),(0,-1.1))] for y,s in((.2,.75),(1.3,1.),(3.,1.),(4.4,.85))],sym=True)
    A=[(-1.0,-.5),(-1.0,.85),(.05,1.65),(1.25,.85),(1.5,-.5)];R=[(1.4,-.35),(1.2,-1.25),(.05,-1.8),(-.92,-1.2),(-.95,-.35)]
    wrap(K,G,ROCK,A,[(.86,[.8,-.35,-1.25,-.35,.7]),(1.04,[1.4,1.0,.55,1.0,1.4]),(1.36,[3.75,3.6,4.1,3.5,3.8],(.03,-.05))],t=.42,bev=.11,sym=True)
    wrap(K,G,ROCK,R,[(.8,[1.,.8,.65,.8,1.]),(1.12,1.7),(1.1,[3.7,3.9,3.6,3.9,3.7])],t=.32,bev=.1,sym=True)
    for j in(0,1): bar(K,G,FRAME,(1.62+.06*j,2.45+.42*j,.62),(1.80+.06*j,2.45+.42*j,-.35),.17,.2,(1,0,0),1,1,.03,sym=True)
    K.point('kneeL','LeftLeg',(0,0,1.9));K.point('kneeR','RightLeg',(0,0,1.9))
def foot(K):
    F='LeftFoot';K.ball(F,FRAME,(0,0,0),.95,sym=True);X=((1,1.12),(-1,.92))
    K.hull(F,FRAME,[(s*w*x,y,z) for s,w in X for x,y,z in((1.15,-.86,-1.7),(1.3,-.86,1.7),(1.1,-.5,-1.75),(1.25,-.45,1.7))],sym=True)
    K.hull(F,ROCK,[(s*w*x,y,z) for s,w in X for x,y,z in((1.35,-.66,-1.95),(1.5,-.66,1.7),(.85,.5,-1.1),(.85,.55,.5),(1.15,-.15,1.7),(.95,.1,-1.9))],sym=True)
    T='LeftToeBase'
    for i,(x,w,l,h) in enumerate(((-.86,.84,1.6,.76),(.08,.98,2.05,.98),(1.0,.84,1.5,.76))):
        K.hull(T,ROCK,[(x+s*w/2*a,y,z) for s in(1,-1) for a,y,z in((1,-.41,-.3),(1,-.41,l*.75),(.62,-.41,l),(.75,-.41+h,-.2),(.8,-.41+h*.9,l*.42),(.5,-.28,l),(1,-.41+h*.6,-.3),(1,-.41+h*.5,l*.6))],sym=True)
    K.box(T,FRAME,(0,-.2,-.1),(2.4,.4,1.),.1,sym=True)
def damage(K):
    """level 1: scratches, chipped corners, one cracked pauldron; level 2: glowing cracks run out from the core"""
    u=(1,3);v=(2,3);one=(1,1);f=(0,0,-1);A='RightArm';W=(-1,0,0)
    t=lambda q:np.array(q,float)*PS+PO
    for z,w,q in((SEAMR,.2,[(2.2,-.8,.9),(2.2,-.55,.55),(2.2,-.4,.75),(2.2,-.1,.35),(2.2,.1,.6),(2.2,.6,.3)]),(FRAME,.14,[(2.2,-.4,.75),(2.2,-.25,1.15),(2.2,.05,1.3)]),(FRAME,.15,[(2.2,-.1,.35),(2.2,-.25,-.1),(2.2,.05,-.4),(2.2,-.05,-.8)])): crack(K,A,z,t(q),w,W,1,dmg=one)
    for b in(A,'LeftArm'): bite(K,b,t((1.5,1.0,1.72)),.2,3,dmg=one if b==A else u)
    for b,z,p in(('LeftArm',SCAR,((2.2,-.6,-.6),(2.2,.1,.7))),('LeftArm',FRAME,((2.2,-.9,.9),(2.2,-.2,.6),(2.2,-.1,.9))),('RightForeArm',SCAR,((2,1.7,.8),(2,2.75,-.1))),('LeftForeArm',FRAME,((2,1.0,.8),(2,1.5,.5),(2,1.7,.7)))):
        q=np.array(p,float);q=q if len(q)>2 else np.array([q[0],(q[0]+q[1])/2+[0,.06,0],q[1]]);crack(K,b,z,t(q) if b=='LeftArm' else q,.13,W,1,dmg=u)
    # lava: jagged veins in a dark broken lip, on the forearms and running out of the core
    def lava(b,z,q,w,d,**k): crack(K,b,FRAME,q,w*2.3,d,0,.02,**k);crack(K,b,z,q,w,d,0,.06,**k)
    for b,z,k in(('LeftForeArm',SEAML,{}),('RightForeArm',SEAMR,dict(dmg=(0,1)))):
        lava(b,z,[(2,-.2,-.25),(2,.25,-.5),(2,.6,-.2),(2,1.0,-.65),(2,1.3,-.35),(2,1.95,-.75)],.32,W,**k);lava(b,z,[(2,.6,-.2),(2,.8,.25),(2,1.15,.1),(2,1.45,.55),(2,1.9,.45)],.27,W,**k)
    lava('Spine1',CORE,[(.5,1.0,0),(.85,1.25,0),(1.05,1.05,0),(1.45,1.45,0),(1.7,1.35,0),(2.1,1.75,0)],.2,f);lava('Spine1',CORE,[(-.5,.9,0),(-.9,1.15,0),(-1.1,.95,0),(-1.6,1.2,0)],.2,f,dmg=(0,1));lava('Spine1',CORE,[(-.6,-.35,0),(-.85,-.6,0),(-.8,-.85,0),(-1.15,-1.2,0)],.19,f)
    B='Spine1'
    for z,w,p in((SCAR,.13,((1.0,1.6,0),(1.6,1.3,0),(2.3,.75,0))),(SCAR,.1,((1.3,1.7,0),(1.8,1.4,0),(2.2,1.15,0))),(FRAME,.15,((-1.2,-.3,0),(-1.5,-.7,0),(-1.35,-.95,0),(-1.7,-1.2,0))),(FRAME,.13,((1.5,.9,0),(1.35,.6,0),(1.6,.4,0)))): crack(K,B,z,p,w,f,1,dmg=u)
    for w,p in((.16,((1.1,1.0,0),(1.4,.75,0),(1.8,.85,0),(2.3,.5,0))),(.24,((-.75,-.3,0),(-1.05,-.35,0),(-1.2,-.75,0),(-1.5,-.7,0),(-1.7,-1.1,0))),(.2,((.75,-.3,0),(1.0,-.7,0),(.9,-.95,0),(1.25,-1.3,0))),(.15,((-.62,1.2,0),(-.95,1.5,0),(-1.2,1.4,0),(-1.5,1.85,0)))): crack(K,B,CORE,p,w,f,2,dmg=v)
    bite(K,B,(2.95,1.08,1.42),.2,7,dmg=u)
    H='Head';h=lambda *p:[np.array(q)*HS+HO for q in p]
    for z,w,l,d,p in((FRAME,.05,1,u,((.30,1.0,0),(.42,.88,0),(.50,.92,0),(.62,.78,0))),(SCAR,.05,1,u,((.45,-.35,0),(.62,-.5,0),(.85,-.62,0))),(SCAR,.04,1,u,((.55,-.28,0),(.72,-.4,0),(.88,-.48,0))),(FRAME,.06,1,u,((-.35,-.1,0),(-.42,-.4,0),(-.34,-.55,0),(-.5,-.8,0))),(FRAME,.045,1,u,((-.4,.24,0),(-.55,.12,0),(-.62,.18,0),(-.78,.05,0))),(FRAME,.07,2,v,((.05,-.35,0),(.16,-.55,0),(.08,-.7,0),(.2,-.95,0))),(SEAM,.07,2,v,((-.1,.8,0),(-.22,.95,0),(-.3,.88,0),(-.42,1.08,0)))): crack(K,H,z,h(*p),w,f,l,.015,dmg=d)
    bite(K,H,h((.74,.2,1.42))[0],.12,11,dmg=u);bite(K,H,h((-.9,-.74,.8))[0],.16,12,dmg=v)
    for b,z,l,d,p in(('RightUpLeg',SCAR,1,u,((.1,1.4,9),(.6,1.9,9),(.9,2.5,9))),('LeftUpLeg',FRAME,1,u,((.3,1.6,9),(.6,1.9,9),(.4,2.2,9),(.7,2.7,9))),('RightLeg',FRAME,1,u,((.0,1.6,9),(.25,2.0,9),(.05,2.3,9),(.35,2.9,9))),('LeftLeg',SCAR,2,v,((-.5,-.4,9),(.0,.1,9),(.5,.5,9))),('RightLeg',SEAM,2,v,((.8,2.1,9),(.95,2.5,9),(.8,2.7,9),(1.0,3.2,9)))): crack(K,b,z,p,.13,f,l,dmg=d)
    bite(K,'RightLeg',(.05,4.05,2.15),.26,13,dmg=u)
