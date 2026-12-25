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

# ------------------------------------------------------------------ sky and clouds
def puff_path(rng, x, y, r, sq=1.0):
    ph = rng.uniform(0, 7); k = rng.choice((5, 6, 7))
    pts = []
    for i in range(72):
        a = i / 72 * math.tau
        rr = r * (1 + .055 * abs(math.sin(a * k / 2 + ph)) - .03 + .02 * math.sin(3 * a + ph * 2))
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * sq))
    return path(pts)

def cloud(L, rng, cx, base, w, h, tones, lean=0.0):
    """cumulus: stacked round lobes on a flat blue-grey underside. tones = (under, shade, body, light)"""
    under, shade, body, light = tones
    puffs = []
    n = max(5, int(w / max(h, 1) * 3.2))
    for i in range(n):                                   # lower row
        u = (i + .5) / n; env = math.sin(math.pi * u) ** .6
        r = h * (.14 + .22 * env) * rng.uniform(.8, 1.2)
        puffs.append([cx + (u - .5) * w * .92, base - r * rng.uniform(.25, .6), r])
    peak = rng.uniform(.34, .62)
    for i in range(max(3, n // 2 + 1)):                  # towers
        u = min(.86, max(.14, peak + rng.gauss(0, .17))); env = math.exp(-((u - peak) / .26) ** 2)
        r = h * (.17 + .19 * env) * rng.uniform(.85, 1.12)
        y = base - max(r * .7, (h - r) * env * rng.uniform(.65, 1.0))
        puffs.append([cx + (u - .5) * w * .8 + lean * (base - y), y, r])
    for x, y, r in list(puffs):                          # little bumps on the crown
        if rng.random() < .65:
            a = rng.uniform(-2.7, -.45)
            puffs.append([x + math.cos(a) * r * .86, y + math.sin(a) * r * .86, r * rng.uniform(.26, .46)])
    puffs.sort(key=lambda p: p[1])
    shapes = [puff_path(rng, *p) for p in puffs]
    union = skia.Path()
    for s in shapes: union.addPath(s)
    left, right = cx - w * .62, cx + w * .62
    top = base - h * 1.6
    # flat bottom with rounded ends
    cut = [(left - h, top - h), (right + h, top - h), (right + h, base - h * .07)]
    for i in range(13):
        u = 1 - i / 12; x = left + (right - left) * u
        cut.append((x, base + h * .012 * math.sin(u * 17 + cx) - h * .09 * abs(2*u - 1) ** 6))
    cut.append((left - h, base - h * .07))
    cut = path(cut)
    b = union.getBounds()
    for dx in (-W, 0, W):
        if b.right() + dx < 0 or b.left() + dx > W: continue
        c = L.c; c.save(); c.translate(dx, 0); c.clipPath(cut, skia.ClipOp.kIntersect, True)
        c.drawPath(union, paint(body))
        c.save(); c.clipPath(union, skia.ClipOp.kIntersect, True)
        for (x, y, r), s in zip(puffs, shapes):
            c.save(); c.clipPath(s, skia.ClipOp.kIntersect, True)
            c.drawPath(s, paint(shade))
            c.drawCircle(x - r * .15, y - r * .27, r * .95, paint(body))
            c.drawCircle(x - r * .32, y - r * .48, r * .77, paint(light))
            c.restore()
        # underside: overlapping shadow lobes with an uneven top, not a level stripe
        r2 = random.Random(int(cx * 7 + base))
        sh, deep = skia.Path(), skia.Path()
        depth = r2.uniform(.55, 1.15)
        x = left + w * .08
        while x < right - w * .05:
            u = (x - left) / (right - left); env = max(0, math.sin(math.pi * u))
            r = h * r2.uniform(.06, .25) * (.4 + .85 * env) * depth
            y = base - r * r2.uniform(.05, .55)
            sh.addPath(puff_path(r2, x, y, r, .72))
            deep.addPath(puff_path(r2, x + r * .3, base + r * .12, r * .8, .5))
            x += r * r2.uniform(.8, 1.35) + (w * r2.uniform(.04, .14) if r2.random() < .22 else 0)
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
    top = {'low': '#3f86cf', 'close': '#5a9fd8'}.get(name, '#4c93d4')
    L = Layer(H); B = Layer(H)
    k = hz
    grad = [(0, top), (.34, '#68abdf'), (.62, '#8cc4e6'), (.85, '#b4daea'), (1.0, '#d3eae9')]
    y = np.arange(H, dtype=np.float32)
    ys = np.array([p * k for p, _ in grad]); cs = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for _, c in grad], np.float32)
    base = np.stack([np.interp(y, ys, cs[:, j]) for j in range(3)], 1).astype(np.float32)[:, None, :]
    T = ('#9fbad8', '#bfd3e8', '#e4edf4', '#fdfbf3')       # under, shade, body, light
    Tm = ('#a6c3de', '#bdd5e8', '#dbe9f1', '#f4f7f2')
    Tf = ('#aecde3', '#bfdae9', '#d2e7ee', '#e7f1ee')
    unit = hz / 1250.0
    # horizon rank: small, flat, pale
    x = rng.uniform(0, 200)
    while x < W and name != 'close':
        w = rng.uniform(230, 520); h = w * rng.uniform(.17, .26)
        w *= rng.choice((.5, .8, 1.0, 1.35)); h = w * rng.uniform(.13, .27)
        cloud(L, rng, x, hz - rng.uniform(205, 345) * min(1.2, unit), w, h, Tf)
        x += w * rng.choice((.6, 1.1, 1.7, 2.6))
    if name == 'track':
        for i in range(14):
            cy = rng.uniform(.14, .66) * hz; w = rng.uniform(600, 1500)
            bar(B, rng, i * W / 14 + rng.uniform(-200, 200), cy, w, w * rng.uniform(.018, .032), rng.choice(('#cfe4f1', '#bcd9ee', '#e3eff3')), .85)
        for i in range(5):
            cloud(L, rng, i * W / 5 + rng.uniform(100, 700), hz * rng.uniform(.56, .7), rng.uniform(800, 1150), rng.uniform(170, 260), T, .25)
    else:
        big = {'meadow': (5, (760, 1250), (330, 520), .60), 'coast': (5, (800, 1350), (300, 470), .60),
               'low': (6, (1000, 1600), (600, 900), .74), 'close': (4, (1200, 1700), (500, 680), .54)}[name]
        n, wr, hr, by = big
        off = rng.uniform(0, W / n)
        for i in range(n):
            cx = off + i * W / n + rng.uniform(-160, 160)
            sc = (1.0, .66, .9, .74, 1.08, .6)[i % 6]
            w = rng.uniform(*wr) * sc; h = rng.uniform(*hr) * sc
            yb = hz * (by + rng.uniform(-.06, .05) - (.13 if name == 'low' and i % 2 else 0))
            cloud(L, rng, cx, yb, w, h, T, rng.uniform(-.1, .2))
            # companions
            cloud(L, rng, cx + w * rng.uniform(.62, .8), yb + rng.uniform(-30, 40), w * .34, h * .26, Tm)
            cloud(L, rng, cx + W / n * .52 + rng.uniform(-120, 120), yb - hz * rng.uniform(.2, .36), rng.uniform(280, 500), rng.uniform(85, 150), T)
            bar(B, rng, cx - w * .55, yb + rng.uniform(5, 30), rng.uniform(300, 640), 11, Tm[2])
            bar(B, rng, cx + w * .4, yb - h * rng.uniform(1.15, 1.6), rng.uniform(300, 620), 15, '#cfe3f1', .7)
    pm = warp(L.rgba(), seed + 5, 9.0, 48)
    img = pm[..., :3] + base * (1 - pm[..., 3:] / 255)
    b = B.rgba().astype(np.float32); a = b[..., 3:] / 255
    img = img * (1 - a * (1 - pm[..., 3:] / 255)) + b[..., :3] * a * (1 - pm[..., 3:] / 255)
    img += np.random.default_rng(1).random(img.shape[:2], np.float32)[..., None] - .5   # dither against banding
    return np.clip(img, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ distant land
def ridge(L, rng, base, peaks, seed, lit, dark, haze, rough=10, bottom=None):
    """peaks = [(x, height, halfwidth)]; returns silhouette function"""
    n1, n2 = PN(seed, 46), PN(seed + 1, 170)
    xs = np.arange(-40, W + 41, 8.0)
    def yf(x):
        x = np.asarray(x, float); h = np.zeros_like(x)
        for px, ph, pw in peaks:
            d = (x - px + W / 2) % W - W / 2
            v = ph * np.clip(1 - np.abs(d / pw) ** 1.55, 0, 1) ** 1.25
            h = np.maximum(h, v)
        return base - h - (n1(x) * rough + n2(x) * rough * .3) * np.clip(h / 60 + .25, 0, 1)
    bottom = bottom or base + 60
    sil = path([(-40, bottom)] + list(zip(xs, yf(xs))) + [(W + 40, bottom)])
    L.c.drawPath(sil, paint(lit))
    for px, ph, pw in sorted(peaks, key=lambda p: p[1]):
        if ph < 25: continue
        for k, (off, frac) in enumerate(((0.0, .62), (.42, .30), (-.45, .24))):
            x0 = px + off * pw; y0 = float(yf(x0)); drop = base - y0
            if drop < 20: continue
            edge = np.linspace(x0, x0 + pw * frac, 14)
            poly = [(x, float(yf(x)) - 2) for x in edge]
            end = x0 + pw * frac * rng.uniform(.45, .7)
            sh = skia.Path(); sh.moveTo(*map(float, poly[0]))
            for q in poly[1:]: sh.lineTo(float(q[0]), float(q[1]))
            foot = base + 10; dy = foot - y0
            sh.quadTo(float(x0 + pw * frac * .9), float(foot - dy * .25), float(end), float(foot))
            sh.quadTo(float(end - pw * .04), float(foot - dy * .45), float(x0 + (end - x0) * .35), float(y0 + dy * .42))
            sh.quadTo(float(x0 + pw * .02), float(y0 + dy * .2), float(x0), float(y0 - 2))
            sh.close()
            L.fill(sh, dark, 1.0 if k == 0 else .7, clip=sil)
    if haze:
        L.c.drawPath(sil, skia.Paint(AntiAlias=True, Shader=vgrad(base - 170, base + 10, [(0, haze, 0), (1, haze, .75)])))
    return yf, sil

def peaks(rng, n, h, w, gaps=()):
    out = []
    for i in range(n):
        x = (i + rng.uniform(.15, .85)) * W / n
        out.append((x, rng.uniform(*h), rng.uniform(*w)))
    return out

def cliff(L, rng, x0, x1, top, sea, haze=0.0, seed=3):
    """headland: tapering terraced profile, angled buttresses, grass cap, foam at its foot"""
    c = lambda h: mix(h, '#a9cbe0', haze)
    ws = x1 - x0; H = sea - top
    keys = [(0, 0), (.05, .16), (.14, .24), (.2, .5), (.31, .62), (.37, .9), (.5, 1.0), (.6, .84), (.68, .9), (.8, .72), (.86, .42), (.93, .3), (1.0, 0)]
    crest = []
    for i in range(len(keys) - 1):
        (u0, v0), (u1, v1) = keys[i], keys[i + 1]
        for j in range(4):
            t = j / 4; u = u0 + (u1 - u0) * t; v = v0 + (v1 - v0) * t + (rng.uniform(-.035, .035) if j else 0)
            crest.append((x0 + ws * u, sea - H * v - 3))
    crest.append((x1, sea - 3))
    sil = path([(x0 - 40, sea + 3)] + crest + [(x1 + 25, sea + 3)])
    L.fill(sil, c('#b7a892'))
    x = x0 - 20
    while x < x1:                                          # buttresses: shaded flank right of each rib
        fw = rng.uniform(.06, .15) * ws; t0 = top - 30; kink = top + H * rng.uniform(.35, .7); lean = rng.uniform(.1, .45) * fw
        L.fill(path([(x + fw * .45, t0), (x + fw * .8, t0), (x + fw * .74 + lean * .4, kink), (x + fw * 1.02 + lean, sea + 5),
                     (x + fw * .35 + lean, sea + 5), (x + fw * .52, kink + H * .07)]), c('#8b8189'), clip=sil)
        L.fill(path([(x + fw * .62, kink - H * .1), (x + fw * .72, sea + 5), (x + fw * .5 + lean * .5, sea + 5)]), c('#6d6877'), clip=sil)
        L.fill(path([(x + fw * .12, t0), (x + fw * .3, t0), (x + fw * .2, top + H * rng.uniform(.4, .9))]), c('#d3c4a8'), clip=sil)
        if rng.random() < .55:                             # a broken shelf, grass on top
            ly = top + H * rng.uniform(.45, .8)
            L.fill(path([(x, ly), (x + fw * .25, ly - H * .05), (x + fw * .55, ly - H * .01), (x + fw * .6, ly + H * .07), (x + fw * .3, ly + H * .03)]), c('#8b8189'), clip=sil)
            L.fill(path([(x, ly), (x + fw * .25, ly - H * .05), (x + fw * .55, ly - H * .01), (x + fw * .3, ly - H * .005)]), c('#7f9c55'), clip=sil)
        x += fw * rng.uniform(.8, 1.15)
    under = []
    for i in range(len(crest) - 1, -1, -1):
        px, py = crest[i]; d = H * (.07 if i % 2 else rng.uniform(.14, .27))
        under.append((px, min(sea - 3, py + d)))
    L.fill(path(crest + under), c('#658d4c'), clip=sil)
    L.fill(path([(px, py - 3) for px, py in crest] + [(px, py + H * (.045 + .03 * math.sin(px * .04))) for px, py in crest[::-1]]), c('#93b45b'), clip=sil)
    for i in range(int(ws / 90)):                          # fallen boulders
        px = x0 + rng.uniform(.02, .98) * ws; r = rng.uniform(.05, .11) * H
        L.fill(path([(px - r * 1.4, sea + 3), (px - r * .7, sea - r), (px + r * .4, sea - r * 1.2), (px + r * 1.3, sea + 3)]), c('#a3957f'))
        L.fill(path([(px + r * .1, sea + 3), (px + r * .4, sea - r * 1.2), (px + r * 1.3, sea + 3)]), c('#76707b'))
    for i in range(int(ws / 40)):                          # foam
        px = x0 + rng.uniform(-.02, 1.02) * ws
        L.fill(path(blob(rng, px, sea + rng.uniform(1, 9), rng.uniform(18, 55), rng.uniform(2.5, 7), .3, 20)), '#eaf5f3')

def sea_layer(L, rng, hz, bottom):
    D = bottom - hz
    L.c.drawRect(skia.Rect.MakeLTRB(0, hz, W, bottom), skia.Paint(Shader=vgrad(hz, bottom, [(0, '#8fbfd8', 1), (.07, '#6aabce', 1), (.34, '#4f98c0', 1), (1, '#3b7fa8', 1)])))
    for i in range(150):                                   # long tonal bands
        u = rng.random() ** 1.5; y = hz + 6 + u * D
        bar(L, rng, rng.uniform(0, W), y, rng.uniform(150, 700) * (.4 + u), 1.5 + u * 9, rng.choice(('#62a6c9', '#4389b2', '#77b5d1', '#3f82ab')), .9)
    for i in range(520):                                   # glints
        u = rng.random() ** 1.7; y = hz + 5 + u * D
        x = rng.uniform(0, W)
        if i % 3 == 0: x = W * .31 + rng.gauss(0, 260 + 500 * u)
        w = rng.uniform(14, 70) * (.35 + u * 1.3)
        bar(L, rng, x, y, w, .9 + u * 3.2, rng.choice(('#b9dde6', '#dff0ee', '#9ccfe0')))
    L.c.drawRect(skia.Rect.MakeLTRB(0, hz - 1, W, hz + 3), paint('#a9cfdf'))

# ------------------------------------------------------------------ meadow
class Ground:
    def __init__(self, L, rng, hz, H, edge, k=1.0):
        self.L, self.rng, self.hz, self.H, self.edge, self.k = L, rng, hz, H, edge, k
        xs = np.arange(-40, W + 41, 10.0)
        self.sil = path([(-40, H + 40)] + list(zip(xs, edge(xs))) + [(W + 40, H + 40)])

    def s(self, y):                    # 0 at horizon, 1 at the bottom row
        return max(0.0, (y - self.hz) / (self.H - self.hz))

    def y(self, lo=0.0, hi=1.0, p=1.0):
        return self.hz + (lo + (hi - lo) * self.rng.random() ** p) * (self.H - self.hz)

    def haze(self, c, y):
        return mix(c, '#b5cfc0', max(0, 1 - self.s(y) / .34) * .72)

    def base(self):
        stops = [(0, '#aec79e', 1), (.08, '#a3bf7d', 1), (.3, '#92b259', 1), (.65, '#81a44a', 1), (1, '#6e9342', 1)]
        self.L.c.drawPath(self.sil, skia.Paint(AntiAlias=True, Shader=vgrad(self.hz, self.H, stops)))

    def patches(self, n, tones, w=(500, 1100), flat=.085, lo=.02, spikes=True, p=1.3):
        r = self.rng
        items = sorted((self.y(lo, 1.08, p), r.uniform(0, W), r.choice(tones)) for _ in range(n))
        for y, x, t in items:
            s = self.s(y); rx = r.uniform(*w) * (.12 + s) * self.k; ry = rx * flat * r.uniform(.7, 1.3)
            pts = blob(r, x, y, rx, ry, .34, 22)
            c = self.haze(t, y)
            self.L.fill(smooth(pts), c, 1.0, clip=self.sil)
            if spikes:                                      # grass tips breaking the far edge
                h = (5 + 30 * s) * self.k
                for i in range(int(rx / (h * 2.6 + 6))):
                    xx = x + r.uniform(-.8, .8) * rx
                    yy = y - ry * math.sqrt(max(0, 1 - ((xx - x) / rx) ** 2)) + h * .45
                    for u in (-.6, 0, .6):
                        self.blade(xx + u * h * .5, yy, h * r.uniform(.5, 1), h * .16, u * h * .5 + h * .15, c, 1.0, self.sil)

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
            crest = [(x + (u - .5) * w, top(u) - (i % 2) * (2 + 9 * s) * math.sin(math.pi * u)) for i, u in enumerate(us)]
            sil = path(crest + [(x + .5 * w, y + h * 1.3), (x - .5 * w, y + h * 1.3)])
            for tone, off in (('#a3c05e', 0.0), ('#739a49', 1.0)):
                c = self.haze(tone, y)
                g = vgrad(y - h, y + h * .04, [(0, c, 1), (.5, c, .8), (1, c, 0)])
                if off == 0:
                    self.L.fill(sil, c, clip=self.sil, shader=g)
                else:
                    a = x + (peak - .5) * w
                    curve = [(a + w * (.17 * math.sin(math.pi * .5 * t) ** 1.5 + .02 * math.sin(t * 9)), top(peak) + h * 2.1 * t) for t in (1, .85, .7, .55, .4, .27, .15, .06)]
                    flank = [p for p in crest if p[0] >= a] + [(x + .46 * w, y + h)] + curve
                    self.L.fill(path(flank), c, clip=self.sil, shader=g)

    def cloud_shadows(self, spots):
        r = self.rng
        for x, u, rx, ry in spots:
            y = self.hz + u * (self.H - self.hz)
            for j in range(3):
                self.L.fill(smooth(blob(r, x + (j - 1) * rx * .7, y + r.uniform(-ry, ry) * .5, rx * r.uniform(.6, .95), ry * r.uniform(.7, 1.1), .25, 30)),
                            '#2f6460', 1.0, clip=self.sil) if False else None
            p = skia.Path()
            for j in range(3):
                p.addPath(path(blob(r, x + (j - 1) * rx * .65, y + r.uniform(-ry, ry) * .6, rx * r.uniform(.5, .9), ry * r.uniform(.6, 1.15), .34, 110, 7 + 22 * self.s(y))))
            p.setFillType(skia.PathFillType.kWinding)
            self.L.fill(p, '#285a63', .21, clip=self.sil)

    def blade(self, x, y, h, w, lean, color, alpha=1.0, clip=None):
        p = skia.Path()
        tx, ty = x + lean, y - h
        p.moveTo(x - w, y)
        p.quadTo(x - w * .55 + lean * .12, y - h * .62, tx, ty)
        p.quadTo(x + w * .45 + lean * .25, y - h * .52, x + w, y)
        p.close()
        self.L.fill(p, color, alpha, clip)

    def tuft(self, x, y, h, n=11, dark='#4f7a3b', mid='#6c9842', light='#9dbd58', spread=1.0, shadow=True):
        r = self.rng; wd = h * .75 * spread
        if shadow:
            self.L.fill(path(blob(r, x + h * .18, y, wd * .92, h * .14, .2, 24)), self.haze('#557f3c', y))
        for tone, cnt, hs, ws in ((dark, n, 1.0, 1.0), (mid, int(n * .8), .82, .85), (light, int(n * .45), .66, .55)):
            tone = self.haze(tone, y)
            for i in range(cnt):
                u = r.uniform(-1, 1) - (.25 if tone == light else 0)
                self.blade(x + u * wd * .55 * ws, y + r.uniform(-.03, .05) * h, h * hs * r.uniform(.55, 1.05) * (1 - .28 * u * u),
                           h * r.uniform(.055, .095), u * h * r.uniform(.25, .65) + r.uniform(-.06, .14) * h, tone)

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
                for u in (-.55, 0, .55):
                    self.blade(xx + u * h * .34, yy, h * r.uniform(.5, .9) * (1 - .25 * abs(u)), h * .075, u * h * .42 + h * .08, c, 1.0, self.sil)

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

    def rock(self, x, y, w, h):
        r = self.rng; L = self.L; c = lambda t: self.haze(t, y)
        L.fill(path(blob(r, x + w * .14, y, w * .66, h * .2, .15, 30)), c('#547a40'))
        j = lambda v: v * r.uniform(.8, 1.2)
        kind = r.randrange(3)
        if kind == 1: h *= .7; w *= 1.2
        if kind == 2: h *= 1.2; w *= .82
        P = [(x - j(w*.5), y), (x - j(w*.46), y - j(h*.5)), (x - j(w*.24), y - j(h*(.9, 1.0, .62)[kind])), (x + j(w*.07), y - j(h)),
             (x + j(w*.32), y - j(h*.72)), (x + j(w*.5), y - j(h*.28)), (x + j(w*.47), y + h*.03), (x, y + h*.07)]
        sil = smooth([p for q in zip(P, P[1:] + P[:1]) for p in (q[0], q[0], ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2))]); L.fill(sil, c('#aeaa9d'))
        L.fill(path([P[1], P[2], P[3], P[4], (x + w*.12, y - h*.66), (x - w*.17, y - h*.6)]), c('#d0cab6'), clip=sil)
        L.fill(path([(x + w*.12, y - h*.66), P[4], P[5], P[6], (x + w*.14, y + h*.1), (x + w*.2, y - h*.34)]), c('#7f8389'), clip=sil)
        L.fill(path([(x - w*.5, y - h*.14), (x - w*.2, y - h*.2), (x + w*.18, y - h*.08), (x + w*.5, y - h*.14), (x + w*.5, y + h*.2), (x - w*.5, y + h*.2)]), c('#76777c'), clip=sil)
        L.fill(path([(x - w*.1, y - h*.62), (x - w*.06, y - h*.62), (x - w*.14, y - h*.24)]), c('#8b8a86'))
        for i in range(int(7 + w / 60)):
            self.tuft(x + r.uniform(-.56, .56) * w, y + r.uniform(0, .09) * h, h * r.uniform(.18, .34), 6, shadow=False)

