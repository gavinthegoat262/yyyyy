"""Paint-over: turns the Blender data passes into flat, brushed, inked background plates.
usage: python bgpost.py shot [shot ...] -> tex/plate_<shot>.jpg"""
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import sys,json,numpy as np,cv2,OpenEXR
J=json.load(open('build/cams.json'));C={s['k']:s for s in J['shots']};co=np.array([p for p in J['coast'] if -28<p[1]<44]);co=co[np.argsort(co[:,1])]
cz=np.concatenate([[-190,-140,-100,-70,-50,-38],co[:,1],[60,90,140,190]]);cx=np.concatenate([[-120,-80,-46,-24,-9,1],co[:,0],[17,14,24,20]]);edge=lambda z:np.interp(z,cz,cx)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],np.float32)
def ramp(t,st): p=[s[0] for s in st];c=np.array([H(s[1]) for s in st]);t=np.clip(t,0,1);return np.stack([np.interp(t,p,c[:,k]) for k in range(3)],-1).astype(np.float32)
def vn(x,y,s=0):
    x=x+s*17.3;y=y-s*9.1;i=np.floor(x);j=np.floor(y);f=x-i;g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);h=lambda a,b:(np.sin(np.mod(a*127.1+b*311.7+s*3.1,6283.1853))*43758.5453)%1
    return ((h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g).astype(np.float32)
def fbm(x,y,s=0,o=4): return sum(vn(x*2**k,y*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def kuwahara(im,r,q=7):
    """eight-sector brush filter: each pixel takes the calmest neighbouring stroke"""
    g=im.mean(-1);num=0;den=0;n=2*r+1;yy,xx=np.mgrid[-r:r+1,-r:r+1];a=np.arctan2(yy,xx);d=np.hypot(xx,yy)
    for k in range(8):
        w=np.maximum(0,np.cos(np.clip((a-k*np.pi/4+np.pi)%(2*np.pi)-np.pi,-np.pi/2,np.pi/2))-.45)*(d<=r)*np.exp(-(d/r)**2*1.2);w[r,r]=.3;w=(w/w.sum()).astype(np.float32);m=cv2.filter2D(im,-1,w);v=cv2.filter2D(g*g,-1,w)-cv2.filter2D(g,-1,w)**2;s=1/(1+(np.sqrt(np.maximum(v,0))*60)**q);num=num+m*s[...,None];den=den+s
    return num/(den[...,None]+1e-9)
def load(k):
    o={}
    for p in OpenEXR.File(f'build/plates/{k}.exr').parts:
        c={n.split('.')[-1]:np.asarray(v.pixels,np.float32) for n,v in p.channels.items()}
        o[p.name()]=np.stack([c[k] for k in 'XYZ'],-1) if 'Z' in c else next(iter(c.values()))
    return o
def run(k):
    S=C[k];P=load(k);names=list(P);get=lambda s:next(P[n] for n in names if s in n)
    comb=get('Combined');A=comb[...,3];h,w=A.shape;pos=get('Position')[...,:3];nor=get('Normal')[...,:3];alb=get('Diffuse Color')[...,:3];ID=np.rint(get('Index') if any('Index' in n for n in names) else 0)
    ID=ID[...,0] if ID.ndim==3 else ID
    raw=get('Index');raw=raw[...,0] if raw.ndim==3 else raw;ok=np.abs(raw-ID)<.02;ID=np.where(ok,ID,cv2.dilate((ID*ok).astype(np.float32),np.ones((3,3))));pos0=get('Position')
    ID=np.where(np.linalg.norm(pos0,axis=-1)>700,5,ID);X,Y,Z=pos[...,0],pos[...,2],-pos[...,1];q=w/2400
    u,v=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2);f,rx,ry=(np.array(S[n],np.float32) for n in('f','x','y'));D=f+rx*(u*S['tx'])[...,None]+ry*(v*S['ty'])[...,None];D=(D/np.linalg.norm(D,axis=-1,keepdims=True)).astype(np.float32);p0=np.array(S['P'])
    solid=A>.5;lum=(comb[...,:3]/np.maximum(alb,.02)).mean(-1);lum=np.where(solid,lum,0)
    # ---- sky: pale cyan, brushed, whitening into the horizon
    el=D[...,1];az=np.arctan2(D[...,0],-D[...,2]);br=fbm(az*5+el*3,el*26,3,4)
    sky=ramp(np.clip(el,0,1)**.60*1.25,[(0,'#cfe6ec'),(.14,'#aed6e6'),(.34,'#93c6e0'),(.62,'#80b9da'),(1,'#69a9d1')])
    def dens(u,v,O=4):
        wx=(fbm(u*1.3,v*1.3,5,3)-.5)*.35;wy=(fbm(u*1.3,v*1.3,9,3)-.5)*.3;n=0;a=.5;fu,fv=u+wx,v+wy
        for o in range(O): n=n+a*np.abs(2*vn(fu,fv,12+o)-1)**.8*1.12;a*=.50;fu,fv=fu*2.07+3.1,fv*2.07+1.7
        cov=fbm(u*.62,v*.8,31,2);return n*.62+cov*1.25-1.02+.22*sm(.34,.05,np.clip(el,0,1))-.16*sm(.30,.8,el)
    cu,cv_=az*2.7,el*7.6;d0=dens(cu,cv_);s0=dens(cu,cv_,2);d1=dens(cu-.10,cv_+.36,2);a=sm(.017,.029,d0)*sm(-.005,.02,el);nc,lab,st,_=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8),connectivity=8);ce=np.array([el[min(h-1,int(c[1])),min(w-1,int(c[0]))] for c in _]);keep=(st[:,4]>.006*w*h)&(ce<.27);keep[0]=False;km=cv2.dilate(keep[lab].astype(np.float32),np.ones((5,5)));a=(a*km).astype(np.float32);lt=np.clip(.60+(s0-d1)*2.1,0,1)
    lt=.55+.45*sm(.476,.486,cv2.GaussianBlur(lt.astype(np.float32),(0,0),4*q));ccol=ramp(lt,[(0,'#6f93b8'),(.28,'#93b1cd'),(.5,'#c2d5e3'),(.68,'#eef3f3'),(1,'#fffdf4')]);ccol=ccol*(1-.12*sm(.14,.0,el)[...,None])+H('#c5dcea')*.12*sm(.14,.0,el)[...,None]
    sky=sky*(1-a[...,None])+ccol*a[...,None];wis=sm(.55,.82,fbm(az*2.2+el*3,el*15-az*1.6,7,5))*sm(.1,.35,el)*.08*(1-a);sky=sky*(1-wis[...,None])+H('#e6f0f6')*wis[...,None]
    img=sky.astype(np.float32)
    # ---- sea: long flat strokes, foam at the rocks
    below=(D[...,1]<-1e-4);t=np.where(below,(-13-p0[1])/np.minimum(D[...,1],-1e-4),0);sx=p0[0]+D[...,0]*t;sz=p0[2]+D[...,2]*t;dist=t
    if (below&~solid).any():
        c=ramp(np.log10(np.maximum(dist,8)/8)/2.1,[(0,'#256690'),(.22,'#2f789f'),(.48,'#4993b6'),(.75,'#7ab6cf'),(1,'#b4d8e4')]);fade=np.clip(q*w/(dist*S['tx'])*.9,0,1)
        fh=np.array([f[0],f[2]]);fh=fh/np.linalg.norm(fh);wx,wz=sx,sz;ex,ey=sx-p0[0],sz-p0[2];sx=-ex*fh[1]+ey*fh[0]+500;sz=ex*fh[0]+ey*fh[1]+500;big=fbm(sx/46,sz/20,21,3);c=c*(1+.12*(sm(.35,.65,big)-.5))[...,None];sc=np.maximum(1,dist/42)
        for lvl,(a,b,amt,col) in enumerate(((14.,3.4,.12,'#1c527a'),(3.1,.8,.0,'#215c86'),(9.,1.3,.07,'#8cc4d8'))):
            o=2**np.floor(np.log2(sc));fr=np.log2(sc)-np.floor(np.log2(sc));N=lambda z:fbm(sx/(a*z)+.35*np.sin(sz/(5*z)),sz/(b*z),25+lvl,3);s=N(o)*(1-fr)+N(o*2)*fr;m=sm(.57,.60,s)*amt*(1-sm(60,260,dist));c=c*(1-m[...,None])+H(col)*m[...,None]
        gx_,gz_=sx,sz;sx,sz=wx,wz;dc=sx-edge(sz)-2.0;wob=dc+(fbm(sx/3.4,sz/3.4,31,2)-.5)*2.6;fo=np.maximum(sm(1.6,1.3,wob),np.maximum(sm(.34,.22,np.abs(wob-3.0+.5*np.sin(sz)))*.75,sm(.22,.12,np.abs(wob-5.2+.7*np.sin(sz*.7)))*.45))*(np.abs(sz)<120)*sm(.40,.50,fbm(sx/1.3,sz/1.3,35,3)+.12*(wob<1.2));c=c*(1-fo[...,None]*.9)+H('#edf6f3')*fo[...,None]*.9
        sx,sz=gx_,gz_;gl=sm(.695,.715,fbm(sx/(2.6*sc),sz/(.62*sc),41,3))*sm(.42,.62,fbm(sx/60,sz/34,43,2))*.75*(1-sm(70,220,dist));c=c*(1-gl[...,None])+H('#e6f3f1')*gl[...,None]
        m=(below&~solid)[...,None];img=np.where(m,c,img)
    # ---- land and rock: albedo in three flat light steps with cool shadows and warm lights
    al=np.power(np.clip(alb/np.maximum(A,.35)[...,None],0,1),1/2.2);gb=np.isin(ID,(1,2));bd=fbm(X/13,Z/9,95,3);bc=ramp(sm(.46,.53,bd)*.5+sm(.62,.67,bd)*.5,[(0,'#689f42'),(.5,'#73aa3a'),(1,'#7fb545')]);al=np.where(gb[...,None],bc+(al-bc)*.07,al);rk=np.isin(ID,(4,6))[...,None];al=np.where(rk,al*.0+np.where((cv2.GaussianBlur(al[...,1]-al[...,0],(0,0),3*q)>.03)[...,None],np.array([.45,.62,.27],np.float32)*.45,np.array([.68,.62,.55],np.float32)*.45)+np.array([.68,.62,.55],np.float32)*.55,al);dr=fbm(X*1.7+Z*.6,Z*1.7+Y*2.3,51,3)-.5;L=cv2.GaussianBlur(lum,(0,0),1.2*q) if q>.3 else lum
    step=lambda x,a,s=.045:sm(a-s,a+s,x);Lj=L+dr*.05;sc_=(X*.55+Z)+.05*np.abs(((Y*.21+.2)%1)-.5)*2;hh=lambda c,s:(np.sin(np.floor(c)*127.1+s)*43758.5453)%1;LR=cv2.GaussianBlur(np.where((ID==4)|(ID==6),lum,.8).astype(np.float32),(0,0),7*q);cl_=np.floor(sc_*.62);rw=np.floor(Y*.26+hh(cl_,1.)*3);bk=hh(cl_*7+rw*13,3.);tone=.66+.15*(bk>.33)+.15*(bk>.62)
    rock=(ID==4)|(ID==6);toneG=.60+.22*step(Lj,.40,.10)+.20*step(Lj,.78,.12);toneG=np.where((ID==2)|(ID==3),np.maximum(toneG,.93),toneG);sh_=fbm(X/19+3,Z/13,91,4);cs=sm(.47,.53,sh_)*sm(6,16,np.hypot(X,Z));fine=fbm(X*2.6,Z*5.2,93,3)-.5;tn=(np.where(rock,tone,toneG*(1+fine*.0))*np.where(ID==8,1,1-.27*cs))[...,None];cool=np.array([.84,.96,1.12],np.float32);warm=np.array([1.05,1.02,.93],np.float32);mix=np.clip((tn-.55)/.45,0,1)
    land=al*tn*(cool*(1-mix)+warm*mix);gr=np.isin(ID,(1,2,7))[...,None];land=np.where(gr,land+(land.mean(-1,keepdims=True)-land)*.13,land)*np.where(gr,.96,1);land=np.clip(land,0,1)
    cl=ID==5;ct=sm(.35,1.15,cv2.GaussianBlur(lum,(0,0),5*q))+(fbm(az*40,el*60,61,3)-.5)*.22;cc=ramp(ct,[(0,'#b9d3de'),(.35,'#cfe2e6'),(.6,'#e9f1ee'),(1,'#fdfcf5')]);land=np.where(cl[...,None],cc,land)
    dep=np.linalg.norm(pos-np.array([p0[0],-p0[2],p0[1]]),axis=-1);hz=np.where(cl,.22,1-np.exp(-np.maximum(dep-30,0)/420))*np.where(ID==8,.55,1);hc=H('#8fbbd8');land=land*(1-hz[...,None]*.92)+hc*hz[...,None]*.92
    Ae=np.where(cl,solid,np.clip(A,0,1))[...,None];img=(land*Ae+img*(1-Ae)).astype(np.float32)
    img=np.where((cl|~solid)[...,None]&(el>0)[...,None],sky,img).astype(np.float32)
    # ---- brush: broad for sky and far, tighter for near grass
    r=max(2,int(round(3*q)));a=kuwahara(img,r);b=kuwahara(a,max(2,int(round(7*q))));near=np.where(solid&~cl&~rock,sm(46,10,dep),0);near=cv2.GaussianBlur(near.astype(np.float32),(0,0),4*q)[...,None];img=b*(1-near)+a*near
    fl=(ID==3)&(dep<38);fs=cv2.GaussianBlur(fl.astype(np.float32),(0,0),.6)[...,None];img=img*(1-fs)+land*fs
    # dry brush grain
    gy,gx=np.mgrid[0:h,0:w].astype(np.float32);g=vn(gx/(26*q)+gy/(90*q),gy/(2.6*q),71)*.6+vn(gx/(9*q),gy/(1.7*q),73)*.4;img*=(1+(g-.5)*.012*np.where(solid&~cl,1,0))[...,None]
    # ---- ink: thin warm lines where rock breaks, none on the soft land
    n1=cv2.GaussianBlur(nor,(0,0),.7);e=np.zeros((h,w),np.float32);s=max(1,int(round(1.0*q)))
    for dx,dy in((s,0),(0,s),(s,s),(s,-s)): R=lambda m:np.roll(np.roll(m,dx,1),dy,0);e=np.maximum(e,1-(n1*R(n1)).sum(-1)/np.maximum(np.linalg.norm(n1,axis=-1)*np.linalg.norm(R(n1),axis=-1),.2))
    dd=np.maximum(np.abs(dep-np.roll(dep,s,1)),np.abs(dep-np.roll(dep,s,0)))/np.maximum(dep,1);ink=np.maximum(sm(.30,.62,e),sm(.03,.07,dd))*rock*(1-sm(60,260,dep));ink=cv2.GaussianBlur(ink.astype(np.float32),(0,0),.55*q+.3)*np.where(vn(gx/(60*q),gy/(60*q),81)>.30,1,.2)*.0
    img=img*(1-ink[...,None])+H('#3a2c28')*ink[...,None]
    sil=(solid&~cl&(ID!=8)).astype(np.float32);se=np.clip(np.abs(sil-cv2.GaussianBlur(sil,(0,0),1.1*q))*2.2,0,1)*sil*(1-sm(35,130,dep))*.2;img=img*(1-se[...,None])+H('#46552f')*se[...,None]
    cv2.imwrite(f'tex/plate_{k}.jpg',(np.clip(img,0,1)[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95]);print(k,w,h)
if __name__=='__main__':
    for k in sys.argv[1:] or C: run(k)
