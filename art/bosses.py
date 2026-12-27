"""The five great enemies of Wintermere. Run from the repo root: python3 art/bosses.py"""
from foes import *

RAMP.update(
    bronze=hx("14100f", "33271c", "5d4628", "8c6c37", "c09a50", "e8cc86"),
    ash=hx("1b181e", "3a353d", "655f68", "938d90"),
    pale=hx("33323f", "5e5c6a", "938f96", "c4bfb8", "ebe5d3"),
)
DARK = (20, 8, 10)


def rnd(seed):
    return np.random.default_rng(seed).random


def pelt(f, a, b, ra, rb, ramp, n, seed=1, deg=200, ln=3):
    """Comb short lighter and darker strokes into fur already painted with this ramp."""
    g, cols = rnd(seed), RAMP[ramp]
    look = {c: i for i, c in enumerate(cols)}
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    for i in range(n):
        t, u = g(), g() * 1.7 - .85
        r = ra + (rb - ra) * t
        x, y = a[0] + dx * t - dy / L * u * r, a[1] + dy * t + dx / L * u * r
        w = math.radians(deg + (g() - .5) * 50)
        d = -1 if i % 5 < 3 else 1
        for k in range(ln):
            q = int(x + C(w) * k), int(y + S(w) * k)
            if 0 <= q[0] < f.w and 0 <= q[1] < f.h and f.a[q[1], q[0]]:
                j = look.get(tuple(int(v) for v in f.rgb[q[1], q[0]]))
                if j is not None:
                    f.rgb[q[1], q[0]] = cols[max(1, min(len(cols) - 1, j + d))]


def tuft(f, p, deg, ln, w, ramp, shade=0.0, seam=False):
    P = axis(p, deg)
    f.poly([P(-w * .4, -w), P(ln * .55, -w * .5), P(ln, 0), P(-w * .4, w)], ramp, shade, seam=seam, bulge=.4)


def ruff(f, pts, degs, ln, w, ramp, shade=0.0, seed=3, n=6):
    """Row of tufts along a polyline."""
    g = rnd(seed)
    for i in range(n):
        q = i / max(1, n - 1) * (len(pts) - 1)
        k = min(len(pts) - 2, int(q))
        t = q - k
        p = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t
        d = degs[0] + (degs[1] - degs[0]) * i / max(1, n - 1)
        tuft(f, p, d + (g() - .5) * 26, ln * (.75 + g() * .5), w, ramp, shade + (i % 3 - 1) * .08)


def wolfhead(f, hd, ang, K, jaw, ramp, eye=((255, 74, 40), HOT), ear=0.0, belly=None, dead=False, seed=2):
    """Great wolf's head, muzzle along ang degrees. K = 1 is the Old Wolf."""
    Q = axis(hd, ang)
    P = lambda a, b=0: Q(a * K, b * K)
    f.poly([P(-4, -5), P(-13 - ear, -15 + ear), P(-9 - ear, -16 + ear), P(1, -7)], ramp, -.22)
    if jaw > .05:
        f.poly([P(2, 1), P(20, 2), P(17 - 3 * jaw, 4.6 + jaw * 9.4), P(4, 6 + jaw * 3)], [DARK, (58, 8, 14), (110, 18, 26)], .0, seam=False, rim=False)
        f.chain([P(4, 4 + jaw * 2.4), P(10, 4 + jaw * 5), P(15 - jaw * 2, 2.4 + jaw * 7)], [1.8 * K, 1.8 * K, 1.1 * K], "red", shade=.1, seam=False, rim=False)
        for a, h in ((16.6 - 2.6 * jaw, 4.4), (13 - 2 * jaw, 2.4), (10 - 1.4 * jaw, 2.2)):
            b = 4 + jaw * (a * .57)
            f.poly([P(a - 1.1, b), P(a + .2 + jaw * .8, b - h), P(a + 1.2, b)], "bone", .2, seam=False, rim=False)
    f.cap(P(1, 5 + jaw * 2.2), P(16 - 2.6 * jaw, 4.8 + jaw * 9.2), 3.5 * K, 1.9 * K, belly or ramp, -.14)
    tuft(f, P(9 - jaw, 7.4 + jaw * 5.6), ang + 110, 4 * K, 1.6 * K, ramp, -.2)
    f.ell(P(0, 0), (9.6 * K, 8.4 * K), ang, ramp, -.06, fur=.8, seam=False)
    ruff(f, [P(-3, -5), P(-5, 1), P(-2, 7)], (ang + 200, ang + 130), 8 * K, 2.8 * K, ramp, -.04, seed, 5)
    f.cap(P(4, .4), P(19, 1.5), 5.4 * K, 3.1 * K, ramp, -.02, seam=False)
    # snarl creases, lips, fangs
    for a in (11, 14):
        f.cap(P(a, -2.6), P(a + 1.6, .4), .5, .5, ramp, -.42, seam=False, rim=False)
    f.cap(P(5, 5), P(20.4, 4.2), .7 * K, .7 * K, [DARK, DARK, (58, 8, 14)], -.3, seam=False, rim=False)
    for a, h in ((19, 5.6), (15.6, 2.8), (13, 3.2), (10.4, 2.6), (7.8, 2.2)):
        f.poly([P(a - 1.2, 3.4), P(a + 1.3, 3.4), P(a + .3, 3.8 + h)], "bone", .22, seam=False, rim=False)
    f.cap(P(-1, -5), P(7.6, -3.2), 2 * K, 1.2 * K, ramp, .16, seam=False)
    f.ell(P(21.6, .2), (1.9 * K, 1.7 * K), ang, "ink", .06, seam=False)
    # torn near ear
    f.poly([P(-6, -4), P(-12 - ear * 1.4, -19 + ear * 1.6), P(-7.4 - ear, -14 + ear), P(-5 - ear, -17 + ear * 1.2), P(2.4, -6)], ramp, .1)
    f.poly([P(-4.6, -6), P(-9.6 - ear * 1.2, -15 + ear * 1.5), P(-1, -7)], "red", -.42, seam=False, rim=False)
    e = P(5, -1.6)
    f.ell(P(5.2, -1), (3.3 * K, 2.3 * K), ang + 14, [DARK, (42, 15, 19) if ramp == "oldwolf" else (8, 20, 26)], -.3, seam=False, rim=False)
    pelt(f, P(-7, 0), P(12, 0), 7 * K, 3 * K, ramp, int(34 * K), seed, ang + 180, 3 if K > .8 else 2)
    if dead:
        dots(f, e, [(0, 0, DARK), (1, 0, DARK), (-1, 0, DARK)])
    else:
        dots(f, e, [(-1, -1, DARK), (0, -1, eye[0]), (1, 0, eye[1]), (0, 0, eye[1]), (-1, 0, eye[0]), (2, 0, eye[0]), (1, -1, DARK), (0, 1, DARK), (1, 1, DARK)] + ([(2, 1, eye[0]), (-2, -1, eye[0]), (-1, 1, eye[0]), (0, 1, eye[0]), (1, 1, eye[0]), (1, 2, DARK), (2, 2, DARK)] if K > .7 else []))
    return P


# ---------------------------------------------------------------- Sir Guy the Huntsman
GW, GH, GX, GY = 136, 96, 56, 86


def boarsword(f, p, deg, ln=33):
    P = axis(p, deg)
    f.cap(P(-7), P(4), 1.2, 1.2, "leather", .1)
    f.ell(P(-8), (1.9, 1.9), 0, "gold", .08)
    f.cap(P(4, -4.4), P(4, 4.4), 1.2, 1.2, "gold", 0)
    f.poly([P(5, -1.7), P(ln - 13, -1.5), P(ln - 10, -2.8), P(ln - 3, -2.3), P(ln + 2, 0), P(ln - 3, 2.3), P(ln - 10, 2.8), P(ln - 13, 1.5), P(5, 1.7)], "steel", .12, bulge=.25)
    f.cap(P(ln - 14, -3.4), P(ln - 14, 3.4), .8, .8, "gold", .05)
    f.line(P(6), P(ln - 15), (133, 147, 166)); f.line(P(ln - 12), P(ln), (242, 246, 244))


