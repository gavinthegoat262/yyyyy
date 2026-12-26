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
    ds,lb=cv2.distanceTransformWithLabels((~e).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);t=np.zeros(lb.max()+1,F);t[lb[e]]=rad[e];return cv2.GaussianBlur(np.clip(t[lb]+.55-ds,0,1),(3,3),.6)
def parts(a):
    """per part and per bone: centre at rest, size, and fixed random marks"""
    if not hasattr(a,'_ink'):
        n=len(a.K.info);unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
        def box(ids,n,seed):
            lo=np.full((n,3),1e9);hi=np.full((n,3),-1e9);np.minimum.at(lo,ids,a.mV);np.maximum.at(hi,ids,a.mV);bad=hi[:,0]<lo[:,0];lo[bad]=hi[bad]=0;r=np.random.RandomState(seed+a.who);e=(hi-lo)/2
            face=np.eye(3)[r.choice(3,(n,6),p=(.40,.16,.44))]*r.choice([-1,1],(n,6,1));face[...,2]=np.where((face[...,2]<0)&(r.uniform(size=(n,6))<.6),1,face[...,2]);nn=unit(face+r.normal(size=(n,6,3))*.22);t=unit(np.cross(nn,r.normal(size=(n,6,3))));o=r.uniform(-.62,.62,(n,6,3))
            return dict(c=((hi+lo)/2).astype(F),e=e,s=np.maximum(np.linalg.norm(e,axis=1),.05).astype(F),n=nn,t=t,b=np.cross(nn,t),o=(o*(1-np.abs(face))+face*.85)*e[:,None],u=r.uniform(size=(n,6,4)).astype(F))
        a._ink=box(a.mp,n,40);bone=np.array(a.pb);a._ink['bone']=box(bone[a.mp],int(bone.max())+1,77);nm={i:q['bone'] for i,q in zip(bone,a.K.info)};a._ink['bare']=np.array(['Head' in nm.get(i,'Hand') or 'Hand' in nm.get(i,'Hand') for i in range(int(bone.max())+1)]);ax=np.tile(np.eye(3),(n,1,1));ex=np.full((n,3),.05);cc=np.array(a._ink['c'],float)
        for k in range(n):
            v=a.mV[a.mp==k]
            if len(v)>3: cc[k]=v.mean(0);w_,U=np.linalg.eigh(np.cov((v-cc[k]).T));U=U[:,::-1].T;q=(v-cc[k])@U.T;cc[k]+=((q.max(0)+q.min(0))/2)@U;ax[k]=U;ex[k]=np.maximum((q.max(0)-q.min(0))/2,.03)
        a._ink.update(ax=ax,ex=ex,cc=cc.astype(F));a._ink['head']=np.array(['Head' in q['bone'] for q in a.K.info]);a._ink['crease']=np.array([i.get('crease',True)!=False for i in a.K.info])
    return a._ink
