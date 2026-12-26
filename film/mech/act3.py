"""ACT 3: ARGENT presses. Blades out, thruster dash, three cuts, the pauldron comes off, the cliff edge, the dark, the catch, the snap."""
from film import *
import film,skia
PR=os.environ.get('PR')
BL=5.2   # how far the blade reaches past the wrist
def blade(m,f,s='Left',L=BL):
    """wrist and tip of a forearm blade at performance frame f"""
    k='blade'+s[0]
    if k+'0' in m.a.K.pts:  # the real one: it runs along the outside of the forearm
        M,r,_=m.solve(f);G=m.fk(M,r);o=[]
        for q in '01': b,p=m.a.K.pts[k+q];j=m.ix(b);o.append((G[j]+M[j]@(p-m.h.J[j]))*m.scale)
        return o[0],o[1]
    e,h=m.joint(f,s+'ForeArm'),m.joint(f,s+'Hand');return h,h+unit(h-e)*L
def bpt(m,f,s,u): h,t=blade(m,f,s);return h+(t-h)*u
def seq(*k): return lambda f:np.array([np.interp(f,[q[0] for q in k],[q[1][i] for q in k]) for i in range(3)])
def snapto(*k):
    """hand path in steps: holds each place, then shoots to the next over ~2 frames (k: (time of arrival, point or function))"""
    def g(f):
        v=lambda p:np.array(p(f) if callable(p) else p,float);o=v(k[0][1])
        for t,p,d in [(q+(2.4,))[:3] for q in k[1:]]:
            u=sm(lin(f,t-d,t));o=o*(1-u)+v(p)*u
        return o
    return g
T1,T2,T3,T4=5,11,20,30
def press():
    """slash, chop, spin slash on crossed arms, then the downward cut that takes his shoulder plate"""
    g=rec
    b1=Take(Bb,-1,g('02_09'),[(-8,150),(0,196),(2.6,232),(5,276),(8,304)],mirror=True,face_at=(276,'LeftHand'));b1.lay+=[('LowerBack',Z3,curve((-6,-6),(1,-16),(4,16),(8,20),(11,8)))]
    b2=Take(Bb,-1,g('02_07'),[(6,1040),(8.8,1078),(11,1097),(13.4,1150),(17,1180)],face_at=(1100,'RightHand'));b2.lay+=[('LowerBack',Z3,curve((6,0),(8.4,-16),(11,14),(14,12),(18,0)))]
    b3=Take(Bb,-1,g('02_09'),[(13,620),(17,722),(20,800),(23,822),(26,840)],mirror=True,face_at=(800,'LeftHand'))
    b4=Take(Bb,-1,g('02_07'),[(23,520),(27,588),(30,616),(32.5,664),(38,700)],mirror=True,face_at=(618,'LeftHand'));b4.lay+=[('LowerBack',Z3,curve((24,0),(27.6,-22),(30.4,16),(33,20),(38,10)))]
    a=Take(A,1,g('56_05'),[(-10,4600),(12,4640),(40,4700)],at=(0,0),face_at=4660);a.lay+=[('LowerBack',Z3,lambda t:-10),('Spine1',Z3,lambda t:-6),('Neck',Z3,lambda t:10)]
    ax=curve((-10,0),(T1,0),(T1+1.5,-2.2),(T1+4,-3.6),(T2,-3.8),(T2+1.5,-6.2),(T2+4,-7.4),(T3,-7.8),(T3+1.6,-12.6),(T3+5,-15.6),(T4,-16),(T4+2.4,-20.),(T4+8,-21.6))
    a=Over(a,struck(T1,-1,'chest',.8,0)+struck(T2,-1,'chest',.85,0)+struck(T3,-1,'chest',1.25,0)+[('Spine1',Y3,curve((T1,0),(T1+1.2,24),(T1+5,4),(T2,0),(T2+1.2,-28),(T2+5,-4),(T3,0),(T3+1.2,32),(T3+7,6),(T4,0))),('Neck',Y3,curve((T1,0),(T1+1.4,30),(T1+5,0),(T2,0),(T2+1.4,-34),(T2+5,0),(T3,0),(T3+1.4,40),(T3+7,0))),('LowerBack',X3,curve((T1,0),(T1+1.6,10),(T1+5,0),(T2,0),(T2+1.6,-12),(T2+5,0),(T3,0),(T3+2,14),(T3+8,0))),('Neck',Z3,curve((T4,0),(T4+1.6,34),(T4+5,-20),(T4+9,-26))),('LowerBack',Z3,curve((T4,0),(T4+1.6,-16),(T4+5,-26),(T4+9,-18))),('Spine1',X3,curve((T4,0),(T4+1.2,-26),(T4+5,-18),(T4+9,-10))),('Neck',Y3,curve((T4,0),(T4+1.4,30),(T4+6,16)))],off=lambda f:(ax(f),0,0))
    a=Low(a,curve((-8,.6),(T1,.2),(T1+1.5,1.4),(T1+4,.6),(T2,.4),(T2+1.5,2.3),(T2+5,.8),(T3,.6),(T3+2,2.),(T3+7,1.),(T4,.8),(T4+2,2.8),(T4+8,2.4)),0.)
    # stand every stroke so the blade bites about halfway along, right where his forearms cross
    G=lambda f:a.joint(f,'Head')+np.array([3.2,-.9,.2])
    def put(b,t,s,u,P): move(b,[(P-bpt(b,t,s,u))[0],0,(P-bpt(b,t,s,u))[2]])
    put(b1,T1,'Left',.45,G(T1));put(b2,T2,'Right',.45,G(T2)+[0,1.2,0]);put(b3,T3,'Left',.45,G(T3)+[0,-.6,0]);S4=a.joint(T4,"RightArm")+np.array([1.0,1.2,1.4]);put(b4,T4,"Left",.72,S4)
    b=Blend(b1,b2,5.8,8.4,plant='f',place=False,arms=.4);b=Blend(b,b3,12.6,16,plant='n',place=False,arms=.6);b=Blend(b,b4,22,26,plant='f',place=False,arms=.6)
    yaw=curve((13,0),(15,-60),(17.4,-200),(19.4,-340),(20.6,-360),(60,-360));b=Over(b,[('all',Y3,lambda f:yaw(f) if f<21 else 0.),('Neck',Y3,curve((13,0),(14.5,50),(16.4,60),(17.6,-60),(20,0)))],off=lambda f:(0,.9*math.sin(math.pi*lin(f,14,19.5)),0))
    # the block: near forearm over far, crossing exactly on the blade
    pt=lambda t,s:(lambda P:P)(bpt(b,t,s,.45));X1,X2,X3_=pt(T1,'Left'),pt(T2,'Right'),pt(T3,'Left')
    rel=lambda x,y,z:(lambda f:a.p.joint(f,'Head') if False else a.joint(f,'Head')+np.array([x,y,z]))
    stay=lambda X,t:(lambda f:X+(a.joint(f,'Head')-a.joint(t,'Head'))*[1,.6,1] if f>t else X)
    ad=lambda q,o:(lambda f:q(f)+np.array(o,float))
    PR and [print(n,np.round(q,1),np.round(a.joint(t,'Head'),1)) for n,t,q in((1,T1,X1),(2,T2,X2),(3,T3,X3_),(4,T4,bpt(b,T4,'Left',.5)))]
    H=lambda o,w:snapto((-99,rel(*w)),(T1-.3,ad(stay(X1,T1),o)),(T1+4.4,rel(*w)),(T2-.3,ad(stay(X2,T2),o)),(T2+5,rel(*w)),(T3-.3,ad(stay(X3_,T3),o)))
    c=Over(a);c.aim('n',T3-30+0,H((-.5,1.7,-1.),(2.6,-1.6,1.2)),1,32+T3-T3+3,7);c.aim('f',T3-30,H((-.9,1.5,1.2),(3.,-1.2,-1.)),1,34,8);c.aim('f',T4+4.6,lambda f:a.joint(f,'RightArm')+np.array([1.5,-.4,1.2]),3.4,20,5);A_=c
    film.HITS.clear()
    for t,X in((T1,X1),(T2,X2),(T3,X3_),(T4,bpt(b,T4,'Left',.5))): film.HITS.append((t,X,1.))
    return Loose(Steps(A_,-8,40),(T1,T2,T3,T4),.7),Loose(Steps(b,-8,40,free=((12.6,20.5),)),(T1,T2,T3,T4),.6)
