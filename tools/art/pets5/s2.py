"""Section 2, Cloud Kingdom: CloudSlime, PrismFox, SkyUnicorn, RainbowPegasus (Day 6 voxel sculpts, second pass:
real animals and a living jelly)."""
import math

from petkit import *

RAINBOW = [(255, 120, 150), (255, 176, 90), (255, 228, 100), (130, 230, 150), (110, 196, 255), (186, 146, 255)]


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def norm(d):
    L = math.sqrt(sum(x * x for x in d))
    return tuple(x / L for x in d)


def limb(v, pts, rads, pal, flat=(1, 1, 1)):
    """helper: a jointed limb as a chain of tapered capsules through the joint points"""
    for i in range(len(pts) - 1):
        v.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal, flat=flat)


def side_eyes(p, parent, rows, y, z, pal=None):
    """helper: a small eye on each side of the head (column 0 toward the front), cells moved to <parent>Face"""
    F = sculpt(p, p.face(parent), ao=0.0, studs="")
    sculpt(p, parent).stamp_sides(rows, y, z, pal, F)


def spiral_horn(p, part, at, rot, L, r0, pal, n=5):
    """helper (own copy of stud_pets.spiral_horn): faceted spiral horn of square frustums, each turned 30 degrees"""
    with p.at(at, rot):
        h = L / n
        for i in range(n):
            ra = r0 * (1 - 0.8 * i / n)
            rb = r0 * (1 - 0.8 * (i + 1) / n) if i < n - 1 else 0.0
            part.cyl(ra, h, (0, 0, h * (i + 0.5)), (0, 0, 30 * i), pal=pal, sides=4, r2=rb, bottom=(i == 0))


@species
def CloudSlime():
    """A living drop of jelly on its cloud (REF-112 / REF-113 for colour only).
    Proportions: a sagging drop 1.6 wide at the base, 1.3 high to the shoulder, tapering to a curled tip at 2.1; the
    face is small (eyes two cubes, a short mouth) low on the front; gloss streak and two inner bubbles; the cloud base
    is a ring of lumps wider than the drop; star hairpin near the tip; two small cloud puffs orbit."""
    p = new_pet("CloudSlime", pitch=0.066, L=(214, 180, 255), S2=(190, 226, 255), star=(255, 214, 70),
                eye=(54, 28, 70), bow=(255, 110, 160), gloss=(255, 236, 250), bub=(255, 206, 236))
    B = p.part("Body", motion="squish")
    v = sculpt(p, B)
    v.ell((0, 0, 0.28), (1.0, 0.9, 0.28), "S")                                                # cloud base
    for i in range(10):
        a = math.radians(18 + 36 * i)
        v.ell((0.94 * math.cos(a), 0.84 * math.sin(a), 0.3), (0.28, 0.28, 0.27), "S")       # cloud lumps
    v.paint(s_fn((-2, -2, 0.36), (2, 2, 1), lambda X, Y, Z: Z > 0.4), "S2")                  # lit upper cloud
    v.ell((0, 0, 0.92), (0.82, 0.78, 0.6), "P")                                              # sagging drop body
    v.cap((0, 0.0, 1.1), (0, 0.06, 2.0), 0.62, 0.08, "P")                                    # drop tapering up
    v.cap((0, 0.06, 2.0), (0, 0.24, 2.14), 0.08, 0.04, "P")                                  # curled tip
    v.paint(s_fn((-1, -1, 0.3), (1, 1, 0.8), lambda X, Y, Z: Z < 0.74), "S2", only="P")     # baby-blue foot
    v.paint(s_fn((-1, -1, 0.7), (1, 1, 1.2), lambda X, Y, Z: (Z >= 0.74) & (Z < 1.1)), "L", only="P")   # lavender
    v.paint(s_ell((-0.32, 0.1, 1.3), (0.14, 0.14, 0.14)), "bub")                             # inner bubbles
    v.paint(s_ell((0.36, 0.2, 0.96), (0.1, 0.1, 0.1)), "bub")
    v.stamp(["A.",
             "A.",
             "AA",
             ".A"], -0.42, 1.38, pal={"A": "gloss"})                                         # gloss streak
    face_on(p, "Body", ["#W", "##"], 0.2, 1.02, pal={"W": "shine"})                          # small eyes
    v.stamp(["mm"], 0, 0.86, pal={"m": "mouth"})                                             # small mouth
    C = p.part("Crown", motion="bob", pivot=(0.2, 0.0, 1.7))
    C.prism(star_pts(5, 0.26, 0.12), 0.1, (0.3, -0.04, 1.86), rot=(0, 14, 0), pal="star", axis="y", bev=0.02)
    C.blk((0.08, 0.08, 0.26), (0.24, -0.02, 1.68), rot=(0, 20, 0), pal="star")               # hairpin stem
    C.prism([(0, 0), (0.16, 0.08), (0.16, -0.08)], 0.07, (0.36, -0.1, 1.66), pal="bow", axis="y")   # little bow
    C.prism([(0, 0), (-0.16, -0.08), (-0.16, 0.08)], 0.07, (0.2, -0.1, 1.66), pal="bow", axis="y")
    for s in p.sides():
        Pf = p.part("PuffL" if s > 0 else "PuffR", motion="orbit", pivot=(1.6, 0.0, 1.5))
        f = sculpt(p, Pf)
        f.ell((1.6, 0.0, 1.48), (0.26, 0.24, 0.2), "A")                                      # cloud puff
        f.ell((1.8, 0.06, 1.6), (0.17, 0.17, 0.15), "A")
        f.ell((1.42, -0.04, 1.62), (0.16, 0.16, 0.15), "A")
        f.ell((1.6, 0.0, 1.7), (0.15, 0.15, 0.13), "A")
        f.paint(s_fn((1, -1, 1.2), (2.5, 1, 1.42), lambda X, Y, Z: Z < 1.4), "S2")           # blue underside
        f.cap((1.6, 0.0, 1.2), (1.6, 0.0, 1.06), 0.05, 0.04, "S")                            # raindrop
    return p


