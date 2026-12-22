"""White pictures for the boost pill and its hover card (HUDController), tinted in the game with the boost's own colour.
Tap Simulator REBORN's card has a paint splash behind the icon and a faint repeated pattern; ours are a burst of cloud and
feathers (the game's theme: wings and flying).
    python tools/art/hud_art.py      writes assets/ui/ui_ring.png, ui_puff.png, ui_feathers.png"""
import pathlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets/ui"
K = 4


def save(name, alpha, light=None):
    """alpha 0..1 at K times the size; light 0..1 = how white (1) the picture is"""
    h, w = alpha.shape
    box = lambda v: v.reshape(h // K, K, w // K, K).mean((1, 3))
    a = box(alpha)
    c = np.ones_like(a) if light is None else box(light * alpha) / np.maximum(a, 1e-4)
    Image.fromarray((np.dstack([c, c, c, a]) * 255 + .5).astype("uint8"), "RGBA").save(OUT / f"{name}.png", optimize=True)


def ring(n=256):
    N = n * K
    y, x = np.mgrid[0:N, 0:N] + .5
    r = np.hypot(x - N / 2, y - N / 2) / N
    save("ui_ring", ((r < .485) & (r > .385)).astype(float))


def puff(n=256):
    """a burst of cloud: round lobes of different sizes in a circle, four loose drops, lit from the top left"""
    N = n * K
    y, x = np.mgrid[0:N, 0:N] / N
    rng = np.random.default_rng(5)
    best = np.zeros((N, N))
    height = np.zeros((N, N))
    lobes = [(.5, .5, .25)]
    for i in range(9):
        a = i / 9 * 2 * np.pi + rng.uniform(-.12, .12)
        lobes.append((.5 + np.cos(a) * .255, .5 + np.sin(a) * .235, (.125, .155, .105)[i % 3]))
    lobes += [(.075, .30, .035), (.93, .66, .042), (.83, .115, .036), (.19, .915, .03)]
    for cx, cy, r in lobes:
        d = np.hypot(x - cx, y - cy) / r
        inside = d < 1
        z = np.where(inside, r * np.sqrt(np.maximum(1 - d * d, 0)), 0)
        height = np.maximum(height, z)
        best = np.maximum(best, inside)
    height = ndimage.gaussian_filter(height, .008 * N)
    gy, gx = np.gradient(height * N)
    light = np.clip(.80 + (gx * -.35 + gy * -.75) * -.30, .55, 1)
    save("ui_puff", best, light)


def feathers(n=256):
    """a tile of small feathers, every second one turned the other way"""
    N = n * K
    im = Image.new("L", (N, N))

    def feather(cx, cy, s, turn):
        layer = Image.new("L", (N, N))
        d = ImageDraw.Draw(layer)
        t = np.linspace(0, 1, 40)
        wide = np.sin(np.pi * t ** .8) ** .8 * .17 * s  # vane half width along the feather
        bend = .10 * s * np.sin(np.pi * t)
        ax = (t - .5) * s
        up = [(a, b - w) for a, b, w in zip(ax, -bend, wide)]
        low = [(a, b + w) for a, b, w in zip(ax, -bend, wide)]
        poly = [(cx + a, cy + b) for a, b in up + low[::-1]]
        d.polygon(poly, fill=255)
        d.line([(cx + a, cy + b) for a, b in zip(ax, -bend)] + [(cx + s * .66, cy + .03 * s)], fill=0, width=int(.028 * s))  # the quill
        d.line([(cx + s * .5, cy), (cx + s * .66, cy + .03 * s)], fill=255, width=int(.05 * s))
        for k, side in ((.38, 1), (.58, -1), (.72, 1)):  # splits in the vane
            i = int(k * 39)
            x0, y0, w = ax[i], -bend[i], wide[i]
            d.line([(cx + x0, cy + y0 + side * w * .25), (cx + x0 - .09 * s, cy + y0 + side * w * 1.3)], fill=0, width=int(.03 * s))
        return layer.rotate(turn, center=(cx, cy), resample=Image.BICUBIC)
    out = np.zeros((N, N))
    for gx, gy, turn in ((.25, .25, 38), (.75, .25, -142 + 180 + 76), (.25, .75, -38 + 180), (.75, .75, 38)):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                if ox == oy == 0:
                    out = np.maximum(out, np.asarray(feather(gx * N, gy * N, .27 * N, turn), float) / 255)
    save("ui_feathers", out)


if __name__ == "__main__":
    ring(), puff(), feathers()
