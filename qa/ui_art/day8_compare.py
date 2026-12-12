"""Day 8 icon rework QA sheet: each reworked icon before (qa/ui_art/day8_before/) and after (assets/ui/) at 256, 64 and
32 px on navy and on light sky, plus the new icons in one row beside the lock, trash, gift and index icons, and a 2x
nearest-neighbour strip of the 32 px icons so single pixels show.
    python qa/ui_art/day8_compare.py [after_dir]"""
import os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
UI = os.path.join(ROOT, "assets", "ui")
BEFORE = os.path.join(HERE, "day8_before")
NAMES = ["luck", "pets", "paw", "wings", "egg", "timer", "wingpower", "shop", "overdrive"]
REFS = ["lock", "trash", "gift", "index"]
NAVY, SKY, INK = (20, 26, 58, 255), (200, 230, 255, 255), (235, 240, 255, 255)


def main(after_dir):
    load = lambda d, n: Image.open(os.path.join(d, "icon_" + n + ".png")).convert("RGBA")
    cw, ch = 380, 340
    sheet = Image.new("RGBA", (max(cw * 4, len(NAMES + REFS) * 118 + 8) + 20, 40 + ch * len(NAMES) + 300), (12, 16, 36, 255))
    dr = ImageDraw.Draw(sheet)
    for c, (label, bg) in enumerate([("before / navy", NAVY), ("after / navy", NAVY), ("before / sky", SKY), ("after / sky", SKY)]):
        dr.text((10 + c * cw + 10, 12), label, fill=INK)
    for r, n in enumerate(NAMES):
        for c, (d, bg) in enumerate([(BEFORE, NAVY), (after_dir, NAVY), (BEFORE, SKY), (after_dir, SKY)]):
            im = load(d, n)
            ox, oy = 10 + c * cw, 40 + r * ch
            cell = Image.new("RGBA", (cw - 10, ch - 10), bg)
            cell.alpha_composite(im, (4, 4))
            cell.alpha_composite(im.resize((64, 64), Image.LANCZOS), (270, 40))
            cell.alpha_composite(im.resize((32, 32), Image.LANCZOS), (286, 140))
            ImageDraw.Draw(cell).text((6, ch - 32), f"{n} ({'before' if d == BEFORE else 'after'})  256 / 64 / 32",
                                      fill=(240, 244, 255) if bg == NAVY else (20, 26, 58))
            sheet.alpha_composite(cell, (ox, oy))
    # weight comparison: the new icons beside the polished references, 128 px and 32 px
    y0 = 40 + ch * len(NAMES) + 10
    row = Image.new("RGBA", (sheet.width - 20, 280), NAVY)
    rd = ImageDraw.Draw(row)
    for k, n in enumerate(NAMES + REFS):
        im = load(after_dir if n in NAMES else UI, n)
        x = 8 + k * 118
        row.alpha_composite(im.resize((112, 112), Image.LANCZOS), (x, 8))
        row.alpha_composite(im.resize((32, 32), Image.LANCZOS), (x + 40, 130))
        rd.text((x + 4, 172), n + ("" if n in NAMES else " (ref)"), fill=INK)
    sm = Image.new("RGBA", (len(NAMES + REFS) * 40 + 8, 40), SKY)
    for k, n in enumerate(NAMES + REFS):
        sm.alpha_composite(load(after_dir if n in NAMES else UI, n).resize((32, 32), Image.LANCZOS), (8 + k * 40, 4))
    sm = sm.resize((sm.width * 2, 80), Image.NEAREST)
    row.alpha_composite(sm.crop((0, 0, min(sm.width, row.width), 80)), (0, 192))
    sheet.alpha_composite(row, (10, y0))
    out = os.path.join(HERE, "day8_icons_before_after.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else UI)
