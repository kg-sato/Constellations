"""LightningGriffin (Legendary): a griffin as on a coat of arms. Eagle in front, lion behind, chest out, wings thrown up, one golden talon raised to strike.
MOVE: 0 to 0.6 s it draws back on its haunches, 0.6 to 1.0 s it rears with beating wings, 1.0 to 1.2 s it strikes down with LegFR, 1.2 to 2.0 s it folds the wings halfway and shrieks.
EFFECT: at 1.1 s a claw of three white-blue bolts from TalonR down to the ground, a short flat flash of blocks where it lands, white and blue feathers whirl from WingL and WingR."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, horn, hull, loft, mix, window  # noqa: E402
from beasts._bolt import G, fork, wear  # noqa: E402
from beasts._head import Face  # noqa: E402

BLUE, SKY, DEEP = (56, 128, 246), (128, 190, 255), (26, 52, 150)
GOLD, HONEY, BRASS = (255, 206, 66), (236, 156, 34), (168, 92, 26)
WHITE, MIST = (252, 252, 255), (176, 196, 240)
DARK, LIGHT = (30, 32, 70), (84, 214, 255)
FLIGHT = [(0, DEEP), (.45, BLUE), (.70, SKY), (.80, WHITE), (1, WHITE)]
COVERT = [(0, (206, 124, 30)), (.45, (246, 178, 46)), (1, (255, 218, 96))]
RUFF = [(0, MIST), (.5, WHITE), (1, WHITE)]
CHEST = [(0, DEEP), (.5, BLUE), (1, SKY)]
ROYAL = [(0, (18, 30, 96)), (.5, (34, 62, 168)), (1, (64, 112, 226))]


def lion(c, n):
    return mix(mix(HONEY, GOLD, np.clip(n[:, 2] + .4, 0, 1)), BRASS, np.clip(-n[:, 2] - .1, 0, 1) * .8)


def plume(c, n):
    return mix(mix(BLUE, SKY, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .8)


def white(c, n):
    return mix(WHITE, MIST, np.clip(.2 - n[:, 2], 0, 1))


def foreleg(b, tag, hip, knee, foot, high=0.0):
    """an eagle's leg: feathered above, golden scales and talons below"""
    h, k, w = np.array(hip, float), np.array(knee, float), np.array((*foot, high), float)
    s = 1 if h[0] > 0 else -1
    up = F.skin([loft([h + (-.12 * s, 0, .35), h, h * .45 + k * .55, k, k + (k - h) * .10], [(.42, .56), (.60, .80), (.46, .58), .32, .2], 8, (0, -1, 0))], 130).paint(plume)
    toes, claws = F.talons(foot[0], foot[1], l=2.05, r=.24, h=.40)
    up_ = lambda q: F.move(q, (0, 0, high), (-34 if high else 0, 0, 0), (foot[0], foot[1], .3))                 # noqa: E731
    low = F.skin([blob(k, (.30,) * 3), loft([k, k * .45 + w * .55 + (0, .06, .1), w + (0, 0, .30)], [.29, .25, .28], 7, (0, -1, 0)), *map(up_, toes)], 260, .04, 1)
    b.leg(tag, hip, knee, up, low.paint(lambda c, n: mix(GOLD, HONEY, np.clip(.4 - n[:, 2], 0, 1))))
    b.solid("Shin" + tag, [up_(q) for q in claws], DARK)
    b.put("Leg" + tag, H.fur(up, [[k + (s * .5, -.35, .25), k + (s * .55, .1, .25), k + (s * .1, .5, .25)], [k + (s * .6, -.45, .75), k + (s * .7, .1, .75), k + (s * .2, .6, .75)]], (0, .15, -1), .85, 4, CHEST, "covert", seed=5, full=1.6), studs=False)


