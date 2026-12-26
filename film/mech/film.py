"""Films the mechs: camera, layers, hit-stops, drawings on twos, glow. Each act file adds its shots with  SH['2_name']=Shot(...)."""
import sys,os,time,random,json,importlib,skia
from play import *;from stage import Stage;import impact,inkm,fxm,cv2
SUN=(-.45,.85,.55);TEX=os.environ.get('PLATES','/home/user/yyyyy/film/tex/')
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
    def __init__(s,**k): s.__dict__.update(dict(t0=0,step=1,cam2=lambda f:(0,0,1),bg='meadow',g=.62,x0=0,run=None,streak=0,skip=(),front=None,rise=.34,fx=lambda *a:None,face=lambda f:{},neg=(),drawn=None,shadow=1,lw=.70,roll=0,dash=None,under=None,os=1.2,sun=SUN,stop=None,hits=(),slow=None,blur=None,state=None,post=None),**k)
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
near=lambda t,T,a,b:any(a<=t-q<b for q in T)
mid=lambda m,f,n='Hips':(m[0].joint(f,n)+m[1].joint(f,n))/2
def smooth(fn,f,r=3): return np.mean([fn(f+i) for i in range(-r,r+1)],0)
hx=lambda m,i,f,n='Head':smooth(lambda q:m[i].joint(q,n),f,2)
hp=lambda m,i,f:float(smooth(lambda q:m[i].joint(q,'Hips'),f,2)[0])
mx=lambda m,f,r=3:float(smooth(lambda q:(m[0].joint(q,'Hips')+m[1].joint(q,'Hips'))/2,f,r)[0])
def ride(i,n,T0,o,l,k=1.):
    """over a shoulder: the camera is carried along with one of them, loosely"""
    q=lambda m,f:m[i].joint(T0,n)*(1-k)+hx(m,i,f,n)*k
    v=lambda c,f:np.array(c(f) if callable(c) else c,float);return dict(eye=lambda m,f:q(m,f)+v(o,f),look=lambda m,f:q(m,f)+v(l,f))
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
def strokes(p,f,k,pr):
    """the ground rushing by, drawn as long flat strokes"""
    if k<=.02: return
    R=random.Random(int(f)*7+1);y0=pr(np.array([0,0,-14.]))[1]
    for i in range(int(46*k)):
        u=R.random()**.8;y=y0+(1090-y0)*u;x=R.uniform(-500,1900);l=R.uniform(260,900)*(.5+u)*k;h=(1.5+9*u)*R.uniform(.5,1.2);p.poly([(x,y),(x+l*.25,y-h),(x+l,y-h*.15),(x+l*.7,y+h*.6)],R.choice([(150,178,134),(128,154,118),(118,144,112),(178,202,152)]),.9)
def clods(p,f,n=16,seed=4,t0=0.):
    """earth and grass thrown up by the blow, hanging in front of the lens and behind him"""
    R=random.Random(seed)
    for i in range(n):
        z=R.choice((.5,.7,1.,1.9));x=R.choice((R.uniform(30,330),R.uniform(1000,1890),R.uniform(200,1700)));y=R.uniform(60,1000) if not 330<x<1250 else R.uniform(-40,190);vx=R.uniform(-26,10)*z;vy=-R.uniform(16,58)*z;u=f-t0;x+=vx*u;y+=vy*u+5.*z*u*u;s_=R.uniform(9,24)*z;a=R.uniform(0,6.3)+u*R.uniform(-.3,.3);k=R.randint(5,7);q=[R.uniform(.7,1.15) for _ in range(k)]
        P=[(x+math.cos(a+6.283*j/k)*s_*q[j],y+math.sin(a+6.283*j/k)*s_*q[j]*.8) for j in range(k)];O=[(x+(X-x)*(1+2.6/s_),y+(Y-y)*(1+2.6/s_)) for X,Y in P];p.poly(O,(38,28,26));p.poly(P,(134,106,80));p.poly([(x+(X-x)*.8-s_*.1,y+(Y-y)*.62-s_*.22) for X,Y in P],(172,142,108))
SH={}
GV=np.array([[-400,0,-400],[-400,0,400],[400,0,400],[400,0,-400.]])
SOFT=[False]  # True while the plate on screen already has the muting painted in (plates.MUTED)
def air(img,un):
    """the painted place steps back behind the fighters: greyer, paler, and softer the closer the camera is to them (un = pixels per world unit)"""
    g=img.mean(2,keepdims=True);x=img if SOFT[0] else (g+(img-g)*.80)*.91+np.array([222,216,204.])*.09;k=min(3.4,max(0.,(un-24)/26))
    return cv2.GaussianBlur(x.astype(np.float32),(0,0),k) if k>.35 else x
