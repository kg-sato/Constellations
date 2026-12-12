"""Day 7 mock: the PC 16:9 hub HUD with the icon plates off (UITheme.Flags.IconPlates = false).

Not a Studio capture. It paints over the tiles, the luck pill and the Overdrive tile of qa/hud_after/pc_16x9.png
(OpenCV inpainting), then draws the new icon PNGs and labels where the bare layout puts them (Sidebar: icon
1 x 0.8 of the tile at y 0.4; Overdrive: bolt 0.72 at y 0.37, slate tint while charging). Fonts and the fill under the
old tiles are approximations; the real look needs Studio (tools/ui_sweep.py).

    python3 tools/mock_bare_hud.py      -> qa/ui_bare_day7/mock_pc_16x9.png, before_after.png
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "qa/hud_after/pc_16x9.png"
UI = ROOT / "assets/ui"
OUT = ROOT / "qa/ui_bare_day7"
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"

# measured on the source capture (pixels)
TILES = {  # name: (x0, y0, x1, y1, icon, label)
    "wings": (6, 422, 80, 497, "icon_wings", "WINGS"),
    "pets": (86, 422, 160, 497, "icon_pets", "PETS"),
    "index": (6, 502, 80, 577, "icon_index", "INDEX"),
    "shop": (86, 502, 160, 577, "icon_shop", "SHOP"),
    "daily": (6, 580, 80, 655, "icon_daily", "DAILY"),
    "more": (86, 580, 160, 655, "icon_settings", "MORE"),
}
LUCK = (1730, 106, 1902, 166)
CLOVER = (1733, 100, 1795, 162)  # the clover icon's circle, kept
OD = (1716, 166, 1790, 242)


def text(d: ImageDraw.ImageDraw, cx: float, cy: float, s: str, size: int, fill=(255, 255, 255), stroke=3):
    f = ImageFont.truetype(FONT, size)
    d.text((cx, cy), s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(20, 20, 30))


def icon(img: Image.Image, name: str, box: tuple[float, float, float, float], tint=None):
    x0, y0, x1, y1 = box
    side = int(min(x1 - x0, y1 - y0))
    ic = Image.open(UI / f"{name}.png").convert("RGBA").resize((side, side), Image.LANCZOS)
    if tint:
        a = np.asarray(ic).astype(np.float32)
        a[..., :3] *= np.array(tint, np.float32) / 255
        ic = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    img.alpha_composite(ic, (int((x0 + x1 - side) / 2), int((y0 + y1 - side) / 2)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = Image.open(SRC).convert("RGB")
    a = np.asarray(src).copy()
    mask = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1, *_ in TILES.values():
        mask[y0 - 4:y1 + 4, x0 - 4:x1 + 4] = 255
    mask[580 - 12:592, 58:86] = 255  # the daily "!" badge
    x0, y0, x1, y1 = LUCK
    mask[y0:y1, x0:x1] = 255
    x0, y0, x1, y1 = CLOVER
    mask[y0:y1, x0:x1] = 255
    x0, y0, x1, y1 = OD
    mask[y0:y1, x0:x1] = 255
    filled = cv2.inpaint(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), mask, 9, cv2.INPAINT_TELEA)
    img = Image.fromarray(cv2.cvtColor(filled, cv2.COLOR_BGR2RGB)).convert("RGBA")
    d = ImageDraw.Draw(img)

    for x0, y0, x1, y1, ic, label in TILES.values():
        w, h = x1 - x0, y1 - y0
        cy = y0 + 0.4 * h
        icon(img, ic, (x0, cy - 0.4 * h, x1, cy + 0.4 * h))
        text(d, (x0 + x1) / 2, y0 + 0.86 * h, label, 15, stroke=4)
    # the daily badge
    d.ellipse((60, 572, 84, 596), fill=(230, 40, 50), outline=(40, 10, 10), width=2)
    text(d, 72, 584, "!", 15, stroke=0)

    # luck: the clover icon and its text, no pill behind
    # (the capture predates the Day 6 icon fix: its clover still shows the fallback disc, so draw the current icon)
    icon(img, "icon_luck", (CLOVER[0] - 6, CLOVER[1] - 6, CLOVER[2] + 6, CLOVER[3] + 6))
    text(d, 1846, 138, "x1.07 LUCK", 17, stroke=4)

    # Overdrive while charging: slate-tinted bolt, % label over its foot
    x0, y0, x1, y1 = OD
    w, h = x1 - x0, y1 - y0
    cy = y0 + 0.37 * h
    icon(img, "icon_overdrive", (x0 + 0.14 * w, cy - 0.36 * h, x1 - 0.14 * w, cy + 0.36 * h), tint=(165, 175, 195))
    text(d, (x0 + x1) / 2, y0 + 0.8 * h, "61%", 16, stroke=4)

    img = img.convert("RGB")
    img.save(OUT / "mock_pc_16x9.png")

    # crops side by side: left column and top right, before and after, 2x
    def pair(box):
        b = src.crop(box)
        f = img.crop(box)
        w, h = b.size
        s = Image.new("RGB", (w * 2 + 12, h), (30, 30, 36))
        s.paste(b, (0, 0))
        s.paste(f, (w + 12, 0))
        return s.resize((s.width * 2, s.height * 2), Image.LANCZOS)

    left = pair((0, 400, 180, 670))
    right = pair((1690, 90, 1920, 250))
    sheet = Image.new("RGB", (left.width + right.width + 24, max(left.height, right.height) + 40), (30, 30, 36))
    sheet.paste(left, (0, 40))
    sheet.paste(right, (left.width + 24, 40))
    sd = ImageDraw.Draw(sheet)
    sd.text((10, 8), "before (plates)  |  after (bare, mock)", font=ImageFont.truetype(FONT, 22), fill=(240, 240, 240))
    sheet.save(OUT / "before_after.png")
    print("wrote", OUT / "mock_pc_16x9.png", OUT / "before_after.png")


if __name__ == "__main__":
    main()
