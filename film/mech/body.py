"""Human body from the CC0 MakeHuman base mesh, posed by CMU motion recordings. Pure numpy; y up, x left of the person, z forward."""
import numpy as np,json,gzip,os,glob,re
D=os.environ.get('MPFB','/home/user/makehumancommunity/mpfb2/src/mpfb/data');CMU=os.environ.get('CMU','/home/user/una-dinosauria/cmu-mocap/data')
def load_obj():
    V=[];F=[];G=[];g=None
    for l in open(D+'/3dobjs/base.obj'):
        t=l.split()
        if not t: continue
        if t[0]=='v': V.append([float(x) for x in t[1:4]])
        elif t[0]=='g': g=t[1]
        elif t[0]=='f': F.append([int(x.split('/')[0])-1 for x in t[1:5]]);G.append(g)
    return np.array(V),F,np.array(G)
def target(name):
    I=[];X=[]
    for l in gzip.open(f'{D}/targets/{name}.target.gz','rt'):
        t=l.split()
        if len(t)==4 and t[0][0]!='#': I.append(int(t[0]));X.append([float(x) for x in t[1:]])
    return np.array(I),np.array(X)
V0,F0,G0=load_obj()
RIG=json.load(open(D+'/rigs/standard/rig.cmu_mb.json'));RIG=RIG.get('bones',RIG)
W0=json.load(open(D+'/rigs/standard/weights.cmu_mb.json'))['weights']
def rotv(a,b):  # smallest rotation taking a to b
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c+1e-9)
def axis(ax,d):
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax);d=np.radians(d);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(d)*K+(1-np.cos(d))*K@K
class Bvh:
    def __init__(s,name):
        p=(glob.glob(f'{CMU}/*/{name}.bvh')+[q for d in os.environ.get('MOCAP','').split(':') if d for q in glob.glob(f'{d}/{name}.bvh')])[0];T=open(p).read().split('MOTION');s.names=[];s.par=[];s.off=[];s.ch=[];st=[]
        for l in T[0].split('\n'):
            t=l.split()
            if not t: continue
            if t[0] in('ROOT','JOINT'): s.names.append(t[1]);s.par.append(st[-1] if st else -1);cur=len(s.names)-1
            elif t[0]=='End': cur=-9
            elif t[0]=='{': st.append(cur)
            elif t[0]=='}': st.pop()
            elif t[0]=='OFFSET' and st[-1]>=0: s.off.append([float(x) for x in t[1:4]])
            elif t[0]=='CHANNELS': s.ch.append(t[2:])
        L=T[1].strip().split('\n');s.X=np.array([l.split() for l in L[2:]],float);s.off=np.array(s.off);s.n=len(s.X)
    def rot(s,f):
        """global joint rotations and root position at (fractional) recording frame f; 120 per second"""
        f=min(max(f,1),s.n-1.001);i=int(f);u=f-i;out=[];k=0;A,B=s.X[i],s.X[i+1];pos=None
        for j,c in enumerate(s.ch):
            R=np.eye(3);R2=np.eye(3);p=[0,0,0]
            for q in c:
                if q[1:]=='position': p['XYZ'.index(q[0])]=A[k]*(1-u)+B[k]*u
                else: a=[[1,0,0],[0,1,0],[0,0,1]]['XYZ'.index(q[0])];R=R@axis(a,A[k]);R2=R2@axis(a,B[k])
                k+=1
            M=R*(1-u)+R2*u;U,_,Vt=np.linalg.svd(M);R=U@Vt
            if s.par[j]<0: pos=np.array(p)
            out.append(R if s.par[j]<0 else out[s.par[j]]@R)
        return np.array(out),pos
