"""AuroraStag in the MIX look: a caparison of ice plates with pale rims over back and flanks, silver rings at the foot of the antlers and over the hooves, a nose of its own, standing stones
with a star of light, a calm white coat"""
import math

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", .85, 1.42
TILT = {"Head": 24, "Jaw": 34}
SLIM = {"lock": .74}
_snouts = X.snouts


def snouts(b, M):
    """no nostrils on the snout itself: its nose has them"""
    M["Head"].snout["nosed"] = True
    _snouts(b, M)


X.snouts = snouts
X.STEPS["lock"] = (0, .42)                                  # a block and a long smooth tip
A = np.array
COAT, INDIGO, VIOLET, LIGHT = (198, 214, 244), (50, 34, 132), (150, 84, 240), (96, 255, 220)
ICE = ((24, 84, 196), (84, 166, 240), (216, 242, 255))
P = A((0, -3.12, 7.55))

_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large pieces get lit edges: the triangles go into the new gear"""
    was, X.LEAN[0] = X.LEAN[0], max(X.LEAN[0], 3)
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine


def flat(b, part, colours):
    """the shades of a coat become a few calm colours, the painted signs go"""
    p, c = b.pet.parts[part], A(colours, float)
    p.cols = [tuple(c[np.argmin(np.linalg.norm(c - q, axis=1))]) if u else q for q, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)


def before(b):
    for n in ("Body", "Neck", "LegFL", "LegFR", "LegHL", "LegHR"):
        flat(b, n, [COAT])
    for tag in ("FL", "FR", "HL", "HR"):
        flat(b, "Shin" + tag, [COAT, INDIGO])
        X.drop(b, "Shin" + tag, lambda mid, col: .70 < mid[2] < 1.02)                                             # the old rings of crystal
    p = b.pet.parts["Head"]
    p.cols = [COAT if u else c for c, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)
    X.drop(b, "Body", lambda mid, col: mid[1] > -2.6 and mid[2] > 4.05)                                           # the old cloak; its icicles stay
    for n in ("Runes", "RunesGlow"):
        q = b.pet.parts[n]
        q.verts, q.faces, q.cols, q.uvs, q.seen, q.sign = [], [], [], [], {}, []
    stone = ((58, 44, 140), (104, 92, 200), (190, 186, 250))
    for i in range(5):
        a = 2 * math.pi * (i + .3) / 5
        o = A((math.sin(a), -math.cos(a), 0))
        k = (1.0, .8, .92, .76, .88)[i]
        c = o * 3.35 + (0, 0, 1.45 + .35 * math.sin(2.1 * i))
        side = np.cross((0, 0, 1.0), o)
        d, m, l = X.tones(stone)
        sec = ((-.66, -.5), (.66, -.5), (1, -.2), (1, .2), (.66, .5), (-.66, .5), (-1, .2), (-1, -.2))
        row = lambda z, q: [c + side * x * .34 * k * q + o * y * .30 * k * q + A((0, 0, z * k)) for x, y in sec]   # noqa: E731, B023
        b.put("Runes", X.rings([row(-.86, .30), row(-.52, 1), row(.40, 1), row(.80, .42)], [d, m, l]), studs=False)
        for e in (1, -1):
            b.put("RunesGlow", F.bare([F.gem(c + o * e * .155 * k + (0, 0, -.04), o * e, 4, .27 * k, .09 * k, .06)]).paint(lambda q, n: np.tile(A(LIGHT, float), (len(q), 1))), studs=False)


def dress(b, M):
    B = M["Body"]
    for y, w in ((2.30, .62), (1.62, .70), (.94, .74), (.26, .74)):      # from behind, so that the front row lies on top
        z = max(B.face((x, y + e, 4), (0, 0, 1))[2] for x in (0, .4) for e in (-.3, 0, .3))
        b.put("Body", X.plate((0, y - .42, z + .04), (0, .12, 1), (0, 1, 0), w, .84, ICE, .10, .16, rivets=False), studs=False)
        for s in (1, -1):
            out = A((s, 0, 0))
            x = max(abs(G.face((0, y + e, zz), out)[0]) for G in (B, M["LegHL" if s > 0 else "LegHR"]) for e in (-.25, .25) for zz in (z - .25, z - .55))
            for i in (1, 0):
                b.put("Body", X.plate((s * (x + .04 + .03 * (1 - i)), y, z - .02 - .46 * i), (s, 0, .16), (0, 0, -1), .37 - .04 * i, .66, ICE, .09, .10 + .14 * i, ridge=i > 0, rivets=False), studs=False)
    H = M["Head"]
    s = H.snout                                             # the snout ends where the box of the creature ends: it gives way so that the nose can stand out
    for v in b.pet.parts["Head"].verts:
        q = H.into(tuple(v))
        if q[1] < s["y0"] + .3 * H.h:
            v[:] = H.back(q + (0, .20, 0))
    s["y0"] += .20
    X.nose(b, H, "Head", (46, 32, 116), .96, .60)
    for tag in ("FL", "FR", "HL", "HR"):
        lo, hi = M["Shin" + tag].box(.60, 1.30)
        c, h = (lo + hi) / 2, (hi - lo) / 2
        ro = lambda v, g: X.square(A((c[0], c[1], v)), A((1.0, 0, 0)), A((0, 1.0, 0)), h[0] + g, h[1] + g, .32 * min(h[:2]))          # noqa: E731, B023
        d, m, l = X.tones("silver")
        b.put("Shin" + tag, X.rings([ro(.74, -.06), ro(.74, .06), ro(.80, .13), ro(.86, .07), ro(1.0, .07), ro(1.06, .13), ro(1.12, .06), ro(1.12, -.06)], [d, l, m, A(VIOLET, float), m, l, d, d], loop=True), studs=False)
        if tag[0] == "F":
            set_, stone = X.jewel((c[0], lo[1] - .09, .93), (0, -1, 0), .13, LIGHT, "silver", 6)
            b.put("Shin" + tag, set_, stone, studs=False)
    d, m, l = X.tones("silver")
    root = [A(p) * 1.22 + P + (0, .06, .20) for p in ((.24, .05, .42), (.58, .55, 1.15), (1.25, .85, 2.0), (1.95, .55, 2.95), (1.95, -.05, 3.95))]
    for s in (1, -1):
        c = F.curve([p * (s, 1, 1) + (0, 0, 0) for p in root], 24)
        for i, k in ((3, .30), (9, .26)):
            rows, cols = X.turned(c[i], c[i + 1] - c[i - 1], [(-.10, k * .8), (-.10, k * 1.06), (-.05, k * 1.22), (.05, k * 1.22), (.10, k * 1.06), (.10, k * .8)], [d, m, l, m, d, d], 8)
            b.put("Head", X.rings(rows, cols, loop=True), studs=False)
        set_, stone = X.jewel(c[3] + (0, -.36, .02), (0, -1, .1), .11, VIOLET, "silver", 6)
        b.put("Head", set_, stone, studs=False)
