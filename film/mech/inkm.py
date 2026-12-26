"""Inks the mechs: flat planes in hard tones, chrome bands on bright steel, thick-and-thin outlines, glowing seams, soot and scratches.
ZONES in a design module: {id: dict(kind='matte'|'steel'|'dark'|'glow', col=(light, mid, dark) hex, group='core'|'eyes'|None)}
Optional: S.haze=(amount 0..1, (r,g,b)) lays air over the figures."""
import numpy as np,cv2
INK=np.array([26,19,24],np.float32);COOL=np.array([150,172,204],np.float32);GRASS=np.array([112,136,84],np.float32);SOOT=np.array([33,27,31],np.float32)
hexc=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)
F=np.float32
def despeck(m,al,k):
    """drop specks and slivers so every tone is one clean shape"""
    for pol in(1,0):
        q=((m==bool(pol))&al).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(q,connectivity=4);b=np.flatnonzero(st[:,4]<k);b=b[b>0]
        if len(b): t=np.zeros(n,bool);t[b]=True;m[t[lb]]=not pol
    return m
def stroke(rad):
    """lines from edge pixels that each carry their own half width: 1 inside the line, 0 outside, soft over one pixel"""
    e=rad>0
    if not e.any(): return np.zeros(rad.shape,F)
    ds,lb=cv2.distanceTransformWithLabels((~e).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);t=np.zeros(lb.max()+1,F);t[lb[e]]=rad[e];return np.clip(t[lb]+.5-ds,0,1)
def parts(a):
    """per part and per bone: centre at rest, size, and fixed random marks"""
    if not hasattr(a,'_ink'):
        n=len(a.K.info);unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
        def box(ids,n,seed):
            lo=np.full((n,3),1e9);hi=np.full((n,3),-1e9);np.minimum.at(lo,ids,a.mV);np.maximum.at(hi,ids,a.mV);bad=hi[:,0]<lo[:,0];lo[bad]=hi[bad]=0;r=np.random.RandomState(seed+a.who);e=(hi-lo)/2
            face=np.eye(3)[r.choice(3,(n,6),p=(.40,.16,.44))]*r.choice([-1,1],(n,6,1));face[...,2]=np.where((face[...,2]<0)&(r.uniform(size=(n,6))<.6),1,face[...,2]);nn=unit(face+r.normal(size=(n,6,3))*.22);t=unit(np.cross(nn,r.normal(size=(n,6,3))));o=r.uniform(-.62,.62,(n,6,3))
            return dict(c=((hi+lo)/2).astype(F),e=e,s=np.maximum(np.linalg.norm(e,axis=1),.05).astype(F),n=nn,t=t,b=np.cross(nn,t),o=(o*(1-np.abs(face))+face*.85)*e[:,None],u=r.uniform(size=(n,6,4)).astype(F))
        a._ink=box(a.mp,n,40);bone=np.array(a.pb);a._ink['bone']=box(bone[a.mp],int(bone.max())+1,77);nm={i:q['bone'] for i,q in zip(bone,a.K.info)};a._ink['bare']=np.array(['Head' in nm.get(i,'Hand') or 'Hand' in nm.get(i,'Hand') for i in range(int(bone.max())+1)]);a._ink['crease']=np.array([i.get('crease',True)!=False for i in a.K.info])
    return a._ink
