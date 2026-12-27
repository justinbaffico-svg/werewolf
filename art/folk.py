"""Villagers, portraits, pickups. Run from the repo root: python3 art/folk.py"""
from bosses import *

RAMP.update(
    auburn=hx("1c0b0a", "46180f", "7c2f17", "b05a28", "d99350"),
    fleece=hx("4a4650", "7d7880", "b0aaa6", "d8d2c4", "f3edda"),
    tanned=hx("2c1512", "5c2e22", "8c543a", "b98058", "dfae82"),
    fair=hx("4a2628", "84504a", "bd8468", "e2b592", "f8dcc0"),
    ochre=hx("20140c", "4a3018", "7c5526", "ab7f3c", "d6b064"),
)

VW, VH, VX, VY = 56, 48, 26, 44
V = (VX, VY)
vo = lambda p: (VX + p[0], VY + p[1])


def shoes(f, x0, x1, ramp="leather"):
    for x, sd in ((x0, -.25), (x1, 0)):
        b = vo((x, -1.7))
        f.cap(b, (b[0] + 2.8, b[1] + .3), 1.7, 1.3, ramp, sd)


def mini(f, hd, ramp="skin", r=(3.7, 4.1), eye=(1, 3), brow=None, mouth=None, blink=False, nose=True):
    """Small face turned right."""
    f.ell(hd, r, 0, ramp, .08)
    if nose:
        f.cap((hd[0] + r[0] - .3, hd[1] + .4), (hd[0] + r[0] + .5, hd[1] + .9), .9, .9, ramp, .12, seam=False)
    d = []
    for x in eye:
        d.append((x, 0, RAMP[ramp][1] if blink else BLACK))
        if brow:
            d.append((x, -2, brow))
    if mouth:
        d += [(q, 2, mouth) for q in (1, 2)]
    dots(f, hd, d)


# ---------------------------------------------------------------- the village
def merrin(i):
    b = (0, 0, 1, 1)[i]  # breath in whole pixels, so faces hold still
    f = Fig(VW, VH, 61)
    hp, ch, hd = vo((-1, -11)), vo((1.6, -17.6 + b)), vo((5, -23 + b))
    shoes(f, -3, 2)
    st = vo((12, -13 + b * .4))
    f.chain([(st[0] + .6, VY - 1), st, (st[0] - .4, st[1] - 7), (st[0] + 1.6, st[1] - 9.6)], [.9, 1, 1, 1.3], "wood", shade=.3)
    f.poly([(ch[0] - 4, ch[1]), (ch[0] + 4, ch[1] + 1), (hp[0] + 6, hp[1] + 2), (hp[0] + 7.4, VY - 2), (hp[0] - 7, VY - 2), (hp[0] - 5.4, hp[1])], "russet", -.06)
    f.poly([(ch[0] + .6, ch[1] + 3), (ch[0] + 4.4, ch[1] + 3), (hp[0] + 6, VY - 4.4), (hp[0] + .4, VY - 4)], "linen", -.1)
    # shawl over a bent back, herbs at the belt
    f.poly([(hd[0] - 3, hd[1] + 2), (ch[0] - 5.4, ch[1] - 1), (ch[0] - 8, ch[1] + 6), (ch[0] - 7, ch[1] + 11), (ch[0] - 4, ch[1] + 8.6), (ch[0] - 1.6, ch[1] + 12), (ch[0] + 1, ch[1] + 7), (ch[0] + 4.6, ch[1] + 3), (ch[0] + 4, ch[1] - 2)], "green", .06)
    for q in range(3):
        f.cap((hp[0] - 3 + q * 1.4, hp[1] + .4), (hp[0] - 4.6 + q * 2, hp[1] + 5), .7, .9, "straw" if q == 1 else "green", .22)
    f.ell((hd[0] - 1, hd[1] - .4), (4.8, 5), 0, "linen", .02)
    f.poly([(hd[0] - 4, hd[1] + 1), (hd[0] + 1, hd[1] + 4), (hd[0] - 2, hd[1] + 7), (hd[0] - 6.6, hd[1] + 4.4)], "linen", -.1)
    mini(f, (hd[0] + 1.2, hd[1] + .6), "fair", (3.3, 3.7), mouth=(124, 60, 56), blink=i == 2)
    f.cap((hd[0] + 4.6, hd[1] + 1.4), (hd[0] + 5.6, hd[1] + 2.4), .8, .7, "fair", .04, seam=False)
    f.cap((hd[0] - 2, hd[1] - 3.4), (hd[0] + 3.6, hd[1] - 2.8), .9, .8, "linen", .14, seam=False)
    h = (st[0], st[1] - .6)
    limb(f, (ch[0] + 1, ch[1] + 1), h, 6, 6.2, [2.3, 2.1, 1.7], "russet", .06, -1)
    f.ell(h, (1.7, 1.7), 0, "fair", .06)
    return f.render()


def godric(i):
    b = (0, 0, 1, 1)[i]  # breath in whole pixels, so faces hold still
    f = Fig(VW, VH, 62)
    hp, ch, hd = vo((0, -12.5)), vo((.6, -21 + b)), vo((2.6, -27.6 + b))
    hm = (11, (-14, -17, -19, -15)[i])
    a = vo((10, -12.6))
    limb(f, (ch[0], ch[1]), a, 6.4, 6.4, [3, 2.6, 2.1], "tanned", -.22, -1)
    f.ell(a, (2.3, 1.9), 0, "tanned", -.06)
    for x, sd in ((-4, -.25), (3.4, 0)):
        k = vo((x, -2.2))
        f.chain([(hp[0] + x * .4, hp[1]), (k[0] + .4, hp[1] + 5.6), k], [3.4, 2.8, 2.2], "ink", shade=sd + .22)
        f.cap(k, (k[0] + 3.2, k[1] + .5), 2.1, 1.6, "leather", sd)
    f.cap(ch, hp, 6.4, 5, "linen", -.1)
    f.poly([(ch[0] - 1.6, ch[1] - 2.4), (ch[0] + 5, ch[1] - 2), (hp[0] + 5.8, hp[1]), (hp[0] + 6.4, hp[1] + 7.4), (hp[0] - 2.4, hp[1] + 7.8), (hp[0] - 2.6, hp[1])], "leather", .02)
    f.cap((hp[0] - 5, hp[1] - 1.4), (hp[0] + 5.6, hp[1] - 1), .9, .9, "leather", .24)
    f.cap((ch[0] - 1.4, ch[1] - 2), (ch[0] - 3.6, ch[1] - 5), .8, .8, "leather", .1)
    f.cap(ch, (hd[0] - .6, hd[1] + 3), 3, 2.8, "tanned", -.12)
    mini(f, hd, "tanned", (4.4, 4.6), brow=(21, 12, 13), blink=i == 3)
    f.cap((hd[0] - 3.6, hd[1] - .6), (hd[0] - 3, hd[1] + 2.4), 1.2, 1.5, "hair", .04, seam=False)
    f.poly([(hd[0] - 3, hd[1] + 1.6), (hd[0] + 4.6, hd[1] + 1.8), (hd[0] + 4.6, hd[1] + 5), (hd[0] + 2, hd[1] + 8), (hd[0] - 1.6, hd[1] + 5.6)], "hair", .06)
    f.px(hd[0] + 2, hd[1] + 3, (124, 48, 44)); f.px(hd[0] + 3, hd[1] + 3, (124, 48, 44))
    h = vo(hm)
    P = axis(h, -52 - 5 * (i in (1, 2)))
    f.cap(P(-3), P(8), .95, .95, "wood", .3)
    f.poly([P(6.4, -4), P(11, -4), P(11, 3.4), P(6.4, 3.4)], "steel", -.06)
    sh = (ch[0] - .6, ch[1] - .4)
    limb(f, sh, h, 6.6, 6.6, [3.3, 2.7, 2.2], "tanned", .08, -1)
    f.ell((sh[0], sh[1] - .4), (3.7, 3.3), 0, "linen", .06)
    f.ell(h, (2.2, 2.2), 0, "tanned", .12)
    return f.render()


