"""Small drawing kit: smooth contours from points, flat fills, one shadow tone, thin tapered ink. Writes SVG."""
import math
def path(pts,closed=False,t=.5):
    # points: (x,y) smooth, (x,y,1) hard corner -> cubic bezier path
    n=len(pts);P=[p[:2] for p in pts];K=[len(p)>2 and p[2] for p in pts];g=lambda i:P[i%n] if closed else P[max(0,min(n-1,i))]
    d=f'M{P[0][0]:.1f},{P[0][1]:.1f}'
    for i in range(n if closed else n-1):
        a,b,c,e=g(i-1),g(i),g(i+1),g(i+2);L=math.dist(b,c)
        def tan(p,q,r):
            v=(r[0]-p[0],r[1]-p[1]);m=math.hypot(*v) or 1;return v[0]/m,v[1]/m
        u=tan(a,b,c) if not K[i] else tan(b,b,c);w=tan(b,c,e) if not K[(i+1)%n] else tan(b,c,c)
        k=L*.36;d+=f' C{b[0]+u[0]*k:.1f},{b[1]+u[1]*k:.1f} {c[0]-w[0]*k:.1f},{c[1]-w[1]*k:.1f} {c[0]:.1f},{c[1]:.1f}'
    return d+('Z' if closed else '')
def taper(pts,w,a=.15,b=.1,mid=.45):
    # ink stroke whose width swells to w and thins to a*w / b*w at its ends
    S=[]
    n=len(pts)
    for i in range(n-1):
        p0,p1,p2,p3=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(n-1,i+2)]
        for s in range(14):
            t=s/14;S.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t**3) for k in(0,1)))
    S.append(pts[-1][:2]);m=len(S);L=[];R=[]
    for i,(x,y) in enumerate(S):
        q=S[min(m-1,i+1)];p=S[max(0,i-1)];dx,dy=q[0]-p[0],q[1]-p[1];h=math.hypot(dx,dy) or 1;f=i/(m-1)
        e=a+(1-a)*math.sin(min(1,f/mid)*math.pi/2) if f<mid else b+(1-b)*math.cos((f-mid)/(1-mid)*math.pi/2);o=w*.5*e;L.append((x-dy/h*o,y+dx/h*o));R.append((x+dy/h*o,y-dx/h*o))
    return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in L+R[::-1])+'Z'
class Art:
    def __init__(s,w=1920,h=1080,ink='#1a1216'): s.o=[];s.defs=[];s.w,s.h,s.ink=w,h,ink;s.n=0
    def raw(s,x): s.o.append(x)
    def fill(s,pts,c,line=3.2,shade=(),sc=None,closed=True):
        d=path(pts,True);s.n+=1;i=f'c{s.n}';s.defs.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>');s.o.append(f'<path d="{d}" fill="{c}"/>')
        if shade: s.o.append(f'<g clip-path="url(#{i})">'+''.join(f'<path d="{path(q,True)}" fill="{k if isinstance(k,str) else sc}"/>' for q,k in((z if isinstance(z,tuple) and isinstance(z[1],str) else (z,None)) for z in shade))+'</g>')
        if line: s.o.append(f'<path d="{d}" fill="none" stroke="{s.ink}" stroke-width="{line}" stroke-linejoin="round"/>')
        return i
    def line(s,pts,w=3.2,a=.15,b=.1,c=None,mid=.45): s.o.append(f'<path d="{taper(pts,w,a,b,mid)}" fill="{c or s.ink}"/>')
    def svg(s,bg=''): return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}"><defs>{"".join(s.defs)}</defs>{bg}{"".join(s.o)}</svg>'
