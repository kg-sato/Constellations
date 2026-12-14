"""Section 1, Breeze Valley: SkyChick (Day 6 voxel sculpt, second pass: real animal). The others are in s1b.py."""
from petkit import *


def side_eyes(p, parent, rows, y, z, pal=None):
    """helper: a small eye on each side of the head (column 0 toward the front), cells moved to <parent>Face"""
    F = sculpt(p, p.face(parent), ao=0.0, studs="")
    sculpt(p, parent).stamp_sides(rows, y, z, pal, F)


@species
def SkyChick():
    """A day-old chick (References REF-104 / REF-105 for colour only).
    Proportions: oval body 1.0 long x 0.8 high, tilted tail-up; head 0.55 of body length, set forward on a short neck;
    beak tiny (0.15 of head); eyes dark, small, on the sides of the head; thin legs 0.4 of body height with three
    toes forward and one back; wing stubs folded on the flanks; a soft tuft of down on the crown and rump."""
    p = new_pet("SkyChick", pitch=0.055, P2=(255, 196, 46), beak=(255, 150, 40), foot=(255, 132, 30),
                eye=(28, 22, 26), cream=(255, 246, 214))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.ell((0, 0.12, 1.0), (0.56, 0.74, 0.56), "P", rot=(14, 0, 0))                           # oval body, tail end up
    v.ell((0, -0.32, 1.02), (0.5, 0.42, 0.5), "P")                                           # round breast
    v.paint(s_ell((0, -0.5, 0.86), (0.42, 0.34, 0.42)), "S")                                 # pale breast and belly
    v.paint(s_ell((0, 0.4, 1.5), (0.4, 0.5, 0.22)), "P2")                                    # deeper yellow back
    for s in p.sides():
        L = p.part("LegL" if s > 0 else "LegR", motion="leg", pivot=(0.17, 0.02, 0.53))
        L.cyl(0.04, 0.46, (0.17, 0.02, 0.3), pal="foot", sides=6)                           # thin leg
        L.cyl(0.055, 0.1, (0.17, 0.02, 0.5), pal="foot", sides=6)                           # ankle / hock
        L.spike((0.17, 0.0, 0.05), (0.17, -0.3, 0.03), 0.07, 0.045, pal="foot")             # three toes forward
        L.spike((0.18, 0.0, 0.05), (0.33, -0.22, 0.03), 0.06, 0.04, pal="foot")
        L.spike((0.16, 0.0, 0.05), (0.03, -0.22, 0.03), 0.06, 0.04, pal="foot")
        L.spike((0.17, 0.04, 0.05), (0.17, 0.2, 0.04), 0.05, 0.035, pal="foot")              # hind toe
    H = p.part("Head", motion="nod", pivot=(0, -0.3, 1.4))
    h = sculpt(p, H)
    h.ell((0, -0.42, 1.72), (0.34, 0.36, 0.34), "P")                                        # head
    h.ell((0, -0.3, 1.5), (0.26, 0.26, 0.22), "P")                                          # short neck
    h.paint(s_ell((0, -0.7, 1.62), (0.22, 0.12, 0.14)), "S")                                 # pale chin
    h.cap((0, -0.74, 1.7), (0, -0.92, 1.66), 0.07, 0.02, "beak")                             # tiny beak
    h.cap((0, -0.72, 1.63), (0, -0.84, 1.62), 0.04, 0.015, "foot")
    side_eyes(p, "Head", ["#W", "##"], -0.56, 1.8, pal={"W": "shine"})
    h.ell((0, -0.36, 2.04), (0.12, 0.14, 0.08), "P2")                                        # soft down tuft on the crown
    h.cap((0, -0.36, 2.06), (0, -0.28, 2.16), 0.06, 0.025, "P2")
    for s in p.sides():
        W = p.part("WingL" if s > 0 else "WingR", motion="flap", pivot=(0.46, -0.08, 1.24))
        w = sculpt(p, W)
        w.cap((0.5, -0.12, 1.16), (0.52, 0.36, 0.9), 0.16, 0.06, "P2", flat=(0.5, 1, 1))     # folded wing stub, pointed back
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.72, 1.24))
    t = sculpt(p, T_)
    t.ell((0, 0.8, 1.3), (0.16, 0.12, 0.12), "P2")                                           # rump down tuft
    t.cap((0, 0.82, 1.32), (0, 0.98, 1.42), 0.08, 0.03, "P2")
    return p
