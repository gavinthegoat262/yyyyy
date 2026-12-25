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
        s.a,s.b,s.k,s.at,s.lay,s.air,s.drift=a,b,np.array(keys,float),np.array([at[0],0,at[1]],float),[],None,None;s.a.h.bind(b);s.scale=a.h.scale
        Q,r=pose(b,a.h,ref);G=a.h.joints(Q,r);v=G[a.h.names.index(hand)]-G[a.head];s.Y=Y(np.degrees(math.atan2(v[2],v[0]))+(0 if face>0 else 180)+yaw);s.r0=r*[1,0,1]
    def raw(s,f):
        h=s.a.h;h.bind(s.b);m=np.interp(f,s.k[:,0],s.k[:,1]);Q,r=pose(s.b,h,m);Q=np.einsum('ij,njk->nik',s.Y,Q);r=s.Y@(r-s.r0)
        for bone,ax,fn in s.lay:
            d=fn(f)
            if abs(d)<.05: continue
            R=axis(ax,d);j=0 if bone=='all' else h.names.index(bone);kids=[j]
            for i in range(len(h.names)):
                if h.par[i] in kids and i not in kids: kids.append(i)
            Q[kids]=np.einsum('ij,njk->nik',R,Q[kids])
        return Q,r+s.at/s.scale+(0 if s.drift is None else np.array(s.drift(f))/s.scale)
    def low(s,f):
        k=round(f,2)
        if not hasattr(s,'lc'): s.lc={}
        if k not in s.lc: Q,r=s.raw(f);s.lc[k]=s.a.h.skin(Q,r,s.a.R)[:NB:3,1].min()-(0 if s.air is None else s.air(f))
        return s.lc[k]
    def joint(s,f,n,grounded=True): Q,r=s.raw(f);return s.a.h.joints(Q,r)[s.a.h.names.index(n)]*s.scale-(np.array([0,s.low(f),0]) if grounded else 0)
    def pose(s,f,smear=0,hand='Right'):
        a=s.a;h=a.h;Q,r=s.raw(f);a.verts(Q,r);y=a.P[:,1].min();lift=0 if s.air is None else s.air(f);r=r-np.array([0,(y-lift)/s.scale,0]);hd=a.G[a.head];Q0,r0=s.raw(f-1.5);h0=h.joints(Q0,r0)[a.head]*s.scale;v=(hd-h0)/1.5;M=Q[a.head]@h.A[a.head];wind=np.array([-.10+.05*math.sin(f*.55),.03*math.sin(f*.8),0])
        lag=M.T@(np.clip(-v*[1,.6,1]*.55,-.32,.32)+wind);warp=None
        if smear:  # the striking forearm drags torn streaks behind it
            G0=h.joints(Q0,r0)*s.scale-[0,y-lift,0];a.verts(Q,r,lag);P=a.P.copy();j=h.names.index(hand+'ForeArm');jh=h.names.index(hand+'Hand');sg=1 if hand=='Left' else -1;arm=(a.pid[:,0]>1.0)&(a.h.V[a.src][:,0]*sg>0);q=a.rest;u=np.clip(a.pid[:,0]-1,0,1.2);band=np.floor((np.arctan2(q[:,1]*.7+q[:,0]*.7*sg,q[:,2])*3.1+q[:,2]*2.3)*4);w=((np.sin(band*127.1)*43758.5)%1)**2.2*.8;dv=(G0[jh]-a.G[jh]);P+=(arm*u*w**1.4*smear)[:,None]*dv;a.P=P
        else: a.verts(Q,r,lag)
        return a
class Shot:
    """name, length, timeline offset, moves in view, camera, 2D camera move, background plate, look per frame"""
    def __init__(s,**k): s.__dict__.update(dict(t0=0,ones=(),step=2,cam2=lambda f:(0,0,1,0),bg=('heat',1.,.59,0),blur=(0,0),fx=lambda *a:None,under=lambda *a:None,face=lambda f:{},smear={},neg=(),shadow=1,lw=1.,back=None,roll=0),**k)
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
def idle():
    a=Move(A,B14,[(0,4262),(60,4412)],4446,'LeftHand',1,(-7.2,0));b=Move(Bb,B13,[(0,1106),(60,1256)],1326,'RightHand',-1,(7.2,0),30);return a,b
