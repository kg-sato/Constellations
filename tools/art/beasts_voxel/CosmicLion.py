"""CosmicLion, the example for the voxel look: a white star lion that prowls and roars, a mane of night in calm tiers of broad locks, crown, cuffs, saddle cloth, a star on its tail.
    python tools/art/turn.py tools/art/beasts_voxel/CosmicLion.py        writes assets/models/BeastsVoxel/CosmicLion.glb, .json; _studio.py draws it"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import A, Animal, ball, drop, sheet, star, tube, turn, unit  # noqa: E402
import _bare as BA  # noqa: E402
from _face import cat_face  # noqa: E402
from _voxel import Block, blade  # noqa: E402

COAT, UNDER, SOCK = (204, 180, 208), (168, 142, 178), (98, 72, 152)
GOLD, BRASS, SHINE = (246, 180, 52), (196, 122, 34), (255, 226, 130)
NIGHT, CLOTH, STAR = (44, 28, 104), (58, 42, 146), (120, 236, 255)
TONES = dict(coat=COAT, pale=(238, 230, 234), under=UNDER, sock=SOCK, ear=(214, 150, 196), root=(52, 32, 130))
LEGS = {"FL": ((.88, -1.35, 2.42), (1.12, -1.20, 1.46), (1.10, -1.98, .70), (1.12, -2.52)), "FR": ((-.88, -1.35, 2.42), (-1.12, -.66, 1.42), (-1.08, -.92, .70), (-1.10, -1.36)),
        "HL": ((.74, 1.55, 2.72), (.96, 1.12, 1.62), (.94, 2.12, .96), (.98, 1.84)), "HR": ((-.74, 1.55, 2.72), (-.96, .92, 1.62), (-.94, 1.72, .92), (-.98, 1.38))}
HAIR = (122, 58, 198)
ROOT, DEEP, VIOLET, ORCHID, LILAC = (46, 20, 92), (82, 34, 142), (126, 56, 196), (170, 92, 232), (214, 158, 250)
# the body of the mane: (y, height of its middle, half width, up, down)
MASS = A([(-3.75, 3.10, .60, 1.08, .74), (-3.45, 3.14, .94, 1.50, .96), (-3.15, 3.18, 1.28, 1.94, 1.32), (-2.70, 3.18, 1.60, 2.12, 1.56), (-2.15, 3.14, 1.70, 2.08, 1.52), (-1.60, 3.08, 1.74, 1.92, 1.34),
          (-1.05, 3.02, 1.66, 1.60, 1.12), (-.40, 2.98, 1.28, 1.14, .92), (.80, 2.98, 1.0, .82, .85)])
# the hair over the forehead, measured in the picture of the reference through its camera (_face.py): it stands almost straight up from the hairline, about a brow's width high, then rolls back into a dome
FRONT = A([(-3.62, 4.02), (-3.79, 4.42), (-3.82, 4.82), (-3.66, 5.16), (-3.28, 5.40), (-2.74, 5.52), (-2.14, 5.50), (-1.60, 5.34)])


def skin(y, g, out=0.0):
    """a place on the body of the mane; g = the way round it, 0 is up"""
    z, rx, up, down = (np.interp(y, MASS[:, 0], MASS[:, i]) for i in (1, 2, 3, 4))
    c, s = np.cos(g), np.sin(g)
    q = down + (up - down) * (.5 + .5 * np.clip(c * 1.6, -1, 1))
    return A(s * rx, y, z + c * q) + unit(A(s / rx, 0, c / q)) * out


def lock(y, g, long, lift, twist):
    """for _manes.py: one lock walks over the body of the mane: flat back over the crown, more and more down behind the cheek -> places, the way in which it looks at each"""
    n, p, ups, e = 7, [], [], 1e-3
    for i in range(n):
        t, q = i / (n - 1), skin(y, g)
        Y, G = (skin(y + e, g) - q) / e, (skin(y, g + e) - q) / e
        N = unit(np.cross(Y, G))
        N = N if N @ A(np.sin(g), 0, np.cos(g)) > 0 else -N
        p.append(q + N * (-.16 + (lift + .16) * t ** .8))
        ups.append(N)
        fall = np.radians(np.interp(np.cos(g), (-1, -.5, 0, .5, 1), (88, 74, 42, 18, 2)) + 18 * t + 26 * np.clip((-2.8 - y) / .7, 0, 1) * abs(np.sin(g))) + twist
        d = A(0, np.cos(fall), -np.sin(fall))
        d = unit(d - N * (d @ N)) * long / (n - 1)
        dy, dg = np.linalg.solve(A([(Y @ Y, Y @ G), (Y @ G, G @ G)]), A(d @ Y, d @ G))
        y, g = y + dy, g + dg
    return A(p), A(ups)


def walk(y, g, long, lift, n=9):
    """a line walks over the body of the mane: flat back over the crown, more and more down behind the cheek; under the throat it hangs free -> places, the way in which it looks at each"""
    p, ups, e, g0, y0 = [], [], 1e-3, g, y
    for i in range(n):
        t, q = i / (n - 1), skin(y, g)
        Y, G = (skin(y + e, g) - q) / e, (skin(y, g + e) - q) / e
        N = unit(np.cross(Y, G))
        N = N if N @ A(np.sin(g), 0, np.cos(g)) > 0 else -N
        p.append(q + N * lift * t ** .8)
        ups.append(N)
        fall = np.radians(np.interp(np.cos(g), (-1, -.5, 0, .5, 1), (88, 74, 42, 18, 2)) + 18 * t + 26 * np.clip((-2.8 - y) / .7, 0, 1) * abs(np.sin(g)))
        d = A(0, np.cos(fall), -np.sin(fall))
        d = unit(d - N * (d @ N)) * long / (n - 1)
        dy, dg = np.linalg.solve(A([(Y @ Y, Y @ G), (Y @ G, G @ G)]) + np.eye(2) * 1e-6, A(d @ Y, d @ G))
        y, g = y + dy, g + dg
    t = np.linspace(0, 1, n)[:, None]
    o, out = skin(y0, g0), unit(A(np.sin(g0) * .55, -.62, -.12))
    free = o + unit(A(np.sin(g0) * .16, .16, -1)) * t * long * .84 + out * (lift * 1.5 * np.sin(np.pi * .62 * t))
    w = np.clip((abs(g0) - np.radians(108)) / np.radians(40), 0, 1)
    w = w * w * (3 - 2 * w)
    return A(p) * (1 - w) + free * w, unit_rows(A(ups) * (1 - w) + out * w)


def unit_rows(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def pleat(a, left, mid, right, high, thick, tones, cut=.60, part="Mane"):
    """one broad lock of a tier: a closed piece with a ridge down its middle. Its sides are lines that it shares with its neighbours, so that no gap opens between them; past the share `cut` it runs out into one point.
    left, mid, right = (places, ways out)"""
    n = len(mid[0])
    t = np.linspace(0, 1, n)
    line = lambda q, s: np.stack([np.interp(s, t, c) for c in q.T], -1)                                         # noqa: E731
    ts = np.r_[np.linspace(0, cut, 5), cut + (1 - cut) * .5, 1.0]
    rings, cols = [], []
    m = mid[0] + mid[1] * high * np.interp(t, (0, .25, .7, 1), (.5, 1, 1, .35))[:, None]
    tone = lambda s: A([np.interp(s, np.linspace(0, 1, len(tones)), c) for c in A(tones).T])                    # noqa: E731
    for s in ts:
        k = np.clip((s - cut) / (1 - cut), 0, 1)
        top, u = line(m, s), line(mid[1], s)
        l, r = (line(q[0], min(s, cut)) * (1 - k) + line(m, 1.0) * k for q in (left, right))
        w = thick * (1 - .85 * k)
        rings.append(A([l - u * w, l, top, r, r - u * w]))
        c = tone(s)
        cols.append(A([c * .62, c * .90, c, c * .90, c * .62]))
    a.add(part, BA.loft(rings, cols))


def tier(a, y, n, half, long, lift, high, thick, tones, sizes=(1.0,), cut=.60, bow=0.0, skip=None):
    """one calm round of the mane: broad locks side by side, the same on both sides. y = where on the head it begins, half = how far round it reaches (degrees), bow = how far it begins farther back at the crown"""
    edge = np.radians(np.linspace(-half, half, n + 1))
    at = lambda g: y + bow * np.clip(np.cos(g), 0, 1) ** 2                                                      # noqa: E731
    sides = [walk(at(g), g, long, lift) for g in edge]
    for i in range(n):
        g = (edge[i] + edge[i + 1]) / 2
        if skip and skip(g):
            continue
        k = sizes[min(i, n - 1 - i) % len(sizes)]
        pleat(a, sides[i], walk(at(g), g, long * k, lift * 1.25), sides[i + 1], high, thick, tones, cut)


def quiff(a, tones):
    """the hair over the forehead: five broad strips side by side that rise from the hairline and roll back into a dome"""
    side = np.gradient(FRONT, axis=0)
    out = np.stack([-side[:, 1], side[:, 0]], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(FRONT, axis=0), axis=1))]
    t = np.linspace(0, 1, 9)

    def line(x0, long, lift=0.0):
        k = abs(x0) / .60
        q = np.stack([np.interp(t * s[-1] * long, s, c) for c in FRONT.T], 1) - A(FRONT[0])
        o = np.stack([np.interp(t * s[-1] * long, s, c) for c in out.T], 1)
        q = q * (1, 1 - .30 * k ** 2.2) + A(FRONT[0]) + (.12 * k ** 2, -.06 * k ** 2)
        u = unit_rows(np.c_[np.full(9, x0 * 1.1), o])
        return np.c_[x0 * (1 + .55 * t ** 1.2), q] + u * lift, u
    edge = np.linspace(-.60, .60, 6)
    for i in range(5):
        x = (edge[i] + edge[i + 1]) / 2
        pleat(a, line(edge[i], 1.0), line(x, (.92, 1.0, 1.0, 1.0, .92)[i], .04), line(edge[i + 1], 1.0), .10, .22, tones, .74)



def mane(a):
    """fewer, larger masses (the owner, 30 December: "mane still looks a bit off"): four calm tiers of broad locks that lie side by side without a gap, each running from night at its root to violet at its points"""
    rings = [[skin(y, q, -.17) for q in 2 * np.pi * np.arange(16) / 16] for y in (-3.38, -3.2, -2.9, -2.3, -1.7, -1.25)]
    a.add("Mane", sheet(rings, np.tile(A(ROOT) * .8, (len(rings), 16, 1))))
    tier(a, -1.95, 14, 180, 1.75, .10, .13, .22, (ROOT, DEEP, VIOLET), (1.0, .88, 1.06))
    tier(a, -2.55, 14, 180, 1.80, .20, .14, .24, (ROOT, DEEP, VIOLET, ORCHID), (.90, 1.05, .96))
    tier(a, -3.08, 13, 180, 1.55, .24, .13, .22, (DEEP, VIOLET, ORCHID), (1.0, .90, 1.06))
    tier(a, -3.24, 14, 180, 1.35, .24, .12, .20, (DEEP, VIOLET, ORCHID), (.94, 1.04), skip=lambda g: abs(g) < .9)
    tier(a, -3.64, 12, 180, .80, .14, .09, .16, (VIOLET, ORCHID, LILAC), (1.0, .92), skip=lambda g: abs(g) < 1.0)
    tier(a, -3.42, 14, 180, 1.12, .20, .11, .18, (DEEP, VIOLET, ORCHID, LILAC), (1.0, .92), skip=lambda g: abs(g) < .80)
    quiff(a, (VIOLET, VIOLET, ORCHID, VIOLET))


def tail(a):
    line = [(0, 2.25, 3.22), (.10, 2.78, 2.86), (.45, 3.26, 2.62), (.86, 3.50, 2.86), (.95, 3.48, 3.30)]
    a.add("Tail", tube(line, [.20, .15, .125, .12, .12], [COAT, COAT, COAT, UNDER, SOCK], n=8, m=11))
    axis = lambda t: A(line[-1]) + A(0, .20 * t * t, t)     # noqa: E731
    for at, n, long, out, tones in ((-.16, 7, .92, .27, (ROOT, DEEP, VIOLET)), (.06, 6, 1.12, .20, (DEEP, VIOLET, ORCHID)), (.40, 5, .94, .10, (VIOLET, ORCHID, LILAC))):       # the tuft: three rounds of the same broad locks
        def side(g, q=1.0):
            d = A(np.cos(g), np.sin(g), 0)
            t = np.linspace(0, 1, 9)
            r = np.interp(t, (0, .30, .62, 1), (.05, 1.0, .92, .30)) * out                                       # noqa: B023
            return A([axis(at + long * q * v) + d * w for v, w in zip(t, r)]), np.tile(d, (9, 1))                # noqa: B023
        for i in range(n):
            g = [2 * np.pi * (i + k) / n + at * 5 for k in (0, .5, 1)]
            pleat(a, side(g[0]), side(g[1]), side(g[2]), .035, .05, tones, .55, part="Tail")
    a.add("TailGlow", star(axis(1.50), (.3, -1, 0), (0, 0, 1), .34, .10, STAR, 4, .26))


def head(a):
    """the face by its measured proportions (_face.py); -> the head's frame"""
    h = cat_face(a, a.hinge["Jaw"] + (0, .02, .06), B=1.12)
    for tag in "LR":
        a.ear(h, tag, (.655, 1.46, .37), k=.70, rot=(-20, 38, 22))
    return h


