"""LightningGriffin, version B: a griffin as on a coat of arms. An eagle in front, white head, royal blue breast and wings with white ends under golden coverts; a golden lion behind
with a charged tuft at its tail; pointed ears and a crest of broad feathers. Finely cut are only its things: the royal shield on its chain, the chamfron over the beak, bracelets with
stones, bands on the lion's legs, and the ball of lightning in three golden claws before the talon that strikes.
    python tools/art/turn.py tools/art/beasts_form/B/LightningGriffin.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LightningGriffin", "round", 1.0, 1.1, 3.6, .12
FACE = 5.0
CLOSE = [("ShinFL", 4.0, 12, 40), ("Body", 6.0, 6, 10), ("Tail", 5.0, 14, 120)]
POSE = {"WingL": (0, -20, 0), "WingR": (0, 20, 0), "LegFL": (24, 0, 0), "ShinFL": (-18, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0),
        "Head": (8, 0, 20), "Jaw": (-10, 0, 0), "Tail": (0, 0, 16)}
SHADE = .75
SNOW = K.fur((255, 255, 255), (232, 238, 252), (178, 192, 232), (116, 132, 186))
BLUE = K.fur((128, 184, 255), (58, 122, 240), (32, 72, 182), (20, 42, 122))
GOLD = K.fur((255, 232, 128), (252, 190, 58), (216, 134, 34), (150, 84, 26))
WHITE, MIST, ROYAL, SKY, DEEP = SNOW(.2), SNOW(-.35), BLUE(), BLUE(.8), BLUE(-.55)
LION, HONEY, BRASS = GOLD(), GOLD(.42), GOLD(-.45)
BEAK = ((255, 222, 112), (250, 186, 58), (206, 124, 34))
SHANK = (((232, 156, 44), (212, 130, 34), (166, 92, 24)), BEAK, ((255, 236, 150), (255, 210, 90), (222, 150, 44)))
IRON = ((92, 96, 150), (56, 60, 108), (32, 34, 72))
PIT, MOUTH, TONGUE = ((40, 42, 84), (28, 30, 66), (18, 20, 48)), ((176, 60, 80), (150, 42, 62), (106, 26, 44)), ((250, 134, 146), (238, 104, 120), (186, 66, 86))
LIGHT = (110, 224, 255)
GLOW = (LIGHT,) * 3
SHIELD = ((18, 30, 96), (44, 78, 190), (255, 214, 92))
P, HEAD_K, TILT = A((0, -1.95, 5.72)), 1.42, 4
LOOK, EYES = X.unit((.66, -.74, .08)), A((.45, -.45, .15))
TRUNK = [(-1.80, 3.36, .78, .84), (-1.24, 3.32, 1.10, 1.04), (-.50, 3.14, 1.08, .94), (.30, 2.98, .90, .74), (1.00, 2.88, .80, .64), (1.62, 2.80, .86, .68), (2.22, 2.68, .62, .52)]
FRONT = {"FL": ((.92, -1.15, 3.05), (1.12, -1.05, 1.62), (1.13, -1.04, .84), (1.14, -1.30)), "FR": ((-.92, -1.20, 3.05), (-1.12, -1.35, 1.62), (-1.13, -1.52, .84), (-1.14, -1.90))}
HIND = {"HL": ((.74, 1.55, 2.75), (1.00, 1.02, 1.66), (.98, 2.08, .98), (1.0, 1.86)), "HR": ((-.74, 1.55, 2.75), (-1.00, 1.18, 1.66), (-.98, 2.36, .98), (-1.0, 2.14))}
TAIL = F.curve([(0, 2.05, 2.76), (.15, 3.0, 2.55), (.60, 3.7, 2.75), (.95, 4.0, 3.55), (.90, 3.8, 4.5)], 6)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.36, -.16), 24, EYES, LOOK, .36, .21, MIST[1], keep=("Orb", "OrbGlow"))
    b.wing = W.lay_wing((.72, -.55, 4.05), 6.4, fold=.16, lift=52, pitch=34, size=1, seed=2)


def head(b, clay):
    f, j = b.head, b.jaw
    leaf = lambda p, q, up, w, tones, **k: W.plume(clay, "Head", f.at(p), f.at(q), f.R @ A(up, float), w * HEAD_K, tones, **dict(dict(twin=True, thick=.06), **k))      # noqa: E731
    K.skull(f, WHITE, "beak")
    K.cheeks(f, WHITE, "beak")
    W.beak(f, [(-.42, .12, .30, .27), (-.82, .17, .255, .245), (-1.16, .12, .195, .205), (-1.40, -.03, .135, .155), (-1.52, -.28, .080, .105), (-1.46, -.60, .014, .018)], [BEAK, BEAK, BEAK, IRON, IRON], holes=(-.82, .20, .09, .032, PIT))
    W.beak(j, [(-.22, -.28, .28, .115), (-.72, -.25, .220, .100), (-1.06, -.23, .145, .072), (-1.30, -.24, .02, .02)], BEAK)
    j.add((0, -.62, -.140), (.155, .36, .02), tone=MOUTH, bev=0)
    j.add((0, -.60, -.120), (.088, .28, .03), (-3, 0, 0), TONGUE, bev=0)
    W.eye(clay, f, EYES, LOOK, WHITE, MIST, PIT, None, .94)
    K.brow(f, WHITE, ((.08, -.84, .36), (.26, -.68, .46), (.56, -.32, .58), (.80, .12, .76)), .140, .090)
    leaf((.50, -.12, -.14), (.80, .52, -.30), (1, -.35, 0), .17, (WHITE, WHITE))
    # the crest: seven broad feathers from white to deep blue, the middle ones highest
    for x, y, long, lift, w in ((0, .02, 1.52, 1.10, .20), (.16, .10, 1.42, .80, .20), (.32, .18, 1.24, .46, .19), (.44, .26, 1.02, .18, .17)):
        p, d = A((x, y, .50 - x * .34)), X.unit((x * 1.1, 1, lift))
        leaf(p, p + d * long, (x * 1.6, -.4, 1), w, (WHITE, SKY, ROYAL), bend=.05, twin=x > 0)
    # the pointed ears of a griffin, blue inside
    path = [f.at(q) for q in ((.40, .02, .36), (.58, .14, .78), (.84, .44, 1.28))]
    up = f.R @ X.unit((.35, -.85, .35))
    clay.tube("EarL", path, [(.20 * HEAD_K, .09 * HEAD_K), (.17 * HEAD_K, .08 * HEAD_K), (.02, .02)], up, WHITE, twin=True, n=4)
    clay.lock("EarL", [q + up * .11 * HEAD_K for q in (path[0] * .8 + path[1] * .2, path[1], path[1] * .3 + path[2] * .7)], up, .10 * HEAD_K, .03, (DEEP, ROYAL), twin=True)


def body(b, clay):
    blue, lion = (ROYAL, ROYAL, ROYAL, ROYAL, DEEP, DEEP), (LION, LION, LION, LION, BRASS, BRASS)
    W.trunk(clay, TRUNK, [blue, blue, blue, lion, lion, lion, lion])
    clay.tube("Body", [(0, -.95, 3.55), (0, -1.45, 4.25), (0, -1.70, 4.95), (0, -1.86, 5.55)], [(.96, .92), (.84, .82), (.70, .70), (.62, .62)], (0, 1, .3), [ROYAL, MIST, WHITE])
    clay.tube("Body", [(.40, -2.10, 3.90), (.58, -2.06, 3.40), (.52, -1.70, 2.80)], [(.20, .16), (.46, .34), (.24, .16)], (0, -1, 0), ROYAL, twin=True)
    # where the eagle ends broad blue feathers lie over the lion; blue on the breast, three rounds of white hackles round the neck
    W.rows(clay, TRUNK, (2,), 11, (0, 132), 1.30, ((ROYAL, SKY),), 1, tip=.5)
    W.breast(clay, ((3.02, 3), (3.60, 4)), .58, ((ROYAL, SKY),), long=.86)
    for (y, z), r, n, long, w, tones in (((-1.52, 4.62), (.86, .86), 11, 1.36, .30, (MIST, WHITE)), ((-1.70, 5.10), (.70, .72), 10, 1.20, .27, (WHITE, WHITE)), ((-1.84, 5.52), (.60, .62), 9, .98, .25, (WHITE, WHITE))):
        W.hackle(clay, "Body", (0, y, z), r, np.arange(n) * 360 / n + (180 / n if n % 2 == 0 else 0), long, w, tones, .24)
    clay.tube("Body", [(.34, -.52, 4.02), (.82, -.54, 4.06), (1.16, -.48, 4.22)], [(.36, .36), (.42, .40), (.28, .28)], (0, 0, 1), ROYAL, twin=True)
    # the tail of a lion with a tuft of blue, a bolt in it
    clay.tube("Tail", TAIL, np.stack([np.linspace(.34, .17, 7)] * 2, 1), (1, 0, 0), LION)
    end, d = A(TAIL[-1]), X.unit(TAIL[-1] - TAIL[-2])
    clay.strands("Tail", end - d * .55, .20, .20, np.arange(6) * 60, 1.45, .20, ((DEEP, ROYAL, SKY),), back=d, curl=((.52, .0, .40), (.10, .0, .34), (-.30, .0, .26)), slim=(1, 1, .5))
    W.bolt(clay, "TailGlow", [end - (0, 0, .25), end + (.16, -.02, .18), end + (-.10, -.06, .46), end + (.12, -.08, .76), end + (.05, -.1, 1.10)], (0, 1, 0), .10, .09, GLOW, False)


def legs(clay):
    for tag, (h, k, m, foot) in FRONT.items():
        W.bird_leg(clay, tag, h, k, m, foot, (ROYAL, ROYAL, SKY), SHANK, IRON, s=1.04, long=1.20, w=.19, high=.38, spur=False, shank=.20, fall=.70)
    for tag, (h, k, w, (fx, fy)) in HIND.items():
        clay.leg(tag, h, k, w, (fx, fy), (LION, LION, LION, LION, (LION, BRASS)), s=1.08, tuft=False)
        clay.paw("Shin" + tag, fx, fy, (-.345, -.115, .115, .345), .104, BRASS, IRON, None, wide=.45, hook=1.8)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(clay)
    W.wing(clay, b.wing, (ROYAL, WHITE), (LION,), (HONEY,), (DEEP,), LION, 1.08)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731

    def stone(part, at, out, r, n=8, long=1.0):
        ring, light = X.jewel(at, out, r, LIGHT, "gold", n, (0, 0, 1), long)
        put(part, ring)
        put(part + "Glow" if part + "Glow" in b.pet.parts else part, light)
    K.spark(b, f.at(EYES), f.R @ LOOK, .042)
    # the shield: field, a golden feather on it, a stone; its chain runs to the shoulders
    y = min(clay.hit("Body", (x, 0, z), (0, -1, 0))[1] for x in (-.5, 0, .5) for z in (2.9, 3.3, 3.8)) - .10
    o, out, dn = A((0, y, 4.00)), X.unit((0, -1, -.10)), A((0, .10, -1.0))
    put("Body", X.plate(o, out, dn, .68, 1.34, SHIELD, .10, .30, ridge=False), X.scale(o + dn * .22 + out * .09, out, dn, .98, .40, "gold", .08))
    stone("Body", o + dn * .62 + out * .18, out, .21, 8, 1.15)
    for s in (1, -1):
        way = [A((.60 * s, y - .02, 3.88))] + [clay.hit("Body", (x * s, 0, z), (.35 * s, -1, .1)) + (.08 * s, -.22, 0) for x, z in ((.84, 3.72), (1.04, 3.74), (1.16, 3.92))]
        put("Body", X.chain(way, .36, .25, .052, "gold"), X.stud(way[0], out, .10, "gold", 8), X.stud(way[-1], (s, -.5, .2), .15, "gold", 8))
    # the chamfron: a plate from the crown to the root of the beak, two golden blades beside it
    for s in (1, -1):
        for q, long, wide in (((.16, -.60, .62), 1.10, .20), ((.13, -.72, .52), .84, .17)):
            put("Head", X.scale(f.at((q[0] * s, q[1], q[2])), (.25 * s, -.45, 1), (.62 * s, .80, .42), long, wide, "gold", .07))
    put("Head", X.plate(f.at((0, -.26, .74)), (0, -.62, .78), (0, -.80, -.55), .24, .96, SHIELD, .08, .34, ridge=False))
    stone("Head", f.at((0, -.60, .64)), (0, -.62, .78), .14, 6, 1.5)
    band = [X.tones("gold")[i] if i >= 0 else A(SHIELD[1], float) for i in (0, 2, -1, 2, 0, 0)]
    rims = ((0, -.05), (0, .13), (.24, .10), (.76, .10), (1, .13), (1, -.05))
    for tag, (_, k, m, foot) in FRONT.items():
        k, m = A(k), A(m)
        a, z = k + (m - k) * .45, k + (m - k) * 1.05
        put("Shin" + tag, K.sleeve(a, z, (0, -1, 0), .27, .27, band, rims))
        stone("Shin" + tag, (a + z) / 2 + (0, -.38, 0), (0, -1, 0), .14)
    for tag, (_, k, w, _) in HIND.items():
        k, w = A(k), A(w)
        put("Shin" + tag, K.sleeve(k + (w - k) * .50, k + (w - k) * .86, (1, 0, 0), .27, .235, band, rims))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