EDGE=-26.5  # where the turf ends behind him
KN=dict(low=4.5)
def kneeling(at,t0=0,hold=60,lean=0.):
    """drops: the near knee goes to the ground, one fist props him, the head sinks last. t0 = the leg starts to give"""
    c=curve;m=Take(A,1,rec('137_41'),[(t0-20,250),(t0+hold,520)],at=(at,0),face_at=400)
    m.lay+=[('LowerBack',Z3,c((t0-6,-8),(t0,-14),(t0+4.6,-10),(t0+7,-40),(t0+10,-31),(t0+16,-35),(t0+40,-38))),('Spine',Z3,c((t0-6,-4),(t0+5,2),(t0+8,-18),(t0+12,-12),(t0+18,-15))),('Neck',Z3,c((t0-6,6),(t0+2,14),(t0+7,-2),(t0+9,-26),(t0+13,-14),(t0+19,-24),(t0+26,-30))),('LowerBack',Y3,lambda t:-14),('Neck',Y3,c((t0,0),(t0+12,-12))),('Spine1',X3,c((t0,0),(t0+7,10),(t0+12,6)))]
    F=m.joint(t0,'LeftFoot');N=m.joint(t0,'RightFoot');o=Over(Low(m,c((t0-6,.6),(t0,.4),(t0+4,2.4),(t0+6.4,5.3),(t0+8,4.6),(t0+hold,4.75)),.1))
    o.aim('kf',t0+4.5,F+np.array([2.9,0,-.5]),3.5,999,4);o.aim('kn',t0+6,N+np.array([-3.4,.5,.3]),4,999,4)
    o.aim('f',t0+9,lambda f:F+np.array([2.6,5.0,-.4]),5,999,4);o.aim('n',t0+8.4,lambda f:N+np.array([3.1,1.05,2.6]),4.4,999,4);return o
KICK=8
def boot():
    """straight kick to the chest; he goes back across the turf, the heel finds the edge and breaks it, he drops"""
    g=rec;c=curve
    b=Take(Bb,-1,g('135_04'),[(-6,322),(0,344),(4,358),(6.4,371),(8,376),(11,388),(24,440)],mirror=True,face_at=(375,'LeftFoot'))
    a=Take(A,1,g('56_05'),[(-10,4600),(12,4640),(40,4700)],at=(0,0),face_at=4660);a.lay+=[('LowerBack',Z3,lambda t:-26),('Spine1',Z3,lambda t:-8),('Neck',Z3,lambda t:16),('LeftArm',Z3,lambda t:-20),('RightArm',Z3,lambda t:-44)]
    a=Low(a,c((-6,2.2),(8,1.8),(10,1.),(14,2.6),(20,1.4)),0.)
    P=a.joint(8,'Spine1')+np.array([1.8,-.6,.4]);j='LeftFoot';q=b.joint(8,j);move(b,[P[0]-q[0],0,P[2]-q[2]]);P[1]=min(P[1],q[1]+2.4)
    b=Over(b);b.aim('n',2,lambda f:b.p.joint(f,'Hips')+np.array([4.2,3.4,2.4]),30,99);b.aim('f',2,lambda f:b.p.joint(f,'Head')+np.array([.4,2.6,-3.6]),30,99);b.aim('kn',8,lambda f:P+np.array([-1.4*lin(f,8,9.5),0,0]),3,1.4,3)
    a5=Take(A,1,g('81_12'),[(8,188),(12,196),(17,212),(23,232),(32,250)],face_at=230,plant=False)
    a=join(a,a5,8,12);a=Over(a,struck(8,-1,'chest',1.)+[('RightArm',Z3,c((10,0),(15,-70),(21,-86),(25,-110),(30,-60))),('LeftArm',Z3,c((11,0),(16,-30),(21,-46),(25,-80),(30,-40))),('LowerBack',Z3,c((8,0),(9.6,-34),(12,-30),(17,-6),(21,8),(24.5,28),(28,6))),('Neck',Z3,c((10,0),(14,-10),(20,16),(25,34),(30,4)))],off=lambda f:(-24*(1-(1-lin(f,8,22))**2.2),2.2*math.sin(math.pi*lin(f,8,13.4)),0))
    h=min(a.joint(22,'LeftToeBase')[0],a.joint(22,'RightToeBase')[0])
    d=EDGE+1.0-h;S_=lambda m:Over(m,off=lambda f:(d,0,0));film.HITS.clear();film.HITS.append((8,P+[d,0,0],1.4))
    return Loose(S_(a),(8,),.8),Loose(S_(b),(8,),.7)
