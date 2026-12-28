"""StarlightPhoenix, version B: a phoenix of starlight, the grandest of the birds. It hangs reared up in the air: a crown of seven tall flames, a slender neck in two collars of fire, a breast
that runs from gold to wine, the fullest wings of the family in four bands of fire with blades of light between their feathers, and five long plumes that sweep down and curl.
Finely cut are only its things: the gorget with three stones, the shield under its star, golden straps with ribbons on the shanks, the crown of stars over it.
    python tools/art/turn.py tools/art/beasts_form/B/StarlightPhoenix.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "StarlightPhoenix", "round", 1.0, 1.0, 4.2
RISE, FACE = .12, 5.2
CLOSE = [("LegL", 4.0, 12, 50), ("Body", 5.4, 10, 150), ("Body", 4.8, 4, 14), ("WingL", 7.0, 8, 10), ("Tail", 6.0, 10, 150)]
POSE = {"WingL": (0, -26, 0), "WingR": (0, 26, 0), "LegL": (22, 0, 0), "LegR": (-20, 0, 0), "Neck": (8, 0, 0), "Head": (6, 0, 20), "Tail": (10, 0, 0), "Jaw": (-10, 0, 0)}
SHADE = .75
ROSE = K.fur((255, 126, 190), (252, 62, 160), (190, 24, 120), (124, 10, 86))
PINK, BLUSH, WINE = ROSE(), ROSE(.45), ROSE(-.55)
CORAL = ((255, 160, 108), (255, 118, 82), (216, 66, 76))
GOLD = ((255, 232, 120), (255, 204, 74), (232, 138, 40))
PALE = ((255, 252, 224), (255, 242, 186), (246, 196, 106))
GILT = ((255, 224, 104), (252, 188, 52), (206, 118, 32))
DARK = ((150, 40, 108), (110, 18, 78), (70, 8, 50))
PIT = ((96, 14, 58), (74, 8, 44), (50, 4, 30))
LIGHT = (255, 218, 104)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.12, 6.50)), 1.30, 6, A((0, -.34, -.16)), 26
LOOK, EYES, LID = X.unit((.68, -.73, .07)), A((.45, -.42, .16)), (.36, .25, DARK[1])
STAR = X.unit((0, -1, -.14))


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Stars", "RibbonL", "RibbonR"))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, PINK, rows=[(.58, -.22, .34, .32, .26, .11), (.30, -.36, .49, .47, .36, .15), (-.10, -.36, .53, .50, .39, .15), (-.40, -.30, .47, .42, .31, .13), (-.58, -.20, .39, .30, .23, .09)])
    K.cheeks(f, PINK, "beak")
    # a slender beak of gold, its hook as thin as a claw
    W.bill(f, ((-.42, .10, .28, .26), (-.72, .10, .245, .22), (-1.02, .05, .180, .160), (-1.28, -.05, .115, .105), (-1.42, -.24, .070, .065), (-1.38, -.52, .022, .022)), (GILT, GILT, GILT, GILT, DARK), hole=(A((.232, -.70, .18)), PIT))
    K.jaw(j, GILT, rows=((-.20, -.38, -.17, .27, .26, .07), (-.58, -.34, -.18, .20, .19, .05), (-.96, -.28, -.18, .12, .115, .03), (-1.20, -.23, -.19, .035, .035, .012)))
    j.add((0, -.62, -.160), (.115, .30, .030), (-3, 0, 0), GLOW, part="JawGlow", bev=0)       # its tongue burns
    W.eye(f, sys.modules[__name__], PINK, DARK, PIT, -15, 1.12)
    K.brow(f, GOLD, ((.05, -.70, .38), (.26, -.60, .46), (.56, -.26, .58), (.78, .22, .74)), .15, .10)
    # the crown of flames: seven tall feathers as the carved one has them, three blades of light before them
    W.fan(clay, lambda H: H.fan(f.at((0, .16, .34)), (0, 1.0, .95), 2.35, 7, W.ONE, spread=112, up=(0, -.95, 1.0), cover=W.ONE, bend=.12, point=.42), (PINK, CORAL, GOLD, PALE), (WINE, PINK), part="Head", wide=(.96, .92))
    for x, z, long in ((0, 1.05, 1.30), (.18, .76, 1.06)):
        W.plume(f, A((x, -.02, .47 - x * .4)), (x * 2.0, 1.0, z), long, .13, (GLOW,), up=(x * 3, -.5, 1), bend=.16, thick=.05, part="HeadGlow", shape=(.40, .80, 1, .74, .18))


def body(b, clay):
    # reared up: from the narrow rump into a high breast
    fire = (GOLD, CORAL, PINK, PINK, WINE, WINE)
    W.trunk(clay, ((1.18, 2.86, .60, .48, .28, 168), (.72, 3.02, .84, .68, .32, 156), (.18, 3.34, 1.02, .90, .34, 142), (-.24, 3.74, 1.08, 1.00, .34, 126), (-.52, 4.24, .98, .92, .34, 108), (-.60, 4.76, .76, .72, .30, 94)), fire)
    clay.tube("Body", [(.44, .06, 5.02), (.76, -.10, 4.66), (.80, -.02, 4.18), (.66, .16, 3.74)], [(.18, .12), (.40, .26), (.40, .26), (.18, .12)], (1, 0, .1), PINK, twin=True)
    # the breast: gold at the belly, then coral, then rose
    W.breast(clay, ((2.98, 2, .56), (3.44, 3, .60), (3.92, 4, .56), (4.42, 3, .56)), .98, ((GOLD, PALE), (GOLD, PALE), (CORAL, GOLD), (PINK, CORAL)), y0=-.1)
    for y, z, rx, rz, way, count, step, long in ((.72, 3.10, .88, .74, (0, .84, -.54), 5, 40, 1.05), (.16, 3.62, 1.05, .98, (0, .66, -.75), 6, 38, 1.15), (-.28, 4.30, 1.04, .98, (0, .46, -.89), 5, 40, 1.10)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (WINE, PINK), way)
    # the neck in one piece, two collars of flames that lick upward from its foot
    W.neck(clay, "Neck", ((0, -.60, 4.42), (0, -.52, 4.90), (0, -.42, 5.36), (0, -.50, 5.86), (0, -.78, 6.28), (0, -1.02, 6.52)), ((.72, .70), (.60, .58), (.51, .50), (.47, .46), (.46, .45), (.42, .42)), PINK)
    W.ruff(clay, (0, -.50, 5.46), .60, .60, W.half(7, 51), .95, .38, (PINK, CORAL, GOLD), flare=(.36, .30, .20), part="Neck", slim=(1, .90, .46))
    W.ruff(clay, (0, -.58, 5.98), .52, .52, W.half(6, 60, .5), .88, .36, (WINE, PINK, CORAL), flare=(.36, .30, .20), part="Neck", slim=(1, .90, .46), lean=14)


def tail(b, clay):
    W.fan(clay, lambda H: H.fan((0, 1.15, 2.92), (0, 1, -.42), 2.0, 5, W.ONE, spread=95, up=(0, .4, 1), cover=W.ONE), (PINK, CORAL, GOLD, PALE), (WINE, PINK))
    up = A((0, .94, .34))
    b.ends = []
    for x, long in ((1.75, .74), (.85, .92), (0, 1.0)):     # five plumes that sweep down and curl, each with a star at its end
        q = [(x * .10, 1.15, 2.86), (x * .48, 1.15 + 1.25 * long, 2.40), (x * .92, 1.15 + 2.15 * long, 1.35), (x * 1.20, 1.15 + 2.35 * long, .10), (x * 1.42, 1.15 + 1.75 * long, 2.86 - 3.9 * long)]
        c = F.curve(q, 9)
        W.streamer(clay, "Tail", [c[i] for i in (0, 2, 4, 5, 6, 7, 8, 9)], .30 - .03 * x, [WINE, PINK, PINK, CORAL, CORAL, GOLD, PALE], up, leaf=1.75, twin=x > 0)
        b.ends.append((A(c[7]), X.unit(up - X.unit(c[8] - c[6]) * (up @ X.unit(c[8] - c[6]))), x))


def legs(b, clay):
    for s, tag, dy in ((1, "L", -.18), (-1, "R", .10)):
        L, hip = "Leg" + tag, A((.50 * s, .05, 3.0))
        knee, heel = hip + (.16 * s, -.62 + dy, -.42), hip + (.20 * s, -.42 + dy, -1.28)
        foot = heel + (.02 * s, -.42, -.52)
        W.thigh(clay, L, s, hip, knee, (.60, .46), PINK, ((.42, .50, .74, (PINK, GOLD)),))
        W.shank(clay, L, s, (knee + (0, .08, .06), heel, foot + (0, .12, .20)), .175, GILT)
        W.foot(clay, L, foot, GILT, DARK, (-34, 0, 8 * s), long=1.04, w=.145, high=.29)


def wings(b, clay):
    w = W.wing(clay, lambda H: H.wing((.62, -.10, 4.62), 5.6, W.ONE, W.ONE, fold=.10, lift=40, pitch=62, sweep_=8, size=2, chord=1.12),
               dict(flight=(CORAL, CORAL, GOLD, PALE), over=(CORAL,), lead=(PINK,), under=(CORAL,), front=(PINK,), arm=PINK), arm=.24, n=(14, 10, 8, 10, 7), shape=(.50, .84, 1, .90, .26))
    for i in (1, 3, 5, 7, 9):                               # blades of light that lie between the feathers and shine on both sides
        p, q, up = (A(v) for v in w["long"][i])
        o, z = p + (q - p) * .46, p + (q - p) * (.98 - .015 * i)
        W.quill(clay, "WingLGlow", o, z, up, .125, (GLOW,), .125, shape=(.34, .80, 1, .74, .16), twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    tail(b, clay)
    legs(b, clay)
    wings(b, clay)


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    dark = ((84, 8, 62), (150, 18, 96), (210, 50, 140))
    # the gorget at the foot of the neck with three stones, a thin ring of gold over it
    c = A((0, -.58, 4.80))
    put("Neck", W.band(c, .82, .80, 8, .38, dark, "gold", .09))
    put("Neck", W.hoop((0, -.46, 5.24), (0, .10, 1), .60, .06, .08, n=12))
    for x in (-.36, 0, .36):
        o = c + A((x, -(.80 ** 2 - x * x * .95) ** .5 - .12, -.09))
        put("Neck", *X.jewel(o, (x * .7, -1, .05), .12 if x else .16, (255, 70, 150) if x else (120, 240, 255), "gold", 8))
    # the shield under its star, the star that is its heart
    y = min(clay.hit("Body", (x, -.3, z), (0, -1, 0))[1] - (4.1 - z) * .14 for x in (-.3, 0, .3) for z in (3.7, 4.1, 4.4))
    put("Body", X.plate((0, y - .14, 4.50), STAR, (0, .14, -1), .48, .90, (dark[0], (206, 28, 126), (255, 206, 90)), .09, .30, ridge=False))
    b.solid("BodyGlow", [F.gem((0, y - .20, 4.08), STAR, 4, .50, .16, .15)], LIGHT)
    for o, n, x in b.ends:
        for s in (1, -1) if x else (1,):
            b.solid("TailGlow", [F.gem(o * (s, 1, 1), n, 4, .34, .13, .17)], LIGHT)
    for s, tag, dy in ((1, "L", -.18), (-1, "R", .10)):
        heel = A((.50 * s, .05, 3.0)) + (.20 * s, -.42 + dy, -1.28)
        foot = heel + (.02 * s, -.42, -.52)
        put("Leg" + tag, W.hoop(heel * .62 + foot * .38, heel - foot, .20, .10, .09, n=8))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
