"""SeleneSwan, version B: the swan queen of the moon, half dragon. Her silhouette is the neck: a tall S in two smooth pieces, plates of silver down its front, a blade of blue scales behind.
A small narrow head with a black mask and a beak that can tear, a long low body, four wings, high thin legs in black.
Finely cut are only her things: the crown, the moons round her throat, the moon in its ring, the collar, the clasps on the wings, the shackles.
    python tools/art/turn.py tools/art/beasts_form/B/SeleneSwan.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "SeleneSwan", "slit", 1.0, 1.0, 4.6
RISE, FACE = .10, 5.0
CLOSE = [("LegL", 4.2, 12, 50), ("Body", 6.2, 10, 150), ("Neck", 5.0, 4, 40), ("WingL", 7.0, 8, 10), ("Tail", 6.4, 20, 150)]
POSE = {"WingL": (0, -20, 0), "WingR": (0, 20, 0), "FinL": (0, -16, 0), "FinR": (0, 16, 0), "LegL": (22, 0, 0), "LegR": (-20, 0, 0), "Neck": (14, 0, 0), "Neck2": (-10, 0, 0), "Head": (6, 0, 16), "Jaw": (-8, 0, 0)}
SHADE = .75
SNOW = K.fur((244, 247, 255), (216, 226, 248), (172, 188, 232), (112, 130, 196))
WHITE, MIST, PALE = SNOW(.40), SNOW(), SNOW(-.35)
SILVER = ((226, 236, 255), (178, 194, 240), (112, 130, 204))
BLUE = ((128, 164, 255), (88, 124, 232), (54, 78, 178))
DEEP = ((78, 102, 206), (50, 68, 164), (30, 40, 112))
MASK = ((62, 66, 124), (38, 40, 86), (24, 24, 58))
GOLD = ((255, 224, 122), (255, 194, 74), (220, 140, 44))
TOOTH = ((255, 254, 248), (246, 244, 238), (208, 204, 210))
PIT = ((66, 22, 58), (50, 16, 46), (34, 10, 32))
TONGUE = ((238, 112, 160), (212, 78, 132), (156, 46, 98))
LIGHT, STONE = (255, 228, 128), (150, 190, 255)
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.02, 7.88)), 1.50, 12, A((0, -.32, -.20)), 20
LOOK, EYES, LID = X.unit((.68, -.73, .06)), A((.38, -.44, .12)), (.32, .22, MIST[1])
LINE = F.curve([(0, -1.50, 4.00), (0, -2.02, 4.75), (0, -1.90, 5.60), (0, -1.38, 6.40), (0, -1.30, 7.20), (0, -1.85, 7.75)], 12)
THICK = np.interp(np.arange(13), (0, 4, 9, 12), (.72, .55, .44, .44))
LEGS = {"L": (1, -.22), "R": (-1, .20)}


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Crown", "CrownGlow", "Moons", "MoonsGlow", "Ring", "RingGlow"))


def head(b, clay):
    f, j = b.head, b.jaw
    # a narrow head that runs out of the neck
    K.skull(f, MIST, rows=[(.52, -.24, .30, .30, .24, .10), (.24, -.32, .42, .42, .31, .13), (-.14, -.30, .44, .44, .33, .13), (-.44, -.22, .38, .36, .25, .10), (-.62, -.14, .30, .27, .18, .08)])
    # the beak: long, flat and broad, black at its root with the knob of a swan, a sharp nail at its end
    W.bill(f, ((-.42, .07, .22, .26), (-.72, .06, .185, .225), (-1.02, .02, .135, .195), (-1.34, -.02, .105, .185), (-1.56, -.07, .080, .135), (-1.655, -.19, .035, .060)), (MASK, GOLD, GOLD, GOLD, GOLD), hole=(A((.170, -.92, .10)), PIT))
    clay.tube("Head", [f.at(q) for q in ((0, -.46, .30), (0, -.66, .29), (0, -.86, .20))], [(.10 * HEAD_K, .11 * HEAD_K), (.13 * HEAD_K, .12 * HEAD_K), (.05 * HEAD_K, .07 * HEAD_K)], (1, 0, 0), MASK)
    W.mouth(j, ((-.16, -.36, -.16, .25, .24, .07), (-.60, -.33, -.17, .20, .19, .05), (-1.10, -.27, -.17, .15, .145, .035), (-1.44, -.21, -.175, .05, .05, .015)), GOLD, PIT, TONGUE, (.46, .34))
    for i in range(5):                                      # small teeth on both edges
        f.add((.205 - .020 * i, -.84 - .135 * i, -.105), (.018, .030, .052), (0, 0, 8), TOOTH, twin=True, part="HeadFace", bev=0)
        if i < 4:
            j.add((.170 - .018 * i, -.74 - .14 * i, -.135), (.016, .028, .045), (0, 0, 8), TOOTH, twin=True, part="JawFace", bev=0)
    # the eye in a black mask that joins the root of the beak, a white brow over it
    W.eye(f, sys.modules[__name__], MASK, GOLD, PIT, -14, .98)
    K.brow(f, WHITE, ((.09, -.60, .325), (.24, -.52, .375), (.46, -.24, .415), (.60, .12, .45)), .13, .080)
    for x, z, long, tones in ((.10, .26, 1.05, (MIST, WHITE)), (.30, .10, .95, (MIST, BLUE))):       # long feathers at the nape
        W.plume(f, A((x, .34, z)), (x * .8, 1, -.20), long, .27, tones, up=(x * 1.4, .1, 1))


def neck(clay):
    """a tall S in two smooth pieces that turn in each other, plates that overlap down its front, a blade of scales down its back"""
    size = [(t * 1.10, t) for t in THICK]
    clay.tube("Neck", [LINE[0] + (0, .30, -.50), *LINE[:7]], [(.74, .76), *size[:7]], (1, 0, 0), MIST)
    clay.tube("Neck2", [LINE[6] * .4 + LINE[5] * .6, *LINE[6:], LINE[12] + (0, -.12, .10)], [(THICK[6] * .8, THICK[6] * .8), *size[6:], (.40, .40)], (1, 0, 0), MIST)
    for part, i0, i1 in (("Neck", 1, 7), ("Neck2", 7, 12)):
        for i in range(i1 - 1, i0 - 1, -1):
            p, t, _ = F.along(LINE, i)
            front = np.cross(t, (1.0, 0, 0))
            front = front if front[1] < 0 else -front
            q = THICK[i]
            a = p + front * q * 1.08 + t * .34
            W.quill(clay, part, a, a - t * .92 + front * .10, front, q * .80, (SILVER, BLUE), .085, shape=(.70, .95, 1, .92, .34))
            o = p - front * q * .90
            W.quill(clay, part, o, o - front * (.92, .58, .74)[i % 3] - t * .42, (1.0, 0, 0), .24, (DEEP, BLUE, WHITE), .07)


def body(b, clay):
    # long and low, the breast lifted into the neck
    W.trunk(clay, ((2.02, 3.52, .58, .46, .30, 197), (1.48, 3.37, .86, .66, .34, 196), (.84, 3.21, 1.06, .84, .36, 190), (.14, 3.14, 1.14, .94, .38, 180), (-.54, 3.25, 1.08, .94, .36, 166),
                   (-1.06, 3.54, .90, .84, .32, 148), (-1.42, 3.94, .76, .72, .28, 130)), (PALE, MIST, MIST, MIST, MIST, MIST))
    clay.tube("Body", [(.52, -.92, 3.86), (.80, -.52, 3.70), (.92, .10, 3.58), (.80, .74, 3.52)], [(.18, .14), (.42, .30), (.44, .30), (.20, .14)], (.8, 0, .6), MIST, twin=True)     # the shoulders of four wings
    for y, z, rx, rz, way, count, step, long in ((1.02, 3.24, 1.00, .80, (0, 1, .16), 5, 38, 1.35), (.14, 3.18, 1.14, .96, (0, 1, .02), 5, 40, 1.40)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (MIST, WHITE), way)
    W.breast(clay, ((2.98, 2, .62), (3.42, 3, .56)), .86, ((SILVER, SILVER),), y0=-.6)
    # the tail: a raised fan with blue ends and two streamers
    W.fan(clay, lambda H: H.fan((0, 2.00, 3.56), (0, 1, .55), 2.7, 7, W.ONE, 86, cover=W.ONE), (MIST, WHITE, DEEP), (MIST, WHITE))
    W.streamer(clay, "Tail", F.curve([(.22, 2.1, 3.50), (.62, 3.3, 3.30), (1.10, 4.4, 2.70), (1.75, 5.3, 2.60)], 5), .17, [MIST, WHITE, WHITE, BLUE, DEEP], (0, 0, 1), leaf=1.8)


def legs(b, clay):
    for tag, (s, y) in LEGS.items():
        L, hip, knee, heel, foot = "Leg" + tag, A((.58 * s, .28, 2.72)), A((.74 * s, -.06 + y, 1.98)), A((.76 * s, .44 + y, 1.26)), A((.82 * s, .10 + y, 0))
        W.thigh(clay, L, s, hip, knee, (.66, .50), MIST, ((.30, .56, .74, (MIST, WHITE)),))
        W.shank(clay, L, s, (knee + (0, .06, .06), heel, foot + (0, 0, .22)), .185, MASK, SILVER)
        W.foot(clay, L, foot, MASK, GOLD, long=1.12, w=.150, high=.28)


def wings(b, clay):
    kw = dict(over=(MIST,), lead=(WHITE,), under=(MIST,), front=(WHITE,), arm=MIST)
    b.up = W.wing(clay, lambda H: H.wing((.62, -.30, 3.95), 6.4, W.ONE, W.ONE, fold=.10, lift=52, pitch=52, sweep_=8, size=1, seed=2), dict(flight=(WHITE, WHITE, BLUE, DEEP), **kw), arm=.25, n=(11, 8, 6, 8, 6))
    b.low = W.wing(clay, lambda H: H.wing((.70, .45, 3.40), 4.5, W.ONE, W.ONE, fold=.12, lift=2, pitch=46, sweep_=22, size=0, seed=5), dict(flight=(WHITE, WHITE, BLUE, DEEP), **{k: v for k, v in kw.items() if k != "front"}),
                   arm=.19, n=(8, 6, 5, 6), part="FinL", shoulder=False)


def sculpt(b, clay):
    head(b, clay)
    neck(clay)
    body(b, clay)
    legs(b, clay)
    wings(b, clay)


def gear(b, clay):
    from beasts import _moon
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .036)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    for i, r in ((3, .74), (4, .69)):                       # the collar of gold
        p, t, _ = F.along(LINE, i)
        put("Neck", W.hoop(p, t, r, .075, .09, n=12))
    y = clay.hit("Body", (0, -.6, 3.66), (0, -1, 0))[1]
    b.solid("BodyGlow", [_moon.crescent((0, y - .15, 3.70), (0, -1, -.30), .34, .13, .09, 240, 0, 8)], LIGHT)      # the moon on her breast
    for tag, s in (("L", 1), ("R", -1)):
        for part, w, r in (("Wing", b.up, .22), ("Fin", b.low, .17)):       # a clasp with a moonstone on every wrist
            o = (w["wrist"] - w["up"] * (.30 if part == "Wing" else .24)) * (s, 1, 1)
            set_, gem = X.jewel(o, -w["up"] * (s, 1, 1), r, LIGHT, "gold", 8)
            put(part + tag, set_)
            put(part + tag + "Glow", gem)
        s, y = LEGS[tag]
        heel, foot = A((.76 * s, .44 + y, 1.26)), A((.82 * s, .10 + y, 0))
        put("Leg" + tag, X.shackle(heel * .30 + foot * .70, heel - foot, .24, .30, "gold"))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