def dark():
    """the machine goes out on one knee at the edge; the other one takes his time walking up"""
    a=kneeling(EDGE+4.6,0,70);b=Take(Bb,-1,rec('132_20'),[(0,110),(60,285)],at=(24,-1.),ex=.45)
    b=Over(b,[('LowerBack',Z3,lambda t:5),('Neck',Z3,lambda t:7),('LeftArm',X3,lambda t:-14),('RightArm',X3,lambda t:14)]);b.aim('f',46,lambda f:b.p.joint(f,'Head')+np.array([-.4,4.,-2.4]),18,99);a=Over(a,[('Spine1',Z3,lambda t:7*math.sin(t*.42)),('LowerBack',Z3,curve((30,0),(37,2),(41,-9),(56,-13))),('Neck',Z3,curve((30,0),(38,4),(43,-20),(47,-15),(56,-24)))]);return Loose(a,(6,40,),1.),Loose(stride(b,99,1.),(),.8)
CATCH,SNAP=12,34
def judge():
    """the killing stroke, the fist that stops it, the twist that breaks it"""
    g=rec;c=curve
    a0=kneeling(EDGE+4.6,-30,110)
    b=Take(Bb,-1,g('02_07'),[(-14,30),(0,70),(6,112),(9.4,134),(12,150),(20,154),(34,158),(40,166)],face_at=(150,'RightHand'));b.lay+=[('LowerBack',Z3,c((-14,0),(0,-10),(8,-22),(12,8),(15,14),(34,20),(38,0))),('Neck',Z3,c((0,0),(12,-10),(34,-14)))]
    hd=a0.joint(CATCH,'Head');P0=hd+np.array([3.3,3.4,.6]);q=bpt(b,CATCH,'Right',.62);move(b,[P0[0]-q[0],0,P0[2]-q[2]])
    push=lambda f:0.
    # head comes up first, then the near arm shoots up under the blade; at the snap the whole back turns into it and he drives off the front foot
    a=Over(a0,[('Neck',Z3,c((-1,0),(3.5,34),(6.5,66),(9,50),(12,38),(SNAP,38),(SNAP+4,32))),('LowerBack',Z3,c((6,0),(12,26),(16,18),(SNAP-6,24),(SNAP-2,10),(SNAP+2,34),(SNAP+10,22))),('LowerBack',Y3,c((6,0),(12,16),(SNAP-5,14),(SNAP-1,24),(SNAP+3,-6),(SNAP+10,2))),('Spine1',Y3,c((SNAP-5,0),(SNAP-1,14),(SNAP+3,-10),(SNAP+10,0)))])
    a=Low(a,c((8,0),(12,-.5),(14,.7),(20,.1),(SNAP-4,.4),(SNAP+2,-1.4),(SNAP+12,-2.2)),.1)
    b=Over(b,[('all',Z3,c((SNAP-1,0),(SNAP+3,-12),(SNAP+8,-6),(SNAP+14,-3)))]+struck(SNAP+.4,1,'chin',.62),off=lambda f:((.5*sm(lin(f,16,30))*-1)+8.5*(1-(1-lin(f,SNAP,SNAP+11))**2.3),.0,0))
    bl=lambda f:bpt(b,f,'Right',.62)
    def fist(f):
        if f<=CATCH+.01: return bl(CATCH)+np.array([-.2,-.5,.3])
        if f<SNAP: return bl(f)+np.array([-.2,-.5,.3])
        e=bl(SNAP-.01)+np.array([-.2,-.5,.3]);u=sm(lin(f,SNAP,SNAP+3));return e+np.array([-1.2,-3.2,2.2])*u+np.array([1.6,0,0])*math.sin(math.pi*u)
    a=Over(a);a.aim('n',CATCH-.3,fist,4.2,SNAP+30,8)
    b=Over(b);b.aim('n',9,lambda f:b.p.joint(f,'Hips')+np.array([3.2,1.2,2.6]),8,99)
    film.HITS.clear();film.HITS.extend([(CATCH,bl(CATCH),1.6),(SNAP,bl(SNAP-.1),1.6)])
    return Loose(Steps(a,-10,50),(CATCH,SNAP),.6),Loose(Steps(b,-10,54),(CATCH,SNAP),.7)

def drawn_():
    """he lets one arm drop away from his side and the blade comes out of it"""
    m=Take(Bb,-1,rec('144_20'),[(0,96),(30,170)],mirror=True,face_at=160);m=heave(m,1.6,.6);m.lay+=[('Spine',Z3,lambda t:8),('LeftShoulder',X3,curve((3,0),(5,-9),(8,-3)))]
    o=Over(m);J=o.joint(4,'LeftArm');o.aim('n',4,lambda f:J+np.array([-2.6-.5*pulse(f,5,1,1,4),-4.6+.7*pulse(f,5,1,1,4),2.4]),30,99);o.aim('f',4,lambda f:o.p.joint(f,'RightArm')+np.array([1.2,-5.2,-1.4]),30,99);return None,Loose(o,(),.5)
def rush():
    """flat out behind his thrusters, one blade trailing, the other crossed over"""
    c=curve;m=Take(Bb,-1,rec('49_04'),[(-4,150),(12,176)],ex=.2,plant=False)
    m=Over(m,[('all',Z3,c((0,34),(9,46))),('Neck',Z3,c((0,-34),(9,-42))),('Spine1',Y3,c((0,14),(9,-22)))],off=lambda f:(46-5.6*f-.18*f*f,2.2+.25*math.sin(f*1.3),0));h=lambda n,x,y,z:(lambda f:m.joint(f,n)+np.array([x,y,z]))
    o=Over(m);o.aim('n',3,h('Spine1',4.6,1.6,3.4),30,99);o.aim('f',3,h('Spine1',2.4,-1.6,-3.6),30,99);return None,Loose(o,(),.6)

# ---------------------------------------------------------------- drawing helpers
KT={q['tag'] for q in Bb.K.info if q['tag']}
HASB='bladeL' in KT
F_=np.asarray
def UN(pr,P): return float(np.linalg.norm(pr(F_(P,float)+[0,1.,0])[:2]-pr(F_(P,float))[:2]))
def on(l=1,r=1,**k):
    """ARGENT's state with the blades: 0 away, 1 out, 2 broken stub"""
    s={n for n,v in(('bladeL',l==1),('bladeR',r==1),('bladeL_broken',l==2),('bladeR_broken',r==2)) if v};return dict(dict(dmg=1,shown=s,hidden=set()),**k)
