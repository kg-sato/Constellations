"""Two pictures that tile, laid over the films' models (29 December, a reviewer: the clouds he breaks through show "huge, smooth, empty faces", the golden
player is "even mustard yellow with hardly any shine"):
    vfx_cloudtile   1024: soft cubes of mixed size heaped side by side, light from above. Only what they do to a face is in it: a wide soft shade between them (since 2027-01-01; the dusky
                    seams before were read as cracks in a stone wall, owner), white upper edges, clear between, so that the part's own colour stays (a SurfaceAppearance laid over it: FilmSets.CloudTile, tools/film_sets_swap.py). One tile
                    lies over TILE = 18 studs (tools/art/film_clouds.py gives the wall and the sea their places on it; Cine/CloudWall lays it on)
    vfx_cloudglow   256: the light inside the cloud, for the same skin's EmissiveMask: most where the light comes in from above. What stands in the shade
                    stays airy and does not turn into dark blue stone; how much = EmissiveStrength (Cine/CloudWall)
    vfx_goldleaf    512: polished gold as a surface that mirrors a sky and a ground: bright bands, deep gold between them, soft dents. Cine/PotionFilm
    python tools/art/vfx_film_tiles.py        -> assets/textures/vfx/*.png and their rows in manifest.json; then tools/vfx_upload.py vfx_cloudtile vfx_cloudglow vfx_goldleaf"""
import json
import pathlib

import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets" / "textures" / "vfx"


def soft(a, r):
    """blurred by r pixels, over the edges"""
    n = a.shape[0]
    f = np.fft.fftfreq(n)
    g = np.exp(-2 * (np.pi * r) ** 2 * (f[:, None] ** 2 + f[None] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def clouds(n=1024, seed=6):
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] + .5
    high, who = np.full((n, n), -1.0), np.zeros((n, n), int)
    spots = []
    for big, count in ((128, 20), (92, 42), (62, 70), (40, 60)):       # half sides in pixels, 57 of them to a stud
        tries = 0
        while count and tries < 4000:
            tries += 1
            c, s = r.uniform(0, n, 2), big * r.uniform(.82, 1.18)
            near = [np.hypot(*((c - o + n / 2) % n - n / 2)) / (s + t) for o, t in spots]
            if min(near, default=9) > .62:
                spots.append((c, s))
                count -= 1
    for k, (c, s) in enumerate(spots):
        a, wide = np.radians(r.uniform(-14, 14)), s * r.uniform(.9, 1.12)
        dx, dy = (x - c[0] + n / 2) % n - n / 2, (y - c[1] + n / 2) % n - n / 2
        u, v = dx * np.cos(a) + dy * np.sin(a), dy * np.cos(a) - dx * np.sin(a)
        e = .62 * s                                                       # the round of its edge
        d = np.hypot(np.maximum(np.abs(u) - wide + e, 0), np.maximum(np.abs(v) - s + e, 0))
        h = r.uniform(.2, .6) * s + r.uniform(-.09, .09) * u + r.uniform(-.09, .09) * v + np.sqrt(np.maximum(e * e - d * d, 0)) - e
        on = (d < e) & (h > high)
        high[on], who[on] = h[on], k
    high = soft(high, 13)                                                  # clouds, not masonry: no line anywhere, only hills and hollows
    gx, gy = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / 2, (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / 2
    m = 1 / np.sqrt(1 + gx * gx + gy * gy)
    sun = np.clip((-gx * -.32 + gy * .62 + .72) * m, 0, 1.2)               # from above, a little from the left
    deep = np.clip((soft(high, 30) - high) / 52, 0, 1)                     # what lies lower than all round it
    tone = np.array([r.uniform(-.03, .03) for _ in spots])[who]
    k = np.clip(.42 + .6 * sun - .75 * deep + 1.4 * tone, 0, 1) ** 1.25
    shade, edge = np.clip((.8 - k) / .8, 0, 1) * .34, np.clip((k - .72) / .28, 0, 1) ** 1.6 * .36
    return np.dstack([np.where((edge > shade)[..., None], 255.0, np.array((116, 112, 176.0))), 255 * np.maximum(shade, edge)]), 255 * np.clip(.45 + .65 * (k - .55), .3, 1)


def gold(n=512, seed=3):
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)))
    q = np.fft.fftfreq(n) * n
    def noise(lo, stretch):
        a = np.real(np.fft.ifft2(f * np.exp(-((q[:, None] * stretch) ** 2 + q[None] ** 2) / lo ** 2)))
        return (a - a.min()) / np.ptp(a)
    y, x = np.mgrid[0:n, 0:n] / n
    u = (2 * y + x + .9 * noise(2.1, 1.0) + .07 * noise(9, 2.2)) % 1                  # what it mirrors runs over it in slanting bands
    at = (0, .16, .3, .42, .5, .58, .7, .86, 1)
    ramp = ((150, 84, 10), (206, 134, 26), (246, 188, 60), (255, 232, 140), (255, 252, 226), (255, 224, 120), (232, 164, 40), (176, 106, 14), (150, 84, 10))
    return np.stack([np.interp(u, at, [c[i] for c in ramp]) for i in range(3)], -1)


def main():
    rows = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    tile, glow = clouds()
    for name, a, use in (("vfx_cloudtile", tile, "Tile 1024, 18 studs: soft cubes heaped side by side, near white. Over the clouds of the films (Cine/CloudWall). tools/art/vfx_film_tiles.py"),
                         ("vfx_cloudglow", np.repeat(glow[::4, ::4, None], 3, 2), "Tile 256: the light inside the cloud, the same skin's EmissiveMask. tools/art/vfx_film_tiles.py"),
                         ("vfx_goldleaf", gold(), "Tile 512: polished gold with bright bands. The golden player (Cine/PotionFilm). tools/art/vfx_film_tiles.py")):
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT / f"{name}.png", optimize=True)
        rows = [q for q in rows if q["name"] != name] + [{"file": f"{name}.png", "name": name, "use": use}]
        print(name, (OUT / f"{name}.png").stat().st_size // 1024, "KB")
    (OUT / "manifest.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
