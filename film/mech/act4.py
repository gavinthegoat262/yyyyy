"""ACT 4, the payback: headbutt, two body blows, the wind-up, the punch, the flight over the edge, the sea, and the one left standing."""
from film import *
import os
import film
# ---------------------------------------------------------------- small tools
class Put(Mover):
    """a body thrown about: the whole pose is turned by rot(f) degrees and its hips ride path(f)"""
    aims=()
    def __init__(s,p,rot=None,path=None,yaw=None): s.init(p.a,p.face);s.p,s.rot,s.path,s.yaw=p,rot,path,yaw;s.grips=()
    def grip(s,f): return s.p.grip(f)
    def solve(s,f):
        k=round(f,3)
        if k in s.pc: return s.pc[k]
        M,r,_=s.p.solve(f);R=axis(Z3,s.rot(f)) if s.rot else np.eye(3)
        if s.yaw: R=R@axis(Y3,s.yaw(f))
        M=np.einsum('ij,njk->nik',R,M);s.pc[k]=(M,np.asarray(s.path(f),float)/s.scale if s.path else r,{});return s.pc[k]
un_=lambda pr,P:float(np.linalg.norm((pr(P+np.array([0,1.,0]))-pr(P))[:2]))
at_=lambda pr,P:(lambda P:tuple(float(v) for v in(*pr(P)[:2],un_(pr,P))))(np.asarray(P,float))
def ang_(pr,P,d): P=np.asarray(P,float);q=pr(P+np.asarray(d,float))-pr(P);return math.degrees(math.atan2(q[1],q[0]))
SHOWN={'bladeR_broken'}
def st(ap=lambda f:1.,ae=lambda f:1.,bp=lambda f:.8,be=lambda f:1.,ra=(),rb=(),ag=lambda f:{},land=None):
    """damage 2 on both; plates jump on the frames in ra / rb"""
    j=lambda T,f:max([0.]+[k for t,k in T if t<=f<t+1.6]);ground=lambda f:film.GV.__setitem__((slice(2,4),0),land(f) if land else 400.);return lambda f:ground(f) or dict(A=dict(dmg=2,power=ap(f),eyes=ae(f),rattle=j(ra,f),glow=ag(f)),B=dict(dmg=2,power=bp(f),eyes=be(f),rattle=j(rb,f),shown=SHOWN))
def sh_(f,*T):
    x=y=0
    for t,a,n in T: q=shake(f,t,a,n);x+=q[0];y+=q[1]
    return x,y
smp=lambda *p:(lambda t:sm_i(t,p))
def sm_i(t,p):
    """like curve(), eased between the points"""
    if t<=p[0][0]: return float(p[0][1])
    for a,b in zip(p,p[1:]):
        if t<b[0]: return float(a[1]+(b[1]-a[1])*sm((t-a[0])/(b[0]-a[0])))
    return float(p[-1][1])
# ---------------------------------------------------------------- performances
C0,C1,C2=6,16,25          # brow, right to the belly, left to the ribs
def beat():
    """he drags him in by the wrist, breaks his face on his brow, and hits him twice under the ribs hard enough to lift him"""
    HITS.clear();g=lambda t:np.array([sm_i(t,((-1,6.6),(1,6.4),(4,3.6),(6,3.),(9,4.2),(16,6.),(20,8.))),sm_i(t,((-1,12.),(4,10.6),(6,10.2),(9,10.2),(20,9.5))),-2.6]) # where he holds the wrist
    a=Act(A,1);a.key(-3,hip=(.6,9.6,0),pel=(8,28,0),ch=(14,22,0),hd=(6,24,0),hf=('w',g),hn=('s',(.4,-3.6,2.4)),pf=(-.2,-1,-.5),ff=(4.6,0,-2.6,0),fn=(-3.6,0,2.6,0),yn=48,yf=14)
    a.key(0,hip=(.4,9.4,0),ch=(12,24,0))
    a.key(3.4,hip=(-1.5,8.9,0),pel=(-6,26,0),ch=(-20,34,0),hd=(-26,30,0),hn=('s',(-1.,-3.4,2.8)))
    a.key(C0,ease='snap',x=1.,hip=(1.9,9.7,.1),pel=(20,18,0),ch=(40,10,0),hd=(50,14,0),hn=('s',(-2.6,-2.4,2.4)))
    a.key(8,ease='fast',x=0.,hip=(2.7,9.2,.1),ch=(44,12,0),hd=(52,16,0),hn=('s',(-2.8,-2.6,2.6)))
    a.key(12.4,hip=(-.6,8.,.2),pel=(16,52,0),ch=(26,66,-6),hd=(14,24,0),hn=('s',(-2.6,-4.4,2.6)),hf=('s',(3.6,-1.,-.4)),fn=(-4.6,0,2.8,0))
    a.key(C1,ease='snap',x=1.,hip=(2.6,9.3,.4),pel=(10,8,0),ch=(16,-24,8),hd=(12,14,0),hn=('w',lambda f:bl1(f)),hf=('s',(.6,-2.6,-1.6)),pn=(-.4,-1,.6),fn=(-1.6,.2,2.8,24),ff=(4.6,0,-2.6,0))
    a.key(18,ease='fast',x=.7,hip=(3.6,10.1,.4),ch=(12,-34,8),pel=(8,0,0))
    a.key(21.6,x=0,hip=(5.2,8.2,0),pel=(16,-14,0),ch=(24,-46,8),hd=(16,20,0),hn=('s',(2.2,-1.4,1.6)),hf=('s',(-2.2,-4.4,-2.2)),fn=(3.4,0,2.8,0),ff=(6.2,0,-2.8,0))
    a.key(C2,ease='snap',x=1.,hip=(8.8,9.9,0),pel=(4,38,0),ch=(6,62,-10),hd=(8,24,0),hf=('w',lambda f:bl2(f)),hn=('s',(-.8,-2.4,2.6)),pf=(-.4,-1,-.6),fn=(5.6,.1,3.,18),ff=(10.8,0,-2.8,0))
    a.key(27.4,ease='fast',x=.7,hip=(9.8,10.8,0),ch=(-2,72,-12),pel=(0,44,0),hd=(2,26,0))
    a.key(33,x=0,hip=(10.,9.4,0),ch=(10,40,0),hf=('s',(3,-1,-.4)))
    b=Act(Bb,-1);b.key(-3,hip=(12.8,8.8,0),pel=(4,30,0),ch=(2,22,0),hd=(-2,30,0),hf=('w',g),hn=('s',(1.6,-3.2,2.)),ff=(9.8,0,-2.2,0),fn=(16.2,0,2.,0),yn=40,yf=14)
    b.key(0,hip=(12.7,8.7,0),hd=(0,30,0))
    b.key(3.4,ease='snap',hip=(11.2,8.6,0),pel=(16,22,0),ch=(28,2,0),hd=(-6,24,0),hn=('s',(-.6,-4.8,1.8)),fn=(14.4,.5,2.,20))
    b.key(C0,ease='lin',x=1.,hip=(9.9,8.9,0),pel=(14,24,0),ch=(24,8,0),hd=(2,18,0),hn=('s',(-1.6,-4.4,2.2)),fn=(12.2,.4,2.,26))
    b.key(7.2,ease='fast',x=.6,hip=(10.4,8.9,0),pel=(4,24,0),ch=(-2,16,0),hd=(-52,34,-10),hn=('s',(-2.4,-3.2,2.8)))
    b.key(9.6,ease='fast',x=0.,hip=(11.6,8.5,0),pel=(-10,26,0),ch=(-24,26,0),hd=(-60,40,-12),hn=('s',(-2.8,-1.8,3.)),fn=(15.,0,2.2,0))
    b.key(13.6,hip=(12.8,8.6,0),pel=(-4,28,0),ch=(-12,30,0),hd=(-14,30,-6),hn=('s',(1.6,-2.8,2.4)),hf=('s',(1.4,-4.,-1.)),ff=(11.2,0,-2.2,0),fn=(16.4,0,2.2,0))
    b.key(C1,ease='lin',x=1.,hip=(12.8,8.9,0),pel=(4,28,0),ch=(6,26,0),hd=(6,30,0))
    b.key(17.4,ease='fast',x=.6,hip=(14.8,10.2,0),pel=(28,26,0),ch=(34,24,0),hd=(24,26,0),hn=('s',(3.4,-2.6,3.4)),hf=('s',(4.2,-2.,-1.2)),ff=(12.6,1.6,-2.2,42),fn=(15.2,2.2,2.2,50),kn=(1,-.1,.35),kf=(1,-.1,-.25))
    b.key(20.4,x=0.,hip=(17.2,11.6,0),pel=(30,28,0),ch=(40,26,0),hd=(50,28,0),hn=('s',(2.6,-4.4,2.6)),hf=('s',(3.,-4.8,-1.)),ff=(13.,2.6,-2.2,48),fn=(15.6,2.8,2.2,56))
    b.key(C2,ease='drop',x=1.,hip=(19.2,10.6,0),pel=(20,30,0),ch=(24,32,0),hd=(26,30,0),hn=('s',(.6,-3.6,4.)),ff=(16.8,1.,-2.2,30),fn=(20.,.8,2.2,40))
    b.key(26.4,ease='fast',x=.6,hip=(21.4,12.8,0),pel=(38,36,0),ch=(48,48,-14),hd=(34,40,-10),hn=('s',(3.6,-2.,2.6)),hf=('s',(4.4,-2.4,-.6)),ff=(18.8,3.8,-2.2,62),fn=(21.6,4.4,2.2,66))
    b.key(31,x=0.,hip=(25.4,14.8,0),pel=(50,38,0),ch=(70,46,-14),hd=(84,40,-10),hn=('s',(2.6,-4.8,2.)),hf=('s',(2.6,-5.,-.8)),ff=(22.4,5.,-2.2,70),fn=(25.2,5.6,2.2,74))
    q=lambda T,o:(lambda f:b.joint(max(min(f,T+3),T),'Spine')*.75+b.joint(T,'Spine')*.25+np.array(o))
    bl1=q(C1,(-3.1,-1.,.9));bl2=q(C2,(-3.2,-.8,-.5))
    b.grips=[(6,1),(7.2,.2),(12,.6),(16,.8),(17,.05)];return a,b
