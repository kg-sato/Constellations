"""reveal_sparks (owner, 2026-12-22: "Make sure that the artstyle for everything is the same, The blocky cartoon one of the clouds
looks pretty good for now"): the light of the reveal films in blocks. A spark keeps the halo it had, round a shaded cube; a line of
light is a row of blocks, its head at the top; a ring on the ground is laid of blocks and keeps its glow; petals and feathers are laid of blocks.
    python tools/art/reveal_sparks.py        writes the pictures listed in PICS and their rows in the manifest
Then, in the Studio queue: python tools/vfx_upload.py <their names>"""
import math
import pathlib
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import jsonlock  # noqa: E402

VFX = pathlib.Path(__file__).resolve().parents[2] / "assets" / "textures" / "vfx"
TOP, SIDE, DARK = 255, 176, 112  # a block's three faces


def over(halo, solid):
    """a grey picture with its own alpha, laid on white light"""
    s = np.asarray(solid).astype(float) / 255
    a, h = s[..., 1], np.clip(np.asarray(halo).astype(float), 0, 1)
    alpha = a + h * (1 - a)
    grey = np.where(alpha > 0, (s[..., 0] * a + h * (1 - a)) / np.maximum(alpha, 1e-6), 1)
    return Image.fromarray((np.dstack([grey, grey, grey, alpha]) * 255 + 0.5).astype(np.uint8), "RGBA")


def cubeglow():
    """2x2: the four shaded cubes, small, each in the middle of the old spark's halo"""
    cubes, cell, side = Image.open(VFX / "vfx_cubes_fb.png").convert("RGBA"), 256, 80
    halo = np.asarray(Image.open(VFX / "vfx_ember.png").convert("RGBA").resize((cell, cell), Image.LANCZOS)).astype(float)[..., 3] / 255
    out = Image.new("RGBA", (2 * cell, 2 * cell))
    for i in range(4):
        x, y = i % 2 * cell, i // 2 * cell
        c = cubes.crop((x, y, x + cell, y + cell))
        c = c.crop(c.getchannel("A").getbbox())
        k = side / max(c.size)
        c = np.asarray(c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)).astype(float) / 255
        solid = np.zeros((cell, cell, 2))
        t, l = (cell - c.shape[0]) // 2, (cell - c.shape[1]) // 2
        solid[t:t + c.shape[0], l:l + c.shape[1], 0] = (c[..., :3].mean(-1) ** 1.6) * 255  # the faces apart also when it burns bright
        solid[t:t + c.shape[0], l:l + c.shape[1], 1] = c[..., 3] * 255
        out.paste(over(np.minimum(halo * 1.2, 0.85), solid.astype(np.uint8)), (x, y))
    return out


def block(d, pts, up, k):
    """a block seen from a little above: its top, and under it the side that is turned away from the light"""
    low = [(x + up[0], y + up[1]) for x, y in pts]
    d.polygon(hull(pts + low), fill=(int(DARK * k), 255))
    d.polygon(low[:2] + pts[1::-1], fill=(int(SIDE * k), 255))
    d.polygon(pts, fill=(int(TOP * k), 255))


def hull(p):
    p = sorted(set(p))

    def half(q):
        h = []
        for c in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(c)
        return h[:-1]
    return half(p) + half(p[::-1])


def shine(solid, blur, k):
    return np.asarray(solid.getchannel(1).filter(ImageFilter.GaussianBlur(blur))).astype(float) / 255 * k


def streak():
    n, ss, rnd = 256, 4, random.Random(4)
    im = Image.new("LA", (n * ss, n * ss))
    d, y, w = ImageDraw.Draw(im), 22.0, 25.0
    row = []
    while y < n - 26 and w > 2.5:
        h = w * 1.25 + 4
        row.append((n / 2 + rnd.uniform(-0.1, 0.1) * w, y, w, h))
        y, w = y + h * 0.94, w * 0.86
    for x, y, w, h in row[::-1]:
        q = [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x - w / 2, y + h)]
        d.rounded_rectangle([c * ss for c in (*q[0], *q[2])], w * 0.18 * ss, fill=(TOP, 255))
        d.rectangle([(x + w * 0.22) * ss, (y + w * 0.12) * ss, (x + w / 2) * ss, (y + h - w * 0.12) * ss], fill=(SIDE, 255))
        d.rectangle([(x - w * 0.4) * ss, (y + h - w * 0.16) * ss, (x + w / 2) * ss, (y + h) * ss], fill=(DARK, 255))
    im = im.resize((n, n), Image.LANCZOS)
    return over(shine(im, 7, 0.8), im)


