"""Section 1, Breeze Valley: SkyChick, WindBunny, CloudPuppy, GoldenRobin (Day 6 voxel sculpts)."""
from petkit import *


@species
def SkyChick():
    """References/D_V1_24_Pets/REF-104, REF-105: one chubby egg, cream belly, big eyes, small wings, orange beak."""
    p = new_pet("SkyChick", pitch=0.1, P2=(255, 186, 40), beak=(255, 150, 40), foot=(255, 124, 26),
                cheek=(255, 150, 140), eye=(46, 34, 58))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    for s in p.sides():
        v.cap((0.46, 0.04, 0.5), (0.46, 0.0, 0.16), 0.13, 0.12, "foot")                    # short leg
        v.box((0.46, -0.2, 0.08), (0.3, 0.4, 0.08), "foot", rnd=0.05)                        # webbed foot
        for dx in (-0.15, 0.15):
            v.cut(s_box((0.46 + dx, -0.56, 0.08), (0.045, 0.12, 0.12)))                      # toe notches
    v.ell((0, 0.08, 1.04), (1.1, 1.02, 0.86), "P")                                           # round lower body
    v.paint(s_ell((0, -0.7, 0.9), (0.76, 0.62, 0.62)), "S")                                  # cream belly
    v.paint(s_ell((0, 0.9, 1.3), (0.8, 0.5, 0.5)), "P2")                                     # deeper yellow saddle
    # head: round, a little wider than tall, sitting low so head and body read as one egg
    H = p.part("Head", motion="nod", pivot=(0, 0.0, 1.62))
    h = sculpt(p, H)
    h.ell((0, -0.02, 2.24), (1.12, 1.0, 0.94), "P")
    h.paint(s_ell((0, 0.5, 3.0), (0.7, 0.7, 0.4)), "P2")                                     # crown patch
    h.cap((0, 0.02, 3.06), (0, 0.1, 3.66), 0.16, 0.09, "P2")                                 # crest: three tufts
    for s in p.sides():
        h.cap((0.06, 0.04, 3.04), (0.3, 0.22, 3.44), 0.14, 0.08, "P2")
    h.box((0, -1.04, 2.02), (0.23, 0.17, 0.12), "beak", rnd=0.05)                            # beak, upper
    h.box((0, -1.0, 1.86), (0.15, 0.11, 0.07), "foot")                                       # beak, lower
    face_on(p, "Head", [".###.",
                        "#WW##",
                        "#WW##",
                        "#####",
                        "###w#",
                        ".###."], 0.52, 2.26, pal={"w": "shine"})
    for mir, cx in ((False, -0.8), (True, 0.8)):
        h.stamp(["ccc", "ccc"], cx, 1.84, pal={"c": "cheek"}, mirror=mir)                    # blush
    # wings: paddles with two rows of stepped feather tips
    for s in p.sides():
        W = p.part("WingL" if s > 0 else "WingR", motion="flap", pivot=(1.0, 0.05, 1.44))
        w = sculpt(p, W)
        w.ell((1.16, 0.1, 1.1), (0.2, 0.56, 0.44), "P", rot=(14, -14, 0))
        for i, (y, z, r) in enumerate(((0.34, 0.74, 0.2), (0.12, 0.66, 0.19), (-0.1, 0.72, 0.17))):
            w.cap((1.18, y, 1.0), (1.26, y + 0.1, z - 0.12), 0.19, r * 0.6, "P2", flat=(0.75, 1, 1))
    # tail: three stepped feathers
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.92, 1.0))
    t = sculpt(p, T_)
    t.cap((0, 0.88, 1.0), (0, 1.46, 1.56), 0.2, 0.1, "P2", flat=(1, 1, 0.7))
    for s in p.sides():
        t.cap((0.1, 0.88, 0.96), (0.44, 1.34, 1.34), 0.17, 0.09, "P2", flat=(1, 1, 0.7))
    return p
