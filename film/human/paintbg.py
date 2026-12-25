"""Painted meadow-headland backgrounds: flat crisp shapes, 3-4 tones, light from the upper left.
usage: python paintbg.py [name ...]   -> ../tex/h_<name>_{sky.jpg,far.png,near.png,front.png} + h_plates.json"""
import os, sys, json, math, random
import numpy as np, cv2, skia
cv2.setNumThreads(1)
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
W = 5760

def col(h, a=1.0):
    return skia.Color4f(int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255, a)

def mix(a, b, t):
    t = max(0, min(1, t))
    return '#%02x%02x%02x' % tuple(int(round(int(a[i:i+2], 16) * (1 - t) + int(b[i:i+2], 16) * t)) for i in (1, 3, 5))

def paint(h, a=1.0):
    return skia.Paint(Color4f=col(h, a), AntiAlias=True)

def path(pts, close=True):
    p = skia.Path()
    p.moveTo(float(pts[0][0]), float(pts[0][1]))
    for x, y in pts[1:]:
        p.lineTo(float(x), float(y))
    if close:
        p.close()
    return p

def smooth(pts):
    """closed curve through polygon midpoints"""
    n = len(pts); p = skia.Path()
    m = lambda i: ((pts[i % n][0] + pts[(i+1) % n][0]) / 2, (pts[i % n][1] + pts[(i+1) % n][1]) / 2)
    p.moveTo(*map(float, m(0)))
    for i in range(1, n + 1):
        p.quadTo(float(pts[i % n][0]), float(pts[i % n][1]), *map(float, m(i)))
    p.close()
    return p

class Layer:
    def __init__(self, H):
        self.H = H; self.s = skia.Surface(W, H); self.c = self.s.getCanvas(); self.c.clear(skia.ColorTRANSPARENT)

    def fill(self, p, h, a=1.0, clip=None, shader=None):
        """draw a path on the wrapping panorama (clip is a path too, wrapped with it)"""
        b = p.getBounds(); pt = paint(h, a)
        if shader: pt.setShader(shader)
        for dx in (-W, 0, W):
            if b.right() + dx < 0 or b.left() + dx > W: continue
            self.c.save()
            world = clip is not None and clip.getBounds().width() >= W   # panorama-wide masks must not move
            if world: self.c.clipPath(clip, skia.ClipOp.kIntersect, True)
            self.c.translate(dx, 0)
            if clip is not None and not world: self.c.clipPath(clip, skia.ClipOp.kIntersect, True)
            self.c.drawPath(p, pt); self.c.restore()

    def rgba(self):
        return self.s.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).copy()

def vgrad(y0, y1, stops):
    return skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [col(c, a).toColor() for _, c, a in stops], [p for p, _, _ in stops])

class PN:
    """periodic 1-D value noise, period W"""
    def __init__(self, seed, cells):
        r = np.random.default_rng(seed); self.n = cells; self.v = r.random(cells) * 2 - 1
    def __call__(self, x):
        u = np.asarray(x, float) / W * self.n; i = np.floor(u).astype(int); f = u - i; f = f * f * (3 - 2 * f)
        return self.v[i % self.n] * (1 - f) + self.v[(i + 1) % self.n] * f

def blob(rng, cx, cy, rx, ry, rough=.18, n=36, spikes=0.0):
    ph = [rng.uniform(0, 7) for _ in range(3)]; pts = []
    for i in range(n):
        a = i / n * math.tau
        r = 1 + rough * (math.sin(2*a + ph[0]) * .6 + math.sin(3*a + ph[1]) * .5 + math.sin(7*a + ph[2]) * .25)
        x, y = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r
        if spikes and i % 2: y -= spikes * rng.uniform(.3, 1) * (1 if math.sin(a) < .3 else .25)
        pts.append((x, y))
    return pts

# ------------------------------------------------------------------ brushwork
def stroke(rng, x, y, ln, th, ang):
    """one flat-brush mark: tapered body with a few split bristle tails"""
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    bend = rng.uniform(-.5, .5) * th
    pts = [T(-ln * .5, 0), T(-ln * .28, -th * .5 + bend * .5), T(ln * .12, -th * .55 + bend)]
    for i in range(4):
        v = -th * .5 + th * (i + .5) / 4
        pts += [T(ln * rng.uniform(.3, .56), v + bend * .6), T(ln * rng.uniform(.14, .28), v + th * .12 + bend * .6)]
    pts += [T(ln * .05, th * .5 + bend), T(-ln * .3, th * .42 + bend * .5)]
    return path(pts)

def brush_field(H, seed, n, length, thick, ang, jitter=.12, depth=None):
    """grey tone field (-1..1, periodic in x) of overlapping brush marks; depth=horizon row scales marks in perspective"""
    rng = random.Random(seed)
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color(128, 128, 128))
    for i in range(n):
        x = rng.uniform(0, W)
        if depth is None:
            y = rng.uniform(0, H); k = rng.uniform(.6, 1.4)
        else:
            u = rng.random() ** 1.25; y = depth - 8 + u * (H - depth + 8); k = (.1 + u) * rng.uniform(.7, 1.3)
        ln, th = length * k, thick * k
        v = rng.choice((58, 88, 168, 198))
        pt = skia.Paint(Color=skia.Color(v, v, v, rng.randint(120, 215)), AntiAlias=True)
        p = stroke(rng, x, y, ln, th, ang + rng.uniform(-jitter, jitter))
        for dx in (-W, 0, W):
            if -ln < x + dx < W + ln:
                c.save(); c.translate(dx, 0); c.drawPath(p, pt); c.restore()
    a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32)
    return (a - 128) / 70

def brushed(rgb, field, amp, warm=.5, mask=None):
    """shift value, and a little temperature, of an RGB array by the brush field"""
    f = field if mask is None else field * mask
    out = rgb.astype(np.float32)
    out += f[..., None] * np.array([amp * (1 + warm * .45), amp, amp * (1 - warm * .55)], np.float32)
    return np.clip(out, 0, 255)

def calm(rgb, k):
    l = (rgb[..., 0] * .3 + rgb[..., 1] * .59 + rgb[..., 2] * .11)[..., None]
    return np.clip(l + (rgb - l) * k, 0, 255)

# ------------------------------------------------------------------ drawn line work
INK = '#4a3935'

def rough(rng, pts, amp, step, closed=True):
    """hand-cut edge: subdivide and nudge, so no side is a ruled line"""
    out = []
    n = len(pts) if closed else len(pts) - 1
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
        ln = math.hypot(bx - ax, by - ay) or 1
        m = max(1, int(ln / step)); nx, ny = -(by - ay) / ln, (bx - ax) / ln
        for j in range(m):
            t = j / m; d = rng.uniform(-amp, amp) if j else 0
            out.append((ax + (bx - ax) * t + nx * d, ay + (by - ay) * t + ny * d))
    if not closed: out.append(pts[-1])
    return out

def ink(L, rng, pts, w, color=INK, a=1.0, clip=None, gaps=.0):
    """pen line: swells, thins, tapers at the ends and sometimes lifts off the paper"""
    d = [pts[0]]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        m = max(1, int(math.hypot(bx - ax, by - ay) / max(6, w * 3)))
        d += [(ax + (bx - ax) * j / m, ay + (by - ay) * j / m) for j in range(1, m + 1)]
    if len(d) < 2: return
    runs, cur = [], [d[0]]
    for q in d[1:]:
        cur.append(q)
        if gaps and len(cur) > 3 and rng.random() < gaps:
            runs.append(cur); cur = []
    runs.append(cur)
    for run_ in runs:
        if len(run_) < 2: continue
        lf, rt = [], []; k = rng.uniform(.6, 1.3)
        for i, (x, y) in enumerate(run_):
            x0, y0 = run_[max(0, i - 1)]; x1, y1 = run_[min(len(run_) - 1, i + 1)]
            ln = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
            u = i / (len(run_) - 1)
            h = w * .5 * k * (.3 + .7 * math.sin(math.pi * (.08 + .84 * u)) ** .5) * rng.uniform(.7, 1.3)
            lf.append((x + nx * h, y + ny * h)); rt.append((x - nx * h, y - ny * h))
        L.fill(path(lf + rt[::-1]), color, a, clip=clip)

def crack(L, rng, x, y, ang, length, w, color=INK, a=1.0, clip=None, branch=True):
    pts = [(x, y)]; t = ang; n = rng.randint(3, 6)
    for i in range(n):
        t = ang + rng.uniform(-.75, .75)
        x += math.cos(t) * length / n * rng.uniform(.6, 1.4); y += math.sin(t) * length / n * rng.uniform(.6, 1.4)
        pts.append((x, y))
    for i in range(n):                                  # thick at the root, a hair at the tip
        ink(L, rng, pts[i:i + 2], max(.9, w * (1 - i / (n + .5))), color, a, clip)
    if branch and n > 3 and rng.random() < .7:
        bx, by = pts[rng.randint(1, n - 2)]
        crack(L, rng, bx, by, ang + rng.choice((-1, 1)) * rng.uniform(.6, 1.3), length * .4, w * .6, color, a, clip, False)

