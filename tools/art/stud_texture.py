"""Paint assets/textures/StudRelief.png: the shared stud tile for pets and wings (Day 4). Plain Python + Pillow.

  python tools/art/stud_texture.py

One UV unit holds 2 x 2 studs: centres at (0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75), radius 0.15 (0.3 of
the stud pitch). UV (0, 0) and the tile edges are flat, so a face mapped to (0, 0) shows no stud. The tile is near
white (flat 242): MeshPart.TextureID multiplies it with the vertex colours, so the palette stays bright."""
import math, pathlib
from PIL import Image

N, SS = 256, 4
FLAT, TOP, RING = 242.0, 250.0, 208.0
R, RIM_IN, RIM_OUT = 0.15, 0.022, 0.026
out = Image.new("L", (N, N))
px = out.load()
for y in range(N):
    for x in range(N):
        acc = 0.0
        for sy in range(SS):
            for sx in range(SS):
                u, v = (x + (sx + 0.5) / SS) / N, (y + (sy + 0.5) / SS) / N
                du, dv = (u % 0.5) - 0.25, (v % 0.5) - 0.25
                d = math.hypot(du, dv)
                lit = (-(du + dv) / (d * 1.4142)) if d > 1e-6 else 0.0   # +1 on the upper-left rim, -1 lower-right
                if d < R - RIM_IN:
                    val = TOP + 5.0 * lit * (d / R)
                elif d < R + RIM_OUT:
                    val = RING + 22.0 * lit
                else:
                    val = FLAT
                acc += val
        px[x, y] = int(round(max(0.0, min(255.0, acc / (SS * SS)))))
dst = pathlib.Path(__file__).resolve().parents[2] / "assets" / "textures" / "StudRelief.png"
out.convert("RGB").save(dst)
print("wrote", dst, "mean", sum(out.getdata()) / (N * N))
