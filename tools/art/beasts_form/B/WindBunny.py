"""WindBunny, version B: a storm hare that boxes. Bent like a spring over huge folded thighs, a dark storm front down its back, a white shaggy breast, fists with claws in wraps. A short
wedge of a head with a heavy brow, chisel teeth, ears like blades laid back and antlers whose points burn. Finely cut are only its things: scarf and clasp, wraps, the rings in its ears.
    python tools/art/turn.py tools/art/beasts_form/B/WindBunny.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "WindBunny", "slit", 1.0, 1.0, 2.9, .16
FACE, FACE_AT = 5.0, (0, 0, -.8)
CLOSE = [("ShinHL", 4.4, 12, 45), ("Body", 6.0, 8, 90), ("Head", 6.4, 20, 60), ("Body", 6.4, 16, 150)]
POSE = {"LegHL": (-22, 0, 0), "ShinHL": (24, 0, 0), "LegHR": (18, 0, 0), "LegFL": (20, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-16, 0, 0), "Head": (6, 0, 14), "Jaw": (8, 0, 0), "Tail": (12, 0, 0)}
SHADE = .75
FUR = K.fur((190, 255, 228), (118, 222, 192), (48, 158, 152), (24, 98, 112))
MINT, COAT = FUR(.45), FUR(.08)
STORM, DEEP = ((54, 124, 148), (30, 90, 114), (16, 58, 80)), ((26, 66, 90), (16, 46, 70), (10, 30, 48))
SNOW = ((250, 255, 253), (226, 246, 240), (178, 214, 214))
ROSE, PIT, MOUTH = ((255, 186, 214), (246, 140, 184), (202, 84, 140)), ((74, 26, 56), (56, 18, 44), (36, 12, 30)), ((186, 58, 104), (150, 40, 84), (104, 26, 60))
BONE = ((255, 252, 242), (252, 246, 232), (214, 206, 206))
HORN = [(0, (18, 50, 76)), (.45, (30, 92, 118)), (.8, (48, 160, 160)), (1, (180, 220, 214))]
LIGHT, CLOTH, PINK, RED = (255, 128, 190), ((150, 170, 196), (232, 244, 248), (252, 254, 255)), ((176, 60, 110), (255, 140, 186), (255, 206, 226)), ((150, 16, 74), (232, 44, 112), (255, 132, 170))
P, HEAD_K = A((0, -1.56, 4.62)), 1.36
LOOK, EYES = X.unit((.58, -.81, .02)), A((.45, -.60, .22))
SPINE = [(0, 1.60, 1.80), (0, 1.20, 2.10), (0, .65, 2.60), (0, .10, 3.00), (0, -.45, 3.40), (0, -.90, 3.78), (0, -1.20, 4.20), (0, -1.36, 4.55)]
WIDE = [(.70, .62), (1.06, .94), (1.16, 1.0), (1.06, .90), (1.24, 1.0), (1.04, .88), (.70, .66), (.60, .58)]
JUMP = {"HL": ((.86, 1.00, 2.10), (1.36, -.42, 1.70), (1.34, 1.18, .90), (1.36, .10)), "HR": ((-.86, 1.00, 2.10), (-1.36, -.26, 1.70), (-1.34, 1.34, .90), (-1.36, .26))}
ARMS = {"FL": ((.86, -.72, 3.42), (1.44, -.62, 2.72), (1.34, -1.62, 2.72)), "FR": ((-.86, -.72, 3.42), (-1.46, -.42, 2.62), (-1.22, -1.36, 2.18))}
ROOT = A((.24, -.08, .48))
BEAM = [ROOT + (A(q) - ROOT) * .86 for q in ((.24, -.08, .48), (.70, .02, .94), (1.30, .22, 1.24), (1.76, .16, 1.72), (1.72, -.14, 2.30))]
TINES = [[ROOT + (A(q) - ROOT) * .86 for q in t] for t in (((.44, -.04, .70), (.50, -.54, .86), (.46, -.78, 1.30)), ((1.00, .10, 1.10), (1.10, -.40, 1.30), (1.02, -.64, 1.86)), ((1.62, .18, 1.52), (2.10, .20, 1.62), (2.38, .06, 2.04)))]


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Scarf", "Lid")):
            empty(p)
    H.heads(b, clay, P, HEAD_K, 8, (0, -.30, -.20), 20)
    K.eye_place(b, b.head.at(EYES), LOOK, .36, .20, DEEP[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "hare", COAT, SNOW, None)
    f.form([(-.10, -.31, -.20, .34, .34, .02), (-.80, -.23, -.16, .22, .22, .02), (-1.12, -.21, -.15, .16, .16, .02)], MOUTH)
    j.form([(-.10, -.26, -.20, .30, .30, .02), (-.70, -.275, -.215, .20, .20, .02), (-1.02, -.25, -.195, .13, .13, .02)], MOUTH)
    # a dark front runs from the nose over the brow to the nape; a hare's nose, broad above and narrow below
    clay.tube("Head", [f.at(p) for p in ((0, .40, .53), (0, .0, .63), (0, -.44, .575), (0, -.80, .405), (0, -1.10, .27))], [(.20, .03), (.30, .05), (.20, .06), (.13, .05), (.08, .03)], f.R @ A((0, 0, 1.0)), STORM)
    f.form([(-1.14, .10, .245, .10, .13, .03), (-1.27, .01, .235, .07, .155, .04), (-1.34, .02, .18, .05, .12, .03)], ROSE)
    f.add((.080, -1.365, .125), (.026, .025, .026), (0, 30, 12), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, MINT, DEEP, PIT, fall=-18, slant=-17, s=1.04)
    K.brow(f, STORM, ((.06, -.92, .38), (.20, -.76, .47), (.48, -.50, .62), (.80, -.10, .74)), .140, .105)
    # chisel teeth, a few pegs behind them
    for q, z, long, part in ((f, -.12, .44, "HeadFace"), (j, -.24, -.30, "JawFace")):
        clay.lock(part, [q.at((.085, -1.20 if q is f else -1.04, z)), q.at((.085, -1.24 if q is f else -1.07, z - long * .5)), q.at((.080, -1.23 if q is f else -1.06, z - long))], (0, -1, 0), .105, .085, (BONE,), slim=(1, .96), twin=True)
    H.teeth(clay, f, ((.27, -.92, .15), (.33, -.70, .14)), -.17, .080, "HeadFace", BONE)
    H.teeth(clay, j, ((.21, -.82, -.13),), -.27, .070, "JawFace", BONE)
    # ears like blades, laid back; antlers in closed pieces whose points burn
    a, z = A((.34, .16, .36)), A((1.88, 2.50, .42))
    n = f.R @ X.unit((-.15, -.45, 1.0))
    line = [f.at(p) for p in ((.30, .08, .34), (.74, .80, .48), (1.26, 1.55, .48), (1.62, 2.08, .46), (1.88, 2.50, .42))]
    clay.tube("EarL", line, [(w * HEAD_K, t * HEAD_K) for w, t in ((.20, .09), (.36, .10), (.42, .09), (.30, .08), (.05, .03))], n, [COAT, MINT, STORM, STORM], twin=True)
    clay.tube("EarL", [q + n * .125 for q in (line[0] * .4 + line[1] * .6, line[1] * .3 + line[2] * .7, line[2] * .4 + line[3] * .6, line[3])], [(.20, .04), (.34, .05), (.28, .05), (.08, .03)], n, ROSE, twin=True)
    for path, r, m in ((BEAM, .20, 5), *((t, .135, 3) for t in TINES)):
        far = [np.linalg.norm(q - ROOT) for q in F.curve(path, m)]
        H.branch(clay, "Head", [f.at(q) for q in path], r * HEAD_K, lambda t: H.fade(HORN, far[min(int(t * m), m - 1)] / 2.4), (1, .84, .66, .46), m=m)       # noqa: B023
        q, d = path[-1], X.unit(path[-1] - path[-2])
        clay.tube("HeadGlow", [f.at(q + d * k) for k in (-.38, -.20, .09)], [(r * k * HEAD_K,) * 2 for k in (.80, .74, .10)], (0, 1, 0), SNOW, twin=True)


def body(b, clay):
    H.trunk(clay, SPINE, WIDE, (-1.28, -1.02, -.68, -.25, .25, .75, 1.20, 1.50), (STORM, STORM, COAT, COAT, SNOW, SNOW))
    # the mass of the shoulders; the white breast in shaggy rows
    clay.tube("Body", [(.40, -.60, 4.06), (.74, -.78, 3.78), (.92, -.80, 3.36), (.86, -.74, 2.98)], [(.20, .10), (.44, .28), (.46, .28), (.20, .10)], (1, -.2, .3), COAT, twin=True)
    clay.tube("Body", [(0, -1.10, 3.90), (0, -1.32, 3.30), (0, -1.10, 2.62), (0, -.62, 2.14)], [(.46, .14), (.82, .28), (.72, .28), (.36, .12)], (0, -1, .3), SNOW)
    for z, y, n, gap, long in ((2.72, -1.24, 3, .46, .86), (3.12, -1.48, 4, .42, .84), (3.52, -1.46, 3, .46, .86)):
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            o = A((x * .5, -1, .15))
            q = A((x, y + abs(x) * .22, z))
            clay.lock("Body", [q, q + (x * .10, -.16, -.24 * long), q + (x * .06, -.14, -.64 * long), q + (-x * .06, .02, -1.0 * long)], o, gap * .50, .10, (SNOW, SNOW, FUR(.70)), slim=(1, .94, .50))
    H.brush(clay, "Tail", [(0, 1.40, 1.95), (0, 1.90, 2.08), (0, 2.18, 2.44), (0, 2.22, 2.84)], (.22, .32, .32, .16), .72, ((SNOW, SNOW, SNOW),), wide=.26, n=6, rounds=3, thick=.09)


def legs(b, clay):
    for tag, (h, k, c, foot) in JUMP.items():
        s = 1 if tag[1] == "L" else -1
        H.jumper(clay, tag, h, k, c, (foot[0], foot[1] + .06, .30), ((.80, 1.20), .68, .42), (MINT, COAT))
        H.webfoot(clay, "Shin" + tag, foot[0], foot[1] - .02, 1.14, 1.95, .50, (STORM, STORM), BONE, spread=16, turn=3 * s, claws=1.15)
        clay.lock("Shin" + tag, [(c[0], c[1] + .26, c[2] + .10), (c[0], c[1] + .78, c[2] + .28), (c[0], c[1] + 1.08, c[2] + .70)], (1, 0, 0), .16, .22, (DEEP,), slim=(1, .64))       # a blade of horn at the heel
        for z0, y0, long in ((2.62, .92, 1.10), (2.06, 1.02, .90)):      # gusts of wind over the thigh
            p = [H.hit(clay, "Leg" + tag, (0, y0 - long * t, z0 + float(np.interp(t, (0, .3, .65, 1), (0, .12, .02, -.22)))), (s, 0, .1)) + (.04 * s, 0, 0) for t in np.linspace(0, 1, 8)]
            clay.tube("Leg" + tag, p, [(.14 * q, .09 * q) for q in (.3, .8, 1, 1, 1, .9, .6, .2)], (s, 0, .1), SNOW)
    for tag, places in ARMS.items():
        s, (h, e, w) = 1 if tag[1] == "L" else -1, (A(q, float) for q in places)
        H.boxarm(clay, "Leg" + tag, "Shin" + tag, h, e, w, (.46, .31, .27), (MINT, COAT, STORM), .30, BONE)
        d = X.unit(w - e)
        clay.lock("Shin" + tag, [e - d * .10, e - d * .52 + (0, .04, .08), e - d * .92 + (0, .10, .26)], (0, 0, 1), .16, .16, (DEEP,), slim=(1, .60))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .036)
    # ---- the scarf tied round the neck with its clasp; its two ends fly behind (the part Scarf is the carved one)
    scarf, at = H.band(clay, ("Body",), (0, -1.16, 4.16), (0, -.42, .90), .40, (RED[1], RED[0], RED[2]), .12, .04, near=1.1)
    p, out = at((0, -1, -.45))
    put("Body", scarf, *X.jewel(p + out * .05, out, .20, LIGHT, "gold", 8))
    # ---- the wraps of a boxer round both forearms, one end loose in the wind
    for tag, (h, e, w) in ARMS.items():
        s, e, w = 1 if tag[1] == "L" else -1, A(e, float), A(w, float)
        d = w - e
        for t in (.30, .64):
            wrap, at = H.band(clay, ("Shin" + tag,), e + d * t, d, .26, (CLOTH[1], PINK[1], PINK[2]), .05, .04, near=.6)
            put("Shin" + tag, wrap)
        o, out = at((s, 0, 0))
        put("Shin" + tag, X.beam(o, o + (.06 * s, .40, -.16), out, (0, .4, 1), .07, .20, CLOTH[1]), X.beam(o + (.06 * s, .36, -.14), o + (.04 * s, .74, -.42), out, (0, .4, 1), .07, .18, CLOTH[1]))
        for q, r in ((.34, .34), (.52, .29)):               # two rings of gold in each ear
            p = f.at((A((.34, .16, .36)) + (A((1.88, 2.50, .42)) - (.34, .16, .36)) * q + (.32, -.21, .06)) * A((s, 1, 1)))
            put("Ear" + tag[1], X.link(p, (.3 * s, 0, 1), (.55 * s, .83, 0), r * 1.3, r * 1.3, .05, "gold"))


if __name__ == "__main__":
    H.main(sys.modules[__name__])