def marks(a,R,p,lv,uf):
    """scorches and cuts fixed to the armour. R rest position, p part, lv damage level. returns soot 0..2, cut 0..2 (2 = bright lip)"""
    Q=parts(a);soot=np.zeros(len(p),np.uint8);scr=soot.copy();bone=np.array(a.pb)[p]
    def near(q,j,on,k,d0,reach):  # pixels of the chosen plates, in the flat frame of mark j
        i=np.flatnonzero(on[k])
        if not len(i): return None
        k=k[i];n=q['n'][:,j];d=R[i]-(q['c']+q['o'][:,j]).astype(F)[k];z=np.einsum('ij,ij->i',d,n.astype(F)[k]);g=(np.abs(z)<d0*q['s'][k])&(np.einsum('ij,ij->i',d,d)<(reach*q['s'][k])**2);i,k,d=i[g],k[g],d[g];return i,k,np.einsum('ij,ij->i',d,q['t'][:,j].astype(F)[k]),np.einsum('ij,ij->i',d,q['b'][:,j].astype(F)[k])
    tri=lambda v:np.abs((v%1)*2-1)
    def star(j,keep,lo,hi):
        q=Q['bone'];on=(q['s']>.6)&(q['u'][:,j,0]<keep)&~Q['bare'];v=near(q,j,on,bone,.55,1.2)
        if v is None: return
        i,k,x,y=v;t=np.arctan2(y,x)/F(2*np.pi)+q['u'][:,j,1][k];f=(.50+.50*tri(t*3)*tri(t*2+.3)+.34*tri(t*9+.2))*(lo+(hi-lo)*q['u'][:,j,2][k])*np.minimum(q['s'][k],2.4);r=np.hypot(x,y);soot[i[r<f]]=np.maximum(soot[i[r<f]],1);soot[i[r<f*.5]]=2
    def cut(q,j,on,k,ln,wd,d0):
        v=near(q,j,on,k,d0,1.3)
        if v is None: return
        i,k,x,y=v;S_=q['s'];x=x/((ln*(.6+.6*q['u'][:,j,1]))*S_)[k];w=(wd*(.7+.7*q['u'][:,j,2]))[k]*np.minimum(S_[k],2.2)*np.clip(np.minimum((x+1)*3.4,(1-x)*.62),0,1);ok=np.abs(x)<1;y=y+.10*S_[k]*x*x;m=ok&(np.abs(y)<w);scr[i[m]]=1;m=ok&(y>=w)&(y<w*1.8)&(scr[i]==0);scr[i[m]]=2
    star(0,.42 if lv<2 else .75,.30,.46)
    if lv>1: star(1,.40,.24,.40)
    if uf>12:
        q=Q['bone'];cut(q,2,(q['s']>.6)&(q['u'][:,2,0]<(.30 if lv<2 else .62))&~Q['bare'],bone,.62,.020,.6)
        for j in range(3,4 if lv<2 else 5): cut(Q,j,(Q['s']>.62)&(Q['u'][:,j,0]<(.22 if lv<2 else .36)),p,.50,.022,.7)
    return soot,scr
