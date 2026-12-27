"""The three-quarter views of creatures on one sheet (offline):  python tools/art/beast_sheet.py <out.jpg> <columns> [Id ...]   no Ids = all"""
import pathlib
import sys

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
out, cols, ids = sys.argv[1], int(sys.argv[2]), sys.argv[3:] or sorted(p.stem for p in (ROOT / "tools/art/beasts").glob("[A-Z]*.py"))
got = [(i, ROOT / "qa/beasts" / f"{i}.jpg") for i in ids]
got = [(i, p) for i, p in got if p.exists()]
w, h = 2000 // cols, 2000 // cols * 9 // 10
sheet = Image.new("RGB", (cols * w, -(-len(got) // cols) * h))
for k, (i, p) in enumerate(got):
    im = Image.open(p).convert("RGB")
    a, b = im.size
    x, y = k % cols * w, k // cols * h
    sheet.paste(im.crop((a // 2, 0, a, b // 2)).resize((w, h), Image.LANCZOS), (x, y))
    ImageDraw.Draw(sheet).text((x + 6, y + h - 16), i, "black")
sheet.save(out, quality=90)
print(len(got), sheet.size)
