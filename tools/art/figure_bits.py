"""The pictures of src/client/UI/Figures.luau, all of them pale and drawn once, to stand on a card's own colour:
  the pieces of the figures behind the Shop's bundles, a balloon and a paper plane, and WindowScene's clover, in a soft dark rim
  that parts each from the piece under it (fig_shop)
  the signs that drift in rows on the cards (pat_*, one tile that a label repeats), and the broad soft beams behind a picture
  (ray_soft)

    python tools/art/figure_bits.py              writes assets/ui/fig_shop.png, pat_*.png and ray_soft.png, their manifest rows
                                                 and where each piece lies (the table between the marks in Figures.luau)
                                                 then: python tools/ui_upload.py fig_shop ray_soft pat_coin ...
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
SHEET, PAD = 256, 4
cells = {}  # name -> picture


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

    def image(s, k=1):
        im = Image.fromarray(np.dstack([s.c, s.a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
        return fit(im, round(s.w * k))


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


def keep(name, p):
    cells[name] = p.rim().image(.8)


# ------------------------------------------------------------------------------------------------------------ the pieces
WHITE = ("#8E8BC4", "#D9DCF6", "#FFFFFF")  # white things, tinted by the figure that uses them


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


ALL = (clover, plane, balloon)


# ------------------------------------------------------------------------------------------------------------ the patterns
# A pattern is one tile of 256 px that repeats (Kit.featherTile): the card's own sign, and another half a tile further on in
# the next row, as on Tap Simulator REBORN's cards (References/H_Lobby_UI_Lock/TSR-03). Flat white, the lines in a sign weaker.
T = 256
A, B = (T / 4, T / 4), (T * 3 / 4, T * 3 / 4)


def star4(p, x, y, r, deg=0):
    """a star of four points with hollow sides"""
    t = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    k = r / (abs(c) ** .58 + abs(s) ** .58) ** (1 / .58)
    return p.mask(turned(list(zip(x + k * c, y + k * s)), deg, x, y), soft=.8)


def cut(m, line, k):
    return m * (1 - k * line)


def sign_coin(p, x, y, r=50):
    m = cut(p.mask(oval(x, y, r)), p.mask(oval(x, y, r * .8)) - p.mask(oval(x, y, r * .7)), .6)
    return cut(m, glyph(p, "$", x, y - 1, r * 1.12, 12), .75)


def sign_note(p, x, y, r=54):
    q = lambda *s: p.mask(turned(box(x, y, *s), -16, x, y))
    m = cut(q(2 * r, 1.16 * r, 9), q(1.76 * r, .92 * r, 5) - q(1.64 * r, .8 * r, 4), .55)
    return cut(m, p.mask(oval(x, y, .3 * r, .36 * r, -16)), .6)


def sign_clover(p, x, y, r=56):
    y, k = y - 6, r / 64
    at = lambda q: [(x + a * k, y + b * k) for a, b in q]
    heart = path("M 0 -7 C -8 -18 -27 -24 -29 -41 C -30 -55 -18 -62 -9 -59 C -3 -57 0 -50 0 -42 C 0 -50 3 -57 9 -59 C 18 -62 30 -55 29 -41 C 27 -24 8 -18 0 -7 Z")
    stem = at(path("M -3 4 C 0 34 8 54 24 74 L 32 68 C 19 50 9 30 5 2 Z"))
    return p.mask(*[turned(at(heart), deg, x, y) for deg in (45, 135, 225, 315)], stem, soft=.7)


def sign_paw(p, x, y, r=52, deg=-14):
    k = r / 62
    toes = [oval(x + a * k, y + b * k, c * k, d * k, e) for a, b, c, d, e in ((-41, -14, 14.5, 18.5, -24), (-16, -41, 15.5, 20.5, -8), (17, -41, 15.5, 20.5, 8), (42, -14, 14.5, 18.5, 24))]
    pad = [(x + (a - 70) * k, y + (b - 74) * k) for a, b in path("M 70 61 C 92 61 104 82 110 96 C 117 113 104 127 88 122 C 77 118.500 64 118.500 53 122 C 37 127 24 113 31 96 C 37 82 48 61 70 61 Z")]
    return p.mask(*[turned(q, deg, x, y) for q in (*toes, pad)])


def sign_stud(p, x, y, r=46):
    q = lambda k, c: p.mask(turned(box(x, y, 2 * r * k, 2 * r * k, c), 20, x, y))
    return cut(cut(q(1, 9), q(.7, 5) - q(.6, 5), .55), q(.34, 3), .5)


def sign_tune(p, x, y, r=52, one=False):
    k = r / 62
    at = lambda q: [(x + (a - 62) * k, y + (b - 66) * k) for a, b in q]
    if one:
        return p.mask(at(oval(44, 104, 23, 17.5, -18)), at(path("M 56 104 L 56 14 L 66 14 L 66 104 Z")), at(path("M 61 14 C 68 40 102 44 97 84 C 91 66 77 58 61 56 Z")), soft=1)
    return p.mask(at(oval(28, 112, 21, 16.5, -18)), at(oval(88, 100, 21, 16.5, -18)), at(path("M 38 112 L 38 22 L 109 6 L 109 100 L 99 100 L 99 36 L 48 47 L 48 112 Z")), soft=1)


def sign_sack(p, x, y, r=56, deg=-10):
    k = r / 62
    at = lambda q: turned([(x + a * k, y + b * k) for a, b in q], deg, x, y)
    bag = at(path("M -15 -22 C -46 -6 -60 26 -48 48 C -40 62 40 62 48 48 C 60 26 46 -6 15 -22 Z"))
    top = at(path("M -15 -29 C -21 -40 -31 -47 -29 -57 C -18 -52 -10 -62 0 -55 C 10 -62 18 -52 29 -57 C 31 -47 21 -40 15 -29 Z"))
    c = turned([(x, y + 20 * k)], deg, x, y)[0]
    return cut(p.mask(bag, top, soft=1), glyph(p, "$", *c, 60 * k, deg), .75)


def sign_pile(p, x, y, r=54, deg=-8):
    k = r / 62  # two stacks of coins, the upper face of the top one to be seen
    m = 0
    for a, b, n in ((-30, 36, 4), (33, 44, 2)):
        for i in range(n + 1):
            c = turned([(x + a * k, y + (b - 19 * i) * k)], deg, x, y)[0]
            gap, coin = (p.mask(oval(*c, u * k, v * k, deg)) for u, v in ((33, 19), (29, 15)))
            m = np.maximum(m * (1 - gap), coin)
    return m


def sign_wing(p, x, y, r=58, deg=0, flip=1):
    k = r / 95
    at = lambda q: turned([(x + flip * (a - 118) * k, y + (b - 116) * k) for a, b in q], deg, x, y)

    def rod(a, b, u, v):  # round at both ends, u and v thick
        n = np.arctan2(b[1] - a[1], b[0] - a[0])
        s = np.linspace(np.pi / 2, 3 * np.pi / 2, 30)
        return at([(a[0] + u * np.cos(n + q), a[1] + u * np.sin(n + q)) for q in s] + [(b[0] + v * np.cos(n + q + np.pi), b[1] + v * np.sin(n + q + np.pi)) for q in s])
    feathers = [rod(*f) for f in (((128, 52), (200, 34), 13, 17), ((122, 86), (206, 80), 14, 18), ((106, 116), (192, 126), 14, 18), ((88, 145), (164, 168), 13, 17), ((68, 172), (124, 202), 11, 15))]
    arm = [rod(*f) for f in (((32, 200), (44, 142), 16, 19), ((44, 142), (66, 98), 19, 20), ((66, 98), (96, 58), 20, 20))]
    return p.mask(*feathers, *arm)


def sign_bolt(p, x, y, r=56, deg=8):
    k = r / 100
    return p.mask(turned([(x + (a - 55) * k, y + (b - 100) * k) for a, b in path("M 62 4 L 4 112 L 46 112 L 28 196 L 106 78 L 64 78 L 94 4 Z")], deg, x, y), soft=1.6)


def sign_star5(p, x, y, r=54, deg=-12):
    q = [(x + (r if i % 2 == 0 else r * .56) * np.sin(np.pi * i / 5), y - (r if i % 2 == 0 else r * .56) * np.cos(np.pi * i / 5)) for i in range(10)]
    return p.mask(turned(q, deg, x, y), soft=4)


def small(sign, r, *how):
    return lambda p, x, y, _: sign(p, x, y, r, *how)


PATTERNS = {
    "pat_coin": (sign_coin, star4), "pat_note": (sign_note, star4), "pat_clover": (sign_clover, star4), "pat_star": (sign_stud, star4),
    "pat_paw": (sign_paw, lambda p, x, y, r: sign_paw(p, x, y, 40, 16)), "pat_tune": (sign_tune, lambda p, x, y, r: sign_tune(p, x, y, 44, True)),
    # the Shop's packs, boosts and events, each its own icon
    "pat_cash": (sign_note, small(sign_coin, 34)), "pat_sack": (sign_sack, small(sign_coin, 34)), "pat_hoard": (sign_pile, small(sign_coin, 34)),
    "pat_money": (sign_coin, small(sign_note, 40)), "pat_wing": (sign_wing, small(sign_wing, 40, 0, -1)), "pat_luck": (sign_clover, small(sign_clover, 40)),
    "pat_sky": (sign_star5, small(sign_bolt, 46)), "pat_party": (sign_bolt, small(sign_bolt, 38, -10)),
}


def pattern(name):
    p = Piece(T, T)
    first, second = PATTERNS[name]
    p.over((255, 255, 255), np.maximum(first(p, *A), .85 * second(p, *B, 50)))
    a = np.asarray(p.image())[..., 3]
    return Image.fromarray(np.dstack([np.full((T, T, 3), 255, np.uint8), a]), "RGBA")


def rays(n=12, size=512):
    """broad soft beams for behind a card's picture: nothing in their middle, nothing at their rim, so no star and no disc shows"""
    y, x = (np.mgrid[:size, :size] + .5) / size * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x) / (2 * np.pi) * n
    step = lambda lo, hi, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - lo) / (hi - lo), 0, 1))
    beam = step(-.3, .3, np.cos(a * 2 * np.pi)) * (.82 + .18 * np.cos(np.floor(a + .5) * np.pi))
    v = beam * step(.02, .36, r) * (1 - step(.42, .99, r))
    v = v * 255 + np.random.default_rng(3).uniform(-.5, .5, v.shape) * (v > 0)  # a grain of one step: no bands
    return Image.fromarray(np.dstack([np.full((size, size, 3), 255, np.uint8), v.clip(0, 255).round().astype(np.uint8)]), "RGBA")


