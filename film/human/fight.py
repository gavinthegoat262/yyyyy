"""Test fight with two original human characters. Real recorded boxing drives the bodies; timing, reactions, camera and effects follow the frame study."""
import sys,os,time,random
from ink3d import *;from stage import Stage
import ink3d
SUN=(-.45,.85,.55);SD='/home/user/yyyyy/film/tex/plate_%s.jpg';B14=Bvh('14_01');B13=Bvh('13_17')
Y=lambda d:axis([0,1,0],d)
sm=lambda t:(lambda u:u*u*(3-2*u))(min(max(t,0),1));lin=lambda f,a,b:min(max((f-a)/(b-a),0),1)
def pulse(f,at,peak,rise=1,fall=10):
    """reaction curve: snaps to the peak, then eases back with a small overshoot"""
    if f<at: return 0.
    if f<at+rise: return peak*(f-at+1)/(rise+1)
    u=(f-at-rise)/fall;return peak*math.exp(-u*2.2)*math.cos(u*2.4) if u<3 else 0.
class Move:
    """a stretch of recording, retimed by (film frame, recording frame) pairs, turned so that a chosen punch travels along +x or -x"""
    def __init__(s,a,b,keys,ref,hand,face,at=(0,0),yaw=0):
        s.a,s.b,s.k,s.at,s.lay,s.air,s.drift,s.shift,s.lock,s.free=a,b,np.array(keys,float),np.array([at[0],0,at[1]],float),[],None,None,None,True,999;s.feet=None;s.lc={};s.a.h.bind(b);s.scale=a.h.scale
        Q,r=pose(b,a.h,ref);G=a.h.joints(Q,r);v=G[a.h.names.index(hand)]-G[a.head];s.Y=Y(np.degrees(math.atan2(v[2],v[0]))+(0 if face>0 else 180)+yaw);s.r0=r*[1,0,1]
    def reset(s): s.feet=None;s.lc={};return s
    def raw0(s,f):
        h=s.a.h;h.bind(s.b);m=np.interp(f,s.k[:,0],s.k[:,1]);Q,r=pose(s.b,h,m);Q=np.einsum('ij,njk->nik',s.Y,Q);r=s.Y@(r-s.r0)
        for bone,ax,fn in s.lay:
            d=fn(f)
            if abs(d)<.05: continue
            R=axis(ax,d);j=0 if bone=='all' else h.names.index(bone);kids=[j]
            for i in range(len(h.names)):
                if h.par[i] in kids and i not in kids: kids.append(i)
            Q[kids]=np.einsum('ij,njk->nik',R,Q[kids])
        return Q,r+s.at/s.scale+(0 if s.drift is None else np.array(s.drift(f))/s.scale)
    def plan(s):
        """decide where each foot is planted: it stays nailed down until the body has moved on, then lifts and steps"""
        h=s.a.h;F=np.arange(-6,s.k[-1,0]+1);s.feet={}
        J=[h.joints(*s.raw0(f)) for f in F]
        for sd in('Left','Right'):
            P=np.array([g[h.names.index(sd+'Foot')] for g in J])[:,[0,2]];T=np.zeros((len(F),3));i=0;an=P[0].copy();n=4;hold=0
            while i<len(F):
                if np.linalg.norm(P[i]-an)>1.15 and hold>1:
                    to=P[min(i+n+3,len(F)-1)]
                    for k in range(n):
                        if i+k<len(F): u=(k+1)/n;q=an+(to-an)*(u*u*(3-2*u));T[i+k]=[q[0]-P[i+k][0],.85*math.sin(u*math.pi)*min(1,np.linalg.norm(to-an)/1.6),q[1]-P[i+k][1]]
                    an=to.copy();i+=n;hold=0
                else: T[i]=[an[0]-P[i][0],0,an[1]-P[i][1]];i+=1;hold+=1
            s.feet[sd]=(F,T)
    def raw(s,f):
        Q,r=s.raw0(f);h=s.a.h
        if not s.lock: return Q,r if s.shift is None else r+np.array(s.shift(f))/s.scale
        if s.feet is None: s.plan()
        w=1-sm(lin(f,s.free-1,s.free+3));G0=h.joints(Q,r);r=r+(0 if s.shift is None else np.array(s.shift(f))/s.scale);G=h.joints(Q,r);ix=h.names.index
        for sd in('Left','Right'):
            F,T=s.feet[sd];d=np.array([np.interp(f,F,T[:,c]) for c in range(3)])*w;H,K_,A_=G[ix(sd+'UpLeg')],G[ix(sd+'Leg')],G[ix(sd+'Foot')];t=G0[ix(sd+'Foot')]*w+A_*(1-w)+d;l1,l2=np.linalg.norm(K_-H),np.linalg.norm(A_-K_);u=t-H;R=np.linalg.norm(u);u/=R;R=min(R,(l1+l2)*.997);t=H+u*R
            a=(l1*l1-l2*l2+R*R)/(2*R);bb=math.sqrt(max(0,l1*l1-a*a));po=(K_-H)-u*((K_-H)@u);po/=np.linalg.norm(po)+1e-9;k=H+u*a+po*bb;Q=Q.copy();i,j=ix(sd+'UpLeg'),ix(sd+'Leg');Q[i]=rotv(K_-H,k-H)@Q[i];Q[j]=rotv(A_-K_,t-k)@Q[j]
        return Q,r
    def low(s,f):
        k=round(f,2)
        if k not in s.lc: Q,r=s.raw(f);s.lc[k]=s.a.h.skin(Q,r,s.a.R)[:NB:3,1].min()-(0 if s.air is None else s.air(f))
        return s.lc[k]
    def joint(s,f,n,grounded=True): Q,r=s.raw(f);return s.a.h.joints(Q,r)[s.a.h.names.index(n)]*s.scale-(np.array([0,s.low(f),0]) if grounded else 0)
    def pose(s,f,ext=0,hand='Right',to=None):
        a=s.a;h=a.h;Q,r=s.raw(f);a.verts(Q,r);y=a.P[:,1].min();lift=0 if s.air is None else s.air(f);r=r-np.array([0,(y-lift)/s.scale,0]);hd=a.G[a.head];Q0,r0=s.raw(f-1.5);h0=h.joints(Q0,r0)[a.head]*s.scale;v=(hd-h0)/1.5;M=Q[a.head]@h.A[a.head];wind=np.array([-.10+.05*math.sin(f*.55),.03*math.sin(f*.8),0])
        a.verts(Q,r,M.T@(np.clip(-v*[1,.6,1]*.55,-.32,.32)+wind))
        if ext:  # stretch drawing: the real arm is pulled out towards the target, thinning on the way
            sg=1 if hand=='Left' else -1;S0,F_=a.G[h.names.index(hand+'Arm')],a.G[h.names.index(hand+'HandFinger1')];arm=(a.pid[:,0]>.02)&(a.pid[:,0]<5)&(a.h.V[a.src][:,0]*sg>0);u=np.clip(a.pid[:,0]/2.0,0,1)**1.25;d=(np.array(to)-F_)*ext;P=a.P;ax=(F_+d-S0)/np.linalg.norm(F_+d-S0);P=P+(arm*u)[:,None]*d;c=S0+((P-S0)@ax)[:,None]*ax;P=P+((c-P)*.16)*(arm*np.sin(np.clip(u,0,1)*np.pi))[:,None];a.P=P
        return a
