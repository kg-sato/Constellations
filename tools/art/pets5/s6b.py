"""Section 6, Zodiac Nebula, part 2: GalaxyShark, StarlightPhoenix, NebulaDragon (Day 6 voxel sculpts).
CosmicLion (the same section) is in s6.py."""
import math

import numpy as np

from petkit import *
from sculpt import _clip
from mathutils import Vector


def arc_teeth(p, part, w, n, y0, bend, z, h, down=True, depth=0.1):
    """n white wedge teeth across x = -w..w whose plane follows a curved mouth: y = y0 + bend * (x / w)^2"""
    tw = 2.0 * w / n
    for i in range(n):
        x = -w + tw * (i + 0.5)
        p.teeth(part, x - tw / 2, x + tw / 2, 1, y0 + bend * (x / w) ** 2, z, h, down=down, depth=depth)


def s_poly(pts, c, half, axis="x", **clip):
    """flat slab: polygon pts [(u, v)] in the plane across `axis`, thickness 2 * half, centred at c along that axis.
    axis x: (u, v) = (y, z); axis y: (x, z); axis z: (x, y)"""
    ia = "xyz".index(axis)
    iu, iv = [i for i in range(3) if i != ia]
    us, vs = [q[0] for q in pts], [q[1] for q in pts]
    lo, hi = [0.0] * 3, [0.0] * 3
    lo[ia], hi[ia] = c - half, c + half
    lo[iu], hi[iu], lo[iv], hi[iv] = min(us), max(us), min(vs), max(vs)

    def fn(X, Y, Z):
        A = (X, Y, Z)
        U, V, W = A[iu], A[iv], A[ia]
        ins = np.zeros(U.shape, bool)
        n = len(pts)
        for i in range(n):
            (u0, v0), (u1, v1) = pts[i], pts[(i + 1) % n]
            if v0 == v1:
                continue
            m = (V >= min(v0, v1)) & (V < max(v0, v1))
            x = u0 + (V - v0) * (u1 - u0) / (v1 - v0)
            ins ^= m & (U < x)
        return _clip(ins & (np.abs(W - c) <= half), X, Y, Z, clip)
    return (tuple(lo), tuple(hi), fn)


def cut_to(src, dst, shape, pal):
    """move the cells of sculpt src inside shape into sculpt dst (a glowing tip of a fin); same lattice"""
    sl, m = src._raster(shape)
    sub = src.g[sl]
    m = m & (sub > 0)
    dst.g[sl][m] = dst._k(pal)
    sub[m] = 0


STAR = [".G.",
        "GGG",
        ".G."]


