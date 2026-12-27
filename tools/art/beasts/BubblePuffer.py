"""BubblePuffer (Celestial): a living sea mine. A ball of turquoise armour plates with an iron band riveted round it, horns that burn at their tips in every
direction, a brow like a visor and an underjaw with a beak that bites through anchors. The chain it tore itself loose from still hangs from its belly.
MOVE: it draws in its fins and shakes (0 to 0.4 s), blows itself up to 1.35 times its size in two jerks, the horns stand out (0.4 to 0.9 s), holds its breath,
turns once round its upright axis (0.9 to 1.5 s) and lets go: it whizzes a little back and is small again (1.5 to 2.1 s).
EFFECT: at the second jerk long blades of violet light (118, 62, 255) shoot out of Spike1 to Spike6 and Top and fade in 0.4 s; while it lets go a stream of
violet rings (bubbles, small to large) pours out of Mouth and bursts into four-pointed stars."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s15_sea as Y  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, hull, loft, mix, stroke, window  # noqa: E402
AQUA, MINT, DEEP, NIGHT = (56, 212, 204), (158, 248, 232), (20, 120, 158), (42, 30, 104)
WHITE, SHADE, MAW, GUM = (250, 250, 245), (176, 196, 226), (70, 20, 84), (226, 84, 150)
GLOW = (118, 62, 255)
IRON = [(0, (52, 44, 98)), (.5, (104, 96, 168)), (1, (190, 186, 236))]
HORN = [(0, (60, 40, 130)), (.40, (150, 150, 226)), (.75, WHITE), (1, WHITE)]
FIN = [(0, NIGHT), (.35, DEEP), (.70, AQUA), (1, MINT)]
C = np.array((0, 0, 3.3))
hide = X.shade(MINT, AQUA, DEEP)


def build():
    b = F.Beast("BubblePuffer", "Celestial", 7.6, 9.5)
    b.part("Body", None, "part", "hover", tuple(C))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    prof = [(-1.05, 1.86), (-.4, 2.22), (.4, 2.30), (1.1, 2.06), (1.7, 1.56), (2.2, .92), (2.5, .52)]
    body = F.skin([loft([C + (0, y, 0) for y, _ in prof], [(r * 1.04, r * .98, r * .94) for _, r in prof], 12)], 300, .06, 2, True)
    body.paint(lambda c, n: np.where((c[:, 2] < 2.55)[:, None], mix(WHITE, SHADE, np.clip(-n[:, 2] - .2, 0, 1)), np.array(NIGHT, float)))
    body.c = [np.array(MAW, float) if F.normal(q)[1] < -.8 else c for q, c in zip(body.q, body.c)]
    for i, z in enumerate((1.60, 2.08)):                    # folds of the white belly
        body.mark(stroke((0, .6, z), (-1, 0, 0), [(-1.7, .16), (0, 0), (1.7, .22)], (.03, .09, .02)), SHADE, **F.ROUND)
    # ---- armour: six-sided plates over the upper half, the iron band leaves a gap for itself
    seeds = []
    for a, xs in ((1.42, (0, .62, 1.22, 1.80)), (-.35, (.34, 1.02, 1.62)), (.02, (0, .72, 1.40)), (1.95, (.30, .92, 1.4)), (2.35, (0, .5))):
        for w in xs:
            r = np.interp(a, [p[0] for p in prof], [p[1] for p in prof])
            t = w / 1.42
            seeds += [C + (r * math.sin(t) * s, a, r * math.cos(t)) for s in ((1, -1) if w else (1,))]
    b.put("Body", body.plates(seeds, lambda i, p, n: mix(mix(AQUA, MINT, np.clip(n[2], 0, 1) * .8), DEEP, np.clip(.25 - n[2], 0, 1) * .8 + .10 * (i % 3)), .10, .15, .7,
                              keep=lambda p, n: p[2] > 2.50 and abs(p[1] - .70) > .25 and p[1] > -.95 and n[1] > -.8), studs=True)
    b.put("Body", body)
    band = G.strap(body, C + (0, .70, 0), (0, 1, 0), .44, IRON, G.GOLD, .17, 16)
    b.put("Body", band, studs=False)
    for a in (28, 75, 118, 155):
        p, o = G.spot(body, C + (0, .70, 0), (0, 1, 0), a)
        r = G.place(G.rivet(.10), p + o * .16, o)
        b.put("Body", r, G.mirror(r), studs=False)

    # ---- horns in every direction, large, middle, small
    b.part("Spikes", "Body", "part", "follow", tuple(C))
    b.part("SpikesGlow", "Spikes", "glow", glow=GLOW)
    comb = Hr.Comb(body)
    big = [((0, .70, 1), 2.0), ((.78, .72, .74), 1.75), ((1, .60, .06), 1.55), ((.42, -.30, 1), 1.35), ((.85, -.24, .52), 1.20), ((.60, 1.5, .85), 1.45), ((.80, 1.35, -.16), 1.15), ((0, 1.9, .95), 1.15),
           ((.72, .25, -.70), 1.05), ((.30, 1.0, -.95), .90)]
    n = 0
    for d, long in big:
        o = np.array(d, float)
        o = o / np.linalg.norm(o) if abs(o[1]) < .7 or o[1] > .8 else np.array((o[0], o[1] * .30, o[2])) / np.linalg.norm((o[0], o[1] * .30, o[2]))
        p = comb.out(C + (0, .25, 0), o)
        long *= 1.22
        r = .13 + .085 * long
        path = [p - o * .15, p + o * long * .55 + (0, .02 * long, 0), p + o * long + (0, .16 * long, .03)]
        e = G.horn(path, r, HORN, 3, up=(0, -1, .01), keel=.22, upto=.50, socket=IRON)
        c = curve(path, 16)
        tip = F.bare([loft([c[11], c[12], c[14], c[16] + (c[16] - c[14]) * .9], [r * .34, r * .58, r * .34, 0], 5, (0, 1, .01))])
        for s in ((1, -1) if d[0] else (1,)):
            b.put("Spikes", e if s > 0 else G.mirror(e), studs=False)
            b.put("SpikesGlow", tip if s > 0 else G.mirror(tip), studs=False)
            if long > 1.3 and n < 6 and d[0]:
                n += 1
                b.spot("Spike%d" % n, c[16] * (s, 1, 1), "Spikes")
    b.spot("Top", C + (0, .9, 4.2), "Spikes")
    small = [G.thorn(comb.near(C + q)[0], comb.near(C + q)[1], .55, .11, HORN, IRON, 4) for q in ((1.5, 1.05, 1.5), (.35, 1.3, 1.9), (1.9, .05, .55))]
    b.put("Spikes", *small, *[G.mirror(q) for q in small], studs=False)

    # ---- the face is the front of the ball: it turns about the ball's middle, so no gap opens
    H = E.Frame(C, 1.0)
    b.part("Head", "Body", "part", "nod", tuple(C))
    dome = hull([(2.28, -.35, .45), (2.20, -.35, -.36), (1.78, -.35, 1.50), (.80, -.35, 2.22), (1.90, -1.35, .50), (1.86, -1.30, -.36), (1.36, -1.35, 1.36), (.60, -1.4, 1.72), (1.05, -2.20, .50), (.75, -2.12, .98), (1.10, -2.12, -.36)], True)
    brow = hull([(.10, -2.42, .62), (.16, -2.52, .84), (1.15, -2.32, 1.12), (2.02, -1.50, 1.62), (2.52, -.60, 1.95), (2.10, -1.40, 1.16), (1.05, -2.22, .84), (.20, -2.30, .55), (.40, -1.90, 1.28), (1.50, -1.35, 1.66)])
    lip = hull([(0, -2.62, .30), (.72, -2.62, .10), (1.45, -2.10, .02), (2.10, -1.10, .02), (2.16, -1.0, -.42), (1.52, -2.06, -.46), (.74, -2.66, -.40), (0, -2.70, -.36), (.6, -2.1, .4), (1.6, -1.2, .35)], True)
    head = F.skin(H(dome, *both(brow), lip), 520, .05, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MAW, .55, -.2, -.2)
    head.mark([window(H.at((0, -2.5, .1)), (0, 1, 0), [(-2.2, -.10), (2.2, -.10), (2.2, -.6), (-2.2, -.6)], deep=2.2)], WHITE, False, least=-.3)
    for x, z, q in ((1.75, .55, .20), (1.98, .20, .15), (1.55, .20, .12), (.42, 1.75, .20), (1.05, 1.62, .16)):
        head.mark([window(H.at((x, -1.6, z)), (-.5 if z < 1 else 0, .8, -.2 if z < 1 else -.8), [(q * math.cos(t), q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]], up=(0, .3, 1), deep=1.2)], NIGHT)
    E.eyes(b, head, H, (1.16, -2.12, .56), (-.42, .90, -.06), NIGHT, GLOW, DEEP, 1.85)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    for s in (1, -1):                                       # nostrils like slits
        b.solid("HeadFace", H(hull([(s * x, y, z) for x, y, z in ((.12, -2.60, .34), (.28, -2.58, .44), (.24, -2.62, .28), (.18, -2.40, .34))])), NIGHT)
    edge = [(0, -2.60, -.36), (.70, -2.56, -.38), (1.44, -1.98, -.40), (2.02, -1.05, -.38), (2.04, -.7, -.36)]
    g = curve(edge, 8)
    lip_ = [.04, .09] + [.13] * 13 + [.09, .04]
    b.solid("HeadFace", H(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), lip_, 5)), GUM)
    beak = lambda x0, x1, z0, z1, y, q=1: hull([(x, y + d, z) for x, z, d in ((x0, z0, .10), (x1, z0, .20), (x0, z0, -.12), (x1, z0, -.06), (x0 + .03, z1, -.05), (x1 - .10, z1 - .10 * q, .02), (x0 + .05, z1 * .55 + z0 * .45, -.20), (x1 - .05, z1 * .55 + z0 * .45, -.12))])         # noqa: E731
    b.solid("HeadFace", H(*both(beak(.03, .66, -.36, -1.20, -2.56, -5.6))), WHITE)                                      # the beak: two plates above, two below
    b.solid("HeadFace", H(*X.teeth([(.80, -2.48, -.40), (1.45, -1.92, -.42), (1.95, -1.05, -.40)], 5, (.50, .30), (.13, .10), 0, .05, -1)), WHITE)

    hinge = (0, -.45, -.55)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 25)
    jaw = F.skin(J(hull([(2.02, -.55, -.52), (1.86, -.50, -1.10), (1.40, -.45, -1.62), (2.00, -1.45, -.56), (1.55, -2.30, -.56), (.80, -2.92, -.54), (.70, -2.90, -1.05), (1.45, -2.05, -1.30), (.90, -1.55, -1.82), (.35, -2.55, -1.50)], True),
                     *both(hull([(1.95, -.9, -.60), (2.26, -1.15, -.66), (1.98, -1.85, -.66), (1.55, -1.85, -1.15), (1.9, -1.0, -1.15)]))), 260, .05, 1, True).paint(hide)
    jaw.c = [np.array(WHITE if F.normal(q)[2] < -.25 else c, float) for q, c in zip(jaw.q, jaw.c)]
    E.maw(jaw, H, E.tongue_way(25), MAW, .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    rim = [(0, -2.88, -.54), (.78, -2.80, -.54), (1.50, -2.22, -.54), (1.90, -1.40, -.54), (1.92, -.75, -.52)]
    g = curve(rim, 8)
    b.solid("JawFace", J(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), lip_, 5)), GUM)
    b.solid("JawFace", J(*both(beak(.05, .74, -.56, -.30, -2.80, -6))), WHITE)
    b.solid("JawFace", J(*X.teeth([(.86, -2.72, -.54), (1.46, -2.20, -.54), (1.88, -1.35, -.54)], 5, (.56, .30), (.14, .10), 0, .10, 1)), WHITE)
    b.solid("JawFace", J(loft([(0, -.7, -.50), (0, -1.4, -.36), (0, -2.0, -.34), (0, -2.35, -.42)], [(.60, .10), (.62, .15), (.48, .13), (.22, .06)], 7)), GUM)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", J(gem((0, -.95, .05), (0, -1, .3), 6, .52, .26, .16)), GLOW)
    chin = G.crest(jaw, [J((np.array([(0, y, z)]), []))[0][0][0] for y, z in ((-2.85, -1.2), (-2.2, -1.9), (-1.2, -2.1))], 4, .85, HORN, "blade", lean=.25)
    b.put("Jaw", chin, studs=False)

    # ---- fins: webbed fans
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Fin" + tag, "Body", "part", "flap", (2.05 * s, -.10, 2.75))
        roots = [(2.02, -.42 + .20 * i, 2.98 - .16 * i) for i in range(5)]
        tips = [(3.35, -.55, 3.72), (3.78, -.12, 3.20), (3.82, .42, 2.58), (3.52, .86, 2.02), (3.02, 1.12, 1.62)]
        q = Hr.join([G.sail(roots, tips, .085, FIN, IRON, .26), F.bare([blob((2.02, -.02, 2.68), (.34, .56, .46), (30, 0, 0))]).paint(lambda c, n: np.tile(np.array(DEEP, float), (len(c), 1)))])
        b.put("Fin" + tag, q if s > 0 else G.mirror(q), studs=False)
    b.part("Tail", "Body", "part", "swish", (0, 2.35, 3.3))
    b.put("Tail", F.skin([blob((0, 2.42, 3.3), (.50, .40, .56)), loft([(0, 2.4, 3.3), (0, 2.95, 3.32), (0, 3.35, 3.35)], [(.48, .54), (.30, .44), (.20, .50)], 7)], 90, .05).paint(hide))
    b.put("Tail", G.sail([(0, 3.18, 3.78 - .22 * i) for i in range(5)], [(0, 3.95, 5.05), (0, 4.42, 4.25), (0, 4.50, 3.38), (0, 4.40, 2.52), (0, 3.92, 1.72)], .10, FIN, IRON, .28), studs=False)
    ring = G.strap(F.bare([loft([(0, 2.4, 3.3), (0, 3.4, 3.35)], [(.42, .52), (.22, .50)], 8)]), (0, 2.95, 3.32), (0, 1, 0), .22, IRON, G.GOLD, .10, round_=True)
    b.put("Tail", ring, studs=False)

    # ---- the torn chain of the mine, a sea star and barnacles that found a home
    b.part("Chain", "Body", "part", "sway", (0, .70, 1.12))
    b.put("Chain", G.place(G.jewel(.30, WHITE, IRON, n=8), (0, .70, 1.14), (0, 0, -1), (0, 1, 0)), studs=False)
    b.put("Chain", G.chain([(0, .70, 1.10), (.05, .74, .60), (.22, .86, .05), (.52, 1.10, -.45)], .46, IRON), studs=False)
    b.solid("Chain", [M.hoop((.60, 1.18, -.66), (.5, -1, .1), .24, .07, .07, 8, 120, 250, 1)], (104, 96, 168))
    p, o = comb.near(C + (-1.25, 1.35, 1.35))
    b.put("Body", Y.seastar(p + o * .12, o, .62, [(0, (190, 60, 130)), (.6, GUM), (1, (255, 190, 214))], dots=WHITE), studs=False)
    b.put("Body", G.barnacles(body, [(1.9, 1.15, 2.7), (-2.0, -.2, 2.6), (1.0, 1.6, 1.9), (-1.0, .1, 1.3)], .19, [(0, SHADE), (1, WHITE)], NIGHT), studs=False)

    b.part("Bubbles", "Body", "glow", "orbit", tuple(C), GLOW)
    for a, z, r, q in ((.9, 2.0, 3.3, .30), (2.3, -1.2, 3.6, .20), (3.6, 1.8, 3.4, .32), (5.3, -1.5, 3.3, .24)):
        p = C + (r * math.sin(a), -r * math.cos(a), z)
        b.solid("Bubbles", Y.bubble(p, q, (math.sin(a), -math.cos(a), .1)), GLOW)
    b.spot("Mouth", H.at((0, -2.6, -.6)), "Head")
    return b
