"""Act 1: a rock in the grass that is not a rock. ARGENT lands, CINDER wakes, they run at each other."""
from film import *
import film,random,math
V=lambda *a:np.array(a,float)
R_=lambda *a:random.Random(repr(a))
def at(pr,P):
    """screen point and pixels per world unit there; None behind the lens"""
    P=np.asarray(P,float);a=pr(P);b=pr(P+[0,1.,0]);return float(a[0]),float(a[1]),float(np.linalg.norm(b[:2]-a[:2]))
AX,BX=-19.,3.5;TD=4.  # where they stand; the frame ARGENT's feet hit
# ---------------------------------------------------------------- performances
def _perf_wake(who):
    a=Take(who,1,rec('140_01'),[(0,398),(50,401),(62,407),(70,424),(80,452),(90,488),(100,540),(108,600),(116,618)],at=(AX,0),face_at=620,ex=.0)
    a=Over(a,[('Neck',Z3,curve((0,-34),(43,-34),(52,-56),(55,-50),(57,16),(60,10),(66,22),(76,2),(90,2),(96,8),(101,-12),(106,-48),(116,-48))),
        ('LowerBack',Z3,curve((0,-14),(43,-14),(44.5,2),(46.5,-7),(52,17),(60,13),(69,-18),(80,-8),(92,4),(101,24),(106,19),(116,20))),('Spine1',Z3,curve((0,-10),(43,-10),(45,2),(47,-5),(53,14),(60,10),(69,-14),(82,-6),(95,8),(102,22),(108,14),(116,16))),
        ('Spine1',Y3,curve((60,0),(74,18),(88,-12),(100,-26),(116,-24))),('LeftShoulder',X3,curve((84,0),(95,18),(103,-12),(110,-6))),('RightShoulder',X3,curve((84,0),(97,-18),(105,12),(112,6))),
        ('LeftArm',X3,curve((70,0),(98,14),(106,8))),('RightArm',X3,curve((70,0),(98,-14),(106,-8)))])
    a.p.grips=[(0,1.)];hip=lambda x,y,z,g=a:(lambda f:g.p.joint(f,'Hips')+V(x,y,z));
    for c,t in(('n',72),('f',79)): P0=a.p.joint(30,a.side[c]+'Hand')*[1,0,1]+[0,1.5,0];a.aim(c,30,P0,60,t-30,7)
    a.aim('n',104,hip(.9,-2.4,5.6),12,40,4);a.aim('f',101,hip(1.2,-2.,-5.6),13,40,4);return Loose(a,(),.7)
def land():
    """down out of the sky feet first, folds deep into the blow, unfolds without hurry"""
    b=Take(Bb,-1,rec('143_21'),[(-4,1676),(TD,1690),(TD+3,1722),(TD+7,1740),(TD+13,1790),(TD+18,1848),(TD+25,1880),(TD+34,1930)],at=(BX,0),face_at=1920,ex=.1)
    b=Over(b,[('LowerBack',Z3,curve((8,0),(24,0),(30,-10),(36,-6))),('Neck',Z3,curve((-4,0),(4,0),(7,24),(12,20),(20,-10),(26,12),(32,4))),('LeftArm',X3,curve((-4,-40),(3,-46),(7,-10),(12,0))),('RightArm',X3,curve((-4,40),(3,46),(7,10),(12,0)))],off=lambda f:(0,5.2*max(0,TD-f)**1.25,0));hip=lambda x,y,z,g=b:(lambda f:g.p.joint(f,'Hips')+V(x,y,z));b.aim('n',31,hip(-.9,.2,4.2),9,40,4);b.aim('f',29,hip(-1.5,.4,-4.4),9,40,4)
    return None,Loose(b,(),.8)
def launch():
    """A digs in and goes; a heavy push off the near foot"""
    a=Take(A,1,rec('104_54'),[(0,96),(8,150),(20,245)],at=(AX,0),ex=.3);b=Take(Bb,-1,rec('16_55'),[(0,52),(20,150)],at=(BX,0),mirror=True,ex=.3);return a,b
def charge():
    """flat out at each other, closing"""
    a=Over(Take(A,1,rec('16_55'),[(0,40),(30,172)],at=(0,0),ex=.45),[('LowerBack',Z3,lambda t:-13),('Neck',Z3,lambda t:13)]);b=Over(Take(Bb,-1,rec('09_06'),[(0,8),(30,136)],at=(0,0),ex=.4),[('LowerBack',Z3,lambda t:15),('Neck',Z3,lambda t:-12)])
    for m,x in((a,-5.6),(b,5.)): move(m,[x-m.joint(26,'Hips')[0],0,0])
    sh=lambda g,x,y,z:(lambda f:g.p.joint(f,'Spine1')+V(x,y,z));a.lay+=[('Spine',Y3,curve((16,0),(22,-26),(27,-30)))];b.lay+=[('Spine',Y3,curve((17,0),(23,-24),(27,-28)))];a.aim('n',24,sh(a,-3.6,1.6,3.4),7,6);b.aim('f',25,sh(b,3.3,1.5,-2.6),7,6)
    return a,b
