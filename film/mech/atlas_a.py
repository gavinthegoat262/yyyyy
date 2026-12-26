"""CINDER: a hulking brawler of cooled lava. Big fractured basalt slabs hang on a dark hydraulic frame; a molten fissure burns in the chest.
Every plate is a bent sheet with a chamfered rim (sheet/wrap); the frame underneath fills every joint."""
import numpy as np,math
SCALE=1.17
JOINTS={'LeftArm':(.95,.25,0),'LeftForeArm':(.12,-.13,0),'LeftHand':(.10,-.1,.12),'Neck':(0,-.35,.35)}
ROCK,FRAME,CORE,EYE,WARM,RUST,SEAM,SEAMR,HOT,SCAR,SEAML=1,2,3,4,5,6,7,8,9,10,11
ZONES={ROCK:dict(kind='matte',col=('#77727f','#4b4754','#2e2b36')),FRAME:dict(kind='dark',col=('#3a363f','#26232b','#17151b')),
 CORE:dict(kind='glow',group='core',col=('#ffc65a','#ff7a1e','#5e2614')),EYE:dict(kind='glow',group='eyes',col=('#fff0b0','#ff8a2a','#3a2020')),
 WARM:dict(kind='matte',col=('#a0948c','#6f655f','#443c3b')),RUST:dict(kind='matte',col=('#dd7436','#a94a22','#632a1b')),
 SEAM:dict(kind='glow',group='core',col=('#ff9a3c','#ff6414','#4a2018')),SEAMR:dict(kind='glow',group='core',col=('#ff9a3c','#ff6414','#4a2018')),SEAML:dict(kind='glow',group='core',col=('#ff9a3c','#ff6414','#4a2018')),
 HOT:dict(kind='glow',group='core',col=('#fff2c4','#ffa63c','#7a3216')),SCAR:dict(kind='matte',col=('#c9c0bd','#968d8c','#5d5557'))}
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
def rod(K,bone,zone,p,q,r,r2=None,seg=10,**k):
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
# ---------------------------------------------------------------- the machine
def build(K):
    torso(K);head(K);hips(K);arm(K);hand(K);leg(K);foot(K)
