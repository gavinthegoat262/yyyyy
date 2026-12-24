"""Blender set: open meadow, cliff and sea. Renders data passes for each shot's plate camera.
usage: python bset.py scale shot [shot ...]   (needs bpy)"""
import bpy,sys,json,numpy as np,addon_utils,time
from mathutils import Matrix
addon_utils.enable('cycles',default_set=True)
C=json.load(open('build/cams.json'));scale=float(sys.argv[1]);want=sys.argv[2:]
rs=np.random.RandomState(7);B=lambda x,y,z:np.stack([x,-z,y],-1).astype(np.float32)   # engine -> blender axes
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def vn(x,y,s=0):
    x=np.asarray(x,float)+s*17.3;y=np.asarray(y,float)-s*9.1;i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g)
    h=lambda a,b:((np.sin(a*127.1+b*311.7+s*3.1)*43758.5453)%1)
    return (h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g
def fbm(x,y,s=0,o=4): return sum(vn(x*2**k,y*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def mat(name,vc=True,col=(1,1,1),up=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial');d=n.nodes.new('ShaderNodeBsdfDiffuse');n.links.new(d.outputs[0],o.inputs[0])
    if vc: a=n.nodes.new('ShaderNodeAttribute');a.attribute_name='c';n.links.new(a.outputs['Color'],d.inputs['Color'])
    else: d.inputs['Color'].default_value=(*col,1)
    if up: c=n.nodes.new('ShaderNodeCombineXYZ');c.inputs[2].default_value=1;n.links.new(c.outputs[0],d.inputs['Normal'])
    return m
def mesh(name,v,f,col,idx,smooth=True,up=False):
    f=np.asarray(f,np.int32);k=f.shape[1];me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.full(len(f),smooth));a=me.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype(np.float32).ravel());me.update();me.validate()
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(mat(name,up=up));o.pass_index=idx;return o
def grid(n,m): i=np.arange(n*m).reshape(n,m);return np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])**2.2
def ramp(t,st): t=np.clip(t,0,1);p=[s[0] for s in st];c=np.array([H(s[1]) for s in st]);return np.stack([np.interp(t,p,c[:,k]) for k in range(3)],-1)
# ---- coast: x of the cliff edge for every z; bends away inland behind the meadow
co=np.array([p for p in C['coast'] if p[1]>-28 and p[1]<44]);co=co[np.argsort(co[:,1])]
cz=np.concatenate([[-190,-140,-100,-70,-50,-38],co[:,1],[60,90,140,190]]);cx=np.concatenate([[-120,-80,-46,-24,-9,1],co[:,0],[17,14,24,20]]);edge=lambda z:np.interp(z,cz,cx)
def height(x,z):
    d=np.hypot((x+1)*.9,z);k=sm(15,78,d);c=sm(0,34,edge(z)-x)
    h=k*c*(3+17*fbm(x/62,z/62,3,3)**1.3*1.5)+sm(9,20,d)*(fbm(x/11,z/11,5,3)-.5)*.9*c+(fbm(x/2.3,z/2.3,8,2)-.5)*.09
    return h-np.clip(.55-(edge(z)-x),0,1)**2*.55
z=np.concatenate([np.linspace(-190,-30,110)[:-1],np.linspace(-30,30,330)[:-1],np.linspace(30,190,110)]);u=np.linspace(0,1,560);off=.0+28*u+170*u**4
Z,Of=np.meshgrid(z,off,indexing='ij');X=edge(Z)-Of
def gcol(x,z,h=0):
    a=fbm(x/9,z/9,11,3);b=fbm(x/2.6,z/2.6,14,3);d=fbm(x/34,z/34,17,2);t=.50+(a-.5)*1.15+(d-.5)*.75+(b-.5)*.45
    c=ramp(t,[(0,'#4d8234'),(.3,'#5d973b'),(.52,'#6fa742'),(.74,'#83b54b'),(1,'#98c257')]);e=sm(.63,.74,fbm(x/4.2,z/4.2,23,3))[...,None]*.14;c=c*(1-e)+H('#a3a35c')*e
    r=sm(1.5,.2,edge(z)-x)[...,None]*.35;return c*(1-r)+H('#7f9448')*r
