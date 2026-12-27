"""WishingStarfish (Cosmic): a colossus in the shape of a star. Two of its five arms are legs, two are fists, the fifth is bent forward over its one eye like
the hood of a king. Its armour is of old gold, night shines between the plates, scallop shells lie on its shoulders. Over its raised hand floats the wish star.
MOVE: it bends its knees and closes the eye (0 to 0.5 s), then it turns once like a wheel in its own plane, arms and legs stretched (0.5 to 1.2 s), lands with
both feet, throws the raised arm up and opens the eye wide (1.2 to 1.5 s); it stands (to 2.3 s).
EFFECT: while it turns the five Point spots draw a ring of cyan light (90, 240, 255); at the landing a flat star with five points runs over the ground from its
feet; the wish star rises from Wish, leaves a straight trail 2 heights long and bursts into eight four-pointed stars that sink slowly."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s15_sea as Y  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, curve, gem, hull, loft  # noqa: E402

CREAM, STRAW, AMBER = (255, 240, 176), (255, 214, 100), (214, 140, 44)
NIGHT, NAVY, SEA = (22, 26, 78), (42, 56, 138), (64, 104, 200)
WHITE, GLOW = (255, 255, 245), (60, 224, 255)
GOLDEN = [(0, AMBER), (.5, STRAW), (1, CREAM)]
SHELL = [(0, (200, 110, 120)), (.45, (255, 196, 170)), (.8, WHITE), (1, WHITE)]
plate_ = X.shade((255, 244, 176), (255, 222, 116), (242, 172, 66))
trim = X.shade((255, 255, 250), (250, 244, 232), (196, 190, 214))
flesh = X.shade(SEA, NAVY, NIGHT)
C = np.array((0, 0, 4.35))


def frame(c, i, front=(0, -1, 0)):
    """direction, front and side of an arm at point i of its line"""
    t = Y.unit(c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)])
    o = Y.unit(np.array(front, float) - t * (np.array(front, float) @ t))
    return t, o, np.cross(t, o)


def arm(b, names, path, r0, r1, joint, plates, lip=1.0, front=(0, -1, 0), tip=True, gems=(1,)):
    """one arm of the star in its rigid parts: flesh, armour plates that slide over each other (large, middle, small), blades at their sides, a groove of light
    and sucker feet behind. names = (upper part, lower part or None), joint = where the lower part begins (share of the length)"""
    m = 12
    c = curve(path, m)
    w = r1 + (r0 - r1) * (1 - np.linspace(0, 1, m + 1)) ** .85
    cut = int(round(joint * m))
    own = lambda i: names[0] if names[1] is None or i < cut else names[1]                                      # noqa: E731
    for name, a, z in ((names[0], 0, cut if names[1] else m), (names[1], cut, m)):
        if name:
            body = [loft(c[a:z + 1], [(q, q * .82) for q in w[a:z + 1]], 8, frame(c, (a + z) // 2, front)[1])]
            b.put(name, F.skin(body + [blob(c[a], (w[a] * .98,) * 3)], 90 if names[1] else 130, .06, 1).paint(flesh))
            if name + "Glow" not in b.pet.parts:
                b.part(name + "Glow", name, "glow", glow=GLOW)
            back = [c[i] - frame(c, i, front)[1] * w[i] * .84 for i in range(a, z + 1)]
            b.solid(name + "Glow", [loft(back, [(w[i] * .16, .04) if i < m else (.03, .02) for i in range(a, z + 1)], 4, frame(c, (a + z) // 2, front)[1])], GLOW)
    for q, i in ((q, i) for i in range(1, m - 1, 2) for q in X.suckers(c, w, tuple(-frame(c, i, front)[1]), i, m, .30, .52)):
        b.solid(own(i), [q], (226, 214, 255))
    edges = np.linspace(.05, .97, plates + 1) ** .92 * m
    for k in range(plates)[::-1]:
        a, z = edges[k], edges[k + 1]
        at = lambda s: np.array([np.interp(s, range(m + 1), c[:, j]) for j in range(3)])                          # noqa: E731
        i = int((a + z) / 2)
        t, o, s = frame(c, i, front)
        wa, wz = np.interp(a, range(m + 1), w), np.interp(z, range(m + 1), w)
        p, q, over = at(a + .20 * (z - a)), at(z), (at(z) - at(a)) * .10
        big = 1.0 + .05 * (k % 2)
        rows = [p + s * x * wa + o * y * wa for x, y in ((-.88, .36), (.88, .36), (-.62, .98), (.62, .98), (0, 1.24))]
        rows += [q + over + s * x * wz * big + o * y * wz * big for x, y in ((-1.04, .22), (1.04, .22), (-.70, 1.10), (.70, 1.10))] + [q + over * 3.2 + o * wz * 1.46]
        b.solid(own(i), [hull(rows)], plate_)
        band = [q + over * e + s * x * wz * big + o * y * wz * big for e in (-.2, 1.25) for x, y in ((-1.09, .16), (1.09, .16), (-.74, 1.13), (.74, 1.13))] + [q + over * 3.6 + o * wz * 1.50, q + over * .6 + o * wz * 1.50]
        b.solid(own(i), [hull(band)], trim)
        for e in (1, -1):                                   # a nail on each side of the rim, a chevron cut into the plate in the colour of the night
            b.put(own(i), G.place(G.rivet(.05 + wz * .05, GOLDEN), q + over * .6 + s * e * wz * big * .84 + o * wz * big * .76, o + s * e * 1.1, t), studs=False)
            if wz > .42:
                lay = lambda f, x, y: (p * (1 - f) + q * f) + s * e * x * (wa * (1 - f) + wz * f) + o * y * (wa * (1 - f) + wz * f)                      # noqa: E731,B023
                b.solid(own(i), [hull([lay(f + g, x, y + h) for f, x, y in ((.46, .0, 1.37), (.22, .56, 1.12)) for g in (0, .13) for h in (-.16, .02)])], NIGHT)
        for e in (1, -1) if k % 2 == 0 else ():
            f = G.fin(p * .25 + q * .75 + s * e * wz * 1.02 + o * wz * .15, s * e + t * .75, t, (.35 + wz * .75) * lip, wz * .32, GOLDEN, "blade", .45)
            b.put(own(i), f, studs=False)
        if k in gems:
            solid, light = G.split(G.place(G.jewel(max(wz * .24, .10), GLOW, [(0, AMBER), (1, CREAM)], GLOW), p * .45 + q * .55 + o * (wa * .5 + wz * .5) * 1.22, o + t * .1, -t), GLOW)
            b.put(own(i), solid, studs=False)
            b.put(own(i) + "Glow", light, studs=False)
    if tip:                                                 # the point of the arm is a crystal of light
        t, o, s = frame(c, m, front)
        b.solid(own(m) + "Glow", [loft([c[m] - t * .15, c[m] + t * r1 * .9, c[m] + t * r1 * 2.9], [r1 * .80, r1 * .92, 0], 5, o)], GLOW)
        b.solid(own(m), [loft([c[m] - t * r1 * .9, c[m] - t * r1 * .5, c[m] + t * r1 * .25, c[m] + t * r1 * .4], [r1 * 1.05, r1 * 1.34, r1 * 1.30, r1 * .95], 8, o)], trim)
    return c, w


def build():
    b = F.Beast("WishingStarfish", "Cosmic", 8.0, 11.0)
    b.part("Body", None, "part", "breathe", tuple(C))
    b.part("BodyFace", "Body", "face")
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    five = [(math.sin(math.radians(72 * i)), math.cos(math.radians(72 * i))) for i in range(5)]
    core = hull([(x * q, y, C[2] + z * q) for x, z in five for q, y in ((1.62, .0), (1.25, -.62), (1.25, .62))] + [(0, -.95, C[2] + .1), (0, .95, C[2])])
    body = F.skin([core], 170, .06, 1, True).paint(flesh)
    b.put("Body", body)

    # ---- the arms
    for name, up, mo, piv in (("Head", "Body", "nod", (0, 0, 5.4)), ("ArmL", "Body", "wave", (1.15, 0, 4.75)), ("ForeL", "ArmL", "wave", (2.72, -.32, 4.95)), ("ArmR", "Body", "wave", (-1.15, 0, 4.8)), ("ForeR", "ArmR", "wave", (-2.65, -.12, 5.62))):
        b.part(name, up, "part", mo, piv)
    arm(b, ("Head", None), [(0, .05, 5.15), (0, .02, 6.1), (0, -.22, 7.1), (0, -.85, 8.0), (0, -1.45, 8.35)], 1.10, .24, 1, 4, gems=(0, 2))
    cl, _ = arm(b, ("ArmL", "ForeL"), [(.95, 0, 4.70), (1.95, -.10, 5.02), (2.95, -.45, 4.85), (3.55, -1.15, 4.20), (3.62, -1.95, 3.55)], 1.02, .27, .5, 5, gems=(3,), front=(.25, -1, .5))
    cr, _ = arm(b, ("ArmR", "ForeR"), [(-.95, 0, 4.75), (-1.95, -.05, 5.12), (-2.85, -.18, 5.85), (-3.25, -.45, 6.85), (-3.15, -.75, 7.75)], 1.02, .27, .5, 5, gems=(3,))
    for s, tag, dy in ((1, "L", -.35), (-1, "R", .35)):
        hip, knee = (.72 * s, 0, 3.55), (1.42 * s, -.28 + dy * .5, 2.10)
        b.part("Leg" + tag, "Body", "part", "leg", hip)
        b.part("Shin" + tag, "Leg" + tag, "part", "shin", knee)
        arm(b, ("Leg" + tag, "Shin" + tag), [(.62 * s, 0, 3.75), (1.10 * s, -.18 + dy * .2, 2.85), (1.46 * s, -.28 + dy * .5, 2.0), (1.68 * s, -.10 + dy * .8, 1.15), (1.86 * s, -.12 + dy, .40)], 1.05, .50, .5, 4, tip=False, gems=(1,))
        x, y = 1.92 * s, -.25 + dy                          # boots with three points
        b.solid("Shin" + tag, [hull([(x + p, y + q, z) for p, q, z in ((-.62, .62, 0), (.62, .62, 0), (-.80, -.30, 0), (.80, -.30, 0), (-.48, .50, .62), (.48, .50, .62), (-.62, -.35, .42), (.62, -.35, .42), (0, -.55, .55), (0, -.65, 0))])], plate_)
        b.solid("Shin" + tag, [M.hoop((x - .04 * s, y + .12, .60), (0, .08, 1), .54, .09, .10, 10, bevel=1)], trim)
        for k, q in ((-.50, .8), (0, 1.0), (.50, .8)):
            b.put("Shin" + tag, G.claw([(x + k, y - .25, .26), (x + k * 1.12, y - .75 * q, .36), (x + k * 1.2, y - 1.25 * q, .03)], .24 * q, [(0, AMBER), (.5, CREAM), (1, WHITE)], up=(0, 0, 1)), studs=False)
        b.spot("Point" + tag, (1.95 * s, -.4, .1), "Shin" + tag)

    # ---- the eye: a setting like the sun, a lens of light, a slit, a heavy brow and under-lid
    e = C + (0, -1.02, .02)
    b.solid("Body", [loft([e + (0, y, 0) for y in (.55, .0, -.16, -.14)], [1.05, 1.22, 1.08, .80], 10, (0, 0, 1))], trim)
    b.solid("Body", [loft([e + (0, y, 0) for y in (.1, -.20, -.21)], [.86, .86, .5], 10, (0, 0, 1))], NIGHT)
    b.put("Body", Y.rays(e + (0, .02, 0), (0, -1, 0), 1.06, .50, 10, .26, GOLDEN, start=36, sizes=(1, .55), shape="scale"), studs=False)
    lens = [(0, .52), (.36, .44), (.66, .20), (.74, -.04), (.42, -.40), (0, -.52)]
    halves = [np.array([e + (x * s, -.20, z) for x, z in lens]) for s in (1, -1)]
    halves = [h if F.normal(h)[1] < 0 else h[::-1] for h in halves]
    eye = F.Skin([q for h in halves for q in F.raise_([h], .16, .9)])
    eye.c = [np.array(GLOW, float)] * len(eye.q)
    b.put("BodyGlow", eye)
    b.solid("BodyFace", [hull([e + (x, y, z) for x, z in ((0, .42), (.13, .05), (-.13, .05), (0, -.40)) for y in (-.30, -.41)])], NIGHT)
    Y.lids(b, eye, STRAW)
    for s in (1, -1):
        b.solid("Body", [hull([e + (x * s, y, z) for x, y, z in ((.02, -.62, .30), (.02, -.40, .74), (.60, -.52, .52), (1.10, -.30, .92), (1.24, .0, 1.12), (.95, -.10, .50), (.02, -.05, .30), (.02, -.05, .80), (1.1, .2, .7), (.50, -.30, .98))])], plate_)
        b.solid("Body", [hull([e + (x * s, y, z) for x, y, z in ((.10, -.42, -.62), (.70, -.38, -.46), (1.06, -.18, -.12), (1.06, .05, -.30), (.12, -.10, -.98), (.72, -.08, -.86), (.10, -.05, -.60), (.8, .1, -.4))])], plate_)
    b.solid("Body", [gem(e + (0, -.62, .56), (0, -1, .25), 4, .34, .11, .10)], trim)
    # ---- back: a round shield of shell, coral that has grown on it
    b.put("Body", Y.shell((0, .86, C[2] - 1.15), (0, 1, .10), (0, 0, 1), 2.35, SHELL, 7, 150, .20, .10, rows=3), studs=False)
    for s, p, look in ((1, (1.45, -.25, 6.02), (.10, -.55, 1)), (-1, (-1.50, -.30, 6.12), (-.55, -.55, 1))):          # shells on both shoulders
        name = "ArmL" if s > 0 else "ArmR"
        b.put(name, Y.shell(np.array(p) + (-.35 * s, 0, .05), look, (s, 0, .10), 1.75, SHELL, 7, 165, .34, -.22, .08, rows=3), studs=False)
        b.put(name, Y.pearl(np.array(p) + (-.30 * s, -.20, .22), .24), studs=False)
    ends = []
    CORAL = [(0, (180, 50, 90)), (1, (255, 128, 130))]
    b.put("Body", Y.tree((.95, .75, 5.25), (.35, .45, 1), (1, .2, 0), .72, .16, 2, CORAL, [(0, (255, 210, 190)), (1, WHITE)], 40, seed=5, ends=ends), studs=False)
    b.put("Body", Y.spire((-1.05, .62, 5.35), (-.45, .35, 1), 1.15, .34, SHELL, 4, 6), Y.spire((-1.42, .55, 5.12), (-1, .30, .55), .72, .24, SHELL, 3, 5), studs=False)
    b.put("LegL", G.barnacles(F.bare([loft([(.70, 0, 3.6), (1.46, -.28, 2.0)], [1.0, .80], 10)]), [(1.95, .25, 2.9), (1.6, .75, 2.6)], .19, [(0, (150, 150, 190)), (1, WHITE)], NIGHT), studs=False)
    b.put("Head", G.barnacles(F.bare([loft([(0, .05, 5.15), (0, .02, 6.1), (0, -.22, 7.1)], [1.05, .86, .62], 10)]), [(-.8, .45, 6.0), (.6, .4, 6.8)], .17, [(0, (150, 150, 190)), (1, WHITE)], NIGHT), studs=False)
    b.put("LegR", Y.seastar((-1.62, .35, 2.75), (-.8, .5, .2), .48, [(0, (170, 50, 90)), (1, (255, 140, 140))], dots=WHITE), studs=False)
    skirt = G.plaque([(-.62, .30), (.62, .30), (.50, -.45), (0, -1.15), (-.50, -.45)], [(0, AMBER), (.5, STRAW), (1, CREAM)], [(0, NIGHT), (1, NAVY)], .10, .14, .16, bend=.2)
    b.put("Body", G.place(skirt, (0, -.88, 3.12), (0, -1, .10)), studs=False)          # a tasset with a pearl
    b.put("Body", Y.pearl((0, -1.22, 3.02), .20, n=7), studs=False)

    # ---- the wish star over its hand, and a ring of small ones round its waist
    h = cr[-1] + (0, -.05, 1.35)
    b.part("Wish", "ForeR", "glow", "float", tuple(h), GLOW)
    b.solid("Wish", [gem(h, (0, -1, .1), 5, .66, .28, .24)], GLOW)
    b.part("Ring", "Body", "part", "spin", tuple(C - (0, 0, .95)))
    b.part("RingGlow", "Ring", "glow", glow=GLOW)
    for i in range(10):
        a = 2 * math.pi * (i + .5) / 10
        d = np.array((math.sin(a), -math.cos(a), 0))
        p = C - (0, 0, .95) + d * 3.45
        if i % 2:
            b.solid("Ring", [gem(p, d, 5, .30, .14, .12)], plate_)
        else:
            b.solid("RingGlow", [gem(p, d, 4, .34, .10, .10)], GLOW)
    b.spot("Wish", h, "ForeR")
    b.spot("Eye", e + (0, -.5, 0), "Body")
    b.spot("PointTop", (0, -1.6, 8.5), "Head")
    b.spot("PointArmL", cl[-1], "ForeL")
    b.spot("PointArmR", cr[-1], "ForeR")
    return b
