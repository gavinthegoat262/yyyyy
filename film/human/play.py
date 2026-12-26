"""What the two fighters do, shot by shot, built from recorded performances played whole and joined on planted feet."""
from keys import *
REC={}
def rec(n):
    if n not in REC: REC[n]=Bvh(n)
    return REC[n]
A,Bb=Actor('A',1),Actor('B',2)
def guard(m,d=8,e=30):
    """carry the fists at chin height so the face stays readable"""
    for sd in('Left','Right'): m.lay+=[(sd+'Arm',Z3,lambda t:-m.face*e),(sd+'ForeArm',Z3,lambda t:-m.face*d)]
    m.pc={};return m
def walkin():
    """they walk at each other across the grass, stop, and drop into their guards"""
    a=Take(A,1,rec('91_33'),[(0,1652),(50,1902)],at=(-28,0));ga=guard(Take(A,1,rec('56_05'),[(26,4490),(66,4690)],at=(-9,0)))
    b=Take(Bb,-1,rec('17_01'),[(0,3439),(50,3689)],at=(28,0));gb=guard(Take(Bb,-1,rec('144_20'),[(24,60),(44,145),(80,240)],at=(8,0),mirror=True))
    a=Blend(a,ga,34,44,plant='n');b=Blend(b,gb,30,42,plant='n');a.grips=[(0,.15),(36,.2),(43,1)];b.grips=[(0,.35),(30,.35),(38,1)];return a,b

HITS=[]
def land(att,limb,t,vic,part,off):
    """stand the attacker so his fist or foot arrives on the target by itself at frame t; the limb is only trimmed the last few inches"""
    sd=att.side[limb[-1]];j=sd+('Foot' if limb[0]=='k' else 'Hand');P=vic.joint(t-.6,part)+np.array(off,float);H=att.joint(t,j);move(att,[P[0]-H[0],0,(P[2]-H[2])*.8]);return P
def join(p,q,f0,f1,**k):
    """carry on from wherever the body is"""
    m=(f0+f1)/2;d=p.joint(m,'Hips')-q.joint(m,'Hips');move(q,[d[0],0,d[2]]);return Blend(p,q,f0,f1,place=False,**k)
def reach(att,limb,t,P,t0,p=1.):
    """step in (or back) during t0..t so the recorded blow arrives at arm's length, then trim the last inches"""
    j=att.side[limb[-1]]+('Foot' if limb[0]=='k' else 'Hand');d=P-att.joint(t,j);o=Over(att,off=lambda f:(d[0]*p*sm(lin(f,t0,t-.5)),0,d[2]*.8*sm(lin(f,t0,t-.5))));o.aim(limb,t,P,3,1.5,5);return o
def shove(m,t,d,n=9,up=0,un=6):
    """thrown by a blow: fast at first, dying away; up lifts the feet off the grass"""
    return Over(m,off=lambda f:(d*(1-(1-lin(f,t,t+n))**2.4),up*math.sin(math.pi*lin(f,t,t+un)),0))
