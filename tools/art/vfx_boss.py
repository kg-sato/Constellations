"""vfx_boss: three Beam strips for the entrances of the bosses (Cine/SetsBoss), both repeat along their length (the picture's height).
  vfx_strands   256 x 1024: a sheet of streaming light: many fine lines side by side, each with bright and faint stretches, clear gaps between them. The ribbon of
                northern light and the inside of it
  vfx_strands_far  256 x 1024: the same with few and broad lines, for a ribbon that is seen from far away, where the fine ones melt into a veil
  vfx_spray     512 x 512: water torn upward: ragged streaks and drops in a mist, thick in the middle, gone at both sides. What stands round a thing that breaks the sea
    python tools/art/vfx_boss.py      then: python tools/vfx_upload.py vfx_strands vfx_strands_far vfx_spray"""
import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/textures/vfx"
rng = np.random.default_rng(12)


def wave(n, k, seed):
    """a smooth line of n values that ends as it begins, 0..1, with k bumps or so"""
    r = np.random.default_rng(seed)
    t = np.arange(n) / n * 2 * np.pi
    v = sum(r.uniform(.4, 1) * np.sin(t * f + r.uniform(0, 7)) / f ** .4 for f in range(1, k + 1))
    return (v - v.min()) / np.ptp(v)


def strands(w=256, h=1024, s=3, lines=74, wides=(.0016, .0026, .004, .007, .016), thin=1.0):
    x = (np.arange(w * s) + .5) / (w * s)
    a = np.zeros((h, w * s))
    for i in range(lines):
        at, wide = rng.uniform(.04, .96), rng.choice(wides, p=(.3, .3, .2, .14, .06))
        way = at + .012 * (wave(h, 2, 100 + i) - .5) * 2
        much = np.clip(wave(h, 5, 300 + i) * 1.5 - .3, .06, 1) * rng.uniform(.35, 1) * (.5 if wide > .012 * wides[0] / .0016 else 1)
        a = 1 - (1 - a) * (1 - much[:, None] * np.exp(-((x[None] - way[:, None]) / wide) ** 2))
    veil = .16 + .2 * np.stack([wave(w * s, 9, 7)] * h) * (.5 + .5 * wave(h, 3, 8))[:, None]
    side = np.clip(np.minimum(x, 1 - x) / .16, 0, 1) ** 1.3
    a = (1 - (1 - a) * (1 - veil * thin)) * side
    return a.reshape(h, w, s).mean(2)


def noise(w, h, nx, ny, seed):
    """value noise on a grid of nx x ny cells that repeats both ways"""
    g = np.random.default_rng(seed).random((ny, nx))
    x, y = np.arange(w) / w * nx, np.arange(h) / h * ny
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    q = lambda b, a: g[np.ix_(b % ny, a % nx)]                              # noqa: E731
    return (q(j, i) * (1 - u) + q(j, i + 1) * u) * (1 - v)[:, None] + (q(j + 1, i) * (1 - u) + q(j + 1, i + 1) * u) * v[:, None]


def spray(w=512, h=512):
    n = .42 * noise(w, h, 9, 3, 1) + .3 * noise(w, h, 24, 7, 2) + .28 * noise(w, h, 70, 16, 3)
    x = np.abs((np.arange(w) + .5) / w * 2 - 1)[None]
    a = np.clip((n - .3 - .3 * x ** 2) * 2.6, 0, 1) ** 1.2 * np.clip((1 - x) / .35, 0, 1)
    for _ in range(420):                                                    # drops, drawn out along their way
        cx, cy, r, long = rng.uniform(40, w - 40), rng.integers(0, h), rng.uniform(.8, 2.3), rng.uniform(2, 7)
        ys = np.arange(-int(long * r * 2), int(long * r * 2) + 1)
        xs = np.arange(int(cx - 6), int(cx + 7))
        d = np.exp(-((xs[None] - cx) / r) ** 2 - (ys[:, None] / (long * r)) ** 2)
        k = np.ix_((cy + ys) % h, xs)
        a[k] = np.maximum(a[k], d * rng.uniform(.5, 1))
    return a


def main():
    man = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    for name, a, use in (("vfx_strands", strands(), "Beam strip 256x1024, repeats along the beam: fine lines of streaming light. The ribbon of northern light of the bosses' entrances. tools/art/vfx_boss.py"),
                         ("vfx_strands_far", strands(lines=17, wides=(.006, .009, .013, .02, .034), thin=.3), "Beam strip 256x1024, repeats along the beam: a few broad lines of streaming light, for a ribbon seen from far off. tools/art/vfx_boss.py"),
                         ("vfx_spray", spray(), "Beam strip 512x512, repeats along the beam: water torn upward, streaks and drops in mist. The sea round a boss that rises. tools/art/vfx_boss.py")):
        im = np.full((*a.shape, 4), 255, np.uint8)
        im[..., 3] = np.clip(a * 255, 0, 255)
        assert im[:, 0, 3].max() < 40 and im[:, -1, 3].max() < 40, "hard edge"
        Image.fromarray(im, "RGBA").save(OUT / f"{name}.png", optimize=True)
        man = [e for e in man if e["name"] != name] + [{"file": f"{name}.png", "name": name, "use": use}]
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