@species
def PrismFox():
    """A red fox standing alert (REF-114 / REF-115 for colour; blueprint: crystal ear and tail tips, back strip).
    Proportions: body (chest to rump) 1.0, shoulder height 0.75 of it, a waist; head 0.32 of body length with a long
    tapered muzzle (half the head), a stop, a nose pad and big upright triangular ears; slender legs with elbow, wrist,
    stifle and hock, dark socks, small paws with toes; brush tail 0.8 of body length with a white tip; white chest,
    throat, lower jaw and cheek ruffs."""
    A = SPEC["PrismFox"][4]
    p = new_pet("PrismFox", pitch=0.066, D=(206, 84, 62), sock=(58, 36, 40), nose=(36, 26, 28), eye=(40, 24, 18),
                inner=(255, 226, 210), C=(255, 246, 236))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, stud=3)
    v.cap((0, -0.5, 1.4), (0, 0.6, 1.44), 0.33, 0.29, "P", flat=(0.82, 1, 1))                # body with a waist
    v.ell((0, -0.56, 1.34), (0.27, 0.32, 0.4), "P")                                          # deep chest
    v.ell((0, 0.64, 1.46), (0.27, 0.32, 0.33), "P")                                          # hips
    legs = []
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.17, -0.58, 1.26), (0.18, -0.56, 0.88), (0.18, -0.58, 0.3), (0.18, -0.62, 0.07)],
                      [0.12, 0.09, 0.075, 0.07], "P")                                        # front leg
        fl.ell((0.18, -0.66, 0.06), (0.08, 0.11, 0.06), "sock")                              # paw
        v.ell((0.18, 0.6, 1.22), (0.14, 0.26, 0.3), "P")                                     # thigh
        hu, hl = leg2(p, s, "H", [(0.19, 0.55, 1.06), (0.2, 0.42, 0.78), (0.2, 0.84, 0.42), (0.2, 0.78, 0.07)],
                      [0.12, 0.09, 0.07, 0.07], "P")                                         # hind leg, stifle and hock
        hl.ell((0.2, 0.72, 0.06), (0.08, 0.11, 0.06), "sock")
        fl.cut(s_box((0.18, -0.76, 0.08), (0.012, 0.04, 0.05)))                              # toe notches
        hl.cut(s_box((0.2, 0.6, 0.08), (0.012, 0.04, 0.05)))
        legs += [fu, fl, hu, hl]
    for q in [v] + legs:
        q.paint(s_fn((-1, -1.2, 0), (1, 1.2, 0.8), lambda X, Y, Z: Z < 0.72), "sock", only="P")  # dark socks
        q.paint(s_ell((0, -0.82, 1.32), (0.2, 0.2, 0.34)), "C")                              # white chest
        q.paint(s_ell((0, 0.0, 1.1), (0.16, 0.52, 0.08)), "C")                               # pale belly
    v.box((0, 0.1, 1.74), (0.21, 0.36, 0.03), "D", rnd=0.0, stud=True)                       # studded back strip
    BG = p.glowp("Body", A)
    for y in (-0.16, 0.36):
        BG.spike((0, y, 1.76), (0, y + 0.08, 1.94), 0.06, 0.05, pal="A")                     # little back crystals
    H = p.part("Head", motion="nod", pivot=(0, -0.78, 1.6))
    h = sculpt(p, H)
    h.cap((0, -0.62, 1.52), (0, -0.92, 1.92), 0.2, 0.17, "P")                                # neck
    h.ell((0, -1.0, 2.04), (0.23, 0.24, 0.2), "P")                                           # skull
    for s in p.sides():
        h.ell((0.16, -0.98, 1.92), (0.12, 0.15, 0.12), "C")                                  # white cheek ruff
        h.cap((0.2, -0.96, 1.9), (0.31, -0.86, 1.82), 0.08, 0.02, "C")                       # ruff point
    h.cap((0, -1.1, 1.98), (0, -1.5, 1.88), 0.12, 0.04, "P")                                 # long tapered muzzle
    h.paint(s_fn((-1, -1.6, 1.7), (1, -1.0, 1.95), lambda X, Y, Z: Z < 1.93), "C")           # white lower jaw
    h.box((0, -1.53, 1.9), (0.035, 0.03, 0.03), "nose")                                      # nose pad
    face_on(p, "Head", ["#W", "##"], 0.11, 2.06, pal={"W": "shine"})                         # forward eyes
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        E = p.part(nm, parent="Head", motion="twitch", pivot=(0.12, -0.96, 2.18))
        e = sculpt(p, E)
        e.cap((0.12, -0.96, 2.14), (0.18, -0.92, 2.52), 0.12, 0.02, "P", flat=(1, 0.45, 1))  # tall triangle ear
        e.paint(s_fn((-1, -1.2, 2.18), (1, -0.9, 2.46), lambda X, Y, Z: Y < -0.97), "inner")  # pale inner ear
        e.paint(s_fn((-1, -0.94, 2.3), (1, -0.8, 2.6), lambda X, Y, Z: Z > 2.36), "sock")     # dark ear tip
        EG = sculpt(p, p.glowp(nm, A), studs="")
        EG.cap((0.18, -0.92, 2.48), (0.2, -0.92, 2.66), 0.05, 0.01, "S")                     # crystal tip
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.82, 1.44))
    t = sculpt(p, T_)
    limb(t, [(0, 0.82, 1.46), (0, 1.16, 1.24), (0, 1.48, 0.86), (0, 1.66, 0.5)], [0.09, 0.19, 0.21, 0.17], "P")   # brush
    t.ell((0, 1.72, 0.4), (0.14, 0.14, 0.16), "C")                                           # white tip
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    TG.cap((0, 1.76, 0.3), (0, 1.84, 0.08), 0.1, 0.02, "S")                                  # prism crystal tip
    return p


