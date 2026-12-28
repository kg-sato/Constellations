"""PhotonMantis in the MIX look: legs and arms of square stepped bars with silver plates, an abdomen of blocks that slide into each other with light in the gaps, plates down chest and back"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.0
BARE = ("Head",)                                            # an insect has no snout
A = np.array
LIGHT = (90, 230, 255)
LEAF, LIME, MOSS, NIGHT = (88, 188, 48), (156, 236, 74), (26, 88, 56), (16, 52, 48)
SILVER, GREEN = ((112, 122, 162), (206, 214, 236), (250, 252, 255)), ((40, 120, 44), (124, 214, 60), (208, 255, 140))
P, K = A((0, -1.66, 7.28)), 1.42
at = lambda *p: F.turn((6, 0, 0)) @ A(p, float) * K + P                                                          # noqa: E731
LEGS = {"FL": ((.62, -.05, 3.44), (2.30, -.92, 4.72), (3.05, -2.05, 0)), "FR": ((-.62, -.05, 3.44), (-2.30, -.62, 4.66), (-3.05, -1.45, 0)),
        "HL": ((.62, .72, 3.34), (2.20, 1.85, 4.62), (3.00, 2.75, 0)), "HR": ((-.62, .72, 3.34), (-2.20, 2.15, 4.62), (-3.00, 3.35, 0))}
ARMS = {"L": ((.62, -1.22, 6.20), (2.35, -1.55, 7.42)), "R": ((-.62, -1.22, 6.20), (-2.35, -2.05, 6.05))}
chest = F.curve([(0, 1.05, 3.30), (0, .35, 3.42), (0, -.28, 4.10), (0, -.78, 5.05), (0, -1.12, 6.10), (0, -1.32, 6.72)], 10)
line = F.curve([(0, .85, 3.30), (0, 1.8, 3.30), (0, 2.9, 3.16), (0, 4.0, 3.32), (0, 4.95, 3.92), (0, 5.45, 4.72)], 7)
wide = np.interp(np.linspace(0, 1, 8), [0, .3, .55, .8, 1], [.62, .98, .96, .66, .26])


def bar(a, z, sizes, up, cols, flat=1.0):
    """a square limb in steps: one block with broken ends for each size"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    y = X.unit(A(up, float) - d * (A(up, float) @ d))
    x = np.cross(d, y)
    n, ln, got = len(sizes), np.linalg.norm(z - a), []
    for i, w in enumerate(sizes):
        p, q = a + (z - a) * i / n - d * .04 * ln * (i > 0), a + (z - a) * (i + 1) / n
        row = lambda o, k: X.square(o, x, y, w * k, w * k * flat, .30 * w)                                       # noqa: E731, B023
        c = A(cols[i % len(cols)], float)
        got.append(X.rings([row(p, .84), row(p + d * w * .22, 1), row(q - d * w * .22, 1), row(q, .84)], [X.lighter(c, .18), c, X.lighter(c, .18)]))
    return X.join(*got)


