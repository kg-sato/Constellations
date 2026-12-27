"""AshVulture (Legendary): a condor of ash. A bare horned skull on a naked neck, embers glowing in the collar of feathers, pale coverts over charred
flight feathers that still burn at their tips. It mantles over its prey: shoulders high, head low.
MOVE: it ducks its head between the shoulders (0 to 0.3 s), spreads both wings over it like a tent (0.3 to 0.8 s), holds and screeches with the beak wide
open (0.8 to 1.6 s), then shakes itself and folds them again (1.6 to 2.2 s).
EFFECT: ash flakes (206, 196, 190) and small embers (255, 90, 50) fall from WingL and WingR while they are open and drift outward low over the ground; Collar
flares up at the screech."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, horn, hull, loft, mix  # noqa: E402

ASH, PALE, CHAR = (206, 196, 190), (240, 234, 226), (74, 58, 64)
SOOT, SKIN, BONE = (44, 32, 40), (176, 74, 66), (252, 238, 212)
LIGHT = (255, 90, 50)
FLIGHT = [(0, SOOT), (.45, CHAR), (.72, (112, 66, 66)), (.86, (226, 74, 42)), (1, (255, 150, 70))]
COVERT = [(0, (128, 112, 112)), (.5, ASH), (1, PALE)]
RUFF = [(0, (150, 34, 30)), (.40, (236, 78, 44)), (.62, ASH), (1, PALE)]


def plume(c, n):
    return mix(mix(ASH, PALE, np.clip(n[:, 2], 0, 1) * .7), (120, 100, 104), np.clip(-n[:, 2] + .1, 0, 1) * .8)


def bone(c, n):
    return mix(BONE, (188, 150, 130), np.clip(.25 - n[:, 2] * .6, 0, 1))


def build():
    b = F.Beast("AshVulture", "Legendary", 7.4, 7.0)
    b.part("Body", None, "part", "breathe", (0, .2, 3.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    line = [(0, 2.0, 2.45), (0, 1.25, 2.70), (0, .45, 3.15), (0, -.30, 3.85), (0, -.85, 4.55), (0, -1.20, 5.0)]
    body = F.skin([loft(line, [(.42, .36, .34), (.80, .66, .62), (1.02, .86, .92), (1.06, .90, 1.02), (.92, .74, .90), (.60, .50, .60)], 8, square=.9),
                   *both(blob((.62, -.35, 4.55), (.52, .66, .48), (-30, 0, 0)))], 260, .055, 2, True).paint(plume)
    b.put("Body", body)
    rows = [[(0, -1.35, z), (.45, -1.25, z + .06), (.85, -.85, z + .12)] for z in (2.95, 3.35, 3.75, 4.10)]
    b.put("Body", Hr.fur(body, rows, (0, -.2, -1), .80, 3, [(0, CHAR), (.45, (150, 134, 134)), (1, PALE)], both=True, seed=3), studs=False)

    back = [[(0, y, z), (.45, y, z - .10), (.86, y - .05, z - .45)] for y, z in ((1.35, 3.45), (.80, 3.85), (.25, 4.45), (-.25, 5.05))]
    b.put("Body", Hr.fur(body, back, (0, .75, -.7), 1.0, 3, [(0, (120, 104, 106)), (.5, ASH), (1, PALE)], both=True, seed=9), studs=False)

    # ---- legs
    for s, tag, dy in ((1, "L", -.22), (-1, "R", .22)):
        hip = np.array((.62 * s, .35, 2.85))
        knee, heel, foot = hip + (.14 * s, -.50 + dy, -.90), hip + (.14 * s, .26 + dy, -1.70), hip + (.18 * s, -.16 + dy, -2.85)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.1 * s, .05, .3), hip, knee, knee * .4 + heel * .6], [(.38, .50), (.56, .76), (.48, .58), (.30, .32)], 8, (0, -1, 0))], 90, .05, 1).paint(plume)
        b.put("Leg" + tag, thigh)
        rows = [[knee + (.46 * s, .25, z), knee + (.50 * s, -.20, z), knee + (.0, -.62, z), knee + (-.42 * s, -.15, z)] for z in (.05, .55)]
        b.put("Leg" + tag, Hr.fur(thigh, rows, (0, .35, -1), .90, 4, COVERT, seed=5), studs=False)
        toes, claws = F.talons(foot[0], foot[1], w=1.8, l=2.1, r=.24, h=.38)
        shank = F.skin([loft([knee * .4 + heel * .6, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.26, .26, .21, .26], 7, (0, -1, 0)), *toes], 210, .04, 1)
        b.put("Leg" + tag, shank.paint(lambda c, n: mix(CHAR, (150, 112, 108), np.clip(n[:, 2], 0, 1))), studs=False)
        b.solid("Leg" + tag, claws, BONE)

    # ---- neck: naked, folded between the shoulders
    b.part("Neck", "Body", "part", "nod", (0, -1.05, 4.85))
    n_ = curve([(0, -.95, 4.75), (0, -1.50, 5.45), (0, -2.15, 5.55), (0, -2.60, 5.35)], 6)
    t = [.52, .48, .44, .41, .39, .38, .38]
    neck = F.skin([loft(n_, [(q * .92, q) for q in t], 7, (1, 0, 0))], 130, .045, 1).paint(lambda c, n: mix(SKIN, (104, 34, 44), np.clip(.2 - n[:, 2] * .8, 0, 1)))
    b.put("Neck", neck)
    for i in range(1, 6):                                   # folds of skin
        p, d, _ = F.along(n_, i)
        b.solid("Neck", [loft([p - d * .10, p, p + d * .10], [(t[i] * .94, t[i] * 1.0), (t[i] * 1.12, t[i] * 1.18), (t[i] * .94, t[i])], 7, (1, 0, 0))], lambda c, n: mix((196, 92, 78), (116, 40, 46), np.clip(.2 - n[:, 2] * .8, 0, 1)))

    # ---- collar: long feathers round the root of the neck, fire inside
    core = Hr.volume([(0, -1.62, 5.35), (0, -1.30, 5.10), (0, -.80, 4.70), (0, -.30, 4.35)], [(.62, .62), (.96, .92), (1.16, 1.0), (.9, .75)], (150, 34, 30))
    hair, _ = Hr.mane(core, [((0, -1.40, 5.18), 13, 1.55), ((0, -1.05, 4.9), 11, 1.45)], RUFF, "lock", fall=.35, seed=6)
    b.part("Mane", "Body", "part", "ruffle", (0, -1.0, 4.85))
    b.put("Mane", hair, studs=False)
    b.part("ManeGlow", "Mane", "glow", glow=LIGHT)
    b.solid("ManeGlow", [loft([(0, -1.72, 5.44), (0, -1.52, 5.28)], [(.62, .60), (.72, .70)], 9, (1, 0, 0))], LIGHT)

    # ---- the amulet it stole: a stone of embers on a chain across the breast
    top = np.array((.86, -1.42, 4.35))
    link = G.chain([top, (.52, -1.86, 3.92), (0, -2.02, 3.72)], .30, G.GOLD)
    plate, stone = G.split(G.place(G.tag(.95, G.GOLD, light=LIGHT), (0, -2.02, 3.78), (0, -1, .12)), LIGHT)
    b.put("Body", link, Hr.mirror(link), plate, studs=False)
    b.put("BodyGlow", stone, studs=False)
    b.part("Embers", "Body", "glow", "orbit", (0, -.6, 5.6), LIGHT)         # flakes that still burn circle its shoulders
    b.solid("Embers", [F.gem((math.sin(a) * q, -.6 - math.cos(a) * q, h), (math.sin(a), -math.cos(a), .5), 2, z, z * .5, z * .4, 30 * i) for i, (a, q, h, z) in enumerate(((.7, 2.5, 6.9, .17), (2.2, 2.2, 7.3, .12), (3.6, 2.6, 6.5, .15), (5.2, 2.3, 7.1, .13)))], LIGHT)

    # ---- head: a skull with the horns of a ram
    H = E.Frame((0, -2.80, 5.45), 1.42, (10, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .15, -.05))))
    skull = hull([(.30, .48, .40), (.38, -.36, .50), (.54, .04, .14), (.52, -.46, .02), (.34, .42, -.30), (.34, -.50, -.26), (.22, .62, .06)], True)
    brow = hull([(.08, -.62, .42), (.13, -.94, .36), (.56, -.56, .54), (.72, -.02, .70), (.60, -.34, .34), (.12, -.86, .24), (.32, -.08, .58)])
    head = F.skin(H(skull, *both(brow, hull([(.30, -.62, -.02), (.58, -.26, .06), (.60, .08, -.14), (.46, -.30, -.34), (.26, -.4, -.12)]))), 260, .04, 1, True).paint(bone)
    E.eyes(b, head, H, (.38, -.62, .19), (-.56, .80, -.14), (36, 14, 20), LIGHT, CHAR, 1.05, socket=[(-.38, -.16), (-.26, .16), (.32, .28), (.44, .02), (.10, -.30)])
    b.put("Head", head)
    beak = hull([(.24, -.46, .30), (.12, -.72, .38), (.30, -.50, -.12), (.14, -1.36, .26), (.22, -1.24, -.10), (.06, -1.58, .10), (.08, -1.58, -.12)], True)
    hook = horn([(0, -1.36, .08), (0, -1.66, .0), (0, -1.74, -.34), (0, -1.60, -.66)], .19, 5, 4, up=(1, 0, 0), full=.55)
    b.solid("Head", H(beak, hook, *E.row((.24, -.78, -.08), (.18, -1.20, -.08), 3, (.20, .16), .07)), lambda c, n: np.where((np.linalg.norm(c - H.at((0, 0, 0)), axis=1) > 1.30 * H.k)[:, None], np.array(SOOT, float), mix(CHAR, (132, 100, 98), n[:, 2])))
    path_ = [H.at(q) for q in ((.32, .10, .42), (.72, .46, .74), (1.06, .94, .54), (1.08, 1.08, -.08), (.96, .68, -.52), (1.04, .16, -.50), (1.22, -.10, -.22))]
    g, gem = G.split(G.horn(path_, .25 * H.k, [(0, (84, 62, 66)), (.5, (160, 130, 120)), (1, BONE)], 6, upto=.80, socket=(150, 120, 116), light=LIGHT), LIGHT)      # embers glow in the grooves
    b.put("Head", g, Hr.mirror(g), studs=False)
    b.put("HeadGlow", gem, Hr.mirror(gem), studs=False)
    b.solid("Head", H(*both(hull([(.15, -.98, .24), (.21, -.94, .18), (.17, -1.12, .17), (.20, -1.10, .10), (.10, -1.02, .16)]))), SOOT)
    hinge = (0, -.36, -.18)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 28)
    b.solid("Jaw", J(hull([(.30, -.34, -.16), (.24, -.40, -.40), (.18, -1.20, -.18), (.06, -1.42, -.14), (.10, -1.08, -.38)], True)), lambda c, n: np.where((n[:, 2] > .55)[:, None], np.array((150, 30, 36), float), mix(CHAR, SOOT, .4)))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", J(hull([(.12, -.42, -.13), (.11, -.92, -.13), (0, -1.16, -.13), (0, -.76, -.05), (.07, -.46, -.06)], True)), LIGHT)

    # ---- wings, mantled: high at the wrist, hanging down on both sides
    w = Hr.wing((.78, -.45, 4.55), 6.0, FLIGHT, COVERT, fold=.36, lift=40, pitch=58, sweep_=-8, size=1, under=[(0, SOOT), (1, CHAR)], seed=4)
    for tag, side in (("L", lambda q: q), ("R", Hr.mirror)):
        b.part("Wing" + tag, "Body", "part", "flap", (.85 if tag == "L" else -.85, -.40, 4.55))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)
        b.put("Wing" + tag, side(G.claw([w["wrist"], w["wrist"] + (.10, -.35, .45), w["wrist"] + (-.05, -.75, .75)], .18, [(0, CHAR), (.5, (176, 150, 140)), (1, BONE)])), studs=False)

    b.part("Tail", "Body", "part", "fan", (0, 1.75, 2.55))
    b.put("Tail", Hr.fan((0, 1.60, 2.55), (0, 1, -.32), 2.3, 5, FLIGHT, 62, cover=COVERT), studs=False)

    b.spot("Mouth", H.at((0, -1.3, -.4)), "Jaw")
    b.spot("Collar", (0, -1.6, 5.3), "Mane")
    b.spot("WingL", w["tip"], "WingL")
    b.spot("WingR", w["tip"] * (-1, 1, 1), "WingR")
    return b
