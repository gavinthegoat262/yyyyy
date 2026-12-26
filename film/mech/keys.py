"""Pose-to-pose animation. Every action is a handful of full-body key poses, drawn as an animator would thumbnail them, with chosen
timing between them: hips lead, chest follows, head and fists arrive last, planted feet stay put.
Axes in a key: forward (towards the opponent), up, and towards the camera. 'n' limbs are nearest the camera, 'f' limbs are the far ones."""
from moves import *
from scipy.spatial.transform import Rotation as RT,Slerp
def unit(v): v=np.asarray(v,float);return v/(np.linalg.norm(v)+1e-9)
def frm(d,n): d=unit(d);n=np.asarray(n,float);n=unit(n-d*(n@d));return np.stack([d,n,np.cross(d,n)],1)
def slerp(A,B,u): r=RT.from_matrix(A.T@B).as_rotvec();return A@RT.from_rotvec(r*u).as_matrix()
EASE=dict(io=lambda u:u*u*(3-2*u),lin=lambda u:u,snap=lambda u:u**2.4,fast=lambda u:1-(1-u)**2.6,
    settle=lambda u:1-(1-u)**3,over=lambda u:1-math.exp(-5.2*u)*math.cos(5.5*u)*(1-u)**.4 if u<1 else 1.,drop=lambda u:u**1.9)
# how many frames each part runs ahead (+) or drags behind (-)
LEAD=dict(hip=1.,pel=1.,ch=.35,hd=-.3,hn=0.,hf=-.35,fn=0.,ff=0.)
BASE=dict(hip=(0,8.6,0),pel=(6,35,0),ch=(12,30,0),hd=(4,40,0),hn=('s',(2.6,-.2,.3)),hf=('s',(3.2,.2,.2)),pn=(-.3,-1,.5),pf=(-.2,-1,-.5),fn=(-2.2,0,1.3,0),ff=(2.4,0,-1.2,0),kn=(1,.1,.35),kf=(1,.1,-.25),yn=30,yf=20,st=0.)
class Mover:
    """anything that can say, for a film frame, how every bone is turned (M, relative to the rest body) and where the hips are"""
    at=np.zeros(3);grips=()
    def drift(s,f): return np.zeros(3)
    def init(s,a,face):
        s.a,s.h,s.face,s.scale=a,a.h,face,a.h.scale;s.ix=s.h.names.index;s.side={'n':'Right','f':'Left'} if face>0 else {'n':'Left','f':'Right'};s.pc={};s.gap={};J=s.h.J;w=s.h.W[:NB,[s.ix('LeftFoot'),s.ix('LeftToeBase')]].sum(1)>.5
        if not hasattr(a,'Rf'): a.grip(1.)
        s.th=J[s.ix('LeftToeBase')][1]-a.Rf[:NB][w,1].min()
    def fk(s,M,root):
        G=np.zeros((len(s.h.names),3))
        for j,p in enumerate(s.h.par): G[j]=root if p<0 else G[p]+M[p]@(s.h.J[j]-s.h.J[p])
        return G
    def joint(s,f,n): M,r,_=s.solve(f);return s.fk(M,r)[s.ix(n)]*s.scale
    def grip(s,f): return float(np.interp(f,[q[0] for q in s.grips],[q[1] for q in s.grips])) if s.grips else 1.
    def pose(s,f):
        a=s.a;h=s.h;M,r,gap=s.solve(f);a.grip(round(s.grip(f),2));h0,h1,h2=(s.joint(f-d,'Head') for d in(0,1.5,4));v=(h0-h1)/1.5*.6+(h1-h2)/2.5*.7;MH=M[a.head];wind=np.array([-.10+.05*math.sin(f*.55),.03*math.sin(f*.8),0]);h.A=list(np.tile(np.eye(3),(len(h.names),1,1)));a.verts(M,r,MH.T@(np.clip(-v*[1,.7,1]*.85,[-.66,-.4,-.66],[.66,.26,.66])+wind));q=h.V[a.src]
        for c in gap:  # a fist sent past the arm's length pulls the arm out after it, thinner on the way
            d,S0,E=gap[c];d=d*s.scale;L=np.linalg.norm(d)
            if L<.05: continue
            d=d*min(1,.35/L);S0=S0*s.scale;E=E*s.scale;sg=1 if s.side[c]=='Left' else -1;part=(a.pid[:,0]>.02)&(a.pid[:,0]<5)&(q[:,0]*sg>0);u=np.clip(a.pid[:,0]/2.,0,1)**1.25;P_=a.P+(part*u)[:,None]*d;ax=unit(E+d-S0);c_=S0+((P_-S0)@ax)[:,None]*ax;a.P=P_+((c_-P_)*min(.22,L*.05))*(part*np.sin(u*np.pi))[:,None]
        return a
