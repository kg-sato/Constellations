"""Section 5, Lunar Crater: AlienJelly, MoonRabbit, CraterGolem, LunarWolf (Day 6 voxel sculpts)."""
import math

import numpy as np

from petkit import *


def s_cres(c, R, r, off, t):
    """helper (not in sculpt.py): a crescent in the x-z plane, centre c, outer radius R, the bite a disc of radius r
    moved `off` = (dx, dz) from the centre, t = half thickness along y"""
    cx, cy, cz = c

    def fn(X, Y, Z):
        return (((X - cx) ** 2 + (Z - cz) ** 2 <= R * R) & ((X - cx - off[0]) ** 2 + (Z - cz - off[1]) ** 2 > r * r)
                & (abs(Y - cy) <= t))
    return s_fn((cx - R, cy - t, cz - R), (cx + R, cy + t, cz + R), fn)


def limb(v, pts, rads, pal):
    """helper (not in sculpt.py): a jointed limb, tapered capsules through the joint points pts with radii rads"""
    for i in range(len(pts) - 1):
        v.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal)


@species
def AlienJelly():
    """Real proportions (moon jellyfish / sea nettle): bell 2.3 wide and 0.75 high (a low dome, three times as wide as
    high) with a thick scalloped margin, a hollow underside, radial canals on the dome, four frilled oral arms hanging
    from the centre to about twice the bell height, and long thin marginal tentacles trailing from the rim to the
    ground with a slow wave. Blueprint row AlienJelly (REF-136/137 for colours and signature features only): lime bell,
    white spots, a cyan glow band at the margin, three small glowing eyes, a glowing core in the hollow, tentacles
    fading from cyan to lime."""
    Sc = SPEC["AlienJelly"][4]
    p = new_pet("AlienJelly", pitch=0.068, L2=(196, 255, 150), D=(84, 180, 50), T2=(90, 236, 170), eye=(20, 50, 40),
                frill=(226, 255, 200))
    B = p.part("Body", motion="pulse")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", Sc), studs="")
    v.ell((0, 0, 2.5), (1.15, 1.15, 0.86), "P", z=(2.42, None))                                   # bell
    v.ell((0, 0, 2.46), (1.2, 1.2, 0.12), "L2")                                                    # thick margin
    v.cut(s_ell((0, 0, 2.36), (0.98, 0.98, 0.44)))                                                 # hollow underside
    for k in range(16):
        a = math.radians(11.25 + 22.5 * k)
        v.cut(s_ell((1.22 * math.cos(a), 1.22 * math.sin(a), 2.44), (0.1, 0.1, 0.2)))             # scallops
    v.paint(s_fn((-2, -2, 2.6), (2, 2, 3.5),
                 lambda X, Y, Z: (np.abs(np.cos(4 * np.arctan2(Y, X))) < 0.16) & (X * X + Y * Y > 0.12)), "D")  # radial canals
    v.paint(s_ell((0, 0, 3.4), (0.36, 0.36, 0.1)), "L2")                                           # pale crown
    for a, z, r in ((70, 2.86, 0.08), (110, 3.06, 0.07), (160, 2.78, 0.09), (205, 3.12, 0.07), (250, 2.82, 0.08),
                    (300, 3.08, 0.08), (335, 2.74, 0.07), (20, 3.1, 0.07)):
        ra = math.radians(a)
        rr = 1.15 * math.sqrt(max(0.0, 1 - ((z - 2.5) / 0.86) ** 2))
        v.paint(s_ell((rr * math.cos(ra), rr * math.sin(ra), z), r * 1.3), "A")                   # white spots
    BG.add(s_all(s_ell((0, 0, 2.36), (1.2, 1.2, 0.08)), s_fn((-2, -2, 2.2), (2, 2, 2.5),
                                                              lambda X, Y, Z: X * X + Y * Y > 1.0)), "A")  # glow band
    # three small glowing eyes on the front of the bell
    face_on(p, "Body", ["GG", "GG"], 0.22, 2.84, glow=Sc)
    v.stamp(["GG", "GG"], 0, 3.04, pal={"G": "eye"}, into=BG)
    F = sculpt(p, p.face("Body"), ao=0.0, studs="")
    for x, z in ((-0.22, 2.84), (0.22, 2.84), (0, 3.04)):
        v.stamp(["#"], x, z - 0.1, into=F)                                                          # dark lower lid
    # four frilled oral arms hanging from the centre
    import numpy as _np  # noqa: F401
    for k in range(4):
        a = math.radians(45 + 90 * k)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(0.12 * ca, 0.12 * sa, 2.5), (0.2 * ca, 0.2 * sa, 1.9), (0.16 * ca - 0.08 * sa, 0.16 * sa + 0.08 * ca, 1.35),
               (0.26 * ca + 0.06 * sa, 0.26 * sa - 0.06 * ca, 0.85)]
        limb(v, pts, [0.13, 0.11, 0.08, 0.05], "frill")
        for i, (x, y, z) in enumerate(pts[1:]):
            for sg in (-1, 1):
                v.ell((x + sg * 0.08 * -sa, y + sg * 0.08 * ca, z + 0.18), (0.07, 0.07, 0.16), "L2")  # frills
    # core: a glowing cube in the hollow, in a dark ring
    C = p.part("Core", motion="spin", pivot=(0, 0, 2.3))
    c = sculpt(p, C)
    c.add(s_all(s_cyl((0, 0, 2.3), 0.42, 0.1), s_fn((-1, -1, 2.1), (1, 1, 2.5),
                                                     lambda X, Y, Z: X * X + Y * Y > 0.3 ** 2)), "D")
    sculpt(p, p.glowp("Core", Sc), studs="").box((0, 0, 2.3), (0.16, 0.16, 0.16), "S", rot=(35, 45, 0))
    # six long marginal tentacles trailing to the ground with a slow wave
    for k in range(6):
        a = math.radians(30 + 60 * k)
        ca, sa = math.cos(a), math.sin(a)
        T_ = p.part("Tentacle%d" % (k + 1), motion="wave", pivot=(1.0 * ca, 1.0 * sa, 2.42))
        t = sculpt(p, T_)
        wv = 1 if k % 2 else -1
        prof = [(1.02, 0.0, 2.5, 0.075), (1.08, 0.08 * wv, 1.95, 0.07), (1.0, -0.1 * wv, 1.4, 0.065),
                (1.06, 0.1 * wv, 0.85, 0.06), (1.0, -0.06 * wv, 0.35, 0.055), (1.08, 0.08 * wv, 0.04, 0.05)]
        P_ = [(r * ca - tg * sa, r * sa + tg * ca, z, ra) for r, tg, z, ra in prof]
        for i in range(5):
            x0, y0, z0, a0 = P_[i]
            x1, y1, z1, a1 = P_[i + 1]
            t.cap((x0, y0, z0), (x1, y1, z1), a0, a1, ("S", "S", "T2", "T2", "P")[i])
    return p


