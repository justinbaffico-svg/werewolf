"""The common dead and the living mob. Run from the repo root: python3 art/foes.py

Shared helpers (axis, limb, gait, flame, claws, clip) are also used by bosses.py and folk.py.
"""
import math
from lib import *

S, C = math.sin, math.cos
TAU = math.tau

RAMP.update(
    tan=hx("24140f", "54331f", "8a5b33", "bd8a50", "e2bd82"),
    straw=hx("2f2010", "5f411d", "926a30", "c29a50", "e6c983"),
    leech=hx("10060b", "2a0e18", "4c1a27", "78303a", "b05a58", "dc9c8c"),
    bog=hx("07110f", "11251f", "214035", "3c654a", "6d9068", "b3c496"),
    habit=hx("09080d", "17141b", "2a252e", "443c45", "685d62"),
    russet=hx("180b0b", "3a1a16", "602c20", "86472f", "b0704c"),
    dirt=hx("0d090b", "1d1415", "33231f", "4f382d", "6f5341"),
    pallor=hx("261b20", "57423f", "8f7263", "c4a78b", "ead7b9"),
    mail=hx("10131f", "242b3a", "3f4a5d", "657386", "98a6b3", "ccd6db"),
)
BLACK = (8, 8, 14)
BONE = (239, 231, 203)
CLAW = (230, 226, 206)
WHITE = (255, 250, 236)
HOT = (255, 214, 120)
EMBER = (255, 120, 40)


def axis(p, deg):
    """Local frame: P(along, across) for held things."""
    r = math.radians(deg)
    c, s = C(r), S(r)
    return lambda a, b=0: (p[0] + c * a - s * b, p[1] + s * a + c * b)


def limb(f, a, b, l1, l2, radii, ramp, shade=0.0, bend=1, **k):
    """Two-bone limb. bend=1 knee forward, bend=-1 elbow back. Returns the joint."""
    j = ik(a, b, l1, l2, bend)
    f.chain([a, j, b], radii, ramp, shade=shade, **k)
    return j


def gait(q, stride, lift):
    """Foot path: planted while it travels back, lifted while it swings forward."""
    return stride * C(q), min(0, lift * S(q))


def dots(f, p, pts):
    """Detail pixels at whole offsets from the pixel under p, so faces never smear when p moves."""
    bx, by = math.floor(p[0]), math.floor(p[1])
    for x, y, col in pts:
        f.px(bx + x, by + y, col)


def clip(f, y):
    """Bury everything below row y."""
    f.a[y:] = False
    f.dots = [d for d in f.dots if d[1] < y]


def claws(f, p, deg, n=3, ln=3.5, spread=16, col=CLAW):
    for i in range(n):
        P = axis(p, deg + (i - (n - 1) / 2) * spread)
        f.line(P(1.4), P(1.4 + ln), col)


def flame(f, x, y, s, k, ramp="ember", lean=0.0):
    """Layered tongue of fire, base at x, y; s = height; k = phase."""
    w = S(k * 2.4) * s * .12
    for q, fl in ((1, 1), (.74, 2), (.46, 3), (.24, 4)):
        h, r = s * q, s * .34 * q
        f.poly([(x - r, y - h * .22), (x - r * .75, y - h * .55), (x - r * .5 + w * .6 - lean * h * .5, y - h * .62),
                (x + w - lean * h, y - h), (x + r * .55 + w * .4 - lean * h * .3, y - h * .5), (x + r, y - h * .3), (x + r * .55, y + h * .06), (x - r * .55, y + h * .06)],
               ramp, flat=fl, rim=False, seam=False)


# ---------------------------------------------------------------- crow
def crow(body=(0, 0), wing=None, W=32, H=28, A=(16, 14), sit=False):
    f = Fig(W, H, 2)
    x, y = A[0] + body[0], A[1] + body[1]
    ramp = "crow"
    if sit:
        f.poly([(x - 3, y - 4), (x - 11, y + 1), (x - 10, y + 2.5), (x - 2, y)], ramp, -.1)
        for q in (-1, 1.5):
            f.cap((x + q, y - 3), (x + q + .5, y - .6), .6, .6, "leather", .1)
            f.px(x + q + 1.6, y - .6, (90, 60, 50))
        f.ell((x - .5, y - 6), (5.2, 3.6), 24, ramp, .06)
        f.ell((x + 3.4, y - 10.4), (2.9, 2.7), 0, ramp, .12, seam=False)
        f.poly([(x + 5, y - 11.6), (x + 9.4, y - 9.2), (x + 5, y - 8.8)], "steel", -.32)
        f.poly([(x + 1.6, y - 8), (x - 8, y - 1.6), (x - 3, y - 2.4)], ramp, -.02)
        f.px(x + 4, y - 11, (240, 90, 50))
        return f.render()
    up, fw = wing
    # far wing, tail, body, head, near wing
    def wingp(dx, sh):
        r = (x + 1 + dx, y - 1)
        w = (r[0] - 1 + fw * .5, r[1] - up * .62)
        t = (r[0] - 8 + fw, r[1] - up)
        s_ = 1 if up > 0 else -1
        f.poly([(r[0] + 3, r[1] + .5), (w[0] + 3, w[1]), (w[0], w[1] - s_), t, (t[0] + .6, t[1] + 2.4 * s_), (t[0] - 1.8, t[1] + 3.4 * s_), (t[0] + .4, t[1] + 5 * s_),
                (r[0] - 6.4, r[1] - up * .3), (r[0] - 4, r[1] + .5)], ramp, sh, bulge=.4)
    wingp(1.5, -.22)
    f.poly([(x - 4, y - 1.4), (x - 11, y - 1.6), (x - 12, y + .6), (x - 10, y + 2.2), (x - 4, y + 1.6)], ramp, -.1)
    f.ell((x - .4, y), (5.4, 2.7), 4, ramp, .04)
    f.ell((x + 5.4, y - 1.2), (2.7, 2.3), 0, ramp, .12, seam=False)
    f.poly([(x + 7, y - 2.2), (x + 11.4, y - .2), (x + 7, y + .5)], "steel", -.32)
    wingp(-.6, .08)
    f.px(x + 6, y - 1.8, (240, 90, 50))
    return f.render()


RAMP["crow"] = hx("06060c", "11121f", "20243a", "373f5e", "5c6a90")


def crow_all():
    save_sprite("crow_sit", [crow(sit=True, W=28, H=22, A=(13, 18))], (13, 18))
    save_sprite("crow_fly", [crow((0, 1), (11.5, 3)), crow((0, 0), (6.4, -2)), crow((0, -1.4), (-10, 3)), crow((0, -.4), (-4.4, -1))], (16, 14), 5)


# ---------------------------------------------------------------- revenant
W, H, AX, AY = 64, 48, 28, 44
MAN = (AX, AY)


def revenant(hip=(-1, -12), lean=4, fl=(4, 0), fb=(-4, 0), hand=(12, -14), off=(10, -18), head=(0, 0), jaw=1.0, flow=0.0, sink=0, dirt=0, cl=(10, -5), seed=5):
    f = Fig(W, H, seed)
    o = lambda p: (AX + p[0], AY + p[1] + sink)
    hp = o(hip)
    ch = (hp[0] + lean, hp[1] - 8.5)
    hd = (ch[0] + 2.6 + head[0], ch[1] - 6 + head[1])
    F = lambda x, y: (hp[0] + x - flow * max(0, y + 6) * .5, hp[1] + y - flow * max(0, y) * .3)
    # winding sheet trailing from the crown
    f.poly([(hd[0] - 1, hd[1] - 5), (hd[0] - 5, hd[1] - 1), (ch[0] - 6.5, ch[1] + 3), F(-7, 1), F(-10, 8), F(-7.4, 7), F(-7, 11), F(-4.6, 7.4), F(-3, 10.6), F(-1, 6), (ch[0] + 1, ch[1])], "linen", -.26)
    a = o(off)
    limb(f, (ch[0], ch[1] - 1), a, 6.5, 6.8, [1.9, 1.5, 1.2], "deadskin", -.28, -1)
    claws(f, a, cl[1], 3, 3, 20, (150, 146, 124))
    for foot, sd in ((fb, -.3), (fl, 0)):
        b = o((foot[0], foot[1] - 1.6))
        limb(f, hp, b, 6, 6.2, [2.2, 1.7, 1.2], "deadskin", sd)
        f.cap(b, (b[0] + 3, b[1] + .4), 1.4, 1, "deadskin", sd)
    # ribs
    f.cap(ch, hp, 4.2, 2.4, "deadskin", -.02)
    for i in range(3):
        y = ch[1] + .5 + i * 2.2
        f.line((ch[0] - .6 - i * .8, y), (ch[0] + 3 - i * .8, y + .8), (27, 35, 38))
    # torn loincloth and a band over the shoulder
    f.poly([F(-3.6, -2.6), F(3.4, -2.4), F(4.6, 4), F(3, 3), F(2.6, 7), F(.6, 4), F(-1, 8), F(-3, 4), F(-5, 6)], "linen", -.03)
    f.cap((ch[0] - 3.4, ch[1] - 1), (hp[0] + 1, hp[1] - 2.6), 1.6, 1.3, "linen", 0)
    # shrouded skull
    f.ell((hd[0] - .8, hd[1] - .4), (4.8, 5), 0, "linen", .02)
    f.cap((hd[0] + 1.4, hd[1] + 2.4 + jaw), (hd[0] + 3.6, hd[1] + 2.6 + jaw * 1.2), 1.5, 1.1, "deadskin", -.1)
    f.ell((hd[0] + 1.4, hd[1] + .2), (3.4, 3.6), 0, "deadskin", .12)
    dots(f, hd, [(1, -1, BLACK), (2, -1, BLACK), (1, 0, BLACK), (2, 0, (255, 90, 50)), (4, -1, BLACK), (4, 0, BLACK), (3, 1, (51, 67, 63)), (0, 2, (51, 67, 63))])
    if jaw > .6:
        dots(f, hd, [(1, 2, BONE), (2, 3, BLACK), (3, 2, BONE), (3, 3, BLACK), (4, 3, BLACK), (1, 3, BLACK)])
        if jaw > 1.2:
            dots(f, hd, [(2, 4, BLACK), (3, 4, BLACK)])
    # near arm with a rag sleeve
    b = o(hand)
    sh = (ch[0] + 1, ch[1] - .6)
    j = limb(f, sh, b, 6.5, 7, [2.1, 1.7, 1.4], "deadskin", .1, -1)
    m = ((sh[0] + j[0]) / 2, (sh[1] + j[1]) / 2)
    f.cap(sh, m, 2.6, 2.1, "linen", .02)
    f.poly([(m[0] - 2, m[1]), (m[0] + 2, m[1]), (j[0] + .6, j[1] + 4.6), (j[0] - 1, j[1] + 2.4), (j[0] - 2.4, j[1] + 5)], "linen", -.12)
    claws(f, b, cl[0], 3, 4, 20)
    if dirt:
        mound(f, dirt)
    return f.render()


