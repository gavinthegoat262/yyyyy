"""Test fight with two original human characters, version 4: the fighters' performances live in play.py; this file films them and draws the effects."""
import sys,os,time,random,json
from play import *;from stage import Stage;import impact,drawn
SUN=(-.45,.85,.55);TEX=os.environ.get('PLATES','/home/user/yyyyy/film/tex/')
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
def deeper(im,e=300,b=110):
    """paint the meadow on below the bottom of the plate with more of the same grass, upright, the join faded over"""
    x=im.astype(np.float32);w=np.linspace(0,1,b)[:,None,None];s=im.shape[1]//3;q=np.roll(x[-e-b:],s,1);q=np.where(q[...,3:]>250,q,np.broadcast_to(x[-1:],q.shape));return np.concatenate([x[:-b],x[-b:]*(1-w)+q[:b]*w,q[b:]]).astype(np.uint8)
def tall(k,im): return im.shape[0]-(600 if k=='near' else 0)
def layers(n):
    have=INFO()
    if n not in have: n='meadow'
    if n not in LAY:
        L=[]
        for k,p in(('sky',.03),('far',.16),('near',.8),('front',1.25)):
            f=TEX+f'h_{n}_{k}.'+('jpg' if k=='sky' else 'png')
            if os.path.exists(f): im=cv2.imread(f,-1);L.append((k,p,deeper(deeper(im)) if k=='near' else im))
        LAY[n]=(have[n]['horizon'],L)
    return LAY[n]
def crest(n,g,x):
    """how far below the horizon the grass edge sits in the part of the plate this view shows"""
    hz,L=layers(n)
    for k,p,im in L:
        if k=='near': h0,w0=tall(k,im),im.shape[1];ix=(int((x*p/g)%w0)+np.arange(0,int(1920/g),8))%w0;return float(np.percentile((im[:,ix,3]>128).argmax(0),93)-hz*h0)
    return 0.
def backdrop(n,g,hy,x,turnx,streak=0,skip=(),lift=0.,front=None,W=1920,H=1080):
    """stack the painted layers with the horizon at row hy; near layers slide faster than far ones"""
    hz,L=layers(n);out=None
    for k,p,im in L:
        if k in skip: continue
        h0,w0=tall(k,im),im.shape[1];hy_=hy;hy=hy-(lift if k=='near' else 0);g2=max(g,hy/(hz*h0)*1.001) if k=='sky' else g;x0=((x*p+turnx)/g2)%w0 if k!='front' or front is None else (front[0]+((x-front[1])*p+turnx)/g2)%w0;cw=int(W/g2)+3;ix=(int(x0)+np.arange(cw))%w0;y0=hz*h0-hy/g2;ya=int(np.clip(math.floor(y0),0,h0-2));yb=int(np.clip(math.ceil(y0+H/g2)+2,ya+2,im.shape[0]));c=im[ya:yb][:,ix].astype(np.float32)
        if streak and k!='sky': c=cv2.blur(c,(int(streak*(.35 if k=='far' else 1.))|1,1))
        c=cv2.warpAffine(c,np.float32([[g2,0,-(x0-int(x0))*g2],[0,g2,(ya-y0)*g2]]),(W,H),flags=cv2.INTER_AREA if g2<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);hy=hy_
        if c.shape[2]==4 and out is not None: a=c[...,3:]/255;out=out*(1-a)+c[...,:3]*a
        else: out=c[...,:3]
    return out
def edge(L,M,sh,f,W,H):
    """say so if the camera has slid past the side of a held drawing: a figure cut off in a straight line inside the frame"""
    h,w=L.shape[:2]
    for n,P in(('left',[(1,y) for y in range(0,h,8)]),('right',[(w-2,y) for y in range(0,h,8)]),('top',[(x,1) for x in range(0,w,8)]),('bottom',[(x,h-2) for x in range(0,w,8)])):
        q=[(x,y) for x,y in(M[:2]@np.array([x,y,1.]) for x,y in P if L[y,x,3]>40) if 3<x<W-3 and 3<y<H-3]
        if len(q)>1: print('CUT',next(k for k,v in SH.items() if v is sh),f,n,len(q),flush=True)
class Shot:
    def __init__(s,**k): s.__dict__.update(dict(t0=0,step=1,cam2=lambda f:(0,0,1),bg='meadow',g=.62,x0=0,run=None,streak=0,skip=(),front=None,rise=.34,fx=lambda *a:None,face=lambda f:{},neg=(),drawn=None,shadow=1,lw=.70,roll=0,dash=None,under=None,os=1.2,sun=SUN,stop=None,hits=(),slow=None,blur=None),**k)
    def tm(s,f):
        """hit-stop: time nearly stands still for a moment as a blow lands. stop: (time, extra frames), ..."""
        if s.slow: return float(np.interp(f,*zip(*s.slow)))
        t=f+s.t0;c=0
        for a,n in s.stop or ():
            if t<=a+c: break
            if t<=a+c+n: return a+.7*(t-a-c)/(n+1)-s.t0
            c+=n
        return f-c
    def key(s,f):
        """which drawing is on screen: characters are drawn on twos, on ones only through a blow; the camera always moves on ones"""
        if getattr(s,'hold',None): return max((h if isinstance(h,tuple) else (h,h)) for h in s.hold if (h[0] if isinstance(h,tuple) else h)<=f)[1]
        if 'ks' not in s.__dict__:
            C=[]
            for a,n in s.stop or (): C+=[a-s.t0+sum(q for b,q in s.stop if b<a)+i for i in(-2,-1,0,1,n+1,n+2)]
            for a in s.hits: C+=[a-s.t0+i for i in(-1,0,1)]
            C=sorted({0,s.n,*[int(c) for c in C if 0<c<s.n]});s.ks=[q for a,b in zip(C,C[1:]) for q in range(a,b,2)]
        return max(q for q in s.ks if q<=f)
    def jam(s,f):
        """the frame shudders while time is held"""
        if s.slow and f>3: return (0,0)
        u=s.tm(f)%1;return (0,0) if u<.02 else ((22,-9) if f%2 else (-19,8))
