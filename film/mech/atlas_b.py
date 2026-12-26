"""ARGENT: tall blade-knight in bare polished steel. Main lines run in falling V's: brow, breastplate, tassets, knees, sabatons; everything pointed trails backwards.
blades: tags bladeL / bladeR (intact, slid out), bladeL_broken / bladeR_broken (snapped stubs). OFF lists the tags that are normally hidden (a.shown={'bladeR'} reveals them)."""
import numpy as np,math
from scipy.spatial import ConvexHull
from scipy.interpolate import PchipInterpolator
SCALE=1.0
JOINTS={'LeftArm':(.45,.1,0),'LeftForeArm':(.12,-.13,0),'LeftHand':(.10,-.1,.12),'Neck':(0,-.35,.35)}
OFF={'bladeL','bladeR','bladeL_broken','bladeR_broken'}
ST,DK,GL,EY,GM,MS,EH,EB,BL=1,2,3,4,5,6,7,8,9
ZONES={ST:dict(kind='steel',col=('#eef4f8','#a3b1be','#4c5665')),   # polished steel
 MS:dict(kind='steel',col=('#c3ced7','#7f8d9b','#3c4552')),          # brushed second plate
 GM:dict(kind='steel',col=('#7f8c9b','#4a5463','#272d38')),          # gunmetal
 DK:dict(kind='dark',col=('#343340','#22212b','#14131a')),           # hydraulic frame
 BL:dict(kind='steel',col=('#ffffff','#c9d6e0','#66758a')),          # blade steel
 GL:dict(kind='glow',group='core',col=('#ff5a44','#ff2418','#4a1518')),
 EY:dict(kind='glow',group='eyes',col=('#ff3426','#ff1c14','#2c1216')),EH:dict(kind='glow',group='eyes',col=('#ffd9cc','#ff4030','#3a1518')),
 EB:dict(kind='glow',group='eyes',col=('#ff5a40','#ff2418','#2c1216'))}  # EB: the bared left eye (level 2+), film may flicker it with glow={8:..}
# ---- surface helpers -------------------------------------------------------------------------------------------------
A3=lambda p:np.asarray(p,float)
nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def dens(P,n,hard=()):
    """refine control rows along axis 0 with a monotone curve, keeping the rows listed in hard as real creases. n samples per control span"""
    P=A3(P);m=len(P)
    if n<=1 or m<3: return P if m<3 or n<=1 else P
    cuts=[0]+[c for c in sorted(hard) if 0<c<m-1]+[m-1];out=[]
    for a,b in zip(cuts,cuts[1:]):
        q=np.linspace(a,b,(b-a)*n+1);S=PchipInterpolator(np.arange(a,b+1),P[a:b+1],axis=0)(q) if b-a>1 else P[a]+(P[b]-P[a])*(q-a).reshape((-1,)+(1,)*(P.ndim-1))/(b-a);out.append(S if not out else S[1:])
    return np.concatenate(out)