from scipy.interpolate import PchipInterpolator
MIR=np.diag([-1.,1,1])
class Take(Mover):
    """a stretch of recording played as it was performed. keys: (film frame, recording frame) pairs, joined by a smooth speed curve.
    turn: extra heading, mirror: swap left and right, ex: how much the performance is pushed, aims: fists or feet steered onto a target around one frame"""
    def __init__(s,a,face,b,keys,at=(0,0),turn=0.,mirror=False,ex=.15,plant=True,yaw=None,go=None,face_at=None):
        s.init(a,face);s.b=b;s.k=np.array(keys,float);rig(s.h,b);s.A=np.array(s.h.A);s.p0=np.array([at[0],0,at[1]],float)/s.scale;s.mir=mirror;s.ex=ex;s.R=np.eye(3);s.aims=[];s.lay=[];s.go=go;s.rw={};s.sw=[s.ix(n.replace('Left','#').replace('Right','Left').replace('#','Right') if 'Left' in n or 'Right' in n else {'LHipJoint':'RHipJoint','RHipJoint':'LHipJoint','LThumb':'RThumb','RThumb':'LThumb'}.get(n,n)) for n in s.h.names]
        k=s.k;s.tm=PchipInterpolator(k[:,0],k[:,1]) if len(k)>1 else (lambda f:k[0,1]);s.v0=(k[1,1]-k[0,1])/(k[1,0]-k[0,0]) if len(k)>1 else 5.;s.v1=(k[-1,1]-k[-2,1])/(k[-1,0]-k[-2,0]) if len(k)>1 else 5.
        r0,r1=(s.raw(x)[1] for x in(s.k[0,1],s.k[-1,1]));d=r1-r0
        if face_at is not None:  # face_at: a recording frame (use where the hips point) or (frame, joint) (use where that fist or foot points)
            q,j=face_at if isinstance(face_at,tuple) else (face_at,None);M,r=s.raw(q)
            if j: v=s.fk(M,r)[s.ix(j)]-r;yaw=math.degrees(math.atan2(v[0],v[2]))
            else: v=M[0][:,2]+.0;yaw=math.degrees(math.atan2(v[0],v[2]))
        if yaw is None:
            if np.hypot(d[0],d[2])>5: yaw=math.degrees(math.atan2(d[0],d[2]))
            else: M=s.raw(s.k[0,1])[0][0];yaw=math.degrees(math.atan2(M[0,2],M[2,2]))
        s.R=axis(Y3,face*90+turn*face-yaw);s.rw={};s.r0=s.raw(s.k[0,1])[1]*[1,0,1]
        F=np.arange(math.floor(s.k[0,0])-4,s.k[-1,0]+8,1.);s.F=F;D=[s.base(f) for f in F];G=np.array([s.fk(*q) for q in D]);T=[G[:,s.ix(n)] for n in('LeftToeBase','RightToeBase','LeftFoot','RightFoot')]
        lo=np.minimum(T[0][:,1],T[1][:,1])-s.th;s.lo=np.convolve(np.pad(np.minimum(lo,1.5),2,'edge'),np.ones(5)/5,'valid') if plant else lo*0+np.percentile(lo,8)
        s.pins={}
        if plant:
            for i,sd in enumerate(('Left','Right')):
                P=T[i]-np.stack([0*s.lo,s.lo,0*s.lo],1);v=np.linalg.norm(np.gradient(P,axis=0)[:,[0,2]],axis=1);on=(v<.42)&(P[:,1]-s.th<.45);W=np.zeros(len(F));O=np.zeros((len(F),3));a_=0
                while a_<len(F):
                    if not on[a_]: a_+=1;continue
                    e=a_
                    while e+1<len(F) and on[e+1]: e+=1
                    if e-a_>=1:
                        c=P[a_:e+1].mean(0);c[1]=s.th
                        for q in range(max(0,a_-2),min(len(F),e+3)): w=1. if a_<=q<=e else (.55 if q in(a_-1,e+1) else .15);O[q]=c-P[q] if w>W[q] else O[q];W[q]=max(w,W[q])
                    a_=e+1
                s.pins[sd]=O*W[:,None]
        s.pc={}
    def raw(s,x):
        k=round(x,2)
        if k not in s.rw:
            rig(s.h,s.b);Q,r=pose(s.b,s.h,x);M=Q@s.A
            if s.mir: M=(MIR@M@MIR)[s.sw];r=MIR@r
            s.rw[k]=(s.R@M,s.R@r)
        return s.rw[k]
    def rec(s,f): k=s.k;return float(s.tm(f)) if k[0,0]<=f<=k[-1,0] else k[0,1]+(f-k[0,0])*s.v0 if f<k[0,0] else k[-1,1]+(f-k[-1,0])*s.v1*.6
    def base(s,f):
        """the performance at film frame f, with poses pushed a little further than they were acted"""
        x=s.rec(f);M,r=s.raw(x)
        if s.ex:
            v=max(abs(s.rec(f+1)-s.rec(f-1))/2,2.);N=[s.raw(x+d*v)[0] for d in(-6,-3,3,6)];A_=polar(sum(N)+M*1.);O=M.copy()
            for n in('LowerBack','Spine','Spine1','Neck','Neck1','Head','LeftArm','LeftForeArm','RightArm','RightForeArm'): j=s.ix(n);O[j]=slerp(A_[j],M[j],1+s.ex)
            for sd in('Left','Right'):
                for n in('Hand','FingerBase','HandFinger1'): O[s.ix(sd+n)]=O[s.ix(sd+'ForeArm')]
                O[s.ix(sd[0]+'Thumb')]=O[s.ix(sd+'ForeArm')]
            M=O
        r=r-s.r0+s.p0+(np.array([s.go(f)*s.face,0,0])/s.scale if s.go else 0);return M,r
    def drift(s,f): return np.zeros(3)
    def bend(s,M,root,up,mid,end,T):
        """two-bone reach that keeps the elbow or knee pointing the way the performer had it"""
        G=s.fk(M,root);a,b,c=(G[s.ix(k)] for k in(up,mid,end));J=s.h.J;l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b);u=T-a;R=np.linalg.norm(u);u=u/(R+1e-9);r=min(max(R,abs(l1-l2)*1.05+.02),(l1+l2)*.993);w0=unit(c-a);p=b-a;p=p-w0*(p@w0);p=rotv(w0,u)@(p if np.linalg.norm(p)>.05 else np.array([s.face*.3,0,0]));p=unit(p-u*(p@u));x=(l1*l1-l2*l2+r*r)/(2*r);y=math.sqrt(max(0,l1*l1-x*x));k=a+u*x+p*y;e=a+u*r
        A1=rotv(b-a,k-a);A2=rotv(c-b,e-k);kid=s.kids(mid,end);M[s.ix(up)]=A1@M[s.ix(up)];M[s.ix(mid)]=A2@M[s.ix(mid)];return M,kid,A2,(T-e,a,e)
    def kids(s,mid,end): sd=mid[:-7] if 'ForeArm' in mid else None;return [s.ix(sd+n) for n in('Hand','FingerBase','HandFinger1')]+[s.ix(sd[0]+'Thumb')] if sd else []
    def aim(s,limb,t,target,rise=3.5,hold=1.,fall=6.):
        """limb: n or f hand, kn or kf foot; target: world point or function of the frame"""
        s.aims.append((limb,t,target,rise,hold,fall));s.pc={};return s
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        M,r=s.base(f);M=M.copy();r=r-[0,float(np.interp(f,s.F,s.lo)),0]
        for bone,ax,fn in s.lay:
            d=fn(f)
            if abs(d)>.05:
                R=axis(ax,d);j=s.ix(bone);kid=[j]
                for q in range(len(s.h.names)):
                    if s.h.par[q] in kid and q not in kid: kid.append(q)
                M[kid]=R@M[kid]
        gap={}
        for sd,O in s.pins.items():
            o=np.array([np.interp(f,s.F,O[:,i]) for i in range(3)])
            if np.linalg.norm(o)>.01: G=s.fk(M,r);keep=M[s.ix(sd+'Foot')].copy();M,_,_,_=s.bend(M,r,sd+'UpLeg',sd+'Leg',sd+'Foot',G[s.ix(sd+'Foot')]+o);M[s.ix(sd+'Foot')]=M[s.ix(sd+'ToeBase')]=keep
        for limb,t,tg,rise,hold,fall in s.aims:
            w=sm(lin(f,t-rise,t)) if f<t else 1-sm(lin(f,t+hold,t+hold+fall))
            if w<.002: continue
            P=np.asarray(tg(f) if callable(tg) else tg,float)/s.scale;G=s.fk(M,r)
            if limb in 'nf': sd=s.side[limb];h=s.ix(sd+'Hand');M,kid,A2,g=s.bend(M,r,sd+'Arm',sd+'ForeArm',sd+'Hand',G[h]*(1-w)+P*w);M[kid]=A2@M[kid];gap[limb]=(g[0]*w,g[1],g[2])
            else: sd=s.side[limb[1]];h=s.ix(sd+'Foot');keep=M[h].copy();M,_,_,_=s.bend(M,r,sd+'UpLeg',sd+'Leg',sd+'Foot',G[h]*(1-w)+P*w);M[h]=M[s.ix(sd+'ToeBase')]=keep
        s.pc[k]=(M,r,gap);return s.pc[k]