def marks(a,Rf,pf,lv,uf):
    """scorches and cuts fixed to the armour. Rf rest position and pf part (-1 = elsewhere) as pictures, lv damage level. returns soot 0..2, cut 0..2 (2 = bright lip)"""
    Q=parts(a);soot=np.zeros(pf.shape,np.uint8);scr=soot.copy();pb=np.append(np.array(a.pb),-1);bf=pb[pf];g=6;Rc=Rf[::g,::g];H,W=pf.shape;tri=lambda v:np.abs((v%1)*2-1)
    def spots(q,idf,j,on,d0,reach):  # each chosen plate: its window on screen and the flat frame of mark j
        idc=idf[::g,::g];seen=np.unique(idc)
        for k in seen[seen>=0]:
            if not on[k]: continue
            o=(q['c'][k]+q['o'][k,j]).astype(F);n,t,b=(q[x][k,j].astype(F) for x in 'ntb');s=q['s'][k];y,x=np.nonzero(idc==k);d=Rc[y,x]-o;h=((d*d).sum(1)<(reach*s)**2)&(np.abs(d@n)<d0*s*1.15)
            if not h.any(): continue
            y,x=y[h]*g,x[h]*g;w=(slice(max(0,y.min()-g),y.max()+2*g),slice(max(0,x.min()-g),x.max()+2*g));d=Rf[w]-o;yield k,w,(idf[w]==k)&(np.abs(d@n)<d0*s),d@t,d@b,s
    def star(j,keep,lo,hi):
        q=Q['bone'];on=(q['s']>.6)&(q['u'][:,j,0]<keep)&~Q['bare']
        for k,w,m,x,y,s in spots(q,bf,j,on,.55,1.):
            t=np.arctan2(y,x)/F(2*np.pi)+q['u'][k,j,1];f=(.62+.20*tri(t*2+.3)+.26*tri(t*7+q['u'][k,j,2])+.24*tri(t*13+.2)*tri(t*5+.1))*F((lo+(hi-lo)*q['u'][k,j,2])*min(s,2.4));r=np.hypot(x,y);soot[w][m&(r<f)&(soot[w]==0)]=1;soot[w][m&(r<f*.5)]=2
    def cut(q,idf,j,on,ln,wd,d0):
        for k,w,m,x,y,s in spots(q,idf,j,on,d0,1.3):
            x=x/F(ln*(.6+.6*q['u'][k,j,1])*s);t=F(wd*(.7+.7*q['u'][k,j,2])*min(s,2.2))*np.clip(np.minimum((x+1)*3.4,(1-x)*.62),0,1);y=y+F(.10*s)*x*x;m&=np.abs(x)<1;scr[w][m&(np.abs(y)<t)]=1;scr[w][m&(y>=t)&(y<t*1.8)&(scr[w]==0)]=2
    star(0,.42 if lv<2 else .75,.30,.46)
    if lv>1: star(1,.40,.24,.40)
    if uf>12:
        q=Q['bone'];cut(q,bf,2,(q['s']>.6)&(q['u'][:,2,0]<(.30 if lv<2 else .62))&~Q['bare'],.62,.020,.6)
        for j in range(3,4 if lv<2 else 5): cut(Q,pf,j,(Q['s']>.62)&(Q['u'][:,j,0]<(.22 if lv<2 else .36))&~Q['head'],.50,.022,.7)
    return soot,scr
