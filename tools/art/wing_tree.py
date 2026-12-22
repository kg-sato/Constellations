"""The Sky Tree's art (owner, 2026-12-21, on the v4 tree: "too linear ... It would be great if there was a wing motif"): the upgrade
tree is a pair of spread wings, and every level is one of its feathers. Same treatment as the title's letters
(tools/art/title_font.py): the relief comes from the shape's distance field, with a fat rounded edge, a glossy coat, a side that
drops, one navy outline and a soft shadow on whatever lies behind.

    python tools/art/wing_tree.py [feathers] [wing] [parts] [sky]        (default: all four)

Writes to assets/ui (drawn by src/client/UI/SkyTreeScreen.luau, cells and curves kept equal in UI/SkyTreeWings.luau):
    tree_feather        the three feathers (primary, secondary, covert) in greys to tint, with outline and shadow
    tree_feather_gloss  their white shine; tree_feather_frost the locked feather in ice; tree_feather_glow the light round one
    tree_wing           the right wing's gold arm over its white down (the left wing is its mirror picture)
    tree_parts          heart, medallions, gems and the tail's down
    tree_sky, tree_clouds  the painted sky and the cloud bank that drifts in front of it
Feathers lie along +x: the quill at the left end of the cell, the leading edge up. The left wing draws them mirrored."""
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from title_font import INK, smooth  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI = ROOT / "assets" / "ui"
SHEET, K = 1024, 3  # px of a sheet; the picture is worked out K times bigger
U = 100  # sheet px of one tree unit
PAD = 0.34  # units of clear rim round a feather in its cell (its shadow and its light)
# name: length and width (units), bend (how far the shaft arches toward the leading edge, share of the length), notches
# (place along the feather, depth in units) in the trailing vane, the cell's top on the sheet (px)
FEATHERS = {
    "primary": {"L": 8.4, "W": 1.62, "bend": 0.040, "cuts": [(0.52, 0.42), (0.70, 0.34)], "y": 0},
    "secondary": {"L": 5.6, "W": 1.66, "bend": 0.045, "cuts": [(0.60, 0.36)], "y": 262},
    "covert": {"L": 3.5, "W": 1.60, "bend": 0.05, "cuts": [], "y": 516},
}
# the right wing in tree units, y down, the heart at (0, 0): the arm runs from the shoulder over the wrist to the tip, the
# feathers' tips lie on a rounded quarter from below the shoulder out to the wing's tip
ARM = ((.75, .2), (1.2, -3.2), (3.9, -5.9), (8.0, -6.3))
EDGE = {"c": (3.4, -8.2), "r": (12.2, 11.4), "p": 2.2, "gamma": .85}
WING = (.3, -9.1, 12.2)  # left, top and side of the square of the tree that tree_wing covers
OUTLINE, DROP, BEVEL = 0.052, 0.11, 0.30  # units: the ink, the side's depth, the rounded edge
LIGHT = np.array([-.25, .82, .52]) / np.linalg.norm([-.25, .82, .52])


def cell(f):
    return int(round((f["L"] + 2 * PAD) * U)), int(round((f["W"] + f["bend"] * f["L"] + 2 * PAD) * U))


def blade(f):
    """the feather's mask and, per pixel, how far along it (0 quill, 1 tip) and how far off its shaft (units, + trailing) it is"""
    w, h = (v * K for v in cell(f))
    px = U * K
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    L, W = f["L"], f["W"]
    x, y = (xs + .5) / px - PAD, (ys + .5) / px - PAD - f["bend"] * L - W * .42
    t = np.clip(x / L, 0, 1)
    v = y + f["bend"] * L * 4 * t * (1 - t)  # the shaft arches up between the quill and the tip
    grow = .40 + .60 * smooth(t, .02, .46)
    lead = W * .42 * grow * np.clip(1 - np.clip((t - .56) / .44, 0, 1) ** 2.1, 0, 1) ** .58
    trail = W * .58 * grow * np.clip(1 - np.clip((t - .62) / .38, 0, 1) ** 1.9, 0, 1) ** .60
    quill = .085 * (1 - .3 * t)
    stem = smooth(x, .10, .75 + .04 * L)  # the bare quill, then the vane opens
    lead, trail = quill + (lead - quill) * stem, quill + (trail - quill) * stem
    m = (v > -lead) & (v < trail) & (x > 0) & (x < L)
    for at, deep in f["cuts"]:  # a split in the trailing vane: a thin wedge that runs in along the barbs
        into = np.clip((trail - v) / deep, 0, 1.2)
        cx = at * L - (trail - v) * 1.35
        m &= ~((np.abs(x - cx) < .085 * np.clip(1 - into, 0, 1) ** .8) & (into < 1) & (v > 0))
    return m, t, v, lead, trail


