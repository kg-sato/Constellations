"""GravitonHippo in the MIX look: iron shackles with a lock and a golden rim round its square ankles, round links that hang upwards, plates of the temple with rivets on shoulder and haunch, its whirl in a round window on each flank"""
import numpy as np

import _fine as X
import _s10_abyss as W

PUPIL, FIERCE, EYE = "wide", 1.0, 1.05
LEAN = 2
TILT = {"Head": -11, "Jaw": 45}
A = np.array
STONE = ((40, 38, 70), (84, 82, 126), (158, 156, 204))
gold = lambda mid, col: col[0] > 150 and col[0] - col[2] > 70                                                   # noqa: E731


def top(B, p, o, spots):
    """the middle p of a plate, moved out to the highest cube face below it; spots = where it could touch, from its middle"""
    return p + o * (max(B.face(p + A(q), o) @ o for q in spots) - p @ o)


def before(b):
    b.light = b.pet.parts["BodyGlow"].glow
    X.drop(b, "BodyGlow", lambda mid, col: True)            # the sign of its power comes back as a whirl in a round window
    p = b.pet.parts["Body"]
    h = b.pet.parts["Head"]                                 # a muzzle in one blue: its rose edge is the lip
    h.cols = [(108, 120, 190) if u and c[0] > 225 and c[1] < 200 else c for c, u in zip(h.cols, h.uvs)]
    p.sign = [False] * len(p.faces)                         # folds are painted on the cubes
    X.shift(b, "Stone1", lambda mid, col: mid[2] > 5.9, (0, 0, -.30))
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Shin" + tag, gold)
        b.pet.parts["Shin" + tag].sign = [False] * len(b.pet.parts["Shin" + tag].faces)
        X.drop(b, "Leg" + tag, lambda mid, col: True)


def dress(b, M):
    for tag in ("FL", "FR", "HL", "HR"):
        s, B = 1 if tag[1] == "L" else -1, M["Shin" + tag]
        lo, hi = B.box(.66, .98)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .64), (hi[0], hi[1], 1.0), "iron", "gold", .10, .06, stitches=False, buckle=False, rivets=False), studs=False)
        lock = A(((lo[0] + hi[0]) / 2, lo[1] - .12, .82))
        b.put("Shin" + tag, X.plate(lock + (0, 0, .24), (0, -1, 0), (0, 0, -1), .20, .48, "gold", .07, .0, ridge=False, rivets=False), X.stud(lock + (0, -.06, 0), (0, -1, 0), .09, "iron"), studs=False)
        o = A(((hi if s > 0 else lo)[0] + .16 * s, (lo[1] + hi[1]) / 2, .84))
        b.put("Shin" + tag, X.chain([o + (-.05 * s, 0, 0), o + (.18 * s, .05, .20), o + (.26 * s, .10, .62), o + (.14 * s, .14, 1.10)], .36, .24, .05, "gold", (0, 1, 0)), studs=False)
        y = b.pet.parts["Leg" + tag].pivot[1]
        z = 2.98 if tag[0] == "F" else 2.86
        x = abs(top(M["Leg" + tag], A((s, y, z - .5)), A((s, 0, 0.0)), [(0, e, d) for e in (-.42, 0, .42) for d in (-.5, -.2, .1, .4)])[0])
        b.put("Leg" + tag, X.plate((s * (x + .04), y, z), (s, 0, .10), (0, 0, -1), .52, 1.12, STONE, .12, .18), studs=False)
    for s in (1, -1):
        q = M["Body"].face((0, .42, 2.95), (s, 0, 0))
        o = A((s, 0, 0))
        ro = lambda k, x, n=10: X.ring_of(n, q + o * x, A((0, 1.0, 0)), A((0, 0, 1.0)), k)                       # noqa: E731, B023
        dark, mid_, high = X.tones(STONE)
        gd, gm, gl = X.tones("gold")
        b.put("Body", X.rings([ro(.86, -.12), ro(.86, .07), ro(.79, .13), ro(.70, .13), ro(.66, .05), ro(.66, -.12)], [dark, high, mid_, gm, gd, dark], loop=True), X.rings([ro(.68, -.12), ro(.67, .02)], [(24, 18, 44)]), studs=False)
        b.solid("BodyGlow", [W.swirl(q + o * .05, o, .24, .60, 270, .15, .05, a, 10) for a in (0, 180)], b.light)
        b.put("BodyGlow", X.rings([ro(.17, -.02, 8), ro(.17, .06, 8), ro(.07, .12, 8)], [b.light]), studs=False)
        for i in range(6):
            t = np.pi / 3 * i
            b.put("Body", X.stud(q + (.12 * s, np.cos(t) * .78, np.sin(t) * .78), o, .055, "gold"), studs=False)
