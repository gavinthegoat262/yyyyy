"""Paints the background plates (clouds, trees, ground, headland, rock) into tex/"""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as gf,zoom,map_coordinates
from scipy.spatial import cKDTree
from multiprocessing import Pool
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def noise(h,w,s,rs,wrap=False,oct=4):
    o=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(oct):
        c=max(2,int(np.ceil(w/s))+1);r=max(2,int(np.ceil(h/s))+1);g=rs.rand(r+3,c+3).astype(np.float32)
        if wrap: g[:,-3:]=g[:,:3]
        yy=np.linspace(1,r+1,h,dtype=np.float32);xx=np.linspace(0,c,w,dtype=np.float32)
        y0=yy.astype(int).clip(0,r+1);x0=xx.astype(int).clip(0,c+1);fy=yy-y0;fx=xx-x0;fy=(fy*fy*(3-2*fy))[:,None];fx=fx*fx*(3-2*fx)
        o+=a*((g[y0][:,x0]*(1-fx)+g[y0][:,x0+1]*fx)*(1-fy)+(g[y0+1][:,x0]*(1-fx)+g[y0+1][:,x0+1]*fx)*fy);t+=a;a*=.5;s/=2
    return o/t
def ramp(v,st):
    xs=[s for s,_ in st];return np.stack([np.interp(v,xs,[hx(c)[k] for _,c in st]) for k in range(3)],-1).astype(np.float32)
def save(a,n): Image.fromarray(a.clip(0,255).astype(np.uint8)).save('tex/'+n)
def soft3(im,k): return np.stack([gf(im[...,i],k) for i in range(im.shape[-1])],-1)
def leaf(H,W,rs,sz=(5,13)):
    """field of overlapping brush dabs, 0..1: gives foliage its hand-painted edges"""
    im=Image.new('L',(W,H),128);D=ImageDraw.Draw(im)
    for i in range(int(H*W/70)):
        x,y=rs.randint(-10,W+10),rs.randint(-10,H+10);w=rs.uniform(*sz);h=w*rs.uniform(.45,.75);t=rs.uniform(-.9,.9);c,q=np.cos(t),np.sin(t);D.polygon([(x+w*u*c-h*v*q,y+w*u*q+h*v*c) for u,v in((-1,0),(-.4,-.8),(.4,-.7),(1,0),(.4,.8),(-.5,.7))],fill=int(rs.randint(0,256)))
    return gf(np.asarray(im).astype(np.float32)/255,.7)
