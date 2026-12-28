"""StarHamster in the MIX look: the broken suit is new, plate by plate with rims and rivets on the square trunk, one of them lost; a round lens in the eye"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.12
SLIM = {"lock": .72, "tuft": .72}
SIZE = {"ArmL": 1.2, "ArmR": 1.2, "ForeL": 1.2, "ForeR": 1.2, "Body": 1.2, "Head": .58}
LEAN = 1
SUIT, NAVY, RUST = ((132, 144, 190), (214, 222, 246), (255, 255, 255)), ((24, 30, 64), (56, 74, 126), (110, 132, 190)), ((150, 70, 26), (246, 152, 62), (255, 206, 130))


def before(b):
    h = b.pet.parts["Head"]                                 # the dark round the old slits lay wider than the new eyes
    h.cols = [(150, 62, 26) if u and tuple(c) == (30, 12, 16) else c for c, u in zip(h.cols, h.uvs)]
    f = b.heads[0]
    v = np.array([tuple(q) for q in h.verts])               # and the red of its mouth ran up the sides of the lip
    h.cols = [(222, 200, 170) if u and tuple(c) == (132, 30, 52) and abs(v[list(g)].mean(0)[0]) > .34 * f.K else c for g, c, u in zip(h.faces, h.cols, h.uvs)]
    way, at = X.unit(F.turn((f.tilt, 0, 0)) @ np.array((.46, -.86, .16))), f.at((.44, -.70, .22))
    for s, tag in ((1, "L"), (-1, "R")):                    # the plate of its eye is closed: here is how one looks into it
        b.pet.parts["Lid" + tag].way = way * (s, 1, 1), at * (s, 1, 1)
        X.drop(b, "HeadGlow", lambda mid, col: np.linalg.norm(mid - at * (s, 1, 1)) < .45)
        X.drop(b, "Arm" + tag, lambda mid, col: True)
    X.drop(b, "Body", lambda mid, col: 2.30 < mid[2] < 4.75 and col[0] > 135 and not (np.hypot(mid[0], mid[2] - 3.44) < .74 and mid[1] < -1.1))


def dress(b, M):
    B = M["Body"]
    out, down = (0, -1, 0), (0, 0, -1)
    for x, z, w, h, m in ((.86, 4.52, .44, .74, SUIT), (-.86, 4.52, .44, .74, SUIT), (.94, 3.72, .34, .66, SUIT), (-.94, 3.72, .34, .66, RUST), (.46, 2.92, .30, .52, SUIT), (-.46, 2.92, .30, .52, SUIT)):
        if (x, z) != (-.86, 4.52):                          # that one is lost: the fur shows
            b.put("Body", X.plate(B.face((x, 0, z - h / 2), out) + (0, 0, h / 2), out, down, w, h, m, .08, .10, rivets=z > 4), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        lo, hi = M["Arm" + tag].box(4.1, 5.3)               # the shoulder: a plate on top and one down the side
        x = hi[0] if s > 0 else lo[0]
        at = lambda k, z: X.square(np.array((x - .48 * s, -.14, z)), np.array((1.0, 0, 0)), np.array((0, 1.0, 0)), .49 - k, .52 - k, .12)      # noqa: E731, B023
        b.put("Arm" + tag, X.rings([at(.06, hi[2] - .90), at(0, hi[2] - .84), at(0, hi[2] + .02)], [NAVY[0], NAVY[1]]), studs=False)      # the padding under them
        b.put("Arm" + tag, X.plate((x - .86 * s, -.14, hi[2] + .04), (0, 0, 1), (s, 0, 0), .56, .94, SUIT, .09), X.plate((x + .04 * s, -.14, hi[2] + .02), (s, 0, 0), (0, 0, -1), .56, .82, SUIT, .09, .12), studs=False)
        for z, h, m in ((3.60, .62, SUIT if s > 0 else RUST),):
            b.put("Body", X.plate(B.face((0, -.10, z - h / 2), (s, 0, 0)) + (0, 0, h / 2), (s, 0, 0), down, .46, h, m, .08, .10, rivets=False), studs=False)
