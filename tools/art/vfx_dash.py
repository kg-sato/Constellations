"""vfx_dash_strip (2027-01-01): the walls of the warp launch's tunnel (client/Flight/WarpLaunch). A Beam strip, 512 wide x 1024 along the beam, tiles both
ways: streaks of light laid of blocks, a bright head (up) that breaks up into smaller and smaller blocks behind it, over a faint soft sheen of the same.
    python tools/art/vfx_dash.py        then  python tools/studio_lock.py <name> -- python tools/vfx_upload.py vfx_dash_strip"""
import json, pathlib, random
import numpy as np
from PIL import Image, ImageFilter

VFX = pathlib.Path(__file__).resolve().parents[2] / "assets" / "textures" / "vfx"
W, H, CELL = 512, 1024, 8
rng = random.Random(11)
a = np.zeros((H // CELL, W // CELL))  # drawn in cells of 8 pixels: the blocks


def put(x, y, w, h, v):
    for j in range(y, y + h):
        for i in range(x, x + w):
            j2, i2 = j % a.shape[0], i % a.shape[1]
            a[j2, i2] = max(a[j2, i2], v)


free = list(range(0, a.shape[1]))
rng.shuffle(free)
for n in range(34):
    x, y = free[n], rng.randrange(a.shape[0])
    w = rng.choice((1, 1, 1, 2, 2, 3))
    long = rng.randint(10, 46)
    v = rng.uniform(0.35, 1)
    put(x, y, w, long, v)  # the head and its solid body
    at, gap = y + long, 1
    while w > 0 and gap < 6:  # behind it single blocks, farther and farther apart
        at += gap
        size = max(1, w - gap // 2)
        put(x + (w - size) // 2, at, size, max(1, 5 - gap), v * (1 - gap / 7))
        at += max(1, 5 - gap)
        gap += 1
hard = Image.fromarray((a * 255).astype("uint8")).resize((W, H), Image.NEAREST)
wide = Image.new("L", (W * 3, H * 3))
for i in range(3):
    for j in range(3):
        wide.paste(hard, (W * i, H * j))
soft = np.asarray(wide.filter(ImageFilter.GaussianBlur(26)).crop((W, H, 2 * W, 2 * H)), float) / 255
edge = np.asarray(wide.filter(ImageFilter.GaussianBlur(1.2)).crop((W, H, 2 * W, 2 * H)), float) / 255
alpha = np.clip(edge * 0.95 + soft * 0.75 + 0.05, 0, 1)
white = np.full((H, W), 255)
Image.fromarray(np.dstack([white, white, white, (alpha * 255)]).astype("uint8"), "RGBA").save(VFX / "vfx_dash_strip.png", optimize=True)
mf = VFX / "manifest.json"
man = [e for e in json.loads(mf.read_text(encoding="utf-8")) if e["name"] != "vfx_dash_strip"]
man.append({"file": "vfx_dash_strip.png", "name": "vfx_dash_strip", "use": "Beam strip 512x1024, tiles both ways: streaks of light laid of blocks, heads up. The warp launch's tunnel (Flight/WarpLaunch). tools/art/vfx_dash.py"})
mf.write_text(json.dumps(man, indent=1), encoding="utf-8")