class Shot:
    """name, length, timeline offset, moves in view, camera, 2D camera move, background plate, look per frame"""
    def __init__(s,**k): s.__dict__.update(dict(t0=0,ones=(),step=2,cam2=lambda f:(0,0,1,0),bg=('heat',1.,.59,0),blur=(0,0),fx=lambda *a:None,under=lambda *a:None,face=lambda f:{},smear={},neg=(),shadow=1,lw=.72,back=None,roll=0,os=1.14,sun=SUN),**k)
    def key(s,f):
        for a,b in s.ones:
            if a<=f<b: return f
        k=f-f%s.step
        for a,b in s.ones:
            if a<=k<b: return b if f>=b else k
            if k<b<=f: return b
        return k
A,Bb=Actor('A',1),Actor('B',2)
# ---------------------------------------------------------------- the choreography
Z3=[0,0,1];X3=[1,0,0];Y3=[0,1,0]
def turn(lay,g,lag=3):
    """hips swing first, chest follows a few frames later"""
    lay+=[('all',Y3,g),('Spine',Y3,lambda t:(g(t-lag)-g(t))*.8)]
def idle():
    a=Move(A,B14,[(0,4262),(60,4412)],4446,'LeftHand',1,(-6.6,0));b=Move(Bb,B13,[(0,1106),(60,1256)],1326,'RightHand',-1,(6.6,0),30)
    a.shift=lambda t:(.55*math.sin(t/7.5),-.35+.35*math.sin(t/3.6),.3*math.sin(t/9));b.shift=lambda t:(.6*math.sin(t/8+2),-.35+.35*math.sin(t/3.9+1),.35*math.sin(t/8.5));return a,b