# ---------------------------------------------------------------- what grows on him and falls off him
G0=.075
import atlas_a as _AA
from mech import Mech,Kit
from scipy.spatial.transform import Rotation as _Rot
rise_eye=lambda f:V(AX+14.5-6.4*sm(lin(f,74,108)),1.0+3.*sm(lin(f,84,108)),9.8-3.4*sm(lin(f,70,108)))  # the camera of the long shot; sods keep clear of it
class Hill(Mech):
    """CINDER with the meadow grown over him. The sods are real pieces of the drawing: they sit on whatever plate was uppermost while he slept,
    ride on him as he stirs, and drop one after another (fall = film frame, set by state)"""
    fall=0.
    def put(s,S):
        S.hide('A');h=s.h;G=s.h_joints();V_=np.einsum('nij,nj->ni',s.MB[s.mb],s.mV-h.J[s.mb])*h.scale+G[s.mb];N=np.einsum('nij,nj->ni',s.MB[s.mb],s.mN);vis=s.visible()
        for i,(p,t0,v,w,W0,N0) in enumerate(s.sods):
            u=s.fall-t0
            if u<=0: continue
            m=s.smask[p];c=W0.mean(0);R=_Rot.from_rotvec(w*u).as_matrix();q=c+(W0-c)@R.T*max(.45,1-.012*u)+v*(8*(1-math.exp(-u/8)))+[0,-.5*G0*u*u,0]
            if q[:,1].max()<.1 or np.linalg.norm(c_:=q.mean(0)-rise_eye(s.fall))<7.5+.8*np.linalg.norm(q-q.mean(0),axis=1).max(): vis[p]=False  # on the ground, or about to hit the lens
            V_[m]=q;N[m]=N0@R.T
        k=vis[s.mp];V_[~k]=G[0];s.mw=V_;S.put(s.n,V_,s.K.F,N,s.mV,np.stack([s.mz,np.full(len(V_),s.who),s.mp],1).astype(float))
