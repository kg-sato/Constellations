"""The round family (Day 11, fat and cute; see tools/art/chunk.py): WindBunny, MoonRabbit, StarHamster, CloudSlime,
AlienJelly, OrbitDrone, CraterGolem, GalaxyShark."""
import math

import numpy as np

from chunk import *          # noqa: F401,F403
from petkit import species

# eyes for faces wider than a head block (a dome, a drop): the same drawing as chunk.EYE, 7 x 8 cells
EYE_L = [".#####.",
         "#WWW###",
         "#WWW###",
         "#WWW###",
         "#######",
         "#######",
         "####ww#",
         ".#####."]


def s_torus(c, R, r, rz=None):
    """a level ring: centre c, ring radius R, half width r, half height rz. Its axis is vertical, so it may spin"""
    rz = rz or r
    return s_fn((c[0] - R - r, c[1] - R - r, c[2] - rz), (c[0] + R + r, c[1] + R + r, c[2] + rz),
                lambda X, Y, Z: (np.abs(np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2) - R) <= r) & (np.abs(Z - c[2]) <= rz))


def s_moon(c, R, r, up, t):
    """a crescent in the x-z plane, points up: a disc of radius R less a disc of radius r moved up by `up`; t = half
    thickness. The points are cut off blunt, 2 cubes wide"""
    return s_fn((c[0] - R, c[1] - t, c[2] - R), (c[0] + R, c[1] + t, c[2] + R),
                lambda X, Y, Z: ((X - c[0]) ** 2 + (Z - c[2]) ** 2 <= R * R) & (np.abs(Y - c[1]) <= t) & (Z <= c[2] + 0.5 * R)
                & ((X - c[0]) ** 2 + (Z - c[2] - up) ** 2 > r * r))


def s_slab(pts, x, t, axis="x"):
    """a flat fin: the convex outline pts [(u, v)], 2 t thick around x. axis x: (u, v) = (y, z); axis z: (x, y)"""
    us, vs = [q[0] for q in pts], [q[1] for q in pts]
    area = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))

    def fn(X, Y, Z):
        U, V, W = (Y, Z, X) if axis == "x" else (X, Y, Z)
        m = np.abs(W - x) <= t
        for i in range(len(pts)):
            (a, b), (c, d) = pts[i - 1], pts[i]
            m = m & (((c - a) * (V - b) - (d - b) * (U - a)) * area >= 0)
        return m
    if axis == "x":
        return s_fn((x - t, min(us), min(vs)), (x + t, max(us), max(vs)), fn)
    return s_fn((min(us), min(vs), x - t), (max(us), max(vs), x + t), fn)


def s_dome(c, r, z0):
    """a dome with a squarish plan, so its sides carry a face and studs: straight from z0 to c[2], then round to the top"""
    return s_fn((c[0] - r[0], c[1] - r[1], z0), (c[0] + r[0], c[1] + r[1], c[2] + r[2]),
                lambda X, Y, Z: (((X - c[0]) / r[0]) ** 4 + ((Y - c[1]) / r[1]) ** 4
                                 + (np.maximum(Z - c[2], 0) / r[2]) ** 2.3 <= 1) & (Z >= z0))


def s_drop(rx, ry, z0, z1, z2, tip=0.17):
    """a drop: straight squarish sides from z0 to z1, then an S-shaped slope to a round tip (tip = its share of the width)"""
    def fn(X, Y, Z):
        u = np.clip((Z - z1) / (z2 - z1), 0, 1)
        k = tip + (1 - tip) * (0.5 + 0.5 * np.cos(math.pi * u))
        k = k * (1 - 0.25 * np.clip((z0 + 0.3 - Z) / 0.3, 0, 1) ** 2)
        n = 4 - 2 * u
        return (np.abs(X / (rx * k)) ** n + np.abs(Y / (ry * k)) ** n <= 1) & (Z >= z0) & (Z <= z2)
    return s_fn((-rx, -ry, z0), (rx, ry, z2), fn)


def move(src, dst, shape, pal):
    """the cells of src inside shape go to the sculpt dst (a glowing tip)"""
    sl, m = src._raster(shape)
    m = m & (src.g[sl] > 0)
    dst.g[sl][m] = dst._k(pal)
    src.g[sl][m] = 0


def glow(p, parent, rgb, n=""):
    return sculpt(p, p.glowp(parent, rgb, n), ao=0.0, studs="")