@species
def GalaxyShark():
    """Blueprint row GalaxyShark + REF-144, REF-145: chunky cosmic shark, big round head with a toothy grin, tall
    dorsal and pectoral fins with glowing magenta tips, crescent tail, starry flanks, pale belly."""
    Sc = SPEC["GalaxyShark"][4]
    p = new_pet("GalaxyShark", pitch=0.12, belly=(214, 196, 246), D=(64, 30, 130), P2=(140, 84, 226),
                gum=(150, 30, 100), eye=(40, 14, 70), star=(255, 255, 255))
    B = p.part("Body", motion="swim")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", Sc), studs="")
    v.ell((0, 0.0, 1.82), (1.2, 1.6, 1.08), "P")                                              # chunky barrel
    v.cap((0, 0.8, 1.86), (0, 2.6, 2.02), 0.9, 0.3, "P")                                     # tapering tail stock
    v.paint(s_fn((-3, -3, -1), (3, 4, 1.4), lambda X, Y, Z: Z < 1.3 + 0.1 * Y), "belly")     # pale belly
    v.paint(s_ell((0, 0.5, 2.9), (0.62, 1.5, 0.3)), "D", only="P")                           # dark back stripe
    # tall swept dorsal fin with a glowing tip
    dors = s_poly([(-0.6, 2.6), (1.0, 2.6), (0.82, 2.95), (0.84, 3.5), (0.98, 4.3), (0.5, 3.95), (0.0, 3.45),
                   (-0.35, 2.95)], 0, 0.16)
    v.add(dors, "P")
    cut_to(v, BG, s_all(dors, s_fn((-1, 0, 3.8), (1.2, 1.2, 4.4), lambda X, Y, Z: Z > 3.86 - 0.25 * Y)), "A")
    v.add(s_poly([(1.9, 2.3), (2.45, 2.3), (2.4, 2.7)], 0, 0.12), "P")                       # second dorsal
    v.stamp_sides(["G.G.G", "G.G.G", "G.G.G", "G.G.G"], -0.55, 1.85, pal={"G": "A"}, into=BG)   # gill slits
    v.stamp_sides(["..A......",
                   ".AAA.....",
                   "..A....A.",
                   ".........",
                   ".....A...",
                   "A........"], 0.65, 2.15, pal={"A": "star"})                                # star marks
    v.stamp([".A.......", "AAA...A..", ".A.......", "......A..", "...A....."], 0, 1.3,
            pal={"A": "star"}, side="top")
    # head: wide rounded wedge, eyes on the front corners under heavy brows
    H = p.part("Head", motion="nod", pivot=(0, -0.95, 1.95))
    h = sculpt(p, H)
    h.ell((0, -1.6, 2.02), (1.18, 1.06, 0.96), "P")                                          # skull
    h.ell((0, -2.2, 1.86), (0.98, 0.64, 0.64), "P")                                          # broad snout
    h.cut(s_box((0, -2.2, 1.2), (1.3, 0.95, 0.25)))                                          # mouth line
    h.box((0, -2.25, 1.42), (0.72, 0.32, 0.1), "gum")                                        # mouth cavity
    h.paint(s_ell((0, -1.4, 3.0), (0.62, 0.8, 0.22)), "D", only="P")                        # dark crown
    h.box((0, -1.4, 2.94), (0.5, 0.5, 0.07), "D", rnd=0.04, stud=True)                     # head plate (studs)
    h.stamp(["n...n"], 0, 2.02, pal={"n": "D"})                                              # nostrils
    for s in p.sides():
        h.box((0.5, -2.34, 2.66), (0.3, 0.22, 0.12), "D", rnd=0.06, rot=(0, -18, 0))        # heavy brow ridge
    face_on(p, "Head", ["######",
                        "GGG##G",
                        "GGG##G",
                        ".GGGG.",
                        "..##.."], 0.6, 2.34, glow=Sc)
    arc_teeth(p, p.face("Head"), 0.78, 7, -2.76, 0.45, 1.48, 0.26)                           # upper tooth row
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.1, 1.36))
    j = sculpt(p, J)
    j.ell((0, -1.85, 1.1), (0.9, 0.78, 0.3), "P")
    j.ell((0, -1.2, 1.2), (0.86, 0.5, 0.3), "P")
    j.paint(s_fn((-2, -3, 0), (2, 0, 1.06), lambda X, Y, Z: Z < 1.0), "belly")
    j.paint(s_box((0, -1.9, 1.4), (0.74, 0.62, 0.1)), "gum")
    arc_teeth(p, p.face("Jaw"), 0.68, 6, -2.56, 0.4, 1.26, 0.22, down=False)                 # lower tooth row
    # pectoral fins, swept down and back like wings, glowing tips
    for s in p.sides():
        nm = "FinL" if s > 0 else "FinR"
        F = p.part(nm, motion="flap", pivot=(0.95, -0.4, 1.5))
        f = sculpt(p, F)
        FG = sculpt(p, p.glowp(nm, Sc), studs="")
        with p.at((0.95, -0.4, 1.5), (0, 20, 0)):
            fin = s_poly([(-0.35, -0.62), (0.75, -0.38), (1.45, 0.2), (1.7, 0.85), (1.05, 0.8), (0.3, 0.68), (-0.35, 0.62)],
                         0, 0.13, "z")
            f.add(fin, "P")
            f.paint(s_poly([(0.2, -0.2), (1.2, 0.25), (1.1, 0.7), (0.2, 0.5)], 0, 0.3, "z"), "P2")
            cut_to(f, FG, s_all(fin, s_fn((1.0, -1, -1), (2.2, 1.2, 1), lambda X, Y, Z: X + 0.4 * Y > 1.5)), "A")
    # crescent tail with glowing lobe tips
    T_ = p.part("Tail", motion="swish", pivot=(0, 2.3, 2.0))
    t = sculpt(p, T_)
    TG = sculpt(p, p.glowp("Tail", Sc), studs="")
    t.cap((0, 2.1, 1.98), (0, 2.95, 2.06), 0.38, 0.22, "P")
    tail = s_poly([(2.75, 1.75), (3.0, 2.3), (3.4, 2.95), (3.85, 3.45), (3.65, 2.7), (3.35, 2.05), (3.42, 1.55),
                   (3.7, 0.95), (3.2, 1.2), (2.8, 1.55)], 0, 0.14)
    t.add(tail, "P")
    t.paint(s_ell((0, 3.1, 2.0), (0.5, 0.36, 0.5)), "P2")
    cut_to(t, TG, s_all(tail, s_fn((-1, 3.3, 2.75), (1, 4, 3.6), lambda X, Y, Z: Z > 2.95)), "A")
    cut_to(t, TG, s_all(tail, s_fn((-1, 3.2, 0.9), (1, 3.8, 1.4), lambda X, Y, Z: Z < 1.32)), "A")
    return p


