"""The winged pets (Day 11, fat and cute; see tools/art/chunk.py): GoldenRobin, RainbowPegasus, ThunderOwl, LightningGriffin,
StormDragon, StarlightPhoenix, NebulaDragon.

A raised wing is a thick plate that faces the front, drawn from 2D shapes (x outwards, z up). It is set back by one cube
at every fourth cube outwards, so it sweeps back a little and its broad faces still carry studs."""
import math

import numpy as np

from chunk import *          # noqa: F401,F403

RAINBOW = [(255, 110, 140), (255, 170, 80), (255, 226, 90), (120, 226, 140), (100, 190, 255), (180, 136, 255)]


# ------------------------------------------------------------------------------------------------ wing helpers
# A 2D shape is (lo, hi, fn): its box and a test fn(X, Z) in the x-z plane.

def finger(a, b, ra, rb=None):
    """2D tapered capsule from a to b"""
    rb = ra if rb is None else rb
    dx, dz = b[0] - a[0], b[1] - a[1]
    L2, m = max(dx * dx + dz * dz, 1e-9), max(ra, rb)

    def fn(X, Z):
        t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / L2, 0.0, 1.0)
        return (X - a[0] - t * dx) ** 2 + (Z - a[1] - t * dz) ** 2 <= (ra + (rb - ra) * t) ** 2
    return ((min(a[0], b[0]) - m, min(a[1], b[1]) - m), (max(a[0], b[0]) + m, max(a[1], b[1]) + m), fn)


def poly(pts):
    """2D polygon (even-odd rule)"""
    def fn(X, Z):
        m = np.zeros(X.shape, bool)
        for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
            if z0 != z1:
                m ^= ((z0 > Z) != (z1 > Z)) & (X < (x1 - x0) * (Z - z0) / (z1 - z0) + x0)
        return m
    xs, zs = [q[0] for q in pts], [q[1] for q in pts]
    return ((min(xs), min(zs)), (max(xs), max(zs)), fn)


def side_plate(p, shape, x, n, lo=-2):
    """the 2D shape (y, z) on the flank: the cube layers lo .. n - 1 counted from x outwards; it leans out one cube at
    every stud to the back"""
    (y0, z0), (y1, z1), fn = shape
    q = p.pitch

    def f(X, Y, Z):
        d = np.floor(X / q + 1e-6) - round(x / q) - np.maximum(np.floor(Y / (4 * q) + 1e-6), 0)
        return fn(Y, Z) & (X > x - q) & (d >= lo) & (d < n)
    return s_fn((x - q, y0, z0), (x + (n + 2 + max(y1, 0) / (4 * q)) * q, y1, z1), f)


def folded_wing(p, w, glow, root, x, feathers, covert, n=2):
    """a wing laid back along the flank: fat feathers from root (y, z), the top one outermost, under a round shoulder.
    feathers = [(angle over the horizon, length, radius, bands)] as in feather_wing; covert = (length, radius, key)"""
    N = len(feathers)
    for i, (ang, L, r, bands) in reversed(list(enumerate(feathers))):
        m = n + N - 1 - i
        for k, pal in bands:
            fg = finger(root, polar(root, ang, L * k - r), r)
            sh = side_plate(p, fg, x, m)
            w.add(sh, bands[-1][1] if pal == "A" else pal, stud=True)
            glow.cut(sh)
            if pal == "A":                                                    # the glow is only the outer rim of the tip
                glow.add(side_plate(p, fg, x, m, m - 2), pal)
    L, r, pal = covert
    sh = side_plate(p, finger(root, polar(root, feathers[0][0] - 12, L), r, r * 0.8), x, n + N)
    w.add(sh, pal, stud=True)
    glow.cut(sh)


def plate(p, shape, y, n, step=1):
    """the 2D shape as a plate, n cubes thick from y backwards, set back `step` cubes at every stud outwards"""
    (x0, z0), (x1, z1), fn = shape
    q = p.pitch

    def f(X, Y, Z):
        d = np.floor(Y / q + 1e-6) - round(y / q) - step * np.floor(X / (4 * q) + 1e-6)
        return fn(X, Z) & (d >= 0) & (d < n)
    back = step * (np.floor(max(x1, 0) / (4 * q)) + 1) * q
    return s_fn((x0, y - 2 * q, z0), (x1, y + (n + 2) * q + back, z1), f)


def polar(o, ang, r):
    return (o[0] + r * math.cos(math.radians(ang)), o[1] + r * math.sin(math.radians(ang)))


def feather_wing(p, w, root, y, feathers, n=3, glow=None):
    """fat rounded feathers fanned out from root. feathers = [(angle over the horizon, length, radius, bands)], top one
    first; bands = [(part of the length, palette key)], longest first. Each feather lies one cube behind the one over it.
    glow = the sculpt that takes the bands with the key "A" """
    for i, (ang, L, r, bands) in reversed(list(enumerate(feathers))):
        for k, pal in bands:
            sh = plate(p, finger(root, polar(root, ang, L * k - r), r), y + i * p.pitch, n)
            (glow if glow is not None and pal == "A" else w).add(sh, pal, stud=True)
            if glow is not None and pal != "A":
                glow.cut(sh)


