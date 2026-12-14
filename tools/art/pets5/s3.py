"""Section 3, Thunder Spire: SparkWolf, ThunderOwl, LightningGriffin, StormDragon (Day 6 voxel sculpts)."""
import math

import numpy as np

from petkit import *

BOLT = ["..GGG",
        ".GGG.",
        "GGGGG",
        "..GG.",
        ".GG..",
        ".G..."]


@species
def SparkWolf():
    """Young wolf (Blueprint row SparkWolf; REF-120/121 for colours and the bolt marks only).
    Proportions built to (design units): shoulder height 2.0, trunk 2.5 long (chest front y -1.2 to rump y +1.3),
    chest 0.95 deep reaching the elbow, belly tucked toward the hips, neck rising 35 deg forward, head 1.2 long
    (a third of the trunk) of which the muzzle is half, ears 0.4 upright, tail to the hock, legs about half the
    shoulder height with elbow, wrist, stifle and a backward hock."""
    A = SPEC["SparkWolf"][5]
    p = new_pet("SparkWolf", pitch=0.1, D=(30, 82, 180), S2=(150, 196, 245), nose=(24, 28, 48), gum=(110, 40, 74),
                claw=(236, 236, 228), eye=(14, 20, 44))
    # body: deep chest, waist, narrower hips, neck rising to the head, pale underside, darker saddle
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.ell((0, -0.72, 1.58), (0.44, 0.62, 0.52), "P")                                         # deep chest
    v.cap((0, -0.6, 1.66), (0, 1.0, 1.72), 0.4, 0.33, "P")                                   # trunk to the waist
    v.ell((0, 1.05, 1.72), (0.37, 0.42, 0.36), "P")                                          # hips
    v.cap((0, -0.85, 1.85), (0, -1.42, 2.38), 0.36, 0.3, "P")                                 # thick neck
    v.paint(s_ell((0, -0.4, 1.1), (0.5, 1.2, 0.36)), "S")                                    # pale belly
    v.paint(s_ell((0, -1.25, 1.75), (0.3, 0.3, 0.6)), "S")                                   # pale chest and throat
    v.paint(s_ell((0, 0.25, 2.15), (0.42, 1.0, 0.3)), "D")                                   # darker saddle
    for i, y in enumerate((-0.95, -0.75)):
        v.cap((0, y, 2.28 - 0.12 * i), (0, y + 0.16, 2.5 - 0.12 * i), 0.07, 0.05, "D", flat=(0.7, 1, 1))  # hackles
    for s in p.sides():
        v.cap((0.26, -1.3, 2.05), (0.36, -1.15, 1.75), 0.15, 0.06, "S")                         # neck ruff
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp_sides(["..GG", ".GG.", "GGGG", ".GG.", "GG.."], 1.0, 1.78, pal={"G": "A"}, into=BG)   # hip bolt marks
    # legs. Forelegs: upper arm back to the elbow, straight forearm, short sloped pastern.
    # Hind legs: heavy thigh forward to the stifle, gaskin back to the hock, near-vertical metatarsus.
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.34, -0.92, 1.8), (0.34, -0.74, 1.08)], [0.2, 0.15], "P")  # upper arm
        fl.cap((0.34, -0.74, 1.08), (0.33, -0.8, 0.36), 0.14, 0.1, "P")                        # forearm
        fl.cap((0.33, -0.8, 0.36), (0.33, -0.92, 0.12), 0.1, 0.09, "S2")                       # pastern
        fl.ell((0.33, -1.02, 0.08), (0.13, 0.19, 0.08), "S2")                                  # fore paw
        hu, hl = leg2(p, s, "H", [(0.4, 1.05, 1.72), (0.4, 0.74, 1.0)], [0.3, 0.17], "P")      # thigh
        hl.cap((0.4, 0.74, 1.0), (0.38, 1.18, 0.48), 0.15, 0.1, "P")                           # gaskin
        hl.cap((0.38, 1.18, 0.48), (0.37, 1.08, 0.12), 0.1, 0.09, "S2")                        # hock to paw
        hl.ell((0.37, 1.0, 0.08), (0.12, 0.18, 0.08), "S2")                                    # hind paw
        for q in (fu, fl):
            q.paint(s_ell((0.2, -0.78, 1.0), (0.2, 0.3, 0.7)), "S", only="P")                 # pale inner legs
        fl.cut(s_box((0.33, -1.2, 0.09), (0.016, 0.05, 0.12)))                                 # toe split
        hl.cut(s_box((0.37, 0.82, 0.09), (0.016, 0.05, 0.12)))
        for dx in (-0.06, 0.06):
            fl.part.spike((0.33 + dx, -1.18, 0.05), (0.33 + dx, -1.28, 0.02), 0.05, pal="claw")   # claws
            hl.part.spike((0.37 + dx, 0.84, 0.05), (0.37 + dx, 0.74, 0.02), 0.05, pal="claw")
    # head: skull with a stop, long tapered muzzle, nose pad, brow ridge, cheek ruffs, upright ears
    H = p.part("Head", motion="nod", pivot=(0, -1.45, 2.42))
    h = sculpt(p, H)
    h.ell((0, -1.72, 2.64), (0.33, 0.36, 0.3), "P")                                          # skull
    h.cap((0, -1.9, 2.56), (0, -2.56, 2.44), 0.17, 0.1, "P", flat=(1, 1, 0.85))              # muzzle
    h.paint(s_box((0, -2.2, 2.38), (0.3, 0.5, 0.08)), "S")                                    # pale lips
    h.ell((0, -2.6, 2.49), (0.07, 0.05, 0.05), "nose")                                       # nose pad
    for s in p.sides():
        h.ell((0.26, -1.62, 2.5), (0.12, 0.2, 0.16), "S")                                     # cheek ruff
        h.cap((0.3, -1.55, 2.48), (0.44, -1.38, 2.36), 0.09, 0.04, "S")                        # ruff point
        h.box((0.16, -1.98, 2.78), (0.1, 0.05, 0.04), "D", rot=(0, -18, 0))                   # brow ridge
        h.cap((0.18, -1.6, 2.8), (0.22, -1.55, 3.24), 0.15, 0.03, "P", flat=(1, 0.7, 1))        # upright ear
        h.paint(s_cap((0.18, -1.7, 2.86), (0.21, -1.68, 3.1), 0.07, 0.02), "D")                # dark ear inside
    h.paint(s_ell((0, -1.95, 2.72), (0.28, 0.1, 0.06)), "D", only="P")                        # dark mask over the stop
    h.cap((0, -1.9, 2.34), (0, -2.34, 2.33), 0.06, 0.05, "gum")                               # mouth inside
    face_on(p, "Head", ["GG",
                        ".#"], 0.17, 2.72, glow=A)
    Fc = p.face("Head")
    for s in p.sides():
        p.teeth(Fc, 0.07, 0.12, 1, -2.42, 2.36, 0.1)                                         # upper canines
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.85, 2.34))
    j = sculpt(p, J)
    j.cap((0, -1.82, 2.3), (0, -2.38, 2.27), 0.12, 0.08, "S", flat=(1, 1, 0.6))
    for s in p.sides():
        p.teeth(p.face("Jaw"), 0.06, 0.1, 1, -2.34, 2.27, 0.07, down=False)                  # lower canines
    # tail: bushy, hanging to the hock, dark tip
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.3, 1.85))
    t = sculpt(p, T_)
    t.cap((0, 1.25, 1.86), (0, 1.72, 1.4), 0.14, 0.23, "P")
    t.cap((0, 1.72, 1.4), (0, 1.94, 0.84), 0.23, 0.1, "P")
    t.paint(s_ell((0, 1.95, 0.9), (0.25, 0.2, 0.2)), "D")
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    t.stamp_sides([".G", "GG", "G."], 1.6, 1.45, pal={"G": "A"}, into=TG)                   # tail bolt mark
    return tidy(p)