def build():
    b = F.Beast("LightningGriffin", "Legendary", 7.6, 7.0)

    # ---- body: a high eagle's chest that falls away to a lion's loins
    b.part("Body", None, "part", "breathe", (0, .2, 3.1))
    body = F.skin([
        loft([(0, -1.75, 3.35), (0, -1.2, 3.30), (0, -.4, 3.12), (0, .5, 2.95), (0, 1.3, 2.85), (0, 1.95, 2.75), (0, 2.4, 2.62)], [(.72, .75, .82), (1.10, .95, 1.10), (1.10, .86, 1.02), (.84, .68, .72), (.74, .60, .56), (.84, .66, .62), (.46, .44, .42)], 8, square=.88),
        *both(blob((.62, -1.0, 3.55), (.48, .75, .60)), blob((.60, 1.6, 2.85), (.48, .82, .64))),
        loft([(0, -1.0, 3.6), (0, -1.55, 4.25), (0, -1.75, 5.0), (0, -1.85, 5.5)], [(.95, .9), (.82, .80), (.66, .66), (.6, .6)], 8, (0, 1, 0))], 240, .06, 2, True).paint(lion)
    look = (-1, 0, 0)
    body.mark([window((0, -2.2, 3.5), look, [(-3, 4), (2.05, 4), (2.05, -4), (-3, -4)])], BLUE, **F.ROUND)
    for z in (2.4, 3.0, 3.6):
        body.mark([window((0, -.18, z), look, [(-.06, .32), (.62, .0), (-.06, -.32)])], BLUE, **F.ROUND)
    body.mark([window((0, -1.8, 5.4), look, [(-3, 2), (3, 2), (3, -.75), (-3, -.75)])], WHITE, **F.ROUND)
    b.put("Body", body)
    # the feathered front: blue over the chest and shoulders, a white ruff up the neck
    rows = [[(0, y, z), (w * .6, y + .15, z), (w, y + .7, z + .05)] for z, y, w in ((2.55, -1.55, .85), (3.25, -2.05, 1.0))]
    front = H.fur(body, rows, (0, .25, -1), 1.05, 4, CHEST, "covert", both=True, seed=2, full=1.6, lift=1.1)
    rows = [[(0, y, z), (w * .7, y + .25, z), (w, y + .85, z), (w * .6, y + 1.35, z + .05), (0, y + 1.5, z + .05)] for z, y, w in ((4.15, -2.15, .90), (4.60, -2.25, .80), (5.05, -2.32, .72), (5.50, -2.36, .66))]
    ruff = H.fur(body, rows, lambda p, n: (np.sign(p[0]) * .15, n[1] * .3, -1), 1.15, 5, RUFF, "covert", both=True, seed=4, full=1.7, lift=1.5)
    b.put("Body", front, ruff, studs=False)
    wear(b, "Body", G.place(G.chest(.72, G.GOLD, ROYAL, gem=LIGHT, light=LIGHT), (0, -2.52, 3.25), (0, -1, -.18)), light=LIGHT)

    foreleg(b, "FL", (.92, -1.15, 3.05), (1.12, -1.05, 1.62), (1.14, -1.30))
    foreleg(b, "FR", (-.92, -1.25, 3.10), (-1.12, -2.05, 2.20), (-1.16, -2.95), 1.75)
    hind = ((.56, .84), .44, .29)
    for tag, hip, knee, hock, foot in (("HL", (.74, 1.55, 2.75), (1.00, 1.02, 1.66), (.98, 2.08, .98), (1.0, 1.86)), ("HR", (-.74, 1.55, 2.75), (-1.00, 1.18, 1.66), (-.98, 2.36, .98), (-1.0, 2.14))):
        up, low, claws = F.limb(hip, knee, hock, foot, hind, (130, 210), w=1.06, l=1.22, h=.46, toes=4, claw=1.1)
        b.leg(tag, hip, knee, up.paint(lion), low.paint(lion))
        b.solid("Shin" + tag, claws, DARK)

    # ---- ball lightning over the raised talon
    o = np.array((-1.16, -3.30, 2.72))
    b.part("Orb", "ShinFR", "part", "spin", tuple(o))
    b.part("OrbGlow", "Orb", "glow", glow=LIGHT)
    b.solid("OrbGlow", [blob(o, (.34, .34, .34))] + [q for i, a in enumerate(np.arange(3) * 2.094) for q in fork(o + (math.sin(a) * .26, math.cos(a) * .26, -.02), o + (math.sin(a) * .98, math.cos(a) * .98, .66), (math.cos(a), -math.sin(a), 0), .09, 3, 48, .7, i + 1)], LIGHT)
    wear(b, "Orb", *(G.fin(o + (math.sin(a) * .36, math.cos(a) * .36, -.22), (math.sin(a) * .5, math.cos(a) * .5, 1), (math.sin(a), math.cos(a), 0), .66, .15, G.GOLD, "crescent", .6) for a in np.arange(3) * 2.094 + 1.05))      # held by three golden claws
    b.spot("Orb", o, "Orb")

    # ---- the eagle's head
    f = Face(b, (0, -1.95, 5.72), 1.42, LIGHT, tilt=4, gape=24, hinge=(0, -.36, -.16))
    skull = hull([(.32, .55, .42), (.40, -.36, .50), (.54, .05, .12), (.52, -.44, .02), (.40, .46, -.34), (.36, -.50, -.30), (.22, .70, .12)], True)
    brow = hull([(.06, -.60, .40), (.11, -.94, .32), (.56, -.52, .56), (.78, .08, .76), (.62, -.32, .36), (.11, -.84, .20), (.30, -.10, .58)])
    head = F.skin(f.h(skull, *both(brow)), 320, .042, 1, True).paint(white)
    f.eyes(head, (.45, -.42, .17), (-.70, .70, -.12), [(-.36, -.14), (-.24, .14), (.36, .30), (.54, .10), (.10, -.25)], [(-.21, -.07), (-.13, .06), (.21, .18), (.23, .03), (.03, -.11)], DARK, MIST, deep=.5)
    b.put("Head", head)
    wear(b, "Head", G.place(G.brow(.62, G.GOLD, ROYAL, gem=LIGHT, light=LIGHT), f.at((0, -.62, .47)), (0, -.62, .78), (0, .78, .62)), light=LIGHT)
    beak = hull([(.24, -.44, .24), (.11, -.62, .34), (.28, -.46, -.12), (.13, -1.20, .24), (.21, -1.12, -.08), (.06, -1.40, .10), (.08, -1.42, -.14)], True)
    hook = horn([(0, -1.20, .08), (0, -1.50, .0), (0, -1.56, -.34), (0, -1.44, -.58)], .17, 6, 5, up=(1, 0, 0), full=.5)
    b.solid("Head", f.h(beak, hook), lambda c, n: np.where((c[:, 2] < f.at((0, -1.5, -.22))[2])[:, None], np.array(DARK, float), mix(HONEY, GOLD, .4 + .6 * n[:, 2])))
    b.solid("Head", f.h(*both(hull([(.15, -.86, .24), (.22, -.82, .18), (.18, -.98, .18), (.21, -.96, .12), (.10, -.9, .16)]))), DARK)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(f.hinge)))
    b.solid("Jaw", f.j(hull([(.29, -.34, -.14), (.24, -.40, -.36), (.16, -1.06, -.16), (.06, -1.24, -.14), (.10, -1.0, -.34)], True)), lambda c, n: np.where((n[:, 2] > .6)[:, None], np.array((150, 40, 60), float), mix(HONEY, BRASS, .3)))
    b.solid("Jaw", f.j(hull([(.10, -.42, -.12), (.10, -.86, -.12), (0, -1.02, -.12), (0, -.7, -.05), (.06, -.45, -.06)], True)), (240, 104, 120))
    # crest: broad feathers over each other, a bolt of light between them
    for x, long, lift in ((0, 1.95, .80), (.17, 1.75, .62), (-.17, 1.75, .62), (.32, 1.45, .40), (-.32, 1.45, .40), (.44, 1.15, .18), (-.44, 1.15, .18)):
        b.put("Head", H.feather(f.at((x, .12 + abs(x) * .4, .42 - abs(x) * .30)), (x * .9, 1, lift), long, .27, [(0, WHITE), (.35, SKY), (.62, BLUE), (1, DEEP)], up=(x * 1.6, -.3, 1), bend=.12), studs=False)
    for y, long, lift in ((-.12, 1.35, 1.5), (.14, 1.85, 1.15), (.38, 1.75, .70)):         # and three on edge, so that it is full from the side too
        b.put("Head", H.feather(f.at((0, y, .46 - y * .15)), (0, 1, lift), long, .30, [(0, WHITE), (.35, SKY), (.62, BLUE), (1, DEEP)], up=(1, 0, 0), bend=0, thick=.3), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # the pointed ears of a griffin
        e = hull([(.28, -.05, .50), (.60, .04, .30), (.46, .30, .36), (.86, .50, 1.22), (.62, .06, .80), (.40, .04, .78)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.44 * s, .1, .45))))
        b.solid("Ear" + tag, f.h(e if s > 0 else flip(e)), white)

    # ---- wings thrown up
    w = H.wing((.72, -.55, 4.05), 6.4, FLIGHT, COVERT, fold=.16, lift=52, pitch=34, size=1, seed=2)
    for tag, side in (("L", lambda q: q), ("R", H.mirror)):
        s = 1 if tag == "L" else -1
        b.part("Wing" + tag, "Body", "part", "flap", (.80 * s, -.55, 4.05))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)
        b.spot("Wing" + tag, np.array(w["tip"]) * (s, 1, 1), "Wing" + tag)

    # ---- a lion's tail with a charged end
    b.part("Tail", "Body", "part", "swish", (0, 2.3, 2.75))
    hair, _, end = H.tail([(0, 2.2, 2.75), (.15, 3.0, 2.55), (.60, 3.7, 2.75), (.95, 4.0, 3.55), (.90, 3.8, 4.5)], .46, [(0, HONEY), (.55, GOLD), (.66, DEEP), (.82, BLUE), (1, SKY)], "tuft", seed=3)
    b.put("Tail", hair, studs=False)
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    b.solid("TailGlow", fork(end - (0, 0, .25), end + (.05, -.1, 1.05), (0, 1, 0), .13, 3, 44, .7, 2), LIGHT)

    b.spot("Mouth", f.at((0, -1.3, -.3)), "Head")
    b.spot("TalonR", (-1.16, -3.5, 1.7), "ShinFR")
    b.spot("TailTip", end + (0, 0, .8), "Tail")
    return b