def legs(a):
    """shoulder, upper arm, elbow, forearm, thigh, knee and heel are boxes and flat plates of their own: calm faces, cut corners, a straight groove between them"""
    e = .72
    for tag, (h, k, c, f) in LEGS.items():
        h, k, c = A(h), A(k), A(c)
        s, up, low = 1 if h[0] > 0 else -1, "Leg" + tag, "Shin" + tag

        def limb(part, a0, z0, rows, plates, before=0.0, tone="coat", **own):
            """rows = (from, to, inside, outside, front, back): each stretch keeps its size; plates = (from, to, how far out, front, back)"""
            b = a.limb(part, a0, z0, [(t, *q) for t0, t1, *q in rows for t in (t0, t1 - .001)], (), e, before, tone, **own)
            L = np.linalg.norm(A(z0) - a0) + before
            for t0, t1, o, f_, k_ in plates:
                b.plate((.05 * s, o * s), (t0 * L, t1 * L), (-f_, k_), .24, tone)                                # noqa: B023
            return b, L
        if tag[0] == "F":
            limb(up, h + (.03 * s, .02, .78), k + (0, 0, -.08), [(0, .08, .34, .36, .50, .52), (.08, .60, .38, .44, .66, .66), (.60, 1.06, .35, .41, .52, .50)],
                 [(-.04, .57, .54, .60, .60), (.63, .99, .52, .44, .42)], rc=2.8)
            a.reach.append((h[1], abs(h[0]) + .54))
            b, L = limb(low, k, c, [(0, .62, .33, .37, .40, .42), (.62, 1.14, .32, .34, .36, .36)], [(.33, .52, .46, .30, .32)], .28, rc=2.0, sock=.82)
            b.box((-.05, .05), (.24 * L, .60 * L), (-9, -.31), 0, cut=True)                                      # the long groove down its front
            b.box((-.22, .22), (.0, .19 * L), (.3, .56), 0)                                                      # the elbow behind
        else:
            limb(up, h + (0, .06, .62), k + (0, 0, -.06), [(0, .05, .32, .36, .56, .58), (.05, .12, .35, .42, .70, .72), (.12, .76, .38, .46, .84, .80), (.76, 1.14, .35, .42, .56, .46)],
                 [(.12, .759, .55, .60, .56), (.79, 1.08, .53, .46, .36)], rc=3.8)
            limb(low, k, c, [(0, .84, .32, .35, .39, .41), (.84, 1.10, .28, .31, .30, .32)], [(.36, .74, .43, .27, .30)], .24, rc=2.0, sock=.86)
            b, L = limb(low, c + (0, .02, .10), A(f[0], f[1] + .16, .34), [(0, 1.1, .30, .32, .29, .31)], (), .10, "sock", rc=1.4)
            b.box((-.18, .18), (-.02, .28), (.2, .40), 0, "sock")                                               # the heel
        paw(a, low, *f, 1.0 if tag[0] == "F" else .94, 5 if tag[0] == "F" else 4)