@species
def SkyUnicorn():
    """A foal with a horn (REF-116 / REF-117 for colour; blueprint: gold spiral horn, pastel mane and tail, gold hoof
    caps, studded saddle blanket).
    Proportions: wither height 2.3; body (chest to buttock) 1.9, short and deep for a foal; legs long, 0.62 of wither
    height, with knee, fetlock and hock; neck rising 45 degrees; head 0.36 of body length, long face with the nostrils at
    the end and the eyes on the sides; short brush mane and fluffy tail; small ears; horn 0.8 of head length."""
    p = new_pet("SkyUnicorn", pitch=0.06, sky=(170, 214, 255), lav=(206, 180, 255), nostril=(150, 110, 130),
                gold=(255, 206, 60), eye=(34, 26, 40), muzzle=(255, 200, 220))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.cap((0, -0.52, 1.84), (0, 0.48, 1.88), 0.42, 0.4, "P", flat=(0.82, 1, 1))              # barrel
    v.ell((0, -0.6, 1.82), (0.28, 0.3, 0.4), "P")                                            # chest
    v.ell((0, 0.52, 1.94), (0.3, 0.36, 0.38), "P")                                           # rump
    for s in p.sides():
        v.ell((0.17, 0.5, 1.7), (0.14, 0.28, 0.32), "P")                                     # thigh
        v.ell((0.18, -0.6, 1.66), (0.12, 0.2, 0.26), "P")                                    # shoulder
    v.box((0, 0.0, 2.26), (0.26, 0.3, 0.03), "S", rnd=0.015, stud=True)                       # studded saddle blanket
    v.paint(s_fn((-1, -0.3, 1.9), (1, 0.3, 2.3), lambda X, Y, Z: (abs(Y) < 0.28) & (Z > 1.98)), "S", only="P")
    v.paint(s_fn((-1, -0.3, 1.9), (1, 0.3, 2.0), lambda X, Y, Z: (abs(Y) < 0.3) & (Z > 1.95) & (Z < 1.99)), "gold")
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.2, -0.66, 1.62), (0.21, -0.7, 1.3), (0.2, -0.66, 0.8), (0.2, -0.68, 0.3),
                                  (0.2, -0.72, 0.16)],
                      [0.15, 0.11, 0.075, 0.065, 0.075], "P", split=2)                       # foreleg: elbow, knee, fetlock
        fu.ell((0.2, -0.66, 0.8), (0.08, 0.085, 0.08), "P")                                  # knee
        hu, hl = leg2(p, s, "H", [(0.21, 0.5, 1.5), (0.22, 0.38, 1.24), (0.21, 0.78, 0.8), (0.21, 0.76, 0.3),
                                  (0.21, 0.74, 0.16)],
                      [0.15, 0.11, 0.075, 0.065, 0.075], "P", split=2)                       # hind leg: stifle, hock
        hu.ell((0.21, 0.78, 0.8), (0.07, 0.1, 0.08), "P")                                    # hock point
        for y, lo in ((-0.74, fl), (0.72, hl)):
            lo.cyl((0.2, y, 0.07), 0.08, 0.14, "gold", r2=0.07)                               # gold hoof
            lo.paint(s_box((0.2, y + 0.02, 0.3), (0.12, 0.12, 0.06)), "sky")                 # pastel fetlock band
    H = p.part("Head", motion="nod", pivot=(0, -0.7, 2.1))
    h = sculpt(p, H)
    h.cap((0, -0.56, 2.0), (0, -0.88, 2.6), 0.25, 0.19, "P")                                 # neck
    h.cap((0, -0.88, 2.6), (0, -0.98, 2.8), 0.19, 0.17, "P")
    h.ell((0, -1.04, 2.86), (0.17, 0.22, 0.19), "P")                                         # skull
    h.ell((0, -1.06, 2.72), (0.14, 0.2, 0.16), "P")                                          # jaw / cheek
    h.cap((0, -1.12, 2.84), (0, -1.5, 2.54), 0.15, 0.1, "P", flat=(0.85, 1, 1))              # long face
    h.ell((0, -1.5, 2.52), (0.11, 0.12, 0.12), "muzzle")                                     # soft pink muzzle
    for s in p.sides():
        h.box((0.06, -1.6, 2.56), (0.025, 0.02, 0.025), "nostril")                           # nostril
    side_eyes(p, "Head", ["#W", "##"], -1.12, 2.92, pal={"W": "shine"})
    for s in p.sides():
        h.cap((0.09, -0.98, 3.02), (0.12, -0.92, 3.24), 0.05, 0.015, "P", flat=(1, 0.6, 1))  # small ear
    spiral_horn(p, H, (0, -1.14, 3.02), (32, 0, 0), 0.5, 0.07, pal="gold")                    # gold spiral horn
    M = p.part("Mane", parent="Head", motion="sway", pivot=(0, -0.8, 2.7))
    m = sculpt(p, M)
    path = [(-0.98, 3.04), (-0.86, 2.86), (-0.74, 2.66), (-0.62, 2.46), (-0.5, 2.3), (-0.4, 2.2)]
    cols = ["S", "sky", "lav", "S", "sky"]
    for i in range(len(path) - 1):
        (y0, z0), (y1, z1) = path[i], path[i + 1]
        m.cap((0, y0, z0 + 0.04), (0, y1, z1 + 0.04), 0.11, 0.11, cols[i], flat=(0.6, 1, 1))              # short brush mane
    m.cap((0, -1.06, 3.02), (0, -1.16, 2.92), 0.06, 0.04, "S")                               # forelock
    T_ = p.part("Tail", motion="swish", pivot=(0, 0.8, 2.0))
    t = sculpt(p, T_)
    for x, pal in ((0.0, "S"), (0.05, "sky"), (-0.05, "lav")):                               # short fluffy foal tail
        limb(t, [(x, 0.8, 2.06), (x, 0.98, 1.86), (x, 1.06, 1.4)], [0.08, 0.11, 0.07], pal)
    return p