class Human:
    def __init__(s,shape,scale=1.):
        V=V0.copy()
        for n,w in shape.items(): I,X=target(n);V[I]+=X*w
        s.V=V;s.names=list(RIG)
        O=['Hips','LHipJoint','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RHipJoint','RightUpLeg','RightLeg','RightFoot','RightToeBase','LowerBack','Spine','Spine1','Neck','Neck1','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftFingerBase','LeftHandFinger1','LThumb','RightShoulder','RightArm','RightForeArm','RightHand','RightFingerBase','RightHandFinger1','RThumb']
        s.names=O;s.par=[O.index(RIG[n]['parent']) if RIG[n]['parent'] else -1 for n in O]
        cube={}
        for f,g in zip(F0,G0):
            if g and g.startswith('joint'): cube.setdefault(g,set()).update(f)
        def P(e):
            if e['strategy']=='CUBE': return V[list(cube[e['cube_name']])].mean(0)
            if 'vertex_index' in e: return V[e['vertex_index']]
            if 'vertex_indices' in e: return V[e['vertex_indices']].mean(0)
            x,y,z=e['default_position'];return np.array([x,z,-y])
        s.J=np.array([P(RIG[n]['head']) for n in O]);s.T=np.array([P(RIG[n]['tail']) for n in O])
        W=np.zeros((len(V),len(O)))
        for j,n in enumerate(O):
            a=np.array(W0[n]);W[a[:,0].astype(int),j]=a[:,1]
        # eyes, teeth, tongue ride with the head
        for f,g in zip(F0,G0):
            if g and re.search('eye|teeth|tongue|helper-hair',g): W[f]=0;W[f,O.index('Head')]=1
        s.W=W/np.maximum(W.sum(1,keepdims=True),1e-9);s.scale=scale
    def bind(s,b):
        """line the body's rest pose up with a recording's own zero pose"""
        s.b=[b.names.index(n.replace('HandFinger1','HandIndex1')) for n in s.names];kid={'Hips':'LowerBack','LHipJoint':'LeftUpLeg','LeftUpLeg':'LeftLeg','LeftLeg':'LeftFoot','LeftFoot':'LeftToeBase','LowerBack':'Spine','Spine':'Spine1','Spine1':'Neck','Neck':'Neck1','Neck1':'Head','LeftShoulder':'LeftArm','LeftArm':'LeftForeArm','LeftForeArm':'LeftHand','LeftHand':'LeftFingerBase'}
        kid.update({k.replace('Left','Right').replace('LHip','RHip'):v.replace('Left','Right') for k,v in list(kid.items()) if 'Left' in k or 'LHip' in k});s.A=[]
        for j,n in enumerate(s.names):
            if n in kid and n not in('Hips','LowerBack','Spine','Spine1','Neck','Neck1','LHipJoint','RHipJoint','LeftFoot','RightFoot'):
                k=s.names.index(kid[n]);o=b.off[s.b[k]];s.A.append(rotv(s.J[k]-s.J[j],o) if np.linalg.norm(o)>.01 else s.A[s.par[j]])
            elif 'Finger' in n or 'Thumb' in n: s.A.append(s.A[s.par[j]])
            else: s.A.append(np.eye(3))
        L=lambda n,o:np.linalg.norm(o)
        hip=s.J[s.names.index('LeftUpLeg')][1]-s.J[s.names.index('LeftFoot')][1];src=-sum(b.off[b.names.index(x)][1] for x in('LeftLeg','LeftFoot'));s.k=hip/src
    def joints(s,Q,root):
        """Q: global rotation per bone relative to the zero pose"""
        G=np.zeros((len(s.names),3))
        for j,p in enumerate(s.par): G[j]=root if p<0 else G[p]+Q[p]@s.A[p]@(s.J[j]-s.J[p])
        return G
    def skin(s,Q,root,V=None):
        V=s.V if V is None else V;G=s.joints(Q,root);out=np.zeros_like(V)
        for j in range(len(s.names)):
            w=s.W[:,j];m=w>0
            if m.any(): out[m]+=w[m,None]*((V[m]-s.J[j])@(Q[j]@s.A[j]).T+G[j])
        return out*s.scale
def pose(b,h,f):
    R,p=b.rot(f);Q=R[h.b]
    for s in(20,27): Q[s+1:s+4]=Q[s]  # fingers and thumb stay closed with the hand
    return Q,p*h.k
MALE={'macrodetails/caucasian-male-young':1.,'macrodetails/universal-male-young-maxmuscle-averageweight':1.}
if __name__=='__main__':
    h=Human(MALE);print('height',np.ptp(h.V[:13380],0)[1]);print({g:int((G0==g).sum()) for g in set(G0) if g and not g.startswith('joint')})
    # strikes: how fast each fist or foot moves relative to the hips
    import sys
    for n in sys.argv[1:]:
        b=Bvh(n);h.bind(b);S=range(1,b.n,4);P=[];
        for f in S: Q,r=pose(b,h,f);P.append(h.joints(Q,r))
        P=np.array(P);o=f'{n} {b.n/120:.1f}s '
        for m in('LeftHand','RightHand','LeftFoot','RightFoot'):
            j=h.names.index(m);r=P[:,j]-P[:,0];v=np.linalg.norm(np.diff(r,axis=0),axis=1)*30/10;c=[];
            for i in np.argsort(-v):
                if v[i]<4.5 or len(c)>7: break
                if all(abs(i-k)>12 for k in c): c.append(i)
            o+=f"\n   {m}: "+' '.join(f'{S[i]}({v[i]:.1f}m/s y{r[min(i+2,len(r)-1),1]/10:.2f})' for i in sorted(c))
        print(o)
