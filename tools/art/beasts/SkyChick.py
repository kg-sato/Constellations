"""SkyChick (Common): a fierce young sky raptor. Golden feathers with sky-blue tips, a hooked beak, heavy talons."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, horn, hull, loft, mix, move, ramp, window  # noqa: E402

GOLD, AMBER, CREAM = (255, 202, 44), (232, 134, 22), (255, 246, 214)
SKY, BLUE, BEAK, DARK = (70, 176, 255), (28, 92, 214), (255, 140, 30), (66, 36, 30)
LIGHT = (130, 236, 255)
FLIGHT = [(0, AMBER), (.45, GOLD), (.70, GOLD), (.76, SKY), (1, BLUE)]
COVERT = [(0, AMBER), (.6, (255, 180, 36)), (1, (255, 222, 96))]


def down_(c, n):
    return ramp([(-1, AMBER), (-.2, (248, 160, 30)), (.35, (255, 180, 36)), (.8, (255, 208, 64))], n[:, 2])


def build():
    b = F.Beast("SkyChick", "Common", 6.4, 5.0)

    b.part("Body", None, "part", "breathe", (0, .1, 2.9))
    body = F.skin([
        loft([(0, 1.75, 2.62), (0, 1.1, 2.62), (0, .3, 2.72), (0, -.5, 3.0), (0, -1.05, 3.5), (0, -1.35, 4.1), (0, -1.45, 4.5)],
             [(.34, .30, .30), (.74, .62, .60), (.98, .86, .92), (.98, .84, .98), (.80, .70, .86), (.62, .60, .66), (.56, .54, .56)], 8, square=.9),
        *both(blob((.44, -.72, 2.72), (.50, .52, .66), (-20, 0, 0)))], 260, .05, 2, True).paint(down_)
    # a pale breast with a jagged border
    body.mark([window((0, -1, 3.0), (0, 1, 0), [(-.62, .95), (.62, .95), (.70, -.25), (.40, -1.0), (-.40, -1.0), (-.70, -.25)])], CREAM, False, least=.05)
    for z, w in ((3.42, .5), (2.98, .56), (2.56, .44)):                             # rows of feather tips
        for i in range(3):
            x = (i - 1) * w * .72
            body.mark([window((x, -1, z), (0, 1, 0), [(-w * .36, .0), (w * .36, .0), (0, -.34)])], (244, 196, 110), False, least=.05)
    b.put("Body", body)

    # ---- legs: feathered thighs, scaled shanks, heavy talons
    for s, tag, dy in ((1, "L", -.16), (-1, "R", .16)):
        hip = np.array((.64 * s, .10, 2.45))
        knee, heel, foot = hip + (.12 * s, -.42 + dy, -.72), hip + (.12 * s, .30 + dy, -1.42), hip + (.14 * s, -.12 + dy, -2.45)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        b.put("Leg" + tag, F.skin([loft([hip + (-.1 * s, .05, .3), hip, knee, knee * .5 + heel * .5], [(.34, .44), (.50, .66), (.42, .50), (.24, .26)], 8, (0, -1, 0))], 100, .05, 1).paint(down_))
        toes, claws = F.talons(foot[0], foot[1], l=1.75, r=.21)
        shank = F.skin([loft([knee * .6 + heel * .4, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.24, .25, .20, .24], 7, (0, -1, 0)), *toes], 250, .04, 1)
        b.put("Leg" + tag, shank.paint(lambda c, n: mix(BEAK, (206, 84, 16), np.clip(.2 - n[:, 2], 0, 1))), studs=False)
        b.solid("Leg" + tag, claws + [horn([heel + (0, .10, 0), heel + (0, .38, .08), heel + (0, .52, .30)], .12, 4, 3, up=(1, 0, 0), full=.4)], DARK)

    # ---- head: a flat skull, brows like blades, a beak that can break bones
    P, K = np.array((0, -1.55, 4.62)), 1.22

    def h(*shapes):
        return [(s[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Body", "part", "nod", tuple(P + (0, .15, -.1)))
    skull = hull([(.34, .55, .42), (.42, -.36, .50), (.56, .05, .10), (.54, -.44, .02), (.40, .46, -.34), (.36, -.50, -.30), (.24, .72, .10)], True)
    brow = hull([(.07, -.60, .40), (.12, -.92, .34), (.54, -.52, .56), (.70, .10, .78), (.60, -.30, .36), (.12, -.84, .22), (.30, -.10, .58)])
    head = F.skin(h(skull, *both(brow)), 215, .04, 1, True).paint(down_)
    look = np.array((-.72, .68, -.12))
    eye = P + np.array((.46, -.40, .17)) * K
    head.mark([window(eye, look, [(-.36, -.12), (-.24, .14), (.34, .30), (.52, .10), (.10, -.24)], deep=.42)], DARK)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    light = head.inlay([window(eye, look, [(-.20, -.06), (-.12, .07), (.20, .18), (.21, .03), (.03, -.10)], deep=.7)], LIGHT, .035)
    b.put("HeadGlow", light)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, AMBER)
    beak = hull([(.23, -.44, .24), (.10, -.62, .34), (.27, -.46, -.12), (.12, -1.22, .22), (.20, -1.14, -.08), (.05, -1.42, .08), (.07, -1.44, -.14)], True)
    hook = horn([(0, -1.24, .06), (0, -1.50, -.02), (0, -1.54, -.32), (0, -1.44, -.52)], .16, 5, 4, up=(1, 0, 0), full=.5)
    tone = lambda c, n: np.where((c[:, 1] < P[1] - 1.26 * K)[:, None], np.array(DARK, float), mix(BEAK, (255, 190, 70), n[:, 2]))      # noqa: E731
    b.solid("Head", h(beak, hook, *both(horn([(.24, -.80, -.06), (.25, -.82, -.22)], .07, 4, 1, up=(0, 1, 0), full=0), horn([(.21, -1.02, -.06), (.21, -1.04, -.22)], .06, 4, 1, up=(0, 1, 0), full=0))), tone)
    b.solid("Head", h(*both(hull([(.15, -.86, .22), (.21, -.82, .16), (.17, -.98, .16), (.20, -.96, .10), (.10, -.9, .15)]))), DARK)
    hinge = np.array((0, -.36, -.16))
    b.part("Jaw", "Head", "part", "snap", tuple(P + hinge * K))
    open_ = lambda *q: h(*[move(s, rot=(24, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    b.solid("Jaw", open_(hull([(.29, -.34, -.14), (.24, -.40, -.36), (.16, -1.08, -.16), (.06, -1.26, -.14), (.10, -1.0, -.34)], True)), lambda c, n: np.where((n[:, 2] > .6)[:, None], np.array((176, 44, 44), float), mix(BEAK, (206, 84, 16), .6)))
    b.solid("Jaw", open_(hull([(.10, -.42, -.12), (.10, -.86, -.12), (0, -1.02, -.12), (0, -.7, -.05), (.06, -.45, -.06)], True)), (240, 104, 110))
    # crest: broad feathers that lie over each other and sweep back
    for x, long, lift in ((0, 1.75, .62), (.20, 1.5, .46), (-.20, 1.5, .46), (.34, 1.15, .28), (-.34, 1.15, .28)):
        root = P + np.array((x, .16 + abs(x) * .3, .40 - abs(x) * .25)) * K
        b.put("Head", H.feather(root, (x * .9, 1, lift), long, .25, FLIGHT, up=(x * 1.6, -.3, 1), bend=.10), studs=False)

    # ---- wings, half open: a threat, not a hug
    w = H.wing((.62, -.45, 3.45), 4.4, FLIGHT, COVERT, fold=.30, lift=30, pitch=48, size=0)
    for tag, side in (("L", lambda q: q), ("R", H.mirror)):
        b.part("Wing" + tag, "Body", "part", "flap", (.80 if tag == "L" else -.80, -.45, 3.45))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)

    # ---- tail: a fan of five broad feathers
    b.part("Tail", "Body", "part", "wag", (0, 1.55, 2.68))
    b.put("Tail", H.fan((0, 1.40, 2.66), (0, 1, .26), 1.9, 5, FLIGHT, 74, cover=COVERT), studs=False)

    b.spot("Mouth", P + np.array((0, -1.2, -.3)) * K, "Head")
    b.spot("WingL", w["tip"], "WingL")
    b.spot("WingR", w["tip"] * (-1, 1, 1), "WingR")
    return b
