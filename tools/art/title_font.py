"""The title's sculpted letters as a sprite font (owner, 2026-12-21: "I really wanted the glow / special effects we have in the
title to be everywhere in our game"). Every glyph of the game's own typeface (Fredoka One) gets the logo's treatment
(tools/art/logo_v6.py): a fat rounded edge, a glossy coat, a thick side that drops straight down, one navy outline round all of it.
The relief is worked out from the glyph's distance field, so thin strokes never tear the way a bevelled Blender curve does.

    python tools/art/title_font.py [work dir for a look at all sheets together]
    python tools/art/title_font.py loading     load_digits.png for the loading screen, which starts before Sculpt has arrived

Sheets (assets/ui, all with the same cells; src/shared/UI/Sculpt.luau draws with them):
    letter_back                      the outline with the logo's soft drop shadow, white, tinted navy in the game
    letter_sky, _gold, _white, _cash whole letters in the logo's two paints and the game's two number paints
    letter_tint, letter_gloss        for any other colour: the letter in greys to tint, and its white shine on top
    letter_glow                      the light round the big words
Metrics: src/shared/UI/SculptFont.luau (cells, pen offsets and advances, in ems)."""
import pathlib
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT = next((pathlib.Path.home() / "AppData/Local/Roblox/Versions").glob("*/content/fonts/FredokaOne-Regular.ttf"))
CHARS = [chr(c) for c in range(33, 127) if chr(c) not in "\\^`{|}~_@[];\"*<>#"] + ["\u00d7", "\u2022", "\u2605", "\u2713", "\u2192", "\u21c5"]
# drawn here, not in the font: strokes (x0, y0, x1, y1, half width) or a star, and the advance
OWN = {
    "\u00d7": ([(0.12, 0.10, 0.44, 0.42, 0.075), (0.12, 0.42, 0.44, 0.10, 0.075)], 0.56),
    "\u2022": ([(0.17, 0.33, 0.17, 0.33, 0.11)], 0.34),
    "\u2713": ([(0.11, 0.30, 0.27, 0.13, 0.08), (0.27, 0.13, 0.58, 0.55, 0.08)], 0.70),
    "\u2192": ([(0.10, 0.30, 0.62, 0.30, 0.07), (0.42, 0.51, 0.63, 0.30, 0.07), (0.42, 0.09, 0.63, 0.30, 0.07)], 0.74),
    "\u21c5": ([(0.20, 0.06, 0.20, 0.62, 0.065), (0.06, 0.47, 0.20, 0.63, 0.065), (0.34, 0.47, 0.20, 0.63, 0.065),
                (0.58, 0.06, 0.58, 0.62, 0.065), (0.44, 0.21, 0.58, 0.05, 0.065), (0.72, 0.21, 0.58, 0.05, 0.065)], 0.80),
    "\u2605": (None, 0.86),
}
SHEET, K = 1024, 4  # px of a sheet; the picture is worked out K times bigger
FAT, BEVEL, DROP, OUTLINE = 0.022, 0.062, 0.09, 0.058  # ems: fatter than the font, the rounded edge, the side's depth, the ink
GLOW = 0.5  # the glow sheet draws its letters at this size
SET = "letter_"  # the sheets' names begin with it, here and in the game: a changed layout needs a new one, so old sheets never meet new metrics
ASC, DESC, MARGIN = 0.80, 0.25, 0.10  # ems over and under the baseline a cell holds, and its rim
INK = (16, 26, 92)
# the logo's paints from top to bottom, and the side's colour
PAINT = {
    "sky": ([(0, (255, 255, 255)), (.25, (240, 252, 255)), (.62, (142, 224, 255)), (1, (72, 174, 255))], (24, 74, 190)),
    "gold": ([(0, (255, 248, 160)), (.2, (255, 230, 70)), (.6, (255, 182, 28)), (1, (255, 126, 14))], (190, 62, 6)),
    "white": ([(0, (255, 255, 255)), (.5, (255, 255, 255)), (1, (206, 228, 255))], (70, 102, 200)),
    "cash": ([(0, (244, 255, 176)), (.3, (176, 252, 92)), (1, (44, 200, 62))], (8, 108, 50)),
    "tint": ([(0, (255, 255, 255)), (.35, (255, 255, 255)), (1, (228, 228, 228))], (106, 106, 106)),
}


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def layout():
    """cells in rows of one height, so one paint fits every glyph; as big as the sheet allows"""
    U = 1000
    f = ImageFont.truetype(str(FONT), U, layout_engine=ImageFont.Layout.BASIC)
    top = f.getbbox("H", anchor="ls")[1]
    cells = []
    for ch in CHARS:
        if ch in OWN:
            strokes, adv = OWN[ch]
            a, b = (0.02, 0.84) if strokes is None else (min(min(s[0], s[2]) - s[4] for s in strokes), max(max(s[0], s[2]) + s[4] for s in strokes))
        else:
            assert f.getmask(ch).getbbox(), "the font has no " + ch
            a, _, b, _ = (v / U for v in f.getbbox(ch, anchor="ls"))
            adv = f.getlength(ch) / U
        cells.append({"ch": ch, "l": a - FAT - MARGIN, "r": b + FAT + MARGIN, "adv": adv})
    H = MARGIN + ASC + DESC + DROP + MARGIN

    def rows(em):  # px of an em
        x, y, h = 0, 0, int(np.ceil(H * em))
        for c in sorted(cells, key=lambda c: c["l"] - c["r"]):
            w = int(np.ceil((c["r"] - c["l"]) * em))
            if x + w > SHEET:
                x, y = 0, y + h
            c["x"], c["y"], c["w"] = x, y, w
            x += w
        return y + h <= SHEET
    em = 40
    while rows(em + 1):
        em += 1
    rows(em)
    asc, desc = f.getmetrics()
    return cells, em, {"H": H, "cap": -top / U, "space": f.getlength(" ") / U, "line": (asc + desc) / U, "asc": asc / U}