def flat_edge(hz, seed, amp=14):
    a, b = PN(seed, 17), PN(seed + 1, 71)
    return lambda x: hz + 2 + amp * (.5 + .5 * a(x)) + b(x) * amp * .2

def coast_edge(hz, H, seed):
    D = H - hz
    a, b, c = PN(seed, 9), PN(seed + 1, 33), PN(seed + 2, 260)
    return lambda x: hz + D * (.215 + .095 * a(x) + .030 * b(x)) + c(x) * D * .006

def near_layer(name, hz, H, seed):
    rng = random.Random(seed); L = Layer(H); D = H - hz
    k = {'close': 1.8, 'low': .9}.get(name, 1.0)
    edge = coast_edge(hz, H, 21) if name == 'coast' else flat_edge(hz, seed)
    if name == 'coast':                                     # rock showing under the turf, in broken outcrops
        x = rng.uniform(0, 200)
        while x < W - 40:
            w = rng.uniform(90, 330); xs_ = np.linspace(x, x + w, 11)
            top = [(px, float(edge(px)) + 16) for px in xs_]
            low = []
            for i, px in enumerate(xs_[::-1]):
                u = i / 10
                low.append((px + rng.uniform(-9, 9), float(edge(px)) + 16 - math.sin(math.pi * u) ** .6 * rng.uniform(16, 52)))
            sil = path([(q[0], q[1] + 4) for q in top] + low)
            L.fill(sil, '#a8977f')
            for i in range(int(w / 45)):
                px = x + rng.uniform(.05, .95) * w; py = float(edge(px))
                L.fill(path([(px, py - 60), (px + rng.uniform(14, 36), py - 60), (px + rng.uniform(2, 20), py + 30)]), '#7d7480', clip=sil)
            x += w + rng.uniform(60, 420)
    G = Ground(L, rng, hz + (0), H, (lambda x: edge(x) + (12 if name == 'coast' else 0)), k)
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
                top.append((xx, bar_y - th * (1 + .25 * math.sin(j * 2.1 + i)) - (j % 2) * s * 14 * e))
                bot.append((xx, bar_y + th * .35))
            L.fill(path(top + bot[::-1]), G.haze(rng.choice(('#a7c35e', '#98b752', '#6e9442', '#5f873f', '#b9c96c', '#7ea04a')), y), clip=G.sil)
    else:
        G.patches(30 if name == 'close' else 70, ('#9aba5c', '#76994a', '#a5be62'), (420, 1000), .075 if name != 'close' else .1)
        G.patches(14 if name == 'close' else 46, ('#8fb052', '#6c9144', '#9fbd5a'), (180, 460), .085)
        G.patches(14, ('#b6c46c', '#a9bd63'), (260, 600), .06, .1)
        G.swells({'close': 7, 'low': 6}.get(name, 12))
    # dirt scrapes
    for i in range({'track': 3, 'low': 3}.get(name, 6)):
        x = rng.uniform(0, W); y = G.y(.3, .8); s = G.s(y); rx = rng.uniform(150, 380) * (.2 + s)
        L.fill(path(blob(rng, x, y, rx, rx * .09, .3, 60, 9 * s)), G.haze('#a5996a', y), clip=G.sil)
        L.fill(path(blob(rng, x - rx * .08, y + rx * .012, rx * .7, rx * .055, .3, 50, 5 * s)), G.haze('#bfae80', y), clip=G.sil)
    n = 6
    shadows = [((i + rng.uniform(.2, .8)) * W / n, (.13, .46, .92)[i % 3] + rng.uniform(-.05, .05),
                rng.uniform(420, 760) * (.5, .85, 1.1)[i % 3], D * (.028, .065, .10)[i % 3]) for i in range(n)]
    if name == 'track':
        shadows = [(x, u, rx * 1.9, ry * .42) for x, u, rx, ry in shadows]
    G.cloud_shadows(shadows)
    G.ticks({'close': 60, 'low': 160, 'track': 130}.get(name, 330))
    G.flowers({'close': 4, 'low': 14, 'track': 22}.get(name, 34))
    if name == 'coast':                                     # sunlit grass lip along the cliff
        x = 0.0
        while x < W:
            tall = rng.uniform(16, 46)
            for j in range(rng.randint(3, 11)):
                xx = x + j * rng.uniform(8, 17)
                G.blade(xx, float(edge(xx % W)) + 17, tall * rng.uniform(.45, 1.0), rng.uniform(5, 10), rng.uniform(-8, 18),
                        rng.choice(('#a9c764', '#b9d072', '#8fb052')))
            x = xx + rng.uniform(10, 120)
    # hero rocks and tufts, far to near
    items = []
    nr = {'meadow': 11, 'coast': 12, 'low': 8, 'close': 5, 'track': 10}[name]
    for i in range(nr):
        y = G.y(.30 if name == 'coast' else .08, .80, 1.2); s = G.s(y)
        x = (i + rng.uniform(.1, .9)) * W / nr
        items.append((y, 'rock', x, rng.uniform(150, 330) * (.18 + s) * k, rng.uniform(.42, .66)))
    nt = {'meadow': 60, 'coast': 55, 'low': 46, 'close': 18, 'track': 46}[name]
    for i in range(nt):
        y = G.y(.34 if name == 'coast' else .07, 1.0, 1.1); x = rng.uniform(0, W)
        for j in range(rng.randint(1, 3)):
            yy = y + rng.uniform(-.015, .025) * D; s = G.s(yy)
            items.append((yy, 'tuft', x + j * (70 + 120 * s) + rng.uniform(-30, 30), (16 + 105 * s) * rng.uniform(.6, 1.15) * k, 0))
    for y, kind, x, a, b in sorted(items):
        if kind == 'rock':
            G.rock(x, y, a, a * b)
            if int(x) % 3:
                sd = 1 if int(x) % 2 else -1
                G.rock(x + sd * a * .72, y + a * .06, a * .38, a * .38 * b * .9)
        else:
            G.tuft(x, y, a, 10)
    return L, G