def turns(p, name):
    """mesh the part <name> and its Glow piece now, on their own. They turn all the way round their own axis, so the faces
    a neighbour covers at rest (emit_all drops those) do come into view. Half a cube up: no level face of theirs then
    lies in the plane of a body step, which would flicker. Call it last"""
    v, g = (p.__dict__["_sculpts"].pop(n) for n in (name, name + "Glow"))
    v.g[g.g > 0] = 0
    v._mesh(None, g.g > 0)
    g._mesh(None, v.g > 0)
    for w in (v, g):
        for q in w.part.verts:
            q.z += w.s / 2


# ------------------------------------------------------------------------------------------------ rabbits

@species
def WindBunny():
    """A mint ball of a bunny, crouched: big haunches, flat feet, thick upright ears, a cotton tail, wind marks."""
    p = chunk_pet("WindBunny", grow=1.0, P=(176, 246, 208), rune=(64, 186, 204), inner=(255, 160, 184), nose=(240, 110, 140))
    v = torso(p, (0, 0.2, 0.68), (0.62, 0.62, 0.52), belly="S", rnd=0.36, fat=1)
    for s in p.sides():
        v.box((0.5, 0.36, 0.5), (0.24, 0.42, 0.4), "P", rnd=0.2, stud=True)                   # haunch
        post_leg(p, s, "F", 0.3, -0.36, 0.34, 0.17, foot="S", knee=False)
        L = post_leg(p, s, "H", 0.5, 0.4, 0.2, 0.17, knee=False, toes=False)
        L.box((0.5, 0.06, 0.1), (0.19, 0.5, 0.1), "S", rnd=0.05)                              # long flat hind foot
        for dx in (-0.07, 0.07):
            L.cut(s_box((0.5 + dx, -0.46, 0.06), (0.028, 0.08, 0.08)))
    v.stamp_sides(["...rrrrrr.",
                   "...rrrrrr.",
                   "..........",
                   "rrrrrrrr..",
                   "rrrrrrrr..",
                   "..........",
                   "....rrrrrr",
                   "....rrrrrr"], 0.36, 0.56, pal={"r": "rune"})                               # three gusts
    h = head(p, (0, -0.38, 1.34), (0.63, 0.52, 0.5), rnd=0.3, cheeks=2)
    face(p, 0.36, 1.4, blush="blush")
    muzzle(h, (0, -0.94, 1.15), (0.24, 0.13, 0.15), "S", nose="nose", nose_w=0.5)
    for s in p.sides():
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.3, -0.3, 1.76)))
        e.box((0.3, -0.3, 2.06), (0.17, 0.14, 0.36), "P", rnd=0.08)
        e.box((0.32, -0.3, 2.16), (0.21, 0.15, 0.28), "P", rnd=0.13)
        e.paint(s_box((0.32, -0.48, 2.1), (0.11, 0.1, 0.26), rnd=0.05), "inner")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.78, 0.8)))
    t.ell((0, 0.94, 0.84), (0.27, 0.23, 0.26), "S")
    return p


