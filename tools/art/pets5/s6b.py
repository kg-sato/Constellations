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
    """Blueprint row GalaxyShark + REF-144, REF-145 (colours and features only). Built to a great white: body 5.9 long,
    deepest (1.45, a quarter of the length) a third back from the nose, width 0.8 of the depth; conical pointed snout,
    underslung jaw behind the snout tip, small eye just behind the snout, five gill slits ahead of the pectorals; tall
    triangular first dorsal over the pectorals, long sickle pectorals, small second dorsal, pelvic and anal fins, a
    keeled tail stock and a lunate tail with the upper lobe longer. Dark purple top, pale belly (countershading)
    with a ragged line, star specks, magenta glowing fin tips and gill slits."""
    Sc = SPEC["GalaxyShark"][4]
    p = new_pet("GalaxyShark", pitch=0.09, belly=(226, 216, 246), D=(70, 34, 140), P2=(132, 78, 220),
                gum=(150, 30, 100), eye=(24, 10, 40), star=(255, 255, 255))
    B = p.part("Body", motion="swim")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", Sc), studs="")
    v.ell((0, -0.55, 1.5), (0.6, 1.75, 0.72), "P")                                           # torpedo front
    v.cap((0, 0.3, 1.52), (0, 2.45, 1.6), 0.62, 0.15, "P", flat=(0.95, 1, 1))                 # taper to the tail
    v.cap((0, 2.0, 1.6), (0, 2.55, 1.6), 0.08, 0.08, "P", flat=(4.0, 1, 1))                   # tail keels
    belly = s_fn((-2, -3, 0), (2, 3, 1.6), lambda X, Y, Z: Z < 1.33 + 0.05 * np.sin(Y * 5.0) + 0.04 * Y)
    v.paint(belly, "belly")                                                                  # countershading
    v.paint(s_fn((-1, -3, 1.9), (1, 3, 2.4), lambda X, Y, Z: Z > 2.0), "D", only="P")       # dark back
    dors = s_poly([(-0.55, 2.0), (0.6, 2.0), (0.36, 2.25), (0.3, 2.7), (0.36, 3.1), (0.05, 2.75), (-0.3, 2.3)], 0, 0.1)
    v.add(dors, "D")
    cut_to(v, BG, s_all(dors, s_fn((-1, -1, 2.85), (1, 1, 3.3), lambda X, Y, Z: Z > 2.86)), "A")
    v.add(s_poly([(1.65, 1.78), (2.05, 1.78), (2.12, 2.18)], 0, 0.1), "D")                    # second dorsal
    v.add(s_poly([(1.6, 1.5), (2.05, 1.5), (2.2, 1.12), (2.0, 1.2)], 0, 0.1), "P")                   # anal fin
    for s in p.sides():
        v.add(s_poly([(0.6, 1.2), (1.1, 1.2), (1.3, 0.86), (1.05, 0.95)], 0.2, 0.1), "P")              # pelvic fins
    v.box((0, -0.85, 2.2), (0.38, 0.38, 0.06), "D", rnd=0.03, stud=True)                               # small mount plate (studs)
    v.stamp_sides(["G.G.G.G.G", "G.G.G.G.G", "G.G.G.G.G", "G.G.G.G.G", "G.G.G.G.G"], -0.95, 1.5,
                  pal={"G": "A"}, into=BG)                                                   # five gill slits
    v.stamp_sides(["A.........A..", ".............", "....A........", "...........A.", ".A..........."],
                  0.4, 1.8, pal={"A": "star"})                                               # star specks
    v.stamp(["A.....", "...A..", "......", ".A...A", "....A."], 0, 0.6, pal={"A": "star"}, side="top")
    # head: the front of the torpedo, conical pointed snout, small eyes on the sides, mouth under the snout
    H = p.part("Head", motion="nod", pivot=(0, -1.2, 1.5))
    h = sculpt(p, H)
    h.cap((0, -1.3, 1.5), (0, -2.62, 1.56), 0.62, 0.14, "P", flat=(0.95, 1, 1.05))           # snout cone
    h.paint(s_fn((-2, -3, 0), (2, -1, 1.5), lambda X, Y, Z: Z < 1.36 + 0.06 * (Y + 2.6)), "belly")
    h.paint(s_fn((-1, -3, 1.8), (1, -1, 2.4), lambda X, Y, Z: Z > 1.98), "D", only="P")
    h.cut(s_ell((0, -1.95, 1.08), (0.44, 0.45, 0.16)))                                       # mouth gape
    h.add(s_ell((0, -1.85, 1.2), (0.36, 0.34, 0.08)), "gum")
    for mir in (False, True):
        h.stamp(["##", "##"], -2.06, 1.68, into=sculpt(p, p.face("Head"), ao=0.0, studs=""), mirror=mir,
                side="right" if mir else "left")                                             # small dark eye
        h.stamp(["G."], -2.06, 1.72, pal={"G": "eye"}, into=sculpt(p, p.glowp("Head", Sc), ao=0.0, studs=""),
                mirror=mir, side="right" if mir else "left")                                 # glint
    arc_teeth(p, p.face("Head"), 0.34, 6, -2.28, 0.36, 1.2, 0.14)                            # upper teeth
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.3, 1.1))
    j = sculpt(p, J)
    j.cap((0, -1.2, 1.06), (0, -2.15, 1.02), 0.4, 0.18, "belly", flat=(1, 1, 0.42))
    j.paint(s_ell((0, -1.85, 1.12), (0.3, 0.3, 0.06)), "gum")
    arc_teeth(p, p.face("Jaw"), 0.28, 5, -2.12, 0.3, 1.04, 0.11, down=False)                 # lower teeth
    # long sickle pectoral fins, low on the sides, swept back, glowing tips
    for s in p.sides():
        nm = "FinL" if s > 0 else "FinR"
        F = p.part(nm, motion="flap", pivot=(0.5, -0.85, 1.15))
        f = sculpt(p, F)
        FG = sculpt(p, p.glowp(nm, Sc), studs="")
        with p.at((0.5, -0.85, 1.15), (0, 22, 0)):
            fin = s_poly([(-0.25, -0.45), (0.6, -0.25), (1.35, 0.25), (1.75, 0.75), (1.2, 0.55), (0.4, 0.35), (-0.25, 0.35)],
                         0, 0.08, "z")
            f.add(fin, "P")
            f.paint(s_all(fin, s_fn((-1, -1, -1), (3, 2, 0), lambda X, Y, Z: Z < 0)), "belly")
            cut_to(f, FG, s_all(fin, s_fn((1.2, -1, -1), (2.2, 1.2, 1), lambda X, Y, Z: X + 0.3 * Y > 1.55)), "A")
    # lunate tail, upper lobe longer, glowing tips
    T_ = p.part("Tail", motion="swish", pivot=(0, 2.25, 1.6))
    t = sculpt(p, T_)
    TG = sculpt(p, p.glowp("Tail", Sc), studs="")
    t.cap((0, 2.1, 1.6), (0, 2.75, 1.66), 0.2, 0.12, "P")
    tail = s_poly([(2.55, 1.6), (2.75, 2.05), (3.05, 2.55), (3.45, 3.0), (3.25, 2.3), (3.0, 1.7), (3.15, 1.15),
                   (3.35, 0.55), (2.95, 0.95), (2.65, 1.3)], 0, 0.08)
    t.add(tail, "D")
    cut_to(t, TG, s_all(tail, s_fn((-1, 3.0, 2.6), (1, 3.6, 3.1), lambda X, Y, Z: Z > 2.72)), "A")
    cut_to(t, TG, s_all(tail, s_fn((-1, 3.0, 0.4), (1, 3.6, 0.9), lambda X, Y, Z: Z < 0.82)), "A")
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



