"""DuneCamel, version B: a siege beast. The neck, thick as a tree, runs low and forward and turns up to a head with a broad brow, a hanging lip, tusks shod with iron and a wall of stone
before the forehead. Four pillars on splayed toes. Two humps that are volcanoes, slabs of stone down its throat, war paint on the neck. Finely cut are only its things: volcanoes, saddle,
banner, harness, greaves, the plates of stone.
    python tools/art/turn.py tools/art/beasts_form/B/DuneCamel.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "DuneCamel", "wide", 1.0, 1.0, 3.9, .20
FACE, FACE_AT = 6.4, (0, 0, -.7)
CLOSE = [("ShinFL", 4.6, 12, 45), ("Neck", 6.0, 6, 70), ("Body", 7.4, 14, 145), ("Head", 6.4, 26, 30)]
POSE = {"LegFL": (26, 0, 0), "ShinFL": (-24, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (20, 0, 0), "LegHR": (22, 0, 0), "Neck": (6, 0, 8), "Head": (6, 0, 14), "Jaw": (-10, 0, 0), "Tail": (0, 0, 24)}
SHADE = .75
FUR = K.fur((255, 226, 166), (242, 186, 114), (194, 116, 70), (118, 66, 54))
PALE, SAND, CLAY = FUR(.45), FUR(.05), FUR(-.30)
ROCK, UMBER = ((150, 126, 134), (104, 82, 92), (64, 48, 60)), ((98, 74, 82), (66, 48, 58), (42, 30, 40))
BASALT = [(0, (58, 42, 54)), (.55, (112, 88, 98)), (1, (228, 200, 182))]
IVORY = [(0, (208, 156, 108)), (.45, (246, 222, 184)), (1, (255, 248, 230))]
TOOTH = ((255, 250, 236), (250, 240, 218), (214, 196, 176))
MOUTH = ((160, 58, 60), (128, 42, 46), (90, 28, 36))
TONGUE = ((240, 128, 112), (216, 96, 90), (160, 62, 64))
PIT, PAINT = ((74, 44, 46), (56, 34, 38), (38, 24, 28)), ((226, 66, 56), (196, 46, 42), (140, 32, 36))
LAVA, STONE, WAR = (255, 122, 36), ((60, 42, 56), (112, 88, 98), (190, 164, 160)), (196, 44, 40)
LEATHER, BRONZE = (112, 66, 52), ((110, 58, 30), (190, 112, 52), (240, 176, 96))
P, HEAD_K, HINGE = A((0, -4.73, 5.80)), 1.86, A((0, -.26, -.22))
LOOK, EYES = X.unit((.50, -.86, .02)), A((.50, -.68, .23))
SPINE = [(0, -2.30, 4.05), (0, -1.70, 3.92), (0, -.75, 3.90), (0, .55, 4.0), (0, 1.6, 4.0), (0, 2.30, 3.85)]
WIDE = [(1.0, .74, .92), (1.44, .84, 1.34), (1.48, .84, 1.36), (1.30, .80, 1.10), (1.20, .78, .92), (.74, .60, .58)]
FRONT, HIND = ((.74, .98), .60, .50), ((.74, 1.04), .56, .45)
LEGS = {"FL": ((1.16, -1.60, 3.65), (1.48, -1.55, 2.10), (1.48, -1.95, .98), (1.52, -2.25)), "FR": ((-1.16, -1.60, 3.65), (-1.48, -1.25, 2.10), (-1.48, -1.35, .98), (-1.52, -1.60)),
        "HL": ((1.02, 1.80, 3.55), (1.36, 1.35, 2.10), (1.34, 2.20, 1.12), (1.38, 1.95)), "HR": ((-1.02, 1.80, 3.55), (-1.36, 1.60, 2.10), (-1.34, 2.52, 1.12), (-1.38, 2.30))}
NECK, THICK = F.curve([(0, -1.55, 3.95), (0, -2.60, 3.72), (0, -3.50, 3.88), (0, -4.10, 4.50), (0, -4.40, 5.30)], 8), (.80, 1.08, 1.16, 1.12, 1.04, .96, .90, .85, .82)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Banner", "BodyGlow", "Lid")):
            empty(p, n == "Body")                           # the volcanoes and the saddle stay
    H.heads(b, clay, P, HEAD_K, 7, HINGE, 24)
    K.eye_place(b, b.head.at(EYES), LOOK, .42, .23, UMBER[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "camel", SAND, PALE, None)
    f.form([(-.10, -.34, -.27, .40, .40, .02), (-1.00, -.31, -.25, .28, .28, .02), (-1.46, -.32, -.27, .26, .26, .02)], MOUTH)
    j.form([(-.16, -.30, -.24, .36, .36, .02), (-1.00, -.34, -.28, .25, .25, .02), (-1.38, -.33, -.27, .22, .22, .02)], MOUTH)
    j.form([(-.20, -.28, -.18, .20, .17, .03), (-.80, -.31, -.18, .21, .17, .04), (-1.20, -.30, -.21, .14, .11, .03)], TONGUE)
    # the nose: two slits under a soft rim, the split of the lip
    clay.tube("Head", [f.at(p) for p in ((.12, -1.34, .16), (.155, -1.54, .10), (.150, -1.66, -.02))], [(.06, .03), (.11, .07), (.07, .04)], f.R @ A((.3, -.6, .6)), PALE, twin=True)
    f.add((.165, -1.660, .035), (.030, .03, .070), (0, 34, 16), PIT, twin=True, bev=0)
    f.add((0, -1.655, -.17), (.018, .03, .13), tone=PIT, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, SAND)
    K.eye_blocks(e, SAND, PALE, UMBER, PIT, fall=-17, slant=-16, s=1.24)
    H.lidlight(e, 1.24)
    K.brow(f, PALE, ((.10, -1.02, .28), (.30, -.84, .42), (.60, -.56, .60), (.86, -.18, .66)), .135, .095)
    H.leaf_ear(f, (.62, .22, .20), (1.30, .50, .34), (.10, -1, .35), .125, (SAND, SAND, PALE, PALE), CLAY)
    H.ringhorn(clay, "Head", [f.at(q) for q in ((.36, .02, .46), (.84, .10, .72), (1.24, -.04, 1.02), (1.22, -.26, 1.40))], .23 * HEAD_K, 6, BASALT)
    # teeth of the upper lip, the tusks of the lower jaw
    peg = lambda q, a, z, w, part: clay.lock(part, [q.at(p) for p in (a, A(a) * .5 + A(z) * .5, z)], (0, -1, 0), w, w, (TOOTH,), slim=(1, .80), twin=True)      # noqa: E731
    for x, y, long in ((.29, -1.46, .20), (.33, -1.18, .16), (.37, -.94, .16)):
        peg(f, (x, y, -.27), (x, y, -.32 - long), .105, "HeadFace")
    for x, y, long in ((.13, -1.40, .13), (.27, -.98, .15)):
        peg(j, (x, y, -.33), (x, y, -.27 + long), .10, "JawFace")
    H.branch(clay, "Jaw", [j.at(q) for q in ((.20, -1.02, -.42), (.60, -1.24, -.36), (.84, -1.42, .02), (.78, -1.52, .60))], .19 * HEAD_K, lambda t: H.fade(IVORY, t), (1, .86, .62, .20), m=6)
    j.form([(.0, -.17, -.13, .16, .16, .02), (-.70, -.19, -.15, .16, .16, .02), (-1.04, -.23, -.19, .08, .08, .02)], TONGUE, part="JawGlow")


def body(b, clay):
    H.trunk(clay, SPINE, WIDE, (-1.95, -1.30, -.60, .10, .85, 1.55, 2.10), (PALE, SAND, SAND, SAND, CLAY, CLAY))
    H.muscles(clay, (1.12, -1.55, 3.85), (.98, 1.75, 3.80), (SAND, SAND), 1.02)
    clay.tube("Neck", list(NECK), [(q * .90, q) for q in THICK], (0, 1, 1.0), SAND)
    for y, z in ((-3.62, 4.02), (-4.12, 4.72)):             # two chevrons of war paint on each side of the neck
        p = [H.hit(clay, "Neck", (0, y + dy, z + dz), (1, 0, 0)) for dy, dz in ((-.52, .30), (-.26, .08), (.0, -.14), (.26, .08), (.52, .30))]
        clay.tube("Neck", p, [(.05, .05), (.11, .075), (.14, .08), (.11, .075), (.05, .05)], (1, 0, 0), PAINT, twin=True)
    line = F.curve([(0, 2.1, 4.05), (0, 2.75, 3.95), (.12, 3.10, 3.35), (.18, 3.18, 2.70)], 5)
    clay.tube("Tail", list(line), [(q, q) for q in (.27, .24, .20, .17, .15, .13)], (1, 0, 0), SAND)


def legs(b, clay):
    for tag, places in LEGS.items():
        s = 1 if tag[1] == "L" else -1
        H.leg(clay, tag, *places, FRONT if tag[0] == "F" else HIND, (PALE, SAND), (UMBER, UMBER), UMBER, None)
        H.webfoot(clay, "Shin" + tag, places[3][0], places[3][1] + .02, 1.90, 1.44, .54, (ROCK, UMBER), TOOTH, toes=2, spread=32, turn=4 * s, claws=1.05)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def stone(c, n):
    return F.mix(F.mix((84, 62, 74), (48, 34, 46), np.clip(-n[:, 2], 0, 1) * .9), (160, 134, 140), np.clip(n[:, 2] * .9 + .12, 0, 1))


def gear(b, clay):
    from beasts import _gear as G, _hair as W
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .044)
    # ---- the wall of stone before its forehead; the slabs down the throat and the small ones on the ridge of the neck
    b.solid("Head", H.seat(f, F.hull([(.44, -.08, .58), (.26, -.64, .52), (.10, -1.12, .20), (.42, -.08, .84), (.26, -.62, .74), (.08, -1.08, .38), (.28, .22, .64), (.32, .18, .98)], True),
                           F.hull([(.13, -.34, .70), (.10, -.80, .58), (.0, -.86, .92), (.05, -.62, 1.12), (.12, -.10, .78)], True), lift=.05), stone)
    for i in range(1, 8):
        p, d, _ = F.along(NECK, i)
        up = np.cross((1, 0, 0), d)
        up = up if up[1] + up[2] * .6 > 0 else -up
        o, q = p - up * THICK[i] * .92, .86 - .03 * i
        b.solid("Neck", [F.hull([o + (x * q, 0, 0) + d * y * q - up * z * q for x, y, z in ((-.95, -.30, -.25), (.95, -.30, -.25), (-.60, -.36, .26), (.60, -.36, .26), (-.62, .30, .20), (.62, .30, .20), (0, -.30, .46), (-.85, .36, -.25), (.85, .36, -.25))])], stone)
        if i % 2:
            o, q = p + up * THICK[i] * .90, (.80, .50, .68, .42)[i // 2]
            b.solid("Neck", [F.hull([o + (e * .15, 0, 0) + d * g * q for e in (-1, 1) for g in (-.42, .42)] + [o + up * .62 * q - d * .30 * q, o + up * .42 * q + d * .18 * q])], stone)
    e = A((.18, 3.18, 2.70))
    b.solid("Tail", [F.hull([e + A(q) * .30 for q in ((-.6, -.6, .7), (.6, -.6, .7), (.6, .6, .7), (-.6, .6, .7), (-1, -1, -.5), (1, -1, -.5), (1, 1, -.5), (-1, 1, -.5), (0, 0, -1.9))])], stone)
    # ---- the points of the tusks are shod with iron, a torn piece of the banner is knotted under them
    c = F.curve([j.at(q) for q in ((.20, -1.02, -.42), (.60, -1.24, -.36), (.84, -1.42, .02), (.78, -1.52, .60))], 10)
    g = [G.horn(c[6:], .150 * HEAD_K, G.IRON, 0, keel=.6, socket=(74, 70, 88)), G.ribbon([c[5], c[5] + (.24, .22, -.20), c[5] + (.22, .62, -.42), c[5] + (.42, 1.05, -.36)], .17, [(0, (130, 24, 34)), (1, WAR)])]
    put("Jaw", *g, *map(W.mirror, g))
    # ---- the war harness round the foot of the neck: leather with bronze rims and rivets, a stone of lava in front
    p, d, _ = F.along(NECK, 3)
    hoop, at = H.band(clay, ("Neck", "Body"), p + d * .22, d, .50, (LEATHER, BRONZE[1], BRONZE[2]), .09, .06, near=2.0)
    put("Neck", hoop)
    down = np.cross(d, (1, 0, 0))
    down = down if down[2] < 0 else -down
    for s in (-1, 1):
        for k in (-.5, .1, .7):
            q, out = at(A((s, 0, 0)) + down * k)
            put("Neck", X.stud(q, out, .12, "bronze", 6))
    q, out = at(down)
    put("Neck", *X.jewel(q + out * .05, out, .30, LAVA, "bronze", 8, up=d, long=1.2))
    # ---- laced greaves on all legs, plates of stone on the shins in front, on shoulders and haunches
    X.LEAN[0] = 3
    for tag, (h, k, w, foot) in LEGS.items():
        s, k, w = 1 if tag[1] == "L" else -1, A(k, float), A(w, float)
        cuff, at = H.band(clay, ("Shin" + tag,), (w[0], k[1] * .3 + w[1] * .7, 1.24), (0, 0, 1), .46, (LEATHER, BRONZE[1], BRONZE[2]), .08, .06, near=1.2)
        put("Shin" + tag, cuff)
        for e in (-.5, .5):
            q, out = at((s, e, 0))
            put("Shin" + tag, X.stud(q, out, .09, "bronze", 6))
        if tag[0] == "F":
            q = H.hit(clay, "Shin" + tag, (k[0], 0, 1.78), (0, -1, 0))
            put("Shin" + tag, X.plate(q + (0, -.05, .30), (0, -1, .10), (0, 0, -1), .34, .60, STONE, .09, .22, rivets=False))
        y = h[1] + (.02 if tag[0] == "F" else -.10)
        x = max(abs(H.hit(clay, "Leg" + tag, (0, y + e, 3.72 - d), (s, 0, 0))[0]) for d in (0, .5, 1.0) for e in (-.3, .3))
        put("Leg" + tag, X.lames((s * (x + .02), y, 3.92), (s, 0, .10), (0, 0, -1), .60, .74, 3, STONE, .10))
    X.LEAN[0] = 0


if __name__ == "__main__":
    H.main(sys.modules[__name__])
