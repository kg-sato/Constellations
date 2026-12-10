"""Section 5, Lunar Crater: AlienJelly, MoonRabbit, CraterGolem, LunarWolf (Day 6 voxel sculpts)."""
import math

from petkit import *


def s_cres(c, R, r, off, t):
    """helper (not in sculpt.py): a crescent in the x-z plane, centre c, outer radius R, the bite a disc of radius r
    moved `off` = (dx, dz) from the centre, t = half thickness along y"""
    cx, cy, cz = c

    def fn(X, Y, Z):
        return (((X - cx) ** 2 + (Z - cz) ** 2 <= R * R) & ((X - cx - off[0]) ** 2 + (Z - cz - off[1]) ** 2 > r * r)
                & (abs(Y - cy) <= t))
    return s_fn((cx - R, cy - t, cz - R), (cx + R, cy + t, cz + R), fn)


@species
def AlienJelly():
    """Blueprint row AlienJelly + References/D_V1_24_Pets/REF-136, REF-137: lime bell dome with white spots and a
    stepped pale rim over a cyan glow band, three glowing cyan eyes with a cocked brow and a smirk, a glowing core
    cube in the hollow under the bell, six curling tentacles fading from cyan to lime."""
    Sc = SPEC["AlienJelly"][4]
    p = new_pet("AlienJelly", pitch=0.1, L2=(196, 255, 150), D=(64, 160, 40), T2=(90, 236, 170), eye=(20, 50, 40))
    B = p.part("Body", motion="pulse")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", Sc), studs="")
    v.ell((0, 0, 2.3), (1.3, 1.3, 1.42), "P", z=(2.12, None))                                  # bell
    v.ell((0, 0, 2.24), (1.42, 1.42, 0.2), "L2")                                               # stepped rim
    v.cut(s_ell((0, 0, 2.0), (0.82, 0.82, 0.5)))                                               # hollow under the bell
    v.paint(s_fn((-2, -2, 3.0), (2, 2, 3.08), lambda X, Y, Z: (Z > 3.5) & (Z < 3.58)), "D")    # tier line
    v.paint(s_ell((0, 0, 3.72), (0.56, 0.56, 0.2)), "L2")                                      # pale crown
    v.box((0, 0, 3.74), (0.42, 0.42, 0.06), "L2", stud=True)                                   # flat crown plate
    BG.add(s_all(s_ell((0, 0, 2.08), (1.38, 1.38, 0.1)), s_fn((-2, -2, 1.9), (2, 2, 2.3),
                                                               lambda X, Y, Z: X * X + Y * Y > 0.88 ** 2)), "A")  # glow band
    for a, z, r in ((60, 2.7, 0.15), (115, 3.0, 0.13), (160, 2.62, 0.17), (205, 3.12, 0.12), (250, 2.72, 0.15),
                    (300, 3.02, 0.14), (90, 3.45, 0.12), (225, 3.5, 0.11), (330, 2.6, 0.12)):
        ra = math.radians(a)
        rr = 1.3 * math.sqrt(max(0.0, 1 - ((z - 2.3) / 1.42) ** 2))
        v.paint(s_ell((rr * math.cos(ra), rr * math.sin(ra), z), r * 1.2), "A")               # white spots
    for s in p.sides():                                                                          # antennae
        v.cap((0.52, 0.0, 3.5), (0.62, 0.04, 4.1), 0.06, 0.05, "D")
        BG.ell((0.64, 0.04, 4.18), 0.12, "A")
    # face: two glowing eyes, a third eye above, a cocked brow, a smirk
    face_on(p, "Body", [".####.",
                        "#WW###",
                        "#WW###",
                        "#GGGG#",
                        ".GGGG."], 0.42, 2.76, glow=Sc, pal={"W": "shine"})
    F = sculpt(p, p.face("Body"), ao=0.0, studs="")
    third = [".##.", "#W##", "#GG#", ".GG."]
    v.stamp([r.replace("G", ".") for r in third], 0, 3.46, pal={"W": "shine"}, into=F)       # third eye
    v.stamp(["".join(ch if ch == "G" else "." for ch in r) for r in third], 0, 3.46, pal={"G": "eye"}, into=BG)
    v.stamp(["DDDDD."], -0.44, 3.16, pal={"D": "mouth"})                                          # flat brow
    v.stamp(["...DD", ".DDD.", "DD..."], 0.44, 3.22, pal={"D": "mouth"})                          # cocked brow
    v.stamp(["......m", "m....m.", ".mmmm.."], 0.05, 2.44, pal={"m": "mouth"})               # smirk
    # core: a glowing cube spinning in the hollow, in a dark ring
    C = p.part("Core", motion="spin", pivot=(0, 0, 2.0))
    c = sculpt(p, C)
    c.add(s_all(s_cyl((0, 0, 1.98), 0.5, 0.12), s_fn((-1, -1, 1.8), (1, 1, 2.2),
                                                      lambda X, Y, Z: X * X + Y * Y > 0.38 ** 2)), "D")
    sculpt(p, p.glowp("Core", Sc), studs="").box((0, 0, 1.98), (0.22, 0.22, 0.22), "S", rot=(35, 45, 0))
    # six tentacles: cyan near the bell, lime toward the curled tips
    for k in range(6):
        a = math.radians(30 + 60 * k)
        ca, sa = math.cos(a), math.sin(a)
        T_ = p.part("Tentacle%d" % (k + 1), motion="wave", pivot=(0.98 * ca, 0.98 * sa, 2.1))
        t = sculpt(p, T_)
        ln = 1.0 if k % 2 else 0.82
        wv = 1 if k % 2 else -1                                                                 # alternate the wave
        prof = [(0.98, 0.0, 2.3, 0.19), (1.14, 0.1 * wv, 1.8, 0.17), (1.06, -0.12 * wv, 1.25, 0.15),
                (1.12, 0.1 * wv, 1.25 - 0.62 * ln, 0.12), (1.24, 0.2 * wv, 1.25 - 1.0 * ln, 0.09),
                (1.36, 0.14 * wv, 1.25 - 1.1 * ln, 0.07)]
        P_ = [(r * ca - tg * sa, r * sa + tg * ca, z, ra) for r, tg, z, ra in prof]
        for i in range(5):
            x0, y0, z0, a0 = P_[i]
            x1, y1, z1, a1 = P_[i + 1]
            t.cap((x0, y0, z0), (x1, y1, z1), a0, a1, ("S", "T2", "T2", "P", "P")[i], flat=(1.0, 1.0, 1.0))
        for i in (1, 2):
            t.paint(s_ell(P_[i][:3], (0.24, 0.24, 0.05)), "D")                                # ring bands
    return p


