"""What the two fighters do, shot by shot, built from recorded performances played whole and joined on planted feet."""
from keys import *
REC={}
def rec(n):
    if n not in REC: REC[n]=Bvh(n)
    return REC[n]
import atlas_a,atlas_b;from mech import *
A,Bb=Mech('A',1,atlas_a),Mech('B',2,atlas_b)
def guard(m,d=8,e=30):
    """carry the fists at chin height so the face stays readable"""
    for sd in('Left','Right'): m.lay+=[(sd+'Arm',Z3,lambda t:-m.face*e),(sd+'ForeArm',Z3,lambda t:-m.face*d)]
    m.pc={};return m
def stride(m,f1,k=3.2):
    """shoulders swing against the feet and the hips dip on every step; dies away as he stops at f1"""
    q=lambda t:float(m.joint(t,'LeftToeBase')[0]-m.joint(t,'RightToeBase')[0]);w=lambda t:1-sm(lin(t,f1-4,f1+2));sw=lambda t:m.face*k*q(t)*w(t)
    return Low(Over(m,[('Spine',Y3,lambda t:sw(t)*.5),('Spine1',Y3,lambda t:sw(t)*.5),('Neck',Y3,lambda t:-sw(t)*.8),('Spine1',X3,lambda t:q(t)*w(t)*-.7)]),lambda t:(.24*abs(q(t))-.5)*w(t))
def walkin():
    """they walk at each other across the grass, stop, and drop into their guards"""
    a=Take(A,1,rec('132_44'),[(0,1000),(50,1325)],at=(-36.5,0),ex=.1);ga=guard(Take(A,1,rec('56_05'),[(26,4490),(66,4690)],at=(-9,0)))
    b=Take(Bb,-1,rec('132_20'),[(0,110),(50,335)],at=(37.5,0),ex=.45);gb=guard(Take(Bb,-1,rec('144_20'),[(24,60),(44,145),(80,240)],at=(8,0),mirror=True))
    a=Blend(a,ga,35,43,plant='n');b=Blend(b,gb,30,42,plant='n');a.grips=[(0,.15),(36,.2),(43,1)];b.grips=[(0,.35),(30,.35),(38,1)];a=stride(a,36,1.2);b=stride(b,32,2.6);a=Over(Low(a,curve((37,0),(43.5,.8),(46,4.6),(48,3.6),(50,3.9),(54,3.7)),.3),[('LowerBack',Z3,curve((38,0),(43,-24),(47,-12),(54,-15))),('Neck',Z3,curve((38,0),(43,-6),(47,-30),(54,-26))),('Neck',Y3,curve((38,0),(45,-16),(54,-14)))])
    # the fists come up one after the other and settle in front of his chin
    hd=lambda x,y,z,t,g=a:(lambda f:g.joint_(f)+np.array([x,y+.3*pulse(f,t,1,1,3),z]));a.joint_=lambda f,g=a:Mover.joint(g.p,f,'Head')+np.array([.9*sm(lin(f,38,44)),-.6*sm(lin(f,38,44)),0]);a.aim('f',43.5,hd(3.3,-1.9,-.6,44),4.5,30);a.aim('n',45.5,hd(1.7,-2.9,1.5,46),4.5,30)
    return a,Low(b,curve((33,0),(39,3.),(42.5,1.),(46,1.9),(54,1.5)),-.3)

HITS=[]
def land(att,limb,t,vic,part,off):
    """stand the attacker so his fist or foot arrives on the target by itself at frame t; the limb is only trimmed the last few inches"""
    sd=att.side[limb[-1]];j=sd+('Foot' if limb[0]=='k' else 'Hand');P=vic.joint(t-.6,part)+np.array(off,float);H=att.joint(t,j);move(att,[P[0]-H[0],0,(P[2]-H[2])*.8]);return P
def join(p,q,f0,f1,**k):
    """carry on from wherever the body is"""
    m=(f0+f1)/2;d=p.joint(m,'Hips')-q.joint(m,'Hips');move(q,[d[0],0,d[2]]);return Blend(p,q,f0,f1,place=False,**k)