def before(b):
    parts = b.pet.parts
    for s in (1, -1):                                       # the dark dome of each eye steps back behind the new iris
        X.shift(b, "HeadFace", lambda mid, col: mid[0] * s > 0, (-.10 * s, .26, -.02))                            # noqa: B023
    X.drop(b, "Body", lambda mid, col: mid[2] < 5.95 and abs(mid[0]) < .5)
    X.drop(b, "BodyGlow", lambda mid, col: mid[2] < 6.2)
    p = parts["Body"]
    p.cols = [LEAF if u else c for c, u in zip(p.cols, p.uvs)]
    for tag, (hip, knee, foot) in LEGS.items():
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .95 or col[1] > col[2] * 1.3)
        h, k, e = A(hip), A(knee), A(foot, float)
        s = 1 if hip[0] > 0 else -1
        d, q = k - h, e - k
        up = np.cross(d, (0, -s, 0))
        up = X.unit(up) * (1 if up[2] > 0 else -1)
        b.put("Leg" + tag, bar(h - d * .10, k + d * .02, (.40, .37, .32, .27), up, [LEAF]), studs=False)
        b.put("Leg" + tag, X.plate(h + d * .22 + up * .40, up, d, .27, 1.55, SILVER, .10, .16, rivets=True), studs=False)
        out = X.unit(np.cross(X.unit(q), (0, 1, 0)) * s)
        out = out if out[0] * s > 0 else -out
        b.put("Shin" + tag, bar(k + q * -.045, k + q * .93, (.33, .29, .25, .20, .16), (0, -1, 0), [LEAF, LEAF, LEAF, MOSS, NIGHT]), studs=False)
        b.put("Shin" + tag, X.plate(k + q * -.02 + out * .35, out, q, .25, 1.45, SILVER, .10, .22), X.stud(k + (0, -.33, -.06), (0, -1, 0), .15, "silver", 8), studs=False)
        for t, z in ((.60, .8), (.76, .5)):
            r = k + q * t + out * .18
            b.put("Shin" + tag, X.claw([r, r + out * .30 * z + q * .03, r + out * .62 * z + q * .10], .13 * z + .03, (206, 214, 236)), studs=False)
    for tag, (sh, el) in ARMS.items():
        X.drop(b, "Arm" + tag, lambda mid, col: col[1] > col[2] * 1.3)
        sh, e = A(sh), A(el)
        d = e - sh
        up = np.cross(X.unit(d), (0, -1, 0))
        up = X.unit(up) * (1 if up[2] > 0 else -1)
        b.put("Arm" + tag, bar(sh - d * .08, e, (.36, .44, .36, .26), up, [LEAF]), studs=False)
    # the abdomen: seven blocks, light in the gaps
    keep = lambda mid, col: mid[1] > 5.0 and min(col) > 120                                                      # noqa: E731
    X.drop(b, "Tail", lambda mid, col: not keep(mid, col))
    p = parts["Tail"]
    on = [i for i, u in enumerate(p.uvs) if not u]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in on])
    p.sign = [False] * len(on)
    for i in range(7):
        o, z = line[i], line[i + 1]
        d = z - o
        u = X.unit(np.cross((1.0, 0, 0), d))
        r, e = wide[i] * 1.0, wide[i + 1] * 1.0
        row = lambda t, w: X.square(o + d * t, A((1.0, 0, 0)), u, w, w * .94, .26 * w)                           # noqa: E731, B023
        c = A((LEAF, (70, 164, 52))[i % 2], float)
        b.put("Tail", X.rings([row(-.04, r * .84), row(.06, r * 1.0), row(.60, (r + e) * .52), row(.80, e * .90)], [X.lighter(c, .20), c, X.lighter(c, -.18)]), studs=False)
        b.put("Tail", X.plate(o + d * .02 + u * (r * .94 + .02), u + X.unit(d) * -.05, d, r * .52, .74 * np.linalg.norm(d), SILVER if i % 2 == 0 else GREEN, .09, .16, rivets=False), studs=False)


def dress(b, M):
    B = M["Body"]
    for i, k in ((3, .80), (5, .84), (7, .96)):
        p, t, _ = F.along(chest, i)
        t = X.unit(t)
        front = np.cross(t, (1.0, 0, 0))
        front = front if front[1] < 0 else -front
        for o, metal in ((front, SILVER), (-front, GREEN)):
            r = max((B.face(p + t * e, o) - p) @ o for e in (-.2, 0, .2))
            q = p + o * (r + .03)
            b.put("Body", X.plate(q + t * .38 * k, o, -t, .46 * k, .80 * k, metal, .10, .22, ridge=o is not front), studs=False)
            if o is front:
                set_, stone = X.jewel(q + o * .08, o, .15 * k, LIGHT, "silver", 6, up=t, long=1.35)
                b.put("Body", set_, studs=False)
                b.put("BodyGlow", stone, studs=False)
            else:
                b.put("Body", X.claw([q, q + o * .30 - t * .06, q + o * .58 - t * .26], .15 * k, (206, 214, 236)), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # the lamp at the end of each feeler hangs on it
        feel = F.curve([at(x * s, y, z) for x, y, z in ((.20, -.24, .60), (.40, -.42, 1.10), (.72, .10, 1.55), (1.02, 1.10, 1.62), (1.22, 1.95, 1.30))], 8)
        b.put("Ear" + tag, X.beam(feel[6], feel[8], (0, 0, 1), (1, 0, 0), .05, .09, LIME), studs=False)
    for names, by in ((("WingLGlow", "WingRGlow"), (0, .004, 0)),):      # no two parts keep a face in one plane
        for n in names:
            for v in b.pet.parts[n].verts:
                v += Vector(by)