def glyph(c, em, H):
    """the glyph's front, side, outline, shade and shine, K times the sheet's size"""
    px = em * K
    w, h = c["w"] * K, int(np.ceil(H * em)) * K
    im = Image.new("L", (w * 2, h * 2))  # drawn at twice the working size: a clean edge for the distance field
    d = ImageDraw.Draw(im)
    P = px * 2
    X, Y = -c["l"] * P, (MARGIN + ASC) * P
    if c["ch"] == "\u2605":
        pts = [(X + (0.43 + (0.36 if i % 2 == 0 else 0.185) * np.sin(i * np.pi / 5)) * P, Y - (0.335 + (0.36 if i % 2 == 0 else 0.185) * np.cos(i * np.pi / 5)) * P) for i in range(10)]
        d.polygon(pts, fill=255)
        big = np.asarray(im, np.float32) / 255
        sd0 = ndimage.distance_transform_edt(big > .5) - ndimage.distance_transform_edt(big <= .5)
        im = Image.fromarray(((ndimage.distance_transform_edt(sd0 < .035 * P) < .035 * P + .035 * P) * 255).astype("uint8"))  # its points rounded
    elif c["ch"] in OWN:
        for x0, y0, x1, y1, r in OWN[c["ch"]][0]:
            d.line([(X + x0 * P, Y - y0 * P), (X + x1 * P, Y - y1 * P)], fill=255, width=int(r * 2 * P))
            for x, y in ((x0, y0), (x1, y1)):
                d.ellipse([X + (x - r) * P, Y - (y + r) * P, X + (x + r) * P, Y - (y - r) * P], fill=255)
    else:
        d.text((X, Y), c["ch"], font=ImageFont.truetype(str(FONT), P, layout_engine=ImageFont.Layout.BASIC), fill=255, anchor="ls")
    big = np.asarray(im, np.float32) / 255
    sd = (ndimage.distance_transform_edt(big > .5) - ndimage.distance_transform_edt(big <= .5)) / P
    sd = sd.reshape(h, 2, w, 2).mean((1, 3)) + FAT
    front = np.clip(sd * px + .5, 0, 1)
    # the relief: a quarter circle in from the edge, then flat; softened so the middle of a thin stroke has no crease
    t = np.clip(sd / BEVEL, 0, 1)
    relief = ndimage.gaussian_filter(BEVEL * np.sqrt(1 - (1 - t) ** 2), .007 * px)
    gy, gx = np.gradient(relief * px)
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)  # x right, y up, z to the viewer
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    light = np.array([-.25, .82, .52]) / np.linalg.norm([-.25, .82, .52])
    dark = np.clip(light[2] - n @ light, 0, None)  # how much less light than the flat front gets
    shade = 1 - .42 * smooth(dark, 0, .95)
    refl = 2 * n[..., 2:] * n - np.array([0, 0, 1])
    shine = np.zeros_like(sd)
    for v, size, soft, power in (((-.40, .74, .55), .90, .045, 1.0), ((.60, .66, .45), .94, .03, .8), ((.0, -.80, .60), .955, .025, .55)):
        v = np.array(v) / np.linalg.norm(v)
        shine = np.maximum(shine, smooth(refl @ v, size - soft, size + soft) * power)
    shine *= front
    side, depth = front.copy(), np.zeros_like(sd)
    steps = int(DROP * px)
    for s in range(1, steps + 1):
        low = np.zeros_like(front)
        low[s:] = front[:-s]
        depth = np.where(low > side, s / steps, depth)
        side = np.maximum(side, low)
    dist = ndimage.distance_transform_edt(side < .5)
    ink = np.clip(OUTLINE * px - dist + .5, 0, 1)
    shadow = ndimage.gaussian_filter(np.roll(ink, int(.03 * px), 0), .022 * px) * .40
    return front, side, 1 - .34 * depth, shade, shine, np.maximum(ink, shadow)


