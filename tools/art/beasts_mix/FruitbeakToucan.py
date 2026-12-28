"""FruitbeakToucan in the MIX look: rows of stiff feathers from cream to red on its breast, cuffs of painted leather round its shanks, a great stone of light in gold
on both sides of the ram; its leaves are cut from fewer planes"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.12
TILT = {"Head": 10, "Jaw": 27}
BARE = ("Head", "Jaw")
LEAN, COUNT = 3, 33
LIGHT = (255, 232, 84)
RED = ((104, 24, 40), (196, 54, 44), (255, 128, 84))
BIB = (((214, 176, 128), (255, 242, 206), (255, 255, 246)), ((226, 160, 60), (255, 224, 130), (255, 248, 200)), ((214, 122, 24), (255, 196, 56), (255, 236, 140)),
       ((190, 74, 20), (255, 142, 34), (255, 206, 110)), ((134, 22, 34), (216, 50, 44), (255, 130, 90)))
LEAF = [(0, (14, 78, 60)), (.40, (38, 150, 70)), (.80, (120, 214, 76)), (1, (206, 244, 120))]
LEAF2 = [(0, (18, 60, 70)), (.45, (26, 118, 84)), (1, (92, 196, 92))]
A = np.array
FRUIT = []
green = lambda mid, col: col[1] > col[0] * 1.12 and col[1] > col[2] * 1.12                                       # noqa: E731


def head():
    from beasts import _s7_face as E
    return E.Frame((0, -1.45, 6.55), 1.70, (10, 0, 0))


def before(b):
    FRUIT.clear()
    for tag in "LR":
        X.drop(b, "Shin" + tag, lambda mid, col: .55 < mid[2] < 1.6)
        X.drop(b, "Wing" + tag, green)
    p = b.pet.parts["Body"]                                 # the fruits, cut from fewer planes
    v = A([tuple(q) for q in p.verts])
    p.sign = [False] * len(p.faces)                         # the painted bib had gone right through its back
    p.cols = [(38, 46, 100) if u and c[0] > c[2] and v[list(f)].mean(0)[1] > -.1 else c for f, c, u in zip(p.faces, p.cols, p.uvs)]
    for g in X.groups_of(p.faces):
        w, c = v[sorted({j for i in g for j in p.faces[i]})], np.mean([p.cols[i] for i in g], 0)
        if not p.uvs[g[0]] and c[0] > 200 and c[1] < 215 and .3 < np.ptp(w, 0)[2] < .95 and np.ptp(w, 0)[0] < .7:
            FRUIT.append((w.min(0), w.max(0), tuple(c)))
    X.drop(b, "Body", lambda mid, col: any(np.linalg.norm(mid - (lo + hi) / 2) < .02 for lo, hi, _ in FRUIT))
    for part in ("Body", "Crest", "Tail"):
        X.drop(b, part, green)
    f = head()
    X.drop(b, "BeakGlow", lambda mid, col: mid[1] > f.at((0, -1.32, .1))[1])       # the winding line on the ram: a stone takes its place
    tip = f.at((0, -2.60, -.86))
    p = b.pet.parts["Head"]
    for v in p.verts:                                       # the ram ends in a point, not in a knob
        d = A(tuple(v)) - tip
        if np.linalg.norm(d) < .20:
            v[0], v[1] = tip[0] + d[0] * .1, tip[1] + d[1] * .1


def leaf(b, part, side, root, way, long, wide, colours=LEAF, rows=6, up=(0, -1, .25), curl=.10, tone=1.0, stem=.2):
    from beasts import _s14_tree as Y
    g = Y.leaf(root, way, up, long, wide, colours, fold=.24, curl=curl, teeth=.20, veins=0, rows=rows, thick=.06, stem=stem, tone=tone)[0]
    g = F.Skin([np.asarray(q).view(X.Kept) for q in g.q], g.c)
    b.put(part, X.mirror(g) if side < 0 else g, studs=False)


def dress(b, M):
    B = M["Body"]
    for (z, n, gap), col in list(zip(((5.02, 3, .50), (4.62, 4, .50), (4.20, 5, .48), (3.76, 4, .50), (3.32, 3, .50)), BIB))[::-1]:
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            way = X.unit((x * .5, -1, -.15))
            y = min(B.face((x + e, 0, z - d), (0, -1, 0))[1] for e in (-.12, .12) for d in (.05, .3, .5))
            b.put("Body", X.scale((x, y - .06, z + .10), way, (0, 0, -1), .74, gap * .54, col, .08), studs=False)
    for tag in "LR":
        lo, hi = M["Shin" + tag].box(.72, 1.06)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .70), (hi[0], hi[1], 1.10), RED, "gold", .08, .05, stitches=False, buckle=False, rivets=False), studs=False)
    for lo, hi, c in FRUIT:
        r, m, long = (hi - lo)[0] / 1.9, (lo + hi) / 2, (hi - lo)[2]
        k = F.bare([F.loft([(m[0], m[1], hi[2] - long * t) for t in (0, .30, .62, .84, 1)], [r * q for q in (.20, .45, 1.0, .88, .35)], 6, (0, 1, 0))]).paint(lambda q, n: F.mix(c, (255, 226, 160), np.clip(n[:, 2] * .7, 0, 1)))      # noqa: B023
        b.put("Body", F.Skin([np.asarray(q).view(X.Kept) for q in k.q], k.c), studs=False)
    f = head()
    for s in (1, -1):
        set_, stone = X.jewel(f.at((.415 * s, -.98, .16)), f.to((s, 0, .06)), .40, LIGHT, "gold", 8, f.to((0, 0, 1)), 1.1)
        b.put("Head", set_, studs=False)
        b.put("BeakGlow", stone, studs=False)
    for x, l in ((0, 2.5), (.42, 2.1), (-.42, 2.1), (.86, 1.6), (-.86, 1.6)):
        leaf(b, "Crest", 1, f.at((x * .28, .06 + abs(x) * .16, .48 - abs(x) * .14)), (x * .95, .95, 1.15 - abs(x) * .45), l, .40, rows=5, up=(x * .3, -1, .6), curl=.12)
    for x, l in ((0, 3.3), (.62, 2.8), (-.62, 2.8)):
        leaf(b, "Tail", 1, (x * .3, 2.05, 3.22 - abs(x) * .1), (x, 1.45, -.42), l, .66, rows=5, up=(x * .3, .3, 1))
    joint = ((.85, -.30, 5.05), (2.35, .40, 6.10), (3.45, -.20, 7.35), (3.85, -.35, 8.05))
    P = lambda t: A([np.interp(t, (0, 1, 2, 3), [q[i] for q in joint]) for i in range(3)])                       # noqa: E731
    for s, tag in ((1, "WingL"), (-1, "WingR")):
        for i, (t, way, long, wide) in enumerate(((2.9, (.45, .10, 1), 2.5, .58), (2.5, (1.0, .16, .62), 3.1, .66), (2.1, (1.15, .24, .10), 3.35, .70), (1.75, (1.05, .34, -.42), 3.2, .70), (1.3, (.82, .44, -.86), 2.9, .68), (.85, (.52, .52, -1.05), 2.55, .64), (.45, (.24, .56, -1.1), 2.1, .56))):
            leaf(b, tag, s, P(t) + (0, .05 + .05 * i, 0), way, long, wide, rows=6 if i < 4 else 5, curl=.08, tone=(1, .93)[i % 2])
        for t, way, long in ((2.45, (.85, .05, .60), 1.65), (1.75, (.95, .15, -.35), 1.75), (.95, (.50, .25, -.90), 1.6)):
            leaf(b, tag, s, P(t) + (0, -.20, .06), way, long, .80, LEAF2, 4, curl=.14)
    for x, z, y in ((.30, 4.98, -2.1), (-.30, 4.98, -2.1)):  # two leaves over the great fruit
        leaf(b, "Body", 1, (x * .3, y, z - .35), (x * 3, -.3, .35), .62, .20, rows=4, up=(0, -.4, 1), stem=0)
