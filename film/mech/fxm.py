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
TURF=((44,80,40),(92,140,56),(150,188,84))
SMOKE=((46,44,52),(82,80,90),(132,131,142))
STEAM=((176,196,212),(224,234,241),(255,255,255))
SEA=((112,168,204),(184,218,236),(255,255,255))
OIL=((22,16,20),(88,62,84))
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
    n=int(cl(r/3.2,12,44));a=np.linspace(0,2*math.pi,n,False);q=r*(1+.055*np.sin(2*a+ph)+.04*np.sin(3*a+ph*2.3)+.02*np.sin(5*a-ph))
    return list(zip((x+np.cos(a)*q).tolist(),(y+np.sin(a)*q).tolist()))
def mass(p,groups,tones,holes=(),lx=-.34,ly=-.5,clipy=None):
    """billows: groups of lobes (x,y,r,phase) back to front; each group is one silhouette with a shadow side and lit caps. holes eat it away"""
    if not groups: return
    p.c.save()
    if clipy is not None: p.c.clipRect(skia.Rect.MakeLTRB(-9999,-9999,9999,float(clipy)),True)
    p.c.saveLayer(None,None);dk,mid,lit=tones
    for g in groups:
        g=[q for q in g if q[2]>.8]
        if not g: continue
        p.c.saveLayer(None,None)
        for x,y,r,h in g: _fill(p,_blob(x,y,r,h),dk)
        for x,y,r,h in g: _fill(p,_blob(x+lx*r*.30,y+ly*r*.34,r*.86,h),mid,mode=ATOP)
        for x,y,r,h in g:
            if math.sin(h*7.7)>-.35: _fill(p,_blob(x+lx*r*.62,y+ly*r*.80,r*.50,h+1),lit,mode=ATOP)
        p.c.restore()
    for x,y,r,h in holes:
        if r>.8: _fill(p,_blob(x,y,r,h),(0,0,0),mode=OUT)
    p.c.restore();p.c.restore()
def _tongue(x,y,a,L,w,q,n=8,rag=.35,bend=0.):
    """ragged spike standing on (x,y) along a; returns outline and its lit half"""
    ca,sa=math.cos(a),math.sin(a);l=[];r=[];m=[]
    for i in range(n):
        u=i/n;e=w*(1-u)**.8*(1+q.uniform(-rag,rag))*(1.12 if i%2 else .84);b=bend*L*u*u
        for S,k in ((l,-1),(r,1),(m,q.uniform(-.25,.15))): S.append((x+ca*L*u-sa*(k*e+b),y+sa*L*u+ca*(k*e+b)))
    t=(x+ca*L-sa*bend*L,y+sa*L+ca*bend*L)
    return l+[t]+r[::-1],(l if ca*0+(l[0][0]<r[0][0]) else r)+[t]+m[::-1]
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
def sparks(p,x,y,un,age,seed,ang=-90,spread=50,n=26,floor=None):
    """shower of short streaks round ang +- spread degrees"""
    if not 0<=age<LIFE['sparks']: return
    q=rng(seed);fl=y+un*9 if floor is None else floor
    for i in range(n):
        a=math.radians(ang+q.gauss(0,.5)*spread);v=un*q.uniform(.35,1.25);l=q.uniform(7,17);d=q.uniform(0,2.5);w=un*q.uniform(.05,.12)
        _spark(p,x,y,un,age-d+.6,l,v,a,w,q.uniform(1.2,2.4),un*.055,fl)
def _star(x,y,a,un,q,k,arms):
    """lopsided flat star; arms = (angle offset, length) in units"""
    P=[];m=len(arms)
    for i,(da,r) in enumerate(arms):
        nx=arms[(i+1)%m];nb=nx[0]+(math.tau if i==m-1 else 0);t=a+da;P.append((x+math.cos(t)*r*un*k,y+math.sin(t)*r*un*k))
        c=a+(da+nb)/2;ir=min(r,nx[1])*un*k*.30+un*.45*k;P.append((x+math.cos(c)*ir,y+math.sin(c)*ir))
    return P
