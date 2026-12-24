// Canvas painters: character overlays (veins, ink, damage) and background plates
export function rng(s){return(a=1,b=0)=>{s=(s*16807)%2147483647;return b+(a-b)*(s/2147483647)}}
export const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
export function path(D,p,closed=true){const n=p.length;D.beginPath();D.moveTo(p[0][0],p[0][1]);const at=i=>closed?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];
 for(let i=0;i<(closed?n:n-1);i++){let a=at(i-1),b=at(i),q=at(i+1),d=at(i+2);if(b[2])a=b;if(q[2])d=q;D.bezierCurveTo(b[0]+(q[0]-a[0])/6,b[1]+(q[1]-a[1])/6,q[0]-(d[0]-b[0])/6,q[1]-(d[1]-b[1])/6,q[0],q[1])}if(closed)D.closePath()}
export const fill=(D,p,f)=>{path(D,p);D.fillStyle=f;D.fill()};
export const line=(D,p,w,col)=>{path(D,p,false);D.strokeStyle=col;D.lineWidth=w;D.lineCap=D.lineJoin='round';D.stroke()};
function spline(p,n=7){const q=[];for(let i=0;i<p.length-1;i++){const a=p[Math.max(0,i-1)],b=p[i],c=p[i+1],d=p[Math.min(p.length-1,i+2)];for(let j=0;j<n;j++){const t=j/n,f=e=>.5*(2*b[e]+(c[e]-a[e])*t+(2*a[e]-5*b[e]+4*c[e]-d[e])*t*t+(3*b[e]-a[e]-3*c[e]+d[e])*t*t*t);q.push([f(0),f(1)])}}q.push(p[p.length-1]);return q}
export function vein(D,p,w,col,R,sm=true){const q=(sm?spline(p):p.flatMap((a,i)=>i<p.length-1?[0,.25,.5,.75].map(t=>[a[0]+(p[i+1][0]-a[0])*t+(t?R(w*.6,-w*.6):0),a[1]+(p[i+1][1]-a[1])*t+(t?R(w*.6,-w*.6):0)]):[a])).map(a=>[a[0]+R(w*.2,-w*.2),a[1]+R(w*.2,-w*.2)]);
 const l=[],r=[];q.forEach((a,i)=>{const b=q[Math.min(q.length-1,i+1)],e=q[Math.max(0,i-1)],dx=b[0]-e[0],dy=b[1]-e[1],m=Math.hypot(dx,dy)||1,k=w/2*(.22+.78*Math.sin(Math.PI*i/(q.length-1)))*R(1.45,.55);l.push([a[0]-dy/m*k,a[1]+dx/m*k]);r.push([a[0]+dy/m*k,a[1]-dx/m*k])});
 D.beginPath();[...l,...r.reverse()].forEach((a,i)=>i?D.lineTo(...a):D.moveTo(...a));D.closePath();D.fillStyle=col;D.fill()}
