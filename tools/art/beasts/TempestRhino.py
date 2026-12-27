"""TempestRhino (Mythic): a storm rhino about to charge. Plates like thunderheads over a body of light, a cloud that lies on its shoulders, three charged horns.
MOVE: 0 to 0.7 s it scrapes the ground twice with LegFL and sinks its head, 0.7 to 1.1 s it charges one step, horn first, 1.1 to 2.0 s it throws the horn up and steps back.
EFFECT: grey-blue blocky dust from HoofL while it scrapes; at 1.1 s three cyan bolts from HornTip forward, at the same time bolts from CloudL and CloudR into the ground, the seams (BodyGlow) flare."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp, stroke
from beasts._bolt import G, bolt, wear
from beasts._head import Face, row

STORM, PALE, DEEP = (66, 84, 146), (150, 174, 226), (28, 34, 76)
CLOUD, GREY = (250, 252, 255), (84, 96, 150)
HORN, BONE = (54, 58, 96), (236, 244, 255)
LIGHT = (70, 230, 255)
STEEL = [(0, (84, 96, 150)), (.5, (172, 192, 238)), (1, (246, 250, 255))]
NAVY = [(0, (26, 32, 78)), (.5, (48, 62, 124)), (1, (84, 106, 180))]
THORN = [(0, HORN), (.5, (150, 164, 206)), (1, BONE)]


def hide(c, n):
    return mix(mix(STORM, PALE, np.clip(n[:, 2], 0, 1) * .55), DEEP, np.clip(-n[:, 2], 0, 1) * .85)


def armour(i, c, n):
    k = .5 + .5 * math.sin(i * 2.1)
    return mix(mix((86, 108, 176), (56, 72, 132), k), PALE, max(0, n[2]) * .6)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 210), w=1.36, l=1.30, h=.58, toes=3, claw=.42)
    s = 1 if hip[0] > 0 else -1
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide))
    b.solid("Shin" + tag, claws, HORN)
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    # a shield over the shoulder or haunch, a cuff over the shin
    x, d = r[0][0], r[0][1]
    c = h * .84 + k * .16 + (s * x * .98, 0, 0)
    wear(b, "Leg" + tag, G.place(G.pauldron(d * 1.12, STEEL, NAVY, 3, spike=THORN if tag[0] == "F" else None, gem=None if tag[0] == "F" else LIGHT, light=LIGHT), c, (s, -.10, .22)), light=LIGHT)
    m = k * .40 + w * .60
    wear(b, "Shin" + tag, G.strap(low, m, w - k, .42, NAVY, STEEL, thick=.12))


def build():
    b = F.Beast("TempestRhino", "Mythic", 7.6, 7.5)

    # ---- body: light inside, big folds of armour on it
    b.part("Body", None, "part", "breathe", (0, .2, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    core = F.skin([
        loft([(0, -2.15, 3.0), (0, -1.5, 3.2), (0, -.5, 3.12), (0, .6, 2.98), (0, 1.6, 2.98), (0, 2.35, 2.85)], [(.95, .85, .9), (1.36, 1.12, 1.25), (1.46, 1.08, 1.32), (1.40, 1.0, 1.22), (1.36, 1.0, 1.12), (.86, .76, .8)], 8, square=.82),
        blob((0, -1.05, 4.05), (.95, 1.05, .55)), loft([(0, -1.6, 3.35), (0, -2.3, 3.2), (0, -2.9, 3.0)], [(1.1, 1.0), (1.0, .92), (.86, .82)], 8)], 300, .07, 2, True)
    seeds = []
    for y, z in ((-2.55, 3.1), (-1.25, 3.2), (.15, 3.05), (1.55, 3.0), (2.6, 2.85)):         # five girdles, each of a saddle and two flanks
        seeds += [(0, y, z + 1.25), (1.45, y + .06, z - .15), (-1.45, y + .06, z - .15), (0, y, z - 1.3)]
    b.put("Body", core.plates(seeds, armour, .15, .14, .8))
    b.put("BodyGlow", core)

    # ---- the thunderhead on its back; bolts come down from it
    b.part("Cloud", "Body", "part", "float", (0, -.4, 4.4))
    b.part("CloudGlow", "Cloud", "glow", glow=LIGHT)
    puffs = [((0, -1.35, 4.95), (.86, .80, .56)), ((.95, -1.15, 4.42), (.70, .82, .50)), ((0, -.25, 4.92), (.98, .74, .52)), ((1.02, .05, 4.28), (.66, .66, .46)), ((0, .85, 4.55), (.86, .70, .42)),
             ((.86, 1.05, 4.10), (.56, .56, .36)), ((0, 1.75, 4.22), (.62, .52, .32)), ((.42, -.85, 5.32), (.52, .56, .36)), ((1.42, -.95, 4.05), (.46, .56, .38))]
    boxes = []
    for (x, y, z), (a, d, h) in puffs:                       # the game's bevelled cloud blocks, melted together
        q = hull([(x + sx * a * i, y + sy * d * j, z + sz * h * k) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1) for i, j, k in ((1, .72, .66), (.72, 1, .66), (.74, .74, 1))])
        boxes += [q] if not x else [q, flip(q)]
    b.put("Cloud", F.skin(boxes, 560, .075, 1, True).paint(lambda c, n: mix(mix((196, 212, 246), CLOUD, np.clip(n[:, 2] * 1.4, 0, 1)), GREY, np.clip(.15 - n[:, 2] * 1.2, 0, 1))), studs=False)
    for s in (1, -1):
        b.solid("CloudGlow", [bolt((1.66 * s, .12, 4.05), (1.72 * s, .02, 1.95), (1, 0, 0), .27, .24, 2, .5)], LIGHT)

    front, hind = ((.78, .92), .60, .54), ((.76, .98), .58, .52)
    leg(b, "FL", (1.08, -1.55, 2.75), (1.26, -1.60, 1.55), (1.26, -2.12, .84), (1.28, -2.32), front)
    leg(b, "FR", (-1.08, -1.45, 2.75), (-1.26, -1.16, 1.55), (-1.26, -1.30, .84), (-1.28, -1.46), front)
    leg(b, "HL", (1.0, 1.55, 2.7), (1.20, 1.25, 1.55), (1.18, 1.80, .84), (1.20, 1.64), hind)
    leg(b, "HR", (-1.0, 1.65, 2.7), (-1.20, 1.55, 1.55), (-1.18, 2.25, .84), (-1.20, 2.12), hind)

    # ---- head: long, low, all behind the horn
    f = Face(b, (0, -2.85, 3.0), 1.86, LIGHT, tilt=13, gape=16, hinge=(0, -.34, -.26))
    skull = hull([(.36, .42, .48), (.40, -.32, .46), (.54, .02, .14), (.52, -.44, .0), (.42, .42, -.40), (.38, -.5, -.30)], True)
    muzzle = hull([(.24, -.40, .36), (.18, -.86, .22), (.22, -1.24, .34), (.30, -1.46, .10), (.34, -1.40, -.10), (.28, -1.36, -.26), (.40, -.5, -.28)], True)
    boss = hull([(.24, -.96, .24), (.26, -1.36, .26), (.14, -1.02, .50), (.14, -1.30, .50)], True)
    brow = hull([(.10, -.52, .40), (.18, -.78, .28), (.54, -.52, .42), (.62, -.10, .58), (.58, -.34, .26), (.16, -.72, .18), (.32, -.08, .52)])
    cheek = hull([(.42, -.60, -.06), (.62, -.22, .06), (.66, .16, -.12), (.56, -.26, -.44), (.36, -.4, -.2)])
    head = f.skull([skull, muzzle, boss, *both(brow, cheek)], 360, hide, (70, 40, 92))
    f.eyes(head, (.42, -.60, .15), (-.62, .76, -.16), [(-.40, -.16), (-.26, .16), (.36, .28), (.46, .04), (.05, -.26)], [(-.25, -.08), (-.15, .06), (.26, .17), (.27, .03), (.02, -.12)], (14, 16, 40), DEEP)
    b.put("HeadGlow", *[head.inlay(c, LIGHT, .03) for c in (stroke(f.at((.6, -.2, -.05)), (-1, .15, 0), [(-.55, .10), (-.12, -.12), (-.02, .08), (.46, -.16)], (.03, .11, .11, .02), deep=.7),)])
    b.put("Head", head)
    # plates of the forehead, nostrils
    b.solid("Head", f.h(hull([(.20, -.44, .46), (.12, -.84, .30), (.30, -.16, .56), (.20, .36, .58), (.10, -.40, .62), (.12, .20, .68)], True)), lambda c, n: mix(STORM, PALE, .5 + .5 * n[:, 2]))
    b.solid("Head", f.h(*both(hull([(.22, -1.43, .14), (.29, -1.38, .14), (.20, -1.48, .0), (.29, -1.44, .0), (.24, -1.34, .06)]))), DEEP)

    def charged(path, r, m, gaps):
        """a horn of dark horn in pieces; the charge shows between them"""
        c = curve(path, m)
        w = [r * (1 - (i / m) ** 2.2) for i in range(m)] + [0]
        b.solid("HeadGlow", f.h(loft(c[gaps[0]:gaps[-1] + 2], [q * .80 for q in w[gaps[0]:gaps[-1] + 2]], 5, (1, 0, 0), 0)), LIGHT)
        for i in range(m):
            p, d = c[i], c[i + 1] - c[i]
            g = .13 if i in gaps else 0
            b.solid("Head", f.h(loft([p + d * g, p + d], [w[i] * (1.04 if g else 1), w[i + 1]], 6, (1, 0, 0), 0)), lambda q, n: mix(HORN, BONE, .02 + .98 * (i / (m - 1)) ** 1.5) * (1 + .1 * n[:, 2:]))

    charged([(0, -1.18, .38), (0, -1.48, .92), (0, -1.58, 1.52), (0, -1.40, 2.10)], .27, 6, (1, 2, 3))
    charged([(0, -.70, .30), (0, -.86, .72), (0, -.88, 1.12), (0, -.76, 1.46)], .20, 4, (1, 2))
    charged([(0, -.14, .56), (0, -.20, .90), (0, -.12, 1.22), (0, .06, 1.46)], .17, 4, (1,))
    f.jaw([hull([(.38, -.16, -.24), (.36, -.24, -.54), (.27, -1.24, -.28), (.25, -1.32, -.42), (.20, -1.12, -.62), (.42, -.5, -.30)], True)], 130, hide, (70, 40, 92))
    b.solid("JawFace", f.j(*both(horn([(.24, -1.22, -.32), (.40, -1.44, -.18), (.42, -1.50, .10)], .10, 5, 3, up=(0, 1, 0), full=.45)), *row((.28, -1.02, -.30), (.36, -.66, -.30), 3, .07, -.13)), BONE)
    b.solid("HeadFace", f.h(*row((.30, -1.22, -.20), (.38, -.66, -.24), 4, .07, .13)), BONE)
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.36, .12, .42), (.52, .06, .34), (.62, .02, .66), (.74, .14, .90), (.52, .22, .74), (.46, .28, .46)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.44 * s, .14, .42))))
        b.solid("Ear" + tag, f.h(e if s > 0 else flip(e)), hide)

    # ---- tail: a rope that ends in a bolt
    b.part("Tail", "Body", "part", "wag", (0, 2.3, 3.3))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, 2.2, 3.3), (0, 2.75, 3.35), (0, 3.15, 2.95), (0, 3.35, 2.45)], 5)
    b.put("Tail", F.skin([loft(line, np.linspace(.26, .15, 6), 6, (1, 0, 0))], 70, .05).paint(hide))
    b.solid("TailGlow", [bolt(line[-1] + (0, -.02, .12), line[-1] + (0, .32, -1.15), (1, 0, 0), .24, .22, 1, .6)], LIGHT)

    # ---- a ring of steel through its nose
    wear(b, "Head", G.place(G.earring(.46, STEEL, gem=LIGHT, light=LIGHT), f.at((0, -1.46, .02)), (0, -1, -.25), (0, -.25, 1)), light=LIGHT)
    b.spot("HornTip", f.at((0, -1.40, 2.10)), "Head")
    b.spot("Mouth", f.at((0, -1.35, -.3)), "Head")
    b.spot("HoofL", (1.28, -2.8, .2), "ShinFL")
    b.spot("CloudL", (1.7, -.4, 4.0), "Cloud")
    b.spot("CloudR", (-1.7, -.4, 4.0), "Cloud")
    return b
