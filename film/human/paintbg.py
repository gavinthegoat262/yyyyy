"""Coastal headland backgrounds in flat cel style: two tones a form, one hard shadow shape, sparse clean line.
usage: python paintbg.py [name ...]   -> ../tex/h_<name>_{sky.jpg,far.png,near.png,front.png} + h_plates.json"""
import os, sys, json, math, random
import numpy as np, cv2, skia
cv2.setNumThreads(1)
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
W = 5760
INK = '#222c34'
SPEC = {'meadow': (2160, .58), 'coast': (2160, .58), 'cove': (2160, .58), 'bluff': (2160, .58), 'low': (2400, .80), 'close': (2160, .62), 'track': (2160, .45)}
STRIP = {'meadow': .12, 'coast': .215, 'cove': .30, 'bluff': .215, 'low': .17, 'close': .12, 'track': .085}   # visible sea, share of ground height
RISE = {'meadow': 500, 'coast': 500, 'cove': 620, 'bluff': 980, 'low': 800, 'close': 400, 'track': 270}       # tall headland above the horizon

def grade(r, g, b):
    """bright, airy, slightly greyed paint: the scenery stays light and quiet, the inked fighters carry the colour"""
    l = .3 * r + .59 * g + .11 * b; green = g > r and g > b and l < .8; k = .40 if green else .30; warm = .05 * l if green else 0
    return tuple(max(0, min(1, 1 - (1 - (c * (1 - k) + l * k) - w) * .84)) for c, w in ((r, warm * 1.6), (g, 0), (b, 0)))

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
        """a brush stroke, thicker in the middle; scenery carries no ink outlines, only a faint darker edge"""
        faint = color == INK or str(color) in FAINT
        if faint: w *= .7 if clip is not None else .5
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
        s.fill(path(lf + rt[::-1]), '#4a4658' if faint else color, (.62 if clip is not None else .22) if faint else 1.0, clip=clip)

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
def lumpy(rng, w, h, blobs, warp, flat=None):
    """irregular cloud outline: hand-placed blobs, torn by two scales of displacement, holes filled
    blobs: (u, v, r) with u across the width, v up from the base (in h), r in h"""
    pad = int(.35 * h) + 8; gw, gh = int(w) + 2 * pad, int(h * 1.5) + 2 * pad
    m = np.zeros((gh, gw), np.uint8); base = gh - pad - int(h * .12)
    for u, v, r in blobs:
        cv2.ellipse(m, (int(pad + u * w), int(base - v * h)), (max(2, int(r * h * rng.uniform(1.0, 1.45))), max(2, int(r * h * rng.uniform(.8, 1.0)))), rng.uniform(-18, 18), 0, 360, 255, -1)
    gen = np.random.default_rng(rng.randrange(1 << 30))
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    for cell, amp in ((h * .34, h * warp), (h * .12, h * warp * .45)):
        nz = [cv2.resize(gen.random((int(gh / cell) + 3, int(gw / cell) + 3)).astype(np.float32) * 2 - 1, (gw, gh), interpolation=cv2.INTER_CUBIC) for _ in range(2)]
        m = cv2.remap(m, xx + nz[0] * amp, yy + nz[1] * amp, cv2.INTER_LINEAR)
        xx, yy = np.mgrid[0:gh, 0:gw].astype(np.float32)[::-1]
    m = (m > 127).astype(np.uint8) * 255
    if flat is not None:                                     # torn, nearly level underside
        xs = np.arange(gw); edge = base - flat * h + h * .035 * np.sin(xs / (h * .19) + rng.uniform(0, 6)) + h * .02 * np.sin(xs / (h * .07))
        m[np.arange(gh)[:, None] > edge[None, :]] = 0
    return m, pad, base

def outline(m, x0, y0, least):
    """filled outer contours of a mask as one path: no pinholes by construction"""
    out = skia.Path()
    for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
        if cv2.contourArea(c) < least: continue
        c = cv2.approxPolyDP(c, 1.6, True)[:, 0]
        if len(c) > 2: out.addPoly([skia.Point(float(x0 + x), float(y0 + y)) for x, y in c], True)
    return out

def cloud(L, rng, cx, base_y, w, h, white, shade, blobs, warp=.13, flat=0.0):
    m, pad, base = lumpy(rng, w, h, blobs, warp, flat)
    x0, y0 = cx - w / 2 - pad, base_y - base
    L.fill(outline(m, x0, y0, (h * .07) ** 2), shade)
    shift = lambda a, dx, dy: cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (a.shape[1], a.shape[0]), flags=cv2.INTER_NEAREST)
    low, _, _ = lumpy(rng, w, h, [(u - .02, v + .10, r * .86) for u, v, r in blobs], warp * .9, .2)
    lit = m & shift(m, -int(h * .05), -int(h * .13)) & shift(low, 0, 0) if low.shape == m.shape else m & shift(m, -int(h * .05), -int(h * .13))
    lit = cv2.morphologyEx(lit, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(h * .05) | 1,) * 2)) & m
    L.fill(outline(lit, x0, y0, (h * .11) ** 2), white)

def streaks(L, rng, cx, base, w, h, white, shade):
    """thin flat bars with blunt, stepped ends"""
    for a, b, v, t in ((.0, .66, .52, .15), (.3, 1.0, .24, .17), (.52, .9, .8, .09), (.08, .36, .08, .07)):
        x0 = cx - w / 2 + w * a; x1 = cx - w / 2 + w * b; y = base - h * v; th = h * t; L_ = x1 - x0
        top = [(x0, y), (x0 + L_ * .12, y - th * .55), (x0 + L_ * .3, y - th * .5), (x0 + L_ * .36, y - th), (x0 + L_ * .6, y - th * rng.uniform(.7, 1.0)), (x0 + L_ * .66, y - th * .45), (x0 + L_ * .86, y - th * .4), (x1, y - th * .1)]
        bot = [(x0 + L_ * .8, y + th * .12), (x0 + L_ * .56, y + th * .3), (x0 + L_ * .4, y + th * .08), (x0 + L_ * .16, y + th * .22)]
        sil = path(rough(rng, top + bot, th * .12, 40))
        L.fill(sil, white)
        L.fill(path(rough(rng, [(x0 - 20, y - th * .05), (x0 + L_ * .4, y - th * .3), (x0 + L_ * .7, y - th * .05), (x1 + 20, y - th * .25), (x1 + 20, y + th), (x0 - 20, y + th)], th * .1, 50)), shade, clip=sil)

