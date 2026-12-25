"""Original all-steel suit, drawn as flat plates on a simple skeleton. Only colour on it: red eyes."""
from ink import *
import math
B,SH,HI,DK,DD='#a3aeb9','#66727f','#e9eff3','#48525d','#262c34';RED='#ff2a1f'
class M:  # 2D transform: rotate (deg), scale, move; mir flips x first
    def __init__(s,x=0,y=0,r=0,k=1,ky=None,par=None,mir=False):
        c,n=math.cos(math.radians(r)),math.sin(math.radians(r));ky=k if ky is None else ky;m=-1 if mir else 1
        L=(c*k*m,-n*ky,n*k*m,c*ky,x,y)
        if par: a,b,d,e,tx,ty=par.t;L=(a*L[0]+b*L[2],a*L[1]+b*L[3],d*L[0]+e*L[2],d*L[1]+e*L[3],a*x+b*y+tx,d*x+e*y+ty)
        s.t=L
    def __call__(s,p): a,b,d,e,x,y=s.t;return (a*p[0]+b*p[1]+x,d*p[0]+e*p[1]+y,*p[2:])
    def k(s): a,b,d,e,_,_=s.t;return math.sqrt(abs(a*e-b*d))
def plate(A,m,pts,tone='steel',sh=.16,rim=.03,lw=2.6,gl=()):
    """one armour plate: base, one hard shadow on the lower right, thin bright rim upper left, optional polished streaks (gl)"""
    P=[m(p) for p in pts];d=path(P,True);xs=[p[0] for p in P];ys=[p[1] for p in P];w=min(max(xs)-min(xs),max(ys)-min(ys))
    b,s,h={'steel':(B,SH,HI),'dark':(DK,DD,SH),'mid':('#808c98',DK,'#c3ccd4')}[tone];big='M-9000,-9000H9000V9000H-9000Z';A.n+=1;i=f'k{A.n}'
    A.defs.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>');o,r=w*sh,max(1.5,w*rim)
    A.raw(f'<path d="{d}" fill="{b}"/><g clip-path="url(#{i})"><path d="{big}{d}" transform="translate({r:.1f} {r:.1f})" fill="{h}" fill-rule="evenodd"/><path d="{big}{d}" transform="translate({-o:.1f} {-o*.62:.1f})" fill="{s}" fill-rule="evenodd"/>'+''.join(f'<path d="{path([m(p) for p in q],True)}" fill="{HI}"/>' for q in gl)+f'</g><path d="{d}" fill="none" stroke="{A.ink}" stroke-width="{max(1.8,min(6,lw*m.k())):.1f}" stroke-linejoin="round"/>')
def seam(A,m,pts,w=2.6): A.line([m(p) for p in pts],max(1.8,min(7,w*1.25*m.k())))
def bolt(A,m,x,y,r=4): p=m((x,y));A.raw(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r*m.k():.1f}" fill="{SH}" stroke="{A.ink}" stroke-width="{max(1.2,1.5*m.k()):.1f}"/>')
def streak(x,y,h,w=7,s=.35): return [[(x,y,1),(x+w,y,1),(x+w-h*s,y+h,1),(x-h*s,y+h,1)],[(x+w*1.7,y,1),(x+w*2.2,y,1),(x+w*2.2-h*s,y+h,1),(x+w*1.7-h*s,y+h,1)]]
def eye(A,m,pts,g=1.):
    P=[m(p) for p in pts];d=path(P,True);cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P);w=max(p[0] for p in P)-min(p[0] for p in P)
    if g>0 and 'eg' not in ''.join(A.defs[:1]): A.defs.insert(0,f'<radialGradient id="eg"><stop offset="0" stop-color="{RED}" stop-opacity=".85"/><stop offset=".4" stop-color="{RED}" stop-opacity=".3"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>')
    c=RED if g>.15 else '#3a1214';A.raw(f'<path d="{d}" fill="{c}" stroke="#120a0c" stroke-width="{max(2,3.4*m.k()):.1f}" stroke-linejoin="round"/>')
    if g>.15:
        q=[(cx+(p[0]-cx)*.55,cy+(p[1]-cy)*.42,1) for p in P];A.raw(f'<path d="{path(q,True)}" fill="#ffd0c4"/><ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{w*.95*g:.1f}" ry="{w*.5*g:.1f}" fill="url(#eg)"/>')
