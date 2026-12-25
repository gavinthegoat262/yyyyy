"""Test fight with two original human characters, version 3: faster. Every blow is aimed to land; hits come every six to eight frames."""
import sys,os,time,random,json
from moves import *;from stage import Stage;import impact,drawn
SUN=(-.45,.85,.55);TEX=os.environ.get('PLATES','/home/user/yyyyy/film/tex/');B14=Bvh('14_01');B13=Bvh('13_17');BK=Bvh('135_04')
A,Bb=Actor('A',1),Actor('B',2)
# ---------------------------------------------------------------- choreography
def breathe(m,k,a=1.): m.lay+=[('LowerBack',Z3,lambda t:-m.face*(4+4*a*math.sin(t/2.6+k))),('Spine1',Z3,lambda t:-m.face*4*a*math.sin(t/2.6+k-.8)),('Neck',Z3,lambda t:m.face*4*a*math.sin(t/2.6+k-1.4))]
def idle():
    a=Move(A,1,(-7.2,0)).clip(B14,[(0,4272),(40,4366)],4446,'LeftHand');b=Move(Bb,-1,(7.2,0)).clip(B13,[(0,1150),(40,1186)],1326,'RightHand',24)
    a.stay=b.stay=True
    for m,k in((a,0),(b,2)): m.shift=lambda t,k=k:((.35 if k==0 else .75)*math.sin(t/4+k),-.7+.3*math.sin(t/2.4+k),0)
    return a,b
def stare(): m=Move(A,1).clip(B14,[(0,4396),(20,4424)],4446,'LeftHand');breathe(m,0,.8);m.lay+=[('LeftArm',Z3,lambda t:-46),('RightArm',Z3,lambda t:-46),('LeftShoulder',X3,lambda t:-20),('RightShoulder',X3,lambda t:12)];return m,None
def glare(): m=Move(Bb,-1).clip(B14,[(0,4400),(20,4424)],4446,'LeftHand');breathe(m,1,.7);m.lay+=[('LeftArm',Z3,lambda t:46),('RightArm',Z3,lambda t:46),('LeftShoulder',X3,lambda t:12),('RightShoulder',X3,lambda t:-16)];return None,m
def dash():
    """he takes off: a flat, fist-first rush just above the grass"""
    a=Move(A,1).clip(B14,[(0,2796),(7,2816),(12,2838),(30,2842)],2856,'RightHand');a.lock=False
    a.lay+=[('all',Z3,curve((0,-28),(3,-58),(8,-74),(14,-70))),('Neck',Z3,curve((0,16),(4,44),(14,52))),('LeftUpLeg',Z3,curve((0,-10),(5,-42),(14,-34))),('RightUpLeg',Z3,curve((0,0),(4,12),(14,8))),('LeftLeg',Z3,curve((0,0),(6,-34),(14,-26))),('all',X3,curve((0,0),(6,10),(14,-6)))]
    a.air=curve((0,0),(3,2.6),(7,4.0),(14,4.4));return a,None