class Sk:
    """the sketcher: puts creased-smooth solids on the Kit. side: 'B' both, 'C' centre, 'L'/'R' one side only (always given in LEFT coordinates)"""
    def __init__(s,K): s.K=K
    def put(s,bone,z,V,F,side='B',ang=32,**k):
        V=A3(V);F=[tuple(int(v) for v in f) for f in F];fn=[]
        for f in F: q=V[list(f)];fn.append(np.cross(q-q[0],np.roll(q,-1,0)-q[0]).sum(0))
        fn=nrm(A3(fn));ca=math.cos(math.radians(ang));ed={};par={(i,v):(i,v) for i,f in enumerate(F) for v in f}
        def fi(x):
            while par[x]!=x: x=par[x]
            return x
        for i,f in enumerate(F):
            for a,b in zip(f,f[1:]+f[:1]) if isinstance(f,tuple) else zip(f,list(f[1:])+[f[0]]):
                e=(min(a,b),max(a,b))
                if e in ed:
                    j=ed[e]
                    if fn[i]@fn[j]>ca:
                        for v in e: x,y=fi((i,v)),fi((j,v));par[x]=y
                else: ed[e]=i
        ids={};W=[];G=[]
        for i,f in enumerate(F):
            g=[]
            for v in f:
                r=fi((i,v))
                if r not in ids: ids[r]=len(W);W.append(V[v])
                g.append(ids[r])
            G.append(tuple(g))
        W=A3(W);k['smooth']=True
        if side=='R':
            if 'Left' in bone:
                bone=bone.replace('Left','Right')
                if 'Foot' in bone or 'Toe' in bone: W=W*[-1,1,1]
            else: W=W*[-1,1,1]
        s.K.add(bone,z,W,G,sym=side=='B',**k)
    def thick(s,bone,z,V,N,F,t=.2,b=.05,full=False,**k):
        """give an open sheet (vertices, outward normals, faces) a thickness and a chamfered rim"""
        V,N=A3(V),nrm(A3(N));E={}
        for f in F:
            for a,c in zip(f,f[1:]+f[:1]): E[(a,c)]=1
        rim=[e for e in E if (e[1],e[0]) not in E];nx={a:c for a,c in rim};ids=sorted({v for e in rim for v in e});T=np.zeros_like(V);cen={}
        for a,c in rim: d=np.cross(V[c]-V[a],(N[a]+N[c])/2);d/=np.linalg.norm(d)+1e-9;T[a]+=d;T[c]+=d
        # d must point away from the sheet
        f0=next(f for f in F if any((a,c) in E and (c,a) not in E for a,c in zip(f,f[1:]+f[:1])));m=V[list(f0)].mean(0);a,c=next((a,c) for a,c in zip(f0,f0[1:]+f0[:1]) if (c,a) not in E);d=np.cross(V[c]-V[a],(N[a]+N[c])/2);sg=1 if d@((V[a]+V[c])/2-m)>0 else -1
        T=nrm(T)*sg;n=len(V);ix={v:i for i,v in enumerate(ids)};I=A3(V[ids]);P=[V,I+T[ids]*b-N[ids]*b,I+T[ids]*b*.6-N[ids]*t];r=len(ids);G=[tuple(f) for f in F]
        for a,c in rim: G+=[(c,a,n+ix[a],n+ix[c]),(n+ix[c],n+ix[a],n+r+ix[a],n+r+ix[c])]
        if full:
            P.append(V-N*t);o=n+2*r;q={v:(n+r+ix[v] if v in ix else o+v) for v in range(n)};G+=[tuple(q[v] for v in f)[::-1] for f in F]
        else:
            left=dict(nx)
            while left:
                a=next(iter(left));lp=[]
                while a in left: lp.append(a);a=left.pop(a)
                if len(lp)>2: G.append(tuple(n+r+ix[v] for v in lp)[::-1])
        s.put(bone,z,np.concatenate(P),G,**k)
    def plate(s,bone,z,G,out=(0,0,1),t=.2,b=.05,du=2,dv=2,hu=(),hv=(),cut=None,**k):
        """armour plate through a control grid G[row][column]; hu / hv: columns / rows that stay creased. cut(P)->keep mask makes a torn edge. returns (P,N) for on()"""
        P=dens(G,dv,hv);P=dens(P.swapaxes(0,1),du,hu).swapaxes(0,1);r,c=P.shape[:2];N=nrm(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));N=N if (N.reshape(-1,3).sum(0)@A3(out))>0 else -N
        F=[(i*c+j,i*c+j+1,(i+1)*c+j+1,(i+1)*c+j) for i in range(r-1) for j in range(c-1)];V=P.reshape(-1,3)
        if cut is not None:
            H=[]
            for n,f in enumerate(F):
                for q in((f[:3],(f[0],f[2],f[3])) if n%2 else ((f[0],f[1],f[3]),f[1:])):
                    if cut(V[list(q)].mean(0)): H.append(q)
            F=H;u=sorted({v for f in F for v in f});m={v:i for i,v in enumerate(u)};s.thick(bone,z,V[u],N.reshape(-1,3)[u],[tuple(m[v] for v in f) for f in F],t,b,True,**k)
        else: s.thick(bone,z,V,N.reshape(-1,3),F,t,b,**k)
        return P,N
    def wrap(s,bone,z,ang,y0,y1,R,ctr=((0,0),(0,0)),vs=None,**k):
        """plate round a limb. ang: degrees per column (0 front, 90 outside, 180 back); y0,y1 start and end along the bone per column; R[row][column] radii (row values may be scalars times a column profile); ctr axis (x,z) at start and end"""
        R=A3(R);n=len(R);vs=np.linspace(0,1,n) if vs is None else A3(vs);a=np.radians(A3(ang));y0,y1=A3(y0)*np.ones(len(a)),A3(y1)*np.ones(len(a));C0,C1=A3(ctr[0]),A3(ctr[1]);G=np.zeros((n,len(a),3))
        for i,v in enumerate(vs): c=C0+(C1-C0)*v;G[i]=np.stack([c[0]+np.sin(a)*R[i],y0+(y1-y0)*v,c[1]+np.cos(a)*R[i]],1)
        am=a.mean();return s.plate(bone,z,G,out=(math.sin(am),0,math.cos(am)),**k)
    def on(s,S,u,v,lift=0.):
        """point on a finished plate: u across the columns 0..1, v down the rows 0..1"""
        P,N=S;r,c=P.shape[:2];x,y=min(max(u,0),1)*(c-1),min(max(v,0),1)*(r-1);i,j=min(int(y),r-2),min(int(x),c-2);f,g=y-i,x-j;L=lambda Q:(Q[i,j]*(1-g)+Q[i,j+1]*g)*(1-f)+(Q[i+1,j]*(1-g)+Q[i+1,j+1]*g)*f;return L(P)+L(N)*lift
    def patch(s,bone,z,S,q,n=(2,3),lift=.05,t=.12,b=.03,**k):
        """raised panel on a plate: q four (u,v) corners"""
        q=A3(q);G=[[s.on(S,*((q[0]*(1-x)+q[1]*x)*(1-y)+(q[3]*(1-x)+q[2]*x)*y),lift) for x in np.linspace(0,1,n[1]+1)] for y in np.linspace(0,1,n[0]+1)];return s.plate(bone,z,G,out=S[1].reshape(-1,3).mean(0),t=t,b=b,du=1,dv=1,**k)
    def seam(s,bone,z,S,uv,w=.05,lift=.02,taper=False,**k):
        """thin line (panel gap, slot, scratch, crack) lying on a plate"""
        P=A3([s.on(S,u,v) for u,v in uv]);N=nrm(A3([s.on(S,u,v,1.) for u,v in uv])-P);s.wire(bone,z,P,N,w,lift,taper,**k)
    def wire(s,bone,z,P,N,w=.05,lift=.02,taper=False,d=.06,**k):
        P=A3(P);N=A3(N)*np.ones_like(P);T=nrm(np.gradient(P,axis=0));B=np.cross(N,T);m=len(P);R=[]
        for i in range(m): h=w/2*((1-.94*abs(2*i/(m-1)-1)**1.5) if taper else 1);R.append([P[i]-B[i]*h-N[i]*d,P[i]+B[i]*h-N[i]*d,P[i]+B[i]*h+N[i]*lift,P[i]-B[i]*h+N[i]*lift])
        s.loft(bone,z,R,**k)
    def loft(s,bone,z,R,du=1,dv=1,hu=(),hv=(),**k):
        """closed skin through rings"""
        R=dens(R,dv,hv);R=R if du==1 else np.stack([dens(np.concatenate([r,r[:1]]),du,hu)[:-1] for r in R]);m=R.shape[1];P=R.reshape(-1,3);n=len(R);F=[(a*m+i,a*m+(i+1)%m,(a+1)*m+(i+1)%m,(a+1)*m+i) for a in range(n-1) for i in range(m)]+[tuple(range(m))[::-1],tuple(range(len(P)-m,len(P)))];s.put(bone,z,P,F,**k)
    def limb(s,bone,z,rows,prof,**k):
        """closed tube along y: rows (y,cx,cz,rx,rz), prof closed unit outline [(x,z)...]"""
        p=A3(prof);s.loft(bone,z,[np.stack([r[1]+p[:,0]*r[3],np.full(len(p),r[0]),r[2]+p[:,1]*r[4]],1) for r in rows],**k)
    def hull(s,bone,z,pts,side='B',half=False,**k):
        """convex block; half=True adds the mirror image of the points (for centre parts)"""
        P=A3(pts)
        if half: P=np.concatenate([P,P*[-1,1,1]]);side='C'
        h=ConvexHull(P);F={}
        for t,e in zip(h.simplices,h.equations): F.setdefault(tuple(np.round(e,3)),set()).update(int(x) for x in t)
        out=[]
        for e,ids in F.items(): ids=list(ids);n=A3(e[:3]);c=P[ids].mean(0);u=nrm(P[ids[0]]-c);v=np.cross(n,u);out.append(tuple(sorted(ids,key=lambda i:math.atan2((P[i]-c)@v,(P[i]-c)@u))))
        s.put(bone,z,P,out,side=side,**k)
    def slab(s,bone,z,pts,n,t=.1,b=.04,**k):
        """flat bevelled plate: 3D outline (roughly planar), normal n, thickness t. good for blades and fins"""
        P=A3(pts);n=nrm(A3(n));c=P.mean(0);I=[]
        for i in range(len(P)): a=nrm(P[i]-P[i-1]);d=nrm(P[(i+1)%len(P)]-P[i]);u=np.cross(n,a);w=np.cross(n,d);m=nrm(u+w);I.append(m/max(.4,m@u))
        I=A3(I);ar=sum(np.cross(P[i]-c,P[(i+1)%len(P)]-c)@n for i in range(len(P)));I=I if ar>0 else -I
        s.loft(bone,z,[P+I*b-n*t/2,P-n*(t/2-b),P+n*(t/2-b),P+I*b+n*t/2],**k)
    def edge(s,bone,z,sp,L,R,n,t=.12,**k):
        """sword-like blade: spine points sp, left and right edge points L,R (same count), diamond section of thickness t"""
        sp,L,R=A3(sp),A3(L),A3(R);n=nrm(A3(n));T=t*np.linspace(1,.35,len(sp))[:,None]/2;s.loft(bone,z,np.stack([L,sp+n*T,R,sp-n*T],1),ang=12,**k)
    def rod(s,bone,z,a,c,r,seg=8,r2=None,**k):
        a,c=A3(a),A3(c);d=nrm(c-a);u=nrm(np.cross(d,[.3,.2,.93]));w=np.cross(d,u);t=np.linspace(0,2*np.pi,seg,False)[:,None];O=np.cos(t)*u+np.sin(t)*w;r2=r if r2 is None else r2;s.loft(bone,z,[a+O*r,c+O*r2],ang=60,**k)