def glare(): return None,Move(Bb,B14,[(0,4398),(16,4420)],4446,'LeftHand',-1)
def trade():
    a=Move(A,B14,[(0,4398),(8,4426),(11,4446),(15,4450),(21,4466),(24,4484),(27,4490),(35,4499),(60,4520)],4446,'LeftHand',1,(-3.4,0));b=Move(Bb,B13,[(0,1232),(11,1248),(15,1254),(21,1276),(25,1286),(29,1292),(34,1301),(36,1307),(38,1318),(43,1323),(60,1346)],1326,'RightHand',-1)
    f=a.joint(11,'LeftHandFinger1');h=b.joint(11,'Head');b.at+=[f[0]+1.35-h[0],0,f[2]-h[2]]
    b.lay+=[('Neck',Z3,lambda t:pulse(t,11,-24)),('Spine',Z3,lambda t:pulse(t,12,-10))]
    p=b.joint(38,'RightHandFinger1');q=a.joint(38,'Head');dx,dz=p[0]-1.0-q[0],p[2]-q[2];a.drift=lambda t:(dx*sm(lin(t,25,37))-max(0,t-40)*.10,0,dz*sm(lin(t,25,37)))
    a.lay+=[('Neck',Z3,lambda t:pulse(t,38,46,1,16)),('Spine1',Z3,lambda t:pulse(t,39,20,2,18)),('LowerBack',Z3,lambda t:pulse(t,40,15,2,20)),('LeftArm',Z3,lambda t:pulse(t,40,-35,3,20)),('RightArm',Z3,lambda t:pulse(t,41,-30,3,20))]
    return a,b
def finish():
    a=Move(A,B14,[(0,2764),(9,2792),(14,2801),(17,2814),(20,2848),(21,2856),(27,2861),(34,2872),(60,2896)],2858,'RightHand',1,(-3.6,0));b=Move(Bb,B13,[(0,1346),(20,1376),(60,1384)],1326,'RightHand',-1,yaw=42)
    f=a.joint(21,'RightHandFinger1');h=b.joint(21,'Head');b.at+=[f[0]+1.1-h[0],0,f[2]-h[2]]
    b.lay+=[('Neck',Z3,lambda t:-52*sm(lin(t,20,23))),('Neck',Y3,lambda t:-38*sm(lin(t,20,23))),('Spine1',Z3,lambda t:-26*sm(lin(t,21,25))),('LowerBack',Z3,lambda t:-22*sm(lin(t,22,27))),('LeftArm',Z3,lambda t:62*sm(lin(t,23,29))),('RightArm',Z3,lambda t:50*sm(lin(t,24,30))),('all',Z3,lambda t:-46*sm(lin(t,26,36)))]
    b.drift=lambda t:(max(0,t-26)**1.25*1.0,0,0);b.air=lambda t:max(0,t-27)*.55;return a,b
def flight():
    b=Move(Bb,B13,[(0,1384),(60,1390)],1326,'RightHand',-1,(0,0));land=12
    th=lambda t:-(62+34*sm(lin(t,0,land))-8*pulse(t,land,1,1,6));b.lay+=[('all',Z3,th),('Neck',Z3,lambda t:-30+44*sm(lin(t,4,land+4))),('Spine1',Z3,lambda t:-22+40*sm(lin(t,6,land+5))),('LeftArm',Z3,lambda t:80-95*sm(lin(t,land-3,land+6))),('RightArm',Z3,lambda t:70-90*sm(lin(t,land-2,land+7))),('LeftUpLeg',Z3,lambda t:-28+38*sm(lin(t,land,land+8))-34*pulse(t,land+1,1,3,8)),('RightUpLeg',Z3,lambda t:-8+22*sm(lin(t,land,land+9))-26*pulse(t,land+2,1,3,8)),('LeftLeg',Z3,lambda t:-12),('all',X3,lambda t:18*sm(lin(t,land,land+14)))]
    b.air=lambda t:max(0,5.2-(t/land)**1.7*5.2) if t<land else max(0,1.0*math.sin((t-land)/7*math.pi)) if t<land+7 else 0;return None,b
