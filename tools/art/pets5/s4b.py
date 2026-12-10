"""Section 4, Starlight Orbit (second half): MechaDog, AstroCat (Day 6 voxel sculpts)."""
import math

from petkit import *


def s_tri(a, b, c, th):
    """helper (not in sculpt.py): a flat triangular pane through points a, b, c, th thick (holo membranes)"""
    import numpy as np
    a, b, c = (np.array(x, float) for x in (a, b, c))
    v0, v1 = b - a, c - a
    n = np.cross(v0, v1)
    n /= np.linalg.norm(n)
    d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
    den = d00 * d11 - d01 * d01
    lo = tuple(min(a[i], b[i], c[i]) - th for i in range(3))
    hi = tuple(max(a[i], b[i], c[i]) + th for i in range(3))

    def fn(X, Y, Z):
        px, py, pz = X - a[0], Y - a[1], Z - a[2]
        dist = np.abs(px * n[0] + py * n[1] + pz * n[2])
        d20 = px * v0[0] + py * v0[1] + pz * v0[2]
        d21 = px * v1[0] + py * v1[1] + pz * v1[2]
        u = (d11 * d20 - d01 * d21) / den
        w = (d00 * d21 - d01 * d20) / den
        return (dist <= th) & (u >= 0) & (w >= 0) & (u + w <= 1)
    return (lo, hi, fn)


