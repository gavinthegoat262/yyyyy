import json,random,sys
from people import head
from mech import *
L=lambda a,b,t:a+(b-a)*t
def ease(t): t=max(0,min(1,t));return t*t*(3-2*t)
def out(t): t=max(0,min(1,t));return 1-(1-t)**3
def seg(f,a,b): return max(0,min(1,(f-a)/(b-a)))
def mix(p,q,t): return {k:(tuple(L(a,b,t) for a,b in zip(p[k],q[k])) if isinstance(p[k],tuple) else L(p[k],q[k],t)) for k in p}
def cam(A,cx,cy,z,sx=0,sy=0): A.o=[f'<g transform="translate({960+sx:.1f} {540+sy:.1f}) scale({z:.4f}) translate({-cx:.1f} {-cy:.1f})">']+A.o+['</g>']
def lines(cx,cy,n,r0,seed,op=.9,col='#fff',w=.012):
    R=random.Random(seed);o=''
    for _ in range(n):
        a=R.uniform(0,2*math.pi);r=r0*R.uniform(.8,1.5);q=R.uniform(.3,1)*w;o+=f'<path d="M{cx+math.cos(a)*r:.0f},{cy+math.sin(a)*r:.0f}L{cx+math.cos(a-q)*2400:.0f},{cy+math.sin(a-q)*2400:.0f}L{cx+math.cos(a+q)*2400:.0f},{cy+math.sin(a+q)*2400:.0f}Z" fill="{col}" opacity="{op*R.uniform(.6,1):.2f}"/>'
    return o
HERO_C=dict(skin='#d49a6c',skin2='#a36c48',hair='#1b1c26',hair2='#3d4358',iris='#8a5a24',face='translate(858 520) scale(1.11) translate(-858 -520)')
I=M()
def suit_bust(A):
    plate(A,I,[(560,905),(700,850),(800,790,1),(1170,790,1),(1290,842),(1420,890),(1500,1120,1),(480,1120,1)],'dark',.1)
    plate(A,I,[(868,650,1),(1130,560,1),(1150,800,1),(985,900,1),(830,810,1)],'dark',.2);seam(A,I,[(850,770),(960,812),(1130,740)],3);seam(A,I,[(846,800),(970,850),(1140,776)],3)
    plate(A,I,[(560,890,1),(760,850,1),(955,935,1),(950,1120,1),(520,1120,1)],'steel',.09,.012,gl=streak(700,900,200,18))
    plate(A,I,[(1420,885,1),(1220,850,1),(1015,935,1),(1022,1120,1),(1460,1120,1)],'steel',.16,.012,gl=streak(1190,910,190,18))
    plate(A,I,[(985,890,1),(1030,940,1),(1024,1120,1),(948,1120,1),(942,940,1)],'mid',.25,.03)
    plate(A,I,[(770,770,1),(826,770,1),(985,905,1),(955,948,1),(720,850,1)],'mid',.2,.03);plate(A,I,[(1200,765,1),(1146,765,1),(985,905,1),(1015,948,1),(1250,850,1)],'mid',.2,.03)
    plate(A,I,[(290,1120,1),(300,1000),(380,890),(520,846),(640,880),(690,980),(690,1120,1)],'steel',.13,.012,gl=streak(470,890,170,16));plate(A,I,[(1320,1120,1),(1320,990),(1370,885),(1490,846),(1620,895),(1690,1010),(1700,1120,1)],'steel',.18,.012,gl=streak(1480,890,150,16))
    seam(A,I,[(320,1040),(480,985),(686,1030)],3);seam(A,I,[(1326,1030),(1500,985),(1690,1050)],3);bolt(A,I,600,1000,10);bolt(A,I,1400,1000,10)