def clash(p,x,y,un,age,seed,ang=0,floor=None,size=1.):
    """metal on metal; ang = direction of the blow (the flash lies across it)"""
    if not 0<=age<LIFE['clash']: return
    un=un*size;q=rng(seed);a=math.radians(ang);t=a+math.pi/2+q.uniform(-.15,.15)
    if age<3:
        K=[(0,8.5),(.42,2.4),(.86,4.6),(1.25,1.9),(1.62,3.4),(2.1,1.8),(2.6,4.),(math.pi,7.2),(3.6,2.),(4.05,4.9),(4.5,1.8),(4.8,3.),(5.35,4.4),(5.85,2.1)]
        K=[(da+q.uniform(-.07,.07),r*q.uniform(.82,1.18)) for da,r in K];k=(.78,1.12,.80)[int(age)];sh=(1,.86,.5)[int(age)]
        S=lambda s:_star(x,y,t,un,q,k*s,[(d,r if i in(0,7) else r*sh) for i,(d,r) in enumerate(K)])
        _fill(p,S(1.12),AMB);_fill(p,S(.9),HOT);_fill(p,S(.66 if age<2 else .42),WHITE)
    for i in range(18):                                        # slivers of light outrunning the star
        b=q.uniform(0,math.tau);r=q.uniform(.7,1.5);w=q.uniform(.10,.28);d=q.uniform(0,1.2);j=age-d
        if not .8<=j<7: continue
        r1=un*r*(2.5+7.5*(1-math.exp(-j/2.2)));r0=un*r*(1.2+8*(1-math.exp(-(j-.5)/3.4)));r0=min(r0,r1-un*.2);e=w*un*(1-j/7.5)
        _fill(p,impact._sliver(x,y,b,r0,r1,e*1.8,.4),AMB);_fill(p,impact._sliver(x,y,b,r0+(r1-r0)*.06,r1*.98,e,.4),WHITE)
    fl=y+un*8 if floor is None else floor
    for i in range(46):                                        # the long fan
        s=1 if i%2 else -1;b=t+(0 if s>0 else math.pi)+q.gauss(0,.55);v=un*q.uniform(.6,2.3);l=q.uniform(8,14.5)
        _spark(p,x,y,un,age-q.uniform(.2,1.4),l,v,b,un*q.uniform(.05,.15),q.uniform(1.6,3.4),un*.06,fl)