def sky():
    W,H=8192,2048;rs=np.random.RandomState(12);y=np.linspace(0,1,H)[:,None]
    img=np.broadcast_to(ramp(y,[(0,'#4f9ed6'),(.45,'#79bbe3'),(.78,'#a6d3ea'),(1,'#d6e8ea')]),(H,W,3)).copy()
    def cloud(cx,base,w,hgt,seed,op):
        nonlocal img
        r=np.random.RandomState(seed);pw,ph=int(w*1.6),int(hgt*1.7);X,Y=np.meshgrid(np.arange(pw,dtype=np.float32),np.arange(ph,dtype=np.float32));bx,by=pw/2,ph*.84;F=np.full((ph,pw),-9.,np.float32);S=np.zeros((ph,pw),np.float32)
        lob=[(r.uniform(-.36,.36)*w,r.uniform(.45,1)) for _ in range(4)];env=lambda x:max(k*np.exp(-((x-l)/(w*.15))**2) for l,k in lob)*max(0,1-(abs(x)/(w*.6))**4)
        pf=[]
        for i in range(70):
            x=r.uniform(-.55,.55)*w;e=max(env(x),.12)*hgt;yy=e*r.uniform(.15,1);pf.append((bx+x,by-yy*.8,hgt*r.uniform(.11,.27)*(1.1-.45*yy/hgt)))
        pf.sort(key=lambda p:p[1])
        for px,py,R in pf:
            f=1-np.hypot(X-px,(Y-py)*1.12)/R;S=np.where(f>-.02,S*(1-np.clip(f*9+.2,0,1))+(np.clip(.62-(Y-py)/R*.42-(X-px)/R*.30,0,1))*np.clip(f*9+.2,0,1),S);F=np.maximum(F,f)
        n=noise(ph,pw,60,r)-.5;n2=noise(ph,pw,60,r)-.5;co=[Y+n*hgt*.16,X+n2*hgt*.16];F=map_coordinates(F,co,order=1,cval=-9);S=map_coordinates(gf(S,hgt*.022),co,order=1)
        ed=noise(ph,pw,190,r);al=np.clip(F*(3+9*np.clip((by-hgt*.3-Y)/hgt+.4,0,1)*ed*1.6)+.15,0,1)*np.clip((by+hgt*.05-Y+n*hgt*.3)/(hgt*.34),0,1)
        v=np.clip((by-Y)/hgt,0,1);t=np.clip((S+v*.28-.5)/.26,0,1)[...,None];c=hx('#bcd3e2')*(1-t)+hx('#fbfaf4')*t;al=(al*op)[...,None]
        X0=int(cx-pw/2);Y0=int(base-by);y0,y1=max(0,Y0),min(H,Y0+ph);idx=(X0+np.arange(pw))%W;q=slice(y0-Y0,y1-Y0)
        if y1>y0: img[y0:y1,idx]=img[y0:y1,idx]*(1-al[q])+c[q]*al[q]
    k=0
    for base,sz,n,op in((1990,(520,110),13,.55),(1880,(1350,430),5,.85)):
        for i in range(n): k+=1;cloud((i+rs.uniform(-.3,.3))*W/n+260*(k%4),base+rs.uniform(-50,20),sz[0]*rs.uniform(.6,1.4),sz[1]*rs.uniform(.6,1.35),k+20,op)
    a=noise(H,W,1100,rs,True);st=zoom(noise(H,W//8,40,rs,True,5),(1,8),order=1);m=np.clip((a-.45)*3,0,1)*np.clip((st-.46)*3.2,0,1)*.6*(1-y*.7);img=img*(1-m[...,None])+hx('#eef5f6')*m[...,None]
    save(img,'sky.png')
def wall(n,seed,H,W,tall,lobew,haze,taper):
    """one painted strip of trees: tall egg-shaped leaf masses, sunlit at upper left, sinking into dark green"""
    rs=np.random.RandomState(seed);L=leaf(H,W,rs);n1=noise(H,W,40,rs)-.5;X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));img=np.zeros((H,W,3),np.float32);A=np.zeros((H,W),np.float32)
    env=lambda x:(np.clip((W-x)/(W*taper),0,1)**.55 if taper else 1);lobes=[];x=-40
    while x<W+40:
        rd=rs.rand()<.4;th=tall*H*(rs.uniform(.42,.7) if rd else rs.uniform(.7,1))*env(x);tw=lobew*(rs.uniform(1.5,2.3) if rd else rs.uniform(.8,1.2))
        if th>H*.1:
            tone=rs.uniform(-1,1)
            for j in range(rs.randint(8,13)):
                v=rs.uniform(.12,1)**.8;hw=tw*(.35+.75*np.sin(np.pi*min(1,.22+v*.72)));sz=tw*rs.uniform(.42,.7)*(1.12-.35*v);h=sz*rs.uniform(1.15,1.75);lobes.append((x+rs.uniform(-.75,.75)*hw,H-th*v+h*.75,sz,h,v,tone))
            lobes.append((x,H-th*.32,tw*1.05,th*.42,.1,tone))
        x+=tw*rs.uniform(1.15,1.9)
    lobes.sort(key=lambda l:l[1]+l[3]*.5+rs.uniform(-40,40))
    for cx,cy,w,h,v,tone in lobes:
        pw=rs.uniform(.45,1.12)*(.7+.4*v)
        x0,x1,y0,y1=int(max(0,cx-w*1.4)),int(min(W,cx+w*1.4)),int(max(0,cy-h*1.35)),int(min(H,cy+h*1.5))
        if x1<=x0 or y1<=y0: continue
        sl=(slice(y0,y1),slice(x0,x1));u=(X[sl]-cx)/w;q=(Y[sl]-cy)/h;d=np.sqrt(u*u*np.where(q<0,1+.5*q*q,1)+q*q);l=L[sl]-.5;m=np.clip((1-d+l*.34+n1[sl]*.5)/.05,0,1);m*=np.clip((1.25-q)/.5,0,1)
        lt=pw*np.exp(-(((u+.30)/.62)**2+((q+.42)/.55)**2))*1.12+l*.42*np.clip(1.1-abs(d-.55)*1.2,0,1)+n1[sl]*.35
        gy=np.clip((H-Y[sl])/(tall*H),0,1);dk=ramp(gy,[(0,'#1d3a24'),(.35,'#2c4f2e'),(.75,'#44684a'),(1,'#577a5e')]);md=ramp(gy,[(0,'#2c5230'),(.35,'#47703a'),(.75,'#67895a'),(1,'#7b9a72')]);hi=(hx('#9fbb66') if tone>0 else hx('#93b878'))*(1)+0
        hiy=hi[None,None]*np.clip(.74+gy*.4,0,1.05)[...,None];s1=np.clip((lt-.18)/.34,0,1)[...,None];s2=np.clip((lt-.62)/.30,0,1)[...,None];c=dk*(1-s1)+md*s1;c=c*(1-s2)+hiy*s2
        img[sl]=img[sl]*(1-m[...,None])+c*m[...,None];A[sl]=np.maximum(A[sl],m)
    base=np.clip((Y-(H*.80))/(H*.20),0,1)[...,None]**1.5*.6;img=img*(1-base)+hx('#1f3f26')*base;img=img*(1-haze)+hx('#a9cbd3')*haze
    fringe=np.clip((H-3-Y+L*14-7)/3,0,1);A=A*fringe;bad=A[...,None]<.02;img=np.where(bad,hx('#5d8064')*(1-haze)+hx('#a9cbd3')*haze,img)
    save(np.concatenate([img,A[...,None]*255],-1),n+'.png')
