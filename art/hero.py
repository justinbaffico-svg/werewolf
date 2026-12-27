"""Rafe Holloway in both skins. Run from the repo root: python3 art/hero.py"""
import math
from lib import *

S, C = math.sin, math.cos
TAU = math.tau

# ---------------------------------------------------------------- man
W, H, AX, AY = 64, 48, 28, 44


def man(hip=(0, -13), lean=0, fl=(3, 0), fb=(-3, 0), hand=(6, -14), off=(-3, -13), blade=None, head=(0, 0),
        cloak=0.0, crouch=0, blink=False, arc=None, seed=1):
    """Offsets are relative to the feet anchor. blade = angle of the billhook in degrees, 0 = forward."""
    f = Fig(W, H, seed)
    o = lambda p: (AX + p[0], AY + p[1])
    hx_, hy = hip
    hipp = o((hx_, hy + crouch))
    ch = o((hx_ + lean, hy - 9 + crouch))
    hd = (ch[0] + 1 + lean * .35 + head[0], ch[1] - 7 + head[1])
    # cloak trails behind
    f.poly([(ch[0] + 2, ch[1] - 4), (ch[0] - 4, ch[1] - 3), (ch[0] - 7 - cloak * 5, ch[1] + 8 - cloak * 2),
            (ch[0] - 8 - cloak * 9, ch[1] + 17 - cloak * 7), (ch[0] - 3 - cloak * 6, ch[1] + 18 - cloak * 5), (hipp[0] + 1, hipp[1] + 3)], "cloak", -.08)
    # back arm and leg
    sh = (ch[0] - 1, ch[1] - 1)
    e = ik(sh, o(off), 5, 5.5, 1)
    f.chain([sh, e, o(off)], [2.2, 1.9, 1.6], "linen", shade=-.3)
    for foot, sd in ((fb, -.28), (fl, 0)):
        a, b = hipp, o((foot[0], foot[1] - 2))
        k = ik(a, b, 6.4, 6.4, 1)
        f.chain([a, k, b], [2.9, 2.3, 1.7], "leather", shade=sd - .1)
        f.cap(b, (b[0] + 2.8, b[1] + .4), 1.8, 1.3, "leather", shade=sd - .2)
    # torso: linen shirt, belt, tunic skirt
    f.cap((ch[0], ch[1]), hipp, 4.4, 3.5, "linen", shade=-.05)
    f.poly([(hipp[0] - 4, hipp[1] - 2), (hipp[0] + 4, hipp[1] - 2), (hipp[0] + 5, hipp[1] + 5), (hipp[0] - 5 - cloak * 2, hipp[1] + 5)], "green", .02)
    f.cap((hipp[0] - 3.4, hipp[1] - 2), (hipp[0] + 3.6, hipp[1] - 2), .9, .9, "leather", shade=.2)
    # hood, head, hair
    f.ell((hd[0] - 1.6, hd[1] + .6), (4.7, 5), 0, "cloak", .02)
    f.ell((hd[0] + 1.3, hd[1] + .5), (3.7, 4.1), 0, "skin", .16, seam=False)
    f.ell((hd[0] - .9, hd[1] - 3), (4.2, 2.2), 8, "hair", .08, seam=False)
    f.cap((hd[0] + 1.6, hd[1] + 3.6), (hd[0] + 3, hd[1] + 3.2), 1.2, 1, "hair", seam=False)
    f.px(hd[0] + 2, hd[1] - .4, (236, 196, 155) if blink else (12, 10, 20))
    f.cap((ch[0] - 2.5, ch[1] - 4), (ch[0] + 3, ch[1] - 3.4), 2, 1.7, "cloak", .1)
    f.px(ch[0] + 2, ch[1] - 3, (219, 160, 58))
    # weapon behind the front hand
    hp = o(hand)
    if blade is not None:
        r = math.radians(blade)
        d, n = (C(r), S(r)), (-S(r), C(r))
        P = lambda a, b: (hp[0] + d[0] * a + n[0] * b, hp[1] + d[1] * a + n[1] * b)
        f.cap(P(-4, 0), P(7, 0), 1.0, 1.0, "wood", .25)
        f.poly([P(6, -1.6), P(15, -2.6), P(19, 2.8), P(16.5, 3.4), P(14, 1.4), P(6, 1.6)], "steel", .06, bulge=.2)
        a, b = P(8, -2), P(15, -2.6)
        f.line(a, b, (242, 246, 244))
    sh = (ch[0] + 1, ch[1] - 1.5)
    e = ik(sh, hp, 5.2, 5.4, 1)
    f.chain([sh, e, hp], [2.6, 2.1, 1.7], "linen", shade=.08)
    f.ell(hp, (1.9, 1.9), 0, "skin", .1)
    im = f.render()
    if arc:  # crescent slash drawn into the frame so it always lines up
        cx, cy, r0, r1, a0, a1 = arc
        px = im.load()
        for y in range(H):
            for x in range(W):
                dx, dy = x - (AX + cx), y - (AY + cy)
                r, a = math.hypot(dx, dy * 1.15), math.degrees(math.atan2(dy, dx))
                if a0 <= a <= a1:
                    k = (a - a0) / (a1 - a0)
                    inner = r1 - (r1 - r0) * math.sin(k * math.pi * .5) * .9
                    if inner <= r <= r1:
                        q = (r - inner) / max(.1, r1 - inner)
                        px[x, y] = (255, 255, 246, 255) if q > .55 else (170, 200, 226, 255) if q > .2 else (84, 110, 150, 255)
    return im


