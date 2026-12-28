"""RainbowPegasus in the MIX look: blue enamel cuffs with gold rims and a pink stone on all four legs, a girth, the bridle seated on the cubes"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", .45, 1.25
LEAN = 1
TILT = {"Head": 44, "Jaw": 50}
A = np.array
_fox = importlib.util.spec_from_file_location("fox_brow", os.path.join(os.path.dirname(os.path.abspath(__file__)), "PrismFox.py"))
FOX = importlib.util.module_from_spec(_fox)                 # brow() and crown() are written there
_fox.loader.exec_module(FOX)
ROYAL, LIGHT = ((26, 40, 130), (48, 90, 214), (120, 172, 255)), (255, 130, 208)
VIOLET = (164, 98, 250)


def girth(B, y0, y1, *a, **k):
    """a strap round the trunk: cuff() for a limb that lies along y, its front looks up"""
    lo, hi = B.box(-99, 99, lambda p: (p[:, 1] > y0) & (p[:, 1] < y1))
    s = X.cuff((lo[0], -hi[2], y0), (hi[0], -lo[2], y1), *a, **k)
    return F.Skin([np.c_[q[:, 0], q[:, 2], -q[:, 1]].view(X.Kept) for q in s.q], s.c)


def nostrils(b, B, colour):
    """dark, small and leaning, in the place of the ringed ones of the step"""
    s = B.snout
    w, t = s["x1"] - s["x0"], s["z1"] - s["z0"]
    X.drop(b, "Head", lambda mid, col: B.into(mid)[1] < s["y0"] + .08 and B.into(mid)[2] > s["z0"] + .35 * t)
    for e in (1, -1):
        b.put("Head", X.seat(X.hole(((s["x0"] + s["x1"]) / 2 + e * .27 * w, s["y0"], s["z1"] - .40 * t), (e * .3, -1, 0), .10 * w, colour, 26 * e), B), studs=False)


def before(b):
    FOX.brow(back=0)
    FOX.crown(b, A((0, -2.85, 6.52)), 1.4, 44, .46, .50)
    X.LEAN[0] = 0                                           # only the feathers of the builder are lean
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .62)
    X.drop(b, "Body", lambda mid, col: mid[1] > -.4)        # the cloth sank into the back


def dress(b, M):
    for tag in "LR":                                        # the sixth band of the wings: the last block of a feather has only one colour
        p = b.pet.parts["Wing" + tag]
        v, root = A([tuple(q) for q in p.verts]), A((.8 if tag == "L" else -.8, -.6, 3.8))
        for g in X.groups_of(p.faces):
            w = v[sorted({j for i in g for j in p.faces[i]})]
            far = np.linalg.norm(w - root, axis=1)
            a, z = w[far.argmin()], w[far.argmax()]
            blue = {i: float((v[list(p.faces[i])] - a).mean(0) @ (z - a)) for i in g if p.cols[i][2] > max(p.cols[i][:2])}
            for i, t in blue.items():
                if t > (min(blue.values()) + max(blue.values())) / 2:
                    p.cols[i] = VIOLET
    H = M["Head"]
    X.shift(b, "Head", lambda mid, col: H.into(mid)[1] > H.snout["y0"] + .3 and col[2] < 150, tuple(H.R[:, 2] * .17))      # the mask and the bridle lie on the cubes
    X.shift(b, "HeadGlow", lambda mid, col: abs(mid[0]) < .05, tuple(H.R[:, 2] * .19))
    nostrils(b, M["Head"], (84, 130, 216))
    b.put("Body", girth(M["Body"], .12, .92, ROYAL, "gold", .09, .07), studs=False)
    for tag in ("FL", "FR", "HL", "HR"):
        lo, hi = M["Shin" + tag].box(.95, 1.30)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .92), (hi[0], hi[1], 1.32), ROYAL, "gold", .08, .06, stitches=False, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, 1.12), (0, -1, 0), .16, LIGHT, "gold", 8)
        b.put("Shin" + tag, set_, stone, studs=False)
