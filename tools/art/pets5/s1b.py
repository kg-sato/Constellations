"""Section 1, Breeze Valley: WindBunny, CloudPuppy, GoldenRobin (Day 6 voxel sculpts, second pass: real animals).
SkyChick is in s1.py."""
import math

from petkit import *


def limb(v, pts, rads, pal, flat=(1, 1, 1)):
    """helper: a jointed limb as a chain of tapered capsules through the joint points"""
    for i in range(len(pts) - 1):
        v.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal, flat=flat)


def side_eyes(p, parent, rows, y, z, pal=None, glow=None):
    """helper: a small eye on each side of the head (column 0 toward the front). Cells go to <parent>Face; with glow,
    'G' cells go to <parent>Glow"""
    h = sculpt(p, parent)
    F = sculpt(p, p.face(parent), ao=0.0, studs="")
    if glow:
        G = sculpt(p, p.glowp(parent, glow), ao=0.0, studs="")
        h.stamp_sides([r.replace("G", ".") for r in rows], y, z, pal, F)
        h.stamp_sides(["".join(c if c == "G" else "." for c in r) for r in rows], y, z, {"G": "eye"}, G)
    else:
        h.stamp_sides(rows, y, z, pal, F)


@species
def WindBunny():
    """A young rabbit, crouched (REF-106 / REF-107 for colour only).
    Proportions: crouched body 1.0 long x 0.6 high, rump higher and rounder than the chest; head 0.45 of body length
    with a long face and eyes high on the sides; ears about the head's length, upright and a little back; long flat
    hind feet 0.5 of body length; short front legs; white cotton tail, white chest and belly, coral inner ears, a
    small wind mark on each flank."""
    p = new_pet("WindBunny", pitch=0.055, P2=(150, 222, 188), rune=(70, 180, 200), eye=(26, 22, 30),
                nose=(220, 120, 140), inner=(255, 170, 190))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.ell((0, 0.4, 0.66), (0.44, 0.5, 0.52), "P")                                            # round rump
    v.ell((0, -0.25, 0.62), (0.36, 0.48, 0.44), "P")                                         # chest and shoulders
    fore = []
    for s in p.sides():
        v.ell((0.26, 0.42, 0.44), (0.2, 0.42, 0.34), "P")                                    # haunch
        f = leg1(p, s, "F", (0.16, -0.42, 0.56), 0.09, "P")                                  # front leg
        limb(f, [(0.16, -0.42, 0.56), (0.17, -0.5, 0.26), (0.17, -0.58, 0.06)], [0.09, 0.07, 0.06], "P")
        f.ell((0.17, -0.62, 0.05), (0.065, 0.1, 0.05), "S")                                  # white front paw
        fore.append(f)
    for q in [v] + fore:
        q.paint(s_ell((0, -0.55, 0.5), (0.26, 0.25, 0.34)), "S")                             # white chest
        q.paint(s_fn((-1, -1, 0), (1, 1, 0.3), lambda X, Y, Z: (Z < 0.24) & (abs(X) < 0.3)), "S")     # white belly
    v.stamp_sides(["rrrr..",
                   "......",
                   "..rrrr",
                   "......",
                   ".rrr.."], 0.4, 0.6, pal={"r": "rune"})                                    # wind streaks on the flank
    for s in p.sides():
        f = leg1(p, s, "H", (0.28, 0.72, 0.2), 0.09, "P")                                    # hinged at the heel
        f.cap((0.28, 0.72, 0.2), (0.28, 0.68, 0.07), 0.09, 0.08, "P")                         # heel up into the haunch
        f.cap((0.28, 0.72, 0.07), (0.28, 0.0, 0.05), 0.085, 0.075, "P", flat=(1, 1, 0.7))    # long hind foot
        f.paint(s_box((0.28, 0.06, 0.05), (0.12, 0.1, 0.1)), "S")                            # white toes
        f.cut(s_box((0.28, -0.07, 0.07), (0.012, 0.05, 0.06)))                               # toe notch
    H = p.part("Head", motion="nod", pivot=(0, -0.45, 0.9))
    h = sculpt(p, H)
    h.ell((0, -0.5, 0.95), (0.24, 0.26, 0.26), "P")                                          # neck
    h.ell((0, -0.7, 1.2), (0.26, 0.3, 0.26), "P")                                            # skull
    h.cap((0, -0.74, 1.2), (0, -1.08, 1.04), 0.22, 0.12, "P", flat=(1, 1, 0.95))             # long face
    for s in p.sides():
        h.ell((0.15, -0.82, 1.06), (0.12, 0.17, 0.13), "P")                                  # cheek
    h.paint(s_ell((0, -1.06, 0.98), (0.12, 0.08, 0.08)), "S")                                # pale muzzle
    h.stamp(["nn"], 0, 1.07, pal={"n": "nose"})                                              # nose
    h.stamp(["m"], 0, 0.99, pal={"m": "mouth"})                                              # split lip
    side_eyes(p, "Head", ["#W#", "###"], -0.8, 1.24, pal={"W": "shine"})
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.1, -0.62, 1.4))
        e = sculpt(p, E)
        e.cap((0.1, -0.64, 1.36), (0.16, -0.42, 2.1), 0.1, 0.12, "P", flat=(1, 0.5, 1))        # long ear
        e.cap((0.16, -0.42, 2.1), (0.18, -0.34, 2.28), 0.12, 0.04, "P", flat=(1, 0.5, 1))     # rounded tip
        rows = []
        for k in range(12):                                                                  # coral inner ear, stamped
            z = 2.06 - k * 0.055
            c = int(round((0.1 + (z - 1.36) * 0.08 - 0.13) / 0.055)) + 1
            rows.append("." * c + "ii" + "." * (3 - c))
        e.stamp(rows, s * 0.13, 2.06 - 5.5 * 0.055, pal={"i": "inner"}, mirror=(s < 0))
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.84, 0.74))
    t = sculpt(p, T_)
    t.ell((0, 0.92, 0.8), (0.13, 0.11, 0.13), "S")                                           # cotton tail
    return p