mesh('land',B(X,height(X,Z),Z).reshape(-1,3),grid(*X.shape),gcol(X,Z).reshape(-1,3),1)
# ---- grass: tufts of tapered blades that take the ground's light
def tufts(n,rng,hr,seed,bl=7,rmin=0):
    x=rs.uniform(-rng,rng,n)-4;zz=rs.uniform(-rng,rng,n);ed=edge(zz)-x;den=fbm(x/3.1,zz/3.1,seed,3)+sm(1.6,.1,ed)*.5;k=(ed>.08)&(np.hypot(x,zz)>rmin)&(rs.rand(n)<sm(.47,.80,den));x,zz=x[k],zz[k];n=len(x);y=height(x,zz)
    s=rs.uniform(*hr,n)*(.7+.7*sm(.45,.8,den[k]));a=rs.uniform(0,6.28,(n,bl));lean=rs.uniform(.15,.75,(n,bl))*s[:,None];r=rs.uniform(0,.35,(n,bl))*s[:,None];w=s[:,None]*rs.uniform(.05,.095,(n,bl));hh=s[:,None]*rs.uniform(.55,1.1,(n,bl))
    X0=x[:,None]+np.cos(a)*r;Z0=zz[:,None]+np.sin(a)*r;px,pz=-np.sin(a)*w,np.cos(a)*w;Y0=np.repeat(y[:,None],bl,1)-.02
    V=np.stack([B(X0-px,Y0,Z0-pz),B(X0+px,Y0,Z0+pz),B(X0+np.cos(a)*lean*.42+px*.7,Y0+hh*.6,Z0+np.sin(a)*lean*.42+pz*.7),B(X0+np.cos(a)*lean+.18*s[:,None],Y0+hh,Z0+np.sin(a)*lean)],2).reshape(-1,3)
    g=gcol(X0,Z0);t=rs.uniform(.85,1.2,(n,bl,1));cc=np.stack([g*.84,g*.84,g*t*.97,g*t*1.16+.008],2).reshape(-1,3);i=np.arange(n*bl)[:,None]*4;return V,np.concatenate([i+[0,1,2],i+[0,2,3]]),cc
for nm,a in(('g1',(150000,17,(.13,.30),31)),('g2',(70000,48,(.24,.5),37,7,15)),('g3',(30000,120,(.5,1.0),41,5,45))): V,F,cc=tufts(*a);mesh(nm,V,F,cc,2,up=True).visible_shadow=False
# ---- wildflowers: five-petal heads on stems, growing in drifts
n=130000;x=rs.uniform(-30,16,n);zz=rs.uniform(-30,26,n);dr=fbm(x/4.5,zz/4.5,53,3);k=(edge(zz)-x>.5)&(rs.rand(n)<sm(.50,.72,dr)*.62+.006);x,zz=x[k],zz[k];n=len(x);y=height(x,zz)+rs.uniform(.10,.26,n);s=rs.uniform(.035,.068,n);ti=rs.uniform(-.5,.5,(n,2));V=[];F=[];cc=[]
kind=np.floor(fbm(x/7,zz/7,59,2)*9+rs.uniform(-.6,.6,n)).astype(int)%4;pc=np.array([H('#f4efe0'),H('#efd06a'),H('#d99ab4'),H('#f4efe0')])[kind]
for p in range(5):
    a=p*1.2566+rs.rand(n)*.3;c,q=np.cos(a),np.sin(a);pt=lambda r,o:(lambda lx,lz:B(x+lx,y+lx*ti[:,0]+lz*ti[:,1]+r*r*2,zz+lz))((c*r-q*o)*1,(q*r+c*o)*1);V.append(np.stack([pt(s*.15,0*s),pt(s*.75,s*.42),pt(s*1.15,0*s),pt(s*.75,-s*.42)],1));cc.append(np.repeat(pc[:,None]*rs.uniform(.86,1.05,(n,1,1)),4,1))