def tam(i):
    b = (0, 0, 1, 1)[i]  # breath in whole pixels, so faces hold still
    lk = (0, 0, -1, -1)[i]  # still looking for that sheep
    f = Fig(VW, VH, 63)
    hp, ch, hd = vo((0, -7.6)), vo((.4, -12 + b)), vo((1.4 + lk, -17.4 + b))
    c = vo((8.6, -10))
    f.chain([(c[0] + .8, VY - 1), (c[0] - .4, c[1] - 11), (c[0] + .4, c[1] - 14.4), (c[0] + 3, c[1] - 15.6), (c[0] + 5, c[1] - 13.4), (c[0] + 4.2, c[1] - 11.4)], [.85, .85, .9, .9, .85, .7], "wood", shade=.36)
    for x, sd in ((-2.4, -.25), (2, 0)):
        k = vo((x, -1.7))
        f.cap((hp[0] + x * .5, hp[1]), k, 2, 1.4, "linen", sd - .1)
        f.cap(k, (k[0] + 2.6, k[1] + .3), 1.6, 1.3, "leather", sd)
    f.cap(ch, hp, 3.6, 3.3, "ochre", 0)
    f.poly([(hp[0] - 3.8, hp[1] - 1), (hp[0] + 3.8, hp[1] - 1), (hp[0] + 4.8, hp[1] + 3), (hp[0] - 5, hp[1] + 3.2)], "ochre", .03)
    f.ell((ch[0] - 1.2, ch[1] + 1), (3.4, 4), 0, "fleece", 0, fur=.8)
    f.px(hp[0] + 2, hp[1] - 1, (120, 80, 40))
    f.ell((hd[0] - .8, hd[1] + .4), (4.4, 4.2), 0, "straw", .0, fur=.7)
    mini(f, hd, "fair", (3.7, 3.8), mouth=(124, 48, 44), blink=i == 1)
    f.px(hd[0] + 1, hd[1] + 1.4, (189, 132, 104))
    f.cap((hd[0] - 4.4, hd[1] - 2.6), (hd[0] + 4, hd[1] - 3), 1.4, 1.2, "blue", .04)
    f.ell((hd[0] - 1.8, hd[1] - 4.2), (4.6, 2.6), -10, "blue", .08, seam=False)
    f.cap((hd[0] - 5, hd[1] - 3.6), (hd[0] - 7.4, hd[1] - 1 + b), 1.5, .9, "blue", 0, seam=False)
    limb(f, (ch[0] + 1, ch[1] + .2), (c[0], c[1] - 1), 4.4, 4.4, [2, 1.8, 1.5], "ochre", .12, -1)
    f.ell((c[0], c[1] - 1), (1.5, 1.5), 0, "fair", .06)
    return f.render()


def ysolde(i):
    b, w = (0, 0, 1, 1)[i], .8 * S(i / 4 * TAU + 1)
    f = Fig(VW, VH, 64)
    hp, ch, hd = vo((0, -13)), vo((.6, -20.4 + b)), vo((2, -26.8 + b))
    f.cap(vo((2, -1.4)), vo((5, -1.2)), 1.2, .9, "leather", 0)
    # cloak and long plait
    f.poly([(ch[0] + 1, ch[1] - 3), (ch[0] - 4.4, ch[1] - 1.6), (hp[0] - 7 - w, hp[1] + 3), (hp[0] - 9.6 - w * 1.6, VY - 1.6), (hp[0] - 2, VY - 1.6), (hp[0], hp[1])], "cloak", -.02)
    f.poly([(ch[0] - 3, ch[1] - 1), (ch[0] + 3.6, ch[1] - 1), (hp[0] + 3, hp[1] - 2), (hp[0] + 5, hp[1] + 4), (hp[0] + 7 + w * .6, VY - 1.6), (hp[0] - 5.6 - w, VY - 1.6), (hp[0] - 3.4, hp[1] - 1)], "blue", .02)
    for q in (-1.4, 1.6):
        f.line((hp[0] + q, hp[1] + 3), (hp[0] + q * 1.8 + w * .5, VY - 4), (22, 33, 64))
    f.cap((hp[0] - 3, hp[1] - 1.6), (hp[0] + 3.4, hp[1] - 1.2), .75, .75, "gold", 0)
    f.line((hp[0] + 2, hp[1]), (hp[0] + 2.4 + w * .4, hp[1] + 6), (163, 102, 28))
    f.cap(ch, (hd[0] - .4, hd[1] + 3), 1.8, 1.7, "fair", -.14)
    f.ell((hd[0] - 1.4, hd[1] - .2), (4.6, 5), 0, "auburn", .04)
    f.chain([(hd[0] - 3.6, hd[1] + 2), (hd[0] - 4.8, hd[1] + 7), (hd[0] - 3.4 - w * .5, hd[1] + 13), (hd[0] - 4 - w, hd[1] + 17)], [2.3, 2, 1.7, .8], "auburn", shade=0)
    for q in (5, 8, 11, 14):
        f.px(hd[0] - 4.2, hd[1] + q, (70, 24, 15)); f.px(hd[0] - 3.2, hd[1] + q + 1, (70, 24, 15))
    mini(f, (hd[0] + .8, hd[1] + .3), "fair", (3.2, 3.8), blink=i == 2, mouth=None)
    f.px(hd[0] + 3, hd[1] + 2.5, (176, 60, 58)); f.px(hd[0] + 2, hd[1] + 2.5, (176, 60, 58))
    f.cap((hd[0] - 3, hd[1] - 2.8), (hd[0] + 3, hd[1] - 2.6), 1.5, 1, "auburn", .12, seam=False)
    f.cap((hd[0] - 4, hd[1] - 2), (hd[0] + 3.6, hd[1] - 1.8), .55, .55, "gold", .12, seam=False)
    # hands folded over a secret
    h = vo((6, -15.6 + b * .6))
    limb(f, (ch[0] + .8, ch[1]), h, 5, 5, [2.1, 2, 1.8], "blue", .12, -1)
    f.poly([(h[0] - 3, h[1] - 1), (h[0] - .6, h[1] - .4), (h[0] - 2, h[1] + 5), (h[0] - 4, h[1] + 3)], "blue", -.02)
    f.ell(h, (1.7, 1.5), 0, "fair", .08); f.ell((h[0] + 1, h[1] - 1), (1.3, 1.2), 0, "fair", .12)
    return f.render()


