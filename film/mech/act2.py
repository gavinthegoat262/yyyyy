"""ACT 2: the clash. Fists meet, right-left-body, the duck, the uppercut, the kick, and CINDER ploughs past the camera."""
from film import *
import film
import play
NK,HO,HK,ROLL,ROLLS,LAND=play.NK,(-2.9,-1.2,.7),(1.0,-.55,.75),play.ROLL,play.ROLLS,play.LAND;through=play.through
# ---- performances, carried over from play.py and re-aimed for steel
def trade():
    """right, left, a hook to the ribs, a big right that misses over a duck, an uppercut from the floor, a kick in the chest"""
    HITS.clear();g=rec;hit=lambda t,P,k:HITS.append((t,P,k))
    b=guard(Take(Bb,-1,g('144_20'),[(-12,96),(14,226)],mirror=True,face_at=160,turn=-34),6,56);b.lay+=[('LowerBack',Z3,curve((-4,18),(1,24),(5,4),(8,10))),('LeftArm',Y3,lambda q:-22)]
    a=Take(A,1,g('14_01'),[(-8,2262),(0,2288),(4,2302),(7,2314),(9,2320),(14,2360),(18,2387),(20,2393),(27,2424)],face_at=(2314,'RightHand'),go=lambda t:-8*(1-sm(lin(t,-10,6))));a.lay+=[('LeftArm',Z3,curve((-8,-16),(5,-18),(8,0))),('LeftForeArm',Z3,curve((-8,-20),(5,-20),(8,0))),('LowerBack',Z3,curve((-4,-26),(0,-20),(5,-6),(8,-10),(13,0))),('Spine',Y3,curve((-4,-20),(2,-34),(4,-30),(6.2,4),(8,16),(12,0))),('LowerBack',Y3,curve((-4,-14),(1,-16),(3.4,16),(7,14),(12,0))),('Spine1',X3,curve((-4,0),(1.5,14),(5,-6),(8,-10),(12,0))),('Neck',Z3,curve((-4,12),(1,16),(4,8),(6.5,0))),('Neck',Y3,curve((-4,2),(3,4),(6.5,0)))]
    o=(-2.5,-1.4,.6);P=land(a,'n',7,b,'Head',o)
    b1=Take(Bb,-1,g('76_11'),[(7,88),(12,118),(18,150),(34,205)],mirror=True,face_at=130,turn=-45);b=Over(shove(join(b,b1,6.5,9,plant='f',arms=.4),7,3.6),struck(7,1,'face',.85,-8)+[('LowerBack',Z3,curve((7,0),(8.4,-26),(12,-18),(18,0))),('LeftArm',Z3,curve((8,0),(9.5,34),(13,20),(18,0)))]);fist=drive(7,b,'Head',o,.3,1.2);b=Low(b,curve((-4,.3),(1.5,1.6),(5,1.),(9,0)),0);P=fist(7);hit(7,P+[.7,.5,.4],1.);a=through(reach(Low(a,curve((-6,.6),(-2.2,.6),(-.4,4.3),(2,3.6),(5,.2),(7,.5),(12,0)),.2),'n',7,P,3,rise=4.5,to=fist),7,2.2)
    o=HO;b=Over(shove(b,18,2.),struck(18,1,'face',.75,30));fist0=drive(18,b,'Head',o,.3,1.2);fist=lambda f,q=fist0:q(f)+np.array(HK)*min(max(f-18,0),3);P=fist(18);hit(18,P+[.7,.5,.4],1.);a=reach(Over(a,[('LowerBack',Y3,curve((9,0),(13.2,20),(15.4,-14),(18,-16),(22,0))),('Spine',Y3,curve((9,0),(14.6,30),(17.6,-10),(19.5,-20),(23,0))),('Spine1',X3,curve((9,0),(14,-14),(17.5,8),(20,10),(23,0)))]),'f',18,P,10,to=fist);a.aim('n',17.5,lambda f,g=a:g.p.joint(f,'Spine1')+np.array([.6,.3,1.9]),4,4.,4)
    a2=Take(A,1,g('15_13'),[(22,1160),(28,1204),(31,1226),(33,1241),(35,1249),(42,1275)],face_at=(1241,'RightHand'));a2.lay+=[('LeftArm',Z3,curve((22,-20),(31,-20),(35,-6),(40,0))),('LeftForeArm',Z3,curve((22,-22),(31,-22),(35,-6),(40,0))),('LowerBack',Y3,curve((25,0),(28.6,-30),(31,14),(33,30),(36,34),(42,0))),('Spine1',Y3,curve((25,0),(30,-26),(32.6,8),(35,20),(41,0))),('Spine',X3,curve((25,0),(29.4,20),(33,12),(37,-6),(41,0))),('Neck',Y3,curve((25,0),(28,-26),(31.4,-28),(34,-8),(37,0)))]
    o=(-2.9,.2,1.);P=land(a2,'n',33,b,'LowerBack',o);b=Over(shove(b,33,3.4),struck(32.4,1,'body',1.15));fist=drive(33,b,'LowerBack',o,.9);P=fist(33);hit(33,P+[.7,.3,.4],1.2);a=reach(Blend(a,a2,21,27,plant='f',place=False),'n',33,P,29,to=fist)
    a.aim('n',37.6,lambda f,g=a:g.p.joint(f,'Spine1')+np.array([.4,-2.2,3.]),2.6,2.2,3.);b=Over(b,[('LowerBack',Z3,curve((33,0),(34.6,26),(38,14),(43,0))),('all',Z3,curve((33,0),(35.5,-7),(39,-4),(43,0)))])
    # he sees the next one coming, drops under it and comes up through the chin
    b2=Take(Bb,-1,g('17_10'),[(36,2098),(43.5,2106),(46,2126),(47.8,2139),(50,2149),(53,2160),(55,2170),(68,2235)],mirror=True,face_at=(2168,'LeftHand'));b=join(b,b2,34,40,plant='n')
    a3=Take(A,1,g('14_01'),[(38,2806),(43,2836),(46,2854),(48,2864),(54,2882)],face_at=(2856,'RightHand'));a3.lay+=[('LowerBack',Y3,curve((39,0),(43,-38),(46.5,34),(48.5,46),(52,0))),('Spine1',Y3,curve((39,0),(43.4,-26),(46.8,26),(49,34),(52,0))),('LowerBack',Z3,curve((38,0),(42.5,-30),(46,-34),(48.5,-62),(50,-46),(52,-8)))];h=b.joint(46,'Head');q=a3.joint(46,'RightHand');move(a3,[h[0]-1.3-q[0],0,h[2]-q[2]]);a=Blend(a,a3,35.5,43.5,plant='f',place=False,arms=.5)
    o=(1.5,-1.9,.7);a=Over(Low(a,curve((38,0),(42.5,3.),(45.8,1.),(48.5,3.2),(52,.8),(55,0)),.35))
    a.aim('f',42.,lambda f,g=a:g.p.joint(f,'Head')+np.array([4.6,-4.6,-.9]),1.1,.9,3.)  # guard hand in front of his chin, not through it
    a4=guard(Take(A,1,g('76_11'),[(48,84),(53,90),(62,128),(70,148),(80,176)],face_at=130,turn=-45),0,0);a4.lay+=[('LowerBack',X3,curve((56,0),(60,16),(64,-14),(68,0))),('Neck',X3,curve((57,0),(61,-18),(65,16),(69,0))),('Neck',Y3,curve((52,0),(53,NK),(57,NK*.8),(62,0))),('RightArm',Z3,curve((49,0),(53.6,-40),(57.4,-66),(59,-58),(63,0))),('LeftArm',Z3,curve((49,0),(52,-40),(57,-30),(62,0))),('LowerBack',Z3,curve((56,0),(59,24),(63,26),(67,2),(71,-16),(73,-18))),('Neck',Z3,curve((55,0),(58,-34),(61,-26),(64,10),(67,-18),(71,-6),(73,0)))]+[(q+'ForeArm',Z3,curve((62,0),(69,66),(74,60))) for q in('Left','Right')]+[(q+'Arm',Z3,curve((62,0),(69,34),(74,30))) for q in('Left','Right')];a=Over(shove(join(a,a4,49.5,53,plant='f'),53,-8.5,16,1.6,7),struck(53,-1,'chin',.42)+[('LowerBack',Y3,curve((49.5,0),(52.6,-34),(57,-30),(65,0))),('Spine1',Y3,curve((49.5,0),(52.8,-26),(57,-20),(64,0)))]);fist=drive(53,a,'Head',o,.35,1.5);up=lambda f,q=fist:q(f)+np.array([1.5*min(max(f-53,0),3),3.9*min(max(f-53.55,0),2.4),0]);P=fist(53);hit(53,P+[-.1,.8,.4],1.4);b=Over(b,[('LowerBack',Z3,curve((48,0),(50,14),(53,-10),(56,-16),(62,0)))],off=lambda f:(-4.4*sm(lin(f,48.5,53))+2.6*sm(lin(f,58,66)),0,0));b=reach(Low(b,curve((42,0),(45.6,3.9),(48.6,3.9),(53,-.6),(56,-.7),(62,0)),-.15),'n',53,P,46,p=.35,rise=3.2,to=up,fall=9)
    # and boots him across the grass
    b3=Take(Bb,-1,g('135_04'),[(60,322),(66,344),(70,358),(73,371),(75,377),(78,386),(90,440)],mirror=True,face_at=(375,'LeftFoot'))
    o=(1.7,-.6,.3);P=land(b3,'kn',74,a,'Spine1',o)
    a=Over(Low(a,curve((60,0),(65,.6),(70,2.4),(74,2.),(77,0)),-.3));hd=lambda x,y,z,g=a:(lambda f:g.p.joint(min(f,74),'Head')+np.array([x,y,z]));a.aim('n',70,hd(-2.4,-5.6,2.8),8,5.,3);a.aim('f',69.,hd(3.8,-.4,-2.2),7,6.,3);a5=Take(A,1,g('81_12'),[(74,186),(78,194),(83,212),(89,234),(100,262)],face_at=230,plant=False);a=Over(shove(join(a,a5,74,78.5),74,-17,13,2.7,5.4),struck(74,-1,'chest',1.)+[('all',Z3,curve((74.6,0),(76.6,8),(78.4,14),(80.4,5),(83,0)))]+[('RightArm',Z3,curve((77,0),(82,-84),(90,-100))),('RightForeArm',Z3,curve((77,0),(83,16),(90,26))),('LeftArm',Z3,curve((78,0),(84,-30),(92,-38))),('LeftForeArm',Z3,curve((78,0),(84,34),(92,42))),('Spine1',Y3,curve((77,0),(84,-22),(92,-26)))])
    fist0=drive(74,a,'Spine1',o,.25,1.);fist=lambda f,q=fist0:q(f)+np.array([3.*max(f-74.3,0),-2.*max(f-74.3,0),0]);P=fist(74);hit(74,P+[-.6,0,.3],1.5);b=reach(Blend(b,b3,58,66,plant='f',place=False),'kn',74,P,68,to=fist)
    # folded over the kick, heels first, one hand raking the grass until he stops
    a=Over(Low(a,curve((76,0),(78.5,1.4),(81,3.2),(90,3.)),-.1),[('LowerBack',Z3,curve((75.2,0),(76.4,-58),(77,-60),(78.4,-20),(79.6,-6),(81.4,-54),(84,-42),(90,-24))),('Neck',Z3,curve((76.5,0),(79,6),(82,30),(90,24))),('LeftUpLeg',Z3,curve((75.6,0),(77.4,52),(79.6,8),(81,0))),('RightUpLeg',Z3,curve((75.6,0),(77.6,38),(79.8,4),(81,0)))]);a.aim('n',81,lambda f,g=a:g.p.joint(f,'RightFoot')+np.array([3.4,-1.,2.2]),3.5,9,4)
    a=Over(a,off=lambda f:(0,6.5*(1-lin(f,-9,-2.2)**1.7),0) if f<-2.2 else (0,0,0))
    return Steps(a,-8,72),Steps(b,-8,86)