class _Mod:
    SCALE=getattr(_AA,'SCALE',1.);JOINTS=getattr(_AA,'JOINTS',{})
    ZONES={**_AA.ZONES,90:dict(kind='matte',col=('#97bb70','#769b5c','#507250')),91:dict(kind='matte',col=('#8e6d4e','#6b4f3a','#443029')),92:dict(kind='matte',col=('#d2cbbd','#a9a296','#6f6a68'))}
    @staticmethod
    def build(K):
        """lay turf over the top of the sleeping body: a height map of the pose he sleeps in decides where it can lie"""
        _AA.build(K);h=A.h;a=wake_(A).pose(20.);G=a.h_joints();sc=h.scale;vis=a.visible();W=np.einsum('nij,nj->ni',a.MB[a.mb],a.mV-h.J[a.mb])*sc+G[a.mb];q=.25;x0,z0=W[:,0].min()-1,W[:,2].min()-1;nx,nz=int((W[:,0].max()-x0)/q)+5,int((W[:,2].max()-z0)/q)+5;H=np.full((nx,nz),-9.);B=np.zeros((nx,nz),int)
        for f in a.K.F:
            if not vis[a.mp[f[0]]]: continue
            P=W[list(f)];c=P.mean(0)
            for i in range(len(P)):
                A_,B_=P[i],P[(i+1)%len(P)];n=max(2,int(max(np.linalg.norm(A_-c),np.linalg.norm(B_-c),np.linalg.norm(A_-B_))/q*1.6))
                for r in np.linspace(0,1,n):
                    for t in np.linspace(0,1,n):
                        X=c+(A_+(B_-A_)*t-c)*r;j,k=int((X[0]-x0)/q),int((X[2]-z0)/q)
                        if X[1]>H[j,k]: H[j,k]=X[1];B[j,k]=a.mb[f[0]]
        H0=H.copy();H=cv2.morphologyEx(H.astype(np.float32),cv2.MORPH_CLOSE,np.ones((3,3)));H_=lambda x,z:float(H[int(np.clip((x-x0)/q,0,nx-1)),int(np.clip((z-z0)/q,0,nz-1))]);rest=lambda P,b:(P-G[b])@a.MB[b]/sc+h.J[b];R=random.Random(5);C=[];tries=0;hd=h.names.index('Head');HE=G[hd]
        cand=[(H[j,k],j,k) for j in range(nx) for k in range(nz) if H[j,k]>5.2 and H0[j,k]>0 and math.hypot(x0+j*q-HE[0],z0+k*q-HE[2])>(4.6 if x0+j*q>HE[0]-2.5 else 2.7)]
        while tries<900 and len(C)<34:
            tries+=1;_,j,k=R.choice(cand);x,z=x0+j*q,z0+k*q
            if any((x-c[0])**2+(z-c[1])**2<(.62*(c[2]+1.))**2 for c in C): continue
            C.append((x,z,R.uniform(.85,1.55),int(B[j,k])))
        K.sods=[]
        for i,(x,z,r0,b) in enumerate(C):
            y0=H_(x,z);n=13;hh=lambda X,Z:max(H_(X,Z),y0-1.1);out=[r0*R.uniform(.78,1.22) for _ in range(n)];top=[(x,y0+.42,z)];rings=[]
            for u,th in((.55,.40),(.92,.26)): rings.append([(x+math.cos(t)*out[g]*u,hh(x+math.cos(t)*out[g]*u,z+math.sin(t)*out[g]*u)+th+R.uniform(-.05,.05),z+math.sin(t)*out[g]*u) for g,t in enumerate(np.linspace(0,math.tau,n,False))])
            low=[(x+(px-x)*1.03,hh(px,pz)-.30-R.uniform(0,.35),z+(pz-z)*1.03) for px,py,pz in rings[-1]];lip=[(x+(px-x)*1.07,py-.12-R.uniform(0,.22),z+(pz-z)*1.07) for px,py,pz in rings[-1]]
            P=top+rings[0]+rings[1]+lip;F=[(0,1+(g+1)%n,1+g) for g in range(n)]+[(1+e*n+g,1+e*n+(g+1)%n,1+(e+1)*n+(g+1)%n,1+(e+1)*n+g) for e in range(2) for g in range(n)]
            for _ in range(6):  # blades standing out of it
                t,u=R.uniform(0,math.tau),R.uniform(.2,.95)**.5;g=int(t/math.tau*n)%n;X,Z=x+math.cos(t)*out[g]*u,z+math.sin(t)*out[g]*u;y=hh(X,Z)+.22;s_=R.uniform(.10,.17);l=R.uniform(.25,.55);k=len(P);e=R.uniform(-.1,.25);P+=[(X-s_,y,Z),(X+s_*.6,y,Z+s_),(X+s_*.6,y,Z-s_),(X+e,y+l,Z+R.uniform(-.1,.1))];F+=[(k,k+1,k+3),(k+1,k+2,k+3),(k+2,k,k+3)]
            t0=(68+20*R.random()) if b!=hd else 88.+i%4;tag=f'sod{i}';pid=[]
            for zone,P_,F_ in((90,P,F),(91,rings[1]+low+[(x,y0-.1,z)],[(g,(g+1)%n,n+(g+1)%n,n+g) for g in range(n)]+[(2*n,n+g,n+(g+1)%n) for g in range(n)])):
                pid.append(len(K.info));K._put(h.names[b],zone,rest(np.array(P_,float),b),F_,zone==90 and False,dict(tag=tag,dmg=None,hand=None,crease=False))
            K.sods.append((pid,t0,(x,y0,z)))
        # a length of dry-stone wall that somebody built over him
        for i,x in enumerate(np.arange(cand and x0+2.,x0+nx*q-3.,.62)):
            z=.9+.5*math.sin(x*.5);y=H_(x,z)
            if y<5.2 or x>x0+nx*q-6.: continue
            j,k=int((x-x0)/q),int((z-z0)/q);b=int(B[j,k]) or 0;s_=np.array([R.uniform(.28,.36),R.uniform(.26,.42),R.uniform(.24,.32)]);P=[(x+a_*s_[0]*R.uniform(.8,1.1),y+.25+b_*s_[1]*R.uniform(.8,1.1),z+c_*s_[2]) for a_ in(-1,1) for b_ in(-1,1) for c_ in(-1,1)];pid=len(K.info)
            K._put(h.names[b],92,rest(np.array(P),b),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],False,dict(tag=f'stone{i}',dmg=None,hand=None,crease=False));K.sods.append(([pid],66+22*R.random(),(x,y,z)))
def wake_(who):
    return _perf_wake(who)
HILL=[]
def wake():
    """down on one knee with a fist in the turf, older than the walls; then the core lights, the head comes up and he gets to his feet"""
    if not HILL:
        a=Hill('A',1,_Mod);a.n='Ahill';m=wake_(a);a.sods=[];a.smask={};R=random.Random(8);c0=m.joint(20,'Spine')
        for pid,t0,c in a.K.sods:
            q=m.pose(t0);G=q.h_joints();o=np.array(c)-c0
            for p in pid:
                k=a.mp==p;b=a.mb[k];a.smask[p]=k;W0=np.einsum('nij,nj->ni',a.MB[b],a.mV[k]-a.h.J[b])*a.h.scale+G[b];N0=np.einsum('nij,nj->ni',a.MB[b],a.mN[k])
                if p==pid[0]: v=V(-.05+.035*o[0]+R.uniform(-.04,.04),-.02,-.05+.03*o[2]);w=V(R.uniform(-.05,.07),R.uniform(-.04,.04),-.03*o[0]+R.uniform(-.05,.05));c_=W0.mean(0)
                a.sods.append((p,t0,v,w,W0,N0))
        HILL.append((a,m))
    return HILL[0][1],None
