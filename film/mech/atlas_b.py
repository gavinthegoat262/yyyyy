"""ARGENT: tall blade-knight in bare polished steel. Main lines run in falling V's: brow, breastplate, tassets, knees, sabatons; everything pointed trails backwards.
blades: tags bladeL / bladeR (intact, slid out), bladeL_broken / bladeR_broken (snapped stubs). OFF lists the tags that are normally hidden (a.shown={'bladeR'} reveals them)."""
import numpy as np,math
from scipy.spatial import ConvexHull
from scipy.interpolate import PchipInterpolator
SCALE=1.0
JOINTS={'LeftArm':(.45,.1,0),'LeftForeArm':(.12,-.13,0),'LeftHand':(.10,-.1,.12),'Neck':(0,-.35,.35)}
OFF={'bladeL','bladeR','bladeL_broken','bladeR_broken'}
ST,DK,GL,EY,GM,MS,EH,EB,BL,HG,SL=1,2,3,4,5,6,7,8,9,10,11
ZONES={ST:dict(kind='steel',col=('#eef4f8','#a3b1be','#4c5665')),   # polished steel
 MS:dict(kind='steel',col=('#b3bfca','#74828f','#363f4b')),          # brushed second plate
 GM:dict(kind='steel',col=('#66717f','#3a4350','#1d222b')),          # gunmetal
 DK:dict(kind='dark',col=('#737c8b','#4b5361','#2b303a')),           # hydraulic frame
 BL:dict(kind='steel',col=('#ffffff','#c9d6e0','#66758a')),          # blade steel
 HG:dict(kind='matte',col=('#707b8a','#4a5360','#282d37')),          # hands
 SL:dict(kind='dark',col=('#2b2d38','#1e1f28','#14141b')),           # slots, cracks, eye sockets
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
    def thick(s,bone,z,V,N,F,t=.2,b=.05,full=False,wt=None,**k):
        """give an open sheet (vertices, outward normals, faces) a thickness and a chamfered rim"""
        V,N=A3(V),nrm(A3(N));E={}
        for f in F:
            for a,c in zip(f,f[1:]+f[:1]): E[(a,c)]=1
        rim=[e for e in E if (e[1],e[0]) not in E];nx={a:c for a,c in rim};ids=sorted({v for e in rim for v in e});T=np.zeros_like(V);cen={}
        for a,c in rim: d=np.cross(V[c]-V[a],(N[a]+N[c])/2);d/=np.linalg.norm(d)+1e-9;T[a]+=d;T[c]+=d
        # d must point away from the sheet
        f0=next(f for f in F if any((a,c) in E and (c,a) not in E for a,c in zip(f,f[1:]+f[:1])));m=V[list(f0)].mean(0);a,c=next((a,c) for a,c in zip(f0,f0[1:]+f0[:1]) if (c,a) not in E);d=np.cross(V[c]-V[a],(N[a]+N[c])/2);sg=1 if d@((V[a]+V[c])/2-m)>0 else -1
        T=nrm(T)*sg;n=len(V);wt=np.ones(n) if wt is None else wt;t=t*wt[:,None];b=b*wt[:,None];ix={v:i for i,v in enumerate(ids)};I=A3(V[ids]);P=[V,I+T[ids]*b[ids]-N[ids]*b[ids],I+T[ids]*b[ids]*.6-N[ids]*t[ids]];r=len(ids);G=[tuple(f) for f in F]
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
    def plate(s,bone,z,G,out=(0,0,1),t=.2,b=.05,du=2,dv=2,hu=(),hv=(),cut=None,tip=False,**k):
        """armour plate through a control grid G[row][column]; hu / hv: columns / rows that stay creased. cut(P)->keep mask makes a torn edge. returns (P,N) for on()"""
        P=dens(G,dv,hv);P=dens(P.swapaxes(0,1),du,hu).swapaxes(0,1);r,c=P.shape[:2];N=nrm(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));N=N if (N.reshape(-1,3).sum(0)@A3(out))>0 else -N
        F=[(i*c+j,i*c+j+1,(i+1)*c+j+1,(i+1)*c+j) for i in range(r-1) for j in range(c-1)];V=P.reshape(-1,3);wt=np.repeat(np.clip(np.linalg.norm(P[:,0]-P[:,-1],axis=1)/.8,.05,1),c) if tip else np.ones(r*c)
        if cut is not None:
            H=[];k.pop('full',None);J=np.random.RandomState(r*7+c).uniform(-.42,.42,(2,r,c));J[:,0]=J[:,-1]=J[:,:,0]=J[:,:,-1]=0;V=(P+J[0][...,None]*np.gradient(P,axis=0)+J[1][...,None]*np.gradient(P,axis=1)).reshape(-1,3)
            for n,f in enumerate(F):
                for q in((f[:3],(f[0],f[2],f[3])) if n%2 else ((f[0],f[1],f[3]),f[1:])):
                    if cut(V[list(q)].mean(0)): H.append(q)
            F=H;u=sorted({v for f in F for v in f});m={v:i for i,v in enumerate(u)};s.thick(bone,z,V[u],N.reshape(-1,3)[u],[tuple(m[v] for v in f) for f in F],t,b,True,wt[u],**k)
        else: s.thick(bone,z,V,N.reshape(-1,3),F,t,b,wt=wt,**k)
        return P,N
    def wrap(s,bone,z,ang,y0,y1,R,ctr=((0,0),(0,0)),vs=None,**k):
        """plate round a limb. ang: degrees per column (0 front, 90 outside, 180 back); y0,y1 start and end along the bone per column; R[row][column] radii (row values may be scalars times a column profile); ctr axis (x,z) at start and end"""
        R=A3(R);n=len(R);vs=np.linspace(0,1,n) if vs is None else A3(vs);a=np.radians(A3(ang));y0,y1=A3(y0)*np.ones(len(a)),A3(y1)*np.ones(len(a));C0,C1=A3(ctr[0]),A3(ctr[1]);G=np.zeros((n,len(a),3))
        for i,v in enumerate(vs): c=C0+(C1-C0)*v;G[i]=np.stack([c[0]+np.sin(a)*R[i],y0+(y1-y0)*v,c[1]+np.cos(a)*R[i]],1)
        am=a.mean();return s.plate(bone,z,G,out=(math.sin(am),0,math.cos(am)),**k)
    def on(s,S,u,v,lift=0.):
        """point on a finished plate: u across the columns 0..1, v down the rows 0..1"""
        P,N=S;r,c=P.shape[:2];x,y=min(max(u,0),1)*(c-1),min(max(v,0),1)*(r-1);i,j=min(int(y),r-2),min(int(x),c-2);f,g=y-i,x-j;L=lambda Q:(Q[i,j]*(1-g)+Q[i,j+1]*g)*(1-f)+(Q[i+1,j]*(1-g)+Q[i+1,j+1]*g)*f;return L(P)+L(N)*lift
    def patch(s,bone,z,S,q,n=(2,3),lift=.07,t=.14,b=.03,**k):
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
    def edge(s,bone,z,sp,L,R,n,t=.12,ang=12,**k):
        """sword-like blade: spine points sp, left and right edge points L,R (same count), diamond section of thickness t"""
        sp,L,R=A3(sp),A3(L),A3(R);n=nrm(A3(n));T=t*np.linspace(1,.35,len(sp))[:,None]/2;s.loft(bone,z,np.stack([L,sp+n*T,R,sp-n*T],1),ang=ang,**k)
    def rod(s,bone,z,a,c,r,seg=8,r2=None,**k):
        a,c=A3(a),A3(c);d=nrm(c-a);u=nrm(np.cross(d,[.3,.2,.93]));w=np.cross(d,u);t=np.linspace(0,2*np.pi,seg,False)[:,None];O=np.cos(t)*u+np.sin(t)*w;r2=r if r2 is None else r2;s.loft(bone,z,[a+O*r,c+O*r2],ang=60,**k)
    def ball(s,bone,z,c,r,seg=14,sym=False): m=5 if seg<10 else 6;s.K.lathe(bone,z,[(max(.01,math.sin(a))*r,-math.cos(a)*r) for a in np.linspace(.05,math.pi-.05,m)],'y',c,min(seg,12),sym=sym)