def villager_a(i):
    b = (0, 0, 1, 1)[i]  # breath in whole pixels, so faces hold still
    f = Fig(VW, VH, 65)
    hp, ch, hd = vo((0, -12)), vo((.4, -20 + b)), vo((1.8, -26.2 + b))
    for x, sd in ((-3.4, -.25), (2.6, 0)):
        k = vo((x, -2))
        f.chain([(hp[0] + x * .4, hp[1]), (k[0] + .4, hp[1] + 5.4), k], [2.8, 2.2, 1.7], "linen", shade=sd - .2)
        f.cap(k, (k[0] + 2.8, k[1] + .4), 1.8, 1.4, "leather", sd - .1)
    f.cap(ch, hp, 4.8, 4.8, "ochre", -.06)
    f.poly([(hp[0] - 4.8, hp[1] - 1), (hp[0] + 5, hp[1] - 1), (hp[0] + 5.8, hp[1] + 5), (hp[0] - 5.8, hp[1] + 5)], "ochre", -.04)
    f.cap((hp[0] - 4.4, hp[1] - .6), (hp[0] + 4.8, hp[1] - .4), .8, .8, "leather", .1)
    f.ell((hd[0] - .8, hd[1] + .2), (4.5, 4.8), 0, "cloak", .1)
    f.cap((hd[0] - 3, hd[1] - 3), (hd[0] - 7, hd[1] + 2.6 + b), 2, .9, "cloak", .04)
    mini(f, (hd[0] + 1, hd[1] + .5), "skin", (3.2, 3.6), blink=i == 1)
    f.cap((hd[0] + .4, hd[1] + 3.6), (hd[0] + 3, hd[1] + 3), 1.2, 1, "hair", .14, seam=False)
    f.cap((ch[0] - 3.6, ch[1] - 2), (ch[0] + 3.4, ch[1] - 1.6), 2.4, 2.1, "cloak", .16)
    h = vo(((8.6, -15), (8, -18), (6.4, -22.4), (8, -18))[i])
    f.poly([(h[0] - .4, h[1] - 3.4), (h[0] + 4, h[1] - 3.4), (h[0] + 3.6, h[1] + 1.8), (h[0], h[1] + 1.8)], "wood", .3)
    f.line((h[0], h[1] - 3), (h[0] + 3, h[1] - 3), (232, 226, 207))
    limb(f, (ch[0] + .8, ch[1] - .4), h, 5.4, 5.4, [2.5, 2.2, 1.8], "ochre", .08, -1)
    f.ell(h, (1.8, 1.7), 0, "skin", .1)
    return f.render()


def villager_b(i):
    b, w = (0, 0, 1, 1)[i], S(i / 4 * TAU)
    f = Fig(VW, VH, 66)
    hp, ch, hd = vo((0, -12.4)), vo((.4, -19.6 + b)), vo((1.8, -25.8 + b))
    shoes(f, -3, 2.4)
    f.poly([(ch[0] - 3.8, ch[1] - 1), (ch[0] + 3.8, ch[1] - 1), (hp[0] + 3.6, hp[1] - 1), (hp[0] + 7, VY - 2.4), (hp[0] - 7, VY - 2.4), (hp[0] - 4, hp[1] - 1)], "green", -.02)
    f.poly([(hp[0] - .6, hp[1] - 2), (hp[0] + 3.8, hp[1] - 2), (hp[0] + 6, VY - 5), (hp[0], VY - 4.4)], "linen", 0)
    f.cap((hp[0] - 3.8, hp[1] - 1.6), (hp[0] + 3.8, hp[1] - 1.6), .7, .7, "linen", .06)
    f.ell((hd[0] - .8, hd[1]), (4.5, 4.8), 0, "linen", .06)
    f.poly([(hd[0] - 4.6, hd[1] + 1), (hd[0] + 1, hd[1] + 4), (ch[0] + 3, ch[1] + .6), (ch[0] - 5, ch[1] + 1)], "linen", -.02)
    mini(f, (hd[0] + 1.2, hd[1] + .4), "skin", (3, 3.5), mouth=(124, 48, 44), blink=i == 3)
    # bucket on a swinging arm
    h = vo((6.6, -13.4))
    c = (h[0] + 1.4 + w * .7, h[1] + 7.4)
    f.line((h[0] - 2.2 + w * .4, h[1] + 4), h, (133, 147, 166)); f.line((h[0] + 5 + w * .4, h[1] + 4), h, (133, 147, 166))
    f.poly([(c[0] - 3.8, c[1] - 3.4), (c[0] + 3.8, c[1] - 3.4), (c[0] + 3, c[1] + 3.4), (c[0] - 3, c[1] + 3.4)], "wood", .24)
    f.cap((c[0] - 3.3, c[1] + .6), (c[0] + 3.3, c[1] + .6), .55, .55, "steel", 0, seam=False)
    f.line((c[0] - 2.4, c[1] - 3), (c[0] + 2.4, c[1] - 3), (122, 154, 204))
    limb(f, (ch[0] + .6, ch[1]), h, 5, 5, [2.2, 2, 1.7], "green", .14, -1)
    f.ell(h, (1.7, 1.6), 0, "skin", .1)
    return f.render()