@species
def MoonRabbit():
    """A pale rabbit sitting up: blue ear tips, paws and scarf, a moon on its brow, the thick golden crescent over the
    ears (it turns on its own axis, so it stays clear of them)."""
    A = SPEC["MoonRabbit"][5]
    p = chunk_pet("MoonRabbit", grow=1.0, gold=(255, 200, 70), S2=(112, 152, 244), S3=(190, 212, 255), nose=(255, 130, 160),
                  belly=(255, 255, 255))
    v = torso(p, (0, 0.14, 0.74), (0.6, 0.54, 0.6), belly="S3", rnd=0.32, fat=1)
    for s in p.sides():
        v.box((0.54, 0.28, 0.46), (0.24, 0.42, 0.4), "P", rnd=0.2, stud=True)                 # haunch
        post_leg(p, s, "F", 0.23, -0.36, 0.72, 0.17, foot="S2", knee=False, foot_h=0.17)
        L = post_leg(p, s, "H", 0.56, 0.3, 0.2, 0.17, knee=False, toes=False)
        L.box((0.56, -0.08, 0.1), (0.19, 0.44, 0.1), "S2", rnd=0.05)
        for dx in (-0.07, 0.07):
            L.cut(s_box((0.56 + dx, -0.54, 0.06), (0.028, 0.08, 0.08)))
    v.box((0, 0.02, 1.16), (0.62, 0.56, 0.13), "S2", rnd=0.13)                                # scarf
    v.box((0, -0.54, 1.08), (0.17, 0.1, 0.17), "gold", rnd=0.08)                              # brooch
    glow(p, "Body", A).box((0, -0.64, 1.08), (0.09, 0.06, 0.09), "A")
    h = head(p, (0, -0.14, 1.68), (0.64, 0.54, 0.48), rnd=0.3, cheeks=2)
    face(p, 0.37, 1.73, blush="blush")
    h.stamp(["..GGG", ".GG..", "GG...", "GG...", ".GG..", "..GGG"], 0, 1.98, pal={"G": "A"}, into=glow(p, "Head", A))
    muzzle(h, (0, -0.72, 1.48), (0.24, 0.13, 0.15), "belly", nose="nose", nose_w=0.45)
    for s in p.sides():
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.4, -0.08, 2.06)))
        e.box((0.39, -0.08, 2.2), (0.17, 0.14, 0.22), "P", rnd=0.05)                          # base, middle, tip
        e.box((0.45, -0.08, 2.4), (0.2, 0.15, 0.2), "P", rnd=0.08)
        e.box((0.5, -0.08, 2.6), (0.15, 0.14, 0.14), "S2", rnd=0.08)
        e.paint(s_box((0.41, -0.24, 2.28), (0.085, 0.08, 0.2)), "S")
    c = (0, -0.08, 2.86)
    sculpt(p, p.part("Halo", motion="float", pivot=c)).add(s_moon(c, 0.36, 0.25, 0.2, 0.14), "gold")
    glow(p, "Halo", A).add(s_moon((0, -0.08, 2.81), 0.23, 0.22, 0.17, 0.2), "A")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.66, 0.56)))
    t.ell((0, 0.78, 0.6), (0.24, 0.16, 0.24), "S")
    glow(p, "Tail", (226, 236, 255)).ell((0, 0.88, 0.62), (0.17, 0.17, 0.17), "belly")
    turns(p, "Halo")
    return p


# ------------------------------------------------------------------------------------------------ hamster

@species
def StarHamster():
    """Almost a ball: a golden hamster with full cheeks in an open white space helmet, jetpack on its back. The gold neck
    ring is round and level because it spins."""
    A = SPEC["StarHamster"][5]
    p = chunk_pet("StarHamster", grow=1.0, suit=(240, 244, 252), stripe=(84, 150, 236), titan=(84, 96, 124), pink=(255, 160, 164),
                  gold=(255, 206, 70), tooth=(255, 255, 255), nose=(236, 104, 120), w=(80, 70, 92))
    v = torso(p, (0, 0.12, 0.7), (0.68, 0.62, 0.58), belly="S", rnd=0.36, fat=2, motion="hover")
    for s in p.sides():
        L = post_leg(p, s, "H", 0.36, -0.1, 0.24, 0.16, "pink", knee=False, toes=False)
        L.box((0.36, -0.42, 0.1), (0.2, 0.28, 0.1), "pink", rnd=0.05)
        for dx in (-0.07, 0.07):
            L.cut(s_box((0.36 + dx, -0.72, 0.08), (0.028, 0.08, 0.09)))
        f = sculpt(p, p.part("LegFL" if s > 0 else "LegFR", parent="Body", motion="leg", pivot=(0.56, -0.36, 0.92)))
        f.part.ball = 0.01
        f.box((0.56, -0.44, 0.82), (0.15, 0.2, 0.17), "P", rnd=0.08)                          # arm
        f.box((0.48, -0.6, 0.74), (0.12, 0.1, 0.11), "pink", rnd=0.05)                        # paw
    h = head(p, (0, -0.14, 1.6), (0.64, 0.56, 0.5), rnd=0.32, cheeks=0)
    for s in p.sides():
        h.box((0.43, -0.52, 1.33), (0.29, 0.24, 0.185), "S", rnd=0.14)                         # full cheeks
    face(p, 0.34, 1.76)
    for s in (1, -1):
        h.stamp(["bbbb", "bbbb"], s * 0.46, 1.38, pal={"b": "blush"})
    h.box((0, -0.62, 1.3), (0.2, 0.14, 0.14), "S", rnd=0.04)                                  # chin
    muzzle(h, (0, -0.76, 1.44), (0.2, 0.12, 0.14), "S", nose="nose", nose_w=0.5)
    # helmet: a shell over the top, sides and back with a blue rim
    H = s_box((0, -0.06, 1.62), (0.76, 0.6, 0.6), rnd=0.36)
    rim, hole = s_box((0, -0.28, 1.62), (0.84, 0.11, 0.62), rnd=0.02), s_box((0, 0, 1.56), (0.64, 2, 0.5), rnd=0.2)
    edge = s_box((0, 0, 1.62), (0.84, 2, 0.62), rnd=0.3)                                        # its round corners
    h.add(s_all(rim, edge, s_fn((-1, -2, 1.1), (1, 2, 3), lambda X, Y, Z: ~hole[2](X, Y, Z))), "stripe")
    h.add(s_all(H, s_fn((-2, -0.36, 0), (2, 2, 4), lambda X, Y, Z: Y > -0.36)), "suit", keep=True, stud=True)
    for s in p.sides():
        h.box((0.46, -0.26, 2.26), (0.21, 0.13, 0.21), "P", rnd=0.12)                            # ears through the helmet
        h.paint(s_box((0.46, -0.42, 2.3), (0.11, 0.08, 0.11), rnd=0.05), "pink")
    r = sculpt(p, p.part("Ring", parent="Head", motion="spin", pivot=(0, 0.02, 1.14)))
    r.add(s_torus((0, 0.02, 1.14), 0.76, 0.13, 0.085), "gold")
    RG = glow(p, "Ring", A)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        RG.box((0.88 * math.cos(a), 0.02 + 0.88 * math.sin(a), 1.14), (0.07, 0.07, 0.06), "A")
    j = sculpt(p, p.part("Jetpack", motion="thrust", pivot=(0, 0.72, 0.8)))
    j.box((0, 0.87, 0.78), (0.42, 0.17, 0.34), "suit", rnd=0.1, stud=True)
    JG = glow(p, "Jetpack", A)
    for s in p.sides():
        j.box((0.36, 0.98, 0.8), (0.17, 0.17, 0.36), "titan", rnd=0.1)                        # tank
        j.box((0.36, 0.98, 1.1), (0.18, 0.18, 0.09), "stripe", rnd=0.06)
        JG.box((0.36, 0.98, 0.36), (0.12, 0.12, 0.12), "A", rnd=0.04)                         # flame
        JG.box((0.36, 0.98, 0.2), (0.07, 0.07, 0.08), "A")
    j.stamp(["...y...", "...y...", "yyyyyyy", ".yyyyy.", ".yyyyy.", ".yy.yy."], 0, 0.82, pal={"y": "gold"}, side="back",
            into=glow(p, "Jetpack", (255, 220, 90), "2"))
    turns(p, "Ring")
    return p


