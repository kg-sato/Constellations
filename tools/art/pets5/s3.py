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
    """Blueprint row SparkWolf + References/D_V1_24_Pets/REF-120, REF-121: chunky prowling storm wolf, big head with
    jagged ice cheek tufts and yellow bolt marks, ice ruff and belly, jaw with fangs, bolt plates on hips and tail."""
    A = SPEC["SparkWolf"][5]
    p = new_pet("SparkWolf", pitch=0.1, D=(34, 96, 204), nose=(30, 34, 60), gum=(110, 40, 74), claw=(246, 246, 238),
                eye=(20, 30, 70))
    # legs: one trotting part, tapered limbs on wide paws with toes and claws
    L = p.part("Legs", motion="trot", pivot=(0, 0.05, 0.95))
    lg = sculpt(p, L)
    for s in p.sides():
        lg.cap((0.44, -0.72, 1.25), (0.46, -0.82, 0.28), 0.3, 0.23, "P")                       # foreleg
        lg.box((0.46, -0.92, 0.14), (0.29, 0.34, 0.14), "S", rnd=0.1)                            # ice paw
        lg.ell((0.5, 0.8, 1.15), (0.38, 0.52, 0.5), "P")                                     # thigh
        lg.cap((0.52, 0.94, 0.85), (0.5, 0.86, 0.28), 0.26, 0.21, "P")                           # shin
        lg.box((0.5, 0.78, 0.14), (0.28, 0.32, 0.14), "S", rnd=0.1)                             # hind paw
        for dx in (-0.09, 0.09):
            lg.cut(s_box((0.46 + dx, -1.26, 0.13), (0.025, 0.08, 0.2)))                         # toe notches
            lg.cut(s_box((0.5 + dx, 0.46, 0.13), (0.025, 0.08, 0.2)))
        lg.paint(s_fn((-2, -1.3, 0.3), (2, 1.3, 0.42), lambda X, Y, Z: (Z > 0.3) & (Z < 0.4)), "D")   # dark socks
        for dx in (-0.17, 0.0, 0.17):
            L.spike((0.46 + dx, -1.24, 0.08), (0.46 + dx, -1.4, 0.03), 0.08, pal="claw")       # claws
            L.spike((0.5 + dx, 0.44, 0.08), (0.5 + dx, 0.3, 0.03), 0.08, pal="claw")
    # body: lowered heavy shoulders, lean hips, ice belly and chest ruff, stud ridge on the back
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.cap((0, -0.55, 1.5), (0, 0.85, 1.35), 0.7, 0.55, "P", flat=(0.95, 1, 0.92))           # torso
    v.ell((0, -0.6, 1.62), (0.8, 0.68, 0.72), "P")                                          # shoulder hump
    v.paint(s_ell((0, 0.0, 0.9), (0.5, 1.2, 0.36)), "S")                                     # ice underbelly
    v.ell((0, -1.1, 1.32), (0.62, 0.38, 0.6), "S")                                           # chest ruff
    for x, z, l in ((0.0, 0.9, 0.42), (-0.26, 1.0, 0.34), (0.26, 1.0, 0.34)):
        v.cap((x, -1.18, z + 0.2), (x * 1.3, -1.3, z - l * 0.5), 0.2, 0.04, "S")           # ruff points
    v.box((0, 0.25, 2.0), (0.42, 0.62, 0.08), "D", rnd=0.04, stud=True)                       # stud back ridge
    for i, (y, z, h) in enumerate(((-1.0, 2.2, 0.4), (-0.7, 2.26, 0.44), (-0.4, 2.2, 0.34))):
        v.cap((0, y, z - 0.1), (0, y + 0.22, z + h), 0.13, 0.03, "D", flat=(0.6, 1, 1))         # spiky fur crest
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp_sides(BOLT, 0.36, 1.45, pal={"G": "A"}, into=BG)                                 # hip bolt plates
    # head: big skull, light muzzle, brows, tall ears, jagged ice cheek tufts
    H = p.part("Head", motion="nod", pivot=(0, -1.0, 1.75))
    h = sculpt(p, H)
    h.ell((0, -1.42, 2.16), (0.66, 0.58, 0.56), "P")                                         # skull
    h.box((0, -1.5, 1.92), (0.62, 0.5, 0.3), "P", rnd=0.24)                                  # broad cheeks
    h.box((0, -2.02, 1.84), (0.32, 0.36, 0.2), "S", rnd=0.12)                                # muzzle
    h.cap((0, -1.6, 2.3), (0, -2.12, 2.04), 0.18, 0.12, "P")                                   # blue nose bridge
    h.box((0, -2.36, 1.98), (0.17, 0.08, 0.1), "nose", rnd=0.03)                            # nose
    h.box((0, -1.95, 1.58), (0.24, 0.3, 0.07), "gum")                                        # mouth inside
    for s in p.sides():
        h.box((0.3, -1.86, 2.38), (0.24, 0.08, 0.06), "D", rot=(0, -20, 0))                  # angry brow
        h.cap((0.36, -1.28, 2.45), (0.5, -1.22, 3.05), 0.22, 0.04, "P", flat=(1, 0.5, 1))   # tall ear
        h.paint(s_cap((0.36, -1.4, 2.5), (0.48, -1.4, 2.9), 0.12, 0.03), "S")              # inner ear
        for (a, b, ra) in (((0.5, -1.45, 2.02), (0.98, -1.2, 2.2), 0.2),
                           ((0.52, -1.45, 1.84), (1.04, -1.2, 1.74), 0.2),
                           ((0.5, -1.45, 1.66), (0.86, -1.2, 1.4), 0.17)):
            h.cap(a, b, ra, 0.05, "S")                                                          # jagged cheek tufts
    HG = sculpt(p, p.glowp("Head", A), studs="")
    h.stamp_sides(["..GG", ".GG.", "GGGG", "..G.", ".G.."], -1.55, 1.9, pal={"G": "A"}, into=HG)   # cheek bolts
    face_on(p, "Head", ["###..",
                        "GGG##",
                        "GG#G#",
                        ".GGG."], 0.33, 2.18, glow=A)
    Fc = p.face("Head")
    p.teeth(Fc, -0.24, 0.24, 4, -2.34, 1.66, 0.15)                                          # upper fangs
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.5, 1.6))
    j = sculpt(p, J)
    j.box((0, -1.92, 1.44), (0.27, 0.42, 0.1), "S", rnd=0.06)
    j.paint(s_box((0, -1.92, 1.53), (0.19, 0.34, 0.03)), "gum")
    p.teeth(p.face("Jaw"), -0.2, 0.2, 3, -2.26, 1.5, 0.12, down=False)
    # tail: thick brush swept up, ice tip, bolt plate
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.1, 1.55))
    t = sculpt(p, T_)
    t.cap((0, 1.0, 1.5), (0, 1.75, 2.05), 0.2, 0.3, "P")
    t.cap((0, 1.75, 2.05), (0, 2.1, 2.7), 0.3, 0.06, "P")
    t.paint(s_ell((0, 2.05, 2.55), (0.4, 0.3, 0.3)), "S")
    for y, z in ((1.45, 2.05), (1.8, 2.35)):
        t.cap((0, y, z), (0, y - 0.05, z + 0.32), 0.1, 0.03, "D", flat=(0.6, 1, 1))           # tail spikes
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    t.stamp_sides([".GG", "GG.", "GGG", ".G.", "G.."], 1.6, 1.95, pal={"G": "A"}, into=TG)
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