def seat(L,img,gy,un):
    """sit the figures in the same light and air as the place: sky wraps round their edges, the ground's haze and bounce climb their legs"""
    a=L[...,3:]/255;h=img.shape[0];sm_=cv2.resize(img,(480,270),interpolation=cv2.INTER_AREA).astype(np.float32);bl=cv2.resize(cv2.GaussianBlur(sm_,(0,0),9),(1920,1080));e=cv2.resize(cv2.GaussianBlur(cv2.resize(a[...,0].astype(np.float32),(480,270),interpolation=cv2.INTER_AREA),(0,0),2.2),(1920,1080))[...,None]
    c=L[...,2::-1].astype(np.float32);w=np.clip((1-e)*1.25,0,.5)*.62;y=np.arange(h)[:,None,None];r=np.clip((y-(gy-8.5*un))/(8.5*un+1e-3),0,1)**1.5*.24;c=c*(1-r)+np.array([128,158,156.])*a*r;c=c*(1-w)+bl*a*w;return np.dstack([c[...,::-1],L[...,3]])
VIG=(lambda x,y:1-.11*np.clip((x*x+y*y)-.45,0,1.2)**1.2)(*np.meshgrid(np.linspace(-1,1,1920),np.linspace(-1,1,1080)))[...,None].astype(np.float32)
def finish_(img,f):
    """one grade over everything, so drawing, paint and effects share a print"""
    x=np.clip(img,0,255).astype(np.float32);x=x*.72+cv2.GaussianBlur(x,(0,0),1.1)*.28;hi=cv2.GaussianBlur(cv2.resize(np.maximum(x-212,0),(480,270),interpolation=cv2.INTER_AREA),(0,0),7);x=x+cv2.resize(hi,(1920,1080))*.55
    u=x/255;u=u*.86+.14*u*u*(3-2*u);l=u.mean(2,keepdims=True);u=l+(u-l)*.95;u=u*np.array([.985,.995,1.0])+np.array([.016,.010,.006])*(1-u);n=np.random.default_rng(int(f)//2).normal(0,1.5,(540,960,1)).astype(np.float32);return u*255*VIG+cv2.resize(n,(1920,1080))[...,None]
def frame(S,sh,m,f,cache):
    W,H=1920,1080;ro=sh.roll if callable(sh.roll) else (lambda t:sh.roll);k=sh.key(f);t=sh.tm(k)+sh.t0;tc=sh.tm(f)+sh.t0;fxm.NOW=(f,lambda g:sh.tm(g)+sh.t0,tc);eye,look=np.array(sh.eye(m,t),float),np.array(sh.look(m,t),float);lens=math.degrees(2*math.atan(math.tan(math.radians(sh.fov/2))*sh.os));neg=t in sh.neg and sh.tm(k)==k
    if cache.get('k')!=(t,neg):
        V=[]
        for i,(mv,n) in enumerate(zip(m,'AB')):
            if mv is None or getattr(sh,'only',n)!=n: S.hide(n);continue
            a=mv.pose(t);a.dmg,a.power,a.eyes,a.rattle,a.glow,a.hidden,a.shown=0,1.,1.,0.,{},set(),set()
            for k,v in (sh.state(t).get(n,{}) if sh.state else {}).items(): setattr(a,k,v)
            a.put(S);V.append(a)
        if sh.shadow: S.put('ground',GV,[(0,1,2,3)],np.tile([0,1.,0],(4,1)),GV,np.tile([0,99.,0],(4,1)))
        else: S.hide('ground')
        d=S.shoot(eye,look,lens,ro(t),sh.sun);cache['feet']=[];Q=np.mean([mv.joint(t,'Hips') for mv in [q for q,n in zip(m,'AB') if q is not None and getattr(sh,'only',n)==n]],0);cache['Q']=np.array([Q,Q+[0,4.,0]]);cache['uk']=S.project(cache['Q'])[:,:2]
        for a in V:
            for sd in('Left','Right'):
                Q=a.foot(sd);lo=Q[:,1].min();q=Q[Q[:,1]<lo+.35];cache['feet'].append((lo,q.mean(0),q.min(0),q.max(0)))
        cache['spot']={a.n:{k:a.spot(k) for k in a.K.pts} for a in V};cache.update(k=(t,neg),L=inkm.ink(S,d,V,sh.sun,sh.lw*.80/sh.os,((8,7,10),(250,250,250)) if neg else None),glow=S.glow,sh=S.shadow if sh.shadow else None)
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
        SOFT[0]=sh.bg in('g_cove','g_track');img=air(img,px)
        if cache['sh'] is not None: q=cv2.GaussianBlur(lay(cache['sh']),(0,0),1.2)[...,None];img=img*(1-q*np.array([.46,.50,.58]))
    if sh.shadow and not neg:  # a dark patch right under every sole that touches the grass
        p=Pen(img)
        for lo,c0,mn,mx in cache['feet']:
            q=1-lin(lo,.5,2.2)
            if S.project(np.array([[mn[0]-2,0,mn[2]-2],[mx[0]+2,0,mn[2]-2],[mn[0]-2,0,mx[2]+2],[mx[0]+2,0,mx[2]+2]]))[:,2].min()<1: continue  # behind the lens
            if q>0: y=min(lo,.25)+.06;g_=[pr(np.array([c0[0]+math.cos(a)*(mx[0]-mn[0]+1.5)*.5*q,y,c0[2]+math.sin(a)*(mx[2]-mn[2]+1.3)*.5*q])) for a in np.linspace(0,2*np.pi,28,False)];p.poly([(x_[0],x_[1]) for x_ in g_],(44,58,52),.62)
        img=p.over(img)
    if sh.under and not neg: p=Pen(img);sh.under(p,tc,pr,m);img=p.over(img)
    edge(cache['L'],M2/2,sh,f,W,H);L=lay(cache['L']);
    if sh.blur and not neg and sh.blur[1](tc)>0:  # the fastest drawings are smeared along the way he is travelling
        q=[pr(m[sh.blur[0]].joint(tc+x,'Spine'))[:2] for x in(-.5,.5)];v=(q[1]-q[0])*sh.blur[1](tc);n=int(min(np.linalg.norm(v),150))
        if n>5: K=np.zeros((n|1,n|1),np.float32);c=(n|1)//2;e=v/np.linalg.norm(v)*n/2;cv2.line(K,tuple(int(round(x)) for x in(c-e[0],c-e[1])),tuple(int(round(x)) for x in(c+e[0],c+e[1])),1.,1,cv2.LINE_AA);L=cv2.filter2D(np.asarray(L,np.float32),-1,K/K.sum(),borderType=cv2.BORDER_CONSTANT)
    if not neg: g0=np.asarray(cache['Q'][0],float)*[1,0,1];L=seat(L,img,float(pr(g0)[1]) if sh.shadow else 5000.,px)
    img=img*(1-L[...,3:]/255)+L[...,2::-1]
    if not neg and cache['glow'].any():  # light given off by cores, seams and eyes spills a little over the drawing
        g=lay(cache['glow']);sml=cv2.resize(g,(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(sml,(0,0),3)*.55+cv2.GaussianBlur(sml,(0,0),11)*.55;img=img+cv2.resize(b,(W,H))[...,::-1]*.75*(1-img/330)
    pr.spot=cache['spot']
    if not neg: p=Pen(img);sh.fx(p,tc,pr,m);img=p.over(img)
    if sh.post and not neg: img=sh.post(img,tc,pr,m)
    return np.clip(img if neg else finish_(img,f),0,255).astype('u1')
if __name__=='__main__':
    # film.py outdir width shot[:f,f..] ...  |  film.py outdir width all part parts  |  ACTS=2 film.py ... loads only act2.py
    import film;SH=film.SH;[importlib.import_module('act'+a) for a in os.environ.get('ACTS','1,2,3,4').split(',') if os.path.exists(f'act{a}.py')];ORDER=list(SH)
    o,w=sys.argv[1],int(sys.argv[2]);os.makedirs(o,exist_ok=True);S=Stage(w,w*9//16);st=0;job=[];part,parts=(int(sys.argv[4]),int(sys.argv[5])) if sys.argv[3]=='all' else (0,1);want={a.split(':')[0]:a.partition(':')[2] for a in sys.argv[3:]}
    tot=sum(SH[n].n for n in ORDER)
    for n in ORDER:
        for f in range(SH[n].n): job.append((n,f,st+f))
        st+=SH[n].n
    if sys.argv[3]=='all': job=job[tot*part//parts:tot*(part+1)//parts]
    else: job=[j for j in job if j[0] in want and (not want[j[0]] or str(j[1]) in want[j[0]].split(','))]
    cur=None;t=time.time()
    for n,f,g in job:
        if cur!=n: film.HITS=HITS;m=SH[n].mk();cache={};cur=n
        cv2.imwrite(f'{o}/{g:04d}.jpg',film.frame(S,SH[n],m,f,cache),[1,95])
    print('done',len(job),round(time.time()-t),tot)