class Blend(Mover):
    """one performance stepping into the next. The planted foot does not move; the other one lifts and steps. Legs go first, then the chest, then the arms"""
    def __init__(s,p,q,f0,f1,plant=None,lift=1.1,arms=2.,place=True):
        s.init(p.a,p.face);s.p,s.q,s.f0,s.f1,s.plant,s.lift,s.arms=p,q,f0,f1,plant,lift,arms;s.grips=()
        if plant and place:  # stand the second performance on the foot that stays down
            j=s.side[plant]+'ToeBase';d=(p.joint((f0+f1)/2,j)-q.joint((f0+f1)/2,j))*[1,0,1]/s.scale;s.shift(q,d)
    @staticmethod
    def shift(q,d):
        while isinstance(q,Blend): Blend.shift(q.p,d);q=q.q
        if isinstance(q,Take): q.p0=q.p0+d;q.pc={};
        q.pc={}
    def grip(s,f): u=sm(lin(f,s.f0,s.f1));return s.p.grip(f)*(1-u)+s.q.grip(f)*u
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        if f<=s.f0-2: return s.p.solve(f)
        if f>=s.f1+s.arms+1: return s.q.solve(f)
        A,B=s.p.solve(f),s.q.solve(f);w=lambda d:sm(lin(f,s.f0+d,s.f1+d));M=A[0].copy();lg=lambda n:n in('Hips','LHipJoint','RHipJoint') or 'Leg' in n or 'Foot' in n or 'Toe' in n
        for j,n in enumerate(s.h.names): M[j]=slerp(A[0][j],B[0][j],w(0 if lg(n) else .6 if 'Spine' in n or 'Back' in n or 'Neck' in n or n=='Head' else s.arms))
        r=A[1]*(1-w(0))+B[1]*w(0)
        if s.plant:
            r=r-[0,.35*math.sin(math.pi*w(0)),0];ga,gb,g=s.fk(*A[:2]),s.fk(*B[:2]),None
            for c in 'nf':
                sd=s.side[c];h=s.ix(sd+'Foot');u=w(0) if c==s.plant else sm(lin(f,s.f0+(s.f1-s.f0)*.25,s.f1));T=ga[h]*(1-u)+gb[h]*u+[0,(0 if c==s.plant else s.lift*math.sin(math.pi*u)),0];keep=M[h].copy();M,_,_,_=Take.bend(s,M,r,sd+'UpLeg',sd+'Leg',sd+'Foot',T);M[h]=M[s.ix(sd+'ToeBase')]=keep
        s.pc[k]=(M,r,{c:(np.asarray(g[0])*w(0),g[1],g[2]) for c,g in B[2].items()} if f>(s.f0+s.f1)/2 else {});return s.pc[k]
    def kids(s,m,e): return Take.kids(s,m,e)