@species
def RainbowPegasus():
    """An adult horse with real bird wings, in flight (REF-118 / REF-119 for colour; blueprint: rainbow wings, gold
    breastplate and star medallion, crown and horn, rainbow tail, gold hooves).
    Proportions: wither height 2.6, body (chest to buttock) 2.8 with a deep chest and a strong rump; neck as long as
    the head, arched; head 0.36 of body length with nostrils at the end and eyes on the sides; legs with knee, fetlock,
    stifle and hock (forelegs folded, hind legs reaching back); each wing has a humerus, forearm and hand along the
    leading edge, coverts, secondaries on the forearm and long primaries on the hand, spread out and back."""
    A = SPEC["RainbowPegasus"][5]
    pal = {"r%d" % i: c for i, c in enumerate(RAINBOW)}
    p = new_pet("RainbowPegasus", pitch=0.085, gold=(255, 200, 50), D=(214, 150, 30), nostril=(120, 96, 110),
                eye=(40, 26, 50), muzzle=(220, 196, 214), **pal)
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.cap((0, -0.82, 2.5), (0, 0.98, 2.56), 0.5, 0.48, "P", flat=(0.82, 1, 1))               # barrel
    v.ell((0, -0.98, 2.4), (0.44, 0.5, 0.6), "P")                                            # deep chest
    v.ell((0, 1.08, 2.6), (0.44, 0.5, 0.5), "P")                                             # strong rump
    v.ell((0, -0.56, 2.86), (0.28, 0.42, 0.22), "P")                                         # withers
    for s in p.sides():
        v.ell((0.28, 0.98, 2.34), (0.2, 0.42, 0.44), "P")                                    # thigh
        v.ell((0.3, -0.92, 2.28), (0.16, 0.3, 0.4), "P")                                     # shoulder
    v.paint(s_fn((-1, -1.6, 2.0), (1, -1.0, 2.9), lambda X, Y, Z: (Y < -1.2) & (Z > 2.5) & (Z < 2.72)), "gold")  # breast collar
    v.paint(s_fn((-1, -1.6, 2.0), (1, -1.0, 2.9), lambda X, Y, Z: (Y < -1.32) & (abs(X) < 0.16) & (Z > 2.24) & (Z < 2.6)), "gold")   # breastplate
    B.prism(star_pts(5, 0.16, 0.07), 0.06, (0, -1.47, 2.42), pal="gold", axis="y")            # star medallion
    p.glowp("Body", A).blk((0.08, 0.06, 0.08), (0, -1.51, 2.42), rot=(0, 45, 0), pal="A")
    v.box((0, 0.3, 3.02), (0.3, 0.34, 0.03), "gold", rnd=0.015, stud=True)                    # studded saddle armour
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.3, -0.92, 2.2), (0.32, -0.86, 1.82), (0.32, -1.3, 1.56), (0.32, -1.04, 1.32),
                                  (0.32, -0.92, 1.22)],
                      [0.2, 0.14, 0.09, 0.08, 0.09], "P", split=2)                           # foreleg folded
        fu.ell((0.32, -1.3, 1.56), (0.1, 0.1, 0.1), "P")                                     # knee
        fl.ell((0.32, -0.88, 1.16), (0.1, 0.12, 0.09), "gold")                               # gold hoof boot
        hu, hl = leg2(p, s, "H", [(0.33, 1.0, 2.1), (0.34, 0.8, 1.74), (0.34, 1.32, 1.36), (0.34, 1.66, 0.82),
                                  (0.34, 1.76, 0.66)],
                      [0.2, 0.14, 0.09, 0.08, 0.09], "P", split=2)                           # hind leg reaching back
        hu.ell((0.34, 1.32, 1.36), (0.09, 0.12, 0.1), "P")                                   # hock point
        hl.ell((0.34, 1.8, 0.6), (0.1, 0.12, 0.09), "gold")                                  # gold hoof boot
        hl.part.prism([(0, 0), (0.24, 0.08), (0.34, 0.26), (0.08, 0.12)], 0.04, (0.45, 1.7, 0.76), pal="gold", axis="x")
    H = p.part("Head", motion="nod", pivot=(0, -0.95, 2.7))
    h = sculpt(p, H)
    h.cap((0, -0.82, 2.66), (0, -1.3, 3.4), 0.36, 0.28, "P")                                 # arched neck
    h.cap((0, -1.3, 3.4), (0, -1.56, 3.78), 0.28, 0.22, "P")
    h.ell((0, -1.1, 3.22), (0.2, 0.36, 0.24), "P")                                           # neck crest
    h.ell((0, -1.68, 3.86), (0.22, 0.28, 0.24), "P")                                         # skull
    h.ell((0, -1.72, 3.66), (0.2, 0.26, 0.22), "P")                                          # jaw / cheek
    h.cap((0, -1.8, 3.82), (0, -2.42, 3.34), 0.2, 0.14, "P", flat=(0.85, 1, 1))              # long face
    h.ell((0, -2.4, 3.3), (0.15, 0.16, 0.16), "muzzle")                                      # muzzle
    for s in p.sides():
        h.box((0.08, -2.54, 3.36), (0.03, 0.025, 0.03), "nostril")                           # nostril
    side_eyes(p, "Head", ["#W#", "###"], -1.84, 3.92, pal={"W": "shine"})
    for s in p.sides():
        h.cap((0.12, -1.6, 4.06), (0.16, -1.52, 4.36), 0.07, 0.02, "P", flat=(1, 0.6, 1))   # ear
        H.spike((0.12, -1.82, 4.02), (0.15, -1.86, 4.24), 0.07, pal="gold")                  # small crown points
    h.paint(s_fn((-1, -2.0, 3.96), (1, -1.5, 4.06), lambda X, Y, Z: (Z > 3.97) & (Z < 4.04)), "gold")   # crown band
    p.glowp("Head", A).blk((0.08, 0.05, 0.08), (0, -1.97, 3.98), rot=(0, 45, 0), pal="A")    # crown gem
    spiral_horn(p, H, (0, -1.86, 4.02), (34, 0, 0), 0.7, 0.09, pal="gold")                    # crown horn
    crest = [(-1.6, 4.1), (-1.42, 3.88), (-1.24, 3.6), (-1.06, 3.3), (-0.88, 3.04), (-0.7, 2.9)]
    for i in range(len(crest) - 1):
        (y0, z0), (y1, z1) = crest[i], crest[i + 1]
        h.cap((0, y0, z0), (0, y1, z1), 0.13, 0.13, "r%d" % i, flat=(0.7, 1, 1))            # rainbow mane
    h.cap((0, -1.72, 4.04), (0, -1.92, 3.92), 0.08, 0.04, "r0")                              # forelock
    S0, E, Wr, Tp = (0.3, -0.5, 2.96), (1.0, -0.2, 3.6), (1.7, -0.36, 4.3), (2.6, 0.2, 5.0)
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=S0)
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        limb(w, [S0, E, Wr, Tp], [0.17, 0.12, 0.09, 0.04], "P", flat=(1, 1, 0.8))           # humerus, forearm, hand
        for i in range(6):                                                                   # primaries on the hand
            t = 1.0 - i / 5.0
            r = lerp(Wr, Tp, t * 0.92)
            d = norm((0.2 + 0.35 * t, 1.0, -0.5 + 0.2 * t))
            Lf = 1.0 + 0.55 * t
            w.cap(r, (r[0] + d[0] * Lf, r[1] + d[1] * Lf, r[2] + d[2] * Lf), 0.17, 0.11, "r%d" % (i // 2),
                  flat=(1, 1, 0.65))
        for i in range(6):                                                                   # secondaries on the forearm
            t = i / 5.0
            r = lerp(Wr, lerp(E, S0, 0.4), t)
            d = norm((0.02, 1.0, -0.42))
            Lf = 1.0 - 0.15 * t
            w.cap(r, (r[0] + d[0] * Lf, r[1] + d[1] * Lf, r[2] + d[2] * Lf), 0.19, 0.13, "r%d" % (3 + i // 2),
                  flat=(1, 1, 0.65))
        for i in range(9):                                                                   # greater coverts
            t = i / 8.0
            r = lerp(lerp(Tp, Wr, 0.5), lerp(E, S0, 0.3), t)
            d = norm((0.05, 1.0, -0.4))
            w.cap((r[0], r[1], r[2] + 0.04), (r[0] + d[0] * 0.5, r[1] + d[1] * 0.5, r[2] + d[2] * 0.5 + 0.04), 0.12,
                  0.08, "P" if i % 2 == 0 else "S", flat=(1, 1, 0.65))
        WG.cap((E[0], E[1] - 0.12, E[2] + 0.1), (Wr[0], Wr[1] - 0.12, Wr[2] + 0.1), 0.04, 0.035, "A")   # glowing edge
        WG.cap((Wr[0], Wr[1] - 0.1, Wr[2] + 0.08), (Tp[0], Tp[1] - 0.06, Tp[2] + 0.06), 0.035, 0.02, "A")
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.4, 2.7))
    t = sculpt(p, T_)
    tp = [(1.44, 2.76), (1.8, 2.62), (2.1, 2.22), (2.24, 1.74), (2.22, 1.3), (2.12, 0.98)]
    for i in range(len(tp) - 1):
        (y0, z0), (y1, z1) = tp[i], tp[i + 1]
        t.cap((0, y0, z0), (0, y1, z1), 0.12 + 0.03 * min(i, 2), 0.14 + 0.02 * min(i, 2), "r%d" % i)   # rainbow tail
    return p