def reach(att,limb,t,P,t0,p=1.,rise=3,to=None,fall=5):
    """step in (or back) during t0..t so the recorded blow arrives at arm's length, then trim the last inches"""
    j=att.side[limb[-1]]+('Foot' if limb[0]=='k' else 'Hand');d=P-att.joint(t,j);o=Over(att,off=lambda f:(d[0]*p*sm(lin(f,t0,t-.5)),0,d[2]*.8*sm(lin(f,t0,t-.5))));o.aim(limb,t,P if to is None else to,rise,1.5 if to else 1.,min(fall,3.2));return o
def drive(t,vic,part,off,k=.75,n=2.2):
    """the fist does not stop at the skin: it stays on him and pushes through while he starts to go"""
    off=np.array(off,float);h0=vic.joint(t,part);return lambda f:h0+off+k*(vic.joint(min(max(f,t),t+n),part)-h0)
def shove(m,t,d,n=9,up=0,un=6):
    """thrown by a blow: fast at first, dying away; up lifts the feet off the grass"""
    d=d*1.6 if abs(d)<6 else d
    return Over(m,off=lambda f:(d*(1-(1-lin(f,t,t+n))**2.4),up*math.sin(math.pi*lin(f,t,t+un)),0))
def trade():
    """right, left, a hook to the ribs, a big right that misses over a duck, an uppercut from the floor, a kick in the chest"""
    HITS.clear();g=rec;hit=lambda t,P,k:HITS.append((t,P,k))
    b=guard(Take(Bb,-1,g('144_20'),[(-12,96),(14,226)],mirror=True,face_at=160,turn=-34),6,56);b.lay+=[('LowerBack',Z3,curve((-4,18),(1,24),(5,4),(8,10))),('LeftArm',Y3,lambda q:-22)]
    a=Take(A,1,g('14_01'),[(-8,2262),(0,2288),(4,2302),(7,2314),(9,2320),(14,2360),(18,2387),(20,2393),(27,2424)],face_at=(2314,'RightHand'),go=lambda t:-8*(1-sm(lin(t,-10,6))));a.lay+=[('LowerBack',Z3,curve((-4,-26),(0,-20),(5,-6),(8,-10),(13,0))),('Spine',Y3,curve((-4,-20),(2,-34),(4,-30),(6.2,4),(8,16),(12,0))),('LowerBack',Y3,curve((-4,-14),(1,-16),(3.4,16),(7,14),(12,0))),('Spine1',X3,curve((-4,0),(1.5,14),(5,-6),(8,-10),(12,0))),('Neck',Z3,curve((-4,12),(1,16),(4,8),(6.5,0))),('Neck',Y3,curve((-4,2),(3,4),(6.5,0)))]
    o=(-1.45,-1.5,.7);P=land(a,'n',7,b,'Head',o)
    b1=Take(Bb,-1,g('76_11'),[(7,88),(12,118),(18,150),(34,205)],mirror=True,face_at=130,turn=-45);b=Over(shove(join(b,b1,6.5,9,plant='f',arms=.4),7,3.6),struck(7,1,'face',.85,-8)+[('LowerBack',Z3,curve((7,0),(8.4,-26),(12,-18),(18,0))),('LeftArm',Z3,curve((8,0),(9.5,34),(13,20),(18,0)))]);fist=drive(7,b,'Head',o,.3,1.2);b=Low(b,curve((-4,.3),(1.5,1.6),(5,1.),(9,0)),0);P=fist(7);hit(7,P+[.7,.5,.4],1.);a=through(reach(Low(a,curve((-6,.6),(-2.2,.6),(-.4,4.3),(2,3.6),(5,.2),(7,.5),(12,0)),.2),'n',7,P,3,rise=4.5,to=fist),7,2.2)
    o=HO;b=Over(shove(b,18,2.),struck(18,1,'face',.75,30));fist0=drive(18,b,'Head',o,.3,1.2);fist=lambda f,q=fist0:q(f)+np.array(HK)*min(max(f-18,0),3);P=fist(18);hit(18,P+[.7,.5,.4],1.);a=reach(Over(a,[('LowerBack',Y3,curve((9,0),(13.2,20),(15.4,-14),(18,-16),(22,0))),('Spine',Y3,curve((9,0),(14.6,30),(17.6,-10),(19.5,-20),(23,0))),('Spine1',X3,curve((9,0),(14,-14),(17.5,8),(20,10),(23,0)))]),'f',18,P,10,to=fist);a.aim('n',17.5,lambda f,g=a:g.p.joint(f,'Spine1')+np.array([.6,.3,1.9]),4,4.,4)
    a2=Take(A,1,g('15_13'),[(22,1160),(28,1204),(31,1226),(33,1241),(35,1249),(42,1275)],face_at=(1241,'RightHand'));a2.lay+=[('LowerBack',Y3,curve((25,0),(28.6,-30),(31,14),(33,30),(36,34),(42,0))),('Spine1',Y3,curve((25,0),(30,-26),(32.6,8),(35,20),(41,0))),('Spine',X3,curve((25,0),(29.4,20),(33,12),(37,-6),(41,0))),('Neck',Y3,curve((25,0),(28,-26),(31.4,-28),(34,-8),(37,0)))]
    o=(-1.9,.3,1.);P=land(a2,'n',33,b,'LowerBack',o);b=Over(shove(b,33,2.2),struck(32.4,1,'body',1.15));fist=drive(33,b,'LowerBack',o,.9);P=fist(33);hit(33,P+[.7,.3,.4],1.2);a=reach(Blend(a,a2,21,27,plant='f',place=False),'n',33,P,29,to=fist)
    # he sees the next one coming, drops under it and comes up through the chin
    b2=Take(Bb,-1,g('17_10'),[(36,2098),(43.5,2106),(46,2126),(47.8,2139),(50,2149),(53,2160),(55,2170),(68,2235)],mirror=True,face_at=(2168,'LeftHand'));b=join(b,b2,34,40,plant='n')
    a3=Take(A,1,g('14_01'),[(38,2806),(43,2836),(46,2854),(48,2864),(54,2882)],face_at=(2856,'RightHand'));a3.lay+=[('LowerBack',Y3,curve((39,0),(43,-38),(46.5,34),(48.5,46),(52,0))),('Spine1',Y3,curve((39,0),(43.4,-26),(46.8,26),(49,34),(52,0))),('LowerBack',Z3,curve((38,0),(42.5,-30),(46,-34),(48.5,-62),(50,-46),(52,-8)))];h=b.joint(46,'Head');q=a3.joint(46,'RightHand');move(a3,[h[0]-1.3-q[0],0,h[2]-q[2]]);a=Blend(a,a3,35.5,43.5,plant='f',place=False,arms=.5)
    o=(.9,-.95,.9);a=Over(Low(a,curve((38,0),(42.5,3.),(45.8,1.),(48.5,3.2),(52,.8),(55,0)),.35))
    a.aim('f',42.,lambda f,g=a:g.p.joint(f,'Head')+np.array([3.3,-3.1,-.9]),1.1,.9,3.)  # guard hand in front of his chin, not through it
    a4=guard(Take(A,1,g('76_11'),[(48,84),(53,90),(62,128),(70,148),(80,176)],face_at=130,turn=-45),0,0);a4.lay+=[('LowerBack',X3,curve((56,0),(60,16),(64,-14),(68,0))),('Neck',X3,curve((57,0),(61,-18),(65,16),(69,0))),('Neck',Y3,curve((52,0),(53,NK),(57,NK*.8),(62,0))),('RightArm',Z3,curve((49,0),(53.6,-40),(57.4,-66),(59,-58),(63,0))),('LeftArm',Z3,curve((49,0),(52,-40),(57,-30),(62,0))),('LowerBack',Z3,curve((56,0),(59,24),(63,26),(67,2),(71,-16),(73,-18))),('Neck',Z3,curve((55,0),(58,-34),(61,-26),(64,10),(67,-18),(71,-6),(73,0)))]+[(q+'ForeArm',Z3,curve((62,0),(69,66),(74,60))) for q in('Left','Right')]+[(q+'Arm',Z3,curve((62,0),(69,34),(74,30))) for q in('Left','Right')];a=Over(shove(join(a,a4,49.5,53,plant='f'),53,-8.5,16,1.6,7),struck(53,-1,'chin',.42)+[('LowerBack',Y3,curve((49.5,0),(52.6,-34),(57,-30),(65,0))),('Spine1',Y3,curve((49.5,0),(52.8,-26),(57,-20),(64,0)))]);fist=drive(53,a,'Head',o,.35,1.5);up=lambda f,q=fist:q(f)+np.array([1.5*min(max(f-53,0),3),3.9*min(max(f-53.55,0),2.4),0]);P=fist(53);hit(53,P+[-.1,.8,.4],1.4);b=Over(b,[('LowerBack',Z3,curve((48,0),(50,14),(53,-10),(56,-16),(62,0)))],off=lambda f:(-4.4*sm(lin(f,48.5,53))+2.6*sm(lin(f,58,66)),0,0));b=reach(Low(b,curve((42,0),(45.6,3.9),(48.6,3.9),(53,-.6),(56,-.7),(62,0)),-.15),'n',53,P,46,p=.35,rise=3.2,to=up,fall=9)
    # and boots him across the grass
    b3=Take(Bb,-1,g('135_04'),[(60,322),(66,344),(70,358),(73,371),(75,377),(78,386),(90,440)],mirror=True,face_at=(375,'LeftFoot'))
    o=(1.7,-.6,.3);P=land(b3,'kn',74,a,'Spine1',o)
    a=Over(Low(a,curve((60,0),(65,.6),(70,2.4),(74,2.),(77,0)),-.3));hd=lambda x,y,z,g=a:(lambda f:g.p.joint(min(f,74),'Head')+np.array([x,y,z]));a.aim('n',70,hd(1.,.5,1.5),8,5.,3);a.aim('f',69.,hd(1.3,.9,-1.2),7,6.,3);a5=Take(A,1,g('81_12'),[(74,186),(78,194),(83,212),(89,234),(100,262)],face_at=230,plant=False);a=Over(shove(join(a,a5,74,78.5),74,-17,13,2.7,5.4),struck(74,-1,'chest',1.)+[('all',Z3,curve((74.6,0),(76.6,8),(78.4,14),(80.4,5),(83,0)))]+[('RightArm',Z3,curve((77,0),(82,-84),(90,-100))),('RightForeArm',Z3,curve((77,0),(83,16),(90,26))),('LeftArm',Z3,curve((78,0),(84,-30),(92,-38))),('LeftForeArm',Z3,curve((78,0),(84,34),(92,42))),('Spine1',Y3,curve((77,0),(84,-22),(92,-26)))])
    fist0=drive(74,a,'Spine1',o,.25,1.);fist=lambda f,q=fist0:q(f)+np.array([3.*max(f-74.3,0),-2.*max(f-74.3,0),0]);P=fist(74);hit(74,P+[-.6,0,.3],1.5);b=reach(Blend(b,b3,58,66,plant='f',place=False),'kn',74,P,68,to=fist)
    # folded over the kick, heels first, one hand raking the grass until he stops
    a=Over(Low(a,curve((76,0),(78.5,1.4),(81,3.2),(90,3.)),-.1),[('LowerBack',Z3,curve((75.2,0),(76.4,-58),(77,-60),(78.4,-20),(79.6,-6),(81.4,-54),(84,-42),(90,-24))),('Neck',Z3,curve((76.5,0),(79,6),(82,30),(90,24))),('LeftUpLeg',Z3,curve((75.6,0),(77.4,52),(79.6,8),(81,0))),('RightUpLeg',Z3,curve((75.6,0),(77.6,38),(79.8,4),(81,0)))]);a.aim('n',81,lambda f,g=a:g.p.joint(f,'RightFoot')+np.array([3.4,-1.,2.2]),3.5,9,4)
    a=Over(a,off=lambda f:(0,6.5*(1-lin(f,-9,-2.2)**1.7),0) if f<-2.2 else (0,0,0))
    return Steps(a,-8,72),Steps(b,-8,86)