def sculpt(mask, px, bevel, drop, outline, bump=None, crown=0.0, fine=0.0):
    """title_font.glyph's relief for any mask: front, side, how deep the side is, shade, shine, ink with its shadow"""
    front = ndimage.gaussian_filter(mask.astype(np.float32), K * .35)
    sd = (ndimage.distance_transform_edt(mask) - ndimage.distance_transform_edt(~mask)) / px
    t = np.clip(sd / bevel, 0, 1)
    smoothed = bevel * np.sqrt(1 - (1 - t) ** 2) * .62 + crown * np.clip(sd, 0, None)
    if bump is not None:
        smoothed = smoothed + bump * smooth(sd, .02, .16)

    def normal(height):
        gy, gx = np.gradient(ndimage.gaussian_filter(height, .010 * px) * px)
        n = np.stack([-gx, gy, np.ones_like(gx)], -1)
        return n / np.linalg.norm(n, axis=-1, keepdims=True)
    n = normal(smoothed + fine * smooth(sd, .04, .22))  # the fine ridges shade, but the coat's shine runs smooth over them
    dark = np.clip(LIGHT[2] - n @ LIGHT, 0, None)
    lift = np.clip(n @ LIGHT - LIGHT[2], 0, None)
    n = normal(smoothed + fine * .22 * smooth(sd, .04, .22))
    refl = 2 * n[..., 2:] * n - np.array([0, 0, 1])
    shine = np.zeros_like(sd)
    for vec, size, soft, power in (((-.30, .80, .52), .90, .06, 1.0), ((.55, .70, .45), .93, .04, .7), ((.0, -.80, .60), .955, .03, .45)):
        vec = np.array(vec) / np.linalg.norm(vec)
        shine = np.maximum(shine, smooth(refl @ vec, size - soft, size + soft) * power)
    side, depth = front.copy(), np.zeros_like(sd)
    steps = int(drop * px)
    for s in range(1, steps + 1):
        low = np.zeros_like(front)
        low[s:] = front[:-s]
        depth = np.where(low > side, s / steps, depth)
        side = np.maximum(side, low)
    dist = ndimage.distance_transform_edt(side < .5)
    ink = np.clip(outline * px - dist + .5, 0, 1)
    shadow = ndimage.gaussian_filter(np.roll(ink, int(.07 * px), 0), .07 * px) * .5
    return {"front": front, "side": side, "deep": 1 - .34 * depth, "dark": dark, "lift": lift, "shine": shine * front, "ink": ink, "shadow": shadow, "sd": sd}


def shrink(rgb, a):
    """down to sheet size, colour and cover apart, so clear pixels do not darken the edge"""
    h, w = a.shape[0] // K, a.shape[1] // K
    box = lambda v: v[: h * K, : w * K].reshape(h, K, w, K, -1).mean((1, 3))
    cover = box(a[..., None])
    col = box(rgb * a[..., None]) / np.maximum(cover, 1e-4)
    idx = ndimage.distance_transform_edt(cover[..., 0] < .02, return_distances=False, return_indices=True)
    return np.concatenate([col[tuple(idx)], cover], -1)


def over(rgb, a, rgb2, a2):
    """(rgb2, a2) over (rgb, a)"""
    out = a2 + a * (1 - a2)
    return (rgb2 * a2[..., None] + rgb * (a * (1 - a2))[..., None]) / np.maximum(out, 1e-5)[..., None], out


def save(name, sheet):
    im = Image.fromarray((np.clip(sheet, 0, 1) * 255 + .5).astype("uint8"), "RGBA")
    im.save(UI / f"{name}.png", optimize=True)
    print("wrote", name, im.size)


def feathers():
    sheets = {n: np.zeros((SHEET, SHEET, 4), np.float32) for n in ("tree_feather", "tree_feather_gloss", "tree_feather_frost", "tree_feather_glow")}
    ink = np.array(INK, np.float32) / 255
    for name, f in FEATHERS.items():
        m, t, v, lead, trail = blade(f)
        px = U * K
        x = t * f["L"]
        reach = np.where(v < 0, -v / np.maximum(lead, 1e-3), v / np.maximum(trail, 1e-3))  # 0 on the shaft, 1 at the vane's edge
        # the spine stands up and thins toward the tip; the barbs are soft ridges that leave it toward the tip
        spine = .080 * np.exp(-(v / (.056 * (1.3 - .85 * t))) ** 2) * (1 - smooth(t, .84, .97))
        barb = np.cos(2 * np.pi * (x - np.abs(v) * 1.45) / .27)
        barb = .0085 * barb * smooth(np.abs(v), .05, .2) * smooth(t, .10, .3) * (1 - smooth(t, .88, .99))
        s = sculpt(m, px, BEVEL, DROP, OUTLINE, spine, .10, barb)
        # greys to tint: the leading vane is the lit one, the groove beside the spine a little darker
        ramp = (1 - .09 * smooth(v, -.05, .5)) * (1 - .12 * np.exp(-((v - .10) / .07) ** 2))
        shade = np.clip(1 - .34 * smooth(s["dark"], 0, .95) + .10 * smooth(s["lift"], 0, .4), 0, 1.06)
        front = np.clip(ramp * shade, 0, 1)
        shaft = np.exp(-(v / (.050 * (1.3 - .85 * t))) ** 2) * (1 - smooth(t, .84, .97)) * .75  # a pale shaft, whatever the tint
        front = front[..., None] * np.ones(3)
        fr = s["front"][..., None]
        body = np.array([.46, .48, .58]) * s["deep"][..., None] * (1 - fr) + front * fr
        rgb, a = np.ones(m.shape + (3,), np.float32) * ink, np.maximum(s["ink"], s["shadow"])
        rgb, a = over(rgb, a, body, s["side"])
        # shine: the coat's highlights and one long soft streak down the leading vane
        mid = -.50 * lead
        streak = np.exp(-((v - mid) / (.17 * np.maximum(lead, .05))) ** 2) * smooth(t, .30, .52) * (1 - smooth(t, .84, .95))
        shine = np.clip(np.maximum(np.maximum(s["shine"] * .92, streak * .62), shaft * .62) * s["front"], 0, 1)
        # ice: pale, bright at the rim, the same spine and barbs, a soft steel edge; nearly opaque, or the notches of the
        # feathers behind it show through as crossed lines
        rim = 1 - smooth(s["sd"], .0, .20)
        icy = .74 - .34 * smooth(v, -.02, .16) + .24 * rim - .75 * smooth(s["dark"], 0, .95) + .35 * smooth(s["lift"], 0, .3)
        icy = np.clip(icy + .6 * shaft + .45 * streak + .5 * s["shine"] + 9 * barb * s["front"], 0, 1)[..., None]
        ice = np.array([.60, .77, 1.0]) * (1 - icy) + np.ones(3) * icy
        ia = np.clip((.955 + .04 * rim) * s["front"], 0, 1)
        edge = np.clip(OUTLINE * .8 * px - ndimage.distance_transform_edt(~m) + .5, 0, 1)
        frgb, fa = np.ones(m.shape + (3,), np.float32) * np.array([.20, .36, .74]), np.maximum(edge * .80, s["shadow"] * .55)
        frgb, fa = over(frgb, fa, ice, ia)
        glow = np.clip(ndimage.gaussian_filter(np.clip(.13 * px - ndimage.distance_transform_edt(~m), 0, 1), .085 * px) * 1.15, 0, 1)
        cw, ch = cell(f)
        for key, (c, al) in {"tree_feather": (rgb, a), "tree_feather_gloss": (np.ones_like(rgb), shine), "tree_feather_frost": (frgb, fa), "tree_feather_glow": (np.ones_like(rgb), glow)}.items():
            sheets[key][f["y"]: f["y"] + ch, :cw] = shrink(c, al)
        print(name, "cell", cw, ch)
    for n, s in sheets.items():
        save(n, s)