def sheep(i):
    f = Fig(44, 32, 67)
    x, y = 20, 28
    b = .4 * S(i / 4 * TAU)
    for dx, sd in ((-6, -.2), (4, -.2), (-4, .1), (6, .1)):
        f.cap((x + dx, y - 7), (x + dx, y - 1.4), 1.2, 1, "ink", sd)
        f.cap((x + dx, y - 1.2), (x + dx + 1, y - 1), 1.1, .9, "ink", sd + .1)
    f.cap((x - 9, y - 12), (x - 11, y - 9), 1.8, 1.4, "fleece", -.1, fur=.7)
    for dx, dy, r in ((-5, -10, 5), (4, -10, 5), (-6, -13, 4.4), (-1, -14.6 - b, 4.8), (4.6, -13.6 - b, 4.6), (-1, -9, 5)):
        f.ell((x + dx, y + dy), (r, r * .92), 0, "fleece", .02, fur=.8, seam=dx in (-1, 4.6))
    for dx, dy in ((-7, -12), (-3, -15), (1, -11), (-4, -9), (5, -9), (4, -14)):
        f.cap((x + dx - 1, y + dy), (x + dx + 1, y + dy + .8), .5, .5, "fleece", -.34, seam=False, rim=False)
    dn = (0, 0, .7, .7)[i]
    h = (x + 10.6, y - 15 + b + dn)
    f.poly([(h[0] - 2, h[1] - 1.4), (h[0] - 6.4, h[1] + .4 + dn), (h[0] - 2.4, h[1] + 1.4)], "ink", .24)
    f.cap(h, (h[0] + 3.4, h[1] + 3.4), 2.9, 1.9, "ink", .2)
    f.ell((h[0] - .8, h[1] - 2.2), (3, 2), 0, "fleece", .1, fur=.6)
    dots(f, h, [(1, 0, (50, 56, 80) if i == 1 else (251, 223, 134)), (2, 0, BLACK)])
    if i in (2, 3):  # chewing, unbothered
        f.line((h[0] + 4 + (i == 3), h[1] + 5), (h[0] + 7, h[1] + 4 + i % 2 * 2), (111, 149, 96))
    return f.render()


def village_all():
    for n, fn, hold in (("merrin", merrin, 12), ("godric", godric, 10), ("tam", tam, 14), ("ysolde", ysolde, 13), ("villager_a", villager_a, 16), ("villager_b", villager_b, 13)):
        save_sprite(f"{n}_idle", [fn(i) for i in range(4)], V, hold)
    save_sprite("sheep_idle", [sheep(i) for i in range(4)], (20, 28), 14)


# ---------------------------------------------------------------- portraits
BACK = (19, 18, 30)


def frame(f, back=BACK):
    im = Image.new("RGBA", (48, 48), (*back, 255))
    im.alpha_composite(f.render(rimk=.3))
    return im


def eyes(f, c, iris, lid=(20, 12, 16), white=(226, 220, 206), brow=None, ang=0, sad=0, bag=None, narrow=False):
    """Two eyes, the far one foreshortened. c = bridge of the nose. ang > 0 frowns, sad > 0 pleads."""
    d = [(-7, -1, lid), (-6, -1, lid), (-5, -1, lid), (-4, -1, lid), (-7, 0, lid), (-6, 0, white), (-5, 0, iris), (-4, 0, BLACK), (-3, 0, white)]
    d += [(3, -1, lid), (4, -1, lid), (5, -1, lid), (3, 0, white), (4, 0, iris), (5, 0, BLACK)]
    if not narrow:
        d += [(-6, 1, white), (-5, 1, iris), (-4, 1, iris), (4, 1, iris), (3, 1, white)]
        d += [(-6, -2, lid), (-5, -2, lid)]
    if bag:
        d += [(-6, 3, bag), (-5, 3, bag), (-4, 3, bag), (4, 3, bag), (5, 3, bag)]
    if brow:
        for i in range(6):
            y = -4 + round(ang * i / 5 - sad * i / 5)
            d += [(-8 + i, y, brow), (-8 + i, y - 1, brow)]
        for i in range(4):
            y = -4 + round(ang * (3 - i) / 3 - sad * (3 - i) / 3)
            d += [(3 + i, y, brow)] + ([(3 + i, y - 1, brow)] if i < 3 else [])
    dots(f, c, d)


def head(f, c, ramp, r=(10.4, 11), jaw=(7.6, 7.4), nose=1.0, ear=True, chin=0.0, sh=.04):
    """Skull, jaw, ear, nose; returns the bridge point for eyes()."""
    x, y = c
    k = dict(dither=.35)
    if ear:
        f.ell((x - 9.6, y + 2.4), (2.6, 3.6), -8, ramp, -.08, **k)
        f.ell((x - 9.4, y + 2.6), (1.2, 2), -8, ramp, -.36, seam=False, rim=False)
    f.ell((x, y), r, 0, ramp, sh, seam=not ear, **k)
    f.poly([(x - 9, y + 1), (x + 9.6, y + 1), (x + 8.4, y + 8), (x + 5.4, y + 12.6 + chin), (x + .8, y + 13 + chin), (x - 5, y + 9.6)], ramp, sh - .02, seam=False, bulge=.6, **k)
    f.ell((x - 5, y + 6), (3.4, 2.6), 20, ramp, sh + .04, seam=False, rim=False, **k)
    b = (x + 3.6, y)
    f.poly([(b[0] - .4, b[1] - 1), (b[0] + 1.8, b[1] - 1), (b[0] + 2.2 + 2.6 * nose, b[1] + 5), (b[0] + 1.6 + 1.4 * nose, b[1] + 6.6), (b[0] - 1.6, b[1] + 6.4)], ramp, sh + .1, bulge=.5, seam=False, **k)
    n = round(nose)
    lo, md = RAMP[ramp][1], RAMP[ramp][2]
    dots(f, b, [(0, 1, md), (0, 2, md), (-1, 3, md), (-1, 4, md), (-2, 5, md), (-2, 6, lo), (-1, 7, lo), (0, 7, lo), (1, 7, md), (2, 7, lo), (3 + n, 5, md), (3 + n, 6, lo), (2 + n, 7, lo)])
    return b


def shoulders(f, ramp, sh=0.0, w=1.0, y=40):
    f.poly([(23 - 25 * w, 50), (23 - 22 * w, y + 1), (23 - 11 * w, y - 4), (23 + 10 * w, y - 4), (23 + 20 * w, y + 1), (23 + 24 * w, 50)], ramp, sh, bulge=.7)


def port_rafe():
    f = Fig(48, 48, 71)
    f.ell((19, 25), (17, 20), 0, "cloak", -.12)
    shoulders(f, "cloak", -.02)
    f.cap((22, 34), (22, 42), 6, 6.4, "tanned", -.2)
    f.poly([(12, 38), (20, 42), (26, 46), (32, 41), (34, 38), (38, 48), (8, 48)], "linen", -.04)
    f.ell((21, 17), (13, 13), 0, "hair", .02, fur=.8)
    b = head(f, (23, 20), "skin")
    # three days' beard, wind-broken hair
    f.poly([(14, 24), (17, 26), (22, 28.4), (28, 27.6), (31.6, 25), (31, 30), (28, 34), (23, 34.6), (18, 31)], "hair", .1, seam=False, bulge=.4)
    f.cap((23.6, 30), (28.6, 29.6), 1.2, 1, "skin", .0, seam=False, rim=False)
    f.line((23, 29.6), (29, 29.4), (72, 30, 30))
    for a, bb, w in (((12, 11), (11, 24), 3), ((15, 8), (17, 15), 3.6), ((20, 7), (22.6, 14.4), 3.4), ((26, 7.4), (28.6, 13.4), 3), ((31, 10), (33, 15.6), 2)):
        f.cap(a, bb, w, .7, "hair", .1, seam=False)
    eyes(f, b, (190, 140, 50), brow=(30, 16, 16), ang=1, bag=(122, 74, 60))
    f.line((14, 22), (17, 27), (226, 170, 140))
    f.cap((7, 40), (18, 44), 3.4, 3, "cloak", .1); f.cap((40, 40), (30, 45), 3, 3, "cloak", .1)
    f.ell((24, 46), (2.4, 2.4), 0, "gold", .1)
    return f


