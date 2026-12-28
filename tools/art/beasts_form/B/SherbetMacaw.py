"""SherbetMacaw, version B: a thunder macaw that stoops on its prey. A slender body on one long line from the head to four streamers, a beak like an axe that is as large as the skull, a
bare cream cheek with lines of small feathers, wings held high in a V with bands of colour like flags, both feet thrown forward.
Finely cut are only its things: the collar with the medal of the storm, the golden plates on its brows.
    python tools/art/turn.py tools/art/beasts_form/B/SherbetMacaw.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "SherbetMacaw", "round", 1.0, 1.0, 3.9
RISE, FACE = .16, 5.4
CLOSE = [("LegL", 4.0, 12, 50), ("Body", 5.4, 10, 150), ("Body", 5.0, 4, 14), ("WingL", 7.0, 8, 10), ("Streamers", 6.4, 20, 130)]
POSE = {"WingL": (0, -24, 0), "WingR": (0, 24, 0), "LegL": (20, 0, 0), "LegR": (-20, 0, 0), "Head": (10, 0, 24), "Tail": (12, 0, 0), "Jaw": (-10, 0, 0)}
SHADE = .75
FIRE = K.fur((255, 128, 84), (240, 66, 56), (186, 30, 52), (124, 14, 46))
RED, FLAME, WINE = FIRE(), FIRE(.45), FIRE(-.45)
SUN = ((255, 232, 110), (252, 204, 60), (222, 146, 40))
AMBER = ((255, 192, 78), (246, 156, 40), (206, 104, 34))
BLUE = ((92, 178, 255), (44, 132, 242), (28, 84, 190))
NAVY = ((58, 88, 190), (30, 54, 144), (18, 32, 96))
BARE = ((255, 248, 228), (250, 236, 210), (218, 186, 170))
HORNY = ((255, 246, 220), (248, 226, 184), (206, 168, 140))
SLATE = ((84, 90, 142), (52, 56, 98), (32, 34, 66))
CLAW = ((255, 246, 214), (250, 224, 160), (214, 168, 98))
PIT = ((40, 22, 48), (30, 16, 40), (22, 12, 32))
TONGUE = ((140, 98, 140), (110, 74, 116), (80, 50, 88))
CYAN = ((150, 232, 255),) * 3
LIGHT = (110, 214, 255)
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.25, 5.62)), 1.62, 10, A((0, -.28, -.20)), 27
LOOK, EYES, LID = X.unit((.68, -.73, .05)), A((.47, -.40, .13)), (.40, .29, WINE[1])


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__])


def head(b, clay):
    f = b.head
    K.skull(f, RED, rows=[(.54, -.24, .36, .36, .28, .12), (.26, -.36, .50, .50, .40, .16), (-.12, -.36, .54, .52, .40, .16), (-.42, -.30, .48, .42, .30, .12), (-.56, -.20, .40, .32, .24, .09)])
    K.cheeks(f, BARE, "beak", wide=1.06, high=1.06, long=1.05)
    for z in (-.08, -.18, -.28):                            # the lines on a macaw's bare cheek
        W.path(f, ((.52, -.24, z), (.592, .02, z), (.580, .14, z + .01)), (1, -.2, 0), .024, .024, (WINE,), slim=(1, .9))
    # the beak: an axe as large as the skull, pale, its end and its keel of slate
    W.bill(f, ((-.38, .12, .36, .32), (-.72, .16, .355, .30), (-1.06, .09, .29, .24), (-1.32, -.10, .205, .175), (-1.45, -.40, .130, .115), (-1.36, -.77, .035, .035)), (HORNY, HORNY, HORNY, SLATE, SLATE), hole=(A((.305, -.62, .30)), PIT))
    clay.tube("Head", [f.at(q) for q in ((0, -.46, .47), (0, -.78, .50), (0, -1.12, .35), (0, -1.36, .08))], [(.06 * HEAD_K, .05 * HEAD_K), (.09 * HEAD_K, .06 * HEAD_K), (.08 * HEAD_K, .06 * HEAD_K), (.05 * HEAD_K, .05 * HEAD_K)], (1, 0, 0), SLATE)
    W.mouth(b.jaw, ((-.14, -.50, -.19, .30, .29, .09), (-.50, -.48, -.20, .26, .25, .08), (-.80, -.40, -.20, .17, .165, .05), (-.96, -.29, -.21, .07, .07, .02)), SLATE, PIT, TONGUE)
    W.eye(f, sys.modules[__name__], BARE, WINE, PIT, -14, 1.24)
    K.brow(f, NAVY, ((.05, -.66, .44), (.26, -.58, .50), (.58, -.26, .62), (.82, .22, .74)), .17, .10)
    for x, long, rise in ((0, 1.86, .75), (.17, 1.66, .56), (.32, 1.36, .30)):      # the crest in three bands of colour
        W.plume(f, A((x, .16 + x * .4, .42 - x * .28)), (x * 1.2, 1, rise), long, .30, (RED, RED, SUN, BLUE), up=(x * 1.6, -.4, 1), bend=.16)


def body(b, clay):
    # one slender line from the tail up to the throat
    W.trunk(clay, ((1.44, 2.46, .56, .46, .30, 158), (.94, 2.72, .82, .66, .32, 152), (.42, 3.04, 1.02, .84, .34, 144), (-.08, 3.46, 1.12, .98, .34, 134), (-.46, 3.94, 1.10, .96, .34, 122),
                   (-.76, 4.46, .94, .82, .32, 114), (-.98, 4.96, .74, .68, .28, 110)), (FLAME, RED, RED, RED, RED, WINE))
    clay.tube("Body", [(0, -.78, 4.62), (0, -1.02, 5.10), (0, -1.12, 5.56)], [(.72, .66), (.66, .60), (.60, .54)], (0, -1, .4), RED)
    clay.tube("Body", [(.50, .16, 4.52), (.84, .02, 4.22), (.88, .06, 3.74), (.72, .24, 3.30)], [(.18, .12), (.42, .28), (.40, .26), (.18, .12)], (1, 0, 0), RED, twin=True)
    # the breast in bands: blue below, then yellow, amber and flame
    W.breast(clay, ((2.52, 2, .54), (2.98, 3, .56), (3.48, 4, .54), (3.96, 3, .54)), .92, ((NAVY, BLUE), (SUN, SUN), (AMBER, SUN), (RED, AMBER)), y0=-.1)
    for y, z, rx, rz, way, count, step, long in ((.98, 2.80, .86, .70, (0, .86, -.50), 5, 40, 1.05), (.34, 3.36, 1.08, .92, (0, .74, -.67), 6, 38, 1.15), (-.20, 4.00, 1.14, 1.02, (0, .58, -.82), 5, 40, 1.15)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (RED, FLAME), way)
    W.fan(clay, lambda H: H.fan((0, 1.55, 2.45), (0, 1, -.42), 1.9, 5, W.ONE, 62, cover=W.ONE), (RED, SUN, BLUE), (RED, FLAME))
    for x, long, lift in ((.24, 1.0, .0), (.52, .80, .25)):  # four streamers that end in a broad leaf
        line = F.curve([(x * .5, 1.70, 2.36), (x, 2.90, 1.70), (x * 1.9, 4.10 * long + .3, .95 + lift), (x * 3.0, 5.30 * long + .5, .95 + lift), (x * 3.6, 6.30 * long + .6, 1.65 + lift)], 6)
        W.streamer(clay, "Streamers", line, .24, [RED, RED, SUN, SUN, BLUE, NAVY], (.45, 0, 1), leaf=1.7)
        W.quill(clay, "Streamers", line[4] + (0, 0, .06), line[5] + (0, 0, .05), (.45, 0, 1), .13, (CYAN,), .05, .03, twin=True)


def legs(b, clay):
    for s, tag, dy, dz in ((1, "L", 0, 0), (-1, "R", .22, -.28)):
        L, hip = "Leg" + tag, A((.52 * s, .15, 2.75))
        knee, foot = hip + (.18 * s, -.80 + dy, -.42 + dz * .5), hip + (.24 * s, -1.15 + dy, -1.45 + dz)
        W.thigh(clay, L, s, hip, knee, (.54, .44), RED, ((.52, .47, .66, (RED, SUN)),))
        W.shank(clay, L, s, (knee + (0, .10, .06), knee * .72 + foot * .28 + (0, .06, 0), foot + (0, .14, .26)), .19, SLATE)
        W.foot(clay, L, foot, SLATE, CLAW, (-34, 0, 0), long=1.12, w=.165, high=.34)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    W.wing(clay, lambda H: H.wing((.72, -.15, 4.15), 6.0, W.ONE, W.ONE, fold=.10, lift=50, pitch=34, sweep_=12, size=1, chord=1.2, lead=W.ONE, seed=3),
           dict(flight=(SUN, SUN, BLUE, NAVY), over=(RED,), lead=(WINE,), under=(RED,), front=(FLAME,), arm=RED), arm=.25, n=(13, 9, 7, 9, 7))


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    for s in (1, -1):                                       # a plate of gold on each brow
        a, z = f.at((.28 * s, -.60, .605)), f.at((.80 * s, .14, .850))
        put("Head", K.leaf(a, f.R @ A((.25 * s, -.45, 1.0)), z - a, float(((z - a) @ (z - a)) ** .5), .17, .07, X.tones("gold"), ((0, .40), (.35, 1.0), (1, .30))))
    c, r = A((0, -.86, 4.62)), (1.00, .90)
    put("Body", W.band(c, *r, 15, .30, ((22, 36, 104), (40, 62, 156), (90, 120, 220)), "gold"))
    o = A((0, clay.hit("Body", (0, -.4, 4.30), (0, -1, 0))[1] - .13, 4.24))
    put("Body", X.link(o + (0, -.02, .36), (0, 0, 1), (1, 0, 0), .24, .20, .045, "gold"), X.rings(*X.turned(o + (0, .04, 0), (0, -1, 0), [(0, .36), (.06, .40), (.12, .36), (.13, .26)], [A(X.METAL["gold"][0]), A(X.METAL["gold"][2]), A(X.METAL["gold"][1])], 8)))
    set_, gem = X.jewel(o + (0, -.11, 0), (0, -1, .05), .17, LIGHT, "gold", 6)
    put("Body", set_)
    put("BodyGlow", gem)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