CP=20
def big():
    """back foot digs in, the whole body winds up behind one fist, and lets go"""
    HITS.clear();a=Act(A,1)
    a.key(-3,hip=(-6.4,9.6,0),pel=(8,30,0),ch=(16,30,0),hd=(10,16,0),hn=('s',(2.2,-2.6,1.8)),hf=('s',(3.8,-.8,-.4)),pn=(-.5,-.8,.7),ff=(-2.,0,-2.8,0),fn=(-9.6,0,3.,0),yn=66,yf=10)
    a.key(0,hip=(-6.8,9.4,0))
    a.key(3.,hip=(-7.6,8.9,0),fn=(-13.,1.2,3.4,10),pel=(10,40,0),ch=(18,44,0),hn=('s',(.6,-3.2,3.)))
    a.key(4.6,ease='drop',hip=(-8.6,8.,0),fn=(-14.4,0,3.6,0),pel=(8,54,0),ch=(14,62,4),hn=('s',(-1.8,-3.,3.8)))
    a.key(7.,hip=(-7.4,8.8,0),pel=(16,20,0),ch=(26,18,0),hd=(16,30,0),hn=('s',(2.6,-3.4,4.6)),hf=('s',(4.2,-1.,-.4)))
    a.key(9.4,hip=(-8.2,8.4,0),pel=(12,34,0),ch=(18,40,2),hn=('s',(.8,-4.6,4.8)));a.key(11.6,hip=(-9.2,7.5,0),pel=(6,52,0),ch=(8,64,5),hn=('s',(-1.6,-4.2,5.4)),hf=('s',(6.4,-2.2,-.4)));a.key(13.8,hip=(-10.2,6.7,0),pel=(0,70,0),ch=(-4,88,9),hd=(20,34,0),hn=('s',(-3.6,-2.,5.4)));a.key(16.8,ease='fast',hip=(-10.8,6.1,0),pel=(-2,80,0),ch=(-12,106,12),hd=(22,38,0),hn=('s',(-4.6,.6,4.8)),hf=('s',(6.4,-2.6,-.4)))
    a.key(18.2,ease='snap',hip=(-4.6,8.6,0),pel=(14,30,0),ch=(6,56,2),hd=(16,6,0),hn=('s',(-4.6,-1.4,2.8)),hf=('s',(1.6,-1.4,-1.6)),fn=(-12.6,.3,3.4,30))
    a.key(CP,ease='lin',x=1.,hip=(-1.6,9.4,0),pel=(22,-14,0),ch=(26,-34,-6),hd=(20,6,0),hn=('w',lambda f:pn(f)),hf=('s',(-2.8,-1.6,-2.)),pn=(-.5,-.5,.9),fn=(-10.4,.4,3.2,40),ff=(2.6,0,-2.8,0))
    a.key(22.4,ease='fast',x=.8,hip=(2.8,8.9,0),pel=(28,-30,0),ch=(38,-56,-8),hd=(24,0,0),fn=(-7.4,.5,3.,40))
    a.key(28,x=0.,hip=(4.2,8.2,0),pel=(30,-28,0),ch=(44,-50,-6),hd=(20,4,0),hn=('s',(6.,-1.6,.4)),hf=('s',(-3.2,-2.4,-1.6)),fn=(-3.4,0,3.2,0))
    a.key(36,hip=(3.6,8.8,0),pel=(20,0,0),ch=(28,-14,0),hn=('s',(4.4,-2.8,1.)))
    b=Act(Bb,-1);b.key(-3,hip=(12.2,8.,0),pel=(20,30,0),ch=(34,26,0),hd=(44,34,0),hn=('s',(1.4,-5.2,1.4)),hf=('s',(1.2,-5.2,-.8)),ff=(9.6,0,-2.2,0),fn=(14.8,0,2.2,0),yn=40,yf=14)
    b.key(12,hip=(12.4,8.2,0),ch=(22,28,0),hd=(20,30,0)).key(17,hip=(12.6,8.5,0),pel=(10,28,0),ch=(8,24,0),hd=(-4,26,0),hn=('s',(-.8,-4.8,2.2)))
    b.key(CP,ease='lin',x=1.,hip=(12.8,8.8,0),pel=(6,28,0),ch=(2,22,0),hd=(-6,24,0),hn=('s',(-1.6,-3.4,3.4)),hf=('s',(3.,-2.,-1.6)))
    b.key(21.2,ease='fast',x=.5,hip=(15.,9.6,0),pel=(28,26,0),ch=(40,22,0),hd=(40,20,0),hn=('s',(2.6,-1.6,3.6)),hf=('s',(5.2,-.4,-1.)),ff=(12.,1.2,-2.2,30),fn=(14.6,1.6,2.2,40),kn=(1,-.1,.35),kf=(1,-.1,-.25))
    b.key(24,ease='lin',x=0.,hip=(22.5,18.5,-1),pel=(34,26,0),ch=(62,20,0),hd=(76,20,0),hn=('s',(5.6,.6,1.)),hf=('s',(5.4,1.4,-1.)),ff=(15.5,12.,-3.2,80),fn=(16.5,13.6,1.2,90))
    b.key(32,ease='lin',hip=(54.,42.,-9),ff=(46.,37.,-11.2,96),fn=(47.,39.4,-6.8,100))
    pn=lambda f:b.joint(CP,'Spine1')+np.array([-3.5,-.2,.7])+np.array([sm_i(f,((CP,0),(22,3.8),(24,4.4))),0,0])
    b.grips=[(0,.3),(CP,.2),(21,.05)];HITS.append((CP,b.joint(CP,'Spine1')+[-1.8,0,.6],2.2));return a,b
