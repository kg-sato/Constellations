"""FrozenHydra, version B "all blocks": three heads out of one glacier. A heavy saurian of midnight ice; every neck, the tail and the trunk one closed piece, dark above and pale below, with
splinters of ice along their ridges. The three heads are built alike round the middle and then set on their necks: the king with a crown of blades, the left one with a frill, the right one
with a broken horn. Finely cut are only its things: the silver collars they tore loose, the hunter's spear, the crystals on its back, windows of mint light.
    python tools/art/turn.py tools/art/beasts_form/B/FrozenHydra.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "FrozenHydra", "slit", 1.0, 1.0, 3.6, .07
FACE = 5.4
CLOSE = [("HeadL", 4.6, 6, 30), ("HeadR", 4.6, 6, -30), ("Body", 7.0, 10, 90), ("ShinFL", 4.6, 12, 50), ("Tail2", 5.0, 14, 120)]
POSE = {"LegFL": (20, 0, 0), "ShinFL": (-14, 0, 0), "LegFR": (-20, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (14, 0, 0), "LegHR": (20, 0, 0), "Neck": (8, 0, 10), "NeckL": (6, 0, 12), "NeckR": (-6, 0, -10), "Head": (8, 0, 12),
        "HeadL": (8, 0, 10), "HeadR": (-6, 0, -10), "Jaw": (-12, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 14)}
SHADE = .75
SKIN = K.fur((150, 206, 250), (62, 116, 212), (32, 60, 144), (20, 30, 80))
TOP, HIDE, LOW, NIGHT = SKIN(.40), SKIN(-.06), SKIN(-.46), SKIN(-.90)
BELLY = ((226, 244, 255), (182, 222, 252), (126, 172, 226))
GLASS = [H.three(c) for c in ((40, 88, 190), (74, 142, 230), (124, 194, 248), (196, 232, 255), (246, 252, 255))]
BONE = ((255, 255, 255), (236, 246, 255), (180, 204, 236))
PIT, GUM = ((18, 18, 48), (14, 14, 38), (10, 10, 28)), ((132, 44, 128), (100, 30, 98), (68, 20, 68))
LIGHT, SHINE = (140, 255, 222), ((140, 255, 222),) * 3
SILVER = ((120, 136, 182), (232, 242, 255), (176, 194, 230))
HINGE, SIGHT, EYES = (0, -.30, -.20), X.unit((.53, -.84, .14)), A((.42, -.73, .22))
# the heads: part, its place, size, turn, lean, how far the jaw hangs open
HEADS = {"": ((0, -2.50, 7.95), 1.42, 0, 12, 26), "L": ((2.80, -3.35, 6.25), 1.14, 14, 8, 30), "R": ((-2.70, -4.25, 4.85), 1.14, -12, 4, 18)}
NECKS = {"Neck": ([(0, -1.35, 3.70), (0, -2.15, 4.65), (0, -1.75, 5.85), (0, -1.65, 7.00), (0, -2.35, 7.75)], .88, .54), "NeckL": ([(.95, -1.20, 3.60), (2.00, -1.95, 4.05), (2.45, -1.95, 5.05), (2.55, -2.35, 5.85), (2.75, -3.15, 6.15)], .74, .46),
         "NeckR": ([(-.95, -1.20, 3.60), (-2.10, -2.10, 3.60), (-2.75, -2.85, 4.05), (-2.75, -3.30, 4.75), (-2.70, -4.05, 4.80)], .74, .46)}
LEGS = {"FL": ((1.42, -1.25, 2.95), (1.82, -1.05, 1.78), (1.78, -1.55, .84), (1.80, -1.95)), "FR": ((-1.42, -1.25, 2.95), (-1.82, -.75, 1.78), (-1.78, -1.0, .84), (-1.80, -1.30)),
        "HL": ((1.22, 1.45, 2.75), (1.62, 1.05, 1.66), (1.56, 1.98, .92), (1.60, 1.72)), "HR": ((-1.22, 1.45, 2.75), (-1.62, .85, 1.66), (-1.56, 1.68, .92), (-1.60, 1.36))}
BACK = [(0, 2.40, 2.56), (0, 1.90, 2.68), (0, 1.20, 2.84), (0, .40, 2.90), (0, -.60, 2.96), (0, -1.35, 3.10), (0, -1.90, 3.30)]
ROUND = [(.86, .74, .70), (1.14, .86, .86), (1.40, 1.00, 1.00), (1.60, 1.12, 1.16), (1.74, 1.22, 1.30), (1.66, 1.20, 1.24), (1.22, 1.00, 1.00)]
TAIL, THICK = F.curve([(0, 2.05, 2.62), (0, 3.20, 2.05), (.30, 4.30, 1.45), (1.05, 5.30, 1.20), (2.00, 5.85, 1.45), (2.65, 5.85, 2.05)], 14), np.linspace(.76, .22, 15)


def prepare(b, clay):
    every = lambda m, c: True                                                                                   # noqa: E731
    H.clear(b, keep={"Body": every, "BodyGlow": lambda m, c: m[2] > 3.8, "Tail": every, "Tail2": every}, whole=("Tail2Glow",))
    b.heads_ = {}
    for tag, (at, k, yaw, tilt, gape) in HEADS.items():     # each one in a clay of its own, round the middle
        small = K.Clay(clay.middle, clay.rise)
        f, j = H.frames(b, small, (0, 0, 0), k, tilt, HINGE, gape)
        b.heads_[tag] = small, f, j, K.turn((0, 0, yaw)), A(at, float)
    _, f, _, R, at = b.heads_[""]
    K.eye_place(b, f.at(EYES) + at, f.R @ SIGHT, .36, .20, NIGHT[1])
    for tag, n in (("L", "2"), ("R", "3")):                 # lids for the side heads, so that they blink with the middle one
        _, f, _, R, at = b.heads_[tag]
        for s, side in ((1, "L"), (-1, "R")):
            q, m, name = R @ (f.R @ SIGHT * (s, 1, 1)), R @ (f.at(EYES) * (s, 1, 1)) + at, "Lid" + side + n
            r = X.unit(np.cross((0, 0, 1.0), q))
            b.part(name, "Head" + tag, "lid", "follow")
            b.put(name, F.Skin([A([m + r * math.cos(t) * .30 + np.cross(q, r) * math.sin(t) * .17 for t in np.arange(10) * math.pi / 5])], [A(NIGHT[1], float)]), studs=False)
            p = b.pet.parts[name]
            p.offs, p.way, p.pivot = [tuple(q)] * len(p.verts), (q, m), None


# ------------------------------------------------------------------------------------------------ the animal

def king(f):
    """a crown of cut ice: one tall blade, two pairs that open like a hand, a pair of horns below"""
    for x, y, lean, long, w in ((0, -.10, 0, 1.75, .20), (.30, .04, .34, 1.45, .17), (.46, .20, .80, 1.05, .14)):
        d = X.unit((lean, .42, 1.0))
        p = A((x, y, .40))
        H.horn(f, [p, p + d * long * .34, p + d * long * .70 + (0, .04, 0), p + d * long + (0, .10, 0)], (0, -1, .4), w, GLASS[1:], twin=x > 0, slim=(.84, 1, .62, .06))
    H.horn(f, ((.42, .18, .12), (1.00, .50, .24), (1.32, .90, .62), (1.30, 1.20, 1.24)), (0, 0, 1), .185, GLASS[1:], slim=(1, .86, .54, .05))
    f.add((0, -.60, .560), (.085, .07, .085), (-28, 0, 0), SHINE, twin=False, part="HeadGlow", bev=0)


def frill(f):
    """a frill of ice that stands round the back of its head, a horn on the nose"""
    for x, z, long in ((.30, .42, 1.55), (.50, .14, 1.22), (.46, -.18, .98)):
        d = X.unit((x * 1.9, .62, (z - .08) * 2.0))
        p = A((x * .8, .16, z * .9))
        f.clay.tube(f.part, [f.at(p + d * long * t) for t in (0, .36, .72, 1.0)], [(long * w * f.k, .075 * h * f.k) for w, h in ((.13, 1.2), (.22, 1.0), (.15, .8), (.012, .3))], f.R @ X.unit((0, -1, .3)), GLASS[1:], twin=True)
    H.horn(f, ((0, -1.34, .22), (0, -1.50, .58), (0, -1.40, .98)), (1, 0, 0), .125, GLASS[2:], twin=False, slim=(1, .72, .06))


def broken(f):
    """two horns swept back, the left one snapped off"""
    path = F.curve([(.36, .06, .38), (.76, .58, .74), (.98, 1.24, .84), (.94, 1.84, 1.20)], 5)
    for s, m in ((1, 3), (-1, 6)):
        p, slim = path[:m] * A((s, 1, 1)), (1, .92, .80, .62, .38, .05)[:m]
        H.horn(f, p, (0, 0, 1), .205, [*GLASS[1:m], GLASS[-1]] if m == 3 else GLASS, twin=False, slim=slim)
    for i in range(3):
        p, d = A((0, -.02 + .26 * i, .54 - .05 * i)), X.unit((0, .9, .8 - .1 * i))
        f.clay.tube(f.part, [f.at(p + d * (.80, .62, .74)[i] * t) for t in (-.12, .4, 1.0)], [(.15 * f.k, .06 * f.k), (.13 * f.k, .05 * f.k), (.01, .01)], f.R @ A((1, 0, 0)), GLASS[2:])


def head(small, f, j, crown, s):
    size = dict(wide=1.14, long=1.02)
    K.skull(f, HIDE, **size)
    K.cheeks(f, HIDE, wide=1.03)
    K.lips(f, TOP, gum=GUM, **size)
    K.jaw(j, HIDE, **size)
    f.add((0, -.94, -.150), (.23, .62, .02), tone=GUM, twin=False, bev=0)
    j.add((0, -.82, -.228), (.20, .48, .02), tone=GUM, bev=0)
    j.add((0, -.66, -.180), (.145, .38, .035), (-3, 0, 0), SHINE, part="JawGlow", bev=0)
    j.add((0, -1.12, -.185), (.105, .16, .030), (7, 0, 0), SHINE, part="JawGlow", bev=0)
    f.add((.090, -1.705, .10), (.042, .03, .036), (0, 0, 0), PIT, twin=True, bev=0)
    K.eye_blocks(K.eye_frame(small, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, TOP, NIGHT, PIT, fall=-17, slant=-16, s=s)
    K.brow(f, TOP, ((.03, -1.06, .32), (.21, -.88, .435), (.48, -.55, .575), (.74, -.12, .67)), .125, .085)
    H.horn(f, ((.20, -1.56, -.03), (.215, -1.62, -.30), (.205, -1.55, -.56)), (0, -1, 0), .076, (BONE,), "HeadFace", slim=(1, .78, .10), n=4)
    H.horn(j, ((.145, -1.42, -.32), (.155, -1.48, -.05), (.15, -1.41, .15)), (0, -1, 0), .068, (BONE,), "JawFace", slim=(1, .78, .10), n=4)
    H.teeth(f, "HeadFace", (.27, -1.36, -.11), (.41, -.70, -.19), 4, .22, .056, BONE)
    H.teeth(j, "JawFace", (.21, -1.22, -.25), (.31, -.66, -.25), 4, .17, .050, BONE, up=1)
    for x, y, long in ((0, -1.30, .62), (.13, -1.00, .46)):    # a beard of icicles
        H.horn(j, ((x, y, -.38), (x, y + .02, -.38 - long * .5), (x, y + .10, -.38 - long)), (0, -1, 0), .095, GLASS[2:], twin=x > 0, slim=(1, .74, .06), n=4)
    crown(f)


def sculpt(b, clay):
    for tag, crown, s in (("", king, 1.0), ("L", frill, .84), ("R", broken, .84)):
        small, f, j, R, at = b.heads_[tag]
        head(small, f, j, crown, s)
        H.moved(clay, small, R, at, {p + q: p + tag + q for p in ("Head", "Jaw") for q in ("", "Face", "Glow")})
    H.barrel(clay, BACK, ROUND, (TOP, TOP, HIDE, HIDE, LOW, LOW))
    clay.tube("Body", [(.62, -1.70, 3.95), (1.06, -1.40, 3.88), (1.20, -.80, 3.62), (1.05, -.20, 3.36)], [(.30, .12), (.56, .28), (.52, .26), (.26, .10)], (.6, -.1, 1), HIDE, twin=True)      # shoulders that carry the side necks
    clay.tube("Body", [(0, -1.86, 3.60), (0, -2.02, 3.00), (0, -1.80, 2.36), (0, -1.30, 1.94)], [(.66, .20), (.92, .30), (.84, .28), (.60, .14)], (0, -1, 0), BELLY)       # the breast
    for name, (path, r0, r1) in NECKS.items():
        c, r = F.curve(path, 9), np.linspace(r0, r1, 10)
        up = (0, 1, .3) if name == "Neck" else (0, .5, 1)
        for i, (m, d, u, x, q) in enumerate(H.line(clay, [(name, 0, 9)], c, r, [H.round8(TOP, HIDE, BELLY)] * 9, up=up)):
            if i and i % 2 == 0:                            # splinters of ice along the ridge
                w = X.unit(u + d * -.55)
                H.crystal(clay, name, m + u * q * .70, m + u * q * .70 + w * (1.05 - .05 * i), .19, (GLASS[1], GLASS[2], GLASS[4]), twin=False)
    H.line(clay, [("Tail", 0, 8), ("Tail2", 8, 14)], TAIL, THICK, [H.round8(TOP, HIDE, BELLY)] * 14)
    for tag, (h, k, w, (x, y)) in LEGS.items():
        front = tag[0] == "F"
        clay.leg(tag, h, k, w, (x, y), (TOP, HIDE, HIDE, LOW, (LOW, NIGHT)), s=1.52 if front else 1.46, tuft=False)
        clay.paw("Shin" + tag, x, y, (-.42, -.14, .14, .42), .130, LOW, BONE, wide=.55, long=1.12, high=1.1, hook=2.4)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    _, f, _, _, at = b.heads_[""]
    K.spark(b, f.at(EYES) + at, f.R @ SIGHT, .038)
    for tag in "LR":
        _, f, _, R, at = b.heads_[tag]
        H.eyeline(b, f, EYES, SIGHT, .30, .17, LIGHT, "Head" + tag + "Glow", R, at)
    for (x, y, z), out, r, long, seed in (((1, -.20, 3.05), (1, 0, 0), .34, 1.3, 5), ((1, .55, 2.80), (1, 0, 0), .24, 1.2, 6), ((-1, -.05, 3.00), (-1, 0, 0), .34, 1.4, 7), ((-1, .62, 2.76), (-1, 0, 0), .22, 1.2, 8)):
        frame, light = X.panel(clay.hit("Body", (0, y, z), out), out, r, LIGHT, ((30, 58, 142), (48, 108, 210), (118, 190, 246)), ((118, 190, 246), (198, 234, 255), (240, 250, 255)), seed, long=long)       # windows of mint light in the flank
        put("Body", frame)
        put("BodyGlow", light)
    for name, (path, r0, r1) in NECKS.items():              # the silver that they tore loose
        c, r = F.curve(path, 9), np.linspace(r0, r1, 10)
        k = 3 if name == "Neck" else 5
        d = X.unit(c[k + 1] - c[k - 1])
        u = X.unit(A((0, -1.0, 0)) + d * d[1])
        put(name, K.sleeve(c[k] - d * .24, c[k] + d * .24, u, r[k] * 1.0, r[k] * 1.0, (SILVER[0], SILVER[1], SILVER[2], SILVER[1], SILVER[0], SILVER[0]), ((0, -.06), (0, .09), (.22, .14), (.78, .14), (1, .09), (1, -.06))))
        if name != "Neck":
            s = 1 if name == "NeckL" else -1
            x = X.unit(np.cross(d, u))
            lock = lambda o, q: X.square(c[k] + u * (r[k] + .10 + o), x, d, .20 * q, .26 * q, .06)               # noqa: E731, B023
            p = c[k] + u * (r[k] + .20) - d * .20
            put(name, X.rings([lock(-.05, 1), lock(.12, 1), lock(.17, .8)], [SILVER[2], SILVER[1]]), X.chain([p, p + (.04 * s, -.10, -.42), p + (.10 * s, -.04, -.90), p + (.04 * s, .0, -1.30)], .52, .36, .075, "silver"))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
