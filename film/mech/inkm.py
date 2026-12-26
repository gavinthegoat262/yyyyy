"""Inks the mechs: flat planes in two or three hard tones, chrome bands on bright steel, clean thick-and-thin outlines, glowing seams.
ZONES in a design module: {id: dict(kind='matte'|'steel'|'dark'|'glow', col=(light, mid, dark) hex, group='core'|'eyes'|None)}"""
import numpy as np,cv2
INK=np.array([26,19,24],np.float32)
hexc=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(1,int(r)),)*2)
def despeck(m,al,k):
    """drop shadow specks and slivers so every tone is one clean shape"""
    for pol in(1,0):
        q=((m==bool(pol))&al).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(q,connectivity=4);b=np.flatnonzero(st[:,4]<k);b=b[b>0]
        if len(b): t=np.zeros(n,bool);t[b]=True;m[t[lb]]=not pol
    return m
def ink(S,d,A,sun,lw=1.,flat=None):
    """d: data pictures from Stage.shoot. returns premultiplied RGBA; S.glow holds the light given off (RGB float, same size), S.shadow the ground shadow"""
    K=S.w/1920;N,I,Z=d['N'][...,:3],d['I'],d['Depth.Z'];al=d['Combined'][...,3]>.5;gr=al&(I[...,1]>50);al&=~gr;h,w=al.shape;L=np.array(sun,float);L/=np.linalg.norm(L)
    n=N/(np.linalg.norm(N,axis=-1,keepdims=True)+1e-9);lit=d['Diffuse Direct'][...,0]>1e-4;S.shadow=(cv2.GaussianBlur((gr&~lit).astype(np.float32),(0,0),3*K)>.42).astype(np.float32)
    who=np.where(al,np.round(I[...,1]),0).astype(int);zone=np.where(al,np.round(I[...,0]),0).astype(int);part=np.where(al,np.round(I[...,2]),-1).astype(int)
    X,Y=np.meshgrid((np.arange(w)+.5-w/2)/S.foc,-(np.arange(h)+.5-h/2)/S.foc);V=np.dstack([X,Y,-np.ones_like(X)]);V/=np.linalg.norm(V,axis=-1,keepdims=True);nv=n@S.view.T;fl=(nv*V).sum(-1)>0;n=np.where(fl[...,None],-n,n);nv=np.where(fl[...,None],-nv,nv)
    dl=n@L.astype(np.float32);r=(V-2*(nv*V).sum(-1,keepdims=True)*nv)@S.view;rgb=np.zeros((h,w,3),np.float32);glow=np.zeros((h,w,3),np.float32);big=(w*.006)**2
    cast=cv2.GaussianBlur((al&~lit&(dl>.05)).astype(np.float32),(0,0),2.5*K)>.5;sh=despeck((dl<.12)|cast,al,big);hi=despeck((dl>.80)&~sh,al,big)
    for a in A:
        for z,q in a.zones.items():
            m=(who==a.who)&(zone==z)
            if not m.any(): continue
            c=[hexc(x) for x in q['col']];k=q['kind']
            if k=='glow':
                g=q.get('group');p=(a.eyes if g=='eyes' else a.power)*a.glow.get(z,1.);b=min(p,1.);rgb[m]=c[2]*(1-b)+c[0]*b;glow[m]=c[1]*p
            elif k=='steel':  # what the plate reflects: bright sky above, a hard dark horizon, warm ground below
                y=r[...,1];t=np.where(y[...,None]>.42,c[0],np.where(y[...,None]>.02,c[1],np.where(y[...,None]>-.30,c[2],c[1]*.9)));t=np.where((sh)[...,None],np.where(y[...,None]>.35,c[1]*.82,c[2]),t);rgb[m]=t[m]
            else: rgb[m]=np.where(sh[m][:,None],c[2],np.where(hi[m][:,None],c[0],c[1]))
    if flat is not None: rgb[al]=flat[0];glow[:]=0
    out=np.zeros((h,w),np.uint8);inn=out.copy();fine=out.copy();Zf=np.where(al,Z,1e4)
    for ax in(0,1):
        s0=(slice(None,-1),slice(None)) if ax==0 else (slice(None),slice(None,-1));s1=(slice(1,None),slice(None)) if ax==0 else (slice(None),slice(1,None));dz=np.abs(Zf[s0]-Zf[s1]);pd=part[s0]!=part[s1]
        o=(who[s0]!=who[s1])|(dz>1.1);out[s0]|=o;i=pd&~o;inn[s0]|=i&((dz>.10)|(zone[s0]!=zone[s1]));fine[s0]|=~o&~pd&al[s0]&((n[s0]*n[s1]).sum(-1)<.80)|(i&(dz<=.10)&(zone[s0]==zone[s1]))
    f=1. if flat is None else 2.0;O=cv2.dilate(out,el(round(3.2*K*lw*f)));M=cv2.dilate(inn,el(round(2.2*K*lw*f)));T=cv2.dilate(fine,el(round(1.3*K*lw*f)));q=lambda x:cv2.GaussianBlur(x.astype(np.float32),(0,0),.8)
    gz=(glow.sum(-1)>0);kT=np.clip(q(T)*1.2,0,1)*.55*~gz;kM=np.clip(q(M)*1.4,0,1);kO=np.clip(q(O)*1.5,0,1);E=INK if flat is None else np.array(flat[1],np.float32)
    rgb=rgb*(1-kT[...,None])+(rgb*.30 if flat is None else E)*kT[...,None];k=np.maximum(kM,kO)[...,None];rgb=rgb*(1-k)+E*k;glow*=1-k;alpha=np.maximum(al.astype(np.float32),kO);S.glow=glow
    return np.dstack([rgb*alpha[...,None],alpha*255])