def guy(hip=(0, -19), lean=0, fl=(6, 0), fb=(-6, 0), hand=(10, -20), off=(-6, -21), sword=62, bow=None, head=(0, 0), flow=0.0, arc=None, grip=False, kneel=False, drawn=True, blink=False):
    f = Fig(GW, GH, 21)
    o = lambda p: (GX + p[0], GY + p[1])
    hp = o(hip)
    ch = (hp[0] + lean, hp[1] - 12.4)
    hd = (ch[0] + 2 + lean * .3 + head[0], ch[1] - 9 + head[1])
    w = flow
    # wolf-pelt cloak, tail and hind paws hanging from it
    f.poly([(ch[0] + 2, ch[1] - 5), (ch[0] - 7, ch[1] - 3), (ch[0] - 10 - w * 6, ch[1] + 9), (ch[0] - 13 - w * 12, ch[1] + 20 - w * 5), (ch[0] - 11 - w * 13, ch[1] + 25 - w * 7), (ch[0] - 8 - w * 11, ch[1] + 21 - w * 5),
            (ch[0] - 6 - w * 10, ch[1] + 27 - w * 7), (ch[0] - 3 - w * 7, ch[1] + 20 - w * 3), (hp[0], hp[1] + 5)], "wolf", -.1)
    pelt(f, (ch[0] - 5, ch[1]), (ch[0] - 7 - w * 9, ch[1] + 22 - w * 5), 5, 5, "wolf", 26, 4, 100)
    f.cap((hp[0] - 8 - w * 3, hp[1] + 7), (hp[0] - 5.4, hp[1] - 3), 2.4, 2.4, "leather", .06)
    for q in (-1.4, .4, 2.2):
        f.line((hp[0] - 5.4 + q, hp[1] - 6), (hp[0] - 5 + q, hp[1] - 8.4), (232, 226, 207))
    a = o(off)
    if bow is None and grip:
        a = axis(o(hand), sword)(-5)
    ba = (ch[0] - .6, ch[1] - 1)
    limb(f, ba, a, 8, 8.4, [3.1, 2.7, 2.2], "leather", -.26, -1)
    f.ell(a, (2.3, 2.3), 0, "leather", -.1)
    for foot, sd in ((fb, -.3), (fl, 0)):
        b = o((foot[0], foot[1] - 2.6))
        j = limb(f, hp, b, 9.2, 9.4, [4.2, 3.4, 2.5], "ink", sd + .2)
        m = ((j[0] * .7 + b[0] * .3), (j[1] * .7 + b[1] * .3))
        f.cap(m, b, 3.2, 2.7, "leather", sd - .04)
        f.cap((m[0] - 2, m[1]), (m[0] + 2.4, m[1] + .2), 1.2, 1.2, "leather", sd + .12, seam=False)
        f.cap(b, (b[0] + 4.6, b[1] + .6), 2.5, 1.8, "leather", sd - .08)
        f.px(b[0] - 3, b[1] + .2, (219, 160, 58))
    # brigandine and split skirt
    f.cap(ch, hp, 6, 4.8, "red", -.12)
    f.poly([(hp[0] - 5, hp[1] - 2), (hp[0] + 5.4, hp[1] - 2), (hp[0] + 7.6, hp[1] + 8), (hp[0] + 3, hp[1] + 7), (hp[0] + 1.4 - w, hp[1] + 3), (hp[0] - 1, hp[1] + 8.6), (hp[0] - 7 - w * 4, hp[1] + 8.4 - w)], "red", -.1)
    for yy in range(4):
        for xx in range(3):
            f.px(ch[0] - 1 + xx * 2.6 - (yy % 2) + (hp[0] - ch[0]) * yy / 4, ch[1] + 1 + yy * 2.6, (163, 102, 28))
    f.cap((hp[0] - 5, hp[1] - 2), (hp[0] + 5.2, hp[1] - 1.8), 1.3, 1.3, "leather", .14)
    f.px(hp[0] + 3, hp[1] - 2, HOT); f.px(hp[0] + 4, hp[1] - 2, HOT); f.px(hp[0] + 3, hp[1] - 1, (163, 102, 28))
    f.cap((hp[0] - 2, hp[1]), (hp[0] - 3.6, hp[1] + 6), 1.3, .8, "bone", .02)
    # mantle: a wolf's mask lies over the shoulder
    f.ell((ch[0] - 1, ch[1] - 2.6), (8.2, 4.6), -6, "wolf", .08, fur=.9)
    ruff(f, [(ch[0] - 8, ch[1] - 1), (ch[0] - 2, ch[1] + 1), (ch[0] + 5, ch[1] - 1)], (130, 70), 5, 2, "wolf", .02, 5, 6)
    # head: grizzled beard, open sallet, stag antlers
    f.cap((hd[0] - 1, hd[1] + 3), (ch[0], ch[1] - 2), 3.4, 3.6, "leather", -.2)
    ant = lambda dx, sh: (
        f.chain([(hd[0] - 1 + dx, hd[1] - 5), (hd[0] - 4 + dx * 1.4, hd[1] - 9.4), (hd[0] - 4.4 + dx * 1.7, hd[1] - 14), (hd[0] - 1.6 + dx * 1.8, hd[1] - 18)], [1.3, 1.1, .9, .5], "bone", shade=sh),
        f.cap((hd[0] - 3.4 + dx * 1.3, hd[1] - 8.6), (hd[0] + .6 + dx * 1.6, hd[1] - 11.4), .9, .5, "bone", sh, seam=False),
        f.cap((hd[0] - 4.4 + dx * 1.7, hd[1] - 13), (hd[0] - 8.4 + dx * 1.7, hd[1] - 16.6), .8, .45, "bone", sh, seam=False))
    ant(5.4, -.26)
    f.ell((hd[0] + .8, hd[1] + .8), (4.6, 5.2), 0, "skin", .02)
    f.poly([(hd[0] - 2.4, hd[1] + 2), (hd[0] + 5.4, hd[1] + 2.4), (hd[0] + 4.8, hd[1] + 6.4), (hd[0] + 2, hd[1] + 8.4), (hd[0] - 1, hd[1] + 6.4)], "russet", .06)
    f.cap((hd[0] + 4.8, hd[1] + .4), (hd[0] + 5.8, hd[1] + 1.4), 1.1, 1.1, "skin", .1, seam=False)
    f.ell((hd[0] - .4, hd[1] - 2.6), (6, 4.6), -4, "steel", -.04)
    f.poly([(hd[0] - 5.8, hd[1] - 2), (hd[0] + .4, hd[1] - 1.8), (hd[0] - 1, hd[1] + 3), (hd[0] - 5, hd[1] + 4.6), (hd[0] - 7.6, hd[1] + 4)], "steel", -.12)
    f.cap((hd[0] - 5.4, hd[1] - 1.6), (hd[0] + 5.6, hd[1] - 2.2), .9, .9, "gold", .04, seam=False)
    f.cap((hd[0] + 4.6, hd[1] - 2), (hd[0] + 4.8, hd[1] + .6), .7, .6, "steel", .1, seam=False)
    ant(-.4, .08)
    dots(f, hd, [(2, 0, BLACK), (3, 0, (201, 147, 111) if blink else (255, 250, 236)), (4, 0, BLACK), (2, -1, (58, 29, 31)), (3, -1, (58, 29, 31)), (3, 4, (42, 14, 16)), (4, 4, (42, 14, 16)), (0, 1, (156, 100, 80)), (1, 2, (156, 100, 80))])
    h = o(hand)
    if bow is not None:
        B = axis(h, bow)
        crossbow(f, B(3, -2), bow, drawn, 1.55)
    elif sword is not None:
        boarsword(f, h, sword)
    sh = (ch[0] + 1.4, ch[1] - 1.4)
    j = limb(f, sh, h, 8, 8.4, [3.8, 3.2, 2.5], "red", .0, -1)
    f.cap(((j[0] + h[0]) / 2, (j[1] + h[1]) / 2), h, 2.9, 2.5, "leather", .1)
    f.ell((sh[0] - .4, sh[1] - 1), (4.4, 3.6), 0, "wolf", .16, fur=.7)
    f.ell(h, (2.5, 2.5), 0, "leather", .16)
    if kneel:
        clip(f, GY)
    im = f.render()
    return smear(im, GX, GY, arc) if arc else im