KEEP=[0]  # set by a shot that shows the sleeping hill and ARGENT together
def _bare(q):
    def put(S):
        if not KEEP[0]: S.hide('Ahill')
        KEEP[0]=0;q(S)
    return put
for _m in(A,Bb): _m.put=_bare(_m.put)
def shed(p,f,pr,m,who=0):
    """loose earth pouring after the sods"""
    a=HILL[0][0];L=a.sods
    for i in range(170):
        r=R_('crumb',i);_,t0,v,w,W0,_=L[r.randrange(len(L))];t1=t0+r.uniform(-3,9);u=f-t1
        if not 0<=u<36: continue
        P=W0[r.randrange(len(W0))]+V(r.uniform(-.09,.09)*u,-.5*G0*u*u-.02*u,r.uniform(0,.05)*u)
        if P[1]<0: continue
        x,y,un=at(pr,P);s=r.uniform(.06,.22)*(1.7 if r.random()<.12 else 1);fxm._clod(p,x,y,un*s,r.uniform(0,6)+u*r.uniform(-.2,.2),i,s>.24)
def skirt(p,f,pr,seed,x0,x1,z,hgt,wob=1.):
    """long grass standing round his knees and knuckles: he has been here a long time"""
    q=R_('skirt',seed);C=sorted([(z+q.uniform(-1.2,1.6),x0+(x1-x0)*q.random()) for _ in range(44)])
    for i,(zz,X) in enumerate(C):
        b=q.random()<.5;c=rise_eye(f)-V(X,0,zz);near=f>=62 and (math.hypot(c[0],c[2])<5 or (V(AX,0,0)-rise_eye(f))@-c<0)
        for j in range(q.randint(4,7)):
            o=q.uniform(-.55,.55);l=hgt*q.uniform(.45,1.)*(1-abs(o)*.7);w=q.uniform(.07,.12);g=o*.7+(.18+.14*math.sin(f*.17-X*.35+j*.3))*wob;P=[V(X+o-w,-.1,zz),V(X+o-w*.8+g*.35,l*.55,zz),V(X+o+g,l,zz),V(X+o+w*.9+g*.35,l*.55,zz),V(X+o+w,-.1,zz)];near or fxm._fill(p,[pr(k)[:2] for k in P],((92,128,82),(116,152,92))[b] if j%3 else (74,106,72))
# ---------------------------------------------------------------- gulls, streak in the sky
def gull(p,x,y,s,ph,al=1.):
    w=math.sin(ph)*.55
    for sd in(-1,1): fxm._fill(p,[(x,y+s*.05),(x+sd*s*.45,y-s*(.12+.30*w)),(x+sd*s,y-s*(.02+.10*w)),(x+sd*s*.5,y-s*(.02+.24*w))],(250,250,248),al,ink=(60,70,84),iw=max(.7,s*.022))
    fxm._fill(p,[(x-s*.10,y+s*.07),(x+s*.02,y-s*.03),(x+s*.20,y+s*.02),(x+s*.02,y+s*.11)],(236,238,240),al)
def gulls(p,f,L,flee=None):
    for i,(x,y,s,vx) in enumerate(L):
        a=0 if flee is None or f<flee else f-flee;gull(p,x+vx*f+a*(9+i*2)*(1 if i%2 else -1),y+4*math.sin(f*.09+i)-a*a*.3,s,f*(.38 if not a else .9)+i*1.7)
def st(**k): return lambda f:{n:(v(f) if callable(v) else v) for n,v in k.items()}
ramp=lambda f,*p:float(np.interp(f,[q[0] for q in p],[q[1] for q in p]))
POW=lambda f:dict(fall=f,power=ramp(f,(40,0),(43,.25),(44.5,.08),(46,.7),(47.5,.35),(52,1.35),(60,1.),(96,1.),(101,1.4),(108,1.05)),eyes=ramp(f,(54,0),(55,.0),(56,1.5),(57,.2),(58,1.5),(64,1.05)))
OFF=dict(power=0.,eyes=0.,fall=0.)
# ---------------------------------------------------------------- (a) the hill
def fx_wide(p,f,pr,m):
    skirt(p,f,pr,3,AX-8,AX+11,3.6,1.7)
    gulls(p,f,[(1330,250,46,2.6),(1475,320,34,2.3),(1240,350,26,2.0),(260,190,30,1.6)],26)
    if f>21:  # something is coming down
        u=f-21;P=np.array([1420.,-40]);Q=np.array([1590.,560.]);k=min(1,u/9.);e=P+(Q-P)*k**1.4;b=P+(Q-P)*max(0,k**1.4-.62);fxm._fill(p,fxm._trail([tuple(b+(e-b)*i/7) for i in range(8)],17),(255,255,255),.9);fxm._fill(p,fxm._trail([tuple(b+(e-b)*(.5+.5*i/7)) for i in range(8)],9),(255,176,96));p.circ(e[0],e[1],7,(255,246,226))
