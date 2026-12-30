"""DustArmadillo, version B "all blocks": the crater crusher. Its shell is one closed piece: a shield of sand in front, four rings of clay and a shield behind, each swells to its hind edge
and lies over the next. A ram for a forehead in one piece, horns, picks for claws, a crest of bone along the back, a morning star at the end of the tail. Finely cut are only its things:
the craters with their light, the broken spear, plates on the legs, the iron band of the club.
    python tools/art/turn.py tools/art/beasts_form/B/DustArmadillo.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "DustArmadillo", "slit", 1.0, 1.0, 2.4, .14
FACE = 5.0
CLOSE = [("ShinFL", 4.6, 12, 50), ("Body", 7.0, 8, 90), ("Tail", 5.0, 10, 150), ("Head", 4.4, 6, 90)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (10, 0, 16), "Jaw": (-10, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
SKIN = K.fur((168, 138, 190), (112, 86, 134), (72, 50, 92), (46, 30, 62))
TOP, HIDE, LOW, NIGHT = SKIN(.32), SKIN(), SKIN(-.40), SKIN(-.80)
STONE, BRICK = K.fur((254, 230, 186), (236, 190, 136), (180, 124, 112), (120, 76, 92)), K.fur((222, 172, 150), (182, 126, 122), (130, 84, 100), (92, 58, 80))
SAND, PALE, CLAY = STONE(), STONE(.35), BRICK()
BONE = [H.three(c) for c in ((168, 118, 112), (214, 168, 136), (244, 214, 164), (255, 244, 218))]
TOOTH = ((255, 253, 240), (252, 242, 222), (204, 186, 172))
PIT, GUM = ((34, 20, 48), (28, 16, 40), (20, 12, 30)), ((176, 60, 88), (142, 42, 70), (98, 28, 52))
LIGHT = (110, 236, 255)
IRONSAND = ((128, 80, 92), (232, 184, 128), (255, 232, 190))
P, HEAD_K, HINGE = A((0, -2.45, 2.22)), 1.42, (0, -.32, -.2)
SIGHT, EYES = X.unit((.52, -.85, .12)), A((.43, -.71, .19))
LEGS = {"FL": ((1.12, -1.10, 1.95), (1.52, -1.30, 1.22), (1.55, -1.66, .66), (1.58, -1.98)), "FR": ((-1.12, -1.10, 1.95), (-1.52, -1.10, 1.22), (-1.55, -1.30, .66), (-1.58, -1.52)),
        "HL": ((1.10, 1.30, 1.90), (1.46, .98, 1.18), (1.46, 1.62, .64), (1.50, 1.42)), "HR": ((-1.10, 1.30, 1.90), (-1.46, 1.10, 1.18), (-1.46, 1.86, .64), (-1.50, 1.66))}
MID, LONG, WIDE, TALL, HIGH = .30, 2.25, 1.86, 2.40, 2.45               # the ball of the shell: its middle, half its length, width and height, how high it lies
BANDS = [(-1.66, -1.02, SAND), (-.98, -.46, SAND), *((-.42 + .37 * i, -.09 + .37 * i, CLAY) for i in range(4)), (1.06, 1.60, SAND), (1.64, 2.24, SAND)]
CRATERS = ((30, -1.05, .56), (-38, -.98, .44), (0, 2.02, .40), (72, -1.0, .40), (-80, -1.02, .34), (44, 1.62, .50), (-40, 1.58, .54), (86, 1.55, .36), (-84, 1.6, .38))
TAIL = F.curve([(0, 2.0, 2.05), (.05, 2.85, 1.50), (.38, 3.62, 1.52), (.72, 4.10, 2.20), (.80, 4.12, 3.00)], 7)
CLUB = A(TAIL[-1]) + (0, 0, .30)


def ball(a, y, grow=0.0):
    """a point of the shell at a degrees from the top, and the way out of it"""
    r, t = math.sqrt(max(.02, 1 - ((y - MID) / LONG) ** 2)), math.radians(a)
    p = A((WIDE * r * math.sin(t), y, HIGH + TALL * r * math.cos(t)))
    n = X.unit((p[0] / WIDE ** 2, (y - MID) / LONG ** 2, (p[2] - HIGH) / TALL ** 2))
    return p + n * grow, n


def prepare(b, clay):
    H.clear(b, whole=("Stones",))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 10, HINGE, 20)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .36, .20, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, HIDE)
    size = dict(wide=1.18, long=.86)
    K.skull(f, HIDE, **size)
    K.cheeks(f, HIDE, wide=1.10, long=.92)
    K.lips(f, TOP, **size)
    for m in clay.forms:                                    # the dark line of the mouth begins behind the fangs: across the front it looked like a moustache
        if m.get("maker") == "lipline":
            m["rings"], m["tones"] = m["rings"][3:], m["tones"][3:]
    K.jaw(j, HIDE, **size)
    one((0, -.78, -.120), (.24, .46, .02), (0, 0, 0), GUM, bev=0)
    j.add((0, -.72, -.228), (.21, .40, .02), tone=GUM, bev=0)
    # the ram: one plate of stone from the nape to the bridge of the nose, a smaller one along the nose
    f.form([(.74, .38, .60, .40, .26, .09), (.34, .42, .90, .66, .40, .15), (-.16, .42, .98, .68, .38, .15), (-.58, .36, .80, .52, .28, .11), (-.98, .24, .52, .24, .13, .06)], SAND)
    f.form([(-.86, .14, .40, .16, .10, .04), (-1.22, .10, .335, .19, .12, .05), (-1.45, .06, .265, .165, .11, .05), (-1.51, .09, .22, .12, .08, .03)], SAND)
    two((.085, -1.450, .015), (.040, .035, .036), (0, 0, 0), PIT, bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, HIDE, NIGHT, PIT, fall=-17, slant=-16, s=1.0)
    H.horn(f, ((0, -.84, .44), (0, -1.12, .74), (0, -1.22, 1.06), (0, -1.12, 1.44)), (1, 0, 0), .235, BONE, twin=False, slim=(1, .84, .56, .06))
    H.horn(f, ((.36, .26, .66), (.62, .74, .98), (.74, 1.10, 1.22), (.76, 1.40, 1.52)), (0, 0, 1), .200, BONE, slim=(1, .84, .54, .06))
    H.horn(f, ((.56, .12, .46), (.98, .40, .58), (1.22, .72, .68), (1.36, 1.02, .86)), (0, 0, 1), .165, BONE, slim=(1, .84, .54, .06))
    H.horn(f, ((.215, -1.27, -.10), (.235, -1.33, -.25), (.225, -1.28, -.43)), (0, -1, 0), .078, (TOOTH,), "HeadFace", slim=(1, .76, .12), n=4)
    H.horn(j, ((.13, -1.16, -.32), (.135, -1.22, -.20), (.13, -1.18, -.08)), (0, -1, 0), .062, (TOOTH,), "JawFace", slim=(1, .76, .12), n=4)
    H.teeth(f, "HeadFace", (.32, -1.12, -.17), (.42, -.62, -.25), 5, .19, .052, TOOTH)
    H.teeth(j, "JawFace", (.25, -1.02, -.25), (.33, -.56, -.25), 4, .17, .048, TOOTH, up=1)
    clay.tube("EarL", [f.at(p) for p in ((.50, .16, .40), (.86, .34, .66), (1.10, .60, .98), (1.34, .74, 1.30))], [(.10 * HEAD_K, .05 * HEAD_K), (.17 * HEAD_K, .055 * HEAD_K), (.13 * HEAD_K, .045 * HEAD_K), (.02 * HEAD_K, .02 * HEAD_K)],
              f.R @ A((.3, -1, .3)), [HIDE, HIDE, TOP], twin=True)


def shell(clay):
    for y0, y1, tone in BANDS:
        for y, k in ((y0, .97), (y1, 1.045)):
            r = math.sqrt(max(.02, 1 - ((y - MID) / LONG) ** 2))
            clay.ring("Body", (0, y, HIGH), WIDE * r * k, TALL * r * k, .22, (tone, tone, tone, tone, tone, LOW, NIGHT, NIGHT), n=14)
    clay.tube("Body", [(0, 2.10, 2.40), (0, 2.42, 2.30), (0, 2.62, 2.20)], [(1.05, 1.10), (.80, .85), (.46, .50)], (0, 0, 1), CLAY)       # it closes the ball round the tail
    H.line(clay, [("Body", 0, 3)], [(0, -1.1, 2.50), (0, -1.75, 2.36), (0, -2.25, 2.24), (0, -2.65, 2.16)], (1.10, 1.02, .90, .78), [H.round8(TOP, HIDE, LOW)] * 3)
    # the crest of bone: large and small by turns along the back, a lower row on each flank
    for a, y0, y1, n, big, wide in ((0, -1.20, 1.80, 7, 1.35, .27), (42, -.40, 1.12, 4, .85, .25)):
        for i in range(n):
            y = y0 + (y1 - y0) * i / (n - 1)
            p, o = ball(a, y, .06)
            long = big * (1, .70)[i % 2] * (1 - .25 * abs(2 * i / (n - 1) - .8))
            t = X.unit(A((0, 1.0, 0)) - o * o[1])
            q = [p - o * .14, p + o * long * .36 + t * long * .04, p + o * long * .72 + t * long * .20, p + o * long + t * long * .46]
            clay.tube("Body", q, [(long * wide * w, .13 * h) for w, h in ((1, 1), (.88, .9), (.54, .7), (.05, .3))], np.cross(o, t), BONE[1:], twin=a > 0, cut=.5)


def tail(clay):
    p, s, tone = [], [], []
    for i in range(6):                                      # rings of plates in one piece: each swells to its end, skin between them
        a, z, w = A(TAIL[i]), A(TAIL[i + 1]), .60 - .055 * i
        for t, k in ((.02, .74), (.80, 1.0), (.90, .74)):
            p.append(a + (z - a) * t)
            s.append((w * k, w * k))
        tone += [SAND, SAND, HIDE]
    clay.tube("Tail", [*p, A(TAIL[7])], [*s, (.22, .22)], (1, 0, 0), tone)
    clay.add("Tail", CLUB, (.50, .50, .48), (0, 0, 12), SAND, bev=.14)
    for i in range(11):
        z = 1 - 2 * (i + .5) / 11
        d = A((math.cos(i * 2.4) * math.sqrt(1 - z * z), math.sin(i * 2.4) * math.sqrt(1 - z * z), z))
        if z > -.75:
            long = (.80, .56, .68)[i % 3]
            clay.tube("Tail", [CLUB + d * .30, CLUB + d * (.44 + .30 * long), CLUB + d * (.40 + long)], [(.16, .16), (.13, .13), (.015, .015)], (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0), BONE[2:], n=4)


def sculpt(b, clay):
    head(b, clay)
    shell(clay)
    tail(clay)
    for tag, (h, k, w, (x, y)) in LEGS.items():
        front = tag[0] == "F"
        clay.leg(tag, h, k, w, (x, y), (TOP, HIDE, HIDE, LOW, (HIDE, LOW)), s=1.30 if front else 1.24, tuft=False)
        if front:                                           # three picks to break the ground with
            clay.tube("Shin" + tag, [(x, y + .42, .22), (x, y + .02, .34), (x, y - .40, .30), (x, y - .66, .24)], [(.34, .20), (.50, .28), (.54, .26), (.44, .16)], (0, 0, 1), HIDE)
            for q in (-1, 0, 1):
                clay.tube("Shin" + tag, [(x + q * .36, y - .46, .32), (x + q * .42, y - 1.00, .62), (x + q * .46, y - 1.48, .44), (x + q * .46, y - 1.78, .02)], [(.17, .15), (.17, .15), (.11, .10), (.015, .015)], (0, 0, 1), BONE[1:])
        else:
            clay.paw("Shin" + tag, x, y, (-.27, 0, .27), .135, HIDE, BONE[2], wide=.44, hook=1.5)


def gear(b, clay):
    from beasts import _gear as G, _moon
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .038)
    rim = lambda c, n: F.ramp([(0, (150, 96, 100)), (.55, (236, 190, 136)), (1, (255, 232, 190))], np.clip(.55 + .5 * n[:, 2], 0, 1))        # noqa: E731
    for a, y, r in CRATERS:                                 # each lies on the highest place under it
        p, n = ball(a, y)
        g = max((clay.hit("Body", p + d * r * .7, n) - p) @ n for d in (A((0, 0, 0)), np.cross(n, (0, 1.0, 0)), -np.cross(n, (0, 1.0, 0)), A((0, 1.0, 0)) - n * n[1], n * n[1] - A((0, 1.0, 0))))
        rock, floor = _moon.crater(p + n * (g + .02), n, r, .14)
        b.solid("Body", [rock], rim)
        b.solid("BodyGlow", [floor], LIGHT)
    rock, floor = _moon.crater((0, -.02, .985), (0, -.12, 1), .30, .10)
    put_ = lambda q: ((q[0] @ f.R.T) * HEAD_K + P, q[1])                                                       # noqa: E731
    b.solid("Head", [put_(rock)], rim)
    b.solid("HeadGlow", [put_(floor)], LIGHT)
    p, n = ball(-24, .62, .16)                              # a spear that broke in its shell long ago
    put("Body", G.spear(p, -n + (.25, -.45, 0), 2.0, wrap=(70, 120, 210)))
    for tag, (h, k, w, _) in LEGS.items():                  # plates that overlap down the legs, one on each shin
        s, h, k, w = 1 if tag[1] == "L" else -1, A(h), A(k), A(w)
        m = h * .45 + k * .55
        q = max((clay.hit("Leg" + tag, m + (0, e, d), (s, 0, 0)) for d in (-.25, .1, .4) for e in (-.25, 0, .25)), key=lambda v: v[0] * s)
        put("Leg" + tag, X.lames((q[0] + .04 * s, m[1], m[2] + .52), (s, 0, .10), (0, 0, -1), .44, .46, 3, IRONSAND, .08))
        o = k * .42 + w * .58
        d = X.unit(w - k)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        put("Shin" + tag, X.plate(clay.hit("Shin" + tag, o, n) - d * .26 + n * .04, n, d, .28, .50, ((92, 56, 80), (170, 112, 112), (226, 172, 150)), .07, .12, rivets=False))
    put("Tail", X.cuff(CLUB + (-.50, -.50, -.10), CLUB + (.50, .50, .10), "iron", "iron", .06, .035, stitches=False, buckle=False, rivets=False))
    rock, floor = _moon.crater(CLUB + (.10, .54, .14), (.2, 1, .2), .28, .10)
    b.solid("Tail", [rock], rim)
    b.solid("TailGlow", [floor], LIGHT)
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