def standin(p,f,pr,m,l=1,r=1):
    """a plain blade while the real one is still on the drawing board"""
    if HASB or m[1] is None: return
    for s,v in(('Left',l),('Right',r)):
        if not v: continue
        h,t=blade(m[1],f,s,BL if v==1 else 1.6);e=m[1].joint(f,s+'ForeArm');q=[pr(e*.5+h*.5)[:2],pr(h)[:2],pr(t)[:2]];d=q[2]-q[0];w=UN(pr,h)*.45;n=np.array([-d[1],d[0]])/(np.linalg.norm(d)+1e-6)*w;p.poly([q[0]+n*1.2,q[1]+n*1.3,q[2],q[0]-n*1.2],(26,19,24));p.poly([q[0]+n*.8,q[1]+n*.9,q[2],q[0]-n*.8],(236,243,248))
def swish(p,f,pr,m,s='Left',back=2.4,u0=.12,col=(255,255,255),lo=1.6):
    """the sheet of air the edge has just gone through: follows the real path of the blade"""
    v=np.linalg.norm(blade(m[1],f,s)[1]-blade(m[1],f-1,s)[1])
    if v<lo: return
    T=np.linspace(f-back,f,13);B=[blade(m[1],t,s) for t in T];W=[B[0]]
    for b in B[1:]:
        if np.linalg.norm(b[1]-W[-1][1])>.6: W.append(b)
    if len(W)<3: return
    from scipy.interpolate import PchipInterpolator as PI
    W=W[-6:];q_=np.array([np.r_[b[0],b[1]-b[0]] for b in W]);r_=np.linalg.norm(q_[:,3:],axis=1).mean();Q=PI(np.arange(len(W)),q_,axis=0)(np.linspace(0,len(W)-1,37));B=[(c[:3],c[:3]+c[3:]/(np.linalg.norm(c[3:])+1e-9)*r_) for c in Q]
    o=[pr(b[1])[:2] for b in B];k=[(i/36)**.8 for i in range(37)];i_=[pr(b[1]+(b[0]-b[1])*(1-u0)*q)[:2] for b,q in zip(B,k)];i2=[pr(b[1]+(b[0]-b[1])*(1-u0)*q*.42)[:2] for b,q in zip(B,k)]
    p.poly(o+i_[::-1],(178,214,238),.50);p.poly(o+i2[::-1],col,.93)
def hitfx(p,f,pr,ang=None,size=1.,seed=5):
    for i,(t,P,k) in enumerate(film.HITS):
        if not 0<=f-t<16: continue
        x,y=pr(P)[:2];un=UN(pr,P);a=(200,115,215,120)[i%4] if ang is None else ang;fxm.clash(p,x,y,un,f-t,seed+i*7,a,floor=pr(F_([P[0],0,P[2]]))[1],size=size*k)
        fxm.sparks(p,x,y,un*1.5,f-t,seed+i,-110,75,34,floor=pr(F_([P[0],0,P[2]]))[1])
def jolt3(f,amp=.02,n=8):
    x=y=0
    for t,P,k in film.HITS: a,b=shake(f,t,amp*k,n);x+=a;y+=b
    return x,y
def feet(p,f,pr,m,i,T,size=.6,seed=3,lean=0.):
    """earth thrown up where a foot comes down hard; T: (time, side, size)"""
    for j,(t,s,k) in enumerate(T):
        if f>=t: P=m[i].joint(t,s+'ToeBase')*[1,0,1];x,y=pr(P)[:2];un=min(UN(pr,P),58.);fxm.groundburst(p,x,y,un,f-t,seed+j,lean,size*k)
def gash(p,f,pr,m,i,t0,seed=2,w=.55):
    """the furrow both feet plough"""
    if f<=t0: return
    for sd in('Left','Right'):
        T=np.linspace(t0,f,9);Q=[m[i].joint(t,sd+'ToeBase')*[1,0,1] for t in T]
        if abs(Q[-1][0]-Q[0][0])<1: continue
        o=[pr(q+[0,.02,w*(.6+.5*math.sin(j*2.1+seed))])[:2] for j,q in enumerate(Q)];u=[pr(q-[0,-.02,w*(.6+.5*math.cos(j*1.7+seed))])[:2] for j,q in enumerate(Q)];p.poly(o+u[::-1],(78,58,46));p.poly(o+[(a*.55+b*.45) for a,b in zip(F_(o),F_(u))][::-1],(112,84,62))
PSH=[(-1.7,-.9),(-1.2,.5),(-.35,1.15),(.7,1.),(1.45,.35),(1.7,-.55),(1.1,-.8),(.8,-1.25),(.1,-1.0),(-.5,-1.35),(-1.0,-.95)]
def slab(p,pr,P,R,sz=1.4,cols=((138,126,118),(82,74,82),(44,38,48)),hot=1.):
    """the cut plate itself, turning in space: a thick piece of armour with one glowing edge. R: 3x3 rotation"""
    S_=[F_([x,y,0])*sz for x,y in PSH];L=unit(F_([-.45,.85,.55]));n=R@F_([0,0,1.]);c=pr.eye_-P if hasattr(pr,'eye_') else F_([0,0,1.]);sg=1 if n@c>0 else -1
    A_=[P+R@(q+[0,0,.2*sz*sg]) for q in S_];B=[P+R@(q-[0,0,.2*sz*sg]) for q in S_];a=[pr(q)[:2] for q in A_];b=[pr(q)[:2] for q in B];un=UN(pr,P);iw=max(3.,un*.075)
    N=len(a);C=np.mean(a,0);grow=lambda P_:[(x+(x-C[0])/(np.hypot(x-C[0],y-C[1])+1e-6)*iw,y+(y-C[1])/(np.hypot(x-C[0],y-C[1])+1e-6)*iw) for x,y in P_]
    p.poly(grow(b),(20,14,18));p.poly(grow(a),(20,14,18))
    for i in range(N):
        j=(i+1)%N;p.poly([a[i],a[j],b[j],b[i]],(20,14,18));cut=5<=i<=9;q=[F_(a[i])*.94+C*.06,F_(a[j])*.94+C*.06,F_(b[j])*.94+C*.06,F_(b[i])*.94+C*.06];p.poly(q,(255,196,90) if cut and hot>.4 else (200,84,36) if cut else cols[2])
    d=abs(n@L);p.poly(a,cols[0] if (n*sg)@L>.45 else cols[1]);p.poly([a[i] for i in(0,1,2,8,9,10)] ,cols[1] if (n*sg)@L>.45 else cols[2]);p.poly([(F_(a[2])*.62+C*.38),(F_(a[3])*.62+C*.38),(F_(a[4])*.66+C*.34),(F_(a[4])*.4+C*.6)],cols[2])