class Over(Mover):
    """anything layered on top of a performance: a blow rippling through the body, travel, height"""
    def __init__(s,p,lay=(),off=None): s.init(p.a,p.face);s.p,s.lay,s.off=p,list(lay),off;s.grips=();s.aims=[]
    def grip(s,f): return s.p.grip(f)
    aim=Take.aim;bend=Take.bend;kids=Take.kids
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        M,r,gap=s.p.solve(f);M=M.copy();gap=dict(gap)
        for bone,ax,fn in s.lay:
            d=fn(f)
            if abs(d)>.05: R=axis(ax,d);kid=s.tree(bone);M[kid]=R@M[kid]
        if s.off: r=r+np.asarray(s.off(f),float)/s.scale
        for limb,t,tg,rise,hold,fall in s.aims:
            w=sm(lin(f,t-rise,t)) if f<t else 1-sm(lin(f,t+hold,t+hold+fall))
            if w<.002: continue
            P=np.asarray(tg(f) if callable(tg) else tg,float)/s.scale;G=s.fk(M,r)
            if limb in 'nf': sd=s.side[limb];h=s.ix(sd+'Hand');M,kid,A2,g=s.bend(M,r,sd+'Arm',sd+'ForeArm',sd+'Hand',G[h]*(1-w)+P*w);M[kid]=A2@M[kid];gap[limb]=(g[0]*w,g[1],g[2])
            else: sd=s.side[limb[1]];h=s.ix(sd+'Foot');keep=M[h].copy();M,_,_,_=s.bend(M,r,sd+'UpLeg',sd+'Leg',sd+'Foot',G[h]*(1-w)+P*w);M[h]=M[s.ix(sd+'ToeBase')]=keep
        s.pc[k]=(M,r,gap);return s.pc[k]
    def tree(s,bone):
        c=s.__dict__.setdefault('tr',{})
        if bone not in c:
            kid=[0 if bone=='all' else s.ix(bone)]
            for q in range(len(s.h.names)):
                if s.h.par[q] in kid and q not in kid: kid.append(q)
            c[bone]=kid
        return c[bone]
class Low(Mover):
    """sinks or rises over feet that stay where they are: d(f) is how far the hips drop"""
    aims=();bend=Take.bend;kids=Take.kids
    def __init__(s,p,d,fwd=0.): s.init(p.a,p.face);s.p,s.d,s.fwd=p,d,fwd;s.grips=()
    def grip(s,f): return s.p.grip(f)
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        M,r,gap=s.p.solve(f);D=s.d(f)
        if abs(D)>.02:
            G=s.fk(M,r);M=M.copy();r=r+np.array([s.fwd*D,-D,0])/s.scale
            for sd in('Left','Right'): h=s.ix(sd+'Foot');keep=M[h].copy();M,_,_,_=s.bend(M,r,sd+'UpLeg',sd+'Leg',sd+'Foot',G[h]);M[h]=M[s.ix(sd+'ToeBase')]=keep
        s.pc[k]=(M,r,gap);return s.pc[k]
