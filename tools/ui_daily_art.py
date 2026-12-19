"""Day 24 Daily Rewards art pass (owner, 2026-12-18: the daily rewards' icons and background "arent up to par", the
chests "dont look the best, make them pop out"). Builds from Figma AI raws in assets/ui/figma_raw/daily3/ (generate_image
in file 0zwIDcGnU0C8LKnWLMlRAh, our own prompts, nothing copied):
    sky_gen1.png         -> ui_daily_sky.png    the day path's painted scene: floating islands with temples and
                                                waterfalls, a layered cloud sea, sunbeams from the top right and a few
                                                feathers; cropped to the PC panel (3.24 : 1, the bottom band), a soft
                                                blue vignette added, 1024 wide (Roblox's cap)
    cash_sheet_gen2.png  -> icon_cash_fan, _stack, _stacks, _heap, _sack, _hoard   days 1-6, one sheet so one light
and re-cuts the 1024 chest raws (figma_raw/icon_chest*.png) at 512 without the icon shadow, tight to the art (the
Island Chest cards draw their own ground shadow):
    art_chest_wood, art_chest_silver, art_chest_gold   (prints each one's width / height for DailyScreen's CHESTS)
    python tools/ui_daily_art.py        then upload the new names (DailyScreen falls back to the old icons until then)"""
import os, sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_ai_icons as A  # noqa: E402
import ui_figma_icons as F  # noqa: E402

SRC = os.path.join(A.UI, "figma_raw", "daily3")
CASH = ["icon_cash_fan", "icon_cash_stack", "icon_cash_stacks", "icon_cash_heap", "icon_cash_sack", "icon_cash_hoard"]
CHESTS = {"art_chest_wood": "icon_chest", "art_chest_silver": "icon_chest_silver", "art_chest_gold": "icon_chest_gold"}
SKY_ASPECT = 3.24  # the PC panel (1408 x 435 at 1080p); a phone's wider panel crops rows (ScaleType Crop)


def sky():
    im = np.asarray(Image.open(os.path.join(SRC, "sky_gen1.png")).convert("RGB"), np.float32) / 255
    h, w = im.shape[:2]
    rows = round(w / SKY_ASPECT)
    im = im[h - rows:]  # the bottom band: islands near the top, the cloud sea under the tiles
    ys, xs = np.mgrid[0:rows, 0:w].astype(np.float32)
    # a soft vignette toward the sides and top (bluish shade, not black), lighter on the clouds at the foot
    d = np.sqrt(((xs / w - 0.5) / 0.62) ** 2 + ((ys / rows - 0.55) / 0.85) ** 2)
    v = np.clip((d - 0.55) / 0.45, 0, 1)
    v = (v * v * (3 - 2 * v) * 0.26)[..., None]
    shade = np.array((0.16, 0.3, 0.62), np.float32)
    im = im * (1 - v) + im * shade * v
    out = Image.fromarray((im * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGB").resize((1024, round(1024 / SKY_ASPECT)), Image.LANCZOS)
    out.save(os.path.join(A.UI, "ui_daily_sky.png"))
    print("wrote ui_daily_sky", out.size)


def cash():
    from scipy import ndimage
    sheet = np.asarray(Image.open(os.path.join(SRC, "cash_sheet_gen2.png")).convert("RGBA"))
    h, w = sheet.shape[:2]
    # 3 columns x 2 rows, left to right then down; a piece belongs to the cell its centre is in (art may poke 1 px over)
    lab, n = ndimage.label(sheet[..., 3] > 8)
    centres = ndimage.center_of_mass(sheet[..., 3] > 8, lab, range(1, n + 1))
    cell_of = np.zeros(n + 1, int) - 1
    for k, (cy, cx) in enumerate(centres, 1):
        cell_of[k] = int(cy // (h / 2)) * 3 + int(cx // (w / 3))
    for i, name in enumerate(CASH):
        mask = ndimage.binary_dilation(cell_of[lab] == i, iterations=2)  # keep each piece's soft edge
        assert mask.sum() > 20000, name + " has no art in its cell"
        Image.fromarray(np.where(mask[..., None], sheet, 0).astype(np.uint8), "RGBA").save(os.path.join(F.RAW, name + ".png"))
        F.cut(name)  # the shared icon cut: fit 0.86 of 256, soft drop shadow
        print("cut", name)


def chests():
    for out, raw in CHESTS.items():
        rgba = F.load(raw)  # keys out the flat green / magenta background
        rgba[..., 3] = np.where(rgba[..., 3] < 0.04, 0, rgba[..., 3])
        ys, xs = np.nonzero(rgba[..., 3] > 0.05)
        rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h, w = rgba.shape[:2]
        pad, side = 4, 512
        s = (side - 2 * pad) / max(w, h)
        nw, nh = round(w * s), round(h * s)
        canvas = np.zeros((nh + 2 * pad, nw + 2 * pad, 4), np.float32)
        canvas[pad:pad + nh, pad:pad + nw] = A._resize(rgba, (nw, nh))
        img = Image.fromarray((canvas * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA")
        img.save(os.path.join(A.UI, out + ".png"))
        print("wrote", out, img.size, "aspect %.3f" % (img.size[0] / img.size[1]))


if __name__ == "__main__":
    sky()
    cash()
    chests()