def fan(p, v, g, root, feathers, pal, gpal="A", flat=(1, 0.4, 1), tip=0.26, plane="xz", yaw=0.0, rb=0.45, gr=0.62):
    """a fan of flat tapered feathers from root: feathers = [(angle deg below the +x axis, length, root radius)];
    the last `tip` of each feather goes to the glow sculpt g (None = no glow). plane "xz" = a spread wing,
    "yz" = a tail fan pointing back (+y); yaw (deg) swings an "xz" fan back toward +y"""
    def pt(a, k):
        c, sn = math.cos(math.radians(a)), -math.sin(math.radians(a))
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        d = (c * cy, c * sy, sn) if plane == "xz" else (0, c, sn)
        return (root[0] + d[0] * k, root[1] + d[1] * k, root[2] + d[2] * k)
    for a, L, r in feathers:
        v.cap(pt(a, 0.15), pt(a, L), r, r * rb, pal, flat=flat)
    for a, L, r in feathers if g is not None else ():                # tips after every feather: no overdraw
        gcap(v, g, pt(a, L - tip), pt(a, L + 0.1), r * gr, r * gr * 0.6, gpal,
             flat=(flat[0], max(flat[1], 0.75), flat[2]))                 # thick enough to raster without holes


@species
def ThunderOwl():
    """Blueprint row ThunderOwl + References/D_V1_24_Pets/REF-122, REF-123: stout navy sentinel owl, big gold-ringed
    goggle eyes with cyan glow, glowing lightning-antler ear tufts, gold chest shield with chevrons, layered wings and
    tail fan with cyan tips, gold talons."""
    A = SPEC["ThunderOwl"][5]
    p = new_pet("ThunderOwl", pitch=0.11, P2=(74, 100, 182), P3=(100, 134, 220), talon=(240, 176, 40), claw=(250, 248, 240),
                eye=(16, 22, 50), gold=(255, 200, 60))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    v.ell((0, 0.05, 1.28), (1.0, 0.9, 1.0), "P")                                             # barrel body
    v.box((0, -0.76, 1.28), (0.5, 0.11, 0.5), "S", rnd=0.1, taper=(1.55, 1))                # gold chest shield
    v.stamp(["P.......P",
             ".PP...PP.",
             "...PPP...",
             ".........",
             "P.......P",
             ".PP...PP.",
             "...PPP..."], 0, 1.24, pal={"P": "P2"})                                         # chevron feathers
    for s in p.sides():
        v.cap((0.42, -0.1, 0.55), (0.42, -0.25, 0.16), 0.18, 0.14, "talon")                    # short leg
        for dx in (-0.16, 0.0, 0.16):
            v.cap((0.42, -0.3, 0.12), (0.42 + dx * 1.3, -0.72, 0.1), 0.11, 0.08, "talon")      # toes
            B.spike((0.42 + dx * 1.3, -0.74, 0.1), (0.42 + dx * 1.4, -0.92, 0.02), 0.08, pal="claw")
    v.stamp(["P.........P",
             ".PP.....PP.",
             "...PPPPP...",
             "...........",
             "P.........P",
             ".PP.....PP.",
             "...PPPPP...",
             "...........",
             ".P.......P.",
             "..PP...PP..",
             "....PPP...."], 0, 1.3, pal={"P": "P3"}, side="back")                          # back chevrons                                                                     # back chevron
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp(["..G..", ".GGG.", "GGGGG", ".GGG.", "..G.."], 0, 1.62, pal={"G": "A"}, into=BG)   # shield gem
    # head: broad rounded block with a facial disc, gold goggles, hooked beak, antler ear tufts
    H = p.part("Head", motion="nod", pivot=(0, 0.0, 2.0))
    h = sculpt(p, H)
    h.box((0, 0.0, 2.68), (1.02, 0.84, 0.76), "P", rnd=0.55)
    h.paint(s_ell((0, -0.85, 2.62), (0.95, 0.3, 0.62)), "P2")                                 # facial disc
    h.box((0, 0.08, 3.44), (0.46, 0.46, 0.05), "P2", stud=True)                              # flat studded crown
    for s in p.sides():
        h.cap((0.58, -0.05, 3.2), (0.82, -0.1, 3.7), 0.24, 0.1, "P")                           # ear tuft base
        h.box((0.44, -0.82, 3.08), (0.42, 0.1, 0.07), "S", rot=(0, -14, 0))                    # gold brow
        h.cap((0.95, -0.4, 2.4), (1.12, -0.2, 2.05), 0.2, 0.06, "P2", flat=(0.6, 1, 1))         # cheek ruff
    h.cap((0, -0.84, 2.5), (0, -1.06, 2.14), 0.17, 0.06, "S")                                # hooked beak
    face_on(p, "Head", ["..gggg..",
                        ".gGGGGg.",
                        "gGG##GGg",
                        "gG#W##Gg",
                        "gG####Gg",
                        "gGG##GGg",
                        ".gGGGGg.",
                        "..gggg.."], 0.46, 2.66, pal={"g": "gold"}, glow=A)
    HG = sculpt(p, p.glowp("Head", A), studs="")
    for s in p.sides():                                                                      # lightning antlers
        for a, b, r in (((0.8, -0.1, 3.6), (1.0, -0.12, 3.95), 0.1), ((1.0, -0.12, 3.95), (0.88, -0.12, 4.1), 0.09),
                        ((0.88, -0.12, 4.1), (1.2, -0.14, 4.55), 0.08), ((0.98, -0.12, 3.92), (1.35, -0.14, 4.05), 0.07)):
            gcap(h, HG, a, b, r, r * 0.8, "A")
    # wings: coverts and a fan of flat primaries with cyan tips
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.9, 0.2, 2.0))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        fan(p, w, WG, (0.86, 0.25, 2.0), [(a, L, 0.25) for a, L in ((-14, 1.5), (0, 1.66), (14, 1.72), (28, 1.66),
                                                                    (42, 1.54), (56, 1.36), (70, 1.14))], "P",
            flat=(1, 0.45, 1), tip=0.22)
        w.ell((1.12, 0.2, 1.86), (0.52, 0.2, 0.44), "P2", rot=(0, 22, 0))                     # coverts
        w.cap((0.82, 0.15, 2.12), (1.7, 0.15, 1.98), 0.13, 0.1, "S", flat=(1, 0.8, 1))         # gold covert bar
    # tail: three flared blades
    T_ = p.part("Tail", motion="fan", pivot=(0, 0.75, 0.75))
    t = sculpt(p, T_)
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    for yaw in (-28, 0, 28):
        dx, dy = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        a, b = (0.1 * dx, 0.75, 0.75), (0.95 * dx, 0.75 + 0.95 * dy, 0.28)
        t.cap(a, b, 0.2, 0.12, "P", flat=(1, 1, 0.45))
        gcap(t, TG, (a[0] + (b[0] - a[0]) * 0.8, a[1] + (b[1] - a[1]) * 0.8, a[2] + (b[2] - a[2]) * 0.8),
               (b[0] + 0.06 * dx, b[1] + 0.06 * dy, b[2] - 0.03), 0.12, 0.07, "A", flat=(1, 1, 0.45))
    return tidy(p)


