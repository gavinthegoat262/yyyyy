"""Hard-surface mechs: rigid armour parts riding on the human skeleton, so every recorded performance drives them.

A design module (atlas_a.py for CINDER, atlas_b.py for ARGENT) supplies  ZONES  and  build(K).
LOCAL FRAMES (what coordinates mean when you add a part to a bone; design the LEFT side only, use sym=True to mirror it):
  Hips LowerBack Spine Spine1 Neck Head and every Foot/ToeBase : origin at the joint, x = the mech's own left, y = up, z = front
  LeftShoulder LeftArm LeftForeArm LeftUpLeg LeftLeg            : origin at the joint, y = ALONG the bone towards the next joint (0..K.len(bone)), x = outwards, z = front
  LeftHand                                                       : origin at the wrist, y = towards the knuckles, x = back of the hand (outwards), z = thumb side
World sizes: body 17.5 tall. Sole of the foot is at y=-0.86 below the ankle in the Foot frame (SOLE)."""
import numpy as np,math
from scipy.spatial import ConvexHull
from cast import Actor,NB,RD,cubes
from body import V0
SOLE=-.86;JC=None
def unit(v): v=np.asarray(v,float);return v/(np.linalg.norm(v)+1e-9)
class Kit:
    """collects parts. every add call takes bone, zone (id from ZONES), geometry, then options:
    sym=True mirrors a left part to the right; smooth=True shades it round; tag='name' lets the film hide/show it (mech.show/hide sets);
    dmg=(a,b) shows it only while a <= damage level <= b; hand='fist'|'open' ties it to the hand state; at=(x,y,z) rot=(rx,ry,rz) degrees place it; crease=False drops inner crease lines"""
    def __init__(s,h): s.h=h;s.V=[];s.N=[];s.F=[];s.bone=[];s.zone=[];s.part=[];s.info=[];s.n=0;s.pts={};s.fr={}
    def frame(s,b):
        if b in s.fr: return s.fr[b]
        J=s.h.J;ix=s.h.names.index;o=J[ix(b)];sd=1 if b.startswith('L') and b not in('LowerBack',) else -1
        core=b in('Hips','LowerBack','Spine','Spine1','Neck','Head','Neck1') or 'Foot' in b or 'Toe' in b
        if core: B=np.eye(3)
        elif 'Hand' in b:
            q=b[0];C=cubes(V0);k=lambda n:C[RD[n]['head']['cube_name']];y=unit(s.h.J[ix(b.replace('Hand','FingerBase'))]-o);z=k(f'finger2-1.{q}')-k(f'finger5-1.{q}');z=unit(z-y*(z@y));x=np.cross(y,z);x=x if x[0]*sd>0 else -x;B=np.stack([x,y,z],1)
        else:
            c={'Shoulder':'Arm','Arm':'ForeArm','ForeArm':'Hand','UpLeg':'Leg','Leg':'Foot'};side='Left' if sd>0 else 'Right';y=unit(J[ix(side+c[b[len(side):]])]-o);x=np.array([sd,0,0.]);z=np.array([0,0,1.]);
            if b.endswith('ForeArm'): x=np.array([sd,.6,-.5])
            x=unit(x-y*(x@y));z0=np.cross(x,y);z=z0 if z0@z>0 else -z0;B=np.stack([x,y,z],1)
        s.fr[b]=(o,B);return o,B
    def len(s,b):
        c={'Shoulder':'Arm','Arm':'ForeArm','ForeArm':'Hand','UpLeg':'Leg','Leg':'Foot','Hand':'FingerBase'};side='Left' if b.startswith('Left') else 'Right';ix=s.h.names.index;return float(np.linalg.norm(s.h.J[ix(side+c[b[len(side):]])]-s.h.J[ix(b)]))
    def add(s,bone,zone,V,F,sym=False,smooth=False,tag=None,dmg=None,hand=None,at=(0,0,0),rot=(0,0,0),crease=True,N=None):
        V=np.asarray(V,float)
        for k,a in enumerate(rot):
            if a: c,q=math.cos(math.radians(a)),math.sin(math.radians(a));R=[np.array([[1,0,0],[0,c,-q],[0,q,c]]),np.array([[c,0,q],[0,1,0],[-q,0,c]]),np.array([[c,-q,0],[q,c,0],[0,0,1.]])][k];V=V@R.T
        V=V+np.asarray(at,float)
        for sd in((bone,)+((bone.replace('Left','Right'),) if sym and 'Left' in bone else (bone+'*',) if sym else ())):
            mir=sd.endswith('*');b=sd.rstrip('*');o,B=s.frame(b);W=V*[-1,1,1] if mir else V
            if sym and 'Left' in bone and b!=bone and ('Foot' in b or 'Toe' in b): W=V*[-1,1,1]
            P=o+W@B.T;s._put(b,zone,P,F,smooth,dict(tag=tag,dmg=dmg,hand=hand,crease=crease))
        return s
    def _put(s,b,zone,P,F,smooth,info):
        c=P.mean(0);pid=len(s.info);s.info.append(dict(info,bone=b,zone=zone,c=c));fn=[]
        for f in F:
            q=P[list(f)];n=np.zeros(3)
            for i in range(len(q)): n+=np.cross(q[i]-q[0],q[(i+1)%len(q)]-q[0])
            fn.append(unit(n))
        # orient every face outwards: signed volume of a closed part decides
        vol=sum(np.dot(P[f[0]]-c,np.cross(P[f[i]]-c,P[f[i+1]]-c)) for f in F for i in range(1,len(f)-1))
        if vol<0: fn=[-n for n in fn]
        if smooth:
            vn=np.zeros_like(P)
            for f,n in zip(F,fn): vn[list(f)]+=n
            vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
        for f,n in zip(F,fn):
            k=len(f);s.F.append(tuple(range(s.n,s.n+k)));s.n+=k;s.V.append(P[list(f)]);s.N.append(vn[list(f)] if smooth else np.tile(n,(k,1)));s.bone+=[b]*k;s.zone+=[zone]*k;s.part+=[pid]*k
    # ---- primitives
    def hull(s,bone,zone,pts,**k):
        """convex solid round a set of points"""
        P=np.asarray(pts,float);h=ConvexHull(P,qhull_options='QJ' if len(P)>400 else '');F={}
        for t,e in zip(h.simplices,h.equations): F.setdefault(tuple(np.round(e,4)),set()).update(t)
        out=[]
        for e,ids in F.items():
            ids=list(ids);n=np.array(e[:3]);c=P[ids].mean(0);u=unit(P[ids[0]]-c);v=np.cross(n,u);out.append(sorted(ids,key=lambda i:math.atan2((P[i]-c)@v,(P[i]-c)@u)))
        return s.add(bone,zone,P,out,**k)
    def box(s,bone,zone,c,size,bev=.08,taper=(1.,1.),shear=(0,0),**k):
        """chamfered box centred at c, size (x,y,z). taper scales the +y end in x and z; shear slides the +y end in x and z"""
        a=np.array(size,float)/2;b=min(bev,a.min()*.9);P=[]
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for i in range(3): e=a-b;e=e.copy();e[i]=a[i];p=e*[sx,sy,sz];u=(p[1]/a[1]+1)/2;p=p*[1+(taper[0]-1)*u,1,1+(taper[1]-1)*u]+np.array([shear[0]*u,0,shear[1]*u]);P.append(p+np.asarray(c,float))
        return s.hull(bone,zone,P,**k)
    def prism(s,bone,zone,poly,depth,axis='z',c=(0,0,0),bev=.06,**k):
        """extrude an outline (any simple polygon, 2D points) by depth with chamfered rims. axis 'z': outline in x,y; 'x': outline in z,y; 'y': outline in x,z. centred on c along the axis"""
        Q=np.array(poly,float);n=len(Q);ar=sum(Q[i][0]*Q[(i+1)%n][1]-Q[(i+1)%n][0]*Q[i][1] for i in range(n));Q=Q if ar>0 else Q[::-1];I=[]
        for i in range(n):
            a=unit(Q[i]-Q[i-1]);b=unit(Q[(i+1)%n]-Q[i]);na,nb=np.array([-a[1],a[0]]),np.array([-b[1],b[0]]);m=unit(na+nb);I.append(Q[i]+m*bev/max(.45,m@na))
        I=np.array(I);d=depth/2;R=[(I,-d),(Q,-d+bev),(Q,d-bev),(I,d)];P=np.concatenate([np.c_[q,np.full(n,z)] for q,z in R]);F=[tuple(range(n))[::-1],tuple(range(3*n,4*n))]
        for r in range(3): F+=[(r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i) for i in range(n)]
        P={'z':P,'x':P[:,[2,1,0]],'y':P[:,[0,2,1]]}[axis];return s.add(bone,zone,P+np.asarray(c,float),F,**k)
    def loft(s,bone,zone,rings,cap=True,**k):
        """skin through a list of equal-length rings of 3D points"""
        m=len(rings[0]);P=np.concatenate([np.asarray(r,float) for r in rings]);F=[(a*m+i,a*m+(i+1)%m,(a+1)*m+(i+1)%m,(a+1)*m+i) for a in range(len(rings)-1) for i in range(m)]
        if cap: F+=[tuple(range(m))[::-1],tuple(range(len(P)-m,len(P)))]
        return s.add(bone,zone,P,F,**k)
    def lathe(s,bone,zone,prof,axis='y',c=(0,0,0),seg=20,squash=(1,1),**k):
        """turn a profile [(radius, height), ...] round an axis; smooth by default (pass smooth=False for a faceted one)"""
        k.setdefault('smooth',True);R=[]
        for r,h in prof: a=np.linspace(0,2*np.pi,seg,False);x,z=np.cos(a)*r*squash[0],np.sin(a)*r*squash[1];y=np.full(seg,h);R.append(np.stack({'y':(x,y,z),'x':(y,x,z),'z':(x,z,y)}[axis],1)+np.asarray(c,float))
        return s.loft(bone,zone,R,**k)
    def cyl(s,bone,zone,c,r,l,axis='y',seg=20,bev=.05,**k): return s.lathe(bone,zone,[(r-bev,-l/2),(r,-l/2+bev),(r,l/2-bev),(r-bev,l/2)],axis,c,seg,**k)
    def ball(s,bone,zone,c,r,seg=18,**k): return s.lathe(bone,zone,[(max(.01,math.sin(t))*r,-math.cos(t)*r) for t in np.linspace(.05,math.pi-.05,9)],'y',c,seg,**k)
    def point(s,name,bone,p): o,B=s.frame(bone);s.pts[name]=(bone,o+B@np.asarray(p,float));return s
