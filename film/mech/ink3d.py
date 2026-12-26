"""Inks the flat data pictures like drawn animation: two tones, clean outlines, and hand-placed face and muscle lines."""
import numpy as np,cv2,skia,math
from cast import *
INK=(26,19,24);K=1.5  # working size is 1.5x the final 1080p frame
hexc=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
def spath(P,hard=None,closed=False):
    n=len(P);p=skia.Path();p.moveTo(*P[0]);hard=hard or [0]*n
    def tan(i,s):
        if hard[i%n] or (not closed and i in(0,n-1)): j=i+s;v=P[j%n]-P[i%n] if closed or 0<=j<n else P[i]-P[i-s];v=v*s
        else: v=P[(i+1)%n]-P[(i-1)%n]
        return v/(np.linalg.norm(v)+1e-9)
    for i in range(n if closed else n-1):
        a,b=P[i],P[(i+1)%n];k=np.linalg.norm(b-a)*.36;u,w=tan(i,1)*k,tan((i+1)%n if closed else i+1,-1)*k;p.cubicTo(*(a+u),*(b-w),*b)
    if closed: p.close()
    return p
def taper(c,P,w,col,a=.15,b=.1):
    if len(P)<2: return
    m=skia.PathMeasure(spath(P),False);L=m.getLength()
    if L<2: return
    n=max(6,int(L/5));l=[];r=[]
    for i in range(n+1):
        q,t=m.getPosTan(L*i/n);u=i/n;e=(a+(1-a)*math.sin(min(1,u/.45)*math.pi/2)) if u<.45 else b+(1-b)*math.cos((u-.45)/.55*math.pi/2);o=w*.5*e;l.append((q.x()-t.y()*o,q.y()+t.x()*o));r.append((q.x()+t.y()*o,q.y()-t.x()*o))
    p=skia.Path();p.addPoly([skia.Point(*x) for x in l+r[::-1]],True);c.drawPath(p,skia.Paint(Color=skia.Color(*col),AntiAlias=True))
mir=lambda q:[(-p[0],*p[1:]) for p in q]
class Mark:
    def __init__(s,kind,pts,side=1,w=3.,**k): s.kind=kind;s.hard=[len(p)>2 for p in pts];s.t,s.b=attach(pts,side);s.w=w;s.k=k
    def pos(s,V): return (V[s.t]*s.b[...,None]).sum(1)
