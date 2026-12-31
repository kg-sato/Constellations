"""AngelCapybara as a boss (docs/BOSS_REVEALS.md): a colossal calm guardian. It sits upright as capybaras do, still as a statue: white marble and gold, forelegs like pillars, a collar of cloud round its shoulders, six great
wings behind it and over its head a halo as wide as its shoulders, the shape of its sign. Its head is brown and kind: a long deep box, blunt in front, nostrils at the upper corners, small round
ears far back, eyes high at the sides. Nothing frames it: a capybara has no mane.
    python tools/art/beasts_boss/AngelCapybara.py [out=<folder>]        writes AngelCapybara.glb, .json to assets/models/BeastsBoss; _shot.py draws it, _check.py checks it
Part names, hinges and effect places are those of the pet; Wing2L, Wing3L (and R) are its new wings, Mane its collar. x = its left, -y = its front, z = up; one unit is about a 78th of its height."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sign_AngelCapybara as sign  # noqa: E402
from _armour import Line, hoop, save  # noqa: E402
from _mass import A, FAR, Statue, seam, unit  # noqa: E402
from _voxel import CALM, along, eye, turn  # noqa: E402

PID, STUDS, H = "AngelCapybara", 24.0, .5
LIGHT = sign.LIGHT
TONES = dict(sign.TONES, skin=(232, 228, 232), clear=(254, 251, 246), low=(200, 194, 206), high=(252, 249, 246), vein=(206, 202, 218), cloud=(252, 252, 255), cloudlow=(180, 196, 240), nose=(108, 62, 44), noselow=(74, 40, 32),
             facelow=(118, 68, 38), face=(192, 122, 66), brow=(212, 144, 84), muzzle=(150, 92, 54), lip=(236, 200, 150), liplow=(206, 160, 112), dark=(44, 26, 26), ear=(214, 140, 104), nail=(255, 238, 196))
# its middle line from the rump to the neck: x, y, z, half width, half depth, and where its belly looks
LINE = Line([(0, 7.0, 1.5, 8.0, 8.6), (0, 7.0, 7, 8.6, 9.2), (0, 5.4, 14, 8.2, 8.8), (0, 3.0, 21, 7.8, 8.4), (0, .4, 28, 7.4, 8.0), (0, -2.0, 34, 6.4, 6.8), (0, -3.6, 38, 5.6, 6.0)],
            [(0, -1, .1), (0, -1, .1), (0, -1, 0), (0, -1, -.1), (0, -1, -.2), (0, -1, -.3), (0, -1, -.3)])
HEAD, JAW, NOD, K = A(0, -5.4, 38.2), A(-.0426, -7.10434, 31.61505), 14, 1.42                                       # the hinges of its head and its jaw, how far it looks down, how large it is
HALO = A(0, -8.0, 58.5)
# a wing: root, the way it reaches out, where its tip points (degrees above the horizon), how long its blades are, how broad each is and how far they bend upwards (degrees)
WINGS = {"Wing": ((4.6, 6.6, 32), (1, .34, 0), 58, (55, 46, 37, 28), 10.5, 26), "Wing2": ((5.0, 8.6, 27), (1, .26, 0), 17, (55, 46, 37, 28), 9.5, 24), "Wing3": ((4.6, 10.4, 21), (1, .20, 0), -17, (42, 34, 26), 10.5, 20)}


def veins(b, axis, side, lines, axes):
    """thin grey lines in the marble, painted on one side of a plate"""
    q = [[-FAR, FAR] for _ in range(3)]
    q[axis] = sorted((0, side * FAR))
    for p in lines:
        b.tint_at(*q, seam([(u, v, .27) for u, v in p], axes)(), "vein")


def body(w):
    glows = [("BodyGlow", (255, 176, 62)), ("BodyGlow", (255, 176, 62)), ("BodyMidGlow", (255, 204, 92)), ("BodyMidGlow", (255, 204, 92)), ("BodyHighGlow", (255, 232, 150)), (None, None), (None, None)]
    cuts = np.linspace(LINE.mark[0], LINE.mark[-1], len(glows) + 1)
    w.h = .7
    for i, (g, c) in enumerate(glows):
        hoop(w, "Body", LINE, cuts[i], cuts[i + 1], (g, c) if g else None, wide=.62 if g else 0, bow=-1, band=.42, groove=.30, rc=.5, edge="rim", spill=.22,
             **({} if g else dict(shell="facelow", pale="face", core="noselow")))                               # its neck is brown as its head
    w.h = H
    for s in (1, -1):                                       # its shoulders are plates of their own
        b = w.stone("Body", (s * 6.4, -1.6, 26), turn(z=s * 8) @ turn(x=10), (-3.0, 3.0), (-5.4, 5.0), (-6.4, 6.4), "low", "high", 1.8, 2)
        veins(b, 0, s, [[(-5, 3), (-1, 1), (1, -3), (4, -5)]], (1, 2))
    w.stone("Tail", (0, 15.6, 3.0), turn(x=-20), (-2.0, 2.0), (-1.4, 1.6), (-1.6, 1.8), "low", "high", 1.0, 2)
    w.pivot.update(Body=A(0, 4, 12), Tail=A(0, 14.6, 3))


def paw(w, part, o, R, wide, long, high, toes=3):
    """a broad foot in two steps, its toes parted by grooves, a blunt nail on each"""
    b = w.stone(part, o, R, (-wide, wide), (-long * .55, long * .45), (0, high), "goldlow", "gold", .8, 2)
    b.box((.5 - wide, wide - .5), (-long * .75, 0), (0, high * .66), .6, "ice")
    for i in range(toes):
        x, t = (i - (toes - 1) / 2) * 2 * wide / toes, wide / toes
        b.box((x - t + .25, x + t - .25), (-long * 1.05, -long * .5), (0, high * .6), .5, "ice")
        w.stone(part, o + R @ A(x, -long * 1.05, high * .22), R @ turn(x=8), (-t * .6, t * .6), (-1.0, .8), (-.8, .8), "gold", "nail", 0, 2)


def cuff(w, part, o, R, wide, deep, high):
    """a band of light between two rings of gold"""
    for z in (-high, high):
        w.stone(part, o + R @ A(0, z, 0), R, (-wide, wide), (-.75, .75), (-deep, deep), "goldlow", "goldhigh", 1.0, 1)
    w.light(part + "Glow", (255, 204, 92), o, R).slab([(-high, wide - .5, .5 - deep, deep - .5), (high, wide - .5, .5 - deep, deep - .5)], 1.0, "light")


def legs(w):
    for s, tag in ((1, "L"), (-1, "R")):
        S, E, F = A(s * 6.6, -4.6, 25.5), A(s * 7.0, -6.4, 14.0), A(s * 7.2, -7.4, 2.4)
        _, q = w.limb("LegF" + tag, S, E, (1, 0, 0), [(0, 3.7, 4.4), (12, 3.3, 3.6)], (-1.2, 5.6, 11.9), "low", "high", rim=-1)
        for b, p in zip(q, ([(-3, .4), (-1, 2), (0, 5)], [(-3, 10), (0, 8.4), (3.6, 9)])):
            veins(b, 2, 1, [[(s * x, y) for x, y in p]], (0, 1))
        w.limb("ShinF" + tag, E, F, (1, 0, 0), [(0, 3.2, 3.4), (12, 3.0, 3.1)], (.0, 3.8), "low", "high")
        w.limb("ShinF" + tag, E, F, (1, 0, 0), [(0, 3.2, 3.4), (12, 3.0, 3.1)], (8.0, 11.6), "low", "high")
        cuff(w, "ShinF" + tag, E + (F - E) * .49, along(E, F, (1, 0, 0)), 3.7, 3.9, 1.5)
        paw(w, "ShinF" + tag, A(s * 7.2, -8.0, 0), turn(z=s * 3), 4.2, 5.6, 3.8)
        # the hind legs are folded beside it: a thigh like a boulder, the foot flat before it
        P = A(s * 9.4, 7.0, 9.8)
        T = turn(z=s * 7) @ turn(y=s * 6)
        w.stone("LegH" + tag, P, T, (-3.4, 3.2), (-9.0, 7.0), (-8.0, 6.4), "low", "high", 2.6, 2)
        b = w.stone("LegH" + tag, P, T @ turn(x=8), sorted((s * 2.4, s * 4.2)), (-7.4, 5.4), (-6.0, 5.0), "low", "high", 2.0, 2, (2, 1))
        veins(b, 0, s, [[(-7, -2), (-3, 0), (-1, 3), (3, 4.6)], [(-1, 3), (2, 0), (5, -.6)]], (1, 2))
        w.limb("ShinH" + tag, A(s * 11.0, -.6, 8.0), A(s * 13.0, 3.4, 1.8), (1, 0, 0), [(0, 2.6, 2.9), (9, 2.7, 2.8)], (.2, 3.6, 7.0), "low", "high")
        paw(w, "ShinH" + tag, A(s * 13.8, 1.6, 0), turn(z=s * 26), 3.8, 6.4, 3.2)
        w.pivot.update({"LegF" + tag: S, "ShinF" + tag: E, "LegH" + tag: P + (0, 2, 0), "ShinH" + tag: A(s * 11.0, -.6, 8.0)})


def cloud(w, part, o, r, turned=0):
    """a block of cloud as the game's clouds have them: a cube with its edges taken off, light above, blue in its shade"""
    c = .7
    b, r = w.block(part, o, turn(z=turned, x=turned * .4, y=turned * .2), c), round(r / c) * c
    b.tint = w.shade(o, (0, 0, 1), -r, r, "cloudlow", "cloud")
    b.box((-r, r), (-r, r), (-r, r), 2.6 * c if r > 3 else 1.5 * c, "ice")


