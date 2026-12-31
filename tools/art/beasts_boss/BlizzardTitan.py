"""BlizzardTitan as a boss (docs/BOSS_REVEALS.md): a mountain of glacier that grows out of a whirl of snow. Shoulders like cliffs with small firs on them, hands like houses, a low heavy head between the
shoulders with a beard of icicles; violet light burns inside of it and shows in broad cracks. Its crown is a hand of ice half open round a piece of that light: its sign, the fist, opened.
    python tools/art/beasts_boss/BlizzardTitan.py [out=<folder>]        writes BlizzardTitan.glb, .json to assets/models/BeastsBoss; _shot.py draws it, _check.py checks it
Part names, hinges and effect places are those of the pet. x = its left, -y = its front, z = up; one unit is about a 63rd of its height."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sign_BlizzardTitan as sign  # noqa: E402
from _armour import save  # noqa: E402
from _mass import A, FAR, Statue, unit  # noqa: E402
from _voxel import along, turn  # noqa: E402

PID, STUDS, H = "BlizzardTitan", 20.0, .5
LIGHT, HEART = sign.LIGHT, (226, 196, 255)
TONES = dict(sign.TONES, deep=(12, 18, 54), low=(30, 66, 152), high=(98, 160, 232), rim=(190, 228, 250), face=(150, 196, 236), brow=(206, 230, 250), socket=(14, 14, 46), snow=(238, 245, 253), shade=(172, 200, 240),
             wind=(64, 62, 172), pale=(166, 184, 248), bark=(74, 46, 40), fir=(22, 104, 74), fir2=(42, 150, 96), night=(10, 8, 34), handlow=sign.TONES["low"], handhigh=sign.TONES["high"])
TRUNK = A(0, 2.4, 13.6), along((0, 0, 0), (0, -.15, 1), (1, 0, 0))                                          # the frame of its trunk: x to its side, y up, z to the front
HEAD, NOD, K = A(0, -7.8, 39.4), 8, 1.3                    # the hinge of its head, how far it looks down, how large it is
# shoulder, elbow, wrist; where hand and palm look; how the fingers are bent. The left one is raised, the right one reaches for us
ARMS = {1: dict(S=(19.0, 1.4, 35.4), E=(29.0, -1.4, 22.8), W=(32.4, -6.4, 32.8), up=(.12, -.14, 1), face=(-.55, -1, -.10), bend=(8, 20, 24)),
        -1: dict(S=(-19.0, 1.4, 35.4), E=(-28.6, -2.6, 20.0), W=(-30.4, -10.8, 27.0), up=(-.10, -.30, 1), face=(.45, -1, -.30), bend=(10, 24, 26))}
SPIRES = ((0, 7.4, 39, -28, 0, 1.45), (8.4, 6.8, 37, -20, 20, 1.2), (-8.4, 6.8, 37, -20, -20, 1.2), (0, 9.6, 30, -58, 0, 1.3), (8.4, 8.2, 28, -52, 26, 1.0), (-8.4, 8.2, 28, -52, -26, 1.0))    # x, y, z, lean, roll, size


def trunk(w):
    O, R = TRUNK
    w.block("Body", O, R).slab([(-3, 6, -5.6, 5.6), (5, 8, -6.2, 6.2), (13, 11, -7.4, 7.4), (19, 14, -8, 8), (24.6, 14, -7.8, 7.6), (27.6, 11, -6.6, 5.6)], 1.5, "deep")
    mid = [(-1.2, -1.0, 1.0), (.8, 2.6, 1.4), (-.6, 6.0, 1.8), (.4, 10, 2.0), (0, 15, 2.0)]                   # the crack from its heart down through the belly
    for y0, y1, x, z, yaw in ((-1.0, 3.4, 8.6, 7.6, 4), (3.8, 8.2, 10.0, 8.2, -3), (8.6, 13.4, 12.0, 8.8, 2)):
        b = w.stone("Body", O, R @ turn(y=yaw), (-x, x), (y0, y1), (-z, z), "low", "high", 1.6, 1, (1, 1), LIGHT)
        w.crack(b, "BodyGlow", LIGHT, mid, z, 2, within=((-FAR, FAR), (y0 - 1, y1 + 1), (-FAR, FAR)))
    # the plates of its breast: two cliffs that lean away from each other, a stair cut out of their lower outer corner
    for s in (1, -1):
        T = R @ turn(y=s * 10) @ turn(z=-s * 6)
        b = w.block("Body", O + R @ A(s * 9.2, 20.2, .3), T)
        b.tint = w.shade(b.o, T[:, 1], -6, 6, "low", "high", aura=LIGHT)
        b.box((-8.0, 8.0), (-6.4, 6.4), (-8.6, 9.0), 1.6, "ice").box((-6.8, 6.8), (-4.8, 5.4), (8.0, 10.0), 1.0, "ice")
        for k in range(5):                                  # its lower edge rises to the outside
            b.box(sorted((s * (2.4 + k * 1.0), s * 10)), (-9, -5.8 + k * .5), (-FAR, FAR), 0, cut=True)
        b.paint((-FAR, FAR), (4.9, FAR), (9.0, FAR), "rim")
        w.crack(b, "BodyGlow", LIGHT, [(-s * 7.0, -6.0, 1.9), (-s * 4.2, -2.6, 1.6), (-s * 1.6, -2.2, 1.3), (s * .6, .8, 1.2), (s * 3.2, 1.0, .9), (s * 6.2, 4.0, .6)], 9.5, 2)
        w.stone("Body", O + R @ A(s * 8.0, 27.2, -.6), R @ turn(z=-s * 10), (-7.2, 7.2), (-1.0, 1.0), (-7.6, 7.0), "shade", "snow", 1.4)                              # snow lies on its neck
    # its heart: where the breast parts the ice is torn open, and the light behind it is brightest
    o = O + R @ A(0, 6.8, 9.0)
    rows = ((-7.5, -.5, 1.0), (-6.5, -1.5, 1.5), (-5.0, -3.0, 2.0), (-3.0, -4.0, 3.0), (-1.0, -3.5, 4.5), (1.0, -4.5, 4.0), (3.0, -3.0, 3.5), (4.5, -2.5, 2.0), (6.0, -1.0, 2.5), (7.0, .5, 2.0), (8.0, 0, 0))
    steps = [((x0, x1), (y, z[0])) for (y, x0, x1), z in zip(rows, rows[1:])]
    f = w.block("Core", o, R, None, lambda t, V, N: np.tile(A(LIGHT) * (.50 if t == "aura" else .14), (len(V), 1)))
    v, g = w.light("BodyGlow", LIGHT, o + R @ A(.03, .05, .24), R), w.light("CoreGlow", HEART, o + R @ A(.05, .03, .60), R)
    for b, grow, z, tone in ((f, 1.5, (-3, 0), "deep"), (f, 1.0, (-3, 0), "aura"), (v, .5, (-.5, 0), "light"), (g, -.5, (-.5, 0), "light")):
        for (x0, x1), (y0, y1) in steps:
            if x1 - x0 + 2 * grow > .4:
                b.box((x0 - grow, x1 + grow), (y0 - max(grow, 0), y1 + max(grow, 0)), z, 0, tone)
    for x, y, z, lean, roll, k in SPIRES:                   # spires of glacier on its back, as large as itself
        spire(w, "Body", (x, y, z), turn(y=roll) @ turn(x=lean), k)
    w.pivot.update(Body=O + R @ A(0, 2, 0), Core=O + R @ A(0, 6.8, 6.8))


def spire(w, part, o, R, k):
    """a block of glacier with a stepped point; pale rim, dark heart"""
    b = w.block(part, o, R)
    b.tint = w.shade(o, R[:, 2], -2, 14 * k, "low", "rim")
    z = -3 * k
    for x, n in ((2.4, 9), (1.9, 3), (1.4, 2.4), (.9, 1.8), (.5, 1.2)):
        b.box((-x * k, x * k), (-x * k * .8, x * k * .8), (z, z + n * k), 0, "ice")
        z += n * k


def fir(w, part, o, R, k):
    b, h = w.block(part, o, R, .34 * k), .34 * k
    b.box((-h, h), (-h, h), (-3 * h, 3 * h), 0, "bark")
    for i, (x, z) in enumerate(((5, 2), (4, 5), (3, 8), (2, 11), (1, 14))):
        b.box((-x * h, x * h), (-x * h, x * h), (z * h, (z + 2) * h), 0, "fir")
        b.box(((1 - x) * h, (x - 1) * h), ((1 - x) * h, (x - 1) * h), ((z + 2) * h, (z + 3) * h), 0, "fir2") if x > 1 else b.box((-h, h), (-h, h), (z * h, (z + 3) * h), 0, "snow")


def arm(w, s):
    q, tag = ARMS[s], "L" if s > 0 else "R"
    S, E, W = A(q["S"]), A(q["E"]), A(q["W"])
    T = turn(z=-s * 10) @ turn(y=s * 12)                    # the cliff of its shoulder: three layers of glacier, snow and firs on top
    part = "Arm" + tag
    w.block(part, S, T).box((-6, 6), (-6.4, 6.4), (-6, 5), 1.6, "deep")
    w.stone(part, S, T @ turn(z=5), (-6.6, 7.4), (-7.4, 7.4), (-7.0, -3.0), "low", "high", 1.6, 2, (2, 1))
    m = w.stone(part, S, T @ turn(z=-3), (-7.4, 8.6), (-8.4, 8.4), (-2.6, 3.0), "low", "high", 1.8, 2, (2, 1), LIGHT)
    w.crack(m, part + "Glow", LIGHT, [(-7.4 * s, .4, .8), (-4.4 * s, 1.0, 1.2), (-1.4 * s, -.8, 1.3), (2.0 * s, .8, 1.0), (5.4 * s, -.4, .6)], 8.4, 2, (0, 2), -1)
    n = w.stone(part, S, T @ turn(z=2), (-7.6, 8.0), (-8.0, 8.0), (3.4, 6.0), "shade", "snow", 1.6, 2)
    n.box(sorted((s * 1.0, s * 5.0)), (-9.0, -6), (1.4, 5.4), .5, "ice").box(sorted((s * 6.4, s * 9.0)), (-3.6, 3.4), (.8, 5.4), .5, "ice")                                       # it hangs over the edge
    for x, y, k in ((3.4, -3.4, 1.15), (-2.4, 1.4, 1.6), (4.4, 3.2, 1.0)) if s > 0 else ((-2.4, -2.6, 1.5), (-5.0, 2.0, 1.05)):
        fir(w, part, S + T @ A(x, y, 6.0), turn(z=25 * k), k)
    w.limb(part, S + (E - S) * .10, E, (0, 1, 0), [(0, 5.0, 4.8), (14, 4.4, 4.2)], (4.0, 9.0, 13.4), "low", "high")
    fore = "Fore" + tag
    U, face = unit(W - E), unit(A(q["face"]))
    y = unit(A(q["up"]))
    z = unit(face - y * (face @ y))
    R = np.stack([np.cross(y, z), y, z], 1)
    side = R[:, 0]
    L = np.linalg.norm(W - E)
    w.block(fore, E, along(E, W, side)).box((-4.0, 4.0), (-4.0, 2), (-4.0, 4.0), 1.0, "deep")
    w.stone(fore, E, along(E, W, side) @ turn(z=6), (-5.0, 5.0), (-4.6, .4), (-4.8, 4.8), "low", "high", 1.4, 1)
    w.limb(fore, E, W, side, [(0, 4.8, 4.4), (L, 6.8, 5.8)], (.8, 5.0, L), "low", "high", lap=(.6, -1))
    w.stone(fore, W, along(E, W, side), (-6.0, 6.0), (-1.4, .4), (-5.0, 5.0), "handlow", "handlow", 1.0, 1)    # the hand fills the end of the arm
    sign.hand(w, fore, fore + "Glow", W + R @ A(0, .8, 0), R, q["bend"], 1.18, s, tones=("handlow", "handhigh"))
    w.pivot.update({part: S, fore: E})
    w.palm = {**getattr(w, "palm", {}), tag: W + R @ A(0, 5, 4)}


def head(w):
    R, h = along((0, 0, 0), (0, 0, 1), (1, 0, 0)) @ turn(x=NOD), .4                                            # x to its side, y up, z to the front
    O, w.k = HEAD, K
    at = lambda *p: O + R @ A(*p) * K                                                                        # noqa: E731
    pale = w.shade(O, R[:, 1], -5 * K, 7 * K, (104, 152, 214), "face", ("ice",))
    b = w.block("Head", O, R, h, pale)
    b.box((-5.2, 5.2), (-1.6, 6.4), (-3.0, 5.6), 1.2, "ice")                                                    # the skull
    b.box((-4.4, 4.4), (-4.4, 0), (-2.4, 4.6), .8, "ice")                                                       # the upper jaw
    b.box((-2.8, 2.8), (-5.2, -2.4), (2.0, 9), 0, cut=True)                                                     # its mouth
    dark = w.block("HeadFace", at(.04, .06, .05), R, h).box((-3.0, 3.0), (-5.0, -2.0), (1.2, 2.0), 0, "night")
    w.light("HeadGlow", LIGHT, at(.05, .03, 2.15), R, h).box((-2.4, 2.4), (-4.8, -2.4), (-.4, 0))
    for s in (1, -1):
        b.box(sorted((s * 1.2, s * 4.8)), (.4, 3.6), (4.4, 9), 0, cut=True)                                      # the hollows of its eyes
        dark.box(sorted((s * 1.2, s * 4.4)), (.4, 3.6), (3.6, 4.4), 0, "socket")
        # a brow like a beam, from the root of the nose up over the temple
        T = R @ turn(z=s * 21) @ turn(y=s * 14)
        w.stone("Head", at(s * 3.7, 4.5, 5.2), T, (-4.1, 4.3), (-1.0, 1.2), (-2.0, 2.2), (120, 170, 226), "brow", .4, 1, None, None, h)
        w.stone("Head", at(s * 4.8, 6.2, 4.2), T @ turn(z=s * 5), (-3.8, 4.0), (-.8, .9), (-2.0, 1.7), (110, 160, 222), "face", .4, 1, None, None, h)
        # an eye that is nothing but light
        n, o = R @ turn(z=s * 18) @ turn(y=s * 10), at(s * 3.05, 1.7, 4.75)
        x = lambda a, z, s=s: sorted((a * s, z * s))                                                         # noqa: E731
        tag = "L" if s > 0 else "R"
        w.light("Eye" + tag + "Glow", HEART, o, n, .3).box(x(-1.8, 2.1), (-.9, .9), (-.6, .3)).box(x(-1.2, 2.1), (.9, 1.5), (-.6, .3))
        w.block("Eye" + tag, o, n, .3).box((-.6, .6), (-.3, 0), (-.6, 0), 0, "rim")
        w.block("Lid" + tag, o, n, .3, pale).box((-2.4, 2.4), (-1.2, 1.8), (-.9, .6), 0, "ice")
        # cheek and moustache
        w.stone("Head", at(s * 4.9, -.8, 2.0), R @ turn(y=s * 12), (-1.1, 1.0), (-3.0, 1.6), (-3.2, 3.0), (92, 142, 208), "face", .4, 1, None, None, h)
        T = R @ turn(z=-s * 26) @ turn(y=s * 16)
        m = w.stone("Head", at(s * 3.0, -1.9, 5.8), T, sorted((-s * 3.2, s * 3.0)), (-1.2, 1.2), (-1.6, 1.6), "shade", "snow", .4, 1, None, None, h)
        m.box(x(2.8, 4.2), (-1.2, .8), (-1.6, 1.2), .4, "ice").box(x(4.0, 5.2), (-1.2, .4), (-1.2, .8), 0, "ice").box(x(5.0, 6.0), (-1.2, -.4), (-.8, .4), 0, "ice")          # it ends in steps
    b.box((-1.2, 1.2), (-1.6, 4.0), (5.2, 6.8), .4, "ice").box((-1.6, 1.6), (-1.6, .8), (5.2, 8.8), .4, "ice")                                                          # a nose like a rock
    for x, long in ((-2.5, 2.4), (-.9, 1.8), (.9, 1.8), (2.5, 2.4)):                                           # teeth like pillars: one sees them when it roars
        w.stone("Head", at(x, -3.0, 4.4), R @ turn(z=x), (-.6, .6), (-long, .4), (-.6, .6), "rim", "snow", 0, 1, None, None, .2)
    # jaw and beard: a curtain of seven icicles from cheek to cheek, the longest in the middle
    J = at(.06, -2.45, -.55)
    j = w.block("Jaw", J, R, h, w.shade(J, R[:, 1], -3 * K, 1 * K, (92, 142, 208), "face"))
    j.box((-4.0, 4.0), (-3.2, -.6), (-1.2, 5.2), .8, "ice").box((-2.8, 2.8), (-1.2, 0), (1.4, 4.4), 0, cut=True).box((-2.8, 2.8), (-1.6, -1.2), (1.4, 4.4), 0, "night")
    for x, y, z, long, wide, lean in ((0, -1.9, 6.3, 7.6, 1.6, 0), (2.7, -1.7, 5.5, 6.2, 1.4, 4), (-2.7, -1.7, 5.5, 6.2, 1.4, -4), (4.8, -1.0, 4.0, 7.0, 1.5, 9), (-4.8, -1.0, 4.0, 7.0, 1.5, -9), (6.1, .2, 1.5, 4.6, 1.2, 16), (-6.1, .2, 1.5, 4.6, 1.2, -16)):
        icicle(w, "Jaw", J + R @ A(x, y, z) * K, R @ turn(z=lean) @ turn(y=x * 7) @ turn(x=4), long, wide, h)
    w.k = 1.0
    w.pivot.update(Head=O, Jaw=J)
    # the crown
    C = R @ turn(x=-6)
    sign.grip(w, "Head", "HeadGlow", at(0, 7.0, 1.4), C, 1.16, (4, 20, 26), h, ("low", "face"))
    w.block("Head", at(0, 6.0, .9), C, h, w.shade(O, R[:, 1], 6, 10, "low", "high")).box((-7.6, 7.6), (-1.2, 1.0), (-4.4, 3.6), .8, "ice")
    w.crown, w.mouth = at(0, 15, 2), at(0, -3.4, 5)


def icicle(w, part, o, R, long, wide, h):
    """hangs along -y of its frame, in steps; snow at its root, clear ice at its point"""
    b = w.block(part, o, R, h)
    b.tint = w.shade(o, -R[:, 1], long * .3 * b.k, long * b.k, "snow", (112, 150, 232))
    y = .8
    for k, n in ((1, .46), (.76, .24), (.5, .2), (.26, .16)):
        b.box((-wide * k, wide * k), (y - n * long, y), (-wide * k * .7, wide * k * .7), 0, "ice")
        y -= n * long


def storm(w):
    """the whirl: rings of broad arms that wind upwards and outwards, each a row of slabs of packed snow like the vanes of a turbine, small at its tail and large at its head"""
    def ring(part, arms, n, start, pitch, r, z, high, thick, tones, vane=14):
        """r, z = (at the tail, at the head); high = the height of the largest slab"""
        for i in range(arms):
            for j in range(n):
                t = (j + .5) / n
                a, R = np.radians(start + i * 360 / arms + pitch * t), r[0] + (r[1] - r[0]) * t ** 1.5
                size = np.sin(np.pi * min(1, .16 + t * .62)) * (1 if j < n - 1 else .72)
                L = np.radians(pitch / n) * R * .66
                along_, out = A(-np.sin(a), np.cos(a), (z[1] - z[0]) / (np.radians(pitch) * np.mean(r))), A(np.cos(a), np.sin(a), 0)
                x = unit(along_)
                y = unit(out - x * (out @ x))
                T = np.stack([x, y, np.cross(x, y)], 1) @ turn(z=vane)
                hi, th = max(.8, high * size / 2), thick * (.5 + .5 * size)
                w.stone(part, out * (R - th / 2) + A(0, 0, z[0] + (z[1] - z[0]) * t), T, (-L, L), (-th, th * .6), (-hi, hi), *tones, .8, 0, (2, 1))
        w.pivot[part] = A(0, 0, np.mean(z))
    ring("StormD", 3, 8, 20, 210, (9, 25.0), (4.6, 1.7), 4.2, 2.6, ("wind", "snow"), 14)
    ring("StormC", 2, 7, 60, 300, (8.6, 11.4), (3.6, 6.2), 4.0, 2.2, ("wind", (104, 106, 214)))
    ring("StormB", 3, 7, 170, 230, (9.6, 15.0), (5.6, 9.8), 4.2, 2.4, ("wind", "pale"), 18)
    ring("StormA", 3, 8, 250, 230, (11.0, 21.5), (8.4, 15.4), 5.4, 2.8, ("wind", "snow"), 20)
    c = w.block("Storm", (0, 0, 0), turn(z=20), 1.0)
    for r, z0, z1 in ((9, 0, 2), (7, 2, 6), (8, 6, 9), (9, 9, 13)):
        c.box((-r, r), (-r, r), (z0, z1), 2, "deep")
    w.pivot["Storm"] = A(0, 0, 6)
    for i, (a, r, z, k) in enumerate(((-48, 27.0, 11.0, 1.7), (34, 27.6, 8.6, 1.35), (122, 27.0, 13.2, 1.6), (218, 27.6, 9.6, 1.5))):    # rocks of ice as large as cars drift round it
        o = A(r * np.cos(np.radians(a)), r * np.sin(np.radians(a)), z)
        w.stone("Blocks", o, turn(x=14, y=-10 + 8 * i, z=a + 20), (-2.2 * k, 2.2 * k), (-1.6 * k, 1.6 * k), (-1.4 * k, 1.4 * k), "low", "high", .6, 2, (2, 1))
    w.pivot["Blocks"] = A(0, 0, 14)


def build():
    w = Statue(TONES, H)
    storm(w)
    trunk(w)
    for s in (1, -1):
        arm(w, s)
    head(w)
    return w


if __name__ == "__main__":
    w = build()
    save(w, PID, STUDS, (0, 0, 20), {}, dict(HandL=w.palm["L"], HandR=w.palm["R"], Core=w.pivot["Core"] + (0, -3, 0), Storm=A(0, 0, .4), Crown=w.crown, Mouth=w.mouth), on={"HeadFace": "Head", "EyeL": "Head", "EyeR": "Head"})