def bat_wing(p, w, root, wrist, tips, inner, y, bands, arm="S", bone="slate", n=2, r=(0.15, 0.085), dip=0.32):
    """a fat arm from root to wrist, thick fingers from the wrist to the tips and a membrane with round scallops down to
    `inner` on the flank. bands = [(distance from the wrist, palette key)], farthest first"""
    ends = tips + [inner]
    pts = [root, wrist, tips[0]]
    for a, b in zip(ends, ends[1:]):
        m = tuple((a[i] + b[i]) / 2 + (wrist[i] - (a[i] + b[i]) / 2) * dip for i in (0, 1))
        for t in (0.25, 0.5, 0.75, 1.0):                                     # a quadratic curve through the dip
            pts.append(tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * m[i] + t * t * b[i] for i in (0, 1)))
    q, sh = p.pitch, poly(pts)
    for d, pal in bands:
        w.add(plate(p, (sh[0], sh[1], lambda X, Z, d=d: sh[2](X, Z) & ((X - wrist[0]) ** 2 + (Z - wrist[1]) ** 2 <= d * d)),
                    y, n), pal, stud=True)
    for t in tips:
        w.add(plate(p, finger(wrist, t, r[1], r[1] * 0.85), y - q, n + 2), bone)
    w.add(plate(p, finger(root, wrist, r[0], r[0] * 0.85), y - 2 * q, n + 4), arm)
    return sh


# ------------------------------------------------------------------------------------------------ other helpers

def bird_leg(p, s, x, y, top, r, pal, foot, claw=None):
    """a fat feathered leg on a big flat foot with three toes"""
    v = post_leg(p, s, "", x, y, top, r, pal, knee=False, toes=False)
    fw, q = r + 0.03, p.pitch
    v.box((x, y - 0.14, 0.09), (fw, r + 0.16, 0.09), foot, rnd=0.03)
    for dx in (-fw / 3, fw / 3):
        v.cut(s_box((x + dx, y - r - 0.26, 0.08), (q * 0.5, 0.1, 0.12)))
    if claw:
        for dx in (-fw * 0.68, 0, fw * 0.68):
            v.box((x + dx, y - r - 0.31, 0.05), (q, q, q), claw)
    return v


def chain(v, pts, rads, pal, **kw):
    """capsules through pts; pal = a key or one per piece"""
    for i in range(len(pts) - 1):
        v.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal if isinstance(pal, str) else pal[i], **kw)


def blocks(v, pal, items, rnd=0.07, stud=True):
    """rounded blocks [(centre, half extents)]; pal = a key or one per block"""
    for i, (c, half) in enumerate(items):
        v.box(c, half, pal if isinstance(pal, str) else pal[i], rnd=rnd, stud=stud)


def side_name(s, n="Wing"):
    return n + ("L" if s > 0 else "R")


def glow_of(p, parent, col):
    return sculpt(p, p.glowp(parent, col), studs="")


# ------------------------------------------------------------------------------------------------ the pets

