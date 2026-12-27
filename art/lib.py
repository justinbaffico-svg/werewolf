"""Shared pixel-art toolkit: shaded body parts -> hard-edged, palette-limited sprites.

Fig composes rounded limbs in painter's order. Every pixel is lit from a real surface
normal, quantised to a short colour ramp and outlined, so animation comes from posing.
"""
import json, math, os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")


def hx(*cols):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in cols]


# dark -> light. Shared by every artist so the cast belongs together.
RAMP = dict(
    ink=hx("07070d", "0d0e18", "161826", "222638", "323850"),
    wolf=hx("090a13", "151726", "252a3e", "3d455e", "66728e", "a3b2c6"),
    wolfbelly=hx("1d1c2a", "35344a", "5a5a70", "8b8d9f", "bcc2cb"),
    oldwolf=hx("120709", "2a0f13", "4a1b1e", "77302b", "a95742", "dc9a6c"),
    shuck=hx("040509", "0b0e15", "141a24", "20303a", "35525a", "5f8c8d"),
    skin=hx("3a1d1f", "6a3a34", "9c6450", "c9936f", "ecc49b"),
    deadskin=hx("1b2326", "33433f", "56695a", "82947a", "b4c0a0"),
    hair=hx("150c0d", "2a1716", "472820", "6d4430"),
    linen=hx("2f2f3c", "56566a", "8a8a96", "bdbab4", "e8e2cf"),
    cloak=hx("120d18", "241a2b", "3d2a3d", "5d4150", "826067"),
    leather=hx("1a0f0e", "331d17", "553122", "7d4d30", "a87646"),
    red=hx("1f0509", "480a12", "7f131a", "b82622", "e5533a"),
    green=hx("0b1512", "152a20", "254630", "416945", "6f9560"),
    blue=hx("0b1020", "162140", "263a66", "42619a", "7a9ccc"),
    steel=hx("15182a", "2c3448", "505d74", "8593a6", "c3cfd8", "f2f6f4"),
    gold=hx("2f1708", "643611", "a3661c", "dba03a", "fbdf86"),
    bone=hx("2b2428", "5a4d4a", "8f7f6e", "c4b698", "efe7cb"),
    ember=hx("5a0f08", "a82c0c", "e8641a", "ffab3c", "fff0a8"),
    wisp=hx("0c2a33", "14545c", "2b9690", "78dcc0", "e4fff0"),
    wood=hx("120c10", "241820", "3b2830", "574042", "7a5d55"),
    stone=hx("10121c", "1e2231", "323849", "4d5567", "737d8c", "a2abb2"),
)
OUTLINE = (5, 5, 11)
MOONRIM = (150, 178, 210)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47
LIGHT = np.array([0.34, -0.76, 0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


class Fig:
    """One frame. Coordinates are in pixels, y down. Later parts cover earlier ones."""

    def __init__(self, w, h, seed=0):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.a = np.zeros((h, w), bool)
        self.seam = np.zeros((h, w), bool)
        self.norim = np.zeros((h, w), bool)
        ys, xs = np.mgrid[0:h, 0:w]
        self.X, self.Y = xs + 0.5, ys + 0.5
        self.noise = np.random.default_rng(seed).random((h, w))
        self.dots = []

    def _paint(self, inside, nx, ny, nz, ramp, shade=0.0, dither=0.5, seam=True, flat=None, rim=True):
        cols = np.array(RAMP[ramp] if isinstance(ramp, str) else ramp, np.uint8)
        n = len(cols)
        if flat is not None:
            idx = np.full(inside.shape, min(n - 1, max(0, flat)))
        else:
            lit = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
            v = (lit * 0.62 + 0.36 + shade) * n
            by = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w]
            idx = np.clip(np.floor(v + by * dither), 0, n - 1).astype(int)
        if seam:  # dark contact line where this part overlaps what is already drawn
            p = np.pad(inside, 1)
            near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
            edge = near & ~inside & self.a
            self.rgb[edge] = (self.rgb[edge] * 0.45).astype(np.uint8)
        self.rgb[inside] = cols[idx[inside]]
        self.a |= inside
        self.norim[inside] = not rim
        return self

    def cap(self, p0, p1, r0, r1=None, ramp="ink", shade=0.0, fur=0.0, **k):
        """Tapered capsule from p0 (radius r0) to p1 (radius r1). fur roughens the edge."""
        r1 = r0 if r1 is None else r1
        ax, ay = p0
        dx, dy = p1[0] - ax, p1[1] - ay
        L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((self.X - ax) * dx + (self.Y - ay) * dy) / L2, 0, 1)
        ex, ey = self.X - (ax + t * dx), self.Y - (ay + t * dy)
        r = r0 + (r1 - r0) * t
        rr = r + (self.noise - 0.5) * 2 * fur
        d = np.hypot(ex, ey)
        z = np.sqrt(np.clip(r * r - d * d, 0, None))
        q = np.maximum(r, 1e-3)
        return self._paint(d <= rr, ex / q, ey / q, z / q, ramp, shade, **k)

    def chain(self, pts, radii, ramp, **k):
        for i in range(len(pts) - 1):
            self.cap(pts[i], pts[i + 1], radii[i], radii[i + 1], ramp, seam=k.get("seam", True) and i == 0,
                     **{a: b for a, b in k.items() if a != "seam"})
        return self

    def ell(self, c, r, ang=0.0, ramp="ink", shade=0.0, fur=0.0, **k):
        """Ellipse centre c, radii (rx, ry), rotated ang degrees."""
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        dx, dy = self.X - c[0], self.Y - c[1]
        u, v = (dx * ca + dy * sa) / r[0], (-dx * sa + dy * ca) / r[1]
        d = np.hypot(u, v)
        lim = 1 + (self.noise - 0.5) * 2 * fur / max(1, min(r))
        z = np.sqrt(np.clip(1 - d * d, 0, None))
        return self._paint(d <= lim, u * ca - v * sa, u * sa + v * ca, z, ramp, shade, **k)

    def poly(self, pts, ramp="ink", shade=0.0, bulge=0.7, **k):
        """Filled polygon, softly rounded: cloth, blades, ears, cloaks."""
        inside = np.zeros((self.h, self.w), bool)
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 == y1:
                continue
            c = ((y0 <= self.Y) & (self.Y < y1)) | ((y1 <= self.Y) & (self.Y < y0))
            inside ^= c & (self.X < (x1 - x0) * (self.Y - y0) / (y1 - y0) + x0)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        nx = (self.X - cx) / max(1, max(xs) - min(xs)) * 2 * bulge
        ny = (self.Y - cy) / max(1, max(ys) - min(ys)) * 2 * bulge
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.05, 1))
        return self._paint(inside, nx, ny, nz, ramp, shade, **k)

    def px(self, x, y, col):
        """Detail pixel painted after outlining: eyes, teeth, buckles, sparks."""
        self.dots.append((int(round(x)), int(round(y)), col))
        return self

    def line(self, p0, p1, col):
        n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]))) + 1
        for i in range(n + 1):
            self.px(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n, col)
        return self

    def render(self, outline=OUTLINE, rim=MOONRIM, rimk=0.45):
        a, rgb = self.a.copy(), self.rgb.copy()
        p = np.pad(a, 1)
        if rim is not None:  # moonlight catches the top edge of the silhouette
            top = a & ~p[:-2, 1:-1] & ~self.norim
            rgb[top] = (rgb[top] * (1 - rimk) + np.array(rim) * rimk).astype(np.uint8)
        out = np.zeros((self.h, self.w, 4), np.uint8)
        if outline is not None:
            e = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~a
            out[e] = (*outline, 255)
        out[a] = np.dstack([rgb, np.full(a.shape, 255, np.uint8)])[a]
        for x, y, c in self.dots:
            if 0 <= x < self.w and 0 <= y < self.h:
                out[y, x] = (*c, 255)
        return Image.fromarray(out).copy()