def limb(sc, pts, rads, pal):
    """a jointed limb: capsules through the joint points pts with radius rads[i] at each joint"""
    for i in range(len(pts) - 1):
        sc.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal)

@species
def StarlightPhoenix():
    """Blueprint row StarlightPhoenix + REF-148, REF-149 (colours and features only). Built to a raptor (eagle) body
    with a phoenix's long neck and tail: torso 1.7 long and deep in the chest, held upright at about 30 degrees; neck
    about half the torso in an S; small head (0.8 long) with a brow ridge, small forward eyes and a hooked beak 0.4 of
    the head; feathered thighs, thin gold tarsi with three toes forward, one back and talons; wings half raised with
    real anatomy: arm (humerus, forearm, hand), primaries on the hand, secondaries along the forearm, greater and
    median coverts stepped over them; tail feathers twice the torso length. Magenta body (P), gold (S) beak, legs and
    bib, crimson / orange / gold wing gradient, white star glow."""
    W_ = (255, 255, 255)
    GOLD = (255, 200, 60)
    EYE = (255, 214, 96)
    p = new_pet("StarlightPhoenix", pitch=0.08, gold=(255, 200, 60), S2=(255, 226, 120), crim=(226, 40, 96),
                orng=(255, 128, 44), m2=(236, 50, 150), D=(150, 26, 110), eye=(40, 10, 30), claw=(255, 246, 220))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", W_), studs="")
    v.ell((0, -0.15, 2.9), (0.74, 0.72, 0.86), "P", rot=(-20, 0, 0))                          # deep chest
    v.cap((0, -0.05, 2.6), (0, 0.45, 1.8), 0.66, 0.44, "P")                                   # belly to vent
    v.paint(s_ell((0, -0.75, 2.85), (0.48, 0.3, 0.62)), "S")                                  # gold breast
    for z in (2.5, 2.75, 3.0, 3.25):
        v.paint(s_fn((-1, -1.2, z - 0.05), (1, -0.4, z + 0.05), lambda X, Y, Z, z=z: np.abs(Z - z - 0.1 * np.abs(X)) < 0.04),
                "S2", only="S")                                                               # breast feather rows
    v.stamp(["..G..", ".GGG.", "..G.."], 0, 2.95, pal={"G": "A"}, into=BG)                    # star core
    v.box((0, 0.66, 2.45), (0.38, 0.06, 0.38), "S", rnd=0.03, stud=True)                       # back plate (studs)
    for s in p.sides():
        lg = leg1(p, s, "", (0.32, 0.2, 1.7), 0.22, "crim")
        lg.ell((0.32, 0.2, 1.5), (0.27, 0.32, 0.55), "crim")                                  # feathered trousers (the thigh)
        lg.cap((0.32, 0.25, 1.45), (0.34, 0.12, 0.32), 0.09, 0.07, "S")                       # thin tarsus
        for dx, dy in ((-0.14, -0.34), (0.0, -0.4), (0.14, -0.34), (0.0, 0.24)):
            lg.cap((0.34, 0.1, 0.26), (0.34 + dx, 0.1 + dy, 0.2), 0.07, 0.05, "S")           # toes
            lg.part.spike((0.34 + dx, 0.1 + dy * 1.12, 0.22), (0.34 + dx * 1.2, 0.1 + dy * 1.4, 0.04), 0.06, pal="claw")  # talons
    # head on a long S neck: small skull, brow ridge, small glowing eyes, long hooked beak, crest, halo
    H = p.part("Head", motion="nod", pivot=(0, -0.35, 3.45))
    h = sculpt(p, H)
    HG = sculpt(p, p.glowp("Head", EYE), studs="")
    limb(h, [(0, -0.3, 3.3), (0, -0.55, 3.85), (0, -0.5, 4.35), (0, -0.7, 4.75)], [0.36, 0.28, 0.24, 0.24], "P")  # neck
    h.ell((0, -0.86, 4.86), (0.32, 0.46, 0.31), "P")                                          # skull
    h.cap((0, -1.16, 4.9), (0, -1.56, 4.78), 0.15, 0.08, "S")                               # beak
    h.cap((0, -1.54, 4.8), (0, -1.6, 4.6), 0.08, 0.05, "S")                                # hook
    h.cap((0, -1.14, 4.74), (0, -1.38, 4.7), 0.08, 0.05, "orng")                              # lower beak
    for s in p.sides():
        h.cap((0.16, -0.96, 5.1), (0.22, -1.16, 5.0), 0.06, 0.05, "S")                      # brow ridge
    for mir in (False, True):
        h.stamp(["#G", "GG"], -1.04, 4.96, pal={"G": "eye"}, into=HG, mirror=mir, side="right" if mir else "left")
    for dx, tip in ((0.0, (0.0, 0.0, 5.75)), (0.12, (0.25, 0.15, 5.5)), (-0.12, (-0.25, 0.15, 5.5))):
        ribbon(h, [(dx * 0.5, -0.8, 5.08), (dx, -0.55, 5.35), tip], 0.12, 0.08, "S", flat=(0.8, 1, 1))  # crest
    HG.cap((0, -0.95, 5.12), (0, -0.96, 5.16), 0.05, 0.05, "A")                              # crest gem
    p.glowp("Head", EYE).ring(0.55, 0.62, 0.05, (0, -0.45, 5.0), rot=(90, 0, 0), pal="A", sides=16)  # halo
    # wings, half raised: arm, secondaries, primaries, greater and median coverts
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.48, 0.05, 3.35))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, GOLD), studs="")
        with p.at((0.48, 0.05, 3.35), (0, -22, 24)):
            sh, el, wr, tp = (0.0, 0.0), (1.0, 0.35), (1.9, 0.75), (2.7, 1.05)
            for k in range(7):                                                               # primaries on the hand
                t = k / 6.0
                base = (wr[0] + (tp[0] - wr[0]) * t, wr[1] + (tp[1] - wr[1]) * t)
                w.add(s_poly(feather(base, -70 + 12 * k, 1.5 + 0.5 * t, 0.36, 0.3), 0.1, 0.07, "y"), "orng")
            for k in range(6):                                                               # secondaries
                t = k / 5.0
                base = (el[0] * 0.4 + (wr[0] - el[0] * 0.4) * t, el[1] * 0.4 + (wr[1] - el[1] * 0.4) * t)
                w.add(s_poly(feather(base, -96 + 4 * k, 1.25, 0.42, 0.4), 0.06, 0.07, "y"), "crim")
            w.paint(s_fn((-1, -1, -3), (5, 1, 3), lambda X, Y, Z: ((X - 1.9) ** 2 + (Z - 0.75) ** 2 > 1.45 ** 2) & (X > 2.0)), "S")
            for k in range(7):                                                               # greater coverts
                t = k / 6.0
                base = (0.3 + 2.1 * t, 0.15 + 0.8 * t)
                w.add(s_poly(feather(base, -92 + 14 * t, 0.7, 0.42, 0.4), -0.07, 0.07, "y"), "orng")
            for k in range(7):                                                               # median coverts
                t = k / 6.0
                base = (0.2 + 2.2 * t, 0.12 + 0.85 * t)
                w.add(s_poly(feather(base, -92 + 14 * t, 0.38, 0.42, 0.4), -0.18, 0.07, "y"), "crim")
            limb(w, [(-0.2, -0.12, -0.05), (el[0], -0.12, el[1]), (wr[0], -0.12, wr[1]), (tp[0], -0.12, tp[1])],
                 [0.2, 0.15, 0.12, 0.08], "P")                                                # arm, lesser coverts
            cut_to(w, WG, s_fn((-1, -1, -3), (5, 1, 3), lambda X, Y, Z: ((X - 1.9) ** 2 + (Z - 0.75) ** 2 > 1.7 ** 2) & (X > 2.6)), "A")
    # long trailing tail feathers with diamond star tips
    T_ = p.part("Tail", motion="stream", pivot=(0, 0.45, 1.85))
    t = sculpt(p, T_)
    TG = p.glowp("Tail", W_)
    for yaw, L in ((-16, 0.88), (-6, 1.0), (6, 1.0), (16, 0.88)):
        with p.at((0, 0.45, 1.85), (0, 0, yaw)):
            pts = [(0, 0, 0), (0, 0.8 * L, -0.7), (0, 1.8 * L, -1.15), (0, 2.9 * L, -1.2), (0, 3.7 * L, -0.85)]
            ribbon(t, pts, 0.22, 0.12, "P", flat=(1.7, 1, 0.42))
            if abs(yaw) > 10:
                tip = Vector(pts[-1]) + Vector((0, 0.22, 0.05))
                TG.spike(tuple(tip), tuple(tip + Vector((0, 0, 0.3))), 0.26, pal="A")
                TG.spike(tuple(tip), tuple(tip + Vector((0, 0, -0.3))), 0.26, pal="A")
    t.paint(s_fn((-4, 1.0, -1), (4, 6, 4), lambda X, Y, Z: Y > 1.2), "crim")
    t.paint(s_fn((-4, 1.8, -1), (4, 6, 4), lambda X, Y, Z: Y > 2.0), "orng")
    t.paint(s_fn((-4, 2.6, -1), (4, 6, 4), lambda X, Y, Z: Y > 2.8), "S")
    return p