def mane(w):
    """a scarf of cloud, low over shoulders and breast"""
    for x, y, z, r, a in ((0, -7.6, 20.8, 4.4, 8), (5.2, -8.2, 22.4, 3.9, -14), (9.2, -5.8, 25.0, 4.0, 18), (11.4, -1.8, 27.2, 4.2, -12), (10.4, 3.2, 29.2, 3.9, 20), (5.6, 6.6, 30.4, 3.9, -16), (0, 7.8, 31.0, 4.2, 10),
                          (2.8, -11.2, 18.0, 2.2, -20), (8.6, -9.6, 20.6, 2.3, 24), (13.6, -5.0, 23.8, 2.4, -10), (14.6, 1.2, 30.4, 2.4, 14)):
        for s in (1, -1) if x else (1,):
            cloud(w, "Mane", (s * x, y, z), r, s * a)
    w.pivot["Mane"] = A(0, 0, 34)


def head(w):
    R, h = turn(x=NOD), .4
    O, w.k = HEAD, K
    at = lambda *p: O + R @ A(*p) * K                                                                        # noqa: E731
    skin = w.shade(O, R[:, 2], -6 * K, 6.4 * K, "facelow", "face", ("ice",))
    b = w.block("Head", O, R, h, skin)
    b.box((-5.6, 5.6), (-5.2, 4.8), (-5.2, 6.4), 1.2, "ice")                                                    # the skull
    b.box((-4.8, 4.8), (-9.2, -4.0), (-4.0, 5.6), .8, "ice")                                                    # the muzzle: long, almost as deep as the skull, its upper line falls by one step at a time
    m = w.block("Head", O + R @ A(0, 0, -.03), R, h, w.shade(O, -R[:, 1], 5 * K, 13 * K, "face", "muzzle"))
    m.box((-4.4, 4.4), (-13.6, -7.6), (-4.0, 4.8), .8, "ice")
    for s in (1, -1):
        b.box(sorted((s * 3.6, s * 6.4)), (-6.8, 3.2), (-5.6, 1.2), 1.2, "ice")                                  # full cheeks
    p = w.block("Head", O + R @ A(0, .03, .03), R, h, w.shade(O, R[:, 2], -4 * K, -1 * K, "liplow", "lip"))
    p.box((-4.8, 4.8), (-14.0, -6.0), (-4.0, -1.6), 0, "ice")                                                  # the edge of its upper lip is pale
    n = w.block("Head", O + R @ A(0, 0, .06), R, h, w.shade(O, R[:, 2], 1.6 * K, 4.4 * K, "noselow", "nose"))
    for s in (1, -1):                                       # two nostrils at the upper corners, no nose between them but a thin line
        n.box(sorted((s * 1.2, s * 4.0)), (-14.0, -12.4), (1.6, 4.4), .4, "ice").box(sorted((s * 2.0, s * 3.2)), (-15, -13.2), (2.4, 3.6), 0, cut=True)
        m.box(sorted((s * 2.0, s * 3.2)), (-15, -13.2), (2.4, 3.6), 0, cut=True)
    f = w.block("HeadFace", O + R @ A(.07, .08, .09), R, h)
    f.box((-3.6, 3.6), (-13.6, -13.2), (2.0, 4.0), 0, "dark").box((-1.6, 1.6), (-13.9, -13.2), (1.6, 2.0), 0, "dark").box((-.2, .2), (-14.1, -13.2), (-2.0, 1.6), 0, "dark")
    for x, y0, y1, z in ((4.0, -13.2, -4.0, -4.4), (5.0, -9.6, -6.4, -4.0), (6.56, -7.0, -6.0, -4.0), (6.56, -6.4, -4.8, -3.6), (6.56, -5.2, -3.6, -3.2), (6.56, -4.0, -2.8, -2.8)):                 # the line of its mouth ends in a faint smile
        f.box((-x, x), (y0, y1), (z, z + .4), 0, "dark")
    f.box((-2.4, 2.4), (-9.6, -1.6), (-5.6, -3.6), 0, "dark")                                                   # its throat: hidden in the jaw while that is shut
    # the lower jaw, written in the places of the head: its hinge stays where it is
    J = JAW
    y, z = (R.T @ (J - O) / K)[1:]
    j = w.block("Jaw", J, R, h, w.shade(J, R[:, 2], -3 * K, 0, "facelow", "liplow"))
    q = lambda x, a, c, *how, **more: j.box(x, (a[0] - y, a[1] - y), (c[0] - z, c[1] - z), *how, **more)         # noqa: E731
    q((-4.0, 4.0), (-13.2, -1.6), (-6.8, -4.2), .8, "ice")
    q((-3.2, 3.2), (-12.4, -1.8), (-5.8, 0), 0, cut=True)
    q((-3.2, 3.2), (-12.4, -1.8), (-6.2, -5.8), 0, "dark")
    q((3.2, 4.0), (-5.2, -1.6), (-5.4, -1.6), 0, "ice", both=True)                                              # it hangs on two arms inside of the cheeks
    w.light("JawGlow", LIGHT, J + R @ A(.05, .06, -.05), R, h).box((-2.4, 2.4), (-11.2 - y, -6.8 - y), (-5.8 - z, -5.4 - z))                                                  # light in its mouth, when it calls
    for s, tag in ((1, "L"), (-1, "R")):
        # the eye: high at the side of the head and far back; it lies in a plate that looks to the side and to the front
        T = R @ turn(z=s * 46)                              # -y of this frame is where it looks
        c = at(s * 5.0, -3.4, 3.7)
        w.block("Head", c, T, h, skin).box((-2.0, 2.0), (-1.6, 2.4), (-2.0, 2.0), .4, "ice")
        for name, got in eye(c + T @ A(0, -1.63, 0) * K, -T[:, 1], s, (255, 190, 84), (192, 122, 66), 3.1 * K, CALM, R[:, 2]).items():
            if name.endswith("Glow"):                       # the glint a hair in front of the face behind it: no two faces in one plane
                got = [dict(q, V=q["V"] - T[:, 1] * .04) for q in got]
            w.parts.setdefault("HeadFace" if name == "Head" else name, []).extend(got)
        w.stone("Head", at(s * 5.0, -3.4, 5.5), T @ turn(y=s * 3), (-1.8, 1.8), (-2.0, 1.6), (-.4, .4), "face", "brow", .4, 2, None, None, h)                                    # a soft brow, a little higher at the nose
        # small round ears, far back
        E, U = at(s * 4.7, 2.2, 6.0), R @ turn(z=s * 16) @ turn(y=s * 20)
        e = w.block("Ear" + tag, E, U, h, w.shade(E, U[:, 2], -1 * K, 2 * K, "facelow", "brow"))
        e.box((-1.2, 1.2), (-.4, .8), (-.8, 2.4), 0, "ice").box((-1.6, 1.6), (-.4, .8), (0, 2.0), 0, "ice").box((-.8, .8), (-9, 0), (0, 1.6), 0, cut=True).box((-.8, .8), (0, .4), (0, 1.6), 0, "ear")
        w.pivot["Ear" + tag] = A(s * 6.674, -6.96118, 47.37096)
    w.k = 1.0
    w.pivot.update(Head=O, Jaw=J)
    w.spot = at(0, -4, 7)


