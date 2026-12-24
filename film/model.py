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
            sz=(p.max(0)-p.min(0)).max();f=solid(p,sz*(.035 if pal=='rock' else .02));s.sdf(f,p.min(0)-.05,p.max(0)+.05,max(.011,sz/46),bone,pal,id_)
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
    def sdf(s,f,lo,hi,res,bone,pal,id_=None,skin=None):
        v,n,t=mesh(f,lo,hi,res); s.add(v,n,t,bone,pal,id_ or s.id(),0,skin(v) if skin else None)
    def save(s,name):
        V,N,T,B,W,M=[np.concatenate(x) for x in(s.V,s.N,s.T,s.B,s.W,s.M)]
        arr={'position':V.astype('<f4'),'normal':N.astype('<f4'),'index':T.astype('<u4'),'skinIndex':B.astype('<u2'),'skinWeight':W.astype('<f4'),'aMat':M.astype('<f4')}
        off=0;H={'joints':[[n,PAR[n],J[n]] for n in NAMES],'arrays':{}}
        with open(f'build/{name}.bin','wb') as f:
            for k,a in arr.items():
                d=a.tobytes();d+=b'\0'*(-len(d)%4);H['arrays'][k]=[off,int(a.size)];f.write(d);off+=len(d)
        json.dump(H,open(f'build/{name}.json','w'));print(name,len(V),'verts',len(T),'tris')
