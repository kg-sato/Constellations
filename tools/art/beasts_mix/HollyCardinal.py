"""HollyCardinal in the MIX look: a breast of lacquered feathers, a silver clasp with a berry that holds the ice of the halberd crest, a pendant on the wreath, silver greaves"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
TILT = {"Head": 8, "Jaw": 35}
X.STEPS["feather"] = (0, .62)                               # two blocks: the red of the feather, its tip of ice
A = np.array
_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large pieces get lit edges: the triangles go into the new gear"""
    was, X.LEAN[0] = X.LEAN[0], max(X.LEAN[0], 2)
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine
BERRY = (255, 74, 74)
LACQUER = ((96, 8, 36), (196, 22, 44), (255, 122, 108))
P, K = A((0, -1.12, 6.02)), 1.32
at = lambda *p: F.turn((8, 0, 0)) @ A(p, float) * K + P                                                          # noqa: E731


def before(b):
    p = b.pet.parts["Body"]                                 # the painted feather tips of the breast come back as real ones
    p.cols = [(214, 28, 44) if u and np.allclose(c, (104, 8, 40), atol=2) else c for c, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)


def dress(b, M):
    B = M["Body"]
    for z, count, gap in ((3.36, 2, .50), (3.74, 3, .48), (4.12, 4, .46), (4.50, 3, .48)):      # from below, so that the upper row lies on the lower one
        for x in (np.arange(count) - (count - 1) / 2) * gap:
            front = lambda dz: min(B.face((x + dx, 0, z - dz), (0, -1, 0))[1] for dx in (-.12, .12))             # noqa: E731, B023
            y, low = front(.05), front(.45)
            lean = np.clip((low - y) / .45, 0, 1.2)         # it lies along the slope of the breast
            b.put("Body", X.scale((x, min(y, front(.25) - lean * .25) - .06, z + .06), (x * .4, -1, .12 - lean), (0, lean, -1), .70, gap * .54, LACQUER, .075), studs=False)
    for z in (3.55, 4.0, 4.45):                             # and three down the back
        y = max(B.face((x, 0, z - dz), (0, 1, 0))[1] for x in (-.2, .2) for dz in (.1, .4))
        b.put("Body", X.scale((0, y + .05, z + .10), (0, 1, .14), (0, 0, -1), .72, .40, LACQUER, .075), studs=False)
    y = min(q[1] for q in X.points(b, "Body", lambda mid, col: abs(mid[0]) < .6 and 4.4 < mid[2] < 5.1 and mid[1] < -1.2)) - .05
    for s in (1, -1):                                       # two holly leaves of ice behind the berry
        b.put("Body", X.scale((.05 * s, y + .02, 4.72), (0, -1, .1), (.95 * s, 0, .22), .56, .17, ((52, 96, 214), (104, 176, 250), (214, 240, 255)), .06), studs=False)
    set_, stone = X.jewel((0, y - .04, 4.70), (0, -1, .1), .19, BERRY, "silver", 8)
    b.put("Body", set_, stone, studs=False)
    # the clasp of the crest
    up, out = F.turn((8, 0, 0)) @ A((0, .10, 1.0)), F.turn((8, 0, 0)) @ A((0, -1.0, .10))
    b.put("Crest", X.plate(at(0, -.58, .80), out, -up, .50 * K, .30 * K, "silver", .08, .25, ridge=False), studs=False)
    set_, stone = X.jewel(at(0, -.655, .64), out, .15, BERRY, "gold", 8)
    b.put("Crest", set_, stone, studs=False)
    for s in (1, -1):
        b.put("Crest", X.stud(at(.27 * s, -.64, .65), out, .07, "silver"), studs=False)
    # greaves: a plate before the shank between two rings
    for s, tag, dz in ((1, "L", .0), (-1, "R", .30)):
        knee, foot = A((.86 * s, -1.15, 2.65 + dz)), A((.92 * s, -1.75, 1.55 + dz))
        d = X.unit(foot - knee)
        front = X.unit(A((0, -1.0, 0)) - d * -d[1])
        for t in (.74,):
            rows, cols = X.turned(knee + (foot - knee) * t, d, [(-.05, .17), (-.05, .27), (0, .30), (.05, .27), (.05, .17)], *[[(112, 124, 168), (255, 255, 255), (204, 214, 240), (112, 124, 168), (112, 124, 168)]], 8)
            b.put("Leg" + tag, X.rings(rows, cols, loop=True), studs=False)
        b.put("Leg" + tag, X.plate(knee + (foot - knee) * .36 + front * .27, front, d, .18, .58, "silver", .06, .25, rivets=False), studs=False)