@species
def LightningGriffin():
    """Blueprint row LightningGriffin + References/D_V1_24_Pets/REF-124, REF-125: eagle head (blue crown, white face and
    bib) with a hooked gold beak and feathered crest, gold taloned forelegs, blue lion hindquarters with clawed paws,
    raised layered sky-blue wings with gold leading edges and crackling white-cyan tips, tufted lightning tail."""
    A = (200, 244, 255)                      # crackling white-cyan neon (PetsConfig Accent is white), as Day 4
    p = new_pet("LightningGriffin", pitch=0.1, head=(236, 242, 255), gold=(255, 205, 60), sky=(140, 205, 255),
                claw=(250, 248, 240), D=(36, 92, 200), eye=(18, 30, 72))
    L = p.part("Legs", motion="trot", pivot=(0, 0.1, 1.2))
    lg = sculpt(p, L)
    for s in p.sides():
        lg.cap((0.44, -0.92, 1.5), (0.46, -1.02, 0.95), 0.27, 0.2, "head")                     # feathered knee
        lg.cap((0.46, -1.02, 1.0), (0.46, -1.06, 0.2), 0.17, 0.14, "gold")                      # scaly eagle shin
        for dx in (-0.15, 0.0, 0.15):
            lg.cap((0.46, -1.06, 0.12), (0.46 + dx * 1.4, -1.42, 0.09), 0.1, 0.08, "gold")       # toes
            L.spike((0.46 + dx * 1.5, -1.44, 0.09), (0.46 + dx * 1.6, -1.62, 0.02), 0.08, pal="claw")
        lg.cap((0.46, -0.98, 0.12), (0.46, -0.72, 0.1), 0.09, 0.07, "gold")                    # back toe
        lg.ell((0.52, 0.95, 1.5), (0.4, 0.6, 0.6), "P")                                          # lion haunch
        lg.cap((0.54, 1.12, 1.1), (0.54, 1.02, 0.28), 0.27, 0.21, "P")                          # hind shin
        lg.box((0.54, 0.9, 0.14), (0.28, 0.34, 0.14), "D", rnd=0.1)                             # hind paw
        for dx in (-0.09, 0.09):
            lg.cut(s_box((0.54 + dx, 0.56, 0.14), (0.025, 0.08, 0.2)))                          # toe notches
        for dx in (-0.17, 0.0, 0.17):
            L.spike((0.54 + dx, 0.58, 0.08), (0.54 + dx, 0.42, 0.03), 0.08, pal="claw")
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.cap((0, -0.65, 1.85), (0, 0.95, 1.7), 0.74, 0.64, "P", flat=(0.88, 1, 0.9))           # lion torso
    v.paint(s_ell((0, 0.2, 1.1), (0.55, 1.3, 0.3)), "sky")                                   # pale belly
    v.ell((0, -1.08, 2.0), (0.62, 0.48, 0.72), "head")                                       # white eagle bib
    for x, l in ((0.0, 0.5), (-0.3, 0.38), (0.3, 0.38)):
        v.cap((x, -1.25, 1.6), (x * 1.25, -1.36, 1.6 - l), 0.2, 0.04, "head")                  # bib feather points
    v.box((0, -1.5, 2.1), (0.32, 0.06, 0.28), "gold", rnd=0.04, taper=(1.6, 1))              # gold chest crest
    v.box((0, 0.35, 2.42), (0.44, 0.52, 0.06), "gold", rnd=0.04, stud=True)                  # gold saddle
    v.paint(s_box((0, 0.35, 2.36), (0.58, 0.66, 0.08)), "D", only="P")                       # saddle cloth rim
    BG = sculpt(p, p.glowp("Body", A), studs="")
    v.stamp(["..G..", ".GGG.", "GGGGG", ".GGG.", "..G.."], 0, 2.12, pal={"G": "A"}, into=BG)   # crest gem
    v.stamp_sides(BOLT, 0.95, 1.75, pal={"G": "D"})                                          # haunch bolt stripe
    H = p.part("Head", motion="nod", pivot=(0, -1.2, 2.45))
    h = sculpt(p, H)
    h.ell((0, -1.58, 2.95), (0.56, 0.6, 0.56), "P")                                          # eagle head
    h.paint(s_ell((0, -1.9, 2.7), (0.6, 0.45, 0.4)), "head")                                 # white cheeks
    h.cap((0, -1.95, 2.88), (0, -2.42, 2.66), 0.24, 0.12, "gold")                            # hooked beak
    h.cap((0, -2.4, 2.68), (0, -2.44, 2.42), 0.12, 0.05, "gold")                             # hook
    h.cap((0, -1.98, 2.62), (0, -2.26, 2.56), 0.12, 0.06, "gold")                            # lower beak
    for s in p.sides():
        h.box((0.26, -2.02, 3.16), (0.24, 0.08, 0.06), "D", rot=(0, -22, 0))                  # fierce brow
    for x, z, a in ((0.0, 3.45, 3.95), (0.2, 3.38, 3.75), (-0.2, 3.38, 3.75)):
        h.cap((x, -1.5, z), (x * 1.6, -0.95, a), 0.15, 0.05, "P")                              # feathered crest
    face_on(p, "Head", ["###..",
                        "GGG##",
                        "GG#G#",
                        ".GGG."], 0.27, 3.0, glow=A)
    HG = sculpt(p, p.glowp("Head", A), studs="")
    gcap(h, HG, (0, -0.98, 3.92), (0, -0.82, 4.1), 0.08, 0.06, "A")                                 # crackling crest tip
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.6, -0.25, 2.5))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        root = (0.55, -0.2, 2.5)
        fan(p, w, WG, root, [(a, Ln, 0.27) for a, Ln in ((-68, 2.4), (-56, 2.35), (-44, 2.2), (-32, 2.0), (-20, 1.75),
                                                           (-8, 1.45), (4, 1.15))], "sky", flat=(1, 0.42, 1), tip=0.34,
            yaw=24, rb=0.7, gr=0.62)
        fan(p, w, None, (0.6, -0.26, 2.55), [(a, Ln, 0.24) for a, Ln in ((-62, 1.45), (-46, 1.5), (-30, 1.4),
                                                                         (-14, 1.2), (2, 0.95))], "P",
            flat=(1, 0.42, 1), yaw=24, rb=0.7)                                                       # blue coverts
        c, sn = math.cos(math.radians(-68)), math.sin(math.radians(68))
        cy, sy = math.cos(math.radians(24)), math.sin(math.radians(24))
        tipp = (root[0] + 2.3 * c * cy, root[1] + 2.3 * c * sy - 0.06, root[2] + 2.3 * sn)
        w.cap((0.55, -0.28, 2.55), tipp, 0.13, 0.08, "gold")                                   # gold leading edge
        gcap(w, WG, (root[0] + 1.0 * c * cy, root[1] + 1.0 * c * sy - 0.14, root[2] + 1.0 * sn),
               (tipp[0], tipp[1] - 0.08, tipp[2]), 0.06, 0.05, "A")                             # neon edge trim
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.45, 1.8))
    t = sculpt(p, T_)
    t.cap((0, 1.4, 1.85), (0, 2.15, 1.55), 0.15, 0.12, "P")
    t.cap((0, 2.15, 1.55), (0, 2.55, 2.2), 0.12, 0.11, "P")
    t.paint(s_fn((-1, 2.2, 1.6), (1, 2.6, 1.85), lambda X, Y, Z: (Z > 1.6) & (Z < 1.8)), "gold")   # tail band
    t.ell((0, 2.62, 2.45), (0.26, 0.28, 0.32), "D")                                          # tuft
    for dx, dy, dz in ((0, 0.1, 0.42), (0.2, 0.12, 0.22), (-0.2, 0.12, 0.22)):
        t.cap((dx * 0.5, 2.64, 2.55), (dx * 1.4, 2.66 + dy, 2.55 + dz), 0.14, 0.04, "D")
    TG = sculpt(p, p.glowp("Tail", A), studs="")
    for a, b in (((0, 2.7, 2.95), (0.12, 2.74, 3.15)), ((0.12, 2.74, 3.15), (-0.04, 2.76, 3.25)),
                 ((-0.04, 2.76, 3.25), (0.1, 2.8, 3.5))):
        gcap(t, TG, a, b, 0.11, 0.1, "A")                                                          # lightning tip
    return tidy(p)


