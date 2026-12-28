"""SapdropGecko, version B: the amber drake of the great tree, high in front on four wide hands with pads. The sac of sap under its jaw is one closed form with panes of light between
ribs of hide; sap runs down its flanks in closed drops; a ridge of thorns with amber tips. Finely cut are only its things: the leaf on its tail, the clusters of amber, the cuffs, the
gold ring on the tail and the drops of sap in gold caps.
    python tools/art/turn.py tools/art/beasts_form/B/SapdropGecko.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SapdropGecko", "slit", .85, 1.05, 3.2, .10
FACE = 5.6
CLOSE = [("ShinFL", 4.4, 14, 50), ("Dewlap", 4.6, 4, 20), ("Body", 6.0, 16, 120), ("Tail", 6.4, 12, 60), ("Leaf", 6.4, 8, 180)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (-8, 0, 16), "Jaw": (-14, 0, 0), "Tail": (0, 0, 16)}
SHADE = .75
SKIN = K.fur((112, 208, 255), (38, 142, 236), (20, 76, 176), (14, 38, 104))
TOP, HIDE, LOW, NAVY = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.88)
CREAM = ((255, 244, 218), (250, 226, 184), (216, 172, 116))
INK = ((40, 62, 140), (22, 38, 102), (14, 24, 70))
AMBER = [((196, 96, 28), (168, 74, 20), (120, 48, 12)), ((226, 124, 34), (204, 104, 26), (150, 68, 16)), ((250, 160, 52), (232, 136, 36), (184, 92, 22)), ((255, 206, 104), (250, 184, 76), (212, 130, 40))]
BONE = ((255, 252, 234), (250, 240, 214), (208, 190, 158))
GUM, MAW = ((222, 92, 84), (196, 66, 64), (136, 38, 44)), ((160, 46, 44), (120, 30, 34), (80, 18, 26))
TONGUE = ((255, 164, 130), (244, 128, 100), (186, 80, 68))
PIT = ((16, 24, 60), (10, 16, 44), (8, 12, 34))
LIGHT = (255, 206, 84)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -1.98, 5.42), 1.55, 6, (0, -.14, -.20), 24
EYES, LOOK, EYE_S = A((.70, -.64, .36)), X.unit((.66, -.74, .06)), 1.4
LEGS = {"FL": ((.98, -.95, 3.45), (2.20, -1.05, 2.85), (2.30, -1.75, .85), (2.36, -2.0)), "FR": ((-.98, -.95, 3.45), (-2.20, -.80, 2.85), (-2.30, -1.35, .85), (-2.38, -1.55)),
        "HL": ((.78, 1.65, 1.95), (2.05, .75, 2.30), (2.25, 1.60, .78), (2.42, 1.35)), "HR": ((-.78, 1.65, 1.95), (-2.05, 1.05, 2.25), (-2.30, 2.05, .78), (-2.48, 1.85))}
LINE = F.curve([(0, 2.45, 1.75), (0, 1.55, 1.95), (0, .5, 2.35), (0, -.5, 3.0), (0, -1.22, 3.85), (0, -1.62, 4.70), (0, -1.78, 5.25)], 9)[::-1]
SIDE, UP, DOWN = (np.interp(np.linspace(1, 0, 10), [0, .18, .40, .62, .80, 1], v) for v in ([.58, 1.0, 1.02, 1.22, 1.0, .74], [.52, .66, .72, .80, .72, .60], [.46, .60, .84, .90, .74, .60]))
SAC = F.curve([(0, -2.30, 4.58), (0, -2.58, 4.06), (0, -2.66, 3.46), (0, -2.42, 2.86), (0, -2.18, 2.45)], 8)
WIDE, DEEP = (np.interp(np.linspace(0, 1, 9), [0, .22, .50, .78, 1], v) for v in ([.40, .86, 1.04, .72, .16], [.34, .66, .82, .62, .14]))
TAIL = F.curve([(0, 2.1, 1.85), (0, 3.15, 1.40), (0, 4.20, 1.45), (0, 4.95, 2.30), (0, 5.05, 3.55), (0, 4.75, 4.65)], 10)
THICK = np.interp(range(11), (0, 3, 10), (.64, .52, .22))


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (18, 54, 142), ("Leaf", "LeafGlow", "Drops"))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "lizard", HIDE, TOP, GUM, MAW, CREAM, wide=.96, high=1.06, long=.95)
    S.eye(b, clay, EYES, LOOK, EYE_S, HIDE, HIDE, NAVY, PIT, ((.12, -1.0, .32), (.30, -.88, .50), (.62, -.62, .74), (.96, -.20, .78), (1.02, .06, .70)), TOP, fall=-6, slant=-8, wide=.13)
    S.nose(f, -1.33, .165, .145, TOP, PIT, .095)
    up = f.R @ A((0, -.4, 1.0))
    S.horn(clay, "Head", [f.at(p) for p in ((.48, .04, .50), (.72, .56, 1.00), (.80, 1.20, 1.14), (.70, 1.80, 1.50))], up, .32, (INK, INK, INK, AMBER[2], AMBER[3]), twin=True)
    S.horn(clay, "Head", [f.at(p) for p in ((.80, .10, .28), (1.18, .52, .52), (1.34, 1.04, .46), (1.30, 1.46, .72))], up, .23, (INK, INK, INK, AMBER[2]), m=5, twin=True)
    for i, q in enumerate((1.36, 1.18, .98)):               # the frill behind the jaw: three broad blades a side
        S.blade(clay, "Head", f.at((.84, .18 + .10 * i, .10 - .22 * i)), f.R @ X.unit((1, .50 + .1 * i, .16 - .52 * i)), f.R @ A((0, .3, -1.0)), q, .34 - .03 * i, .11, (LOW, HIDE, TOP), twin=True, lean=.34)
    S.tongue(j, TONGUE, -.16, -1.06, .42)
    S.teeth(f, "HeadFace", [(.10, -1.31, -.17, .18, .046), (.27, -1.25, -.18, .20, .048), (.42, -1.12, -.19, .42, .074), (.54, -.92, -.21, .20, .048), (.62, -.72, -.23, .20, .048), (.70, -.50, -.24, .16, .044)], BONE, -1)
    S.teeth(j, "JawFace", [(.10, -1.24, -.28, .16, .044), (.28, -1.14, -.26, .34, .066), (.41, -.96, -.26, .18, .046), (.51, -.74, -.26, .18, .046)], BONE, 1)


def body(clay):
    S.trunk(clay, "Body", LINE, list(zip(SIDE, UP, DOWN)), (LOW, TOP, HIDE, HIDE, CREAM, CREAM))
    S.pod(clay, "Body", [(.60, -1.36, 4.02), (.92, -1.10, 3.66), (.92, -.62, 3.24), (.66, -.16, 2.90)], [(.16, .16), (.40, .48), (.40, .46), (.14, .14)], (0, 0, 1), HIDE, twin=True)
    S.pod(clay, "Body", [(.62, .86, 2.14), (.80, 1.36, 2.08), (.72, 1.92, 1.92), (.46, 2.36, 1.78)], [(.14, .14), (.40, .46), (.38, .42), (.14, .14)], (0, 0, 1), HIDE, twin=True)
    ridge = [S.lay(clay, "Body", q, (0, .45, 1))[0] for q in LINE[1:9]]
    sap = [[S.lay(clay, "Body", (1, y + .10 * (1 - t), z0 - long * t), (1, 0, .30 * (1 - t)))[0] + (.02, 0, 0) for t in (0, .35, .68, .84, 1)] for y, z0, long in ((.92, 2.76, .98), (.40, 3.10, 1.24), (-.14, 3.40, .98))]
    for q in sap:                                           # sap runs down its flanks, each stream one piece that ends in a drop
        S.pod(clay, "BodyGlow", q, [(.11, .05), (.10, .06), (.085, .06), (.16, .09), (.05, .04)], (1, 0, .1), SHINE, "trap", twin=True)
    for i, p in enumerate(ridge):
        q = (.62, .80, .94, 1.0, .94, .82, .70, .56)[i]
        S.blade(clay, "Body", p, (0, .55, 1), (0, 1, -.4), q, .34 * q ** .5, .13, (INK, INK, AMBER[2]), lean=.5)


def dewlap(clay):
    """the sac of sap: one closed form of amber, six ribs of hide on it, panes of light between them"""
    ring = lambda i, k: [SAC[i] + (WIDE[i] * k * math.sin(a), -DEEP[i] * k * math.cos(a), 0) for a in np.radians(np.arange(12) * 30 + 15)]        # noqa: E731
    clay.form("Dewlap", [ring(i, 1) for i in range(9)], [AMBER[(0, 0, 0, 1, 1, 2, 2, 3)[i]] for i in range(8)])
    line = lambda a, k: [SAC[i] + (WIDE[i] * k * math.sin(a), -DEEP[i] * k * math.cos(a), 0) for i in range(9)]           # noqa: E731
    turns = np.radians((-112, -72, -32, 32, 72, 112))
    for a in turns:
        S.pod(clay, "Dewlap", line(a, 1.02), [(r, r) for r in (.07, .11, .125, .13, .13, .125, .11, .09, .05)], (math.sin(a), -math.cos(a), 0), HIDE)
    for a, z in zip(turns, turns[1:]):
        m = (a + z) / 2
        for i0 in (1, 3, 5):
            q = [np.mean([line(m, 1.0)[i], line(m, 1.0)[i + 1]], 0) if e else line(m, 1.0)[i] for i, e in ((i0, 1), (i0 + 1, 0), (i0 + 1, 1))]
            w = [np.linalg.norm(line(z, 1)[i] - line(a, 1)[i]) * .5 - .11 for i in (i0, i0 + 1, i0 + 1)]
            q[0], q[-1] = q[0] + (q[1] - q[0]) * -.45, q[-1] + (q[-1] - q[1]) * .30
            S.pod(clay, "DewlapGlow", q, [(w[0] * .86, .10), (w[1], .13), (w[2] * .84, .10)], (math.sin(m), -math.cos(m), .1), SHINE, "trap")
    e = SAC[-1]
    S.pod(clay, "Dewlap", [e + (0, 0, q) for q in (.16, -.10, -.32, -.50, -.60)], [(r, r) for r in (.06, .11, .24, .20, .06)], (0, 1, 0), AMBER[2])


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        x, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        S.sprawl(clay, tag, h, k, w, (fx, fy), (TOP, HIDE, LOW, HIDE), s=.86 if front else .95)
        S.hand(clay, "Shin" + tag, fx, fy, 12 if front else 18, .90 if front else .98, (HIDE, TOP), BONE)
        S.horn(clay, "Leg" + tag, [A(k) + (-.06 * x, .10, .16), A(k) + (.14 * x, .42, .40), A(k) + (.30 * x, .80, .54)], (1, 0, 0), .17, (INK, AMBER[2]), m=4)


def tail(clay):
    for q in S.spine(clay, "Tail", TAIL, THICK * 1.08, THICK, (LOW, HIDE, CREAM), bands=2, step=.07):
        if q.i in (2, 4, 6):                                # three pairs of fins
            k = {2: 1.0, 4: .84, 6: .66}[q.i]
            for s in (1, -1):
                S.blade(clay, "Tail", q.z + q.side * s * q.wide * .85, q.side * s, q.way, k, .24 * k, .09, (LOW, HIDE, TOP), lean=.8)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    dewlap(clay)
    legs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .05)
    glass = [(0, (150, 62, 14)), (.45, (232, 132, 24)), (1, (255, 206, 96))]
    for i, (p, w, q) in enumerate((((.62, -.25, 3.70), (.62, .35, 1), 1.45), ((-.66, .75, 2.95), (-.65, .4, 1), 1.35))):       # amber where the sap broke out of its back
        at = S.lay(clay, "Body", p, w)[0]
        rock, hot = G.split(G.crystals(at - A(w) * .08, w, q, glass, 4, 48, bed=(96, 54, 34), light=LIGHT, wide=.21, seed=3 + i), LIGHT)
        put("Body", rock)
        put("BodyGlow", hot)
    d, m, l = X.tones("gold")

    def drop(part, glow, at, long, r):
        """a drop of sap that hangs in a gold cap"""
        at, (x, y, z) = A(at, float), np.eye(3)
        put(part, X.rings([X.ring_of(6, at + z * h, x, y, r * k) for h, k in ((.10, .25), (.03, .55), (-.10, .80), (-.16, .62))], [l, m, d]), X.link(at + z * .15, z, y, .16, .13, .028, "gold"))
        put(glow, X.rings([X.ring_of(6, at - z * long * t, x, y, r * k) for t, k in ((.08, .40), (.35, .66), (.66, 1.0), (.86, .82), (1, .2))], [LIGHT]))
    for tag, (_, k, w, _) in LEGS.items():
        k, w, s = A(k), A(w), 1 if tag[1] == "L" else -1
        if tag[0] == "F":                                   # leather and gold round the wrists, a stone of amber in front
            a, z = k + (w - k) * .60, k + (w - k) * .84
            put("Shin" + tag, K.sleeve(a, z, (s, 0, 0), .285, .27, [d, l, d, A((96, 58, 40)), d, l, d, d], ((0, -.05), (.04, .13), (.22, .13), (.28, .07), (.72, .07), (.78, .13), (.96, .13), (1, -.05))))
            u = X.unit(z - a)
            n = X.unit(A((0, -1.0, 0)) + u * u[1])
            set_, stone = X.jewel((a + z) / 2 + n * .36, n, .17, LIGHT, "gold", 8, long=1.25)
            put("Shin" + tag, set_)
            put("Shin" + tag + "Glow", stone)
        else:
            a, z = k + (w - k) * .72, k + (w - k) * .90
            put("Shin" + tag, K.sleeve(a, z, (s, 0, 0), .31, .29, [d, m, l, m, d, d], ((0, -.05), (0, .06), (.3, .12), (.7, .12), (1, .06), (1, -.05))))
    o, way = A((0, 4.93, 4.00)), A((0, -.33, 1.0))
    put("Tail", X.shackle(o, way, .36, .36, "gold", (0, 1, 0)))
    for s in (1, -1):
        put("Tail", X.chain([o + (.44 * s, 0, 0), o + (.54 * s, .02, -.36)], .22, .13, .03, "gold", (1, 0, 0)))
        drop("Tail", "Tail", o + (.54 * s, .02, -.56), .52, .15)
        p, q = f.at((1.25 * s, .78, .50)), f.at((1.31 * s, .96, .47))
        put("Head", X.rings(*X.turned(p, q - p, [(-.09, .13), (-.09, .25), (.09, .25), (.09, .13)], [l, m, d, d], 8), loop=True))
        drop("Head", "HeadGlow", p + (0, 0, -.44), .50, .15)
    S.reach(b)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
