"""Flat cartoon fight effects: hard-edged shapes, two or three tones, no glow, no gore.

pen   : anything with a skia canvas in .c (fight.Pen).  x, y, size in pixels of that canvas.
age   : frames since the event (int).  Past the effect's life nothing is drawn.
ang   : screen degrees, x right / y down: 0 = rightward, 90 = downward, -90 = up.
dash  : takes and returns a float image (H, W, 3) in 0..255, BGR like the rest of the film.

    hit(pen, x, y, size, age, seed, ang)     ages 0..6   contact flash; size ~ 0.8 x the victim's head height
    dust(pen, x, y, size, age, seed, lean=0) ages 0..13  y is the ground line, size ~ half the cloud's width; lean +1 = travelling right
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
def _bank(knots, heights, bulges, foot, q, boil):
    """one closed cloud outline: scalloped crown of uneven bumps over a low ragged foot"""
    pts = []
    for k in range(len(knots) - 1):
        ax, bx = knots[k], knots[k + 1]; ay, by = heights[k], heights[k + 1]
        b = bulges[k] * q.uniform(1 - boil, 1 + boil)
        dx, dy = bx - ax, by - ay; ln = math.hypot(dx, dy) or 1
        nx, ny = dy / ln, -dx / ln                        # outward (up) normal in screen space
        if ny > 0: nx, ny = -nx, -ny
        for i in range(12):
            u = i / 12; o = math.sin(math.pi * u) ** .62 * b
            pts.append((ax + dx * u + nx * o, ay + dy * u + ny * o))
    pts.append((knots[-1], heights[-1]))
    return pts + foot[::-1]

def dust(pen, x, y, size, age, seed, lean=0.0):
    """lean -1..1: which way the thing raising it travels (+ = rightwards). 0 picks a side from the seed."""
    if not 0 <= age < LIFE['dust']:
        return
    s = float(size); base = _rng(seed); q = _rng(seed, age // 2)
    dk, mid, lit = DUST
    side = (1.0 if lean > 0 else -1.0) if lean else base.choice((-1.0, 1.0))
    bias = .35 + .65 * min(1.0, abs(lean)) if lean else .6
    X = lambda u: x + side * u * s                        # u is measured downstream
    n = base.randint(8, 9)
    us = [(i + (base.uniform(-.3, .3) if 0 < i < n else 0)) / n for i in range(n + 1)]
    crest = base.uniform(.56, .68)                        # the tall part sits downstream of the middle
    env = []
    for u in us:
        e = (u / crest) if u < crest else (1 - u) / (1 - crest)
        env.append(max(0.0, e) ** .7 * base.uniform(.55, 1.2))
    env[0] = env[-1] = 0.0; env[1] *= .6; env[-2] = min(env[-2], .34); env[-3] = min(env[-3], .7)   # both ends run out low
    lumps = [base.choice((.03, .05, .09, .14, .24)) for _ in range(n)]
    lumps[0] = min(lumps[0], .05); lumps[-1] = .03
    foot_j = [base.uniform(-.035, .035) for _ in range(9)]

    if age <= 8:
        grow = (.55, .84, 1.0, 1.05, 1.11, 1.17, 1.22, 1.27, 1.3)[age]
        tall = (.26, .32, .37, .44, .50, .54, .56, .55, .52)[age]
        rise = max(0, age - 3) * .022
        drift = max(0, age - 2) * .055 * bias
        back, fore = -(.95 - .25 * bias) * grow + drift * .4, (1.05 + .45 * bias) * grow + drift
        back *= 1.12; fore *= 1.12
        phase = base.uniform(0, 6)
        env = [e * (1 + .26 * math.sin(phase + k * 2.3 - age * .9)) for k, e in enumerate(env)]
        knots = [X(back + (fore - back) * (u + (.018 * math.sin(k * 1.7 + age * .7) if 0 < k < n else 0))) for k, u in enumerate(us)]
        ys = [y - s * (rise * min(1, e * 2) + tall * e) for e in env]
        ys[0] = y - s * (.02 + rise * .3); ys[-1] = y - s * (.02 + rise * .5)
        bul = [s * lumps[k] * (.4 if age == 0 else .75 if age < 3 else 1.0) * min(1.2, grow) for k in range(n)]
        foot = [(X(back + (fore - back) * i / 10), y - s * (rise * .6 * math.sin(math.pi * i / 10) + (foot_j[i - 1] if 0 < i < 10 else .02))) for i in range(11)]
        if side < 0:
            knots, ys, bul = knots[::-1], ys[::-1], bul[::-1]; foot = foot[::-1]
        pts = _bank(knots, ys, bul, foot, q, .12)
        if age < 3:                                       # the burst: flat tongues that are part of the same outline
            for a, ln, at in ((-.16, 1.0, .9), (-.5, .7, .75), (math.pi + .2, .6, .12)):
                a_ = a if side > 0 else math.pi - a
                bx_ = X(back + (fore - back) * at)
                L = s * ln * (.95, .8, .5)[age]
                _poly(pen, _sliver(bx_, y - s * .1, a_, -s * .05, L, s * .085 * (1 - age * .22), .2), mid)
        sil = skia.Path(); sil.addPoly([skia.Point(float(a), float(b)) for a, b in pts], True)
        pen.c.drawPath(sil, skia.Paint(Color=skia.Color(*lit), AntiAlias=True))
        pen.c.save(); pen.c.clipPath(sil, skia.ClipOp.kIntersect, True)
        pen.c.translate(float(side * s * .012), float(s * .032))       # leaves one thin lighter rim along the top
        pen.c.drawPath(sil, skia.Paint(Color=skia.Color(*mid), AntiAlias=True))
        pen.c.translate(float(-side * s * .012), float(-s * .032))
        span = fore - back                                 # a few flat darker shapes lying along the bottom
        for at, w, h in ((.2, .34, .13), (.55, .46, .17), (.84, .26, .11)):
            cx_ = back + span * at; hw = span * w / 2; hh = s * h * (tall / .6) * q.uniform(.85, 1.15)
            top = [(-1, .02), (-.7, -.45), (-.42, -.38), (-.12, -1.0), (.22, -.62), (.5, -.72), (1, -.05)]
            _poly(pen, [(X(cx_ + u * hw), y - s * rise * .5 + v * hh) for u, v in top] +
                       [(X(cx_ + hw), y + s * .1), (X(cx_ - hw), y + s * .1)], dk)
        pen.c.restore()
        return

    k = (age - 9) / 5.0                                    # torn into long flat wisps that dwindle
    for i, (u0, h0, w0) in enumerate(((-.66, .17, .8), (.2, .36, 1.3), (1.12, .2, .95), (.62, .07, .7))):
        u0 += base.uniform(-.15, .15); h0 *= base.uniform(.8, 1.2)
        size_ = max(0.0, 1 - k * (1.0, .82, 1.0, 1.25)[i])
        if size_ <= .08:
            continue
        cx_ = x + side * s * (u0 + (.16 + .2 * u0) * k * (1 + bias) + .2 * bias)
        cy_ = y - s * (h0 + .14 * k)
        hw = s * w0 * size_ * .72; hh = s * .15 * size_ ** 1.3
        # pointed upwind tail, two or three uneven bumps, hooked and notched underside
        shape = [(-1.25, .28), (-.62, -.12), (-.46, -.56), (-.2, -.36), (.04, -1.0), (.36, -.92), (.46, -.44), (.7, -.62), (.94, -.3),
                 (1.0, .12), (.66, .2), (.42, -.06), (.22, .34), (-.16, .42), (-.34, .12), (-.66, .36)]
        pts = [(cx_ + side * hw * u * q.uniform(.92, 1.08), cy_ + hh * v * q.uniform(.85, 1.2)) for u, v in shape]
        sm = skia.Path()
        mids = [((pts[j][0] + pts[(j + 1) % len(pts)][0]) / 2, (pts[j][1] + pts[(j + 1) % len(pts)][1]) / 2) for j in range(len(pts))]
        sm.moveTo(*map(float, mids[-1]))
        for j in range(len(pts)):
            if j in (0, 9):                               # keep the tips sharp
                sm.lineTo(float(pts[j][0]), float(pts[j][1])); sm.lineTo(float(mids[j][0]), float(mids[j][1]))
            else:
                sm.quadTo(float(pts[j][0]), float(pts[j][1]), float(mids[j][0]), float(mids[j][1]))
        sm.close()
        pen.c.drawPath(sm, skia.Paint(Color=skia.Color(*mid), AntiAlias=True))
        if i == 1 and age < 12:
            _poly(pen, [(cx_ + side * hw * u, cy_ + hh * v) for u, v in ((-.5, .2), (-.1, .02), (.3, .12), (.1, .3), (-.2, .3))], dk)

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
