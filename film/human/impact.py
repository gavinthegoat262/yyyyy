"""Flat cartoon fight effects: hard-edged shapes, two or three tones, no glow, no gore.

pen   : anything with a skia canvas in .c (fight.Pen).  x, y, size in pixels of that canvas.
age   : frames since the event (int).  Past the effect's life nothing is drawn.
ang   : screen degrees, x right / y down: 0 = rightward, 90 = downward, -90 = up.
dash  : takes and returns a float image (H, W, 3) in 0..255, BGR like the rest of the film.

    hit(pen, x, y, size, age, seed, ang)     ages 0..6   contact flash; size ~ 0.8 x the victim's head height
    dust(pen, x, y, size, age, seed)         ages 0..13  y is the ground line, size ~ half the cloud's width
    shock(pen, x, y, size, age, seed)        ages 0..5   finisher only; size = final ring radius
    debris(pen, x, y, size, age, seed, ang)  ages 0..15  clods and grass thrown along ang
    img = dash(img, amount, ang, seed)       amount 0..1; vary seed every frame; draw BEFORE characters
"""
import math, random
import numpy as np, cv2, skia

LIFE = {'hit': 7, 'dust': 14, 'shock': 6, 'debris': 16}
WHITE, CREAM, AMBER, INK = (255, 255, 250), (255, 236, 170), (232, 150, 62), (62, 40, 46)
DUST = ((136, 125, 112), (188, 176, 156), (227, 219, 200))
EARTH = ((66, 50, 40), (112, 88, 66), (162, 136, 104))
GRASS = ((54, 82, 48), (86, 118, 60), (140, 162, 86))

def _rng(seed, k=0):
    return random.Random(seed * 7919 + k * 104729 + 17)

def _poly(pen, pts, col, al=1.0, rim=None, rw=0.0):
    p = skia.Path()
    p.addPoly([skia.Point(float(a), float(b)) for a, b in pts], True)
    if rim:
        pen.c.drawPath(p, skia.Paint(Color=skia.Color(*rim, int(255 * al)), AntiAlias=True,
                                     Style=skia.Paint.kStroke_Style, StrokeWidth=float(rw * 2), StrokeJoin=skia.Paint.kMiter_Join))
    pen.c.drawPath(p, skia.Paint(Color=skia.Color(*col, int(255 * al)), AntiAlias=True))

def _sliver(x, y, a, r0, r1, w, belly=.3, bend=0.0):
    """needle from radius r0 to r1 along angle a; widest at `belly` of its length"""
    ca, sa = math.cos(a), math.sin(a)
    m = r0 + (r1 - r0) * belly
    P = lambda r, v: (x + ca * r - sa * v, y + sa * r + ca * v)
    return [P(r0, 0), P(m, w + bend), P(r1, bend * 2.2), P(m, -w + bend)]

def _lens(x, y, a, ln, w, bow, n=10):
    """crescent blade centred on (x, y), its long axis along a, bowed by `bow`"""
    ca, sa = math.cos(a), math.sin(a)
    out, back = [], []
    for i in range(n + 1):
        u = i / n * 2 - 1
        e = 1 - abs(u) ** 1.35
        s, v = u * ln / 2, bow * (1 - u * u)
        out.append((s, v + w * e / 2)); back.append((s, v - w * e / 2))
    return [(x + ca * s - sa * v, y + sa * s + ca * v) for s, v in out + back[::-1]]