def torso(K):
    B='Spine1';O=(0,.2,-.2)
    K.hull(B,FRAME,[(x*s,y,z) for s in(-1,1) for x,y,z in((1.2,2.05,1.0),(2.3,1.75,.7),(2.35,.2,1.2),(1.5,-1.35,1.15),(.6,.9,1.55),(.6,-1.1,1.45),(2.3,1.6,-1.1),(1.7,-1.3,-1.),(1.,2.1,-1.1))])
    # the fissure: molten lens, hot heart, dark aperture blades
    K.hull(B,CORE,[(0,1.6,1.5),(.95,.35,1.5),(-.95,.35,1.5),(.5,-.5,1.5),(-.5,-.5,1.5),(0,-1.2,1.5),(0,.35,2.),(0,-.2,1.95),(0,1.,1.8)])
    K.hull(B,HOT,[(0,.95,1.85),(.36,.33,1.9),(-.36,.33,1.9),(0,-.45,1.9),(0,.33,2.12)])
    for y,a in((.92,-.12),(.02,.16)): bar(K,B,FRAME,(-.95,y+a,2.1),(.95,y-a,2.1),.13,.3,(0,0,1))
    # breast slabs: upper overlaps lower, both broken off along the fissure
    U=[(.2,1.78,1.62),(1.35,2.12,1.2),(2.4,1.95,.85),(2.72,1.0,1.4),(2.3,.2,1.72),(1.45,.3,2.3),(.78,-.05,2.5),(.5,.95,2.5),(1.65,1.02,2.32),(.92,.42,2.62)]
    sheet(K,B,ROCK,U,[(0,1,2,3,8,7),(7,8,5,6,9),(8,3,4,5)],O,.4,.1,sym=True)
    D=[(.95,.4,2.2),(.6,-.3,2.25),(.8,-.5,2.2),(.12,-1.35,1.75),(1.0,-1.6,1.55),(1.95,-1.05,1.35),(2.3,.4,1.45),(1.45,-.45,2.0)]
    sheet(K,B,WARM,D,[(0,1,2,7),(2,3,4,7),(4,5,7),(0,7,5,6)],O,.35,.08,sym=True)
    # ribs under the arm, in two slabs
    sheet(K,B,ROCK,[(2.3,.7,1.35),(1.95,-1.05,1.3),(2.6,.75,.1),(2.2,-1.3,.05),(2.35,.8,-1.2),(1.9,-1.1,-1.15)],[(0,1,3,2),(2,3,5,4)],(0,0,0),.3,.08,sym=True)
    # keystone at the throat
    sheet(K,B,RUST,[(-.42,1.95,1.75),(.42,1.95,1.75),(.3,1.4,2.3),(0,.95,2.45),(-.3,1.4,2.3)],[(0,1,2,4),(4,2,3)],O,.3,.07)
    # shoulder yoke and collar: the head sits down inside it
    sheet(K,B,WARM,[(.95,2.5,1.35),(1.25,2.85,.4),(1.0,2.9,-.7),(2.45,1.95,.95),(2.75,2.15,-.1),(2.4,2.0,-1.1),(1.2,2.0,1.5)],[(0,1,4,3,6),(1,2,5,4)],(1,1,0),.35,.09,sym=True)
    # back: spine shards, two slab blades, exhaust stacks
    sheet(K,B,ROCK,[(.25,2.35,-1.45),(1.6,2.2,-1.5),(2.45,1.7,-1.3),(2.2,.0,-1.65),(1.0,-1.2,-1.6),(.25,-.6,-1.85),(.3,1.1,-2.0),(1.5,.9,-2.05)],[(0,1,7,6),(1,2,3,7),(6,7,4,5),(7,3,4)],(0,.3,0),.35,.09,sym=True)
    for i,(y,h,z) in enumerate(((1.75,1.0,-1.75),(.75,1.0,-2.1),(-.2,.9,-1.95))): K.hull(B,WARM if i!=1 else RUST,[(-.28,y+h*.4,z+.3),(.28,y+h*.4,z+.3),(-.24,y-h*.6,z+.35),(.24,y-h*.6,z+.35),(0,y+h*.25,z-.25),(0,y-h*.75,z-.45)])
    for s in(1,-1):
        p=np.array([1.25*s,1.2,-1.95]);q=np.array([1.75*s,3.35,-2.35]);bar(K,B,ROCK,p,q,.95,.85,(0,0,1),.85,.85,.16);bar(K,B,FRAME,p+(q-p)*.9,p+(q-p)*1.06,.62,.55,(0,0,1),1,1,.1);bar(K,B,SEAM,p+(q-p)*1.04,p+(q-p)*1.075,.42,.36,(0,0,1),1,1,.03)
        bar(K,B,WARM,p+(q-p)*.62,p+(q-p)*.8,1.05,.95,(0,0,1),.96,.96,.12);K.point('ventL' if s>0 else 'ventR',B,p+(q-p)*1.1)
        for j in range(3): bar(K,B,SEAM,(s*.95,-.15-.32*j,-1.95+.06*j),(s*1.75,.05-.32*j,-1.86+.06*j),.1,.2,(0,0,1),1,1,.03)
    K.point('core',B,(0,.33,2.2));K.point('chest',B,(0,.4,2.6));K.point('back',B,(0,.8,-2.4))
    # waist: ribbed frame with two chevron belly plates and side pistons
    K.lathe('Spine',FRAME,[(1.25,-1.3),(1.5,-1.1),(1.5,-.75),(1.3,-.65),(1.5,-.5),(1.55,-.1),(1.35,0),(1.6,.12),(1.7,.6),(1.4,.9)],'y',(0,0,.05),16,(1.,.85),smooth=False)
    K.lathe('LowerBack',FRAME,[(1.0,-1.1),(1.45,-.9),(1.5,-.4),(1.3,-.3),(1.5,-.15),(1.5,.35),(1.3,.45),(1.45,.6),(1.4,1.1)],'y',(0,0,.05),16,(1.,.85),smooth=False)
    for y,w,b,z in((.05,1.25,'Spine',1.62),(-.25,1.1,'LowerBack',1.6)):
        sheet(K,b,WARM if b=='Spine' else ROCK,[(0,y+.55,z+.1),(w,y+.75,z-.55),(w*.95,y+.15,z-.5),(.45,y-.25,z+.05),(0,y-.62,z+.2),(-.45,y-.25,z+.05),(-w*.95,y+.15,z-.5),(-w,y+.75,z-.55)],[(0,1,2,3,4),(0,4,5,6,7)],(0,y,0),.3,.07)
    for s in(1,-1): piston(K,'Spine',(1.45*s,-1.2,.75),(1.75*s,.6,.8),.2);piston(K,'Spine',(1.3*s,-1.2,-.85),(1.5*s,.7,-1.),.2)
