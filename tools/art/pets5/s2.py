"""Section 2, Cloud Kingdom: CloudSlime, PrismFox, SkyUnicorn, RainbowPegasus (Day 6 voxel sculpts)."""
import math

from petkit import *

RAINBOW = [(255, 120, 150), (255, 176, 90), (255, 228, 100), (130, 230, 150), (110, 196, 255), (186, 146, 255)]
EYE = [".###.",
       "#WW##",
       "#WW##",
       "#####",
       "###w#",
       ".###."]
EYE4 = [".##.",
        "#WW#",
        "#WW#",
        "####",
        "##w#",
        ".##."]
PONY_EYE = [".###.",
            "#WW##",
            "#WW##",
            "#####",
            "###w#",
            ".###."]


def spiral_horn(p, part, at, rot, L, r0, pal, n=5):
    """helper (own copy of stud_pets.spiral_horn): faceted spiral horn of square frustums, each turned 30 degrees"""
    with p.at(at, rot):
        h = L / n
        for i in range(n):
            ra = r0 * (1 - 0.8 * i / n)
            rb = r0 * (1 - 0.8 * (i + 1) / n) if i < n - 1 else 0.0
            part.cyl(ra, h, (0, 0, h * (i + 0.5)), (0, 0, 30 * i), pal=pal, sides=4, r2=rb, bottom=(i == 0))


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


@species
def CloudSlime():
    """References/D_V1_24_Pets/REF-112, REF-113: rounded jelly cube (pink top, lavender, baby-blue bottom) on a lumpy
    cloud base, face on the front (no eyes in the hair), star sparkle eyes, smile, star hairpin, two orbiting puffs."""
    p = new_pet("CloudSlime", pitch=0.09, L=(214, 180, 255), S2=(190, 226, 255), star=(255, 214, 70),
                cheek=(255, 120, 170), eye=(56, 30, 80), bow=(255, 110, 160))
    B = p.part("Body", motion="squish")
    v = sculpt(p, B)
    v.ell((0, 0, 0.36), (1.3, 1.16, 0.36), "S")                                             # cloud base
    for i in range(10):
        a = math.radians(18 + 36 * i)
        v.ell((1.16 * math.cos(a), 1.02 * math.sin(a), 0.36), (0.38, 0.38, 0.34), "S")       # cloud lumps
    v.paint(s_fn((-2, -2, 0.42), (2, 2, 1), lambda X, Y, Z: Z > 0.46), "S2")                 # lit upper cloud
    v.box((0, 0, 1.52), (0.96, 0.86, 0.82), "P", rnd=0.34)                                   # jelly cube
    v.paint(s_fn((-1, -1, 0.6), (1, 1, 1.2), lambda X, Y, Z: Z < 1.18), "S2", only="P")     # baby-blue bottom
    v.paint(s_fn((-1, -1, 1.1), (1, 1, 1.6), lambda X, Y, Z: (Z >= 1.18) & (Z < 1.5)), "L", only="P")   # lavender
    v.box((0, 0, 2.33), (0.62, 0.52, 0.06), "P", stud=True)                                  # studded jelly top
    v.stamp(["AAA..",
             "A....",
             "A....",
             "....."], -0.62, 2.04, pal={"A": "A"})                                         # glossy shine
    face_on(p, "Body", [".####.",
                        "##W###",
                        "#WWW##",
                        "##W###",
                        "####w#",
                        ".####."], 0.42, 1.62, pal={"w": "shine"})
    v.stamp(["m......m",
             ".mmmmmm."], 0, 1.2, pal={"m": "mouth"})                                       # wide smile
    for mir, cx in ((False, -0.72), (True, 0.72)):
        v.stamp(["ccc", "ccc"], cx, 1.34, pal={"c": "cheek"}, mirror=mir)                    # blush
    C = p.part("Crown", motion="bob", pivot=(0.35, 0.0, 2.4))
    C.prism(star_pts(5, 0.38, 0.17), 0.16, (0.4, 0.0, 2.84), rot=(0, 14, 0), pal="star", axis="y", bev=0.03)
    C.blk((0.12, 0.12, 0.34), (0.38, 0.0, 2.48), pal="star")                                 # hairpin stem
    C.prism([(0, 0), (0.24, 0.12), (0.24, -0.12)], 0.1, (0.5, -0.1, 2.5), pal="bow", axis="y")    # little bow
    C.prism([(0, 0), (-0.24, -0.12), (-0.24, 0.12)], 0.1, (0.26, -0.1, 2.5), pal="bow", axis="y")
    for s in p.sides():
        Pf = p.part("PuffL" if s > 0 else "PuffR", motion="orbit", pivot=(1.75, 0.0, 1.75))
        f = sculpt(p, Pf)
        f.ell((1.75, 0.0, 1.72), (0.32, 0.3, 0.26), "A")                                      # cloud puff
        f.ell((1.98, 0.08, 1.88), (0.22, 0.22, 0.2), "A")
        f.ell((1.52, -0.04, 1.9), (0.2, 0.2, 0.2), "A")
        f.ell((1.74, 0.0, 2.0), (0.2, 0.2, 0.18), "A")
        f.paint(s_fn((1, -1, 1.3), (2.5, 1, 1.62), lambda X, Y, Z: Z < 1.6), "S2")           # blue underside
        f.cap((1.75, 0.0, 1.4), (1.75, 0.0, 1.22), 0.06, 0.05, "S")                          # raindrop
    return p