# ------------------------------------------------------------------ contact
def hit(pen, x, y, size, age, seed, ang):
    """Directional contact burst. Thrown off sideways and back from the contact, so the face beyond stays clear."""
    if not 0 <= age < LIFE['hit']:
        return
    r = _rng(seed, age); base = _rng(seed)
    a = math.radians(ang); s = float(size); lw = max(1.5, s * .014)
    fx, fy = math.cos(a), math.sin(a)
    side = 1 if base.random() < .5 else -1
    if age == 0:                                   # compact hard core: a blade across the blow
        t = a + math.pi / 2 + r.uniform(-.12, .12)
        star = []                                  # lopsided core, long across the blow
        for k, (da, rr) in enumerate(((0, .50), (.5, .13), (1.05, .25), (1.45, .09), (math.pi / 2, .18), (2.1, .09), (2.55, .30), (2.9, .14),
                                      (math.pi, .62), (3.6, .15), (4.15, .36), (4.45, .11), (4.75, .22), (5.2, .10), (5.75, .27))):
            aa = t + da * side; q = rr * s * r.uniform(.85, 1.15)
            star.append((x + math.cos(aa) * q, y + math.sin(aa) * q))
        _poly(pen, star, AMBER, rim=INK, rw=lw)
        _poly(pen, [(x + (px - x) * .72 - fx * s * .02, y + (py - y) * .72 - fy * s * .02) for px, py in star], CREAM)
        _poly(pen, [(x + (px - x) * .46 - fx * s * .04, y + (py - y) * .46 - fy * s * .04) for px, py in star], WHITE)
        return
    k = age
    if k == 1:                                       # what is left of the core, still on the contact point
        t = a + math.pi / 2
        core = [(x + math.cos(t + i * math.pi / 4) * s * q * r.uniform(.85, 1.15), y + math.sin(t + i * math.pi / 4) * s * q * r.uniform(.85, 1.15))
                for i, q in enumerate((.36, .09, .17, .08, .30, .09, .15, .08))]
        _poly(pen, core, AMBER, rim=INK, rw=lw * .7)
        _poly(pen, [(x + (px - x) * .6, y + (py - y) * .6) for px, py in core], WHITE)
    # two torn wedges swept forward in a V: they point the way the blow went and pass either side of the face
    for sg, scale in ((side, 1.0), (-side, .72)):
        t = a + sg * (.98 + .04 * k) + r.uniform(-.05, .05)
        ca, sa = math.cos(t), math.sin(t)
        r0 = s * (0, .08, .26, .55, .82, 1.04, 1.22)[k]
        r1 = s * (0, 1.0, 1.28, 1.45, 1.54, 1.60, 1.64)[k] * scale
        w = s * (0, .23, .19, .125, .08, .048, .026)[k] * scale
        r0 = min(r0, r1 * .88)
        def W_(u, v):
            q = r0 + (r1 - r0) * u
            return (x + ca * q - sa * v, y + sa * q + ca * v)
        def wedge(wk, u0, u1):
            outer = [(u0, 0)]; inner = []
            teeth = ((.20, .55), (.30, .32), (.46, 1.0), (.54, .56), (.68, .86), (.74, .40))
            for u, h in teeth:                       # ragged on the far-from-face edge
                outer.append((u0 + (u1 - u0) * u, sg * w * wk * h * r.uniform(.8, 1.25)))
            for u, h in ((.62, .16), (.34, .30), (.16, .22)):
                inner.append((u0 + (u1 - u0) * u, -sg * w * wk * h))
            return [W_(u, v) for u, v in outer + [(u1, 0)] + inner]
        if k <= 3:
            _poly(pen, wedge(1.0, 0, 1), AMBER, rim=INK, rw=lw * (.8 if k < 3 else .5))
            _poly(pen, wedge(.62, .02, .88), CREAM)
            _poly(pen, wedge(.34, .03, .72), WHITE)
        else:                                        # tears into pieces
            _poly(pen, wedge(1.0, 0, .48), CREAM, rim=AMBER, rw=lw * .5)
            _poly(pen, wedge(.8, .62, 1.0), WHITE, rim=AMBER, rw=lw * .5)
    reach = s * (0, .66, .88, 1.04, 1.16, 1.24, 1.3)[k]
    if k <= 4:                                       # short kick back toward the attacker
        for i in range(5):
            aa = a + math.pi + (i - 2) * .44 + base.uniform(-.14, .14)
            r1 = reach * base.uniform(.45, .85); r0 = min(s * .2 * k, r1 * .84)
            _poly(pen, _sliver(x, y, aa, r0, r1, s * .06 * (1 - k / 5.5) * base.uniform(.7, 1.2), .55), WHITE if i % 2 else CREAM, rim=INK if k < 3 else AMBER, rw=lw * .5)
    for i in range(6):                               # hair lines driven on through, thin so nothing is hidden
        aa = a + (i - 2.5) * .17 + base.uniform(-.06, .06)
        r0 = s * (.5 + .22 * k) * base.uniform(.8, 1.3)
        _poly(pen, _sliver(x, y, aa, r0, r0 + s * base.uniform(.5, 1.0) * (1 - .12 * k), lw * (1.3 - .16 * k), .6), INK if i % 2 else WHITE, .85)
    for i in range(9):                               # chips, mostly thrown forward
        aa = a + base.choice((-1, 1)) * base.uniform(.45, 1.35)
        d = s * (.25 + .24 * k) * base.uniform(.6, 1.4); q = s * .045 * base.uniform(.5, 1.3) * max(0, 1 - k / 7)
        cx, cy = x + math.cos(aa) * d, y + math.sin(aa) * d + s * .006 * k * k
        t = aa + r.uniform(-.5, .5)
        _poly(pen, [(cx + math.cos(t) * q * 2.4, cy + math.sin(t) * q * 2.4), (cx + math.cos(t + 2.3) * q, cy + math.sin(t + 2.3) * q),
                    (cx + math.cos(t + 3.9) * q, cy + math.sin(t + 3.9) * q)], CREAM, rim=INK, rw=lw * .4)