def glow(ink, em):
    """the light round a letter, from its cell of the ink sheet: drawn at GLOW of its size so that its spill fits in the cell"""
    h, w = ink.shape
    im = Image.fromarray((np.clip(ink, 0, 1) * 255).astype("uint8")).resize((round(w * GLOW), round(h * GLOW)), Image.BOX)
    o = Image.new("L", (w, h))
    o.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    a, px = np.asarray(o, np.float32) / 255, GLOW * em
    a = np.clip(.7 * ndimage.gaussian_filter(a, .05 * px) + 1.0 * ndimage.gaussian_filter(a, .15 * px), 0, 1)
    edge = np.minimum(np.minimum.outer(np.arange(h), np.arange(w)), np.minimum.outer(np.arange(h)[::-1], np.arange(w)[::-1]))
    return a * smooth(edge / px, 0, .14)


def main():
    cells, em, M = layout()
    h = int(np.ceil(M["H"] * em))
    sheets = {n: np.zeros((SHEET, SHEET, 4), np.float32) for n in ["back", "gloss", "glow", *PAINT]}
    # the paint runs from the top of a capital to the baseline
    y = (np.arange(h * K) + .5) / (em * K)
    top, low = MARGIN + ASC - M["cap"] - FAT, MARGIN + ASC + FAT
    ramp = {n: np.stack([np.interp((y - top) / (low - top), [s[0] for s in st], [s[1][c] / 255 for s in st]) for c in range(3)], -1)[:, None, :] for n, (st, _) in PAINT.items()}

    def put(name, c, rgb, a):
        """shrink colour and cover apart, so clear pixels do not darken the edge"""
        box = lambda v: v.reshape(h, K, c["w"], K, -1).mean((1, 3))
        cover = box(a[..., None])
        col = box(rgb * a[..., None]) / np.maximum(cover, 1e-4)
        idx = ndimage.distance_transform_edt(cover[..., 0] < .02, return_distances=False, return_indices=True)
        s = sheets[name][c["y"]:c["y"] + h, c["x"]:c["x"] + c["w"]]
        s[..., :3], s[..., 3:] = col[tuple(idx)], cover
    for c in cells:
        front, side, sdark, shade, shine, back = glyph(c, em, M["H"])
        one = np.ones(front.shape + (3,), np.float32)
        put("back", c, one, back)
        put("gloss", c, one, shine)
        for n, (_, deep) in PAINT.items():
            f = front[..., None]
            rgb = np.array(deep) / 255 * sdark[..., None] * (1 - f) + ramp[n] * shade[..., None] * f
            if n != "tint":
                rgb = rgb + (1 - rgb) * shine[..., None]
            put(n, c, rgb, side)
    for c in cells:
        at = np.s_[c["y"]:c["y"] + h, c["x"]:c["x"] + c["w"]]
        sheets["glow"][at] = np.dstack([np.ones((h, c["w"], 3)), glow(sheets["back"][at][..., 3], em)])
    for n, s in sheets.items():
        Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype("uint8"), "RGBA").save(ROOT / "assets/ui" / f"{SET}{n}.png", optimize=True)
    esc = lambda ch: "\\" + ch if ch in '\\"' else ch
    rows = "\n".join(f'\t\t["{esc(c["ch"])}"] = {{ {c["x"]}, {c["y"]}, {c["w"]}, {c["l"]:.4f}, {c["adv"]:.4f} }},' for c in sorted(cells, key=lambda c: c["ch"]))
    (ROOT / "src/shared/UI/SculptFont.luau").write_text(f"""--!strict
-- Made by tools/art/title_font.py: do not edit by hand. The title's sculpted letters as a sprite font (Sculpt.luau draws with it).
-- Lengths are in ems. G: character -> {{ cell x, cell y, cell width (sheet px), pen to the cell's left edge, advance }}.
return {{
	Set = "{SET}", -- the sheets' names in UIAssetIds begin with it
	Sheet = {SHEET},
	Em = {em}, -- px of an em on the sheet
	CellPx = {h}, -- every cell's height on the sheet
	Base = {MARGIN + ASC:.4f}, -- from a cell's top to the baseline
	Cap = {M["cap"]:.4f}, -- the font's cap height, line height, ascent and space
	Line = {M["line"]:.4f},
	Asc = {M["asc"]:.4f},
	Space = {M["space"]:.4f},
	Fat = {FAT}, -- how far the front, the side and the outline reach past the font's own shape
	Drop = {DROP},
	Outline = {OUTLINE},
	Glow = {GLOW}, -- the size the glow sheet's letters are drawn at in their cells
	G = {{
{rows}
	}} :: {{ [string]: {{ number }} }},
}}
""", encoding="utf-8", newline="\n")
    print(len(cells), "glyphs; an em is", em, "px;", M)
    if len(sys.argv) > 1:
        o = Image.new("RGB", (SHEET * 2, SHEET * 2), (122, 74, 214))
        for i, n in enumerate(("sky", "gold", "white", "cash")):
            for part in ("back", n):
                im = Image.fromarray((np.clip(sheets[part], 0, 1) * 255).astype("uint8"), "RGBA")
                if part == "back":
                    im = Image.merge("RGBA", [Image.new("L", im.size, v) for v in INK] + [im.getchannel("A")])
                o.paste(im, (i % 2 * SHEET, i // 2 * SHEET), im)
        o.save(pathlib.Path(sys.argv[1]) / "sheets.png")


def loading():
    """digits, % and the word Skip in the number paint and the word TIP in gold, with their outline, from the sheets: prints the rows for
    LoadingScreen's DIGITS"""
    src = (ROOT / "src/shared/UI/SculptFont.luau").read_text(encoding="utf-8")
    G = {m[1]: [float(v) for v in m[2].split(",")] for m in re.finditer(r'\["(.)"\] = \{ ([^}]*) \}', src)}
    em, h = (int(re.search(rf"{k} = (\d+)", src)[1]) for k in ("Em", "CellPx"))
    back, paint, gold = (Image.open(ROOT / f"assets/ui/{SET}{n}.png").convert("RGBA") for n in ("back", "white", "gold"))
    back = Image.merge("RGBA", [Image.new("L", back.size, v) for v in INK] + [back.getchannel("A")])
    o, x = Image.new("RGBA", (1024, 2 * h)), 0

    def cell(ch, x, y, part):
        cx, cy, w = (int(v) for v in G[ch][:3])
        o.alpha_composite(part.crop((cx, cy, cx + w, cy + h)), (x, y))
        return w
    for ch in "0123456789%":
        cell(ch, x, 0, back)
        w = cell(ch, x, 0, paint)
        print(f'["{ch}"] = {{ {x}, {w}, {G[ch][4] * em / h:.4f} }},', end=" ")
        x += w
    print(f"\nCELL = {h}, PEN = {-G['0'][3] * em / h:.4f}", end="")
    for word, at, face in (("Skip", 0, paint), ("TIP", 256, gold)):
        for part in (back, face):
            x = at
            for ch in word:
                w = cell(ch, round(x), h, part)
                x += G[ch][4] * em
        print(f", {word} = {at}, {round(x - G[word[-1]][4] * em + w) - at} wide", end="")
    print()
    o.save(ROOT / "assets/ui/load_digits.png", optimize=True)


if __name__ == "__main__":
    loading() if sys.argv[1:] == ["loading"] else main()