def man_all():
    A = (AX, AY)
    save_sprite("man_idle", [man(hand=(6, -13 + .5 * S(i / 6 * TAU)), hip=(0, -13 + .45 * S(i / 6 * TAU)), blade=62, blink=i == 4, cloak=.06 * S(i / 6 * TAU)) for i in range(6)], A, 9)
    run = []
    for i in range(8):
        p = i / 8 * TAU
        leg = lambda q: (8.5 * C(q), min(0, 5.2 * S(q)))
        run.append(man(hip=(0, -13 - abs(S(p)) * 1.4), lean=2.6, fl=leg(p), fb=leg(p + math.pi), hand=(5 - 5 * C(p), -14 + S(p)), off=(1 + 6 * C(p), -14), blade=35, cloak=.55 + .16 * S(p * 2)))
    save_sprite("man_run", run, A, 5)
    save_sprite("man_jump", [man(hip=(0, -15), lean=1.5, fl=(5, -5), fb=(-4, -1), hand=(7, -18), off=(-5, -17), blade=-20, cloak=-.1),
                             man(hip=(0, -15), lean=1, fl=(4, -6), fb=(-3, -4), hand=(7, -17), off=(-6, -18), blade=10, cloak=.25)], A)
    save_sprite("man_fall", [man(hip=(0, -15), lean=.5, fl=(3, -2), fb=(-5, -5), hand=(8, -20), off=(-7, -20), blade=-40, cloak=.6 + k) for k in (0, .16)], A)
    s = []
    s += [man(lean=-2, hand=(-5, -24), blade=-150, off=(4, -14), fl=(4, 0), fb=(-4, 0)),
          man(lean=3, hand=(9, -17), blade=-12, off=(-4, -15), fl=(7, 0), fb=(-5, 0), cloak=.3, arc=(3, -15, 15, 29, -95, 25)),
          man(lean=4, hand=(8, -9), blade=38, off=(-5, -14), fl=(7, 0), fb=(-5, 0), cloak=.4, arc=(3, -15, 24, 29, -10, 50)),
          man(lean=2, hand=(6, -8), blade=70, off=(-4, -13), fl=(6, 0), fb=(-4, 0), cloak=.2)]
    save_sprite("man_slash1", s, A, 4)
    s = [man(lean=2, hand=(-3, -9), blade=150, off=(4, -14), fl=(6, 0), fb=(-4, 0)),
         man(lean=2, hand=(9, -13), blade=8, off=(-4, -15), fl=(7, 0), fb=(-5, 0), cloak=.3, arc=(3, -14, 16, 30, -40, 62)),
         man(lean=1, hand=(6, -23), blade=-60, off=(-5, -13), fl=(7, 0), fb=(-5, 0), cloak=.4, arc=(3, -14, 25, 30, -80, -20)),
         man(lean=0, hand=(3, -24), blade=-85, off=(-4, -13), fl=(6, 0), fb=(-4, 0), cloak=.2)]
    save_sprite("man_slash2", s, A, 4)
    s = [man(hip=(-1, -14), lean=-3, hand=(-3, -27), blade=-120, off=(-5, -25), fl=(4, 0), fb=(-5, 0)),
         man(hip=(2, -14), lean=0, hand=(6, -26), blade=-60, off=(3, -25), fl=(7, -2), fb=(-5, 0), cloak=.3, arc=(5, -14, 14, 31, -120, -10)),
         man(hip=(3, -11), lean=5, hand=(12, -8), blade=22, off=(9, -9), fl=(10, 0), fb=(-6, 0), cloak=.7, arc=(5, -14, 12, 31, -75, 58)),
         man(hip=(3, -10), lean=5, hand=(11, -5), blade=38, off=(8, -7), fl=(10, 0), fb=(-6, 0), cloak=.4, arc=(5, -14, 27, 31, 10, 66)),
         man(hip=(2, -11), lean=4, hand=(9, -5), blade=50, off=(6, -7), fl=(9, 0), fb=(-5, 0), cloak=.2)]
    save_sprite("man_slash3", s, A, 5)
    save_sprite("man_throw", [man(lean=-2, hand=(-6, -22), off=(6, -16), fl=(5, 0), fb=(-4, 0)),
                              man(lean=3, hand=(11, -18), off=(-5, -13), fl=(7, 0), fb=(-5, 0), cloak=.4)], A, 6)
    save_sprite("man_hurt", [man(hip=(-1, -13), lean=-4, hand=(5, -20), off=(-8, -19), fl=(6, 0), fb=(-1, -1), head=(-1, 1), cloak=-.2, blink=True)], A)
    save_sprite("man_climb", [man(hip=(0, -14), lean=0, hand=(4, -26 + k * 4), off=(-3, -22 - k * 4), fl=(3, -4 + k * 3), fb=(-3, -1 - k * 3)) for k in (0, .5, 1, .5)], A, 7)
    save_sprite("man_kneel", [man(hip=(-1, -8), lean=2, hand=(6, -9), off=(5, -8), fl=(5, 0), fb=(-6, 0), blade=95, head=(1, 2), cloak=.05)], A)
    # collapse
    d = [man(hip=(-1, -10), lean=-2, hand=(4, -10), off=(-6, -12), fl=(5, 0), fb=(-5, 0), head=(-1, 2), blink=True)]
    d.append(d[0].rotate(48, center=(AX - 3, AY - 6)))
    d.append(d[0].rotate(88, center=(AX - 3, AY - 7), translate=(0, 3)))
    save_sprite("man_die", d, A, 9)