def both(kind,q,**k): return [Mark(kind,q,**k),Mark(kind,mir(q),**k)]
circ=lambda x,y,r,n=10:[(x+math.cos(a)*r,y+math.sin(a)*r*1.1) for a in np.linspace(0,2*np.pi,n,False)]
BODY=[Mark('line',[(0,5.3),(.02,4.8),(0,4.35)],w=2.8),Mark('line',[(0,3.9),(.01,3.1),(0,2.2)],w=2.6)]+both('line',[(.10,4.22),(.65,4.02),(1.22,4.18),(1.52,4.62)],w=3.6)+both('line',[(1.62,5.75),(1.50,5.2),(1.56,4.7)],w=3.2)+both('line',[(.14,3.55),(.50,3.52)],w=2.6)+both('line',[(.14,2.98),(.48,2.96)],w=2.6)+both('line',[(.98,3.55),(.80,2.7),(.86,1.9)],w=2.8)+both('line',[(1.28,3.62),(1.02,3.44)],w=2.6)+both('line',[(1.26,3.30),(1.02,3.14)],w=2.6)+both('line',[(1.02,1.1),(.62,.62),(.36,.25)],w=2.8)+both('line',[(.30,5.98),(.62,6.0)],w=2.8)+both('line',[(1.25,-2.85),(1.5,-3.1),(1.75,-2.9)],w=2.6)+both('line',[(1.02,5.25),(1.14,5.08)],w=2.2)+both('line',[(1.14,5.30),(1.26,5.13)],w=2.2)+both('line',[(1.5,-.5),(1.42,-1.6)],w=2.4)
BODY+=[Mark('line',[(0,5.4),(.02,4.0),(0,2.2)],side=-1,w=3)]+both('line',[(.42,5.5),(.70,4.6),(1.45,4.35)],side=-1,w=3)+both('line',[(1.2,3.6),(.72,2.7),(.66,2.0)],side=-1,w=2.6)+both('line',[(.35,.05),(.75,-.12),(1.25,.05)],side=-1,w=2.8)+both('line',[(1.25,-3.05),(1.7,-3.05)],side=-1,w=2.4)
BODY+=both('line',[(1.02,6.02),(1.36,5.86),(1.60,5.58)],w=2.8)+both('line',[(.78,5.72),(1.06,5.66),(1.30,5.48)],w=2.3)+both('line',[(1.0,5.98),(1.34,5.80),(1.58,5.5)],side=-1,w=2.6)
HURT={n:[Mark('fill',[(k*x,y,1) for x,y in q]) for q in([(.26,7.98),(.40,7.95),(.55,7.99),(.52,7.88),(.44,7.84),(.40,7.78),(.32,7.84)],)]+[Mark('fill',[(k*x,y,1) for x,y in q]) for q in([(.20,8.44),(.26,8.42),(.24,8.28),(.27,8.16),(.21,8.27)],)] for n,k in(('A',-1),('B',1))}
MSHADE=both('fill',[(.10,4.22,1),(.65,4.02),(1.22,4.18),(1.52,4.62,1),(1.26,3.98),(.66,3.78),(.16,3.98,1)])+both('fill',[(.98,3.55,1),(.80,2.7),(.86,1.9,1),(1.02,2.6)])+both('fill',[(.14,3.55,1),(.50,3.52,1),(.40,3.40),(.18,3.42,1)])+both('fill',[(.42,5.5,1),(.70,4.6),(1.45,4.35,1),(.85,4.30),(.45,4.7)],side=-1)
SE=lambda P:[(.285+(p[0]-.29)*.74,8.215+(p[1]-8.21)*.76,*p[2:]) for p in P]
EYE=SE([(.105,8.165,1),(.17,8.25),(.31,8.285),(.475,8.235,1),(.38,8.13),(.21,8.115)])
FACE=dict(white=both('fill',EYE),lid=both('line',SE([(.085,8.145),(.165,8.262),(.31,8.298),(.50,8.232)]),w=6.),low=both('line',SE([(.19,8.105),(.3,8.10),(.41,8.135)]),w=2.4),iris=[Mark('fill',circ(x,8.215,.07)) for x in(.272,-.272)],pupil=[Mark('fill',circ(x,8.215,.03)) for x in(.272,-.272)],
 browang=both('fill',[(.055,8.235,1),(.20,8.305),(.40,8.405),(.60,8.36,1),(.43,8.52),(.22,8.465),(.055,8.385,1)]),browup=both('fill',[(.08,8.47,1),(.22,8.50),(.40,8.50),(.58,8.41,1),(.42,8.585),(.22,8.60),(.08,8.55,1)]),frown=both('line',[(.035,8.33),(.055,8.42),(.04,8.5)],w=2.6),
 shut=both('line',[(.09,8.16),(.2,8.20),(.33,8.21),(.49,8.255)],w=7)+both('line',[(.13,8.09),(.26,8.13),(.42,8.15)],w=3)+both('line',[(.50,8.27),(.58,8.31)],w=3)+both('line',[(.51,8.22),(.60,8.23)],w=3),
 nose=[Mark('line',[(-.10,7.775),(0,7.735),(.10,7.775)],w=3),Mark('line',[(.075,8.10),(.105,7.93)],w=2.6)],nshade=[Mark('fill',[(-.115,7.775,1),(0,7.735),(.115,7.775,1),(.05,7.675),(-.05,7.675)])],fold=both('line',[(.24,7.74),(.33,7.56)],w=2.8),hollow=both('fill',[(.70,7.98,1),(.56,7.80),(.47,7.52,1),(.62,7.66)]),sock=both('fill',[(.06,8.26,1),(.20,8.31),(.17,8.21),(.09,8.13,1)]),under=[Mark('fill',[(-.17,7.30,1),(0,7.275),(.17,7.30,1),(.08,7.235),(-.08,7.235)])],
 shut_m=[Mark('line',[(-.25,7.455),(-.1,7.495),(0,7.48),(.1,7.495),(.25,7.455)],w=4)],lip=[Mark('fill',[(-.13,7.365,1),(0,7.35),(.13,7.365,1),(.06,7.31),(-.06,7.31)])],
 teeth=[Mark('fill',[(-.17,7.535,1),(-.06,7.565),(.06,7.565),(.17,7.535,1),(.235,7.385,1),(.10,7.415),(-.10,7.415),(-.235,7.385,1)])],tmid=[Mark('line',[(-.19,7.462),(0,7.488),(.19,7.462)],w=2.2)],tup=[Mark('line',[(-.245,7.375),(-.18,7.535),(-.06,7.572),(.06,7.572),(.18,7.535),(.245,7.375)],w=4.6)],tlow=[Mark('line',[(-.225,7.385),(-.10,7.41),(.10,7.41),(.225,7.385)],w=3.4)],
 open=[Mark('fill',[(-.24,7.50,1),(-.11,7.575),(.11,7.575),(.24,7.50,1),(.22,7.32),(.1,7.215),(-.1,7.215),(-.22,7.32)])],oteeth=[Mark('fill',[(-.21,7.52,1),(-.1,7.565),(.1,7.565),(.21,7.52,1),(.12,7.50),(-.12,7.50)])],tongue=[Mark('fill',[(-.13,7.27),(0,7.33),(.13,7.27),(.07,7.225),(-.07,7.225)])],
 cheek=both('line',[(.52,7.78),(.47,7.72)],w=2.4)+both('line',[(.58,7.76),(.53,7.69)],w=2.4),scar=[Mark('line',[(.40,8.62),(.36,8.45),(.385,8.32)],w=4.4),Mark('line',[(.40,8.10),(.42,7.98)],w=3.6)],bruise=[Mark('line',[(-.42,7.95),(-.5,7.88),(-.46,7.80)],w=3),Mark('line',[(-.5,7.98),(-.57,7.93)],w=3)])
