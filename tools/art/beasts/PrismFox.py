"""PrismFox (Rare): a crystal fox on the hunt, deep in the chest and low, its head under its shoulders. Its mane and its great brush are grown from prisms.
MOVE: 1.9 s. 0 to 0.4 s it ducks lower, Tail up; 0.4 to 1.2 s it shakes itself from the Mane to the Tail (Mane and Tail roll 20 degrees, 9 times a
second, the tail 0.15 s later); 1.2 to 1.9 s it stands still, Head up, eyes bright, while the light breaks.
EFFECT: at 1.2 s one thin white beam meets the shard at TailTip and leaves it as a fan of seven flat beams (red, orange, yellow, green, cyan, blue,
violet) that opens to 70 degrees and fades in 0.6 s; while it shakes, small prism chips fly off Mane and Tail."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp, stroke, window
from beasts import _cloudlands as E
from beasts import _crystal as C
from beasts import _gear as G
from beasts import _hair as H_

CORAL, FLAME, RUST, PLUM, WHITE = (255, 104, 80), (255, 160, 116), (208, 46, 62), (74, 24, 66), (255, 246, 240)
SEA, AQUA, ICE = (16, 116, 176), (70, 216, 238), (224, 252, 255)
LIGHT = (120, 244, 255)


def coat(c, n):
    return mix(mix(CORAL, FLAME, np.clip(n[:, 2], 0, 1) * .8), RUST, np.clip(-n[:, 2], 0, 1) * .75)


def prism(b, part, root, way, long, r, glow=None):
    if glow:
        b.solid(glow, [C.crystal(root, way, long, r, 5)], LIGHT)
    else:
        b.solid(part, [C.crystal(root, way, long, r, 5)], C.tint(root, long, SEA, AQUA, ICE))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (76, 150), top=(.08, .30), w=.86, l=1.08, h=.40, toes=3, claw=.95)
    up.paint(coat)
    low.paint(coat)
    s = 1 if hip[0] > 0 else -1
    low.mark(F.below(.80), PLUM, **F.ROUND)                 # dark stockings with a pointed border
    k, w = np.array(knee, float), np.array(hock, float)
    low.mark([window((w[0], w[1], .78), (0, 1, 0), [(-.16, -.02), (.16, -.02), (0, .42)], deep=.5)], PLUM, False, least=.1)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, AQUA)
    p = np.array(hip) + ((.28 if tag[0] == "F" else .34) * s, .06, .02)
    prism(b, "Leg" + tag, p, (.45 * s, .9, .75), .66, .15)


def build():
    b = F.Beast("PrismFox", "Rare", 7.4, 6.2)

    b.part("Body", None, "part", "breathe", (0, .1, 2.3))
    body = F.skin([
        loft([(0, -1.85, 2.32), (0, -1.30, 2.26), (0, -.55, 2.26), (0, .35, 2.40), (0, 1.05, 2.50), (0, 1.60, 2.48), (0, 2.02, 2.42)],
             [(.60, .54, .74), (.96, .70, 1.12), (.94, .64, 1.06), (.68, .54, .72), (.60, .52, .56), (.78, .64, .72), (.44, .42, .44)], 8, square=.88),
        *both(blob((.50, -1.08, 2.74), (.34, .60, .42), (-12, 0, 0)), blob((.48, 1.42, 2.44), (.36, .64, .56))),
        loft([(0, -1.40, 2.42), (0, -2.05, 2.50), (0, -2.60, 2.50)], [.76, .68, .60], 8)], 270, .05, 2, True).paint(coat)
    body.mark([window((0, -.6, 1.62), (-1, 0, 0), [(-2.2, .46), (-1.2, .10), (-.2, .20), (.8, .42), (.8, -1), (-2.2, -1)])], WHITE, **F.ROUND)
    for y, d in ((-.20, .30), (.30, .42), (.80, .34), (1.26, .30)):      # a dark saddle with a jagged border
        body.mark([window((0, y, 2.62), (-1, 0, 0), [(-.27, .8), (.27, .8), (.27, .04), (.02, -d), (-.27, .04)])], PLUM, **F.ROUND)
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)          # veins of light that run back from the mane
    for line_, wide in (([(-.72, .20), (-.30, .04), (.14, .12), (.58, -.06)], (.10, .11, .08, .02)),):
        b.put("BodyGlow", body.inlay(stroke((0, .10, 2.30), (-1, 0, 0), line_, wide), LIGHT, .028))
    b.put("Body", body)
    pale = [(0, (164, 214, 236)), (.35, (226, 248, 254)), (1, WHITE)]              # the pale fur of its chest, row over row
    b.put("Body", H_.fur(body, [[(.0, -1.72, 1.30), (.52, -1.60, 1.48)], [(0, -2.05, 1.66), (.58, -1.90, 1.84)], [(0, -2.38, 2.02), (.52, -2.26, 2.14)]], (0, .12, -1), .98, 2, pale, both=True, thick=.42, lift=1.0), studs=False)
    strap_ = np.array((0, .42, 2.36))                       # the bag in which it carries the light away
    b.put("Body", G.strap(body, strap_, (0, 1, .12), .20, G.LEATHER, None, .06), studs=False)
    p, o = G.spot(body, strap_, (0, 1, .12), 96)
    b.put("Body", G.place(G.satchel(.62, metal=G.GOLD, scroll=(150, 240, 255)), p + o * .05 - (0, 0, .10), o), studs=False)

    front, hind = ((.42, .60), .33, .26), ((.48, .74), .35, .24)
    leg(b, "FL", (.70, -1.15, 2.30), (.84, -1.08, 1.32), (.84, -1.72, .62), (.86, -2.06), front)
    leg(b, "FR", (-.70, -1.15, 2.30), (-.84, -.66, 1.34), (-.84, -.90, .62), (-.86, -1.12), front)
    leg(b, "HL", (.58, 1.38, 2.42), (.80, .92, 1.44), (.78, 1.84, .90), (.82, 1.66), hind)
    leg(b, "HR", (-.58, 1.38, 2.42), (-.80, .66, 1.42), (-.78, 1.36, .84), (-.82, 1.12), hind)

    # ---- head: a narrow blade of a face
    H = E.Frame((0, -2.66, 2.74), 1.38, (5, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .22, -.05))))
    skull = hull([(.36, .42, .40), (.42, -.34, .48), (.62, .0, .16), (.58, -.46, .06), (.40, .40, -.24), (.40, -.55, -.18)], True)
    muzzle = hull([(.22, -.42, .36), (.10, -1.46, .14), (.13, -1.60, .06), (.17, -1.46, -.06), (.16, -1.44, -.15), (.10, -1.60, -.08), (.36, -.5, -.18)], True)
    brow = hull([(.07, -.60, .46), (.12, -1.02, .37), (.60, -.64, .58), (.86, .08, .80), (.66, -.36, .36), (.12, -.94, .23), (.34, -.06, .60)])
    cheek = hull([(.40, -.66, .02), (.70, -.10, .10), (.92, .34, -.14), (.62, -.10, -.40), (.36, -.4, -.14), (.44, .30, -.20)])
    head = F.skin(H(skull, muzzle, *both(brow, cheek)), 270, .04, 1, True).paint(coat)
    head.mark([window(H.at((0, -.6, -.10)), H.to((-1, 0, 0)), [(-1.2, .16), (-.1, .10), (.55, -.04), (1.1, .06), (1.1, -.6), (-1.2, -.6)], size=H.k)], WHITE, least=.1)
    head.c = [np.array(WHITE, float) if q.mean(0)[2] < H.at((0, -.6, -.02))[2] and F.normal(q)[2] < -.2 and abs(q.mean(0)[0]) > .3 else c for q, c in zip(head.q, head.c)]
    E.maw(head, H, (0, 0, -1), (150, 24, 60), .55, -.42, 0)
    head.mark([window(H.at((0, -1.56, .04)), H.to((0, 1, -.1)), [(-.16, .12), (.16, .12), (.09, -.10), (-.09, -.10)], size=H.k, deep=.24)], PLUM, False)
    slit = [(-.27, -.07), (-.17, .03), (.28, .16), (.32, .07), (.03, -.08)]
    E.eyes(b, head, H, (.38, -.70, .19), (-.50, .85, -.16), PLUM, LIGHT, RUST, 1.0, light=slit, deep=.55)
    b.solid("HeadGlow", H(hull([(0, -.52, .52), (0, -.62, .60), (0, -.92, .46), (0, -.30, .66), (.12, -.60, .53), (-.12, -.60, .53)])), LIGHT)
    b.put("Head", head)
    for s, tag in ((1, "L"), (-1, "R")):                    # tall ears, lined with crystal
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(H.at((.40 * s, .02, .42))))
        b.put("Ear" + tag, F.bare(H(m(hull([(.20, -.10, .38), (.62, .04, .26), (.60, .34, .30), (.26, .32, .40), (.44, -.12, .52), (.76, .26, 1.42), (.68, .34, 1.36)])))).paint(lambda c, n: np.where((c[:, 2] > H.at((0, 0, 1.0))[2])[:, None], np.array(PLUM, float), coat(c, n))))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=LIGHT)
        b.solid("Ear" + tag + "Glow", H(m(hull([(.32, -.10, .48), (.56, -.02, .44), (.68, .16, 1.12), (.46, -.16, .56), (.46, .06, .56)]))), LIGHT)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*E.row((.33, -.60, -.15), (.18, -1.30, -.13), 5, (.11, .16), .045), *both(horn([(.13, -1.42, -.12), (.14, -1.48, -.28), (.12, -1.43, -.42)], .055, 4, 3, up=(0, 1, 0), full=.45))), WHITE)
    a, hinge = 21, np.array((0, -.28, -.18))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    shut = H.open(hinge, a)
    jaw = F.skin(shut(hull([(.34, -.16, -.17), (.33, -.55, -.19), (.13, -1.36, -.17), (.09, -1.46, -.20), (.26, -.20, -.40), (.09, -1.28, -.33)], True)), 90, .035, 1, True).paint(lambda c, n: mix(WHITE, FLAME, np.clip(-n[:, 2], 0, 1) * .5))
    E.maw(jaw, H, E.floor(a), (190, 40, 80), .8, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", shut(*E.row((.27, -.70, -.18), (.13, -1.22, -.17), 4, (.10, .13), .042, 1), *both(horn([(.09, -1.36, -.18), (.09, -1.41, -.02), (.08, -1.36, .08)], .045, 4, 2, up=(0, 1, 0), full=.45))), WHITE)

    # ---- mane: three collars of prisms that lie back over the shoulders
    b.part("Mane", "Body", "part", "ruffle", (0, -1.9, 2.6))
    b.part("ManeGlow", "Mane", "glow", glow=LIGHT)
    for k, (y, z, r0, n, long, r) in enumerate(((-2.24, 2.54, .50, 6, 1.05, .20), (-1.86, 2.52, .60, 7, 1.36, .23), (-1.44, 2.48, .68, 6, 1.60, .26))):
        for i in range(n):
            g = math.radians((i - (n - 1) / 2) * 236 / n)
            d = np.array((math.sin(g), 0, math.cos(g)))
            size = 1 - .28 * abs(i - (n - 1) / 2) / n * 2
            prism(b, "Mane", np.array((0, y, z)) + d * r0, d * (.62 + .10 * k) + (0, 1, .12), long * size, r * size ** .5, "ManeGlow" if (i, k) in ((2, 1), (4, 0)) else None)

    # ---- the brush: a stem hidden in prisms that all point to its tip, thickest past the middle
    b.part("Tail", "Body", "part", "wag", (0, 1.90, 2.45))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, 1.75, 2.50), (0, 2.42, 2.58), (0, 3.02, 2.98), (0, 3.40, 3.62), (0, 3.40, 4.32), (0, 3.18, 4.80)], 20)
    b.put("Tail", F.skin([loft(line[:18:2], np.interp(np.linspace(0, 1, 9), (0, .3, .7, 1), (.24, .30, .34, .20)), 7, (1, 0, 0))], 90, .05, 1).paint(coat))
    for k, (i, n, r0, long, r) in enumerate(((4, 5, .22, .84, .17), (8, 6, .26, 1.06, .21), (12, 6, .26, 1.12, .22), (16, 5, .18, .92, .20))):
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        for j in range(n):
            g = 2 * math.pi * (j + .5 * (k % 2)) / n
            d = side * math.cos(g) + up * math.sin(g)
            prism(b, "Tail", p + d * r0, t + d * (.52 - .05 * k), long * (1 if j % 2 else .84), r, "TailGlow" if (j, k) in ((1, 1), (4, 2)) else None)
    e, t, _ = F.along(line, 19)
    prism(b, "Tail", e - t * .3, t, 1.12, .24)

    b.spot("Mouth", H.at((0, -1.4, -.25)), "Jaw")
    b.spot("Mane", (0, -1.4, 3.5), "Mane")
    b.spot("TailTip", tuple(e + t * .75), "Tail")
    b.spot("TailMid", tuple(line[12]), "Tail")
    return b