def guy_all():
    A = (GX, GY)
    save_sprite("guy_idle", [guy(hip=(0, -19 + .8 * S(i / 4 * TAU)), hand=(11, -20 + 1.2 * S(i / 4 * TAU)), sword=-68 + 2 * S(i / 4 * TAU), off=(-5, -20), flow=.06 + .05 * S(i / 4 * TAU), blink=i == 3) for i in range(4)], A, 11)
    w = []
    for i in range(6):
        p = i / 6 * TAU
        w.append(guy(hip=(0, -19 - 1.5 * abs(S(p))), lean=2, fl=gait(p, 9.5, 5), fb=gait(p + math.pi, 9.5, 5), hand=(9 + 2 * S(p), -20 + C(2 * p)), off=(-3 + 5 * C(p), -20), sword=-60 + 4 * S(p), flow=.4 + .15 * S(p * 2)))
    save_sprite("guy_walk", w, A, 7)
    save_sprite("guy_aim", [guy(hip=(-2, -17), lean=1, hand=(9, -30), off=(19, -31), bow=0, fl=(9, 0), fb=(-8, 0), head=(1, 1), flow=.1),
                            guy(hip=(-4, -17), lean=-2, hand=(6, -32), off=(16, -35), bow=-11, fl=(9, 0), fb=(-8, 0), head=(1, 1), drawn=False, flow=.45)], A, 14)
    save_sprite("guy_leap", [guy(hip=(0, -24), lean=4, hand=(4, -50), off=(0, -48), sword=-128, grip=True, fl=(11, -12), fb=(-10, -6), flow=.95, head=(1, 1))], A)
    save_sprite("guy_slash", [
        guy(hip=(-3, -18), lean=-3, hand=(-7, -40), sword=-140, grip=True, fl=(6, 0), fb=(-9, 0), flow=-.05),
        guy(hip=(-5, -17), lean=-5, hand=(-12, -38), sword=-165, grip=True, fl=(8, -4), fb=(-9, 0), flow=-.1, head=(1, 1)),
        guy(hip=(7, -16), lean=8, hand=(24, -24), sword=12, grip=True, fl=(19, 0), fb=(-10, 0), flow=1.1, head=(1, 1), arc=(10, -24, 30, 50, -110, 28)),
        guy(hip=(7, -15.4), lean=8, hand=(21, -10), sword=20, grip=True, fl=(18, 0), fb=(-9, 0), flow=.6, head=(1, 2))], A, 6)
    save_sprite("guy_kneel", [guy(hip=(-3, -11), lean=3, hand=(13, -22), off=(9, -13), sword=90, fl=(8, 0), fb=(-12, 0), head=(2, 4), flow=.12, blink=True, kneel=True)], A)


# ---------------------------------------------------------------- Black Shuck
SW, SH, SX, SY = 164, 96, 66, 84
GLOW = ((120, 220, 192), (240, 255, 246))


def shuck(hip=(-19, -26), chest=(9, -31), head=(33, -38), ang=8, jaw=.15, legs=((-26, 0), (-15, 0), (9, 0), (20, 0)), tail=(-40, -22), ear=0.0, k=0, dead=False, breath=0.0, down=False, flow=0.0):
    f = Fig(SW, SH, 31)
    o = lambda p: (SX + p[0], SY + p[1])
    hp, cs, hd, t = o(hip), o(chest), o(head), o(tail)
    R = "shuck"
    # tail in rags
    m = ((hp[0] + t[0]) / 2 - 2, (hp[1] + t[1]) / 2 - 3)
    f.chain([(hp[0] - 5, hp[1] - 2), m, t], [4, 5.4, 1.4], R, shade=-.12, fur=1.8)
    ruff(f, [m, t], (170, 150), 9, 2.6, R, -.05, 8, 5)

    def hind(ft, sd):
        a, b = (hp[0], hp[1] + 2), o((ft[0], ft[1] - 2.8))
        hock = (b[0] - 6, b[1] - 10)
        j = ik(a, hock, 13, 13, 1)
        f.chain([a, j, hock], [9.4, 6.4, 3.5], R, shade=sd, fur=1.2)
        ruff(f, [j, hock], (170, 200), 6, 2.2, R, sd - .04, 9, 3)
        f.chain([hock, b], [3.3, 2.6], R, shade=sd, fur=.5)
        f.cap(b, (b[0] + 6, b[1] + .6), 2.9, 2.1, R, sd + .05)
        for q in (5.4, 7.6):
            f.cap((b[0] + q, b[1] + 1), (b[0] + q + 2, b[1] + 2), .8, .5, "bone", sd - .1, seam=False)

    def fore(ft, sd):
        a, b = (cs[0] + 2, cs[1] + 4), o((ft[0], ft[1] - 2.8))
        j = ik(a, b, 14.5, 14, 1)
        f.chain([a, j, b], [7.8, 5, 3.2], R, shade=sd, fur=1)
        ruff(f, [a, j, b], (150, 170), 7, 2.2, R, sd - .06, 10, 4)
        f.cap(b, (b[0] + 6, b[1] + .6), 3.3, 2.3, R, sd + .05)
        for q in (4.6, 6.6, 8.4):
            f.cap((b[0] + q, b[1] + 1), (b[0] + q + 2.2, b[1] + 2), .8, .5, "bone", sd - .06, seam=False)

    hind(legs[0], -.32); fore(legs[2], -.32)
    wst = ((hp[0] * .55 + cs[0] * .45), (hp[1] + cs[1]) / 2 - .4)
    f.chain([hp, wst, cs], [9.6, 8.4, 13.4], R, shade=-.09, fur=1.4)
    for i in range(4):  # starved ribs under the pelt
        x = cs[0] - 5 - i * 3.6
        f.cap((x, cs[1] - 1), (x - 1.8, cs[1] + 7 - i), .6, .5, R, .16, seam=False, rim=False)
    pelt(f, hp, cs, 9, 12, R, 70, 5, 190)
    nk = ((cs[0] + hd[0]) / 2, (cs[1] + hd[1]) / 2 - 1)
    f.chain([(cs[0] - 1, cs[1] - 3), nk, hd], [12.6, 10, 7.4], R, shade=-.08, fur=2, seam=False)
    # hackles tipped with fen-fire
    g = rnd(12)
    for i in range(12):
        q = i / 11
        x = hp[0] - 5 + (nk[0] + 3 - hp[0] + 5) * q
        y = hp[1] - 6 + (nk[1] - 7 - hp[1] + 6) * q - S(q * 3.1) * 4.6
        d = 205 + 25 * S(k * 1.6 + i) + 28 * q - flow * 24
        ln = 9 + 4 * g()
        tuft(f, (x, y + 2), d, ln + 3.4, 2, "wisp", 0) if i % 2 == 0 and not dead else None
        tuft(f, (x, y + 2), d, ln, 3.2, R, -.06 + .09 * (i % 2))
    ruff(f, [(cs[0] + 7, cs[1] + 2), (cs[0] + 2, cs[1] + 11)], (70, 110), 9, 3, R, -.06, 6, 5)
    pelt(f, cs, nk, 11, 8, R, 40, 6, 200)
    hind(legs[1], -.08)
    # bog weed tangled in the pelt, dripping
    g = rnd(40)
    spots = [(hp[0] + 5, hp[1] - 6), (wst[0] + 1, wst[1] + 6), (cs[0] - 7, cs[1] - 9), (cs[0] - 3, cs[1] + 9), (nk[0] - 1, nk[1] - 4), (hd[0] - 6, hd[1] + 4)]
    for i, (bx, by) in enumerate(spots):
        for z in range(3):
            x, y, ln = bx + g() * 7 - 3.5, by + g() * 4, 7 + 11 * g()
            s1 = 1.8 * S(k * 1.6 + i * 1.7 + z) - flow * ln * .4
            f.chain([(x, y), (x + 1.8 - g() * 3 + s1 * .3, y + ln * .5), (x + s1, y + ln)], [1.2, 1, .5], "green", shade=-.16 + .09 * z, seam=z == 0)
        dy = (k * 3 + i * 4) % 9
        if not dead and i % 2:
            f.px(bx + s1, by + 17 + dy, (95, 140, 141)); f.px(bx + s1, by + 18 + dy, (53, 82, 90))
    if breath:
        P = axis(hd, ang)
        for i, (a, s) in enumerate(((22, 6), (31, 8.5), (41, 10.5))):
            c = P(a, 7 + i * 1.4 + S(i * 2) * 1.4)
            for q, fl in ((1, 1), (.72, 2), (.44, 3), (.2, 4)):
                f.poly([(c[0] - s * 1.2 * q, c[1] - s * .3 * q), (c[0], c[1] - s * .8 * q), (c[0] + s * .5 * q, c[1] - s * .5 * q), (c[0] + s * 1.5 * q, c[1] - s * .9 * q), (c[0] + s * 1.0 * q, c[1]), (c[0] + s * 1.6 * q, c[1] + s * .6 * q), (c[0] + s * .3 * q, c[1] + s * .7 * q), (c[0] - s * q, c[1] + s * .4 * q)], "wisp", flat=fl, rim=False, seam=False)
    P = wolfhead(f, hd, ang, .86, jaw, R, GLOW, ear, dead=dead, seed=4)
    if not dead:  # eyes stream fire
        e = P(5, -1.6)
        f.line((e[0] - 1, e[1] - 1), (e[0] - 5, e[1] - 3 - S(k * 1.6)), (120, 220, 192)); f.line((e[0] - 5, e[1] - 3), (e[0] - 8, e[1] - 5 - S(k * 1.6)), (43, 150, 144))
        dots(f, e, [(0, 0, (228, 255, 240)), (1, 0, WHITE), (1, -1, (228, 255, 240)), (0, -1, (120, 220, 192)), (2, 0, (228, 255, 240)), (-1, 0, (120, 220, 192)), (2, 1, (43, 150, 144)), (0, 1, (43, 150, 144)), (1, 1, (120, 220, 192))])
    fore(legs[3], -.05)
    clip(f, SY if down else SY + 1)
    return f.render()