@species
def PrismFox():
    """References/D_V1_24_Pets/REF-114, REF-115 + blueprint: alert seated coral fox, diamond snout, tall wedge ears
    with glowing cyan crystal tips, cyan cheek ruffs and socks, cream chest, huge bushy tail with a crystal tip."""
    A = SPEC["PrismFox"][4]
    p = new_pet("PrismFox", pitch=0.1, D=(214, 86, 70), nose=(60, 40, 44), inner=(255, 205, 190),
                cheek=(255, 150, 160), eye=(40, 34, 60))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    for s in p.sides():
        v.ell((0.5, 0.3, 0.46), (0.38, 0.56, 0.44), "P")                                     # haunch
        v.box((0.56, -0.18, 0.1), (0.2, 0.36, 0.1), "S", rnd=0.08)                           # cyan hind foot
        v.cap((0.28, -0.44, 1.2), (0.3, -0.6, 0.16), 0.16, 0.14, "P")                        # front leg
        v.paint(s_box((0.3, -0.56, 0.24), (0.22, 0.24, 0.24)), "S")                         # cyan sock
        for dx in (-0.06, 0.06):
            v.cut(s_box((0.3 + dx, -0.76, 0.14), (0.02, 0.06, 0.1)))                         # toe notches
            v.cut(s_box((0.56 + dx, -0.55, 0.14), (0.02, 0.06, 0.1)))
    v.cap((0, 0.22, 0.62), (0, -0.16, 1.5), 0.62, 0.44, "P")                                 # upright torso
    v.paint(s_ell((0, -0.5, 1.2), (0.36, 0.3, 0.52)), "A")                                   # cream chest
    v.box((0, 0.66, 0.84), (0.44, 0.12, 0.34), "D", rnd=0.05, stud=True)                       # back armour strip
    BG = sculpt(p, p.glowp("Body", A), studs="")
    for z, y in ((1.3, 0.36), (1.56, 0.24)):                                                 # crystal back shards
        BG.cap((0, y, z), (0, y + 0.3, z + 0.24), 0.1, 0.03, "S")
    H = p.part("Head", motion="nod", pivot=(0, -0.2, 1.85))
    h = sculpt(p, H)
    h.ell((0, -0.3, 2.34), (0.8, 0.64, 0.58), "P")                                          # head
    for s in p.sides():
        h.ell((0.52, -0.5, 2.06), (0.32, 0.3, 0.24), "S")                                    # cyan cheek ruff
        h.cap((0.6, -0.5, 2.0), (0.9, -0.46, 1.86), 0.16, 0.04, "S")                         # ruff point
    h.cap((0, -0.7, 2.16), (0, -1.26, 2.1), 0.3, 0.08, "A")                                  # cream diamond snout
    h.paint(s_fn((-1, -1.4, 2.16), (1, -0.6, 2.6), lambda X, Y, Z: Z > 2.18), "P")           # coral snout top
    h.box((0, -1.28, 2.14), (0.08, 0.06, 0.06), "nose")                                      # nose
    face_on(p, "Head", EYE4, 0.34, 2.46, pal={"w": "shine"})
    for mir, cx in ((False, -0.6), (True, 0.6)):
        h.stamp(["cc"], cx, 2.18, pal={"c": "cheek"}, mirror=mir)                            # blush
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        E = p.part(nm, parent="Head", motion="twitch", pivot=(0.36, -0.25, 2.72))
        e = sculpt(p, E)
        e.cap((0.36, -0.25, 2.66), (0.48, -0.2, 3.36), 0.36, 0.1, "P", flat=(1, 0.42, 1))     # wedge ear
        e.paint(s_cap((0.38, -0.38, 2.76), (0.46, -0.3, 3.2), 0.2, 0.06), "inner")          # inner ear
        EG = sculpt(p, p.glowp(nm, A), studs="")
        EG.cap((0.45, -0.2, 3.24), (0.5, -0.19, 3.66), 0.13, 0.03, "S", flat=(1, 0.6, 1))  # crystal tip
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.78, 0.5))
    t = sculpt(p, T_)
    t.cap((0, 0.74, 0.46), (0, 1.28, 0.84), 0.28, 0.42, "P")                                 # bushy tail, three segments
    t.cap((0, 1.28, 0.84), (0, 1.44, 1.66), 0.42, 0.44, "P")
    t.ell((0, 1.4, 1.92), (0.4, 0.4, 0.34), "A")
    t.paint(s_fn((-1, 0.9, 1.0), (1, 2, 1.2), lambda X, Y, Z: (Z > 1.04) & (Z < 1.16)), "D")  # tail ring bands
    t.paint(s_fn((-1, 0.9, 0.5), (1, 2, 0.8), lambda X, Y, Z: (Y > 1.0) & (Y < 1.1)), "D")
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    TG.cap((0, 1.4, 2.1), (0, 1.42, 2.86), 0.26, 0.04, "S")                                  # prism crystal tip
    return p


