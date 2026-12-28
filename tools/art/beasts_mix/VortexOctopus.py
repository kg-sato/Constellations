"""VortexOctopus in the MIX look: every arm is a chain of blocks that lie along its bend (cubes that all lie straight make crumbs of a thin arm), with square golden clasps and a set stone; the galaxy
on its brow lies in a dark medallion"""
import numpy as np

import _fine as X
import _s10_abyss as W
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", .72, 1.45
LEAN, SIZE = 2, {"Head": .78}
A = np.array
LIGHT = (255, 222, 110)
VIOLET, NIGHT, PINK = (112, 62, 222), (52, 28, 124), (255, 112, 204)
gold = lambda mid, col: col[0] > 140 and col[0] - col[2] > 80                                                   # noqa: E731
# the lines of its arms, as in tools/art/beasts/VortexOctopus.py: path, widths, places, axis, way of the cups, place of the band
GRIP = [(.62, -.55, 3.15), (1.75, -1.35, 2.75), (3.10, -1.75, 3.10), (3.95, -1.70, 4.40), (3.65, -1.60, 5.75), (2.65, -1.65, 6.10), (2.15, -1.85, 5.35), (2.55, -2.10, 4.80)]
WHIP = [(-.62, -.55, 3.15), (-1.85, -1.35, 2.65), (-3.20, -1.70, 2.95), (-4.05, -1.55, 4.15), (-3.85, -1.45, 5.55), (-3.05, -1.70, 6.45), (-2.15, -2.25, 6.55), (-1.75, -2.75, 6.05)]
ARMS = {1: (GRIP, .54, .11, 15, (0, 1, 0), lambda k: A((2.92, -1.78, 5.15)) - F.curve(GRIP, 15)[k] if k > 5 else A((0, -.3, -1.0)), .30),
        8: (WHIP, .54, .20, 15, (0, 1, 0), lambda k: A((-2.2, -1.9, 4.6)) - F.curve(WHIP, 15)[k] if k > 5 else A((0, -.3, -1.0)), .30)}
for i_, a0 in enumerate((338, 28, 78, 128, 178, 218), 2):
    a_ = np.radians(a0 + A((0, 14, 34, 58, 82, 104, 118)))
    r_ = A((.70, 1.45, 2.25, 3.00, 3.55, 3.70, 3.30)) * (1.0 if i_ % 2 else .90)
    ARMS[i_] = (np.c_[np.cos(a_) * r_, np.sin(a_) * r_, A((3.10, 2.75, 1.85, 1.05, .70, .95, 1.55)) + (.0 if i_ % 2 else .22)], .52, .10, 11, (0, 0, 1), lambda k: A((0, 0, -1.0)), .34)


def carry(b, a, z, which):
    """a beak is no tooth: these pieces go from the part of the teeth to the head itself, so that they stay where they are"""
    p, q = b.pet.parts[a], b.pet.parts[z]
    v = A([tuple(x) for x in p.verts])
    ids = set()
    for g in X.groups_of(p.faces):
        w = v[sorted({j for i in g for j in p.faces[i]})]
        if which((w.min(0) + w.max(0)) / 2, np.ptp(w, 0).max()):
            ids |= set(g)
    n = len(q.verts)
    q.sign = list(getattr(q, "sign", [False] * len(q.faces))) + [False] * len(ids)
    q.verts += [x.copy() for x in p.verts]
    q.faces += [tuple(j + n for j in p.faces[i]) for i in sorted(ids)]
    q.cols += [p.cols[i] for i in sorted(ids)]
    q.uvs += [False] * len(ids)
    p.faces, p.cols, p.uvs = ([x for i, x in enumerate(k) if i not in ids] for k in (p.faces, p.cols, p.uvs))


def before(b):
    carry(b, "HeadFace", "Head", lambda mid, size: True)
    for i in ARMS:                                          # the skin of the arms goes, the cups and the lights stay
        p = b.pet.parts["Tentacle%d" % i]
        X.drop(b, "Tentacle%d" % i, gold)
        on = [j for j, u in enumerate(p.uvs) if not u]
        p.faces, p.cols, p.uvs = ([x[j] for j in on] for x in (p.faces, p.cols, p.uvs))
        p.sign = [False] * len(on)
    X.drop(b, "BodyGlow", lambda mid, col: True)


def shades(c):
    return X.lighter(c, -.34), A(c, float), X.lighter(c, .26)


def corners(p, x, y, hx, hy, cut):
    """the section of a block: with cut corners, or (cut = 0) a plain square for the many small ones"""
    return X.square(p, x, y, hx, hy, cut) if cut else [p + x * a * hx + y * c * hy for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]