@species
def MoonRabbit():
    """Blueprint row MoonRabbit + References/D_V1_24_Pets/REF-138, REF-139: pearl moon hare sitting upright, big
    head with gold-glow moon eyes and a crescent mark, tall ears with periwinkle inners and gold rings, crescent
    shoulder armour with a studded top, cape, gold brooch, a big floating gold crescent between the ears, orb tail."""
    A = SPEC["MoonRabbit"][5]
    p = new_pet("MoonRabbit", pitch=0.1, gold=(255, 206, 80), trim=(120, 160, 236), belly=(255, 246, 226),
                pink=(255, 150, 180), eye=(56, 36, 104), cheek=(255, 176, 200))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", A), studs="")
    for s in p.sides():
        v.ell((0.6, 0.3, 0.56), (0.44, 0.66, 0.56), "P")                                       # haunch
        v.ell((0.56, -0.38, 0.15), (0.24, 0.5, 0.15), "P", z=(0.0, None))                      # long foot
        for dx in (-0.08, 0.08):
            v.cut(s_box((0.56 + dx, -0.86, 0.1), (0.022, 0.1, 0.2)))                          # toe notches
        v.cap((0.32, -0.45, 1.3), (0.34, -0.56, 0.3), 0.18, 0.15, "P")                         # foreleg
        v.ell((0.34, -0.62, 0.14), (0.17, 0.22, 0.14), "P", z=(0.0, None))                     # paw
    v.ell((0, 0.05, 1.42), (0.78, 0.66, 0.96), "P")                                            # torso
    v.paint(s_ell((0, -0.55, 1.3), (0.5, 0.3, 0.72)), "belly")                                 # white belly
    v.add(s_ell((0, 0.1, 1.5), (0.84, 0.74, 1.0), y=(0.3, None), z=(0.6, 2.0)), "S")           # cape
    v.paint(s_fn((-2, 0.3, 0.6), (2, 1.2, 0.72), lambda X, Y, Z: Z < 0.72), "trim", only="S")  # cape hem
    for s in p.sides():
        v.ell((0.66, 0.0, 2.08), (0.34, 0.46, 0.24), "S")                                      # crescent pauldron
        v.paint(s_ell((0.66, -0.06, 1.98), (0.4, 0.52, 0.12)), "gold", only="S")              # gold rim
    v.box((0, 0.76, 2.04), (0.44, 0.3, 0.1), "S", rnd=0.04, stud=True)                        # moon saddle (rider seat)
    v.paint(s_box((0, 0.76, 1.96), (0.52, 0.4, 0.03)), "gold", only="S")
    v.box((0, -0.66, 1.95), (0.16, 0.06, 0.16), "gold", rnd=0.05, rot=(0, 45, 0))              # brooch
    BG.box((0, -0.74, 1.95), (0.06, 0.03, 0.06), "A", rot=(0, 45, 0))                          # brooch gem
    # head: big round moon head
    H = p.part("Head", motion="nod", pivot=(0, -0.05, 2.3))
    h = sculpt(p, H)
    h.ell((0, -0.1, 2.95), (0.92, 0.78, 0.78), "P")
    for s in p.sides():
        h.ell((0.52, -0.44, 2.6), (0.34, 0.3, 0.26), "P")                                      # cheek
    h.ell((0, -0.76, 2.64), (0.3, 0.14, 0.2), "belly")                                         # muzzle
    h.stamp(["pp", "pp"], 0, 2.78, pal={"p": "pink"})                                          # nose
    h.stamp(["..m..", "mm.mm"], 0, 2.6, pal={"m": "mouth"})
    for mir, cx in ((False, -0.56), (True, 0.56)):
        h.stamp(["ccc", "ccc"], cx, 2.62, pal={"c": "cheek"}, mirror=mir)                    # blush
    face_on(p, "Head", [".###.",
                        "#WW##",
                        "#WW##",
                        "#####",
                        "###w#",
                        ".###."], 0.47, 3.0, pal={"W": "shine", "w": "shine"})
    HG = sculpt(p, p.glowp("Head", A), studs="")
    h.stamp(["..ggg", ".gg..", ".g...", ".gg..", "..ggg"], 0, 3.52, pal={"g": "gold"}, into=HG)  # brow moon
    # ears: tall, rounded tips, periwinkle inner, gold ring
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        E = p.part(nm, parent="Head", motion="twitch", pivot=(0.34, -0.05, 3.5))
        e = sculpt(p, E)
        e.cap((0.34, -0.05, 3.42), (0.54, 0.02, 4.66), 0.3, 0.24, "P", flat=(1, 0.45, 1))
        e.paint(s_cap((0.35, -0.2, 3.7), (0.54, -0.14, 4.58), 0.18, 0.14), "S")                # inner ear
        e.paint(s_ell((0.37, -0.04, 3.78), (0.36, 0.2, 0.05)), "gold")                         # gold ring
    # big floating gold crescent between the ears
    Hl = p.part("Halo", motion="float", pivot=(0, -0.05, 4.5))
    hl = sculpt(p, Hl)
    hl.add(s_cres((0, -0.02, 4.5), 0.76, 0.6, (0, 0.34), 0.12), "gold")
    sculpt(p, p.glowp("Halo", A), studs="").add(s_cres((0, -0.19, 4.5), 0.66, 0.64, (0, 0.3), 0.05), "A")
    # tail: fluffy tuft holding a glowing moon orb
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.6, 0.7))
    t = sculpt(p, T_)
    t.ell((0, 0.76, 0.72), (0.3, 0.26, 0.3), "P")
    orb = s_ell((0, 1.0, 0.8), 0.22)
    t.cut(orb)
    sculpt(p, p.glowp("Tail", (226, 236, 255)), studs="").add(orb, "belly")
    return p