def head(K):
    H='Head';O=(0,.3,-.1)
    K.lathe('Neck',FRAME,[(.7,-.7),(.85,-.5),(.85,-.2),(.7,-.1),(.82,.05),(.82,.4),(.66,.5),(.7,.9)],'y',(0,.05,.1),14,smooth=False);K.ball(H,FRAME,(0,0,-.05),.72,14)
    K.hull(H,FRAME,[(s*x,y,z) for s in(1,-1) for x,y,z in((.62,-.35,.75),(.7,.95,.7),(.6,1.05,-.7),(.72,.0,-.75),(.35,-.5,.8),(.3,.5,1.0))])
    # crown: a low broken wedge, ridge plate swept back over it
    sheet(K,H,ROCK,[(.0,1.12,1.02),(.62,.98,.8),(.86,.72,.35),(.0,1.42,.1),(.62,1.22,-.2),(.92,.72,-.55),(.0,1.2,-.95),(.55,1.02,-.95),(.75,.3,-1.0),(.0,.3,-1.2)],[(0,1,4,3),(1,2,5,4),(3,4,7,6),(4,5,8,7),(6,7,8,9)],O,.2,.05,sym=True)
    K.hull(H,WARM,[(s*x,y,z) for s in(1,-1) for x,y,z in((.13,1.1,1.22),(.17,1.38,.75),(.2,1.55,-.1),(.16,1.45,-.85),(.1,1.5,-1.3),(.2,1.1,.9),(.22,1.2,-.9))])
    # brow: two heavy slabs meeting in a V, far out over the eyes
    sheet(K,H,WARM,[(.04,.66,1.42),(.08,1.0,1.22),(.7,1.12,.92),(1.0,1.02,.45),(1.02,.8,.45),(.76,.82,1.06)],[(0,1,2,5),(2,3,4,5)],(0,.6,0),.3,.05,sym=True)
    # eyes: slanted slits deep in the socket
    K.prism(H,EYE,[(.16,.46),(.66,.64),(.72,.74),(.2,.62)],.1,'z',(0,0,1.0),.02,sym=True)
    # cheeks in two overlapping plates, nose blade
    sheet(K,H,ROCK,[(.14,.36,1.18),(.76,.56,1.0),(.98,.62,.4),(.98,-.05,.35),(.7,-.15,.88),(.3,.02,1.2)],[(0,1,4,5),(1,2,3,4)],O,.25,.05,sym=True)
    K.hull(H,WARM,[(-.12,.62,1.3),(.12,.62,1.3),(-.15,.1,1.1),(.15,.1,1.1),(0,.6,1.42),(0,.12,1.45),(0,-.02,1.35)])
    # jaw: an underbite guard with a broken upper edge, furnace slits behind it
    K.box(H,SEAM,(0,-.12,.98),(.9,.34,.2),.03)
    sheet(K,H,WARM,[(0,.0,1.5),(.17,-.1,1.47),(.3,.12,1.38),(.46,-.08,1.28),(.66,.1,1.0),(.86,.0,.45),(.8,-.42,.3),(.5,-.62,.95),(0,-.68,1.3)],[(0,1,2,3,7,8),(3,4,5,6,7)],(0,-.2,0),.22,.05,sym=True)
    # ear hubs and swept side blades
    K.cyl(H,FRAME,(.98,.42,-.12),.36,.22,'x',14,sym=True);K.cyl(H,RUST,(1.09,.42,-.12),.2,.12,'x',10,sym=True)
    sheet(K,H,ROCK,[(1.02,.95,.2),(1.12,1.25,-.75),(1.1,1.5,-1.5),(1.06,.85,-.85),(1.02,.6,-.3)],[(0,1,3,4),(1,2,3)],(0,.6,-.4),.16,.04,sym=True)
    K.point('eyeL',H,(.44,.6,1.12));K.point('eyeR',H,(-.44,.6,1.12));K.point('jaw',H,(0,-.2,1.6))