def reaching():
    """First claw through the turf: two forearms and nothing else."""
    f = Fig(W, H, 5)
    for x0, x1, y1, d, sd in ((-3, -6, -9, -105, -.24), (4, 6.6, -13, -78, .1)):
        e, j = (AX + x1, AY + y1), (AX + (x0 + x1) / 2 + 1.4, AY + y1 * .45)
        f.chain([(AX + x0, AY + 2), j, e], [2.4, 1.7, 1.5], "deadskin", shade=sd)
        f.poly([(AX + x0 - 2.6, AY + 1), (j[0] - 2, j[1] + .6), (j[0] + 2, j[1]), (AX + x0 + 3, AY + 1)], "linen", sd - .1)
        for q in (-1.5, -.5, .5, 1.5):
            P = axis(e, d + q * 34)
            f.line(P(1.6), P(4), (130, 148, 122) if sd > 0 else (86, 105, 90)); f.px(*P(5), CLAW)
    mound(f, 3)
    return f.render()


def mound(f, dirt):
    clip(f, AY)
    d = 9 + dirt
    for i, (dx, r) in enumerate(((-.8, 2.2), (.75, 2.4), (-.35, 3), (.3, 3.2), (0, 2.6))):
        f.ell((AX + 1 + dx * d, AY + .4), (4.4, r * min(1.2, dirt / 3)), 0, "dirt", .04 + .05 * (i % 2), fur=.8)
    clip(f, AY)
    for i, (dx, dy) in enumerate(((-11, -6), (13, -8), (-13, -9), (11, -13), (15, -4))):
        if i < dirt:
            f.px(AX + dx, AY + dy * (.6 + dirt * .12), (111, 83, 65)); f.px(AX + dx + 1, AY + dy * (.6 + dirt * .12), (79, 56, 45))


def revenant_all():
    w = []
    for i in range(6):
        p = i / 6 * TAU
        w.append(revenant(hip=(-1, -12 - abs(S(p)) * .9), lean=4 + .8 * C(p * 2), fl=gait(p, 5, 3), fb=gait(p + math.pi, 5, 1.6), hand=(13 + S(p), -15 + 1.2 * C(p)),
                          off=(12 - S(p), -18 - C(p)), head=(.6 * S(p), .5 * C(2 * p)), flow=.12 + .1 * S(p), jaw=.7 + .5 * abs(S(p))))
    save_sprite("revenant_walk", w, MAN, 8)
    save_sprite("revenant_rise", [
        reaching(),
        revenant(hip=(-1, -12), lean=3, hand=(12, -18), off=(-8, -16), sink=14, dirt=4, cl=(30, 150), jaw=.4),
        revenant(hip=(-1, -12), lean=5, hand=(12, -11), off=(-6, -10), sink=7, dirt=5, cl=(50, 120), head=(0, 1)),
        revenant(hip=(-1, -11), lean=1, hand=(10, -22), off=(7, -25), head=(-1, -1), jaw=1.6, dirt=2, cl=(-30, -50), fl=(4, 0), fb=(-5, 0))], MAN, 8)
    save_sprite("revenant_attack", [
        revenant(hip=(-3, -12), lean=0, hand=(-4, -27), off=(-1, -30), head=(-1, -1), jaw=1.4, cl=(-110, -90), fl=(3, 0), fb=(-6, 0), flow=-.1),
        revenant(hip=(-3, -11), lean=-1, hand=(-6, -28), off=(-4, -30), head=(-1, 0), jaw=1.7, cl=(-130, -110), fl=(5, -2), fb=(-6, 0), flow=-.2),
        revenant(hip=(4, -11), lean=7, hand=(24, -14), off=(22, -20), head=(1, 1), jaw=1.8, cl=(15, 0), fl=(12, 0), fb=(-7, 0), flow=.8),
        revenant(hip=(3, -11), lean=7, hand=(17, -4), off=(15, -7), head=(1, 2), jaw=.8, cl=(60, 50), fl=(10, 0), fb=(-5, 0), flow=.25)], MAN, 6)


# ---------------------------------------------------------------- peasant
PW, PH, PX, PY = 88, 52, 34, 48


def fork(f, p, deg, back=11, fwd=15):
    P = axis(p, deg)
    f.cap(P(-back), P(fwd), .85, .85, "wood", .3)
    f.cap(P(fwd, -2.6), P(fwd, 2.6), .7, .7, "steel", 0)
    for b in (-2.6, 0, 2.6):
        f.cap(P(fwd, b), P(fwd + 6.5, b * .9), .55, .4, "steel", .25, seam=False)


def peasant(hip=(0, -12.5), lean=0, fl=(3, 0), fb=(-3, 0), hand=(6, -13), deg=-12, torch=(-7, -21), head=(0, 0), k=0, back=11, flow=0.0, mouth=False):
    f = Fig(PW, PH, 4)
    o = lambda p: (PX + p[0], PY + p[1])
    hp = o(hip)
    ch = (hp[0] + lean, hp[1] - 8.5)
    hd = (ch[0] + 1 + lean * .3 + head[0], ch[1] - 6.6 + head[1])
    t = o(torch)
    T = axis(t, -100)
    f.cap(T(-4), T(6), 1, 1.3, "wood", .2)
    f.cap(T(5), T(8), 1.9, 1.7, "leather", -.1)
    flame(f, T(8)[0], T(8)[1] + 1, 10, k, lean=flow * .6)
    limb(f, (ch[0] - 1, ch[1] - .6), t, 5.4, 5.6, [2.2, 1.9, 1.7], "russet", -.2, 1)
    f.ell(t, (1.8, 1.8), 0, "skin", -.05)
    for foot, sd in ((fb, -.3), (fl, -.02)):
        b = o((foot[0], foot[1] - 1.9))
        j = limb(f, hp, b, 6, 6.2, [2.7, 2.1, 1.7], "linen", sd - .2)
        f.cap(b, (b[0] + 2.8, b[1] + .4), 1.8, 1.4, "leather", sd - .15)
    f.cap(ch, hp, 4.5, 4, "russet", -.02)
    f.poly([(hp[0] - 4.4, hp[1] - 2), (hp[0] + 4.4, hp[1] - 2), (hp[0] + 5.4, hp[1] + 5.4), (hp[0] + 1, hp[1] + 4.6), (hp[0] - 5.6 - flow * 3, hp[1] + 5.6 - flow)], "russet", .02)
    f.cap((hp[0] - 3.8, hp[1] - 2), (hp[0] + 3.8, hp[1] - 1.8), .8, .8, "straw", -.1)
    # head: stubbled face, blue gugel, straw hat
    f.ell((hd[0] - 1, hd[1] + 1), (4.3, 4.5), 0, "blue", .02)
    f.ell((hd[0] + 1, hd[1] + .8), (3.4, 3.7), 0, "skin", .05)
    f.cap((hd[0] + 4, hd[1] + .8), (hd[0] + 4.6, hd[1] + 1.2), 1, .9, "skin", .1, seam=False)
    f.cap((hd[0] + .6, hd[1] + 3.8), (hd[0] + 3, hd[1] + 3.2), 1.3, 1, "hair", .05, seam=False)
    f.cap((ch[0] - 3, ch[1] - 2.6), (ch[0] + 3, ch[1] - 2.4), 2.3, 2, "blue", .06)
    f.ell((hd[0] - .4, hd[1] - 3.4), (3.7, 2.9), -4, "straw", 0)
    f.cap((hd[0] - 6.4, hd[1] - 1.2), (hd[0] + 6.4, hd[1] - 2.2), 1.1, .9, "straw", .12)
    f.px(hd[0] + 2, hd[1] + .4, BLACK)
    if mouth:
        f.px(hd[0] + 3, hd[1] + 2.4, (60, 12, 14)); f.px(hd[0] + 2, hd[1] + 2.4, (60, 12, 14))
    q = o(hand)
    fork(f, q, deg, back)
    limb(f, (ch[0] + 1, ch[1] - 1), q, 5.4, 5.6, [2.5, 2.1, 1.8], "russet", .1, -1)
    f.ell(q, (1.9, 1.9), 0, "skin", .1)
    return f.render()