@species
def MoonRabbit():
    """Real proportions (brown hare sitting up alert): long hind feet flat on the ground (0.9 long), big haunches,
    the body raised at about 60 degrees, a deep narrow chest, long thin front legs straight down to the ground, a
    neck, a long face (head 0.55 long, nose well forward), eyes high on the sides of the head, very long upright ears
    (1.15, twice the head length) with dark tips, a small upturned tail. Pale belly and chest, darker back.
    Blueprint row MoonRabbit (REF-138/139 for colours and signature features only): pearl coat, periwinkle ear
    trim and light crescent shoulder armour, a gold brooch, a gold crescent floating above the head, a glowing orb
    tail, a gold moon mark on the brow."""
    A = SPEC["MoonRabbit"][5]
    p = new_pet("MoonRabbit", pitch=0.06, gold=(255, 206, 80), D=(196, 204, 232), belly=(252, 250, 244),
                pink=(232, 160, 180), eye=(34, 26, 52), tip=(70, 80, 130))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", A), studs="")
    legs = []
    for s in p.sides():
        v.ell((0.28, 0.26, 0.52), (0.27, 0.52, 0.48), "P")                                          # haunch
        hl = leg1(p, s, "H", (0.26, 0.28, 0.08), 0.05, "P")                                        # hinged at the heel
        hl.ell((0.26, -0.12, 0.07), (0.11, 0.48, 0.07), "P", z=(0.0, None))                        # long hind foot
        for dx in (-0.04, 0.04):
            hl.cut(s_box((0.26 + dx, -0.58, 0.05), (0.01, 0.04, 0.2)))                             # toes
        fl = leg1(p, s, "F", (0.14, -0.3, 1.45), 0.12, "P")
        limb(fl, [(0.14, -0.3, 1.45), (0.15, -0.24, 1.0), (0.14, -0.38, 0.3), (0.14, -0.46, 0.06)],
             [0.12, 0.075, 0.06, 0.055], "P")                                                       # front leg
        fl.ell((0.14, -0.5, 0.05), (0.06, 0.1, 0.05), "P", z=(0.0, None))
        legs += [hl, fl]
    v.cap((0, 0.22, 0.64), (0, -0.1, 1.6), 0.42, 0.3, "P", flat=(0.92, 1, 1))                  # body sitting up
    v.ell((0, -0.2, 1.32), (0.29, 0.3, 0.38), "P")                                                 # chest
    for q in [v] + legs:
        q.paint(s_ell((0, -0.35, 1.1), (0.2, 0.2, 0.6)), "belly")                                   # pale chest / belly
    v.paint(s_ell((0, 0.45, 0.95), (0.4, 0.3, 0.7)), "D", only="P")                                # darker back
    v.cap((0, -0.12, 1.6), (0, -0.26, 1.92), 0.2, 0.16, "P")                                       # neck
    for s in p.sides():
        v.ell((0.22, -0.06, 1.6), (0.12, 0.2, 0.12), "S")                                          # crescent pauldron
        v.paint(s_ell((0.26, -0.06, 1.54), (0.12, 0.22, 0.05)), "gold", only="S")
    v.box((0, -0.4, 1.5), (0.05, 0.03, 0.05), "gold", rot=(0, 45, 0))                              # brooch
    BG.box((0, -0.44, 1.5), (0.03, 0.02, 0.03), "A")
    # head: long face, nose forward, eyes high on the sides
    H = p.part("Head", motion="nod", pivot=(0, -0.22, 1.88))
    h = sculpt(p, H)
    h.ell((0, -0.3, 2.12), (0.24, 0.28, 0.25), "P")                                                   # skull
    h.cap((0, -0.4, 2.04), (0, -0.58, 1.98), 0.18, 0.15, "P")                    # long muzzle
    h.paint(s_ell((0, -0.6, 1.88), (0.14, 0.14, 0.07)), "belly")                                    # pale chin
    h.box((0, -0.73, 2.02), (0.045, 0.02, 0.03), "pink")                                             # nose
    h.stamp(["m.m"], 0, 1.93, pal={"m": "pink"})
    F = sculpt(p, p.face("Head"), ao=0.0, studs="")
    h.stamp_sides(["#W", "##"], -0.36, 2.18, pal={"W": "shine"}, into=F)                            # side-set eyes
    HG = sculpt(p, p.glowp("Head", A), studs="")
    h.stamp(["gg", "g.", "gg"], 0, 2.3, pal={"g": "gold"}, into=HG)                                # brow moon
    # ears: very long, upright, dark tips, periwinkle trim
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        E = p.part(nm, parent="Head", motion="twitch", pivot=(0.08, -0.26, 2.24))
        e = sculpt(p, E)
        e.cap((0.08, -0.26, 2.2), (0.18, -0.2, 2.8), 0.11, 0.15, "P", flat=(1, 0.45, 1))            # widens to the middle
        e.cap((0.18, -0.2, 2.8), (0.26, -0.15, 3.42), 0.15, 0.04, "P", flat=(1, 0.45, 1))           # then tapers to a point
        e.paint(s_cap((0.1, -0.3, 2.4), (0.24, -0.22, 3.2), 0.08, 0.04), "S")                       # inner trim
        e.paint(s_fn((-1, -1, 3.14), (1, 1, 3.7), lambda X, Y, Z: Z > 3.14), "tip")                 # dark tip of the leaf
        e.paint(s_ell((0.09, -0.26, 2.42), (0.13, 0.08, 0.03)), "gold")                            # gold ring
    # gold crescent floating above the head
    Hl = p.part("Halo", motion="float", pivot=(0, -0.2, 3.8))
    sculpt(p, Hl).add(s_cres((0, -0.2, 3.8), 0.3, 0.24, (0, 0.13), 0.05), "gold")
    sculpt(p, p.glowp("Halo", A), studs="").add(s_cres((0, -0.27, 3.8), 0.27, 0.27, (0, 0.12), 0.025), "A")
    # tail: small upturned scut holding a glowing orb
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.6, 0.45))
    t = sculpt(p, T_)
    t.ell((0, 0.68, 0.48), (0.14, 0.12, 0.14), "belly")
    sculpt(p, p.glowp("Tail", (226, 236, 255)), studs="").ell((0, 0.8, 0.52), 0.09, "belly")
    return p


