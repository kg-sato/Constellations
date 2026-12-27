"""MagmaHound (Sacred): a heavy hound of hell. Basalt plates over a body of glowing magma, obsidian horns for ears, a ridge of fire."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, hull, horn, loft, mix, move, ramp, stroke, window  # noqa: E402

ROCK, EDGE, DEEP = (74, 62, 78), (128, 108, 122), (34, 24, 36)
LAVA, HOT, EMBER = (255, 120, 24), (255, 206, 70), (196, 44, 20)
BONE = (255, 236, 206)
FIRE = [(0, (255, 226, 96)), (.35, (255, 160, 30)), (.7, (244, 84, 20)), (1, (176, 24, 20))]


def rock(i, c, n):
    """each plate its own shade of basalt, lighter on top"""
    k = .5 + .5 * math.sin(i * 2.4)
    return mix(mix((92, 76, 92), DEEP, .55 * k), EDGE, max(0, n[2]) * .6)


def stone(c, n):
    return mix(mix(ROCK, DEEP, np.clip(-n[:, 2], 0, 1) * .8), EDGE, np.clip(n[:, 2], 0, 1) * .55)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 260), w=1.12, l=1.28, h=.56, toes=3, claw=1.05)
    s = 1 if hip[0] > 0 else -1
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    up.paint(stone)
    low.paint(stone)
    # a crack of glowing magma down the shoulder and the thigh
    look, mid = (-s, 0, 0), h * .5 + k * .5
    fire = [stroke(mid, look, [(-.5, .52), (-.12, .22), (.10, .30), (.26, -.12), (.50, -.20)], (.05, .15, .12, .16, .03)), stroke(mid, look, [(.10, .26), (.0, -.08), (.12, -.36)], (.12, .12, .02))]
    glow = [up.inlay(c, LAVA, .03, False) for c in fire]
    b.leg(tag, hip, knee, up, low)
    b.part("Fire" + tag, "Leg" + tag, "glow", glow=LAVA)
    b.put("Fire" + tag, *glow)
    b.solid("Shin" + tag, claws, (28, 20, 30))
    # a plate like a greave over the shin, a plate over the shoulder
    m = k * .52 + w * .48
    d = (w - k) / np.linalg.norm(w - k)
    f = np.array((0, -1, 0)) - d * (-d[1])
    f /= np.linalg.norm(f)
    t, a = np.array((1, 0, 0)), r[1]
    b.solid("Shin" + tag, [hull([m - d * .46 + t * x * a * .8 + f * y for x, y in ((-1, a * .5), (1, a * .5), (-.55, a * 1.06), (.55, a * 1.06))]
                                + [m + d * .34 + t * x * a * .7 + f * y for x, y in ((-1, a * .2), (1, a * .2), (-.5, a * .72), (.5, a * .72))] + [m - d * .70 + f * a * 1.22])], stone)


def build():
    b = F.Beast("MagmaHound", "Sacred", 7.4, 8.0)

    # ---- body: the core glows, the plates lie on it
    b.part("Body", None, "part", "breathe", (0, .2, 2.75))
    b.part("BodyGlow", "Body", "glow", glow=LAVA)
    core = F.skin([
        loft([(0, -2.1, 3.0), (0, -1.6, 2.95), (0, -.8, 2.9), (0, .2, 2.85), (0, 1.0, 2.8), (0, 1.7, 2.8), (0, 2.2, 2.75)],
             [(.78, .7, .8), (1.16, .92, 1.14), (1.22, .92, 1.18), (1.04, .78, .92), (.84, .66, .66), (.92, .7, .7), (.66, .56, .52)], 8, square=.8),
        *both(blob((.62, -1.25, 3.42), (.48, .74, .46), (10, 0, 0)), blob((.66, 1.6, 2.85), (.46, .72, .62))),
        loft([(0, -1.5, 3.3), (0, -2.1, 3.55), (0, -2.7, 3.7)], [.98, .92, .8], 8)], 340, .06, 2, True)
    seeds = [(0, y, 3.95 - .11 * abs(y + 1.2)) for y in (-1.95, -1.0, -.1, .75, 1.55)] + [(0, 2.45, 2.7), (0, -2.35, 2.5), (0, -1.1, 1.6), (0, .3, 1.8), (0, 1.3, 2.0)]
    for y, z in ((-1.85, 3.15), (-.95, 3.05), (-.05, 3.2), (.75, 3.0), (1.6, 2.95), (-1.45, 2.2), (-.45, 2.15), (.45, 2.35), (1.2, 2.35)):
        seeds += [(1.12, y, z), (-1.12, y, z)]
    b.put("Body", core.plates(seeds, rock, .13, .11, .75))
    b.put("BodyGlow", core)
    # the ridge: slabs of obsidian that stand up from neck to rump
    for i, (y, z, q) in enumerate(((-1.62, 3.75, .92), (-.95, 3.80, 1.18), (-.22, 3.62, 1.02), (.46, 3.46, .82), (1.10, 3.36, .66), (1.72, 3.34, .5))):
        b.solid("Body", [hull([(-.13, y - .28 * q, z - .1), (.13, y - .28 * q, z - .1), (-.13, y + .34 * q, z - .1), (.13, y + .34 * q, z - .1), (-.09, y + .08 * q, z + .55 * q), (.09, y + .08 * q, z + .55 * q),
                               (0, y + .66 * q, z + 1.05 * q), (0, y - .20 * q, z + .3 * q)])], lambda c, n: mix(DEEP, EDGE, np.clip(.15 + abs(n[:, 0]) * .25 + (c[:, 2] - z) * .4, 0, 1)))

    front, hind = ((.62, .74), .50, .40), ((.58, .80), .48, .34)
    leg(b, "FL", (1.02, -1.35, 2.8), (1.20, -1.08, 1.66), (1.22, -1.46, .78), (1.24, -1.78), front)
    leg(b, "FR", (-1.02, -1.35, 2.8), (-1.20, -.86, 1.66), (-1.22, -1.02, .78), (-1.24, -1.28), front)
    leg(b, "HL", (.84, 1.5, 2.7), (1.06, 1.1, 1.62), (1.04, 2.02, .98), (1.06, 1.82), hind)
    leg(b, "HR", (-.84, 1.5, 2.7), (-1.06, .92, 1.62), (-1.04, 1.68, .95), (-1.06, 1.42), hind)

    # ---- head: a block of basalt with a fire inside
    P, K = np.array((0, -2.75, 3.72)), 1.28

    def h(*shapes):
        return [(s[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Body", "part", "nod", tuple(P + (0, .25, 0)))
    skull = hull([(.46, .40, .58), (.50, -.40, .62), (.78, .0, .24), (.76, -.48, .06), (.56, .40, -.34), (.50, -.55, -.22)], True)
    muzzle = hull([(.34, -.42, .44), (.27, -1.34, .26), (.30, -1.48, .08), (.42, -1.40, -.02), (.42, -1.36, -.20), (.30, -1.48, -.18), (.52, -.5, -.20)], True)
    ridge = hull([(.16, -.34, .74), (.13, -1.22, .40), (.24, -1.18, .22), (.30, -.38, .42)], True)
    brow = hull([(.12, -.62, .46), (.18, -.94, .46), (.70, -.62, .66), (.84, -.22, .74), (.76, -.46, .44), (.16, -.86, .32), (.44, -.16, .68)])
    cheek = hull([(.52, -.76, .02), (.90, -.30, .14), (.96, -.02, -.24), (.70, -.52, -.40), (.44, -.4, -.12)])
    head = F.skin(h(skull, muzzle, ridge, *both(brow, cheek)), 340, .045, 1, True).paint(stone)
    head.c = [np.array(EMBER, float) if F.normal(q)[2] < -.55 and q.mean(0)[1] < P[1] - .42 * K and q.mean(0)[2] < P[2] else c for q, c in zip(head.q, head.c)]
    look = np.array((-.42, .88, -.18))
    eye = P + np.array((.44, -.76, .26)) * K
    head.mark([window(eye, look, [(-.36, -.10), (-.22, .16), (.32, .26), (.38, .0), (.05, -.24)], deep=.9)], (14, 8, 14))
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=HOT)
    light = head.inlay([window(eye, look, [(-.24, -.07), (-.15, .06), (.24, .17), (.25, .04), (.02, -.11)], deep=.9)], HOT, .035)
    b.put("HeadGlow", light)
    crack = [stroke(P + np.array((.5, -.9, .1)) * K, (-.9, .42, -.1), [(-.62, .22), (-.32, .06), (-.14, .14), (.12, -.08), (.40, -.02)], (.02, .07, .06, .09, .02), deep=.8),
             stroke(P + np.array((.7, -.2, 0)) * K, (-.95, .3, 0), [(-.10, .20), (.06, -.06), (.02, -.30)], (.02, .09, .03), deep=.8)]
    b.put("HeadGlow", *[head.inlay(c, HOT, .028) for c in crack])
    b.solid("HeadGlow", h(*both(hull([(.10, -1.46, .20), (.20, -1.45, .20), (.12, -1.52, .08), (.22, -1.49, .10), (.15, -1.40, .12)]))), HOT)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, DEEP)
    teeth = both(horn([(.31, -1.34, -.12), (.33, -1.42, -.34), (.31, -1.36, -.56)], .09, 5, 3, up=(0, 1, 0), full=.45),
                 *[horn([(.40 + .022 * i, -1.14 + .15 * i, -.14), (.40 + .022 * i, -1.14 + .15 * i, -.36 + .02 * i)], .072, 4, 1, up=(0, 1, 0), full=0) for i in range(5)],
                 *[horn([(x, -1.45, -.12), (x, -1.46, -.28)], .055, 4, 1, up=(0, 1, 0), full=0) for x in (.06, .18)])
    b.solid("HeadFace", h(*teeth), BONE)

    hinge = np.array((0, -.32, -.22))
    b.part("Jaw", "Head", "part", "snap", tuple(P + hinge * K))
    open_ = lambda *q: h(*[move(s, rot=(25, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.50, -.18, -.20), (.48, -.28, -.62), (.34, -1.32, -.24), (.32, -1.42, -.42), (.24, -1.26, -.70), (.56, -.55, -.28)], True),
                       *both(hull([(.42, -.7, -.36), (.56, -.4, -.34), (.62, -.2, -.62), (.40, -.62, -.70), (.30, -.3, -.6)]))), 200, .04, 1, True).paint(stone)
    a = math.radians(25)
    jaw.c = [np.array(LAVA, float) if F.normal(q) @ np.array((0, -math.sin(a), math.cos(a))) > .8 else c for q, c in zip(jaw.q, jaw.c)]
    b.put("Jaw", jaw)
    b.solid("Jaw", open_(*both(horn([(.20, -1.22, -.60), (.22, -1.40, -.76), (.20, -1.50, -.98)], .10, 4, 3, up=(1, 0, 0), full=.4)), horn([(0, -1.28, -.6), (0, -1.5, -.8), (0, -1.6, -1.06)], .12, 4, 3, up=(1, 0, 0), full=.4)), DEEP)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(horn([(.21, -1.32, -.28), (.21, -1.38, -.10), (.19, -1.32, .08)], .085, 5, 3, up=(0, 1, 0), full=.45),
                                   *[horn([(.35 + .035 * i, -1.10 + .16 * i, -.26), (.35 + .035 * i, -1.10 + .16 * i, -.05)], .068, 4, 1, up=(0, 1, 0), full=0) for i in range(4)])), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=HOT)                                      # the fire in its throat
    b.solid("JawGlow", open_(loft([(0, -.30, -.16), (0, -.72, -.15), (0, -1.14, -.19)], [(.26, .08), (.24, .06), (.12, .03)], 6)), HOT)

    # ---- horns of obsidian, rigid on the head
    for s in (1, -1):
        e = h(horn([(.56, .02, .48), (.80, .16, .92), (.98, .52, 1.28), (.92, 1.02, 1.48)], .24, 5, 5, up=(0, 1, 0), flat=1.2, full=.45),
              horn([(.74, .10, .14), (1.06, .30, .24), (1.20, .72, .40)], .17, 5, 3, up=(0, 0, 1), full=.4))
        b.solid("Head", e if s > 0 else [flip(q) for q in e], lambda c, n: ramp([(0, DEEP), (.6, (78, 58, 76)), (1, (226, 92, 40))], np.linalg.norm(c - (P + np.array((.60 * s, .08, .5)) * K), axis=1) / 1.75))

    # ---- mane: one body of fire that streams back from the head, yellow at the root, red at the tips
    b.part("Mane", "Head", "part", "ruffle", tuple(P + (0, .45, .5)))
    b.part("ManeFace", "Mane", "face")                                              # fire that keeps its own colours
    b.part("ManeGlow", "Mane", "glow", glow=HOT)
    m = lambda y, z: tuple(P + (0, y, z))                                           # noqa: E731
    core = H.volume([m(.05, .12), m(.40, .14), m(.90, .10), m(1.35, 0), m(1.60, -.05)], [(.80, .80, .70), (1.12, 1.10, .95), (1.16, 1.08, .95), (1.0, .90, .8), (.7, .6, .6)], (246, 150, 34))
    hair, glow = H.mane(core, [(m(.16, .13), 13, 1.9), (m(.65, .10), 11, 2.0), (m(1.10, .05), 9, 1.6, None, 100)], FIRE, "flame", fall=-.7, end=122, seed=3, light=("cores", 4))
    b.put("ManeFace", hair, studs=False)
    b.put("ManeGlow", glow, studs=False)

    # ---- tail: a chain of rock with a burning end
    b.part("Tail", "Body", "part", "wag", (0, 2.1, 2.95))
    b.part("TailGlow", "Tail", "glow", glow=(255, 150, 34))
    line = curve([(0, 2.0, 2.95), (0, 2.6, 3.12), (0, 3.1, 3.62), (0, 3.2, 4.25)], 5)
    b.solid("TailGlow", [loft(line, np.linspace(.20, .12, 6), 6, (1, 0, 0))], LAVA)
    for i in range(5):
        p, q = line[i], line[i + 1]
        d, w = q - p, .34 - .035 * i
        b.solid("Tail", [loft([p + d * .10, p + d * .5, p + d * .84], [w * .8, w, w * .72], 6, (1, 0, 0))], stone)
    b.part("TailFace", "Tail", "face")
    hair, _, end = H.tail([line[-1] - (0, .02, .25), line[-1] + (0, .10, .45), line[-1] + (0, .42, 1.05), line[-1] + (0, .30, 1.75)], .44, FIRE, "flame", seed=2)
    b.put("TailFace", hair, studs=False)

    b.spot("Mouth", P + np.array((0, -1.25, -.45)) * K, "Jaw")
    b.spot("Back", (0, -.4, 3.9), "Body")
    b.spot("ChestL", (1.25, -1.0, 2.6), "Body")
    b.spot("ChestR", (-1.25, -1.0, 2.6), "Body")
    b.spot("TailTip", end, "Tail")
    return b