# ------- the thrown body: a handful of limp shapes, turned over and over
def limp(times,turn=0.):
    """shapes: fold (round the blow), star (arms and legs dragged out), curl, arch"""
    H=20.;b=Act(Bb,-1);b.lead={k:0. for k in b.lead};SHP=dict(
        fold=dict(pel=(26,24,0),ch=(52,18,0),hd=(74,18,0),hn=('s',(5.4,-.4,1.2)),hf=('s',(5.2,.8,-1.2)),fn=(-7.8,H-3.6,1.4,96),ff=(-7.,H-5.6,-1.6,80)),
        arch=dict(pel=(-14,30,0),ch=(-38,26,6),hd=(-62,34,8),hn=('s',(-1.6,4.4,2.6)),hf=('s',(1.6,5.,-1.4)),fn=(2.2,H-7.8,1.6,30),ff=(-3.4,H-7.4,-1.8,50)),
        star=dict(pel=(4,34,8),ch=(-8,44,10),hd=(-26,48,8),hn=('s',(1.4,1.6,4.6)),hf=('s',(3.6,3.,-3.4)),fn=(1.8,H-7.6,3.8,30),ff=(-5.6,H-5.6,-2.8,70)),
        curl=dict(pel=(30,26,0),ch=(48,20,0),hd=(58,22,0),hn=('s',(3.4,-3.4,1.4)),hf=('s',(2.2,-4.,-1.4)),fn=(-5.4,H-3.2,1.6,60),ff=(-2.4,H-5.8,-1.6,30)),
        limp=dict(pel=(8,30,0),ch=(18,24,0),hd=(-20,30,0),hn=('s',(3.6,2.6,1.6)),hf=('s',(1.,4.8,-1.6)),fn=(-4.6,H-6.4,1.6,60),ff=(-1.,H-8.,-1.8,40)))
    for i,(t,n) in enumerate(times): b.key(t,ease='io',hip=(0,H,0),kn=(1,-.1,.35),kf=(1,-.1,-.25),pn=(-.3,-1,.5),pf=(-.2,-1,-.5),**SHP[n])
    b.grips=[(0,.05)];return b
SK=12;ED=25          # the skip on the turf, and the frame he crosses the rim
def hurl():
    """back first across the headland, off his shoulders once, and out over the rim"""
    b=limp(((-2,'fold'),(5,'fold'),(9.5,'arch'),(SK,'arch'),(SK+2.4,'curl'),(20,'star'),(27,'arch'),(33,'star'),(42,'limp')))
    rot=smp((-2,146),(5,36),(SK,-74),(SK+3,-176),(20,-290),(ED,-400),(34,-560),(44,-700));x=lambda f:0. if f<ED-1 else 1.25*(f-ED+1)**1.18
    m=Put(b,rot,lambda f:(x(f),20.,-1.1*max(0,f-ED)))
    y=lambda f:2.2+9.5*math.sin(math.pi*lin(f,-7,SK+.8))-2.2*lin(f,2,SK) if f<SK else 8.4*math.sin(math.pi*(f-SK)/13.5) if f<ED+.5 else 8.4*math.sin(math.pi*(ED+.5-SK)/13.5)-.45*(f-ED-.5)-.115*(f-ED-.5)**2
    return None,Loose(Ground(m,lambda f:max(y(f),-300) if f>ED else max(y(f),0)),(SK,),.8)

def drop():
    """the long fall: loose, slowly turning over"""
    b=limp(((-2,'star'),(6,'arch'),(13,'limp'),(20,'star'),(28,'curl')));m=Put(b,smp((-2,40),(26,-170)),lambda f:(sm_i(f,((0,8.),(24,15.))),2.-.3*f,0.));return None,Loose(m,(),.8)
TOP=150.;HITF=8
def plunge():
    """far away: a small figure drops the last of the way beside the cliff; the winner stands on top"""
    b=limp(((-2,'star'),(8,'arch')));m=Put(b,smp((-2,-60),(9,-150)),lambda f:(-14.+1.1*f,(TOP*.62)*(1-(max(f,0)/HITF)**1.25)-2*f/HITF if f<=HITF else -80.,0.))
    a,_=stand();return Put(a,None,lambda f:(-62.,TOP+9.4,0.)),m
def stand():
    """he has nothing left, and he is still on his feet"""
    a=Act(A,1);a.key(-3,hip=(0,9.3,0),pel=(6,6,0),ch=(20,-4,5),hd=(26,14,0),hn=('s',(.2,-5.4,2.4)),hf=('s',(2.6,-5.,-1.4)),pn=(-.7,-.5,.6),pf=(-.6,-.5,-.6),ff=(3.2,0,-3.,0),fn=(-2.8,0,3.4,0),yn=40,yf=-6)
    a.key(10,hip=(-.2,9.1,.3),ch=(30,-2,7)).key(22,hip=(.1,10.,.1),ch=(0,-9,3),hd=(-6,14,0)).key(34,hip=(0,9.9,.2),ch=(2,-4,4),hd=(0,64,0)).key(60,ch=(1,-6,3),hd=(0,70,0))
    return heave(a,0,2.4,.34),None
def turnround():
    """the battered head comes round to us, last of all the eyes"""
    a=Act(A,1);a.key(-4,hip=(0,9.4,0),pel=(8,24,0),ch=(20,26,3),hd=(30,8,0),hn=('s',(.8,-5.8,1.)),hf=('s',(1.4,-5.4,-1.)),pn=(-.7,-.6,.4),pf=(-.6,-.6,-.4),ff=(2.8,0,-3.,0),fn=(-2.8,0,3.,0),yn=58,yf=8)
    a.key(3,hd=(32,6,0)).key(11,ease='io',hd=(17,56,-5),ch=(17,34,2)).key(15,hd=(15,59,-4)).key(40,hd=(14,58,-4),ch=(16,34,2));return heave(a,.6,.9,.26),None
