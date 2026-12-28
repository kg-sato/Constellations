"""WindBunny in the MIX look: the wraps of a boxer round both forearms, a nose of its own, a gold ring in each ear, a clasp on the scarf"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, .92
A = np.array
CLOTH, ROSE = ((150, 170, 196), (232, 244, 248), (255, 255, 255)), ((176, 60, 110), (255, 140, 186), (255, 206, 226))
LIGHT = (255, 128, 190)
RUFF = [(0, (96, 184, 184)), (.45, (206, 242, 234)), (1, (250, 255, 252))]


def plain(b, B):
    """takes the nostrils of the step off the snout: this one has a nose of its own"""
    s = B.snout
    X.drop(b, "Head", lambda mid, col: B.into(mid)[1] < s["y0"] + .08 and B.into(mid)[2] > s["z0"] + .35 * (s["z1"] - s["z0"]))


def before(b):
    for tag, y in (("FL", -1.55), ("FR", -1.30)):           # the old wraps
        X.drop(b, "Shin" + tag, lambda mid, col, y=y: mid[1] > y and min(col) > 140)
    X.drop(b, "Body", lambda mid, col: mid[1] < -.6 and mid[2] < 4.0 and min(col) > 70)       # the old ruff and brush looked like a heap of bricks
    X.drop(b, "Tail", lambda mid, col: True)


def dress(b, M):
    f = b.heads[0]
    for tag, s, e, w in (("FL", 1, (1.44, -.62, 2.72), (1.34, -1.62, 2.72)), ("FR", -1, (1.46, -.42, 2.62), (1.22, -1.36, 2.18))):
        e, w = A(e) * (s, 1, 1), A(w) * (s, 1, 1)
        z = X.unit(e - w)
        x = X.unit(np.cross((0, 0, 1.0), z) * (1 if np.cross((0, 0, 1.0), z)[0] > 0 else -1))
        R, c = np.stack([x, np.cross(z, x), z], 1), e * .52 + w * .48
        for h0, h1, r in ((-.02, .24, .36), (-.34, -.08, .33)):
            k = X.cuff((-r, -r, h0), (r, r, h1), CLOTH, ROSE, .05, .04, stitches=False, buckle=False, rivets=False)
            full = X.rings([X.square(A((0, 0, h)), *np.eye(3)[:2], r, r, r * .32) for h in (h0 + .04, h1 - .04)], [CLOTH[0]])       # the padding inside, so that no wrap is hollow
            b.put("Shin" + tag, *[F.Skin([(np.asarray(q) @ R.T + c).view(X.Kept) for q in g.q], g.c) for g in (k, full)], studs=False)
        o = c + x * .50 * s * (1 if x[0] > 0 else -1) + z * .1
        path = [o + (.05 * s * t, .62 * t, -.30 * t - .18 * t * t) for t in np.linspace(0, 1, 9)]
        b.put("Shin" + tag, X.tuft(path, np.tile((1.0 * s, 0, .1), (9, 1)), .11, .07, "slab", [(0, (206, 224, 236)), (1, (255, 255, 255))]), studs=False)
    plain(b, M["Head"])
    H = M["Head"]
    s, h = H.snout, H.h
    w, t = (s["x1"] - s["x0"]) * .34, s["z1"] - s["z0"]
    o = A(((s["x0"] + s["x1"]) / 2, s["y0"], s["z1"]))
    pad = F.hull([o + (e * w * k, y * h, -z * t) for e in (-1, 1) for k, y, z in ((.8, .8, -.10), (1, .8, .12), (.7, -.9, -.02), (.85, -.9, .16), (.18, -.8, .52), (.18, .8, .60), (.5, -1.2, .10))])
    b.put("Head", X.seat(X.refine(F.bare([pad]).paint(lambda c, n: F.mix((214, 84, 140), (255, 176, 208), np.clip(.45 + .55 * n[:, 2], 0, 1))), 1.2), H), studs=False)      # a hare's nose: broad above, narrow below
    for s, tag in ((1, "L"), (-1, "R")):
        for q, r in ((.96, .30), (1.24, .25)):
            p = f.at(((q + .34) * s, .80 + (q - .74) * 1.45, .46))
            b.put("Ear" + tag, X.link(p, (.3 * s, 0, 1), (.55 * s, .83, 0), r * 1.3, r * 1.3, .05, "gold"), studs=False)
    B = M["Body"]
    for z, n, gap in ((2.74, 3, .40), (3.02, 4, .40), (3.32, 5, .38), (3.62, 4, .38)):
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            y = min(B.face((x + d, 0, z - e), (0, -1, 0))[1] for d in (-.12, .12) for e in (.04, .3)) - .03
            path = [(x * (1 - .10 * t), y - .10 * t, z + .16 - .80 * t) for t in np.linspace(0, 1, 9)]
            b.put("Body", X.tuft(path, np.tile((x * .4, -1, .15), (9, 1)), gap * .66, .16, "flame", RUFF), studs=False)
    line = F.curve([(0, 1.45, 1.95), (0, 1.95, 2.10), (0, 2.25, 2.55), (0, 2.28, 3.05)], 12)
    for i, n, long, r in ((11, 4, .62, .10), (7, 6, .92, .22), (3, 6, .90, .26)):      # a brush of three wreaths, the lowest one last
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        for k in range(n):
            a = 2 * np.pi * (k + .5 * (i == 7)) / n
            o = side * np.cos(a) + up * np.sin(a)
            path = [p + o * (r + .20 * np.sin(q * 2.4)) + t * long * q for q in np.linspace(0, 1, 9)]
            b.put("Tail", X.tuft(path, np.tile(o, (9, 1)), .30, .17, "flame", RUFF), studs=False)
    lo, hi = B.box(3.9, 4.4)
    set_, stone = X.jewel((0, lo[1] - .16, 3.98), (0, -1, .1), .20, LIGHT, "gold", 8)
    b.put("Body", set_, stone, studs=False)