def peasant_all():
    A = (PX, PY)
    w = []
    for i in range(6):
        p = i / 6 * TAU
        w.append(peasant(hip=(0, -12.5 - abs(S(p)) * 1.1), lean=1.4, fl=gait(p, 6, 3.6), fb=gait(p + math.pi, 6, 3.6), hand=(7 + S(p) * .8, -13 + .5 * C(2 * p)),
                         deg=-14 + 3 * S(p), torch=(-8 - S(p), -20 + .6 * C(2 * p)), k=i, flow=.35))
    save_sprite("peasant_walk", w, A, 7)
    save_sprite("peasant_attack", [
        peasant(hip=(-2, -12), lean=-1, hand=(-1, -14), deg=-8, torch=(-10, -21), fl=(4, 0), fb=(-5, 0), k=1, back=9),
        peasant(hip=(-3, -11), lean=-2, hand=(-5, -14), deg=-3, torch=(-12, -19), fl=(5, -2), fb=(-6, 0), k=2, back=8, mouth=True),
        peasant(hip=(5, -10.5), lean=6, hand=(20, -15), deg=2, torch=(-5, -22), fl=(13, 0), fb=(-7, 0), k=3, back=14, flow=1, mouth=True),
        peasant(hip=(3, -11), lean=4, hand=(13, -12), deg=10, torch=(-6, -20), fl=(10, 0), fb=(-5, 0), k=4, back=12, flow=.4)], A, 6)


# ---------------------------------------------------------------- hound
def hound(hip=(-8, -11), chest=(4, -12), head=(12, -17), legs=((-10, 0), (-7, 0), (4, 0), (7, 0)), tail=(-15, -18), jaw=0.0, ear=0.0, dip=0.0):
    f = Fig(64, 40, 6)
    o = lambda p: (32 + p[0], 36 + p[1])
    hp, cs, hd = o(hip), o(chest), o(head)
    t = o(tail)
    f.chain([(hp[0] - 2, hp[1] - 1), ((hp[0] + t[0]) / 2 - 1.6, (hp[1] + t[1]) / 2 + 1.4), t], [1.3, 1, .6], "tan", shade=.05)
    f.px(t[0], t[1], WHITE)

    def hind(ft, sd):
        b = o((ft[0], ft[1] - 1.2))
        hock = (b[0] - 2.4, b[1] - 3.8)
        k = ik((hp[0], hp[1] + .6), hock, 4.8, 4.8, 1)
        f.chain([(hp[0], hp[1] + .6), k, hock], [3.1, 2, 1.1], "tan", shade=sd)
        f.chain([hock, b, (b[0] + 2, b[1] + .2)], [1.1, 1, .9], "linen", shade=sd)

    def fore(ft, sd):
        a, b = (cs[0] + 1, cs[1] + 1.6), o((ft[0], ft[1] - 1.2))
        k = ik(a, b, 5.2, 5.2, 1)
        f.chain([a, k], [2.5, 1.5], "tan", shade=sd)
        f.chain([k, b, (b[0] + 2, b[1] + .2)], [1.3, 1, .9], "linen", shade=sd)

    hind(legs[0], -.32); fore(legs[2], -.32)
    m = ((hp[0] * .55 + cs[0] * .45), (hp[1] + cs[1]) / 2 - .6 + dip)
    f.chain([hp, m, cs], [3.2, 2.7, 4.4], "tan", shade=.02)
    f.cap((cs[0] - 2, cs[1] + 2.8), (cs[0] + 2.4, cs[1] + 1.8), 1.6, 2, "linen", -.12, seam=False, rim=False)
    f.ell((m[0] + .6, m[1] - 1), (4.2, 1.9), 0, "russet", -.08, seam=False)
    nk = ((cs[0] * .45 + hd[0] * .55), (cs[1] * .45 + hd[1] * .55))
    f.chain([(cs[0] + 1, cs[1] - 1), nk, hd], [3.6, 2.5, 2.3], "tan", shade=.05, seam=False)
    hind(legs[1], .04)
    ang = 8 + jaw * -6
    P = axis(hd, ang)
    if jaw > .05:
        f.cap(P(1.6, 2), P(6, 2.4 + jaw * 2), 1.1, .8, "red", -.05)
    f.ell(P(0, 0), (3.3, 2.8), ang, "tan", .08, seam=False)
    f.cap(P(2, .5), P(7.4, .8), 1.8, 1.2, "linen", .04, seam=False)
    f.poly([P(-.4, -2.2), P(-3.4 - ear * 3, -1.6 - ear * 1.6), P(-4 - ear * 4, 2.6 - ear * 4), P(-1.4 - ear, 2)], "russet", -.06)
    f.px(*P(8.4, 0), BLACK); f.px(*P(2, -.8), BLACK)
    c0, c1 = P(-3.6, 2), (nk[0] - .4, nk[1] - 2.4)
    f.cap((nk[0] + 1.6, nk[1] + 2.6), (nk[0] - 1.6, nk[1] - 2.2), .9, .9, "red", .16)
    f.px(nk[0] + 2, nk[1] + 3.6, HOT)
    fore(legs[3], .06)
    return f.render()


def hound_all():
    A = (32, 36)
    save_sprite("hound_idle", [hound(), hound(chest=(4, -11.4), head=(12, -15.8), tail=(-16, -15), jaw=.6)], A, 14)
    r = []
    for i in range(6):
        p = i / 6 * TAU
        st = C(p)
        bk = lambda q: (-8 + 9 * C(q), min(0, 4.6 * S(q)))
        fr = lambda q: (6 + 10 * C(q), min(0, 4.6 * S(q)))
        r.append(hound(hip=(-8 - st * 1.6, -11.5 + 1.2 * S(p)), chest=(5 + st * 1.6, -12.5 - 1.2 * S(p)), head=(14 + st * 1.6, -16 - S(p)), tail=(-18 - st, -14 - 2 * S(p)),
                       legs=(bk(p + 2.7), bk(p + 3.2), fr(p - .5), fr(p)), jaw=.7, ear=.7 + .3 * S(p), dip=-1.4 * (1 - st) / 2))
    save_sprite("hound_run", r, A, 4)
    save_sprite("hound_leap", [hound(hip=(-8, -13), chest=(6, -17), head=(15, -21), legs=((-18, -5), (-15, -3), (15, -12), (18, -14)), tail=(-18, -15), jaw=1, ear=1)], A)


# ---------------------------------------------------------------- bowman
def crossbow(f, p, deg, drawn=True, s=1.0):
    P = axis(p, deg)
    f.cap(P(-7 * s, .6), P(8 * s, 0), 1.25 * s, 1 * s, "wood", .3)
    for sg in (-1, 1):
        f.chain([P(7.4 * s, 0), P(6.6 * s, 3.2 * sg * s), P(4 * s, 5.6 * sg * s)], [.95 * s, .8 * s, .55 * s], "steel", shade=.1)
        f.line(P(4 * s, 5.6 * sg * s), P((-1.5 if drawn else 4) * s, 0), (189, 186, 180))
    if drawn:
        f.line(P(-1 * s, -1), P(10 * s, -1), (232, 226, 207))