trade=loosely(trade,(7,18,33,53,74))
def tumble():
    """the kick carries him the length of the field: folded up, over backwards, off his shoulders, onto his feet, and still going"""
    m=Take(A,1,rec('81_12'),[(0,186),(16,197),(26,212),(36,219),(50,226)],face_at=230,plant=False)
    c=lambda *p:curve(*p)
    lay=[('LowerBack',Z3,c((0,-52),(6,-30),(9,-44),(13,-20),(18,-46),(23,-6),(28,-40),(32,-22),(37,-4),(42,-10),(47,0))),('Spine1',Z3,c((0,-24),(6,-6),(9,-26),(14,-4),(18,-22),(26,-14),(33,-20),(38,-6),(43,2))),('Neck',Z3,c((0,-14),(5,18),(9,-34),(14,10),(18,-26),(24,-16),(29,10),(34,-20),(38.5,-24),(41.5,22),(43.5,14),(47,17))),
        ('LeftUpLeg',Z3,c((0,58),(5,30),(9,64),(13,18),(18,20),(23,34),(28,66),(50,62))),('RightUpLeg',Z3,c((0,38),(5,62),(9,30),(13,44),(18,4),(23,-24),(28,-8),(50,-4))),('LeftLeg',Z3,c((0,-10),(5,-46),(9,-10),(14,-40),(19,0),(23,-20),(28,-62),(50,-58))),('RightLeg',Z3,c((0,-34),(5,-8),(9,-50),(14,-12),(19,0),(23,-20),(28,-72),(50,-76))),('LeftUpLeg',X3,c((20,0),(27,14))),('RightUpLeg',X3,c((20,0),(27,-14))),
        ('LeftArm',Z3,c((0,64),(5,20),(9,86),(14,30),(19,70),(26,64),(31,20),(36,-110),(39,-164),(43,-146),(47,-150))),('RightArm',Z3,c((0,40),(5,84),(9,20),(14,76),(19,10),(26,-34),(34,-40))),('LeftArm',X3,c((0,10),(6,46),(12,20),(19,54),(28,34),(36,-6),(42,-16))),('RightArm',X3,c((0,-20),(6,-44),(12,-14),(19,-50),(28,-20),(38,-6))),('LeftForeArm',Z3,c((0,20),(9,40),(19,20),(34,34))),('RightForeArm',Z3,c((0,30),(9,10),(19,30),(34,18))),
        ('all',Z3,c((0,24),(5,96),(9,168),(13,240),(18,338),(21.5,384),(26,356),(31,366),(36,360),(60,360))),('all',X3,c((0,0),(9,18),(18,-10),(26,0))),('Spine1',Y3,c((18,0),(28,-24),(40,-32))),('Neck',Y3,c((38,0),(41.5,-34),(47,-30)))]
    m=Over(m,lay,off=lambda t:(-64*(1-(1-lin(t,0,41))**2.1),0,-24*(1-lin(t,0,21))**1.2));g_=Ground(m,None);lo=lambda f:(lambda M,r,_:(m.fk(M,r)[:,1]*m.scale-g_.pad).min())(*m.solve(f));q=lambda x,y,z:(lambda f:m.joint(f,'RightLeg')*[1,0,1]+np.array([x,lo(f)+y,z]))
    o=Over(m);o.aim('kf',28,q(5.4,m.th*m.scale,-2.6),4,30);o.aim('n',30,q(3.4,.5,1.8),5,30);return o,None