def hips(K):
    B='Hips'
    K.hull(B,FRAME,[(s*x,y,z) for s in(1,-1) for x,y,z in((1.3,.9,.7),(1.3,.9,-.8),(1.35,-.2,.6),(1.35,-.2,-.7),(.5,-1.1,.5),(.5,-1.1,-.6))])
    sheet(K,B,ROCK,[(.35,1.05,1.35),(1.55,1.3,.85),(1.8,.6,.75),(1.1,-.25,1.2),(.35,-.1,1.55)],[(0,1,2,3,4)],(0,0,0),.4,.09,sym=True)
    sheet(K,B,WARM,[(0,1.1,1.65),(.5,1.0,1.5),(.42,-.2,1.62),(0,-1.55,1.2),(-.42,-.2,1.62),(-.5,1.0,1.5),(0,-.2,1.78)],[(0,1,2,6),(2,3,6),(0,6,4,5),(4,6,3)],(0,0,0),.4,.08)
    sheet(K,B,RUST,[(0,.75,1.86),(.24,.45,1.78),(0,-.1,1.92),(-.24,.45,1.78)],[(0,1,2,3)],(0,0,0),.16,.04)
    sheet(K,B,ROCK,[(0,1.1,-1.35),(1.4,1.2,-1.05),(1.6,.3,-1.1),(.9,-.8,-1.35),(0,-1.2,-1.25),(0,.1,-1.7)],[(0,1,2,5),(5,2,3,4)],(0,0,0),.35,.08,sym=True)
def arm(K):
    L='LeftArm';n=K.len(L)
    for b in(L,): K.ball(b,FRAME,(0,0,0),1.05,sym=True);rod(K,b,FRAME,(0,0,0),(0,n,0),.55,.5,sym=True);K.ball('LeftForeArm',FRAME,(0,0,0),.78,sym=True);K.cyl('LeftForeArm',FRAME,(0,0,0),.5,2.,'x',14,sym=True)
    piston(K,L,(.1,.7,.62),(.1,2.45,.5),.17,sym=True);piston(K,L,(.1,.7,-.62),(.1,2.45,-.5),.17,sym=True)
    wrap(K,L,WARM,[(-.55,.75),(.45,.95),(1.0,.1),(.45,-.95),(-.55,-.75)],[(1.05,1.0),(1.,[1.9,2.2,2.45,2.2,1.9])],t=.3,sym=True)
    C=[(-.25,1.95),(1.3,1.8),(2.25,.25),(1.35,-1.65),(-.25,-1.8)]
    # pauldron: three broken shells, each tucked under the one above
    cap=[(.55,[-2.0,-2.05,-1.95,-2.0,-1.95],(.35,0)),(.96,[-1.25,-1.45,-1.3,-1.4,-1.2],(.1,0)),(1.02,[.1,.35,-.05,.4,.0]),(1.0,[.35,.95,.3,.9,.3])]
    both(lambda s,**k:wrap(K,s+'Arm',ROCK,C,cap,True,t=.32,bev=.1,**k),R=dict(dmg=(0,1)))
    wrap(K,L,WARM,C,[(.86,-.3),(.94,.6),(.88,[1.0,1.5,.95,1.6,1.0])],t=.28,bev=.09,sym=True);wrap(K,L,ROCK,C,[(.7,.5),(.8,1.2),(.72,[1.5,1.95,2.15,1.9,1.4])],t=.25,bev=.08,sym=True)
    both(lambda s,zone:wrap(K,s+'Arm',zone,C,[(.93,.2),(.955,.72)],t=.1,bev=.02),dict(zone=SEAML),dict(zone=SEAMR))
    K.point('shoulderL','LeftArm',(1.6,-.6,.3));K.point('shoulderR','RightArm',(1.6,-.6,.3));K.point('elbowL','LeftForeArm',(0,0,0));K.point('elbowR','RightForeArm',(0,0,0))
    F='LeftForeArm';E=[(-.35,1.3),(.95,1.15),(1.55,.05),(.95,-1.1),(-.35,-1.2)];I=[(-.1,-1.1),(-1.0,-.75),(-1.1,.7),(-.1,1.15)]
    K.loft(F,FRAME,[[(x*s,y,z*s) for x,z in E+I[1:3]] for y,s in((.3,.6),(.9,.82),(2.6,.9),(3.15,.72))],sym=True)
    both(lambda s,**k:wrap(K,s+'ForeArm',ROCK,E,[(.72,[.35,.1,-.95,.1,.35],(.15,0)),(1.0,[.9,.8,.6,.8,.9]),(1.12,[1.9,2.1,1.75,2.2,1.9])],t=.3,bev=.09,**k),R=dict(dmg=(0,1)))
    wrap(K,F,WARM,E,[(.95,1.5),(1.02,2.4),(1.12,[2.85,3.05,3.3,3.1,2.85])],t=.3,bev=.09,sym=True)
    wrap(K,F,ROCK,I,[(.8,.55),(1.0,1.2),(1.0,2.3),(.9,[2.9,2.7,2.8,2.9])],t=.25,bev=.08,sym=True)
    both(lambda s,zone:wrap(K,s+'ForeArm',zone,E,[(1.03,1.5),(1.05,2.3)],t=.1,bev=.02),dict(zone=SEAML),dict(zone=SEAMR))