CAP=[(776,362,1),(766,262),(808,146),(910,82),(1034,74),(1140,122),(1196,232),(1206,372,1),(1064,366,1),(900,326)]
FACE=[(772,348,1),(900,310,1),(1066,352,1),(1092,470),(1076,585),(1040,672,1),(984,716,1),(898,716,1),(842,664,1),(796,560),(776,440)]
def shotA(f):
    """close-up: his face, the mask drops and locks, the eyes switch on"""
    A=Art();suit_bust(A)
    plate(A,I,[(1064,360,1),(1206,360,1),(1200,520),(1150,640),(1090,716,1),(1036,690,1),(1070,560)],'dark',.1)
    drop=24;t=seg(f,drop,drop+5)
    if f<drop+6:
        A.defs.append('<clipPath id="open"><path d="M782,312H1120V480L1086,600L1040,690L960,730H860L790,640L778,500Z"/></clipPath>');A.raw('<g clip-path="url(#open)">');head(A,HERO_C,'calm','wild');A.raw('</g>')
        if f in(12,13,14):  # blink
            for q in([(800,424),(838,418),(876,432),(872,460),(836,470),(804,458)],[(908,434),(960,412),(1030,416),(1026,440),(980,466),(924,470)]): A.fill(q,'#d49a6c',0)
            A.line([(804,448),(838,460),(874,456)],7,.4,.3);A.line([(918,462),(968,460),(1026,440)],7.5,.4,.3)
    plate(A,I,CAP,'steel',.14,.014,gl=streak(870,130,130,16));plate(A,I,[(936,76,1),(1000,72,1),(960,220,1),(930,322,1),(884,322,1),(890,210,1)],'mid',.2,.03)
    seam(A,I,[(1010,96),(1080,200),(1100,366)],3)
    plate(A,I,[(1088,352,1),(1206,366,1),(1204,500),(1160,630),(1090,728,1),(1040,672,1),(1078,580),(1094,470)],'steel',.2,.02);plate(A,I,[(1124,400,1),(1176,404,1),(1174,490,1),(1130,520,1)],'dark',.2,.05);bolt(A,I,1112,600,8)
    plate(A,I,[(838,656,1),(898,706,1),(984,706,1),(1042,664,1),(1090,728,1),(1008,772,1),(900,772,1),(842,728,1)],'mid',.2,.03);plate(A,I,[(770,352,1),(790,356,1),(804,540),(842,660,1),(842,728,1),(792,620),(766,470)],'mid',.3,.05)
    if f>=drop:
        dy=L(-430,0,t*t);F=M(0,dy);g=0 if f<48 else (1.5 if f<50 else .35 if f<52 else 1.+.12*math.sin(f*.5));
        if f==drop+3: A.raw(f'<path d="M790,{dy+60:.0f}L820,{dy-330:.0f}H1050L1076,{dy+60:.0f}Z" fill="{HI}" opacity=".55"/>')
        plate(A,F,FACE,'steel',.13,.014,gl=streak(870,480,90,13))
        plate(A,F,[(774,352,1),(840,330,1),(896,402,1),(966,330,1),(1066,348,1),(1078,404,1),(990,404,1),(898,462,1),(850,420,1),(776,414,1)],'steel',.16,.02)
        eye(A,F,[(800,428,1),(874,464,1),(868,484,1),(812,466,1)],g);eye(A,F,[(916,466,1),(1040,420,1),(1026,460,1),(926,488,1)],g)
        plate(A,F,[(812,572,1),(872,592,1),(900,574,1),(940,592,1),(1064,560,1),(1036,664,1),(984,712,1),(898,712,1),(846,660,1)],'mid',.16,.02);seam(A,F,[(858,644),(905,622),(1004,620)],5);seam(A,F,[(872,672),(915,652),(988,650)],4.4);seam(A,F,[(1080,470),(1046,510),(1062,560)],3);seam(A,F,[(788,480),(806,520),(812,572)],3)
    z=1.04+.16*ease(f/84);sh=0
    if drop+5<=f<drop+13: sh=(13-(f-drop))*(1 if f%2 else -1)*1.8
    if 48<=f<54: z+=.03
    if f==drop+5: A.raw(lines(930,440,34,620,5,.95))
    if drop+5<=f<drop+13:
        q=f-drop-5;R=random.Random(9)
        for _ in range(16): a=R.uniform(-.9,.5)+(math.pi if R.random()<.5 else 0);d=170+q*R.uniform(16,46);x,y=930+math.cos(a)*d*1.15,560+math.sin(a)*d+q*q*1.5;l=max(2,26-q*3);A.raw(f'<path d="M{x:.0f},{y:.0f}l{math.cos(a)*l:.0f},{math.sin(a)*l:.0f}" stroke="#fff6dc" stroke-width="4" stroke-linecap="round"/>')
    cy=L(500,470,ease(f/84));cam(A,945,cy,z,sh,sh*.6)
    return A,('face',-160+(945-945)-20*f/84+sh*.4,-150+sh*.3,2238/2238*1.02+.05*f/84,2238)