def build(K):
    s=Sk(K);torso(s);head(s);arm(s);hand(s);leg(s);foot(s);points(K)
SOLE_=-.86;BX=.62;HS=1.17
def points(K):
    L=K.len('LeftForeArm');K.point('eyeL','Head',(.42,.80,1.0));K.point('eyeR','Head',(-.42,.80,1.0));K.point('core','Spine1',(0,.1,2.4))
    for q,x in(('L',1),('R',-1)):
        S='Left' if x>0 else 'Right';K.point('thrust'+q,'Spine1',(.95*x,-.75,-1.5));K.point('foot'+q,S+'Foot',(.1*x,SOLE_,.7));K.point('heel'+q,S+'Foot',(0,SOLE_,-.95));K.point('knee'+q,S+'Leg',(0,.1,1.2))
        K.point('fist'+q,S+'Hand',(0,1.1,0));K.point('elbow'+q,S+'ForeArm',(0,-.2,-.6));K.point('shoulder'+q,S+'Arm',(.9,-.3,0));K.point('blade'+q+'0',S+'ForeArm',(BX,L+.6,.0));K.point('blade'+q+'1',S+'ForeArm',(BX,L+5.0,.3))
def torso(s):
    # --- frame
    s.hull('Spine1',DK,[(1.9,1.25,-.5),(1.9,1.2,.9),(1.7,-.4,-.6),(1.6,-.4,1.2),(.6,-1.5,-.4),(.6,-1.5,1.0),(.5,1.6,1.2),(.5,1.6,-.6),(2.1,.5,.1)],half=True)
    s.ball('Spine',DK,(0,.25,.1),1.12,16);s.ball('LowerBack',DK,(0,.2,.12),1.1,16);s.ball('Hips',DK,(0,.15,-.05),1.15,16)
    oct=[(0,1),(.62,.86),(1,.25),(.95,-.4),(.55,-.95),(0,-1),(-.55,-.95),(-.95,-.4),(-1,.25),(-.62,.86)]
    s.limb('Spine',DK,[(.35,0,.1,1.0,.95),(.62,0,.1,1.14,1.1),(.92,0,.1,1.14,1.1),(1.1,0,.1,1.0,.9)],oct,side='C',ang=50)
    s.limb('Spine',DK,[(-.62,0,.1,.98,.95),(-.4,0,.1,1.1,1.08),(-.05,0,.1,1.1,1.08),(.15,0,.1,.98,.95)],oct,side='C',ang=50)
    s.limb('LowerBack',DK,[(-.5,0,.1,1.0,.95),(-.25,0,.1,1.14,1.1),(.15,0,.1,1.12,1.1),(.38,0,.1,1.0,.95)],oct,side='C',ang=50)
    # chevron belly lames and side pistons
    for b,y,w,z in(('Spine',.86,.74,1.27),('Spine',-.12,.66,1.25),('LowerBack',.1,.6,1.27)):
        s.plate(b,GM,[[(0,y+.12,z),(w*.55,y+.26,z-.1),(w,y+.42,z-.38)],[(0,y-.36,z+.04),(w*.5,y-.18,z-.08),(w*.92,y+.04,z-.36)]],t=.14,b=.04)
    s.rod('Spine',GM,(1.02,-.1,.6),(1.14,1.0,.66),.2);s.rod('Spine',ST,(.92,-1.2,.52),(1.05,.4,.62),.11)
    s.rod('Spine',GM,(.95,-.1,-.62),(1.08,1.0,-.66),.2);s.rod('Spine',ST,(.85,-1.2,-.56),(.98,.4,-.62),.11)
    for b,y in(('Spine',.75),('Spine',.15),('Spine',-.42),('LowerBack',.25)): s.hull(b,MS,[(.34,y+.2,-.85),(.16,y+.1,-1.32),(.3,y-.24,-.85),(.12,y-.2,-1.24)],half=True)
    # --- red slit: a sword of light down the keel
    s.hull('Spine1',GL,[(0,1.05,2.0),(.15,.55,2.22),(.12,-.3,2.42),(0,-1.45,1.92),(0,.55,2.3),(0,-.25,2.5),(0,0,1.5)],half=True,ang=5)
    # --- cuirass (under plate) and breastplate (upper plate)
    C=s.plate('Spine1',MS,[[(.17,.3,2.2),(.85,.35,1.98),(1.55,.4,1.45),(1.98,.45,.55)],[(.17,-.5,2.22),(.72,-.45,1.9),(1.32,-.4,1.35),(1.68,-.35,.45)],[(.13,-1.2,1.95),(.5,-1.15,1.68),(.95,-1.02,1.2),(1.3,-.95,.45)],[(.04,-2.0,1.62),(.24,-1.8,1.48),(.55,-1.5,1.16),(.95,-1.3,.6)]],t=.24,b=.05)
    BG=[[(.42,1.55,1.5),(1.0,1.68,1.28),(1.6,1.62,.95),(2.05,1.45,.5)],[(.27,.95,2.18),(1.0,1.05,2.02),(1.78,1.02,1.55),(2.3,.95,.8)],[(.2,.3,2.52),(.95,.45,2.32),(1.8,.62,1.72),(2.36,.68,.8)],[(.18,-.5,2.62),(.8,-.08,2.3),(1.6,.3,1.66),(2.2,.48,.75)]];bk=dict(t=.3,b=.07,hv=(2,));q=[(.42,.14),(.86,.14),(.82,.5),(.36,.5)];B=s.plate('Spine1',ST,BG,side='R',**bk);s.plate('Spine1',ST,BG,side='L',dmg=(0,1),**bk);chest2(s,BG,bk,B,C)
    s.wire('Spine1',GL,[(.24,-.68,2.44),(.62,-.42,2.2),(1.1,-.12,1.88)],[(.1,-.3,1),(.3,-.3,1),(.5,-.3,1)],.10,.03,True)
    # flank ribs
    for i in range(3): y=.15-.42*i;w=1.98-.2*i;s.hull('Spine1',GM,[(w-.02,y+.14,.55),(w-.02,y-.12,.5),(w-.12,y+.2,-.55),(w-.12,y-.06,-.6),(w-.4,y+.1,.5),(w-.4,y+.1,-.5)])
    # --- gorget
    s.plate('Spine1',GM,[[(.0,2.0,1.62),(.5,2.12,1.4),(.86,2.3,.9),(.8,2.42,.3),(.35,2.45,-.12)],[(.0,1.42,1.95),(.62,1.52,1.62),(1.12,1.72,.95),(1.05,1.78,.1),(.45,1.7,-.5)]],out=(.5,.5,.8),t=.14,full=True)
    # --- back: spine column, shoulder blades, thruster packs, folded fins
    for i in range(4): y=1.35-.62*i;s.hull('Spine1',MS,[(.26,y+.24,-1.12+.07*i),(.12,y+.1,-1.5+.09*i),(.2,y-.26,-1.1+.07*i),(.26,y,-.7)],half=True)
    s.plate('Spine1',ST,[[(.3,1.72,-.55),(1.0,1.85,-.45),(1.75,1.7,-.2),(2.15,1.45,.1)],[(.34,.9,-1.22),(1.1,1.05,-1.25),(1.9,1.0,-.85),(2.3,.9,-.2)],[(.3,-.1,-1.2),(.95,-.2,-1.15),(1.6,.1,-.8),(2.05,.35,-.2)]],out=(.2,.2,-1),t=.2)
    s.plate('Spine1',MS,[[(.26,.1,-1.0),(.9,.0,-.98),(1.7,.2,-.55)],[(.22,-.7,-.98),(.75,-.75,-.92),(1.4,-.5,-.5)],[(.1,-1.6,-.8),(.4,-1.45,-.78),(.95,-1.15,-.45)]],out=(.2,0,-1),t=.2)
    s.hull('Spine1',GM,[(.5,1.1,-1.2),(1.35,1.1,-1.1),(.55,.9,-1.6),(1.25,.9,-1.55),(.55,-.35,-1.1),(1.35,-.3,-1.0),(.6,-.3,-1.85),(1.3,-.25,-1.75)])
    s.K.lathe('Spine1',DK,[(.3,.25),(.36,.1),(.44,-.35),(.5,-.5),(.42,-.5),(.3,-.2)],'y',(.95,-.25,-1.48),14,sym=True)
    s.K.lathe('Spine1',MS,[(.42,.0),(.47,-.12),(.42,-.2)],'y',(.95,-.32,-1.48),14,sym=True)
    s.K.cyl('Spine1',GL,(.95,-.62,-1.48),.3,.1,'y',12,.02,sym=True)
    fin(s)
    # --- pelvis
    s.hull('Hips',DK,[(.95,.5,-.7),(.95,.5,.5),(1.15,-.1,-.7),(1.1,-.1,.5),(.3,-1.05,-.5),(.3,-1.05,.55),(.5,.8,.8),(.5,.8,-.9)],half=True)
    s.plate('Hips',GM,[[(.0,.62,1.1),(.6,.78,.98),(1.12,.95,.5),(1.25,1.0,-.1)],[(.0,.1,1.22),(.62,.3,1.06),(1.24,.52,.55),(1.42,.6,-.1)]],out=(.4,0,1),t=.2)
    s.plate('Hips',ST,[[(0,.42,1.34),(.36,.52,1.2),(.7,.68,1.0)],[(0,-.3,1.42),(.32,-.2,1.22),(.6,.05,1.0)],[(0,-1.5,1.12),(.08,-1.36,1.08),(.17,-1.2,1.02)]],t=.2,b=.05)
    s.hull('Hips',GL,[(0,.22,1.42),(.07,.0,1.43),(0,-.4,1.44),(0,0,1.2)],half=True)
    s.plate('Hips',ST,[[(.72,.72,.86),(1.2,.92,.5),(1.4,1.0,-.1),(1.3,.95,-.6)],[(.95,.0,.98),(1.5,.15,.6),(1.75,.3,-.1),(1.62,.3,-.75)],[(1.3,-.55,.75),(1.72,-.6,.35),(1.95,-.55,-.2),(1.85,-.35,-.95)]],out=(1,0,.2),t=.18,full=True)
    s.plate('Hips',MS,[[(0,.75,-1.0),(.5,.8,-.98),(1.1,.85,-.7)],[(0,-.1,-1.28),(.5,.0,-1.2),(1.15,.2,-.85)],[(0,-1.2,-.95),(.25,-.95,-.95),(.75,-.5,-.85)]],out=(0,0,-1),t=.2)