def hand(K):
    H='LeftHand'
    K.ball(H,FRAME,(0,0,0),.8,sym=True);rod(K,H,FRAME,(0,-.6,0),(0,.6,0),.7,sym=True);K.box(H,FRAME,(0,.75,0),(1.1,1.3,2.),.2,sym=True)
    sheet(K,H,ROCK,[(.55,-.15,.95),(.62,-.1,-.95),(.62,1.4,-1.12),(.62,1.4,1.12),(.98,.35,.1),(.92,1.3,.05)],[(0,1,4),(1,2,5,4),(3,0,4,5)],(-1,.6,0),.35,.08,sym=True)
    Z=(.84,.29,-.27,-.81);W=(.55,.57,.55,.5)
    for i,(z,w) in enumerate(zip(Z,W)):
        k=dict(sym=True,hand='fist');y=(1.62,1.72,1.68,1.55)[i]
        bar(K,H,ROCK,(.72,y-.08,z),(-.72,y+.02,z),w,.72,(0,1,0),1,.9,.1,**k);bar(K,H,WARM,(-.72,y+.2,z*.98),(-.78,y-1.0,z*.95),w*.95,.5,(1,0,0),1,.9,.08,**k);K.hull(H,WARM,[(.62,y-.32,z-w*.42),(.62,y-.32,z+w*.42),(.62,y+.34,z-w*.42),(.62,y+.34,z+w*.42),(.98,y-.05,z-w*.2),(.98,y-.05,z+w*.2)],**k)
        k['hand']='open';a=math.radians((7,2,-3,-9)[i]);p=np.array([.15,1.35,z]);b=0
        for j,(l,c) in enumerate(((.95,12),(.8,24),(.62,26))):
            b+=c;r=math.radians(b);d=np.array([-math.sin(r),math.cos(r)*math.cos(a),math.cos(r)*math.sin(a)]);u=np.array([math.cos(r),math.sin(r),0]);q=p+d*l*(1,1.1,1.05,.88)[i];K.ball(H,FRAME,p,.25,10,**k);bar(K,H,(ROCK,WARM,ROCK)[j],p+d*.08,q,w*.94*(1-.06*j),.56-.07*j,u,.92,.62 if j==2 else .92,.08,**k);p=q
    k=dict(sym=True,hand='fist');K.ball(H,FRAME,(-.1,.45,1.0),.42,10,**k);bar(K,H,ROCK,(-.05,.35,1.2),(-.55,1.15,1.25),.6,.66,(0,0,1),1,.9,.1,**k);bar(K,H,WARM,(-.6,1.0,1.25),(-1.12,1.4,.35),.56,.5,(0,1,0),.9,.8,.09,**k)
    k['hand']='open';K.ball(H,FRAME,(-.1,.45,1.0),.42,10,**k);bar(K,H,ROCK,(-.1,.4,1.05),(-.4,1.05,1.7),.6,.6,(1,0,0),1,.95,.1,**k);K.ball(H,FRAME,(-.4,1.05,1.7),.26,10,**k);bar(K,H,WARM,(-.4,1.05,1.7),(-.75,1.8,2.0),.54,.5,(1,0,0),.9,.7,.09,**k)
    for s in('L','R'): K.point('fist'+s,{'L':'Left','R':'Right'}[s]+'Hand',(0,1.9,0));K.point('palm'+s,{'L':'Left','R':'Right'}[s]+'Hand',(-.7,.8,0))
