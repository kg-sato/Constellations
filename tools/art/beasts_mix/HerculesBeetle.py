"""HerculesBeetle in the MIX look: legs like the beams of a siege engine, plates of black steel with golden rims on thigh and shin, golden clasps; the wing cases are laid
out of plates, gold round a dark field"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.0
LEAN, COUNT = 3, 36
TILT = {"Head": -7}
A = np.array
SHELL = A((62, 52, 72.0))
STEEL = ((30, 24, 36), (74, 62, 86), (255, 206, 92))
LEGS = {}
for s_, t_ in ((1, "L"), (-1, "R")):
    LEGS["F" + t_] = A(((1.35 * s_, -.85, 1.75), (2.75 * s_, -1.65 - .3 * s_, 2.55), (3.35 * s_, -2.35 - .3 * s_, 0)))
    LEGS["H" + t_] = A(((1.45 * s_, 1.55, 1.45), (2.85 * s_, 2.35 + .3 * s_, 2.15), (3.35 * s_, 3.35 + .3 * s_, 0)))


# the wing case as in tools/art/beasts/HerculesBeetle.py: its curve, how it is opened, and the tilt of the whole body
Y = (-.25, .35, 1.2, 2.2, 3.1, 3.75)
WIDE = lambda y: np.interp(y, Y, (1.62, 1.98, 2.10, 1.86, 1.22, .30))                                             # noqa: E731
HIGH = lambda y: np.interp(y, Y, (1.32, 1.62, 1.70, 1.42, .90, .20))                                              # noqa: E731
OLIVE, PALE, FIELD = A((226, 180, 52.0)), A((255, 226, 118.0)), A((70, 52, 64.0))


def place(a, y, up=0.0):
    q = np.radians(a)
    return A(((WIDE(y) + up) * np.sin(q), y, 1.95 + (HIGH(y) + up) * np.cos(q)))


def case(s):
    """one wing case of plates with broken edges"""
    got = []
    ys = np.r_[-.25, .35, 1.0, 1.7, 2.4, 3.1, 3.70]
    for a0, a1 in ((4, 16), (16, 45), (45, 74), (74, 92), (92, 108)):
        for y0, y1 in zip(ys, ys[1:]):
            dark = 16 <= a0 < 74 and .35 <= y0 < 3.0
            row = lambda up, k: [place((a0 + a1) / 2 + (a1 - a0) / 2 * a * k, (y0 + y1) / 2 + (y1 - y0) / 2 * c * k, up) for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]      # noqa: E731, B023
            base = FIELD if dark else OLIVE
            lift = .02 if dark else .05
            p = X.rings([row(-.20, .98), row(lift - .05, .98), row(lift, .86)], [X.lighter(base, -.2), X.lighter(base, .30) if dark else PALE, base])
            hinge = A((.30, -.30, 3.1))
            for i, q in enumerate(p.q):
                q = F.move((np.asarray(q), []), rot=(3, -5, -5), about=hinge)
                q = F.move(q, rot=(-13, 0, 0), about=A((0, .8, 2.0)))[0]
                p.q[i] = (q if s > 0 else q[::-1] * A((-1, 1, 1))).view(X.Kept)
            got.append(p)
    return got


def large(b, part, least, which=lambda mid, col: True):
    """takes the hard pieces out of a part that are longer than `least`"""
    p = b.pet.parts[part]
    v = A([tuple(q) for q in p.verts])
    gone = set()
    for g in X.groups_of(p.faces):
        w = v[sorted({j for i in g for j in p.faces[i]})]
        if np.ptp(w, 0).max() > least and which((w.min(0) + w.max(0)) / 2, np.mean([p.cols[i] for i in g], 0)):
            gone |= set(g)
    p.faces, p.cols, p.uvs = ([x for i, x in enumerate(k) if i not in gone] for k in (p.faces, p.cols, p.uvs))
    p.sign = [False] * len(p.faces)


def before(b):
    for n in ("WingL", "WingR"):
        p = b.pet.parts[n]
        on = [i for i, u in enumerate(p.uvs) if not u]
        p.faces, p.cols, p.uvs = ([x[i] for i in on] for x in (p.faces, p.cols, p.uvs))
        p.sign = [False] * len(on)
    for tag in LEGS:
        for n in ("Leg", "Shin"):
            large(b, n + tag, .80, lambda mid, col: col[0] < 125 and col[2] > col[0])


def axes(a, z):
    t = X.unit(z - a)
    x = X.unit(np.cross(t, (0, 0, 1.0)))
    return t, x, np.cross(x, t)                             # along, level, away from the ground


def bar(a, z, ra, rz, colour):
    """a limb between two joints: a square beam that is thickest in its upper third"""
    t, x, y = axes(a, z)
    n = np.linalg.norm(z - a)
    ro = lambda q, r: X.square(a + t * n * q, x, y, r, r, r * .28)                                               # noqa: E731
    return X.rings([ro(0, ra * .84), ro(.08, ra * 1.06), ro(.44, ra * 1.06), ro(.50, ra * .88), ro(.93, rz), ro(1, rz * .8)], [X.lighter(colour, .22), colour, X.lighter(colour, .16), colour, X.lighter(colour, .22)])


def clasp(a, z, q, r, h, metal="gold"):
    """a square golden ring round a beam"""
    t, x, y = axes(a, z)
    p = a + (z - a) * q
    d, m, l = X.tones(metal)
    ro = lambda e, g: X.square(p + t * e, x, y, r + g, r + g, r * .28)                                           # noqa: E731
    return X.rings([ro(-h, -.06), ro(-h, .05), ro(-h * .7, .10), ro(-h * .4, .05), ro(h * .4, .05), ro(h * .7, .10), ro(h, .05), ro(h, -.06)], [d, l, m, d, m, l, m, d], loop=True)


def dress(b, M):
    b.put("WingL", *case(1), studs=False)
    b.put("WingR", *case(-1), studs=False)
    for tag, (h, k, e) in LEGS.items():
        foot = k + (e - k) * .90
        t, x, y = axes(h, k)
        b.put("Leg" + tag, bar(h - t * .15, k, .50, .36, SHELL), X.plate(h + t * .42 + y * .55, y, t, .40, .92, STEEL, .10, .22, rivets=False), clasp(h, k, .80, .40, .11), studs=False)
        t, x, y = axes(k, foot)
        knee = X.rings([X.square(k + A((0, 0, 1)) * z, A((1.0, 0, 0)), A((0, 1.0, 0)), .42 * g, .42 * g, .13) for z, g in ((-.44, .8), (-.34, 1.04), (.34, 1.04), (.44, .8))], [X.lighter(SHELL, .3), SHELL, X.lighter(SHELL, .3)])
        b.put("Shin" + tag, knee, bar(k, foot, .40, .24, SHELL), X.plate(k + t * .30 + y * .45, y, t, .30, .98, STEEL, .09, .26, rivets=False), clasp(k, foot, .74, .30, .10), X.stud(k + (0, 0, .43), (0, 0, 1), .17, "gold", 8), studs=False)