def ground():
    N=4096;U=N/64;rs=np.random.RandomState(3);X,Z=np.meshgrid(np.arange(N,dtype=np.float32)/U-32,np.arange(N,dtype=np.float32)/U-42)
    a=noise(N,N,700,rs,oct=3);b=noise(N,N,90,rs)
    v=np.interp(Z,[-32,-18,0,14],[.78,.70,.50,.30])+(a-.5)*1.5+(b-.5)*.2
    img=ramp(v,[(.1,'#477f2b'),(.32,'#5a9634'),(.55,'#6eaa3e'),(.78,'#82ba4a'),(1,'#98c95a')])
    # loose brush strokes, denser in the darker areas
    d=Image.new('L',(N,N),0);D=ImageDraw.Draw(d);dens=noise(N,N,260,rs)
    for i in range(9000):
        x,y=rs.randint(0,N,2)
        if dens[y,x]<.5: continue
        l=rs.uniform(14,70);w=rs.uniform(1.5,5);D.polygon([(x-l,y),(x-l*.2,y-w),(x+l,y+rs.uniform(-3,3)),(x,y+w)],fill=int(rs.uniform(50,150)))
    d=gf(np.asarray(d).astype(np.float32)/255,1.6)[...,None];img=img*(1-d*.45)+hx('#3f7429')*d*.45
    sh=np.clip((-29.4+(noise(N,N,120,rs)-.5)*5-Z)/1.2,0,1)[...,None]*.7;img=img*(1-sh)+hx('#35592a')*sh
    fl=Image.fromarray(img.clip(0,255).astype(np.uint8));D=ImageDraw.Draw(fl);dn=noise(N,N,420,rs)
    for i in range(30000):
        x,y=rs.randint(0,N,2)
        if dn[y,x]<.64: continue
        w=rs.uniform(1.4,2.8);D.ellipse([x-w,y-w*.8,x+w,y+w*.8],fill=['#eef0dc','#eef0dc','#e9dc8e'][i%3])
    img=np.asarray(fl).astype(np.float32);save(img,'ground.png')
    # fissures bursting from the impact point: thick to thin, forking, in broken plates
    S2=2;M=Image.new('L',(N*S2//2,N*S2//2),0);K=N*S2//2/64;D=ImageDraw.Draw(M);P2=lambda x,z:((x+32)*K,(z+42)*K)
    def fis(x,z,a,w,L,dep):
        l=0;w0=w
        while l<L:
            st=rs.uniform(.35,1.1);a2=a+rs.uniform(-.75,.75);nx,nz=x+np.cos(a2)*st*1.25,z+np.sin(a2)*st;w1=max(.012,w0*max(0,1-(l+st)/L)**.8);p=np.array([np.cos(a2+1.57),np.sin(a2+1.57)]);j=rs.uniform(.7,1.3)
            D.polygon([P2(x+p[0]*w*.5,z+p[1]*w*.5),P2((x+nx)/2+p[0]*w*.6*j,(z+nz)/2+p[1]*w*.6*j),P2(nx+p[0]*w1*.5,nz+p[1]*w1*.5),P2(nx-p[0]*w1*.5,nz-p[1]*w1*.5),P2((x+nx)/2-p[0]*w*.35*j,(z+nz)/2-p[1]*w*.35*j),P2(x-p[0]*w*.5,z-p[1]*w*.5)],fill=255)
            if dep<3 and rs.rand()<(.42 if dep==0 else .25): fis(nx,nz,a+rs.choice([-1,1])*rs.uniform(.6,1.25),w1*.62,(L-l)*rs.uniform(.35,.65),dep+1)
            x,z,w,l=nx,nz,w1,l+st
    for i in range(8): fis(.2+rs.uniform(-.5,.5),-.5+rs.uniform(-.4,.4),i*.785+rs.uniform(-.25,.25),rs.uniform(.2,.4),rs.uniform(9,15),0)
    c=np.asarray(M).astype(np.float32)/255;c=gf(c,.6);fr=leaf(N,N,rs,(3,8))
    near=np.clip(gf(c,5)*3.2,0,1);e=np.clip((near-fr*.75)/.2,0,1)[...,None];up=np.roll(c,(6,2),(0,1));lip=np.clip(up-c,0,1)[...,None]
    cr=img*(1-e*.6)+hx('#4c5f26')*e*.6;cr=cr*(1-lip*.75)+hx('#96c05a')*lip*.75;c=c[...,None];cr=cr*(1-c)+hx('#2b2816')*c
    save(cr,'ground_c.png')
def facets(H,W,sx,sy,seed,wrap=True):
    """crisp angular rock planes: tall voronoi cells, each with a lit and a shaded side"""
    rs=np.random.RandomState(seed);n=int(H*W/(sx*sy));p=np.stack([rs.uniform(0,W/sx,n),rs.uniform(-1,H/sy+1,n)],1);X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    wx=(noise(H,W,sx*.9,rs,wrap)-.5)*.9;wy=(noise(H,W,sx*2,rs,wrap)-.5)*.5;d,ix=cKDTree(p).query(np.stack([X/sx+wx+Y/sy*.12,Y/sy+wy],-1),2);c=p[ix[...,0]];t=rs.rand(n)[ix[...,0]];side=(X/sx+wx+Y/sy*.12-c[...,0]+(Y/sy+wy-c[...,1])*.5);ed=d[...,1]-d[...,0]
    return .25+t*.4+np.where(side<(t-.5)*.5,.26,-.04)-(ed<.055)*.34
def rocks():
    rs=np.random.RandomState(8);H,W=512,2048
    v=.6*facets(H,W,60,170,1)+.4*facets(H,W,19,60,2);big=noise(H,W,300,rs,True);v=v+(big-.5)*.5;y=np.linspace(0,1,H)[:,None];b=noise(H,W,70,rs,True)
    im=ramp(v-.15*y,[(.12,'#473f3b'),(.3,'#655a50'),(.5,'#8d7e6b'),(.7,'#b3a287'),(.9,'#d3c4a4')]);tp=np.clip((.07+(b-.5)*.3-y)/.01,0,1)[...,None];im=im*(1-tp)+hx('#5f9a3d')*tp;im=np.stack([gf(im[...,k],.8) for k in range(3)],-1);save(im,'rock.png')
    x=np.arange(W)/W;hgt=np.interp(x,[0,.10,.3,.52,.70,.80,.86,.92,.97,1],[0,.42,.80,.74,.60,.52,.30,.24,.08,0]);top=1-hgt+(noise(8,W,90,rs)[4]-.5)*.12*np.clip(hgt*4,0,1);Y=np.linspace(0,1,H)[:,None]
    v=.65*facets(H,W,95,260,3)+.35*facets(H,W,30,80,4)+(noise(H,W,330,rs)-.5)*.6
    im=ramp(v,[(.12,'#77797c'),(.35,'#938f86'),(.55,'#b5ab97'),(.8,'#d8ccb0')]);g=noise(H,W,60,rs);gr=ramp(np.floor(g*9)/9,[(.3,'#5a8656'),(.5,'#74a05c'),(.7,'#98bd70')]);d=.13+(noise(H,W,70,rs)-.5)*.3;m=np.clip((top+d-Y)/.008,0,1)[...,None];im=im*(1-m)+gr*m
    im=im*.55+hx('#b4d4df')*.45;hz=np.clip((Y-.78)/.22,0,1)[...,None]*.4;im=im*(1-hz)+hx('#c5dde2')*hz;im=np.stack([gf(im[...,k],.9) for k in range(3)],-1);al=np.clip((Y-top)/.006,0,1)*255;save(np.concatenate([im,al[...,None]],-1),'headland.png')
def run(j): return globals()[j[0]](*j[1:])
JOBS=[('sky',),('ground',),('rocks',),('wall','wall_near',5,1024,4096,.80,105,.04,.5),('wall','wall_mid',9,1024,4096,.86,125,.26,.35),('wall','wall_far',14,768,4096,.8,95,.5,.2),('wall','wall_side',23,1024,4096,.86,120,.10,0)]
if __name__=='__main__':
    import sys;J=[j for j in JOBS if len(sys.argv)<2 or j[0] in sys.argv[1:]]
    with Pool(4) as p: p.map(run,J,chunksize=1)