def port_wolf():
    f = Fig(48, 48, 72)
    f.poly([(-2, 50), (-2, 20), (8, 8), (22, 14), (30, 32), (34, 50)], "wolf", -.12)
    ruff(f, [(4, 12), (0, 26), (2, 40)], (215, 170), 12, 4, "wolf", -.02, 3, 7)
    ruff(f, [(14, 28), (10, 36), (16, 46)], (130, 90), 13, 4.4, "wolf", -.02, 5, 6)
    ruff(f, [(22, 32), (22, 42)], (100, 80), 12, 4, "wolfbelly", -.04, 6, 4)
    pelt(f, (6, 18), (18, 46), 9, 12, "wolf", 70, 3, 110, 4)
    ruff(f, [(30, 32), (33, 40), (35, 48)], (70, 60), 8, 3.4, "wolf", -.16, 9, 5)
    P = wolfhead(f, (19, 22), 8, 1.1, .16, "wolf", ((255, 74, 40), (255, 236, 150)), 0, "wolfbelly", seed=5)
    return f


def port_merrin():
    f = Fig(48, 48, 73)
    f.ell((20, 23), (15.4, 17), 0, "linen", -.08)
    shoulders(f, "green", -.02, .92, 41)
    f.poly([(9, 30), (22, 36), (34, 33), (32, 42), (22, 46), (12, 42)], "linen", -.04)
    b = head(f, (22.6, 21), "fair", (9.8, 10.4), nose=1.7, ear=False, chin=1)
    f.poly([(9, 24), (8.4, 14), (14, 7), (24, 5), (32, 8.6), (34, 14.6), (24, 11.4), (15.6, 14.6), (13.4, 25), (15, 33)], "linen", .06)
    f.cap((14, 14), (17, 11.6), 1.6, 1.4, "steel", .02, seam=False)
    eyes(f, b, (86, 120, 70), brow=(150, 142, 136), sad=0, bag=(189, 132, 104))
    # crow's feet, laughing mouth, a wart she is fond of
    W_ = (189, 132, 104)
    dots(f, b, [(-9, 1, W_), (-10, 2, W_), (-9, 3, W_), (-3, -4, W_), (-2, -5, W_), (2, -5, W_), (-5, 8, W_), (-6, 7, W_), (-5, 9, W_), (6, 8, W_), (-4, 9, (110, 40, 40)), (-3, 10, (110, 40, 40)), (-2, 10, (110, 40, 40)), (-1, 10, (110, 40, 40)), (0, 10, (110, 40, 40)), (1, 10, (110, 40, 40)), (2, 10, (110, 40, 40)), (3, 9, (110, 40, 40)), (-2, 11, W_), (-1, 11, W_), (0, 11, W_), (-1, 9, (239, 231, 203)), (-7, 6, (132, 80, 74))])
    for i, (x, r) in enumerate(((36, "green"), (39, "straw"), (42, "green"))):  # sprig at the shoulder
        f.cap((38, 47), (x, 34 + i), .8, .6, "green", .16)
        f.ell((x, 33 + i), (1.8, 2.2), 0, r, .2)
    f.cap((6, 42), (22, 47), 3.4, 3, "green", .12); f.cap((38, 43), (24, 47), 2.8, 2.8, "green", .1)
    return f


def port_godric():
    f = Fig(48, 48, 74)
    shoulders(f, "linen", -.12, 1.06, 38)
    f.cap((22, 30), (22, 42), 8.4, 9.4, "tanned", -.2)
    f.poly([(12, 40), (34, 40), (38, 50), (8, 50)], "leather", .02)
    f.cap((12, 41), (8, 34), 1.8, 1.8, "leather", .14); f.cap((33, 41), (37, 35), 1.8, 1.8, "leather", .1)
    f.px(13, 42, HOT); f.px(32, 42, HOT)
    b = head(f, (22.6, 18), "tanned", (11.2, 11), nose=1.5)
    f.cap((12.4, 14), (12.8, 24), 2, 3, "hair", .06, seam=False)
    f.poly([(12, 21), (16, 24.6), (21, 24), (27, 23.4), (32.4, 22), (34, 27), (32, 35), (26, 41), (19, 39.6), (13.6, 32)], "hair", .1, bulge=.6)
    pelt(f, (22, 26), (23, 38), 9, 7, "hair", 46, 4, 100, 4)
    f.cap((20.6, 25.4), (31, 24.8), 1.8, 1.4, "hair", .2, seam=False)
    f.line((23, 28), (29, 27.6), (92, 36, 34)); f.line((24, 29), (28, 29), (150, 74, 62))
    eyes(f, b, (92, 70, 46), brow=(21, 12, 13), ang=1)
    for x, y in ((14, 12), (15, 11), (16, 12), (30, 19), (31, 20)):  # soot
        f.px(x, y, (92, 46, 34))
    f.line((25, 9), (28, 11), (223, 174, 130))
    return f


