"""OracleDolphin, version B "all blocks": the seer of the sea from few closed pieces. Since 29 December a dolphin that leaps round its orb: the high round forehead, the short beak with its
smile, one fin on its back, two flippers, the fluke; before that it was a serpent with horns and sails, and everybody took it for a dragon. What it was before: A serpent's body in one ring round an orb of light, rose on the back and cream towards the orb, a
veil on golden bones all along it; the beak and the high forehead of a dolphin under horns like a lyre. Things: the third eye in its golden setting, clasps of enamel and gold
with stones, windows of light on the flanks, the orb in its two rings.
The head does not stand in the middle: W.Aside builds it round (0, 0, 0) and sets it on the neck.
    python tools/art/turn.py tools/art/beasts_form/B/OracleDolphin.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

from mathutils import Vector  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "OracleDolphin", "slit", 1.0, 1.0, 3.6, .04
FACE = 4.6
MOVED = 1.35                                                # it leaps to the front, its carved twin lay in a ring: own joints, own box, so much larger
CLOSE = [("Body", 7.4, 6, 90), ("FinL", 6.0, 10, 30), ("Tail", 6.4, 6, -20), ("Jaw", 4.0, 0, 20), ("Body", 11.0, 24, 150)]
POSE = {"Head": (8, 0, 12), "Jaw": (-14, 0, 0), "Neck": (4, 0, 8), "FinL": (0, 20, 0), "FinR": (0, 20, 0), "Tail": (0, 0, 12)}
SHADE = .75
SKIN = K.fur((255, 212, 228), (250, 150, 190), (214, 78, 146), (136, 30, 100))
PINK, ROSE, DEEP, WINE = SKIN(.60), SKIN(.05), SKIN(-.50), SKIN(-.95)
MILK = K.fur((255, 252, 244), (250, 238, 228), (232, 190, 196), (180, 116, 146))
CREAM, SHADY = MILK(.10), MILK(-.30)
GOLD = ((255, 240, 160), (252, 194, 68), (190, 108, 36))
GOLD2 = ((246, 190, 80), (214, 138, 44), (150, 78, 30))
SPINE = [GOLD2, GOLD, GOLD]
VEIL = [((104, 60, 190), (80, 40, 160), (50, 22, 112)), ((206, 74, 190), (180, 48, 164), (126, 26, 122)), ((255, 140, 190), (248, 104, 168), (196, 60, 130)), ((255, 226, 150), (255, 206, 110), (222, 146, 66))]      # from the night on its back over rose to gold
KEY = ((60, 220, 60),) * 3
IVORY = ((255, 255, 250), (255, 250, 238), (222, 200, 200))
MAW = ((182, 48, 104), (150, 34, 84), (104, 18, 60))
PIT = ((84, 22, 70), (60, 12, 52), (38, 6, 34))
GLOW = (255, 224, 110)
SHINE = (GLOW,) * 3
OLD = K.BM.load(os.path.join(K.ART, "beasts_mix", PID + ".py"), "mix_" + PID)                                   # the line of the ring, its clasps and the third eye are described there
OLD.WIDE = OLD.WIDE * np.interp(np.arange(34), (0, 5, 12, 20, 27, 33), (1.5, 1.35, 1.35, 1.42, 1.50, 1.42))     # a dolphin is a full spindle, no ribbon
# it leaps over its orb: tail, trunk and neck in one bow that looks to the front (the serpent's ring lay in the picture plane, curled up like a shrimp)
OLD.PATH = [A((0, y, z)) for y, z in ((4.35, 1.75), (4.05, 2.60), (3.60, 3.45), (3.05, 4.20), (2.40, 4.85), (1.65, 5.35), (.85, 5.66), (.05, 5.74), (-.70, 5.60), (-1.38, 5.30), (-1.95, 4.95), (-2.42, 4.62))]
OLD.LINE, OLD.FRONT = F.curve(OLD.PATH, 33), A((1.0, 0, 0))
OLD.WAY = np.gradient(OLD.LINE, axis=0)
OLD.WAY /= np.linalg.norm(OLD.WAY, axis=1, keepdims=True)
LINE, WIDE, FRONT, C = OLD.LINE, OLD.WIDE, OLD.FRONT, OLD.C
HEAD_K, HINGE, GAPE = 1.50, A((0, -.30, -.18)), 7
TURN, P = K.turn((10, 0, 0)), LINE[-1] + (0, -.18, .10)
LOOK, EYES = X.unit((.60, -.79, .06)), A((.46, -.62, .17))
BACK = np.array([OLD.frame(i)[2] for i in range(34)])       # where its back looks at every place of the line
SKULL = [(.62, -.44, .52, .54, .36, .20), (.20, -.48, .72, .68, .44, .26), (-.24, -.42, .82, .68, .42, .28), (-.62, -.32, .76, .58, .36, .24), (-.86, -.22, .52, .42, .26, .16), (-.98, -.18, .22, .31, .20, .09),
         (-1.30, -.15, .13, .25, .16, .07), (-1.56, -.12, .08, .17, .11, .05)]


def clasp(i, h, body, trim):
    """the band of the mix, but round like the body it lies on: a square one stood off it like a frame"""
    p, x, y, t, r = OLD.frame(i)
    (d, m, l), (dt, mt, lt) = X.tones(body), X.tones(trim)
    ro = lambda z, g: A([p + t * z + (x * math.sin(a) * (r * .97 + g) + y * math.cos(a) * (r * 1.08 + g)) for a in (np.arange(10) - .5) * math.pi / 5])                    # noqa: E731
    return X.rings([ro(-h, -.08), ro(-h, .06), ro(-h * .84, .12), ro(-h * .64, .12), ro(-h * .56, .05), ro(h * .56, .05), ro(h * .64, .12), ro(h * .84, .12), ro(h, .06), ro(h, -.08)], [dt, mt, lt, mt, m, mt, lt, mt, dt, dt], loop=True)


def prepare(b, clay):
    parts, at = b.pet.parts, lambda q: Vector(tuple(float(v) for v in q))                                    # noqa: E731
    head = lambda p: P + TURN @ (A(p) * HEAD_K)                                                                 # noqa: E731
    for n, q in dict(Tail=OLD.PATH[4], Neck=OLD.PATH[9], Head=head((0, .15, 0)), Jaw=head(HINGE), FinL=LINE[27] + (.70, 0, -.5), FinR=LINE[27] + (-.70, 0, -.5)).items():
        parts[n].pivot = at(q)                              # the joints and the places of its effects go with the new line
    for n, q in dict(TailTip=LINE[0], FinL=LINE[27] + (2.0, .8, -1.5), FinR=LINE[27] + (-2.0, .8, -1.5), ThirdEye=head((0, -.95, .75)), Mouth=head((0, -1.6, -.3))).items():
        b.emit[n] = at(q)
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Star")):
            K.empty(p)
    b.head = K.Frame(clay, "Head", P, R=TURN, k=HEAD_K)
    b.own = W.Aside(clay, TURN, P)
    b.own.lids(b, EYES * HEAD_K, LOOK, .38, .21, DEEP[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b):
    clay = b.own.clay
    J = K.turn((GAPE, 0, 0))
    f, j = K.Frame(clay, "Head", (0, 0, 0), k=HEAD_K), K.Frame(clay, "Jaw", (HINGE - J @ HINGE) * HEAD_K, R=J, k=HEAD_K)
    K.skull(f, W.jawed(ROSE, MAW, rows=7, top=PINK, tip=1), rows=SKULL)
    K.cheeks(f, ROSE, rows=[(-.80, (.14, .40), -.26, -.02, .05), (-.42, (.20, .64), -.36, .05, .08), (.02, (.20, .77), -.45, .10, .10), (.36, (.20, .66), -.41, .06, .09)])
    W.lips(f, CREAM, DEEP, [(-1.60, (.0, .16), -.14, -.03, .03), (-1.42, (.0, .24), -.165, -.01, .04), (-1.08, (.06, .31), -.185, -.01, .045), (-.80, (.10, .44), -.23, -.05, .05), (-.44, (.16, .62), -.29, -.11, .05)])
    K.jaw(j, W.jawed(CREAM, MAW, DEEP, SHADY, 4, SHADY), rows=[(-.12, -.54, -.18, .42, .48, .12), (-.52, -.50, -.19, .34, .40, .10), (-.92, -.43, -.18, .23, .27, .07), (-1.28, -.37, -.17, .17, .20, .06), (-1.42, -.32, -.20, .10, .12, .04)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, ROSE), ROSE, DEEP, DEEP, PIT, fall=-17, slant=-16, s=1.10)
    K.brow(f, PINK, ((.10, -.98, .33), (.32, -.84, .45), (.60, -.48, .57), (.80, -.04, .70)), .115, .085)
    W.tube(j, [(0, -.34, -.19), (0, -.80, -.14), (0, -1.24, -.15)], [(.20, .04), (.16, .06), (.07, .03)], (0, 0, 1), VEIL[2], twin=False)
    W.teeth(f, "HeadFace", [(.38, -.62, -.21), (.24, -1.16, -.17), (.18, -1.70, -.14), (.08, -1.90, -.12)], 8, .046, .17, IVORY, grow=(.8, 1))
    W.teeth(j, "JawFace", [(.32, -.62, -.20), (.20, -1.06, -.18), (.14, -1.54, -.17), (.05, -1.66, -.18)], 7, .042, .15, IVORY, down=(0, 0, 1), grow=(.8, 1))
    W.mark(f, [(-.08, .12, .7), (0, .08, .7), (.08, .12, .7)], [(.012, .02), (.035, .025), (.012, .02)], (0, .1, 1), WINE, twin=False)                                                      # the hole it breathes through
    b.own.set()


def body(clay):
    tone = lambda i, a: KEY                                 # noqa: E731    its coat is painted in _bare_sea.py, which finds it by this colour
    for part, cuts in (("Tail", (0, 2, 4, 6, 8, 10, 12)), ("Body", (12, 14, 16, 18, 20, 22, 24, 26, 27)), ("Neck", (27, 29, 31, 33))):
        at = list(cuts)
        k = {"Tail": .985, "Body": 1.0, "Neck": .985}[part]
        W.limb(clay, part, LINE[at], BACK[at], [(WIDE[i] * .94 * k, WIDE[i] * 1.05 * k) for i in at], tone, n=10)
    for part, i in (("Tail", 12), ("Neck", 27)):            # balls in the joints, so that none opens
        W.joint(clay, part, LINE[i], OLD.WAY[i], BACK[i], (WIDE[i] * .93, WIDE[i] * 1.04), tone)
    way = np.gradient(LINE, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    for part, i, k in (("Body", 20.5, 1.18), ("Body", 14.6, .78), ("Tail", 9.6, .56)):         # veils of fins down its back, the first the highest
        p, _, o, t, r = OLD.frame(i)
        W.fin(clay, part, [p + o * r * .62, p + o * (r + .62 * k) - t * .35 * k, p + o * (r + 1.30 * k) - t * 1.00 * k, p + o * (r + 1.72 * k) - t * 1.95 * k], [1.45 * k, 1.25 * k, .80 * k, .08], FRONT, VEIL, m=8, thick=.22, back=-t, lead=[GOLD], slim=.6)
    end, d, x = LINE[0], -way[0], A((1.0, 0, 0))            # the fluke lies flat, as with every whale
    for k in (1, -1):
        W.fin(clay, "Tail", [end - d * .35 + x * .05 * k, end + d * .30 + x * .85 * k, end + d * .70 + x * 1.80 * k, end + d * 1.35 + x * 2.65 * k], [.60, .84, .66, .06], np.cross(x, d), VEIL, m=7, thick=.20, back=d, lead=[GOLD], slim=.55)
    root = LINE[27]                                         # two flippers behind the head, over them two veils that stand up beside its neck like wings
    for k, tag in ((1, "L"), (-1, "R")):
        W.fin(clay, "Fin" + tag, [root + A(q) * (k, 1, 1) for q in ((.62, -.05, -.42), (1.55, .20, -1.00), (2.30, .70, -1.55), (2.95, 1.55, -1.85))], [.78, .95, .74, .06], (.6 * k, 0, .8), VEIL, m=7, thick=.20, back=(0, 1, .1), lead=[GOLD], slim=.55)
        W.fin(clay, "Neck", [LINE[29] + A(q) * (k, 1, 1) for q in ((.60, .10, .18), (1.25, .45, .72), (1.72, 1.10, 1.40), (1.90, 2.00, 2.05))], [.62, .90, .68, .06], (.8 * k, -.5, .3), VEIL, m=7, thick=.18, back=(0, .5, -.8), lead=[GOLD], slim=.55)


def sculpt(b, clay):
    head(b)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    b.own.spark(b, EYES * HEAD_K, LOOK, .042)
    wine = ((84, 16, 66), (166, 40, 112), (255, 196, 90))
    out = TURN @ X.unit((0, -.80, .60))                     # the third eye on its high forehead
    OLD.third(b, "Head", "HeadGlow", W.touch(clay, "Head", f.at((0, -.62, .56)), out) + out * .08, out, TURN @ A((0, .6, .8)), .19, .33, GLOW, "gold")
    for part, i, h, field in (("Neck", 30, .16, "gold"), ("Tail", 8, .13, "gold"), ("Body", 15, .24, wine), ("Body", 23, .24, wine)):
        put(part, clasp(i, h, field, "gold"))
        if part == "Body":
            p, x, y, t, r = OLD.frame(i)
            for e in (1, -1):
                set_, stone = X.jewel(p + x * e * (r * .95 + .08), x * e, .19, GLOW, "gold", 8, up=t)
                put(part, set_)
                put("BodyGlow", stone)
    # the constellation of the dolphin in the night on its back: the lozenge of its body, the star of its tail and what else stands there
    def on(i, a, e, lift=.09):
        p, x, y, t, r = OLD.frame(i)
        o = X.unit(x * e * math.sin(math.radians(a)) + y * math.cos(math.radians(a)))
        return W.touch(clay, "Body", p + o * r * .5, o) + o * lift, o
    for e in (1, -1):
        s = {n: (i, a) for n, i, a in (("a", 23.0, 38), ("b", 21.1, 34), ("c", 19.4, 48), ("d", 21.4, 62), ("e", 16.6, 40), ("f", 13.6, 54))}
        for n, m in (("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"), ("c", "e"), ("e", "f")):
            q = [on(*(A(s[n]) + (A(s[m]) - A(s[n])) * t), e, .10) for t in np.linspace(0, 1, 13)]
            b.solid("BodyGlow", [F.loft([p for p, _ in q], [.042] * 13, 4, q[6][1], 0)], GLOW)
        for n, r, k in (("a", .30, 5), ("b", .22, 4), ("c", .26, 5), ("d", .20, 4), ("e", .32, 5), ("f", .20, 4)):
            p, o = on(*s[n], e)
            b.solid("BodyGlow", [F.gem(p, o, k, r, r * .36, .09)], GLOW)
        for i, a, r in ((25.6, 30, .14), (24.8, 58, .10), (17.8, 62, .10), (15.0, 36, .11), (12.6, 40, .11)):
            p, o = on(i, a, e)
            b.solid("BodyGlow", [F.gem(p, o, 4, r, r * .3, .05)], GLOW)
    # the laurel of the oracle: leaves of gold in pairs from the third eye to the temples
    gold = X.tones("gold")
    arc = F.curve([(.13, -.80, .66), (.34, -.64, .70), (.50, -.38, .70), (.56, -.06, .68)], 12)
    for i, k in ((1, .72), (4, .92), (7, .92), (10, .76)):
        for e in (1, -1):
            v, d = arc[i] * (e, 1, 1), X.unit((arc[i + 1] - arc[i - 1]) * (e, 1, 1))
            o = TURN @ X.unit((v[0] * .9, v[1] * .7, 1.0))
            p, d = W.touch(clay, "Head", f.at(v), o), TURN @ d
            d = X.unit(d - o * (d @ o))
            for q in (1, -1):
                put("Head", K.leaf(p + o * .05, o, X.unit(d + np.cross(o, d) * .62 * q + o * .22), .62 * k, .16 * k, .07, gold))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