def chest2(s,BG,bk,B,C):
    S1='Spine1'
    for z,uv,w,sd,d in((SL,[(.12,.5),(.3,.62),(.55,.66)],.07,'R',(1,3)),(SL,[(.5,.2),(.62,.34),(.66,.5)],.06,'R',(1,3)),(SL,[(.2,.28),(.45,.46),(.78,.52)],.08,'L',(1,1)),(BL,[(.24,.36),(.45,.53),(.7,.57)],.05,'L',(1,1)),(SL,[(.55,.7),(.7,.84)],.08,'L',(1,1)),(SL,[(.1,.84),(.3,.72),(.38,.8),(.62,.7)],.05,'R',(2,3))): s.seam(S1,z,B,uv,w,.02,True,side=sd,dmg=d)
    s.seam(S1,GM,C,[(.3,.2),(.5,.55),(.6,.8)],.07,.02,True,dmg=(1,3))
    # level 2: stove in, torn open from the armpit to the keel, frame and a hot conduit showing
    G=A3(BG).copy();G[1,1]+=[0,0,-.2];G[1,2]+=[-.05,0,-.4];G[2,1]+=[0,0,-.3];G[2,2]+=[-.1,0,-.5];G[3,1]+=[0,.1,-.1];G[2,3]+=[0,0,-.15];d=dict(side='L',dmg=(2,3))
    e=lambda p:((p[0]-1.42)/.72)**2+((p[1]-.48-.25*(p[0]-1.4))/.46)**2;T=s.plate(S1,ST,G,cut=lambda p:e(p)>1+.35*math.sin(9*p[0]+7*p[1]) and not(p[0]>1.6 and p[1]<.62+.1*math.sin(12*p[0])),du=3,dv=3,**bk,**d)
    for a,b,z,r in(((.75,.75,1.3),(2.0,.25,1.0),GM,.11),((.8,.4,1.45),(1.9,.75,.95),DK,.09),((1.0,.05,1.5),(1.85,.45,1.05),MS,.06),((1.0,.62,1.42),(1.8,.46,1.12),GL,.055),((1.3,1.0,1.1),(1.45,-.1,1.25),GM,.08)): s.rod(S1,z,a,b,r,6,**d)
    for p,q,w in(((.92,.62,2.0),(.98,.42,2.32),.2),((1.25,.86,1.82),(1.38,.72,2.1),.2),((1.1,.12,1.95),(1.22,.24,2.28),.17)): s.slab(S1,MS,[(p[0]-w,p[1]+.03,p[2]),q,(p[0]+w,p[1]-.02,p[2]-.05)],(.2,.5,.8),.06,.015,**d)
    for uv in([(.3,.5),(.2,.36),(.24,.2),(.12,.04)],[(.62,.3),(.7,.14),(.86,.1)],[(.24,.8),(.14,.7),(.0,.74)]): s.seam(S1,SL,T,uv,.06,.02,True,**d)