def bowman(hip=(0, -12.5), lean=0, fl=(3, 0), fb=(-3, 0), hand=(7, -13), off=(10, -13), deg=20, head=(0, 0), flow=0.0, drawn=True, wind=0.0):
    f = Fig(W, H, 7)
    o = lambda p: (AX + p[0], AY + p[1])
    hp = o(hip)
    ch = (hp[0] + lean, hp[1] - 8.6)
    hd = (ch[0] + 1 + lean * .3 + head[0], ch[1] - 6.4 + head[1])
    # quiver and short cloak
    f.poly([(ch[0] + 1, ch[1] - 3), (ch[0] - 5, ch[1] - 1), (ch[0] - 7 - flow * 4, ch[1] + 8), (ch[0] - 8 - flow * 7, ch[1] + 13 - flow * 3), (ch[0] - 4 - flow * 4, ch[1] + 12), (hp[0], hp[1] + 1)], "green", -.16)
    f.cap((hp[0] - 5, hp[1] + 3), (hp[0] - 3.4, hp[1] - 4), 1.8, 1.8, "leather", .05)
    for q in (0, 1.6):
        f.line((hp[0] - 4 + q, hp[1] - 6.4), (hp[0] - 3.8 + q, hp[1] - 8), (232, 226, 207))
    a = o(off)
    limb(f, (ch[0], ch[1] - .6), a, 5.6, 6, [2.2, 1.8, 1.6], "leather", -.22, -1)
    for foot, sd in ((fb, -.3), (fl, 0)):
        b = o((foot[0], foot[1] - 1.9))
        limb(f, hp, b, 6, 6.2, [2.7, 2.2, 1.8], "ink", sd + .22)
        f.cap(b, (b[0] + 2.8, b[1] + .4), 1.8, 1.4, "leather", sd - .1)
        f.cap((b[0], b[1] - 2.6), b, 2, 1.9, "leather", sd - .05, seam=False)
    f.cap(ch, hp, 4.2, 3.5, "leather", -.05)
    f.poly([(hp[0] - 3.8, hp[1] - 2), (hp[0] + 3.8, hp[1] - 2), (hp[0] + 4.6, hp[1] + 4), (hp[0] - 4.8, hp[1] + 4)], "leather", 0)
    f.cap((hp[0] - 3.4, hp[1] - 2), (hp[0] + 3.6, hp[1] - 2), .8, .8, "ink", .3)
    # deep pointed hood
    f.poly([(hd[0] - 2, hd[1] - 4), (hd[0] - 9 - flow * 2, hd[1] + .5 - flow), (hd[0] - 3, hd[1] + 3)], "green", -.1)
    f.ell((hd[0] - .6, hd[1]), (4.7, 5), 0, "green", .03)
    f.ell((hd[0] + 2, hd[1] + .8), (2.7, 3.2), 0, "ink", -.1)
    f.ell((hd[0] + 2.6, hd[1] + 2), (2, 2), 0, "skin", -.12, rim=False)
    f.px(hd[0] + 3, hd[1] + .4, (236, 196, 155)); f.px(hd[0] + 4, hd[1] + .4, (236, 196, 155))
    f.poly([(hd[0] - 1, hd[1] - 4.6), (hd[0] + 4.4, hd[1] - 2.6), (hd[0] + 4.8, hd[1] - .4), (hd[0] + 1, hd[1] - 1.8)], "green", .1, seam=False)
    f.cap((ch[0] - 3.4, ch[1] - 2.2), (ch[0] + 3.4, ch[1] - 2), 2.5, 2.1, "green", .08)
    q = o(hand)
    crossbow(f, ((q[0] + a[0]) / 2 + 1, (q[1] + a[1]) / 2 - 1), deg, drawn)
    limb(f, (ch[0] + 1, ch[1] - 1), q, 5.6, 5.8, [2.4, 2, 1.7], "leather", .12, -1)
    f.ell(q, (1.7, 1.7), 0, "skin", .08)
    return f.render()


def bowman_all():
    save_sprite("bowman_idle", [bowman(), bowman(hip=(0, -12), head=(.6, .4), hand=(7, -12.4), off=(10, -12.4), deg=22)], MAN, 16)
    w = []
    for i in range(4):
        p = i / 4 * TAU + .4
        w.append(bowman(hip=(0, -12.5 - abs(S(p))), lean=1.4, fl=gait(p, 6, 3.4), fb=gait(p + math.pi, 6, 3.4), hand=(7, -13 + .6 * C(2 * p)), off=(10, -13), deg=24 + 3 * S(p), flow=.4 + .15 * S(p)))
    save_sprite("bowman_walk", w, MAN, 8)
    save_sprite("bowman_aim", [bowman(hip=(-1, -11.6), lean=.6, hand=(6, -20), off=(13, -20.5), deg=0, fl=(6, 0), fb=(-5, 0), head=(1, 1)),
                               bowman(hip=(-2, -11.6), lean=-1, hand=(3.4, -21), off=(10.6, -22), deg=-9, fl=(6, 0), fb=(-5, 0), head=(1, .6), drawn=False, flow=.3)], MAN, 12)
    f = Fig(20, 9, 1)
    f.cap((4, 4.5), (13, 4.5), .7, .7, "wood", .4)
    f.poly([(12.5, 2.4), (17.6, 4.5), (12.5, 6.6)], "steel", .3)
    f.poly([(2, 1.6), (4, 1.6), (6.6, 4), (6.6, 5), (4, 7.4), (2, 7.4), (3.6, 4.5)], "linen", .05)
    save_sprite("bolt", [f.render()], (10, 4))


# ---------------------------------------------------------------- bogling
def bogling(body=(0, -8.5), head=(2, -14), fl=(4, 0), fb=(-4, 0), hand=(11, -5), off=(8, -6), jaw=.3, tilt=0.0, blink=False, cl=60):
    f = Fig(56, 40, 9)
    o = lambda p: (26 + p[0], 36 + p[1])
    b, hd = o(body), o(head)
    a = o(off)
    limb(f, (b[0] + 2, b[1] - 3), a, 6, 6, [2, 1.5, 1.4], "bog", -.3, -1)
    claws(f, a, cl, 3, 2.4, 26, (120, 130, 100))
    for ft, sd in ((fb, -.28), (fl, .02)):
        e = o((ft[0], ft[1] - 1.4))
        limb(f, (b[0] - 1, b[1] + 3), e, 4.6, 4.8, [3, 2.2, 1.3], "bog", sd)
        f.poly([(e[0] - 1.4, e[1] - 1), (e[0] + 2, e[1] - 1), (e[0] + 5, e[1] + 1.5), (e[0] - 1.6, e[1] + 1.5)], "bog", sd + .05)
    f.ell(b, (6.6, 6.2), 0, "bog", -.04)
    f.ell((b[0] + 2.4, b[1] + 1.8), (4, 4), 0, "bog", .16, seam=False, rim=False)
    P = axis(hd, tilt)
    f.ell(P(0, 0), (7.6, 5.4), tilt, "bog", .04)
    # gash of a mouth, needle teeth
    f.cap(P(1, 2.6), P(7, 1.8), 1 + jaw * 1.6, .8 + jaw * 1.2, "red", -.3, rim=False)
    for q in (1.4, 3.2, 5, 6.8):
        f.px(*P(q, 1.5 - q * .06 - jaw * .6), BONE)
    for q in (2.4, 5):
        f.px(*P(q, 3 + jaw * 1.2), BONE)
    # lamp eyes
    for dx, r, sh in ((5.2, 1.9, 0), (1.4, 2.6, .1)):
        f.ell(P(dx, -3.8), (r, r), 0, "bog", .1 + sh)
        if not blink:
            c = P(dx + .6, -3.9)
            f.px(*c, (250, 236, 150)); f.px(c[0] - 1, c[1], (222, 190, 90)); f.px(c[0], c[1] + 1, (222, 190, 90)); f.px(c[0] - 1, c[1] + 1, BLACK)
    # drowned weed for hair
    for dx, ln in ((-6.4, 9), (-4, 7), (-1.6, 4)):
        p = P(dx, -2.6)
        f.cap(p, (p[0] - 2, p[1] + ln), 1.1, .6, "green", -.04)
    f.cap(P(-5.6, -3.4), P(.4, -5.4), 1.4, 1.1, "green", 0)
    q = o(hand)
    limb(f, (b[0] + 1, b[1] - 3), q, 6.4, 6.4, [2.4, 1.8, 1.6], "bog", .1, -1)
    claws(f, q, cl, 3, 3, 26)
    clip(f, 36)
    return f.render()


def bogling_all():
    A = (26, 36)
    sw = []
    for i in range(4):
        p = i / 4 * TAU
        f = Fig(36, 18, 9)
        y = 14 + .9 * S(p)
        f.ell((18, y), (7.4, 5), 0, "bog", .04)
        f.cap((11.4, y - 1.6), (18, y - 4.6), 1.3, 1.2, "green", 0)
        f.cap((11.6, y - 2), (8.6 - S(p), 13), 1.1, .6, "green", -.05)
        for dx, r in ((5, 1.9), (1.2, 2.5)):
            f.ell((18 + dx, y - 4), (r, r), 0, "bog", .16)
            if i != 3:
                c = (18 + dx + .6, y - 4.1)
                f.px(*c, (250, 236, 150)); f.px(c[0] - 1, c[1], (222, 190, 90)); f.px(c[0], c[1] + 1, (222, 190, 90)); f.px(c[0] - 1, c[1] + 1, BLACK)
        clip(f, 14)
        for sg in (-1, 1):
            d = 9 + i * 1.5
            f.line((18 + sg * d, 14), (18 + sg * (d + 3), 14), (122, 154, 204))
        f.line((12, 14), (24, 14), (66, 97, 154))
        sw.append(f.render())
    save_sprite("bogling_swim", sw, (18, 14), 9)
    w = []
    for i in range(4):
        p = i / 4 * TAU + .3
        w.append(bogling(body=(.6 * S(p), -8.5 - abs(S(p)) * .9), head=(2 + .8 * S(p), -13.8 - abs(S(p))), fl=gait(p, 4.6, 3), fb=gait(p + math.pi, 4.6, 3),
                         hand=(10 + 3 * S(p), -4 - C(p)), off=(8 - 3 * S(p), -5 + C(p)), tilt=4 * S(p), jaw=.2 + .2 * abs(C(p))))
    save_sprite("bogling_walk", w, A, 7)
    save_sprite("bogling_leap", [bogling(body=(-2, -6.4), head=(1, -11), fl=(5, 0), fb=(-5, 0), hand=(8, -2.4), off=(6, -3), jaw=0, tilt=-6),
                                 bogling(body=(-1, -12), head=(4, -17), fl=(-8, -2), fb=(-11, -4), hand=(17, -20), off=(15, -23), jaw=1.2, tilt=-12, cl=-20)], A, 8)