def port_tam():
    f = Fig(48, 48, 75)
    shoulders(f, "ochre", -.02, .74, 42)
    f.cap((22, 34), (22, 42), 4.4, 4.8, "fair", -.18)
    f.ell((10, 46), (9, 6), 0, "fleece", -.04, fur=1); f.ell((35, 46), (8, 5.6), 0, "fleece", 0, fur=1); f.ell((22, 47), (7, 4), 0, "ochre", .04)
    f.ell((20, 20), (13.4, 12.6), 0, "straw", -.04, fur=1.2)
    b = head(f, (22.6, 22), "fair", (10.6, 10.6), nose=.5, chin=-1.4)
    for a, bb, w in (((13, 14), (11, 25), 2.4), ((17, 12), (17, 17.6), 2.6), ((23, 12), (25, 17.4), 2.4), ((29, 12.4), (31.6, 16.6), 2)):
        f.cap(a, bb, w, .7, "straw", .08, seam=False)
    f.ell((18.6, 8.4), (14.6, 6.8), -8, "blue", .02)
    f.cap((8, 13), (33, 11.4), 2.4, 1.9, "blue", .12)
    f.cap((6, 9), (3.6, 17), 3.4, 2, "blue", -.06)
    eyes(f, b, (74, 120, 170), brow=(146, 106, 48), sad=2)
    K = (189, 132, 104)
    dots(f, b, [(-7, 4, K), (-5, 5, K), (-3, 4, K), (5, 4, K), (-6, 6, K), (-5, 9, (120, 44, 44)), (-4, 10, (120, 44, 44)), (-3, 10, (239, 231, 203)), (-2, 10, (60, 16, 20)), (-1, 10, (239, 231, 203)), (0, 10, (239, 231, 203)), (1, 10, (239, 231, 203)), (2, 10, (120, 44, 44)), (3, 9, (120, 44, 44)), (-3, 9, (120, 44, 44)), (-2, 9, (120, 44, 44)), (-1, 9, (120, 44, 44)), (0, 9, (120, 44, 44)), (1, 9, (120, 44, 44)), (2, 9, (120, 44, 44)), (-3, 11, (120, 44, 44)), (-2, 11, (120, 44, 44)), (-1, 11, (120, 44, 44)), (0, 11, (120, 44, 44)), (1, 11, (120, 44, 44))])
    f.chain([(41, 50), (41, 14), (39.6, 9), (36, 8), (34.6, 11)], [1.5, 1.5, 1.5, 1.4, 1.1], "wood", shade=.3)
    return f


def port_ysolde():
    f = Fig(48, 48, 76)
    f.poly([(3, 48), (5, 34), (5, 20), (10, 8), (17, 3.6), (25, 3), (33, 7), (38, 18), (38.6, 32), (43, 48)], "cloak", -.02)
    f.ell((20.6, 21), (13.4, 16), 0, "auburn", .0)
    shoulders(f, "blue", -.02, .82, 42)
    f.cap((22.6, 31), (22.6, 42), 4.2, 4.6, "fair", -.16)
    f.poly([(15, 39), (22.6, 46), (31, 39), (34, 48), (12, 48)], "blue", .1)
    f.poly([(17.6, 38), (22.6, 44), (28.6, 38), (27, 42), (22.6, 46), (18, 42)], "fair", .02, seam=False)
    b = head(f, (22.8, 20.6), "fair", (9.2, 10.6), nose=.7, ear=False, chin=-.4)
    f.poly([(22, 8), (15, 11), (11.6, 20), (12, 32), (9.6, 42), (15, 44), (17, 35), (13.8, 26), (16.6, 16.6), (24, 11.6)], "auburn", .08)
    f.poly([(23, 8), (30, 10), (34, 17), (34.4, 28), (37, 38), (33.6, 41), (32, 32), (32.4, 22), (29.6, 15), (23.6, 11.6)], "auburn", .02)
    pelt(f, (13.6, 18), (13, 40), 3, 3, "auburn", 24, 4, 95, 5)
    f.cap((14, 11.8), (31, 11.4), .8, .8, "gold", .1, seam=False); f.px(24, 11, (184, 38, 34)); f.px(25, 11, (229, 83, 58))
    eyes(f, b, (70, 116, 104), lid=(50, 22, 24), brow=(110, 48, 26), sad=2, bag=(226, 181, 146))
    dots(f, b, [(-2, 9, (150, 50, 50)), (-1, 9, (150, 50, 50)), (0, 9, (110, 34, 38)), (1, 9, (150, 50, 50)), (2, 9, (150, 50, 50)), (-1, 10, (196, 90, 82)), (0, 10, (196, 90, 82)), (1, 10, (196, 90, 82)), (-6, 5, (232, 172, 146)), (-5, 5, (232, 172, 146))])
    return f


def port_guy():
    f = Fig(48, 48, 77)
    shoulders(f, "red", -.14, 1.0, 41)
    for x0, sg, sd in ((31, 1, -.2), (15, -1, .08)):
        f.chain([(x0, 12), (x0 + sg * 3, 7), (x0 + sg * 2.6, -2)], [2, 1.7, 1.4], "bone", shade=sd)
        f.cap((x0 + sg * 2.8, 6.4), (x0 + sg * 8.6, 1), 1.4, .8, "bone", sd, seam=False)
    f.cap((22, 32), (22, 42), 6.6, 7, "leather", -.24)
    b = head(f, (22.8, 21), "tanned", (10.2, 10.6), nose=1.5, ear=False)
    f.poly([(13, 24), (17, 27.6), (22, 27), (29, 26.6), (33, 24.4), (33, 31), (29, 38), (25, 41), (20, 37.6), (14.4, 32)], "russet", .06, bulge=.6)
    pelt(f, (22, 29), (24, 38), 8, 5, "russet", 40, 4, 100, 4)
    f.cap((20.6, 28), (31, 27), 1.7, 1.2, "russet", .2, seam=False)
    f.line((23, 30), (29, 29.6), (42, 14, 16))
    f.poly([(9.4, 18), (11, 9), (17, 4.6), (25, 3.8), (32, 7.6), (35, 15), (35, 18), (22, 16.4)], "steel", -.08, bulge=.8)
    f.poly([(9.4, 16), (15, 16), (15.6, 27), (12, 32), (8.6, 28)], "steel", -.14)
    f.cap((9.6, 16.6), (35, 16.6), 1.5, 1.4, "gold", .06)
    f.poly([(26.4, 16), (29, 16), (29.6, 24), (27.6, 25)], "steel", .06)
    eyes(f, b, (150, 160, 170), brow=None, bag=(92, 46, 34), narrow=True)
    f.line((18, 24), (15, 29), (223, 174, 130))
    f.ell((8, 43), (12, 7.4), -10, "wolf", .04, fur=1.4); f.ell((39, 44), (10, 6.6), 10, "wolf", 0, fur=1.4)
    ruff(f, [(2, 42), (10, 44), (19, 46)], (120, 70), 8, 3, "wolf", .08, 3, 6); ruff(f, [(32, 45), (44, 43)], (110, 60), 8, 3, "wolf", .04, 5, 4)
    pelt(f, (2, 42), (18, 44), 6, 6, "wolf", 30, 5, 100, 3)
    return f


