"""The two fighters: original designs. Shape, fists, costume zones, hair, drawn face and muscle lines, all attached to the body surface."""
import numpy as np,json,scipy.sparse as sp
from body import *
RD=json.load(open(D+'/rigs/standard/rig.default.json'));RD=RD.get('bones',RD);WD=json.load(open(D+'/rigs/standard/weights.default.json'))['weights']
BF=[F0[i] for i in np.where(G0=='body')[0]];NB=13380;FA=np.array(BF);ED=np.concatenate([FA[:,[i,(i+1)%4]] for i in range(4)])
def cubes(V):
    c={}
    for f,g in zip(F0,G0):
        if g and g.startswith('joint'): c.setdefault(g,set()).update(f)
    return {k:V[list(v)].mean(0) for k,v in c.items()}
def fists(V,curl=1.):
    """curl the fingers of the rest body into closed fists"""
    V=V.copy();C=cubes(V);J=lambda n,e='head':C[RD[n][e]['cube_name']]
    for s,sg in(('L',1),('R',-1)):
        d=J(f'finger3-1.{s}','tail')-J(f'finger3-1.{s}');d/=np.linalg.norm(d);a=J(f'finger5-1.{s}')-J(f'finger2-1.{s}');p=np.cross(d,a);p/=np.linalg.norm(p)
        if p[0]*sg>0: p=-p
        fin={}
        for f in(2,3,4,5,1):
            if f==1 and curl<1: continue
            R=np.eye(3);pj=None;off=None;ch=[]
            for i in(1,2,3):
                n=f'finger{f}-{i}.{s}';j=J(n);dd=J(n,'tail')-j;dd/=np.linalg.norm(dd);g=j if pj is None else off+R@(j-pj)
                if f>1: ax=np.cross(dd,p);an=(74,100,60)[i-1]*curl*(1 if curl==1 else .8+.12*f);R=axis(ax,an) if i==1 else axis(R@ax,an)@R
                else:
                    m2=(fin[2][1]+fin[2][2])/2+p*.20;m3=(fin[3][1]+fin[3][2])/2+p*.24;m4=(fin[4][1]+fin[4][2])/2+p*.2;R=rotv(dd,[(m2-p*.05-j)*.75+d*.12,m3-g,m4-g][i-1])
                pj,off=j,g;ch.append((n,j,g,R))
            fin[f]=[c[2] for c in ch]
            X=np.zeros_like(V);w0=np.zeros(len(V))
            for n,j,g,R in ch: w=np.array(WD[n]);i=w[:,0].astype(int);X[i]+=w[:,1:2]*((V[i]-j)@R.T+g);w0[i]+=w[:,1]
            w0=np.minimum(w0,1);m=w0>0;V[m]=X[m]+(1-w0[m,None])*V[m]
    return V
def normals(V,k=0,F=FA,E=ED):
    N=np.zeros_like(V);f=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]])
    for i in range(4): N[:,0]+=np.bincount(F[:,i],f[:,0],len(V));N[:,1]+=np.bincount(F[:,i],f[:,1],len(V));N[:,2]+=np.bincount(F[:,i],f[:,2],len(V))
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    for _ in range(k):
        M=N.copy()
        for c in range(3): M[:,c]+=np.bincount(E[:,0],N[E[:,1],c],len(V))+np.bincount(E[:,1],N[E[:,0],c],len(V))
        N=M/(np.linalg.norm(M,axis=1,keepdims=True)+1e-9)
    return N