def trade():
    """right, left, a hook to the ribs, a big right that misses over a duck, an uppercut from the floor, a kick in the chest"""
    HITS.clear();g=rec;hit=lambda t,P,k:HITS.append((t,P,k))
    b=guard(Take(Bb,-1,g('13_18'),[(-10,2),(14,122)],mirror=True,face_at=60),20,42)
    a=Take(A,1,g('14_01'),[(-8,2262),(0,2288),(4,2302),(7,2314),(9,2320),(14,2360),(18,2387),(20,2393),(27,2424)],face_at=(2314,'RightHand'),go=lambda t:-8*(1-sm(lin(t,-10,6))))
    P=land(a,'n',7,b,'Head',(-1.15,.0,.5));hit(7,P,1.);a=reach(a,'n',7,P,3)
    b1=Take(Bb,-1,g('76_11'),[(7,88),(12,118),(18,150),(34,205)],mirror=True,face_at=130);b=Over(shove(join(b,b1,6.5,10,plant='f'),6.5,2.4),struck(6.5,1,'face',.85,-26))
    P=b.joint(17.4,'Head')+np.array([-1.,.0,-.4]);hit(18,P,1.);a=reach(a,'f',18,P,10);b=Over(shove(b,17.5,2.),struck(17.5,1,'face',.75,30))
    a2=Take(A,1,g('15_13'),[(22,1160),(28,1204),(31,1226),(33,1241),(35,1249),(42,1275)],face_at=(1241,'RightHand'))
    P=land(a2,'n',33,b,'LowerBack',(-1.9,.9,1.));hit(33,P,1.2);a=reach(Blend(a,a2,21,27,plant='f',place=False),'n',33,P,29);b=Over(shove(b,32.5,2.2),struck(32.5,1,'body',1.))
    # he sees the next one coming, drops under it and comes up through the chin
    b2=Take(Bb,-1,g('17_10'),[(36,2098),(42,2121),(47,2140),(50,2154),(53,2168),(55,2173),(68,2235)],mirror=True,face_at=(2168,'LeftHand'));b=join(b,b2,34,40,plant='n')
    a3=Take(A,1,g('14_01'),[(38,2806),(43,2836),(46,2854),(48,2864),(54,2882)],face_at=(2856,'RightHand'));h=b.joint(46,'Head');q=a3.joint(46,'RightHand');move(a3,[h[0]-.4-q[0],0,h[2]-q[2]]);a=Blend(a,a3,36,42,plant='f',place=False)
    P=a.joint(52.4,'Head')+np.array([.5,-.35,.2]);hit(53,P,1.4);b=reach(b,'n',53,P,46)
    a4=Take(A,1,g('76_11'),[(53,88),(60,130),(68,172),(80,225)],face_at=130);a=Over(shove(join(a,a4,52.5,57,plant='f'),52.5,-4.5,10,1.6,7),struck(52.5,-1,'chin',1.))
    # and boots him across the grass
    b3=Take(Bb,-1,g('135_04'),[(60,322),(66,344),(70,358),(73,371),(75,377),(78,386),(90,440)],mirror=True,face_at=(375,'LeftFoot'))
    P=land(b3,'kn',74,a,'Spine1',(1.5,-.6,.3));hit(74,P,1.5);b=reach(Blend(b,b3,58,66,plant='f',place=False),'kn',74,P,68)
    a5=Take(A,1,g('81_12'),[(74,176),(78,190),(83,212),(89,234),(100,262)],face_at=230,plant=False);a=Over(shove(join(a,a5,73.5,77),73.5,-15,18,1.6,6),struck(73.5,-1,'chest',1.)+[('RightArm',Z3,curve((77,0),(82,-84),(90,-100))),('RightForeArm',Z3,curve((77,0),(83,16),(90,26))),('LeftArm',Z3,curve((78,0),(84,-30),(92,-38))),('LeftForeArm',Z3,curve((78,0),(84,34),(92,42))),('Spine1',Y3,curve((77,0),(84,-22),(92,-26)))])
    return Steps(a,-8,72),Steps(b,-8,86)
def heave(m,k=0,p=1.,w=.42):
    """breathing you can see: the ribs lift first, the shoulders follow, the head sinks against them"""
    d=m.face;return Over(m,[('Spine',Z3,lambda t:d*5*p*math.sin(t*w+k)),('Spine1',Z3,lambda t:d*4*p*math.sin(t*w+k-.5)),('Neck',Z3,lambda t:-d*7*p*math.sin(t*w+k-1.1)),('LeftShoulder',X3,lambda t:d*5*p*math.sin(t*w+k-.7)),('RightShoulder',X3,lambda t:-d*5*p*math.sin(t*w+k-.7))],off=lambda t:(0,.10*p*math.sin(t*w+k),0))
