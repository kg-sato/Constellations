"""CosmicLion, the example for the voxel look: a white star lion that prowls and roars, a mane of night in long hard wedges, crown, cuffs, saddle cloth, a star on its tail.
    python tools/art/beasts_voxel/CosmicLion.py        writes assets/models/BeastsVoxel/CosmicLion.glb, .json; _studio.py draws it"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import A, Animal, ball, drop, sheet, star, tube, turn, unit  # noqa: E402
from _voxel import blade  # noqa: E402

COAT, UNDER, SOCK = (212, 189, 210), (168, 142, 178), (98, 72, 152)
GOLD, BRASS, SHINE = (246, 180, 52), (196, 122, 34), (255, 226, 130)
NIGHT, CLOTH, STAR = (44, 28, 104), (58, 42, 146), (120, 236, 255)
TONES = dict(coat=COAT, pale=(220, 206, 216), under=UNDER, sock=SOCK, ear=(214, 150, 196), root=(52, 32, 130))
LEGS = {"FL": ((.88, -1.35, 2.42), (1.12, -1.20, 1.46), (1.10, -1.98, .70), (1.12, -2.52)), "FR": ((-.88, -1.35, 2.42), (-1.12, -.66, 1.42), (-1.08, -.92, .70), (-1.10, -1.36)),
        "HL": ((.74, 1.55, 2.72), (.96, 1.12, 1.62), (.94, 2.12, .96), (.98, 1.84)), "HR": ((-.74, 1.55, 2.72), (-.96, .92, 1.62), (-.94, 1.72, .92), (-.98, 1.38))}
HAIR = (122, 58, 198)
# the body of the mane: (y, height of its middle, half width, up, down)
MASS = A([(-3.70, 3.10, .62, .80, .74), (-3.45, 3.14, .86, 1.18, .96), (-3.15, 3.18, 1.24, 1.52, 1.32), (-2.70, 3.18, 1.56, 1.70, 1.56), (-2.15, 3.14, 1.66, 1.68, 1.52), (-1.60, 3.08, 1.72, 1.46, 1.34),
          (-1.05, 3.02, 1.64, 1.16, 1.12), (-.40, 2.98, 1.26, .92, .92), (.80, 2.98, 1.0, .80, .85)])


def skin(y, g, out=0.0):
    """a place on the body of the mane; g = the way round it, 0 is up"""
    z, rx, up, down = (np.interp(y, MASS[:, 0], MASS[:, i]) for i in (1, 2, 3, 4))
    c, s = np.cos(g), np.sin(g)
    q = down + (up - down) * (.5 + .5 * np.clip(c * 1.6, -1, 1))
    return A(s * rx, y, z + c * q) + unit(A(s / rx, 0, c / q)) * out


def lock(y, g, long, lift, twist):
    """one lock walks over the body of the mane: flat back over the crown, more and more down behind the cheek -> places, the way in which it looks at each"""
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


def mane(a):
    """about 170 long wedges: rows round the head from back to front, broad strips from the forehead up and back, straight ones that hang from throat and chest"""
    r = np.random.default_rng(4)
    rings = [[skin(y, q, -.17) for q in 2 * np.pi * np.arange(16) / 16] for y in (-3.38, -3.2, -2.9, -2.3, -1.7, -1.25)]
    a.add("Mane", sheet(rings, np.tile(A(HAIR) * .34, (len(rings), 16, 1))))

    def add(p, u, wide, light=1.0, thick=.13):
        n = u[len(u) // 2]
        light *= r.uniform(.92, 1.08) * (.86 + .14 * n[2])
        a.add("Mane", blade(p, wide, u, A(HAIR) * light, thick, .28 if r.random() < .7 else .72, .20, r.uniform(.35, 1) * (1 if r.random() < .75 else -1), (1.0, .70, .34), (.40, 1.02, 1.10)))
    # from where, how many, how far round, length, half width, how far the points stand off
    for j, (y, n, half, long, wide, lift) in enumerate(((-1.78, 14, 132, 1.45, .185, .18), (-2.05, 16, 146, 1.75, .195, .22), (-2.34, 17, 152, 1.95, .200, .25), (-2.62, 17, 152, 2.00, .200, .25),
                                                       (-2.88, 17, 150, 1.90, .190, .25), (-3.10, 16, 146, 1.70, .180, .24), (-3.30, 16, 146, 1.45, .165, .21), (-3.50, 12, 138, 1.20, .165, .16))):
        for i in range(n):
            g = np.radians(-half + 2 * half * (i + .5 * (j % 2) + .25) / n) + r.normal() * .045
            if j == 7 and abs(g) < .9:                      # there the ears stand and the crown
                continue
            big = r.choice((.76, 1.0, 1.0, 1.26))
            p, u = lock(y + r.normal() * .05, g, long * big * r.uniform(.88, 1.10), lift * r.uniform(.5, 1.6), np.radians(r.normal() * 5))
            roll = np.radians(r.normal() * 8)
            u = unit(u * np.cos(roll) + np.cross(unit(np.gradient(p, axis=0)), u) * np.sin(roll))
            add(p, u, wide * (.72 + .28 * big) * r.uniform(.88, 1.12))
    for g, long, wide in ((-52, 1.7, .20), (52, 1.7, .20), (-34, 2.0, .23), (34, 2.0, .23), (-12, 1.9, .23), (12, 2.15, .24)):       # the sweep over the forehead
        p, u = lock(-3.56, np.radians(g), long, .20, np.radians(r.normal() * 3))
        add(p, u, wide, 1.04, .15)
    for y, n, half, z, long, wide in ((-2.34, 7, 1.15, 2.20, 1.00, .22), (-2.72, 7, 1.10, 2.34, 1.12, .22), (-3.06, 6, .92, 2.44, 1.08, .21), (-3.30, 5, .62, 2.52, .90, .18)):         # throat and chest
        for i in range(n):
            x = half * (-1 + 2 * (i + .5) / n) + r.normal() * .04
            out, t = unit(A(x * .55, -1, 0)), np.linspace(0, 1, 5)[:, None]
            p = A(x, y, z + .35 * (x / half) ** 2) + unit(A(x * .10, .10 + .05 * r.normal(), -1)) * t * long * r.choice((.8, 1, 1, 1.2)) * r.uniform(.92, 1.08) * (1 - .25 * abs(x) / half)
            add(p + out * .10 * np.sin(np.pi * t * .8), np.tile(out, (5, 1)), wide * r.uniform(.88, 1.14), .96)


def tail(a):
    line = [(0, 2.25, 3.22), (.10, 2.78, 2.86), (.45, 3.26, 2.62), (.86, 3.50, 2.86), (.95, 3.48, 3.30)]
    a.add("Tail", tube(line, [.20, .15, .125, .12, .12], [COAT, COAT, COAT, UNDER, SOCK], n=8, m=11))
    axis = lambda t: A(line[-1]) + A(0, .20 * t * t, t)     # the tuft is a brush of wedges that leans back      # noqa: E731
    r = np.random.default_rng(2)
    for at, n, long, out, light in ((-.12, 7, .84, .24, .86), (.02, 6, 1.04, .20, 1.0), (.26, 4, 1.04, .10, 1.14)):
        for i in range(n):
            g = 2 * np.pi * i / n + at * 5
            d, L = A(np.cos(g), np.sin(g), 0), long * r.uniform(.86, 1.12)
            p = [axis(at) + d * .04, axis(at + .33 * L) + d * out, axis(at + .68 * L) + d * out, axis(at + L) + d * out * .8]
            a.add("Tail", blade(p, .13, np.tile(d, (4, 1)), A(HAIR) * light, .06, .32, .20, .4))
    a.add("TailGlow", star(axis(1.50), (.3, -1, 0), (0, 0, 1), .34, .10, STAR, 4, .26))


def flat(a, part, faces, tone):
    """smooth planes in the paint of the coat: faces = lists of four corners"""
    V = A([p for f in faces for p in f])
    mid, F, N = V.mean(0), [], []
    for i in range(len(faces)):
        q = V[4 * i:4 * i + 4]
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        w = 1 if n @ (q.mean(0) - mid) > 0 else -1
        F.append(tuple(range(4 * i, 4 * i + 4))[::w])
        N += [n * w] * 4
    a.add(part, dict(V=V, F=F, C=a.paint(tone, V, A(N)), U=np.zeros((len(V), 2)), smooth=False, shared=True))


def head(a):
    h = a.head("cat", (0, -3.16, 3.16), k=.86, light=(28, 148, 240), gape=27, fine=.66, round=.27, brow=0, stair=False, bridge=.01, soft=1.35, see=.41, teeth=.86, nape=-.10, eye=(.47, -.93, .36, .42),
               corner=((.62, -1.04, -.36), (.78, -.92, -.34), (.86, -.84, -.28), (.90, -.77, -.18)))
    s = a.step * .541 * .66 / h.k                           # one step of the head in its own units
    h.slab([(-.90, .80, -.36, .80), (-.80, .80, -.36, .80), (-.79, .86, -.44, .91), (.55, .86, -.42, .91)], .24)
    h.ops[0] = h.ops.pop()                                  # in place of the kit's skull: a calm forehead, its corners in five rings
    h.box((-1.2, 1.2), (-2, -.50), (-.9, -.34), 0, cut=True)                                                    # the mouth opens as far as the cheek
    h.box((.36, .76), (-.50, .10), (-.98, -.2), .12, both=True)
    # the brow (the owner, 28 December: "the lions eyebrow ridge / bone structure isnt protruded enough"): two heavy slabs of bone that stand far out over the eye, a third behind them;
    # each has cut corners. It comes low at the nose, and its end hangs down before the temple
    for x, y, z0, z1 in ((16, 27, 10, 13.6), (14, 25, 14, 17), (10, 20.5, 17.4, 19.8)):
        h.box((.5 * s, x * s), ((1.6 - y) * s, -.5), (z0 * s, z1 * s), 0, both=True)
        h.box((.5 * s, (x - 1.6) * s), (-y * s, -.5), (z0 * s, z1 * s), 0, both=True)
        h.box((.5 * s, (x - 3) * s), (-(y + 1) * s, -.5), ((z0 + .8) * s, (z1 - .8) * s), 0, both=True)
    h.box((.5 * s, 5 * s), (-25.5 * s, -.5), (8 * s, 10.4 * s), 0, both=True)                                    # low at the nose: it looks grim
    h.box((16 * s, 19.4 * s), (-18 * s, -.2), (10 * s, 14.6 * s), 0, both=True)                                  # it runs on round the temple
    h.box((16 * s, 18.4 * s), (-15 * s, -.2), (14.6 * s, 17 * s), 0, both=True)
    h.box((12 * s, 19.4 * s), (-17.5 * s, -.4), (-3.4 * s, -.6 * s), 0, both=True)                               # the cheekbone, clear under the eye
    h.box((13 * s, 20.4 * s), (-15.5 * s, -.3), (-2.6 * s, 1.6 * s), 0, both=True)
    h.box((-.10, .10), (-1.0, -.5), (.44, .74), 0)
    h.box((-.6 * s, .6 * s), (-23.5 * s, -.5), (10.4 * s, 17 * s), 0)                                           # a shallow groove between the two halves
    for i in range(5):                                      # the cheek: small upright bars that step down to the jaw
        y, z = (-16 + 3 * i) * s, (4 - 3 * i) * s
        h.box((.5, (19, 19, 18, 18, 17)[i] * s), (y, y + 2 * s), (z - 5 * s, z), 0, both=True)
    q = h.snout
    # the white muzzle: two full lips of one calm form that step back evenly, in place of the kit's four small boxes
    at = min(i for i, o in enumerate(q.ops) if o[0] == "box" and o[4] == "pale")
    q.ops[:] = [o for o in q.ops if o[0] != "box" or o[4] != "pale"]
    n = len(q.ops)
    q.slab([(-1.04, .36, -.36, -.02), (-.98, .44, -.42, .02), (-.90, .51, -.46, .06), (-.72, .57, -.47, .08), (-.40, .58, -.44, .04), (-.16, .56, -.38, -.06)], .13, "pale")
    q.box((-.5 * q.h, .5 * q.h), (-1.2, -.98), (-.5, -.10), 0, cut=True)
    q.ops[at:at] = [q.ops.pop(n) for _ in range(len(q.ops) - n)]
    # the bridge of the nose is one slanted plane
    ring = lambda y, w0, z1, w1, z0: [q.at((x, y, z)) for x, z in ((-w1, z0), (-w0, z1), (w0, z1), (w1, z0))]    # noqa: E731
    f, b = ring(-.78, .27, .205, .29, -.10), ring(-.10, .22, .42, .25, -.10)      # its sides stand steep, so that they do not cut the steps beside them into splinters
    flat(a, "Head", [[f[i], f[i + 1], b[i + 1], b[i]] for i in range(3)] + [f], "coat")
    q.box((-.20, .20), (-1.03 - q.h, -.80), (.05, .15), 0, "nose")                                               # a second layer on the nose
    for x in (-.085, 0, .085):                              # grooves along the tongue
        a.add("JawFace", tube([h.jaw.at((x * w, y, z)) for w, y, z in ((1, -.25, .135), (1, -.55, .105), (.9, -.80, .115), (.6, -.95, .16))], [.016, .016, .014, .008], A(a.tones["tongue"]) * .52, h.jaw.R @ A(0, 0, 1), 4, 5))
    a.ear(h, "L", (.90, -.36, .80), k=.94), a.ear(h, "R", (.90, -.36, .80), k=.94)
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
    """a calm base, a second layer on it, four toes that are parted down to the ground, each of two layers"""
    R = turn(z=yaw * (1 if x > 0 else -1))
    b = a.block(part, (x, y, 0), R, .56)
    b.slab([(-.36 * k, .53 * k, .02, .50 * k), (.60 * k, .53 * k, .02, .50 * k), (.61 * k, .46 * k, .02, .44 * k), (.69 * k, .46 * k, .02, .44 * k)], .15, "sock")
    b.slab([(-.16 * k, .46 * k, .4 * k, .64 * k), (.54 * k, .46 * k, .4 * k, .64 * k)], .15, "sock")
    for u in (-.42, -.14, .14, .42):
        back = .07 if abs(u) > .3 else 0
        t = a.block(part, b.at((u * k, (-.44 + back) * k, 0)), R @ turn(z=u * 16), .39)
        for front, high in ((-.36, .36), (-.24, .47), (.02, .57)):
            t.box((-.105 * k, .105 * k), (front * k, .30 * k), (.0, high * k), 0, "sock")
        q = lambda *v: t.at(A(v) * k)                                                                           # noqa: E731, B023
        a.add(part, drop(q(0, -.24, .33), q(0, -.50, .0), .108 * k, .125 * k, R @ A(0, -.8, 1), GOLD, .28, 5, 8, 1.12))


def crown(a, h):
    at = lambda g, k, z: h.at((np.sin(g) * .62 * k, -.22 - np.cos(g) * .56 * k, 1.00 + z - .10 * np.cos(g)))      # noqa: E731
    up = h.R @ A(0, 0, 1)
    prof = ((.93, .0), (1.03, -.02), (1.08, .04), (1.03, .09), (1.03, .19), (1.08, .23), (1.03, .28), (.93, .26))
    a.add("Head", sheet([[at(2 * np.pi * i / 16, k, z) for k, z in prof] for i in range(17)], [[BRASS, GOLD, SHINE, GOLD, GOLD, SHINE, GOLD, BRASS]] * 17, True, True, (False, False)))
    for i, g in enumerate(np.radians((0, 38, -38, 76, -76))):
        long, w = (.60, .46, .46, .40, .40)[i], .17 if i else .21
        o, out = at(g, 1.02, .20), unit(at(g, 2, .2) - at(g, 1, .2))
        x = unit(np.cross(up, out))                         # a point like a spearhead, straight to its tip
        ring = lambda t, k: [o + up * t * long + out * (.05 * t) + x * u * w * k + out * v * .06 for u, v in ((-1, 0), (0, 1), (1, 0), (0, -1))]     # noqa: E731, B023
        a.add("Head", sheet([ring(-.12, .55), ring(.12, .62), ring(.40, 1.0), ring(1.0, .03)], np.clip([[A(c) * q for q in (.92, 1.1, .92, .8)] for c in (BRASS, BRASS, GOLD, SHINE)], 0, 255), False, True, (False, True)))
        if i:
            a.add("Head", ball(at(g, 1.09, .135), A(.07, .07, .085), STAR if i > 2 else (196, 84, 232), 6, 4))
    a.add("HeadGlow", star(at(0, 1.22, .36), h.R @ A(0, -1, .10), up, .34, .13, STAR, 4, .30))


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
    h = head(a)
    a.lean = (h, 1.0, .11, .13, .15, .22)
    mane(a), tail(a), crown(a, h), cuffs(a), cloth(a)
    for s, tag in ((1, "HL"), (-1, "HR")):                  # a star of gold on each haunch
        c = A(LEGS[tag][0]) * .62 + A(LEGS[tag][1]) * .38 + (0, .06, .30)
        c[0] = s * np.abs(a.cells["Leg" + tag][0].piece(a.paint)["V"][:, 0]).max()
        a.add("Leg" + tag, star(c, (s, 0, .05), (0, 0, 1), .34, .10, GOLD, 4, .30))
    return a


if __name__ == "__main__":
    build().save()
