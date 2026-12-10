"""Section 1, Breeze Valley: WindBunny, CloudPuppy, GoldenRobin (Day 6 voxel sculpts). SkyChick is in s1.py."""
import math

from petkit import *

CUTE_EYE = [".###.",
            "#WW##",
            "#WW##",
            "#####",
            "###w#",
            ".###."]


@species
def WindBunny():
    """References/D_V1_24_Pets/REF-106, REF-107: sitting mint bunny, big head with white muzzle, tall ears with coral
    inner plates, white belly and paws, cottonball tail, wind-swirl rune on the chest, studded back plate."""
    p = new_pet("WindBunny", pitch=0.11, P2=(150, 226, 190), rune=(70, 190, 210), cheek=(255, 150, 170), eye=(44, 36, 60),
                nose=(255, 130, 165))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    v.ell((0, 0.12, 0.92), (0.86, 0.8, 0.86), "P")                                           # pear body
    for s in p.sides():
        v.ell((0.6, 0.3, 0.56), (0.4, 0.62, 0.5), "P")                                       # haunch
        v.cap((0.3, -0.5, 1.12), (0.32, -0.66, 0.2), 0.17, 0.15, "P")                        # front leg
        v.ell((0.32, -0.72, 0.16), (0.18, 0.2, 0.15), "S")                                    # white paw
        v.cut(s_box((0.32, -0.92, 0.14), (0.025, 0.08, 0.1)))                                # toe notch
    v.paint(s_ell((0, -0.72, 1.0), (0.5, 0.36, 0.62)), "S")                                  # white belly
    v.box((0, 0.9, 1.04), (0.5, 0.16, 0.52), "P2", rnd=0.08, stud=True)                         # studded back plate
    v.stamp(["rrrr...",
             "....r..",
             ".rrrr..",
             ".....r.",
             "rrr....",
             "...r..."], 0, 1.06, pal={"r": "rune"})                                         # three wind-gust strokes
    F = p.part("Feet", motion="hop", pivot=(0, -0.1, 0.3))
    f = sculpt(p, F)
    for s in p.sides():
        f.box((0.56, -0.28, 0.13), (0.22, 0.5, 0.13), "P", rnd=0.11)                         # long hind foot
        f.paint(s_box((0.56, -0.7, 0.13), (0.3, 0.12, 0.3)), "S")                            # white toe cap
        for dx in (-0.08, 0.08):
            f.cut(s_box((0.56 + dx, -0.8, 0.2), (0.022, 0.08, 0.1)))                         # toe notches
    H = p.part("Head", motion="nod", pivot=(0, -0.1, 1.72))
    h = sculpt(p, H)
    h.ell((0, -0.12, 2.34), (0.98, 0.84, 0.8), "P")                                          # big round head
    for s in p.sides():
        h.ell((0.62, -0.36, 2.02), (0.36, 0.4, 0.34), "P")                                   # fluffy cheek
    h.ell((0, -0.74, 2.02), (0.44, 0.24, 0.32), "S")                                         # white muzzle
    h.paint(s_box((0, -1.0, 2.46), (0.06, 0.4, 0.3)), "S")                                   # blaze up the brow
    h.box((0, -0.98, 2.2), (0.12, 0.06, 0.07), "nose", rnd=0.03)                             # coral nose
    h.stamp(["m.m", ".m."], 0, 2.02, pal={"m": "mouth"})                                     # little mouth
    face_on(p, "Head", CUTE_EYE, 0.5, 2.46, pal={"w": "shine"})
    for mir, cx in ((False, -0.74), (True, 0.74)):
        h.stamp(["ccc", "ccc"], cx, 2.1, pal={"c": "cheek"}, mirror=mir)                    # blush
    h.ell((0, -0.3, 3.04), (0.26, 0.24, 0.16), "S")                                          # forehead tuft
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.34, 0.0, 2.9))
        e = sculpt(p, E)
        e.cap((0.3, 0.0, 2.84), (0.56, 0.18, 3.8), 0.26, 0.32, "P", flat=(1, 0.5, 1))         # tall broad ear
        e.cap((0.56, 0.18, 3.8), (0.76, 0.34, 4.34), 0.32, 0.16, "P", flat=(1, 0.5, 1))       # rounded tip
        e.paint(s_cap((0.38, -0.14, 3.04), (0.66, 0.14, 4.1), 0.17, 0.12), "A")              # coral inner plate
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.8, 0.6))
    t = sculpt(p, T_)
    t.ell((0, 1.0, 0.62), (0.34, 0.3, 0.32), "S")                                            # cottonball tail
    t.ell((0.12, 1.12, 0.78), (0.2, 0.2, 0.2), "S")
    t.ell((-0.14, 1.1, 0.5), (0.2, 0.2, 0.18), "S")
    return p