@species
def CraterGolem():
    """Real proportions (silverback gorilla, knuckle-walking): massive shoulders and chest well above the hips, the
    back sloping down to small hips, short thick legs, very long thick arms reaching the ground on the knuckles
    (arm 1.4 times the leg), forearms nearly as thick as the upper arms, a small head set low and forward between the
    shoulders with a sagittal crest, a heavy brow ridge, a protruding muzzle and a jaw. Silver saddle on the back.
    Rock: grey stone with darker basalt and a lighter silver saddle; blueprint row CraterGolem (REF-140/141 for colours
    and signature features only): glowing crystal chest core in a crack, glowing eyes, underbite fangs, floating
    boulders with cyan rune bands and crystals, ice spire crown, ice knuckle spikes, blue basalt plates."""
    A = SPEC["CraterGolem"][5]
    p = new_pet("CraterGolem", pitch=0.068, P2=(118, 118, 136), dark=(46, 52, 76), ice=(206, 236, 255),
                silver=(196, 198, 214), eye=(20, 30, 56))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", A), studs="")
    BGc = p.glowp("Body", A)
    for s in p.sides():
        lg = leg1(p, s, "", (0.42, 0.72, 1.55), 0.32, "P2")
        limb(lg, [(0.42, 0.72, 1.55), (0.52, 0.42, 0.92), (0.48, 0.66, 0.32)], [0.32, 0.26, 0.22], "P2")  # leg
        lg.ell((0.48, 0.52, 0.12), (0.22, 0.36, 0.12), "dark", z=(0.0, None))                        # foot
        for dx in (-0.12, 0.0, 0.12):
            lg.cut(s_box((0.48 + dx, 0.18, 0.08), (0.015, 0.08, 0.2)))                              # toes
    v.ell((0, -0.25, 2.5), (1.0, 0.72, 0.78), "P")                                                  # chest / shoulders
    v.ell((0, 0.65, 1.78), (0.62, 0.5, 0.5), "P2")                                                  # hips
    v.cap((0, -0.1, 2.5), (0, 0.6, 1.9), 0.7, 0.5, "P", flat=(1.25, 1, 1))                         # sloping back
    for s in p.sides():
        v.ell((0.78, -0.3, 2.86), (0.42, 0.42, 0.36), "P")                                          # shoulder mass
        v.box((0.42, -0.82, 2.46), (0.3, 0.14, 0.26), "S", rnd=0.12, rot=(0, 0, -8))               # basalt pec plate
    v.paint(s_ell((0, 0.35, 2.3), (0.66, 0.62, 0.5)), "silver", only="P")                          # silver saddle
    # chest crack with a dark rim; the core sits in it
    v.paint(s_ell((0, -0.86, 2.12), (0.38, 0.3, 0.42)), "dark", only=["P", "S"])
    v.cut(s_ell((0, -0.96, 2.12), (0.26, 0.3, 0.32)))
    v.stamp(["d.....d", ".d...d.", "..d.d.."], 0, 2.62, pal={"d": "dark"})
    for x, z, r in ((-0.42, 2.6, 0.14), (0.38, 2.2, 0.12)):                        # craters on the back
        v.paint(s_ell((x, 0.6, z), (r + 0.05, 0.5, r + 0.05)), "P2", only=["P", "silver"])
        v.cut(s_ell((x, 0.72, z + 0.1), (r, 0.3, r)))
    # floating boulders with rune bands and crystal clusters above the shoulders
    for s in p.sides():
        c = (1.0, 0.0, 3.42)
        v.ell(c, (0.3, 0.3, 0.26), "P2")
        band = s_all(s_ell(c, (0.33, 0.33, 0.29)), s_fn((0, -1, 3.37), (2, 1, 3.47),
                                                       lambda X, Y, Z: (Z > 3.37) & (Z < 3.47)))
        v.cut(band)
        BG.add(band, "A")
        for (bx, by, hh, lean) in ((0.95, -0.02, 0.4, 0.05), (1.1, 0.06, 0.3, 0.18), (0.86, 0.12, 0.26, -0.12)):
            BGc.spike((bx, by, 3.62), (bx + lean, by - 0.02, 3.62 + hh), 0.13, pal="A")
    C = p.part("Core", motion="pulse", pivot=(0, -0.86, 2.12))
    sculpt(p, C).box((0, -0.72, 2.12), (0.26, 0.08, 0.3), "S", rnd=0.06)
    sculpt(p, p.glowp("Core", A), studs="").add(
        s_fn((-0.3, -1.2, 1.7), (0.3, -0.7, 2.6),
             lambda X, Y, Z: (abs(X) / 0.2 + abs(Z - 2.12) / 0.32 <= 1.0) & (Y > -1.04 + 0.2 * abs(X) / 0.2) & (Y < -0.78)),
        "A")
    # head: small, low between the shoulders, sagittal crest, heavy brow, muzzle and jaw
    H = p.part("Head", motion="nod", pivot=(0, -0.6, 2.86))
    h = sculpt(p, H)
    h.ell((0, -0.86, 2.98), (0.3, 0.3, 0.3), "P")                                                   # skull
    h.cap((0, -0.72, 3.18), (0, -0.5, 3.3), 0.1, 0.06, "P", flat=(0.6, 1, 1))                      # sagittal crest
    h.box((0, -1.1, 3.08), (0.3, 0.1, 0.06), "P2", rnd=0.04)                                         # brow ridge
    h.ell((0, -1.1, 2.82), (0.22, 0.16, 0.16), "P2")                                                 # muzzle
    h.box((0, -1.08, 2.66), (0.2, 0.16, 0.08), "P2", rnd=0.04)                                       # jaw
    h.cut(s_box((0, -1.24, 2.74), (0.14, 0.06, 0.02)))                                               # mouth
    h.paint(s_ell((0, -0.86, 3.3), (0.12, 0.3, 0.06)), "P2")
    face_on(p, "Head", ["#G#"], 0.12, 2.98, glow=A)                                                   # deep-set eyes
    Fc = p.face("Head")
    p.teeth(Fc, -0.13, 0.13, 4, -1.2, 2.72, 0.06, down=False)                                         # lower teeth
    for x0 in (-0.15, 0.09):
        p.teeth(Fc, x0, x0 + 0.06, 1, -1.22, 2.72, 0.12, down=False)                                  # underbite fangs
    p.teeth(Fc, -0.1, 0.1, 3, -1.2, 2.76, 0.05)                                                       # upper teeth
    Cr = p.part("Crown", parent="Head", motion="float", pivot=(0, -0.8, 3.3))
    for x, y, hh, w in ((0, -0.78, 0.42, 0.13), (0.14, -0.84, 0.28, 0.1), (-0.14, -0.84, 0.28, 0.1),
                        (0.08, -0.62, 0.24, 0.09), (-0.08, -0.62, 0.24, 0.09)):
        Cr.spike((x, y, 3.24), (x * 1.3, y, 3.24 + hh), w, pal="ice")                                 # ice spires
    p.glowp("Crown", A).spike((0, -0.78, 3.4), (0, -0.78, 3.78), 0.07, pal="A")
    # arms: very long and thick, knuckle-walking
    for s in p.sides():
        nm = "ArmL" if s > 0 else "ArmR"
        big = 1.0 if s > 0 else 1.1
        Ar = p.part(nm, motion="pound", pivot=(0.86, -0.3, 2.8))
        a = sculpt(p, Ar)
        a.ell((0.92, -0.3, 2.78), (0.36, 0.38, 0.36), "P")                                         # shoulder
        limb(a, [(0.98, -0.32, 2.62), (1.24, -0.26, 1.62), (1.14, -0.68, 0.52)], [0.3, 0.27 * big, 0.3 * big], "P")
        a.ell((1.24, -0.2, 1.62), (0.24, 0.26, 0.22), "P2")                                           # elbow
        a.paint(s_fn((0, -2, 1.18), (3, 2, 1.26), lambda X, Y, Z: (Z > 1.18) & (Z < 1.26)), "S")     # rune band
        a.box((1.12, -0.72, 0.24), (0.27 * big, 0.3 * big, 0.24 * big), "P", rnd=0.18)              # knuckle fist
        for dz in (-0.06, 0.06):
            a.cut(s_box((1.12, -0.7 - 0.3 * big, 0.24 + dz), (0.3, 0.03, 0.012)))                    # finger grooves
        a.paint(s_box((1.12, -0.7, 0.24 + 0.2 * big), (0.3 * big, 0.34 * big, 0.04)), "S")            # knuckle plate
        for dx in (-0.12, 0.0, 0.12):
            Ar.spike((1.12 + dx * big, -0.7 - 0.24 * big, 0.36), (1.12 + dx * big, -0.7 - 0.46 * big, 0.36), 0.08,
                     pal="ice")
    return p


