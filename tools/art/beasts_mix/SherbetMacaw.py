"""SherbetMacaw in the MIX look: a breast of feathers in rows of red, amber, yellow and blue, brows of dark steel and gold, the medal of the storm before it"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", .9, 1.1
TILT = {"Head": 10, "Jaw": 36}
BARE = ("Head",)
A = np.array
RED, STEEL, LIGHT = (250, 76, 60), ((22, 30, 84), (46, 66, 150), (120, 150, 226)), (110, 214, 255)


def before(b):
    p = b.pet.parts["Body"]                                 # the painted breast went through to its back
    p.sign = [False] * len(p.faces)
    for i, f in enumerate(p.faces):
        if p.uvs[i] and np.mean([p.verts[j][1] for j in f]) > .1 and (p.cols[i][2] > 90 or p.cols[i][1] > 140):
            p.cols[i] = RED
    p = b.pet.parts["Head"]                                 # the thin lines on its cheek became crumbs
    p.cols = [(255, 246, 222) if u and max(c) < 150 else c for c, u in zip(p.cols, p.uvs)]


def dress(b, M):
    B = M["Body"]
    rows = ((2.66, 3, (40, 92, 226), (130, 196, 255)), (3.00, 4, (222, 150, 34), (255, 236, 120)), (3.34, 5, (222, 150, 34), (255, 226, 96)), (3.68, 4, (206, 84, 30), (255, 176, 74)))
    for z, n, lo, hi in rows:
        mid = min(B.face((x, 0, z - e), (0, -1, 0))[1] for x in (-.2, 0, .2) for e in (.05, .3, .55))
        for x in (np.arange(n) - (n - 1) / 2) * .46:
            b.put("Body", X.scale((x, mid + .22 * x * x - .04, z + .14), (x * .45, -1, .10), (0, 0, -1), .66, .25, (F.mix(lo, (60, 10, 20), .25), lo, hi), .07), studs=False)
    tag = lambda mid, col: abs(mid[0]) < .3 and mid[1] < -1.2 and 3.7 < mid[2] < 4.75                            # noqa: E731
    front = B.face((0, 0, 4.2), (0, -1, 0))[1]              # the medal hangs before the breast
    v = [q[1] for q in X.points(b, "Body", tag)]
    for n in ("Body", "BodyGlow"):
        X.shift(b, n, tag, (0, min(0, front - .02 - np.percentile(v, 70)) if v else 0, 0))
    m = F.turn((10, 0, 0))
    h = lambda q: A(q, float) @ m.T * 1.62 + (0, -1.25, 5.62)                                                    # noqa: E731
    pts = A([(.10, -.52, .40), (.14, -.76, .30), (.48, -.50, .44), (.80, .20, .68), (.60, -.18, .30), (.14, -.66, .22), (.30, -.02, .56), (.46, .20, .60)])
    mid = pts.mean(0)
    for k, off, t in ((1.04, (0, 0, .02), STEEL), (.80, (.02, -.05, .07), X.METAL["gold"])):
        for q in F.both(F.hull(mid + (pts - mid) * k + A(off))):
            b.put("Head", X.refine(F.bare([(h(q[0]), q[1])]).paint(lambda c, n, t=t: F.mix(t[1], t[2], np.clip(n[:, 2], 0, 1)) - np.clip(-n[:, 2:], 0, 1) * 40), 1.0), studs=False)