tumble=loosely(tumble,ROLLS,.8)

# ---------------------------------------------------------------- the clash: a new performance
MEET=14
def meet():
    """both at a dead run, both leave the ground, two right fists arrive in the same place; the air breaks and throws them back on their heels"""
    HITS.clear();g=rec;T=MEET;lean=lambda k:[('LowerBack',Z3,lambda t:-15*k*(1-sm(lin(t,5,10)))),('Neck',Z3,lambda t:18*k*(1-sm(lin(t,5,10))))]
    a=Over(Take(A,1,g('09_06'),[(-4,38),(14,140)],ex=.4),lean(1)[:1]+[('Neck',Z3,lambda t:-9*(1-sm(lin(t,6,10))))]+[(q+j,Z3,lambda t,k=k:k*(1-sm(lin(t,5,9)))) for q in('Left','Right') for j,k in(('Arm',-26),('ForeArm',-16))]);b=Over(Take(Bb,-1,g('09_06'),[(-6,38),(12,140)],ex=.4,mirror=True),lean(-1))
    a1=Take(A,1,g('14_01'),[(-2,2784),(5,2796),(9,2816),(12,2838),(14,2852),(16,2860),(20,2870),(34,2900)],face_at=(2856,'RightHand'),plant=False)
    a1=Over(a1,[('Spine',Z3,curve((3,0),(9,14),(12,2),(14,-16),(17,-4),(20,0))),('Spine',Y3,curve((3,0),(10.5,-36),(13,-8),(14.6,22),(18,6))),('LowerBack',Y3,curve((3,0),(10,-22),(12.6,16),(18,0)))])
    b1=Take(Bb,-1,g('14_01'),[(0,2262),(7,2288),(11,2302),(14,2314),(16,2320),(21,2360)],face_at=(2314,'RightHand'),plant=False)
    b1=Over(b1,[('Spine',Z3,curve((3,0),(9,-12),(12,0),(14,14),(17,4),(20,0))),('Spine',Y3,curve((3,0),(10.5,-40),(13,-6),(14.6,24),(18,6))),('LowerBack',Y3,curve((3,0),(10,-24),(12.6,18),(18,0)))])
    a=join(a,a1,5,9);b=join(b,b1,5.5,9.5)
    a2=guard(Take(A,1,g('56_05'),[(14,4500),(40,4690)]),20,36);b2=guard(Take(Bb,-1,g('144_20'),[(14,60),(40,170)],mirror=True,face_at=160,turn=-20),4,20)
    a=join(a,a2,15.5,19.5,arms=1.);b=join(b,b2,15.2,19,arms=1.)
    P=np.array([0,15.6,0.]);q=a.joint(T,'RightHand');move(a,[-.55-q[0],0,-q[2]]);q=b.joint(T,'RightHand');move(b,[.55-q[0],0,-q[2]])
    up=lambda h:(lambda t:h*math.sin(math.pi*lin(t,8,19.6))**.85 if 8<t<19.6 else 0.)
    back=lambda d:(lambda t:d*(.30*(1-(1-lin(t,T+.8,T+5))**1.6)+.70*(1-(1-lin(t,T+3,T+15))**2.2)))
    ua,ub,ba,bb=up(4.2),up(5.2),back(-9.),back(12.5)
    a=Over(a,struck(T+.8,-1,'chin',.35),off=lambda t:(ba(t)-1.7*max(0,T-max(t,8)),ua(t),0));b=Over(b,struck(T+.8,1,'chin',.5),off=lambda t:(bb(t)+1.5*max(0,T-max(t,8)),ub(t),0))
    a=Over(Low(a,curve((18.4,0),(20.6,4.4),(24,3.4),(30,2.4)),.25),[('LowerBack',Z3,curve((17,0),(20.4,-26),(24,-20),(30,-10))),('Neck',Z3,curve((18,0),(21,26),(25,16),(30,8)))]);b=Over(Low(b,curve((18,0),(20,3.6),(23,2.6),(30,1.8)),.25),[('LowerBack',Z3,curve((17,0),(20,24),(24,18),(30,8))),('Neck',Z3,curve((18,0),(21,-24),(25,-14),(30,-8)))])
    a.aim('n',T,lambda f:P+[-.75,0,.0],3.6,1.4,3);b.aim('f',T,lambda f:P+[.75,.1,0],3.6,1.4,3)
    HITS.append((T,P,2.2));return a,b