def trade():
    """right, left, right - then he ducks the fourth, comes up with an uppercut and kicks him away"""
    HITS.clear();SWINGS.clear()
    a=Move(A,1,(-12.,0)).clip(B14,[(0,2286),(3,2306),(5,2320),(7,2332),(10,2362),(12,2380),(13,2386)],2320,'RightHand').clip(B14,[(16,2818),(19,2856),(21,2864),(24,2892),(27,2918),(30,2930),(34,2946)],2856,'RightHand').clip(B13,[(38,1244),(60,1262)],1326,'RightHand')
    b=Move(Bb,-1,(0,0)).clip(B13,[(0,1232),(12,1246),(19,1254),(23,1276),(27,1288),(30,1300),(33,1318),(36,1330)],1326,'RightHand').clip(BK,[(40,788),(43,803),(45,815),(47,826),(51,846),(62,860)],815,'RightFoot')
    turn(a.lay,curve((-3,-28),(.4,-48),(2.6,18),(4.6,28),(8,24),(9.5,28),(10.5,-8),(12,-32),(15,-24),(16,-30),(18,18),(19,28),(23,24),(26,-22),(27,-32),(30,-40),(34,-10),(40,0)),);a.lay+=[('LeftArm',Z3,curve((0,0),(3,-20),(5,-72),(7,-60),(10,0),(16,0),(19,-70),(21,-50),(24,0))),('RightArm',Z3,curve((8,0),(12,-66),(14,-40),(16,0),(24,0),(27,-60),(31,-30),(34,0))),('LowerBack',Z3,curve((25,0),(27.5,-16),(29.5,-24),(33,0))),('Spine1',Z3,curve((25.5,0),(28,-12),(30,-20),(33,0)))];a.lay+=[('Spine',Z3,curve((0,-12),(3,-12),(6,8),(10,-6),(13,8),(16,-14),(20,12),(24,-8),(28,-14),(34,4)))]
    b.lay+=[('LowerBack',Z3,curve((21,0),(25,-6),(29,-8),(33,-12),(37,0))),('Spine1',Z3,curve((21,0),(25,-10),(30,-12),(34,-6),(38,0))),('Neck',Z3,curve((21,0),(24.5,-26),(30,-30),(33,-16),(37,0)))];turn(b.lay,curve((27,0),(30,14),(33,-20),(37,-10),(39,0),(42,-40),(44.4,28),(46,34),(50,14),(55,0)));b.lay+=[('LowerBack',Z3,curve((40,0),(42.5,8),(45,-20),(48,-16),(53,0))),('LeftArm',Z3,curve((42,0),(45,34),(49,26),(54,0)))]
    b.lay+=[('RightArm',Z3,curve((0,58),(5,66),(7,84),(10,88),(12,72),(16,44),(22,0)))]
    b.lay+=[('LeftArm',Z3,curve((4,0),(7,44),(10,46),(13,16),(18,0)))]
    b.shift=lambda t:(0,curve((20,0),(24,-4.4),(28,-5.),(31.4,-5.6),(33,-5.),(35,-.4),(38,0))(t),0);a.shift=lambda t:(0,curve((-3,-1.4),(1,-2.5),(4,-.7),(5,-.3),(9,-1.1),(12,-.5),(16,-1.1),(19,0),(30,0),(46,-.4),(50,-2.2),(58,-1.6))(t),0)
    h=lambda t,P,k: HITS.append((t,P,k))
    h(5,strike(a,b,5,'Right',D=6.6,p=.85,lead=5,knock=1.6),1.);h(12,strike(a,b,12,'Left',D=8.6,part='Spine1',off=(0,-1.2,0),p=1.15,lead=5,knock=2.2,hold=.2),1.);h(19,strike(a,b,19,'Right',D=6.4,p=1.15,lead=5,knock=2.2,twist=62),1.25)
    strike(a,b,27,'Left',D=6.0,off=(0,4.2,0),lead=5,land=False)
    b.reset()
    up=lambda *p:(lambda f:sm(np.interp(f,[q[0] for q in p],[q[1] for q in p])));pth=lambda *p:(lambda f:[float(np.interp(f,[q[0] for q in p],[q[1][i] for q in p])) for i in range(3)])
    # fists: cocked at the ribs before the first punch, guard kept clear of the face, a true uppercut from hip to chin, arms thrown wide when hit
    a.guide=[('Right',up((-3,1),(3.6,1),(4.6,0)),'RightArm',pth((0,(.5,-2.9,.1)),(3.1,(.3,-2.9,.1)),(4,(2.8,-1.0,.1))),(-1,-1,0)),('Left',up((13,0),(14.2,1),(17,1),(19,0)),'LeftArm',(2.0,-1.5,.2),(-.3,-1,0)),('Right',up((33,0),(34.5,1),(39,1),(43,0)),'Spine1',pth((33,(.9,-2.2,2.6)),(36,(-1.2,-2.2,3.)),(39,(-.4,-1.8,2.6))),(-.6,-1,.3)),('Left',up((29,0),(31,1),(39,1),(43,0)),'Spine1',pth((33,(1.5,0,-2.4)),(36,(.4,-2.2,-2.8)),(39,(1.2,-1.6,-2.4))),(-1,-.2,-.5))]
    b.guide=[('Left',up((26,0),(28,1),(32,1),(33,0)),'Hips',pth((28,(-.4,.3,-2.2)),(30,(-1.2,-.4,-2.4)),(31,(1.4,-.2,-2.)),(32,(3.6,1.3,-1.2)),(33,(4.6,5.2,-.4))),(-.8,-1,-.2)),('Right',up((26,0),(28.5,1),(37,1),(41,0)),'RightArm',(1.6,-1.5,-.3),(-.3,-1,.3)),('Left',up((33.3,0),(34.4,1),(37,1),(41,0)),'LeftArm',(1.9,4.4,-.2),(.4,-1,-.2))]
    b.rpole={('Left',33):(.25,-1,-.1)}
    b.kicks=[('Right',41,51)];h(33,strike(b,a,33,'Left',D=3.9,off=(.35,-.75,0),p=1.15,lead=5,knock=3.4,hold=.3),1.4)
    SWINGS[:]=[w for w in SWINGS if not(w[0] is b and w[2]==33)]
    h(45,strike(b,a,45,'RightFoot',D=11.3,part='Spine',off=(1.3,.5,0),p=.45,lead=5,knock=0,hold=.4),1.5);a.go(45,56,-17,snap=True);a.lay+=[('LeftArm',Z3,lambda t:-20*sm(lin(t,34,37))*(1-sm(lin(t,54,60)))),('RightArm',Z3,lambda t:-16*sm(lin(t,35,38))*(1-sm(lin(t,55,61))))]
    hurt=lambda *w:(lambda f:1-max([sm(lin(f,p-.5,p+.5))*(1-sm(lin(f,q,q+3))) for p,q in w]));ga,gb=hurt((33,40),(45,54)),hurt((5,8),(12,16),(19,25));a.gaze=lambda f:(b.at+b.drift(f)+[0,14.5,0]+[2.*0,0,0],ga(f));b.gaze=lambda f:(a.at+a.drift(f)+[0,13.5,0],gb(f))
    a.air=curve((0,0),(33,0),(35.5,1.7),(39,0),(45,0),(47,1.1),(50,0),(60,0));return a.reset(),b.reset()
