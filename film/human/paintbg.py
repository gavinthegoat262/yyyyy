"""Coastal headland backgrounds in flat cel style: two tones a form, one hard shadow shape, sparse clean line.
usage: python paintbg.py [name ...]   -> ../tex/h_<name>_{sky.jpg,far.png,near.png,front.png} + h_plates.json"""
import os, sys, json, math, random
import numpy as np, cv2, skia
cv2.setNumThreads(1)
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
W = 5760
INK = '#222c34'
SPEC = {'meadow': (2160, .58), 'coast': (2160, .58), 'low': (2400, .80), 'close': (2160, .62), 'track': (2160, .45)}
STRIP = {'meadow': .12, 'coast': .215, 'low': .17, 'close': .12, 'track': .085}   # visible sea, share of ground height
RISE = {'meadow': 500, 'coast': 500, 'low': 800, 'close': 400, 'track': 270}       # tall headland above the horizon
MASSES = ((2020, 1150, 1.0), (5330, 1250, .86))                                    # left x, width, height factor

def grade(r, g, b):
    """pull every paint towards a calmer, slightly darker range so the fighters stay the brightest things in frame"""
    l = .3 * r + .59 * g + .11 * b; green = g > r and g > b and l < .8; k = .24 + (.14 if green else 0); warm = .02 * l if green else 0
    return tuple(max(0, min(1, (c * (1 - k) + l * k) * (.90 if l < .8 else .97) + w)) for c, w in ((r, warm * 2), (g, 0), (b, 0)))

def col(h, a=1.0):
    return skia.Color4f(*grade(*(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))), a)

def mix(a, b, t):
    t = max(0, min(1, t))
    return '#%02x%02x%02x' % tuple(int(round(int(a[i:i+2], 16) * (1 - t) + int(b[i:i+2], 16) * t)) for i in (1, 3, 5))

def path(pts, close=True):
    p = skia.Path()
    p.moveTo(float(pts[0][0]), float(pts[0][1]))
    for x, y in pts[1:]:
        p.lineTo(float(x), float(y))
    if close:
        p.close()
    return p

def smooth(pts):
    n = len(pts); p = skia.Path()
    m = lambda i: ((pts[i % n][0] + pts[(i+1) % n][0]) / 2, (pts[i % n][1] + pts[(i+1) % n][1]) / 2)
    p.moveTo(*map(float, m(0)))
    for i in range(1, n + 1):
        p.quadTo(float(pts[i % n][0]), float(pts[i % n][1]), *map(float, m(i)))
    p.close()
    return p

class Layer:
    def __init__(s, H):
        s.H = H; s.s = skia.Surface(W, H); s.c = s.s.getCanvas(); s.c.clear(skia.ColorTRANSPARENT)

    def fill(s, p, h, a=1.0, clip=None):
        """draw a path on the wrapping panorama; a clip narrower than the panorama wraps with it"""
        b = p.getBounds(); pt = skia.Paint(Color4f=col(h, a), AntiAlias=True)
        for dx in (-W, 0, W):
            if b.right() + dx < 0 or b.left() + dx > W: continue
            s.c.save()
            world = clip is not None and clip.getBounds().width() >= W
            if world: s.c.clipPath(clip, skia.ClipOp.kIntersect, True)
            s.c.translate(dx, 0)
            if clip is not None and not world: s.c.clipPath(clip, skia.ClipOp.kIntersect, True)
            s.c.drawPath(p, pt); s.c.restore()

    def line(s, pts, w, color=INK, taper=True, clip=None):
        """one clean pen stroke, thicker in the middle"""
        d = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            m = max(1, int(math.hypot(bx - ax, by - ay) / 14))
            d += [(ax + (bx - ax) * j / m, ay + (by - ay) * j / m) for j in range(1, m + 1)]
        lf, rt = [], []
        for i, (x, y) in enumerate(d):
            x0, y0 = d[max(0, i - 1)]; x1, y1 = d[min(len(d) - 1, i + 1)]
            ln = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
            u = i / max(1, len(d) - 1)
            h = w * .5 * ((.35 + .65 * math.sin(math.pi * (.06 + .88 * u)) ** .5) if taper else 1)
            lf.append((x + nx * h, y + ny * h)); rt.append((x - nx * h, y - ny * h))
        s.fill(path(lf + rt[::-1]), color, clip=clip)

    def rgba(s):
        return s.s.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).copy()