def through(m,t,d,n=3,back=8):
    """after a blow lands the hips and chest carry on behind the fist, then he catches himself"""
    return Over(m,off=lambda f:(d*sm(lin(f,t,t+n))*(1-.6*sm(lin(f,t+n,t+n+back))),0,0))
def heave(m,k=0,p=1.,w=.42):
    """breathing you can see: the ribs lift first, the shoulders follow, the head sinks against them"""
    d=m.face;return Over(m,[('Spine',Z3,lambda t:d*5*p*math.sin(t*w+k)),('Spine1',Z3,lambda t:d*4*p*math.sin(t*w+k-.5)),('Neck',Z3,lambda t:-d*7*p*math.sin(t*w+k-1.1)),('LeftShoulder',X3,lambda t:d*5*p*math.sin(t*w+k-.7)),('RightShoulder',X3,lambda t:-d*5*p*math.sin(t*w+k-.7))],off=lambda t:(0,.10*p*math.sin(t*w+k),0))
def stare():
    """he rolls his weight forward and drops his chin"""
    m=Take(A,1,rec('56_05'),[(0,4590),(24,4680)],face_at=4660);m.lay+=[(q+'Arm',Z3,lambda t:20) for q in('Left','Right')]+[(q+'ForeArm',Z3,lambda t:-20) for q in('Left','Right')];m=heave(m,0,1.3);m.lay+=[('Spine',Z3,curve((0,9),(4,12),(6,-20),(8,-13),(14,-15))),('Neck',Z3,curve((0,13),(4,15),(6,-12),(8,-7),(14,-8))),('LowerBack',Y3,curve((0,-26),(4,-24),(10,6),(14,8))),('Neck',Y3,curve((0,20),(4,18),(10,-5),(14,-6))),('LeftShoulder',X3,curve((0,4),(3,12),(6,-30),(9,-18),(14,-22))),('RightShoulder',X3,curve((0,-4),(3.8,-12),(7,30),(10,18),(14,22))),('Spine1',X3,curve((0,-5),(4,-8),(7.5,7),(14,4)))]
    hd=lambda x,y,z:(lambda f:m.joint(f,'Head')+np.array([x,y-5.5*(1-sm(lin(f,3,8)))+.22*pulse(f,8,1,1,3),z]));o=Over(m);o.aim('n',8,hd(2.6,-2.0,3.),30,30);o.aim('f',9,hd(3.,-1.5,-.9),30,30);return o,None