# ---------------------------------------------------------------- the cliff and the sea
_layers,_back=film.layers,film.backdrop;LAST={}
def layers4(n):
    """a4_edge: open sea with a meadow in front of it that can be cut off anywhere"""
    if n!='a4_edge': return _layers(n)
    if n not in film.LAY:
        hz,L=_layers('g_sea');h2,G=_layers('g_coast');G=[q for q in G if q[0]=='near'][0];im=G[2];d=int(round(hz*L[0][2].shape[0]-h2*tall('near',im)))
        im=np.pad(im,((d,0),(0,0),(0,0))) if d>0 else im[-d:];film.LAY[n]=(hz,[q for q in L if q[0] in('sky','far')]+[('near',G[1],im)])
        if hz*tall('near',im)-hz*L[0][2].shape[0]: hh=int(round(L[0][2].shape[0]))+600;film.LAY[n][1][-1]=('near',G[1],np.pad(im,((0,max(0,hh-len(im))),(0,0),(0,0)),mode='edge')[:hh])
    return film.LAY[n]
def back4(*a,**k): LAST['a']=(a,k);return _back(*a,**k)
_air=film.air
def air4(img,un): LAST['un']=un;return _air(img,un)
film.layers,film.backdrop,film.air=layers4,back4,air4
def picture(p,img,clip=None,x=0,y=0,s=1.):
    """put a painted picture (BGR or BGRA) on the canvas, inside an outline"""
    q=np.clip(img,0,255).astype(np.uint8);q=cv2.cvtColor(q,cv2.COLOR_BGR2RGBA if q.shape[2]==3 else cv2.COLOR_BGRA2RGBA);i=skia.Image.fromarray(np.ascontiguousarray(q),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType) if hasattr(skia,'kUnpremul_AlphaType') else skia.Image.fromarray(np.ascontiguousarray(q));p.c.save()
    if clip is not None: t=skia.Path();t.addPoly([skia.Point(float(u),float(v)) for u,v in clip],True);p.c.clipPath(t,True)
    p.c.translate(float(x),float(y));p.c.scale(float(s),float(s));p.c.drawImage(i,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));p.c.restore()
def sea(): a,k=LAST['a'];return _air(_back(*a[:6],('near','front'),*a[7:],**k),LAST['un'])
tone=lambda c:tuple(int(v) for v in np.clip((np.mean(c)+(np.array(c,float)-np.mean(c))*.80)*.91+np.array([204,216,222.])*.09,0,255))
ROCK=tuple(map(tone,((220,211,183),(195,186,162),(142,136,144),(104,98,112))));GRASS=tuple(map(tone,((150,184,92),(112,150,72),(74,112,60))))
def rockface(w,h,seed,turf=True,foot=True):
    """a tall painted cliff, light planes and shadow planes, cracks and ledges; its right side is the broken outline"""
    s_=skia.Surface(w,h);p=Pen.__new__(Pen);p.w,p.h,p.sf,p.c=w,h,s_,s_.getCanvas();R=random.Random(seed);n=int(h/110);ed=[]
    x=w*.86;y=0.;ed=[(x,0.)]
    while y<h:
        d=R.uniform(.02,.085)*h;ed.append((x+R.uniform(-.012,.012)*w,y+d*.55));y+=d;x+=R.uniform(.004,.03)*w*(1 if x<w*.80 or (x<w*.90 and R.random()<.45) else -1);ed+=[(x-R.uniform(-.004,.012)*w,y),(x+R.uniform(.0,.012)*w,y+h*.008)];y+=h*.008
    ed[-1]=(ed[-1][0],h+5)
    out=[(-5,-5)]+[(a,b-5) for a,b in ed]+[(-5,h+5)];p.poly(out,ROCK[0]);t=skia.Path();t.addPoly([skia.Point(float(a),float(b)) for a,b in out],True);p.c.clipPath(t,True)
    sw=min(w*.2,h*.13);k=[(a-sw*(1+.35*math.sin(i*.8)+.2*math.sin(i*2.1)),b) for i,(a,b) in enumerate(ed)];p.poly(k+ed[::-1]+[(w,0)],ROCK[2])                       # the side turned from the sun
    for j in range(int(h/190)):                                                                                            # broad planes stepping back
        y=R.uniform(0,h);x=R.uniform(-.05,.62)*w;a=R.uniform(.06,.17)*w;b=R.uniform(120,460);p.poly([(x,y),(x+a*.7,y+b*.08),(x+a,y+b*.45),(x+a*.55,y+b),(x+a*.1,y+b*.7)],ROCK[2],1.)
        p.poly([(x+a*.7,y+b*.08),(x+a*1.5,y+b*.16),(x+a*1.35,y+b*.5),(x+a,y+b*.45)],ROCK[1],1.)
    for j in range(int(w/46)):
        x=R.uniform(-.02,.98)*w;y=R.uniform(-.1,.7)*h;b=R.uniform(.12,.5)*h;o=R.uniform(3,13);p.poly([(x-o*.3,y),(x+o,y+b*.1),(x+o*.7,y+b*.7),(x+o*.1,y+b),(x-o*.6,y+b*.5)],ROCK[1] if j%4 else ROCK[2],.85)   # rain streaks
    for j in range(int(h/75)):                                                                                             # ledges
        y=R.uniform(0,h);x=R.uniform(-.1,.8)*w;a=R.uniform(.08,.34)*w;d=R.uniform(5,13);p.poly([(x,y),(x+a*.4,y-d),(x+a,y-d*.3),(x+a*.8,y+d*.8),(x+a*.3,y+d*.5)],ROCK[1] if j%3 else ROCK[3],.9)
    for j in range(int(h/260)):                                                                                            # cracks
        y=R.uniform(-60,h);x=R.uniform(.02,.8)*w;L=[(x,y)]
        for q in range(5): x+=R.uniform(-.03,.03)*w;y+=R.uniform(40,110);L.append((x,y))
        o=R.uniform(6,14);p.poly([(a-o*math.sin(math.pi*(i+.3)/5.3),b) for i,(a,b) in enumerate(L)]+[(a+o*math.sin(math.pi*(i+.3)/5.3),b) for i,(a,b) in enumerate(L)][::-1],ROCK[3])
    if turf:
        g=h/2400;T=[(w+9,-9)];x=w+9.
        while x>-20:
            q=R.random();a_=R.uniform(20,60)*g*1.6;l=R.uniform(120,230)*g if q<.22 else R.uniform(34,62)*g;T+=[(x,36*g),(x-a_*.45,l),(x-a_*.7,l*.94),(x-a_*1.2,40*g)];x-=a_*(1.3+R.random()*(3 if q<.22 else 1))
        T+=[(-30,40*g),(-30,-9)];p.poly([(a+3*g,b+15*g) for a,b in T],ROCK[3]);p.poly(T,GRASS[1]);p.poly([(-9,-9),(w+9,-9)]+[(w*(1-i/16),(16+R.uniform(0,10))*g) for i in range(17)],GRASS[0])
    if foot: p.poly([(-5,h+5),(-5,h-70)]+[(w*i/12,h-60-R.uniform(-14,24)) for i in range(13)]+[(w+5,h+5)],ROCK[3])
    a=s_.toarray(colorType=skia.kRGBA_8888_ColorType);u=a[...,3:].astype(np.float32)/255;c=np.where(u>0,a[...,:3]/np.maximum(u,1e-3),0);return np.dstack([c[...,2],c[...,1],c[...,0],a[...,3]]).clip(0,255).astype(np.uint8)
