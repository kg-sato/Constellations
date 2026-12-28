"""SkyUnicorn in the MIX look: plates of gold on its shoulders, a girth that holds the banner, the breastplate in front of the cubes"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", .85, 1.2
COUNT = 36
TILT = {"Head": 36, "Jaw": 40}
A = np.array
_fox = importlib.util.spec_from_file_location("fox_brow", os.path.join(os.path.dirname(os.path.abspath(__file__)), "PrismFox.py"))
FOX = importlib.util.module_from_spec(_fox)                 # brow() and crown() are written there
_fox.loader.exec_module(FOX)
WINE, LIGHT = ((84, 10, 76), (160, 26, 124), (226, 84, 178)), (255, 150, 226)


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
    FOX.crown(b, A((0, -3.25, 4.26)), 1.42, 36, .46, .50, (-.85, .20, .22))
    p, R = b.pet.parts["Head"], F.turn((36, 0, 0))          # a snout of warm white that blushes to its end: pure white turned grey in the shade
    for i, f in enumerate(p.faces):
        if p.uvs[i]:
            y = float(np.mean([((A(tuple(p.verts[j])) - (0, -3.25, 4.26)) @ R / 1.42)[1] for j in f]))
            if y < -.55:
                p.cols[i] = tuple(F.mix((255, 224, 240), (255, 178, 214), float(np.clip((-y - 1.25) / .35, 0, 1))))
    X.drop(b, "Body", lambda mid, col: mid[1] > .5)
    for tag in "LR":
        X.drop(b, "LegF" + tag, lambda mid, col: True)


def dress(b, M):
    out = X.unit((.66, -.75, 0))                            # the bevels had eaten the thin star on the banner down to a crumb: a whole one covers it
    star = F.bare([F.gem(A((.47, 1.28, 5.61)) + out * .04, out, 4, .42, .13, .12)])
    b.put("Banner", F.Skin([np.asarray(q).view(X.Kept) for q in star.q], [A((255, 226, 246), float)] * len(star.q)), studs=False)
    H = M["Head"]
    nostrils(b, H, (206, 120, 176))
    X.shift(b, "Head", lambda mid, col: H.into(mid)[1] > H.snout["y0"] + .3 and (col[2] < 150 or col[1] < 120), tuple(H.R[:, 2] * .17))       # the mask lies on the cubes
    B = M["Body"]
    p = min((B.face((x, 0, z), (0, -1, 0)) for x in (-.3, 0, .3) for z in (2.7, 3.0, 3.3)), key=lambda q: q[1])
    chest = lambda mid, col: mid[1] < -1.5                                                                      # noqa: E731
    by = min(0, p[1] - np.percentile(A(X.points(b, "Body", chest))[:, 1], 60))
    for n in ("Body", "BodyGlow"):
        X.shift(b, n, chest, (0, by, 0))
    b.put("Body", girth(B, .50, .90, WINE, "gold", .08, .06), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        L = M["LegF" + tag]
        lo, hi = L.box(2.2, 3.2)
        y = (lo[1] + hi[1]) / 2
        p = L.face((9 * s, y, 2.75), (s, 0, 0))
        b.put("LegF" + tag, X.lames(A((p[0] + .05 * s, y, 3.12)), (s, 0, .1), (0, 0, -1), .44, .52, 3, "gold", .08), studs=False)
        set_, stone = X.jewel(A((p[0] + .20 * s, y, 2.86)), (s, 0, .1), .15, LIGHT, WINE, 6, long=1.2)
        b.put("LegF" + tag, set_, stone, studs=False)