class Steps(Mover):
    """nobody glides: wherever a grounded foot would slide, it stays put and then takes a step, one foot after the other"""
    aims=();bend=Take.bend;kids=Take.kids
    def __init__(s,p,a0,a1,free=()):
        s.init(p.a,p.face);s.p=p;s.grips=();F=np.arange(a0-1,a1+2);s.F=F;P={};S={}
        for sd in('Left','Right'):
            P[sd]=np.array([p.joint(f,sd+'ToeBase') for f in F]);v=np.r_[np.linalg.norm(np.diff(P[sd][:,[0,2]],axis=0),axis=1),0];low=P[sd][:,1]-p.th*p.scale<.45;on=low&np.r_[low[1:],False]&(v>.28)&~np.array([any(q<=f<=r for q,r in free) for f in F]);S[sd]=[];i=0
            while i<len(F):
                if not on[i]: i+=1;continue
                e=i
                while e+1<len(F) and (on[e+1] or (e+2<len(F) and on[e+2])): e+=1
                e=min(e+1,len(F)-1);D=np.linalg.norm((P[sd][e]-P[sd][i])[[0,2]])
                if D>.7:
                    n=max(1,int(round(min(D/5.5,(e-i)/7))));c=np.linspace(i,e,n+1).round().astype(int);S[sd]+=[(int(x),int(y)) for x,y in zip(c,c[1:])]
                i=e+1
        s.O={sd:np.zeros((len(F),3)) for sd in P}
        for sd,ot in(('Left','Right'),('Right','Left')):
            for a,b in S[sd]:
                both=[(q,r) for q,r in S[ot] if min(b,r)-max(a,q)>1];d=P[sd][b]-P[sd][a];u0,u1=.1,.9
                if both:  # the foot that is ahead in the direction of travel goes first
                    m=(a+b)//2;first=(P[sd][m]-P[ot][m])@d>0;u0,u1=(0.,.55) if first else (.45,1.)
                for k in range(a,b+1):
                    u=sm(((k-a)/max(b-a,1)-u0)/(u1-u0));T=P[sd][a]+d*u;T[1]=P[sd][k][1]+min(1.3,.35*np.linalg.norm(d))*math.sin(math.pi*u);s.O[sd][k]=T-P[sd][k]
    def grip(s,f): return s.p.grip(f)
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        M,r,gap=s.p.solve(f);M=M.copy()
        for sd,O in s.O.items():
            o=np.array([np.interp(f,s.F,O[:,i]) for i in range(3)])/s.scale
            if np.linalg.norm(o)>.01: G=s.fk(M,r);h=s.ix(sd+'Foot');keep=M[h].copy();M,_,_,_=s.bend(M,r,sd+'UpLeg',sd+'Leg',sd+'Foot',G[h]+o);M[h]=M[s.ix(sd+'ToeBase')]=keep
        s.pc[k]=(M,r,gap);return s.pc[k]
class Loose(Mover):
    """nothing above the hips arrives together: the ribs trail the hips, the head and arms trail the ribs, the hands come last, and all of it swings a little past and settles.
    every bone follows its own recorded turn like a weight on a damped spring; close to a contact the spring is stiff so blows still land where they were aimed"""
    LAG=(('LowerBack',.6),('Spine1',1.5),('Spine',1.1),('Neck',2.),('Head',2.6),('Shoulder',1.),('ForeArm',1.7),('Arm',1.25),('Hand',2.1),('Finger',2.3),('Thumb',2.3))
    def __init__(s,p,hits=(),k=1.,zeta=.48):
        s.init(p.a,p.face);s.p,s.hits,s.k,s.zeta=p,list(hits),k,zeta;s.grips=();s.aims=();s.dents=[];G={}
        for i,n in enumerate(p.h.names):
            for key,l in s.LAG:
                if key in n: G.setdefault(l,[]).append(i);break
        s.grp=[(l*k,np.array(v),1.35 if l in(.6,1.5,1.1,2.,2.6) else 1.) for l,v in G.items()]
    limp=None
    def grip(s,f): return min(s.p.grip(f),float(np.interp(f,*zip(*s.limp)))) if s.limp else s.p.grip(f)
    def pose(s,f):
        """flesh gives: a blow pushes in where it lands, springs back past flat and settles"""
        a=super().pose(f);hw=s.h.W[:,[s.ix('Neck'),s.ix('Head')]].sum(1)[a.src][:,None]  # how much each point belongs to the head
        for t,P,j,w,k in s.dents:
            if not t-.05<=f<t+8: continue
            u=f-t;m=float(np.interp(u,[-.05,0,1,3.4,4.8,6,7.2,8],[0,.8,1.,.95,.35,-.42,.12,0]))*(1.05 if j=='Head' else 1.7)*k**.5;c=P+s.joint(f,j)-s.joint(t,j);r=1.25 if j=='Head' else 2.3;w=w/np.linalg.norm(w);h=j=='Head';C=s.joint(f,j)+(np.array([0,.5,0]) if h else 0);q=m/(1.05 if h else 1.7)
            def give(X):
                D=X-c;X=X+np.exp(-(D**2).sum(1)/(2*r*r))[:,None]*w*m
                # and the whole head or trunk flattens along the blow and bulges across it
                D=X-C;g=1-np.clip((np.linalg.norm(D,axis=1)-(1.5 if h else 2.2))/(1.3 if h else 2.6),0,1);g=(g*g*(3-2*g))[:,None];z=(D@w)[:,None]*w;return X+g*q*(-.46*z+.24*(D-z))
            # a head blow takes the hair with it; after a body blow the head rides along in one piece
            if h: a.P,a.H=give(a.P),give(a.H)
            else: n=s.joint(f,'Neck')[None];n=give(n)-n;hw_=np.clip(hw,0,1);a.P=a.P+(give(a.P)-a.P)*(1-hw_)+n*hw_;a.H=a.H+n
        return a
    def free(s,f): return float(min([1.]+[1-sm(lin(f,t-2.6,t-.4)) if f<t else sm(lin(f,t+.9,t+3.2)) for t in s.hits]))
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        M,r,gap=s.p.solve(f);w=s.free(f)
        if w>.01:
            M=M.copy();g=math.floor(f*2)/2;n=20;T=[g-i*.5 for i in range(n)];U=np.stack([s.p.solve(t)[0] for t in T]);now=M.copy()
            for lag,ix,am in s.grp:
                wn=2*s.zeta/lag;wd=wn*math.sqrt(1-s.zeta**2);tau=f-np.array(T);h=np.exp(-s.zeta*wn*tau)*np.sin(wd*tau)
                if abs(h.sum())<1e-6: continue
                h/=h.sum();q=np.einsum('bji,tbjk->tbik',now[ix],U[:,ix]);v=RT.from_matrix(q.reshape(-1,3,3)).as_rotvec().reshape(n,len(ix),3);x=(h[:,None,None]*v).sum(0)*w*am
                L=np.linalg.norm(x,axis=1,keepdims=True);x*=np.minimum(1,.75/(L+1e-9));M[ix]=now[ix]@RT.from_rotvec(x).as_matrix()
        s.pc[k]=(M,r,gap);return s.pc[k]