def fin(s):
    # two folded blades per side, like the closed wings of a falcon
    s.slab('Spine1',GM,[(.62,1.35,-1.45),(1.2,1.25,-1.45),(1.82,.2,-1.5),(2.12,-2.1,-1.6),(1.4,-.9,-1.7),(.75,.2,-1.62)],(.25,0,-1),.14)
    s.hull('Spine1',GM,[(.75,1.3,-1.2),(1.35,1.2,-1.2),(.8,1.25,-1.78),(1.3,1.15,-1.78),(.85,.3,-1.3),(1.4,.3,-1.3),(.95,.35,-1.82),(1.35,.3,-1.82)])
    sp,l,r=[(1.0,1.95,-1.42),(1.35,.8,-1.9),(1.5,-.9,-2.0),(1.66,-3.0,-1.85)],[(.75,2.0,-1.36),(.88,.8,-1.72),(1.14,-.9,-1.84),(1.66,-3.02,-1.84)],[(1.5,1.8,-1.3),(1.98,.7,-1.62),(1.86,-1.0,-1.8),(1.67,-3.02,-1.86)]
    s.edge('Spine1',ST,sp,l,r,(.2,0,-1),.3,side='R');s.edge('Spine1',ST,sp,l,r,(.2,0,-1),.3,side='L',dmg=(0,1))
    # bent: snapped over a kink and splayed out
    k=lambda P:P[:2]+[(P[2][0]+.12,-.55,P[2][2]-.12),(P[2][0]+.95,-1.05,P[2][2]-.35),(2.95,-1.75+.1*(P is l),-1.95)];s.edge('Spine1',ST,k(sp),k(l),k(r),(.2,0,-1),.3,side='L',dmg=(2,3))
    s.wire('Spine1',SL,[(1.0,.1,-1.98),(1.35,-.15,-2.08),(1.5,.0,-2.06),(1.85,-.2,-1.9)],(.2,0,-1),.09,.03,True,side='L',dmg=(2,3))
def head(s):
    a0=s.K.add;s.K.add=lambda b,z,V,F,**k:a0(b,z,(A3(V)-[0,-.1,0])*HS+[0,-.1,0] if b=='Head' else V,F,**k);head_(s);s.K.add=a0