def build(K):
    s=Sk(K);torso(s);head(s);arm(s);hand(s);leg(s);foot(s);points(K)
SOLE_=-.86;BX=.62
def points(K):
    L=K.len('LeftForeArm');K.point('eyeL','Head',(.36,.60,.86));K.point('eyeR','Head',(-.36,.60,.86));K.point('core','Spine1',(0,.1,2.4))
    for q,x in(('L',1),('R',-1)):
        S='Left' if x>0 else 'Right';K.point('thrust'+q,'Spine1',(.95*x,-.75,-1.5));K.point('foot'+q,S+'Foot',(.1*x,SOLE_,.7));K.point('heel'+q,S+'Foot',(0,SOLE_,-.95));K.point('knee'+q,S+'Leg',(0,.1,1.2))
        K.point('fist'+q,S+'Hand',(0,1.1,0));K.point('elbow'+q,S+'ForeArm',(0,-.2,-.6));K.point('shoulder'+q,S+'Arm',(.9,-.3,0));K.point('blade'+q+'0',S+'ForeArm',(BX,L+.6,.0));K.point('blade'+q+'1',S+'ForeArm',(BX,L+5.0,.3))
def torso(s):
    # --- frame
    s.hull('Spine1',DK,[(1.9,1.25,-.5),(1.9,1.2,.9),(1.7,-.4,-.6),(1.6,-.4,1.2),(.6,-1.5,-.4),(.6,-1.5,1.0),(.5,1.6,1.2),(.5,1.6,-.6),(2.1,.5,.1)],half=True)
    s.K.ball('Spine',DK,(0,.25,.1),1.12,16);s.K.ball('LowerBack',DK,(0,.2,.12),1.1,16);s.K.ball('Hips',DK,(0,.15,-.05),1.15,16)
    oct=[(0,1),(.62,.86),(1,.25),(.95,-.4),(.55,-.95),(0,-1),(-.55,-.95),(-.95,-.4),(-1,.25),(-.62,.86)]
    s.limb('Spine',DK,[(.35,0,.1,1.0,.95),(.62,0,.1,1.14,1.1),(.92,0,.1,1.14,1.1),(1.1,0,.1,1.0,.9)],oct,side='C',ang=50)
    s.limb('Spine',DK,[(-.62,0,.1,.98,.95),(-.4,0,.1,1.1,1.08),(-.05,0,.1,1.1,1.08),(.15,0,.1,.98,.95)],oct,side='C',ang=50)
    s.limb('LowerBack',DK,[(-.5,0,.1,1.0,.95),(-.25,0,.1,1.14,1.1),(.15,0,.1,1.12,1.1),(.38,0,.1,1.0,.95)],oct,side='C',ang=50)
    # chevron belly lames and side pistons
    for b,y,w,z in(('Spine',.86,.74,1.27),('Spine',-.12,.66,1.25),('LowerBack',.1,.6,1.27)):
        s.plate(b,GM,[[(0,y+.12,z),(w*.55,y+.26,z-.1),(w,y+.42,z-.38)],[(0,y-.36,z+.04),(w*.5,y-.18,z-.08),(w*.92,y+.04,z-.36)]],t=.14,b=.04)
    s.rod('Spine',GM,(.98,-.5,.55),(1.12,.95,.62),.13);s.rod('Spine',MS,(.93,-1.1,.5),(1.05,.4,.58),.07)
    s.rod('Spine',GM,(.9,-.5,-.6),(1.05,.95,-.62),.13);s.rod('Spine',MS,(.86,-1.1,-.55),(1.0,.4,-.6),.07)
    # --- red slit: a sword of light down the keel
    s.hull('Spine1',GL,[(0,1.05,2.0),(.15,.55,2.22),(.12,-.3,2.42),(0,-1.45,1.92),(0,.55,2.3),(0,-.25,2.5),(0,0,1.5)],half=True,ang=5)
    # --- cuirass (under plate) and breastplate (upper plate)
    C=s.plate('Spine1',MS,[[(.17,.3,2.2),(.85,.35,1.98),(1.55,.4,1.45),(1.98,.45,.55)],[(.17,-.5,2.22),(.72,-.45,1.9),(1.32,-.4,1.35),(1.68,-.35,.45)],[(.13,-1.2,1.95),(.5,-1.15,1.68),(.95,-1.02,1.2),(1.3,-.95,.45)],[(.04,-2.0,1.62),(.24,-1.8,1.48),(.55,-1.5,1.16),(.95,-1.3,.6)]],t=.24,b=.05)
    B=s.plate('Spine1',ST,[[(.42,1.55,1.5),(1.0,1.68,1.28),(1.6,1.62,.95),(2.05,1.45,.5)],[(.27,.95,2.18),(1.0,1.05,2.02),(1.78,1.02,1.55),(2.3,.95,.8)],[(.2,.3,2.52),(.95,.45,2.32),(1.8,.62,1.72),(2.36,.68,.8)],[(.18,-.5,2.62),(.8,-.08,2.3),(1.6,.3,1.66),(2.2,.48,.75)]],t=.3,b=.07,hv=(2,))
    s.patch('Spine1',ST,B,[(.42,.14),(.86,.14),(.82,.5),(.36,.5)],lift=.05)
    s.wire('Spine1',GL,[(.24,-.68,2.44),(.62,-.42,2.2),(1.1,-.12,1.88)],[(.1,-.3,1),(.3,-.3,1),(.5,-.3,1)],.10,.03,True)
    s.seam('Spine1',GM,C,[(.35,.42),(.62,.5),(.95,.46)],.05);s.seam('Spine1',GM,C,[(.4,.62),(.62,.68),(.95,.66)],.05)
    # flank ribs
    for i in range(3): y=.15-.42*i;w=1.98-.2*i;s.hull('Spine1',GM,[(w-.02,y+.14,.55),(w-.02,y-.12,.5),(w-.12,y+.2,-.55),(w-.12,y-.06,-.6),(w-.4,y+.1,.5),(w-.4,y+.1,-.5)])
    # --- gorget
    s.plate('Spine1',GM,[[(.0,2.0,1.62),(.5,2.12,1.4),(.86,2.3,.9),(.8,2.42,.3),(.35,2.45,-.12)],[(.0,1.42,1.95),(.62,1.52,1.62),(1.12,1.72,.95),(1.05,1.78,.1),(.45,1.7,-.5)]],out=(.5,.5,.8),t=.14,full=True)
    # --- back: spine column, shoulder blades, thruster packs, folded fins
    for i in range(4): y=1.35-.62*i;s.hull('Spine1',GM,[(.2,y+.24,-1.12+.07*i),(.12,y+.1,-1.5+.09*i),(.2,y-.26,-1.1+.07*i),(.26,y,-.7)],half=True)
    s.plate('Spine1',ST,[[(.3,1.72,-.55),(1.0,1.85,-.45),(1.75,1.7,-.2),(2.15,1.45,.1)],[(.34,.9,-1.22),(1.1,1.05,-1.25),(1.9,1.0,-.85),(2.3,.9,-.2)],[(.3,-.1,-1.2),(.95,-.2,-1.15),(1.6,.1,-.8),(2.05,.35,-.2)]],out=(.2,.2,-1),t=.2)
    s.plate('Spine1',MS,[[(.26,.1,-1.0),(.9,.0,-.98),(1.7,.2,-.55)],[(.22,-.7,-.98),(.75,-.75,-.92),(1.4,-.5,-.5)],[(.1,-1.6,-.8),(.4,-1.45,-.78),(.95,-1.15,-.45)]],out=(.2,0,-1),t=.2)
    s.hull('Spine1',GM,[(.5,1.1,-1.2),(1.35,1.1,-1.1),(.55,.95,-1.75),(1.25,.95,-1.68),(.55,-.35,-1.1),(1.35,-.3,-1.0),(.6,-.3,-1.85),(1.3,-.25,-1.75)])
    s.K.lathe('Spine1',DK,[(.3,.25),(.36,.1),(.44,-.35),(.5,-.5),(.42,-.5),(.3,-.2)],'y',(.95,-.25,-1.48),14,sym=True)
    s.K.lathe('Spine1',MS,[(.42,.0),(.47,-.12),(.42,-.2)],'y',(.95,-.32,-1.48),14,sym=True)
    s.K.cyl('Spine1',GL,(.95,-.62,-1.48),.3,.1,'y',12,.02,sym=True)
    fin(s)
    # --- pelvis
    s.hull('Hips',DK,[(1.05,.55,-.8),(1.05,.6,.7),(1.25,-.1,-.75),(1.2,-.1,.7),(.3,-1.05,-.5),(.3,-1.05,.55),(.5,.8,.8),(.5,.8,-.9)],half=True)
    s.plate('Hips',GM,[[(.0,.62,1.1),(.6,.78,.98),(1.12,.95,.5),(1.25,1.0,-.1)],[(.0,.1,1.22),(.62,.3,1.06),(1.24,.52,.55),(1.42,.6,-.1)]],out=(.4,0,1),t=.2)
    s.plate('Hips',ST,[[(0,.42,1.34),(.36,.52,1.2),(.7,.68,1.0)],[(0,-.3,1.42),(.32,-.2,1.22),(.6,.05,1.0)],[(0,-1.5,1.12),(.08,-1.36,1.08),(.17,-1.2,1.02)]],t=.2,b=.05)
    s.hull('Hips',GL,[(0,.22,1.42),(.07,.0,1.43),(0,-.4,1.44),(0,0,1.2)],half=True)
    s.plate('Hips',ST,[[(.72,.72,.86),(1.2,.92,.5),(1.4,1.0,-.1),(1.3,.95,-.6)],[(.95,.0,.98),(1.5,.15,.6),(1.75,.3,-.1),(1.62,.3,-.75)],[(1.3,-.55,.75),(1.72,-.6,.35),(1.95,-.55,-.2),(1.85,-.35,-.95)]],out=(1,0,.2),t=.18,full=True)
    s.plate('Hips',MS,[[(0,.75,-1.0),(.5,.8,-.98),(1.1,.85,-.7)],[(0,-.1,-1.28),(.5,.0,-1.2),(1.15,.2,-.85)],[(0,-1.2,-.95),(.25,-.95,-.95),(.75,-.5,-.85)]],out=(0,0,-1),t=.2)