JZ=lambda z:.9*math.sin(z*.61)+.6*math.sin(z*1.73+1)+.35*math.sin(z*4.1)
def lip(z,bite=0.): return EDGE+JZ(z)+(2.6*bite*math.exp(-((z-.8)/3.)**2))
def cliff(p,pr,bite=0.,near=16.,sea=True):
    """the end of the headland, seen from out over the water: turf on top, soil under it, a rock wall going down"""
    Z=np.linspace(-95,near,90);T=[pr([lip(z,bite),0,z])[:2] for z in Z];q=lambda y,dx=0.:[pr([lip(z,bite)+dx+.25*math.sin(z*2.3+y),y+.35*math.sin(z*1.9+y),z])[:2] for z in Z]
    top=T+[pr([120,0,near])[:2],pr([120,0,-95])[:2]];p.poly(top,(122,144,98))
    band=[pr([lip(z,bite)+2.2+1.1*math.sin(z*.8),0,z])[:2] for z in Z];p.poly(T+band[::-1],(138,160,110))
    a,b,c,d,e=T,q(-.9,.1),q(-2.4,.5),q(-14,2.2),q(-60,4);p.poly(c+e[::-1],(178,170,152));p.poly(d+e[::-1],(148,140,130));p.poly(b+c[::-1],(104,86,72));p.poly(a+b[::-1],(80,100,66))
    R=random.Random(4)
    for i in range(40):  # cracks and shaded faces
        z=-90+(near+90)*R.random()**.6;w=R.uniform(.6,2.6);y=-R.uniform(2.6,9);h=R.uniform(4,20);Q=[pr([lip(z,bite)+.5,y,z])[:2],pr([lip(z+w,bite)+.5,y-R.uniform(-.6,1.5),z+w])[:2],pr([lip(z+w*.6)+1.5,y-h,z+w*.6])[:2],pr([lip(z+w*.2)+1.5,y-h*.8,z+w*.1])[:2]];p.poly(Q,(132,118,110) if i%3 else (98,88,92))
    for i in range(70):
        z=-60+(near+60)*R.random()**.5;x=lip(z,bite)+R.uniform(-.1,.3);P0=pr([x,0,z])[:2];h=R.uniform(.3,.85);u=UN(pr,[x,0,z]);p.poly([P0+[-u*.09,2],P0+[u*R.uniform(-.35,.1),-u*h],P0+[u*.09,2]],(92,128,62) if i%2 else (150,184,102));p.poly([P0+[-u*.1,-2],P0+[u*R.uniform(-.3,.2),u*h*.9],P0+[u*.12,-2]],(60,92,46))
def rocks(p,pr,f,t0,n=22,seed=8,z0=.8):
    """pieces of the edge going down"""
    R=random.Random(seed);
    for i in range(n):
        d=R.uniform(0,5);t=f-t0-d;z=z0+R.gauss(0,2.);r=R.choice((.18,.28,.4,.7,1.))*R.uniform(.7,1.2);vx,vy=-R.uniform(.05,.5),R.uniform(-.1,.45);w=R.uniform(-.25,.25)
        if t<0: continue
        P=[EDGE+1.+vx*t+R.uniform(-.8,.6),.2+vy*t-.075*t*t,z];x,y=pr(P)[:2]
        if y>1300: continue
        fxm._clod(p,x,y,r*UN(pr,P),w*t+i,seed+i,cap=r>.5)
def zoomlines(p,x,y,f,n=60,r0=330,col=(255,255,255),al=.8):
    R=random.Random(int(f)*3+1)
    for i in range(n):
        a=R.uniform(0,6.283);r=r0*R.uniform(.9,2.6);l=R.uniform(260,1100);w=R.uniform(.002,.010);c=col if i%4 else (60,84,120);p.poly([(x+math.cos(a)*r,y+math.sin(a)*r),(x+math.cos(a-w)*(r+l),y+math.sin(a-w)*(r+l)),(x+math.cos(a+w)*(r+l),y+math.sin(a+w)*(r+l))],c,al)
def eyepr(sh,m):  # let slab know which side the lens is on
    pass
hj=lambda n,j,i=0:(lambda m,t:m[i].joint(t,j))
v3=lambda *a:np.array(a,float)
A1=dict(dmg=1,power=1.,eyes=1.)
# ---------------------------------------------------------------- shots
def fx_out(p,f,pr,m):
    standin(p,f,pr,m,f>=4,0)
    h,t=blade(m[1],f,'Left');
    if 4<=f<11:
        a=pr(h)[:2];b=pr(t)[:2];u=UN(pr,h);k=f-4
        if k<3: star(p,*(a+(b-a)*(.15+.3*k)),u*(2.6-.7*k),int(f)*3+1,(255,255,250),9,.3)
        q=min(1.05,k/5.);g=a+(b-a)*q;d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);p.poly([g-d*u*1.1,g+n*u*.12,g+d*u*.35,g-n*u*.12],(255,255,255));star(p,*g,u*(1.1 if k<5 else 2.2*(1-(k-5)/3)),int(f)+40,(255,255,255),4,.12)
        fxm.sparks(p,*a,u*.8,k,4,math.degrees(math.atan2(d[1],d[0])),40,18)
SH['3_out']=Shot(n=13,mk=drawn_,only='B',hits=(4,),eye=lambda m,f:m[1].joint(4,'LeftHand')+[-3.6,-2.4,10.6-.06*f],look=lambda m,f:m[1].joint(4,'LeftHand')+[-1.3,-.1,0],fov=44,roll=-9,bg='g_coast',g=.8,x0=2500,shadow=0,rise=0,
    state=lambda f:dict(B=on(f>=4,f>=4,eyes=1.,power=1.)),cam2=lambda f:(*shake(f,4,.012,6),1.+.004*f),fx=fx_out)
