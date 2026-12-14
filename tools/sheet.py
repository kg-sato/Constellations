"""Contact sheet from any pictures: python tools/sheet.py out.jpg cols width file [file ...]"""
import sys
from PIL import Image

out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = []
for f in sys.argv[4:]:
    im = Image.open(f).convert("RGB")
    ims.append(im.resize((w, round(im.height * w / im.width))))
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
hs = [max(i.height for i in r) for r in rows]
s = Image.new("RGB", (w * cols, sum(hs)))
y = 0
for r, h in zip(rows, hs):
    for x, im in enumerate(r):
        s.paste(im, (x * w, y))
    y += h
s.save(out, quality=90)
print(out, s.size)