SOLE=(Actor.ref if Actor.ref is not None else Human(REFSHAPE,1.).V)[:NB,1].min()
def region(a,R,t):
    """costume zones straight from body coordinates, so edges are razor clean. 1 skin 2 suit 3 accent 4 glove 5 boot 6 hair 7 beard"""
    x,y,z=np.abs(R[...,0]),R[...,1],R[...,2];o=np.full(x.shape,2,np.uint8);arm=t>.02
    if a=='A': yk=5.02+1.02*np.clip(x/1.9,0,1)**1.15-.28*np.clip(1-x/.5,0,1);o[(y>yk)&(~arm|(t<.02+.16*np.clip((y-4.6)/1.2,0,1)))]=3;fz=np.clip((z+.25)/.8,0,1);fz=fz*fz*(3-2*fz);col=6.30+.42*x+1.6*np.maximum(x-.66,0)+.12*(1-fz)-.32*np.clip(1-x/.62,0,1)*fz;o[y>col-.17]=2;o[y>col]=1;o[t>1.42]=4;o[(t>1.42)&(t<1.50)]=8;o[(y<1.62)&(y>1.20)&~arm]=5;o[(y<1.66)&(y>1.16)&(x<.26)&(z>0)&~arm]=8;em=x/.36+np.abs(y-4.95)/.50;o[(em<1)&(z>0)&~arm]=8;o[(em<.42)&(z>0)&~arm]=2;o[(y<-4.75+.35*np.clip(z*1.2,-1,1))&~arm]=5
    else: o[(x<.36*(y-3.35))&(y>3.35)&(z>.15)&~arm]=3;fz=np.clip((z+.25)/.8,0,1);fz=fz*fz*(3-2*fz);col=6.22+.42*x+1.6*np.maximum(x-.66,0)+.12-.24*fz;o[y>col]=1;o[(y<1.6)&(y>1.18)&~arm]=5;o[t>1.55]=4;o[(t>1.55)&(t<1.62)]=8;o[(y<-3.7+.3*np.clip(z*1.2,-1,1))&~arm]=5
    ear=(x>.80)&(y<8.45);o[(o==1)&~ear&(y>hairline(R)+.05*np.abs(((np.arctan2(R[...,0],z-.4)*5)%1)*2-1)*(1 if a=='A' else .2))]=6
    if a=='B':
        jaw=~ear&(y>JAW(z))&(y<7.74-.10*np.clip(x/.4,0,1)+.42*np.clip((x-.52)/.2,0,1))&(y>6.93+.25*np.clip(.75-z,0,1))&(z>.22)&(o==1);mouth=((x/.255)**2+((y-7.455)/.115)**2)<1;ms=(x<.33)&(y<7.70)&(y>7.56-.25*np.clip(x-.18,0,1));o[jaw&~mouth&((y<7.56)|ms|(x>.33))]=7
    o[(o==1)&(y<JAW(z))&(y>4)&~arm]=9
    return o