# ------------------------------------------------------------------------------------------------ slime, jelly, drone

@species
def CloudSlime():
    """A fat drop of jelly with a big happy face on its own cloud; a star hairpin, two small clouds beside it."""
    p = chunk_pet("CloudSlime", grow=1.0, L=(206, 160, 255), S2=(196, 228, 255), star=(255, 210, 60), P=(255, 158, 214),
                  gloss=(255, 226, 244), tongue=(255, 120, 150), eye=(52, 28, 66), mouth=(110, 36, 84), blush=(255, 92, 150))
    v = sculpt(p, p.part("Body", motion="squish"), studs="ts")
    for i in range(8):                                                                        # the cloud
        a = math.radians(45 * i)
        v.box((0.84 * math.cos(a), 0.76 * math.sin(a), 0.26), (0.34, 0.34, 0.26), "S2", rnd=0.2)
    v.box((0, 0, 0.26), (0.8, 0.7, 0.24), "S2", rnd=0.1)
    v.paint(s_fn((-2, -2, -1), (2, 2, 0.2), lambda X, Y, Z: Z < 0.2), "S")                    # blue underside
    v.add(s_drop(0.9, 0.82, 0.45, 1.3, 2.2), "P", stud=True)                                  # the drop
    v.box((0.08, 0, 2.24), (0.17, 0.15, 0.1), "P", rnd=0.07)                                # curled tip
    v.paint(s_fn((-1, -1, 0.4), (1, 1, 0.84), lambda X, Y, Z: Z < 0.74), "L", only="P")
    v.stamp(["gg..", "ggg.", "ggg.", ".gg."], -0.44, 1.64, pal={"g": "gloss"})
    face(p, 0.45, 1.2, EYE_L, blush="blush", parent="Body")
    v.stamp(["mmmmmmmm", "mmppppmm", ".mppppm.", "..mmmm.."], 0, 1.03, pal={"p": "tongue"})
    C = p.part("Crown", motion="bob", pivot=(0.48, -0.62, 1.74))
    C.prism(star_pts(5, 0.36, 0.2), 0.24, (0.48, -0.62, 1.74), rot=(0, 14, 0), pal="star", axis="y", bev=0.03)
    for s in p.sides():                                                                       # they turn on their own axis
        f = sculpt(p, p.part("PuffL" if s > 0 else "PuffR", motion="orbit", pivot=(1.3, 0.0, 1.6)))
        f.box((1.3, 0, 1.55), (0.32, 0.3, 0.19), "S2", rnd=0.15)
        f.ell((1.3, 0, 1.72), (0.24, 0.24, 0.22), "A")
        f.paint(s_fn((1, -1, 1), (2, 1, 1.46), lambda X, Y, Z: Z < 1.46), "S")
    return p