def fin(s):
    # two folded blades per side, like the closed wings of a falcon
    s.slab('Spine1',GM,[(.62,1.35,-1.55),(1.2,1.25,-1.6),(1.72,.2,-1.75),(1.95,-2.2,-1.9),(1.35,-.9,-1.85),(.75,.2,-1.75)],(.25,0,-1),.12)
    s.edge('Spine1',ST,[(1.0,1.85,-1.72),(1.35,.7,-2.02),(1.5,-1.0,-2.12),(1.62,-3.1,-1.95)],[(.75,1.9,-1.66),(.86,.7,-1.86),(1.12,-1.0,-1.98),(1.62,-3.12,-1.94)],[(1.5,1.7,-1.62),(1.98,.6,-1.78),(1.86,-1.1,-1.95),(1.63,-3.12,-1.96)],(.2,0,-1),.3)
    s.rod('Spine1',DK,(.95,.9,-1.3),(1.25,.9,-1.95),.2)
def head(s):
    s.K.ball('Neck',DK,(0,.0,-.05),.62,14);s.K.cyl('Neck',DK,(0,.3,.1),.46,1.1,'y',14);s.K.cyl('Neck',GM,(0,.28,.1),.53,.14,'y',14);s.K.ball('Head',DK,(0,-.05,-.1),.5,14)
    for x,z in((.36,.42),(.4,-.25)): s.rod('Neck',GM,(x*1.25,-.2,z),(x,.75,z*1.1),.09)
    s.hull('Head',DK,[(.52,.0,.35),(.52,1.0,.35),(.5,0,-.6),(.55,.95,-.6),(.3,.95,.72),(.42,.35,.62),(.2,-.25,.75),(.15,.45,.86),(.15,.75,.86),(.3,-.2,-.5)],half=True)
    eye(s,'B',None)
    # brow
    BW=s.plate('Head',ST,[[(0,1.34,.5),(.3,1.27,.46),(.56,1.12,.22),(.7,1.0,-.12)],[(0,1.05,.96),(.32,1.06,.82),(.62,1.03,.46),(.78,1.02,.02)],[(0,.54,1.24),(.34,.72,.98),(.66,.90,.58),(.86,1.06,.0)]],out=(.3,.6,1),t=.2,b=.045,du=2,dv=2,hv=(1,),full=True)
    s.plate('Head',GM,[[(0,1.2,.84),(.1,1.17,.82)],[(0,.8,1.17),(.11,.82,1.1)],[(0,.5,1.31),(.05,.54,1.27)]],t=.16,b=.03)
    # skull
    s.plate('Head',ST,[[(0,1.26,.56),(.34,1.2,.46),(.6,1.05,.2),(.72,.62,.1)],[(0,1.52,.0),(.38,1.4,-.05),(.68,1.05,-.15),(.76,.5,-.15)],[(0,1.36,-.66),(.36,1.24,-.62),(.62,.92,-.52),(.7,.4,-.48)],[(0,.75,-1.02),(.34,.68,-.93),(.54,.45,-.74),(.6,.12,-.6)],[(0,.05,-.98),(.3,.02,-.88),(.46,-.06,-.68),(.52,-.18,-.5)]],out=(.2,1,-.3),t=.14,b=.04)
    # mask, jaw, grille
    M=s.plate('Head',ST,[[(0,.44,1.13),(.12,.41,1.05),(.34,.5,.86),(.6,.64,.58),(.72,.68,.3)],[(0,.22,1.2),(.13,.2,1.08),(.34,.22,.87),(.58,.28,.6),(.7,.32,.3)],[(0,-.06,1.2),(.12,-.05,1.08),(.32,.02,.87),(.54,.1,.6),(.66,.14,.3)]],out=(.3,0,1),t=.14,b=.035,hu=(1,),dv=1)
    s.seam('Head',DK,M,[(.62,.35),(.8,.2),(.93,.15)],.035)
    J=s.plate('Head',GM,[[(0,-.02,1.13),(.12,.0,1.02),(.32,.04,.82),(.54,.12,.55)],[(0,-.3,1.12),(.11,-.28,1.0),(.27,-.22,.8),(.44,-.12,.52)],[(0,-.56,.98),(.08,-.54,.92),(.2,-.46,.74),(.34,-.34,.5)]],out=(.3,0,1),t=.16,b=.035,hu=(1,),dv=1)
    for u in(.42,.56,.7): s.seam('Head',DK,J,[(u,.12),(u+.05,.45),(u+.04,.8)],.05)
    cheek(s,'B',None)
    # ear drum and temple vanes
    s.K.cyl('Head',GM,(.76,.42,-.12),.27,.2,'x',14,.05,sym=True);s.K.cyl('Head',DK,(.86,.42,-.12),.15,.1,'x',12,.03,sym=True)
    s.edge('Head',ST,[(.86,.62,.02),(.94,.95,-.6),(1.02,1.5,-1.55)],[(.84,.78,.12),(.92,1.12,-.5),(1.02,1.52,-1.56)],[(.84,.36,-.15),(.92,.72,-.8),(1.02,1.49,-1.57)],(1,0,0),.12)
    # crest: three vanes of a half-closed fan
    for i,(z0,y0,tz,ty,w) in enumerate(((.62,1.24,-1.75,2.45,.30),(-.1,1.45,-1.95,1.88,.26),(-.62,1.22,-1.85,1.3,.22))):
        s.edge('Head',(ST,MS,GM)[i],[(0,y0-.05,z0-.12),(0,(y0+ty)/2+.18,(z0+tz)/2-.1),(0,ty,tz)],[(0,y0+.06,z0+.18),(0,(y0+ty)/2+.18+w,(z0+tz)/2+.05),(0,ty+.02,tz)],[(0,y0-.35,z0-.55),(0,(y0+ty)/2-w*.7,(z0+tz)/2-.25),(0,ty-.02,tz)],(1,0,0),.16,side='C')
