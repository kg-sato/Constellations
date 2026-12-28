"""TempestRhino, version B "all blocks": a storm rhino about to charge. A long low head that sweeps up to three horns with the charge between their pieces, a trunk of five girdles that
overlap like armour in one closed piece, light in the seams, a thunderhead of cloud blocks on its shoulders, four pillars. Finely cut are only its things: silver plates with a thorn or a
charged stone, straps, the ring in its nose.
    python tools/art/turn.py tools/art/beasts_form/B/TempestRhino.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "TempestRhino", "slit", 1.0, 1.0, 3.0, .12
FACE = 5.6
CLOSE = [("ShinFL", 4.2, 12, 50), ("Body", 6.4, 8, 90), ("Body", 6.4, 16, 150), ("Head", 4.6, 6, 90)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (10, 0, 16), "Jaw": (-10, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
SKIN = K.fur((158, 182, 236), (84, 104, 172), (46, 56, 112), (26, 32, 70))
TOP, HIDE, LOW, NIGHT = SKIN(.34), SKIN(), SKIN(-.40), SKIN(-.80)
HORN = [H.three(c) for c in ((62, 68, 112), (92, 102, 150), (140, 154, 198), (190, 204, 234), (240, 247, 255))]
BONE, NAIL = ((250, 253, 255), (232, 240, 255), (180, 192, 226)), H.three((176, 188, 222))
PIT, GUM = ((20, 24, 52), (16, 19, 42), (12, 14, 32)), ((112, 70, 140), (84, 48, 112), (56, 30, 78))
CLOUD = ((255, 255, 255), (232, 239, 254), (150, 166, 214))
LIGHT, STEEL = (80, 234, 255), ((58, 72, 132), (96, 116, 186), (232, 242, 255))
SHINE = (LIGHT,) * 3
P, HEAD_K, HINGE = A((0, -2.85, 3.0)), 1.86, (0, -.34, -.26)
SIGHT, EYES = X.unit((.66, -.74, .12)), A((.475, -.62, .15))
LEGS = {"FL": ((1.08, -1.55, 2.75), (1.26, -1.60, 1.55), (1.28, -2.02), .60), "FR": ((-1.08, -1.45, 2.75), (-1.26, -1.16, 1.55), (-1.28, -1.22), .60),
        "HL": ((1.0, 1.55, 2.7), (1.20, 1.25, 1.55), (1.20, 1.70), .58), "HR": ((-1.0, 1.65, 2.7), (-1.20, 1.55, 1.55), (-1.20, 2.16), .58)}
SKULL = [(.48, -.34, .42, .44, .34, .12), (.20, -.42, .54, .55, .40, .15), (-.26, -.42, .53, .54, .36, .14), (-.62, -.34, .38, .44, .27, .11), (-.98, -.25, .34, .36, .23, .09), (-1.28, -.22, .40, .36, .22, .09),
         (-1.48, -.17, .28, .32, .20, .08)]
LINE = ((-2.15, 3.02, .95, .92), (-1.5, 3.15, 1.36, 1.20), (-.5, 3.05, 1.46, 1.24), (.6, 2.90, 1.40, 1.14), (1.6, 2.92, 1.36, 1.08), (2.35, 2.83, .90, .80))      # the trunk: y, height, half width, half height
GIRDLES = ((-2.45, -1.72), (-1.66, -.56), (-.50, .56), (.62, 1.52), (1.58, 2.36))


def prepare(b, clay):
    H.clear(b, whole=("CloudGlow", "TailGlow"))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 13, HINGE, 16)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .38, .22, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, HIDE)
    K.skull(f, HIDE, rows=SKULL)
    K.cheeks(f, HIDE, "heavy", wide=.88, long=.96)
    K.lips(f, TOP, "heavy", wide=.80, long=1.06)
    K.jaw(j, HIDE, "heavy", wide=.80, long=1.0)
    one((0, -.90, -.245), (.32, .56, .02), (0, 0, 0), GUM, bev=0)
    j.add((0, -.84, -.305), (.30, .50, .02), tone=GUM, bev=0)
    two((.165, -1.470, .12), (.055, .035, .062), (0, 0, 0), PIT, bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, TOP, NIGHT, PIT, fall=-17, slant=-16, s=1.12)
    K.brow(f, TOP, ((.10, -.96, .33), (.24, -.82, .38), (.50, -.52, .50), (.72, -.10, .56)), .125, .09)
    clay.lock("HeadGlow", [f.at(p) for p in ((.705, -.24, .06), (.745, -.08, .13), (.745, .06, .0), (.735, .24, .06))], f.R @ A((1, 0, 0)), .055, .05, (SHINE,), slim=(1, .9, .5), twin=True)       # the charge that runs from its eye

    H.charged(f, [(0, -1.12, .26), (0, -1.46, .90), (0, -1.58, 1.52), (0, -1.40, 2.10)], .27, 6, (1, 2, 3), HORN[:1] + HORN, LIGHT)
    H.charged(f, [(0, -.66, .28), (0, -.86, .72), (0, -.88, 1.12), (0, -.76, 1.46)], .20, 4, (1, 2), HORN[1:], LIGHT)
    H.charged(f, [(0, -.12, .42), (0, -.20, .88), (0, -.12, 1.22), (0, .06, 1.46)], .17, 4, (1,), HORN[1:], LIGHT)
    H.horn(j, ((.26, -1.16, -.44), (.36, -1.36, -.34), (.43, -1.48, -.12), (.44, -1.46, .16)), (1, 0, 0), .105, (BONE,), "JawFace", slim=(1, .92, .66, .08))
    H.teeth(f, "HeadFace", (.36, -1.12, -.25), (.42, -.66, -.30), 3, .13, .055, BONE)
    H.teeth(j, "JawFace", (.30, -1.00, -.33), (.36, -.66, -.33), 3, .12, .05, BONE, up=1)
    clay.tube("EarL", [f.at(p) for p in ((.40, .12, .38), (.58, .12, .62), (.74, .16, .92))], [(.13 * HEAD_K, .05 * HEAD_K), (.14 * HEAD_K, .05 * HEAD_K), (.02 * HEAD_K, .02 * HEAD_K)], f.R @ A((.4, -1, .1)), TOP, twin=True)


def body(b, clay):
    at = lambda y: [float(np.interp(y, [q[0] for q in LINE], [q[i] for q in LINE])) for i in (1, 2, 3)]        # noqa: E731
    clay.ring("Body", (0, -2.66, 3.02), .86, .84, .22, (TOP, TOP, HIDE, HIDE, LOW, LOW))
    for i, (y0, y1) in enumerate(GIRDLES):                  # every girdle swells to its hind edge and lies over the next
        tone = (TOP, TOP, HIDE, HIDE, LOW, LOW)
        for y, k in ((y0, .95), (y1 - .05, 1.06)):
            z, w, h = at(y)
            clay.ring("Body", (0, y, z), w * k, h * k, .16, tone)
    clay.tube("Body", [(0, -2.0, 3.95), (0, -1.1, 4.32), (0, -.10, 4.18), (0, .50, 3.95)], [(.60, .20), (1.00, .32), (.92, .28), (.50, .14)], (0, 0, 1), TOP)       # the hump under the cloud
    for y in (-1.69, -.53, .59, 1.55):                      # the light in the seams, down both flanks
        z, w, h = at(y)
        p = [A((w * .99 * math.sin(a), y, z + h * .99 * math.cos(a))) for a in np.radians((38, 62, 86, 110, 132))]
        clay.tube("BodyGlow", p, [(.045, .05), (.075, .06), (.085, .06), (.070, .06), (.030, .05)], (1, 0, 0), SHINE, twin=True, n=4)
    # ---- the thunderhead: the block clouds of the game
    for (x, y, z), (a, d, h) in (((0, -1.35, 4.95), (.86, .80, .56)), ((.95, -1.15, 4.42), (.70, .82, .50)), ((0, -.25, 4.92), (.98, .74, .52)), ((1.02, .05, 4.28), (.66, .66, .46)), ((0, .85, 4.55), (.86, .70, .42)),
                                 ((.86, 1.05, 4.10), (.56, .56, .36)), ((0, 1.75, 4.22), (.62, .52, .32)), ((.42, -.85, 5.32), (.52, .56, .36)), ((1.42, -.95, 4.05), (.46, .56, .38))):
        clay.add("Cloud", (x, y, z), (a, d, h), (0, 0, 4 * math.sin(y * 5)), CLOUD, twin=x > 0, bev=.16)
    line = F.curve([(0, 2.1, 3.3), (0, 2.75, 3.35), (0, 3.15, 2.95), (0, 3.35, 2.45)], 4)
    H.line(clay, [("Tail", 0, 4)], line, (.26, .24, .21, .18, .14), [HIDE, HIDE, LOW, LOW], up=(0, .4, 1))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    for tag, (h, k, f, r) in LEGS.items():
        H.pillar(clay, tag, h, k, f, r, (TOP, HIDE, LOW, NIGHT), NAIL, angles=(-44, 0, 44), nails=1.35, deep=1.06)


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 2
    K.spark(b, f.at(EYES), f.R @ SIGHT, .042)
    # ---- the ring through its nose
    o = f.at((0, -1.53, -.10))
    set_, stone = X.jewel(o + (0, -.12, -.34), (0, -1, 0), .12, LIGHT, "silver", 6, long=1.3)
    put("Head", X.link(o - (0, 0, .06), (0, 0, 1), (0, -1, .15), .50, .46, .065, "silver"), set_)
    put("HeadGlow", stone)
    for tag, (h, k, (x, y), r) in LEGS.items():             # plates over shoulders and haunches, a thorn or a stone on them, a strap round every leg
        s, h, k = 1 if tag[1] == "L" else -1, A(h), A(k)
        X.LEAN[0] = 3
        out = X.unit((s, -.06, .12))
        q = max((clay.hit("Leg" + tag, (0, h[1] + e, h[2] - d), (s, 0, 0)) for d in (-.4, .1, .6) for e in (-.3, .3)), key=lambda p: p[0] * s)
        put("Leg" + tag, X.lames((q[0] + .05 * s, h[1], h[2] + .62), out, (0, 0, -1), .62, .70, 3, STEEL, .10))
        p = A((q[0] + .17 * s, h[1], h[2] + .28))
        if tag[0] == "F":
            put("Leg" + tag, X.stud(p, out, .26, "silver", 8, .4), X.claw([p, p + out * .55, p + out * .95 + (0, 0, .28)], .19, (206, 218, 244)))
        else:
            set_, stone = X.jewel(p + out * .04, out, .22, LIGHT, "silver", 8)
            put("Leg" + tag, set_)
            put("GlowLeg" + tag, stone)
        t = (1.16 - .15) / (k[2] - .15)
        c = A((x * (1 - t) + k[0] * t, y * (1 - t) + k[1] * t, 1.16))
        X.LEAN[0] = 2
        put("Shin" + tag, X.cuff((c[0] - r * .86, c[1] - r * .92, .97), (c[0] + r * .86, c[1] + r * .92, 1.36), "night", "silver", .08, .06))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
