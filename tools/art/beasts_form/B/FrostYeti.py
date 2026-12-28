"""FrostYeti, version B: the avalanche with fists. A wedge of a trunk that leans over you, a bare blue breast between walls of white fur; the head hangs low between the shoulders
and is all brow, flat nose and under jaw, with tusks that climb out of it. The left hand carries it on the ground, the right one reaches for you. Its coat lies in calm rows of
long broad locks. Finely cut are only its things: the crystals, the iron bands, shackles and chains.
    python tools/art/turn.py tools/art/beasts_form/B/FrostYeti.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "FrostYeti", "round", 1.0, 1.0, 3.9, .11
FACE = 5.2
CLOSE = [("ForeR", 5.0, 10, 30), ("ForeL", 4.6, 12, 60), ("Body", 7.0, 14, 145), ("LegL", 4.4, 14, 35), ("Body", 6.4, -4, 0)]
POSE = {"LegL": (26, 0, 0), "LegR": (-24, 0, 0), "ArmL": (-34, 0, 0), "ForeL": (-22, 0, 0), "ArmR": (30, 0, 0), "ForeR": (18, 0, 0), "Head": (8, 0, 22), "Jaw": (-16, 0, 0), "Tail": (0, 0, 22)}
SHADE = .75
FUR = K.fur((248, 252, 255), (222, 234, 254), (164, 186, 236), (100, 122, 200))
WHITE, COAT, MID = FUR(.50), FUR(.12), FUR(-.14)
HIDE = K.fur((146, 176, 246), (88, 118, 208), (56, 78, 164), (36, 46, 112))
PALE, SKIN, DEEP = HIDE(.45), HIDE(.05), HIDE(-.40)
NOSE = ((72, 88, 172), (54, 66, 144), (36, 42, 100))
PIT = ((26, 24, 66), (20, 18, 52), (14, 12, 38))
GUM = ((170, 58, 104), (138, 42, 88), (92, 26, 62))
TONGUE = ((250, 128, 162), (232, 96, 140), (180, 60, 106))
ICE = [(0, (24, 78, 190)), (.35, (44, 130, 234)), (.65, (112, 198, 250)), (.85, (192, 234, 255)), (1, (246, 252, 255))]
CLAW = (((120, 206, 252), (70, 156, 240), (30, 92, 190)), ((180, 232, 255), (124, 204, 250), (66, 140, 220)), ((248, 254, 255), (214, 242, 255), (150, 200, 244)))
LIGHT = (130, 240, 255)
P, HEAD_K, NOD = A((0, -1.42, 5.30)), 1.55, (6, 0, 0)
HINGE, GAPE = A((0, -.12, -.24)), 30
LOOK, EYES = X.unit((.36, -.93, .04)), A((.37, -.80, .17))
ARMS = {"L": ((1.85, -.40, 4.75), (2.85, .10, 3.60), (2.72, -.85, 2.22), (.05, -.25, -1), (0, 1, -.2), .95, .72),
        "R": ((-1.85, -.40, 4.75), (-3.05, -.35, 3.75), (-3.10, -2.05, 4.55), (.10, -.80, .62), (.12, -.55, -.80), .45, .95)}
HORN = ((.36, .05, .40), (.98, .12, .52), (1.36, -.08, .92), (1.34, -.36, 1.50), (1.08, -.54, 2.02))
WIDE = (.31, .30, .285, .26, .225, .185, .135, .06)         # half the thickness of a horn at eight places


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Chain")) and n not in ("ArmLGlow", "ArmRGlow"):
            empty(p)
    b.head = Frame(clay, "Head", P, NOD, k=HEAD_K)
    R = b.head.R @ K.turn((GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - HEAD_K * R @ HINGE, R=R, k=HEAD_K)
    b.look = b.head.R @ LOOK
    K.eye_place(b, b.head.at(EYES), b.look, .33, .20, NOSE[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=SKIN, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=SKIN, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    K.skull(f, SKIN, rows=B.APE["skull"])
    K.cheeks(f, SKIN, rows=B.APE["cheek"])
    K.lips(f, PALE, rows=B.APE["lip"])
    K.jaw(j, SKIN, rows=B.APE["jaw"])
    one((0, -.56, -.235), (.40, .34, .02), tone=GUM, bev=0)
    one((0, -.16, -.44), (.40, .07, .22), tone=PIT, bev=0)
    j.add((0, -.58, -.300), (.44, .38, .03), tone=GUM, bev=0)
    # one heavy brow over both eyes, the eyes deep under it, a thin line of light on the lower lid
    K.brow(f, PALE, ((.0, -.98, .30), (.22, -.93, .40), (.54, -.72, .54), (.84, -.34, .60)), .17, .12)
    e = K.eye_frame(clay, "Head", f.at(EYES), b.look, SKIN)
    K.eye_blocks(e, SKIN, SKIN, NOSE, PIT, fall=-17, slant=-15, s=.94)
    e.bar((-.17, -.108, -.158), (.19, -.108, -.110), (0, -1, 0), .012, .025, (LIGHT,) * 3, part="HeadGlow")
    # a flat broad nose with two holes
    one((0, -.96, .075), (.215, .15, .105), (12, 0, 0), NOSE, bev=.07)
    two((.115, -1.095, .035), (.055, .03, .036), (0, 0, 10), PIT, bev=0)
    # a square chin, tongue, tusks out of the under jaw, fangs, few square teeth
    B.tube(j, [(0, -.98, -.36), (0, -1.10, -.47), (0, -1.02, -.64)], [(.26, .07), (.24, .11), (.16, .06)], (0, -1, 0), PALE)
    j.add((0, -.50, -.255), (.25, .36, .055), (-5, 0, 0), TONGUE, part="JawFace", bev=.045)
    B.fang(j, [(.43, -.90, -.44), (.53, -1.00, -.16), (.60, -.92, .10), (.59, -.72, .38)], .100, "JawFace", slim=(1, .86, .50))
    B.fang(f, [(.39, -.80, -.12), (.40, -.86, -.36), (.39, -.83, -.62)], .085, "HeadFace", slim=(1, .60))
    B.teeth(f, (.085, -.95, -.17), (.255, -.90, -.17), 2, -.16, .074, "HeadFace")
    B.teeth(j, (.085, -.96, -.34), (.255, -.92, -.34), 2, .16, .074, "JawFace")
    # horns of ice: one long piece each, from deep blue to white
    c = F.curve([f.at(p) for p in HORN], 7)
    clay.tube("Head", c, [(r * HEAD_K, r * HEAD_K) for r in WIDE], (0, -1, .1), [tuple(F.ramp(ICE, (i + q) / 7) for q in (1.0, .5, -.3)) for i in range(7)], twin=True, cut=.42)
    # its hair: long locks from the brow over the crown down the nape, whiskers that spread before the shoulders, the beard
    for line, n, x, w, tones in ((((.20, .58), (.46, .46), (.66, .04), (.76, -.44)), 5, .27, .27, (COAT, COAT, WHITE)), (((-.26, .60), (.10, .76), (.48, .68), (.78, .20)), 4, .26, .25, (COAT, COAT, WHITE)),
                                 (((-.54, .55), (-.32, .78), (.06, .88), (.46, .78)), 5, .205, .20, (COAT, WHITE, WHITE))):
        for i in range(n):
            s = i - (n - 1) / 2
            clay.lock("Head", [f.at((x * s * (1 + .12 * k), y + .05 * k * (i % 2), z + .05 * k * (i % 2) - .03 * abs(s) * k)) for k, (y, z) in enumerate(line)], (0, -.3, 1), w, .09, tones, slim=(1, .86, .56))
    for y, z, long, w in ((.04, .30, 1.20, .30), (.06, -.06, 1.25, .28), (-.20, .34, 1.06, .26), (-.22, .0, 1.16, .26)):
        p = f.at((.62, y, z))
        clay.lock("Head", [p, p + A((.44, -.06, -.10)) * long, p + A((.66, -.04, -.50)) * long, p + A((.60, .02, -.98)) * long], (.6, -1, .3), w, .09, (COAT, COAT, WHITE), slim=(1, .84, .50), twin=True)
    for y, z, long, n, tones in ((-.62, -.60, .96, 4, (MID, COAT)), (-.90, -.60, 1.02, 5, (COAT, WHITE))):
        for i in range(n):
            x = (i - (n - 1) / 2) * .20
            p, q = j.at((x, y + .3 * x * x, z + .04)), long * (1 - .62 * abs(x))
            clay.lock("Jaw", [p, p + (x * .10, -.02, -q * .5), p + (0, .08, -q)], (.35 * x, -1, 0), .19, .08, tones, slim=(1, .58))


def body(b, clay):
    B.trunk(clay, ((1.02, 1.56, .82, .66, .26), (.90, 1.95, 1.08, .84, .34), (.72, 2.50, 1.24, .94, .36), (.36, 3.14, 1.46, 1.05, .38), (-.08, 3.82, 1.76, 1.17, .42), (-.46, 4.46, 1.90, 1.17, .40), (-.80, 5.08, 1.46, 1.00, .32), (-1.0, 5.46, .98, .78, .20)),
            (SKIN, SKIN, COAT, COAT, COAT, COAT))
    B.breast(clay, (0, -1.14, 3.92), 22, SKIN, 1.62)
    B.belly(clay, (0, -.96, 3.20), (0, .02, 1.86), .66, PALE)
    # veins of light over the breast
    B.vein(clay, "Body", "BodyGlow", [(x, 0, z) for x, z in ((1.40, 4.24), (1.10, 4.02), (1.20, 3.76), (.90, 3.54), (.98, 3.26))], .050, (LIGHT,) * 3, twin=True)
    # the coat of the back: five calm rows of long broad locks from the neck to the loins
    B.pelt(clay, "Body", (((0, .70, 2.20), 1.14, .86), ((0, .46, 2.90), 1.42, 1.03), ((0, .06, 3.62), 1.72, 1.19), ((0, -.40, 4.40), 1.98, 1.25), ((0, -.82, 5.12), 1.56, 1.08)), 1.36,
           ((COAT, WHITE), (COAT, COAT)), (0, .5, -1), n=9, reach=112)
    clay.tube("Tail", [(0, 1.42, 2.28), (0, 1.86, 2.20), (0, 2.16, 1.90)], [(.24, .22), (.24, .22), (.12, .12)], (0, .4, 1), COAT)
    clay.strands("Tail", (0, 1.62, 2.24), .22, .22, np.arange(6) * 60, .98, .19, ((COAT, WHITE),), back=(0, .75, -.65), curl=((.35, .10, .52), (-.10, .35, .48)), thick=.07, slim=(1, .55))


def limbs(b, clay):
    furry, bare, light, dark = (WHITE, COAT, MID), (PALE, SKIN, DEEP), (COAT, WHITE), (COAT, COAT)
    for tag, (s, e, w, down, palm, curl, long) in ARMS.items():
        x = 1 if tag == "L" else -1
        s, e, w = (A(q, float) for q in (s, e, w))
        d, u = B.arm(clay, tag, s, e, w, (.92, .66, .70, .56), furry, (COAT, COAT, SKIN), bare=False), X.unit(e - s)
        # the coat of the arm in two rounds, on the forearm one long round that ends in the shackle, a tuft at the elbow
        B.pelt(clay, "Arm" + tag, ((s + (e - s) * .34, .86, .86), (s - u * .38, .92, .92)), 1.34, (dark, light), u, n=8)
        B.pelt(clay, "Fore" + tag, ((e + (w - e) * .12, .74, .74),), 1.42, (light,), d + (0, 0, 0 if x > 0 else -.12), n=8, lift=5)
        for i in range(3):
            g = A(((i - .2) * (.54 if x > 0 else -.44), .86 - .20 * i, 0))
            clay.lock("Fore" + tag, [e + g * .30 + (0, 0, .34), e + g * .98 + (0, 0, -.06), e + g * 1.28 + (0, 0, -.80)], g + (0, 0, .5), .30, .09, light, slim=(1, .60))
        B.hand(clay, "Fore" + tag, w, down, palm, x, 1.42, 4, curl, long, bare, CLAW, nail=1.0 if x > 0 else 1.12)
    for tag, x, dy in (("L", 1, -.30), ("R", -1, .25)):
        h, k = A((.82 * x, .68, 2.08)), A((1.02 * x, .22 + dy * .6, 1.26))
        B.pillar(clay, tag, h, k, (1.05 * x, .38 + dy, .56), (.72, .54), furry, bare=False)
        B.pelt(clay, "Leg" + tag, ((h * .84 + k * .16, .86, .88),), 1.42, (light,), (0, .02, -1), n=8, lift=4)
        B.foot(clay, "Leg" + tag, 1.06 * x, .06 + dy, (-.45, -.15, .15, .45), .150, SKIN, CLAW[1:], wide=.62, long=1.30, high=1.45, hook=1.25)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    limbs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _ice as I
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    K.spark(b, f.at(EYES), b.look, .040)
    # ---- the ice that broke out of its shoulders (its light is kept from the carved one)
    ice, _ = G.split(G.crystals((2.0, -.30, 5.22), (.46, .06, 1), 2.05, I.ICE, 8, 54, [(0, I.BLUE), (1, I.WHITE)], LIGHT, .22, 3), LIGHT)
    put("ArmL", ice)
    put("ArmR", G.mirror(ice))
    # ---- shackles with a lock on both wrists; the torn chains hang from them
    for tag, (s, e, w, *_) in ARMS.items():
        e, w = A(e), A(w)
        d = X.unit(w - e)
        put("Fore" + tag, B.shackle(w - d * .16, w + d * .30, (0, -1, 0) if tag == "L" else (0, -.3, 1), .60, .60))
    # ---- two iron bands on each horn, the rest of a chain on the left one
    c, dark, mid, pale = F.curve([f.at(p) for p in HORN], 7), *X.tones("iron")
    for i in (2, 4):
        d, r = X.unit(c[i + 1] - c[i - 1]), WIDE[i] * HEAD_K
        band = K.sleeve(c[i] - d * .13, c[i] + d * .13, (0, -1, .1), r, r, [pale, mid, pale, dark], ((0, -.08), (.12, .09), (.88, .09), (1, -.08)), cut=.42)
        put("Head", band, X.mirror(band))
    o = c[2] + (0, -.58, -.02)
    X.LEAN[0] = 2
    put("Head", X.chain([o, o + (.05, -.10, -.42), o + (0, -.06, -.88), o + (.06, -.03, -1.24)], .36, .24, .05, "iron"))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