@species
def GoldenRobin():
    """A round robin: orange face and breast on a golden body, cream belly, ember crest, gold collar with its gem, fat
    folded wings and a fan tail with ember tips."""
    A = SPEC["GoldenRobin"][5]
    p = chunk_pet("GoldenRobin", cream=(255, 238, 200), breast=(255, 112, 36), gold=(255, 206, 70), D=(222, 124, 20),
                  beak=(255, 206, 70), B2=(214, 132, 30), talon=(150, 88, 48))
    v = torso(p, (0, 0.1, 0.94), (0.6, 0.6, 0.44), motion="hover")
    v.paint(s_box((0, -0.5, 0.95), (0.46, 0.3, 0.4), rnd=0.1), "breast")
    v.paint(s_box((0, -0.4, 0.56), (0.4, 0.5, 0.2), rnd=0.08), "cream")
    for s in p.sides():
        bird_leg(p, s, 0.31, 0.06, 0.56, 0.2, "cream", "talon")
    h = head(p, (0, -0.16, 1.76), (0.6, 0.54, 0.46))
    h.paint(s_box((0, -0.66, 1.6), (0.5, 0.22, 0.34), rnd=0.12), "breast")
    face(p, 0.34, 1.78, EYE_BOX, blush="blush")
    h.box((0, -0.78, 1.6), (0.17, 0.14, 0.11), "beak", rnd=0.04)                               # short fat beak
    h.box((0, -0.93, 1.58), (0.11, 0.06, 0.07), "beak")
    h.paint(s_box((0, -0.85, 1.5), (0.2, 0.2, 0.05)), "B2", only="beak")
    HG = glow_of(p, "Head", A)
    for y, z, w, l in ((-0.36, 2.28, 0.2, 0.17), (-0.12, 2.37, 0.17, 0.17), (0.12, 2.43, 0.14, 0.15)):
        h.box((0, y, z), (w, l, 0.12), "D", rnd=0.06)
        HG.box((0, y + 0.11, z + 0.1), (w - 0.04, 0.08, 0.07), "A", rnd=0.03)
    glow_of(p, "Body", A).box((0, -0.54, 1.12), (0.09, 0.08, 0.09), "A")
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.58, -0.2, 1.16)), studs="ts")
        folded_wing(p, w, glow_of(p, nm, A), (-0.14, 1.12), 0.58, [(a, L, 0.16, [(1.0, "A"), (0.88, pal)]) for a, L, pal in (
            (-8, 1.06, "D"), (-30, 1.0, "P"), (-55, 0.84, "D"))], (0.22, 0.2, "gold"))
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.64, 1.06)), studs="ts")
    TG = glow_of(p, "Tail", A)
    for a, pal in ((-34, "D"), (34, "D"), (0, "P")):
        with p.at((0, 0.56, 1.04), (26, 0, a)):
            t.box((0, 0.28, 0), (0.17, 0.34, 0.09), pal, rnd=0.06)
            t.box((0, 0.64, 0), (0.15, 0.09, 0.08), pal, rnd=0.04)
            TG.box((0, 0.68, 0.05), (0.15, 0.07, 0.05), "A", rnd=0.03)
    return p


@species
def ThunderOwl():
    """A round navy owl: gold-rimmed pale face, huge square eyes, fat ear tufts with cyan tips, striped bib with the bolt
    gem, folded wings with glowing tips."""
    A = SPEC["ThunderOwl"][5]
    p = chunk_pet("ThunderOwl", P2=(96, 124, 204), disc=(206, 218, 250), D=(28, 40, 98), talon=(255, 190, 60),
                  beak=(255, 176, 40))
    v = torso(p, (0, 0.1, 0.91), (0.62, 0.58, 0.47), motion="hover")
    v.paint(s_box((0, -0.5, 0.86), (0.42, 0.3, 0.46), rnd=0.1), "P2")
    for z in (0.6, 0.82):
        v.stamp(["dd..dd..dd", "..dd..dd.."], 0, z, pal={"d": "D"})
    for s in p.sides():
        bird_leg(p, s, 0.3, 0.02, 0.54, 0.2, "P2", "talon", "D")
    h = head(p, (0, -0.1, 1.74), (0.66, 0.54, 0.46))
    for s in p.sides():                                                                      # two round discs, gold rim
        h.paint(s_cyl((0.31, -0.6, 1.74), 0.36, 0.3, rot=(90, 0, 0)), "S")
    for s in p.sides():
        h.paint(s_cyl((0.31, -0.6, 1.74), 0.29, 0.3, rot=(90, 0, 0)), "disc")
    h.paint(s_box((0, -0.7, 1.62), (0.2, 0.2, 0.18)), "disc")
    face(p, 0.31, 1.75, EYE_BOX)
    h.box((0, -0.68, 1.6), (0.09, 0.1, 0.12), "beak", rnd=0.04)
    HG = glow_of(p, "Head", A)
    for s in p.sides():
        h.cap((0.42, -0.2, 2.14), (0.56, -0.16, 2.36), 0.2, 0.12, "P", flat=(1, 0.75, 1))
        HG.box((0.58, -0.16, 2.46), (0.08, 0.08, 0.08), "A", rnd=0.03)
    BG = glow_of(p, "Body", A)
    v.stamp(["..GG", ".GG.", "GGGG", ".GG.", "GG.."], 0, 1.08, pal={"G": "A"}, into=BG)
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.6, -0.2, 1.16)), studs="ts")
        folded_wing(p, w, glow_of(p, nm, A), (-0.14, 1.12), 0.6, [(a, L, 0.17, [(1.0, "A"), (0.89, pal)]) for a, L, pal in (
            (-22, 1.0, "P"), (-46, 0.98, "D"), (-72, 0.84, "P"))], (0.22, 0.22, "P2"))
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.6, 0.78)), studs="ts")
    TG = glow_of(p, "Tail", A)
    for a, pal in ((-28, "D"), (28, "D"), (0, "P")):
        with p.at((0, 0.54, 0.8), (-14, 0, a)):
            t.box((0, 0.2, 0), (0.15, 0.26, 0.09), pal, rnd=0.05)
            t.box((0, 0.46, 0), (0.13, 0.07, 0.08), pal, rnd=0.04)
            TG.box((0, 0.48, 0.05), (0.13, 0.07, 0.05), "A", rnd=0.03)
    return p


