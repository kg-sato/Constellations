"""PrismFox in the MIX look: silver bracers with a prism, a girth with a buckle for the bag in which it carries the light away, the shard on its brow set in silver"""
import sys

import numpy as np
from mathutils import Vector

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


def brow(ends=.30, high=1, wide=1.01, long=8, back=1):
    """the step lays a flat plank over both eyes: its ends step back and get thin, and a ridge runs over the middle of the forehead, `high` cubes above it.
    back = how many cubes the ends step back; 0 where a brow has to cover a wide lid"""
    step = next(m for m in list(sys.modules.values()) if (getattr(m, "__file__", None) or "").endswith("beast_mix.py"))
    if hasattr(step, "plank"):
        return
    step.plank = step.muzzle

    def muzzle(B, eyes, nosed, bed, tint):
        got = step.plank(B, eyes, nosed, bed, tint)
        S, h, lo = B.solid, B.h, B.lo
        c = np.argwhere(tint == 3)
        x = lo[0] + (c[:, 0] + .5) * h
        for ring, mid, _ in eyes:
            u = (x - mid[0]) * np.sign(mid[0]) / (np.ptp(ring[:, 0]) / 2)                                      # -1 at the nose, 1 at the temple
            outer = (x * mid[0] > 0) & (u > 0)
            j, k = c[outer, 1].min(), c[outer, 2].min()
            for q in c[outer & ((c[:, 1] < j + back * (1 + (u > .5))) | (c[:, 2] > k) & (u > ends) | (u > .82))]:
                if not B.raw[tuple(q)]:
                    S[tuple(q)] = bed[tuple(q)] = False
                    tint[tuple(q)] = 0
        j = c[:, 1].min()
        mid = [i for i in range(S.shape[0]) if abs(lo[0] + (i + .5) * h) < wide * h]
        for d in range(long):
            top = max((np.nonzero(S[i, j + d])[0].max() for i in mid if S[i, j + d].any()), default=None)
            for i in mid if top is not None else ():
                S[i, j + d, top - 1:top + 1 + high] = bed[i, j + d, top - 1:top + 1 + high] = True
                tint[i, j + d, top + 1:top + 1 + high] = 2
        return got
    step.muzzle = muzzle


def crown(b, P, K, tilt, flat, side, snout=None):
    """the carved brow flares into two horns: what stands above `flat` or beyond `side` (in the space of the builder's head) comes down before the cubes are made.
    snout = (where it begins, how much narrower and lower its end is)"""
    p, R = b.pet.parts["Head"], F.turn((tilt, 0, 0))
    for j in {j for f, u in zip(p.faces, p.uvs) if u for j in f}:
        q = (A(tuple(p.verts[j])) - P) @ R / K
        if q[2] > flat - .10 and abs(q[0]) > side:
            q[0] = np.sign(q[0]) * (side + (abs(q[0]) - side) * .2)
        if q[2] > flat:
            q[2] = flat + (q[2] - flat) * .1
        if snout and q[1] < snout[0]:
            t = min(1, (snout[0] - q[1]) / .7)
            q[0], q[2] = q[0] * (1 - snout[1] * t), q[2] - max(0, q[2] + .10) * snout[2] * t
        p.verts[j] = Vector(R @ q * K + P)


def before(b):
    brow()
    crown(b, A((0, -2.66, 2.74)), 1.38, 5, .50, .66)
    p, R = b.pet.parts["Head"], F.turn((5, 0, 0))           # the end of its snout is plum all round
    p.cols = [(74, 24, 66) if u and ((np.mean([tuple(p.verts[j]) for j in f], 0) - (0, -2.66, 2.74)) @ R / 1.38)[1] < -1.40 else c for f, c, u in zip(p.faces, p.cols, p.uvs)]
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