def paw(a, part, x, y, k, yaw):
    """the feet that all animals of the game have (_bare.py), in the colour of its socks, its claws gold"""
    a.add(part, *BA.paw_blocks(x, y + .12, [u * k for u in (-.42, -.14, .14, .42)], .13 * k, SOCK, GOLD, .58 * k, 1.26 * k, 1.24 * k, 1.5, yaw=yaw * (1 if x > 0 else -1)))


def crown(a, h):
    """it hovers over the mane (the owner, 28 December: "we can have the crown float / hover over instead if need be with animations there too"), a part of its own that floats"""
    c, k = A(0, -2.84, 5.92), 1.0
    h = Block(c - turn(x=-4) @ A(0, -.22, 1.10) * k, turn(x=-4), 1, False, k)
    a.new = {"Crown": dict(parent="Head", kind="part", motion="reign", pivot=c), "CrownGlow": dict(parent="Crown", kind="glow", motion="glow")}
    at = lambda g, k, z: h.at((np.sin(g) * .62 * k, -.22 - np.cos(g) * .56 * k, 1.00 + z - .10 * np.cos(g)))      # noqa: E731
    up = h.R @ A(0, 0, 1)
    prof = ((.93, .0), (1.03, -.02), (1.08, .04), (1.03, .09), (1.03, .19), (1.08, .23), (1.03, .28), (.93, .26))
    a.add("Crown", sheet([[at(2 * np.pi * i / 16, k, z) for k, z in prof] for i in range(17)], [[BRASS, GOLD, SHINE, GOLD, GOLD, SHINE, GOLD, BRASS]] * 17, True, True, (False, False)))
    for i, g in enumerate(np.radians((0, 38, -38, 76, -76))):
        long, w = (.60, .46, .46, .40, .40)[i], .17 if i else .21
        o, out = at(g, 1.02, .20), unit(at(g, 2, .2) - at(g, 1, .2))
        x = unit(np.cross(up, out))                         # a point like a spearhead, straight to its tip
        ring = lambda t, k: [o + up * t * long + out * (.05 * t) + x * u * w * k + out * v * .06 for u, v in ((-1, 0), (0, 1), (1, 0), (0, -1))]     # noqa: E731, B023
        a.add("Crown", sheet([ring(-.12, .55), ring(.12, .62), ring(.40, 1.0), ring(1.0, .03)], np.clip([[A(c) * q for q in (.92, 1.1, .92, .8)] for c in (BRASS, BRASS, GOLD, SHINE)], 0, 255), False, True, (False, True)))
        if i:
            a.add("Crown", ball(at(g, 1.09, .135), A(.07, .07, .085), STAR if i > 2 else (196, 84, 232), 6, 4))
    a.add("CrownGlow", star(at(0, 1.22, .36), h.R @ A(0, -1, .10), up, .34, .13, STAR, 4, .30))