def glare(): return None,Move(Bb,B14,[(0,4400),(20,4412)],4446,'LeftHand',-1)
def stare(): return Move(A,B14,[(0,4396),(20,4412)],4446,'LeftHand',1),None
def trade():
    a=Move(A,B14,[(0,4392),(8,4422),(10,4430),(12,4446),(16,4450),(21,4466),(24,4484),(27,4492),(32,4512),(40,4532),(60,4550)],4446,'LeftHand',1,(-3.4,0));b=Move(Bb,B13,[(0,1232),(12,1248),(16,1254),(21,1276),(24,1284),(28,1290),(33,1300),(36,1307),(38,1318),(43,1323),(60,1346)],1326,'RightHand',-1)
    turn(a.lay,lambda t:15*sm(lin(t,0,7))-30*sm(lin(t,7,11))+36*sm(lin(t,17,22))-14*sm(lin(t,26,32)));a.lay+=[('Spine',Z3,lambda t:-9*sm(lin(t,1,7))+15*sm(lin(t,9,13))-16*sm(lin(t,15,21))+10*sm(lin(t,24,31)))]
    a.shift=lambda t:(-.9*sm(lin(t,0,7))+2.0*sm(lin(t,8,12))-1.0*sm(lin(t,14,19))+1.3*sm(lin(t,20,24))-1.3*sm(lin(t,27,33))-1.2*sm(lin(t,38,44)),-.5*sm(lin(t,1,7)),0)
    f=a.joint(12,'LeftHandFinger1');h=b.joint(12,'Head');b.at+=[f[0]+1.3-h[0],0,f[2]-h[2]]
    b.lay+=[('Neck',Z3,lambda t:pulse(t,12,-40,1,8)),('Neck',Y3,lambda t:pulse(t,12,26,1,8)),('Spine1',Z3,lambda t:pulse(t,14,-20,1,8)),('LowerBack',Z3,lambda t:pulse(t,15,-14,2,8)+12*sm(lin(t,18,22))*(1-sm(lin(t,29,35))))]
    turn(b.lay,lambda t:-20*sm(lin(t,26,32))+38*sm(lin(t,33,37)))
    b.shift=lambda t:(1.3*pulse(t,15,1,2,9)+.9*sm(lin(t,26,32))-1.9*sm(lin(t,33,37)),-3.6*sm(lin(t,16,21))+3.6*sm(lin(t,29,37)),0);b.drift=lambda t:(1.1*sm(lin(t,14,20)),0,0);b.reset()
    p=b.joint(38,'RightHandFinger1');q=a.joint(38,'Head');dx,dz=p[0]-1.0-q[0],p[2]-q[2];a.drift=lambda t:(dx*sm(lin(t,25,37))-max(0,t-41)*.13,0,dz*sm(lin(t,25,37)))
    a.lay+=[('Neck',Z3,lambda t:pulse(t,38,50,1,16)),('Spine1',Z3,lambda t:pulse(t,40,24,2,18)),('LowerBack',Z3,lambda t:pulse(t,42,18,2,20)),('LeftArm',Z3,lambda t:pulse(t,42,-40,3,20)),('RightArm',Z3,lambda t:pulse(t,43,-35,3,20))]
    a.reset();b.reset();return a,b
