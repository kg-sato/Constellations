"""CinderSalamander, version B: a fire salamander, golden with black saddles, low on bent legs, its mouth as wide as its head. Behind the skull stands a round frill of fire: closed skins
between ribs of coal. The black of saddles, feet and tail rings lies in the colour of the closed forms; windows of fire lie on the saddles. The tail bends up into a torch of closed
tongues. Finely cut are only its things: the mask of a fire temple, the cuffs with their stones, the gold frames of the embers in its flanks.
    python tools/art/turn.py tools/art/beasts_form/B/CinderSalamander.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CinderSalamander", "slit", 1.0, 1.1, 2.0, .14
FACE = 5.6
CLOSE = [("ShinFL", 4.4, 14, 50), ("Body", 6.4, 30, 150), ("Tail", 5.6, 14, 60), ("Frill", 6.4, 8, 180), ("Body", 5.6, 6, 90)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (6, 0, 16), "Jaw": (-16, 0, 0), "Tail": (0, 0, 18), "Frill": (10, 0, 0)}
SHADE = .75
SKIN = K.fur((255, 226, 92), (250, 180, 40), (206, 112, 26), (140, 66, 24))
TOP, HIDE, LOW = SKIN(.40), SKIN(), SKIN(-.40)
BLACK = K.fur((98, 76, 88), (58, 44, 54), (38, 28, 36), (24, 18, 24))
COAL, SOOT = BLACK(), BLACK(.40)
CREAM = ((255, 246, 212), (250, 226, 172), (214, 162, 104))
THORN = ((92, 68, 78), (62, 46, 54), (40, 28, 36))
TIP = ((255, 190, 96), (246, 142, 58), (186, 84, 36))
BONE = ((255, 252, 234), (250, 240, 210), (208, 188, 154))
GUM, MAW = ((214, 66, 62), (184, 42, 44), (126, 24, 34)), ((150, 30, 36), (112, 20, 28), (76, 12, 22))
PIT = ((40, 20, 24), (28, 14, 18), (20, 10, 14))
FLAME = [((206, 40, 36), (186, 30, 34), (136, 20, 32)), ((250, 96, 44), (232, 72, 34), (176, 44, 30)), ((255, 160, 66), (250, 132, 46), (204, 88, 34)), ((255, 220, 110), (255, 200, 84), (226, 146, 54))]
LIGHT = (255, 112, 28)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -2.55, 3.00), 1.42, 2, (0, -.14, -.20), 30
EYES, LOOK = A((.60, -.74, .24)), X.unit((.56, -.82, .10))
LEGS = {"FL": ((.92, -1.30, 1.85), (2.05, -1.35, 1.95), (2.28, -1.72, .78), (2.34, -2.05)), "FR": ((-.92, -1.30, 1.85), (-2.05, -.85, 1.90), (-2.25, -.95, .76), (-2.30, -1.20)),
        "HL": ((.80, 1.55, 1.40), (1.95, 1.20, 1.70), (2.20, 1.70, .72), (2.28, 1.42)), "HR": ((-.80, 1.55, 1.40), (-1.90, 1.65, 1.70), (-2.15, 2.30, .72), (-2.25, 2.05))}
LINE = F.curve([(0, 2.5, 1.25), (0, 1.5, 1.35), (0, .3, 1.50), (0, -.8, 1.78), (0, -1.7, 2.25), (0, -2.25, 2.75)], 7)[::-1]
SIZE = [(.60, .54, .46), (.86, .66, .60), (1.02, .74, .74), (1.06, .74, .78), (1.02, .74, .80), (1.0, .74, .82), (.92, .70, .74), (.82, .64, .60)][::-1]
TAIL = F.curve([(0, 2.1, 1.28), (.10, 3.1, 1.05), (.75, 4.15, .80), (1.75, 4.55, 1.15), (2.20, 4.10, 2.10), (1.95, 3.65, 2.95)], 13)
THICK = np.interp(range(14), (0, 4, 13), (.62, .48, .22))


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, 1.2, EYE, (216, 112, 20), ("Embers",))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "lizard", HIDE, TOP, GUM, MAW, CREAM)
    S.eye(b, clay, EYES, LOOK, 1.2, HIDE, HIDE, COAL, PIT, ((.14, -1.12, .30), (.32, -.94, .44), (.66, -.62, .58), (.96, -.14, .62)), TOP, wide=.14)
    S.nose(f, -1.40, .175, .135, TOP, PIT, .10)
    S.horn(clay, "Head", [f.at(p) for p in ((.56, .0, .42), (.88, .34, .80), (.94, .86, 1.00), (.80, 1.22, 1.30))], f.R @ A((0, -.4, 1.0)), .27, (THORN, THORN, THORN, TIP), twin=True)
    S.tongue(j, SHINE, -.16, -1.06, .42, -.16, "JawGlow")
    S.teeth(f, "HeadFace", [(.10, -1.39, -.16, .20, .050), (.27, -1.33, -.17, .24, .054), (.43, -1.19, -.18, .46, .080), (.56, -.98, -.20, .22, .050), (.64, -.78, -.21, .22, .050), (.72, -.56, -.22, .18, .046), (.79, -.34, -.24, .16, .044)], BONE, -1)
    S.teeth(j, "JawFace", [(.10, -1.31, -.27, .18, .046), (.29, -1.20, -.25, .40, .072), (.42, -1.02, -.25, .20, .048), (.51, -.82, -.25, .22, .050), (.60, -.60, -.25, .18, .046)], BONE, 1)


def body(b, clay):
    gold, dark = (TOP, TOP, HIDE, LOW, CREAM, CREAM), (COAL, COAL, COAL, LOW, CREAM, CREAM)
    S.trunk(clay, "Body", LINE, SIZE, [gold, gold, dark, gold, dark, gold, dark, gold])        # three black saddles
    S.pod(clay, "Body", [(.62, -1.92, 2.30), (.84, -1.44, 2.16), (.80, -.92, 1.96), (.62, -.46, 1.78)], [(.16, .16), (.42, .44), (.40, .42), (.14, .14)], (0, 0, 1), HIDE, twin=True)
    S.pod(clay, "Body", [(.66, .86, 1.52), (.74, 1.36, 1.50), (.66, 1.90, 1.42), (.44, 2.36, 1.30)], [(.14, .14), (.40, .42), (.38, .40), (.14, .14)], (0, 0, 1), HIDE, twin=True)
    skin = [S.lay(clay, "Body", p, o) for p, o in (((0, -2.42, 2.42), (0, -1, -.55)), ((0, -1.86, 2.0), (0, -1, -.9)), ((0, -1.2, 1.4), (0, -.5, -1)), ((0, -.4, 1.2), (0, -.2, -1)), ((0, .4, 1.1), (0, 0, -1)), ((0, 1.2, 1.0), (0, 0, -1)), ((0, 2.0, .9), (0, 0, -1)))]
    S.throat(clay, "Body", [p for p, _ in skin], [o for _, o in skin], (.50, .60, .66, .68, .68, .62, .48), (CREAM,), .11)
    ridge = [S.lay(clay, "Body", (0, y, z), (0, 0, 1)) for y, z in ((-1.86, 3), (-1.36, 3), (-.84, 3), (-.30, 3), (.26, 3), (.84, 3), (1.42, 3), (1.98, 3))]
    fire = [(S.lay(clay, "Body", (x, y, 3), (x * .6, 0, 1)), q) for y in (-.98, .22, 1.38) for x, q in ((.40, .24), (.74, .17))]
    for (p, o), q in fire:                                  # windows of fire on the saddles: squares of light that stand on a corner
        S.pod(clay, "BodyGlow", [p + A((0, y, .0)) * q + o * .02 for y in (-1.2, 0, 1.2)], [(.02, .03), (q * .75, .06), (.02, .03)], o, SHINE, "trap", twin=True)
    for i, (p, o) in enumerate(ridge):
        q = (.56, .74, .86, .80, .74, .66, .56, .44)[i]
        S.blade(clay, "Body", p, (0, .25, 1), (0, 1, 0), q, .34 * q ** .5, .13, (THORN, THORN, TIP), lean=.7)


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        x = 1 if tag[1] == "L" else -1
        S.sprawl(clay, tag, h, k, w, (fx, fy), (TOP, HIDE, COAL, COAL), s=.94)
        clay.paw("Shin" + tag, fx, fy, (-.40, -.135, .135, .40), .120, COAL, BONE, None, wide=.50, long=.96, high=1.0, hook=1.9)
        S.horn(clay, "Shin" + tag, [A(k) + (.02 * x, .10, .10), A(k) + (.12 * x, .40, .42), A(k) + (.26 * x, .74, .62)], (1, 0, 0), .17, (THORN, TIP), m=4)


def frill(b, clay):
    """seven closed skins of fire between eight ribs of coal; the edge of each skin is hollow in its middle"""
    f, o = b.head, A((0, .34, .06))
    ribs = []
    for a in (17, 50, 84, 118):
        d = A((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        long = 1.62 + .16 * math.cos(math.radians(a * 2)) - (.30 if a > 100 else 0)
        ribs.append([f.at(o + d * (.42, 1, .24) * .9), f.at(o + d * (.95, 1, .62) + (0, .16, 0)), f.at(o + d * long * (1.12, 1, 1) + (0, .62, .10))])
    at = lambda q, t: A([np.interp(t, (0, .5, 1), A(q)[:, i]) for i in range(3)])                              # noqa: E731
    flip = lambda q: [p * (-1, 1, 1) for p in q]                                                               # noqa: E731
    for i, (q, r) in enumerate([(flip(ribs[0]), ribs[0])] + list(zip(ribs, ribs[1:]))):
        grid = []
        for t, dip in ((0, 0), (.34, .02), (.64, .06), (.96, .22)):
            a, z = at(q, t), at(r, t)
            m = (at(q, t - dip) + at(r, t - dip)) / 2 + (0, .05 * t, 0)
            grid.append([a, m, z])
        S.sheet(clay, "Frill", grid, (0, -1, 0), lambda v, j: FLAME[v], lambda v, j: FLAME[v], thick=.10, step=0, twin=i > 0)
        a, z = (at(q, .40) + at(r, .40)) / 2, (at(q, .72) + at(r, .72)) / 2
        d = X.unit(z - a)
        n = X.unit(np.cross(at(r, .5) - at(q, .5), d))
        S.pod(clay, "FrillGlow", [a - d * .16, a * .6 + z * .4, z], [(.02, .13), (.15, .15), (.02, .12)], n, SHINE, "dia", twin=i > 0)
    for q in ribs:
        d = X.unit(q[2] - q[1])
        S.horn(clay, "Frill", [*q, q[2] + d * .42], (0, 1, 0), .15, (THORN,), m=5, twin=True)


def tail(clay):
    for q in S.spine(clay, "Tail", TAIL, THICK, THICK * 1.02, (TOP, HIDE, LOW)):
        if q.i % 2 == 1 and q.i > 1:                               # black rings, broad and closed, that lie round it
            S.pod(clay, "Tail", [q.mid - q.way * q.long * .52, q.mid - q.way * q.long * .40, q.mid + q.way * q.long * .40, q.mid + q.way * q.long * .52], [(q.wide * 1.03, q.high * 1.03), (q.wide * 1.10, q.high * 1.10), (q.wide * 1.10, q.high * 1.10), (q.wide * 1.03, q.high * 1.03)], q.up, COAL, cut=.42)
    e, d = TAIL[13], X.unit(TAIL[13] - TAIL[12])            # the torch: a cup of black, five tongues round one of light
    x = X.unit(np.cross(d, (1.0, .3, 0)))
    y = np.cross(d, x)
    S.pod(clay, "Tail", [e - d * .34, e - d * .10, e + d * .14], [(.24, .24), (.36, .36), (.42, .42)], x, COAL)
    for i, (long, r) in enumerate(((1.30, .24), (.98, .21), (1.52, .26), (.90, .20), (1.16, .22))):
        a = 2 * math.pi * i / 5
        o = x * math.cos(a) + y * math.sin(a)
        side = X.unit(np.cross(d, o))
        S.horn(clay, "TailFace", [e + o * .16, e + o * .36 + d * long * .34, e + o * .24 + side * .08 + d * long * .72, e + o * .10 + side * .24 + d * long], o, r, FLAME[1:], tip=.08)
    S.horn(clay, "TailGlow", [e, e + d * .7 + x * .06, e + d * 1.3 - x * .05, e + d * 1.86 + x * .10], x, .26, (SHINE,), tip=.06)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(clay)
    frill(b, clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    mask, stone = G.split(G.place(G.brow(.60 * HEAD_K, G.GOLD, [(0, (70, 20, 34)), (1, (150, 36, 44))], light=LIGHT), f.at((0, -.80, .52)), f.R @ A((0, -.42, .90)), f.R @ A((0, .90, .42))), LIGHT)
    put("Head", mask)
    put("HeadGlow", stone)
    d, m, l = X.tones("gold")
    for tag, (_, k, w, _) in LEGS.items():                  # cuffs with a stone of embers
        k, w, s = A(k), A(w), 1 if tag[1] == "L" else -1
        a, z = k + (w - k) * .56, k + (w - k) * .90
        put("Shin" + tag, K.sleeve(a, z, (s, 0, 0), .30, .29, [d, l, d, A((44, 34, 74)), d, l, d, d], ((0, -.05), (.04, .13), (.22, .13), (.28, .07), (.72, .07), (.78, .13), (.96, .13), (1, -.05))))
        n = X.unit(A((0, -1.0, 0)) - X.unit(z - a) * (A((0, -1.0, 0)) @ X.unit(z - a)))
        set_, stone = X.jewel((a + z) / 2 + n * .37, n, .15, LIGHT, "gold", 8)
        put("Shin" + tag, set_, stone)
    for s in (1, -1):                                       # windows of embers in its flanks, set in gold
        for i, (y, z, r) in enumerate(((-.36, 1.66, .27), (.24, 1.50, .24), (.80, 1.42, .20))):
            p, o = S.lay(clay, "Body", (s, y, z), (s, 0, 0))
            frame, light = X.panel(p + o * .02, o, r, LIGHT, ((30, 22, 30), (70, 52, 60), (130, 100, 100)), "gold", i + 3)
            put("Body", frame)
            put("BodyGlow", light)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
