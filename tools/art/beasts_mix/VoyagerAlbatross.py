"""VoyagerAlbatross in the MIX look: a white cap under the crest, the golden record on a chain, rings of gold on both shanks; beak and panels stay the
builder's"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F

_spec = importlib.util.spec_from_file_location("mix_drone", os.path.join(os.path.dirname(os.path.abspath(__file__)), "OrbitDrone.py"))
D = importlib.util.module_from_spec(_spec)                  # it has the tools for plates and blocks
_spec.loader.exec_module(D)

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
BARE = ("Head",)
LEAN = 3                                                    # thirty panels with three cells each need the triangles
WHITE = ((150, 162, 206), (222, 230, 250), (255, 255, 255))


def shank(s):
    """the place of the ring on a leg and the direction of the leg there"""
    hip = np.array((.48 * s, .42, 2.72))
    heel, foot = hip + (.16 * s, -.02, -.98), hip + (.18 * s, -.42, -1.66)
    return heel * .55 + foot * .45, heel - foot


def before(b):
    f = b.heads[0]
    way, at = X.unit(F.turn((f.tilt, 0, 0)) @ np.array((.40, -.91, .10))), f.at((.47, -.52, .14))
    for s, tag in ((1, "L"), (-1, "R")):                    # the plate of its eye is closed: here is how one looks into it
        b.pet.parts["Lid" + tag].way = way * (s, 1, 1), at * (s, 1, 1)
        X.drop(b, "HeadGlow", lambda mid, col: np.linalg.norm(mid - at * (s, 1, 1)) < .30)
        X.drop(b, "Leg" + tag, lambda mid, col: np.linalg.norm(mid - shank(s)[0]) < .10 and col[2] > col[0])
        for n in ("Wing", "Wing2"):
            D.hard(b, n + tag)
    h = b.pet.parts["Head"]                                 # the dark of its mask crumbled over the top of the skull
    v = np.array([tuple(q) for q in h.verts])
    h.cols = [WHITE[1] if u and max(c) < 125 and v[list(g)].mean(0)[2] > f.at((0, -.3, .30))[2] else c for g, c, u in zip(h.faces, h.cols, h.uvs)]
    for n in ("Body", "BodyGlow"):                          # the reactor stands clear of the cubes of its chest
        X.shift(b, n, lambda mid, col: abs(mid[0]) < .6 and mid[1] < -1.0 and 2.95 < mid[2] < 4.25, (0, -.16, 0))


def dress(b, M):
    f = b.heads[0]
    d, m, l = (np.array(c, float) for c in WHITE)
    cap = F.hull([(.50, -.44, .34), (.64, .06, .28), (.44, .56, .28), (.32, -.50, .54), (.48, .04, .66), (.30, .48, .54), (.10, -.60, .40)], True)
    b.put("Head", X.refine(F.bare(f.h(cap)).paint(lambda c, n: F.ramp([(0, d), (.5, m), (1, l)], np.clip(.5 + .5 * n[:, 2], 0, 1))), .8), studs=False)
    q = np.array((0, -1.66, 4.74))
    for s, tag in ((1, "L"), (-1, "R")):
        b.put("Record", X.chain([q + (.10 * s, 0, .34), q + (.34 * s, .16, .44), q + (.60 * s, .56, .44)], .26, .18, .038, "gold"), studs=False)
        c, way = shank(s)
        b.put("Leg" + tag, X.shackle(c, way, .22, .28, "gold"), studs=False)