def finish():
    a=Move(A,B14,[(0,2764),(9,2792),(14,2801),(17,2814),(20,2848),(21,2856),(27,2861),(34,2872),(60,2896)],2858,'RightHand',1,(-3.6,0));b=Move(Bb,B13,[(0,1346),(20,1376),(60,1384)],1326,'RightHand',-1,yaw=42)
    turn(a.lay,lambda t:-24*sm(lin(t,2,12))+44*sm(lin(t,14,18)));a.lay+=[('LowerBack',Z3,lambda t:-9*sm(lin(t,2,12))+20*sm(lin(t,16,22))),('Spine1',Z3,lambda t:-14*sm(lin(t,3,13))+24*sm(lin(t,16,21))),('RightArm',Z3,lambda t:-30*sm(lin(t,17,21))-6*sm(lin(t,21,26)))]
    a.shift=lambda t:(-1.5*sm(lin(t,1,11))+3.3*sm(lin(t,14,20)),-.9*sm(lin(t,2,12))+.9*sm(lin(t,15,20)),0);a.reset()
    f=a.joint(21,'RightHandFinger1');h=b.joint(21,'Head');b.at+=[f[0]+1.1-h[0],0,f[2]-h[2]]
    b.lay+=[('Neck',Z3,lambda t:-52*sm(lin(t,20,23))),('Neck',Y3,lambda t:-38*sm(lin(t,20,23))),('Spine1',Z3,lambda t:-26*sm(lin(t,22,26))),('LowerBack',Z3,lambda t:-22*sm(lin(t,23,28))),('LeftArm',Z3,lambda t:62*sm(lin(t,24,30))),('RightArm',Z3,lambda t:50*sm(lin(t,25,31))),('all',Z3,lambda t:-46*sm(lin(t,26,36)))]
    b.shift=lambda t:(1.4*sm(lin(t,23,27)),0,0);b.free=26;b.drift=lambda t:(max(0,t-26)**1.25*1.0,0,0);b.air=lambda t:max(0,t-27)*.55;return a,b.reset()
LAND=11
def flight():
    """thrown backwards, hits shoulders first, goes heels over head, slams down on the chest, bounces and digs in"""
    b=Move(Bb,B13,[(0,1384),(60,1396)],1326,'RightHand',-1,(0,0));b.lock=False;L=LAND;K=np.interp
    c=lambda *p:(lambda t:float(K(t,[q[0] for q in p],[q[1] for q in p])))
    b.lay+=[('all',Z3,c((0,-62),(4,-72),(8,-92),(L,-112),(L+2,-128),(L+5,-172),(L+8,-222),(L+11,-262),(L+13,-276),(L+16,-268),(L+20,-272),(40,-272))),
     ('Neck',Z3,c((0,-34),(5,-24),(L-1,2),(L+1,46),(L+5,52),(L+9,20),(L+12,-6),(L+15,-30),(L+20,-46),(40,-50))),('Spine1',Z3,c((0,-24),(6,-14),(L,14),(L+3,34),(L+7,34),(L+11,2),(L+14,-16),(L+19,-24),(40,-24))),('LowerBack',Z3,c((0,-14),(6,-8),(L,8),(L+4,24),(L+8,22),(L+12,-4),(L+16,-12),(40,-10))),
     ('LeftArm',Z3,c((0,84),(6,60),(L,30),(L+4,64),(L+8,20),(L+12,-46),(L+16,-66),(40,-72))),('RightArm',Z3,c((0,70),(6,84),(L+1,44),(L+5,40),(L+9,0),(L+13,-58),(L+17,-52),(40,-60))),
     ('LeftUpLeg',Z3,c((0,-30),(5,-44),(L,-30),(L+3,-62),(L+7,-78),(L+10,-40),(L+13,8),(L+16,-10),(L+20,6),(40,6))),('RightUpLeg',Z3,c((0,-32),(6,-62),(L+1,-52),(L+4,-86),(L+8,-104),(L+11,-70),(L+14,-24),(L+17,-46),(L+21,-34),(40,-34))),
     ('LeftLeg',Z3,c((0,-8),(L,10),(L+4,40),(L+8,46),(L+12,10),(L+15,34),(L+20,8),(40,6))),('RightLeg',Z3,c((0,4),(L+1,24),(L+5,30),(L+9,34),(L+13,0),(L+16,26),(L+21,8),(40,6))),('all',X3,c((0,0),(L,6),(L+8,22),(L+14,14),(40,10)))]
    b.air=lambda t:max(0,4.6-(t/L)**1.7*4.6) if t<L else .9*math.sin((t-L-1)/10*math.pi) if L+1<t<L+11 else .8*math.sin((t-L-13)/5*math.pi) if L+13<t<L+18 else 0;return None,b
