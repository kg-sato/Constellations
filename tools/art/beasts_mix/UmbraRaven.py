"""UmbraRaven in the MIX look: a third eye in a golden rim, a pectoral of golden feathers round a set stone, locked shackles of violet steel"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
LEAN = 2
TILT = {"Head": 5, "Jaw": 26}
A = np.array
LIGHT = (170, 104, 255)
gold = lambda mid, col: col[0] > 140 and col[0] - col[2] > 70                                                   # noqa: E731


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
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) < .1 and mid[1] > -3.4 and (max(col) < 60 or col[2] > 170 and col[0] < 100))      # the old pupil of the third eye, the ring round the beak
    X.drop(b, "HeadGlow", lambda mid, col: abs(mid[0]) < .1)
    for n in ("Body", "Head", "LegL", "LegR", "WingL", "WingR"):      # black cubes need a little light to show their edges
        p = b.pet.parts[n]
        p.cols = [tuple(np.clip(A(c, float) * 1.22 + (6, 3, 14), 0, 255)) if u and max(c) < 150 else c for c, u in zip(p.cols, p.uvs)]
    h = b.pet.parts["Head"]
    h.cols = [(58, 44, 98) if u and c[2] > 160 else c for c, u in zip(h.cols, h.uvs)]
    for tag in "LR":                                        # the knee is feathers, not scales
        p = b.pet.parts["Shin" + tag]
        p.cols = [(58, 44, 98) if u and np.mean([p.verts[j][2] for j in f]) > 1.55 else c for c, u, f in zip(p.cols, p.uvs, p.faces)]
    X.drop(b, "Body", lambda mid, col: gold(mid, col) and mid[1] < -1.0 and mid[2] > 4.2)
    X.drop(b, "BodyGlow", lambda mid, col: True)
    for tag in "LR":
        X.drop(b, "Shin" + tag, lambda mid, col: col[2] > col[0] * 1.4 and mid[2] > .45)


def dress(b, M):
    B = M["Body"]
    y = min(B.face((x, 0, z), (0, -1, 0))[1] for x in (-.3, .3) for z in (4.7, 5.0, 5.3)) - .10
    for i in (3, 2, 1):                                     # golden feathers, the outer ones below the inner ones
        for s in (1, -1):
            b.put("Body", X.scale((s * (.20 + .30 * i), y + .03 * i + .10 * i * i * .3, 5.30 + .13 * i), (s * (.10 + .14 * i), -1, .10), (.22 * s, 0, -1), .92 - .10 * i, .20, "gold", .08), studs=False)
    b.put("Body", X.scale((0, y - .04, 5.42), (0, -1, .10), (0, 0, -1), 1.25, .34, "gold", .10), studs=False)
    set_, stone = X.jewel((0, y - .15, 5.04), (0, -1, .10), .26, LIGHT, "gold", 8, long=1.25)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
    for tag, s, step in (("L", 1, -.20), ("R", -1, .15)):
        heel, foot = A((.96 * s, .62 + step, 1.02)), A((1.00 * s, .10 + step, .3))
        b.put("Shin" + tag, X.shackle(foot + (heel - foot) * .62, heel - foot, .30, .30, ((60, 40, 120), (112, 84, 200), (190, 160, 255))), studs=False)
    H = M["Head"]
    t = np.radians(5)
    R = A(((1, 0, 0), (0, np.cos(t), -np.sin(t)), (0, np.sin(t), np.cos(t))))
    p = R @ A((0, -1.4, .80)) * 1.36 + (0, -1.45, 6.85)
    third(b, "Head", "HeadGlow", H.face(p, (0, -1, .10)) + A((0, -.05, 0)), (0, -1, .12), (0, 0, 1), .20, .36, LIGHT, "gold")