def finish():
    """he slides to a stop, loads everything into one right hand and lets go"""
    HITS.clear();SWINGS.clear()
    a=Move(A,1,(-13,0)).clip(B14,[(0,2770),(4,2788),(8,2801),(10,2812),(12,2832),(14,2856),(18,2866),(27,2892)],2856,'RightHand');b=Move(Bb,-1,(0,0)).clip(B13,[(0,1346),(14,1376),(40,1384)],1326,'RightHand',38)
    turn(a.lay,curve((0,-6),(7,-34),(9,-32),(12,22),(16,26)));a.lay+=[('LowerBack',Z3,curve((0,-14),(8,-20),(11,-12),(14,4),(17,-8),(27,-12))),('Spine1',Z3,curve((0,-8),(8,-16),(11,-16),(15,2),(18,-10),(27,-12))),('LeftArm',Z3,curve((8,0),(13,-30),(18,-44)))]
    a.shift=lambda t:(0,curve((0,-1.4),(7,-2.6),(9,-2.4),(13,-.2),(27,0))(t),0);a.go(0,5,-1.6)
    HITS.append((14,strike(a,b,14,'Right',D=6.6,off=(0,.35,0),p=.01,lead=5,knock=0,hold=2.5),2.2))
    a.free=15;a.go(15.2,21.5,7.8);a.lay+=[('RightUpLeg',Z3,curve((15.5,0),(18,60),(21,22))),('RightLeg',Z3,curve((15.5,0),(17.6,-72),(21,-4))),('LeftUpLeg',Z3,curve((16,0),(21,-24))),('LeftArm',Z3,curve((17,0),(22,52))),('RightForeArm',Z3,curve((17.5,0),(22,-34))),('LowerBack',Z3,curve((18,0),(22,20))),('Neck',Z3,curve((18,0),(22,14))),('RightArm',Z3,lambda t:-58*sm(lin(t,16,20))),('LowerBack',Z3,lambda t:-30*sm(lin(t,15,18.5))),('Neck',Z3,lambda t:18*sm(lin(t,15,18.5))),('all',Y3,lambda t:34*sm(lin(t,15.5,20))),('LeftUpLeg',Z3,lambda t:20*math.sin(math.pi*lin(t,15.5,21)))]
    b.lay+=[('Neck',Z3,lambda t:-56*sm(lin(t,13.4,16))),('Neck',Y3,lambda t:-38*sm(lin(t,13.4,16))),('Spine1',Z3,lambda t:-28*sm(lin(t,15,18))),('LowerBack',Z3,lambda t:-24*sm(lin(t,16,20))),('LeftArm',Z3,lambda t:62*sm(lin(t,16,21))+40*math.sin(lin(t,16,22)*5)),('RightArm',Z3,lambda t:50*sm(lin(t,17,22))-46*math.sin(lin(t,17,23)*5)),('LeftForeArm',Z3,lambda t:44*math.sin(lin(t,16,22)*6)),('LeftUpLeg',Z3,lambda t:-34*sm(lin(t,18,22))),('RightUpLeg',Z3,lambda t:-16*sm(lin(t,19,22))),('all',Z3,lambda t:-54*sm(lin(t,17,24)))]
    b.shift=lambda t:(1.6*sm(lin(t,15.5,18)),0,0);b.free=16;b.go(16.3,25,31);b.air=lambda t:max(0,t-18)*.8;return a.reset(),b.reset()
LAND=9
def flight():
    """thrown backwards, hits shoulders first, goes heels over head, slams down on the chest and ploughs to a stop"""
    b=Move(Bb,-1).clip(B13,[(0,1384),(60,1396)],1326,'RightHand');b.lock=False;L=LAND;c=curve
    b.lay+=[('all',Z3,c((0,-66),(3,-76),(6,-92),(L,-112),(L+2,-134),(L+4,-176),(L+6,-222),(L+8,-256),(L+10,-274),(L+12,-266),(L+15,-270),(40,-270))),
     ('Neck',Z3,c((0,-34),(4,-24),(L-1,2),(L+1,46),(L+4,52),(L+7,20),(L+10,2),(L+12,-14),(L+16,-22),(40,-14))),('Spine1',Z3,c((0,-24),(5,-14),(L,14),(L+2,34),(L+5,34),(L+8,2),(L+11,-10),(L+15,-4),(40,2))),('LowerBack',Z3,c((0,-14),(5,-8),(L,8),(L+3,24),(L+6,22),(L+9,-4),(L+12,-8),(L+16,2),(40,2))),
     ('LeftArm',Z3,c((0,84),(5,60),(L,30),(L+3,64),(L+6,20),(L+9,-56),(L+12,-86),(L+16,-104),(40,-106))),('RightArm',Z3,c((0,70),(5,84),(L+1,44),(L+4,40),(L+7,0),(L+10,-68),(L+13,-88),(40,-96))),
     ('LeftUpLeg',Z3,c((0,-30),(4,-44),(L,-30),(L+2,-62),(L+5,-78),(L+7,-40),(L+10,10),(L+12,-14),(L+14,6),(L+17,24),(40,24))),('RightUpLeg',Z3,c((0,-32),(5,-62),(L+1,-52),(L+3,-86),(L+6,-104),(L+8,-70),(L+11,-14),(L+13,-40),(L+16,0),(L+19,6),(40,6))),
     ('LeftLeg',Z3,c((0,-8),(L,10),(L+3,40),(L+6,46),(L+9,10),(L+11,46),(L+15,4),(L+19,-44),(40,-46))),('RightLeg',Z3,c((0,4),(L+1,24),(L+4,30),(L+7,34),(L+10,0),(L+12,40),(L+17,10),(L+21,-34),(40,-36))),('all',X3,c((0,0),(L,6),(L+6,22),(L+11,12),(L+16,4),(40,4)))]
    b.air=lambda t:max(0,4.6-(max(t,0)/L)**1.7*4.6) if t<L else 1.0*math.sin((t-L-1)/7*math.pi) if L+1<t<L+8 else 2.6*math.sin((t-L-10)/4*math.pi) if L+10<t<L+14 else 0
    fl=lambda a_,k,p:(lambda t:a_*math.sin(t*1.45+p)*(1-sm(lin(t,L-1,L+3)))*k)
    b.lay+=[('LeftArm',Z3,fl(46,1,0)),('LeftForeArm',Z3,fl(38,1,-1.1)),('RightArm',Z3,fl(-50,1,.6)),('RightForeArm',Z3,fl(-40,1,-.6)),('LeftUpLeg',Z3,fl(18,1,1.6)),('LeftLeg',Z3,fl(30,1,.4)),('RightUpLeg',Z3,fl(-15,1,1.9)),('RightLeg',Z3,fl(-26,1,.8)),('Neck',Z3,fl(18,1,-.8)),('all',X3,fl(12,1,.3)),('Spine1',Z3,lambda t:9*math.sin(lin(t,L+12,L+17)*math.pi)-5*sm(lin(t,L+14,L+18))),('Neck',Y3,lambda t:34*sm(lin(t,L+12,L+16)))]
    b.rest=[('Left',lambda t:sm(lin(t,L+7,L+11)),(-13,-.45,2.2)),('Right',lambda t:sm(lin(t,L+8,L+12)),(-10.2,-.45,-5.6)),('Left',lambda t:sm(lin(t,L+10,L+14)),(10.5,-.5,1.9)),('Right',lambda t:sm(lin(t,L+12,L+17)),(5.6,-.45,-5.4))]
    b.lay+=[('LeftFoot',Z3,lambda t:46*sm(lin(t,L+10,L+14))),('RightFoot',Z3,lambda t:46*sm(lin(t,L+12,L+17)))];return None,b