def front_layer(name, hz, H, seed):
    rng = random.Random(seed + 9); L = Layer(H)
    G = Ground(L, rng, hz, H, flat_edge(hz, seed), 1.0)
    G.haze = lambda c, y: c
    big = {'low': 1.0, 'close': 1.15, 'meadow': 1.0, 'coast': .95, 'track': 1.1}[name]
    x = rng.uniform(100, 500)
    while x < W:
        for j in range(rng.randint(2, 4)):
            G.tuft(x + j * rng.uniform(90, 170), H + rng.uniform(10, 50), rng.uniform(150, 290) * big, 13,
                   '#3f6a37', '#57843c', '#83a94b', 1.15, False)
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
def far_layer(name, hz, H, seed):
    rng = random.Random(seed + 3); L = Layer(H)
    u = {'low': .75, 'close': 1.5}.get(name, 1.0)
    if name == 'coast':
        sea_layer(L, rng, hz, int(hz + (H - hz) * .42))
        # faint far shore
        ridge(L, rng, hz + 1, [(700, 70, 520), (1100, 46, 420), (4200, 56, 640)], 51, '#a3c3d8', '#94b7d0', None, 5, hz + 1)
        for x0, x1, th, hazev in ((1350, 2300, 150, .42), (2800, 4500, 330, .08), (4950, 5720, 190, .26)):
            sea_y = hz + (38 if hazev > .3 else 92 if hazev > .2 else 150)
            cliff(L, rng, x0, x1, sea_y - th, sea_y, hazev, seed + x0)
        # a nearer promontory of the same coast, its foot hidden behind the meadow
        D = H - hz
        cliff(L, rng, 180, 1180, hz - 35, hz + D * .34, 0.0, seed + 7)
        for i in range(22):                                 # sea stacks
            x = rng.uniform(0, W); y = hz + rng.uniform(45, 170); s = (y - hz) / 170
            w = rng.uniform(26, 80) * (.5 + s); h = w * rng.uniform(.7, 1.5)
            if any(x0 - 110 < x < x1 + 110 for x0, x1 in ((180, 1180), (1350, 2300), (2800, 4500), (4950, 5720))): continue   # stacks stand in open water only
            L.fill(path([(x - w * .5, y), (x - w * .28, y - h * .8), (x - w * .02, y - h), (x + w * .25, y - h * .7), (x + w * .55, y)]), '#8f8890')
            L.fill(path([(x - w * .5, y), (x - w * .28, y - h * .8), (x - w * .02, y - h), (x - w * .12, y)]), '#bcae99')
            bar(L, rng, x, y + 2, w * 2.2, 5, '#e6f3f1')
    else:
        lo = name == 'track'
        a = ridge(L, rng, hz + 4, peaks(rng, 9, (130 * u, 250 * u), (460, 820)), seed + 1, '#9dbdd6', '#86a8c8', '#c3dbe2', 11)
        ridge(L, rng, hz + 8, peaks(rng, 8, (60 * u, 165 * u), (480, 900)), seed + 5, '#89b0ab', '#7399a0', '#b4d1cc', 9)
        yf, sil = ridge(L, rng, hz + 16, peaks(rng, 7, (30 * u, (105 if not lo else 80) * u), (560, 950)), seed + 9, '#8fae6c', '#6f9163', '#aec79e', 6)
        for i in range(46):                                 # fields and shrub banks on the near hills
            x = rng.uniform(0, W); y = float(yf(x)) + rng.uniform(18, 70)
            if y > hz - 4: continue
            L.fill(path(blob(rng, x, y, rng.uniform(45, 170), rng.uniform(4, 11), .3, 40, 5)), rng.choice(('#a3bd78', '#7a9b66', '#b4c587')), clip=sil)
    return L

