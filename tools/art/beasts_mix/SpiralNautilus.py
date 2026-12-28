"""SpiralNautilus in the MIX look: the shell is one chain of blocks that winds into its own middle (cubes that all lie straight would melt the spiral into a ball); a groove in both flanks for
the line of light, raised plates beside it; every arm is a chain of small blocks"""
import numpy as np

import _fine as X
import _s10_abyss as W
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", .75, 1.45
LEAN = 3
A = np.array
CREAM, SAND, FLAME, AMBER, RUST = A((244, 228, 202.0)), A((204, 166, 146.0)), A((234, 98, 48.0)), A((255, 160, 80.0)), A((156, 52, 46.0))
FLESH, DARK = A((24, 110, 128.0)), A((14, 54, 78.0))
# the spiral and the arms as in tools/art/beasts/SpiralNautilus.py
Q, R, GROW, END, TURNS, STEPS = A((0, 1.50, 5.55)), 3.00, 3.0, 205, 1.95, 40
DEGS = END - 360 * TURNS * (1 - np.linspace(0, 1, STEPS + 1))
FACE, AHEAD = A((0, -2.35, 2.78)), A((0, -1, -.06))
ARMS = []
for i_ in range(10):
    a_ = np.radians(170 + 200 / 9 * i_)
    o_ = A((np.cos(a_), 0, np.sin(a_) * .92))
    k_ = (1.0, .80, .92)[i_ % 3] * (1.10 if o_[2] < .3 else .86)
    g_ = A((0, 0, -1.0)) * max(0, -o_[2] * .4 + .25)
    root_ = FACE + o_ * (.92, 1, .66) + (0, .12, -.05)
    ARMS.append(("Tentacle%d" % (i_ // 2 + 1), [root_, root_ + (AHEAD * .70 + o_ * .42) * k_, root_ + (AHEAD * 1.25 + o_ * 1.02 + g_ * .5) * k_, root_ + (AHEAD * 1.45 + o_ * 1.72 + g_ * 1.1) * k_,
                                               root_ + (AHEAD * 1.95 + o_ * 2.10 + g_ * 1.4) * k_], .31, .085, 8, AHEAD * .2 - o_ * .8 if i_ % 3 else AHEAD - o_ * .3))
for tag_, e_, k_ in (("6", 1, 0), ("7", -1, 1)):
    ARMS.append(("Tentacle" + tag_, [A(v) * (e_, 1, 1) for v in ((.52, -2.10, 2.35), (1.35, -2.75, 1.35), (2.25, -3.75, .62), (2.85, -4.85, .95 + .3 * k_), (2.70, -5.55, 2.05 + .5 * k_), (2.25, -6.05, 2.75 + .7 * k_))],
                 .36, .15, 13, A((0, 0, -1.0))))


def whorl(deg):
    """middle of the tube, its half thickness, the way it runs and the way out, at an angle (0 = top, 90 = back, 180 = below)"""
    a, r = np.radians(deg), R * GROW ** ((deg - END) / 360)
    return Q + r * A((0, np.sin(a), np.cos(a))), r * .5, A((0, np.cos(a), -np.sin(a))), A((0, np.sin(a), np.cos(a)))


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


def bare(b, part):
    """the carved skin of a part goes, what sits on it stays"""
    p = b.pet.parts[part]
    on = [i for i, u in enumerate(p.uvs) if not u]
    p.faces, p.cols, p.uvs = ([x[i] for i in on] for x in (p.faces, p.cols, p.uvs))
    p.sign = [False] * len(on)