def ink(S,d,A,sun,lw=1.,flat=None):
    """d: data pictures from Stage.shoot. returns premultiplied RGBA; S.glow holds the light given off (RGB float, same size), S.shadow the ground shadow"""
    K=S.w/1920;I0=d['I'];H,W=I0.shape[:2];L=np.array(sun,float);L/=np.linalg.norm(L);L=L.astype(F);a0=d['Combined'][...,3]>.5;gr=a0&(I0[...,1]>50);a0&=~gr;DD=d['Diffuse Direct'][...,0]
    S.shadow=np.zeros((H,W),F);S.glow=np.zeros((H,W,3),F);out=np.zeros((H,W,4),F)
    if gr.any(): q=gr&(DD<=.0525);S.shadow=(cv2.GaussianBlur(q.astype(F),(0,0),2.2*K)>.42).astype(F)
    if not a0.any(): return out
    yy=np.flatnonzero(a0.any(1));xx=np.flatnonzero(a0.any(0));g=int(16*K);y0,y1,x0,x1=max(0,yy[0]-g),min(H,yy[-1]+g+1),max(0,xx[0]-g),min(W,xx[-1]+g+1);C=(slice(y0,y1),slice(x0,x1))
    al=a0[C];h,w=al.shape;ix=np.flatnonzero(al.ravel());pk=lambda x:x[C].reshape((h*w,)+x.shape[2:])[ix]
    I=pk(I0);N=pk(d['N'])[:,:3].astype(F);Z=pk(d['Depth.Z']).astype(F);R=pk(d['R'])[:,:3].astype(F);D=pk(DD);who=np.rint(I[:,1]).astype(np.int32);zone=np.rint(I[:,0]).astype(np.int32);part=np.rint(I[:,2]).astype(np.int32)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;Vw=S.view.astype(F);X=((ix%w)+x0+.5-W/2).astype(F)/S.foc;Y=-((ix//w)+y0+.5-H/2).astype(F)/S.foc;q=np.stack([X,Y,-np.ones_like(X)],1).astype(F);nv=N@Vw.T;den=(nv*q).sum(1);s_=np.where(den>0,F(-1),F(1));N*=s_[:,None];nv*=s_[:,None];den*=s_;ql=np.linalg.norm(q,axis=1)
    full=lambda v,bg=0:(lambda o:(o.__setitem__(ix,v),o.reshape((h,w)+v.shape[1:]))[1])(np.full((h*w,)+v.shape[1:],bg,v.dtype))
    dl=N@L;cast=(dl>.05)&(D<np.maximum(.48*dl,.0525));u=S.foc/Z/K  # u: screen pixels (at 1920) per world unit
    uf=float(np.median(u));wt=np.clip((u/45)**.42,.52,1.55)*K*lw;wm=float(np.clip((uf/45)**.42,.52,1.55)*K*lw)
    # ---- shapes: every plate edge, sorted by how far apart the two sides are
    Zf=full(Z,F(1e4));pf=full(part,-1);wf=full(who,0);zf=full(zone,0);Nf=full(N);safe=np.minimum(den,-.03);gx,gy=full(-Z*nv[:,0]/safe/S.foc),full(Z*nv[:,1]/safe/S.foc);uw=full(wt);uu=full(u.astype(F))
    ro=np.zeros((h,w),F);rm=ro.copy();rc=ro.copy();anyE=np.zeros((h,w),bool);cre=[]
    iz=cv2.resize(full((1/Z).astype(F)),(w//4+1,h//4+1),interpolation=cv2.INTER_AREA)*float(np.median(Z));iz=cv2.GaussianBlur(iz.astype(F),(0,0),max(1.,1.6*wm));ox,oy=-cv2.Sobel(iz,cv2.CV_32F,1,0),-cv2.Sobel(iz,cv2.CV_32F,0,1);sl=Vw@L;sl=sl[:2]/(np.linalg.norm(sl[:2])+1e-6);side=(ox*sl[0]-oy*sl[1])/(np.hypot(ox,oy)+1e-9)
    mw=max(a.who for a in A)+1;mp=max(len(a.K.info) for a in A);CR=np.ones((mw,mp),bool)
    for a in A: CR[a.who,:len(a.K.info)]=parts(a)['crease']
    for ax,gd in((0,gy),(1,gx)):
        s0=(slice(None,-1),slice(None)) if ax==0 else (slice(None),slice(None,-1));s1=(slice(1,None),slice(None)) if ax==0 else (slice(None),slice(1,None));A0,A1=al[s0],al[s1]
        dz=Zf[s1]-Zf[s0];jump=np.minimum(np.abs(dz-gd[s0]),np.abs(dz-gd[s1]));pd=(pf[s0]!=pf[s1])|(wf[s0]!=wf[s1]);dot=(Nf[s0]*Nf[s1]).sum(-1);cand=np.flatnonzero(((A0|A1)&(pd|(jump>.12)|(dot<.90))).ravel())
        yq,xq=cand//(A0.shape[1]),cand%(A0.shape[1]);p0=yq*w+xq;p1=p0+(w if ax==0 else 1);jp=jump.ravel()[cand];pq=pd.ravel()[cand];dq=dot.ravel()[cand];wh0,wh1=wf.ravel()[p0],wf.ravel()[p1];near=np.where(Zf.ravel()[p0]<=Zf.ravel()[p1],p0,p1);anyE.ravel()[p0]=True;b=uw.ravel()[near];un=uu.ravel()[near];sd=np.clip(1-.34*side[np.minimum(near//w//4,side.shape[0]-1),np.minimum(near%w//4,side.shape[1]-1)],.62,1.36)
        o=wh0!=wh1;m=~o&(pq|(jp>.12));k=np.clip((jp-.05)/.75,0,1);far=np.clip((jp-1.2)/3,0,1);sm=np.clip((un-15)/16,0,1)
        r=np.where(o,1.85*b*sd,0);np.maximum.at(ro.ravel(),near[o],r[o].astype(F))
        zd=zf.ravel()[p0]!=zf.ravel()[p1];r=b*((.42+.18*zd)*(1-k)*(.35+.65*sm)+k*(1.15+.65*far)*sd);keep=m&((jp>.05)|(un>17)|zd);np.maximum.at(rm.ravel(),near[keep],r[keep].astype(F))
        c=~o&~m&(dq<.90)&CR[wh0,np.maximum(pf.ravel()[p0],0)]&(un>16);cre.append((p0[c],p1[c],b[c]*np.clip((un[c]-14)/18,.3,1)*(.28+.26*np.clip((.90-dq[c])/.6,0,1)),dq[c]))
    # faces too thin to deserve lines of their own (bevels) are told apart by tone instead
    lab=cv2.connectedComponents((al&~anyE).astype(np.uint8),connectivity=4,ltype=cv2.CV_32S);dt=cv2.distanceTransform((al&~anyE).astype(np.uint8),cv2.DIST_L2,3);tk=np.zeros(lab[0],bool);tk[lab[1][dt>4.2*wm]]=True;tk[0]=True;big=tk[lab[1]]
    grow=lambda m,k:cv2.dilate(m.astype(np.uint8),np.ones((k,k),np.uint8)).astype(bool);thin=grow(~big&al,3)&al
    for p0,p1,r,dq in cre:
        k=~(thin.ravel()[p0]|thin.ravel()[p1]);np.maximum.at(rc.ravel(),p0[k],r[k].astype(F))
    bev=(~big).ravel()[ix]
    # ---- tones
    area=(20*K*np.clip(uf/45,.35,1.5))**2*.35;sh=full((dl<.12)|cast);sh=despeck(sh,al,area).ravel()[ix];n=len(ix);rgb=np.zeros((n,3),F);glow=np.zeros((n,3),F);gm=np.zeros(n,F);soot=np.zeros(n,np.uint8);scr=soot.copy();rfl=(q-2*den[:,None]*nv)@Vw;ry=rfl[:,1]/ql;el=np.zeros(n,F);hl=dl.copy();light=np.zeros(n,F)
    kx,ky=int(round(-sl[0]*2.0*wm))*-1,int(round(4.6*wm));Zs=np.full((h,w),1e4,F);sx=kx
    ys0,ys1=(slice(ky,None),slice(None,h-ky));xs0,xs1=(slice(None,w-sx),slice(sx,None)) if sx>=0 else (slice(-sx,None),slice(None,w+sx));Zs[ys0,xs0]=Zf[ys1,xs1];Zs[:ky]=Zf[:1];up=(Zs-Zf).ravel()[ix];rim=(up>1.3)&(N[:,1]>-.55)&(uf>9)
    pals={}
    for a in A:
        q_=parts(a);G=a.MB[a.pb].transpose(0,2,1);T=lambda v:((G@(np.array(v)/np.linalg.norm(v)))/q_['s'][:,None]).astype(F);i=np.flatnonzero(who==a.who)
        if not len(i): continue
        p=part[i];XX=R[i]-q_['c'][p];el[i]=ry[i]+.50*np.clip(q_['s'][p]-.35,0,1)*(XX*T((-.55,1,.35))[p]).sum(1);hl[i]=dl[i]+.16*np.clip(q_['s'][p]-.35,0,1)*(XX*T((-.8,1,.2))[p]).sum(1)
        if a.dmg>=1 and flat is None: soot[i],scr[i]=marks(a,R[i],p,a.dmg,uf)
        for z,zq in a.zones.items():
            m=i[zone[i]==z]
            if not len(m): continue
            c=[hexc(x) for x in zq['col']];k=zq['kind']
            if k=='glow':
                p_=(a.eyes if zq.get('group')=='eyes' else a.power)*a.glow.get(z,1.);b=min(max(p_,0),1.);rgb[m]=c[2]*(1-b)+c[1]*b;glow[m]=c[1]*p_;gm[m]=b;pals[(a.who,z)]=(c,b,p_);continue
            if k=='steel':  # what the plate reflects: glare, bright sky, a hard dark horizon, warm green ground
                y=el[m];s=sh[m];lum=np.array([c[0]*.35+255*.65,c[0]*.93,c[1]*1.0,c[2]*.78,c[2]*1.02+GRASS*.12,c[2]*.84+GRASS*.07]);j=np.select([y>.78,y>.30,y>.06,y>-.07,y>-.55],[0,1,2,3,4],5);j=np.where((j==3)&(u[m]<14),4,j)
                dk=np.array([c[1]*.92,c[1]*.78,c[2]*1.05,c[2]*.62,c[2]*.82+GRASS*.06,c[2]*.66+GRASS*.05]);t=np.where(s[:,None],dk[j],lum[j]);e=bev[m]&(u[m]>15);t[e&~s&(dl[m]>.25)]=(255,255,252);t[e&s]=t[e&s]*.55+c[1]*.45
            else:
                s=sh[m];y=hl[m];hi=(y>.74)&~s;t=np.where(s[:,None],c[2],np.where(hi[:,None],c[0],c[1]));low=s&(N[m,1]<-.30);t[low]=c[2]*.92+GRASS*.09;e=bev[m]&(u[m]>15);t[e&~s]=c[0]*.90+COOL*.12;t[e&s&~low]=c[1]*.75+c[2]*.25
                r_=rim[m];t[r_&~s]=c[0]*.5+COOL*.5;t[r_&s]=c[0]*.62+COOL*.28
            so,sc=soot[m],scr[m]
            if k=='steel': t=np.where((so==1)[:,None],t*.52+SOOT*.40,np.where((so==2)[:,None],t*.22+SOOT*.78,t));t[sc==2]=np.minimum(t[sc==2]*1.3+30,255);t[sc==1]=c[2]*.42
            else: t=np.where((so==1)[:,None],t*.62+SOOT*.24,np.where((so==2)[:,None],t*.40+SOOT*.30,t));t[sc==1]=INK*.8;t[sc==2]=c[0]*.6+np.array((168,166,170),F)*.4
            rgb[m]=t
    # ---- light given off: hot heart, coloured rim, and two flat steps of warmth on the plates around it
    if flat is not None: rgb[:]=flat[0]
    elif gm.any():
        gf=full(gm);gi=cv2.distanceTransform((gf>0).astype(np.uint8),cv2.DIST_L2,5);mx=cv2.dilate(gi,np.ones((3,3),np.uint8),iterations=int(5*K)).ravel()[ix];gi=gi.ravel()[ix]
        for (wh,z),(c,b,p_) in pals.items():
            m=np.flatnonzero((who==wh)&(zone==z));hot=gi[m]>np.minimum(1.9*wt[m]+.6,.45*mx[m]);core=gi[m]>7*wt[m];rgb[m[hot]]=c[2]*(1-b)+c[0]*b;rgb[m[core]]=c[2]*(1-b)+(c[0]*.35+np.array((255,252,238),F)*.65)*b
        f=4;sz=(w//f+1,h//f+1);dn=lambda v:cv2.resize(v,sz,interpolation=cv2.INTER_AREA);w0=dn(gf);sg=max(1.5,min(.24*uf,26)*K/f);bl=lambda v:cv2.GaussianBlur(v,(0,0),sg);E=bl(w0);col=bl(dn(full(glow*(gm>0)[:,None])))/(E[...,None]+1e-4);zg=bl(dn(full(gm*Z)))/(E+1e-4);hg=bl(dn(full(gm*who.astype(F))))/(E+1e-4);U=lambda v:cv2.resize(v,(w,h),interpolation=cv2.INTER_LINEAR).reshape((h*w,)+v.shape[2:])[ix]
        e=U(E);dd=Z-U(zg);ok=(gm==0)&(dd>-.9)&(dd<1.7)&(np.abs(U(hg)-who)<.4);s1,s2=ok&(e>.07),ok&(e>.21);k=np.where(s2,.36,np.where(s1,.15,0)).astype(F)[:,None];cg=np.clip(U(col),0,255);rgb=rgb*(1-k)+cg*k
    # ---- lines
    O=stroke(ro);M=stroke(rm);T=stroke(rc);gl=(full(gm)>0);T*=~gl;E=INK if flat is None else np.array(flat[1],F)
    if flat is not None: O=np.maximum(O,stroke(ro*1.7));M=stroke(rm*1.5)
    pic=full(rgb)
    if flat is None: pic=pic*(1-.62*T[...,None])+INK*.62*T[...,None]
    else: pic=pic*(1-T[...,None])+E*T[...,None]
    k=np.maximum(M,O)[...,None];pic=pic*(1-k)+E*k;hz=getattr(S,'haze',None)
    if hz is not None and flat is None: pic=pic*(1-hz[0])+np.array(hz[1],F)*hz[0]
    alpha=np.maximum(al.astype(F),O);out[C]=np.dstack([pic*alpha[...,None],alpha*255])
    if flat is None: S.glow[C]=full(glow)*(1-k)
    return out