WALL={}
def wall(*a):
    if a not in WALL: WALL[a]=rockface(*a)
    return WALL[a]
def jag(z,seed=1): return 1.5*math.sin(z*.31+seed)+1.1*math.sin(z*.83+seed*2)+.6*math.sin(z*1.9+seed*3)
def rim(p,pr,ex,cam,far=-70.,near=30.,k=1.,roll=0.):
    """cut the meadow off along a broken line at x=ex: open sea beyond, and the rock face below when we are past it"""
    zc=cam[2]-8;Z=np.concatenate([np.linspace(min(near,zc),0,26),np.linspace(0,far,22)[1:]]);X=[ex+k*jag(z)*min(1.,.25+(cam[2]-z)/45.) for z in Z];T=[pr(np.array([x,0,z]))[:2] for x,z in zip(X,Z)];q=sea()
    if roll: c=cv2.getRotationMatrix2D((960,540),roll,1.0+abs(roll)*.021);q=cv2.warpAffine(q,c,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    y0=max(T[0][1],1080);E=[]
    for i in range(1,70):
        e=pr(np.array([ex-i*9.,.25*math.sin(i*1.7)+.3*math.sin(i*.6),far-3*math.sin(i*.9)]))[:2]
        if E and e[0]>E[-1][0]: break
        E.append(e)
        if e[0]<-300: break
    picture(p,q,[(T[0][0],y0+900)]+[tuple(t) for t in T]+[tuple(t) for t in E]+[(E[-1][0],-1500),(4000,-1500),(4000,y0+900)])
    p.poly([tuple(t) for t in E]+[(a,b+2.5) for a,b in E][::-1],GRASS[2])
    if cam[0]>ex+.4:                                                                                                        # we see the face from out here
        D=-160.;lo=lambda y,z:max(y,cam[1]-1.45*(cam[2]-z));B=[pr(np.array([x-2.2-1.2*jag(z,4),lo(D,z),z]))[:2] for x,z in zip(X,Z)]
        for i in range(len(Z)-1):
            s=X[i+1]-X[i];p.poly([T[i],T[i+1],B[i+1],B[i]],ROCK[0] if s>.12 else ROCK[1] if s>-.12 else ROCK[2])
        for d in(-9,-17,-31,-52):
            u=[pr(np.array([x-.12+.05*d*.1,lo(d+1.2*math.sin(z*.6+d),z),z]))[:2] for x,z in zip(X,Z)];v=[pr(np.array([x-.12+.05*d*.1,lo(d-.5-.5*math.sin(z*1.1+d),z),z]))[:2] for x,z in zip(X,Z)];p.poly(u+v[::-1],ROCK[3],.7)
    U=[pr(np.array([x+.1,-1.1-.9*abs(math.sin(z*2.1)),z]))[:2] for x,z in zip(X,Z)];p.poly(T+U[::-1],ROCK[3]);U=[pr(np.array([x+.15,-.5-.7*abs(math.sin(z*2.1)),z]))[:2] for x,z in zip(X,Z)];V=[pr(np.array([x-.9,0,z]))[:2] for x,z in zip(X,Z)];p.poly(V+U[::-1],GRASS[2]);p.poly(V+T[::-1],GRASS[0])
# ---------------------------------------------------------------- effects
LAV=fxm.LAVA;STL=fxm.STEEL
def hit(p,pr,P,age,seed,d,size=1.,plates=0,oil=0,own=STL,gy=None):
    """steel on steel: flash and sparks for a moment, chips and oil that keep flying"""
    if age<0: return
    x,y,un=at_(pr,P);a=ang_(pr,P,d);fl=at_(pr,np.array([P[0],0,P[2]]))[1]
    if plates: fxm.plates(p,x,y,un,age,seed,a-22,own,plates,fl,.62*size)
    if oil: fxm.oil(p,x,y,un*.8,age,seed+3,a-30)
    fxm.clash(p,x,y,un,age,seed,a,fl,size*.62)
def trail(p,pr,f,pos,b0,dt=1.,r=1.9,run=None,life=24,seed=0):
    """black smoke that stays behind where the body has been. pos(b): world point at time b; run: the scenery slides this many pixels"""
    G=[];H=[]
    for i in range(int(max(0,(f-b0)//dt))+1):
        b=b0+i*dt;t=f-b
        if not 0<=t<life: continue
        R=random.Random(i*13+seed);x,y,un=at_(pr,pos(b));x-=(run(f)-run(b)) if run else 0;u=t/life
        if x<-400 or x>2300: continue
        w_=.85+.35*math.sin(b*2.1+seed)*math.sin(b*.77+1.3)
        if u>.45 and R.random()<(u-.45)*.9: continue
        q=un*r*(.55+2.6*u**.7)*w_*R.uniform(.8,1.35);y+=un*(R.uniform(-.9,.9)*(.3+1.6*u)-2.2*u);x+=un*R.uniform(-.8,.8)
        G.append([(x+math.cos(a)*q*.6,y+math.sin(a)*q*.5,q*R.uniform(.5,.7),R.uniform(0,6)+t*.05) for a in[R.uniform(0,6.3) for _ in range(4)]]+[(x,y,q*.7,i)])
        H.append([(x+R.uniform(-1,1)*q,y+R.uniform(-.7,.9)*q,q*1.3*((u-.4)/.6)**1.1,i+j) for j in range(3)] if u>.4 else [])
    fxm.mass(p,G,fxm.SMOKE,H)
def boom(p,pr,P,age,seed,size=1.,lean=0.):
    if age>=0: x,y,un=at_(pr,np.asarray(P,float)*[1,0,1]);fxm.groundburst(p,x,y,un,age,seed,lean,size)

# ---------------------------------------------------------------- (a) the brow
def brow(m): a,b=m[0].joint(C0,'Head'),m[1].joint(C0,'Head');return a*.42+b*.58+np.array([0,1.1,1.3])
def fx_head(p,f,pr,m): hit(p,pr,brow(m),(f-C0)*(6 if f<C0+1 else 1)+(5 if f>=C0+1 else 0),3,(1,-.15,0),.8,7,1)
def post_head(img,f,pr,m):
    if f<C0: return img
    x,y,un=at_(pr,brow(m));g=at_(pr,brow(m)*[1,0,1])[1];return fxm.ringwave(img,x,y,un*.8,(f-C0)*2.2+.4,g)
SH['4_head']=Shot(n=12,t0=1,mk=beat,stop=[(C0,4)],hits=(5,7),eye=lambda m,f:np.array([13.6-.9*sm(lin(f,2,6)),9.4,10.4-1.*sm(lin(f,2,6))]),look=lambda m,f:np.array([4.2+1.6*sm(lin(f,3,6)),14.,0]),fov=60,roll=lambda f:9-5*sm(lin(f,5,9)),os=1.4,bg='g_coast',g=.7,x0=900,skip=('front',),
    cam2=lambda f:(*sh_(f,(5,.030,8)),1.+.10*sm(lin(f,4,5))),state=st(ae=lambda f:1.3,rb=((C0,.8),),ra=((C0,.3),)),fx=fx_head,post=post_head)
# ---------------------------------------------------------------- (b) two under the ribs
P1=lambda m:m[0].joint(C1,'RightHand')+np.array([1.5,.3,.7]);P2=lambda m:m[0].joint(C2,'LeftHand')+np.array([1.5,.3,.9])
def fx_body(p,f,pr,m):
    for i,(t,P) in enumerate(((C1,P1(m)),(C2,P2(m)))):
        if f>=t: hit(p,pr,P,(f-t)*(5 if f<t+1 else 1)+(4 if f>=t+1 else 0),11+i*4,(1,.8,0),.95+.2*i,6+3*i,1)
    for t,i in((C1-.5,0),(C2-.5,1)):
        if f>=t: boom(p,pr,m[0].joint(C1 if i==0 else C2,('Left','Left')[i]+'Foot')+[.6,0,1.],(f-t),31+i,.34)
def post_body(img,f,pr,m):
    for t,P in((C1,P1),(C2,P2)):
        if t<=f<t+7: x,y,un=at_(pr,P(m));img=fxm.ringwave(img,x,y,un*(.7 if t==C1 else .95),(f-t)*2.+.4,at_(pr,P(m)*[1,0,1])[1])
    return img
def bodycam(m,f):
    u=sm(lin(f,11,25));A_=math.radians(-44+88*u);c=smooth(lambda q:(m[0].joint(q,'Hips')+m[1].joint(q,'Hips'))/2,f,3);D=15.2+.6*u;return np.array([c[0]+D*math.sin(A_),1.7,D*math.cos(A_)]),np.array([c[0]+.6,10.6+.45*(c[1]-9),0])
SH['4_body']=Shot(n=20,t0=10,mk=beat,stop=[(C1,1),(C2,2)],hits=(C1,C2),eye=lambda m,f:bodycam(m,f)[0],look=lambda m,f:bodycam(m,f)[1],fov=60,roll=lambda f:-9+18*sm(lin(f,12,25)),os=1.6,bg='g_coast',g=.7,x0=1900,skip=('front',),
    cam2=lambda f:(*sh_(f,(C1-10,.022,7),(C2-10,.034,9)),1.),state=st(ap=lambda f:1.1,ae=lambda f:1.2,be=lambda f:.8,rb=((C1,.6),(C2,.9))),fx=fx_body,post=post_body)
# ---------------------------------------------------------------- (c) the wind-up
FIST=lambda m,f:m[0].joint(f,'RightHand')+(m[0].joint(f,'RightHand')-m[0].joint(f,'RightForeArm'))*.28
def flow(img,f,pr,m):
    """the light leaves the core, runs down the arm and gathers in the fist"""
    J=[m[0].joint(f,'Spine1')+[1.1,.5,1.2],m[0].joint(f,'RightArm'),m[0].joint(f,'RightForeArm'),FIST(m,f)];L=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(J,J[1:])])];h=sm(lin(f,5.5,13.5))*L[-1];un=un_(pr,J[-1])
    c=pr.spot['A'].get('core') if 'A' in pr.spot else None;x,y,_=at_(pr,c if c is not None else J[0]);img=fxm.glowcore(img,x,y,un*(1.6+1.1*sm(lin(f,1,6))),.55*sm(lin(f,0,5)))
    for i in range(5):
        d=h-i*.9
        if h<=0 or d<=0: continue
        P=np.array([np.interp(d,L,[q[k] for q in J]) for k in range(3)]);x,y,_=at_(pr,P);img=fxm.glowcore(img,x,y,un*(1.25-.12*i),(.75-.12*i)*(1 if h<L[-1]-.3 else .35))
    k=sm(lin(f,11,16))
    if k>0: x,y,_=at_(pr,pr.spot['A']['fistR']);img=fxm.glowcore(img,x,y,un*(1.7+1.3*k+.25*(int(f)%2)),.95*k)
    return img
def un_wind(p,f,pr,m):
    if f>=4.4: boom(p,pr,m[0].joint(6,'RightToeBase')+[-.6,0,-.6],f-4.4,7,.62,-.5)
def fx_ember(p,f,pr,m): x,y,un=at_(pr,pr.spot['A']['fistR']);f>8 and fxm.embers(p,x,y,un,(f-8)*2.2,5,30,1.5)
def fx_wind(p,f,pr,m):
    if f>=4.4: x,y,un=at_(pr,m[0].joint(6,'RightToeBase')*[1,0,1]+[0,0,1.4]);fxm.dustwall(p,x,y,un,f-4.4,9,-1,.32);fxm.dustwall(p,x,y,un,f-4.4,10,1,.3)
WG=st(ap=lambda f:1.+.5*sm(lin(f,2,12)),ae=lambda f:1.+.5*sm(lin(f,8,14)),ag=lambda f:{8:.7+1.5*sm(lin(f,8,14)),9:1.+.6*sm(lin(f,1,6)),11:.6})
SH['4_plant']=Shot(n=7,t0=1,mk=big,only='A',hits=(5,),eye=lambda m,f:np.array([-19.6+.1*f,1.3,9.6]),look=lambda m,f:np.array([-11.6,6.2,1.]),fov=62,roll=9,os=1.4,bg='g_low',g=.95,x0=900,skip=('front',),cam2=lambda f:(*sh_(f,(4,.030,8)),1.),state=WG,under=un_wind,fx=fx_wind)
SH['4_wind']=Shot(n=12,t0=6,mk=big,only='A',eye=lambda m,f:np.array([-11.4-1.6*lin(f,6,18),6.7,17.6-1.2*lin(f,6,18)]),look=lambda m,f:np.array([-10.6-3.9*sm(lin(f,8,15)),10.6-1.*sm(lin(f,8,15)),4.]),fov=60,roll=lambda f:-5-6*sm(lin(f,6,15)),os=1.4,bg='g_low',g=.95,x0=1900,skip=('front',),
    cam2=lambda f:(9*math.sin(f*2.4)*lin(f,3,11)**2,9*math.cos(f*3.1)*lin(f,3,11)**2,1.+.006*f),state=WG,under=un_wind,fx=fx_ember,post=flow)
# ---------------------------------------------------------------- (d) the punch
PC=lambda m:m[0].joint(CP,'RightHand')+np.array([1.6,0,.8])
def post_punch(img,f,pr,m):
    if f>CP+.02: x,y,_=at_(pr,PC(m));return fxm.impactframe(img,x,y,0 if f<CP+.3 else 2,5)
    x,y,un=at_(pr,pr.spot['A']['fistR']);return fxm.glowcore(img,x,y,un*2.6,.9)
def lines(p,f,pr,m): fxm.speedlines(p,ang_(pr,PC(m),(1,.1,0)),f,.7)
SH['4_punch']=Shot(n=6,t0=18,mk=big,stop=[(CP,4)],neg=(CP,),hits=(19,),eye=lambda m,f:np.array([13.4,6.6,12.6]),look=lambda m,f:np.array([6.6,12.4,0]),fov=64,roll=10,os=1.3,bg='g_low',g=.8,x0=2300,skip=('front',),state=st(ap=lambda f:1.5,ae=lambda f:1.5,rb=((CP,1.),),ag=lambda f:{8:2.2,11:.6}),under=lines,post=post_punch)
def fx_thru(p,f,pr,m):
    P=PC(m);u=f-CP;hit(p,pr,P,u+2,21,(1,.35,0),1.1,9,1)
    x,y,un=at_(pr,P*[1,0,1])
def un_thru(p,f,pr,m):
    trail(p,pr,f,lambda b:m[1].joint(b,'Spine1'),CP+2,.17,1.3,seed=2)
    P=PC(m)*[1,0,1];x,y,un=at_(pr,P);u=f-CP
    fxm.windgrass(p,un,u*1.2,3,x,y);boom(p,pr,P+[2,0,-3],u,41,.8,.45);fxm.dustwall(p,x+un*3,y,un,u,42,1,.8);fxm.dustwall(p,x-un*3,y,un,u,43,-1,.8)
def post_thru(img,f,pr,m):
    x,y,un=at_(pr,PC(m));g=at_(pr,PC(m)*[1,0,1])[1];u=f-CP;img=fxm.ringwave(img,x,y,un*1.9,u*1.5+1,g);img=fxm.ringwave(img,x,y,un*1.2,u*1.4-1.5,g);X,Y,q=at_(pr,pr.spot['A']['fistR']);return fxm.glowcore(img,X,Y,q*2.2,.9*(1-lin(u,1,11)))
SH['4_thru']=Shot(n=10,t0=20.4,mk=big,hits=(21.4,22.4,23.4),eye=lambda m,f:np.array([24.+.5*(f-20),4.2,18.]),look=lambda m,f:np.array([8.+1.25*min(f-20,8),14.+.95*min(f-20,8),0.]),fov=66,roll=lambda f:-13+8*sm(lin(f,20,27)),os=1.35,bg='g_coast',g=.75,x0=3300,skip=('front',),
    cam2=lambda f:(*sh_(f,(0,.040,11)),1.),state=st(ap=lambda f:1.5-.5*lin(f,22,31),ae=lambda f:1.4,rb=((CP,1.),(22,.6)),be=lambda f:.5,ag=lambda f:{8:2.2-1.2*lin(f,22,31)}),under=un_thru,fx=fx_thru,post=post_thru)
# ---------------------------------------------------------------- (e) across the headland and over
FD=lambda f:34-9*sm(lin(f,1,SK-2))+37*sm(lin(f,ED-3,ED+11))
FT=np.arange(0,60,.25);FV=np.array([4.3 if t<ED+1 else 4.3*math.exp(-(t-ED-1)/4.) for t in FT]);FW=np.r_[0,np.cumsum(FV[:-1]*.25)];FU=1080/2/math.tan(math.radians(44/2));FR=np.r_[0,np.cumsum((FV*np.array([FU/FD(t) for t in FT]))[:-1]*.25)]
W_=lambda f:float(np.interp(f,FT,FW));run_=lambda f:float(np.interp(f,FT,FR))          # ground covered: in world units, and in pixels for the painted meadow
flyy=lambda m,f:7.6+.62*(float(smooth(lambda q:m[1].joint(q,'Hips'),f,2)[1])-8.)*(1-sm(lin(f,ED,ED+8))) if m else 7.6
def flycam(m,f):
    k=sm(lin(f,ED+1,ED+13));return np.array([-4.+4*k,1.9+16*k,FD(f)]),np.array([.5+9*k,flyy(m,f)-10.*k,0])
flyroll=lambda f:-8+8*sm(lin(f,SK+3,ED-3))
exf=lambda f:3.+W_(ED)-W_(f)
def un_fly(p,f,pr,m):
    cam=flycam(m,f)[0];strokes(p,f,.8*(1-lin(f,ED-3,ED+2)),pr);X0=lambda b:W_(b)-W_(f)
    if f>=SK-.4:                                                                                                           # the trench he tears
        b=min(f,SK+3.2);R=random.Random(4);n=16;X=np.linspace(X0(SK-.4)-2,X0(b)+3,n);w=[(1.2+.9*math.sin(math.pi*i/(n-1)))*math.sin(math.pi*min(1,(i+.4)/3,(n-i)/2.5)/2)*R.uniform(.75,1.25) for i in range(n)]
        if X[-1]>-60:
            L=lambda a,c:[tuple(pr(np.array([x,0,1.5+q*a]))[:2]) for x,q in zip(X,w)]+[tuple(pr(np.array([x,0,1.5+q*c]))[:2]) for x,q in zip(X,w)][::-1]
            p.poly(L(-1.9,2.1),fxm.SOIL[2]);p.poly(L(-1.3,1.3),fxm.SOIL[1]);p.poly(L(-1.2,-.1),fxm.SOIL[0])
    if exf(f)<50: rim(p,pr,exf(f),cam,roll=flyroll(f),near=cam[2])
    trail(p,pr,f,lambda b:m[1].joint(b,'Spine1')+[X0(b),0,-1.5],0,.2,1.2)
def fx_fly(p,f,pr,m):
    X0=lambda b:W_(b)-W_(f)
    for i,(b,s,l,z) in enumerate(((SK-.2,.8,.55,3.),(SK+1.3,.7,.7,5.),(SK+2.6,.5,.8,2.))):
        if f>=b: x,y,un=at_(pr,np.array([X0(b)+2,0,z]));x>-1400 and fxm.groundburst(p,x,y,un,f-b,51+i,l,s)
    if f>=SK: x,y,un=at_(pr,np.array([X0(SK)+3,1.5,2.]));fxm.sparks(p,x,y,un,(f-SK),8,-40,40,40);fxm.plates(p,x+un*.8*(f-SK),y,un,f-SK,9,-50,STL,9,None,.8)
def post_fly(img,f,pr,m):
    if SK<=f<SK+7: x,y,un=at_(pr,np.array([W_(SK)-W_(f),0,1.]));img=fxm.ringwave(img,x,y,un*.8,(f-SK)*1.6+.5,y)
    return img
SH['4_fly']=Shot(streak=26,n=40,t0=0,mk=hurl,only='B',hits=(SK,),eye=lambda m,f:flycam(m,f)[0],look=lambda m,f:flycam(m,f)[1],fov=44,roll=flyroll,os=1.4,bg='a4_edge',g=.72,x0=0,run=run_,rise=.3,dash=lambda f:.55*(1-lin(f,SK,SK+3)),skip=('front',),
    cam2=lambda f:(*sh_(f,(SK,.034,11)),1.),state=st(bp=lambda f:.5,be=lambda f:.5,rb=((0,.4),(SK,1.),(SK+1.6,.5)),land=lambda f:min(400.,exf(f))),under=un_fly,fx=fx_fly,post=post_fly)
# ---------------------------------------------------------------- (f) the fall and the sea
_CL={}
def cliffside():
    """the painted headland, close to and smeared along the drop"""
    if 0 not in _CL:
        q=cv2.imread(os.environ['PLATES']+'h_g_sea_near.png',-1)[180:1790,560:1560].astype(np.float32);a=q[...,3:]/255;g=q[...,:3].mean(2,keepdims=True);c=(g+(q[...,:3]-g)*.8)*.91+np.array([204,216,222.])*.09
        q=np.dstack([c*a,a*255]);q=cv2.resize(q,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC);q=cv2.blur(q,(1,27));q=cv2.GaussianBlur(q,(0,0),1.1);a=np.maximum(q[...,3:]/255,1e-3);_CL[0]=np.dstack([q[...,:3]/a,q[...,3]])
    return _CL[0]
def un_fall(p,f,pr,m):
    v=lambda t:26*t+3.2*t*t;y=-v(f);q=cliffside();picture(p,q,None,-520-4*f,-130+y);fxm.speedlines(p,-90,f,.18,(236,246,250),(150,190,214))
    trail(p,pr,f,lambda b:m[1].joint(b,'Spine1')+np.array([0,(v(f)-v(b))/un_(pr,np.zeros(3)),0]),-10,.8,1.2,life=18)
def fx_fall(p,f,pr,m):
    R=random.Random(3)
    for i in range(16):
        x,y,un=at_(pr,np.array([R.uniform(-13,26),R.uniform(-22,20),R.uniform(-6,18)]));y+=(R.uniform(-9,3))*f;fxm._clod(p,x,y,un*R.uniform(.25,.95),R.uniform(0,6)+f*R.uniform(-.2,.2),i,i%3==0)
SH['4_fall']=Shot(n=16,t0=0,mk=drop,only='B',eye=lambda m,f:np.array([4.,15.,44.]),look=lambda m,f:np.array([6.,-1.5,0]),fov=40,roll=0,os=1.3,bg='a4_edge',g=.72,x0=1200,skip=('near','front'),shadow=0,state=st(bp=lambda f:.4,be=lambda f:.5),under=un_fall,fx=fx_fall)
SEA_=lambda pr:at_(pr,np.array([-14.+1.1*HITF,0,0]))
def un_sea(p,f,pr,m):
    if f>=HITF: x,y,un=SEA_(pr);R=un*(8+2.9*(f-HITF));[p.poly([(x+math.cos(a)*R*(1+k),y+math.sin(a)*R*.13*(1+k)) for a in np.linspace(0,6.283,70)]+[(x+math.cos(a)*R*(.93+k),y+math.sin(a)*R*.115*(1+k)) for a in np.linspace(6.283,0,70)],(232,244,250),.8*(1-lin(f,HITF+6,HITF+26))) for k in(0,-.28)]
    trail(p,pr,min(f,HITF),lambda b:m[1].joint(b,'Spine1') if b<HITF else np.array([-5.,2,0]),-3,.12,1.2,life=16)
def fx_sea(p,f,pr,m):
    if f<HITF-.5: return
    x,y,un=SEA_(pr);u=(f-HITF+.5);fxm.splash(p,x-un*5,y-un*.8,un*1.5,u*.9-2.5,12);fxm.splash(p,x+un*6,y-un*.5,un*1.4,u*.9-3.5,13);fxm.splash(p,x,y,un*3.2,u*.92,11)
SH['4_sea']=Shot(n=28,t0=0,mk=plunge,only='B',eye=lambda m,f:np.array([-16.,7.,112.]),look=lambda m,f:np.array([-9.,25.-3*sm(lin(f,0,9))+6*sm(lin(f,10,26)),0]),fov=36,roll=lambda f:-4+2*sm(lin(f,8,26)),os=1.25,lw=.62,bg='g_sea',g=.74,x0=430,skip=('front',),shadow=0,cam2=lambda f:(*sh_(f,(HITF,.022,12)),1.+.0014*f),state=st(ap=lambda f:1.4,bp=lambda f:.4),under=un_sea,fx=fx_sea)
# ---------------------------------------------------------------- (g) still standing
def vent(p,f,pr,P,seed,t,ang,k=1.):
    x,y,un=at_(pr,P)
    for b in t:
        if f>=b: fxm.steam(p,x,y,un,f-b,seed+int(b),ang,k)
def un_edge(p,f,pr,m):
    rim(p,pr,6.6,edgecam(m,f)[0],far=-60,near=11,k=.8);x,y=pr(np.array([380.,-24,-230]))[:2]
    x,y,un=at_(pr,np.array([330.,-24,-230]));fxm.splash(p,x,y,un*6,26+f*.55,11)
    a=m[0].joint(f,'Spine1');X,Y,un=at_(pr,a+[-1.6,1.2,-1.2]);fxm.smoke(p,X,Y,un,f+58,3,1.1,2.6,.62);vent(p,f,pr,a+[-1.5,1.,.5],4,(-9,14),-140,1.)
def fx_edge(p,f,pr,m):
    s=m[0].joint(f,'RightArm');X,Y,un=at_(pr,s+[-.4,.6,0]);fxm.smoke(p,X,Y,un,f+40,6,1.2,3.2,.30);pass
    fxm.embers(p,X,Y,un,f+40,6,16,1.6)
def edgecam(m,f): return (lambda u:(np.array([-12.2+3.4*u,12.6+1.6*u,11.2-.6*u]),np.array([4.4-1.2*u,13.6+.9*u,-3.])))(sm(lin(f,1,30)))
SH['4_edge']=Shot(n=24,t0=4,mk=stand,only='A',eye=lambda m,f:edgecam(m,f)[0],look=lambda m,f:edgecam(m,f)[1],fov=60,os=1.2,bg='a4_edge',g=.6,x0=1500,skip=('front',),state=st(ap=lambda f:.75+.2*math.sin(f*.3),ae=lambda f:.8),under=un_edge,fx=fx_edge)
# ---------------------------------------------------------------- (h) and he looks at us
def eyes_(f): return float(np.interp(f,[0,9,10,12,13,15,17,20,24],[.45,.45,.2,.25,.9,1.5,1.5,1.05,1.]))
def un_last(p,f,pr,m): x,y,un=at_(pr,m[0].joint(6,'LeftArm')+[-3,1,-4]);fxm.steam(p,x,y,un,f+3,8,-75,1.0);X,Y,un=at_(pr,m[0].joint(f,'Spine1')+[-3.,1.,-3.]);fxm.smoke(p,X,Y,un,f+70,3,.9,2.6,.55)
def post_last(img,f,pr,m):
    k=float(np.interp(f,[12,14.5,17,24],[0,1,.75,.18]))
    for n in('eyeL','eyeR'):
        if k>0 and n in pr.spot.get('A',{}): x,y,un=at_(pr,pr.spot['A'][n]);img=fxm.glowcore(img,x,y,un*(.5+.55*k),.75*k)
    return img
def fx_last(p,f,pr,m):
    X,Y,un=at_(pr,m[0].joint(f,'Neck')+[-1.2,-.4,1.6]);fxm.steam(p,2010,1090,un*1.,f-2,7,-118,.42);fxm.embers(p,960,1150,un*.5,f+40,4,20,9)
SH['4_last']=Shot(n=32,t0=0,mk=turnround,only='A',eye=lambda m,f:m[0].joint(15,'Head')+np.array([9.5-.02*f,-1.,15.5-.03*f]),look=lambda m,f:m[0].joint(15,'Head')*.7+m[0].joint(f,'Head')*.3+np.array([-.2,.55,0]),fov=21,roll=5,os=1.25,bg='g_low',g=1.,x0=3300,skip=('front',),shadow=0,state=st(ap=lambda f:.8,ae=eyes_),under=un_last,fx=fx_last,post=post_last)
