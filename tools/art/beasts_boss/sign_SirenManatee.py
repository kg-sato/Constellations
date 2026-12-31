"""sign_SirenManatee: a conch that stands on a reef, one design for two places: small as the crown of the Siren Manatee, as tall as a tower on the reef in the night sea (its film).
Whorls of blocks, each turned further than the one below it, with horns on their shoulders; a wide lip on one side; its mouth glows like pearl; two prongs of coral on each side hold it.
    crown(scale)  -> {"Shell": [pieces], "Light": [pieces]}     pieces = dict(V, F, C, ...) as everywhere in beasts_voxel; Light is what glows (Neon, colour LIGHT)
    boxes(scale)  -> [(middle, size, R, tone)]                  the same as plain turned boxes; tone = a name in TONES
scale = its height in your units. x = its left, -y = its front, z = up; it stands on z = 0. In Roblox: (-x, z, y).   python tools/art/beasts_boss/sign_SirenManatee.py    prints sizes and triangles"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "beasts_voxel")]
from _voxel import A, side_tone, turn, unit  # noqa: E402
from AuroraWyrm import cuboid  # noqa: E402

CELL = 1 / 40                                               # it is 40 squares high
TONES = dict(shell=(196, 74, 92), band=(112, 26, 58), tip=(255, 214, 190), lip=(255, 226, 206), inner=(236, 138, 140), foot=(84, 20, 48), light=(255, 240, 214))
LIGHT = TONES["light"]
# its whorls from below: (half width, high, turned by, moved aside); the widest one carries the horns
WHORLS = [(3.0, 3, 0, .6), (4.4, 3, 4, .5), (5.8, 3, 8, .4), (7.0, 3.4, 12, .2), (8.0, 4.4, 16, 0), (6.0, 1.4, 30, -.2), (5.2, 4.2, 40, -.4), (3.9, 1.3, 58, -.5), (3.3, 4.0, 68, -.5), (2.3, 1.2, 86, -.4), (1.8, 3.6, 96, -.3), (1.0, 4.4, 112, -.2)]
HORNS = {4: (7, 5.0), 6: (5, 3.6), 8: (4, 2.6)}              # whorl: (how many, how long)
PRONGS = [(8.6, 2.0, 24, 14, ((2.6, 6), (2.0, 6), (1.4, 5), (.8, 3))), (14.4, 4.4, 42, 28, ((2.2, 5), (1.6, 5), (1.0, 4), (.6, 2)))]        # (x, y, leans out, turned out, its blocks) of the coral at its sides
LIP = [(4.6, 1.0, 3.74), (7.0, 3.74, 6.8), (9.6, 6.8, 10.6), (12.0, 10.6, 15.0), (13.6, 15.0, 19.6), (11.6, 19.6, 21.6), (8.6, 21.6, 23.0)]                                # (how far it reaches, from, to): the stair of its wide lip
MOUTH = [(-1.8, 1.6, 1.2, 3.6), (-2.8, 3.0, 3.6, 7.0), (-3.4, 4.6, 7.0, 13.4), (-2.6, 4.0, 13.4, 16.0), (-1.2, 3.0, 16.0, 17.8)]


def parts():
    """[(origin, R, from, to, tone)] in squares"""
    out, z = [], 0
    for i, (w, n, yaw, aside) in enumerate(WHORLS):
        thin = n < 2                                        # a dark seam between two whorls
        R = turn(z=yaw)
        out.append((A(aside, 0, z), R, (-w, -w * .86, -.3 if i else 0), (w, w * .86, n), "band" if thin else "foot" if i == 0 else "shell"))
        if not thin and i > 3:                              # the pale edge at the top of a whorl
            out.append((A(aside, 0, z + n - .9), R, (-w - .35, -w * .86 - .35, 0), (w + .35, w * .86 + .35, .7), "tip"))
        if i in HORNS:                                      # horns on its shoulder
            many, long = HORNS[i]
            for k in range(many):
                a = (360 / many * k + 90) % 360
                if i == 4 and 215 < a < 345:                # its mouth and its lip are there
                    continue
                T, u = turn(z=a) @ turn(y=58), long / 5
                q = A(aside, 0, z + n * .5) + turn(z=a) @ A(w * .86, 0, 0)
                for x, u0, u1, t in ((1.7 * u, -1.0, 2.6 * u, "shell"), (1.15 * u, 2.4 * u, 4.4 * u, "tip"), (.6 * u, 4.2 * u, 5.4 * u, "tip")):
                    out.append((q, T, (-x, -x, u0), (x, x, u1), t))
        z += n
    # its mouth: a stair of light in a pale rim; the lip: a wide stepped sheet on its left, rose inside
    T = turn(z=6)
    for w0, w1, a, b in MOUTH:
        out.append((A(.07, -7.0, .11), T, (w0, -.9, a), (w1, .5, b), "light"))
        out.append((A(0, -6.6, 0), T, (w0 - 1.3, -.9, a - (.9 if a < 2 else 0)), (w1 + 1.0, 1.6, b + (.9 if b > 17 else 0)), "lip"))
    T = turn(z=16)
    for x, a, b in LIP:
        out.append((A(1.6, -6.2, 0), T, (2.0, -.9, a), (x, .9, b), "lip"))
        out.append((A(1.6, -6.2, 0), T, (1.6, -1.5, a + .12), (2.0 + (x - 2.0) * .66, 1.8, b - .12), "inner"))
    for x, y, lean, yaw, rows in PRONGS:
        for s in (1, -1):
            o, R = A(s * x, y, 0), turn(z=s * yaw) @ turn(y=s * lean)
            for i, (w, n) in enumerate(rows):
                out.append((o, R, (-w, -w * .8, -1.6 if i == 0 else -.4), (w, w * .8, n), ("band", "shell", "shell", "tip")[i]))
                o, R = o + R @ A(0, 0, n), R @ turn(y=-s * lean * .34)
    a, b = PRONGS[0], PRONGS[1]                             # a low band of coral joins them
    for s in (1, -1):
        p, q = A(s * 2.0, 0, 0), A(s * (b[0] + .6), b[1], 0)
        d = q - p
        out.append(((p + q) / 2, turn(z=np.degrees(np.arctan2(d[1], d[0]))), (-np.linalg.norm(d) / 2, -2.2, -1.4), (np.linalg.norm(d) / 2, 2.2, 1.7), "foot"))
    return out


HIGH = sum(q[1] for q in WHORLS)


def boxes(scale=1.0):
    k = scale / HIGH
    return [(A(o) * k + R @ ((A(a) + A(b)) / 2 * k), (A(b) - A(a)) * k, R, t) for o, R, a, b, t in parts()]


def crown(scale=1.0, tones=TONES):
    """pale towards the tip, dark at the foot; the mouth throws its light on what stands near it"""
    k, got = scale / HIGH, {"Shell": [], "Light": []}
    for o, R, a, b, t in parts():
        p = cuboid(A(o) * k, R, A(a) * k, A(b) * k)
        N = np.repeat(unit(np.cross(p["V"][1::4] - p["V"][::4], p["V"][2::4] - p["V"][::4])), 4, 0)
        c, z = np.tile(A(tones[t]), (len(p["V"]), 1)), np.clip(p["V"][:, 2:] / scale, 0, 1)
        if t == "light":
            p["C"] = c
            got["Light"].append(p)
            continue
        if t == "shell":
            c = c * (1 - .55 * z) + A(tones["tip"]) * .55 * z
        near = np.clip(1 - np.linalg.norm(p["V"] - A(0, -.24, .2) * scale, axis=1, keepdims=True) / (.42 * scale), 0, 1) ** 1.5
        p["C"] = np.clip(c * side_tone(N) * (1 - .4 * near) + A(LIGHT) * .4 * near, 0, 255)
        got["Shell"].append(p)
    return got


if __name__ == "__main__":
    for s in (1.0, 60.0):
        got = crown(s)
        V = np.concatenate([p["V"] for q in got.values() for p in q])
        W = np.concatenate([m + (np.array(np.meshgrid(*[(-.5, .5)] * 3)).reshape(3, -1).T * z) @ R.T for m, z, R, t in boxes(s)])
        print("scale %g: from %s to %s, %d triangles" % (s, V.min(0).round(3), V.max(0).round(3), sum(2 * len(p["F"]) for q in got.values() for p in q)))
        assert np.abs(V.min(0) - W.min(0)).max() < .001 * s and np.abs(V.max(0) - W.max(0)).max() < .001 * s, "crown() and boxes() differ"
