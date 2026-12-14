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
    p = new_pet("OrbitDrone", pitch=0.08, panel=(214, 222, 240), screen=(22, 32, 58), eye=(22, 32, 58))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.box((0, 0, 1.78), (0.96, 0.9, 0.84), "P", rnd=0.52)                                    # rounded shell
    v.ell((0, 0, 0.98), (0.66, 0.62, 0.34), "A")                                             # dark lower hull
    v.cap((0, 0, 0.9), (0, 0, 0.62), 0.42, 0.3, "A")                                         # jet cowl
    for z in (1.22, 2.36):
        v.paint(s_fn((-2, -2, z - 0.05), (2, 2, z + 0.05), lambda X, Y, Z, z=z: np.abs(Z - z) < 0.05), "panel")   # seams
    v.box((0, 0, 2.64), (0.66, 0.66, 0.06), "panel", rnd=0.03, stud=True)                    # studded top plate
    v.box((0, -0.76, 1.84), (0.78, 0.2, 0.56), "A", rnd=0.22)                                # visor frame
    v.cut(s_box((0, -1.0, 1.84), (0.64, 0.1, 0.42), rnd=0.12))                               # recess
    v.paint(s_box((0, -0.86, 1.84), (0.64, 0.06, 0.42), rnd=0.12), "screen")                # dark screen floor
    for s in p.sides():
        v.box((0.9, 0, 1.8), (0.1, 0.42, 0.42), "panel", rnd=0.08)                            # side ear panel
    v.cap((0, 0, 2.66), (0, 0, 3.12), 0.1, 0.08, "A")                                         # antenna mast
    BG = sculpt(p, p.glowp("Body", Sc), studs="")
    BG.ell((0, 0, 3.26), (0.17, 0.17, 0.17), "S")                                             # antenna beacon
    BG.ell((0, 0, 0.56), (0.28, 0.28, 0.08), "S")                                             # under-jet
    v.stamp([".......G.......",
             ".G.G..GGG..G.G.",
             "GGGGGGG#GGGGGGG",
             ".G.G..GGG..G.G.",
             ".......G......."], 0, 1.9, pal={"G": "S", "#": "screen"}, into=BG)               # sensor lens and scan bar
    v.stamp(["GGG.G.GG"], -0.22, 1.56, pal={"G": "S"}, into=BG)                               # status readout
    v.stamp(["..WW", ".W.."], 0.5, 2.16, pal={"W": "shine"},
            into=sculpt(p, p.face("Body"), ao=0.0, studs=""))                                # screen glare
    for s in p.sides():
        for z in (1.55, 1.7, 1.85, 2.0):
            v.cut(s_box((1.0, 0.0, z), (0.06, 0.26, 0.025)))                                   # cooling vents
    v.stamp_sides(["b...b", ".....", ".....", "b...b"], 0.0, 1.78, pal={"b": "A"})          # side panel bolts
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
    """Golden (Syrian) hamster sitting up on its haunches in space gear (Blueprint row StarHamster; REF-130/131 for
    colours only). Proportions built to (design units): sitting height 2.8 to the ear tips, pear body 1.7 wide at the
    haunches narrowing to the chest, no visible neck, head a third of the height with a short pointed muzzle, full
    cheek pouches, small dark eyes set on the sides, small round ears on top, forepaws held to the chest, big flat
    hind feet forward, stub tail. Gear: open helmet rim (no glass over the face) on a gold neck ring, stepped suit
    collar, jetpack with flames and a star trail."""
    A = SPEC["StarHamster"][5]
    p = new_pet("StarHamster", pitch=0.075, suit=(236, 240, 250), stripe=(90, 150, 230), titan=(70, 80, 104),
                pink=(250, 160, 160), inner=(240, 150, 150), D=(196, 104, 40), eye=(20, 14, 14),
                mouth=(110, 50, 40), gold=(255, 210, 80), tooth=(250, 246, 230))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.ell((0, 0.1, 0.82), (0.84, 0.8, 0.8), "P")                                             # haunches and belly
    v.ell((0, -0.06, 1.5), (0.64, 0.58, 0.58), "P")                                          # chest
    legs = []
    for s in p.sides():
        v.ell((0.55, 0.02, 0.55), (0.3, 0.46, 0.38), "P")                                     # thigh
        hl = leg1(p, s, "H", (0.4, -0.2, 0.1), 0.06, "pink")                                  # hinged at the heel
        hl.ell((0.4, -0.42, 0.08), (0.15, 0.3, 0.08), "pink")                                 # flat hind foot
        for dx in (-0.06, 0.06):
            hl.cut(s_box((0.4 + dx, -0.72, 0.08), (0.012, 0.06, 0.1)))                         # toes
        fl = leg1(p, s, "F", (0.42, -0.38, 1.6), 0.11, "S")
        fl.cap((0.42, -0.38, 1.6), (0.22, -0.66, 1.3), 0.11, 0.08, "S")                        # foreleg to the chest
        fl.ell((0.17, -0.7, 1.28), (0.08, 0.07, 0.07), "pink")                                # forepaw
        legs += [hl, fl]
    for q in [v] + legs:
        q.paint(s_ell((0, -0.55, 1.0), (0.6, 0.4, 0.9)), "S")                                # cream belly and chest
    v.ell((0, 0.88, 0.42), (0.08, 0.08, 0.07), "P")                                          # stub tail
    v.cyl((0, -0.04, 1.97), 0.6, 0.14, "suit")                                               # stepped suit collar
    v.cyl((0, -0.04, 2.07), 0.52, 0.08, "stripe")
    v.stamp([".g.", "ggg", ".g."], 0, 1.66, pal={"g": "gold"})                                # mission badge
    H = p.part("Head", motion="nod", pivot=(0, -0.05, 2.0))
    h = sculpt(p, H)
    h.ell((0, -0.2, 2.44), (0.62, 0.64, 0.54), "P")                                          # skull
    h.ell((0, -0.72, 2.3), (0.22, 0.22, 0.19), "P")                                          # short muzzle
    for s in p.sides():
        h.ell((0.34, -0.48, 2.2), (0.28, 0.3, 0.26), "S")                                     # cheek pouch
        h.ell((0.32, -0.04, 2.86), (0.15, 0.07, 0.15), "P")                                   # small round ear
        h.paint(s_ell((0.32, -0.1, 2.86), (0.09, 0.03, 0.09)), "inner")
        h.paint(s_cap((0.42, -0.3, 2.62), (0.5, -0.28, 2.2), 0.06), "D")                      # cheek flash
    h.paint(s_ell((0, -0.86, 2.2), (0.16, 0.12, 0.1)), "S")                                  # pale chin
    h.stamp(["pp"], 0, 2.36, pal={"p": "pink"}, skip=-0.98)                                  # nose
    h.stamp(["m..m", ".mm.", ".tt."], 0, 2.2, pal={"m": "mouth", "t": "tooth"})              # mouth and incisors
    face_on(p, "Head", ["#W",
                        "##"], 0.3, 2.5)                                                     # small side-set eyes
    R_ = p.part("Ring", parent="Head", motion="spin", pivot=(0, -0.05, 2.0))
    r = sculpt(p, R_)
    RG = sculpt(p, p.glowp("Ring", A), studs="")
    r.add(s_torus((0, -0.2, 2.42), 0.86, 0.08, rot=(90, 0, 0), z=(2.06, None)), "titan")      # open helmet rim
    RG.add(s_torus((0, -0.2, 2.42), 0.97, 0.05, rot=(90, 0, 0), z=(2.1, None)), "A")
    r.add(s_torus((0, -0.12, 2.06), 0.72, 0.07), "gold")                                      # gold neck ring
    r.cap((0.42, -0.2, 3.15), (0.48, -0.2, 3.45), 0.05, 0.045, "titan")                       # antenna
    RG.ell((0.5, -0.2, 3.5), (0.07, 0.07, 0.07), "A")
    J = p.part("Jetpack", motion="thrust", pivot=(0, 0.6, 1.2))
    j = sculpt(p, J)
    j.box((0, 0.84, 1.4), (0.42, 0.2, 0.4), "suit", rnd=0.14)
    j.box((0, 0.9, 1.84), (0.31, 0.16, 0.04), "stripe", stud=True)                           # studded pack lid
    j.paint(s_fn((-1, 0, 1.46), (1, 2, 1.56), lambda X, Y, Z: (Z > 1.46) & (Z < 1.56)), "stripe")
    JG = sculpt(p, p.glowp("Jetpack", A), studs="")
    for s in p.sides():
        j.cap((0.26, 1.02, 1.62), (0.26, 1.02, 0.92), 0.14, 0.13, "titan")                     # tank
        j.cyl((0.26, 1.02, 1.72), 0.12, 0.08, "stripe")                                        # tank cap
        JG.cap((0.26, 1.04, 0.86), (0.26, 1.1, 0.55), 0.11, 0.04, "A")                         # flame
    JG2 = p.glowp("Jetpack", (255, 220, 90), "2")
    for y, z, rr in ((1.45, 0.62, 0.15), (1.72, 0.9, 0.11), (1.95, 0.55, 0.08)):
        JG2.prism(star_pts(5, rr, rr * 0.45), 0.06, (0.0, y, z), rot=(0, 0, 90), pal="A", axis="y")   # star trail
    return tidy(p)