@species
def CloudPuppy():
    """References/D_V1_24_Pets/REF-108, REF-109: white puppy with a big rounded-cube head, floppy sky-blue ears, a
    puffy cloud ruff (white over teal), cocoa paws, dark nose and open smile, curled cloud tail, studded saddle."""
    p = new_pet("CloudPuppy", pitch=0.09, ear=(150, 200, 250), S2=(120, 210, 225), tongue=(255, 120, 140),
                nose=(56, 44, 40), gold=(255, 206, 70), cheek=(255, 160, 180), eye=(40, 34, 56))
    L = p.part("Legs", motion="trot", pivot=(0, 0.02, 0.66))
    lg = sculpt(p, L)
    for s in p.sides():
        for y in (-0.62, 0.78):
            lg.cap((0.44, y, 1.0), (0.44, y - 0.02, 0.24), 0.24, 0.2, "P")                   # leg
            lg.box((0.44, y - 0.06, 0.13), (0.24, 0.3, 0.13), "A", rnd=0.1)                    # cocoa paw
            for dx in (-0.08, 0.08):
                lg.cut(s_box((0.44 + dx, y - 0.36, 0.2), (0.02, 0.06, 0.1)))                   # toe notches
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.cap((0, -0.62, 1.24), (0, 0.84, 1.2), 0.66, 0.6, "P")                                  # barrel body
    v.box((0, 0.16, 1.86), (0.52, 0.6, 0.07), "S", rnd=0.04, stud=True)                       # studded saddle patch
    v.paint(s_box((0, 0.16, 1.7), (0.6, 0.68, 0.12)), "gold")                                # gold saddle rim
    for i in range(9):                                                                       # cloud ruff of puffs
        a = math.radians(-90 + 360.0 * i / 9)
        x, z = 0.8 * math.cos(a), 1.6 + 0.6 * math.sin(a)
        v.ell((x, -0.96, z), (0.36, 0.32, 0.32), "P")
    v.ell((0, -1.14, 1.06), (0.38, 0.3, 0.28), "P")
    v.paint(s_box((0, -0.96, 1.06), (1.4, 0.6, 0.24)), "S2", only="P")                      # teal lower edge
    v.paint(s_box((0, -0.96, 1.46), (1.4, 0.6, 0.16)), "S", only="P")                       # sky-blue middle band
    BG = p.glowp("Body", (120, 200, 255))
    BG.blk((0.2, 0.08, 0.2), (0, -1.5, 1.12), rot=(0, 45, 0), pal="A")                       # collar tag gem
    H = p.part("Head", motion="nod", pivot=(0, -0.9, 1.8))
    h = sculpt(p, H)
    h.box((0, -1.2, 2.42), (0.84, 0.72, 0.74), "P", rnd=0.36)                                 # big rounded-cube head
    h.ell((0, -1.86, 2.02), (0.4, 0.24, 0.26), "P")                                          # muzzle
    h.box((0, -2.06, 2.16), (0.13, 0.08, 0.08), "nose", rnd=0.04)                            # dark nose cube
    h.stamp(["mmmmm",
             "mtttm",
             ".ttt."], 0, 1.9, pal={"m": "mouth", "t": "tongue"})                           # open smile
    face_on(p, "Head", CUTE_EYE, 0.42, 2.5, pal={"w": "shine"})
    for mir, cx in ((False, -0.66), (True, 0.66)):
        h.stamp(["ccc", "ccc"], cx, 2.08, pal={"c": "cheek"}, mirror=mir)                    # blush
    h.paint(s_ell((0, -1.2, 3.2), (0.4, 0.5, 0.16)), "S")                                    # sky-blue crown tuft
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="flop", pivot=(0.72, -1.1, 2.96))
        e = sculpt(p, E)
        e.cap((0.72, -1.1, 3.0), (0.98, -1.12, 2.1), 0.26, 0.32, "ear", flat=(0.55, 1, 1))  # floppy ear
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.95, 1.5))
    t = sculpt(p, T_)
    t.cap((0, 0.9, 1.5), (0, 1.3, 2.1), 0.24, 0.26, "P")                                     # curled cloud tail
    t.cap((0, 1.3, 2.1), (0, 1.04, 2.46), 0.26, 0.22, "P")
    t.ell((0, 0.9, 2.38), (0.22, 0.22, 0.2), "S")
    return p