def port_abbot():
    f = Fig(48, 48, 78)
    f.poly([(4, 48), (6, 34), (12, 26), (32, 27), (39, 35), (43, 48)], "habit", -.06)
    f.cap((22, 31), (22, 42), 4.6, 5, "pallor", -.26)
    b = head(f, (22.8, 18.6), "pallor", (9.8, 11), nose=1.6, chin=2.6, sh=.0)
    # shaven crown over a grey ring, hollow cheeks
    f.poly([(12.6, 12), (15, 13), (15, 21), (12.6, 24), (11, 18)], "ash", .02)
    f.cap((13, 11), (31.6, 9.8), 1.5, 1.1, "ash", .1, seam=False)
    f.poly([(15.4, 24), (19.4, 25.4), (20.6, 31), (17.4, 28.6)], "pallor", -.3, seam=False, rim=False)
    f.poly([(30, 25), (32, 24), (31, 28.6), (29.6, 30)], "pallor", -.28, seam=False, rim=False)
    eyes(f, b, (214, 60, 40), white=(226, 206, 170), brow=(58, 53, 61), ang=2, bag=(87, 66, 63), narrow=True)
    K = (87, 66, 63)
    dots(f, b, [(-4, 10, K), (-3, 10, (60, 26, 28)), (-2, 10, (60, 26, 28)), (-1, 10, (60, 26, 28)), (0, 10, (60, 26, 28)), (1, 10, (60, 26, 28)), (2, 10, (60, 26, 28)), (3, 9, (60, 26, 28)), (-5, 9, K), (-1, 12, K), (0, 12, K), (0, -4, K), (1, -5, K), (-4, -8, (196, 167, 139)), (-1, -8, (196, 167, 139)), (2, -8, (196, 167, 139))])
    f.poly([(9, 36), (16, 35), (22, 42), (29, 35), (36, 36), (34, 44), (22, 49), (10, 44)], "pale", -.04)
    f.poly([(4, 40), (10, 35.4), (18, 44), (22, 50), (2, 50)], "habit", .1); f.poly([(42, 40), (35, 35.4), (27, 44), (22, 50), (46, 50)], "habit", .06)
    f.line((22, 41), (22, 47), (219, 160, 58)); f.line((20, 43), (24, 43), (219, 160, 58)); f.px(22, 43, HOT)
    return f


def portraits_all():
    for n in ("rafe", "wolf", "merrin", "godric", "tam", "ysolde", "guy", "abbot"):
        save_sprite(f"port_{n}", [frame(globals()[f"port_{n}"]())], (0, 0))


# ---------------------------------------------------------------- pickups
def stamp(f, x, y, rows, key):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in key:
                f.px(x + i, y + j, key[ch])


class Small(Fig):
    """Canvas that scales everything about its centre, to fit a pickup into its 16 pixels."""
    k = .8

    def at(self, p):
        return self.w / 2 + (p[0] - self.w / 2) * self.k, self.h / 2 + (p[1] - self.h / 2) * self.k

    def cap(self, p0, p1, r0, r1=None, *a, **q):
        return super().cap(self.at(p0), self.at(p1), max(.6, r0 * self.k), max(.6, (r0 if r1 is None else r1) * self.k), *a, **q)

    def ell(self, c, r, *a, **q):
        return super().ell(self.at(c), (r[0] * self.k, r[1] * self.k), *a, **q)

    def poly(self, pts, *a, **q):
        return super().poly([self.at(p) for p in pts], *a, **q)

    def px(self, x, y, col):
        x, y = self.at((x, y))
        return super().px(x, y, col)


def item(k=1.0, n=22):
    f = Small(n, n, 1)
    f.k = k
    return f


def heart(f, c, s, ramp="red", sh=.06):
    pts = []
    for i in range(28):
        t = i / 28 * TAU
        pts.append((c[0] + 6.9 * s * S(t) ** 3, c[1] - s * (5.6 * C(t) - 2.2 * C(2 * t) - .9 * C(3 * t) - .4 * C(4 * t))))
    f.poly(pts, ramp, sh, bulge=.85)


SIGIL = dict(
    wolf=["..#.....#.", "..##...##.", "..#######.", ".#########", "##.####.##", "##########", ".########.", "..##..##..", "...####...", "....##...."],
    brand=["....#.....", "....##....", "...###.#..", ".#.######.", ".########.", "####oo###.", "###oooo##.", ".##oooo##.", "..##oo##..", "...####..."],
    pounce=["..........", "......#...", "......##..", "#.#######.", "..########", "#.########", "..#######.", "......##..", "......#...", ".........."],
    claw=["..#..#..#.", "..#..#..#.", ".##.##.##.", ".#..#..#..", ".#..#..#..", ".#..#..#..", "##.##.##..", "#..#..#...", "#..#..#...", "#..#..#..."],
    leap=["....##....", "...####...", "..######..", ".########.", "....##....", "....##....", "#...##...#", "##......##", ".########.", "..######.."],
    howl=["......#...", "...#...#..", "##..#...#.", "###..#..#.", "####.#..#.", "####.#..#.", "###..#..#.", "##..#...#.", "...#...#..", "......#..."],
)


def sigil(name, glow, ink=((143, 127, 110), (239, 231, 203)), core=((168, 44, 12), (255, 171, 60))):
    """Moon-silver disc with a carved sign: every new skin or trick looks like one of a set."""
    f = item()
    c = (11, 11)
    f.ell(c, (7.2, 7.2), 0, "steel", -.04 + .12 * glow)
    f.ell(c, (6.2, 6.2), 0, "ink", -.16 + .12 * glow, seam=False, rim=False)
    stamp(f, 6, 6, SIGIL[name], {"#": ink[1] if glow else (214, 200, 172), "o": core[glow]})
    for a in (45, 135, 225, 315):
        f.px(10.5 + 6.4 * C(math.radians(a)), 10.5 + 6.4 * S(math.radians(a)), (251, 223, 134) if glow else (163, 102, 28))
    return f.render()


