"""CosmicLion (Sacred): a prowling, roaring star lion. Moonlight fur, a mane of night sky, the constellation Leo in gold on its flanks."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, gem, horn, hull, loft, mix, move, star, stroke, window  # noqa: E402

FUR, SHADE, GOLD, DARK = (246, 240, 236), (168, 158, 214), (246, 172, 34), (44, 30, 74)
NIGHT, VIOLET, ROSE = (38, 26, 104), (112, 52, 206), (226, 92, 232)
LIGHT = (120, 236, 255)
MANE = [[(0, VIOLET), (.35, (150, 62, 224)), (.75, ROSE), (1, (255, 196, 250))], [(0, NIGHT), (.35, VIOLET), (.8, (176, 74, 232)), (1, ROSE)], [(0, (66, 38, 158)), (.4, VIOLET), (.8, (160, 68, 228)), (1, (206, 84, 232))]]


def fur(c, n):
    """light on the back, lavender where it turns under"""
    return mix(FUR, SHADE, np.clip(.30 - .62 * n[:, 2], 0, 1) ** 1.2)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (140, 240))
    s = 1 if hip[0] > 0 else -1
    up.paint(fur)
    low.paint(fur)
    low.mark(F.below(.98), GOLD, **F.ROUND)
    low.mark(F.below(.86), NIGHT, **F.ROUND)
    look, mid = (-s, 0, 0), np.array(hip) * .62 + np.array(knee) * .38
    if tag[0] == "H":
        up.mark(F.at(mid + (0, -.12, .12), star((0, 0, 0), look, 4, .46, .14)), GOLD, False)
    else:
        for i in range(2):
            up.mark(stroke(mid + (0, 0, -.32 * i), look, [(-.6, .16), (0, .02), (.5, -.12)], (.17, .13, .02)), GOLD, False)
    b.leg(tag, hip, knee, up, low)
    if tag[0] == "F":                                       # a tuft behind the elbow
        k = np.array(knee) + (0, .30, .30)
        b.put("Leg" + tag, H.fur(up, [[k + (-.30, 0, -.05), k + (.30, 0, -.05)], [k + (-.26, .06, .26), k + (.26, .06, .26)]], (0, .55, -1), .62, 3, MANE[1], lift=1.3, curl=.12), studs=False)
    b.solid("Shin" + tag, claws, GOLD)


def build():
    b = F.Beast("CosmicLion", "Sacred", 7.6, 8.5)

    # ---- body
    b.part("Body", None, "part", "breathe", (0, .2, 2.75))
    body = F.skin([
        loft([(0, -2.05, 2.62), (0, -1.55, 2.56), (0, -.7, 2.58), (0, .3, 2.68), (0, 1.1, 2.80), (0, 1.75, 2.88), (0, 2.25, 2.88)],
             [(.6, .6, .7), (.98, .74, 1.1), (1.04, .74, 1.12), (.9, .66, .84), (.76, .62, .64), (.84, .72, .7), (.62, .60, .56)], 8, square=.86),
        *both(blob((.56, -1.10, 3.12), (.42, .72, .46), (6, 0, 0)), blob((.62, 1.6, 2.98), (.48, .8, .66)), blob((.24, -1.95, 2.2), (.56, .5, .8), (-14, 0, 0))),
        loft([(0, -1.3, 2.8), (0, -2.0, 3.0), (0, -2.6, 3.2)], [.86, .84, .74], 8)], 400, sym=True)
    body.paint(fur)
    # the night sky runs down its back like a cape: jagged, with a gold rim
    look = (-1, 0, 0)
    teeth = [(y, .62 + .20 * math.cos(2.4 * i)) for i, y in enumerate(np.linspace(-.7, 1.9, 5))]
    for wide, long, col in ((.115, .16, GOLD), (0, 0, NIGHT)):
        body.mark([window((0, .6, 3.95), look, [(-2.4, .6), (2.4, .6), (2.4, -.72 - wide), (-2.4, -.72 - wide)])], col, **F.ROUND)
        for y, d in teeth:
            body.mark([window((0, y, 3.25), look, [(-.31 - wide, .06), (.31 + wide, .06), (.02, -d - long)])], col, **F.ROUND)
    b.put("Body", body)

    # ---- legs: one paw reaches forward, as a cat on the prowl
    front, hind = ((.50, .66), .40, .31), ((.52, .80), .42, .27)
    leg(b, "FL", (.88, -1.35, 2.42), (1.12, -1.20, 1.46), (1.10, -1.98, .70), (1.10, -2.42), front)
    leg(b, "FR", (-.88, -1.35, 2.42), (-1.12, -.66, 1.42), (-1.08, -.92, .70), (-1.08, -1.22), front)
    leg(b, "HL", (.74, 1.55, 2.72), (.96, 1.12, 1.62), (.94, 2.12, .96), (.96, 1.92), hind)
    leg(b, "HR", (-.74, 1.55, 2.72), (-.96, .92, 1.62), (-.94, 1.72, .92), (-.96, 1.46), hind)

    # ---- head, built round its hinge and set in place at the end
    P, K = np.array((0, -2.86, 3.32)), 1.22

    def h(*shapes):
        return [(s[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Body", "part", "nod", tuple(P + (0, .25, 0)))
    skull = hull([(.40, .45, .66), (.46, -.42, .70), (.70, -.02, .30), (.72, -.50, .10), (.50, .40, -.30), (.46, -.55, -.22)], True)
    muzzle = hull([(.27, -.45, .46), (.19, -1.26, .30), (.24, -1.42, .12), (.35, -1.30, -.02), (.36, -1.22, -.17), (.27, -1.40, -.15), (.46, -.5, -.18)], True)
    bridge = hull([(.17, -.40, .72), (.15, -1.20, .36), (.21, -1.1, .2), (.26, -.4, .4)], True)
    brow = hull([(.10, -.62, .50), (.16, -.86, .50), (.62, -.60, .74), (.70, -.30, .80), (.66, -.44, .58), (.14, -.80, .38), (.40, -.2, .72)])
    cheek = hull([(.50, -.70, .06), (.80, -.30, .16), (.84, -.10, -.18), (.62, -.55, -.26), (.42, -.4, -.1)])
    head = F.skin(h(skull, muzzle, bridge, *both(brow, cheek)), 460, .04, 1, True)
    head.paint(fur)
    roof = lambda c, n: n[2] < -.55 and c[1] < P[1] - .42 * K and c[2] < P[2]                                                 # noqa: E731
    head.c = [np.array((124, 34, 70), float) if roof(q.mean(0), F.normal(q)) else c for q, c in zip(head.q, head.c)]
    look = np.array((-.42, .88, -.18))                                                                          # into the face, onto the L eye
    eye = P + np.array((.40, -.70, .33)) * K
    head.mark([window(eye, look, [(-.34, -.10), (-.20, .16), (.30, .28), (.34, .0), (.05, -.22)], deep=.9)], DARK)
    head.mark(stroke(P + np.array((.5, -.6, .7)) * K, (-.2, .8, -.55), [(-.40, -.10), (0, .10), (.34, .30)], (.05, .17, .03), deep=.8), GOLD)
    head.mark([window(P + np.array((0, -1.4, .2)) * K, (0, 1, 0), [(-.24, .16), (.24, .16), (.12, -.14), (-.12, -.14)], deep=.3)], DARK, False)
    for i, z in enumerate((.02, -.16)):
        head.mark(stroke(P + np.array((.7, -.3, .1)) * K, (-.95, .3, 0), [(-.32, z), (.02, z + .05), (.34, z + .16)], (.02, .11, .05), deep=.7), GOLD)
    b.part("HeadFace", "Head", "face")
    glow = b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    light = head.inlay([window(eye, look, [(-.20, -.07), (-.12, .07), (.20, .17), (.20, .02), (.02, -.10)], deep=.9)], LIGHT, .035)
    b.put("HeadGlow", light)
    b.solid("HeadGlow", h(gem((0, -.74, .60), (0, -.62, .78), 4, .25, .08, .10)), LIGHT)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, SHADE)
    fang = both(horn([(.25, -1.28, -.08), (.27, -1.36, -.30), (.25, -1.30, -.52)], .085, 5, 3, up=(0, 1, 0), full=.45))
    small = [q for i in range(5) for q in both(horn([(.33 + .025 * i, -1.10 + .13 * i, -.12), (.33 + .025 * i, -1.10 + .13 * i, -.30)], .055, 4, 1, up=(0, 1, 0), full=0))]
    front_ = [horn([(x, -1.38, -.10), (x, -1.39, -.25)], .05, 4, 1, up=(0, 1, 0), full=0) for x in (-.13, -.045, .045, .13)]
    b.solid("HeadFace", h(*fang, *small, *front_), (255, 252, 240))

    # ---- jaw, wide open
    hinge = np.array((0, -.34, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(P + hinge * K))
    open_ = lambda *q: h(*[move(s, rot=(27, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.42, -.22, -.18), (.40, -.30, -.52), (.27, -1.24, -.22), (.25, -1.30, -.36), (.18, -1.18, -.58), (.46, -.55, -.24)], True),
                       horn([(0, -1.05, -.42), (0, -1.20, -.72), (0, -1.02, -1.0)], .22, 5, 4, up=(0, 1, 0)))[:1], 240, .035, 1, True)
    jaw.paint(fur)
    a = math.radians(27)
    jaw.c = [np.array((124, 34, 70), float) if F.normal(q) @ np.array((0, -math.sin(a), math.cos(a))) > .8 else c for q, c in zip(jaw.q, jaw.c)]
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(horn([(.15, -1.20, -.26), (.15, -1.24, -.08), (.14, -1.18, .08)], .07, 5, 4, up=(0, 1, 0))),
                             *[q for i in range(4) for q in both(horn([(.28 + .03 * i, -1.02 + .14 * i, -.24), (.28 + .03 * i, -1.02 + .14 * i, -.07)], .05, 4, 1, up=(0, 1, 0), full=0))]), (255, 252, 240))
    b.solid("JawFace", open_(loft([(0, -.35, -.20), (0, -.75, -.13), (0, -1.10, -.14), (0, -1.22, -.2)], [(.22, .06), (.22, .08), (.17, .07), (.08, .03)], 6)), (240, 92, 128))

    # ---- mane: one mass round head and shoulders, combed back and down from the parting
    b.part("Mane", "Head", "part", "ruffle", tuple(P + (0, .3, .1)))
    b.part("ManeGlow", "Mane", "glow", glow=LIGHT)
    m = lambda y, z: tuple(P + (0, y, z))                                                                       # noqa: E731
    core = H.volume([m(-.34, .02), m(-.10, .02), m(.55, .02), m(1.25, -.12), m(1.95, -.35), m(2.45, -.5)],
                    [(.98, .98, 1.02), (1.24, 1.22, 1.32), (1.42, 1.40, 1.55), (1.46, 1.22, 1.50), (1.16, .92, 1.10), (.6, .5, .6)], (60, 34, 140))
    rings = [(m(-.14, .02), 13, 2.2, MANE[1]), (m(.45, .02), 13, 2.3, MANE[1]), (m(1.0, 0), 13, 1.9, MANE[2])]
    hair, _ = H.mane(core, rings, MANE[1], "lock", fall=.55, part=.12, seed=4, thick=.52, strands=2)
    line = [m(-.42, .90), tuple(P + (.50, -.40, .92)), tuple(P + (.95, -.36, .55)), tuple(P + (1.04, -.34, .0)), tuple(P + (.80, -.34, -.50)), tuple(P + (.52, -.32, -.90)), tuple(P + (.15, -.25, -1.15))]
    frame, _ = H.face(core + head, line, 7, 1.6, MANE[0], seed=2, strands=0)
    fore, _ = H.row(head, [P + (.10, -.36, .90), P + (.46, -.34, .88)], (.55, -1, -.2), 2, .85, MANE[0], seed=5, both=True, lift=1.3, curl=.08, thick=.5)
    crown, _ = H.row(core + head, [P + (-.52, -.34, .92), P + (0, -.40, .92), P + (.52, -.34, .92)], (0, 1, .5), 3, 1.5, MANE[0], seed=6, lift=1.4, thick=.5, sizes=(.8, 1, .8))
    # the beard grows out of the mane below the jaw: long locks that meet in the middle, the lowest one longest
    way = lambda p, n: np.array((-p[0] * .9, -.45, -1))                                                         # noqa: E731
    beard, _ = H.row(core, [P + (.62, -.30, -.78), P + (.34, -.34, -.95), P + (.10, -.34, -1.0)], way, 3, 1.35, MANE[0], seed=7, both=True, drop=1.5, thick=.55, full=1.5, sizes=(.72, .88, 1))
    b.put("Mane", hair, frame, fore, crown, beard, studs=False)

    # ---- ears lie in the mane
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.42, -.16, .56), (.84, -.06, .42), (.96, .0, 1.14), (.68, .04, 1.06), (.66, .22, .56)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(P + np.array((.60 * s, .1, .60)) * K))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(fur))

    # ---- tail with a star at its end
    b.part("Tail", "Body", "part", "swish", (0, 2.15, 3.12))
    hair, _, end = H.tail([(0, 2.0, 3.1), (.12, 2.75, 3.10), (.52, 3.35, 3.0), (.92, 3.75, 3.5), (.95, 3.70, 4.5)], .40, [(0, FUR), (.62, NIGHT), (.80, VIOLET), (1, ROSE)], "tuft")
    b.put("Tail", hair, studs=False)
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    b.solid("TailGlow", [gem(end + (0, 0, .30), (0, 1, 0), 4, .34, .10, .09)], LIGHT)

    b.spot("Mouth", P + np.array((0, -1.35, -.45)) * K, "Head")
    b.spot("Mane", P + np.array((0, .3, 1.2)) * K, "Mane")
    b.spot("TailTip", end, "Tail")
    return b