SH['1_wide']=Shot(n=23,t0=7,mk=wake,only='A',state=st(A=OFF),eye=lambda m,f:V(AX+17.-.10*f,1.7+.01*f,23.-.16*f),look=lambda m,f:V(AX+4.6,6.4,0),fov=47,roll=lambda f:2.5-.05*f,bg='g_meadow',g=.8,x0=900,rise=.2,lw=.8,fx=fx_wide,skip=('front',),os=1.3)
# ---------------------------------------------------------------- (b) ARGENT comes down
def kick(f,t,a=.02,n=10): return shake(f,t,a,n)
def fx_feet(p,f,pr,m):
    if f<TD:
        x,y,un=at(pr,V(BX,0,1.5));fxm.windgrass(p,un*.8,1.+f*1.4,3,x,y)
        for sd in('Left','Right'): x,y,un=at(pr,m[1].joint(f,sd+'Foot'));fxm.thruster(p,x,y+un*.9,un*1.25,90,1.4,f)
    else:
        x,y,un=at(pr,V(BX,0,1.5));fxm.groundburst(p,x,y,un,f-TD,5,0,.8);fxm.windgrass(p,un,f-TD,3,x,y)
def po_feet(img,f,pr,m):
    if f>=TD: x,y,un=at(pr,V(BX,0,0));return fxm.ringwave(img,x,y,un,f-TD,None,.2,24)
    return img
SH['1_feet']=Shot(n=10,t0=1,mk=land,only='B',hits=range(0,12),eye=lambda m,f:V(BX-8.2,.8,8.6),look=lambda m,f:V(BX-.6,4.4-.5*lin(f,4,8),.3),fov=60,roll=-10,bg='g_low',g=.95,x0=1500,rise=.12,os=1.45,cam2=lambda f:(*kick(f+1,TD,.035,9),1.),fx=lambda p,f,pr,m:(fx_feet(p,f,pr,m),f>=TD and clods(p,f,12,4,TD)),post=po_feet,skip=('front',))
def landB():
    a=wake()[0];return a,land()[1]
def st_hero(f): KEEP[0]=1;return dict(A=OFF,B=dict(eyes=ramp(f,(0,.6),(24,.6),(26,1.5),(34,1.15)),power=1.))
def fx_hero(p,f,pr,m):
    x,y,un=at(pr,V(BX,0,3.5));fxm.dustwall(p,x-un*1,y,un,f-TD,7,-1,.7);fxm.dustwall(p,x+un*1,y,un,f-TD,8,1,.7)
    for i in range(16):
        r=R_('hang',i);u=f-TD;P=V(BX+r.uniform(-9,9),r.uniform(.45,.9)*u-.5*G0*u*u,r.uniform(-3,6))
        if P[1]>0: x,y,un=at(pr,P);fxm._clod(p,x,y,un*r.uniform(.12,.4),r.uniform(0,6)+u*.12,i,r.random()<.4)
SH['1_hero']=Shot(n=22,t0=10,mk=landB,state=st_hero,eye=lambda m,f:V(AX-3.+.07*(f-10),3.6-.03*(f-10),11.5-.08*(f-10)),look=lambda m,f:V(BX-5.,6.4+3.*sm(lin(f,17,29)),-1.5),fov=40,roll=lambda f:7-.12*(f-10),bg='g_low',g=.85,x0=2100,rise=.12,os=1.4,cam2=lambda f:(*kick(f,-3,.012,8),1.),under=fx_hero,skip=('front',))
# ---------------------------------------------------------------- (c) the core
def fx_core(p,f,pr,m): shed(p,f,pr,m)
def po_core(img,f,pr,m):
    x,y,un=at(pr,m[0].joint(f,'Spine1'));s=list(pr.spot.values())[0]['core'];x,y=pr(s)[:2];return fxm.glowcore(img,x,y,un*2.6,.5*POW(f)['power'],(255,140,50))