def leg(K):
    T='LeftUpLeg';n=K.len(T);K.ball(T,FRAME,(0,0,0),1.0,sym=True);rod(K,T,FRAME,(0,0,0),(0,n,0),.75,.62,12,sym=True)
    C=[(-.8,.1),(-.7,.95),(.25,1.35),(1.15,.85),(1.4,-.2),(.9,-1.15),(-.2,-1.25)]
    wrap(K,T,ROCK,C,[(.85,[1.25,1.0,.5,.3,.1,.5,1.1]),(1.0,1.6),(.9,[2.6,3.0,3.35,3.1,2.9,2.9,2.7])],t=.35,bev=.09,sym=True)
    wrap(K,T,WARM,C[1:6],[(.75,2.2),(.86,3.0),(.8,[3.45,3.7,3.5,3.4,3.3])],t=.25,bev=.07,sym=True)
    sheet(K,T,WARM,[(1.35,-.75,.55),(1.35,-.75,-.75),(1.85,.4,-1.05),(1.85,.4,.85),(1.6,1.75,.45),(1.55,1.5,-.5),(1.6,2.3,-.1)],[(0,1,2,3),(3,2,5,6,4)],(0,.5,0),.3,.09,sym=True)
    G='LeftLeg';n=K.len(G);K.ball(G,FRAME,(0,0,0),.88,sym=True);K.cyl(G,FRAME,(0,0,0),.6,2.1,'x',14,sym=True);K.cyl(G,WARM,(1.02,0,0),.42,.2,'x',12,sym=True)
    K.loft(G,FRAME,[[(x*s,y,z*s) for x,z in((-.8,-.6),(-.7,.6),(0,.95),(.8,.6),(.9,-.6),(0,-1.0))] for y,s in((.2,.75),(1.3,1.),(3.,1.),(4.4,.8))],sym=True)
    A=[(-1.0,-.35),(-.9,.75),(.05,1.4),(1.05,.75),(1.2,-.35)];R=[(1.12,-.25),(1.0,-1.05),(.05,-1.5),(-.9,-1.05),(-.95,-.25)]
    wrap(K,G,ROCK,A,[(.8,[.75,.45,.35,.45,.75]),(1.0,1.4),(1.12,2.8),(1.32,[3.75,3.6,4.15,3.6,3.8],(0,-.05))],t=.35,bev=.09,sym=True)
    wrap(K,G,WARM,R,[(.8,[1.,.75,.65,.75,1.]),(1.08,1.6),(1.02,2.9),(1.05,[3.6,3.9,3.5,3.9,3.6])],t=.3,bev=.09,sym=True)
    sheet(K,G,WARM,[(0,-1.2,1.05),(.75,-.55,1.0),(.85,.4,1.1),(0,1.15,1.6),(-.75,.4,1.1),(-.7,-.55,1.0),(.03,-.1,1.65)],[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],(0,0,0),.4,.09,sym=True)
    K.point('kneeL','LeftLeg',(0,0,1.6));K.point('kneeR','RightLeg',(0,0,1.6))
def foot(K):
    F='LeftFoot';K.ball(F,FRAME,(0,0,0),.85,sym=True);X=((1,1.12),(-1,.95))
    K.hull(F,FRAME,[(s*w*x,y,z) for s,w in X for x,y,z in((.95,-.86,-1.35),(1.1,-.86,1.6),(.95,-.55,-1.4),(1.1,-.5,1.6))],sym=True)
    K.hull(F,ROCK,[(s*w*x,y,z) for s,w in X for x,y,z in((1.0,-.68,.1),(1.15,-.68,1.5),(.6,.28,.15),(.62,.1,.7),(.95,-.3,1.5))],sym=True)
    K.hull(F,WARM,[(s*w*x,y,z) for s,w in X for x,y,z in((1.05,-.7,-1.5),(1.05,-.7,-.1),(.7,.25,-.95),(.75,.3,-.3),(.6,.1,-1.35))],sym=True)
    T='LeftToeBase'
    for i,(x,w,l,h) in enumerate(((-.78,.72,1.35,.62),(.0,.86,1.75,.8),(.82,.72,1.3,.62))):
        K.hull(T,(ROCK,WARM,ROCK)[i],[(x+s*w/2*a,y,z) for s in(1,-1) for a,y,z in((1,-.41,-.2),(1,-.41,l*.75),(.7,-.41,l),(.75,-.41+h,-.15),(.8,-.41+h*.85,l*.45),(.6,-.3,l),(1,-.41+h*.6,-.2),(1,-.41+h*.45,l*.6))],sym=True)
    K.box(T,FRAME,(0,-.2,-.1),(2.1,.4,.9),.1,sym=True)