# ---- parts, front view, local units (whole figure about 960 tall)
def helmet(A,m,g=1.):
    plate(A,m,[(0,-150),(-36,-141),(-56,-104),(-57,-58,1),(-46,-20),(-24,4,1),(24,4,1),(46,-20),(57,-58,1),(56,-104),(36,-141)],'mid',.2)
    for s in(-1,1): plate(A,m,[(s*57,-88,1),(s*66,-80,1),(s*66,-44,1),(s*52,-30,1)],'dark')
    plate(A,m,[(-49,-88,1),(-30,-94),(0,-72,1),(30,-94),(49,-88,1),(47,-50),(34,-18,1),(17,0,1),(-17,0,1),(-34,-18,1),(-47,-50)],'steel',.2,gl=streak(-22,-50,34,5))
    plate(A,m,[(-54,-100,1),(-34,-112),(0,-88,1),(34,-112),(54,-100,1),(50,-82,1),(30,-86),(0,-62,1),(-30,-86),(-50,-82,1)],'steel',.2)
    plate(A,m,[(-9,-152,1),(9,-152,1),(12,-100,1),(0,-80,1),(-12,-100,1)],'steel',.3)
    for s in(-1,1): eye(A,m,[(s*41,-78,1),(s*10,-59,1),(s*13,-51,1),(s*38,-61,1)],g)
    plate(A,m,[(-32,-36,1),(-13,-29,1),(0,-34,1),(13,-29,1),(32,-36,1),(27,-13,1),(15,2,1),(-15,2,1),(-27,-13,1)],'mid',.22)
    seam(A,m,[(-17,-13),(0,-19),(17,-13)],3.4);seam(A,m,[(-12,-4),(0,-9),(12,-4)],3)
    for q in(-1,1): seam(A,m,[(q*47,-52),(q*36,-42),(q*32,-36)])
def torso(A,m,br=0.):
    y=-br*5
    plate(A,m,[(-120,-250),(-60,-292),(0,-300),(60,-292),(120,-250),(126,-170),(92,-80),(74,-10,1),(-74,-10,1),(-92,-80),(-126,-170)],'dark',.12)
    for s in(-1,1): plate(A,m,[(s*96,-116,1),(s*62,-98,1),(s*54,-40,1),(s*66,-14,1),(s*80,-34,1),(s*90,-70)],'mid',.2)
    for a,b,w,v in((-108,-76,52,48),(-72,-42,48,45),(-38,-8,45,50)): plate(A,m,[(-w,a,1),(0,a+8,1),(w,a,1),(v,b,1),(0,b+8,1),(-v,b,1)],'steel',.2);seam(A,m,[(0,a+9),(0,b+7)],2)
    for s in(-1,1): plate(A,m,[(s*4,-262+y,1),(s*52,-282+y,1),(s*122,-262+y),(s*146,-200+y),(s*120,-136+y),(s*66,-106+y),(s*4,-114+y,1)],'steel',.17,gl=streak(-86 if s<0 else 66,-236+y,84,9))
    for s in(-1,1): seam(A,m,[(s*30,-272+y),(s*44,-220+y),(s*30,-160+y),(s*34,-114+y)],2.4);bolt(A,m,s*108,-236+y);bolt(A,m,s*98,-150+y)
    plate(A,m,[(0,-272+y,1),(24,-246+y,1),(18,-160+y,1),(0,-134+y,1),(-18,-160+y,1),(-24,-246+y,1)],'mid',.25);seam(A,m,[(0,-250+y),(0,-160+y)],2)
    for s in(-1,1): plate(A,m,[(s*20,-318+y,1),(s*44,-304+y,1),(s*98,-270+y,1),(s*50,-276+y,1),(s*12,-262+y,1)],'mid',.2)