# ---------------------------------------------------------------- wolf
WW, WH, WX, WY = 80, 56, 36, 50


def wolf(hip=(-9, -12), chest=(6, -15), head=(17, -20), jaw=0.0, legs=((-11, 0), (-6, 0), (7, 0), (12, 0)), tail=(-22, -13),
         eye=(255, 74, 40), hang=0.0, arc=None, rear=False, seed=3, arms=None, ear=0.0, ramp="wolf", belly="wolfbelly"):
    """legs = back-far, back-near, front-far, front-near feet, relative to the anchor."""
    f = Fig(WW, WH, seed)
    o = lambda p: (WX + p[0], WY + p[1])
    hp, cs, hd = o(hip), o(chest), o(head)
    # tail
    t = o(tail)
    mid = ((hp[0] + t[0]) / 2 - 1, (hp[1] + t[1]) / 2 - 2)
    f.chain([(hp[0] - 3, hp[1] - 1), mid, t], [2.2, 3.3, .8], ramp, shade=-.1, fur=1.0)

    def hind(foot, sd):
        a, b = (hp[0], hp[1] + 1), o((foot[0], foot[1] - 1.5))
        hock = (b[0] - 3.2, b[1] - 5)
        k = ik(a, hock, 6.5, 6.5, 1)
        f.chain([a, k, hock], [4.6, 3.3, 1.9], ramp, shade=sd, fur=.7)
        f.chain([hock, b], [1.8, 1.5], ramp, shade=sd)
        f.cap(b, (b[0] + 3, b[1] + .3), 1.6, 1.2, ramp, shade=sd)
        f.px(b[0] + 4.6, b[1] + .8, (230, 226, 206))

    def fore(foot, sd):
        a, b = (cs[0] + 1, cs[1] + 2), o((foot[0], foot[1] - 1.5))
        k = ik(a, b, 7.5, 7.2, 1)
        f.chain([a, k, b], [3.9, 2.7, 1.8], ramp, shade=sd, fur=.6)
        f.cap(b, (b[0] + 3, b[1] + .3), 1.8, 1.3, ramp, shade=sd)
        f.px(b[0] + 4.6, b[1] + .8, (230, 226, 206))
        f.px(b[0] + 3, b[1] + 1.4, (230, 226, 206))

    hind(legs[0], -.3)
    if arms is None:
        fore(legs[2], -.3)
    else:
        a = (cs[0] - 1, cs[1])
        b = o(arms[0])
        f.chain([a, ik(a, b, 8, 8, 1), b], [3.6, 2.8, 2.1], ramp, shade=-.28, fur=.6)
        for q in (-1.6, 0, 1.6):
            f.line((b[0] + 1, b[1] + q), (b[0] + 4.5, b[1] + q * 1.6 + 1), (214, 214, 200))
    # body: haunch, waist, barrel chest, shaggy hackles
    f.cap(hp, cs, 5.0, 7.2, ramp, fur=.7)
    f.cap((hp[0] + 3, hp[1] + 3.4), (cs[0], cs[1] + 4.6), 1.6, 2.6, belly, shade=-.15, seam=False, rim=False)
    neck = ((cs[0] + hd[0]) / 2, (cs[1] + hd[1]) / 2)
    f.chain([(cs[0] - 1, cs[1] - 2), neck, hd], [7.0, 5.4, 4.2], ramp, shade=.03, fur=1.3, seam=False)
    for i in range(5):
        q = i / 4
        bx, by = hp[0] + (neck[0] - hp[0]) * q, hp[1] - 4 + (neck[1] - 5 - hp[1] + 4) * q - S(q * 3.1) * 2.4
        f.poly([(bx - 1, by + 3), (bx - 4.2, by - 2.2 - q), (bx + 2.4, by + 2)], ramp, .1, seam=False)
    hind(legs[1], .02)
    # head
    ang = math.atan2(hd[1] - cs[1] + 6, hd[0] - cs[0]) * .35 + hang
    d, n = (C(ang), S(ang)), (-S(ang), C(ang))
    P = lambda a, b: (hd[0] + d[0] * a + n[0] * b, hd[1] + d[1] * a + n[1] * b)
    f.poly([P(-4, -2), P(-6.5 - ear, -9 + ear), P(-.5, -4)], ramp, -.2)
    if jaw > .05:
        f.poly([P(1, 1), P(9, 1), P(7.5, 2 + jaw * 5), P(1, 3 + jaw * 2)], "red", -.05, seam=False)
    f.cap(P(1, 2.4 + jaw * 1.3), P(8.2 - jaw, 2 + jaw * 5), 2.0, 1.1, ramp, shade=-.12)
    f.ell(P(0, 0), (5.2, 4.5), math.degrees(ang), ramp, .05, fur=.6, seam=False)
    f.cap(P(3, .2), P(10.5, .5), 2.8, 1.6, ramp, shade=.08, seam=False)
    f.poly([P(-3, -2.5), P(-3.8 - ear, -10.5 + ear), P(1.6, -3.4)], ramp, .15)
    f.px(*P(11.8, -.6), (8, 8, 14)); f.px(*P(11, -1), (8, 8, 14))
    f.px(*P(3, -1.3), eye); f.px(*P(4, -1.1), (255, 214, 120))
    for a in ((9.6, 6.8, 4.4) if jaw > .05 else (8.8, 5.6)):
        f.px(*P(a, 2.3), (244, 240, 222))
    if jaw > .4:
        f.px(*P(7.2 - jaw, .9 + jaw * 4.6), (244, 240, 222)); f.px(*P(5, 1 + jaw * 4), (244, 240, 222))
    if arms is None:
        fore(legs[3], .06)
    else:
        a = (cs[0] + 2, cs[1] + 1)
        b = o(arms[1])
        f.chain([a, ik(a, b, 8.5, 8.5, 1), b], [4.4, 3.2, 2.4], ramp, shade=.08, fur=.7)
        for q in (-2, 0, 2):
            f.line((b[0] + 1, b[1] + q), (b[0] + 5.5, b[1] + q * 1.6 + 1), (244, 240, 222))
    im = f.render()
    if arc:
        cx, cy, r1, a0, a1 = arc
        px = im.load()
        for y in range(WH):
            for x in range(WW):
                dx, dy = x - (WX + cx), y - (WY + cy)
                r, a = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
                if a0 <= a <= a1:
                    k = S((a - a0) / (a1 - a0) * math.pi)
                    for j in range(3):  # three parallel claw tracks
                        q = r1 - j * 5
                        if abs(r - q) < 1.5 * k + .2:
                            px[x, y] = (255, 250, 236, 255) if abs(r - q) < .8 else (226, 70, 50, 255)
    return im


