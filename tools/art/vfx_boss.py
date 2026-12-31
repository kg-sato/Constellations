"""vfx_boss: the pictures for the entrances of the bosses (Cine/BossStage). Three Beam strips that repeat along their length (the picture's height), and those of the air (AIR below).
  vfx_strands   256 x 1024: a sheet of streaming light: many fine lines side by side, each with bright and faint stretches, clear gaps between them. The ribbon of
                northern light and the inside of it
  vfx_strands_far  256 x 1024: the same with few and broad lines, for a ribbon that is seen from far away, where the fine ones melt into a veil
  vfx_spray     512 x 512: water torn upward: ragged streaks and drops in a mist, thick in the middle, gone at both sides. What stands round a thing that breaks the sea
    python tools/art/vfx_boss.py [name ...]      then: python tools/studio_lock.py <you> -- python tools/vfx_upload.py <name ...>"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/textures/vfx"
rng = np.random.default_rng(12)


def wave(n, k, seed):
    """a smooth line of n values that ends as it begins, 0..1, with k bumps or so"""
    r = np.random.default_rng(seed)
    t = np.arange(n) / n * 2 * np.pi
    v = sum(r.uniform(.4, 1) * np.sin(t * f + r.uniform(0, 7)) / f ** .4 for f in range(1, k + 1))
    return (v - v.min()) / np.ptp(v)


def strands(w=256, h=1024, s=3, lines=74, wides=(.0016, .0026, .004, .007, .016), thin=1.0):
    x = (np.arange(w * s) + .5) / (w * s)
    a = np.zeros((h, w * s))
    for i in range(lines):
        at, wide = rng.uniform(.04, .96), rng.choice(wides, p=(.3, .3, .2, .14, .06))
        way = at + .012 * (wave(h, 2, 100 + i) - .5) * 2
        much = np.clip(wave(h, 5, 300 + i) * 1.5 - .3, .06, 1) * rng.uniform(.35, 1) * (.5 if wide > .012 * wides[0] / .0016 else 1)
        a = 1 - (1 - a) * (1 - much[:, None] * np.exp(-((x[None] - way[:, None]) / wide) ** 2))
    veil = .16 + .2 * np.stack([wave(w * s, 9, 7)] * h) * (.5 + .5 * wave(h, 3, 8))[:, None]
    side = np.clip(np.minimum(x, 1 - x) / .16, 0, 1) ** 1.3
    a = (1 - (1 - a) * (1 - veil * thin)) * side
    return a.reshape(h, w, s).mean(2)


def noise(w, h, nx, ny, seed):
    """value noise on a grid of nx x ny cells that repeats both ways"""
    g = np.random.default_rng(seed).random((ny, nx))
    x, y = np.arange(w) / w * nx, np.arange(h) / h * ny
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    q = lambda b, a: g[np.ix_(b % ny, a % nx)]                              # noqa: E731
    return (q(j, i) * (1 - u) + q(j, i + 1) * u) * (1 - v)[:, None] + (q(j + 1, i) * (1 - u) + q(j + 1, i + 1) * u) * v[:, None]


def spray(w=512, h=512):
    n = .42 * noise(w, h, 9, 3, 1) + .3 * noise(w, h, 24, 7, 2) + .28 * noise(w, h, 70, 16, 3)
    x = np.abs((np.arange(w) + .5) / w * 2 - 1)[None]
    a = np.clip((n - .3 - .3 * x ** 2) * 2.6, 0, 1) ** 1.2 * np.clip((1 - x) / .35, 0, 1)
    for _ in range(420):                                                    # drops, drawn out along their way
        cx, cy, r, long = rng.uniform(40, w - 40), rng.integers(0, h), rng.uniform(.8, 2.3), rng.uniform(2, 7)
        ys = np.arange(-int(long * r * 2), int(long * r * 2) + 1)
        xs = np.arange(int(cx - 6), int(cx + 7))
        d = np.exp(-((xs[None] - cx) / r) ** 2 - (ys[:, None] / (long * r)) ** 2)
        k = np.ix_((cy + ys) % h, xs)
        a[k] = np.maximum(a[k], d * rng.uniform(.5, 1))
    return a


# ------------------------------------------------------------------------------------------------ the air of the bosses' films (BossStage: Mist, Shafts, Near, Strike, Arcs, Splash, Foam, AirRings)

def at(x, y, nx, ny, seed):
    """value noise at any place (0 to 1 is one period both ways)"""
    g = np.random.default_rng(seed).random((ny, nx))
    x, y = x * nx, y * ny
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    q = lambda b, a: g[b % ny, a % nx]                                      # noqa: E731
    return (q(j, i) * (1 - u) + q(j, i + 1) * u) * (1 - v) + (q(j + 1, i) * (1 - u) + q(j + 1, i + 1) * u) * v


def fbm(x, y, nx, ny, seed, n=5):
    out, k = 0, 0
    for i in range(n):
        out, k = out + at(x, y, nx * 2 ** i, ny * 2 ** i, seed + i) * .55 ** i, k + .55 ** i
    return out / k


def ramp(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def crooked(r, a, b, rough, levels=7):
    """a way from a to b that breaks again and again"""
    pts = [np.array(a, float), np.array(b, float)]
    for i in range(levels):
        out = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            d = q - p
            out += [(p + q) / 2 + np.array((-d[1], d[0])) * r.normal(0, rough) * (1 if i else 1.2), q]
        pts = out
    return np.array(pts)


def bolt(size, ways, k=3):
    """ways = [(points, width at its root, at its end)]: a white core, a sheath, a wide soft glow"""
    from PIL import ImageDraw, ImageFilter
    w, h = size
    im = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    for pts, w0, w1 in ways:
        n = len(pts) - 1
        for i in range(n):
            wide = max((w0 + (w1 - w0) * i / n) * k, 1)
            (x0, y0), (x1, y1) = pts[i] * k, pts[i + 1] * k
            d.line((x0, y0, x1, y1), fill=int(255 * min(1, (w0 + (w1 - w0) * i / n) / 1.6)), width=round(wide))
            d.ellipse((x1 - wide / 2, y1 - wide / 2, x1 + wide / 2, y1 + wide / 2), fill=int(255 * min(1, (w0 + (w1 - w0) * i / n) / 1.6)))
    core = im.resize((w, h), Image.LANCZOS)
    soft = lambda r: np.asarray(core.filter(ImageFilter.GaussianBlur(r)), float) / 255          # noqa: E731
    a = np.asarray(core, float) / 255
    for r, much, most in ((3, .9, .7), (9, 1.1, .42), (26, 1.2, .2), (60, 1.0, .1)):
        a = 1 - (1 - a) * (1 - np.clip(soft(r) * much, 0, most))
    x = (np.arange(w) + .5) / w
    return a * ramp(0, .1, np.minimum(x, 1 - x))[None]


def branch(r, way, out, much, wide, deep=0):
    """branches off a way: they leave it at an angle, thin out and end in nothing"""
    long = np.linalg.norm(way[-1] - way[0])
    for _ in range(much):
        i = r.integers(int(len(way) * .08), int(len(way) * .8))
        d = way[min(i + 6, len(way) - 1)] - way[i]
        turn = r.choice((-1, 1)) * r.uniform(.45, 1.15)
        d = np.array((d[0] * np.cos(turn) - d[1] * np.sin(turn), d[0] * np.sin(turn) + d[1] * np.cos(turn)))
        end = way[i] + d / max(np.linalg.norm(d), 1e-6) * long * r.uniform(.12, .32)
        p = crooked(r, way[i], end, .17, 6)
        out.append((p, wide, .3))
        if deep < 1:
            branch(r, p, out, 2, wide * .6, deep + 1)


def strike(seed):
    """512 x 1024: a stroke of lightning from the middle of its top to the middle of its foot"""
    r = np.random.default_rng(seed)
    way = crooked(r, (256, -6), (256, 1030), .13, 8)
    way[:, 0] = 256 + (way[:, 0] - 256) * min(1, 120 / np.abs(way[:, 0] - 256).max())
    out = [(way, 8.5, 5)]
    branch(r, way, out, 6, 3.6)
    x, y = (np.arange(512) - 256)[None], (np.arange(1024) + .5)[:, None]
    wide = 9 + 250 * ramp(0, .17, np.minimum(y, 1024 - y) / 1024)             # at both ends the glow draws together, or the beam would end in a straight edge of light
    return bolt((512, 1024), out) * np.exp(-(x / wide) ** 4)


def arcs():
    """1024: four of them, each springs from the middle of its cell's lower half and spreads"""
    sheet = np.zeros((1024, 1024))
    for c in range(4):
        r, out = np.random.default_rng(70 + c), []
        for k in range((2, 3, 2, 3)[c]):
            a = np.radians((-162, -18, -95)[k] + r.uniform(-16, 16))
            p = crooked(r, (256, 330), np.array((256, 330)) + np.array((np.cos(a), np.sin(a) * .8)) * r.uniform(150, 205), .16, 7)
            out.append((p, 6, 1.2))
            branch(r, p, out, 3, 2.8)
        a = bolt((512, 512), out)
        y = (np.arange(512) + .5) / 512
        sheet[c // 2 * 512:c // 2 * 512 + 512, c % 2 * 512:c % 2 * 512 + 512] = a * ramp(0, .1, np.minimum(y, 1 - y))[:, None]
    return sheet


def mist(w=512, h=1024):
    """a bank of cloud that repeats along its length (the picture's height): torn wisps, thick in the middle, gone at both sides"""
    y, x = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij")
    wx = x + .16 * (fbm(x, y, 3, 3, 11, 3) - .5)
    wy = y + .10 * (fbm(x, y, 3, 3, 21, 3) - .5)
    n = .6 * fbm(wx, wy, 5, 3, 31) + .4 * fbm(wx + .2 * fbm(x, y, 4, 2, 51, 3), wy, 12, 4, 41)
    edge = .30 * (fbm(x, y, 4, 5, 61, 3) - .5)
    side = ramp(.0, .42, np.minimum(x, 1 - x) + edge * ramp(0, .1, np.minimum(x, 1 - x)))
    return np.clip(ramp(.30, .74, n) * side * ramp(0, .12, np.minimum(x, 1 - x)) * .95, 0, 1)


def fog(w=512, h=1024):
    """soft cloud without a line in it, for what is close before the lens; it repeats along its length (the picture's height)"""
    y, x = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij")
    wx, wy = x + .22 * (fbm(x, y, 2, 3, 12, 2) - .5), y + .12 * (fbm(x, y, 2, 3, 22, 2) - .5)
    n = .75 * fbm(wx, wy, 3, 4, 32, 3) + .25 * fbm(wx, wy, 7, 8, 42, 3)
    side = np.minimum(x, 1 - x) + .22 * (fbm(x, y, 3, 5, 62, 2) - .5)
    return np.clip(ramp(.28, .68, n) * ramp(.06, .40, side) * ramp(0, .1, np.minimum(x, 1 - x)), 0, 1)


def drops(a, r, n, where, size, bright):
    """splats: where(i) -> x, y, direction, stretch"""
    h, w = a.shape
    for i in range(n):
        x, y, d, long = where(i)
        s = size(i)
        m = int(np.ceil(s * long * 2.4)) + 1
        x0, y0 = int(x), int(y)
        if x0 - m < 0 or y0 - m < 0 or x0 + m >= w or y0 + m >= h:
            continue
        q, p = np.mgrid[-m:m + 1, -m:m + 1]
        p, q = p - (x - x0), q - (y - y0)
        u, v = p * d[0] + q * d[1], -p * d[1] + q * d[0]
        g = np.exp(-(u / (s * long)) ** 2 - (v / s) ** 2) * bright(i)
        c = a[y0 - m:y0 + m + 1, x0 - m:x0 + m + 1]
        c[:] = 1 - (1 - c) * (1 - g)


def plumes(cell=512):
    """1024: four plumes of water or snow that has been thrown up: a mist, streaks in it, and hundreds of drops that fly out of it"""
    sheet = np.zeros((2 * cell, 2 * cell))
    for c in range(4):
        r = np.random.default_rng(90 + c)
        y, x = np.mgrid[0:cell, 0:cell] / cell
        lean = r.uniform(-.12, .12)
        px, py = x - .5 - lean * (1 - y), .93 - y                          # it comes out of a broad place, not out of a point
        ang, dist = np.arctan2(px, py + .62), np.hypot(px, py + .62) - .62
        t = ang / 1.1 + .5
        rays = .5 * at(t, dist * .5, 26, 3, 5 + c) + .3 * at(t, dist, 60, 5, 15 + c) + .2 * at(t, dist, 11, 2, 25 + c)
        body = fbm(x + c * .3, y, 5, 5, 35 + c)
        top = .52 + .30 * at(t, 0 * t, 9, 1, 45 + c)
        a = ramp(.30, .75, .55 * rays + .45 * body) * ramp(top, top * .35, dist) * ramp(.46, .20, np.abs(ang)) * ramp(0, .1, py)
        a = np.clip(a * .9, 0, 1)

        def where(_):
            an, di = r.normal(0, .24), r.beta(2.2, 2.4) * .92
            d = np.array((np.sin(an), -np.cos(an)))
            return (.5 + lean * di + d[0] * (di + .62)) * cell, (.93 + d[1] * di) * cell, d, r.uniform(1, 3.4)
        drops(a, r, 1500, where, lambda _: r.choice((.7, 1.0, 1.5, 2.3), p=(.45, .32, .17, .06)), lambda _: r.uniform(.35, 1))
        m = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
        sheet[c // 2 * cell:c // 2 * cell + cell, c % 2 * cell:c % 2 * cell + cell] = a * ramp(.005, .07, m)
    return sheet


def airring(n=1024):
    """a ring of pushed air: two or three thick soft bands of drawn-out streaks, no hard line"""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1
    r, t = np.hypot(x, y), np.arctan2(y, x) / (2 * np.pi) + .5
    r = r + .05 * (fbm(t, r, 5, 2, 7, 3) - .5)
    flow = .55 * at(t, r, 6, 9, 3) + .3 * at(t, r, 14, 22, 4) + .15 * at(t, r, 31, 40, 5)
    a = 0
    for q, wide, much in ((.80, .072, 1.0), (.60, .062, .5)):
        a = a + much * np.exp(-((r - q) / wide) ** 2)
    return np.clip(a * (.38 + .95 * ramp(.3, .75, flow)), 0, 1) * ramp(.985, .92, r)


def foam(n=1024):
    """foam on water, or snow that has been blown off the ground: a ragged ring of lace, open in the middle"""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n
    r, t = np.hypot(x - .5, y - .5) * 2, np.arctan2(y - .5, x - .5) / (2 * np.pi) + .5
    wx, wy = x + .05 * (fbm(x, y, 6, 6, 3, 3) - .5), y + .05 * (fbm(x, y, 6, 6, 9, 3) - .5)
    lace = sum(k * (1 - np.abs(2 * fbm(wx, wy, f, f, 13 + f, 3) - 1)) ** 7 for f, k in ((9, .9), (19, .8), (37, .5)))
    edge = r + .20 * (fbm(t, r, 9, 2, 27, 4) - .5)
    band = ramp(.34, .60, edge) * ramp(.94, .70, edge)
    return np.clip(lace * 1.1 * band + .28 * band * fbm(x, y, 7, 7, 33), 0, 1) * ramp(1, .93, r)


def blur(cell=256):
    """512: four things that hang so close before the lens that they are out of focus: flakes and drops with a soft bright rim, none of them round"""
    sheet = np.zeros((2 * cell, 2 * cell))
    for c in range(4):
        r = np.random.default_rng(120 + c)
        y, x = (np.mgrid[0:cell, 0:cell] + .5) / cell * 2 - 1
        x, y = x * (1, 1.25, 1.1, 1.7)[c], y * (1.15, 1, 1.35, 1)[c]
        t = np.arctan2(y, x)
        shape = .60 + sum(r.uniform(.004, .02) * np.cos(k * t + r.uniform(0, 7)) for k in (2, 3, 5, 6))
        d = np.hypot(x, y) / shape
        inside = ramp(1.32, .62, d)
        sheet[c // 2 * cell:c // 2 * cell + cell, c % 2 * cell:c % 2 * cell + cell] = inside * (.42 + .22 * np.exp(-((d - .84) / .22) ** 2) + .25 * (fbm(x / 2 + .5, y / 2 + .5, 4, 4, 9 + c, 3) - .5))
    return np.clip(sheet, 0, 1)


def shafts(w=512, h=1024):
    """soft rays that fall side by side, broad and narrow, no edge anywhere; the picture's height runs along them"""
    r = np.random.default_rng(5)
    x, y = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h
    a = np.zeros((h, w))
    for q, wide, much in ((.24, .055, .5), (.36, .03, .75), (.47, .075, .85), (.58, .022, .7), (.66, .05, .6), (.77, .06, .4)):
        way = q + .012 * np.sin(2 * np.pi * (y + r.random()))
        live = .7 + .3 * np.sin(2 * np.pi * (y * r.integers(1, 3) + r.random()))
        a = 1 - (1 - a) * (1 - much * live[:, None] * np.exp(-((x[None] - way[:, None]) / wide) ** 2))
    veil = .22 * np.exp(-((x - .5) / .24) ** 2)
    return (1 - (1 - a) * (1 - veil[None])) * ramp(0, .16, np.minimum(x, 1 - x))[None]


AIR = {"vfx_strike_a": (lambda: strike(3), "Beam 512x1024, Stretch, half as wide as long: a stroke of lightning with branches, from the middle of its top to the middle of its foot. BossStage.Strike"),
       "vfx_strike_b": (lambda: strike(8), "Like vfx_strike_a, another shape"), "vfx_strike_c": (lambda: strike(21), "Like vfx_strike_a, another shape"),
       "vfx_arcs": (arcs, "Sheet 2x2 (1024): four sparks that spring from the middle of the cell and branch. BossStage.Arcs, round a crown"),
       "vfx_mist": (mist, "Beam strip 512x1024, repeats along the beam: a torn bank of soft cloud. BossStage.Mist"),
       "vfx_fog": (fog, "Beam strip 512x1024, repeats along the beam: soft cloud without a line in it. BossStage.Mist, close before the lens"),
       "vfx_plume_fb": (plumes, "Flipbook 2x2 (1024, pick one): water or snow thrown up, mist and hundreds of drops. BossStage.Splash"),
       "vfx_airring": (airring, "Sprite 1024: a soft thick ring of pushed air, grown by Size. BossStage.AirRings"),
       "vfx_foam": (foam, "Sprite 1024: a ragged ring of foam or blown snow, laid flat on the ground. BossStage.Foam"),
       "vfx_blur_fb": (blur, "Flipbook 2x2 (512, pick one): flakes and drops out of focus, close before the lens. BossStage.Near"),
       "vfx_shafts": (shafts, "Beam strip 512x1024: soft rays side by side, for light that falls through mist. BossStage.Shafts")}


def main():
    only = sys.argv[1:]
    man = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    for name, a, use in (("vfx_strands", strands(), "Beam strip 256x1024, repeats along the beam: fine lines of streaming light. The ribbon of northern light of the bosses' entrances. tools/art/vfx_boss.py"),
                         ("vfx_strands_far", strands(lines=17, wides=(.006, .009, .013, .02, .034), thin=.3), "Beam strip 256x1024, repeats along the beam: a few broad lines of streaming light, for a ribbon seen from far off. tools/art/vfx_boss.py"),
                         ("vfx_spray", spray(), "Beam strip 512x512, repeats along the beam: water torn upward, streaks and drops in mist. The sea round a boss that rises. tools/art/vfx_boss.py"),
                         *((n, None, u) for n, (_, u) in AIR.items())):
        if only and name not in only:
            continue
        a = AIR[name][0]() if a is None else a
        im = np.full((*a.shape, 4), 255, np.uint8)
        im[..., 3] = np.clip(a * 255, 0, 255)
        assert im[:, 0, 3].max() < 40 and im[:, -1, 3].max() < 40, "hard edge"
        Image.fromarray(im, "RGBA").save(OUT / f"{name}.png", optimize=True)
        man = [e for e in man if e["name"] != name] + [{"file": f"{name}.png", "name": name, "use": use}]
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