def fx_eyes(p,f,pr,m):
    if f>=2.2:
        for e in('eyeL','eyeR'):
            x,y=pr(pr.spot['B'][e])[:2];u=UN(pr,pr.spot['B'][e]);k=1-(f-2.2)/1.1
            if k>0: p.poly([(x-u*1.1*k,y),(x,y-u*.04),(x+u*1.1*k,y),(x,y+u*.04)],(255,220,214))
SH['3_eyes']=Shot(n=9,t0=1,slow=[(0,0),(3,.3),(6,1.6),(9,2.2)],os=1.5,mk=glare,only='B',eye=lambda m,f:m[1].joint(6,'Head')+[-15,-.9,7.5],look=lambda m,f:m[1].joint(6,'Head')*.4+hx(m,1,f)*.6+[-.1,.55,0],fov=11.5,roll=5,bg='g_coast',g=1.1,x0=3400,shadow=0,rise=0,
    state=lambda f:dict(B=on(1,1,eyes=.6 if f<2.2 else 1.5)),cam2=lambda f:(10-2.5*f,0,1.+.012*f),fx=fx_eyes)
def un_rush(p,f,pr,m):
    c=pr(m[1].joint(f,'Spine1'))[:2];zoomlines(p,c[0],c[1],f)
    for k in('thrustL','thrustR'):
        if k in Bb.K.pts: P=Bb.spot(k)
        else: P=m[1].joint(f,'Spine1')+[1.6,.4,(1. if k[-1]=='L' else -1.)]
        x,y=pr(P)[:2];d=pr(P+[3,-1.2,0])[:2]-[x,y];fxm.thruster(p,x,y,UN(pr,P)*1.35,math.degrees(math.atan2(d[1],d[0]))+(-20 if k[-1]=='L' else 20),1.25,f,'orange')
SH['3_dash']=Shot(n=9,mk=rush,only='B',hits=(0,2,4,6,8),os=1.45,eye=lambda m,f:v3(-15,4.6,5.),look=lambda m,f:m[1].joint(f,'Spine')*[1,.8,.7]+[0,1.2,.8],fov=48,roll=lambda f:-10+1.2*f,bg='g_meadow',g=.72,x0=1200,dash=lambda f:.5,state=lambda f:dict(B=on(1,1,eyes=1.5,power=1.3)),
    cam2=lambda f:(((int(f)%2)*2-1)*6,((int(f)%4)-1.5)*4,1.),under=un_rush,fx=lambda p,f,pr,m:standin(p,f,pr,m))
def fx_combo(p,f,pr,m):
    standin(p,f,pr,m)
    if f<8 or 14<f<24: swish(p,f,pr,m,'Left')
    if 8<f<14: swish(p,f,pr,m,'Right')
    if 24<f<34: swish(p,f,pr,m,'Left',1.8);swish(p,f,pr,m,'Right',1.8)
    hitfx(p,f,pr,None,.72);feet(p,f,pr,m,0,((T1+2,'Right',.8),(T2+2,'Right',1.),(T3+2,'Right',1.3)),.5,3,-.4)
def un_combo(p,f,pr,m):
    gash(p,f,pr,m,0,T3+.5)
def st_combo(f): r=max([0]+[.8*(1-(f-t)/2) for t in(T1,T2,T3,T4) if 0<=f-t<2]);return dict(A=dict(A1,rattle=r,dmg=2 if f>=T4 else 1,power=1.),B=on(1,1,eyes=1.2))
kc=lambda f:sm(lin(f,13,20))
G0=v3(1,0,1)
kin=dict(state=st_combo,under=un_combo,fx=fx_combo)
def jol(n,amp=.018): return lambda f:(lambda t:(*jolt3(t,amp,8),1.+.004*f))(SH[n].tm(f)+SH[n].t0)
# over ARGENT's shoulder: his arm swings through the foreground, CINDER takes it on his forearms facing us
SH['3_combo']=Shot(n=15,t0=1,mk=press,stop=[(T1,1),(T2,2)],os=1.5,rise=.2,eye=lambda m,f:hx(m,1,f,'Hips')*G0+[5.2,4.2,9.2],look=lambda m,f:hx(m,0,f,'Spine1')*.62+hx(m,1,f,'Spine1')*.38+[0,1.7,0],fov=54,roll=lambda f:-9+.6*f,bg='g_coast',g=.8,x0=1500,cam2=jol('3_combo'),**kin)
# from behind CINDER's shoulder: the spin comes round straight at the lens
SH['3_spin']=Shot(n=16,t0=13,mk=press,stop=[(T3,3)],os=1.5,rise=.2,eye=lambda m,f:(hx(m,0,f,'Hips')*.6+hx(m,1,f,'Hips')*.4)*G0+[2.6-.25*(f-13),2.6,12.8],look=lambda m,f:hx(m,1,f,'Spine1')*.5+hx(m,0,f,'Spine1')*.5+[0,1.7,0],fov=56,roll=lambda f:10-.5*(f-13),bg='g_meadow',g=.8,x0=2300,cam2=jol('3_spin',.022),**kin)
def plate_path(m,f):
    t=max(0.,f-T4);P=film.HITS[3][1];return P+v3(-1.5*t,.9+3.4*t-.12*t*t,.5*t+.3),axis(X3,-14+31*t)@axis(Y3,-24+23*t)@axis(Z3,41*t)
def fx_cut(p,f,pr,m):
    standin(p,f,pr,m);swish(p,f,pr,m,'Left',2.2)
    t,P,k=film.HITS[3];x,y=pr(P)[:2];u=UN(pr,P)
    if f>=t:
        a=f-t;fxm.clash(p,x,y,u,a*3.+(1. if a>.15 else 0),41,115,size=.36);fxm.sparks(p,x,y,u*1.7,a*1.6,9,-60,70,50);fxm.plates(p,x,y,u*.55,a*1.2,12,-75,fxm.LAVA,10);Q,R=plate_path(m,f);slab(p,pr,Q,R,.62,hot=1-lin(a,2,7))
SH['3_cut']=Shot(n=24,t0=26,mk=press,slow=[(0,0),(4,4),(5,4.12),(8,4.7),(18,7.2),(24,11.)],os=1.5,rise=.2,hits=(29,30,31),**by(lambda m:m[0].joint(T4,'RightArm'),[-4.6,-4.2,12.2],[1.0,-2.0,0],lambda m,f:v3(.45*(hp(m,0,f)-hp(m,0,T4)),-.12*max(0,f-T4),0)),fov=48,roll=lambda f:9-.9*(f-26),bg='g_coast',g=.8,x0=2600,
    state=st_combo,fx=fx_cut,cam2=lambda f:(*shake(f,4,.022,7),1.+.05*sm(lin(f,4,24))))