def glare():
    m=Take(Bb,-1,rec('144_20'),[(0,96),(24,170)],mirror=True,face_at=160);m.lay+=[(q+'Arm',Z3,lambda t:46) for q in('Left','Right')];m=heave(m,1.6,.8);m.lay+=[('Spine',Z3,curve((0,-8),(3.4,-12),(5,18),(7,11),(12,14))),('Neck',Y3,curve((0,-12),(6,4),(12,5))),('Neck',Z3,curve((0,-13),(3,-10),(5,17),(8,12),(12,12))),('LeftShoulder',X3,curve((2,8),(5,-22),(8,-16))),('RightShoulder',X3,curve((2,-8),(5,22),(8,16)))];return None,m
def sprint():
    """flat out: chest down, knees driving, arms pumping"""
    m=Over(Take(A,1,rec('09_06'),[(0,38),(18,140)],ex=.4),[('LowerBack',Z3,lambda t:-17),('Spine1',Z3,lambda t:-7),('Neck',Z3,lambda t:20)]);return m,None
def dash():
    """he runs at him and leaps"""
    return Over(Take(A,1,rec('49_04'),[(-2,86),(14,162),(19,188),(24,206)],ex=.25),[('Spine',Z3,lambda t:-10*sm(lin(t,0,10))),('Neck',Z3,curve((11,0),(14,-26),(20,-20)))]),None
