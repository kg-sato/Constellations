"""sign_SunScarab: the black sun with a rim of gold rays, half sunk; one design for two places: small as the horn on the scarab's head (SunScarab.py) and as tall as a tower in the dunes of glass (its film).
Half a disc of black glass, round it a thin ring of fire (the eclipse), a stepped rim of gold, seven rays, long and short by turns.
    crown(scale)  -> {"Glass": [pieces], "Gold": [pieces], "Light": [pieces]}      pieces = dict(V, F, C, ...) as everywhere in beasts_voxel (corners, faces with four corners, colours 0..255); Light glows (Neon, colour LIGHT)
scale = how high its middle ray reaches, in your units. x = its left, -y = its front, z = up; it stands on z = 0 and goes on a little below it, the middle at (0, 0, 0). In Roblox: (-x, z, y).
Runs in every Python with numpy:   python tools/art/beasts_boss/sign_SunScarab.py    prints sizes and triangles, checks that nothing is inside out"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "beasts_voxel"))
from _voxel import A, Block, pieces, side_tone, turn, unit  # noqa: E402, F401

TONES = dict(glass=(20, 15, 22), clear=(84, 58, 66), deep=(12, 8, 14), edge=(116, 40, 18), gold=(222, 138, 26), pale=(255, 222, 112), root=(120, 58, 18))
LIGHT = (255, 138, 40)
N = 32                                                      # so many squares high is it
DISC, RING, RIM = 12.5, 15, 18                                # radii in squares
FACE = A([(0, 1, 0), (-1, 0, 0), (0, 0, 1)])                # the frame of a plate that looks to the front: through it, across, up
LONG, SHORT = ((4, 4), (3, 4), (2, 3), (1, 3)), ((3, 4), (2, 3), (1, 3))
RAYS = [(0, LONG, 0), (26, SHORT, 0), (-26, SHORT, 0), (52, LONG, 0), (-52, LONG, 0), (78, SHORT, 0), (-78, SHORT, 0)]                     # degrees, outline


def crown(scale=1.0, tones=TONES, low=-2):
    """low = how many squares it goes on below z = 0"""
    c = scale / N

    def paint(tone, V, D):
        r = np.linalg.norm(V[:, [0, 2]], axis=1, keepdims=True) / c
        q = np.tile(A(tones[tone]), (len(V), 1))
        if tone == "gold":                                  # deep at its root, bright at the tip
            u = np.clip((r - RIM) / (N - RIM), 0, 1)
            q = q * (1 - u) + A(tones["pale"]) * u * .92 + q * u * .08
        return np.clip(q * side_tone(D), 0, 255)
    half = lambda r, low=low: A([(r, low), *[(r * np.cos(t), max(low, r * np.sin(t))) for t in np.linspace(-.05, np.pi + .05, 60)], (-r, low)]) * c      # noqa: E731
    got = {"Glass": [], "Gold": [], "Light": []}
    disc = Block((0, 0, 0), FACE, c).outline((-c, c), half(RIM - .5), "deep").outline((-2 * c, 2 * c), half(DISC), "edge").outline((-2 * c, 2 * c), half(DISC - 1), "glass")
    disc.ledge = False
    rim = Block((0, 0, 0), FACE, c).outline((-4 * c, 4 * c), half(RIM), "gold")
    rim.ops.append(("outline", ([-9 * c, 9 * c], half(RING)), 0, 2.0, "gold", True))
    fire = Block((0, 0, 0), FACE, c)
    fire.ledge = False
    fire.outline((-3 * c, 3 * c), half(RING + .4, low + 1), "gold")
    fire.ops.append(("outline", ([-9 * c, 9 * c], half(DISC)), 0, 2.0, "gold", True))
    rays = []
    for way, rows, _ in RAYS:
        b, z = Block((0, abs(way) * .002 * c, 0), turn(y=way), c), RIM - 1
        for w, n in rows:
            b.box((-w * c, w * c), (-2 * c, 2 * c), (z * c, (z + n) * c), 0, "gold")
            if w > 1:
                b.box(((1 - w) * c, (w - 1) * c), (-3 * c, 3 * c), (z * c, (z + n - (w == 2)) * c), 0, "gold")
            z += n
        rays.append(b)
    got["Glass"] = pieces([disc], paint)
    got["Gold"] = pieces([rim, *rays], paint)
    got["Light"] = pieces([fire], paint)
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
