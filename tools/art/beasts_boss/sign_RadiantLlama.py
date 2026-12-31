"""sign_RadiantLlama: the gate of the sunrise; one design for two places: small as the horns on the llama's head (RadiantLlama.py) and as tall as a tower on the highest peak (its film).
Two horns of gold steps grow apart, close over the middle to a stepped gable and end in a point on each side; between them, on a stair, a sun.
    crown(scale)  -> {"Gold": [pieces], "Light": [pieces]}      pieces = dict(V, F, C, ...) as everywhere in beasts_voxel (corners, faces with four corners, colours 0..255); Light glows (Neon, colour LIGHT)
scale = how high it is, in your units. x = its left, -y = its front, z = up; it stands on z = 0, the middle of its foot at (0, 0, 0). In Roblox: (-x, z, y).
Runs in every Python with numpy:   python tools/art/beasts_boss/sign_RadiantLlama.py    prints sizes and triangles, checks that nothing is inside out"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "beasts_voxel"))
from _voxel import A, Block, pieces, side_tone  # noqa: E402

TONES = dict(gold=(228, 140, 34), pale=(255, 226, 132), edge=(255, 214, 112), deep=(120, 44, 52))
LIGHT = (255, 206, 104)
N = 32                                                      # so many squares high is it
# one horn from its foot to the gable: (from, to in height, inner, outer edge), in squares from the middle
HORN = ((0, 4, 3, 8), (4, 8, 5, 10), (8, 18, 7, 12), (18, 22, 6, 14), (22, 27, 11, 14), (22, 25, 4, 11))
GABLE = ((25, 28, 8), (28, 30, 5), (30, 32, 2))             # over it, over both sides: (from, to, half width)
STAIR = ((0, 2, 5), (2, 4, 3), (4, 7, 2))
SUN, ROUND = 12.5, 5.0                                      # the height of its middle, its radius


def crown(scale=1.0, tones=TONES):
    c = scale / N

    def paint(tone, V, D):                                  # deep below and near the sun's stair, bright towards the gable
        u = np.clip(V[:, 2:] / scale, 0, 1) ** 1.2
        q = np.tile(A(tones[tone]), (len(V), 1))
        if tone == "gold":
            q = q * (1 - .75 * u) + A(tones["pale"]) * .75 * u
        near = np.clip(1.6 - np.linalg.norm(V - A(0, 0, SUN * c), axis=1, keepdims=True) / (8 * c), 0, 1) * np.clip(-(D * V * (1, 0, 0)).sum(1, keepdims=True) / (5 * c), 0, 1) * .6      # what looks at the sun
        return np.clip((q * (1 - near) + A(LIGHT) * near) * side_tone(D), 0, 255)
    b = Block((0, 0, 0), None, c)
    for s in (1, -1):
        for a, z, x0, x1 in HORN:
            b.box(sorted((s * x0 * c, s * x1 * c)), (-2 * c, 2 * c), (a * c, z * c), 0, "gold")
            if x1 - x0 > 3 and a < 22:                      # a plate on it, a step inside of its edge
                b.box(sorted((s * (x0 + 1) * c, s * (x1 - 1) * c)), (-3 * c, 3 * c), ((a + (a > 0)) * c, (z - 1) * c), 0, "gold")
    for a, z, x in GABLE:
        b.box((-x * c, x * c), (-2 * c, 2 * c), (a * c, z * c), 0, "gold")
        if x > 2:
            b.box(((1 - x) * c, (x - 1) * c), (-3 * c, 3 * c), (a * c, (z - 1) * c), 0, "gold")
    for a, z, x in STAIR:
        b.box((-x * c, x * c), ((-4 + a / 2) * c, (4 - a / 2) * c), (a * c, z * c), 0, "gold")
    for z0, z1, x0, x1 in ((17, 18, 7, 12), (7, 8, 5, 10), (3, 4, 3, 8), (21, 22, 6, 14)):                         # the upper edge of every storey is bright
        b.paint((x0 * c, x1 * c), (-9 * c, 9 * c), (z0 * c, z1 * c), "edge", both=True)
    sun = Block((.02 * c, 0, .03 * c), None, c)
    sun.ledge = False
    sun.egg((0, 0, SUN * c), A(ROUND, 2.6, ROUND) * c, "edge", power=2.0)
    got = {"Gold": pieces([b], paint), "Light": pieces([sun], paint)}
    for p in got["Light"]:
        p["C"][:] = A(LIGHT)
    return got


if __name__ == "__main__":
    for s in (1.0, 60.0):
        got = crown(s)
        for p in (p for q in got.values() for p in q):
            V = p["V"].reshape(-1, 4, 3)
            assert (np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]) * (V[:, 0] - p["V"].mean(0))).sum() > 0, "a piece is inside out"
        V = np.concatenate([p["V"] for q in got.values() for p in q])
        print("scale %g: from %s to %s, %s triangles" % (s, V.min(0).round(3), V.max(0).round(3), {n: sum(2 * len(p["F"]) for p in q) for n, q in got.items()}))