X='expression/units/caucasian/'
MUS={k:v for s in 'lr' for k,v in {f'arms/{s}-upperarm-shoulder-muscle-decr':.5,f'arms/{s}-upperarm-muscle-incr':.5,f'arms/{s}-lowerarm-muscle-incr':.6,f'arms/{s}-lowerarm-scale-horiz-incr':.25}.items()}
REFSHAPE={**MALE,**MUS,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions':.7,'chin/chin-width-incr':.25,'head/head-square':.3,'neck/neck-scale-horiz-incr':.75,'neck/neck-scale-depth-incr':.5,'neck/neck-scale-vert-decr':.5,'buttocks/buttocks-volume-decr':.9,'torso/measure-shoulder-dist-decr':.7,'torso/torso-vshape-incr':.5,'torso/torso-muscle-dorsi-incr':.5,'torso/torso-muscle-pectoral-decr':.8,'nose/nose-scale-vert-decr':.2}
ARM={k:v for q in 'lr' for k,v in {f'arms/{q}-upperarm-shoulder-muscle-decr':.25,f'arms/{q}-upperarm-muscle-incr':.8,f'arms/{q}-upperarm-scale-depth-incr':.3,f'arms/{q}-lowerarm-muscle-incr':1.,f'arms/{q}-lowerarm-scale-horiz-incr':.6,f'arms/{q}-lowerarm-scale-depth-incr':.6,f'hands/{q}-hand-scale-incr':.35}.items()}
TRUNK={'buttocks/buttocks-volume-decr':1.,'hip/hip-scale-horiz-decr':.45,'hip/hip-scale-depth-decr':.4,'torso/measure-hips-circ-decr':.4,'torso/measure-waist-circ-incr':.75,'torso/torso-scale-horiz-incr':.45,'torso/torso-muscle-dorsi-incr':.6,'torso/torso-vshape-incr':.4,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions':.7}
LOOK=dict(
 A=dict(shape={**MALE,**MUS,**ARM,**TRUNK,'head/head-scale-vert-decr':1.,'head/head-scale-horiz-incr':.25,'head/head-square':.6,'chin/chin-width-incr':.7,'chin/chin-bones-incr':.5,'chin/chin-height-decr':.3,'neck/neck-scale-horiz-incr':1.,'neck/neck-scale-depth-incr':.7,'neck/neck-scale-vert-decr':1.,'neck/measure-neck-height-decr':.6,'torso/measure-shoulder-dist-decr':.5,'torso/torso-muscle-pectoral-decr':.9,'nose/nose-scale-vert-decr':.4,'nose/nose-scale-depth-decr':.35,'nose/nose-point-up':.4,'nose/nose-hump-decr':.4},scale=1.,hair='spiky',
  col=dict(skin=('#f0bf95','#cf9474'),suit=('#3b62a8','#2c4a86'),acc=('#f7892b','#d0651f'),glove=('#f7892b','#d0651f'),boot=('#f7892b','#d0651f'),hair=('#2b2d38','#1d1e28'),beard=None,emb=('#fbf4e2','#cfc3c4'),iris='#7a4e1f',brow='#1a1a22')),
 B=dict(shape={**MALE,**MUS,**ARM,**TRUNK,'head/head-scale-vert-decr':.75,'head/head-scale-horiz-incr':.4,'head/head-square':.8,'chin/chin-width-incr':1.,'chin/chin-bones-incr':.8,'neck/neck-scale-horiz-incr':1.3,'neck/neck-scale-depth-incr':1.,'neck/neck-scale-vert-decr':1.,'neck/measure-neck-height-decr':.7,'torso/torso-muscle-pectoral-decr':1.,'nose/nose-scale-vert-decr':.3,'nose/nose-scale-depth-decr':.2,'nose/nose-width1-incr':.4},scale=1.07,hair='short',
  col=dict(skin=('#d39a72','#ac7558'),suit=('#7650ad','#583a88'),acc=('#efeae0','#c0b6c6'),glove=('#45424f','#302d3a'),boot=('#45424f','#302d3a'),hair=('#e9e7e2','#bdb7c6'),beard=('#e9e7e2','#bdb7c6'),emb=('#efeae0','#c0b6c6'),iris='#4a6a7a',brow='#c9c3b6')))
def load(n): return Human({k:v for k,v in LOOK[n]['shape'].items()},LOOK[n]['scale'])
def subdiv(F,n):
    """one round of Catmull-Clark smoothing as a matrix, so every pose gets rounded outlines cheaply"""
    F=np.asarray(F);m=len(F);E=np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1);U,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();k=len(U);FP=sp.csr_matrix((np.full(4*m,.25),(np.repeat(np.arange(m),4),F.ravel())),(m,n));EF=sp.csr_matrix((np.ones(4*m),(inv,np.tile(np.arange(m),4))),(k,m));nf=np.asarray(EF.sum(1)).ravel();EV=sp.csr_matrix((np.ones(2*k),(np.repeat(np.arange(k),2),U.ravel())),(k,n));bd=nf<2
    EP=sp.diags(np.where(bd,.5,.25))@EV+sp.diags(np.where(bd,0,.25))@EF@FP;VE=EV.T.tocsr();val=np.asarray(VE.sum(1)).ravel();bv=np.asarray(VE@bd.astype(float)).ravel()>0;v=np.maximum(val,1);VF=sp.csr_matrix((np.ones(4*m),(F.ravel(),np.repeat(np.arange(m),4))),(n,m));nvf=np.maximum(np.asarray(VF.sum(1)).ravel(),1)
    VP=sp.diags(np.where(bv,1,np.maximum(v-3,0)/v))+sp.diags(np.where(bv,0,1/(v*nvf)))@VF@FP+sp.diags(np.where(bv,0,2/(v*v)))@VE@(EV*.5);eid=inv.reshape(4,m).T;c=np.arange(m)+n+k;G=np.concatenate([np.stack([F[:,i],eid[:,i]+n,c,eid[:,(i-1)%4]+n],1) for i in range(4)])
    return sp.vstack([VP,EP,FP]).tocsr(),G
def hairline(R):
    """height where the hair starts, going round the head: brow, temple, sideburn, behind the ear, nape"""
    return np.interp(R[...,2],[-.3,.25,.42,.60,.74,.86,1.02,1.3],[7.45,7.55,8.0,7.95,8.05,8.55,8.72,8.84])
class Actor:
    """one fighter: rest surface, zones, hair, and where every drawn line sits on the skin"""
    ref=None
    def __init__(s,n,who):
        s.n=n;s.who=who;s.L=LOOK[n];s.h=load(n);h=s.h;s.col=s.L['col'];s.R=h.V.copy();s.R[:]=fists(h.V);
        Actor.ref=Human(REFSHAPE,1.).V if Actor.ref is None else Actor.ref;q=Actor.ref[:NB];N=normals(s.R[:NB],2);up=np.clip((q[:,1]-hairline(q))/.30,0,1)*(h.W[:NB,h.names.index('Head')]>.9)*~((np.abs(q[:,0])>.80)&(q[:,1]<8.45));s.R[:NB]+=N*(up*(.10 if n=='A' else .15))[:,None]
        tz=np.exp(-((np.abs(q[:,0])-.92)/.42)**2-((q[:,1]-6.12)/.42)**2)*(q[:,1]>5.4);s.R[:NB]+=np.stack([0*tz,tz*(.46 if n=='A' else .54),-.06*tz],1)
        for sd in('Left','Right'):  # shoulder caps: smaller, so they slope out of the neck instead of sitting on top like pads
            c=h.J[h.names.index(sd+'Arm')];d=s.R[:NB]-c;w=np.exp(-(np.linalg.norm(d,axis=1)/1.05)**4)*np.clip((d[:,1]+.35)/.5,0,1);s.R[:NB]-=d*(w*[.24 if n=='A' else .18])[:,None]
        foot=np.clip((-7.2-q[:,1])/.4,0,1)[:,None];Z=s.R[:NB].copy();deg=np.bincount(ED.ravel(),minlength=NB)[:,None]
        for _ in range(14): M=np.stack([np.bincount(ED[:,0],Z[ED[:,1],c],NB)+np.bincount(ED[:,1],Z[ED[:,0],c],NB) for c in range(3)],1)/np.maximum(deg,1);Z=Z*(1-foot*.6)+M*foot*.6
        s.R[:NB]=Z+normals(Z,3)*foot*.15;yb=s.R[:NB,1];lo=yb.min();fl=np.clip((lo+.62-yb)/.3,0,1)*(foot[:,0]>.5);s.R[:NB,1]=yb*(1-fl)+(lo-.04)*fl
        hw=h.W[:NB,h.names.index('Head')];jy=h.J[h.names.index('Head')][1];s.R[:NB,1]-=(s.R[:NB,1]-jy)*hw*(.075 if n=='A' else .05)
        ny=s.R[np.argmin(np.linalg.norm(q-np.array([0,7.735,q[np.abs(q[:,1]-7.735)<.1,2].max()]),axis=1)),1];s.R[:NB,1]+=np.maximum(ny-s.R[:NB,1],0)*hw*.10  # short, square lower face
        fr=hw*np.clip((q[:,2]-.45)/.4,0,1);w=np.exp(-((q[:,1]-7.06)/.17)**2)*fr;s.R[:NB,0]*=1+.17*w;s.R[:NB,2]+=.05*w
        w=np.exp(-((q[:,1]-7.32)/.22)**2-((np.abs(q[:,0])-.72)/.25)**2-((q[:,2]-.42)/.35)**2)*hw;s.R[:NB,0]+=np.sign(q[:,0])*(-.045 if n=='A' else -.02)*w
        # sculpt: hard jaw corner, straight jaw, square forward chin, real nose, brow and cheekbone (reference x, y, reach, push)
        for x,y,z,rad,d in((.74,7.36,.38,.25,(.10,-.12,-.04)),(.56,7.10,.95,.22,(-.05,.07,-.02)),(.27,7.00,None,.24,(.03,.04,-.03)),(0,7.06,None,.30,(0,.05,.01)),(.68,7.96,None,.20,(.05,.02,.07)),(.46,7.40,None,.24,(.02,0,.05)),(0,7.80,None,.15,(0,.01,.09 if n=='A' else .02)),(0,8.02,None,.15,(0,0,.07 if n=='A' else .03)),(.28,8.42,None,.18,(0,.02,.05))):
            for sg in((1,-1) if x else (1,)):
                c=np.array([sg*x,y,0.]);near=(np.hypot(q[:,0]-c[0],q[:,1]-c[1])<.10)&(hw>.4);c[2]=z if z is not None else q[near,2].max();w=np.exp(-((q-c)**2).sum(1)/rad**2)*np.clip(hw*1.6,0,1);s.R[:NB]+=w[:,None]*np.array(d)*[sg,1,1]*(1. if n=='A' else .85)
        # straight front from the lower lip to the chin, no dent and no flap
        fr=(hw>.4)&(np.abs(q[:,0])<.42)&(q[:,1]>6.88)&(q[:,1]<7.27)&(q[:,2]>1.05);t_=np.clip((q[fr,1]-6.88)/.54,0,1);goal=1.63+.04*t_-.62*np.abs(q[fr,0])**2;s.R[:NB][fr,2]+=(np.clip(goal-s.R[:NB][fr,2],-.12,.12))*np.clip(1.4-np.abs(q[fr,0])/.42,0,1)*np.clip((q[fr,2]-1.05)/.2,0,1)*np.clip((7.29-q[fr,1])/.12,0,1)
        # trapezius: a flat slope from the neck down to the shoulder
        tw=np.exp(-((np.abs(q[:,0])-1.05)/.52)**2-((q[:,1]-6.55)/.42)**2-((q[:,2]+.12)/.62)**2);s.R[:NB,1]+=tw*(.34 if n=='A' else .30)
        s.R[:NB,0]*=1-(.09 if n=='A' else .05)*hw
        nk=np.exp(-((q[:,1]-6.75)/.42)**4)*h.W[:NB,h.names.index('Neck')];ax_=np.array([0,0,h.J[h.names.index('Neck')][2]+.12]);s.R[:NB]+=(s.R[:NB]-ax_)*[1,0,1]*(nk*.15)[:,None]
        s.sink=np.clip((q[:,1]-6.25)/.8,0,1)*(h.W[:NB,[h.names.index('Neck'),h.names.index('Head')]].sum(1)>.35)
        j=lambda k:h.J[h.names.index(k)];s.head=h.names.index('Head')
        for sd in('Left','Right'):
            w=h.W[:NB,[h.names.index(sd+k) for k in('Hand','FingerBase','HandFinger1')]+[h.names.index(sd[0]+'Thumb')]].sum(1);s.R[:NB]+=(s.R[:NB]-j(sd+'Hand'))*(.17*w)[:,None];s.hw=getattr(s,'hw',0)+w;s.Ro=getattr(s,'Ro',None) if sd=='Right' else fists(h.V,.34);s.Ro[:NB]+=(s.Ro[:NB]-j(sd+'Hand'))*(.10*w)[:,None]
        # drawn lines are placed on one body and carried to the other by shared topology
        r=Actor.ref[:NB];t=np.zeros(NB)  # arm coordinate: 0 shoulder, 1 elbow, 2 wrist, 3 hand
        for sd in('Left','Right'):
            a=h.W[:NB,[h.names.index(sd+k) for k in('Arm','ForeArm','Hand','FingerBase','HandFinger1')]+[h.names.index(sd[0]+'Thumb')]];m=a.sum(1)>.5;S,Eb,Wr=j(sd+'Arm'),j(sd+'ForeArm'),j(sd+'Hand');P=h.V[:NB]
            u=np.clip((P-S)@(Eb-S)/((Eb-S)@(Eb-S)),0,1);v=np.clip((P-Eb)@(Wr-Eb)/((Wr-Eb)@(Wr-Eb)),0,1);x=np.where(a[:,0]>=a[:,1:].sum(1),u,1+v);x=np.where(a[:,2:].sum(1)>.5,2.2,x);t=np.where(m,x,t)
        s.pid=np.stack([t,np.full(NB,who),np.zeros(NB)],1);s.rest=r.copy();s.F=[tuple(f) for f in BF];s.V0=s.R[:NB]
        # eyeballs plug the sockets
        e=[f for f,g in zip(F0,G0) if g in('helper-l-eye','helper-r-eye')];ids=sorted({i for f in e for i in f});mp={v:k+NB for k,v in enumerate(ids)};s.eye=ids;s.F+=[tuple(mp[i] for i in f) for f in e];s.pid=np.vstack([s.pid,np.tile([0,who,0],(len(ids),1))]);s.rest=np.vstack([s.rest,Actor.ref[ids]]);s.src=np.r_[np.arange(NB),ids]
        s.hair();s.ex={};s.SM,s.SF=subdiv(BF,NB);s.HM,s.HG=subdiv(s.HF,len(s.HV));s.srest=np.vstack([s.SM@s.rest[:NB],s.rest[NB:]]);s.spid=np.vstack([s.SM@s.pid[:NB],s.pid[NB:]]);s.SN=len(s.srest)-len(s.eye);s.SFF=[tuple(f) for f in s.SF]+[tuple(i-NB+s.SN for i in f) for f in s.F[len(BF):]]
    def hair(s):
        """solid locks grown from the scalp, in head space of the rest body"""
        V=s.h.V[:NB];H=s.h.W[:NB,s.head]>.95;P=V[H];c=np.array([0,8.42,.45]);rad=np.array([.80,.92,1.12]);R=np.random.RandomState(4 if s.n=='A' else 8);VV=[];FF=[];tip=[];idd=[]
        def lock(th,ph,ln,w,lift,comb,k):
            d=np.array([np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)]);p=c+d*rad*.93;g=np.array(comb,float);g=g-d*(g@d);g/=np.linalg.norm(g)+1e-9;sd=np.cross(d,g);b=len(VV);n=6
            for i in range(n+1):
                u=i/n;q=p+g*ln*u+d*(lift*np.sin(u*np.pi*.55)*ln-.05*(1-u))+np.array([0,-.35*ln*u*u,0])*(1 if s.n=='A' else .4);ww=w*(1-u**1.6)**.8*(.75+.6*u*(1-u)*2) if i<n else 0.003
                for x,y in((-1,0),(0,.42),(1,0),(0,-.42)): VV.append(q+sd*ww*x+d*ww*y);tip.append(u);idd.append(k)
                if i<n:
                    for a in range(4): FF.append((b+i*4+a,b+i*4+(a+1)%4,b+i*4+4+(a+1)%4,b+i*4+4+a))
        k=0
        if s.n=='A':
            for ph,cnt,ln,lift in((1.35,3,.66,.52),(1.00,6,.76,.44),(.64,7,.70,.34),(.28,8,.54,.22),(-.02,8,.36,.12)):
                for i in range(cnt):
                    th=2*np.pi*(i+.5*(cnt%2))/cnt+R.uniform(-.12,.12);fr=np.cos(th)
                    if ph<.5 and fr>.25: continue
                    k+=1;lock(th,ph+R.uniform(-.06,.06),ln*R.uniform(.9,1.2)*(1.3 if ph>.9 else 1.15),.38 if ph>.9 else .42,lift,(np.sin(th)*.9,.35 if ph>.6 else -.5,-.55+fr*.2),k)
            for x,ln in((-.62,.58),(-.20,.78),(.24,.60),(.64,.56)): k+=1;lock(x,.98,ln,.36,.30,(x*.75-.10,-1,.55),k)
        else:
            for ph,cnt,ln,lift in((1.30,4,.40,.10),(.95,8,.44,.10),(.58,9,.40,.08),(.22,9,.34,.05)):
                for i in range(cnt):
                    th=2*np.pi*(i+.5*(cnt%2))/cnt;fr=np.cos(th)
                    if ph<.8 and fr>.2: continue
                    k+=1;lock(th,ph,ln*R.uniform(.9,1.15),.25,lift,(np.sin(th)*.35,.1 if ph>.6 else -.55,-1.),k)
        VV=np.array(VV);O=Actor.ref[:NB][H]  # carry the hair from the reference skull to this one
        top=O[:,1]>7.9
        for ax in range(3): m,q=np.polyfit(O[top,ax],s.R[:NB][H][top,ax],1);VV[:,ax]=VV[:,ax]*m+q
        s.HV=VV;s.HF=FF;s.tip=np.array(tip);s.HF4=np.array(FF);s.HE=np.concatenate([s.HF4[:,[i,(i+1)%4]] for i in range(4)]);s.hpid=np.stack([np.full(len(VV),9.),np.full(len(VV),s.who),np.array(idd)],1)
    def face(s,**ex): s.ex=ex
    def grip(s,g):
        """1 closed fist, 0 loose open hand"""
        if not hasattr(s,'Rf'): s.Rf=s.R.copy()
        if getattr(s,'g_',None)!=g: s.g_=g;w=np.clip(s.hw,0,1)[:,None]*(1-g);s.R=s.Rf.copy();s.R[:NB]=s.Rf[:NB]*(1-w)+s.Ro[:NB]*w
    def verts(s,Q,root,lag=None,warp=None):
        """posed skin and hair; lag is a head-space pull on the hair tips, warp stretches points for smears"""
        V=s.R.copy()
        for n,w in s.ex.items():
            I,x=target(X+n) if n not in CACHE else CACHE[n];CACHE[n]=(I,x);V[I]+=x*w
        h=s.h;P=h.skin(Q,root,V);s.G=h.joints(Q,root)*h.scale;s.G0=s.G.copy();B=P[s.src];M=Q[s.head]@h.A[s.head];HV=s.HV
        if lag is not None: HV=HV+(s.tip**1.5)[:,None]*np.asarray(lag)*(1. if s.n=='A' else .35)
        H=(HV-h.J[s.head])@M.T*h.scale+s.G[s.head]
        for sd in('Left','Right'):  # with the arm down, press the shoulder cap into a slope running out of the neck
            S0,E0,N0=(s.G[h.names.index(k)] for k in(sd+'Arm',sd+'ForeArm','Neck'));up=N0-s.G[h.names.index('Spine1')];up/=np.linalg.norm(up);ar=E0-S0;ar/=np.linalg.norm(ar);k=np.clip((-(ar@up)+.35)/.6,0,1)
            if k>0:  # nothing may stand above a straight line from the side of the neck down to the top of the arm
                out=S0-N0;out-=up*(out@up);wd=np.linalg.norm(out);out/=wd;hh=(B-S0)@up;x=(B-N0)@out/wd;hn=(N0-S0)@up+.10*h.scale;hs=.06*h.scale;ceil=hn+(hs-hn)*np.clip((x-.42)/.62,0,1.7)-.35*h.scale*np.clip(x-1.04,0,1)
                w=np.clip((x-.42)/.22,0,1)*(np.linalg.norm(B-S0,axis=1)<2.9*h.scale)*(s.src<NB)*(s.rest[:,1]<6.9)*(s.pid[:,0]<.6);over=np.maximum(hh-ceil,0);B=B-up*(over*.86*w*k)[:,None]
        up=s.G[s.head]-s.G[h.names.index('Neck')];up=up/np.linalg.norm(up)*h.scale*(.15 if s.n=='A' else .13);B=B-up*np.where(s.src<NB,s.sink[np.minimum(s.src,NB-1)],1.)[:,None];H=H-up;s.G=s.G.copy();s.G[s.head]=s.G[s.head]-up
        if warp: B=warp(B);H=warp(H)
        s.P=B;s.H=H;s.M=M;return B,H
    def put(s,S):
        P=s.P[:NB];f=s.h.W[:NB,s.head][:,None];N=normals(P,6)*(1-f)+normals(P,22)*f;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;s.N=N
        S.put(s.n,np.vstack([s.SM@P,s.P[NB:]]),s.SFF,np.vstack([s.SM@N,np.tile(s.M@[0,0,1.],(len(s.eye),1))]),s.srest,s.spid);H=s.HM@s.H;S.put(s.n+'h',H,s.HG,s.HM@normals(s.H,1,s.HF4,s.HE),s.HM@s.HV,s.HM@s.hpid)