def shuck_all():
    A = (SX, SY)
    save_sprite("shuck_idle", [shuck(chest=(9, -31 + S(i / 4 * TAU)), head=(33, -36 + 1.8 * S(i / 4 * TAU)), tail=(-39, -17 - 2 * S(i / 4 * TAU)), k=i, jaw=.12) for i in range(4)], A, 10)
    r = []
    for i in range(6):
        p = i / 6 * TAU
        st = C(p)
        bk = lambda q: (-19 + 21 * C(q), min(0, 11 * S(q)))
        fr = lambda q: (14 + 24 * C(q), min(0, 11 * S(q)))
        r.append(shuck(hip=(-20 - st * 3, -27 + 3 * S(p)), chest=(12 + st * 4, -30 - 3.4 * S(p)), head=(38 + st * 4, -33 - 3 * S(p)), legs=(bk(p + 2.6), bk(p + 3.2), fr(p - .6), fr(p)),
                       tail=(-48 - st * 2, -31 - 5 * S(p)), jaw=.35, ear=2.4, k=i, flow=1))
    save_sprite("shuck_run", r, A, 5)
    save_sprite("shuck_leap", [shuck(hip=(-20, -26), chest=(11, -39), head=(36, -47), ang=2, jaw=.9, legs=((-40, -2), (-34, 1), (31, -26), (39, -31)), tail=(-46, -16), ear=3, k=1, flow=1)], A)
    save_sprite("shuck_breath", [shuck(hip=(-20, -23), chest=(5, -33), head=(23, -50), ang=-34, jaw=.3, legs=((-27, 0), (-15, 0), (9, 0), (18, 0)), tail=(-45, -14), k=1),
                                 shuck(hip=(-17, -26), chest=(12, -27), head=(34, -26), ang=12, jaw=1.15, legs=((-26, 0), (-14, 0), (14, 0), (26, 0)), tail=(-43, -32), ear=3, k=2, breath=1)], A, 12)
    save_sprite("shuck_down", [shuck(hip=(-18, -11), chest=(10, -13), head=(33, -8.4), ang=8, jaw=.1, legs=((-22, 0), (-10, 0), (26, 0), (31, 0)), tail=(-46, -4), ear=4, k=0, dead=True, down=True)], A)


# ---------------------------------------------------------------- the Charnel Choir
def skull(f, c, r, ang=0, jaw=0.0, eye=EMBER, sh=0.0, cowl=None):
    """Three-quarter skull, r = cranium radius."""
    Q = axis(c, ang)
    P = lambda a, b=0: Q(a * r, b * r)
    if cowl:
        f.ell(P(-.3, -.05), (1.55 * r, 1.6 * r), ang, cowl, .04 + sh)
        f.ell(P(.12, .1), (1.18 * r, 1.3 * r), ang, cowl, -.6, seam=False, rim=False)
    if jaw > .1:
        f.ell(P(.42, 1 + jaw * .35), (.55 * r, (.3 + .4 * jaw) * r), ang, [DARK, (40, 12, 14)], -.3, seam=False, rim=False)
    f.cap(P(.1, 1.02 + jaw * .8), P(.8, 1.02 + jaw * .8), .34 * r, .28 * r, "bone", -.12 + sh, rim=False)
    f.ell(P(-.12, -.12), (1.05 * r, .98 * r), ang, "bone", .08 + sh, rim=not cowl)
    f.cap(P(.16, .55), P(.72, .58), .42 * r, .34 * r, "bone", .04 + sh, seam=False, rim=False)
    D = [(12, 7, 10), (30, 18, 20)]
    for a, w in ((.08, .33), (.77, .24)):
        f.ell(P(a, .02), (w * r, .3 * r), ang, D, -.3, seam=False, rim=False)
        if eye:
            e = P(a - .02, .04)
            f.px(*e, eye)
            if r > 7:
                f.px(e[0] + 1, e[1], HOT); f.px(e[0], e[1] + 1, eye); f.px(e[0] + 1, e[1] + 1, eye)
    f.poly([P(.42, .3), P(.6, .56), P(.36, .54)], D, -.3, seam=False, rim=False)
    n = 3 if r < 7 else 5
    for i in range(n):
        a = .1 + .72 * i / (n - 1)
        f.px(*P(a, .84), (43, 36, 40))
        if r > 7:
            f.px(*P(a, .74), (90, 77, 74)); f.px(*P(a, .92 + jaw * .8), (90, 77, 74))
    return P


def candle(f, x, y, h, k):
    f.cap((x, y), (x, y - h), 1.7, 1.5, "bone", .08)
    f.cap((x - 1.4, y - h + .5), (x - 1.5, y - h + 3), .7, .5, "bone", .2, seam=False)
    flame(f, x, y - h - 1.4, 7, k)


def bonehand(f, wrist, deg, s=1.0, curl=0.0, sh=0.0):
    P = axis(wrist, deg)
    f.ell(P(2 * s), (2.1 * s, 1.9 * s), deg, "bone", sh)
    for q in (-1.5, -.5, .5, 1.5):
        k = axis(P(3 * s, q * 1.1 * s), deg + q * 17)
        e = k(3.4 * s)
        f.cap(k(0), e, .75 * s, .7 * s, "bone", sh + .05, seam=False)
        f.cap(e, axis(e, deg + q * 14 + curl)(3 * s), .7 * s, .45 * s, "bone", sh + .1, seam=False)


