"""AriesRam in the MIX look: level pupils, a dark nose, rose cuffs with gold rims, gold knee plates with a stone, clean shanks under the fleece"""
import importlib.util
import os

import numpy as np

import _fine as X

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks, its nose

A = np.array
PUPIL, FIERCE, EYE = "wide", 1.0, 1.15
LEAN = 3
TILT = {"Head": 22, "Jaw": 33}
SIZE = {"Head": .66, "Jaw": .66}
BARE = ("Head",)
HINGE, GROW = A((0, -2.15, 5.45)) + X.F.turn((22, 0, 0)) @ A((0, -.24, -.26)) * 1.36, A((1.24, .92, 1.24))      # wider and higher, not longer: the box of the creature ends at its nose
at = lambda *p: HINGE + (A((0, -2.15, 5.45)) + X.F.turn((22, 0, 0)) @ A(p, float) * 1.36 - HINGE) * GROW        # noqa: E731  the carved head's own space, grown
LIGHT = (255, 92, 120)
ROSE = ((110, 24, 44), (206, 48, 70), (255, 130, 140))
WOOL = ((176, 166, 176), (232, 222, 220), (246, 244, 240))
HIND = {"HL": ((.88, 1.02, 2.05), (.88, 1.86, 1.26), (.90, 1.62)), "HR": ((-.88, 1.25, 2.02), (-.88, 2.20, 1.28), (-.90, 2.02))}
M_ = {}
KNEE = {"FL": 1.98, "FR": 1.95}


def before(b):
    hinge, k = HINGE, GROW                                  # a larger face between the horns; the hinge of the jaw stays
    for n in ("Head", "Jaw", "JawFace", "LidL", "LidR", "EarL", "EarR"):
        p = b.pet.parts[n]
        for i in {j for f, u in zip(p.faces, p.uvs) if u or n != "Head" for j in f}:         # the horns stay as they are
            p.verts[i][:] = hinge + (A(p.verts[i]) - hinge) * k
    for tag in ("FL", "FR", "HL", "HR"):                    # the round strap and the sunken knee guard
        X.drop(b, "Shin" + tag, lambda m, c, tag=tag: m[2] > .66 and (m[2] < 1.0 or tag[0] == "F" and m[1] < (-1.75 if tag == "FL" else -1.22)))
    p = b.pet.parts["Body"]                                 # the dark layer under the fleece looked like a hole
    p.cols = [(206, 132, 36) if c[0] < 150 and c[1] < 75 and c[2] < 40 else c for c in p.cols]
    M_.update({tag: C.hock(b, "Shin" + tag, *p, .34, .24, WOOL) for tag, p in HIND.items()})


def dress(b, M):
    d, m, l = (A(c, float) for c in WOOL)

    def ring(y, wide, low, high, cut, top=.70):
        """a cross-section of the snout, narrower above than below"""
        w, c = wide * top, cut
        return [at(x, y, z) for x, z in ((wide - c, low), (wide, low + c), (w, high - c), (w - c, high), (c - w, high), (-w, high - c), (-wide, low + c), (c - wide, low))]
    snout = [ring(-.40, .30, -.27, .56, .06, .52), ring(-.92, .34, -.28, .48, .07, .56), ring(-1.26, .33, -.27, .30, .08, .72), ring(-1.43, .28, -.20, .16, .07, .80)]
    b.put("Head", X.rings(snout, [m, m, l]), studs=False)   # the long bent nose of a ram, in one cut piece: in small cubes it was a staircase
    dark = A((70, 38, 46.0))
    b.put("Head", X.rings([ring(-1.20, .25, .0, .36, .06, .84), ring(-1.44, .27, -.03, .21, .06, .84), ring(-1.50, .22, .0, .16, .05, .84)], [dark * 1.15, dark]), studs=False)
    for s in (1, -1):
        b.put("Head", X.hole(at(.125 * s, -1.49, .08), at(.3 * s, -2.5, .2) - at(0, -1.5, .08), .085, (150, 92, 88), 28 * s), studs=False)
    brow = X.F.hull([(.10, -.58, .54), (.15, -.90, .50), (.56, -.66, .60), (.76, -.16, .70), (.62, -.40, .36), (.15, -.80, .36), (.38, -.10, .70)])
    brow = A([at(*p) for p in brow[0]]), brow[1]
    b.put("Head", X.F.bare(X.F.both(brow)).paint(lambda c, n: np.where((n[:, 2] > .2)[:, None], l, np.where((n[:, 2] < -.3)[:, None], d * .8, m))), studs=False)
    for tag in ("FL", "FR", "HL", "HR"):
        n = "Shin" + tag
        lo, hi = (M_[tag] if tag in M_ else M[n].box)(.72, 1.06)
        b.put(n, X.cuff((lo[0], lo[1], .70), (hi[0], hi[1], 1.08), ROSE, "gold", .08, .055, buckle=False), studs=False)
        if tag in KNEE:
            z, x = KNEE[tag], (lo[0] + hi[0]) / 2
            y = min(M[n].face((x, 0, z + d), (0, -1, 0))[1] for d in (-.3, -.1))
            b.put(n, X.plate((x, y - .05, z + .30), (0, -1, .10), (0, 0, -1), .30, .72, "gold", .09, .20, ridge=False), studs=False)
            b.put(n, *X.jewel((x, y - .13, z - .02), (0, -1, .05), .13, LIGHT, ROSE, 8, long=1.3), studs=False)
    for v in b.pet.parts["Jaw"].verts:                      # no face of the jaw shares a plane with the head
        v[:] = A(v) + (.013, .011, -.013)