# ------------------------------------------------------------------ torn armour
def plates(p,x,y,un,age,seed,ang=-90,cols=STEEL,n=12,floor=None,size=1.):
    """tumbling torn plate; cols = (light, mid, dark) or (light, dark)"""
    if not 0<=age<LIFE['plates']: return
    cols=tuple(cols);lt,md,dk=cols if len(cols)>2 else (cols[0],cols[1],tuple(int(c*.6) for c in cols[1]))
    q=rng(seed);L=np.array([-.45,-.72,.53]);J=[]
    for i in range(n):
        r=un*size*(q.uniform(1.0,1.5) if i<max(2,n//5) else q.uniform(.22,.72));m=q.randint(4,6) if i%3 else 7
        A=sorted((k+q.uniform(-.28,.28))/m*math.tau for k in range(m));f=np.array([(math.cos(b)*q.uniform(.6,1.15),math.sin(b)*q.uniform(.45,.9),0) for b in A])*r
        a=math.radians(ang)+q.gauss(0,.55);v=un*q.uniform(.45,1.1)*(1.15 if r<un*.7 else .8);s=q.uniform(.10,.26)*(1 if q.random()<.5 else -1)*(1 if r<un*.7 else .55)
        J.append((r,f,a,v,s,[q.uniform(0,6.3) for _ in range(3)],q.uniform(.5,1.2)))
    for r,f,a,v,s,h,s2 in sorted(J,key=lambda j:j[0]):
        X,Y=_fly(x,y,v,a,age,un*.030,.05,floor)
        if Y>p.h+3*r: continue
        k=1-lin(age,36,44)
        A,B,C=h[0]+s*age,h[1]+s*s2*age,h[2]+s*.4*age
        R=cv2.Rodrigues(np.array([A,0,0.]))[0]@cv2.Rodrigues(np.array([0,B,0.]))[0]@cv2.Rodrigues(np.array([0,0,C]))[0]
        th=np.array([0,0,r*.17]);F=(f+th)@R.T*k;G=(f-th)@R.T*k;N=R[:,2]
        if N[2]<0: F,G,N=G,F,-N
        iw=max(1.2,un*.055);at=lambda M:[(X+u[0],Y+u[1]) for u in M];hull=cv2.convexHull(np.float32(at(F)+at(G)))[:,0]
        _fill(p,hull,dk,ink=INK,iw=iw)
        for i in range(len(f)):
            j=(i+1)%len(f);_fill(p,[at(F)[i],at(F)[j],at(G)[j],at(G)[i]],dk)
        lum=float(N@L);c=lt if lum>.45 else md
        _fill(p,at(F),c)
        if r>un*.4 and c is lt:                                # hard shadow across part of the face
            U=at(F);m=len(U);_fill(p,[U[0],U[1],((U[1][0]+U[2][0])/2,(U[1][1]+U[2][1])/2),((U[0][0]+U[m-1][0])/2,(U[0][1]+U[m-1][1])/2)],md)
        p.c.drawPath(_path(at(F)),skia.Paint(Color=skia.Color(*INK),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=float(iw*.7),StrokeJoin=skia.Paint.kRound_Join))

def oil(p,x,y,un,age,seed,ang=-90):
    """strings of dark oil that neck, part and fall as drops"""
    if not 0<=age<LIFE['oil']: return
    q=rng(seed);k=1-lin(age,14,22)
    for i in range(7):
        a=math.radians(ang)+q.gauss(0,.42);v=un*q.uniform(.5,1.05);w=un*q.uniform(.16,.34);ln=q.uniform(2.5,5.5);h=q.uniform(0,6);g=un*.045
        P=[_fly(x,y,v*(.55+.45*j/9),a+.05*math.sin(h+j),max(0,age+.6-ln*(1-j/9)*.35),g,.07) for j in range(10)]
        brk=lin(age,4,10)
        if brk<1: _fill(p,_trail(P,w*(1-brk*.75)*1.1,.85),OIL[0])
        for j in range(1,10):
            r=w*(.35+.65*abs(math.sin(h+j*1.9)))*(.5+.06*j)*k
            if r<1: continue
            b=P[j];c=P[j-1];d=math.atan2(b[1]-c[1],b[0]-c[0]);e=r*(1.2+1.2*(1-brk))
            _fill(p,impact._lens(b[0],b[1],d,e*2.6,r*2,0),OIL[0]);_fill(p,_blob(b[0],b[1],r*.92,h+j),OIL[0])
            if r>un*.07: _fill(p,impact._lens(b[0]-r*.25,b[1]-r*.35,d,r*1.1,r*.42,r*.1),OIL[1])

# ------------------------------------------------------------------ smoke, steam
def smoke(p,x,y,un,age,seed,dirx=.4,rate=2.6,power=1.,tones=SMOKE):
    """rising column, continuous from age 0; dirx = sideways lean of the wind"""
    if age<0: return
    G=[];H=[];n=int(age/rate)
    for i in range(max(0,n-30),n+1):
        t=age-i*rate;q=rng(seed,i)
        if t<0: continue
        L=62+q.uniform(-8,8);u=t/L
        if u>=1: continue
        r=un*power*(.55+2.3*u**.65)*q.uniform(.8,1.2);X=x+un*power*(dirx*(.9*t*.1+13*u*u)+math.sin(t*.09+i*.8)*.35*u*3);Y=y-un*power*(15*u**.82)
        g=[]
        for j in range(4):
            b=q.uniform(0,6.3)+t*.035*(1 if j%2 else -1);d=r*q.uniform(.45,.8);g.append((X+math.cos(b)*d*1.05,Y+math.sin(b)*d*.7,r*q.uniform(.5,.72),q.uniform(0,6)+t*.05))
        G.append(g+[(X,Y,r*.72,i+t*.04)])
        if u>.5:
            e=(u-.5)/.5
            for j in range(3): b=q.uniform(0,6.3);H.append((X+math.cos(b)*r*.8,Y+math.sin(b)*r*.6+r*.3,r*1.25*e**1.1*q.uniform(.6,1.1),j+i))
    mass(p,G,tones,H)
def steam(p,x,y,un,age,seed,ang=-60,power=1.,tones=STEAM):
    """venting jet: blows for ~16 frames then thins"""
    if not 0<=age<LIFE['steam']: return
    a=math.radians(ang);ca,sa=math.cos(a),math.sin(a);G=[];H=[]
    for i in range(18):
        t=age-i*.9;q=rng(seed,i)
        if t<0: continue
        L=q.uniform(14,20);u=t/L
        if u>=1: continue
        d=un*power*7.5*(1-math.exp(-t/6));r=un*power*(.18+1.15*u**.8)*q.uniform(.8,1.2);s=q.uniform(-.5,.5)*r;X=x+ca*d-sa*s;Y=y+sa*d+ca*s-un*.9*u*u*power
        G.append([(X,Y,r,i+t*.06)]+[(X+math.cos(b)*r*.75,Y+math.sin(b)*r*.7,r*.6,i+j) for j,b in enumerate((q.uniform(0,3),q.uniform(3,6)))])
        if u>.45: H.append((X-ca*r*.3,Y+r*.35,r*1.5*(u-.45)/.55,i))
    if age<17:
        l=un*power*3.4*min(1,(age+1)/3);w=un*power*.32;_fill(p,[(x-sa*w*.3,y+ca*w*.3),(x+ca*l-sa*w,y+sa*l+ca*w),(x+ca*l*1.25,y+sa*l*1.25),(x+ca*l+sa*w,y+sa*l-ca*w),(x+sa*w*.3,y-ca*w*.3)],tones[2])
    mass(p,G[::-1],tones,H)

# ------------------------------------------------------------------ ground
def _dustbank(x,y,un,t,q,side,reach,high,life,n=9):
    """low dust rolling away from x on one side; returns groups, holes"""
    G=[];H=[];e=1-math.exp(-t/9);k=lin(t,life*.5,life)
    for i in range(n):
        u=(i+q.uniform(.1,.9))/n;X=x+side*un*(reach*e*(.12+.88*u)+t*.05);h=high*(.35+.65*math.sin(math.pi*min(1,u*.75+.25)))*q.uniform(.75,1.25);r=un*h*(.35+.65*min(1,t/10))*(1-.35*k)
        g=[]
        for j in range(5):
            b=q.uniform(-3.3,.2)+side*t*.05;d=r*q.uniform(.4,.8);g.append((X+math.cos(b)*d*1.2,y-r*.42+math.sin(b)*d*.8-un*.03*t*u,r*q.uniform(.34,.6),q.uniform(0,6)+t*.06))
        G.append(g+[(X,y-r*.3,r*.66,i)])
        for j in range(3):
            b=q.uniform(0,6.3);H.append((X+math.cos(b)*r*.9,y-r*.4+math.sin(b)*r*.5,r*1.3*k**1.2*q.uniform(.7,1.2),i+j))
    return G,H
def dustwall(p,x,y,un,age,seed,dirx=1,size=1.):
    if not 0<=age<LIFE['dustwall']: return
    G,H=_dustbank(x,y,un*size,age+1,rng(seed),1 if dirx>=0 else -1,17,2.6,LIFE['dustwall'],12);mass(p,G,DUST,H,clipy=y+un*.4)
def groundburst(p,x,y,un,age,seed,lean=0.,size=1.):
    """turf and soil thrown up by a giant; y = ground line; lean -1..1 tips the wall"""
    if not 0<=age<LIFE['groundburst']: return
    un=un*size;q=rng(seed);t=age+.7
    if age>2:
        for s in (-1,1): G,H=_dustbank(x,y,un,age-2,rng(seed,s+3),s,9+3*s*lean,2.3,44);mass(p,G,DUST,H,clipy=y+un*.5)
    T=[]
    for i in range(13):
        u=(i-6)/6;a=-math.pi/2+u*.85+lean*.45+q.uniform(-.12,.12);v=q.uniform(.7,1.2)*(1.15-.45*abs(u));L=un*8*v*(1-math.exp(-t/3.2))*(1-lin(age,9,20)**1.5);w=un*q.uniform(.55,.95)*(1-lin(age,5,20)*.75)
        T.append((x+u*un*3.6,a,L,w,q.uniform(-.12,.12),i))
    if age<20:
        for col,ix in ((SOIL[1],0),(SOIL[2],1)):
            for X,a,L,w,b,i in T:
                if L>4:
                    P=_tongue(X,y+un*.2,a,L,w,rng(seed,40+i),bend=b)
                    _fill(p,P[ix],SOIL[ix] if ix==0 else SOIL[1])
    for i in range(34):
        a=-math.pi/2+q.gauss(0,.55)+lean*.4;v=un*q.uniform(.45,1.25);r=un*(q.uniform(.5,.85) if i<6 else q.uniform(.1,.36));X,Y=_fly(x+q.uniform(-3,3)*un,y,v,a,t,un*.055,.05)
        if Y>y+un*.3 or age>40: continue
        _clod(p,X,Y,r,q.uniform(0,6)+q.uniform(-.16,.16)*t,seed*50+i,i<6 or i%4==0)
    if age>5: G,H=_dustbank(x,y+un*.3,un,age-5,rng(seed,9),1,5,1.5,40,5);G2,H2=_dustbank(x,y+un*.3,un,age-5,rng(seed,10),-1,5,1.5,40,5);mass(p,G+G2,DUST,H+H2,clipy=y+un*.9)

# ------------------------------------------------------------------ shockwave
def ringwave(img,x,y,un,age,gy=None,flat=.2,reach=30.):
    """bent-air ring round (x,y) that shifts the picture + flattened pale ring on the grass at gy (default y). returns the image"""
    if not 0<=age<LIFE['ringwave']: return img
    H,W=img.shape[:2];gy=y if gy is None else gy;e=1-math.exp(-(age+.8)/5.);k=1-age/LIFE['ringwave'];R=un*reach*e;src=np.asarray(img,np.float32)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot(xx-x,(yy-y));w=un*(1.6-.7*e);u=(d-R)/w;s=np.exp(-u*u)*u*un*.9*k
    out=cv2.remap(src,xx-(xx-x)/(d+1)*s,yy-(yy-y)/(d+1)*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    p=Pen(img);q=rng(int(x)+7)
    for i in range(16):
        a0=i/16*math.tau+q.uniform(-.15,.15);sp=.39*q.uniform(.5,1.1)*(.5+.5*k);w=un*q.uniform(.2,.8)*k;P=[];Q=[]
        for j in range(13):
            z=a0+sp*j/12;o=w*math.sin(math.pi*j/12)*(.4+.6*abs(math.sin(z)));P.append((x+math.cos(z)*(R+o),gy+math.sin(z)*(R+o)*flat));Q.append((x+math.cos(z)*(R-o),gy+math.sin(z)*(R-o)*flat))
        _fill(p,P+Q[::-1],(250,250,232),.85*min(1,k*1.8))
    return p.over(out).astype(img.dtype) if img.dtype==np.uint8 else p.over(out)
def windgrass(p,un,age,seed,x=960.,y=760.,top=None,flat=.2,n=130):
    """flattened-grass streaks sweeping outwards on the ground round (x,y)"""
    if not 0<=age<LIFE['windgrass']: return
    q=rng(seed);top=y-un*6 if top is None else top
    for i in range(n):
        a=q.uniform(0,math.tau);d=q.uniform(0,5);t=age-d;L=q.uniform(7,13);r0=q.uniform(2,30);c=TURF[2] if i%3 else TURF[0];w=q.uniform(.06,.16)
        if not 0<=t<L: continue
        k=t/L;r=un*(r0+14*(1-math.exp(-t/4)));l=un*q.uniform(1.6,4.5)*math.sin(math.pi*min(1,k*.9+.1));z=.7+.6*math.sin(a);P=[(x+math.cos(a)*(r+l*j/6),y+math.sin(a)*(r+l*j/6)*flat-un*.12*math.sin(math.pi*j/6)) for j in range(7)]
        if P[0][1]<top or P[-1][1]<top: continue
        _fill(p,_trail(P,un*w*2*z*(1-k*.6),.6),c,.9)

# ------------------------------------------------------------------ flame, blade
FLAME=dict(orange=((226,84,28),(255,190,70),(255,250,214)),blue=((44,110,226),(130,206,255),(246,253,255)))
def thruster(p,x,y,un,ang,power,f,col='orange'):
    """layered flat flame, flickers on twos; power 0..1+"""
    if power<=0: return
    T=FLAME[col] if isinstance(col,str) else col;q=rng(int(f//2),3);a=math.radians(ang);L=un*(2+5.5*power)*q.uniform(.88,1.1);w=un*(.55+.35*power)
    def shape(k,kw,n=11):
        l=[];r=[];h=q.uniform(0,6)
        for i in range(n):
            u=i/n;e=w*kw*(.62+1.1*u)*(1-u)**.75 if u else w*kw*.62;wb=.16*w*math.sin(h+u*9)*u;l.append((u*L*k,e*(1+.18*math.sin(h+u*13))+wb));r.append((u*L*k,-e*(1+.18*math.sin(h*2+u*11))+wb))
        P=l+[(L*k,.2*w*math.sin(h))]+r[::-1];return [(x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v) for u,v in P]
    _fill(p,shape(1.,1.25),T[0]);_fill(p,shape(.8,.92),T[1]);_fill(p,shape(.55,.6),T[2])
    for i in range(3):
        u=L*(.16+.15*i);r=w*(.42-.09*i);_fill(p,[(x+math.cos(a)*(u+c)-math.sin(a)*v,y+math.sin(a)*(u+c)+math.cos(a)*v) for c,v in ((-r*1.3,0),(0,r*.62),(r*1.3,0),(0,-r*.62))],T[1])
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
    """enormous sea splash; y = waterline"""
    if not 0<=age<LIFE['splash']: return
    un=un*size;t=age+.5;q=rng(seed);k=lin(age,44,64)
    R=un*(3+13*(1-math.exp(-t/14)))
    for s,c,o in ((1.,SEA[1],1.),(.86,SEA[2],1.),(.62+.25*lin(age,10,50),SEA[0],1.)):
        P=[(x+math.cos(b)*R*s*(1+.05*math.sin(b*9+seed)+.04*math.sin(b*17+t*.1)),y+math.sin(b)*R*s*.16*(1+.12*math.sin(b*13+seed+t*.08))) for b in np.linspace(0,math.tau,90,False)];_fill(p,P,c,o*(1-k))
    def fan(n,spread,H,t0,T,w,base,cols,sd):
        tt=t-t0
        if tt<=0 or tt>T: return
        J=[]
        for i in range(n):
            u=(i-(n-1)/2)/max(1,(n-1)/2);h=H*q.uniform(.7,1.15)*(1-.35*abs(u))*un*4*(tt/T)*(1-tt/T);J.append((x+u*base*un*(1+tt/T*.3),-math.pi/2+u*spread,h**1. if h>0 else 0,un*w*q.uniform(.8,1.2)*(1-.5*tt/T),i))
        for ix,c in ((0,cols[1]),(1,cols[2])):
            for X,a,L,w_,i in J:
                if L>3: _fill(p,_tongue(X,y+un*.1,a,L,w_,rng(seed,sd+i),rag=.25)[ix],c)
    fan(13,.95,9,0,26,.75,4.4,SEA,100);fan(7,.22,21,3,44,1.25,1.8,SEA,200)
    for i in range(90):
        a=-math.pi/2+q.gauss(0,.34);v=un*q.uniform(.5,1.75);r=un*q.uniform(.07,.34);X,Y=_fly(x+q.gauss(0,1.5)*un,y,v,a,max(0,t-q.uniform(0,5)),un*.055,.02)
        if Y>y or age>60: continue
        _fill(p,_blob(X,Y,r,i),SEA[2] if i%3 else SEA[1])

# ------------------------------------------------------------------ light, treatment
def glowcore(img,x,y,r,strength=1.,col=(255,150,50)):
    """additive bloom, the one soft effect; col is RGB; returns the image"""
    H,W=img.shape[:2];R=int(r*3);x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)),max(0,int(y-R)),min(H,int(y+R))
    if strength<=0 or x1<=x0 or y1<=y0: return img
    out=np.array(img,np.float32);yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);d=np.hypot(xx-x,yy-y)/r;g=(.75*np.exp(-d*d*2.2)+.35*np.exp(-d*1.6))*np.clip((3-d)/1.2,0,1)*strength
    out[y0:y1,x0:x1]+=g[...,None]*np.float32(col[::-1]);out=np.clip(out,0,255);return out.astype(img.dtype)
def embers(p,x,y,un,age,seed,n=22,spread=2.):
    if age<0: return
    for i in range(n):
        q=rng(seed,i);L=q.uniform(26,48);t=(age+q.uniform(0,L));c=int(t//L);t%=L
        if t>age: continue
        q=rng(seed,i+97*c);u=t/L;X=x+un*(q.uniform(-spread,spread)+math.sin(t*.16+i)*.5*u+q.uniform(-.5,1.2)*u*2);Y=y-un*q.uniform(3,8)*u**.85;r=un*q.uniform(.05,.13)*(1-u)**.6;b=t*.3+i
        _fill(p,[(X+math.cos(b+j*math.pi/2)*r*(1.5 if j%2 else .8),Y+math.sin(b+j*math.pi/2)*r*(1.5 if j%2 else .8)) for j in range(4)],HOT if u<.25 else AMB if u<.6 else RED)
def speedlines(p,ang,f,power=1.,col=(255,255,255),dark=(40,52,70)):
    q=rng(int(f),11);a=math.radians(ang);ca,sa=math.cos(a),math.sin(a);D=math.hypot(p.w,p.h);S=p.w/1920
    for i in range(int(46*power)):
        o=(q.random()-.5)*D;o+=math.copysign(p.h*.10,o);l=q.uniform(500,1700)*S*(.5+.5*power);m=(q.random()-.5)*p.w*1.2;w=q.uniform(1.2,7)*S;cx,cy=p.w/2-sa*o+ca*m,p.h/2+ca*o+sa*m
        _fill(p,impact._sliver(cx,cy,a,-l/2,l/2,w,.7),dark if i%4==0 else col,q.uniform(.5,.95))
def impactframe(img,x,y,f,seed=1,accent=None):
    """held-hit treatment: f 0 white ground/black shapes, 1 inverted, 2 white again thinner, 3 light strokes only; returns the image"""
    if not 0<=f<LIFE['impactframe']: return img
    f=int(f);H,W=img.shape[:2];S=W/1920;q=rng(seed,f)
    if f<3:
        g=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY);g=cv2.medianBlur(g,7);b=(g>105).astype(np.float32)
        e=cv2.dilate(cv2.Canny(g,60,150),np.ones((3,3)))>0
        b=np.where(e,0,b) if f!=1 else np.where(e,1,1-b);out=np.repeat((b*243+12)[...,None],3,2).astype(np.float32);out=cv2.GaussianBlur(out,(3,3),0)
    else: out=np.array(img,np.float32)
    p=Pen(img)
    for i in range((90,90,60,40)[f]):
        a=q.uniform(0,math.tau);r=q.uniform(300,620)*S*(1,1.1,1.4,1.7)[f];w=q.uniform(4,34)*S*(1,1,.6,.4)[f];_fill(p,[(x+math.cos(a)*r,y+math.sin(a)*r),(x+math.cos(a)*2600-math.sin(a)*w,y+math.sin(a)*2600+math.cos(a)*w),(x+math.cos(a)*2600+math.sin(a)*w,y+math.sin(a)*2600-math.cos(a)*w)],((12,12,16),(255,255,255),(12,12,16),(255,255,255))[f])
    out=p.over(out);return np.clip(out,0,255).astype(img.dtype)
