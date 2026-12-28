"""HeraldRooster in the MIX look: a sun of golden blades round a set stone on its breast, silver greaves with a golden rim, teeth in its beak"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.08
LEAN = 1
A = np.array
LIGHT = (255, 206, 80)
GUARD = ((168, 98, 26), (226, 228, 244), (255, 214, 104))


def before(b):
    p = b.pet.parts["HeadTeeth"]                            # the teeth in the beak find no cubes to stand in: they are put back afterwards
    b.teeth = p.verts, p.faces, p.cols, p.uvs
    p.verts, p.faces, p.cols, p.uvs = [], [], [], []
    X.drop(b, "Body", lambda mid, col: np.hypot(mid[0], mid[2] - 3.70) < 1.0 and mid[1] < -1.5 and col[1] > 120)
    X.drop(b, "BodyGlow", lambda mid, col: True)


def dress(b, M):
    B = M["Body"]
    c = A((0, -1.84, 3.70))
    for i in list(range(1, 12, 2)) + list(range(0, 12, 2)):
        a = np.pi / 6 * i
        o = A((np.sin(a), 0, np.cos(a)))
        big = i % 2 == 0
        b.put("Body", X.scale(c + o * .30 + (0, .10 if not big else .04, 0), (0, -1, -.05), o, .86 if big else .56, .125 if big else .10, "gold", .06), studs=False)
    p = b.pet.parts["HeadTeeth"]
    p.verts, p.faces, p.cols, p.uvs = b.teeth
    for s in "LR":                                          # these eyes are flat: the star of the iris stands a hair before its light, or both would flicker
        q = b.pet.parts["Eye" + s]
        by = X.Vector(b.pet.parts["Lid" + s].offs[0]) * .012
        q.verts = [v + by for v in q.verts]
    for s, tag, dy in ((1, "L", -.30), (-1, "R", .25)):     # a guard with a gold rim over the front of each shank
        hip = A((.66 * s, .15, 2.75))
        heel, foot = hip + (.18 * s, .32 + dy, -1.38), hip + (.20 * s, -.10 + dy, -2.75)
        mid, down = heel * .55 + foot * .45, X.unit(foot - heel)
        o = X.unit(A((.12 * s, -1, .0)) - down * (A((.12 * s, -1, 0)) @ down))
        b.put("Leg" + tag, X.plate(mid - down * .44 + o * .47, o, down, .33, .84, GUARD, .09, .22, rivets=False), X.stud(mid - down * .26 + o * .58, o, .10, "gold", 8), studs=False)
    set_, stone = X.jewel(c + (0, -.02, 0), (0, -1, -.05), .30, LIGHT, "gold", 10)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