def eye(s,side,dmg):
    f=lambda x:1.02-.62*x;Q=[(.13,.455),(.15,.60),(.36,.70),(.63,.80),(.58,.67),(.36,.54)];s.hull('Head',EY,[(x,y,f(x)-.06) for x,y in Q]+[(x,y,f(x)-.3) for x,y in Q],side=side,dmg=dmg)
    Q=[(.2,.525),(.36,.60),(.5,.675),(.36,.635)];s.hull('Head',EH,[(x,y,f(x)-.035) for x,y in Q]+[(x,y,f(x)-.2) for x,y in Q],side=side,dmg=dmg)
def cheek(s,side,dmg):
    s.slab('Head',MS,[(.80,.62,.12),(.78,.1,-.2),(.66,-.3,.35),(.42,-.74,1.0),(.62,-.05,.86),(.76,.36,.5)],(.88,-.1,.45),.12,.035,side=side,dmg=dmg)
def arm(s):
    A='LeftArm';F='LeftForeArm';L=s.K.len(F)
    s.K.ball(A,DK,(0,0,0),.86,16,sym=True);s.K.cyl('LeftShoulder',DK,(0,1.7,0),.62,1.7,'y',14,sym=True)
    s.K.cyl('LeftShoulder',GM,(0,1.95,0),.7,.22,'y',14,sym=True)
    hexa=[(0,1),(.75,.72),(1,0),(.75,-.72),(0,-1),(-.75,-.72),(-1,0),(-.75,.72)]
    s.limb(A,DK,[(.3,0,0,.55,.58),(1.2,0,0,.56,.6),(2.75,0,0,.42,.46)],hexa,ang=50)
    s.wrap(A,GM,[-60,0,45,90,150,210],[1.0,.9,.8,.7,.8,1.0],[2.1,2.25,2.35,2.45,2.3,2.1],[[.62,.72,.74,.72,.7,.64],[.64,.76,.76,.74,.72,.64],[.5,.56,.58,.56,.55,.52]],t=.14,b=.04)
    # pauldron: hooked shell over a lower lame, its point swept up and back
    s.wrap(A,MS,[-50,0,50,95,140,185],[.0,.0,.0,.0,.0,.0],[1.15,1.35,1.55,1.68,1.5,1.2],[[1.05,1.14,1.16,1.16,1.14,1.05],[1.0,1.12,1.18,1.18,1.12,1.0],[.82,.95,1.0,1.0,.95,.85]],t=.16,b=.05,full=True)
    pauld(s,'B',None)
    # elbow
    s.K.ball(F,DK,(0,0,0),.58,14,sym=True);s.K.cyl(F,GM,(0,0,0),.34,1.3,'x',14,.06,sym=True);s.K.cyl(F,DK,(0,0,0),.18,1.42,'x',10,.04,sym=True)
    # forearm: dark core, inner shell, long outer blade-plate
    s.limb(F,DK,[(.1,0,0,.46,.5),(.9,0,0,.56,.62),(L-.1,0,0,.36,.4),(L+.12,0,0,.34,.38)],hexa,ang=50);s.K.ball('LeftHand',DK,(0,.0,0),.42,12,sym=True)
    s.wrap(F,GM,[150,200,240,280,320,370],[.5,.75,.85,.85,.7,.45],[L-.3,L-.4,L-.45,L-.45,L-.4,L-.3],[[.66,.62,.62,.62,.66,.7],[.76,.72,.7,.7,.74,.78],[.62,.56,.54,.54,.58,.62],[.5,.46,.44,.44,.46,.5]],t=.14,b=.04)
    P=s.wrap(F,ST,[-28,20,60,92,125,165,205],[.75,.35,-.15,-.75,-.3,.3,.8],[L-.75,L-.35,L+.05,L+.42,L+.05,L-.35,L-.8],[[.72,.8,.84,.92,.84,.8,.7],[.84,.92,.92,1.06,.92,.92,.82],[.72,.8,.8,.94,.8,.8,.7],[.56,.62,.62,.74,.62,.62,.54]],hu=(3,),t=.16,b=.05,full=True)
    s.patch(F,ST,P,[(.16,.24),(.42,.16),(.42,.66),(.22,.6)],lift=.05);s.patch(F,ST,P,[(.58,.16),(.84,.24),(.78,.6),(.58,.66)],lift=.05)
    s.seam(F,GL,P,[(.5,.34),(.5,.62)],.07,.05)
    # elbow spur
    s.edge(F,ST,[(.1,.35,-.72),(.12,-.35,-.98),(.14,-1.35,-1.0)],[(-.12,.5,-.62),(-.1,-.3,-.72),(.14,-1.37,-1.0)],[(.36,.5,-.6),(.34,-.3,-.72),(.14,-1.37,-1.0)],(0,0,-1),.3)
    # blade housing along the outside, and the blades
    s.hull(F,GM,[(BX+.1,.7,.2),(BX+.1,.7,-.2),(BX+.42,1.0,.13),(BX+.42,1.0,-.13),(BX+.32,L-.35,.13),(BX+.32,L-.35,-.13),(BX-.1,L+.05,.2),(BX-.1,L+.05,-.2)])
    blades(s,L)
