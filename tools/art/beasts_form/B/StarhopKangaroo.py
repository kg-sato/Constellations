"""StarhopKangaroo, version B: the champion of all skies. A boxer with the breast of a giant over huge folded haunches, feet as long as its shins, arms thick as legs with a comet on each
fist, a tail like a third leg. The long face of a kangaroo behind the guard of a boxer. Finely cut are its things: belt, guards, gloves with their trails, the armour of the tail, head guard.
    python tools/art/turn.py tools/art/beasts_form/B/StarhopKangaroo.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "StarhopKangaroo", "round", 1.0, 1.0, 5.0, .05
FACE, FACE_AT = 6.0, (0, 0, -.3)
CLOSE = [("ShinL", 6.0, 10, 40), ("Body", 8.4, 8, 60), ("Tail2", 7.0, 14, 100), ("Body", 9.6, 14, 155)]
POSE = {"LegL": (14, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-12, 0, 0), "ArmL": (-12, 0, 0), "ForeL": (-12, 0, 0), "ArmR": (12, 0, 0), "Head": (6, 0, 14), "Jaw": (-6, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 12)}
SHADE = .75
FUR = K.fur((190, 255, 236), (104, 222, 204), (44, 148, 158), (24, 92, 120))
FOAM, MINT = FUR(.45), FUR(.06)
CREAM, NIGHT = ((255, 250, 234), (250, 238, 214), (222, 194, 172)), ((70, 52, 130), (48, 34, 98), (30, 20, 66))
PIT, MOUTH, TONGUE = ((24, 16, 54), (18, 12, 42), (12, 8, 28)), ((186, 52, 92), (150, 34, 76), (104, 22, 54)), ((255, 140, 150), (240, 106, 126), (184, 68, 92))
TOOTH, CLAW = ((255, 254, 246), (252, 248, 236), (216, 208, 204)), ((255, 232, 144), (252, 196, 72), (200, 126, 44))
LIGHT = (255, 222, 104)
P, HEAD_K, HINGE = A((0, -1.20, 8.55)), 1.70, A((0, -.26, -.26))
LOOK, EYES = X.unit((.58, -.81, .0)), A((.44, -.56, .19))
SPINE = [(0, 1.55, 3.05), (0, 1.00, 3.55), (0, .55, 4.35), (0, .15, 5.35), (0, -.15, 6.30), (0, -.35, 7.05), (0, -.75, 7.75), (0, -1.05, 8.25)]
SIZE = [(.80, .72), (1.42, 1.20), (1.36, 1.14), (1.32, 1.04), (1.82, 1.18), (1.66, 1.06), (.98, .88), (.72, .72)]
LEGS = {"L": ((1.18, .75, 3.65), (1.72, -.95, 2.75), (1.46, 1.35, 1.32), (1.50, -.05)), "R": ((-1.18, .75, 3.65), (-1.72, -.65, 2.70), (-1.46, 1.75, 1.32), (-1.50, .55))}
ARMS = {"L": ((1.78, -.20, 6.85), (2.75, -1.15, 5.55), (2.05, -2.75, 6.10)), "R": ((-1.78, -.20, 6.85), (-3.05, -.25, 5.80), (-2.72, -1.35, 7.35))}
TAIL, THICK = F.curve([(0, 1.35, 3.15), (0, 2.45, 2.20), (0, 3.75, 1.25), (0, 5.05, .85), (0, 6.25, 1.05), (0, 7.05, 1.85)], 12), np.interp(np.linspace(0, 1, 13), [0, .2, .6, 1], [1.05, .90, .62, .34])


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if n.startswith(("Ear", "Stars", "Lid")) or n.endswith("Glow") and not n.startswith(("Head", "Shin")):
            continue
        hard = not n.startswith(("Head", "Jaw"))
        empty(p, hard)
        if hard:                                            # belt, guards, gloves and the armour of the tail stay; hair and claws go
            X.drop(b, n, lambda m, c: n == "Body" and (min(c) > 150 or c[1] > 1.25 * c[0] or 3.3 < m[2] < 4.95 and not (abs(m[0]) < 1.1 and m[1] < -.30)) or n.startswith("Shin"))       # noqa: B023  strap and greaves are made anew, they sank into it
    X.shift(b, "StarsGlow", lambda mid, col: 1.6 < mid[0] < 2.8 and mid[1] < -2, (1.23, 1.47, 0))               # one of its stars hung before the knee
    H.heads(b, clay, P, HEAD_K, 8, HINGE, 13)
    K.eye_place(b, b.head.at(EYES), LOOK, .42, .25, NIGHT[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "horse", MINT, CREAM, None, wide=1.10, long=.86, snout=CREAM)
    f.form([(-.10, -.30, -.24, .34, .34, .02), (-.90, -.27, -.215, .24, .24, .02), (-1.24, -.26, -.205, .20, .20, .02)], MOUTH)
    j.form([(-.16, -.30, -.24, .30, .30, .02), (-.90, -.30, -.222, .19, .19, .02), (-1.18, -.28, -.205, .15, .15, .02)], MOUTH)
    j.form([(-.20, -.29, -.19, .17, .14, .03), (-.70, -.30, -.18, .17, .13, .04), (-1.00, -.28, -.20, .11, .08, .03)], TONGUE)
    f.form([(-1.16, .08, .275, .17, .15, .05), (-1.36, -.03, .235, .24, .19, .07), (-1.48, -.04, .12, .20, .15, .05)], NIGHT)      # a broad dark nose
    f.add((.115, -1.505, .045), (.042, .025, .036), (0, 30, 12), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, MINT)
    K.eye_blocks(e, MINT, FOAM, NIGHT, PIT, fall=-15, slant=-14, s=1.18)
    K.brow(f, FOAM, ((.05, -.88, .37), (.19, -.70, .45), (.42, -.44, .56), (.66, -.08, .61)), .125, .090)
    H.teeth(clay, f, ((.10, -1.30, .14), (.26, -1.06, .15), (.30, -.84, .14)), -.21, .095, "HeadFace", TOOTH)
    H.teeth(clay, j, ((.10, -1.22, -.12), (.21, -.96, -.12)), -.27, .085, "Jaw", TOOTH)
    for y, z, long in ((.10, -.02, 1.0), (.06, -.30, .84)):  # the hair behind the cheeks
        clay.lock("Head", [f.at(p) for p in ((.54, y - .20, z), (.70, y + .10 * long, z - .04), (.76, y + .38 * long, z - .16), (.72, y + .62 * long, z - .30))], f.R @ A((1, 0, .2)), .26, .10, (MINT, FOAM, FOAM), slim=(1, .94, .5), twin=True)


def body(b, clay):
    H.torso(clay, SPINE, SIZE, MINT)
    muscle = lambda line, size, up, tone=MINT: clay.tube("Body", line, size, up, tone, twin=True)                # noqa: E731
    muscle(((1.05, -.30, 7.62), (1.60, -.18, 7.20), (1.86, -.14, 6.70), (1.60, -.10, 6.10)), ((.30, .14), (.70, .40), (.68, .36), (.30, .10)), (1, 0, .4))                # shoulders
    muscle(((.70, .60, 7.40), (1.02, 1.02, 6.80), (.98, 1.12, 6.00), (.72, 1.10, 5.10)), ((.24, .10), (.60, .28), (.56, .26), (.26, .10)), (.2, 1, 0))                     # the back
    muscle(((.16, -1.10, 6.66), (.62, -1.20, 6.58), (1.16, -1.02, 6.56), (1.52, -.72, 6.66)), ((.30, .12), (.52, .30), (.48, .28), (.24, .10)), (0, -1, 0), CREAM)        # the breast of a champion
    clay.tube("Body", [(0, -1.10, 6.70), (0, -1.00, 5.90), (0, -.92, 5.20), (0, -.62, 4.50), (0, -.30, 3.90)], [(.60, .10), (.74, .16), (.72, .16), (.70, .16), (.46, .08)], (0, -1, 0), CREAM)
    for i in range(3):                                      # the belly in three pairs of soft pads
        H.pad(clay, "Body", (.33, -1.00 + .11 * i, 5.72 - .46 * i), (.18, -1, -.10), (.29, .20, .14), CREAM, along=(0, .1, 1), bev=.7)
    # wool at the throat, broad locks down the back
    for z, y, n, gap, long in ((7.02, -1.30, 3, .56, .98), (7.42, -1.24, 2, .60, 1.05)):
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            q = A((x, y + abs(x) * .16, z))
            clay.lock("Body", [q + (0, .12, .16), q + (x * .06, -.10, -.22 * long), q + (x * .04, -.10, -.62 * long), q + (-x * .06, .06, -1.0 * long)], (x * .4, -1, .1), gap * .54, .11, (CREAM,), slim=(1, .94, .50))
    clay.strands("Body", (0, -.30, 7.46), 1.06, 1.12, range(-78, 79, 26), 1.50, .34, [[MINT, FOAM, FOAM]], back=(0, .52, -1), thick=.10, curl=((.34, .0, .40), (.12, .06, .34), (.04, .10, .28)), slim=(1, .94, .50))
    clay.tube("Tail", [A((0, 1.0, 3.45)), *TAIL[:7]], [(.80, .80), *((q * .92, q * .92) for q in THICK[:7])], (0, .4, 1), MINT)
    clay.tube("Tail2", [TAIL[5] * .3 + TAIL[6] * .7, *TAIL[6:]], [(THICK[6] * .70,) * 2, *((q * .92, q * .92) for q in THICK[6:])], (0, 0, 1), MINT)


def limbs(b, clay):
    for tag, (h, k, c, foot) in LEGS.items():
        s = 1 if tag == "L" else -1
        H.jumper(clay, tag, h, k, c, (foot[0], foot[1] + .14, .36), ((.86, 1.30), .66, .42), (FOAM, MINT))
        H.webfoot(clay, "Shin" + tag, foot[0], foot[1] - .10, 1.32, 2.90, .60, (FOAM, MINT), CLAW, spread=12, turn=2 * s, claws=1.0)
    for tag, places in ARMS.items():
        H.boxarm(clay, "Arm" + tag, "Fore" + tag, *places, (.80, .50, .44), (FOAM, MINT, CREAM))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    limbs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut (what the carved one wears stays on it, see prepare)

def gear(b, clay):
    from beasts import _gear as G, _hair as W, _s16_dawn as D
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .048)
    steel = [(0, (34, 22, 82)), (.5, (62, 36, 136)), (1, (104, 66, 204))]
    # ---- the guard of a boxer: a padded band over the brow with a gold rim, a pad on each cheek, a star of gold
    line = F.curve([f.at(q) for q in ((-.64, .30, .30), (-.62, -.20, .60), (-.34, -.48, .74), (0, -.56, .78), (.34, -.48, .74), (.62, -.20, .60), (.64, .30, .30))], 8)
    b.solid("Head", [F.loft(line, [(.24, .15)] * 9, 6, (0, -.4, 1))], D.tone((34, 22, 82), (104, 66, 204), .45, .6))
    b.solid("Head", [F.loft(line + (0, .02, .22), [(.07, .10)] * 9, 5, (0, -.4, 1))], D.gold)
    for s in (1, -1):
        put("Head", G.place(G.plaque([(-.30, .42), (.26, .44), (.36, .0), (.20, -.52), (-.22, -.42), (-.36, .0)], G.GOLD, steel, .08, .12, .14, .04, .2), f.at((.72 * s, .06, .02)), (s, -.12, .05), (0, 0, 1), HEAD_K * .80))
    star = W.join([D.rays((0, 0, 0), (0, -1, 0), .06, 5, .52, D.RAMP, .22, (1, 1), thick=.42), G.jewel(.17, None, G.GOLD, LIGHT, 5)])
    solid, glow = G.split(G.place(star, f.at((0, -.68, .82)), (0, -.75, .66), (0, .6, .8), 1.25), LIGHT)
    put("Head", solid)
    b.put("HeadGlow", glow)
    # ---- the belt of the champion round its waist, behind the star plate; cuffs with a stone of light round the shins
    violet, metal = ((44, 32, 104), (96, 64, 196), (160, 130, 246)), ((226, 150, 36), (255, 200, 62), (255, 232, 138))
    put("Body", H.band(clay, ("Body",), (0, .60, 4.24), (0, -.42, .90), .62, (violet[1], metal[1], metal[2]), .14, .08, near=2.6)[0])
    for tag, (h, k, c, foot) in LEGS.items():
        k, c = A(k), A(c)
        cuff, at = H.band(clay, ("Shin" + tag,), k * .40 + c * .60, k - c, .46, (violet[1], metal[1], metal[2]), .09, .06, near=1.1)
        p, out = at((0, -1, .3))
        put("Shin" + tag, cuff)
        H.lamp(b, "Shin" + tag, "Shin" + tag + "Glow", p + out * .02, out, .19, LIGHT)
    # ---- the sign of its house on both haunches
    for tag, (h, k, *_) in LEGS.items():
        s = 1 if tag == "L" else -1
        m = A(h) * .72 + A(k) * .28
        for dy, dz, q in ((.05, .10, .46), (.62, .46, .22), (.34, -.62, .18)):
            p, n = H.Ground(clay, "Leg" + tag).hit(m + (4 * s, dy, dz), (-s, 0, 0))
            b.solid("Leg" + tag, [F.gem(p + n * .05, n, 4, q, q * .30, .07)], CREAM[1])


if __name__ == "__main__":
    H.main(sys.modules[__name__])