def s_tri(a, b, c, th):
    """flat triangle plate a-b-c, half thickness th (a wing membrane facet). Helper added here: sculpt.py has no
    plane shapes. Keep th >= 0.9 cells so an oblique plate rasterises without holes."""
    import numpy as np
    A, Bv, C = [np.array(x, float) for x in (a, b, c)]
    n = np.cross(Bv - A, C - A)
    n = n / np.linalg.norm(n)
    lo = tuple(min(a[i], b[i], c[i]) - th for i in range(3))
    hi = tuple(max(a[i], b[i], c[i]) + th for i in range(3))
    e0, e1 = Bv - A, C - A
    d00, d01, d11 = e0 @ e0, e0 @ e1, e1 @ e1
    den = d00 * d11 - d01 * d01

    def fn(X, Y, Z):
        px, py, pz = X - A[0], Y - A[1], Z - A[2]
        dist = px * n[0] + py * n[1] + pz * n[2]
        d20 = px * e0[0] + py * e0[1] + pz * e0[2]
        d21 = px * e1[0] + py * e1[1] + pz * e1[2]
        v = (d11 * d20 - d01 * d21) / den
        w = (d00 * d21 - d01 * d20) / den
        return (np.abs(dist) <= th) & (v >= -0.02) & (w >= -0.02) & (v + w <= 1.02)
    return s_fn(lo, hi, fn)


def tidy(p, passes=2):
    """drop single cubes that touch no other cube face to face (thin capsule tips leave them floating). Glow and
    face pieces are left alone. Helper added here: sculpt.py has no clean-up pass."""
    reg = p.__dict__.get("_sculpts", {})
    vs = list(reg.values())
    gone = 0
    for _ in range(passes):
        occ = None
        for w in vs:
            o = w.g > 0
            occ = o if occ is None else (occ | o) if o.shape == occ.shape else occ
        for w in vs:
            if w.part.kind != "part" or w.g.shape != occ.shape:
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


