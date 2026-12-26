"""Background plates at giant scale: a small painted landscape is built as real ground (heights in metres), seen from an eye 34 m up,
and laid down in flat tones with hard edges. Seen this way a wall, a cottage or a lighthouse has its true size beside a 60 m machine.
usage: python plates.py [name ...]   -> $PLATES/h_<name>_{sky.jpg,far.png,near.png,front.png} + h_plates.json
env FAST=1 paints at half resolution to try things out. Every picture wraps: column 0 follows column 5759."""
import os, sys, json, math, random
import numpy as np, cv2, skia
cv2.setNumThreads(1)
TEX = os.environ.get('PLATES') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
W = 5760; F = 2800.; EYE = 34.; SS = 1 if os.environ.get('FAST') else 2
SUN = np.array([-.45, .85, .55]) / np.linalg.norm([-.45, .85, .55])
INK = (34, 44, 52)
f32 = np.float32
def C(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], f32)
def mix(a, b, t): return a + (b - a) * t
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ noise that wraps round the panorama and shrinks with distance
_T = {}
def tab(seed, n):
    if (seed, n) not in _T: _T[seed, n] = (np.random.default_rng(seed * 7919 + n).random((256, n)) * 2 - 1).astype(f32)
    return _T[seed, n]
def lat(u, v, n, seed):
    """value noise, n cells round the panorama, u in turns"""
    t = tab(seed, n); x = u * n; i = np.floor(x); a = x - i; i = i.astype(np.int32) % n; j = np.floor(v); b = v - j; j = j.astype(np.int32) & 255
    a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); i2 = (i + 1) % n; j2 = (j + 1) & 255
    return (t[j, i] * (1 - a) + t[j, i2] * a) * (1 - b) + (t[j2, i] * (1 - a) + t[j2, i2] * a) * b