class PN:
    """periodic 1-D value noise, period W"""
    def __init__(s, seed, cells):
        r = np.random.default_rng(seed); s.n = cells; s.v = r.random(cells) * 2 - 1
    def __call__(s, x):
        u = np.asarray(x, float) / W * s.n; i = np.floor(u).astype(int); f = u - i; f = f * f * (3 - 2 * f)
        return s.v[i % s.n] * (1 - f) + s.v[(i + 1) % s.n] * f

def rough(rng, pts, amp, step):
    """hand-cut edge on a closed polygon"""
    out = []
    for i in range(len(pts)):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
        ln = math.hypot(bx - ax, by - ay) or 1
        m = max(1, int(ln / step)); nx, ny = -(by - ay) / ln, (bx - ax) / ln
        for j in range(m):
            d = rng.uniform(-amp, amp) if j else 0
            out.append((ax + (bx - ax) * j / m + nx * d, ay + (by - ay) * j / m + ny * d))
    return out

# ------------------------------------------------------------------ sky
def cloud(L, rng, cx, base, w, h, white, shade):
    """a billowing cumulus: round lobes piled into two or three uneven towers, one hard shadow along the underside"""
    lobes = []; n = rng.randint(2, 3); lead = rng.randrange(n)
    for t in range(n):                                       # towers
        tx = cx + w * ((t + .5) / n - .5) * .72 + rng.uniform(-.05, .05) * w
        th = h * (1.0 if t == lead else rng.uniform(.42, .68)); tw = w / n * (.62 if t == lead else .5); y = base; k = 0
        while y > base - th * .86:
            u = (base - y) / th; r = max(tw * (.50 - .20 * u) * rng.uniform(.85, 1.15), w * .10)
            for sd in (-1, 1): lobes.append((tx + sd * tw * (.66 - .40 * u) * rng.uniform(.75, 1.2), y - r * .45, r))
            y -= r * rng.uniform(.62, .85); k += 1
    r0 = h * .15
    for sd in (-1, 1):                                       # low trailing lobes that shrink outwards
        x = cx + sd * w * .36; r = h * rng.uniform(.19, .25)
        for _ in range(4): lobes.append((x, base - r * .55, r)); x += sd * r * rng.uniform(.95, 1.2); r *= rng.uniform(.62, .78)
    sil = skia.Path(); sil.setFillType(skia.PathFillType.kWinding)
    for x, y, r in lobes: sil.addOval(skia.Rect.MakeXYWH(float(x - r * 1.12), float(y - r), float(2.24 * r), float(2 * r)))
    x0, x1 = cx - w, cx + w
    ph = rng.uniform(0, 6)
    def above(lift, amp, waves):                             # everything over a gently scalloped line
        q = skia.Path(); xs = np.linspace(x0, x1, 160); ys = base - lift - amp * np.abs(np.sin((xs - x0) / (x1 - x0) * math.pi * waves + ph + .6 * np.sin((xs - x0) / w * 5)))
        q.addPoly([skia.Point(float(x0), float(base - 3 * h)), skia.Point(float(x1), float(base - 3 * h))] + [skia.Point(float(a), float(b)) for a, b in zip(xs[::-1], ys[::-1])], True); return q
    cut = above(0, h * .035, 9)
    sil = skia.Op(sil, cut, skia.PathOp.kIntersect_PathOp)
    L.fill(sil, shade)
    lit = skia.Path(); lit.setFillType(skia.PathFillType.kWinding)
    for x, y, r in lobes:                                    # light comes from the upper left
        u = (base - y) / h; q = r * (.80 + .16 * min(1, u * 1.6)); lit.addOval(skia.Rect.MakeXYWH(float(x - r * .20 - q * 1.12), float(y - r * (.30 - .12 * u) - q), float(2.24 * q), float(2 * q)))
    big = skia.Op(skia.Op(lit, above(h * .10, h * .13, 7), skia.PathOp.kIntersect_PathOp), sil, skia.PathOp.kIntersect_PathOp)
    fillers = skia.Path(); fillers.setFillType(skia.PathFillType.kWinding)
    for x, y, r in lobes:                                    # no slivers of shadow between neighbours higher up
        if y < base - h * .22: fillers.addOval(skia.Rect.MakeXYWH(float(x - r * .95), float(y - r * .75), float(1.6 * r), float(1.7 * r)))
    big = skia.Op(big, skia.Op(fillers, above(h * .10, h * .13, 7), skia.PathOp.kIntersect_PathOp), skia.PathOp.kUnion_PathOp)
    L.fill(skia.Op(big, sil, skia.PathOp.kIntersect_PathOp), white)