meet=loosely(meet,(MEET,))
# ---------------------------------------------------------------- effects
WAY={7:(1,.25,0),18:(1,.35,-.3),33:(1,-.35,.2),53:(-.5,1,0),74:(-1,.1,0),MEET:(1,0,0)}
WHO={7:1,18:1,33:1,53:0,74:0}
SZ={7:.5,18:.55,33:.55,53:.52,74:.8,MEET:1.25}
def unit_(pr,P): a,b=pr(P),pr(P+np.array([0,1.,0]));return float(a[0]),float(a[1]),float(np.linalg.norm(b-a))
def ok(x,y,un): return -2500<x<4500 and -2500<y<3500 and 2<un<400
def burst_at(p,pr,P,age,seed,size=.4,lean=0.):
    x,y,un=unit_(pr,np.asarray(P,float)*[1,0,1])
    if ok(x,y,un): fxm.groundburst(p,x,y,un,age,seed,lean,size)
# feet that come down hard: (time, who, foot, size, lean)
STAMP=[(-1.6,0,'Left',.42,.3),(-1.,0,'Right',.34,-.3),(5.,0,'Left',.34,.2),(9.,1,'Left',.3,.4),(20,1,'Right',.32,.4),(31.6,0,'Left',.34,.2),(35.,1,'Left',.3,.4),(45,0,'Left',.32,.2),(46,1,'Right',.34,0),(52,1,'Left',.4,-.3),(57,0,'Left',.36,-.4),(63,0,'Right',.32,-.4),(72.6,1,'Right',.4,0)]
def stamps(p,f,pr,m,k=1.):
    for i,(t,w,sd,s,l) in enumerate(STAMP):
        if 0<=f-t<30: burst_at(p,pr,m[w].joint(t+.3,sd+'ToeBase'),f-t,20+i,s*k,l)
