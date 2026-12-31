"""sign_FrozenHydra: three crowns on one frozen pillar with a broken chain between them (its film), and each crown by itself for its head (FrozenHydra.py):
KING = a wall of towers for the head in the middle, ROAR = two horns and a spike for the one that roars, WATCH = half a wheel of slabs for the one that watches.
    crown(scale)        -> {"Ice": [pieces], "Light": [pieces]}     the whole sign; pieces = dict(V, F, C, ...) as everywhere in beasts_voxel; Light is what glows (Neon, colour LIGHT)
    one(kind, scale)    -> the same for one crown, 20 units wide at scale 20, it stands on z = 0
    boxes(scale)        -> [(middle, size, R, tone)]                the whole sign as plain turned boxes; tone = a name in TONES
scale of the whole = its height in your units. x = its left, -y = its front, z = up. In Roblox: (-x, z, y).   python tools/art/beasts_boss/sign_FrozenHydra.py    prints sizes and triangles"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "beasts_voxel")]
from _voxel import A, side_tone, turn, unit  # noqa: E402
from AuroraWyrm import cuboid  # noqa: E402

TONES = dict(ice=(176, 212, 238), pale=(222, 240, 252), snow=(250, 253, 255), deep=(16, 36, 98), light=(176, 246, 255))
LIGHT = TONES["light"]
HIGH, WIDE = 62.0, 20.0                                     # how high the whole sign is and how wide a crown is, in the units below


def king():
    """towers side by side like the wall of a glacier, uneven, flat on top"""
    q = [(A(0, 0, 0), np.eye(3), (-4.6, -1.9, -2.2), (4.6, 2.2, 1.5), "deep")]
    for x, high, wide, front in ((0, 19.0, 2.1, -.9), (3.7, 12.4, 1.75, 0), (7.0, 15.0, 1.75, .9), (9.9, 8.4, 1.5, 2.0)):
        for s in (1, -1) if x else (1,):
            o, R = A(s * x, front, 0), turn(z=s * x * 2.2) @ turn(y=s * x * 1.1)
            q += [(o, R, (-wide, -1.8, -1.6), (wide, 1.8, high * .52), "ice"), (o, R, (-wide - .3, -2.1, -2.4), (wide + .3, 2.1, 2.2), "deep"), (o, R, (-wide * .86, -1.5, high * .5), (wide * .86, 1.5, high * .86), "pale"),
                  (o, R, (-wide * .56, -1.1, high * .84), (wide * .56, 1.1, high), "snow"), (o, R, (-.95, -2.0, 2.6), (.95, -1.2, high * .62 + .6), "deep"), (o, R, (-.5, -2.4, 2.8), (.5, -1.4, high * .62), "light")]
    return q


def roar():
    """two horns that swing out and up, a spike between them"""
    q = [(A(0, 0, 0), np.eye(3), (-5.2, -2.0, -2.2), (5.2, 2.2, 1.6), "deep")]
    for w, a, b, t in ((2.4, 0, 4.6, "ice"), (1.7, 4.4, 8.0, "pale"), (.95, 7.8, 10.6, "snow")):
        q.append((A(0, -.4, 0), turn(x=6), (-w, -w * .8, a), (w, w * .8, b), t))
    q += [(A(0, -.4, 0), turn(x=6), (-1.0, -2.1, 1.5), (1.0, -1.2, 6.5), "deep"), (A(0, -.4, 0), turn(x=6), (-.5, -2.4, 1.8), (.5, -1.4, 6.0), "light")]
    for s in (1, -1):
        o, R = A(s * 4.0, 0, .2), turn(z=s * 14) @ turn(y=s * 74)
        for i, (w, n) in enumerate(((2.5, 4.4), (2.3, 4.2), (2.0, 4.2), (1.6, 4.2), (1.15, 3.8), (.65, 3.2))):
            q.append((o, R, (-w, -w, -.5), (w, w, n), ("deep", "ice", "ice", "pale", "pale", "snow")[i]))
            if 0 < i < 5:                                   # a vein of light on its front
                q += [(o, R, (-.85, -w - .14, .2), (.85, -.2, n - .2), "deep"), (o, R, (-.45, -w - .4, .4), (.45, -.4, n - .4), "light")]
            o, R = o + R @ A(0, 0, n), R @ turn(y=-s * 21)
    return q


def watch():
    """slabs that stand round like half a wheel"""
    q = [(A(0, 0, 0), np.eye(3), (-5.4, -1.6, -2.2), (5.4, 2.4, 2.4), "deep")]
    for g in (0, 28, 56, 84):
        for s in (1, -1) if g else (1,):
            R, k = turn(y=s * g), 1.06 if g in (0, 56) else .86
            o = A(0, (.7 if g in (0, 56) else 0) + .004 * g + .07 * s, 1.2)                                    # no two in one plane
            q += [(o, R, (-2.0, -.8, 0), (2.0, .8, 7.4 * k), "ice"), (o, R, (-1.5, -.55, 7.2 * k), (1.5, .55, 9.8 * k), "pale"), (o, R, (-.85, -.35, 9.6 * k), (.85, .35, 11.4 * k), "snow"),
                  (o, R, (-.85, -.98, 2.8), (.85, -.2, 8.0 * k + .5), "deep"), (o, R, (-.45, -1.25, 3.0), (.45, -.4, 8.0 * k), "light")]
    q.append((A(0, 0, 0), np.eye(3), (-3.4, -2.0, -.6), (3.4, 1.14, 3.55), "pale"))
    return q


KINDS = dict(KING=king, ROAR=roar, WATCH=watch)
SEATS = (("KING", (0, 0, 42.6), 0, 1.0), ("ROAR", (17.6, -2.6, 25.4), 5, .92), ("WATCH", (-16.6, -3.0, 13.4), -5, .98))       # where each crown stands on the pillar: place, tilt, size


def link(o, R, long=2.6, wide=1.7, d=.55):
    """one link of a chain, four bars; its length runs along z"""
    return [(o, R, (s * wide - d, -d, -long), (s * wide + d, d, long), "deep") for s in (1, -1)] + [(o, R, (-wide - d * 1.1, -d * .9, s * long - d), (wide + d * 1.1, d * .9, s * long + d), "deep") for s in (1, -1)]


def pillar():
    q, z = [], 0
    for w, n, yaw, t in ((9.4, 4.4, 8, "deep"), (7.4, 8.0, -14, "ice"), (5.4, 9.4, 12, "ice"), (4.6, 8.4, -8, "pale"), (4.0, 8.8, 18, "pale")):
        R = turn(z=yaw)
        q += [(A(0, 0, z), R, (-w, -w * .9, -.6 if z else 0), (w, w * .9, n), t), (A(0, 0, z), R, (-w - .5, -w * .9 - .5, n - 1.5), (w + .5, w * .9 + .5, n - .5), "snow")]
        z += n
    for (x, y, h), wide in (((17.0, -2.6, 23.0), 6.0), ((-16.0, -3.0, 11.0), 6.4), ((0, 0, 40.4), 5.6)):        # the ledges, icicles under them
        s = np.sign(x)
        q += [(A(x, y, h), turn(z=s * 6), (-wide, -4.0, -2.0), (wide, 4.0, 1.0), "pale"), (A(x, y, h), turn(z=s * 6), (-wide - .4, -4.4, -.4), (wide + .4, 4.4, .6), "snow")]
        if x:
            q += [(A(x * .52, y * .6, h), np.eye(3), (-7.0, -2.8, -3.8), (7.0, 2.8, -.6), "ice")]
            for i, (a, n) in enumerate(((-3.8, 5.0), (-.6, 7.4), (2.8, 4.2))):
                q += [(A(x + a, y - 1.6 + i, h - 1.8), np.eye(3), (-1.0, -1.0, -n * .6), (1.0, 1.0, 0), "ice"), (A(x + a, y - 1.6 + i, h - 1.8), np.eye(3), (-.5, -.5, -n), (.5, .5, -n * .55), "snow")]
    for a, z, many in (((5.4, -4.4, 39.4), (12.6, -5.6, 32.0), 2), ((10.4, -7.0, 21.4), (2.6, -7.4, 15.6), 2), ((-11.0, -7.4, 10.0), (-4.6, -7.6, 6.2), 1)):              # what is left of the chain hangs from the ledges, frozen
        a, z = A(a), A(z)
        w = unit(z - a)
        x = unit(np.cross(w, (0, 1, 0)))
        R = np.stack([x, np.cross(w, x), w], 1)
        for i in range(many):
            q += link(a + w * (2.6 + 4.6 * i), R @ turn(z=90 * (i % 2) + 20))
    return q


def parts():
    out = pillar()
    for kind, o, tilt, k in SEATS:
        T = turn(y=tilt)
        out += [(A(o) + T @ A(p) * k, T @ R, A(a) * k, A(b) * k, t) for p, R, a, b, t in KINDS[kind]()]
    return out


def boxes(scale=1.0):
    k = scale / HIGH
    return [(A(o) * k + R @ ((A(a) + A(b)) / 2 * k), (A(b) - A(a)) * k, R, t) for o, R, a, b, t in parts()]


def paint(rows, k, high, tones=TONES):
    got = {"Ice": [], "Light": []}
    for o, R, a, b, t in rows:
        p = cuboid(A(o) * k, R, A(a) * k, A(b) * k)
        N = np.repeat(unit(np.cross(p["V"][1::4] - p["V"][::4], p["V"][2::4] - p["V"][::4])), 4, 0)
        c = np.tile(A(tones[t]), (len(p["V"]), 1))
        if t != "light":                                    # each block is darker at its foot
            z = np.clip(((p["V"] - A(o) * k) @ R[:, 2] / k - a[2]) / (b[2] - a[2]), 0, 1)[:, None]
            c = np.clip(c * (.74 + .32 * z) * side_tone(N), 0, 255)
        p["C"] = c
        got["Light" if t == "light" else "Ice"].append(p)
    return got


def one(kind, scale=20.0, tones=TONES):
    return paint(KINDS[kind](), scale / WIDE, 1, tones)


def crown(scale=1.0, tones=TONES):
    return paint(parts(), scale / HIGH, 1, tones)


if __name__ == "__main__":
    for s in (1.0, 60.0):
        got = crown(s)
        V = np.concatenate([p["V"] for q in got.values() for p in q])
        W = np.concatenate([m + (np.array(np.meshgrid(*[(-.5, .5)] * 3)).reshape(3, -1).T * z) @ R.T for m, z, R, t in boxes(s)])
        print("scale %g: from %s to %s, %d triangles" % (s, V.min(0).round(3), V.max(0).round(3), sum(2 * len(p["F"]) for q in got.values() for p in q)))
        assert np.abs(V.min(0) - W.min(0)).max() < .001 * s and np.abs(V.max(0) - W.max(0)).max() < .001 * s, "crown() and boxes() differ"
    for n in KINDS:
        V = np.concatenate([p["V"] for q in one(n).values() for p in q])
        print(n, V.min(0).round(1), V.max(0).round(1), sum(2 * len(p["F"]) for q in one(n).values() for p in q), "triangles")
