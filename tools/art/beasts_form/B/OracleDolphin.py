"""OracleDolphin, version B "all blocks": the seer of the sea from few closed pieces. A serpent's body in one ring round an orb of light, rose on the back and cream towards the orb, a
veil on golden bones all along it; the beak and the high forehead of a dolphin under horns like a lyre. Things: the third eye in its golden setting, clasps of enamel and gold
with stones, windows of light on the flanks, the orb in its two rings.
The head does not stand in the middle: W.Aside builds it round (0, 0, 0) and sets it on the neck.
    python tools/art/turn.py tools/art/beasts_form/B/OracleDolphin.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "OracleDolphin", "slit", 1.0, 1.0, 3.6, .04
FACE = 4.6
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
VEIL = [((186, 52, 128), (160, 38, 112), (118, 24, 86)), ((240, 110, 168), (226, 82, 148), (172, 48, 112)), ((255, 178, 200), (250, 156, 186), (206, 104, 146)), ((255, 218, 200), (255, 200, 186), (222, 150, 146))]
IVORY = ((255, 255, 250), (255, 250, 238), (222, 200, 200))
MAW = ((182, 48, 104), (150, 34, 84), (104, 18, 60))
PIT = ((84, 22, 70), (60, 12, 52), (38, 6, 34))
GLOW = (255, 224, 110)
SHINE = (GLOW,) * 3
OLD = K.BM.load(os.path.join(K.ART, "beasts_mix", PID + ".py"), "mix_" + PID)                                   # the line of the ring, its clasps and the third eye are described there
LINE, WIDE, FRONT, C = OLD.LINE, OLD.WIDE, OLD.FRONT, OLD.C
HEAD_K, HINGE, GAPE = 1.42, A((0, -.30, -.18)), 23
TURN, P = K.turn((12, 0, 4)), LINE[-1] + (0, -.18, .10)
LOOK, EYES = X.unit((.60, -.79, .06)), A((.46, -.62, .17))
BACK = np.array([OLD.frame(i)[2] for i in range(34)])       # where its back looks at every place of the line
SKULL = [(.56, -.40, .50, .50, .34, .12), (.14, -.42, .69, .62, .42, .17), (-.28, -.34, .76, .60, .38, .17), (-.60, -.22, .67, .47, .30, .13), (-.88, -.18, .42, .33, .22, .09), (-1.26, -.15, .22, .24, .15, .06),
         (-1.78, -.13, .13, .20, .12, .05), (-1.95, -.08, .07, .13, .08, .03)]


def prepare(b, clay):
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
    W.lips(f, CREAM, DEEP, [(-1.99, (.0, .13), -.14, -.03, .03), (-1.76, (.0, .225), -.165, -.01, .04), (-1.22, (.06, .28), -.185, -.01, .045), (-.80, (.10, .42), -.23, -.05, .05), (-.44, (.16, .60), -.29, -.11, .05)])
    K.jaw(j, W.jawed(CREAM, MAW, DEEP, SHADY, 4, SHADY), rows=[(-.12, -.52, -.18, .36, .42, .10), (-.56, -.48, -.19, .30, .35, .09), (-1.04, -.43, -.18, .19, .23, .06), (-1.56, -.38, -.17, .14, .17, .05), (-1.69, -.33, -.20, .09, .11, .03)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, ROSE), ROSE, DEEP, DEEP, PIT, fall=-17, slant=-16, s=1.10)
    K.brow(f, PINK, ((.10, -.98, .33), (.32, -.84, .45), (.60, -.48, .57), (.80, -.04, .70)), .115, .085)
    for s in (1, -1):
        W.spot(clay, "Head", f.at((.085 * s, -1.80, .095)), (.35 * s, -.25, 1), .055, PIT, .02, up=(0, 1, 0))
    W.tube(j, [(0, -.34, -.19), (0, -.80, -.14), (0, -1.24, -.15)], [(.20, .04), (.16, .06), (.07, .03)], (0, 0, 1), VEIL[2], twin=False)
    W.teeth(f, "HeadFace", [(.38, -.62, -.21), (.24, -1.16, -.17), (.18, -1.70, -.14), (.08, -1.90, -.12)], 8, .046, .17, IVORY, grow=(.8, 1))
    W.teeth(j, "JawFace", [(.32, -.62, -.20), (.20, -1.06, -.18), (.14, -1.54, -.17), (.05, -1.66, -.18)], 7, .042, .15, IVORY, down=(0, 0, 1), grow=(.8, 1))
    # horns that sweep back like the frame of a lyre with rings of darker gold, a small pair below, fins behind the cheeks
    lyre = F.curve([(.26, .02, .50), (.70, .34, 1.12), (1.10, .92, 1.62), (1.02, 1.40, 2.20), (1.22, 1.55, 2.76)], 8)
    W.spike(clay, "Head", [f.at(p) for p in lyre], (0, -1, .4), .25, [GOLD2, GOLD2, GOLD, GOLD, GOLD, GOLD, GOLD, IVORY], twin=True, tip=.12, full=1.3)
    for i in (1, 2, 3):
        r = .25 * (1 - (i / 8) ** 1.3 * .88)
        W.tube(f, [lyre[i], lyre[i] + (lyre[i + 1] - lyre[i]) * .22], [((r + .04) / HEAD_K,) * 2] * 2, (0, -1, .4), GOLD2)
    W.spike(clay, "Head", [f.at(p) for p in ((.44, .20, .36), (.98, .72, .62), (1.42, 1.36, .92))], (0, -1, .4), .155, [GOLD2, GOLD, GOLD], twin=True, tip=.14, m=4)
    ear = list(zip([(.52, .14 + .10 * j_, .22 - .16 * j_) for j_ in range(4)], [(1.22, .62, .62), (1.45, .90, .12), (1.22, 1.05, -.38), (.80, .98, -.62)]))
    W.fan(clay, "Head", [[f.at(p) for p in q] for q in ear], (.3, -1, 0), VEIL, .05, SPINE, .065, .26, .10, twin=True)
    b.own.set()


def body(clay):
    tone = lambda i, a: PINK if a < 40 else ROSE if a < 112 else CREAM if i % 2 else SHADY                       # noqa: E731
    for part, cuts in (("Tail", (0, 2, 4, 6, 8, 10, 12)), ("Body", (12, 14, 16, 18, 20, 22, 24, 26, 27)), ("Neck", (27, 29, 31, 33))):
        at = list(cuts)
        k = {"Tail": .985, "Body": 1.0, "Neck": .985}[part]
        W.limb(clay, part, LINE[at], BACK[at], [(WIDE[i] * .94 * k, WIDE[i] * 1.05 * k) for i in at], tone, n=10)
    for part, i in (("Tail", 12), ("Neck", 27)):            # balls in the joints, so that none opens
        W.joint(clay, part, LINE[i], OLD.WAY[i], BACK[i], (WIDE[i] * .93, WIDE[i] * 1.04), tone)
    # the veil down its back: one sail from the neck to the tail, on golden bones
    way = np.gradient(LINE, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    for part, steps in (("Tail", (0, 3, 6, 9, 12.1)), ("Body", (12.4, 15, 18, 21, 24, 27.1)), ("Neck", (27.4, 30, 32.8))):
        bones = []
        for i in steps:
            p, _, o, t, r = OLD.frame(i)
            high = np.interp(i, (0, 6, 12, 21, 27, 33), (.45, .85, 1.05, 1.25, 1.35, .80))
            bones.append((p + o * r * .80, p + o * (r + high) - t * high * .62))
        W.fan(clay, part, bones, FRONT, VEIL, .06, SPINE, .085, .24, .08)
    end, d = LINE[0], -way[0]                               # the tail ends in a fan
    s = X.unit(np.cross(d, FRONT))
    fan = [(end + s * np.sin(np.radians(a)) * .12 - d * .06, end + (d * np.cos(np.radians(a)) + s * np.sin(np.radians(a))) * q + FRONT * .25 * abs(a) / 60) for a, q in ((-68, 1.35), (-38, 2.1), (-8, 2.6), (24, 2.2), (56, 1.5))]
    W.fan(clay, "Tail", fan, FRONT, VEIL, .06, SPINE, .10, .30, .08)
    root = LINE[28]                                         # two veils stand up beside its neck like wings
    for k, tag in ((1, "L"), (-1, "R")):
        a = root + (.36 * k, .05, .10)
        ribs = ((1.70, .35, 3.10), (3.10, .65, 2.55), (3.95, 1.05, 1.35), (3.75, 1.45, .05), (2.70, 1.65, -.95))
        W.fan(clay, "Fin" + tag, [(a + (.10 * k * j / 4, .10 * j, -.13 * j), root + A(q) * (k, 1, 1)) for j, q in enumerate(ribs)], (0, -1, 0), VEIL, .07, SPINE, .115, .26, .06)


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
    OLD.third(b, "Head", "HeadGlow", W.touch(clay, "Head", f.at((0, -.62, .56)), out) + out * .10, out, TURN @ A((0, .6, .8)), .24, .42, GLOW, "gold")
    for part, i, h, field in (("Neck", 30, .16, "gold"), ("Tail", 8, .13, "gold"), ("Body", 15, .24, wine), ("Body", 23, .24, wine)):
        put(part, OLD.clasp(i, h, field, "gold"))
        if part == "Body":
            p, x, y, t, r = OLD.frame(i)
            for e in (1, -1):
                set_, stone = X.jewel(p + x * e * (r * .95 + .08), x * e, .19, GLOW, "gold", 8, up=t)
                put(part, set_)
                put("BodyGlow", stone)
    for n, i in enumerate((13.3, 17, 19, 21, 25.2)):        # windows of light along the flanks
        p, x, y, t, r = OLD.frame(i)
        for e in (1, -1):
            rim, light = X.panel(W.touch(clay, "Body", p + y * r * .10, x * e), x * e, (.15, .20, .24, .20, .16)[n], GLOW, wine, "gold", n + 3)
            put("Body", rim)
            put("BodyGlow", light)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