def finish(up=1.):
    """the rival walks in to end it; he coils, springs and puts everything into one right hand"""
    HITS.clear();g=rec
    b=Over(Take(Bb,-1,g('17_01'),[(0,3480),(13,3580),(40,3700)],at=(7,0),ex=.45),[('LowerBack',Z3,curve((11,6),(14,8),(18,-14),(24,-10))),('LeftArm',Z3,curve((13,44*(1-up)),(16,-42*up+44*(1-up)),(17.5,-30*up),(19.5,110),(23,45))),('RightArm',Z3,curve((13.5,44*(1-up)),(16.5,-36*up+44*(1-up)),(18,-28*up),(20,10),(23,0))),('LeftForeArm',Z3,curve((13,0),(16,-24*up),(18,-14*up),(20,0))),('RightForeArm',Z3,curve((13.5,0),(16.5,-30*up),(18.5,-16*up),(20.5,0)))])
    a=Take(A,1,g('14_01'),[(-6,2768),(4,2784),(11,2796),(15,2816),(18,2838),(20,2852),(22,2860),(26,2870),(40,2900)],face_at=(2856,'RightHand'),go=lambda t:-15*(1-sm(lin(t,12,20))),plant=False)
    o=(-1.25,-.8,.4);P=land(a,'n',20,b,'Head',o);a=Low(a,curve((4,.6),(8,1.),(12.5,2.8),(15,.4),(17,0)),.1);a=Over(a,[('all',Z3,curve((9,0),(14,-24),(17.5,-20),(20,-10),(30,-4))),('Spine',Z3,curve((0,-6),(10,-22),(15,-8),(17.5,8),(20,-14),(30,-8))),('Spine',Y3,curve((9,0),(16,-30),(20,14),(26,20)))],off=lambda t:(0,1.5*math.sin(math.pi*lin(t,13.5,20.5)),0));
    b1=Take(Bb,-1,g('90_13'),[(20,500),(26,522),(31,543),(40,585)],face_at=480,plant=False);b=Over(shove(join(b,b1,20,24),20.5,26,12,3.2,14),struck(19.6,1,'chin',1.)+[('Neck',Z3,curve((21,0),(24,40),(27,52),(32,40))),('Neck',Y3,curve((20,0),(24,26),(30,20))),('Spine1',Z3,curve((21.4,0),(25,30),(30,34))),('LowerBack',Z3,curve((21.4,0),(25,40),(32,52))),('LeftUpLeg',Z3,curve((21,0),(25,34),(31,62))),('RightUpLeg',Z3,curve((22,0),(27,10),(32,40))),('LeftLeg',Z3,curve((22,0),(27,-50),(32,-30))),('RightLeg',Z3,curve((23,0),(28,-24),(32,-52))),('LeftArm',Z3,curve((22,0),(28,-46),(32,-70))),('RightArm',Z3,curve((23,0),(28,40),(32,64)))]);fist=drive(20,b,'Head',o,.3,1.2);a.aim('n',20,fist,3,2.4,6);a=through(a,20,3.2,4,12);HITS.append((20,fist(20)+[.7,.5,.4],2.2))
    return Steps(a,0,18),b