def after(): a=Move(A,B14,[(0,2874),(14,2884),(60,2893)],2858,'RightHand',1,(0,0));return a,None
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
SH['1wide']=Shot(n=44,mk=idle,eye=(-3,6.5,46),look=(0,9.0,0),fov=25,bg=('slam',1.32,.585,-120),cam2=lambda f:(0,-6*f/44,1+.05*sm(f/44),0),face=f0,step=2)
SH['2eyesA']=Shot(n=16,mk=idle,t0=40,eye=lambda m:m[0].joint(40,'Head')+[15,.2,5.5],look=lambda m:m[0].joint(40,'Head')+[0,.62,.2],fov=10.5,bg=('face',1.5,.66,-260),blur=(0,9),cam2=lambda f:(-10+20*f/16,0,1.0+.035*f/16,0),face=lambda f:dict(A=('set','set' if f<8 else 'grit')),step=3,shadow=0,only='A')
SH['3eyesB']=Shot(n=16,mk=glare,eye=lambda m:m[1].joint(8,'Head')+[-15,-.6,6.5],look=lambda m:m[1].joint(8,'Head')+[-.2,.62,.1],fov=11.5,bg=('cross',1.5,.66,-300),blur=(0,9),cam2=lambda f:(10-20*f/16,0,1.0+.035*f/16,0),face=lambda f:dict(B=('set','set')),step=3,shadow=0,only='B')
def fx4(p,f,pr,m):
    if 11<=f<13: x,y=pr(m[0].joint(11,'LeftHandFinger1')+[.5,0,0]);star(p,x,y,150 if f==11 else 95,f);rays(p,x,y,16,330,f)
    if 12<=f<19: x,y=pr(m[0].joint(11,'LeftHandFinger1')+[.6,.2,0]);spit(p,x,y,f-11,3,1,7)
    if 23<=f<27: x,y=pr(m[0].joint(24,'RightHandFinger1'));rays(p,x-300,y,20,520,f,al=.6,w=.007)
def cam4(f): a,b=shake(f,11,.014,8);return 26*sm(lin(f,10,34))+a,b+22*sm(lin(f,20,30)),1.0+.04*sm(lin(f,0,36)),0
SH['4trade']=Shot(n=36,mk=trade,eye=(-5,8.5,38),look=(-.2,11.2,0),fov=24,bg=('jab',1.25,.67,-160),cam2=cam4,ones=((9,12),(22,25)),smear={10:(0,.3,'Left'),23:(0,.3,'Right'),24:(0,.2,'Right')},fx=fx4,face=lambda f:dict(A=('set','grit' if f>7 else 'set'),B=('hit','grit') if 11<=f<19 else ('set','set')))
def fx5(p,f,pr,m):
    g=f+34
    if g==39: x,y=pr(m[1].joint(38,'RightHandFinger1')+[-.4,.6,0]);star(p,x,y,330,7,(255,214,120),13);star(p,x,y,230,5);rays(p,x,y,40,520,5)
    if g==40: x,y=pr(m[1].joint(38,'RightHandFinger1')+[-.4,.6,0]);star(p,x,y,170,9);rays(p,x,y,26,620,6,al=.6)
    if 39<=g<54: x,y=pr(m[1].joint(38,'RightHandFinger1')+[-.8,1.2,0]);spit(p,x,y,(g-38)*.8,11,-1,13)
SH['5counter']=Shot(n=18,mk=trade,t0=34,eye=(6,8.2,24),look=lambda m:(m[0].joint(38,'Head')+[1.6,-.8,0]),fov=24,roll=-7,bg=('loom',1.35,.93,-200),cam2=lambda f:(shake(f,4,.028,14)[0]-70*sm(lin(f,6,13)),shake(f,4,.028,14)[1]-34*sm(lin(f,3,8))+95*sm(lin(f,6,13)),1.0+.05*sm(lin(f,4,7)),0),ones=((0,8),),smear={2:(1,.25,'Right'),3:(1,.3,'Right')},neg=(4,),fx=fx5,face=lambda f:dict(A=('hit','open') if f>=4 else ('set','grit'),B=('set','grit')),shadow=0)
def fx6(p,f,pr,m):
    if 9<=f<17: R=random.Random(5);x,y=pr(m[0].at+[0,.2,1.5]);[puff(p,x+s*(70+(f-9)*13*v),y-(f-9)*2*v,(26+(f-9)*3)*v*max(0,1-max(0,f-13)/5),i) for i,(s,v) in enumerate(((-1,1.),(1,.8),(-1,.6)))]
    if f in(18,19,20): x,y=pr(m[1].joint(20,'Head')+[0,1,0]);rays(p,x,y,46,420,f,al=.8,w=.011)
    if f==22: x,y=pr(m[0].joint(21,'RightHandFinger1')+[.4,0,0]);star(p,x,y,420,7,(255,214,120),14);star(p,x,y,300,5);rays(p,x,y,60,560,5)
    if f in(23,24): x,y=pr(m[0].joint(21,'RightHandFinger1')+[.4,0,0]);star(p,x,y,240-60*(f-23),9);rays(p,x,y,40,620,f,al=.7)
    if 22<=f<36: x,y=pr(m[0].joint(21,'RightHandFinger1')+[.9,.3,0]);spit(p,x,y,(f-21)*.7,21,1,18)