def fxup(p,f,pr,m):
    """the uppercut leaves one clean swoosh behind the fist"""
    if 51<=f<53:
        n=12;t1=min(f,55.2);t0=max(49.6,f-2.6);T=np.linspace(t0,t1,n+1);C=np.array([pr(m[1].joint(t,'LeftHandFinger1')) for t in T],float);d=np.gradient(C,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;nn=np.stack([-d[:,1],d[:,0]],1);k=1-lin(f,54.5,57)
        for sc,off,c,al in((1.,0,(120,112,140),.55*k),(.55,8,(196,190,214),.7*k),(.16,-20,(255,255,255),.9*k)):
            w=np.linspace(0,1,n+1)**.8*46*sc;E=C+nn*off*np.linspace(0,1,n+1)[:,None];p.poly([tuple(x) for x in E+nn*w[:,None]]+[tuple(x) for x in (E-nn*w[:,None])[::-1]],c,al)
    auto(p,f,pr,m)
WAY={7:(1,.25,0),18:(1,.35,-.3),33:(1,-.35,.2),53:(-.5,1,0),74:(-1,.1,0),20:(1,.3,0)}
FAST={7:(0,'RightHand'),18:(0,'LeftHand'),53:(1,'LeftHand'),74:(1,'LeftFoot')}
def smear(p,f,pr,m):
    """for a drawing or two the fist is a streak of its own colour, from where it was to where it is"""
    T=[q[0] for q in HITS]+([46] if len(HITS)>2 else [])
    for t in T:
        if not -1.2<=f-t<(.3 if t!=46 else .9): continue
        if int(t) not in FAST: continue
        i,j=FAST[int(t)];n=9;q=np.linspace(f-(.42 if t==7 else .75),f,n);W=[m[i].joint(x,j) for x in q];C=np.array([pr(x) for x in W],float);L=np.hypot(*np.diff(C,axis=0).T).sum();u=np.linalg.norm(pr(W[-1]+[0,.62,0])-C[-1])
        if L<u*2.2: continue
        g=np.gradient(C,axis=0);g/=np.linalg.norm(g,axis=1)[:,None]+1e-6;N_=np.stack([-g[:,1],g[:,0]],1);w=(np.linspace(0,1,n)**.7*u)[:,None];c=((255,152,54),(255,206,140)) if i==0 else ((74,70,86),(150,144,170))
        p.poly([tuple(x) for x in C+N_*w]+[tuple(x) for x in (C-N_*w)[::-1]],c[0],.92)
        for o,h in((.45,.16),(-.2,.1),(-.7,.13)): p.poly([tuple(x) for x in C+N_*w*(o+h)]+[tuple(x) for x in (C+N_*w*(o-h))[::-1]],c[1],.9)
def flash(p,f,pr,m): smear(p,f,pr,m);auto(p,f,pr,m,1)
def gob(p,f,pr,m,t,un):
    """what a blow knocks out of a mouth: a few flat tears of spit that string out, tumble and fall for half a second"""
    v,u=(0,f-t) if t in(53,74) else (1,f-t)
    if not .6<=u<11: return
    hd=m[v].joint(t+.6,'Head');x,y=pr(hd+[.9 if v==0 else -.9,.2,.3]);w=np.array(WAY[int(t)],float);q=pr(hd+w)-pr(hd);a=math.atan2(q[1],q[0]) if t not in(33,74) else (math.atan2(.35,-1) if v else .35);R=random.Random(int(t)*7+1);z=1-math.exp(-u*.3)
    for i in range(7):
        b=a+R.uniform(-.38,.38);far=un*R.uniform(1.,4.4);sz=un*R.uniform(.07,.17)*(1-lin(u,5,11));X=x+math.cos(b)*(far*z+un*.9);Y=y+math.sin(b)*(far*z+un*.9)+un*.035*u*u;dx=math.cos(b)*far*.3*math.exp(-u*.3);dy=math.sin(b)*far*.3*math.exp(-u*.3)+un*.07*u;h=math.atan2(dy,dx);l=sz*(1.4+2.2*math.exp(-u*.35))
        if sz<1.5: continue
        T=[(X+math.cos(c)*sz*(1.05 if math.cos(c)>0 else 0)*math.cos(h)-math.sin(c)*sz*.62*math.sin(h),Y+math.cos(c)*sz*(1.05 if math.cos(c)>0 else 0)*math.sin(h)+math.sin(c)*sz*.62*math.cos(h)) for c in np.linspace(-math.pi/2,math.pi/2,9)]+[(X-math.cos(h)*l*1.6,Y-math.sin(h)*l*1.6)]
        o=[(X+(px-X)*1.0+math.copysign(1.6,px-X),Y+(py-Y)*1.0+math.copysign(1.6,py-Y)) for px,py in T];p.poly(o,(96,122,150));p.poly(T,(240,247,251))
def auto(p,f,pr,m,part=0):
    """each blow throws its own burst along the way it travels, then spit and chips that keep flying"""
    for t,P,k in HITS:
        u=f-t
        if not 0<=u<12: continue
        x,y=pr(P);un=np.linalg.norm(pr(P+[0,1.,0])-pr(P));w=np.array(WAY[int(t)],float);q=pr(P+w)-np.array([x,y]);a=math.atan2(q[1],q[0]);age=u*3 if u<1 else u+2;v_=np.array([math.cos(a),math.sin(a)])*un*(0 if part or u<.9 else min(.7+.35*u,2.2))
        burst(p,x+v_[0],y+v_[1],un*(2.5 if part else 1.75)*k**.5,age,int(t)+3,a,part)
        if not part: gob(p,f,pr,m,t,un*1.15)
        if u>=1 and not part and t!=53: spit(p,x,y,u*.9,11+t,1 if q[0]>=0 else -1,int(14*k))
def burst(p,x,y,s,age,seed,a,part=0):
    """flat shapes: a hot core for a drawing or two, then long slivers and torn flecks that travel, thin out and break up"""
    R=random.Random(seed);ca,sa=math.cos(a),math.sin(a);P=lambda r,v:(x+ca*r-sa*v,y+sa*r+ca*v)
    if part and age<2.6:
        n=15;c=[];g=1-age*.22
        for i in range(2*n): b=math.pi*i/n;fw=.5+.5*math.cos(b);l=s*g*((.55+1.15*fw**2)*R.uniform(.75,1.25) if i%2==0 else .30+.12*fw);c.append(P(math.cos(b)*l,math.sin(b)*l*.8))
        p.poly(c,(255,214,120));p.poly([(x+(X-x)*.72,y+(Y-y)*.72) for X,Y in c],(255,253,244))
    if part: return
    z=1-math.exp(-age*.55)
    for i in range(17):
        v=R.gauss(0,.42);l0=R.uniform(1.,3.4);w=s*R.uniform(.02,.06)*(1-lin(age,3,9));sp=s*l0*z;ln=s*R.uniform(.35,1.1)*(1-lin(age,2,9));b=a+v;cb,sb=math.cos(b),math.sin(b);X,Y=x+cb*sp,y+sb*sp+age*age*.5
        if w<.8 or ln<3: continue
        p.poly([(X-cb*ln*.5,Y-sb*ln*.5),(X-sb*w+cb*ln*.1,Y+cb*w+sb*ln*.1),(X+cb*ln*.6,Y+sb*ln*.6),(X+sb*w,Y-cb*w)],(255,250,236) if i%3 else (255,206,112))
def jolt(f):
    x=y=0
    for t,P,k in HITS: a,b=shake(f,t,.026*k,int(5+2*k));x+=a;y+=b
    return x,y
mid=lambda m,f,n='Hips':(m[0].joint(f,n)+m[1].joint(f,n))/2
def smooth(fn,f,r=3): return np.mean([fn(f+i) for i in range(-r,r+1)],0)
SH={};SL=LAND+9
near=lambda t,T,a,b:any(a<=t-q<b for q in T)
f0=lambda f:dict(A=('set','set'),B=('set','set'))
SH['1wide']=Shot(n=25,t0=26,mk=walkin,eye=lambda m,f:m[0].joint(35,'Head')+[-14+.08*(f-26)+7*sm(lin(f,34,49)),-5.4-1.2*sm(lin(f,34,49)),13.-1.5*sm(lin(f,34,49))],look=lambda m,f:(lambda k:hx(m,0,f,'Spine')*k+hx(m,1,f,'Spine')*(1-k))(.8-.18*sm(lin(f,26,42)))+[0,.8,0],fov=41,roll=-5,bg='coast',g=.66,x0=560,skip=('front',),face=f0)
SH['2eyesA']=Shot(n=14,mk=stare,eye=lambda m,f:m[0].joint(7,'Head')+[15,.1,5.5],look=lambda m,f:m[0].joint(7,'Head')*.75+m[0].joint(f,'Head')*.25+[0,-.45,0],fov=16.5,bg='close',g=.8,x0=1500,hold=[0,5,6,(8,11),(11,13)],turn=lambda f:(lambda P:next(v for t,v in reversed(P) if t<=f))([(0,(-46,-30)),(5,(10,30)),(6,(34,46)),(8,(22,26)),(12,(26,30))]),cam2=lambda f:(-12+1.5*f,0,1.),face=lambda f:dict(A=('set','set' if f<7 else 'grit')),drawn=lambda f:float(np.interp(f,[0,4.9,5,5.9,6,7.9,8,14],[-9,-9,3,3,11,11,7,7])),shadow=0,only='A')
SH['3eyesB']=Shot(os=1.5,n=12,mk=glare,eye=lambda m,f:m[1].joint(6,'Head')+[-15,-.4,6.5],look=lambda m,f:m[1].joint(6,'Head')*.2+hx(m,1,f)*.8+[-.2,.05,.1],fov=12.5,bg='close',g=.8,x0=3600,hold=[0,4,5,7,10],turn=lambda f:(lambda P:next(v for t,v in reversed(P) if t<=f))([(0,(44,-28)),(4,(-8,26)),(5,(-34,44)),(7,(-20,24)),(10,(-24,28))]),cam2=lambda f:(12-1.5*f,0,1.),face=lambda f:dict(B=('set','set') if f<5 else ('set','grit')),drawn=lambda f:float(np.interp(f,[0,3.9,4,4.9,5,6.9,7,12],[9,9,-3,-3,-11,-11,-7,-7])),shadow=0,only='B')
def ride(i,n,T0,o,l,k=1.):
    """over a shoulder: the camera is carried along with one of them, loosely"""
    q=lambda m,f:m[i].joint(T0,n)*(1-k)+hx(m,i,f,n)*k
    v=lambda c,f:np.array(c(f) if callable(c) else c,float);return dict(eye=lambda m,f:q(m,f)+v(o,f),look=lambda m,f:q(m,f)+v(l,f))
wide_=lambda f:1-sm(lin(f,-1.5,3))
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
SH['4dash']=Shot(n=11,t0=0,mk=sprint,dash=lambda f:.25,**ride(0,'Spine',5,[5.4,-4.6,13.4],[2.2,-1.5,0],1.),fov=60,roll=7,bg='cove',g=.8,x0=900,turn=lambda f:(-26,16),run=lambda f:26*f,streak=0,drawn=lambda f:float(np.interp(f,[0,5,10],[4,8,5])),under=lambda p,f,pr,m:strokes(p,f,1.,pr),skip=('front',),cam2=lambda f:(-40+5*f+((int(f)%2)*2-1)*5,((int(f)%4)-1.5)*3,1.),fx=fxd,face=lambda f:dict(A=('set','grit')),only='A')
def fxj(p,f,pr,m):
    """he comes over the camera: everything streams away from the point he left"""
    rays(p,960,900,44,900-20*f,int(f)//2,al=.6,w=.008)
    if f>=14: x,y=pr(m[0].joint(14,'LeftFoot')*[1,0,1]);impact.dust(p,x,y+6,230,int(f)-14,8);impact.debris(p,x,y,150,int(f)-14,9)
SH['4leap']=Shot(n=8,t0=13,mk=dash,hits=(14,),eye=lambda m,f:np.array([hp(m,0,17)+17.5-.55*(f-13),4.2,7.5]),look=lambda m,f:m[0].joint(f,'Spine')*[1,.85,1]+[0,1.4,0],fov=46,roll=9,drawn=lambda f:float(np.interp(f,[0,3,7],[-4,-10,-6])),turn=lambda f:(-30,20),bg='cove',g=.8,x0=1200,cam2=lambda f:(((int(f)%2)*2-1)*4,0,1.+.012*f),fx=fxj,face=lambda f:dict(A=('set','open')),only='A')
fc=lambda f:dict(A=('hit','open') if 53<=f<65.5 or 74<=f<84 else ('set','open' if near(f,(7,18,33,46),-1,3) else 'grit'),B=('hit','open') if near(f,(7,18),0,6) or 33<=f<39 else ('set','open' if near(f,(53,74),-1,4) else 'grit'))
mx=lambda m,f,r=3:float(smooth(lambda q:(m[0].joint(q,'Hips')+m[1].joint(q,'Hips'))/2,f,r)[0])
hp=lambda m,i,f:float(smooth(lambda q:m[i].joint(q,'Hips'),f,2)[0])
hb=lambda m,f:hp(m,1,f)
hy_=lambda m,f:float(smooth(lambda q:m[0].joint(q,'Hips'),f,3)[1])-8.2
hx=lambda m,i,f,n='Head':smooth(lambda q:m[i].joint(q,n),f,2)
def orb(az,y,D,ly,n='Hips',push=0.,t0=0,to=None,az2=None,sw=(0,1),y2=None):
    """a low camera standing round the fight: az 0 = side on, minus = behind the hero, plus = behind the rival. to: (from, until, who) slides over to one of them"""
    A=lambda f:math.radians(az if az2 is None else az+(az2-az)*sm(lin(f,*sw)));Y=lambda f:y if y2 is None else y+(y2-y)*sm(lin(f,*sw))
    def c(m,f):
        h=smooth(lambda q:(m[0].joint(q,n)+m[1].joint(q,n))/2,f,2)
        if to: u=sm(lin(f,to[0],to[1]));h=h*(1-u)+smooth(lambda q:m[to[2]].joint(q,n),f,2)*u
        return h
    return dict(eye=lambda m,f:(lambda h:np.array([h[0]+(D-push*(f-t0))*math.sin(A(f)),Y(f),h[2]+(D-push*(f-t0))*math.cos(A(f))]))(c(m,f)),look=lambda m,f:(lambda h:np.array([h[0],ly+.45*(h[1]-8.2),h[2]]))(c(m,f)))
def by(P,o,l,drift=lambda m,f:0.):
    """camera set down beside the point of contact"""
    return dict(eye=lambda m,f:P(m)+np.array(o,float),look=lambda m,f:P(m)+np.array(l,float)+drift(m,f))
def fxl(p,f,pr,m):
    """he comes down out of the leap: the grass jumps under his front foot"""
    if f>=-2:
        for i,(sd,k) in enumerate((('Left',150),('Right',120))): x,y=pr(m[0].joint(-1.4,sd+'ToeBase')*[1,0,1]);impact.dust(p,x,y+8,k,int(f+2),4+i);impact.debris(p,x,y,120,int(f+2),6+i)
    auto(p,f,pr,m)
SH['5combo']=Shot(hits=(-2,7,),rise=.1,n=12,t0=-5,under=flash,mk=trade,**ride(0,'Spine',2,lambda f:[5,-3-3*wide_(f),11.4+5.6*wide_(f)],lambda f:[2.6,1.3-2.5*wide_(f),0],.7),fov=57,roll=7,os=1.35,bg='coast',g=.7,x0=900,run=lambda f:12*f,cam2=lambda f:(jolt(f-5)[0]+shake(f,3,.014,6)[0],jolt(f-5)[1]+shake(f,3,.014,6)[1],1.),fx=fxl,face=fc)
sw_=lambda f:sm(lin(f,9.5,16.5))
def chain(o,w):
    """beside the first punch, then round behind his shoulder to the second without cutting"""
    def c(m,f):
        u=sw_(f);P=m[0].joint(7,'RightHand')+np.array(o[0],float)+np.array([.55*(hp(m,1,max(f,7))-hp(m,1,7)),0,0])*w;Q=m[0].joint(18,'LeftHand')+np.array(o[1],float)+np.array([.55*(hp(m,1,max(f,18))-hp(m,1,18)),0,0])*w
        return P*(1-u)+Q*u+np.array([0,-.9,2.6])*math.sin(math.pi*u)*(1-w*.8)
    return c
SH['5chain']=Shot(rise=.2,n=22,under=flash,mk=trade,t0=7,stop=[(7,2),(18,2)],eye=chain(([-5.6,-2.6,8.2],[-1.6,-2.4,10.2]),0),look=chain(([1.4,-.7,0],[1.6,-.5,0]),1),fov=47,roll=lambda f:-10+18*sw_(f),os=1.55,bg='coast',g=.77,x0=1900,cam2=lambda f:(*jolt(SH['5chain'].tm(f)+7),1.),fx=auto,face=fc)
SH['5body']=Shot(rise=.2,n=5,under=flash,mk=trade,t0=27,**ride(0,'Spine',29,[5,-3,10.6],[2.,1.5,0],.7),fov=56,roll=8,os=1.35,bg='coast',g=.85,x0=2300,cam2=lambda f:(*jolt(f+27),1.+.006*f),fx=auto,face=fc)
SH['5ribs']=Shot(rise=.2,n=8,under=flash,mk=trade,t0=32,stop=[(33,2)],**by(lambda m:m[0].joint(33,'RightHand'),[4.3,-2.6,9.6],[-.2,1.9,0],lambda m,f:np.array([.5*(hp(m,1,f)-hp(m,1,33)),0,0])),fov=50,roll=-8,bg='coast',g=.8,x0=2700,cam2=lambda f:(*jolt(f+32),1.+.004*f),fx=auto,face=fc)
SH['6miss']=Shot(rise=.2,n=9,mk=trade,t0=36,**ride(0,'Spine',41,[6,-3,10.8],[2.7,1.1,0],.7),fov=55,roll=8,os=1.35,bg='cove',g=.7,x0=2300,cam2=lambda f:(*jolt(f+36),1.+.004*f),face=fc)
SH['6duck']=Shot(rise=.2,n=6,under=flash,mk=trade,t0=45,stop=[(46,2)],**by(lambda m:m[1].joint(46,'Head'),[3,-1.,9.4],[-1.3,2.1,0]),fov=50,roll=-8,bg='cove',g=.8,x0=2600,cam2=lambda f:(-6*f,0,1.+.006*f),fx=auto,face=fc)
SH['6upper']=Shot(rise=.2,n=4,hits=(52,),under=flash,mk=trade,t0=49,**orb(38,2.8,17.2,10.9,push=.05,t0=48,az2=-6,sw=(49,54.5),y2=6.),fov=51,roll=9,bg='cove',g=.7,x0=2750,cam2=lambda f:(*jolt(f+49),1.+.03*sm(lin(f,4,7))),fx=fxup,face=fc)
def clods(p,f,n=16,seed=4,t0=0.):
    """earth and grass thrown up by the blow, hanging in front of the lens and behind him"""
    R=random.Random(seed)
    for i in range(n):
        z=R.choice((.5,.7,1.,1.9));x=R.choice((R.uniform(30,330),R.uniform(1000,1890),R.uniform(200,1700)));y=R.uniform(60,1000) if not 330<x<1250 else R.uniform(-40,190);vx=R.uniform(-26,10)*z;vy=-R.uniform(16,58)*z;u=f-t0;x+=vx*u;y+=vy*u+5.*z*u*u;s_=R.uniform(9,24)*z;a=R.uniform(0,6.3)+u*R.uniform(-.3,.3);k=R.randint(5,7);q=[R.uniform(.7,1.15) for _ in range(k)]
        P=[(x+math.cos(a+6.283*j/k)*s_*q[j],y+math.sin(a+6.283*j/k)*s_*q[j]*.8) for j in range(k)];O=[(x+(X-x)*(1+2.6/s_),y+(Y-y)*(1+2.6/s_)) for X,Y in P];p.poly(O,(38,28,26));p.poly(P,(134,106,80));p.poly([(x+(X-x)*.8-s_*.1,y+(Y-y)*.62-s_*.22) for X,Y in P],(172,142,108))
def fxh(p,f,pr,m): auto(p,f,pr,m);f>=53.6 and clods(p,f-53)
SH['6snap']=Shot(rise=.2,n=24,under=flash,mk=trade,t0=53,slow=[(0,0),(3,.7),(6,1.7),(20,4.3),(24,7.)],os=1.4,blur=(0,lambda f:.8 if f>58 else 0),**by(lambda m:m[0].joint(53,'Head'),[1.6,.9,9.6],[-.1,-.9,0],lambda m,f:np.array([-.8*max(0,f-53.6),.4*max(0,f-54),0])),fov=50,roll=lambda f:-10+1.6*(f-53),bg='cove',g=0.75,x0=3300,cam2=lambda f:(*jolt(f+53),1.+.03*f),fx=fxh,face=fc)
def fxk(p,f,pr,m):
    auto(p,f,pr,m)
    for i in range(14):
        b=79+i*.55;t=f-b
        if t<0: continue
        if i%3==0: R=random.Random(i);x,y=pr(m[0].joint(b,'Hips')*[1,0,0]+[-.5,0,R.uniform(-.5,2)]);impact.dust(p,x+t*9,y+10,80*R.uniform(.8,1.2),int(t),i)
SH['7kick']=Shot(n=11,mk=trade,t0=60,only='A',rise=.2,**by(lambda m:m[0].joint(64,'Head'),[9.4,-1.7,8.2],[.3,-1.7,0],lambda m,f:np.array([.35*(hp(m,0,f)-hp(m,0,64)),0,0])),fov=52,roll=8,bg='coast',g=.75,x0=3300,cam2=lambda f:(shake(f,-2,.012,12)[0],shake(f,-2,.012,12)[1],1.+.004*f),face=fc)
SH['7boot']=Shot(rise=.2,n=7,under=flash,mk=trade,t0=71,stop=[(74, 2)],**by(lambda m:m[1].joint(74,'LeftFoot'),[-1.4,-3.3,10.4],[.1,1.4,0],lambda m,f:np.array([-.8*max(0,f-74.6),1.1*max(0,f-74.6),0])),fov=50,roll=8,bg='coast',g=0.75,x0=3500,cam2=lambda f:(*jolt(f+71),1.+.004*f),fx=auto,face=fc)
DIG=79.3
def furrow(p,f,pr,m):
    """both heels plough the meadow open: two dark trails with a torn, lighter lip, dust rolling off behind"""
    for i in range(5):
        b=DIG+i*1.3
        if f>=b: x,y=pr(m[0].joint(b,('Left','Right')[i%2]+'Foot')*[1,0,1]+[-1.2,0,-1]);impact.dust(p,x-30,y+8,170-14*i,int(f-b),i*2,-.7)
    if f<=DIG: return
    for sd,k in(('Left',0),('Right',1)):
        n=14;T=np.linspace(DIG,f,n);C=[m[0].joint(t,sd+'Foot')*[1,0,1]+[.9,.02,0] for t in T];R=random.Random(k);w=[.62*min(1,(i+1)/3)*R.uniform(.8,1.2) for i in range(n)]
        side=lambda g,h:[pr(c+[0,0,g*x+h]) for c,x in zip(C,w)]
        lip=lambda g:[(x,y+random.Random(i*5+k).uniform(-5,3)) for i,(x,y) in enumerate(side(g*1.55,0))]
        p.poly([tuple(q) for q in lip(-1)]+[tuple(q) for q in lip(1)[::-1]],(150,122,92));p.poly([tuple(q) for q in side(-1,0)]+[tuple(q) for q in side(1,0)[::-1]],(88,66,52))
def fxs(p,f,pr,m):
    auto(p,f,pr,m)
    for k,sd in enumerate(('Left','Right')):
        if f>=DIG: x,y=pr(m[0].joint(DIG,sd+'Foot')*[1,0,1]);impact.debris(p,x,y,190,int(f-DIG),21+k,-55)
def fxr(p,f,pr,m):
    for i,(b,k) in enumerate(((9.,1.),(18.,.85),(23.,.7))):
        if b<=f<b+13:
            h=m[0].joint(b,'Hips')*[1,0,1];x,y=pr(h);un=np.linalg.norm(pr(h+[0,1.,0])-pr(h));impact.dust(p,x,y+6,un*5.*k,int(f-b),3+i);impact.debris(p,x,y,un*5.5*k,int(f-b),13+i,-20)
    for i in range(8):
        b=24+i*1.6;t=f-b
        if 0<=t<10: h=m[0].joint(b,('Left','Right')[i%2]+'Foot')*[1,0,1];x,y=pr(h);un=np.linalg.norm(pr(h+[0,1.,0])-pr(h));impact.dust(p,x+un*.8,y+6,un*(2.6-.18*i),int(t),i*2,.7)
def rut(p,f,pr,m):
    """two torn lines in the turf behind his boots"""
    if f<=23.5: return
    for sd,k in(('Left',0),('Right',1)):
        n=16;C=[m[0].joint(t,sd+'Foot')*[1,0,1]+[.5,.02,0] for t in np.linspace(23,f,n)];R=random.Random(k);w=[.55*min(1,(i+1)/3)*R.uniform(.8,1.2) for i in range(n)];side=lambda g:[tuple(pr(c+[0,0,g*x])[:2]) for c,x in zip(C,w)]
        p.poly(side(-1.5)+side(1.5)[::-1],(150,122,92));p.poly(side(-1)+side(1)[::-1],(88,66,52))
hr=lambda m,f:smooth(lambda q:m[0].joint(max(q,0),'Hips'),f,2)
SH['7roll']=Shot(n=42,mk=tumble,only='A',hits=ROLLS,under=rut,rise=.2,os=1.55,eye=lambda m,f:np.array([-47.-4*sm(lin(f,24,46)),2.6+1.6*sm(lin(f,20,40)),m[0].joint(40,'Hips')[2]+18.-5.5*sm(lin(f,25,41))]),look=lambda m,f:hr(m,f)*[1,.55,1]+[-1.5,3.6,0],fov=44,roll=lambda f:-8+11*sm(lin(f,6,34)),bg='cove',g=.74,x0=2900,skip=('front',),cam2=lambda f:(sum(shake(f,b,.02,7)[0] for b in ROLLS),sum(shake(f,b,.02,7)[1] for b in ROLLS),1.),blur=(0,lambda f:.42*(1-lin(f,16,25))),fx=fxr,face=lambda f:dict(A=('hit','open') if f<30 else ('set','grit')))
fx_=lambda m,f:float(np.mean([m[0].joint(min(q,20),'Hips')[0]*.5+m[1].joint(q,'Hips')[0]*.5 for q in np.arange(f-3,f+3.1)]))+9.*sm(lin(f,20,26))
def fxf(p,f,pr,m):
    if 13<=f<21: R=random.Random(5);x,y=pr(m[0].joint(13,'LeftFoot')*[1,0,1]);impact.dust(p,x-20,y+10,120,int(f)-13,5)
    if 15<=f<20: x,y=pr(m[1].joint(19,'Head')+[0,.6,0]);rays(p,x,y,26,620,f,al=.55,w=.007)
    auto(p,f,pr,m)
SH['7eyes']=Shot(os=1.6,n=10,mk=stare,t0=3,eye=lambda m,f:m[0].joint(7,'Head')+[15,.1,5.5],look=lambda m,f:m[0].joint(f,'Head')+[0,-.18,-.05],fov=7.6,bg='close',g=1.,x0=700,hold=[0,3,4,6],turn=lambda f:(lambda P:next(v for t,v in reversed(P) if t<=f))([(0,(-40,44)),(3,(10,6)),(4,(38,-16)),(6,(26,-6))]),cam2=lambda f:(-12+2*f,0,1.),face=lambda f:dict(A=('set','grit+')),drawn=lambda f:float(np.interp(f,[0,2.9,3,3.9,4,5.9,6,10],[19,19,6,6,-7,-7,-3,-3])),shadow=0,only='A')
SH['8charge']=Shot(rise=.12,n=9,mk=lambda:finish(0.),t0=9,hits=(14,),eye=lambda m,f:hx(m,1,f)+[4.5,.6,9.],look=lambda m,f:(lambda k:hx(m,0,f,'Spine')*k+hx(m,1,f)*(1-k))(.34+.16*sm(lin(f,11,16)))+[0,.2,0],fov=47,roll=8,os=1.25,bg='bluff',g=.72,x0=600,skip=('front',),cam2=lambda f:(0,0,1.+.004*f),under=fxf,face=lambda f:dict(A=('set','grit' if f<16 else 'open'),B=('set','grit')))
SH['8eyes']=Shot(os=1.6,n=6,mk=glare,t0=2,eye=lambda m,f:m[1].joint(6,'Head')+[-15,-.4,6.5],look=lambda m,f:m[1].joint(min(f,5+.25*(f-5)) if f>5 else f,'Head')+[0,-.42,-.18],fov=8.2,bg='close',g=1.,x0=3000,hold=[0,2,3],turn=lambda f:(lambda P:next(v for t,v in reversed(P) if t<=f))([(0,(36,34)),(2,(-12,4)),(3,(-36,-22))]),cam2=lambda f:(8-2*f,0,1.),face=lambda f:dict(B=('set','grit+' if f<4 else 'open+')),drawn=lambda f:float(np.interp(f,[0,1.9,2,2.9,3,6],[9,9,-2,-2,-8,-8])),shadow=0,only='B')
SH['8finish']=Shot(rise=.12,n=4,under=flash,mk=finish,stop=[(20,3)],t0=17,**orb(-44,2.8,17,9.6,to=(20.6,26,1),az2=-12,sw=(18,22.5),y2=5.),fov=52,roll=-9,os=1.25,bg='bluff',g=.72,x0=600,front=2560,neg=(20,),cam2=lambda f:(*shake(f+17,21,.017,10),1.+.05*sm(lin(f+17,20,22))),fx=fxf,face=lambda f:dict(A=('set','grit' if f<16 else 'open'),B=('hit','open') if f>=20 else ('set','grit')))
SH['8through']=Shot(rise=.12,n=12,stop=[(20,3)],under=flash,mk=finish,t0=20,**by(lambda m:m[0].joint(20.5,'RightHand'),[-6,-3.8,10.],[1.9,-1.2,0],lambda m,f:np.array([.5*(hp(m,1,f)-hp(m,1,20.5)),0,0])),fov=56,roll=-12,os=1.25,bg='bluff',g=.72,x0=1500,front=2560,cam2=lambda f:(*shake(f+20,21,.02,8),1.),fx=fxf,face=lambda f:dict(A=('set','open'),B=('hit','open')))
def fxu(p,f,pr,m):
    strokes(p,f,1-lin(f,SL,SL+12),pr)
    for h_,sz in((LAND,1.25),(SL,1.)):  # cracks run out from where he hit, flattened by the view
        if f>=h_:
            run=SH['9flight'].run;x0,y0=pr(np.array([0,0,1.2]));x0-=run(f)-run(h_);R=random.Random(h_);g_=min(1,.55+.25*(f-h_))
            for i in range(9):
                a=math.pi*(i+.5)/9*1.9+R.uniform(-.2,.2)-.4;L_=R.uniform(260,520)*sz*g_;P=[(x0,y0+14)];q=R.uniform(8,13)
                for k in range(1,6): P.append((x0+math.cos(a)*L_*k/5+R.uniform(-16,16),y0+14+math.sin(a)*L_*k/5*.26+R.uniform(-9,9)))
                U=[(x,y-q*(1-k/5.)*.6) for k,(x,y) in enumerate(P)];D_=[(x+4,y+q*(1-k/5.)) for k,(x,y) in enumerate(P)];p.poly(U+D_[::-1],(98,88,86))
    if f>=SL+1:  # the ground is torn open behind him: a dark furrow with clods along its lip
        run=SH['9flight'].run;b=SL+1;x0,y=pr(np.array([0,0,1.2]));back=min(run(f)-run(b),2600.);R=random.Random(3);n=26;xs=[x0+60-(back+90)*i/n for i in range(n+1)];w=[(16+26*math.sin(min(1,i/n*4)*math.pi/2))*min(1,(n-i)/5+.05,i/2.5+.05) for i in range(n+1)];j=lambda i,k:random.Random(int((xs[i]+run(f))//45)*7+k).uniform(.55,1.35)
        U=[(xs[i],y+16-w[i]*j(i,1)) for i in range(n+1)];D_=[(xs[i],y+16+w[i]*j(i,2)*.9) for i in range(n+1)];p.poly(U+D_[::-1],(152,126,106));p.poly(U+[(xs[i],y+16-w[i]*j(i,1)*.25) for i in range(n,-1,-1)],(116,96,88))
    for i in range(11):
        b=LAND+i*1.7;t=f-b
        if t<0: continue
        R=random.Random(i);x,y=pr(np.array([R.uniform(-2.5,2.5),0,R.uniform(-.6,1.8)]));impact.dust(p,x-t*58*(1-.55*lin(f,18,27)),y+12,R.uniform(150,215)*(1.35 if i in(0,6) else 1.),int(t),i,.8)
    for i in range(3):
        t=f-SL
        if t>=0: x,y=pr(np.array([-3.5+3.6*i,0,1.4]));impact.dust(p,x-t*24,y+14,[330,430,320][i],int(t),i+60,.8)
def fxl(p,f,pr,m):
    x0=pr(np.array([0,0,1.]))
    for i,(px,ln,sz,b) in enumerate(((-3.2,-1,520,0),(2.6,1,470,0),(-.4,-.3,620,1),(4.8,1,360,1),(-5.4,-1,380,2))):  # the first slam blows a wall of dirt up behind him
        t=f-LAND-b
        if t>=0: x,y=pr(np.array([px,0,-2.2]));impact.dust(p,x+ln*t*20-t*30,y+10,sz,int(t),i+120,ln)
    for h_,q_ in((LAND,330),(SL,190)):
        if h_<=f<h_+16: impact.debris(p,x0[0]-(f-h_)*22,x0[1],q_,int(f-h_),h_,-58)
    for i,(px,ln,sz) in enumerate(((-6.5,-1,300),(-2.5,-.6,240),(3.,.6,240),(7.,1,300))):  # second slam throws fresh dust out both ways, in front of him
        t=f-SL
        if t>=0: x,y=pr(np.array([px,0,3.2]));impact.dust(p,x+ln*t*26-t*14,y+16,sz,int(t),i+80,ln)
def cam7(f): a=shake(f,LAND,.034,10);b=shake(f,SL,.024,8);return a[0]+b[0]-120*(1-sm(lin(f,0,7))),a[1]+b[1],1+.05*sm(f/30)
SH['9flight']=Shot(hits=(LAND,SL),n=36,mk=flight,dash=lambda f:.85 if f<LAND else .5*(1-lin(f,LAND,LAND+9)),eye=lambda m,f:np.array([hb(m,f)-2-3*(1-sm(lin(f,0,LAND))),4.6,92*(28/92)**lin(f,0,LAND)+10*sm(lin(f,LAND+5,LAND+22))]),look=lambda m,f:np.array([hb(m,f),7.+5.*(1-sm(lin(f,1,LAND-1))),0]),fov=24,bg='track',g=.7,x0=0,run=lambda f:(f*120 if f<LAND else LAND*120+(f-LAND)*92-max(0,f-LAND)**2*2.2),streak=0,skip=('front',),cam2=cam7,fx=fxl,under=fxu,face=lambda f:dict(B=('hit','open' if f<LAND+4 else 'grit')),only='B')
def fxe(p,f,pr,m):
    for i in range(5): R=random.Random(i+40);impact.dust(p,R.uniform(0,1900)-f*R.uniform(3,7),1105,R.uniform(110,170),min(13,int(3+f*.45)),i)
SH['Aend']=Shot(hits=(6,8),skip=('front',),n=14,mk=after,turn=lambda f:(-20,-34) if f<4 else (0,44) if f<6 else (4,66) if f<10 else (10,22),eye=lambda m,f:m[0].joint(12,'Head')+[11,-2.6,13.5],look=lambda m,f:m[0].joint(12,'Head')*.2+m[0].joint(f,'Head')*.8+[.2,-2.9,0],fov=37,bg='low',g=.66,x0=2600,cam2=lambda f:(0,-14*f/30,1+.08*sm(f/30)),face=lambda f:dict(A=('set','open+' if f<4 else 'open+-' if f<8 else 'grit+-' if f<10 else 'grit+')),drawn=lambda f:float(np.interp(f,[0,8,16,26],[-5,4,5,-3])),only='A',shadow=0)
SH['Zend']=Shot(n=18,t0=14,mk=after,turn=lambda f:(lambda P:next(v for t,v in reversed(P) if t<=f))([(0,(20,40)),(4,(-10,-34)),(6,(-20,-34)),(8,(6,34)),(9,(10,46)),(10,(34,20)),(13,(52,-14))]),hold=[0,2,4,6,8,9,10,12,13,15],eye=lambda m,f:m[0].joint(24,'Head')+[15,-1.2,6],look=lambda m,f:m[0].joint(24,'Head')*.6+m[0].joint(f,'Head')*.4+[0,-.55,0],fov=12.5,bg='low',g=.9,x0=3300,cam2=lambda f:(0,0,1.),gaze=lambda f:(0,0) if f<12 else (15,9),face=lambda f:dict(A=('set','grit+' if f<17 else 'open+-' if f<21 else 'set+-' if f<24 else 'set+')),drawn=lambda f:float(np.interp(f,[0,4,8,9,10,18],[-8,-8,4,9,7,7])),only='A',shadow=0)
ORDER=list(SH);GV=np.array([[-400,0,-400],[-400,0,400],[400,0,400],[400,0,-400.]])
def frame(S,sh,m,f,cache):
    W,H=1920,1080;ro=sh.roll if callable(sh.roll) else (lambda t:sh.roll);k=sh.key(f);t=sh.tm(k)+sh.t0;tc=sh.tm(f)+sh.t0;eye,look=np.array(sh.eye(m,t),float),np.array(sh.look(m,t),float);lens=math.degrees(2*math.atan(math.tan(math.radians(sh.fov/2))*sh.os));neg=t in sh.neg and sh.tm(k)==k
    if cache.get('k')!=(t,neg):
        F=sh.face(t);V=[]
        for i,(mv,n) in enumerate(zip(m,'AB')):
            if mv is None or getattr(sh,'only',n)!=n: S.hide(n);S.hide(n+'h');continue
            a=mv.pose(t);a.expr,a.mouth=F.get(n,('set','set'));a.hurt=(sh.mk is not trade or t>(54 if n=='A' else 8)) and sh.mk not in(walkin,stare,glare,sprint,dash)
            if sh.drawn:  # the close-up head is a drawing: fold the model's own away behind it
                w=a.h.W[:NB,a.head]>.5;c_=a.G[a.head]-a.M@np.array([0,.05,.25]);a.P=a.P.copy();a.P[:NB][w]=c_+(a.P[:NB][w]-c_)*.05;a.P[NB:]=c_
            a.put(S);V.append(a);sh.drawn and S.hide(n+'h')
        if sh.shadow: S.put('ground',GV,[(0,1,2,3)],np.tile([0,1.,0],(4,1)),GV,np.tile([0,99.,0],(4,1)))
        else: S.hide('ground')
        d=S.shoot(eye,look,lens,ro(t),sh.sun);cache['feet']=[];Q=np.mean([a.G[a.head] if sh.drawn else mv.joint(t,'Hips') for a,mv in zip(V,[q for q,n in zip(m,'AB') if q is not None and getattr(sh,'only',n)==n])],0);cache['Q']=np.array([Q,Q+[0,4.,0]]);cache['uk']=S.project(cache['Q'])[:,:2]
        for a in V:
            for sd in('Left','Right'):
                w=np.flatnonzero(a.h.W[:NB,[a.h.names.index(sd+'Foot'),a.h.names.index(sd+'ToeBase')]].sum(1)>.5) if sd+'ToeBase' in a.h.names else np.flatnonzero(a.h.W[:NB,a.h.names.index(sd+'Foot')]>.5);Q=a.P[w];lo=Q[:,1].min();q=Q[Q[:,1]<lo+.35];cache['feet'].append((lo,q.mean(0),q.min(0),q.max(0)))
        cache['head']=[(a.n,a.G[a.head].copy(),a.mouth) for a in V];cache.update(k=(t,neg),L=ink(S,d,V,sh.sun,sh.lw*1.14/sh.os,((8,7,10),(250,250,250)) if neg else None),sh=S.shadow if sh.shadow else None)
    dx,dy,z=sh.cam2(sh.tm(f))[:3];j_=sh.jam(f);dx+=j_[0];dy+=j_[1];s=sh.os*z*W/S.w;M=np.array([[s,0,W/2+dx-S.w/2*s],[0,s,H/2+dy-S.h/2*s]]);M2=M.copy()*2;eye,look=np.array(sh.eye(m,tc),float),np.array(sh.look(m,tc),float);S.aim(eye,look,lens,ro(tc));uf=S.project(cache['Q'])[:,:2];z_=[complex(*(q[1]-q[0])) for q in(cache['uk'],uf)];z_=z_[1]/z_[0];A_=np.array([[z_.real,-z_.imag],[z_.imag,z_.real]]);A_=np.vstack([np.c_[A_,uf[0]-A_@cache['uk'][0]],[0,0,1]]);M2=(M@A_)*2;lay=lambda x:cv2.resize(cv2.warpAffine(x,M2,(2*W,2*H),flags=cv2.INTER_LINEAR),(W,H),interpolation=cv2.INTER_AREA)
    pr=lambda P:(M@np.r_[S.project(P)[:2],1])
    if neg:
        img=np.full((H,W,3),8,np.float32);p=Pen(img);x,y=pr([q for q in HITS if q[0]==t][0][1]);rays(p,x,y,74,430,f,al=1,w=.012);img=p.over(img)
    else:
        fw=(look-eye);yaw=math.atan2(-fw[0],-fw[2]);dist=np.linalg.norm(fw);pit=math.atan2(fw[1],math.hypot(fw[0],fw[2]));F_=S.foc*s;hy=H/2+dy+math.tan(pit)*F_;px=F_/dist
        ey0=np.array(sh.eye(m,sh.t0),float);xr=sh.x0*1.25+ey0[0]*px*.5
        if 'crest' not in cache: cache['crest']=crest(sh.bg,sh.g*1.02,xr)
        lift=max(0.,cache['crest']*sh.g*z*1.02-sh.rise*F_*eye[1]/math.hypot(fw[0],fw[2])) if sh.shadow else 0.
        img=backdrop(sh.bg,sh.g*z*1.02,hy,sh.x0*1.25+eye[0]*px*.5-dx+(sh.run(f)*1.25 if sh.run else 0),-yaw*F_*.35,sh.streak,sh.skip,lift,(sh.front,xr) if sh.front is not None else None)
        if sh.roll: c=cv2.getRotationMatrix2D((W/2,H/2),ro(tc),1.0+abs(ro(tc))*.021);img=cv2.warpAffine(img,c,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if sh.dash and sh.dash(f)>0: img=np.asarray(impact.dash(img.astype(np.float32),sh.dash(f),0,f),np.float32)
        if cache['sh'] is not None: q=cv2.GaussianBlur(lay(cache['sh']),(0,0),.8)[...,None]*.72;img=img*(1-q)+np.array([74,100,78.])*q
    if sh.shadow and not neg:  # a dark patch right under every sole that touches the grass
        p=Pen(img)
        for lo,c0,mn,mx in cache['feet']:
            q=1-lin(lo,.5,2.2)
            if S.project(np.array([[mn[0]-2,0,mn[2]-2],[mx[0]+2,0,mn[2]-2],[mn[0]-2,0,mx[2]+2],[mx[0]+2,0,mx[2]+2]]))[:,2].min()<1: continue  # behind the lens
            if q>0: y=min(lo,.25)+.06;g_=[pr(np.array([c0[0]+math.cos(a)*(mx[0]-mn[0]+1.5)*.5*q,y,c0[2]+math.sin(a)*(mx[2]-mn[2]+1.3)*.5*q])) for a in np.linspace(0,2*np.pi,28,False)];p.poly([(x_[0],x_[1]) for x_ in g_],(70,96,72),.95)
        img=p.over(img)
    if sh.under and not neg: p=Pen(img);sh.under(p,tc,pr,m);img=p.over(img)
    edge(cache['L'],M2/2,sh,f,W,H);L=lay(cache['L']);
    if sh.blur and not neg and sh.blur[1](tc)>0:  # the fastest drawings are smeared along the way he is travelling
        q=[pr(m[sh.blur[0]].joint(tc+x,'Spine'))[:2] for x in(-.5,.5)];v=(q[1]-q[0])*sh.blur[1](tc);n=int(min(np.linalg.norm(v),150))
        if n>5: K=np.zeros((n|1,n|1),np.float32);c=(n|1)//2;e=v/np.linalg.norm(v)*n/2;cv2.line(K,tuple(int(round(x)) for x in(c-e[0],c-e[1])),tuple(int(round(x)) for x in(c+e[0],c+e[1])),1.,1,cv2.LINE_AA);L=cv2.filter2D(np.asarray(L,np.float32),-1,K/K.sum(),borderType=cv2.BORDER_CONSTANT)
    img=img*(1-L[...,3:]/255)+L[...,2::-1]
    if sh.drawn:
        for n,G_,mo in cache['head']: u=pr(G_);dv=sh.drawn(sh.key(max(0,f-2)))-sh.drawn(k);drawn.TURN[:]=sh.turn(k) if getattr(sh,'turn',None) else (0,0);drawn.SWAY[:]=[dv*5.,abs(dv)*2.];px=S.foc*s/np.linalg.norm(G_-S.eye);os.environ.get('KEYS') and print('KEY',n,f,u,px,flush=True);drawn.GAZE[:]=sh.gaze(f) if getattr(sh,'gaze',None) else (0,0);img=drawn.draw(img,n,mo,f//2*2,drawn.place(n,u,px,sh.drawn(k)),min(1.6,.6+.12*f))
    if not neg: p=Pen(img);sh.fx(p,tc,pr,m);img=p.over(img)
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