def after():
    a=Move(A,B14,[(0,4402),(44,4428)],4446,'LeftHand',1,(0,0));dn=lambda t:sm(lin(t,12,31));br=lambda t:math.sin(t/4.2)*(1-.35*t/40)
    a.lay+=[('LowerBack',Z3,lambda t:-7+5*br(t)+5*dn(t)),('Spine1',Z3,lambda t:-6+6*br(t-2)+5*dn(t)),('Neck',Z3,lambda t:7-6*br(t-4)-6*dn(t)),('LeftArm',Z3,lambda t:3*br(t-3)-26*dn(t)),('RightArm',Z3,lambda t:3*br(t-3)-40*sm(lin(t,15,34))),('LeftForeArm',Z3,lambda t:-22*dn(t-3)),('RightForeArm',Z3,lambda t:-26*dn(t-5))]
    a.shift=lambda t:(.25*br(t-1)-.3*dn(t),.22*br(t)-.2,0);return a,None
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
CACHEBG={}
def plate(name,blur):
    k=(name,blur)
    if k not in CACHEBG:
        im=cv2.imread(SD%name).astype(np.float32)
        if blur[0]: im=cv2.blur(im,(blur[0],1))
        if blur[1]: im=cv2.GaussianBlur(im,(0,0),blur[1])
        CACHEBG[k]=im
    return CACHEBG[k]
def two(p):  # both fighters seen from the side, camera rests on their middle
    return p
SH={}
f0=lambda f:dict(A=('set','set'),B=('set','set'))
at=lambda pr,mv,t,n,o:pr(mv.joint(t,n)+np.array(o,float))
SH['1wide']=Shot(n=36,mk=idle,eye=(-3,6.5,46),look=(0,9.0,0),fov=24,bg=('slam',1.32,.585,-120),cam2=lambda f:(-20+40*f/36,-6*f/36,1+.06*sm(f/36),0),face=f0,step=2)
SH['2eyesA']=Shot(n=15,mk=stare,eye=lambda m:m[0].joint(8,'Head')+[15,.1,5.5],look=lambda m:m[0].joint(8,'Head')+[0,.22,.2],fov=12,bg=('face',1.5,.66,-260),blur=(0,1.6),cam2=lambda f:(-14+28*f/15,0,1.0+.05*sm(f/15),0),face=lambda f:dict(A=('set','set' if f<7 else 'grit')),step=2,shadow=0,only='A')
SH['3eyesB']=Shot(n=15,mk=glare,eye=lambda m:m[1].joint(8,'Head')+[-15,-.4,6.5],look=lambda m:m[1].joint(8,'Head')+[-.2,.22,.1],fov=12.5,bg=('cross',1.5,.66,-300),blur=(0,1.6),cam2=lambda f:(14-28*f/15,0,1.0+.05*sm(f/15),0),face=lambda f:dict(B=('set','set' if f<8 else 'grit')),step=2,shadow=0,only='B')
def fx4(p,f,pr,m):
    if 12<=f<14: x,y=at(pr,m[0],f,'LeftHandFinger1',(.5,0,0));star(p,x,y,170 if f==12 else 100,f);rays(p,x,y,16,330,f)
    if 13<=f<20: x,y=at(pr,m[0],12,'LeftHandFinger1',(.6,.2,0));spit(p,x,y,f-12,3,1,7)
    if 22<=f<25: x,y=at(pr,m[0],f,'RightHandFinger1',(0,0,0));rays(p,x-300,y,16,620,f,al=.5,w=.006)