SH['6finish']=Shot(n=31,mk=finish,eye=(11,8.6,32),look=(1.2,11.0,0),fov=25,roll=6,bg=('clash',1.3,.62,-240),cam2=lambda f:(-24*sm(lin(f,0,14))+40*sm(lin(f,17,21))+shake(f,21,.030,15)[0]-300*sm(lin(f,24,32)),shake(f,21,.030,15)[1]+10*sm(lin(f,0,14)),1.0+.07*sm(lin(f,3,15))-.05*sm(lin(f,17,20))+.05*sm(lin(f,20,22)),0),ones=((17,23),),smear={18:(0,.3,'Right'),19:(0,.35,'Right'),20:(0,.35,'Right')},neg=(21,),fx=fx6,face=lambda f:dict(A=('set','grit' if f<17 else 'open'),B=('hit','open') if f>=20 else ('set','set')))
def fx7(p,f,pr,m):
    for i in range(26):
        b=12+i*.8;t=f-b
        if t<0: continue
        R=random.Random(i);x,y=pr(np.array([m[1].at[0]+0,0,R.uniform(-1,2.2)]));s=(24+t*4.2)*R.uniform(.7,1.4)*max(0,1-max(0,t-9)/9)
        if s>4: puff(p,x-60-t*46*(1-.35*lin(f,20,34))+R.uniform(-50,60),y+14-t*2.4,s,i)
    if 12<=f<24:
        x,y=pr(np.array([m[1].at[0],0,1.]));t=f-11;R=random.Random(2)
        for i in range(14): a=-R.uniform(.3,2.6);v=R.uniform(18,50);X_,Y_=x+math.cos(a)*v*t*.7-t*22,y+math.sin(a)*v*t*.7+2.4*t*t;r=R.uniform(6,17);q=[(X_+math.cos(k*1.4+i+t*.4)*r*R.uniform(.7,1.2),Y_+math.sin(k*1.4+i+t*.4)*r) for k in range(4)];p.poly(q,(26,19,24));p.poly([(X_+(a_-X_)*.72,Y_+(b_-Y_)*.72) for a_,b_ in q],(112,84,50))
    if f<12: rays(p,-1500,560,34,1500,f//2,al=.5,w=.004)
SH['7flight']=Shot(n=34,mk=flight,eye=(-2,6.5,40),look=(0,7.0,0),fov=24,bg=('slam',1.35,.585,-60),blur=(61,0),back=lambda f:-(f*62 if f<12 else 12*62+(f-12)*46-(max(0,f-12)**2)*.95),cam2=lambda f:(shake(f,12,.026,15)[0]+(f%2*2-1)*max(0,1-abs(f-24)/9)*6-90*(1-sm(lin(f,0,8))),shake(f,12,.026,15)[1],1+.03*sm(f/34),0),fx=fx7,face=lambda f:dict(B=('hit','open' if f<16 else 'grit')),only='B')
def fx8(p,f,pr,m):
    for i in range(5): R=random.Random(i+40);puff(p,R.uniform(-60,1980)-f*R.uniform(2,5),1110-R.uniform(0,40),R.uniform(60,120)*max(.2,1-f/60),i)
SH['8end']=Shot(n=34,mk=after,eye=(19,10.5,9),look=lambda m:m[0].joint(0,'Head')+[.2,-1.6,.3],fov=20,bg=('A',1.12,.80,-120),cam2=lambda f:(0,-14*f/34,1+.055*sm(f/34),0),face=lambda f:dict(A=('set','grit' if f<20 else 'set')),fx=fx8,step=3,only='A',shadow=0)
ORDER=list(SH);GV=np.array([[-400,0,-400],[-400,0,400],[400,0,400],[400,0,-400.]])
def val(x,m): return np.array(x(m) if callable(x) else x,float)
def frame(S,sh,m,f,cache):
    k=sh.key(f);W,H=1920,1080;eye,look=val(sh.eye,m),val(sh.look,m)
    if cache.get('k')!=k:
        F=sh.face(k);V=[]
        for i,(mv,n) in enumerate(zip(m,'AB')):
            if mv is None or getattr(sh,'only',n)!=n: S.hide(n);S.hide(n+'h');continue
            sr=sh.smear.get(k);a=mv.pose(k+sh.t0,sr[1] if sr and sr[0]==i else 0,sr[2] if sr else 'Right');a.expr,a.mouth=F.get(n,('set','set'));a.put(S);V.append(a)
        if sh.shadow: S.put('ground',GV,[(0,1,2,3)],np.tile([0,1.,0],(4,1)),GV,np.tile([0,99.,0],(4,1)))
        else: S.hide('ground')
        d=S.shoot(eye,look,math.degrees(2*math.atan(math.tan(math.radians(sh.fov/2))*1.14)),sh.roll,SUN);cache.update(k=k,L=ink(S,d,V,SUN,sh.lw,((8,7,10),(250,250,250)) if k in sh.neg else None),sh=S.shadow if sh.shadow else None)
    dx,dy,z,_=sh.cam2(f);s=1.14*z*W/S.w;M=np.array([[s,0,W/2+dx-S.w/2*s],[0,s,H/2+dy-S.h/2*s]])
    M2=M.copy()*2;lay=lambda x:cv2.resize(cv2.warpAffine(x,M2,(2*W,2*H),flags=cv2.INTER_LINEAR),(W,H),interpolation=cv2.INTER_AREA)
    if f in sh.neg: img=np.full((H,W,3),8,np.float32);p=Pen(img);x,y=W/2,H/2;c=S.project(m[1 if sh.t0==0 else 0].joint(k+sh.t0,'Head'))[:2];x,y=M@[c[0],c[1],1];rays(p,x,y,70,430,f,al=1,w=.012);img=p.over(img)
    else:
        n,sc,hz,ox=sh.bg;im=plate(n,sh.blur);h0,w0=im.shape[:2];fw=(look-eye)*[1,0,1];hy=S.project(eye+fw/np.linalg.norm(fw)*1e5)[1];g=sc*(1+(z-1)*.6);b=sh.back(f) if sh.back else 0;wx=W/2+(ox-w0*sc/2+W*0)*g/sc+dx*.75
        wx=min(0,max(W-w0*g,(W-w0*g)/2+ox*.3+dx*.75)) if not sh.back else 0
        R=np.array([[g,0,wx],[0,g,(M@[S.w/2,hy,1])[1]-h0*hz*g]]);R[1,2]=min(0,max(H-h0*g,R[1,2]))
        if sh.back: t=np.hstack([im,im[:,::-1]]);R[0,2]=0;xs=(np.arange(W)/g-b/g)%(2*w0);ys=np.clip((np.arange(H)-R[1,2])/g,0,h0-1);X_,Y_=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32));img=cv2.remap(t,X_,Y_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        else: img=cv2.warpAffine(im,R,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
        if sh.roll: c=cv2.getRotationMatrix2D((W/2,H/2),sh.roll,1.16);img=cv2.warpAffine(img,c,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if cache['sh'] is not None: q=cv2.GaussianBlur(lay(cache['sh']),(0,0),1.)[...,None]*.62;img=img*(1-q)+np.array([24,62,30.])*q
    sr=sh.smear.get(k)
    if sr and f not in sh.neg:  # the fist's path as one flat tapered streak
        mv=m[sr[0]];T=[mv.joint(k+sh.t0-u,sr[2]+'HandFinger1') for u in np.linspace(1.5,0,9)];q=np.array([(M@np.r_[S.project(t)[:2],1]) for t in T]);w=.62*mv.scale*S.foc/np.linalg.norm(T[-1]-eye)*s;d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6;nn=np.stack([-d[:,1],d[:,0]],1);u=np.linspace(0,1,9)[:,None];g_=hexc(mv.a.col['glove'][0]);g2=hexc(mv.a.col['glove'][1]);p=Pen(img)
        for lo,hi,c_,st in((-1.08,1.08,INK,0),(-1,1,g_,0),(-.1,.55,g2,3),(-.75,-.62,(255,250,240),2)): a_=q[st:]+nn[st:]*w*hi*(u[st:]**.7);b_=q[st:]+nn[st:]*w*lo*(u[st:]**.7);p.poly(np.vstack([a_,b_[::-1]]),c_)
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