@species
def MechaDog():
    """Blueprint row MechaDog + References/D_V1_24_Pets/REF-132, REF-133: white ceramic armour shells over a cobalt
    frame, dark visor with angular cyan eyes, hydraulic leg pistons, radar-fin ears, twin dorsal vents, laser tail."""
    A = SPEC["MechaDog"][5]
    p = new_pet("MechaDog", pitch=0.09, titan=(70, 80, 104), chrome=(186, 196, 214), visor=(26, 32, 60),
                eye=(20, 40, 70), claw=(214, 222, 236))
    # legs: armoured white thigh shell, cobalt shin, chrome piston, grey foot with toes
    L = p.part("Legs", motion="trot", pivot=(0, 0.1, 1.15))
    lg = sculpt(p, L)
    for s in p.sides():
        for y in (-1.0, 1.05):
            lg.cap((0.74, y, 1.5), (0.74, y, 1.06), 0.33, 0.27, "P", flat=(1, 1.15, 1))             # thigh shell
            lg.paint(s_box((0.74, y, 1.0), (0.4, 0.5, 0.06)), "S")                             # cobalt rim
            lg.cap((0.74, y + 0.04, 1.0), (0.74, y + 0.04, 0.36), 0.2, 0.16, "S")               # shin
            lg.cap((0.74, y - 0.26, 1.04), (0.74, y - 0.22, 0.4), 0.07, 0.07, "chrome")         # piston
            lg.box((0.74, y - 0.06, 0.15), (0.26, 0.36, 0.15), "titan", rnd=0.08)               # foot
            lg.paint(s_box((0.74, y - 0.06, 0.26), (0.3, 0.4, 0.04)), "chrome")                 # ankle band
            for dx in (-0.09, 0.09):
                lg.cut(s_box((0.74 + dx, y - 0.42, 0.1), (0.03, 0.08, 0.2)))                   # toe notches
            for dx in (-0.15, 0.0, 0.15):
                L.spike((0.74 + dx, y - 0.38, 0.07), (0.74 + dx, y - 0.56, 0.03), 0.08, pal="claw")
    # body: rounded white fuselage on a cobalt frame
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.box((0, 0.12, 1.92), (0.9, 1.42, 0.62), "P", rnd=0.56)
    v.paint(s_fn((-2, -3, 0), (2, 3, 1.56), lambda X, Y, Z: Z < 1.56), "S")                   # cobalt belly frame
    for y in (-0.42, 0.62):
        v.paint(s_box((0, y, 1.9), (1.2, 0.03, 0.7)), "titan")                                 # panel seams
    v.paint(s_box((0, 0.12, 1.84), (1.2, 1.0, 0.04)), "S", only="P")                           # side stripe
    v.box((0, 0.5, 2.5), (0.6, 0.72, 0.06), "S", rnd=0.05, stud=True)                          # back deck
    for s in p.sides():
        for y, rz in ((-0.95, 0.44), (1.08, 0.4)):
            v.ell((0.84, y, 1.86), (0.24, 0.5, rz), "P")                                        # shoulder / hip shell
            v.paint(s_ell((1.0, y, 1.86), (0.1, 0.52, rz + 0.04)), "S", only="P")              # cobalt shell rim
            v.paint(s_ell((1.12, y, 1.86), (0.1, 0.3, 0.2)), "P")                              # white boss
            v.paint(s_ell((1.12, y, 1.86), (0.1, 0.1, 0.1)), "chrome")                         # bolt
    v.box((0, -1.32, 1.86), (0.62, 0.12, 0.38), "S", rnd=0.1, stud=True)                       # chest plate
    v.cap((0, -1.05, 2.25), (0, -1.55, 2.6), 0.36, 0.3, "titan")                               # neck joint
    v.paint(s_box((0, -1.3, 2.42), (0.5, 0.06, 0.5)), "chrome")                                # neck collar band
    BG = sculpt(p, p.glowp("Body", A), studs="")
    for s in p.sides():
        v.box((0.44, -0.62, 2.5), (0.2, 0.3, 0.16), "titan", rnd=0.08)                         # dorsal vent
        BG.box((0.44, -0.34, 2.5), (0.13, 0.04, 0.09), "A")                                     # vent glow
    BG.box((0, -1.48, 1.86), (0.14, 0.06, 0.14), "A", rot=(0, 45, 0))                          # chest core
    # head: rounded white helmet, dark visor with angular cyan eyes, white snout, cobalt jaw
    H = p.part("Head", motion="nod", pivot=(0, -1.35, 2.4))
    h = sculpt(p, H)
    h.box((0, -1.85, 3.05), (0.8, 0.64, 0.62), "P", rnd=0.44)
    h.paint(s_fn((-2, -3, 0), (2, 0, 2.7), lambda X, Y, Z: Z < 2.7), "S")                     # cobalt cheeks
    h.box((0, -2.42, 3.12), (0.64, 0.1, 0.3), "visor", rnd=0.12)                                # visor screen
    h.box((0, -2.3, 3.5), (0.7, 0.16, 0.08), "titan", rnd=0.04)                                # heavy brow
    h.box((0, -2.58, 2.64), (0.46, 0.42, 0.28), "P", rnd=0.2)                                  # snout
    h.paint(s_fn((-2, -3.5, 0), (2, 0, 2.5), lambda X, Y, Z: Z < 2.5), "S")                   # cobalt jaw line
    h.box((0, -2.98, 2.8), (0.18, 0.06, 0.1), "visor", rnd=0.04)                             # nose
    h.stamp(["mmmmm"], 0, 2.5, pal={"m": "titan"})                                             # mouth seam
    face_on(p, "Head", ["GGGG.",
                        "GGGGG",
                        "..GGG"], 0.34, 3.12, glow=A, pal={"#": "eye"})
    # radar-fin ears with cyan thruster tips
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        E = p.part(nm, parent="Head", motion="radar", pivot=(0.62, -1.75, 3.45))
        e = sculpt(p, E)
        e.cap((0.6, -1.75, 3.4), (0.96, -1.4, 4.2), 0.36, 0.17, "S", flat=(0.55, 1, 1))
        e.cap((0.6, -1.75, 3.4), (0.75, -1.62, 3.7), 0.24, 0.2, "P", flat=(0.6, 1, 1))
        sculpt(p, p.glowp(nm, A), studs="").cap((0.92, -1.5, 4.2), (1.0, -1.44, 4.45), 0.12, 0.06, "A",
                                                  flat=(0.7, 1, 1))
    # tail: three cobalt / titan segments and a laser blade
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.4, 2.1))
    t = sculpt(p, T_)
    pts = [(1.3, 2.0), (1.6, 2.32), (1.88, 2.66), (2.12, 3.0)]
    for i in range(3):
        t.cap((0, pts[i][0], pts[i][1]), (0, pts[i + 1][0], pts[i + 1][1]), 0.17 - 0.02 * i, 0.15 - 0.02 * i,
              "S" if i % 2 == 0 else "titan")
        t.paint(s_ell((0, pts[i + 1][0], pts[i + 1][1]), 0.18), "chrome")                     # joint collar
    sculpt(p, p.glowp("Tail", A), studs="").cap((0, 2.1, 2.98), (0, 2.6, 3.72), 0.12, 0.05, "A",
                                                 flat=(0.5, 1, 1))
    return p


