"""Story panels for WEREWOLF, cut like a medieval woodblock: ink, bone paper, one red.

Run from the repo root:  python3 art/panels.py [name ...]

Tone never comes from grey. A shape has a field (which way the gouge travels) and a darkness;
lines swell where it is dark and thin to nothing where it is lit, as carved hatching does.
"""
import math, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import OUT
from scenery import Can, limbs, pnoise, tree

INK, PAPER, RED = 0, 1, 2
COL = np.array([(20, 15, 18), (233, 221, 190), (178, 30, 28)], np.uint8)
W, H = 320, 240
TAU = math.tau


class Cut:
    def __init__(s, seed=0, light=(.3, -.95), ground=PAPER):
        s.c = Can(W, H, seed=seed)
        s.v = np.full((H, W), ground, np.uint8)
        s.X, s.Y = s.c.X + .5, s.c.Y + .5
        n = math.hypot(*light)
        s.light = (light[0] / n, light[1] / n)
        s.wob = (pnoise(H, W, 11, seed + 5) - .5) * 5
        s.grain = (pnoise(H, W, 3, seed + 9) - .5)
        s.g = np.random.default_rng(seed)

    # masks
    def poly(s, *p): return s.c.poly(list(p))
    def ell(s, *a): return s.c.ell(*a)
    def rect(s, *a): return s.c.rect(*a)
    def cap(s, *a): return s.c.cap(*a)
    def arch(s, *a): return s.c.arch(*a)

    def grow(s, m, n=1):
        for i in range(n):
            m = m | s.c.sh(m, 1, 0) | s.c.sh(m, -1, 0) | s.c.sh(m, 0, 1) | s.c.sh(m, 0, -1)
        return m

    def shrink(s, m, n=1):
        return ~s.grow(~m, n)

    # marks
    def put(s, m, col=INK):
        s.v[m] = col
        return m

    def hatch(s, m, field, dark, per=4.0, fg=INK, bg=PAPER, wob=1.0):
        f = ((field + s.wob * wob) / per) % 1
        d = np.asarray(dark, float) + s.grain * .22
        d = np.where(d < .13, -1, np.where(d > .93, 2, d))
        s.v[m] = bg
        s.v[m & (np.abs(f * 2 - 1) < d)] = fg
        return m

    def key(s, m, t=1, col=INK, halo=0, hcol=PAPER):
        """Black key line inside the shape, optional cut-away line around it."""
        if halo:
            s.v[s.grow(m, halo) & ~m] = hcol
        s.v[m & ~s.shrink(m, t)] = col
        return m

    def shape(s, pts, field, dark, per=4.0, halo=1, hcol=PAPER, key=1, fg=INK, bg=PAPER, wob=1.0):
        m = s.poly(*pts) if isinstance(pts, (list, tuple)) else pts
        s.hatch(m, field, dark, per, fg, bg, wob)
        return s.key(m, key, INK, halo, hcol)

    def limb(s, pts, rad, base=.45, per=3.6, halo=1, hcol=PAPER, key=1, along=False, k=.55, fg=INK, bg=PAPER, bow=.8):
        """A rounded form with cross-contour hatching (or along the grain)."""
        best, A, N, NX, NY, R = np.full((H, W), 9.0), np.zeros((H, W)), np.zeros((H, W)), np.zeros((H, W)), np.zeros((H, W)), np.ones((H, W))
        run = 0
        for (a, b), (r0, r1) in zip(zip(pts, pts[1:]), zip(rad, rad[1:])):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) + 1e-6
            t = ((s.X - a[0]) * dx + (s.Y - a[1]) * dy) / L / L
            tc = np.clip(t, 0, 1)
            ex, ey = s.X - a[0] - tc * dx, s.Y - a[1] - tc * dy
            r = r0 + (r1 - r0) * tc
            q = np.hypot(ex, ey) / r
            u = q < best
            best = np.where(u, q, best)
            A = np.where(u, run + t * L, A)
            N = np.where(u, (ex * -dy + ey * dx) / L / r, N)
            NX, NY, R = np.where(u, ex / r, NX), np.where(u, ey / r, NY), np.where(u, r, R)
            run += L
        m = best <= 1
        lit = NX * s.light[0] + NY * s.light[1]
        z = np.sqrt(np.clip(1 - N * N, 0, 1))
        f = N * R if along else A + z * R * bow
        s.hatch(m, f, base - k * lit, per, fg, bg, .4)
        return s.key(m, key, INK, halo, hcol)

    def stroke(s, a, b, r=.6, col=INK, r1=None):
        s.v[s.cap(a, b, r, r if r1 is None else r1)] = col

    def gouge(s, a, b, r=1.2, col=PAPER):
        """One tapering cut, fat in the middle."""
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        s.v[s.cap(a, m, .3, r) | s.cap(m, b, r, .3)] = col

    def curve(s, pts, r=.7, col=INK):
        for a, b in zip(pts, pts[1:]):
            s.stroke(a, b, r, col)

    def ang(s, deg):
        a = math.radians(deg)
        return s.X * -math.sin(a) + s.Y * math.cos(a)

    def rad(s, x, y):
        return np.hypot(s.X - x, s.Y - y)

    def rays(s, x, y, n):
        """Field for lines fanning from a point. Use per=1."""
        return np.arctan2(s.Y - y, s.X - x) / TAU * n

    def floor(s, y0=186, n=26, seed=3):
        """Quiet black apron for captions, a few long cuts only."""
        g = np.random.default_rng(seed)
        edge = y0 + (pnoise(1, W, 14, seed)[0] - .5) * 9
        s.v[s.Y > edge[None, :]] = INK
        for _ in range(n):
            x, y = g.uniform(8, 312), y0 + 4 + abs(g.normal(0, 7))
            s.gouge((x - g.uniform(6, 22), y), (x + g.uniform(6, 22), y + g.uniform(-1, 1)), .8)

    def moon(s, x, y, r, crater=True):
        m = s.ell(x, y, r)
        s.put(m, PAPER)
        if crater:
            g = np.random.default_rng(8)
            lim = np.hypot((s.X - x), (s.Y - y)) / r
            sh = np.clip((lim - .62) * 1.3, 0, 1) * ((s.X - x) * .5 + (s.Y - y) * .85 > 0)
            s.v[m & (np.abs(((s.rad(x - r * .5, y - r * .8) + s.wob) / 5 % 1) * 2 - 1) < sh * .9)] = INK
            for _ in range(9):
                a, q, k = g.uniform(0, TAU), g.uniform(.1, .74), g.uniform(3, 8) * r / 60
                cx, cy = x + math.cos(a) * q * r, y + math.sin(a) * q * r
                ring = s.ell(cx, cy, k, k * .8) & ~s.ell(cx + .8, cy + 1.2, k, k * .8)
                s.v[ring & m] = INK
        s.key(m, 1)
        return m

    def save(s, name):
        fr = Can(W, H)
        g = np.random.default_rng(len(name) * 7 + ord(name[0]))
        n = [pnoise(1, 320, 6, int(g.integers(0, 999)))[0] for _ in range(4)]
        w_ = lambda k, L: (n[k][:L] - .5) * 5
        X, Y = s.X, s.Y
        d = np.minimum(np.minimum(X - 6 - w_(0, H)[:, None], W - 6 - X - w_(1, H)[:, None]), np.minimum(Y - 6 - w_(2, W)[None, :], H - 6 - Y - w_(3, W)[None, :]))
        s.v[d < 3.2] = INK
        s.v[d < 0] = PAPER
        chip = (pnoise(H, W, 2.2, 31) > .8) & (d > 0) & (d < 2.6)  # the block is old
        s.v[chip] = PAPER
        flecks = (pnoise(H, W, 1.6, len(name) + 60) > .95) & (s.v == INK) & (d > 3) & (Y < 188)
        s.v[flecks] = PAPER
        os.makedirs(f"{OUT}/panels", exist_ok=True)
        Image.fromarray(COL[s.v]).save(f"{OUT}/panels/{name}.png")