def cuffs(a):
    for tag, (h, k, w, f) in LEGS.items():
        if tag[0] == "F":
            at, R = a.ring("Shin" + tag, k, w, .60, .45, .47, .30, band=CLOTH)
            c, n, S = at(0, -.50, .15), -R[:, 2], np.stack([R[:, 0], -R[:, 2], R[:, 1]], 1)
            a.add("Shin" + tag, ball(c, A(.155, .07, .155), GOLD, 8, 5, S), ball(c + n * .055, A(.105, .06, .105), STAR, 6, 5, S))
        else:
            a.ring("Shin" + tag, A(w) + (0, .02, .1), (f[0], f[1] + .16, .34), .30, .38, .39, .17, band=GOLD)


def cloth(a):
    """the saddle cloth: it lies on back and flanks, three points a side, a hem of gold"""
    y0, y1, m = -.50, .66, 11                               # it ends before the thigh, which swings under it
    ys = np.linspace(y0, y1, m)
    side = [(1.27, 3.02), (1.26, 3.36), (1.10, 3.62), (.72, 3.85), (0, 3.92)]
    line = lambda y: (2.78 - .34 * abs(np.sin(np.pi * 3 * (y - y0) / (y1 - y0))) ** .75)                         # noqa: E731
    rows, cols = [], []
    for y in ys:
        half = [(1.29, line(y)), (1.285, (line(y) + 3.02) / 2), *side]
        ring = half + [(-x, z) for x, z in half[-2::-1]]
        rows.append([(x, y, z) for x, z in ring])
        c = [A(NIGHT) * 1.0, A(CLOTH), A(CLOTH), A(CLOTH) * 1.05, A(CLOTH) * 1.10, A(CLOTH) * 1.15, A(CLOTH) * 1.18]
        cols.append(c + c[-2::-1])
    a.add("Body", sheet(rows, np.clip(cols, 0, 255), True, False, (False, False)))         # one skin only: its edges are hidden in the hem
    for s in (1, -1):
        hem = [(s * 1.30, y, line(y)) for y in np.linspace(y0, y1, 19)]
        a.add("Body", tube(hem, [.052] * 19, GOLD, (1, 0, 0), 5, 19))
        for i in range(3):
            y = y0 + (y1 - y0) * (i + .5) / 3
            a.add("Body", drop((s * 1.31, y, 2.46), (s * 1.32, y, 2.14), .07, .07, (s, 0, 0), SHINE, .0, 4, 6))
        a.add("Body", star((s * 1.30, (y0 + y1) / 2, 3.02), (s, 0, 0), (0, 0, 1), .30, .06, SHINE, 4, .30))
    for y in (y0, y1):
        hem = [(1.30, y, line(y)), (1.31, y, 3.0), *[(x + .02, y, z + .02) for x, z in side[1:]]]
        a.add("Body", tube(hem + [(-x, a, z) for x, a, z in hem[-2::-1]], [.052] * (2 * len(hem) - 1), GOLD, (0, 1, 0), 5, 17))