@species
def CloudPuppy():
    """A fluffy samoyed / spitz puppy (REF-108 / REF-109 for colour only).
    Proportions: shoulder height 0.85 of body length; short thick legs (0.45 of shoulder height) with elbow, wrist,
    stifle and hock; head 0.35 of body length with a short wedge muzzle (0.4 of head length), a stop and a dark nose
    pad; small triangular ears tipped forward; dense ruff (the sky-blue cloud collar); plume tail curled over the back."""
    p = new_pet("CloudPuppy", pitch=0.045, S2=(160, 206, 245), nose=(36, 30, 30), gold=(255, 206, 70),
                eye=(28, 22, 26), inner=(255, 196, 200))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.cap((0, -0.42, 1.02), (0, 0.5, 0.98), 0.4, 0.36, "P", flat=(0.9, 1, 1))                # body
    v.ell((0, -0.5, 0.96), (0.34, 0.34, 0.4), "P")                                            # deep chest
    for s in p.sides():
        v.ell((0.24, 0.48, 0.82), (0.15, 0.26, 0.28), "P")                                   # thigh
    v.box((0, 0.06, 1.38), (0.2, 0.26, 0.03), "S", rnd=0.015, stud=True)                      # studded saddle patch
    for i in range(12):                                                                      # thick white neck ruff
        a = math.radians(-90 + 360.0 * i / 12)
        x, z = 0.3 * math.cos(a), 1.24 + 0.28 * math.sin(a)
        v.ell((x, -0.68, z), (0.15, 0.13, 0.14), "P")
    v.paint(s_fn((-1, -1, 0.96), (1, -0.5, 1.16), lambda X, Y, Z: (Z > 1.0) & (Z < 1.09)), "S2")   # sky-blue cloud collar
    BG = p.glowp("Body", (120, 200, 254.76))
    BG.blk((0.1, 0.05, 0.1), (0, -0.88, 0.92), rot=(0, 45, 0), pal="A")                       # collar tag gem
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.25, -0.5, 0.86), (0.26, -0.48, 0.58), (0.26, -0.52, 0.24), (0.26, -0.55, 0.1)],
                      [0.17, 0.15, 0.13, 0.12], "P")                                         # front leg
        hu, hl = leg2(p, s, "H", [(0.27, 0.48, 0.84), (0.28, 0.36, 0.56), (0.28, 0.58, 0.3), (0.28, 0.54, 0.1)],
                      [0.18, 0.15, 0.12, 0.12], "P")                                         # hind leg, stifle and hock
        for y, lo in ((-0.6, fl), (0.52, hl)):
            lo.ell((0.26 if y < 0 else 0.28, y, 0.07), (0.13, 0.17, 0.08), "A")              # cocoa paw
            for dx in (-0.04, 0.04):
                lo.cut(s_box(((0.26 if y < 0 else 0.28) + dx, y - 0.17, 0.08), (0.012, 0.04, 0.05)))   # toes
    H = p.part("Head", motion="nod", pivot=(0, -0.72, 1.36))
    h = sculpt(p, H)
    h.cap((0, -0.6, 1.26), (0, -0.82, 1.62), 0.24, 0.22, "P")                                 # neck
    h.ell((0, -0.9, 1.74), (0.27, 0.26, 0.24), "P")                                          # skull
    for s in p.sides():
        h.ell((0.17, -0.92, 1.6), (0.13, 0.15, 0.13), "P")                                  # fluffy cheek
    h.cap((0, -1.04, 1.66), (0, -1.3, 1.6), 0.13, 0.09, "P")                                 # short wedge muzzle
    h.box((0, -1.38, 1.64), (0.05, 0.03, 0.035), "nose", rnd=0.01)                           # nose pad
    h.stamp([".m.", "m.m"], 0, 1.54, pal={"m": "mouth"})                                     # mouth line
    face_on(p, "Head", ["#W", "##"], 0.12, 1.78, pal={"W": "shine"})
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="flop", pivot=(0.15, -0.86, 1.9))
        e = sculpt(p, E)
        e.cap((0.15, -0.86, 1.84), (0.2, -0.9, 2.16), 0.13, 0.02, "P", flat=(1, 0.45, 1))     # small triangle ear
        e.paint(s_cap((0.15, -0.91, 1.9), (0.19, -0.94, 2.08), 0.07, 0.02), "inner")
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.52, 1.16))
    t = sculpt(p, T_)
    limb(t, [(0, 0.5, 1.16), (0, 0.66, 1.48), (0, 0.5, 1.7), (0, 0.24, 1.66)], [0.1, 0.16, 0.16, 0.1], "P")   # plume
    t.paint(s_ell((0, 0.3, 1.68), (0.2, 0.14, 0.2)), "S2")                                   # sky-blue tip
    return p