def feather(base, ang, L, w, tipw=0.35):
    """(u, v) outline of a pointed feather from base, direction ang (degrees in the u, v plane), length L, width w"""
    a = math.radians(ang)
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))

    def pt(t, k):
        return (base[0] + d[0] * L * t + n[0] * w * k, base[1] + d[1] * L * t + n[1] * w * k)
    return [pt(0, -0.5), pt(0, 0.5), pt(0.72, 0.5), pt(1.0, tipw * 0.5), pt(1.0, -tipw * 0.5), pt(0.72, -0.5)]


def ribbon(sc, pts, r0, r1, pal, flat=(1, 1, 1)):
    """tapered capsule chain through pts (a streamer, a tail)"""
    n = len(pts) - 1
    for i in range(n):
        sc.cap(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n, pal, flat=flat)


@species
def StarlightPhoenix():
    """Blueprint row StarlightPhoenix + REF-148, REF-149: hovering cosmic firebird standing tall like an egg on its
    narrow end, gold heart bib with a star core, small head on a neck with a long hooked gold beak and gold-white
    glowing eyes, triple gold crest, gold halo, wings of stepped covert rows (magenta, crimson, orange) over a fan of
    primaries with glowing gold tips, three comet streamers with diamond star tips."""
    W_ = (255, 255, 255)
    GOLD = (255, 200, 60)
    EYE = (255, 214, 96)
    p = new_pet("StarlightPhoenix", pitch=0.11, gold=(255, 200, 60), S2=(255, 226, 120), crim=(226, 40, 96),
                orng=(255, 128, 44), m2=(236, 50, 150), D=(150, 26, 110), eye=(60, 14, 60), claw=(255, 246, 220))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", W_), studs="")
    v.ell((0, 0.1, 2.8), (0.96, 0.9, 1.16), "P")                                             # tall chest
    v.ell((0, 0.25, 1.9), (0.66, 0.68, 0.8), "P")                                            # narrow lower egg
    v.paint(s_poly([(-0.84, 3.75), (0.84, 3.75), (0.68, 3.0), (0.0, 1.95), (-0.68, 3.0)], -0.6, 0.6, "y"), "S")  # gold bib
    v.paint(s_poly([(-0.48, 3.35), (0.48, 3.35), (0.0, 2.45)], -0.6, 0.6, "y"), "S2")
    v.box((0, 1.0, 2.9), (0.46, 0.1, 0.46), "S", rnd=0.04, stud=True)                       # gold back plate (studs)
    v.stamp(["..G..", ".GGG.", "GGGGG", ".GGG.", "..G.."], 0, 2.8, pal={"G": "A"}, into=BG)   # star core
    for s in p.sides():
        v.cap((0.3, 0.2, 1.4), (0.36, 0.1, 0.9), 0.15, 0.12, "S")                            # leg
        v.ell((0.36, 0.04, 0.84), (0.19, 0.24, 0.12), "S")                                    # foot
        for dx in (-0.12, 0.0, 0.12):
            B.spike((0.36 + dx, -0.16, 0.82), (0.36 + dx * 1.6, -0.44, 0.7), 0.08, pal="claw")  # talons
    # head: smaller than the body on a visible neck, long hooked gold beak, glowing eyes, triple crest, halo
    H = p.part("Head", motion="nod", pivot=(0, -0.05, 3.8))
    h = sculpt(p, H)
    HG = sculpt(p, p.glowp("Head", EYE), studs="")
    h.cap((0, 0.0, 3.7), (0, -0.25, 4.3), 0.5, 0.46, "P")                                    # neck
    h.ell((0, -0.32, 4.76), (0.74, 0.72, 0.7), "P")                                          # head
    for s in p.sides():
        h.paint(s_ell((0.36, -0.86, 4.84), (0.3, 0.28, 0.26)), "orng")                      # orange eye mask
    h.cap((0, -0.82, 4.76), (0, -1.55, 4.56), 0.26, 0.13, "S")                               # beak, upper
    h.cap((0, -1.52, 4.58), (0, -1.66, 4.32), 0.13, 0.08, "S")                               # beak hook
    h.cap((0, -0.86, 4.54), (0, -1.3, 4.44), 0.14, 0.08, "orng")                             # beak, lower
    face_on(p, "Head", ["###",
                        "GGG",
                        "G#G",
                        "GGG"], 0.34, 4.86, glow=EYE)
    for mir, cx in ((False, -0.36), (True, 0.36)):
        h.stamp(["SSS."], cx, 5.12, pal={"S": "S"}, mirror=mir)                             # thin gold brow ridge
    for dx, tip, L in ((0.0, (0.0, 0.55, 6.75), 1), (0.3, (0.55, 0.9, 6.2), 0), (-0.3, (-0.55, 0.9, 6.2), 0)):
        ribbon(h, [(dx * 0.5, -0.45, 5.35), (dx, -0.1, 5.85), tip], 0.26 if L else 0.22, 0.13, "S", flat=(0.7, 1, 1))
    h.paint(s_ell((0, 0.5, 6.45), (0.9, 0.6, 0.5)), "S2", only="S")                          # paler crest tips
    HG.cap((0, -0.66, 5.5), (0, -0.68, 5.58), 0.07, 0.07, "A")                                 # crest gem
    p.glowp("Head", EYE).ring(0.92, 1.03, 0.08, (0, 0.45, 4.85), rot=(90, 0, 0), pal="A", sides=16)  # star halo
    # wings: three stepped covert rows (magenta, crimson, orange) over a primary fan with glowing gold tips
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.72, 0.25, 3.3))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, GOLD), studs="")
        with p.at((0.72, 0.25, 3.3), (0, -12, 14)):
            for k in range(6):
                w.add(s_poly(feather((0.9 + 0.12 * k, 0.55 - 0.36 * k), 32 - 13 * k, 2.7 - 0.3 * k, 0.5), 0.14, 0.12, "y"),
                      "orng")
            w.add(s_poly([(-0.3, 0.9), (1.2, 1.0), (1.6, 0.4), (1.4, -1.3), (0.5, -1.4), (-0.3, -0.6)], 0.0, 0.13, "y"), "P")
            for row, (L0, y, pal) in enumerate(((1.95, -0.2, "orng"), (1.4, -0.42, "crim"), (0.85, -0.64, "m2"))):
                for k in range(5):
                    w.add(s_poly(feather((0.35 + 0.06 * k, 0.72 - 0.38 * k), 28 - 13 * k, L0 - 0.12 * k, 0.5, 0.5),
                                 y, 0.12, "y"), pal)
            w.paint(s_fn((-1, -1, -3), (5, 1, 3), lambda X, Y, Z: (X * X + Z * Z > 2.9 ** 2) & (Y > 0)), "S")
            w.add(s_cap((-0.2, -0.3, 0.9), (1.3, -0.3, 1.0), 0.2, 0.15), "S")                  # gold leading edge
            cut_to(w, WG, s_fn((-1, -1, -3), (5, 1, 3), lambda X, Y, Z: X * X + Z * Z > 3.3 ** 2), "A")
    # three comet streamers with diamond star tips; the side ones sweep outward and up
    T_ = p.part("Tail", motion="stream", pivot=(0, 0.9, 1.8))
    t = sculpt(p, T_)
    TG = p.glowp("Tail", W_)
    for yaw, L in ((-24, 0.76), (0, 0.86), (24, 0.76)):
        sx = 0.0 if yaw == 0 else (-1.0 if yaw > 0 else 1.0)
        up = 0.0 if yaw == 0 else 0.5
        with p.at((0, 0.9, 1.8), (0, 0, yaw)):
            pts = [(0, 0, 0), (0.1 * sx, 0.9 * L, -0.4), (0.3 * sx, 1.9 * L, -0.5 + up * 0.3),
                   (0.6 * sx, 2.9 * L, -0.25 + up * 0.7), (0.9 * sx, 3.6 * L, 0.2 + up)]
            ribbon(t, pts, 0.34, 0.16, "P", flat=(1, 1, 0.62))
            tip = Vector(pts[-1]) + Vector((0.1 * sx, 0.28, 0.08))
            TG.spike(tuple(tip), tuple(tip + Vector((0, 0, 0.46))), 0.38, pal="A")
            TG.spike(tuple(tip), tuple(tip + Vector((0, 0, -0.46))), 0.38, pal="A")
    t.paint(s_fn((-4, 1.5, -1), (4, 6, 4), lambda X, Y, Z: Y > 1.6), "crim")
    t.paint(s_fn((-4, 2.1, -1), (4, 6, 4), lambda X, Y, Z: Y > 2.25), "orng")
    t.paint(s_fn((-4, 2.7, -1), (4, 6, 4), lambda X, Y, Z: Y > 2.8), "S")
    return p