@species
def AlienJelly():
    """A fat lime dome with a big cute face, a glowing brow gem, a frilled brim over a cyan light band, six short thick
    tentacles with a wave in them and the glowing core between them."""
    Sc = SPEC["AlienJelly"][4]
    p = chunk_pet("AlienJelly", grow=1.0, L2=(206, 255, 150), D=(84, 190, 60), T2=(84, 236, 176), P=(134, 240, 76),
                  mouth=(30, 84, 50), tongue=(255, 130, 150), eye=(20, 34, 40))
    v = sculpt(p, p.part("Body", motion="pulse"), studs="ts")
    BG = glow(p, "Body", Sc)
    v.add(s_dome((0, 0, 1.52), (0.93, 0.88, 0.8), 1.0), "P", stud=True)              # the dome
    for k in range(12):                                                                       # frilled brim
        a = math.radians(15 + 30 * k)
        r = 0.82 / (math.cos(a) ** 4 + math.sin(a) ** 4) ** 0.25
        v.box((r * math.cos(a), 0.95 * r * math.sin(a), 1.04), (0.25, 0.25, 0.15), "L2", rnd=0.12)
    v.box((0, 0, 1.04), (0.8, 0.76, 0.12), "L2", rnd=0.05)
    BG.box((0, 0, 0.87), (0.78, 0.74, 0.06), "S", rnd=0.05)                                   # light band
    for x, y, r in ((0.42, 0.3, 0.17), (-0.3, 0.42, 0.14), (-0.5, -0.16, 0.12), (0.14, -0.2, 0.1)):
        v.paint(s_ell((x, y, 2.2), (r, r, 0.4)), "A")                                         # white spots
    v.stamp_sides(["..AAA.....", ".AAAAA....", ".AAAAA..AA", "..AAA...AA"], 0.14, 1.66, pal={"A": "A"})
    face(p, 0.45, 1.62, EYE_L, blush="blush", parent="Body")
    v.stamp(["mmmmmmmm", "mmppppmm", ".mppppm.", "..mmmm.."], 0, 1.43, pal={"p": "tongue"})
    v.stamp([".GG.", "GGGG", "GGGG", ".GG."], 0, 2.02, pal={"G": "S"}, into=BG)               # third eye
    c = sculpt(p, p.part("Core", motion="spin", pivot=(0, 0, 0.6)))
    c.add(s_torus((0, 0, 0.76), 0.26, 0.12, 0.08), "D")
    glow(p, "Core", Sc).ell((0, 0, 0.52), (0.3, 0.3, 0.28), "S")
    for k in range(6):
        a = math.radians(60 * k)
        t = sculpt(p, p.part("Tentacle%d" % (k + 1), motion="wave", pivot=(0.64 * math.cos(a), 0.6 * math.sin(a), 0.86)))
        for r, z, w, h_, c_ in ((0.64, 0.68, 0.19, 0.24, "S"), (0.68, 0.38, 0.2, 0.14, "T2"), (0.82, 0.14, 0.2, 0.14, "P")):
            t.box((r * math.cos(a), 0.95 * r * math.sin(a), z), (w, w, h_), c_, rnd=0.08)     # the tip curls outwards
    turns(p, "Core")
    return p


