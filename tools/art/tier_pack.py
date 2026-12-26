"""Packs the pet-tier art (tools/art/tier_props.py renders, tools/art/tier_paint.py paintings) into the textures the game
loads: a few 1024 px pictures in assets/textures/vfx/tier_*.png (listed in that folder's manifest, so tools/vfx_upload.py
uploads them) and src/client/UI/TierArt.luau, which says where each piece sits in them.
    python tools/art/tier_pack.py <folder with the pieces>"""
import json
import pathlib
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from tier_paint import SKIES, bleed, ramp  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
VFX = ROOT / "assets" / "textures" / "vfx"
LUAU = ROOT / "src" / "client" / "UI" / "TierArt.luau"
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
PAD = 5  # empty or repeated pixels round each piece, so a small picture never shows its neighbour

# texture -> [(piece, x, y, w, h[, frames wide, frames high])]: the piece is scaled to w x h (a flipbook is one piece)
W1 = 1024
LAYOUT = {
    "tier_sky": [(n, (i % 4) * 256, (i // 4) * 256, 256, 256) for i, n in enumerate(SKIES)]
    + [("glow", 256, 768, 128, 128), ("glint", 384, 768, 128, 128), ("mote", 256, 896, 128, 128), ("ember", 384, 896, 128, 128),
       ("shoot", 512, 768, 512, 64), ("ripple", 512, 832, 512, 192)],
    "tier_breeze": [("feather", 0, 0, 1024, 384, 4, 2), ("leaf0", 0, 384, 1024, 128, 8, 1), ("leaf1", 0, 512, 1024, 128, 8, 1),
                    ("tuft0", 0, 640, 342, 192), ("tuft1", 342, 640, 341, 192), ("tuft2", 683, 640, 341, 192), ("gust", 0, 832, 512, 192), ("comet", 512, 832, 512, 192)],
    "tier_water": [("wave0", 0, 0, 1024, 420), ("wave1", 0, 420, 1024, 420), ("shard0", 0, 840, 184, 184), ("shard1", 184, 840, 184, 184), ("shard2", 368, 840, 184, 184), ("branch", 552, 840, 472, 184)],
    "tier_rain": [("rain", 0, 0, 512, 512)],
    "tier_stars": [("stars", 0, 0, 512, 512)],
    "tier_funnel": [("funnel", 0, 0, 1024, 1024, 4, 2)],
    "tier_storm": [("bolt0", 0, 0, 256, 512), ("bolt1", 256, 0, 256, 512), ("bolt2", 512, 0, 256, 512), ("bolt3", 768, 0, 256, 512),
                   ("fireroad", 0, 512, 1024, 256), ("sun", 0, 768, 256, 256), ("planet_sea", 256, 768, 256, 256), ("planet_rock", 512, 768, 256, 256), ("bell", 768, 768, 256, 256)],
    "tier_flames": [("flamering", 0, 0, 1024, 1024, 4, 4)],
    "tier_fire": [("corona", 0, 0, 512, 512), ("firewheel", 512, 0, 512, 512), ("wheel", 0, 512, 512, 512), ("rays", 512, 512, 512, 512)],
    "tier_heaven": [("rose", 0, 0, 560, 560), ("wing", 560, 0, 464, 464), ("column", 560, 464, 224, 560), ("moon", 0, 560, 464, 464), ("gear", 784, 464, 240, 240), ("hand_hour", 784, 704, 80, 320), ("hand_minute", 864, 704, 80, 320)],
    "tier_aurora": [("aurora0", 0, 0, 1024, 512), ("aurora1", 0, 512, 1024, 512)],
    "tier_time": [("clock", 0, 0, 832, 832), ("sand", 832, 0, 192, 1024), ("prismbeam", 0, 832, 832, 192)],
    "tier_cosmos": [("galaxy", 0, 0, 1024, 1024)],
    "tier_prism": [("facets0", 0, 0, 512, 512), ("facets1", 512, 0, 512, 512), ("crystal", 0, 512, 512, 426), ("planet_ring", 512, 512, 512, 512)],
    "tier_pane": [("pane", 0, 0, 1024, 1024)],
    "tier_cloud": [("bank_gold", 0, 0, 1024, 155), ("bank_storm", 0, 155, 1024, 155), ("bank_night", 0, 310, 1024, 155), ("sky_breeze", 0, 465, 194, 194), ("puff_storm", 512, 465, 512, 194),
                   ("edge", 0, 700, 256, 256), ("edge_low", 320, 700, 256, 256), ("gull", 576, 700, 448, 224, 4, 2)],
    "tier_secret": [("eye", 0, 0, 1020, 765, 3, 3), ("lurker", 0, 768, 1024, 256)],
}
# the loading screen's faceted clouds, already uploaded: tinted per tier instead of painted again
GRADES = {"gold": [(0, (206, 128, 44)), (.35, (246, 190, 96)), (.7, (255, 234, 170)), (1, (255, 252, 232))],
          "storm": [(0, (18, 6, 42)), (.35, (52, 24, 98)), (.7, (104, 62, 168)), (1, (164, 118, 226))],
          "night": [(0, (6, 8, 40)), (.35, (20, 26, 92)), (.7, (52, 62, 168)), (1, (120, 140, 240))]}  # shadow .. light of a cloud
CLOUDS = {"cloud_big": ("load_big", 1024, 328), "cloud_mid": ("load_mid", 900, 233), "cloud_near": ("load_near", 716, 257), "cloud_bank": ("load_bankF", 1024, 145), "cloud_small": ("load_smallF", 424, 93)}
TILED = {"rain", "stars"}  # whole textures that repeat both ways: no border
STRIP = {"wave0", "wave1", "fireroad", "aurora0", "aurora1"}  # repeat along x every half
VSTRIP = {"sand"}
USE = {"tier_sky": "Pet tiers: a small painted sky for each of the 13 rarities, and the small lights.", "tier_pane": "Pet tiers: the cracked pane of Secret."}


def load(name):
    return np.asarray(Image.open(SRC / f"{name}.png").convert("RGBA"), np.float32) / 255


def cloud(name):
    """one of the shared clouds in a tier's own light: its shading is stretched over that tier's shadow .. light colours"""
    form, grade = name.split("_")
    a = np.asarray(Image.open(ROOT / "assets/ui" / {"bank": "load_bankF.png", "puff": "load_near.png"}[form]).convert("RGBA"), np.float32) / 255
    v = a[..., 0]  # the red channel has the most of the shading
    lo, hi = np.percentile(v[a[..., 3] > .8], [2, 99])
    y = np.linspace(0, 1, a.shape[0])[:, None]
    out = ramp(np.clip((v - lo) / (hi - lo), 0, 1) * (1 - .45 * y), GRADES[grade])
    out[..., 3] = a[..., 3] * (foot(a.shape[0], .42) if form == "bank" else 1)
    return out


def foot(h, k):
    """1 down to 0 over the last k of a picture's height: its cut lower edge melts into the ground a tall card has there"""
    t = np.clip((1 - (np.arange(h) + .5) / h) / k, 0, 1)
    return (t * t * (3 - 2 * t))[:, None]


def corners(low):
    """white outside a rounded square, sliced over a tile so moving layers are cut round there (a Frame only cuts square);
    low: the two bottom corners only, for the layers in front of the pet"""
    n, r = 1024, 384
    y, x = np.mgrid[0:n, 0:n] + .5
    dx, dy = np.maximum(np.maximum(r - x, x - (n - r)), 0), np.maximum(np.maximum(-n if low else r - y, y - (n - r)), 0)
    m = Image.fromarray(((np.hypot(dx, dy) > r) * 255).astype(np.uint8)).resize((256, 256), Image.BOX)
    return np.concatenate([np.ones((256, 256, 3), np.float32), np.asarray(m, np.float32)[..., None] / 255], -1)


def pre(a):
    return np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)


def resize(a, w, h):
    """scaled in premultiplied alpha, so soft edges keep their colour"""
    p = pre(a)
    ch = [np.asarray(Image.fromarray(p[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)]
    p = np.clip(np.stack(ch, -1), 0, 1)
    return np.concatenate([np.clip(p[..., :3] / np.maximum(p[..., 3:], 1e-4), 0, 1), p[..., 3:]], -1)


def union(frames):
    """one crop that holds the paint of every frame, square to their middle"""
    m = np.max([f[..., 3] for f in frames], 0) > .012
    ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    return ys[0], ys[-1] + 1, xs[0], xs[-1] + 1


def centred(a, keep=(True, True)):
    """crops the empty border evenly on both sides, so the piece keeps its middle (its pivot)"""
    y0, y1, x0, x1 = union([a])
    h, w = a.shape[:2]
    mx, my = min(x0, w - x1) if keep[0] else 0, min(y0, h - y1) if keep[1] else 0
    return a[my:h - my, mx:w - mx]


def piece(name, w, h, fw, fh):
    """the picture of a piece at w x h, and the size in units of what it shows (its own width / height)"""
    if name in ("feather", "leaf0", "leaf1", "gull"):
        fr = [load(f"{name}_{i}") for i in range(8)]
        y0, y1, x0, x1 = union(fr)
        cw, ch = w // fw, h // fh
        out, asp = np.zeros((h, w, 4), np.float32), (x1 - x0) / (y1 - y0)
        iw, ih = cw - 2 * PAD, ch - 2 * PAD
        s = min(iw / (x1 - x0), ih / (y1 - y0))
        sw, sh = int((x1 - x0) * s), int((y1 - y0) * s)
        for i, f in enumerate(fr):
            ox, oy = (i % fw) * cw + (cw - sw) // 2, (i // fw) * ch + (ch - sh) // 2
            out[oy:oy + sh, ox:ox + sw] = resize(f[y0:y1, x0:x1], sw, sh)
        return out
    if name.startswith("edge"):
        return corners(name.endswith("low"))
    a = cloud(name) if name.startswith(("bank_", "puff_")) else load(name)
    if name.startswith("tuft"):  # the foot of the tuft is the middle of the render: keep its upper half
        y0, y1, x0, x1 = union([a])
        mx = min(x0, a.shape[1] - x1)
        a = a[y0:a.shape[0] // 2 + 2, mx:a.shape[1] - mx].copy()
        a[..., 3] *= foot(a.shape[0], .30)
    elif name in ("wave0", "wave1", "fireroad"):
        a = a.copy()
        a[..., 3] *= foot(a.shape[0], .42 if name == "fireroad" else .22) * (foot(a.shape[0], .12)[::-1] if name == "fireroad" else 1)
    elif name in ("column", "crystal", "bell", "wing", "prismbeam", "branch"):
        y0, y1, x0, x1 = union([a])
        a = a[y0:y1, x0:x1]
    elif name in ("hand_hour", "hand_minute"):
        c = a.shape[1] // 2
        k = a.shape[0] // 8
        a = a[:, c - k:c + k]
    elif name in ("shard0", "shard1", "shard2", "rose", "wheel", "clock", "gear", "planet_ring", "planet_sea", "planet_rock", "sun", "moon"):
        a = centred(a)
        s = min(a.shape[:2])  # square, same middle
        y, x = (a.shape[0] - s) // 2, (a.shape[1] - s) // 2
        if max(a.shape[:2]) - s < 24:
            a = a[y:y + s, x:x + s]
    if name in TILED or name in STRIP or name in VSTRIP or fw * fh > 1 or name.startswith("sky_") or name == "pane":
        return resize(a, w, h) if a.shape[:2] != (h, w) else a
    iw, ih = w - 2 * PAD, h - 2 * PAD
    s = min(iw / a.shape[1], ih / a.shape[0])
    sw, sh = max(1, round(a.shape[1] * s)), max(1, round(a.shape[0] * s))
    out = np.zeros((h, w, 4), np.float32)
    ox, oy = (w - sw) // 2, (h - sh) // 2
    out[oy:oy + sh, ox:ox + sw] = resize(a, sw, sh)
    piece.rect = (ox, oy, sw, sh)
    return out


def main():
    rects, man = {}, json.loads((VFX / "manifest.json").read_text(encoding="utf-8"))
    names = {e["name"] for e in man}
    for tex, items in LAYOUT.items():
        H = max(y + h for _, _, y, _, h, *_ in items)
        W = max(x + w for _, x, _, w, _, *_ in items)
        W, H = (W1 if W > 512 else 512), (1024 if H > 512 else 512)
        sheet = np.zeros((H, W, 4), np.float32)
        for it in items:
            name, x, y, w, h = it[:5]
            fw, fh = it[5:] if len(it) > 5 else (1, 1)
            piece.rect = None
            a = piece(name, w, h, fw, fh)
            sheet[y:y + h, x:x + w] = a[:h, :w]
            if name.startswith("sky_"):  # a full picture: show it without the outermost pixels, so its neighbour never bleeds in
                rects[name] = (tex, x + 3, y + 3, w - 6, h - 6, 1, 1)
            elif piece.rect:
                ox, oy, sw, sh = piece.rect
                rects[name] = (tex, x + ox, y + oy, sw, sh, 1, 1)
            else:
                rects[name] = (tex, x, y, w, h, fw, fh)
        sheet = np.clip(sheet, 0, 1)
        m = sheet[..., 3] > 0
        if not m.all():
            sheet = bleed(sheet)
        im, f = Image.fromarray((sheet * 255 + .5).astype(np.uint8), "RGBA"), VFX / f"{tex}.png"
        if not f.exists() or Image.open(f).tobytes() != im.tobytes():  # an unchanged sheet keeps its date: the upload log goes by it
            im.save(f, optimize=True)
            print("changed", tex)
        if tex not in names:
            man.append({"file": f"{tex}.png", "name": tex, "use": USE.get(tex, "Pet tiers: " + ", ".join(i[0] for i in items) + ".")})
        print(tex, (W, H), round((VFX / f"{tex}.png").stat().st_size / 1024), "KB")
    (VFX / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    rects.update({n: (t, 0, 0, w, h, 1, 1) for n, (t, w, h) in CLOUDS.items()})
    table(rects)


def table(rects):
    """writes TierArt.luau; the rows it has and rects does not (tier_high.py's, or this tool's) stay"""
    mine = {v[0] for v in rects.values()}
    for n, t, r in re.findall(r'(\w+) = \{ "(\w+)", ([\d, ]+) \}', LUAU.read_text(encoding="utf-8")):
        if n not in rects and t not in mine:
            x, y, w, h, fw, fh = map(int, r.split(","))
            rects[n] = (t, x, y, w * fw, h * fh, fw, fh)
    L = ["--!strict", "-- TierArt (generated by tools/art/tier_pack.py): where each piece of the pet-tier art sits in its texture.",
         "-- name = { texture (UITheme.image), x, y, width, height of one frame, frames across, frames down }",
         "local TierArt: { [string]: { any } } = {"]
    for n in sorted(rects):
        t, x, y, w, h, fw, fh = rects[n]
        L.append(f'\t{n} = {{ "{t}", {x}, {y}, {w // fw}, {h // fh}, {fw}, {fh} }},')
    L += ["}", "", "return TierArt", ""]
    LUAU.write_text("\n".join(L), encoding="utf-8")
    print(len(rects), "pieces ->", LUAU.name)


if __name__ == "__main__":
    main()