@species
def CraterGolem():
    """Blueprint row CraterGolem + References/D_V1_24_Pets/REF-140, REF-141: gorilla-built moon-rock colossus, round
    cratered head with a heavy brow, glowing cyan eyes and an underbite jaw with white fangs, chest cracked open on a
    glowing crystal core, blue basalt plates, floating boulders with cyan rune bands and crystal clusters, huge
    asymmetric fists with ice knuckle spikes, ice spire crown."""
    A = SPEC["CraterGolem"][5]
    p = new_pet("CraterGolem", pitch=0.1, P2=(120, 120, 138), dark=(46, 52, 76), ice=(206, 236, 255),
                gold=(240, 190, 70), eye=(20, 30, 56))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", A), studs="")
    BGc = p.glowp("Body", A)
    for s in p.sides():
        v.cap((0.64, 0.12, 1.4), (0.66, 0.08, 0.4), 0.46, 0.4, "P2")                           # stumpy leg
        v.box((0.66, -0.02, 0.2), (0.5, 0.6, 0.2), "dark", rnd=0.14)                            # foot
        for dx in (-0.2, 0.0, 0.2):
            v.box((0.66 + dx, -0.6, 0.13), (0.08, 0.1, 0.13), "P2", rnd=0.03)                  # stone toes
    v.ell((0, 0.15, 1.5), (1.0, 0.72, 0.46), "P2")                                             # hips
    v.paint(s_fn((-2, -2, 1.48), (2, 2, 1.62), lambda X, Y, Z: (Z > 1.48) & (Z < 1.62)), "gold")  # belt
    v.ell((0, 0.05, 2.78), (1.42, 0.95, 1.12), "P")                                            # torso
    for s in p.sides():
        v.ell((1.0, 0.1, 3.34), (0.62, 0.66, 0.52), "P")                                       # shoulder hump
        v.box((0.66, -0.78, 3.1), (0.44, 0.22, 0.38), "S", rnd=0.2, rot=(0, 0, -8 * s))       # basalt chest plate
    v.box((0, 0.36, 3.84), (0.62, 0.44, 0.08), "S", rnd=0.04, stud=True)                         # back slab
    # chest crack: a cavity with a dark ragged rim
    v.paint(s_ell((0, -0.9, 2.58), (0.6, 0.4, 0.78)), "dark", only=["P", "S"])
    v.cut(s_ell((0, -1.0, 2.58), (0.42, 0.4, 0.62)))
    v.stamp(["d.......d", ".d.....d.", "..d...d.."], 0, 3.34, pal={"d": "dark"})             # crack lines
    v.stamp(["..d...d..", ".d.....d.", "d.......d"], 0, 1.84, pal={"d": "dark"})
    for x, z, r in ((-0.6, 3.1, 0.24), (0.55, 2.45, 0.2), (0.12, 3.4, 0.16), (-0.3, 2.2, 0.14)):  # back craters
        v.paint(s_ell((x, 1.0, z), (r + 0.08, 0.3, r + 0.08)), "P2", only="P")
        v.cut(s_ell((x, 1.02, z), (r, 0.12, r)))
    # floating boulders with cyan rune bands and crystal clusters
    for s in p.sides():
        c = (1.62, 0.16, 4.15)
        v.ell(c, (0.46, 0.46, 0.4), "P2")
        band = s_all(s_ell(c, (0.5, 0.5, 0.44)), s_fn((0, -1, 4.08), (3, 1, 4.2),
                                                      lambda X, Y, Z: (Z > 4.08) & (Z < 4.2)))
        v.cut(band)
        BG.add(band, "A")
        for (bx, by, h_, lean) in ((1.5, 0.1, 0.62, 0.1), (1.74, 0.0, 0.46, 0.3), (1.38, 0.32, 0.4, -0.2)):
            BGc.spike((bx, by, 4.42), (bx + lean, by - 0.04, 4.42 + h_), 0.2, pal="A")
    # core: a glowing crystal set in the crack
    C = p.part("Core", motion="pulse", pivot=(0, -0.9, 2.58))
    sculpt(p, C).box((0, -0.68, 2.58), (0.4, 0.1, 0.56), "S", rnd=0.1)
    sculpt(p, p.glowp("Core", A), studs="").add(
        s_fn((-0.4, -1.2, 1.9), (0.4, -0.76, 3.3),
             lambda X, Y, Z: (abs(X) / 0.32 + abs(Z - 2.58) / 0.56 <= 1.0) & (Y > -1.12 + 0.3 * abs(X) / 0.32)
             & (Y < -0.78)), "A")
    # head: round cratered moon head, heavy brow, underbite jaw with fangs
    H = p.part("Head", motion="nod", pivot=(0, -0.5, 3.6))
    h = sculpt(p, H)
    h.ell((0, -0.6, 4.12), (0.72, 0.64, 0.66), "P")
    for x, y, z, r in ((0.34, -0.8, 4.6, 0.13), (-0.42, -0.6, 4.62, 0.11), (0.0, -0.3, 4.7, 0.12),
                       (-0.62, -0.7, 4.15, 0.1), (0.62, -0.55, 4.0, 0.1)):
        d = math.sqrt(x * x + (y + 0.6) ** 2 + (z - 4.12) ** 2)
        n = (x / d, (y + 0.6) / d, (z - 4.12) / d)
        h.paint(s_ell((x, y, z), r + 0.07), "P2")
        h.cut(s_ell((x + n[0] * 0.04, y + n[1] * 0.04, z + n[2] * 0.04), r))                 # craters
    h.box((0, -1.08, 4.34), (0.62, 0.2, 0.12), "P2", rnd=0.08)                                 # heavy brow
    h.box((0, -1.02, 3.62), (0.5, 0.32, 0.2), "P2", rnd=0.1)                                   # jaw
    h.cut(s_box((0, -1.3, 3.86), (0.36, 0.1, 0.04)))                                           # mouth slot
    face_on(p, "Head", ["#####.",
                        "#GG#G#",
                        "#GGGG#",
                        ".####."], 0.32, 4.1, glow=A)
    Fc = p.face("Head")
    p.teeth(Fc, -0.4, 0.4, 5, -1.3, 3.82, 0.16, down=False)                                    # underbite fangs
    for x0 in (-0.38, 0.24):
        p.teeth(Fc, x0, x0 + 0.14, 1, -1.32, 3.8, 0.3, down=False)                            # big tusks
    p.teeth(Fc, -0.3, 0.3, 4, -1.3, 3.92, 0.1)                                                 # upper teeth
    # ice spire crown
    Cr = p.part("Crown", parent="Head", motion="float", pivot=(0, -0.6, 4.76))
    for x, y, hh, w in ((0, -0.6, 0.86, 0.28), (0.3, -0.66, 0.6, 0.22), (-0.3, -0.66, 0.6, 0.22),
                        (0.18, -0.36, 0.48, 0.18), (-0.18, -0.36, 0.48, 0.18)):
        Cr.spike((x, y, 4.7), (x * 1.3, y - 0.02, 4.7 + hh), w, pal="ice")
    p.glowp("Crown", A).spike((0, -0.62, 5.0), (0, -0.62, 5.7), 0.12, pal="A")
    # arms: shoulder, thick forearm with a rune band, huge fist with ice knuckle spikes
    for s in p.sides():
        nm = "ArmL" if s > 0 else "ArmR"
        big = 1.0 if s > 0 else 1.15
        Ar = p.part(nm, motion="pound", pivot=(1.4, 0.05, 3.4))
        a = sculpt(p, Ar)
        a.ell((1.5, 0.05, 3.3), (0.48, 0.52, 0.46), "P")                                       # shoulder
        a.cap((1.6, 0.05, 3.1), (1.72, -0.02, 2.2), 0.36, 0.34, "P2")                          # upper arm
        a.cap((1.72, -0.02, 2.2), (1.8, -0.1, 1.4), 0.4 * big, 0.44 * big, "P")                # forearm
        a.paint(s_fn((0, -2, 1.9), (3, 2, 2.0), lambda X, Y, Z: (Z > 1.9) & (Z < 2.0)), "S")  # rune band
        a.box((1.82, -0.14, 1.0), (0.46 * big, 0.5 * big, 0.42 * big), "P", rnd=0.22)         # fist
        for dz in (-0.14, 0.14):
            a.cut(s_box((1.82, -0.14 - 0.5 * big, 1.0 + dz), (0.5, 0.05, 0.02)))              # finger grooves
        a.paint(s_box((1.82, -0.14, 1.0 + 0.36 * big), (0.5 * big, 0.54 * big, 0.06)), "S")   # knuckle plate
        for dx in (-0.22, 0.0, 0.22):
            Ar.spike((1.82 + dx * big, -0.5 * big, 1.12), (1.82 + dx * big, -0.88 * big, 1.12), 0.14, pal="ice")
    return p


