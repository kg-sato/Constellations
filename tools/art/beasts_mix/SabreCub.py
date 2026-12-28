"""SabreCub in the MIX look: a broad nose, three glowing claw scars on shoulder and haunch, leather cuffs with a buckle and a hanging claw, amber set in the cuff"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks, its nose

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
LEAN = 2
SLIM = {"lock": .74}
TILT = {"Head": 6, "Jaw": 46}
A = np.array
FUR = ((150, 92, 52), (226, 166, 96), (255, 214, 140))
LIGHT, AMBER, BONE = (64, 224, 200), (255, 160, 40), (250, 236, 206)
at = lambda *p: F.turn((6, 0, 0)) @ A(p) * 1.86 + A((0, -2.95, 4.95))                                            # noqa: E731  the carved head's own space


UMBER = (112, 60, 40)


def PAINT(part, at, way, colour):
    """its stripes, one cube wide with one between: down the flanks, round the outside of the legs, two on each cheek"""
    x, y, z = at - A(way) * .02
    h = PAINT.h
    k, r = int(np.floor(y / h)), int(np.floor(z / h))
    if part == "Body":
        dark = k % 2 == 0 and -.4 < y < 2.75 and z > (3.05, 3.7, 3.35)[k // 2 % 3]
    elif part[:3] == "Leg":
        dark = r % 2 == 0 and abs(x) > (.75, .95)[r // 2 % 2]
    elif part[:4] == "Shin":
        dark = 1.75 < z < 2.9 and int(np.floor(z / .342)) % 2 == 0 and abs(x) > .85
    else:
        dark = False
    return UMBER if dark and max(colour) < 250 else colour


def before(b):
    for t, e in (("L", 1), ("R", -1)):                      # its eyes a little apart and higher, clear of the broad snout
        p, d = b.pet.parts["Lid" + t], A((.20 * e, 0, .10))
        for v in p.verts:
            v.x, v.y, v.z = v.x + d[0], v.y + d[1], v.z + d[2]
        if getattr(p, "way", None) is not None:
            p.way = p.way[0], p.way[1] + d
    X.drop(b, "BodyGlow", lambda m, c: True)                # the carved signs: scars take their place
    for p in b.pet.parts.values():                          # the stripes are painted on the cubes (PAINT); as plates of their own they looked like splinters
        p.sign = [False] * len(p.faces)
    p = b.pet.parts["Head"]
    p.cols = [FUR[1] if u and max(c) < 60 else c for c, u in zip(p.cols, p.uvs)]        # the old dark sockets
    X.drop(b, "ShinFR", lambda m, c: m[2] > .85)
    X.drop(b, "Head", lambda m, c: abs(m[0]) < .3 and m[1] < at(0, -1.15, .3)[1] and max(c) < 90)


def dress(b, M):
    C.nose(b, M["Head"], (74, 40, 48))
    B = M["Head"]
    for ring, mid, _ in B.eyes:                             # fur closes the gap between the snout and the inner corner of each eye
        i = int(np.argmin(np.abs(ring[:, 0])))
        s, x, y, z = np.sign(mid[0]), abs(ring[i, 0]), ring[i, 1], ring[i, 2]
        b.put("Head", X.seat(C.block((s * (x - .16), y + .16, z), (.26, .24, .36), FUR), B), studs=False)
    for tag, y, z in (("LegFL", -1.35, 4.15), ("LegFR", -1.25, 4.15), ("LegHL", 1.90, 3.62), ("LegHR", 1.90, 3.62)):
        s = 1 if tag[-1] == "L" else -1
        for i in (-1, 0, 1):                                # three scars, slanting back, the middle one longest
            long = .62 if i else .84
            a, e = A((0, y + .30 * i - .10, z + long / 2)), A((0, y + .30 * i + .16, z - long / 2))
            x = max(abs(M[n].face((1.2 * s, *(a + (e - a) * t)[1:]), (s, 0, 0))[0]) for t in (.05, .3, .5, .7, .95) for n in (tag, "Body"))
            o, d = A((s, 0, 0)), X.unit(e - a)
            w = np.cross(o, d)
            row = lambda t, k, h, g: [a + (e - a) * t + o * x + w * q * k + o * h_ for q, h_ in ((-1, g), (1, g), (.5, h), (-.5, h))]      # noqa: E731, B023
            b.put("Body", X.rings([row(-.10, .03, .02, -.09), row(.12, .115, .05, -.09), row(.6, .10, .05, -.09), row(1.12, .03, .02, -.09)], [(92, 44, 40)]), studs=False)
            b.put("BodyGlow", X.rings([row(.0, .02, .06, -.01), row(.2, .065, .085, -.01), row(.6, .055, .085, -.01), row(1.0, .02, .06, -.01)], [LIGHT]), studs=False)
    for tag in ("FL", "FR"):
        n = "Shin" + tag
        lo, hi = M[n].box(1.10, 1.66)
        b.put(n, X.cuff((lo[0], lo[1], 1.10), (hi[0], hi[1], 1.66), "leather", "bronze", .10, .06), studs=False)
        x = (lo[0] + hi[0]) / 2
        s = 1 if tag == "FL" else -1
        for e, r in ((-.34, .8), (.34, 1.0)):
            p = A((x + e, lo[1] - .16, 1.10))
            b.put(n, X.link(p + (0, 0, -.02), (0, 0, 1), (0, -1, 0), .20, .18, .035, "bronze"), X.claw([p + (0, 0, -.08), p + (0, -.04, -.30 * r), p + (.03 * s, .06, -.56 * r)], .085, BONE if r < 1 else AMBER), studs=False)
