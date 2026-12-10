"""Section 4, Starlight Orbit (part): OrbitDrone, StarHamster (Day 6 voxel sculpts)."""
import math

import numpy as np

from petkit import *


def s_torus(c, R, r, rot=(0, 0, 0), **clip):
    """torus centre c, ring radius R, tube radius r, axis = its local z, turned by rot (degrees, XYZ); clip in the
    pet frame. Helper added here: sculpt.py has no ring shape."""
    Ri = S.R(rot).to_3x3().inverted() if any(rot) else None
    e = R + r

    def fn(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        if Ri is not None:
            x, y, z = (Ri[0][0] * x + Ri[0][1] * y + Ri[0][2] * z, Ri[1][0] * x + Ri[1][1] * y + Ri[1][2] * z,
                       Ri[2][0] * x + Ri[2][1] * y + Ri[2][2] * z)
        m = (np.sqrt(x * x + y * y) - R) ** 2 + z * z <= r * r
        for ax, A in (("x", X), ("y", Y), ("z", Z)):
            if ax in clip:
                lo, hi = clip[ax]
                if lo is not None:
                    m = m & (A >= lo)
                if hi is not None:
                    m = m & (A <= hi)
        return m
    return s_fn((c[0] - e, c[1] - e, c[2] - e), (c[0] + e, c[1] + e, c[2] + e), fn)


def tidy(p, passes=2):
    """drop single cubes that touch no other cube face to face (thin capsule tips leave them floating); glow and
    face pieces are left alone. Helper added here: sculpt.py has no clean-up pass."""
    vs = list(p.__dict__.get("_sculpts", {}).values())
    gone = 0
    for _ in range(passes):
        occ = None
        for w in vs:
            occ = (w.g > 0) if occ is None else (occ | (w.g > 0))
        for w in vs:
            if w.part.kind != "part":
                continue
            o = w.g > 0
            nb = np.zeros(o.shape, np.int8)
            for ax in range(3):
                for d in (1, -1):
                    nb += np.roll(occ, d, axis=ax)
            lone = o & (nb == 0)
            gone += int(lone.sum())
            w.g[lone] = 0
    print("PET line tidy %s: %d lone cubes dropped" % (p.id, gone))
    return p


@species
def OrbitDrone():
    """Blueprint row OrbitDrone + References/D_V1_24_Pets/REF-128, REF-129: small hovering robot, rounded white shell
    with seam bands and a studded top plate, dark screen visor with glowing happy pixel eyes, antenna beacon, tilted
    cyan orbit ring with nodes, two swivelling thruster pods with cyan jets, under-jet."""
    Sc = SPEC["OrbitDrone"][4]
    p = new_pet("OrbitDrone", pitch=0.09, panel=(214, 222, 240), screen=(22, 32, 58), eye=(22, 32, 58))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.box((0, 0, 1.78), (0.96, 0.9, 0.84), "P", rnd=0.52)                                    # rounded shell
    v.ell((0, 0, 0.98), (0.66, 0.62, 0.34), "A")                                             # dark lower hull
    v.cap((0, 0, 0.9), (0, 0, 0.62), 0.42, 0.3, "A")                                         # jet cowl
    for z in (1.22, 2.36):
        v.paint(s_fn((-2, -2, z - 0.05), (2, 2, z + 0.05), lambda X, Y, Z, z=z: np.abs(Z - z) < 0.05), "panel")   # seams
    v.box((0, 0, 2.64), (0.6, 0.6, 0.06), "panel", rnd=0.03, stud=True)                    # studded top plate
    v.box((0, -0.76, 1.84), (0.78, 0.2, 0.56), "A", rnd=0.22)                                # visor frame
    v.cut(s_box((0, -1.0, 1.84), (0.64, 0.1, 0.42), rnd=0.12))                               # recess
    v.paint(s_box((0, -0.86, 1.84), (0.64, 0.06, 0.42), rnd=0.12), "screen")                # dark screen floor
    for s in p.sides():
        v.box((0.9, 0, 1.8), (0.1, 0.42, 0.42), "panel", rnd=0.08)                            # side ear panel
    v.cap((0, 0, 2.66), (0, 0, 3.12), 0.1, 0.08, "A")                                         # antenna mast
    BG = sculpt(p, p.glowp("Body", Sc), studs="")
    BG.ell((0, 0, 3.26), (0.17, 0.17, 0.17), "S")                                             # antenna beacon
    BG.ell((0, 0, 0.56), (0.28, 0.28, 0.08), "S")                                             # under-jet
    face_on(p, "Body", [".GGG.",
                        "GG.GG",
                        "G...G"], 0.3, 2.0, glow=Sc)                                        # happy pixel eyes
    v.stamp(["..WW", ".W..", "W..."], 0.42, 2.12, pal={"W": "shine"},
            into=sculpt(p, p.face("Body"), ao=0.0, studs=""))                                # screen glare
    v.stamp(["G.....G", ".GGGGG."], 0, 1.62, pal={"G": "S"}, into=BG)                          # LED smile
    # orbit ring: tilted titanium band with a cyan neon rim and four nodes
    R_ = p.part("Ring", motion="spin", pivot=(0, 0, 1.5))
    r = sculpt(p, R_)
    RG = sculpt(p, p.glowp("Ring", Sc), studs="")
    r.add(s_torus((0, 0, 1.5), 1.32, 0.13, rot=(14, -8, 0)), "A")
    RG.add(s_torus((0, 0, 1.5), 1.5, 0.08, rot=(14, -8, 0)), "S")
    M = S.R((14, -8, 0)).to_3x3()
    for a in (45, 135, 225, 315):
        q = M @ S.Vector((1.36 * math.cos(math.radians(a)), 1.36 * math.sin(math.radians(a)), 0))
        r.ell((q.x, q.y, 1.5 + q.z), (0.15, 0.15, 0.15), "P")                                   # ring nodes
    # thrusters: arm, rounded pod with a band, fin, nozzle and cyan jet
    for s in p.sides():
        nm = "ThrusterL" if s > 0 else "ThrusterR"
        T_ = p.part(nm, motion="swivel", pivot=(0.9, 0, 2.05))
        t = sculpt(p, T_)
        t.cap((0.75, 0, 2.05), (1.5, 0, 2.05), 0.12, 0.1, "A")                                 # arm
        t.cap((1.78, 0, 2.32), (1.78, 0, 1.72), 0.32, 0.27, "P")                               # pod
        t.paint(s_fn((1, -1, 1.98), (3, 1, 2.1), lambda X, Y, Z: (Z > 1.98) & (Z < 2.1)), "panel")
        t.cyl((1.78, 0, 1.46), 0.24, 0.22, "A", r2=0.3)                                        # nozzle
        t.ell((1.78, 0, 2.36), (0.2, 0.2, 0.12), "panel")                                      # pod cap
        TG = sculpt(p, p.glowp(nm, Sc), studs="")
        TG.ell((1.78, 0, 1.3), (0.18, 0.18, 0.08), "S")                                        # jet
        TG.add(s_torus((2.1, 0, 2.02), 0.17, 0.05, rot=(0, 90, 0)), "S")                       # outer cyan ring
    return tidy(p)


@species
def StarHamster():
    """Blueprint row StarHamster + References/D_V1_24_Pets/REF-130, REF-131: chubby upright ginger hamster with a cream
    belly and puffed cheeks, round pink-lined ears, cute pixel eyes, stepped white-and-blue spacesuit collar, an open
    titanium helmet rim with a cyan neon edge (no glass over the face), jetpack with flames and a star trail."""
    A = SPEC["StarHamster"][5]
    p = new_pet("StarHamster", pitch=0.11, suit=(236, 240, 250), stripe=(90, 150, 230), titan=(70, 80, 104),
                pink=(255, 150, 170), inner=(255, 170, 180), D=(222, 120, 40), eye=(40, 26, 24), mouth=(110, 50, 40),
                gold=(255, 210, 80))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.ell((0, 0.05, 1.0), (0.9, 0.8, 0.94), "P")                                          # round body
    v.paint(s_ell((0, -0.55, 0.95), (0.66, 0.5, 0.78)), "S")                                 # cream belly
    for s in p.sides():
        v.ell((0.42, -0.3, 0.13), (0.26, 0.34, 0.13), "pink")                                 # foot
        for dx in (-0.08, 0.08):
            v.cut(s_box((0.42 + dx, -0.66, 0.13), (0.02, 0.08, 0.2)))                          # toes
        v.cap((0.86, -0.15, 1.42), (0.56, -0.72, 1.12), 0.21, 0.17, "P")                        # arm
        v.ell((0.5, -0.8, 1.08), (0.15, 0.13, 0.14), "pink")                                    # paw on the belly
    v.cyl((0, 0.05, 1.9), 0.8, 0.2, "suit")                                                  # stepped collar
    v.cyl((0, 0.05, 2.04), 0.7, 0.12, "stripe")
    v.stamp([".g.", "ggg", ".g."], 0, 1.62, pal={"g": "gold"})                                # star badge
    # head: big round ginger head, cream cheeks and muzzle, round ears, forehead stripe
    H = p.part("Head", motion="nod", pivot=(0, 0.05, 1.95))
    h = sculpt(p, H)
    h.ell((0, -0.02, 2.66), (1.06, 0.9, 0.88), "P")
    h.paint(s_box((0, -0.3, 3.3), (0.16, 0.9, 0.3)), "D")                                    # forehead stripe
    for s in p.sides():
        h.ell((0.6, -0.44, 2.3), (0.44, 0.38, 0.38), "S")                                     # puffed cheek
        h.ell((0.62, 0.05, 3.4), (0.34, 0.16, 0.34), "P")                                        # round ear
        h.paint(s_ell((0.62, -0.08, 3.4), (0.2, 0.06, 0.2)), "inner")
    h.ell((0, -0.78, 2.34), (0.3, 0.16, 0.2), "S")                                           # muzzle
    h.stamp(["pp", "pp"], 0, 2.48, pal={"p": "pink"})                                        # nose
    h.stamp(["m...m", ".m.m."], 0, 2.24, pal={"m": "mouth"})                                   # mouth
    for mir, cx in ((False, -0.66), (True, 0.66)):
        h.stamp(["ccc", "ccc"], cx, 2.3, pal={"c": "cheek"}, mirror=mir)                     # blush
    face_on(p, "Head", [".##.",
                        "#WW#",
                        "#W##",
                        "####",
                        ".##."], 0.38, 2.7, pal={"W": "shine"})
    # open helmet: titanium rim over the head with a cyan neon edge, antenna
    R_ = p.part("Ring", parent="Head", motion="spin", pivot=(0, 0.05, 1.95))
    r = sculpt(p, R_)
    RG = sculpt(p, p.glowp("Ring", A), studs="")
    for rot in ((90, 0, 0),):                                                               # rim arc round the face
        r.add(s_torus((0, -0.02, 2.5), 1.3, 0.12, rot=rot, z=(1.95, None)), "titan")
        RG.add(s_torus((0, -0.02, 2.5), 1.48, 0.07, rot=rot, z=(2.0, None)), "A")
    r.add(s_torus((0, -0.02, 2.06), 1.24, 0.1), "gold")                                      # gold helmet ring on the collar
    r.cap((0.62, -0.02, 3.55), (0.72, -0.02, 4.0), 0.08, 0.07, "titan")                        # antenna
    RG.ell((0.74, -0.02, 4.1), (0.11, 0.11, 0.11), "A")
    # jetpack: rounded white pack with a stripe, two tanks, glowing flames, star trail
    J = p.part("Jetpack", motion="thrust", pivot=(0, 0.75, 1.1))
    j = sculpt(p, J)
    j.box((0, 1.0, 1.3), (0.56, 0.3, 0.5), "suit", rnd=0.2)
    j.box((0, 1.1, 1.84), (0.46, 0.24, 0.05), "stripe", stud=True)                            # studded pack lid
    j.paint(s_fn((-1, 0, 1.4), (1, 2, 1.52), lambda X, Y, Z: (Z > 1.4) & (Z < 1.52)), "stripe")
    JG = sculpt(p, p.glowp("Jetpack", A), studs="")
    for s in p.sides():
        j.cap((0.34, 1.18, 1.6), (0.34, 1.18, 0.72), 0.2, 0.18, "titan")                       # tank
        j.cyl((0.34, 1.18, 1.72), 0.16, 0.1, "stripe")                                         # tank cap
        JG.cap((0.34, 1.2, 0.64), (0.34, 1.26, 0.26), 0.16, 0.06, "A")                         # flame
    JG2 = p.glowp("Jetpack", (255, 220, 90), "2")
    for y, z, rr in ((1.72, 0.52, 0.2), (2.05, 0.86, 0.15), (2.32, 0.42, 0.11)):
        JG2.prism(star_pts(5, rr, rr * 0.45), 0.08, (0.0, y, z), rot=(0, 0, 90), pal="A", axis="y")   # star trail
    return tidy(p)