def blades(s,L):
    F='LeftForeArm';Y=[1.2,L+.6,L+2.6,L+4.2,L+5.05]
    for sd,t in(('L','bladeL'),('R','bladeR')):
        x=BX+.12;s.edge(F,BL,[(x,Y[0],-.02),(x,Y[1],-.04),(x-.02,Y[2],-.02),(x-.04,Y[3],.08),(x-.05,Y[4],.3)],[(x,Y[0],.2),(x,Y[1],.3),(x-.02,Y[2],.3),(x-.04,Y[3],.3),(x-.05,Y[4]+.02,.32)],[(x,Y[0],-.2),(x,Y[1],-.36),(x-.02,Y[2],-.32),(x-.04,Y[3],-.12),(x-.05,Y[4]-.02,.28)],(1,0,0),.2,side=sd,tag=t)
        s.hull(F,DK,[(x+.03*q,y,z) for q in(-4,4) for y,z in((L+.5,.05),(L+.5,-.12),(L+2.3,.03),(L+2.3,-.06))],side=sd,tag=t)
        s.loft(F,BL,[[(x,y+a,.3*w),(x+.1*w,y+b,-.02),(x,y+c,-.34*w),(x-.1*w,y+b,-.02)] for y,w,a,b,c in((Y[0],.8,0,0,0),(L+.6,1,0,0,0),(L+1.7,1,.55,.1,-.2))],side=sd,tag=t+'_broken',ang=12)
        s.hull(F,DK,[(x+.03*q,y,z) for q in(-4,4) for y,z in((L+.5,.05),(L+.5,-.12),(L+1.35,.03),(L+1.35,-.06))],side=sd,tag=t+'_broken')