def coreA():
    """the chest alone: bowed over, dead; it heaves with every beat as the core catches"""
    a=Take(A,1,rec('56_05'),[(40,4590),(54,4610)],face_at=4660);a=Over(a,[('LowerBack',Z3,curve((40,-26),(43,-26),(44.3,-15),(46.3,-22),(48,-10),(53,-6))),('Spine1',Z3,curve((40,-12),(43,-12),(44.6,-3),(46.6,-9),(49,4),(53,5))),('Neck',Z3,curve((40,-34),(48,-36),(53,-30)))]);hip=lambda x,y,z:(lambda f:a.p.joint(f,'Hips')+V(x,y,z));a.aim('n',40,hip(1.,-1.6,6.2),9,40);a.aim('f',40,hip(1.,-1.6,-6.2),9,40);return Loose(a,(),.6),None
def fx_core(p,f,pr,m):
    c=m[0].joint(44,'Spine1')
    for i in range(46):
        r=R_('cc',i);u=f-(r.choice((43.6,46.4,48.5))+r.uniform(0,3.5))
        if u>0: x,y,un=at(pr,c+V(r.uniform(1.6,3.4),r.uniform(1.2,3.2)-.06*u*u-.05*u,r.uniform(-4,4)));fxm._clod(p,x,y,un*r.uniform(.05,.2),r.uniform(0,6)+u*.15,i,r.random()<.3)
def po_core(img,f,pr,m):
    x,y=pr(list(pr.spot.values())[0]['core'])[:2];return fxm.glowcore(img,x,y,at(pr,m[0].joint(f,'Spine1'))[2]*3.2,.5*POW(f)['power'],(255,140,50))
SH['1_core']=Shot(n=13,t0=40,mk=coreA,only='A',hits=(44,48),state=st(A=lambda f:dict(power=POW(f)['power'],eyes=0.)),eye=lambda m,f:m[0].joint(44,'Spine1')+V(9.4-.16*(f-40),-3.4,3.6),look=lambda m,f:m[0].joint(44,'Spine1')*.6+m[0].joint(f,'Spine1')*.4+V(1.,.1,-.2),fov=46,roll=-8,bg='g_low',g=.95,x0=600,shadow=0,os=1.4,cam2=lambda f:(*(np.array(kick(f+40,44,.007,4))+kick(f+40,48,.012,5)),1.),fx=fx_core,post=po_core,skip=('front',))
SH['1_eyes']=Shot(n=10,t0=53,mk=wake,only='A',hits=(56,),state=st(A=POW),eye=lambda m,f:m[0].joint(58,'Head')+V(9.6,-1.4,4.4),look=lambda m,f:m[0].joint(58,'Head')*.35+m[0].joint(f,'Head')*.65+V(.4,.35+1.25*sm(lin(f,56,61)),0),fov=30,roll=-7,bg='g_low',g=1.05,x0=800,shadow=0,cam2=lambda f:(*kick(f+53,56,.006,5),1+.006*f),fx=lambda p,f,pr,m:shed(p,f,pr,m),skip=('front',))
# ---------------------------------------------------------------- (d) he gets up
def fx_rise(p,f,pr,m):
    if f>97:
        for i,(v_,a_) in enumerate((('ventL',-62),('ventR',-118))): x,y=pr(pr.spot['Ahill'][v_])[:2];fxm.steam(p,x,y,at(pr,m[0].joint(f,'Spine1'))[2],f-97-i*1.5,21+i,a_,.45)
    shed(p,f,pr,m);x,y,un=at(pr,V(AX+1,0,3));fxm.dustwall(p,x,y,un*.6,f-86,11,-1,.7);fxm.dustwall(p,x+un*3,y,un*.6,f-88,12,1,.7);skirt(p,f,pr,3,AX-8,AX+11,3.6,1.7*(1-.5*sm(lin(f,62,80))),1+2*pulse(f,86,1,2,10))
SH['1_rise']=Shot(n=46,t0=62,mk=wake,only='A',state=st(A=POW),eye=lambda m,f:rise_eye(f),look=lambda m,f:V(AX+2.2-3.6*sm(lin(f,74,100)),4.8+1.4*(1-sm(lin(f,62,70)))+8.2*sm(lin(f,74,102)),0),fov=60,roll=lambda f:-8+13*sm(lin(f,64,106)),bg='g_low',g=.95,x0=1200,rise=.12,os=1.45,cam2=lambda f:(*(np.array(kick(f+62,72,.008,7))+kick(f+62,86,.014,9)+kick(f+62,100,.012,9)),1.),fx=fx_rise,skip=('front',))
# ---------------------------------------------------------------- (e) two faces, a fist
def mugB():
    """chin up, looks down his nose, then drops the brow"""
    b=Take(Bb,-1,rec('144_20'),[(0,96),(24,130)],mirror=True,face_at=110);b=Over(b,[('Neck',Z3,curve((0,-20),(4,-22),(6.5,8),(8.5,2),(14,4))),('Neck',Y3,curve((0,16),(4,18),(7,-4),(14,-2))),('Spine1',Z3,curve((0,-6),(5,-7),(8,4),(14,3)))]);hip=lambda x,y,z:(lambda f:b.p.joint(f,'Hips')+V(x,y,z));b.aim('n',0,hip(.6,-.5,3.9),9,40);b.aim('f',0,hip(.4,-.5,-3.9),9,40);return None,Loose(b,(),.6)
