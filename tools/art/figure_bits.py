"""The small pieces of src/client/UI/Figures.luau (owner, 2026-12-22: "I liked the feather made into wings creative look for
our gamepasses ... the idea / concept of having a fun background"): a banknote, a coin, a clover, a paw ... each drawn once,
pale enough to stand on a saturated card as the feathers do, in a soft dark rim that parts it from the piece under it.

    python tools/art/figure_bits.py              writes assets/ui/fig_bits.png, its manifest row and where each piece lies
                                                 (the table between the marks in Figures.luau)
                                                 then: python tools/ui_upload.py fig_bits
    python tools/art/figure_bits.py <sheet.png>  only that picture of all pieces, to look at"""
import pathlib
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/art")]
import jsonlock  # noqa: E402
from ui_scenes import fit  # noqa: E402

UI, LUA = ROOT / "assets/ui", ROOT / "src/client/UI/Figures.luau"
K = 5  # drawn this much larger than it lies in the sheet
SHEET, PAD = 1024, 4
cells = {}  # name -> (picture, frames across)


# ------------------------------------------------------------------------------------------------------------ drawing
def path(d):
    """the outline of an SVG path (M L C Q Z, absolute) as points"""
    q, out, cur, cmd = re.findall(r"[MLCQZ]|-?[\d.]+", d), [], (0, 0), ""
    i = 0
    take = lambda n: [(float(q[i + 2 * k]), float(q[i + 2 * k + 1])) for k in range(n)]
    while i < len(q):
        if q[i].isalpha():
            cmd = q[i]
            i += 1
            if cmd == "Z":
                continue
        n = {"M": 1, "L": 1, "Q": 2, "C": 3}[cmd]
        p = [cur] + take(n)
        i += 2 * n
        if n == 1:
            out.append(p[1])
        else:
            t = np.linspace(0, 1, 40)[1:, None]
            p = np.array(p)
            b = (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2] if n == 2 else (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]
            out += [tuple(v) for v in b]
        cur = p[-1] if n == 1 else tuple(p[-1])
    return out


def turned(pts, deg, x, y):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return [(x + (a - x) * c - (b - y) * s, y + (a - x) * s + (b - y) * c) for a, b in pts]


def oval(x, y, rx, ry=None, deg=0):
    t = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    return turned(list(zip(x + rx * np.cos(t), y + (ry or rx) * np.sin(t))), deg, x, y)


def box(x, y, w, h, r=0, deg=0):
    p = []
    for cx, cy, a in ((x + w / 2 - r, y + h / 2 - r, 0), (x - w / 2 + r, y + h / 2 - r, 90), (x - w / 2 + r, y - h / 2 + r, 180), (x + w / 2 - r, y - h / 2 + r, 270)):
        t = np.radians(a + np.linspace(0, 90, 14))
        p += list(zip(cx + r * np.cos(t), cy + r * np.sin(t)))
    return turned(p, deg, x, y)


