"""vfx_updraft: the way up over the launch pad (WorldBuilder/Hub), a strip that repeats along its length: arrows of small white cubes in a soft light,
with fine streaks of wind between them. It replaces the wire arrows (owner, 2026-12-29: small details "like the string ... higher quality").
    python tools/art/vfx_updraft.py      then: python tools/vfx_upload.py vfx_updraft"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets/textures/vfx/vfx_updraft.png"
W, H, S = 256, 512, 4
rng = np.random.default_rng(5)


def cube(d, x, y, s, turn):
    """a cube seen a little from above: a bright face, a shaded side and foot"""
    c, n = np.cos(turn), np.sin(turn)
    def at(px, py):
        return x + (px * c - py * n) * s, y + (px * n + py * c) * s
    t = 0.2
    d.polygon([at(-.5, .5), at(.5, .5), at(.5 - t, .5 + t), at(-.5 - t, .5 + t)], fill=(150, 190, 214, 255))
    d.polygon([at(-.5, -.5), at(-.5, .5), at(-.5 - t, .5 + t), at(-.5 - t, -.5 + t)], fill=(186, 216, 234, 255))
    d.polygon([at(-.5, -.5), at(.5, -.5), at(.5, .5), at(-.5, .5)], fill=(255, 255, 255, 255))


def main():
    big = Image.new("RGBA", (W * S, H * S * 3), (0, 0, 0, 0))   # three repeats, the middle one is kept: no seam
    d = ImageDraw.Draw(big)
    for rep in range(3):
        for k in range(2):
            top = (rep + (k + 0.28) / 2) * H * S
            for i in range(-5, 6):
                u = abs(i) / 5
                s = (25 - 9 * u) * S * (0.94 + 0.12 * rng.random())
                cube(d, W * S / 2 + i * 21.5 * S, top + u * 88 * S, s, 0.62 * np.sign(i) * (0.4 + 0.6 * u))
    crisp = big.resize((W, H * 3), Image.LANCZOS)
    a = crisp.getchannel("A")
    glow = np.asarray(a.filter(ImageFilter.GaussianBlur(13)), float) * 1.25 + np.asarray(a.filter(ImageFilter.GaussianBlur(5)), float) * 0.55
    streak = np.zeros((H * 3, W))
    for _ in range(11):                                         # wind between them
        x, y, l = rng.uniform(34, W - 34), rng.uniform(0, H), rng.uniform(60, 170)
        for rep in range(3):
            ys = np.arange(H * 3)
            q = np.clip(1 - np.abs(ys - (y + rep * H)) / l, 0, 1) ** 1.6
            streak += 92 * q[:, None] * np.exp(-((np.arange(W) - x) / 1.5) ** 2)[None]
    side = np.clip(np.minimum(np.arange(W), W - 1 - np.arange(W)) / 26, 0, 1)[None]
    soft = np.clip((glow * 0.62 + streak) * side, 0, 215)
    c = np.asarray(crisp, float)
    ca = c[..., 3:] / 255
    out = np.concatenate([c[..., :3] * ca + np.array([214, 244, 255.0]) * (1 - ca), np.clip(c[..., 3:] + soft[..., None] * (1 - ca), 0, 255)], -1)
    Image.fromarray(out[H:2 * H].astype(np.uint8), "RGBA").save(OUT)
    prev = Image.new("RGB", (W * 2, H * 2), (52, 118, 190))
    im = Image.open(OUT)
    for y in (0, H):
        prev.paste(im, (0, y), im)
    prev.save(OUT.parents[3] / "qa/tmp/c6/rank/updraft.png")


main()