@species
def RainbowPegasus():
    """A chubby white pony: every wing feather one rainbow colour, rainbow mane and plume tail, gold crown with a horn,
    gold breastplate with the star, gold saddle and hooves."""
    A = SPEC["RainbowPegasus"][5]
    p = chunk_pet("RainbowPegasus", grow=1.0, gold=(255, 204, 60), D=(232, 160, 36), M=(252, 238, 248),
                  nostril=(216, 156, 184), inner=(255, 178, 206), **{"r%d" % i: c for i, c in enumerate(RAINBOW)})
    v = torso(p, (0, 0.2, 0.92), (0.57, 0.62, 0.45), motion="hover")
    for s in p.sides():
        post_leg(p, s, "F", 0.36, -0.14, 0.56, 0.22, foot="gold", toes=False)
        post_leg(p, s, "H", 0.36, 0.56, 0.56, 0.22, foot="gold", toes=False)
    v.box((0, -0.42, 0.94), (0.4, 0.1, 0.2), "gold", rnd=0.06)                                # breastplate
    BG = glow_of(p, "Body", A)
    v.stamp(["...GG...", "...GG...", "GGGGGGGG", ".GGGGGG.", "..GGGG..", ".GG..GG."], 0, 0.94, pal={"G": "A"}, into=BG)
    v.box((0, 0.34, 1.38), (0.33, 0.33, 0.06), "gold", rnd=0.03, stud=True)                   # saddle
    h = head(p, (0, -0.52, 1.66), (0.58, 0.46, 0.46))
    face(p, 0.36, 1.76, EYE, blush="blush")
    h.box((0, -1.0, 1.42), (0.29, 0.19, 0.17), "M", rnd=0.08)                                 # pony muzzle
    h.stamp(["n....n"], 0, 1.5, pal={"n": "nostril"})
    h.stamp(["m....m", ".mmmm."], 0, 1.34, pal={"m": "mouth"})
    for s in p.sides():
        h.cap((0.4, -0.42, 2.1), (0.48, -0.42, 2.36), 0.19, 0.09, "P", flat=(1, 0.7, 1))       # ear
        h.paint(s_box((0.43, -0.56, 2.22), (0.06, 0.09, 0.11)), "inner")
    for i, (y, z) in enumerate(((-0.72, 2.14), (-0.46, 2.2), (-0.18, 2.14), (0.02, 1.92), (0.06, 1.68), (0.06, 1.46))):
        h.box((0, y, z + 0.02), (0.25, 0.16, 0.16), "r%d" % i, rnd=0.07)                              # rainbow mane
    h.box((0, -0.9, 2.1), (0.3, 0.12, 0.08), "gold", rnd=0.03)                                # crown and horn
    h.cyl((0, -0.9, 2.36), 0.15, 0.5, "gold", r2=0.07)
    for z in (2.26, 2.42):
        h.paint(s_box((0, -0.9, z), (0.2, 0.2, 0.025)), "D", only="gold")
    glow_of(p, "Head", A).box((0, -1.0, 2.1), (0.07, 0.05, 0.07), "A")
    for s in p.sides():
        nm = side_name(s)
        root = (0.5, 1.2)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, 1.2)), studs="ts")
        WG = glow_of(p, nm, A)
        feather_wing(p, w, root, 0.22, [(a, L, 0.2, [(1.0, "r%d" % i)]) for i, (a, L) in enumerate(
            ((62, 1.45), (43, 1.68), (25, 1.66), (7, 1.46), (-12, 1.2), (-33, 0.92)))], glow=WG)
        w.add(plate(p, finger(root, polar(root, 50, 0.62), 0.24, 0.2), 0.22 - p.pitch, 7), "P", stud=True)   # white shoulder
        WG.add(plate(p, finger(polar(root, 46, 0.5), polar(root, 46, 0.5), 0.1), 0.22 - 2 * p.pitch, 9), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 1.14)))
    blocks(t, ["r%d" % i for i in range(6)], [
        ((0, 0.86, 1.16), (0.15, 0.13, 0.14)), ((0, 1.04, 1.2), (0.19, 0.14, 0.17)), ((0, 1.2, 1.08), (0.22, 0.15, 0.19)),
        ((0, 1.28, 0.86), (0.24, 0.16, 0.16)), ((0, 1.28, 0.62), (0.22, 0.15, 0.15)), ((0, 1.24, 0.4), (0.16, 0.13, 0.13))])
    return p