NK=-65;HO,HK=(-1.1,-.9,1.4),(1.0,-.55,.75);LAND=12;ROLL=float(__import__('os').environ.get('ROLL','-70'))
def rest(t):
    """what a beaten man does on the ground: the leg drops, the arm flops, he drags one breath, tries to lift his head and gives up"""
    return [('RightUpLeg',Z3,curve((t+1,0),(t+6,-25),(t+8,-19),(t+11,-23))),('LeftUpLeg',Z3,curve((t+2,0),(t+8,4))),('RightArm',Z3,curve((t+3,0),(t+8,-40),(t+10,-33),(t+14,-37),(t+18,-24),(t+24,-34))),('Spine1',Z3,curve((t+7,0),(t+12,-7),(t+18,3),(t+26,-6))),('Neck',Z3,curve((t+9,0),(t+16,-20),(t+19,-17),(t+23,6),(t+26,3)))]
def flight():
    """turned over in the air, he comes down flat on his back, bounces, and ploughs to a stop with his arms and legs trailing"""
    L=LAND;b=Take(Bb,-1,rec('90_13'),[(-2,526),(L-5,574),(L,600),(L+3,618),(L+10,650),(L+24,712)],face_at=480,plant=False)
    lim=lambda t0,p:[(q+n,Z3,lambda t,k=k,l=l:pulse(t,t0+l,-k*p,2,9)) for q,n,k,l in(('Left','Arm',44,0),('Right','Arm',36,.6),('Left','ForeArm',30,1.2),('Right','ForeArm',34,1.6),('Left','UpLeg',-30,.4),('Right','UpLeg',-22,1.),('Left','Leg',34,1.4),('Right','Leg',30,2.))]+[('Neck',Z3,lambda t:pulse(t,t0,-26*p,1,8)),('Spine1',Z3,lambda t:pulse(t,t0,-14*p,1,8))]
    air=[('LowerBack',Z3,curve((-2,46),(2,34),(5.5,-34),(L-1.5,8),(L,0))),('Spine1',Z3,curve((-2,18),(2,12),(5.5,-24),(L-1.5,6),(L,0))),('LeftUpLeg',Z3,curve((-2,50),(2,36),(6,-72),(L-1,22),(L,4))),('RightUpLeg',Z3,curve((-2,26),(2,18),(6,-56),(L-1,-6),(L,14))),('LeftLeg',Z3,curve((-2,20),(2,24),(5.5,84),(L-3,6),(L,-8))),('RightLeg',Z3,curve((-2,10),(2,16),(5.5,70),(L-3,20),(L,-14))),('LeftArm',Z3,curve((-2,-50),(4,-84),(9,-40),(L,0))),('RightArm',Z3,curve((-2,44),(4,14),(9,56),(L,0)))]
    o=Over(b,air+lim(L,1.)+lim(L+9,1.1)+[('all',X3,curve((L+2,0),(L+9,ROLL*.45),(L+16,ROLL),(L+19,ROLL*.93))),('LeftArm',Z3,curve((L+1,0),(L+5,-70),(L+9,-20),(L+12,0))),('RightArm',Z3,curve((L+1,0),(L+6,60),(L+10,10),(L+13,0))),('RightUpLeg',Z3,curve((L+1,0),(L+5,42),(L+10,20),(L+14,0))),('LeftUpLeg',Z3,curve((L+1,0),(L+4,-24),(L+8,16),(L+11,0))),('LowerBack',Z3,curve((L+1,0),(L+5,-34),(L+9,6),(L+12,0))),('all',Z3,curve((L,0),(L+3,-10),(L+6,8),(L+9,0),(L+12,3),(L+15,0)))]+rest(L+9),off=lambda t:(0,(2.6*(1-lin(t,-2,L-3))**2)+2.7*math.sin(math.pi*lin(t,L+1,L+9)),0));
    def lean(t): h=o.joint(t,'Hips');n=o.joint(t,'Neck');return math.degrees(math.atan2(n[1]-h[1],n[0]-h[0]))
    T=np.arange(0,L+1);now=np.degrees(np.unwrap(np.radians([lean(t) for t in T])));go=np.interp(T,[0,2,8,L],[now[0],now[0]-26,now[-1]+52,now[-1]])  # one turn that never swings back
    fix=[(float(t),float(g-n)) for t,g,n in zip(T,go,now)];return None,Over(o,[('all',Z3,lambda t:float(np.interp(t,[p[0] for p in fix],[p[1] for p in fix])))])