a=rs.rand(n)*6.28;V.append(np.stack([B(x+np.cos(a+i*1.571)*s*.3,y+.012,zz+np.sin(a+i*1.571)*s*.3) for i in range(4)],1));cc.append(np.repeat(np.repeat(H('#d8a23a')[None,None],n,0),4,1))
V=np.concatenate(V).reshape(-1,3);mesh('flowers',V,np.arange(len(V)).reshape(-1,4),np.concatenate(cc).reshape(-1,3),3,up=True)
# ---- rock: strata of chipped blocks; cells push out by different amounts and break into ledges
def rockcol(t,y): return ramp(.18+.62*t+.12*np.sin(y*1.7+t*5),[(0,'#75695f'),(.3,'#8d8175'),(.55,'#a4978a'),(.8,'#b9ad9d'),(1,'#cbc0af')])
def cells(u,v,seed):
    b=np.full(u.shape,9.);b2=b.copy();idv=np.zeros(u.shape);i,j=np.floor(u).astype(int),np.floor(v).astype(int);h=lambda a,c,k:((np.sin(a*127.1+c*311.7+seed*7.7+k*74.7)*43758.5453)%1)
    for di in(-1,0,1):
        for dj in(-1,0,1):
            a,c=i+di,j+dj;d=np.maximum(np.abs(u-a-.1-.8*h(a,c,1)),np.abs(v-c-.1-.8*h(a,c,2)))+.25*np.hypot(u-a-.1-.8*h(a,c,1),v-c-.1-.8*h(a,c,2));m=d<b;b2=np.where(m,b,np.minimum(b2,d));idv=np.where(m,h(a,c,3),idv);b=np.where(m,d,b)
    return idv,b2-b
def cliff(ex,ez,ny,top,bot,cu,cvv,amp,seed,name,idx,out=1.):
    s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(ex),np.diff(ez)))]);n=len(ex);tx=np.gradient(ex);tz=np.gradient(ez);m=np.hypot(tx,tz)+1e-6;nx,nz=tz/m*out,-tx/m*out;y=np.linspace(0,1,ny);S,Y=np.meshgrid(s,y,indexing='ij');yy=top+(bot-top)*Y
    sk=S+yy*.18;i1,e1=cells(sk/cu,yy/cvv,seed);i2,e2=cells(sk/(cu*.36),yy/(cvv*.33),seed+5);d=amp*(i1*1.0+i2*.30)-amp*.55*sm(.10,.0,e1)-amp*.13*sm(.12,0,e2)+Y*amp*1.9+(fbm(S/9,yy/9,seed)-.5)*amp*1.6
    d*=sm(0,.05,Y)*.85+.15;X=ex[:,None]+nx[:,None]*d;Zz=ez[:,None]+nz[:,None]*d;c=rockcol(i1*.55+i2*.3+.15*fbm(S*1.4,yy*.5,seed+2),yy);c*=(1-.26*sm(.07,0,e1)-.08*sm(.08,0,e2))[...,None];w=sm(-10.2,-12.6,yy)[...,None]*.55 if idx==4 else 0;c=c*(1-w)+H('#3f3f3c')*w
    gz=(sm(.62,.75,fbm(S/2.2,yy/1.6,seed+9,3))*sm(.16,.02,Y))[...,None]*.7;c=c*(1-gz)+H('#74883f')*gz;f=grid(n,ny);return mesh(name,B(X,yy,Zz).reshape(-1,3),f,c.reshape(-1,3),idx,smooth=False)