def ik(a, b, l1, l2, bend=1):
    """Two-bone joint between a and b (knee/elbow). bend=+1/-1 picks the side."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = min(max(math.hypot(dx, dy), abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    base = math.atan2(dy, dx)
    k = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    return (a[0] + l1 * math.cos(base - bend * k), a[1] + l1 * math.sin(base - bend * k))


def save_sprite(name, frames, anchor, hold=6):
    """Write a horizontal strip. anchor = feet centre in frame pixels. hold = ticks (1/60 s) per frame."""
    os.makedirs(f"{OUT}/sprites", exist_ok=True)
    w, h = frames[0].size
    strip = Image.new("RGBA", (w * len(frames), h))
    for i, f in enumerate(frames):
        assert f.size == (w, h), name
        strip.paste(f, (i * w, 0))
    strip.save(f"{OUT}/sprites/{name}.png")
    json.dump(dict(w=w, h=h, n=len(frames), ax=anchor[0], ay=anchor[1], hold=hold),
              open(f"{OUT}/sprites/{name}.json", "w"))


def sheet(names, path, scale=3, bg=(38, 42, 60), cols=1):
    """Contact sheet for eyeballing sprites."""
    ims = [Image.open(f"{OUT}/sprites/{n}.png") for n in names]
    W, H = max(i.width for i in ims) + 4, sum(i.height + 4 for i in ims)
    s = Image.new("RGBA", (W, H), (*bg, 255))
    y = 2
    for i in ims:
        s.alpha_composite(i, (2, y))
        y += i.height + 4
    s.resize((W * scale, H * scale), 0).convert("RGB").save(path)
