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


def limb(v, pts, rads, pal):
    """helper (not in sculpt.py): a jointed limb, tapered capsules through the joint points pts with radii rads;
    pal = one key or a list per segment"""
    for i in range(len(pts) - 1):
        v.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal if isinstance(pal, str) else pal[i])


@species
def MechaDog():
    """Real proportions (dobermann): body (withers to rump) 1.8, withers height 2.25, chest deep (bottom at 0.6 of
    withers height) and very tucked waist, long arched neck, wedge head 0.75 long (40% of the body) with a muzzle as
    long as the skull, cropped upright ears, docked tail carried up. Front legs: scapula, elbow, straight forearm,
    wrist, pastern; hind legs: thigh, stifle forward, gaskin back to a high hock, near-vertical metatarsus.
    Robot: white ceramic shells on the chest, back, shoulders and thighs over a cobalt frame, dark titan joint balls,
    chrome pistons along the forearms and gaskins, a dark visor with small cyan eyes, radar-fin ears with cyan tips,
    twin dorsal vents, a chest core, a segmented tail ending in a laser blade."""
    A = SPEC["MechaDog"][5]
    p = new_pet("MechaDog", pitch=0.07, titan=(64, 72, 98), chrome=(186, 196, 214), visor=(24, 30, 56),
                eye=(20, 40, 70), claw=(214, 222, 236))
    # body: deep chest, tucked waist, croup; white shells over a cobalt frame
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)
    v.box((0, -0.6, 1.86), (0.27, 0.42, 0.42), "P", rnd=0.2)                                               # chest
    v.cap((0, -0.55, 2.05), (0, 0.95, 2.02), 0.34, 0.28, "S", flat=(0.82, 1, 1))                    # cobalt spine frame
    v.cap((0, -0.5, 1.72), (0, 0.55, 1.95), 0.3, 0.16, "S")                                        # tucked belly
    v.box((0, 0.9, 2.0), (0.28, 0.3, 0.26), "P", rnd=0.14)                                                  # croup shell
    v.box((0, -0.62, 2.18), (0.25, 0.34, 0.16), "P", rnd=0.1)                                                # withers shell
    v.box((0, 0.2, 2.38), (0.3, 0.3, 0.035), "P", stud=True)                                      # back deck
    v.paint(s_box((0, -0.62, 1.86), (0.5, 0.02, 0.6)), "titan", only="P")                         # panel seams
    v.paint(s_box((0, -1.0, 1.86), (0.06, 0.2, 0.36)), "titan", only="P")
    v.cap((0, -0.8, 2.1), (0, -1.15, 2.55), 0.22, 0.17, "titan")                                   # neck
    for k, t in enumerate((0.3, 0.7)):
        c = (0, -0.8 - 0.35 * t, 2.1 + 0.45 * t)
        v.ell(c, (0.2, 0.12, 0.13), "P" if k % 2 == 0 else "S")                                  # neck rings
    BG = sculpt(p, p.glowp("Body", A), studs="")
    for s in p.sides():
        v.box((0.16, -0.32, 2.34), (0.07, 0.16, 0.06), "titan", rnd=0.03)                         # dorsal vent
        BG.box((0.16, -0.14, 2.34), (0.05, 0.02, 0.035), "A")
    v.stamp(["..G..", ".GGG.", "GGGGG", ".GGG.", "..G.."], 0, 1.82, pal={"G": "A"}, into=BG)    # chest core
    for s in p.sides():
        # foreleg: scapula -> elbow -> wrist -> paw
        fp = [(0.3, -0.78, 2.15), (0.33, -0.62, 1.38), (0.32, -0.72, 0.44), (0.32, -0.82, 0.14)]
        fu, fl = leg2(p, s, "F", fp, [0.2, 0.12, 0.09, 0.08], ["P", "S", "S"])
        fu.box((0.31, -0.7, 1.84), (0.08, 0.2, 0.26), "P", rnd=0.07)                                      # shoulder shell
        # hind leg: hip -> stifle -> hock -> paw
        hp = [(0.3, 0.92, 2.0), (0.34, 0.6, 1.28), (0.32, 1.08, 0.56), (0.32, 0.98, 0.14)]
        hu, hl = leg2(p, s, "H", hp, [0.26, 0.13, 0.08, 0.075], ["P", "S", "S"])
        hu.box((0.32, 0.8, 1.7), (0.09, 0.24, 0.28), "P", rnd=0.08)                                        # thigh shell
        for q, at, r in ((fu, fp[1], 0.13), (fl, fp[2], 0.1), (hu, hp[1], 0.13), (hl, hp[2], 0.1)):
            q.ell(at, r, "titan")                                                                # joint balls
        fl.cap((0.4, -0.6, 1.3), (0.4, -0.7, 0.52), 0.035, 0.035, "chrome")                      # forearm piston
        hl.cap((0.4, 0.68, 1.22), (0.4, 1.04, 0.62), 0.035, 0.035, "chrome")                      # gaskin piston
        for y0, lo in ((-0.86, fl), (1.02, hl)):
            lo.ell((0.32, y0 - 0.06, 0.08), (0.12, 0.2, 0.08), "titan", z=(0.0, None))            # paw
            for dx in (-0.045, 0.045):
                lo.cut(s_box((0.32 + dx, y0 - 0.2, 0.06), (0.012, 0.06, 0.2)))                   # toes
            for dx in (-0.08, 0.0, 0.08):
                lo.part.spike((0.32 + dx, y0 - 0.2, 0.05), (0.32 + dx, y0 - 0.32, 0.02), 0.045, pal="claw")
    # head: wedge skull, long muzzle, dark visor with small eyes, cobalt jaw
    H = p.part("Head", motion="nod", pivot=(0, -1.1, 2.55))
    h = sculpt(p, H)
    h.ell((0, -1.34, 2.74), (0.22, 0.26, 0.21), "P")                                               # skull
    h.cap((0, -1.5, 2.7), (0, -2.0, 2.6), 0.15, 0.095, "P", flat=(1, 1, 0.85))                     # long muzzle
    h.paint(s_fn((-1, -3, 0), (1, 0, 2.6), lambda X, Y, Z: Z < 2.6), "S")                         # cobalt jaw
    h.paint(s_box((0, -1.9, 2.6), (0.2, 0.2, 0.012)), "titan")                                     # mouth seam
    h.box((0, -2.06, 2.64), (0.045, 0.03, 0.035), "visor", rnd=0.01)                                # nose
    h.box((0, -1.54, 2.82), (0.2, 0.05, 0.045), "visor", rnd=0.02)                                 # visor band
    face_on(p, "Head", ["GG"], 0.1, 2.82, glow=A)                                                   # small eyes
    h.paint(s_box((0, -1.34, 2.96), (0.04, 0.3, 0.02)), "S")                                        # crest stripe
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        E = p.part(nm, parent="Head", motion="radar", pivot=(0.13, -1.25, 2.88))
        e = sculpt(p, E)
        e.cap((0.13, -1.25, 2.84), (0.18, -1.16, 3.26), 0.085, 0.03, "S", flat=(0.5, 1, 1))       # cropped ear fin
        sculpt(p, p.glowp(nm, A), studs="").cap((0.18, -1.16, 3.26), (0.19, -1.14, 3.36), 0.04, 0.025, "A")
    # tail: docked segmented tail carried up, laser blade
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.15, 2.08))
    t = sculpt(p, T_)
    pts = [(1.12, 2.1), (1.3, 2.3), (1.46, 2.5)]
    for i in range(2):
        t.cap((0, pts[i][0], pts[i][1]), (0, pts[i + 1][0], pts[i + 1][1]), 0.08, 0.07, "S" if i == 0 else "titan")
        t.ell((0, pts[i + 1][0], pts[i + 1][1]), 0.085, "chrome")
    sculpt(p, p.glowp("Tail", A), studs="").cap((0, 1.48, 2.53), (0, 1.82, 2.98), 0.06, 0.035, "A")
    return p


