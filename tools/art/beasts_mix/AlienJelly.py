"""AlienJelly in the MIX look: a brain of cubes with light in its furrows, a visor laid of steel blocks with two eyes that can look, a third of cut stone in the brow,
a skirt of blocks and scales, tentacles in steps"""
import math

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", 1.0, 1.05
LIGHT, ARMOUR, DARK = (190, 255, 60), (46, 104, 140), (14, 34, 60)
STEEL = ((16, 44, 72), (40, 98, 132), (120, 206, 230))
BRAIN, FOLD, PALE, TEAL, CYAN = (126, 240, 66), (44, 168, 66), (206, 255, 140), (46, 190, 170), (60, 220, 250)
MID = np.array((0, .1, 0))


def before(b):
    p = b.pet.parts["Eyes"]                                 # it had three slits of light and no lids: the two in the visor become eyes, the lids only show the step where
    v = np.array([tuple(q) for q in p.verts])
    for s, tag in ((1, "L"), (-1, "R")):
        q = [v[list(g)] for g in p.faces if v[list(g)].mean(0)[0] * s > .3]
        b.part("Lid" + tag, "Body", "lid", "follow")
        b.put("Lid" + tag, F.Skin(q, [np.array(ARMOUR, float)] * len(q)))
        b.pet.parts["Lid" + tag].way = X.unit((.36 * s, -.93, 0)), np.array((.98 * s, -2.48, 3.98))
    X.drop(b, "Eyes", lambda mid, col: True)
    for n in ["Body"] + ["Tentacle%d" % i for i in range(1, 8)]:       # brain, visor, brow, arms: dress() lays them of blocks
        p = b.pet.parts[n]
        v = np.array([tuple(q) for q in p.verts])
        gone = {i for i, u in enumerate(p.uvs) if u}
        gone |= {i for g in X.groups_of(p.faces) if np.ptp(v[sorted({j for i in g for j in p.faces[i]})][:, 0]) > 5 for i in g}      # and the smooth skirt
        keep = [i for i in range(len(p.faces)) if i not in gone]
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in keep])
        p.sign = [False] * len(keep)


def arc(a0, a1, z0, z1, r0, r1, colour, k=.05):
    """a block of a ring round the dome: from a0 to a1 degrees, z0 to z1 high, r0 to r1 from its middle; its outer edges are broken"""
    row = lambda r, e: [MID + (math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z) for a, z in ((a0 + e * 20, z0 + e), (a1 - e * 20, z0 + e), (a1 - e * 20, z1 - e), (a0 + e * 20, z1 - e))]      # noqa: E731
    return X.rings([row(r0, 0), row(r1 - k, 0), row(r1, k)], [X.lighter(colour, -.12), X.lighter(colour, .20), colour])