CACHE={}
TR=np.concatenate([FA[:,[0,1,2]],FA[:,[0,2,3]]])
def attach(pts,side=1,where=None):
    """(x,y) on the front (side 1) or back (-1) of the reference body -> triangles and weights"""
    if Actor.ref is None: Actor.ref=Human(REFSHAPE,1.).V
    V=Actor.ref[:NB];T=V[TR];out=[];a,b,c=T[:,0,:2],T[:,1,:2],T[:,2,:2];dn=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);ok=np.abs(dn)>1e-9
    for p in pts:
        x,y=p[:2];u=((x-a[:,0])*(c[:,1]-a[:,1])-(y-a[:,1])*(c[:,0]-a[:,0]))/np.where(ok,dn,1);v=((b[:,0]-a[:,0])*(y-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0]))/np.where(ok,dn,1);m=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
        i=np.where(m)[0]
        if not len(i): i=np.array([np.argmin(((T.mean(1)[:,:2]-[x,y])**2).sum(1)-side*T.mean(1)[:,2]*.01)]);u=v=np.full(len(T),1/3)
        z=(T[i,0,2]*(1-u[i]-v[i])+T[i,1,2]*u[i]+T[i,2,2]*v[i])*side;k=i[np.argmax(z)];out.append((TR[k],(1-u[k]-v[k],u[k],v[k])))
    return np.array([o[0] for o in out]),np.array([o[1] for o in out])
