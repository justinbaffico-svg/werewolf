"""Scenery for WEREWOLF: tilesets, parallax backgrounds, props and the moon.

Run from the repo root:  python3 art/scenery.py [tiles] [bg] [props] [moon]   (no argument = everything)

Everything is procedural pixel art: masks are cut analytically, tones are quantised to short
hand-picked ramps with ordered dither, and small ornaments are typed in as pixel stamps.
"""
import math, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import OUT, OUTLINE, RAMP, Fig, hx, save_sprite

TAU = math.tau
B4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5
B8 = (np.block([[4 * (B4 + .5) * 16 - 2, 4 * (B4 + .5) * 16], [4 * (B4 + .5) * 16 + 1, 4 * (B4 + .5) * 16 - 1]]) + .5) / 64 - .5


def arr(a):
    return Image.fromarray(a).copy()  # copy: writable pixels


def bayer(h, w, m=B4):
    n = len(m)
    return np.tile(m, (h // n + 1, w // n + 1))[:h, :w]


def quant(tone, ramp, dither=0.0):
    """Float tone (in ramp steps) -> colours, ordered dither between steps."""
    r = np.array(ramp, np.uint8)
    i = np.floor(tone + .5 + bayer(*tone.shape) * dither)
    return r[np.clip(i, 0, len(r) - 1).astype(int)]


def pnoise(h, w, scale, seed, stretch=1.0):
    """Noise 0..1 that wraps on both axes. scale = feature size in px, stretch > 1 = horizontal streaks."""
    g = np.random.default_rng(seed).normal(size=(h, w))
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
    k = np.exp(-((fx * scale * stretch) ** 2 + (fy * scale) ** 2) * 6)
    n = np.fft.ifft2(np.fft.fft2(g) * k).real
    n = (n - n.mean()) / (n.std() + 1e-9)
    return np.clip(n * .22 + .5, 0, 1)


def fractal(h, w, scale, seed, stretch=1.0, octs=4):
    s = sum(pnoise(h, w, scale / 2 ** i, seed + i * 17, stretch) * .55 ** i for i in range(octs))
    s = (s - s.mean()) / s.std()
    return np.clip(s * .22 + .5, 0, 1)


# ---------------------------------------------------------------- pixel stamps
def _pal(ramp):
    p = {".": None, "#": OUTLINE}
    for i, c in enumerate(ramp):
        p[str(i)] = tuple(c)
    for ch, name in (("abcde", "bone"), ("fghij", "ember"), ("qrstu", "red"), ("vwxyz", "green"), ("ABCDE", "gold"),
                     ("FGHIJK", "steel"), ("LMNOP", "wood"), ("QRSTU", "leather"), ("VWXYZ", "blue")):
        for c, col in zip(ch, RAMP[name]):
            p[c] = col
    return p


def stamp(img, x, y, rows, ramp, flip=False):
    """Draw typed pixel art. digits = biome ramp, letters = shared ramps (see _pal)."""
    pal, px = _pal(ramp), img.load()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row[::-1] if flip else row):
            c = pal[ch]
            if c and 0 <= x + i < img.width and 0 <= y + j < img.height:
                px[x + i, y + j] = (*c, 255)


# ---------------------------------------------------------------- tiles
# 8 tones, dark -> light. The first three are the quiet interior.
BODY = [
    hx("0a0a12", "12111b", "1b1823", "28212d", "3a2e38", "524046", "725a56", "96806f"),
    hx("0b0b14", "13131f", "1c1c2a", "2a2a3a", "403e4c", "5c5862", "817a78", "b0a591"),
    hx("07090f", "0e1018", "171720", "241f29", "382c32", "523f3b", "73594a", "9b815f"),
    hx("060b10", "0c1319", "131d22", "1d2a2b", "2e3d39", "46574a", "69795d", "9caa7e"),
    hx("080a0c", "0f1315", "181e1f", "252e2c", "39433c", "566050", "80876e", "b6b897"),
    hx("0c0c16", "161724", "212334", "33364a", "4e5268", "747a8c", "a3a9b2", "dcdcd2"),
]
TOP = [
    hx("0f1f22", "18332f", "29503f", "457650", "7aa468", "c0d793"),   # moss turf
    hx("2a1a1a", "4d2f1f", "7a4e28", "a87838", "d3a653", "f3d98c"),   # straw
    hx("0e1c26", "173338", "26504c", "417562", "78a57c", "c3d8a0"),   # blue wood moss
    hx("171a1c", "2a2d29", "464639", "6b684f", "989470", "d3cea0"),   # wet planks
    hx("171d1c", "2a3430", "46534a", "6c7a68", "9ca78a", "dfe0bb"),   # worn flags
    hx("23263a", "3b4056", "5d6379", "8a90a0", "bdc1c6", "f4f0e0"),   # pale ledge
]
WALL = [
    hx("0a0c17", "0e111e", "131827", "1a2032", "232a3e", "2e364b"),
    hx("0f0c18", "15111f", "1c1728", "261f33", "32293f", "40354c"),
    hx("060b16", "0a111e", "0f1928", "152334", "1d2f41", "283d4e"),
    hx("081216", "0c191d", "112225", "182c2e", "213a39", "2e4a46"),
    hx("0a0f11", "101819", "172222", "202e2c", "2b3c38", "3a4f47"),
    hx("100e1c", "161427", "1e1c33", "292641", "363350", "464362"),
]
YY, XX = np.mgrid[0:16, 0:16]

SKULL8 = ["..5776..", ".788887.", "78888887", "71188117", "61187116", ".678876.", "..5757..", "..4545.."]


def voro(pts, metric=1.0):
    """Periodic 16x16 cells -> (label, distance to cell border)."""
    d = []
    for i, (px, py) in enumerate(pts):
        dx = (XX + .5 - px + 8) % 16 - 8
        dy = ((YY + .5 - py + 8) % 16 - 8) * metric
        d.append(np.hypot(dx, dy))
    d = np.array(d)
    o = np.sort(d, 0)
    return d.argmin(0), o[1] - o[0]


def bevel(lab, gap, tones):
    """Relief for blocks: lit upper lip, shaded lower lip, dark joints."""
    r = np.array(tones)[lab].astype(float)
    up, dn, lf = np.roll(gap, 1, 0), np.roll(gap, -1, 0), np.roll(gap, 1, 1)
    r = np.where(up, r + 1.1, r)
    r = np.where(lf & ~up, r + .45, r)
    r = np.where(dn, r - .8, r)
    return np.where(gap, -2.2, r)


def bricks(bw, bh, off, seed, var):
    row = YY // bh
    x = (XX + (row % 2) * off) % 16
    lab = row * (16 // bw) + x // bw
    gap = (YY % bh == bh - 1) | (x % bw == bw - 1)
    n = lab.max() + 1
    base = np.random.default_rng(seed).uniform(-.5, .5, n)
    edge = np.unique(np.concatenate([lab[:, 0], lab[:, 15], lab[0], lab[15]]))
    alt = np.random.default_rng(seed + 99 + var).uniform(-.7, .7, n)
    alt[edge] = base[edge]
    return bevel(lab, gap, alt), lab, gap


def put(rel, x, y, rows, k=.55):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != ".":
                rel[(y + j) % 16, (x + i) % 16] = (int(ch) - 5) * k


def relief(b, var, wall=False):
    """Surface relief -2..2 for one 16x16 tile. Border pixels agree between variants."""
    g = np.random.default_rng(b * 100 + 7)
    v = np.random.default_rng(b * 100 + 50 + var * 7 + wall * 3000)
    win = np.minimum(np.minimum(XX, 15 - XX), np.minimum(YY, 15 - YY)) / 4.0
    win = np.clip(win, 0, 1)
    soil = pnoise(16, 16, 5, b + 3) * (1 - win) + pnoise(16, 16, 5, b * 9 + var * 31 + 4 + wall * 77) * win
    soil = (soil - .5) * 3.2
    if b == 0 and not wall:  # earth with flints
        for _ in range(3):
            x, y = v.integers(3, 11), v.integers(4, 12)
            put(soil, x, y, [[".77.", "6665", ".44."], ["77.", "655"], ["7.", "54"]][v.integers(0, 3)])
        return soil
    if b == 0:  # drystone barrow wall
        lab, d = voro([(2, 3), (9, 2), (14, 6), (5, 8), (11, 10), (1, 12), (7, 14), (14, 14)], 1.5)
        return bevel(lab, d < 1.1, g.uniform(-.6, .6, 8)) + soil * .2
    if b == 1 and not wall:  # cobbles in mud
        lab, d = voro([(3, 2), (9, 3), (14, 2.5), (1, 7.5), (6.5, 8), (12, 8.5), (3.5, 13), (9.5, 13), (15, 13.2)], 1.15)
        t = g.uniform(-.6, .6, 9)
        t[4] = v.uniform(-1, .8)
        return bevel(lab, d < 1.2, t)
    if b == 1:  # wattle and daub between timbers
        r = soil * .5 + .6
        r = np.where(YY % 16 >= 13, -1.2, r)
        r = np.where(YY % 16 == 13, .3, r)
        if var % 2:
            q = (XX - YY * 1.23) % 16
            r = np.where((q < 3) & (YY < 13), -1.3, r)
            r = np.where((q < 1) & (YY < 13), -.2, r)
        return r
    if b == 2:  # loam laced with roots
        r = soil * .8
        for k, (y0, a, ph, w) in enumerate([(5, 2.2, 0, 1.5), (12, 2.6, 2.4, 1.2)] if not wall else [(3, 3, 1, 2.2), (11, 3.4, 4, 2.6)]):
            if not wall and var % 2 == k and var < 8:
                a = a + .6
            c = y0 + a * np.sin((XX + .5) / 16 * TAU + ph)
            q = (YY + .5 - c + 8) % 16 - 8
            r = np.where(np.abs(q) <= w + 1, -1.4, r)
            r = np.where(np.abs(q) <= w, 1.0 - (q + w) / w * .9, r)
        return r
    if b == 3 and not wall:  # wet peat strata
        r = pnoise(16, 16, 3.2, 21, 3.5) * (1 - win) + pnoise(16, 16, 3.2, 40 + var, 3.5) * win
        r = (r - .5) * 4
        x, y = v.integers(3, 11), v.integers(4, 12)
        put(r, x, y, [["8.", "6."], ["77", ".5"], ["886"]][v.integers(0, 3)])
        return r
    if b == 3:  # upright rotten boards
        r = np.where(XX % 8 == 7, -2.2, (pnoise(16, 16, 2.2, 5, .25) - .5) * 3)
        r = np.where(XX % 8 == 0, .9, r)
        if var % 2:
            r[5:7, 2:4] = -1.6
        return r
    if b == 4:  # brick with ossuary rows
        r, _, _ = bricks(8, 4, 4, 5 + wall, var)
        if not wall and var % 4 == 1:
            r[8:16] = -1.8
            put(r, 0, 8, SKULL8)
            put(r, 8, 8, SKULL8)
        elif var % 4 == 2:
            r[7:15, 4:12] = -1.8
            put(r, 4, 7, SKULL8)
        elif wall and var % 4 == 1:
            r[4:7, 4:11] = -1.7  # a few bricks gone
            r[7, 4:11] = .8
        return r
    r, _, _ = bricks(16, 8, 8, 3 + wall, var)  # ashlar
    return r + soil * .22


def profile(b, var, side):
    """How far the edge is eaten away, px, periodic."""
    amp = [1.6, 1.0, 2.2, 1.6, 1.0, .9][b] * (1 if side else .6)
    n = lambda s: pnoise(1, 16, 3.2, s)[0]
    w = np.clip(np.minimum(np.arange(16), 15 - np.arange(16)) / 3, 0, 1)
    p = n(b * 40 + side) * (1 - w) + n(b * 40 + side + 11 * (var + 1)) * w
    return np.round(np.clip((p - .32) * 2, 0, 1) * amp)


def depth(b, m, var):
    """Distance into solid from the nearest open side, and how much that side faces the sky (1 top .. 0 bottom)."""
    far = 99.0
    dn = np.where(m & 1, far, YY - profile(b, var, 0)[None, :])
    de = np.where(m & 2, far, 15 - XX - profile(b, var, 1)[:, None])
    ds = np.where(m & 4, far, 15 - YY - profile(b, var, 2)[None, :])
    dw = np.where(m & 8, far, XX - profile(b, var, 3)[:, None])
    dv, dh = np.minimum(dn, ds), np.minimum(de, dw)
    r = [4, 4, 5, 4, 2, 2][b]
    d = np.minimum(dv, dh)
    c = (dv < r) & (dh < r)
    d = np.where(c, r - np.hypot(r - dv, r - dh), d)
    face = np.where(dn <= np.minimum(dh, ds), 1.0, np.where(ds < dh, .0, .5))
    return d, face


def solid(b, m, var, wall=False):
    d, face = depth(b, m, var)
    r = relief(b, var, wall)
    if wall:
        t = 2.0 + r * .55 + np.where(d < 2, .9, 0) * (.4 + face * .6)
        rgb = quant(t, WALL[b], .35)
        a = d >= 0
        out = np.dstack([rgb, np.where(a, 255, 0).astype(np.uint8)])
        return arr(out)
    k = np.clip(1 - d / 11, 0, 1)
    t = 1.25 + k ** 1.3 * (1.6 + face * 1.7) + r * (.34 + .75 * k)
    t = np.where((d < 1) & (face < .9), t - 1.2, t)
    rgb = quant(t, BODY[b], .3)
    im = arr(np.dstack([rgb, np.where(d >= 0, 255, 0).astype(np.uint8)]))
    if not m & 1:
        crown(im, b, m, var)
    if not m & 4:
        hem(im, b, m, var)
    if b >= 4:  # chipped masonry shows mortar shadow, never the sky behind an indoor wall
        a = np.array(im)
        a[a[..., 3] == 0] = (*BODY[b][0], 255)
        im = arr(a)
    return im


def crown(im, b, m, var):
    """The walkable top edge: the brightest thing in the tile."""
    px, T, B = im.load(), TOP[b], BODY[b]
    rng = np.random.default_rng(b * 10 + var)
    L, R = not m & 8, not m & 2
    dot = lambda x, y, c: px.__setitem__((x % 16, y), (*c, 255)) if 0 <= y < 16 else None
    clear = lambda x, y: px.__setitem__((x, y), (0, 0, 0, 0))
    inset = lambda x: (2 - x if L and x < 2 else 0) + (x - 13 if R and x > 13 else 0)
    if b in (0, 2):  # turf with drips and blades
        th = [5, 6, 4, 4, 5, 7, 5, 4, 3, 4, 6, 7, 5, 4, 4, 5] if var == 0 else [5, 4, 4, 6, 7, 6, 4, 3, 4, 5, 5, 4, 6, 8, 5, 5]
        up = [1, 0, 1, 1, 0, 1, 2, 1, 0, 1, 1, 0, 1, 0, 1, 1] if var == 0 else [1, 1, 0, 1, 1, 0, 1, 1, 2, 0, 1, 0, 0, 1, 0, 1]
        if b == 2:
            th = [max(2, t - 2) for t in th[5:] + th[:5]]
            th[0] = th[15] = 3
        for x in range(16):
            i = inset(x)
            top = up[x] + i
            bot = th[x] + i + (2 if i else 0)
            for y in range(0, top):
                clear(x, y)
            for y in range(top, bot + 1):
                f = (y - top) / max(1, bot - top)
                t = 5 - f * 4.2 + (.5 if (x + y) % 3 == 0 else -.3)
                if y == top:
                    t = 5 if up[x] < 2 else 4
                dot(x, y, T[int(max(0, min(5, round(t))))])
            dot(x, bot + 1, B[0])
        if b == 2:  # fallen leaves, a surfacing root
            for _ in range(2):
                x, y = rng.integers(2, 13), rng.integers(1, 4)
                dot(x, y, RAMP["gold"][2]); dot(x + 1, y, RAMP["gold"][3 if var else 1])
            if var:
                for x in range(4, 13):
                    y = int(round(4 - 3.2 * math.sin((x - 4) / 8 * math.pi)))
                    dot(x, y, B[7]); dot(x, y + 1, B[5]); dot(x, y + 2, B[3])
                    for q in range(0, y):
                        clear(x, q)
    elif b == 1:  # domed cobbles, strewn straw
        cuts = [0, 5, 11, 16] if var == 0 else [0, 6, 10, 16]
        for x in range(16):
            for y in range(7):
                clear(x, y)
        for c0, c1 in zip(cuts, cuts[1:]):
            tone = rng.uniform(-.3, .3)
            for x in range(c0, c1):
                e = min(x - c0, c1 - 1 - x)
                i = inset(x)
                top = (1 if e == 0 else 0) + i
                for y in range(top, 7):
                    t = 7 - (y - top) * .75 + tone - (1.6 if x == c1 - 1 else 0) + (.4 if e and x < c0 + 3 else 0)
                    if y == 6 or (y == 5 and e == 0):
                        t = .6
                    if y == top:
                        t = max(t, 6.6) if e else 5
                    dot(x, y, B[int(max(0, min(7, round(t))))])
        for x0, y0, n, s in ([(2, 1, 6, .2), (8, 3, 5, -.5), (12, 2, 5, .7)] if var == 0 else [(1, 4, 5, -.6), (5, 1, 7, .35), (10, 1, 4, 1), (13, 3, 3, .4)]):
            for i in range(n):
                y = int(round(y0 + i * s))
                if inset((x0 + i) % 16) == 0:
                    dot(x0 + i, max(0, y), T[4 if i < n - 2 else 3] if i else T[5])
    elif b == 3:  # boardwalk over peat
        brk = {6, 7, 8} if var else set()
        for x in range(16):
            i = min(1, inset(x))
            seam = x == 15 or (var == 0 and x == 8)
            if x in brk:
                for y in range(0, 2):
                    clear(x, y)
                dot(x, 2, T[2]); dot(x, 3, B[3])
                continue
            for y in range(0, 6):
                t = [5, 4, 3, 2.4, 1, 0][y] - (1.8 if seam and y < 5 else 0) + (-.8 if (x * 7 + y * 5) % 11 == 0 else 0)
                if y in (1, 2) and x in (2, 13):
                    t = 0
                if i and y == 0:
                    clear(x, y); continue
                dot(x, y, T[int(max(0, round(t)))] if y < 5 else B[0])
        for x, n in ((3, 3), (4, 5), (11, 4), (12, 2)) if var == 0 else ((2, 4), (10, 5), (11, 2)):
            for y in range(5, 5 + n):  # weed hanging through the boards
                dot(x, y, RAMP["green"][3 if y < 7 else 2])
    else:  # flagstones / gothic ledge
        prof = [5, 4, 3, 1, 2, 0] if b == 4 else [5, 4, 4, 0, 3, 2, 0]
        js = ((7, 15) if var == 0 else (15,)) if b == 4 else ((15,) if var == 0 else (9,))
        chips = {(3, 0), (4, 0), (12, 0)} if var == 0 else {(6, 0), (7, 0), (8, 0), (7, 1), (13, 0)}
        for x in range(16):
            i = (1 if inset(x) >= 1 else 0)
            for y, p in enumerate(prof):
                c = T[p]
                if x in js and y < 3:
                    c = T[max(0, p - 3)]
                elif (x - 1) % 16 in js and 0 < y < 3:
                    c = T[min(5, p + 1)]
                if (x, y) in chips or (i and y == 0 and x in (0, 15)):
                    clear(x, y); continue
                if (x, y - 1) in chips:
                    c = T[4]
                dot(x, y, c)
        if b == 4:  # lichen
            for x in ((2, 3, 10) if var == 0 else (4, 11, 12)):
                for y in range(2, 5 + x % 3):
                    dot(x, y, RAMP["green"][3 if y < 4 else 2])
        if b == 5:
            for x in range(1, 16, 4):  # little dentils under the roll
                dot(x, 6, T[2]); dot(x + 1, 6, T[2])


def hem(im, b, m, var):
    """Underside: roots, drips, broken joints."""
    px, B = im.load(), BODY[b]
    if b in (0, 2, 3):
        hang = [(3, 4), (4, 2), (9, 3), (12, 5)] if var == 0 else [(2, 2), (6, 5), (7, 3), (13, 4)]
        for x, n in hang:
            for y in range(16 - n, 16):
                px[x, y] = (*(B[5] if b != 3 else RAMP["green"][2 if y < 14 else 3]), 255)
    for x in range(16):
        ys = [y for y in range(16) if px[x, y][3]]
        if ys and ys[-1] > 11 and px[x, ys[-1]][:3] not in ((*B[5],),):
            px[x, ys[-1]] = (*B[1 if b < 4 else 4], 255)


def corner(b, k):
    """Inner corner: NE, SE, SW, NW diagonal open. The lit crust turns the corner."""
    cx, cy = [(16, 0), (16, 16), (0, 16), (0, 0)][k]
    d = np.hypot(XX + .5 - cx, YY + .5 - cy)
    up = k in (0, 3)
    q = np.clip(1 - d / 11, 0, 1)
    r = relief(b, 0)
    t = 1.25 + q ** 1.3 * (2.4 if up else 1.7) + r * (.34 + .75 * q)
    rgb = quant(t, BODY[b], .3)
    if up:
        crust = d < [5.6, 5.0, 4.4, 4.6, 4.4, 4.6][b]
        tt = np.clip(5.2 - d * .85, 0, 5)
        src = BODY[b][2:] if b == 1 else TOP[b]
        rgb[crust] = quant(tt, src, .4)[crust]
        rgb[(d >= [5.6, 5.0, 4.4, 4.6, 4.4, 4.6][b]) & (d < [6.6, 6, 5.4, 5.6, 5.4, 5.6][b])] = BODY[b][0]
    a = d + bayer(16, 16) * 3 < 9
    return arr(np.dstack([rgb, np.where(a, 255, 0).astype(np.uint8)]))


def interior(b, var):
    t = 1.25 + relief(b, var) * .34
    return arr(np.dstack([quant(t, BODY[b], .3), np.full((16, 16), 255, np.uint8)]))


def new16():
    return Image.new("RGBA", (16, 16))


DETAIL = {
    "skull": ["...3443...", "..344443..", ".34444443.", ".3##44##3.", ".3##34##2.", "..344#432.", "..3#3#32..", "..2323#..."],
    "root": ["..3.........", "..43........", "...443....3.", ".....4433443", "...33..3443.", "..3......3..", ".2.......32.", "..........2."],
    "fossil": ["...3333...", "..3....3..", ".3..33..3.", ".3.3..3.3.", ".3.3.33.3.", ".3..3..3..", "..33..33..", "....333..."],
    "brick": ["3333333.33333", "2222222.22222", "2222222.22222", ".............", "333.3333333..", "222.2222222..", "222.2222222.."],
}


def detail(b, kind):
    im = interior(b, 3)
    rows = DETAIL[kind]
    ramp = [BODY[b][i] for i in (0, 1, 3, 4, 5)]
    stamp(im, (16 - len(rows[0])) // 2, (16 - len(rows)) // 2, rows, ramp)
    return im


# ---- row 3: platforms, hazards, gates
def platform(b, k):
    """k: 0 left, 1 mid, 2 right, 3 single. Top 6 px read as solid, brackets hang below."""
    im = new16()
    px = im.load()
    T = TOP[b]
    lo, hi = (1 if k in (0, 3) else 0), (14 if k in (2, 3) else 15)
    W = [hx("150f15", "2b2028", "46343a", "685048", "927560", "c4a583"), hx("1d1115", "3a2220", "5d3829", "855536", "b27d4c", "e0b478"),
         hx("0f1016", "221d26", "3c3034", "5c493f", "85694f", "b9986e"), T, T, T][b]
    for x in range(lo, hi + 1):
        for y in range(6):
            t = [5, 4, 3, 2, 1, 0][y]
            if b < 4:  # boards
                if x % 8 == 7 and y < 5:
                    t = max(0, t - 2)
                if y in (2, 3) and (x * 5 + y * 3) % 7 == 0:
                    t -= 1
            else:  # stone ledge
                t = [5, 4, 3, 1, 2, 0][y]
                if x == 15 and y < 3 and k in (0, 1):
                    t -= 2
            px[x, y] = (*W[max(0, t)], 255)
    if k in (0, 3) and b != 2:
        px[lo, 0] = (0, 0, 0, 0)
    if k in (2, 3) and b != 2:
        px[hi, 0] = (0, 0, 0, 0)
    if b in (0, 2):  # moss creeping over the lip
        for x in range(lo, hi + 1):
            n = [2, 1, 1, 0, 0, 1, 2, 3, 2, 1, 0, 0, 1, 1, 2, 2][x]
            for y in range(n):
                px[x, y] = (*T[5 - y if y < 2 else 2], 255)
    if b == 1:
        for x, n in ((2, 3), (3, 2), (6, 2), (10, 3), (11, 2), (13, 3)):
            for y in range(5, 5 + n):
                px[x, y] = (*T[3 if y < 7 else 2], 255)
    if b == 3:
        for x, n in ((4, 5), (5, 3), (12, 4)):
            for y in range(5, 5 + n):
                px[x, y] = (*RAMP["green"][2 if y > 7 else 3], 255)
    if k in (0, 2, 3):  # bracket / corbel
        s = [(lo + 1, 1)] if k == 0 else [(hi - 1, -1)] if k == 2 else [(lo + 1, 1), (hi - 1, -1)]
        for x0, dx in s:
            for i in range(6):
                for w in range(max(1, (6 - i) if b >= 4 else 2)):
                    x = x0 + dx * (w if b >= 4 else (5 - i) // 1 + w)
                    if 0 <= x < 16:
                        px[x, 6 + i] = (*W[2 if w == 0 else 1], 255)
            if b < 4:
                for y in range(6, 12):
                    px[x0, y] = (*W[2], 255); px[x0 + dx, y] = (*W[1], 255)
    return im


SPIKES = [
    ["................", "................", "..u.......u.....", "..t....u..t.....", ".rt....t..tr..u.", ".r5...rt..5r..t.", ".45...r5..54.rt.",
     ".45..#45#.54.r5.", "#345#345##543#45", "#345#345##543#45", "#3452344#1543345", "#2342344212432345"[:16], "1234123421432234", "1223122311322123", "0112011200211012", "0001000100010001"],
]


def spikes(b, down=False):
    shaft = [hx("1a1218", "382730", "5a4444", "866b5e", "b6987c", "e2cba4"), RAMP["steel"], hx("171019", "33242c", "594038", "876248", "b98f63", "e6c792"),
             hx("111615", "272c26", "44493a", "6d6c4e", "a09a6c", "d6cf9c"), hx("2b2428", "4a3f3e", "7b6d60", "ab9b80", "d5c8a6", "f6efd4"), RAMP["steel"]][b]
    im = new16()
    stamp(im, 0, 0, SPIKES[0], shaft)
    px = im.load()
    for y in range(16):  # tips glow red so the danger reads at a glance
        for x in range(16):
            if px[x, y][3] and px[x, y][:3] == RAMP["red"][4]:
                px[x, y] = (255, 112, 84, 255)
    return im.transpose(Image.FLIP_TOP_BOTTOM) if down else im


THORN = ["..#4#......#4...", ".#34#.t#..#34#..", "4#23##23##23#.4.", ".4#23423423#.42.", "..3223443223432#", ".#2#12#232#223#.", "#t.#23#.#232#1#4",
         "4.#234#..#23##42", "3423#23##2333432", "#23#.#2332#23#21", ".#232#23#.#23#t.", "t##2332#...#23##", "4.#23#22#t#23243", "3423##1232#1#23#", "#23#.t#1232#.#2.", ".#2#...#2#4...#."]
CRACKW = ["1111111011111111", "1555554014555551", "1544443024444431", "1444430443044431", "1443004333300331", "1330443333330031", "1204433333333201",
          "0011111011110110", "1155540145555511", "1544430034444431", "1443330443304331", "1433304333330331", "1433033333333031", "1330333333333301", "1222022222222201", "0000000000000000"]
CRACKT = ["0111011101110111", "1443144314431443", "1433143314331433", "1433143004331433", "1433104314331433", "5555555455555555", "3332233303333333",
          "1433143310331433", "1433143314031433", "1433104310331433", "5555540555555545", "3333033333332333", "1433143304331433", "1433143314331433", "1422142214221422", "0011001100110011"]


def gate():
    im = new16()
    px = im.load()
    S = RAMP["steel"]
    for y in range(16):
        for c in (2, 7, 12):
            px[c, y] = (*S[3], 255); px[c + 1, y] = (*S[2], 255); px[c - 1, y] = (*OUTLINE, 255); px[c + 2, y] = (*S[0], 255)
    for y0 in (3, 11):
        for x in range(16):
            px[x, y0] = (*S[4], 255); px[x, y0 + 1] = (*S[2], 255); px[x, y0 + 2] = (*OUTLINE, 255)
        for c in (2, 7, 12):
            px[c, y0] = (*S[5], 255); px[c + 1, y0 + 1] = (*S[3], 255)
    return im


def ladder(b):
    im = new16()
    px = im.load()
    if b >= 4:  # chain
        rows = [".343.", "34.32", "3...2", "34.32", ".332.", "..3..", "..2..", "..3.."] * 2
        stamp(im, 5, 0, rows, RAMP["steel"])
    else:
        W = RAMP["leather"] if b != 3 else hx("141715", "2a2f28", "4b4d3b", "76735310"[:6], "a59d72")
        for y in range(16):
            for x0 in (2, 12):
                px[x0, y] = (*W[3], 255); px[x0 + 1, y] = (*W[1], 255)
        for y0 in (2, 7, 12):
            for x in range(1, 15):
                px[x, y0] = (*W[4], 255); px[x, y0 + 1] = (*W[2], 255); px[x, y0 + 2] = (*OUTLINE, 255) if x not in (2, 3, 12, 13) else px[x, y0 + 2]
    return im


WATER = [hx("0b1428", "142440", "24405f", "47708c", "a8cfd8"), hx("0c1226", "182240", "2a3f64", "4f6f94", "b2cbe0"), hx("08142a", "10274a", "1d4570", "3d7a9e", "9fd6e0"),
         hx("07181c", "0e2b30", "1b4a49", "3d8073", "b0dcb4"), hx("0a1714", "13291f", "254733", "4d7a50", "bcd69a"), hx("1a0a16", "331020", "5a1a28", "94343a", "f0a088")]


def water(b, top):
    n = pnoise(16, 16, 3, 90, 3)
    t = .6 + (n - .5) * 2.2
    W = WATER[b]
    a = np.full((16, 16), 255, np.uint8)
    if top:
        y0 = 3 + np.round(np.sin(XX[0] / 16 * TAU) * .8).astype(int)
        t = np.maximum(t, 2.2 - (YY - y0) * .28)
        t = np.where(YY == y0, 4, np.where(YY == y0 + 1, 2.6, t))
        t = np.where((YY == y0 + 3) & (XX % 16 > 3) & (XX < 9), 3.2, t)
        a[YY < y0] = 0
    return arr(np.dstack([quant(t, W, .5), a]))


LEVER = ["................", "................", "................", "..ts............", ".tsr............", "..rE............", "....D...........", ".....D..........", "......C.........",
         "......#D#.......", ".....##C###.....", "....#4HGH34#....", "...#4433333#....", "...#33222221#...", "..#4333222211#..", "..############.."]
POT = [[".....#####......", "....#QQRQQ#.....", "....#STTSR#.....", ".....#SSR#......", "....#TUTSR#.....", "...#TUTTSSR#....", "..#STTTTSSRR#...", "..#CDCDCDCBC#...",
        "..#STTSSSSRR#...", "..#SSSSSSRRQ#...", "...#SSSSRRQ#....", "....#RRRRQ#.....", ".....#####......"],
       ["......###.......", "....##bcb##.....", "...#bcddccb#....", "....#a###a#.....", "...#cddddcb#....", "..#cdeddccba#...", "..#cdddcccba#...", "..#cd#dd#cba#...", "..#cccddccba#...",
        "..#bcc##cbba#...", "...#bccbbba#....", "....#bbbaa#.....", ".....#####......"]]


def specials(b):
    out = [platform(b, k) for k in range(4)] + [spikes(b), spikes(b, True)]
    th = new16()
    stamp(th, 0, 0, THORN, hx("120d14", "2a1a22", "4b2c30", "75473c", "ad7a55"))
    ck = new16()
    stamp(ck, 0, 0, CRACKW, [BODY[b][0]] + [BODY[b][i] for i in (1, 3, 4, 5, 6)])
    for (x, y) in ((9, 5), (5, 11), (10, 12)):  # moonlit fissure marks it as different from masonry
        ck.putpixel((x, y), (*RAMP["blue"][4], 255))
    ct = new16()
    stamp(ct, 0, 0, CRACKT, hx("0c090d", "2a1a18", "4a2e22", "6e462e", "966640", "c89058"))
    lv0, lv1 = new16(), new16()
    stamp(lv0, 0, 0, LEVER, BODY[b][1:6])
    stamp(lv1, 0, 0, [r[:16] for r in LEVER], BODY[b][1:6], flip=True)
    px = lv1.load()
    swap = {RAMP["red"][4]: RAMP["ember"][4], RAMP["red"][3]: RAMP["ember"][3], RAMP["red"][2]: RAMP["ember"][2]}
    for y in range(16):
        for x in range(16):
            if px[x, y][:3] in swap:
                px[x, y] = (*swap[px[x, y][:3]], 255)
    pot = new16()
    stamp(pot, 1, 3, POT[1 if b >= 4 or b == 0 else 0], BODY[b])
    return out + [th, ck, ct, gate(), ladder(b), water(b, True), water(b, False), lv0, lv1, pot]


# ---- rows 6 and 7: ornaments. digits use the ramp named beside each stamp.
FLOOR = {
    "tuft": (["....4.......", ".4..3..4....", ".3.43..3..4.", ".32.3.32.43.", "..323232.3..", "..22122122..", ".1211211211."], "t"),
    "tuft2": (["..4.......4.", "...3..4..3..", ".4.3..3.32..", "..322.3322..", ".1212212112."], "t"),
    "skull": (["...#####....", "..#ddedc#...", ".#ddeedcc#..", ".#d##dd##b..", ".#cd#cb#cb..", "..#cc#cbb#..", "..#d#c#b#...", "...#######.."], "t"),
    "bones": (["..............", ".d..........d.", "edc....d..ced.", ".cddcccdccdc..", "edb..cb...bcd.", ".b...........b"], "t"),
    "smallstone": (["....444.....", "..4433332...", ".443332221..", ".4332222111.", ".3221111100."], "b"),
    "mushroom": (["....ss......", "..stdts.....", ".rsssdsr....", ".#rrrrr#.ss.", "...cd...sdsr", "...cd...#c#.", "...bc....c..", "..#bc#..#c#."], "t"),
    "candle": (["....i.......", "....j.......", "...#i#......", "...#e#...i..", "...#d#...j..", ".i.#d#..#e#.", ".j.#d#..#d#.", "#e##c#..#d#.", "#d##c#..#c#.", "#c#cbc#cccb#"], "t"),
    "candle1": ([".....i......", ".....j......", "....#i#.....", "....#e#.....", "....#d#.....", "....#c#.....", "...#BDA#....", "..#BCCBA#..."], "t"),
    "crosslet": (["....##......", "...#54#.....", ".###43###...", "#5444333 2#.".replace(" ", "3"), ".###43###...", "...#43#.....", "...#43#.....", "...#432#....", "...#332#....", "..1#322#21.."], "s"),
    "slab": (["..######....", ".#554443#...", "#54433332#..", "#54#33#32#..", "#4333332 2#.".replace(" ", "2"), "#43#3#322#..", "#43333222#..", "#43322221#.."], "s"),
    "flowers": (["..e.....e...", ".ede.e.ede..", "..3.ede.3...", "..3..3..3.4.", ".4323323323.", "..22122122.."], "t"),
    "cabbage": (["............", "....3443....", "..34454433..", ".3345543332.", ".2334433221.", "..22332211.."], "t"),
    "bucket": (["...FHHHG....", "..G.....G...", ".#OPPPPON#..", ".#HIIIHGG#..", "..#OPONM#...", "..#HIHGG#...", "..#NONMM#...", "...#####...."], "t"),
    "logs": (["....####....", "...#UTSR#...", "...#TRQS#...", ".###SRR####.", "#UTSR##UTSR#", "#TRQS##TRQS#", "#SRRQ##SRRQ#", ".####..####."], "t"),
    "hay": (["....4..5....", "..3454454...", ".345445443..", "34454344432.", "33433433322.", "23323223221."], "t"),
    "fern": ([".4.......4..", "..43...34...", "4..43.34..4.", ".43.333.34..", "...33333....", ".43.232.34..", "3..32.23..3.", "...2.2.2...."], "t"),
    "fernbig": (["4....4....4.", ".4..43...4..", "4.43.3.34..4", ".43433343.4.", "..334343343.", ".3.233323..3", "...22322....", "....121....."], "t"),
    "root": (["......334.....", "....33222 4...".replace(" ", "3"), "...32...123...", "..32.....123..", ".321......122.", "3211.......112"], "w"),
    "reedlet": ([".R....R.....", ".S.4..S..4..", ".S.3..R.3...", ".R.3.43.3.4.", ".3.34.3.3.3.", ".32.3.32332.", ".2.232.232..", ".12121121 2.".replace(" ", "1")], "t"),
    "lily": (["............", "....t.......", "...tet......", "..3344....4.", ".33444433433", "..2222..22.."], "t"),
    "bollard": (["...#####....", "..#OPPON#...", "..#PONNM#...", "..#dcbcd#...", "..#cddcb#...", "..#OONMM#...", "..#ONNML#...", "..#ONNML#...", "..#ONMML#..."], "t"),
    "bonepile": (["......###.....", ".....#ddc#....", "...###c#b###..", "..#edc#c#dec#.", ".#e#dd##e#dcb#", "#cdd#c#cd#ccbb", "bdccddcbddccba"], "t"),
    "rubble": (["......44......", ".....4332.....", "..44.3322.44..", ".4433222143 2.".replace(" ", "2"), "4332221 1332 1".replace(" ", "1")], "b"),
    "censer": (["......G.....", ".....G.G....", "....#CD#....", "...#CEDB#...", "...#DDCB#...", "....#CB#....", "...#BCBA#..."], "t"),
    "book": (["............", "..##...##...", ".#ed###dd#..", ".#edd#ddc#..", ".#rcc#ccr#..", "..#rr#rr#..."], "t"),
    "finial": ([".....5......", "....#5#.....", "...#543#....", "..#54332#...", "...#432#....", "..#54332#...", ".#5443322#..", ".#4333221#.."], "s"),
}
CEIL = {
    "roots": (["3.3...3..3..3.", "3.32..3..3..2.", "2..3..32.2..2.", "2..2...2.2...1", "1..2...2..2...", "...1...1..1...", "...1......1..."], "w"),
    "roots2": ([".3...33...3...", ".32...3..32...", "..3...32.3....", "..2....3.2....", ".2.....2.21...", ".1....2...1...", "......1......."], "w"),
    "moss": (["443444334434", "3.33.4.3.33.", "2.3..3.2.2..", "..2..3...2..", ".....2......"], "t"),
    "web": (["bbbbbbbbbbbb", "b.b..b..b...", "bb..bb.b....", "b.bb..b.....", "bb..b.......", "b.b.........", "bb..........", "b..........."], "f"),
    "chain": ([".343..", "3..2..", "3..2..", ".32...", ".3....", "343...", "3.2...", "3.2...", ".3....", ".2....", ".33...", "..2..."], "i"),
    "chainhook": (["..3...", ".3.2..", ".3.2..", "..2...", "..3...", ".3.2..", ".3.2..", "..3...", "..32..", "...3..", "3..3..", ".332.."], "i"),
    "herbs": (["OONOOONOONOO", ".x...y..R...", ".x..xy..RS..", "wxw.yzy.SRS.", "wxw.yzy.STR.", ".wv..y..RSR.", ".v...x...R.."], "t"),
    "lantern": (["...G....", "...G....", "..GHG...", ".#HIHG#.", ".#ijiG#.", ".#jjiG#.", ".#ijiG#.", ".#HHGG#.", "..####.."], "t"),
    "sausage": (["OONOONOO", ".G...G..", ".s...r..", "rss.rsr.", "rsr.rsr.", ".r...r.."], "t"),
    "charm": (["....c.....", "....b.....", ".edcdcde..", "..#.b.#...", "...#d#....", "...ddc....", "...#c#....", ".b..b..b..", ".d..d..d..", ".c.....c.."], "t"),
    "ivy": (["34.43.34.434", "3.43..3.43.3", ".34.4.34.3..", ".3..3..3.4..", "4...4..4....", "....3......."], "t"),
    "drip": (["4..3..4...3.", "3..3..4...2.", "2..2..3.....", "...2..3.....", "......2....."], "t"),
    "net": (["OPONOPONOPON", "R.R.R.R.R.R.", ".R.R.R.R.R..", "R.R.R.R.R...", ".R.R.R.R....", "..R.R.R.....", "...R.R......"], "t"),
    "ribs": (["bbbccbcccbbb", "c..d.d..c..b", "c..c.c..b..b", "b..c.b..b...", "...b.b......"], "t"),
    "boss": (["555555555555", ".4444444433.", "..43333332..", "...433322...", "....4322....", ".....32....."], "s"),
    "tracery": (["5444444444445", "4.33...33.. 3".replace(" ", "."), "43..3.3..3.3.", "3....3....3.3", "3....2....2.."], "s"),
    "bannerlet": (["GGGGGGGGGG", ".rssssrrq.", ".rsDDsrrq.", ".rsDDsrrq.", ".rssssrrq.", ".rssrrrqq.", "..rs..rq..", "...r..q..."], "t"),
}
WDEC = {
    "niche": (["....00000000....", "..000000000000..", ".00000000000000.", ".00000000000000.", "2000000000000003", "2000000000000003", "2000000000000003", "2000000000000003",
               "2000000000000003", "2000000000000003", "2000000000000003", "2333333333333333", "3444444444444443", ".33333333333333."], "l"),
    "nicheskull": (["....00000000....", "..000000000000..", ".000000bb000000.", ".0000bccccb0000.", "2000bcddddcb0003", "2000cddddddc0003", "2000c##dd##b0003", "2000c##cc##b0003",
                    "20000cc##cb00003", "20000bccccb00003", "20000b0b0b000003", "2333333333333333", "3444444444444443", ".33333333333333."], "l"),
    "nichecandle": (["....00000000....", "..0000000f0000..", ".0000000i000000.", ".000000jjg00000.", "200000fiif000003", "20000000g0000003", "2000000ee0000003", "2000000dd0000003",
                     "2000000dc0000003", "2000000dc0000003", "200000ccbb000003", "2333333333333333", "3444444444444443", ".33333333333333."], "l"),
    "winlit": (["................", ".LMMMMMMMMMMMML.", ".MNNNNNNNNNNNNM.", ".MN#hhh#hhhg#NM.", ".MN#hii#iihg#NM.", ".MN#hij#jihg#NM.", ".MN#hii#iihg#NM.", ".MN#########NNM.",
                ".MN#hii#iihg#NM.", ".MN#hhi#ihgg#NM.", ".MN#ghh#hggf#NM.", ".MN#ggg#ggff#NM.", ".MNNNNNNNNNNNNM.", ".LMMMMMMMMMMMML.", "................"], "l"),
    "windark": (["................", ".LMMMMMMMMMMMML.", ".MNNNNNNNNNNNNM.", ".MN#VVV#VWWV#NM.", ".MN#VVV#VWVV#NM.", ".MN#VWV#VVVV#NM.", ".MN#WWV#VVVV#NM.", ".MN##########NM.",
                 ".MN#VVV#VVVV#NM.", ".MN#VVV#VVVV#NM.", ".MNNNNNNNNNNNNM.", ".LMMMMMMMMMMMML."], "l"),
    "cross": (["......44........", "......43........", "......43........", "...4444333 3....".replace(" ", "3"), "...3333322 2....".replace(" ", "2"), "......43........", "......43........", "......43........", "......43........", "......43........", "......32........"], "l"),
    "roots": (["3...............", "33....3.........", ".33...33........", "..33...3......3.", "...333.33....33.", ".....33333..33..", "....33...3333...", "...33......3....", "..33......33....", "..3......33.....",
               ".33......3......", ".3......33......", "........3.......", ".......33......."], "l"),
    "roots2": ([".......3........", "......33....3...", "......3....33...", ".....33...33....", "..3..3...33.....", "..33.33.33......", "...3333333......", "....33...333....", "....3......333..", "...33........33.",
                "...3..........3.", "..33............", "..3............."], "l"),
    "crack": (["................", ".......1........", "......11........", "......1.........", ".....11.....1...", "......11...11...", "......411.11....", ".......4111.....", "......114.......", ".....114........", "....11..........",
               "....1...........", "...11..........."], "l"),
    "mossy": (["................", "..11.....2......", ".2222..11222....", "1222211.2221....", ".12221...11..1..", "..111......1221.", ".......11..1222.", "..1...1222..121.", ".121..12221.....", "..1....111......"], "m"),
    "chains": (["..3.........3...", ".3.2.......3.2..", ".3.2.......3.2..", "..2.........2...", "..3.........3...", ".3.2.......3.2..", ".3.2.......3.2..", "..2.........2...", "..3.........3...", ".333........32..", "3...2........3..",
                "3...2.....3..3..", ".332.......33..."], "i"),
    "torch": (["................", ".......h........", "......hi.g......", "......iih.......", ".....hijih......", ".....gijjg......", "......hih.......", "......OPN.......", ".....GHHGF......", "......OPN.......", "......OPM.......",
               ".....GHGF.......", "......NM........", "......M........."], "l"),
    "shield": (["................", "....########....", "...#HIHHGHHG#...", "...#Hssr#HHG#...", "...#Hssr#HHG#...", "...#rrrr#qqq#...", "...####r#####...", "...#HHGr#rrq#...", "...#HHG##rrq#...", "....#HG#rrq#....", ".....#G#rq#.....",
                "......####......"], "l"),
    "banner": (["GGGGGGGGGGGGGG..", ".#rsssrrrrrrq#..", ".#rssrrrrrrqq#..", ".#rsr.DD.rrqq#..".replace(".", "r").replace("r#rs", ".#rs")[:16], ".#rsrDEEDrrqq#..", ".#rsrDDDCrrqq#..", ".#rsrrDCrrrqq#..", ".#rsrrDCrrrqq#..", ".#rssrDCrrrqq#..",
                ".#rssrrrrrrqq#..", ".#rsssrrrrrqq#..", ".#rssr##rrrqq#..", "..#rs#..#rrq#...", "...##....###...."], "l"),
    "herbs": (["................", ".MNNNNNNNNNNNNM.", "...x....R...y...", "..wxw...S..xyx..", "..wxw..RSR.xyx..", "..xyx..RSR.wxw..", "..wxw..STS.wxw..", "...w...RSR..w...", "...w....R...v..."], "l"),
    "shelf": (["................", "................", "...#....##......", "..#x#..#TS#.##..", "..#y#..#TS##cb#.", ".#xyw#.#SR##dc#.", ".#wxv#.#SR##cb#.", "NOOOOOOOOOOOOOON", "MNNNNNNNNNNNNNNM", "..M..........M.."], "l"),
    "tools": (["................", ".MNNNNNNNNNNNNM.", "...O....IJ..O...", "...O...IIJ..O...", "...N..II.O..N...", "...N..I..O..N...", "...N.....N..N...", "..HIH....N.HHH..", ".HIIIH...N.H.H..", ".H...H.....H.H.."], "l"),
    "charm": ([".......b........", ".......b........", "...edccdccde....", "....d..b..d.....", "....#..b..#.....", "......#d#.......", ".....dedcd......", ".....#dc#.......", "......cc........", "..b....b....b...", "..c....d....c...", "..b....c....b..."], "l"),
    "carving": (["................", "..33......33....", "..333....333....", "..3333333333....", "..333333333.....", ".33303330333....", ".333333333333...", "..3333333333....", "...33300333.....", "....333333......", ".....3333......."], "l"),
    "hollow": (["................", "......3333......", "....33111133....", "...3110000113...", "...310000001 3..".replace(" ", "1"), "..31000ii000013.", "..31000ii00ii13.", "..3100000 0ii13.".replace(" ", "0"), "...310000000 3..".replace(" ", "1"), "...3110000113...", "....33111133....", "......3333......"], "l"),
    "planks": (["................", "MNNNNONNNNNNNNNM", "LMMMMMMMMMLMMMML", "................", ".MNNNNNNNNONNNM.", ".LMMMLMMMMMMMML.", "................", "NNNNNNNNONNNNNNM", "MMMMMLMMMMMMMMML"], "l"),
    "net": (["R..R..R..R..R..R", ".RR.RR.RR.RR.RR.", ".RR.RR.RR.RR.RR.", "R..R..R..R..R..R", ".RR.RR.RR.RR.R..", ".RR.RR.RR.RR....", "R..R..R..R......", ".RR.RR.RR.......", ".RR.RR.R........", "O..O..O........."], "l"),
    "fish": (["................", ".MNNNNNNNNNNNNM.", "...G...G...G....", "..HI..HI..HI....", "..IJH.IJH.IJH...", "..HIG.HIG.HIG...", "...H...H...H....", "..H.G.H.G.H.G..."], "l"),
    "wheelbit": (["................", "......3333......", "....33.33.33....", "...3...33...3...", "..3.3..33..3.3..", "..3..3.33.3..3..", ".333333443333 3.".replace(" ", "3"), ".33333344333333.", "..3..3.33.3..3..", "..3.3..33..3.3..", "...3...33...3...", "....33.33.33....", "......3333......"], "l"),
    "skulls3": (["................", "..bccb....bccb..", ".bcddcb..bcddcb.", ".c##d#b..c##d#b.", ".bc#cb.....c#cb.".replace(".....", "bccb."), "..bbb.bcddcb.bb.", "......c##d#b....", "......bc#cb.....", ".......b.b......"], "l"),
    "bones": (["................", ".d.........d....", "dcb.......dcb...", "..cbbbbcccb.....", ".....ccbbb......", "...ccb...cbb....", ".dcb.......cbd..", "..d.........d..."], "l"),
    "writing": (["................", "..3.33.3.33.....", "..33.3.33.3.3...", "................", "..3.3.333.33....", "..333.3.3.3.....", "................", "...33.3.33.3....", "...3.33.3.3....."], "l"),
    "icon": (["....########....", "...#CDDDDDDB#...", "...#D######B#...", "...#D#EDD##B#...", "...#D#DCCD#B#...", "...#D#DCCD#B#...", "...#D##TS##B#...", "...#D#WXWV#B#...", "...#D#WXWV#B#...", "...#D#WrWV#B#...", "...#D#WXWV#B#...", "...#C######B#...",
              "...#BCCCCCCA#...", "....########...."], "l"),
    "lancet": ([".......44.......", "......4334......", ".....43XX34.....", "....43XYYX34....", "....4XYstYX3....", "...43XsttsX33...", "...4XX#ss#XX3...", "...4######## 3..".replace(" ", "3")[:16], "...4WXDDDDXW3...", "...4WXDEEDXW3...", "...4WX#DD#XW3...",
                "...4######## 3..".replace(" ", "3")[:16], "...4VWrssrWV3...", "...4VWrrrrWV3...", "...4444443333...", "..433333333322.."], "l"),
    "quatrefoil": (["................", "......4444......", ".....4WXXW4.....", ".....4XYYX4.....", "...4444YY4444...", "..4WXX4XX4XXW4..", "..4XYYXssXYYX3..", "..4XYYXssXYYX3..", "..4WXX4XX4XXW3..", "...4444YY3333...", ".....4XYYX3.....", ".....4WXXW3.....",
                    "......3333......"], "l"),
    "column": ([".54444444444332.", "..544444444332..", "....5444332.....", "....5443332.....", "....5443322.....", "....5443322.....", "....5443322.....", "....5443322.....", "....5443322.....", "....5443322.....", "....5443322.....", "....5443322.....",
                "....5443322.....", "...544443322....", "..54444433322...", ".5444444433322.."], "l"),
    "angel": (["................", ".......DD.......", "......D55D......", "...4..544 ..4...".replace(" ", "4"), "..44..4543..43..", "..544.555.443...", "..5445544 4433..".replace(" ", "4"), "...54554443 3...".replace(" ", "3"), "....455443 ....".replace(" ", "3") + ".", ".....55443......", ".....54443......", "....554433......", "....5444332.....",
               "...55444332....."], "l"),
}
FSET = [
    ["tuft", "tuft2", "skull", "crosslet", "slab", "bones", "candle1", "smallstone"],
    ["hay", "bucket", "logs", "cabbage", "tuft", "flowers", "candle1", "smallstone"],
    ["fern", "fernbig", "mushroom", "root", "tuft2", "skull", "logs", "bones"],
    ["reedlet", "tuft", "lily", "bollard", "bones", "mushroom", "tuft2", "root"],
    ["bonepile", "skull", "candle", "bones", "rubble", "candle1", "slab", "mushroom"],
    ["candle", "censer", "book", "rubble", "finial", "candle1", "flowers", "smallstone"],
]
CSET = [
    ["roots", "roots2", "moss", "web", "chain", "ivy", "roots", "drip"],
    ["herbs", "lantern", "sausage", "web", "chainhook", "ivy", "moss", "bannerlet"],
    ["roots", "roots2", "ivy", "charm", "moss", "web", "drip", "roots"],
    ["moss", "drip", "net", "roots", "roots2", "ivy", "lantern", "chainhook"],
    ["ribs", "chain", "web", "drip", "chainhook", "roots2", "lantern", "moss"],
    ["boss", "tracery", "chain", "bannerlet", "web", "lantern", "ivy", "chainhook"],
]
WSET = [
    ["niche", "nicheskull", "nichecandle", "cross", "roots", "roots2", "crack", "mossy", "torch", "bones", "skulls3", "carving", "chains", "writing", "mossy", "hollow"],
    ["winlit", "windark", "herbs", "shelf", "tools", "cross", "torch", "shield", "crack", "mossy", "planks", "wheelbit", "nichecandle", "banner", "icon", "chains"],
    ["hollow", "charm", "roots", "roots2", "mossy", "carving", "crack", "bones", "torch", "skulls3", "mossy", "planks", "niche", "nichecandle", "cross", "writing"],
    ["planks", "net", "fish", "tools", "mossy", "roots", "winlit", "windark", "wheelbit", "crack", "torch", "charm", "shelf", "chains", "bones", "mossy"],
    ["nicheskull", "nichecandle", "niche", "skulls3", "bones", "chains", "torch", "crack", "mossy", "cross", "writing", "icon", "column", "carving", "roots", "angel"],
    ["lancet", "quatrefoil", "column", "banner", "icon", "angel", "niche", "nichecandle", "cross", "shield", "crack", "torch", "writing", "chains", "nicheskull", "mossy"],
]


def ornament(b, kind, row):
    """kind 0 floor, 1 ceiling, 2 wall."""
    lib, name = (FLOOR, CEIL, WDEC)[kind], row
    rows, rk = lib[name]
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    ramps = {"t": TOP[b], "b": BODY[b][2:8], "s": RAMP["stone"] if b == 0 else [BODY[b][i] for i in (0, 2, 3, 4, 5, 6)], "w": BODY[b][1:7], "i": [WALL[b][1], WALL[b][3]] + [tuple(int(c * .7) for c in x) for x in RAMP["steel"][2:5]],
             "f": WALL[b], "l": [WALL[b][0], WALL[b][1], WALL[b][4], WALL[b][5], tuple(min(255, int(c * 1.45)) for c in WALL[b][5]), tuple(min(255, int(c * 1.9)) for c in WALL[b][5])],
             "m": [tuple(int(c * .55) for c in x) for x in TOP[b][1:]]}
    im = new16()
    x = 0 if kind == 1 and name == "web" else (16 - w) // 2
    y = 16 - len(rows) if kind == 0 else 0
    stamp(im, x, y, rows, ramps[rk])
    if kind == 2:  # recess: push lit ornament back into the wall
        a = np.array(im).astype(float)
        warm = (a[..., 0] > 150) & (a[..., 0] > a[..., 2] * 1.4)
        k = np.where(warm, .95, .62)
        a[..., :3] = a[..., :3] * k[..., None] + np.array(WALL[b][2]) * (1 - k[..., None]) * .8
        a[..., :3][np.array(im)[..., 3] == 0] = 0
        im = arr(a.clip(0, 255).astype(np.uint8))
    return im


def tileset(b):
    s = Image.new("RGBA", (256, 128))
    at = lambda im, c, r: s.paste(im, (c * 16, r * 16))
    for m in range(16):
        for v in (0, 1):
            at(solid(b, m, v), m, v)
            at(solid(b, m, v, True), m, 4 + v)
    for v in range(8):
        at(interior(b, v), v, 2)
    for k in range(4):
        at(corner(b, k), 8 + k, 2)
        at(detail(b, ("skull", "root", "fossil", "brick")[k]), 12 + k, 2)
    for i, im in enumerate(specials(b)):
        at(im, i, 3)
    for i in range(8):
        at(ornament(b, 0, FSET[b][i]), i, 6)
        at(ornament(b, 1, CSET[b][i]), 8 + i, 6)
    for i in range(16):
        at(ornament(b, 2, WSET[b][i]), i, 7)
    return s


def tiles():
    os.makedirs(f"{OUT}/tiles", exist_ok=True)
    for b in range(6):
        tileset(b).save(f"{OUT}/tiles/{b}.png")


# ---------------------------------------------------------------- canvas for big pieces
class Can:
    """Hard-edged canvas. Mask makers return full-size booleans; wrap=True makes x cyclic."""

    def __init__(s, w, h, wrap=False, seed=0):
        s.w, s.h, s.wrap = w, h, wrap
        s.rgb, s.a = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)
        s.Y, s.X = np.mgrid[0:h, 0:w]
        s.rng = np.random.default_rng(seed)
        s.n = pnoise(h, w, 5, seed + 1)
        s.fine = np.random.default_rng(seed + 2).random((h, w))

    def _box(s, x0, y0, x1, y1, fn):
        m = np.zeros((s.h, s.w), bool)
        x0, x1 = int(math.floor(x0)) - 1, int(math.ceil(x1)) + 2
        y0, y1 = max(0, int(math.floor(y0)) - 1), min(s.h, int(math.ceil(y1)) + 2)
        if not s.wrap:
            x0, x1 = max(0, x0), min(s.w, x1)
        if x1 <= x0 or y1 <= y0:
            return m
        ys, xs = np.mgrid[y0:y1, x0:x1]
        sub = fn(xs + .5, ys + .5)
        if s.wrap:
            np.logical_or.at(m, (ys, xs % s.w), sub)
        else:
            m[y0:y1, x0:x1] = sub
        return m

    def poly(s, pts):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]

        def fn(X, Y):
            c = np.zeros(X.shape, bool)
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if ay != by:
                    c ^= ((ay <= Y) != (by <= Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
            return c
        return s._box(min(xs), min(ys), max(xs), max(ys), fn)

    def rect(s, x, y, w, h):
        return s._box(x, y, x + w, y + h, lambda X, Y: (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h))

    def ell(s, cx, cy, rx, ry=None):
        ry = rx if ry is None else ry
        return s._box(cx - rx, cy - ry, cx + rx, cy + ry, lambda X, Y: ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1)

    def cap(s, a, b, r0, r1=None):
        r1 = r0 if r1 is None else r1
        R = max(r0, r1)

        def fn(X, Y):
            dx, dy = b[0] - a[0], b[1] - a[1]
            t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
            return np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy) <= r0 + (r1 - r0) * t
        return s._box(min(a[0], b[0]) - R, min(a[1], b[1]) - R, max(a[0], b[0]) + R, max(a[1], b[1]) + R, fn)

    def arch(s, cx, spring, hw, bottom, point=1.25):
        """Pointed gothic arch: rectangle under two crossing arcs."""
        R = hw * 2 * point / 1.25 * .8 + hw * .2
        R = max(R, hw)
        top = spring - math.sqrt(max(0, R * R - (R - hw) ** 2))

        def fn(X, Y):
            c = R - hw
            return (Y < bottom) & (np.abs(X - cx) < hw) & ((Y >= spring) | ((np.hypot(X - cx - c, Y - spring) < R) & (np.hypot(X - cx + c, Y - spring) < R)))
        return s._box(cx - hw, top, cx + hw, bottom, fn)

    def sh(s, m, dx, dy):
        """Mask shifted; cyclic in x only when the canvas wraps."""
        r = np.roll(m, dx, 1) if s.wrap or dx == 0 else np.pad(m, ((0, 0), (abs(dx), abs(dx))))[:, abs(dx) - dx:abs(dx) - dx + s.w]
        if dy > 0:
            r = np.vstack([np.zeros((dy, s.w), bool), r[:-dy]])
        elif dy < 0:
            r = np.vstack([r[-dy:], np.zeros((-dy, s.w), bool)])
        return r

    def rim(s, m, dx=0, dy=1):
        q = s.sh(m, dx, dy)
        if dy > 0:
            q[:dy] = True  # the canvas edge is not a lit edge
        return m & ~q

    def fill(s, m, ramp, tone=1.0, dither=0.0):
        t = np.broadcast_to(np.asarray(tone, float), (s.h, s.w))
        s.rgb[m] = quant(t, ramp, dither)[m]
        s.a |= m
        return m

    def dot(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if s.wrap:
            x %= s.w
        if 0 <= x < s.w and 0 <= y < s.h:
            s.rgb[y, x] = c
            s.a[y, x] = True

    def line(s, a, b, c):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for i in range(n + 1):
            s.dot(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, c)

    def cut(s, m):
        s.a &= ~m

    def image(s, outline=None):
        out = np.zeros((s.h, s.w, 4), np.uint8)
        if outline:
            e = (s.sh(s.a, 1, 0) | s.sh(s.a, -1, 0) | s.sh(s.a, 0, 1) | s.sh(s.a, 0, -1)) & ~s.a
            out[e] = (*outline, 255)
        out[s.a] = np.dstack([s.rgb, np.full(s.a.shape, 255, np.uint8)])[s.a]
        return arr(out)


def limbs(rng, x, y, ang, ln, r, n, spread=.55, droop=0.0, bend=.25):
    """Recursive bare branches -> [(a, b, r0, r1)]."""
    out, a = [], (x, y)
    for i in range(3):
        ang += rng.uniform(-bend, bend) + droop
        b = (a[0] + math.cos(ang) * ln / 3, a[1] + math.sin(ang) * ln / 3)
        r1 = r * .82
        out.append((a, b, r, r1))
        if n and i:
            q = rng.choice([-1, 1])
            out += limbs(rng, *b, ang + q * rng.uniform(spread * .7, spread * 1.5), ln * rng.uniform(.5, .75), r1 * .62, n - 1, spread, droop, bend)
        a, r = b, r1
    if n:
        out += limbs(rng, *a, ang + rng.uniform(-spread, spread), ln * .72, r * .8, n - 1, spread, droop, bend)
    return out


def tree(c, L):
    m = np.zeros((c.h, c.w), bool)
    for a, b, r0, r1 in L:
        m |= c.cap(a, b, max(.55, r0), max(.5, r1))
    return m


# ---------------------------------------------------------------- moon
def moons():
    fr = []
    n1, rng = fractal(80, 80, 15, 33, 1.3, 3), np.random.default_rng(4)
    Y, X = np.mgrid[0:80, 0:80] + .5
    dx, dy = (X - 40) / 35.0, (Y - 40) / 35.0
    d = np.hypot(dx, dy)
    z = np.sqrt(np.clip(1 - d * d, 0, 1))
    base = 4.6 + z * .9 - np.clip((n1 - .5) * 9, 0, 1) * 1.7  # maria
    for _ in range(26):
        a, q, r = rng.uniform(0, TAU), rng.uniform(0, .88), rng.uniform(1.6, 6.2) * (1 if rng.random() < .75 else 1.4)
        cx, cy = 40 + math.cos(a) * q * 35, 40 + math.sin(a) * q * 35
        e = np.hypot(X - cx, (Y - cy) * 1.08) / r
        lit = ((X - cx) * .5 + (Y - cy) * .85) / r
        base += np.where(e < 1, lit * 1.1 - .35, 0) + np.where((e >= 1) & (e < 1.3), -lit * .6, 0)
    bone = hx("4c5468", "6e7687", "949aa2", "b7b8b3", "d6d2c0", "ece6cf", "fbf7e4")
    blood = hx("3a0710", "5c0c14", "86151a", "ad2820", "cf4a2c", "e8743c", "f7a55c")
    dark = hx("1a2036", "20283f", "283149")
    for k, ph in enumerate((.66, 0.06, -.45, -.84, -9, -9)):
        ramp = blood if k == 5 else bone
        lim = 1.0
        rgb = quant(base - (.4 if k == 5 else 0), ramp, .9)
        if k < 4:
            tx = np.sqrt(np.clip(1 - dy * dy, 0, 1)) * ph  # terminator
            sh = (tx - dx) * 7
            rgb = quant(base - np.clip(sh + 1.6, 0, 9) * 1.2, ramp, .9)
            night = sh > 1.5 + bayer(80, 80) * 1.2
            rgb[night] = quant(1 + (n1 - .5) * 3, dark, .7)[night]
        fr.append(arr(np.dstack([rgb, np.where(d <= lim, 255, 0).astype(np.uint8)])))
    save_sprite("moon", fr, (40, 40), 60)


# ---------------------------------------------------------------- backgrounds
W5, H5 = 512, 240


def sky(ramp, seed, stops, cloud=1.0, scale=70, stretch=3.0, stars=0, w=W5, h=H5, lo=0, hi=1):
    """Dithered gradient + banded clouds lit from the moon side. stops = tone at y 0, 1/4, 1/2, 3/4, 1."""
    y = np.arange(h) / (h - 1) * 4
    t = np.interp(y, range(5), stops)[:, None] + np.zeros((h, w))
    n = fractal(h, w, scale, seed, stretch, 5)
    up = np.roll(n, 5, 0)
    c = np.clip((n - .5) * 9, 0, 1) * cloud
    lit = np.clip((n - up) * 14, -1, 1.4)
    t = t + c * (.5 + lit * 1.5)
    r = np.array(ramp, np.uint8)
    i = np.clip(np.floor(t + .5 + bayer(h, w, B8) * .95), 0, len(r) - 1).astype(int)
    im = r[i]
    g = np.random.default_rng(seed)
    for _ in range(stars):
        x, yy = g.integers(0, w), int(g.random() ** 1.6 * h * .5)
        if c[yy, x] < .2:
            im[yy, x] = r[min(len(r) - 1, i[yy, x] + g.integers(2, 5))]
    return im


def hills(c, base, amp, seed, scale=60, power=1.0):
    n = fractal(1, c.w, scale, seed, 1, 3)[0]
    top = base - (n - .5) * 2 * amp
    return c.Y >= top[None, :], top


def layer(c, m, R, tex=.8, dither=.5, light=True, lx=1):
    """Silhouette in four tones: shadow, base, light, rim."""
    c.fill(m, R, 1 + (c.n - .5) * 2 * tex, dither)
    if light:
        c.fill(c.rim(m, lx, 1) & (c.fine < .85), R, 2)
        c.fill(c.rim(m, 0, 1), R, 3)


def fog(c, cols, y0, y1, amt=1.0):
    """Ordered-dither mist swallowing the lower part of a layer."""
    n = (fractal(c.h, c.w, 50, 77, 4, 3) - .5) * 1.1
    f = np.clip((c.Y - y0) / (y1 - y0) + n, 0, 1) * amt
    for i, col in enumerate(cols):
        m = c.a & (f * len(cols) - i > bayer(c.h, c.w, B8) + .5) & ~((c.rgb[..., 0] > 180) & (c.rgb[..., 2] < 130))
        c.rgb[m] = col


def cross(c, x, y, s, lean=0.0, ring=False):
    """Leaning grave cross standing at (x, y), height s."""
    ux, uy = math.sin(lean), -math.cos(lean)
    P = lambda a, b: (x + ux * a - uy * b, y + uy * a + ux * b)
    w = max(1, s * .085)
    q = lambda a0, a1, b0, b1: c.poly([P(a0, b0), P(a0, b1), P(a1, b1), P(a1, b0)])
    m = q(-3, s, -w, w) | q(s * .58, s * .58 + 2 * w, -s * .32, s * .32)
    if ring:
        o = P(s * .58 + w, 0)
        m |= c.ell(*o, s * .24) & ~c.ell(*o, s * .24 - max(1, w * .9))
    return m


def yew(c, x, y, s, seed=0):
    """Dense lopsided churchyard yew."""
    g = np.random.default_rng(seed)
    m = c.poly([(x - s * .08, y + 2), (x - s * .05, y - s * .5), (x + s * .05, y - s * .5), (x + s * .1, y + 2)])
    for i in range(150):  # flat shelving sprays, drooping at the tips
        t = g.random() ** .8
        w = s * .31 * (1 - t) ** .7 * min(1, .5 + t * 4)
        r = s * g.uniform(.018, .04)
        q = g.uniform(-1, 1)
        cx, cy = x + q * w + s * .05 * math.sin(t * 5 + seed), y - s * (.2 + .78 * t) + abs(q) * s * .07
        m |= c.ell(cx, cy, r * 2.1, r) | c.cap((cx, cy), (cx + (3 if q > 0 else -3) * r, cy + r * 1.6), r * .7, .5)
    return m


def house(c, x, y, w, h, roof, seed=0, chim=True):
    """Gabled cottage silhouette, base centre (x, y). Returns (walls, roof, chimney)."""
    o = w * .12
    wall = c.rect(x - w / 2, y - h, w, h + 4)
    rf = c.poly([(x - w / 2 - o, y - h + 2), (x - w * .28, y - h - roof), (x + w * .28, y - h - roof - 1), (x + w / 2 + o, y - h + 2)])
    ch = c.rect(x + w * .14, y - h - roof - 7, max(3, w * .1), 9) if chim else np.zeros_like(wall)
    return wall, rf, ch


def smoke(c, x, y, h, R, seed=0):
    g = np.random.default_rng(seed)
    p = g.uniform(0, 6)
    for i in range(int(h)):
        f = i / h
        cx = x + math.sin(f * 5 + p) * 7 * f + f * 14
        r = 1.2 + 6 * f
        m = c.ell(cx, y - i, r, r * .7) & (bayer(c.h, c.w, B4) + .5 > .25 + f * .75)
        c.fill(m & ~c.a, R, 2 - f)


def windows(c, x, y, w, h, cols, bars=True):
    c.fill(c.rect(x, y, w, h), cols, 1)
    c.fill(c.rect(x, y + h - 1, w, 1), cols, 0)
    if bars and w >= 4:
        c.fill(c.rect(x + w // 2, y, 1, h), cols, 3)


GLOW = [(190, 92, 34), (240, 160, 62), (255, 214, 120), (52, 26, 26)]


def bg_barrow():
    R = hx("0a0c1a", "0f1328", "161c38", "1f294a", "2b3a5e", "3c5072", "536a88", "7088a0")
    s0 = sky(R, 5, [.6, 1.6, 2.9, 4.6, 5.6], .9, 74, 3.2, 70)
    c = Can(W5, H5, True, 1)
    c.rgb[:], c.a[:] = s0, True
    m, _ = hills(c, 178, 26, 8, 80)
    layer(c, m, hx("40557a", "465c80", "4f6689", "60789a"), .5)
    a = c.image()
    # far: long barrows, tiny crosses, a ruined chapel
    c = Can(W5, H5, True, 2)
    m, top = hills(c, 174, 22, 21, 60)
    for x, r in ((96, 58), (356, 70)):
        m |= c.ell(x, 186, r, 36)
    f = m.argmax(0)
    for i in range(30):
        x = int(c.rng.integers(0, 512))
        m |= cross(c, x, f[x] + 1, c.rng.uniform(7, 14), c.rng.uniform(-.35, .35))
    for x, s in ((30, 40), (182, 52), (206, 38), (452, 46), (470, 34)):
        m |= yew(c, x, f[x] + 3, s, x)
    x, y = 272, f[272]
    ch = c.poly([(x - 20, y + 6), (x - 20, y - 22), (x - 16, y - 27), (x - 12, y - 20), (x - 4, y - 24), (x + 4, y - 14), (x + 10, y - 16), (x + 14, y + 6)])
    ch |= c.poly([(x + 14, y + 6), (x + 14, y - 40), (x + 18, y - 38), (x + 21, y - 46), (x + 26, y - 39), (x + 28, y - 42), (x + 28, y + 6)])
    ch &= ~c.arch(x - 8, y - 10, 4, y - 1) & ~c.arch(x + 21, y - 24, 3, y - 14)
    m |= ch
    layer(c, m, hx("222d4c", "273454", "30405f", "4f678a"), .8)
    fog(c, hx("2f3f60", "3b4e70"), 186, 238, .95)
    b = c.image()
    # near: graves on a black rise
    c = Can(W5, H5, True, 3)
    m, top = hills(c, 204, 14, 34, 70)
    f = m.argmax(0)
    g = c.rng
    x = 6
    while x < 508:
        s = g.uniform(18, 44)
        k = g.random()
        if k < .62:
            m |= cross(c, x, f[x] + 2, s, g.uniform(-.38, .38), k < .22)
        elif k < .85:
            w = s * .2
            q = g.uniform(-.2, .2) * s * .5
            m |= c.poly([(x - w, f[x] + 4), (x - w + q, f[x] - s * .4), (x + w + q, f[x] - s * .4), (x + w, f[x] + 4)]) | c.ell(x + q, f[x] - s * .4, w)
        x += int(g.uniform(20, 52))
    for x, s in ((132, 92), (398, 108)):
        m |= yew(c, x, f[x] + 4, s, x)
    for x in range(0, 512, 3):  # grass along the crest
        h = g.integers(1, 6)
        m |= c.cap((x, f[x] + 2), (x + g.uniform(-2, 2), f[x] - h), .7, .5)
    layer(c, m, hx("0d1122", "11172b", "182138", "33466a"), .9)
    fog(c, hx("17203a", "1d2947"), 214, 262, .8)
    return a, b, c.image()


def bg_village():
    R = hx("0d0b1c", "15112a", "201a3a", "2f264b", "43345c", "5b4569", "785a72", "95737c")
    c = Can(W5, H5, True, 11)
    c.rgb[:], c.a[:] = sky(R, 23, [.5, 1.5, 2.9, 4.7, 5.8], .9, 60, 3.6, 50), True
    m, _ = hills(c, 176, 20, 3, 90)
    layer(c, m, hx("4e3f66", "56466c", "614f74", "745f80"), .5)
    a = c.image()
    # far: roofs stepping up to the church
    c = Can(W5, H5, True, 12)
    H = hx("2a2242", "31284b", "3d3258", "655278")
    m, _ = hills(c, 180, 12, 44, 90)
    m |= c.ell(300, 200, 130, 46)
    f = m.argmax(0)
    layer(c, m, H)
    for i, x in enumerate((12, 52, 88, 128, 172, 208, 236, 366, 398, 436, 474)):
        w, h, r = c.rng.integers(22, 34), c.rng.integers(9, 14), c.rng.integers(12, 19)
        smoke(c, x + w * .19, f[x] - h - r - 6, 60, [H[1], H[2], (98, 78, 112)], x) if i % 3 == 1 else None
        wall, rf, chm = house(c, x, f[x] + 3, w, h, r, x)
        layer(c, wall, H, light=False)
        layer(c, rf | chm, H)
        c.fill(c.rect(x - w / 2, f[x] + 3 - h + 2, w, 1), H, 0)
        if i % 2 == 0:
            windows(c, x - 4, f[x] - 5, 3, 4, GLOW, False)
        if i % 3 == 0:
            windows(c, x + 4, f[x] - 5, 3, 4, GLOW, False)
    x, y = 300, f[300] + 4
    t = c.rect(x - 11, y - 58, 22, 60) | c.poly([(x - 13, y - 57), (x, y - 112), (x + 13, y - 57)]) | c.rect(x + 8, y - 26, 52, 28) | c.poly([(x + 8, y - 25), (x + 13, y - 44), (x + 58, y - 44), (x + 64, y - 25)])
    t |= c.rect(x, y - 122, 1, 11) | c.rect(x - 3, y - 119, 7, 1)
    for bx in (20, 34, 48):
        t |= c.poly([(x + bx, y - 26), (x + bx + 4, y - 26), (x + bx + 6, y + 2), (x + bx, y + 2)])
    layer(c, t, H)
    for q in (-5, 5):
        c.fill(c.arch(x + q, y - 44, 2.4, y - 36), H, 0)
    for q in (28, 42):
        c.fill(c.arch(x + q, y - 14, 2.6, y - 5), GLOW, 0)
    fog(c, hx("41355a", "4e4066"), 192, 240, .9)
    b = c.image()
    # near: big thatched gables, a few lit panes
    c = Can(W5, H5, True, 13)
    N = hx("110d1d", "171226", "211a33", "4a3b5a")
    m, _ = hills(c, 214, 6, 9, 90)
    f = m.argmax(0)
    for i, (x, w, h, r) in enumerate(((38, 78, 30, 40), (142, 58, 24, 32), (262, 92, 36, 46), (356, 54, 22, 30), (448, 74, 32, 42))):
        y = f[x] + 5
        smoke(c, x + w * .19, y - h - r - 7, 90, [N[2], (42, 34, 60), (58, 46, 76)], x + 1)
        wall, rf, chm = house(c, x, y, w, h, r, x)
        layer(c, wall, N, light=False)
        for q in range(int(-w / 2), int(w / 2) + 1, 13):
            c.fill(c.rect(x + q, y - h, 2, h), N, 0)
        for q in range(int(-w / 2) + 6, int(w / 2) - 6, 26):
            c.fill(c.cap((x + q, y), (x + q + 8, y - h), .8), N, 0)
        layer(c, rf, N, 1.0)
        c.fill(rf & ((c.Y + (c.n * 4).astype(int)) % 6 == 0) & (c.fine < .7), N, 2)
        c.fill(c.rect(x - w / 2, y - h + 2, w, 2), N, 0)
        layer(c, chm, N)
        windows(c, x - w * .3, y - h + 9, 8, 9, GLOW)
        if i % 2 == 0:
            windows(c, x + w * .14, y - h + 9, 8, 9, GLOW)
            c.fill(c.arch(x + w * .02, y - h - r * .42, 3, y - h - r * .2), GLOW, 0)
    for x in range(0, 512, 9):  # wattle fence
        m |= c.rect(x, f[x] - 8 - (x * 7) % 4, 2, 14)
    m |= (np.abs(c.Y - f[None, :] + 4) < 1)
    layer(c, m, N, .9)
    fog(c, hx("1d1730", "251d3a"), 222, 262, .8)
    return a, b, c.image()


def trunk(c, x, w, seed, roots=True, y0=-6, y1=246):
    """Full-height trunk with flare and a few snapped boughs."""
    g = np.random.default_rng(seed)
    L, p, r = [], (x, y1), w
    ang = -math.pi / 2 + g.uniform(-.08, .08)
    while p[1] > y0:
        q = (p[0] + math.cos(ang) * 24, p[1] - 24)
        L.append((p, q, r, r * .95))
        if p[1] < 150 and g.random() < .6:
            sd = g.choice([-1, 1])
            L += limbs(g, *q, -math.pi / 2 + sd * g.uniform(.7, 1.3), w * g.uniform(5, 9) + 14, w * .4, 2, .6, 0, .35)
        ang = -math.pi / 2 + g.uniform(-.16, .16)
        p, r = q, r * .95
    if roots:
        for sd in (-1, 1):
            L += [((x + sd * w * .3, y1 - 40), (x + sd * w * 1.2, y1 - 12), w * .7, w * .5), ((x + sd * w * 1.2, y1 - 12), (x + sd * w * 2.6, y1), w * .5, w * .25)]
    return tree(c, L)


def bg_wood():
    R = hx("0b1a30", "11263f", "19344f", "244560", "325971", "456f83", "5d8794", "7da2a6")
    c = Can(W5, H5, True, 21)
    t = sky(R, 31, [1.2, 2.6, 4.4, 5.4, 4.0], .5, 60, 2.2)
    c.rgb[:], c.a[:] = t, True
    for cols, n, w, sd in ((hx("3c6276", "3f667a", "476f82", "53798a"), 15, 3.2, 1), (hx("2d4f66", "305369", "385d72", "46707f"), 11, 5, 2)):
        g = np.random.default_rng(sd)
        for i in range(n):
            x = (i + g.uniform(.1, .9)) * 512 / n
            layer(c, trunk(c, x, w * g.uniform(.6, 1.3), i + sd * 50, False), cols, .5)
        fog(c, [R[4], R[5]], 120, 330, .5)
    a = c.image()
    c = Can(W5, H5, True, 22)
    g = np.random.default_rng(7)
    m = np.zeros((H5, W5), bool)
    for i, x in enumerate((26, 92, 150, 238, 300, 372, 452)):
        m |= trunk(c, x + g.uniform(-8, 8), g.uniform(6, 11), i + 200, True, y1=226)
    h, _ = hills(c, 214, 8, 5, 50)
    m |= h
    f = h.argmax(0)
    for x in range(0, 512, 4):
        for _ in range(2):
            m |= c.cap((x, f[x] + 1), (x + g.uniform(-7, 7), f[x] - g.uniform(3, 13)), .8, .5)
    layer(c, m, hx("142c44", "183149", "1f3c54", "386179"), .9)
    fog(c, hx("234860", "2f586e"), 176, 250, .9)
    b = c.image()
    c = Can(W5, H5, True, 23)
    m = np.zeros((H5, W5), bool)
    for i, (x, w) in enumerate(((60, 17), (196, 12), (330, 20), (446, 10))):
        m |= trunk(c, x, w, i + 322, True)
    h, _ = hills(c, 226, 6, 15, 40)
    f = h.argmax(0)
    m |= h
    for x in range(0, 512, 5):  # ferns
        for q in (-1, 1):
            m |= c.cap((x, f[x] + 2), (x + q * g.uniform(4, 11), f[x] - g.uniform(2, 14)), .9, .5)
    N = hx("060c19", "09111f", "0f1b2c", "24425a")
    layer(c, m, N, .8)
    bark = m & ((c.X * 1 + (pnoise(H5, W5, 9, 5, .2) * 14)).astype(int) % 6 == 0) & (c.fine < .6)
    c.fill(bark, N, 2)
    for x, y in ((66, 92), (324, 118), (199, 142), (449, 80)):  # something watches from the hollows
        c.fill(c.ell(x, y, 5, 7), N, 0)
        c.dot(x - 2, y, (214, 160, 70)); c.dot(x + 2, y, (214, 160, 70))
    return a, b, c.image()


def bg_fen():
    R = hx("081318", "0d1f25", "142e33", "1f4142", "2f5751", "456f60", "628a70", "8aa987")
    c = Can(W5, H5, True, 31)
    t = sky(R, 41, [.7, 1.8, 3.6, 5.4, 5.8], .8, 66, 3.8, 26)
    hor = 150
    c.rgb[:], c.a[:] = t, True
    m, _ = hills(c, hor - 4, 7, 6, 60)
    layer(c, m, hx("37605a", "3c665d", "456f63", "56806e"), .4)
    k = c.Y >= hor  # water: mirrored gradient broken by glints
    n = pnoise(H5, W5, 4, 51, 7)
    dep = (c.Y - hor) / (H5 - hor)
    c.fill(k, R, 5.2 - dep * 4 + (n - .5) * 2.4, .9)
    c.fill(k & (n > .74 + dep * .1) & (c.Y % 3 == 0), R, 7)
    c.fill(c.Y == hor, R, 7)
    a = c.image()

    c = Can(W5, H5, True, 32)
    F = hx("17332f0"[:6], "1a3836", "214340", "4a7566")
    m = np.zeros((H5, W5), bool)
    for x0, w, y in ((60, 80, 168), (214, 66, 160), (390, 112, 166)):
        m |= c.ell(x0, y + 5, w, 9) & (c.Y <= y + 5)
    x, y = 396, 160  # the mill
    m |= c.poly([(x - 20, y), (x - 17, y - 40), (x + 17, y - 40), (x + 20, y)]) | c.poly([(x - 23, y - 38), (x - 3, y - 64), (x + 6, y - 64), (x + 24, y - 38)])
    m |= c.poly([(x + 18, y), (x + 18, y - 22), (x + 46, y - 22), (x + 46, y)]) | c.poly([(x + 14, y - 21), (x + 22, y - 36), (x + 44, y - 36), (x + 52, y - 21)])
    wh = c.ell(x - 28, y - 12, 18) & ~c.ell(x - 28, y - 12, 15)
    for i in range(4):
        q = i * TAU / 8 + .2
        wh |= c.cap((x - 28 - 17 * math.cos(q), y - 12 - 17 * math.sin(q)), (x - 28 + 17 * math.cos(q), y - 12 + 17 * math.sin(q)), .8)
    m |= wh
    g = np.random.default_rng(14)
    for x1, s in ((44, 46), (96, 60), (190, 42), (238, 56), (330, 36), (476, 50)):
        m |= tree(c, limbs(g, x1, 172, -math.pi / 2 + g.uniform(-.2, .2), s * .8, s * .06, 3, .6, 0, .3))
    layer(c, m, F, .8)
    windows(c, x + 4, y - 32, 4, 5, GLOW, False)
    windows(c, x + 28, y - 14, 4, 4, GLOW, False)
    top = c.a.copy()
    for j in range(1, 62):  # broken reflection
        src = 170 - j
        if 0 <= src and 170 + j < H5:
            off = int(round(math.sin(j * .9) * (1 + j * .05)))
            row = np.roll(top[src], off) & ((j % 3 != 0) | (c.fine[170 + j] < .4)) & (c.fine[170 + j] > j / 90)
            c.rgb[170 + j][row & ~c.a[170 + j]] = F[1]
            c.a[170 + j] |= row
    b = c.image()

    c = Can(W5, H5, True, 33)
    N = hx("071114", "0a171a", "102225", "33554c")
    m, _ = hills(c, 226, 7, 18, 60)
    f = m.argmax(0)
    g = np.random.default_rng(3)
    for x, s in ((112, 128), (372, 150)):
        L = [((x, 240), (x + 4, 240 - s * .3), s * .06, s * .045)] + limbs(g, x + 4, 240 - s * .3, -math.pi / 2 + g.uniform(-.25, .25), s * .62, s * .045, 3, .65, .0, .35)
        m |= tree(c, L)
        for a0, b0, r0, r1 in L[::5]:  # hanging moss
            for q in range(3):
                xx = b0[0] + (q - 1) * .8
                m |= c.cap((xx, b0[1]), (xx, b0[1] + g.uniform(4, 15)), .55)
    for i in range(150):
        x = g.uniform(0, 512)
        x = x if (x // 64) % 2 == 0 or g.random() < .3 else x + 64
        h = g.uniform(14, 48)
        ln = g.uniform(-5, 7)
        fx = f[int(x) % 512]
        m |= c.cap((x, fx + 3), (x + ln, fx - h), .75, .55)
        if g.random() < .35:
            m |= c.cap((x + ln, fx - h), (x + ln * 1.1, fx - h - 6), 1.6, 1.4)
    for x in (226, 250, 274):  # rotten landing
        m |= c.rect(x, f[x] - 26 + (x % 5), 4, 30)
    m |= c.poly([(220, f[226] - 17), (282, f[274] - 13), (282, f[274] - 10), (220, f[226] - 14)])
    layer(c, m, N, .7)
    return a, b, c.image()


def bg_crypt():
    c = Can(W5, H5, True, 41)
    R = hx("070c0c", "0c1413", "13201d", "1b2e29", "263f37", "345446", "486c56", "648a6a")
    t = 1.2 + np.sin(c.X / 512 * TAU * 4) * .3 + (c.Y / 240) * 1.6 + (c.n - .5) * 1.2
    c.fill(np.ones_like(c.a), R, t, .9)
    for sc, y, st, base in ((.42, 176, 32, 2.6), (.68, 192, 64, 2.0)):  # arcades receding into murk
        for i in range(int(512 / st)):
            x = i * st + st / 2
            hw = st * .36
            o = c.arch(x, y - st * 1.05, hw + 3, y)
            i_ = c.arch(x, y - st * 1.05, hw, y)
            c.fill(o & ~i_, R, base + 1.4 + (c.rim(o, 1, 1) * 1.2), .5)
            c.fill(i_, R, base - 1.4 + np.clip((c.Y - y + st) / st, 0, 1) * 1.5, .9)
        c.fill((c.Y >= y) & (c.Y < y + 3), R, base + 2)
        c.fill(c.Y >= y + 3, R, base - .3 + (c.n - .5), .8)
        for i in range(int(512 / st)):
            if (i * 5 + int(sc * 10)) % 3 != 1:
                x = i * st + st / 2
                for r, tt in ((20 * sc + 3, base + .6), (13 * sc + 3, base + 1.7), (6 * sc + 2, base + 3.2)):
                    q = c.ell(x, y - 5, r) & (bayer(H5, W5) > -.1)
                    c.fill(q, R, tt)
                c.dot(x, y - 5, (250, 226, 140)); c.dot(x, y - 6, (226, 150, 62)); c.dot(x, y - 4, (190, 186, 140)); c.dot(x, y - 3, (190, 186, 140))
    a = c.image()

    def arcade(c, st, y, spring, hw, N, off=0, niche=True):
        m = c.Y < y
        for i in range(int(512 / st)):
            x = i * st + st / 2 + off
            m &= ~c.arch(x, spring, hw, y + 9)
        layer(c, m, N, .8, light=False)
        ring = np.zeros_like(m)
        for i in range(int(512 / st)):
            x = i * st + st / 2 + off
            o = c.arch(x, spring, hw + 5, y) & m
            c.fill(o, N, 1.6 + (c.n - .5), .5)
            c.fill(c.rim(o, 0, 1), N, 3)
            c.fill(c.arch(x, spring, hw + 1.2, y) & m, N, 0)
            px = i * st + off  # column between arches
            pw = st / 2 - hw
            c.fill(c.rect(px - pw - 1, spring - 1, 2 * pw + 2, 4) & m | c.rect(px - pw - 1, spring - 1, 2 * pw + 2, 4), N, 2)
            c.fill(c.rect(px - pw - 1, spring - 1, 2 * pw + 2, 1), N, 3)
            c.fill(c.rect(px - pw * .5, spring + 3, 2, y - spring), N, 2)
            c.fill(c.rect(px + pw * .4, spring + 3, 2, y - spring), N, 0)
        return m
    c = Can(W5, H5, True, 42)
    N = hx("0d1514", "121c1a", "1a2825", "33493f")
    arcade(c, 128, 240, 112, 55, N)
    gy = (c.Y % 9 == 0) & c.a & (c.Y < 104)
    c.fill(gy & (c.fine < .8), N, 0)
    for i in range(4):  # rows of skulls in the spandrels
        for j in range(3):
            for k in range(5 - j):
                x, y = i * 128 - 14 + k * 7 + j * 3.5, 82 - j * 8 + 8
                c.fill(c.ell(x, y, 3.2, 3), N, 2)
                c.dot(x - 1.4, y, N[0]); c.dot(x + 1, y, N[0])
    for x, l in ((64, 58), (320, 74)):  # hanging lamps
        for y in range(0, l + 30, 2):
            c.dot(x, y, N[3])
        y = l + 30
        c.fill(c.ell(x, y + 6, 12, 11) & (bayer(H5, W5) > .1), hx("3c4a30"), 0)
        c.fill(c.rect(x - 4, y, 9, 2) | c.rect(x - 4, y + 10, 9, 2), N, 3)
        c.fill(c.rect(x - 2, y + 3, 5, 6), GLOW, 1)
        c.fill(c.rect(x - 1, y + 4, 2, 4), GLOW, 2)
    fog(c, hx("1a2925", "21342d"), 190, 262, .8)
    b = c.image()
    c = Can(W5, H5, True, 43)
    N = hx("050808", "080d0d", "0d1413", "24332d")
    arcade(c, 256, 240, 92, 108, N, 0)
    for x in (0, 256):  # charnel shelves at the pillar feet
        for k in range(7):
            for j in range(4):
                xx, yy = x - 24 + k * 8 + (j % 2) * 4, 236 - j * 7
                if abs(xx - x) < 30 - j * 5:
                    c.fill(c.ell(xx, yy, 4, 3.8), N, 2)
                    c.fill(c.rim(c.ell(xx, yy, 4, 3.8), 0, 1), N, 3)
                    c.dot(xx - 2, yy, N[0]); c.dot(xx + 1, yy, N[0]); c.dot(xx - 1, yy + 2, N[0])
    return a, b, c.image()


def lancet(c, x, spring, hw, bottom, R, glass=None):
    c.fill(c.arch(x, spring, hw + 1.6, bottom + 1.5), R, 3)
    c.fill(c.arch(x, spring, hw, bottom), glass or R, 0)
    if hw > 3:
        c.fill(c.rect(x - .5, spring - hw * .9, 1, bottom - spring + hw * .9), R, 2)


def spire(c, x, y, w, h, crocket=True):
    m = c.rect(x - w / 2, y, w, 300) | c.poly([(x - w / 2 - 1, y + 1), (x, y - h), (x + w / 2 + 1, y + 1)]) | c.rect(x - .5, y - h - 5, 1, 7) | c.rect(x - 1.5, y - h - 3, 3, 1)
    if crocket:
        for i in range(1, int(h / 6)):
            f = i * 6 / h
            m |= c.rect(x - w / 2 * f - 1.5, y - h + i * 6, w * f + 3, 1.4)
    return m


def bg_abbey():
    R = hx("12060f", "220a14", "38101a", "541a1f", "752a26", "984231", "bb6540", "d99560")
    c = Can(W5, H5, True, 51)
    c.rgb[:], c.a[:] = sky(R, 63, [.7, 1.7, 3.0, 4.7, 5.6], 1.1, 66, 3.0, 20), True
    m, _ = hills(c, 196, 14, 6, 60)
    layer(c, m, hx("5a2226", "632828", "70302c", "8a4234"), .5)
    a = c.image()
    # far: the abbey church with its buttresses striding along
    c = Can(W5, H5, True, 52)
    F = hx("2b1220", "331725", "43212e", "8a4a42")
    y = 196
    body = c.rect(150, 104, 262, 140) | c.poly([(146, 105), (158, 78), (404, 78), (416, 105)])
    layer(c, body, F)
    c.fill(c.rect(150, 104, 262, 2), F, 3)
    aisle = c.rect(140, 158, 282, 90) | c.poly([(136, 159), (148, 144), (412, 144), (424, 159)])
    layer(c, aisle, F)
    g = [(255, 178, 92), (120, 40, 40)]
    for i in range(7):
        x = 172 + i * 36
        lancet(c, x, 122, 5, 140, F, [F[0]] if i % 3 else [(214, 122, 66)])
        lancet(c, x, 176, 5, 198, F, [F[0]] if i % 2 else [(196, 96, 56)])
    for i in range(8):
        x = 154 + i * 36
        fb = c.rect(x - 3, 134, 6, 110) | c.poly([(x - 3, 135), (x, 120), (x + 3, 135)])
        layer(c, fb, F)
        for q in range(10):  # flyer
            f = q / 9
            yy = 140 - 26 * math.sin(f * math.pi / 2)
            c.fill(c.rect(x + 2 + q * 1.4, yy, 2, 4), F, 1); c.fill(c.rect(x + 2 + q * 1.4, yy, 2, 1), F, 3)
    for x, w, h, yy in ((126, 34, 74, 82), (436, 34, 74, 82), (283, 20, 78, 74)):
        t = spire(c, x, yy, w, h)
        for q in (-1, 1):
            t |= spire(c, x + q * (w / 2 + 1), yy + 6, 5, 18, False)
        layer(c, t, F)
        c.fill(c.rect(x - w / 2 - 2, yy + 34, w + 4, 2), F, 3)
        for q in ((-6, 6) if w > 24 else (0,)):
            lancet(c, x + q, yy + 16, 3, yy + 30, F, [F[0]])
            if w > 24:
                lancet(c, x + q, yy + 52, 3, yy + 78, F, [(196, 96, 56)] if q < 0 else [F[0]])
    lo, _ = hills(c, 206, 9, 12, 40)
    for x, s in ((20, 44), (52, 60), (84, 38), (474, 50), (500, 36)):
        lo |= yew(c, x, 212, s, x)
    layer(c, lo, F)
    fog(c, hx("4a2029", "5c2a2e"), 196, 250, .85)
    b = c.image()
    # near: roofless nave arcade
    c = Can(W5, H5, True, 53)
    N = hx("0e0812", "140c18", "1e1322", "5a3038")
    m = np.zeros((H5, W5), bool)
    tops = [70, 40, 58, 96]
    for i in range(4):
        x = i * 128
        m |= c.rect(x - 8, tops[i], 16, 200)
        m |= c.rect(x - 12, 226, 24, 14) | c.rect(x - 11, 118, 22, 5) | c.rect(x - 10, 222, 20, 4)
    for i in range(4):
        x = i * 128 + 64
        ring = c.arch(x, 120, 64, 130) & ~c.arch(x, 122, 54, 240)
        if i == 2:  # fallen arch
            ring &= (c.X < 292) | (c.X > 356)
            ring &= ~((c.n > .56) & (np.abs(c.X - 324) < 42))
        m |= ring
    n = fractal(1, 512, 16, 8, 1, 2)[0]
    wall = (c.Y > 26 + n * 60) & (c.Y < 74)
    for i in (0, 1):
        x = i * 128 + 64
        m |= wall & (np.abs(c.X - x) < 64) & (c.Y > 20) & ~c.arch(x, 122, 54, 240)
        m &= ~(c.ell(x, 40, 9) & ~c.ell(x, 40, 1.5))
    lo, _ = hills(c, 232, 5, 71, 26)
    m |= lo
    layer(c, m, N, .8)
    for i in range(4):
        x = i * 128
        c.fill(c.rect(x - 4, 124, 2, 98), N, 2); c.fill(c.rect(x + 3, 124, 2, 98), N, 0)
        c.fill(c.rect(x - 11, 118, 22, 1), N, 3)
        for y in range(tops[i] + 8, 116, 9):
            c.fill(c.rect(x - 8, y, 16, 1), N, 0)
    return a, b, c.image()


def bg_title():
    w, h = 432, 240
    R = hx("080a18", "0d1125", "141a35", "1d2647", "29375b", "3a4d70", "516886", "6f879e")
    c = Can(w, h, False, 61)
    c.rgb[:], c.a[:] = sky(R, 91, [.8, 1.3, 2.5, 4.7, 5.8], .55, 70, 3.4, 60, w, h), True
    F = hx("37496c", "3b4e71", "455a7c", "5b7392")
    m, _ = hills(c, 172, 16, 4, 70)
    layer(c, m, F, .5)
    A = hx("28365a", "2c3b5f", "36486b", "5d7696")  # abbey in the fog
    x, y = 96, 176
    t = c.rect(x, y - 34, 74, 40) | c.poly([(x - 3, y - 33), (x + 6, y - 50), (x + 72, y - 50), (x + 78, y - 33)])
    t |= spire(c, x - 6, y - 54, 16, 36) | spire(c, x + 84, y - 48, 12, 28) | spire(c, x + 38, y - 50, 8, 30)
    for i in range(6):
        t |= c.rect(x + 4 + i * 13, y - 26, 3, 32) | c.poly([(x + 4 + i * 13, y - 25), (x + 5.5 + i * 13, y - 33), (x + 7 + i * 13, y - 25)])
    layer(c, t, A)
    for i in range(5):
        c.fill(c.arch(x + 12 + i * 13, y - 18, 2.4, y - 8), GLOW if i in (1, 3) else A, 0)
    m, _ = hills(c, 182, 8, 14, 60)
    layer(c, m, A)
    fog(c, [R[5], R[6]], 172, 250, .9)
    V = hx("171f3a", "1b2441", "24304f", "4a6083")  # village
    f = [196 + 5 * math.sin(i * .03) for i in range(w)]
    for i, x in enumerate((16, 52, 96, 134, 178, 214, 250, 292)):
        hw, hh, r = (30, 26, 36, 28, 34, 26, 32, 28)[i], (11, 10, 13, 10, 12, 10, 11, 10)[i], (16, 14, 20, 15, 18, 14, 17, 14)[i]
        smoke(c, x + hw * .19, f[x] - hh - r - 6, 44, [R[3], R[5], R[6]], x) if i % 3 == 0 else None
        wall, rf, chm = house(c, x, f[x] + 4, hw, hh, r)
        layer(c, wall, V, light=False); layer(c, rf | chm, V)
        if i % 3 != 1:
            windows(c, x - 6, f[x] - 5, 4, 4, GLOW, False)
        if i % 4 == 0:
            windows(c, x + 5, f[x] - 5, 4, 4, GLOW, False)
    m = c.Y > (np.array(f)[None, :] + 2)
    layer(c, m, V)
    fog(c, [R[3], R[4]], 196, 250, .7)
    N = hx("070912", "0a0d19", "101526", "3b4e72")  # hilltop and dead tree
    X = np.arange(w)
    top = 236 - 66 * np.clip((X - 130) / 190, 0, 1) ** 1.35 + (X > 350) * (X - 350) * .1 + (fractal(1, w, 30, 3, 1, 3)[0] - .5) * 7
    m = c.Y >= top[None, :]
    g = np.random.default_rng(28)
    tx, ty = 362, top[362]
    L = [((tx - 2, ty + 6), (tx + 2, ty - 26), 9, 6.5), ((tx + 2, ty - 26), (tx - 3, ty - 54), 6.5, 5.2)]
    for q in ((-14, 5), (13, 4), (24, 9), (-24, 12)):
        L.append(((tx, ty - 5), (tx + q[0], ty + q[1]), 4, 1.5))
    L += limbs(g, tx - 3, ty - 50, -2.5, 46, 4.6, 4, .6, .03, .4) + limbs(g, tx - 3, ty - 54, -1.5, 44, 4.6, 4, .6, 0, .4) + limbs(g, tx, ty - 34, -.6, 38, 3.8, 4, .6, -.05, .4)
    m |= tree(c, L)
    for x, s, l in ((236, 20, -.25), (262, 27, .18), (292, 22, -.1), (412, 26, .22)):
        m |= cross(c, x, top[x] + 2, s, l)
    for x in range(0, w, 3):
        m |= c.cap((x, top[x] + 2), (x + g.uniform(-2, 2.5), top[x] - g.uniform(1, 5)), .7, .5)
    layer(c, m, N, .7)
    c.image().convert("RGB").save(f"{OUT}/bg/title.png")


def backgrounds():
    os.makedirs(f"{OUT}/bg", exist_ok=True)
    for b, fn in enumerate((bg_barrow, bg_village, bg_wood, bg_fen, bg_crypt, bg_abbey)):
        for i, im in enumerate(fn()):
            (im.convert("RGB") if i == 0 else im).save(f"{OUT}/bg/{b}_{i}.png")
    bg_title()


# ---------------------------------------------------------------- props
STONE = hx("0f111b", "1d2130", "323849", "4d5567", "737d8c", "a2abb2", "cdd2cf")
OAKW = hx("120b0f", "281a1c", "43302b", "63493a", "886a4e", "b39570", "d9c39c")
THATCH = hx("1a1115", "32211e", "523626", "7a5533", "a37a45", "cda75f", "efd392")
DAUB = hx("2a2228", "463a3c", "675854", "8c7b6e", "b3a18a", "d3c4a6", "e8dcc0")
PALE = hx("151725", "2a2e42", "474c64", "6a7087", "9196a6", "bcc0c4", "e6e3d8")
IRON = hx("08090f", "151824", "272d3d", "404a5c", "66738a", "98a7b8")
BRONZE = hx("150d10", "2e1c17", "56351f", "87592a", "b98440", "e2b866", "fbe6a6")
LEAF = hx("081014", "0f1f24", "1a3334", "294b46", "406a58", "648f6c")
GLASSW = hx("5a2413", "b05a22", "eb9a3c", "ffcf6e", "fff0b4")


def bev(c, m, ramp, base=3.0, tex=1.0, d=.35, top=1.5, side=.8):
    """Fill a mask as a lit solid: bright upper and left lip, shaded right and lower lip."""
    t = base + (c.n - .5) * 2.4 * tex
    t = t + np.where(c.rim(m, 0, 1), top, 0) + np.where(c.rim(m, 1, 0), side, 0)
    t = t - np.where(c.rim(m, -1, 0), 1.1, 0) - np.where(c.rim(m, 0, -1), 1.1, 0)
    # contact shadow on whatever is already behind this part
    e = (c.sh(m, 1, 0) | c.sh(m, -1, 0) | c.sh(m, 0, 1)) & ~m & c.a
    c.rgb[e] = (c.rgb[e] * .5).astype(np.uint8)
    return c.fill(m, ramp, t, d)


def drum(c, m, ramp, cx, r, base=3.0, tex=.6):
    """Cylinder shading around x = cx."""
    q = (c.X + .5 - cx) / r
    return c.fill(m, ramp, base + 1.4 - (q + .35) ** 2 * 2.6 + (c.n - .5) * 2 * tex, .4)


def masonry(c, m, ramp, bw, bh, base=3.0, seed=0, joint=1.7):
    row = c.Y // bh
    x = c.X + (row % 2) * (bw // 2)
    v = np.random.default_rng(seed).uniform(-.8, .8, 997)[(row * 31 + x // bw) % 997]
    g = (c.Y % bh == bh - 1) | (x % bw == bw - 1)
    t = base + v + (c.n - .5) * 1.2 + np.where(c.Y % bh == 0, .9, 0) - g * joint
    return c.fill(m, ramp, t, .3)


def boards(c, m, ramp, w=5, base=3.0, vert=True, off=0):
    k = (c.X if vert else c.Y) + off
    g = pnoise(c.h, c.w, 2.4, 9, .2 if vert else 5)
    v = np.random.default_rng(3).uniform(-.5, .5, 97)[(k // w) % 97]
    return c.fill(m, ramp, base + v + (g - .5) * 3 + (k % w == 0) * .9 - (k % w == w - 1) * 1.9, .3)


def thatch(c, m, y0, step=9, base=3.2, seed=0, ramp=THATCH):
    """Combed straw in overlapping courses."""
    comb = np.random.default_rng(seed).random((c.h, c.w))
    comb = (comb + np.roll(comb, 1, 0) + np.roll(comb, 2, 0)) / 3
    wob = (pnoise(c.h, c.w, 6, seed)[0] * 5).astype(int)[None, :]
    k = (c.Y - y0 + wob) % step
    t = base + 1.2 - k / step * 1.9 + (comb - .5) * 4.4 - (k == step - 1) * 1.2
    t += np.where(c.rim(m, 0, 1), 1.3, 0) - np.where(c.rim(m, 0, -1), 1.4, 0)
    return c.fill(m, ramp, t, .3)


def beam(c, a, b, r=1.6, ramp=OAKW, base=2.2):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    ux, uy = -dy / n * r, dx / n * r
    return bev(c, c.poly([(a[0] + ux, a[1] + uy), (b[0] + ux, b[1] + uy), (b[0] - ux, b[1] - uy), (a[0] - ux, a[1] - uy)]), ramp, base, .8)


def pane(c, x, y, w, h, frame=OAKW, lit=True):
    """Leaded casement."""
    bev(c, c.rect(x - 2, y - 2, w + 4, h + 4), frame, 2.4, .4)
    m = c.rect(x, y, w, h)
    if lit:
        q = np.hypot((c.X - x - w * .45) / w, (c.Y - y - h * .65) / h)
        c.fill(m, GLASSW, 3.6 - q * 3.4, .6)
    else:
        c.fill(m, RAMP["blue"], .8 + (c.X - x + c.Y - y < 5) * 1.0, .4)
    c.fill(m & (((c.X - x + c.Y - y) % 4 == 3) | ((c.X - x - c.Y + y) % 4 == 3)), OAKW, 1)
    c.fill(c.rect(x - 3, y + h + 2, w + 6, 1), frame, 4)


def door(c, x, y, w, h, arch=False, ramp=OAKW, base=2.6):
    m = c.arch(x + w / 2, y + w * .5, w / 2, y + h, 1.0) if arch else c.rect(x, y, w, h)
    boards(c, m, ramp, 4, base, True, -x)
    for q in (.24, .72):
        c.fill(m & (np.abs(c.Y - y - h * q) < 1) & (c.X < x + w * .8), IRON, 3)
    c.fill(c.ell(x + w * .8, y + h * .55, 1.3), BRONZE, 5)
    return m


def fin(c, rimk=.3, outline=OUTLINE):
    top = c.rim(c.a, 0, 1)
    warm = (c.rgb[..., 0] > 200)
    top &= ~warm
    c.rgb[top] = (c.rgb[top] * (1 - rimk) + np.array((150, 178, 210)) * rimk).astype(np.uint8)
    return c.image(outline)


LIT = {tuple(c) for c in GLASSW[1:] + RAMP["ember"][1:] + [RAMP["gold"][3]]}
NIGHT = dict(prop_house_a=.62, prop_house_b=.62, prop_mill=.6, prop_wheel=.66, prop_lychgate=.66, prop_pillar=.6, prop_window=.86, prop_yew=.72,
             prop_oak_a=.86, prop_oak_b=.86, prop_deadtree=.78, prop_shrine_lit=1, prop_lantern=.8, prop_altar=.74, prop_tomb=.72, prop_statue=.76, prop_well=.68, prop_cart=.68,
             prop_sheepfold=.7, prop_skullpile=.74, prop_candles=.92, prop_chandelier=.95, prop_bell=.8, prop_charm=.92, prop_boat=.7, prop_reeds=.75)


def night(im, k, tint=(.93, .97, 1.13)):
    """Sink scenery into moonlight so the cast stays the brightest thing; flames and lit panes keep their heat."""
    a = np.array(im).astype(float)
    code = np.array(im)[..., :3].astype(int) @ np.array((65536, 256, 1))
    lit = np.isin(code, [r * 65536 + g * 256 + b for r, g, b in LIT])
    g = a[..., :3].mean(-1, keepdims=True)
    c = ((a[..., :3] * .8 + g * .2) * k * np.array(tint))
    a[..., :3] = np.where(lit[..., None], a[..., :3], np.maximum(c, np.array(OUTLINE)))
    a[a[..., 3] == 0] = 0
    return arr(a.clip(0, 255).astype(np.uint8))


def keep(name, frames, anchor=None, hold=8):
    frames = frames if isinstance(frames, list) else [frames]
    k = NIGHT.get(name, .76)
    if k < 1:
        warm = name in ("prop_candles", "prop_chandelier", "prop_charm", "prop_skullpile", "prop_altar", "prop_bell", "prop_lantern")
        frames = [night(f, k, (1.06, 1, .94)) if warm else night(f, k) for f in frames]
    w, h = frames[0].size
    save_sprite(name, frames, anchor or (w // 2, h - 2), hold)


def moss(c, m, k=.62, ramp=None):
    """Moss settles on the tops of old things."""
    r = ramp or LEAF
    t = c.rim(m, 0, 1) | c.sh(c.rim(m, 0, 1), 0, 1) & m
    c.fill(t & (c.n > k), r, 4, .8)


def flame(c, x, y, k, s=1.0):
    """Candle flame, k = frame."""
    dx = (0, .6, 0, -.6)[k % 4] * s
    h = (4.6, 5.4, 4.0, 5.0)[k % 4] * s
    c.fill(c.poly([(x - 1.5 * s, y), (x + dx, y - h), (x + 1.5 * s, y), (x, y + 1.2 * s)]) | c.ell(x, y - .6 * s, 1.5 * s, 1.5 * s), RAMP["ember"], 2)
    c.fill(c.ell(x, y - .8 * s, .8 * s, 1.5 * s), RAMP["ember"], 4)
    c.dot(x, y - 1, RAMP["ember"][4])


def candle(c, x, y, h, k=None, w=2):
    m = c.rect(x - w / 2, y - h, w, h)
    c.fill(m, RAMP["bone"], 3.3 - (c.X > x - .5) * 1.0)
    c.fill(c.rim(m, 0, 1), RAMP["bone"], 4)
    if k is not None:
        flame(c, x, y - h - 1.5, k, .75 if w < 3 else 1)


def props_barrow():
    for name, ring, lean, sd, w, h in (("prop_cross_a", False, -.12, 3, 34, 46), ("prop_cross_b", True, .17, 6, 40, 52)):
        c = Can(w, h, seed=sd)
        base = c.poly([(w / 2 - 11, h), (w / 2 - 8, h - 6), (w / 2 + 7, h - 7), (w / 2 + 11, h)])
        m = cross(c, w / 2, h - 5, h - 11, lean, ring)
        m |= c.sh(m, 1, 0)
        bev(c, m, STONE, 3.2, 1.3)
        c.fill(m & (np.abs(c.n - .5) < .012), STONE, 1)
        bev(c, base, STONE, 2.4, 1.2)
        moss(c, m | base, .55)
        keep(name, fin(c))

    c = Can(76, 40, seed=9)
    bev(c, c.poly([(16, 38), (15, 15), (19, 9), (27, 8), (32, 13), (32, 38)]), STONE, 3.0, 1.2)
    for y in (16, 20, 24):
        c.fill(c.rect(19, y, 9, 1) & (c.fine < .75), STONE, 1)
    pit = c.poly([(10, 40), (14, 30), (50, 30), (55, 40)])
    earth = c.poly([(44, 40), (50, 27), (57, 21), (64, 22), (71, 31), (75, 40)]) | c.poly([(2, 40), (6, 32), (12, 30), (17, 34), (20, 40)])
    lid = c.poly([(25, 33), (47, 14), (52, 18), (31, 37)])
    c.fill(pit, BODY[0], 0)
    boards(c, lid, OAKW, 5, 3, False)
    c.fill(c.rim(lid, 0, 1), OAKW, 5)
    t = 3.4 + (c.n - .5) * 5 - (c.Y - 20) * .05
    c.fill(earth, BODY[0], t, .5)
    c.fill(c.rim(earth, 0, 1), BODY[0], 6, .6)
    beam(c, (60, 24), (67, 2), 1.0, OAKW, 3.5)
    bev(c, c.rect(64, 0, 7, 2), OAKW, 4)
    c.fill(c.poly([(13, 32), (52, 32), (52, 34), (13, 34)]) & (c.fine < .7) & ~earth, BODY[0], 4)
    for x, y in ((57, 32), (66, 30), (9, 35)):
        c.fill(c.rect(x, y, 3, 2), RAMP["bone"], 3)
    keep("prop_grave_open", fin(c))

    c = Can(76, 92, seed=4)
    for a, b, r0, r1 in (((36, 92), (38, 60), 6, 4), ((38, 70), (28, 48), 3, 2), ((39, 66), (50, 44), 3, 2), ((36, 88), (27, 92), 3, 1.5), ((38, 88), (47, 92), 3, 1.5)):
        bev(c, c.cap(a, b, r0, r1), OAKW, 1.8, 1.2)
    g = np.random.default_rng(8)
    clumps = []
    for i in range(120):
        t = g.random()
        w = 29 * (1 - t) ** .75 * min(1, .6 + t * 3)
        q = g.uniform(-1, 1)
        clumps.append((70 - t * 62 + abs(q) * 6, 38 + q * w + 3 * math.sin(t * 6), g.uniform(3.2, 6)))
    for y, x, r in sorted(clumps, reverse=True):
        m = c.ell(x, y, r * 1.25, r)
        t = 2.5 - (c.Y - y) / r * 1.5 - (c.X - x) / r * .7 + (c.fine - .5) * 2.0
        c.fill(m & (c.fine < .985), LEAF, t, .3)
    for x, y in ((24, 60), (46, 52), (58, 58), (33, 40), (40, 24)):
        c.dot(x, y, RAMP["red"][3])
    keep("prop_yew", fin(c, .2))

    c = Can(72, 70, seed=12)
    bev(c, c.rect(7, 60, 13, 10) | c.rect(52, 60, 13, 10), STONE, 3, 1)
    for x in (13, 58):
        bev(c, c.rect(x - 2, 26, 5, 35), OAKW, 3, .8)
    for a, b in (((15, 42), (25, 29)), ((57, 42), (47, 29))):
        beam(c, a, b, 1.3)
    bev(c, c.rect(8, 26, 56, 4), OAKW, 3, .8)
    for i in range(6):  # half-open wicket
        bev(c, c.rect(18 + i * 4, 46 - i % 2, 2, 23), OAKW, 2.8, .6)
    bev(c, c.rect(17, 50, 24, 2) | c.rect(17, 62, 24, 2), OAKW, 3.2, .6)
    m = c.poly([(1, 28), (17, 7), (55, 7), (71, 28)])
    thatch(c, m, 6, 8, 3.0, 5)
    bev(c, c.rect(15, 6, 42, 3), THATCH, 4)
    moss(c, m, .5)
    bev(c, c.rect(35, 0, 2, 8) | c.rect(32, 2, 8, 2), STONE, 4)
    keep("prop_lychgate", fin(c))


def props_village():
    # a: long thatched cottage
    c = Can(116, 96, seed=21)
    wall = c.rect(12, 50, 92, 44)
    c.fill(wall, DAUB, 2.7 + (c.n - .5) * 2.4 - np.clip(60 - c.Y, 0, 9) * .22, .5)
    masonry(c, c.rect(11, 84, 94, 12), STONE, 9, 5, 2.8, 4)
    for x in (12, 34, 58, 80, 101):
        bev(c, c.rect(x, 50, 4, 35), OAKW, 2.2, .8)
    bev(c, c.rect(11, 64, 94, 3), OAKW, 2.4, .8)
    for a, b in (((16, 83), (32, 68)), ((100, 83), (85, 68))):
        beam(c, a, b, 1.5)
    bev(c, c.rect(39, 62, 18, 34), OAKW, 2)
    door(c, 41, 65, 14, 31)
    bev(c, c.rect(37, 93, 22, 3), STONE, 4)
    pane(c, 19, 70, 10, 10)
    pane(c, 65, 70, 12, 10)
    ch = c.rect(78, 3, 12, 26)
    masonry(c, ch, STONE, 6, 4, 3, 2)
    bev(c, c.rect(76, 2, 16, 3), STONE, 4)
    rf = c.poly([(2, 57), (7, 46), (25, 12), (31, 8), (90, 9), (96, 14), (109, 46), (114, 57), (100, 55), (84, 58), (70, 55), (58, 53), (44, 56), (30, 58), (16, 55)])
    thatch(c, rf, 8, 11, 3.0, 11)
    ridge = c.poly([(24, 14), (30, 7), (91, 8), (98, 15), (92, 18), (86, 14), (80, 18), (74, 14), (68, 18), (62, 14), (56, 18), (50, 14), (44, 18), (38, 14), (31, 18)])
    thatch(c, ridge, 6, 14, 4.2, 5)
    moss(c, rf, .62)
    dm = c.poly([(52, 48), (52, 36), (61, 27), (70, 36), (70, 48)])
    c.fill(dm, DAUB, 2.2, .4)
    pane(c, 57, 38, 8, 8)
    thatch(c, c.poly([(46, 42), (60, 23), (63, 23), (77, 42), (71, 42), (61, 30), (52, 42)]), 22, 9, 3.8, 9)
    keep("prop_house_a", fin(c))
    # b: jettied gable end, two storeys
    c = Can(100, 96, seed=22)
    c.fill(c.rect(18, 60, 66, 34), DAUB, 2.4 + (c.n - .5) * 2.2 - np.clip(68 - c.Y, 0, 9) * .28, .5)
    masonry(c, c.rect(17, 82, 68, 14), STONE, 8, 5, 2.8, 8)
    gable = c.poly([(12, 60), (12, 38), (50, 5), (88, 38), (88, 60)])
    c.fill(gable, DAUB, 3.1 + (c.n - .5) * 2.4, .5)
    masonry(c, c.rect(72, 4, 10, 30), STONE, 5, 4, 2.8, 3)
    bev(c, c.rect(70, 3, 14, 3), STONE, 4)
    for x in (18, 81):
        bev(c, c.rect(x, 62, 4, 22), OAKW, 2.2)
    for a, b in (((12, 60), (12, 38)), ((88, 60), (88, 38)), ((50, 58), (50, 12)), ((31, 58), (31, 26)), ((69, 58), (69, 26))):
        beam(c, a, b, 1.7)
    for a, b in (((31, 41), (50, 27)), ((69, 41), (50, 27)), ((14, 57), (29, 43)), ((86, 57), (71, 43))):
        beam(c, a, b, 1.4)
    bev(c, c.rect(10, 41, 80, 3), OAKW, 2.4)
    bev(c, c.rect(8, 58, 84, 5), OAKW, 2.8)
    for x in range(12, 90, 9):
        c.fill(c.rect(x, 60, 3, 3), OAKW, 4)
    pane(c, 35, 46, 11, 9)
    pane(c, 55, 46, 11, 9)
    pane(c, 26, 70, 13, 9)
    bev(c, c.rect(54, 66, 20, 30), OAKW, 2)
    door(c, 56, 69, 16, 27, True)
    bev(c, c.rect(52, 93, 24, 3), STONE, 4)
    roof = c.poly([(2, 46), (47, 2), (53, 2), (98, 46), (89, 48), (50, 12), (11, 48)])
    thatch(c, roof, 0, 10, 3.6, 7)
    moss(c, roof, .6)
    keep("prop_house_b", fin(c))

    c = Can(48, 58, seed=23)
    for x in (9, 37):
        bev(c, c.rect(x - 1, 16, 4, 28), OAKW, 2.8)
    bev(c, c.rect(8, 24, 32, 3), OAKW, 3.4)
    bev(c, c.ell(24, 25, 4, 3), OAKW, 3)
    c.line((24, 28), (24, 33), RAMP["leather"][4])
    bev(c, c.poly([(20, 33), (28, 33), (27, 40), (21, 40)]), OAKW, 3.4)
    c.fill(c.rect(20, 35, 8, 1), IRON, 4)
    m = c.poly([(2, 20), (13, 4), (35, 4), (46, 20)])
    thatch(c, m, 3, 8, 3.2, 3)
    r = c.rect(5, 42, 38, 15)
    masonry(c, r, STONE, 8, 5, 3.6, 5)
    q = (c.X - 20) / 22
    c.rgb[r] = (c.rgb[r] * np.clip(1.08 - q * q * .7, .3, 1.1)[..., None][r]).clip(0, 255).astype(np.uint8)
    bev(c, c.rect(3, 40, 42, 4), STONE, 4.2, 1.2)
    moss(c, r | c.rect(3, 40, 42, 4), .56)
    keep("prop_well", fin(c))

    def wheel(c, x, y, r, n=8):
        bev(c, c.ell(x, y, r) & ~c.ell(x, y, r - 2.6), OAKW, 3)
        for i in range(n):
            a = i * TAU / n + .2
            beam(c, (x, y), (x + math.cos(a) * (r - 2), y + math.sin(a) * (r - 2)), .9, OAKW, 3)
        bev(c, c.ell(x, y, 2.6), IRON, 3)
    c = Can(64, 42, seed=24)
    beam(c, (40, 24), (62, 37), 1.4, OAKW, 3)
    for i, (x, y, r) in enumerate(((14, 11, 6), (23, 8, 7), (33, 10, 7), (41, 13, 5))):
        c.fill(c.ell(x, y, r * 1.3, r), THATCH, 4.4 - (c.Y - y) / r * 1.6 + (c.fine - .5) * 3, .3)
    bed = c.poly([(4, 13), (50, 15), (46, 27), (8, 27)])
    boards(c, bed, OAKW, 5, 3, False, 2)
    c.fill(c.rim(bed, 0, 1), OAKW, 5)
    for x in (8, 26, 44):
        bev(c, c.rect(x, 12, 3, 16), OAKW, 2.4)
    wheel(c, 26, 29, 12)
    keep("prop_cart", fin(c))

    c = Can(52, 84, seed=25)
    bev(c, c.rect(8, 4, 5, 79), OAKW, 2.8, 1.1)
    bev(c, c.rect(4, 6, 40, 4), OAKW, 3, 1.1)
    beam(c, (11, 26), (26, 9), 1.5)
    bev(c, c.poly([(2, 84), (6, 77), (15, 77), (20, 84)]), STONE, 2.6, 1.2)
    for y in range(10, 18):
        c.dot(37 + (y % 4 == 0), y, IRON[4])
    f = Fig(52, 84)  # the occupant
    f.chain([(37, 34), (36, 46)], [3.2, 2.4], "bone", shade=-.1).ell((38, 28), (4, 4.4), 14, "bone")
    f.chain([(34, 34), (31, 42), (34, 49)], [1.2, 1, .9], "bone").chain([(41, 34), (43, 42), (40, 50)], [1.2, 1, .9], "bone")
    f.poly([(32, 38), (42, 38), (43, 52), (39, 50), (36, 54), (32, 50)], "cloak")
    f.chain([(35, 52), (34, 60)], [1.2, 1], "bone").chain([(39, 52), (41, 60)], [1.2, 1], "bone")
    f.px(37, 28, OUTLINE).px(40, 28, OUTLINE).px(38, 31, OUTLINE).px(40, 31, OUTLINE)
    im = np.array(f.render())
    m = im[..., 3] > 0
    c.rgb[m], c.a[m] = im[..., :3][m], True
    for y in (22, 36, 50, 62):
        w = 5 if y == 22 else 9
        c.line((37 - w, y), (37 + w, y), IRON[4]); c.line((37 - w, y + 1), (37 + w, y + 1), IRON[2])
    for x in (-9, -3, 3, 9):
        c.line((37 + x * .3, 17), (37 + x, 26), IRON[4]); c.line((37 + x, 26), (37 + x, 62), IRON[3 if x > 0 else 4])
    c.line((37, 63), (37, 66), IRON[3])
    keep("prop_gibbet", fin(c, .2))

    fr = []
    for k in range(2):
        c = Can(28, 56, seed=26)
        bev(c, c.rect(8, 8, 3, 47), OAKW, 3)
        bev(c, c.rect(6, 10, 15, 2), OAKW, 3.4)
        beam(c, (10, 19), (16, 12), .9)
        bev(c, c.poly([(4, 56), (7, 51), (13, 51), (16, 56)]), STONE, 3)
        c.dot(18, 12, IRON[4]); c.dot(18, 13, IRON[3])
        bev(c, c.poly([(14, 18), (18, 13.5), (19, 13.5), (23, 18)]), IRON, 3)
        c.fill(c.rect(15, 18, 7, 9), GLASSW, 2.4 - k * .6 - np.hypot(c.X - 18, c.Y - 23) * .25 + .8, .5)
        flame(c, 18.5, 24.5, k, .9)
        for x in (14, 22):
            c.line((x, 18), (x, 27), IRON[3])
        bev(c, c.rect(13, 27, 11, 2), IRON, 3)
        fr.append(fin(c))
    keep("prop_lantern", fr, (9, 54), 9)

    c = Can(38, 44, seed=27)
    bev(c, c.rect(17, 6, 4, 37), OAKW, 3)
    b = c.poly([(3, 9), (30, 8), (36, 13), (30, 19), (3, 18)])
    boards(c, b, OAKW, 5, 3.6, False, 1)
    bev(c, c.rim(b, 0, 1) | c.rim(b, 0, -1), OAKW, 3.6)
    stamp_c(c, 8, 10, ["1..1.......", "111111...1.", "1111111111.", ".1..1..1..."], [OAKW[1], OAKW[1]])
    b = c.poly([(8, 22), (33, 21), (33, 29), (8, 30), (3, 26)])
    boards(c, b, OAKW, 5, 3.0, False)
    c.fill(c.rim(b, 0, 1), OAKW, 5)
    stamp_c(c, 14, 23, ["...1...", "...1...", ".11111.", "...1...", "...1..."], [OAKW[1], OAKW[1]])
    bev(c, c.poly([(11, 44), (15, 40), (23, 40), (27, 44)]), BODY[0], 4)
    keep("prop_sign", fin(c))

    c = Can(84, 44, seed=28)  # wattle fold with a lean-to and a very small lamb-shaped absence
    thatch_m = c.poly([(40, 18), (50, 4), (78, 6), (82, 20)])
    c.fill(c.rect(44, 16, 34, 27), BODY[1], 0)
    for x in (43, 76):
        bev(c, c.rect(x, 15, 3, 28), OAKW, 2.6)
    f = Fig(84, 44)
    f.ell((60, 33), (8, 5.5), 0, "linen", fur=1.1).ell((68, 29), (3.4, 2.6), 24, "cloak").chain([(55, 37), (55, 42)], [1.2, 1], "cloak").chain([(64, 37), (64, 42)], [1.2, 1], "cloak")
    f.px(69, 28, (240, 220, 160))
    im = np.array(f.render())
    m = im[..., 3] > 0
    c.rgb[m] = im[..., :3][m]; c.a |= m
    thatch(c, thatch_m, 4, 8, 3.2, 4)
    for x in range(3, 82, 9):
        bev(c, c.rect(x, 22 + (x * 5) % 4, 2, 21), OAKW, 3)
    for y in (27, 31, 35, 39):
        for x in range(2, 82):
            if x in range(50, 73) and y < 34:
                continue
            up = ((x // 9) + (y // 4)) % 2
            c.dot(x, y + (1 if up else 0), OAKW[4 if up else 2]); c.dot(x, y + 1 + (1 if up else 0), OAKW[2 if up else 1])
    keep("prop_sheepfold", fin(c))


def stamp_c(c, x, y, rows, ramp):
    pal = _pal(ramp)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if pal[ch]:
                c.dot(x + i, y + j, pal[ch])


def fit(L, w, h, cx, top=4, side=4, floor=None):
    """Squeeze branch coordinates so the crown stays inside the canvas."""
    pts = [q for l in L for q in l[:2]]
    base = max(q[1] for q in pts) if floor is None else floor
    lo, hi, up = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts)
    kl, kr = min(1, (cx - side) / max(1, cx - lo)), min(1, (w - side - cx) / max(1, hi - cx))
    ky = min(1, (base - top) / (base - up))
    F = lambda q: (cx + (q[0] - cx) * (kl if q[0] < cx else kr), base - (base - q[1]) * ky if q[1] < base else q[1])
    return [(F(a), F(b), r0, r1) for a, b, r0, r1 in L]


def figtree(w, h, seed, L, ramp):
    f = Fig(w, h, seed)
    for a, b, r0, r1 in sorted(L, key=lambda q: q[2]):
        f.cap(a, b, max(.7, r0), max(.6, r1), ramp, shade=-.06, fur=min(.5, r0 * .12), dither=.8, seam=r0 > 2)
    return f


BARK = hx("08080f", "13131c", "221f29", "372f36", "534846", "766a60")


def props_wood():
    for name, sd, w, h, r in (("prop_oak_a", 6, 118, 134, 13), ("prop_oak_b", 19, 112, 130, 11)):
        g = np.random.default_rng(sd)
        cx = w * .5
        s = 1 if name.endswith("a") else -1
        A, B, C_ = (cx - 2 * s, h - 2), (cx + 3 * s, h - 30), (cx - 3 * s, h - 60)
        L = [(A, B, r * 1.05, r * .85), (B, C_, r * .85, r * .72)]
        for q, e, rr in ((-1, 5, .55), (1, 4, .55), (-1.75, 7, .34), (1.7, 7, .36)):
            L += [((cx + q * r * .5, h - 14), (cx + q * r * 1.2, h - e), r * rr, r * rr * .7), ((cx + q * r * 1.2, h - e), (cx + q * r * 2.0, h - 1), r * rr * .7, 1.2)]
        L += limbs(g, *C_, -math.pi / 2 - .75 * s, 50, r * .55, 3, .6, .02 * s, .42)
        L += limbs(g, *C_, -math.pi / 2 + .5 * s, 52, r * .6, 3, .6, 0, .42)
        L += limbs(g, *B, -math.pi / 2 + 1.2 * s, 40, r * .4, 2, .6, -.12 * s, .4)
        L = fit(L, w, h, cx, 5, 6, h - 30)
        f = figtree(w, h, sd, L, BARK)
        c = Can(w, h, seed=sd)
        im = np.array(f.render(outline=None, rimk=.25))
        c.a = im[..., 3] > 0
        c.rgb = im[..., :3].copy()
        trunk_m = c.a & (c.Y > h - 66)
        rid = ((c.X + (pnoise(h, w, 8, sd, .25) * 16)).astype(int) % 5 == 0) & trunk_m & (c.fine < .72)
        c.rgb[rid] = (c.rgb[rid] * .45).astype(np.uint8)
        hx_, hy = cx + 1 * s, h - 40  # hollow
        c.fill(c.ell(hx_, hy, 5, 7), BARK, 4)
        c.fill(c.ell(hx_ + .5, hy + .5, 3.8, 5.8), BARK, 0)
        if s < 0:
            c.dot(hx_ - 1, hy, RAMP["gold"][3]); c.dot(hx_ + 2, hy, RAMP["gold"][3])
        ends = [b for a, b, r0, r1 in L if r1 < 1.4 and b[1] < h - 40]
        for i in g.permutation(len(ends))[:18]:  # last leaves
            x, y = ends[i]
            for _ in range(7):
                c.fill(c.ell(x + g.normal(0, 4), y + g.normal(0, 2.4), g.uniform(1, 2.6), g.uniform(.9, 1.7)), LEAF, g.uniform(2, 4.4))
        r_ = (c.rim(c.a, 0, 1) | c.rim(c.a, 0, 2)) & (c.Y > h - 34) & (c.n > .45)
        c.fill(r_, LEAF, 4, .8)
        keep(name, fin(c, .15))

    fr = []
    for k in range(2):
        c = Can(24, 40, seed=31)
        o = k * 1
        for y in range(0, 9):
            c.dot(12 + o * y / 12, y, RAMP["leather"][3])
        B_ = RAMP["bone"]
        beam(c, (3 + o, 10 + o), (21 + o, 9), 1.1, B_, 3)
        beam(c, (6 + o, 5), (18 + o, 14), 1.0, B_, 2.6)
        for x, n in ((4, 9), (20, 7)):
            for y in range(10, 10 + n):
                c.dot(x + o * (1 + y / 14), y, RAMP["leather"][2])
            c.fill(c.poly([(x - 1 + 2 * o, 10 + n), (x + 2 + 2 * o, 10 + n), (x + .6 + 2 * o, 17 + n)]), B_, 3)
        for y in range(12, 17):
            c.dot(12 + o * 1.4, y, RAMP["leather"][2])
        sk = c.ell(12.5 + o * 2, 20, 4.6, 4.2) | c.poly([(9.5 + o * 2, 21), (15.5 + o * 2, 21), (14 + o * 2, 30), (11 + o * 2, 30)])
        bev(c, sk, B_, 3, .6)
        for x in (-2, 2):
            c.fill(c.ell(12.5 + o * 2 + x, 21, 1.3), B_, 0); c.dot(12 + o * 2 + x, 21, OUTLINE)
        for x in (-3, 3):
            c.line((12 + o * 2 + x, 17), (12 + o * 2 + x * 2.4, 12), B_[4])
        for x, l in ((9, 36), (13, 39), (16, 35)):
            c.line((x + o * 2.4, 30), (x + o * 3, l), RAMP["red"][3 if x == 13 else 2])
        fr.append(fin(c, 0))
    keep("prop_charm", fr, (12, 0), 28)

    c = Can(42, 62, seed=33)
    m = c.poly([(6, 62), (5, 34), (9, 14), (15, 4), (24, 2), (32, 9), (36, 26), (37, 62)])
    bev(c, m, STONE, 3.4, .9, .4)
    c.fill(m & (np.abs(c.n - .47) < .012) & (c.Y > 34), STONE, 1)
    wolf = ["...1.........1...", "..111.......111..", "..1111.....1111..", "..11.11...11.11..", "..11..11111..11..", "..1.........  .1..".replace(" ", ""), ".11..1.....1..11.", ".1...11...11...1.", ".11...1...1...11.", "..11.........11..",
            "...11..111..11...", "....1..111..1....", "....11..1..11....", ".....1.1.1.1.....", ".....11...11.....", "......11111......"]
    stamp_c(c, 12, 14, wolf, [STONE[1], STONE[1]])
    for y in range(14, 32):  # carved lower lip catches light
        for x in range(8, 34):
            if tuple(c.rgb[y, x]) == STONE[1] and tuple(c.rgb[y + 1, x + 1]) != STONE[1] and m[y + 1, x + 1]:
                c.rgb[y + 1, x + 1] = STONE[5]
    for q in range(9):  # spiral below
        a = q * .8
        c.dot(20 + math.cos(a) * q * .75, 42 + math.sin(a) * q * .7, STONE[1])
        c.dot(20 + math.cos(a + .4) * (q + .5) * .75, 42 + math.sin(a + .4) * (q + .5) * .7, STONE[1])
    moss(c, m, .5)
    for x in range(4, 40):
        n = [2, 4, 3, 5, 1, 3, 6, 2][x % 8]
        for y in range(62 - n, 62):
            c.dot(x, y, LEAF[3 if y > 58 else 5])
    keep("prop_standing_stone", fin(c))

    c = Can(44, 30, seed=34)
    for a, b, r0, r1 in (((14, 22), (3, 29), 4, 1.5), ((30, 22), (42, 29), 4, 1.5), ((22, 24), (24, 30), 5, 3)):
        bev(c, c.cap(a, b, r0, r1), BARK, 3.0, 1)
    m = c.poly([(11, 9), (33, 9), (35, 28), (9, 28)])
    drum(c, m, BARK, 22, 13, 3.4, 1.4)
    c.fill(m & ((c.X + (c.n * 6).astype(int)) % 4 == 0) & (c.fine < .8), BARK, 1)
    t = c.ell(22, 9, 11.4, 4.6)
    d = np.hypot((c.X - 21) / 11.4, (c.Y - 8.6) / 4.6)
    c.fill(t, OAKW, 5.2 - ((d * 5).astype(int) % 2) * 1.4 - (d > .86) * 2, .3)
    c.line((21, 9), (30, 11), OAKW[2])
    bev(c, c.poly([(28, 8), (31, 0), (34, 2), (33, 10)]), OAKW, 4)
    moss(c, m, .5)
    stamp_c(c, 4, 20, ["..tt..", ".tstt.", "rrrrrr", "..dc..", "..dc.."], BARK)
    keep("prop_stump", fin(c))

    g = np.random.default_rng(77)
    L = [((40, 98), (43, 70), 6.5, 5), ((43, 70), (38, 48), 5, 4), ((38, 96), (28, 99), 3.5, 1.2), ((42, 96), (54, 99), 3.5, 1.2)]
    L += limbs(g, 38, 48, -2.2, 34, 3.2, 3, .6, .03, .45) + limbs(g, 38, 49, -1.1, 40, 3.4, 3, .6, 0, .45) + limbs(g, 43, 68, -.35, 28, 2.4, 2, .6, -.06, .4)
    L = fit(L, 84, 100, 40, 4, 4, 98)
    im = figtree(84, 100, 3, L, hx("0b0c12", "1a1a24", "302c36", "4d4549", "766a63", "a3978a")).render(rimk=.3)
    keep("prop_deadtree", im, (40, 98))


def props_fen():
    fr = []
    for k in range(2):
        c = Can(44, 50, seed=41)
        g = np.random.default_rng(6)
        R_ = hx("10191a", "1f302b", "35493a", "56684a", "84905c", "bfc086")
        for i in range(24):
            x = g.uniform(6, 38)
            h, ln = g.uniform(16, 42), g.uniform(-4, 4) + (k * 2.4 - 1.2)
            t = g.uniform(1.6, 4.4)
            mid = (x + ln * .25, 49 - h * .5)
            c.fill(c.cap((x, 50), mid, .95, .8) | c.cap(mid, (x + ln, 49 - h), .8, .5), R_, t, .5)
            if i % 4 == 0:
                q = (x + ln, 49 - h)
                bev(c, c.cap((q[0], q[1] + 1), (q[0] + ln * .1, q[1] - 7), 1.7, 1.5), RAMP["leather"], 3, .5)
                c.line((q[0] + ln * .1, q[1] - 7), (q[0] + ln * .12, max(0, q[1] - 10)), R_[4])
        fr.append(fin(c, 0))
    keep("prop_reeds", fr, None, 30)

    c = Can(72, 28, seed=42)
    beam(c, (10, 2), (46, 14), 1.0, OAKW, 3.6)
    bev(c, c.ell(9, 2, 5, 2.2), OAKW, 3.8)
    c.fill(c.poly([(2, 8), (12, 12), (56, 12), (70, 6), (66, 14), (8, 15)]), OAKW, 1)
    hull = c.poly([(1, 7), (12, 13), (34, 14.5), (56, 13), (71, 5), (66, 17), (58, 25), (14, 26), (6, 18)])
    q = (c.Y - np.interp(c.X, (1, 12, 34, 56, 71), (7, 13, 14.5, 13, 5)))
    g_ = pnoise(28, 72, 2.4, 9, 5)
    c.fill(hull, OAKW, 4.2 - q * .13 + (g_ - .5) * 2.6 - (q.astype(int) % 4 == 3) * 1.8, .3)
    c.fill(hull & (q < 1.3), OAKW, 6)
    c.fill(c.poly([(40, 19), (47, 18), (46, 23), (41, 23)]), OAKW, 0)
    for x in (18, 32, 52):
        bev(c, c.rect(x, 14, 2, 11), OAKW, 3)
    c.fill(hull & (c.Y > 21) & (c.n > .5), LEAF, 3.4, .8)
    c.line((66, 9), (71, 18), RAMP["leather"][4])
    keep("prop_boat", fin(c))

    c = Can(136, 144, seed=43)
    masonry(c, c.poly([(22, 144), (24, 92), (98, 92), (100, 144)]), STONE, 11, 6, 2.8, 4)
    masonry(c, c.rect(98, 104, 32, 40), STONE, 10, 6, 2.4, 6)
    up = c.rect(20, 50, 82, 46)
    boards(c, up, OAKW, 6, 2.4, False, 3)
    for x in (20, 46, 72, 98):
        bev(c, c.rect(x, 50, 4, 46), OAKW, 3)
    bev(c, c.rect(17, 92, 88, 4), OAKW, 3.4)
    bev(c, c.rect(17, 50, 88, 3), OAKW, 3)
    roof = c.poly([(8, 56), (32, 12), (40, 6), (82, 7), (90, 13), (114, 56), (100, 53), (84, 57), (64, 53), (44, 57), (26, 53)])
    thatch(c, roof, 6, 11, 2.7, 21)
    moss(c, roof, .5)
    hole = c.poly([(74, 26), (80, 22), (86, 27), (88, 36), (80, 39), (75, 34)])
    c.fill(hole, BODY[3], 0)
    for a, b in (((74, 30), (88, 30)), ((80, 22), (82, 39))):
        beam(c, a, b, .9)
    r2 = c.poly([(94, 108), (102, 84), (126, 84), (135, 108), (122, 105), (108, 109)])
    thatch(c, r2, 84, 9, 2.5, 3)
    moss(c, r2, .5)
    hoist = c.poly([(50, 36), (50, 26), (60, 16), (70, 26), (70, 36)])
    boards(c, hoist, OAKW, 5, 2.2)
    c.fill(c.rect(55, 27, 10, 9), BODY[3], 0)
    beam(c, (46, 28), (60, 14), 1.6, OAKW, 3.6); beam(c, (60, 14), (74, 28), 1.6, OAKW, 3)
    bev(c, c.rect(58, 20, 4, 3), OAKW, 4)
    pane(c, 30, 64, 11, 12)
    pane(c, 80, 64, 11, 12, lit=False)
    pane(c, 108, 116, 10, 9)
    bev(c, c.rect(53, 108, 22, 36), OAKW, 2)
    door(c, 55, 110, 18, 34, True)
    bev(c, c.rect(50, 141, 28, 3), STONE, 4)
    bev(c, c.ell(27, 116, 5), IRON, 3)  # axle boss: hang prop_wheel here
    for x in range(20, 132):
        if (x * 7) % 5 == 0:
            for y in range(136 - (x * 13) % 9, 144):
                c.dot(x, y, LEAF[4 if y < 140 else 3])
    keep("prop_mill", fin(c))

    fr = []
    n = 12
    for k in range(6):
        c = Can(76, 76, seed=44)
        a0 = k / 6 * TAU / n
        o = 38
        for i in range(n):
            a = a0 + i * TAU / n
            ca, sa = math.cos(a), math.sin(a)
            P = lambda r, t: (o + ca * r - sa * t, o + sa * r + ca * t)
            bev(c, c.poly([P(27, -1.4), P(36.5, -1.4), P(36.5, 1.4), P(27, 1.4)]) | c.poly([P(34, -5), P(36.5, -5), P(36.5, 1), P(34, 1)]), OAKW, 3.4, .5)
            if i % 2 == 0 or n == 12:
                beam(c, P(4, 0), P(29, 0), 1.3, OAKW, 3)
        for r0, r1 in ((31, 28), (17, 15)):
            m = c.ell(o, o, r0) & ~c.ell(o, o, r1)
            t = 3 - (c.Y - o) / r0 * 1.2 + (c.X < o) * .3
            e = (c.sh(m, 0, 1) | c.sh(m, 1, 0)) & ~m & c.a
            c.rgb[e] = (c.rgb[e] * .5).astype(np.uint8)
            c.fill(m, OAKW, t, .4)
            c.fill(c.rim(m, 0, 1), OAKW, 5, .5)
        bev(c, c.ell(o, o, 5), IRON, 3)
        c.fill(c.ell(o, o, 1.6), IRON, 5)
        ang = np.arctan2(c.Y + .5 - o, c.X + .5 - o) - a0
        rr = np.hypot(c.Y + .5 - o, c.X + .5 - o)
        wet = c.a & (rr > 27) & (np.sin(ang * n) > .3)
        c.fill(wet & (bayer(76, 76) > .2), LEAF, 4)
        fr.append(fin(c, .15))
    keep("prop_wheel", fr, (38, 38), 7)


def skull_big(c, x, y, r, flip=1, base=3.2):
    B_ = RAMP["bone"]
    m = c.ell(x, y, r, r * .92) | c.rect(x - r * .55, y + r * .4, r * 1.1, r * .75)
    bev(c, m, B_, base - .4, .5)
    for q in (-.42, .42):
        c.fill(c.ell(x + q * r + .3 * flip, y + r * .12, r * .27, r * .3), B_, 0)
    c.dot(x + .4 * flip, y + r * .5, B_[0])
    for q in range(int(-r * .5), int(r * .5) + 1, 2):
        c.dot(x + q, y + r * 1.0, B_[1])


def props_crypt():
    c = Can(80, 46, seed=51)
    bev(c, c.rect(4, 38, 72, 8), PALE, 3, 1)
    body = c.rect(8, 20, 64, 19)
    bev(c, body, PALE, 2.6, 1.2)
    for i in range(5):
        x = 14.5 + i * 12.6
        c.fill(c.arch(x, 28, 4.6, 38, 1.2), PALE, 4)
        c.fill(c.arch(x, 28.6, 3.6, 38, 1.2), PALE, 1)
        stamp_c(c, int(x) - 1, 28, [".5.", "555", ".4.", ".4.", "444", "333", "333", "222"], PALE)
    bev(c, c.rect(5, 16, 70, 5), PALE, 4.2, 1)
    f = Fig(80, 46)  # the effigy, hands in prayer
    P7 = PALE
    f.poly([(14, 16), (13, 12), (20, 10), (22, 16)], P7, shade=.1)
    f.chain([(28, 12), (62, 13)], [4.2, 3], P7).ell((22, 10), (4.4, 4), 0, P7, shade=.1).poly([(62, 16), (62, 8), (66, 7), (67, 16)], P7)
    f.chain([(34, 10), (38, 6.5), (41, 4)], [1.7, 1.4, .9], P7, shade=.16)
    f.chain([(30, 11), (60, 13)], [1, .8], P7, shade=-.2)
    im = np.array(f.render(outline=None, rimk=.2))
    m = im[..., 3] > 0
    c.rgb[m] = im[..., :3][m]; c.a |= m
    c.line((21, 11), (23, 11), PALE[1])
    keep("prop_tomb", fin(c))

    c = Can(64, 40, seed=52)
    g = np.random.default_rng(4)
    for n, y in ((7, 35), (6, 28), (4, 21), (2, 14), (1, 7)):
        for i in range(n):
            skull_big(c, 32 + (i - (n - 1) / 2) * 8.6 + g.uniform(-1, 1), y + g.uniform(-1, 1), 4.8, g.choice([-1, 1]), 3.0 + (35 - y) * .025)
    for a, b in (((3, 38), (16, 34)), ((50, 33), (62, 38))):
        bev(c, c.cap(a, b, 1.2) | c.ell(*a, 1.9) | c.ell(*b, 1.9), RAMP["bone"], 3)
    keep("prop_skullpile", fin(c, .15))

    fr = []
    for k in range(4):
        c = Can(36, 34, seed=53)
        bev(c, c.poly([(3, 34), (6, 29), (30, 29), (33, 34)]), RAMP["bone"], 2.4, 1.2)
        for i, (x, h) in enumerate(((8, 9), (13, 17), (18.5, 12), (23, 20), (28, 7))):
            candle(c, x, 30, h, k + i, 3)
        for x, y in ((12, 24), (24, 22), (19, 26)):
            c.line((x, y), (x, y + 5), RAMP["bone"][4])
        fr.append(fin(c, 0))
    keep("prop_candles", fr, None, 7)

    fr = []
    for k in range(2):
        c = Can(64, 48, seed=54)
        for y in range(0, 18):
            c.dot(32 + (y % 4 == 1), y, IRON[4 if y % 2 else 3])
        for x in (8, 56):
            c.line((32, 17), (x, 32), IRON[3]); c.line((32, 18), (x, 33), IRON[1])
        bev(c, c.ell(32, 17, 2.4), IRON, 3)
        ring = c.ell(32, 34, 27, 6) & ~c.ell(32, 33, 22, 3.6)
        bev(c, ring, IRON, 3.0, .4)
        for i, (x, y) in enumerate(((6, 33), (15, 37), (26, 39.5), (38, 39.5), (49, 37), (58, 33))):
            bev(c, c.rect(x - 2, y, 5, 2), IRON, 3.6)
            candle(c, x + .5, y, 6, k * 1 + i, 2)
        bev(c, c.poly([(29, 40), (35, 40), (32, 47)]), IRON, 3)
        fr.append(fin(c, 0))
    keep("prop_chandelier", fr, (32, 0), 9)


def props_abbey():
    c = Can(38, 86, seed=61)
    fr_ = c.arch(19, 24, 17, 84, 1.3)
    bev(c, fr_, PALE, 4, .8)
    bev(c, c.rect(1, 81, 36, 5), PALE, 4.4, .6)
    ins = c.arch(19, 24, 13, 80, 1.3)
    G = [RAMP["blue"][1], RAMP["blue"][2], RAMP["blue"][3], RAMP["blue"][4]]
    cell = ((c.X // 4) * 7 + (c.Y // 5) * 13)
    c.fill(ins, G, 1 + (cell % 5 == 0) * 1.0 + (cell % 7 == 0) - (cell % 3 == 0) * .8)
    c.fill(ins & (cell % 11 == 4), RAMP["red"], 2)
    c.fill(ins & (cell % 13 == 6), RAMP["gold"], 2)
    # a saint holding a lamb, haloed, over a red ground
    c.fill(ins & (c.Y > 58) & (c.Y < 74), RAMP["red"], 1.6 + (cell % 4 == 0) * .9)
    c.fill(c.ell(19, 27, 6), RAMP["gold"], 3); c.fill(c.ell(19, 27, 4.4), RAMP["gold"], 4)
    robe = c.poly([(15, 33), (23, 33), (27, 46), (27, 69), (11, 69), (11, 46)])
    c.fill(robe, RAMP["red"], 2.8 - np.abs(c.X - 17) * .12, .4)
    c.fill(c.poly([(17, 34), (21, 34), (22, 69), (16, 69)]), RAMP["linen"], 3.4, .5)
    c.fill(c.ell(19, 28, 2.8, 3.3), RAMP["skin"], 3)
    c.fill(c.rect(16, 24.5, 6, 2), RAMP["hair"], 2)
    c.dot(18, 28, OUTLINE); c.dot(20, 28, OUTLINE)
    c.fill(c.ell(18, 45, 6, 3.6), RAMP["bone"], 4); c.fill(c.ell(24, 42.5, 2.4, 2.2), RAMP["bone"], 3); c.dot(24, 42, OUTLINE)
    lead = ins & (c.rim(robe, 1, 0) | c.rim(robe, -1, 0) | (c.Y % 11 == 0) | ((np.abs(c.X - 19) == 8) & ~robe) | c.rim(ins, 1, 1) | c.rim(ins, -1, 0))
    c.fill(lead, IRON, 1)
    keep("prop_window", fin(c, .1))

    c = Can(32, 116, seed=62)
    sh = c.rect(8, 16, 16, 86)
    c.fill(sh, PALE, np.array([4.6, 5, 4, 2.4, 1.2, 3.6, 4.6, 4.2, 3.4, 2.2, 1, 3.2, 3.6, 2.8, 1.8, 1])[np.clip(c.X - 8, 0, 15)] + (c.n - .5) * 1.2, .3)
    for y in (38, 60, 82):
        c.fill(c.rect(8, y, 16, 1), PALE, 1.4)
    bev(c, c.rect(6, 58 - 8, 20, 3), PALE, 4.2, .4)
    for y, w, h, t in ((101, 20, 4, 4), (105, 24, 4, 3.4), (109, 28, 7, 3.6), (14, 20, 3, 3.6), (3, 28, 3, 4.4), (0, 30, 3, 4)):
        bev(c, c.rect(16 - w / 2, y, w, h), PALE, t, .7)
    cap_ = c.poly([(7, 15), (3, 6), (29, 6), (25, 15)])
    bev(c, cap_, PALE, 3, .5)
    for x in (6, 12, 18, 24):  # stiff-leaf capital
        bev(c, c.poly([(x - 1, 14), (x - 3, 8), (x + 1, 6), (x + 3, 9), (x + 1, 14)]), PALE, 4, .3)
    keep("prop_pillar", fin(c, .15))

    f = Fig(44, 72, 5)
    P7 = PALE
    f.poly([(15, 58), (13, 40), (16, 26), (22, 20), (28, 26), (31, 40), (30, 58)], P7, bulge=.9)
    f.poly([(13, 58), (12, 40), (15, 27), (20, 25), (18, 42), (19, 58)], P7, shade=.12)
    f.poly([(31, 58), (32, 40), (29, 27), (25, 26), (26, 42), (25, 58)], P7, shade=-.14)
    for x0, x1 in ((21, 20), (24, 25)):
        f.chain([(x0, 38), (x1, 57)], [.7, .7], P7, shade=-.3, seam=False)
    f.ell((23, 14), (7.4, 7.4), 0, "gold", shade=.05).ell((23, 14), (6, 6), 0, "gold", shade=-.15, seam=False)
    f.poly([(16, 24), (17, 11), (22, 7), (28, 11), (29, 24), (23, 27)], P7, shade=-.16)
    f.ell((24, 16.4), (3.5, 4.6), 6, P7, flat=6)
    f.chain([(15, 30), (17, 38), (24, 31)], [3, 2.8, 1.7], P7, shade=.06).chain([(31, 30), (30, 38), (25, 31)], [2.8, 2.6, 1.6], P7)
    f.chain([(24, 33), (25.4, 27)], [1.5, .8], P7, shade=.28)
    for x in (22, 25, 26):
        f.px(x, 16, PALE[3])
    f.px(24, 18, PALE[5]).px(24, 20, PALE[4])
    im = np.array(f.render(outline=None, rimk=.25))
    c = Can(44, 72, seed=63)
    c.a, c.rgb = im[..., 3] > 0, im[..., :3].copy()
    bev(c, c.rect(10, 58, 24, 3), PALE, 4.4, .5)
    bev(c, c.rect(12, 61, 20, 7), PALE, 3, .9)
    bev(c, c.rect(8, 67, 28, 5), PALE, 3.6, .9)
    stamp_c(c, 17, 63, ["1.11.1.11.1", "11.1.11.1.1"], PALE)
    moss(c, c.rect(8, 67, 28, 5) | c.rect(10, 58, 24, 3), .55)
    keep("prop_statue", fin(c, .15))

    c = Can(56, 32, seed=64)
    boards(c, c.rect(7, 6, 42, 14), OAKW, 7, 2.6, False, 1)
    bev(c, c.rect(5, 3, 46, 3), OAKW, 4)
    for x in (4, 47):
        m = c.poly([(x, 32), (x, 6), (x + 2.5, 0), (x + 5, 6), (x + 5, 32)])
        bev(c, m, OAKW, 3.2, .7)
        c.fill(c.ell(x + 2.5, 11, 1.2, 2), OAKW, 1)
    bev(c, c.rect(3, 19, 50, 4), OAKW, 4, .6)
    c.fill(c.rect(9, 23, 38, 6), OAKW, .4)
    bev(c, c.rect(3, 28, 50, 4), OAKW, 2.6, .6)
    keep("prop_pew", fin(c))

    c = Can(68, 70, seed=65)
    bev(c, c.rect(20, 0, 28, 5), OAKW, 3)
    bev(c, (c.ell(34, 9, 6, 6) & ~c.ell(34, 9, 3)), BRONZE, 3)
    prof_y = [12, 15, 20, 30, 42, 50, 56, 60]
    prof_w = [7, 13, 16, 18, 21, 25, 30, 31]
    hw = np.interp(c.Y, prof_y, prof_w)
    m = (c.Y >= 12) & (c.Y < 61) & (np.abs(c.X + .5 - 34) < hw)
    q = (c.X + .5 - 34) / hw
    t = 5.2 - (q + .42) ** 2 * 3.6 + (np.abs(q + .45) < .07) * 1.2 + (q > .8) * .7 + (c.n - .5) * 1.4
    c.fill(m, BRONZE, t, .5)
    for y in (20, 23, 46, 49, 57):
        c.fill(m & (c.Y == y), BRONZE, 5.6 - (q + .42) ** 2 * 3, .3); c.fill(m & (c.Y == y + 1), BRONZE, 1.4)
    stamp_c(c, 27, 28, ["......5......", ".5..55555..5.", "..5...5...5..", "...5..5..5...", "....55555....", "......5......", ".....555.....", "....5...5...."], [BRONZE[i] for i in (0, 1, 2, 3, 4, 6)])
    c.fill(m & (c.n > .66) & (c.Y > 24), LEAF, 4, 1)
    c.fill(c.ell(34, 61, 30, 3) & (c.Y > 60), BRONZE, .6)
    bev(c, c.ell(34, 65, 4, 4), IRON, 3.4)
    keep("prop_bell", fin(c, .15), (34, 0))

    c = Can(84, 60, seed=66)
    bev(c, c.rect(2, 54, 80, 6), PALE, 3.4, .9)
    masonry(c, c.rect(10, 28, 64, 26), PALE, 13, 9, 3, 5)
    cl = c.poly([(6, 24), (78, 24), (78, 30), (76, 44), (72, 40), (68, 45), (64, 40), (60, 42), (24, 42), (20, 40), (16, 45), (12, 40), (8, 44), (6, 30)])
    c.fill(cl, RAMP["red"], 2.2 + (np.sin(c.X * .55) * .8) - (c.Y - 28) * .03, .5)
    c.fill(c.rim(cl, 0, -1) | c.sh(c.rim(cl, 0, -1), 0, -2) & cl, RAMP["gold"], 3)
    stamp_c(c, 36, 28, ["....DD....", "....DD....", ".DDDDDDDD.", ".CCCDDCCC.", "....DC....", "....DC....", "....DC....", "...DDCC..."], PALE)
    bev(c, c.rect(4, 21, 76, 4), PALE, 5, .5)
    bev(c, c.rect(39, 2, 4, 18) | c.rect(34, 7, 14, 3), BRONZE, 4.4, .3)
    bev(c, c.rect(36, 18, 10, 3), BRONZE, 4)
    for x in (12, 20, 64, 72):
        bev(c, c.rect(x - 2, 19, 5, 2), BRONZE, 4)
        candle(c, x + .5, 19, 8 if x in (12, 72) else 6, None, 2)
    bev(c, c.poly([(52, 21), (52, 15), (58, 15), (58, 21)]), BRONZE, 4)
    c.fill(c.poly([(25, 21), (24, 18), (30, 17), (36, 20), (36, 21)]), RAMP["bone"], 4)
    keep("prop_altar", fin(c, .15))

    def shrine(k):
        c = Can(48, 56, seed=67)
        bev(c, c.poly([(3, 56), (5, 50), (43, 50), (45, 56)]), STONE, 3, 1.1)
        bev(c, c.rect(9, 44, 30, 7), STONE, 3.4, 1)
        bev(c, c.poly([(20, 45), (21, 20), (27, 20), (28, 45)]), STONE, 3.4, 1.2)
        cr = c.rect(20.5, 2, 7, 22) | c.rect(13, 9, 22, 6) | (c.ell(24, 12, 9.5) & ~c.ell(24, 12, 6.6))
        bev(c, cr, STONE, 3.6, 1.0)
        c.fill(c.ell(24, 12, 2.6), RAMP["red"] if k is None else RAMP["ember"], 1 if k is None else 3)
        c.dot(23, 11, RAMP["red"][3] if k is None else RAMP["ember"][4])
        nic = c.arch(24, 32, 4, 42, 1.2)
        c.fill(nic, STONE, 0)
        stamp_c(c, 22, 31, [".5.", "555", ".4.", "444", "333", "333", "333", "222"], STONE)
        moss(c, cr, .58)
        if k is not None:  # warm light washes the stone
            d = np.hypot(c.X - 24, (c.Y - 40) * 1.1)
            w = c.a & (d + bayer(56, 48) * 10 < 25 + (k % 2) * 2)
            c.rgb[w] = np.clip(c.rgb[w] * np.array((1.35, 1.02, .72)) + np.array((26, 10, 0)), 0, 255).astype(np.uint8)
        for i, (x, y, h) in enumerate(((7, 51, 8), (12, 45, 9), (16, 45, 6), (32, 45, 7), (37, 45, 10), (42, 51, 6))):
            candle(c, x, y, h, None if k is None else k + i, 2)
        return fin(c, .2 if k is None else .1)
    keep("prop_shrine", shrine(None))
    keep("prop_shrine_lit", [shrine(k) for k in range(4)], None, 7)

    c = Can(40, 54, seed=68)
    o = c.arch(20, 20, 19, 54, 1.0)
    masonry(c, o, STONE, 8, 6, 3.6, 4)
    c.fill(c.rim(o, 1, 1), STONE, 5)
    c.fill(c.arch(20, 21, 14.6, 54, 1.0), STONE, 0)
    m = c.arch(20, 22, 13.4, 54, 1.0)
    boards(c, m, OAKW, 5, 2.8, True, 1)
    for y in (22, 40):
        c.fill(m & (c.Y >= y) & (c.Y < y + 3), IRON, 3.4 - (c.Y - y) * .8)
        for x in range(9, 34, 5):
            c.dot(x, y + 1, IRON[5])
        c.fill(c.ell(12, y + 1, 2.6) & m, IRON, 3)
    c.fill(c.ell(28, 33, 3) & ~c.ell(28, 33, 1.6), BRONZE, 5)
    bev(c, c.rect(1, 51, 38, 3), STONE, 4)
    keep("prop_door", fin(c))


def props():
    props_barrow(); props_village(); props_wood(); props_fen(); props_crypt(); props_abbey()


if __name__ == "__main__":
    todo = sys.argv[1:] or ["tiles", "bg", "props", "moon"]
    for t in todo:
        dict(tiles=tiles, bg=backgrounds, props=props, moon=moons)[t]()