def dress(b, M):
    for tag in "LR":
        del b.pet.parts["Lid" + tag]
        b.pet.order.remove("Lid" + tag)
    rnd = np.random.default_rng(4)
    # ---- the brain: cubes in two halves, no two of a height
    h = .40
    full = lambda p: p[2] > 4.55 and min(np.sum(((np.abs(p[0]) - .50) / .86, (p[1] - .1) / 1.22, (p[2] - 5.42) / 1.16) ** np.array(2.0)), np.sum((np.array(p) - (0, .1, 4.95)) ** 2 / np.array((1.05, 1.15, .62)) ** 2)) < 1      # noqa: E731
    for i in range(-4, 4):
        for j in range(-4, 4):
            for k in range(0, 6):
                p = np.array(((i + .5) * h, .1 + (j + .5) * h, 4.62 + (k + .5) * h))
                if full(p) and not all(full(p + np.array(d) * h) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))):
                    q = h / 2 - .022
                    o = p + X.unit(p - (0, .1, 5.0)) * rnd.uniform(.02, .14)
                    c = np.array((BRAIN, FOLD, BRAIN, PALE)[int(rnd.integers(4))], float)
                    row = lambda z, e: [o + (x * (q - e), y * (q - e), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]      # noqa: E731, B023
                    b.put("Body", X.rings([row(-q, 0), row(q - .05, 0), row(q, .05)], [X.lighter(c, -.10), X.lighter(c, .15), c]), studs=False)
    # ---- the visor and the brow of steel
    for i in range(8):
        b.put("Body", arc(-52 + 13 * i, -39.4 + 13 * i, 3.44, 4.50, 2.50, 2.93, STEEL[1] if i % 2 else (52, 114, 150)), studs=False)
    tone = lambda c, n: F.ramp([(0, STEEL[0]), (.5, STEEL[1]), (1, (86, 166, 194))], np.clip(.5 + .5 * n[:, 2], 0, 1))        # noqa: E731
    bar = F.hull([(.02, -2.62, 4.62), (.06, -3.06, 4.40), (1.20, -2.86, 4.84), (2.18, -1.84, 5.16), (2.10, -1.50, 4.66), (.06, -2.76, 4.26), (1.2, -2.2, 4.4), (1.1, -2.1, 5.0), (.02, -2.35, 4.9)])
    boss = F.hull([(-.36, -2.5, 4.4), (.36, -2.5, 4.4), (0, -3.16, 4.52), (-.26, -2.2, 5.1), (.26, -2.2, 5.1), (0, -2.45, 5.60), (0, -3.02, 3.66), (-.18, -2.6, 3.6), (.18, -2.6, 3.6)])
    for q in (*F.both(bar), boss):
        b.put("Body", X.refine(F.bare([q]).paint(tone), 1.0), studs=False)
    out = X.unit((0, -.85, .53))
    p = np.array((0, -3.02, 4.74))
    set_, stone = X.jewel(p, out, .20, LIGHT, STEEL, 8, long=1.6)
    b.put("Body", set_, studs=False)
    b.put("Eyes", stone, studs=False)
    up = X.unit(np.array((0, 0, 1)) - out * out[2])
    b.put("BodyFace", X.rings([X.ring_of(6, p + out * z, (1, 0, 0), up, .042, .20) for z in (.05, .12, .135)], [DARK]), studs=False)
    # ---- the skirt: two tiers of blocks, a hem of scales
    for i in range(20):
        a = 18 * i
        for z0, z1, r, c in ((3.98, 4.30, 2.52, (26, 120, 150)), (3.54, 3.94, 2.74, TEAL)):
            t = a + (9 if z0 < 3.9 else 0)
            if 49 < t < 311 or z0 > 3.9 and 50 < t < 310:
                b.put("Body", arc(t - 8.7, t + 8.7, z0, z1, 1.9, r + .05 * (i % 2), X.lighter(c, (-.06, .06)[i % 2])), studs=False)
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        c = np.array(BRAIN if i % 2 else (96, 214, 96), float)
        b.put("Body", X.scale(MID + d * 2.70 + (0, 0, 3.60), d + (0, 0, .25), d * .22 - (0, 0, 1), (1.02, .82)[i % 2], .46, (X.lighter(c, -.25), c, PALE), .09), studs=False)
    for a in (72, 108, 144, 180, -144, -108, -72):          # portholes of light round the hull
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), .06))
        frame, light = X.panel(MID + d * (2.79, 2.79, 0) + (0, 0, 3.75), d, .15, LIGHT, STEEL, "silver", 5 + abs(a), long=1.0)
        b.put("Body", frame, studs=False)
        b.put("BodyGlow", light, studs=False)
    for i in range(12):                                     # the rim of the glass dome is bolted down
        d = np.array((math.sin(math.pi * (i + .5) / 6), -math.cos(math.pi * (i + .5) / 6), 0))
        b.put("Body", X.stud(MID + d * 2.26 + (0, 0, 4.36), d, .11, STEEL, 6), studs=False)
    # ---- the tentacles: the builder's lines, in blocks that get narrower step by step
    for n, (a, reach, rise, r0, swing) in enumerate(((34, 1.25, 1.15, .40, .45), (-34, 1.25, 1.15, .40, -.45), (82, 1.45, .55, .42, .3), (-82, 1.45, .55, .42, -.3), (128, 1.2, .0, .40, .5), (-128, 1.2, .0, .40, -.5), (180, 1.15, .1, .40, .5))):
        a = math.radians(a)
        d, s = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        o = d * 1.02 + (0, 0, 3.55)
        line = F.curve([o + (0, 0, .25), o + d * .75 * reach + (0, 0, -.55), o + d * 1.25 * reach + s * swing * .3 + (0, 0, -1.45), o + d * 1.0 * reach + s * swing * .8 + (0, 0, -2.25), o + d * 1.45 * reach + s * swing + (0, 0, -2.75 + rise)], 9)
        r = np.linspace(r0, r0 * .36, 10)
        for i in range(9):
            t = X.unit(line[i + 1] - line[i])
            x = X.unit(s - t * (s @ t))
            y = np.cross(t, x)
            c = F.ramp([(0, FOLD), (.35, BRAIN), (.75, (60, 214, 190)), (1, CYAN)], i / 8) * (.92 if i % 2 else 1.0)
            w = r[i] * (.75 if i == 8 else 1.0 if i % 2 else 1.14)      # the last one hides in the cuff of the scythe
            ro = lambda q, k: [q + x * e * w * k + y * f * w * .88 * k for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]        # noqa: E731, B023
            z0, z1 = line[i] - t * r[i] * .30, line[i + 1] + t * r[i] * .10
            b.put("Tentacle%d" % (n + 1), X.rings([ro(z0, .86), ro(z0 + t * .05, 1), ro(z1 - t * .05, 1), ro(z1, .86)], [X.lighter(c, .20), c, X.lighter(c, .20)]), studs=False)
