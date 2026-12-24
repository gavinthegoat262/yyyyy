// full-body turnaround of both fighters, for design checks
const{mG,sG}=require('./stills.js');const S={};for(const[n,y]of[['a',35],['b',-60],['c',150]])S[n]={cam:{pos:[0,2.2,12.5],look:[0,3.05,0],fov:30},light:[.8,.6,.45],blur:2,dim:.15,center:[0,3,0],magma:{...mG,pos:[-2.3,0,0],yaw:-y},metal:{...sG,pos:[2.3,0,0],yaw:-y}};module.exports=S;