@species
def LightningGriffin():
    """A chubby griffin: white eagle head with a blue cap and crest, fat gold beak, gold front talons, blue lion back with
    dark paws and a tufted tail, feather wings with neon tips."""
    A = (200, 244, 255)
    p = chunk_pet("LightningGriffin", head=(238, 243, 255), gold=(255, 205, 60), sky=(140, 205, 255), D=(34, 88, 200),
                  claw=(60, 58, 76), G2=(226, 156, 30))
    v = torso(p, (0, 0.2, 0.9), (0.57, 0.62, 0.45))
    v.paint(s_box((0, -0.5, 0.9), (0.7, 0.42, 0.6)), "head")                                  # eagle chest
    v.paint(s_box((0, -0.02, 0.9), (0.7, 0.07, 0.6)), "sky")
    for s in p.sides():
        fl = post_leg(p, s, "F", 0.36, -0.14, 0.54, 0.22, "head", foot="gold", foot_h=0.26)
        for dx in (-0.15, 0, 0.15):
            fl.box((0.36 + dx, -0.45, 0.05), (p.pitch, p.pitch, p.pitch), "claw")
        post_leg(p, s, "H", 0.36, 0.56, 0.54, 0.22, "P", foot="D")
    v.box((0, 0.36, 1.35), (0.33, 0.28, 0.06), "gold", rnd=0.03, stud=True)                    # saddle
    v.box((0, -0.44, 0.94), (0.22, 0.1, 0.2), "gold", rnd=0.06)                              # chest crest
    BG = glow_of(p, "Body", A)
    v.stamp(["..GG", ".GG.", "GGGG", ".GG.", "GG.."], 0, 0.94, pal={"G": "A"}, into=BG)
    h = head(p, (0, -0.52, 1.62), (0.6, 0.48, 0.46), "head")
    h.paint(s_box((0, -0.4, 2.0), (0.8, 0.7, 0.13)), "P")                                     # blue cap
    h.paint(s_box((0, -0.02, 1.7), (0.8, 0.14, 0.6)), "P")
    h.paint(s_box((0, -1.0, 1.86), (0.15, 0.1, 0.15), rot=(0, 45, 0)), "P")                    # the cap's peak
    face(p, 0.37, 1.7, ["BBB...",                                                            # a proud blue brow
                        ".BBBB.",
                        "#WWBBB",
                        "#WW###",
                        "######",
                        "#####w",
                        ".####."], same=False, pal={"B": "D"})
    h.box((0, -1.08, 1.5), (0.22, 0.2, 0.16), "gold", rnd=0.06)                                # hooked beak
    h.box((0, -1.26, 1.4), (0.13, 0.08, 0.17), "gold", rnd=0.04)
    h.stamp(["mmmmmmmm"], 0, 1.38, pal={"m": "G2"})
    for s in p.sides():
        h.cap((0.42, -0.34, 2.06), (0.54, -0.2, 2.3), 0.16, 0.09, "P", flat=(1, 0.8, 1))      # ear tufts
    HG = glow_of(p, "Head", A)
    for y, z in ((-0.7, 2.12), (-0.42, 2.2), (-0.14, 2.28)):                                  # crest
        h.box((0, y, z), (0.18, 0.17, 0.15), "D", rnd=0.06)
        HG.box((0, y + 0.12, z + 0.13), (0.14, 0.08, 0.07), "A", rnd=0.03)
    for s in p.sides():
        nm = side_name(s)
        root = (0.5, 1.18)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, 1.18)), studs="ts")
        WG = glow_of(p, nm, A)
        feather_wing(p, w, root, 0.22, [(a, L, 0.17, [(1.0, "A"), (0.84, pal)]) for a, L, pal in (
            (56, 1.45, "P"), (35, 1.55, "sky"), (14, 1.4, "P"), (-8, 1.1, "sky"))], glow=WG)
        w.add(plate(p, finger(root, polar(root, 48, 0.7), 0.24, 0.18), 0.22 - p.pitch, 6), "D", stud=True)
        w.add(plate(p, finger(polar(root, 78, 0.22), polar(root, 62, 0.9), 0.08), 0.22 - 2 * p.pitch, 8), "gold")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 1.0)))
    chain(t, [(0, 0.76, 1.0), (0, 1.02, 0.94), (0, 1.2, 1.1), (0, 1.22, 1.34)], [0.13, 0.12, 0.11, 0.11], "P")
    t.box((0, 1.22, 1.46), (0.19, 0.18, 0.19), "D", rnd=0.08)
    glow_of(p, "Tail", A).box((0, 1.22, 1.7), (0.1, 0.1, 0.09), "A", rnd=0.04)
    return p


def dragon_mouth(p, h, y, z, half, pal, under, gum):
    """a short wide snout on the head and the Jaw part under it (one cube narrower and shorter, so no face is shared)"""
    q = p.pitch
    h.box((0, y, z), half, pal, rnd=0.07)
    j = sculpt(p, p.part("Jaw", parent="Head", motion="snap", pivot=(0, y + half[1], z - half[2])))
    jz = z - half[2] - 1.5 * q
    j.box((0, y + q, jz), (half[0] - q, half[1], 1.5 * q), under, rnd=0.03)
    j.paint(s_box((0, y, jz + q), (half[0], half[1] + q, 0.5 * q)), gum)