def pelvis(A,m):
    plate(A,m,[(-76,-22,1),(76,-22,1),(92,14),(58,50,1),(24,78,1),(-24,78,1),(-58,50,1),(-92,14)],'dark',.12)
    plate(A,m,[(-78,-24,1),(78,-24,1),(82,4,1),(-82,4,1)],'steel',.2);plate(A,m,[(-22,-28,1),(22,-28,1),(30,8,1),(14,74,1),(-14,74,1),(-30,8,1)],'steel',.22)
    for s in(-1,1): plate(A,m,[(s*36,8,1),(s*88,6,1),(s*92,40,1),(s*56,54,1)],'steel',.2)
def thigh(A,m):
    plate(A,m,[(-42,-6),(-46,120),(-30,236,1),(30,236,1),(44,120),(42,-6)],'dark',.2)
    plate(A,m,[(-44,8,1),(20,2,1),(52,30),(55,110),(36,204,1),(0,214,1),(-28,204,1),(-46,110)],'steel',.22,gl=streak(-8,46,110,7,.12));seam(A,m,[(32,14),(38,110),(24,206)]);seam(A,m,[(-45,70),(-20,84),(37,72)])
def shin(A,m):
    plate(A,m,[(-28,0),(-34,120),(-24,210,1),(24,210,1),(34,120),(28,0)],'dark',.2)
    plate(A,m,[(-30,22,1),(30,22,1),(52,74),(44,140),(30,204,1),(-28,204,1),(-42,140),(-48,74)],'steel',.22);plate(A,m,[(0,26,1),(17,60,1),(12,190,1),(0,202,1),(-12,190,1),(-17,60,1)],'steel',.3,gl=streak(-3,70,70,4,.05))
    plate(A,m,[(-24,-30,1),(0,-40,1),(24,-30,1),(32,4,1),(0,34,1),(-32,4,1)],'steel',.25);bolt(A,m,0,-6,6)
def boot(A,m):
    plate(A,m,[(-28,-12,1),(28,-12,1),(48,24),(58,56,1),(-46,56,1),(-42,24)],'steel',.2);plate(A,m,[(-49,46,1),(61,46,1),(63,62,1),(-51,62,1)],'dark',.2);seam(A,m,[(-32,6),(4,14),(36,6)]);seam(A,m,[(-4,16),(2,46)]);seam(A,m,[(26,14),(34,46)])
def upperarm(A,m): plate(A,m,[(-32,0),(-40,70),(-26,156,1),(26,156,1),(40,70),(34,0)],'dark',.2);plate(A,m,[(-34,30,1),(36,30,1),(44,78),(28,136,1),(-26,136,1),(-42,78)],'steel',.24,gl=streak(-6,46,60,5,.15))
def pauldron(A,m):
    plate(A,m,[(-50,30,1),(-62,-10),(-46,-50),(0,-68),(46,-52),(70,-8),(66,46,1),(30,60,1),(-20,54,1)],'steel',.18,gl=streak(-8,-44,62,8));seam(A,m,[(-56,4),(0,-14),(68,14)]);plate(A,m,[(-22,52,1),(30,58,1),(66,44,1),(60,72,1),(28,84,1),(-18,76,1)],'mid',.2);bolt(A,m,46,-20,5)
def forearm(A,m):
    plate(A,m,[(-26,-16),(-30,20),(30,20),(26,-16)],'dark',.2);plate(A,m,[(-28,4,1),(34,-4,1),(56,34),(52,90),(36,148,1),(-32,148,1),(-46,90),(-46,34)],'steel',.22,gl=streak(-2,36,76,6,.1));plate(A,m,[(-38,132,1),(42,132,1),(42,152,1),(-36,152,1)],'mid',.2);seam(A,m,[(36,2),(38,70),(28,130)])
