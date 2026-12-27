"""WEREWOLF wordmark and the app icon. Letterforms are original, drawn as polygons.

Run from the repo root:  python3 art/logo.py
"""
import math, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import OUT, RAMP, hx
from scenery import Can, bayer, fractal, pnoise, quant

INK, BONE, SHADE, RED = (12, 9, 16), (240, 230, 204), (176, 160, 138), (170, 28, 28)

# Letters on a 0-100 high grid; strokes flare into blade serifs. Holes are listed second.
E = [[(0, 0), (52, 0), (58, 22), (50, 17), (42, 13), (24, 14), (24, 41), (38, 41), (44, 33), (45, 62), (38, 54), (24, 54), (24, 85), (42, 86), (52, 80), (60, 72), (54, 100), (0, 100), (7, 88), (7, 11)]]
R_ = [[(0, 0), (36, 0), (52, 7), (58, 20), (57, 35), (49, 46), (40, 51), (50, 68), (62, 86), (74, 100), (52, 104), (40, 88), (28, 56), (24, 56), (24, 88), (32, 100), (0, 100), (7, 88), (7, 11)], [(24, 13), (33, 13), (40, 20), (40, 34), (34, 42), (24, 43)]]
L = [[(0, 0), (32, 0), (24, 11), (24, 85), (40, 86), (50, 79), (58, 68), (54, 100), (0, 100), (7, 88), (7, 11)]]
F = [[(0, 0), (54, 0), (61, 24), (52, 17), (43, 13), (24, 14), (24, 42), (38, 42), (45, 33), (46, 64), (38, 55), (24, 55), (24, 90), (30, 112), (17, 104), (7, 88), (7, 11)]]
W_ = [[(-4, 0), (24, 0), (20, 9), (31, 62), (44, 22), (40, 6), (62, 6), (59, 18), (70, 62), (83, 11), (78, 0), (104, 0), (97, 10), (77, 100), (69, 118), (62, 98), (50, 54), (36, 98), (30, 118), (22, 100), (4, 12)]]


def put(c, letter, x, y, sx, sy, tilt=0.0):
    P = lambda q: (x + q[0] * sx + (q[1] - 50) * tilt * sy, y + q[1] * sy)
    m = c.poly([P(q) for q in letter[0]])
    for h in letter[1:]:
        m &= ~c.poly([P(q) for q in h])
    return m


