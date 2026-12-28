"""SlumberKoala in the MIX look: hands of dark blocks behind the long claws, ears cut like bowls, tusks, a chain for the lamp of sleep"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .85, 1.0
SLIM = {"lock": .70}
SIZE = {"ArmL": 1.15, "ArmR": 1.15}
NIGHT, DUSK, FUR, LILAC, BONE = (48, 34, 98), (104, 80, 176), (158, 132, 222), (232, 200, 236), (255, 246, 224)


def box(p, q, side, w, h, colour):
    """a block of a finger from p to q, side = across it"""
    p, q = np.array(p, float), np.array(q, float)
    d = X.unit(q - p)
    x = X.unit(np.asarray(side, float) - d * (np.asarray(side, float) @ d))
    y = np.cross(d, x)
    s = F.bare([F.hull([o + x * a * w + y * c * h for o in (p, q) for a in (-1, 1) for c in (-1, 1)])])
    return X.refine(s.paint(lambda c, n: F.mix(np.array(colour, float), X.lighter(colour, .28), np.clip(n[:, 2], 0, 1))), .8)


def before(b):
    f = b.heads[0]
    for tag in "LR":                                        # the discs of its ears are thin: as cubes they had holes, dress() cuts them anew
        p = b.pet.parts["Ear" + tag]
        keep = [i for i, u in enumerate(p.uvs) if not u]
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in keep])
        p.sign = [False] * len(keep)
    X.drop(b, "JawFace", lambda mid, col: abs(mid[0]) > .2 * f.K)
    X.shift(b, "Dreams", lambda mid, col: True, (0, 0, -.42))        # the drops hang under their moons


def dress(b, M):
    f = b.heads[0]
    o, r = np.array((1.34, .06, .36)) * f.K, .74 * f.K
    for s, tag in ((1, "L"), (-1, "R")):
        c = f.P + (o[0] * s, o[1], o[2])
        ro = lambda k, y: X.square(c + (0, y, 0), np.array((1.0, 0, 0)), np.array((0, 0, 1.0)), r * k, r * k, r * k * .52)      # noqa: E731, B023
        b.put("Ear" + tag, X.rings([ro(.86, .40), ro(1.0, .30), ro(1.0, -.02), ro(.93, -.09), ro(.80, -.09), ro(.76, .06)], [X.lighter(FUR, -.18), FUR, X.lighter(FUR, .30), X.lighter(FUR, .12), X.lighter(LILAC, -.30), LILAC]),
              X.rings([ro(.52, .10), ro(.52, -.01), ro(.46, -.05)], [X.lighter(LILAC, -.10), X.lighter(LILAC, .30), X.lighter(LILAC, .08)]), studs=False)
        t = [f.j((np.array([p], float), []))[0][0][0] for p in ((.31 * s, -.86, -.34), (.41 * s, -1.0, -.10), (.43 * s, -.96, .13))]
        b.put("JawFace", X.tooth(t, .17, BONE), studs=False)
    for s, tag, wr, way, palm in ((1, "L", (2.42, -.62, 1.92), (.05, -.30, -1), (-.25, .9, -.1)), (-1, "R", (-2.12, -1.50, 2.86), (.12, -1, -.18), (0, -.2, -1))):
        d, c = X.unit(way), X.unit(palm)                    # the same hand that the builder has under its claws
        c = X.unit(c - d * (c @ d))
        w = np.cross(d, c)
        w = w if w[0] * s > 0 else -w
        at = lambda x, y, z: np.array(wr) + (w * x + c * y + d * z) * 1.08                                           # noqa: E731, B023
        b.put("Fore" + tag, box(at(0, 0, -.30), at(0, 0, .70), w, .50, .30, NIGHT), studs=False)
        for i in range(4):
            q = 2 * i / 3 - 1
            n = 1 - .14 * q * q
            a, m, e = at(q * .40, .02, .60), at(q * .42, .10, .62 + .36 * n), at(q * .44, .36, .62 + .66 * n)
            b.put("Fore" + tag, box(a, m, w, .135, .17, NIGHT), box(m, e + (e - m) * .15, w, .12, .15, DUSK), studs=False)
        a, m, e = at(-.40, .04, .18), at(-.66, .16, .42), at(-.68, .36, .74)
        b.put("Fore" + tag, box(a, m, c, .16, .15, NIGHT), box(m, e, c, .14, .13, DUSK), studs=False)