def soft(u, v, n, seed):
    """two slanted lattices together, so no edge runs along the rows or columns"""
    v = v + .35 * np.sin(u * 2 * math.pi * max(1, n // 5)); x = u * n
    return .72 * (lat2(x + .53 * v, v - .0, n, seed) + lat2(x - .71 * v, v * .93 + 11.3, n, seed + 500))
def lat2(x, v, n, seed):
    t = tab(seed, n); i = np.floor(x); a = x - i; i = i.astype(np.int32) % n; j = np.floor(v); b = v - j; j = j.astype(np.int32) & 255
    a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); i2 = (i + 1) % n; j2 = (j + 1) & 255
    return (t[j, i] * (1 - a) + t[j, i2] * a) * (1 - b) + (t[j2, i] * (1 - a) + t[j2, i2] * a) * b
def ring(x, n, seed): return lat(np.asarray(x, f32) / W, np.zeros_like(np.asarray(x, f32)) + .5, n, seed)
def ground(x, D, sx, sz, seed):
    """noise lying on the ground: features sx metres across, sz metres deep"""
    u = x / W; k = np.log2(np.maximum(D, 1)); k0 = np.floor(k); t = ss(.25, .75, k - k0); out = np.zeros(np.broadcast(x, D).shape, f32)
    u, D, k0, t = (np.broadcast_to(q, out.shape) for q in (u, D, k0, t))
    for K in range(int(k0.min()), int(k0.max()) + 2):
        n = max(3, int(round(W * 2. ** K / (F * sx))))
        if n > 60000: continue
        w = np.where(k0 == K, 1 - t, np.where(k0 == K - 1, t, 0)); m = w > 0
        if m.any(): out[m] += (soft(u[m], D[m] / sz + 37.3 * K, n, seed) * w[m] / np.sqrt(w[m] ** 2 + (1 - w[m]) ** 2)).astype(f32)
    return out
def fine(x, D, r, sx, sz, seed, least=1.6):
    """the same, faded out where its cells get too small to paint"""
    k = ss(least * .6, least * 1.6, sz * np.maximum(r, 1) / D) ; m = k > .01; o = np.zeros(x.shape, f32)
    if m.any(): o[m] = ground(x[m], D[m], sx, sz, seed) * k[m]
    return o

# ------------------------------------------------------------------ marching over a height field
def march(hfun, xs, d, ys, hz):
    """first ground met by every pixel: D (inf = none). hfun(x, D) gives metres above the meadow plain"""
    x, D = np.meshgrid(xs, d); s = hz + F * (EYE - hfun(x.astype(f32), D.astype(f32))) / D; v = np.minimum.accumulate(s, 0); out = np.full((len(ys), len(xs)), np.inf, f32)
    for c in range(len(xs)):
        i = np.searchsorted(-v[:, c], -ys); ok = i < len(d); i0 = np.clip(i, 1, len(d) - 1); a, b = s[i0 - 1, c], s[i0, c]
        t = np.clip((a - ys) / np.where(np.abs(a - b) < 1e-6, 1, a - b), 0, 1); out[ok, c] = np.where(i == 0, d[0], d[i0 - 1] + (d[i0] - d[i0 - 1]) * t)[ok]
    return out

class Coast:
    """a plan of cliffs, drawn in metres round a centre column; sd = metres inland from the foot of the cliff"""
    def __init__(s, xc, pts, res=1., zig=(14, 45), seed=1, invert=False, pad=160):
        """pts: (plate column, distance)"""
        R = random.Random(seed); s.xc = xc; P = [((x - xc) * D / F, D) for x, D in pts]; Q = []
        def cut(P, amp, step, sure=.25):
            Q = []
            for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
                L = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / L, (bx - ax) / L; u = [0.]; side = R.choice((-1, 1))
                while u[-1] < L: u.append(u[-1] + step * R.uniform(.35, 1.0) * (2.6 if R.random() < .22 else 1))
                for j, t in enumerate(u[:-1]):
                    if j and L - t < step * .2: continue
                    o = side * R.uniform(sure, 1) * amp if j else 0; side = -side if R.random() < .85 else side; Q.append((ax + (bx - ax) * t / L + nx * o, ay + (by - ay) * t / L + ny * o))
            return Q
        Q = cut(cut(P, zig[0] * 3.0, zig[1] * 3.0), zig[0] * .5, zig[1] * .75)
        q = np.array(Q); s.o = q.min(0) - pad; s.res = res; wh = ((q.max(0) + pad - s.o) / res).astype(int) + 1
        m = np.zeros((wh[1], wh[0]), np.uint8); cv2.fillPoly(m, [np.round((q - s.o) / res * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        dt = lambda a: cv2.distanceTransform(a, cv2.DIST_L2, cv2.DIST_MASK_PRECISE); sd = (dt(m) - dt(255 - m)) * res
        s.sd = cv2.GaussianBlur(sd, (0, 0), 1.1).astype(f32) * (-1 if invert else 1); s.out = 1e3 if invert else -1e3; s.D = (max(20., s.o[1]), s.o[1] + wh[1] * res); s.reach = max(abs(s.o[0]), abs(s.o[0] + wh[0] * res))
    def at(s, x, D):
        dx = (x - s.xc + W / 2) % W - W / 2; X = (dx * D / F - s.o[0]) / s.res; Z = (D - s.o[1]) / s.res; sh = X.shape
        X, Z = (np.ascontiguousarray(q, f32).reshape(-1, 1) if q.ndim != 2 else q.astype(f32) for q in (X, Z))
        if X.shape[0] < 32000 and X.shape[1] < 32000: return cv2.remap(s.sd, X, Z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=s.out).reshape(sh)
        return np.concatenate([cv2.remap(s.sd, X[i:i+30000], Z[i:i+30000], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=s.out) for i in range(0, len(X), 30000)]).reshape(sh)

STEP = np.array([(-1, 0), (0, 0), (.08, .22), (.115, .235), (.23, .56), (.29, .575), (.44, .93), (.55, 1.0), (1.5, 1.0)], f32)      # cliff in ledges: way inland, height
def cliff(sd, h, lean=.32, x=None):
    q = sd / (h * lean)
    if x is not None: q = q + (.075 * ring(x, 150, 6) + .035 * ring(x, 610, 7)) * ss(-.02, .1, q) * ss(.62, .4, q)
    return np.interp(q, STEP[:, 0], STEP[:, 1]).astype(f32) * h

ROCK = dict(lit=C('#dccfb0'), warm=C('#cbb78f'), dark=C('#81798c'), deep=C('#5f5a73'))
AIR = C('#c4dfea')
def rock(x, Y, n, bed=9., wave=1.):
    """limestone: a lit and a shaded side with nothing between, thin beds, upright cracks"""
    lam = n[0] * SUN[0] + n[1] * SUN[1] + n[2] * SUN[2]; lit = ss(.30, .36, lam)[..., None]
    wob = 1.5 * ring(x, 97, 3) + .25 * ring(x, 420, 4); q = (Y + wave * wob * bed * .28 + x * .004) / bed; i = np.floor(q); fr = q - i; h = lat((x / W) % 1, i * 1.37 + .5, 64, 9)
    col = mix(ROCK['lit'], ROCK['warm'], (ss(.1, .2, h) * .6)[..., None]); dk = mix(ROCK['dark'], ROCK['deep'], (ss(.0, .06, h) * .55)[..., None])
    c = mix(dk, col, lit); thin = np.where(h > -.45, 1, 0) * (fr < .12 + .10 * (h > .3)); c = c * (1 - .17 * thin)[..., None]
    q2 = (Y + wave * wob * 2) / (bed * .31); thin2 = ((q2 - np.floor(q2)) < .16) * ss(.05, .15, lat((x / W) % 1, np.floor(q2) * .77 + .5, 150, 12)); c = c * (1 - .07 * thin2)[..., None]
    ck = lat((x / W) % 1, Y / (bed * 5) + 7.7, 1300, 14); c = c * (1 - .16 * ss(.70, .76, ck))[..., None]
    return c, lit[..., 0]

def grass(x, D, r, n, shade=0., fields=1., th=(.727, .797)):
    """broad flowing two-tone turf with small-scale marks that die away with distance"""
    lam = n[0] * SUN[0] + n[1] * SUN[1] + n[2] * SUN[2]; g1 = fine(x, D, r, 2.6, 5., 21); g2 = fine(x, D, r, .8, 2.0, 22); g3 = fine(x, D, r, 7., 12., 23)
    g4 = fine(x, D, r, .38, .9, 25, 2.); tooth = .006 * g1 + .008 * g2 + .006 * g3 + .004 * g4
    A, B, L2 = C('#84a95a'), C('#628f4d'), C('#9dba69')
    p = ground(x, D, 60., 85., 31) + .55 * ground(x, D, 17., 26., 32) + .16 * g3 + .1 * g1 + .12 * g2; c = np.broadcast_to(A, x.shape + (3,)).copy()
    c = mix(c, C('#789f54'), (ss(.20, .24, p) * .9)[..., None]); c = mix(c, C('#92b163'), (ss(.50, .54, -p) * .9)[..., None])
    dry = ground(x, D, 95., 70., 35) + .4 * ground(x, D, 14., 20., 36) + .2 * g3; c = mix(c, C('#b3b868'), (ss(.62, .67, dry) * .55)[..., None])
    s = 1 - ss(th[0] - .004, th[0] + .004, lam + tooth); c = mix(c, B, (s * .92)[..., None]); c = mix(c, L2, (ss(th[1] - .004, th[1] + .004, lam + tooth) * .8)[..., None])
    c = c * (1 + .030 * g4 + .022 * g2)[..., None]
    return c, s

def normals(h, x, D, e=1.2):
    """slope of the ground in metres; x across, z towards the eye"""
    h0 = h(x, D); gx = (h(x + e * F / D, D) - h(x - e * F / D, D)) / (2 * e); gz = (h(x, D + e) - h(x, D - e)) / (2 * e); k = 1 / np.sqrt(1 + gx * gx + gz * gz); return h0, (-gx * k, k, gz * k)

def edges(D, w=1):
    """where near ground stands against ground much farther off"""
    q = np.where(np.isfinite(D), D, 1e6); k = np.ones((2 * w + 1, 2 * w + 1), np.uint8); far = cv2.dilate(q, k); return (far > q * 1.05 + 3).astype(f32)

def panorama(paint, top, bot):
    """run a painter over column strips at SS times size, reduce, and return W x rows RGBA float (straight colour)"""
    out = np.zeros((bot - top, W, 4), f32); m = 8; cw = 1440 if SS == 2 else 2880
    for a in range(0, W, cw // SS):
        n = cw // SS; xs = (np.arange((n + 2 * m) * SS) + .5) / SS + a - m; ys = (np.arange((bot - top) * SS) + .5) / SS + top
        c, al = paint(xs.astype(f32), ys.astype(f32)); al = np.clip(al, 0, 1).astype(f32); pm = np.dstack([c * al[..., None], al]).astype(f32); pm = pm[:, m * SS:-m * SS]
        out[:, a:a + n] = cv2.resize(pm, (n, bot - top), interpolation=cv2.INTER_AREA) if SS > 1 else pm
    out[..., :3] /= np.maximum(out[..., 3:], 1e-4); return out

# ------------------------------------------------------------------ sky
def wob(rng, h, w, cell):
    gh, gw = int(h / cell) + 4, int(w / cell) + 4; return cv2.resize(rng.random((gh, gw)).astype(f32) * 2 - 1, (int(gw * cell) + 1, int(gh * cell) + 1), interpolation=cv2.INTER_CUBIC)[:h, :w]
def cumulus(img, cx, base, w, h, seed, towers=((.3, .7, .16), (.55, 1., .15), (.78, .5, .13)), haze=0., n=230, big=.21):
    """a heap of round puffs lit from the upper left, painted in three flat tones; the underside is level and in shade"""
    R = random.Random(seed); g = np.random.default_rng(seed); pad = int(.25 * h) + 6; gw, gh = int(w + 2 * pad), int(h * 1.25 + 2 * pad); by = gh - pad
    yy, xx = np.mgrid[0:gh, 0:gw].astype(f32)
    for cell, amp in ((.16 * h, .035 * h), (.06 * h, .020 * h), (.024 * h, .009 * h)): cell = max(cell, 3); xx = xx + wob(g, gh, gw, cell) * amp; yy = yy + wob(g, gh, gw, cell) * amp
    prof = lambda u: max(.10 * math.sin(math.pi * min(1, max(0, u))) ** .5 if 0 < u < 1 else 0, *(b * math.exp(-((u - a) / c) ** 2) for a, b, c in towers))
    Z = np.full((gh, gw), -1e9, f32); L = np.zeros((gh, gw), f32); lx, ly, lz = -.50, -.72, .48; B = []
    for i in range(n):
        u = R.uniform(.02, .98); p = prof(u)
        if R.random() > .25 + p: continue
        r = h * big * R.uniform(.35, 1) * (.35 + .65 * p) * (1 if i % 3 else .55); v = R.random() ** .6 * max(0, p * h - r); B.append((pad + u * w, by - v - r * .15, r, R.uniform(0, .5) * h - .3 * v))
    for x, y, r, z in B:
        a, b, c, d = max(0, int(y - 1.4 * r)), min(gh, int(y + 1.4 * r) + 1), max(0, int(x - 1.7 * r)), min(gw, int(x + 1.7 * r) + 1)
        dx = (xx[a:b, c:d] - x) / (r * 1.18); dy = (yy[a:b, c:d] - y) / r; q = 1 - dx * dx - dy * dy; k = q > 0; s = np.sqrt(np.maximum(q, 0)); zz = np.where(k, z + r * s, -1e9); m = zz > Z[a:b, c:d]
        Z[a:b, c:d][m] = zz[m]; L[a:b, c:d][m] = (dx * lx + dy * ly + s * lz)[m]
    al = (Z > -1e8).astype(np.uint8); al = cv2.morphologyEx(al, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); cut = by - h * .02 + h * .016 * np.sin(np.arange(gw) / (h * .11) + seed) + h * .010 * np.sin(np.arange(gw) / (h * .037)); al = al * (np.arange(gh)[:, None] < cut[None])
    up = (by - yy) / h; L = cv2.GaussianBlur(L, (0, 0), max(.8, h * .006)) + .55 * np.clip(up, 0, 1) - .10
    c = np.broadcast_to(C('#a9c6dd'), (gh, gw, 3)); s = max(.03, 1.5 / (h * .2)); c = mix(c, C('#cfe0ec'), ss(.10 - s, .10 + s, L)[..., None]); c = mix(c, C('#fbfdfd'), ss(.42 - s, .42 + s, L)[..., None])
    c = mix(c, C('#bfd9e8'), (.6 * ss(.22, .0, up) * 1.)[..., None]); c = mix(c, C('#d6ebf2'), haze)
    a = cv2.GaussianBlur(al.astype(f32), (0, 0), 1.0) * (.35 + .65 * ss(0, .10, up)); y0 = int(base - by); x0 = int(cx - w / 2 - pad); ya, yb = max(0, y0), min(img.shape[0], y0 + gh)
    if yb <= ya: return
    ix = (x0 + np.arange(gw)) % W; sl = slice(ya - y0, yb - y0); T = img[ya:yb][:, ix]; k = a[sl][..., None]; img[ya:yb, ix] = T * (1 - k) + c[sl] * k
def cirrus(img, cx, y, w, h, seed, al=.75):
    """thin torn bars of high cloud"""
    g = np.random.default_rng(seed); gw, gh = int(w), int(h); u = np.linspace(-1, 1, gw, dtype=f32)[None]; v = np.linspace(-1, 1, gh, dtype=f32)[:, None]
    n = cv2.resize(g.random((9, 7)).astype(f32), (gw, gh), interpolation=cv2.INTER_CUBIC) + .5 * cv2.resize(g.random((22, 26)).astype(f32), (gw, gh), interpolation=cv2.INTER_CUBIC) + .22 * cv2.resize(g.random((50, 90)).astype(f32), (gw, gh), interpolation=cv2.INTER_CUBIC)
    k = ss(.98, 1.06, n - .45 * (u * u + v * v)) * al; y0 = int(y - h / 2); ya, yb = max(0, y0), y0 + gh; ix = (int(cx - w / 2) + np.arange(gw)) % W; k = k[ya - y0:][..., None]
    if yb > ya: img[ya:yb, ix] = img[ya:yb][:, ix] * (1 - k) + C('#eef6f9') * k

T1 = ((.24, .55, .15), (.47, 1., .13), (.60, .8, .12), (.80, .42, .13)); T2 = ((.2, .8, .13), (.38, 1., .12), (.62, .5, .16), (.85, .3, .1)); T3 = ((.3, .5, .2), (.65, .9, .16)); T4 = ((.15, .4, .12), (.4, .55, .14), (.72, 1., .13), (.87, .6, .1))
def sky(name, H, hz):
    v = {'g_meadow': 0, 'g_coast': 1700, 'g_cove': 3500, 'g_edge': 4500, 'g_sea': 900, 'g_track': 2600, 'g_low': 0}[name]; k = hz / 1253.; s = int(v / 100)
    ys = np.array([0, .38, .70, .88, 1.0]) * hz; cs = np.stack([C(c) for c in ('#5fa9d6', '#82c0e2', '#abd8ec', '#cbe7f0', '#e0f1f3')]); y = np.arange(H, dtype=f32)
    img = np.stack([np.interp(y, ys, cs[:, j]) for j in range(3)], 1).astype(f32)[:, None].repeat(W, 1); X = lambda x: x + v
    for x, yy, w, h, q in ((500, 170, 1500, 150, 1), (2500, 90, 1200, 110, 2), (3900, 300, 1500, 130, 3), (5300, 130, 900, 100, 4)): cirrus(img, X(x), yy * k, w, h, q + s, .6)
    # a far bank all along the horizon, then heaps that grow as they come forward
    R = random.Random(50 + s)
    for i in range(17): cumulus(img, X(i * 340 + R.uniform(-90, 90)), hz - R.uniform(6, 52), R.uniform(360, 620), R.uniform(38, 84), 300 + i + s, (T1, T2, T3, T4)[i % 4], .55, 120)
    for i, x in enumerate((420, 1560, 2350, 3300, 4420, 5250)): cumulus(img, X(x + R.uniform(-80, 80)), hz - R.uniform(95, 170) * k, R.uniform(520, 760), R.uniform(105, 165), 400 + i + s, (T2, T3, T1, T4)[i % 4], .28, 170)
    for i, (x, b, w, h, t) in enumerate(((900, 330, 1180, 400, T1), (2900, 300, 900, 250, T4), (4550, 360, 1300, 450, T2), (5700, 560, 560, 140, T3), (2050, 640, 620, 150, T2), (3650, 740, 760, 170, T1))):
        cumulus(img, X(x), hz - b * k, w, h * (.8 if name == 'g_track' else 1), 500 + i + s, t, .05, 320)
    if name == 'g_low':
        for i, (x, b, w, h, t) in enumerate(((1700, 1150, 1150, 330, T4), (3500, 1330, 1000, 260, T2), (5200, 1080, 900, 230, T1))): cumulus(img, x, hz - b, w, h, 600 + i, t, 0., 320)
    img += np.random.default_rng(1).random(img.shape[:2], f32)[..., None] - .5
    return np.clip(img, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ sea and far cliffs
SEA = 80.                                                   # the meadow stands this high over the water
class Head(Coast):
    """a headland out in the water: outline (column, distance), height over the sea, tilt of its top"""
    def __init__(s, xc, pts, high, seed=1, tilt=(0, 0), zig=(16, 46), arch=None, bed=9., lean=.32, res=1.): super().__init__(xc, pts, res, zig, seed); s.high, s.tilt, s.arch, s.bed, s.seed, s.lean = high, tilt, arch, bed, seed, lean
    def h(s, x, D):
        sd = s.at(x, D); dx = ((x - s.xc + W / 2) % W - W / 2) * D / F; cap = s.high * np.clip(1 + s.tilt[0] * dx / 100 + s.tilt[1] * (D - (s.D[0] + s.D[1]) / 2) / 100 + .07 * lat((x / W) % 1, D / 170., 60, s.seed) + .025 * lat((x / W) % 1, D / 60., 190, s.seed + 1), .12, 2)
        return np.where(sd > 0, cliff(sd, cap, s.lean, x) + np.clip(sd - cap * s.lean * .55, 0, 160) * .16, -30) - SEA
def farlayer(hz, heads, ramp=None, up=760):
    """open water to the bottom of the picture with cliffs standing in it; ramp: rows under the horizon over which the water itself fades in"""
    heads = sorted(heads, key=lambda h: -(h.D[0] + h.D[1]))
    top = hz - up
    def paint(xs, ys):
        x, y = np.meshgrid(xs, ys); r = y - hz; D = np.where(r > .5, F * (EYE + SEA) / np.maximum(r, .5), 1e6).astype(f32); sea = r > 0; xw = x % W; c = np.zeros(x.shape + (3,), f32)
        # water: flat tones, small broken marks, white crests
        q = np.minimum(D, 30000.); a = ground(xw, q, 900., 1500., 41) + .5 * ground(xw, q, 210., 420., 42) + .25 * fine(xw, q, r, 60., 110., 43); c[:] = C('#3f83ab')
        c = mix(c, C('#34749f'), ss(.10, .16, a)[..., None]); c = mix(c, C('#5596b9'), (ss(.36, .42, -a) * (.35 + .65 * ss(400, 1200, q)))[..., None])
        w = fine(xw, q, r, 26., 34., 44, 1.4); w2 = fine(xw, q, r, 9., 13., 45, 1.4); c = c * (1 - .10 * ss(.42, .48, w) - .08 * ss(.45, .52, w2))[..., None]; c = mix(c, C('#86b9d2'), (.65 * ss(.60, .66, -w - .25 * w2) * ss(450, 1100, q))[..., None])
        w3 = fine(xw, q, r, 3.6, 5., 47, 1.6); c = c * (1 - .07 * ss(.4, .5, w3) + .06 * ss(.4, .5, -w3))[..., None]
        gust = ground(xw, q, 420., 700., 48); wc = fine(xw, q, r, 13., 20., 46, 1.1) + .30 * fine(xw, q, r, 4., 7., 49, 1.2); near = ss(1300, 700, q); w4 = fine(xw, q, r, 1.5, 2.2, 50, 1.6); c = c * (1 - .05 * near * ss(.2, .5, w4) + .07 * near * ss(.45, .6, -w4 - .4 * w3))[..., None]
        crest = fine(xw, q, r, 5., 3.2, 53, 1.3) + .45 * w4 + .30 * w2; c = mix(c, C('#f1f8f8'), (np.maximum(ss(.80, .86, wc + .16 * gust) * (1 - near), ss(.92, .98, crest + .22 * gust) * near))[..., None])
        cover = sea.astype(f32) if ramp is None else ss(ramp[0], ramp[1], r).astype(f32); hazy = 1 - np.exp(-q / 9000.); c = mix(c, C('#a9cfe0'), (hazy * .75)[..., None])
        for h in heads:                                     # shallows, wash and foam at the foot of the rock
            dx = np.abs((xs - h.xc + W / 2) % W - W / 2); k = dx < h.reach * F / h.D[0] + 4; k2 = (ys > hz + F * (EYE + SEA) / h.D[1] - 2) & (ys < hz + F * (EYE + SEA) / max(h.D[0], 30) + 2)
            if not k.any() or not k2.any(): continue
            I = np.ix_(k2, k); sd = -h.at(xw[I], q[I]); jag = 5 * ground(xw[I], q[I], 22., 30., 51) + 2.5 * fine(xw[I], q[I], r[I], 6., 8., 52); u = c[I]; u = mix(u, C('#6fb0bd'), (ss(46, 40, sd + 3 * jag) * .55)[..., None]); u = mix(u, C('#8cc3c8'), (ss(20, 16, sd + 1.6 * jag) * .6)[..., None])
            u = mix(u, C('#f4faf9'), np.maximum(ss(9, 7, sd + jag) * ss(-9, -5, sd), .8 * ss(1.4, .7, np.abs(sd - 17 - 1.5 * jag)) * (jag > -2))[..., None]); c[I] = u
        for h in heads:
            dx = np.abs((xs - h.xc + W / 2) % W - W / 2); k = np.nonzero(dx < h.reach * F / h.D[0] + 4)[0]
            if not len(k): continue
            d = np.geomspace(h.D[0], h.D[1], 1500 if SS == 2 else 900).astype(f32); xk = xs[k]; E = march(h.h, xk % W, d, ys, hz); X, Yp = np.meshgrid(xk % W, ys); ok = np.isfinite(E); Dk = np.where(ok, E, 1.).astype(f32); Y = EYE - (Yp - hz) * Dk / F + SEA; ok &= Y > .4
            if not ok.any(): continue
            r0 = np.nonzero(ok.any(1))[0]; sl = slice(r0[0], r0[-1] + 1); X, Dk, Y, ok, E, Yp = X[sl], Dk[sl], Y[sl], ok[sl], E[sl], Yp[sl]; h0, n = normals(h.h, X, Dk, 1.6 * h.res); sd = h.at(X, Dk)
            rc, lit = rock(X, Y, n, h.bed); cap = ss(-1, 1, sd - h.high * h.lean * .55 * (1. + .10 * ring(X, 700, 61) + .16 * ring(X, 160, 62)) + 2) * (n[1] > .55); gr, _ = grass(X, Dk, Yp - hz, n, th=(.70, .82)); ledge = (n[1] > .80) * (cap < .5)
            gl = np.where(lit[..., None] > .5, C('#8fb45c'), C('#5e8a4c')); rc = mix(rc, gl, (ledge * (ring(X, 260, 63) > -.35) * .85)[..., None]); u = mix(rc, gr, cap[..., None])
            ln = edges(np.where(ok, E, np.inf)); u = mix(u, C('#3c4356'), (ln * .55)[..., None]); tide = ss(7, 5, Y + 2 * ring(X, 900, 64)); u = u * (1 - .22 * tide)[..., None]
            u = mix(u, AIR, (1 - np.exp(-Dk / 6500.))[..., None]); al = ok.astype(f32)
            if h.arch is not None:
                for (ax, aw, ah, sk) in h.arch:             # a see-through opening, with the thickness of the rock on its shaded side
                    wx = X + 5 * lat((X / W) % 1, Y / 9., 300, 71) + 2.5 * lat((X / W) % 1, Y / 4., 900, 72); hole = lambda o: (np.abs((wx - ax - o - W / 2) % W - W / 2) < aw / 2 * np.sqrt(np.clip(1 - (np.clip(Y, 0, None) / ah) ** 2.4, 0, 1))) & (Y < ah)
                    a0, a1 = hole(0), hole(sk); u = np.where(a0[..., None], C('#565269') * (1 - .10 * (np.floor(Y / 6) % 2))[..., None], u); u = np.where((hole(-2.2) & ~a0)[..., None], C('#4a4860'), u); al = al * (1 - (a0 & a1))
            I = (sl, k); base = c[sl][:, k]; cv = cover[sl][:, k]; u = base * (1 - al[..., None]) + u * al[..., None]
            c[sl.start:sl.stop, k[0]:k[-1] + 1] = u if k[-1] - k[0] + 1 == len(k) else c[sl.start:sl.stop, k[0]:k[-1] + 1]; cover[sl.start:sl.stop, k[0]:k[-1] + 1] = np.maximum(cv, al)
        return c, cover
    return paint, top

# ------------------------------------------------------------------ the meadow
class Meadow:
    """near ground. brow(x) = distance at which the turf ends; bites = coves cut into it"""
    def __init__(s, hz, brow, bites=(), relief=1., cycles=2, seed=0, track=None, flat=(120, 260), clouds=.42, deep=SEA): s.__dict__.update(locals()); s.sd_seed = seed
    def sd(s, x, D):
        v = (s.brow(x) - D) * .8
        for b in s.bites: v = np.minimum(v, b.at(x, D))
        return v
    def h(s, x, D):
        k = ss(s.flat[0], s.flat[1], D) * .88 + .12; g = ground(x, D, 230., 260., 81 + s.seed) * 11 + ground(x, D, 90., 110., 82 + s.seed) * 3.4 + ground(x, D, 36., 44., 83 + s.seed) * .8; h = g * k * s.relief; h = h * ss(0, 150, s.brow(x) - D + 20)
        return h - (s.deep + h) * (1 - cliff(s.sd(x, D) + s.deep * .176, s.deep) / s.deep)
    def xt(s, D):
        """centre column of the track"""
        x0, sway, run = s.track; return x0 + run * np.log(D / 200.) + sway * np.sin(np.log(D / 70.) * 3.1) * (.6 + .4 * np.cos(D / 90.))
    def paint(s, xs, ys):
        hz = s.hz; d = np.geomspace(38, 1500, 2400 if SS == 2 else 1300).astype(f32); E = march(s.h, xs % W, d, ys, hz); X, Yp = np.meshgrid(xs % W, ys); ok = np.isfinite(E); D = np.where(ok, E, 1000.).astype(f32); r = Yp - hz; Y = EYE - r * D / F
        h0, n = normals(s.h, X, D, .8); sd = s.sd(X, D); steep = np.maximum(ss(.72, .62, n[1]) * (sd < 8), ss(.6, -.4, sd)); ok &= Y > -s.deep + .3
        c, sh = grass(X, D, r, n); fx = D < 420
        # drifts of small flowers
        dr = ground(X, D, 34., 42., 91) + .4 * ground(X, D, 9., 13., 92); on = ss(.50, .62, dr); sp = fine(X, D, r, .75, 1.3, 93, 1.3); hue = ground(X, D, 120., 150., 94)[..., None]; fc = np.where(hue > .15, C('#f0e6a0'), np.where(hue > -.25, C('#f2f1e6'), C('#cfa9c6'))); c = mix(c, fc, (on * (.10 + .22 * ss(230, 420, D)))[..., None])
        # worn earth and the farm track
        if s.track:
            off = ((X - s.xt(D) + W / 2) % W - W / 2) * D / F + .5 * fine(X, D, r, 3., 5., 95); w = 2.1; t = ss(w + .35, w, np.abs(off)); mid = ss(.55, .35, np.abs(off)) * .7; tc = np.where((off > .8)[..., None], C('#b69a6c'), C('#cbb283')); c = mix(c, tc, (t * (1 - mid) * (D < 900))[..., None]); c = mix(c, C('#557f3e'), (ss(w + 1.1, w + .4, off) * ss(w - .2, w + .3, off) * .6)[..., None])
        # shadows of clouds lie over it all
        cs = ground(X, D, 260., 330., 96 + s.seed) + .35 * ground(X, D, 70., 90., 97) + .06 * fine(X, D, r, 6., 9., 98); c = c * mix(np.ones(3, f32), np.array([.74, .82, .90], f32), ss(s.clouds, s.clouds + .035, cs)[..., None])
        # the turf breaks off into rock
        rc, lit = rock(X, Y + s.deep, n, 7., .45); c = mix(c, rc, steep[..., None]); lip = (sd > 0) * (sd < 3.2 + 1.2 * ring(X, 900, 65)) * (1 - steep); c = mix(c, C('#c2c07c'), (lip * .5)[..., None])
        ln = edges(np.where(ok, E, np.inf)); c = mix(c, C('#36463f'), (ln * .5)[..., None]); c = mix(c, AIR, (1 - np.exp(-np.maximum(D - 120, 0) / 3600.))[..., None])
        s.last = None; return c, ok.astype(f32)
    def row(s, x, D): x = np.asarray(x, f32) % W; D = np.asarray(D, f32); return s.hz + F * (EYE - s.h(x, D)) / D
    def seen(s, x, D):
        """is the ground at this spot in view, or behind a rise"""
        x = np.atleast_1d(np.asarray(x, f32)) % W; D = np.broadcast_to(np.asarray(D, f32), x.shape); t = np.linspace(.25, .985, 90, dtype=f32)[:, None]; q = D[None] * t; a = (EYE - s.h(np.broadcast_to(x, q.shape), q)) / q; return ((a.min(0) > (EYE - s.h(x, D)) / D - .0012) & (s.sd(x, D) > 2))

class Pen:
    """small drawn things set down on the ground, wrapping"""
    def __init__(s, H): s.s = skia.Surface(W, H); s.c = s.s.getCanvas(); s.c.clear(skia.ColorTRANSPARENT)
    def poly(s, P, col, a=1.):
        P = [(float(x), float(y)) for x, y in P]; lo, hi = min(p[0] for p in P), max(p[0] for p in P); pt = skia.Paint(Color4f=skia.Color4f(*(float(v) / 255 for v in col), a), AntiAlias=True)
        for dx in (-W, 0, W):
            if hi + dx < 0 or lo + dx > W: continue
            p = skia.Path(); p.addPoly([skia.Point(x + dx, y) for x, y in P], True); s.c.drawPath(p, pt)
    def line(s, P, w, col, a=1.):
        for dx in (-W, 0, W):
            p = skia.Path(); p.addPoly([skia.Point(float(x) + dx, float(y)) for x, y in P], False); s.c.drawPath(p, skia.Paint(Color4f=skia.Color4f(*(float(v) / 255 for v in col), a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=float(w), StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
    def rgba(s): return s.s.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).astype(f32)
def airy(col, D): return mix(np.asarray(col, f32), AIR, 1 - math.exp(-max(0, D - 120) / 3600.))

def wall(p, m, xy, seed, high=1.5):
    """dry stone: a pale coping, a darker face with odd stones, its own thin shadow; it has gaps where it has fallen"""
    R = random.Random(seed); x = np.array([q[0] for q in xy], float); D = np.array([q[1] for q in xy], float); X = x * 1.; L = np.r_[0, np.cumsum(np.hypot(np.diff(X) * D[1:] / F, np.diff(D)))]; n = int(L[-1] / 1.1)
    t = np.linspace(0, L[-1], n); x = np.interp(t, L, x); D = np.interp(t, L, D); g = np.random.default_rng(seed); k = np.interp(np.arange(n), np.arange(0, n + 12, 12), g.random(len(np.arange(0, n + 12, 12)))); gap = np.interp(np.arange(n), np.arange(0, n + 40, 40), g.random(len(np.arange(0, n + 40, 40)))) < .16
    y = m.row(x, D); ok = m.seen(x, D) & ~gap; px = F / D; hh = high * px * (.8 + .4 * k) * np.interp(np.arange(n), np.arange(n), 1 + .12 * (g.random(n) - .5))
    for i in range(n - 1):
        if not (ok[i] and ok[i + 1]): continue
        a, b = (x[i], y[i]), (x[i + 1], y[i + 1]); e = .35 if px[i] < 9 else 0
        sh = .9 * px[i]; p.poly([a, b, (b[0] + sh * .9, b[1] - sh * .02 + 1), (a[0] + sh * .9, a[1] + 1.5)], airy(C('#4c7440'), D[i]), .75)
        lit = b[0] - a[0] > 0 or True; f = C('#8f8b88') * (.86 + .22 * g.random()); p.poly([(a[0] - e, a[1] + .6), (b[0] + e, b[1] + .6), (b[0] + e, b[1] - hh[i + 1]), (a[0] - e, a[1] - hh[i])], airy(f, D[i])); q = .30
        p.poly([(a[0] - e, a[1] - hh[i] * (1 - q)), (b[0] + e, b[1] - hh[i + 1] * (1 - q)), (b[0] + e, b[1] - hh[i + 1] - .5), (a[0] - e, a[1] - hh[i] - .5)], airy(C('#d6d1c4') * (.94 + .08 * g.random()), D[i]))
def stone(p, m, x, D, w, R):
    """a boulder: five or six flat faces in two tones"""
    if not m.seen(x, D)[0]: return
    y = float(m.row(x, D)); u = w * F / D; h = u * R.uniform(.34, .56); j = lambda a: a * R.uniform(.82, 1.15); f = 1 if R.random() < .5 else -1
    p.poly([(x - .42 * u, y + .02 * u), (x + .5 * u, y - .12 * h), (x + j(1.15) * u, y + .02 * h), (x + .7 * u, y + .16 * h), (x - .1 * u, y + .15 * h)], airy(C('#4c7440'), D), .8)
    B = [(-.5 * u, .02 * h), (-j(.49) * u, -j(.52) * h), (-j(.27) * u, -j(.94) * h), (j(.19) * u, -j(1.) * h), (j(.44) * u, -j(.72) * h), (.53 * u, -j(.25) * h), (.46 * u, .06 * h), (0, .12 * h)]; B = [(x + a, y + b) for a, b in B]; k = B[3]; mid = (x + j(.14) * u, y - j(.62) * h)
    p.poly(B, airy(C('#c9c3b5'), D)); p.poly([k, B[4], B[5], B[6], B[7], mid], airy(C('#837f8c'), D)); p.poly([B[2], k, mid, (x - .30 * u, y - .66 * h)], airy(C('#dcd7c9'), D))
    if u > 12: p.line(B + [B[0]], max(.8, u * .018), airy(np.array(INK), D), .55)
def cottage(p, m, x, D, R, w=11.):
    if not m.seen(x, D)[0]: return
    y = float(m.row(x, D)) + 1; k = F / D; q = lambda a, b: (x + a * k, y - b * k); w2 = w / 2; e = 3.2; r = 6.2; s = 3.4
    p.poly([q(-w2, 0), q(w2 + s, 0), q(w2 + s + 6, -.4), q(w2, -1.)], airy(C('#4c7440'), D), .8); p.poly([q(-w2, 0), q(w2, 0), q(w2, e), q(-w2, e)], airy(C('#f3efe4'), D)); p.poly([q(w2, 0), q(w2 + s, .5), q(w2 + s, e + .2), q(w2 + s * .5, r), q(w2, e)], airy(C('#a9aab9'), D))
    p.poly([q(-w2 - .3, e - .2), q(w2 + .1, e - .2), q(w2 + s * .5, r), q(-w2 + s * .5, r)], airy(C('#6d7585'), D)); p.poly([q(-w2 - .3, e - .2), q(w2 + .1, e - .2), q(w2 + .1, e + .15), q(-w2 - .3, e + .15)], airy(C('#525a6b'), D))
    for a in (-w2 + 1.8, w2 - .4): p.poly([q(a, r - .5), q(a + 1.1, r - .5), q(a + 1.1, r + 1.4), q(a, r + 1.4)], airy(C('#cfc6b6'), D)); p.poly([q(a + .7, r - .5), q(a + 1.1, r - .5), q(a + 1.1, r + 1.4), q(a + .7, r + 1.4)], airy(C('#8a8797'), D))
    for a in (-w2 + 1.6, -.3, w2 - 2.4): p.poly([q(a, .9 if abs(a + .3) > .1 else 0), q(a + 1, .9 if abs(a + .3) > .1 else 0), q(a + 1, 2.2), q(a, 2.2)], airy(C('#4d5a6e'), D))
def lighthouse(p, m, x, D, tall=34.):
    y = float(m.row(x, D)) + 1; k = F / D; q = lambda a, b: (x + a * k, y - b * k); b, t = 4.6, 2.9; T = tall
    p.poly([q(-b, 0), q(b, 0), q(b + 16, -1.), q(b + 10, -2.4)], airy(C('#4c7440'), D), .8)
    p.poly([q(4, 0), q(17, 0), q(17, 3.4), q(4, 3.4)], airy(C('#efeadf'), D)); p.poly([q(3.5, 3.2), q(17.5, 3.2), q(15.8, 5.8), q(5, 5.8)], airy(C('#6d7585'), D))
    p.poly([q(-b, -.3), q(b, -.3), q(t, T), q(-t, T)], airy(C('#f8f6ee'), D)); p.poly([q(b * .25, -.3), q(b, -.3), q(t, T), q(t * .25, T)], airy(C('#b7bdcd'), D))
    p.poly([q(-t - .9, T), q(t + .9, T), q(t + .9, T + .9), q(-t - .9, T + .9)], airy(C('#4c5768'), D)); p.poly([q(-1.9, T + .9), q(1.9, T + .9), q(1.9, T + 4.2), q(-1.9, T + 4.2)], airy(C('#dfeef0'), D)); p.poly([q(.5, T + .9), q(1.9, T + .9), q(1.9, T + 4.2), q(.5, T + 4.2)], airy(C('#8ea6b6'), D))
    for a in (-1.9, -.6, .7, 1.8): p.line([q(a, T + .9), q(a, T + 4.2)], .18 * k, airy(C('#4c5768'), D))
    p.poly([q(-2.5, T + 4.1), q(2.5, T + 4.1), q(1.2, T + 5.8), q(0, T + 7), q(-1.2, T + 5.8)], airy(C('#56647a'), D))
    for v in (8, 17, 26): p.poly([q(-1.3, v), q(-.3, v), q(-.3, v + 1.7), q(-1.3, v + 1.7)], airy(C('#5d6b80'), D))
    p.line([q(-b, 0), q(-t, T)], max(.8, .16 * k), airy(np.array(INK), D), .5); p.line([q(b, 0), q(t, T)], max(.8, .16 * k), airy(np.array(INK), D), .5)

def sward(p, m, seed, tufts=15000, flowers=26000):
    """single tufts and flower heads, sown in drifts; each is about its true size"""
    g = np.random.default_rng(seed); n = tufts; D = 1 / (1 / 330. + (1 / 72. - 1 / 330.) * g.random(n)); x = g.random(n) * W; k = ground(x.astype(f32), D.astype(f32), 26., 34., 191) + .5 * ground(x.astype(f32), D.astype(f32), 7., 9., 192); q = k > .05; x, D, k = x[q], D[q], k[q]; y = m.row(x, D); ok = m.seen(x, D) & (m.sd(x.astype(f32), D.astype(f32)) > 5)
    if m.track: ok &= np.abs((x - m.xt(D) + W / 2) % W - W / 2) * D / F > 3
    P = {}
    for i in np.nonzero(ok)[0]:
        u = F / D[i] * g.uniform(.35, .75); c = int(g.random() * 3); a = P.setdefault((c, int(D[i] / 60)), skia.Path())
        for o, h in ((-.45, .7), (0, 1.), (.4, .62)): bx = x[i] + o * u; tx = bx + o * u * .7 + .18 * u; a.moveTo(bx - .10 * u, y[i]); a.lineTo(tx, y[i] - h * u); a.lineTo(bx + .10 * u, y[i]); a.close()
    n = flowers; D2 = 1 / (1 / 420. + (1 / 72. - 1 / 420.) * g.random(n)); x2 = g.random(n) * W; X, E = x2.astype(f32), D2.astype(f32); dr = ground(X, E, 34., 42., 91) + .4 * ground(X, E, 9., 13., 92); q = dr > .50 + .25 * g.random(n) - .1; X, E = X[q], E[q]; hue = ground(X, E, 120., 150., 94); ok = m.seen(X, E); y2 = m.row(X, E)
    for i in np.nonzero(ok)[0]: c = 5 if hue[i] > .15 else 6 if hue[i] > -.25 else 7; P.setdefault((c, int(E[i] / 60)), skia.Path()).addCircle(float(X[i]), float(y2[i]), float(max(.8, F / E[i] * g.uniform(.07, .13))))
    pal = {0: '#527c42', 1: '#a9c377', 2: '#6a9450', 5: '#efe39a', 6: '#f4f3ea', 7: '#c79fc4'}
    for (c, b), a in sorted(P.items(), key=lambda t: -t[0][1]): p.c.drawPath(a, skia.Paint(Color4f=skia.Color4f(*(float(v) / 255 for v in airy(C(pal[c]), b * 60 + 30)), .75 if c < 3 else .95), AntiAlias=True))
def drawn(m, H, seed, walls=(), stones=60, houses=(), light=None, sown=1.):
    p = Pen(H); R = random.Random(seed); J = []; sward(p, m, seed, int(15000 * sown), int(26000 * sown))
    for i, w in enumerate(walls): J.append((max(q[1] for q in w), lambda w=w, i=i: wall(p, m, w, seed * 31 + i)))
    for i in range(stones):                                  # loose families of stones, most of them small
        x = R.uniform(0, W); D = 85 * (6.5 ** R.random())
        for j in range(R.choice((1, 2, 3, 5))): a, b, c = x + R.gauss(0, 7) * F / D, D + R.gauss(0, 7), R.uniform(.5, 1.3) * (1.8 if j == 0 else .8); J.append((b, lambda a=a, b=b, c=c: stone(p, m, a, b, c, R)))
    for x, D, w in houses: J.append((D, lambda x=x, D=D, w=w: cottage(p, m, x, D, R, w)))
    if light: J.append((light[1], lambda: lighthouse(p, m, *light)))
    for _, f in sorted(J, key=lambda q: -q[0]): f()
    return p.rgba()

# ------------------------------------------------------------------ assembly
MUTED = ('g_cove', 'g_track')                               # painted quieter in the plate itself; the other views are graded in film.py
def quiet(a, name):
    """greyer, a softer range of values, a little out of focus, so the figures own the frame"""
    if name not in MUTED: return a
    a = a.astype(f32); al = a[..., 3:] / 255 if a.shape[2] == 4 else np.ones(a.shape[:2] + (1,), f32); c = a[..., :3]; l = c @ np.array([.3, .59, .11], f32); c = l[..., None] + (c - l[..., None]) * .75; c = 168 + (c - 168) * .80 + np.array([1, 3, 5], f32)
    p = np.dstack([c * al, al]); p = cv2.GaussianBlur(np.concatenate([p[:, -8:], p, p[:, :8]], 1), (0, 0), 1.3)[:, 8:-8]; k = p[..., 3:]; c = p[..., :3] / np.maximum(k, 1e-4)
    return np.dstack([c, k * 255]) if a.shape[2] == 4 else np.clip(c, 0, 255).astype(np.uint8)
def put(dst, data, params):
    """whole file or nothing: readers never see a half-written plate"""
    tmp = os.path.join(os.path.dirname(dst), '.tmp_%d_' % os.getpid() + os.path.basename(dst)); assert cv2.imwrite(tmp, data, params); os.replace(tmp, dst)
def png(dst, a):
    a = np.clip(a, 0, 255).astype(np.uint8); clear = a[..., 3] == 0; rgb = a[..., :3].copy(); rgb[clear] = 0        # bleed colour into clear pixels: no dark fringe when resized
    for _ in range(4): grown = cv2.dilate(rgb, np.ones((3, 3), np.uint8)); empty = clear & (rgb.max(2) == 0); rgb[empty] = grown[empty]
    put(dst, np.dstack([rgb[..., ::-1], a[..., 3]]), [cv2.IMWRITE_PNG_COMPRESSION, 3])
def brush(a, seed, k=1.):
    """a breath of unevenness in the paint"""
    g = np.random.default_rng(seed); H = a.shape[0]; t = np.zeros((H, W), f32)
    for cx, cy, q in ((230, 46, .012), (64, 12, .010)):
        n = g.random((H // cy + 3, W // cx)).astype(f32) * 2 - 1; n = np.concatenate([n[:, -2:], n, n[:, :2]], 1); b = cv2.resize(n, (int(n.shape[1] * W / (n.shape[1] - 4)), H), interpolation=cv2.INTER_CUBIC); o = (b.shape[1] - W) // 2; t += b[:, o:o + W] * q * k
    a[..., :3] *= (1 + t)[..., None]; return a
def over(a, b):
    """b laid on a, both straight RGBA with alpha 0..1"""
    k = b[..., 3:]; al = k + a[..., 3:] * (1 - k); return np.dstack([(b[..., :3] * k + a[..., :3] * a[..., 3:] * (1 - k)) / np.maximum(al, 1e-4), al])
def full(part, top, H): o = np.zeros((H, W, 4), f32); o[top:top + len(part)] = part; return o
def store(name, H, hz):
    j = os.path.join(TEX, 'h_plates.json'); d = json.load(open(j)) if os.path.exists(j) else {}; d[name] = {'horizon': round(hz / H, 5), 'size': [W, H]}
    with open(j + '.tmp', 'w') as fh: json.dump(d, fh, indent=1)
    os.replace(j + '.tmp', j)


def brow(base, amp, seed, n=9, lo=0): return lambda x: base * (1 + amp * ring(x, n, seed) + amp * .35 * ring(x, n * 3 + 1, seed + 1) + .003 * ring(x, 160, seed + 2))
def wl(*q): return list(q)
def view(name):
    """horizon, headlands, meadow and the small things on it. Places are (plate column, metres away)"""
    H, hz = 2400, 1253; front = None
    # cliffs of three kinds: long down with a sheer face, a high block, low skerries
    down = lambda x, D, w, high, seed, **k: Head(x, [(x - w * .55, D + 60), (x - w * .30, D - 60), (x + w * .10, D - 20), (x + w * .42, D + 90), (x + w * .60, D + 420), (x - w * .1, D + 700), (x - w * .6, D + 380)], high, seed, **k)
    block = lambda x, D, w, high, seed, **k: Head(x, [(x - w * .5, D + 40), (x - w * .34, D - 50), (x - w * .08, D - 10), (x + .05 * w, D - 70), (x + w * .30, D - 20), (x + w * .5, D + 120), (x + w * .44, D + 330), (x - w * .4, D + 330)], high, seed, **k)
    stack = lambda x, D, w, high, seed, **k: Head(x, [(x - w * .95, D + 6), (x - w * .45, D - 24), (x + w * .1, D - 16), (x + w * .5, D - 20), (x + w * 1.0, D + 14), (x + w * .6, D + 60), (x - w * .7, D + 55)], high * .72, seed, zig=(5, 16), lean=.22, res=.5, tilt=((-1, 1)[seed % 2] * .55, 0), **k)
    if name == 'g_meadow':
        heads = [down(900, 3400, 1000, 210, 1, tilt=(.05, 0)), block(2350, 5200, 700, 250, 2), down(4150, 2600, 1150, 230, 3, tilt=(-.035, 0)), stack(3420, 2500, 60, 120, 4), block(5500, 4300, 620, 230, 5)]
        m = Meadow(hz, brow(760, .22, 11), track=(1500, 260, 520), seed=0)
        walls = [wl((-200, 520), (260, 430), (700, 395), (1180, 400), (1700, 455), (2300, 560)), wl((700, 395), (620, 300), (480, 245)), wl((1700, 455), (1840, 330), (2080, 262), (2420, 228), (2900, 236), (3350, 285), (3650, 370), (3780, 520)), wl((3350, 285), (3900, 268), (4500, 300), (5000, 372), (5250, 480)), wl((4500, 300), (4640, 232), (4860, 196)), wl((2420, 228), (2380, 330), (2540, 470))]
        small = dict(walls=walls, stones=46, houses=[(820, 455, 12), (985, 480, 9), (690, 500, 10), (4720, 520, 11), (4610, 545, 9)], light=(2790, 640, 34.))
    elif name == 'g_coast':
        heads = [down(650, 2000, 1150, 250, 21, tilt=(-.045, 0)), block(2050, 3600, 700, 260, 22), stack(1560, 1500, 70, 150, 23), down(3300, 1750, 1100, 240, 24, tilt=(.05, 0)), stack(2490, 1420, 90, 120, 25), stack(2380, 1500, 46, 70, 26), block(4750, 2300, 900, 280, 27), down(5500, 5200, 800, 300, 28), stack(4140, 1900, 60, 110, 29)]
        m = Meadow(hz, brow(470, .26, 31, 7), track=(4300, 200, -420), seed=3)
        walls = [wl((3500, 520), (3700, 360), (4100, 290), (4700, 262), (5300, 290), (5800, 350), (6200, 420)), wl((4700, 262), (4760, 340), (4900, 440)), wl((900, 400), (1300, 300), (1900, 255), (2500, 262), (2900, 320)), wl((1900, 255), (1820, 200), (1600, 168))]
        small = dict(walls=walls, stones=56, houses=[(5060, 395, 11), (5190, 410, 8)], light=(1180, 400, 32.))
    elif name == 'g_edge':
        # turf from column 0 to about 2900; the edge runs from the brow down to the bottom of the picture; the far wall of the gulf is at 5000
        P = lambda *q: [(x, 95200. / r) for x, r in q]
        bite = Coast(3700, P((2470, 62), (2640, 118), (2770, 190), (2860, 262), (3010, 330), (3060, 470), (3230, 640), (3300, 900), (3420, 1500), (4700, 1500), (4760, 900), (4900, 560), (4960, 400), (5120, 300), (5180, 210), (5260, 130), (5360, 62)) , 1., (5, 17), 41, True, 60)
        P2 = bite; m = Meadow(hz, brow(820, .10, 41), bites=(P2,), track=(1250, 220, 300), seed=5, relief=.9)
        heads = [down(420, 2700, 1000, 230, 42), block(2700, 4600, 700, 300, 43), down(3700, 2300, 1000, 260, 44, tilt=(-.04, 0)), stack(4320, 1700, 80, 150, 45), stack(3080, 1900, 60, 100, 46), block(5250, 3600, 800, 280, 47)]
        walls = [wl((-300, 420), (200, 330), (800, 285), (1400, 300), (1900, 370), (2150, 520)), wl((800, 285), (760, 215), (600, 172)), wl((5450, 330), (5700, 380), (6050, 460))]
        small = dict(walls=walls, stones=50, houses=[(420, 430, 10)], light=(1720, 640, 34.))
    elif name == 'g_low':
        H, hz = 2400, 1920; heads = [down(1100, 2100, 1200, 290, 61, tilt=(.05, 0)), block(2900, 4200, 800, 300, 62), down(4500, 1900, 1200, 270, 63, tilt=(-.05, 0)), stack(3720, 1800, 70, 160, 64)]
        m = Meadow(hz, brow(560, .22, 61), track=(2500, 200, 300), seed=7); walls = [wl((-100, 420), (500, 320), (1200, 280), (2000, 300), (2500, 400)), wl((3000, 400), (3500, 290), (4200, 262), (5000, 300), (5500, 400)), wl((1200, 280), (1150, 330), (1240, 450))]
        small = dict(walls=walls, stones=46, houses=[(1700, 420, 11), (1850, 440, 8)], light=(5380, 520, 34.))
    elif name == 'g_cove':
        heads = [down(500, 1500, 1200, 250, 71, tilt=(-.05, 0)), Head(1900, [(1430, 1560), (1560, 1500), (1850, 1520), (2150, 1500), (2330, 1540), (2360, 1600), (1900, 1640), (1450, 1660)], 190, 72, zig=(8, 26), lean=.16, res=.6, arch=((2010, 250, 96, -26), (1660, 90, 52, -14))), stack(2560, 1430, 90, 150, 73), stack(2700, 1500, 60, 96, 74),
                 block(3150, 3800, 800, 270, 75), down(3900, 1650, 900, 280, 76, tilt=(.05, 0)), stack(3310, 1350, 70, 110, 77), Head(5050, [(4650, 1700), (4800, 1640), (5100, 1660), (5400, 1690), (5420, 1760), (5000, 1800), (4660, 1790)], 170, 78, zig=(8, 26), lean=.16, res=.6, arch=((4920, 210, 84, 24),)), stack(4480, 1500, 60, 130, 79)]
        m = Meadow(hz, lambda x: 430 * (1 + .18 * np.cos(x / W * 4 * math.pi + .6) + .10 * ring(x, 11, 71) + .003 * ring(x, 90, 72)), track=(3100, 160, -300), seed=9, cycles=2)
        walls = [wl((2600, 400), (2900, 300), (3500, 262), (4100, 300), (4400, 380)), wl((5300, 420), (5700, 300), (6200, 260), (6700, 300), (7000, 380)), wl((3500, 262), (3440, 200), (3200, 160))]
        small = dict(walls=walls, stones=60, houses=[(5960, 370, 11), (6090, 385, 8)], light=None)
    elif name == 'g_track':
        H, hz = 2160, 972; heads = [down(700, 2100, 1100, 240, 81, tilt=(.05, 0)), block(2400, 3900, 800, 270, 82), down(3900, 1900, 1200, 260, 83, tilt=(-.05, 0)), stack(3050, 1700, 70, 140, 84), block(5350, 3000, 700, 260, 85)]
        m = Meadow(hz, brow(640, .16, 81), track=None, seed=11, relief=.8)
        # long walls along the way read as speed lines when the picture slides
        walls = [wl(*[(x, 330 + 60 * math.sin(x / W * 4 * math.pi) + 25 * math.sin(x / W * 14 * math.pi + 1)) for x in range(0, W + 1, 120)]), wl(*[(x, 205 + 16 * math.sin(x / W * 6 * math.pi + 2)) for x in range(0, W + 1, 120)])] + [wl((x, 205), (x + 60, 260), (x + 30, 320)) for x in (500, 1750, 2700, 4000, 5100)]
        small = dict(walls=walls, stones=70, houses=[(1200, 420, 11), (1330, 440, 8), (3500, 450, 11), (4700, 430, 10)], light=(2200, 520, 34.))
    return H, hz, heads, m, small, walls

def sea_view(name, out, tick):
    """the open sea, for a long fall. far: water to the bottom edge, only small distant land. near: a great cliff at the left with its surf, and nearer water"""
    H, hz = 2400, 1253; down = lambda x, D, w, high, seed: Head(x, [(x - w * .55, D + 200), (x - w * .30, D - 60), (x + w * .10, D - 20), (x + w * .42, D + 200), (x + w * .60, D + 900), (x - w * .1, D + 1500), (x - w * .6, D + 900)], high, seed, res=2., zig=(30, 80))
    parts = os.environ.get('PARTS', 'sky,far,near').split(',')
    if 'sky' in parts: put(out('sky.jpg'), sky(name, H, hz)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94]); tick('sky')
    for part, heads, ramp in (('far', [down(900, 8200, 520, 210, 91), down(2700, 9500, 420, 250, 92), down(4300, 7600, 560, 190, 93), down(5350, 10500, 300, 260, 94)], None),
                              ('near', [Head(500, [(-700, 1150), (-380, 640), (60, 500), (520, 470), (900, 520), (1240, 640), (1500, 900), (1620, 1400), (400, 1700), (-500, 1600)], 330, 95, zig=(9, 72), bed=11.), Head(1500, [(1390, 560), (1470, 540), (1590, 552), (1620, 590), (1500, 620), (1400, 600)], 120, 96, zig=(5, 14), lean=.12, res=.5), Head(1790, [(1740, 600), (1790, 590), (1850, 600), (1840, 625), (1760, 630)], 52, 97, zig=(4, 10), lean=.14, res=.5)], (300, 430))):
        if part not in parts: continue
        paint, top = farlayer(hz, heads, ramp, 1253 if ramp else 760); a = brush(panorama(paint, top, H), 5, .7); a[..., 3] *= 255; png(out(part + '.png'), full(a, top, H)); tick(part)
    png(out('front.png'), np.zeros((H, W, 4), f32)); store(name, H, hz); tick('done')

def run(name):
    import time; t = time.time(); out = lambda s: os.path.join(TEX, f'h_{name}_{s}'); tick = lambda s: print(name, s, round(time.time() - t), 's', flush=True)
    if name == 'g_sea': return sea_view(name, out, tick)
    H, hz, heads, m, small, _ = view(name); parts = os.environ.get('PARTS', 'sky,far,near').split(',')
    if 'sky' in parts: put(out('sky.jpg'), quiet(sky(name, H, hz), name)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94]); tick('sky')
    if 'far' in parts:
        paint, top = farlayer(hz, heads); top = max(0, top); a = brush(panorama(paint, top, H), 5, .7); a[..., 3] *= 255; png(out('far.png'), quiet(full(a, top, H), name)); tick('far')
    if 'near' in parts:
        top = hz - 60; a = panorama(m.paint, top, H); b = drawn(m, H, 100 + len(name), sown=.3 if name in MUTED else 1., **small)[top:]; b[..., 3] /= 255; a = brush(over(a, b), 6); a[..., 3] *= 255; png(out('near.png'), quiet(full(a, top, H), name)); tick('near')
    f = out('front.png'); png(f, np.zeros((H, W, 4), f32)); store(name, H, hz); tick('done')

if __name__ == '__main__':
    for n in sys.argv[1:] or ('g_meadow', 'g_coast', 'g_edge', 'g_low', 'g_cove', 'g_sea', 'g_track'): run(n)
