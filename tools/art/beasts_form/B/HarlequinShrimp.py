"""HarlequinShrimp, version B: the champion of the reef. A smooth body in one piece that rises like a boxer's, six broad curved plates over its back with orange hems and white spots, two
fists as large as its head, eyes on stalks under heavy green brows, a painted fan of seven broad blades. Kept as they are: the bubbles that circle it. Finely cut are only its things: the
belt with its medal, the striking faces with their stars, golden bands, the eyes of light on the fan.
    python tools/art/turn.py tools/art/beasts_form/B/HarlequinShrimp.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _hair as Hr, _s15_sea as Y  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "HarlequinShrimp", "wide", .75, 1.0, 3.2, .06
FACE = 6.0
CLOSE = [("ArmL", 5.4, 8, 30), ("Tail", 7.0, 10, 180), ("Body", 6.4, 10, 80), ("EarL", 4.0, 6, 20), ("Body", 6.4, 10, 0)]
POSE = {"LegFL": (0, 0, 14), "ShinFL": (-8, 0, 0), "LegFR": (0, 0, 12), "LegHL": (0, 0, -12), "ShinHL": (8, 0, 0), "LegHR": (0, 0, -12), "Head": (-8, 0, 10), "Jaw": (-8, 0, 0), "ArmL": (-14, 0, 0), "ArmR": (14, 0, 0),
        "EarL": (0, 0, 10), "EarR": (0, 0, -10), "Tail": (12, 0, 0), "FeelL": (0, 0, 10)}
SHADE = .75
FLESH = K.fur((78, 186, 190), (30, 128, 142), (16, 78, 102), (12, 40, 68))
GREEN = K.fur((222, 255, 140), (146, 236, 78), (62, 172, 76), (24, 104, 72))
FIRE = K.fur((255, 190, 98), (255, 126, 42), (200, 66, 36), (128, 34, 34))
HIDE, LOW, NIGHT = FLESH(), FLESH(-.42), FLESH(-.88)
WHITE, INK, NAVY = ((255, 255, 255), (238, 246, 242), (176, 196, 206)), ((40, 56, 92), (22, 34, 66), (12, 20, 44)), K.fur((88, 100, 170), (52, 60, 122), (30, 36, 84), (16, 22, 56))
PEACH, GOLD = ((255, 224, 160), (255, 188, 104), (206, 122, 60)), ((255, 238, 150), (246, 196, 74), (190, 122, 40))
PIT, GLOW = ((18, 28, 52), (12, 20, 40), (6, 12, 26)), (214, 255, 246)
SHINE = (GLOW,) * 3
P, HEAD_K, TILT = A((0, -1.42, 5.90)), 1.34, 6
FIST = .74                                                  # its fists hung before its face like two shields
EYES, LOOK = A((.95, -.92, 1.10)), X.unit((.06, -1.0, .16))
LINE = F.curve([(0, -1.05, 5.25), (0, -.72, 4.40), (0, -.10, 3.40), (0, .85, 2.55), (0, 1.95, 2.12), (0, 3.05, 2.08), (0, 3.95, 2.45)], 12)
WIDE = np.interp(np.arange(13), (0, 3, 6, 9, 12), (.84, 1.16, 1.12, 1.02, .66))
LEGS = (("F", A(((.62, .55, 2.45), (1.95, .15, 2.75), (2.55, -.35, 0)))), ("M", A(((.66, 1.55, 2.05), (2.10, 1.55, 2.55), (2.78, 1.55, 0)))), ("H", A(((.60, 2.60, 1.95), (1.90, 3.0, 2.40), (2.45, 3.55, 0)))))
ARMS = {t: A(((1.02 * s, -1.0, 4.70), (2.62 * s, -1.10, 3.45), (2.95 * s, -2.05 + dy, 3.92))) for t, s, dy in (("L", 1, 0), ("R", -1, -.38))}
END, OUT, FACE_ = LINE[12], X.unit((0, .42, .92)), X.unit((0, -.92, .42))       # the fan: its root, the way it points, the side that is painted
BLADES = ((80, 2.9, .74, 0), (48, 3.6, .90, 1), (20, 3.4, .72, 0))


def spine(i):
    """a place on the middle line (0 = under the head, 12 = before the fan) -> place, direction to the tail, its back, half width"""
    p = A([np.interp(i, range(13), LINE[:, j]) for j in range(3)])
    k = min(int(i), 11)
    t = X.unit(LINE[min(k + 2, 12)] - LINE[max(k - 1, 0)])
    u = np.cross((1.0, 0, 0), t)
    return p, t, u if u @ A((0, .7, .7)) > 0 else -u, float(np.interp(i, range(13), WIDE))


def back(a, i, up=0.0):
    p, _, u, w = spine(i)
    g = math.radians(a)
    return p + A((math.sin(g) * (w * 1.05 + up), 0, 0)) + u * math.cos(g) * (w * .98 + up)


def fist(t):
    """the middle of a hammer and its three axes: forward, to its outside, up"""
    s, e, w = ARMS[t]
    x = 1 if t == "L" else -1
    d = X.unit((-.10 * x, -1, .16))
    side = X.unit(np.cross(d, (0, 0, 1.0))) * -x
    side = side if side[0] * x > 0 else -side
    up = np.cross(side, d)
    return w + d * .40 + A((0, 0, .06)), d, side, up if up[2] > 0 else -up


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Planet", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), LOOK, .47, .27, GREEN(-.5)[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a wedge without eyes: these stand on stalks
    skull=[(.50, -.36, .36, .54, .50, .12), (.14, -.44, .48, .76, .62, .16), (-.28, -.42, .46, .66, .50, .15), (-.60, -.32, .32, .44, .33, .11), (-.84, -.22, .18, .30, .22, .07)],
    cheek=[(-.72, (.08, .40), -.34, -.12, .07), (-.36, (.10, .72), -.46, -.02, .11), (.02, (.10, .84), -.46, .06, .12), (.32, (.10, .70), -.36, .04, .10)])


def head(b, clay):
    f = b.head
    for n in ("EarL", "EarR", "EarLGlow", "EarRGlow", "EarLFace", "EarRFace"):                                     # the round rims that the fine eyes bring along
        if n in b.pet.parts:
            empty(b.pet.parts[n])
    K.skull(f, GREEN(), rows=HEAD["skull"])
    K.cheeks(f, GREEN(-.15), rows=HEAD["cheek"])
    f.add((0, -.62, -.40), (.36, .24, .12), tone=PIT, bev=.05)                                                    # the open mouth and two rows of teeth
    for x, y, q in ((.08, -.88, .22), (.22, -.84, .19), (.35, -.74, .15)):
        M.thorn(clay, "Head", [f.at((x, y, -.24)), f.at((x, y - .02, -.24 - q * .5)), f.at((x, y, -.24 - q))], f.R @ A((0, -1.0, 0)), .078, (WHITE,), slim=(1, .7), twin=True)
        M.thorn(clay, "Head", [f.at((x * .85, y + .06, -.56)), f.at((x * .85, y + .05, -.56 + q * .5)), f.at((x * .85, y + .06, -.56 + q * .85))], f.R @ A((0, -1.0, 0)), .068, (WHITE,), slim=(1, .7), twin=True)
    f.add((0, -.56, -.56), (.34, .22, .07), tone=GREEN(-.4), bev=.05)
    clay.tube("Head", [f.at(p) for p in ((0, .16, .52), (0, -.42, .54), (0, -.98, .36), (0, -1.46, .27))], [(.30, .12), (.34, .15), (.20, .11), (.02, .02)], f.R @ A((0, 0, 1.0)), FIRE(.1))                       # the beak plate
    M.thorn(clay, "Head", [f.at((0, -.34, .60)), f.at((0, -.16, .98)), f.at((0, .16, 1.44))], (1, 0, 0), .20, (FIRE(-.3), FIRE(.3), PEACH), slim=(1, .8))
    M.sheet(clay, "Head", lambda a, y: f.at((math.sin(math.radians(a)) * (.80 + .10 * y), .10 + .62 * y, -.02 + math.cos(math.radians(a)) * (.62 + .08 * y))), (-84, -56, -28, 0, 28, 56, 84), (0, .35, .72, 1.0),
            lambda i, j: (GREEN(.2), GREEN(0), FIRE())[i], NIGHT, thick=.18, cut=.10)
    # the eyes: a stalk, a dark ball in one piece with its frame, a heavy green brow
    mid = f.at(EYES)
    clay.tube("EarL", [f.at((.36, -.30, .30)), f.at((.60, -.56, .66)), mid - LOOK * .55 - (0, 0, .10)], [(.26, .26), (.20, .20), (.28, .28)], (0, 1, 0), FIRE(0), twin=True)
    clay.tube("EarL", [mid - LOOK * q for q in (.34, .70, 1.05, 1.28)], [(.60, .55), (.62, .56), (.50, .46), (.28, .26)], (0, 0, 1), GREEN(-.1), twin=True)
    e = K.eye_frame(clay, "EarL", mid, LOOK, GREEN(-.1))
    K.eye_blocks(e, GREEN(-.1), FIRE(0), GREEN(-.4), PIT, fall=-15, slant=-14, s=1.42)
    e.add((0, .085, -.185), (.24, .02, .030), (0, 0, 0), SHINE, part="EarLGlow", bev=0)
    clay.tube("EarL", [mid + A(q) for q in ((-.62, -.18, .26), (-.22, -.26, .44), (.32, -.12, .62), (1.02, .30, .88))], [(.10, .07), (.20, .13), (.20, .13), (.04, .04)], (-.2, -.4, 1), GREEN(.4), twin=True)
    # mandibles, two feelers below the mouth
    M.prong(clay, "Jaw", [f.at(p) for p in ((.40, -.44, -.20), (.64, -.98, -.30), (.42, -1.38, -.42), (.05, -1.50, -.46))], (0, 0, 1), .19, .24, (FIRE(-.2), FIRE(), FIRE(.3)), 6, (.9, 1, .94, .74, .44, .08), teeth=((.60, .28), (.76, .22)), twin=True)
    clay.tube("Jaw", [f.at(p) for p in ((.18, -.52, -.52), (.34, -.95, -.78), (.26, -1.05, -1.20), (.10, -1.24, -1.44))], [(.11, .11), (.13, .13), (.09, .09), (.02, .02)], (0, 1, 0), GREEN(0), twin=True)
    # an oar and two whips on each side
    a, z = f.at((.54, -.28, .0)), f.at((2.16, -.22, .46))
    up = f.R @ A((0, -.9, .5))
    clay.tube("FeelL", [a + (z - a) * t for t in (0, .28, .62, .86, 1.0)], [(.16, .08), (.38, .10), (.50, .10), (.42, .08), (.20, .05)], up, [HIDE, HIDE, GREEN(), FIRE(.1)], twin=True)
    for q in (1.0, .74):
        c = F.curve([f.at(p) for p in ((.13, -.76, .40), (.20, -1.40, 1.15 * q), (.95 * q, -1.75, 2.35 * q), (2.6 * q, -.8, 3.05 * q), (3.6 * q, .6, 2.7 * q))], 8)
        clay.tube("FeelL", c, [(t, t) for t in np.linspace(.10, .025, 9)], (0, 1, 0), [FIRE(-.3)] * 3 + [FIRE()] * 3 + [GREEN(.5)] * 2, twin=True, n=4)


def body(clay):
    line = [spine(i)[0] - spine(i)[2] * spine(i)[3] * .10 for i in range(13)]                                      # it lies low under its plates, so that nothing comes through
    clay.tube("Body", line, [(w * .84, w * .90) for w in WIDE], (1, 0, 0), HIDE, cut=.5)
    for i in range(6):                                      # six plates, each with its orange hem over the next one
        surf = lambda a, y, i=i: back(a, y, .05 + .14 * (y - 2 * i) / 2.2)                                       # noqa: E731
        M.sheet(clay, "Body", surf, (-98, -66, -33, 0, 33, 66, 98), (2 * i + .05, 2 * i + .75, 2 * i + 1.55, 2 * i + 2.12), lambda r, j, i=i: FIRE() if r == 2 else FLESH(.35) if i % 3 == 2 else GREEN(.1 - .15 * r), NIGHT, thick=.20, cut=.10)
        for a, y, q in ((((40, .62, .19), (74, 1.0, .14)), ((62, .55, .18), (30, 1.05, .14)))[i % 2]):
            for s in (1, -1):                               # white spots in a dark ring
                M.patch(clay, "Body", surf, a * s, 2 * i + y, q, INK, .05)
                M.patch(clay, "Body", surf, a * s, 2 * i + y, q * .62, WHITE, .09, n=6)
        p, t, u, w = spine(2 * i + 1.0)                     # the crest
        k = (.85, 1.0, 1.1, 1.0, .85, .70)[i]
        o = p + u * w * 1.02
        M.thorn(clay, "Body", [o, o + u * .50 * k + t * .16 * k, o + u * .86 * k + t * .74 * k], (1, 0, 0), .24 * k, (FIRE(-.3), FIRE(.1), PEACH), slim=(1, .8))
    for i in range(5):                                      # broad shields down its front, light between them
        p, t, u, w = spine(i + .1)
        o = p - u * w * .84
        clay.lock("Body", [o - t * .10, o + t * .30 - u * .06, o + t * .72 - u * .12], -u, w * .74, .15, (PEACH if i % 2 else WHITE,), slim=(.92, 1))
        clay.tube("BodyGlow", [p + t * .02 - u * w * .90 - A((w * .62, 0, 0)), p + t * .02 - u * w * .98, p + t * .02 - u * w * .90 + A((w * .62, 0, 0))], [(.05, .05), (.07, .07), (.05, .05)], -u, SHINE, n=4)


def limbs(clay):
    for tag, (h, k, f) in LEGS:
        away = X.unit((k - h) * (1, 1, 0))
        M.thigh(clay, "Leg" + tag + "L", h, k, .34, (FIRE(), HIDE, LOW, LOW), twin=True)
        M.shin(clay, "Shin" + tag + "L", h, k, f - away * .16, .30, (FIRE(), HIDE, LOW, NIGHT), (FIRE(), WHITE), twin=True, spikes=((.60, 1.1),), reach=.86, claws=((-34, 1), (34, 1)), keel=True)
    for t, (s, e, w) in ARMS.items():
        n, x = "Arm" + t, 1 if t == "L" else -1
        M.arm(clay, n, s - A((.3 * x, 0, -.05)), e, w, (.52, .50, .50), (HIDE, LOW, HIDE))
        for a, z, up in ((s, e, A((.5 * x, -.3, 1.0))), (e, w, A((x, -.2, -.3)))):                                  # a green plate on each half, an orange thorn on it
            d, u, _ = M.axes(a, z, up)
            long = np.linalg.norm(z - a)
            clay.tube(n, [a + d * long * q + u * h for q, h in ((.12, .36), (.32, .50), (.78, .52), (.96, .42))], [(.30, .10), (.56, .20), (.54, .20), (.30, .08)], u, [GREEN(.2), GREEN(), FIRE()])
            M.thorn(clay, n, [a + d * long * .5 + u * .60, a + d * long * .62 + u * .90, a + d * long * .86 + u * 1.12], np.cross(d, u), .22, (FIRE(-.2), PEACH), slim=(1, .66))
        c, d, side, up = fist(t)                            # the hammer in one piece, knuckles on it
        clay.tube(n, [c + d * q * FIST for q in (-.66, -.28, .20, .66, .92, 1.02)], [(p * FIST, q * FIST) for p, q in ((.50, .54), (.86, .92), (1.02, 1.08), (1.00, 1.05), (.88, .92), (.74, .78))], up, [FIRE(-.2), FIRE(), FIRE(), FIRE(.1), FIRE(.2)], cut=.20)
        for g in (-46, 0, 46):
            o = up * math.cos(math.radians(g)) + side * math.sin(math.radians(g))
            M.thorn(clay, n, [c + (d * .30 + o * .98) * FIST, c + (d * .40 + o * 1.26) * FIST, c + (d * .60 + o * 1.48) * FIST], np.cross(d, o), .22 * FIST, (FIRE(-.2), PEACH, WHITE), slim=(1, .7))


def fan(clay):
    clay.tube("Tail", [END - OUT * .5, END - OUT * .05, END + OUT * .30, END + OUT * .60], [(.54, .48), (.58, .48), (.50, .40), (.34, .22)], FACE_, HIDE)

    def blade(d, long, w, tones, lift):                     # a broad paddle with bands of colour, a white rim behind it
        ts = (.05, .28, .52, .76, .92, 1.0)
        size = A((.20, .62, .92, 1.0, .72, .34)) * w
        o = END - FACE_ * lift
        clay.tube("Tail", [o + d * long * (t + .02 * (t < .1)) for t in ts[:-1]] + [o + d * long * 1.03], [(q + .06, .05) for q in size], FACE_, WHITE)
        clay.tube("Tail", [o + d * long * t for t in ts], [(q, .11) for q in size], FACE_, tones)
        return o
    painted = ([FIRE(-.3), FIRE(), PEACH, HIDE, LOW], [LOW, HIDE, GREEN(), GREEN(.5), FIRE()])
    for i, (a, long, w, c) in enumerate(BLADES):
        for s in (1, -1):
            g = math.radians(a) * s
            d = OUT * math.cos(g) + A((1.0, 0, 0)) * math.sin(g)
            o = blade(d, long, w, painted[c], .08 + .09 * (2 - i) + .014 * s)
            if i < 2:
                M.thorn(clay, "Tail", [o + d * long * .94, o + d * (long + .22), o + d * (long + .46)], FACE_, .14, (FIRE(-.2), PEACH), slim=(1, .7))
    o = blade(OUT, 3.5, .66, [GREEN(-.5), GREEN(-.2), GREEN(.1), GREEN(.5), FIRE()], -.08)
    for q in (-1, 0, 1):
        d = X.unit(OUT + A((q * .35, 0, 0)))
        p = o + OUT * 3.30 + A((q * .26, 0, 0))
        M.thorn(clay, "Tail", [p, p + d * .34, p + d * (.70 - .16 * abs(q))], FACE_, .14, (FIRE(-.2), PEACH), slim=(1, .7))


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    limbs(clay)
    fan(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, b.head.at(EYES), LOOK, .050)
    gold = X.tones("gold")
    ring, slope = (gold[2], gold[1], gold[2], gold[0]), ((0, -.05), (.2, .09), (.8, .09), (1, -.05))
    # the belt of the champion with its medal
    skin = F.bare([F.loft(LINE, [w * 1.24 for w in WIDE], 8, (0, 1, .3))])
    mid, wa = LINE[5], X.unit(LINE[6] - LINE[4])
    red = [(0, (150, 24, 60)), (1, (226, 60, 80))]
    put("Body", G.strap(skin, mid, wa, .46, [(0, (12, 24, 52)), (1, (50, 60, 120))], G.GOLD, .10, 16))
    o = X.unit(np.cross(wa, (1.0, 0, 0)))
    o = o if o[1] < 0 else -o
    medal = Hr.join([G.plaque([(.86 * math.sin(a) * q, .72 * math.cos(a) * q) for i, a in enumerate(np.linspace(0, 2 * math.pi, 17)[:-1]) for q in (1.0 if i % 2 == 0 else .86,)], G.GOLD, red, .11, .14, .12, bend=.12),
                     G.place(Y.seastar((0, 0, 0), (0, -1, 0), .46, G.GOLD), (0, -.22, 0)), G.place(G.stone(.13, GLOW), (0, -.36, 0))])
    solid, lit = G.split(G.place(medal, mid + o * WIDE[5] * 1.34, o, (0, 0, 1)), GLOW)
    put("Body", solid)
    put("BodyGlow", lit)
    # the fists: two golden bands, a striking face in a white frame with a star of light, white spots
    for t in "LR":
        c, d, side, up = fist(t)
        n = "Arm" + t
        put(n, K.sleeve(c - d * .52 * FIST, c - d * .36 * FIST, up, .74 * FIST, .78 * FIST, ring, slope), K.sleeve(c - d * .10 * FIST, c + d * .10 * FIST, up, 1.02 * FIST, 1.08 * FIST, ring, slope))
        sq = lambda q, h: X.square(c + d * h * FIST, side, up, .74 * q * FIST, .78 * q * FIST, .22 * q * FIST)                               # noqa: E731, B023
        face = X.rings([sq(1.06, .96), sq(1.10, 1.10), sq(1.0, 1.18), sq(.84, 1.18), sq(.80, 1.12)], [(196, 210, 220), (255, 255, 255), (240, 246, 246), (150, 30, 36), (222, 66, 48)])
        if np.dot(X.F.normal(face.q[-1]), d) < 0:
            face = F.Skin([q[::-1] for q in face.q], face.c)
        put(n, face)
        b.solid(n + "Glow", [F.gem(c + d * 1.15 * FIST, d, 5, .54 * FIST, .23 * FIST, .12)], GLOW)
        for q, h, r in ((.34, .34, .19), (.52, -.34, .15)):
            for k, col, z in ((1.0, (12, 24, 52), .03), (.62, (255, 255, 255), .06)):
                p = c + (d * q + side * 1.02 + up * h) * FIST
                b.solid(n, [F.hull([p + (d * math.cos(g) + up * math.sin(g)) * r * k * FIST + side * e for g in np.arange(6) * math.pi / 3 for e in (-.03 - z, z)])], col)
    # an eye of light on every blade of the fan
    for i, (a, long, w, _) in enumerate(BLADES):
        for s in (1, -1):
            g = math.radians(a) * s
            c = END - FACE_ * (.08 + .09 * (2 - i)) + (OUT * math.cos(g) + A((1.0, 0, 0)) * math.sin(g)) * long * .62
            for k in (1, -1):
                b.solid("Tail", [F.gem(c + FACE_ * k * .11, FACE_ * k, 6, .32, .26, .06)], (12, 24, 52))
                b.solid("TailGlow", [F.gem(c + FACE_ * k * .15, FACE_ * k, 4, .22, .09, .07)], GLOW)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