ROLLS=(9.,18.,23.)
def tumble():
    """the kick carries him the length of the field: folded up, over backwards, off his shoulders, onto his feet, and still going"""
    m=Take(A,1,rec('81_12'),[(0,186),(16,197),(26,212),(36,219),(50,226)],face_at=230,plant=False)
    c=lambda *p:curve(*p)
    lay=[('LowerBack',Z3,c((0,-52),(6,-30),(9,-44),(13,-20),(18,-46),(23,-6),(28,-40),(38,-34),(48,-20))),('Spine1',Z3,c((0,-24),(6,-6),(9,-26),(14,-4),(18,-22),(26,-14),(40,-8))),('Neck',Z3,c((0,-14),(5,18),(9,-34),(14,10),(18,-26),(24,-16),(30,20),(40,26),(47,34))),
        ('LeftUpLeg',Z3,c((0,58),(5,30),(9,64),(13,18),(18,20),(23,34),(28,66),(50,62))),('RightUpLeg',Z3,c((0,38),(5,62),(9,30),(13,44),(18,4),(23,-24),(28,-8),(50,-4))),('LeftLeg',Z3,c((0,-10),(5,-46),(9,-10),(14,-40),(19,0),(23,-20),(28,-62),(50,-58))),('RightLeg',Z3,c((0,-34),(5,-8),(9,-50),(14,-12),(19,0),(23,-20),(28,-72),(50,-76))),('LeftUpLeg',X3,c((20,0),(27,14))),('RightUpLeg',X3,c((20,0),(27,-14))),
        ('LeftArm',Z3,c((0,64),(5,20),(9,86),(14,30),(19,70),(26,64),(34,34),(46,20))),('RightArm',Z3,c((0,40),(5,84),(9,20),(14,76),(19,10),(26,-34),(34,-40))),('LeftArm',X3,c((0,10),(6,46),(12,20),(19,54),(28,34),(38,16))),('RightArm',X3,c((0,-20),(6,-44),(12,-14),(19,-50),(28,-20),(38,-6))),('LeftForeArm',Z3,c((0,20),(9,40),(19,20),(34,34))),('RightForeArm',Z3,c((0,30),(9,10),(19,30),(34,18))),
        ('all',Z3,c((0,24),(5,96),(9,168),(13,240),(18,338),(21.5,384),(26,356),(31,366),(36,360),(60,360))),('all',X3,c((0,0),(9,18),(18,-10),(26,0))),('Spine1',Y3,c((18,0),(28,-24),(40,-26)))]
    m=Over(m,lay,off=lambda t:(-64*(1-(1-lin(t,0,41))**2.1),0,0));g_=Ground(m,None);lo=lambda f:(lambda M,r,_:(m.fk(M,r)[:,1]*m.scale-g_.pad).min())(*m.solve(f));q=lambda x,y,z:(lambda f:m.joint(f,'RightLeg')*[1,0,1]+np.array([x,lo(f)+y,z]))
    o=Over(m);o.aim('kf',28,q(5.4,m.th*m.scale,-2.6),4,30);o.aim('n',30,q(3.4,.5,1.8),5,30);return o,None
