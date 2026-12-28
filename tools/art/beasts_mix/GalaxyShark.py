"""GalaxyShark in the MIX look: its own pointed snout in small cubes, a star figure of light on each flank, a locked iron ring with a broken chain round its tail"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.3
TILT = {"Head": -6, "Jaw": 27}
BARE = ("Head",)
A = np.array
TOP, HIDE, FLANK, GLOW = A((44, 26, 126.0)), A((92, 54, 206.0)), A((150, 66, 226.0)), (255, 90, 206)
FIGURE = ((-.35, 3.95), (.15, 3.55), (.70, 3.72), (1.05, 3.30), (.55, 2.98), (.15, 3.55)), ((1.05, 3.30), (1.60, 3.42))


def before(b):
    b.game = 6.77                                           # as the carved twin measured it
    p = b.pet.parts["Body"]
    for i, f in enumerate(p.faces):                         # the painted galaxy breaks up on cubes: it comes back as a figure of stars
        z, c = np.mean([p.verts[j][2] for j in f]), p.cols[i]
        if p.sign[i] and (c[0] > 180 and c[1] < 110 or c[1] > 200 and z > 3.0):
            v = [A(tuple(p.verts[j])) for j in f[:3]]
            n = X.unit(np.cross(v[1] - v[0], v[2] - v[0]))
            p.cols[i] = F.mix(F.mix(HIDE, TOP, np.clip(n[2] * 1.3, 0, 1)), FLANK, np.clip(-n[2], 0, 1) * .8)
            p.sign[i] = False
    p = b.pet.parts["Head"]                                 # no crumbs of white and red over the lip
    for i, f in enumerate(p.faces):
        if p.uvs[i] and np.mean([p.verts[j][2] for j in f]) > 3.02:
            v = [A(tuple(p.verts[j])) for j in f[:3]]
            p.cols[i] = F.mix(HIDE, TOP, np.clip(X.unit(np.cross(v[1] - v[0], v[2] - v[0]))[2] * 1.3, 0, 1))
    X.drop(b, "BodyGlow", lambda m, c: m[1] < -.45 and abs(m[0]) > .6)               # the gills come back as bars
    X.drop(b, "Tail", lambda m, c: abs(m[1] - 3.32) < .25 and abs(m[2] - 2.93) < .5 and c[2] < c[0] + 90)     # the old ring
    X.drop(b, "Chain", lambda m, c: True)
    b.pet.parts["Spear"].pivot += Vector((.0032, .0172, .0333))


def dress(b, M):
    B = M["Body"]
    for s in (-1, 1):
        at = lambda p: B.face((0, *p), (s, 0, 0)) + (.03 * s, 0, 0)                                             # noqa: E731, B023
        for line in FIGURE:
            for p, q in zip(line, line[1:]):
                b.put("BodyGlow", X.beam(at(p), at(q), (s, 0, 0), (0, 0, 1), .05, .06, GLOW), studs=False)
        for i, p in enumerate(dict.fromkeys(FIGURE[0] + FIGURE[1])):
            r = (.34, .17, .22, .26, .16, .20)[i]
            b.solid("BodyGlow", [F.gem(at(p), (s, 0, 0), 4, r, r * .30, .12)], GLOW)
        for i in range(4):
            y, d = -1.42 + .25 * i, .04 * i
            b.put("BodyGlow", X.beam(at((y + .05, 3.30 - d)), at((y, 2.74 + d)), (s, 0, 0), (0, 1, 0), .06, .085, GLOW), studs=False)
    way, o = X.unit((.40, .90, .06)), A((.84, 3.30, 2.93))
    b.put("Tail", X.shackle(o, way, .50, .36, "iron", (-.9, .4, .15)), studs=False)
    b.put("Chain", X.chain([o + (0, 0, -.52), o + (.10, .02, -.92), o + (.24, .16, -1.28), o + (.36, .42, -1.50)], .36, .24, .055, "iron", (1, 0, 0)), studs=False)