# ------------------------------------------------------------------ dust
def _burst(r, cx, cy, rx, ry, n, sharp):
    """ground-hugging clump: flat foot, torn crown of spikes"""
    pts = [(cx - rx * .86, cy)]
    for i in range(n * 2 + 1):
        u = i / (n * 2); t = math.pi * (1 - u)
        tip = i % 2 == 1
        k = r.uniform(1.0, 1.0 + .55 * sharp) if tip else r.uniform(.78 - .2 * sharp, .92 - .14 * sharp)
        lean = (u - .5) * rx * .35 * sharp if tip else 0
        side = 1 + .28 * sharp * abs(u - .5) * 2          # low side spikes run farther
        pts.append((cx + math.cos(t) * rx * k * side + lean, cy - math.sin(t) ** .8 * ry * k))
    pts += [(cx + rx * .86, cy), (cx + rx * .3, cy + ry * .1), (cx - rx * .4, cy + ry * .08)]
    return pts

def _lump(r, cx, cy, rad, sharp, outward):
    pts = []
    n = 16
    for i in range(n):
        t = i / n * math.tau
        k = r.uniform(.82, 1.12)
        if i % 2 == 0 and math.cos(t - outward) > .2:
            k *= 1 + sharp * r.uniform(.3, .9)
        pts.append((cx + math.cos(t) * rad * k, cy + math.sin(t) * rad * k * .72))
    return pts

def dust(pen, x, y, size, age, seed):
    if not 0 <= age < LIFE['dust']:
        return
    s = float(size); base = _rng(seed); r = _rng(seed, age)
    dk, mid, lit = DUST
    grow = (.42, .74, .94, 1.04, 1.1, 1.14)[min(age, 5)]
    if age <= 8:                                    # scuffed earth darkening the foot
        for i in range(6):
            u = base.uniform(-1.25, 1.25)
            _poly(pen, _lens(x + u * s * grow, y + s * base.uniform(-.02, .09), base.uniform(-.06, .06), s * base.uniform(.4, .8) * grow, s * .045 * (1 - age / 10), 0), (74, 66, 52), .55)
    if age <= 3:                                    # first frames: one sharp splash
        sharp = 1.0 - age * .18
        h = s * (.56, .66, .66, .62)[age]
        _poly(pen, _burst(r, x, y, s * grow, h * grow, 9, sharp), dk)
        _poly(pen, _burst(r, x - s * .03, y - s * .015, s * grow * .84, h * grow * .82, 8, sharp * .9), mid)
        _poly(pen, _burst(r, x - s * .1, y - s * .03, s * grow * .55, h * grow * .56, 6, sharp * .7), lit)
        return
    # billows that roll outward, part, and shrink away
    t = (age - 3) / 10.0
    lumps = []
    for i in range(11):
        u = (i + base.uniform(.1, .9)) / 11 * 2 - 1
        rise = base.uniform(.08, .42) * (1 - abs(u) * .65)
        rad = s * base.uniform(.2, .34) * (1 - abs(u) * .35)
        fade = max(0.0, 1 - max(0.0, t - base.uniform(.0, .4)) * 1.5)
        cx = x + u * s * (grow * .78 + .55 * t) + r.uniform(-.015, .015) * s
        cy = y - s * (rise * (.8 + .9 * t)) - rad * .22
        lumps.append((cy, cx, rad * fade * (1.0 + .25 * math.sin(min(1, t * 2) * math.pi)), u))
    lumps.sort()
    if t >= .5:
        f = max(0.0, 1 - (t - .5) / .55)
        for i, (cy, cx, rad, u) in enumerate(lumps):
            if rad <= s * .025 or i % 4 == 3:
                continue
            ln = rad * (4.2 + 2 * t); w = rad * .7 * f
            _poly(pen, _lens(cx, cy, u * .1, ln, w, -rad * .1), mid, .9 * f + .1)
            _poly(pen, _lens(cx - rad * .2, cy - w * .2, u * .1, ln * .6, w * .45, -rad * .08), lit, .9 * f + .1)
    sharp = max(.12, .6 - t * .7)
    live = [(cx, cy, rad, -math.pi / 2 + u * 1.3) for cy, cx, rad, u in lumps if rad > s * .025 and t < .5]
    seeds = [r.randrange(1 << 30) for _ in live]
    for tone, sc, dx, dy in ((dk, 1.0, 0, 0), (mid, .82, -.1, -.12), (lit, .5, -.24, -.3)):
        for (cx, cy, rad, out), sd in zip(live, seeds):
            if tone is lit and (sd % 3 == 0 or t > .55):
                continue
            _poly(pen, _lump(random.Random(sd), cx + rad * dx, cy + rad * dy, rad * sc, sharp * (1 if tone is dk else .5), out), tone)
    for i in range(8):                              # torn scraps flying clear
        u = base.choice((-1, 1)) * base.uniform(.5, 1.0)
        d = s * (.8 + 1.0 * t) * abs(u); up = s * base.uniform(.15, .75) * math.sin(min(1, t * 1.1 + .15) * math.pi * .8)
        q = s * base.uniform(.035, .085) * max(0, 1 - t)
        if q > 1:
            cx, cy = x + math.copysign(d, u), y - up
            tt = math.atan2(-up, u * s)
            _poly(pen, _sliver(cx, cy, tt, -q * 1.4, q * 1.8, q * .6, .35), mid if i % 2 else dk)