def bounce(t):
    if t<9: return 8.*(1-(t/9)**2)
    if t<18: return 4.6*math.sin(math.pi*(t-9)/9)
    if t<23: return 1.3*math.sin(math.pi*(t-18)/5)
    return 0.
def after():
    """he stays standing, and it costs him"""
    m=Take(A,1,rec('137_41'),[(0,330),(60,560)],face_at=400);m=Low(heave(m,-1.1,2.4,.26),curve((0,-.3),(6,-.5),(15,.9),(22,.7),(30,.8)));m.p.lay+=[('Spine',Y3,curve((22,0),(27,16),(34,17))),('LeftShoulder',X3,curve((23,0),(27,-16),(34,-14))),('LowerBack',Z3,curve((0,8),(3.4,13),(6,-40),(8,-54),(10,-50),(14,-26),(20,-7),(27,0))),('Spine',Z3,curve((0,7),(3.4,9),(6,-15),(10,-17),(15,-10),(26,-2))),('Neck',Z3,curve((0,9),(6,11),(15,-16),(20,-14),(27,2),(40,3))),('LeftShoulder',X3,curve((0,7),(6,9),(13,-6),(17,-4),(20,11),(24,-10),(34,-7))),('RightShoulder',X3,curve((0,-7),(6,-9),(13,6),(17,4),(20,-11),(24,10),(34,7)))];m.p.grips=();m.p.p.grips=[(0,1),(9,1),(16,.35),(40,.4)]
    # his leg goes: down on one knee, a hand on the other
    F=m.joint(0,'LeftFoot');N=m.joint(0,'RightFoot');o=Over(Low(m,curve((0,0),(4.5,-.2),(8,4.9),(9.5,4.3),(40,4.4)),.12))
    o.aim('kf',7.5,F+np.array([2.6,0,-.3]),3,40,4);o.aim('kn',8,N+np.array([-3.4,.5,.2]),3.4,40,4);o.aim('f',9,lambda f:(F+np.array([2.4,4.6,-.2]))+np.array([.3,.7,.1]),3,40,4);return o,None

# who gets hit, where it is felt, which way it pushes
DENT={7:(1,'Head',(1,.2,-.2)),18:(1,'Head',(1,.2,-.4)),33:(1,'LowerBack',(1,-.2,0)),53:(0,'Head',(-.4,1,0)),74:(0,'Spine1',(-1,.1,0)),20:(1,'Head',(1,.3,0))}
# hands fall open when a blow lands and close again when he gets hold of himself
LIMP=dict(trade=([(53,1),(54.2,.12),(62,.15),(66,1),(74,1),(75,.1)],[(7,1),(8.2,.3),(13,.35),(18,.9),(19,.2),(26,.35),(33,.9),(34,.15),(40,.25),(44,1)]),finish=(None,[(20,1),(21,.05)]),flight=(None,[(0,.1)]*1+[(1,.1)]),tumble=([(0,.1),(24,.05),(40,.25)],None))
def loosely(mk,hits=None,k=1.):
    def go(*a,**q):
        m=mk(*a,**q);T=list(hits) if hits is not None else [h[0] for h in HITS];o=tuple(None if x is None else Loose(x,T,k) for x in m)
        for t,P,p in HITS:
            if int(t) in DENT and mk.__name__ in('trade','finish'): i,j,w=DENT[int(t)];o[i].dents.append((t,np.array(P,float),j,np.array(w,float),p))
        L=LIMP.get(mk.__name__,(None,None))
        for x,l in zip(o,L):
            if x is not None: x.limp=l
        if mk.__name__=='tumble': o=(Ground(o[0],bounce),None)
        return o
    go.__name__=mk.__name__;return go
walkin,sprint,dash,after=[loosely(q,()) for q in(walkin,sprint,dash,after)];stare,glare=[loosely(q,(),.8) for q in(stare,glare)];trade=loosely(trade,(7,18,33,53,74));finish=loosely(finish);flight=loosely(flight,(LAND,),.8);tumble=loosely(tumble,ROLLS,.8)