@species
def SkyUnicorn():
    """References/D_V1_24_Pets/REF-116, REF-117 + blueprint: chubby white pony, big head, faceted gold spiral horn,
    pastel rose / sky / lavender stepped mane and tail, gold hoof caps, studded rose saddle blanket."""
    p = new_pet("SkyUnicorn", pitch=0.105, sky=(170, 214, 255), lav=(206, 180, 255), nostril=(170, 130, 150),
                gold=(255, 206, 60), cheek=(255, 150, 190), eye=(86, 46, 134), inner=(255, 190, 220), muzzle=(255, 186, 214))
    L = p.part("Legs", motion="trot", pivot=(0, 0.1, 1.2))
    lg = sculpt(p, L)
    for s in p.sides():
        for y in (-0.6, 0.78):
            lg.cap((0.4, y, 1.5), (0.4, y, 0.3), 0.22, 0.18, "P")                              # leg
            lg.box((0.4, y - 0.02, 0.13), (0.22, 0.24, 0.13), "gold", rnd=0.08)               # gold hoof cap
            lg.paint(s_box((0.4, y, 0.32), (0.26, 0.26, 0.06)), "sky")                       # fetlock band
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    v.cap((0, -0.62, 1.78), (0, 0.82, 1.74), 0.64, 0.58, "P")                                # barrel body
    v.box((0, 0.1, 2.4), (0.5, 0.44, 0.06), "S", rnd=0.03, stud=True)                         # studded saddle blanket
    for s in p.sides():
        v.box((0.6, 0.1, 2.02), (0.06, 0.44, 0.32), "S", rnd=0.02, stud=True)                 # blanket flap
        v.paint(s_box((0.64, 0.1, 1.72), (0.1, 0.46, 0.04)), "gold")                         # gold trim
    v.stamp_sides(["..g..",
                   "ggggg",
                   ".ggg.",
                   ".g.g."], 0.62, 1.48, pal={"g": "gold"})                                 # flank star mark
    H = p.part("Head", motion="nod", pivot=(0, -0.8, 2.1))
    h = sculpt(p, H)
    h.cap((0, -0.7, 2.1), (0, -1.0, 2.9), 0.4, 0.34, "P")                                    # neck
    h.box((0, -1.16, 3.26), (0.7, 0.62, 0.58), "P", rnd=0.26)                              # big head, flat face
    h.ell((0, -1.7, 2.96), (0.42, 0.36, 0.34), "P")                                         # stepped snout
    h.paint(s_fn((-1, -2.2, 2.5), (1, -1.76, 3.2), lambda X, Y, Z: (Y < -1.77) & (Z < 3.18)), "muzzle")   # pink muzzle
    for s in p.sides():
        h.box((0.15, -2.05, 3.02), (0.05, 0.04, 0.05), "nostril")                           # nostril cube
    h.stamp(["m..m", ".mm."], 0, 2.78, pal={"m": "mouth"})                                  # short smile
    face_on(p, "Head", PONY_EYE, 0.37, 3.39, pal={"w": "shine"})
    for mir, cx in ((False, -0.58), (True, 0.58)):
        h.stamp(["cc"], cx, 3.06, pal={"c": "cheek"}, mirror=mir)                            # blush
    for s in p.sides():
        h.cap((0.32, -0.98, 3.66), (0.38, -0.94, 4.08), 0.14, 0.04, "P", flat=(1, 0.6, 1))  # ear
        h.paint(s_cap((0.32, -1.06, 3.7), (0.37, -1.02, 3.98), 0.07, 0.03), "inner")
    spiral_horn(p, H, (0, -1.4, 3.66), (24, 0, 0), 1.0, 0.18, pal="gold")                    # faceted gold horn
    M = p.part("Mane", parent="Head", motion="sway", pivot=(0, -0.9, 3.5))
    m = sculpt(p, M)
    path = [(-1.24, 3.84), (-0.96, 3.66), (-0.74, 3.28), (-0.58, 2.86), (-0.46, 2.46), (-0.4, 2.12)]
    for x, pal, dy in ((0.0, "S", 0.06), (0.18, "lav", 0.0), (0.32, "sky", -0.08)):        # three pastel strands
        for s in p.sides():
            for i in range(len(path) - 1):
                (y0, z0), (y1, z1) = path[i], path[i + 1]
                m.cap((x, y0 + dy, z0), (x, y1 + dy, z1), 0.17, 0.15, pal)
    for s in p.sides():
        m.cap((0.44, -0.98, 3.56), (0.62, -0.9, 2.9), 0.15, 0.1, "S")                        # side lock over the cheek
    m.cap((0, -1.3, 3.8), (0, -1.66, 3.62), 0.16, 0.08, "S")                                 # forelock
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.24, 2.0))
    t = sculpt(p, T_)
    tp = [(1.18, 2.06), (1.5, 1.9), (1.7, 1.5), (1.72, 1.0), (1.6, 0.66)]
    for x, pal in ((0.0, "S"), (0.16, "sky"), (-0.16, "lav")):
        for i in range(len(tp) - 1):
            (y0, z0), (y1, z1) = tp[i], tp[i + 1]
            t.cap((x, y0, z0), (x, y1, z1), 0.18 - 0.02 * i, 0.16 - 0.02 * i, pal)
    return p


