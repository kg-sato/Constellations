"""SunbaskIguana in the MIX look: lames of jade with gold rims on shoulders and haunches, cuffs of fire on square legs, two strings of stones round its neck, plumes in bands"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
TILT = {"Head": 10, "Jaw": 36}
A = np.array
LIGHT = (255, 232, 116)
JADE, FIRE = ((190, 112, 34), (18, 126, 92), (255, 206, 92)), ((150, 42, 30), (240, 96, 34), (255, 176, 84))
_tuft = X.tuft


def banded(*a, **k):
    """the plumes keep their bands, however much has to be saved elsewhere"""
    was, X.LEAN[0] = X.LEAN[0], min(X.LEAN[0], 1)
    got = _tuft(*a, **k)
    X.LEAN[0] = was
    return got


X.tuft = banded


def lames(b, part, at, out, wide, long, metal, count=3, thick=.09):
    """plates that overlap down a shoulder like X.lames(), without its rivets: they cost as much as the plates"""
    o, dn = X.unit(out), A((0, 0, -1.0))
    for i in range(count):
        b.put(part, X.plate(A(at, float) + dn * long * .70 * i - o * thick * .25 * i, o + dn * -.16, dn, wide * (1 - .10 * i), long, metal, thick, .16 if i == count - 1 else .06, False, False), studs=False)


def before(b):
    parts = b.pet.parts
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        parts["Leg" + tag].sign = [False] * len(parts["Leg" + tag].faces)                    # its bars of fire are painted on the cubes
        X.drop(b, "Leg" + tag + "Glow", lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > 1.2 and col[0] > 170 and col[2] < 160)
    X.drop(b, "Neck", lambda mid, col: mid[2] > 3.0 and mid[1] > -4.0 and (abs(mid[0]) > .3 or col[2] > 90 or mid[1] > -3.0))
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) > .3 and abs(mid[1] - .55) < .05 and abs(mid[2] - 3.5) < .1)
    for q in parts["StoneGlow"].verts:                      # the round light behind the tiles came out below its belly
        q.z = max(q.z, 2.3)


def dress(b, M):
    for tag, y, z in (("FL", -1.05, 3.05), ("FR", -.95, 3.05), ("HL", 1.40, 2.95), ("HR", 1.45, 2.95)):
        s = 1 if tag[1] == "L" else -1
        x = max(abs(M["Leg" + tag].face((0, y, z - d), (s, 0, 0))[0]) for d in (.1, .5, .8))
        lames(b, "Leg" + tag, (s * (x + .05), y, z + .12), (s, 0, .16), .56, .56, JADE)
        set_, stone = X.jewel((s * (x + .17), y, z - .12), (s, 0, .16), .15, LIGHT, "gold", 8)
        b.put("Leg" + tag, set_, studs=False)
        b.put("Leg" + tag + "Glow", stone, studs=False)
        lo, hi = M["Shin" + tag].box(.92, 1.16)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .88), (hi[0], hi[1], 1.22), FIRE, "gold", .09, .06, buckle=False, stitches=False, rivets=False), studs=False)
    B = M["Neck"]
    for z, y, r, n in ((3.62, -2.35, .19, 7), (4.25, -2.75, .16, 7)):
        for i in range(n):
            a = np.radians((i - (n - 1) / 2) * 38)
            way = A((np.sin(a), -np.cos(a), 0))
            p = B.face((0, y, z - .16 * np.cos(a)), way)
            b.put("Neck", X.stud(p + way * .03, way, r, (((8, 84, 66), (24, 176, 116), (150, 250, 190)), ((140, 30, 22), (240, 80, 36), (255, 180, 110)), ((92, 140, 24), (170, 236, 70), (240, 255, 170)))[i % 3], 6, .75), studs=False)
    for s in (1, -1):
        set_, stone = X.jewel((.44 * s, .46, 3.74), (s, 0, 0), .36, LIGHT, "gold", 8)                             # the heart of the stone sun
        b.put("Body", set_, studs=False)
        b.put("StoneGlow", stone, studs=False)