@species
def LunarWolf():
    """Real proportions (grey wolf): body (withers to rump) 2.2, withers height 2.45 (legs longer than the chest is
    deep, chest bottom at 0.55 of withers height), chest narrow and deep, waist tucked, thick neck carried forward and
    up, head 0.85 long (a third of the body) with a long tapered muzzle about half the head, upright triangular ears,
    tail 1.3 hanging low. Front legs: scapula, elbow behind the chest, straight forearm, wrist, sloped pastern.
    Hind legs: thick thigh, stifle forward, long gaskin back to a high hock, near-vertical metatarsus.
    Blueprint row LunarWolf (REF-142/143 for colours and signature features only): silver wolf with a pale underside,
    darker saddle and mask, light violet armour with gold trim, glowing gold eyes, snarling jaw with white fangs, a
    gold crescent behind the head, twin moon-mist tail plumes."""
    A = SPEC["LunarWolf"][5]
    p = new_pet("LunarWolf", pitch=0.07, gold=(255, 206, 84), D=(132, 138, 176), pale=(238, 240, 250),
                gum=(110, 34, 76), mist=(200, 190, 255), nose=(36, 34, 60), eye=(30, 20, 50), claw=(236, 236, 244))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", A), studs="")
    legs = []
    for s in p.sides():
        # foreleg: scapula -> elbow -> wrist -> paw
        fu, fl = leg2(p, s, "F", [(0.32, -0.95, 2.35), (0.38, -0.78, 1.45), (0.36, -0.86, 0.46), (0.36, -0.98, 0.16)],
                      [0.28, 0.17, 0.13, 0.11], "P")
        fl.ell((0.36, -1.08, 0.1), (0.15, 0.22, 0.1), "P", z=(0.0, None))                        # fore paw
        # hind leg: hip -> stifle -> hock -> paw
        hu, hl = leg2(p, s, "H", [(0.34, 1.05, 2.2), (0.38, 0.72, 1.36), (0.36, 1.26, 0.6), (0.36, 1.14, 0.16)],
                      [0.36, 0.19, 0.12, 0.1], "P")
        hu.ell((0.38, 0.86, 1.62), (0.22, 0.38, 0.44), "P")                                         # thigh muscle
        hl.ell((0.36, 1.04, 0.1), (0.14, 0.2, 0.1), "P", z=(0.0, None))                          # hind paw
        for y0, lo in ((-1.08, fl), (1.04, hl)):
            for dx in (-0.05, 0.05):
                lo.cut(s_box((0.36 + dx, y0 - 0.2, 0.08), (0.012, 0.06, 0.2)))                   # toes
            for dx in (-0.08, 0.0, 0.08):
                lo.part.spike((0.36 + dx, y0 - 0.17, 0.06), (0.36 + dx, y0 - 0.3, 0.02), 0.05, pal="claw")
        fl.paint(s_box((0.36, -0.9, 0.62), (0.2, 0.3, 0.06)), "gold", only="P")                 # gold wrist band
        hl.paint(s_box((0.36, 1.24, 0.68), (0.2, 0.3, 0.06)), "gold", only="P")                 # gold hock band
        legs += [fu, fl, hu, hl]
    v.ell((0, -0.72, 1.9), (0.5, 0.64, 0.62), "P")                                                 # deep chest
    v.cap((0, -0.75, 2.12), (0, 1.0, 2.1), 0.48, 0.38, "P", flat=(0.92, 1, 1))                   # ribs to loin
    v.ell((0, 1.0, 2.08), (0.38, 0.42, 0.38), "P")                                                 # hips / croup
    v.ell((0, -0.82, 2.38), (0.32, 0.4, 0.3), "P")                                                 # withers
    v.cap((0, -0.95, 2.35), (0, -1.6, 2.98), 0.4, 0.3, "P")                                       # thick neck
    # markings: pale underside and throat, darker saddle
    for q in [v] + legs:
        q.paint(s_ell((0, -0.2, 1.62), (0.6, 1.5, 0.34)), "pale")
        q.paint(s_ell((0, -1.2, 2.2), (0.36, 0.4, 0.62)), "pale")
        q.paint(s_ell((0, 0.1, 2.62), (0.6, 1.3, 0.3)), "D", only="P")
    # neck ruff: layered tufts round the neck and chest
    for i in range(11):
        a = math.radians(-115 + 25 * i)
        for yy, rr, L in ((-1.36, 0.36, 0.62), (-1.14, 0.38, 0.58)):
            v.cap((rr * math.cos(a), yy, 2.6 + rr * math.sin(a)),
                  (L * math.cos(a), yy + 0.14, 2.6 + L * math.sin(a) - 0.18), 0.17, 0.05,
                  "pale" if i in (0, 10) else "P")                                                 # thick neck ruff
    for x in (-0.12, 0.12, 0.0):
        v.cap((x, -1.38, 2.2), (x * 1.4, -1.46, 1.78), 0.12, 0.04, "pale")                        # chest ruff
    # light armour that follows the shoulders and back, gold trim, studded saddle
    for s in p.sides():
        v.ell((0.36, -0.86, 2.3), (0.14, 0.34, 0.26), "S")                                          # shoulder guard
        v.paint(s_ell((0.4, -0.86, 2.18), (0.14, 0.38, 0.06)), "gold", only="S")
    v.box((0, 0.28, 2.5), (0.3, 0.42, 0.04), "S", stud=True)                                       # saddle plate
    v.paint(s_box((0, 0.28, 2.42), (0.38, 0.5, 0.02)), "gold", only=["D", "P"])
    v.paint(s_ell((0, -1.48, 2.72), (0.42, 0.22, 0.1)), "S")                                       # collar
    v.stamp(["gg", "g.", "gg"], 0, 2.76, pal={"g": "gold"}, skip=-1.65)                            # collar clasp
    v.stamp(["..GG", ".G..", "G...", ".G..", "..GG"], 0, 2.02, pal={"G": "A"}, into=BG)           # chest moon
    # head: skull with a stop, long tapered muzzle, nose pad, cheek ruffs, upright ears
    H = p.part("Head", motion="nod", pivot=(0, -1.55, 2.95))
    h = sculpt(p, H)
    h.ell((0, -1.86, 3.22), (0.35, 0.36, 0.3), "P")                                               # skull
    h.cap((0, -2.05, 3.16), (0, -2.66, 3.04), 0.18, 0.11, "P", flat=(1.15, 1, 0.92))              # muzzle
    h.paint(s_cap((0, -2.05, 3.22), (0, -2.6, 3.1), 0.1, 0.05), "D")                              # dark muzzle bridge
    h.paint(s_ell((0, -2.1, 3.0), (0.2, 0.5, 0.08)), "pale")                                       # pale lip line
    h.box((0, -2.72, 3.1), (0.07, 0.04, 0.045), "nose", rnd=0.02)                                   # nose pad
    for s in p.sides():
        h.ell((0.26, -1.82, 3.04), (0.12, 0.2, 0.18), "pale")                                       # cheek ruff
        h.box((0.18, -1.74, 3.56), (0.14, 0.06, 0.22), "P", taper=(0.15, 0.5), rot=(-6, 10, 0))     # upright ear
        h.paint(s_box((0.18, -1.8, 3.54), (0.08, 0.02, 0.15), taper=(0.15, 0.5), rot=(-6, 10, 0)), "D")
        h.box((0.13, -2.08, 3.36), (0.08, 0.06, 0.02), "D", rot=(0, -18, 0))                       # brow ridge
    face_on(p, "Head", ["GG#"], 0.13, 3.3, glow=A)                                                  # small glowing eyes
    Fc = p.face("Head")
    p.teeth(Fc, -0.1, 0.1, 4, -2.6, 3.0, 0.07)                                                     # upper fangs
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.95, 3.0))
    j = sculpt(p, J)
    j.cap((0, -1.95, 2.98), (0, -2.5, 2.88), 0.12, 0.07, "pale", flat=(1.1, 1, 0.8))
    j.paint(s_cap((0, -2.05, 2.96), (0, -2.45, 2.92), 0.07, 0.04), "gum")
    p.teeth(p.face("Jaw"), -0.07, 0.07, 3, -2.48, 2.92, 0.06, down=False)                         # lower fangs
    # gold crescent behind the head
    Cs = p.part("Crescent", parent="Head", motion="glow_pulse", pivot=(0, -1.55, 3.55))
    sculpt(p, Cs).add(s_cres((0, -1.5, 3.72), 0.96, 0.76, (0, 0.34), 0.06), "gold")
    sculpt(p, p.glowp("Crescent", A), studs="").add(s_cres((0, -1.59, 3.72), 0.88, 0.8, (0, 0.32), 0.03), "A")
    # twin bushy tails carried low, moon-mist tips
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.3, 2.2))
    t = sculpt(p, T_)
    TG = sculpt(p, p.glowp("Tail", (210, 200, 255)), studs="")
    for s in p.sides():
        limb(t, [(0.04, 1.25, 2.22), (0.1, 1.7, 1.95), (0.16, 2.0, 1.45)], [0.14, 0.2, 0.18], "P")
        t.paint(s_ell((0.13, 1.85, 1.7), (0.3, 0.1, 0.3)), "gold")                                # gold plume ring
        t.paint(s_ell((0.16, 2.0, 1.48), (0.3, 0.3, 0.2)), "mist")
        tip = s_cap((0.16, 2.0, 1.45), (0.18, 2.08, 1.12), 0.18, 0.06)
        t.cut(tip)
        TG.add(tip, "A")
    return p