def sky(name, H, hz):
    rng = random.Random({'meadow': 3, 'coast': 8, 'low': 5, 'close': 13, 'track': 21}[name])
    y = np.arange(H, dtype=np.float32)
    stops = [(0, '#1f55a0'), (.42, '#2f74bc'), (.72, '#589bd0'), (.9, '#8cc2e2'), (1.0, '#b4dbe8')]
    ys = np.array([p * hz for p, _ in stops]); cs = np.array([[v * 255 for v in grade(*(int(c[i:i+2], 16) / 255 for i in (1, 3, 5)))] for _, c in stops], np.float32)
    img = np.stack([np.interp(y, ys, cs[:, j]) for j in range(3)], 1).astype(np.float32)[:, None, :].repeat(W, 1)
    L = Layer(H)
    n = 4
    for i in range(n):                                      # few, big
        cx = (i + rng.uniform(.3, .7)) * W / n
        if name == 'track':
            cloud(L, rng, cx, hz - rng.uniform(320, 520), rng.uniform(900, 1200), rng.uniform(210, 290), '#f3f5f0', '#a9c3de')
            continue
        big = {'low': 1.35, 'close': 1.15}.get(name, 1.0) * (1.0, .72, .92, .66)[i]
        base = hz - rng.uniform(430, 620) * {'low': 1.45}.get(name, 1.0)
        cloud(L, rng, cx, base, rng.uniform(900, 1150) * big, rng.uniform(430, 540) * big, '#f4f6f1', '#a9c3de')
    for i in range(3):                                      # low on the horizon, pale
        cx = (i + rng.uniform(.1, .9)) * W / 3
        cloud(L, rng, cx, hz - rng.uniform(150, 210), rng.uniform(380, 620), rng.uniform(90, 140), '#cfe6ee', '#a3cbe2')
    a = L.rgba().astype(np.float32); al = a[..., 3:] / 255
    img = img * (1 - al) + a[..., :3] * al
    img += np.random.default_rng(1).random(img.shape[:2], np.float32)[..., None] - .5
    return np.clip(img, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ far: sea, hills, headlands
def headland(L, rng, x0, w, top, water, hz, lit, dark, turf, turf_d, lw, haze=0.0):
    """a tall cliff mass: turf cap stepping down to one side, one shadow face, a few long clefts"""
    h = water - top
    f = lambda c: mix(c, '#a8cfe0', haze)
    prof = [(0, 0), (.035, .46), (.09, .74), (.11, .9), (.2, .96), (.34, 1.0), (.47, .93), (.55, .97), (.62, .78), (.71, .72), (.8, .5), (.9, .34), (1.0, .0)]
    pts = [(x0 + w * (u + (rng.uniform(-.012, .012) if 0 < u < 1 else 0)), water - h * v * rng.uniform(.95, 1.04)) for u, v in prof]
    sil = path(pts + [(x0 + w, water + 4), (x0, water + 4)])
    L.fill(sil, f(lit))
    split = [(x0 + w * u, y) for u, y in ((.5, top - 40), (.52, top + h * .2), (.45, top + h * .34), (.56, top + h * .52), (.5, top + h * .7), (.6, water + 10))]
    shadow = path(rough(rng, split + [(x0 + w + 20, water + 10), (x0 + w + 20, top - 40)], h * .022, 46))
    L.fill(shadow, f(dark), clip=sil)
    depth = [h * rng.uniform(.09, .2) for _ in pts]
    depth[3] *= 1.9; depth[7] *= 1.7
    low = [(px, py + d) for (px, py), d in zip(pts[1:-1], depth[1:-1])]
    cap = path(pts + low[::-1])
    cap = skia.Op(cap, sil, skia.PathOp.kIntersect_PathOp)
    L.fill(cap, f(turf)); L.fill(shadow, f(turf_d), clip=cap)
    L.line(pts, lw, f(INK), False)
    L.line([pts[0]] + low + [pts[-1]], lw * .7, f(INK), clip=sil)
    for u, a, b in ((.075, .42, .9), (.34, .3, .72), (.53, .24, .66), (.73, .45, .96)):
        L.line([(x0 + w * u, top + h * a), (x0 + w * (u + .018), top + h * (a + b) / 2), (x0 + w * (u + .004), top + h * ((a + b) / 2 + .06)), (x0 + w * (u + .03), top + h * b)], lw * .75, f(INK), clip=sil)
    for u, v, ln in ((.14, .46, .22), (.6, .56, .24)):
        x = x0 + w * u; y = top + h * v
        L.line([(x, y), (x + w * ln * .4, y + rng.uniform(-6, 8)), (x + w * ln * .55, y + h * .035), (x + w * ln, y + h * .03 + rng.uniform(-5, 9))], lw * .8, f(INK), clip=sil)
    for side_, bx, bw, bh in ((0, -.06, .34, .42), (1, .52, .42, .3)):      # buttresses overlapping the foot
        bx, bw, bh = x0 + w * bx, w * bw, h * bh
        q = [(bx + bw * u, water + 6 - bh * v * rng.uniform(.92, 1.08)) for u, v in ((0, 0), (.12, .62), (.3, .96), (.5, 1.0), (.66, .74), (.82, .66), (1.0, 0))]
        bs = path(q)
        L.fill(bs, f(mix(lit, dark, .12)))
        L.fill(path(rough(rng, [(bx + bw * .46, water - bh * 1.3), (bx + bw * .56, water - bh * .5), (bx + bw * .5, water - bh * .3), (bx + bw * .66, water + 20), (bx + bw * 1.2, water + 20), (bx + bw * 1.2, water - bh * 1.3)], 7, 34)), f(dark), clip=bs)
        L.fill(path(q[1:-1] + [(px, py + bh * .17) for px, py in q[-2:0:-1]]), f(turf if side_ == 0 else turf_d), clip=bs)
        L.line(q, lw, f(INK), False)
        L.line([(bx + bw * .3, water - bh * .7), (bx + bw * .32, water - bh * .45), (bx + bw * .29, water - bh * .2)], lw * .7, f(INK), clip=bs)
    for u0, u1 in ((-.04, .2), (.26, .41), (.5, .8), (.85, 1.03)):
        L.line([(x0 + w * u0, water + 4), (x0 + w * (u0 + u1) / 2, water + 9), (x0 + w * u1, water + 3)], lw * 2.2, '#e8f2f2')

def far_layer(name, hz, H):
    L = Layer(H); strip = (H - hz) * STRIP[name]; bottom = hz + max(strip * 2.2, 130)
    rng = random.Random(5)
    L.fill(path([(0, hz), (W, hz), (W, bottom), (0, bottom)]), '#2f719f')
    L.fill(path([(0, hz), (W, hz), (W, hz + strip * .18), (0, hz + strip * .18)]), '#5d9dbd')
    top2 = [(x, hz + strip * (.62 + .1 * float(PN(61, 13)(x)))) for x in range(0, W + 1, 80)]
    L.fill(path(top2 + [(W, bottom), (0, bottom)]), '#1f5782')
    for i in range(22):                                     # sparse long glints
        x = rng.uniform(0, W); y = hz + rng.uniform(.12, 1.0) * strip; w = rng.uniform(90, 300)
        L.line([(x, y), (x + w, y)], 3 + 4 * (y - hz) / strip, '#9cc8da')
    hills = [(560, 0), (700, 58), (860, 76), (1010, 56), (1150, 112), (1330, 92), (1480, 60), (1700, 34), (1900, 0)]
    k = RISE[name] / 500
    sil = path([(x, hz - h * k) for x, h in hills])
    L.fill(sil, '#6690bd')
    L.fill(path([(1150, hz - 112 * k), (1330, hz - 92 * k), (1700, hz - 34 * k), (1900, hz), (1330, hz), (1240, hz - 60 * k)]), '#53799f', clip=sil)
    # the far side of the bay: low, long and hazed
    headland(L, random.Random(31), 3360, 1750, hz - RISE[name] * .36, hz + strip * .34, hz, '#b7a485', '#655e74', '#4f8f38', '#2c5c33', 3.0, .14)
    for i, (x0, w, hk) in enumerate(MASSES):
        headland(L, random.Random(40 + i), x0, w, hz - RISE[name] * hk, hz + strip * .78, hz, '#bea47e', '#56485c', '#55922f', '#2a5a2e', 4.6)
    return L

# ------------------------------------------------------------------ near: the meadow
def boulder(L, rng, x, y, w, h, lw, lit='#a99f8f', dark='#565066'):
    """a squat weathered block: broad flat crown, two tones, clean edge"""
    j = lambda u, v: (x + w * (u + rng.uniform(-.04, .04)), y - h * (v + (rng.uniform(-.07, .07) if v > 0 else 0)))
    top = [j(-.5, 0), j(-.49, .5), j(-.33, .84), j(-.04, .93), j(.2, .9), j(.4, .72), j(.5, .34), j(.5, 0)]
    pts = top + [j(.3, -.07), j(-.3, -.06)]
    sil = path(pts)
    L.fill(sil, lit)
    k = rng.uniform(.06, .2)
    L.fill(path([(x + w * k, y - h * 1.3), (x + w, y - h * 1.3), (x + w, y + h), (x + w * (k + .12), y + h), (x + w * (k + .14), y - h * .3), (x + w * (k - .03), y - h * .62)]), dark, clip=sil)
    L.line(pts + [pts[0]], lw, INK, False)
    L.line([(x + w * k, y - h * .93), (x + w * (k - .03), y - h * .62), (x + w * (k + .1), y - h * .36)], lw * .7)

def blades(L, rng, x, y, h, n, color, spread=.7):
    for i in range(n):
        u = (i + rng.uniform(.1, .9)) / n * 2 - 1
        bx = x + u * h * spread * .5; hh = h * rng.uniform(.5, 1.0) * (1 - .3 * u * u); lean = u * hh * .55 + rng.uniform(-.1, .2) * hh
        p = skia.Path(); ww = h * .055
        p.moveTo(bx - ww, y); p.quadTo(bx - ww + lean * .15, y - hh * .72, bx + lean, y - hh); p.quadTo(bx + ww + lean * .3, y - hh * .6, bx + ww, y); p.close()
        L.fill(p, color)

def coast_edge(name, hz, H):
    d = (H - hz) * STRIP[name]; amp = {'coast': 1.0, 'meadow': .6, 'low': .5, 'close': .45, 'track': .25}[name]
    a, b = PN(21, 9), PN(22, 23)
    return lambda x: hz + d * (1 + amp * (.42 * a(x) + .12 * b(x)))

def lozenge(rng, x, y, rx, ry):
    pts = [(x - rx, y), (x - rx * .55, y - ry * rng.uniform(.6, 1.1)), (x + rx * .1, y - ry * rng.uniform(.4, .8)), (x + rx * .55, y - ry * rng.uniform(.7, 1.1)),
           (x + rx, y), (x + rx * .45, y + ry * rng.uniform(.6, 1.0)), (x - rx * .15, y + ry * rng.uniform(.3, .7)), (x - rx * .6, y + ry * rng.uniform(.6, 1.0))]
    return smooth(pts)

def near_layer(name, hz, H):
    rng = random.Random({'meadow': 11, 'coast': 23, 'low': 37, 'close': 41, 'track': 53}[name])
    L = Layer(H); D = H - hz; edge = coast_edge(name, hz, H)
    xs = np.arange(0, W + 1, 40.0)
    lip = [(x, float(edge(x % W))) for x in xs]
    ground = path(lip + [(W, H), (0, H)])
    # a short earth face below the turf, one shadow tone, one clean edge
    n2 = PN(77, 41)
    face = [(x, y + 24 + 13 * float(n2(x))) for x, y in lip]
    L.fill(ground, '#7d6a5c')
    under = path(lip + face[::-1])
    for i in range(14):
        x = rng.uniform(0, W); w = rng.uniform(120, 340)
        L.fill(path([(x, 0), (x + w, 0), (x + w * .75, H), (x + w * .1, H)]), '#4c4254', clip=under)
    turf = path(face + [(W, H), (0, H)])
    L.fill(turf, '#549633')
    L.fill(path(lip + [(x, y + 11 + 8 * float(n2(x * 2))) for x, y in lip[::-1]]), '#70ab3c')
    L.line(lip, 4.2, INK, False)
    top = hz + D * STRIP[name] * 1.45
    D2 = H - top
    if name == 'track':
        for i in range(46):                                 # long broad bands survive sideways blur
            u = rng.random(); y = top + u * D2
            L.fill(lozenge(rng, rng.uniform(0, W), y, rng.uniform(600, 1400), 14 + 62 * u), '#68a838' if i % 2 else '#3f7a2d', clip=turf)
    else:
        for i in range(9 if name != 'close' else 5):        # a few big sunlit swells
            u = (i + rng.random()) / 9; y = top + u * D2 * .72
            L.fill(lozenge(rng, rng.uniform(0, W), y, rng.uniform(420, 900) * (.5 + u), (16 + 70 * u)), '#69a93a', clip=turf)
    if name != 'track':
        for i, (gx, u, rw, rh) in enumerate(((250, .1, 620, 90), (1750, .2, 480, 66), (2650, .08, 760, 110), (4050, .17, 560, 80), (4850, .07, 700, 100))):
            y = top + D2 * u; k = .55 if name == 'close' else 1.0
            crest = [(gx - rw, y + 6), (gx - rw * .62, y - rh * .5 * k), (gx - rw * .2, y - rh * k), (gx + rw * .18, y - rh * .86 * k), (gx + rw * .55, y - rh * .42 * k), (gx + rw, y + 6)]
            bank = smooth(crest + [(gx + rw * .4, y + rh * .5), (gx - rw * .5, y + rh * .45)])
            L.fill(bank, '#63a638')
            L.fill(smooth([(gx + rw * .02, y - rh * 1.3), (gx + rw * 1.3, y - rh), (gx + rw * 1.2, y + rh), (gx + rw * .1, y + rh), (gx + rw * .34, y + rh * .1), (gx + rw * .1, y - rh * .45)]), '#3d7c2d', clip=bank)
            L.line([(gx - rw * .7, y - rh * .34 * k), (gx - rw * .42, y - rh * .66 * k), (gx - rw * .12, y - rh * .84 * k), (gx + rw * .2, y - rh * .74 * k), (gx + rw * .52, y - rh * .4 * k)], 3.6, INK)
    # one worn track of bare earth winding off
    for x0, sg in ((1150, 1), (4300, -1)):
        if name in ('close', 'track') and sg < 0: continue
        left, right = [], []
        for i in range(41):
            u = i / 40; y = top + D2 * (-.02 + 1.3 * u ** 1.6)
            x = x0 + sg * (330 * math.sin(u * 4.6) + 380 * u)
            half = 4 + 100 * u ** 1.7
            left.append((x - half, y)); right.append((x + half, y))
        L.fill(path(left + right[::-1]), '#b6945f', clip=turf)
        L.fill(path([(x + (rx - x) * .55, y) for (x, y), (rx, _) in zip(left, right)] + right[::-1]), '#937550', clip=turf)
        L.line(left[6:], 3.6, INK, clip=turf); L.line(right[10:], 3.0, INK, clip=turf)
    # one broad shaded foreground, a single hard edge
    a, b = PN(5, 7), PN(6, 19)
    shade = [(x, top + D2 * (.5 + .11 * float(a(x)) + .05 * float(b(x)))) for x in xs]
    sh = path(shade + [(W, H), (0, H)])
    L.fill(sh, '#24552c', .62, clip=turf)
    if name != 'close':
        for gx, u, w in ((760, .2, 300), (2150, .34, 190), (3560, .14, 260), (5050, .3, 340)):
            y = top + D2 * u
            L.fill(lozenge(rng, gx + 40, y + 6, w * .95, w * .09), '#2f662a', clip=turf)
            for dx, dy, ww, hh in ((-.3, -4, .58, .34), (.22, 0, .72, .52), (.62, 8, .34, .2)):
                boulder(L, rng, gx + dx * w, y + dy, ww * w, hh * w, 4.4)
            blades(L, rng, gx - w * .5, y + 16, w * .22, 6, '#2c6128', 1.0)
    for i in range({'close': 8, 'track': 14}.get(name, 34)):     # sparse drawn grass, big enough to read
        u = rng.uniform(.06, 1.0); y = top + D2 * u; x = (i + rng.uniform(.1, .9)) * W / {'close': 8, 'track': 14}.get(name, 34)
        blades(L, rng, x, y, 30 + 115 * u, rng.randint(5, 8), '#234d27' if u > .55 else '#33712a', .95)
    return L

# ------------------------------------------------------------------ front: framing rocks and banks
# (centre column, kind, width, top row): placed, from the shots' camera windows, on columns that stay
# at the side edges; anything that pans into the middle of a shot is kept below that shot's bottom row
CLUSTERS = {'close': ((2000, 'rock', 780, 1360), (4080, 'rock', 780, 1360)),
            'low': ((880, 'rock', 780, 1500), (3690, 'rock', 500, 1900))}
COAST = ((610, 'rock', 660, 1500), (3200, 'bank', 460, 1760), (5120, 'rock', 780, 1440))

def front_layer(name, hz, H):
    rng = random.Random(9); L = Layer(H)
    for cx, kind, w, top in CLUSTERS.get(name, COAST):
        h = (H - top) / .86
        if kind == 'rock':
            for dx, dy, ww, hh in ((-.14, .1, .66, 1.0), (.3, .12, .5, .66), (-.5, .04, .34, .48), (.12, -.04, .36, .42)):
                boulder(L, rng, cx + dx * w, H + 50, ww * w * 1.08, h * hh * .84 + 50, 8, '#8d8274', '#3c3650')
        else:
            crest = [(cx - w * .64, H + 10), (cx - w * .5, H - h * .26), (cx - w * .34, H - h * .3), (cx - w * .2, H - h * .56), (cx - w * .02, H - h * .5),
                     (cx + w * .1, H - h * .68), (cx + w * .28, H - h * .46), (cx + w * .42, H - h * .42), (cx + w * .66, H + 10)]
            sil = path(rough(rng, crest, 9, 60))
            L.fill(sil, '#2f6a2b')
            L.fill(path([(cx + w * .1, H - h), (cx + w * .8, H - h), (cx + w * .8, H + 40), (cx + w * .12, H + 40), (cx + w * .22, H - h * .28), (cx + w * .06, H - h * .42)]), '#1c452a', clip=sil)
            L.line(crest[1:-1], 6)
        for k in range(4):
            blades(L, rng, cx + (k - 1.5) * w * .3, H + 12, h * rng.uniform(.34, .58), 7, '#173a24' if k % 2 else '#224e27', .9)
    return L

# ------------------------------------------------------------------ assembly
def put(dst, data, params):
    """whole file or nothing: readers never see a half-written plate"""
    tmp = os.path.join(os.path.dirname(dst), '.tmp_' + os.path.basename(dst))
    assert cv2.imwrite(tmp, data, params)
    os.replace(tmp, dst)

def png(dst, rgba):
    # bleed edge colour into clear pixels so straight-alpha resizing leaves no dark fringe
    rgba[rgba[..., 3] == 0, :3] = 0
    rgb = rgba[..., :3].copy(); clear = rgba[..., 3] == 0
    for _ in range(3):
        grown = cv2.dilate(rgb, np.ones((3, 3), np.uint8))
        empty = clear & (rgb.max(2) == 0); rgb[empty] = grown[empty]
    rgba[..., :3] = rgb
    put(dst, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 3])

def run(name):
    H, f = SPEC[name]; hz = int(round(H * f))
    out = lambda s: os.path.join(TEX, f'h_{name}_{s}')
    put(out('sky.jpg'), sky(name, H, hz)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    png(out('far.png'), far_layer(name, hz, H).rgba())
    png(out('near.png'), near_layer(name, hz, H).rgba())
    png(out('front.png'), front_layer(name, hz, H).rgba())
    j = os.path.join(TEX, 'h_plates.json')
    d = json.load(open(j)) if os.path.exists(j) else {}
    d[name] = {'horizon': round(hz / H, 5), 'size': [W, H]}
    with open(j + '.tmp', 'w') as fh: json.dump(d, fh, indent=1)
    os.replace(j + '.tmp', j)

if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or SPEC:
        t = time.time(); run(n); print(n, round(time.time() - t, 1), 's', flush=True)