def gcap(v, g, a, b, ra, rb=None, pal="A", flat=(1.0, 1.0, 1.0)):
    """a glow capsule that REPLACES the cells of sculpt v it overlaps (two parts in one cell z-fight)"""
    v.cut(s_cap(a, b, ra, rb, flat))
    g.cap(a, b, ra, rb, pal, flat=flat)


def fan(p, v, g, root, feathers, pal, gpal="A", flat=(1, 0.4, 1), tip=0.26, plane="xz", yaw=0.0, rb=0.45, gr=0.62, web=None, wth=0.08):
    """a fan of flat tapered feathers from root: feathers = [(angle deg below the +x axis, length, root radius)];
    the last `tip` of each feather goes to the glow sculpt g (None = no glow). plane "xz" = a spread wing,
    "yz" = a tail fan pointing back (+y); yaw (deg) swings an "xz" fan back toward +y"""
    def pt(a, k):
        c, sn = math.cos(math.radians(a)), -math.sin(math.radians(a))
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        d = (c * cy, c * sy, sn) if plane == "xz" else (0, c, sn)
        return (root[0] + d[0] * k, root[1] + d[1] * k, root[2] + d[2] * k)
    if web:                                                                  # vane plates between feathers
        for (a0, L0, _), (a1, L1, _) in zip(feathers, feathers[1:]):
            v.add(s_tri(pt(a0, 0.0), pt(a0, L0 * 0.86), pt(a1, L1 * 0.86), wth), web)
    for a, L, r in feathers:
        v.cap(pt(a, 0.15), pt(a, L), r, r * rb, pal, flat=flat)
    for a, L, r in feathers if g is not None else ():                # tips after every feather: no overdraw
        gcap(v, g, pt(a, L - tip), pt(a, L + 0.1), r * gr, r * gr * 0.6, gpal,
             flat=(flat[0], max(flat[1], 0.75), flat[2]))                 # thick enough to raster without holes


