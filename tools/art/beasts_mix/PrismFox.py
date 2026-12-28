"""PrismFox in the MIX look: silver bracers with a prism, a girth with a buckle for the bag in which it carries the light away, the shard on its brow set in silver"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
TILT = {"Head": 5, "Jaw": 26}
A = np.array
AQUA = (110, 232, 255)


def girth(B, y0, y1, *a, **k):
    """a strap round the trunk: cuff() for a limb that lies along y, its front looks up"""
    lo, hi = B.box(-99, 99, lambda p: (p[:, 1] > y0) & (p[:, 1] < y1))
    s = X.cuff((lo[0], -hi[2], y0), (hi[0], -lo[2], y1), *a, **k)
    return F.Skin([np.c_[q[:, 0], q[:, 2], -q[:, 1]].view(X.Kept) for q in s.q], s.c)


def plain(b, B):
    """takes the nostrils of the step off the snout: this one has a nose of its own"""
    s = B.snout
    X.drop(b, "Head", lambda mid, col: B.into(mid)[1] < s["y0"] + .08 and B.into(mid)[2] > s["z0"] + .35 * (s["z1"] - s["z0"]))


def before(b):
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .15 and .2 < mid[1] < .65 and mid[2] < 2.7)              # the old strap


def dress(b, M):
    b.put("Body", girth(M["Body"], .30, .56, "leather", "gold", .07, .05), studs=False)
    for tag in ("FL", "FR"):
        B = M["Shin" + tag]
        lo, hi = B.box(.76, 1.06)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .74), (hi[0], hi[1], 1.08), "night", "silver", .08, .055, buckle=False, stitches=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, .91), (0, -1, 0), .16, AQUA, "silver", 6, long=1.2)
        b.put("Shin" + tag, set_, stone, studs=False)
    B = M["Head"]
    plain(b, B)
    X.nose(b, B, "Head", (70, 34, 70), .86, .50)
    own = lambda mid, col: abs(mid[0]) < .05 and mid[1] < -3.0                                                   # noqa: E731
    q = A(X.points(b, "HeadGlow", own))
    mid = (q.min(0) + q.max(0)) / 2
    p = B.face((0, mid[1], mid[2]), (0, 0, 1))
    X.shift(b, "HeadGlow", own, (0, 0, p[2] + .02 - mid[2]))