def build():
    a = Animal("CosmicLion", TONES, step=.125)
    a.trunk([(-2.40, .72, 2.20, 3.28), (-2.05, .98, 1.98, 3.52), (-1.30, 1.06, 1.92, 3.64), (-.40, 1.06, 1.96, 3.62), (.25, .96, 2.10, 3.54), (.90, .92, 2.20, 3.56), (1.50, .99, 2.20, 3.64), (1.95, .96, 2.24, 3.58),
             (2.25, .88, 2.32, 3.44), (2.46, .74, 2.46, 3.22)], (), (), (-.70, 1.86, .33, 3.78), (.9, .9, 2.18), 4.2)
    legs(a)
    h = a.face = head(a)
    mane(a), tail(a), crown(a, h), cuffs(a), cloth(a)
    for s, tag in ((1, "HL"), (-1, "HR")):                  # a star of gold on each haunch
        c = A(LEGS[tag][0]) * .62 + A(LEGS[tag][1]) * .38 + (0, .06, .30)
        c[0] = s * np.abs(a.cells["Leg" + tag][0].piece(a.paint)["V"][:, 0]).max()
        a.add("Leg" + tag, star(c, (s, 0, .05), (0, 0, 1), .34, .10, GOLD, 4, .30))
    return a


if __name__ == "__main__":
    build().save()
