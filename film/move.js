// body mechanics layered over the keyed poses: hips lead, spine whips, head trails, feet plant and step
import {SM} from '/anim.js';
const TAU=Math.PI*2,D=Math.PI/180,K={magma:1,metal:.86},cl=(a,b=0,c=1)=>Math.max(b,Math.min(c,a));
const J={pelvis:[5,.8,3],spine:[4.4,.62,2],chest:[3.9,.55,1],neck:[3.4,.5,0],head:[2.9,.45,-1]},O={hip:[4,.72,2.5],hL:[6,.62,0],hR:[6,.62,0]};
const mixA=(a,b,t)=>a.map((v,i)=>v+((b[i]??v)-v)*t);
export function perform(S){
 SM.on=1;const N=S.n,all=[...Array(N)].map((_,j)=>S.st(j));SM.on=0;const out={};
 for(const k of['magma','metal']){if(!all[0][k])continue;
  const raw=all.map(s=>s[k]),o=all.map(s=>s[k=='magma'?'metal':'magma']),at=j=>raw[Math.round(cl(j,0,N-1))],h=S.hit,hold=S.hold||0,att=S.att==k||S.att=='both',vic=S.vic==k;
  const get=(j,n)=>{const a=cl(j,0,N-1),i=Math.floor(a),t=a-i,f=s=>(n in J?s.pose[n]:s[n])||[0,0,0];return t?mixA(f(raw[i]),f(at(i+1)),t):[...f(raw[i])]};
  const st={},foot={},ph=k=='magma'?0:1.9,R=[];for(const n in{...J,...O})st[n]={y:get(0,n).slice(0,3),v:[0,0,0]};
  let gw=S.gaze===false?0:.8,step=null;
  for(let j=0;j<N;j++){const s=raw[j],r={...s,pose:{...s.pose}},frozen=h!==undefined&&j>h&&j<=h+hold;
   const calm=1.75*cl(1-Math.hypot(...at(j+1).pos.map((v,i)=>v-s.pos[i]))*5);
   for(const n in st){const[f0,z,ld]={...J,...O}[n],q=st[n];let a=j+ld;if(vic&&h!==undefined){if(j<h)a=Math.min(a,h-1);else a=Math.max(h,j-({head:0,neck:.5,chest:2,spine:3,pelvis:4.5,hip:4}[n]||1.5))}else if(att&&h!==undefined&&j>=h-9&&j<=h)a=Math.min(h,j+({pelvis:5,hip:4,spine:3.4,chest:2}[n]||0))
    const x=get(a,n);
    // breathing and weight drift keep holds alive
    const b=Math.sin(j/24*TAU*.62+ph),w=Math.sin(j/24*TAU*.31+ph*1.7),am=calm*(S.breath??1);
    if(n=='chest')x[0]-=2.4*b*am;if(n=='spine'){x[0]+=1.3*b*am;x[2]+=1.8*w*am}if(n=='pelvis')x[2]-=2.2*w*am;if(n=='hip'){x[0]+=.07*w*am;x[1]+=.045*b*am}if(n=='hL'||n=='hR'){x[1]+=.07*Math.sin(j/24*TAU*.62+ph-.7)*am;x[2]+=.06*Math.cos(j/24*TAU*.62+ph-(n=='hL'?.2:1.2))*am};
    if(S.step&&!frozen&&s.pos[1]<.12){const u=cl(h===undefined?1:vic?(j<h?1:(j-h-hold-10)/8):(j<h?1-(j-1)/5:(j-h-hold-9)/6))*(S.bob??1),p=j/24*TAU,a1=Math.sin(p*1.05+ph),a2=Math.sin(p*2.1+ph);if(n=='hip'){x[0]+=.17*a1*u;x[1]-=.10*(1+a2)*u;x[2]+=.08*Math.cos(p*1.05+ph)*u}if(n=='pelvis'){x[1]+=5*a1*u;x[2]-=4*a1*u}if(n=='spine')x[2]+=3.5*a1*u;if(n=='chest'){x[1]-=8*a1*u;x[0]+=3*a2*u;x[2]+=2.5*a1*u}if(n=='hL'){x[1]+=.13*Math.sin(p*2.1+ph+.6)*u;x[2]+=.12*a1*u}if(n=='hR'){x[1]+=.13*Math.sin(p*2.1+ph+2.2)*u;x[2]-=.12*a1*u}}
    const fast=att&&h!==undefined&&j>=h-4&&j<=h,om=TAU*f0*(fast?1.9:1),dt=1/24/6*(frozen?(hold>6?.34:.2):1);
    if(j)for(let u=0;u<6;u++)for(let i=0;i<3;i++){q.v[i]+=(om*om*(x[i]-q.y[i])-2*z*om*q.v[i])*dt;q.y[i]+=q.v[i]*dt}
    if(j==h&&(att||vic)){const e=get(h,n),p=get(h-1,n),g=vic?{head:11,neck:8,chest:4,spine:2,pelvis:1}[n]||1:2;const t=vic?1:n[0]=='h'&&n.length==2?1:.75;q.y=mixA(q.y,e,t).slice(0,3);q.v=e.map((v,i)=>cl((v-p[i])*g,-260,260)).slice(0,3)}
    if(n in J)r.pose[n]=[...q.y];else r[n]=[...q.y]}
   // the striking fist is exact around contact, otherwise the hands ride the chest
   const dH=h===undefined?99:j<h?h-j:Math.max(0,j-h-hold),hw=att?cl((dH-1)/4):1;
   if(att&&hw<1)for(const n of['hL','hR'])r[n]=mixA(get(j,n),r[n],hw);
   r.raw={pose:s.pose,hip:s.hip};r.hw=hw*.85;
   // eyes stay on the opponent; a struck head is thrown off target first
   if(S.eye){const e=S.eye(j);r.gaze=e;r.gw=e[3]}
   else if(o[j]&&S.gaze!==false&&S.gaze!=o[j]&&S.blind!=k){const want=vic&&j>=h&&j<h+hold+9?0:s.pos[1]>.4||(s.free)?.15:.8;gw+=(want-gw)*(want<gw?1:.16);const t=o[Math.max(0,j-2)],y=K[k=='magma'?'metal':'magma'];r.gaze=[t.pos[0],t.pos[1]+(5.1+(t.hip?.[1]||0))*y,t.pos[2]];r.gw=gw}
   // feet: planted in the world, one step at a time, weight over the standing leg
   if(S.step){const yaw=(a)=>(a.yaw||0)*D,W=(a,n)=>{const f=a[n]||[n=='fL'?.62:-.62,0,0],c=Math.cos(yaw(a)),q=Math.sin(yaw(a));return[a.pos[0]+K[k]*(f[0]*c+f[2]*q),a.pos[2]+K[k]*(-f[0]*q+f[2]*c),(f[3]||0)+(a.yaw||0)]};
    for(const n of['fL','fR']){const f=s[n]||[0,0,0],air=s.pos[1]>.12||f[1]>.14,w=W(s,n);let F=foot[n];if(!F||air){foot[n]={P:w,s:null,air};if(air)continue;F=foot[n]}
     const drive=att&&h!==undefined&&j>=h-6&&j<=h+hold+6;if(drive&&!F.s)F.P=[F.P[0],F.P[1],F.P[2]+(w[2]-F.P[2])*.4];const fr=vic&&j>=h&&j<=h+hold;if(!F.s&&!fr){const g=W(at(j+5),n),e=Math.hypot(g[0]-F.P[0],g[1]-F.P[1]),ot=foot[n=='fL'?'fR':'fL'];if((e>.26||Math.abs(g[2]-F.P[2])>24)&&!(ot&&ot.s&&ot.s.t<ot.s.d*.6))F.s={a:F.P,t:0,d:e>1?5:7,e}}
     let lift=0,pit=0;if(F.s){F.s.t++;const t=F.s.t/F.s.d,u=t*t*(3-2*t),g=W(at(j+F.s.d-F.s.t),n);F.P=mixA(F.s.a,g,u);lift=Math.sin(Math.PI*t)*cl(.10+F.s.e*.12,0,.24);pit=26*Math.sin(TAU*cl(t))*(t<.5?1:.6);const sd=n=='fL'?-1:1;r.hip=[r.hip[0]+sd*.13*Math.sin(Math.PI*t),r.hip[1]-.05*Math.sin(Math.PI*t),r.hip[2]];r.pose.pelvis[2]+=sd*4*Math.sin(Math.PI*t);if(t>=1)F.s=null}
     // knocked back too far for a step: the foot is dragged
     const e=[w[0]-F.P[0],w[1]-F.P[1]],m=Math.hypot(...e);if(m>.95&&!F.s){F.P=[F.P[0]+e[0]*(1-.95/m),F.P[1]+e[1]*(1-.95/m),F.P[2]]}
     const dx=(F.P[0]-s.pos[0])/K[k],dz=(F.P[1]-s.pos[2])/K[k],c=Math.cos(yaw(s)),q=Math.sin(yaw(s)),lx=dx*c-dz*q,lz=dx*q+dz*c,heel=cl((-(lz)-.75)*34,0,34);r[n]=[lx,(f[1]||0)+lift+heel*.006,lz,F.P[2]-(s.yaw||0),(f[4]||0)*(drive?1.5:.5)+pit+heel]}}
   if(S.trem&&frozen&&j>h+1){const q=((j>>1)%2?1:-1)*S.trem;r.pos=[r.pos[0]+q,r.pos[1]+q*.4,r.pos[2]]}
   R.push(r)}
  out[k]=R.map((r,j)=>{if(j%2==0||!j)return r;const p=raw[j-1],q=raw[j],m=Math.hypot(...q.pos.map((x,i)=>x-p.pos[i]))+Math.hypot(...['hL','hR'].flatMap(n=>(q[n]||[0]).map((x,i)=>(x-(p[n]||[0])[i]))));const near=h!==undefined&&j>=h-6&&j<=h+hold+12;return m<.035&&!near?{...R[j-1],pos:r.pos,yaw:r.yaw}:r})}
 return out}
