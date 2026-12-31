"""sign_AngelCapybara: a halo as wide as a square, one design for two places: lying over its head, and standing on its edge in the sea of clouds (its film). A broad ring of gold in twelve plates with
grooves between them, six of the plates larger, one for each wing; an inner ring of light that is as broad as the gold.
    crown(scale, standing=True)  -> {"Ice": [pieces], "Light": [pieces]}       pieces = dict(V, F, C, ...) as everywhere in beasts_voxel (corners, faces with four corners, colours 0..255); Light glows (Neon, colour LIGHT)
    ring(w, part, glow, o, R, radius)   builds it into a body; the ring lies in x and y of the frame R
scale = its outer width in your units. standing: it stands on z = 0 and looks to the front; else it lies, its middle at (0, 0, 0). x = its left, -y = its front, z = up; in Roblox (-x, z, y).
    python tools/art/beasts_boss/sign_AngelCapybara.py      prints sizes and triangles"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _mass import A, Statue  # noqa: E402
from _voxel import turn  # noqa: E402

LIGHT = (255, 222, 122)
TONES = dict(deep=(104, 66, 30), gold=(232, 172, 52), goldlow=(176, 112, 30), goldhigh=(255, 220, 120), rim=(255, 238, 176), under=(120, 78, 34))
WIDE = 13.0                                                 # its outer radius in its own units


def ring(w, part, glow, o, R, radius=WIDE, h=.5):
    k = radius / WIDE
    for i in range(12):
        T, big = R @ turn(z=30 * i), i % 2 == 0             # a plate: it lies at -y of its own frame
        half = np.tan(np.radians(15)) * WIDE
        c, out = w.block(part, o, T, h, None, k), WIDE if big else WIDE - 1.0
        c.tint = w.shade(o, -T[:, 1], (WIDE - 4.4) * k, WIDE * k, "goldlow", "goldhigh", ("gold",))
        x = half - .25 - (0 if big else .15)
        for y0, y1, z in ((out - 1.0, out, .5), (out - 3.0, out - 1.0, 1.5 if big else 1.0), (WIDE - 4.5, out - 3.0, 1.0 if big else .5)):
            c.box((-x * y1 / WIDE, x * y1 / WIDE), (-y1, -y0), (-z, z), 0, "gold")
        d = w.block(part, o, T @ turn(z=15), h, None, k)
        d.box((-1.2, 1.2), (1.5 - WIDE, 4.2 - WIDE), (-.5, .5), 0, "deep")                                       # what holds it together in the grooves
        g = w.light(glow, LIGHT, A(o) + T @ A(0, .06, .04) * k, T, h, k)
        g.box((-half * .66, half * .66), (4.6 - WIDE, 7.6 - WIDE), (-.5, .5), 0, "light")


def crown(scale=1.0, standing=True):
    w = Statue(TONES, .5)
    ring(w, "Ice", "Light", A(0, 0, 0), np.stack([A(1, 0, 0), A(0, 0, 1), A(0, -1, 0)], 1) if standing else np.eye(3))
    got = w.meshes()
    V = np.concatenate([p["V"] for q in got.values() for p in q])
    k, low = scale / np.ptp(V[:, 0]), A(0, 0, V[:, 2].min() if standing else 0)
    for q in got.values():
        for p in q:
            p["V"] = (p["V"] - low) * k
    return got


if __name__ == "__main__":
    for standing in (True, False):
        q = [p for v in crown(60.0, standing).values() for p in v]
        V = np.concatenate([p["V"] for p in q])
        assert abs(np.ptp(V[:, 0]) - 60) < 1e-6 and (not standing or abs(V[:, 2].min()) < 1e-6)
        print("standing" if standing else "lying", "from %s to %s, %d triangles" % (V.min(0).round(2), V.max(0).round(2), sum(2 * len(p["F"]) for p in q)))