def choir_body(k):
    f = Fig(136, 132, 41)
    X, Y = 68, 124
    b = -1.2 * k
    o = lambda x, y, lift=1: (X + x, Y + y + b * lift)
    # the heap itself
    f.ell(o(0, -44), (42, 46), 0, "habit", -.1, fur=1)
    f.poly([o(-34, -60), o(34, -60), o(52, -14), o(55, 0, 0), o(-55, 0, 0), o(-52, -14)], "habit", -.12)
    for i, (x, y, r) in enumerate(((-24, -70, 12), (24, -70, 12), (-12, -80, 12), (13, -80, 11), (-20, -30, 13), (21, -30, 13), (0, -18, 14), (-14, -12, 12), (15, -12, 12))):
        f.ell(o(x, y), (r, r * .9), 0, "habit", -.04 + .05 * (i % 3), fur=.7)
    # the cope: red silk gone to rot, gold orphreys, split by what is inside
    L = [(-6, -92), (-22, -88), (-36, -70), (-46, -44), (-53, -16), (-56, 0), (-47, -2), (-42, 1), (-34, -3), (-28, 0), (-27, -26), (-25, -48), (-17, -68), (-8, -80)]
    Rr = [(8, -92), (22, -88), (37, -69), (46, -44), (54, -15), (56, 0), (48, -3), (41, 0), (35, -2), (28, 1), (27, -26), (25, -48), (18, -68), (9, -80)]
    for pts, sh in ((L, -.16), (Rr, -.08)):
        f.poly([o(x, y, min(1, -y / 40)) for x, y in pts], "red", sh, bulge=.8)
        sg = -1 if pts is L else 1
        for q in (.3, .55, .8):  # heavy folds
            top, bot = (sg * (14 + 12 * q), -80 + 10 * q), (sg * (29 + 25 * q), -4)
            mid = (sg * (24 + 21 * q), -44)
            f.chain([o(*top), o(*mid), o(*bot, 0)], [.7, 1.1, 1.5], "red", shade=-.36, seam=False, rim=False)
        inner = [o(*p, min(1, -p[1] / 40)) for p in pts[9:]]
        f.chain(inner, [1.9] * 5, "gold", shade=-.02)
        for q in inner[1:4]:
            f.px(q[0], q[1], (184, 38, 34)); f.px(q[0], q[1] - 6, (251, 223, 134))
        f.chain([o(*p, 0) for p in pts[5:10]], [1.1] * 5, "gold", shade=-.14, seam=False)
    # bearing beam and the cracked bell, a skull for its clapper
    f.cap(o(-21, -62), o(21, -64), 2.6, 2.6, "wood", .1)
    for x in (-5, 5):
        f.cap(o(x, -66), o(x * .7, -55), 1.1, 1.1, "steel", -.2)
    skull(f, o(.4, -20 + k * 1.4), 5, 0, .3 + .7 * k, EMBER, -.12)
    f.poly([o(-6, -58), o(6, -58), o(10.4, -52), o(12, -40), o(14, -30), o(18.6, -24.4), o(-18.6, -24.4), o(-14, -30), o(-12, -40), o(-10.4, -52)], "bronze", .02, bulge=.95)
    for y, w in ((-50, 10), (-47, 10.4), (-32, 13)):
        f.cap(o(-w, y), o(w, y), .6, .6, "bronze", -.2, seam=False, rim=False)
    f.cap(o(-18, -25), o(18, -25), 1.7, 1.7, "bronze", .06, seam=False)
    cr = [(5, -25), (3, -30), (6.4, -34), (4, -39), (6.6, -43), (5.4, -47)]
    for p0, p1 in zip(cr, cr[1:]):
        f.line(o(*p0), o(*p1), (12, 8, 10)); f.line(o(p0[0] + 1, p0[1]), o(p1[0] + 1, p1[1]), (232, 204, 134))
    f.line(o(4, -39), o(1, -41), (12, 8, 10))
    # singers
    top = [(-17, -88, 5.6, -14), (17, -87, 5.6, 10)]
    for i, (x, y, r, a) in enumerate(top):
        skull(f, o(x, y - .6 * (i == k)), r, a, .2 + .7 * ((i + k) % 2), EMBER, -.06, "habit")
    skull(f, o(0, -95), 7.4, -4, .25 + .75 * k, EMBER, .05, "habit")
    for i, (x, y, r, a) in enumerate(((-37, -56, 5, -18), (38, -54, 5, 14), (-44, -26, 4.8, -8), (45, -24, 5, 10))):
        skull(f, o(x, y), r, a, .15 + .7 * ((i + k + 1) % 2), EMBER, -.03, "habit")
    for i, (x, y, r, a) in enumerate(((-21, -9, 4.8, -10), (-7, -6, 4.4, 8), (9, -7, 4.8, -6), (23, -9, 4.6, 12), (-36, -7, 4.2, 6), (38, -7, 4.4, -8))):
        skull(f, o(x, y, 0), r, a, .5 * ((i + k) % 2), (168, 44, 12) if i % 2 else None, -.08)
    # arms
    for (x0, y0), (x1, y1), (x2, y2), d in (((-46, -40), (-56, -46 - 3 * k), (-55, -58 - 4 * k), -100), ((47, -40), (56, -48 + 3 * k), (57, -60 + 3 * k), -76), ((-24, -40), (-33, -34), (-31, -42 - 2 * k), -80), ((25, -42), (34, -37), (33, -46 + 2 * k), -96)):
        f.chain([o(x0, y0), o(x1, y1), o(x2, y2)], [2.6, 2, 1.2], "habit", shade=.1)
        f.cap(o((x1 + x2) / 2, (y1 + y2) / 2), o(x2, y2), .9, .8, "bone", 0)
        bonehand(f, o(x2, y2), d, .95, 12 * (1 - 2 * k), .02)
    # tallow
    for i, (x, y, h) in enumerate(((-28, -81, 5), (-9, -106, 4), (0, -107, 6), (9, -106, 3), (28, -81, 6), (-48, -5, 6), (49, -5, 8))):
        candle(f, *o(x, y, y < -20), h, k * 2 + i)
    clip(f, Y)
    return f.render()


def choir_all():
    save_sprite("choir_body", [choir_body(0), choir_body(1)], (68, 124), 18)
    fr = []
    for j in (0, 1):
        f = Fig(36, 36, 6)
        c = (17, 15.4)
        f.poly([(c[0] - 9, c[1] - 6), (c[0] - 14, c[1] + 6), (c[0] - 11, c[1] + 6), (c[0] - 12, c[1] + 14), (c[0] - 6, c[1] + 10), (c[0] - 3, c[1] + 15), (c[0] + 2, c[1] + 9)], "habit", .06)
        skull(f, c, 7.4, -6 * j, .95 * j + .02, EMBER, .04, "habit")
        fr.append(f.render())
    save_sprite("choir_skull", fr, (17, 17), 8)
    fr = []
    f = Fig(48, 48, 7)  # open: rearing, fingers spread
    f.poly([(14, 46), (15, 36), (30, 36), (33, 46), (28, 43.6), (24, 46.4), (19, 43.6)], "habit", .06)
    f.cap((20.6, 44), (21, 34), 1.8, 1.6, "bone", -.16); f.cap((25, 44), (24.8, 34), 1.8, 1.6, "bone", -.06)
    for dx in (-5.4, -1.9, 1.7, 5.2):
        f.cap((22.6 + dx * .5, 33), (22.6 + dx, 23.4), 1.7, 1.9, "bone", .02 + dx * .01)
    for (x, y), pts in (((17.2, 23.4), ((13.4, 15.6), (13, 9.6), (15, 5.4))), ((20.7, 22.6), ((19.6, 13), (20.6, 7), (22.6, 3.4))), ((24.3, 22.6), ((26, 13), (28, 7.4), (30, 4.4))), ((27.8, 23.6), ((32, 15.4), (35, 11), (37.4, 8.6))), ((27.6, 31), ((34.4, 27), (39, 23.6), (42, 22.8)))):
        c = [(x, y), *pts]
        for a, b, r in zip(c, c[1:], (1.9, 1.7, 1.4)):
            f.cap(a, b, r, r * .8, "bone", .1)
            f.ell(a, (r * 1.15, r * 1.1), 0, "bone", .16, seam=False)
    fr.append(f.render())
    f = Fig(48, 48, 7)  # slam: palm down, knuckles high
    f.poly([(3, 10), (12, 6), (17, 19), (12, 23), (9.6, 19), (6, 22), (6.4, 15)], "habit", .06)
    f.cap((8, 12), (17, 24), 1.9, 1.7, "bone", -.16); f.cap((12, 10), (20.6, 22.4), 1.9, 1.7, "bone", -.04)
    for i, (kx, ky, mx, my, ex) in enumerate(((21, 24, 20, 33, 16), (26, 21.6, 28, 32, 25), (30.6, 21.8, 34.6, 31.4, 33.6), (34.4, 24, 40.4, 31.6, 41))):
        sh = -.12 + i * .07
        f.cap((18.6, 24.4), (kx, ky), 2.1, 2, "bone", sh)
        f.cap((kx, ky), (mx, my), 2, 1.7, "bone", sh + .04)
        f.ell((kx, ky), (2.4, 2.3), 0, "bone", sh + .12, seam=False)
        f.cap((mx, my), (ex, 40), 1.7, .9, "bone", sh + .06)
    for x, y in ((9, 41), (45, 40), (20, 42), (38, 42)):
        f.px(x, y, (115, 125, 140)); f.px(x + 1, y - 1, (77, 85, 103))
    fr.append(f.render())
    save_sprite("choir_hand", fr, (24, 24), 10)


# ---------------------------------------------------------------- Abbot Aldous
BW, BH, BX, BY = 88, 72, 38, 64