def ang_(pr,t,P): w=np.array(WAY[int(t)],float);q=pr(P+w)-pr(P);return math.degrees(math.atan2(q[1],q[0]))
def star2(p,f,pr,m,k=1.):
    """the flash stands behind the metal, so fist and target stay readable against it"""
    for t,P,q in HITS:
        u=f-t
        if 0<=u<15: x,y,un=unit_(pr,P);ok(x,y,un) and fxm.clash(p,x,y,un,u if u<1 else u+.6,int(t)+3,ang_(pr,t,P),floor=float(pr(P*[1,0,1])[1]),size=SZ[int(t)]*1.35*k)
def under2(p,f,pr,m): stamps(p,f,pr,m);star2(p,f,pr,m)
def hit2(p,f,pr,m):
    """metal on metal: a small hot flash on the very point, a fan of sparks, then torn chips of whoever was hit, turning as they fly"""
    for t,P,k in HITS:
        u=f-t
        if u<0 or f-t>50: continue
        x,y,un=unit_(pr,P);a=ang_(pr,t,P)
        if not ok(x,y,un): continue
        fl=float(pr(P*[1,0,1])[1])
        if t==MEET: fxm.clash(p,x,y,un,u if u<1 else u+.6,int(t)+3,a,floor=fl,size=SZ[int(t)]);continue
        if u<1.3: fxm.clash(p,x,y+(un*.9 if t==53 else 0),un,min(u,.9)+(1 if u>=1 else 0),int(t)+4,a+35,floor=fl,size=SZ[int(t)]*(.32 if t!=53 else .2))
        fxm.sparks(p,x,y,un*(1.15 if t!=53 else .8),u+.4,int(t)+8,a if t!=53 else -40,62 if t!=53 else 38,n=int(26*k) if t!=53 else 18,floor=fl)
        if t in WHO and u>=.8: fxm.plates(p,x,y,un,(u-.6)*1.25,int(t)+5,a-14 if t!=53 else -78,cols=fxm.STEEL if WHO[t] else fxm.LAVA,n=6+int(3*k),floor=fl,size=.62)
def both(*F): return lambda p,f,pr,m:[q(p,f,pr,m) for q in F]
def ring(p,x,y,gy,un,age,reach=22.,flat=.17,seed=7):
    """pressure wave, flat: broken pale arcs racing outwards on the grass and thinner ones in the air. goes behind the mechs, so the metal stays rigid"""
    if not 0<=age<16: return
    e=1-math.exp(-(age+.9)/4.5);k=1-age/16;q=random.Random(seed)
    for cy,fl,n,al,wd in((gy,flat,18,.7,1.),):
        for i in range(n):
            a0=(i+q.uniform(-.2,.2))/n*math.tau;sp=math.tau/n*q.uniform(.45,.95)*(.4+.6*k);R=un*reach*e*q.uniform(.9,1.06);w=un*q.uniform(.25,.85)*k*wd;P=[];Q=[]
            for j in range(15):
                z=a0+sp*j/14;o=w*math.sin(math.pi*j/14)*((.45+.55*abs(math.sin(z))) if fl<1 else 1);P.append((x+math.cos(z)*(R+o),cy+math.sin(z)*(R+o)*fl));Q.append((x+math.cos(z)*(R-o),cy+math.sin(z)*(R-o)*fl))
            if fl<1 or max(b for _,b in P)<gy: p.poly(P+Q[::-1],(250,250,234),al*min(1,k*1.7))
def waves(ts,reach=22.):
    def u(p,f,pr,m):
        for t,P,k in HITS:
            if t in ts and 0<=f-t<16: x,y,un=unit_(pr,P);ok(x,y,un) and ring(p,x,y,float(pr(P*[1,0,1])[1]),un,(f-t)*1.1+.4,reach*k**.5,seed=int(t))
    return u
def jolt(f):
    x=y=0
    for t,P,k in HITS: a,b=shake(f,t,.024*k,int(6+3*k));x+=a;y+=b
    return x,y