H0=A(J['head'])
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
        S0=S;S=lambda q:S0([(x*1.3,y*1.15,z*1.2) for x,y,z in q]);m.hull(S([(-.19,.4,-.16),(.19,.4,-.16),(-.2,.42,.14),(.2,.42,.14),(-.24,0,-.3),(.24,0,-.3),(-.27,0,.62),(.3,0,.6),(-.25,.17,.62),(.27,.17,.58),(-.15,.0,.72),(.12,0,.73),(-.12,.14,.7),(.1,.14,.7)]),'an'+n,'rock')
        slabs=[('chest',(.68,5.14,-.12),(.27,.19,.3)),('cap'+n,(1.32,5.02,-.02),(.42,.28,.46)),('el'+n,(1.74,3.66,-.12),(.17,.27,.23)),('kn'+n,(.48,1.74,.36),(.22,.2,.12))]
        slabs+=[('chest',(.46,4.66,-.62),(.36,.28,.18)),('chest',(.55,4.02,-.6),(.3,.25,.14)),('spine',(.34,3.42,-.52),(.24,.22,.14)),('kn'+n,(.54,1.2,-.5),(.2,.3,.11)),('hip'+n,(.88,2.5,.02),(.14,.3,.24))]
        rs=np.random.RandomState(7)
        for i,(b,c,r) in enumerate(slabs):
            u=A([(-1,-.3,-.8),(-1,-.2,.8),(1,-.5,-.8),(1,-.5,.8),(-.7,.6,-.7),(-.6,.7,.7),(.1,1,-.5),(.2,1,.4),(.9,.4,-.6),(.95,.3,.6),(0,-1,.4),(.2,-.9,-.5),(0,.1,1.05),(0,0,-1.05)])
            u=u+rs.uniform(-.12,.12,u.shape)
            if dmg and s<0 and i==1: continue
            m.hull([(s*(c[0]+x*r[0]),c[1]+y*r[1],c[2]+z*r[2]) for x,y,z in u],b,'rock')
    # head
    zf=lambda u,y:.43-.6*u+min(0,(y-.12)*.35)
    F=1; hid=m.id()
    sk=[(0,.475,.51),(.045,.50,.50),(.19,.565,.455),(.34,.635,.285),(.355,.64,.05),(0,.66,.47),(.17,.73,.40),(.33,.77,.20),(.31,.90,.02),(.17,1.02,.08),(.05,.98,.27),(.2,.93,.22),(.20,1.03,-.16),(.31,.88,-.24),(.31,.66,-.36),(.14,.92,-.38),(.30,.45,-.30),(.18,.32,-.34),(.34,.5,-.02)]
    m.hull(hd([(q*x,y,z) for q in(1,-1) for x,y,z in sk]),'head','rock',hid)
    m.sym(hd([(.20,.585,.445),(.35,.62,.27),(.37,.63,.02),(.20,.70,.40),(.34,.76,.20),(.415,.755,.06),(.405,.70,.16),(.37,.76,-.10),(.40,.79,-.02)]),'head','rock')
    pass
    fc=[(0,.62),(.33,.62),(.34,.4),(0,.1),(.24,.12),(.3,.24)]
    m.hull(hd([(q*x,y,zf(x,y)) for q in(1,-1) for x,y in fc]+[(q*x,y,z) for q in(1,-1) for x,y,z in((.3,.2,-.05),(.34,.45,-.1),(.3,.6,-.1),(.2,.1,-.1))]),'head','rock',hid)
    m.hull(hd([(q*x,y,z) for q in(1,-1) for x,y,z in((.12,-.03,.33),(.15,.09,.41),(.27,.1,.23),(.23,-.01,.16),(.3,.22,.02),(.19,.0,-.05))]),'jaw','rock')
    hf=lambda u,y:zf(u,y)+H0[2]; Y=H0[1]-.02; dc=lambda pts,pal,i,e,j=None:m.decal([(u,y+Y) for u,y in pts],lambda u,y:hf(u,y-Y),'head',pal,i,e,j)
    dc([(.33,.6),(.18,.6),(.03,.52),(.02,.44),(.07,.375),(.18,.352),(.29,.395),(.335,.49)],'pit',hid,.006)
    dc([(.285,.53),(.17,.508),(.062,.442),(.11,.388),(.215,.395)],'eyeY',hid,.012); dc([(.23,.492),(.16,.48),(.098,.441),(.128,.41),(.195,.418)],'eyeYc',hid,.017)
    # cheek slab
    m.sym(hd([(.1,.3,zf(.1,.3)+.012),(.2,.34,zf(.2,.34)+.03),(.31,.36,zf(.31,.36)+.02),(.29,.2,zf(.29,.2)+.015),(.24,.25,zf(.24,.25)+.035),(.33,.3,.1)]),'head','rock',hid)
    mid=m.id(); dc([(0,.285),(.13,.265),(.262,.175),(.25,.105),(.15,.09),(0,.095)],'pit',mid,.022,Y+.16)
    for u,w,h in((.0,.05,.08),(.05,.055,.085),(.105,.062,.13),(.167,.046,.075)):
        t=lambda q:.285-.18*q if q<.13 else .262-.7*(q-.13)
        dc([(u,t(u)-.004),(u+w,t(u+w)-.004),(u+w*.72,t(u+w*.6)-h*.6),(u+w*.5,t(u+w*.5)-h)],'tooth',mid,.03)
    for u,w,h in((.02,.05,.055),(.075,.06,.085),(.14,.05,.055)):
        b=lambda q:.09-.06*q
        dc([(u,b(u)),(u+w,b(u+w)),(u+w*.5,b(u)+h)],'tooth',mid,.03,9)
    m.sym(hd([(0,.5,.46),(.045,.48,.43),(.085,.33,.42),(.055,.285,.45),(0,.285,.47),(0,.33,.56),(0,.46,.5)]),'head','rock')
    pass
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
        q=p.copy();q[...,0]=np.abs(q[...,0]); d=ell(q,(0,4.36,0),(.95,.68,.53)); d=su(d,box(q,(0,4.3,0),(.74,.5,.36),.2),.2)
        return dent(p,su(d,cone(q,(0,4.75,-.04),(.62,4.78,-.06),.26,.18),.12))
    m.sdf(torso,(-1.1,3.55,-.7),(1.1,5.15,.75),.028,'chest',S)
    m.sdf(lambda p:dent(p,su(ell(p,(0,3.55,0),(.6,.62,.4)),box(p,(0,3.4,0),(.5,.4,.32),.2),.15)),(-.75,2.9,-.5),(.75,4.2,.55),.028,'spine',S)
    m.sdf(lambda p:su(ell(p,(0,2.98,0),(.62,.34,.42)),box(p,(0,2.85,.05),(.2,.32,.36),.1),.1),(-.75,2.4,-.5),(.75,3.4,.55),.028,'pelvis',S)
    m.sdf(lambda p:np.minimum(cone(p,(0,4.8,0),(0,5.2,.05),.3,.28),9),(-.4,4.4,-.4),(.4,5.55,.45),.028,'neck',S)
    m.hull([(x*.13*.9,4.42+y*.13,z) for z in(.45,.575) for x,y in[(np.cos(i*np.pi/3+.5236),np.sin(i*np.pi/3+.5236)) for i in range(6)]],'chest',S)
    m.hull([(x*.08*.9,4.42+y*.08,z) for z in(.45,.59) for x,y in[(np.cos(i*np.pi/3+.5236),np.sin(i*np.pi/3+.5236)) for i in range(6)]],'chest','nut')
    i=m.nid; m.hull([(x*.045*.9,4.42+y*.045,z) for z in(.45,.6) for x,y in[(np.cos(i*np.pi/3+.5236),np.sin(i*np.pi/3+.5236)) for i in range(6)]],'chest','eyeB',i)
    for n in 'LR':
        s=1 if n=='L' else -1; X=lambda c:(s*c[0],c[1],c[2]); el,wr,kn,an,hip=[A(J[k+n]) for k in('el','wr','kn','an','hip')]; sh=A(J['sh'+n])
        cap=lambda p:np.maximum(dent(p,ell(p,X((1.1,4.56,0)),(.45,.5,.48))),-(p[...,1]-4.27))
        m.sdf(cap,(min(s*.5,s*1.7),4.1,-.6),(max(s*.5,s*1.7),5.25,.6),.026,'cap'+n,S)
        m.sdf(lambda p:np.maximum(np.maximum(ell(p,X((1.1,4.52,0)),(.5,.56,.52)),p[...,1]-4.4),-(p[...,1]-4.2)),(min(s*.5,s*1.7),4.05,-.6),(max(s*.5,s*1.7),4.6,.6),.026,'cap'+n,S)
        m.sdf(lambda p:cone(p,sh,el,.24,.225),A((min(s*.6,s*1.6),3.3,-.4)),A((max(s*.6,s*1.6),4.8,.4)),.028,'sh'+n,S)
        def ga(p,el=el,wr=wr):
            ax=(wr-el)/np.linalg.norm(wr-el);h=(p-el)@ax;return dent(p,np.maximum(np.linalg.norm(p-el-h[...,None]*ax,axis=-1)-(.29+.15*np.clip(h,0,1)),np.maximum(-h-.06,h-.8)))
        m.sdf(ga,A((min(s*.9,s*2),2.6,-.5)),A((max(s*.9,s*2),4.05,.6)),.026,'el'+n,S); fist(m,n,S,1.42)
        m.sdf(lambda p:dent(p,su(cone(p,A(hip)+(0,-.05,0),kn,.37,.27),ell(p,X((.45,2.35,.08)),(.33,.55,.32)),.06)),(min(0,s*1.),1.4,-.5),(max(0,s*1.),3.3,.6),.028,'hip'+n,S)
        def shin(p,kn=kn,an=an): return np.maximum(su(cone(p,kn,an,.25,.29),ell(p,X((.51,1.05,-.04)),(.31,.5,.32)),.08),p[...,1]-1.55)
        m.sdf(shin,(min(s*.05,s*1.),.02,-.5),(max(s*.05,s*1.),1.7,.5),.028,'kn'+n,S)
        m.sdf(lambda p:ell(p,X((.48,1.66,.13)),(.24,.24,.24)),(min(s*.1,s*.9),1.3,-.3),(max(s*.1,s*.9),2.0,.5),.028,'kn'+n,S)
        a=an; m.hull([(a[0]+s*x,y,a[2]+z) for x,y,z in((-.22,.36,-.2),(.22,.36,-.2),(-.2,.36,.2),(.2,.36,.2),(-.26,0,-.32),(.26,0,-.32),(-.28,0,.55),(.28,0,.55),(-.24,.2,.5),(.24,.2,.5),(-.17,0,.7),(.17,0,.7),(-.15,.13,.67),(.15,.13,.67))],'an'+n,S)
    # head
    zf=lambda u,y:.43-.56*u; hid=m.id()
    def skull(p):
        q=p-A((0,H0[1]-.02,H0[2])); d=ell(q,(0,.66,-.02),(.355,.36,.42)); return su(d,box(q,(0,.45,-.08),(.33,.26,.28),.12),.1)
    m.hf.append(skull)
    m.sdf(skull,(-.45,5.05,-.45),(.45,6.15,.6),.02,'head',S,hid)
    m.hull(hd([(q*x,y,zf(x,y)) for q in(1,-1) for x,y in((0,.62),(.33,.64),(.345,.4),(0,.14),(.29,.18))]+[(q*x,y,z) for q in(1,-1) for x,y,z in((.33,.2,-.1),(.35,.6,-.1),(.35,.4,-.1))]),'head',S,hid)
    Y=H0[1]-.02; dc=lambda pts,pal,i,e:m.decal([(u,y+Y) for u,y in pts],lambda u,y:zf(u,y)+H0[2],'head',pal,i,e)
    dc([(.35,.62),(.18,.6),(.02,.52),(.02,.42),(.09,.36),(.22,.355),(.34,.42)],'dark',hid,.004);dc([(.325,.585),(.18,.565),(.04,.488),(.035,.45),(.095,.4),(.22,.41),(.31,.47)],'black',hid,.008)
    dc([(.295,.55),(.18,.53),(.062,.465),(.11,.42),(.215,.432)],'eyeB',hid,.013)
    m.sym(hd([(0,.52,.45),(.05,.5,.42),(.085,.35,.42),(.05,.3,.44),(0,.3,.46),(0,.34,.54),(0,.5,.48)]),'head',S)
    b=m.id()
    m.sym(hd([(0,.47,.42),(0,.48,.5),(0,.58,.5),(0,.53,.54),(.2,.56,.4),(.2,.67,.4),(.2,.62,.46),(.1,.51,.49),(.1,.6,.48)]),'head',S,b)
    m.sym(hd([(.2,.56,.38),(.2,.67,.38),(.2,.62,.46),(.36,.66,.26),(.36,.74,.24),(.38,.69,.31),(.44,.79,.13),(.46,.92,.06),(.36,.68,.02),(.37,.76,.02)]),'head',S,b)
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