@species
def OrbitDrone():
    """A chubby round robot: white shell, a big dark screen with a happy cyan face, a short beacon, two fat thruster pods
    and the level orbit ring with its four nodes."""
    Sc = SPEC["OrbitDrone"][4]
    p = chunk_pet("OrbitDrone", grow=1.0, panel=(206, 216, 238), screen=(24, 34, 62))
    v = torso(p, (0, 0, 1.28), (0.84, 0.76, 0.7), rnd=0.42, fat=0, motion="hover")
    BG = glow(p, "Body", Sc)
    v.box((0, 0, 1.96), (0.46, 0.42, 0.08), "panel", rnd=0.05, stud=True)                      # crown plate
    v.box((0, 0, 2.08), (0.13, 0.13, 0.1), "A", rnd=0.03)
    BG.box((0, 0, 2.3), (0.21, 0.21, 0.18), "S", rnd=0.11)                                      # beacon
    v.box((0, 0, 0.56), (0.5, 0.46, 0.16), "A", rnd=0.1)                                      # lower hull
    BG.box((0, 0, 0.36), (0.32, 0.32, 0.1), "S", rnd=0.07)                                    # under-jet
    v.box((0, -0.68, 1.34), (0.7, 0.14, 0.5), "A", rnd=0.13)                                # screen frame
    v.box((0, -0.76, 1.34), (0.6, 0.1, 0.4), "screen", rnd=0.09)
    eye = ["GGGGG", "GWWGG", "GWWGG", "GGGGG", "GGGGG", "GGGGG"]                              # EYE_BOX, lit
    face_on(p, "Body", eye, 0.31, 1.42, glow=Sc, same=True)
    for s in (1, -1):
        v.stamp(["bbbb", "bbbb"], s * 0.36, 1.12, pal={"b": "blush"}, into=sculpt(p, "BodyFace"), grow=1)
    v.stamp(["G....G", "GGGGGG", ".GGGG."], 0, 1.18, pal={"G": "S"}, into=BG)
    r = sculpt(p, p.part("Ring", motion="spin", pivot=(0, 0, 0.72)))
    r.add(s_torus((0, 0, 0.72), 0.94, 0.12, 0.085), "A")
    glow(p, "Ring", Sc).add(s_torus((0, 0, 0.72), 1.08, 0.055, 0.06), "S")
    for k in range(4):
        a = math.radians(45 + 90 * k)
        r.box((1.0 * math.cos(a), 1.0 * math.sin(a), 0.72), (0.17, 0.17, 0.15), "P", rnd=0.08)
    for s in p.sides():
        nm = "ThrusterL" if s > 0 else "ThrusterR"
        t = sculpt(p, p.part(nm, motion="swivel", pivot=(1.0, 0, 1.42)))
        t.box((0.94, 0, 1.46), (0.13, 0.16, 0.14), "A")                                       # arm
        t.box((1.1, 0, 1.46), (0.24, 0.26, 0.3), "P", rnd=0.13)                               # pod
        t.box((1.1, 0, 1.18), (0.2, 0.22, 0.1), "A", rnd=0.06)                                # nozzle
        TG = glow(p, nm, Sc)
        TG.box((1.1, 0, 1.04), (0.14, 0.15, 0.07), "S", rnd=0.04)                             # jet
        TG.box((1.32, 0, 1.5), (0.06, 0.12, 0.12), "S", rnd=0.04)
    turns(p, "Ring")
    return p


# ------------------------------------------------------------------------------------------------ golem