def before(b):
    for a, q in ((168, (1.3, .5, -.6)), (135, (-1.3, .6, -.3)), (182, (-1.4, 0, .1))):      # barnacles too small to be seen
        c = whorl(a)[0] + q
        X.drop(b, "Body", lambda mid, col: np.linalg.norm(mid - c) < .75 and abs(mid[0]) > .5 and max(col) - min(col) < 60)      # noqa: B023
    carry(b, "HeadFace", "Head", lambda mid, size: True)
    for n in ["Body"] + sorted({a[0] for a in ARMS}):
        bare(b, n)
    crack = whorl(62)[0] + (whorl(62)[1], 0, 0)
    X.drop(b, "BodyGlow", lambda mid, col: np.linalg.norm(mid - crack) < .8)
    h = b.pet.parts["Head"]
    h.sign = [False] * len(h.faces)
    h.cols = [tuple(AMBER) if u and min(c) > 190 else c for c, u in zip(h.cols, h.uvs)]
    h.cols = [tuple(FLAME) if u and c[2] > c[0] and np.mean([h.verts[j][2] for j in f]) > 3.95 else c for c, u, f in zip(h.cols, h.uvs, h.faces)]      # no flesh shows through the hood


def corners(p, x, y, hx, hy, cut):
    """the section of a block: with cut corners, or (cut = 0) a plain square for the many small ones"""
    return X.square(p, x, y, hx, hy, cut) if cut else [p + x * a * hx + y * c * hy for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]


def pad(p, x, y, out, hx, hy, h, colour):
    """a low plate with a broken edge on the face of a block"""
    row = lambda z, k: [p + x * a * hx * k + y * c * hy * k + out * z for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]      # noqa: E731
    return X.rings([row(-.05, 1), row(h * .5, 1), row(h, .86)], [X.lighter(colour, -.12), X.lighter(colour, .22), colour])


def dress(b, M):
    x = A((1.0, 0, 0))
    got = []
    for i in range(STEPS):
        burn = i % 4 == 0
        rows = []
        for t, k in ((.0, .95), (.10, 1.04), (.90, 1.04), (1.0, .95)):
            p, w, way, o = whorl(DEGS[i] * (1 - t) + DEGS[i + 1] * t)
            rows.append(corners(p, x, o, w * 1.07 * k, w * 1.04 * k, w * .26 if i > 17 else 0))
        base = FLAME if burn else CREAM
        got.append(X.rings(rows, [X.lighter(base, .20), base, X.lighter(RUST if burn else SAND, .1)]))
        if i < 18:
            continue
        p, w, way, o = whorl((DEGS[i] + DEGS[i + 1]) / 2)
        long = w * np.radians(DEGS[1] - DEGS[0])
        got.append(pad(p + o * w * 1.08, x, way, o, w * .66, long * 1.02, w * .13, AMBER if burn else FLAME if i % 4 != 2 else CREAM))
        for e in (1, -1):
            got.append(pad(p + x * e * w * 1.11 + o * w * .62, way, o, x * e, long * .92, w * .26, w * .10, AMBER if burn else CREAM))
            if i < 29:
                continue
            got.append(pad(p + x * e * w * 1.11 - o * w * .40, way, o, x * e, long * .62, w * .28, w * .10, AMBER if burn else CREAM))
    b.put("Body", *got, studs=False)
    for name, path, r0, r1, m, down in ARMS:
        _, c, w = W.tentacle(path, r0, r1, m, 6, (1, 0, 0), .8)
        for k in range(m):
            t = c[k + 1] - c[k]
            long = np.linalg.norm(t)
            t = t / long
            d = X.unit(down - t * (down @ t))
            s, r, z = np.cross(t, d), (w[k] + w[k + 1]) / 2, max(w[k + 1], r1 * .8) / w[k]
            tone = DARK if k % 3 == 1 else F.mix(FLESH, A((220, 90, 100.0)), np.clip((k - m * .5) / (m * .5), 0, 1) * .5)
            p = (c[k] + c[k + 1]) / 2 - d * r * .09
            ro = lambda q, g: corners(p + t * q, s, d, r * .98 * g, r * .83 * g, 0)                   # noqa: E731, B023
            piece = X.rings([ro(-long * .56, .86), ro(-long * .40, 1), ro(long * .40, max(z, .75)), ro(long * .56, .86 * max(z, .75))], [X.lighter(tone, .28), tone, X.lighter(tone, .28)])
            piece.c = [AMBER if F.normal(q) @ d > .75 else c_ for q, c_ in zip(piece.q, piece.c)]
            b.put(name, piece, studs=False)
