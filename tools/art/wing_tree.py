"""The relief and the gloss that the Sky Tree's art is made with, the same treatment as the title's letters
(tools/art/title_font.py): it comes from the shape's distance field, with a fat rounded edge, a glossy coat, a side that drops, one
navy outline and a soft shadow on whatever lies behind. Used by tree_nodes.py (sculpt, ramp, stage ...), wing_looks.py and
ui_rewards_art.py (blade).

    python tools/art/wing_tree.py        writes assets/ui/tree_clouds.png, the cloud bank of the Settings window"""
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
OUTLINE = 0.052  # units: the ink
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


def ramp(stops, v):
    """a colour ramp over 0..1: how a material goes from its shade to its light"""
    at = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(v, at, [c[i] / 255 for c in stops]) for i in range(3)], -1)


GOLD = [(120, 52, 0), (206, 104, 4), (255, 168, 20), (255, 214, 70), (255, 246, 176)]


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


def cloud(rng, rgb, a, cx, cy, w, h, top, base, sink, q):
    """one painted cloud over the picture, which wraps: a run of lobes on an arch, one soft silhouette, white along its upper edge and
    melting into `base` further in; under cy + sink it has faded away"""
    H, W = a.shape
    n = max(3, int(round(w / (h * .62))))
    lobes = []
    for i in range(n):
        u = -1 + 2 * (i + .5) / n
        r = h * (.34 + .26 * (1 - u * u)) * rng.uniform(.86, 1.18)
        lobes.append((cx + u * w * .5, cy - h * (1 - abs(u) ** 1.9) * rng.uniform(.86, 1.06) + r, r))
    for side in (-1, 1):  # lobes step down and out on both sides, so no cloud ends in a wall
        for j in range(1, 5):
            lobes.append((cx + side * (w * .5 + j * h * .40), cy + h * (.05 + .42 * j) + h * .4, h * rng.uniform(.36, .50)))
    x0, x1 = int((cx - w * .5 - h * 2.4) * q), int((cx + w * .5 + h * 2.4) * q)
    y0, y1 = max(0, int((cy - h * 1.5) * q)), min(H, int((cy + sink + h * .4) * q))
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    x, y = (xs + .5) / q, (ys + .5) / q
    m = np.zeros(x.shape, bool)
    for lx, ly, r in lobes:
        m |= (np.hypot(x - lx, y - ly) < r) | ((np.abs(x - lx) < r) & (y > ly))
    soft = ndimage.gaussian_filter(m.astype(np.float32), h * .035 * q)  # the valleys between the lobes close a little
    m = soft > .5
    d = ndimage.distance_transform_edt(np.pad(m, ((0, 1), (0, 0)), constant_values=True))[:-1] / q
    lit_ = np.exp(-(d / (h * .36)) ** 1.15)
    lit_ = np.clip(lit_ + .30 * np.exp(-(d / (h * .07)) ** 1.3), 0, 1)[..., None]
    col = base + (top - base) * lit_
    cover = np.clip((soft - .5) * (h * .035 * q) * 1.6 + .5, 0, 1) * (1 - smooth(y, cy + sink * .35, cy + sink))
    ix = np.arange(x0, x1) % W
    rows = np.arange(y0, y1)[:, None]
    rgb[rows, ix], a[rows, ix] = over(rgb[rows, ix], a[rows, ix], col, cover)


def clouds():
    """the cloud bank of the Settings window (1024 x 300, wraps)"""
    W, q, c = 1024, 2, lambda *v: np.array(v, np.float32) / 255
    rng = np.random.default_rng(8)
    rng.random(1186)  # what the sky once painted before it used up, so the bank comes out as it is
    H = 300
    rgb, a = np.ones((H * q, W * q, 3), np.float32), np.zeros((H * q, W * q), np.float32)
    for y0, w, h, n, top, base in ((150, (230, 330), (70, 96), 6, c(236, 248, 255), c(150, 210, 254)), (236, (300, 420), (86, 120), 5, c(255, 255, 255), c(178, 223, 255))):
        for i in rng.permutation(n):
            cloud(rng, rgb, a, (i + rng.uniform(-.15, .15)) * W / n, y0 + rng.uniform(-14, 14), rng.uniform(*w), rng.uniform(*h), top, base, 180, q)
    # the game tiles the bank: its opaque foot (always under the window's edge) fades out, or it shows again as a line over
    # the clouds' tops; clear pixels keep the nearest cloud's colour, or the tops get a dark rim
    k = np.dstack([rgb * a[..., None], a]).reshape(H, q, W, q, 4).mean((1, 3))
    cover = k[..., 3:] * (1 - smooth(np.arange(H), H - 60, H - 20))[:, None, None]
    idx = ndimage.distance_transform_edt(k[..., 3] < .02, return_distances=False, return_indices=True)
    out = np.concatenate([(k[..., :3] / np.maximum(k[..., 3:], 1e-4))[tuple(idx)], cover], -1)
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype("uint8"), "RGBA").save(UI / "tree_clouds.png", optimize=True)
    print("wrote tree_clouds")


if __name__ == "__main__":
    clouds()