ez=np.concatenate([np.linspace(-120,-40,240)[:-1],np.linspace(-40,46,1500)[:-1],np.linspace(46,110,160)]);cliff(edge(ez)-.12,ez,300,-.05,-13.6,2.5,3.1,.62,3,'cliff',4)
# loose blocks at the foot and a few boulders sunk in the grass
def boulder(x,y,zz,s,seed,idx=4,sq=(1,.75,1)):
    r=np.random.RandomState(seed);q=r.randn(70,3);q/=(np.abs(q)**2.8).sum(1)[:,None]**(1/2.8);q[:,1]*=1-.22*np.abs(q[:,0]);q*=r.uniform(.93,1.03,(70,1))*np.array(sq)*s*np.array([r.uniform(.9,1.25),r.uniform(.6,.85),r.uniform(.8,1.1)]);from scipy.spatial import ConvexHull;h=ConvexHull(q);v=np.stack([q[:,0]+x,q[:,1]+y,q[:,2]+zz],1);c=rockcol(np.full(70,r.uniform(.45,.7)),q[:,1]*0);mesh('b%d'%seed,B(v[:,0],v[:,1],v[:,2]),h.simplices,c,idx,smooth=False)
r=np.random.RandomState(5)
for i in range(46): zz=r.uniform(-34,40);boulder(edge(zz)+r.uniform(1.2,4.8),-13.1+r.uniform(-.3,.4),zz,r.uniform(.5,1.9),100+i)
for i,(x,zz,s) in enumerate([(-17,-19,1.5),(-19.4,-17.2,.8),(4.2,-20,1.1),(-27,-6,1.9),(-24.4,-4,.8),(-13,-31,2.2),(-31,-22,2.6),(-22,14,1.6),(-24,16.5,.7),(7.0,-15.5,.6),(-9,-27,.8),(-38,6,2.6)]): boulder(x,height(np.array([x]),np.array([zz]))[0]+s*.02,zz,s*.8,300+i)
# ---- islands and sea stacks
def island(cx0,cz0,rx,rz,top,seed):
    a=np.linspace(0,2*np.pi,520);w=1+.22*np.sin(a*3+seed)+.12*np.sin(a*7+seed*2);ex=cx0+np.cos(a)*rx*w;ez0=cz0+np.sin(a)*rz*w;cliff(ex,ez0,110,-13+top,-13.8,rx*.16,top*.36,rx*.05,seed,'is%d'%seed,6,out=1.)
    r=np.linspace(0,1,26);R,A=np.meshgrid(r,a,indexing='ij');X=cx0+(ex-cx0)[None]*R;Zz=cz0+(ez0-cz0)[None]*R;Y=-13+top+(1-R**2)*top*.45*(.6+.8*fbm(X/rx*3,Zz/rx*3,seed));mesh('it%d'%seed,B(X,Y,Zz).reshape(-1,3),grid(26,520),gcol(X/4,Zz/4).reshape(-1,3),7)
for a in((150,-300,72,26,24,3),(262,-250,34,16,13,5),(74,-120,7,5,17,7),(88,-112,3.4,3,9,9),(210,120,60,30,22,11),(60,70,5,4,13,13),(-10,-330,90,30,20,15)): island(*a)
# ---- far ridges inland
for k,(d,hh,col) in enumerate(((260,34,'#6b9a68'),(380,62,'#78a591'),(560,96,'#8fb4c4'))):
    a=np.linspace(np.pi*.52,np.pi*1.62,900);w=hh*(.35+.9*fbm(a*5,a*0+k,61+k,5))*sm(np.pi*.52,np.pi*.72,a)*sm(np.pi*1.62,np.pi*1.40,a);y=np.linspace(0,1,14);A,Y=np.meshgrid(a,y,indexing='ij');R=d-(1-Y)*hh*1.4+ (fbm(A*40,Y*5,71+k,3)-.5)*hh*.5*(1-Y);mesh('far%d'%k,B(np.cos(A)*R,-6+w[:,None]*Y,np.sin(A)*R).reshape(-1,3),grid(900,14),np.repeat(H(col)[None],900*14,0),8)