def after():
    a=Move(A,1).clip(B14,[(0,4402),(44,4428)],4446,'LeftHand');dn=lambda t:.5+.5*sm(lin(t,4,14));br=lambda t:math.sin(t/3.3)*(1-.35*t/40)
    a.lay+=[('LowerBack',Z3,lambda t:-7+6*br(t)+5*dn(t)),('Spine1',Z3,lambda t:-6+7*br(t-2)+5*dn(t)),('Neck',Z3,lambda t:7-7*br(t-4)-6*dn(t)),('LeftArm',Z3,lambda t:3*br(t-3)-24*dn(t)),('RightArm',Z3,lambda t:3*br(t-3)-36*sm(lin(t,7,19))),('LeftForeArm',Z3,lambda t:-26*dn(t-3)),('RightForeArm',Z3,lambda t:-26*dn(t-4))]
    a.lay+=[('LeftShoulder',X3,lambda t:-12),('RightShoulder',X3,lambda t:12)]
    a.shift=lambda t:(.3*br(t-1)-.3*dn(t),.26*br(t)-.2,0);return a,None
# ---------------------------------------------------------------- effects drawn on the finished 1080p frame
class Pen:
    def __init__(s,img): s.h,s.w=img.shape[:2];s.sf=skia.Surface(s.w,s.h);s.c=s.sf.getCanvas()
    def poly(s,P,col,al=1.,smooth=False):
        p=spath(np.array(P,float),None,True) if smooth else skia.Path();
        if not smooth: p.addPoly([skia.Point(*map(float,q)) for q in P],True)
        s.c.drawPath(p,skia.Paint(Color=skia.Color(*col,int(255*al)),AntiAlias=True))
    def circ(s,x,y,r,col): s.c.drawCircle(float(x),float(y),float(r),skia.Paint(Color=skia.Color(*col),AntiAlias=True))
    def over(s,img): p=s.sf.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32);k=p[...,3:]/255;return img*(1-k)+p[...,2::-1]*k
def star(p,x,y,r,seed,col=(255,252,240),n=11,inner=.30):
    R=random.Random(seed);P=[]
    for i in range(2*n): a=math.pi*i/n+R.uniform(-.1,.1);d=r*(R.uniform(.6,1.4) if i%2==0 else inner);P.append((x+math.cos(a)*d,y+math.sin(a)*d))
    p.poly(P,col)
def rays(p,x,y,n,r0,seed,col=(255,255,255),al=.85,w=.010):
    R=random.Random(seed)
    for _ in range(n): a=R.uniform(0,2*math.pi);r=r0*R.uniform(.8,1.5);q=w*R.uniform(.3,1);p.poly([(x+math.cos(a)*r,y+math.sin(a)*r),(x+math.cos(a-q)*2600,y+math.sin(a-q)*2600),(x+math.cos(a+q)*2600,y+math.sin(a+q)*2600)],col,al)
def puff(p,x,y,s,seed,lit=(221,209,176),dk=(183,167,131)):
    R=random.Random(seed);q=[(R.uniform(-1,1)*1.1,-abs(R.gauss(0,.38)),R.uniform(.36,.68)) for _ in range(7)]
    for a,b,r in q: p.circ(x+a*s,y+b*s*.8,r*s,dk)
    for a,b,r in q: p.circ(x+a*s-s*.06,y+b*s*.8-s*.17,r*s*.88,lit)
def spit(p,x,y,f,seed,dirx=1,n=12,col=(240,246,250)):
    R=random.Random(seed)
    for _ in range(n):
        a=R.uniform(-.95,.75);v=R.uniform(16,52);X_,Y_=x+dirx*math.cos(a)*v*f,y+math.sin(a)*v*f+1.5*f*f;l=max(3,22-f*2);t=math.atan2(math.sin(a)*v+3*f,dirx*math.cos(a)*v);w=max(1.2,4.6-f*.35);p.poly([(X_-math.cos(t)*l,Y_-math.sin(t)*l),(X_-math.sin(t)*w,Y_+math.cos(t)*w),(X_+math.cos(t)*w,Y_+math.sin(t)*w),(X_+math.sin(t)*w,Y_-math.cos(t)*w)],col)
def shake(f,at,amp=.026,n=14):
    if not at<=f<at+n: return 0,0
    k=1-(f-at)/n;s=1 if (f-at)%2==0 else -1;return s*amp*1920*k**1.6,-s*amp*1080*.55*k**1.6
INFO=lambda:json.load(open(TEX+'h_plates.json'))
LAY={}
def layers(n):
    have=INFO()
    if n not in have: n='meadow'
    if n not in LAY:
        L=[]
        for k,p in(('sky',.03),('far',.16),('near',.8),('front',1.25)):
            f=TEX+f'h_{n}_{k}.'+('jpg' if k=='sky' else 'png')
            if os.path.exists(f): im=cv2.imread(f,-1);L.append((k,p,im))
        LAY[n]=(have[n]['horizon'],L)
    return LAY[n]
def crest(n,g,x):
    """how far below the horizon the grass edge sits in the part of the plate this view shows"""
    hz,L=layers(n)
    for k,p,im in L:
        if k=='near': h0,w0=im.shape[:2];ix=(int((x*p/g)%w0)+np.arange(0,int(1920/g),8))%w0;return float(np.percentile((im[:,ix,3]>128).argmax(0),93)-hz*h0)
    return 0.