def pack():
    sheet, done, art = Image.new("RGBA", (SHEET, SHEET)), [], {}
    for name, im in sorted(cells.items(), key=lambda c: (-c[1].height, -c[1].width)):
        w, h = im.width + PAD, im.height + PAD
        xs, ys = [PAD] + [r[2] for r in done], [PAD] + [r[3] for r in done]
        free = [(y, x) for y in ys for x in xs if x + w <= SHEET and y + h <= SHEET and not any(x < r[2] and r[0] < x + w and y < r[3] and r[1] < y + h for r in done)]
        assert free, f"{name} does not fit"
        y, x = min(free)
        done.append((x, y, x + w, y + h))
        sheet.alpha_composite(im, (x, y))
        art[name] = ("fig_shop", x, y, im.width, im.height, 1, 1)
    a = np.asarray(sheet).copy()  # the empty pixels take their nearest neighbour's colour: scaled down, an edge mixes with them
    far = ndimage.distance_transform_edt(a[..., 3] == 0, return_distances=False, return_indices=True)
    a[..., :3] = a[..., :3][far[0], far[1]]
    return Image.fromarray(a, "RGBA"), art


USE = {"fig_shop": "Shop: the small pieces the figures behind its bundles are built of (Figures.luau says where each lies)",
       "ray_soft": "Cards: broad soft beams that turn behind their picture, white (Figures.Ground)"}