class Piece:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.c, s.a = np.zeros((h * K, w * K, 3), np.float32), np.zeros((h * K, w * K), np.float32)
        s.y, s.x = (np.mgrid[0:h * K, 0:w * K] + .5) / K

    def mask(s, *shapes, soft=0):
        """1 inside the shapes (lists of points); soft rounds their corners by about that many px"""
        im = Image.new("L", (s.w * K, s.h * K))
        for p in shapes:
            ImageDraw.Draw(im).polygon([(a * K, b * K) for a, b in p], fill=255)
        m = np.asarray(im, np.float32) / 255
        return np.clip((ndimage.gaussian_filter(m, soft * K) - .5) * 6 * soft + .5, 0, 1) if soft else m

    def over(s, c, a):
        a = np.asarray(a, np.float32)
        s.c = s.c * (1 - a[..., None]) + np.asarray(c, np.float32) * a[..., None]
        s.a = s.a + a * (1 - s.a)

    def shape(s, m):
        """how a puffed-up form of this outline faces: its normal, for light"""
        raise NotImplementedError

    def puff(s, m, ramp, bevel, gloss=.55, deep=1.0, flat=0.0, light=(-.42, -.72, .55)):
        """the mask as a soft cushion lit from above: ramp = its colours from shade to light"""
        d = np.minimum(ndimage.distance_transform_edt(m > .5) / (bevel * K), 1)
        h = np.sqrt(np.maximum(0, 1 - (1 - d) ** 2)) * bevel * K
        h = ndimage.gaussian_filter(h, bevel * K * .16)
        gy, gx = np.gradient(h)
        n = np.stack([-gx, -gy, np.full_like(h, 1.0)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        L = np.array(light) / np.linalg.norm(light)
        t = .5 + .5 * (n @ L) / max(L[2], .3) * .82 - .06
        t = t * (1 - flat) + flat * .72
        c = colours(np.clip(.5 + (t - .5) * deep, 0, 1), ramp)
        H = L + (0, 0, 1)
        H /= np.linalg.norm(H)
        spec = np.clip(n @ H, 0, 1) ** 60 * gloss
        c = c + (255 - c) * spec[..., None]
        s.over(c, m)

    def rim(s, r=2.6, alpha=.42, tone=(28, 14, 64)):
        """the soft dark edge outside the piece"""
        a = np.clip(ndimage.gaussian_filter((s.a > .5).astype(np.float32), r * K * .62) * 1.7, 0, 1) * alpha
        k = np.maximum(s.a[..., None], 1e-4)
        out = s.a + a * (1 - s.a)
        s.c = (s.c / k * s.a[..., None] + np.array(tone, np.float32) * (a * (1 - s.a))[..., None]) / np.maximum(out[..., None], 1e-4)
        s.a = out
        return s

    def image(s):
        im = Image.fromarray(np.dstack([s.c, s.a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
        return fit(im, s.w)


def colours(t, ramp):
    q = np.linspace(0, 1, len(ramp))
    c = np.array([rgb(v) for v in ramp], np.float32)
    return np.stack([np.interp(t, q, c[:, i]) for i in range(3)], -1)


def rgb(v):
    return tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(v, str) else v


def glyph(p, text, x, y, size, turn=0):
    im = Image.new("L", (p.w * K, p.h * K))
    ImageDraw.Draw(im).text((x * K, y * K), text, 255, ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", round(size * K)), "mm")
    return np.asarray(im.rotate(-turn, Image.BICUBIC, center=(x * K, y * K)), np.float32) / 255


def keep(name, *pieces):
    ims = [p.rim().image() if isinstance(p, Piece) else p for p in pieces]
    s = Image.new("RGBA", (sum(i.width for i in ims), ims[0].height))
    x = 0
    for i in ims:
        s.alpha_composite(i, (x, 0))
        x += i.width
    cells[name] = (s, len(ims))


# ------------------------------------------------------------------------------------------------------------ the pieces
WHITE = ("#8E8BC4", "#D9DCF6", "#FFFFFF")  # white things, tinted by the figure that uses them


def note():
    p = Piece(108, 200)
    m = p.mask(box(54, 100, 88, 184, 9))
    curl = .5 + .5 * np.sin(p.y / 200 * 2 * np.pi * 1.1 + .6 + (p.x - 54) / 88 * .5)  # the paper bends a little
    p.over(colours(.32 + .68 * curl, ("#A8E08C", "#DDF8C8", "#FBFFF2")), m)
    ink = np.array(rgb("#3FAE57"), np.float32)
    line = p.mask(box(54, 100, 74, 170, 5)) - p.mask(box(54, 100, 68, 164, 4))
    p.over(ink, line * .8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.over(ink, p.mask(box(54 + sx * 27, 100 + sy * 74, 13, 13, 3)) * .75)
    p.over(ink, p.mask(oval(54, 100, 27, 38)))
    p.over(colours(np.clip((p.y - 64) / 74, 0, 1), ("#B9F59A", "#62CE6B")), p.mask(oval(54, 100, 23.5, 34)))
    p.over(rgb("#FFFFFF"), glyph(p, "$", 54, 99, 50))
    keep("note", p)


def disc(p, cx, cy, r, i=0):
    """a coin, i eighths of half a turn round its upright axis"""
    a = i / 8 * np.pi
    k, side = abs(np.cos(a)), np.sin(a) * (1 if i < 4 else -1)
    thick, w = .18 * r, max(r * abs(np.cos(a)), .6)
    q = r / 49
    body = p.mask(oval(cx - side * thick / 2, cy, w, r), oval(cx + side * thick / 2, cy, w, r), box(cx, cy, abs(side) * thick, 2 * r))
    p.over((96, 40, 8), ndimage.gaussian_filter(body, 2.4 * q * K) * .55)
    p.over(colours(np.clip((p.y - cy) / (2 * r) + .5, 0, 1), ("#FFDF6B", "#EE9A18", "#B9650A")), body)
    x = cx + side * thick / 2
    if k > .15:
        p.puff(p.mask(oval(x, cy, w, r)), ("#C9740C", "#FFC22E", "#FFF3A6"), 8 * q, .3)
        p.over(rgb("#D98912"), p.mask(oval(x, cy, w * .78, r * .78)))
        p.over(colours(np.clip((p.x - x) / max(w, 1) * .25 + (p.y - cy) / r * .3 + .5, 0, 1), ("#FFF0A0", "#FFD044", "#F7AC22")), p.mask(oval(x, cy, w * .72, r * .72)))
        g = Piece(p.w, p.h)
        t = glyph(g, "$", cx, cy - q, 62 * q)
        t = ndimage.affine_transform(t, (1, 1 / k), (0, (cx - x / k) * K), order=1)
        p.over(rgb("#B9650A"), np.roll(t, round(1.6 * q * K), 0))
        p.over(rgb("#FFFDE8"), t)


def coin():
    fs = []
    for i in range(8):
        p = Piece(112, 112)
        disc(p, 56, 56, 49, i)
        fs.append(p)
    keep("coin", *fs)
    p = Piece(104, 208)  # a sunbeam of coins: a large one, a middling one, a small one
    disc(p, 52, 22, 17)
    disc(p, 52, 66, 30)
    disc(p, 52, 142, 47)
    keep("coins", p)


def leaf4(p, x, y, k, ramp, vein, deg0=45, soft=1.6):
    for i in range(4):
        deg = deg0 + 90 * i
        lobe = [turned(oval(x + sx * 15.5 * k, y - 40 * k, 19.5 * k, 21 * k, sx * 24), deg, x, y) for sx in (-1, 1)]
        tip = turned(path(f"M {x} {y - 1 * k} L {x - 31 * k} {y - 30 * k} L {x} {y - 46 * k} L {x + 31 * k} {y - 30 * k} Z"), deg, x, y)
        p.over((8, 60, 40), ndimage.gaussian_filter(p.mask(*lobe, tip), 2.2 * k * K) * .4)
        p.puff(p.mask(*lobe, tip, soft=soft * k), ramp, 15 * k, .4)
        p.over(vein, ndimage.gaussian_filter(p.mask(turned(path(f"M {x - 1.2 * k} {y - 8 * k} L {x} {y - 47 * k} L {x + 1.2 * k} {y - 8 * k} Z"), deg, x, y)), .5 * K) * .8)


def clover():
    p = Piece(150, 150)
    stem = p.mask(path("M 72 78 C 78 100 84 118 100 138 L 108 133 C 94 116 86 98 80 76 Z"), soft=1.5)
    p.puff(stem, ("#1F9A4A", "#6EDB5C", "#D9FFB0"), 5)
    leaf4(p, 73, 68, 1.0, ("#1FA04C", "#74E45E", "#E9FFC4"), rgb("#F4FFDC"))
    keep("clover", p)


def paw():
    p = Piece(140, 140)
    toes = ((29, 60, 14.5, 18.5, -24), (54, 33, 15.5, 20.5, -8), (87, 33, 15.5, 20.5, 8), (112, 60, 14.5, 18.5, 24))
    for x, y, a, b, deg in toes:
        p.puff(p.mask(oval(x, y, a, b, deg)), WHITE, 14, .5)
    p.puff(p.mask(path("M 70 61 C 92 61 104 82 110 96 C 117 113 104 127 88 122 C 77 118.500 64 118.500 53 122 C 37 127 24 113 31 96 C 37 82 48 61 70 61 Z")), WHITE, 22, .5)
    keep("paw", p)


def bolt():
    p = Piece(110, 200)
    m = p.mask(path("M 62 8 L 12 108 L 47 108 L 32 192 L 98 78 L 60 78 L 88 8 Z"), soft=2.4)
    p.puff(m, ("#FF9A1F", "#FFE14A", "#FFFDE0"), 11, .35)
    p.over(rgb("#FFFFFF"), ndimage.gaussian_filter(p.mask(path("M 66 18 L 26 100 L 34 100 L 74 18 Z")), 1.2 * K) * .75)
    keep("bolt", p)


def flame():
    p = Piece(110, 210)
    out = "M 52 204 C 26 188 8 158 14 126 C 18 104 32 96 32 74 C 44 82 48 92 47 104 C 62 84 56 44 74 6 C 78 44 104 74 100 122 C 98 160 80 190 52 204 Z"
    p.puff(p.mask(path(out), soft=1.6), ("#E8391F", "#FF7A24", "#FFC24A"), 17, .15)
    mid = "M 53 198 C 34 184 24 160 29 136 C 33 120 42 114 44 100 C 54 108 56 116 55 126 C 68 106 64 74 74 46 C 80 78 92 98 88 128 C 85 160 72 186 53 198 Z"
    p.over(colours(np.clip((p.y - 46) / 150, 0, 1), ("#FFB52E", "#FFD849", "#FFEE8A")), ndimage.gaussian_filter(p.mask(path(mid)), 1.1 * K))
    core = "M 54 192 C 42 180 37 164 42 148 C 46 138 53 134 56 122 C 64 134 76 140 74 158 C 72 174 64 186 54 192 Z"
    p.over(rgb("#FFFCE6"), ndimage.gaussian_filter(p.mask(path(core)), 1.6 * K))
    keep("flame", p)


def plane():
    """a paper dart that flies to the right"""
    w, h = 190, 130
    p = Piece(w, h)
    nose, back, fold, keel, crease, near = (184, 52), (8, 12), (58, 60), (76, 118), (94, 70), (40, 98)
    f = lambda c, *q: p.over(c, p.mask(list(q)))
    f(colours(np.clip(p.x / w, 0, 1), ("#C7D6FA", "#F4F8FF")), nose, back, fold)
    f(colours(np.clip((p.x - 58) / 120, 0, 1), ("#6C86CE", "#A9BDF0")), nose, fold, keel, crease)
    f(colours(np.clip(p.x / w, 0, 1), ("#E3ECFF", "#FFFFFF")), nose, fold, near)
    f(rgb("#8FA6E2"), fold, near, (66, 86))
    for a, b in ((nose, fold), (nose, back), (nose, near)):
        d = np.array(b, float) - a
        q = np.array([-d[1], d[0]]) / np.linalg.norm(d) * .7
        f(rgb("#FFFFFF"), tuple(a + q), tuple(a - q), tuple(b - q), tuple(b + q))
    keep("plane", p)


def balloon():
    p = Piece(110, 140)
    m = p.mask(path("M 55 8 C 84 8 102 31 102 57 C 102 86 78 108 59 116 L 66 128 L 44 128 L 51 116 C 32 108 8 86 8 57 C 8 31 26 8 55 8 Z"), soft=1)
    p.puff(m, ("#8A86BE", "#D3D3F0", "#FFFFFF"), 44, .25)
    p.over(rgb("#FFFFFF"), ndimage.gaussian_filter(p.mask(oval(34, 36, 8, 15, 28)), 1.3 * K) * .95)
    keep("balloon", p)


def moons():
    fs = []
    rng = np.random.default_rng(5)
    craters = [(*rng.uniform(-.75, .75, 2), rng.uniform(.08, .2)) for _ in range(9)]
    for i in range(8):
        p = Piece(108, 108)
        x, y = (p.x - 54) / 49, (p.y - 54) / 49
        r2 = x * x + y * y
        z = np.sqrt(np.maximum(0, 1 - r2))
        disc = p.mask(oval(54, 54, 49))
        a = np.pi * 2 * i / 8  # 0 new .. 4 full
        lit = np.clip((x * np.sin(a) - z * np.cos(a)) * 4.5 + .5, 0, 1) if i else np.zeros_like(x)
        tone = .8 + .2 * z
        for cx, cy, cr in craters:
            d = np.hypot(x - cx, y - cy) / cr
            tone = tone - .15 * np.clip(1.15 - d, 0, 1) ** .6 * (d < 1.15) + .08 * np.exp(-((d - 1.12) / .16) ** 2)
        p.over((52, 48, 108), disc * .32)
        p.over(colours(np.clip(tone, 0, 1), ("#8C8AC8", "#D8DBF8", "#FFFFFF")), disc * lit)
        fs.append(p)
    keep("moons", *fs)


def notes():
    a = Piece(118, 140)
    a.puff(a.mask(oval(38, 112, 26, 20, -18), path("M 52 112 L 52 14 L 63 14 L 63 112 Z"), path("M 58 14 C 66 40 104 44 98 88 C 92 66 76 58 58 56 Z"), soft=1.6), WHITE, 11, .5)
    b = Piece(118, 140)
    b.puff(b.mask(oval(28, 116, 21, 16.5, -18), oval(88, 104, 21, 16.5, -18), path("M 38 116 L 38 26 L 109 10 L 109 104 L 99 104 L 99 40 L 48 51 L 48 116 Z"), soft=1.6), WHITE, 10, .5)
    keep("tone", a, b)


def hexagon():
    p = Piece(132, 118)
    six = lambda r: [(66 + r * np.cos(np.radians(60 * k)), 59 + r * np.sin(np.radians(60 * k))) for k in range(6)]
    full, inner = p.mask(six(58), soft=2.2), p.mask(six(47), soft=2)
    p.puff(full, WHITE, 8, .5)
    p.over(colours(np.clip((p.x + p.y) / 250, 0, 1), ("#F4F6FF", "#C4C8EE", "#9A9CD0")), inner)
    p.over(rgb("#FFFFFF"), ndimage.gaussian_filter(p.mask(path("M 33 58 L 50 27 L 76 27 L 44 74 Z")), 1.4 * K) * .55 * inner)
    keep("hex", p)


def rainbow():
    p = Piece(230, 124)
    r = np.hypot(p.x - 115, (p.y - 118))
    bands = ("#FF6B7A", "#FFA94D", "#FFE866", "#8BEB7A", "#6CCBFF", "#B493FF")
    for i, c in enumerate(bands):
        r1, r0 = 110 - i * 9.6, 110 - (i + 1) * 9.6
        m = np.clip((r1 - r) * K * .5 + .5, 0, 1) * np.clip((r - r0) * K * .5 + .5, 0, 1) * (p.y < 118)
        k = np.clip((r - r0) / (r1 - r0), 0, 1)
        base = np.array(rgb(c), np.float32)
        p.over(base + (255 - base) * (.1 + .42 * np.sin(k * np.pi))[..., None], m)
    keep("bow", p)


def glass():
    p = Piece(100, 180)
    lens = "M 50 6 C 84 44 96 82 92 108 C 88 142 66 160 50 174 C 34 160 12 142 8 108 C 4 82 16 44 50 6 Z"
    p.over(rgb("#3A2A5E"), p.mask(path(lens)))
    m = ndimage.binary_erosion(p.mask(path(lens)) > .5, iterations=5 * K).astype(np.float32)
    rib = p.mask(path("M 48 10 L 52 10 L 52 172 L 48 172 Z"), path("M 10 104 L 50 72 L 90 104 L 90 109 L 50 77 L 10 109 Z"))
    m = np.clip(ndimage.gaussian_filter(m * (1 - rib), .6 * K) * 1.6 - .3, 0, 1)
    glow = np.clip(1 - np.hypot((p.x - 50) / 46, (p.y - 100) / 80), 0, 1)
    p.over(colours(np.clip(.25 + .9 * glow, 0, 1), ("#A9A6DC", "#E9E9FF", "#FFFFFF")), m)
    keep("glass", p)


def blade():
    """a turbine's blade, its foot at the lower end"""
    p = Piece(100, 190)
    b = "M 40 184 C 34 150 12 110 16 62 C 19 28 44 8 66 10 C 86 14 92 44 84 78 C 76 112 62 148 60 184 Z"
    m = p.mask(path(b), soft=1.6)
    p.puff(m, ("#7C86B8", "#D3DBF2", "#FFFFFF"), 13, .4)
    p.over(colours(np.clip((p.x - 14) / 76, 0, 1), ("#FFFFFF", "#B9C3E4", "#7D88BC")), ndimage.gaussian_filter(m, K) * .45 * m)
    for y0 in (22, 50):  # the wings' own yellow marks
        p.over(rgb("#FFC928"), m * p.mask(path(f"M 0 {y0 + 14} L 100 {y0 - 14} L 100 {y0 + 1} L 0 {y0 + 29} Z")) * .92)
    keep("blade", p)


def star():
    p = Piece(140, 140)
    q = [(70 + (62 if k % 2 == 0 else 31) * np.sin(np.pi * k / 5), 73 - (62 if k % 2 == 0 else 31) * np.cos(np.pi * k / 5)) for k in range(10)]
    p.puff(p.mask(q, soft=4.5), WHITE, 24, .5)
    keep("star", p)


def comet():
    """a star with its tail, flying to the right"""
    p = Piece(230, 110)
    for y0, y1, x0, c in ((30, 46, 20, "#FFFFFF"), (52, 58, 2, "#FFFFFF"), (80, 68, 34, "#FFFFFF")):
        m = p.mask(path(f"M {x0} {y0} Q 110 {y1 - 9} 172 {y1 - 9} L 172 {y1 + 9} Q 110 {y1 + 7} {x0} {y0} Z"))
        p.over(rgb(c), ndimage.gaussian_filter(m, .8 * K) * np.clip((p.x - x0) / 120, 0, 1) * .85)
    q = [(174 + (50 if k % 2 == 0 else 25) * np.sin(np.pi * k / 5 + .3), 57 - (50 if k % 2 == 0 else 25) * np.cos(np.pi * k / 5 + .3)) for k in range(10)]
    p.puff(p.mask(q, soft=4), WHITE, 20, .5)
    keep("comet_star", p)



def picket():
    """a plank of a white fence"""
    p = Piece(70, 180)
    m = p.mask(path("M 10 174 L 10 42 L 35 8 L 60 42 L 60 174 Z"), soft=1.8)
    p.puff(m, ("#A68FC0", "#EFE6F6", "#FFFFFF"), 7, .3)
    for x, y0, y1 in ((25, 60, 168), (45, 74, 160)):
        p.over(rgb("#C9B8DC"), ndimage.gaussian_filter(p.mask(box(x, (y0 + y1) / 2, 1.8, y1 - y0, .8)), .5 * K) * .8)
    p.over(rgb("#8E74AE"), p.mask(oval(35, 56, 3.4), oval(35, 146, 3.4)) * .8)
    keep("picket", p)


def arc():
    """one wave of sound, spreading to the right"""
    p = Piece(74, 170)
    t = np.linspace(-62, 62, 60)
    q = [(-36 + r * np.cos(np.radians(v)) , 85 + r * np.sin(np.radians(v)) * .92) for r, ts in ((98, t), (82, t[::-1])) for v in ts]
    p.puff(p.mask(q, oval(-36 + 90 * np.cos(np.radians(62)), 85 + 83 * np.sin(np.radians(62)), 8.2), oval(-36 + 90 * np.cos(np.radians(62)), 85 - 83 * np.sin(np.radians(62)), 8.2)), WHITE, 7, .4)
    keep("arc", p)


def frame_():
    """a frame of film"""
    p = Piece(130, 104)
    p.puff(p.mask(box(65, 52, 118, 92, 9)), ("#2E2458", "#4A3C86", "#8878D0"), 5, .3)
    p.over(colours(np.clip((p.y - 24) / 56, 0, 1), ("#FFFFFF", "#DCE2FF", "#A8B2F0")), p.mask(box(65, 52, 92, 54, 5)))
    for x in (20, 38, 56, 74, 92, 110):
        p.over(rgb("#F4F2FF"), p.mask(box(x, 15, 9, 9, 2), box(x, 89, 9, 9, 2)))
    p.puff(p.mask(oval(65, 61, 12, 9.5), oval(50, 50, 5, 6.5, -24), oval(59.5, 41.5, 5, 7, -8), oval(70.5, 41.5, 5, 7, 8), oval(80, 50, 5, 6.5, 24)), ("#FF7A1F", "#FFC93C", "#FFF3A6"), 6, .3)
    keep("frame", p)


def ground():
    """the painted faces of the Playtime Gifts (rew_tile_*.png) without what is strewn over them: their colour at each
    distance from the middle, which lies behind the gift's picture"""
    ims = []
    for n in ("cash", "luck", "money", "train"):
        a = np.asarray(Image.open(UI / f"rew_tile_{n}.png").convert("RGB"), np.float32)
        s = a.shape[0]
        y, x = np.mgrid[:s, :s]
        r = np.hypot(x - s / 2, y - s / 2) / (s / 2)
        ramp = []
        for v in np.linspace(0, 1.4, 36):
            c = a[abs(r - v) < .035]
            c = c[np.argsort(c @ (.3, .59, .11))]
            ramp.append(c[int(len(c) * .22):max(int(len(c) * .5), int(len(c) * .22) + 1)].mean(0))  # what is strewn there is lighter
        ramp = np.array(ramp)
        k = np.argmin(ramp @ (.3, .59, .11))
        ramp[k:] = ramp[k]  # the corners stay as deep as the ring before them: banknotes fill them
        ramp = ndimage.gaussian_filter1d(ramp, 1.6, 0, mode="nearest")
        y, x = np.mgrid[:128, :128] / 127
        r = np.hypot((x - .5) * 2, (y - .42) * 1.9)
        ims.append(Image.fromarray(np.stack([np.interp(r, np.linspace(0, 1.4, 36), ramp[:, k]) for k in range(3)], -1).round().astype(np.uint8), "RGB").convert("RGBA"))
    keep("ground", *ims)


ALL = (note, coin, clover, paw, bolt, flame, plane, balloon, moons, notes, hexagon, rainbow, glass, blade, star, comet, picket, arc, frame_, ground)


def pack():
    sheet, done, art = Image.new("RGBA", (SHEET, SHEET)), [], {}
    for name, (im, across) in sorted(cells.items(), key=lambda c: (-c[1][0].height, -c[1][0].width)):
        w, h = im.width + PAD, im.height + PAD
        xs, ys = [PAD] + [r[2] for r in done], [PAD] + [r[3] for r in done]
        free = [(y, x) for y in ys for x in xs if x + w <= SHEET and y + h <= SHEET and not any(x < r[2] and r[0] < x + w and y < r[3] and r[1] < y + h for r in done)]
        assert free, f"{name} does not fit"
        y, x = min(free)
        done.append((x, y, x + w, y + h))
        sheet.alpha_composite(im, (x, y))
        art[name] = ("fig_bits", x, y, im.width // across, im.height, across, 1)
    print("sheet used to", max(r[3] for r in done), "of", SHEET)
    a = np.asarray(sheet).copy()  # the empty pixels take their nearest neighbour's colour: scaled down, an edge mixes with them
    far = ndimage.distance_transform_edt(a[..., 3] == 0, return_distances=False, return_indices=True)
    a[..., :3] = a[..., :3][far[0], far[1]]
    return Image.fromarray(a, "RGBA"), art


def main():
    for f in ALL:
        f()
    sheet, art = pack()
    if len(sys.argv) > 1:
        bg = Image.new("RGBA", sheet.size, (110, 70, 200, 255))
        bg.alpha_composite(sheet)
        bg.convert("RGB").save(sys.argv[1])
        return
    sheet.save(UI / "fig_bits.png")
    rows = "".join(f'\t{n} = {{ "{v[0]}", {", ".join(map(str, v[1:]))} }},\n' for n, v in sorted(art.items()))
    src = LUA.read_bytes().decode()
    a, b = src.index("--[[bits]]") + 10, src.index("--[[/bits]]")
    LUA.write_bytes((src[:a] + "\nlocal BITS = {\n" + rows + "}\n" + src[b:]).encode())

    def row(m):
        if not any(r["name"] == "fig_bits" for r in m):
            m.append({"file": "fig_bits.png", "name": "fig_bits", "use": "Cards: the small pieces their figures are built of (Figures.luau says how)"})
        return m
    jsonlock.update(str(UI / "manifest.json"), row, [])


if __name__ == "__main__":
    main()