# ---------------------------------------------------------------- wisp, leech
def wisp_all():
    fr = []
    for i in range(6):
        p = i / 6 * TAU
        f = Fig(28, 36, 3)
        x, y = 14, 20 + .8 * S(p)
        tail = [(x + 2.6 * S(p + 1), y - 13), (x - 5 - S(p) * 1.2, y - 7), (x + 5 + S(p + 2) * 1.2, y - 9)]
        for q, c in ((1, 1), (.74, 2)):
            f.ell((x, y), (6.8 * q, 6.6 * q), 0, "wisp", flat=c, rim=False, seam=False)
            f.poly([(x - 6.6 * q, y), tail[1] if q == 1 else (x - 3 - S(p), y - 6), (x - 2 * q, y - 6 * q), (tail[0][0], y - 13 * q), (x + 2.4 * q, y - 6 * q),
                    tail[2] if q == 1 else (x + 3 + S(p + 2), y - 6), (x + 6.6 * q, y)], "wisp", flat=c, rim=False, seam=False)
        f.ell((x + .8, y + .4), (3.8, 3.8), 0, "wisp", flat=3, rim=False, seam=False)
        # hollow, sorrowing face turned right
        K = (6, 34, 42)
        dots(f, (x, y), [(-1, -2, K), (-1, -1, K), (-1, 0, K), (0, -1, K), (0, 0, K), (3, -2, K), (3, -1, K), (3, 0, K), (4, -1, K), (1, 3, K), (2, 3, K)] + ([(1, 4, K), (2, 4, K)] if i % 3 else []))
        for j in range(2):
            q = (i + j * 3) % 6
            f.px(x + (-7 if j else 7) + S(q) * 1.4, y - 4 - q * 1.8, (120, 220, 192) if q < 4 else (43, 150, 144))
        f.px(x + 1, y - 5, (228, 255, 240))
        fr.append(f.render(outline=(8, 32, 42)))
    save_sprite("wisp", fr, (14, 19), 6)


def leech_all():
    fr = []
    for i in range(4):
        k = (0, .6, 1, .5)[i]  # stretched ... bunched
        f = Fig(36, 18, 4)
        n = 7
        ln = 17.5 - 5 * k
        x0 = 18 - ln / 2 + (1 if i == 3 else 0)
        for j in range(n):
            q = j / (n - 1)
            hump = S(q * math.pi) ** 2 * (3 * k)
            r = 1.4 + 2.2 * S((q * .8 + .1) * math.pi) + .5 * k * S(q * math.pi)
            f.ell((x0 + q * ln, 15 - r - hump), (r + .7, r), 0, "leech", .06 if j % 2 else .0, seam=j > 0)
        hx_, hy_ = x0 + ln, 15 - 2.2
        f.ell((hx_ + 1, hy_ - .4 - k * .5), (2.2, 2), 0, "leech", .22)
        f.px(hx_ + 2.4, hy_ - .4 - k * .5, (72, 10, 18)); f.px(hx_ + 2.4, hy_ + .6 - k * .5, BONE)
        f.px(hx_, hy_ - 2 - k * .5, (255, 200, 170))
        fr.append(f.render())
    save_sprite("leech_crawl", fr, (18, 15), 9)


# ---------------------------------------------------------------- monk
def bonef(f, c, deg, s=1.0):
    P = axis(c, deg)
    f.cap(P(-4.4 * s), P(4.4 * s), 1.1 * s, 1.1 * s, "bone", .12)
    for sg in (-1, 1):
        for b in (-1.3, 1.3):
            f.ell(P(5 * s * sg, b * s), (1.5 * s, 1.4 * s), 0, "bone", .16, seam=False)


def monk(x=0, bob=0.0, lean=2, hand=(9, -15), off=(8, -14), sway=0.0, foot=0.0, bone=None, head=(0, 0), jaw=.4):
    f = Fig(W, H, 11)
    o = lambda p: (AX + p[0], AY + p[1])
    hp = o((x, -13 + bob))
    ch = (hp[0] + lean, hp[1] - 8)
    hd = (ch[0] + 2.6 + head[0], ch[1] - 5.4 + head[1])
    a = o(off)
    limb(f, (ch[0], ch[1]), a, 5.6, 5.8, [2.6, 2.8, 2.2], "habit", -.12, -1)
    f.ell((a[0] + 1.6, a[1] + .4), (1.5, 1.4), 0, "bone", -.2)
    # bone feet under the hem
    for q, sd in ((foot + math.pi, -.25), (foot, .05)):
        g = gait(q, 4.4, 2)
        b = o((x + g[0], g[1] - 1.2))
        f.cap((b[0] - .6, b[1] - 4), b, 1, 1, "bone", sd - .1)
        f.cap(b, (b[0] + 3.2, b[1] + .3), 1.1, .8, "bone", sd)
    # habit
    s = sway
    f.poly([(ch[0] - 4, ch[1] - 2), (ch[0] + 3.6, ch[1] - 1), (hp[0] + 4.6, hp[1] + 1), (hp[0] + 6.4 + s, hp[1] + 9.4), (hp[0] + 3.4 + s, hp[1] + 8.4), (hp[0] + 1.4 + s, hp[1] + 10.6),
            (hp[0] - 2 + s, hp[1] + 9), (hp[0] - 5 + s * 1.4, hp[1] + 11), (hp[0] - 8 + s * 1.6, hp[1] + 9.6), (hp[0] - 5.4, hp[1] - 1)], "habit", .04)
    for q in (-3, .6):
        f.line((hp[0] + q, hp[1] + 1), (hp[0] + q * 1.4 + s, hp[1] + 7), (16, 14, 20))
    f.cap((hp[0] - 4.2, hp[1] - 1), (hp[0] + 4.2, hp[1] - .4), .8, .8, "straw", -.06)
    f.line((hp[0] + 2.6, hp[1]), (hp[0] + 2.8 + s * .5, hp[1] + 5), (194, 154, 80))
    # cowl and skull
    f.poly([(hd[0] - 1, hd[1] - 5), (hd[0] - 7.4, hd[1] + 1), (ch[0] - 5, ch[1] + 2), (ch[0], ch[1])], "habit", -.04)
    f.ell((hd[0] - .8, hd[1]), (5, 5.2), 0, "habit", .08)
    f.ell((hd[0] + 1.8, hd[1] + .5), (3.2, 3.9), 0, "habit", -.6, seam=False, rim=False)
    f.cap((hd[0] + 2, hd[1] + 3 + jaw), (hd[0] + 3.8, hd[1] + 3 + jaw), 1.2, .9, "bone", -.12, rim=False)
    f.ell((hd[0] + 2.2, hd[1] + .4), (2.8, 3), 0, "bone", .08, rim=False, seam=False)
    dots(f, hd, [(1, -1, BLACK), (2, -1, BLACK), (1, 0, BLACK), (2, 0, EMBER), (4, -1, BLACK), (4, 0, EMBER), (3, 1, (90, 77, 74)), (1, 3, BLACK), (3, 3, BLACK), (2, 2, (143, 127, 110)), (4, 2, (143, 127, 110))])
    f.cap((ch[0] - 3.6, ch[1] - 1), (ch[0] + 3, ch[1] - .4), 2.5, 2.2, "habit", .14)
    # sleeve, hand, missile
    b = o(hand)
    if bone is not None:
        bonef(f, (b[0] + .6, b[1] - .4), bone)
    j = limb(f, (ch[0] + .6, ch[1] - .4), b, 6, 6, [2.5, 2.4, 1.1], "habit", .16, -1)
    f.poly([axis(j, 0)(-2, 0), (b[0] - 1.4, b[1] - 1.6), (b[0] + .4, b[1] + 1), ((j[0] + b[0]) / 2, max(j[1], b[1]) + 3.6), (j[0], j[1] + 3)], "habit", .06)
    f.ell(b, (1.8, 1.6), 0, "bone", .1)
    f.px(b[0] + 2, b[1] + .6, BONE)
    return f.render()


