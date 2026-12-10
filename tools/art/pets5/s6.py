"""Section 6, Zodiac Nebula: GalaxyShark, CosmicLion, StarlightPhoenix, NebulaDragon (Day 6 voxel sculpts)."""
import math

from petkit import *


@species
def CosmicLion():
    """Blueprint row CosmicLion + References/D_V1_24_Pets/REF-146, REF-147: proud heavy lion, gold face and armour,
    royal purple torso and three-layer mane with glowing magenta tips, jaw with fangs, star-tuft tail."""
    A = SPEC["CosmicLion"][5]
    p = new_pet("CosmicLion", pitch=0.1, cream=(255, 232, 160), plum=(64, 28, 104), S2=(160, 92, 232),
                mag=(226, 96, 214), gum=(120, 36, 86), claw=(250, 248, 240), D=(206, 132, 30), eye=(52, 20, 70))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    for s in p.sides():
        v.cap((0.74, -1.02, 1.9), (0.74, -1.08, 0.4), 0.46, 0.38, "S")                     # foreleg
        v.box((0.74, -1.26, 0.21), (0.5, 0.62, 0.21), "P", rnd=0.12)                         # gold paw
        v.ell((0.8, 1.2, 1.62), (0.52, 0.8, 0.84), "S")                                      # haunch
        v.cap((0.82, 1.3, 1.2), (0.82, 1.42, 0.38), 0.36, 0.32, "S")                         # hind shin
        v.box((0.82, 1.24, 0.2), (0.46, 0.58, 0.2), "P", rnd=0.12)                           # gold hind paw
        for dx in (-0.17, 0.17):
            v.cut(s_box((0.74 + dx, -1.84, 0.21), (0.03, 0.1, 0.3)))                         # toe notches
            v.cut(s_box((0.82 + dx, 0.7, 0.2), (0.03, 0.1, 0.3)))
        for dx in (-0.33, 0.0, 0.33):
            B.spike((0.74 + dx, -1.84, 0.14), (0.74 + dx, -2.12, 0.04), 0.15, pal="claw")    # claws
            B.spike((0.82 + dx, 0.7, 0.14), (0.82 + dx, 0.44, 0.04), 0.13, pal="claw")
    v.cap((0, -0.9, 2.3), (0, 1.25, 2.1), 1.06, 0.88, "S")                                   # torso, deep chest
    v.paint(s_fn((-2, -3, 0.74), (2, 0, 1.14), lambda X, Y, Z: (Z > 0.74) & (Z < 1.14)), "P", only="S")   # bracers
    v.paint(s_ell((0, -1.7, 2.2), (0.84, 0.6, 0.9)), "P")                                    # gold chest
    v.paint(s_ell((0, 0.2, 1.3), (0.7, 1.4, 0.5)), "plum")                                   # dark belly
    v.box((0, -1.88, 2.0), (0.6, 0.14, 0.62), "P", rnd=0.08, stud=True)                      # chest plate
    v.box((0, 0.3, 3.1), (0.72, 0.88, 0.12), "P", rnd=0.06, stud=True)                       # saddle plate
    v.paint(s_box((0, 0.3, 3.0), (0.86, 1.02, 0.2)), "D", only="S")                          # dark gold saddle rim
    for s in p.sides():
        v.box((1.02, -0.86, 3.0), (0.4, 0.6, 0.16), "P", rnd=0.08, rot=(0, -22, 0), stud=True)   # pauldron
    G = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp(["...G...",
             "...G...",
             "..GGG..",
             "GGGGGGG",
             "..GGG..",
             "...G...",
             "...G..."], 0, 1.98, pal={"G": "A"}, into=G, skip=-2.05)                      # star core on the chest plate
    v.stamp_sides(["G.....G",
                   ".......",
                   "...G...",
                   ".......",
                   ".G....."], 0.55, 2.3, pal={"G": "A"}, into=G)                            # constellation on the flanks
    # head: big carved gold face
    H = p.part("Head", motion="nod", pivot=(0, -1.35, 3.0))
    h = sculpt(p, H)
    h.box((0, -2.0, 3.55), (0.95, 0.78, 0.86), "P", rnd=0.4)                                 # skull
    for s in p.sides():
        h.ell((0.72, -2.1, 3.12), (0.36, 0.42, 0.34), "P")                                   # cheek ruff
        h.ell((0.78, -1.72, 4.42), (0.3, 0.2, 0.32), "P")                                    # ear
        h.paint(s_ell((0.78, -1.86, 4.4), (0.17, 0.12, 0.2)), "plum")
    h.box((0, -2.78, 3.2), (0.52, 0.34, 0.36), "cream", rnd=0.16)                            # muzzle
    h.box((0, -3.1, 3.44), (0.2, 0.1, 0.12), "plum", rnd=0.04)                               # nose
    h.stamp(["m", "m", "m"], 0, 3.14, pal={"m": "D"})                                        # split of the upper lip
    for s in p.sides():
        h.box((0.5, -2.72, 4.14), (0.34, 0.14, 0.1), "D", rot=(0, -22, 0))                   # fierce brow
    face_on(p, "Head", ["#####",
                        "#GGG#",
                        "#G#G#",
                        ".GGG."], 0.48, 3.84, glow=A)
    h.box((0, -2.0, 4.48), (0.46, 0.46, 0.1), "P", stud=True)                                # crown band
    for i in range(5):
        a = math.radians(90 + 72 * i)
        h.cap((0.36 * math.cos(a), -2.0 + 0.36 * math.sin(a), 4.54), (0.46 * math.cos(a), -2.0 + 0.46 * math.sin(a), 4.98),
              0.12, 0.05, "P")
    p.glowp("Head", A).blk((0.22, 0.1, 0.22), (0, -2.5, 4.5), rot=(0, 45, 0), pal="A")       # crown gem
    Fc = p.face("Head")
    p.teeth(Fc, -0.44, 0.44, 4, -3.04, 2.88, 0.28)                                           # upper fangs
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -2.0, 2.78))
    j = sculpt(p, J)
    j.box((0, -2.62, 2.68), (0.44, 0.42, 0.14), "cream", rnd=0.06)
    j.paint(s_box((0, -2.62, 2.8), (0.34, 0.32, 0.06)), "gum")
    p.teeth(p.face("Jaw"), -0.32, 0.32, 4, -2.98, 2.8, 0.18, down=False)
    # mane: a full ruff of three layers of tufts round the face
    Mn = p.part("Mane", parent="Head", motion="ruffle", pivot=(0, -1.3, 3.5))
    m = sculpt(p, Mn)
    MG = sculpt(p, p.glowp("Mane", A), studs="")
    m.ell((0, -1.22, 3.5), (1.5, 0.5, 1.46), "S")
    for n, r0, L, ra, y, pal, a0, tip in ((12, 1.05, 1.05, 0.4, -1.0, "S", 0, True), (10, 1.0, 0.78, 0.36, -1.36, "S2", 18, False),
                                          (9, 0.95, 0.5, 0.3, -1.66, "mag", 0, False)):
        for i in range(n):
            a = math.radians(a0 + 360.0 * i / n)
            c, sn = math.cos(a), math.sin(a)
            if sn < (0.05 if pal == "mag" else -0.75):
                continue                                                                     # hidden in the chest (the inner
                #                                                                              magenta row only crowns the head)
            m.cap((r0 * c, y, 3.5 + r0 * sn), ((r0 + L) * c, y + 0.06, 3.5 + (r0 + L) * sn), ra, 0.09, pal,
                  flat=(1, 0.62, 1))
            if tip:
                MG.cap(((r0 + L * 0.8) * c, y + 0.06, 3.5 + (r0 + L * 0.8) * sn),
                       ((r0 + L + 0.14) * c, y + 0.06, 3.5 + (r0 + L + 0.14) * sn), 0.13, 0.06, "A", flat=(1, 0.6, 1))
    # tail with a star tuft
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.7, 2.4))
    t = sculpt(p, T_)
    t.cap((0, 1.7, 2.4), (0, 2.5, 2.74), 0.22, 0.19, "S")
    t.cap((0, 2.5, 2.74), (0, 2.92, 3.5), 0.19, 0.17, "S")
    t.paint(s_fn((-1, 2.1, 2), (1, 3.4, 4), lambda X, Y, Z: (Z > 3.02) & (Z < 3.22)), "P")    # gold ring
    t.ell((0, 2.96, 3.84), (0.42, 0.42, 0.46), "S2")
    p.glowp("Tail", A).prism(star_pts(5, 0.46, 0.2), 0.62, (0, 2.96, 3.86), pal="A", axis="x")
    return p
