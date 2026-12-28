"""PlanetOtter, version B: a river beast as long as a road, reared up on its haunches, with a planet's ring turning round its waist. A slim trunk that swings from the tail to the neck, a
cream throat, plates with fins down the back, webbed hands open before the chest, a broad flat head with thick whisker pads and two sabres. Finely cut are its things: the ring with
its moons, the neck rings, the planet on its chain, plates and bronze rings on the legs, the bands on the sabres.
    python tools/art/turn.py tools/art/beasts_form/B/PlanetOtter.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "PlanetOtter", "round", 1.0, 1.0, 3.6, .13
FACE = 4.2
CLOSE = [("ArmL", 4.4, 10, 30), ("Body", 6.0, 6, 0), ("Body", 7.0, 14, 145), ("LegL", 4.4, 14, 50), ("Tail2", 5.0, 14, 130)]
POSE = {"LegL": (24, 0, 0), "LegR": (-22, 0, 0), "ArmL": (-30, 0, 0), "ArmR": (26, 0, 0), "Head": (8, 0, 22), "Jaw": (-14, 0, 0), "Tail": (0, 0, 16), "Tail2": (0, 0, 16)}
SHADE = .75
SEA = K.fur((116, 194, 242), (52, 132, 204), (24, 74, 146), (12, 40, 96))
TOP, COAT, DEEP = SEA(.55), SEA(.10), SEA(-.45)
PALE = K.fur((255, 250, 236), (250, 238, 212), (204, 180, 158), (150, 124, 112))
CREAM = PALE(.10)
PLATE = ((84, 120, 200), (50, 82, 158), (20, 36, 90))
FIN = ((255, 250, 236), (236, 222, 196), (180, 160, 148))
NOSE = ((40, 58, 116), (24, 38, 84), (14, 22, 52))
PIT = ((12, 22, 50), (8, 16, 40), (6, 10, 26))
PINK = ((250, 176, 172), (232, 146, 148), (184, 104, 116))
GUM = ((150, 52, 92), (120, 34, 72), (80, 20, 50))
TONGUE = ((250, 128, 150), (240, 104, 128), (186, 66, 92))
GLOW, SEAMAIL, SAND = (60, 230, 255), ((14, 26, 74), (46, 78, 158), (120, 168, 232)), ((120, 92, 70), (214, 186, 130), (255, 240, 200))
BRONZE = [(0, (120, 92, 70)), (.5, (214, 186, 130)), (1, (255, 240, 200))]


def prepare(b, clay):
    B.shed(b, ("Ring", "BodyGlow", "Tail2Glow"), ("Body", "Arm", "HeadFace"))
    X.drop(b, "Body", lambda mid, col: not (mid[2] > 4.95 and mid[1] < .1 and col[0] > col[2]))                    # only the rings round its neck stay
    for tag in "LR":
        X.drop(b, "Arm" + tag, lambda mid, col: mid[1] < -.95)      # the old hands
    X.drop(b, "HeadFace", lambda mid, col: abs(mid[0]) < .72 and min(col) > 235)                                    # the old teeth, not the whiskers and the sabres
    B.face(b, clay, (0, -1.16, 6.04), 1.26, 17, (0, -.32, -.2), 27, (.46, -.72, .20), (.42, -.90, .10), NOSE[1], .31, .195)


# ------------------------------------------------------------------------------------------------ the animal

def back(clay, part, line, r, idx, long):
    """plates that lie over each other down the back, a fin on each: large, small, middle"""
    for i in idx:
        t = X.unit(line[min(i + 1, len(line) - 1)] - line[i - 1])
        up = np.cross((1.0, 0, 0), t)
        up, q, p = up if up[1] + up[2] * .8 > 0 else -up, r[i], line[i]
        t = t if t[2] < 0 or t[1] > 0 else -t               # towards the tail
        clay.tube(part, [p - t * long * .50 + up * q * .78, p + up * q * .94, p + t * long * .42 + up * q * .98], [(q * .52, .06), (q * .84, .14), (q * .70, .10)], up, PLATE, cut=.6)
        h = (.62, .34, .48)[i // 2 % 3] * q
        clay.lock(part, [p - t * .22 + up * q * .98, p + t * .16 + up * (q + h * .62), p + t * .58 + up * (q + h * 1.05)], (1, 0, 0), .24, .09, (FIN,), slim=(1, .55))


def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    K.skull(f, COAT, "cat", wide=1.16, high=.86)
    K.cheeks(f, COAT, "cat", wide=1.26, high=.92)
    K.lips(f, CREAM, "cat", wide=1.24, high=1.06)           # the thick pads that carry the whiskers
    K.jaw(j, CREAM, "cat", wide=1.12)
    one((0, -.64, -.265), (.32, .38, .02), tone=GUM, bev=0)
    j.add((0, -.60, -.245), (.26, .34, .02), tone=GUM, bev=0)
    K.brow(f, TOP, ((.05, -.96, .23), (.24, -.88, .33), (.54, -.66, .46), (.84, -.26, .54)), .13, .10)
    B.eyes(b, clay, COAT, DEEP, NOSE, PIT, GLOW, -16, -14, .84)
    one((0, -1.10, .075), (.185, .09, .090), (8, 0, 0), NOSE, bev=.06)
    B.nostrils(f, .090, .055, .045, .032, PIT)
    # sabres, small teeth between and behind them, tongue
    B.teeth(f, (.065, -1.03, -.17), (.175, -1.01, -.18), 2, -.13, .050, "HeadFace")
    B.teeth(f, (.40, -.72, -.24), (.46, -.50, -.28), 2, -.13, .055, "HeadFace")
    B.fang(j, [(.17, -.92, -.26), (.18, -.96, -.06), (.17, -.92, .10)], .070, "JawFace", slim=(1, .60))
    B.teeth(j, (.25, -.72, -.24), (.29, -.48, -.24), 2, .12, .055, "JawFace")
    j.add((0, -.56, -.20), (.17, .28, .05), (-4, 0, 0), TONGUE, part="JawFace", bev=.04)
    # small round ears
    for y, k, tone in ((.14, 1.0, COAT), (.065, .60, PINK)):
        B.tube(f, [(.66, y, .22 + .06 * (k < 1)), (.78, y, .44), (.86, y, .60 - .05 * (k < 1))], [(.15 * k, .09), (.20 * k, .10), (.11 * k, .07)], (0, -1, 0), tone, part="EarL", twin=True)
    for y, z, long in ((.12, .10, .72), (.12, -.16, .78)):  # short fur where the cheek ends
        p = f.at((.72, y, z))
        clay.lock("Head", [p, p + A((.22, .32, -.14)) * long, p + A((.30, .62, -.50)) * long], (.8, -.3, .5), .20, .08, (COAT, TOP), slim=(1, .60), twin=True)


def sculpt(b, clay):
    head(b, clay)
    line = F.curve([(0, 1.72, 1.36), (0, 1.16, 1.60), (0, .56, 2.16), (0, .08, 3.02), (0, -.28, 3.90), (0, -.50, 4.62), (0, -.70, 5.22), (0, -.98, 5.72)], 14)
    r = np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, 8), (.62, .92, .88, .76, .92, .80, .54, .50))
    B.trunk(clay, [(*line[i][1:], r[i] * .97, r[i], .26) for i in range(1, 15)], (CREAM, COAT, COAT, COAT, COAT, COAT))
    b.line = line
    clay.tube("Body", [(.30, -.86, 4.80), (.42, -1.04, 4.40), (.44, -1.04, 3.96), (.34, -.80, 3.58)], [(.20, .07), (.36, .16), (.38, .18), (.24, .07)], (.3, -1, .1), COAT, twin=True)
    clay.tube("Body", [(.40, .60, 2.20), (.62, 1.0, 1.88), (.62, 1.40, 1.42), (.44, 1.66, 1.10)], [(.30, .10), (.60, .30), (.56, .28), (.30, .10)], (1, .1, .3), COAT, twin=True)
    back(clay, "Body", line, r, range(2, 12, 2), .66)
    # the bib: three rows of pale locks on throat and breast
    B.tuft(clay, "Body", [(x, -1.13 - .06 * (x == 0), 4.36) for x in (-.26, 0, .26)], ((0, -.05, -.42), (0, .06, -.88)), (0, -1, 0), .20, (CREAM, CREAM), slim=(1, .60))
    B.tuft(clay, "Body", [(x, -1.05 - .05 * (abs(x) < .2), 4.74) for x in (-.36, -.13, .13, .36)], ((0, -.10, -.36), (0, -.04, -.76)), (0, -1, .1), .18, (CREAM, CREAM), slim=(1, .60))
    for tag, s, dy in (("L", 1, -.14), ("R", -1, .14)):
        q = lambda *p: [(x * s, y, z) for x, y, z in p]                                                         # noqa: E731, B023
        clay.tube("Leg" + tag, q((.62, 1.16, 2.16), (.80, 1.04, 1.80), (1.04, .52 + dy, 1.32), (1.12, .24 + dy, 1.02)), [(.44, .24), (.74, .44), (.56, .40), (.34, .30)], (s, 0, .2), COAT)
        clay.tube("Leg" + tag, q((1.10, .26 + dy, 1.16), (1.11, .62 + dy, .92), (1.13, 1.06 + dy, .54), (1.14, .96 + dy, .20)), [(.34, .32), (.38, .34), (.32, .32), (.30, .32)], (s, 0, 0), COAT)
        B.foot(clay, "Leg" + tag, 1.14 * s, .36 + dy, (-.42, -.14, .14, .42), .145, DEEP, (FIN,), wide=.56, long=1.22, high=1.0, hook=1.15)
        # arms: one piece from the shoulder to the wrist; webbed hands with a skin between the fingers
        hand, d, palm = ((1.36, -1.66, 4.34), (.02, -.96, .10), (0, -.3, -1)) if s > 0 else ((-1.62, -1.24, 4.98), (-.22, -.52, .82), (0, -.9, -.5))
        w, m = A(hand), A(X.unit(d))
        clay.tube("Arm" + tag, [*q((.50, -.34, 4.30), (.84, -.42, 4.30), (1.42, -.62, 4.06)), w - m * .10 + (0, .06, 0), w + m * .12], [(.36, .34), (.50, .46), (.38, .35), (.30, .27), (.31, .22)], (0, 0, 1), COAT)
        h = B.hand(clay, "Arm" + tag, w, d, palm, s, 1.18, 4, .22, .58, (COAT, COAT, DEEP), (FIN,), thumb=False, nail=1.05)
        B.tube(h, [(0, .60, .02), (0, .92, .05), (0, 1.02, .07)], [(.42, .05), (.47, .035), (.40, .02)], (0, 0, -1), DEEP)
    # tail: thick, armoured, it ends in a rudder of three blades
    line = F.curve([(0, 1.62, 1.34), (0, 2.45, .92), (.14, 3.40, .74), (.34, 4.30, 1.06), (.42, 4.92, 1.86)], 12)
    r = np.linspace(.62, .28, 13)
    for part, i0, i1 in (("Tail", 0, 6), ("Tail2", 6, 12)):
        q = [line[i0] - (line[i0 + 1] - line[i0]) * .45, *line[i0:i1 + 1:2]]
        clay.tube(part, q, [(r[i0] * .70,) * 2, *[(v, v) for v in r[i0:i1 + 1:2]]], (0, .2, 1), COAT)
        back(clay, part, line, r, range(i0 + 1, i1, 2), .60)
    p, t = line[12], X.unit(line[12] - line[11])
    n = np.cross((1.0, 0, 0), t)
    for x, long, tone in ((0, 1.75, FIN), (1, 1.45, PLATE), (-1, 1.45, PLATE)):
        a = A((x, 0, 0))
        e = 0 if x else .035                                # the middle one is thicker: no two of them end in one plane
        clay.tube("Tail2", [p - t * .30 + a * .10, p + t * long * .30 + a * .40, p + t * long * .62 + a * .56, p + t * long + a * .74], [(.16, .10 + e), (.27, .11 + e), (.26, .09 + e), (.05, .03 + e / 2)], n, tone)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    K.spark(b, b.eye, b.look, .038)
    # ---- a light between two bronze bands on each sabre (the sabres are kept from the carved head)
    for q in (1, -1):
        t = G.tusk([f.at(p) for p in ((.30 * q, -.98, -.08), (.35 * q, -1.12, -.42), (.33 * q, -1.08, -.80), (.28 * q, -.92, -1.08))], .165, [(0, (214, 190, 150)), (.4, (255, 248, 228)), (1, (255, 255, 255))], BRONZE, (.30,), up=(0, -1, 0), light=GLOW)
        put("HeadGlow", G.split(t, GLOW)[1])
    # ---- plates down the thighs, a bronze ring above each foot
    for tag, s, dy in (("L", 1, -.14), ("R", -1, .14)):
        p = clay.hit("Leg" + tag, (0, .86, 1.74), (s, 0, 0))
        X.LEAN[0] = 2
        put("Leg" + tag, X.lames(p + (.04 * s, 0, .40), (s, 0, .14), (0, -.30, -1), .40, .48, 3, SEAMAIL, .07))
        X.LEAN[0] = 0
        a, z = A((1.12 * s, .82 + dy, .74)), A((1.13 * s, 1.04 + dy, .56))
        put("Leg" + tag, K.sleeve(a, z, (s, 0, 0), .37, .36, [SAND[0], SAND[2], SAND[1], SAND[2], SAND[0]], ((0, -.05), (.05, .08), (.35, .05), (.65, .05), (.95, .08), (1, -.05))))
    # ---- a planet of cut stone with its own ring, on a chain before the breast
    p = clay.hit("Body", (0, 0, 3.62), (0, -1, 0)) + (0, -.26, 0)
    set_, stone = X.jewel(p, (0, -1, .05), .25, GLOW, SAND, 8)
    x, y, w = X.unit((1, 0, .22)), X.unit((0, -.90, -.42)), X.unit((0, -.42, .90))
    put("Body", set_, stone, X.rings([X.ring_of(14, p + (0, -.04, 0) + w * z, x, y, r) for r, z in ((.50, -.02), (.50, .03), (.38, .03), (.38, -.02))], [SAND[2], SAND[1], SAND[0], SAND[0]], loop=True))
    X.LEAN[0] = 2
    for s in (1, -1):
        put("Body", X.chain([p + (.10 * s, .02, .34), p + (.36 * s, -.02, .80), p + (.52 * s, .30, 1.40)], .26, .17, .036, SAND))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