def block(p, x, y, t, hx, hy, long, colour, k=1.0, cut=.26):
    """one block of an arm, k = how much narrower its far end is"""
    d, m, l = shades(colour)
    ro = lambda z, g: corners(p + t * z, x, y, hx * g, hy * g, cut * min(hx, hy) * g)                           # noqa: E731
    return X.rings([ro(-long / 2, .84), ro(-long * .38, 1), ro(long * .38, k), ro(long / 2, .84 * k)], [l, m, l])


def clasp(p, x, y, t, hx, hy, h, metal="gold"):
    """a square ring round an arm: two rims and a groove"""
    d, m, l = X.tones(metal)
    ro = lambda z, g: X.square(p + t * z, x, y, hx + g, hy + g, .26 * min(hx, hy))                               # noqa: E731
    return X.rings([ro(-h, -.06), ro(-h, .05), ro(-h * .78, .11), ro(-h * .5, .05), ro(h * .5, .05), ro(h * .78, .11), ro(h, .05), ro(h, -.06)], [d, l, m, d, m, l, m, d], loop=True)


def dress(b, M):
    for i, (path, r0, r1, m, up, down, at) in ARMS.items():
        name = "Tentacle%d" % i
        _, c, w = W.tentacle(path, r0, r1, m, 7, up, .75)
        n = len(c) - 1
        for k in range(n):
            t = c[k + 1] - c[k]
            long = np.linalg.norm(t)
            t = t / long
            d = down(k)
            d = X.unit(d - t * (d @ t))
            x, p = np.cross(t, d), (c[k] + c[k + 1]) / 2
            r, z = (w[k] + w[k + 1]) / 2, max(w[k + 1], r1 * .8) / max(w[k], 1e-6)
            tone = NIGHT if k % 3 == 1 and k > 4 else F.mix(A(VIOLET, float), A(PINK, float), np.clip((k - m * .55) / (m * .45), 0, 1) * .6)
            p = p - d * r * .09                             # flat below, so that the cups stand out
            piece = block(p, x, d, t, r * .98, r * .83, long * 1.14, tone, max(z, .72), .26 if k < (6 if i in (1, 8) else 3) else 0)
            piece.c = [X.lighter(PINK, -.10 * (j % 2)) if F.normal(q) @ d > .75 and (i in range(2, 8) or k not in (5, 6)) else c_ for j, (q, c_) in enumerate(zip(piece.q, piece.c))]
            b.put(name, piece, studs=False)
            if k == int(m * at):
                b.put(name, clasp(p, x, d, t, r * .98, r * .83, .17), studs=False)
                if i in (4, 5, 6, 7):                       # these four lie behind it
                    b.put(name, X.stud(p - d * (r * .83 + .04), -d, .15, "gold", 8), studs=False)
                    continue
                set_, stone = X.jewel(p - d * (r * .83 + .09), -d, .16, LIGHT, "gold", 8, up=t)
                b.put(name, set_, studs=False)
                b.put(name + "Glow", stone, studs=False)
    for y, z, q in ((.52, 5.05, .30), (.82, 5.80, .25), (1.25, 6.50, .19)):          # bright spots low on the flanks of the mantle
        for s in (1, -1):
            e = M["Head"].face((0, y, z), (s, 0, 0))
            b.put("Head", X.rings([X.ring_of(6, e + (h * s, 0, 0), A((0, 1.0, 0)), A((0, 0, 1.0)), q * g, q * 1.25 * g) for h, g in ((-.1, 1.2), (.05, 1.2), (.09, .95), (.07, .70))], [NIGHT, X.lighter(PINK, .2), PINK]), studs=False)
    o = X.unit((0, -.93, .36))                              # the galaxy on its brow
    B = M["Head"]
    p = A((0, 0, 5.85))
    y = max(B.face(p + A(q), o) @ o for q in ((0, 0, 0), (.4, 0, 0), (-.4, 0, 0), (0, 0, .4), (0, 0, -.4)))
    p = p + o * (y - p @ o)
    e = X.unit(np.cross((0, 0, 1), o))
    ro = lambda k, z: X.ring_of(12, p + o * z, e, np.cross(o, e), k)                                             # noqa: E731
    d, m, l = X.tones("gold")
    b.put("Head", X.rings([ro(.84, -.7), ro(.84, .06), ro(.78, .12), ro(.71, .12), ro(.68, .03), ro(.68, -.7)], [(60, 32, 140), l, m, d, (30, 16, 70), (30, 16, 70)], loop=True), X.rings([ro(.70, -.7), ro(.69, .02)], [(30, 16, 74)]), studs=False)
    b.solid("BodyGlow", [W.swirl(p + o * .06, o, .17, .62, 270, .115, .05, a, 10) for a in (0, 180)], LIGHT)
    b.put("BodyGlow", X.rings([X.ring_of(8, p + o * z, e, np.cross(o, e), k) for k, z in ((.14, 0), (.14, .08), (.06, .13))], [LIGHT]), studs=False)