def cam4(f): a,b=shake(f,12,.008,7);return 20*sm(lin(f,10,30))+a,b+40*sm(lin(f,16,22)),1.0+.04*sm(lin(f,0,30)),0
SH['4trade']=Shot(n=30,mk=trade,eye=(-4,8.8,38),look=(.6,10.6,0),fov=24,bg=('jab',1.25,.67,-160),cam2=cam4,ones=((10,13),(22,25)),smear={11:(0,.55,'Left'),22:(0,.3,'Right'),23:(0,.3,'Right')},fx=fx4,face=lambda f:dict(A=('set','grit' if f>7 else 'set'),B=('hit','grit') if 12<=f<19 else ('set','set')))
def fx5(p,f,pr,m):
    g=f+30
    if g in(39,40): x,y=at(pr,m[1],g,'RightHandFinger1',(-.3,0,0));k=.6 if g==40 else 1
    if g==39: star(p,x,y,300,7,(255,214,120),13);star(p,x,y,215,5);rays(p,x,y,40,520,5)
    if g==40: star(p,x,y,150,9);rays(p,x,y,26,620,6,al=.6)
    if 39<=g<54: x,y=at(pr,m[1],38,'RightHandFinger1',(-.8,.8,0));spit(p,x,y,(g-38)*.8,11,-1,13)
SH['5counter']=Shot(n=23,mk=trade,t0=30,eye=(6,8.2,25),look=lambda m:(m[0].joint(38,'Head')+[2.0,-1.0,0]),fov=25,roll=-7,os=1.36,bg=('loom',1.35,.93,-200),cam2=lambda f:(shake(f,8,.014,11)[0]+110*sm(lin(f,10,18)),shake(f,8,.014,11)[1]-24*sm(lin(f,7,12))+135*sm(lin(f,10,18)),1.0+.05*sm(lin(f,8,11)),0),ones=((5,11),),smear={6:(1,.25,'Right'),7:(1,.5,'Right')},neg=(8,),fx=fx5,face=lambda f:dict(A=('hit','open') if f>=8 else ('set','grit'),B=('set','grit')),shadow=0)
def fx6(p,f,pr,m):
    if 14<=f<22: R=random.Random(5);x,y=pr(m[0].at+[-2,.1,1.5]);[puff(p,x+q*(50+(f-14)*13*v),y-(f-14)*2*v,(24+(f-14)*3)*v*max(0,1-max(0,f-18)/5),i) for i,(q,v) in enumerate(((-1,1.),(1,.7),(-1,.6)))]
    if f in(18,19,20): x,y=at(pr,m[1],20,'Head',(0,1,0));rays(p,x,y,40,480,f,al=.7,w=.010)
    if 22<=f<25: x,y=at(pr,m[0],f,'RightHandFinger1',(.4,0,0))
    if f==22: star(p,x,y,400,7,(255,214,120),14);star(p,x,y,285,5);rays(p,x,y,60,560,5)
    if f in(23,24): star(p,x,y,220-60*(f-23),9);rays(p,x,y,40,620,f,al=.7)
    if 22<=f<36: x,y=at(pr,m[0],21,'RightHandFinger1',(.9,.3,0));spit(p,x,y,(f-21)*.7,21,1,18)
