"""RunetailSquirrel in the MIX look: no signs any more. Leaves of light in rims of gold lie on its shoulders and haunches and climb its tree of a tail, rings of light
go round the stones that circle it; straps with buckles round its forelegs, a belt that goes round square ribs. The tail is laid anew: locks of two blocks, whole leaves"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": 9, "Jaw": 43}
LEAN, COUNT = 3, 35
LIGHT = (120, 255, 170)
A = np.array
LINE = [(0, 2.05, 3.05), (.10, 3.30, 2.85), (.55, 4.70, 3.60), (1.00, 5.25, 5.30), (.65, 4.75, 7.20), (-.45, 3.75, 8.90), (-1.05, 3.20, 10.5), (-.60, 3.45, 11.8), (.80, 3.95, 12.75), (2.50, 4.40, 12.70), (3.75, 4.65, 11.75), (4.10, 4.70, 10.6)]
ON_TAIL = ((1, 13.6, 1.50), (1, 17.2, 1.60), (1, 21.0, 1.50), (-1, 11.5, 1.6), (-1, 15.4, 1.60), (-1, 19.6, 1.50), (1, 24.4, 1.15))       # side, place, size of the leaves of light on the tail
TAIL = [(0, (110, 32, 28)), (.18, (190, 70, 30)), (.45, (244, 128, 40)), (.72, (255, 182, 80)), (.90, (255, 222, 158)), (1, (248, 236, 208))]
LEAF = [(0, (18, 104, 84)), (.45, (54, 190, 118)), (1, (190, 255, 176))]
BARK = [(0, (66, 40, 38)), (.5, (132, 84, 60)), (1, (208, 158, 108))]


def before(b):
    parts = b.pet.parts
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag + "Glow", lambda mid, col: True)
    for part in ("StonesGlow", "Tail", "Tail2", "Tail3", "TailGlow", "Tail2Glow", "Tail3Glow"):
        X.drop(b, part, lambda mid, col: True)
    for tag in ("ShinFL", "ShinFR"):
        X.drop(b, tag, lambda mid, col: mid[2] > .75)
    X.drop(b, "Body", lambda mid, col: abs(mid[1] - .42) < .12 and np.hypot(mid[0], mid[2] - 3.05) < .35)               # the old belt, one ring round the ribs
    X.drop(b, "Head", lambda mid, col: col[1] > col[0])     # the leaves of its horns come back closer to the wood
    for tag in "LR":
        parts["Ear" + tag].uvs = [False] * len(parts["Ear" + tag].faces)


def leaf(b, part, glow, at, out, up, size, metal="gold"):
    """a leaf of light: a rim, a middle rib and two side ribs of metal, a plate of light under them"""
    d, m, l = X.tones(metal)
    o = X.unit(out)
    u = X.unit(A(up, float) - o * (A(up, float) @ o))
    s = np.cross(u, o)
    line = A([(0, 1), (.30, .62), (.50, .18), (.46, -.22), (.24, -.62), (0, -.86), (-.24, -.62), (-.46, -.22), (-.50, .18), (-.30, .62)]) * size / 1.86
    p = lambda x, y, z=0.0: A(at, float) + s * x * size + u * y * size + o * z * size                          # noqa: E731
    row = lambda k, z: [p(x / size * k, y / size * k, z) for x, y in line]                                     # noqa: E731
    b.put(part, X.rings([row(1.16, -.10), row(1.16, .03), row(1.08, .06), row(.92, .05), row(.88, -.10)], [d, l, m, d, d], loop=True),
          *[X.rings([[p(x - k, y, -.02), p(x + k, y, -.02), p(x, y, .055 if x == x0 else .03)] for x, y, k in ((x0, y0, .040), (x1, y1, .028))], [l])
            for x0, y0, x1, y1 in ((0, -.46, 0, .52), (0, -.22, .22, -.04), (0, -.10, -.22, .08), (0, .08, .19, .24), (0, .18, -.17, .33))[: 5 if size > 1 else 3]], studs=False)
    b.put(glow, X.rings([row(.90, -.08), row(.90, .0), row(.74, .03)], [LIGHT]), studs=False)


def lay(skin):
    """a cuff that was made for an upright leg goes round something that lies along y"""
    return F.Skin([np.asarray(q)[:, (0, 2, 1)][::-1].view(X.Kept) for q in skin.q], skin.c)


def tail(b):
    from beasts import _gear as G
    from beasts import _s14_tree as Y
    keep = lambda k: F.Skin([np.asarray(q).view(X.Kept) for q in k.q], k.c)                                    # noqa: E731
    line = F.curve(LINE, 36)
    way, side, front = G.ways(line, (1, 0, 0))
    front = np.where((front @ (0, -1, .35) < 0)[:, None], -front, front)
    fat = np.interp(np.arange(37), [0, 3, 7, 11, 16, 20, 24, 28, 32, 36], [.55, .95, 1.50, 2.05, 2.45, 2.35, 1.90, 1.40, .90, 0])
    where = lambda i: "Tail" if i < 12 else "Tail2" if i < 22 else "Tail3"                                       # noqa: E731
    step = np.linalg.norm(np.diff(line, axis=0), axis=1).mean()
    tone = lambda c: F.ramp(TAIL, A([np.argmin(np.linalg.norm(line - q, axis=1)) for q in c]) / 36)            # noqa: E731
    for n, i0, i1 in (("Tail", 0, 13), ("Tail2", 11, 23), ("Tail3", 21, 36)):
        idx = list(range(i0, i1 + 1, 4)) + ([i1] if (i1 - i0) % 4 else [])
        b.put(n, keep(F.bare([F.loft(line[idx], [(r * .76, r * .64) if r else 0 for r in fat[idx]], 6, side[i0])]).paint(lambda c, q: tone(c) * .74)), studs=False)
    was, X.LEAN[0] = X.LEAN[0], 2                           # its fur is what one sees of it: two blocks a lock
    for j, i in enumerate((1, 5, 9, 13, 17, 21, 25, 29)):
        r, many = fat[i], (5, 6, 7, 8, 8, 8, 7, 5)[j]
        for q in range(many):
            a = np.pi + 2 * np.pi * (q + .5 * (j % 2)) / many
            long = min(r * (1.55 if q % 2 else 1.95) + .45, (36.5 - i) * step) if j < 7 else (36.5 - i) * step * (1, .80, .92, .72, .86)[q]
            u = np.linspace(0, 1, 8)
            k = np.minimum(i + u * long / step, 36)
            at = lambda x: np.stack([np.interp(k, range(37), x[:, c]) for c in range(3)], 1)                   # noqa: E731, B023
            o = at(side) * np.sin(a) + at(front) * np.cos(a) * .84
            p = at(line) + o * (np.maximum(np.interp(k, range(37), fat), r * .16) * (.62 + .54 * u ** 2.6))[:, None]
            c0, c1 = i / 36, min((i + long / step) / 36 + .12, 1)
            cols = [(e, tuple(F.ramp(TAIL, A([c0 * (1 - e) + c1 * e]))[0])) for e in (0, .35, .7, 1)]
            b.put(where(i), X.tuft(p, o, r * np.pi / many * 1.16, r * .22, "tuft", cols, (1.0, .84, 1.08)[(q + j) % 3]), studs=False)
    X.LEAN[0] = was
    for j, (z, i, size) in enumerate(ON_TAIL):
        k = int(i)
        c = line[k] * (1 - i + k) + line[k + 1] * (i - k) + front[k] * z * fat[k] * (1.0 if z > 0 else .84)
        leaf(b, where(k), where(k) + "Glow", c, front[k] * z, way[k] + np.cross(way[k], front[k]) * (.4 if j % 2 else -.4), size)
    for j, (i, x, out, up, big) in enumerate(((10, 1, .35, .55, 2.0), (13, -1, .35, .60, 2.2), (18, 1, .40, .70, 2.4), (21, -1, .40, .80, 2.3))):       # boughs with fans of leaves
        n, a = where(i), line[i] + side[i] * x * fat[i] * .5
        e = line[i] + side[i] * x * (fat[i] + out) + A((0, -.30, up))
        b.put(n, keep(Y.root([a, a * .45 + e * .55 + (0, 0, -.15), e], (.32, .24, .10), BARK, 4, 2, seed=j)), studs=False)
        for w, z, veins in (((x * .95, -.25, .50), 1.0, 2), ((x * .80, .05, -.60), .74, 0), ((x * .15, -.15, 1), .84, 0)):
            g, v = Y.leaf(e - X.unit(w) * .20, w, (0, -1, .30), z * big, z * big * .36, LEAF, rows=5 if veins else 4, veins=veins, vein=.075, teeth=.2, curl=.12)
            b.put(n, keep(g), studs=False)
            if veins:
                b.put(n + "Glow", v, studs=False)
    top = line[26] + A((-.15, 0, fat[26] * .60))
    for w, z in (((-.75, -.10, .9), 2.2), ((-.10, .05, 1), 2.7), ((.65, -.10, .9), 2.3)):
        b.put("Tail3", keep(Y.leaf(top, w, (0, -1, .30), z, z * .33, LEAF, rows=4, veins=0, teeth=.2, curl=.10)[0]), studs=False)
    from beasts import _s7_face as E
    f = E.Frame((0, -2.90, 3.62), 1.62, (9, 0, 0))
    for s in (1, -1):                                       # a twig that carries each leaf of its horns
        for a, z, w, ln in (((.98, .84, 1.95), (1.02, .74, 2.50), (.3 * s, -.1, 1), 1.10), ((.98, .92, 1.66), (1.10, .92, 1.84), (s, .2, .5), .95)):
            p, q = f.at((a[0] * s, *a[1:])), f.at((z[0] * s, *z[1:]))
            b.put("Head", keep(F.bare([F.loft([p, q + X.unit(w) * .1], [.075, .045], 4, (0, 1, .1))]).paint(lambda c, n: np.tile(A(BARK[1][1], float), (len(c), 1)))),
                  keep(Y.leaf(q - X.unit(w) * .04, w, (0, -1, .4), ln, .33, LEAF, rows=4, veins=0, teeth=.2)[0]), studs=False)


def dress(b, M):
    tail(b)
    for v in b.pet.parts["ShinHR"].verts:                   # its cubes shared a plane with those of the thigh
        v[0], v[1] = v[0] - .025, v[1] + .015
    lo, hi = M["ShinFL"].box(.55, 1.0, lambda p: p[:, 1] < -2.25)
    b.put("ShinFL", X.cuff((lo[0], lo[1], .66), (hi[0], min(hi[1], -2.2), .98), "leather", "gold", .07, .05), studs=False)
    lo, hi = M["ShinFR"].box(1.0, 1.32)
    b.put("ShinFR", X.cuff((lo[0], lo[1], .98), (hi[0], hi[1], 1.34), "leather", "gold", .07, .05), studs=False)
    for tag, y, z, size in (("FL", -1.36, 2.18, .84), ("FR", -.96, 2.15, .84), ("HL", 1.28, 2.55, 1.05), ("HR", 1.50, 2.50, 1.05)):
        s = 1 if tag[1] == "L" else -1
        x = max(abs(M["Leg" + tag].face((0, y, z + e * size), (s, 0, 0))[0]) for e in (-.25, 0, .25))
        leaf(b, "Leg" + tag, "Leg" + tag + "Glow", (s * (x + .04), y, z), (s, 0, .06), (0, -.25, 1), size)
    lo, hi = M["Body"].box(0, 9, lambda p: abs(p[:, 1] - .42) < .30)
    b.put("Body", lay(X.cuff((lo[0], lo[2], .26), (hi[0], hi[2], .60), "leather", "gold", .08, .05, front=(0, 1, 0))), studs=False)
    for i, (a, q, h, z) in enumerate(((.45, 4.3, 5.0, .66), (2.0, 4.1, 8.6, .56), (3.5, 4.2, 3.4, .52), (4.9, 4.3, 7.0, .62))):      # a ring of light round each stone
        c = A((np.sin(a) * q, 4.1 + np.cos(a) * q, h))
        x, y = X.unit((np.cos(a), -np.sin(a), .25 * (-1) ** i)), A((np.sin(a), np.cos(a), .1))
        b.put("StonesGlow", X.rings([X.ring_of(8, c + X.unit(np.cross(x, y)) * h_, x, y, z * .86 * k) for h_, k in ((-.05, 1), (0, 1.18), (.05, 1))], [LIGHT], loop=True), studs=False)
