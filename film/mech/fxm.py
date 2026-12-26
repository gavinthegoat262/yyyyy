"""Giant-scale flat cartoon effects for the two mechs.  p = Pen(img); draw; img = p.over(img).

Images are BGR (uint8 or float 0..255), colours given to a Pen are RGB.  un = pixels per world unit (a mech is 17.5 units).
age = frames since the event (float; may crawl for slow motion).  Outside an effect's life nothing is drawn.
ang = screen degrees, 0 right, 90 down, -90 up.  Every effect is a pure function of its arguments (seeded).
"""
import math, random
import numpy as np, cv2, skia
import impact
from ink3d import spath

LIFE=dict(clash=15,sparks=17,plates=44,oil=22,smoke=1e9,steam=34,groundburst=46,dustwall=42,ringwave=16,windgrass=18,slash=6,splash=64,embers=1e9,impactframe=4)
INK=(30,24,30);WHITE=(255,255,250);HOT=(255,240,150);AMB=(255,176,56);RED=(214,84,30)
DUST=((146,124,98),(203,184,146),(238,226,192))
SOIL=((52,37,32),(92,65,48),(142,105,72))
TURF=((58,88,54),(98,132,76),(140,168,102))
SMOKE=((50,48,57),(84,82,93),(122,121,133))
STEAM=((176,196,212),(224,234,241),(255,255,255))
SEA=((112,168,204),(184,218,236),(255,255,255))
OIL=((13,9,13),(27,20,26),(104,74,98))
STEEL=((226,232,238),(134,146,164),(66,72,92))
LAVA=((92,88,98),(52,48,58),(26,22,30))

class Pen:
    def __init__(s,img): s.h,s.w=img.shape[:2];s.sf=skia.Surface(s.w,s.h);s.c=s.sf.getCanvas()
    def poly(s,P,col,al=1.,smooth=False):
        p=spath(np.array(P,float),None,True) if smooth else skia.Path()
        if not smooth: p.addPoly([skia.Point(*map(float,q)) for q in P],True)
        s.c.drawPath(p,skia.Paint(Color=skia.Color(*col,int(255*al)),AntiAlias=True))
    def circ(s,x,y,r,col): s.c.drawCircle(float(x),float(y),float(r),skia.Paint(Color=skia.Color(*col),AntiAlias=True))
    def over(s,img): p=s.sf.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32);k=p[...,3:]/255;return img*(1-k)+p[...,2::-1]*k

# ------------------------------------------------------------------ helpers
cl=lambda v,a=0.,b=1.:max(a,min(b,v))
lin=lambda f,a,b:cl((f-a)/(b-a))
sm=lambda u:u*u*(3-2*u)
def rng(seed,k=0): return random.Random(int(seed)*7919+k*104729+17)
def _path(P):
    q=skia.Path();q.addPoly([skia.Point(float(a),float(b)) for a,b in P],True);return q
def _fill(p,P,col,al=1.,ink=None,iw=0.,mode=None):
    q=P if isinstance(P,skia.Path) else _path(P)
    if ink: p.c.drawPath(q,skia.Paint(Color=skia.Color(*ink,int(255*al)),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=float(iw*2),StrokeJoin=skia.Paint.kRound_Join))
    k=skia.Paint(Color=skia.Color(*col,int(255*al)),AntiAlias=True)
    if mode is not None: k.setBlendMode(mode)
    p.c.drawPath(q,k)