def ink(S,d,A,sun,lw=1.,flat=None):
    """d: data pictures from Stage.shoot. returns premultiplied RGBA; S.glow holds the light given off (RGB float, same size), S.shadow the ground shadow"""
    K=S.w/1920;I0=d['I'];H,W=I0.shape[:2];L=np.array(sun,float);L/=np.linalg.norm(L);L=L.astype(F);a0=d['Combined'][...,3]>.5;gr=a0&(I0[...,1]>50);a0&=~gr;DD=d['Diffuse Direct'][...,0]
    S.shadow=np.zeros((H,W),F);S.glow=np.zeros((H,W,3),F);out=np.zeros((H,W,4),F)
    if gr.any(): q=gr&(DD<=.0525);S.shadow=(cv2.GaussianBlur(q.astype(F),(0,0),2.2*K)>.42).astype(F)
    if not a0.any(): return out
    yy=np.flatnonzero(a0.any(1));xx=np.flatnonzero(a0.any(0));g=int(16*K);y0,y1,x0,x1=max(0,yy[0]-g),min(H,yy[-1]+g+1),max(0,xx[0]-g),min(W,xx[-1]+g+1);C=(slice(y0,y1),slice(x0,x1))
    al=a0[C];h,w=al.shape;ix=np.flatnonzero(al.ravel());pk=lambda x:x[C].reshape((h*w,)+x.shape[2:]).take(ix,0)
    I=pk(I0);N=pk(d['N'])[:,:3].astype(F);Z=pk(d['Depth.Z']).astype(F);R=pk(d['R'])[:,:3].astype(F);D=pk(DD);who=np.rint(I[:,1]).astype(np.int32);zone=np.rint(I[:,0]).astype(np.int32);part=np.rint(I[:,2]).astype(np.int32)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;Vw=S.view.astype(F);X=((ix%w)+x0+.5-W/2).astype(F)/S.foc;Y=-((ix//w)+y0+.5-H/2).astype(F)/S.foc;q=np.stack([X,Y,-np.ones_like(X)],1).astype(F);nv=N@Vw.T;den=(nv*q).sum(1);s_=np.where(den>0,F(-1),F(1));N*=s_[:,None];nv*=s_[:,None];den*=s_
    full=lambda v,bg=0:(lambda o:(o.__setitem__(ix,v),o.reshape((h,w)+v.shape[1:]))[1])(np.full((h*w,)+v.shape[1:],bg,v.dtype))
    dl=N@L;cast=(dl>.05)&(D<np.maximum(.48*dl,.0525));u=S.foc/Z/K  # u: screen pixels (at 1920) per world unit
    uf=float(np.median(u));wt=np.clip((u/45)**.42,.52,1.55)*K*lw;wm=float(np.clip((uf/45)**.42,.52,1.55)*K*lw)
    # ---- shapes: every plate edge, sorted by how far apart the two sides are
    Zf=full(Z,F(1e4));pf=full(part,-1);wf=full(who,0);zf=full(zone,0);Nf=full(N);Rf=full(R) if flat is None and any(a.dmg>=1 for a in A) else None;safe=np.minimum(den,-.03);gx,gy=full(-Z*nv[:,0]/safe/S.foc),full(Z*nv[:,1]/safe/S.foc);uw=full(wt);uu=full(u.astype(F))
    ro=np.zeros((h,w),F);rm=ro.copy();rc=ro.copy();anyE=np.zeros((h,w),bool);cre=[]
    iz=cv2.resize(full((1/Z).astype(F)),(w//4+1,h//4+1),interpolation=cv2.INTER_AREA)*float(np.median(Z));iz=cv2.GaussianBlur(iz.astype(F),(0,0),max(1.,1.6*wm));ox,oy=-cv2.Sobel(iz,cv2.CV_32F,1,0),-cv2.Sobel(iz,cv2.CV_32F,0,1);sl=Vw@L;sl=sl[:2]/(np.linalg.norm(sl[:2])+1e-6);side=(ox*sl[0]-oy*sl[1])/(np.hypot(ox,oy)+1e-9)
    mw=max(a.who for a in A)+1;mp=max(len(a.K.info) for a in A);CR=np.ones((mw,mp),bool)
    for a in A: CR[a.who,:len(a.K.info)]=parts(a)['crease']
    for ax,gd in((0,gy),(1,gx)):
        s0=(slice(None,-1),slice(None)) if ax==0 else (slice(None),slice(None,-1));s1=(slice(1,None),slice(None)) if ax==0 else (slice(None),slice(1,None));A0,A1=al[s0],al[s1]
        dz=Zf[s1]-Zf[s0];jump=np.minimum(np.abs(dz-gd[s0]),np.abs(dz-gd[s1]));pd=(pf[s0]!=pf[s1])|(wf[s0]!=wf[s1]);dot=(Nf[s0]*Nf[s1]).sum(-1);cand=np.flatnonzero(((A0|A1)&(pd|(jump>.12)|(dot<.62))).ravel())
        yq,xq=cand//(A0.shape[1]),cand%(A0.shape[1]);p0=yq*w+xq;p1=p0+(w if ax==0 else 1);jp=jump.ravel()[cand];pq=pd.ravel()[cand];dq=dot.ravel()[cand];wh0,wh1=wf.ravel()[p0],wf.ravel()[p1];near=np.where(np.where(jp>.05,Zf.ravel()[p0]<=Zf.ravel()[p1],pf.ravel()[p0]>=pf.ravel()[p1]),p0,p1);anyE.ravel()[p0]=True;b=uw.ravel()[near];un=uu.ravel()[near];sd=np.clip(1-.34*side[np.minimum(near//w//4,side.shape[0]-1),np.minimum(near%w//4,side.shape[1]-1)],.62,1.36)
        o=wh0!=wh1;jp=np.where(pq,jp,jp-.5*np.maximum(np.abs(gd[s0].ravel()[cand]),np.abs(gd[s1].ravel()[cand]))-.12);m=~o&(pq|(jp>.12));k=np.clip((jp-.05)/.75,0,1);far=np.clip((jp-1.2)/3,0,1);sm=np.clip((un-15)/16,0,1)
        r=np.where(o,2.75*b*sd,0);np.maximum.at(ro.ravel(),near[o],r[o].astype(F))
        zd=zf.ravel()[p0]!=zf.ravel()[p1];r=b*((.40+.15*zd)*(1-k)*(.35+.65*sm)+k*(1.10+.95*far)*sd);keep=m&((jp>np.clip(3.2/un,.04,.4))|(un>26)|(zd&(un>14)));np.maximum.at(rm.ravel(),near[keep],r[keep].astype(F))
        c=~o&~m&(dq<.62)&CR[wh0,np.maximum(pf.ravel()[p0],0)]&(un>26);cre.append((p0[c],p1[c],b[c]*np.clip((un[c]-14)/18,.3,1)*(.28+.26*np.clip((.62-dq[c])/.6,0,1)),dq[c]))
    # faces too thin to deserve lines of their own (bevels) are told apart by tone instead
    lab=cv2.connectedComponents((al&~anyE).astype(np.uint8),connectivity=4,ltype=cv2.CV_32S);dt=cv2.distanceTransform((al&~anyE).astype(np.uint8),cv2.DIST_L2,3);tk=np.zeros(lab[0],bool);tk[lab[1][dt>4.2*wm]]=True;tk[0]=True;big=tk[lab[1]]
    grow=lambda m,k:cv2.dilate(m.astype(np.uint8),np.ones((k,k),np.uint8)).astype(bool);thin=grow(~big&al,3)&al
    for p0,p1,r,dq in cre:
        k=~(thin.ravel()[p0]|thin.ravel()[p1]);np.maximum.at(rc.ravel(),p0[k],r[k].astype(F))
    # ---- tones
    area=(20*K*np.clip(uf/45,.35,1.5))**2*.35;n=len(ix);rgb=np.zeros((n,3),F);glow=np.zeros((n,3),F);gm=np.zeros(n,F);soot=np.zeros(n,np.uint8);scr=soot.copy();fm=dl.copy();band=np.zeros(n,bool)
    kx,ky=int(round(sl[0]*2.8*wm)),int(round(6.8*wm));Zs=np.full((h,w),1e4,F);sx=kx
    ys0,ys1=(slice(ky,None),slice(None,h-ky));xs0,xs1=(slice(None,w-sx),slice(sx,None)) if sx>=0 else (slice(-sx,None),slice(None,w+sx));Zs[ys0,xs0]=Zf[ys1,xs1];Zs[:ky]=Zf[:1];up=(Zs-Zf).ravel()[ix];rim=(up>1.3)&(N[:,1]>-.55)&(uf>9)
    pals={}
    for a in A:
        q_=parts(a);G=a.MB[a.pb].transpose(0,2,1);i=np.flatnonzero(who==a.who)
        if not len(i): continue
        p=part[i];bn=np.array(a.pb);B=q_['bone'];Ll=(G@L);big_=q_['s']>.75;cf=np.where(big_[:,None],q_['cc'],B['c'][bn]).astype(F)
        ef=np.where(big_[:,None],1/np.maximum((q_['ax']*q_['ex'][...,None]).__abs__().sum(1),.15),1/np.maximum(B['e'][bn],.15))
        gl_=(Ll*ef).astype(F);t=np.einsum('ij,ij->i',R[i]-cf[p],gl_[p]);fm[i]=.50*dl[i]+.50*np.clip(t,-1.2,1.2)
        # one straight band of glare along the length of each form, on the side the light comes from
        ua=np.einsum('nij,nj->ni',a.MB[a.pb],q_['ax'][:,0]);zp=np.bincount(p,Z[i],len(bn));cn=np.maximum(np.bincount(p,minlength=len(bn)),1);qm=np.stack([np.bincount(p,q[i,k],len(bn)) for k in range(3)],1)/cn[:,None];vd=qm@Vw;wd=np.cross(ua,vd);wd/=np.linalg.norm(wd,axis=1,keepdims=True)+1e-9;wd*=np.where(wd@L<0,-1,1)[:,None]
        wl=(G@wd[...,None])[...,0];hw=np.sqrt(((np.einsum('nij,nj->ni',q_['ax'],wl)*q_['ex'])**2).sum(1))+1e-6;x=np.einsum('ij,ij->i',R[i]-q_['cc'][p],(wl/hw[:,None]).astype(F)[p]);y=np.einsum('ij,ij->i',R[i]-q_['cc'][p],(q_['ax'][:,0]/q_['ex'][:,:1]).astype(F)[p]);y=y+.22*x
        band[i]=(x>.22)&(x<.50)&(np.abs(y)<.80)&(q_['s']>.5)[p]&(hw*uf*K>5*wm)[p]
        if a.dmg>=1 and flat is None: v=marks(a,Rf,np.where(wf==a.who,pf,-1),a.dmg,uf);v=[np.where(despeck(x>0,al,24*K*K),np.maximum(x,1),0).ravel()[ix][i] for x in v];soot[i],scr[i]=v
    def join(m,sg):
        f=cv2.GaussianBlur(full(m.astype(F)),(0,0),sg);g=cv2.GaussianBlur(al.astype(F),(0,0),sg);return f>.5*g
    soft=np.zeros(mw,F)
    for a in A: soft[a.who]=.17 if sum(z['kind']=='matte' for z in a.zones.values())>2 else .08
    shp=(fm<soft[who])|(dl<-.35)|cast;shp=join(shp,1.5*wm);sh=despeck(shp,al,area*3).ravel()[ix]
    for a in A:
        i=np.flatnonzero(who==a.who)
        for z,zq in a.zones.items():
            m=i[zone[i]==z]
            if not len(m): continue
            c=[hexc(x) for x in zq['col']];k=zq['kind']
            if k=='glow':
                p_=(a.eyes if zq.get('group')=='eyes' else a.power)*a.glow.get(z,1.);b=min(max(p_,0),1.);rgb[m]=c[2]*(1-b)+c[1]*b;glow[m]=c[1]*p_;gm[m]=b;pals[(a.who,z)]=(c,b,p_);continue
            s=sh[m];r_=rim[m]
            if k=='steel':  # two flat tones, one straight band of glare, a glint on edges that face the light
                t=np.where(s[:,None],c[1]*.42+c[2]*.58+np.array((-4,0,8),F),c[0]*.62+c[1]*.38);t[band[m]&~s]=c[0]*.25+np.array((255,255,253),F)*.75;t[r_&~s]=(255,255,252);t[r_&s]=c[0]*.25+c[1]*.75
            else:  # one base, one hard shadow, a thin cool light on upper edges
                t=np.where(s[:,None],c[2],c[0]*.52+c[1]*.48);t[r_&~s]=c[0]*.45+COOL*.55;t[r_&s]=c[0]*.60+COOL*.25
            so,sc=soot[m],scr[m]
            if k=='steel': t=np.where((so==1)[:,None],t*.52+SOOT*.40,np.where((so==2)[:,None],t*.22+SOOT*.78,t));t[sc==2]=np.minimum(t[sc==2]*1.3+30,255);t[sc==1]=c[2]*.42
            else: t=np.where((so==1)[:,None],t*.62+SOOT*.24,np.where((so==2)[:,None],t*.40+SOOT*.30,t));t[sc==1]=INK*.8;t[sc==2]=c[0]*.6+np.array((168,166,170),F)*.4
            rgb[m]=t
    if flat is None:  # the limb nearer the lens comes forward, the far one drops back
        for a in A:
            i=np.flatnonzero((who==a.who)&(gm==0))
            if len(i)>50: lo_,hi_=np.percentile(Z[i],(4,96));g_=np.clip((Z[i]-lo_)/max(hi_-lo_,3.),0,1);rgb[i]*=(1.07-.27*np.round(np.clip((g_-.35)/.5,0,1)*3)/3).astype(F)[:,None]
    # ---- light given off: hot heart, coloured rim, and two flat steps of warmth on the plates around it
    if flat is not None: rgb[:]=flat[0]
    elif gm.any():
        gf=full(gm);gi=cv2.distanceTransform((gf>0).astype(np.uint8),cv2.DIST_L2,5);mx=cv2.dilate(gi,np.ones((3,3),np.uint8),iterations=int(5*K)).ravel()[ix];gi=gi.ravel()[ix]
        for (wh,z),(c,b,p_) in pals.items():
            m=np.flatnonzero((who==wh)&(zone==z));hot=gi[m]>np.minimum(1.9*wt[m]+.6,.45*mx[m]);core=gi[m]>7*wt[m];rgb[m[hot]]=c[2]*(1-b)+c[0]*b;rgb[m[core]]=c[2]*(1-b)+(c[0]*.35+np.array((255,252,238),F)*.65)*b
        f=4;sz=(w//f+1,h//f+1);dn=lambda v:cv2.resize(v,sz,interpolation=cv2.INTER_AREA);w0=dn(gf);sg=max(1.5,min(.24*uf,26)*K/f);bl=lambda v:cv2.GaussianBlur(v,(0,0),sg);E=bl(w0);col=bl(dn(full(glow*(gm>0)[:,None])))/(E[...,None]+1e-4);zg=bl(dn(full(gm*Z)))/(E+1e-4);hg=bl(dn(full(gm*who.astype(F))))/(E+1e-4);U=lambda v:cv2.resize(v,(w,h),interpolation=cv2.INTER_LINEAR).reshape((h*w,)+v.shape[2:])[ix]
        e=U(E);dd=Z-U(zg);ok=(gm==0)&(dd>-.9)&(dd<1.7)&(np.abs(U(hg)-who)<.4);s2=ok&(e>.19);u_=np.clip((e-.04)/.5,0,1);k=np.where(ok,.34*u_*u_*(3-2*u_),0).astype(F)[:,None];cg=np.clip(U(col),0,255);rgb=rgb*(1-k)+cg*k
    # ---- lines
    O=stroke(ro);M=stroke(rm);T=stroke(rc);gl=(full(gm)>0);T*=~gl;E=INK if flat is None else np.array(flat[1],F)
    if flat is not None: O=np.maximum(O,stroke(ro*1.7));M=stroke(rm*1.5)
    pic=full(rgb)
    if flat is None: pic=pic*(1-.62*T[...,None])+INK*.62*T[...,None]
    else: pic=pic*(1-T[...,None])+E*T[...,None]
    k=np.maximum(M,O)[...,None];pic=pic*(1-k)+E*k;hz=getattr(S,'haze',None)
    if hz is not None and flat is None: pic=pic*(1-hz[0])+np.array(hz[1],F)*hz[0]
    alpha=np.maximum(al.astype(F),O);out[C]=np.dstack([pic*alpha[...,None],alpha*255])
    if flat is None: S.glow[C]=full(glow)*(1-k)*.55  # the light should stay crisp: only a little is handed on for bloom
    return out