def side_teeth(part, x, y0, y1, n, z, h, down=True, depth=0.06):
    """a row of white wedge teeth along y on the plane x (a jaw line seen from the side)"""
    w = (y1 - y0) / n
    for i in range(n):
        yc = y0 + w * (i + 0.5)
        pts = [(yc - w * 0.45, z), (yc + w * 0.45, z), (yc, z - h if down else z + h)]
        part.prism(pts, depth, (x, 0, 0), pal="tooth", axis="x")


@species
def NebulaDragon():
    """Blueprint row NebulaDragon + REF-150, REF-151 (colours and features only). Built to a western dragon planted on
    four legs: shoulder height 2.9, shoulder to hip 2.4, deep chest and a waist; an arched neck as long as the body;
    a reptile head 1.25 long (about half the body length is too much; this is 0.5 of the shoulder-to-hip length) with
    a long snout, a jaw line with teeth, nostrils, brow ridges and horns growing back from the skull; front legs with
    elbow and wrist, hind legs with stifle and hock, clawed feet; wings springing from the shoulders with arm, wrist
    claw and four fingers holding the membrane back to the flank; a tail twice the body length curling round to the
    side, ending in the gold mace. Purple (P) with darker scale rows, gold (S) belly scutes, horns, crown and armour,
    magenta (A) glowing constellations, cyan eyes."""
    A = SPEC["NebulaDragon"][5]
    CY = (110, 240, 255)
    p = new_pet("NebulaDragon", pitch=0.105, P2=(62, 28, 128), P3=(140, 84, 226), S2=(255, 232, 150),
                S3=(206, 140, 30), claw=(250, 248, 240), gum=(110, 20, 80), eye=(30, 10, 50), mem=(84, 40, 160))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.ell((0, -0.95, 2.35), (0.86, 0.95, 0.86), "P")                                          # deep chest
    v.cap((0, -0.5, 2.35), (0, 1.15, 2.15), 0.78, 0.68, "P")                                 # barrel
    v.ell((0, 1.3, 2.15), (0.74, 0.72, 0.7), "P")                                            # hips
    v.cut(s_ell((0, 0.35, 1.15), (1.0, 0.8, 0.36)))                                          # waist
    v.paint(s_fn((-2, -2.5, 0), (2, 2.4, 1.95), lambda X, Y, Z: Z < 1.86 - 0.2 * np.clip(-Y - 0.8, 0, 1)), "S")  # gold belly
    v.paint(s_fn((-2, -2.5, 0), (2, 2.4, 1.95),
                 lambda X, Y, Z: (np.mod(Y + 3.0, 0.3) < 0.07) & (Z < 1.86 - 0.2 * np.clip(-Y - 0.8, 0, 1))), "S3", only="S")  # scutes
    v.paint(s_fn((-0.3, -2, 2.9), (0.3, 2.2, 3.4), lambda X, Y, Z: np.abs(X) < 0.22), "P2", only="P")   # dark spine stripe
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.6, -1.05, 2.35), (0.7, -0.72, 1.35), (0.7, -1.0, 0.55), (0.7, -1.12, 0.2)],
                      [0.42, 0.32, 0.22, 0.22], "P")                                         # foreleg: elbow, wrist
        fl.ell((0.7, -1.26, 0.13), (0.26, 0.34, 0.13), "P2")                                  # fore foot
        v.ell((0.62, 1.25, 1.95), (0.42, 0.66, 0.72), "P")                                    # thigh
        hu, hl = leg2(p, s, "H", [(0.64, 1.2, 1.7), (0.66, 0.92, 1.25), (0.66, 1.62, 0.72), (0.66, 1.48, 0.2)],
                      [0.36, 0.28, 0.2, 0.2], "P")                                           # hind: stifle, hock
        hl.ell((0.66, 1.34, 0.12), (0.24, 0.32, 0.12), "P2")                                  # hind foot
        fl.paint(s_fn((0.3, -2, 0.55), (1.2, 0, 0.72), lambda X, Y, Z: (Z > 0.55) & (Z < 0.72)), "S", only="P")   # gold bracer
        for dx in (-0.13, 0.13):
            fl.cut(s_box((0.7 + dx, -1.6, 0.13), (0.025, 0.1, 0.2)))                         # toes
            hl.cut(s_box((0.66 + dx, 1.02, 0.12), (0.025, 0.1, 0.2)))
        for dx in (-0.2, 0.0, 0.2):
            fl.part.spike((0.7 + dx, -1.58, 0.1), (0.7 + dx, -1.82, 0.02), 0.09, pal="claw")  # claws
            hl.part.spike((0.66 + dx, 1.04, 0.09), (0.66 + dx, 0.82, 0.02), 0.08, pal="claw")
        for q in (v, fu):
            q.paint(s_ell((0.62, -0.95, 2.85), (0.4, 0.5, 0.32)), "S", only="P")              # gold shoulder guard
    v.box((0, 0.65, 3.0), (0.4, 0.42, 0.07), "S", rnd=0.03, stud=True)                      # gold saddle (studs)
    v.paint(s_box((0, 0.65, 2.92), (0.5, 0.52, 0.06)), "S3", only="P")
    v.stamp(["..G..", ".GGG.", "GGGGG", ".GGG.", "..G.."], 0, 2.2, pal={"G": "A"}, into=BG)   # cosmic heart core
    v.stamp_sides(["G.......G", ".........", "....G....", ".........", "........G", ".G......."],
                  0.25, 2.45, pal={"G": "A"}, into=BG)                                       # flank constellation
    for y, z, hgt in ((-0.45, 3.2, 0.36), (0.0, 3.08, 0.34), (1.35, 2.9, 0.28)):
        B.spike((0, y, z - 0.12), (0, y + 0.2, z + hgt), 0.22, 0.14, pal="S")                # gold back spines
    # head on an arched neck: reptile skull, long snout, jaw line with teeth, nostrils, brow ridges, horns
    H = p.part("Head", motion="nod", pivot=(0, -1.35, 2.8))
    h = sculpt(p, H)
    limb(h, [(0, -1.3, 2.65), (0, -1.85, 3.45), (0, -2.0, 4.2), (0, -2.35, 4.72)], [0.56, 0.46, 0.38, 0.34], "P")  # neck
    h.paint(s_fn((-1, -3, 2.4), (1, -1.3, 4.6), lambda X, Y, Z: Y < -1.55 - 0.45 * (Z - 2.6) / 1.6 - 0.22), "S")  # gold throat
    h.ell((0, -2.62, 4.9), (0.45, 0.52, 0.38), "P")                                          # skull
    h.cap((0, -2.85, 4.82), (0, -3.66, 4.66), 0.33, 0.22, "P", flat=(1, 1, 0.78))              # long snout
    h.cut(s_box((0, -3.2, 4.53), (0.5, 0.6, 0.05)))                                          # jaw line
    h.add(s_box((0, -3.05, 4.54), (0.16, 0.45, 0.04)), "gum")
    h.stamp(["n.n"], 0, 4.76, pal={"n": "P2"}, side="front")                                 # nostrils
    for s in p.sides():
        h.cap((0.24, -2.9, 5.12), (0.34, -2.45, 5.22), 0.09, 0.07, "S")                     # brow ridge
        ribbon(h, [(0.24, -2.4, 5.1), (0.4, -2.05, 5.48), (0.55, -1.55, 5.72), (0.62, -1.02, 5.8)], 0.17, 0.07, "S")  # horn
        H.spike((0.62, -1.06, 5.8), (0.64, -0.7, 5.84), 0.12, pal="S")
        ribbon(h, [(0.38, -2.35, 4.8), (0.6, -2.0, 4.88), (0.76, -1.72, 4.98)], 0.11, 0.08, "S")  # cheek frill horn
        side_teeth(p.face("Head"), 0.17, -3.5, -2.75, 5, 4.52, 0.1)                          # upper teeth along the jaw
        p.face("Head").prism([(-3.44, 4.52), (-3.36, 4.52), (-3.4, 4.34)], 0.06, (0.2, 0, 0), pal="tooth", axis="x")  # fang
    HG = sculpt(p, p.glowp("Head", CY), studs="")
    for mir in (False, True):
        h.stamp(["#G", "GG"], -2.88, 5.0, pal={"G": "eye"}, into=HG, mirror=mir, side="right" if mir else "left")
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -2.5, 4.5))
    j = sculpt(p, J)
    j.cap((0, -2.45, 4.45), (0, -3.5, 4.42), 0.26, 0.15, "P", flat=(1, 1, 0.5))
    j.paint(s_fn((-1, -3.7, 4.0), (1, -2.2, 4.42), lambda X, Y, Z: Z < 4.38), "S")
    for s in p.sides():
        side_teeth(p.face("Jaw"), 0.14, -3.4, -2.8, 4, 4.5, 0.08, down=False)
    # floating crown and halo between the horns
    Cr = p.part("Crown", parent="Head", motion="float", pivot=(0, -2.45, 5.3))
    c = sculpt(p, Cr, studs="")
    CG = sculpt(p, p.glowp("Crown", A), studs="")
    c.cyl((0, -2.45, 5.36), 0.27, 0.16, "S")
    for i in range(5):
        a = math.radians(90 + 72 * i)
        c.cap((0.22 * math.cos(a), -2.45 - 0.22 * math.sin(a), 5.42),
              (0.26 * math.cos(a), -2.45 - 0.26 * math.sin(a), 5.6 + (0.14 if i == 0 else 0.0)), 0.07, 0.05, "S")
    cut_to(c, CG, s_ell((0, -2.72, 5.36), 0.08), "A")                                         # gem
    p.glowp("Crown", A).ring(0.46, 0.53, 0.05, (0, -2.3, 5.98), rot=(10, 0, 0), pal="A", sides=16)  # halo
    # wings from the shoulders: gold arm, wrist claw, dark fingers, membrane to the flank, glowing constellations
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.5, -0.65, 3.0))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        with p.at((0.5, -0.65, 3.0), (0, -30, 26)):
            el, wr = (0.95, 0.95), (2.0, 1.55)
            tips = [(3.35, 2.25), (3.75, 1.05), (3.35, -0.1), (2.5, -0.85)]
            outline = [(-0.1, 0.25), el, wr]
            for i, t in enumerate(tips):
                outline.append(t)
                nxt = tips[i + 1] if i + 1 < len(tips) else (0.2, -1.0)
                mid = ((t[0] + nxt[0]) / 2, (t[1] + nxt[1]) / 2)
                outline.append((wr[0] + (mid[0] - wr[0]) * 0.86, wr[1] + (mid[1] - wr[1]) * 0.86))
            outline.append((0.2, -1.0))
            memb = s_poly(outline, 0.0, 0.1, "y")
            w.add(memb, "mem")
            w.paint(s_fn((-1, -1, -2), (5, 1, 3), lambda X, Y, Z: (X - 2.0) ** 2 + (Z - 1.55) ** 2 > 1.7 ** 2), "P3")
            w.paint(s_fn((-1, -1, -2), (5, 1, 3), lambda X, Y, Z: (X - 2.0) ** 2 + (Z - 1.55) ** 2 < 1.0 ** 2), "P2")
            limb(w, [(-0.2, -0.08, 0.0), (el[0], -0.08, el[1]), (wr[0], -0.08, wr[1])], [0.2, 0.15, 0.13], "S")   # arm
            w.cap((wr[0], -0.08, wr[1]), (wr[0] + 0.12, -0.08, wr[1] + 0.42), 0.1, 0.05, "S")  # wrist claw
            for t in tips:
                w.cap((wr[0], -0.1, wr[1]), (t[0], -0.1, t[1]), 0.1, 0.07, "P2", flat=(1, 1.4, 1))   # fingers
            stars = [(2.35, 0.45), (2.85, 0.95), (3.2, 0.55), (2.75, -0.1), (1.5, -0.35), (3.0, 1.7)]
            for (x0, z0), (x1, z1) in zip(stars, stars[1:]):
                w.paint(s_all(memb, s_cap((x0, -0.2, z0), (x1, -0.2, z1), 0.085, flat=(1, 5, 1))), "S",
                        only=["mem", "P3", "P2"])
            for (x0, z0) in stars:
                cut_to(w, WG, s_all(memb, s_ell((x0, 0, z0), (0.14, 0.3, 0.14))), "A")
    # long tail curling round to the side, gold spines, spiked mace
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.85, 2.1))
    t = sculpt(p, T_)
    pts = [(0, 1.75, 2.15), (0, 2.6, 1.7), (0.15, 3.35, 1.2), (0.6, 3.95, 0.85), (1.3, 4.2, 0.7), (2.0, 4.0, 0.72),
           (2.5, 3.5, 0.85)]
    ribbon(t, pts, 0.58, 0.16, "P")
    t.paint(s_fn((-1, 1.6, 0), (3, 5, 1.6), lambda X, Y, Z: Z < 0.72 + 0.5 * np.clip(3.4 - Y, 0, 2)), "S")   # gold underside
    for (y, z, x) in ((2.3, 2.3, 0.0), (2.95, 1.85, 0.06), (3.55, 1.4, 0.3)):
        T_.spike((x, y, z - 0.08), (x, y + 0.18, z + 0.26), 0.18, 0.12, pal="S")
    c0 = Vector((2.62, 3.32, 0.9))
    t.ell(tuple(c0), (0.3, 0.3, 0.3), "S")                                                  # mace
    t.paint(s_ell(tuple(c0), (0.32, 0.32, 0.08)), "S3")
    for d in ((1, 0, 0), (0, 0, 1), (0, -1, 0), (0.7, -0.7, 0), (0, 0.7, 0.7), (0.7, 0, 0.7)):
        T_.spike(tuple(c0 + Vector(d) * 0.24), tuple(c0 + Vector(d) * 0.56), 0.16, pal="S2")
    return p