def fx_boot(p,f,pr,m):
    standin(p,f,pr,m);hitfx(p,f,pr,190,.8,60);feet(p,f,pr,m,0,((13,'Right',1.3),(14,'Left',1.)),.62,5,-.6)
def pw_boot(p,f,pr,m): gash(p,f,pr,m,0,13)
def ringpost(t,j=0,un=1.):
    def g(img,f,pr,m):
        if not t<=f<t+12: return img
        P=film.HITS[j][1];x,y=pr(P)[:2];return fxm.ringwave(np.asarray(img,np.float32),float(x),float(y),UN(pr,P)*un,float(f-t)*1.4,gy=float(pr(P*[1,0,1])[1]))
    return g
SH['3_boot']=Shot(n=13,t0=4,mk=boot,stop=[(KICK,2)],os=1.5,rise=.2,eye=lambda m,f:film.HITS[0][1]*G0+[-10.5-10*sm(lin(f,8.5,14)),2.4,9.5],look=lambda m,f:film.HITS[0][1]*[1,0,0]+[-.6+.5*(min(0,hp(m,0,f)-hp(m,0,8))),9.8-1.6*sm(lin(f,8,14)),0],fov=56,roll=lambda f:9-15*sm(lin(f,7.5,12)),bg='g_edge',g=.75,x0=700,
    state=lambda f:dict(A=dict(A1,dmg=2,rattle=.9 if 8<=f<10 else 0),B=on(1,1)),under=pw_boot,fx=fx_boot,post=ringpost(8),blur=(0,lambda f:.22 if 9<f<14 else 0),cam2=lambda f:(lambda t:(*jolt3(t,.022,8),1.))(SH['3_boot'].tm(f)+1))
def un_heel(p,f,pr,m): b=sm(lin(f,20,23));cliff(p,pr,b)
def fx_heel(p,f,pr,m):
    rocks(p,pr,f,20.);P=v3(EDGE-.1,0,1.);x,y=pr(P)[:2];fxm.groundburst(p,x,y,UN(pr,P),(f-19.5)*1.2,7,-.7,.36) if f>19.5 else None
SH['3_heel']=Shot(n=14,t0=14.5,mk=boot,only='A',os=1.45,rise=0,eye=lambda m,f:v3(EDGE-9.5,1.9+.05*(f-15),13.5),look=lambda m,f:v3(EDGE+2.2+.8*(1-lin(f,15,20)),1.1,0),fov=42,roll=-7,bg='g_edge',g=.7,x0=1500,skip=('near','front'),
    state=lambda f:dict(A=dict(A1,dmg=2)),under=un_heel,fx=fx_heel,cam2=lambda f:(*shake(f,6,.016,8),1.+.004*f))
def flick(f,k):
    """dying light: k list of (frame, level)"""
    return next(v for t,v in reversed(k) if t<=f)
def pow_dark(f): return flick(f,[(-99,.8),(5,.25),(6,.7),(8,.35),(9,.12),(11,.4),(12,.1),(14,0.)])
def eye_dark(f): return flick(f,[(-99,1.),(6,.4),(7,.9),(9,.2),(12,.6),(13,.0),(15,.35),(16,0.)])
def fx_drop(p,f,pr,m):
    P=pr.spot['A']['core'] if 'A' in pr.spot and 'core' in pr.spot['A'] else m[0].joint(f,'Spine1');x,y=pr(P)[:2];u=UN(pr,P)
    if f>=6: fxm.sparks(p,x,y,u,f-6+1.6,3,-60,60,12)
    S_=m[0].joint(f,'RightArm');sx,sy=pr(S_)[:2];fxm.smoke(p,sx,sy,u*.7,f+80,5,-.5);fxm.embers(p,sx,sy,u,f+30,4)
def un_drop(p,f,pr,m):
    if f>=6.4: P=m[0].joint(7,'RightLeg')*[1,0,1];x,y=pr(P)[:2];fxm.groundburst(p,x,y,UN(pr,P),f-6.4,14,0.,.55)
SH['3_drop']=Shot(n=16,t0=1,mk=dark,only='A',hits=(6,),os=1.4,rise=.2,eye=lambda m,f:v3(EDGE+18,3.4,13.5),look=lambda m,f:hx(m,0,f,'Spine1')*[1,.75,1]+[.2,3.1,0],fov=44,roll=lambda f:5-.3*f,bg='g_edge',g=.85,x0=2300,
    state=lambda f:dict(A=dict(dmg=2,power=pow_dark(f),eyes=eye_dark(f))),under=un_drop,fx=fx_drop,cam2=lambda f:(*shake(f,5,.02,8),1.+.006*f))
def fx_dark(p,f,pr,m):
    standin(p,f,pr,m);S_=m[0].joint(f,'RightArm');x,y=pr(S_)[:2];u=UN(pr,S_);fxm.smoke(p,x,y,u*.5,f+80,5,-.7);C=m[0].joint(f,'Spine')+[1.5,0,1];x,y=pr(C)[:2];fxm.smoke(p,x,y,u*.26,f+80,9,-.9);fxm.embers(p,x,y,u*.8,f+50,4)
def shade(img,f,pr,m):
    """his shadow climbs over the kneeling one"""
    return img
SH['3_dark']=Shot(n=19,t0=36,mk=dark,os=1.3,rise=.25,eye=lambda m,f:v3(EDGE+4.4+.04*(f-30),2.4,14.5),look=lambda m,f:v3(EDGE+13.5,9.,-4.),fov=54,roll=-6,bg='g_coast',g=.7,x0=3300,skip=('front',),state=lambda f:dict(A=dict(dmg=2,power=0.,eyes=0.),B=on(1,1,eyes=1.1)),fx=fx_dark,cam2=lambda f:(0,0,1.+.006*f))
def fx_wake(p,f,pr,m):
    for e in('eyeL','eyeR'):
        x,y=pr(pr.spot['A'][e])[:2];u=UN(pr,pr.spot['A'][e])
        if 6<=f<7.8: k=1-(f-6)/1.8;p.poly([(x-u*2.2*k,y),(x,y-u*.06),(x+u*2.2*k,y),(x,y+u*.06)],(255,236,190))
def po_wake(img,f,pr,m):
    if f<6: return img
    k=max(.35,1.4-(f-6)*.5);P=pr.spot['A']['core'];x,y=pr(P)[:2];img=fxm.glowcore(img,x,min(y,1150),UN(pr,P)*1.7,.8*k);return img