def main():
    for f in ALL:
        f()
    sheet, art = pack()
    ims = {"fig_shop": sheet, "ray_soft": rays(), **{n: pattern(n) for n in PATTERNS}}
    if len(sys.argv) > 1:
        bg = Image.new("RGBA", (1800, 1552), (110, 70, 200, 255))
        for im, at in zip(ims.values(), ((4, 4), (520, 4), *((4 + 256 * (i % 7), 520 + 516 * (i // 7)) for i in range(len(PATTERNS))))):
            bg.alpha_composite(im, at)
            if im.width == T:
                bg.alpha_composite(im, (at[0], at[1] + T))
        bg.convert("RGB").save(sys.argv[1])
        return
    for n, im in ims.items():
        im.save(UI / (n + ".png"), optimize=True)
    rows = "".join(f'\t{n} = {{ "{v[0]}", {", ".join(map(str, v[1:]))} }},\n' for n, v in sorted(art.items()))
    src = LUA.read_bytes().decode()
    a, b = src.index("--[[bits]]") + 10, src.index("--[[/bits]]")
    LUA.write_bytes((src[:a] + "\nlocal BITS = {\n" + rows + "}\n" + src[b:]).encode())

    def row(m):
        have = {r["name"] for r in m}
        return m + [{"file": n + ".png", "name": n, "use": USE.get(n, "Cards: signs that repeat in rows, drifting, faint and white (Kit.featherTile)")} for n in ims if n not in have]
    jsonlock.update(str(UI / "manifest.json"), row, [])


if __name__ == "__main__":
    main()
