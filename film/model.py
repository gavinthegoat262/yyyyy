"""Sculpts both fighters (rest pose, Y up, facing +Z, 6 units tall) and writes build/<name>.json/.bin"""
import numpy as np, json, base64
from scipy.spatial import ConvexHull
from skimage.measure import marching_cubes
A=np.array
J={'pelvis':(0,3.0,0),'spine':(0,3.45,0),'chest':(0,4.05,0),'neck':(0,4.9,.02),'head':(0,5.05,.06),'jaw':(0,5.33,.02)}
for s,n in((1,'L'),(-1,'R')):
    J.update({'cap'+n:(s*.98,4.6,0),'sh'+n:(s*.98,4.6,0),'el'+n:(s*1.3,3.72,-.04),'wr'+n:(s*1.48,2.94,.06),'hip'+n:(s*.36,2.92,0),'kn'+n:(s*.48,1.62,.07),'an'+n:(s*.54,.34,-.05),'toe'+n:(s*.58,.1,.35)})
PAR={'pelvis':None,'spine':'pelvis','chest':'spine','neck':'chest','head':'neck','jaw':'head'}
for n in 'LR': PAR.update({'cap'+n:'chest','sh'+n:'chest','el'+n:'sh'+n,'wr'+n:'el'+n,'hip'+n:'pelvis','kn'+n:'hip'+n,'an'+n:'kn'+n,'toe'+n:'an'+n})
NAMES=list(J); BI={n:i for i,n in enumerate(NAMES)}
PAL={'rock':0,'tooth':1,'pit':2,'eyeY':3,'eyeYc':4,'steel':5,'eyeB':6,'black':7,'nut':8,'dark':9}
# ---------- sdf
def ell(p,c,r):
    q=(p-A(c))/A(r); k0=np.linalg.norm(q,axis=-1); k1=np.linalg.norm(q/A(r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(p,a,b,r1,r2):
    a,b=A(a,float),A(b,float); ba=b-a; t=np.clip(((p-a)@ba)/(ba@ba),0,1); return np.linalg.norm(p-(a+t[...,None]*ba),axis=-1)-(r1+(r2-r1)*t)
def box(p,c,h,r=.05):
    q=np.abs(p-A(c))-A(h)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def ss(a,b,k): return -su(-a,b,k)
def mesh(f,lo,hi,res):
    lo,hi=A(lo,float),A(hi,float); n=np.ceil((hi-lo)/res).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*res for i in range(3)]; out=np.empty(n,np.float32)
    for i in range(0,n[0],16):
        P=np.stack(np.meshgrid(ax[0][i:i+16],ax[1],ax[2],indexing='ij'),-1); out[i:i+16]=f(P)
    v,t,_,_=marching_cubes(out,0,spacing=(res,)*3); v=v+lo; e=.012
    N=np.stack([f(v+d)-f(v-d) for d in np.eye(3)*e],-1); N/=np.linalg.norm(N,axis=1,keepdims=True)
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (fn*N[t[:,0]]).sum()<0: t=t[:,::-1]
    return v,N,t
def solid(pts,k):
    p=A(pts,float);h=ConvexHull(p,qhull_options='QJ');eq=h.equations;keep=[]
    for e in eq:
        if not any(e[:3]@g[:3]>.985 and abs(e[3]-g[3])<.03 for g in keep): keep.append(e)
    E=A(keep)
    def f(q):
        d=q@E[:,:3].T+E[:,3];m=d.max(-1);return m+k*np.log(np.exp((d-m[...,None])/k).sum(-1))-k*.5
    return f
class Model:
    def __init__(s): s.V=[];s.N=[];s.T=[];s.B=[];s.W=[];s.M=[];s.n=0;s.nid=1;s.hf=[]
    def id(s): s.nid+=1; return s.nid
    def add(s,v,n,t,bone,pal,id_,flat=0,wt=None):
        k=len(v); s.V.append(v);s.N.append(n);s.T.append(t+s.n);s.n+=k
        if wt is None: b=np.zeros((k,4),int);b[:,0]=BI[bone];w=np.zeros((k,4));w[:,0]=1
        else: b,w=wt
        s.B.append(b);s.W.append(w);s.M.append(np.tile([PAL[pal],id_,flat],(k,1)))
    def hull(s,pts,bone,pal,id_=None):
        p=A(pts,float)
        if pal in('rock','steel'):
            sz=(p.max(0)-p.min(0)).max();f=solid(p,sz*(.013 if pal=='rock' else .010));s.sdf(f,p.min(0)-.05,p.max(0)+.05,max(.011,sz/46),bone,pal,id_,None,1 if pal=='rock' else 0)
            if bone in('head','jaw'): s.hf.append(f)
            return
        h=ConvexHull(p,qhull_options='QJ'); c=p.mean(0); v=[];n=[]
        for tri in h.simplices:
            a,b,d=p[tri];m=np.cross(b-a,d-a);l=np.linalg.norm(m)
            if l<1e-9: continue
            m/=l
            if m@(a-c)<0: b,d=d,b;m=-m
            v+=[a,b,d];n+=[m]*3
        v=A(v);s.add(v,A(n),np.arange(len(v)).reshape(-1,3),bone,pal,id_ or s.id(),1)
    def sym(s,pts,bone,pal,id_=None):
        i=id_ or s.id()
        for q in(1,-1): s.hull(A(pts,float)*A([q,1,1]),bone,pal,i)
    def decal(s,poly,zf,bone,pal,id_,eps,jawbelow=None):
        """flat polygon (u,y) laid on the angled face planes; mirrored"""
        for q in(1,-1):
            p=A([[q*u,y,0] for u,y in poly]);c=p.mean(0);tr=[]
            for i in range(len(p)):
                a,b=p[i],p[(i+1)%len(p)];t=(c,a,b) if np.cross(a-c,b-c)[2]>0 else (c,b,a);L=[t]
                for _ in range(3): L=[w for (x,y,z) in L for w in((x,(x+y)/2,(x+z)/2),((x+y)/2,y,(y+z)/2),((x+z)/2,(y+z)/2,z),((x+y)/2,(y+z)/2,(x+z)/2))]
                tr+=[v for t in L for v in t]
            v=A(tr);v[:,2]=1.2
            for _ in range(60): v[:,2]-=np.clip(np.min([f(v) for f in s.hf],0),-.02,.2)*.8
            fb=A([zf(abs(x),y) for x,y,_ in v]);v[:,2]=np.maximum(v[:,2],fb-.10)+eps*.8+.003
            n=np.tile([q*.5,0,.86],(len(v),1));wt=None
            if jawbelow is not None: bi=np.zeros((len(v),4),int);bi[:,0]=np.where(v[:,1]<jawbelow,BI['jaw'],BI['head']);wt=(bi,np.tile([1.,0,0,0],(len(v),1)))
            s.add(v,n,np.arange(len(v)).reshape(-1,3),bone,pal,id_,2,wt)
    def sdf(s,f,lo,hi,res,bone,pal,id_=None,skin=None,flat=0):
        v,n,t=mesh(f,lo,hi,res); s.add(v,n,t,bone,pal,id_ or s.id(),flat,skin(v) if skin else None)
    def save(s,name):
        V,N,T,B,W,M=[np.concatenate(x) for x in(s.V,s.N,s.T,s.B,s.W,s.M)]
        arr={'position':V.astype('<f4'),'normal':N.astype('<f4'),'index':T.astype('<u4'),'skinIndex':B.astype('<u2'),'skinWeight':W.astype('<f4'),'aMat':M.astype('<f4')}
        off=0;H={'joints':[[n,PAR[n],J[n]] for n in NAMES],'arrays':{}}
        with open(f'build/{name}.bin','wb') as f:
            for k,a in arr.items():
                d=a.tobytes();d+=b'\0'*(-len(d)%4);H['arrays'][k]=[off,int(a.size)];f.write(d);off+=len(d)
        json.dump(H,open(f'build/{name}.json','w'));print(name,len(V),'verts',len(T),'tris')
H0=A(J['head'])
HO=lambda:A([0,H0[1]-.02,H0[2]])
def ax(f): return lambda p:f(np.concatenate([np.abs(p[...,:1]),p[...,1:]],-1))
def union(fs,k):
    def f(p):
        d=fs[0](p)
        for g in fs[1:]: d=su(d,g(p),k)
        return d
    return f
def band(secs,k=.012,j=.02):
    # one continuous ridge: secs = (x, ylow, yhigh, zback, zfront[, lean of top edge])
    q=[[(x,a,zb),(x,b,zb),(x,a,zf),(x,(a*.45+b*.55),zf+.006),(x+.004,b,zf-l)] for x,a,b,zb,zf,l in secs]
    return ax(union([solid(q[i]+q[i+1],k) for i in range(len(q)-1)],j))
def both(pts): return [(q*x,y,z) for q in(1,-1) for x,y,z in pts]
def hsdf(m,f,pal,bone='head',id_=None,lo=(-.62,-.25,-.55),hi=(.62,1.2,.75),res=.0125,skin=None,flat=0):
    m.sdf(lambda p:f(p-HO()),A(lo)+HO(),A(hi)+HO(),res,bone,pal,id_,skin,flat)
def jawskin(y0,y1):
    def sk(v):
        w=np.clip((v[:,1]-H0[1]+.02-y0)/(y1-y0),0,1);b=np.zeros((len(v),4),int);b[:,0]=BI['head'];b[:,1]=BI['jaw'];return b,np.stack([w,1-w,0*w,0*w],1)
    return sk
def tooth(m,th,base,tip,w,rx,rz,z0,bone,id_,lean=0):
    # curved-row fang standing on the arc (rx,rz)
    P=lambda t,r:(np.sin(t)*(rx+r),z0+np.cos(t)*(rz+r)); v=[]
    for t,r in((th-w,0),(th+w,0),(th,.035)): x,z=P(t,r);v.append((x,base,z))
    x,z=P(th+lean,.008);v+=[(x,tip,z),(x*.99,base+(tip-base)*.55,z+.012)]
    m.hull(hd(v),bone,'tooth',id_)
def hd(pts): return [(x,y+H0[1]-.02,z+H0[2]) for x,y,z in pts]
# ================= MAGMA
def magma_body(dmg):
    def f(p):
        q=p.copy(); q[...,0]=np.abs(q[...,0]); E=lambda c,r:ell(q,c,r)
        d=E((0,4.3,-.04),(1.08,.74,.66)); d=su(d,E((.62,4.02,-.1),(.54,.82,.5)),.2)
        d=su(d,E((0,3.5,0),(.92,.84,.57)),.22); d=su(d,E((0,3.0,-.01),(.74,.4,.5)),.18)
        d=su(d,cone(q,(.1,5.08,-.1),(.95,4.82,-.08),.3,.32),.16); d=su(d,cone(q,(0,4.7,0),(0,5.25,.06),.36,.32),.1)
        d=su(d,E((.47,4.42,.40),(.52,.37,.29)),.05)
        for y in(3.82,3.55,3.27): d=su(d,E((.19,y,.49),(.19,.135,.11)),.035)
        arm=E((1.14,4.56,0),(.54,.58,.55)); arm=su(arm,cone(q,(1.08,4.5,0),J['elL'],.40,.33),.08)
        arm=su(arm,E((1.24,4.1,.15),(.31,.37,.29)),.05); arm=su(arm,E((1.24,4.08,-.19),(.31,.4,.29)),.05)
        arm=su(arm,cone(q,J['elL'],J['wrL'],.35,.31),.05); arm=su(arm,E((1.40,3.46,.02),(.44,.46,.43)),.08)
        d=su(d,arm,.035)
        leg=cone(q,(.42,2.86,0),J['knL'],.5,.36); leg=su(leg,E((.51,2.35,.14),(.44,.6,.4)),.07); leg=su(leg,cone(q,J['knL'],J['anL'],.35,.31),.05)
        leg=su(leg,E((.52,1.18,-.13),(.38,.46,.37)),.07); leg=su(leg,E((.48,1.66,.24),(.17,.19,.13)),.04)
        d=su(d,leg,.05)
        if dmg:
            for c,r in(((-1.3,4.84,.35),.25),((-1.05,5.02,.25),.2),((.62,4.0,.58),.22),((1.42,3.4,.40),.18),((-.55,2.4,.50),.2),((.1,3.35,.6),.17)):
                a=np.sin(p[...,0]*31+c[0]*9)*.02+np.sin(p[...,1]*27)*.02
                d=np.maximum(d,-(np.abs(p-A(c)).sum(-1)*.62-r+a))
        return d
    return f
SEG=[('pelvis','spine',.42),('spine','chest',.42),('chest','neck',.5),('neck','head',.2)]
for n in 'LR': SEG+=[('sh'+n,'el'+n,.25),('el'+n,'wr'+n,.2),('hip'+n,'kn'+n,.32),('kn'+n,'an'+n,.2),('an'+n,'toe'+n,.15)]
def skin(v):
    D=[]
    for a,b,r in SEG:
        pa,pb=A(J[a]),A(J[b]); d=cone(v,pa,pb,r,r); s=1 if a[-1]=='L' else -1
        if a[:2] in('hi','kn','an'): d=d+np.where(v[:,1]>3.0,(v[:,1]-3.0)*2,0)+np.where(v[:,0]*s<0,2,0)
        elif a[:2] in('sh','el'): d=d+np.where(np.abs(v[:,0])<.86,(.86-np.abs(v[:,0]))*3,0)+np.where(v[:,0]*s<0,3,0)
        else: d=d+np.where(np.abs(v[:,0])>1.12,(np.abs(v[:,0])-1.12)*4,0)+np.where(v[:,1]<2.75,(2.75-v[:,1])*2,0)
        D.append(np.maximum(d,-.1)+.1)
    D=np.stack(D,1); D-=D.min(1,keepdims=True); w=np.exp(-(D/.075)); o=np.argsort(-w,1)[:,:4]; W=np.take_along_axis(w,o,1); W/=W.sum(1,keepdims=True)
    bi=A([BI[a] for a,_,_ in SEG]); return bi[o],W
def fist(m,n,pal,k=1.0,knuck=True):
    s=1 if n=='L' else -1; w=A(J['wr'+n]); d=w-A(J['el'+n]); d/=np.linalg.norm(d); z=A([0,0,1.]); z-=d*(z@d); z/=np.linalg.norm(z); x=np.cross(d,z)*-s; x*= 1 if x[0]*s>0 else -1
    B='wr'+n;R=np.stack([x,d,z]);L=lambda p:((p-w)@R.T)/k;c0=w+R.T@A([0,.18,0])*k;h=.52*k
    def add(f,res=.021): m.sdf(lambda p:f(L(p))*k,c0-h,c0+h,res*k,B,pal)
    add(lambda q:su(su(box(q,(.02,.17,-.01),(.115,.20,.195),.085),cone(q,(0,-.16,0),(.02,.08,0),.15,.17),.08),box(q,(.10,.33,-.01),(.05,.06,.19),.05),.04))
    for i in range(4):
        c=-.165+i*.108;l=(0,.02,.03,.012)[i];rr=.060
        add(lambda q,c=c,l=l:su(cone(q,(.115,.36+l,c),(-.085,.43+l,c),rr+.006,rr),cone(q,(-.115,.41+l,c),(-.165,.22,c),rr,rr-.006),.03))
    add(lambda q:su(su(cone(q,(.05,.02,.13),(.06,.17,.235),.075,.07),cone(q,(.06,.17,.235),(-.06,.31,.255),.066,.062),.03),cone(q,(-.06,.31,.255),(-.185,.31,.12),.060,.052),.03))
def magma(dmg):
    m=Model(); m.sdf(magma_body(dmg),(-2.15,.05,-1.0),(2.15,5.45,1.1),.026,None,'rock',2,skin)
    for n in 'LR':
        s=1 if n=='L' else -1; fist(m,n,'rock',1.75)
        a=A(J['an'+n]); S=lambda q:[(a[0]+s*x,y,a[2]+z) for x,y,z in q]
        def foot(p):
            d=solid(S([(-.27,.52,-.24),(.27,.52,-.24),(-.26,.50,.14),(.26,.50,.14),(-.36,0,-.42),(.36,0,-.42),(-.40,0,.42),(.42,0,.42),(-.34,.30,.40),(.36,.30,.38)]),.012)(p)
            for x0,x1,zt in((-.40,-.15,.72),(-.14,.13,.86),(.14,.42,.74)): d=np.minimum(d,solid(S([(x0,0,.2),(x1,0,.2),(x0+.01,.30,.2),(x1-.01,.30,.2),(x0+.02,.24,zt-.14),(x1-.02,.24,zt-.14),(x0+.03,0,zt),(x1-.03,0,zt)]),.010)(p))
            return d
        m.sdf(foot,(a[0]-.62,-.04,a[2]-.6),(a[0]+.62,.72,a[2]+1.0),.019,'an'+n,'rock',None,None,1)
        slabs=[('chest',(.68,5.14,-.12),(.27,.19,.3)),('cap'+n,(1.32,5.02,-.02),(.42,.28,.46)),('el'+n,(1.74,3.66,-.12),(.17,.27,.23)),('kn'+n,(.48,1.74,.36),(.22,.2,.12))]
        slabs+=[('chest',(.46,4.66,-.62),(.36,.28,.18)),('chest',(.55,4.02,-.6),(.3,.25,.14)),('spine',(.34,3.42,-.52),(.24,.22,.14)),('kn'+n,(.54,1.14,-.40),(.22,.34,.13)),('hip'+n,(.88,2.5,.02),(.16,.34,.27)),('kn'+n,(.52,1.02,.30),(.25,.42,.13)),('hip'+n,(.56,2.40,.44),(.24,.34,.10))]
        rs=np.random.RandomState(7)
        for i,(b,c,r) in enumerate(slabs):
            u=A([(-1,-.3,-.8),(-1,-.2,.8),(1,-.5,-.8),(1,-.5,.8),(-.7,.6,-.7),(-.6,.7,.7),(.1,1,-.5),(.2,1,.4),(.9,.4,-.6),(.95,.3,.6),(0,-1,.4),(.2,-.9,-.5),(0,.1,1.05),(0,0,-1.05)])
            u=u+rs.uniform(-.12,.12,u.shape)
            if dmg and s<0 and i==1: continue
            m.hull([(s*(c[0]+x*r[0]),c[1]+y*r[1],c[2]+z*r[2]) for x,y,z in u],b,'rock')
    # head: chiselled skull, one heavy V brow, wedge nose, real fangs, slab jaw
    hid=m.id()
    cr0=solid(both([(.0,1.0,-.02),(.09,1.0,.06),(.19,.93,-.20),(.29,.84,.17),(.31,.80,-.22),(.340,.66,.24),(.35,.60,-.08),(.24,.70,-.38),(.2,.36,-.38),(.31,.30,-.15),(.13,.84,.36),(.18,.66,.44),(0,.64,.48)]),.006)
    c1=solid([(-.20,.90,.24),(.02,.93,.26),(.05,1.075,.05),(-.15,1.055,.02),(-.26,.93,-.02),(-.12,.98,-.24),(.03,.98,-.2)],.006); c2=solid([(.06,.90,.20),(.24,.86,.14),(.27,.92,-.06),(.10,1.035,-.04),(.08,1.0,-.26),(.25,.86,-.26)],.006); c3=solid([(-.1,.80,-.34),(.12,.80,-.34),(.1,.98,-.22),(-.1,1.0,-.2),(.0,.86,-.46)],.006)
    cran=lambda p:np.minimum(np.minimum(cr0(p),c1(p)),np.minimum(c2(p),c3(p)))
    mid=solid(both([(0,.62,.44),(.18,.6,.40),(.32,.6,.2),(.345,.42,.16),(.32,.10,.10),(.0,.18,.45),(.14,.18,.42),(.27,.14,.27),(.30,.35,-.1),(.2,.1,-.1)]),.012)
    chk=ax(solid([(.11,.33,.455),(.2,.405,.44),(.335,.47,.25),(.375,.46,.05),(.345,.30,.2),(.20,.26,.42),(.3,.4,0),(.2,.33,.3)],.010))
    lip=lambda x:.285-.05*np.clip(x/.12,0,1)**2-.62*np.clip(x-.12,0,1)
    def face(p):
        x=np.abs(p[...,0]); d=su(su(cran(p),mid(p),.02),chk(p),.02)
        d=ss(d,ell(np.concatenate([x[...,None],p[...,1:]],-1),(.17,.455,.50),(.155,.085,.13)),.02)
        return ss(d,np.maximum((p[...,1]-lip(x))*.85,.02-p[...,2]),.012)
    hsdf(m,face,'rock','head',hid,res=.0105,flat=1); m.hf=[lambda p:face(p-HO())]
    hsdf(m,band([(0,.485,.60,.34,.575,.05),(.10,.515,.655,.34,.56,.06),(.23,.565,.735,.22,.495,.06),(.345,.615,.765,.04,.350,.05),(.415,.725,.845,-.08,.18,.03)],.007,.012),'rock',res=.008,flat=1)
    hsdf(m,solid(both([(.03,.53,.47),(.045,.50,.52),(.095,.335,.43),(.06,.295,.46),(.0,.295,.50),(.028,.345,.60),(.022,.47,.56)]),.007),'rock',res=.010)
    hf=lambda u,y:.0; Y=H0[1]-.02; dc=lambda pts,pal,i,e,j=None:m.decal([(u,y+Y) for u,y in pts],lambda u,y:-9,'head',pal,i,e,j)
    dc([(.315,.60),(.18,.585),(.04,.52),(.03,.45),(.075,.385),(.18,.362),(.265,.40),(.300,.47)],'pit',hid,.002)
    dc([(.300,.545),(.17,.515),(.068,.450),(.115,.405),(.225,.420)],'eyeY',hid,.010); dc([(.245,.508),(.165,.486),(.105,.448),(.135,.425),(.205,.436)],'eyeYc',hid,.016)
    # mouth cavity stretches between skull and jaw
    hsdf(m,solid(both([(0,.36,.36),(.15,.34,.33),(.27,.27,.16),(0,-.02,.33),(.15,-.02,.30),(.27,.05,.14),(.2,.1,-.05)]),.01),'pit','head',m.id(),skin=jawskin(.06,.24))
    ti=m.id()
    for th,w,h in((.0,.11,.09),(.25,.125,.11),(.53,.14,.165),(.83,.125,.115),(1.10,.11,.085)):
        for q in((1,) if th==0 else (1,-1)):
            x=abs(np.sin(th)*.29); b0=lip(x)+.02; tooth(m,q*th,b0,b0-.02-h,w,.275,.335,.10,'head',ti)
    for th,w,h in((.12,.10,.065),(.38,.12,.115),(.68,.105,.075),(.96,.09,.06)):
        for q in(1,-1): x=abs(np.sin(th)*.27); b0=.075-.10*x; tooth(m,q*th,b0-.02,b0+h,w,.255,.310,.10,'jaw',ti)
    jw=solid(both([(.0,-.145,.40),(.13,-.15,.37),(.17,-.02,.455),(.0,.0,.485),(.0,.082,.465),(.15,.068,.425),(.29,.045,.235),(.345,.17,.03),(.36,.30,-.03),(.33,.28,-.14),(.30,.02,-.10),(.29,-.09,.14),(.2,-.12,-.05)]),.010)
    hollow=lambda p:ell(p,(0,.17,.10),(.262,.16,.315))
    hsdf(m,lambda p:ss(jw(p),hollow(p),.012),'rock','jaw',res=.0115,flat=1)
    hsdf(m,solid(both([(0,.055,.445),(.13,.045,.40),(.25,.03,.22),(.28,.10,.0),(0,-.06,.36),(.2,-.05,.05)]),.008),'pit','jaw')
    m.save('magma_d' if dmg else 'magma')
# ================= METAL
def metal(dmg):
    m=Model(); S='steel'
    dents=[((-.42,4.45,.62),.24),((.5,4.1,.6),.2),((.0,3.5,.55),.2),((-1.15,4.6,.42),.2),((1.45,3.3,.3),.16),((-.5,2.3,.48),.18)]
    D=(lambda p,d:d) if not dmg else None
    def dent(p,d):
        if not dmg: 
            c,r=dents[0]; return ss(d,np.linalg.norm(p-A(c),axis=-1)-.17,.03)
        for c,r in dents: d=ss(d,np.linalg.norm(p-A(c),axis=-1)-r,.05)
        return d
    def torso(p):
        q=p.copy();q[...,0]=np.abs(q[...,0]); d=ell(q,(0,4.38,-.02),(1.08,.74,.60)); d=su(d,box(q,(0,4.34,0),(.88,.52,.44),.2),.16)
        d=su(d,ell(q,(.44,4.46,.34),(.50,.40,.30)),.05)
        return dent(p,su(d,cone(q,(0,4.82,-.04),(.78,4.86,-.06),.30,.22),.12))
    m.sdf(torso,(-1.25,3.45,-.8),(1.25,5.25,.85),.026,'chest',S)
    def ab(p):
        q=p.copy();q[...,0]=np.abs(q[...,0]);d=su(ell(p,(0,3.55,0),(.74,.66,.48)),box(p,(0,3.4,0),(.62,.42,.38),.2),.15)
        for y in(3.74,3.47,3.2): d=su(d,box(q,(.22,y,.40),(.20,.115,.08),.05),.02)
        return dent(p,d)
    m.sdf(ab,(-.9,2.85,-.6),(.9,4.25,.65),.022,'spine',S)
    m.sdf(lambda p:su(su(ell(p,(0,2.98,0),(.74,.36,.48)),box(p,(0,2.80,.08),(.22,.34,.40),.08),.06),box(p,(0,3.02,0),(.70,.10,.46),.05),.02),(-.9,2.3,-.6),(.9,3.45,.65),.024,'pelvis',S)
    m.sdf(lambda p:cone(p,(0,4.8,0),(0,5.2,.05),.38,.34),(-.5,4.4,-.5),(.5,5.6,.55),.028,'neck',S)
    m.hull([(x*.13*.9,4.42+y*.13,z) for z in(.55,.685) for x,y in[(np.cos(i*np.pi/3+.5236),np.sin(i*np.pi/3+.5236)) for i in range(6)]],'chest',S)
    m.hull([(x*.08*.9,4.42+y*.08,z) for z in(.55,.70) for x,y in[(np.cos(i*np.pi/3+.5236),np.sin(i*np.pi/3+.5236)) for i in range(6)]],'chest','nut')
    i=m.nid; m.hull([(x*.045*.9,4.42+y*.045,z) for z in(.55,.71) for x,y in[(np.cos(i*np.pi/3+.5236),np.sin(i*np.pi/3+.5236)) for i in range(6)]],'chest','eyeB',i)
    for n in 'LR':
        s=1 if n=='L' else -1; X=lambda c:(s*c[0],c[1],c[2]); el,wr,kn,an,hip=[A(J[k+n]) for k in('el','wr','kn','an','hip')]; sh=A(J['sh'+n])
        def cap(p):
            d=ell(p,X((1.20,4.60,0)),(.56,.60,.58)); return np.maximum(dent(p,d),-(p[...,1]-4.24)+.10*(p[...,0]*s-1.2))
        m.sdf(cap,(min(s*.5,s*1.95),4.0,-.75),(max(s*.5,s*1.95),5.4,.75),.024,'cap'+n,S)
        m.sdf(lambda p:np.maximum(np.maximum(ell(p,X((1.20,4.50,0)),(.60,.62,.62)),p[...,1]-4.36+.10*(p[...,0]*s-1.2)),-(p[...,1]-4.10)+.10*(p[...,0]*s-1.2)),(min(s*.5,s*2),3.9,-.75),(max(s*.5,s*2),4.6,.75),.024,'cap'+n,S)
        m.sdf(lambda p:su(cone(p,sh,el,.36,.31),ell(p,X((1.20,4.08,.07)),(.37,.42,.36)),.06),A((min(s*.6,s*1.8),3.3,-.5)),A((max(s*.6,s*1.8),4.9,.55)),.026,'sh'+n,S)
        ax0=(wr-el)/np.linalg.norm(wr-el)
        def ga(p,el=el,wr=wr):
            h=(p-el)@ax0;rad=np.linalg.norm(p-el-h[...,None]*ax0,axis=-1); return dent(p,np.maximum(rad-(.37+.17*np.sin(np.clip(h/.8,0,1)*1.9)),np.maximum(-h-.10,h-.80)))
        m.sdf(ga,A((min(s*.8,s*2.2),2.5,-.7)),A((max(s*.8,s*2.2),4.1,.75)),.024,'el'+n,S)
        m.sdf(lambda p:np.maximum(np.linalg.norm(p-el-((p-el)@ax0)[...,None]*ax0,axis=-1)-.585,np.abs((p-el)@ax0-.66)-.085),A((min(s*.8,s*2.3),2.5,-.8)),A((max(s*.8,s*2.3),4.1,.85)),.022,'el'+n,S)
        m.hull([tuple(el+A([s*x,y,z])) for x,y,z in((.12,.24,-.2),(.12,.24,.2),(.40,.12,-.22),(.40,.12,.22),(.44,-.16,-.18),(.44,-.16,.18),(.30,-.26,-.2),(.30,-.26,.2))],'el'+n,S); fist(m,n,S,1.62)
        m.sdf(lambda p:dent(p,su(cone(p,A(hip)+(0,-.05,0),kn,.44,.34),ell(p,X((.50,2.35,.10)),(.43,.60,.41)),.06)),(min(-s*.1,s*1.15),1.3,-.6),(max(-s*.1,s*1.15),3.4,.7),.026,'hip'+n,S)
        def shin(p,kn=kn,an=an): return np.maximum(np.maximum(su(cone(p,kn,an,.33,.38),ell(p,X((.53,1.02,-.06)),(.42,.56,.43)),.08),p[...,1]-1.52),-p[...,1]+.22)
        m.sdf(shin,(min(s*.0,s*1.1),.02,-.65),(max(s*.0,s*1.1),1.7,.6),.024,'kn'+n,S)
        m.hull([(kn[0]+s*x,1.62+y,kn[2]+z) for q in(1,-1) for x,y,z in((q*.12,.32,.22),(q*.25,.18,.18),(q*.27,-.12,.18),(q*.13,-.36,.30),(q*.10,.10,.46),(q*.10,-.14,.47),(q*.24,.0,-.05))],'kn'+n,S)
        a=an; m.hull([(a[0]+s*x*1.35,y*1.25,a[2]+z*1.2) for x,y,z in((-.24,.36,-.22),(.24,.36,-.22),(-.22,.36,.2),(.22,.36,.2),(-.27,0,-.34),(.27,0,-.34),(-.29,0,.55),(.29,0,.55),(-.26,.2,.48),(.26,.2,.48),(-.18,0,.70),(.18,0,.70),(-.16,.14,.67),(.16,.14,.67))],'an'+n,S)
    # head: helmet skull, one sharp swept V brow, sunk eyes, steel jaw plate
    hid=m.id()
    fp=solid(both([(0,.62,.44),(.18,.62,.40),(.33,.62,.22),(.345,.40,.20),(0,.14,.46),(.15,.14,.42),(.29,.18,.27),(.33,.2,-.1),(.35,.6,-.1)]),.010)
    chk=ax(solid([(.10,.33,.455),(.2,.385,.42),(.345,.44,.24),(.36,.42,.06),(.33,.28,.2),(.18,.27,.415),(.2,.33,.3)],.008))
    def skull(q):
        x=np.abs(q[...,:1]);d=ell(q,(0,.66,-.02),(.355,.36,.42)); d=su(d,box(q,(0,.45,-.08),(.33,.26,.28),.12),.1); d=su(su(d,fp(q),.02),chk(q),.02)
        return ss(d,ell(np.concatenate([x,q[...,1:]],-1),(.18,.47,.50),(.155,.08,.12)),.02)
    hsdf(m,skull,S,'head',hid); m.hf=[lambda p:skull(p-HO())]
    Y=H0[1]-.02; dc=lambda pts,pal,i,e:m.decal([(u,y+Y) for u,y in pts],lambda u,y:-9,'head',pal,i,e)
    dc([(.318,.60),(.18,.585),(.03,.52),(.03,.44),(.09,.385),(.20,.375),(.29,.43)],'dark',hid,.002);dc([(.315,.580),(.17,.555),(.045,.485),(.042,.45),(.095,.405),(.215,.41),(.30,.47)],'black',hid,.006)
    dc([(.290,.545),(.17,.520),(.066,.458),(.110,.424),(.215,.432)],'eyeB',hid,.012)
    hsdf(m,solid(both([(.03,.52,.46),(.045,.50,.50),(.085,.35,.42),(.05,.30,.45),(0,.30,.47),(.02,.345,.565),(.018,.48,.53)]),.006),S,res=.010)
    hsdf(m,band([(0,.455,.565,.36,.56,.04),(.10,.50,.62,.34,.545,.05),(.22,.565,.70,.22,.475,.05),(.345,.66,.80,.06,.345,.05),(.43,.80,.92,.0,.20,.03),(.50,.985,1.0,-.02,.03,.0)],.012,.02),S,res=.008)
    m.hull(hd([(q*x,y,z) for q in(1,-1) for x,y,z in((0,.228,.468),(.17,.222,.424),(.345,.25,.2),(.365,.43,.0),(0,.1,.46),(.17,.1,.42),(.34,.15,.19),(.35,.3,-.02))]),'head','black')
    jb='jaw'
    m.hull(hd([(q*x,y,z) for q in(1,-1) for x,y,z in((0,.195,.54),(.17,.19,.5),(.36,.225,.24),(.385,.44,.03),(.375,.4,-.09),(.37,.14,-.06),(.33,.03,.16),(.17,-.05,.41),(0,-.05,.45),(.19,.06,.49),(0,.06,.53))]),jb,S)
    ji=m.nid
    for x in(-.075,0,.075): m.hull(hd([(x+a,.125+b,z) for a in(-.017,.017) for b in(-.034,.034) for z in(.5,.538)]),jb,'black',ji)
    for q in(1,-1): m.hull(hd([(q*x,.42+.065*np.sin(t),.0+.065*np.cos(t)) for x in(.35,.42) for t in np.arange(10)*.6283]),jb,S)
    m.save('metal_d' if dmg else 'metal')
if __name__=='__main__':
    import sys; from multiprocessing import Process
    ps=[Process(target=f,args=(d,)) for f in(magma,metal) for d in(0,1)]; [p.start() for p in ps]; [p.join() for p in ps]