def monk_all():
    save_sprite("monk_walk", [monk(bob=-.8 * abs(S(p)), sway=-1.2 * C(p), foot=p, hand=(9, -14 + .6 * S(p)), off=(9, -15 - .5 * S(p)), head=(.4 * S(p), .3)) for p in (.3, .3 + TAU / 4, .3 + TAU / 2, .3 + TAU * .75)], MAN, 9)
    save_sprite("monk_throw", [monk(x=-1, lean=-1, hand=(-9, -26), off=(8, -19), bone=-65, sway=1.4, foot=.2, jaw=.9, head=(-1, 0)),
                               monk(x=2, lean=4, hand=(16, -21), off=(-3, -13), sway=-2.6, foot=.1, jaw=1.6, head=(1, 0)),
                               monk(x=2, lean=5, hand=(13, -8), off=(-4, -13), sway=-1.4, foot=.1, jaw=.6, head=(1, 1))], MAN, 7)
    fr = []
    for i in range(4):
        f = Fig(20, 20, 1)
        bonef(f, (10, 10), i * 45 + 20)
        fr.append(f.render())
    save_sprite("bone", fr, (10, 10), 4)


# ---------------------------------------------------------------- crawler
def crawler_all():
    fr = []
    for i in range(4):
        p = i / 4 * TAU
        f = Fig(36, 28, 5)
        x, y = 18, 24
        by = -9.4 - .8 * abs(S(p))

        def leg(base, reach, q, sd):
            g = gait(q, 2.4, 2.6)
            a, e = (x + base, y + by + 3), (x + reach + g[0], y - .8 + g[1])
            sg = 1 if reach > base else -1
            k1 = (x + base + (reach - base) * .62, y + by - 1.6 + g[1] * .7)
            k2 = (x + reach + g[0] * .7 + sg * .6, y - 4.6 + g[1])
            f.chain([a, k1, k2, e], [.9, 1.0, .75, .5], "bone", shade=sd - .08)
        leg(3, 6, p + 2, -.28); leg(-3, -6, p + 1, -.28)
        f.cap((x + .4, y + by + 4.2), (x + 5, y + by + 4.6), 1.5, 1.2, "bone", -.2)
        f.ell((x - .4, y + by - .4), (6.4, 5.8), 0, "bone", .12)
        f.cap((x + 1.4, y + by + 3), (x + 4.4, y + by + 3), 2.2, 1.7, "bone", .06, seam=False)
        K = (26, 14, 18)
        dots(f, (x, y + by), [(0, -1, K), (1, -1, K), (2, -1, K), (0, 0, K), (1, 0, EMBER), (2, 0, K), (0, 1, K), (1, 1, K), (5, -1, K), (5, 0, EMBER), (4, 0, K), (4, -1, K), (5, 1, K), (3, 2, K), (4, 2, K),
                              (1, 4, K), (3, 4, K), (5, 4, K), (-4, -3, (143, 127, 110)), (-3, -2, (90, 77, 74)), (-3, -1, (90, 77, 74)), (-2, 0, (90, 77, 74))])
        leg(-5, -9.4, p, .04); leg(5, 9.6, p + math.pi, .06)
        fr.append(f.render())
    save_sprite("crawler_walk", fr, (18, 24), 6)


# ---------------------------------------------------------------- gargoyle
def batwing(f, root, wrist, tips, ramp, shade):
    """Membrane from root over wrist to finger tips (front to back), scalloped."""
    pts = [root, wrist]
    for i, t in enumerate(tips):
        pts.append(t)
        if i + 1 < len(tips):
            u = tips[i + 1]
            pts.append(((t[0] + u[0]) / 2 * .72 + wrist[0] * .28, (t[1] + u[1]) / 2 * .72 + wrist[1] * .28))
    f.poly(pts, ramp, shade - .16, bulge=.35)
    for t in tips:
        f.cap(wrist, t, .75, .4, ramp, shade + .14, seam=False)
    f.cap(root, wrist, 1.6, 1.1, ramp, shade + .12, seam=False)
    f.px(wrist[0] + .6, wrist[1] - 1.6, CLAW)


def gar_head(f, hd, ang, jaw):
    P = axis(hd, ang)
    f.poly([P(-1, -2), P(-6.4, -6.6), P(-3.4, .4)], "stone", -.1)
    if jaw:
        f.cap(P(1, 2.6), P(5, 3.4 + jaw * 1.4), 1.3, .9, "stone", -.16)
        f.px(*P(4, 3), (72, 10, 18))
    f.ell(P(0, 0), (3.9, 3.6), ang, "stone", .1)
    f.cap(P(2, 1), P(5.4, 1.4), 1.9, 1.4, "stone", .08, seam=False)
    f.poly([P(.4, -2.6), P(-2.6, -8.6), P(-2.8, -1.4)], "stone", .2)
    f.cap(P(.6, -1.6), P(4, -1.4), .8, .7, "stone", .24, seam=False)
    f.px(*P(2.6, -.4), (255, 170, 60)); f.px(*P(3.4, -.2), (232, 100, 26))
    f.px(*P(4.4, 2.6), CLAW); f.px(*P(6.6, 1), BLACK)


def gar_fly(k, body=(0, 0), wing=None, tilt=-14, legs=None, jaw=1, hd=(8, -5), arms=((10, 5), (12, 3)), A=(36, 32), size=(72, 64)):
    f = Fig(*size, 8)
    x, y = A[0] + body[0], A[1] + body[1]
    r = (x + 1, y - 4)
    wr, tips = wing
    off = lambda t, d: (r[0] + t[0] + d, r[1] + t[1])
    batwing(f, (r[0] + 2, r[1]), off(wr, 4), [off(t, 4) for t in tips], "stone", -.2)
    f.chain([(x - 5, y + 2), (x - 10, y + 5), (x - 14, y + 2 + 2 * S(k))], [1.6, 1.1, .7], "stone", shade=-.05)
    f.poly([(x - 13, y + 2 + 2 * S(k)), (x - 18, y - 1 + 2 * S(k)), (x - 15, y + 5 + 2 * S(k))], "stone", .05)
    legs = legs or ((-7, 9), (-3, 10))
    for (lx, ly), sd in zip(legs, (-.26, 0)):
        e = (x + lx, y + ly)
        limb(f, (x - 4, y + 2), e, 4.6, 5, [2.8, 2, 1.2], "stone", sd)
        claws(f, e, 60, 2, 1.4, 50, (178, 174, 160))
    P = axis((x, y), tilt)
    f.chain([P(-5, .6), P(0, 0), P(4, -1)], [3, 3.4, 4.5], "stone", shade=0)
    for q in (1, 3):
        f.line(P(q, 2), P(q + 2.4, 1), (30, 34, 49))
    for (ax_, ay_), sd in zip(arms, (-.24, .06)):
        e = (x + ax_, y + ay_)
        limb(f, P(4.6, -.4), e, 5, 5, [2.2, 1.8, 1.4], "stone", sd, -1)
        claws(f, e, 30, 2, 2, 60)
    h = (x + hd[0], y + hd[1])
    f.cap(P(4, -2), h, 3.4, 2.8, "stone", .04, seam=False)
    gar_head(f, h, tilt * .3, jaw)
    batwing(f, r, off(wr, 0), [off(t, 0) for t in tips], "stone", .04)
    return f.render()


