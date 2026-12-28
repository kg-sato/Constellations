"""TidepoolPlatypus, version B: a platypus drake, heavy and low, its bill one closed form as broad as an axe with a pale edge and square fangs; a mantle and a ruff of few broad locks of wet
fur; venom spurs that glow on its heels. Finely cut are only its things: the pool on its back with rocks, coral and shells, the pearls with the medal, the cuffs, the gold rings and the
armoured hammer of its tail.
    python tools/art/turn.py tools/art/beasts_form/B/TidepoolPlatypus.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "TidepoolPlatypus", "round", 1.0, 1.1, 2.8, .12
FACE = 6.0
CLOSE = [("ShinFL", 4.4, 14, 50), ("Body", 6.8, 10, 90), ("Tail2", 6.0, 8, 180), ("ShinHL", 4.4, 12, 120), ("Body", 6.8, 30, 40)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (-6, 0, 16), "Jaw": (-12, 0, 0), "Tail": (0, 0, 12), "Tail2": (10, 0, 0)}
SHADE = .75
SKIN = K.fur((136, 214, 242), (58, 148, 208), (28, 88, 156), (18, 46, 104))
TOP, HIDE, LOW, NIGHT = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.88)
CREAM = ((255, 250, 226), (250, 236, 200), (212, 186, 142))
BILL = ((255, 214, 116), (252, 172, 62), (196, 104, 34))
RUST = ((248, 150, 60), (222, 112, 42), (156, 68, 26))
BONE = ((255, 254, 240), (250, 244, 222), (206, 194, 164))
GUM, MAW = ((226, 92, 112), (196, 62, 88), (134, 34, 62)), ((132, 34, 70), (100, 24, 54), (66, 14, 38))
TONGUE = ((255, 150, 160), (240, 106, 124), (180, 60, 84))
PIT = ((52, 30, 40), (36, 20, 30), (24, 14, 22))
LIGHT = (255, 236, 130)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -2.35, 3.05), 1.42, 8, (0, -.35, -.18), 21
EYES, LOOK, EYE_S = A((.54, -.62, .30)), X.unit((.50, -.86, .10)), 1.15
SKULL = [(.60, -.36, .52, .58, .44, .14), (.14, -.38, .66, .74, .50, .19), (-.34, -.32, .61, .72, .46, .17), (-.70, -.20, .46, .58, .36, .12)]
CHEEK = [(-.74, (.10, .56), -.20, .06, .07), (-.28, (.10, .82), -.32, .14, .12), (.14, (.10, .92), -.38, .16, .14), (.54, (.10, .70), -.26, .10, .10)]
UPPER = [(-.40, -.10, .44, .52, .34, .10), (-.86, -.10, .37, .66, .42, .10), (-1.24, -.10, .31, .90, .56, .10), (-1.66, -.10, .245, 1.02, .66, .09), (-2.04, -.10, .185, .86, .56, .08), (-2.28, -.10, .13, .50, .32, .06), (-2.37, -.085, .07, .30, .20, .03)]
JAW = [(-.10, -.54, -.22, .46, .52, .12), (-.66, -.52, -.215, .46, .56, .11), (-1.08, -.47, -.205, .62, .74, .09), (-1.48, -.43, -.20, .72, .86, .08), (-1.82, -.39, -.20, .60, .72, .07), (-2.05, -.34, -.21, .32, .40, .04)]
EDGE = [(0, -2.33), (.24, -2.31), (.50, -2.20), (.74, -2.06), (.93, -1.80), (.98, -1.52), (.90, -1.24), (.76, -.98)]
LEGS = {"FL": ((1.02, -1.25, 2.55), (1.55, -1.15, 1.62), (1.55, -1.85, .82), (1.62, -2.30)), "FR": ((-1.02, -1.25, 2.55), (-1.55, -.70, 1.62), (-1.52, -1.05, .82), (-1.58, -1.40)),
        "HL": ((.98, 1.45, 2.50), (1.50, .95, 1.55), (1.45, 1.90, .88), (1.52, 1.62)), "HR": ((-.98, 1.45, 2.50), (-1.50, 1.10, 1.55), (-1.45, 2.10, .88), (-1.52, 1.84))}
LINE = [(0, -2.0, 2.72), (0, -1.35, 2.68), (0, -.5, 2.86), (0, .4, 3.0), (0, 1.3, 2.84), (0, 2.05, 2.55), (0, 2.5, 2.42)]
SIZE = [(.86, .84, .84), (1.18, .98, 1.10), (1.30, 1.10, 1.22), (1.32, 1.14, 1.24), (1.20, 1.0, 1.06), (.92, .78, .80), (.62, .58, .58)]
TAIL = F.curve([(0, 2.25, 2.55), (0, 3.20, 2.45), (0, 4.10, 3.05), (0, 4.45, 4.15), (0, 4.40, 5.30), (0, 4.05, 6.45), (0, 3.55, 7.15)], 12)[:7]
POOL = A((0, .30, 4.02))


def prepare(b, clay):
    p = b.pet.parts["Tail2"]                                # the armour of its tail stays as it was cut
    p.uvs = [False] * len(p.faces)
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (22, 70, 134), ("PoolGlow", "Tail2", "Tail2Glow"), {"Body": lambda m, c: c[2] - c[0] < 75 and (m[2] > 3.7 or m[1] < -2.0)})


# ------------------------------------------------------------------------------------------------ the animal

def lock(clay, part, p, out, flow, wide, long, tones, thick=.12, lift=.16, twin=True):
    """one broad lock of wet fur, closed: its root in the skin, its end drawn to a point that bends down"""
    o = X.unit(out)
    d = X.unit(A(flow, float) - o * (A(flow, float) @ o))
    p = A(p, float) - o * thick * .8 - d * long * .12
    S.pod(clay, part, [p, p + d * long * .36 + o * lift * .7, p + d * long * .72 + o * lift, p + d * long + o * lift * .55 - (0, 0, .06 * long)],
          [(wide * .80, thick * .8), (wide, thick), (wide * .74, thick * .85), (wide * .12, thick * .3)], o, tones, "trap", twin=twin)


def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, dict(skull=SKULL, cheek=CHEEK, jaw=JAW), HIDE, HIDE, GUM, MAW, RUST, cheek=CREAM, below=BILL)
    f.form(UPPER, S.under(len(UPPER) - 1, BILL, GUM))        # the bill in one piece, its pale edge below it, the shield at its root with a ridge
    f.form([(y, -.165, -.07, w * 1.035, w * 1.035, .03) for y, _, _, w, _, _ in UPPER[1:]], S.under(len(UPPER) - 2, CREAM, GUM))
    f.form([(-.34, .30, .56, .34, .16, .06), (-.80, .28, .46, .27, .13, .05), (-1.30, .20, .37, .20, .10, .04), (-1.90, .12, .25, .13, .07, .03), (-2.10, .10, .17, .05, .03, .01)], RUST)
    for x0, x1, y1 in ((.42, .52, -1.92), (.60, .80, -1.66)):         # ribs that run to its edge
        S.pod(clay, "Head", [f.at(p) for p in ((x0, -1.02, .27), ((x0 + x1) / 2, (y1 - 1.02) / 2, .225), (x1, y1, .11))], [(.05, .05), (.085, .065), (.03, .03)], f.R @ A((.2, 0, 1.0)), ((255, 236, 170), (255, 206, 104), (214, 140, 52)), "trap", twin=True)
    S.nostril(f, (.245, -1.74, .215), (.075, .10), PIT, (0, -.25, 1))
    j.form([(-.36, -.30, -.18, .40, .34, .04), (-.96, -.28, -.12, .46, .38, .06), (-1.46, -.28, -.13, .36, .28, .05), (-1.78, -.27, -.17, .16, .12, .03)], TONGUE, part="JawFace")
    S.eye(b, clay, EYES, LOOK, EYE_S, HIDE, HIDE, NIGHT, PIT, ((.12, -.92, .43), (.30, -.86, .53), (.62, -.56, .66), (.90, -.08, .72)), TOP, wide=.15, thick=.10)
    S.glint(b, clay, EYES, LOOK, EYE_S, SHINE)
    c = F.curve([(x, y, -.15) for x, y in EDGE], 28)
    S.teeth(f, "HeadFace", [(*(c[i] * (.95, 1, 1)), (.36, .24)[k % 2], (.090, .070)[k % 2]) for k, i in enumerate(range(2, 28, 4))], BONE, -1)
    c = F.curve([(x * .80, y * .88 + .02, -.21) for x, y in EDGE], 28)
    S.teeth(j, "JawFace", [(*c[i], .22, .062) for i in range(3, 27, 5)], BONE, 1)
    for i, (x, z, way) in enumerate(((.24, .60, (.25, 1, .55)), (.62, .42, (.62, 1, .25)), (.80, .04, (.85, 1, -.15)), (.70, -.26, (.7, 1, -.55)))):          # the ruff that frames its face
        lock(clay, "Head", f.at((x, .26, z)), f.R @ A((x, -.25, z + .1)), f.R @ A(way), (.34, .38, .38, .32)[i], (1.15, 1.35, 1.35, 1.05)[i], (LOW, HIDE)[i % 2], .13)


def body(clay):
    S.trunk(clay, "Body", LINE, SIZE, (TOP, HIDE, HIDE, LOW, CREAM, CREAM))
    for y, z, q in ((-.86, 3.70, 1.0), (-.30, 3.22, 1.05), (.52, 3.62, 1.05), (1.02, 3.06, .95), (-.98, 2.92, .95), (.10, 2.60, .85)):       # a mantle of six broad locks a side, one over the roots of the next
        p, o = S.lay(clay, "Body", (.9, y, z), (1, 0, .75 if z > 3.4 else .1))
        lock(clay, "Body", p, o, (0, 1, -.42), .36 * q, 1.35 * q, LOW if z > 3.4 or z < 3 else HIDE, .13)
    for s, y in ((1, -.55), (-1, .5)):                      # the pool runs over: a fall of light down the flank
        q = A((1.14 * s, y, 4.12))
        S.pod(clay, "BodyGlow", [q, q + (.24 * s, 0, -.08), q + (.42 * s, 0, -.55), q + (.50 * s, .04, -1.10)], [(.18, .06), (.17, .08), (.12, .07), (.02, .03)], (s, 0, .3), SHINE, "trap")
    for y, z, q in ((1.74, 2.98, .20), (2.02, 2.42, .17), (2.30, 2.84, .13)):                    # stars that shine through its hide
        p, o = S.lay(clay, "Body", (.3, y, z), (1, .1, .1))
        S.pod(clay, "BodyGlow", [p + (0, 0, -q * 1.3), p + (0, 0, 0), p + (0, 0, q * 1.3)], [(.012, .03), (q * .55, .06), (.012, .03)], o, SHINE, "dia", twin=True)


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        x = 1 if tag[1] == "L" else -1
        clay.leg(tag, h, k, w, (fx, fy), (TOP, HIDE, HIDE, LOW, (BILL, BILL)), s=1.38 if tag[0] == "F" else 1.30, tuft=False)
        clay.paw("Shin" + tag, fx, fy, (-.50, -.25, 0, .25, .50), .098, BILL, BONE, RUST, wide=.62, long=1.05, high=1.05, hook=1.9)
        if tag[0] == "H":                                   # the venom spur on its heel
            p = A(w) + (.20 * x, .20, .08)
            c = F.curve([p, p + (.42 * x, .38, .10), p + (.62 * x, .95, .52), p + (.50 * x, 1.25, 1.05)], 12)
            S.pod(clay, "Shin" + tag, [c[i] for i in (0, 3, 6, 9)], [(r, r) for r in (.22, .20, .165, .12)], (0, 0, 1), [RUST, BILL, CREAM])
            S.pod(clay, "Shin" + tag + "Glow", [c[8], c[10], c[12] + (c[12] - c[11]) * .8], [(.14, .14), (.135, .135), (.015, .015)], (x, 0, 0), SHINE, "dia")


def tail(clay):
    r = np.linspace(.64, .44, 7)
    S.spine(clay, "Tail", TAIL, r, r, (TOP, HIDE, LOW), bands=2, step=.06)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    legs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, b.head.at(EYES), b.head.R @ LOOK, .046)
    d, m, l = X.tones("gold")
    for tag, (_, k, w, _) in LEGS.items():                  # cuffs with a pearl in gold round its wrists
        k, w, s = A(k), A(w), 1 if tag[1] == "L" else -1
        a, z = k + (w - k) * .42, k + (w - k) * .82
        put("Shin" + tag, K.sleeve(a, z, (s, 0, 0), .385, .335, [d, l, d, A((30, 58, 132)), d, l, d, d], ((0, -.05), (.04, .13), (.20, .13), (.26, .07), (.74, .07), (.80, .13), (.96, .13), (1, -.05))))
        u = X.unit(z - a)
        n = X.unit(A((0, -1.0, 0)) + u * u[1])
        set_, stone = X.jewel((a + z) / 2 + n * .45, n, .15, (232, 240, 255), "gold", 8, long=1.1)
        put("Shin" + tag, set_, stone)
    for i, r in ((3, .70), (5, .62)):                       # two heavy rings of gold round its tail
        t = X.unit(TAIL[i + 1] - TAIL[i - 1])
        put("Tail", X.rings(*X.turned(TAIL[i], t, [(-.20, r * .7), (-.20, r * 1.04), (-.12, r * 1.12), (-.07, r), (.07, r), (.12, r * 1.12), (.20, r * 1.04), (.20, r * .7)], [d, l, m, d, m, l, m, d], 8), loop=True))
        o = X.unit(np.cross(t, (1, 0, 0)))
        put("Tail", *[X.stud(TAIL[i] + q * r, q, .11, "gold", 6) for q in (o, -o, A((1.0, 0, 0)), A((-1.0, 0, 0)))])


if __name__ == "__main__":
    K.main(sys.modules[__name__])
