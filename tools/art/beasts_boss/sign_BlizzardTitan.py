"""sign_BlizzardTitan: a fist of ice as large as a house, violet light between its fingers. The same fingers grow on the titan's hands, and four of them, half open round a piece of that light, are its crown.
    crown(scale)            -> {"Ice": [pieces], "Light": [pieces]}      the shut fist on a stump of its forearm, for the film; scale = its height in your units; it stands on z = 0
    fist(scale, close=1)    -> the same by joints, {name: (pieces, light, hinge, parent)}, so that the film can open it: close = 1 shut, 0 open
pieces = dict(V, F, C, ...) as everywhere in beasts_voxel (corners, faces with four corners, colours 0..255); Light glows (Neon, colour LIGHT). x = its left, -y = its front (the side of the palm), z = up; in Roblox (-x, z, y).
    python tools/art/beasts_boss/sign_BlizzardTitan.py      prints sizes and triangles"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _mass import A, Statue  # noqa: E402
from _voxel import turn  # noqa: E402

LIGHT = (176, 108, 255)
TONES = dict(deep=(16, 16, 58), joint=(34, 26, 92), ice=(60, 110, 200), rim=(196, 214, 255), low=(54, 36, 128), high=(134, 108, 230), tip=(206, 200, 255), snow=(238, 244, 252), vein=(120, 80, 220))
FINGERS = ((-4.35, 7.0, .92, -7), (-1.45, 7.8, 1.0, -2), (1.45, 7.6, 1.0, 2), (4.35, 6.6, .88, 7))    # across the hand: place, height of the knuckle, length, how far it spreads
JOINTS = ((4.0, 1.44, 1.5), (3.2, 1.36, 1.4), (4.4, 1.24, 1.28))                                      # its three pieces: length, half width, half depth
OPEN, SHUT = (8, 20, 24), (82, 92, 62)                      # how far each joint is bent
H = .4


def finger(w, part, o, R, bend, k=1.0, long=1.0, h=H, tones=("low", "high"), names=None):
    """three pieces, each dark at its root and pale at its end, the last one ends in steps; between them a dark joint. bend = degrees of the three joints; it bends towards the frame's z"""
    joints, o = [], A(o)
    for i, ((L, x, z), b) in enumerate(zip(JOINTS, bend)):
        R, L, x, z = R @ turn(x=b), L * k * long, x * k, z * k
        p = (names or [part] * 3)[i]
        joints.append(o)
        w.block(p, o, R, h).box((h - x, x - h), (-1.0 * k, L * (.7 if i < 2 else .36)), (h - z, z - h), 0, "joint")
        q = w.block(p, o, R, h)
        q.tint = w.shade(o, R[:, 1], 0, L, *tones)
        g = .5 * k
        if i < 2:
            q.box((-x, x), (g, L), (-z, z), h * 1.1, "ice")
        else:                                               # a claw: it narrows in steps and keeps to the back of the finger
            for e, y0, y1 in ((0, g, L * .42), (.24, L * .4, L * .62), (.48, L * .6, L * .82), (.70, L * .8, L * 1.02)):
                q.box((e * x - x, x - e * x), (y0, y1), (e * z * .5 - z, z - e * z * 1.4), 0, "ice")
            q.paint((-99, 99), (L * .42, 99), (-99, 99), "tip")
        o = o + R @ A(0, L - .1 * k, 0)
    return joints


def hand(w, part, glow, o, R, bend, k=1.0, side=1, thumb=(-52, 14, 18), h=H, names=None, lit=True, spread=1.0, tones=("low", "high")):
    """palm, four fingers, a thumb on the inner side. o = the wrist, R = (across, along, out of the palm), side = 1: its thumb is at -x"""
    b = w.block(part, o, R, h)
    b.tint = w.shade(o, R[:, 1], 0, 8.5 * k, *tones, aura=LIGHT)
    b.slab([(-1.6 * k, 4.2 * k, -2.0 * k, 2.0 * k), (2.4 * k, 5.6 * k, -2.2 * k, 2.0 * k), (6.0 * k, 6.0 * k, -2.2 * k, 2.0 * k)], .9 * k, "ice")
    joints = {"palm": o}
    for i, (x, y, long, lean) in enumerate(FINGERS):
        x *= side * k
        b.box((x - 1.3 * k, x + 1.3 * k), (4.5 * k, (y - .2) * k), (-1.8 * k, 1.8 * k), .4, "ice")
        b.box((x - 1.0 * k, x + 1.0 * k), (4.4 * k, (y - .6) * k), (-3.0 * k, -1.6 * k), 0, "ice")          # its knuckle
        joints["finger%d" % i] = finger(w, part, A(o) + R @ A(x, y * k, 0), R @ turn(z=-side * lean * spread), bend, k, long, h, tones, names and names[i])
    if lit:                                                 # a broad crack across the palm, one branch towards the thumb
        w.crack(b, glow, LIGHT, [(-side * 3.0 * k, .8 * k, .6 * k), (-side * 1.0 * k, 2.6 * k, 1.1 * k), (side * .8 * k, 3.2 * k, 1.1 * k), (side * 3.6 * k, 5.2 * k, .5 * k)], 2.0 * k)
    T = R @ turn(z=side * -thumb[0]) @ turn(y=side * 30)
    joints["thumb"] = finger(w, part, A(o) + R @ A(-side * 4.4 * k, 2.2 * k, .4 * k), T, (thumb[1], thumb[2], 12), k * 1.08, .86, h, tones, names and names[4])
    return joints