def fist(A,m):
    plate(A,m,[(-28,0,1),(28,0,1),(40,24),(40,58),(26,78),(-16,80),(-36,62),(-36,22)],'steel',.2)
    seam(A,m,[(-34,36),(0,28),(39,34)]);[seam(A,m,[(x,34),(x-1,76)]) for x in(-14,5,23)];plate(A,m,[(-38,16,1),(-22,12),(-14,40),(-20,62,1),(-38,54)],'mid',.25)
J0=dict(noL=0,x=0,y=0,k=1,lean=0,head=0,hy=0,br=0,g=1.,aL=(14,-8),aR=(-14,8),lL=(9,-4),lR=(-9,4),leg=1.,fk=1.)
def figure(A,j):
    """aL/aR: shoulder and elbow degrees (screen left / right); lL/lR hip and knee; leg shortens the legs for a crouch"""
    j={**J0,**j};R=M(j['x'],j['y'],0,j['k']);T=M(0,0,j['lean'],par=R)
    for s,(h,kn) in((-1,j['lL']),(1,j['lR'])):
        mir=s<0;f=-1 if mir else 1
        H=M(s*50,36,h if mir else h,1,j['leg'],R);loc=M(par=H,mir=mir);K=M(0,226,kn,par=H);F=M(0,214,-(h+kn)*.8,par=K)
        thigh(A,loc);boot(A,M(par=F,mir=mir,ky=1/j['leg']));shin(A,M(par=K,mir=mir))
    pelvis(A,R)
    arms=[]
    for s,(a,e) in((-1,j['aL']),(1,j['aR'])):
        S=M(s*158,-232-j['br']*5,a,par=T);E=M(0,146,e,par=S);W=M(0,146,-e*.3,par=E,k=j['fk']);arms.append((S,E,W,s<0))
    plate(A,T,[(-30,-330,1),(30,-330,1),(44,-270,1),(-44,-270,1)],'dark',.2)
    if j['noL']: arms=[a for a in arms if not a[3]]
    for S,E,W,mi in arms: upperarm(A,M(par=S,mir=mi))
    torso(A,T,j['br'])
    for S,E,W,mi in arms: fist(A,M(par=W,mir=mi));forearm(A,M(par=E,mir=mi));pauldron(A,M(par=S,mir=mi))
    if j['noL']: pauldron(A,M(par=M(-158,-232,30,par=T),mir=True))
    helmet(A,M(0,-318-j['br']*4+j['hy'],j['head'],par=T),j['g'])
HERO=dict(lean=1.5,head=-1.5,hy=3,aL=(27,-20),aR=(-23,14),lL=(15,-9),lR=(-13,8),fk=1.08)
def puffs(A,L):
    # solid rounded dust: (x,y,size)
    for x,y,s in L:
        q=[(-1.1,.05,.5),(-.55,-.25,.62),(.05,-.42,.72),(.62,-.2,.6),(1.1,.08,.46)]
        A.raw(''.join(f'<circle cx="{x+a*s:.0f}" cy="{y+b*s:.0f}" r="{r*s:.0f}" fill="#b7a783"/>' for a,b,r in q)+''.join(f'<circle cx="{x+a*s-s*.07:.0f}" cy="{y+b*s-s*.16:.0f}" r="{r*s*.86:.0f}" fill="#ddd1b0"/>' for a,b,r in q))
def ground(A,x,y,w): A.raw(f'<ellipse cx="{x+w*.25:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{w*.12:.0f}" fill="#274a1c" opacity=".75"/>')
if __name__=='__main__':
    A=Art();ground(A,960,1012,270);figure(A,dict(x=960,y=512,k=.96,**HERO))
    open('mech.html','w').write('<body style="margin:0;overflow:hidden">'+A.svg('<image href="../tex/plate_heat.jpg" x="-300" y="-900" width="2520" height="2315"/>'))