def head_(s):
    s.ball('Neck',DK,(0,.0,-.05),.62,14);s.K.cyl('Neck',DK,(0,.3,.1),.46,1.1,'y',14);s.K.cyl('Neck',GM,(0,.28,.1),.53,.14,'y',14);s.ball('Head',DK,(0,-.05,-.1),.5,14)
    for x,z in((.36,.42),(.4,-.25)): s.rod('Neck',GM,(x*1.25,-.2,z),(x,.75,z*1.1),.09)
    s.hull('Head',DK,[(.52,.0,.35),(.52,1.0,.35),(.5,0,-.6),(.55,.95,-.6),(.3,.95,.72),(.42,.35,.62),(.2,-.25,.75),(.0,.35,.9),(.0,.7,.9),(.3,-.2,-.5)],half=True)
    eye(s,'R',None);eye(s,'L',(0,1))
    # brow
    BG=[[(0,1.34,.5),(.3,1.27,.46),(.56,1.12,.22),(.7,1.0,-.12)],[(0,1.05,.96),(.32,1.06,.82),(.62,1.03,.46),(.78,1.02,.02)],[(0,.58,1.26),(.34,.78,1.0),(.66,.98,.60),(.88,1.16,-.02)]];bk=dict(out=(.3,.6,1),t=.2,b=.045,hv=(1,));BW=s.plate('Head',ST,BG,full=True,side='R',**bk);s.plate('Head',ST,BG,full=True,side='L',dmg=(0,1),**bk)
    s.hull('Head',GM,[(0,1.33,.7),(.10,1.22,.78),(.15,.98,1.04),(.05,.62,1.28),(0,.55,1.34),(0,.97,1.17),(0,1.0,.8),(.0,.65,1.1)],half=True)
    # skull
    s.plate('Head',ST,[[(0,1.26,.56),(.34,1.2,.46),(.6,1.05,.2),(.72,.62,.1)],[(0,1.52,.0),(.38,1.4,-.05),(.68,1.05,-.15),(.76,.5,-.15)],[(0,1.36,-.66),(.36,1.24,-.62),(.62,.92,-.52),(.7,.4,-.48)],[(0,.75,-1.02),(.34,.68,-.93),(.54,.45,-.74),(.6,.12,-.6)],[(0,.05,-.98),(.3,.02,-.88),(.46,-.06,-.68),(.52,-.18,-.5)]],out=(.2,1,-.3),t=.14,b=.04)
    # mask, jaw, grille
    MG=[[(0,.36,1.15),(.12,.38,1.06),(.34,.49,.87),(.6,.63,.58),(.73,.70,.28)],[(0,.22,1.2),(.13,.2,1.08),(.34,.22,.87),(.58,.28,.6),(.7,.32,.3)],[(0,-.06,1.2),(.12,-.09,1.08),(.32,-.13,.87),(.52,-.16,.6),(.64,-.12,.3)]];mk=dict(out=(.3,0,1),t=.14,b=.035,hu=(1,));M=s.plate('Head',ST,MG,side='R',dv=1,**mk);s.plate('Head',ST,MG,side='L',dmg=(0,1),dv=1,**mk)
    s.seam('Head',SL,M,[(.62,.35),(.8,.2),(.93,.15)],.035,side='R');s.seam('Head',SL,M,[(.62,.35),(.8,.2),(.93,.15)],.035,side='L',dmg=(0,1));face2(s,BG,bk,MG,mk,BW,M)
    J=s.plate('Head',GM,[[(0,-.0,1.13),(.12,-.03,1.02),(.31,-.07,.82),(.51,-.1,.55)],[(0,-.3,1.12),(.11,-.28,1.0),(.27,-.3,.8),(.45,-.3,.52)],[(0,-.56,.98),(.08,-.54,.92),(.2,-.52,.74),(.35,-.46,.5)]],out=(.3,0,1),t=.16,b=.035,hu=(1,),dv=1)
    for u in(.5,.7): s.seam('Head',SL,J,[(u-.1,.3),(u+.12,.72)],.07,.035)
    cheek(s,'R',None);cheek(s,'L',(0,1))
    # ear drum and temple vanes
    s.K.cyl('Head',GM,(.76,.42,-.12),.27,.2,'x',14,.05,sym=True);s.K.cyl('Head',DK,(.86,.42,-.12),.15,.1,'x',12,.03,sym=True)
    s.edge('Head',ST,[(.86,.62,.02),(.94,.95,-.6),(1.02,1.5,-1.55)],[(.84,.78,.12),(.92,1.12,-.5),(1.02,1.52,-1.56)],[(.84,.36,-.15),(.92,.72,-.8),(1.02,1.49,-1.57)],(1,0,0),.12)
    # crest: three vanes of a half-closed fan
    a,b=[(1.18,.92),(1.66,.38),(1.98,-.45),(2.12,-1.45),(2.02,-2.75)],[(.85,.45),(1.12,-.2),(1.3,-.85),(1.55,-1.65),(2.0,-2.77)]
    s.edge('Head',ST,[(0,(p[0]*.45+q[0]*.55),(p[1]+q[1])/2) for p,q in zip(a,b)],[(0,)+p for p in a],[(0,)+q for q in b],(1,0,0),.46,ang=24,dv=3,side='C')