def backdrop(n,g,hy,x,turnx,streak=0,skip=(),lift=0.,front=None,W=1920,H=1080):
    """stack the painted layers with the horizon at row hy; near layers slide faster than far ones"""
    hz,L=layers(n);out=None
    for k,p,im in L:
        if k in skip: continue
        h0,w0=im.shape[:2];hy_=hy;hy=hy-(lift if k=='near' else 0);g2=max(g,hy/(hz*h0)*1.001) if k=='sky' else g;x0=((x*p+turnx)/g2)%w0 if k!='front' or front is None else (front[0]+((x-front[1])*p+turnx)/g2)%w0;cw=int(W/g2)+3;ix=(int(x0)+np.arange(cw))%w0;y0=hz*h0-hy/g2;ya=int(np.clip(math.floor(y0),0,h0-2));yb=int(np.clip(math.ceil(y0+H/g2)+2,ya+2,h0));c=im[ya:yb][:,ix].astype(np.float32)
        if streak and k!='sky': c=cv2.blur(c,(int(streak*(.35 if k=='far' else 1.))|1,1))
        c=cv2.warpAffine(c,np.float32([[g2,0,-(x0-int(x0))*g2],[0,g2,(ya-y0)*g2]]),(W,H),flags=cv2.INTER_AREA if g2<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);hy=hy_
        if c.shape[2]==4 and out is not None: a=c[...,3:]/255;out=out*(1-a)+c[...,:3]*a
        else: out=c[...,:3]
    return out
class Shot:
    def __init__(s,**k): s.__dict__.update(dict(t0=0,step=1,cam2=lambda f:(0,0,1),bg='meadow',g=.62,x0=0,run=None,streak=0,skip=(),front=None,rise=.34,fx=lambda *a:None,face=lambda f:{},neg=(),drawn=None,shadow=1,lw=.70,roll=0,dash=None,under=None,os=1.2,sun=SUN,stop=None),**k)
    def tm(s,f):
        """hit-stop: time stands still for a moment on the big ones"""
        if s.stop is None: return f
        a,n=s.stop;return f if f<=a else max(a,f-n)