@species
def StormDragon():
    """A chubby storm dragon: turquoise with a silver belly and horns, lightning crown and spines, blue bat wings with neon
    veins."""
    A = SPEC["StormDragon"][5]
    p = chunk_pet("StormDragon", grow=1.1, P2=(36, 170, 206), mem=(48, 112, 224), slate=(70, 82, 108), gum=(120, 44, 80),
                  claw=(244, 246, 250), M=(150, 238, 246), ice=(230, 240, 250), seam=(150, 176, 206))
    v = torso(p, (0, 0.2, 0.95), (0.62, 0.64, 0.46), belly="ice")
    for z in (0.66, 0.86, 1.06):
        v.paint(s_box((0, -0.5, z), (0.4, 0.3, 0.02)), "seam", only="ice")
    for s in p.sides():
        for tag, y in (("F", -0.14), ("H", 0.56)):
            lo = post_leg(p, s, tag, 0.38, y, 0.56, 0.23, foot="P2")
            for dx in (-0.15, 0, 0.15):
                lo.box((0.38 + dx, y - 0.3, 0.05), (p.pitch, p.pitch, p.pitch), "claw")
    v.box((0, 0.34, 1.41), (0.33, 0.28, 0.06), "slate", rnd=0.03, stud=True)                   # back plate
    BG = glow_of(p, "Body", A)
    BG.box((0, 0.76, 1.4), (0.1, 0.14, 0.12), "A", rnd=0.03)
    BG.box((0, 0.82, 1.54), (0.08, 0.09, 0.08), "A", rnd=0.03)
    h = head(p, (0, -0.54, 1.74), (0.62, 0.48, 0.46))
    face(p, 0.38, 1.84, EYE, blush="blush")
    dragon_mouth(p, h, -1.06, 1.55, (0.36, 0.22, 0.14), "M", "ice", "gum")
    h.stamp(["n....n"], 0, 1.63, pal={"n": "P2"})
    F = sculpt(p, "HeadFace")
    for s in p.sides():
        F.box((0.24, -1.24, 1.38), (p.pitch, p.pitch, p.pitch), "tooth")
        chain(h, [(0.38, -0.36, 2.1), (0.54, -0.22, 2.34), (0.56, -0.2, 2.56)], [0.15, 0.12, 0.08], "S")   # horns
        h.box((0.66, -0.3, 1.64), (0.08, 0.14, 0.1), "S", rnd=0.04)                            # cheek horn
    sculpt(p, p.face("Jaw"), ao=0.0, studs="").box((0, -1.24, 1.39), (0.05, 0.05, 0.05), "tooth")
    HG = glow_of(p, "Head", A)                                                                # lightning crown
    h.box((0, -0.7, 2.22), (0.36, 0.15, 0.06), "S", rnd=0.03)
    for x, zz in ((-0.26, 2.42), (0, 2.54), (0.26, 2.42)):
        HG.box((x, -0.72, (2.24 + zz) / 2), (0.082, 0.082, (zz - 2.24) / 2), "A")
        HG.box((x, -0.72, zz + 0.05), (0.05, 0.05, 0.06), "A")
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, 1.26)), studs="ts")
        root, wrist = (0.5, 1.26), (1.02, 2.16)
        tips = [(2.0, 2.4), (2.12, 1.66), (1.66, 1.06)]
        bat_wing(p, w, root, wrist, tips, (0.5, 0.96), 0.22, [(9, "mem"), (0.62, "P2")])
        w.add(plate(p, finger(wrist, (1.14, 2.4), 0.12, 0.07), 0.22 - 2 * p.pitch, 6), "S")
        WG = glow_of(p, nm, A)
        for t in tips:
            a, b = [(wrist[0] + (t[0] - wrist[0]) * k, wrist[1] + (t[1] - wrist[1]) * k) for k in (0.45, 0.85)]
            WG.add(plate(p, finger(a, b, 0.06), 0.22 - 2 * p.pitch, 6), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 0.86)))
    blocks(t, "P", [((0, 0.9, 0.84), (0.32, 0.24, 0.3)), ((0, 1.2, 0.76), (0.26, 0.2, 0.24)),
                    ((0, 1.42, 0.88), (0.21, 0.17, 0.22)), ((0, 1.5, 1.08), (0.16, 0.13, 0.18))])
    t.box((0, 1.5, 1.22), (0.18, 0.12, 0.14), "S", rnd=0.06)
    t.box((0, 1.5, 1.4), (0.1, 0.09, 0.08), "S", rnd=0.04)
    TG = glow_of(p, "Tail", A)
    TG.box((0, 1.16, 1.04), (0.08, 0.12, 0.1), "A", rnd=0.03)
    return p


