"""DeepjawCroc in the MIX look: it dragged a ship down. The chain of the anchor hangs from an iron shackle round its foreleg, rings of old gold sit on its horns;
the plates of its deck lie on the cubes with light between them"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": -14, "Jaw": 8}
LEAN, COUNT = 3, 35
A = np.array


def frame():
    from beasts import _s7_face as E
    return E.Frame((0, -2.05, 2.38), 1.30, (-14, 0, 0))


def before(b):
    parts, H = b.pet.parts, frame()
    b.game = 6.12                                          # the height in the game stays that of the carved twin
    p = parts["Head"]                                       # the ink round its eyes would make a grey brow
    p.cols = [(8, 62, 66) if u and max(c) < 50 else c for c, u in zip(p.cols, p.uvs)]
    p = parts["Body"]
    v = A([tuple(q) for q in p.verts])
    for g in X.groups_of(p.faces):                          # a plate of the deck is a piece of armour, not hide
        if np.ptp(v[sorted({j for i in g for j in p.faces[i]})], 0).max() < 2.0:
            for i in g:
                p.uvs[i] = False
    for x, y in ((.70, -1.03), (-.70, -1.03), (.54, -2.87), (-.54, -2.87)):      # the four great teeth rose before its eyes: they come back lower
        c = H.at((x, y, -.39))
        X.drop(b, "HeadFace", lambda mid, col: np.linalg.norm(mid - c) < .18)                                   # noqa: B023
    for part, end in (("HeadFace", (.96, .0, -.12)),):      # the last tooth and the end of the lip looked out of the cheek
        for s in (1, -1):
            e = H.at((end[0] * s, end[1], end[2]))
            X.drop(b, part, lambda mid, col: np.linalg.norm(mid - e - (0, 0, -.14)) < .34 and col[2] > 120 and col[0] > 200)       # noqa: B023
            for q in parts[part].verts:
                if np.linalg.norm(A(tuple(q)) - e) < .30:
                    q[0] *= .86


def dress(b, M):
    H = frame()
    for v in b.pet.parts["LegFL"].verts:                    # its cubes shared a plane with those of the body; this step meets neither them nor the shin
        v[0], v[1], v[2] = v[0] + .026, v[1] + .016, v[2] + .05
    d, m, l = X.tones("gold")
    for s, col in ((1, (255, 248, 222)), (-1, (255, 190, 56))):       # one of them is of gold
        b.put("HeadFace", X.tooth([H.at((x * s, y, z)) for x, y, z in ((.60, -1.12, -.04), (.66, -1.15, -.36), (.61, -1.12, -.70))], .15, col, (0, 1, 0)), studs=False)
        b.put("HeadFace", X.tooth([H.at((x * s, y, z)) for x, y, z in ((.44, -2.80, -.06), (.50, -2.84, -.36), (.45, -2.80, -.68))], .15, (255, 248, 222), (0, 1, 0)), studs=False)
    for s in (1, -1):
        for y, r in ((.62, .315), (.86, .285)):             # two rings on each great horn
            c = F.curve([H.at(q) for q in ((.62 * s, .02, .70), (.98 * s, .55, 1.12), (1.22 * s, 1.25, 1.36), (1.18 * s, 1.95, 1.86))], 40)
            i = int(np.argmin(abs(c[:, 1] - H.at((0, y, 1.1))[1])))
            t = X.unit(c[i + 1] - c[i - 1])
            b.put("Head", X.rings(*X.turned(c[i], t, [(-.07, r * .7), (-.07, r), (0, r * 1.12), (.07, r), (.07, r * .7)], [d, l, m, d, d], 8), loop=True), studs=False)
    lo, hi = M["ShinFL"].box(.92, 1.20)
    c = A(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 1.06))
    b.put("ShinFL", X.cuff((lo[0], lo[1], .88), (hi[0], hi[1], 1.24), "iron", "iron", .10, .045, stitches=False), studs=False)
    x = hi[0] + .16
    b.put("ShinFL", X.chain([(x, c[1], 1.06), (x + .10, c[1] + .10, .72), (x + .04, c[1] + .34, .34), (x - .12, c[1] + .74, .13), (x - .22, c[1] + 1.2, .11)], .36, .24, .052, "iron", (1, 0, 0)), studs=False)
    lo, hi = M["ShinHR"].box(.92, 1.20)
    b.put("ShinHR", X.cuff((lo[0], lo[1], .92), (hi[0], hi[1], 1.20), "gold", "gold", .09, .035, stitches=False, buckle=False, rivets=False), studs=False)