SPEC = {'meadow': (2160, .58, 11), 'coast': (2160, .58, 23), 'low': (2400, .80, 37),
        'close': (2160, .62, 41), 'track': (2160, .45, 53)}

def png(path_, rgba):
    # bleed edge colour into clear pixels so straight-alpha resizing leaves no dark fringe
    rgb = rgba[..., :3].copy(); clear = rgba[..., 3] == 0
    for _ in range(3):
        grown = cv2.dilate(rgb, np.ones((3, 3), np.uint8))
        empty = clear & (rgb.max(2) == 0); rgb[empty] = grown[empty]
    rgba[..., :3] = rgb
    cv2.imwrite(path_, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 3])

def run(name):
    H, f, seed = SPEC[name]; hz = int(round(H * f))
    out = lambda s: os.path.join(TEX, f'h_{name}_{s}')
    cv2.imwrite(out('sky.jpg'), sky(name, H, hz, seed)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    png(out('far.png'), far_layer(name, hz, H, seed).rgba())
    png(out('near.png'), near_layer(name, hz, H, seed)[0].rgba())
    png(out('front.png'), front_layer(name, hz, H, seed).rgba())
    j = os.path.join(TEX, 'h_plates.json')
    d = json.load(open(j)) if os.path.exists(j) else {}
    d[name] = {'horizon': round(hz / H, 5), 'size': [W, H]}
    json.dump(d, open(j, 'w'), indent=1)

if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or SPEC:
        t = time.time(); run(n); print(n, round(time.time() - t, 1), 's', flush=True)