ATOP,OUT=skia.BlendMode.kSrcATop,skia.BlendMode.kDstOut
def _trail(P,w,head=.8):
    """tapered streak through points P (tail first): thickest near the head, pointed at both ends"""
    n=len(P);l=[];r=[]
    for i,(x,y) in enumerate(P):
        a=P[max(0,i-1)];b=P[min(n-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy) or 1.
        u=i/(n-1);e=(u/head)**1.1 if u<head else max(0.,1-(u-head)/(1-head))**.6;o=w*.5*e
        l.append((x-dy/d*o,y+dx/d*o));r.append((x+dy/d*o,y-dx/d*o))
    return l+r[::-1]
def _blob(x,y,r,ph):
    n=int(cl(r/1.5,14,96));a=np.linspace(0,2*math.pi,n,False);q=r*(1+.055*np.sin(2*a+ph)+.04*np.sin(3*a+ph*2.3)+.02*np.sin(5*a-ph))
    return list(zip((x+np.cos(a)*q).tolist(),(y+np.sin(a)*q).tolist()))
def mass(p,groups,tones,holes=None,lx=-.34,ly=-.5,clipy=None):
    """billows: groups of lobes (x,y,r,phase) back to front; each group is one silhouette with a shadow side and lit caps on its sunny side.
    holes[i] = lobes that eat group i away, so it dies as thinning crescents"""
    if not groups: return
    p.c.save()
    if clipy is not None: p.c.clipRect(skia.Rect.MakeLTRB(-9999,-9999,9999,float(clipy)),True)
    dk,mid,lit=tones
    for i,g in enumerate(groups):
        g=[q for q in g if q[2]>.8]
        if not g: continue
        W=sum(q[2]**2 for q in g);cx=sum(q[0]*q[2]**2 for q in g)/W;cy=sum(q[1]*q[2]**2 for q in g)/W;S=math.sqrt(W)
        p.c.saveLayer(None,None)
        for x,y,r,h in g: _fill(p,_blob(x,y,r,h),dk)
        for x,y,r,h in g:
            if ((x-cx)*lx+(y-cy)*ly)/S>-.34: _fill(p,_blob(x+lx*r*.34,y+ly*r*.40,r*.88,h),mid,mode=ATOP)
        for x,y,r,h in g:
            if ((x-cx)*lx+(y-cy)*ly)/S>.17 and r>S*.24: _fill(p,_blob(x+lx*r*.62,y+ly*r*.80,r*.66,h+1),lit,mode=ATOP)
        for x,y,r,h in (holes[i] if holes else ()):
            if r>.8: _fill(p,_blob(x,y,r,h),(0,0,0),mode=OUT)
        p.c.restore()
    p.c.restore()
def _jets(p,J,t,g,k,tones,ground,wet=False,shrink=(8,26),foot=1.):
    """ropes of matter thrown up: each is a chain of lumps with graded speeds, so it stretches, hangs, necks, parts and falls.
    J = [(x,y,angle,speed,width,seed,delay)]; all of J becomes one silhouette with one shadow side"""
    dk,mid,lit=tones;A=[]
    for x,y,a,v,w,sd,dl in J:
        q=rng(sd,2);tt=t-dl
        if tt<=0: continue
        n=7;P=[];R=[]
        for j in range(n):
            u=j/(n-1);P.append(_fly(x,y,v*((.10 if foot==1 else .28)+(.90 if foot==1 else .72)*u)*q.uniform(.93,1.05),a+q.uniform(-.05,.05)*u,tt,g,k));R.append(w*(1.15-.80*u)*(foot+(1-foot)*min(1,u/.55))*q.uniform(.75,1.25)*min(1,.45+tt*.22)*(1-lin(tt,*shrink)*.8))
        if all(b>ground+r for (_,b),r in zip(P,R)): continue
        C=[];W=[];m=5 if wet else 4
        for j in range(n-1):
            d=math.hypot(P[j+1][0]-P[j][0],P[j+1][1]-P[j][1]);nk=cl(1-(d/(R[j]+R[j+1]+1e-3)-1.1)/(2.6 if wet else 1.9))
            for i in range(m):
                u=i/m;C.append((P[j][0]+(P[j+1][0]-P[j][0])*u,P[j][1]+(P[j+1][1]-P[j][1])*u));W.append((R[j]+(R[j+1]-R[j])*u)*max(0.,1-(1.35-1.35*nk)*math.sin(math.pi*u)**.8)*(1 if wet else q.uniform(.72,1.22)))
        C.append(P[-1]);W.append(R[-1]*.5);A.append((C,W,P,R,q.randint(0,999)))
    def rope(C,W,o,s,oy=0.):
        l=[];r=[];N=len(C)
        for i,(x,y) in enumerate(C):
            a=C[max(0,i-1)];b=C[min(N-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy) or 1.;nx,ny=dy/d,-dx/d
            if nx>0: nx,ny=-nx,-ny
            w=W[i];l.append((x+nx*w*(o+s),y+ny*w*(o+s)+oy*w));r.append((x+nx*w*(o-s),y+ny*w*(o-s)+oy*w))
        return l+r[::-1]
    p.c.save();p.c.clipRect(skia.Rect.MakeLTRB(-9999,-9999,9999,float(ground)),True);p.c.saveLayer(None,None)
    lump=(lambda x,y,r,h:_blob(x,y,r,h)) if wet else _rock
    for C,W,P,R,h in A:
        _fill(p,rope(C,W,0,1),dk)
        for j,((x,y),r) in enumerate(zip(P,R)): _fill(p,lump(x,y,r*(1.05 if wet else (1.25 if (h+j)%3==0 else .85)),h+j),dk)
    for C,W,P,R,h in A:
        _fill(p,rope(C,W,.24,.72),mid,mode=ATOP)
        for j,((x,y),r) in enumerate(zip(P,R)): _fill(p,lump(x-r*.26,y-r*.26,r*(.88 if wet or (h+j)%3==0 else .6),h+j),mid,mode=ATOP)
    for C,W,P,R,h in A:
        a=h%5;b=len(C)-(h//7)%4;_fill(p,rope(C[a:b],W[a:b],.52,.26),lit,mode=ATOP)
        for j,((x,y),r) in enumerate(zip(P,R)):
            if j>2: _fill(p,lump(x-r*.42,y-r*.45,r*.5,h+j),lit,mode=ATOP)
    p.c.restore();p.c.restore()
def _rock(x,y,r,h):
    q=rng(int(h*7),3);n=7;rot=h+q.uniform(0,1);return [(x+math.cos(rot+i/n*math.tau)*r*c,y+math.sin(rot+i/n*math.tau)*r*c*.9) for i,c in enumerate([q.uniform(.7,1.15) for _ in range(n)])]
def _slab(p,X,Y,f,th,rot,lt,md,dk,iw,hot=None,shade=True):
    """a flat plate (outline f, thickness th) turned in space: lit or shaded face, dark edge, ink"""
    A,B,C=rot;R=cv2.Rodrigues(np.array([A,0,0.]))[0]@cv2.Rodrigues(np.array([0,B,0.]))[0]@cv2.Rodrigues(np.array([0,0,C]))[0]
    t=np.array([0,0,th]);F=(f+t)@R.T;G=(f-t)@R.T;N=R[:,2];back=N[2]<0
    if back: F,G,N=G,F,-N
    at=lambda M:[(X+u[0],Y+u[1]) for u in M];U,V=at(F),at(G);hull=cv2.convexHull(np.float32(U+V))[:,0];m=len(f)
    if m>5:                                                     # torn outline: keep its notches instead of the hull
        for i in range(m):
            j=(i+1)%m;_fill(p,cv2.convexHull(np.float32([U[i],U[j],V[j],V[i]]))[:,0],dk,ink=INK,iw=iw)
        _fill(p,V,dk);_fill(p,U,dk)
        for i in range(m): j=(i+1)%m;_fill(p,cv2.convexHull(np.float32([U[i],U[j],V[j],V[i]]))[:,0],dk)
    else: _fill(p,hull,dk,ink=INK,iw=iw)
    c=lt if float(N@np.array([-.45,-.72,.53]))>.42 else md;_fill(p,U,c)
    L=lambda a,b,u:(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
    if shade and m>3:
        if c is lt: _fill(p,[U[0],U[1],L(U[1],U[2],.55),L(U[0],U[m-1],.4)],md)
        else: _fill(p,[U[0],U[1],L(U[1],U[2],.16),L(U[0],U[m-1],.16)],lt)
    if hot:
        for i in range(2,m-1): _fill(p,[U[i],U[i+1],L(U[i+1],(X,Y),.16),L(U[i],(X,Y),.16)],hot)
    p.c.drawPath(_path(U),skia.Paint(Color=skia.Color(*INK),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=float(iw*.75),StrokeJoin=skia.Paint.kRound_Join))
def _clod(p,x,y,r,rot,seed,cap=False,al=1.):
    """lump of earth: dark body, lit upper facet, optional turf cap that turns with it"""
    q=rng(seed,5);n=q.randint(5,7);R=[q.uniform(.72,1.2) for _ in range(n)]
    P=[(x+math.cos(rot+i/n*math.tau)*r*R[i],y+math.sin(rot+i/n*math.tau)*r*R[i]*.86) for i in range(n)]
    _fill(p,P,SOIL[1],ink=SOIL[0],iw=max(1.,r*.09))
    k=max(range(n),key=lambda i:-P[i][1]-P[i][0]*.5);T=[P[(k-1)%n],P[k],P[(k+1)%n],(x+r*.12,y-r*.02)]
    _fill(p,T,SOIL[2])
    if cap:
        a,b,c=P[0],P[1],P[2];o=.42;C=[a,b,c]+[(j[0]+(x-j[0])*o,j[1]+(y-j[1])*o) for j in (c,((b[0]+c[0])/2,(b[1]+c[1])/2),b,a)]
        _fill(p,C,TURF[1],ink=TURF[0],iw=max(1.,r*.07));_fill(p,[a,b,(b[0]+(x-b[0])*.2,b[1]+(y-b[1])*.2),(a[0]+(x-a[0])*.2,a[1]+(y-a[1])*.2)],TURF[2])

def _drop(x,y,r,d,k):
    c,s_=math.cos(d),math.sin(d);return [(x+c*u*r-s_*v*r,y+s_*u*r+c*v*r) for u,v in ((1,0),(.8,.6),(.3,.95),(-.3,.85),(-.9*k,.35),(-1.9*k,0),(-.9*k,-.35),(-.3,-.85),(.3,-.95),(.8,-.6))]
# ------------------------------------------------------------------ sparks and impact
def _fly(x,y,v,a,t,g,k=.13,floor=None):
    """drag + gravity; one bounce on the floor"""
    e=(1-math.exp(-k*t))/k;X=x+math.cos(a)*v*e;Y=y+math.sin(a)*v*e+.5*g*t*t
    if floor is not None and Y>floor: Y=floor-(Y-floor)*.45
    return X,Y
def _spark(p,x,y,un,t,life,v,a,w,ln,g,floor):
    if not 0<=t<life: return
    k=1-t/life;P=[_fly(x,y,v,a,max(0,t-ln*(1-i/6)),g,floor=floor) for i in range(7)]
    if math.hypot(P[-1][0]-P[0][0],P[-1][1]-P[0][1])<2: return
    w=max(1.6,w*(.35+.65*k));_fill(p,_trail(P,w*2.1),RED if k<.35 else AMB);_fill(p,_trail(P[1:],w),HOT if k<.6 else WHITE)
def sparks(p,x,y,un,age,seed,ang=-90,spread=50,n=34,floor=None,size=1.):
    """shower of short bright streaks thrown round ang +- spread degrees, falling and bouncing once"""
    if not 0<=age<LIFE['sparks']: return
    q=rng(seed);U=un*size;fl=y+U*9 if floor is None else floor
    q2=q;q=rng(seed,6)
    if age<2.2:                                                # small hard star at the source so the shower has a cause
        k=(1.,1.25,.6)[int(age)];M=[(i*.9+q.uniform(-.2,.2),(2.6 if i%2 else 1.5)*q.uniform(.7,1.2)) for i in range(7)];t=math.radians(ang)
        _fill(p,_star(x,y,t,U,q,k,M,.45),AMB,ink=RED,iw=U*.04);_fill(p,_star(x,y,t,U,q,k*.6,M,.5),WHITE)
    q=q2
    for i in range(n):
        a=math.radians(ang+q.gauss(0,.55)*spread);v=U*(q.uniform(1.6,2.8) if i%5==0 else q.uniform(.6,1.8));l=q.uniform(7,16.5);d=q.uniform(0,2.6);w=U*q.uniform(.07,.17)
        _spark(p,x,y,U,age-d+1.,l,v,a,w,q.uniform(1.2,2.6),U*.07,fl)
def _star(x,y,a,un,q,k,arms,core=1.):
    """lopsided flat star; arms = (angle offset, length) in units"""
    P=[];m=len(arms)
    for i,(da,r) in enumerate(arms):
        nx=arms[(i+1)%m];nb=nx[0]+(math.tau if i==m-1 else 0);t=a+da;P.append((x+math.cos(t)*r*un*k,y+math.sin(t)*r*un*k))
        c=a+(da+nb)/2;ir=min(r,nx[1])*un*k*.28+un*core*k;P.append((x+math.cos(c)*ir,y+math.sin(c)*ir))
    return P
NOW=None
def since(age):
    """film frames gone by since something that happened `age` ago, however slowly time is running"""
    if NOW is None: return int(age)
    f,tm,t=NOW;k=0
    while k<9 and f-k-1>=0 and tm(f-k-1)>=t-age-.02: k+=1
    return k
def clash(p,x,y,un,age,seed,ang=0,floor=None,size=1.):
    """metal on metal; ang = direction of the blow (the flash lies across it)"""
    if not 0<=age<LIFE['clash']: return
    un=un*size*.70;q=rng(seed);a=math.radians(ang);t=a+math.pi/2+q.uniform(-.15,.15);fl=y+un*8 if floor is None else floor
    for i in range(54):                                        # the long fan, thrown off both ends of the contact
        s=1 if i%2 else -1;b=t+(0 if s>0 else math.pi)+q.gauss(0,.62);v=un*(q.uniform(1.6,3.4) if i%4==0 else q.uniform(.7,2.2));l=q.uniform(8,14.5)
        _spark(p,x,y,un,age-q.uniform(.3,1.6),l,v,b,un*q.uniform(.07,.2),q.uniform(1.8,3.6),un*.075,fl)
    q=rng(seed,3)
    if 1.6<=age<7:                                             # the star torn open: flame-shaped rags swept outwards
        j=age-1.6
        for i in range(9):
            b=t+i/9*math.tau+q.uniform(-.2,.2);r=q.uniform(.75,1.3)*(1.3 if abs(math.cos(b-t))>.7 else .8);f=1-j/5.4
            r0=un*r*(1.0+4.6*(1-math.exp(-j/2.4)));r1=r0+un*r*(3.6*f+.4);w=un*r*.95*f**1.3;c=q.choice((-1,1))*.16
            P=[(r0,0),(r0+(r1-r0)*.22,w*.55),(r0+(r1-r0)*.5,w*.42),(r0+(r1-r0)*.62,w*.7),(r1,0),(r0+(r1-r0)*.55,-w*.2),(r0+(r1-r0)*.25,-w*.5)]
            T=lambda k:[(x+math.cos(b+c*(u-r0)/(r1-r0))*u-math.sin(b)*v_*k,y+math.sin(b+c*(u-r0)/(r1-r0))*u+math.cos(b)*v_*k) for u,v_ in ((r0+(u-r0)*(.5+.5*k)+(r1-r0)*.06*(1-k),v_) for u,v_ in P)]
            _fill(p,T(1.),AMB,ink=RED,iw=un*.05);_fill(p,T(.62),HOT);_fill(p,T(.32),WHITE)
    kind=(int(seed)*7+int(abs(ang)))%3                          # never the same flash twice: a star, a long cross flare, or torn light only
    k_=since(age)
    if age<3 and k_<(3,2,2)[kind]:
        q=rng(seed,4);K=[(0,10.),(.36,3.4),(.80,6.),(1.2,3.1),(1.62,4.6),(2.1,2.9),(2.62,5.4),(math.pi,8.6),(3.55,3.2),(4.05,6.4),(4.5,2.8),(4.85,4.4),(5.35,5.8),(5.85,3.3)]
        if kind==1: K=[(0,14.),(.5,1.6),(1.5,5.5),(2.6,1.5),(math.pi,12.),(3.7,1.7),(4.6,6.5),(5.8,1.5)]
        if kind==2: K=[(i*.42,q.uniform(2.,6.)) for i in range(15)]
        K=[(da+q.uniform(-.14,.14),r*q.uniform(.65,1.25)) for da,r in K];k=(1.05,.9,.55)[min(k_,2)]*q.uniform(.7,1.1);sh=(1.,.8,.4)[min(k_,2)];t=t+q.uniform(-.5,.5)
        S=lambda s,ir:_star(x,y,t,un,q,k*s,[(d,r if i in(0,7) else r*sh) for i,(d,r) in enumerate(K)],ir)
        _fill(p,S(1.10,1.5),AMB,ink=RED,iw=un*.07);_fill(p,S(.92,1.25),HOT)
        if k_<2: _fill(p,S(.76,1.),WHITE)
    q=rng(seed,5)
    for i in range(16):                                        # needles of light outrunning everything
        b=q.uniform(0,math.tau);r=q.uniform(.8,1.7);w=q.uniform(.08,.20);j=age-q.uniform(0,1.2)
        if not .8<=j<6: continue
        r1=un*r*(3+8*(1-math.exp(-j/2.)));r0=min(un*r*(1.5+8.6*(1-math.exp(-(j-.5)/3.))),r1-un*.2);e=w*un*(1-j/6.5);_fill(p,impact._sliver(x,y,b,r0,r1,e*2,.25),AMB);_fill(p,impact._sliver(x,y,b,r0+(r1-r0)*.05,r1*.98,e,.25),WHITE)
# ------------------------------------------------------------------ torn armour
def plates(p,x,y,un,age,seed,ang=-90,cols=STEEL,n=20,floor=None,size=1.,hot=True):
    """tumbling torn plate; cols = (light, mid, dark) or (light, dark); floor = screen y where pieces land and bounce once"""
    if not 0<=age<LIFE['plates']: return
    cols=tuple(cols);lt,md,dk=cols if len(cols)>2 else (cols[0],cols[1],tuple(int(c*.6) for c in cols[1]))
    q=rng(seed);J=[];big=max(2,n//6)
    for i in range(n):
        if i<big:                                              # a real piece of panel: two machined sides, the rest ripped
            r=un*size*q.uniform(1.05,1.7);h=q.uniform(.55,.8);f=[(-1,-h),(.55,-h),(.95,-h*.45),(.8,.1),(.42,.02),(.5,h*.62),(.02,h*.4),(-.25,h),(-.52,h*.55),(-1.05,h*.7)]
        elif i<n*.55: r=un*size*q.uniform(.4,.8);h=q.uniform(.5,.9);f=[(-1,-h),(.7,-h*.8),(.9,h*.3),(.1,h*.2),(-.3,h),(-.7,h*.5)]
        else: r=un*size*q.uniform(.16,.42);f=[(-1,-.3),(.9,-.5),(q.uniform(-.2,.6),.7)]
        f=np.array([(a*q.uniform(.88,1.12),b*q.uniform(.88,1.12),0) for a,b in f])*r;sm_=r<un*.9*size
        a=math.radians(ang)+(q.gauss(0,.65) if sm_ else (i-(big-1)/2)*.62+q.uniform(-.2,.2));v=un*(q.uniform(.6,2.1) if sm_ else q.uniform(.7,1.15));s=q.uniform(.12,.34)*q.choice((-1,1))*(1 if sm_ else .42)
        J.append((r,f,a,v,s,[q.uniform(0,6.3) for _ in range(3)],q.uniform(.5,1.2),q.uniform(-.6,.6),q.uniform(-.6,.6)))
    for r,f,a,v,s,h,s2,ox,oy in sorted(J,key=lambda j:j[0]):
        X,Y=_fly(x+ox*un,y+oy*un,v,a,age+.8,un*.036,.075,floor)
        if Y>p.h+3*r: continue
        k=1-lin(age,38,44);_slab(p,X,Y,f*k,r*(.13 if r>un*.5 else .2),(h[0]+s*age,h[1]+s*s2*age,h[2]+s*.4*age),lt,md,dk,max(1.2,un*.05),(HOT if age<4 else AMB if age<9 else RED) if hot and age<15 and r>un*.38 else None,r>un*.38)
def oil(p,x,y,un,age,seed,ang=-90,n=7,size=1.):
    """strings of dark oil thrown along ang; they neck, part and fall as drops"""
    if not 0<=age<LIFE['oil']: return
    q=rng(seed);J=[];U=un*size
    for i in range(n): J.append((x+q.uniform(-.2,.2)*U,y+q.uniform(-.2,.2)*U,math.radians(ang)+(i-(n-1)/2)/n*1.5+q.uniform(-.1,.1),U*(1.75 if i%3==1 else q.uniform(.8,1.3)),U*(.42 if i%3==1 else q.uniform(.2,.32)),seed*61+i,q.uniform(0,.5)))
    _jets(p,J,age+.9,U*.062,.13,OIL,1e5,True,(8,24),.25)
    for i in range(26):
        a=math.radians(ang)+q.gauss(0,.5);v=U*q.uniform(.6,2.1);r=U*q.uniform(.05,.17)*(1-lin(age,12,22));t=age+.9;X,Y=_fly(x,y,v,a,t,U*.062,.13);x0,y0=_fly(x,y,v,a,max(0,t-.8),U*.062,.13)
        if r>1: d=math.atan2(Y-y0,X-x0);_fill(p,_drop(X,Y,r,d,1.+1.6*min(1.4,math.hypot(X-x0,Y-y0)/(r*4))),OIL[0]);r>4 and _fill(p,_blob(X-r*.3,Y-r*.35,r*.34,i),OIL[2])
# ------------------------------------------------------------------ smoke, steam
def smoke(p,x,y,un,age,seed,dirx=.4,rate=3.4,power=1.,tones=SMOKE):
    """rising column, continuous from age 0; dirx = sideways lean of the wind"""
    if age<0: return
    G=[];H=[];n=int(age/rate)
    for i in range(max(0,n-int(92/rate)),n+1):
        t=age-i*rate;q=rng(seed,i);L=80+q.uniform(-10,10);u=t/L
        if not 0<=u<1: continue
        r=un*power*(.62+2.9*u**.75)*q.uniform(.72,1.25);X=x+un*power*(dirx*(4*u+12*u*u)+math.sin(t*.07+i*.8)*.9*u);Y=y-un*power*19*u**.86;g=[(X,Y,r*.80,i+t*.04)]
        for j in range(5):
            b=j*1.26+q.uniform(-.4,.4)+t*.03*(1 if dirx>=0 else -1);d=r*q.uniform(.55,.85);g.append((X+math.cos(b)*d*1.1,Y+math.sin(b)*d*.75,r*(.62,.36,.50,.28,.44)[(j+i)%5]*q.uniform(.85,1.15),q.uniform(0,6)+t*.05))
        e=lin(u,.45,.97);b=q.uniform(-.9,.9);G.append(g);H.append([(X+math.sin(b)*r*1.5*(1-e*.75),Y+math.cos(b)*r*1.7*(1-e*.7),r*1.75*e,i),(X-math.sin(b*2)*r*1.4,Y+r*.9,r*.9*e,i+2)] if e>0 else [])
    mass(p,G,tones,H)
def steam(p,x,y,un,age,seed,ang=-60,power=1.,tones=STEAM):
    """venting jet: blows hard for ~16 frames, then thins"""
    if not 0<=age<LIFE['steam']: return
    a=math.radians(ang);ca,sa=math.cos(a),math.sin(a);G=[];H=[]
    for i in range(20):
        t=age-i*.85;q=rng(seed,i);L=q.uniform(13,18);u=t/L
        if not 0<=u<1: continue
        d=un*power*11*(1-math.exp(-t/5));r=un*power*(.22+1.75*u**.75)*q.uniform(.75,1.25);s=q.uniform(-.5,.5)*r;X=x+ca*d-sa*s;Y=y+sa*d+ca*s-un*1.6*u*u*power;g=[(X,Y,r*.8,i+t*.06)]
        for j in range(4): b=j*1.6+q.uniform(-.5,.5);g.append((X+math.cos(b)*r*.7,Y+math.sin(b)*r*.65,r*q.uniform(.35,.6),i+j))
        e=lin(u,.35,1);G.append(g);H.append([(X-ca*r*1.5*(1-e*.8),Y-sa*r*1.5*(1-e*.8)+r*.3,r*1.7*e,i)] if e>0 else [])
    mass(p,G[::-1],tones,H[::-1])
    if age<18:
        q=rng(seed,int(age//2)+50);l=un*power*5.2*min(1,(age+1)/2.5)*(1-lin(age,14,18)*.6)*q.uniform(.9,1.1);w=un*power*.42
        for k,c in ((1.,tones[1]),(.62,tones[2])): _fill(p,[(x-sa*w*a_*k+ca*l*b_,y+ca*w*a_*k+sa*l*b_) for b_,a_ in ((0,.35),(.35,.8),(.62,1.1),(.78,.7),(1,.9),(1.15,.1),(.95,-.4),(.8,-1.),(.6,-.75),(.3,-.7),(0,-.35))],c)
# ------------------------------------------------------------------ ground
def _dustbank(x,y,un,t,sd,side,reach,high,life,n=9,near=.1,tau=8.,wall=False):
    """low dust rolling away from x on one side, low nose in front; returns groups, holes (far ones first)"""
    G=[];H=[];e=1-math.exp(-t/tau);k0=lin(t,life*.36,life*.98);q=rng(sd,77)
    for i in range(n):
        u=(i+q.uniform(.15,.85))/n;k=cl(k0*1.5-.5*u) if k0<1 else 1.;X=x+side*un*(reach*e*(near+(1-near)*u)+t*.07);h=high*((.30+.95*min(1,u/.72)**1.5-1.1*max(0,u-.80)) if wall else .45+.55*math.sin(math.pi*(.18+.72*u)))*q.uniform(.7,1.3);r=un*h*.62*(.30+.70*min(1,t/9))*(1-.25*k);cy=y-r*.55-un*.05*t*(1-u*.6)*q.uniform(.4,1.2)
        g=[(X,cy,r*.80,i+t*.05)]
        for j in range(5):                                     # crown of lobes turning over in the direction of travel, one of them big
            b=-math.pi/2+side*((j/4-.5)*3.1+math.sin(t*.10+i)*.25+t*.02);d=r*q.uniform(.62,.90);g.append((X+math.cos(b)*d*1.2,cy+math.sin(b)*d*.80,r*((.62,.34,.48,.28,.40)[(j+i)%5])*q.uniform(.85,1.15),q.uniform(0,6)+t*.06))
        g.append((X+side*r*.95,y-r*.22,r*.36,i));g.append((X-side*r*.95,y-r*.24,r*.40,i+1))
        G.append(g);H.append([(X-side*r*(1.9-1.6*k),cy+r*(1.7-1.25*k),r*2.05*k**.9,i),(X+side*r*.6,cy+r*1.25,r*1.05*k,i+3)] if k>0 else [])
    return G,H
def dustwall(p,x,y,un,age,seed,dirx=1,size=1.):
    """low rolling front that starts at x and runs along dirx; y = ground line"""
    if not 0<=age<LIFE['dustwall']: return
    s=1 if dirx>=0 else -1;L=LIFE['dustwall'];U=un*size
    G,H=_dustbank(x,y-U*.25,U,age+1.2,seed,s,19,4.8,L,9,wall=True);mass(p,G,(DUST[0],(186,166,128),DUST[1]),H,clipy=y+U)
    G,H=_dustbank(x,y,U,age+1.2,seed+31,s,22,3.7,L,9,wall=True);mass(p,G,DUST,H,clipy=y+U)
    q=rng(seed,8)
    for i in range(14):                                        # speed streaks skimming ahead of the nose, first frames only
        t=age-q.uniform(0,2);l=U*q.uniform(2,6);c1,c2=q.uniform(.9,1.15),q.uniform(-.2,1.8)
        if 0<=t<8: X=x+s*U*(22*(1-math.exp(-(t+1)/6))*c1+1);_fill(p,impact._sliver(X,y-U*c2,0 if s>0 else math.pi,-l*.6,l*.4,U*.09*(1-t/8),.6),DUST[2])
def groundburst(p,x,y,un,age,seed,lean=0.,size=1.):
    """turf, soil and rock thrown up by a giant; y = ground line; lean -1..1 tips the wall that way"""
    if not 0<=age<LIFE['groundburst']: return
    un=un*size;q=rng(seed);t=age+1.;gy=y+un*.45;G0=un*.066;K=.20
    if age>2.5:                                                # dust standing up behind the earth
        G=[];H=[]
        for s in (-1,1): a,b=_dustbank(x,y,un,age-2.5,seed+s,s,7.5+2.5*s*lean,6.2,43,6,.02,7.);G+=a;H+=b
        mass(p,G,(DUST[0],(186,166,128),DUST[1]),H,clipy=gy+un*.5)
    def row(n,w0,v0,sp,sd,dl,foot):
        J=[]
        for i in range(n):
            u=(i-(n-1)/2)/((n-1)/2);z=(1.18,.62,.95,.5,1.08,.74)[(i+sd)%6];J.append((x+u*un*foot,y+un*.6,-math.pi/2+u*sp+lean*.42+q.uniform(-.07,.07),un*v0*z*(1.1-.35*abs(u)),un*w0*(1.45-.55*z)*(1.1-.3*abs(u)),sd*31+i,dl*q.random()))
        return J
    if age<2.6:                                                # the punch: one jagged fan, gone before the eye reads it
        R=random.Random(seed*3+int(age));P=[];Q=[]
        for i in range(19):
            a=-math.pi*(i/18)+lean*.3;d=un*((9.5 if i%4==1 else 6.5) if i%2 else 3.2)*(.72,1.1,1.2)[int(age)]*R.uniform(.8,1.15)*(.55+.45*math.sin(math.pi*i/18));P.append((x+math.cos(-a)*d*-1.05,gy-abs(math.sin(a))*d));Q.append((x-math.cos(-a)*d*.72,gy-abs(math.sin(a))*d*.72))
        P+=[(x+un*3.4,gy),(x-un*3.4,gy)];Q+=[(x+un*2.6,gy),(x-un*2.6,gy)]
        _fill(p,P,SOIL[1],ink=SOIL[0],iw=un*.08);_fill(p,Q,SOIL[2]) if age<1 else None
    if age<34: _jets(p,row(10,1.0,3.5,.66,seed,.5,2.9),t,G0,K,(SOIL[0],(70,49,38),(100,72,52)),gy,shrink=(9,30))
    def bits(front):
        for i in range(84):
            Q=rng(seed*13,i);a=-math.pi/2+Q.gauss(0,.60)+lean*.45;v=un*Q.uniform(.8,4.2);r=un*(Q.choice((.28,.36,.45,.62,.85)) if i<15 else .07+.33*Q.random()**1.8);X,Y=_fly(x+Q.uniform(-3,3)*un,y,v*(.8 if i<15 else 1),a,t,G0*.9,K)
            if (i%2==0)!=front or Y>y+un*.2: continue
            if i<15:                                           # slabs of turf, green one side, earth the other
                m=Q.randint(6,8);e=Q.uniform(.5,.8);f=np.array([(math.cos(b)*w_,math.sin(b)*w_*e,0) for b,w_ in ((j/m*math.tau+Q.uniform(-.25,.25),Q.uniform(.62,1.25)) for j in range(m))])*r;s=Q.uniform(.05,.13)*Q.choice((-1,1))
                _slab(p,X,Y,f,r*.3,(1.1+s*age+Q.uniform(-.6,.6),Q.uniform(-.5,.5)+s*.6*age,Q.uniform(0,6)),TURF[2],TURF[1],SOIL[1],max(1.,un*.035),shade=r>un*.4)
            elif i%5==0: l=r*2.2;_fill(p,impact._lens(X,Y,Q.uniform(0,6)+Q.uniform(-.5,.5)*age,l*2,l*.34,l*.2),TURF[i%2])
            else: _clod(p,X,Y,r,Q.uniform(0,6)+Q.uniform(-.2,.2)*t,seed*50+i)
    bits(False)
    if age<32: _jets(p,row(7,1.25,2.5,.98,seed+2,.3,3.3),t,G0,K,SOIL,gy,shrink=(8,28))
    bits(True)
    if age<33:                                                 # torn lip of the crater, so the wall has a ragged foot
        for i in range(26):
            Q=rng(seed*17,i);u=(i-12.5)/12.5+Q.uniform(-.1,.1);r=un*Q.choice((.2,.32,.5,.75))*min(1,.5+t*.2)*(1-lin(age,14+i%5*2,26+i%4*2));_clod(p,x+u*un*4.6*min(1,.6+t*.15)+Q.uniform(-.2,.2)*un,gy-r*.1+Q.uniform(-.1,.35)*un*(1-u*u),r,Q.uniform(0,6),seed*70+i,i%3==0)
    if age>1.5:                                                # skirts of dust running out along the ground
        G=[];H=[]
        for s in (-1,1): a,b=_dustbank(x+s*un*2.6,y+un*.1,un,age-1.5,seed+5+s,s,13+4*s*lean,2.9,45,7,.0,9.);G+=a;H+=b
        mass(p,G,DUST,H,clipy=gy+un*.5)
# ------------------------------------------------------------------ shockwave
def ringwave(img,x,y,un,age,gy=None,flat=.2,reach=30.,seed=7,power=1.):
    """shockwave from (x,y): a thin round ring of bent air that shifts the picture, and a flattened ring racing over the grass at row gy
    (default y). returns the image"""
    if not 0<=age<LIFE['ringwave']: return img
    H,W=img.shape[:2];gy=y if gy is None else gy;e=1-math.exp(-(age+.8)/5.);k=1-age/LIFE['ringwave'];R=un*reach*e;src=np.asarray(img,np.float32)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot(xx-x,yy-y);w=un*(1.6-.7*e);u=(d-R)/w;s=np.exp(-u*u)*u*un*.9*k*power
    out=cv2.remap(src,xx-(xx-x)/(d+1)*s,yy-(yy-y)/(d+1)*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    m=np.exp(-((d-R-w*.2)/(w*.30))**2)*.05*k*power;out=out*(1-m[...,None])+255*m[...,None]     # barely a breath of light on the crest: a drawn circle looks like a sticker
    p=Pen(img);q=rng(seed);f2=max(flat,.42)
    for lag,wd,c,al,n in ((.16,1.5,TURF[0],.55,9),(.0,1.15,(236,240,196),.95,13),(.07,.45,(255,255,240),.95,11)):
        for i in range(n):
            a0=(i+q.uniform(-.2,.2))/n*math.tau;sp=math.tau/n*q.uniform(.7,1.25)*(.45+.55*k);w_=un*wd*q.uniform(.35,1.)*k**.8;r=R*(1-lag)*q.uniform(.985,1.015);P=[];Q=[]
            for j in range(15):
                z=a0+sp*j/14;o=w_*math.sin(math.pi*(j/14)**1.4)*(.7+.3*math.sin(z));P.append((x+math.cos(z)*(r+o*.4),gy+math.sin(z)*r*flat+math.sin(z)*o*.4*f2));Q.append((x+math.cos(z)*(r-o*.6),gy+math.sin(z)*r*flat-(math.sin(z)*.6+.35)*o*f2))
            _fill(p,P+Q[::-1],c,al*min(1,k*2.2))
    out=np.clip(p.over(out),0,255);return out.astype(img.dtype) if img.dtype==np.uint8 else out
def windgrass(p,un,age,seed,x=960.,y=760.,top=None,flat=.2,n=380):
    """grass flattened by a blast at the ground point (x,y): a front of long bent strokes sweeping outwards. top = no strokes above this row"""
    if not 0<=age<LIFE['windgrass']: return
    q=rng(seed);top=y-un*6 if top is None else top;F=un*34*(1-math.exp(-(age+.7)/5.));k=1-lin(age,9,18);J=[]
    for i in range(n):
        a=(i+q.random())/n*math.tau;b=q.random()**1.5*14;l=q.uniform(2.,7.5)*(.4+.6*k);w=q.uniform(.06,.17);z=1+.55*math.sin(a);h=q.uniform(.1,.5);c=q.random();o=q.uniform(-.05,.05);die=q.random()
        r=F-b*un
        if r<un*1.2 or die>k*1.25: continue
        P=[];C,S=math.cos(a),math.sin(a)
        for j in range(8): u=j/7;rr=r+l*un*u*z;a2=a+o*u;P.append((x+math.cos(a2)*rr,y+math.sin(a2)*rr*flat-un*h*z*math.sin(math.pi*u**.7)))
        if min(P[0][1],P[-1][1])<top: continue
        J.append((y+S*r,P,un*w*z*(.5+.5*k)*(.45+.55*abs(C)),(190,208,130) if c<.36 else TURF[2] if c<.66 else (74,108,62)))
    for _,P,w,c in sorted(J,key=lambda j:j[0]): _fill(p,_trail(P,w*2,.42),c,.95)
# ------------------------------------------------------------------ flame, blade
FLAME=dict(orange=((226,84,28),(255,184,62),(255,238,158)),blue=((44,110,226),(112,192,255),(196,234,255)))
def thruster(p,x,y,un,ang,power,f,col='orange',size=1.):
    """layered flat flame leaving (x,y) along ang, flickering on twos; power 0..1.3; col 'orange' | 'blue' | 3 RGB tones"""
    if power<=.02: return
    T=FLAME[col] if isinstance(col,str) else col;b=int(f//2);q=rng(b,3);a=math.radians(ang);ca,sa=math.cos(a),math.sin(a);L=un*size*(1.6+7.4*power)*(1.08 if b%2 else .90)*q.uniform(.95,1.05);w=un*size*(.50+.55*power)
    at=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v)
    def tongue(k,kw,licks):
        S=[[],[]]
        for h,s in enumerate((1,-1)):                          # each side: long licks that hook back towards the nozzle
            S[h]+=[(0,s*w*kw*.55),(L*k*.10,s*w*kw*.92)]
            for i in range(licks):
                u=.24+(.62/licks)*(i+q.uniform(.1,.5)+(.35 if h else 0));e=w*kw*(1.12-u*.85)*q.uniform(.9,1.15);S[h]+=[(L*k*u,s*e),(L*k*(u+.30/licks+.05),s*e*.92),(L*k*(u+.14/licks),s*e*.58)]
        P=S[0]+[(L*k*.88,w*kw*.16),(L*k,w*kw*q.uniform(-.25,.25)),(L*k*.86,-w*kw*.14)]+S[1][::-1];return [at(*z) for z in P]
    _fill(p,tongue(1.,1.30,3),T[0]);_fill(p,tongue(.80,.92,2),T[1])
    _fill(p,[at(L*u,w*v) for u,v in ((0,.42),(.10,.60),(.30,.40),(.46,.20),(.62,0),(.46,-.20),(.30,-.40),(.10,-.60),(0,-.42))],T[2])
    for i in range(4):                                         # shock diamonds: a solid white chain marching down the core
        r=w*(.50-.09*i)*(1.08 if (i+b)%2 else .92);u=L*(.03+.155*i)+w*.35;l=min(L*.088,r*1.7);_fill(p,[at(u+c*l,v*r) for c,v in ((-1,0),(-.15,.74),(1.05,0),(-.15,-.74))],WHITE)
    for i in range(5):                                         # torn-off flecks
        u=L*q.uniform(.85,1.4);v=w*q.uniform(-.8,.8);l=w*q.uniform(.25,.8);_fill(p,[at(u-l*.4,v),at(u,v+l*.16),at(u+l,v),at(u,v-l*.13)],T[i%2])
def slash(p,P0,P1,un,age,col=(255,255,255),bow=.22,edge=None,w=1.):
    """clean blade arc from P0 to P1 (cut direction); bow = bulge as part of the length, sign picks the side"""
    if not 0<=age<LIFE['slash']: return
    P0,P1=np.array(P0,float),np.array(P1,float);d=P1-P0;n=np.array([-d[1],d[0]]);at=lambda u,o:P0+d*u+n*(bow*4*u*(1-u)+o);D=np.linalg.norm(d)
    a,b=((0,.72),(0,1),(.12,1),(.38,1),(.62,1),(.8,1))[int(age)];W=un*w*(1.0,1.15,.75,.42,.2,.1)[int(age)]/D
    def arc(a,b,W,n_=26):
        o=[];i_=[]
        for i in range(n_+1): s=i/n_;u=a+(b-a)*s;e=W*math.sin(math.pi*s**1.5)**.9;o.append(tuple(at(u,e*.35*np.sign(bow))));i_.append(tuple(at(u,-e*.65*np.sign(bow))))
        return o+i_[::-1]
    _fill(p,arc(a,b,W*1.35),edge or tuple(int(c*.55) for c in col),.9);_fill(p,arc(a,b,W),col)
    _fill(p,arc(max(-.12,a-.1),min(1.25,b+.2),max(2.,un*.05)/D),WHITE)

# ------------------------------------------------------------------ sea
def splash(p,x,y,un,age,seed,size=1.):
    """enormous sea splash; y = waterline. crown (0-20), column (3-38), falling drops, mist, foam ring"""
    if not 0<=age<LIFE['splash']: return
    un=un*size;t=age+.8;q=rng(seed);k=lin(age,46,64);R=un*(3.5+14*(1-math.exp(-t/15)))
    def ring(r0,r1,c,ph,cut):                                  # broken bands of foam lying on the water
        n=11
        for i in range(n):
            Q=rng(seed+ph,i);a0=i/n*math.tau+Q.uniform(-.1,.1);sp=math.tau/n*(1.15-cut*Q.uniform(.5,1.1));P=[];S=[]
            if sp<.05: continue
            for j in range(13):
                z=a0+sp*j/12;e=math.sin(math.pi*j/12)**.5;wb=1+.05*math.sin(z*7+ph)+.03*math.sin(z*13+t*.12);m=(r0+r1)/2;h=(r1-r0)/2*e*(1+.35*math.sin(z*11+ph));P.append((x+math.cos(z)*(m+h)*wb,y+math.sin(z)*(m+h)*wb*.17));S.append((x+math.cos(z)*(m-h)*wb,y+math.sin(z)*(m-h)*wb*.17))
            _fill(p,P+S[::-1],c)
    ring(R*.80,R*1.06,SEA[1],0,k*1.3);ring(R*.86,R*(1.02-.1*k),SEA[2],3,.15+k*1.2)
    if age>8: ring(R*.42,R*.58,SEA[1],7,.35+k);ring(R*.47,R*.54,SEA[2],9,.5+k)
    if age<44:                                                 # churned water under the jets
        b=un*4.6*min(1,.5+t*.12)*(1-lin(age,30,44)*.6);_fill(p,[(x+math.cos(z)*b*(1+.06*math.sin(z*7)),y+un*.3+math.sin(z)*b*.20*(1+.12*math.sin(z*9+1))) for z in np.linspace(0,math.tau,60,False)],SEA[1])
    if age>2:                                                  # mist boiling round the foot
        G=[];H=[]
        for s in (-1,1): a,b=_dustbank(x,y+un*.2,un,age-1,seed+s,s,9,3.6,56,7,.03,11.);G+=a;H+=b
        mass(p,G,SEA,H,clipy=y+un*.5)
    J=[]
    for i in range(9): u=(i-4)/4;J.append((x+u*un*1.5,y+un*.4,-math.pi/2+u*.20+q.uniform(-.05,.05),un*(4.5-2.2*abs(u))*q.uniform(.82,1.08),un*q.uniform(.95,1.4)*(1.6-.75*abs(u)),seed*41+i,1.6+1.5*abs(u)))
    _jets(p,J,t,un*.047,.145,SEA,y+un*.3,True,(20,46))
    J=[]
    for i in range(13): u=(i-6)/6;J.append((x+u*un*3.6,y+un*.5,-math.pi/2+u*.98+q.uniform(-.08,.08),un*q.uniform(1.5,2.6),un*q.uniform(.6,1.05),seed*43+i,.3*q.random()))
    _jets(p,J,t,un*.052,.16,SEA,y+un*.5,True,(10,26))
    if age<40:                                                 # scalloped lip of foam across the foot, hides the cut
        for i in range(24):
            Q=rng(seed*7,i);u=(i-11.5)/11.5+Q.uniform(-.09,.09);r=un*Q.choice((.28,.4,.55,.75,1.05))*min(1,.4+t*.2)*(1-lin(age,26,40));X=x+u*un*4.7*min(1,.5+t*.12)
            for dx,dy,k_,c in ((0,.14,1.12,SEA[1]),(0,0,1.,SEA[2])): _fill(p,_blob(X,y+un*(.38+.42*max(0,1-u*u)+dy)+r*.0,r*k_*.8,i),c)
    for i in range(120):
        a=-math.pi/2+q.gauss(0,.36);v=un*q.uniform(.8,4.2);r=un*q.uniform(.06,.34)*(1-lin(age,40,60)*.6);d=q.uniform(0,6);tt=max(0,t-d);X,Y=_fly(x+q.gauss(0,1.5)*un,y,v,a,tt,un*.045,.12);X0,Y0=_fly(0,0,v,a,max(0,tt-1),un*.045,.12);X1,Y1=_fly(0,0,v,a,tt,un*.045,.12)
        if tt<=0 or Y>y+un*.2: continue
        dx,dy=X1-X0,Y1-Y0;m=math.hypot(dx,dy)+1e-6;l=min(r*3.2,r+m*.6);_fill(p,_drop(X,Y,r,math.atan2(dy,dx),min(1.8,.6+m/(r*4))),SEA[2] if i%4 else SEA[1])
# ------------------------------------------------------------------ light, treatment
def glowcore(img,x,y,r,strength=1.,col=(255,150,50)):
    """additive bloom, the one soft effect; col is RGB; returns the image"""
    H,W=img.shape[:2];R=int(r*3);x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)),max(0,int(y-R)),min(H,int(y+R))
    if strength<=0 or x1<=x0 or y1<=y0: return img
    out=np.array(img,np.float32);yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);d=np.hypot(xx-x,yy-y)/r;g=(.75*np.exp(-d*d*2.2)+.35*np.exp(-d*1.6))*np.clip((3-d)/1.2,0,1)*strength
    out[y0:y1,x0:x1]+=g[...,None]*np.float32(col[::-1]);out=np.clip(out,0,255);return out.astype(img.dtype)
def embers(p,x,y,un,age,seed,n=26,spread=2.,wind=.6):
    """orange flecks floating up from hot seams; continuous from age 0"""
    if age<0: return
    for i in range(n):
        q=rng(seed,i);L=q.uniform(26,48);T=age-q.uniform(0,L)
        if T<0: continue
        c=int(T//L);t=T%L;q=rng(seed,i+97*(c+1));u=t/L;f=q.uniform(3,9);ph=q.uniform(0,6);X=x+un*(q.uniform(-spread,spread)+math.sin(t*.16+ph)*.7*u+wind*u*u*4);Y=y-un*f*u**.85;r=un*q.choice((.07,.10,.10,.17))*(1-u)**.5
        d=math.atan2(-f*.8,math.cos(t*.16+ph)*2+wind*4*u);_fill(p,impact._lens(X,Y,d+math.sin(t*.5+i)*.5,r*3.4,r*1.5,0,4),RED if u>.1 else AMB)
        if u<.75: _fill(p,impact._lens(X,Y,d+math.sin(t*.5+i)*.5,r*2.2,r*.9,0,4),HOT if u<.3 else AMB)
def speedlines(p,ang,f,power=1.,col=(255,255,255),dark=(40,52,70)):
    q=rng(int(f),11);a=math.radians(ang);ca,sa=math.cos(a),math.sin(a);D=math.hypot(p.w,p.h);S=p.w/1920
    for i in range(int(46*power)):
        o=(q.random()-.5)*D;o+=math.copysign(p.h*.10,o);l=q.uniform(500,1700)*S*(.5+.5*power);m=(q.random()-.5)*p.w*1.2;w=q.uniform(1.2,7)*S;cx,cy=p.w/2-sa*o+ca*m,p.h/2+ca*o+sa*m
        _fill(p,impact._sliver(cx,cy,a,-l/2,l/2,w,.7),dark if i%4==0 else col,q.uniform(.5,.95))
def impactframe(img,x,y,f,seed=1,accent=None):
    """held-hit treatment: f 0 white ground/black shapes, 1 inverted, 2 white again thinner, 3 light strokes only; accent = RGB for a third of the strokes; returns the image"""
    if not 0<=f<LIFE['impactframe']: return img
    f=int(f);H,W=img.shape[:2];S=W/1920;q=rng(seed,f)
    if f<3:
        g=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY);g=cv2.medianBlur(g,7);b=(g>105).astype(np.float32)
        e=cv2.dilate(cv2.Canny(g,60,150),np.ones((3,3)))>0
        b=np.where(e,0,b) if f!=1 else np.where(e,1,1-b);out=np.repeat((b*243+12)[...,None],3,2).astype(np.float32);out=cv2.GaussianBlur(out,(3,3),0)
    else: out=np.array(img,np.float32)
    p=Pen(img)
    for i in range((90,90,60,40)[f]):
        a=q.uniform(0,math.tau);r=q.uniform(300,620)*S*(1,1.1,1.4,1.7)[f];w=q.uniform(4,34)*S*(1,1,.6,.4)[f];_fill(p,[(x+math.cos(a)*r,y+math.sin(a)*r),(x+math.cos(a)*2600-math.sin(a)*w,y+math.sin(a)*2600+math.cos(a)*w),(x+math.cos(a)*2600+math.sin(a)*w,y+math.sin(a)*2600-math.cos(a)*w)],accent if accent and i%3==0 else ((12,12,16),(255,255,255),(12,12,16),(255,255,255))[f])
    out=p.over(out);return np.clip(out,0,255).astype(img.dtype)