export function pen(D,p,w){const q=spline(p,12),l=[],r=[];q.forEach((a,i)=>{const b=q[Math.min(q.length-1,i+1)],e=q[Math.max(0,i-1)],dx=b[0]-e[0],dy=b[1]-e[1],m=Math.hypot(dx,dy)||1,t=i/(q.length-1),h=w/2*(.16+.84*Math.pow(Math.sin(Math.PI*Math.pow(t,.72)),.7));l.push([a[0]-dy/m*h,a[1]+dx/m*h]);r.push([a[0]+dy/m*h,a[1]-dx/m*h])});D.beginPath();[...l,...r.reverse()].forEach((a,i)=>i?D.lineTo(...a):D.moveTo(...a));D.closePath();D.fillStyle=INK;D.fill()}
// ---- character overlay: rest-pose XY, 512px/unit, x -2..2, y 0..6.25
const S=512,TW=2048,TH=3200,X=x=>(x+2)*S,Yy=y=>TH-y*S;
const INK='#140d11',LAVA='#efb52c';
export function overlays(kind,lv){const f=mk(TW,TH),b=mk(TW,TH);for(const[c,back]of[[f,0],[b,1]]){const D=c.getContext('2d'),R=rng(11+back);
 const P=p=>p.map(([x,y])=>[X(x),Yy(y)]),v=(p,w)=>vein(D,P(p),w*S*1.25,LAVA,R),k=(p,w=.017)=>pen(D,P(p),w*S*(p[0][1]>5.05?.62:.92)),cr=(p,w=.03)=>vein(D,P(p),w*S,INK,R,false),both=(fn,p,...a)=>{fn(p,...a);fn(p.map(([x,y])=>[-x,y]),...a)};
 const tick=(x,y,n=3)=>{for(let i=0;i<n;i++)k([[x+i*.05,y+i*.012],[x+i*.05-.035,y-.085+i*.02]],.013)};
 // drawing px -> model units (approved picture)
 const T=p=>p.map(([x,y])=>[(x-690)/(x<690?290:224)*.88,4.15+(712-y)*.0029]);
 if(kind=='magma'){
  if(!back){
   for(const[p,w]of[[[[424,560],[446,660],[530,716],[610,706]],.036],[[[692,496],[676,570],[700,630],[688,720],[660,800],[688,880],[670,960],[684,1090]],.055],[[[700,630],[760,596],[840,604],[890,560]],.032],[[[676,570],[610,548],[560,500],[480,480]],.03],[[[760,722],[830,716],[896,660]],.03],[[[460,800],[510,850],[500,930],[540,1010]],.034],[[[840,820],[800,880],[812,960],[780,1050]],.032],[[[688,880],[740,892],[780,870]],.024],[[[660,800],[600,812],[570,790]],.022]])v(T(p),w);
   both(k,[[.05,4.1],[.2,4.06],[.45,4.1],[.68,4.24]]);both(k,[[.06,4.82],[.3,4.88],[.6,4.86]]);for(const y of[3.68,3.4,3.13])both(k,[[.03,y],[.16,y-.03],[.3,y+.02]],.014);both(k,[[.5,3.85],[.42,3.78],[.4,3.7]],.014);both(k,[[.52,3.62],[.43,3.55],[.42,3.48]],.014);tick(.35,4.62);tick(-.5,3.3,2)}
  else{v([[0,4.95],[.06,4.5],[-.05,4.1],[.05,3.6],[0,2.9]],.055);both(v,[[.02,4.5],[.3,4.66],[.6,4.5],[.86,4.6]],.036);both(v,[[0,4.05],[.3,3.86],[.52,3.98],[.7,3.7]],.034);both(v,[[.02,3.5],[.24,3.3],[.42,3.4]],.028);both(k,[[.1,4.3],[.45,4.15],[.75,4.28]]);both(k,[[.12,4.75],[.5,4.88],[.8,4.7]]);both(k,[[.12,3.8],[.2,3.5],[.14,3.15]]);both(k,[[.8,4.2],[.72,3.8],[.5,3.4]])}
  if(!back){both(k,[[.92,4.9],[.84,4.62],[.9,4.36]]);both(k,[[.82,4.16],[.74,3.96],[.78,3.8]]);both(k,[[.70,3.98],[.62,3.82],[.66,3.68]],.014);both(k,[[.58,3.3],[.42,3.05],[.2,2.88]]);both(k,[[1.02,4.42],[1.16,4.3],[1.2,4.12]]);both(k,[[1.32,3.5],[1.42,3.3],[1.4,3.1]],.014);both(k,[[.28,2.5],[.34,2.24],[.5,2.06]],.014);both(k,[[.34,1.36],[.4,1.1],[.38,.84]],.014);
   for(const[x,y,n]of[[.62,4.66,3],[-.78,4.6,3],[-1.3,4.52,3],[1.28,4.62,3],[.36,3.86,2],[-.62,3.62,3],[1.36,3.34,3],[-1.46,3.36,3],[-.6,2.62,3],[.62,2.3,3],[-.5,1.2,2],[.6,1.0,3],[1.2,5.02,2],[-1.36,5.02,3]])tick(x,y,n);
   // face: brow furrows, cheek lines, stone nicks
   both(k,[[.10,5.36],[.17,5.29],[.215,5.20]],.014);both(k,[[.24,5.33],[.30,5.27],[.31,5.19]],.012);both(k,[[.05,5.70],[.07,5.78],[.05,5.84]],.011);k([[-.26,5.86],[-.17,5.81],[-.19,5.74]],.014);k([[.12,5.93],[.21,5.90],[.24,5.83]],.014);tick(-.16,5.93,3);}
  // arms, legs
  v([[-1.3,4.75],[-1.34,4.5],[-1.18,4.25],[-1.0,4.2]],.038);v([[-1.18,4.25],[-1.28,3.98],[-1.2,3.76],[-1.38,3.66]],.032);v([[-1.22,3.55],[-1.42,3.42],[-1.4,3.2],[-1.5,2.98]],.042);v([[-1.42,3.42],[-1.6,3.42]],.024);
  v([[1.0,4.85],[1.2,4.6],[1.12,4.35],[1.28,4.1]],.036);v([[1.38,3.95],[1.2,3.85],[1.1,3.86]],.026);v([[1.5,3.6],[1.34,3.4],[1.42,3.2],[1.4,2.98]],.04);
  v([[-.6,2.8],[-.42,2.5],[-.52,2.2],[-.38,1.85]],.044);v([[-.42,2.5],[-.2,2.35],[-.14,2.1]],.028);v([[-.6,1.45],[-.45,1.2],[-.58,.9],[-.48,.5]],.036);
  v([[.3,2.85],[.5,2.55],[.36,2.25],[.52,1.9]],.042);v([[.5,2.55],[.72,2.4]],.026);v([[.4,1.45],[.56,1.15],[.44,.85],[.56,.48]],.036);
  v([[-.02,6.02],[.07,5.92],[.03,5.86],[.06,5.8]],.02);both(k,[[1.3,4.25],[1.15,4.16],[.98,4.24]],.014);both(k,[[1.08,4.05],[1.14,3.9],[1.12,3.8]],.014);both(k,[[.3,2.1],[.42,1.95],[.6,2.0]],.014);
  // face scars
  v([[-.27,5.45],[-.29,5.36],[-.25,5.3],[-.27,5.2]],.022);
  if(lv){const cut=a=>a.slice(0,Math.ceil(a.length*lv/3));D.save();for(const[p,w]of cut([[[[-.8,4.7],[-.55,4.5],[-.62,4.3],[-.3,4.35]],.07],[[[.62,4.2],[.5,3.95],[.7,3.8],[.6,3.5]],.07],[[[.1,3.5],[-.2,3.3],[.05,3.1]],.06],[[[-1.4,4.9],[-1.2,4.65],[-1.35,4.4]],.08],[[[1.3,3.6],[1.5,3.4],[1.4,3.15]],.06],[[[-.7,2.6],[-.45,2.4],[-.6,2.0]],.06],[[[.62,4.2],[.86,4.35]],.05],[[[.12,5.95],[.2,5.75],[.14,5.62]],.03],[[[.24,5.42],[.3,5.3],[.2,5.18]],.03]])){v(p,w)}
   for(const[x,y,r]of lv<2?[]:[[-1.2,4.86,.2],[.62,4.0,.15],[1.42,3.4,.13],[-.55,2.4,.15],[.1,3.35,.11]]){const q=n=>[...Array(9)].map((_,i)=>[X(x+n*r*R(1.2,.8)*Math.cos(i*.698)),Yy(y+n*r*R(1.2,.8)*Math.sin(i*.698)),1]);fill(D,q(1),'#a8761c');fill(D,q(.72),LAVA);fill(D,q(.35),'#f8eab0')}
   for(let i=0;i<lv*6;i++)cr([[R(1.2,-1.2),R(4.9,.8)],[R(1.2,-1.2)*.01,0]].map((a,j,A)=>j?[A[0][0]+R(.2,-.2),A[0][1]+R(.25,-.25)]:a),.02);D.restore()}
 }else{
  k([[0,5.0],[0,4.58]],.014);k([[0,4.26],[0,2.75]],.014);both(k,[[.06,4.10],[.34,4.04],[.70,4.12],[.92,4.34]],.022);both(k,[[.52,5.0],[.56,4.86],[.80,4.74],[.90,4.60]],.014);both(k,[[.62,3.95],[.70,3.6],[.62,3.2]],.016);both(k,[[1.02,4.02],[1.20,3.96],[1.40,4.04]],.014);both(k,[[.32,2.72],[.40,2.40],[.36,2.06]],.014);both(k,[[.76,2.72],[.78,2.36],[.70,2.04]],.014);both(k,[[.24,1.10],[.52,1.02],[.84,1.10]],.014);for(const[x,y]of[[.84,4.52],[.30,4.90],[.62,4.94],[.60,3.02],[.36,3.02],[.12,3.02],[.30,.86],[.74,.86]])for(const q of[1,-1]){D.beginPath();D.arc(X(x*q),Yy(y),.026*S,0,7);D.fillStyle='#6d8495';D.fill();D.lineWidth=.009*S;D.strokeStyle=INK;D.stroke()}
  both(k,[[0,3.93],[.4,3.97],[.74,4.12],[.9,4.3]],.017);for(const y of[3.7,3.48,3.26])both(k,[[0,y],[.3,y+.02],[.56,y+.06]],.014);both(k,[[.9,4.28],[1.12,4.24],[1.5,4.3]],.014);
  both(k,[[1.14,3.62],[1.35,3.66],[1.56,3.6]],.014);both(k,[[1.22,3.18],[1.42,3.2],[1.66,3.14]],.014);both(k,[[.1,2.05],[.45,1.98],[.78,2.05]],.014);both(k,[[.24,.6],[.5,.55],[.8,.6]],.014);both(k,[[.1,2.62],[.4,2.75],[.75,2.8]],.014);
  k([[-.0,6.05],[-.02,5.85],[0,5.66]],.014);both(k,[[.045,5.74],[.03,5.66]],.012);
  if(!back){for(const[x,y,n]of[[-.72,4.72,3],[.66,4.42,3],[1.2,4.6,3],[-1.3,4.48,3],[1.44,3.3,3],[-1.5,3.28,3],[.5,2.3,3],[-.42,2.5,3],[.52,1.1,3],[-.6,1.0,2],[.3,3.58,2]])tick(x,y,n);both(k,[[.13,4.78],[.5,4.86],[.78,4.76]],.014);both(k,[[.10,5.35],[.16,5.30],[.20,5.24]],.014);both(k,[[.16,5.20],[.17,5.08],[.14,4.99]],.014);both(k,[[.62,3.9],[.7,3.72],[.66,3.5]],.014)}
  if(!back){const gl=(x,y,l,w=.035)=>{for(const[o,m]of[[0,1],[w*1.9,.45]]){D.beginPath();[[x+o,y],[x+o+w*m,y],[x+o+w*m+l*.45,y-l],[x+o+l*.45,y-l]].forEach(([a,b],i)=>i?D.lineTo(X(a),Yy(b)):D.moveTo(X(a),Yy(b)));D.fillStyle='#e9f2f5';D.fill()}};
   if(lv<2){gl(-1.3,4.9,.24,.035);gl(1.05,4.9,.24,.035);gl(.45,2.55,.2,.028)}
   fill(D,P([[.10,6.01,1],[.19,5.99],[.28,5.89],[.31,5.79,1],[.25,5.86],[.17,5.94]]),'#e9f2f5');fill(D,P([[-.17,5.95],[-.135,5.97],[-.19,5.86],[-.215,5.86]]),'#e9f2f5');
   cr([[-.42,4.45],[-.62,4.6],[-.66,4.7]],.03);cr([[-.42,4.4],[-.22,4.28],[-.24,4.18]],.03);cr([[-.2,5.92],[-.14,5.86],[-.18,5.78]],.018);tick(.5,4.25);tick(-.2,3.8,2)}
  if(lv){for(const[x,y,r]of lv<2?[[-.42,4.45,.2]]:[[-.42,4.45,.24],[.5,4.1,.2],[0,3.5,.2],[-1.15,4.6,.2],[1.45,3.3,.16],[-.5,2.3,.18]]){D.fillStyle='rgba(35,42,50,.8)';fill(D,[...Array(10)].map((_,i)=>[X(x+r*.62*R(1.15,.85)*Math.cos(i*.628)),Yy(y+r*.62*R(1.15,.85)*Math.sin(i*.628)),1]),'#36434f');for(let i=0;i<7;i++){const a=i*.9+R(.4),l=r*R(2.3,1.4);cr([[x+r*.7*Math.cos(a),y+r*.7*Math.sin(a)],[x+l*.8*Math.cos(a+.2),y+l*.8*Math.sin(a+.2)],[x+l*Math.cos(a),y+l*Math.sin(a)]],.032)}}
   for(let i=0;i<lv*5;i++)tick(R(1.4,-1.4),R(4.9,.9),2+(i%3));if(lv>1)cr([[.3,5.95],[.16,5.8],[.24,5.66],[.12,5.5]],.03);cr([[.3,5.3],[.2,5.2],[.26,5.08]],.03);cr([[-.8,4.95],[-.6,4.8],[-.7,4.6]],.03)}
 }}return[f,b]}