def wolf_all():
    A = (WX, WY)
    idle = []
    for i in range(6):
        b = .7 * S(i / 6 * TAU)
        idle.append(wolf(chest=(6, -15 + b), head=(17, -19 + b * 1.4), tail=(-22, -11 - b * 2)))
    save_sprite("wolf_idle", idle, A, 8)
    run = []
    for i in range(6):
        p = i / 6 * TAU
        st = C(p)  # gather and stretch
        bk = lambda q: (-9 + 11 * C(q), min(0, 6 * S(q)))
        fr = lambda q: (9 + 12 * C(q), min(0, 6 * S(q)))
        run.append(wolf(hip=(-10 - st * 1.5, -13 - 2.4 * S(p)), chest=(8 + st * 2, -15 + 2 * S(p)), head=(21 + st * 2, -17 + 1.6 * S(p)),
                        legs=(bk(p + 2.5), bk(p + 3.1), fr(p - .6), fr(p)), tail=(-25, -16 + 3 * S(p)), jaw=.25, ear=1.6))
    save_sprite("wolf_run", run, A, 4)
    save_sprite("wolf_jump", [wolf(hip=(-9, -12), chest=(7, -19), head=(18, -25), legs=((-17, 1), (-14, 2), (10, -9), (15, -10)), tail=(-23, -7), ear=1)], A)
    save_sprite("wolf_fall", [wolf(hip=(-9, -17), chest=(7, -14), head=(18, -15), legs=((-13, -8), (-9, -7), (13, -1), (17, -2)), tail=(-21, -26), ear=.5)], A)
    save_sprite("wolf_claw1", [
        wolf(hip=(-7, -12), chest=(3, -22), head=(12, -29), arms=((2, -30), (-3, -34)), legs=((-10, 0), (-4, 0), (0, 0), (0, 0)), tail=(-20, -7), jaw=.6),
        wolf(hip=(-5, -12), chest=(8, -19), head=(18, -24), arms=((9, -14), (20, -16)), legs=((-12, 0), (-3, 0), (0, 0), (0, 0)), tail=(-20, -12), jaw=1, arc=(4, -17, 31, -72, 48)),
        wolf(hip=(-5, -12), chest=(8, -16), head=(19, -19), arms=((8, -7), (18, -5)), legs=((-12, 0), (-3, 0), (0, 0), (0, 0)), tail=(-20, -15), jaw=.6)], A, 4)
    save_sprite("wolf_claw2", [
        wolf(hip=(-5, -12), chest=(7, -18), head=(16, -23), arms=((15, -10), (-2, -10)), legs=((-12, 0), (-3, 0), (0, 0), (0, 0)), tail=(-20, -12), jaw=.5),
        wolf(hip=(-4, -13), chest=(10, -20), head=(20, -26), arms=((4, -14), (23, -22)), legs=((-12, 0), (-2, 0), (0, 0), (0, 0)), tail=(-20, -14), jaw=1, arc=(5, -16, 33, -55, 66)),
        wolf(hip=(-5, -13), chest=(8, -22), head=(17, -29), arms=((6, -14), (15, -33)), legs=((-12, 0), (-3, 0), (0, 0), (0, 0)), tail=(-20, -12), jaw=.5)], A, 4)
    save_sprite("wolf_pounce", [wolf(hip=(-12, -14), chest=(8, -15), head=(22, -16), legs=((-24, -9), (-21, -7), (22, -10), (25, -8)), tail=(-29, -17), jaw=1, ear=2.4, seed=k) for k in (3, 8)], A, 3)
    save_sprite("wolf_wall", [wolf(hip=(-3, -10), chest=(3, -24), head=(3, -34), hang=-1.1, legs=((7, -3), (8, -7), (11, -27), (11, -32)), tail=(-14, -2), jaw=.2)], A)
    save_sprite("wolf_howl", [wolf(hip=(-7, -10), chest=(4, -20), head=(9 + .5 * k, -33), hang=-1.15, jaw=.8 + .2 * k, legs=((-9, 0), (-3, 0), (6, 0), (9, 0)), tail=(-20, -4), ear=1.8) for k in (0, 1)], A, 5)
    save_sprite("wolf_hurt", [wolf(hip=(-6, -13), chest=(6, -18), head=(13, -27), hang=-.5, jaw=1, legs=((-7, 0), (-1, -1), (13, -6), (16, -9)), tail=(-18, -4), ear=2.4)], A)
    # change of skin: man -> hunched half-thing -> wolf
    mid = [wolf(hip=(-3, -13), chest=(2, -23), head=(8, -30), arms=((8, -18), (10, -14)), legs=((-5, 0), (3, 0), (0, 0), (0, 0)), tail=(-8, -8), jaw=.7),
           wolf(hip=(-4, -13), chest=(1, -25), head=(4, -35), hang=-.9, arms=((-6, -20), (12, -22)), legs=((-7, 0), (3, 0), (0, 0), (0, 0)), tail=(-14, -8), jaw=1),
           wolf(hip=(-6, -12), chest=(5, -19), head=(14, -23), legs=((-9, 0), (-4, 0), (7, 0), (11, 0)), tail=(-19, -10), jaw=.6)]
    save_sprite("wolf_shift", mid, A, 5)


if __name__ == "__main__":
    os.makedirs(f"{ROOT}/../build", exist_ok=True)
    man_all()
    wolf_all()
    sheet(["man_idle", "man_run", "man_jump", "man_fall", "man_slash1", "man_slash2", "man_slash3", "man_throw", "man_climb", "man_die"], f"{ROOT}/../build/man.png", 3)
    sheet(["wolf_idle", "wolf_run", "wolf_jump", "wolf_claw1", "wolf_claw2", "wolf_pounce", "wolf_wall", "wolf_howl", "wolf_shift"], f"{ROOT}/../build/wolf.png", 3)