def st(f):
    """trade: scuffed after the first exchange; plates jump for a drawing or two when a blow lands"""
    r=lambda T:max([0.]+[1-.45*(f-t) for t in T if 0<=f-t<2]);return dict(A=dict(dmg=1 if f>=26 else 0,power=1.+.4*max(math.exp(-((f-t)/3.)**2) for t in(7,18,33,46))-.5*(1 if 53<=f<58 else 0),eyes=.55 if 53<=f<60 or f>=74 else 1.15,rattle=r((53,74))),B=dict(dmg=1 if f>=7.6 else 0,eyes=.5 if 7<=f<10 or 18<=f<22 or 33<=f<37 else 1.15,rattle=r((7,18,33))))
# ---------------------------------------------------------------- shots
st0=lambda f:dict(A=dict(dmg=0,power=1.2+.3*sm(lin(f,6,MEET)),eyes=1.3,rattle=.8*(MEET<=f<MEET+2)),B=dict(dmg=0,eyes=1.3,rattle=.8*(MEET<=f<MEET+2)))
def fxrunA(p,f,pr,m):
    for i,(t,sd) in enumerate(((1,'Left'),(4.5,'Right'))):
        if f>=t: burst_at(p,pr,m[0].joint(t,sd+'ToeBase'),f-t,40+i,.4,-.3)
def fxrun(p,f,pr,m):
    for i,(t,w,sd) in enumerate(((1,0,'Left'),(4.5,0,'Right'),(8.2,0,'Left'),(2.6,1,'Right'),(6,1,'Left'),(8.8,1,'Right'))):
        if f>=t: burst_at(p,pr,m[w].joint(t,sd+'ToeBase'),f-t,40+i,.36 if t<8 else .5,-.3 if w==0 else .3)
def starM(p,f,pr,k):
    x,y,un=unit_(pr,PX);fxm.clash(p,x,y,un,(f-MEET)*2.,17,0,size=k)
def fxfists(p,f,pr,m):
    x,y,un=unit_(pr,PX);u=(f-MEET)*2.2;fxm.sparks(p,x,y,un*.9,u+.5,31,-90,85,n=46);fxm.sparks(p,x,y,un*.9,u+.5,32,90,85,n=30)
    if u<1.2: fxm.clash(p,x,y,un,min(u,.9),18,20,size=.3)
PX=np.array([0,15.6,0.])
FR=lambda P,o:(lambda m,f:(P(m,f) if callable(P) else P)+np.array(o(f) if callable(o) else o,float))
kick=lambda T,a=.012:(lambda f:tuple(sum(c) for c in zip(*[shake(f,t,a,5) for t in T]))+(1.,))
# CINDER straight down the lens, boots first
SH['2_run']=Shot(n=8,t0=1,only='A',mk=meet,rise=.1,eye=lambda m,f:np.array([hp(m,0,f)+17.-.9*f,7.5-.2*f,4.2]),look=lambda m,f:hx(m,0,f,'Spine')*[1,.7,1]+[.8,4.4+.1*f,0],fov=58,roll=lambda f:9-.5*f,os=1.45,bg='g_meadow',g=.72,x0=900,skip=('front',),state=st0,under=fxrunA,cam2=kick((1,4,7),.012))
# from under his right hip: the fist goes over us, ARGENT falls out of the sky at it
SH['2_clash']=Shot(n=8,t0=10,mk=meet,stop=[(MEET,3)],hits=(MEET-1,),neg=(MEET,),rise=.1,eye=lambda m,f:np.array([hp(m,0,f)-1.6-.25*(f-8),7.4+.4*(f-8),12.]),look=lambda m,f:np.array([.6,14.+.2*(f-8),-1.]),fov=52,roll=lambda f:-11+.8*(f-8),os=1.4,bg='g_meadow',g=.72,x0=2100,skip=('front',),state=st0,under=both(waves((MEET,)),fxrun),fx=lambda p,f,pr,m:hit2(p,f,pr,m),cam2=lambda f:(*jolt(f+10),1.))
# knuckle to knuckle, in the lens
SH['2_fists']=Shot(n=6,t0=14,mk=meet,slow=[(0,.05),(3,.5),(6,1.5)],eye=lambda m,f:PX+[2.8,-2.6,6.4],look=lambda m,f:PX+[-.4,.2,0],fov=56,roll=lambda f:10-3*(f-14),os=1.4,bg='g_coast',g=.8,x0=2600,skip=('front',),state=st0,under=lambda p,f,pr,m:starM(p,f,pr,1.5),fx=fxfists,cam2=lambda f:(*shake(f*3,0,.02,14),1.+.05*f))
SK=20.
def skid(p,f,pr,m,b=SK):
    """heels plough the turf open"""
    if f<=b: return
    for w in(0,1):
        for k,sd in enumerate(('Left','Right')):
            n=10;C=[m[w].joint(t,sd+'ToeBase')*[1,0,1]+[0,.02,0] for t in np.linspace(b,f,n)];R=random.Random(k+w*2);W=[.75*min(1,(i+1)/3)*R.uniform(.8,1.2) for i in range(n)];side=lambda q:[tuple(pr(c+[0,0,q*x])[:2]) for c,x in zip(C,W)]
            p.poly(side(-1.5)+side(1.5)[::-1],(142,105,72));p.poly(side(-.95)+side(.95)[::-1],(74,52,42))