// ---- background
const soft=(D0,px,fn)=>{const c=mk(D0.canvas.width,D0.canvas.height);fn(c.getContext('2d'));D0.save();D0.filter=`blur(${px}px)`;D0.drawImage(c,0,0);D0.restore()};
export function sky(){const W=4096,H=1024,c=mk(W,H),D=c.getContext('2d'),R=rng(5);const G=D.createLinearGradient(0,0,0,H);G.addColorStop(0,'#4f98cc');G.addColorStop(.5,'#7ab6da');G.addColorStop(1,'#c6e1e4');D.fillStyle=G;D.fillRect(0,0,W,H);
 soft(D,7,D=>{for(let k=0;k<46;k++){const x=R(W-300,300),y=R(H*.9,H*.25),w=R(190,80),h=w*R(.17,.1);for(let i=0;i<16;i++){D.fillStyle=`rgba(243,249,249,${R(.55,.25)})`;D.beginPath();D.ellipse(x+R(w,-w)*.7,y+R(h,-h)*.7-R(h)*.8,R(w*.4,w*.13),R(h*.8,h*.35),-.04,0,7);D.fill()}}});return c}
export function ground(){const N=4096,U=N/64,c=mk(N,N),D=c.getContext('2d'),R=rng(21);const p=(x,z)=>[(x+32)*U,(z+42)*U]; // x -32..32, z -42..22
 const G=D.createLinearGradient(0,0,0,N);G.addColorStop(0,'#86b250');G.addColorStop(.5,'#72a83f');G.addColorStop(.75,'#5f9833');G.addColorStop(1,'#4a7d27');D.fillStyle=G;D.fillRect(0,0,N,N);
 soft(D,9,D=>{for(let i=0;i<900;i++){D.fillStyle=['rgba(160,200,90,.3)','rgba(52,104,36,.28)','rgba(120,172,64,.3)'][i%3];const[x,y]=p(R(32,-32),R(22,-42));D.beginPath();D.ellipse(x,y,R(150,40),R(46,14),R(.3,-.3),0,7);D.fill()}});
 for(let i=0;i<9000;i++){const[x,y]=p(R(32,-32),R(22,-42));D.strokeStyle=['rgba(48,98,34,.35)','rgba(176,212,104,.35)'][i%2];D.lineWidth=2;D.beginPath();D.moveTo(x,y);D.lineTo(x+R(5,-5),y-R(22,8));D.stroke()}
 for(let i=0;i<2600;i++){const[x,y]=p(R(32,-32),R(22,-42));D.fillStyle=['#efeedd','#e0aab6','#e6d06c','#cf7e74'][i%4];D.beginPath();D.arc(x,y,R(5,2.5),0,7);D.fill()}
 const cr=(q,w)=>{const s=q.map(a=>p(...a));vein(D,s,w*U*1.8,'rgba(46,62,22,.4)',rng(3),false);vein(D,s,w*U*1.4,'rgba(46,62,22,.4)',rng(3),false);vein(D,s,w*U,'#241f16',rng(3),false)};
 for(let i=0;i<9;i++){let a=i*.7+R(.4),x=.2,z=.3,q=[[x,z]];for(let j=0;j<6;j++){a+=R(.6,-.6);x+=Math.cos(a)*R(2.2,1.1);z+=Math.sin(a)*R(2.2,1.1);q.push([x,z]);if(j==2){let b=a+R(1.2,.6)*(i%2?1:-1),X=x,Z=z,r=[[X,Z]];for(let k=0;k<4;k++){b+=R(.5,-.5);X+=Math.cos(b)*1.2;Z+=Math.sin(b)*1.2;r.push([X,Z])}cr(r,.1)}}cr(q,.2)}
 return c}