def face2(s,BG,bk,MG,mk,BW,M):
    # level 1: scored mask and brow
    a=dict(dmg=(1,3));s.seam('Head',SL,M,[(.3,.3),(.45,.62),(.55,.95)],.035,.02,True,side='R',**a);s.seam('Head',SL,BW,[(.2,.55),(.42,.75),(.6,.72)],.04,.02,True,side='R',**a)
    a=dict(dmg=(1,1),side='L');s.seam('Head',SL,M,[(.22,.2),(.5,.55),(.72,.95)],.04,.02,True,**a);s.seam('Head',SL,M,[(.36,.12),(.6,.42)],.03,.02,True,**a);s.seam('Head',GM,BW,[(.35,.6),(.55,.82),(.7,.8)],.05,.02,True,**a)
    # level 2: left eye laid bare, brow snapped off, mask broken from the cheek inwards, cracks running over the nose
    a=dict(dmg=(2,3),side='L');s.plate('Head',ST,BG,cut=lambda p:p[0]<.30+.10*math.sin(17*p[1]) or (p[1]>1.12+.05*math.sin(21*p[0]) and p[0]<.62),du=3,dv=3,**bk,**a)
    s.plate('Head',ST,MG,cut=lambda p:p[1]<.46-.8*p[0]+.05*math.sin(31*p[0]),du=3,dv=3,**mk,**a)
    s.K.lathe('Head',GM,[(.24,-.12),(.27,.0),(.23,.05),(.16,.05)],'z',(.42,.62,.66),12,dmg=(2,3));s.K.lathe('Head',EB,[(.15,-.05),(.14,.08),(.08,.13),(.01,.14)],'z',(.42,.62,.66),12,dmg=(2,3));s.K.cyl('Head',EH,(.42,.62,.79),.05,.06,'z',8,.01,dmg=(2,3))
    for p,q,z,r in(((.62,.95,.1),(.5,.8,.62),GM,.05),((.66,.3,.1),(.5,.42,.66),MS,.05),((.3,.2,.6),(.34,.44,.78),DK,.05),((.55,.98,.3),(.3,.86,.8),DK,.04),((.7,.55,.0),(.63,.6,.55),MS,.04)): s.rod('Head',z,p,q,r,6,**a)
    a=dict(dmg=(2,3));s.seam('Head',SL,M,[(0,.35),(.14,.2),(.24,.5),(.42,.38),(.6,.7)],.035,.02,True,side='R',**a);s.seam('Head',SL,M,[(.24,.5),(.3,.95)],.03,.02,True,side='R',**a);s.seam('Head',SL,BW,[(.02,.85),(.2,.6),(.3,.68),(.52,.35)],.04,.02,True,side='R',**a)
def eye(s,side,dmg):
    f=lambda x:1.02-.62*x;Q=[(0,.36),(0,.56),(.34,.76),(.70,.97),(.64,.72),(.34,.52)];s.hull('Head',EY,[(x,y,f(x)-.06) for x,y in Q]+[(x,y,f(x)-.3) for x,y in Q],side=side,dmg=dmg)
    Q=[(.03,.45),(.34,.625),(.6,.80),(.34,.68)];s.hull('Head',EH,[(x,y,f(x)-.035) for x,y in Q]+[(x,y,f(x)-.2) for x,y in Q],side=side,dmg=dmg)
def cheek(s,side,dmg):
    s.slab('Head',MS,[(.80,.62,.12),(.78,.1,-.2),(.66,-.3,.35),(.42,-.74,1.0),(.62,-.05,.86),(.76,.36,.5)],(.88,-.1,.45),.12,.035,side=side,dmg=dmg)
def arm(s):
    A='LeftArm';F='LeftForeArm';L=s.K.len(F)
    s.ball(A,DK,(0,0,0),.86,16,sym=True);s.K.cyl('LeftShoulder',DK,(0,1.7,0),.62,1.7,'y',14,sym=True)
    s.K.cyl('LeftShoulder',GM,(0,1.95,0),.7,.22,'y',14,sym=True)
    s.wrap('LeftShoulder',MS,[-20,25,70,110,150],[.75,.6,.55,.6,.75],[1.55,1.8,1.9,1.8,1.6],[[.8,.86,.9,.84,.76],[.74,.8,.84,.8,.72]],t=.14,b=.05)
    hexa=[(0,1),(.75,.72),(1,0),(.75,-.72),(0,-1),(-.75,-.72),(-1,0),(-.75,.72)]
    s.limb(A,DK,[(.3,0,0,.55,.58),(1.2,0,0,.56,.6),(2.75,0,0,.42,.46)],hexa,ang=50)
    s.wrap(A,GM,[-60,0,45,90,150,210],[1.0,.9,.8,.7,.8,1.0],[2.1,2.25,2.35,2.45,2.3,2.1],[[.62,.72,.74,.72,.7,.64],[.64,.76,.76,.74,.72,.64],[.5,.56,.58,.56,.55,.52]],t=.14,b=.04)
    # pauldron: hooked shell over a lower lame, its point swept up and back
    s.wrap(A,MS,[-50,0,50,95,140,185],[.0,.0,.0,.0,.0,.0],[1.15,1.35,1.55,1.68,1.5,1.2],[[1.05,1.14,1.16,1.16,1.14,1.05],[1.0,1.12,1.18,1.18,1.12,1.0],[.82,.95,1.0,1.0,.95,.85]],t=.16,b=.05,full=True)
    pauld(s,'R',None);pauld(s,'L',(0,0));pauld(s,'L',(1,1),lambda p:p[1]<.16+.14*math.sin(19*p[2]) or p[2]>.42 or p[2]<-.45);pauld(s,'L',(2,3),lambda p:not(p[2]>-.45+.3*math.sin(9*p[1]) and p[1]>-.42+.18*math.sin(11*p[2])))
    # elbow
    s.ball(F,DK,(0,0,0),.58,14,sym=True);s.K.cyl(F,MS,(0,0,0),.36,1.3,'x',14,.06,sym=True);s.K.cyl(F,DK,(0,0,0),.18,1.42,'x',10,.04,sym=True)
    # forearm: dark core, inner shell, long outer blade-plate
    s.limb(F,DK,[(.1,0,0,.46,.5),(.9,0,0,.56,.62),(L-.1,0,0,.36,.4),(L+.12,0,0,.34,.38)],hexa,ang=50);s.ball('LeftHand',DK,(0,.0,0),.42,12,sym=True)
    s.wrap(F,GM,[150,200,240,280,320,370],[.5,.75,.85,.85,.7,.45],[L-.3,L-.4,L-.45,L-.45,L-.4,L-.3],[[.66,.62,.62,.62,.66,.7],[.76,.72,.7,.7,.74,.78],[.62,.56,.54,.54,.58,.62],[.5,.46,.44,.44,.46,.5]],t=.14,b=.04)
    P=s.wrap(F,ST,[-28,20,60,92,125,165,205],[.75,.35,-.15,-.75,-.3,.3,.8],[L-.75,L-.35,L+.05,L+.42,L+.05,L-.35,L-.8],[[.72,.8,.84,.92,.84,.8,.7],[.84,.92,.92,1.06,.92,.92,.82],[.72,.8,.8,.94,.8,.8,.7],[.56,.62,.62,.74,.62,.62,.54]],hu=(3,),t=.16,b=.05,full=True)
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
def pauld(s,side,dmg,cut=None):
    A='LeftArm';d=dict(side=side,dmg=dmg);G=[[(.40,-.45,1.12),(.62,-.2,1.24),(.86,.1,1.3),(.86,.32,1.2),(.80,.5,1.08)],[(.35,-1.02,.55),(.90,-.76,.72),(1.36,-.2,.72),(1.38,.32,.62),(1.24,.78,.5)],[(.45,-1.28,-.15),(1.02,-1.04,-.12),(1.58,-.52,-.12),(1.5,.08,-.15),(1.34,.6,-.2)],[(.72,-1.5,-.95),(1.1,-1.36,-1.0),(1.52,-1.05,-1.05),(1.44,-.66,-1.0),(1.28,-.28,-.95)],[(1.26,-1.89,-2.29),(1.275,-1.88,-2.3),(1.29,-1.87,-2.3),(1.285,-1.86,-2.29),(1.275,-1.85,-2.28)]]
    P=s.plate(A,ST,G,out=(1,-.3,0),t=.16,b=.04,tip=True,hu=(2,),full=True,cut=cut,**d,**({} if cut is None else dict(du=3,dv=3)))
    if cut:
        for z,uv,w in((SL,[(.2,.2),(.4,.32),(.62,.36)],.08),(BL,[(.3,.16),(.5,.25),(.68,.3)],.05)): s.seam(A,z,P,uv,w,.02,True,**d)