class Ground(Mover):
    """whatever part of him is lowest touches the grass; arc(f) is how high he is off it"""
    aims=()
    def __init__(s,p,arc): s.init(p.a,p.face);s.p,s.arc=p,arc;s.grips=();s.pad=np.array([1.25 if n=='Head' else 1.45 if n in('Hips','LowerBack','Spine','Spine1') else 1. if 'Shoulder' in n or n.endswith('Arm') and 'Fore' not in n or 'UpLeg' in n else p.th*p.scale if 'Foot' in n or 'Toe' in n else .55 for n in p.h.names])
    def grip(s,f): return s.p.grip(f)
    def solve(s,f):
        k=round(f,3)
        if k not in s.pc: M,r,gap=s.p.solve(f);r=np.array(r,float);r[1]+=(s.arc(f)-(s.fk(M,r)[:,1]*s.scale-s.pad).min())/s.scale;s.pc[k]=(M,r,gap)
        return s.pc[k]
def move(q,d):
    """shift a whole chain of performances"""
    d=np.asarray(d,float)
    if isinstance(q,Blend): move(q.p,d);move(q.q,d)
    elif isinstance(q,Over): move(q.p,d)
    else: q.p0=q.p0+d/q.scale
    q.pc={}
def struck(t,d,kind='face',p=1.,twist=0):
    """how a blow travels: the part that is hit goes first and furthest, the rest is dragged after it, arms last. d: which way he is knocked (+1 = to the right of the screen)"""
    p=p*1.45
    Z=lambda b,k,l,rise,fall:(b,Z3,lambda x:pulse(x,t+l,k*p,rise,fall));Yy=lambda b,k,l,rise,fall:(b,Y3,lambda x:pulse(x,t+l,k*p,rise,fall))
    if kind=='face': L=[Z('Neck',-d*46,0,1,10),Yy('Neck',twist*.7,0,1,9),Yy('Spine1',twist*.5,.6,1,11),Z('Spine1',-d*22,.6,1,11),Z('LowerBack',-d*13,1.2,2,12),Z('LeftArm',-d*30,1.4,2,12),Z('RightArm',-d*24,1.8,2,13),Z('LeftForeArm',d*30,2.4,2,11),Z('RightForeArm',d*26,2.8,2,11)]
    elif kind=='body': L=[Z('LowerBack',d*24,0,1,16),Z('Spine1',d*30,.4,1,15),Z('Neck',d*34,1.2,2,13),Z('LeftArm',d*20,1.,2,12),Z('RightArm',d*26,1.4,2,12)]
    elif kind=='chin': L=[Z('Neck',-d*62,0,1,12),Z('Spine1',-d*30,.6,1,13),Z('LowerBack',-d*22,1.2,2,13),Z('LeftArm',-d*52,1.6,2,13),Z('RightArm',-d*44,2.,3,14),Z('LeftForeArm',-d*24,2.4,3,12),Z('RightForeArm',-d*20,2.8,3,12)]
    else: L=[Z('LowerBack',d*26,0,1,12),Z('Spine1',d*16,.2,1,11),Z('Neck',d*14,1.,1,11),Z('LeftArm',d*70,.8,2,13),Z('RightArm',d*62,1.2,2,13),Z('LeftForeArm',d*20,2,2,10),Z('RightForeArm',d*20,2.4,2,10)]
    return L