export function tree(seed){const W=512,H=640,c=mk(W,H),D=c.getContext('2d'),R=rng(seed);D.fillStyle='#3a3526';D.fillRect(W*.485,H*.62,W*.03,H*.38);
 for(const[col,ox,oy,m,n,al]of[['#294328',0,0,1,260,1],['#3d5c37',-.04,-.03,.9,170,.7],['#527240',-.12,-.08,.74,120,.6],['#6d8d57',-.2,-.13,.52,60,.55]])for(let i=0;i<n;i++){const a=R(6.28),r=Math.sqrt(R())*m,q=Math.sin(a)*r,w=W*.36,ww=w*(1-.5*Math.max(0,-q));D.globalAlpha=al;D.fillStyle=col;D.beginPath();D.ellipse(W/2+Math.cos(a)*r*ww+ox*w,H*.47+q*H*.4+oy*H*.7,R(w*.17,w*.06),R(w*.12,w*.045),R(3),0,7);D.fill()}return c}
export function tuft(seed){const W=256,c=mk(W,W),D=c.getContext('2d'),R=rng(seed);for(let i=0;i<34;i++){const x=W/2+R(90,-90),h=R(170,60)*(1-Math.abs(x-W/2)/170),b=R(40,-40),w=R(7,4);D.fillStyle=['#3f7a2a','#5a9434','#79b046','#97c75c'][i%4];D.beginPath();D.moveTo(x-w,W);D.quadraticCurveTo(x-w*.3,W-h*.6,x+b,W-h);D.quadraticCurveTo(x+w*.8,W-h*.5,x+w,W);D.fill()}
 if(seed%3==0)for(let i=0;i<4;i++){const x=W/2+R(70,-70),y=W-R(180,90);D.strokeStyle='#4f8a2f';D.lineWidth=3;D.beginPath();D.moveTo(x,W);D.lineTo(x,y);D.stroke();D.fillStyle='#f3f1e2';for(let j=0;j<5;j++){D.beginPath();D.arc(x+5*Math.cos(j*1.257),y+5*Math.sin(j*1.257),4.2,0,7);D.fill()}D.fillStyle='#c98f2a';D.beginPath();D.arc(x,y,3,0,7);D.fill()}return c}
export function rock(){const c=mk(1024,512),D=c.getContext('2d'),R=rng(9);D.fillStyle='#7b6c5b';D.fillRect(0,0,1024,512);for(let i=0;i<420;i++){D.fillStyle=['rgba(58,47,40,.5)','rgba(158,142,118,.5)','rgba(104,90,76,.6)'][i%3];const x=R(1024),y=R(512),w=R(34,8),h=R(110,30);D.beginPath();D.moveTo(x,y);D.lineTo(x+w,y+R(20));D.lineTo(x+w*.8,y+h);D.lineTo(x-w*.2,y+h*.8);D.fill()}return c}
