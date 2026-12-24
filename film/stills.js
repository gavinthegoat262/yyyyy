const mG={hip:[0,-.38,.05],pose:{pelvis:[6,-14,0],spine:[10,-6,0],chest:[8,-10,0],neck:[-10,14,0],head:[-6,14,0]},hL:[.85,4.0,1.25],hR:[-1.15,3.55,.8],eL:[1,-.6,-.1],eR:[-1,-.5,-.4],fL:[.75,0,.75,18],fR:[-.8,0,-.6,-38]};
const sG={hip:[0,-.42,.05],pose:{pelvis:[6,14,0],spine:[8,8,0],chest:[8,10,0],neck:[-8,-14,0],head:[-6,-14,0]},hR:[-.8,4.15,1.15],hL:[1.05,3.7,.8],eR:[-1,-.6,-.1],eL:[1,-.5,-.4],fR:[-.75,0,.75,-18],fL:[.8,0,-.6,38]};
module.exports={mG,sG,
 faceoff:{crack:15,cam:{pos:[.6,2.9,11],look:[.3,3.95,0],fov:25},blur:2.2,center:[0,3,0],magma:{pos:[-1.9,0,.3],yaw:40,...mG},metal:{pos:[2.1,0,0],yaw:-38,...sG}},
 mface:{crack:15,cam:{pos:[1.5,4.7,5.2],look:[-.55,4.95,0],fov:26,roll:3},blur:5,magma:{pos:[-1.2,0,0],yaw:38,...mG}},
 sface:{crack:15,cam:{pos:[-1.6,4.2,5],look:[.5,4.15,0],fov:26,roll:-3},blur:5,metal:{pos:[1.2,0,0],yaw:-38,...sG}},
 back:{crack:15,cam:{pos:[-6.2,3.2,8.2],look:[.2,3.3,0],fov:36},blur:1.5,center:[0,3,0],magma:{pos:[-2.4,0,1],yaw:80,...mG},metal:{pos:[2.4,0,-.6],yaw:-70,...sG}},
};