@species
def CraterGolem():
    """A huge gorilla-like rock baby: massive arms down to the knuckles, a big low head between the shoulders, glowing
    cracks, the crystal core on its chest, the ice crown, craters on its back."""
    A = SPEC["CraterGolem"][5]
    p = chunk_pet("CraterGolem", grow=1.0, P2=(116, 116, 136), dark=(54, 60, 86), ice=(206, 240, 255), silver=(196, 198, 214),
                  muz=(192, 194, 212), tooth=(255, 255, 255), nose=(54, 60, 86))
    v = torso(p, (0, 0.14, 1.2), (0.75, 0.57, 0.64), rnd=0.26, fat=0)
    for s in p.sides():
        post_leg(p, s, "", 0.36, 0.24, 0.62, 0.27, "P2", foot="dark", knee=False, ry=0.3, foot_h=0.2)
    v.paint(s_box((0, 0.5, 1.6), (0.5, 0.4, 0.44), rnd=0.1), "silver", only="P")              # silver back
    for x, z, r in ((-0.3, 1.5, 0.17), (0.28, 1.14, 0.14)):                                  # craters
        v.paint(s_ell((x, 0.72, z), (r + 0.07, 0.4, r + 0.07)), "P2")
        v.cut(s_ell((x, 0.74, z), (r, 0.13, r)))
    v.paint(s_box((0, -0.5, 0.98), (0.36, 0.3, 0.34), rnd=0.12), "dark", only="P")
    core = (0, -0.46, 0.98)

    def gem(w, h, d):
        return s_fn((-w, core[1] - d, core[2] - h), (w, core[1] + d, core[2] + h),
                    lambda X, Y, Z: (np.abs(X) / w + np.abs(Z - core[2]) / h <= 1) & (np.abs(Y - core[1]) <= d))
    sculpt(p, p.part("Core", motion="pulse", pivot=core)).add(gem(0.34, 0.4, 0.09), "S")
    glow(p, "Core", A).add(gem(0.23, 0.28, 0.15), "A")
    BG = glow(p, "Body", A)
    v.stamp(["GG..................GG", "GGG................GGG", ".GGG..............GGG.", "...GG............GG..."], 0, 0.86,
            pal={"G": "A"}, into=BG)                                                          # cracks from the core
    h = head(p, (0, -0.44, 1.86), (0.62, 0.48, 0.5), rnd=0.22, cheeks=1)
    face(p, 0.405, 1.93, [".####.", "#WW###", "#WW###", "######", "###GG#", "###GG#", ".####."], glow=A)
    h.box((0, -0.9, 2.18), (0.54, 0.12, 0.08), "P2", rnd=0.05)                                  # brow
    muzzle(h, (0, -0.98, 1.58), (0.33, 0.13, 0.18), "muz", nose="nose", nose_w=0.3, mouth=False)
    h.stamp([".tt....tt.", ".tt....tt.", "mmmmmmmmmm"], 0, 1.52, pal={"t": "tooth", "m": "mouth"}, into=sculpt(p, "HeadFace"), grow=1)
    Cr = sculpt(p, p.part("Crown", parent="Head", motion="float", pivot=(0, -0.4, 2.36)))
    for x, y, hh, w in ((0, -0.4, 0.42, 0.17), (0.3, -0.4, 0.26, 0.15), (-0.3, -0.4, 0.26, 0.15), (0, -0.1, 0.24, 0.15)):
        Cr.box((x, y, 2.32 + hh / 2), (w, w, hh / 2), "ice", taper=(0.5, 0.5))
    for s in p.sides():
        nm = "ArmL" if s > 0 else "ArmR"
        a = sculpt(p, p.part(nm, motion="pound", pivot=(0.86, 0.02, 1.6)), studs="ts")
        a.box((1.0, 0.0, 1.4), (0.27, 0.38, 0.46), "P", rnd=0.17, stud=True)                  # shoulder and upper arm
        a.box((1.01, 0.0, 1.86), (0.24, 0.28, 0.07), "S", rnd=0.05, stud=True)                 # blue shoulder plate
        a.box((1.03, -0.02, 2.0), (0.14, 0.14, 0.13), "ice", taper=(0.5, 0.5))
        a.box((1.04, -0.14, 0.5), (0.32, 0.42, 0.5), "P", rnd=0.14, stud=True)                 # forearm and fist
        a.box((1.04, -0.16, 0.12), (0.33, 0.45, 0.12), "dark", rnd=0.06)
        for dx in (-0.12, 0.12):
            a.cut(s_box((1.04 + dx, -0.62, 0.1), (0.028, 0.08, 0.14)))
        AG = glow(p, nm, A)                                                                   # glowing cracks
        a.stamp(["GG.......", "GGG......", ".GG......", ".GGG.....", "..GGGGG..", "....GGGG.", "......GG.", "......GGG",
                 ".......GG"], s * 1.04, 0.6, pal={"G": "A"}, into=AG, mirror=s < 0)
        a.stamp([".......GG", "......GGG", ".....GGG.", "..GGGGG..", ".GGGG....", ".GG......", "GGG......", "GG......."], 0.04, 1.36,
                pal={"G": "A"}, into=AG, side="left" if s > 0 else "right", mirror=s < 0)
    turns(p, "Core")
    return p


# ------------------------------------------------------------------------------------------------ shark