def ring():
    n, ss, rnd = 512, 4, random.Random(7)
    im = Image.new("LA", (n * ss, n * ss))
    d, mid = ImageDraw.Draw(im), n * ss / 2
    rows = []
    for count, r0, r1, lift, full in ((40, 0.71, 0.75, 4, 0.3), (42, 0.79, 0.905, 9, 1.0)):  # a few crumbs run inside the row
        for i in range(count):
            if rnd.random() > full:
                continue
            a, half = (i + rnd.uniform(-0.1, 0.1)) / count * 2 * math.pi, math.pi / count * rnd.uniform(0.84, 0.98) * (1 if full == 1 else 0.45)
            j, k = rnd.uniform(-0.02, 0.012), rnd.uniform(-0.016, 0.014)
            pts = [(mid + math.cos(b) * (r + e) * mid, mid + math.sin(b) * (r + e) * mid) for b, r, e in ((a - half, r0, j), (a + half, r0, j), (a + half, r1, k), (a - half, r1, k))]
            rows.append((lift, math.sin(a), pts, rnd.uniform(0.86, 1)))
    for lift, _, pts, k in sorted(rows, key=lambda q: q[:2]):
        block(d, pts, (0, lift * ss), k)
    im = im.resize((n, n), Image.LANCZOS)
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5) / (n / 2)
    glow = np.where(r < 0.8, np.exp(-((0.8 - r) / 0.17) ** 2), np.exp(-((r - 0.8) / 0.085) ** 2)) * 0.6  # the ring's light, further in than out
    return over(np.where(r > 0.985, 0, glow), im)


def laid(bricks, turn, lift):
    """bricks (across, along, wide, long, shade) of a flat thing that points up, turned by `turn` degrees; the light comes from above"""
    n, ss, c, s = 256, 4, math.cos(math.radians(turn)), math.sin(math.radians(turn))
    im = Image.new("LA", (n * ss, n * ss))
    d, low = ImageDraw.Draw(im), lift * ss

    def at(x, y):
        return ((n / 2 + x * c + y * s) * ss, (n / 2 + x * s - y * c) * ss)
    quads = [([at(x - w / 2, y - h / 2), at(x - w / 2, y + h / 2), at(x + w / 2, y + h / 2), at(x + w / 2, y - h / 2)], k) for x, y, w, h, k in bricks]
    for pts, k in sorted(quads, key=lambda q: sum(p[1] for p in q[0])):
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if ax > bx:  # this edge looks down: its side shows
                d.polygon([(ax, ay), (bx, by), (bx, by + low), (ax, ay + low)], fill=(int((SIDE if by > ay else DARK) * k), 255))
        d.polygon(pts, fill=(int(TOP * k), 255))
    return im.resize((n, n), Image.LANCZOS)


def flat(im):
    g, a = im.split()
    return Image.merge("RGBA", (g, g, g, a))


def petal():
    """a small thick petal of cubes, the notch at its tip; one half turned a little from the light"""
    rows = ("##.##", "#####", "#####", "#####", ".###.", "..#..")
    bricks = [((j - 2) * 30, (2.4 - i) * 30, 31, 31, (1 if j < 3 else 0.86) - 0.05 * ((i + j) % 2)) for i, row in enumerate(rows) for j, c in enumerate(row) if c == "#"]
    return flat(laid(bricks, 20, 13))


def feather():
    """two rows of barbs that step out and in again beside a shaft"""
    bricks = [(0, -84, 9, 44, 0.8)]
    for i, (left, right) in enumerate(((13, 18), (24, 28), (30, 32), (31, 24), (29, 30), (23, 25), (14, 15))):
        y = -50 + i * 23
        bricks += [(-left / 2 - 3, y, left, 22, 0.98 if i % 2 else 0.88), (right / 2 + 3, y - 5, right, 22, 0.84 if i % 2 else 0.94)]
    bricks += [(0, 22, 8, 160, 1), (0, 107, 13, 18, 1)]
    return flat(laid(bricks, 45, 6))


PICS = {
    "vfx_cubeglow_fb": (cubeglow, "Flipbook 2x2 (512 px, one frame a particle): a shaded cube in the halo of vfx_ember. Sparks of the reveal films. tools/art/reveal_sparks.py"),
    "vfx_cubestreak": (streak, "Sprite 256: a row of blocks getting smaller, head on top, with a soft glow. Lines and gusts of the reveal films. tools/art/reveal_sparks.py"),
    "vfx_cubering": (ring, "Sprite 512: a flat ring laid of blocks with its light, grown by Size. Shock rings of the reveal films. tools/art/reveal_sparks.py"),
    "vfx_cubepetal": (petal, "Sprite 256: a petal laid of small cubes. Petals and leaves of the reveal films. tools/art/reveal_sparks.py"),
    "vfx_cubefeather": (feather, "Sprite 256: a feather laid of blocks, quill at the lower left. Feathers of the reveal films. tools/art/reveal_sparks.py"),
}

if __name__ == "__main__":
    rows = []
    for name, (paint, use) in PICS.items():
        im = paint()
        a = np.asarray(im)[..., 3]
        assert max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) <= 2, name + " touches its border"
        im.save(VFX / f"{name}.png", optimize=True)
        g = np.asarray(im).astype(float) / 255
        print(name, im.size, "light %.4f" % (g[..., 0] * g[..., 3]).mean())
        rows.append({"file": f"{name}.png", "name": name, "use": use})
    jsonlock.update(str(VFX / "manifest.json"), lambda man: [e for e in man if e["name"] not in PICS] + rows, [])