def grip(w, part, glow, o, R, k, bend, h=H, tones=("low", "high"), fire=True):
    """the crown: four fingers side by side in a bow, half open round a piece of light"""
    for x, y, z, long, lean, inward, wide in ((-7.2, .2, -1.4, .80, -30, 46, 1.20), (-2.9, 0, -.4, .94, -11, 14, 1.36), (2.9, 0, -.4, .94, 11, -14, 1.36), (7.2, .2, -1.4, .80, 30, -46, 1.20)):
        T, q = R @ turn(z=-lean) @ turn(y=inward), A(o) + R @ A(x * k, y * k, z * k)
        finger(w, part, q, T, bend, k * wide, long, h, tones)
        w.block(part, q, T, h).box((-1.75 * k * wide, 1.75 * k * wide), (-1.6 * k, .9 * k), (-1.8 * k * wide, 1.8 * k * wide), .4, "deep")
    if fire:
        q, y = w.light(glow, LIGHT, A(o) + R @ A(0, .3 * k, 2.6 * k), R, h), 0
        for x, n in ((1.2, .8), (2.0, .8), (2.8, 2.4), (2.0, 1.6), (1.2, 1.6), (.4, 1.6)):
            q.box((-x * k, x * k), (y * k, (y + n) * k), (-.8 * k, .8 * k))
            y += n


def fist(scale=1.0, close=1.0):
    w, names = Statue(TONES, H), [["%s%d" % (n, i) for i in range(3)] for n in ("Index", "Middle", "Ring", "Little", "Thumb")]
    bend = [a + (b - a) * close for a, b in zip(OPEN, SHUT)]
    R = np.stack([A(1, 0, 0), A(0, 0, 1), A(0, -1, 0)], 1)
    o = A(0, 0, 9.0)
    w.limb("Stump", (0, 0, -1), o + (0, 0, .4), (1, 0, 0), [(0, 6.6, 5.4), (10, 5.4, 3.8)], (0, 4.6, 9.6), "low", "high")
    at = hand(w, "Palm", "PalmGlow", o, R, bend, 1.0, 1, (-52 + 40 * close, 14 + 50 * close, 18 + 46 * close), names=names)
    fire = w.light("GripGlow", LIGHT, o + (0, -2.6, 5.4), R)                                                    # it burns inside: one sees it between the fingers
    fire.box((-2.4, 2.4), (-2.4, -1.6), (-.4, 1.0)).box((-4.4, 4.4), (-1.6, 1.2), (-.4, 1.0)).box((-3.2, 3.2), (1.2, 2.4), (-.4, 1.0)).box((-1.6, 1.6), (2.4, 3.6), (-.4, 1.0))
    got = w.meshes()
    V = np.concatenate([p["V"] for q in got.values() for p in q])
    lo, k = V[:, 2].min(), scale / np.ptp(V[:, 2])
    fit = lambda v: (A(v) - (0, 0, lo)) * k                                                                 # noqa: E731
    for q in got.values():
        for p in q:
            p["V"] = fit(p["V"])
    hinge = {"Stump": A(0, 0, 0), "Palm": fit(o), "PalmGlow": fit(o), "GripGlow": fit(o)}
    parent = {"Stump": None, "Palm": "Stump", "PalmGlow": "Palm", "GripGlow": "Palm"}
    for n, key in zip(names, ("finger0", "finger1", "finger2", "finger3", "thumb")):
        for i, p in enumerate(n):
            hinge[p], parent[p] = fit(at[key][i]), n[i - 1] if i else "Palm"
    return {n: (q, n.endswith("Glow"), hinge[n], parent[n]) for n, q in got.items()}


def crown(scale=1.0):
    out = {"Ice": [], "Light": []}
    for pieces, light, _, _ in fist(scale).values():
        out["Light" if light else "Ice"] += pieces
    return out


if __name__ == "__main__":
    for close in (1.0, 0.0):
        q = [p for v in fist(60.0, close).values() for p in v[0]]
        V = np.concatenate([p["V"] for p in q])
        assert abs(np.ptp(V[:, 2]) - 60) < 1e-6 and abs(V[:, 2].min()) < 1e-6
        print("close %g: from %s to %s, %d triangles" % (close, V.min(0).round(2), V.max(0).round(2), sum(2 * len(p["F"]) for p in q)))
