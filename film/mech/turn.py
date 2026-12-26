"""turn.py A|B out.png [dmg]  design sheet: front, three-quarter, side, back, head close-up, low hero angle and three fight poses, on a sky/grass colour"""
import sys,importlib,cv2
from play import *;from stage import Stage;import inkm
n=sys.argv[1];out=sys.argv[2];a={'A':A,'B':Bb}[n];S=Stage(960,960);T=[];face=1 if n=='A' else -1;SUN=(-.45,.85,.55)
def shot(m,t,eye,look,fov,**st):
    a=m.pose(t);a.dmg=int(sys.argv[3]) if len(sys.argv)>3 else 0;a.power=a.eyes=1.;a.hidden=set();a.glow={}
    for k,v in st.items(): setattr(a,k,v)
    a.put(S);S.hide('ground');d=S.shoot(eye,look,fov,0,SUN);L=inkm.ink(S,d,[a],SUN,1.3);h=960;bg=np.zeros((h,h,3),np.float32);bg[:]=(178,214,232);bg[int(h*.62):]=(136,168,110);im=bg*(1-L[...,3:]/255)+L[...,:3];b=cv2.GaussianBlur(S.glow,(0,0),5)*.4+cv2.GaussianBlur(S.glow,(0,0),20)*.4;im=im+b*(1-im/330);T.append(cv2.resize(np.clip(im,0,255).astype('u1')[...,::-1],(640,640),interpolation=cv2.INTER_AREA))
g=Take(a,face,rec('56_05'),[(0,4590),(40,4690)]);p=g.joint(5,'Hips');k=a.h.scale;f=face
for v in((1,0,.02),(.72,.05,.7),(0,0,1),(-1,.05,.3)): shot(g,5,p+np.array([v[0]*f,v[1],v[2]])*46+[0,1,0],p+[0,.6*k,0],25)
hd=g.joint(5,'Head');shot(g,5,hd+np.array([.75*f,.02,.66])*15,hd+[0,.2,0],22);shot(g,5,p+np.array([.8*f*17,-6.5,13]),p+[0,2.5,0],48)
from play import trade
m=trade()[0 if n=='A' else 1]
for t in((6,33,17) if n=='A' else (52,74,46)): p=m.joint(t,'Hips');shot(m,t,p+np.array([f*8,-3,30]),p+[f*1.,.8,0],36)
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+3]) for i in(0,3,6)]))