def widen(a,J):
    """move joints of the rest skeleton: {bone: (dx,dy,dz)} shifts that bone and everything below it (skin follows, so aiming and foot planting still work)"""
    h=a.h;D=np.zeros_like(h.J)
    for b,d in J.items():
        for sd in((b,b.replace('Left','Right')) if 'Left' in b else (b,)):
            i=h.names.index(sd);q=np.asarray(d,float)*([-1,1,1] if sd!=b else [1,1,1])
            for j in range(len(h.names)):
                k=j
                while k>=0 and k!=i: k=h.par[k]
                if k==i: D[j]+=q
    sh=h.W@D;h.J=h.J+D;h.T=h.T+D;h.V=h.V+sh;a.R=a.R+sh;a.Ro=a.Ro+sh
    if hasattr(a,'Rf'): a.Rf=a.Rf+sh
    a.HV=a.HV+D[a.head]
class Mech(Actor):
    """drop-in for the human Actor. film controls: dmg (0..3), power (0..1.5 brightness of core and seams), eyes (0..1.5), hidden={tags}, rattle (0..1 plates jump loose for a frame or two), glow={zone: multiplier}"""
    def __init__(s,n,who,mod):
        super().__init__(n,who);s.mod=mod;s.h.scale=getattr(mod,'SCALE',1.);widen(s,getattr(mod,'JOINTS',{}));s.dmg=0;s.power=1.;s.eyes=1.;s.hidden=set();s.rattle=0.;s.glow={};s.K=K=Kit(s.h);mod.build(K);s.zones=mod.ZONES
        s.mV=np.concatenate(K.V);s.mN=np.concatenate(K.N);s.mb=np.array([s.h.names.index(b) for b in K.bone]);s.mp=np.array(K.part);s.mz=np.array(K.zone);s.pc=np.array([i['c'] for i in K.info]);s.pb=np.array([s.h.names.index(i['bone']) for i in K.info])
    def verts(s,Q,root,lag=None,warp=None): s.MB=np.array([Q[j]@s.h.A[j] for j in range(len(s.h.names))]);return super().verts(Q,root,lag,warp)
    def visible(s):
        o=np.ones(len(s.K.info),bool);op='open' if getattr(s,'g_',1.)<.5 else 'fist'
        OFF=set(getattr(s.mod,'OFF',()));hid=set(s.hidden) if set(s.hidden)&OFF else set(s.hidden)|(OFF-set(getattr(s,'shown',())))  # OFF parts stay away until a shot asks for them
        for i,q in enumerate(s.K.info):
            if q['dmg'] and not q['dmg'][0]<=s.dmg<=q['dmg'][1]: o[i]=False
            if q['hand'] and q['hand']!=op: o[i]=False
            if q['tag'] and q['tag'] in hid: o[i]=False
        return o
    def put(s,S):
        h=s.h;G=s.h_joints();V=np.einsum('nij,nj->ni',s.MB[s.mb],s.mV-h.J[s.mb])*h.scale+G[s.mb];N=np.einsum('nij,nj->ni',s.MB[s.mb],s.mN)
        if s.rattle>0: r=np.random.RandomState(int(s.rattle*997)+s.who);d=r.normal(0,.16*s.rattle*h.scale,(len(s.pc),3));V=V+d[s.mp]
        vis=s.visible()[s.mp];V[~vis]=G[0];s.mw=V;pid=np.stack([s.mz,np.full(len(V),s.who),s.mp],1).astype(float);S.put(s.n,V,s.K.F,N,s.mV,pid)
    def h_joints(s): return s.G0 if hasattr(s,'G0') else s.G
    def spot(s,name):
        """world position of a named point of the design (eyeL, eyeR, core, ventL ...) in the pose drawn last"""
        b,p=s.K.pts[name];j=s.h.names.index(b);return s.MB[j]@(p-s.h.J[j])*s.h.scale+s.h_joints()[j]
    def foot(s,sd):
        """world vertices of everything on that foot, for contact shadows"""
        m=np.isin(s.mb,[s.h.names.index(sd+'Foot'),s.h.names.index(sd+'ToeBase')])&s.visible()[s.mp];return s.mw[m]