P0=dict(x=0.,y=0.,k=1.,lean=0.,head=0.,hy=0.,br=0.,g=1.,aL=(16.,-10.),aR=(-14.,8.),lL=(13.,-8.),lR=(-12.,7.),leg=1.,fk=1.)
def P(**k): return {**P0,**{a:(tuple(map(float,b)) if isinstance(b,tuple) else float(b)) for a,b in k.items()}}
def shotB(f):
    """full body: rise from the boots to the mask, fists clench, crouch, launch"""
    idle=P();stand=P(**HERO);crouch=P(lean=0,head=0,hy=20,leg=.72,aL=(44,-58),aR=(-44,58),lL=(27,-30),lR=(-27,30),fk=1.08);fly=P(aL=(9,-4),aR=(-9,4),lL=(3,-1),lR=(-3,1),head=0,hy=-4,leg=1.04)
    d=f-f%2
    j=mix(idle,stand,out(seg(d,44,52)));up=0
    if d>=64: j=mix(stand,crouch,ease(seg(d,64,74)))
    if d>=82: j=mix(crouch,fly,out(seg(d,82,86)))
    if f>=82: up=1950*((f-82)/18)**1.6+(900*((f-95)/6)**2 if f>95 else 0)
    j['br']=math.sin(d*.16)*.8 if d<64 else 0;j['g']=1.5 if 46<=f<49 else 1.
    A=Art();fl=1012-(1-j['leg'])*0;foot=36+(226+214)*j['leg']+58
    y=1012-foot*.96*(1 if d<82 else 1)-up;j.update(x=960,y=y,k=.96)
    ground(A,960,1012,max(40,270-up*.25))
    if 82<=f:
        q=f-82;puffs(A,[(960+s*(120+q*30*v),1010-q*4*w,(46+q*7)*w*max(.0,1-max(0,q-14)/16)) for s in(-1,1) for v,w in((.5,1.2),(1.1,1.),(1.9,.75))])
    figure(A,j)
    if f>=84:
        q=f-84;R=random.Random(3)
        for _ in range(16): x=960+R.uniform(-250,250);l=R.uniform(250,800);w=R.uniform(3,11);o0=y+500+R.uniform(0,120);A.raw(f'<path d="M{x-w:.0f},{o0:.0f}L{x:.0f},{o0+l:.0f}L{x+w:.0f},{o0:.0f}Z" fill="#fff" opacity=".8"/>')
    t=ease(seg(f,4,40));z=L(2.5,1,t);cy=L(860,540,t);cx=960
    if f>=84: cy=540-(1950*((f-82)/18)**1.6)*.95
    sh=0
    if 83<=f<92: sh=(92-f)*(1 if f%2 else -1)*2
    # background shares the same camera, a little slower
    cam(A,cx,cy,z,sh,sh*.5);bz=1+(z-1)*.8
    S=.837*bz;return A,('heat',960-1505*S+sh*.6,min(-6,540-((cy-540)*bz)-1720*S+sh*.3),S*1.0,3010)