SH['3_wake']=Shot(n=11,t0=3,slow=[(0,0),(3,3),(4,4),(6,4.5),(11,5.1)],mk=judge,only='A',hits=(6,),os=1.5,eye=lambda m,f:m[0].joint(7,'Head')+[11.5,-1.6,5.2],look=lambda m,f:hx(m,0,f)*.6+m[0].joint(7,'Head')*.4+[.2,.3,.1],fov=26,roll=-6,bg='g_edge',g=1.1,x0=2900,shadow=0,rise=0,
    state=lambda f:dict(A=dict(dmg=2,power=0. if f<6 else 1.5,eyes=0. if f<6 else 1.5,rattle=.4 if 6<=f<7 else 0)),fx=fx_wake,post=po_wake,cam2=lambda f:(*shake(f,3,.010,5),1.+.06*sm(lin(f,3,5))+.006*f))
def st_j(f): return dict(A=dict(dmg=2,power=1.5,eyes=1.5,rattle=.5 if CATCH<=f<CATCH+1.5 else 0),B=on(1,1 if f<SNAP else 2,eyes=1.2,rattle=.5 if SNAP<=f<SNAP+1.5 else 0))
def grind(p,f,pr,m):
    """the edge screaming in his fist"""
    if CATCH+1<f<SNAP: P=bpt(m[1],f,'Right',.62);x,y=pr(P)[:2];u=UN(pr,P);[fxm.sparks(p,x,y,u*.9,(f-k*2.3)%7+3,int((f-k*2.3)//7)*5+k,-35-50*k,34,13) for k in range(3)]
def fx_catch(p,f,pr,m): standin(p,f,pr,m);(swish(p,f,pr,m,'Right',2.6) if f<CATCH+.6 else None);hitfx(p,f,pr,95,.62) if f<SNAP else None;grind(p,f,pr,m)
def un_catch(p,f,pr,m):
    if f>=CATCH: P=m[0].joint(f,'RightLeg')*[1,0,1];x,y=pr(P)[:2];fxm.groundburst(p,x,y,UN(pr,P),(f-CATCH)*1.1,21,0.,.5);P=m[0].joint(f,'LeftToeBase')*[1,0,1];x,y=pr(P)[:2];fxm.dustwall(p,x,y,UN(pr,P),f-CATCH,3,1,.6)
SH['3_catch']=Shot(n=18,t0=5,mk=judge,stop=[(CATCH,4)],os=1.4,rise=.2,eye=lambda m,f:m[0].joint(CATCH,'Hips')*G0+[-3.4,3.,11.6-1.*sm(lin(f,10,13))],look=lambda m,f:m[0].joint(CATCH,'Head')*.45+hx(m,1,f)*.55+[.2,-.2+2.2*(1-sm(lin(f,9,12))),0],fov=58,roll=lambda f:-10+16*sm(lin(f,9,12.5)),bg='g_edge',g=.75,x0=2700,state=st_j,under=un_catch,fx=fx_catch,post=ringpost(CATCH),cam2=lambda f:(lambda t:(*jolt3(t,.018,9),1.+.02*sm(lin(t,12,14))))(SH['3_catch'].tm(f)+5))
def fc(m,f): return hx(m,0,f)*.5+hx(m,1,f)*.5
def fx_faces(p,f,pr,m): standin(p,f,pr,m);grind(p,f,pr,m)
SH['3_faces']=Shot(n=12,t0=21,mk=judge,os=1.4,eye=lambda m,f:fc(m,24)+[1.2,-1.8,15.],look=lambda m,f:fc(m,f)*.4+fc(m,24)*.6+[0,-.5,0],fov=33,roll=6,bg='g_edge',g=.95,x0=3100,rise=.2,state=st_j,fx=fx_faces,cam2=lambda f:(((int(f)%2)*2-1)*4,((int(f)%3)-1)*3,1.+.009*f))
def fx_snap(p,f,pr,m):
    standin(p,f,pr,m,1,1 if f<SNAP else 2);grind(p,f,pr,m)
    if f>=SNAP:
        t,P,k=film.HITS[1];x,y=pr(P)[:2];u=UN(pr,P);a=f-SNAP;fl=pr(P*[1,0,1])[1];fxm.clash(p,x,y,u,a,71,60,floor=fl,size=.95);fxm.plates(p,x,y,u*.7,a,33,-55,fxm.STEEL,18,floor=fl);fxm.sparks(p,x,y,u*1.8,a,19,-70,80,50,floor=fl)
        # the end of the blade itself, spinning away over his head
        Q=P+v3(-.35*a,1.2+1.25*a-.055*a*a,.35*a);d=axis(Z3,28*a+10)@axis(Y3,20*a)@v3(1,0,0);n=np.cross(d,[0,0,1.]);n=n/(np.linalg.norm(n)+1e-6)*.42;C=[Q-d*1.7-n,Q-d*1.5+n,Q+d*1.1+n,Q+d*2.1-n*.6,Q+d*.4-n];c=[pr(q)[:2] for q in C];g=np.mean(c,0);p.poly([g+(q-g)*1.0+unit(q-g)*max(3,u*.09) for q in c],(20,16,22));p.poly(c,(240,246,250) if int(a)%4<2 else (170,184,198));p.poly([c[0],c[4],c[3],(c[2]+c[3])/2,(c[0]+c[1])/2],(130,146,164))
def un_snap(p,f,pr,m): feet(p,f,pr,m,1,((SNAP+4,'Right',1.),),.55,31,.4)
SH['3_snap']=Shot(n=20,t0=31,mk=judge,stop=[(SNAP,2)],os=1.45,rise=.2,eye=lambda m,f:film.HITS[1][1]*G0+[7.6+.1*max(0,f-SNAP),3.2,12.4-3.4*sm(lin(f,SNAP+3,SNAP+12))],look=lambda m,f:film.HITS[1][1]+[-.6+.03*max(0,f-SNAP),1.6+1.6*sm(lin(f,SNAP,SNAP+5)),0],fov=58,roll=lambda f:9-15*sm(lin(f,33,37)),bg='g_edge',g=.78,x0=2800,state=st_j,under=un_snap,fx=fx_snap,post=ringpost(SNAP,1),cam2=lambda f:(lambda t:(*jolt3(t,.02,9),1.))(SH['3_snap'].tm(f)+31))