@species
def StarlightPhoenix():
    """A fat phoenix chick with a king's wings: magenta body, gold breast with the white star, gold crest, halo behind the
    head, wings from crimson over orange to gold, three long tail plumes with star tips."""
    W_, GOLD = (255, 255, 255), (255, 214, 96)
    p = chunk_pet("StarlightPhoenix", crim=(226, 40, 96), orng=(255, 128, 44), beak=(255, 190, 50))
    v = torso(p, (0, 0.1, 0.95), (0.62, 0.58, 0.46), motion="hover")
    v.paint(s_box((0, -0.5, 0.88), (0.4, 0.3, 0.42), rnd=0.14), "S")
    for s in p.sides():
        bird_leg(p, s, 0.31, 0.04, 0.58, 0.21, "crim", "S")
    BG = glow_of(p, "Body", W_)
    v.stamp(["....GG....", "....GG....", "...GGGG...", ".GGGGGGGG.", "GGGGGGGGGG", ".GGGGGGGG.", "...GGGG...", "....GG....",
             "....GG...."], 0, 0.94, pal={"G": "A"}, into=BG)
    h = head(p, (0, -0.16, 1.76), (0.6, 0.52, 0.46))
    face(p, 0.35, 1.8, EYE, blush="crim")
    h.box((0, -0.78, 1.64), (0.2, 0.16, 0.12), "beak", rnd=0.05)
    h.box((0, -0.92, 1.55), (0.11, 0.07, 0.12), "beak", rnd=0.04)
    for dx, zz, pal in ((-0.22, 2.4, "orng"), (0.22, 2.4, "orng"), (0, 2.56, "S")):           # crest
        h.cap((dx * 0.7, -0.3, 2.16), (dx * 1.3, -0.14, zz), 0.14, 0.09, pal)
    HG = glow_of(p, "Head", GOLD)
    HG.add(s_cyl((0, 0.42, 2.0), 0.74, 3 * p.pitch, rot=(90, 0, 0)), "A")
    HG.cut(s_cyl((0, 0.42, 2.0), 0.57, 9 * p.pitch, rot=(90, 0, 0)))
    HG.cut(s_box((0, 0.42, 1.0), (1, 0.3, 0.8)))                                              # it ends over the wings
    for s in p.sides():
        nm = side_name(s)
        root = (0.5, 1.2)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, 1.2)), studs="ts")
        WG = glow_of(p, nm, GOLD)
        feather_wing(p, w, root, 0.3, [(a, L, 0.18, [(1.0, "A"), (0.88, "S"), (0.66, "orng")]) for a, L in (
            (58, 1.7), (38, 1.85), (18, 1.7), (-2, 1.4), (-23, 1.0))], glow=WG)
        w.add(plate(p, finger(root, polar(root, 46, 0.72), 0.3, 0.24), 0.3 - p.pitch, 8), "crim", stud=True)
        w.add(plate(p, finger(root, polar(root, 46, 0.36), 0.22, 0.18), 0.3 - 2 * p.pitch, 10), "P", stud=True)
    t = sculpt(p, p.part("Tail", motion="stream", pivot=(0, 0.6, 0.94)), studs="ts")
    TG = glow_of(p, "Tail", W_)
    for a in (-42, 42, 0):
        with p.at((0, 0.55, 0.96), (0, 0, a)):
            L = 1.0 if a else 1.12
            chain(t, [(0, 0, 0), (0, 0.42 * L, -0.04), (0, 0.74 * L, 0.2 * L), (0, 0.86 * L, 0.6 * L)],
                  [0.17, 0.19, 0.19, 0.15], "S")
            t.paint(s_ell((0, 0, 0.1), 0.72), "orng")
            TG.box((0, 0.86 * L, 0.6 * L + 0.22), (0.13, 0.1, 0.13), "A", rot=(0, 45, 0))
    t.paint(s_ell((0, 0.5, 1.0), 0.44), "crim")
    return p