# springs: (stiffness per frame, damping); a spring trails its target by about 2*damping/stiffness frames, which `ahead` gives back
SPR=dict(pel=(1.5,.75),ch=(1.05,.55),hd=(.80,.45),hn=(.95,.50),hf=(.85,.48))
class Act(Mover):
    def __init__(s,a,face):
        s.init(a,face);s.K=[];s.lead=dict(LEAD);s.bk=None;s.life=lambda f:1.
    def key(s,f,ease='io',base=None,**k):
        """a pose at film frame f; anything not given is held from the pose before (or from the pose at frame `base`). x=1: hit this pose exactly, no springiness"""
        p=dict(BASE,x=0.) if not s.K else dict(s.K[-1][1] if base is None else [q for q in s.K if q[0]==base][0][1],x=0.);p.update(k);s.K.append((float(f),p,ease));s.pc={};s.bk=None;return s
    def two(s,f):
        K=s.K
        if f<=K[0][0]: return K[0][1],K[0][1],0.,'io'
        for p,q in zip(K,K[1:]):
            if f<q[0]: return p[1],q[1],(f-p[0])/(q[0]-p[0]),q[2]
        return K[-1][1],K[-1][1],0.,'io'
    def val(s,c,f,n=None):
        p,q,u,e=s.two(f+s.lead.get(n or c,0.));e=e if isinstance(e,str) else e.get(n or c,e.get('*','io'));u=EASE[e](u) if u else 0.;a,b=np.array(p[c],float),np.array(q[c],float);return a+(b-a)*u
    def bake(s):
        """run every loose part through its spring once, a quarter frame at a time"""
        dt=.25;T=np.arange(s.K[0][0]-6,s.K[-1][0]+14,dt);s.T=T;s.bk={};X=np.array([s.val('x',t) for t in T]).ravel()
        for c,(w,z) in SPR.items():
            ah=2*z/w;Y=np.array([s.val(c,t+ah) if c[0]!='h' or c=='hd' else s.hand(c[1],t+ah) for t in T]);R=np.array([s.val(c,t) if c[0]!='h' or c=='hd' else s.hand(c[1],t) for t in T]);p=Y[0].copy();v=np.zeros(3);O=[]
            for i in range(len(T)):
                v=v+(w*w*(Y[i]-p)-2*z*w*v)*dt;p=p+v*dt;x=X[i]**2
                if x>0: g=(R[i]-R[i-1])/dt if i else v*0;p=p*(1-x)+R[i]*x;v=v*(1-x)+g*x*.55
                O.append(p.copy())
            s.bk[c]=np.array(O)
    def soft(s,c,f): return np.array([np.interp(f,s.T,s.bk[c][:,i]) for i in range(3)])
    def hand(s,c,f):
        """hand target as an offset from the resting shoulder, whatever space the key used"""
        k='h'+c;p,q,u,e=s.two(f+s.lead[k]);e=e if isinstance(e,str) else e.get(k,e.get('*','io'));u=EASE[e](u) if u else 0.
        def o(kp):
            m,v=kp[k];v=np.asarray(v(f) if callable(v) else v,float)
            if m=='s': return v
            sh=s.shoulder(c,f);w=v if m=='w' else s.val('hip',f)+[s.face*v[0],v[1],v[2]];d=w-sh;return np.array([s.face*d[0],d[1],d[2]])
        return o(p)*(1-u)+o(q)*u
    def trunk(s,P,C,H,hip):
        ix=s.ix;M=np.tile(np.eye(3),(len(s.h.names),1,1))
        for n,u in(('Hips',0),('LHipJoint',0),('RHipJoint',0),('LowerBack',.3),('Spine',.65),('Spine1',1)): M[ix(n)]=slerp(P,C,u)
        M[ix('Neck')]=slerp(C,H,.45);M[ix('Neck1')]=slerp(C,H,.75);M[ix('Head')]=H;return M
    def chain(s,M,hip,n):
        L=[];j=s.ix(n)
        while j>=0: L.append(j);j=s.h.par[j]
        G=hip
        for p,j in zip(L[::-1],L[-2::-1]): G=G+M[p]@(s.h.J[j]-s.h.J[p])
        return G
    def shoulder(s,c,f):
        M=s.trunk(s.ori(s.val('pel',f)),s.ori(s.val('ch',f)),s.ori(s.val('hd',f)),0);sd=s.side[c];M[s.ix(sd+'Shoulder')]=M[s.ix('Spine1')];return s.chain(M,s.val('hip',f)/s.scale,sd+'Arm')*s.scale
    def ori(s,t): lean,yaw,tilt=t;return axis(Z3,-s.face*lean)@axis(X3,tilt)@axis(Y3,s.face*(90-yaw))
    def limb(s,M,up,mid,end,H,T,pole,n0,mx=.985):
        J=s.h.J;ix=s.ix;a,b,c=J[ix(up)],J[ix(mid)],J[ix(end)];l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b);u=T-H;R=np.linalg.norm(u);u=u/(R+1e-9);r=min(max(R,abs(l1-l2)*1.05+.02,(l1+l2)*.3),(l1+l2)*mx);p=np.asarray(pole,float);p=unit(p-u*(p@u));x=(l1*l1-l2*l2+r*r)/(2*r);y=math.sqrt(max(0,l1*l1-x*x));k=H+u*x+p*y;e=H+u*r;n=np.cross(p,u)
        M[ix(up)]=frm(k-H,n)@frm(b-a,n0).T;M[ix(mid)]=frm(e-k,n)@frm(c-b,n0).T;return e
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        if s.bk is None: s.bake()
        h=s.h;ix=s.ix;J=h.J;fc=s.face;sc=s.scale;W=lambda v:np.array([fc*v[0],v[1],v[2]],float);L=s.life(f);b1,b2=math.sin(f*.42),math.sin(f*.42-.9);hip=(s.val('hip',f)+np.array([.10*math.sin(f*.21),.10*b1,.05*math.sin(f*.17)])*L)/sc
        M=s.trunk(s.ori(s.soft('pel',f)+[1.2*b1*L,0,0]),s.ori(s.soft('ch',f)+[-2.6*b2*L,1.5*b1*L,0]),s.ori(s.soft('hd',f)+[2.*b2*L,0,1.*b1*L]),hip);gap={}
        for c in 'nf':
            sd=s.side[c];S1,Ar,Fo,Ha=sd+'Shoulder',sd+'Arm',sd+'ForeArm',sd+'Hand';C=M[ix('Spine1')];M[ix(S1)]=C;S_=s.chain(M,hip,S1);sh0=S_+C@(J[ix(Ar)]-J[ix(S1)]);o=W(s.soft('h'+c,f)+np.array([.10*b2,.16*math.sin(f*.42-1.7),0])*L)/sc;x=float(s.val('x',f)[()]) if np.ndim(s.val('x',f))==0 else float(s.val('x',f).ravel()[0])
            T=sh0+o;d=unit(o);r0=C@unit(J[ix(Ar)]-J[ix(S1)]);R=rotv(r0,unit(r0+d*.42));M[ix(S1)]=slerp(np.eye(3),R,min(1,np.linalg.norm(o)/4.6))@axis(X3,0)@C;H0=S_+M[ix(S1)]@(J[ix(Ar)]-J[ix(S1)]);kp=s.two(f+s.lead['h'+c]);wv=[q for q in(kp[0]['h'+c],kp[1]['h'+c]) if q[0]=='w']
            T=T if x>.6 and wv else H0+o*(1-.0);n0=np.cross(J[ix(Fo)]-J[ix(Ar)],J[ix(Ha)]-J[ix(Fo)]);E=s.limb(M,Ar,Fo,Ha,H0,T,W(s.val('p'+c,f,'h'+c)),n0);gap[c]=(T-E,H0,E)
            for n in(Ha,sd+'FingerBase',sd+'HandFinger1',sd[0]+'Thumb'): M[ix(n)]=M[ix(Fo)]
        for c in 'nf':
            sd=s.side[c];U,Lg,F,T_=sd+'UpLeg',sd+'Leg',sd+'Foot',sd+'ToeBase';x,y,z,fp=s.val('f'+c,f);MF=axis(Z3,-fc*fp)@axis(Y3,fc*(90-float(s.val('y'+c,f,'f'+c))));toe=np.array([x/sc,y/sc+s.th,z/sc]);ank=toe+MF@(J[ix(F)]-J[ix(T_)]);H0=s.chain(M,hip,U);n0=np.cross([0,0,1.],unit(J[ix(F)]-J[ix(U)]));s.limb(M,U,Lg,F,H0,ank,W(s.val('k'+c,f,'f'+c)),n0,.992);M[ix(F)]=M[ix(T_)]=MF
        s.pc[k]=(M,hip,gap);return s.pc[k]