def mugA():
    """head low between the shoulders; the answer is a slow lift of the eyes and one hard set of the neck"""
    a=Take(A,1,rec('56_05'),[(0,4590),(24,4620)],face_at=4660);a=Over(a,[('Neck',Z3,curve((0,-24),(4,-26),(6.5,2),(8.5,-7),(14,-5))),('Neck',Y3,curve((0,-26),(4,-26),(6.5,-10),(14,-14))),('Spine1',Z3,curve((0,4),(5,5),(8,-7),(14,-5))),('LeftShoulder',X3,curve((3,0),(6,-14),(9,-8))),('RightShoulder',X3,curve((4,0),(7,14),(10,8)))]);hip=lambda x,y,z:(lambda f:a.p.joint(f,'Hips')+V(x,y,z));a.aim('n',0,hip(.8,-.6,5.2),9,40);a.aim('f',0,hip(.8,-.6,-5.2),9,40);return Loose(a,(),.6),None
SH['1_faceB']=Shot(n=9,t0=2,mk=mugB,only='B',state=st(B=lambda f:dict(eyes=ramp(f,(0,.9),(4,.9),(6,1.5),(12,1.2)))),eye=lambda m,f:m[1].joint(8,'Head')+V(-12,-1.6,7.5),look=lambda m,f:m[1].joint(8,'Head')*.6+hx(m,1,f)*.4+V(-.1,.25,0),fov=20,bg='g_coast',g=.95,x0=2600,shadow=0,os=1.4,roll=-9,cam2=lambda f:(10-2*f,0,1.+.006*f),skip=('front',))
SH['1_faceA']=Shot(n=11,t0=2,mk=mugA,only='A',state=st(A=lambda f:dict(eyes=ramp(f,(0,.9),(5,.9),(7,1.5)),power=1.1)),eye=lambda m,f:m[0].joint(8,'Head')+V(12,-1.8,7),look=lambda m,f:m[0].joint(8,'Head')*.6+hx(m,0,f)*.4+V(.1,.2,0),fov=24,bg='g_coast',g=.95,x0=900,shadow=0,os=1.4,roll=8,cam2=lambda f:(-10+2*f,0,1.+.006*f),skip=('front',))
def fistc():
    m=mugA()[0];q=Over(m.p);h=lambda f:m.p.p.joint(f,'Hips')+V(6.6,4.4+.7*sm(lin(f,2,6))-.35*pulse(f,6,1,1,4),4.2);q.aim('n',0,h,9,40);q.grip=lambda f:float(np.interp(f,[0,5,6],[0,0,1.]));return q,None
SH['1_fist']=Shot(n=7,t0=2,mk=fistc,only='A',hits=(6,),state=st(A=dict(power=1.2)),eye=lambda m,f:m[0].joint(6,'RightHand')+V(6.2,-1.9,3.2),look=lambda m,f:m[0].joint(6,'RightHand')+V(-.6,.8,-.6),fov=50,roll=-10,bg='g_low',g=.95,x0=400,shadow=0,os=1.4,cam2=lambda f:(*kick(f+2,6,.012,5),1.+.03*lin(f,4,6)),skip=('front',))
# ---------------------------------------------------------------- (f) they run
def steps(m,T0,T1):
    """frames on which a foot comes down, and where"""
    O=[]
    for sd in('Left','Right'):
        P=[m.joint(t,sd+'ToeBase') for t in np.arange(T0-1,T1+1,.5)];g=m.th*m.scale+.35
        for i in range(1,len(P)):
            if P[i][1]<g<=P[i-1][1]: O.append((T0-1+i*.5,P[i]*[1,0,1]))
    return sorted(O,key=lambda q:q[0])
MEMO={}
def treads(m,k,T0,T1):
    if k not in MEMO: MEMO[k]=steps(m,T0,T1)
    return MEMO[k]
def pound(p,f,pr,m,k,T0,T1,s=.5,only=(0,1)):
    for i in only:
        d=1 if i==0 else -1
        for n,(t,P) in enumerate(treads(m[i],(k,i),T0,T1)):
            if f<t: continue
            x,y,un=at(pr,P+V(0,0,.6))
            if un<125 and -500<x<2400 and 350<y<1500: fxm.groundburst(p,x,y,un,f-t,n*7+i,-.5*d,s)