def hatch(L, rng, x, y, n, ln, ang, w, color=INK, a=.8, clip=None):
    ca, sa = math.cos(ang), math.sin(ang); gap = ln * rng.uniform(.2, .34)
    for i in range(n):
        px = x + i * gap + rng.uniform(-.2, .2) * gap; py = y + i * gap * rng.uniform(-.1, .25)
        q = ln * rng.uniform(.45, 1.1)
        ink(L, rng, [(px, py), (px + ca * q, py + sa * q)], w * rng.uniform(.7, 1.1), color, a, clip)

def drawn_rock(L, rng, x, y, w, h, base, lit, shade, lw, line=INK, clip=None):
    """a boulder drawn from scratch each time: own outline, planes, cracks and hatching"""
    n = rng.randint(4, 8)
    ts = sorted(rng.uniform(.08, .92) for _ in range(n))
    top = [(x - w * .5 * rng.uniform(.85, 1.1), y)]
    skew = rng.uniform(.25, .75); flat = rng.uniform(.3, .8)
    for t in ts:
        env = max(0, 1 - abs((t - skew) / (skew if t < skew else 1 - skew)) ** 2.2) ** flat
        top.append((x + (t - .5) * w, y - h * (.22 + .78 * env) * rng.uniform(.74, 1.12)))
    top.append((x + w * .5 * rng.uniform(.85, 1.15), y - h * rng.uniform(0, .12)))
    foot = [(x + w * rng.uniform(.2, .36), y + h * rng.uniform(.04, .14)), (x - w * rng.uniform(.1, .34), y + h * rng.uniform(.02, .12))]
    pts = rough(rng, top + foot, min(h, w) * .045, max(9, w * .09))
    sil = path(pts)
    if clip is not None: sil = skia.Op(sil, clip, skia.PathOp.kIntersect_PathOp)
    L.fill(sil, base)
    peak = min(top, key=lambda q: q[1])
    mid = (peak[0] + w * rng.uniform(-.08, .16), y - h * rng.uniform(.3, .56))
    right = [q for q in top if q[0] >= peak[0]]
    low = (mid[0] + w * rng.uniform(-.04, .2), y + h * .2)
    L.fill(path(rough(rng, right + [(x + w * .7, y + h * .2), low, mid], h * .03, w * .1)), shade, clip=sil)
    left = [q for q in top if q[0] <= peak[0]]
    if len(left) > 1:
        L.fill(path(rough(rng, left[1:] + [(mid[0] - w * .03, mid[1] - h * .08), (left[1][0] + w * .08, y - h * rng.uniform(.2, .5))], h * .03, w * .1)), lit, clip=sil)
    ink(L, rng, pts + [pts[0]], lw, line, gaps=.07)
    ink(L, rng, rough(rng, [peak, mid, low], h * .03, w * .08, False), lw * .75, line, clip=sil, gaps=.12)
    if rng.random() < .75:
        crack(L, rng, x + w * rng.uniform(-.34, .1), y - h * rng.uniform(.45, .8), rng.uniform(.7, 2.2), h * rng.uniform(.3, .7), lw * .7, line, clip=sil)
    if rng.random() < .7:
        hatch(L, rng, mid[0] + w * rng.uniform(.04, .16), y - h * rng.uniform(.12, .4), rng.randint(3, 6), h * rng.uniform(.14, .3), rng.uniform(1.9, 2.4), lw * .5, line, clip=sil)

# ------------------------------------------------------------------ sky and clouds
def puff_path(rng, x, y, r, sq=1.0):
    ph = rng.uniform(0, 7); k = rng.choice((3, 5, 6, 8, 11)); amp = rng.uniform(.025, .085)
    pts = []
    for i in range(72):
        a = i / 72 * math.tau
        rr = r * (1 + amp * abs(math.sin(a * k / 2 + ph)) - amp * .6 + .035 * math.sin(2 * a + ph * 2) + .015 * math.sin(5 * a + ph))
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * sq))
    return path(pts)

def cloud(L, rng, cx, base, w, h, tones, lean=0.0, style=None):
    """cumulus on a flat-ish blue-grey underside. tones = (under, shade, body, light)"""
    under, shade, body, light = tones
    rng = random.Random(int(cx * 13 + base * 7 + w))
    style = style or rng.choice(('heap', 'tower', 'bank', 'twin', 'ragged'))
    peaks_ = {'heap': [(rng.uniform(.4, .6), .28)], 'tower': [(rng.uniform(.28, .72), .14)], 'bank': [(.2, .2), (.5, .2), (.8, .2)],
              'twin': [(rng.uniform(.2, .34), .13), (rng.uniform(.62, .8), .16)], 'ragged': [(rng.uniform(.3, .7), .35)]}[style]
    h *= {'heap': 1.0, 'tower': 1.3, 'bank': .62, 'twin': .95, 'ragged': .72}[style]
    sq = {'bank': .82, 'ragged': .7}.get(style, 1.0)
    puffs = []
    n = max(5, int(w / max(h, 1) * 3.0))
    for i in range(n):
        u = (i + rng.uniform(.2, .8)) / n; env = math.sin(math.pi * u) ** .6
        r = h * (.19 + .18 * env) * rng.uniform(.8, 1.3)
        lift = rng.uniform(.25, .6)
        puffs.append([cx + (u - .5) * w * .92, base - r * lift, r])
    for i in range(max(3, int(n * rng.uniform(.35, .75)))):
        peak, spread = rng.choice(peaks_)
        u = min(.88, max(.12, peak + rng.gauss(0, spread * .55))); env = math.exp(-((u - peak) / spread) ** 2)
        r = h * (.13 + .2 * env) * rng.uniform(.75, 1.2)
        y = base - max(r * .7, (h - r) * env * rng.uniform(.6, 1.0))
        puffs.append([cx + (u - .5) * w * .8 + lean * (base - y), y, r])
    for x, y, r in list(puffs):
        for _ in range(2 if style == 'ragged' else 1):
            if rng.random() < .55:
                a = rng.uniform(-3.0, -.15)
                puffs.append([x + math.cos(a) * r * .72, y + math.sin(a) * r * .72, r * rng.uniform(.34, .5)])
    puffs.sort(key=lambda p: p[1])
    shapes = [puff_path(rng, x, y, r, sq) for x, y, r in puffs]
    union = skia.Path()
    for s_ in shapes: union.addPath(s_)
    left, right = cx - w * .64, cx + w * .64
    top = base - h * 1.8
    cut = [(left - h, top - h), (right + h, top - h), (right + h, base - h * .08)]
    ph = rng.uniform(0, 9); tilt = rng.uniform(-.05, .05)
    for i in range(29):
        u = 1 - i / 28; x = left + (right - left) * u
        y = base + h * (tilt * (u - .5) + .025 * math.sin(u * 13 + ph) + .015 * math.sin(u * 31 + ph * 2)) - h * .1 * abs(2 * u - 1) ** 5
        if style == 'ragged' and i % 2: y -= h * rng.uniform(0, .06)
        cut.append((x, y))
    cut.append((left - h, base - h * .08))
    cut = path(cut)
    r2 = random.Random(int(cx * 7 + base))
    mode = r2.choice(('lobes', 'lobes', 'flat', 'patchy'))
    depth = r2.uniform(.6, 1.25)
    sh, deep = skia.Path(), skia.Path()
    if mode == 'flat':
        for tone_path, lift in ((sh, .26), (deep, .09)):
            pts = [(left - h, base + h)]
            for i in range(25):
                u = i / 24; x = left + (right - left) * u
                pts.append((x, base - h * lift * depth * (math.sin(math.pi * u) ** .4 if 0 < u < 1 else 0) * (1 + .45 * math.sin(u * 9 + ph + lift * 20) + .2 * math.sin(u * 23 + ph))))
            pts.append((right + h, base + h))
            tone_path.addPath(path(pts))
    else:
        x = left + w * r2.uniform(.04, .2)
        while x < right - w * .05:
            u = (x - left) / (right - left); env = max(0, math.sin(math.pi * u))
            r = h * r2.uniform(.05, .27) * (.4 + .85 * env) * depth
            y = base - r * r2.uniform(-.05, .6)
            sh.addPath(puff_path(r2, x, y, r, r2.uniform(.5, .85)))
            if r2.random() < .7: deep.addPath(puff_path(r2, x + r * r2.uniform(-.2, .5), base + r * .1, r * r2.uniform(.6, 1.0), .42))
            x += r * r2.uniform(.75, 1.4) + (w * r2.uniform(.08, .24) if mode == 'patchy' and r2.random() < .4 else 0)
    b = union.getBounds()
    for dx in (-W, 0, W):
        if b.right() + dx < 0 or b.left() + dx > W: continue
        c = L.c; c.save(); c.translate(dx, 0); c.clipPath(cut, skia.ClipOp.kIntersect, True)
        c.drawPath(union, paint(body))
        c.save(); c.clipPath(union, skia.ClipOp.kIntersect, True)
        for (x, y, r), s_ in zip(puffs, shapes):
            c.save(); c.clipPath(s_, skia.ClipOp.kIntersect, True)
            c.drawPath(s_, paint(shade))
            c.drawCircle(x - r * .15, y - r * .27, r * .95, paint(body))
            c.drawCircle(x - r * .32, y - r * .48, r * .77, paint(light))
            c.restore()
        c.drawPath(sh, paint(shade)); c.drawPath(deep, paint(under))
        c.restore(); c.restore()