@species
def StormDragon():
    """Blueprint row StormDragon + References/D_V1_24_Pets/REF-126, REF-127: heroic armoured storm wyrm. Broad cyan
    chest with steel belly plates and cyan seams, slate studded pauldrons, long neck, horned head with brow plates and
    a snarling jaw of white fangs, glowing gold spine spikes down to a spear-tipped tail, big jagged membrane wings
    with gold neon veins, floating lightning crown."""
    A = SPEC["StormDragon"][5]
    p = new_pet("StormDragon", pitch=0.1, P2=(36, 176, 204), mem=(44, 112, 214), slate=(62, 72, 92),
                claw=(244, 244, 236), gum=(96, 30, 62), eye=(40, 24, 20))
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B, studs="ts")
    for s in p.sides():
        v.ell((0.8, 0.45, 1.2), (0.44, 0.64, 0.64), "P")                                      # thigh
        v.cap((0.86, 0.62, 0.9), (0.86, 0.46, 0.26), 0.3, 0.24, "P2")                           # shin
        v.box((0.86, 0.22, 0.15), (0.34, 0.48, 0.15), "slate", rnd=0.1)                         # foot
        for dx in (-0.1, 0.1):
            v.cut(s_box((0.86 + dx, -0.22, 0.15), (0.025, 0.1, 0.2)))                          # toe notches
        for dx in (-0.2, 0.0, 0.2):
            B.spike((0.86 + dx, -0.24, 0.1), (0.86 + dx, -0.44, 0.03), 0.1, pal="claw")       # foot claws
        v.cap((0.78, -0.75, 2.5), (0.92, -1.28, 1.85), 0.24, 0.17, "P2")                        # little arm
        v.ell((0.94, -1.36, 1.72), (0.18, 0.18, 0.16), "slate")                                 # hand
        for dx in (-0.1, 0.0, 0.1):
            B.spike((0.94 + dx, -1.46, 1.66), (0.94 + dx * 1.4, -1.62, 1.5), 0.07, pal="claw")
    v.ell((0, 0.45, 1.5), (0.92, 0.88, 0.78), "P")                                           # hips and belly
    v.ell((0, -0.35, 2.45), (1.02, 0.82, 0.98), "P", rot=(-14, 0, 0))                        # broad chest
    v.paint(s_ell((0, -1.05, 2.0), (0.62, 0.5, 1.2)), "S")                                   # steel belly plates
    for z in (1.42, 1.78, 2.14, 2.5, 2.86):
        v.paint(s_fn((-2, -3, z - 0.05), (2, 1, z + 0.05), lambda X, Y, Z, z=z: np.abs(Z - z) < 0.05), "P2", only="S")
    for s in p.sides():
        v.box((0.8, -0.4, 2.86), (0.52, 0.36, 0.2), "slate", rnd=0.12, stud=True)             # studded pauldron
    BG = p.glowp("Body", A)
    for y, z, h in ((-0.05, 3.3, 0.55), (0.32, 3.0, 0.5), (0.68, 2.42, 0.42), (1.0, 2.2, 0.36)):
        BG.spike((0, y, z - 0.12), (0, y + 0.24, z + h), 0.26, 0.34, pal="A")                  # lightning spines
    # head: long neck, horned skull, plated snout, snarling jaw
    H = p.part("Head", motion="nod", pivot=(0, -0.75, 3.3))
    h = sculpt(p, H)
    h.cap((0, -0.5, 3.0), (0, -1.25, 4.0), 0.46, 0.4, "P")                                   # neck
    h.paint(s_cap((0, -0.85, 3.0), (0, -1.55, 3.95), 0.3, 0.26), "S")                        # throat plates
    h.ell((0, -1.45, 4.38), (0.64, 0.62, 0.52), "P")                                         # skull
    h.box((0, -2.15, 4.2), (0.4, 0.5, 0.22), "P", rnd=0.14)                                  # snout
    h.box((0, -2.08, 4.42), (0.14, 0.4, 0.05), "P2")                                         # snout ridge
    h.box((0, -2.08, 3.92), (0.3, 0.42, 0.07), "gum")                                        # mouth inside
    for s in p.sides():
        h.box((0.32, -1.98, 4.68), (0.28, 0.12, 0.08), "S", rot=(0, -22, 0))                  # brow plate
        h.cap((0.4, -1.3, 4.7), (0.56, -0.95, 5.15), 0.2, 0.14, "S")                           # horn, swept back
        h.cap((0.56, -0.95, 5.15), (0.62, -0.45, 5.42), 0.14, 0.08, "S")
        h.cap((0.62, -0.45, 5.42), (0.6, -0.05, 5.36), 0.08, 0.03, "S")
        h.cap((0.5, -1.05, 4.2), (0.9, -0.7, 4.45), 0.16, 0.04, "P2", flat=(1, 1, 0.6))         # jagged cheek frills
        h.cap((0.5, -1.0, 4.0), (0.92, -0.62, 3.95), 0.14, 0.04, "P2", flat=(1, 1, 0.6))
    h.stamp(["s..s"], 0, 4.34, pal={"s": "slate"})                                           # nostrils
    face_on(p, "Head", ["###..",
                        "GGG##",
                        "GG#G#",
                        ".GGG."], 0.34, 4.6, glow=A)
    Fc = p.face("Head")
    p.teeth(Fc, -0.34, 0.34, 5, -2.56, 3.99, 0.18)                                          # upper fangs
    for s in p.sides():
        p.teeth(Fc, 0.32, 0.38, 1, -2.4, 3.99, 0.24)                                         # long canines
    HG = p.glowp("Head", A)
    HG.ring(0.38, 0.5, 0.08, (0, -1.25, 5.62), pal="A", sides=10)                             # floating crown
    for i in range(5):
        a = math.radians(90 + 72 * i)
        HG.spike((0.44 * math.cos(a), -1.25 + 0.44 * math.sin(a), 5.62), (0.48 * math.cos(a), -1.25 + 0.48 * math.sin(a),
                 6.05), 0.14, pal="A")
    HS = sculpt(p, HG, studs="")
    for s in p.sides():
        gcap(h, HS, (0.6, -0.5, 5.4), (0.64, -0.62, 5.62), 0.07, 0.05, "A")                    # sparks on the horns
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.55, 3.95))
    j = sculpt(p, J)
    j.box((0, -2.08, 3.76), (0.36, 0.48, 0.1), "P", rnd=0.06)
    j.paint(s_box((0, -2.08, 3.68), (0.3, 0.42, 0.04)), "S")
    j.paint(s_box((0, -2.08, 3.85), (0.28, 0.4, 0.02)), "gum")
    for s in p.sides():
        J.spike((0.3, -1.7, 3.7), (0.42, -1.45, 3.48), 0.12, pal="S")                         # chin spikes
    p.teeth(p.face("Jaw"), -0.28, 0.28, 4, -2.5, 3.84, 0.14, down=False)
    # wings: steel bones, jagged membrane facets, gold neon veins
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="flap", pivot=(0.78, 0.05, 3.15))
        w = sculpt(p, W)
        WG = sculpt(p, p.glowp(nm, A), studs="")
        R0, Wr = (0.72, 0.1, 3.15), (1.95, 0.45, 4.55)
        tips = [(3.3, 0.85, 5.0), (3.6, 0.95, 3.95), (3.1, 0.95, 2.85), (2.15, 0.75, 2.2)]
        Bp = (0.82, 0.4, 2.35)
        pts = tips + [Bp]
        for i in range(len(pts) - 1):
            w.add(s_tri(Wr, pts[i], pts[i + 1], 0.09), ("mem", "P2")[i % 2])
        w.add(s_tri(R0, Wr, Bp, 0.09), "P2")
        for i in range(len(pts) - 1):                                                       # scalloped trailing edge
            a, b = pts[i], pts[i + 1]
            m = tuple((a[k] + b[k]) / 2 for k in range(3))
            c = tuple(m[k] + (m[k] - Wr[k]) * 0.05 for k in range(3))
            w.cut(s_ell(c, 0.42 if i < 3 else 0.3))
        w.cap(R0, Wr, 0.13, 0.1, "S")                                                         # arm bone
        for t in tips:
            w.cap(Wr, t, 0.09, 0.05, "slate")                                                 # finger spars
        W.spike((Wr[0], Wr[1], Wr[2] + 0.05), (Wr[0] + 0.12, Wr[1], Wr[2] + 0.55), 0.2, pal="S")   # wrist claw
        for t in tips[:3]:
            a = tuple(Wr[k] + (t[k] - Wr[k]) * 0.2 for k in range(3))
            b = tuple(Wr[k] + (t[k] - Wr[k]) * 0.85 for k in range(3))
            m = tuple((a[k] + b[k]) / 2 + (0.0, -0.1, 0.12)[k] for k in range(3))
            gcap(w, WG, (a[0], a[1] - 0.1, a[2]), m, 0.07, 0.07, "A")                          # zig-zag neon vein
            gcap(w, WG, m, (b[0], b[1] - 0.1, b[2]), 0.07, 0.05, "A")
    # tail: tapering segments with slate rings, glowing spines, steel spear tip
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.2, 1.4))
    t = sculpt(p, T_)
    t.cap((0, 1.05, 1.5), (0, 2.0, 1.12), 0.44, 0.33, "P")
    t.cap((0, 2.0, 1.12), (0, 2.85, 1.02), 0.33, 0.22, "P")
    t.cap((0, 2.85, 1.02), (0, 3.55, 1.25), 0.22, 0.12, "P2")
    t.paint(s_ell((0, 2.0, 0.85), (0.3, 1.2, 0.2)), "S")                                     # pale underside
    for y in (1.75, 2.45, 3.1):
        t.paint(s_fn((-1, y - 0.06, 0), (1, y + 0.06, 3), lambda X, Y, Z, y=y: np.abs(Y - y) < 0.06), "slate")
    T_.spike((0, 3.45, 1.22), (0, 4.15, 1.5), 0.46, 0.18, pal="S")                           # spear tip
    TG = p.glowp("Tail", A)
    for y, z, hh in ((1.55, 1.78, 0.38), (2.25, 1.5, 0.32), (2.95, 1.3, 0.26)):
        TG.spike((0, y, z - 0.1), (0, y + 0.18, z + hh), 0.2, 0.26, pal="A")
    return tidy(p)
