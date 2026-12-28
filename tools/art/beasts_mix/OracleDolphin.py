"""OracleDolphin in the MIX look: its ring is a chain of blocks that lie along the bend, with plates and set lights on the flanks and square bands of wine-red enamel with golden rims; a third eye
that looks"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .85, 1.0
LEAN, SIZE = 3, {"Head": .42}
TILT = {"Head": 12, "Jaw": 31}
A = np.array
LIGHT = (255, 224, 110)
ROSE, PINK, DEEP = A((248, 140, 182.0)), A((255, 190, 212.0)), A((206, 74, 140.0))
CREAM, SHADE = A((246, 236, 228.0)), A((222, 178, 186.0))
WINE = ((84, 16, 66), (166, 40, 112), (255, 196, 90))
# the ring as in tools/art/beasts/OracleDolphin.py
T, C = np.radians(19), A((0, .7, 3.25))
SIDE, FRONT, UP = A((np.cos(T), np.sin(T), 0)), A((np.sin(T), -np.cos(T), 0)), A((0, 0, 1.0))
PATH = [C + SIDE * a + UP * h + FRONT * f for a, h, f in ((-3.35, 2.05, .75), (-2.95, .55, .75), (-2.25, -.90, .50), (-1.20, -1.90, .22), (.15, -2.25, .0), (1.45, -1.75, -.10), (2.20, -.50, -.18), (2.08, .95, -.25),
                                                          (1.15, 2.00, -.22), (.10, 2.50, .22), (-.18, 3.05, 1.05), (-.12, 2.90, 1.95))]
LINE = F.curve(PATH, 33)
WIDE = np.interp(np.arange(34), np.arange(12) * 3, (.12, .24, .38, .52, .66, .78, .86, .90, .86, .72, .58, .52))
WAY = np.gradient(LINE, axis=0)
WAY /= np.linalg.norm(WAY, axis=1, keepdims=True)
PARTS = {"Tail": (0, 2, 4, 6, 8, 10, 12), "Body": (12, 14, 16, 18, 20, 22, 24, 26, 27), "Neck": (27, 29, 31, 33)}
TP, TM = PATH[-1] + (0, -.18, .10), F.turn((12, 0, 4))      # the space of the carved head
loc = lambda p: (A(p, float) - TP) @ TM / 1.42                                                                   # noqa: E731
LOOK = X.unit((0, -.80, .60))
gold = lambda mid, col: col[0] > 150 and col[0] - col[2] > 90                                                   # noqa: E731
wine = lambda mid, col: gold(mid, col) or col[1] < 70 and col[0] > 80                                            # noqa: E731


def third(b, part, glow, at, out, up, w, h, light, metal):
    """an upright third eye: a golden rim that ends in two points, a dark ground, iris, pupil and a point of light"""
    d, m, l = X.tones(metal)
    o = X.unit(out)
    x = X.unit(np.cross(up, o))
    u = np.cross(o, x)
    line = A(((0, 1.12), (.52, .70), (.92, .26), (.92, -.26), (.52, -.70), (0, -1.12), (-.52, -.70), (-.92, -.26), (-.92, .26), (-.52, .70)))
    ro = lambda k, z: at + np.outer(line[:, 0] * w * k, x) + np.outer(line[:, 1] * h * k, u) + o * z * w         # noqa: E731
    ring = lambda k, z, n=12, q=None: X.ring_of(n, at + o * z * w, x, u, w * k, h * (q or k))                    # noqa: E731
    b.put(part, X.rings([ro(1.42, -.6), ro(1.42, .16), ro(1.26, .40), ro(1.04, .34), ro(1.0, .10), ro(1.0, -.6)], [d, l, m, d, (24, 12, 30), d], loop=True), X.rings([ro(1.02, -.5), ro(1.0, .06)], [(30, 14, 38)]), studs=False)
    b.put(glow, X.rings([ring(.74, .0), ring(.74, .18), ring(.62, .26)], [light]), studs=False)
    b.put(part, X.rings([ring(.20, .20, 8, .60), ring(.16, .32, 8, .52)], [(20, 10, 28)]), X.rings([X.ring_of(6, at + x * w * .26 + u * h * .30 + o * z * w, x, u, w * .13) for z in (.2, .36)], [(255, 255, 255)]), studs=False)


def frame(i):
    """at a place of the line: its middle, across the ring, out of the ring, half its width"""
    k = int(np.floor(i))
    e = min(k + 1, 33)
    p, t, r = (q[k] + (q[e] - q[k]) * (i - k) for q in (LINE, WAY, WIDE))
    o = (p - C) - FRONT * ((p - C) @ FRONT) * .8
    turn = np.clip((i - 26) / 3, 0, 1)                      # in the neck its back turns up
    o = X.unit(X.unit(o) * (1 - turn) + X.unit((0, .5, 1)) * turn)
    t = X.unit(t)
    o = X.unit(o - t * (o @ t))
    return p, np.cross(t, o), o, t, r


def clasp(i, h, body, trim):
    """a square band round the ring at place i: two golden rims, a field of enamel"""
    p, x, y, t, r = frame(i)
    d, m, l = X.tones(body)
    dt, mt, lt = X.tones(trim)
    ro = lambda z, g: X.square(p + t * z, x, y, r * .95 + g, r * 1.02 + g, .26 * r)                               # noqa: E731
    return X.rings([ro(-h, -.08), ro(-h, .06), ro(-h * .84, .12), ro(-h * .64, .12), ro(-h * .56, .05), ro(h * .56, .05), ro(h * .64, .12), ro(h * .84, .12), ro(h, .06), ro(h, -.08)], [dt, mt, lt, mt, m, mt, lt, mt, dt, dt], loop=True)


def before(b):
    for part in PARTS:
        p = b.pet.parts[part]
        on = [i for i, u in enumerate(p.uvs) if not u]      # the carved skin goes; scutes, veil and rays stay
        p.faces, p.cols, p.uvs = ([x[i] for i in on] for x in (p.faces, p.cols, p.uvs))
        p.sign = [False] * len(on)
    for part, i in (("Neck", 30), ("Tail", 8), ("Body", 15), ("Body", 23)):
        X.drop(b, part, lambda mid, col: wine(mid, col) and np.linalg.norm(mid - LINE[i]) < 1.4 and abs((mid - LINE[i]) @ WAY[i]) < .45)      # noqa: B023
    for part, i, high in (("Tail", 12, 1.05), ("Neck", 27, 1.35)):      # the ray of the veil where two parts meet stood there twice, in one plane
        p, _, o, t, r = frame(i)
        ray = p + o * (r * .93 + high * .5) - t * high * .31
        X.drop(b, part, lambda mid, col: gold(mid, col) and np.linalg.norm(mid - ray) < .30)      # noqa: B023
    X.drop(b, "BodyGlow", lambda mid, col: True)
    X.drop(b, "Head", lambda mid, col: abs(loc(mid)[0]) < .2 and loc(mid)[1] < -.35 and loc(mid)[2] > .15 and wine(mid, col))
    X.drop(b, "HeadGlow", lambda mid, col: True)
    for part in PARTS:                                      # the cream scutes: plates of the new cut take their place
        X.drop(b, part, lambda mid, col: min(col) > 180 and col[0] - col[2] < 60)


def dress(b, M):
    for part, cuts in PARTS.items():
        for n, (i, j) in enumerate(zip(cuts, cuts[1:])):
            rows = []
            for s, k in ((0, .92), (.12, 1.02), (.88, 1.02), (1, .92)):
                p, x, y, t, r = frame(i + (j - i) * s)
                rows.append(X.square(p, x, y, r * .94 * k, r * 1.0 * k, .26 * r))
            base = ROSE if n % 2 else F.mix(ROSE, DEEP, .22)
            b.put(part, X.rings(rows, [PINK, base, PINK]), studs=False)
            p, x, y, t, r = frame((i + j) / 2)
            long = np.linalg.norm(LINE[j] - LINE[i]) / 2
            row = lambda z, k: [p - y * (r + z) + x * a * r * .62 * k + t * c * long * .84 * k for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]      # noqa: E731, B023
            b.put(part, X.rings([row(-.06, 1), row(.06, 1), row(.12, .82)], [SHADE, X.lighter(CREAM, .3), CREAM]), studs=False)
            if r < .5 or i == 26:
                continue
            for e in (1, -1):                               # a plate on each flank, on every second one a set light
                o = x * e
                row = lambda z, k: [p + o * (r * .95 + z) + y * (r * .10 + a * r * .52 * k) + t * c * long * .70 * k for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]      # noqa: E731, B023
                b.put(part, X.rings([row(-.06, 1), row(.05, 1), row(.10, .84)], [base, PINK, F.mix(base, PINK, .55)]), studs=False)
                if part == "Body" and n % 3 == 0:
                    rim, light = X.panel(p + o * (r * .95 + .10) + y * r * .10, o, .17, LIGHT, WINE, "gold", n + 3)
                    b.put(part, rim, studs=False)
                    b.put("BodyGlow", light, studs=False)
    for part, i, h, body in (("Neck", 30, .16, "gold"), ("Tail", 8, .13, "gold"), ("Body", 15, .24, WINE), ("Body", 23, .24, WINE)):
        b.put(part, clasp(i, h, body, "gold"), studs=False)
        if part == "Body":
            p, x, y, t, r = frame(i)
            for e in (1, -1):
                set_, stone = X.jewel(p + x * e * (r * .95 + .08), x * e, .19, LIGHT, "gold", 8, up=t)
                b.put(part, set_, studs=False)
                b.put("BodyGlow", stone, studs=False)
    H = M["Head"]
    out = TM @ LOOK
    q = TM @ (LOOK * .80) * 1.42 + TP
    q = q + out * (max(H.face(q + TM @ A((x, 0, 0)) + (TM @ A((0, .6, .8))) * z, out) @ out for x in (-.25, 0, .25) for z in (-.3, 0, .3)) - q @ out)
    third(b, "Head", "HeadGlow", q + out * .02, out, TM @ A((0, .6, .8)), .24, .42, LIGHT, "gold")