SH['6finish']=Shot(n=31,mk=finish,eye=(11,8.6,32),look=(1.2,11.0,0),fov=25,roll=6,os=1.4,bg=('clash',1.3,.62,-240),cam2=lambda f:(-24*sm(lin(f,0,14))+40*sm(lin(f,17,21))+shake(f,21,.016,9)[0]-300*sm(lin(f,24,32)),shake(f,21,.016,9)[1]+10*sm(lin(f,0,14)),1.0+.07*sm(lin(f,3,15))-.05*sm(lin(f,17,20))+.05*sm(lin(f,20,22)),0),ones=((17,23),),smear={18:(0,.12,'Right'),19:(0,.3,'Right'),20:(0,.55,'Right')},neg=(21,),fx=fx6,face=lambda f:dict(A=('set','grit' if f<17 else 'open'),B=('hit','open') if f>=20 else ('set','set')))
def fx7(p,f,pr,m):
    x0=pr(np.array([0,0,1.]))
    for i in range(30):  # dust boils up where the body meets the grass and is left behind
        b=LAND+i*.75;t=f-b
        if t<0: continue
        R=random.Random(i);big=1.5 if i<4 or 15<=i<19 else 1.;x,y=pr(np.array([R.uniform(-3,3),0,R.uniform(-1,2.4)]));q=(22+t*4.4)*R.uniform(.7,1.3)*big*max(0,1-max(0,t-9)/9)
        if q>4: puff(p,x-t*46*(1-.35*lin(f,20,34)),y+10-t*2.4,q,i)
    for h_,n_ in((LAND,16),(LAND+13,11)):
        if h_<=f<h_+11:
            t=f-h_+1;R=random.Random(h_)
            for i in range(n_): a=-R.uniform(.3,2.7);v=R.uniform(18,50);X_,Y_=x0[0]+math.cos(a)*v*t*.7-t*22,x0[1]+math.sin(a)*v*t*.7+2.4*t*t;q=R.uniform(6,17);z=[(X_+math.cos(k*1.4+i+t*.4)*q*R.uniform(.7,1.2),Y_+math.sin(k*1.4+i+t*.4)*q) for k in range(4)];p.poly(z,(26,19,24));p.poly([(X_+(a_-X_)*.72,Y_+(b_-Y_)*.72) for a_,b_ in z],(112,84,50))
    if f<LAND: rays(p,-1500,560,34,1500,f//2,al=.5,w=.004)
def cam7(f): a=shake(f,LAND,.014,9);b=shake(f,LAND+13,.008,6);return a[0]+b[0]-90*(1-sm(lin(f,0,8))),a[1]+b[1],1+.05*sm(f/36),0
SH['7flight']=Shot(n=37,mk=flight,eye=(-2,6.5,40),look=(0,6.6,0),fov=23,bg=('slam',1.35,.585,-60),blur=(61,0),back=lambda f:-(f*62 if f<LAND else LAND*62+(f-LAND)*50-(max(0,f-LAND)**2)*.96),cam2=cam7,fx=fx7,face=lambda f:dict(B=('hit','open' if f<LAND+4 else 'grit')),only='B')
def fx8(p,f,pr,m):
    for i in range(5): R=random.Random(i+40);puff(p,R.uniform(-60,1980)-f*R.uniform(2,5),1110-R.uniform(0,40),R.uniform(60,120)*max(.2,1-f/60),i)
SH['8end']=Shot(n=40,mk=after,eye=lambda m:m[0].joint(10,'Head')+[17,-4.2,7],look=lambda m:m[0].joint(10,'Head')+[0,-1.7,0],fov=23,bg=('A',1.12,.80,-120),cam2=lambda f:(0,-16*f/40,1+.07*sm(f/40),0),face=lambda f:dict(A=('set','open' if f<9 else 'grit' if f<22 else 'set')),fx=fx8,step=2,only='A',shadow=0)
ORDER=list(SH);GV=np.array([[-400,0,-400],[-400,0,400],[400,0,400],[400,0,-400.]])
def val(x,m): return np.array(x(m) if callable(x) else x,float)
def frame(S,sh,m,f,cache):
    k=sh.key(f);W,H=1920,1080;eye,look=val(sh.eye,m),val(sh.look,m)
    if cache.get('k')!=k:
        F=sh.face(k);V=[]
        for i,(mv,n) in enumerate(zip(m,'AB')):
            if mv is None or getattr(sh,'only',n)!=n: S.hide(n);S.hide(n+'h');continue
            sr=sh.smear.get(k);hot=sr and sr[0]==i;a=mv.pose(k+sh.t0,sr[1] if hot else 0,sr[2] if sr else 'Right',m[1-i].joint(k+sh.t0,'Head')+[0,.7,0] if hot else None);a.expr,a.mouth=F.get(n,('set','set'));a.put(S);V.append(a)
        if sh.shadow: S.put('ground',GV,[(0,1,2,3)],np.tile([0,1.,0],(4,1)),GV,np.tile([0,99.,0],(4,1)))
        else: S.hide('ground')
        d=S.shoot(eye,look,math.degrees(2*math.atan(math.tan(math.radians(sh.fov/2))*sh.os)),sh.roll,sh.sun);cache.update(k=k,L=ink(S,d,V,sh.sun,sh.lw*1.14/sh.os,((8,7,10),(250,250,250)) if k in sh.neg else None),sh=S.shadow if sh.shadow else None)
    dx,dy,z,_=sh.cam2(f);s=sh.os*z*W/S.w;M=np.array([[s,0,W/2+dx-S.w/2*s],[0,s,H/2+dy-S.h/2*s]])
    M2=M.copy()*2;lay=lambda x:cv2.resize(cv2.warpAffine(x,M2,(2*W,2*H),flags=cv2.INTER_LINEAR),(W,H),interpolation=cv2.INTER_AREA)
    if f in sh.neg: img=np.full((H,W,3),8,np.float32);p=Pen(img);x,y=W/2,H/2;c=S.project(m[1 if sh.t0==0 else 0].joint(k+sh.t0,'Head'))[:2];x,y=M@[c[0],c[1],1];rays(p,x,y,70,430,f,al=1,w=.012);img=p.over(img)
    else:
        n,sc,hz,ox=sh.bg;im=plate(n,sh.blur);h0,w0=im.shape[:2];fw=(look-eye)*[1,0,1];hy=S.project(eye+fw/np.linalg.norm(fw)*1e5)[1];g=sc*(1+(z-1)*.6);b=sh.back(f) if sh.back else 0;wx=W/2+(ox-w0*sc/2+W*0)*g/sc+dx*.75
        wx=min(0,max(W-w0*g,(W-w0*g)/2+ox*.3+dx*.75)) if not sh.back else 0
        R=np.array([[g,0,wx],[0,g,(M@[S.w/2,hy,1])[1]-h0*hz*g]]);R[1,2]=min(0,max(H-h0*g,R[1,2]))
        if sh.back: t=np.hstack([im,im[:,::-1]]);R[0,2]=0;xs=(np.arange(W)/g-b/g)%(2*w0);ys=np.clip((np.arange(H)-R[1,2])/g,0,h0-1);X_,Y_=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32));img=cv2.remap(t,X_,Y_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        else: img=cv2.warpAffine(im,R,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
        if sh.roll: c=cv2.getRotationMatrix2D((W/2,H/2),sh.roll,1.16);img=cv2.warpAffine(img,c,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if cache['sh'] is not None: q=cv2.GaussianBlur(lay(cache['sh']),(0,0),.8)[...,None]*.74;img=img*(1-q)+np.array([24,62,30.])*q
    sr=sh.smear.get(k)
    if sr and f not in sh.neg and sr[1]>.2:  # the fist's path as one flat tapered streak
        mv=m[sr[0]];T=[mv.joint(k+sh.t0-u,sr[2]+'HandFinger1') for u in np.linspace(1.1,0,9)];q=np.array([(M@np.r_[S.project(t)[:2],1]) for t in T]);w=.5*mv.scale*S.foc/np.linalg.norm(T[-1]-eye)*s;d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6;nn=np.stack([-d[:,1],d[:,0]],1);u=np.linspace(0,1,9)[:,None];p=Pen(img)
        for o_,st,c_ in((-.95,2,(255,252,244)),(-.35,0,INK),(.3,3,(255,252,244)),(.9,1,INK)): a_=q[st:]+nn[st:]*(w*o_+(2.6*np.sin(u[st:]*np.pi)+.4));b_=q[st:]+nn[st:]*(w*o_-(2.6*np.sin(u[st:]*np.pi)+.4));p.poly(np.vstack([a_,b_[::-1]]),c_,.9)
        img=p.over(img)
    L=lay(cache['L']);img=img*(1-L[...,3:]/255)+L[...,2::-1]
    if f not in sh.neg:
        p=Pen(img);pr=lambda P:(M@np.r_[S.project(P)[:2],1]);sh.fx(p,f,pr,m);img=p.over(img)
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