@species
def GoldenRobin():
    """References/D_V1_24_Pets/REF-110, REF-111 + blueprint: fierce chest-forward songbird, glowing ember crest and
    eyes under an arched brow, gold studded gorget, two-row layered wings with ember tips, spread tail fan."""
    A = SPEC["GoldenRobin"][5]
    p = new_pet("GoldenRobin", pitch=0.085, beak=(120, 70, 40), gold=(255, 200, 50), cream=(255, 240, 196), talon=(110, 72, 46),
                D=(226, 120, 26), eye=(60, 24, 20))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B, studs="ts")
    v.ell((0, 0.1, 1.45), (0.84, 0.84, 0.96), "P")                                          # round body
    v.ell((0, -0.24, 1.34), (0.7, 0.66, 0.82), "P")                                         # chest pushed forward
    v.paint(s_ell((0, -0.7, 1.24), (0.56, 0.4, 0.64)), "cream")                              # pale chest
    v.box((0, -0.72, 1.86), (0.5, 0.14, 0.14), "gold", rnd=0.05, stud=True)                   # studded gold gorget
    v.box((0, -0.64, 1.68), (0.3, 0.12, 0.08), "gold", rnd=0.03)                             # second gorget step
    p.glowp("Body", A).blk((0.22, 0.08, 0.22), (0, -0.88, 1.86), rot=(0, 45, 0), pal="A")     # ember gem
    v.paint(s_ell((0, 0.6, 1.9), (0.6, 0.5, 0.5)), "D")                                     # darker back
    for s in p.sides():
        v.cap((0.3, 0.02, 0.7), (0.3, -0.02, 0.16), 0.09, 0.08, "talon")                    # leg
        B.spike((0.3, -0.04, 0.08), (0.3, -0.36, 0.03), 0.1, 0.08, pal="talon")              # talons
        B.spike((0.36, -0.02, 0.08), (0.52, -0.28, 0.03), 0.09, 0.07, pal="talon")
        B.spike((0.24, -0.02, 0.08), (0.1, -0.28, 0.03), 0.09, 0.07, pal="talon")
        B.spike((0.3, 0.04, 0.08), (0.3, 0.26, 0.03), 0.08, 0.06, pal="talon")
    H = p.part("Head", motion="nod", pivot=(0, -0.36, 2.2))
    h = sculpt(p, H)
    h.ell((0, -0.44, 2.76), (0.68, 0.64, 0.62), "P")                                        # head
    h.paint(s_ell((0, -0.9, 2.5), (0.42, 0.3, 0.24)), "cream")                              # pale throat
    h.cap((0, -0.98, 2.66), (0, -1.5, 2.56), 0.17, 0.03, "beak")                             # sharp beak
    h.cap((0, -0.98, 2.52), (0, -1.28, 2.5), 0.1, 0.03, "talon")                             # lower beak
    for s in p.sides():
        h.box((0.3, -1.0, 3.02), (0.26, 0.1, 0.07), "D", rot=(0, -24, 0))                    # fierce brow
    face_on(p, "Head", ["#####",
                        "#GGG#",
                        "#G#G#",
                        ".GGG."], 0.3, 2.8, glow=A)
    HG = sculpt(p, p.glowp("Head", A), studs="")
    for dx, ln, ry in ((0.0, 1.0, 0.0), (0.2, 0.8, 0.14), (-0.2, 0.8, 0.14)):              # ember crest
        a, b = (dx * 0.5, -0.5, 3.3), (dx, 0.1 + ry, 3.3 + ln)
        h.cap(a, b, 0.17, 0.08, "D")
        HG.cap((a[0] + (b[0] - a[0]) * 0.5, a[1] + (b[1] - a[1]) * 0.5, a[2] + (b[2] - a[2]) * 0.5),
               (b[0] + dx * 0.1, b[1] + 0.06, b[2] + 0.12), 0.13, 0.05, "A")
    for s in p.sides():
        W = p.part("WingL" if s > 0 else "WingR", motion="flap", pivot=(0.72, 0.12, 1.98))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp("WingL" if s > 0 else "WingR", A), studs="")
        w.ell((1.12, 0.28, 1.78), (0.52, 0.17, 0.5), "P", rot=(0, -18, 0))                 # wing plate
        w.cap((0.66, 0.14, 2.0), (1.66, 0.34, 2.3), 0.2, 0.15, "P", flat=(1, 0.6, 1))      # leading arm
        w.paint(s_fn((0, -1, 1.5), (3, 2, 2.1), lambda X, Y, Z: (Z < 2.06 - 0.12 * X) & (Z > 1.62 - 0.1 * X)),
                "S")                                                                         # sunlit covert band
        for i in range(4):                                                                   # stepped primaries
            r = (0.84 + 0.26 * i, 0.3, 1.62 + 0.04 * i)
            e = (0.9 + 0.36 * i, 0.42, 0.78 + 0.1 * i)
            w.cap(r, e, 0.19, 0.12, "D" if i % 2 == 0 else "P", flat=(1, 0.5, 1))
            WG.cap((r[0] + (e[0] - r[0]) * 0.8, r[1] + (e[1] - r[1]) * 0.8, r[2] + (e[2] - r[2]) * 0.8),
                   (e[0] + 0.02, e[1] + 0.02, e[2] - 0.12), 0.13, 0.06, "A", flat=(1, 0.5, 1))
    T_ = p.part("Tail", motion="fan", pivot=(0, 0.8, 1.0))
    t_ = sculpt(p, T_)
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    for a in (-60, -40, -20, 0, 20, 40, 60):                                                # spread tail fan
        L = 1.5 - abs(a) / 160.0
        r = math.radians(a)
        b0 = (0.0, 0.76, 1.0)
        e = (L * math.sin(r), 0.76 + L * 0.72 * math.cos(r), 1.0 + L * 0.72 * math.cos(r))
        t_.cap(b0, e, 0.13, 0.13, "P" if a % 40 == 0 else "D", flat=(1, 0.55, 0.55))
        TG.cap((b0[0] + e[0] * 0.8, b0[1] + (e[1] - b0[1]) * 0.8, b0[2] + (e[2] - b0[2]) * 0.8),
               (e[0] * 1.06, b0[1] + (e[1] - b0[1]) * 1.06, b0[2] + (e[2] - b0[2]) * 1.06), 0.12, 0.05, "A",
               flat=(1, 0.55, 0.55))
    return p