def bar(L, rng, cx, cy, w, h, tone, a=1.0):
    """long flat stratus / water sliver: thin stepped strip with pointed ends"""
    def one(cx, cy, w, h):
        pts = [(cx - w / 2, cy), (cx - w * .28, cy - h * .55), (cx - w * .05, cy - h * .5), (cx + w * .08, cy - h), (cx + w * .24, cy - h * .9),
               (cx + w * .3, cy - h * .35), (cx + w / 2, cy), (cx + w * .1, cy + h * .22), (cx - w * .2, cy + h * .18)]
        L.fill(path(pts), tone, a)
    one(cx, cy, w, h)
    one(cx + w * .26, cy + h * .9, w * .55, h * .5)

def warp(rgba, seed, amp, cell):
    """nudge edges so lobes are not perfect circles (periodic in x)"""
    H = rgba.shape[0]; r = np.random.default_rng(seed)
    def field():
        g = r.random((H // cell + 3, W // cell)).astype(np.float32) * 2 - 1
        g = np.concatenate([g[:, -3:], g, g[:, :3]], 1)
        big = cv2.resize(g, (g.shape[1] * cell, g.shape[0] * cell), interpolation=cv2.INTER_CUBIC)
        return big[:H, 3 * cell:3 * cell + W]
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    mx = gx + field() * amp; my = gy + field() * amp
    pm = rgba.astype(np.float32); pm[..., :3] *= pm[..., 3:] / 255
    pad = 64
    pm = np.concatenate([pm[:, -pad:], pm, pm[:, :pad]], 1)
    out = cv2.remap(pm, mx + pad, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out                                            # premultiplied float

def sky(name, H, hz, seed):
    rng = random.Random(seed)
    L = Layer(H); B = Layer(H)
    k = hz
    grad = [(0, '#7399b4'), (.34, '#88adc3'), (.62, '#9fbfcd'), (.85, '#b7d0d5'), (1.0, '#cbd9d7')]
    y = np.arange(H, dtype=np.float32)
    ys = np.array([p * k for p, _ in grad]); cs = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for _, c in grad], np.float32)
    base = np.stack([np.interp(y, ys, cs[:, j]) for j in range(3)], 1).astype(np.float32)[:, None, :]
    T = ('#9cadbd', '#b8c7d1', '#d9e0e2', '#eeeee8')       # under, shade, body, light
    Tm = ('#a3b7c6', '#b9cad3', '#d2dde0', '#e6eae6')
    Tf = ('#a9c1cd', '#b7ced7', '#c8dadd', '#d8e3e1')
    unit = hz / 1250.0
    # horizon rank: small, flat, pale
    x = rng.uniform(0, 200)
    while x < W and name != 'close':
        w = rng.uniform(230, 520); h = w * rng.uniform(.17, .26)
        w *= rng.choice((.5, .8, 1.0, 1.35)); h = w * rng.uniform(.13, .27)
        yb = hz - rng.uniform(205, 345) * min(1.2, unit)
        if rng.random() < .45:
            for j in range(rng.randint(2, 4)):
                bar(B, rng, x + rng.uniform(-.4, .4) * w, yb + rng.uniform(-30, 25), w * rng.uniform(.4, 1.2), rng.uniform(6, 15), Tf[rng.choice((2, 3))], .9)
        else:
            cloud(L, rng, x, yb, max(w, 240), max(h, 40), Tf)
        x += w * rng.choice((.6, 1.1, 1.7, 2.6))
    if name == 'track':
        for i in range(5):
            cy = rng.uniform(.14, .6) * hz; w = rng.uniform(600, 1500)
            bar(B, rng, i * W / 14 + rng.uniform(-200, 200), cy, w, w * rng.uniform(.018, .032), rng.choice(('#c6d6dd', '#b8cbd5', '#d8e0e0')), .75)
        for i in range(5):
            cloud(L, rng, i * W / 5 + rng.uniform(100, 700), hz * rng.uniform(.56, .7), rng.uniform(800, 1150), rng.uniform(170, 260), T, .25)
    else:
        big = {'meadow': (5, (760, 1250), (330, 520), .60), 'coast': (5, (800, 1350), (300, 470), .60),
               'low': (6, (1000, 1600), (600, 900), .74), 'close': (4, (1200, 1700), (500, 680), .54)}[name]
        n, wr, hr, by = big
        off = rng.uniform(0, W / n)
        simple = name == 'close'
        bigs = []
        for i in range(n):
            cx = off + i * W / n + rng.uniform(-160, 160)
            sc = (1.0, .66, .9, .74, 1.08, .6)[i % 6]
            w = rng.uniform(*wr) * sc; h = rng.uniform(*hr) * sc
            yb = hz * (by + rng.uniform(-.06, .05) - (.13 if name == 'low' and i % 2 else 0))
            bigs.append((cx, yb, w, h, rng.uniform(-.1, .2)))
            # companions
            if simple: continue
            cloud(L, rng, cx + w * rng.uniform(.4, .48), yb + rng.uniform(-6, 6), w * .36, h * .32, Tm)
            cloud(L, rng, cx + W / n * .52 + rng.uniform(-120, 120), yb - hz * rng.uniform(.2, .36), rng.uniform(280, 500), rng.uniform(85, 150), T)
        for cx, yb, w, h, lean in bigs:
            cloud(L, rng, cx, yb, w, h, T, lean)
    pm = warp(L.rgba(), seed + 5, 11.0, 44)
    a_ = pm[..., 3] / 255
    pm[..., :3] = np.minimum(brushed(pm[..., :3], brush_field(H, seed + 90, 5200, 150, 34, -.42, .3), 3.6, .7, a_), pm[..., 3:])
    base = base + brush_field(H, seed + 91, 500, 900, 46, 0.0, .03)[..., None] * 1.3
    img = pm[..., :3] + base * (1 - pm[..., 3:] / 255)
    b = B.rgba().astype(np.float32); a = b[..., 3:] / 255
    img = img * (1 - a * (1 - pm[..., 3:] / 255)) + b[..., :3] * a * (1 - pm[..., 3:] / 255)
    img += np.random.default_rng(1).random(img.shape[:2], np.float32)[..., None] - .5   # dither against banding
    return np.clip(calm(img, .96), 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ distant land
def ridge(L, rng, base, peaks, seed, lit, dark, haze, rough=10, bottom=None):
    """peaks = [(x, height, halfwidth)]; returns silhouette function"""
    n1, n2, n3 = PN(seed, 46), PN(seed + 1, 130), PN(seed + 2, 420)
    r = random.Random(seed)
    shaped = []
    for px, ph, pw in peaks:                   # lopsided mains plus shoulders, so no two read alike
        shaped.append((px, ph, pw * r.uniform(.6, 1.0), pw * r.uniform(.8, 1.35), r.uniform(.9, 1.8), r.random() < .2))
        for _ in range(r.randint(0, 2)):
            off = r.choice((-1, 1)) * r.uniform(.25, .7)
            shaped.append((px + off * pw, ph * r.uniform(.4, .8), pw * r.uniform(.25, .6), pw * r.uniform(.25, .7), r.uniform(.8, 1.4), r.random() < .3))
    xs = np.arange(-40, W + 41, 6.0)
    def yf(x):
        x = np.asarray(x, float); h = np.zeros_like(x)
        for px, ph, wl, wr, e, flat in shaped:
            d = (x - px + W / 2) % W - W / 2
            v = ph * np.clip(1 - np.abs(d / np.where(d < 0, wl, wr)) ** e, 0, 1)
            if flat: v = np.minimum(v, ph * .72)
            h = np.maximum(h, v)
        return base - h - (n1(x) * rough + n2(x) * rough * .55 + n3(x) * rough * .18) * np.clip(h / 60 + .25, 0, 1) * np.clip(h / 12, 0, 1)
    bottom = bottom or base + 60
    sil = path([(-40, bottom)] + list(zip(xs, yf(xs))) + [(W + 40, bottom)])
    L.c.drawPath(sil, paint(lit))
    for px, ph, wl, wr, e, flat in sorted(shaped, key=lambda p: p[1]):
        if ph < 14: continue
        y0 = float(yf(px)); drop = base + 6 - y0
        if drop < 14: continue
        reach = wr * r.uniform(.35, .85)
        top = [(x, float(yf(x)) - 2) for x in np.linspace(px, px + reach, 16)]
        ex = px + reach * r.uniform(.45, .9)
        low = [(ex, base + 6)]
        steps = r.randint(3, 6)
        for i in range(1, steps + 1):                       # spur line climbing back to the summit
            u = i / steps
            x = ex + (px - ex) * u ** r.uniform(.6, 1.2) + r.uniform(-.09, .09) * wr * (1 - u)
            y = base + 6 - drop * u
            low.append((x, y))
            if i < steps and r.random() < .7:
                low.append((x + r.uniform(.04, .16) * wr, y + drop / steps * r.uniform(-.2, .5)))
        L.fill(path(top + low), dark, r.uniform(.8, 1.0), clip=sil)
    if haze:
        L.c.drawPath(sil, skia.Paint(AntiAlias=True, Shader=vgrad(base - 100, base, [(0, haze, 0), (1, haze, .7)])))
    return yf, sil

def peaks(rng, n, h, w, gaps=()):
    out = []
    x = rng.uniform(0, 300)
    while x < W - 200:
        out.append((x, rng.uniform(h[0] * .55, h[1] * 1.08), rng.uniform(w[0] * .65, w[1])))
        x += W / n * rng.choice((.45, .7, 1.0, 1.35, 1.8))
    return out

def headland(L, rng, hz, strip, k=1.0):
    """one continuous promontory: leaves the mainland behind the meadow at the right, runs out to a point in the sea"""
    H = L.H
    tip, root = 2500.0, 7000.0                 # wraps: the root end passes behind the meadow on the left too
    yf = lambda keys, x: float(np.interp(x, [k[0] for k in keys], [k[1] for k in keys]))
    # crest height above the horizon and waterline below it, along the run
    crest_k = [(2500, -46), (2620, 4), (2800, 40), (2960, 36), (3090, 150), (3420, 178), (3600, 122), (3750, 130), (3900, 232), (4230, 318),
               (4560, 296), (4700, 190), (4830, 214), (5120, 196), (5380, 268), (5760, 300), (6060, 214), (6330, 236), (6620, 120), (7000, -60)]
    crest_k = [(x, v * k) for x, v in crest_k[:-1]] + [(6850, 30 * k), (root, -strip * 1.95)]   # slopes away under the turf
    water_k = [(x, v * strip) for x, v in ((2500, .22), (3200, .3), (3900, .38), (4600, .46), (5200, .52), (6500, .56), (7000, 1.9))]
    pts = []
    for (a, va), (b, vb) in zip(crest_k, crest_k[1:]):
        m = max(2, int((b - a) / 55))
        for j in range(m):
            t = j / m
            pts.append((a + (b - a) * t, hz - (va + (vb - va) * t) + (rng.uniform(-11, 11) if j else 0)))
    pts = rough(rng, pts + [(root, hz + strip * 1.95)], 9, 60, False)
    foot = [(x, hz + yf(water_k, x) + rng.uniform(-5, 5)) for x in np.arange(root, tip - 1, -90.0)]
    sil = path(pts + foot)
    hazed = lambda c, x: mix(c, '#b4c8d0', max(0, min(.34, (4400 - x) / 1900 * .34)))
    crest_y = lambda x: float(np.interp(x, [p[0] for p in pts], [p[1] for p in pts]))
    for x0 in range(int(tip) - 20, int(root), 300):         # base rock, stepping into haze toward the point
        band = path([(x0, 0), (x0 + 301, 0), (x0 + 301, H), (x0, H)])
        L.fill(skia.Op(sil, band, skia.PathOp.kIntersect_PathOp), hazed('#aea394', x0 + 150))
    wl = lambda px: hz + yf(water_k, px)
    line = lambda px: hazed('#4d3c39', px)
    x = tip + rng.uniform(150, 400)
    while x < root - 200:                                   # broad faces turned from the light, ragged edged
        w = rng.uniform(160, 520); top = crest_y(x) - 20; bot = wl(x) + 20; hh = bot - top
        face = [(x, top), (x + w * rng.uniform(.5, .9), top), (x + w, top + hh * rng.uniform(.2, .5)), (x + w * rng.uniform(.7, 1.2), bot),
                (x + w * rng.uniform(.25, .55), bot), (x + w * rng.uniform(.2, .5), top + hh * rng.uniform(.45, .75)), (x + w * rng.uniform(-.05, .15), top + hh * rng.uniform(.15, .4))]
        L.fill(path(rough(rng, face, 11, 30)), hazed('#948e8e', x), clip=sil)
        x += w + rng.uniform(150, 520)
    for i in range(55):                                     # clusters of pen hatching where the face turns under
        px = rng.uniform(tip + 120, root - 100); py = rng.uniform(crest_y(px) + 44, max(crest_y(px) + 45, wl(px) - 30))
        hatch(L, rng, px, py, rng.randint(4, 8), rng.uniform(16, 44), rng.uniform(1.95, 2.3), 2.4, hazed('#55433e', px), .7, sil)
    x = tip + 90
    while x < root - 60:                                    # buttresses: every one walked out by hand
        w = rng.choice((60, 100, 160, 240, 330)) * rng.uniform(.7, 1.3)
        top = crest_y(x) + rng.uniform(8, 40); bot = wl(x) + 8; hh = bot - top
        if hh > 34:
            spine = [(x, top)]; px, py = x, top; drift = rng.uniform(-.12, .4)
            while py < bot:
                st = rng.uniform(22, 60); py += st; px += st * drift + rng.uniform(-13, 13)
                spine.append((px, min(py, bot)))
                if rng.random() < .22:                       # step out along a ledge
                    px += rng.choice((-1, 1, 1)) * rng.uniform(14, 40); spine.append((px, min(py, bot) + rng.uniform(2, 9)))
            kind = rng.random()
            stop = len(spine) if kind < .6 else max(2, int(len(spine) * rng.uniform(.4, .75)))
            part = spine[:stop] if rng.random() < .7 else spine[-stop:]
            if kind < .85 and len(part) > 1:
                wide = w * rng.uniform(.18, .62)
                far_ = [(qx + wide * math.sin(math.pi * (.12 + .8 * i / len(part))) * rng.uniform(.5, 1.3), qy) for i, (qx, qy) in enumerate(part)]
                L.fill(path(rough(rng, part + far_[::-1], 5, 24)), hazed(rng.choice(('#88828a', '#8d8689', '#807b85')), x), clip=sil)
                if rng.random() < .7:
                    k_ = rng.randrange(len(part) - 1)
                    hatch(L, rng, part[k_][0] + 8, part[k_][1] + 6, rng.randint(3, 6), rng.uniform(20, 46), rng.uniform(1.95, 2.3), 2.6, line(x), .75, sil)
            lit_w = w * rng.uniform(.2, .5)
            lit_ = [(x - lit_w, top + rng.uniform(4, 30)), (x - lit_w * .12, top + 6), (x - 7, top + hh * rng.uniform(.25, .55)),
                    (x - lit_w * .6, top + hh * rng.uniform(.4, .8)), (x - lit_w * rng.uniform(.8, 1.2), top + hh * rng.uniform(.2, .5))]
            if rng.random() < .9:
                L.fill(path(rough(rng, lit_, 6, 22)), hazed('#c3b8a0', x), clip=sil)
            ink(L, rng, rough(rng, spine, 4, 16, False), rng.uniform(3.0, 5.2), line(x), clip=sil, gaps=.09)
            if rng.random() < .9:
                crack(L, rng, x + rng.uniform(.2, .8) * w, top + rng.uniform(.0, .5) * hh, rng.uniform(1.25, 1.9), hh * rng.uniform(.18, .5), 3.0, line(x), clip=sil)
        x += w * rng.uniform(.7, 1.2)
    for i in range(46):                                     # ledges: a drawn lip with its own shadow under it
        px = rng.uniform(tip + 60, root); py = rng.uniform(crest_y(px) + 36, max(crest_y(px) + 37, wl(px) - 14))
        ln = rng.uniform(24, 130); sl = rng.uniform(-.14, .1)
        lip = rough(rng, [(px, py), (px + ln * rng.uniform(.3, .7), py + rng.uniform(-6, 5)), (px + ln, py + ln * sl)], 3, 16, False)
        L.fill(path(lip + [(px + ln * .72, py + ln * sl + rng.uniform(7, 17)), (px + ln * .3, py + rng.uniform(4, 11))]), hazed('#857e84', px), clip=sil)
        ink(L, rng, lip, rng.uniform(2.2, 3.6), line(px), clip=sil)
    ink(L, rng, [(px, wl(px) - 2) for px in np.arange(tip + 40, root, 60)], 3.4, line(3600), clip=sil, gaps=.2)
    n_ = PN(91, 70)                                         # turf: deep irregular cap with tongues running down
    depth = []
    for i, (px, py) in enumerate(pts):
        d = max(8, 30 + 24 * float(n_(px * 2.3))) * (rng.uniform(1.4, 2.3) if rng.random() < .1 else 1) * rng.uniform(.75, 1.15)
        depth.append((px + rng.uniform(-8, 8), d))
    up = [(px, py - 4) for px, py in pts]
    bound = path(up + foot)
    for x0 in range(int(tip) - 20, int(root), 300):
        band = path([(x0, 0), (x0 + 301, 0), (x0 + 301, H), (x0, H)])
        for k_, c in ((1.0, '#6c8256'), (.42, '#8fa166')):
            dn = [(qx, py + d * k_) for (px, py), (qx, d) in zip(pts, depth)]
            L.fill(skia.Op(skia.Op(path(up + dn[::-1]), bound, skia.PathOp.kIntersect_PathOp), band, skia.PathOp.kIntersect_PathOp), hazed(c, x0 + 150))
    ink(L, rng, up, 3.6, hazed('#3f3f31', 3800), gaps=.04)                      # crest line and the turf's lower edge
    ink(L, rng, [(qx, py + d) for (px, py), (qx, d) in zip(pts, depth)], 2.8, hazed('#44402f', 3800), clip=sil, gaps=.14)
    for px, py in pts:                                      # a few drawn grass strokes over the lip
        if rng.random() < .5:
            hatch(L, rng, px, py + rng.uniform(4, 18), rng.randint(2, 4), rng.uniform(9, 20), rng.uniform(1.2, 1.9), 2.2, hazed('#44402f', px), .7, sil)
    foam(L, rng, tip - 40, root, lambda q: wl(q) + 8, 1.0)

def foam(L, rng, x0, x1, yfn, k):
    """broken surf: short thin strokes in runs, with open water between"""
    x = x0 + rng.uniform(0, 60)
    while x < x1:
        ln = rng.uniform(18, 110) * k
        y = yfn(x) + rng.uniform(-3, 9)
        pts = [(x + ln * t, y + rng.uniform(-2.4, 2.4)) for t in (0, .22, .45, .7, 1)]
        ink(L, rng, pts, rng.uniform(2.6, 7.0) * k, rng.choice(('#d3e0e0', '#c2d4d8', '#b3c9d0')))
        for j in range(rng.randint(0, 3)):
            L.fill(path(blob(rng, x + rng.uniform(0, ln), y + rng.uniform(5, 16), rng.uniform(3, 9) * k, rng.uniform(1.2, 2.6) * k, .3, 9)), '#c2d4d8')
        x += ln + rng.uniform(14, 120)

def sea_layer(L, rng, hz, bottom):
    D = bottom - hz
    L.c.drawRect(skia.Rect.MakeLTRB(0, hz, W, bottom), skia.Paint(Shader=vgrad(hz, bottom, [(0, '#95b3bf', 1), (.09, '#779fb1', 1), (.36, '#618a9f', 1), (1, '#507689', 1)])))
    for i in range(150):                                   # long tonal bands
        u = rng.random() ** 1.5; y = hz + 6 + u * D
        bar(L, rng, rng.uniform(0, W), y, rng.uniform(150, 700) * (.4 + u), 1.5 + u * 9, rng.choice(('#6f98ad', '#577f94', '#80a7b8', '#537a8f')), .9)
    for i in range(520):                                   # glints
        u = rng.random() ** 1.7; y = hz + 5 + u * D
        x = rng.uniform(0, W)
        if i % 3 == 0: x = W * .31 + rng.gauss(0, 260 + 500 * u)
        w = rng.uniform(14, 70) * (.35 + u * 1.3)
        bar(L, rng, x, y, w, .9 + u * 3.2, rng.choice(('#b4cdd2', '#d3e1df', '#9dbcc6')))
    L.c.drawRect(skia.Rect.MakeLTRB(0, hz - 1, W, hz + 3), paint('#a5c0c8'))

# ------------------------------------------------------------------ meadow
class Ground:
    def __init__(self, L, rng, hz, H, edge, k=1.0):
        self.L, self.rng, self.hz, self.H, self.edge, self.k = L, rng, hz, H, edge, k
        xs = np.arange(-40, W + 41, 10.0)
        self.top = hz
        self.sil = path([(-40, H + 40)] + list(zip(xs, edge(xs))) + [(W + 40, H + 40)])

    def s(self, y):                    # 0 at horizon, 1 at the bottom row
        return max(0.0, (y - self.hz) / (self.H - self.hz))

    def y(self, lo=0.0, hi=1.0, p=1.0):
        return self.top + (lo + (hi - lo) * self.rng.random() ** p) * (self.H - self.top)

    def haze(self, c, y):
        return mix(c, '#b6c6c0', max(0, 1 - self.s(y) / .27) * .56)

    def soft(self, t, y, k=.55):
        """a tone pulled toward the field colour at its own depth, more so in the foreground"""
        s = self.s(y)
        base = '#%02x%02x%02x' % tuple(int(np.interp(s, [0, .08, .3, .65, 1], [int(c[i:i+2], 16) for c in ('#aec79e', '#a3bf7d', '#92b259', '#81a44a', '#6e9342')])) for i in (1, 3, 5))
        return mix(self.haze(t, y), base, k * min(1, .45 + s * 1.6))

    def base(self):
        stops = [(0, '#aec79e', 1), (.08, '#a3bf7d', 1), (.3, '#92b259', 1), (.65, '#81a44a', 1), (1, '#6e9342', 1)]
        self.L.c.drawPath(self.sil, skia.Paint(AntiAlias=True, Shader=vgrad(self.hz, self.H, stops)))

    def patches(self, n, tones, w=(500, 1100), flat=.085, lo=.02, spikes=True, p=1.3):
        r = self.rng
        items = sorted((self.y(lo, 1.08, p), r.uniform(0, W), r.choice(tones)) for _ in range(n))
        for y, x, t in items:
            s = self.s(y); rx = r.uniform(*w) * (.12 + s) * self.k; ry = rx * flat * r.uniform(.7, 1.3)
            pts = blob(r, x, y, rx, ry, .34, 22)
            c = self.soft(t, y)
            self.L.fill(smooth(pts), c, 1.0, clip=self.sil)
            if spikes:
                for sg in (-1, 1):                          # the brush lifting off at each end
                    for j in range(r.randint(1, 3)):
                        yy = y + r.uniform(-.6, .6) * ry; xx = x + sg * rx * r.uniform(.6, .95); ln = rx * r.uniform(.25, .6); th = ry * r.uniform(.12, .34)
                        self.L.fill(path([(xx, yy - th), (xx + sg * ln, yy + r.uniform(-.3, .3) * th), (xx, yy + th * .6)]), c, clip=self.sil)

    def swells(self, n):
        """low rolls in the ground: crisp lit crest, shaded flank, melting into the field below"""
        r = self.rng
        items = sorted((self.hz + (.05 + .42 * r.random() ** 1.5) * (self.H - self.hz), (i + r.random()) * W / n) for i in r.sample(range(n), n))
        for y, x in items:
            s = self.s(y); w = r.uniform(1100, 2100) * (.35 + s); h = w * r.uniform(.035, .055)
            peak = r.uniform(.35, .65)
            def top(u):
                v = u / peak * .5 if u < peak else .5 + (u - peak) / (1 - peak) * .5
                return y - h * math.sin(math.pi * v) ** 2
            us = [i / 80 for i in range(81)]
            crest = [(x + (u - .5) * w, top(u) + (1 + 3 * s) * math.sin(u * 23 + x) * math.sin(math.pi * u)) for i, u in enumerate(us)]
            sil = path(crest + [(x + .5 * w, y + h * 1.3), (x - .5 * w, y + h * 1.3)])
            for tone, off in (('#a3c05e', 0.0), ('#739a49', 1.0)):
                c = self.soft(tone, y)
                g = vgrad(y - h, y + h * .04, [(0, c, 1), (.5, c, .8), (1, c, 0)])
                if off == 0:
                    self.L.fill(sil, c, clip=self.sil, shader=g)
                else:
                    a = x + (peak - .5) * w
                    curve = [(a + w * (.17 * math.sin(math.pi * .5 * t) ** 1.5 + .02 * math.sin(t * 9)), top(peak) + h * 2.1 * t) for t in (1, .85, .7, .55, .4, .27, .15, .06)]
                    flank = [p for p in crest if p[0] >= a] + [(x + .46 * w, y + h)] + curve
                    self.L.fill(path(flank), c, clip=self.sil, shader=g)

    def middle(self, simple=False):
        """the band under the horizon: field stripes, a winding trail, gorse mounds, outcrops, flower drifts"""
        r = self.rng; D = self.H - self.top
        for i in range(30 if simple else 90):
            y = self.top + D * (.0 + .24 * r.random() ** 1.3); s = self.s(y); x = r.uniform(0, W)
            rx = r.uniform(180, 700) * (.3 + s * 2)
            self.L.fill(path(blob(r, x, y, rx, 3 + 60 * s * r.uniform(.3, 1), .34, 48)),
                        self.soft(r.choice(('#b9c56a', '#cbc778', '#678a46', '#779c4a', '#a9c25c')), y, .5), 1.0, clip=self.sil)
        if simple: return
        for k, x0 in enumerate((700, 3600)):                # trail
            left, right = [], []
            for i in range(61):
                u = i / 60; y = self.top + D * (-.03 + .55 * u ** 1.7); s = self.s(y)
                x = x0 + 520 * math.sin(u * 5.2 + k * 2) * (1 - u * .4) + u * 500 * (1 if k else -1)
                half = (2 + 70 * s ** 1.2) * (.8 + .2 * math.sin(u * 37))
                left.append((x - half, y)); right.append((x + half, y + half * .05))
            self.L.fill(path(left + right[::-1]), mix('#c3b483', '#b3ccbd', .2), 1.0, clip=self.sil)
        for i in range(70):                                 # gorse and bracken mounds, in drifts
            if i % 5 == 0: gx, gu = r.uniform(0, W), r.uniform(.02, .2)
            y = self.top + D * (gu + r.uniform(-.012, .012)); s = self.s(y); x = gx + r.uniform(-260, 260) * (.3 + s)
            w = r.uniform(24, 80) * (.35 + s * 2.6); h = w * r.uniform(.3, .46)
            def mound(dx, dy, k, c):
                top = [(x + dx + math.cos(a) * w * k, y + dy - abs(math.sin(a)) * h * k * r.uniform(.75, 1.2)) for a in np.linspace(math.pi, 0, 13)]
                self.L.fill(path(top), self.haze(c, y), 1.0, clip=self.sil)
            mound(w * .2, 1, 1.05, '#48703f'); mound(0, 0, .95, '#5c8541'); mound(-w * .16, -h * .1, .62, '#82a44b')
            if i % 7 == 3:
                for j in range(14):
                    self.L.fill(path(blob(r, x + r.uniform(-.7, .7) * w, y - r.uniform(.15, .8) * h, 2 + 6 * s, 1.5 + 4 * s, .1, 8)), self.haze('#e6ce62', y), 1.0, clip=self.sil)
        for i in range(12):                                 # flower drifts
            y = self.top + D * r.uniform(.04, .3); s = self.s(y); x = r.uniform(0, W)
            c = self.haze(r.choice(('#e9e7cf', '#e4cf74', '#cfc0de')), y)
            for j in range(34):
                px = x + r.gauss(0, 90 + 500 * s); py = y + r.gauss(0, 2 + 14 * s)
                self.L.fill(path(blob(r, px, py, 2.5 + 12 * s, 1.4 + 5 * s, .15, 8)), c, 1.0, clip=self.sil)

    def cloud_shadows(self, spots):
        r = self.rng
        for x, u, rx, ry in spots:
            y = self.hz + u * (self.H - self.hz)
            for j in range(3):
                self.L.fill(smooth(blob(r, x + (j - 1) * rx * .7, y + r.uniform(-ry, ry) * .5, rx * r.uniform(.6, .95), ry * r.uniform(.7, 1.1), .25, 30)),
                            '#2f6460', 1.0, clip=self.sil) if False else None
            p = skia.Path()
            for j in range(3):
                p.addPath(path(blob(r, x + (j - 1) * rx * .65, y + r.uniform(-ry, ry) * .6, rx * r.uniform(.5, .9), ry * r.uniform(.6, 1.15), .34, 70)))
            p.setFillType(skia.PathFillType.kWinding)
            self.L.fill(p, '#285a63', .11, clip=self.sil)

    def blade(self, x, y, h, w, lean, color, alpha=1.0, clip=None):
        p = skia.Path()
        tx, ty = x + lean, y - h
        p.moveTo(x - w, y)
        p.quadTo(x - w * .55 + lean * .12, y - h * .62, tx, ty)
        p.quadTo(x + w * .45 + lean * .25, y - h * .52, x + w, y)
        p.close()
        self.L.fill(p, color, alpha, clip)

    def stem(self, x, y, h, w, lean, color, droop=0.0, line=False):
        """one drawn blade with its own bend"""
        p = skia.Path()
        tx, ty = x + lean, y - h * (1 - droop * .5)
        cx_, cy_ = x + lean * .18, y - h * (.8 + droop * .5)
        p.moveTo(x - w, y); p.quadTo(cx_ - w * .7, cy_, tx, ty); p.quadTo(cx_ + w * .7, cy_ + h * .05, x + w, y); p.close()
        self.L.fill(p, color)
        if line:
            pts = [((1-t)**2 * (x + w * .8) + 2*t*(1-t) * (cx_ + w * .6) + t*t * tx, (1-t)**2 * y + 2*t*(1-t) * cy_ + t*t * ty) for t in [i / 8 for i in range(9)]]
            ink(self.L, self.rng, pts, max(1.4, w * .3), self.haze('#2f4526', y), .7)

    def tuft(self, x, y, h, n=11, dark='#4f7a3b', mid='#6c9842', light='#9dbd58', spread=1.0, shadow=True):
        r = self.rng
        if shadow:
            self.L.fill(path(blob(r, x + h * .1, y, h * r.uniform(.4, .7) * spread, h * .11, .34, 24)), self.haze('#557f3c', y))
        for i in range(r.randint(max(3, n // 3), max(4, int(n * .75)))):
            u = r.uniform(-1, 1)
            self.stem(x + u * h * .42 * spread, y + r.uniform(-.04, .06) * h, h * r.uniform(.3, 1.15), h * r.uniform(.03, .075),
                      u * h * r.uniform(.1, .8) + r.uniform(-.25, .3) * h, self.haze(r.choice((dark, dark, mid, mid, light)), y),
                      r.choice((0, 0, 0, .3, .6)), r.random() < .2)

    def ticks(self, clusters, lo=.04):
        """little grouped strokes: texture that reads as grass, not noise"""
        r = self.rng
        items = sorted((self.y(lo, 1.02, 1.15), r.uniform(0, W)) for _ in range(clusters))
        for y, x in items:
            s = self.s(y); h = (7 + 44 * s) * self.k
            kind = r.random()
            c = self.haze('#5d8a40' if kind < .55 else '#aac764', y)
            for j in range(r.randint(3, 8)):
                xx = x + r.uniform(-4, 4) * h; yy = y + r.uniform(-.45, .45) * h
                for q in range(r.randint(1, 3)):
                    u = r.uniform(-.8, .8)
                    self.blade(xx + u * h * .34, yy + r.uniform(-.1, .1) * h, h * r.uniform(.3, 1.0), h * r.uniform(.04, .09), u * h * .3 + r.uniform(-.3, .4) * h, c, 1.0, self.sil)

    def flowers(self, n, lo=.06, hi=.9):
        r = self.rng
        for _ in range(n):
            y = self.y(lo, hi); x = r.uniform(0, W); s = self.s(y)
            sz = (2.2 + 9.5 * s) * self.k
            c = r.choice(('#f3f1dc', '#f3f1dc', '#efd878', '#d9cbe6'))
            for j in range(r.randint(7, 24)):
                fx = x + r.gauss(0, sz * 7); fy = y + r.gauss(0, sz * 1.5)
                if fy <= float(self.edge(fx % W)) + 6: continue
                q = sz * r.uniform(.55, 1.0)
                self.L.fill(path(blob(r, fx, fy + q * .6, q * .9, q * .4, .1, 10)), self.haze('#587f3c', fy))
                self.L.fill(path(blob(r, fx, fy, q, q * .62, .22, 12)), self.haze(c, fy))

    def clump(self, x, y, h):
        """a broad brush mass lying in the grass with a handful of blades drawn out of it; never twice the same"""
        r = self.rng; w = h * r.uniform(1.3, 2.8)
        for tone, k, dx, dy in (('#5d8044', 1.0, 0, 0), ('#739650', r.uniform(.5, .8), r.uniform(-.4, .1), -.1)):
            pts = blob(r, x + dx * w, y + dy * h, w * k, h * r.uniform(.14, .3) * k, .42, 26)
            self.L.fill(smooth(rough(r, pts, h * .05, max(8, h * .3))), self.haze(tone, y), 1.0, clip=self.sil)
        for g_ in range(r.randint(1, 3)):
            gx = x + r.uniform(-.8, .8) * w; gh = h * r.uniform(.45, 1.15)
            lean = r.uniform(-.3, .5) * gh
            for i in range(r.randint(2, 6)):
                self.stem(gx + r.uniform(-.3, .3) * gh, y + r.uniform(-.02, .1) * h, gh * r.uniform(.35, 1.1), gh * r.uniform(.035, .08),
                          lean + r.uniform(-.55, .55) * gh, self.haze(r.choice(('#4f7240', '#5f8545', '#7d9f54', '#a2b765')), y),
                          r.choice((0, 0, .35, .7)), r.random() < .35)

    def outcrop(self, x, y, w):
        """a big weathered rock group"""
        r = self.rng
        self.L.fill(path(blob(r, x, y + w * .02, w * .72, w * .07, .25, 60, 6)), self.haze('#a39878', y), 1.0, clip=self.sil)
        for dx, dy, ww, hh in ((.16, -.04, .5, .34), (-.2, -.015, .42, .23), (.0, .02, .34, .15), (.36, .025, .22, .1), (-.42, .035, .16, .07)):
            self.rock(x + dx * w + r.uniform(-.04, .04) * w, y + dy * w, ww * w * r.uniform(.85, 1.15), hh * w * r.uniform(.85, 1.2))
        for i in range(5):
            self.clump(x + r.uniform(-.62, .62) * w, y + r.uniform(.04, .09) * w, w * r.uniform(.04, .075))

    def worn(self, x, y, rx):
        """trampled earth: layered tones, pebbles, grass creeping over the rim"""
        r = self.rng; ry = rx * .13
        for k, c in ((1.0, '#8f8a62'), (.86, '#a49a75'), (.6, '#b5a985')):
            self.L.fill(path(rough(r, blob(r, x - rx * (1 - k) * .3, y + ry * (1 - k) * .2, rx * k, ry * k, .34, 40), 2 + 7 * self.s(y), 22)), self.haze(c, y), 1.0, clip=self.sil)
        for i in range(int(1 + rx / 320)):                  # dry cracks in the bare earth
            crack(self.L, r, x + r.uniform(-.6, .6) * rx, y + r.uniform(-.5, .5) * ry, r.choice((0, math.pi)) + r.uniform(-.25, .25), rx * r.uniform(.12, .3), 1.4 + 3 * self.s(y), self.haze('#6a5946', y), .75, self.sil)
        for i in range(34):
            px = x + r.gauss(0, rx * .42); py = y + r.gauss(0, ry * .4); q = r.uniform(3, 13) * (.4 + self.s(y))
            self.L.fill(path(blob(r, px + q * .3, py + q * .3, q, q * .45, .25, 9)), self.haze('#77715a', y), 1.0, clip=self.sil)
            self.L.fill(path(blob(r, px, py, q * .85, q * .42, .25, 9)), self.haze('#c3bda6', y), 1.0, clip=self.sil)

    def rock(self, x, y, w, h):
        r = self.rng; L = self.L; c = lambda t: self.haze(t, y)
        L.fill(path(blob(r, x + w * .12, y + h * .03, w * r.uniform(.55, .75), h * .2, .3, 30)), c('#547a40'))
        drawn_rock(L, r, x, y, w * r.uniform(.8, 1.25), h * r.uniform(.75, 1.25), c('#a9a396'), c('#c9c2ad'), c('#7f7d80'), 2.0 + 4.5 * self.s(y), c('#4a3935'))
        for i in range(r.randint(2, 5)):
            self.tuft(x + r.uniform(-.56, .56) * w, y + r.uniform(.02, .12) * h, h * r.uniform(.16, .38), 7, shadow=False)

def flat_edge(hz, seed, amp=14):
    a, b = PN(seed, 17), PN(seed + 1, 71)
    return lambda x: hz + 2 + amp * (.5 + .5 * a(x)) + b(x) * amp * .2

def coast_edge(name, hz, H, seed=21):
    d = (H - hz) * STRIP[name]; amp = {'coast': 1.0, 'meadow': .6, 'low': .5, 'close': .45, 'track': .35}[name]
    a, b, c = PN(seed, 9), PN(seed + 1, 33), PN(seed + 2, 260)
    return lambda x: hz + d * (1 + amp * (.44 * a(x) + .14 * b(x))) + c(x) * d * .03

def near_layer(name, hz, H, seed):
    rng = random.Random(seed); L = Layer(H); D = H - hz
    k = {'close': 1.8, 'low': .9}.get(name, 1.0)
    edge = coast_edge(name, hz, H)
    G = Ground(L, rng, hz, H, (lambda x: edge(x) + 12), k)
    G.top = hz + (H - hz) * STRIP[name] * 1.4
    G.base()
    if name == 'track':
        # long bands that survive fast sideways motion
        for i in range(120):
            y = hz + (rng.random() ** 1.35) * D * 1.04 + 8; s = G.s(y)
            w = rng.uniform(900, 2600) * (.35 + s)
            bar_y = y
            top, bot = [], []
            for j in range(41):
                u = j / 40; e = math.sin(math.pi * u) ** .55; xx = x0 = (i * 811 % W) + (u - .5) * w
                th = (4 + 46 * s) * e
                top.append((xx, bar_y - th * (1 + .2 * math.sin(j * .31 + i) + .1 * math.sin(j * .73 + i * 2))))
                bot.append((xx, bar_y + th * .35))
            L.fill(path(top + bot[::-1]), G.soft(rng.choice(('#a7c35e', '#98b752', '#6e9442', '#5f873f', '#b9c96c', '#7ea04a')), y), clip=G.sil)
    else:
        G.patches(30 if name == 'close' else 70, ('#9aba5c', '#76994a', '#a5be62'), (420, 1000), .075 if name != 'close' else .1)
        G.patches(14 if name == 'close' else 46, ('#8fb052', '#6c9144', '#9fbd5a'), (180, 460), .085)
        G.patches(14, ('#b6c46c', '#a9bd63'), (260, 600), .06, .1)
        G.swells({'close': 7, 'low': 6}.get(name, 12))
    G.middle(simple=name == 'close')
    # dirt scrapes
    for i in range({'track': 3, 'low': 3, 'close': 1}.get(name, 6)):
        x = rng.uniform(0, W); y = G.y(.3, .8); s = G.s(y); rx = rng.uniform(150, 380) * (.2 + s)
        L.fill(path(blob(rng, x, y, rx, rx * .09, .34, 60)), G.haze('#a5996a', y), clip=G.sil)
        L.fill(path(blob(rng, x - rx * .08, y + rx * .012, rx * .7, rx * .055, .34, 50)), G.haze('#bfae80', y), clip=G.sil)
    n = 6
    shadows = [((i + rng.uniform(.2, .8)) * W / n, (.13, .46, .92)[i % 3] + rng.uniform(-.05, .05),
                rng.uniform(420, 760) * (.5, .85, 1.1)[i % 3], D * (.028, .065, .10)[i % 3]) for i in range(n)]
    if name == 'track':
        shadows = [(x, u, rx * 1.9, ry * .42) for x, u, rx, ry in shadows]
    G.cloud_shadows(shadows)
    G.ticks({'close': 40, 'low': 90, 'track': 90}.get(name, 150), .3 if name == 'close' else .04)
    G.flowers({'close': 2, 'low': 8, 'track': 12}.get(name, 18))
    if True:                                                # sunlit grass lip along the cliff
        x = 0.0
        while x < W:
            tall = rng.uniform(10, 38) * (1 if name == 'coast' else .7)
            for j in range(rng.randint(2, 6)):
                xx = x + j * rng.uniform(5, 26)
                G.blade(xx, float(edge(xx % W)) + 17, tall * rng.uniform(.45, 1.0), rng.uniform(5, 10), rng.uniform(-8, 18),
                        rng.choice(('#a9c764', '#b9d072', '#8fb052')))
            x = xx + rng.uniform(30, 330)
    # hero rocks and tufts, far to near
    items = []
    D2 = H - G.top
    if name != 'close':
        G.worn(1750, G.top + D2 * .42, 620 if name != 'low' else 420)
        G.worn(4650, G.top + D2 * .30, 420 if name != 'low' else 300)
    items = []
    big = {'meadow': ((900, .30, 420), (4100, .46, 470)), 'coast': ((600, .24, 520), (3050, .42, 600), (5150, .20, 440)),
           'low': ((1500, .4, 260), (4600, .3, 300)), 'close': ((900, .8, 520), (4100, .72, 480)), 'track': ((1400, .3, 360), (4300, .5, 420))}[name]
    for x, u, w in big:
        items.append((G.top + D2 * u, 'out', x, w))
    nc = {'meadow': 15, 'coast': 17, 'low': 14, 'close': 7, 'track': 12}[name]
    for i in range(nc):
        y = G.y(.55 if name == 'close' else .06, 1.0, 1.1); x = (i + rng.uniform(.1, .9)) * W / nc; s = G.s(y)
        for j in range(rng.randint(1, 3)):
            yy = y + rng.uniform(-.012, .03) * D2
            items.append((yy, 'clump', x + j * (90 + 220 * s) * rng.uniform(.6, 1.2), (12 + 74 * G.s(yy)) * rng.uniform(.65, 1.15) * k))
    for y, kind, x, a in sorted(items):
        if kind == 'out': G.outcrop(x, y, a)
        elif kind == 'clump': G.clump(x, y, a)
        else: G.rock(x, y, a, a * rng.uniform(.4, .6))
    # the foreground falls into a darker edge
    y0 = hz + (H - hz) * .62
    pts = [(0, H + 40)] + [(x, y0 + (H - y0) * (.34 + .2 * float(PN(5, 11)(x) * .7 + PN(6, 29)(x) * .3))) for x in range(0, W + 1, 20)] + [(W, H + 40)]
    L.fill(path([(0, y0), (W, y0), (W, H + 40), (0, H + 40)]), '#2c4636', 1.0, shader=vgrad(y0, H, [(0, '#2c4636', 0), (1, '#2c4636', .34)]), clip=G.sil)
    L.fill(path(pts), '#3d5a3c', .14, clip=G.sil)
    return L, G

def front_layer(name, hz, H, seed):
    rng = random.Random(seed + 9); L = Layer(H)
    G = Ground(L, rng, hz, H, flat_edge(hz, seed), 1.0)
    G.haze = lambda c, y: c
    big = {'low': 1.0, 'close': 1.15, 'meadow': 1.0, 'coast': .95, 'track': 1.1}[name]
    x = rng.uniform(100, 500)
    while x < W:
        for j in range(rng.randint(2, 4)):
            G.tuft(x + j * rng.uniform(90, 170), H + rng.uniform(10, 50), rng.uniform(130, 300) * big, 11,
                   '#34553a', '#456a3e', '#66854a', 1.15, False)
        if rng.random() < .5:
            for q in range(rng.randint(4, 8)):
                fx = x + rng.uniform(-60, 300); fy = H - rng.uniform(60, 170)
                G.blade(fx, H + 10, H + 10 - fy, 6, rng.uniform(-8, 8), '#4e7a3a')
                for a in range(5):
                    an = a / 5 * math.tau
                    L.fill(path(blob(rng, fx + math.cos(an) * 13, fy + math.sin(an) * 8, 13, 9, .12, 12)), '#ece9d6')
                L.fill(path(blob(rng, fx, fy, 8, 6, .1, 10)), '#e3bf55')
        x += rng.uniform(850, 1500)
    return L

# ------------------------------------------------------------------ assembly
STRIP = {'meadow': .12, 'coast': .215, 'low': .17, 'close': .12, 'track': .085}   # sea depth, share of ground height
TALL = {'meadow': .58, 'coast': .72, 'low': .42, 'close': .55, 'track': .42}

def far_layer(name, hz, H, seed):
    """the same bay in every view: open sea, small mountains beyond it, one headland, the same stacks"""
    L = Layer(H); strip = (H - hz) * STRIP[name]; k = TALL[name]
    sea_layer(L, random.Random(5), hz, int(hz + max(strip * 2.1, 120)))
    m = [(520, 74, 330), (840, 122, 420), (1190, 88, 360), (1500, 54, 330), (1800, 30, 300)]
    ridge(L, random.Random(8), hz + 1, [(x, h * k, w) for x, h, w in m], 51, '#9fb6c6', '#8ea6b9', '#bccfd4', 6 * k, hz + 1)
    headland(L, random.Random(77), hz, strip, k)
    r = random.Random(12)
    for x, y, w, h in ((2250, .36, 92, 170), (1420, .26, 54, 108)) if name != 'track' else ():
        y = hz + y * strip; g = max(k, .68); h *= g; w *= .5 + .5 * g
        P = lambda pts: rough(r, [(x + u * w, y - v * h) for u, v in pts], 2.5, 14)
        sil = path(P([(-1.45, -.02), (-1.05, .13), (-.66, .2), (-.45, .34), (-.36, .72), (-.14, .78), (-.06, 1.0), (.16, .9),
                      (.3, .58), (.52, .38), (.94, .2), (1.55, -.02)]))
        L.fill(sil, '#99928c')                              # one rock: a broad foot narrowing to a crag
        L.fill(path(P([(-.06, 1.02), (.5, .7), (1.7, -.1), (.2, -.1), (.34, .26), (.05, .5)])), '#7d7a82', clip=sil)
        L.fill(path(P([(-1.1, .1), (-.5, .22), (-.34, .7), (-.14, .76), (-.2, .4), (-.52, .12)])), '#b6ae9d', clip=sil)
        L.fill(path([(x - w * 2, y - 8), (x + w * 2, y - 8), (x + w * 2, y + 8), (x - w * 2, y + 8)]), '#5d5a66', clip=sil)
        ink(L, r, P([(-1.45, -.02), (-1.05, .13), (-.66, .2), (-.45, .34), (-.36, .72), (-.14, .78), (-.06, 1.0), (.16, .9),
                     (.3, .58), (.52, .38), (.94, .2), (1.55, -.02)]), 3.2, '#4a3935')
        crack(L, r, x - w * .08, y - h * .72, 1.4, h * .42, 2.6, '#4a3935', clip=sil)
        ink(L, r, [(x - w * 1.5, y + 1), (x, y + 2), (x + w * 1.6, y)], 3.4, '#4a3f42')
        for x0, x1, dy in ((x - w * 2.2, x - w * .5, 3), (x - w * .1, x + w * 2.3, 5), (x - w * 1.1, x + w * .9, 11)):
            ink(L, r, [(x0, y + dy + 1), ((x0 + x1) / 2, y + dy + r.uniform(-2, 2)), (x1, y + dy)], r.uniform(4.0, 6.5), '#dce7e6')
        L.fill(path(blob(r, x, y + 18, w * .6, 2.6, .2, 16)), '#4d6d7e', .75)
    return L

SPEC = {'meadow': (2160, .58, 11), 'coast': (2160, .58, 23), 'low': (2400, .80, 37),
        'close': (2160, .62, 41), 'track': (2160, .45, 53)}

def finish(name, layer, hz, H, seed, name_=''):
    """painted tone inside the flat shapes, then settle the saturation"""
    a = layer.rgba()
    rgb = a[..., :3]
    if name == 'far':
        rgb = brushed(rgb, brush_field(H, seed + 70, 7000, 90, 20, 1.25, .25), 3.6, .5)
        rgb = calm(rgb, .80)
        if name_ == 'close': rgb = rgb * .78 + np.array([184, 201, 205], np.float32) * .22
    elif name == 'near':
        rgb = brushed(rgb, brush_field(H, seed + 71, 9000, 210, 30, 0.0, .1, depth=hz), 3.2, .9)
        rgb = brushed(rgb, brush_field(H, seed + 72, 5000, 80, 17, -1.3, .25, depth=hz), 2.8, .4)
        rgb = calm(rgb, .66)
    else:
        rgb = calm(brushed(rgb, brush_field(H, seed + 73, 3000, 70, 14, -1.35, .3), 3.0, .4), .66)
    a[..., :3] = rgb.astype(np.uint8)
    a[a[..., 3] == 0, :3] = 0
    return a

def put(dst, data, params):
    """whole file or nothing: readers never see a half-written plate"""
    tmp = os.path.join(os.path.dirname(dst), '.tmp_' + os.path.basename(dst))
    assert cv2.imwrite(tmp, data, params)
    os.replace(tmp, dst)

def png(dst, rgba):
    # bleed edge colour into clear pixels so straight-alpha resizing leaves no dark fringe
    rgb = rgba[..., :3].copy(); clear = rgba[..., 3] == 0
    for _ in range(3):
        grown = cv2.dilate(rgb, np.ones((3, 3), np.uint8))
        empty = clear & (rgb.max(2) == 0); rgb[empty] = grown[empty]
    rgba[..., :3] = rgb
    put(dst, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 3])

def run(name):
    H, f, seed = SPEC[name]; hz = int(round(H * f))
    out = lambda s: os.path.join(TEX, f'h_{name}_{s}')
    put(out('sky.jpg'), sky(name, H, hz, seed)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    png(out('far.png'), finish('far', far_layer(name, hz, H, seed), hz, H, seed, name))
    png(out('near.png'), finish('near', near_layer(name, hz, H, seed)[0], hz, H, seed))
    png(out('front.png'), finish('front', front_layer(name, hz, H, seed), hz, H, seed))
    j = os.path.join(TEX, 'h_plates.json')
    d = json.load(open(j)) if os.path.exists(j) else {}
    d[name] = {'horizon': round(hz / H, 5), 'size': [W, H]}
    with open(j + '.tmp', 'w') as fh: json.dump(d, fh, indent=1)
    os.replace(j + '.tmp', j)

if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or SPEC:
        t = time.time(); run(n); print(n, round(time.time() - t, 1), 's', flush=True)
