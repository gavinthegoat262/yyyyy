"""Moves a fighter through stretches of recorded movement: blends clips, plants feet, aims fists and kicks, and passes hits through the body."""
from ink3d import *
Y=lambda d:axis([0,1,0],d);X3,Y3,Z3=[1,0,0],[0,1,0],[0,0,1]
sm=lambda t:(lambda u:u*u*(3-2*u))(min(max(t,0),1));lin=lambda f,a,b:min(max((f-a)/(b-a),0),1)
def pulse(f,at,peak,rise=1,fall=10):
    """reaction curve: snaps to the peak, then eases back with a small overshoot"""
    if f<at: return 0.
    if f<at+rise: return peak*(f-at+1)/(rise+1)
    u=(f-at-rise)/fall;return peak*math.exp(-u*2.2)*math.cos(u*2.4) if u<3 else 0.
curve=lambda *p:(lambda t:float(np.interp(t,[q[0] for q in p],[q[1] for q in p])))
def rig(h,b):
    c=h.__dict__.setdefault('rigs',{})
    if id(b) not in c: h.bind(b);c[id(b)]=(h.b,h.A,h.k)
    h.b,h.A,h.k=c[id(b)]
def polar(M): U,_,V=np.linalg.svd(M);d=np.linalg.det(U@V);U[...,:,2]*=d[...,None];return U@V
class Move:
    def __init__(s,a,face,at=(0,0)):
        s.a,s.h,s.face,s.scale=a,a.h,face,a.h.scale;s.at=np.array([at[0],0,at[1]],float);s.segs=[];s.lay=[];s.dk=[];s.reach=[];s.kicks=[];s.air=s.shift=None;s.lock=True;s.free=999;s.lc={};s.feet=None;s.rest=[];s.stay=False;s.gaze=None;s.guide=[];s.lay+=[('LeftShoulder',X3,lambda t,d=-15*face:d),('RightShoulder',X3,lambda t,d=15*face:d)]
    def kids(s,j):
        k=[j]
        for i in range(len(s.h.names)):
            if s.h.par[i] in k and i not in k: k.append(i)
        return k
    def clip(s,b,keys,ref,hand,yaw=0):
        """add a stretch of recording: (film frame, recording frame) pairs; ref+hand say which strike defines 'forwards'"""
        rig(s.h,b);Q,r=pose(b,s.h,ref);G=s.h.joints(Q,r);v=G[s.h.names.index(hand)]-G[0];g=dict(b=b,k=np.array(keys,float),Y=Y(np.degrees(math.atan2(v[2],v[0]))+(0 if s.face>0 else 180)+yaw),r0=np.zeros(3),o=np.zeros(3))
        g['r0']=s.part(g,keys[0][0])[1]*[1,0,1]
        if s.segs: g['o']=s.part(s.segs[-1],s.segs[-1]['k'][-1,0])[1]*[1,0,1]
        s.segs.append(g);return s
    def part(s,g,f): rig(s.h,g['b']);Q,r=pose(g['b'],s.h,float(np.interp(f,g['k'][:,0],g['k'][:,1])));return np.einsum('ij,njk->nik',g['Y'],Q)@np.array(s.h.A),g['Y']@r-g['r0']+g['o']
    def drift(s,f):
        if not s.dk: return np.zeros(3)
        K=s.dk
        if f<=K[0][0]: return np.array([K[0][1],0,K[0][2]])
        for p,q in zip(K,K[1:]):
            if p[0]<=f<q[0]: u=(f-p[0])/(q[0]-p[0]);u=1-(1-u)**2.6 if len(q)>3 else sm(u);return np.array([p[1]+(q[1]-p[1])*u,0,p[2]+(q[2]-p[2])*u])
        return np.array([K[-1][1],0,K[-1][2]])
    def go(s,t0,t1,dx,dz=0,snap=False):
        last=s.dk[-1] if s.dk else (t0,0.,0.);t0=max(t0,last[0]+1e-3) if s.dk else t0;s.dk+=[(t0,last[1],last[2]),(max(t1,t0+.5),last[1]+dx,last[2]+dz)+((1,) if snap else ())];return s.reset()
    def reset(s): s.feet=None;s.lc={};return s
    def raw0(s,f):
        h=s.h;i=max([k for k,g in enumerate(s.segs) if g['k'][0,0]<=f] or [0]);g=s.segs[i];M,r=s.part(g,f)
        if i+1<len(s.segs) and f>g['k'][-1,0]: t1=s.segs[i+1]['k'][0,0];u=sm((f-g['k'][-1,0])/(t1-g['k'][-1,0]));M2,r2=s.part(s.segs[i+1],t1);M=polar(M*(1-u)+M2*u);r=r*(1-u)+r2*u
        rig(h,s.segs[0]['b']);Q=M@np.array(h.A).transpose(0,2,1)
        for bone,ax,fn in s.lay:
            d=fn(f)
            if abs(d)>.05: k=s.kids(0 if bone=='all' else h.names.index(bone));Q[k]=np.einsum('ij,njk->nik',axis(ax,d),Q[k])
        return Q,r+(s.at+s.drift(f))/s.scale
    def plan(s):
        """decide where each foot is planted: nailed down until the body has moved on, then it lifts and steps"""
        h=s.h;F=np.arange(-4,s.segs[-1]['k'][-1,0]+2);s.feet={};J=[h.joints(*s.raw0(f)) for f in F]
        for sd in('Left','Right'):
            P=np.array([g[h.names.index(sd+'Foot')] for g in J])[:,[0,2]];T=np.zeros((len(F),3));i=0;an=P[0].copy();n=3;hold=0;air=lambda f:any(k==sd and a<=f<=b for k,a,b in s.kicks)
            while i<len(F):
                if air(F[i]): T[i]=0;an=P[min(i+1,len(F)-1)].copy();i+=1;hold=0;continue
                if np.linalg.norm(P[i]-an)>(1.15 if not s.stay else 9) and hold>0:
                    to=P[min(i+n+2,len(F)-1)]
                    for k in range(n):
                        if i+k<len(F): u=(k+1)/n;q=an+(to-an)*(u*u*(3-2*u));T[i+k]=[q[0]-P[i+k][0],1.25*math.sin(u*math.pi)*min(1,np.linalg.norm(to-an)/1.6),q[1]-P[i+k][1]]
                    an=to.copy();i+=n;hold=0
                else: T[i]=[an[0]-P[i][0],0,an[1]-P[i][1]];i+=1;hold+=1
            s.feet[sd]=(F,T)
    def bend(s,Q,G,up,mid,end,t,mx=.997,pole=None,pw=1.):
        """two-bone limb: put the end at t, keeping the bend on the side it was"""
        ix=s.h.names.index;H,K,A=G[ix(up)],G[ix(mid)],G[ix(end)];l1,l2=np.linalg.norm(K-H),np.linalg.norm(A-K);u=t-H;R=np.linalg.norm(u);u=u/R;R=min(max(R,abs(l1-l2)*1.02),(l1+l2)*mx);t=H+u*R;a=(l1*l1-l2*l2+R*R)/(2*R);b=math.sqrt(max(0,l1*l1-a*a));p=(K-H)-u*((K-H)@u);p/=np.linalg.norm(p)+1e-9
        if pole is not None: q=np.array(pole,float);q-=u*(q@u);q/=np.linalg.norm(q)+1e-9;p=p*(1-pw)+q*pw;p-=u*(p@u);p/=np.linalg.norm(p)+1e-9
        k=H+u*a+p*b;Q=Q.copy();i,j=s.kids(ix(up)),s.kids(ix(mid));i=[x for x in i if x not in j]
        leg='Leg' in mid;i=[ix(up)] if leg else i;j=[ix(mid)] if leg else j;Q[i]=rotv(K-H,k-H)@Q[i];Q[j]=rotv(A-K,t-k)@Q[j];return Q
    def raw(s,f,aim=True):
        Q,r=s.raw0(f);h=s.h
        if s.lock:
            if s.feet is None: s.plan()
            if s.stay and not hasattr(s,'pin'): s.pin=h.joints(*s.raw0(0))
            w=1-sm(lin(f,s.free-1,s.free+3));G0=h.joints(Q,r);r=r+(0 if s.shift is None else np.array(s.shift(f))/s.scale);G=h.joints(Q,r)
            for sd in('Left','Right'):
                if any(k==sd and a<=f<=b for k,a,b in s.kicks): continue
                F,T=s.feet[sd];d=np.array([np.interp(f,F,T[:,c]) for c in range(3)])*w;n=h.names.index(sd+'Foot');tg=G0[n]*w+G[n]*(1-w)+d
                if s.stay: tg=s.pin[n]
                Q=s.bend(Q,G,sd+'UpLeg',sd+'Leg',sd+'Foot',tg)
        elif s.shift is not None: r=r+np.array(s.shift(f))/s.scale
        Q=s.nail(Q,f)
        if s.gaze is not None:  # the eyes stay on the other fighter however the body turns
            to,w=s.gaze(f)
            if w>0:
                hd=h.names.index('Head');G=h.joints(Q,r);u=(Q[hd]@np.array(h.A[hd]))@np.array([0,0,1.]);t_=np.array(to)/s.scale-G[hd];e=(math.atan2(t_[0],t_[2])-math.atan2(u[0],u[2])+math.pi)%(2*math.pi)-math.pi;k=s.kids(h.names.index('Neck'));Q=Q.copy();Q[k]=np.einsum('ij,njk->nik',axis(Y3,np.degrees(np.clip(e*.85,-1.05,1.05))*w),Q[k])
        for limb,w,o in s.rest:  # limbs laid out on the ground, relative to the hips
            w=w(f)
            if w>0: G=h.joints(Q,r);J=(limb+'UpLeg',limb+'Leg',limb+'Foot') if o[0]*s.face<0 else (limb+'Arm',limb+'ForeArm',limb+'HandFinger1');e=G[h.names.index(J[2])];Q=s.bend(Q,G,*J,e+(G[0]+np.array(o)/s.scale-e)*w,.985)
        for limb,w,bone,o,pole in s.guide:  # a hand carried where the drawing wants it: (forward, up, to the person's right) from a joint
            w=w(f)
            if w>0: G=h.joints(Q,r);o=np.array(o(f) if callable(o) else o,float)*[s.face,1,s.face]/s.scale;e=G[h.names.index(limb+'HandFinger1')];Q=s.bend(Q,G,limb+'Arm',limb+'ForeArm',limb+'HandFinger1',e+(G[h.names.index(bone)]+o-e)*w,.97,np.array(pole,float)*[s.face,1,s.face],min(1,w*1.6))
        if aim:
            for limb,t,P,hold in s.reach:
                w=float(np.interp(f-t,[-2.5,-1,0,hold,hold+4],[0,.4,1,1,0]))
                if w<=0: continue
                G=h.joints(Q,r);T=(P+[0,s.low(f),0])/s.scale;up,mid,end=(limb+'Arm',limb+'ForeArm',limb+'HandFinger1') if 'Foot' not in limb else (limb.replace('Foot','UpLeg'),limb.replace('Foot','Leg'),limb);e=G[h.names.index(end)];po=getattr(s,'rpole',{}).get((limb,t));Q=s.bend(Q,G,up,mid,end,e+(T-e)*w,.97) if po is None else s.bend(Q,G,up,mid,end,e+(T-e)*w,.97,np.array(po,float)*[s.face,1,s.face],1.)
        return Q,r
    def nail(s,Q,f):
        """a planted boot keeps its angle too, so the toe does not swivel"""
        if not s.stay: return Q
        if not hasattr(s,'foot0'): s.foot0=s.raw0(0)[0]
        Q=Q.copy()
        for sd in('Left','Right'): k=s.kids(s.h.names.index(sd+'Foot'));Q[k]=s.foot0[k]
        return Q
    def low(s,f):
        if s.stay: f=0
        k=round(f,2)
        if k not in s.lc: Q,r=s.raw(f,False);s.lc[k]=s.h.skin(Q,r,s.a.R)[:NB:3,1].min()-(0 if s.air is None else s.air(f))
        return s.lc[k]
    def joint(s,f,n): Q,r=s.raw(f);return s.h.joints(Q,r)[s.h.names.index(n)]*s.scale-[0,s.low(f),0]
    def pose(s,f):
        a=s.a;h=s.h;Q,r=s.raw(f);y=s.low(f);r=r-np.array([0,y/s.scale,0]);a.verts(Q,r);hd=a.G[a.head];Q0,r0=s.raw(f-1.5);h0=h.joints(Q0,r0)[a.head]*s.scale-[0,s.low(f-1.5),0];v=(hd-h0)/1.5;Q1,r1=s.raw(f-4);h1=h.joints(Q1,r1)[a.head]*s.scale-[0,s.low(f-4),0];v=v*.6+(h0-h1)/2.5*.7;M=Q[a.head]@h.A[a.head];wind=np.array([-.10+.05*math.sin(f*.55),.03*math.sin(f*.8),0])
        a.verts(Q,r,M.T@(np.clip(-v*[1,.7,1]*.6,-.46,.46)+wind))
        sel={}
        for m,limb,t in SWINGS:
            if m is s and (t-1.5 if 'Foot' not in limb else t-2.2)<f<t-.2: sg=1 if 'Left' in limb else -1;q=h.V[a.src];sel[limb]=(np.linalg.norm(a.P-a.G[h.names.index(limb)],axis=1)<1.9)&(q[:,0]*sg>.1) if 'Foot' in limb else (a.pid[:,0]>2.05)&(a.pid[:,0]<5)&(q[:,0]*sg>0)
        for limb,t,P,hold in s.reach:  # stretch drawing: whatever the limb cannot reach, it is pulled out to, thinning on the way
            w=float(np.interp(f-t,[-1.6,-1,0,hold,hold+1.5],[0,.3,1,1,0]))
            if w<=0: continue
            leg='Foot' in limb;sg=1 if 'Left' in limb else -1;q=a.h.V[a.src]
            S0,F_=a.G[h.names.index(limb.replace('Foot','UpLeg') if leg else limb+'Arm')],a.G[h.names.index(limb if leg else limb+'HandFinger1')];d=(P-F_)*w;L=np.linalg.norm(d)
            if L<.05: continue
            d*=min(1,5.5/L);part=(q[:,0]*sg>.1)&(q[:,1]<-.3)&(a.pid[:,0]<.02) if leg else (a.pid[:,0]>.02)&(a.pid[:,0]<5)&(q[:,0]*sg>0);u=np.clip((-.3-q[:,1])/6.5,0,1)**1.3 if leg else np.clip(a.pid[:,0]/2.0,0,1)**1.25
            P_=a.P;ax=F_+d-S0;ax/=np.linalg.norm(ax);P_=P_+(part*u)[:,None]*d;c=S0+((P_-S0)@ax)[:,None]*ax;a.P=P_+((c-P_)*min(.2,L*.05))*(part*np.sin(u*np.pi))[:,None]
        for m,limb,t in SWINGS:  # smear drawing: for a frame or two the real fist or boot is dragged out along its own path, in streaks
            if m is not s or limb not in sel: continue
            n=limb if 'Foot' in limb else limb+'HandFinger1';near=sel[limb];foot='Foot' in limb;v=s.joint(f,n)-s.joint(f-1,n);L=np.linalg.norm(v)
            if L<.5 or not near.any() or foot and f>t-1.5: continue
            v/=L;P_=a.P;d=P_-P_[near].mean(0);al=d@v;pr=d-al[:,None]*v;q=np.cross(v,[0,0,1.]);q/=np.linalg.norm(q)+1e-6;band=.4+.6*np.abs(np.sin((pr@q)*6.+1.));back=np.clip(.25-al,0,1.)
            a.P=P_-(near*back*band)[:,None]*v*min(L*.7,1.5 if foot else 3.0)*(1. if f>t-1.5 else .6)
        return a