@species
def NebulaDragon():
    """Blueprint row NebulaDragon + REF-150, REF-151: the Secret. Heavy purple dragon standing proud on four clawed
    legs, gold chest plates and pauldrons, big swept gold horns, a floating gold crown with a halo, a fierce snout with
    fangs, blazing cyan eyes, huge gold-boned wings with glowing constellations, back spines and a spiked mace tail."""
    A = SPEC["NebulaDragon"][5]
    CY = (110, 240, 255)
    p = new_pet("NebulaDragon", pitch=0.12, P2=(62, 28, 128), P3=(140, 84, 226), S2=(255, 232, 150), S3=(206, 140, 30),
                claw=(250, 248, 240), gum=(110, 20, 80), eye=(30, 10, 50), mem=(84, 40, 160))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.ell((0, -0.75, 2.75), (1.12, 1.0, 1.2), "P")                                           # deep chest
    v.cap((0, -0.5, 2.6), (0, 1.15, 2.1), 1.0, 0.88, "P")                                   # torso to hips
    for s in p.sides():
        v.cap((0.82, -0.95, 2.3), (0.9, -1.05, 0.5), 0.44, 0.34, "P")                       # foreleg
        v.ell((0.86, -0.92, 1.85), (0.5, 0.52, 0.62), "P")                                   # heavy forearm
        v.box((0.9, -1.22, 0.22), (0.4, 0.5, 0.22), "P2", rnd=0.12)                          # fore paw
        v.ell((0.84, 1.0, 1.85), (0.52, 0.78, 0.86), "P")                                    # haunch
        v.cap((0.88, 1.15, 1.3), (0.92, 1.3, 0.45), 0.36, 0.3, "P")                          # hind shin
        v.box((0.92, 1.08, 0.2), (0.38, 0.48, 0.2), "P2", rnd=0.12)                          # hind paw
        for dx in (-0.14, 0.14):
            v.cut(s_box((0.9 + dx, -1.72, 0.22), (0.025, 0.1, 0.3)))                         # toe notches
            v.cut(s_box((0.92 + dx, 0.6, 0.2), (0.025, 0.1, 0.3)))
        for dx in (-0.27, 0.0, 0.27):
            B.spike((0.9 + dx, -1.66, 0.14), (0.9 + dx, -1.98, 0.03), 0.14, pal="claw")      # claws
            B.spike((0.92 + dx, 0.64, 0.13), (0.92 + dx, 0.36, 0.03), 0.12, pal="claw")
        v.paint(s_ell((0.98, 1.05, 1.95), (0.5, 0.55, 0.42)), "S", only="P")                  # gold hip greave
        v.paint(s_fn((0.3, -2, 0.62), (1.4, 2, 0.86), lambda X, Y, Z: (Z > 0.62) & (Z < 0.86)), "S", only="P")  # gold bracers
        v.box((1.0, -0.8, 3.36), (0.44, 0.6, 0.16), "S", rnd=0.08, rot=(0, -26, 0), stud=True)   # pauldron (studs)
        v.box((1.04, -0.8, 3.26), (0.5, 0.66, 0.08), "S3", rnd=0.04, rot=(0, -26, 0))
    v.box((0, 0.45, 3.32), (0.5, 0.5, 0.1), "S", rnd=0.04, stud=True)                       # gold saddle (studs)
    v.paint(s_box((0, 0.45, 3.22), (0.62, 0.62, 0.08)), "S3", only="P")
    v.paint(s_ell((0, -1.45, 2.4), (0.8, 0.6, 1.15)), "S")                                   # gold chest
    v.paint(s_ell((0, 0.2, 1.3), (0.72, 1.3, 0.42)), "S")                                    # gold belly
    for z in (1.75, 2.15, 2.55, 2.95):
        v.paint(s_fn((-1, -2.5, z - 0.05), (1, 0, z + 0.05), lambda X, Y, Z, z=z: np.abs(Z - z) < 0.055), "S3", only="S")
    v.stamp(["...G...", "..GGG..", ".GGGGG.", "GGGGGGG", ".GGGGG.", "..GGG..", "...G..."], 0, 2.4,
            pal={"G": "A"}, into=BG)                                                         # cosmic heart core
    v.stamp_sides(["G.......G..", "...........", "....G......", "...........", "..........G", ".G........."],
                  0.3, 2.3, pal={"G": "A"}, into=BG)                                         # flank constellation
    for y, z, hgt in ((-0.25, 3.62, 0.5), (0.2, 3.38, 0.46), (0.62, 3.1, 0.42), (1.02, 2.94, 0.36)):
        B.spike((0, y, z - 0.12), (0, y + 0.24, z + hgt), 0.3, 0.2, pal="S")                 # gold back spines
    # head on a strong neck: skull, long snout, heavy gold brows, horns
    H = p.part("Head", motion="nod", pivot=(0, -0.9, 3.4))
    h = sculpt(p, H)
    h.cap((0, -0.8, 3.2), (0, -1.4, 4.2), 0.62, 0.5, "P")                                    # neck
    h.paint(s_cap((0, -1.15, 3.2), (0, -1.75, 4.1), 0.36), "S")                               # gold throat
    h.ell((0, -1.55, 4.66), (0.96, 0.92, 0.8), "P")                                         # skull
    h.cap((0, -1.9, 4.42), (0, -2.95, 4.32), 0.6, 0.46, "P", flat=(1, 1, 0.62))              # snout
    h.cut(s_box((0, -2.4, 3.95), (1.0, 0.8, 0.14)))                                          # mouth line
    h.box((0, -2.3, 4.08), (0.42, 0.42, 0.06), "gum")                                        # mouth cavity
    h.stamp(["n..n"], 0, 4.46, pal={"n": "P2"})                                               # nostrils
    for s in p.sides():
        h.box((0.44, -2.08, 5.3), (0.38, 0.2, 0.12), "S", rnd=0.06, rot=(0, -22, 0))        # heavy gold brow
        h.cap((0.7, -1.4, 4.5), (1.15, -0.9, 4.55), 0.2, 0.1, "S", flat=(1, 1, 0.6))         # cheek frill
        ribbon(h, [(0.46, -1.45, 5.1), (0.82, -1.2, 5.6), (1.18, -0.75, 6.05), (1.36, -0.2, 6.4)], 0.3, 0.13, "S")
        H.spike((1.36, -0.25, 6.4), (1.42, 0.25, 6.7), 0.2, pal="S")                         # horn tip
        h.paint(s_fn((0, -2, 5.3), (1.2, 1, 7), lambda X, Y, Z: (np.abs(Z - 5.85) < 0.06) | (np.abs(Z - 6.3) < 0.06)),
                "S3", only="S")                                                              # horn rings
    face_on(p, "Head", ["###..",
                        "GGG##",
                        "G##GG",
                        "G##GG",
                        ".GGG."], 0.44, 5.02, glow=CY)
    Fc = p.face("Head")
    arc_teeth(p, Fc, 0.46, 5, -2.94, 0.24, 4.1, 0.22)                                         # upper teeth
    for s in (-1, 1):
        Fc.prism([(-0.07, 0), (0.07, 0), (0, -0.34)], 0.1, (s * 0.52, -2.74, 4.1), pal="tooth", axis="y")  # fangs
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.6, 4.0))
    j = sculpt(p, J)
    j.cap((0, -1.6, 3.86), (0, -2.8, 3.82), 0.46, 0.36, "P", flat=(1, 1, 0.5))
    j.paint(s_fn((-1, -3, 3), (1, -1, 3.8), lambda X, Y, Z: Z < 3.76), "S")                  # gold chin
    j.paint(s_box((0, -2.2, 3.98), (0.32, 0.5, 0.06)), "gum")
    arc_teeth(p, p.face("Jaw"), 0.34, 4, -2.8, 0.2, 3.94, 0.16, down=False)
    # floating crown with gems and a halo
    Cr = p.part("Crown", parent="Head", motion="float", pivot=(0, -1.45, 5.4))
    c = sculpt(p, Cr, studs="")
    CG = sculpt(p, p.glowp("Crown", A), studs="")
    c.cyl((0, -1.45, 5.48), 0.5, 0.3, "S")
    c.cyl((0, -1.45, 5.36), 0.54, 0.1, "S3")
    for i in range(5):
        a = math.radians(90 + 72 * i)
        hh = 0.62 if i == 0 else 0.42
        c.cap((0.42 * math.cos(a), -1.45 - 0.42 * math.sin(a), 5.57),
              (0.48 * math.cos(a), -1.45 - 0.48 * math.sin(a), 5.62 + hh), 0.14, 0.06, "S")
    for i, a in enumerate((90, 18, 162)):
        r = math.radians(a)
        cut_to(c, CG, s_ell((0.5 * math.cos(r), -1.45 - 0.5 * math.sin(r), 5.5), 0.12), "A")    # gems
    p.glowp("Crown", A).ring(0.78, 0.9, 0.07, (0, -1.3, 6.5), rot=(10, 0, 0), pal="A", sides=16)  # halo
    # wings: gold arm and finger bones, deep purple membranes, glowing constellations
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.75, -0.1, 3.3))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        with p.at((0.75, -0.1, 3.3), (0, -24, 22)):
            wr = (1.9, 1.05)
            tips = [(3.4, 2.55), (4.1, 1.35), (3.9, 0.05), (3.0, -1.05), (1.6, -1.6)]
            outline = [(-0.2, 0.4), wr]
            for i, t in enumerate(tips):
                outline.append(t)
                nxt = tips[i + 1] if i + 1 < len(tips) else (0.1, -1.0)
                mid = ((t[0] + nxt[0]) / 2, (t[1] + nxt[1]) / 2)
                outline.append((wr[0] + (mid[0] - wr[0]) * 0.84, wr[1] + (mid[1] - wr[1]) * 0.84))
            outline.append((0.1, -1.0))
            memb = s_poly(outline, 0.0, 0.11, "y")
            w.add(memb, "mem")
            w.paint(s_fn((-1, -1, -2), (5, 1, 3), lambda X, Y, Z: (X - 1.9) ** 2 + (Z - 1.05) ** 2 > 1.6 ** 2), "P3")
            w.paint(s_fn((-1, -1, -2), (5, 1, 3), lambda X, Y, Z: (X - 1.9) ** 2 + (Z - 1.05) ** 2 < 0.9 ** 2), "P2")
            w.cap((-0.3, -0.05, 0.3), (1.9, -0.05, 1.05), 0.2, 0.15, "S")
            for t in tips:
                w.cap((1.9, -0.1, 1.05), (t[0], -0.1, t[1]), 0.11, 0.08, "P2", flat=(1, 1.4, 1))  # finger bones
            w.cap((1.9, -0.05, 1.05), (2.05, -0.05, 1.7), 0.16, 0.06, "S")                    # wrist claw
            stars = [(2.35, 0.0), (2.9, 0.55), (3.25, 0.15), (2.7, -0.55), (1.35, -0.45), (3.0, 1.55)]
            for (x0, z0), (x1, z1) in zip(stars, stars[1:]):
                w.paint(s_all(memb, s_cap((x0, -0.2, z0), (x1, -0.2, z1), 0.085, flat=(1, 5, 1))), "S", only=["mem", "P3", "P2"])
            for (x0, z0) in stars:
                cut_to(w, WG, s_all(memb, s_ell((x0, 0, z0), (0.15, 0.3, 0.15))), "A")
    # tail: tapering, gold spines, spiked gold mace
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.5, 2.0))
    t = sculpt(p, T_)
    ribbon(t, [(0, 1.3, 2.05), (0, 2.3, 1.55), (0, 3.2, 1.4), (0, 3.9, 1.75), (0, 4.3, 2.35)], 0.62, 0.22, "P")
    t.paint(s_fn((-1, 1.4, 0), (1, 5, 1.62), lambda X, Y, Z: Z < 1.46 + 0.3 * np.maximum(Y - 3.0, 0)), "S")  # gold underside
    for y, z in ((2.2, 2.0), (3.0, 1.85), (3.7, 2.05)):
        T_.spike((0, y, z - 0.1), (0, y + 0.2, z + 0.36), 0.24, 0.16, pal="S")
    t.ell((0, 4.4, 2.6), (0.44, 0.44, 0.44), "S")                                            # mace
    t.paint(s_ell((0, 4.4, 2.6), (0.46, 0.46, 0.12)), "S3")
    for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 1, 0), (0, 0.7, -0.7), (0, -0.4, 0.9)):
        c0 = Vector((0, 4.4, 2.6)) + Vector(d) * 0.36
        T_.spike(tuple(c0), tuple(Vector((0, 4.4, 2.6)) + Vector(d) * 0.78), 0.22, pal="S2")
    return p