@species
def AstroCat():
    """Blueprint row AstroCat + References/D_V1_24_Pets/REF-134, REF-135: regal floating space cat in an indigo suit
    with a white star-marked chest plate and gold trim, big head with wide glowing cyber-cat eyes, pointed ears with
    neon tips, a gold tiara, an orbiting halo ring above the head, two pairs of holographic fins, curled star tail."""
    A = SPEC["AstroCat"][5]
    p = new_pet("AstroCat", pitch=0.095, fur=(112, 98, 176), gold=(255, 200, 70), D=(44, 36, 86),
                pink=(255, 150, 190), inner=(255, 170, 205), eye=(20, 24, 60), white=(236, 240, 252))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", A), studs="")
    for s in p.sides():
        v.cap((0.4, 0.02, 1.4), (0.42, -0.02, 0.5), 0.3, 0.2, "P")                            # leg
        v.ell((0.42, -0.12, 0.3), (0.3, 0.42, 0.3), "S", z=(0.0, None))               # white space boot
        v.paint(s_box((0.42, -0.1, 0.62), (0.34, 0.46, 0.05)), "gold", only=["S", "P"])         # boot cuff
        for dx in (-0.1, 0.1):
            v.cut(s_box((0.42 + dx, -0.56, 0.12), (0.025, 0.1, 0.2)))                          # toe notches
        BG.box((0.42, -0.12, 0.05), (0.18, 0.26, 0.05), "A")                                    # thruster sole
        v.cap((0.68, -0.02, 2.5), (0.92, -0.22, 1.78), 0.22, 0.18, "P")                         # arm
        v.ell((0.94, -0.26, 1.66), (0.22, 0.22, 0.22), "S")                                      # glove
        v.ell((0.62, 0.0, 2.62), (0.36, 0.42, 0.24), "gold", stud=True)                          # gold pauldron
    v.ell((0, 0.05, 1.95), (0.76, 0.62, 0.84), "P")                                              # torso
    v.paint(s_fn((-2, -2, 1.2), (2, 2, 1.36), lambda X, Y, Z: (Z > 1.2) & (Z < 1.36)), "gold")  # belt
    v.box((0, -0.52, 2.0), (0.46, 0.14, 0.5), "S", rnd=0.16)                                    # white chest plate
    v.paint(s_box((0, -0.62, 2.0), (0.5, 0.06, 0.56)), "gold", only="P")                        # gold plate trim
    v.stamp(["..g..", "..g..", "ggggg", ".ggg.", ".g.g."], -0.12, 2.16, pal={"g": "gold"})   # star marks
    v.stamp([".g.", "ggg", ".g."], 0.22, 2.3, pal={"g": "gold"})
    v.stamp([".g.", "ggg", ".g."], 0.18, 1.74, pal={"g": "gold"})
    v.ell((0, 0.05, 2.78), (0.66, 0.56, 0.14), "gold")                                          # collar
    v.box((0, 0.66, 2.0), (0.46, 0.28, 0.48), "S", rnd=0.08, stud=True)                         # backpack
    v.paint(s_fn((-1, 0.6, 2.3), (1, 1.2, 2.4), lambda X, Y, Z: (Z > 2.3) & (Z < 2.4)), "gold")
    for s in p.sides():
        v.cyl((0.24, 0.84, 1.48), 0.11, 0.24, "gold", r2=0.15)                                   # pack nozzles
        BG.cyl((0.24, 0.84, 1.33), 0.09, 0.08, "A")
    BG.box((0, -0.68, 1.28), (0.1, 0.05, 0.08), "A", rot=(0, 45, 0))                            # belt gem
    # head: big round indigo cat head, white muzzle, glowing slit eyes under regal brows
    H = p.part("Head", motion="nod", pivot=(0, 0.05, 2.85))
    h = sculpt(p, H)
    h.ell((0, -0.05, 3.72), (0.98, 0.8, 0.8), "fur")
    for s in p.sides():
        h.ell((0.78, -0.2, 3.36), (0.34, 0.36, 0.28), "fur")                                    # cheek tuft
        h.box((0.56, -0.05, 4.62), (0.34, 0.16, 0.46), "fur", taper=(0.12, 0.45), rot=(0, 14, 0))  # pointed ear
        h.paint(s_box((0.56, -0.18, 4.58), (0.22, 0.08, 0.38), taper=(0.12, 0.45), rot=(0, 14, 0)), "inner")
        h.box((0.42, -0.74, 4.06), (0.3, 0.1, 0.06), "D", rot=(0, -14, 0))                      # regal brow
    h.paint(s_ell((0, 0.0, 4.4), (0.7, 0.86, 0.34)), "P", only="fur")                          # dark crown patch
    h.ell((0, -0.68, 3.36), (0.44, 0.24, 0.26), "S")                                            # white muzzle
    h.box((0, -0.9, 3.5), (0.11, 0.05, 0.07), "pink", rnd=0.03)                                 # nose
    h.stamp(["m.m", ".m."], 0, 3.24, pal={"m": "D"})                                        # cat mouth
    for mir, cx in ((False, -0.74), (True, 0.74)):
        h.stamp(["www...", "...www", "www..."], cx, 3.36, pal={"w": "white"}, mirror=mir)     # whiskers
    face_on(p, "Head", [".GGGG.",
                        "GGG#GG",
                        "GGG#GG",
                        "GGG#GG",
                        ".GG#G."], 0.4, 3.76, glow=A)
    HG = sculpt(p, p.glowp("Head", A), studs="")
    for s in p.sides():
        HG.cap((0.82, 0.0, 4.98), (0.88, 0.02, 5.3), 0.1, 0.04, "A", flat=(1, 0.6, 1))         # neon ear tips
    h.box((0, -0.62, 4.32), (0.34, 0.1, 0.06), "gold", rnd=0.03)                                # tiara band
    h.cap((0, -0.62, 4.32), (0, -0.66, 4.62), 0.12, 0.04, "gold")
    HG.box((0, -0.74, 4.38), (0.07, 0.04, 0.07), "A", rot=(0, 45, 0))                           # tiara gem
    # halo ring orbiting above the head (never over the face)
    Rg = p.part("Ring", parent="Head", motion="orbit", pivot=(0, -0.05, 5.0))
    Rg.ring(0.9, 1.0, 0.1, (0, -0.05, 5.0), rot=(-12, 0, 0), pal="gold", sides=16)
    p.glowp("Ring", A).ring(1.0, 1.12, 0.06, (0, -0.05, 5.0), rot=(-12, 0, 0), pal="A", sides=16)
    # two pairs of holographic fins
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="hover_fin", pivot=(0.6, 0.7, 2.4))
        w = sculpt(p, W)
        G = sculpt(p, p.glowp(nm, A), studs="")
        w.ell((0.62, 0.72, 2.4), (0.2, 0.2, 0.26), "gold")                                      # fin hub
        for (tip, lo, ra) in (((2.0, 1.0, 3.6), (1.84, 1.0, 2.8), 0.34), ((1.78, 1.0, 1.42), (1.0, 0.92, 1.3), 0.24)):
            w.cap((0.66, 0.74, 2.4), tip, 0.12, 0.06, "P")                                     # leading spar
            w.cap((0.66, 0.74, 2.4), lo, 0.1, 0.05, "D")                                       # trailing spar
            w.cap(tip, lo, 0.07, 0.05, "P")                                                    # outer spar
            G.add(s_tri((0.66, 0.74, 2.4), tip, lo, 0.085), "A")                                # holo membrane
            G.cut(s_cap((0.66, 0.74, 2.4), tip, 0.13, 0.07))
            G.cut(s_cap((0.66, 0.74, 2.4), lo, 0.11, 0.06))
    # curled tail with gold rings and a glowing star tip
    T_ = p.part("Tail", motion="swish", pivot=(0, 0.6, 1.45))
    t = sculpt(p, T_)
    pts = [(0.55, 1.45), (1.15, 1.28), (1.62, 1.6), (1.78, 2.25), (1.6, 2.8)]
    for i in range(4):
        t.cap((0, pts[i][0], pts[i][1]), (0, pts[i + 1][0], pts[i + 1][1]), 0.2 - 0.02 * i, 0.18 - 0.02 * i,
              "P" if i < 2 else "fur")
    for i in (1, 3):
        t.paint(s_ell((0, pts[i][0], pts[i][1]), (0.3, 0.12, 0.12)), "gold")
    p.glowp("Tail", A).prism(star_pts(5, 0.34, 0.15), 0.16, (0, 1.52, 3.06), pal="A", axis="y")
    return p
