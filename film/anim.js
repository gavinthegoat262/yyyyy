// timing + pose helpers
export const E={hold:t=>0,lin:t=>t,in:t=>t*t*t,out:t=>1-(1-t)**3,io:t=>t*t*(3-2*t),snap:t=>1-(1-t)**5,over:t=>1+2.2*(t-1)**3+1.2*(t-1)**2};
export function mix(a,b,t){if(b===undefined)return a;if(a===undefined)return b;if(typeof a=='number')return a+(b-a)*t;if(Array.isArray(a))return Array.from({length:Math.max(a.length,b.length)},(_,i)=>mix(a[i]??0,b[i]??0,t));if(typeof a=='object'){const o={};for(const k of new Set([...Object.keys(a),...Object.keys(b)]))o[k]=mix(a[k],b[k],t);return o}return t<1?a:b}
const JN=['pelvis','spine','chest','neck','head'];
export const pose=(b,o)=>{const r={...b,...o,pose:{...b.pose,...(o.pose||{})}};for(const j of JN)r.pose[j]=r.pose[j]||[0,0,0];return r};
// keys: [frame, state, ease-into-this-key]
export function track(keys,f){if(f<=keys[0][0])return keys[0][1];for(let i=1;i<keys.length;i++)if(f<keys[i][0]){const a=keys[i-1],b=keys[i],t=(f-a[0])/(b[0]-a[0]);return mix(a[1],b[1],E[b[2]||'io'](t))}return keys[keys.length-1][1]}
export const SM={on:0};export const twos=(f,n=2)=>SM.on?f:Math.floor(f/n)*n;
export function shake(cam,f,f0,amp,dur=10){const a=f-f0;if(a<0||a>dur)return cam;const k=amp*(1-a/dur)**1.5,s=a%2?-1:1,r=Math.sin(a*12.9)*.7;const d=[s*k*.6,(r+s*.3)*k,s*k*.2];return{...cam,pos:cam.pos.map((v,i)=>v+d[i]),look:cam.look.map((v,i)=>v+d[i]),roll:(cam.roll||0)+s*k*3}}
// lead-left fighting stance for either fighter; mir() flips a pose left/right
export const mir=p=>{const f=v=>v&&[-v[0],v[1],v[2],...(v.length>3?[-v[3],...v.slice(4)]:[])],o={...p,pose:{}};for(const k in p.pose)o.pose[k]=[p.pose[k][0],-p.pose[k][1],-(p.pose[k][2]||0)];for(const k of['h','e','f','k']){o[k+'L']=f(p[k+'R']);o[k+'R']=f(p[k+'L'])}if(p.hip)o.hip=[-p.hip[0],p.hip[1],p.hip[2]];o.bigL=p.bigR;o.bigR=p.bigL;return o};
const G=pose({pose:{}},{hip:[0,-.62,-.1],pose:{pelvis:[12,-16,0],spine:[17,-7,0],chest:[17,-11,0],neck:[-18,14,0],head:[-20,16,0]},hL:[1.0,3.45,1.75],hR:[-1.45,3.0,1.05],eL:[1,-.6,-.1],eR:[-1,-.5,-.4],fL:[1.0,0,.95,22],fR:[-1.05,0,-.85,-42],kL:[.3,.1,1],kR:[-.7,.1,.8]});
export const P={guard:G,
 breathe:pose(G,{hip:[0,-.5,.05],pose:{chest:[11,-10,0]},hL:[.85,3.9,1.25],hR:[-1.15,3.45,.8]}),
 windR:pose(G,{hip:[-.1,-.62,-.45],pose:{pelvis:[-6,-34,0],spine:[-9,-22,-7],chest:[-11,-32,-10],neck:[2,30,0],head:[0,32,4]},hL:[.72,3.55,1.75],eL:[1,-.5,-.1],hR:[-1.75,4.55,-.95],eR:[-.6,-.2,-1],fL:[.7,.12,1.0,10]}),
 strikeR:pose(G,{hip:[.05,-.72,.75],pose:{pelvis:[14,26,0],spine:[16,16,4],chest:[12,30,6],neck:[-14,-22,0],head:[-14,-22,0]},hR:[.15,4.1,2.75],eR:[-1,.15,0],hL:[1.35,3.5,-.1],eL:[.6,-.4,-1],fL:[.75,0,1.45,8],fR:[-.75,0,-1.0,-25,14],bigR:1.22}),
 followR:pose(G,{hip:[.1,-.85,.85],pose:{pelvis:[18,38,0],spine:[20,24,8],chest:[14,36,10],neck:[-8,-20,0],head:[-8,-20,0]},hR:[1.15,2.7,2.0],eR:[-1,.3,.3],hL:[1.4,3.1,-.4],eL:[.6,-.3,-1],fL:[.75,0,1.45,8],fR:[-.75,0,-1.0,-25,20]}),
 duck:pose(G,{hip:[.35,-1.35,.25],pose:{pelvis:[20,-18,-6],spine:[24,-14,-10],chest:[16,-22,-10],neck:[-24,20,0],head:[-26,20,0]},hL:[.95,3.15,1.35],hR:[-1.15,2.15,.55],eR:[-1,-.2,-.7],fL:[.95,0,.95,18],fR:[-.95,0,-.8,-38,18]}),
 upperR:pose(G,{hip:[.05,-.06,.55],pose:{pelvis:[-8,24,0],spine:[-12,16,6],chest:[-14,26,10],neck:[4,-20,0],head:[8,-22,0]},hR:[-.02,5.75,1.45],eR:[-.8,-.8,.3],hL:[1.35,3.2,-.1],eL:[.7,-.4,-1],fL:[.6,0,.95,8],fR:[-.6,0,-.65,-20,26],bigR:1.2}),
 hitUp:pose(G,{hip:[0,-.18,-.45],pose:{pelvis:[-10,-8,0],spine:[-10,-6,4],chest:[-8,-10,8],neck:[-10,6,4],head:[-20,8,12]},hL:[1.75,4.4,.35],eL:[.5,-1,-.2],hR:[-1.8,4.1,.1],eR:[-.5,-1,-.3],fL:[.75,.05,.75,18],fR:[-.8,0,-.95,-30,18],jaw:.8}),
 contactR:pose(G,{hip:[.05,-.35,.6],pose:{pelvis:[2,18,0],spine:[-2,12,4],chest:[-6,22,8],neck:[0,-18,0],head:[4,-18,0]},hR:[.05,5.0,1.8],eR:[-.7,-.9,.2],hL:[1.35,3.2,-.1],eL:[.7,-.4,-1],fL:[.65,0,1.0,8],fR:[-.65,0,-.7,-22,18],bigR:1.25}),
 skid:pose(G,{hip:[0,-1.45,-.15],pose:{pelvis:[30,-10,0],spine:[28,-8,0],chest:[18,-14,0],neck:[-30,12,0],head:[-34,14,0]},hL:[.75,.75,1.95],eL:[1,.1,-.3],hR:[-1.65,3.1,-.35],eR:[-.7,.2,-1],fL:[1.0,0,.95,25],fR:[-1.05,0,-1.15,-45,16]}),
 rise:pose(G,{hip:[0,-.75,.05],pose:{pelvis:[16,-12,0],spine:[20,-6,0],chest:[14,-10,0],neck:[-22,12,0],head:[-14,16,6]},hL:[1.25,2.75,1.0],eL:[1,.2,-.4],hR:[-1.45,2.7,.55],eR:[-1,.2,-.5],fL:[1.0,0,.95,25],fR:[-1.05,0,-1.0,-45]}),
 runA:pose(G,{hip:[0,-.7,.2],pose:{pelvis:[24,-18,-4],spine:[20,-10,0],chest:[12,-24,-4],neck:[-22,18,0],head:[-24,24,0]},hR:[-1.9,3.7,-1.0],eR:[-.7,.3,-.8],hL:[.95,2.9,1.9],eL:[1,.1,-.3],fL:[.6,.95,1.25,0,-18],fR:[-.6,.0,-.9,0,20]}),
 lensR:pose(G,{hip:[.05,-.85,.9],pose:{pelvis:[22,26,0],spine:[20,16,6],chest:[10,32,10],neck:[-22,-26,0],head:[-22,-26,0]},hR:[-.15,3.7,3.6],eR:[-1,.35,0],hL:[1.7,3.2,-.7],eL:[.6,-.1,-1],fL:[.9,0,1.65,8],fR:[-.8,0,-1.2,-25,24],bigR:1.7,jaw:.75}),
 stomp:pose(G,{hip:[0,-.95,.15],fL:[.9,0,1.0,10]}),
 rush:pose(G,{hip:[0,-.95,.5],pose:{pelvis:[40,-14,0],spine:[20,-8,0],chest:[8,-14,0],neck:[-30,14,0],head:[-34,14,0]},hL:[.8,3.0,2.5],eL:[1,0,-.2],bigL:1.25,hR:[-1.7,3.4,-1.0],eR:[-.7,.6,-.6],fL:[.6,.75,1.2,0,-20],fR:[-.6,.25,-2.1,0,55]}),
 rush2:pose(G,{hip:[0,-.8,.5],pose:{pelvis:[42,10,0],spine:[20,6,0],chest:[8,10,0],neck:[-30,-10,0],head:[-34,-10,0]},hR:[-.8,3.0,2.4],eR:[-1,0,-.2],bigR:1.25,hL:[1.7,3.4,-1.0],eL:[.7,.6,-.6],fR:[-.6,.75,1.2,0,-20],fL:[.6,.25,-2.1,0,55]}),
 dive:pose(G,{hip:[0,-.7,1.1],pose:{pelvis:[50,24,0],spine:[16,18,0],chest:[4,28,6],neck:[-34,-24,0],head:[-34,-26,0]},hR:[-.1,3.3,4.2],eR:[-1,.4,0],bigR:1.45,hL:[1.7,2.9,-.4],eL:[.5,.6,-.8],fL:[.7,0,1.5,0],fR:[-.6,.9,-2.0,0,70],jaw:.8}),
 slip:pose(G,{hip:[.45,-1.5,-.15],pose:{pelvis:[10,20,-10],spine:[14,12,-16],chest:[10,16,-14],neck:[-14,-20,10],head:[-10,-22,8]},hR:[-1.0,2.0,1.1],eR:[-1,-.2,-.6],hL:[1.45,2.6,.5],eL:[1,-.2,-.5],fL:[1.2,0,.55,30],fR:[-1.15,0,-.35,-30]}),
 coil:pose(G,{hip:[-.15,-1.45,-.15],pose:{pelvis:[22,-34,-4],spine:[22,-22,-8],chest:[14,-26,-8],neck:[-22,36,0],head:[-26,38,0]},hR:[-1.15,1.25,-.35],eR:[-.8,.4,-.8],hL:[.9,3.0,1.5],eL:[1,-.2,-.2],fL:[1.0,0,.9,18],fR:[-1.05,0,-.85,-42,18]}),
 coolR:pose(G,{hip:[0,-.3,.15],pose:{pelvis:[4,-6,0],spine:[6,-6,0],chest:[4,-12,0],neck:[-4,10,0],head:[4,14,0]},hR:[-1.2,3.3,.9],hL:[1.0,4.05,1.3]})};

// upright, athletic carriage: the bend comes from hips and knees, not a hunched back
{const F={strikeR:.78,followR:.80,lensR:.62,skid:.72,coil:.66,duck:.6,rush:.55,rush2:.55,dive:.6};for(const n in P){const p=P[n].pose,k=F[n]||.42;for(const j of['pelvis','spine','chest'])if(p[j][0]>0)p[j]=[p[j][0]*k,p[j][1]*1.15,(p[j][2]||0)*1.2];for(const j of['neck','head'])if(p[j][0]<0)p[j]=[p[j][0]*(k*.7),p[j][1],p[j][2]||0]}}