def abbot(hip=(0, -17), lean=1, hand=(11, -22), off=(6, -20), staff=-88, head=(0, 0), sway=0.0, foot=0.0, glow=0, belt=0, blink=False, low=0.0, k=0, slide=0, drop=None):
    f = Fig(BW, BH, 17)
    o = lambda p: (BX + p[0], BY + p[1])
    hp = o(hip)
    ch = (hp[0] + lean, hp[1] - 11.4)
    hd = (ch[0] + 2.4 + head[0], ch[1] - 8.4 + head[1])
    s = sway
    # black cappa behind
    f.poly([(ch[0] + 1, ch[1] - 5), (ch[0] - 6, ch[1] - 2), (hp[0] - 8 + s, hp[1] + 2), (hp[0] - 11 + s * 2, hp[1] + 16), (hp[0] - 5 + s * 2, hp[1] + 15), (hp[0] + 2, hp[1] + 4)], "habit", -.02)
    a = o(off)
    j = limb(f, (ch[0], ch[1] - .6), a, 7, 7.4, [3, 3, 2.6], "pale", -.24, -1)
    f.poly([(j[0] - 2, j[1]), (a[0] - 1, a[1] - 2), (a[0] + .4, a[1] + 2), (a[0] - 2.6, a[1] + 6)], "habit", 0)
    f.cap(a, (a[0] + 2.8, a[1] - .4), 1.5, 1, "pallor", 0)
    for q, sd in ((foot + math.pi, -.2), (foot, 0)):
        g = gait(q, 5, 2)
        b = o((hip[0] + g[0], g[1] - 1.4))
        f.cap(b, (b[0] + 4, b[1] + .3), 1.6, 1.1, "leather", sd)
    # white habit, black scapular
    f.poly([(ch[0] - 4.6, ch[1] - 1), (ch[0] + 4.4, ch[1] - 1), (hp[0] + 4.6, hp[1]), (hp[0] + 7.4 + s, hp[1] + 14.6 - low), (hp[0] + 3 + s, hp[1] + 13.6 - low), (hp[0] - 2 + s, hp[1] + 15 - low), (hp[0] - 7.6 + s * 1.6, hp[1] + 14.4 - low), (hp[0] - 4.8, hp[1])], "pale", -.02)
    f.poly([(ch[0] - 1, ch[1] - 3), (ch[0] + 4.4, ch[1] - 2.4), (hp[0] + 3.6, hp[1]), (hp[0] + 5 + s, hp[1] + 12 - low), (hp[0] + .4 + s, hp[1] + 12.4 - low), (hp[0] - .8, hp[1])], "habit", .06, seam=False)
    for q in (-3.4, -1.6):
        f.line((hp[0] + q, hp[1] + 4), (hp[0] + q * 1.6 + s * 1.3, hp[1] + 12 - low), (120, 116, 124))
    # the stolen belt
    f.cap((hp[0] - 5, hp[1] - .6), (hp[0] + 5, hp[1] - .4), 1.9, 1.9, "wolf", -.12, fur=.6)
    ruff(f, [(hp[0] - 5, hp[1] + 1), (hp[0] + 5, hp[1] + 1)], (110, 80), 2.6, 1.2, "wolf", -.12, 7, 5)
    f.cap((hp[0] - 3, hp[1] + 1), (hp[0] - 5.4 + s, hp[1] + 8), 1.4, .8, "wolf", -.08, fur=.5)
    f.px(hp[0] + 3, hp[1] - 1, HOT); f.px(hp[0] + 4, hp[1] - 1, (219, 160, 58)); f.px(hp[0] + 3, hp[1], (219, 160, 58)); f.px(hp[0] + 4, hp[1], (255, 74, 40) if belt else (100, 54, 17))
    # cowl, long starved face
    f.ell((ch[0] - .4, ch[1] - 2.6), (6.2, 3.8), -4, "habit", .1)
    f.cap((ch[0] + 1, ch[1] - 3), (hd[0], hd[1] + 3), 2.4, 2.2, "pallor", -.24)
    f.ell((hd[0], hd[1] - .8), (4.6, 4.7), 0, "pallor", .06)
    f.poly([(hd[0] - 2, hd[1] + 1), (hd[0] + 4.8, hd[1]), (hd[0] + 4.4, hd[1] + 4.6), (hd[0] + 2.4, hd[1] + 6), (hd[0], hd[1] + 5)], "pallor", .02, seam=False)
    f.cap((hd[0] + 4.4, hd[1] - .4), (hd[0] + 6, hd[1] + 1.6), .9, 1, "pallor", .12, seam=False)
    f.cap((hd[0] - 3.4, hd[1] - 2), (hd[0] - 2.8, hd[1] + 2), 1.6, 1.6, "ash", 0, seam=False)
    f.cap((hd[0] - 2.8, hd[1] - 2.8), (hd[0] + 3, hd[1] - 3.2), .75, .6, "ash", .04, seam=False)
    dots(f, hd, [(1, -1, (87, 66, 63)), (2, -1, (87, 66, 63)), (3, -1, (87, 66, 63)), (1, 0, BLACK), (2, 0, (143, 114, 99) if blink else (255, 74, 40) if belt else (240, 226, 160)), (3, 0, BLACK), (1, 1, (143, 114, 99)), (1, 2, (143, 114, 99)), (2, 3, (143, 114, 99)),
                 (3, 3, (70, 30, 32)), (4, 3, (70, 30, 32)), (-1, 0, (196, 167, 139))])
    # crozier
    h = o(hand)
    P = axis(o(drop) if drop else h, staff)
    P = (lambda Q: lambda a, b=0: Q(a - slide, b))(P)
    f.cap(P(-22), P(17), .95, .95, "wood", .34)
    f.cap(P(16), P(18), 1.6, 1.6, "gold", .06)
    crook = [P(18), P(22, -.6), P(25.4, 1.6), P(25.8, 5.4), P(22.6, 7), P(20.6, 5)]
    f.chain(crook, [1.2, 1.3, 1.3, 1.2, 1, .9], "gold", shade=.1)
    if glow:
        g = P(22.4, 3.4)
        for q, fl in ((1, 1), (.7, 2), (.4, 4)):
            r = (2.4 + glow * 1.6) * q
            f.poly([(g[0] + C(i * TAU / 8 + k) * r * (1.5 if i % 2 else .8), g[1] + S(i * TAU / 8 + k) * r * (1.5 if i % 2 else .8)) for i in range(8)], "red" if fl < 4 else "ember", flat=fl + 1, rim=False, seam=False)
    j = limb(f, (ch[0] + 1, ch[1] - 1), h, 7, 7.4, [3.1, 3, 2.4], "pale", .06, -1)
    f.poly([(j[0] - 2.4, j[1] - .6), (h[0] - 1.4, h[1] - 2.4), (h[0] - .4, h[1] + 2), (h[0] - 3.4, h[1] + 7), (j[0] + .4, j[1] + 5)], "pale", -.06)
    f.ell(h, (1.9, 2), 0, "pallor", .12)
    return f.render()


def abbot_all():
    A = (BX, BY)
    save_sprite("abbot_idle", [abbot(hip=(0, -17 + .5 * S(i / 4 * TAU)), hand=(12, -23 + .5 * S(i / 4 * TAU)), head=(.4 * S(i / 4 * TAU), .3), sway=.4 * S(i / 4 * TAU), blink=i == 2) for i in range(4)], A, 12)
    save_sprite("abbot_walk", [abbot(hip=(0, -17 - .8 * abs(S(p))), lean=2, hand=(13 + 1.4 * S(p), -23 - .8 * abs(S(p))), staff=-86 + 6 * C(p), sway=-1.6 - .8 * C(p), foot=p) for p in (.3, .3 + TAU / 4, .3 + TAU / 2, .3 + TAU * .75)], A, 9)
    save_sprite("abbot_cast", [abbot(hip=(-1, -17), lean=-1, hand=(8, -31), off=(-7, -26), staff=-104, head=(-1, 0), glow=.5, sway=1, slide=8, k=.2),
                               abbot(hip=(2, -16.4), lean=3, hand=(17, -29), off=(14, -23), staff=-62, head=(1, 0), glow=1.4, sway=-2, slide=6, k=.6)], A, 12)
    fr = []
    # 0: he folds over the belt, claws already through the sleeves
    f0 = abbot(hip=(-1, -15), lean=6, hand=(6, -14), off=(9, -15), staff=-38, head=(3, 4), belt=1, sway=1, low=2, drop=(20, -14))
    im = Image.new("RGBA", (128, 104))
    im.paste(f0, (56 - BX, 94 - BY))
    fr.append(im)
    # 1, 2: the skin beneath
    P1 = dict(size=(128, 104), anchor=(56, 94))
    fr.append(oldwolf(hip=(-6, -34), chest=(6, -56), head=(20, -74), ang=-30, jaw=.8, legs=((-12, 0), (4, 0)), arms=((-10, -36, 120), (26, -44, 30)), tail=(-26, -24), K=.66, cloth=3, k=1, **P1))
    fr.append(oldwolf(hip=(-10, -36), chest=(0, -62), head=(8, -86), ang=-62, jaw=1.1, legs=((-18, 0), (4, 0)), arms=((-26, -72, 200), (38, -70, -30)), tail=(-34, -20), K=.84, cloth=2, k=3, **P1))
    save_sprite("abbot_change", fr, (56, 94), 9)


