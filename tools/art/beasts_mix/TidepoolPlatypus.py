"""TidepoolPlatypus in the MIX look: cuffs with a pearl in gold round its four wrists, two heavy rings round the tail, the hammer of its tail keeps its six-sided
plates over the light"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.1
TILT = {"Head": 8, "Jaw": 29}
BARE = ("Head", "Jaw")
SIZE = {"Head": .42}
SLIM = {"tuft": .8}
LEAN, COUNT = 3, 32
A = np.array
NAVY = ((16, 26, 72), (30, 58, 132), (92, 150, 214))
JOINTS = (("FL", (1.55, -1.15, 1.62), (1.55, -1.85, .82)), ("FR", (-1.55, -.70, 1.62), (-1.52, -1.05, .82)), ("HL", (1.50, .95, 1.55), (1.45, 1.90, .88)), ("HR", (-1.50, 1.10, 1.55), (-1.45, 2.10, .88)))
PATH = [(0, 2.25, 2.55), (0, 3.20, 2.45), (0, 4.10, 3.05), (0, 4.45, 4.15), (0, 4.40, 5.30), (0, 4.05, 6.45), (0, 3.55, 7.15)]


def before(b):
    p = b.pet.parts["Tail2"]                                # plates like these are too fine for cubes: they stay as they were cut
    p.uvs = [False] * len(p.faces)
    for tag, k, w in JOINTS:                                # the thin hoops sank into the cubes
        k, w = A(k), A(w)
        for t in (.70, .92):
            X.drop(b, "Shin" + tag, lambda mid, col: np.linalg.norm(mid - k * (1 - t) - w * t) < .10)          # noqa: B023
    X.drop(b, "HeadFace", lambda mid, col: min(col) > 190)  # the teeth of the upper bill find no hold in the cubes: they come back on its white edge
    line = F.curve(PATH, 12)
    X.drop(b, "Tail", lambda mid, col: np.linalg.norm(line - mid, axis=1).min() < .10)


def dress(b, M):
    for tag, *_ in JOINTS:
        lo, hi = M["Shin" + tag].box(.92, 1.26)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .90), (hi[0], hi[1], 1.28), NAVY, "gold", .08, .055, stitches=False, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, 1.09), (0, -1, 0), .15, (232, 240, 255), "gold", 8, long=1.1)
        b.put("Shin" + tag, set_, stone, studs=False)
    from beasts import _s7_face as E
    H = E.Frame((0, -2.35, 3.05), 1.42, (8, 0, 0))          # a ridge of horn in two steps along the middle of the bill
    for (y0, z0), (y1, z1), w in (((-1.0, .30), (-1.62, .27), .20), ((-1.58, .22), (-2.16, .15), .15)):
        ridge = F.hull([(x * w * k, y, z) for y, z in ((y0, z0), (y1, z1)) for x in (-1, 1) for k, z in ((1.25, z - .24), (1, z))])
        b.put("Head", F.bare(H(ridge)).paint(lambda c, n: F.mix((232, 134, 40), (255, 214, 116), np.clip(.35 + .65 * n[:, 2], 0, 1))), studs=False)
    c = F.curve([(0, -2.28, -.13), (.44, -2.22, -.13), (.82, -1.98, -.13), (.98, -1.62, -.13), (.84, -1.20, -.13)], 28)
    for i in range(2, 28, 4):                               # square fangs, a long one and a short one in turns
        (x, y, z), k = c[i], (.30, .20)[i // 4 % 2]
        fang = F.hull([(x + e * .085, y + g * .085, z + .05) for e in (-1, 1) for g in (-1, 1)] + [(x + e * .07, y + g * .07, z - k * .45) for e in (-1, 1) for g in (-1, 1)] + [(x, y, z - k)])
        b.solid("HeadFace", H(*F.both(fang)), (255, 246, 214))
    line = F.curve(PATH, 12)
    d, m, l = X.tones("gold")
    for i, r in ((3, .74), (5, .62)):
        t = X.unit(line[i + 1] - line[i - 1])
        b.put("Tail", X.rings(*X.turned(line[i], t, [(-.20, r * .7), (-.20, r * 1.04), (-.12, r * 1.12), (-.07, r), (.07, r), (.12, r * 1.12), (.20, r * 1.04), (.20, r * .7)], [d, l, m, d, m, l, m, d], 8), loop=True), studs=False)
        o = X.unit(np.cross(t, (1, 0, 0)))
        o = o if o[1] > 0 or o[2] < 0 else -o
        b.put("Tail", *[X.stud(line[i] + q * r, q, .11, "gold", 6) for q in (o, -o, A((1.0, 0, 0)), A((-1.0, 0, 0)))], studs=False)