def pauld(s,side,dmg):
    A='LeftArm';P=s.plate(A,ST,[[(.15,-1.0,.95),(.75,-1.08,.62),(1.02,-1.12,.0),(.86,-1.2,-.75),(.45,-1.15,-1.15)],[(.55,-.35,1.22),(1.12,-.45,.8),(1.42,-.55,.0),(1.32,-.85,-.95),(.95,-1.1,-1.7)],[(.72,.45,1.15),(1.2,.55,.72),(1.42,.55,.0),(1.28,.2,-.75),(.95,-.3,-1.3)]],out=(1,-.3,0),t=.2,b=.06,hu=(2,),full=True,side=side,dmg=dmg)
    s.patch(A,ST,P,[(.1,.3),(.42,.3),(.42,.85),(.12,.85)],lift=.05,side=side,dmg=dmg);s.seam(A,GM,P,[(.56,.4),(.72,.42),(.88,.5)],.07,side=side,dmg=dmg);s.seam(A,GM,P,[(.56,.62),(.7,.64),(.82,.7)],.07,side=side,dmg=dmg)
def fing(a,b,ra,rb,z,w):
    a,b=A3(a),A3(b);d=nrm(b-a);u=nrm(np.cross(d,[0,0,1.]));o=[]
    for p,r in((a,ra),(b,rb)):
        for y in(1,-1):
            for zz in(1,-1): o+=[p+A3([0,0,z])+u*y*r+A3([0,0,zz*w*.65]),p+A3([0,0,z])+u*y*r*.6+A3([0,0,zz*w])]
    return o
def blk(a,b,ra,rb):
    a,b=A3(a),A3(b);d=nrm(b-a);u=nrm(np.cross(d,[.2,.1,1.]));v=np.cross(d,u);return [p+u*x*r+v*y*r for p,r in((a,ra),(b,rb)) for x,y in((1,.5),(.5,1),(-.5,1),(-1,.5),(-1,-.5),(-.5,-1),(.5,-1),(1,-.5))]
def hand(s):
    H='LeftHand';s.hull(H,GM,[(.3,.12,.36),(.3,.12,-.36),(.38,.85,.5),(.36,.85,-.5),(-.22,.1,.36),(-.22,.1,-.36),(-.25,.9,.5),(-.25,.9,-.48)])
    s.hull(H,ST,[(.32,.05,.3),(.32,.05,-.3),(.5,.45,.12),(.5,.45,-.12),(.42,.86,.5),(.4,.86,-.46),(.5,.8,0)])
    s.K.cyl(H,DK,(0,-.02,0),.44,.3,'y',12,.04,sym=True)
    for i in range(4):
        z=.42-.285*i;w=.13;e=(0,.05,.02,-.06)[i];s.K.ball(H,DK,(.24,.93+e,z),.17,8,sym=True)
        K0,K1,K2,K3=(.3,.95+e,0),(-.5,1.12+e*.6,0),(-.66,.5,0),(-.3,.42,0)
        s.hull(H,ST,fing(K0,K1,.2,.17,z,w),hand='fist');s.hull(H,GM,fing(K1,K2,.17,.15,z,w*.96),hand='fist');s.hull(H,DK,fing(K2,K3,.15,.12,z,w*.9),hand='fist')
        l=(1.,1.1,1.04,.86)[i];d=z*.28;O=[(.24,.95+e,0),(.18,.95+e+.62*l,d*.6),(-.02,.95+e+1.08*l,d),(-.34,.95+e+1.5*l,d*1.1)]
        s.hull(H,ST,fing(O[0],O[1],.19,.16,z,w),hand='open');s.hull(H,GM,fing(O[1],O[2],.15,.13,z,w*.95),hand='open');s.hull(H,ST,fing(O[2],O[3],.13,.03,z,w*.8),hand='open')
        s.hull(H,DK,fing((O[1][0],O[1][1]-.12,O[1][2]),(O[1][0]-.04,O[1][1]+.1,O[1][2]),.13,.12,z,w*.8),hand='open')
    s.K.ball(H,DK,(-.1,.35,.5),.2,8,sym=True)
    s.hull(H,GM,blk((-.12,.3,.52),(-.42,.72,.72),.19,.17),hand='fist');s.hull(H,ST,blk((-.42,.72,.72),(-.74,.86,.3),.17,.12),hand='fist')
    s.hull(H,GM,blk((-.12,.3,.52),(-.3,.72,.95),.19,.16),hand='open');s.hull(H,ST,blk((-.3,.72,.95),(-.45,1.3,1.12),.16,.04),hand='open')