def logo():
    w, h = 264, 84
    c = Can(w, h, seed=5)
    k = .91  # overall tightness
    letters, x = [], 7
    for ch, sx, sy, y, adv in (("W", .50, .60, 7, 47), ("E", .46, .50, 13, 28), ("R", .46, .50, 13, 32), ("E", .46, .50, 13, 26),
                               ("W", .47, .56, 11, 47), ("O", 0, 0, 13, 32), ("L", .46, .50, 13, 26), ("F", .50, .60, 7, 20)):
        letters.append((ch, x, y, sx * k, sy))
        x += adv * k
    body = np.zeros((h, w), bool)
    moon = None
    for ch, x, y, sx, sy in letters:
        if ch == "O":
            moon = (x + 13.4, 38)
            continue
        body |= put(c, dict(W=W_, E=E, R=R_, L=L, F=F)[ch], x, y, sx, sy)
    ox, oy = moon
    disc = c.ell(ox, oy, 14.6, 25)
    ring = disc & ~c.ell(ox + 2.2, oy - 1, 8.2, 17.5)
    # the O is a crescent closing on a wolf's eye
    pupil = c.poly([(ox + 2.2, oy - 17), (ox + 4.8, oy - 6), (ox + 5, oy + 3), (ox + 2.4, oy + 15), (ox - .4, oy + 4), (ox - .4, oy - 6)])
    glint = c.ell(ox + 6.6, oy - 7, 1.5, 2.6)
    body |= ring
    inner = disc & ~ring
    # three claw strokes torn through the last letters
    claws = np.zeros_like(body)
    for i in range(3):
        a, b = (166 + i * 9, 4 + i * 2), (144 + i * 9, 80 - i * 3)
        m = ((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2)
        claws |= c.cap(a, m, .3, 1.6) | c.cap(m, b, 1.6, .3)
    # chisel marks: notches bitten from the edges
    n = pnoise(h, w, 3.0, 8)
    edge = body & (c.sh(~body, 1, 0) | c.sh(~body, -1, 0) | c.sh(~body, 0, 1) | c.sh(~body, 0, -1))
    body &= ~(edge & (n > .72))
    cut = body & ~claws
    solid = body | inner
    grow = solid.copy()
    for i in range(3):
        grow = grow | c.sh(grow, 1, 0) | c.sh(grow, -1, 0) | c.sh(grow, 0, 1) | c.sh(grow, 0, -1)
    drop = c.sh(grow, 2, 3)
    c.fill(drop | grow, [INK], 0)
    rd = c.sh(cut, 2, 2) & ~cut & grow
    c.fill(rd, [RED], 0)
    c.fill(inner, [RED], 0)
    c.fill(pupil & disc, [INK], 0)
    c.fill(glint & inner, [(255, 190, 96)], 0)
    c.fill(cut, [BONE], 0)
    # carved shading: strokes in the lower right of every stem
    dn = c.sh(cut, -1, 0) & c.sh(cut, -2, 0) & c.sh(cut, -3, 0)
    band = cut & ~dn
    c.fill(band & ((c.Y + (n * 3).astype(int)) % 3 == 0), [INK], 0)
    low = cut & (c.Y > 44) & ((c.X * .5 + c.Y) % 5 < 1.1) & (n > .42)
    c.fill(low, [SHADE], 0)
    c.fill(claws & grow, [INK], 0)
    c.image().save(f"{OUT}/logo.png")


def icon():
    """128 px pixel painting, shown at 4x."""
    N = 128
    c = Can(N, N, seed=9)
    X, Y = c.X + .5, c.Y + .5
    SKY = hx("0a0a18", "10122a", "1a1d3e", "28305a", "3d4a78")
    d = np.hypot(X - 66, Y - 54)
    f = fractal(N, N, 30, 6, 2.2)
    c.fill(np.ones((N, N), bool), SKY, 3.6 - np.clip(d - 48, 0, 99) / 17 + (f - .5) * 3, .9)
    g = np.random.default_rng(3)
    for _ in range(26):
        c.dot(g.integers(0, 128), g.integers(0, 70), SKY[4])
    MOON = hx("8f8f98", "b4b2ae", "d3cdb8", "ebe3c8", "faf4dc")
    n1 = fractal(N, N, 20, 21, 1.3, 3)
    t = 3.4 - np.clip((n1 - .5) * 9, 0, 1) * 1.5
    for _ in range(16):
        a, q, r = g.uniform(0, 6.28), g.uniform(.1, .92), g.uniform(3, 8)
        cx, cy = 66 + math.cos(a) * q * 48, 54 + math.sin(a) * q * 48
        e = np.hypot(X - cx, (Y - cy) * 1.1) / r
        t += np.where(e < 1, ((X - cx) * .5 + (Y - cy) * .85) / r * .8 - .3, 0) + np.where((e >= 1) & (e < 1.25), -((X - cx) * .5 + (Y - cy) * .85) / r * .4, 0)
    c.fill(c.ell(66, 54, 50), MOON, t, .8)
    c.fill(c.ell(66, 54, 50) & ~c.ell(66, 54, 48.6), MOON, 1.6, .6)

    FUR = hx("07070f", "12131f", "20233a", "343a55", "525c7b", "7f8cab", "b4c3d6")
    O = (6, 5, 12)

    def part(m, base, flow=0.0, tex=2.4, seed=0, dirv=(.8, .6), line=True):
        """Fur mass: streaky noise combed along dirv, lit from the upper left rim."""
        u = X * dirv[0] + Y * dirv[1]
        v = -X * dirv[1] + Y * dirv[0]
        nn = pnoise(N, N, 2.6, 40 + seed)
        st = nn[(v * 1.0).astype(int) % N, (u * .28).astype(int) % N]
        tt = base + (st - .5) * tex * 2
        tt = tt + np.where(c.rim(m, 1, 1), 1.6, 0) + np.where(c.rim(m, 0, 2), .8, 0) - np.where(c.rim(m, -1, -1), 1.0, 0)
        if line:
            e = (c.sh(m, 1, 0) | c.sh(m, -1, 0) | c.sh(m, 0, 1) | c.sh(m, 0, -1)) & ~m
            c.rgb[e] = O
        c.fill(m, FUR, tt, .5)

    def tufts(pts, ln, ang, n, r, seed):
        q = np.random.default_rng(seed)
        m = np.zeros((N, N), bool)
        P = np.array(pts, float)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        for t in np.linspace(0, s[-1], n):
            x, y = np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])
            a = ang + q.uniform(-.3, .3)
            l = ln * q.uniform(.6, 1.25)
            m |= c.poly([(x - math.sin(a) * r, y + math.cos(a) * r), (x + math.cos(a) * l, y + math.sin(a) * l), (x + math.sin(a) * r, y - math.cos(a) * r)])
        return m
    # ruff and shoulders, in layers from back to front
    neck = c.poly([(20, 128), (17, 96), (22, 74), (34, 58), (56, 48), (78, 60), (88, 84), (94, 108), (100, 128)])
    neck |= tufts([(16, 122), (17, 98), (22, 76), (33, 58)], 13, math.pi * .93, 9, 5, 1)
    part(neck, 1.9, seed=1, dirv=(-.35, .94))
    for i, (yy, b) in ((2, (116, 1.9)), (1, (100, 2.3)), (0, (84, 2.6))):
        m = tufts([(26 - i * 3, yy), (46, yy + 8), (66, yy + 8), (84 + i * 4, yy + 2)], 20, math.pi * .56, 9, 7, 5 + i)
        part(m, b, seed=2 + i, dirv=(-.2, .98))
    # far ear, then skull
    part(c.poly([(60, 40), (68, 10), (80, 36)]), 1.4, seed=7, dirv=(.2, .98))
    part(c.poly([(64, 36), (69, 19), (75, 36)]), 0, tex=.4, seed=7, line=False)
    # lower jaw, dropped open
    jaw = c.poly([(56, 78), (70, 84), (84, 93), (100, 101), (106, 97), (109, 101), (104, 109), (92, 111), (76, 105), (62, 98), (50, 90)])
    part(jaw, 2.4, seed=8, dirv=(.9, .42))
    mouth = c.poly([(60, 74), (78, 70), (112, 69), (107, 84), (105, 97), (92, 95), (74, 87), (62, 82)])
    c.fill(mouth, hx("16040a", "3a0a12", "5c1018"), 2.2 - (Y - 68) / 16, .5)
    tongue = c.poly([(66, 80), (80, 80), (94, 86), (102, 91), (98, 97), (84, 93), (70, 87)])
    c.fill(tongue, RAMP["red"], 3.0 - (Y - 80) / 9 + (c.rim(tongue, 0, 1) * .9), .5)
    # head and muzzle
    head = c.poly([(30, 46), (40, 34), (54, 29), (68, 33), (78, 42), (92, 48), (108, 53), (117, 57), (119, 64), (114, 70), (102, 71), (88, 72), (76, 75), (66, 82), (58, 90), (46, 88), (36, 78), (29, 62)])
    head |= tufts([(30, 48), (30, 62), (36, 78), (46, 88)], 12, math.pi * .8, 8, 5, 11)
    part(head, 3.5, seed=9, dirv=(.92, .38))
    cheek = tufts([(40, 58), (46, 68), (56, 76), (62, 78)], 15, math.pi * .72, 7, 5, 13)
    part(cheek, 3.9, seed=10, dirv=(-.7, .7))
    top = c.poly([(58, 36), (70, 38), (82, 46), (104, 54), (100, 58), (84, 55), (70, 50)])  # moonlit bridge of the nose
    c.fill(top, FUR, 4.9 + (c.n - .5) * 3, .7)
    # near ear
    ear = c.poly([(33, 46), (28, 24), (33, 5), (45, 18), (56, 33), (48, 42)])
    part(ear, 3.0, seed=11, dirv=(.35, .94))
    inn = c.poly([(38, 40), (34, 25), (36, 14), (43, 24), (49, 35)])
    c.fill(inn, FUR, 1 + (X - 34) * .06 + (c.fine - .5) * 1.4, .4)
    # snarl: wrinkles over the muzzle, black lip, gums, fangs
    for i in range(5):
        x = 80 + i * 5.6
        c.line((x, 54.5 + i * .6), (x + 3, 58 + i * .4), FUR[1]); c.line((x + 3, 58 + i * .4), (x + 1.6, 63), FUR[1])
        c.line((x + 1, 54.5 + i * .6), (x + 4, 58 + i * .4), FUR[6])
    lip = [(62, 80), (72, 73), (84, 69.5), (98, 69), (112, 69)]
    for a, b in zip(lip, lip[1:]):
        c.fill(c.cap(a, b, 1.7), [O], 0)
        c.fill(c.cap((a[0], a[1] + 1.8), (b[0], b[1] + 1.8), .9), RAMP["red"], 2)
    T = lambda pts: (c.fill(c.poly(pts), RAMP["bone"], 4.2 - (X - pts[0][0]) * .28, .3))
    T([(100, 70), (108, 70), (105.5, 88)]); T([(109.5, 69), (114, 69), (112.4, 77)])
    for x, l in ((94, 7), (88, 8), (82, 7), (76, 7), (71, 5)):
        T([(x - .5, 71 if x > 80 else 74), (x + 4.4, 71 if x > 80 else 73), (x + 2, 71 + l + (0 if x > 80 else 2))])
    for (x, y, l) in ((98, 98, 17), (90, 96, 7), (84, 93, 7), (78, 90, 6), (72, 87, 5)):
        T([(x, y), (x + 5, y + 1.6), (x + (3.6 if l > 9 else 2.4), y - l)])
    for a, b in (((66, 88), (80, 95)), ((80, 95), (100, 102))):
        c.fill(c.cap(a, b, 1), [O], 0)
    for (x, y0, y1) in ((103, 88, 93), (91, 80, 85)):
        c.line((x, y0), (x, y1), (214, 226, 232))
    # nose
    c.fill(c.ell(115, 58.5, 5.4, 4.6), [O], 0)
    c.fill(c.ell(113.8, 56.4, 2.4, 1.1), FUR, 5)
    c.fill(c.ell(117.6, 60.4, 1.2, .9), [(40, 12, 18)], 0)
    # eye: burning slit under a heavy brow
    c.fill(c.poly([(58, 48), (70, 47), (82, 55), (72, 58), (62, 55)]), [O], 0)
    c.fill(c.poly([(63, 51), (70, 50), (78, 55), (71, 56), (65, 54)]), RAMP["ember"], 2.4 + (70 - np.abs(X - 70)) * .02, .3)
    c.fill(c.poly([(66, 51.4), (71, 51), (75, 54), (70, 55)]), RAMP["ember"], 4)
    c.fill(c.rect(70, 50.5, 1.6, 5), [O], 0)
    c.fill(c.poly([(54, 42), (66, 43), (80, 51), (83, 55), (70, 50.5), (58, 49)]), FUR, 4.6 + (c.rim(c.poly([(54, 42), (66, 43), (80, 51), (83, 55), (70, 50.5), (58, 49)]), 0, 1)) * 1.6, .5)
    for a in ((84, 60), (88, 63), (93, 61), (91, 66), (97, 65)):
        c.dot(*a, O)
    im = c.image().convert("RGB")
    big = im.resize((512, 512), 0)
    big.save(f"{OUT}/icon512.png")
    from PIL import ImageFilter
    big.resize((74, 74), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8, 70, 2)).save(f"{OUT}/icon_miyoo.png")


if __name__ == "__main__":
    logo()
    icon()
