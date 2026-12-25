"""Look sheet for the two designs: full bodies and faces under the film's light, without a background plate."""
import sys
from ink3d import *;from stage import Stage
SUN=(-.45,.85,.55);A,B=Actor('A',1),Actor('B',2);b=Bvh('14_01');S=Stage(1920,1080);T=[]
for a in(A,B): a.h.bind(b)
def shot(a,f,expr,mouth,off,look,fov):
    a.expr,a.mouth=expr,mouth;Q,r=pose(b,a.h,f);a.verts(Q,r);[S.hide(k) for k in list(S.ob)];a.put(S);c=a.P.mean(0) if look=='body' else a.G[a.head]+np.array([0,.45,0]);d=S.shoot(c+off,c,fov,sun=SUN);p=down(ink(S,d,[a],SUN,.8),960,540);T.append(np.array([200,190,150.])*(1-p[...,3:]/255)+p[...,2::-1])
shot(A,2780,'set','set',[-10,1,30],'body',36);shot(B,2862,'set','grit',[-14,1,28],'body',36);shot(A,2780,'set','set',[2,0,16],'head',20);shot(B,2780,'set','set',[-5,0,15],'head',20);shot(A,2862,'set','grit',[8,-1,14],'head',20);shot(B,2830,'set','open',[-9,-1,13],'head',20)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+2]) for i in(0,2,4)]).astype('u1'))