def fxup(p,f,pr,m):
    """the uppercut leaves one clean swoosh behind the fist"""
    if 31<=f<=34 and f!=33:
        n=12;t1=min(f,35.2);t0=max(30.2,f-2.6);T=np.linspace(t0,t1,n+1);C=np.array([pr(m[1].joint(t,'LeftHandFinger1')) for t in T],float);d=np.gradient(C,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;nn=np.stack([-d[:,1],d[:,0]],1);k=1-lin(f,34.5,37)
        for sc,off,c,al in((1.,0,(120,112,140),.55*k),(.55,8,(196,190,214),.7*k),(.16,-20,(255,255,255),.9*k)):
            w=np.linspace(0,1,n+1)**.8*46*sc;E=C+nn*off*np.linspace(0,1,n+1)[:,None];p.poly([tuple(x) for x in E+nn*w[:,None]]+[tuple(x) for x in (E-nn*w[:,None])[::-1]],c,al)
    auto(p,f,pr,m)
def auto(p,f,pr,m):
    """sparks and spit for whatever landed"""
    for t,P,k in HITS:
        u=f-t;x,y=pr(P);un=np.linalg.norm(pr(P+[0,1.,0])-pr(P))
        if u<0 or u>=2: pass
        elif u==0: star(p,x,y,un*1.25*k**.6,int(t)+3,n=8,inner=.34)
        else: star(p,x,y,un*.8*k**.6,int(t)+9,n=6,inner=.22)
        if 1<=u<11: spit(p,x,y,u*.9,11+t,1 if P[0]>m[0].joint(t,'Head')[0]-.5 and t!=33 and t!=45 else -1,int(8*k))
def jolt(f):
    x=y=0
    for t,P,k in HITS: a,b=shake(f,t,.017*k,int(4+3*k));x+=a;y+=b
    return x,y
mid=lambda m,f,n='Hips':(m[0].joint(f,n)+m[1].joint(f,n))/2
def smooth(fn,f,r=3): return np.mean([fn(f+i) for i in range(-r,r+1)],0)
SH={}
f0=lambda f:dict(A=('set','set'),B=('set','set'))
SH['1wide']=Shot(n=12,mk=idle,step=2,eye=lambda m,f:np.array([-12.6,4.9,27.]),look=lambda m,f:np.array([-.4,8.3,.3]),fov=38,roll=5,bg='coast',g=.66,x0=560,front=5640,face=f0)
SH['2eyesA']=Shot(n=8,mk=stare,step=2,eye=lambda m,f:m[0].joint(6,'Head')+[15,.1,5.5],look=lambda m,f:m[0].joint(6,'Head')+[0,.22,.2],fov=12,bg='close',g=.8,x0=1500,cam2=lambda f:(-20+5*f,0,1.0+.012*f),face=lambda f:dict(A=('set','set' if f<4 else 'grit')),drawn=lambda f:0.,shadow=0,only='A')
SH['3eyesB']=Shot(n=6,mk=glare,step=2,eye=lambda m,f:m[1].joint(6,'Head')+[-15,-.4,6.5],look=lambda m,f:m[1].joint(6,'Head')+[-.2,.22,.1],fov=12.5,bg='close',g=.8,x0=3600,cam2=lambda f:(20-5*f,0,1.0+.012*f),face=lambda f:dict(B=('set','set') if f<2 else ('set','grit')),drawn=lambda f:0.,shadow=0,only='B')
def fxd(p,f,pr,m):
    for i in range(12):
        t=f-i*.8
        if t<0: continue
        if i%3==0: R=random.Random(i);x,y=pr(np.array([-3.,0,R.uniform(-1,2)]));impact.dust(p,x-t*150,y+8,95,int(t),i)
def strokes(p,f,k,pr):
    """the ground rushing by, drawn as long flat strokes"""
    if k<=.02: return
    R=random.Random(int(f)*7+1);y0=pr(np.array([0,0,-14.]))[1]
    for i in range(int(46*k)):
        u=R.random()**.8;y=y0+(1090-y0)*u;x=R.uniform(-500,1900);l=R.uniform(260,900)*(.5+u)*k;h=(1.5+9*u)*R.uniform(.5,1.2);p.poly([(x,y),(x+l*.25,y-h),(x+l,y-h*.15),(x+l*.7,y+h*.6)],R.choice([(150,178,134),(128,154,118),(118,144,112),(178,202,152)]),.9)
SH['4dash']=Shot(n=12,mk=dash,dash=lambda f:.45+.05*f,eye=lambda m,f:np.array([13-.5*f,5.2,27-.7*f]),look=lambda m,f:np.array([1.8,7.4+.17*f,0]),fov=31,roll=-5,bg='track',g=.7,run=lambda f:150*f+4*f*f,streak=0,drawn=lambda f:float(np.interp(f,[0,3,8,12],[14,24,30,28])),under=lambda p,f,pr,m:strokes(p,f,1,pr),skip=('front',),cam2=lambda f:(-330+40*f+((f%2)*2-1)*5,0,1.+.012*f),fx=fxd,face=lambda f:dict(A=('set','grit' if f<5 else 'open')),only='A')
fc=lambda f:dict(A=('hit','open') if 33<=f<40 or 45<=f<54 else ('set','open' if any(0<=f-t<3 for t in(5,12,19,27)) else 'grit'),B=('hit','open') if any(0<=f-t<5 for t in(5,12)) or 19<=f<24 else ('set','open' if any(0<=f-t<4 for t in(33,45)) else 'grit'))
hx=lambda m,i,f,n='Head':smooth(lambda q:m[i].joint(q,n),f,2)
SH['5combo']=Shot(rise=.1,n=11,t0=-2,mk=trade,eye=lambda m,f:np.array([hx(m,1,f)[0]-10.5,6.2,24-.5*f]),look=lambda m,f:np.array([hx(m,1,f)[0]-3.0,10.9,0]),fov=34,roll=-8,bg='coast',g=.7,x0=900,run=lambda f:26*f,cam2=lambda f:(*jolt(f-2),1.),fx=auto,face=fc)
SH['5reverse']=Shot(n=13,mk=trade,t0=9,eye=lambda m,f:np.array([hx(m,1,f)[0]+7.5,12.2-.12*(f-9),13.5]),look=lambda m,f:np.array([hx(m,0,f)[0]+2.6,12.8,.2]),fov=36,roll=8,bg='coast',g=.8,x0=1500,run=lambda f:-22*f,cam2=lambda f:(*jolt(f+9),1.+.004*f),fx=auto,face=fc)
SH['6upper']=Shot(rise=.2,n=17,mk=trade,t0=22,eye=lambda m,f:smooth(lambda q:mid(m,q),f)*[1,0,0]+[8,5.4+.12*(f-22),25],look=lambda m,f:smooth(lambda q:mid(m,q),f)*[1,0,0]+[.2,9.6+2.6*sm(lin(f,28,35)),0],fov=31,roll=-8,bg='cove',g=.7,x0=2750,neg=(33,),cam2=lambda f:(*jolt(f+22),1.+.03*sm(lin(f,8,12))),fx=fxup,face=fc)
def fxk(p,f,pr,m):
    auto(p,f,pr,m)
    for i in range(14):
        b=50+i*.55;t=f-b
        if t<0: continue
        if i%3==0: R=random.Random(i);x,y=pr(m[0].joint(b,'Hips')*[1,0,0]+[-.5,0,R.uniform(-.5,2)]);impact.dust(p,x+t*9,y+10,80*R.uniform(.8,1.2),int(t),i)
SH['7kick']=Shot(n=14,mk=trade,t0=39,eye=lambda m,f:np.array([smooth(lambda q:mid(m,q),f,4)[0]-1,4.9,37-.25*(f-39)]),look=lambda m,f:np.array([smooth(lambda q:mid(m,q),f,4)[0],9.2,0]),fov=28,roll=4,bg='coast',g=.66,x0=2900,cam2=lambda f:(jolt(f+39)[0]+shake(f,6,.016,12)[0],jolt(f+39)[1]+shake(f,6,.016,12)[1],1.02),fx=fxk,face=fc)
fx_=lambda f:-7.2+.25*min(f,9)+2.6*sm(lin(f,9,14))+15.*lin(f,16.,22)**1.2
def fxf(p,f,pr,m):
    if f<8: R=random.Random(5);x,y=pr(m[0].joint(f,'LeftFoot')*[1,0,1]);impact.dust(p,x-20-f*14,y+10,95,int(f)+2,5)
    if 9<=f<14: x,y=pr(m[1].joint(13,'Head')+[0,.6,0]);rays(p,x,y,26,620,f,al=.55,w=.007)
    auto(p,f,pr,m)
SH['8finish']=Shot(rise=.12,n=25,mk=finish,stop=(14,3),eye=lambda m,f:np.array([fx_(f)+3,5.,37-.42*min(f,14)]),look=lambda m,f:np.array([fx_(f),9.4+1.3*sm(lin(f,8,14))-1.9*sm(lin(f,16,20)),0]),fov=30,roll=7,os=1.25,bg='bluff',g=.72,x0=600,front=2560,neg=(14,),cam2=lambda f:(*shake(f,15,.017,10),1.+.05*sm(lin(f,14,16))),fx=fxf,face=lambda f:dict(A=('set','grit' if f<11 else 'open'),B=('hit','open') if f>=14 else ('set','grit')))
def fxu(p,f,pr,m):
    strokes(p,f,1-lin(f,LAND+6,LAND+15),pr)
    for h_,sz in((LAND,1.25),(LAND+10,.8)):  # cracks run out from where he hit, flattened by the view
        if f>=h_:
            run=SH['9flight'].run;x0,y0=pr(np.array([0,0,1.2]));x0-=run(f)-run(h_);R=random.Random(h_);g_=min(1,.55+.25*(f-h_))
            for i in range(9):
                a=math.pi*(i+.5)/9*1.9+R.uniform(-.2,.2)-.4;L_=R.uniform(260,520)*sz*g_;P=[(x0,y0+14)];q=R.uniform(8,13)
                for k in range(1,6): P.append((x0+math.cos(a)*L_*k/5+R.uniform(-16,16),y0+14+math.sin(a)*L_*k/5*.26+R.uniform(-9,9)))
                U=[(x,y-q*(1-k/5.)*.6) for k,(x,y) in enumerate(P)];D_=[(x+4,y+q*(1-k/5.)) for k,(x,y) in enumerate(P)];p.poly(U+D_[::-1],(98,88,86))
    if f>=LAND+1:  # the ground is torn open behind him: a dark furrow with clods along its lip
        run=SH['9flight'].run;b=LAND+1;x0,y=pr(np.array([0,0,1.2]));back=min(run(f)-run(b),2600.);R=random.Random(3);n=26;xs=[x0+60-(back+90)*i/n for i in range(n+1)];w=[(16+26*math.sin(min(1,i/n*4)*math.pi/2))*min(1,(n-i)/5+.05,i/2.5+.05) for i in range(n+1)];j=lambda i,k:random.Random(int((xs[i]+run(f))//45)*7+k).uniform(.55,1.35)
        U=[(xs[i],y+16-w[i]*j(i,1)) for i in range(n+1)];D_=[(xs[i],y+16+w[i]*j(i,2)*.9) for i in range(n+1)];p.poly(U+D_[::-1],(152,126,106));p.poly(U+[(xs[i],y+16-w[i]*j(i,1)*.25) for i in range(n,-1,-1)],(116,96,88))
    for i in range(11):
        b=LAND+i*1.7;t=f-b
        if t<0: continue
        R=random.Random(i);x,y=pr(np.array([R.uniform(-2.5,2.5),0,R.uniform(-.6,1.8)]));impact.dust(p,x-t*58*(1-.55*lin(f,18,27)),y+12,R.uniform(150,215)*(1.35 if i in(0,6) else 1.),int(t),i,.8)
    for i in range(3):
        t=f-LAND-14
        if t>=0: x,y=pr(np.array([-3.5+3.6*i,0,1.4]));impact.dust(p,x-t*24,y+14,[330,430,320][i],int(t),i+60,.8)
def fxl(p,f,pr,m):
    x0=pr(np.array([0,0,1.]))
    for h_,q_ in((LAND,150),(LAND+10,105),(LAND+14,200)):
        if h_<=f<h_+16: impact.debris(p,x0[0]-(f-h_)*22,x0[1],q_,int(f-h_),h_,-58)
    for i,(px,ln,sz) in enumerate(((-6.5,-1,300),(-2.5,-.6,240),(3.,.6,240),(7.,1,300))):  # second slam throws fresh dust out both ways, in front of him
        t=f-LAND-14
        if t>=0: x,y=pr(np.array([px,0,3.2]));impact.dust(p,x+ln*t*26-t*14,y+16,sz,int(t),i+80,ln)
def cam7(f): a=shake(f,LAND,.016,8);b=np.add(shake(f,LAND+10,.010,3),shake(f,LAND+14,.024,7));return a[0]+b[0]-120*(1-sm(lin(f,0,7))),a[1]+b[1],1+.05*sm(f/30)
SH['9flight']=Shot(n=27,mk=flight,dash=lambda f:.85 if f<LAND else .5*(1-lin(f,LAND,LAND+9)),eye=lambda m,f:np.array([-2,4.6,38]),look=lambda m,f:np.array([0,1.2*(1-sm(lin(f,3,9))),0])+np.array([0,7.,0]),fov=24,bg='track',g=.7,x0=0,run=lambda f:(f*120 if f<LAND else LAND*120+(f-LAND)*92-max(0,f-LAND)**2*2.2),streak=0,skip=('front',),cam2=cam7,fx=fxl,under=fxu,face=lambda f:dict(B=('hit','open' if f<LAND+4 else 'grit')),only='B')
def fxe(p,f,pr,m):
    for i in range(5): R=random.Random(i+40);impact.dust(p,R.uniform(0,1900)-f*R.uniform(3,7),1105,R.uniform(110,170),min(13,int(3+f*.45)),i)
SH['Aend']=Shot(n=18,mk=after,step=2,eye=lambda m,f:m[0].joint(8,'Head')+[17,-4.2,7],look=lambda m,f:m[0].joint(8,'Head')+[0,-1.7,0],fov=23,bg='low',g=.66,x0=2600,cam2=lambda f:(0,-14*f/30,1+.08*sm(f/30)),face=lambda f:dict(A=('set','open' if f<5 else 'grit' if f<13 else 'set')),drawn=lambda f:-5.,only='A',shadow=0)
ORDER=list(SH);GV=np.array([[-400,0,-400],[-400,0,400],[400,0,400],[400,0,-400.]])
def frame(S,sh,m,f,cache):
    W,H=1920,1080;k=f-f%sh.step;t=sh.tm(k)+sh.t0;eye,look=np.array(sh.eye(m,t),float),np.array(sh.look(m,t),float);neg=t in sh.neg and sh.tm(k)==k
    if cache.get('k')!=(t,neg):
        F=sh.face(t);V=[]
        for i,(mv,n) in enumerate(zip(m,'AB')):
            if mv is None or getattr(sh,'only',n)!=n: S.hide(n);S.hide(n+'h');continue
            a=mv.pose(t);a.expr,a.mouth=F.get(n,('set','set'))
            if sh.drawn:  # the close-up head is a drawing: fold the model's own away behind it
                w=a.h.W[:NB,a.head]>.5;c_=a.G[a.head]-a.M@np.array([0,.05,.25]);a.P=a.P.copy();a.P[:NB][w]=c_+(a.P[:NB][w]-c_)*.05;a.P[NB:]=c_
            a.put(S);V.append(a);sh.drawn and S.hide(n+'h')
        if sh.shadow: S.put('ground',GV,[(0,1,2,3)],np.tile([0,1.,0],(4,1)),GV,np.tile([0,99.,0],(4,1)))
        else: S.hide('ground')
        d=S.shoot(eye,look,math.degrees(2*math.atan(math.tan(math.radians(sh.fov/2))*sh.os)),sh.roll,sh.sun);cache['feet']=[]
        for a in V:
            for sd in('Left','Right'):
                w=np.flatnonzero(a.h.W[:NB,[a.h.names.index(sd+'Foot'),a.h.names.index(sd+'ToeBase')]].sum(1)>.5) if sd+'ToeBase' in a.h.names else np.flatnonzero(a.h.W[:NB,a.h.names.index(sd+'Foot')]>.5);Q=a.P[w];lo=Q[:,1].min();q=Q[Q[:,1]<lo+.35];cache['feet'].append((lo,q.mean(0),q.min(0),q.max(0)))
        cache['head']=[(a.n,a.G[a.head].copy(),a.mouth) for a in V];cache.update(k=(t,neg),L=ink(S,d,V,sh.sun,sh.lw*1.14/sh.os,((8,7,10),(250,250,250)) if neg else None),sh=S.shadow if sh.shadow else None)
    dx,dy,z=sh.cam2(f)[:3];s=sh.os*z*W/S.w;M=np.array([[s,0,W/2+dx-S.w/2*s],[0,s,H/2+dy-S.h/2*s]]);M2=M.copy()*2;lay=lambda x:cv2.resize(cv2.warpAffine(x,M2,(2*W,2*H),flags=cv2.INTER_LINEAR),(W,H),interpolation=cv2.INTER_AREA)
    pr=lambda P:(M@np.r_[S.project(P)[:2],1])
    if neg:
        img=np.full((H,W,3),8,np.float32);p=Pen(img);x,y=pr([q for q in HITS if q[0]==t][0][1]);rays(p,x,y,74,430,f,al=1,w=.012);img=p.over(img)
    else:
        fw=(look-eye);yaw=math.atan2(-fw[0],-fw[2]);dist=np.linalg.norm(fw);pit=math.atan2(fw[1],math.hypot(fw[0],fw[2]));F_=S.foc*s;hy=H/2+dy+math.tan(pit)*F_;px=F_/dist
        ey0=np.array(sh.eye(m,sh.t0),float);xr=sh.x0*1.25+ey0[0]*px*.5
        if 'crest' not in cache: cache['crest']=crest(sh.bg,sh.g*1.02,xr)
        lift=max(0.,cache['crest']*sh.g*z*1.02-sh.rise*F_*eye[1]/math.hypot(fw[0],fw[2])) if sh.shadow else 0.
        img=backdrop(sh.bg,sh.g*z*1.02,hy,sh.x0*1.25+eye[0]*px*.5-dx+(sh.run(f)*1.25 if sh.run else 0),-yaw*F_*.35,sh.streak,sh.skip,lift,(sh.front,xr) if sh.front is not None else None)
        if sh.roll: c=cv2.getRotationMatrix2D((W/2,H/2),sh.roll,1.0+abs(sh.roll)*.021);img=cv2.warpAffine(img,c,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if sh.dash and sh.dash(f)>0: img=np.asarray(impact.dash(img.astype(np.float32),sh.dash(f),0,f),np.float32)
        if cache['sh'] is not None: q=cv2.GaussianBlur(lay(cache['sh']),(0,0),.8)[...,None]*.72;img=img*(1-q)+np.array([74,100,78.])*q
    if sh.shadow and not neg:  # a dark patch right under every sole that touches the grass
        p=Pen(img)
        for lo,c0,mn,mx in cache['feet']:
            q=1-lin(lo,.5,2.2)
            if q>0: y=min(lo,.25)+.06;g_=[pr(np.array([c0[0]+math.cos(a)*(mx[0]-mn[0]+1.5)*.5*q,y,c0[2]+math.sin(a)*(mx[2]-mn[2]+1.3)*.5*q])) for a in np.linspace(0,2*np.pi,28,False)];p.poly([(x_[0],x_[1]) for x_ in g_],(70,96,72),.95)
        img=p.over(img)
    if sh.under and not neg: p=Pen(img);sh.under(p,t,pr,m);img=p.over(img)
    L=lay(cache['L']);img=img*(1-L[...,3:]/255)+L[...,2::-1]
    if sh.drawn:
        for n,G_,mo in cache['head']: u=pr(G_);px=S.foc*s/np.linalg.norm(G_-S.eye);os.environ.get('KEYS') and print('KEY',n,f,u,px,flush=True);img=drawn.draw(img,n,mo,k,drawn.place(n,u,px,sh.drawn(f)),min(1.6,.6+.12*f))
    if not neg: p=Pen(img);sh.fx(p,t,pr,m);img=p.over(img)
    return np.clip(img,0,255).astype('u1')
if __name__=='__main__':
    # fight.py outdir width shot[:f,f..] ...   or   fight.py outdir width all part parts
    o,w=sys.argv[1],int(sys.argv[2]);os.makedirs(o,exist_ok=True);S=Stage(w,w*9//16);st=0;job=[];part,parts=(int(sys.argv[4]),int(sys.argv[5])) if sys.argv[3]=='all' else (0,1);want={a.split(':')[0]:a.partition(':')[2] for a in sys.argv[3:]}
    tot=sum(SH[n].n for n in ORDER)
    for n in ORDER:
        for f in range(SH[n].n): job.append((n,f,st+f))
        st+=SH[n].n
    if sys.argv[3]=='all': job=job[tot*part//parts:tot*(part+1)//parts]
    else: job=[j for j in job if j[0] in want and (not want[j[0]] or str(j[1]) in want[j[0]].split(','))]
    cur=None;t=time.time()
    for n,f,g in job:
        if cur!=n: m=SH[n].mk();cache={};cur=n
        cv2.imwrite(f'{o}/{g:04d}.jpg',frame(S,SH[n],m,f,cache),[1,95])
    print('done',len(job),round(time.time()-t),tot)