def fxshock(p,f,pr,m):
    P=np.array([0,0,0.]);x,y,un=unit_(pr,P);top=float(pr(np.array([0,0,-60.]))[1]);fxm.windgrass(p,un,f-MEET-.5,3,x,y,top=top,n=170);skid(p,f,pr,m)
    [fxm.dustwall(p,*unit_(pr,m[w].joint(SK,'LeftToeBase')*[1,0,1]+[0,0,-2.]),f-SK+3,9+w,1 if w else -1,.8) for w in(0,1) if f>=SK-2]
def fxshock2(p,f,pr,m):
    hit2(p,f,pr,m)
    for w,l in((0,.5),(1,-.5)):
        for k,sd in enumerate(('Left','Right')): burst_at(p,pr,m[w].joint(SK-.6,sd+'ToeBase'),f-SK+.6,60+w*2+k,.4,l)
# on the turf behind his heels: he is thrown back into the lens, CINDER lands beyond
SH['2_shock']=Shot(n=12,t0=19,mk=meet,rise=.14,eye=lambda m,f:np.array([hp(m,1,27)+9.4-.12*(f-18),1.4+.05*(f-15),6.4]),look=lambda m,f:np.array([hp(m,1,f)*.5+hp(m,0,f)*.5,8.8-.12*(f-15),-.5]),fov=42,roll=lambda f:-9+.35*(f-15),os=1.5,bg='g_coast',g=.7,x0=500,skip=('front',),state=st0,under=fxshock,fx=fxshock2,cam2=lambda f:(shake(f,1,.024,9)[0],shake(f,1,.024,9)[1],1.))
wide_=lambda f:1-sm(lin(f,-1.5,3))
SH['2_combo']=Shot(hits=(-2,7,),rise=.1,n=12,t0=-5,under=under2,mk=trade,eye=lambda m,f:np.array([hp(m,1,2)*.5+hp(m,1,f)*.5+4.6,3.+.35*(f+5),9.6]),look=lambda m,f:hx(m,0,f,'Spine')*[.6,.35,.6]+hx(m,1,f,'Spine')*[.4,.65,.4]+[-1.,-.4,0],fov=53,roll=9,os=1.35,bg='g_coast',g=.62,x0=900,run=lambda f:12*f,cam2=lambda f:(jolt(f-5)[0]+shake(f,3,.018,7)[0],jolt(f-5)[1]+shake(f,3,.018,7)[1],1.),fx=hit2,state=st)
sw_=lambda f:sm(lin(f,9.5,16.5))
def chain(o,w):
    """beside the first punch, then round behind his shoulder to the second without cutting"""
    def c(m,f):
        u=sw_(f);P=m[0].joint(7,'RightHand')+np.array(o[0],float)+np.array([.55*(hp(m,1,max(f,7))-hp(m,1,7)),0,0])*w;Q=m[0].joint(18,'LeftHand')+np.array(o[1],float)+np.array([.55*(hp(m,1,max(f,18))-hp(m,1,18)),0,0])*w
        return P*(1-u)+Q*u+np.array([0,-.9,2.6])*math.sin(math.pi*u)*(1-w*.8)
    return c
