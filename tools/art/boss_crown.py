"""boss_crown: the crown of the Aurora Wyrm, one design for two places: small on its head (tools/art/beasts_boss/AuroraWyrm.py) and as tall as a tower on the rock in the sea (its film).
Five blades of ice on a bow, the middle one tallest, the outer ones lean away; clear ice, deep blue at the foot and pale at the tips, with a white rim, a vein of northern light up each blade, a piece of light burning at the foot of the middle one.
    crown(scale)  -> {"Ice": [pieces], "Light": [pieces]}     pieces = dict(V, F, C, ...) as everywhere in beasts_voxel (corners, faces with four corners, colours 0..255); Light is what glows (Neon, colour LIGHT)
    boxes(scale)  -> [(middle, size, R, tone)]                the same as plain turned boxes, for a kit with boxes of its own; they stand inside of each other, tone = a name in TONES
scale = the height of the middle blade in your units. x = its left, -y = its front, z = up; it stands on z = 0, the middle of its front foot at (0, 0, 0). In Roblox: (-x, z, y).
Runs in every Python with numpy:   python tools/art/boss_crown.py    prints sizes and triangles, checks that both forms have the same box"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "beasts_voxel"))
from _voxel import Block, side_tone, turn, unit  # noqa: E402, F401

A = lambda *q: np.array(q if len(q) > 1 else q[0], float)                                                      # noqa: E731
CELL = 1 / 30                                               # one square of its grid: the middle blade is 30 high
# a blade from its foot to its tip: (half width, how many squares high); the outline goes in by one square a step
TALL, MID, LOW = ((4, 3), (6, 10), (5, 6), (4, 4), (3, 3), (2, 2), (1, 2)), ((4, 2), (5, 9), (4, 5), (3, 4), (2, 2), (1, 2)), ((3, 1), (4, 8), (3, 4), (2, 2), (1, 2))
# (outline, place of its foot (x, y), degrees it leans outwards, degrees it is turned outwards, squares that its vein is high)
BLADES = [(TALL, (0, 0), 0, 0, 20)] + [(r, (s * x, y), s * lean, s * yaw, v) for r, x, y, lean, yaw, v in ((MID, .385, .06, 11, 14, 15), (LOW, .70, .24, 27, 30, 10)) for s in (1, -1)]
TONES = dict(ice=(48, 92, 168), tip=(168, 214, 244), rim=(206, 238, 252), band=(24, 40, 96), light=(110, 255, 184), high=(150, 116, 255))
LIGHT = TONES["light"]                                      # the colour of the vein and of the fire: green; the wyrm runs into "high" (violet) towards its head
FIRE = ((1, 1), (2, 1), (3, 2), (2, 2), (1, 2))             # the piece of light, outlined like a blade; it hangs before the foot of the middle one


def parts(scale):
    """[(origin, R, [(from, to in squares, tone)])] of each blade and of the fire"""
    out = []
    for rows, (x, y), lean, yaw, vein in BLADES:
        q, z = [((-w, 0, -3), (w, 3, 3), "band") for w in [5 if rows is TALL else 4]], 0
        q = [((a[0], a[2], a[1] - 1), (b[0], b[2], b[1] - 1), t) for a, b, t in q]                              # its foot, a square block
        for w, n in rows:
            q.append(((-w, -1, z), (w, 1, z + n), "rim"))
            if w > 1:
                q.append(((1 - w, -2, z), (w - 1, 2, z + n - (w == 2)), "ice"))
            z += n
        q.append(((-.5, -2.4, 2), (.5, 2.4, vein), "light"))
        out.append((A(x, y, 0) * scale, turn(z=yaw) @ turn(y=lean), q))
    foot = [A(*BLADES[i][1], 0) for i in (3, 1, 0, 2, 4)]                                                       # a band that joins their feet
    for a, z in zip(foot, foot[1:]):
        d = z - a
        n = np.linalg.norm(d) / CELL / 2
        out.append(((a + z) / 2 * scale, turn(z=np.degrees(np.arctan2(d[1], d[0]))), [((-n, -1.25, -2), (n, 1.25, 2), "band")]))
    q, z = [], 0
    for w, n in FIRE:
        q.append(((-w, -1.5, z), (w, 1.5, z + n), "light"))
        z += n
    out.append((A(0, -3.6 * CELL, 1.5 * CELL) * scale, np.eye(3), q))
    return out


def boxes(scale=1.0):
    return [(o + R @ ((A(a) + A(b)) / 2 * CELL * scale), (A(b) - A(a)) * CELL * scale, R, t) for o, R, q in parts(scale) for a, b, t in q]


def paint(scale, tones=TONES):
    """dark at the foot, clear and pale towards the tips; the fire throws green on what stands near it"""
    def colour(tone, V, N):
        c, z = np.tile(A(tones[tone]), (len(V), 1)), np.clip(V[:, 2:] / scale, 0, 1)
        near = np.clip(1 - np.linalg.norm(V - A(0, -.1, .14) * scale, axis=1, keepdims=True) / (.62 * scale), 0, 1) ** 1.5
        if tone == "ice":
            c = c * (1 - z) + A(tones["tip"]) * z
        return np.clip(c * side_tone(N) * (1 - .45 * near) + A(LIGHT) * .45 * near, 0, 255)
    return colour


def crown(scale=1.0, tones=TONES):
    got = {"Ice": [], "Light": []}
    for o, R, q in parts(scale):
        if len(q) == 1:                                     # the band: its length is no whole number of squares
            a, z = (A(p) * CELL * scale for p in q[0][:2])
            V = np.concatenate([np.stack([np.where(np.arange(3) == ax, [z, a][sg], np.where(np.arange(3) == (ax + 1 + sg) % 3, [a, z][u], [a, z][v])) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
                                for ax in range(3) for sg in (0, 1)]) @ R.T + o
            N = np.repeat(unit(np.cross(V[1::4] - V[::4], V[2::4] - V[::4])), 4, 0)
            got["Ice"].append(dict(V=V, F=np.arange(24).reshape(-1, 4), C=paint(scale, tones)("band", V, N), U=np.zeros((24, 2)), smooth=False))
            continue
        for name, lit in (("Ice", False), ("Light", True)):
            b = Block(o, R, CELL * scale * (.5 if lit else 1))
            for a, z, t in q:
                if (t == "light") == lit:
                    a, z = (np.round(A(p) * 2) / 2 if lit else A(p) for p in (a, z))
                    b.box(*(np.stack([a, z], 1) * CELL * scale), 0, t)
            if b.ops:
                got[name].append(b.piece(paint(scale, tones)))
    for p in got["Light"]:
        p["C"][:] = A(tones["light"])
    return got


if __name__ == "__main__":
    for s in (1.0, 60.0):
        got = crown(s)
        for p in (p for q in got.values() for p in q):      # every face looks away from its piece's middle or at least not all of them inwards: the volume is positive
            V = p["V"].reshape(-1, 4, 3)
            assert (np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]) * (V[:, 0] - p["V"].mean(0))).sum() > 0, "a piece is inside out"
        V = np.concatenate([p["V"] for q in got.values() for p in q])
        W = np.concatenate([m + (np.array(np.meshgrid(*[(-.5, .5)] * 3)).reshape(3, -1).T * z) @ R.T for m, z, R, t in boxes(s)])
        print("scale %g: from %s to %s, %d triangles" % (s, V.min(0).round(3), V.max(0).round(3), sum(2 * len(p["F"]) for q in got.values() for p in q)))
        assert np.abs(V.min(0) - W.min(0)).max() < .02 * s and np.abs(V.max(0) - W.max(0)).max() < .02 * s, "crown() and boxes() differ"
