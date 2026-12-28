"""StarhopKangaroo in the MIX look: a champion's belt round the square waist, stars set in its knees, guards with a gold stone round the shins, a head guard that sits
on the head, a nose of its own; the tails of its gloves are slim"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
TILT = {"Head": 8, "Jaw": 21}
SLIM = {"flame": .62}
LIGHT, NIGHT, FUR = (255, 222, 104), (52, 40, 96), (84, 186, 184)
VIOLET = ((44, 32, 104), (96, 64, 196), (160, 130, 246))
plaque = lambda mid, col: abs(mid[0]) < 1.1 and mid[1] < -.45 and 3.2 < mid[2] < 4.95                            # noqa: E731
star = lambda mid, col: abs(mid[0]) < 1.0 and mid[1] < -2.0 and mid[2] > 9.3                                     # noqa: E731


def before(b):
    X.drop(b, "Body", lambda mid, col: 3.3 < mid[2] < 4.95 and not plaque(mid, col))
    X.drop(b, "Head", lambda mid, col: not star(mid, col) and not (col[1] > col[0] and col[1] > 100))
    p = b.pet.parts["Head"]                                 # the painted nose: a real one takes its place
    cream = max((tuple(c) for c, u in zip(p.cols, p.uvs) if u), key=lambda c: c[0])
    p.cols = [cream if u and max(c) < 110 and c[2] > c[1] else c for c, u in zip(p.cols, p.uvs)]
    for tag in "LR":
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .9)
        for n in ("Leg", "Shin"):
            X.drop(b, n + tag + "Glow", lambda mid, col: True)
    X.shift(b, "StarsGlow", lambda mid, col: 1.6 < mid[0] < 2.8 and mid[1] < -2, (1.23, 1.47, 0))      # one of its stars hung before the knee


def dress(b, M):
    lo, hi = M["Body"].box(3.9, 4.5)
    b.put("Body", X.cuff((lo[0], lo[1], 3.90), (hi[0], hi[1], 4.46), VIOLET, "gold", .10, .07, stitches=False, buckle=False), studs=False)
    back = max(q[1] for q in X.points(b, "Body", plaque))
    for n in ("Body", "BodyGlow"):                          # the star plate of the old belt sits on the new one
        X.shift(b, n, plaque, (0, lo[1] - .02 - back + .30, 0))
    for s, tag in ((1, "L"), (-1, "R")):
        lo, hi = M["Shin" + tag].box(1.35, 1.85)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], 1.36), (hi[0], hi[1], 1.86), VIOLET, "gold", .10, .06, stitches=False, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .12, 1.61), (0, -1, 0), .17, LIGHT, "gold", 8, long=1.2)
        b.put("Shin" + tag, set_, studs=False)
        b.put("Shin" + tag + "Glow", stone, studs=False)
        p = M["Leg" + tag].face((1.64 * s, 0, 3.1), (0, -1, 0))
        frame, field = X.panel(p, (0, -1, 0), .44, X.tones(VIOLET)[1], VIOLET, "gold", 2, long=1.05)
        b.put("Leg" + tag, frame, field, studs=False)
        b.put("Leg" + tag + "Glow", F.bare([F.gem(p + (0, -.12, 0), (0, -1, 0), 5, .33, .14, .07)]), studs=False)
    B = M["Head"]
    X.nose(b, B, "Head", NIGHT)
    z = max(r[:, 2].max() for r, _, _ in B.eyes) + .5 * B.h      # the guard: a padded band round the skull behind the bridge, closed on top, a plate on each cheek
    front = min(m[1] for _, m, _ in B.eyes) - 1.6 * B.h
    lo, hi = B.box(z - 2 * B.h, z + 2 * B.h, lambda p: p[:, 1] > front)
    b.put("Head", X.seat(X.cuff((lo[0], lo[1], z), (hi[0], hi[1], z + .26), VIOLET, "gold", .09, .05, stitches=False, buckle=False), B), studs=False)
    top = [(x, y, z + t) for t, k in ((.04, .98), (.24, .94), (.36, .70)) for x in (lo[0] * k, hi[0] * k) for y in ((lo[1] + hi[1]) / 2 + (hi[1] - lo[1]) / 2 * k * e for e in (-1, 1))]
    b.put("Head", X.seat(X.refine(F.bare([F.hull(top)]).paint(lambda p, n: np.tile(np.array(FUR, float), (len(p), 1))), .8), B), studs=False)
    q = np.array([B.into(p) for p in X.points(b, "Head", star)])
    by = B.R @ np.array((0, lo[1] - .08 - q[:, 1].max() + .16, z + .13 - (q[:, 2].max() + q[:, 2].min()) / 2))
    for n in ("Head", "HeadGlow"):
        X.shift(b, n, star, tuple(by))
    y = max(r[:, 1].max() for r, _, _ in B.eyes) + .12
    for s in (1, -1):
        x = B.into(B.face(B.back((0, y, z - .5)), B.R[:, 0] * s))[0]
        b.put("Head", X.seat(X.plate((x + .02 * s, y, z - .02), (s, 0, 0), (0, 0, -1), .30, .95, VIOLET, .09, .10), B), studs=False)
    for v in b.pet.parts["Tail"].verts:                     # no face of it shares a plane with its neighbour
        v[:] = v[0], v[1] + .012, v[2]
