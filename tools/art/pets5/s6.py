"""Section 6, Zodiac Nebula: CosmicLion (Day 6 voxel sculpt, pass 2: a real male lion). GalaxyShark, StarlightPhoenix and
NebulaDragon are in s6b.py."""
import math

import numpy as np

from petkit import *
from s6b import ribbon, s_poly, cut_to


@species
def CosmicLion():
    """Blueprint row CosmicLion + REF-146, REF-147 (colours and features only). Built to a male lion:
    shoulder height 2.3, nose to rump 5.3 (about 2.3 x the shoulder height), tail 2.1 with a tuft; head about a quarter
    of the body length (1.25 long, 0.95 wide), broad square muzzle, small forward eyes; deep chest and a tucked waist;
    front legs with elbow behind the chest and a straight wrist, hind legs with the stifle forward and the hock angled
    back; the mane wraps the head, neck and chest down to the elbows. Gold body (P), purple mane (S), magenta glow (A)."""
    A = SPEC["CosmicLion"][5]
    p = new_pet("CosmicLion", pitch=0.085, cream=(255, 230, 170), plum=(64, 28, 104), S2=(150, 84, 222),
                D=(206, 132, 30), mag=(214, 88, 206), gum=(120, 36, 86), claw=(250, 248, 240), eye=(40, 14, 40),
                nose=(70, 34, 52))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    # torso: deep chest, waist, hips
    v.ell((0, -1.05, 1.9), (0.82, 0.95, 0.8), "P")                                          # chest
    v.cap((0, -0.6, 2.05), (0, 1.25, 2.0), 0.7, 0.62, "P", flat=(1.1, 1, 1))                                   # barrel
    v.ell((0, 1.35, 2.0), (0.72, 0.72, 0.66), "P")                                           # hips
    v.cut(s_ell((0, 0.45, 1.05), (1.0, 0.9, 0.42)))                                          # tucked waist
    v.paint(s_fn((-2, -2.2, 0), (2, 2.2, 1.65), lambda X, Y, Z: Z < 1.62), "cream")          # pale belly
    for s in p.sides():
        # foreleg: shoulder blade, upper arm back to the elbow, forearm down to the wrist, paw
        fu, fl = leg2(p, s, "F", [(0.5, -1.2, 2.15), (0.6, -0.95, 1.3), (0.6, -1.12, 0.5), (0.6, -1.2, 0.2)],
                      [0.36, 0.3, 0.22, 0.2], "P")
        fl.ell((0.6, -1.3, 0.13), (0.24, 0.32, 0.13), "P")                                   # front paw
        # hind leg: thigh forward to the stifle, shin back to the hock, cannon down, paw
        v.ell((0.5, 1.3, 1.78), (0.36, 0.6, 0.6), "P")                                        # thigh
        hu, hl = leg2(p, s, "H", [(0.52, 1.25, 1.6), (0.58, 1.0, 1.15), (0.58, 1.62, 0.66), (0.58, 1.5, 0.2)],
                      [0.3, 0.24, 0.17, 0.16], "P")
        hl.ell((0.58, 1.38, 0.12), (0.22, 0.3, 0.12), "P")                                    # hind paw
        fl.paint(s_fn((0, -2, 0.5), (1, 0, 0.7), lambda X, Y, Z: (Z > 0.5) & (Z < 0.68)), "D", only="P")   # gold bracer
        for dx in (-0.1, 0.1):
            fl.cut(s_box((0.6 + dx, -1.6, 0.13), (0.02, 0.1, 0.2)))                         # toes
            hl.cut(s_box((0.58 + dx, 1.07, 0.12), (0.02, 0.1, 0.2)))
        for dx in (-0.16, 0.0, 0.16):
            fl.part.spike((0.6 + dx, -1.58, 0.08), (0.6 + dx, -1.72, 0.03), 0.07, pal="claw")
    v.box((0, 0.45, 2.66), (0.36, 0.38, 0.05), "D", rnd=0.03, stud=True)                      # saddle plate (studs)
    v.paint(s_box((0, 0.45, 2.6), (0.48, 0.5, 0.08)), "plum", only="P")                      # saddle cloth rim
    G = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp([".G.", "GGG", ".G."], 0, 1.3, pal={"G": "A"}, into=G)                              # chest star
    v.stamp_sides(["G....G", "......", "...G..", "G....."], 0.3, 2.15, pal={"G": "A"}, into=G)   # flank stars
    # head: broad skull, square muzzle, nose pad, small glowing eyes under a brow, small ears in the mane
    H = p.part("Head", motion="nod", pivot=(0, -1.75, 2.55))
    h = sculpt(p, H)
    h.cap((0, -1.6, 2.35), (0, -2.15, 2.8), 0.5, 0.44, "P")                                  # neck
    h.ell((0, -2.35, 3.0), (0.5, 0.6, 0.46), "P")                                           # skull
    h.box((0, -2.88, 2.82), (0.36, 0.32, 0.24), "P", rnd=0.14)                               # broad muzzle
    h.paint(s_box((0, -3.0, 2.72), (0.4, 0.3, 0.16)), "cream")                               # pale upper lip
    h.box((0, -3.18, 2.97), (0.14, 0.06, 0.07), "nose", rnd=0.02)                            # nose pad
    for s in p.sides():
        h.box((0.24, -2.78, 3.2), (0.16, 0.1, 0.05), "D", rot=(0, -14, 0))                   # brow ridge
        h.ell((0.36, -2.2, 3.4), (0.1, 0.07, 0.12), "P")                                     # small round ear
    face_on(p, "Head", ["##W", "###"], 0.24, 3.08)                                          # small dark eyes
    h.stamp(["m", "m"], 0, 2.78, pal={"m": "nose"})                                          # lip split
    p.teeth(p.face("Head"), -0.22, 0.22, 4, -3.14, 2.6, 0.12)                                # upper teeth, fangs
    h.box((0, -2.3, 3.47), (0.2, 0.2, 0.04), "P", stud=True)                                 # crown base
    for i in range(5):
        a = math.radians(90 + 72 * i)
        h.cap((0.16 * math.cos(a), -2.3 + 0.16 * math.sin(a), 3.5), (0.2 * math.cos(a), -2.3 + 0.2 * math.sin(a), 3.72),
              0.06, 0.04, "P")
    p.glowp("Head", A).blk((0.1, 0.06, 0.1), (0, -2.52, 3.56), rot=(0, 45, 0), pal="A")     # crown gem
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -2.4, 2.6))
    j = sculpt(p, J)
    j.box((0, -2.8, 2.5), (0.28, 0.3, 0.09), "cream", rnd=0.05)
    j.ell((0, -2.5, 2.55), (0.3, 0.3, 0.12), "cream")
    j.paint(s_box((0, -2.85, 2.58), (0.2, 0.22, 0.03)), "gum")
    p.teeth(p.face("Jaw"), -0.18, 0.18, 4, -3.06, 2.56, 0.08, down=False)
    # mane: wraps the back of the head, the neck and the chest; locks with glowing tips at their outer ends
    Mn = p.part("Mane", parent="Head", motion="ruffle", pivot=(0, -1.75, 2.6))
    m = sculpt(p, Mn)
    MG = sculpt(p, p.glowp("Mane", A), studs="")
    m.ell((0, -2.0, 2.85), (0.74, 0.55, 0.78), "S")                                          # ruff round the face
    m.ell((0, -1.6, 2.5), (0.72, 0.62, 0.8), "S")                                            # neck
    m.ell((0, -1.85, 1.85), (0.6, 0.42, 0.62), "S")                                         # chest bib
    m.cut(s_ell((0, -2.85, 2.95), (0.5, 0.6, 0.56)))                                        # open for the face
    m.paint(s_ell((0, -1.4, 2.95), (0.8, 0.5, 0.6)), "S2")                                   # lighter crest
    for i in range(14):
        a = math.radians(-60 + 300.0 * i / 13)
        c, sn = math.cos(a), math.sin(a)
        base = (0.62 * c, -1.95, 2.85 + 0.66 * sn)
        k = 1.0 - 0.45 * max(sn, 0.0)                                                    # shorter, rounder top
        r1 = 0.62 + 0.3 * k
        end = (r1 * c, -1.35 - 0.15 * (1 - k), 2.85 + r1 * sn)
        m.cap(base, end, 0.17, 0.08, "S" if i % 2 else "S2", flat=(1, 0.7, 1))
        MG.cap(((r1 - 0.05) * c, end[1] - 0.03, 2.85 + (r1 - 0.05) * sn), ((r1 + 0.04) * c, end[1] + 0.07,
               2.85 + (r1 + 0.04) * sn), 0.07, 0.05, "A")
    for s in p.sides():
        for z in (1.5, 1.85, 2.2):
            m.cap((0.4, -1.95, z), (0.55, -1.75, z - 0.3), 0.13, 0.07, "mag", flat=(1, 0.8, 1))  # chest locks
    # tail: long, thin, a dark tuft with a star
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.95, 2.25))
    t = sculpt(p, T_)
    ribbon(t, [(0, 1.85, 2.3), (0, 2.35, 1.95), (0, 2.6, 1.3), (0, 2.68, 0.85), (0, 2.85, 0.62)], 0.14, 0.09, "P")
    t.ell((0, 3.0, 0.62), (0.16, 0.24, 0.18), "S")                                           # dark tuft
    p.glowp("Tail", A).prism(star_pts(5, 0.2, 0.09), 0.26, (0, 3.18, 0.72), pal="A", axis="x")
    return p