def bigfist(A,m):
    # fist seen from the front, knuckles toward us
    plate(A,m,[(-96,-60,1),(-60,-92,1),(64,-92,1),(98,-58,1),(100,40,1),(66,84,1),(-62,84,1),(-98,44,1)],'dark',.12)
    for i,x in enumerate((-92,-45,2,49)): plate(A,m,[(x,-66,1),(x+8,-84,1),(x+36,-84,1),(x+44,-66,1),(x+44,18,1),(x+36,32,1),(x+8,32,1),(x,18,1)],'steel',.2,.05,gl=streak(x+20,-72,40,5));seam(A,m,[(x+3,-26),(x+22,-20),(x+41,-26)],2.4)
    plate(A,m,[(-84,30,1),(-50,16,1),(26,26,1),(50,46,1),(36,76,1),(-40,80,1),(-80,66,1)],'mid',.2,.04);seam(A,m,[(-18,22),(-12,50),(-18,78)],2.6)
def shotC(f):
    """in the sky: pulls back, then drives a fist straight into the camera"""
    d=f-f%2;hov=math.sin(d*.18)*10;A=Art();hit=40
    rest=P(aL=(24,-46),aR=(-22,40),lL=(6,-4),lR=(-6,4));wind=P(lean=11,head=-9,hy=8,aL=(74,-104),aR=(-34,96),lL=(10,-10),lR=(-4,10));punch=P(lean=-13,head=10,hy=10,aL=(30,-60),aR=(-40,74),lL=(8,-8),lR=(-8,8))
    j=mix(rest,wind,ease(seg(d,12,26)));
    if f>=36: j=mix(wind,punch,out(seg(f,36,hit)))
    j['g']=1.4 if 26<=f<36 else 1.;k=L(1.7,1.95,ease(f/36));j.update(x=960+(110*out(seg(f,36,hit)) if f>=36 else 0),y=1010+hov,k=k);hy=j['y']
    if f>=36:  # near arm is replaced by a foreshortened arm: rings growing toward us
        figure(A,{**j,'noL':1});t=(seg(f,36,hit))**2 if f<hit else 1+.02*(f-hit)
        sx,sy=j['x']-300,hy-420;ex,ey=L(sx-10,650,min(1,t)),L(sy+30,735,min(1,t));fs=L(.9,3.5,t) if t<1 else 3.5*(1+.012*(f-hit))
        for i in range(5): u=(i+.4)/5.2;r=L(70,86*fs,u**1.5);cx,cy=L(sx,ex,u),L(sy,ey,u);plate(A,M(cx,cy,8,r/60),[(-60,-28,1),(-28,-60,1),(28,-60,1),(60,-28,1),(60,28,1),(28,60,1),(-28,60,1),(-60,28,1)],'steel' if i%2 else 'mid',.14,.02)
        bigfist(A,M(ex,ey,-6,fs))
    else: figure(A,j)
    pre=''
    if f>=36: pre=f'<rect x="-900" y="-900" width="3800" height="2900" fill="{"#2c3440" if f<hit+4 else "#5f6c79"}"/>'+lines(930,540,120,240,f//2,1,'#dfe7ec',.02)
    A.o.insert(0,pre)
    if f in(hit,hit+1): A.raw('<rect x="-900" y="-900" width="3800" height="2900" fill="#fff" opacity=".85"/>')
    sh=(12-(f-hit))*(1 if f%2 else -1)*3 if hit<=f<hit+12 else 0
    cam(A,960,540,1.02,sh,sh*.6);return A,('A',-90-f*.9,-120+hov*.6,1.03,2100)
SH=dict(A=(shotA,84),B=(shotB,102),C=(shotC,60))
def svg(n,f):
    A,b=SH[n][0](f);return dict(name=f'{n}{f:03d}',svg=A.svg(),bg=b)
if __name__=='__main__':
    out_=[];
    for a in sys.argv[2:]:
        n,_,fs=a.partition(':')
        for f in(map(int,fs.split(',')) if fs else range(SH[n][1])): out_.append(svg(n,f))
    json.dump(out_,open(sys.argv[1],'w'))
