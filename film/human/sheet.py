import sys;from cast import *;from stage import Stage;import cv2
S=Stage(300,300);h=load('A');V=fists(h.V);T=[]
for spec in sys.argv[2:]:
    n,a,z,st=spec.split(',');b=Bvh(n);h.bind(b)
    for f in range(int(a),int(z),int(st)):
        Q,r=pose(b,h,f);P=h.skin(Q,r,V)[:NB];N=normals(P,3);S.put('a',P,BF,N,P,np.zeros((NB,3)));c=h.joints(Q,r)[0];fw=Q[0]@[0,0,1.];sd=np.cross([0,1,0],fw);d=S.shoot(c+sd*30+[0,2,0],c+[0,.3,0],36);m=d['Combined'][...,3]>.5;im=np.full((300,300,3),240,'u1');im[m]=np.where((d['N'][...,:3]@[-.5,.7,.5])[m,None]>.1,190,110);cv2.putText(im,f'{n} {f}',(4,14),0,.42,(0,0,200),1);T.append(im[:,45:255])
W=12
while len(T)%W: T.append(np.full((300,210,3),255,'u1'))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+W]) for i in range(0,len(T),W)]))