# ---------------------------------------------------------------- the Old Wolf
OW, OH, OX, OY = 184, 132, 82, 120


def paw(f, b, deg, K, sh, ln=7.5, spread=17, ramp="oldwolf"):
    """Hand of the Old Wolf: knotted fingers, bone hooks."""
    P = axis(b, deg)
    for q in (-1.5, -.5, .5, 1.5):
        r = axis(P(2 * K, q * 2.5 * K), deg + q * spread)
        e = r(5.4 * K)
        f.cap(r(0), e, 2.1 * K, 1.7 * K, ramp, sh + .03 * q)
        d = deg + q * spread + 16
        c = axis(e, d)
        f.poly([c(-.6 * K, -1.5 * K), c(ln * .55 * K, -1.1 * K), axis(c(ln * .55 * K), d + 24)(ln * .55 * K), c(ln * .3 * K, 1.3 * K), c(-.6 * K, 1.4 * K)], "bone", sh + .12, seam=False, bulge=.4)
    f.ell(b, (5 * K, 4.7 * K), deg, ramp, sh + .06, fur=.5)


def oldwolf(hip=(-14, -33), chest=(5, -53), head=(31, -58), ang=10, jaw=.2, legs=((-24, 0), (-4, 0)), arms=((34, -22, 70), (20, -13, 80)), tail=(-46, -20), ear=0.0, K=1.0, cloth=1, k=0, flow=0.0,
            arc=None, dead=False, size=(OW, OH), anchor=(OX, OY), quad=False, down=False, seed=51):
    f = Fig(*size, seed)
    R = "oldwolf"
    o = lambda p: (anchor[0] + p[0] * K, anchor[1] + p[1] * K)
    hp, cs, hd, t = o(hip), o(chest), o(head), o(tail)
    w = 1.4 * S(k * 1.57)
    # tail
    m = ((hp[0] + t[0]) / 2 - 3 * K, (hp[1] + t[1]) / 2 - 4 * K)
    f.chain([(hp[0] - 6 * K, hp[1]), m, t], [4.4 * K, 6.4 * K, 1.6 * K], R, shade=-.12, fur=2 * K)
    ruff(f, [m, t], (165, 140), 11 * K, 3 * K, R, -.12, 8, 6)

    def leg(ft, sd):
        a, b = (hp[0], hp[1] + 2 * K), o((ft[0], ft[1] - 3.2))
        hock = (b[0] - 9 * K, b[1] - 12 * K)
        j = ik(a, hock, 17 * K, 17 * K, 1)
        f.chain([a, j, hock], [11.4 * K, 7.6 * K, 4.2 * K], R, shade=sd, fur=1.2 * K)
        pelt(f, a, j, 10 * K, 7 * K, R, int(44 * K), 14, 110)
        ruff(f, [j, hock], (150, 190), 8 * K, 2.6 * K, R, sd - .05, 9, 4)
        f.chain([hock, b], [4 * K, 3.4 * K], R, shade=sd, fur=.6)
        f.cap(b, (b[0] + 8.4 * K, b[1] + .4 * K), 3.6 * K, 2.8 * K, R, sd + .05)
        for q in (6.5, 9, 11):
            f.poly([(b[0] + (q - 1) * K, b[1] - 1.2 * K), (b[0] + (q + 1.4) * K, b[1] - .6 * K), (b[0] + (q + 3) * K, b[1] + 3 * K), (b[0] + (q - 1) * K, b[1] + 1.8 * K)], "bone", sd - .02, seam=False)

    def arm(spec, sd, near):
        a = (cs[0] + (4 if near else -1) * K, cs[1] + (2 if near else -1) * K)
        b = o(spec[:2])
        j = ik(a, b, 22 * K, 21 * K, 1 if quad and near is None else -1)
        f.chain([a, j, b], [9.6 * K, 6.6 * K, 4.6 * K], R, shade=sd, fur=1.2 * K)
        pelt(f, a, j, 8 * K, 6 * K, R, int(40 * K), 15, 110)
        ruff(f, [a, j], (150, 140), 9 * K, 3 * K, R, sd - .07, 17, 4)
        ruff(f, [j, b], (200, 130), 8 * K, 2.6 * K, R, sd - .05, 16, 4)
        if near and cloth:  # what is left of a sleeve
            L_ = axis(a, math.degrees(math.atan2(j[1] - a[1], j[0] - a[0])))
            for i, (al, q, ln, rm) in enumerate(((1, -8, 17, "pale"), (4, -4.6, 9, "habit"), (3, -1, 19, "pale"), (5, 3, 10, "pale"), (1, 6.4, 13, "habit"))):
                tuft(f, L_(al * K, q * K), 104 - q * 2 + w * 3 + flow * 44, ln * K, 2.6 * K, rm, -.24 + .07 * (i % 2), seam=True)
        paw(f, b, spec[2], K, sd + .02)

    leg(legs[0], -.26)
    arm(arms[0], -.26, False)
    # trunk: haunch, hollow belly, barrel chest, hump
    ws = (hp[0] * .5 + cs[0] * .5 - 1 * K, hp[1] * .5 + cs[1] * .5 + (0 if not quad else -2 * K))
    f.chain([hp, ws, cs], [11.4 * K, 10.4 * K, 16.4 * K], R, shade=-.09, fur=1.6 * K)
    n = axis(cs, math.degrees(math.atan2(cs[1] - hp[1], cs[0] - hp[0])))  # spine frame: along, across (belly side positive)
    f.cap(n(-19 * K, 5.4 * K), n(1 * K, 8 * K), 4.6 * K, 7 * K, "russet", .02, seam=False, rim=False)
    for i in range(4):
        f.cap(n((2 - i * 4.4) * K, 1.4 * K), n((-1 - i * 4) * K, (12.4 - i * 1.5) * K), .7 * K, .6 * K, R, -.3, seam=False, rim=False)
    pelt(f, hp, cs, 10 * K, 14 * K, R, int(150 * K), 5, 150 if not quad else 190)
    leg(legs[1], -.05)
    # shreds of the habit and the belt that did this
    if cloth:
        base = axis(hp, math.degrees(math.atan2(cs[1] - hp[1], cs[0] - hp[0])))
        l_, r_ = base(6 * K, -11.4 * K), base(6 * K, 11.4 * K)
        lo = axis((0, 0), 98 + w * 2 + flow * 46)
        hem = [(l_[0] + (r_[0] - l_[0]) * q + lo(d * K)[0], l_[1] + (r_[1] - l_[1]) * q + lo(d * K)[1]) for q, d in ((1.05, 12), (.86, 18), (.7, 11), (.5, 17), (.36, 10), (.16, 18), (-.08, 11))]
        f.poly([l_, r_, *hem], "pale", -.3, bulge=.5)
        for i in range(7):
            q = i / 6
            x, y = l_[0] + (r_[0] - l_[0]) * q, l_[1] + (r_[1] - l_[1]) * q
            ln = (25, 16, 28, 13, 24, 18, 22)[i] * K
            tuft(f, (x, y), 98 + (1 - q) * 14 + w * 4 * (1 if i % 2 else -1) + flow * 46, ln, 4 * K, "habit" if i % 3 == 1 else "pale", -.2 + .08 * (i % 2), seam=True)
        if cloth == 3:  # the habit is still losing the argument
            f.poly([l_, r_, o((8, -15)), o((11, -5)), o((5, -10)), o((3, -2)), o((-3, -9)), o((-8, -1)), o((-12, -8)), o((-18, -2)), o((-19, -14))], "pale", -.12, bulge=.4)
            f.poly([n(8 * K, -14 * K), n(-4 * K, -17 * K), n(-22 * K, -13 * K), n(-20 * K, -3 * K), n(-13 * K, -7 * K), n(-9 * K, 1 * K), n(-3 * K, -6 * K), n(4 * K, 2 * K), n(10 * K, -4 * K)], "pale", -.04)
        f.cap(l_, r_, 3 * K, 3 * K, "wolf", -.02, fur=.9 * K)
        b0 = (l_[0] * .3 + r_[0] * .7, l_[1] * .3 + r_[1] * .7)
        f.ell(b0, (2.7 * K, 2.7 * K), 0, "gold", .1)
        f.px(b0[0], b0[1], (255, 74, 40)); f.px(b0[0] - 1, b0[1], (184, 38, 34))
    # neck, hump and mane
    nk = ((cs[0] + hd[0]) / 2, (cs[1] + hd[1]) / 2 - 2 * K)
    if cloth:  # torn cowl under the mane
        f.chain([n(4 * K, -14 * K), n(13 * K, 0), n(9 * K, 13 * K)], [5 * K, 5.6 * K, 4 * K], "habit", shade=.12)
    f.chain([(cs[0] - 3 * K, cs[1] - 5 * K), nk, hd], [14.6 * K, 11.4 * K, 8.4 * K], R, shade=-.08, fur=2 * K, seam=False)
    path = [(hp[0] - 7 * K, hp[1] - 8 * K), n(-9 * K, -13 * K), n(3 * K, -18 * K), (nk[0] - 3 * K, nk[1] - 10 * K), (hd[0] - 6 * K, hd[1] - 5 * K)]
    d0 = 176 if not quad else 190
    ruff(f, path, (d0 + 8 - flow * 10, d0 + 48 - flow * 24), 15 * K, 4.4 * K, R, -.06, 23, 13)
    ruff(f, [(p[0] + 2 * K, p[1] + 4 * K) for p in path[1:]], (d0 - 4 - flow * 10, d0 + 34 - flow * 20), 12 * K, 3.8 * K, R, .06, 29, 11)
    ruff(f, [(nk[0] + 5 * K, nk[1] + 7 * K), (nk[0] - 2 * K, nk[1] + 13 * K), n(9 * K, 9 * K)], (80, 115), 11 * K, 3.6 * K, R, -.08, 31, 6)
    pelt(f, cs, nk, 14 * K, 10 * K, R, int(110 * K), 6, 170)
    if cloth and not quad:
        f.cap(n(8 * K, 11 * K), n(15 * K, 5 * K), 1.6 * K, 1.6 * K, "habit", .16)
    P = wolfhead(f, hd, ang, K, jaw, R, ((255, 74, 40), (255, 246, 190)), ear, "russet", dead, 7)
    # old scars across the muzzle, grey round the lips
    if not dead:
        for a in (8, 10.4):
            f.line(P(a + 2, -3), P(a + 3.6, 1), (72, 22, 26))
    if jaw > .5:
        c = P(15 - jaw * 2.4, 4 + jaw * 8)
        f.line((c[0], c[1] + 4 * K), (c[0], c[1] + (8 + 2 * S(k)) * K), (195, 207, 216))
    arm(arms[1], -.02, True)
    if cloth >= 2:  # flying cloth
        g = rnd(77)
        for i in range(7 * (cloth - 1)):
            a = g() * TAU
            r = (30 + 20 * g()) * K
            c = (cs[0] + C(a) * r, cs[1] + S(a) * r * .8)
            q = axis(c, g() * 360)
            if 6 < c[0] < f.w - 6 and 6 < c[1] < anchor[1] - 4:
                f.poly([q(-5, -.4), q(1, -2.2), q(5, .4), q(0, 1)], "pale" if i % 3 else "habit", -.1)
    if down:
        clip(f, anchor[1])
    im = f.render()
    if arc:
        cx, cy, r1, a0, a1 = arc
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                dx, dy = x - (anchor[0] + cx), y - (anchor[1] + cy)
                r, a = math.hypot(dx, dy * 1.08), math.degrees(math.atan2(dy, dx))
                if a0 <= a <= a1:
                    q = S((a - a0) / (a1 - a0) * math.pi) ** .7
                    for j in range(4):
                        e = abs(r - (r1 - j * 8.4))
                        if e < 2.7 * q + .2:
                            px[x, y] = (255, 250, 236, 255) if e < 1.3 * q else (229, 83, 58, 255) if e < 2 * q else (127, 19, 26, 255)
    return im