@species
def LunarWolf():
    """Blueprint row LunarWolf + References/D_V1_24_Pets/REF-142, REF-143: towering armoured silver wolf, white chest
    ruff, violet saddle armour and heavy collar with gold trim, glowing gold eyes, snarling jaw with white fangs, a
    giant gold crescent behind the head, twin moon-mist tail plumes."""
    A = SPEC["LunarWolf"][5]
    p = new_pet("LunarWolf", pitch=0.1, gold=(255, 210, 90), D=(150, 156, 200), gum=(110, 34, 76),
                mist=(200, 190, 255), nose=(40, 40, 70), ruff=(246, 248, 255), eye=(30, 20, 50),
                claw=(250, 250, 255))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    BG = sculpt(p, p.glowp("Body", A), studs="")
    for s in p.sides():
        v.cap((0.62, -1.0, 1.8), (0.62, -1.08, 0.4), 0.34, 0.26, "P")                          # foreleg
        v.box((0.62, -1.2, 0.18), (0.3, 0.4, 0.18), "S", rnd=0.1)                              # fore paw
        v.ell((0.66, 1.2, 1.7), (0.42, 0.72, 0.78), "P")                                       # haunch
        v.cap((0.68, 1.4, 1.15), (0.68, 1.46, 0.38), 0.28, 0.24, "P")                          # hind shin
        v.box((0.68, 1.3, 0.18), (0.28, 0.38, 0.18), "S", rnd=0.1)                             # hind paw
        v.paint(s_fn((0, -3, 0.0), (2, 3, 0.86), lambda X, Y, Z: Z < 0.86), "S", only="P")    # violet socks
        v.paint(s_fn((0, -3, 0.86), (2, 3, 1.0), lambda X, Y, Z: (Z > 0.86) & (Z < 1.0)), "gold")  # gold greaves
        for dx in (-0.14, 0.14):
            v.cut(s_box((0.62 + dx, -1.6, 0.2), (0.025, 0.1, 0.3)))                           # toe notches
            v.cut(s_box((0.68 + dx, 0.92, 0.2), (0.025, 0.1, 0.3)))
        for dx in (-0.21, 0.0, 0.21):
            B.spike((0.62 + dx, -1.58, 0.12), (0.62 + dx, -1.84, 0.03), 0.12, pal="claw")      # claws
            B.spike((0.68 + dx, 0.92, 0.12), (0.68 + dx, 0.7, 0.03), 0.11, pal="claw")
    v.cap((0, -0.95, 2.3), (0, 1.3, 2.1), 0.86, 0.72, "P")                                     # torso
    v.ell((0, -1.1, 2.15), (0.8, 0.72, 0.96), "P")                                             # deep chest
    v.paint(s_ell((0, 0.2, 1.4), (0.6, 1.3, 0.4)), "D")                                        # darker belly
    for i, (x, z, L) in enumerate(((0, 2.2, 0.7), (0.3, 2.35, 0.6), (-0.3, 2.35, 0.6), (0.5, 2.6, 0.5),
                                   (-0.5, 2.6, 0.5), (0.16, 1.95, 0.5), (-0.16, 1.95, 0.5))):
        v.cap((x, -1.55, z + 0.3), (x * 1.1, -1.82, z - L), 0.24, 0.06, "ruff")                # chest ruff tufts
    v.box((0, 0.3, 2.86), (0.6, 0.9, 0.08), "S", rnd=0.05, stud=True)                          # violet saddle armour
    v.paint(s_box((0, 0.3, 2.8), (0.74, 1.04, 0.14)), "gold", only="P")                        # gold saddle rim
    v.ell((0, -1.25, 2.9), (0.88, 0.56, 0.3), "S")                                             # heavy collar
    v.paint(s_fn((-2, -3, 2.62), (2, 0, 2.7), lambda X, Y, Z: (Z > 2.62) & (Z < 2.7)), "gold", only="S")
    for x in (-0.5, 0.0, 0.5):
        v.paint(s_ell((x, -1.78, 2.92), 0.1), "gold")                                          # collar studs
    for s in p.sides():
        v.ell((0.86, -1.0, 2.56), (0.28, 0.5, 0.3), "S", stud=True)                            # pauldron
        v.paint(s_ell((0.92, -1.0, 2.44), (0.3, 0.54, 0.1)), "gold", only="S")
    v.stamp(["..GG", ".G..", "G...", "G...", ".G..", "..GG"], 0, 2.46, pal={"G": "A"}, into=BG)  # chest moon
    v.stamp_sides([".G..........", "GGG.....G...", ".G.....GGG..", "........G...", "...G........",
                   "..GGG.....G.", "...G.....GGG", "..........G."], 0.2, 2.2,
                  pal={"G": "A"}, into=BG)                                                       # flank stars
    # head: long wolf skull, brow plates, tall ears, snarling muzzle
    H = p.part("Head", motion="nod", pivot=(0, -1.45, 3.1))
    h = sculpt(p, H)
    h.box((0, -1.95, 3.62), (0.72, 0.6, 0.56), "P", rnd=0.32)                                   # skull
    for s in p.sides():
        h.cap((0.5, -1.85, 3.3), (0.86, -1.55, 2.9), 0.24, 0.06, "ruff")                       # cheek ruff
        h.cap((0.56, -1.75, 3.55), (0.92, -1.45, 3.3), 0.2, 0.05, "ruff")
        h.box((0.42, -1.72, 4.36), (0.28, 0.17, 0.5), "P", taper=(0.15, 0.5), rot=(-8, 12, 0))  # ear
        h.paint(s_box((0.42, -1.86, 4.32), (0.18, 0.06, 0.38), taper=(0.15, 0.5), rot=(-8, 12, 0)), "S")
        h.box((0.34, -2.48, 3.95), (0.3, 0.1, 0.035), "S", rot=(0, -16, 0))                    # thin brow plate
    h.box((0, -2.8, 3.36), (0.32, 0.52, 0.2), "P", rnd=0.1)                                    # upper snout
    h.paint(s_box((0, -2.8, 3.56), (0.22, 0.6, 0.04)), "D")                                    # snout ridge
    h.box((0, -3.28, 3.46), (0.14, 0.06, 0.1), "nose", rnd=0.04)                               # nose
    h.box((0, -2.62, 3.1), (0.26, 0.42, 0.08), "gum")                                          # gum behind the fangs
    face_on(p, "Head", ["GG#G.",
                        "GG#GG",
                        ".G#GG"], 0.36, 3.72, glow=A)
    HG = sculpt(p, p.glowp("Head", A), studs="")
    h.stamp([".G.", "GGG", ".G."], 0, 4.0, pal={"G": "A"}, into=HG)                          # star mark
    Fc = p.face("Head")
    p.teeth(Fc, -0.28, 0.28, 5, -3.12, 3.16, 0.2)                                              # upper fangs
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -2.1, 3.05))
    j = sculpt(p, J)
    j.cap((0, -2.1, 3.06), (0, -2.5, 3.0), 0.22, 0.2, "P")
    j.box((0, -2.7, 2.94), (0.28, 0.42, 0.1), "P", rnd=0.05)
    j.paint(s_box((0, -2.7, 3.04), (0.2, 0.34, 0.03)), "gum")
    p.teeth(p.face("Jaw"), -0.22, 0.22, 4, -3.04, 3.04, 0.16, down=False)                      # lower fangs
    # giant gold crescent behind the head
    Cs = p.part("Crescent", parent="Head", motion="glow_pulse", pivot=(0, -1.3, 4.2))
    sculpt(p, Cs).add(s_cres((0, -1.2, 4.55), 1.35, 1.1, (0, 0.5), 0.13), "gold")
    sculpt(p, p.glowp("Crescent", A), studs="").add(s_cres((0, -1.38, 4.55), 1.24, 1.2, (0, 0.46), 0.05), "A")
    # twin moon-mist tail plumes
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.55, 2.3))
    t = sculpt(p, T_)
    TG = sculpt(p, p.glowp("Tail", (210, 200, 255)), studs="")
    for s in p.sides():
        t.cap((0.12, 1.5, 2.3), (0.3, 2.1, 2.9), 0.26, 0.3, "P")
        t.cap((0.3, 2.1, 2.9), (0.46, 2.5, 3.4), 0.3, 0.2, "mist")
        t.paint(s_ell((0.3, 2.1, 2.9), (0.36, 0.12, 0.36)), "gold")                            # gold plume ring
        tip = s_cap((0.46, 2.5, 3.4), (0.56, 2.7, 3.78), 0.2, 0.06)
        t.cut(tip)
        TG.add(tip, "A")
    return p