@species
def GoldenRobin():
    """A robin-like songbird with a fierce bearing (REF-110 / REF-111 for colour only; blueprint: ember crest, gold
    gorget, layered wings, tail fan, glowing eyes).
    Proportions: body 1.0 long, held at 45 degrees, chest round and forward; head 0.45 of body length on a short
    neck; thin straight beak 0.3 of head length; small eyes on the sides under a brow ridge; tarsus 0.35 of body
    length with three toes forward and one back and short talons; folded wings with coverts, secondaries and
    primaries reaching the tail base; tail 0.8 of body length, slightly spread."""
    A = SPEC["GoldenRobin"][5]
    p = new_pet("GoldenRobin", pitch=0.04, cream=(255, 236, 188), breast=(255, 112, 36), gold=(255, 204, 60),
                D=(196, 116, 24), beak=(60, 40, 28), talon=(84, 58, 40), eye=(36, 18, 14))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.ell((0, 0.08, 1.2), (0.38, 0.6, 0.46), "P", rot=(-42, 0, 0))                           # body, chest up
    v.ell((0, -0.24, 1.42), (0.36, 0.36, 0.42), "P")                                         # round chest
    v.paint(s_ell((0, -0.5, 1.5), (0.34, 0.3, 0.36)), "breast")                              # orange breast
    v.paint(s_ell((0, -0.24, 0.92), (0.28, 0.34, 0.28)), "cream")                            # pale belly
    v.paint(s_ell((0, 0.4, 1.4), (0.3, 0.44, 0.3)), "D")                                     # darker back
    v.paint(s_fn((-1, -1, 1.7), (1, -0.2, 1.8), lambda X, Y, Z: (Z > 1.7) & (Z < 1.77) & (Y < -0.3)), "gold")  # gorget
    p.glowp("Body", A).blk((0.1, 0.05, 0.1), (0, -0.58, 1.72), rot=(0, 45, 0), pal="A")       # ember gem
    for s in p.sides():
        L = p.part("LegL" if s > 0 else "LegR", motion="leg", pivot=(0.13, 0.02, 0.88))
        L.cyl(0.034, 0.3, (0.13, 0.0, 0.42), rot=(-8, 0, 0), pal="talon", sides=6)         # thin tarsus
        L.cyl(0.07, 0.36, (0.13, 0.02, 0.7), pal="cream", sides=6)                           # feathered tibia
        L.spike((0.13, -0.02, 0.27), (0.13, -0.3, 0.24), 0.05, 0.035, pal="talon")          # three toes forward
        L.spike((0.14, -0.02, 0.27), (0.27, -0.22, 0.24), 0.045, 0.03, pal="talon")
        L.spike((0.12, -0.02, 0.27), (0.0, -0.22, 0.24), 0.045, 0.03, pal="talon")
        L.spike((0.13, 0.03, 0.27), (0.13, 0.22, 0.24), 0.04, 0.03, pal="talon")             # hind toe
    H = p.part("Head", motion="nod", pivot=(0, -0.3, 1.78))
    h = sculpt(p, H)
    h.ell((0, -0.36, 2.02), (0.27, 0.3, 0.27), "P")                                          # head
    h.paint(s_ell((0, -0.58, 1.9), (0.24, 0.2, 0.18)), "breast")                             # orange face
    h.cap((0, -0.6, 1.98), (0, -0.86, 1.94), 0.055, 0.012, "beak")                           # thin straight beak
    for s in p.sides():
        h.cap((0.12, -0.58, 2.14), (0.24, -0.36, 2.12), 0.045, 0.035, "D")                   # brow ridge
    side_eyes(p, "Head", ["##", "GG", "GG"], -0.5, 2.06, glow=A)                             # small ember eyes
    HG = sculpt(p, p.glowp("Head", A), studs="")
    for dx, ln in ((0.0, 0.2), (0.07, 0.14), (-0.07, 0.14)):                                # ember crest
        a, b = (dx * 0.5, -0.4, 2.22), (dx, -0.06, 2.22 + ln)
        h.cap(a, b, 0.07, 0.03, "D")
        HG.cap(lerp(a, b, 0.55), (b[0], b[1] + 0.04, b[2] + 0.06), 0.05, 0.015, "A")
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.3, -0.16, 1.58))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        w.ell((0.34, 0.06, 1.38), (0.08, 0.36, 0.26), "P", rot=(-38, 0, 0))                  # coverts
        w.paint(s_ell((0.4, -0.06, 1.42), (0.1, 0.2, 0.14)), "gold")                         # sunlit lesser coverts
        for i in range(4):                                                                   # secondaries / primaries
            r = (0.35, 0.0 + 0.1 * i, 1.36 - 0.05 * i)
            e = (0.31 - 0.01 * i, 0.5 + 0.12 * i, 0.98 - 0.06 * i)
            w.cap(r, e, 0.08, 0.05, "D" if i % 2 else "P", flat=(0.5, 1, 1))
            WG.cap(lerp(r, e, 0.85), (e[0], e[1] + 0.05, e[2] - 0.03), 0.045, 0.02, "A", flat=(0.5, 1, 1))
    T_ = p.part("Tail", motion="fan", pivot=(0, 0.48, 0.92))
    t_ = sculpt(p, T_)
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    for a in (-24, -12, 0, 12, 24):                                                          # tail, slightly spread
        r = math.radians(a)
        b0 = (0.0, 0.46, 0.94)
        e = (0.7 * math.sin(r), 0.46 + 0.7 * math.cos(r), 0.62)
        t_.cap(b0, e, 0.07, 0.07, "D" if a % 24 == 0 else "P", flat=(1, 1, 0.5))
        TG.cap(lerp(b0, e, 0.88), (e[0] * 1.08, b0[1] + (e[1] - b0[1]) * 1.08, 0.6), 0.06, 0.03, "A", flat=(1, 1, 0.5))
    return p


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
