"""RadarBat, version B: a sonar fiend. Two ears like radar dishes with rings of light in them, a nose like a spear, long fangs in a broad short face, a white ruff on a hunched
violet body, wings with a great hook at each wrist, a barbed tail. Finely cut are only its things: the resonator of cut light on its chains, the broken shackles, the iron rings on
its tail and in one ear.
    python tools/art/turn.py tools/art/beasts_form/B/RadarBat.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "RadarBat", "slit", 1.0, 1.05, 3.8, .12
FACE = 5.0
CLOSE = [("LegL", 3.6, 12, 50), ("Body", 4.8, 6, 20), ("EarL", 3.6, 4, 10), ("Tail", 4.0, 14, 120)]
POSE = {"WingL": (0, -26, 0), "WingR": (0, 26, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Head": (8, 0, 20), "Tail": (12, 0, 14), "Jaw": (-10, 0, 0), "EarL": (0, 10, 0)}
SHADE = .75
VIOLET = K.fur((178, 154, 255), (116, 88, 220), (74, 52, 162), (44, 28, 108))
LILAC = K.fur((255, 253, 255), (226, 218, 252), (172, 156, 226), (116, 96, 182))
FUR, TOP, LOW, NIGHT = VIOLET(), VIOLET(.5), VIOLET(-.5), VIOLET(-1)
RUFF, WHITE, PALE = LILAC(-.2), LILAC(.3), LILAC(-.55)
HOOK = [((136, 122, 196), (106, 92, 168), (72, 58, 128)), ((214, 212, 244), (190, 186, 230), (146, 140, 196)), ((255, 255, 255), (238, 238, 252), (196, 196, 226))]
SKIN = [((92, 68, 184), (76, 54, 164), (56, 38, 130)), ((114, 88, 214), (98, 72, 196), (72, 52, 156)), ((142, 116, 238), (124, 98, 222), (94, 72, 180)), ((176, 152, 252), (158, 132, 242), (122, 98, 206))]
BONE = ((255, 255, 255), (240, 244, 255), (196, 202, 232))
SHANK = (((92, 70, 176), (76, 56, 156), (52, 36, 120)), ((112, 88, 200), (94, 72, 180), (66, 48, 140)), ((156, 132, 236), (134, 110, 218), (98, 76, 176)))
PIT, GUM, TONGUE = ((44, 30, 96), (30, 18, 72), (20, 12, 52)), ((158, 48, 112), (130, 34, 92), (92, 22, 68)), ((255, 134, 190), (236, 100, 168), (180, 62, 126))
LIGHT = (60, 230, 255)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -1.10, 4.92)), 1.32, 4
LOOK, EYES = X.unit((.52, -.84, .14)), A((.47, -.68, .22))
TRUNK = [(.80, 1.98, .54, .50), (.62, 2.46, .82, .70), (.22, 3.10, 1.04, .88), (-.12, 3.80, 1.14, .94), (-.52, 4.42, .84, .78)]
ROOT, ELBOW, WRIST = (.60, .05, 3.95), (2.10, .72, 5.05), (3.10, -.20, 6.40)
TIPS = [[WRIST, (4.55, -.20, 6.95), (5.75, .50, 6.35)], [WRIST, (4.60, .45, 5.55), (5.55, 1.20, 4.20)], [WRIST, (3.95, .85, 4.70), (4.45, 1.65, 2.75)], [WRIST, (3.20, .95, 4.30), (3.02, 1.75, 2.05)]]
INNER, EDGE = [ELBOW, (1.95, 1.25, 3.85), (1.80, 1.80, 2.35)], [ROOT, (.72, .62, 3.20), (.60, .95, 2.40)]
TAIL = F.curve([(0, .72, 2.10), (0, 1.45, 1.72), (.08, 2.15, 1.78), (.14, 2.72, 2.35)], 6)
DISH = A([(-.10, -1.02), (.36, -.90), (.68, -.48), (.80, .06), (.72, .60), (.48, 1.08), (.12, 1.50), (-.26, 1.08), (-.52, .52), (-.60, -.10), (-.44, -.80)])


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.32, -.20), 30, EYES, LOOK, .34, .19, NIGHT[1], keep=("ChainL", "ChainR"))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, FUR, "cat", wide=1.10)
    K.cheeks(f, FUR, "cat", wide=1.10)
    K.lips(f, TOP, "cat", wide=1.10)
    f.add((0, -.70, -.215), (.215, .28, .02), tone=GUM, bev=0)
    # a nose like a spear, light runs up its middle
    f.add((0, -1.14, .08), (.19, .09, .11), tone=TOP, bev=.05)
    f.add((.090, -1.240, .08), (.042, .03, .046), (0, 0, 0), PIT, twin=True, bev=0)
    up = f.R @ X.unit((0, -1, .20))
    clay.tube("Head", [f.at(p) for p in ((0, -1.12, .12), (0, -1.12, .42), (0, -1.04, .74), (0, -.92, 1.12))], [(.17 * HEAD_K, .09), (.27 * HEAD_K, .10), (.17 * HEAD_K, .09), (.02, .02)], up, RUFF, n=4)
    clay.tube("HeadGlow", [f.at(p) for p in ((0, -1.165, .28), (0, -1.155, .46), (0, -1.075, .86))], [(.05, .10), (.11, .10), (.02, .06)], up, GLOW, n=4)
    W.eye(clay, f, EYES, LOOK, FUR, NIGHT, PIT, None, .92)
    K.brow(f, TOP, ((.12, -.92, .34), (.32, -.76, .47), (.62, -.48, .62), (.90, -.10, .78)), .150, .095)
    K.jaw(j, FUR, "cat", wide=1.05)
    j.add((0, -.58, -.262), (.190, .28, .02), tone=GUM, bev=0)
    j.add((0, -.62, -.235), (.17, .30, .035), (-4, 0, 0), TONGUE, part="JawFace", bev=0)
    W.teeth(clay, f, "HeadFace", [(.28, -1.02, -.17), (.38, -.90, -.20), (.44, -.68, -.25), (.50, -.46, -.29)], 4, BONE, .070, .66)
    W.teeth(clay, j, "JawFace", [(.17, -.98, -.25), (.22, -.84, -.25), (.27, -.60, -.26), (.31, -.36, -.25)], 3, BONE, .062, .44, 1)
    # the dishes: a raised rim round a bowl, two rings of light in it, the spear that sends in its middle
    look, high = f.R @ X.unit((.30, -.95, .10)), f.R @ A((.42, .16, .90))
    high = X.unit(high - look * (high @ look))
    side, mid = np.cross(high, look), f.at((1.02, -.02, 1.42))
    ring = lambda k, z: mid + (np.outer(DISH[:, 0] * k, side) + np.outer((DISH[:, 1] - .18) * k + .18, high)) * HEAD_K + look * z         # noqa: E731
    clay.form("EarL", [ring(.90, -.20), ring(1.0, -.04), ring(.98, .06), ring(.84, .08), ring(.80, -.08)], FUR, twin=True, solid=False)
    clay.form("EarL", [ring(.90, -.20), ring(.90, -.09)], LOW, twin=True)
    for k, z, tone, part in ((.82, -.055, RUFF, "EarL"), (.68, -.035, GLOW, "EarLGlow"), (.60, -.015, PALE, "EarL"), (.42, .005, GLOW, "EarLGlow"), (.35, .025, RUFF, "EarL")):
        clay.form(part, [ring(k, -.12), ring(k, z)], tone, twin=True)
    o = mid + high * .18 * HEAD_K
    clay.tube("EarLGlow", [o - high * .30 + look * .05, o + look * .05, o + high * .36 + look * .05], [(.02, .05), (.11, .06), (.02, .05)], look, GLOW, twin=True, n=4)
    clay.tube("EarL", [f.at(p) for p in ((.42, .08, .22), (.62, .14, .60), (.90, .16, 1.10))], [(.34 * HEAD_K, .26 * HEAD_K), (.30 * HEAD_K, .20 * HEAD_K), (.20 * HEAD_K, .08 * HEAD_K)], look, FUR, twin=True)


def body(b, clay):
    W.trunk(clay, TRUNK, (PALE, PALE, FUR, FUR, FUR, FUR))
    clay.tube("Body", [(.24, -.98, 4.06), (.50, -.98, 3.62), (.44, -.72, 3.02)], [(.22, .16), (.46, .30), (.22, .14)], (0, -1, 0), PALE, twin=True)       # its breast
    clay.tube("Body", [(.36, -.16, 4.10), (.80, .02, 4.04), (1.10, .16, 4.18)], [(.40, .40), (.42, .40), (.26, .26)], (0, 0, 1), FUR, twin=True)
    # the ruff of the hunched back: two rounds of long broad locks
    clay.tube("Body", [(0, -.96, 4.62), (0, -.56, 4.46), (0, -.08, 4.12), (0, .30, 3.80)], [(.70, .62), (.96, .84), (.94, .78), (.50, .36)], (0, .5, .8), RUFF)
    for (y, z), r, n, long, w, tones, out in (((-.16, 4.30), (1.00, .84), 10, 1.55, .34, (PALE, RUFF, WHITE), .34), ((-.66, 4.66), (.78, .70), 10, 1.30, .31, (RUFF, RUFF, WHITE), .46)):
        W.hackle(clay, "Body", (0, y, z), r, np.arange(n) * 360 / n, long, w, tones, out, (0, .12, -1), thick=.08, tip=.14, full=.50, bend=.06)
    for tag, s, dy in (("L", 1, -.14), ("R", -1, .14)):
        hip = A((.56 * s, .42, 2.30))
        W.bird_leg(clay, tag, hip, hip + (.32 * s, -.62 + dy, -.62), hip + (.26 * s, .02 + dy, -1.28), hip + (.30 * s, -.30 + dy, 0), (FUR, FUR, TOP), SHANK, BONE, s=.78, long=1.0, w=.165, high=.31, count=6, spur=False, shank=.18, fall=.56)
    clay.tube("Tail", TAIL, np.stack([np.linspace(.32, .13, 7)] * 2, 1), (1, 0, 0), FUR)
    t = X.unit(TAIL[6] - TAIL[5])
    up = X.unit((0, -t[2], t[1]))
    for e in (1, -1):                                       # the barb at its end
        clay.tube("Tail", [TAIL[6] - t * .16, TAIL[6] + t * .18 + up * .30 * e, TAIL[6] - t * .06 + up * .62 * e], [(.12, .09), (.13, .08), (.02, .02)], (1, 0, 0), HOOK[1], n=4)
    W.spike(clay, "Tail", [TAIL[6] - t * .10, TAIL[6] + t * .40, TAIL[6] + t * .86], .17, HOOK, (1, 0, 0))


def wings(clay):
    W.skin_wing(clay, ROOT, ELBOW, WRIST, TIPS, INNER, EDGE, SKIN, (TOP, FUR, LOW), HOOK[:2], 1.0, ((0, 1), (.5, .72), (1, 1)), nail=.16)
    W.spike(clay, "WingL", F.curve([(3.05, -.10, 6.30), (3.14, -.98, 7.16), (3.02, -1.86, 7.02), (2.92, -2.16, 6.22)], 6), .33, HOOK, (1, 0, 0), (.86, 1, .94, .80, .60, .36, .08), True, 8)
    W.spike(clay, "WingL", [ELBOW, (2.32, 1.12, 5.50), (2.40, 1.60, 6.02)], .19, HOOK, (1, 0, 0), None, True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _mech as M
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    for s, tag, dy in ((1, "L", -.14), (-1, "R", .14)):     # a broken shackle on each foot: it got away from somewhere
        hip = A((.56 * s, .42 + dy, 2.30))
        heel, toe = hip + (.26 * s, .02, -1.28), hip + (.30 * s, -.30, -2.25)
        put("Leg" + tag, X.shackle(heel * .42 + toe * .58, toe - heel, .30, .36, "iron", (.35 * s, -1, 0)))
    steel = M.metal((206, 216, 246), (92, 98, 150))
    b.solid("Tail", [M.hoop(TAIL[i], TAIL[i + 1] - TAIL[i - 1], .30 - .025 * i, .06, .09, 8, bevel=1) for i in (2, 4)], steel)
    # the resonator before the ruff, on chains
    front = lambda x, z: clay.hit("Body", (x, 0, z), (0, -1, 0))                                               # noqa: E731
    p = min((front(0, z) for z in (3.4, 3.6, 3.8)), key=lambda q: q[1]) * (1, 1, 0) + (0, -.14, 3.56)
    ring, stone = X.jewel(p, (0, -1, .12), .30, LIGHT, "silver", 8, long=1.25)
    put("Body", ring, stone)
    for s in (1, -1):
        put("Body", X.chain([p + (.36 * s, .02, .10), front(.66 * s, 3.92) + (0, -.07, 0), front(.92 * s, 4.24) + (0, -.07, 0)], .30, .20, .042, "silver"))
    for q in ((1.66, .10, 1.10), (1.70, .06, 1.42)):
        put("EarL", X.link(f.at(q), (1, 0, .1), (0, -1, 0), .30, .30, .042, "silver"))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