SH['2_chain']=Shot(rise=.2,n=22,under=both(waves((18,),12),under2),mk=trade,t0=7,stop=[(7,2),(18,2)],eye=chain(([-7.4,-3.8,10.6],[-1.8,-3.6,12.6]),0),look=chain(([1.2,-.6,0],[1.,-.6,0]),1),fov=49,roll=lambda f:-10+18*sw_(f),os=1.55,bg='g_coast',g=.66,x0=1900,cam2=lambda f:(*jolt(SH['2_chain'].tm(f)+7),1.),fx=hit2,state=st)
SH['2_body']=Shot(rise=.2,n=4,under=under2,mk=trade,t0=28,**ride(1,'Spine',29,[4.6,-2.4,8.8],[-4.6,.9,0],.7),fov=58,roll=8,os=1.35,bg='g_coast',g=.7,x0=2300,cam2=lambda f:(*jolt(f+28),1.+.006*f),fx=hit2,state=st)
SH['2_ribs']=Shot(rise=.2,n=9,under=both(waves((33,),10),under2),mk=trade,t0=32,stop=[(33,2)],**by(lambda m:m[0].joint(33,'RightHand'),[5.,-3.4,11.6],[-.2,2.,0],lambda m,f:np.array([.5*(hp(m,1,f)-hp(m,1,33)),0,0])),fov=52,roll=-8,bg='g_coast',g=.7,x0=2700,cam2=lambda f:(*jolt(f+32),1.+.004*f),fx=hit2,state=st)
SH['2_miss']=Shot(rise=.2,n=9,mk=trade,t0=36,under=under2,**ride(1,'Spine',36,[5.4,-5.4,8.4],[-4.,-.4,0],.55),fov=62,roll=10,os=1.35,bg='g_cove',g=.62,x0=2300,cam2=lambda f:(*jolt(f+36),1.+.004*f),state=st)
SH['2_duck']=Shot(rise=.2,n=6,under=under2,mk=trade,t0=45,stop=[(46,2)],**by(lambda m:m[1].joint(46,'Head'),[3.4,-1.6,12.2],[-1.8,2.6,0]),fov=52,roll=-8,bg='g_cove',g=.7,x0=2600,cam2=lambda f:(-6*f,0,1.+.006*f),state=st)
SH['2_upper']=Shot(rise=.2,n=4,hits=(52,),under=under2,mk=trade,t0=49,**orb(44,1.6,14.5,11.4,push=.05,t0=48,az2=18,sw=(49,54.5),y2=3.),fov=58,roll=9,bg='g_cove',g=.62,x0=2750,cam2=lambda f:(*jolt(f+49),1.+.03*sm(lin(f,4,7))),fx=hit2,state=st)
def fxh(p,f,pr,m): hit2(p,f,pr,m);f>=53.5 and clods(p,f-53)
SH['2_snap']=Shot(rise=.2,n=28,under=both(waves((53,),16),under2),mk=trade,t0=53,slow=[(0,0),(3,.7),(6,1.7),(24,4.6),(28,7.2)],os=1.4,**by(lambda m:m[0].joint(53,'Head'),[1.9,.4,12.4],[.1,-1.2,0],lambda m,f:np.array([-.8*max(0,f-53.6),.4*max(0,f-54),0])),fov=50,roll=lambda f:-10+1.6*(f-53),bg='g_cove',g=.66,x0=3300,cam2=lambda f:(*jolt(f+53),1.+.03*f),fx=fxh,state=st)
SH['2_reel']=Shot(n=10,mk=trade,t0=60,only='A',rise=.2,under=stamps,**by(lambda m:m[0].joint(64,'Head'),[11.,-3.2,10.2],[.3,-2.2,0],lambda m,f:np.array([.35*(hp(m,0,f)-hp(m,0,64)),0,0])),fov=52,roll=8,bg='g_coast',g=.62,x0=3300,cam2=lambda f:(shake(f,-2,.012,12)[0],shake(f,-2,.012,12)[1],1.+.004*f),state=st)
SH['2_boot']=Shot(rise=.2,n=8,under=both(waves((74,),20),under2),mk=trade,t0=71,stop=[(74,2)],**by(lambda m:m[1].joint(74,'LeftFoot'),[-1.6,-4.2,12.8],[-.1,1.2,0],lambda m,f:np.array([-.8*max(0,f-74.6),1.1*max(0,f-74.6),0])),fov=52,roll=8,bg='g_coast',g=.62,x0=3500,cam2=lambda f:(*jolt(f+71),1.+.004*f),fx=hit2,state=st)
def fxr(p,f,pr,m):
    for i,(b,k) in enumerate(((9.,.8),(18.,.7),(23.,.6))):
        if b<=f<b+30: burst_at(p,pr,m[0].joint(b,'Hips'),f-b,3+i,k,.3)
    for i in range(7):
        b=24.5+i*2.1;t=f-b
        if 0<=t<24: burst_at(p,pr,m[0].joint(b,('Left','Right')[i%2]+'Foot')+[.8,0,.4],t,30+i,.42-.035*i,.7)
def rut(p,f,pr,m):
    """torn lines in the turf behind his boots, and four from his fingers"""
    if f<=23.5: return
    for j,sd,k,w0,b in(('Foot','Left',0,.8,23),('Foot','Right',1,.8,23),('Hand','Right',2,.7,28.5)):
        if f<=b+.5: continue
        n=16;C=[m[0].joint(t,sd+j)*[1,0,1]+[.5,.02,0] for t in np.linspace(b,f,n)];R=random.Random(k);w=[w0*min(1,(i+1)/3)*R.uniform(.8,1.2) for i in range(n)];side=lambda g:[tuple(pr(c+[0,0,g*x])[:2]) for c,x in zip(C,w)]
        p.poly(side(-1.5)+side(1.5)[::-1],(142,105,72));p.poly(side(-1)+side(1)[::-1],(74,52,42))
hr=lambda m,f:smooth(lambda q:m[0].joint(max(q,0),'Hips'),f,2)
stR=lambda f:dict(A=dict(dmg=1,power=.55+.7*sm(lin(f,38,45)),eyes=.35 if f<34 else 1.4*sm(lin(f,34,40)),rattle=max([0.]+[.9-.4*(f-b) for b in ROLLS if 0<=f-b<2])))
SH['2_roll']=Shot(n=46,mk=tumble,only='A',hits=ROLLS,under=both(rut,fxr),rise=.2,os=1.55,eye=lambda m,f:np.array([-47.-4*sm(lin(f,24,46)),2.2+1.2*sm(lin(f,20,40)),m[0].joint(40,'Hips')[2]+21.-5.5*sm(lin(f,25,41))]),look=lambda m,f:hr(m,f)*[1,.55,1]+[-1.5,3.9+3.2*math.exp(-((f-19)/4.5)**2),0],fov=46,roll=lambda f:-8+11*sm(lin(f,6,34)),bg='g_cove',g=.6,x0=2900,skip=('front',),cam2=lambda f:(sum(shake(f,b,.026,8)[0] for b in ROLLS),sum(shake(f,b,.026,8)[1] for b in ROLLS),1.+.5*(1-sm(lin(f,1,15)))),blur=(0,lambda f:.24*(1-lin(f,14,23))),state=stR)