# ---- cumulus: heaps of lobes with flat bases
def ico(n=26): t,p=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,n*2),indexing='ij');return np.stack([np.sin(t)*np.cos(p),np.cos(t),np.sin(t)*np.sin(p)],-1),grid(n,n*2)
SV,SF=ico()
def cloud(az,el,dist,w,h,seed):
    r=np.random.RandomState(seed);cx,cy,czz=np.sin(az)*dist,el*dist,-np.cos(az)*dist;tx,tz=np.cos(az),np.sin(az);V=[];F=[];o=0
    for i in range(int(26+w/5)):
        u=r.uniform(-1,1);t=r.rand()**1.5*(1-abs(u)**1.6)*(.55+.45*np.sin(u*4+seed));q=h*(.42-.20*t)*r.uniform(.6,1.15);px=u*w*.5;py=t*h;dz=r.uniform(-.3,.3)*h
        v=SV*q*(1+.20*(vn(SV[...,0]*2.6+i,SV[...,1]*2.6+SV[...,2]*2.1,seed)[...,None]-.4)+.09*(vn(SV[...,0]*7+i,SV[...,1]*7+SV[...,2]*6,seed+1)[...,None]-.5));yy=v[...,1]+py;yy=np.where(yy<0,yy*.22,yy);X=cx+tx*(px+v[...,0])-np.sin(az)*(v[...,2]+dz);Zz=czz+tz*(px+v[...,0])+np.cos(az)*(v[...,2]+dz);V.append(B(X,cy+yy,Zz).reshape(-1,3));F.append(SF+o);o+=SV.shape[0]*SV.shape[1]
    V=np.concatenate(V);mesh('cl%d'%seed,V,np.concatenate(F),np.ones((len(V),3))*.92,5)
r=np.random.RandomState(12)
for i in range(24): a=i/24*6.283+r.uniform(-.09,.09);big=i%3==0;cloud(a,r.uniform(.035,.085) if not big else r.uniform(.05,.11),900,r.uniform(130,240)*(1.5 if big else .7),r.uniform(48,74)*(1.8 if big else .75),500+i)
# ---- light, world, camera
W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.62,.76,.95,1);W.node_tree.nodes['Background'].inputs[1].default_value=.55
sl=bpy.data.lights.new('sun','SUN');sl.energy=3.1;sl.color=(1,.95,.86);sl.angle=.012;so=bpy.data.objects.new('sun',sl);sc.collection.objects.link(so)
cd=bpy.data.cameras.new('c');cd.clip_end=5000;cd.clip_start=.05;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cob=bpy.data.objects.new('c',cd);sc.collection.objects.link(cob);sc.camera=cob
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=20;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.06;cy.max_bounces=2;cy.diffuse_bounces=1;sc.render.use_persistent_data=True;sc.render.film_transparent=True;cy.pixel_filter_type='BLACKMAN_HARRIS';sc.view_settings.view_transform='Standard'
vl=sc.view_layers[0]
for p in('use_pass_normal','use_pass_position','use_pass_diffuse_color'): setattr(vl,p,True)
for p in('use_pass_index_ob','use_pass_object_index'):
    if hasattr(vl,p): setattr(vl,p,True)
im=sc.render.image_settings
if hasattr(im,'media_type'): im.media_type='MULTI_LAYER_IMAGE'
im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP'
bv=lambda v:np.array([v[0],-v[2],v[1]])
for S in C['shots']:
    if want and S['k'] not in want: continue
    t=time.time();x,y,f=bv(S['x']),bv(S['y']),bv(S['f']);M=np.eye(4);M[:3,0]=x;M[:3,1]=y;M[:3,2]=-f;M[:3,3]=bv(S['P']);cob.matrix_world=Matrix(M.tolist());cd.lens=18/S['tx']
    l=bv(S['light']);l=l/np.linalg.norm(l);from mathutils import Vector;so.rotation_euler=Vector(l.tolist()).to_track_quat('Z','Y').to_euler()
    sc.render.resolution_x=int(S['w']*scale);sc.render.resolution_y=int(round(S['w']*scale*S['ty']/S['tx']));sc.render.resolution_percentage=100;sc.render.filepath='//../'+S['k'];sc.render.filepath=__import__('os').path.abspath('build/plates/'+S['k']+'.exr');bpy.ops.render.render(write_still=True);print('PLATE',S['k'],round(time.time()-t,1),flush=True)