def gargoyle_all():
    f = Fig(48, 48, 8)
    x, y = 23, 44
    # folded wings rise behind the crouch
    batwing(f, (x - 2, y - 15), (x + 1, y - 30), [(x - 9, y - 25), (x - 11, y - 14), (x - 11, y - 5)], "stone", -.2)
    f.chain([(x - 6, y - 4), (x - 11, y - 2), (x - 14, y - 6)], [1.6, 1.2, .8], "stone", shade=-.05)
    f.poly([(x - 13, y - 5), (x - 17, y - 9), (x - 12, y - 9)], "stone", .06)
    limb(f, (x - 3, y - 6), (x + 1, y - 1.4), 6, 6, [3.4, 2.4, 1.6], "stone", -.28)
    limb(f, (x + 3, y - 14), (x + 8, y - 1.4), 7, 7, [2.4, 2, 1.6], "stone", -.28, -1)
    f.chain([(x - 4, y - 7), (x, y - 12), (x + 3.4, y - 15.4)], [4.2, 4, 4.6], "stone", shade=0)
    f.cap((x + 3, y - 17), (x + 7, y - 20), 3.8, 3.2, "stone", .05, seam=False)
    limb(f, (x - 3, y - 6), (x - 1, y - 1.4), 6.4, 6.4, [4, 2.8, 1.7], "stone", .06)
    f.cap((x - 1, y - 1.5), (x + 2.6, y - 1.3), 1.5, 1.2, "stone", .1)
    gar_head(f, (x + 8.4, y - 20.6), 14, 0)
    batwing(f, (x - 3, y - 16), (x - 3, y - 31), [(x - 12, y - 27), (x - 14.6, y - 16), (x - 13, y - 6)], "stone", .04)
    limb(f, (x + 3.4, y - 13.6), (x + 5.6, y - 1.4), 7, 7, [2.9, 2.3, 1.7], "stone", .12, -1)
    f.cap((x + 5.6, y - 1.5), (x + 8.8, y - 1.3), 1.5, 1.1, "stone", .12)
    for q in (3, 9.6, 11.6):
        f.px(x + q, y - 1, CLAW)
    f.px(x - 1, y - 17, (111, 149, 96)); f.px(x, y - 17, (65, 105, 69)); f.px(x - 5, y - 9, (65, 105, 69)); f.px(x - 4, y - 10, (111, 149, 96))
    save_sprite("gargoyle_perch", [f.render()], (23, 44))
    up = ((-3, -11), [(-6, -24), (-14, -20), (-17, -11), (-13, -2)])
    mid = ((-4, -8), [(-15, -15), (-20, -8), (-18, -1), (-11, 3)])
    dn = ((-3, 3), [(-9, 17), (-15, 13), (-17, 7), (-12, 1)])
    rec = ((-1, -6), [(-12, -5), (-15, 0), (-13, 5), (-8, 5)])
    save_sprite("gargoyle_fly", [gar_fly(0, (0, 2), up), gar_fly(1.5, (0, 0), mid), gar_fly(3, (0, -2.4), dn), gar_fly(4.5, (0, -.6), rec)], (36, 32), 6)
    save_sprite("gargoyle_dive", [gar_fly(1, (0, 0), ((-10, -7), [(-23, -14), (-25, -9), (-22, -4), (-14, -1)]), tilt=34, legs=((-13, 0), (-12, 3)), jaw=2, hd=(8.6, 3), arms=((11, 13), (15, 11.4)))], (36, 32))


# ---------------------------------------------------------------- knight
KW, KH, KX, KY = 88, 60, 36, 54


def sword(f, p, deg, ln=19, w=1.7, ramp="steel"):
    P = axis(p, deg)
    f.poly([P(3, -w), P(ln - 3, -w * .8), P(ln, 0), P(ln - 3, w * .8), P(3, w)], ramp, .2, bulge=.2)
    f.line(P(3, 0), P(ln - 2, 0), (242, 246, 244))
    f.cap(P(-3.4), P(2.4), .9, .9, "leather", .1)
    f.cap(P(2.6, -3.2), P(2.6, 3.2), .95, .95, "gold", 0)
    f.ell(P(-4), (1.3, 1.3), 0, "gold", .1)


def shield(f, c, deg, s=1.0, sh=0.0):
    P = axis(c, deg)
    f.poly([P(-5.2 * s, -8 * s), P(0, -9.4 * s), P(5.2 * s, -8 * s), P(5.4 * s, -1 * s), P(3.4 * s, 6 * s), P(0, 11 * s), P(-3.4 * s, 6 * s), P(-5.4 * s, -1 * s)], "steel", -.08 + sh, bulge=.5)
    f.poly([P(-4 * s, -6.8 * s), P(0, -8 * s), P(4 * s, -6.8 * s), P(4.2 * s, -1 * s), P(2.6 * s, 5.4 * s), P(0, 9 * s), P(-2.6 * s, 5.4 * s), P(-4.2 * s, -1 * s)], "blue", .02 + sh, bulge=.6, seam=False, rim=False)
    f.cap(P(0, -6.6 * s), P(0, 7 * s), .8, .7, "bone", .1, seam=False, rim=False)
    f.cap(P(-3.4 * s, -2.4 * s), P(3.4 * s, -2.4 * s), .8, .8, "bone", .1, seam=False, rim=False)


def knight(hip=(0, -14), lean=0, fl=(4, 0), fb=(-4, 0), hand=(-3, -15), deg=-60, sh=(8, -17), shd=6, head=(0, 0), flow=0.0, arc=None):
    f = Fig(KW, KH, 12)
    o = lambda p: (KX + p[0], KY + p[1])
    hp = o(hip)
    ch = (hp[0] + lean, hp[1] - 9.6)
    hd = (ch[0] + 1 + lean * .3 + head[0], ch[1] - 7.4 + head[1])
    q = o(hand)
    # the shield arm is the far arm: shield drawn last when guarding forward, so torso stays readable behind it
    for foot, sd in ((fb, -.3), (fl, 0)):
        b = o((foot[0], foot[1] - 2.1))
        limb(f, hp, b, 6.6, 6.8, [3.3, 2.6, 2.1], "mail", sd - .1)
        f.cap(b, (b[0] + 3.4, b[1] + .5), 2, 1.4, "steel", sd - .1)
    f.cap(ch, hp, 5.2, 4.2, "mail", 0)
    # surcoat
    f.poly([(ch[0] - 4.4, ch[1] - 2), (ch[0] + 4.6, ch[1] - 2), (hp[0] + 4.4, hp[1] - 1), (hp[0] + 6.4 - flow, hp[1] + 7.6), (hp[0] + 2 - flow, hp[1] + 6.6), (hp[0] + .4 - flow * 2, hp[1] + 8.4),
            (hp[0] - 6 - flow * 4, hp[1] + 8 - flow), (hp[0] - 4.4, hp[1] - 1)], "bluecoat", .02)
    f.line((hp[0] + .4, hp[1]), (hp[0] + .6 - flow, hp[1] + 6), (14, 18, 36))
    f.cap((hp[0] - 4.2, hp[1] - 1), (hp[0] + 4.2, hp[1] - .8), 1, 1, "leather", .15)
    f.px(hp[0] + 3, hp[1] - 1, HOT)
    # great helm
    f.cap((ch[0] - 3.6, ch[1] - 2.4), (ch[0] + 3.6, ch[1] - 2.2), 2.5, 2.4, "mail", .08)
    f.poly([(hd[0] - 4.6, hd[1] - 4.6), (hd[0] - 1, hd[1] - 5.6), (hd[0] + 3.4, hd[1] - 5), (hd[0] + 5.2, hd[1] - 1), (hd[0] + 4.6, hd[1] + 5), (hd[0] - 4, hd[1] + 4.6), (hd[0] - 5, hd[1])], "steel", .06, bulge=.75)
    f.line((hd[0], hd[1] - .6), (hd[0] + 4.6, hd[1] - .6), BLACK); f.line((hd[0] + 1, hd[1] - 1.6), (hd[0] + 4.4, hd[1] - 1.6), (219, 160, 58))
    f.line((hd[0] + 3, hd[1] - 4.4), (hd[0] + 3, hd[1] + 4), (219, 160, 58)); f.px(hd[0] + 3.2, hd[1] - .6, (180, 30, 30))
    for a, b in ((1, 2), (1, 3.6), (4.6, 2)):
        f.px(hd[0] + a, hd[1] + b, (21, 24, 42))
    # sword arm, then shield
    sword(f, q, deg)
    limb(f, (ch[0] - 1, ch[1] - 1), q, 6.2, 6.4, [3, 2.5, 2.1], "mail", -.06, -1)
    f.ell((ch[0] - 1.4, ch[1] - 1.6), (3, 2.7), 0, "steel", .02)
    f.ell(q, (2.1, 2.1), 0, "steel", .1)
    if sh:
        shield(f, o(sh), shd)
    im = f.render()
    return smear(im, KX, KY, arc) if arc else im


RAMP["bluecoat"] = hx("0a0c18", "141a30", "232c49", "3a4769", "62739a")
EDGE = ((255, 255, 246, 255), (170, 200, 226, 255), (84, 110, 150, 255))


def smear(im, ax, ay, arc, cols=EDGE):
    """Crescent slash (cx, cy, r0, r1, a0, a1), same recipe as the hero's."""
    cx, cy, r0, r1, a0, a1 = arc
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            dx, dy = x - (ax + cx), y - (ay + cy)
            r, a = math.hypot(dx, dy * 1.12), math.degrees(math.atan2(dy, dx))
            if a0 <= a <= a1:
                k = (a - a0) / (a1 - a0)
                inner = r1 - (r1 - r0) * S(k * math.pi * .5) * .9
                if inner <= r <= r1:
                    q = (r - inner) / max(.1, r1 - inner)
                    px[x, y] = cols[0] if q > .55 else cols[1] if q > .2 else cols[2]
    return im