@species
def AstroCat():
    """Real proportions (domestic cat, standing): body (shoulder to rump) 1.4, shoulder height 0.95 (about two thirds
    of the body length), chest bottom at 0.55 of the shoulder height, round chest, slight waist, croup level with the
    shoulders, short neck, round head 0.52 wide and 0.46 long (a third of the body) with wide cheeks and a short
    muzzle, large upright triangular ears, tail as long as the body carried up in a question-mark curve. Front legs
    straight with elbow and wrist; hind legs with stifle and a long hock. Tuxedo markings: indigo coat, white chest,
    belly, muzzle blaze and socks, darker dorsal line.
    Blueprint row AstroCat (REF-134/135 for colours and signature features only): small glowing cyber-cat eyes, gold
    collar and tiara, star marks on the flanks, a halo ring above the head, two pairs of holographic fins at the
    shoulders, a glowing star on the tail tip."""
    A = SPEC["AstroCat"][5]
    p = new_pet("AstroCat", pitch=0.045, fur=(80, 68, 136), gold=(255, 200, 70), D=(44, 36, 86),
                pink=(255, 150, 190), inner=(220, 150, 190), eye=(14, 16, 44))
    B = p.part("Body", motion="hover")
    v = sculpt(p, B)
    BG = sculpt(p, p.glowp("Body", A), studs="")
    legs = []
    for s in p.sides():
        fu, fl = leg2(p, s, "F", [(0.22, -0.55, 0.95), (0.24, -0.42, 0.56), (0.23, -0.53, 0.2), (0.23, -0.58, 0.07)],
                      [0.16, 0.1, 0.075, 0.07], "P")
        fl.ell((0.23, -0.64, 0.06), (0.085, 0.12, 0.06), "S", z=(0.0, None))                     # white paw
        hu, hl = leg2(p, s, "H", [(0.24, 0.7, 0.98), (0.27, 0.44, 0.6), (0.26, 0.82, 0.3), (0.25, 0.76, 0.07)],
                      [0.22, 0.11, 0.07, 0.065], "P")
        hu.ell((0.26, 0.62, 0.8), (0.13, 0.26, 0.28), "P")                                        # thigh
        hl.ell((0.25, 0.68, 0.06), (0.08, 0.13, 0.06), "S", z=(0.0, None))
        for y0, lo in ((-0.64, fl), (0.68, hl)):
            lo.paint(s_box((0.24, y0, 0.12), (0.12, 0.16, 0.1)), "S")                             # white socks
            for dx in (-0.03, 0.03):
                lo.cut(s_box((0.23 + dx, y0 - 0.12, 0.04), (0.01, 0.04, 0.2)))                   # toes
        legs += [fu, fl, hu, hl]
    v.ell((0, -0.5, 0.88), (0.29, 0.36, 0.31), "P")                                                # chest
    v.cap((0, -0.5, 0.95), (0, 0.7, 0.99), 0.29, 0.27, "P", flat=(0.9, 1, 1))                     # body
    v.ell((0, 0.7, 0.97), (0.27, 0.32, 0.28), "P")                                                 # croup
    for q in [v] + legs:
        q.paint(s_ell((0, -0.78, 0.84), (0.15, 0.14, 0.24)), "S")                                   # white chest
        q.paint(s_ell((0, -0.1, 0.66), (0.15, 0.55, 0.08)), "S")                                   # white belly
    v.paint(s_ell((0, 0.1, 1.27), (0.12, 0.7, 0.06)), "D", only="P")                               # dark dorsal line
    v.stamp_sides(["..g.......", ".ggg...g..", "..g.......", "......g...", ".....ggg..", "g.....g..g"],
                  0.1, 0.98, pal={"g": "gold"})                                                     # star marks
    v.cap((0, -0.62, 1.08), (0, -0.84, 1.4), 0.18, 0.16, "P")                                      # neck
    v.ell((0, -0.74, 1.24), (0.18, 0.15, 0.05), "gold", rot=(-40, 0, 0))                           # gold collar
    BG.box((0, -0.9, 1.17), (0.05, 0.03, 0.05), "A")                               # collar gem
    # head: round, wide cheeks, short muzzle, big upright ears
    H = p.part("Head", motion="nod", pivot=(0, -0.8, 1.34))
    h = sculpt(p, H)
    h.ell((0, -0.98, 1.58), (0.25, 0.22, 0.21), "fur")                                             # skull
    for s in p.sides():
        h.ell((0.13, -1.08, 1.47), (0.13, 0.11, 0.1), "fur")                                       # wide cheek
        h.box((0.15, -0.95, 1.86), (0.13, 0.035, 0.17), "fur", taper=(0.15, 0.6), rot=(-4, 12, 0))   # ear
        h.paint(s_box((0.15, -0.98, 1.84), (0.08, 0.02, 0.12), taper=(0.15, 0.6), rot=(-4, 12, 0)), "inner")
    h.ell((0, -1.15, 1.46), (0.1, 0.06, 0.065), "S")                                                # short white muzzle
    h.paint(s_ell((0, -1.08, 1.64), (0.045, 0.2, 0.12)), "S")                                       # white blaze
    h.box((0, -1.21, 1.5), (0.022, 0.012, 0.016), "pink")                                            # nose
    face_on(p, "Head", ["G#G"], 0.1, 1.6, glow=A)                                                    # slit eyes
    h.box((0, -1.12, 1.75), (0.08, 0.02, 0.012), "gold")                                             # tiara band
    HG = sculpt(p, p.glowp("Head", A), studs="")
    HG.box((0, -1.14, 1.77), (0.018, 0.01, 0.018), "A", rot=(0, 45, 0))                             # tiara gem
    for s in p.sides():
        HG.cap((0.18, -0.94, 2.01), (0.19, -0.94, 2.08), 0.022, 0.012, "A")                            # neon ear tips
    # halo ring above the head
    Rg = p.part("Ring", parent="Head", motion="orbit", pivot=(0, -0.96, 2.12))
    Rg.ring(0.3, 0.34, 0.035, (0, -0.96, 2.14), rot=(-16, 0, 0), pal="gold", sides=16)
    p.glowp("Ring", A).ring(0.34, 0.39, 0.022, (0, -0.96, 2.14), rot=(-16, 0, 0), pal="A", sides=16)
    # two pairs of holographic fins at the shoulders
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="hover_fin", pivot=(0.24, -0.3, 1.18))
        w = sculpt(p, W)
        G = sculpt(p, p.glowp(nm, A), studs="")
        root = (0.24, -0.3, 1.2)
        w.ell(root, (0.07, 0.08, 0.07), "gold")
        for tip, lo in (((0.7, 0.08, 1.7), (0.66, 0.18, 1.38)), ((0.58, 0.32, 1.18), (0.4, 0.3, 1.04))):
            w.cap(root, tip, 0.035, 0.018, "fur")
            w.cap(root, lo, 0.03, 0.018, "D")
            w.cap(tip, lo, 0.022, 0.018, "fur")
            G.add(s_tri(root, tip, lo, 0.032), "A")
    # long tail carried up in a question-mark curve, glowing star tip
    T_ = p.part("Tail", motion="swish", pivot=(0, 0.9, 1.06))
    t = sculpt(p, T_)
    tp = [(0, 0.88, 1.06), (0, 1.2, 1.12), (0, 1.48, 1.36), (0, 1.6, 1.76), (0, 1.5, 2.06)]
    limb(t, tp, [0.08, 0.075, 0.07, 0.065, 0.06], "P")
    t.paint(s_ell(tp[-1], (0.1, 0.12, 0.12)), "S")                                                  # white tip
    for q in (tp[1], tp[3]):
        t.paint(s_ell(q, (0.1, 0.045, 0.1)), "gold")
    p.glowp("Tail", A).prism(star_pts(5, 0.13, 0.055), 0.05, (0, 1.46, 2.2), pal="A", axis="y")
    return p