def jar(m,k,T0,T1,a=.014,only=(0,1)):
    def c(f):
        o=np.zeros(2)
        for i in only:
            for t,_ in MEMO.get((k,i),()): o+=kick(f,math.ceil(t),a,6)
        return o
    return c
def tread(m,i,k,a,b):
    """the footfall inside this shot: the camera lies in the grass beside it"""
    L=[q for q in treads(m[i],(k,i),0,28) if a<=q[0]<=b] or treads(m[i],(k,i),0,28)[:1];return L[0]
def boot(i,k,a,b,d): return dict(eye=lambda m,f:tread(m,i,k,a,b)[1]+V(5.4*d,.75,5.2),look=lambda m,f:tread(m,i,k,a,b)[1]+V(-1.6*d+.35*d*(f-a),3.4,-.4))
fxb=lambda i,k,s_,cl=0:(lambda p,f,pr,m:(pound(p,f,pr,m,k,0,28,s_,(i,)),cl and f>=tread(m,i,k,*cl)[0] and clods(p,f,9,6+i,tread(m,i,k,*cl)[0])))
ONES=range(0,40)
SH['1_footA']=Shot(n=7,t0=5,mk=launch,only='A',hits=ONES,state=st(A=dict(power=1.2)),**boot(0,'lA',6,10,1),fov=62,roll=9,bg='g_track',g=.95,x0=600,rise=.12,os=1.45,cam2=lambda f:(*jar(None,'lA',0,20,.03,(0,))(f+5),1.),fx=fxb(0,'lA',.38,(6,10)),skip=('front',))
SH['1_footB']=Shot(n=5,t0=9,mk=launch,only='B',hits=ONES,**boot(1,'lB',9,13,-1),fov=62,roll=-10,bg='g_track',g=.95,x0=2600,rise=.12,os=1.45,cam2=lambda f:(*jar(None,'lB',0,20,.03,(1,))(f+9),1.),fx=fxb(1,'lB',.40,(9,13)),skip=('front',))
SH['1_runA']=Shot(n=10,t0=1,mk=charge,only='A',hits=ONES,state=st(A=dict(power=1.25)),eye=lambda m,f:V(hp(m,0,6)+16.+.5*(f-1),1.1,5.2),look=lambda m,f:hx(m,0,f,'Spine1')*[1,.72,1]+V(0,.8+.5*(f-1)*.4,-1.4),fov=56,roll=lambda f:8-.6*f,bg='g_track',g=.9,x0=900,rise=.14,os=1.5,cam2=lambda f:(*jar(None,'ch',0,28,.02,(0,))(f+1),1.),under=lambda p,f,pr,m:pound(p,f,pr,m,'ch',0,28,.6,(0,)),skip=('front',))
SH['1_both']=Shot(n=7,t0=11,mk=charge,hits=ONES,state=st(A=dict(power=1.2)),eye=lambda m,f:V(hp(m,0,17)-5.,1.3,16.),look=lambda m,f:V(hp(m,0,17)+8.,8.4,-1),fov=52,roll=-6,bg='g_track',g=.8,x0=1500,rise=.16,os=1.5,blur=(0,lambda f:.12),cam2=lambda f:(*jar(None,'ch',0,28,.02,(0,))(f+11),1.),fx=lambda p,f,pr,m:pound(p,f,pr,m,'ch',0,28,.5),skip=('front',))
SH['1_overB']=Shot(n=7,t0=15,mk=charge,hits=ONES,state=st(A=dict(power=1.35,eyes=1.4)),eye=lambda m,f:hx(m,1,f,'Spine1')+V(7.6,-.6,5.6),look=lambda m,f:hx(m,1,f,'Spine1')+V(-9,-1.2,-.6),fov=54,roll=10,bg='g_track',g=.85,x0=2300,rise=.14,os=1.5,cam2=lambda f:(*jar(None,'ch',0,28,.014)(f+15),1.),under=lambda p,f,pr,m:pound(p,f,pr,m,'ch',0,28,.5,(0,)),skip=('front',))
SH['1_close']=Shot(n=8,t0=19,mk=charge,hits=ONES,state=st(A=lambda f:dict(power=ramp(f,(8,1.),(25,1.5)))),eye=lambda m,f:V(hp(m,0,f)*.7-10.,1.8,15.5-.25*(f-18)),look=lambda m,f:V(mx(m,f)*.5+hp(m,0,f)*.5+4.,11.6,-.5),fov=60,roll=lambda f:-9+.4*(f-18),bg='g_track',g=.8,x0=2000,rise=.14,os=1.5,cam2=lambda f:(*jar(None,'ch',0,28,.016)(f+19),1.+.006*f),fx=lambda p,f,pr,m:pound(p,f,pr,m,'ch',0,28,.45),skip=('front',))