def stare():
    """he rolls his weight forward and drops his chin"""
    m=Take(A,1,rec('56_05'),[(0,4590),(24,4680)],face_at=4660);m.lay+=[(q+'Arm',Z3,lambda t:-46) for q in('Left','Right')];m=heave(m,0,.8);m.lay+=[('Neck',Z3,curve((0,7),(4,6),(9,-6),(14,-7)))];return m,None
def glare():
    m=Take(Bb,-1,rec('144_20'),[(0,96),(24,170)],mirror=True,face_at=160);m.lay+=[(q+'Arm',Z3,lambda t:46) for q in('Left','Right')];m=heave(m,1.6,.8);m.lay+=[('Neck',Y3,curve((0,-10),(6,3),(12,4))),('Neck',Z3,curve((0,4),(6,-3),(12,-4)))];return None,m
def dash():
    """he runs at him and leaps"""
    return Over(Take(A,1,rec('49_04'),[(-2,86),(14,162),(19,188),(24,206)],ex=.25),[('Spine',Z3,lambda t:-10*sm(lin(t,0,10)))]),None
def finish():
    """the rival walks in to end it; he coils, springs and puts everything into one right hand"""
    HITS.clear();g=rec
    b=Take(Bb,-1,g('17_01'),[(0,3520),(40,3720)],at=(7,0))
    a=Take(A,1,g('14_01'),[(-6,2768),(4,2784),(11,2796),(15,2816),(18,2838),(20,2852),(22,2860),(26,2870),(40,2900)],face_at=(2856,'RightHand'),go=lambda t:-15*(1-sm(lin(t,12,20))),plant=False)
    P=land(a,'n',20,b,'Head',(-1.15,-.1,.4));HITS.append((20,P,2.2));a=Over(a,[('Spine',Z3,curve((0,-6),(11,-16),(16,4),(20,-10),(30,-4)))],off=lambda t:(0,1.5*math.sin(math.pi*lin(t,13.5,20.5)),0));a.aim('n',20,P,3,3,6)
    b1=Take(Bb,-1,g('90_13'),[(20,500),(26,522),(31,543),(40,585)],face_at=480,plant=False);b=Over(shove(join(b,b1,20,24),20.5,26,12,3.2,14),struck(19.6,1,'chin',1.2))
    return Steps(a,0,18),b
LAND=12
def flight():
    """turned over in the air, he comes down flat on his back, bounces, and ploughs to a stop with his arms and legs trailing"""
    L=LAND;b=Take(Bb,-1,rec('90_13'),[(-2,526),(L-5,574),(L,600),(L+3,618),(L+10,650),(L+24,712)],face_at=480,plant=False)
    lim=lambda t0,p:[(q+n,Z3,lambda t,k=k,l=l:pulse(t,t0+l,-k*p,2,9)) for q,n,k,l in(('Left','Arm',44,0),('Right','Arm',36,.6),('Left','ForeArm',30,1.2),('Right','ForeArm',34,1.6),('Left','UpLeg',-30,.4),('Right','UpLeg',-22,1.),('Left','Leg',34,1.4),('Right','Leg',30,2.))]+[('Neck',Z3,lambda t:pulse(t,t0,-26*p,1,8)),('Spine1',Z3,lambda t:pulse(t,t0,-14*p,1,8))]
    o=Over(b,lim(L,1.)+lim(L+9,.6)+[('all',Z3,curve((L,0),(L+3,-10),(L+6,8),(L+9,0),(L+12,3),(L+15,0)))],off=lambda t:(0,(2.6*(1-lin(t,-2,L-3))**2)+2.7*math.sin(math.pi*lin(t,L+1,L+9)),0));return None,o
def after():
    """he stays standing, and it costs him"""
    m=Take(A,1,rec('137_41'),[(0,330),(60,560)],face_at=400);m=heave(m,0,1.9,.40);m.lay+=[('Neck',Z3,curve((0,4),(8,-8),(16,-10),(26,3),(40,4)))];return m,None
