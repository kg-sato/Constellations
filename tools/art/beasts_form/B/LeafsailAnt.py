"""LeafsailAnt, version B: the warlord of the leaf-cutters. Three smooth red bodies one behind the other, the hind one swelling from ring to ring with light in the gaps; a broad flat head
with jaws like two spears and four ribbed horns; six high armoured legs. Kept as they are: the mast with its sails, the stern sail, the leaves that sail round it. Finely cut are only its
things: helm, plates, bosses and cuffs, the rack of spears.
    python tools/art/turn.py tools/art/beasts_form/B/LeafsailAnt.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _mech as Me  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LeafsailAnt", "slit", 1.0, 1.0, 3.2, .07
FACE = 6.4
CLOSE = [("JawL", 6.0, 14, 40), ("Tail", 6.4, 14, 130), ("ShinFL", 5.6, 10, 60), ("Body", 6.4, 40, 60), ("Tail", 6.0, 20, 180)]
POSE = {"LegFL": (0, 0, 14), "ShinFL": (-8, 0, 0), "LegFR": (0, 0, 12), "LegML": (0, 0, -10), "LegHL": (0, 0, -12), "ShinHL": (8, 0, 0), "LegHR": (0, 0, -12), "Head": (-10, 0, 10), "JawL": (0, 0, 16), "JawR": (0, 0, -16),
        "Tail": (8, 0, 8)}
SHADE = .75
MASK = K.fur((255, 248, 206), (255, 226, 146), (228, 160, 80), (160, 88, 48))                 # a pale face: red on red nobody found it
SKIN = K.fur((255, 132, 84), (232, 54, 46), (140, 20, 42), (70, 14, 34))
TOP, HIDE, LOW, WINE, INK = SKIN(.40), SKIN(), SKIN(-.42), SKIN(-.80), SKIN(-1.08)
CHITIN = (((108, 26, 48), (80, 18, 38), (48, 12, 26)), ((168, 34, 52), (128, 22, 42), (80, 14, 30)), ((244, 82, 56), (214, 52, 44), (140, 24, 36)), ((255, 214, 150), (250, 176, 104), (190, 110, 60)))
GOLD, BRONZE = ((255, 238, 160), (246, 200, 92), (190, 124, 46)), ((222, 156, 76), (176, 110, 50), (116, 66, 32))
PIT, LIGHT = ((40, 16, 30), (28, 10, 22), (18, 6, 14)), (166, 255, 84)
SHINE = (LIGHT,) * 3
PLATE, FIELD = ((92, 14, 34), (150, 24, 44), (255, 206, 96)), [(0, (70, 12, 34)), (1, (150, 26, 46))]
P, HEAD_K, TILT, EYES, LOOK = A((0, -2.35, 3.62)), 1.72, 16, A((.56, -.78, .16)), X.unit((.50, -.80, .30))
LEGS = {t: (A((h, k, f), float), r) for t, h, k, f, r in (("FL", (.70, -1.40, 3.40), (2.35, -2.45, 4.25), (3.05, -3.75, 0), .36), ("FR", (-.70, -1.40, 3.40), (-2.45, -2.05, 4.35), (-3.35, -2.95, 0), .36),
                                                            ("ML", (.80, -.55, 3.25), (2.75, -.75, 4.55), (4.05, -.55, 0), .36), ("MR", (-.80, -.55, 3.25), (-2.75, -.55, 4.55), (-4.05, -.05, 0), .36),
                                                            ("HL", (.70, .45, 3.15), (2.50, 1.60, 4.70), (3.75, 2.95, 0), .38), ("HR", (-.70, .45, 3.15), (-2.45, 1.95, 4.65), (-3.55, 3.60, 0), .38))}
HOOPS = ((-1.98, 3.56, .54, .52, .20), (-1.48, 3.74, .92, .84, .28), (-.92, 3.77, 1.02, .93, .30), (-.34, 3.69, 1.03, .91, .30), (.26, 3.50, .90, .80, .30), (.80, 3.35, .66, .60, .26), (1.22, 3.27, .44, .44, .20), (1.58, 3.32, .52, .56, .20),
         (1.94, 3.42, .38, .40, .18))                       # chest and waist: y, middle, half width, half height, half length
HIND = F.curve([(0, 1.85, 3.45), (0, 2.45, 3.80), (0, 3.45, 4.15), (0, 4.45, 3.95), (0, 5.25, 3.35)], 10)
WIDE = np.interp(np.linspace(0, 1, 11), [0, .22, .50, .78, 1], [.36, 1.16, 1.42, 1.02, .16])
FEEL = A((2.15, -1.90, 2.10))
JAW = [(.46, -.86, -.20), (.98, -1.30, -.30), (.92, -2.05, -.36), (.52, -2.75, -.34), (.10, -3.10, -.30)]
aft = lambda t: A([np.interp(t, range(11), HIND[:, j]) for j in range(3)])                                       # noqa: E731
broad = lambda t: float(np.interp(t, range(11), WIDE))                                                           # noqa: E731


def chest(a, y, up=0.0):
    q = [h[0] for h in HOOPS]
    z, rx, rz = (float(np.interp(y, q, [h[i] for h in HOOPS])) for i in (1, 2, 3))
    t = math.radians(a)
    return A((math.sin(t) * (rx + up), y, z + math.cos(t) * (rz + up)))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Mast", "SailBack", "Leaves", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .50, .285, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # broad, flat, a wedge that ends in a square upper lip
    skull=[(.34, -.26, .40, .44, .36, .11), (.02, -.32, .50, .66, .52, .15), (-.36, -.34, .47, .66, .48, .15), (-.70, -.33, .32, .46, .34, .11), (-1.00, -.29, .12, .32, .24, .08), (-1.14, -.22, .02, .22, .17, .05)],
    cheek=[(-.72, (.08, .46), -.34, -.10, .07), (-.34, (.10, .78), -.35, .04, .11), (.04, (.10, .78), -.31, .10, .11), (.26, (.10, .58), -.22, .06, .08)])


def head(b, clay):
    f = b.head
    K.skull(f, MASK(), rows=HEAD["skull"])
    K.cheeks(f, MASK(-.2), rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, MASK()), MASK(), LOW, MASK(-.3), PIT, fall=-17, slant=-16, s=1.36)
    K.brow(f, WINE, ((.10, -1.04, .20), (.28, -.92, .36), (.60, -.66, .50), (.96, -.22, .54)), .125, .085)
    f.add((0, -1.02, -.24), (.26, .14, .07), (6, 0, 0), WINE, bev=.05)                                             # the upper lip between the jaws
    for path, w in (([(.44, .06, .34), (.92, .22, .84), (1.26, .02, 1.34), (1.16, -.40, 1.78)], .19), ([(.60, -.02, .16), (1.16, .10, .32), (1.44, -.10, .64)], .13)):                       # four ribbed horns
        side = np.cross(A(path[1]) - A(path[0]), A(path[-1]) - A(path[1]))
        M.prong(clay, "Head", [f.at(q) for q in path], f.R @ side, w * f.k * .92, w * f.k, CHITIN, 6, (1.05, 1, .90, .76, .56, .34, .06), rings=((.18, CHITIN[1]), (.36, CHITIN[1]), (.54, CHITIN[2])), twin=True)
    for y, z, q in ((-.40, .50, 1.0), (-.10, .52, .85), (.18, .44, .65)):                                          # a crest
        M.thorn(clay, "Head", [f.at((0, y, z - .06)), f.at((0, y + .10 * q, z + .26 * q)), f.at((0, y + .34 * q, z + .50 * q))], (1, 0, 0), .17 * q + .03, (CHITIN[1], CHITIN[2], CHITIN[3]), slim=(1, .8))
    M.prong(clay, "JawL", [f.at(q) for q in JAW], f.R @ A((0, 0, 1.0)), .25, .42, CHITIN, 8, (.80, 1.0, .98, .86, .70, .50, .28, .04), ridge=CHITIN[1], teeth=((.44, .62), (.58, .78), (.72, .52)), twin=True)
    c = F.curve([f.at(q) for q in JAW], 8)
    clay.tube("JawLGlow", [p + f.R @ A((0, 0, h)) for p, h in zip(c[3:8], (.26, .25, .22, .18, .12))], [(q, .05) for q in (.02, .07, .07, .05, .02)], f.R @ A((0, 0, 1.0)), SHINE, twin=True)
    root, el, tip = f.at((.30, -.66, .44)), f.at((.98, -.80, 1.70)), f.at(FEEL)                                # they grow over the brows: before, they lay across the eyes
    clay.tube("FeelerL", [root, root * .5 + el * .5 + f.R @ A((-.06, 0, .10)), el], [(.15, .15), (.11, .11), (.12, .12)], (0, 1, 0), WINE, twin=True)
    clay.tube("FeelerL", [el - (el - root) * .06, el * .5 + tip * .5 + (0, 0, .16), tip], [(.12, .12), (.09, .09), (.07, .07)], (0, 0, 1), WINE, twin=True)


def body(clay):
    for y, z, rx, rz, long in HOOPS:
        clay.ring("Body", (0, y, z), rx, rz, long, (HIDE, HIDE, HIDE, LOW, LOW, WINE))
    for y in (-.92, .10):                                   # light in two seams of the chest
        clay.tube("BodyGlow", [chest(a, y, -.01) for a in (-112, -80, -48, -16, 16, 48, 80, 112)], [(.06, .07)] * 8, (0, 1, 0), SHINE, n=4)
    for i, y in enumerate((-1.62, -1.18, -.62, -.06, .44)):  # two rows of blades down the back
        p, q = chest(38, y, -.06), (.80, 1.05, 1.0, .85, .62)[i]
        M.thorn(clay, "Body", [p, p + A((.16, .10, .34)) * q, p + A((.26, .38, .72)) * q], (1, 0, -.4), .19 * q + .04, (CHITIN[1], CHITIN[2], CHITIN[3]), slim=(1, .8), twin=True)
    M.prong(clay, "Body", [(0, 1.50, 3.70), (0, 1.74, 4.18), (0, 2.18, 4.48)], (1, 0, 0), .20, .22, CHITIN, 5, (1, .9, .7, .45, .08))
    # the hind body: one piece in four rings, light between them
    line, size, tone = [], [], []
    for t0, t1 in ((.2, 2.8), (2.8, 5.1), (5.1, 7.4), (7.4, 9.7)):
        for t, q, c in ((.0, .88, HIDE), (.14, 1.0, HIDE), (.55, 1.05, LOW), (.90, 1.06, WINE)):
            line.append(aft(t0 + (t1 - t0) * t))
            size.append((broad(t0 + (t1 - t0) * t) * q, broad(t0 + (t1 - t0) * t) * q * .94))
            tone.append(c)
    M.bent(clay, "Tail", [*line, HIND[-1]], [*size, (.14, .14)], (1.0, 0, 0), tone)
    for t in (2.8, 5.1, 7.4):
        d = X.unit(aft(t + .1) - aft(t - .1))
        M.bent(clay, "TailGlow", [aft(t) - d * .10, aft(t) + d * .06], [(broad(t) * .97, broad(t) * .91)] * 2, (1.0, 0, 0), SHINE)
    for i, t in enumerate((1.9, 4.2, 6.5, 8.6)):            # two thorns on every ring, a sting at the end
        o, r, d = aft(t), broad(t), X.unit(aft(t + .2) - aft(t - .2))
        p, q = o + (r * .62, 0, r * .66), 1.0 - .14 * i
        M.thorn(clay, "Tail", [p, p + A((.20, 0, .20)) * q + d * .22 * q, p + A((.34, 0, .30)) * q + d * .72 * q], (1, 0, -1), .24 * q, (CHITIN[1], CHITIN[2], CHITIN[3]), slim=(1, .8), twin=True)
    M.prong(clay, "Tail", [HIND[-1] - (0, .3, -.12), HIND[-1] + (0, .50, -.30), HIND[-1] + (0, .95, -.95)], (1, 0, 0), .20, .22, CHITIN, 5, (1, 1, .8, .5, .08))


def legs(clay):
    for tag, ((h, k, f), r) in LEGS.items():
        away = X.unit((k - h) * (1, 1, 0))
        t = (HIDE, LOW, WINE, WINE) if tag[0] == "M" else (TOP, HIDE, LOW, WINE)
        clay.tube("Body", [h * (.25, 1, 1), h * (.7, 1, 1), h + away * .16], [(.34, .34), (.44, .42), (.40, .38)], (0, 0, 1), LOW)
        M.thigh(clay, "Leg" + tag, h, k, r * 1.08, t, ridge=False)
        M.shin(clay, "Shin" + tag, h, k, f - away * .20, r, t, (BRONZE, GOLD), spikes=((.60, 1.1), (.78, .9)), reach=.84, claws=((-34, 1), (34, 1), (180, .5)))


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    legs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f, gold = b.head, Me.metal((255, 238, 146), (206, 126, 34))
    K.spark(b, f.at(EYES), f.R @ LOOK, .050)
    helm, gem = G.split(G.place(G.brow(.80 * f.k, G.GOLD, FIELD, light=LIGHT, bend=.45), f.at((0, -.66, .60)), f.R @ A((0, -.62, .80)), f.R @ A((0, .80, .62))), LIGHT)
    put("Head", helm)
    put("HeadGlow", gem)
    ring, slope = (X.tones("gold")[2], X.tones("gold")[1], X.tones("gold")[2], X.tones("gold")[0]), ((0, -.05), (.2, .10), (.8, .10), (1, -.05))
    c = F.curve([f.at(q) for q in JAW], 20)
    for i, q in ((4, .96), (7, .98)):                       # two cuffs round each jaw
        d = X.unit(c[i + 1] - c[i - 1])
        M.both(b, "JawL", K.sleeve(c[i] - d * .11, c[i] + d * .11, f.R @ A((0, 0, 1.0)), .43 * q, .26 * q, ring, slope))
    tip = f.at(FEEL)
    M.both(b, "FeelerLGlow", F.bare([F.gem(tip, (0, -1, 0), 2, .26, .16, .15)]).paint(lambda c, n: np.tile(A(LIGHT, float), (len(c), 1))))
    # plates of bronze and gold over chest and hind body
    for y, q, lean in ((-1.42, 1.0, -.20), (-.35, .92, .10), (.55, .74, .34)):
        put("Body", G.place(G.plaque(A([(-.86, .42), (0, .58), (.86, .42), (.74, -.36), (0, -.62), (-.74, -.36)]) * q, G.GOLD, FIELD, .10, .10, .14, bend=.55), chest(0, y, .05), X.unit((0, lean, 1)), (0, -1, 0)))
    for t in (1.0, 3.7, 6.0, 8.2):
        o, r, d = aft(t), broad(t), X.unit(aft(t + .2) - aft(t - .2))
        up = np.cross((1.0, 0, 0), d)
        put("Tail", G.place(G.plaque(A([(-.62, .46), (0, .62), (.62, .46), (.50, -.34), (0, -.60), (-.50, -.34)]) * r * .84, G.GOLD, FIELD, .09, .09, .12, bend=.5), o + up * (r * .97 + .04), up, -d))
    for t in (2.0, 4.3, 6.6):                               # two rows of eyes of light on the hind body
        n = X.unit((1, 0, .25))
        s = F.bare([Me.plate(aft(t) + n * broad(t) * 1.03, n, (0, .3, 1), A([(0, .30), (.17, 0), (0, -.30), (-.17, 0)]) * (.7 + .3 * broad(t)), .12, .6, .3)])
        M.both(b, "TailGlow", s.paint(lambda c, k: np.tile(A(LIGHT, float), (len(c), 1))))
    # the rack of captured spears
    for x in (1, -1):
        for y, z, lean in ((2.75, 4.55, .62), (3.75, 4.70, .85)):
            a, d = A((x * .95, y, z)), X.unit((x * .42, lean, 1))
            b.solid("Tail", [F.loft([a - d * .5, a + d * 2.0], [.075, .065], 5, (1, 0, 0))], (150, 96, 60))
            b.solid("Tail", [F.loft([a + d * 1.95, a + d * 2.2, a + d * 2.95], [(.08, .06), (.21, .07), 0], 4, (1, 0, 0), 0)], gold)
            put("Tail", G.place(G.tassel(.55, (226, 52, 48)), a + d * 1.85 + (0, 0, -.02), (0, -1, 0)))
    # legs: a lacquered plate in a golden rim on thigh and shin, a boss on the knee
    for tag, ((h, k, e), r) in LEGS.items():
        away = X.unit((k - h) * (1, 1, 0))
        d, u, _ = M.axes(h, k, (0, 0, 1))
        long = np.linalg.norm(k - h)
        put("Leg" + tag, X.plate(h + d * long * .26 + u * r * 1.16, u, d, r * .80, long * .54, PLATE, .09, .18, rivets=False))
        d, o, _ = M.axes(k, e - away * .20, away)
        put("Shin" + tag, X.plate(k + d * .40 + o * r * .84, o, d, r * .66, 1.75, PLATE, .09, .22, rivets=False))
        side = A((0, -1.0, 0)) if tag[0] == "F" else A((math.copysign(1, h[0]), 0, 0))
        q = X.unit(X.unit(k - h) - d)
        n = X.unit(side - q * (side @ q) + q * .4)
        put("Shin" + tag, X.stud(k + n * r * 1.10, n, .20, "gold", 6))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