def leg(s):
    U='LeftUpLeg';G='LeftLeg';L=s.K.len(U);M=s.K.len(G);oc=[(0,1),(.7,.75),(1,.1),(.75,-.7),(0,-1),(-.75,-.7),(-1,.1),(-.7,.75)]
    s.K.ball(U,DK,(0,0,0),.92,16,sym=True)
    s.limb(U,DK,[(.2,0,0,.72,.8),(1.3,0,0,.86,.95),(3.2,0,.0,.6,.64),(L,0,0,.46,.5)],oc,ang=50)
    # inner and rear thigh in gunmetal, outer and front in steel meeting on a hard ridge
    s.wrap(U,GM,[125,165,205,250,300],[.7,1.0,1.1,1.1,1.0],[3.2,3.0,3.0,3.2,3.4],[[.92,.92,.86,.76,.78],[1.02,1.06,.98,.86,.9],[.82,.84,.78,.7,.74],[.66,.64,.6,.58,.62]],t=.16,b=.05)
    P=s.wrap(U,ST,[-50,-18,18,55,95,135],[.95,.55,.3,.05,-.2,.2],[3.35,3.62,3.9,3.65,3.45,3.1],[[.84,.96,1.08,1.0,.98,.96],[.96,1.1,1.26,1.14,1.12,1.08],[.82,.94,1.08,.94,.9,.88],[.68,.76,.86,.76,.72,.7]],hu=(2,),t=.18,b=.05)
    Q=s.wrap(U,MS,[48,80,110,145],[-.1,-.45,-.45,.0],[1.7,2.4,2.3,1.5],[[1.12,1.14,1.12,1.08],[1.24,1.26,1.24,1.18],[1.1,1.12,1.1,1.06]],t=.16,b=.05,full=True)
    s.seam(U,DK,Q,[(.35,.3),(.5,.5),(.52,.75)],.06);s.patch(U,ST,P,[(.08,.42),(.34,.38),(.34,.78),(.12,.72)],lift=.045)
    # knee
    s.K.ball(G,DK,(0,0,0),.68,16,sym=True);s.K.cyl(G,GM,(0,0,0),.42,1.5,'x',14,.07,sym=True);s.K.cyl(G,DK,(0,0,0),.22,1.62,'x',10,.04,sym=True)
    s.limb(G,DK,[(.1,0,0,.52,.56),(1.2,0,-.12,.72,.8),(M-.9,0,0,.4,.46),(M,0,0,.36,.4)],oc,ang=50)
    for x in(1,-1): s.plate(G,ST,[[(0,-1.25,1.02),(.09*x,-1.12,.95),(.2*x,-.98,.86)],[(0,-.35,1.3),(.36*x,-.3,1.06),(.62*x,-.2,.68)],[(0,.35,1.26),(.34*x,.3,1.04),(.6*x,.22,.68)],[(0,.95,1.12),(.16*x,.82,1.04),(.36*x,.62,.86)]],t=.2,b=.05,hv=(1,))
    # calf, then greave with the sharp shin
    s.wrap(G,GM,[75,115,155,205,245,285],[.35,.45,.6,.6,.45,.35],[3.7,3.65,3.5,3.5,3.65,3.7],[[.78,.82,.86,.86,.82,.76],[.96,1.08,1.2,1.2,1.08,.92],[.78,.84,.9,.9,.84,.74],[.56,.56,.54,.54,.56,.54]],vs=(0,.3,.65,1),t=.18,b=.05)
    P=s.wrap(G,ST,[-80,-42,0,42,80],[.4,.45,.75,.45,.3],[3.75,4.0,4.3,4.0,3.75],[[.78,.86,1.12,.88,.84],[.92,.96,1.26,1.0,1.02],[.74,.78,1.06,.8,.8],[.58,.6,.86,.6,.6]],vs=(0,.28,.65,1),hu=(2,),t=.18,b=.05)
    s.patch(G,ST,P,[(.58,.14),(.92,.12),(.9,.55),(.6,.74)],lift=.05);s.patch(G,ST,P,[(.42,.14),(.08,.12),(.1,.55),(.4,.74)],lift=.05)
    # calf blade
    s.edge(G,MS,[(.98,.3,-.2),(1.16,1.3,-.5),(.98,2.6,-.72),(.66,4.0,-.95)],[(.96,.2,.12),(1.12,1.3,.1),(.92,2.7,-.3),(.66,4.02,-.94)],[(.86,.35,-.55),(.9,1.3,-1.05),(.74,2.5,-1.05),(.66,3.98,-.96)],(1,0,-.4),.2)
    s.rod(G,DK,(0,2.6,-.72),(0,M-.1,-.62),.13);s.rod(G,MS,(0,3.2,-.68),(0,M+.1,-.6),.08)
def foot(s):
    F='LeftFoot';T='LeftToeBase';z0=-.41
    s.K.ball(F,DK,(0,0,0),.52,14,sym=True);s.K.cyl(F,GM,(0,0,0),.3,1.14,'x',12,.05,sym=True)
    s.hull(F,DK,[(.36,.1,.4),(-.36,.1,.4),(.36,-.1,-.6),(-.36,-.1,-.6),(.5,-.6,1.4),(-.4,-.6,1.4),(.3,-.5,0),(-.3,-.5,0),(.42,-.1,1.3),(-.3,-.1,1.3)])
    # instep, side plates, heel blade
    for x in(1,-1): s.plate(F,ST if x>0 else MS,[[(.02,.5,.52),(.3*x,.42,.42),(.5*x,.22,.12)],[(.06,.22,1.02),(.38*x+.03,.08,.9),(.62*x+.03,-.2,.55)],[(.12,-.2,1.62),(.4*x+.08,-.3,1.5),(.66*x+.08,-.5,1.2)]],out=(.3*x,1,.5),t=.18,b=.05)
    s.hull(F,GM,[(.6,-.05,.3),(.62,-.05,-.35),(.5,-.5,1.1),(.42,-.55,-.3),(-.6,-.05,.3),(-.62,-.05,-.35),(-.42,-.5,1.1),(-.42,-.55,-.3),(.3,.05,-.8),(-.3,.05,-.8)])
    s.hull(F,ST,[(.34,.1,-.62),(-.34,.1,-.62),(0,.3,-.92),(.3,-.4,-.4),(-.3,-.4,-.4),(.2,SOLE_,-.62),(-.2,SOLE_,-.62),(.2,SOLE_,-1.02),(-.2,SOLE_,-1.02),(0,-.3,-1.25)])
    # toe
    s.hull(T,DK,[(.52,z0,-.3),(-.52,z0,-.3),(.5,.1,-.35),(-.5,.1,-.35),(.4,z0,.9),(-.4,z0,.9),(.0,0,.6)])
    for x in(1,-1): s.plate(T,ST if x>0 else MS,[[(0,.34,-.28),(.34*x,.22,-.3),(.64*x,-.08,-.35)],[(0,.16,.45),(.34*x,.02,.4),(.62*x,-.26,.25)],[(0,-.3,1.62),(.1*x,-.34,1.5),(.26*x,-.38,1.25)]],out=(.3*x,1,.3),t=.16,b=.04)
    s.hull(T,GM,[(.6,-.2,-.25),(.6,z0,-.25),(-.6,-.2,-.25),(-.6,z0,-.25),(.56,z0,.4),(-.56,z0,.4),(.18,z0,1.42),(-.18,z0,1.42),(0,z0+.08,1.5)])