def oldwolf_all():
    A = (OX, OY)
    idle = []
    for i in range(4):
        b = S(i / 4 * TAU)
        idle.append(oldwolf(hip=(-14, -33 - .4 * b), chest=(4 + .5 * b, -55 - 1.4 * b), head=(30 + b, -60 - 2.2 * b), ang=10 - 2 * b, jaw=.22 + .12 * b, arms=((37, -28 - b, 66), (21 + .6 * b, -18 - 1.6 * b, 74)), tail=(-46, -18 - 3 * b), k=i))
    save_sprite("oldwolf_idle", idle, A, 11)
    r = []
    for i in range(6):
        p = i / 6 * TAU
        st = C(p)
        bk = lambda q: (-22 + 25 * C(q), min(0, 13 * S(q)))
        fr = lambda q: (24 + 28 * C(q), min(-9, -9 + 13 * S(q)))
        hnd = lambda q: (*fr(q), -8 + 66 * max(0, -S(q)))
        r.append(oldwolf(hip=(-24 - st * 4, -33 + 4 * S(p)), chest=(12 + st * 5, -40 - 4 * S(p)), head=(41 + st * 5, -42 - 3 * S(p)), ang=8, jaw=.55, legs=(bk(p + 2.6), bk(p + 3.2)), arms=(hnd(p - .6), hnd(p)),
                         tail=(-58 - st * 2, -38 - 6 * S(p)), ear=3, k=i, flow=.9, quad=True))
    save_sprite("oldwolf_run", r, A, 5)
    save_sprite("oldwolf_leap", [oldwolf(hip=(-20, -36), chest=(10, -56), head=(38, -64), ang=6, jaw=1, legs=((-44, -6), (-32, -2)), arms=((46, -72, -30), (54, -46, 10)), tail=(-54, -24), ear=3, k=1, flow=.9)], A)
    save_sprite("oldwolf_claw", [
        oldwolf(hip=(-16, -33), chest=(-1, -56), head=(24, -65), ang=2, jaw=.5, legs=((-28, 0), (0, 0)), arms=((30, -40, 40), (-14, -88, -120)), tail=(-46, -14), k=0),
        oldwolf(hip=(-18, -32), chest=(-5, -55), head=(20, -62), ang=6, jaw=.8, legs=((-28, 0), (2, -5)), arms=((32, -44, 20), (-28, -84, -150)), tail=(-46, -10), k=1),
        oldwolf(hip=(-6, -31), chest=(18, -48), head=(45, -49), ang=14, jaw=1.1, legs=((-28, 0), (12, 0)), arms=((2, -26, 130), (54, -28, 40)), tail=(-44, -40), k=2, flow=.6, ear=2, arc=(20, -50, 70, -88, 46)),
        oldwolf(hip=(-7, -30), chest=(17, -44), head=(43, -42), ang=18, jaw=.6, legs=((-28, 0), (12, 0)), arms=((0, -22, 130), (40, -15, 34)), tail=(-44, -34), k=3, flow=.3, ear=1)], A, 7)
    save_sprite("oldwolf_howl", [oldwolf(hip=(-13, -34), chest=(-1, -60), head=(10 + j, -84 - j), ang=-64 - 4 * j, jaw=.75 + .3 * j, legs=((-26, 0), (0, 0)), arms=((-26, -34, 150), (32, -38, 20)), tail=(-44, -10), ear=3, k=j * 2) for j in (0, 1)], A, 7)
    save_sprite("oldwolf_down", [oldwolf(hip=(-20, -14), chest=(12, -18), head=(43, -10), ang=6, jaw=.2, legs=((-34, 0), (-8, 0)), arms=((52, -4, 10), (34, -4, 14)), tail=(-58, -5), ear=5, k=0, dead=True, quad=True, down=True)], A)


def bosses_all():
    guy_all(); shuck_all(); choir_all(); abbot_all(); oldwolf_all()


if __name__ == "__main__":
    bosses_all()