def wing(w, name, s):
    """a sheet of marble in broad blades that step back one behind the other, thickest at the bone of gold along its upper edge; two arcs of light run across all blades"""
    root, out, tip, long, broad, bend = WINGS[name]
    part, h = name + ("L" if s > 0 else "R"), .8
    o, u = A(root) * (s, 1, 1), unit(A(out) * (s, 1, 1))
    v = unit(A(0, .16, 1) - u * (A(0, .16, 1) @ u))
    R = np.stack([u, v, np.cross(u, v)], 1)
    n, top, DEG = len(long), max(long), 180 / np.pi

    def polar(X, Y):
        """how far from the root, which blade (0 = the leading one), where in it (0 = its upper side), how far below the upper edge"""
        r, a = np.maximum(np.hypot(X, Y), 1), np.degrees(np.arctan2(Y, X))
        t = (tip - bend * (1 - np.minimum(r / top, 1) ** 1.2) - a) / broad
        i = np.floor(t)
        return r, i, t - i, t * broad / DEG * r

    def blades(inset, a=0.0, z=1.0, cut=0.0):
        """the wing, `inset` smaller on all sides; a, z = only this stretch of every blade"""
        def f(X, Y, Z):
            r, i, e, d = polar(X, Y)
            L = np.select([i == k for k in range(n)], long, 0.0)
            end = L * (1 - .13 * e ** 1.5)
            return (d > inset + cut) & (d < n * broad / DEG * r - inset) & (r > 3) & (r < end * z - inset * (z == 1)) & (r > end * a)
        return f
    big = ((-12, 99), (-60, 60))
    w.block(part, o, R, h, w.shade(o, u + .4 * v, 0, top, "goldlow", "goldhigh")).cells_at(*big, (-h, h), blades(0), "ice")                                            # a thin sheet of gold is its edge
    b = w.block(part, o + R @ A(.05, .07, 0), R, h, w.shade(o, u + .4 * v, 4, top, "low", "high", aura=(255, 170, 60)))
    b.cells_at(*big, (-2 * h, 2 * h), blades(1.1), "ice")
    b.tint_at(*big, (-9, 9), lambda X, Y, Z: (lambda r, i, e, d: (e * broad / DEG * r < .9) & (i > 0) & (r > .3 * top))(*polar(X, Y)), "vein")
    def band(d0, d1, r0, r1, grow=0.0):
        """a sickle of light along the wing: d0, d1 = between which shares of its breadth, r0, r1 = between which shares of its length; its ends taper"""
        def f(X, Y, Z):
            r, i, e, d = polar(X, Y)
            wide, u = n * broad / DEG * r, np.clip((r / top - r0) / (r1 - r0), 0, 1)
            half = (d1 - d0) / 2 * wide * np.minimum(1, 3.2 * np.minimum(u, 1 - u) + .25)
            return (np.abs(d - (d0 + d1) / 2 * wide) < half + grow) & (r > r0 * top - grow) & (r < r1 * top + grow) & blades(2.6 - grow)(X, Y, Z)
        return f
    for q in ((.34, .54, .24, .84), (.67, .83, .22, .50))[:1 if n < 4 else 2]:                               # the lowest wing has only one: a second would be crumbs
        b.tint_at(*big, (-9, 9), band(*q, h * 1.05), "aura")
        for e in (1, -1):
            b.cut_at(*big, sorted((e * h, e * 9)), band(*q))
            w.light(part + "Glow", LIGHT, b.o + R @ A(.06, .08, e * .3) * h, R, h).cells_at(*big, sorted((0, e * h)), band(*q), "light")
    g = w.block(part, o + R @ A(.03, -.04, 0), R, h, w.shade(o, u + .4 * v, 0, top * .8, "goldlow", "goldhigh"))

    def bone(X, Y, Z):
        r, i, e, d = polar(X, Y)
        return (r < .84 * top) & (d > .3) & (d < np.interp(r, (0, .3 * top, .84 * top), (6.4, 5.0, 1.6)))
    g.cells_at(*big, (-3 * h, 3 * h), bone, "ice")
    g.box((-3, 5), (-3.6, 3.6), (-3 * h, 3 * h), 1.6, "ice")
    w.pivot[part] = o
    q = np.radians(tip)
    w.tips = {**getattr(w, "tips", {}), part: o + R @ A(np.cos(q), np.sin(q), 0) * top * .94}


def build():
    w = Statue(TONES, H)
    body(w)
    legs(w)
    mane(w)
    head(w)
    for name in WINGS:
        for s in (1, -1):
            wing(w, name, s)
    sign.ring(w, "Halo", "HaloGlow", HALO, np.eye(3), 15.0)
    w.pivot["Halo"] = HALO
    return w


if __name__ == "__main__":
    w = build()
    new = {n + t: ("Body", "part", "flap") for n in ("Wing2", "Wing3") for t in "LR"}
    new.update({n + t + "Glow": (n + t, "glow", "glow") for n in ("Wing2", "Wing3", "ShinF") for t in "LR"})
    new.update(Mane=("Body", "part", "follow"), Jaw=("Head", "part", "snap"), JawGlow=("Jaw", "glow", "glow"), BodyMidGlow=("Body", "glow", "glow"), BodyHighGlow=("Body", "glow", "glow"))
    save(w, PID, STUDS, (0, 5, 20), new, dict(WingL=w.tips["WingL"], WingR=w.tips["WingR"], Halo=HALO, Heart=A(0, -9, 25), Head=w.spot), on={"EyeL": "Head", "EyeR": "Head"}, middle=1.01275)                                                     # the middle of the body before its head grew: the film turns these hinges
