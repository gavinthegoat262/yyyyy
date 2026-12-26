"""ARGENT: placeholder blockout, to be designed."""
SCALE=1.0
JOINTS={'LeftArm':(.45,.1,0),'LeftForeArm':(.12,-.13,0),'LeftHand':(.10,-.1,.12),'Neck':(0,-.35,.35)}
ZONES={1:dict(kind='steel',col=('#f2f6f8','#b9c4cd','#66707f')),2:dict(kind='dark',col=('#2c2933','#201d27','#16141b')),3:dict(kind='glow',group='core',col=('#ffc0b0','#ff2a20','#5a1a1c')),4:dict(kind='glow',group='eyes',col=('#ffd8d0','#ff1c1c','#301418'))}
def build(K):
    K.box('Spine1',1,(0,.4,.3),(4.6,2.8,2.9),.4,taper=(1.25,1));K.cyl('Spine1',3,(0,.4,1.8),.7,.3,'z');K.box('Spine',2,(0,0,.1),(2.4,2.6,1.8),.3);K.box('Hips',1,(0,0,0),(2.8,1.7,2.1),.3)
    K.box('Head',1,(0,.45,.2),(1.3,1.3,1.5),.25);K.box('Head',4,(.34,.5,.96),(.36,.14,.1),.03,sym=True);K.point('eyeL','Head',(.34,.5,1.05));K.point('eyeR','Head',(-.34,.5,1.05));K.point('core','Spine1',(0,.4,2.))
    K.ball('LeftArm',2,(0,0,0),.8,sym=True);K.box('LeftArm',1,(.35,.1,0),(1.7,2.,2.1),.35,sym=True);K.box('LeftArm',2,(0,1.5,0),(.8,2,.9),.2,sym=True)
    L=K.len('LeftForeArm');K.box('LeftForeArm',1,(.1,L*.55,0),(1.4,L*.95,1.5),.3,taper=(1.2,1.2),sym=True);K.box('LeftHand',1,(0,.6,0),(1.0,1.3,1.4),.25,sym=True)
    L=K.len('LeftUpLeg');K.box('LeftUpLeg',1,(.1,L*.5,0),(1.5,L*.8,1.7),.3,sym=True);L=K.len('LeftLeg');K.box('LeftLeg',1,(.05,L*.5,.1),(1.6,L*.95,1.8),.35,taper=(1.15,1.2),sym=True);K.ball('LeftLeg',2,(0,0,.1),.75,sym=True)
    K.box('LeftFoot',1,(0,-.35,.6),(1.6,1.0,2.9),.2,sym=True)
