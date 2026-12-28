"""CrystalWhale in the MIX look: the carved panes give way to a body of large calm cubes in three blues, windows of gold light with silver rims lie in its flanks, gills of light behind
the eye, plates of ice down its back, gold bands on the tusks, a cut edge on each fin"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.32
TILT = {"Head": -6, "Jaw": 6}
BARE = ("Head", "Jaw")
COUNT = 34
A = np.array
LIGHT = (255, 208, 84)
TOP, SIDE, LOW, BELLY, MOUTH = (22, 74, 186), (36, 112, 224), (74, 168, 246), (214, 236, 252), (34, 46, 122)
FROST = ((40, 104, 206), (92, 172, 244), (196, 232, 255))
BLUE = ((16, 58, 158), (40, 116, 228), (136, 206, 252))
DEEPICE = ((14, 48, 140), (30, 98, 210), (120, 200, 252))
P, K = A((0, -2.15, 3.45)), 1.30
hinge = A((0, -.15, -.35))
at = lambda *p: F.turn((-6, 0, 0)) @ A(p, float) * K + P                                                         # noqa: E731
jat = lambda *p: at(*(F.turn((12, 0, 0)) @ (A(p, float) - hinge) + hinge))                                       # noqa: E731
fin = [(1.25, -1.0, 2.75), (2.55, -.95, 2.25), (3.95, -.20, 2.35), (5.10, 1.15, 3.05), (5.75, 2.85, 4.25)]


def PAINT(part, place, way, colour):
    """level borders between the blues of the head"""
    if part != "Head" or np.abs(A(colour, float) - MOUTH).max() < 40:
        return colour
    return TOP if place[2] > 4.25 else SIDE if place[2] > 3.2 else LOW


def wipe(b, *names):
    for n in names:
        p = b.pet.parts[n]
        p.verts, p.faces, p.cols, p.uvs, p.seen = [], [], [], [], {}
        if hasattr(p, "sign"):
            p.sign = []


def block(lo, hi, cut, c):
    """a block with broken edges, lighter on top"""
    lo, hi, c = np.minimum(lo, hi), np.maximum(lo, hi), A(c, float)
    m, h = (lo + hi) / 2, (hi - lo) / 2
    row = lambda e, g: X.square(m + (0, 0, e), A((1.0, 0, 0)), A((0, 1.0, 0)), h[0] - g, h[1] - g, cut * 1.4)    # noqa: E731
    return X.rings([row(-h[2], cut), row(-h[2] + cut, 0), row(h[2] - cut, 0), row(h[2], cut)], [X.lighter(c, -.22), c, X.lighter(c, .22)])


def bands(rows):
    """rows = [(height, colour), ...] from above: clean borders between the blues"""
    def fn(c, n):
        out = np.tile(A(rows[-1][1], float), (len(c), 1))
        for z, col in rows[-2::-1]:
            out[c[:, 2] > z] = col
        return out
    return fn


def before(b):
    from beasts import _gear as G
    from beasts import _ice as I
    parts = b.pet.parts
    wipe(b, "Body", "BodyGlow", "Head", "HeadCore", "HeadGlow", "FinL", "FinR", "FinLGlow", "FinRGlow", "LidL", "LidR")
    X.drop(b, "HeadFace", lambda mid, col: max(col) < 60)
    small = F.curve([jat(*p) for p in ((1.24, -1.25, -.55), (1.74, -1.60, -.25), (1.86, -1.82, .32), (1.66, -1.88, .86))], 12)
    X.drop(b, "Jaw", lambda mid, col: np.linalg.norm(small.mean(0) - A(mid) * (np.sign(mid[0]), 1, 1)) < .8)      # the small tusk stood before its eye
    spine = [(0, -2.4, 3.40), (0, -1.4, 3.35), (0, -.2, 3.25), (0, 1.0, 3.25), (0, 2.0, 3.50), (0, 2.9, 3.95)]
    body = F.skin([F.loft(spine, [(1.62, 1.50, 1.42), (2.02, 1.70, 1.74), (2.06, 1.66, 1.74), (1.72, 1.42, 1.42), (1.24, 1.10, 1.04), (.78, .74, .68)], 9, square=.84)], 420, .06, 2, True)
    b.put("Body", body.paint(lambda c, n: bands([(4.30, TOP), (3.05, SIDE), (2.35, LOW), (0, BELLY)])(c - (0, 0, 1) * np.maximum(c[:, 1:2] - 1.2, 0) * .32, n)))
    I.bed(b, "Body", (0, -.55, 4.78), (0, -.04, 1), 2.05, 7, LIGHT, spread=52, wide=.25, seed=2)
    reef = [(0, (196, 112, 36)), (.55, (255, 190, 66)), (1, (255, 236, 160))]
    b.put("Body", G.coral((-1.74, .75, 4.0), (-1, .2, .75), 1.0, reef, 5, 3, (255, 255, 246)), studs=False)
    upper = F.hull([tuple(at(*q)) for q in ((.95, .70, 1.05), (1.0, -.70, 1.22), (1.42, .55, .25), (1.46, -.85, .15), (1.32, .4, -.40), (1.30, -.9, -.32), (.80, -2.35, 1.02), (1.02, -2.50, .15), (.98, -2.45, -.22), (.40, -3.05, .70), (.54, -3.25, .12), (.50, -3.18, -.16))], True)
    b.put("Head", F.skin([upper], 260, .06, 1, True).paint(lambda c, n: np.where((n[:, 2] < -.7)[:, None], A(MOUTH, float), bands([(4.35, TOP), (3.42, SIDE), (0, LOW)])(c, n))))
    b.put("Head", G.coral(at(.62, .20, 1.14), (.55, .10, 1), .95, reef, 5, 2, (255, 255, 246)), studs=False)
    line = [(-.42, -.05), (-.24, .19), (.08, .26), (.40, .16), (.36, -.10), (.0, -.21)]
    for s, tag in ((1, "L"), (-1, "R")):
        n = X.unit(F.turn((-6, 0, 0)) @ A((.86 * s, -.52, .02)))
        o = at(1.44 * s, -1.34, .16)
        r = X.unit(np.cross((0, 0, 1.0), n)) * -s
        r = r if r[0] * s > 0 else -r
        u = np.cross(n, r)
        u = u if u[2] > 0 else -u
        q = A([o + r * x + u * y for x, y in line])
        q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1]
        p = parts["Lid" + tag]
        b.put("Lid" + tag, F.Skin([q], [A((30, 92, 206), float)]))
        p.offs, p.way = [tuple(n) for _ in p.verts], (n, o)
        c = A(F.curve([A(v, float) * (s, 1, 1) for v in fin], 6))
        w, t = (.72, 1.20, 1.46, 1.36, .98, .46), (.36, .34, .28, .22, .16, .08)
        rows = []
        for i in range(6):                                  # one calm blade with a cut edge, in four long planes
            d = X.unit(c[min(i + 1, 6)] - c[max(i - 1, 0)])
            y_ = X.unit(np.cross((0, 0, 1.0), d)) * s
            z_ = X.unit(np.cross(d, y_)) * s
            z_ = z_ if z_[2] > 0 else -z_
            o_ = c[i] + (0, .06 * i, 0)
            rows.append([o_ + y_ * x * w[i] + z_ * z * t[i] for x, z in ((-1, 0), (-.80, 1), (.72, 1), (1, .1), (.72, -1), (-.80, -1))])
        rows = rows if s > 0 else [r[::-1] for r in rows]
        b.put("Fin" + tag, X.rings(rows, [SIDE, SIDE, LOW, (150, 212, 252), (226, 242, 254)]), studs=False)
        lie = lambda u, k: [(A(p) * (1 - u) + A(q) * u - (c[3] + (0, .18, 0))) * k + c[3] + (0, .18, 0) for p, q in zip(rows[2], rows[3])]      # noqa: E731, B023
        b.put("Fin" + tag + "Glow", X.rings([lie(.86, 1.0), lie(.88, 1.12), lie(.98, 1.12), lie(1.0, 1.0)], [LIGHT]), studs=False)      # one band of light round it

def dress(b, M):
    B, H = M["Body"], M["Head"]
    def window(part, glow, G_, p, out, r, seed, long=1.0):
        frame, light = X.panel(G_.face(p, out), out, r, LIGHT, DEEPICE, "silver", seed, long=long)
        b.put(part, frame, studs=False)
        b.put(glow, light, studs=False)
    q = lambda *p: H.into(at(*p))                                                                                # noqa: E731
    for s in (1, -1):                                       # one ledge of ice over each eye
        b.put("Head", X.seat(block(q(.92 * s, -2.20, .60), q(1.76 * s, -.52, .84), .07, TOP), H), studs=False)
        for y, z, r, i in ((-.62, 3.62, .48, 3), (.50, 3.50, .38, 4), (1.42, 3.62, .28, 5)):
            window("Body", "BodyGlow", B, (0, y, z), (s, 0, 0), r, i, .9)
        for i in range(3):                                  # gills of light in the cheek behind the eye
            a, z = at(1.4 * s, -.18 + .30 * i, .34 - .04 * i), at(1.4 * s, -.10 + .30 * i, -.22 + .05 * i)
            x = max(abs(H.face(p, (s, 0, 0))[0]) for p in (a, (a + z) / 2, z)) * s
            a, z = A((x, a[1], a[2])), A((x, z[1], z[2]))
            b.put("HeadGlow", X.beam(a, z, (s, 0, 0), (0, 1, 0), .06, .10, LIGHT), studs=False)
            for e in (-.10, .10):
                b.put("Head", X.beam(a + (0, e, .05), z + (0, e, -.05), (s, 0, 0), (0, 1, 0), .10, .07, FROST[1]), studs=False)
    ys = np.linspace(-2.30, -.30, 5)                        # a seam of light along the middle of its head, as on the carved one
    for y0, y1 in zip(ys, ys[1:]):
        z = max(H.face(at(0, y_, 1.0), (0, 0, 1))[2] for y_ in (y0, (y0 + y1) / 2, y1))
        a, e = at(0, y0 + .04, 1.0), at(0, y1 - .04, 1.0)
        b.put("HeadGlow", X.beam((.03 * s, a[1], z), (-.03 * s, e[1], z), (0, 0, 1), (1, 0, 0), .05, .13, LIGHT), studs=False)
    for y, w in ((2.62, .40), (2.04, .54), (1.42, .66), (.78, .74)):     # plates of ice down the back, the front one on top
        z = max(B.face((x, y + e, 3.5), (0, 0, 1))[2] for x in (0, w * .7) for e in (-.3, 0, .3))
        b.put("Body", X.plate((0, y - .36, z + .03), (0, .10, 1), (0, 1, 0), w, .84, FROST if w in (.40, .66) else BLUE, .11, .20, rivets=False), studs=False)
    d, m, l = X.tones("gold")
    for path, r in ((((1.06, -2.20, -.55), (1.56, -2.75, -.25), (1.62, -3.05, .60), (1.26, -3.05, 1.50)), .31),):
        for s in (1, -1):
            c = F.curve([jat(x * s, y, z) for x, y, z in path], 20)
            for i in (9, 12):
                k = r * K * (1 - (i / 20) ** 2.2)
                rows, cols = X.turned(c[i], c[i + 1] - c[i - 1], [(-.09, k * .9), (-.09, k * 1.18), (-.05, k * 1.30), (.05, k * 1.30), (.09, k * 1.18), (.09, k * .9)], [d, m, l, m, d, d], 8)
                b.put("Jaw", X.rings(rows, cols, loop=True), studs=False)
    for names, by in ((("FinL", "FinR"), (.016, .012, .012)), (("Head",), (.010, 0, 0))):      # no two parts keep a face in one plane
        for n in names:
            for v in b.pet.parts[n].verts:
                v += Vector(by)
