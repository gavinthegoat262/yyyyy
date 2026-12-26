import cv2,sys,os,numpy as np
d,out,a,b,st,cols=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]);I=[]
for i in range(a,b,st):
    p=f'{d}/{i:04d}.jpg';f=cv2.imread(p) if os.path.exists(p) else None
    f=np.zeros((225,400,3),'u1') if f is None else cv2.resize(f,(400,225),interpolation=cv2.INTER_AREA)
    cv2.putText(f,str(i),(5,18),0,.55,(0,0,255),2);I.append(f)
while len(I)%cols:I.append(I[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]))
