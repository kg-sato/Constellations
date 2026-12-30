"""SunScarab, version B: the first of all creatures. A smooth midnight trunk with a high domed breast, wing cases thrown open in one piece each, wings of broad enamel feathers in three clear
rows with golden edges, diggers' teeth down every shin, a low armoured face with two pairs of golden jaws. Kept as they are: the sun with its shards, hours and lotus. Finely cut are only
its things: the crown of rays, the star and the collar on its breast, the girdles, plates and stones along the limbs, the cuffs under the hands that carry the sun.
    python tools/art/turn.py tools/art/beasts_form/B/SunScarab.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _hair as H, _s16_dawn as D  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SunScarab", "slit", 1.0, 1.0, 4.0, .08
FACE = 6.4
CLOSE = [("ShinFL", 5.4, 12, 50), ("CaseL", 7.0, 30, 145), ("ArmL", 5.0, 8, 60), ("WingL", 8.4, 4, 0), ("Body", 8.0, 40, 180)]
POSE = {"LegFL": (0, 0, 14), "ShinFL": (-10, 0, 0), "LegFR": (0, 0, 12), "LegHL": (0, 0, -12), "ShinHL": (10, 0, 0), "LegHR": (0, 0, -12), "Head": (-10, 0, 0), "Jaw": (-8, 0, 0), "WingL": (0, 0, -20), "WingR": (0, 0, 20),
        "CaseL": (0, -14, 0), "CaseR": (0, 14, 0), "ArmL": (12, 0, 0), "ArmR": (12, 0, 0)}
SHADE = .75
SHELL = K.fur((117, 112, 191), (71, 68, 125), (50, 47, 84), (36, 33, 52))                       # midnight in the game's light: the older tones came out as neon blue
TOP, HIDE, LOW, NIGHT = SHELL(.42), SHELL(), SHELL(-.42), SHELL(-.88)
GOLD, AMBER = ((255, 234, 140), (244, 190, 64), (184, 118, 36)), ((236, 172, 70), (200, 130, 46), (138, 80, 30))
CLAW = (AMBER, GOLD, ((255, 252, 224), (255, 240, 186), (220, 180, 110)))
DARK, ROSE, WHITE = ((92, 88, 156), (68, 64, 120), (48, 44, 82)), ((255, 146, 172), (250, 104, 140), (190, 62, 104)), ((255, 246, 206), (255, 230, 158), (222, 184, 112))
BERRY = ((216, 104, 178), (176, 66, 140), (120, 40, 100))
VIOLET, HONEY, PLUM = ((174, 138, 238), (126, 96, 172), (84, 64, 116)), ((255, 226, 160), (250, 200, 112), (196, 140, 70)), ((160, 74, 150), (116, 44, 110), (74, 26, 74))
PIT, LIGHT, INK = ((30, 20, 58), (22, 14, 46), (14, 8, 32)), (255, 234, 138), (20, 14, 52)
SHINE = (LIGHT,) * 3
MASK = K.fur((255, 250, 206), (255, 232, 142), (232, 176, 74), (170, 106, 44))                     # its face is gold under a crown of night: in midnight on midnight nobody found it
FANG = (AMBER, GOLD, ((255, 252, 236), (255, 244, 214), (222, 196, 150)))                         # golden jaws: the blue ones were lost before its blue legs
PLATE, PINK, CUFF = ((150, 84, 30), (92, 62, 206), (255, 216, 108)), ((150, 84, 30), (244, 92, 132), (255, 216, 108)), ((22, 18, 58), (52, 40, 126), (110, 90, 210))
LEGS = (("F", (1.30, -.10, 3.45), (3.05, -.75, 4.15), (3.75, -1.95, 0)), ("H", (1.20, 1.90, 2.75), (2.95, 2.90, 3.65), (3.75, 4.35, 0)))
ARM = A((1.42, -1.55, 4.55)), A((2.62, -2.30, 6.25)), A((1.42, -1.85, 7.95))
P, HEAD_K, TILT, EYES, LOOK = A((0, -2.45, 5.00)), 1.55, 6, A((.43, -.68, .12)), X.unit((.48, -.87, .08))
EDGE = F.curve([(1.05, .10, 5.05), (2.75, .72, 5.35), (4.45, .72, 6.25), (5.75, .10, 7.80), (6.15, -1.00, 9.85)], 60)     # the arm of its wing
FAR = np.r_[0, np.cumsum(np.linalg.norm(np.diff(EDGE, axis=0), axis=1))]
FAR = FAR / FAR[-1]
edge = lambda t: A([np.interp(t, FAR, EDGE[:, i]) for i in range(3)])                                             # noqa: E731
HOOPS = ((-2.12, 4.98, .88, .58, .22, -4), (-1.70, 5.02, 1.36, .84, .26, -6), (-1.05, 4.92, 1.86, 1.10, .34, -12), (-.32, 4.58, 1.98, 1.18, .38, -25), (.40, 4.02, 1.66, 1.10, .38, -32), (1.10, 3.32, 1.62, 1.14, .40, -28),
         (2.05, 2.78, 1.56, 1.12, .44, -20), (2.98, 2.42, 1.16, .88, .40, -16), (3.62, 2.16, .62, .54, .26, -20))      # y, z, half width, half height, half length, lean


def back(a, y, up=0.0):
    """a place on the trunk: a = degrees from the top to the left side, y along the body"""
    q = [h[0] for h in HOOPS]
    z, rx, rz, lean = (float(np.interp(y, q, [h[i] for h in HOOPS])) for i in (1, 2, 3, 5))
    t = math.radians(a)
    return A((0, y, z)) + K.turn((lean, 0, 0)) @ A((math.sin(t) * (rx + up), 0, math.cos(t) * (rz + up)))


# a wing case, thrown open: u = -100 to 100 across it, t = 0 to 1 along it
CASE = A((.95, .75, 4.75)), A((3.35, 4.35, 5.35))
_d = X.unit(CASE[1] - CASE[0])
_n = X.unit(A((.50, -.42, 1.0)) - _d * (A((.50, -.42, 1.0)) @ _d))
_s = np.cross(_d, _n)


def case(u, t, up=0.0):
    w, u = float(np.interp(t, (0, .16, .38, .62, .84, 1), (.62, 1.06, 1.30, 1.28, .94, .34))), u / 100
    return CASE[0] + (CASE[1] - CASE[0]) * t + _s * u * w + _n * (.62 * (1 - u * u) * w ** .8 + .30 * math.sin(math.pi * t) + up)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Sun", "Shards", "Hours", "Lotus", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .46, .26, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(
    skull=[(.40, -.38, .38, .52, .44, .13), (.06, -.46, .48, .66, .56, .16), (-.34, -.46, .42, .60, .48, .15), (-.64, -.44, .24, .40, .30, .11), (-.90, -.40, .04, .27, .20, .08), (-1.00, -.34, -.06, .19, .14, .05)],
    cheek=[(-.70, (.08, .38), -.44, -.16, .07), (-.32, (.10, .72), -.46, .02, .11), (.06, (.10, .80), -.44, .10, .13), (.32, (.10, .64), -.34, .06, .11)])


def head(b, clay):
    f = b.head
    K.skull(f, MASK(), rows=HEAD["skull"])
    K.cheeks(f, MASK(-.12), rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, MASK()), MASK(), NIGHT, MASK(-.3), PIT, fall=-17, slant=-16, s=1.42)
    K.brow(f, TOP, ((.05, -1.00, .20), (.24, -.88, .38), (.56, -.62, .52), (.90, -.22, .60)), .130, .090)
    f.add((0, -.70, -.475), (.22, .16, .03), tone=SHINE, part="HeadFace", bev=0)                                   # light in the mouth
    # two pairs of golden jaws, teeth inside
    big = [f.at(p) for p in ((.40, -.52, -.26), (.80, -.94, -.38), (.68, -1.36, -.50), (.18, -1.54, -.60))]
    M.prong(clay, "Jaw", big, (0, 0, 1), .19, .24, FANG, 7, (.9, 1, .96, .80, .58, .34, .10), teeth=((.36, .28), (.54, .34), (.72, .24)), twin=True)
    M.prong(clay, "Jaw", [f.at(p) for p in ((.24, -.56, -.36), (.36, -.92, -.58), (.14, -1.08, -.88))], (.5, 0, 1), .15, .17, FANG, 4, (1, .9, .6, .12), twin=True)
    # feelers that end in two golden leaves
    r = [f.at(p) for p in ((.56, -.26, .24), (1.12, -.62, .62), (1.62, -.80, .52))]
    clay.tube("EarL", r, [(.15, .15), (.12, .12), (.13, .13)], (0, 0, 1), HIDE, twin=True)
    for y, z in ((-.35, .45), (-.25, -.25)):
        d = X.unit((1, y, z))
        clay.lock("EarL", [r[2] - d * .06, r[2] + d * .30, r[2] + d * .68], np.cross(d, (0, 1, .2)), .20, .09, CLAW[1:], slim=(1, .8), twin=True)


def trunk(clay):
    for i, (y, z, rx, rz, long, lean) in enumerate(HOOPS):
        clay.ring("Body", (0, y, z), rx, rz, long, (HIDE, HIDE, HIDE, LOW, LOW, NIGHT) if i < 5 else (NIGHT, NIGHT, LOW, LOW, NIGHT, NIGHT), lean)
    clay.tube("Body", [(1.00, -1.62, 5.30), (1.62, -1.05, 5.22), (1.92, -.35, 4.86), (1.55, .30, 4.40)], [(.14, .10), (.52, .34), (.56, .36), (.20, .12)], (.7, 0, 1), TOP, twin=True)       # shoulders of the dome
    # four broad plates of night over the hind back, light and gold between them; golden shields below
    for y in (.72, 1.42, 2.12, 2.80):
        M.sheet(clay, "Body", lambda a, t: back(a, t, .06), (-78, -52, -26, 0, 26, 52, 78), (y, y + .28, y + .56), HIDE, NIGHT, thick=.20, cut=.10)
        M.rail(clay, "Body", lambda a, t: back(a, t, .06), [(a, y + .54) for a in (-76, -48, -16, 16, 48, 76)], .07, .10, GOLD)
        M.rail(clay, "BodyGlow", lambda a, t: back(a, t, .02), [(a, y + .64) for a in (-70, -44, -15, 15, 44, 70)], .06, .06, SHINE)
    for (y, z), w in (((-.86, 3.62), .64), ((-.05, 3.10), .74), ((.80, 2.44), .76), ((1.70, 1.88), .70)):
        clay.lock("Body", [(0, y - .10, z + .02), (0, y + .50, z - .36), (0, y + .86, z - .50)], (0, -.55, -.80), w, .16, (GOLD, AMBER), slim=(1, .84))


def wings(b, clay):
    b.drops = []
    way = lambda t: X.unit([np.interp(t, (0, .3, .6, .85, 1), q) for q in ((.10, .52, .92, 1.0, .78), (.16, .14, .06, -.04, -.10), (-1, -.92, -.55, .10, .85))])      # noqa: E731
    # many slim feathers that run to a point and bend back at their ends: before, eight broad ones with white paddles stood in one flat plane
    for count, long, half, deep, first, last, tones, stops in ((11, (2.6, 3.3, 3.6, 3.3, 2.6), .50, .07, .02, .985, (DARK, BERRY, ROSE, WHITE), (.38, .62, .84)), (9, (1.7, 2.1, 2.3, 2.1, 1.7), .52, .15, .03, .95, (VIOLET, VIOLET, HONEY, GOLD), (.36, .62, .84)),
                                                                (8, (.90, 1.1, 1.15, 1.1, .90), .50, .22, .04, .94, (ROSE, ROSE, WHITE), (.45, .82))):
        for i in range(count):
            t = first + (last - first) * i / (count - 1)
            p, d, g = edge(t), way(t), float(np.interp(t, (0, .25, .5, .75, 1), long))
            across = X.unit(np.cross(d, (0, -1.0, .08))) + A((0, .16, 0))
            up = np.cross(d, X.unit(across))
            up = up if up[1] < 0 else -up
            o, w = p + A((0, .061 * (i % 2) + .0043 * i, 0)), half * float(np.interp(t, (0, .3, 1), (.74, .96, 1.0)))
            bend = lambda q: o + d * g * q + A((0, .16 * g * q ** 2.2, 0))                                       # noqa: E731, B023
            line = [bend(q) for q in (0, *stops, 1.0)]
            size = [(w * q, deep) for q in ((.66, .90, 1.0, .96, .10) if len(stops) == 3 else (.70, 1.0, .94, .12))]
            if count > 8:                                   # the golden frame: a second, a little larger piece in the middle of the first
                clay.tube("WingL", [o + d * .07, *line[1:-1], bend(1 + .16 / g)], [(q + .070, deep * .55) for q, _ in size], up, GOLD, twin=True)
            if count > 10:                                  # a drop of light in the end of every long one, on both sides
                b.drops.append((bend(.74), up, w))
            clay.tube("WingL", line, size, up, list(tones), twin=True)
    ts = (0, .15, .32, .52, .74, .9, 1)
    clay.tube("WingL", [edge(t) for t in ts], [(q, q * 1.35) for q in (.20, .27, .25, .26, .19, .14, .06)], (0, -1, 0), GOLD, twin=True)
    k = edge(.53)
    M.thorn(clay, "WingL", [k + q for q in ((-.02, -.05, .12), (.10, -.22, .62), (-.10, -.55, 1.02))], (1, 0, 0), .19, CLAW[1:], slim=(1, .6), twin=True)
    # the wing cases: one domed piece each
    M.sheet(clay, "CaseL", case, (-100, -55, 0, 55, 100), (0, .16, .38, .62, .84, 1), lambda i, j: TOP if j in (1, 2) else HIDE, PLUM, thick=.18, cut=.14, twin=True)
    for u in (-97, 97):
        M.rail(clay, "CaseL", case, [(u, t) for t in (.02, .16, .38, .62, .84, .98)], .10, .10, GOLD, twin=True)


def limbs(clay):
    tones = (TOP, HIDE, LOW, NIGHT)
    for tag, h, k, f in LEGS:
        away = X.unit((A(k) - A(h)) * (1, 1, 0))
        M.thigh(clay, "Leg" + tag + "L", h, k, .54, tones, twin=True)
        M.shin(clay, "Shin" + tag + "L", h, k, A(f) - away * .10, .48, tones, CLAW, twin=True, spikes=((.24, 1.0), (.46, 1.45), (.70, 1.1)), reach=.66, keel=True)
    s, e, w = ARM
    M.arm(clay, "ArmL", s, e, w, (.52, .44, .34), (HIDE, LOW, HIDE), twin=True)
    d = X.unit(w - e)
    out = X.unit(A((1, -.25, .1)) - d * (A((1, -.25, .1)) @ d))
    for t, l in ((.24, .75), (.46, 1.10), (.70, .80)):
        c = e * (1 - t) + w * t + out * .30 + (0, .12, 0)
        M.thorn(clay, "ArmL", [c, c + (out + d * .35) * l * .5, c + (out * .8 + d * .8) * l * .95], (0, 1, 0), l * .23, CLAW, slim=(1, .6), twin=True)
    for x, y in ((-.55, -.62), (-.30, .62), (-.95, 0)):
        M.thorn(clay, "ArmL", [w - d * .20, w + (x * .45, y * .8, .24), w + (x, y * .62, .58)], (0, .1, 1), .22, CLAW, slim=(1, .66), twin=True)


def sculpt(b, clay):
    head(b, clay)
    trunk(clay)
    wings(b, clay)
    limbs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)

    def light(part, at, out, r, twin=True):
        ring, stone = M.gem(at, out, r, LIGHT)
        for n, s in ((part, ring), (part + "Glow", stone)):
            b.put(n, s, studs=False)
            if twin:
                b.put(K.other(n), X.mirror(s), studs=False)
    # the crown: a toothed shield of rays over the brow, as the carved one has it
    fan = [(math.sin(t) * q * 1.12, math.cos(t) * q) for t, q in zip(np.radians(np.linspace(-108, 108, 17)), [1.02 if i % 2 else (1.72, 1.50, 1.62, 1.55, 1.95)[min(i, 16 - i) // 2] for i in range(17)])]
    crown = H.join([G.plaque(fan + [(.52, -.52), (-.52, -.52)], D.GOLD, (46, 32, 116), .11, .13, .20, .05, .12, (0, .10)),
                    G.place(D.rays((0, 0, 0), (0, -1, 0), .34, 5, .66, [(0, (255, 104, 140)), (.6, (255, 160, 120)), (1, D.HONEY)], .19, (1, .80), -80, 160, thick=.5, shape="scale"), (0, -.24, .02)),
                    G.place(G.jewel(.30, None, D.GOLD, LIGHT, 5), (0, -.36, .02))])
    # it stands behind the brow like the rays of a rising sun; laid flat on the forehead it had looked like a cap with a visor
    a, g = G.split(G.place(crown, f.at((0, .02, .50)), (0, -1.0, .16), (0, .16, 1.0), .88), LIGHT)
    b.put("Head", a, studs=False)
    b.put("HeadGlow", g)
    for x, z in ((.72, .30), (.80, .17)):                   # two small eyes more on each side
        for s in (1, -1):
            b.put("HeadGlow", K.stone(f.at((x * s, -.40, z)), f.R @ A((.75 * s, -.65, .1)), .060, LIGHT, X.tones("gold")), studs=False)
    # the breast: two girdles, a star of rays with a stone, a collar of enamel in two rows
    for y, z, rx, rz, lean, w in ((-.10, 4.44, 1.94, 1.18, -27, .16), (-1.60, 5.01, 1.46, .90, -7, .13)):
        b.put("Body", M.hoop((0, y, z), rx, rz, lean, w, thick=.11), studs=False)
    star = H.join([D.rays((0, 0, 0), (0, -1, 0), .32, 8, .66, D.RAMP, .15, (1, .62), thick=.5, shape="scale"), G.jewel(.36, None, D.GOLD, LIGHT, 8)])
    p, R = M.around(back, 0, -.86)
    a, g = G.split(G.place(star, p + R[:, 2] * .05, R[:, 2], (0, -1, .4)), LIGHT)
    b.put("Body", a, studs=False)
    b.put("BodyGlow", g)
    for j, (r, long, cols) in enumerate(((1.04, .56, ((92, 64, 206), (255, 206, 120))), (1.52, .66, ((255, 104, 140), D.GOLD)))):
        n = 7 + 2 * j
        for i in range(n):
            t = math.radians((i - (n - 1) / 2) * (150 / n))
            d, e = A((math.sin(t), 0, -math.cos(t))), A((math.cos(t), 0, math.sin(t)))
            c, q = A((0, -2.24 + .28 * j, 4.98)) + d * r * (1.05, 1, .92), r * math.radians(150 / n) * .54
            b.solid("Body", [F.hull([c + e * x * q * k + d * y * long * .5 + A((0, h, 0)) for x in (-1, 1) for y, k in ((-1, .82), (1, 1.05)) for h in (.24, -.09)] + [c + d * long * .72, c + A((0, -.17, 0))])], cols[i % 2])
    # wings and wing cases: stones of light, a drop in the white end of every long feather
    for t, r in ((.17, .28), (.53, .26), (.80, .18)):
        light("WingL", edge(t) + (0, -r * 1.25, .02), (0, -1, .1), r)
    for p, up, w in b.drops:
        s = F.bare([F.gem(p + up * e * .09, up * e, 4, w * .52, w * .30, .07) for e in (1, -1)]).paint(lambda c, n: np.tile(A(LIGHT, float), (len(c), 1)))
        M.both(b, "WingLGlow", s)
    for t, r in ((.24, .19), (.50, .25), (.74, .19)):
        q, R = M.around(case, 0, t)
        light("CaseL", q + R[:, 2] * .05, R[:, 2], r)
    # limbs: a plate on every thigh, shin and arm, a stone on every knee, a cuff under the hands
    for tag, h, k, e in LEGS:
        h, k, e = A(h), A(k), A(e)
        d, u, _ = M.axes(h, k, (0, 0, 1))
        long = np.linalg.norm(k - h)
        M.both(b, "Leg" + tag + "L", X.plate(h + d * long * .26 + u * .56, u, d, .42, long * .52, PLATE, .10, .20, rivets=False))
        away = X.unit((k - h) * (1, 1, 0))
        d = X.unit(e - away * .10 - k)
        o = X.unit(A((.10, -1, 0)) - d * (A((.10, -1, 0)) @ d))
        M.both(b, "Shin" + tag + "L", X.plate(k + d * .62 + o * .37, o, d, .32, 1.70, PINK, .10, .20, rivets=False))
        q = X.unit(X.unit(k - h) - d)
        light("Shin" + tag + "L", k + X.unit(q + away * .8 + (0, -.4, 0)) * .52, q + away * .8 + (0, -.4, 0), .22)
    s, e, w = ARM
    d = X.unit(e - s)
    o = X.unit(A((.1, -1, .1)) - d * (A((.1, -1, .1)) @ d))
    M.both(b, "ArmL", X.plate(s + d * .55 + o * .42, o, d, .34, 1.15, PLATE, .10, .20, rivets=False))
    light("ArmL", s + d * 1.10 + o * .56, o, .15)
    d = X.unit(w - e)
    u = A((0, -1.0, 0))
    M.both(b, "ArmL", K.sleeve(e + (w - e) * .70, e + (w - e) * .90, u, .40, .40, (CUFF[1], X.tones("gold")[2], CUFF[1], X.tones("gold")[2], X.tones("gold")[1], X.tones("gold")[0]), ((0, -.05), (0, .10), (.22, .08), (.78, .08), (1, .10), (1, -.05))))
    light("ArmL", e + (w - e) * .80 + X.unit(u - d * (u @ d)) * .52, X.unit(u - d * (u @ d)), .20)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