def cloud_kinds(rng):
    j = lambda b: [(u + rng.uniform(-.015, .015), v + rng.uniform(-.03, .03), r * rng.uniform(.88, 1.12)) for u, v, r in b]
    bank = j([(.10, .12, .13), (.17, .2, .2), (.27, .3, .3), (.36, .24, .22), (.44, .44, .34), (.52, .3, .25), (.6, .27, .22), (.68, .36, .25), (.76, .2, .18), (.84, .17, .12)])
    tower = j([(.06, .1, .07), (.16, .15, .13), (.29, .2, .2), (.44, .22, .24), (.6, .2, .22), (.75, .16, .17), (.87, .12, .1), (.96, .09, .05), (.27, .42, .17), (.41, .5, .21), (.55, .44, .18), (.36, .7, .15), (.47, .76, .13), (.72, .35, .13), (.79, .28, .1)])
    broken = j([(.08, .22, .2), (.15, .32, .24), (.22, .2, .17), (.45, .55, .17), (.52, .66, .2), (.58, .54, .13), (.72, .16, .15), (.8, .2, .2), (.89, .14, .11)])
    return {'bank': (bank, .075, 0.0), 'tower': (tower, .07, 0.0), 'broken': (broken, .08, .02)}

def sky(name, H, hz):
    rng = random.Random({'meadow': 3, 'coast': 8, 'cove': 4, 'bluff': 17, 'low': 5, 'close': 13, 'track': 21}[name])
    y = np.arange(H, dtype=np.float32)
    stops = [(0, '#74bfe3'), (.42, '#93d0ea'), (.72, '#b7e1f0'), (.9, '#d4eef3'), (1.0, '#e9f6f3')]
    ys = np.array([p * hz for p, _ in stops]); cs = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for _, c in stops], np.float32)
    img = np.stack([np.interp(y, ys, cs[:, j]) for j in range(3)], 1).astype(np.float32)[:, None, :].repeat(W, 1)
    L = Layer(H); K = cloud_kinds(rng)
    def add(kind, cx, base, w, h, white='#ffffff', shade='#c3dbe9'):
        if kind == 'streak': return streaks(L, rng, cx, base, w, h, white, shade)
        blobs, warp, flat = K[kind]
        cloud(L, rng, cx, base, w, h, white, shade, blobs, warp, flat)
    k = hz / 1253.0                                         # rows scale with the plate's horizon
    if name == 'track':
        add('bank', 700, hz - 330, 1000, 190); add('streak', 2300, hz - 520, 900, 170); add('broken', 3700, hz - 380, 700, 200); add('streak', 5000, hz - 260, 800, 130)
    else:
        add('bank', 800, hz - 640 * k, 1080, 270)
        add('bank', 2030, hz - 830 * k, 640, 150)
        add('tower', 3080, hz - 300 * k, 860, 460)
        add('streak', 4150, hz - 700 * k, 960, 190)
        add('tower', 5180, hz - 640 * k, 560, 280)
        add('bank', 4700, hz - 310 * k, 520, 130, '#cfe6ee', '#a3cbe2')
        add('streak', 1550, hz - 260 * k, 720, 120, '#cfe6ee', '#a3cbe2')
        add('streak', 5600, hz - 1000 * k, 620, 110)
        add('bank', 2650, hz - 150 * k, 460, 100, '#cfe6ee', '#a3cbe2')
    a = L.rgba().astype(np.float32); al = a[..., 3:] / 255
    pm = np.dstack([a[..., :3] * al, al]); wide = np.concatenate([pm[:, -90:], pm, pm[:, :90]], 1)    # painted, soft-edged cloud
    soft = (cv2.GaussianBlur(wide, (0, 0), 1.6) * .82 + cv2.GaussianBlur(wide, (0, 0), 9) * .18)[:, 90:-90]; al = soft[..., 3:]; a = np.dstack([soft[..., :3] / np.maximum(al, 1e-4), al])
    img = img * (1 - al) + a[..., :3] * al
    img += np.random.default_rng(1).random(img.shape[:2], np.float32)[..., None] - .5
    return np.clip(img, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ far: sea, hills, headlands
# Each headland is drawn by hand in (u across, v up from the water) coordinates.
#   sil: outline      shade: faces turned from the light     turf: grass cap and the tongues running down
#   strata: ledges    crevice: solid dark cracks             hole: see-through arch    cave: dark mouth
#   blocks: (u, width, height) fallen stones at the waterline
HEADS = {
 'stepped': dict(
  sil=[(0, 0), (.02, .2), (.1, .24), (.12, .52), (.24, .55), (.26, .8), (.31, .97), (.47, 1.0), (.5, .93), (.58, .95), (.66, .9), (.68, .68), (.8, .64), (.82, .4), (.93, .36), (1.0, 0)],
  shade=[[(.56, 1.1), (.53, .7), (.62, .62), (.57, .4), (.66, .3), (.62, -.1), (1.1, -.1), (1.1, 1.1)], [(.27, .56), (.33, .55), (.36, .3), (.31, -.1), (.24, -.1), (.25, .25)]],
  turf=[[(.24, 1.1), (.25, .74), (.31, .84), (.34, .86), (.355, .6), (.385, .85), (.46, .9), (.52, .82), (.555, .5), (.585, .84), (.66, .8), (.7, 1.1)], [(.08, .55), (.1, .46), (.17, .49), (.19, .3), (.215, .48), (.27, .52), (.27, .62), (.1, .6)], [(.66, .72), (.67, .6), (.74, .6), (.765, .36), (.79, .58), (.84, .54), (.84, .72)], [(.8, .45), (.82, .32), (.93, .29), (.95, .45)]],
  strata=[[(.12, .4), (.2, .42), (.25, .39), (.31, .4)], [(.29, .66), (.36, .68), (.4, .65), (.5, .66), (.55, .62)], [(.4, .38), (.48, .4), (.56, .37)], [(.62, .5), (.7, .47), (.8, .48)], [(.03, .13), (.14, .15), (.2, .12)], [(.68, .2), (.82, .23), (.94, .18)]],
  crevice=[[(.44, .52), (.455, .3), (.437, .2), (.452, -.02), (.49, -.02), (.47, .22), (.478, .34)], [(.715, .62), (.73, .44), (.722, .34), (.745, .45), (.74, .62)]],
  blocks=[(.05, .09, .12), (.13, .05, .07), (.53, .06, .08), (.93, .11, .1), (1.02, .05, .06)]),
 'overhang': dict(
  sil=[(.1, 0), (.17, .22), (.2, .46), (.16, .6), (.02, .7), (0, .82), (.07, .9), (.22, .88), (.3, 1.0), (.52, .96), (.6, .84), (.64, .9), (.73, .86), (.78, .62), (.86, .5), (.9, .22), (1.0, 0)],
  shade=[[(.02, .71), (.17, .6), (.22, .47), (.18, .2), (.1, -.1), (.3, -.1), (.34, .3), (.3, .52), (.24, .66)], [(.55, 1.1), (.57, .66), (.66, .56), (.61, .38), (.72, .2), (.7, -.1), (1.1, -.1), (1.1, 1.1)]],
  turf=[[(-.05, 1.1), (-.02, .8), (.06, .78), (.09, .66), (.12, .78), (.24, .76), (.33, .86), (.38, .58), (.41, .84), (.52, .82), (.6, .72), (.64, .78), (.7, .74), (.735, .46), (.76, .68), (.82, .6), (.86, .42), (.95, .6), (.95, 1.1)]],
  strata=[[(.22, .54), (.32, .56), (.38, .52), (.5, .54)], [(.3, .34), (.4, .36), (.46, .33), (.55, .34)], [(.2, .12), (.3, .15), (.42, .12)], [(.62, .46), (.74, .42), (.86, .44)], [(.72, .2), (.84, .22), (.9, .18)]],
  crevice=[[(.47, .72), (.5, .52), (.485, .4), (.515, .2), (.5, -.02), (.545, -.02), (.535, .24), (.51, .4), (.52, .55)], [(.2, .64), (.235, .5), (.25, .62)]],
  blocks=[(.2, .1, .14), (.29, .055, .08), (.36, .04, .05), (.97, .09, .09)]),
 'arch': dict(
  sil=[(0, 0), (.04, .5), (.09, .8), (.22, .96), (.38, .9), (.46, 1.0), (.58, .86), (.66, .62), (.8, .66), (.92, .56), (.95, .3), (1.0, 0)],
  hole=[(.56, -.1), (.59, .2), (.64, .36), (.72, .43), (.8, .38), (.84, .22), (.85, -.1)],
  shade=[[(.46, 1.1), (.42, .62), (.52, .52), (.47, .3), (.54, -.1), (.64, -.1), (.66, .5), (.62, .7), (.66, 1.1)], [(.86, .7), (.84, .4), (.88, -.1), (1.1, -.1), (1.1, .7)]],
  turf=[[(-.05, 1.1), (0, .72), (.12, .68), (.15, .46), (.19, .72), (.3, .74), (.37, .72), (.46, .8), (.56, .68), (.66, .52), (.72, .52), (.745, .4), (.77, .54), (.9, .46), (1.05, .5), (1.05, 1.1)]],
  strata=[[(.05, .42), (.16, .45), (.24, .4), (.36, .42)], [(.08, .2), (.2, .22), (.3, .19)], [(.62, .5), (.72, .54), (.9, .44)]],
  crevice=[[(.3, .6), (.33, .36), (.315, .24), (.35, -.02), (.39, -.02), (.355, .28), (.36, .42)]],
  blocks=[(.02, .08, .14), (.57, .07, .09), (.98, .1, .15)]),
 'slope': dict(
  sil=[(0, 0), (.015, .55), (.05, .86), (.1, 1.0), (.17, .94), (.22, .97), (.28, .76), (.4, .7), (.46, .56), (.62, .46), (.7, .32), (.84, .25), (.9, .14), (1.0, 0)],
  shade=[[(.2, 1.1), (.17, .7), (.26, .55), (.2, .3), (.3, -.1), (.46, -.1), (.4, .34), (.33, .5), (.36, .76), (.3, 1.1)], [(.62, .6), (.58, .3), (.66, -.1), (.76, -.1), (.7, .26)]],
  turf=[[(-.05, 1.1), (0, .72), (.08, .76), (.11, .52), (.14, .78), (.24, .72), (.34, .56), (.42, .54), (.455, .26), (.48, .46), (.6, .3), (.72, .2), (.77, .06), (.8, .17), (.9, .08), (1.05, 0), (1.05, 1.1)]],
  strata=[[(.02, .42), (.1, .44), (.15, .4), (.2, .41)], [(.36, .36), (.45, .38), (.55, .22)], [(.01, .2), (.12, .22), (.18, .18)], [(.7, .14), (.82, .12), (.9, .06)]],
  crevice=[[(.085, .64), (.1, .36), (.088, .22), (.11, -.02), (.135, -.02), (.118, .26), (.122, .4)]],
  blocks=[(.24, .05, .14), (.29, .03, .08), (.52, .04, .08), (1.0, .06, .09)]),
 'bluff': dict(
  sil=[(0, 0), (.04, .16), (.09, .2), (.1, .47), (.07, .56), (.13, .6), (.15, .86), (.2, .95), (.34, .93), (.4, 1.0), (.57, .97), (.6, .9), (.73, .93), (.82, .86), (.85, .63), (.9, .6), (.91, .34), (.97, .28), (1.0, 0)],
  shade=[[(.6, 1.1), (.56, .74), (.66, .66), (.6, .5), (.7, .4), (.66, .2), (.72, -.1), (1.1, -.1), (1.1, 1.1)], [(.1, .5), (.18, .5), (.22, .34), (.17, .2), (.22, -.1), (.1, -.1), (.12, .2)], [(.33, .9), (.37, .7), (.33, .58), (.4, .62), (.42, .9)]],
  turf=[[(.1, 1.1), (.12, .8), (.18, .86), (.22, .83), (.235, .62), (.26, .84), (.38, .87), (.46, .9), (.475, .72), (.5, .9), (.62, .83), (.74, .85), (.79, .78), (.805, .56), (.825, .76), (.9, .72), (.9, 1.1)], [(.02, .62), (.07, .52), (.12, .54), (.135, .4), (.15, .55), (.15, .64)]],
  strata=[[(.14, .68), (.25, .7), (.3, .66), (.44, .68), (.55, .65)], [(.1, .42), (.2, .45), (.28, .42), (.4, .43)], [(.36, .25), (.48, .28), (.54, .24), (.66, .26)], [(.03, .12), (.14, .14), (.24, .1), (.34, .12)], [(.66, .52), (.76, .55), (.9, .5)], [(.74, .22), (.86, .25), (.96, .2)]],
  crevice=[[(.47, .66), (.505, .46), (.488, .34), (.52, .14), (.505, -.02), (.56, -.02), (.55, .18), (.518, .36), (.528, .5)], [(.27, .42), (.285, .24), (.272, .14), (.295, -.02), (.32, -.02), (.3, .18), (.306, .3)], [(.8, .48), (.815, .3), (.84, .34), (.83, .5)]],
  cave=[[(.37, -.02), (.385, .09), (.41, .13), (.435, .08), (.445, -.02)]],
  blocks=[(.07, .08, .08), (.15, .045, .045), (.62, .07, .06), (.69, .035, .035), (.99, .08, .09)]),
 'cavern': dict(
  sil=[(0, 0), (.03, .34), (.02, .5), (.1, .72), (.24, .8), (.3, 1.0), (.42, .92), (.55, .96), (.72, .78), (.76, .84), (.88, .7), (.93, .4), (1.0, 0)],
  shade=[[(.54, 1.1), (.5, .66), (.6, .56), (.56, .36), (.68, -.1), (1.1, -.1), (1.1, 1.1)]],
  turf=[[(-.05, 1.1), (0, .56), (.1, .6), (.14, .4), (.17, .64), (.28, .74), (.4, .76), (.43, .54), (.46, .74), (.56, .76), (.68, .64), (.8, .62), (.835, .4), (.86, .6), (.95, .56), (1.05, 1.1)]],
  strata=[[(.05, .42), (.15, .45), (.22, .4), (.34, .42)], [(.44, .5), (.54, .52), (.6, .47)], [(.74, .34), (.84, .36), (.93, .3)]],
  crevice=[[(.66, .6), (.69, .4), (.675, .3), (.7, -.02), (.73, -.02), (.71, .32)]],
  cave=[[(.13, -.02), (.15, .2), (.2, .3), (.27, .33), (.32, .22), (.34, -.02)], [(.44, -.02), (.455, .1), (.49, .16), (.525, .09), (.53, -.02)]],
  blocks=[(.08, .08, .09), (.38, .06, .07), (.9, .1, .11)]),
}

def blunt(q):
    """grass runs down in ragged, broad-ended tongues, never in points"""
    out = [q[0]]
    for a, b, c in zip(q, q[1:], q[2:]):
        if b[1] < a[1] - .1 and b[1] < c[1] - .1:
            d = min(a[1], c[1]) - b[1]
            out += [(b[0] - .026, b[1] + d * .6), (b[0] - .012, b[1] + d * .16), (b[0] + .002, b[1]), (b[0] + .01, b[1] + d * .24), (b[0] + .034, b[1] + d * .7)]
        else:
            out.append(b)
    return out + [q[-1]]

FAINT = set()                                               # hazed ink, drawn as softly as the near ink

def headland(L, rng, kind, x0, w, h, water, lit='#bea47e', dark='#56485c', turf='#55922f', turf_d='#2a5a2e', lw=4.6, haze=0.0, flip=False):
    d = HEADS[kind]; f = lambda c: mix(c, '#a8cfe0', haze); FAINT.add(str(f(INK)))
    X = lambda u: x0 + w * (1 - u if flip else u); Y = lambda v: water - h * v
    P = lambda q: [(X(u), Y(v)) for u, v in q]
    def cut(q, amp=.012, step=34):                           # hand-cut polygon
        return path(rough(rng, P(q), h * amp, step))
    top = rough(rng, P(d['sil']), h * .011, 40)
    sil = path(top + [(X(1.0), water + 5), (X(d['sil'][0][0]), water + 5)])
    if 'hole' in d:
        sil = skia.Op(sil, cut(d['hole']), skia.PathOp.kDifference_PathOp)
    L.fill(sil, f(lit))
    shades = skia.Path()
    for q in d['shade']:
        shades = skia.Op(shades, cut(q, .02, 44), skia.PathOp.kUnion_PathOp)
    shades = skia.Op(shades, sil, skia.PathOp.kIntersect_PathOp)
    L.fill(shades, f(dark))
    core = skia.Path(shades); core.offset(w * (-.035 if flip else .035), h * .05)
    L.fill(skia.Op(core, shades, skia.PathOp.kIntersect_PathOp), f(mix(dark, INK, .28)))    # a second, deeper plane gives the rock a turn
    for line in d['strata']:                                 # ledge: a lip, and the shadow hanging under it
        q = P(line); n = len(q) - 1
        under = q + [(x, y + h * (.045 * math.sin(math.pi * (i + .35) / (n + .7)))) for i, (x, y) in list(enumerate(q))[::-1]]
        L.fill(path(under), f(mix(lit, dark, .5)), clip=sil)
        L.fill(skia.Op(path(under), shades, skia.PathOp.kIntersect_PathOp), f(mix(dark, INK, .45)))
        L.line(q, lw * .8, f(INK), clip=sil)
    for q in d.get('crevice', []):
        L.fill(cut(q, .006, 30), f(mix(dark, INK, .62)), clip=sil)
    for q in d['turf']:
        edge = P(blunt(q))
        cap = skia.Op(path(edge), sil, skia.PathOp.kIntersect_PathOp)
        drop = skia.Path(cap); drop.offset(0, h * .035)
        L.fill(skia.Op(drop, sil, skia.PathOp.kIntersect_PathOp), f(mix(dark, INK, .2)))                 # the turf overhangs and throws its own shadow
        L.fill(cap, f(turf)); up = skia.Path(cap); up.offset(0, -h * .04)
        L.fill(skia.Op(cap, up, skia.PathOp.kDifference_PathOp), f(mix(turf, turf_d, .7)))
        for a, b in zip(edge, edge[1:]):
            L.line([a, b], lw * .6, f(INK), False, clip=sil)
    for q in d.get('cave', []):
        mouth = cut(q, .008, 26)
        L.fill(mouth, f('#1d1b2c'))
        L.line(P(q), lw, f(INK), False)
    for _ in range(26):                                      # chipped rock: short broken strokes along the beds
        u = rng.uniform(.04, .92); v = rng.uniform(.06, .86); n = rng.uniform(.03, .09)
        L.line([(x0 + u * w, water - v * h), (x0 + (u + n * .5) * w, water - (v + rng.uniform(-.012, .012)) * h), (x0 + (u + n) * w, water - (v - rng.uniform(.0, .03)) * h)], lw * rng.uniform(.5, .9), f(INK), clip=sil)
        if rng.random() < .45: L.line([(x0 + (u + n * .3) * w, water - v * h), (x0 + (u + n * .4) * w, water - (v - rng.uniform(.05, .12)) * h)], lw * .6, f(INK), clip=sil)
    L.line(top, lw, f(INK), False)
    if 'hole' in d:
        L.line(P(d['hole'])[1:-1], lw, f(INK), False)
    for u, bw, bh in d['blocks']:
        boulder(L, rng, X(u), water + 8, bw * w, bh * h, lw * .8, mix(f(lit), '#8d8274', .35), f(dark))
    ends = sorted((X(d['sil'][0][0]), X(1.0)))
    x = ends[0] - w * .04
    while x < ends[1] + w * .02:                             # broken surf line
        ln = rng.uniform(.06, .2) * w
        L.line([(x, water + 8), (x + ln * .5, water + 13), (x + ln, water + 8)], lw * 2.1, f('#e8f2f2'))
        x += ln + rng.uniform(.03, .09) * w

# (design, left column, width, height as share of RISE, haze, mirrored)
LAYOUT = {
 'coast': (('slope', 3900, 1100, .42, .18, False), ('arch', 3300, 660, .46, .10, False), ('stepped', 2000, 1120, 1.0, 0, False), ('overhang', 5260, 1100, .88, 0, False), ('slope', 640, 640, .34, .12, True)),
 'cove': (('slope', 3650, 800, .45, .28, False), ('stepped', 1000, 560, .46, .28, True), ('arch', 3200, 620, .55, .14, False), ('cavern', 2300, 950, .95, 0, True), ('slope', 4300, 750, .62, .08, True),
          ('cavern', 5000, 1250, 1.0, 0, False), ('overhang', 250, 760, .6, .12, True)),
 'bluff': (('slope', 4050, 800, .2, .24, True), ('arch', 1200, 520, .2, .22, False), ('bluff', 2050, 1150, 1.0, 0, False), ('overhang', 4930, 1180, .9, 0, False)),
}
SMALL = {'meadow': 'coast', 'low': 'coast', 'close': 'coast', 'track': 'coast'}

def far_layer(name, hz, H):
    L = Layer(H); strip = (H - hz) * STRIP[name]
    rng = random.Random(5)
    L.fill(path([(0, hz), (W, hz), (W, H), (0, H)]), '#2f719f')
    L.fill(path([(0, hz), (W, hz), (W, hz + strip * .18), (0, hz + strip * .18)]), '#5d9dbd')
    top2 = [(x, hz + strip * (.62 + .1 * float(PN(61, 13)(x)))) for x in range(0, W + 1, 80)]
    L.fill(path(top2 + [(W, H), (0, H)]), '#1f5782')
    for i in range(22):                                     # sparse long glints
        x = rng.uniform(0, W); y = hz + rng.uniform(.12, 1.0) * strip; w = rng.uniform(90, 300)
        L.line([(x, y), (x + w, y)], 3 + 4 * (y - hz) / strip, '#9cc8da')
    for i in range(16):                                     # longer, lower swells for whatever the gulf shows
        x = rng.uniform(0, W); y = hz + strip * rng.uniform(1.0, 2.1); w = rng.uniform(160, 420)
        L.line([(x, y), (x + w * .5, y - 5), (x + w, y)], rng.uniform(7, 11), '#3f86ad')
    k = min(RISE[name], 560) / 500
    hills = [(560, 0), (700, 58), (860, 76), (1010, 56), (1150, 112), (1330, 92), (1480, 60), (1700, 34), (1900, 0)]
    sil = path([(x, hz - h * k) for x, h in hills])
    L.fill(sil, '#6690bd')
    L.fill(path([(1150, hz - 112 * k), (1330, hz - 92 * k), (1700, hz - 34 * k), (1900, hz), (1330, hz), (1240, hz - 60 * k)]), '#53799f', clip=sil)
    for i, (kind, x0, w, hk, haze, flip) in enumerate(LAYOUT[SMALL.get(name, name)]):
        water = hz + strip * (.34 if haze >= .1 else .78)
        headland(L, random.Random(40 + i), kind, x0, w, RISE[name] * hk, water, lw=4.6 - 8 * haze if haze < .2 else 3.0, haze=haze, flip=flip)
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

GULF = (2250, 3190, 3290)                                  # the turf falls away here and a rock face climbs back up

def gulf(x):
    a, b, c = GULF
    u = np.clip((x - a) / (b - a), 0, 1); down = u * u * (3 - 2 * u)
    return np.where(x < b, down, np.clip((c - x) / (c - b), 0, 1))

def coast_edge(name, hz, H):
    d = (H - hz) * STRIP[name]; amp = {'coast': 1.0, 'meadow': .6, 'cove': .5, 'bluff': .8, 'low': .5, 'close': .45, 'track': .25}[name]
    a, b = PN(21, 9), PN(22, 23); floor = hz + (H - hz) * .37
    bay = .42 if name == 'cove' else 0
    def edge(x):
        x = np.asarray(x, float) % W
        y = hz + d * (1 + amp * (.42 * a(x) + .12 * b(x)) + bay * np.cos(x / W * 4 * math.pi))
        if name in ('coast', 'meadow', 'cove'):
            y = y + gulf(x) * np.maximum(0, floor - y)
        return y
    return edge

def lozenge(rng, x, y, rx, ry):
    pts = [(x - rx, y), (x - rx * .55, y - ry * rng.uniform(.6, 1.1)), (x + rx * .1, y - ry * rng.uniform(.4, .8)), (x + rx * .55, y - ry * rng.uniform(.7, 1.1)),
           (x + rx, y), (x + rx * .45, y + ry * rng.uniform(.6, 1.0)), (x - rx * .15, y + ry * rng.uniform(.3, .7)), (x - rx * .6, y + ry * rng.uniform(.6, 1.0))]
    return smooth(pts)

def near_layer(name, hz, H):
    rng = random.Random({'meadow': 11, 'coast': 23, 'cove': 29, 'bluff': 31, 'low': 37, 'close': 41, 'track': 53}[name])
    L = Layer(H); D = H - hz; edge = coast_edge(name, hz, H)
    xs = np.unique(np.r_[np.arange(0, W + 1, 40.0), GULF, np.arange(GULF[1], GULF[2], 14.0)])
    lip = [(x, float(edge(x))) for x in xs]
    ground = path(lip + [(W, H), (0, H)])
    # a short earth face below the turf, one shadow tone, one clean edge; taller where the gulf cuts in
    n2 = PN(77, 41); cut = name in ('coast', 'meadow', 'cove')
    tall = lambda x: 92 * float(np.clip((x - (GULF[1] - 420)) / 380, 0, 1) * np.clip((GULF[2] + 60 - x) / 120, 0, 1)) if cut else 0
    face = [(x, y + 24 + 13 * float(n2(x)) + tall(x)) for x, y in lip]
    L.fill(path(face + [(W, H), (0, H)]), '#7d6a5c')
    L.fill(path(lip + face[::-1]), '#8a7765')
    under = path(lip + face[::-1])
    for i in range(14):
        x = rng.uniform(0, W); w = rng.uniform(120, 340)
        L.fill(path([(x, 0), (x + w, 0), (x + w * .75, H), (x + w * .1, H)]), '#4c4254', clip=under)
    turf = path(face + [(W, H), (0, H)])
    L.fill(turf, '#549633')
    L.fill(path(lip + [(x, y + 11 + 8 * float(n2(x * 2))) for x, y in lip[::-1]]), '#70ab3c')
    L.line(lip, 4.2, INK, False)
    if cut:
        a, b, c = GULF
        for k, x in enumerate((b - 250, b - 60, b + 45)):     # strata and clefts in the tall part
            y = float(edge(x))
            L.line([(x - 40, y + 52), (x, y + 47), (x + 26, y + 62), (x + 84, y + 50 - 40 * (k == 2))], 4, INK, clip=under)
            L.fill(path([(x + 40, y - 40), (x + 62, y - 40), (x + 50, y + 70), (x + 56, y + 200), (x + 46, y + 74)]), '#242033', clip=under)
        L.line(face[:], 3.6, INK, False, clip=path([(a, 0), (c + 40, 0), (c + 40, H), (a, H)]))
    top = hz + D * STRIP[name] * 1.45
    D2 = H - top
    if name == 'track':
        for i in range(46):                                 # long broad bands survive sideways blur
            u = rng.random(); y = top + u * D2
            L.fill(lozenge(rng, rng.uniform(0, W), y, rng.uniform(600, 1400), 14 + 62 * u), '#68a838' if i % 2 else '#3f7a2d', clip=turf)
    else:
        # hummocks that double in size toward the viewer
        for k, (dy, rx, ry, step) in enumerate(((10, 110, 20, 520), (58, 190, 40, 820), (128, 320, 74, 1300), (235, 540, 128, 1900), (390, 860, 190, 2880))):
            n = int(round(W / step))
            for i in range(n):
                gx = (i + .25 + .5 * rng.random() + .37 * k) * W / n % W
                y = top + dy * (D / 907) ** .5 + rng.uniform(-8, 8); w = rx * rng.uniform(.75, 1.25); h = ry * rng.uniform(.75, 1.2) * (.6 if name == 'close' else 1)
                crest = [(gx - w, y + h * .1), (gx - w * .66, y - h * .5), (gx - w * .22, y - h), (gx + w * .12, y - h * .86), (gx + w * .5, y - h * .5), (gx + w, y + h * .12)]
                mound = smooth(crest + [(gx + w * .5, y + h * .4), (gx - w * .5, y + h * .36)])
                L.fill(mound, '#5fa038', clip=turf)
                both = skia.Op(mound, turf, skia.PathOp.kIntersect_PathOp)
                L.fill(path([(gx + w * .02, y - h * 1.5), (gx + w * 1.3, y - h), (gx + w * 1.3, y + h), (gx + w * .05, y + h), (gx + w * .42, y + h * .05), (gx + w * .06, y - h * .55)]), '#4a8a35', clip=both)
                L.line(crest[1:-1], 2.4 + k * 1.1, INK, clip=turf)
    # drawn grass: small strokes in drifts, shrinking with distance
    if name != 'track':
        d1, d2 = PN(91, 17), PN(92, 53)
        for i in range(2600):
            u = rng.random() ** 1.35; x = rng.uniform(0, W); y = top - 12 + D2 * u
            if float(d1(x + 900 * u)) + .5 * float(d2(x)) < .05: continue
            s_ = 5 + 34 * u; q = skia.Path()
            for j in range(3):
                bx = x + (j - 1) * s_ * .5; tx = bx + (j - 1) * s_ * .35 + s_ * .15; q.moveTo(bx - s_ * .09, y); q.lineTo(tx, y - s_ * (1 if j == 1 else .72)); q.lineTo(bx + s_ * .09, y); q.close()
            L.fill(q, ('#3f7a31', '#79b34a', '#356a2c')[i % 3], .8, clip=turf)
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
    L.fill(sh, '#3d7a34', clip=turf)
    for i in range(900):                                     # the edge of the shade breaks up into grass
        x = rng.uniform(0, W); y = float(np.interp(x, [q[0] for q in shade], [q[1] for q in shade])); s_ = rng.uniform(10, 24)
        L.fill(path([(x - s_ * .3, y + 6), (x + s_ * .1, y - s_), (x + s_ * .3, y + 6)]), '#3d7a34', clip=turf)
    for i in range(1500):
        u = rng.random(); x = rng.uniform(0, W); y = float(np.interp(x, [q[0] for q in shade], [q[1] for q in shade])) + 20 + (H - top) * .5 * u; s_ = 14 + 34 * u
        if float(a(x + 700 * u)) < 0: continue
        for j in (-1, 0, 1): L.fill(path([(x + j * s_ * .5 - s_ * .1, y), (x + j * s_ * .85 + s_ * .12, y - s_ * (1 if j == 0 else .7)), (x + j * s_ * .5 + s_ * .1, y)]), ('#2f6a2c', '#569a40')[i % 2], clip=turf)
    if name != 'close':
        k = (D / 907) ** .5
        for gx, dy, w in ((760, 70, 330), (1900, 190, 520), (3720, 40, 250), (5000, 130, 430)):
            if name == 'coast' and gx == 1900: continue
            y = top + dy * k
            L.fill(path([(gx - w * .46, y + 4), (gx - w * .2, y - w * .05), (gx + w * .8, y - w * .02), (gx + w * 1.12, y + w * .07), (gx + w * .84, y + w * .14), (gx - w * .2, y + w * .11)]), '#1f4524', clip=turf)
            for dx, ddy, ww, hh in ((-.28, -6, .5, .3), (.12, 2, .7, .52), (.52, 12, .32, .18)):
                boulder(L, rng, gx + dx * w, y + ddy, ww * w, hh * w, 3.4 + w * .006)
            blades(L, rng, gx - w * .46, y + w * .07, w * .2, 6, '#285a27', 1.0)
    for i in range({'close': 8, 'track': 14}.get(name, 34)):     # sparse drawn grass, big enough to read
        u = rng.uniform(.06, 1.0); y = top + D2 * u; x = (i + rng.uniform(.1, .9)) * W / {'close': 8, 'track': 14}.get(name, 34)
        blades(L, rng, x, y, 30 + 115 * u, rng.randint(5, 8), '#234d27' if u > .55 else '#33712a', .95)
    return L

# ------------------------------------------------------------------ front: framing rocks and banks
# (centre column, width, top row, mirrored): columns that the shots see at their side edges
CLUSTERS = {'close': ((1840, 660, 1240, False), (4000, 840, 1120, False)),
            'low': ((720, 860, 1340, False), (3780, 700, 1500, False))}
COAST = ((270, 860, 1130, False), (5110, 840, 1140, False))

OUT_A = ([(-.5, -.05), (-.52, .42), (-.44, .56), (-.31, .57), (-.29, .8), (-.2, .93), (-.02, .95), (.05, 1.0), (.2, .98), (.25, .84), (.36, .8), (.38, .6), (.48, .54), (.47, .32), (.57, .22), (.6, -.05)],
         ([(.08, 1.2), (.03, .76), (.16, .66), (.09, .45), (.24, .3), (.2, -.1), (.8, -.1), (.8, 1.2)], [(-.3, .56), (-.2, .55), (-.14, .34), (-.21, .18), (-.16, -.1), (-.34, -.1), (-.3, .26)]),
         ([(-.5, .4), (-.36, .43), (-.29, .38), (-.12, .4)], [(-.28, .72), (-.14, .7), (-.08, .73), (.04, .7)], [(.1, .5), (.24, .53), (.38, .48), (.48, .5)], [(-.44, .16), (-.3, .19), (-.22, .15)], [(.22, .2), (.36, .24), (.56, .18)]),
         ([(-.06, .68), (-.035, .46), (-.052, .34), (-.02, .1), (-.04, -.02), (.03, -.02), (.01, .14), (-.016, .34), (.0, .5)], [(.3, .72), (.33, .56), (.315, .46), (.355, .58), (.35, .72)]),
         [(-.34, 1.2), (-.3, .72), (-.22, .78), (-.2, .62), (-.17, .59), (-.13, .63), (-.11, .83), (-.02, .85), (.03, .9), (.1, .86), (.11, .66), (.15, .63), (.18, .68), (.19, .84), (.27, .7), (.34, .72), (.42, .5), (.4, 1.2)])
# a leaning slab resting against a split block
OUT_B = ([(-.56, -.05), (-.5, .2), (-.38, .3), (-.3, .66), (-.18, .7), (.12, 1.0), (.3, .97), (.34, .74), (.27, .66), (.3, .58), (.46, .62), (.56, .46), (.52, .2), (.6, -.05)],
         ([(.3, 1.2), (.2, .84), (.05, .62), (.1, .4), (-.02, .2), (.04, -.1), (.8, -.1), (.8, 1.2)], [(-.34, .42), (-.24, .5), (-.2, .3), (-.28, -.1), (-.4, -.1), (-.34, .2)]),
         ([(-.28, .46), (-.12, .58), (.0, .66), (.14, .8)], [(-.2, .24), (-.04, .34), (.1, .4), (.2, .5)], [(.3, .4), (.42, .42), (.56, .36)], [(-.5, .14), (-.36, .17), (-.2, .1)]),
         ([(.25, .66), (.22, .56), (.245, .42), (.215, .22), (.23, -.02), (.29, -.02), (.262, .2), (.29, .42), (.27, .55)],),
         [(-.05, 1.3), (.0, .82), (.08, .86), (.1, .7), (.14, .68), (.17, .74), (.18, .9), (.26, .86), (.29, .76), (.33, .8), (.36, 1.3)])

def outcrop(L, rng, cx, w, top, H, flip, design):
    """a weathered stack of blocks with a broad crown, turf hanging over it, cut off by the bottom edge"""
    h = H - top; m = -1 if flip else 1
    X = lambda u: cx + m * u * w; Y = lambda v: H - h * v
    P = lambda q: [(X(u), Y(v)) for u, v in q]
    outline_, shades_, ledges, cracks, grass = design
    out = P(outline_)
    edge = rough(rng, out, 9, 70)
    sil = path(edge)
    L.fill(sil, '#93887a')
    sh = skia.Path()
    for q in shades_:
        sh = skia.Op(sh, path(rough(rng, P(q), 10, 60)), skia.PathOp.kUnion_PathOp)
    sh = skia.Op(sh, sil, skia.PathOp.kIntersect_PathOp)
    L.fill(sh, '#463d58')
    for q in ledges:
        pts = P(q)
        L.fill(path(pts + [(x, y + h * (.012 + .032 * math.sin(math.pi * (i + .5) / len(pts)))) for i, (x, y) in list(enumerate(pts))[::-1]]), '#5d5266', clip=sil)
        L.line(pts, 6.5, INK, clip=sil)
    for q in cracks:
        L.fill(path(rough(rng, P(q), 4, 40)), '#242033', clip=sil)
    turf = path(rough(rng, P(grass), 6, 36))
    cap = skia.Op(turf, sil, skia.PathOp.kIntersect_PathOp)
    L.fill(cap, '#4c8a2e'); L.fill(sh, '#27502b', clip=cap)
    L.line(edge, 8.5, INK, False)
    for dx, bw, bh in ((-.56, .22, .2), (.62, .26, .24), (.02, .2, .1)):
        boulder(L, rng, X(dx), H + 14, bw * w, bh * h, 7, '#857a6e', '#3c3650')
    for k, u in enumerate((-.5, -.2, .14, .48)):
        blades(L, rng, X(u), H + 14, h * rng.uniform(.16, .28), 9, '#173a24' if k % 2 else '#224e27', 1.0)

def front_layer(name, hz, H):
    rng = random.Random(9); L = Layer(H)
    for i, (cx, w, top, flip) in enumerate(CLUSTERS.get(name, COAST)):
        outcrop(L, rng, cx, w, top, H, flip, OUT_B if i else OUT_A)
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

def brush(a, hz, H, seed, haze):
    """dry-brush unevenness and air: long soft strokes in the paint, everything paler near the horizon"""
    g = np.random.default_rng(seed); t = np.zeros((H, W), np.float32)
    for cx, cy, k in ((230, 46, .030), (70, 16, .022), (26, 7, .014)):
        n = g.random((H // cy + 3, W // cx)).astype(np.float32) * 2 - 1; n = np.concatenate([n[:, -2:], n, n[:, :2]], 1)
        big = cv2.resize(n, (int(n.shape[1] * W / (n.shape[1] - 4)), H), interpolation=cv2.INTER_CUBIC); o = (big.shape[1] - W) // 2; t += big[:, o:o + W] * k
    rgb = a[..., :3].astype(np.float32) * (1 + 1.5 * t[..., None]) * (.62 if seed == 3 else 1)
    if haze:
        y = np.arange(H, dtype=np.float32); w = haze * np.exp(-np.maximum(0, y - hz) / ((H - hz) * .33))[:, None, None]
        rgb = rgb * (1 - w) + np.array([214, 238, 240], np.float32) * w
    a[..., :3] = np.clip(rgb, 0, 255); return a

def run(name):
    H, f = SPEC[name]; hz = int(round(H * f))
    out = lambda s: os.path.join(TEX, f'h_{name}_{s}')
    put(out('sky.jpg'), sky(name, H, hz)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    png(out('far.png'), brush(far_layer(name, hz, H).rgba(), hz, H, 1, .05))
    png(out('near.png'), brush(near_layer(name, hz, H).rgba(), hz, H, 2, .12))
    png(out('front.png'), brush(front_layer(name, hz, H).rgba(), hz, H, 3, 0))
    j = os.path.join(TEX, 'h_plates.json')
    d = json.load(open(j)) if os.path.exists(j) else {}
    d[name] = {'horizon': round(hz / H, 5), 'size': [W, H]}
    with open(j + '.tmp', 'w') as fh: json.dump(d, fh, indent=1)
    os.replace(j + '.tmp', j)

if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or SPEC:
        t = time.time(); run(n); print(n, round(time.time() - t, 1), 's', flush=True)
