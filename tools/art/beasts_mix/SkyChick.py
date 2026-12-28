"""SkyChick in the MIX look: a hackle of cream feathers in rows, brows like two blades, and what it has won: a cord with five claws and a sky stone.
A leather ring with one blue feather sits on its right shank"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.0
BARE = ("Head",)
A = np.array
CREAM, HIDE, SKY, BONE = (255, 244, 212), (240, 152, 28), (92, 196, 255), (250, 236, 210)
P, K = A((0, -1.55, 4.62)), 1.22                            # the place and the size of its head in the builder


def before(b):
    p = b.pet.parts["Body"]                                 # the painted breast went right through to its back; the feathers of dress() take its place
    p.sign = [False] * len(p.faces)
    for i, f in enumerate(p.faces):
        if p.uvs[i] and p.cols[i][2] > 90:
            p.cols[i] = CREAM if np.mean([p.verts[j][1] for j in f]) < -.55 else HIDE


def dress(b, M):
    B = M["Body"]
    for z, n, gap in ((2.72, 3, .42), (3.06, 4, .40), (3.40, 3, .42)):
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            y = min(B.face((x + d, 0, z - e), (0, -1, 0))[1] for d in (-.12, .12) for e in (.04, .3)) - .02
            path = [(x, y - .03 * t, z + .10 - .62 * t) for t in np.linspace(0, 1, 9)]
            b.put("Body", X.tuft(path, np.tile((x * .3, -1, .12), (9, 1)), gap * .52, .13, "covert", [(0, (214, 170, 104)), (.5, (250, 226, 170)), (1, (255, 238, 190))]), studs=False)
    lo, hi = B.box(3.62, 3.92)
    z = 3.80
    b.put("Body", X.cuff((lo[0], lo[1], z), (hi[0], hi[1], z + .15), "leather", "leather", .05, .035, stitches=False, buckle=False, rivets=False), studs=False)
    for x in (-.40, -.21, .21, .40):
        o = A((x, lo[1] - .09, z + .06))
        b.put("Body", X.claw([o, o + (x * .1, -.08, -.20), o + (x * .1, .02, -.44 + abs(x) * .3)], .085, BONE, up=(1, 0, 0)), studs=False)
    set_, stone = X.jewel((0, lo[1] - .10, z - .04), (0, -1, .05), .14, SKY, "gold", 8, long=1.25)
    b.put("Body", set_, stone, studs=False)
    pts = A([(.05, -.60, .42), (.10, -.94, .33), (.54, -.54, .57), (.78, .16, .84), (.62, -.30, .38), (.12, -.86, .22), (.28, -.06, .60), (.46, .20, .70)])
    mid = pts.mean(0)
    for k, off, m, l in ((1.05, (0, 0, .06), (206, 116, 20), (250, 176, 40)), (.84, (.02, -.05, .10), (255, 196, 52), (255, 234, 130))):
        for q in F.both(F.hull(mid + (pts - mid) * k + A(off))):
            b.put("Head", X.refine(F.bare([(q[0] * K + P, q[1])]).paint(lambda c, n, m=m, l=l: F.mix(m, l, np.clip(.4 + .6 * n[:, 2], 0, 1))), .8), studs=False)
    heel, foot = A((-.76, .56, 1.03)), A((-.78, .14, 0))
    o, way = heel * .62 + foot * .38, heel - foot
    d, m, l = X.tones("leather")
    b.put("LegR", X.rings(*X.turned(o, way, [(-.13, .18), (-.13, .29), (-.08, .33), (.08, .33), (.13, .29), (.13, .18)], [d, l, m, l, d, d]), loop=True), studs=False)
    b.put("LegR", X.stud(o + (0, -.31, .02), (0, -1, 0), .09, "gold", 8), studs=False)
    path = [o + (-.33 - .05 * t, .02 + .10 * t, .02 - .62 * t) for t in np.linspace(0, 1, 9)]
    b.put("LegR", X.tuft(path, np.tile((-1.0, 0, .1), (9, 1)), .12, .07, "feather", [(0, (28, 92, 214)), (.6, (70, 176, 255)), (1, (190, 236, 255))]), studs=False)