# ---------------------------------------------------------------- quick look: capsule figures, no render
LIMBS=[('Hips','Spine1',1.25),('Spine1','Neck',1.35),('LeftArm','RightArm',.9),('Neck','Head',.7)]+[(a+x,a+y,w) for a in('Left','Right') for x,y,w in(('UpLeg','Leg',.85),('Leg','Foot',.55),('Foot','ToeBase',.45),('Arm','ForeArm',.6),('ForeArm','Hand',.5),('Hand','HandFinger1',.62))]
def look(eye,at,fov,roll=0,W=480,H=270):
    eye,at=np.array(eye,float),np.array(at,float);z=unit(eye-at);x=unit(np.cross([0,1,0],z));y=np.cross(z,x);r=np.radians(roll);x,y=x*np.cos(r)+y*np.sin(r),y*np.cos(r)-x*np.sin(r);fo=H/2/math.tan(math.radians(fov/2))
    def pr(P): d=np.asarray(P,float)-eye;w=-(d@z);return np.array([W/2+fo*(d@x)/w,H/2-fo*(d@y)/w,fo/w,w])
    return pr
def sketch(ms,f,pr,W=480,H=270,label=''):
    im=np.full((H*2,W*2,3),(236,226,205),np.uint8);g=[pr([x,0,z])[:2] for x,z in((-200,-60),(200,-60),(200,18),(-200,18))];cv2.fillPoly(im,[(np.array(g)*2).astype(int)],(150,190,150));L=[]
    for m,col in zip(ms,((190,110,50),(150,70,120))):
        if m is None: continue
        Q,r,_=m.solve(f);G=m.fk(Q,r)*m.scale;nr=m.side['n'];ix=m.ix
        for a,b,w in LIMBS:
            p,q=pr(G[ix(a)]),pr(G[ix(b)]);far=(nr not in a) and ('Left' in a or 'Right' in a) and a!='LeftArm' or (a=='LeftArm' and b!='RightArm' and nr!='Left');k=.62 if far else 1.;glove=('Hand' in a) or 'Foot' in a or (a.endswith('Leg') and not a.endswith('UpLeg'));c=(40,140,245) if glove and m.face>0 else (60,60,66) if glove else col;L.append(((p[3]+q[3])/2,p,q,w,tuple(int(v*k) for v in c)))
        hd=G[ix('Head')];M=Q[ix('Head')];c=pr(hd+M@[0,.75,.1]*m.scale);n=pr(hd+M@[0,.75,1.7]*m.scale);L.append((c[3],c,n,-1.05,(70,60,60) if m.face>0 else (240,240,240)))
    for z,p,q,w,c in sorted(L,key=lambda t:-t[0]):
        P,Q_=tuple((p[:2]*2).astype(int)),tuple((q[:2]*2).astype(int));t=max(2,int(abs(w)*p[2]*2*1.15))
        if w<0: cv2.circle(im,P,int(t*1.05)+2,(20,20,20),-1);cv2.circle(im,P,int(t*1.05),c,-1);cv2.line(im,P,Q_,(120,170,230),min(240,max(2,t//3)))
        else: t=min(t,240);cv2.line(im,P,Q_,(20,20,20),t+4);cv2.line(im,P,Q_,c,t)
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA);cv2.putText(im,label,(5,16),0,.5,(0,0,200),1,cv2.LINE_AA);return im