@species
def ThunderOwl():
    """Great horned owl (Blueprint row ThunderOwl; REF-122/123 for colours and the lightning tufts only).
    Proportions built to (design units): standing height 4.1, upright egg body 2.1 tall and 1.5 wide leaning back a
    little, broad round head 1.1 tall and 1.35 wide sitting low on the shoulders (no visible neck), flat facial disc
    with a rim, forward eyes, ear tufts 0.45 long, folded wings along the flanks with primaries crossing over a short
    tail, short feathered legs, three toes forward and one back with dark talons."""
    A = SPEC["ThunderOwl"][5]
    p = new_pet("ThunderOwl", pitch=0.08, P2=(84, 108, 176), bib=(222, 228, 244), disc=(112, 132, 196),
                D=(26, 38, 92), talon=(232, 176, 52), claw=(34, 34, 44), beak=(52, 52, 64), eye=(14, 18, 40))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.ell((0, 0.12, 1.4), (0.78, 0.7, 1.05), "P", rot=(-8, 0, 0))                           # upright body
    v.ell((0, -0.12, 0.6), (0.58, 0.5, 0.36), "P")                                           # belly fluff over the legs
    v.ell((0, -0.06, 2.3), (0.72, 0.6, 0.5), "P")                                            # shoulders under the head
    v.paint(s_ell((0, -0.45, 1.45), (0.56, 0.4, 0.92)), "P2")                                # pale breast
    v.paint(s_ell((0, -0.4, 0.62), (0.5, 0.3, 0.3)), "P2")
    v.paint(s_fn((-1, -1.5, 0.3), (1, 0.0, 2.4),
                 lambda X, Y, Z: (np.mod(Z - 0.12 * np.abs(X) + 0.06, 0.22) < 0.07) & (Y < -0.25)), "D", only="P2")   # bars
    v.paint(s_ell((0, 0.5, 1.7), (0.5, 0.4, 0.9)), "D", only="P")                            # darker back
    for s in p.sides():
        lg = leg1(p, s, "", (0.28, -0.25, 0.6), 0.18, "P2")
        lg.cap((0.28, -0.25, 0.6), (0.3, -0.38, 0.2), 0.18, 0.13, "P2")                       # feathered leg
        for dx, dy in ((-0.13, -0.3), (0.0, -0.34), (0.13, -0.3)):
            lg.cap((0.3, -0.4, 0.1), (0.3 + dx, -0.4 + dy, 0.07), 0.07, 0.06, "talon")         # toes forward
            lg.part.spike((0.3 + dx, -0.4 + dy - 0.02, 0.08), (0.3 + dx * 1.1, -0.4 + dy - 0.14, 0.01), 0.06, pal="claw")
        lg.cap((0.3, -0.36, 0.1), (0.3, -0.12, 0.07), 0.07, 0.06, "talon")                    # hind toe
        lg.part.spike((0.3, -0.1, 0.08), (0.3, 0.02, 0.01), 0.06, pal="claw")
    v.box((0, -0.68, 2.08), (0.14, 0.04, 0.12), "S", rnd=0.03, taper=(1.5, 1))                # small gold gorget
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp([".G.", "GGG", ".G."], 0, 2.08, pal={"G": "A"}, into=BG)                          # gorget gem
    # head: broad and round, facial disc with a gold rim, brows into the ear tufts, small hooked beak
    H = p.part("Head", motion="nod", pivot=(0, -0.05, 2.5))
    h = sculpt(p, H)
    h.ell((0, -0.04, 2.98), (0.76, 0.6, 0.58), "P")
    h.paint(s_ell((0, -0.62, 2.92), (0.74, 0.3, 0.58)), "S")                                 # disc rim (gold)
    h.paint(s_ell((0, -0.7, 2.94), (0.66, 0.3, 0.5)), "disc")                                # facial disc
    for s in p.sides():
        h.cap((0.06, -0.66, 3.1), (0.36, -0.52, 3.3), 0.05, 0.05, "bib")                      # pale brow
        h.cap((0.32, -0.3, 3.38), (0.46, -0.12, 3.9), 0.14, 0.04, "P", flat=(1, 0.65, 1))    # ear tuft
        h.paint(s_cap((0.38, -0.34, 3.5), (0.45, -0.2, 3.85), 0.06, 0.03), "D")
    h.cap((0, -0.64, 3.0), (0, -0.72, 2.84), 0.06, 0.035, "beak")                            # hooked beak
    face_on(p, "Head", ["GGG",
                        "G#G",
                        "GGG"], 0.26, 3.02, glow=A)
    HG = sculpt(p, p.glowp("Head", A), studs="")
    for s in p.sides():                                                                      # crackle on the tufts
        for a, b in (((0.45, -0.13, 3.86), (0.52, -0.1, 3.98)), ((0.52, -0.1, 3.98), (0.48, -0.08, 4.04)),
                     ((0.48, -0.08, 4.04), (0.56, -0.05, 4.16))):
            HG.cap(a, b, 0.05, 0.05, "A")
    # wings: folded along the flanks, coverts, secondaries and long primaries crossing over the tail
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.66, 0.1, 2.3))
        w = sculpt(p, W)
        w.ell((0.68, 0.22, 1.75), (0.17, 0.46, 0.7), "P", rot=(-18, 0, 0))                    # folded wing
        w.cap((0.64, 0.38, 1.3), (0.52, 0.78, 0.55), 0.24, 0.1, "P", flat=(0.55, 1, 1))        # primaries
        w.paint(s_ell((0.7, 0.1, 2.05), (0.3, 0.4, 0.3)), "P2")                               # lesser coverts
        w.paint(s_fn((0, -1, 0.3), (1.5, 1.5, 1.9),
                     lambda X, Y, Z: np.mod(Z + 0.4 * Y, 0.26) < 0.07), "D", only="P")       # feather rows
        WG = sculpt(p, p.glowp(nm, A), studs="")
        WG.cap((0.54, 0.74, 0.62), (0.5, 0.84, 0.5), 0.06, 0.05, "A")                          # glowing wingtip
    # tail: short barred fan under the wingtips
    T_ = p.part("Tail", motion="fan", pivot=(0, 0.62, 0.85))
    t = sculpt(p, T_)
    t.cap((0, 0.6, 0.9), (0, 0.98, 0.42), 0.24, 0.22, "P", flat=(1, 0.45, 1))
    t.paint(s_fn((-1, 0, 0), (1, 2, 1), lambda X, Y, Z: np.mod(Z, 0.18) < 0.06), "D")
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    TG.cap((-0.16, 0.97, 0.42), (0.16, 0.97, 0.42), 0.07, 0.07, "A")                            # glowing tail edge
    return tidy(p)