def arm_at(t):
    a = 1 - t
    return tuple(a ** 3 * ARM[0][k] + 3 * a * a * t * ARM[1][k] + 3 * a * t * t * ARM[2][k] + t ** 3 * ARM[3][k] for k in (0, 1))


def edge_at(s):
    ca, sa = np.cos(np.pi / 2 * (1 - s)), np.sin(np.pi / 2 * (1 - s))
    (cx, cy), (rx, ry), p = EDGE["c"], EDGE["r"], EDGE["p"]
    return cx + rx * max(ca, 0) ** (2 / p), cy + ry * max(sa, 0) ** (2 / p)


def ramp(stops, v):
    """a colour ramp over 0..1: how a material goes from its shade to its light"""
    at = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(v, at, [c[i] / 255 for c in stops]) for i in range(3)], -1)


GOLD = [(120, 52, 0), (206, 104, 4), (255, 168, 20), (255, 214, 70), (255, 246, 176)]
MATS = {  # shade to light
    "green": [(4, 70, 40), (10, 132, 66), (34, 192, 92), (128, 240, 120), (226, 255, 206)],
    "blue": [(4, 40, 128), (10, 90, 208), (28, 154, 246), (112, 222, 255), (220, 250, 255)],
    "violet": [(44, 8, 116), (98, 36, 206), (156, 84, 250), (212, 152, 255), (250, 230, 255)],
    "gold": GOLD,
    "ice": [(92, 136, 208), (142, 182, 236), (190, 216, 250), (226, 240, 255), (255, 255, 255)],
}


def lit(height, px):
    """normals of a height field (units) and how much light, coat shine and rim light each point gets"""
    gy, gx = np.gradient(ndimage.gaussian_filter(height, .012 * px) * px)
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    light = np.array([-.30, .74, .60]) / np.linalg.norm([-.30, .74, .60])
    diff = np.clip(n @ light, 0, 1)
    refl = 2 * n[..., 2:] * n - np.array([0, 0, 1])
    shine = np.zeros_like(height)
    for vec, size, soft, power in (((-.36, .74, .56), .93, .05, 1.0), ((.50, .72, .48), .955, .03, .5), ((.10, -.78, .62), .95, .04, .35)):
        vec = np.array(vec) / np.linalg.norm(vec)
        shine = np.maximum(shine, smooth(refl @ vec, size - soft, size + soft) * power)
    return n, diff, shine


def stage(w, h):
    """an empty picture of w by h units and its coordinates, (0, 0) in the middle"""
    W, H = int(w * U) * K, int(h * U) * K
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), (xs + .5 - W / 2) / (U * K), (ys + .5 - H / 2) / (U * K)


def ground(rgb, a, mask, outline=OUTLINE, shadow=.5, drop=.07, colour=None):
    """ink and a soft shadow under a mask"""
    px = U * K
    ink = np.clip(outline * px - ndimage.distance_transform_edt(~mask) + .5, 0, 1)
    dark = ndimage.gaussian_filter(np.roll(ink, int(drop * px), 0), .06 * px) * shadow
    c = np.ones(3) * (np.array(colour or INK) / 255)
    return over(rgb, a, np.broadcast_to(c, rgb.shape), np.maximum(ink, dark))


def whites(f):
    """one white down feather, pale blue at the quill"""
    m, t, v, lead, trail = blade(f)
    px = U * K
    spine = .075 * np.exp(-(v / (.05 * (1.3 - .85 * t))) ** 2) * (1 - smooth(t, .8, .95))
    barb = .0075 * np.cos(2 * np.pi * (t * f["L"] - np.abs(v) * 1.45) / .25) * smooth(np.abs(v), .05, .2) * (1 - smooth(t, .85, .98))
    s = sculpt(m, px, .30, .10, .042, spine, .10, barb)
    front = np.clip((1 - .10 * smooth(v, -.05, .5)) * (1 - .30 * smooth(s["dark"], 0, .95) + .10 * smooth(s["lift"], 0, .4)), 0, 1)[..., None]
    front = front * np.stack([np.interp(t, [.2, .8], [c0, c1]) for c0, c1 in ((.66, 1), (.80, 1), (1, 1))], -1)
    fr = s["front"][..., None]
    rgb, a = over(np.ones(m.shape + (3,), np.float32) * np.array(INK) / 255, np.maximum(s["ink"], s["shadow"] * .9), np.array([.42, .54, .84]) * s["deep"][..., None] * (1 - fr) + front * fr, s["side"])
    rgb, a = over(rgb, a, np.ones_like(rgb), s["shine"] * .9)
    return np.dstack([rgb, a])