def knight_all():
    A = (KX, KY)
    w = []
    for i in range(6):
        p = i / 6 * TAU
        w.append(knight(hip=(0, -14 - abs(S(p)) * 1.1), lean=1, fl=gait(p, 6.4, 3.6), fb=gait(p + math.pi, 6.4, 3.6), hand=(-5 - 1.4 * S(p), -13), deg=158 + 5 * S(p), sh=(8 + S(p), -17 - .6 * C(2 * p)), flow=.4 + .4 * S(p)))
    save_sprite("knight_walk", w, A, 8)
    save_sprite("knight_guard", [knight(hip=(-2, -12.6), lean=1, hand=(-8, -13), deg=150, sh=(9, -21), shd=-4, fl=(6, 0), fb=(-7, 0), head=(0, 1.4))], A)
    save_sprite("knight_attack", [
        knight(hip=(-2, -14), lean=-2, hand=(-5, -29), deg=-125, sh=(8, -16), fl=(4, 0), fb=(-6, 0)),
        knight(hip=(-3, -13.4), lean=-3, hand=(-8, -30), deg=-150, sh=(8, -18), fl=(6, -3), fb=(-6, 0), head=(0, .6)),
        knight(hip=(4, -12.4), lean=5, hand=(15, -18), deg=14, sh=(3, -14), shd=14, fl=(12, 0), fb=(-7, 0), flow=1.2, arc=(6, -18, 17, 32, -100, 34)),
        knight(hip=(4, -12), lean=5, hand=(13, -9), deg=36, sh=(3, -14), shd=14, fl=(12, 0), fb=(-6, 0), flow=.6, head=(0, 1))], A, 6)


# ---------------------------------------------------------------- censer priest
def censer(f, p, k):
    x, y = p
    f.ell((x, y), (3.4, 3), 0, "gold", 0)
    f.poly([(x - 3, y - 1.6), (x, y - 6), (x + 3, y - 1.6)], "gold", .14)
    for q in (-1.6, .2, 2):
        f.px(x + q, y - .2, (255, 240, 168) if (int(k) + int(q)) % 2 else (255, 171, 60))
        f.px(x + q, y + .8, (232, 100, 26))
    f.px(x, y - 6.6, HOT)


def tonsure(f, hd, hair="hair", eye=(255, 150, 60)):
    f.ell((hd[0], hd[1]), (4.3, 4.7), 0, "pallor", .06)
    f.cap((hd[0] - 3, hd[1] - 1.6), (hd[0] - 2.4, hd[1] + 1.6), 1.6, 1.7, hair, .04, seam=False)
    f.cap((hd[0] - 2.4, hd[1] - 2), (hd[0] + 2.8, hd[1] - 2.2), .8, .7, hair, .12, seam=False)
    f.cap((hd[0] + 3.6, hd[1]), (hd[0] + 4.8, hd[1] + 1.2), .8, .9, "pallor", .1, seam=False)
    dots(f, hd, [(1, 0, BLACK), (2, 0, eye), (4, 0, BLACK), (1, 1, (143, 114, 99)), (1, 3, (70, 30, 32)), (2, 3, (70, 30, 32)), (3, 3, (70, 30, 32)), (-1, 1, (196, 167, 139))])


def priest(hip=(0, -14), lean=0, hand=(9, -19), off=(5, -15), ball=(13, -5), k=0, sway=0.0, foot=0.0, head=(0, 0), burn=0.0, trail=(), arc=None, eb=-1):
    f = Fig(KW, KH, 13)
    o = lambda p: (KX + p[0], KY + p[1])
    hp = o(hip)
    ch = (hp[0] + lean, hp[1] - 9)
    hd = (ch[0] + 1.6 + head[0], ch[1] - 7 + head[1])
    s = sway
    for i, (tx, ty, ts) in enumerate(trail):
        flame(f, *o((tx, ty)), ts, k + i)
    a = o(off)
    limb(f, (ch[0], ch[1] - .6), a, 5.8, 6, [2.6, 2.6, 2.2], "linen", -.25, -1)
    f.ell((a[0] + 1.4, a[1]), (1.6, 1.6), 0, "skin", -.1)
    for q, sd in ((foot + math.pi, -.2), (foot, 0)):
        g = gait(q, 4.4, 2)
        b = o((hip[0] + g[0], g[1] - 1.4))
        f.cap(b, (b[0] + 3.4, b[1] + .3), 1.5, 1.1, "leather", sd)
    # alb
    f.poly([(ch[0] - 4, ch[1]), (ch[0] + 4, ch[1]), (hp[0] + 5, hp[1] + 3), (hp[0] + 6.4 + s, hp[1] + 12), (hp[0] - 7.4 + s * 1.6, hp[1] + 12.2), (hp[0] - 5, hp[1] + 2)], "linen", -.08)
    for q in (-3.4, 0, 3):
        f.line((hp[0] + q, hp[1] + 6), (hp[0] + q * 1.4 + s, hp[1] + 10.6), (86, 86, 106))
    # chasuble with a gold orphrey
    f.poly([(ch[0] - 3, ch[1] - 4), (ch[0] + 3, ch[1] - 4), (ch[0] + 5.6, ch[1] + 2), (hp[0] + 5.4, hp[1] + 3), (hp[0] + 1 + s * .5, hp[1] + 8), (hp[0] - 4 + s, hp[1] + 6.6), (ch[0] - 6, ch[1] + 5), (ch[0] - 5.4, ch[1])], "red", -.02)
    f.cap((ch[0] + 1, ch[1] - 2), (hp[0] + 1.2 + s * .4, hp[1] + 6.4), .9, .9, "gold", .08, seam=False)
    f.cap((ch[0] - 3.4, ch[1] + 2), (ch[0] + 4.6, ch[1] + 1.4), .8, .8, "gold", .04, seam=False)
    # tonsured head, sunken face
    tonsure(f, hd)
    f.cap((ch[0] - 2.4, ch[1] - 3), (ch[0] + 3, ch[1] - 2.8), 1.6, 1.5, "linen", .06)
    # chain and censer
    q, c = o(hand), o(ball)
    n = int(math.hypot(c[0] - q[0], c[1] - 6 - q[1]))
    for i in range(1, n + 1):
        t = i / max(1, n)
        f.px(q[0] + (c[0] - q[0]) * t, q[1] + (c[1] - 6 - q[1]) * t, (219, 160, 58) if i % 2 else (100, 54, 17))
    if burn:
        flame(f, c[0], c[1] - 1, 7 + burn * 5, k)
    censer(f, c, k)
    limb(f, (ch[0] + 1, ch[1] - 1), q, 6, 6.2, [2.7, 2.6, 2.4], "linen", .02, eb)
    f.ell(q, (1.9, 1.9), 0, "pallor", .14)
    if not burn:  # drifting incense
        for i in range(4):
            f.px(c[0] - 1 + 1.6 * S(k * 1.6 + i * 1.3) - i * .8, c[1] - 9 - i * 2.4, ((138, 138, 150), (110, 112, 128), (86, 86, 106), (64, 66, 84))[i])
    im = f.render()
    return smear(im, KX, KY, arc, ((255, 240, 168, 255), (255, 150, 50, 255), (168, 44, 12, 255))) if arc else im


def censer_all():
    A = (KX, KY)
    w = []
    for i in range(4):
        p = i / 4 * TAU + .3
        w.append(priest(hip=(0, -14 - .7 * abs(S(p))), lean=1, foot=p, sway=-1.2 * C(p), ball=(13 + 3 * S(p), -6 - .8 * abs(S(p))), hand=(10, -19), k=i))
    save_sprite("censer_walk", w, A, 9)
    save_sprite("censer_swing", [
        priest(hip=(-2, -13.6), lean=-2, hand=(-6, -21), ball=(-19, -10), sway=1.6, k=0, burn=.3, off=(7, -17), foot=.2),
        priest(hip=(-1, -14), lean=-1, hand=(-8, -29), ball=(-18, -35), sway=1, k=1, eb=1, burn=.8, off=(8, -17), foot=.1),
        priest(hip=(3, -13), lean=4, hand=(13, -24), ball=(30, -19), sway=-2.4, k=2, burn=1, off=(-2, -14), foot=.1, head=(1, 0), arc=(9, -25, 21, 28, -115, -2)),
        priest(hip=(3, -13), lean=4, hand=(13, -17), ball=(21, -4.4), sway=-1.4, k=3, burn=.5, off=(-1, -14), foot=.1, head=(1, 1))], A, 7)
    fr = []
    for i in range(3):
        f = Fig(30, 22, i)
        x, y = 19, 11
        w_ = (0, 1.4, -1.2)[i]
        for q, c in ((1, 1), (.76, 2), (.5, 3), (.26, 4)):
            f.poly([(x, y - 6 * q), (x - 6 * q, y - 5 * q), (x - 11 * q, y - 6 * q + w_), (x - 9 * q, y - 2 * q), (x - 16 * q, y + w_ * .8), (x - 9 * q, y + 2.4 * q), (x - 12 * q, y + 5.6 * q + w_ * .5), (x - 5 * q, y + 5 * q), (x, y + 6 * q)], "ember", flat=c, rim=False, seam=False)
            f.ell((x, y), (6 * q, 5.8 * q), 0, "ember", flat=c, rim=False, seam=False)
        f.px(5 + i, 5 + i * 5, (255, 171, 60))
        fr.append(f.render(outline=(60, 8, 8)))
    save_sprite("fireball", fr, (17, 11), 4)


def foes_all():
    crow_all(); revenant_all(); peasant_all(); hound_all(); bowman_all(); bogling_all(); wisp_all(); leech_all()
    monk_all(); crawler_all(); gargoyle_all(); knight_all(); censer_all()


if __name__ == "__main__":
    foes_all()
