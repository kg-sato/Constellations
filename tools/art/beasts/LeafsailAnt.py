"""LeafsailAnt (Supreme): the warlord of the leaf-cutters. A red ant as large as a ship: jaws like two spears, a horned helm of gold, bronze plates on every
segment, and on its back a mast with the leaves it has won: one leaf as large as itself for a mainsail, a smaller one before it, one behind.
MOVE: 2.5 s. 0 to .5 s it rears up on its four rear legs, JawL and JawR wide open; .5 to .7 s it stamps down with LegFL and LegFR, Mast sways 12 degrees
forward and back; .7 to 1.5 s it stands and clashes its jaws three times (drum beats); 1.5 to 2.5 s the sails fill, Head low, ready to charge.
EFFECT: lime (166, 255, 84) and red. At the stamp four leaf banners shoot out of the ground round it, at Ground; behind each stand rows of dark shadow ants
(flat black shapes with lime eyes, some thirty, half its size and smaller to the back) for 1.2 s; the veins of Sail run bright from the root to the tip."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, hull, loft, mix
from beasts import _gear as G
from beasts import _hair as H
from beasts import _insect as I
from beasts import _mech as M
from beasts import _s14_tree as Y
from beasts import _s7_face as E

RED, FLAME, WINE, INK = (232, 52, 44), (255, 124, 74), (124, 16, 40), (44, 14, 32)
LIGHT = (166, 255, 84)
LEAF = [(0, (12, 74, 52)), (.40, (34, 142, 62)), (.80, (104, 206, 70)), (1, (196, 244, 112))]
OLD = [(0, (60, 40, 24)), (.40, (70, 130, 48)), (.80, (200, 206, 66)), (1, (255, 214, 86))]
CHITIN = [(0, INK), (.45, WINE), (.78, RED), (1, (255, 190, 110))]
FIELD = [(0, (70, 12, 34)), (1, (150, 26, 46))]
hide = Y.shade(FLAME, RED, WINE, .7, .95)
dark = Y.shade((150, 40, 62), (92, 20, 44), INK)
GOLD = M.metal((255, 238, 146), (206, 126, 34))


def segment(b, part, path, radii, tris, plates=0, seed=1):
    s = F.skin([loft(curve(path, 6), [tuple(np.array([np.interp(i / 6, np.linspace(0, 1, len(radii)), [r[k] for r in radii]) for k in range(len(radii[0]))])) for i in range(7)], 9, square=.94)], tris, .055, 2, True).paint(hide)
    b.put(part, s)
    return s


def sail(b, root, way, up, long, wide, colours, veins, rows, mast, yards, teeth=.2):
    """a leaf on a pole with yards, bound to it by cords -> the top of its pole"""
    way, up = H.unit(way), H.unit(up)
    g, v = Y.leaf(root, way, up, long, wide, colours, fold=.16, curl=-.14, teeth=teeth, veins=veins, vein=.085, rows=rows, thick=.08, shape=(.06, .56, .92, 1.0, .86, .56, .0))
    b.put("Mast", g, studs=False)
    b.put("MastGlow", v, studs=False)
    up = H.unit(up - way * (up @ way))
    side = np.cross(way, up)
    o = np.array(root, float) - up * .30
    b.put("Mast", Y.root([o - way * mast, o + way * long * .30, o + way * long * .62 + up * .35, o + way * long * .98 + up * .75], (.22, .19, .15, .07), Y.BARK, 4, 6), studs=False)
    for t, w in yards:
        c = o + way * long * t + up * (.14 * t * t * long + .02)
        b.put("Mast", Y.root([c - side * wide * w + up * .22, c, c + side * wide * w + up * .22], (.06, .11, .06), Y.BARK, 3, 4), studs=False)
        for e in (-1, 1):                                   # cords with a gold bead
            p = c + side * e * wide * w * .82 + up * .20
            b.solid("Mast", [M.hoop(p, side, .13, .035, .05, 6, bevel=1)], GOLD)
    return o + way * long * .98 + up * .75


def build():
    b = F.Beast("LeafsailAnt", "Supreme", 8.0, 12.0)
    b.part("Body", None, "part", "breathe", (0, .2, 3.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- three bodies: a humped chest, a thin waist with a spike, a raised hind body
    chest = segment(b, "Body", [(0, -2.05, 3.55), (0, -1.45, 3.75), (0, -.50, 3.70), (0, .55, 3.40), (0, 1.25, 3.25)], [(.44, .44), (.92, .84), (1.02, .92), (.84, .74), (.40, .40)], 300)
    waist = segment(b, "Body", [(0, 1.10, 3.25), (0, 1.55, 3.30), (0, 1.95, 3.45)], [(.34, .34), (.50, .56), (.34, .34)], 90)
    b.put("Body", G.horn([(0, 1.55, 3.7), (0, 1.75, 4.15), (0, 2.15, 4.45)], .22, CHITIN, 2, socket=WINE), studs=False)
    back = [(0, -1.75, 4.4), (0, -1.0, 4.6), (0, 0, 4.4), (0, .9, 4.0)]
    ridge = G.crest(chest, back, 6, 1.05, CHITIN, "blade", side=38, lean=.6, edge=(255, 206, 84))
    b.put("Body", ridge, H.mirror(ridge), studs=False)
    for y, z, q in ((-1.42, 4.62, 1.0), (-.35, 4.60, .92), (.62, 4.16, .74)):       # bronze-gold plates over the back
        n = H.unit((0, (-.20, .10, .34)[(y > -1) + (y > 0)], 1))
        b.put("Body", G.place(G.plaque(np.array([(-.86, .42), (0, .58), (.86, .42), (.74, -.36), (0, -.62), (-.74, -.36)]) * q, G.GOLD, FIELD, .10, .10, .14, bend=.55), (0, y, z), n, (0, -1, 0)), studs=False)
    for y in (-.92, .16):                                   # light in the seams
        p, o = G.spot(chest, (0, y, 3.6), (0, 1, 0), 0)
        pts = [G.spot(chest, (0, y, 3.6), (0, 1, 0), a)[0] for a in (-112, -84, -56, -28, 0, 28, 56, 84, 112)]
        b.solid("BodyGlow", [loft(pts, [(.07, .06)] * 9, 4, (0, 1, 0), 0)], LIGHT)

    b.part("Tail", "Body", "part", "sway", (0, 1.95, 3.45))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, 1.85, 3.45), (0, 2.45, 3.80), (0, 3.45, 4.15), (0, 4.45, 3.95), (0, 5.25, 3.35)], 10)
    w = np.interp(np.linspace(0, 1, 11), [0, .22, .50, .78, 1], [.36, 1.16, 1.42, 1.02, .16])
    core = F.bare([loft(line, [(q * .93, q * .86) for q in w], 10)])
    b.put("Tail", core.paint(dark), studs=False)
    for i, (j0, j1) in enumerate(((0, 3), (2.6, 5.3), (4.9, 7.6), (7.2, 9.6))):     # rings of armour that slide over each other, light between them
        ts = np.linspace(j0, j1, 4)
        P = np.array([[np.interp(t, range(11), line[:, k]) for k in range(3)] for t in ts])
        R = np.interp(ts, range(11), w)
        ring = F.skin([loft(P, [(r * k, r * .93 * k) for r, k in zip(R, (.98, 1.03, 1.06, 1.08))], 10)], 110, .055, 1, True).paint(hide)
        b.put("Tail", ring)
        e, t = P[-1], H.unit(P[-1] - P[-2])
        if i < 3:
            q = np.interp(j1 + .10, range(11), w)
            b.solid("TailGlow", [M.hoop(e + t * .05, t, q * 1.00, .06, .06, 12, bevel=1)], LIGHT)
        up = np.cross((1, 0, 0), t)
        c = P[1] + up * R[1] * .90
        b.put("Tail", G.place(G.plaque(np.array([(-.62, .46), (0, .62), (.62, .46), (.50, -.34), (0, -.60), (-.50, -.34)]) * R[1] * .92, G.GOLD, FIELD, .09, .09, .12, bend=.5), c, up, -t), studs=False)
        spike = [G.fin(P[2] + (x * R[2] * .80, 0, R[2] * .55), (x * .8, .8, .7), t, .85 - .12 * i, .22, CHITIN, edge=(255, 206, 84)) for x in (1, -1)]
        b.put("Tail", *spike, studs=False)
    b.put("Tail", G.horn([line[-1] - (0, .2, -.05), line[-1] + (0, .55, -.30), line[-1] + (0, .95, -.95)], .20, CHITIN, 3, socket=WINE), studs=False)
    for x in (1, -1):                                       # two rows of eyes of light on the hind body
        for t in (2.2, 4.6, 6.9):
            p = np.array([np.interp(t, range(11), line[:, k]) for k in range(3)])
            q = np.interp(t, range(11), w)
            n = H.unit((x, 0, .25))
            b.solid("TailGlow", [M.plate(p + n * q * 1.0, n, (0, .3, 1), np.array([(0, .30), (.17, 0), (0, -.30), (-.17, 0)]) * (.7 + .3 * q), .12, .6, .3)], LIGHT)

    # ---- six legs in armour
    claw = Y.shade((255, 226, 150), (214, 140, 60), INK)
    for tag, hip, knee, foot, r in (("FL", (.70, -1.40, 3.40), (2.35, -2.45, 4.25), (3.05, -3.75, 0), .36), ("FR", (-.70, -1.40, 3.40), (-2.45, -2.05, 4.35), (-3.35, -2.95, 0), .36),
                                    ("ML", (.80, -.55, 3.25), (2.75, -.75, 4.55), (4.05, -.55, 0), .36), ("MR", (-.80, -.55, 3.25), (-2.75, -.55, 4.55), (-4.05, -.05, 0), .36),
                                    ("HL", (.70, .45, 3.15), (2.50, 1.60, 4.70), (3.75, 2.95, 0), .38), ("HR", (-.70, .45, 3.15), (-2.45, 1.95, 4.65), (-3.55, 3.60, 0), .38)):
        I.leg(b, tag, hip, knee, foot, r, dark if tag[0] == "M" else hide, GOLD if tag[0] != "M" else hide, claw, 2)

    # ---- head: a wedge with a helm, spears for jaws
    f = E.Frame((0, -2.35, 3.62), 1.72, (16, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .2, .0))))
    skull = hull([(.34, .32, .40), (.52, .22, .30), (.84, -.12, .16), (.80, -.50, .20), (.58, -.96, .02), (.30, -1.10, .10), (.30, -.60, .52), (.42, -.10, .54), (.80, -.10, -.18), (.60, -.80, -.30), (.30, -1.06, -.22), (.40, .22, -.30)], True)
    head = F.skin(f(skull), 260, .05, 1, True).paint(hide)
    for i in range(2):
        head.mark(F.stroke(f.at((.7, -.4, -.10)), f.to((-.95, .3, 0)), [(-.50, .02 - .16 * i), (-.05, -.06 - .16 * i), (.36, .02 - .16 * i)], (.03, .11, .03), size=f.k, deep=.9), INK)
    E.eyes(b, head, f, (.60, -.76, .20), (-.52, .84, -.14), INK, LIGHT, WINE, 1.12, deep=.8)
    b.put("Head", head)
    b.solid("Head", f(hull([(x, y, z) for x, y, z in ((-.34, -1.02, .12), (.34, -1.02, .12), (-.24, -1.22, -.04), (.24, -1.22, -.04), (-.22, -1.12, -.24), (.22, -1.12, -.24), (0, -1.16, .14))])), dark)
    helm, gem = G.split(G.place(G.brow(.80 * f.k, G.GOLD, FIELD, light=LIGHT, bend=.45), f.at((0, -.66, .58)), f.to((0, -.62, .80)), f.to((0, .80, .62))), LIGHT)
    b.put("Head", helm, studs=False)
    b.put("HeadGlow", gem, studs=False)
    for path, r in (([(.44, .06, .46), (.92, .22, .84), (1.26, .02, 1.34), (1.16, -.40, 1.78)], .19), ([(.72, -.02, .20), (1.16, .10, .32), (1.42, -.10, .62)], .13)):
        g = G.horn([f.at(q) for q in path], r * f.k, CHITIN, 4, keel=.5, socket=WINE)
        b.put("Head", g, H.mirror(g), studs=False)
    b.put("Head", G.crest(head, [f.at(q) for q in ((0, -.55, .62), (0, -.20, .66), (0, .20, .52))], 3, 1.15, CHITIN, "blade", edge=(255, 206, 84)), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        b.part("Jaw" + tag, "Head", "part", "twitch", tuple(f.at((.46 * s, -.92, -.20))))
        b.part("Jaw" + tag + "Glow", "Jaw" + tag, "glow", glow=LIGHT)
        path = [f.at(q) for q in ((.46, -.86, -.20), (.98, -1.30, -.30), (.92, -2.05, -.36), (.52, -2.75, -.34), (.10, -3.10, -.30))]
        b.put("Jaw" + tag, m(G.horn(path, .22 * f.k, CHITIN, 0, up=(0, 0, 1), keel=.8, flat=.62)), studs=False)
        b.put("Jaw" + tag, m(G.cuffs(path, .22 * f.k, (.20, .34), .05, G.GOLD, up=(0, 0, 1), keel=.8, flat=.62)), studs=False)
        for (x, y), q in zip(((.88, -1.62), (.80, -2.02), (.64, -2.38)), (.62, .82, .50)):      # the saw inside the spear
            b.put("Jaw" + tag, m(G.fin(f.at((x, y, -.34)), f.to((-1, -.45, 0)), f.to((0, 1, 0)), q, .17, [(0, WINE), (.5, (255, 170, 90)), (1, (255, 244, 210))])), studs=False)
        c = F.curve(path, 8)
        b.solid("Jaw" + tag + "Glow", [loft([p * (s, 1, 1) + (0, 0, .23 * f.k * .9 * k) for p, k in zip(c[4:8], (.86, .74, .56, .36))], [.05, .06, .05, .02], 4, (0, 0, 1))], LIGHT)
        b.spot("Jaw" + tag, path[-1] * (s, 1, 1), "Jaw" + tag)
        b.part("Feeler" + tag, "Head", "part", "twitch", tuple(f.at((.30 * s, -.90, .22))))
        el, tip = f.at((1.05, -1.35, 1.10)), f.at((1.55, -2.45, .92))
        b.solid("Feeler" + tag, [q if s > 0 else F.flip(q) for q in (loft([f.at((.30, -.88, .20)), el], [.10, .085], 5, (0, 1, 0)), I.ball(el, .13), loft([el, el * .5 + tip * .5 + (0, 0, .12), tip], [.075, .065, .09], 5, (0, 0, 1)))], dark)
        b.part("Feeler" + tag + "Glow", "Feeler" + tag, "glow", glow=LIGHT)
        b.solid("Feeler" + tag + "Glow", [F.gem(tip * (s, 1, 1), (0, -1, 0), 2, .26, .16, .15)], LIGHT)

    # ---- the mast and its three sails
    b.part("Mast", "Body", "part", "sway", (0, .1, 4.3))
    b.part("MastGlow", "Mast", "glow", glow=LIGHT)
    head_ = sail(b, (.10, .05, 5.15), (.02, .16, 1), (.50, -1, .16), 6.1, 2.50, LEAF, 5, 10, 1.0, ((.24, .86), (.60, .80)))
    # the sign of the tribe on the mainsail: a gold ring, in it a star between two crescents, like a light between two jaws
    way, up = H.unit((.02, .16, 1)), H.unit((.50, -1, .16))
    up = H.unit(up - way * (up @ way))
    side = np.cross(way, up)
    c = np.array((.10, .05, 5.15)) + way * 6.1 * .47 + up * .42
    P = lambda x, z, d=0.0: c + side * x + way * z + up * d                                                    # noqa: E731
    b.solid("Mast", [M.hoop(c, up, 1.08, .085, .07, 16, bevel=1)], GOLD)
    b.solid("Mast", [M.plate(c - up * .02, up, way, [(math.sin(a) * 1.02, math.cos(a) * 1.02) for a in np.radians(np.arange(0, 360, 36))], .06, .94, .10)], hide)
    sign = [F.gem(P(0, 0, .10), up, 4, .46, .15, .12)]
    for e in (-1, 1):
        sign.append(loft([P(e * .70 * math.sin(q), .70 * math.cos(q), .09) for q in np.radians((22, 45, 68, 90, 112, 135, 158))], [(k, .07) for k in (.02, .10, .15, .17, .15, .10, .02)], 4, up))
    b.solid("MastGlow", sign, LIGHT)
    sail(b, (.40, -1.45, 4.90), (.72, -.22, 1), (.40, -1, -.2), 3.7, 1.15, OLD, 3, 7, .55, ((.40, .8),))
    b.part("SailBack", "Tail", "part", "sway", (0, 3.3, 5.2))
    b.part("SailBackGlow", "SailBack", "glow", glow=LIGHT)
    g, v = Y.leaf((-.10, 3.35, 5.45), (-.40, .50, 1), (.75, -1, .5), 4.1, 1.40, LEAF, fold=.18, curl=-.12, teeth=.28, veins=3, vein=.08, rows=7, thick=.08, stem=.5)
    b.put("SailBack", g, Y.root([(-.02, 3.30, 4.9), (-.12, 3.52, 5.6), (-.85, 4.40, 7.4)], (.17, .14, .06), Y.BARK, 4, 4), studs=False)
    b.put("SailBackGlow", v, studs=False)
    # the banner of the tribe at the masthead: a pennant and a ring of gold; ropes run down to the bow and to the stern
    b.put("Mast", G.ribbon([head_, head_ + (.75, .15, .10), head_ + (1.45, .30, -.18), head_ + (2.25, .25, -.02), head_ + (2.9, .4, -.25)], .34, [(0, (150, 20, 44)), (.6, (236, 60, 52)), (1, (255, 206, 90))], up=(0, 0, 1), curl=40), studs=False)
    b.solid("Mast", [loft([head_ + (0, 0, z) for z in (-.35, -.1, .12, .62)], [.10, .20, .16, 0], 6, (0, 1, 0))], GOLD)
    for a, z, sag in ((head_ - (0, 0, .5), (0, 2.05, 4.4), .4),):
        a, z = np.array(a), np.array(z)
        line_ = [a + (z - a) * t - (0, 0, sag * 4 * t * (1 - t) * .5) for t in np.linspace(0, 1, 7)]
        b.solid("Mast", [loft(line_, [.045] * 7, 4, (1, 0, 0))], (178, 134, 84))
        for t, c in ((2, (255, 206, 84)), (3, (236, 60, 52)), (4, (120, 206, 74))):          # little pennants
            p = line_[t]
            b.solid("Mast", [hull([p + (e, d, h) for e in (-.03, .03) for d, h in ((-.17, .02), (.17, .02), (0, -.52))])], c)

    # a rack of captured spears on both sides of the hind body
    for x in (1, -1):
        for y, z, lean in ((2.75, 4.55, .62), (3.75, 4.70, .85)):
            a, d = np.array((x * .95, y, z)), H.unit((x * .42, lean, 1))
            b.solid("Tail", [loft([a - d * .5, a + d * 2.0], [.075, .065], 5, (1, 0, 0))], (150, 96, 60))
            b.solid("Tail", [loft([a + d * 1.95, a + d * 2.2, a + d * 2.95], [(.08, .06), (.21, .07), 0], 4, (1, 0, 0), 0)], GOLD)
            b.put("Tail", G.place(G.tassel(.55, (226, 52, 48)), a + d * 1.85 + (0, 0, -.02), (0, -1, 0)), studs=False)
    b.part("Leaves", "Body", "part", "orbit", (0, .4, 5.0))       # cut leaves that sail round it
    rnd = np.random.default_rng(4)
    for i in range(7):
        a, h, q = i * .9 + .3, rnd.uniform(3.2, 9.4), rnd.uniform(3.6, 4.4)
        c = np.array((math.sin(a) * q, .4 + math.cos(a) * q, h))
        b.put("Leaves", Y.leaf(c, rnd.normal(size=3), rnd.normal(size=3), rnd.uniform(.55, .9), .22, LEAF if i % 3 else OLD, rows=4, veins=0, teeth=.3)[0], studs=False)

    b.spot("Ground", (0, -2.0, .05), "Body")
    b.spot("Sail", (-.6, .5, 8.4), "Mast")
    b.spot("Mouth", f.at((0, -1.3, -.2)), "Head")
    return b
