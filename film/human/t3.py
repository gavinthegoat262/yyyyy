import time,sys
from ink3d import *;from stage import Stage
SUN=(-.55,.8,.6);A,B=Actor('A',1),Actor('B',2);b=Bvh('14_01');S=Stage();T=[]
for a in(A,B): a.h.bind(b)
def shot(a,f,expr,off,look,fov):
    t=time.time();a.expr=expr;Q,r=pose(b,a.h,f);a.verts(Q,r);[S.hide(k) for k in list(S.ob)];a.put(S);H=a.G[a.head];c=a.P.mean(0) if look=='body' else H+np.array([0,.6,0]);d=S.shoot(c+off,c,fov,sun=SUN);p=down(ink(S,d,[a],SUN),1200,675);o=np.array([214,176,120.])*(1-p[...,3:]/255)+p[...,2::-1];T.append(o);print(round(time.time()-t,2))
shot(A,2780,'set',[-16,3,34],'body',24);shot(B,2862,'grit',[-22,2,30],'body',24);shot(A,2780,'set',[0,0,16],'head',18);shot(B,2780,'set',[-4,0,15],'head',18);shot(A,2862,'grit',[8,-1,14],'head',22);shot(B,2830,'hit',[-9,-1,13],'head',22)
cv2.imwrite('/tmp/claude-0/s/973943387363/scratchpad/t3.png',np.vstack([np.hstack(T[i:i+2]) for i in(0,2,4)]).astype('u1'))
