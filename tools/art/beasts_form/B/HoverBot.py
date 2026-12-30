"""HoverBot, version B: a guard that never touches the ground. Broad shells over a dark frame, two cannons for forearms, a wall of blades behind the shoulders, a helmet with a burning visor
and two lenses that never blink at the same time. Shells, helmet and sleeves are smooth closed pieces with one clean seam; frame, blades, muzzles, lenses and the scarf are finely made.
    python tools/art/turn.py tools/art/beasts_form/B/HoverBot.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, X, Frame  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "HoverBot", "round", 1.0, 1.0, 4.6
FACE = 4.2
CLOSE = [("ForeL", 5.0, 10, 30), ("Body", 5.4, 4, 0), ("Body", 6.4, 14, 150), ("Ring", 4.6, 10, 35), ("ArmR", 4.6, 14, -40)]
POSE = {"ArmL": (-20, 0, 0), "ForeL": (-14, 0, 0), "ArmR": (18, 0, 0), "ForeR": (10, 0, 0), "Head": (6, 0, 20), "Ring": (0, 0, 25), "WingL": (0, -14, 0), "WingR": (0, 14, 0)}
SHADE = .75
WHITE = ((244, 248, 255), (218, 224, 246), (146, 152, 202))
SHELL = ((228, 232, 250), (194, 200, 232), (126, 130, 184))
VIOLET = ((186, 134, 255), (124, 70, 226), (64, 30, 144))
SEAM = ((84, 78, 124), (58, 54, 90), (30, 28, 54))
DARK = ((78, 74, 112), (50, 46, 76), (26, 24, 46))
STEEL = ((222, 226, 246), (176, 182, 214), (116, 120, 164))
LIGHT = (60, 255, 140)
P, HEAD_K = A((0, -.86, 6.66)), 1.28
HELMET = [(.64, -.30, .56, .52, .40, .12), (.30, -.34, .76, .64, .44, .15), (-.18, -.10, .84, .68, .42, .15), (-.52, .26, .74, .62, .34, .12), (-.72, .42, .60, .40, .22, .06)]
ARMS = {"L": ((2.62, .30, 4.92), (-6, 0, -4)), "R": ((-2.62, .42, 4.72), (34, 0, 3))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():                        # the cast shells go, what is bolted and turned stays
        if p.kind == "part":
            K.empty(p, True)
    for s in "LR":                                          # the visor closes in two halves, the lenses are built in gear()
        b.pet.parts["Lid" + s].kind = "shutter"
    X.drop(b, "BodyGlow", lambda mid, col: .5 < abs(mid[0]) < 1.4 and mid[1] < -.6 and 4.7 < mid[2] < 5.5)      # the old bars of light, the new shell would swallow them
    b.head = Frame(clay, "Head", P, k=HEAD_K)


def head(b, clay):
    f = b.head
    one = lambda c, h, rot=(0, 0, 0), tone=WHITE, **k: f.add(c, h, rot, tone, twin=False, **k)                  # noqa: E731
    # a dark frame, the helmet over it with one seam and a violet ridge, cheek plates, a violet jaw with a grill
    f.form([(.52, -.44, .40, .44, .46, .10), (-.30, -.48, .44, .46, .48, .10), (-.58, -.42, .36, .36, .44, .08)], DARK)
    f.form(HELMET, WHITE)
    B.line(f, HELMET, .06, SEAM, .016, .012)
    B.tube(f, [(0, -.78, .52), (0, -.52, .80), (0, -.10, .91), (0, .40, .82)], [(.06, .04), (.12, .08), (.12, .08), (.07, .05)], (0, -.2, 1), VIOLET)
    f.form([(-.72, (.34, .54), -.46, -.20, .05), (-.40, (.38, .72), -.60, -.10, .09), (.24, (.38, .77), -.56, .06, .10), (.50, (.34, .60), -.42, .06, .07)], WHITE)
    f.form([(-.30, -.66, -.14, .34, .40, .08), (-.62, -.66, -.14, .34, .38, .08), (-.80, -.56, -.20, .22, .26, .06)], VIOLET)
    for x in (-.195, -.065, .065, .195):
        one((x, -.79, -.38), (.028, .05, .13), (0, 0, 0), STEEL, bev=0)
    # the visor: one band of light from temple to temple, a heavy brow that cuts it off above
    B.tube(f, [(-.70, -.24, .34), (-.40, -.44, .22), (0, -.56, .10), (.40, -.44, .22), (.70, -.24, .34)], [(.06, .05), (.13, .07), (.11, .07), (.13, .07), (.06, .05)], (0, -1, .2), (LIGHT,) * 3, part="HeadGlow")
    B.tube(f, [(.02, -.82, .33), (.30, -.76, .46), (.60, -.54, .62), (.80, -.14, .76)], [(.07, .06), (.12, .09), (.12, .08), (.04, .03)], (.2, -.7, .8), WHITE, twin=True)
    # both eyes lie in a dark frame in that band: drawn before it, they had hung in the air like a pair of glasses
    K.eye_blocks(K.eye_frame(clay, "Head", f.at((.335, -.70, .135)), X.unit((.40, -.92, .02)), DARK), DARK, None, DARK, DARK, fall=-16, slant=-16, s=1.05)


def sculpt(b, clay):
    head(b, clay)
    # breast plates, the pack on its back, one closed shell a side
    clay.tube("Body", [(.62, -.62, 6.16), (.82, -.70, 5.72), (.80, -.74, 5.24), (.60, -.70, 4.60)], [(.46, .22), (.80, .36), (.78, .38), (.48, .22)], (.40, -1, 0), WHITE, twin=True)
    clay.tube("Body", [(.44, .88, 6.28), (.50, 1.02, 5.80), (.52, 1.04, 5.10), (.42, .86, 4.42)], [(.32, .26), (.48, .42), (.48, .42), (.30, .26)], (.1, 1, 0), WHITE, twin=True)
    for tag, (e, rot) in ARMS.items():
        x = 1 if tag == "L" else -1
        clay.tube("Arm" + tag, [(1.50 * x, .0, 6.14), (1.92 * x, -.02, 6.14), (2.76 * x, -.02, 6.06), (3.24 * x, -.02, 5.84)], [(.66, .30), (.94, .50), (.90, .48), (.54, .28)], (0, 0, 1), WHITE)
        # the forearm is a gun: a long shell over the elbow, a sleeve round the barrel
        g = Frame(clay, "Fore" + tag, e, rot, k=1.24)
        B.tube(g, [(0, .54, .0), (0, .12, .02), (0, -.62, .02), (0, -1.08, .0)], [(.36, .36), (.63, .53), (.73, .55), (.46, .44)], (0, 0, 1), WHITE)
        B.tube(g, [(0, -.24, .02), (0, -.29, .02)], [(.70, .57), (.70, .57)], (0, 0, 1), SEAM)
        B.tube(g, [(0, y, 0) for y in (-1.28, -1.40, -1.92, -2.04)], [(r, r) for r in (.52, .63, .60, .49)], (0, 0, 1), SHELL, cut=.586)
    o = A((0, .10, 3.06))
    for i in range(4):                                      # four hanging blades under the ring that spins
        a = np.radians(45 + 90 * i)
        d = A((np.cos(a), np.sin(a), 0))
        clay.tube("Ring", [o + d * r + (0, 0, z) for r, z in ((1.36, .24), (1.42, .0), (1.42, -.34), (1.32, -.90), (1.20, -1.54))], [(.34, .12), (.40, .20), (.34, .18), (.18, .11), (.02, .02)], d, WHITE)


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    for s, tag in ((1, "L"), (-1, "R")):                    # a camera lens in each half of the visor: a ring, six shutter blades, a deep pupil, a point of light
        b.pet.parts["Lid" + tag].kind = "lid"
        n = X.unit((.40 * s, -.92, .02))
        c = f.at((.345 * s, -.70, .175)) + n * .04
        r = X.unit(np.cross((0, 0, 1.0), n))
        u = np.cross(n, r)
        eye = "Eye" + tag
        b.part(eye, "Head", "face", None, tuple(c))
        b.part(eye + "Glow", eye, "glow", None, tuple(c), LIGHT)
        ro = lambda k, z, m=12: X.ring_of(m, c + n * z, r, u, k)                                                 # noqa: E731, B023
        d, m_, l = X.tones(((22, 20, 38), (70, 64, 104), (150, 146, 196)))
        put(eye, X.rings([ro(.17, -.05), ro(.265, -.05), ro(.265, .06), ro(.235, .11), ro(.19, .10), ro(.17, .04)], [d, m_, l, m_, d, d], loop=True), X.rings([ro(.18, -.04), ro(.18, .0)], [(10, 14, 26)]))
        for i in range(6):
            t = np.pi / 3 * i
            v = lambda q, w: c + (r * np.cos(t + w) + u * np.sin(t + w)) * q                                     # noqa: E731, B023
            put(eye, X.rings([[v(.178, -.5) + n * z, v(.178, .42) + n * z, v(.105, .50) + n * z] for z in (.03, .062)], [((44, 40, 72), (60, 56, 92))[i % 2]]))
        put(eye + "Glow", X.rings([ro(.115, -.01, 8), ro(.115, .035, 8), ro(.09, .05, 8)], [LIGHT]))
        put(eye, X.rings([ro(.05, .03, 6), ro(.045, .062, 6)], [(8, 26, 30)]), X.rings([X.ring_of(6, c + r * .06 + u * .07 + n * z, r, u, .026) for z in (.04, .085)], [X.WHITE]))
        put("Head", X.stud(f.at((.77 * s, -.06, -.20)), (s, 0, 0), .20, VIOLET[::-1], 8, .4))
        out = X.unit((.40 * s, -1, 0))                      # three bars of light beside the core, on the breast and not in it
        for i in range(3):
            q = A([clay.hit("Body", (x * s, 0, 5.24 - .17 * i), (0, -1, 0)) for x in np.linspace(.86, 1.26 - .07 * i, 5)])
            q += np.outer((q @ out).max() - q @ out, out)
            put("BodyGlow", X.beam(q[0], q[-1], out, (0, 0, 1), .06, .09, LIGHT))
        for x in (1.86, 2.50, 2.96):                        # rivets on the shoulder and beside the gun
            put("Arm" + tag, X.stud(clay.hit("Arm" + tag, (x * s, 0, 6.0), (0, -1, 0)), (0, -1, 0), .06, "iron"))
    put("HeadGlow", X.rings([X.ring_of(6, f.at((0, y, .66 + .1 * k)), A((1.0, 0, 0)), A((0, .35, .94)), r_) for y, r_, k in ((-.60, .10, 0), (-.76, .07, 0))], [LIGHT]))       # the stone in the ridge of its helmet


if __name__ == "__main__":
    K.main(sys.modules[__name__])
