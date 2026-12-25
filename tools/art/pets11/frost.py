"""The pets of Frostfall (docs/FROSTFALL.md, owner, 2026-12-24), bought with Snowflakes and never rolled: FrostMammoth, SnowLeopard.

Its light is the clouds' light of bundle.py, but its wool hangs in thick locks, and each lock carries its own light (lock): white where it
bulges, pale blue at its tip and its rims, deep blue where it comes out from under the row above."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle import *          # noqa: F401,F403,E402
from bundle import STEPS, TONES, shades, cloud_light, quiet_top, quill          # noqa: E402
from walkers import legs          # noqa: E402
from winged import side_name, finger, plate, chain          # noqa: E402

EYE_ROUND = [".####.",
             "#WW###",
             "#WW###",
             "######",
             "###wW#",
             ".#ww#.",
             "..##.."]


def lit(v, lo, hi, fn, light, key):
    """add the solid fn in the five tones of `key`: light(X, Y, Z) is 1 where it is brightest, 0 in the deepest shade"""
    for i, nm in enumerate(TONES):
        v.add(s_fn(lo, hi, lambda X, Y, Z, i=i: fn(X, Y, Z) & (sum((light(X, Y, Z) < s).astype(np.int8) for s in STEPS) == i)), key + nm)


def relight(v, key, light):
    """give the cubes of `key` that are already there the tones of light(X, Y, Z)"""
    x, y, z = np.meshgrid(*((np.arange(k) + 0.5) * v.s + v._lo(i) for i, k in enumerate(v.n)), indexing="ij", sparse=True)
    tone = np.broadcast_to(sum((light(x, y, z) < s).astype(np.int8) for s in STEPS), v.g.shape)
    m = v.g == v._k(key)
    for i, nm in enumerate(TONES):
        if nm:
            v.g[m & (tone == i)] = v._k(key + nm)


def s_any(X, Y, Z, pts, rads):
    """inside the string of balls through pts, thinning from one radius to the next"""
    m = False
    for a, b, ra, rb in zip(pts, pts[1:], rads, rads[1:]):
        lo, hi, fn = s_cap(a, b, ra, rb)
        m = m | fn(X, Y, Z)
    return m


def lock(v, side, a, top, length, half, n0, n1, root=1.0, curl=0.0, dome=0.0, tip=0.34, key="P"):
    """one thick lock of wool that hangs from the height `top`. side = where it looks: "x" the pet's left, "f" front, "b" back; a = its
    middle across; n0 .. n1 = the plane it lies between, counted from the pet's middle outwards. Its rims lie a cube lower than its
    middle, so two locks side by side show a groove, and it narrows to a blunt tip that leans by `curl`. root = the light at its root
    (0 = in the shade of the row above); dome = how far its head bends in, to lie on a round skull or back"""
    q = v.s
    r = half + abs(curl) + q

    def at(X, Y, Z):
        across, out = {"x": (Y, X), "f": (X, -Y), "b": (X, Y)}[side]
        s = (top - Z) / length
        return s, np.abs((across - a - curl * s * s) / (half * (1 - (1 - tip) * np.clip(s, 0, 1) ** 2.4))), out

    def fn(X, Y, Z):
        s, u, out = at(X, Y, Z)
        return (s >= 0) & (s <= 1) & (u <= 1) & (out >= n0) & (out <= n1 - q * ((u > 0.6) | (s > 0.9)) - dome * np.clip(1 - s / 0.4, 0, 1) ** 2)

    def light(X, Y, Z):
        s, u, _ = at(X, Y, Z)
        return np.minimum(root + 2.2 * s, 1) * (1 - 0.42 * np.clip(s, 0, 1) ** 2) - 0.2 * (u > 0.6)
    z0, z1 = top - length, top
    box = {"x": ((n0 - q, a - r, z0), (n1 + q, a + r, z1)), "f": ((a - r, -n1 - q, z0), (a + r, -n0 + q, z1)),
           "b": ((a - r, n0 - q, z0), (a + r, n1 + q, z1))}[side]
    lit(v, *box, fn, light, key)


@species
def FrostMammoth():
    """A baby woolly mammoth: a high domed head with a tuft of hair in a small gold laurel and a fringe over round dark eyes, a cream
    face, a short trunk of three pieces that curls (Trunk, Trunk2, Trunk3), two curved tusks of clear ice (Tusks), a coat of thick locks
    over four short legs, a stubby tail, and small wings from white into ice blue."""
    p = chunk_pet("FrostMammoth", 0.064, 1.0, eye=(22, 24, 46), w=(92, 128, 226), blush=(255, 164, 170), nostril=(156, 98, 84),
                  inner=(255, 190, 184), nail=(255, 252, 244), foot=(252, 228, 202), lid=(255, 236, 208),
                  F=[(150, 172, 226), (192, 210, 246), (238, 246, 255), (255, 255, 255)], seam=[(134, 164, 226), (152, 182, 238), (176, 204, 250), (206, 226, 255)],
                  pale=[(120, 164, 232), (158, 196, 248), (196, 226, 255), (228, 244, 255)], paleseam=[(96, 146, 226), (116, 166, 240), (140, 188, 250), (178, 214, 255)],
                  ice=[(54, 116, 216), (80, 150, 238), (120, 192, 255), (178, 226, 255)], iceseam=[(44, 98, 200), (60, 122, 222), (84, 150, 244), (130, 190, 255)],
                  G=[(150, 92, 20), (206, 138, 32), (255, 200, 66), (255, 236, 146)], G2=[(176, 112, 28), (232, 168, 52), (255, 220, 108), (255, 244, 180)])
    shades(p, "P", (255, 255, 255), (190, 213, 252), (86, 127, 217))                             # wool
    shades(p, "S", (255, 249, 234), (255, 238, 214), (232, 190, 162))                            # the face
    shades(p, "N", (255, 242, 220), (252, 224, 196), (234, 188, 160))                            # the trunk
    shades(p, "I", (252, 255, 255), (160, 224, 255), (78, 154, 244))                             # clear ice
    q = p.pitch

    # the body: a short barrel that slopes from the shoulder hump to the rump, on short thick legs that stand in the shade of the coat
    v = torso(p, (0, 0.24, 0.92), (0.56, 0.58, 0.44), rnd=0.24, fat=0)
    v.ell((0, 0.02, 1.26), (0.5, 0.46, 0.32), "P")
    cloud_light(v, ("P",), 0.5, 1.4, 0)
    legs(p, x=0.38, yf=-0.14, yh=0.62, top=0.5, r=0.24, foot="foot", foot_h=0.14, toes=False)
    for leg in list(p.__dict__["_sculpts"].values())[1:]:
        cloud_light(leg, ("P",), 0.56, 0.0, 1)
        if leg.part.name.startswith("Shin"):
            quiet_top(p, leg)
            s, fx = (1 if leg.part.name[-1] == "L" else -1), 0.38
            leg.stamp(["n.n.n", "n.n.n"], s * fx, 0.064, pal={"n": "nail"})

    # the coat: a long row of locks, a shorter one over it
    for s in p.sides():
        for a, L in ((-0.22, 0.56), (0.08, 0.62), (0.38, 0.58), (0.67, 0.6)):
            lock(v, "x", a, 0.96, L, 0.18, 0.5, 0.7, root=0, curl=0.03)
        for a, L in ((-0.07, 0.6), (0.23, 0.64), (0.53, 0.6)):
            lock(v, "x", a, 1.38, L, 0.18, 0.4, 0.77, dome=0.22, curl=0.03)
        lock(v, "x", 0.76, 1.32, 0.5, 0.13, 0.4, 0.74, dome=0.2)
        lock(v, "b", 0.31, 0.96, 0.62, 0.18, 0.7, 0.92, root=0)
        lock(v, "b", 0.16, 1.34, 0.58, 0.18, 0.6, 0.98, dome=0.2)
        lock(v, "b", 0.46, 1.32, 0.52, 0.15, 0.6, 0.94, dome=0.2)
        lock(v, "f", 0.15, 1.1, 0.66, 0.18, 0.2, 0.52, root=0)                                    # its bib, between the front legs
    lock(v, "b", 0, 0.96, 0.66, 0.18, 0.7, 0.92, root=0)

    # the head: a high dome
    h = head(p, (0, -0.6, 1.46), (0.58, 0.48, 0.5), rnd=0.26, cheeks=1, pivot=(0, -0.3, 1.16))
    h.ell((0, -0.56, 1.86), (0.6, 0.54, 0.62), "P")
    cloud_light(h, ("P",), 1.0, 1.9, 0)
    h.box((0, -1.02, 1.36), (0.54, 0.14, 0.42), "S", rnd=0.12)                                   # the face
    h.box((0, -1.06, 1.02), (0.26, 0.12, 0.1), "S", rnd=0.05)                                    # the chin under the trunk
    relight(h, "S", lambda X, Y, Z: 1 - 0.5 * np.clip((Z - 1.62) / 0.14, 0, 1) - 0.7 * np.clip((1.24 - Z) / 0.3, 0, 1))
    face(p, 0.34, 1.46, EYE_ROUND, blush=None)
    for s in p.sides():
        h.stamp(["bbb", "bbb"], s * 0.46, 1.23, pal={"b": "blush"})

    # its hair: long locks at the sides and the back, the crown over them, a fringe that leaves the eyes free
    for s in p.sides():
        for a, L in ((-0.27, 0.86), (-0.56, 0.94), (-0.86, 0.88)):
            lock(h, "x", a, 1.9, L, 0.18, 0.45, 0.7, root=0, curl=0.02)
        lock(h, "b", 0.16, 1.9, 0.8, 0.18, -0.4, 0.0, root=0)
        lock(h, "b", 0.44, 1.9, 0.76, 0.16, -0.4, -0.04, root=0)
        for a, L in ((-0.36, 0.62), (-0.64, 0.6), (-0.9, 0.56)):
            lock(h, "x", a, 2.26, L, 0.165, 0.2, 0.76, dome=0.3, curl=0.02)
        lock(h, "b", 0.3, 2.24, 0.6, 0.2, -0.6, 0.06, dome=0.3)
        lock(h, "f", 0.46, 2.22, 0.52, 0.17, 0.6, 1.24, dome=0.3, curl=0.04)
        lock(h, "f", 0.2, 2.28, 0.48, 0.15, 0.6, 1.26, dome=0.28, curl=0.03)
    lock(h, "b", 0, 2.28, 0.62, 0.16, -0.6, 0.08, dome=0.3)
    lock(h, "f", 0, 2.3, 0.58, 0.13, 0.6, 1.29, dome=0.28)

    # the tuft, whipped forward, in a small laurel
    for pts, rad in (([(0, -0.56, 2.48), (0, -0.6, 2.68), (0.03, -0.74, 2.8), (0.05, -0.92, 2.78), (0.05, -1.02, 2.68)], (0.24, 0.2, 0.16, 0.11, 0.06)),
                     ([(0.1, -0.54, 2.46), (0.26, -0.5, 2.64), (0.4, -0.52, 2.66)], (0.16, 0.12, 0.06)),
                     ([(-0.1, -0.54, 2.46), (-0.24, -0.52, 2.68), (-0.38, -0.56, 2.72)], (0.16, 0.12, 0.06))):
        end = pts[-1]
        lit(h, (-0.6, -1.2, 2.2), (0.6, -0.2, 3.1), lambda X, Y, Z: s_any(X, Y, Z, pts, rad),
            lambda X, Y, Z: 0.35 + (Z - 2.46) / 0.24 - 0.6 * ((X - end[0]) ** 2 + (Y - end[1]) ** 2 + (Z - end[2]) ** 2 < 0.018), "P")
    leaf = [(-0.16, 0.0), (-0.07, -0.065), (0.04, -0.07), (0.12, -0.02), (0.12, 0.02), (0.04, 0.07), (-0.07, 0.065)]
    H = p.parts["Head"]
    for k in range(9):
        a = 40 * k + 10
        x, y = 0.3 * math.cos(math.radians(a)), 0.3 * math.sin(math.radians(a))
        H.prism(leaf, 0.07, (x, -0.57 + y, 2.47), (24, -18, a), "G" if k % 2 else "G2", axis="x", taper=0.7, uvflat=True)

    # ears, small
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.64, -0.6, 1.72)))
        e.ell((0.92, -0.6, 1.58), (0.26, 0.1, 0.27), "P")
        cloud_light(e, ("P",), 1.2, 1.8, 0)
        e.paint(s_ell((0.94, -0.72, 1.57), (0.13, 0.08, 0.16)), "inner")

    # tusks of clear ice: they come out beside the trunk, sweep out and down and curl up
    T = sculpt(p, p.part("Tusks", parent="Head", kind="face"), studs="")
    for s in p.sides():
        chain(T, [(0.36, -1.04, 1.08), (0.55, -1.2, 0.88), (0.72, -1.4, 0.85), (0.78, -1.56, 1.02), (0.72, -1.62, 1.3)], [0.125, 0.12, 0.105, 0.085, 0.055], "I")
    cloud_light(T, ("I",), 0.66, 1.26, 0)

    # the trunk: three pieces, each a little thinner than the one it hangs in, the last one turned up
    at = [(0, -1.1, 1.28), (0, -1.28, 1.0), (0, -1.35, 0.78), (0, -1.47, 0.62), (0, -1.64, 0.62), (0, -1.76, 0.78)]
    up = "Head"
    for name, i, j, rad in (("Trunk", 0, 2, (0.225, 0.2)), ("Trunk2", 1, 3, (0.17, 0.165)), ("Trunk3", 2, 6, (0.14, 0.135, 0.14, 0.165))):
        t = sculpt(p, p.part(name, parent=up, motion="trunk", pivot=at[i]), studs="")
        chain(t, at[i:j], rad, "N")
        relight(t, "N", lambda X, Y, Z: 0.9 - 0.45 * (np.floor(((Z if name != "Trunk3" else Y) + 9) / q) % 4 == 0) - 0.4 * (np.abs(X) > 0.13))
        if name == "Trunk3":
            t.stamp(["n.n"], 0, 0.84, pal={"n": "nostril"})
        up = name
        p.__dict__["_sculpts"].pop(name)._mesh(None)                                              # closed all round: it turns

    # the tail
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.92, 1.16)), studs="")
    t.cap((0, 0.92, 1.14), (0, 1.06, 0.96), 0.08, 0.07, "P")
    t.box((0, 1.1, 0.84), (0.1, 0.09, 0.13), "P", rnd=0.05)
    cloud_light(t, ("P",), 0.6, 1.1, 0)

    # the wings
    root, elbow, wrist, back = (0.62, 1.2), (0.8, 1.7), (1.08, 2.0), 0.3
    long = ((wrist, (1.2, 2.5)), (wrist, (1.54, 2.42)), (wrist, (1.78, 2.16)), ((1.0, 1.92), (1.88, 1.82)), ((0.96, 1.82), (1.78, 1.48)), ((0.88, 1.66), (1.54, 1.2)),
            ((0.8, 1.44), (1.22, 1.02)))
    short = ((wrist, (1.4, 2.02)), ((0.98, 1.88), (1.36, 1.7)), ((0.88, 1.66), (1.18, 1.42)), ((0.8, 1.42), (0.98, 1.16)))
    for s in p.sides():
        v.ell((0.6, back - 4 * q, 1.2), (0.24, 0.26, 0.22), "F")
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(root[0], back, root[1])), studs="ts")
        for i, (a, tip) in reversed(list(enumerate(long))):
            quill(p, w, a, tip, 0.165, back - (6 - i // 2) * q, 3, [(1.0, "ice", "iceseam"), (0.76, "pale", "paleseam"), (0.56, "F", "seam")])
        for i, (a, tip) in reversed(list(enumerate(short))):
            quill(p, w, a, tip, 0.16, back - (7 - i // 3) * q, 3, [(1.0, "F", "seam")])
        for a, b, ra, rb in ((root, elbow, 0.2, 0.18), (elbow, wrist, 0.18, 0.17)):
            w.add(plate(p, finger(a, b, ra, rb), back - 8 * q, 7, 0), "F")
        p.__dict__["_sculpts"].pop(w.part.name)._mesh(None)                                       # as the capybara's
    return p


# the leopard's marks: rings of dark fur, open somewhere, round a warmer grey; solid spots where its fur is short
ROSETTES = ([".RR..", "RrrR.", "Rrrr.", "RrrrR", ".R.RR"], ["..RR.", ".rrrR", "RrrrR", "Rrrr.", ".RRR."], ["RR.R.", "Rrr.R", ".rrrR", "RrrrR", ".RR.."])
SPOTS = (["RR", "RR"], [".RR", "RRR"], ["RR.", "RRR"])


def tuft(v, c, half, deg, pal):
    """a fat pointed tuft of fur in the x-z plane; half = (width, thickness, length), deg = where it points (0 = up, 90 = out)"""
    v.box(c, half, pal, taper=(0.35, 0.5), rot=(0, deg, 0))


def rings(v, pts, first, gap, width, key):
    """dark rings of fur round a tail that runs through pts: `width` of every `gap` along it, from the length `first` on"""
    x, y, z = np.meshgrid(*((np.arange(k) + 0.5) * v.s + v._lo(i) for i, k in enumerate(v.n)), indexing="ij", sparse=True)
    best, along, run = np.full(v.g.shape, 1e9), np.zeros(v.g.shape), 0.0
    for a, b in zip(pts, pts[1:]):
        d = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(k * k for k in d))
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / n ** 2, 0, 1)
        dist = (x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2
        near = dist < best
        best, along, run = np.where(near, dist, best), np.where(near, run + t * n, along), run + n
    v.g[(v.g > 0) & (along >= first) & ((along - first) % gap < width)] = v._k(key)


@species
def SnowLeopard():
    """A fat snow leopard cub: a big round head with small round ears, ice-blue eyes and puffy cheeks, silver fur with smoky rosettes, a
    cream belly, huge paws, a ringed tail as long as itself in three pieces (Tail, Tail2, Tail3), a small gold laurel aslant round one
    ear, and small wings from white into violet."""
    p = chunk_pet("SnowLeopard", 0.064, 1.12, eye=(22, 24, 46), w=(64, 150, 255), iris=(120, 214, 255), blush=(255, 172, 184), nose=(255, 138, 160), mouth=(118, 78, 112),
                  inner=(255, 186, 196), pad=[(255, 158, 178)] * 4, lid=(222, 220, 238),
                  R=[(44, 46, 82), (60, 62, 104), (82, 84, 128), (112, 114, 158)], r=[(140, 134, 200), (168, 162, 224), (196, 190, 240), (216, 211, 248)],
                  F=[(158, 162, 226), (198, 202, 246), (242, 244, 255), (255, 255, 255)], seam=[(142, 144, 220), (164, 166, 234), (190, 192, 250), (214, 216, 255)],
                  pale=[(134, 128, 226), (168, 164, 246), (204, 204, 255), (230, 230, 255)], paleseam=[(112, 104, 214), (134, 126, 234), (160, 154, 250), (192, 188, 255)],
                  ice=[(72, 56, 184), (100, 84, 222), (142, 126, 255), (186, 176, 255)], iceseam=[(60, 44, 168), (82, 66, 204), (112, 96, 240), (150, 138, 255)],
                  G=[(150, 92, 20), (206, 138, 32), (255, 200, 66), (255, 236, 146)], G2=[(176, 112, 28), (232, 168, 52), (255, 220, 108), (255, 244, 180)])
    shades(p, "P", (255, 255, 255), (212, 217, 252), (108, 118, 224))                            # silver fur
    shades(p, "S", (255, 255, 255), (255, 250, 246), (204, 192, 238))                            # face and paws
    shades(p, "C", (255, 255, 255), (236, 238, 255), (166, 168, 246))                            # chest and belly
    q = p.pitch

    # the body: a fat barrel with round shoulders and thighs
    v = torso(p, (0, 0.24, 0.92), (0.56, 0.6, 0.42), rnd=0.26, fat=1)
    for s in p.sides():
        v.ell((0.38, -0.14, 0.84), (0.26, 0.28, 0.38), "P")
        v.ell((0.4, 0.62, 0.8), (0.27, 0.34, 0.42), "P")
    v.paint(s_box((0, 0.2, 0.5), (0.4, 0.8, 0.2), rnd=0.08), "C")
    v.paint(s_box((0, -0.5, 0.86), (0.36, 0.3, 0.6), rnd=0.08), "C")
    cloud_light(v, ("P", "C"), 0.2, 1.34, 1)
    legs(p, x=0.38, yf=-0.16, yh=0.62, top=0.52, r=0.22, toes=False)
    for leg in list(p.__dict__["_sculpts"].values())[1:]:
        cloud_light(leg, ("P",), 0.0, 0.62, 1)
        name = leg.part.name
        s, y = (1 if name[-1] == "L" else -1), (-0.16 if name[-2] == "F" else 0.62)
        if name.startswith("Shin"):
            quiet_top(p, leg)
            leg.paint(s_box((s * 0.38, y, 0.1), (0.4, 0.4, 0.17)), "S")
            leg.box((s * 0.39, y - 0.1, 0.14), (0.28, 0.32, 0.14), "S^", rnd=0.12)                # a huge paw
            for dx in (-0.1, 0.1):
                leg.cut(s_box((s * 0.39 + dx, y - 0.42, 0.1), (q * 0.5, 1.3 * q, 0.1)))
            for dx, dy, a, b in ((0, 0.07, 0.13, 0.09), (-0.14, -0.14, 0.045, 0.05), (0, -0.17, 0.045, 0.05), (0.14, -0.14, 0.045, 0.05)):
                leg.paint(s_box((s * 0.39 + dx, y + dy, 0), (a, b, q)), "pad")                    # pink under it: a pad and three toes
    for s in p.sides():                                                                          # the chest: tufts of fur under the chin
        lock(v, "f", 0.26, 1.2, 0.46, 0.15, 0.1, 0.58, key="C")
        lock(v, "f", 0.09, 1.2, 0.62, 0.15, 0.1, 0.65, key="C")

    for s in p.sides():                                                                          # the fringe of its belly
        for a, L in ((0.12, 0.26), (0.3, 0.3)):
            lock(v, "x", a, 0.66, L, 0.12, 0.3, 0.62, root=0.5)

    # its marks: rosettes on the flanks, the back and the thighs, smaller spots where the fur is short
    for k, (y, z) in enumerate(((-0.2, 1.14), (0.18, 1.2), (0.56, 1.14), (0.0, 0.8), (0.4, 0.84), (0.76, 0.78))):
        v.stamp(ROSETTES[k % 3], y, z, {"R": "R", "r": "r"}, side="left")
        v.stamp(ROSETTES[k % 3], y, z, {"R": "R", "r": "r"}, side="right", mirror=True)
    for k, (x, y) in enumerate(((0.2, -0.02), (-0.2, 0.16), (0.2, 0.42), (-0.2, 0.6))):
        v.stamp(ROSETTES[k % 3], x, y, {"R": "R", "r": "r"}, side="top")
    for s in (1, -1):
        v.stamp(ROSETTES[1 if s > 0 else 2], s * 0.3, 0.92, {"R": "R", "r": "r"}, side="back")
    for leg in list(p.__dict__["_sculpts"].values())[1:]:
        name = leg.part.name
        s, y = (1 if name[-1] == "L" else -1), (-0.16 if name[-2] == "F" else 0.62)
        if name.startswith("Leg"):
            leg.stamp(SPOTS[1], y + 0.03, 0.42, {"R": "R"}, side="left" if s > 0 else "right", mirror=s < 0)
        else:
            leg.stamp(SPOTS[2], y - 0.06, 0.32, {"R": "R"}, side="left" if s > 0 else "right", mirror=s < 0)
        if name[-2] == "F":
            leg.stamp(["RR.", ".RR"] if name.startswith("Leg") else [".R"], s * 0.44, 0.44 if name.startswith("Leg") else 0.32, {"R": "R"}, mirror=s < 0)

    # the head: big and round, a cream face
    h = head(p, (0, -0.6, 1.5), (0.64, 0.5, 0.48), rnd=0.26, cheeks=1, pivot=(0, -0.3, 1.16))
    h.ell((0, -0.56, 1.68), (0.6, 0.48, 0.42), "P")
    cloud_light(h, ("P",), 0.9, 2.1, 1)
    for s in p.sides():                                                                          # its winter ruff: puffy cheeks, tufts to the nape
        for y, z, out, deg, key in ((-0.3, 1.3, 0.66, 118, "P"), (-0.36, 1.06, 0.58, 146, "P_"), (-0.56, 1.36, 0.7, 114, "P"), (-0.6, 1.12, 0.62, 140, "P_"),
                                    (-0.84, 1.3, 0.65, 116, "S"), (-0.84, 1.1, 0.56, 142, "S_")):
            tuft(h, (out, y, z), (0.17, 0.15, 0.2), deg, key)
    h.box((0, -1.02, 1.28), (0.5, 0.12, 0.28), "S", rnd=0.1)                                     # the face
    F = sculpt(p, p.face("Head"), ao=0.0, studs="")
    for x in (-0.34, 0.34):
        h.stamp([".####.", "#WW###", "#WW###", "#w##w#", "#iwwi#", "#iiii#", ".####."], x, 1.53, {"w": "w", "i": "iris"}, F)
    h.box((0, -1.13, 1.2), (0.26, 0.12, 0.12), "S", rnd=0.05)                                    # the muzzle
    for s in (1, -1):
        h.stamp(["bbb", "bbb"], s * 0.48, 1.2, pal={"b": "blush"})
        h.stamp(["RR", "RR"], s * 0.2, 1.86, pal={"R": "R"})                                     # spots over the brows
        h.stamp(["RR"], s * 0.42, 1.8, pal={"R": "R"})
        for k, (y, z) in enumerate(((-0.74, 1.8), (-0.44, 1.86), (-0.58, 1.6), (-0.24, 1.64))):
            h.stamp(SPOTS[k % 3], y, z, {"R": "R"}, side="left" if s > 0 else "right", mirror=s < 0)
        h.stamp(SPOTS[1], s * 0.2, -0.56, {"R": "R"}, side="top")
        h.stamp(SPOTS[2], s * 0.24, -0.3, {"R": "R"}, side="top")
        for k, (x, z) in enumerate(((0.3, 1.86), (0.12, 1.62), (0.4, 1.5))):
            h.stamp(SPOTS[k], s * x, z, {"R": "R"}, side="back", mirror=s < 0)
    h.stamp(["RR", "RR"], 0, 1.98, pal={"R": "R"})
    h.box((0, -1.1, 1.05), (0.13, 0.08, 0.06), "S", rnd=0.03)
    h.box((0, -1.24, 1.31), (0.1, 0.06, 0.05), "nose", rnd=0.03)
    h.stamp(["m...m", ".mmm."], 0, 1.17, pal={"m": "mouth"})

    # ears: small and round, dark at the back
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.44, -0.5, 1.98)))
        e.ell((0.46, -0.5, 2.08), (0.21, 0.12, 0.21), "P^")
        e.paint(s_box((0.46, -0.4, 2.1), (0.3, 0.06, 0.3)), "R")
        e.paint(s_ell((0.46, -0.62, 2.06), (0.13, 0.07, 0.13)), "inner")

    # a small gold laurel, aslant round one ear
    leaf = [(-0.15, 0.0), (-0.07, -0.06), (0.04, -0.065), (0.11, -0.02), (0.11, 0.02), (0.04, 0.065), (-0.07, 0.06)]
    c, tilt = S.Vector((0.4, -0.52, 2.0)), S.R((-8, 24, 0)).to_3x3()
    for k in range(11):
        a = 360 / 11 * k
        at = c + tilt @ S.Vector((0.31 * math.cos(math.radians(a)), 0.31 * math.sin(math.radians(a)), 0))
        p.parts["Head"].prism(leaf, 0.07, at, (16, 6, a), "G" if k % 2 else "G2", axis="x", taper=0.7, uvflat=True)

    # the tail: as long as the leopard, fat to its dark tip; it rises in a curve and leans to one side
    at = [(0, 0.82, 1.06), (0.02, 1.1, 0.98), (0.06, 1.34, 1.1), (0.12, 1.5, 1.4), (0.18, 1.52, 1.74), (0.26, 1.42, 2.06), (0.36, 1.2, 2.3), (0.45, 0.95, 2.33), (0.5, 0.75, 2.16)]
    up, run = "Body", [0.0]
    for a, b in zip(at, at[1:]):
        run.append(run[-1] + math.dist(a, b))
    for name, i, j, rad in (("Tail", 0, 3, (0.17, 0.19, 0.21)), ("Tail2", 2, 5, (0.21, 0.235, 0.25)), ("Tail3", 4, 9, (0.25, 0.265, 0.255, 0.21, 0.12))):
        t = sculpt(p, p.part(name, parent=up, motion="swish", pivot=at[i]), studs="")
        chain(t, at[i:j], rad, "P")
        cloud_light(t, ("P",), at[i][2] - 0.4, at[j - 1][2] + 0.35, 1)
        rings(t, at[i:j], 0.34 * math.ceil((run[i] + 0.02) / 0.34) - run[i], 0.34, 0.12, "R")
        if name == "Tail3":
            t.paint(s_ell(at[-1], (0.3, 0.24, 0.24)), "R")
        up = name
        p.__dict__["_sculpts"].pop(name)._mesh(None)                                              # closed all round: it turns

    # the wings
    root, elbow, wrist, back = (0.6, 1.2), (0.76, 1.62), (1.0, 1.9), 0.3
    long = ((wrist, (1.16, 2.42)), (wrist, (1.46, 2.3)), (wrist, (1.66, 2.02)), ((0.94, 1.8), (1.7, 1.68)), ((0.88, 1.68), (1.56, 1.38)), ((0.8, 1.5), (1.28, 1.14)))
    short = ((wrist, (1.28, 1.94)), ((0.9, 1.76), (1.26, 1.62)), ((0.82, 1.54), (1.08, 1.36)), ((0.76, 1.36), (0.94, 1.12)))
    for s in p.sides():
        v.ell((0.58, back - 4 * q, 1.2), (0.24, 0.26, 0.2), "F")
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(root[0], back, root[1])), studs="ts")
        for i, (a, tip) in reversed(list(enumerate(long))):
            quill(p, w, a, tip, 0.165, back - (6 - i // 2) * q, 3, [(1.0, "ice", "iceseam"), (0.76, "pale", "paleseam"), (0.56, "F", "seam")])
        for i, (a, tip) in reversed(list(enumerate(short))):
            quill(p, w, a, tip, 0.16, back - (7 - i // 3) * q, 3, [(1.0, "F", "seam")])
        for a, b, ra, rb in ((root, elbow, 0.19, 0.17), (elbow, wrist, 0.17, 0.16)):
            w.add(plate(p, finger(a, b, ra, rb), back - 8 * q, 7, 0), "F")
        p.__dict__["_sculpts"].pop(w.part.name)._mesh(None)
    return p