def tf(pts, ox, oy, s=1.0, flip=1, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    return [(ox + flip * (x * ca - y * sa) * s, oy + (x * sa + y * ca) * s) for x, y in pts]


def furry(p, polyline, r, n, ln, ang, seed=0):
    """Tufts along an outline -> mask."""
    g = np.random.default_rng(seed)
    m = np.zeros((H, W), bool)
    P = np.array(polyline, float)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for t in np.linspace(0, seg[-1], n):
        x, y = np.interp(t, seg, P[:, 0]), np.interp(t, seg, P[:, 1])
        a = ang + g.uniform(-.35, .35)
        m |= p.cap((x, y), (x + math.cos(a) * ln * g.uniform(.6, 1.2), y + math.sin(a) * ln * g.uniform(.6, 1.2)), r, .3)
    return m


def wolf(p, ox, oy, s, pose="run", flip=1, rot=0.0, halo=1, jaw=0.0):
    """Black wolf with carved fur. (ox, oy) = point on the ground under the belly."""
    T = lambda *q: tf(q, ox, oy, s, flip, rot)
    if pose == "run":
        far = [T((22, -30), (38, -24), (56, -19), (64, -14)), T((-26, -28), (-36, -14), (-52, -8), (-60, -2))]
        near = [T((18, -28), (30, -14), (46, -8), (54, -3)), T((-24, -30), (-30, -12), (-48, -16), (-66, -13))]
        back = T((-30, -38), (-14, -41), (4, -41), (20, -46), (34, -52))
        hd, nk, tail = (46, -52), T((18, -36), (36, -48)), T((-32, -36), (-48, -42), (-66, -40), (-80, -33))
        belly = T((-28, -32), (-10, -33), (6, -32), (18, -32))
    else:
        far = [T((22, -32), (30, -18), (26, -8), (32, 0)), T((-22, -30), (-20, -18), (-28, -10), (-24, 0))]
        near = [T((16, -30), (12, -16), (8, -7), (13, 0)), T((-26, -32), (-24, -18), (-38, -10), (-36, 0))]
        back = T((-30, -42), (-14, -43), (4, -43), (18, -46), (30, -54))
        hd, nk, tail = (42, -56), T((18, -38), (34, -51)), T((-32, -39), (-44, -32), (-50, -20), (-54, -10))
        belly = T((-26, -34), (-10, -35), (6, -34), (18, -34))
    m = np.zeros((H, W), bool)
    legs = lambda L, r: [p.cap(a, b, q0 * s, q1 * s) for a, b, q0, q1 in zip(L, L[1:], r, r[1:])]
    fm = np.zeros((H, W), bool)
    for L, r in ((far[0], (7, 4.4, 2.6, 2.8)), (far[1], (8.5, 5, 2.6, 2.8))):
        for q in legs(L, r):
            fm |= q
    for a, b, r0, r1 in zip(belly, belly[1:], (10.5, 9, 10.5), (9, 10.5, 13)):
        m |= p.cap(a, b, r0 * s, r1 * s)
    m |= p.cap(nk[0], nk[1], 12 * s, 8 * s)
    for L, r in ((near[0], (8.5, 5, 2.9, 3.1)), (near[1], (10.5, 6, 2.9, 3.1))):
        for q in legs(L, r):
            m |= q
    for a, b, r0, r1 in zip(tail, tail[1:], (4, 6, 6), (6, 6, 1)):
        m |= p.cap(a, b, r0 * s, r1 * s)
    hx, hy = hd
    j = jaw * 5
    m |= p.poly(*T((hx - 10, hy - 6), (hx - 7, hy - 9), (hx - 6, hy - 19), (hx + 1, hy - 9), (hx + 6, hy - 6), (hx + 17, hy - 1), (hx + 19, hy + 2.5), (hx + 16, hy + 4.5), (hx + 7, hy + 5), (hx + 14, hy + 6 + j), (hx + 12, hy + 8.5 + j), (hx + 2, hy + 9), (hx - 10, hy + 11)))
    m |= p.poly(*T((hx - 12, hy - 4), (hx - 12, hy - 17), (hx - 4, hy - 8)))
    A = (math.pi - .5) if flip > 0 else .5
    m |= furry(p, back, 2 * s, int(16), 6 * s, -A if flip > 0 else -A, 3)
    m |= furry(p, T((nk and 14, -28), (32, -40), (40, -47)), 2 * s, 7, 6 * s, math.pi / 2 + .3 * flip, 5)
    m |= furry(p, tail[1:], 2 * s, 10, 6 * s, (math.pi if flip > 0 else 0) - .5 * flip, 6)
    m |= furry(p, belly, 7 * s, 9, 5 * s, math.pi / 2 + .5 * flip, 8)
    both = m | fm
    if halo:
        p.put(p.grow(both, halo), PAPER)
    p.put(fm)
    p.v[p.grow(m) & fm & ~m] = PAPER
    p.put(m)
    g = np.random.default_rng(2)
    sh = p.shrink(m, 1)
    keep = p.v.copy()
    for i in range(int(70)):  # fur cut away in the light
        t = g.random()
        x = -30 + t * 62
        y = -44 - (t > .72) * (t - .72) * 40 + g.random() ** 1.5 * 22
        a, b = T((x, y), (x - g.uniform(4, 8), y + g.uniform(1.5, 4)))
        p.gouge(a, b, .75 * max(.8, s * .8))
    for L in near:
        for q in range(3):
            f = .15 + q * .22
            a, b = L[0], L[1]
            c0 = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            p.gouge((c0[0] - 3 * s * flip, c0[1] - 1), (c0[0] + 2 * s * flip, c0[1] + 3 * s), .7)
    for q in range(5):
        a, b = T((-46 - q * 6 if pose == "run" else -44 - q * 2, -43 if pose == "run" else -33 + q * 5), (-54 - q * 6 if pose == "run" else -47 - q * 2, -40 if pose == "run" else -27 + q * 5))
        p.gouge(a, b, .7)
    p.v[~sh & both] = keep[~sh & both]
    e = T((hx + 3, hy - 3), (hx + 7, hy - 1.4))
    p.stroke(e[0], e[1], .9 * max(.9, s * .8), PAPER)
    if jaw:
        for q in (9, 12, 15):
            a, b = T((hx + q, hy + 4), (hx + q - .5, hy + 7))
            p.stroke(a, b, .7, PAPER, .3)
    return both


def cloud(p, x, y, L, seed=0):
    """Torn scud: a few long tapering cuts on a cleared black bed."""
    g = np.random.default_rng(seed)
    cuts = []
    for i in range(5):
        a = x + L * (abs(i - 2) * .1 + g.uniform(-.12, .08))
        b = x + L * (1 - abs(i - 2) * .12 + g.uniform(-.12, .16))
        yy = y - 8 + i * 4
        cuts.append(([(a + (b - a) * t, yy + 1.8 * math.sin(t * 5 + seed + i * .4)) for t in np.linspace(0, 1, 11)], [1.9, 2.2, 2.4, 1.7, 1.2][i]))
    for q, r in cuts:
        for i in range(10):
            w = math.sin((i + .5) / 10 * math.pi) ** .6
            p.stroke(q[i], q[i + 1], r * w + 1.5)
    for q, r in cuts:
        for i in range(10):
            w = math.sin((i + .5) / 10 * math.pi) ** .6
            p.stroke(q[i], q[i + 1], max(.4, r * w * .72), PAPER)


def moonroof(p, x, y, w, h, roof, lit=False):
    """Sleeping cottage under the moon: black wall, white roof."""
    f = p.rect(x - w / 2, y - h, w, h)
    p.put(p.grow(f, 2)); p.hatch(f, p.Y, .22 + (p.X > x + w * .1) * .5, 3.2)
    p.put(p.rect(x + w * .08, y - h * .66, w * .16, h * .66))
    r = p.poly((x - w * .64, y - h + 2), (x - w * .3, y - h - roof), (x + w * .34, y - h - roof), (x + w * .64, y - h + 2))
    c = p.rect(x + w * .14, y - h - roof - 6, 4, 9)
    p.put(p.grow(r | c, 2)); p.put(c, PAPER); p.stroke((x + w * .14 + 3, y - h - roof - 5), (x + w * .14 + 3, y - h - roof + 2), .6)
    p.hatch(r, p.X * .8 - (p.Y - y) * .5, np.clip(.34 + (p.X - x) / w * .9, .16, .85), 3.4)
    p.stroke((x - w * .62, y - h + 1), (x + w * .62, y - h + 1), .7)
    q = p.rect(x - w * .22, y - h * .72, 4, 4)
    p.put(p.grow(q)); p.put(q, RED if lit else INK)


def cottage(p, x, y, w, h, roof, lit=False, door=False, dark=.42, side=1):
    """Little gabled house in three-quarter view, base centre."""
    f = p.rect(x - w / 2, y - h, w, h)
    p.shape(f, p.Y, dark, 3, 1)
    r = p.poly((x - w * .62, y - h + 2), (x - w * .34, y - h - roof), (x + w * .34, y - h - roof), (x + w * .62, y - h + 2))
    p.shape(r, p.X + (p.Y - y) * .3 * side, dark + .2, 3.4, 1)
    p.stroke((x - w * .34, y - h - roof), (x + w * .34, y - h - roof), 1)
    c = p.rect(x + w * .12, y - h - roof - 5, 4, 7)
    p.shape(c, p.Y, .6, 3, 1)
    q = p.rect(x - w * .3, y - h * .75, max(3, w * .16), max(3, h * .4))
    p.put(q, RED if lit else INK)
    if door:
        p.put(p.rect(x + w * .08, y - h * .75, w * .2, h * .75))


def intro1():
    p = Cut(1, (.1, -1))
    mx, my, r = 192, 88, 70
    d = p.rad(mx, my)
    p.hatch(p.c.Y < 240, d, .3 + np.clip((d - r) / 100, 0, 1) * .85, 5)
    p.moon(mx, my, r, False)
    g = np.random.default_rng(4)
    for x, y, k in ((160, 44, 9), (214, 40, 6), (236, 74, 8), (182, 62, 5), (146, 78, 6), (206, 62, 4)):
        p.put(p.ell(x, y, k, k * .75) & ~p.ell(x + 1, y + 1.6, k, k * .75))
        for i in range(3):
            p.stroke((x - k * .5 + i * 2, y - k * .2 + i * 1.6), (x + k * .2 + i * 1.6, y - k * .3 + i * 1.6), .45)
    p.v[(d > r) & (d < r + 3.5)] = PAPER
    cloud(p, 22, 48, 62, 1); cloud(p, 50, 74, 54, 2); cloud(p, 262, 34, 40, 3); cloud(p, 246, 122, 58, 5); cloud(p, 16, 98, 48, 6)
    # valley and village asleep
    far = p.Y > 146 + 5 * np.sin(p.X * .03 + 1)
    p.v[p.grow(far, 2)] = PAPER
    p.put(far)
    for i in range(16):
        x, y = g.uniform(14, 150), g.uniform(152, 188)
        p.gouge((x, y), (x + g.uniform(10, 26), y + g.uniform(-1, 1)), .7)
    t = p.rect(62, 126, 13, 44)
    p.put(p.grow(t)); p.hatch(t, p.Y, .1 + (p.X > 69) * .75, 3)
    sp = p.poly((59, 127), (68.5, 94), (78, 127)); p.put(p.grow(sp, 1)); p.hatch(sp, p.X * .9 + p.Y * .25, .04 + (p.X > 69) * .8, 3)
    p.stroke((68.5, 95), (68.5, 86), .8); p.stroke((65.5, 89.5), (71.5, 89.5), .8)
    p.put(p.arch(68.5, 137, 2.6, 146, 1.2))
    for x, y, w, h, rf, l in ((30, 166, 24, 8, 10, 0), (96, 166, 28, 9, 11, 0), (124, 170, 20, 7, 9, 0), (48, 182, 30, 10, 13, 0), (90, 188, 36, 12, 14, 1), (22, 192, 24, 10, 12, 0)):
        moonroof(p, x, y, w, h, rf, bool(l))
    # the ridge
    X = np.arange(W)
    top = 193 - 61 * np.clip((X - 104) / 92, 0, 1) ** .8 - (X > 192) * (X - 192) * .07 + (pnoise(1, W, 9, 4)[0] - .5) * 5
    m = p.Y > top[None, :]
    p.v[p.grow(m, 2)] = PAPER
    dep = p.Y - top[None, :]
    p.hatch(m, (dep * .8 + (p.X * .25)), .62 + dep * .02, 6, wob=.8)
    p.key(m, 2)
    for x in range(118, 312, 5):
        for q in range(2):
            p.stroke((x + q * 2, top[x] + 2), (x + g.uniform(-5, 2), top[x] - g.uniform(2, 7)), .7, INK, .4)
    wolf(p, 194, 128, 1.02, "run", 1, -.06, jaw=.7)
    p.floor(190, 22)
    p.save("intro1")


def head_profile(p, x, y, s, flip=1, hood=False):
    """Human profile facing +flip. (x, y) = ear point. Returns mask."""
    T = lambda *q: tf(q, x, y, s, flip)
    m = p.poly(*T((-6, -9), (0, -12), (6, -11), (9, -7), (9.4, -3.6), (12.6, 1.4), (9.8, 2.4), (10.8, 4.6), (9.6, 6), (10.2, 7.6), (8.8, 11.2), (4, 11.6), (1, 9.6), (0, 14), (-7, 14)))
    p.put(p.grow(m), INK)
    p.put(m, PAPER)
    a, b = T((5, -3.4), (8.6, -4.2)); p.stroke(a, b, .7)
    a, b = T((5.6, -1), (8, -1.2)); p.stroke(a, b, .7)
    a, b = T((7.6, 6), (9.8, 6)); p.stroke(a, b, .45)
    for i in range(4):  # cheek
        a, b = T((-1 + i * 1.6, 2 + i), (2 + i * 1.2, 7.6 + i * .3)); p.stroke(a, b, .4)
    return m


def intro2():
    p = Cut(2, (-.75, -.65), INK)
    # chapel wall
    row = (p.Y // 19).astype(int)
    bx = (p.X + (row % 2) * 19) % 38
    joint = (p.Y % 19 < 1.6) | (bx < 1.6)
    d = np.hypot(p.X - 62, (p.Y - 78) * 1.0)
    p.hatch(p.Y < 178, p.Y * .9 + p.X * .18, .52 + d / 330, 4.6)
    p.put(joint & (p.Y < 178))
    # lancet with the moon in it
    p.put(p.arch(62, 62, 34, 134, 1.25), INK)
    p.put(p.arch(62, 62, 31, 131, 1.25), PAPER)
    p.put(p.arch(62, 62, 27, 128, 1.25), INK)
    w = p.arch(62, 62, 25, 126, 1.25)
    p.hatch(w, p.rad(70, 58), .35 + p.rad(70, 58) / 110, 4)
    q = p.ell(70, 58, 15) & w
    p.put(q, PAPER); p.key(q)
    p.put(w & ((np.abs(p.X - 62) < 1.6) | (np.abs(p.Y - 84) < 1.3)))
    p.put(p.rect(26, 131, 72, 5), PAPER); p.key(p.rect(26, 131, 72, 5))
        # floor
    fl = p.Y > 172
    p.hatch(fl, p.Y, .55, 5)
    for i in range(-3, 14):
        p.stroke((160 + (i - 5) * 24, 172), (160 + (i - 5) * 46, 200), .8)
    beam = p.poly((44, 137), (84, 137), (176, 192), (84, 192))
    p.v[beam & (np.abs(((p.X - p.Y * 1.5) / 9 % 1) * 2 - 1) < .5)] = PAPER
    p.put(p.grow(p.poly((92, 98), (140, 98), (152, 140), (126, 146), (90, 140)), 3))  # black behind the bundle
    p.put(p.ell(150, 78, 24, 34))  # and behind her face
    # raised slab with a cross, and the hollow beneath
    p.shape([(58, 192), (76, 176), (152, 176), (148, 192)], p.X, 1, 4, 3)
    slab = [(26, 190), (38, 136), (68, 130), (62, 188)]
    p.shape(slab, p.Y + p.X * .2, .1 + (p.Y - 130) / 200, 5, 3, INK, 2)
    p.shape([(62, 188), (68, 130), (76, 134), (71, 191)], p.Y, .85, 3, 1)
    p.stroke((54, 141), (47, 178), 2.2); p.stroke((42, 154), (60, 151), 2.2)
    # the woman: kneeling, bent over the bundle, cloak pooling behind
    cloak = [(186, 60), (203, 62), (216, 76), (226, 98), (240, 124), (254, 150), (270, 176), (274, 189), (146, 189), (150, 170), (164, 152), (170, 128), (166, 106), (172, 88)]
    f = np.arctan2(p.Y - 40, p.X - 184) * 100
    lit = (p.X - (176 + (p.Y - 60) * .38)) / 60
    p.shape(cloak, f, .35 + lit * .55, 8, 2, INK, 2, wob=2.4)
    for a, b, c_ in (((214, 84), (222, 130), (232, 188)), ((206, 92), (204, 140), (196, 188)), ((190, 128), (180, 160), (164, 186)), ((226, 110), (240, 150), (256, 187))):
        p.curve([a, b, c_], 1.4); p.curve([(a[0] - 3, a[1] + 2), (b[0] - 3, b[1]), (c_[0] - 4, c_[1])], .9, PAPER)
    p.curve([(150, 170), (178, 164), (192, 150)], 1.5)
    # hood
    hood = [(176, 102), (170, 88), (167, 72), (164, 56), (170, 44), (184, 38), (198, 44), (208, 58), (212, 76), (206, 94), (192, 104)]
    p.shape(hood, p.rad(172, 78), .3 + (p.X - 165) / 90, 4.4, 2, INK, 2)
    p.put(p.poly((172, 96), (166, 86), (163, 70), (162, 56), (170, 49), (182, 54), (187, 74), (184, 94)))
    head_profile(p, 168, 74, 1.5, -1)
    for i in range(4):  # loosened hair
        p.curve([(163 + i * 3, 57 - i * .5), (171 + i * 2.6, 64), (174 + i * 2.6, 80), (170 + i * 3, 96)], 1.0, INK if i % 2 == 0 else PAPER)
    p.curve([(176, 102), (170, 88), (166, 72), (163, 56), (170, 44)], 2.4, INK); p.curve([(177, 101), (171, 87), (167.4, 72), (164.6, 57), (171, 45)], 1.2, PAPER)
    # arms and hands under the folded clothes
    p.limb([(194, 108), (176, 132), (146, 137)], [13, 11, 8], .4, 4.4, 2, INK, 2)
    p.limb([(146, 137), (132, 137)], [4.6, 4], .15, 4, 1, INK)
    for i in range(4):
        p.stroke((133, 134.5 + i * 2.2), (122, 135 + i * 2.2), 1.7); p.stroke((133, 134.5 + i * 2.2), (122, 135 + i * 2.2), .9, PAPER)
    # bundle: shirt, hose, and the belt of fur hanging, the one red thing
    for i, (y, w_, x) in enumerate(((133, 50, 116), (125, 47, 118), (117, 44, 117))):
        m = p.poly((x - w_ / 2, y), (x - w_ / 2 - 3, y - 4), (x - w_ / 2 + 1, y - 8), (x + w_ / 2, y - 9), (x + w_ / 2 + 2, y - 4), (x + w_ / 2 - 2, y))
        p.shape(m, p.X + p.Y * .5, .16 + i * .06, 5, 1, INK, 1)
        p.stroke((x - w_ / 2 + 2, y - 3), (x + w_ / 2 - 6, y - 4), .5)
    belt = [(136, 106), (122, 106), (106, 108), (98, 114), (97, 130), (100, 146), (97, 160), (101, 170)]
    m = furry(p, belt, 2.6, 40, 8, math.pi / 2 + .5, 4) | furry(p, belt, 2.4, 40, 7, math.pi / 2 - .7, 9)
    for a, b in zip(belt, belt[1:]):
        m |= p.cap(a, b, 3.2)
    p.put(p.grow(m, 2)); p.put(p.grow(m, 1), PAPER); p.put(m, RED)
    for i in range(16):
        t = i / 15 * (len(belt) - 1.01)
        a, b = belt[int(t)], belt[int(t) + 1]
        x, y = a[0] + (b[0] - a[0]) * (t % 1), a[1] + (b[1] - a[1]) * (t % 1)
        p.gouge((x - 2, y - 2), (x + 1, y + 3), .7, INK if i % 2 else PAPER)
    bk = p.rect(96, 167, 10, 9)
    p.put(p.grow(bk)); p.put(bk, PAPER); p.put(p.rect(99, 170, 4, 3))
    p.floor(190, 20, 5)
    p.save("intro2")


def flame(p, x, y, s, seed=0):
    """Licking red flame rooted at (x, y)."""
    T = lambda *q: tf(q, x, y, s)
    g = np.random.default_rng(seed)
    f = g.choice([-1, 1])
    m = p.poly(*[(x + (a - x) * f, b) for a, b in T((-5, 0), (-8, -7), (-6, -13), (-8, -19), (-2, -15), (-1, -28), (4, -18), (8, -21), (7, -12), (9, -6), (5, 1))])
    p.put(p.grow(m, 2), PAPER); p.put(p.grow(m, 1)); p.put(m, RED)
    n = p.poly(*[(x + (a - x) * f, b) for a, b in T((-3, 0), (-4, -6), (-1, -9), (1, -15), (4, -7), (3, 0))])
    p.put(n, PAPER)
    return m


def villager(p, x, y, s, flip, hat, seed=0, dark=.5, tool=None):
    """Head and shoulders of an angry neighbour, (x, y) = chin."""
    g = np.random.default_rng(seed)
    T = lambda *q: tf(q, x, y, s, flip)
    body = T((-16, 44), (-17, 14), (-10, 4), (0, 1), (9, 5), (15, 16), (15, 44))
    p.shape(body, p.X * flip * .7 + p.Y * .4, dark + (p.X - x) * -.012 * flip, 4.6, 1, INK, 1)
    c = T((-8, 4), (0, 12), (8, 5)); p.curve(c, .8)
    f = p.poly(*T((-8, -14), (7, -15), (9, -9), (12.4, -4.6), (9.4, -3.4), (9.6, 0), (7, 3.4), (-1, 3), (-7, -3)))
    p.put(p.grow(f)); p.put(f, PAPER)
    a, b = T((2, -10), (8.4, -8)); p.stroke(a, b, 1.0)  # scowl
    a = T((5.6, -6.8))[0]; p.put(p.ell(a[0], a[1], 1.1))
    m = p.poly(*T((3.4, -2.2), (9.2, -2.6), (8.4, 1.2), (4.4, .8))); p.put(m)  # shouting
    a, b = T((5, -1.8), (8.6, -2)); p.stroke(a, b, .4, PAPER)
    for i in range(4):
        a, b = T((-5 + i * 1.7, -7 + i), (-3 + i * 1.7, -1 + i * .6)); p.stroke(a, b, .4)
    if hat == "hood":
        h = p.poly(*T((8, -15), (2, -20), (-7, -19), (-14, -12), (-13, 4), (-4, 7), (-5, -4), (-3, -12))); p.shape(h, p.rad(*T((0, -6))[0]), .5, 3.8, 1)
    elif hat == "brim":
        h = p.poly(*T((-9, -15), (-6, -24), (4, -25), (7, -16))); p.shape(h, p.X, .72, 3.4, 1)
        h = p.poly(*T((-16, -12), (-9, -17), (8, -18), (17, -14), (8, -12.4))); p.put(p.grow(h), PAPER); p.put(h)
    elif hat == "coif":
        h = p.poly(*T((7, -14), (4, -20), (-4, -21), (-10, -16), (-10, -4), (-4, 2), (-4, -9))); p.shape(h, p.X, .16, 4, 1)
    else:
        h = p.poly(*T((9, -14), (8, -19), (2, -23), (-6, -22), (-12, -16), (-12, -5), (-8, -1), (-6, -8), (-3, -12), (3, -14.5)))
        p.shape(h, p.rad(*T((2, -10))[0]), .74, 3.6, 1)
        a, b = T((-2, 4), (6, 9)); h = p.poly(*T((-6, -4), (-1, -1), (4, 2), (9, 1.6), (7, 9), (0, 10), (-6, 4))); p.shape(h, p.X, .8, 2.6, 0)


def fork(p, a, b, s=1.0):
    d = math.atan2(b[1] - a[1], b[0] - a[0])
    ux, uy = math.cos(d), math.sin(d)
    p.stroke(a, b, 2.6, INK); p.stroke(a, b, 1.3, PAPER)
    q = [(b[0] - uy * k * s, b[1] + ux * k * s) for k in (-7, 0, 7)]
    for col, r in ((PAPER, 2.6), (INK, 1.5)):
        p.stroke(q[0], q[2], r, col)
        for z in q:
            p.stroke(z, (z[0] + ux * 17 * s, z[1] + uy * 17 * s), r, col, .5 if col == INK else 1.4)


def torch(p, a, b, s, seed):
    p.stroke(a, b, 3.0, INK); p.stroke(a, b, 1.6, PAPER)
    p.stroke(b, (b[0], b[1] - 5), 5.2, PAPER); p.stroke(b, (b[0], b[1] - 5), 4, INK)
    p.stroke((b[0] - 3, b[1] - 1), (b[0] + 3, b[1] - 3), .6, PAPER)
    flame(p, b[0], b[1] - 5, s, seed)


def fist(p, x, y, r=4):
    m = p.ell(x, y, r, r * .85)
    p.put(p.grow(m)); p.put(m, PAPER)
    for i in range(3):
        p.stroke((x - r * .6 + i * r * .6, y - r * .4), (x - r * .6 + i * r * .6, y + r * .4), .4)


def intro3():
    p = Cut(3, (0, -1), INK)
    # night torn open by torch light
    p.hatch(p.Y < 240, p.rays(160, 150, 60), .74 + np.clip((p.rad(160, 110) - 60) / 400, 0, .3), 1, wob=.012)
    p.put((p.Y > 88 - 18 * np.cos((p.X - 160) / 60)) | (p.rad(160, 150) < 74))
    # weapons behind
    fork(p, (58, 120), (40, 34)); fork(p, (132, 110), (146, 30)); fork(p, (262, 120), (284, 40)); fork(p, (204, 110), (186, 44), .9)
    # back row
    for x, y, s, f, h, k in ((104, 92, .84, 1, "hood", 1), (138, 86, .84, 1, "bare", 2), (176, 86, .84, -1, "coif", 3), (212, 90, .84, -1, "brim", 4)):
        villager(p, x, y, s, f, h, k, .72)
    torch(p, (118, 116), (112, 50), .95, 1); torch(p, (228, 118), (238, 52), 1.0, 4)
    # front row
    for x, y, s, f, h, k in ((42, 104, 1.22, 1, "brim", 5), (78, 116, 1.12, 1, "bare", 6), (240, 112, 1.14, -1, "hood", 7), (278, 106, 1.24, -1, "bare", 8)):
        villager(p, x, y, s, f, h, k, .52)
    torch(p, (18, 160), (24, 72), 1.15, 2)
    fist(p, 21, 124, 5)
    torch(p, (304, 160), (298, 76), 1.1, 3)
    fist(p, 301, 126, 5)
    # forks thrust down at him
    fork(p, (74, 136), (118, 152), .85); fist(p, 86, 140, 4.6)
    fork(p, (252, 134), (212, 150), .85); fist(p, 240, 138, 4.6)
    # clearing
    m = p.ell(162, 184, 128, 27)
    p.hatch(m, p.Y + 4 * np.sin(p.X * .03), .86, 6)
    # the fallen man: on his side, one arm raised, shirt torn and bloody
    p.limb([(196, 177), (222, 168), (240, 182)], [9, 7, 5], .42, 4, 2)          # far leg
    p.limb([(240, 182), (250, 180)], [4.6, 3.6], .8, 3, 1)
    p.limb([(194, 182), (224, 185), (252, 189)], [10, 7.6, 5], .4, 4, 2)          # near leg
    p.limb([(252, 189), (263, 185)], [5, 3.8], .85, 3, 1)
    p.put(p.grow(p.cap((130, 166), (200, 178), 20, 14), 1)); p.put(p.cap((200, 176), (262, 188), 12, 8))
    p.limb([(196, 177), (222, 168), (240, 182)], [9, 7, 5], .3, 4.4, 2)
    p.limb([(240, 182), (250, 180)], [4.6, 3.6], .95, 3, 1)
    p.limb([(194, 182), (224, 185), (252, 189)], [10, 7.6, 5], .25, 4.4, 2)
    p.limb([(252, 189), (263, 185)], [5, 3.8], .95, 3, 1)
    torso = p.poly((138, 166), (150, 157), (170, 160), (192, 168), (204, 178), (200, 191), (176, 193), (150, 189), (136, 180))
    p.shape(torso, p.X * .8 + p.Y * .7, .04 + (p.Y - 160) * .013, 5, 2, PAPER, 2)
    p.put(p.poly((158, 172), (166, 164), (174, 170), (182, 168), (180, 178), (186, 184), (174, 183), (168, 191), (163, 182), (154, 183)), RED)
    for a, b in (((160, 168), (170, 184)), ((166, 166), (176, 182)), ((172, 166), (182, 180))):
        p.gouge(a, b, .9, INK)
    p.limb([(150, 184), (136, 191), (118, 190)], [6, 5, 4], .3, 4, 1)              # propping arm
    p.limb([(146, 164), (134, 146), (146, 130)], [6.4, 5.2, 4], .3, 4, 2)          # raised arm
    for i, (dx, dy) in enumerate(((-7, -7), (-3, -11), (2, -12), (7, -10))):
        p.stroke((146 + i * 1.4 - 2, 128), (147 + dx, 128 + dy), 2.1); p.stroke((146 + i * 1.4 - 2, 128), (147 + dx, 128 + dy), 1.1, PAPER)
    m = p.ell(146, 128, 4.4, 4); p.put(m, PAPER); p.key(m)
    f = p.poly((122, 158), (130, 152), (139, 155), (143, 164), (140, 174), (130, 178), (122, 174), (117, 167), (120, 164))
    p.put(p.grow(f, 2)); p.put(f, PAPER)
    hair = p.poly((126, 150), (138, 149), (147, 158), (147, 172), (140, 180), (141, 170), (138, 161), (130, 157), (121, 160))
    p.put(hair)
    for i in range(4):
        p.gouge((130 + i * 4, 151 + i * 2), (139 + i * 2, 158 + i * 5), .5)
    p.stroke((121, 164), (127, 162), .8); p.stroke((130, 161), (135, 162), .8)
    p.put(p.ell(124.5, 166.4, 1)); p.put(p.ell(132, 165.4, 1))
    p.stroke((127, 166), (125.6, 170), .5); p.stroke((125, 174), (131, 173), .8)
    p.floor(196, 14, 8)
    p.save("intro3")


def headstone(p, x, y, w, h, lean=0.0, dark=.45, rune=True):
    T = lambda *q: tf(q, x, y, 1, 1, lean)
    m = p.poly(*T((-w / 2, 4), (-w / 2, -h * .7), (-w * .36, -h * .92), (0, -h), (w * .36, -h * .92), (w / 2, -h * .7), (w / 2, 4)))
    p.shape(m, p.Y + p.X * .25, dark + (p.X - x) / w * .5, 4, 2, INK, 2)
    if rune:
        a, b, c_, d = T((0, -h * .82), (0, -h * .42), (-w * .2, -h * .68), (w * .2, -h * .68))
        p.stroke(a, b, 1.6); p.stroke(c_, d, 1.6)


def gcross(p, x, y, h, lean, dark=.7):
    T = lambda *q: tf(q, x, y, 1, 1, lean)
    w = h * .09
    m = p.poly(*T((-w, 4), (-w, -h), (w, -h), (w, 4))) | p.poly(*T((-h * .3, -h * .76), (h * .3, -h * .76), (h * .3, -h * .76 + 2 * w), (-h * .3, -h * .76 + 2 * w)))
    p.shape(m, p.Y, dark, 3.4, 1, PAPER, 1)


def intro4():
    p = Cut(4, (-.45, -.9), INK)
    mx, my, r = 172, 92, 70
    d = p.rad(mx, my)
    p.hatch(p.Y < 240, d, .4 + np.clip((d - r) / 62, 0, 1) * .8, 5)
    p.moon(mx, my, r, False)
    p.v[(d > r) & (d < r + 3)] = PAPER
    gnd = p.Y > 158 + (pnoise(1, W, 20, 6)[0][None, :] - .5) * 12
    p.v[p.grow(gnd, 2)] = PAPER
    p.hatch(gnd, p.Y * .8 + 5 * np.sin(p.X * .04), .86, 6)
    p.key(gnd, 2)
    g = np.random.default_rng(5)
    L = limbs(g, 26, 118, -1.45, 48, 5, 3, .7, .02, .4) + limbs(g, 25, 130, -.6, 34, 3, 2, .7, -.03, .4)
    t = tree(p.c, L) | p.cap((20, 176), (26, 116), 9, 5)
    p.put(p.grow(t, 1), PAPER); p.put(t)
    for i in range(12):
        a = (18 + g.uniform(-4, 8), 170 - i * 4.4); p.gouge(a, (a[0] + 3, a[1] - 10), .7)
    gcross(p, 74, 170, 50, -.18, .1); gcross(p, 254, 162, 34, .16, .1); gcross(p, 296, 174, 60, -.1, .12)
    headstone(p, 264, 180, 34, 44, .12, .12); headstone(p, 98, 178, 22, 28, -.1, .15, False)
    # broken mound
    md = [(66, 200), (84, 184), (106, 172), (128, 163), (146, 158), (194, 157), (214, 164), (238, 176), (262, 188), (276, 200)]
    p.shape(md, p.rad(170, 236), .62 + (p.X - 150) * .003, 6, 2, PAPER, 2, wob=2)
    p.put(p.poly((142, 166), (150, 156), (190, 155), (200, 165), (188, 173), (156, 174)))
    # forearm, torn sleeve
    p.limb([(171, 176), (170, 150), (168, 122)], [13, 12, 10], .5, 4.4, 2, PAPER, 2)
    slv = p.poly((154, 176), (155, 158), (151, 150), (158, 152), (161, 145), (166, 152), (172, 146), (176, 153), (183, 147), (184, 158), (188, 176))
    p.shape(slv, p.X * .9 + p.Y * .3, .45 + (p.X - 165) * .015, 4.4, 1, INK, 2)
    # hand, spread and hooked
    palm = p.poly((156, 124), (151, 108), (150, 92), (158, 84), (176, 83), (187, 88), (188, 104), (181, 124))
    F = [([(154, 93), (143, 76), (139, 60), (145, 49)], (6, 5, 4.4, 3)), ([(162, 87), (156, 66), (154, 46), (159, 33)], (6.2, 5.2, 4.6, 3)),
         ([(172, 86), (173, 63), (175, 42), (180, 29)], (6.2, 5.4, 4.6, 3)), ([(182, 90), (190, 70), (197, 53), (203, 43)], (5.8, 4.8, 4.2, 2.8)),
         ([(184, 112), (199, 104), (209, 92), (212, 80)], (7, 5.6, 4.8, 3))]
    for q, rr in F:
        p.limb(q, rr, .5, 4, 2, PAPER, 2)
    p.v[p.grow(palm, 2) & ~palm & (p.Y > 98)] = INK
    p.shape(palm, p.rad(200, 134), .34 + (p.X - 160) * .014, 5, 0, PAPER, 0)
    for a, b in (((151, 108), (156, 124)), ((150, 92), (151, 108)), ((188, 104), (181, 124))):
        p.stroke(a, b, 1.1)
    p.curve([(156, 104), (166, 100), (178, 101), (185, 107)], 1.0); p.curve([(158, 111), (168, 109), (176, 114), (178, 122)], 1.0); p.curve([(174, 92), (168, 100), (166, 112)], .7)
    for q, rr in F:  # nails and knuckle creases
        a, b = q[-2], q[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        p.stroke((b[0], b[1]), (b[0] + dx * 5, b[1] + dy * 5), 2.4, INK, .8)
        for z in (q[1], q[2]):
            p.stroke((z[0] - dy * 3.4 - 0, z[1] + dx * 3.4), (z[0] + dy * 3.4, z[1] - dx * 3.4), .7)
    for pts in ([(166, 126), (164, 136), (167, 146)], [(176, 120), (177, 131), (174, 140)]):
        p.curve(pts, 1.7, RED)
    p.put(p.ell(177, 118, 3.2, 2.4), RED)
    # clods flying and clinging
    for i in range(26):
        a = g.uniform(math.pi * 1.08, math.pi * 1.92)
        q = g.uniform(24, 66)
        x, y, r_ = 170 + math.cos(a) * q * 1.35, 164 + math.sin(a) * q * .7, g.uniform(1.6, 5)
        if abs(x - 170) < 24 and y < 150:
            continue
        m = p.ell(x, y, r_ * 1.2, r_)
        p.put(p.grow(m), PAPER); p.put(m); p.gouge((x - r_ * .7, y - r_ * .4), (x + r_ * .2, y - r_ * .7), .7)
    for x, y, r_ in ((148, 166, 8), (160, 172, 9), (184, 172, 9), (198, 166, 7), (174, 177, 8), (136, 172, 6)):
        m = p.ell(x, y, r_ * 1.2, r_ * .8)
        p.shape(m, p.rad(x + 2, y + 6), .75, 3, 1, PAPER, 1)
    p.floor(192, 20, 9)
    p.save("intro4")


def end_a():
    p = Cut(5, (1, -.2))
    sx, sy = 236, 140
    p.hatch(p.Y < 150, p.rays(sx, sy, 58), .22 + np.clip((p.rad(sx, sy) - 40) / 200, 0, .72), 1, wob=.012)
    sun = p.ell(sx, sy, 34)
    p.put(p.grow(sun, 3), PAPER); p.put(p.grow(sun, 1)); p.put(sun, PAPER)
    cloud(p, 150, 58, 70, 1); cloud(p, 236, 38, 56, 2); cloud(p, 20, 44, 44, 3); cloud(p, 262, 78, 40, 4); cloud(p, 14, 112, 40, 5)
    p.put(p.ell(112, 70, 24, 24))  # night still behind his head
    for x, y, s in ((196, 84, 1), (212, 78, .8), (180, 76, .7)):  # birds
        p.curve([(x - 6 * s, y - 2), (x - 2, y - 3 * s), (x, y), (x + 3, y - 3 * s), (x + 7 * s, y - 1)], .7)
    h1 = p.Y > 138 - 9 * np.sin(p.X * .021 + .6)
    p.v[p.grow(h1, 1)] = PAPER; p.hatch(h1, p.Y + 6 * np.sin(p.X * .021 + .6), .38, 4.6); p.key(h1)
    for x, w, h, r in ((180, 14, 6, 6), (200, 16, 6, 7), (290, 15, 6, 6)):
        cottage(p, x, 146, w, h, r, dark=.5)
    t = p.rect(268, 122, 7, 22); p.shape(t, p.Y, .5, 3); p.shape([(266.5, 123), (271.5, 108), (276.5, 123)], p.X, .6, 3)
    h2 = p.Y > 162 + 5 * np.sin(p.X * .026 + 2)
    p.v[p.grow(h2, 2)] = PAPER; p.hatch(h2, p.Y + p.X * .12, .52 + p.rad(196, 178) * .0022, 5.4); p.key(h2, 2)
    # the fire
    for a, b in (((166, 188), (226, 178)), ((170, 177), (224, 190)), ((184, 190), (208, 174))):
        p.limb([a, b], [4.6, 4], .6, 3.6, 1, along=True)
        e = p.ell(b[0], b[1], 3.6); p.put(e, PAPER); p.key(e); p.put(p.ell(b[0], b[1], 1.2))
    for x, y, s, k in ((178, 180, 1.35, 1), (214, 180, 1.4, 4), (196, 182, 2.5, 2), (187, 184, 1.5, 6), (207, 184, 1.4, 3)):
        flame(p, x, y, s, k)
    belt = [(168, 164), (176, 156), (188, 158), (198, 166), (210, 164), (220, 156), (228, 162), (230, 172)]
    m = furry(p, belt, 2.6, 30, 5, -math.pi / 2, 4)
    for a, b in zip(belt, belt[1:]):
        m |= p.cap(a, b, 3.4)
    p.put(p.grow(m, 1), PAPER); p.put(m)
    for i in range(1, 7):
        x, y = belt[i]; p.gouge((x - 4, y - 1), (x + 3, y), .8)
    bk = p.rect(163, 160, 9, 10); p.put(p.grow(bk)); p.put(bk, PAPER); p.put(p.rect(165.5, 163, 4, 4))
    for i in range(16):
        a = p.g.uniform(-2.3, -.9); q = p.g.uniform(50, 92)
        x, y = 196 + math.cos(a) * q * .7, 178 + math.sin(a) * q
        p.put(p.ell(x, y, 1.7)); p.put(p.ell(x, y, 1), RED)
    # Rafe from behind, three-quarter, cloak on his shoulders, head bowed to the light
    p.limb([(92, 150), (90, 172), (88, 190)], [8, 6.6, 6], .7, 4, 1); p.limb([(110, 150), (113, 172), (115, 190)], [8, 6.6, 6], .45, 4, 1)
    for x in (87, 117):
        m = p.poly((x - 8, 193), (x - 6, 185), (x + 5, 185), (x + 12, 193)); p.put(p.grow(m), PAPER); p.put(m)
    cl = [(84, 92), (96, 86), (110, 87), (120, 94), (126, 116), (130, 140), (134, 168), (122, 164), (112, 171), (100, 166), (88, 172), (78, 165), (68, 169), (74, 138), (78, 112)]
    p.shape(cl, (p.X - 101) / (.55 + (p.Y - 60) * .009), 1.08 - (p.X - 70) / 90, 7.4, 2, PAPER, 2, wob=.9)
    for a, b, c_ in (((92, 96), (86, 130), (80, 164)), ((102, 98), (101, 132), (100, 165)), ((112, 98), (117, 130), (121, 163))):
        p.curve([a, b, c_], 1.3)
    p.limb([(120, 100), (132, 118), (143, 130)], [7, 5.6, 4.2], .3, 4, 1)
    m = p.ell(146, 132, 4.4); p.put(p.grow(m)); p.put(m, PAPER)
    m = p.poly((88, 94), (94, 84), (112, 84), (118, 94), (104, 101)); p.shape(m, p.rad(104, 74), .6, 3.4, 1, PAPER, 1)
    head_profile(p, 104, 71, 1.2, 1)
    hair = p.poly((113, 60), (106, 54), (95, 55), (89, 63), (88, 76), (92, 88), (102, 89), (104, 80), (101, 72), (106, 64))
    p.put(p.grow(hair, 1), PAPER); p.put(hair)
    for i in range(5):
        p.gouge((104 - i * 2.6, 57 + i), (95 - i * .6, 70 + i * 3.6), .7)
    b = p.poly((112, 79), (116, 80), (115.6, 86), (108, 88), (104, 82)); p.shape(b, p.X, .75, 2.4, 0)
    p.floor(197, 18, 12)
    p.save("end_a")


def child(p, x, y, s, flip=1, girl=False, wave=False):
    T = lambda *q: tf(q, x, y, s, flip)
    for q in (-3, 3):
        a, b = T((q, -10), (q, 0)); p.stroke(a, b, 2.4 * s); p.stroke(b, (b[0] + 3 * s * flip, b[1]), 2 * s)
    body = T((-5, -32), (5, -32), (9 if girl else 7, -8), (-9 if girl else -7, -8))
    p.shape(body, p.X + p.Y * .2, .55 if girl else .8, 3.6 * s, 1, PAPER, 1)
    a, b = T((4, -29), (12, -38) if wave else (9, -18)); p.stroke(a, b, 2.4 * s); p.stroke(a, b, 1.3 * s, PAPER)
    c = T((1, -38))[0]
    m = p.ell(c[0], c[1], 6 * s, 6.4 * s); p.put(p.grow(m)); p.put(m, PAPER)
    h = p.ell(c[0] - 1.6 * s * flip, c[1] - 1.8 * s, 6.6 * s, 6 * s) & ~p.ell(c[0] + 3.4 * s * flip, c[1] + 1.8 * s, 5 * s, 6 * s); p.put(h)
    if girl:
        a, b = T((-5, -38), (-8, -26)); p.stroke(a, b, 2.2 * s, INK, 1)
    a = T((3.6, -38))[0]; p.put(p.ell(a[0], a[1], .8 * s + .2))
    a, b = T((3, -35), (5.4, -35.6)); p.stroke(a, b, .4)


def end_b():
    p = Cut(6, (0, -1), INK)
    mx, my = 160, 52
    d = p.rad(mx, my)
    p.hatch(p.Y < 240, d, .36 + np.clip((d - 34) / 80, 0, 1) * .8, 5)
    p.moon(mx, my, 32)
    p.v[(d > 32) & (d < 35)] = PAPER
    # far end of the street
    for x, w, h, r in ((122, 26, 16, 14), (198, 26, 16, 14), (146, 20, 12, 11), (176, 20, 12, 11)):
        cottage(p, x, 132, w, h, r, False, False, .45)
        m = p.rect(x - 2.5, 121, 5, 11); p.put(p.grow(m)); p.put(m, PAPER)
    # road
    road = p.poly((138, 131), (182, 131), (330, 196), (330, 240), (-10, 240), (-10, 196))
    p.put(p.grow(road)); p.hatch(road, p.rad(160, -240) * 1.0, .28 + np.abs(p.X - 160) * .0022, 6)
    # houses in perspective, three a side, every door open
    vx, vy = 160, 126
    def P(x, y, t):
        return (vx + (x - vx) * t, vy + (y - vy) * t)
    for sd in (-1, 1):
        for t1, t0 in ((.42, .28), (.68, .45), (1.18, .73)):
            X0 = 160 + sd * 142
            q = lambda y, t: P(X0, y, t)
            wall = [q(212, t1), q(96, t1), q(96, t0), q(212, t0)]
            p.shape(wall, (p.Y - vy) / np.maximum(.06, np.abs(p.X - vx)) * 90, .66, 7 if t1 > 1 else 9, 1, PAPER, 1, wob=.6)
            ov = 160 + sd * 126
            roof = [P(ov, 104, t1 * 1.03), P(X0 + sd * 34, 18, t1), P(X0 + sd * 34, 18, t0), P(ov, 104, t0 * .97)]
            p.shape(roof, (p.X - vx) / np.maximum(8, 200 - p.Y) * 120, .86, 7, 2, PAPER, 2)
            f = lambda a: t0 + (t1 - t0) * a
            for a in (.0, .33, .68, 1):  # timbers
                p.stroke(q(100, f(a)), q(212, f(a)), 1.3 * t1 + .3)
            p.stroke(q(150, t1), q(150, t0), 1.2 * t1 + .3)
            d0, d1 = f(.36), f(.66)
            dr = p.poly(q(212, d1), q(134, d1), q(134, d0), q(212, d0))
            p.put(p.grow(dr, 2)); p.put(dr, PAPER)  # warm light, door swung wide
            leaf = p.poly(q(212, d0), q(134, d0), (q(134, d0)[0] - sd * 15 * t1, q(134, d0)[1] + 3 * t1), (q(212, d0)[0] - sd * 15 * t1, q(212, d0)[1] + 7 * t1))
            p.shape(leaf, p.X, .6, 3.2, 1, PAPER, 1)
            sill = p.poly(q(212, d1), q(212, d0), (q(212, d0)[0] - sd * 34 * t1, q(212, d0)[1] + 6 * t1), (q(212, d1)[0] - sd * 44 * t1, q(212, d1)[1] + 12 * t1))
            p.put(sill & ~leaf & road, PAPER)
            if t1 < .5:
                continue
            w0 = p.poly(q(140, f(.95)), q(118, f(.95)), q(118, f(.76)), q(140, f(.76)))
            p.put(p.grow(w0)); p.put(w0, RED)
    p.put(p.Y > 206)
    child(p, 25, 199, 1.25, 1, True); child(p, 80, 178, .8, 1, False, True)
    child(p, 295, 199, 1.25, -1, False, True)
    m = p.cap((118, 184), (206, 184), 4) ; p.v[m & (p.Y > 183)] = INK
    wolf(p, 160, 184, 1.0, "walk", 1, 0, 2)
    p.floor(198, 14, 14)
    p.save("end_b")


def gameover():
    p = Cut(7, (-.3, -.95), INK)
    # stone jambs
    row = (p.Y // 17).astype(int)
    p.hatch(p.Y < 240, p.Y + p.X * .12, .5 + np.abs(p.X - 160) * .002, 4.4)
    p.put((p.Y % 17 < 1.7) | (((p.X + (row % 2) * 17) % 34) < 1.7))
    for hw, c_ in ((92, INK), (89, PAPER), (84, INK), (81, PAPER), (77, INK)):
        p.put(p.arch(160, 92, hw, 240, 1.12), c_)
    ring = p.arch(160, 92, 89, 240, 1.12) & ~p.arch(160, 92, 84, 240, 1.12)
    a = np.arctan2(p.Y - 92, p.X - 160)
    p.put(ring & (((a * 14 / math.pi) % 1 < .16) & (p.Y < 92) | (p.Y >= 92) & (p.Y % 15 < 1.6)))
    inner = p.arch(160, 92, 74, 240, 1.12)
    # open tympanum with the moon behind tracery
    sky = inner & (p.Y < 78)
    d = p.rad(176, 44)
    p.hatch(sky, d, .3 + np.clip((d - 26) / 60, 0, .75), 4.4)
    m = p.ell(176, 44, 25) & sky
    p.put(m, PAPER); p.key(m)
    for q in (p.ell(168, 36, 5, 4) & ~p.ell(169, 37.4, 5, 4), p.ell(184, 50, 6, 5) & ~p.ell(185, 51.4, 6, 5), p.ell(172, 56, 3.4, 3) & ~p.ell(173, 57, 3.4, 3)):
        p.put(q)
    for x in (124, 196):
        t = (p.arch(x, 60, 38, 90, 1.1) & ~p.arch(x, 60, 34, 90, 1.1)) & sky
        p.put(p.grow(t) & sky, PAPER); p.put(t)
    t = (np.abs(p.X - 160) < 2) & sky; p.put(p.grow(t) & sky, PAPER); p.put(t)
    b = p.rect(84, 76, 152, 7) & inner; p.put(b, PAPER); p.key(b); p.hatch(p.shrink(b), p.X, .3, 5)
    # planks
    dr = inner & (p.Y >= 83)
    k = ((p.X - 86) // 18.6).astype(int)
    gr = (p.X - 86) % 18.6
    p.hatch(dr, gr * 1.0 + 2.2 * np.sin(p.Y * .05 + k * 2) * np.sin(gr / 18.6 * math.pi), .62, 4.6, wob=.5)
    p.put(dr & (gr < 1.8))
    for y in (100, 164):
        s_ = dr & (np.abs(p.Y - y) < 5)
        p.put(p.grow(s_) & dr, PAPER); p.put(s_)
        for x in range(94, 234, 14):
            p.put(p.ell(x, y, 1.6), PAPER)
    # the pelt
    cx = 158
    L = [(cx, 98), (cx + 13, 100), (cx + 24, 104), (cx + 38, 100), (cx + 52, 92), (cx + 59, 96), (cx + 55, 104), (cx + 43, 114), (cx + 31, 123), (cx + 27, 138), (cx + 30, 152), (cx + 44, 163), (cx + 54, 176), (cx + 51, 184), (cx + 43, 181), (cx + 31, 172), (cx + 18, 168), (cx + 9, 173), (cx + 6, 184), (cx + 3, 197), (cx, 203)]
    hide = L + [(2 * cx - x, y) for x, y in L[::-1]]
    m = p.poly(*hide)
    m |= furry(p, L, 2, 46, 6, 1.0, 4) | furry(p, [(2 * cx - x, y) for x, y in L], 2, 46, 6, math.pi - 1.0, 5)
    p.put(p.grow(m, 3), PAPER); p.put(p.grow(m, 1)); p.put(m)
    g = np.random.default_rng(3)
    for i in range(210):  # fur parted from the spine
        x, y = g.uniform(-52, 52), g.uniform(100, 190)
        q = p.shrink(m, 2)
        if not q[int(y), int(cx + x)]:
            continue
        sgn = 1 if x > 0 else -1
        ln = g.uniform(4, 8)
        e = (cx + x + sgn * ln * .7, y + ln * .75)
        if 0 < e[0] < 319 and q[min(239, int(e[1])), int(e[0])]:
            p.gouge((cx + x, y), e, .8)
    p.curve([(cx, 124), (cx - 1, 146), (cx + 1, 166), (cx, 190)], .9, PAPER)
    # head hanging, face on
    hd = [(cx, 134), (cx + 6, 131), (cx + 9, 122), (cx + 17, 112), (cx + 19, 101), (cx + 21, 86), (cx + 11, 93), (cx, 91)]
    hd = hd + [(2 * cx - x, y) for x, y in hd[::-1]]
    h = p.poly(*hd)
    p.put(p.grow(h, 2), PAPER); p.put(h)
    for sg in (-1, 1):
        q = lambda x, y: (cx + sg * x, y)
        p.stroke(q(5, 108), q(12, 105.5), 1.5, PAPER, .8)          # shut eyes
        p.gouge(q(4, 97), q(9, 101), 1.0); p.gouge(q(16, 91), q(17, 99), 1.1)
        p.gouge(q(13, 110), q(9, 118), 1.0); p.gouge(q(3, 112), q(4, 122), .9); p.gouge(q(9, 112), q(7, 121), .7)
        p.stroke(q(1.5, 130), q(5.6, 127), .6, PAPER)
        p.stroke(q(4.4, 129), q(4.2, 133), .8, PAPER, .3)
    p.gouge((cx, 95), (cx, 104), .8)
    p.put(p.ell(cx, 124.6, 3.2, 2.2), PAPER); p.put(p.ell(cx, 124.8, 2.2, 1.4))
    # nails and what runs from them
    for x, y, l in ((cx, 90, 0), (cx + 53, 98, 26), (cx - 53, 98, 34), (cx + 48, 178, 14), (cx - 48, 178, 10)):
        if l:
            p.stroke((x, y), (x + 1, y + l), 1.9, RED, 1.1); p.put(p.ell(x + 1, y + l, 2, 2.6), RED)
        n = p.ell(x, y, 3.6); p.put(p.grow(n)); p.put(n, PAPER); p.stroke((x - 1, y + 1), (x + 1.6, y - .6), .7)
    p.stroke((cx + 1, 134), (cx + 1, 156), 1.6, RED, 1); p.put(p.ell(cx + 1, 157, 1.8, 2.6), RED)
    p.floor(206, 12, 10)
    p.save("gameover")


ALL = dict(intro1=intro1, intro2=intro2, intro3=intro3, intro4=intro4, end_a=end_a, end_b=end_b, gameover=gameover)

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