@species
def GalaxyShark():
    """A short fat shark: blunt head with big eyes over a wide grin of chunky teeth, small thick fins with glowing tips,
    three gill slits, stars on its back."""
    Sc = SPEC["GalaxyShark"][4]
    p = chunk_pet("GalaxyShark", grow=1.1, belly=(232, 222, 250), D=(74, 38, 150), gum=(150, 36, 104), star=(255, 255, 255),
                  tooth=(255, 255, 255), P=(116, 66, 206))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    BG = glow(p, "Body", Sc)
    v.box((0, 0.2, 1.04), (0.74, 0.74, 0.7), "P", rnd=0.24, stud=True)
    v.box((0, 0.94, 1.06), (0.54, 0.42, 0.5), "P", rnd=0.22, stud=True)
    v.paint(s_fn((-1, -1, 0), (1, 2, 0.8), lambda X, Y, Z: Z < 0.74 + 0.12 * np.maximum(Y - 0.5, 0)), "belly")
    v.paint(s_fn((-1, -1, 1.3), (1, 2, 1.8), lambda X, Y, Z: Z > 1.54 - 0.2 * np.maximum(Y - 0.6, 0)), "D")
    dors = s_slab([(-0.05, 1.5), (0.75, 1.5), (0.8, 2.18), (0.48, 2.22)], 0, 0.165)
    v.add(dors, "D")
    move(v, BG, s_all(dors, s_fn((-1, -1, 1.98), (1, 2, 3), lambda X, Y, Z: Z > 1.98)), "A")
    v.stamp_sides(["GG.GG.GG"] * 6, -0.18, 1.06, pal={"G": "A"}, into=BG)                     # gills
    v.stamp_sides(["..s........", ".sss.......", "..s......s.", "........sss", ".........s."], 0.52, 1.24, pal={"s": "star"})
    v.stamp([".s......", "sss.....", ".s......", "........", "......s.", ".....sss", "......s."], 0, -0.1, pal={"s": "star"}, side="top")
    h = head(p, (0, -0.76, 1.18), (0.78, 0.56, 0.62), rnd=0.26, cheeks=0)
    h.paint(s_fn((-1, -2, 1.4), (1, 0, 1.9), lambda X, Y, Z: Z > 1.62), "D")
    face(p, 0.5, 1.42, EYE_L)
    h.box((0, -1.3, 1.1), (0.62, 0.17, 0.11), "P", rnd=0.08)                                  # snout, over the grin
    h.cut(s_fn((-1, -2, 0), (1, 0.2, 0.92), lambda X, Y, Z: Z < 0.6))
    h.paint(s_fn((-1, -2, 0.5), (1, 0.2, 1.0), lambda X, Y, Z: Z < 0.99), "gum")
    F = sculpt(p, p.face("Head"))
    for x in (-0.4125, -0.1375, 0.1375, 0.4125):                                              # upper teeth, all round
        F.box((x, -1.38, 0.87), (0.0825, 0.08, 0.12), "tooth")
    for s in p.sides():
        for y in (-1.1275, -0.8525, -0.5775):
            F.box((0.8, y, 0.87), (0.05, 0.0825, 0.12), "tooth")
        h.paint(s_box((0.76, -0.4, 1.02), (0.1, 0.06, 0.11)), "gum")                          # the grin turns up at its end
    j = sculpt(p, p.part("Jaw", parent="Head", motion="snap", pivot=(0, -0.4, 0.66)))
    j.box((0, -0.78, 0.53), (0.74, 0.6, 0.18), "belly", rnd=0.16)
    j.paint(s_box((0, -0.74, 0.7), (0.6, 0.5, 0.05)), "gum")                                  # seen when the jaw drops
    JF = sculpt(p, p.face("Jaw"))
    for x in (-0.275, 0, 0.275):                                                              # lower teeth in the gaps
        JF.box((x, -1.34, 0.74), (0.055, 0.05, 0.08), "tooth")
    for s in p.sides():
        nm = "FinL" if s > 0 else "FinR"
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.66, 0.0, 0.7)))
        with p.at((0.66, 0.0, 0.7), (0, 24, 0)):
            fin = s_slab([(-0.1, -0.28), (0.3, -0.2), (0.74, 0.22), (0.66, 0.4), (-0.1, 0.3)], 0, 0.11, "z")
            f.add(fin, "P")
            move(f, glow(p, nm, Sc), s_all(fin, s_fn((0.5, -1, -1), (2, 1, 1), lambda X, Y, Z: X > 0.52)), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 1.24, 1.06)))
    TG = glow(p, "Tail", Sc)
    t.box((0, 1.36, 1.08), (0.3, 0.24, 0.28), "P", rnd=0.12)
    up = s_slab([(1.36, 0.95), (1.8, 0.95), (2.1, 1.86), (1.78, 1.92)], 0, 0.165)
    dn = s_slab([(1.36, 1.2), (1.8, 1.2), (2.0, 0.5), (1.7, 0.44)], 0, 0.165)
    t.add(up, "D").add(dn, "D")
    move(t, TG, s_all(up, s_fn((-1, 1, 1.62), (1, 3, 3), lambda X, Y, Z: Z > 1.62)), "A")
    move(t, TG, s_all(dn, s_fn((-1, 1, 0), (1, 3, 0.64), lambda X, Y, Z: Z < 0.66)), "A")
    return p
