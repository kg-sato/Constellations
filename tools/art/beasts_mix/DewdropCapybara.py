"""DewdropCapybara in the MIX look: the armour of a river titan in old green bronze, three lames with a stone of water on each shoulder and haunch, cuffs with buckles
round legs like pillars, a broad wet nose"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", .95, 1.05
TILT = {"Head": 7, "Jaw": 20}
LEAN, COUNT = 3, 35
LIGHT = (120, 230, 255)
BRONZE = ((20, 78, 84), (52, 150, 132), (176, 240, 206))
DARK = ((16, 40, 52), (30, 80, 86), (78, 146, 138))


FOAM = {}


def before(b):
    p = b.pet.parts["Foam"]                                # the step takes the foam for loose teeth: it is put back in dress()
    FOAM.update(verts=[v.copy() for v in p.verts], faces=list(p.faces), cols=list(p.cols), uvs=list(p.uvs))
    X.drop(b, "Head", lambda mid, col: max(col) < 90 and mid[1] < -4.6)         # the old nostrils
    for v in b.pet.parts["BodyGlow"].verts:                 # the threads of light had the back of the water for their own back
        if abs(v[0]) > .9:
            v[0], v[2] = v[0] + (.03 if v[0] > 0 else -.03), v[2] + .02
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Leg" + tag + "Glow", lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .8)


def dress(b, M):
    for k, v in FOAM.items():
        setattr(b.pet.parts["Foam"], k, v)
    for tag, y, w in (("FL", -1.42, .70), ("FR", -1.32, .70), ("HL", 1.72, .64), ("HR", 1.64, .64)):
        s, part = (1 if tag[1] == "L" else -1), "Leg" + tag
        x = max(abs(M[part].face((0, y + e, z), (s, 0, 0))[0]) for e in (-.3, .3) for z in (3.0, 2.5, 2.1))
        for i in (2, 1, 0):                                 # three lames, the upper one carries the stone and no ridge
            b.put(part, X.plate((s * (x + .05 - .02 * i), y, 3.42 - .52 * i), (s, 0, .26), (0, 0, -1), w * (1 - .10 * i), .74, (DARK[0], DARK[1], BRONZE[2]), .09, .22 if i == 2 else .06, i == 2, i == 0), studs=False)
        set_, stone = X.jewel((s * (x + .14), y, 3.10), (s, 0, .26), .23, LIGHT, BRONZE, 8, long=1.15)
        b.put(part, set_, studs=False)
        b.put(part + "Glow", stone, studs=False)
        lo, hi = M["Shin" + tag].box(1.02, 1.42)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], 1.0), (hi[0], hi[1], 1.46), DARK, BRONZE, .09, .06, stitches=False, buckle=tag[0] == "F"), studs=False)
    B = M["Head"]
    g = B.snout                                             # the nose brings nostrils of its own
    for e in (-.25, .25):
        p = B.back(((g["x0"] + g["x1"]) / 2 + e * (g["x1"] - g["x0"]), g["y0"], g["z1"] - .36 * (g["z1"] - g["z0"])))
        X.drop(b, "Head", lambda mid, col: np.linalg.norm(mid - p) < .12)                                       # noqa: B023
    X.nose(b, B, "Head", (74, 46, 50), .96, .60)
    for v in b.pet.parts["BodyGlow"].verts:                 # no face of it shares a plane with its neighbour
        v[:] = v[0], v[1] + .012, v[2]