@species
def NebulaDragon():
    """The Secret: a chubby royal dragon. Purple with a gold belly, horns and floating crown under a magenta halo, cyan
    eyes, gold-armed bat wings full of stars, the cosmic heart on its chest and a gold mace tail."""
    A, CY = SPEC["NebulaDragon"][5], (110, 240, 255)
    p = chunk_pet("NebulaDragon", grow=1.1, P2=(66, 30, 136), P3=(150, 92, 236), S3=(222, 156, 40), gum=(150, 40, 110),
                  claw=(255, 246, 224), M=(142, 92, 222), P4=(206, 130, 255))
    v = torso(p, (0, 0.2, 0.97), (0.64, 0.66, 0.47), belly="S")
    for z in (0.64, 0.78, 1.18):
        v.paint(s_box((0, -0.5, z), (0.42, 0.3, 0.02)), "S3", only="S")
    BG = glow_of(p, "Body", A)
    v.stamp([".GG..GG.", "GGGGGGGG", "GGGGGGGG", ".GGGGGG.", "..GGGG..", "...GG..."], 0, 0.98, pal={"G": "A"}, into=BG)
    for s in p.sides():
        for tag, y in (("F", -0.14), ("H", 0.58)):
            lo = post_leg(p, s, tag, 0.39, y, 0.58, 0.265, foot="S")
            for dx in (-0.16, 0, 0.16):
                lo.box((0.39 + dx, y - 0.335, 0.05), (p.pitch, p.pitch, p.pitch), "claw")
    v.box((0, 0.36, 1.46), (0.33, 0.28, 0.06), "S", rnd=0.03, stud=True)                       # saddle
    v.box((0, 0.8, 1.44), (0.1, 0.12, 0.12), "S", rnd=0.04)
    h = head(p, (0, -0.56, 1.78), (0.64, 0.5, 0.47))
    face(p, 0.38, 1.88, [".#####.",
                         "#WW####",
                         "#WW####",
                         "##GGG##",
                         "#GGGGG#",
                         ".#GGG#."], glow=CY, blush="A")
    dragon_mouth(p, h, -1.1, 1.565, (0.37, 0.22, 0.14), "M", "S", "gum")
    h.stamp(["n....n"], 0, 1.645, pal={"n": "P2"})
    F = sculpt(p, "HeadFace")
    for s in p.sides():
        F.box((0.25, -1.32, 1.395), (p.pitch, p.pitch, p.pitch), "tooth")
        chain(h, [(0.42, -0.4, 2.14), (0.62, -0.24, 2.36), (0.66, -0.2, 2.64)], [0.16, 0.14, 0.08], "S")   # horns
        h.box((0.7, -0.34, 1.66), (0.08, 0.16, 0.11), "S", rnd=0.04)                           # cheek guard
    sculpt(p, p.face("Jaw"), ao=0.0, studs="").box((0, -1.28, 1.405), (0.05, 0.05, 0.05), "tooth")
    c = sculpt(p, p.part("Crown", parent="Head", motion="float", pivot=(0, -0.6, 2.36)), studs="")
    c.box((0, -0.62, 2.36), (0.33, 0.26, 0.08), "S", rnd=0.03)
    for x, y in ((-0.26, -0.8), (0, -0.8), (0.26, -0.8), (-0.26, -0.44), (0.26, -0.44)):
        c.box((x, y, 2.5), (0.07, 0.07, 0.1 if x else 0.15), "S")
    CG = glow_of(p, "Crown", A)
    CG.box((0, -0.88, 2.38), (0.07, 0.05, 0.07), "A")
    CG.add(s_cyl((0, -0.56, 2.94), 0.5, 3 * p.pitch, rot=(10, 0, 0)), "A")                     # halo
    CG.cut(s_cyl((0, -0.56, 2.94), 0.33, 12 * p.pitch, rot=(10, 0, 0)))
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, 1.3)), studs="ts")
        root, wrist = (0.5, 1.3), (1.08, 2.3)
        tips = [(2.2, 2.62), (2.4, 1.86), (2.1, 1.22), (1.5, 0.86)]
        bat_wing(p, w, root, wrist, tips, (0.5, 0.96), 0.22, [(9, "P4"), (1.12, "P3"), (0.8, "P"), (0.45, "P2")], bone="P2",
                 r=(0.17, 0.085))
        w.add(plate(p, finger(wrist, (1.22, 2.58), 0.14, 0.08), 0.22 - 2 * p.pitch, 6), "S")
        w.add(plate(p, finger(wrist, tips[0], 0.11, 0.08), 0.22 - 2 * p.pitch, 6), "S")
        WG = glow_of(p, nm, A)
        for x, z, r in ((1.84, 2.2, 0.17), (1.9, 1.62, 0.17), (1.42, 1.28, 0.17), (1.46, 1.86, 0.11), (0.98, 1.5, 0.11)):
            x, z = ((math.floor(i / p.pitch) + 0.5) * p.pitch for i in (x, z))                # on the middle of a cube
            for a, b in ((r, 0.36 * r), (0.36 * r, r)):                                       # four-pointed stars
                WG.add(plate(p, poly([(x - a, z), (x, z + b), (x + a, z), (x, z - b)]), 0.22 - p.pitch, 4), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.8, 0.88)))
    blocks(t, "P", [((0, 0.92, 0.86), (0.35, 0.26, 0.32)), ((0, 1.26, 0.76), (0.29, 0.22, 0.26)),
                    ((0, 1.52, 0.88), (0.23, 0.18, 0.23)), ((0, 1.62, 1.08), (0.17, 0.14, 0.18))])
    t.box((0, 1.64, 1.26), (0.22, 0.22, 0.22), "S", rnd=0.08)                                 # mace
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1)):
        t.box((d[0] * 0.26, 1.64 + d[1] * 0.26, 1.26 + d[2] * 0.26), (0.08, 0.08, 0.08), "S3")
    t.box((0, 1.2, 1.06), (0.09, 0.13, 0.1), "S", rnd=0.04)
    return p