def fing(a,b,ra,rb,z,w):
    a,b=A3(a),A3(b);d=nrm(b-a);u=nrm(np.cross(d,[0,0,1.]));o=[]
    for p,r in((a,ra),(b,rb)):
        for y in(1,-1):
            for zz in(1,-1): o+=[p+A3([0,0,z])+u*y*r+A3([0,0,zz*w*.65]),p+A3([0,0,z])+u*y*r*.6+A3([0,0,zz*w])]
    return o
def blk(a,b,ra,rb):
    a,b=A3(a),A3(b);d=nrm(b-a);u=nrm(np.cross(d,[.2,.1,1.]));v=np.cross(d,u);return [p+u*x*r+v*y*r for p,r in((a,ra),(b,rb)) for x,y in((1,.5),(.5,1),(-.5,1),(-1,.5),(-1,-.5),(-.5,-1),(.5,-1),(1,-.5))]
def hand(s):
    H='LeftHand';s.hull(H,HG,[(.3,.1,.36),(.3,.1,-.36),(.36,.95,.5),(.34,.95,-.5),(-.2,.1,.36),(-.2,.1,-.36),(-.22,.95,.46),(-.22,.95,-.44)])
    # knuckle wedge: one steel ram across the four fingers
    s.hull(H,ST,[(.26,.12,.3),(.26,.12,-.3),(.46,.5,.36),(.46,.5,-.36),(.66,.92,.42),(.66,.92,-.38),(.62,.95,0),(.2,.7,.56),(.2,.7,-.54),(.36,1.3,.56),(.36,1.24,-.54),(.42,1.42,.12),(.1,1.1,.5),(.1,1.1,-.5)])
    s.K.cyl(H,DK,(0,-.02,0),.44,.3,'y',12,.04,sym=True)
    for i in range(4):
        z=.46-.31*i;w=.135;e=(-.02,.09,.04,-.09)[i]
        K0,K1,K2,K3=(.22,1.0+e,0),(-.46,1.24+e,0),(-.72,.66+e*.7,0),(-.3,.46,0)
        s.hull(H,HG,fing(K0,K1,.21,.19,z,w),hand='fist');s.hull(H,HG,fing((K1[0]-.02,K1[1]-.02,0),K2,.2,.17,z,w*.98),hand='fist');s.hull(H,DK,fing(K2,K3,.16,.12,z,w*.9),hand='fist')
        l=(1.,1.1,1.04,.86)[i];d=z*.3;O=[(.2,1.+e,0),(.16,1.+e+.62*l,d*.6),(-.04,1.+e+1.06*l,d),(-.36,1.+e+1.5*l,d*1.1)]
        s.hull(H,HG,fing(O[0],O[1],.19,.16,z,w),hand='open');s.hull(H,HG,fing(O[1],O[2],.16,.13,z+d*.4,w*.95),hand='open');s.hull(H,ST,fing(O[2],O[3],.13,.025,z+d*.7,w*.8),hand='open')
        s.hull(H,DK,fing((O[1][0],O[1][1]-.12,0),(O[1][0]-.04,O[1][1]+.1,0),.13,.12,z+d*.2,w*.8),hand='open')
    s.ball(H,DK,(-.1,.32,.5),.21,8,sym=True)
    s.hull(H,HG,blk((-.12,.28,.52),(-.5,.74,.80),.21,.19),hand='fist');s.hull(H,HG,blk((-.5,.74,.80),(-.95,.92,.32),.19,.13),hand='fist')
    s.hull(H,HG,blk((-.12,.3,.52),(-.3,.72,.95),.2,.17),hand='open');s.hull(H,ST,blk((-.3,.72,.95),(-.45,1.3,1.12),.17,.04),hand='open')