JAW=lambda z:np.interp(z,[.05,.30,.62,.95,1.2],[7.62,7.46,7.16,6.99,6.95])
def shade_of(c,z): return {9:'skin',1:'skin',2:'suit',3:'acc',4:'glove',5:'boot',6:'hair',7:'beard',8:'emb'}[z]
def ink(S,d,A,sun,lw=1.,flat=None):
    """d: data pictures from Stage.shoot; A: actors in view. returns premultiplied RGBA at working size"""
    global K
    K=S.w/1920
    N,R,I,Z=d['N'][...,:3],d['R'][...,:3],d['I'],d['Depth.Z'];al=d['Combined'][...,3]>.5;gr=al&(I[...,1]>50);al=al&~gr;h,w=al.shape;L=np.array(sun,float);L/=np.linalg.norm(L);n=N/(np.linalg.norm(N,axis=-1,keepdims=True)+1e-9);dl=n@L;lit=d['Diffuse Direct'][...,0]>1e-4;S.shadow=(cv2.GaussianBlur((gr&~lit).astype(np.float32),(0,0),4*K)>.42).astype(np.float32)
    who=np.where(al,np.round(I[...,1]),0).astype(int);hair=al&(I[...,0]>5);zone=np.zeros((h,w),np.uint8);rgb=np.zeros((h,w,3),np.float32);sh=np.zeros((h,w),bool)
    for a in A:
        m=who==a.who;zone[m]=region(a.n,R[m],I[m][:,0])
        zone[m&hair]=6
    face=al&~hair&((zone==1)|(zone==7))&(R[...,1]>6.95);sh=None;t=np.where(face,-.12,.10);t=np.where(zone==6,-.2,t);cast=cv2.GaussianBlur(((dl>t+.25)&~lit&~hair&al).astype(np.float32),(0,0),7*K)>.62;sh=(dl<t)|(cast&(dl>t+.1)&~hair);sh[hair]=dl[hair]<-9.
    for a in A:  # the face is lit as one simple form: a single clean shadow down one side, and one under the jaw
        m=face&(who==a.who);q=R[m];v=np.stack([q[:,0],(q[:,1]-8.)*.22,np.maximum(q[:,2]-.25,0)*.62],1);v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9;vw=S.eye-a.G[a.head];lf=L+1.0*vw/np.linalg.norm(vw);lf/=np.linalg.norm(lf);sh[m]=v@(a.M.T@lf)<-.16
        m=(who==a.who)&(zone==9);sh[m]=R[...,1][m]>JAW(R[...,2][m])-.62;m=(who==a.who)&(zone==5)&(R[...,1]<SOLE+.42);sh[m]=True
    b=cv2.GaussianBlur((sh&al).astype(np.float32),(0,0),3.2*K)/np.maximum(cv2.GaussianBlur(al.astype(np.float32),(0,0),3.2*K),1e-3);sh=b>.5;lim0=int((w*.05)**2);hd=face|(zone==6)
    for pol in(1,0):  # drop specks so every shadow is one clean shape
        q=((sh==bool(pol))&al).astype(np.uint8);n_,lb,stt,_=cv2.connectedComponentsWithStats(q,connectivity=4);small=np.where(stt[:,4]<lim0)[0];small=small[[not hd[lb==i].any() if stt[i,4]>(w*.011)**2 else True for i in small]] if len(small) else small;small=small[small>0]
        if len(small): sh[np.isin(lb,small)]=not pol
    for a in A:
        for z in range(1,10):
            c=a.col.get(shade_of(None,z))
            if not c: continue
            m=(who==a.who)&(zone==z)
            for k in(0,1): rgb[m&(sh==bool(k))]=hexc(c[k])
    if flat is not None: rgb[al]=flat[0]
    # outlines
    e=np.zeros((h,w),np.uint8);inn=e.copy();lock=np.where(hair,np.round(I[...,2]),0);Zf=np.where(al,Z,1e4)
    for ax in(0,1):
        s0=(slice(None,-1),slice(None)) if ax==0 else (slice(None),slice(None,-1));s1=(slice(1,None),slice(None)) if ax==0 else (slice(None),slice(1,None))
        dz=np.abs(Zf[s0]-Zf[s1]);mth=(np.abs(R[s0][...,0])<.36)&(R[s0][...,1]>7.25)&(R[s0][...,1]<7.66);eyz=(R[s0][...,1]>8.02)&(R[s0][...,1]<8.36)&(np.abs(R[s0][...,0])<.6);lim=np.where(face[s0]&face[s1],np.where(mth|eyz,9.,.15),np.where((I[s0][...,0]>2.1)&(I[s0][...,0]<5),.09,.30));lim=np.where(hair[s0]&hair[s1]&(who[s0]==2),9.,lim);out=(who[s0]!=who[s1])|(dz>lim*1.6);e[s0]|=out;q=((zone[s0]!=zone[s1])|((dz>lim*.75)&~hair[s0])|((lock[s0]!=lock[s1])&(dz>.20)&(who[s0]==1)))&~out;inn[s0]|=q
    el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r));r1=max(2,int(round(2.6*K*lw*(1 if flat is None else 2.2))));r2=max(2,int(round(2.0*K*lw*(1 if flat is None else 2.2))));edge=cv2.dilate(e,el(r1))|cv2.dilate(inn,el(r2));outer=(cv2.GaussianBlur(cv2.dilate(e,el(r1)).astype(np.float32),(0,0),.7)>.42);edge=(cv2.GaussianBlur(edge.astype(np.float32),(0,0),.7)>.42)|outer;nl,lb,stt,_=cv2.connectedComponentsWithStats(edge.astype(np.uint8),connectivity=8);tiny=np.flatnonzero(stt[:,4]<(w*.0075)**2);tiny=tiny[tiny>0];edge&=~np.isin(lb,tiny);outer&=edge;soft=edge&~outer;rgb[outer]=INK if flat is None else flat[1];rgb[soft]=rgb[soft]*.22 if flat is None else flat[1];alpha=(al|edge).astype(np.float32)
    # hand-placed lines and faces, kept to the skin they belong to
    for a in (A if flat is None else []):
        for grp,mask in(('face',(who==a.who)&~hair&(zone!=2)&(zone!=4)&(zone!=5)&(zone!=9)),('body',(who==a.who)&~hair&(zone!=1)&(zone!=9)&(zone!=7)&(I[...,0]<.9))):
            sf=skia.Surface(w,h);c=sf.getCanvas();fwd=a.M@np.array([0,0,1.]);V=a.P[:NB]
            def vis(mk,lim=.08):
                P=mk.pos(V);nn=mk.pos(a.N);vw=S.eye-P;vw/=np.linalg.norm(vw,axis=1,keepdims=True);q=S.project(P);return q[:,:2],(nn*vw).sum(1)>lim
            def line(mk,col=INK,w=1.):
                P,v=vis(mk);sc=np.clip(S.foc/np.linalg.norm(a.G[a.head]-S.eye)/260,.45,1.6)
                if grp=='body': sc=np.clip(sc*1.5,.75,1.4)
                if v.all(): taper(c,P,mk.w*w*sc*K*lw,col)
                elif v.sum()>1: i=np.where(v)[0];taper(c,P[i[0]:i[-1]+1],mk.w*w*sc*K*lw,col)
            def fill(mk,col,clip=None):
                P,v=vis(mk,.0)
                if v.mean()<.6: return None
                p=spath(P,mk.hard,True)
                if clip is not None: c.save();c.clipPath(clip,True)
                c.drawPath(p,skia.Paint(Color=skia.Color(*col),AntiAlias=True))
                if clip is not None: c.restore()
                return p
            def eye(mk,clip):
                P=mk.pos(V);q=S.project(P)[:,:2].mean(0);u=.076*a.h.scale*S.foc/np.linalg.norm(P.mean(0)-S.eye);vw=S.eye-P.mean(0);vw/=np.linalg.norm(vw);k=max(.55,abs(float(vw@fwd)));c.save();c.clipPath(clip,True)
                for g,cl in((.92,tuple(int(v*.62) for v in hexc(a.col['iris']))),(.42,INK)): c.drawOval(skia.Rect.MakeXYWH(float(q[0]-u*k*g),float(q[1]-u*g*1.1),float(2*u*k*g),float(2*u*g*1.1)),skia.Paint(Color=skia.Color(*cl),AntiAlias=True))
                c.restore()
            if grp=='body':
                [fill(m,INK) for m in MSHADE];px=sf.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32);k=(px[...,3:]/255)*(mask&~edge&~sh)[...,None];rgb=rgb*(1-.33*k);c.clear(0);[line(m) for m in BODY]
            else:
                x=getattr(a,'expr','set');sk=hexc(a.col['skin'][1]);mo=getattr(a,'mouth',x)
                if a.n=='A': [line(m,sk) for m in FACE['scar']]
                [fill(m,sk) for m in FACE['sock']+FACE['under']];fill(FACE['nshade'][0],sk);[line(m) for m in FACE['nose']];[line(m,tuple(int(v*.45) for v in sk)) for m in FACE['frown']]
                if x=='hit': [line(m) for m in FACE['shut']]
                else:
                    for i in(0,1):
                        p=fill(FACE['white'][i],(244,240,232))
                        if p is not None: eye(FACE['iris'][i],p)
                        line(FACE['lid'][i])
                for m in FACE['browup' if x in('hit','shock') else 'browang']: fill(m,hexc(a.col['brow']));
                if mo=='set': line(FACE['shut_m'][0]);fill(FACE['lip'][0],sk)
                elif mo=='grit': fill(FACE['teeth'][0],(240,235,224));[line(m) for m in FACE['tmid']];line(FACE['tup'][0]);line(FACE['tlow'][0]);[line(m,tuple(int(v*.45) for v in sk),.8) for m in FACE['fold']]
                else: p=fill(FACE['open'][0],(70,24,28));p is not None and (fill(FACE['oteeth'][0],(240,235,224),p),fill(FACE['tongue'][0],(176,84,88),p));line(FACE['tup'][0])
                if getattr(a,'hurt',0): fill(HURT[a.n][0],tuple(int(v) for v in np.array(sk)*.45+np.array([172,78,76])*.55));fill(HURT[a.n][1],(138,28,38))
            px=sf.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32);k=(px[...,3:]/255)*(mask&~edge)[...,None];rgb=rgb*(1-k)+(px[...,:3] if grp=='face' else rgb*.28)*k
    return np.dstack([rgb*alpha[...,None],alpha*255])
def down(p,W=1920,H=1080): return cv2.resize(p,(W,H),interpolation=cv2.INTER_AREA)