@species
def RainbowPegasus():
    """References/D_V1_24_Pets/REF-118, REF-119 + blueprint: commanding airborne white pegasus, huge two-row rainbow
    feather wings raised high, gold breastplate with a star medallion, armoured crown and spiral horn, rainbow crest
    and tail, gold hoof boots, legs tucked in flight."""
    A = SPEC["RainbowPegasus"][5]
    pal = {"r%d" % i: c for i, c in enumerate(RAINBOW)}
    p = new_pet("RainbowPegasus", pitch=0.09, gold=(255, 200, 50), D=(214, 150, 30), nostril=(170, 130, 150),
                cheek=(255, 150, 190), eye=(86, 46, 134), muzzle=(255, 186, 214), **pal)
    L = p.part("Legs", motion="tuck", pivot=(0, 0.1, 1.6))
    lg = sculpt(p, L)
    for s in p.sides():
        lg.cap((0.38, -0.7, 1.72), (0.4, -1.02, 1.08), 0.22, 0.18, "P")                      # front leg tucked
        lg.cap((0.4, -1.02, 1.08), (0.4, -0.7, 0.66), 0.18, 0.16, "P")
        lg.ell((0.4, -0.64, 0.56), (0.19, 0.22, 0.17), "gold")                               # gold hoof boot
        lg.cap((0.4, 0.86, 1.6), (0.42, 1.24, 0.42), 0.24, 0.18, "P")                        # hind leg trailing
        lg.box((0.42, 1.28, 0.16), (0.21, 0.24, 0.16), "gold", rnd=0.08)                     # gold hoof boot
        L.prism([(0, 0), (0.3, 0.1), (0.42, 0.32), (0.1, 0.14)], 0.05, (0.66, 1.3, 0.3), pal="gold", axis="x")
    B = p.part("Body", motion="hover")
    v = sculpt(p, B, studs="ts")
    v.cap((0, -0.72, 2.0), (0, 0.9, 1.82), 0.72, 0.62, "P")                                  # body, chest raised
    v.paint(s_ell((0, -1.36, 1.96), (0.62, 0.36, 0.56)), "gold")                             # gold breastplate
    v.paint(s_ell((0, -1.46, 1.96), (0.5, 0.3, 0.44)), "D")                                  # recessed centre
    v.ell((0, -1.3, 1.96), (0.36, 0.16, 0.32), "gold")                                       # raised boss
    v.box((0, 0.12, 2.5), (0.5, 0.48, 0.06), "gold", rnd=0.03, stud=True)                     # studded saddle armour
    v.paint(s_box((0, 0.12, 2.4), (0.62, 0.6, 0.12)), "S", only="P")                         # sky-blue trim
    B.prism(star_pts(5, 0.24, 0.1), 0.08, (0, -1.5, 1.98), pal="gold", axis="y")             # star medallion
    p.glowp("Body", A).blk((0.14, 0.08, 0.14), (0, -1.56, 1.98), rot=(0, 45, 0), pal="A")
    H = p.part("Head", motion="nod", pivot=(0, -1.0, 2.4))
    h = sculpt(p, H)
    h.cap((0, -0.84, 2.3), (0, -1.24, 3.2), 0.42, 0.36, "P")                                 # neck
    h.box((0, -1.42, 3.58), (0.68, 0.62, 0.56), "P", rnd=0.26)                              # head, flat face
    h.ell((0, -1.96, 3.28), (0.42, 0.36, 0.34), "P")                                        # snout
    h.paint(s_fn((-1, -2.4, 2.8), (1, -1.97, 3.5), lambda X, Y, Z: (Y < -1.98) & (Z < 3.5)), "muzzle")  # pink muzzle
    for s in p.sides():
        h.box((0.15, -2.3, 3.36), (0.05, 0.04, 0.05), "nostril")                            # nostril cube
    h.stamp(["m..m", ".mm."], 0, 3.1, pal={"m": "mouth"})                                   # short smile
    face_on(p, "Head", PONY_EYE, 0.35, 3.7, pal={"w": "shine"})
    for mir, cx in ((False, -0.56), (True, 0.56)):
        h.stamp(["cc"], cx, 3.38, pal={"c": "cheek"}, mirror=mir)
    h.box((0, -1.42, 4.04), (0.5, 0.5, 0.08), "gold", rnd=0.06)                               # crown band
    for s in p.sides():
        h.cap((0.34, -1.2, 3.96), (0.4, -1.16, 4.42), 0.15, 0.04, "P", flat=(1, 0.6, 1))    # ear
        H.spike((0.34, -1.86, 4.06), (0.42, -1.9, 4.46), 0.14, pal="gold")                   # crown points
    H.spike((0, -1.92, 4.08), (0, -1.96, 4.4), 0.12, pal="gold")
    p.glowp("Head", A).blk((0.16, 0.08, 0.16), (0, -1.96, 4.04), rot=(0, 45, 0), pal="A")    # crown gem
    spiral_horn(p, H, (0, -1.7, 4.06), (26, 0, 0), 1.0, 0.17, pal="gold")
    crest = [(-1.36, 4.12), (-1.06, 3.92), (-0.86, 3.5), (-0.7, 3.06), (-0.58, 2.64), (-0.5, 2.3)]
    for i, (y, z) in enumerate(crest):                                                       # rainbow crest mane
        h.ell((0, y + 0.1, z), (0.24, 0.26, 0.26), "r%d" % i)
    h.cap((0, -1.5, 4.0), (0, -1.86, 3.86), 0.16, 0.08, "r0")                                # forelock
    O = (0.5, 0.0, 2.4)
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=O)
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        w.ell(O, (0.28, 0.24, 0.3), "P")                                                     # shoulder
        for i in range(6):                                                                   # rainbow primaries
            a = math.radians(60 - 12 * i)
            d = (math.cos(a), 0.42, math.sin(a))
            Lf = 2.7 - 0.14 * i
            w.cap(lerp(O, (O[0] + d[0], O[1] + d[1], O[2] + d[2]), 0.3),
                  (O[0] + d[0] * Lf, O[1] + d[1] * Lf + 0.1, O[2] + d[2] * Lf), 0.2, 0.15, "r%d" % i,
                  flat=(1, 0.45, 1))
        for i in range(6):                                                                   # white / sky coverts in front
            a = math.radians(58 - 12 * i)
            d = (math.cos(a), 0.42, math.sin(a))
            Lf = 1.45 - 0.06 * i
            w.cap((O[0] + d[0] * 0.2, O[1] - 0.1, O[2] + d[2] * 0.2),
                  (O[0] + d[0] * Lf, O[1] + d[1] * Lf - 0.1, O[2] + d[2] * Lf), 0.21, 0.17,
                  "P" if i % 2 == 0 else "S", flat=(1, 0.45, 1))
        a = math.radians(60)
        d, n = (math.cos(a), 0.42, math.sin(a)), (-math.sin(a), 0, math.cos(a))
        WG.cap((O[0] + d[0] * 0.7 + n[0] * 0.18, O[1] + d[1] * 0.7 - 0.02, O[2] + d[2] * 0.7 + n[2] * 0.18),
               (O[0] + d[0] * 2.3 + n[0] * 0.14, O[1] + d[1] * 2.3 - 0.02, O[2] + d[2] * 2.3 + n[2] * 0.14),
               0.07, 0.05, "A", flat=(1, 0.6, 1))                                           # glowing leading edge
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.3, 2.0))
    t = sculpt(p, T_)
    tp = [(1.26, 2.1), (1.62, 1.96), (1.96, 1.6), (2.12, 1.14), (2.14, 0.72), (2.04, 0.4)]
    for i in range(len(tp) - 1):
        (y0, z0), (y1, z1) = tp[i], tp[i + 1]
        t.cap((0, y0, z0), (0, y1, z1), 0.26 - 0.02 * i, 0.24 - 0.02 * i, "r%d" % i)
    for s in p.sides():
        for i in range(len(tp) - 2):
            (y0, z0), (y1, z1) = tp[i], tp[i + 1]
            t.cap((0.16, y0 + 0.04, z0 - 0.06), (0.18, y1 + 0.04, z1 - 0.06), 0.16, 0.14, "r%d" % (i + 1))
    return p