def leg(s):
    U='LeftUpLeg';G='LeftLeg';L=s.K.len(U);M=s.K.len(G);oc=[(0,1),(.7,.75),(1,.1),(.75,-.7),(0,-1),(-.75,-.7),(-1,.1),(-.7,.75)]
    s.ball(U,DK,(0,0,0),.92,16,sym=True)
    s.limb(U,DK,[(.2,0,0,.72,.8),(1.3,0,0,.86,.95),(3.2,0,.0,.6,.64),(L,0,0,.46,.5)],oc,ang=50)
    # inner and rear thigh in gunmetal, outer and front in steel meeting on a hard ridge
    s.wrap(U,GM,[125,165,205,250,300],[.7,1.0,1.1,1.1,1.0],[3.2,3.0,3.0,3.2,3.4],[[.92,.92,.86,.76,.78],[1.02,1.06,.98,.86,.9],[.82,.84,.78,.7,.74],[.66,.64,.6,.58,.62]],t=.16,b=.05)
    P=s.wrap(U,ST,[-50,-18,18,55,95,135],[.95,.55,.3,.05,-.2,.2],[3.35,3.62,3.9,3.65,3.45,3.1],[[.84,.96,1.08,1.0,.98,.96],[.96,1.1,1.26,1.14,1.12,1.08],[.82,.94,1.08,.94,.9,.88],[.68,.76,.86,.76,.72,.7]],hu=(2,),t=.18,b=.05)
    Q=s.wrap(U,MS,[48,80,110,145],[-.1,-.45,-.45,.0],[1.7,2.4,2.3,1.5],[[1.12,1.14,1.12,1.08],[1.24,1.26,1.24,1.18],[1.1,1.12,1.1,1.06]],t=.16,b=.05,full=True)
    # knee
    s.ball(G,DK,(0,0,0),.68,16,sym=True);s.K.cyl(G,MS,(0,0,0),.44,1.5,'x',14,.07,sym=True);s.K.cyl(G,DK,(0,0,0),.22,1.62,'x',10,.04,sym=True)
    s.limb(G,DK,[(.1,0,0,.52,.56),(1.2,0,-.12,.72,.8),(M-.9,0,0,.4,.46),(M,0,0,.36,.4)],oc,ang=50)
    for x in(1,-1): s.plate(G,ST,[[(0,-1.25,1.02),(.09*x,-1.12,.95),(.2*x,-.98,.86)],[(0,-.35,1.3),(.36*x,-.3,1.06),(.62*x,-.2,.68)],[(0,.35,1.26),(.34*x,.3,1.04),(.6*x,.22,.68)],[(0,.95,1.12),(.16*x,.82,1.04),(.36*x,.62,.86)]],t=.2,b=.05,hv=(1,))
    # calf, then greave with the sharp shin
    s.wrap(G,GM,[75,115,155,205,245,285],[.35,.45,.6,.6,.45,.35],[3.7,3.65,3.5,3.5,3.65,3.7],[[.78,.82,.86,.86,.82,.76],[.96,1.08,1.2,1.2,1.08,.92],[.78,.84,.9,.9,.84,.74],[.56,.56,.54,.54,.56,.54]],vs=(0,.3,.65,1),t=.18,b=.05)
    P=s.wrap(G,ST,[-80,-42,0,42,80],[.4,.45,.75,.45,.3],[3.75,4.0,4.3,4.0,3.75],[[.78,.86,1.12,.88,.84],[.92,.96,1.26,1.0,1.02],[.74,.78,1.06,.8,.8],[.58,.6,.86,.6,.6]],vs=(0,.28,.65,1),hu=(2,),t=.18,b=.05)
    # calf blade
    s.edge(G,MS,[(.98,.3,-.2),(1.16,1.3,-.5),(.98,2.6,-.72),(.66,4.0,-.95)],[(.96,.2,.12),(1.12,1.3,.1),(.92,2.7,-.3),(.66,4.02,-.94)],[(.86,.35,-.55),(.9,1.3,-1.05),(.74,2.5,-1.05),(.66,3.98,-.96)],(1,0,-.4),.2)
    s.rod(G,DK,(0,2.6,-.72),(0,M-.1,-.62),.13);s.rod(G,MS,(0,3.2,-.68),(0,M+.1,-.6),.08)
def foot(s):
    F='LeftFoot';T='LeftToeBase';z0=-.41
    s.ball(F,DK,(0,0,0),.52,14,sym=True);s.K.cyl(F,GM,(0,0,0),.3,1.14,'x',12,.05,sym=True)
    s.hull(F,DK,[(.36,.1,.4),(-.36,.1,.4),(.36,-.1,-.6),(-.36,-.1,-.6),(.5,-.6,1.4),(-.4,-.6,1.4),(.3,-.5,0),(-.3,-.5,0),(.4,-.42,1.3),(-.3,-.42,1.3),(.05,-.2,1.3)])
    # instep, side plates, heel blade
    for x in(1,-1): s.plate(F,ST if x>0 else MS,[[(.02,.5,.52),(.3*x,.42,.42),(.5*x,.22,.12)],[(.06,.22,1.02),(.38*x+.03,.08,.9),(.62*x+.03,-.2,.55)],[(.12,-.2,1.62),(.4*x+.08,-.3,1.5),(.66*x+.08,-.5,1.2)]],out=(.3*x,1,.5),t=.18,b=.05)
    s.hull(F,GM,[(.6,-.05,.3),(.62,-.05,-.35),(.5,-.5,1.1),(.42,-.55,-.3),(-.6,-.05,.3),(-.62,-.05,-.35),(-.42,-.5,1.1),(-.42,-.55,-.3),(.3,.05,-.8),(-.3,.05,-.8)])
    s.hull(F,ST,[(.34,.1,-.62),(-.34,.1,-.62),(0,.3,-.92),(.3,-.4,-.4),(-.3,-.4,-.4),(.2,SOLE_,-.62),(-.2,SOLE_,-.62),(.2,SOLE_,-1.02),(-.2,SOLE_,-1.02),(0,-.3,-1.25)])
    # toe
    s.hull(T,DK,[(.52,z0,-.3),(-.52,z0,-.3),(.5,.1,-.35),(-.5,.1,-.35),(.4,z0,.9),(-.4,z0,.9),(.0,0,.6)])
    for x in(1,-1): s.plate(T,ST if x>0 else MS,[[(0,.34,-.28),(.34*x,.22,-.3),(.64*x,-.08,-.35)],[(0,.16,.45),(.34*x,.02,.4),(.62*x,-.26,.25)],[(0,-.3,1.62),(.1*x,-.34,1.5),(.26*x,-.38,1.25)]],out=(.3*x,1,.3),t=.16,b=.04)
    s.hull(T,GM,[(.6,-.2,-.25),(.6,z0,-.25),(-.6,-.2,-.25),(-.6,z0,-.25),(.56,z0,.4),(-.56,z0,.4),(.18,z0,1.42),(-.18,z0,1.42),(0,z0+.08,1.5)])