# ---- choreography
HITS=[];SWINGS=[]
def turn(lay,g,lag=3):
    """hips swing first, chest follows a few frames later"""
    lay+=[('Neck',Y3,lambda t:-(g(t-lag)*.8+g(t)*.2)*.7),('all',Y3,g),('Spine',Y3,lambda t:(g(t-lag)-g(t))*.8)]
def react(v,t,d,p=1.,low=False,knock=1.6,twist=20):
    """a hit travels: head first, then chest, then hips, and the feet step last"""
    if low: v.lay+=[('Neck',Z3,lambda x:pulse(x,t+1,d*30*p,2,9)),('Spine1',Z3,lambda x:pulse(x,t,d*30*p,1,11)),('LowerBack',Z3,lambda x:pulse(x,t+1,d*22*p,2,11))]
    else: v.lay+=[('Neck',Z3,lambda x:pulse(x,t,-d*42*p,1,8)),('Neck',Y3,lambda x:pulse(x,t,twist*p,1,8)),('Spine1',Z3,lambda x:pulse(x,t+1,-d*20*p,1,9)),('LowerBack',Z3,lambda x:pulse(x,t+2,-d*14*p,2,9))]
    knock and v.go(t+.5,t+6,d*knock*p,snap=True)
def strike(a,v,t,limb,D=6.4,part='Head',off=(0,.55,0),p=1.,lead=5,land=True,hold=1.5,bend=1.,**k):
    """close the distance so the blow lands exactly at frame t"""
    d=a.face;h=v.joint(t-.5,part);c=a.joint(t,'Head');z=v.joint(t-.5,'Head')[2] if part!='Head' else h[2];a.go(t-lead,t,h[0]-d*D-c[0],(z-c[2]));P=h+np.array(off,float)+[-d*(.85 if part=='Head' else 2.1),0,0]
    # the spine winds back, then whips through: hips first, chest a frame later
    a.lay+=[('LowerBack',Z3,curve((t-lead-1,0),(t-3.5,d*11*bend),(t-.6,-d*11*bend),(t+3,-d*6*bend),(t+7,0))),('Spine1',Z3,curve((t-lead,0),(t-2.5,d*13*bend),(t+.2,-d*13*bend),(t+3.5,-d*7*bend),(t+8,0)))]
    SWINGS.append((a,limb,t));a.reach.append((limb,t,P+(0 if land else np.array([d*2.,0,0])),hold));a.reset()
    if land: react(v,t,d,p,low=part!='Head',**k)
    return P
