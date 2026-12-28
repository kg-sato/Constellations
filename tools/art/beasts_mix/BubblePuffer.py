"""BubblePuffer in the MIX look: a mine of cubes. Its armour is bolted on with six-sided bosses in rows, an iron band with rims of gold and rivets goes round it and
fits its corners, it drags a broken chain of round links"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.0
TILT = {"Head": 0, "Jaw": 25}
BARE = ("Head", "Jaw")
LEAN, COUNT = 3, 34
SIZE = {"Head": .92, "Jaw": .8}                             # large cubes: with small ones its round head was a pile of thin slabs
A = np.array
AQUA, NIGHT = (44, 184, 184), (42, 30, 104)
IRON = ((52, 44, 98), (104, 96, 168), (190, 186, 236))
SHELL = (((20, 104, 140), (56, 212, 204), (190, 255, 240)), ((24, 84, 134), (38, 170, 186), (150, 240, 226)))
MID = A((0, 0, 3.3))


def PAINT(part, at, way, colour):
    """two clear colours, white at the lip and aqua above it"""
    if part != "Head" or max(colour) < 120:
        return colour
    return (238, 242, 248) if at[2] < 3.32 else (56, 208, 202)


def before(b):
    p = b.pet.parts["Body"]
    v = A([tuple(q) for q in p.verts])
    gone = set()
    for g in X.groups_of(p.faces):                          # the small plates of the old armour made patches
        w = v[sorted({j for i in g for j in p.faces[i]})]
        if p.uvs[g[0]] and np.ptp(w, 0).max() < 2.2:
            gone |= set(g)
    keep = [i for i in range(len(p.faces)) if i not in gone]
    p.faces, p.cols, p.uvs = ([x[i] for i in keep] for x in (p.faces, p.cols, p.uvs))
    p.cols = [AQUA if u and np.allclose(c, NIGHT) else c for c, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)
    X.drop(b, "Body", lambda mid, col: abs(mid[1] - .70) < .22 and (np.hypot(mid[0], mid[2] - 3.3) < .3 or col[0] > 180))       # the round band and its rivets
    X.drop(b, "Chain", lambda mid, col: -.5 < mid[2] < 1.08)


def dress(b, M):
    B = M["Body"]
    c, h = MID, A((2.44, 0, 2.36))
    e1, e3 = A((1.0, 0, 0)), A((0, 0, 1.0))
    ro = lambda y, g: X.square(A((c[0], .70 + y, c[2])), e1, e3, h[0] + g, h[2] + g, .56 * min(h[0], h[2]))     # noqa: E731
    d, m, l = X.tones(IRON)
    gd, gm, gl = X.tones("gold")
    b.put("Body", X.rings([ro(-.24, -.3), ro(-.24, .12), ro(.24, .12), ro(.24, -.3)], [d, m, d, d], loop=True), studs=False)
    for s in (1, -1):
        b.put("Body", X.rings([ro(s * .24 - .08, -.1), ro(s * .24 - .08, .17), ro(s * .24 - .03, .22), ro(s * .24 + .03, .22), ro(s * .24 + .08, .17), ro(s * .24 + .08, -.1)], [gd, gm, gl, gm, gd, gd], loop=True), studs=False)
        for x, z, w in ((h[0] + .12, 0, (1, 0, 0)), (h[0] * .72 + .085, h[2] * .72 + .085, (1, 0, 1)), (h[0] * .72 + .085, -h[2] * .72 - .085, (1, 0, -1))):
            b.put("Body", X.stud((c[0] + s * x, .70, c[2] + z), (w[0] * s, 0, w[2]), .13, "gold", 6), studs=False)
    for y, zs in ((-.62, (.9, .1)), (1.36, (1.15, .35)), (1.98, (.75, -.05))):         # rows of bosses on the sides
        for s in (1, -1):
            for i, z in enumerate(zs):
                p = B.face(MID + (0, y, z), (s, 0, 0))
                b.put("Body", X.stud(p, (s, 0, 0), .44 - .06 * i, SHELL[i % 2], 6, .40), studs=False)
    for y, xs in ((-.62, (.62, -.62)), (1.30, (0, .95, -.95)), (1.92, (.55, -.55))):   # and on its back
        for i, x in enumerate(xs):
            p = B.face(MID + (x, y, 0), (0, 0, 1))
            b.put("Body", X.stud(p, (0, 0, 1), .44 - .06 * (i > 0), SHELL[i % 2], 6, .40), studs=False)
    brow = X.F.hull([(.10, -2.42, .62), (.16, -2.62, .84), (1.15, -2.42, 1.14), (2.02, -1.60, 1.66), (2.62, -.60, 2.02), (2.10, -1.45, 1.16), (1.05, -2.25, .84), (.20, -2.30, .55), (.40, -1.80, 1.20), (1.50, -1.25, 1.60)])
    skin = X.F.bare([(MID + A(v), f) for v, f in X.F.both(brow)])      # the carved brow lies over the cubes as one cut plate: without it the face looks at nobody
    b.put("Head", skin.paint(lambda c, n: np.where((n[:, 2] > .2)[:, None], A((150, 250, 232.0)), np.where((n[:, 2] < -.3)[:, None], A((18, 104, 142.0)), A((40, 178, 184.0))))), studs=False)
    for x, y, z, r in ((.50, -1.25, 5.2, .27), (1.18, -1.15, 5.0, .22), (0, -.75, 5.5, .24)):      # dark six-sided bosses on its brow, as the carved one has them
        for s in (1, -1) if x else (1,):
            o = X.unit((.25 * x * s, -.75, 1))
            b.put("Head", X.stud(M["Head"].face((x * s, y, 4.4), o), o, r, IRON, 6, .40), studs=False)
    b.put("Chain", X.chain([(0, .70, 1.16), (.05, .74, .60), (.22, .86, .05), (.52, 1.10, -.45)], .52, .34, .07, IRON), studs=False)