@species
def LightningGriffin():
    """Griffin: golden-eagle front, lion hindquarters (Blueprint row LightningGriffin; REF-124/125 for colours only).
    Proportions built to (design units): lion trunk 2.6 long (chest y -1.3 to rump y +1.3), shoulder height 2.1,
    chest 0.6 deep, tucked loins; feathered eagle neck rising forward to a head 0.95 long (skull plus a hooked beak
    0.45 long, a third of it the hook), brow ridge over a small side-forward eye; eagle forelegs: feathered thigh,
    bare scaled tarsus, three toes forward and one back with long dark talons; lion hind legs with stifle and hock;
    half-raised bird wings from the shoulders: arm, coverts, a row of secondaries, fanned primaries 1.9 long;
    lion tail 1.4 long with a dark tuft."""
    A = (200, 244, 255)                      # crackling white-cyan neon (PetsConfig Accent is white), as Day 4
    p = new_pet("LightningGriffin", pitch=0.09, head=(236, 242, 255), gold=(255, 205, 60), sky=(140, 205, 255),
                claw=(38, 38, 48), pclaw=(236, 236, 228), D=(30, 80, 190), P2=(96, 172, 255), eye=(16, 22, 50))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.ell((0, -0.85, 1.98), (0.5, 0.6, 0.56), "head")                                        # feathered eagle chest
    v.cap((0, -0.6, 2.0), (0, 1.0, 1.9), 0.46, 0.4, "P")                                     # lion trunk
    v.ell((0, 1.05, 1.9), (0.43, 0.48, 0.42), "P")                                           # hips
    v.cap((0, -1.0, 2.15), (0, -1.55, 2.82), 0.33, 0.24, "head")                             # feathered neck
    v.paint(s_ell((0, -0.2, 2.35), (0.6, 0.62, 0.35)), "head", only="P")                     # feathers onto the back
    v.paint(s_ell((0, -0.3, 2.0), (0.55, 0.3, 0.6)), "sky", only="head")                     # blue-grey feather fringe
    v.paint(s_ell((0, 0.35, 1.45), (0.4, 0.9, 0.2)), "P2")                                   # pale lion belly
    v.box((0, 0.35, 2.36), (0.36, 0.36, 0.05), "gold", stud=True)                            # small gold saddle
    v.box((0, -1.42, 2.05), (0.1, 0.04, 0.11), "gold", rnd=0.03, taper=(1.6, 1))            # gold chest crest
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp([".G.", "GGG", ".G."], 0, 2.08, pal={"G": "A"}, into=BG)                          # crest gem
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.36, -0.98, 1.8), (0.37, -0.88, 1.02)], [0.22, 0.15], "head")   # feathered eagle thigh
        fl.cap((0.37, -0.88, 1.05), (0.37, -0.98, 0.14), 0.09, 0.08, "gold")                   # scaled tarsus
        for dx, dy in ((-0.13, -0.3), (0.0, -0.36), (0.13, -0.3)):
            fl.cap((0.37, -0.98, 0.09), (0.37 + dx, -0.98 + dy, 0.07), 0.065, 0.055, "gold")   # toes forward
            fl.part.spike((0.37 + dx * 1.05, -0.98 + dy - 0.02, 0.08), (0.37 + dx * 1.15, -0.98 + dy - 0.16, 0.0), 0.06,
                          pal="claw")                                                          # talons
        fl.cap((0.37, -0.95, 0.09), (0.37, -0.72, 0.07), 0.06, 0.05, "gold")                   # hind toe
        fl.part.spike((0.37, -0.7, 0.08), (0.37, -0.58, 0.0), 0.06, pal="claw")
        hu, hl = leg2(p, s, "H", [(0.42, 1.05, 1.78), (0.42, 0.76, 1.0)], [0.33, 0.18], "P")   # lion thigh
        hl.cap((0.42, 0.76, 1.0), (0.4, 1.2, 0.5), 0.16, 0.11, "P")                            # gaskin
        hl.cap((0.4, 1.2, 0.5), (0.39, 1.1, 0.12), 0.1, 0.09, "P")                             # hock to paw
        hl.ell((0.39, 1.0, 0.09), (0.15, 0.21, 0.09), "P")                                     # lion paw
        hl.paint(s_ell((0.39, 1.0, 0.09), (0.2, 0.25, 0.1)), "D")                              # dark paw
        hl.cut(s_box((0.43, 0.8, 0.09), (0.014, 0.06, 0.12)))
        hl.cut(s_box((0.35, 0.8, 0.09), (0.014, 0.06, 0.12)))
        for dx in (-0.07, 0.0, 0.07):
            hl.part.spike((0.39 + dx, 0.81, 0.06), (0.39 + dx, 0.72, 0.02), 0.045, pal="pclaw")
    H = p.part("Head", motion="nod", pivot=(0, -1.5, 2.78))
    h = sculpt(p, H)
    h.ell((0, -1.82, 3.04), (0.27, 0.36, 0.28), "P")                                         # skull
    h.paint(s_ell((0, -1.9, 2.86), (0.3, 0.34, 0.14)), "head")                               # white cheeks and throat
    h.cap((0, -2.06, 3.0), (0, -2.44, 2.9), 0.15, 0.08, "gold")                              # upper beak
    h.cap((0, -2.44, 2.92), (0, -2.47, 2.72), 0.075, 0.03, "gold")                           # hook
    h.cap((0, -2.06, 2.86), (0, -2.32, 2.82), 0.08, 0.05, "gold")                            # lower beak
    h.cap((0, -2.08, 2.94), (0, -2.32, 2.86), 0.04, 0.04, "claw")                            # gape line
    for s in p.sides():
        h.box((0.16, -2.04, 3.16), (0.11, 0.08, 0.035), "D", rot=(0, -14, 0))                 # brow ridge
        for k, (y, z) in enumerate(((-1.62, 3.2), (-1.5, 3.08))):
            h.cap((0.12, y, z), (0.16, y + 0.32, z + 0.06 - 0.08 * k), 0.06, 0.03, "P")         # nape crest feathers
    face_on(p, "Head", ["GG",
                        "#G"], 0.17, 3.08, glow=A)
    HG = sculpt(p, p.glowp("Head", A), studs="")
    HG.cap((0, -1.45, 3.26), (0, -1.2, 3.34), 0.05, 0.04, "A")                                 # crackle on the crest
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.42, -0.55, 2.3))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        sh, wr = (0.36, -0.55, 2.3), (1.15, -0.1, 3.15)
        w.cap(sh, wr, 0.2, 0.12, "P")                                                          # arm
        w.ell((0.75, -0.25, 2.72), (0.34, 0.28, 0.2), "P", rot=(0, -48, 0))                    # coverts
        prev = None
        for k in range(6):                                                                     # secondaries
            t = 0.2 + 0.14 * k
            a = tuple(sh[i] + (wr[i] - sh[i]) * t for i in range(3))
            e = (a[0] + 0.05, a[1] + 0.85, a[2] - 0.32)
            if prev is not None:
                w.add(s_tri(prev[0], prev[1], e, 0.08), "sky")
                w.add(s_tri(prev[0], a, e, 0.08), "sky")
            w.cap(a, e, 0.09, 0.07, "P2")
            prev = (a, e)
        fan(p, w, WG, wr, [(a, Ln, 0.13) for a, Ln in ((-62, 1.55), (-48, 1.85), (-34, 1.95), (-20, 1.85),
                                                       (-6, 1.6), (8, 1.3))], "P2", flat=(1, 1, 1),
            yaw=58, tip=0.3, rb=0.6, gr=0.7, web="sky")                                        # primaries
        w.cap((0.4, -0.62, 2.42), (1.15, -0.18, 3.28), 0.07, 0.05, "gold")                     # gold leading edge
        gcap(w, WG, (0.7, -0.45, 2.8), (1.12, -0.2, 3.3), 0.05, 0.04, "A")                     # neon trim
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.35, 1.98))
    t = sculpt(p, T_)
    t.cap((0, 1.3, 2.0), (0, 1.95, 1.45), 0.1, 0.08, "P")
    t.cap((0, 1.95, 1.45), (0, 2.45, 1.55), 0.08, 0.075, "P")
    t.cap((0, 2.45, 1.55), (0, 2.62, 1.9), 0.075, 0.07, "P")
    t.paint(s_fn((-1, 1.4, 1.6), (1, 1.65, 2.0), lambda X, Y, Z: (Y > 1.5) & (Y < 1.6)), "gold")   # tail band
    t.ell((0, 2.66, 2.02), (0.16, 0.17, 0.2), "D")                                           # tuft
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    for a, b in (((0, 2.68, 2.18), (0.07, 2.7, 2.3)), ((0.07, 2.7, 2.3), (-0.02, 2.72, 2.38)),
                 ((-0.02, 2.72, 2.38), (0.05, 2.74, 2.52))):
        gcap(t, TG, a, b, 0.055, 0.05, "A")                                                    # lightning tip
    return tidy(p)