# ------------------------------------------------------------------ finisher
def shock(pen, x, y, size, age, seed):
    if not 0 <= age < LIFE['shock']:
        return
    s = float(size); base = _rng(seed); r = _rng(seed, age); lw = max(2.0, s * .008)
    if age == 0:
        def crown(k0, k1, n):
            pts = []
            for i in range(n * 2):
                t = i / (n * 2) * math.tau + r.uniform(-.06, .06)
                q = s * (r.uniform(k0 * .7, k0 * 1.35) if i % 2 == 0 else k1 * r.uniform(.8, 1.15))
                pts.append((x + math.cos(t) * q, y + math.sin(t) * q * .9))
            return pts
        _poly(pen, crown(.6, .24, 15), AMBER, rim=INK, rw=lw)
        _poly(pen, crown(.44, .19, 13), CREAM)
        _poly(pen, crown(.28, .14, 11), WHITE)
        return
    R = s * (0, .56, .78, .9, .97, 1.02)[age]
    T = s * (0, .17, .105, .064, .038, .018)[age]
    segs = (0, 4, 6, 8, 9, 9)[age]
    for i in range(segs):                           # broken ring: tapered arcs, unevenly thick
        a0 = i / segs * math.tau + base.uniform(-.4, .4) + age * .05
        span = math.tau / segs * (1.12, 1.12, .9, .72, .54, .34)[age] * base.uniform(.7, 1.15)
        w = T * base.uniform(.3, 1.6)
        rr = R * base.uniform(.84, 1.12) * r.uniform(.98, 1.02)
        for tone, sc, inset in ((AMBER, 1.0, 0.0), (WHITE, .6, .22)):
            out, inn = [], []
            for j in range(15):
                u = j / 14; t = a0 + span * u
                e = math.sin(math.pi * u) ** .7
                qo = rr - w * e * inset * .5; qi = qo - w * e * sc
                out.append((x + math.cos(t) * qo, y + math.sin(t) * qo * .86))
                inn.append((x + math.cos(t) * qi, y + math.sin(t) * qi * .86))
            _poly(pen, out + inn[::-1], tone, rim=INK if (tone is AMBER and age <= 2) else None, rw=lw * .6)
    for i in range(16):                             # needles outrunning the ring
        t = i / 16 * math.tau + base.uniform(-.17, .17)
        r0 = R * base.uniform(1.0, 1.14); ln = s * base.uniform(.14, .46) * (1 - age / 6.5)
        _poly(pen, _sliver(x, y, t, r0, r0 + ln, s * .02 * (1 - age / 6.5) * base.uniform(.6, 1.3), .35), WHITE, rim=INK, rw=lw * .35)