def wing():
    """the gold arm over three rows of white down; WING says which part of the tree the picture covers"""
    f = {"L": 2.5, "W": 1.36, "bend": .04, "cuts": []}
    down = Image.fromarray((np.clip(whites(f), 0, 1) * 255 + .5).astype("uint8"), "RGBA")
    px = U * K
    size, k2 = SHEET * 2, SHEET * 2 / WING[2]  # laid out at twice the sheet's size
    at = lambda p: ((p[0] - WING[0]) * k2, (p[1] - WING[1]) * k2)
    sheet = Image.new("RGBA", (size, size))
    y_shaft = (PAD + f["bend"] * f["L"] + f["W"] * .42) * px - down.height / 2
    for deep, n, wide in ((.50, 13, 1.30), (.35, 12, 1.16), (.215, 11, 1.0)):
        for i in range(n - 1, -1, -1):
            q = i / (n - 1)
            r, e = arm_at(q ** EDGE["gamma"] * .985), edge_at(q)
            far = deep * (1 - .26 * q)
            tip = (r[0] + (e[0] - r[0]) * far, r[1] + (e[1] - r[1]) * far)
            ln = float(np.hypot(tip[0] - r[0], tip[1] - r[1]))
            ux, uy = (tip[0] - r[0]) / ln, (tip[1] - r[1]) / ln
            kx, ky = max(ln, 1.0) / f["L"] * k2 / px, wide / f["W"] * k2 / px
            im = down.resize((round(down.width * kx), round(down.height * ky)), Image.LANCZOS)
            mid = (tip[0] - ux * max(ln, 1.0) / 2, tip[1] - uy * max(ln, 1.0) / 2)
            cx, cy = at(mid)
            cx, cy = cx + uy * y_shaft * ky, cy - ux * y_shaft * ky
            im = im.convert("RGBa").rotate(-np.degrees(np.arctan2(uy, ux)), Image.BICUBIC, expand=True).convert("RGBA")
            sheet.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
    # the arm: a gold tube that tapers from the shoulder to the tip, a raised strap along it, round studs like the chest's
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32)
    x, y = (xs + .5) / k2 + WING[0], (ys + .5) / k2 + WING[1]
    seeds, along = np.ones((size, size), bool), np.zeros((size, size), np.float32)
    for q in np.linspace(0, 1, 12000):
        c, r = (int(v) for v in at(arm_at(q)))
        seeds[r, c], along[r, c] = False, q
    d, (iy, ix) = ndimage.distance_transform_edt(seeds, return_indices=True)
    d, q = ndimage.gaussian_filter(d, 1.5) / k2, ndimage.gaussian_filter(along[iy, ix], 8)
    r = np.interp(q, [0, .10, .45, .8, 1], [.46, .50, .42, .27, .13])
    mask = d < r
    tube = np.sqrt(np.clip(r * r - d * d, 0, None))
    tube += .045 * smooth(r * .56 - d, -.02, .02) - .05 * np.exp(-((d - r * .74) / .022) ** 2)
    for i in range(STUDS):
        c = arm_at(stud_at(i))
        rr = float(np.interp(stud_at(i), [0, .5, 1], [.24, .19, .085]))
        dd = np.hypot(x - c[0], y - c[1])
        tube = np.maximum(tube, (np.interp(stud_at(i), [0, .5, 1], [.50, .42, .15]) + np.sqrt(np.clip(rr * rr - dd * dd, 0, None))) * (dd < rr)) - .05 * np.exp(-((dd - rr * 1.12) / .025) ** 2)
    n, diff, shine = lit(tube, k2)
    col = ramp(GOLD, np.clip(.06 + .92 * diff + .10 * n[..., 1], 0, 1))
    col = col * (1 - shine[..., None] * .85) + shine[..., None] * .85
    ink = np.clip(.052 * k2 - ndimage.distance_transform_edt(~mask) + .5, 0, 1)
    dark = ndimage.gaussian_filter(np.roll(ink, int(.12 * k2), 0), .09 * k2) * .55
    base = np.asarray(sheet, np.float32) / 255
    rgb, a = over(base[..., :3], base[..., 3], np.broadcast_to(np.array(INK) / 255, base[..., :3].shape), np.maximum(ink, dark * (base[..., 3] > .02)))
    rgb, a = over(rgb, a, col, ndimage.gaussian_filter(mask.astype(np.float32), .7))
    out = Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255 + .5).astype("uint8"), "RGBA").convert("RGBa").resize((size // 2, size // 2), Image.LANCZOS).convert("RGBA")
    out.save(UI / "tree_wing.png", optimize=True)
    print("wrote tree_wing", out.size)


STUDS = 12  # studs along the arm; the game lights them up as the wing's ladders fill


def stud_at(i):
    return .05 + .90 * (i / (STUDS - 1)) ** .92


def disc(pic, cx, cy, r, mat, bezel, facets=0, rim=.17, studs=0):
    """a cabochon (or a cut gem) in a rounded metal bezel, on ink and shadow"""
    rgb, a, x, y = pic
    px = U * K
    d = np.hypot(x - cx, y - cy)
    rgb, a = ground(rgb, a, d < r)
    ri = r - rim
    ring = np.sqrt(np.clip((rim / 2) ** 2 - (d - (r - rim / 2)) ** 2, 0, None)) * 1.25
    if studs:
        for i in range(studs):
            an = 2 * np.pi * (i + .5) / studs
            dd = np.hypot(x - cx - np.cos(an) * (r - rim / 2), y - cy - np.sin(an) * (r - rim / 2))
            ring = np.maximum(ring, rim * .35 + np.sqrt(np.clip((rim * .36) ** 2 - dd ** 2, 0, None)) * (dd < rim * .36))
    n, diff, shine = lit(np.where(d > ri, ring, 0), px)
    metal = ramp(MATS[bezel], np.clip(.05 + .95 * diff + .08 * n[..., 1], 0, 1))
    metal = metal * (1 - shine[..., None] * .8) + shine[..., None] * .8
    rgb, a = over(rgb, a, metal, np.clip((r - d) * px + .5, 0, 1))
    rgb, a = over(rgb, a, np.broadcast_to(ramp(MATS[mat], np.float32(0)) * .55, rgb.shape), np.clip((ri + .02 - d) * px + .5, 0, 1))  # the seat's dark line
    rs = ri - .02
    u, v = (x - cx) / rs, (y - cy) / rs
    if facets:  # a cut stone: a flat table and two rings of facets, each with one tone, light from the top left
        an = np.arctan2(v, u)
        step = 2 * np.pi / facets
        k0 = np.floor(an / step + .5) * step  # the middle of this sector
        flat = np.hypot(u, v) * np.cos(an - k0) / np.cos(step / 2)
        k1 = (np.floor(an / step) + .5) * step
        star = np.hypot(u, v) * np.cos(an - k1) / np.cos(step / 2)
        table, crown = flat < .52, (star < .80) & (flat >= .52)
        toward = lambda k: .5 + .5 * np.cos(k - np.radians(-118))
        val = np.where(table, .60 + .22 * (-.45 * u - .75 * v), np.where(crown, .34 + .62 * toward(k1), .22 + .60 * toward(k0)))
        edge = np.minimum(np.abs(flat - .52), np.abs(star - .80) + (flat < .52))
        val = val + .20 * np.exp(-(edge / .022) ** 2)
        stone = ramp(MATS[mat], np.clip(val, 0, 1))
        glint = smooth(-(u * .55 + v * .84), .28, .34) * (1 - smooth(-(u * .55 + v * .84), .44, .50)) * table
        stone = stone + (1 - stone) * (glint * .55)[..., None]
    else:  # a dome lit from the top, its light gathering again at the bottom
        rr = np.clip(np.hypot(u, v), 0, 1)
        val = .50 - .30 * v - .26 * rr ** 3 + .55 * np.exp(-((v - .62) ** 2 / .10 + u ** 2 / .35)) * .55
        stone = ramp(MATS[mat], np.clip(val, 0, 1))
        cap = smooth(1 - ((u / .70) ** 2 + ((v + .46) / .34) ** 2), 0, .30) * np.clip(.80 - (v + .75) * .9, 0, 1)
        stone = stone + (1 - stone) * cap[..., None]
    rgb, a = over(rgb, a, np.clip(stone, 0, 1), np.clip((rs - d) * px + .5, 0, 1))
    return rgb, a, x, y


def heart_field(x, y, w, h):
    """signed distance (units) of a plump heart of about w by h with its middle at (0, 0): from a fine outline"""
    px = U * K
    t = np.linspace(0, 2 * np.pi, 2400)
    hx = np.sin(t) ** 3
    hy = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 15.2
    hx, hy = hx * w / 2, (hy + .02) * h / 2
    from PIL import ImageDraw
    H, W = x.shape
    im = Image.new("L", (W, H))
    ImageDraw.Draw(im).polygon([(float(a), float(b)) for a, b in zip(hx * px + W / 2, hy * px + H / 2)], fill=255)
    m = ndimage.gaussian_filter(np.asarray(im, np.float32) / 255, .05 * px) > .5
    return (ndimage.distance_transform_edt(m) - ndimage.distance_transform_edt(~m)) / px


def heart():
    """the hub: a gold heart round a glowing amber heart, 3.9 x 3.7 units"""
    rgb, a, x, y = stage(4.4, 4.4)
    px = U * K
    sd = heart_field(x, y, 3.9, 3.7)
    rgb, a = ground(rgb, a, sd > 0, .065, .55, .10)
    rim = .34
    tube = np.sqrt(np.clip((rim / 2) ** 2 - (sd - rim / 2) ** 2, 0, None)) * 1.3
    inside = np.clip(sd - rim, 0, None)
    gem = .62 * np.sqrt(np.clip(1 - (1 - np.clip(inside / .62, 0, 1)) ** 2, 0, 1)) + .10 * inside
    n, diff, shine = lit(np.where(sd < rim, tube, 0), px)
    metal = ramp(GOLD, np.clip(.05 + .95 * diff + .08 * n[..., 1], 0, 1))
    metal = metal * (1 - shine[..., None] * .85) + shine[..., None] * .85
    rgb, a = over(rgb, a, metal, np.clip(sd * px + .5, 0, 1))
    rgb, a = over(rgb, a, np.broadcast_to(np.array([.45, .16, .0]), rgb.shape), np.clip((sd - rim + .025) * px + .5, 0, 1))
    n, diff, shine = lit(ndimage.gaussian_filter(gem, .02 * px), px)
    glow = np.exp(-(x ** 2 / 1.3 + (y - .15) ** 2 / 1.0))  # light from within
    amber = [(196, 66, 0), (255, 120, 0), (255, 170, 14), (255, 214, 64), (255, 248, 190)]
    body = ramp(amber, np.clip(.10 + .62 * diff + .34 * glow - .10 * y / 2, 0, 1))
    body = body + (1 - body) * np.clip(shine * .95, 0, 1)[..., None]
    rgb, a = over(rgb, a, np.clip(body, 0, 1), np.clip((sd - rim) * px + .5, 0, 1))
    return shrink(rgb, a)


PARTS = {  # cell on tree_parts: left, top, width, height (px)
    "heart": (0, 0, 440, 440),
    "medal_green": (444, 0, 280, 280), "medal_blue": (728, 0, 280, 280), "medal_violet": (444, 284, 280, 280),
    "rump": (0, 444, 440, 330),
    "node_green": (728, 284, 144, 144), "node_blue": (876, 284, 144, 144), "node_violet": (728, 432, 144, 144), "node_gold": (876, 432, 144, 144), "node_ice": (728, 580, 144, 144),
    "stud": (876, 580, 64, 64), "light": (444, 580, 192, 192),
    "gem_green": (0, 784, 200, 200), "gem_blue": (204, 784, 200, 200), "gem_violet": (408, 784, 200, 200), "gem_gold": (612, 784, 200, 200), "gem_ice": (816, 784, 200, 200),
}


def parts():
    sheet = np.zeros((SHEET, SHEET, 4), np.float32)

    def put(name, cell_):
        x, y, w, h = PARTS[name]
        sheet[y: y + h, x: x + w] = cell_[:h, :w]
    put("heart", heart())
    for c in ("green", "blue", "violet"):
        put("medal_" + c, shrink(*disc(stage(2.8, 2.8), 0, 0, 1.15, c, "gold", rim=.27, studs=16)[:2]))
    for c in ("green", "blue", "violet", "gold", "ice"):
        metal = "ice" if c == "ice" else "gold"
        put("gem_" + c, shrink(*disc(stage(2.0, 2.0), 0, 0, .74, c, metal, facets=8, rim=.15)[:2]))
        put("node_" + c, shrink(*disc(stage(1.44, 1.44), 0, 0, .53, c, metal, rim=.10)[:2]))
    _, _, x, y = stage(.64, .64)
    d = np.hypot(x, y)
    put("stud", shrink(np.ones(x.shape + (3,)), np.clip(np.exp(-(d / .14) ** 2) * 1.1, 0, 1) * (d < .31)))
    _, _, x, y = stage(1.92, 1.92)
    d = np.hypot(x, y) / .96
    put("light", shrink(np.ones(x.shape + (3,)), np.clip(1 - d, 0, 1) ** 2.2))
    put("rump", rump())
    save("tree_parts", sheet)


BOUGH = {"green": 0, "blue": 128, "violet": 256, "ice": 384}  # each strip's top on tree_bough (px); 128 high, 512 long
TURN = 256  # px along a strip after which its picture repeats: the game cuts pieces out of it anywhere


def bough():
    """the tree's limbs: four strips of a grown, twisting bough (one a group's colour and the frosted one), cut by the game
    into short pieces laid along a curve"""
    k = 3
    H, L = 128 * k, 512 * k
    ys, xs = np.mgrid[0:H, 0:L].astype(np.float32)
    x, y = (xs + .5) / k, (ys + .5) / k - 64
    a = 2 * np.pi * x / TURN
    top, low = 47 + 3.0 * np.sin(a + 1) + 2.0 * np.sin(2 * a), 47 + 3.0 * np.sin(a + 3.6) + 2.0 * np.sin(3 * a + 1)
    v = np.where(y < 0, y / top, y / low)  # -1 the upper edge .. 1 the lower
    m = np.abs(v) < 1
    # two thick strands that wind round each other, a lazy half turn a picture
    lay_ = np.arcsin(np.clip(v, -.999, .999)) / np.pi  # -.5 .. .5 round the front of the limb
    w = np.modf(x / TURN * 2 - lay_ * 1.15 + 8)[0]  # where across its strand a point is
    strand = np.sqrt(np.clip(1 - (2 * np.abs(w - .5)) ** 2.6, 0, 1))
    grooves = 1 - smooth(np.minimum(w, 1 - w), .0, .085)
    grain = np.sin((w + .10 * np.sin(a)) * 2 * np.pi * 4) * smooth(np.minimum(w, 1 - w), .06, .2)
    height = 40 * np.sqrt(np.clip(1 - v * v, 0, 1)) + 11 * strand + .55 * grain
    n, diff, shine = lit(height / U, U * k)
    out = np.zeros((512, 512, 4), np.float32)
    stops = {"green": [(2, 62, 40), (8, 128, 62), (32, 196, 84), (140, 250, 110), (236, 255, 206)],
             "blue": [(4, 34, 122), (6, 88, 214), (24, 156, 252), (110, 228, 255), (224, 252, 255)],
             "violet": [(44, 8, 112), (98, 34, 208), (160, 82, 254), (216, 154, 255), (252, 232, 255)],
             "ice": [(92, 130, 208), (138, 176, 236), (182, 210, 252), (218, 235, 255), (250, 253, 255)]}
    for name, at in BOUGH.items():
        ice = name == "ice"
        val = .02 + .66 * diff + .10 * n[..., 1] - .26 * grooves - .16 * smooth(v, .1, .95)
        col = ramp(stops[name], np.clip(val, 0, 1))
        gloss = np.exp(-((v + .52 + .07 * np.sin(a * 2)) / .10) ** 2) * (.35 + .65 * strand) * (1 - grooves)  # one long highlight, broken by the strands
        back = np.exp(-((v - .80) / .10) ** 2) * (1 - grooves)  # light from below along its foot, in its own colour
        col = col + (ramp(stops[name], np.float32(.74)) - col) * (.55 * back)[..., None]
        col = col + (1 - col) * np.clip(np.maximum(shine * .45, gloss * .72), 0, 1)[..., None]
        edge = np.array((70, 104, 184) if ice else INK) / 255
        d = ndimage.distance_transform_edt(~np.concatenate([m, m, m], 1))[:, L:2 * L] / k
        ink = np.clip((6.5 if ice else 8.5) - d + .5, 0, 1)
        # no shadow: the pieces overlap and it would show twice there
        rgb, al = over(np.broadcast_to(edge, m.shape + (3,)).astype(np.float32), ink * (.85 if ice else 1), col, ndimage.gaussian_filter(m.astype(np.float32), .5 * k, mode=("constant", "wrap")))
        box = lambda q: q.reshape(128, k, 512, k, -1).mean((1, 3))
        cover = box(al[..., None])
        tone_ = box(rgb * al[..., None]) / np.maximum(cover, 1e-4)
        idx = ndimage.distance_transform_edt(cover[..., 0] < .02, return_distances=False, return_indices=True)
        out[at:at + 128] = np.concatenate([tone_[tuple(idx)], cover], -1)
    save("tree_bough", out)


def rump():
    """the tail's own down: a small fan of white feathers that comes out from under the tail's medallion, 4.4 x 3.3 units, the
    fan's middle at (2.2, .5)"""
    f = {"L": 1.9, "W": 1.16, "bend": .02, "cuts": []}
    one = Image.fromarray((np.clip(whites(f), 0, 1) * 255 + .5).astype("uint8"), "RGBA")
    k2 = 2 * U
    sheet = Image.new("RGBA", (int(4.4 * k2), int(3.3 * k2)))
    y_shaft = ((PAD + f["bend"] * f["L"] + f["W"] * .42) * U * K - one.height / 2) * 2 / K
    for ln, turns in ((2.12, (78, 52, 26, 0)), (1.70, (65, 39, 13))):
        for turn in turns:
            an = np.radians(90 - turn)
            ux, uy = np.cos(an), np.sin(an)
            im = one.resize((round(one.width * ln / f["L"] * 2 / K), round(one.height * 2 / K)), Image.LANCZOS).convert("RGBa").rotate(-(90 - turn), Image.BICUBIC, expand=True).convert("RGBA")
            cx, cy = 2.2 * k2 + ux * ln / 2 * k2 + uy * y_shaft, .5 * k2 + uy * ln / 2 * k2 - ux * y_shaft
            for flip in (False, True) if turn else (False,):
                pic = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
                layer = Image.new("RGBA", sheet.size)
                layer.paste(pic, (round((sheet.width - cx if flip else cx) - im.width / 2), round(cy - im.height / 2)))
                sheet.alpha_composite(layer)
    im = sheet.convert("RGBa").resize((440, 330), Image.LANCZOS).convert("RGBA")
    return np.asarray(im, np.float32) / 255


def cloud(rng, rgb, a, cx, cy, w, h, top, base, sink, q, wrap=0, foot=None):
    """one painted cloud over the picture: a run of lobes on an arch, one soft silhouette, white along its upper edge and
    melting into `base` further in; under cy + sink it has faded away (foot: a flat soft underside instead)"""
    H, W = a.shape
    n = max(3, int(round(w / (h * .62))))
    lobes = []
    for i in range(n):
        u = -1 + 2 * (i + .5) / n
        r = h * (.34 + .26 * (1 - u * u)) * rng.uniform(.86, 1.18)
        lobes.append((cx + u * w * .5, cy - h * (1 - abs(u) ** 1.9) * rng.uniform(.86, 1.06) + r, r))
    if foot is None:  # lobes step down and out on both sides, so no cloud ends in a wall
        for side in (-1, 1):
            for j in range(1, 5):
                lobes.append((cx + side * (w * .5 + j * h * .40), cy + h * (.05 + .42 * j) + h * .4, h * rng.uniform(.36, .50)))
    x0, x1 = int((cx - w * .5 - h * 2.4) * q), int((cx + w * .5 + h * 2.4) * q)
    y0, y1 = max(0, int((cy - h * 1.5) * q)), min(H, int((cy + sink + h * .4) * q))
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    x, y = (xs + .5) / q, (ys + .5) / q
    m = np.zeros(x.shape, bool)
    for lx, ly, r in lobes:
        m |= (np.hypot(x - lx, y - ly) < r) | ((np.abs(x - lx) < r) & (y > ly) & (foot is None))
    if foot is not None:  # a small cloud far off: a long flat base under the lobes
        m = (m & (y < cy)) | (((x - cx) / (w * .56)) ** 2 + ((y - cy) / (h * .16)) ** 2 < 1)
    soft = ndimage.gaussian_filter(m.astype(np.float32), h * .035 * q)  # the valleys between the lobes close a little
    m = soft > .5
    d = ndimage.distance_transform_edt(np.pad(m, ((0, 1), (0, 0)), constant_values=True))[:-1] / q
    lit_ = np.exp(-(d / (h * .36)) ** 1.15)
    lit_ = np.clip(lit_ + .30 * np.exp(-(d / (h * .07)) ** 1.3), 0, 1)[..., None]
    col = base + (top - base) * lit_
    cover = np.clip((soft - .5) * (h * .035 * q) * 1.6 + .5, 0, 1) * (1 - smooth(y, cy + sink * .35, cy + sink))
    if foot is not None:
        cover = np.clip((soft - .5) * (h * .035 * q) * 1.6 + .5, 0, 1) * (1 - .85 * smooth(y, cy - h * .5, cy + h * .30)) * foot
    idx = np.arange(x0, x1)
    keep = np.ones(len(idx), bool) if wrap else (idx >= 0) & (idx < W)
    ix = idx % W if wrap else np.clip(idx, 0, W - 1)
    rows = np.arange(y0, y1)[:, None]
    ix, col, cover = ix[keep], col[:, keep], cover[:, keep]
    rgb[rows, ix], a[rows, ix] = over(rgb[rows, ix], a[rows, ix], col, cover)


def sky():
    """the painted sky behind the wings (1024 x 680) and the cloud bank that drifts in front of it (1024 x 300, wraps)"""
    W, H, q = 1024, 680, 2
    rng = np.random.default_rng(8)
    ys, xs = np.mgrid[0:H * q, 0:W * q].astype(np.float32)
    x, y = (xs + .5) / q, (ys + .5) / q
    stops = [(0, (34, 92, 232)), (.24, (52, 134, 250)), (.46, (104, 190, 255)), (.62, (160, 222, 255)), (.76, (206, 240, 255)), (1, (190, 230, 255))]
    rgb = np.stack([np.interp(y / H, [k for k, _ in stops], [c[i] / 255 for _, c in stops]) for i in range(3)], -1).astype(np.float32)
    # the light: a broad glow behind the heart and shafts that fall from the upper right
    glow = np.exp(-(((x - W * .5) / (W * .36)) ** 2 + ((y - H * .47) / (H * .34)) ** 2))[..., None]
    rgb = rgb + (np.array([1.0, .985, .90]) - rgb) * glow * .50
    an = np.arctan2(y + H * .30, W * .86 - x)
    beams = sum(np.exp(-((an - c) / w) ** 2) * k for c, w, k in ((.62, .030, .5), (.74, .050, .9), (.90, .035, .6), (1.04, .060, .8), (1.22, .040, .5)))
    beams = beams * np.clip(1 - np.hypot(x - W * .86, y + H * .30) / (H * 1.35), 0, 1)
    rgb = rgb + (np.array([1.0, .97, .84]) - rgb) * np.clip(beams * .55, 0, 1)[..., None]
    c = lambda *v: np.array(v, np.float32) / 255
    a = np.ones(x.shape, np.float32)
    rgb = rgb.astype(np.float32)
    bowl = lambda cx, y0, rise: y0 - rise * abs(2 * cx / W - 1) ** 2.0
    for cx, cy, w, h, k in ((150, 176, 190, 40, .62), (905, 150, 170, 36, .55), (300, 96, 110, 22, .40), (770, 262, 110, 22, .42)):  # small clouds far off
        cloud(rng, rgb, a, cx, cy, w, h, c(250, 253, 255), c(168, 214, 255), h * .55, q, foot=k)
    for y0, rise, w, h, step, top, base, sink in (
            (500, 150, (120, 200), (34, 50), 70, c(150, 208, 255), c(110, 182, 250), 60),
            (556, 186, (150, 240), (44, 64), 92, c(196, 230, 255), c(122, 192, 252), 80),
            (622, 220, (180, 300), (58, 84), 120, c(234, 247, 255), c(138, 202, 253), 100),
            (712, 262, (240, 380), (78, 112), 150, c(255, 255, 255), c(158, 212, 254), 130)):
        for cx in sorted(np.arange(-40, W + 80, step), key=lambda v: bowl(v, y0, rise)):  # the ones on the sides stand further back
            cx = cx + rng.uniform(-.25, .25) * step
            cloud(rng, rgb, a, cx, bowl(cx, y0, rise) + rng.uniform(-10, 10), rng.uniform(*w), rng.uniform(*h), top, base, sink, q)
    behind = (np.exp(-((x - W * .5) / (W * .17)) ** 2) * smooth(y / H, .52, .74) * .42)[..., None]  # a deeper blue behind the tail, so its frosted feathers stand out
    rgb = rgb * (1 - behind) + c(74, 152, 246) * behind
    edge = np.clip(np.abs(2 * x / W - 1) ** 3.2 * .55 + np.clip(.22 - y / H, 0, 1) * 1.1, 0, .72)[..., None]  # deep blue corners hold the picture
    rgb = rgb * (1 - edge) + rgb * c(66, 126, 236) * edge
    small = np.clip(rgb, 0, 1).reshape(H, q, W, q, 3).mean((1, 3))
    small += np.random.default_rng(1).uniform(-.5, .5, small.shape) / 255  # no bands in the gradient
    Image.fromarray((np.clip(small, 0, 1) * 255 + .5).astype("uint8"), "RGB").save(UI / "tree_sky.png", optimize=True)
    H = 300
    rgb, a = np.ones((H * q, W * q, 3), np.float32), np.zeros((H * q, W * q), np.float32)
    for y0, w, h, n, top, base in ((150, (230, 330), (70, 96), 6, c(236, 248, 255), c(150, 210, 254)), (236, (300, 420), (86, 120), 5, c(255, 255, 255), c(178, 223, 255))):
        for i in rng.permutation(n):
            cloud(rng, rgb, a, (i + rng.uniform(-.15, .15)) * W / n, y0 + rng.uniform(-14, 14), rng.uniform(*w), rng.uniform(*h), top, base, 180, q, wrap=W)
    # the game tiles the bank: its opaque foot (always under the window's edge) fades out, or it shows again as a line over
    # the clouds' tops; clear pixels keep the nearest cloud's colour, or the tops get a dark rim
    k = np.dstack([rgb * a[..., None], a]).reshape(H, q, W, q, 4).mean((1, 3))
    cover = k[..., 3:] * (1 - smooth(np.arange(H), H - 60, H - 20))[:, None, None]
    idx = ndimage.distance_transform_edt(k[..., 3] < .02, return_distances=False, return_indices=True)
    out = np.concatenate([(k[..., :3] / np.maximum(k[..., 3:], 1e-4))[tuple(idx)], cover], -1)
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype("uint8"), "RGBA").save(UI / "tree_clouds.png", optimize=True)
    print("wrote tree_sky tree_clouds")


def main():
    want = sys.argv[1:] or ["feathers", "wing", "parts", "sky"]
    for w in want:
        globals()[w]()


if __name__ == "__main__":
    main()