@species
def StormDragon():
    """Western dragon on four legs (Blueprint row StormDragon; REF-126/127 for colours and signature features).
    Proportions built to (design units): trunk 2.4 long (chest y -1.1 to hips y +1.3), shoulder height 2.0, deep
    chest, waist, hips as wide as the shoulders; neck 1.7 long arching up and forward; head 1.0 long (a third of the
    trunk) with a reptile skull, brow ridges, nostrils at the snout tip, a jaw line, horns growing back from the
    skull; forelegs with elbow and wrist, hind legs with stifle and hock, three clawed toes forward; wing arms from
    the shoulders, membrane fingers sweeping back; tail 3.6 long tapering to a spear tip."""
    A = SPEC["StormDragon"][5]
    p = new_pet("StormDragon", pitch=0.1, P2=(36, 170, 200), mem=(44, 112, 214), slate=(62, 72, 92),
                claw=(236, 236, 228), gum=(96, 30, 62), eye=(40, 24, 20))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    v.ell((0, -0.72, 1.98), (0.68, 0.66, 0.68), "P")                                         # deep chest
    v.cap((0, -0.6, 2.0), (0, 1.0, 1.95), 0.62, 0.54, "P")                                   # trunk
    v.ell((0, 1.12, 1.98), (0.58, 0.58, 0.54), "P")                                          # hips
    v.cap((0, -0.9, 2.3), (0, -1.48, 3.05), 0.46, 0.36, "P")                                 # lower neck
    legs = []
    for s in p.sides():
        z0 = 0.32                                                                            # feet level (short, heavy legs)
        fu, fl = leg2(p, s, "F", [(0.52, -0.82, 1.95), (0.58, -0.56, 1.2)], [0.33, 0.22], "P")  # upper arm
        fu.paint(s_ell((0.58, -0.56, 1.2), 0.21), "P2")                                        # elbow and forearm in teal
        fl.cap((0.58, -0.56, 1.2), (0.58, -0.8, z0 + 0.24), 0.21, 0.16, "P2")
        fl.cap((0.58, -0.8, z0 + 0.24), (0.58, -1.0, z0 + 0.12), 0.16, 0.14, "P2")             # wrist to foot
        hu, hl = leg2(p, s, "H", [(0.56, 1.12, 2.0), (0.6, 0.8, 1.15)], [0.44, 0.26], "P")     # thigh
        hu.paint(s_ell((0.6, 0.8, 1.15), 0.24), "P2")                                          # stifle and shank
        hl.cap((0.6, 0.8, 1.15), (0.6, 1.24, z0 + 0.42), 0.24, 0.17, "P2")
        hl.cap((0.6, 1.24, z0 + 0.42), (0.6, 1.1, z0 + 0.12), 0.16, 0.15, "P2")                # hock to foot
        legs += [fu, fl, hu, hl]
        for fy, fx, lo in ((-1.02, 0.58, fl), (1.08, 0.6, hl)):
            for dx in (-0.15, 0.0, 0.15):
                lo.cap((fx, fy + 0.05, z0 + 0.1), (fx + dx, fy - 0.32, z0 + 0.08), 0.1, 0.08, "slate")   # toes
                lo.part.spike((fx + dx, fy - 0.34, z0 + 0.09), (fx + dx * 1.1, fy - 0.5, z0 + 0.01), 0.08, pal="claw")
        v.box((0.5, -0.7, 2.5), (0.3, 0.34, 0.08), "slate", rnd=0.05, rot=(0, -28, 0))          # shoulder plate
    for q in [v] + legs:
        q.paint(s_ell((0, -0.3, 1.45), (0.4, 1.5, 0.3)), "S")                                # belly scutes
        q.paint(s_cap((0, -0.9, 2.1), (0, -1.6, 2.9), 0.3), "S", only="P")                   # throat scutes
        for k in range(14):                                                                  # scute seams
            y = -1.3 + 0.2 * k
            q.paint(s_fn((-1, y - 0.03, 0.8), (1, y + 0.03, 3.2),
                         lambda X, Y, Z, y=y: np.abs(Y - y + 0.4 * (Z - 1.5)) < 0.03), "P2", only="S")
    v.paint(s_cap((0, -0.8, 2.6), (0, 1.2, 2.45), 0.2), "P2", only="P")                      # darker dorsal stripe
    v.box((0, 0.3, 2.5), (0.4, 0.4, 0.05), "slate", rnd=0.03, stud=True)                     # studded back plate
    BG = p.glowp("Body", A)
    for y, z, h in ((-1.25, 2.95, 0.26), (-0.95, 2.72, 0.3), (-0.55, 2.66, 0.34), (-0.12, 2.6, 0.34),
                    (0.75, 2.5, 0.3), (1.15, 2.48, 0.26)):
        BG.spike((0, y, z - 0.12), (0, y + 0.16, z + h), 0.16, 0.22, pal="A")                  # lightning spines
    # head: upper neck, reptile skull, brow ridges, snout with nostrils, horns from the skull, jaw with fangs
    H = p.part("Head", motion="nod", pivot=(0, -1.45, 2.98))
    h = sculpt(p, H)
    h.cap((0, -1.4, 2.95), (0, -1.9, 3.62), 0.36, 0.28, "P")                                 # upper neck
    h.paint(s_cap((0, -1.55, 2.95), (0, -2.0, 3.5), 0.18), "S")                              # throat scutes
    h.ell((0, -2.05, 3.78), (0.33, 0.38, 0.28), "P")                                         # skull
    h.box((0, -2.52, 3.7), (0.18, 0.32, 0.12), "P", rnd=0.07, taper=(0.9, 1))                # snout
    h.box((0, -2.45, 3.83), (0.07, 0.3, 0.03), "P2")                                         # snout ridge
    h.box((0, -2.42, 3.56), (0.14, 0.26, 0.04), "gum")                                       # mouth inside
    for s in p.sides():
        h.box((0.16, -2.25, 3.92), (0.12, 0.1, 0.04), "S", rot=(0, -18, 0))                   # brow ridge
        h.cap((0.17, -1.98, 3.95), (0.3, -1.62, 4.28), 0.12, 0.08, "S")                        # horn
        h.cap((0.3, -1.62, 4.28), (0.36, -1.2, 4.36), 0.08, 0.045, "S")
        h.cap((0.24, -1.95, 3.75), (0.36, -1.68, 3.82), 0.05, 0.03, "S")                       # cheek horn
        for k in range(3):
            h.cap((0.2, -1.9 + 0.16 * k, 3.6 - 0.1 * k), (0.34, -1.78 + 0.16 * k, 3.5 - 0.1 * k), 0.05, 0.035, "P2")  # frill
    h.stamp(["s.s"], 0, 3.74, pal={"s": "slate"}, skip=-2.84)                                # nostrils
    face_on(p, "Head", ["GG",
                        "#G"], 0.17, 3.86, glow=A)
    Fc = p.face("Head")
    p.teeth(Fc, -0.15, 0.15, 4, -2.76, 3.58, 0.09)                                          # upper fangs
    for s in p.sides():
        p.teeth(Fc, 0.12, 0.17, 1, -2.66, 3.58, 0.13)                                        # canines
    HG = p.glowp("Head", A)
    HG.ring(0.22, 0.29, 0.05, (0, -1.95, 4.48), pal="A", sides=10)                            # floating crown
    for i in range(5):
        a = math.radians(90 + 72 * i)
        HG.spike((0.26 * math.cos(a), -1.95 + 0.26 * math.sin(a), 4.48), (0.28 * math.cos(a),
                 -1.95 + 0.28 * math.sin(a), 4.72), 0.08, pal="A")
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -2.0, 3.58))
    j = sculpt(p, J)
    j.cap((0, -1.98, 3.52), (0, -2.76, 3.5), 0.12, 0.1, "P", flat=(1.4, 1, 0.65))
    j.paint(s_cap((0, -1.98, 3.46), (0, -2.76, 3.44), 0.1, 0.08), "S")
    for s in p.sides():
        J.spike((0.14, -2.1, 3.46), (0.2, -1.92, 3.36), 0.06, pal="S")                        # chin spikes
    p.teeth(p.face("Jaw"), -0.12, 0.12, 3, -2.72, 3.52, 0.07, down=False)
    # wings from the shoulders: arm to the wrist, fingers sweeping back, membrane facets, gold veins
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.42, -0.55, 2.45))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        R0, Wr = (0.4, -0.55, 2.5), (1.65, -0.15, 4.15)
        tips = [(3.0, 0.5, 4.6), (3.35, 1.1, 3.35), (2.75, 1.6, 2.4), (1.7, 1.4, 2.1)]
        Bp = (0.5, 0.7, 2.35)
        pts = tips + [Bp]
        for i in range(len(pts) - 1):
            w.add(s_tri(Wr, pts[i], pts[i + 1], 0.09), ("mem", "P2")[i % 2])
        w.add(s_tri(R0, Wr, Bp, 0.09), "P2")
        for i in range(len(pts) - 1):                                                       # scalloped trailing edge
            a, b = pts[i], pts[i + 1]
            m = tuple((a[k] + b[k]) / 2 for k in range(3))
            c = tuple(m[k] + (m[k] - Wr[k]) * 0.05 for k in range(3))
            w.cut(s_ell(c, 0.38 if i < 3 else 0.28))
        w.cap(R0, Wr, 0.15, 0.1, "S")                                                         # wing arm
        for t in tips:
            w.cap(Wr, t, 0.08, 0.05, "slate")                                                 # finger spars
        W.spike((Wr[0], Wr[1], Wr[2] + 0.05), (Wr[0] + 0.1, Wr[1] - 0.05, Wr[2] + 0.4), 0.16, pal="S")   # wrist claw
        for t in tips[:3]:
            a = tuple(Wr[k] + (t[k] - Wr[k]) * 0.2 for k in range(3))
            b = tuple(Wr[k] + (t[k] - Wr[k]) * 0.85 for k in range(3))
            m = tuple((a[k] + b[k]) / 2 + (0.0, -0.1, 0.1)[k] for k in range(3))
            gcap(w, WG, (a[0], a[1] - 0.1, a[2]), m, 0.07, 0.07, "A")                          # zig-zag neon vein
            gcap(w, WG, m, (b[0], b[1] - 0.1, b[2]), 0.07, 0.05, "A")
    # tail: long, tapering, slate rings, glowing spines, steel spear tip
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.35, 1.98))
    t = sculpt(p, T_)
    pts = [(0, 1.3, 2.0), (0, 2.15, 1.55), (0, 2.95, 1.2), (0, 3.65, 1.08), (0, 4.25, 1.2)]
    rad = [0.48, 0.36, 0.25, 0.16, 0.09]
    for i in range(4):
        t.cap(pts[i], pts[i + 1], rad[i], rad[i + 1], "P")
    t.paint(s_fn((-1, 1.3, 0), (1, 4.8, 3), lambda X, Y, Z: Z < 2.1 - 0.42 * (Y - 1.3) + 0.0 * X - 0.0), "S",
            only="P")                                                                        # pale underside
    t.paint(s_fn((-1, 1.3, 0), (1, 4.8, 3), lambda X, Y, Z: Z < 1.95 - 0.5 * np.minimum(Y - 1.3, 2.2)
                 + 0.12 * np.maximum(Y - 3.5, 0)), "S", only="P")
    for y in (1.9, 2.55, 3.15, 3.75):
        t.paint(s_fn((-1, y - 0.05, 0), (1, y + 0.05, 3), lambda X, Y, Z, y=y: np.abs(Y - y) < 0.05), "slate")
    T_.spike((0, 4.18, 1.18), (0, 4.8, 1.42), 0.36, 0.14, pal="S")                            # spear tip
    TG = p.glowp("Tail", A)
    for y, z, hh in ((1.65, 2.18, 0.26), (2.3, 1.8, 0.22), (2.95, 1.48, 0.18), (3.6, 1.3, 0.14)):
        TG.spike((0, y, z - 0.08), (0, y + 0.14, z + hh), 0.12, 0.18, pal="A")
    return tidy(p)