def pickups_all():
    A = (11, 11)
    f = item()
    heart(f, (11, 10.4), .98)
    f.px(7, 7, (255, 214, 190)); f.px(8, 6, (255, 214, 190)); f.px(7, 8, (255, 160, 130))
    save_sprite("item_heart", [f.render()], A)
    fr = []
    for i, w in enumerate((6.2, 4.4, 1.5, 4.4)):
        f = item()
        f.ell((11, 11), (w, 6.4), 0, "gold", .02 if i < 3 else -.1)
        if w > 3:
            f.ell((11, 11), (w * .7, 4.7), 0, "gold", -.12, seam=False, rim=False)
            f.line((11 - .5, 8), (11 - .5, 13), (251, 223, 134)); f.line((11 - w * .36, 10), (11 + w * .28, 10), (251, 223, 134))
        f.px(11 - w * .5, 6.8, WHITE)
        fr.append(f.render())
    save_sprite("item_coin", fr, A, 6)
    f = item(0.86)
    f.ell((11, 13.4), (5.4, 5.2), 0, "blue", .02)
    f.ell((11, 14.4), (4.4, 3.9), 0, "red", .1, seam=False, rim=False)
    f.cap((11, 5.4), (11, 9), 1.9, 2.1, "blue", .12, seam=False)
    f.cap((9.4, 6), (12.6, 6), .7, .7, "steel", .1)
    f.cap((11, 2.8), (11, 4.4), 1.6, 1.5, "leather", .16)
    f.line((8, 11), (8, 13), (242, 246, 244)); f.px(9, 10, (242, 246, 244)); f.px(13, 16, (229, 83, 58))
    save_sprite("item_vial", [f.render()], A)
    fr = []
    for i in (0, 1):
        f = item()
        heart(f, (11, 10.2), 1.12 + .1 * i, "gold", -.02)
        heart(f, (11, 10.2), .78 + .08 * i, "red", .08 + .1 * i)
        f.px(8, 7, WHITE); f.px(9, 7, (255, 190, 160))
        if i:
            for x, y in ((2, 2), (19, 2), (11, 1)):
                f.px(x, y, (251, 223, 134))
        fr.append(f.render())
    save_sprite("item_heartmax", fr, A, 16)
    fr = []
    for i in (0, 1):
        f = item(0.84)
        f.poly([(12.4, 2), (16.8, 8.4), (14, 18.4), (9.4, 19.6), (5.6, 12.6)], "steel", .02 + .1 * i, bulge=.3)
        f.poly([(12.4, 2), (12, 10.6), (9.4, 19.6), (5.6, 12.6)], "blue", .14 + .1 * i, seam=False, bulge=.3)
        f.line((12, 3), (12, 10), WHITE); f.line((12, 10), (10, 18), (195, 207, 216))
        for x, y in (((17, 5), (4, 8)) if i else ((17, 13), (5, 16))):
            f.dots += [(x, y, WHITE)] + [(x + a, y + b, (122, 154, 204)) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))]
        fr.append(f.render())
    save_sprite("item_moonshard", fr, A, 14)
    f = item(0.86)
    P = axis((8, 14.4), -45)
    f.cap(P(-5.6), P(4), 1.3, 1.2, "wood", .28)
    f.cap(P(3.4), P(4.6), 1.6, 1.6, "gold", 0)
    f.poly([P(4.6, -2), P(11, -2.6), P(14, 1.8), P(12.6, 4.4), P(10.4, 2), P(4.6, 1.8)], "steel", .16, bulge=.3)
    f.line(P(5.6, -1.8), P(11, -2.2), WHITE)
    save_sprite("item_billhook", [f.render()], A)
    for n in ("wolf", "brand", "pounce", "claw", "leap", "howl"):
        save_sprite(f"item_{n}", [sigil(n, 0), sigil(n, 1)], A, 16)
    fr = []
    for i in (0, 1):
        f = item(0.86)
        P = axis((11, 11), -24)
        f.poly([P(-5.6, -3.8), P(5.6, -3.8), P(5.6, 3.8), P(-5.6, 3.8)], "bone", .06, bulge=.4)
        for q in (-1.6, .2, 2):
            f.line(P(-3.4, q), P(-.6 + q * .3, q), (143, 127, 110))
        for x in (-6, 6):
            f.cap(P(x, -4), P(x, 4), 1.7, 1.7, "bone", .02)
            f.px(*P(x, -5), (90, 77, 74))
        f.cap(P(2.4, -4), P(2.4, 4), .8, .8, "red", -.1, seam=False, rim=False)
        f.ell(P(2.4, .4), (2.5, 2.5), 0, "red", .08)
        f.px(*P(1.8, -.6), (255, 200, 170) if i else (229, 83, 58))
        if i:
            f.px(18, 3, WHITE); f.px(17, 3, (251, 223, 134)); f.px(19, 3, (251, 223, 134)); f.px(18, 2, (251, 223, 134)); f.px(18, 4, (251, 223, 134))
        fr.append(f.render())
    save_sprite("item_confession", fr, A, 18)
    fr = []
    for i in (0, 1):
        f = item(0.88)
        f.poly([(4, 18.4), (18, 18.4), (16.6, 15.6), (5.4, 15.6)], "gold", -.08)
        f.poly([(6, 16), (16, 16), (16, 9), (11, 4.6), (6, 9)], "gold", .06)
        f.ell((11, 11.6), (3.2, 3.6), 0, "blue", -.1 + .16 * i, rim=False)
        f.cap((11, 9.8), (11, 13.8), .8, .9, "bone", .16, seam=False, rim=False)
        f.dots += [(10, y, (251, 223, 134)) for y in (2, 3, 4, 5)] + [(x, 3, (219, 160, 58)) for x in (9, 11)]
        for x in (5.5, 11, 16):
            f.px(x, 17, (184, 38, 34) if i else (127, 19, 26))
        if i:
            f.px(9, 9, WHITE); f.px(17, 6, WHITE)
        fr.append(f.render())
    save_sprite("item_relic", fr, A, 16)
    f = item()
    f.cap((10.5, 9), (10.5, 17.4), .9, .9, "steel", .02)
    f.cap((10.5, 17), (14.4, 17), .6, .6, "steel", .1); f.cap((10.5, 13.6), (13.4, 13.6), .6, .6, "steel", .1)
    f.ell((10.5, 6.6), (3.9, 3.7), 0, "steel", .02)
    f.a[5:8, 9:12] = False
    f.cap((8.8, 11), (12.2, 11), .8, .8, "gold", .1)
    save_sprite("item_key", [f.render()], A)


def firebrand_all():
    fr = []
    for i in range(4):
        f = Fig(32, 32, 3)
        P = axis((16, 16), i * 90 - 35)
        t = P(5.4)
        back = math.radians(i * 90 - 35 - 105)  # flame drags behind the spin
        d, n = (C(back), S(back)), (-S(back), C(back))
        Q = lambda a, b: (t[0] + d[0] * a + n[0] * b, t[1] + d[1] * a + n[1] * b)
        f.cap(P(-7), P(5), 1.2, 1.5, "wood", .24)
        f.cap(P(3), P(6), 1.9, 2, "leather", -.1)
        for q, fl in ((1, 1), (.74, 2), (.48, 3), (.26, 4)):
            w = (1, -1)[i % 2] * 1.2
            f.poly([Q(-3.6 * q, 0), Q(-2 * q, -3.8 * q), Q(3 * q, -4 * q), Q(7 * q, -4.6 * q + w), Q(6 * q, -1.4 * q), Q(11.4 * q, w), Q(6 * q, 1.8 * q), Q(7.6 * q, 4.4 * q + w), Q(2 * q, 4 * q), Q(-2.4 * q, 3 * q)], "ember", flat=fl, rim=False, seam=False)
        f.px(*Q(13, 2), (255, 171, 60)); f.px(*Q(11, -4), (232, 100, 26))
        fr.append(f.render())
    save_sprite("firebrand", fr, (16, 16), 4)


def folk_all():
    village_all(); portraits_all(); pickups_all(); firebrand_all()


if __name__ == "__main__":
    folk_all()