# ------------------------------------------------------------------ debris
def debris(pen, x, y, size, age, seed, ang=-90):
    if not 0 <= age < LIFE['debris']:
        return
    s = float(size); base = _rng(seed); a = math.radians(ang)
    t = age + .7
    g = s * .0115
    end = max(0.0, 1 - max(0, age - 9) / 7)
    lw = max(1.0, s * .006)
    def path_at(vx, vy, tt):
        return x + vx * tt, y + vy * tt + g * tt * tt
    for i in range(14):                             # clods: top lit, underside dark, tumbling
        aa = a + (i / 13 - .5) * 2.3 + base.uniform(-.16, .16); v = s * base.uniform(.06, .22)
        vx, vy = math.cos(aa) * v, math.sin(aa) * v
        q = s * (base.uniform(.09, .13) if i % 5 == 2 else base.uniform(.022, .065)) * end; spin = base.uniform(-.8, .8); n = base.randint(4, 6)
        shape = [base.uniform(.65, 1.25) for _ in range(n)]
        cx, cy = path_at(vx, vy, t)
        if cy > y + s * .12 or q < 1:
            continue
        pts = [(cx + math.cos(k / n * math.tau + spin * age) * q * shape[k], cy + math.sin(k / n * math.tau + spin * age) * q * shape[k] * .85) for k in range(n)]
        _poly(pen, pts, EARTH[1], rim=EARTH[0], rw=lw)
        top = [(px, py) for px, py in pts if py <= cy + q * .15]
        if len(top) >= 2:
            _poly(pen, top + [(cx, cy + q * .1)], EARTH[2])
        if age <= 3 and i % 2 == 0:
            px, py = path_at(vx, vy, max(0, t - 1.6))
            d = math.atan2(cy - py, cx - px); ln = math.hypot(cx - px, cy - py)
            _poly(pen, _sliver(px, py, d, 0, max(1, ln - q), q * .28, .8), EARTH[0], .7)
    for i in range(22):                             # grass bits, flicking as they fly
        aa = a + base.gauss(0, .72); v = s * base.uniform(.05, .17)
        vx, vy = math.cos(aa) * v, math.sin(aa) * v
        ln = s * base.uniform(.06, .14) * end; spin = base.uniform(-1.2, 1.2); ph = base.uniform(0, 6)
        cx, cy = path_at(vx, vy * .92, t)
        cy += g * t * t * -.25                      # lighter than earth
        if cy > y + s * .12 or ln < 2:
            continue
        d = ph + spin * age
        _poly(pen, _sliver(cx, cy, d, -ln / 2, ln / 2, ln * .13, .35, ln * .08), GRASS[i % 3], rim=GRASS[0], rw=lw * .5)

# ------------------------------------------------------------------ speed treatment
def dash(img, amount, ang=0.0, seed=0, bgr=True):
    """smear the background along the travel and lay long tapered speed lines over it; returns a new image"""
    amount = float(min(1.0, max(0.0, amount)))
    if amount <= 0:
        return img
    H, W = img.shape[:2]; k = W / 1920.0
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    src = img.astype(np.float32)
    ln = 150 * amount * k
    out = src
    step = ln / 3
    for _ in range(3):                              # three passes of 4 taps: a long smooth directional blur
        acc = np.zeros_like(out)
        for j in range(4):
            d = (j / 3 - .5) * step
            M = np.float32([[1, 0, ux * d], [0, 1, uy * d]])
            acc += cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        out = acc / 4
        step *= .55
    surf = skia.Surface(W, H); c = surf.getCanvas()
    r = _rng(seed)
    diag = math.hypot(W, H)
    def line(col, al, off, along, length, w):
        cx = W / 2 - uy * off + ux * along; cy = H / 2 + ux * off + uy * along
        p = skia.Path()
        p.addPoly([skia.Point(float(px), float(py)) for px, py in _sliver(cx, cy, a, -length / 2, length / 2, w, .72)], True)
        c.drawPath(p, skia.Paint(Color=skia.Color(*col, int(255 * al)), AntiAlias=True))
    for i in range(int(14 + 46 * amount)):
        off = (r.random() - .5) * diag * .95
        col = (238, 246, 246) if r.random() < .78 else (84, 110, 118)
        line(col, r.uniform(.3, .75) * min(1, amount * 1.6), off, (r.random() - .5) * W,
             r.uniform(260, 1100) * k * (.4 + amount), r.uniform(1.2, 5.5) * k)
    lay = surf.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).astype(np.float32)
    rgb = lay[..., 2::-1] if bgr else lay[..., :3]
    return out * (1 - lay[..., 3:] / 255) + rgb
