"""CosmicLion in the MIX look: a mane of long heavy locks that flow from brow and cheeks over the neck and down to a beard, a gold crown with the star in it, gold bracers, a night cape with a fringe of gold"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .9, 1.3
SIZE = {"Head": .5, "Jaw": .5}                            # a calm face: larger cubes
TILT = {"Head": 0, "Jaw": 27}
LEAN = 1
A = np.array
P, K = A((0, -2.86, 3.32)), 1.22
# colours of the hair from the root to the tip: round the face, over neck and flank, below and behind
PALE = [(0, (112, 52, 204)), (.35, (164, 76, 238)), (.70, (222, 112, 244)), (1, (255, 196, 252))]
MID = [(0, (72, 38, 164)), (.40, (116, 56, 218)), (.75, (168, 78, 236)), (1, (226, 126, 244))]
DEEP = [(0, (40, 26, 110)), (.45, (72, 40, 166)), (.80, (104, 52, 204)), (1, (158, 82, 232))]
GOLD, LIGHT = ((150, 88, 22), (236, 166, 40), (255, 222, 120)), (120, 236, 255)
CAPE = ((150, 88, 22), (58, 42, 150), (255, 206, 90))
SHINS = ("ShinFL", "ShinFR", "ShinHL", "ShinHR")
# the flow of the mane on its left side: colours, half the width of a lock, how far it faces forward, the line that a bunch follows from its root to its tip,
# and the locks of the bunch: (how far beside the line, how much of its length, its width)
FLOW = (
    # behind: from the nape over the shoulders
    (DEEP, .29, 0, ((0, -1.80, 4.36), (.02, -1.05, 4.26), (.04, -.35, 3.92), (0, .20, 3.72)), ((0, 1, 1),)),
    (DEEP, .31, 0, ((.18, -2.20, 4.52), (.26, -1.50, 4.56), (.36, -.75, 4.20), (.40, -.05, 3.74), (.46, .34, 3.70)), ((0, 1, 1), (.36, .74, .72))),
    (DEEP, .32, 0, ((.66, -2.10, 4.40), (.98, -1.40, 4.24), (1.16, -.70, 3.74), (1.22, -.05, 3.22), (1.34, .28, 3.12)), ((0, 1, 1), (.38, .80, .70))),
    (DEEP, .32, 0, ((1.02, -1.90, 3.80), (1.44, -1.30, 3.52), (1.58, -.70, 2.92), (1.54, -.25, 2.36), (1.66, .06, 2.16)), ((0, 1, 1), (.38, .72, .74))),
    (DEEP, .30, 0, ((1.05, -1.90, 3.10), (1.44, -1.50, 2.62), (1.48, -1.10, 2.02), (1.38, -.85, 1.52)), ((0, 1, 1),)),
    # below: down the chest, the longest and darkest
    (DEEP, .32, .3, ((1.00, -2.50, 2.90), (1.34, -2.36, 2.22), (1.30, -2.10, 1.56), (1.14, -1.92, 1.04)), ((0, 1, 1), (.36, .76, .72))),
    (DEEP, .30, .9, ((.78, -2.80, 2.56), (.94, -2.84, 1.92), (.84, -2.68, 1.34), (.68, -2.52, .92)), ((0, 1, 1), (-.32, .82, .66))),
    (DEEP, .27, 1, ((.44, -2.96, 2.56), (.56, -3.10, 2.02), (.50, -3.00, 1.46), (.34, -2.84, 1.06)), ((0, 1, 1), (.28, .70, .62))),
    # over the neck: from both sides of the parting back
    (MID, .29, 0, ((.17, -3.24, 4.34), (.27, -2.80, 4.74), (.36, -2.05, 4.85), (.46, -1.20, 4.64), (.56, -.52, 4.70)), ((0, 1, 1), (.30, .70, .62))),
    (MID, .30, 0, ((.52, -3.20, 4.32), (.76, -2.75, 4.58), (.98, -2.00, 4.54), (1.12, -1.25, 4.18), (1.34, -.62, 4.16)), ((0, 1, 1), (.34, .80, .66), (-.28, .58, .52))),
    # the flank
    (MID, .31, .1, ((1.00, -3.05, 3.40), (1.40, -2.75, 3.16), (1.58, -2.20, 2.64), (1.60, -1.65, 2.02), (1.88, -1.28, 1.70)), ((0, 1, 1), (.36, .74, .72), (-.32, .84, .60))),
    (MID, .31, .1, ((.98, -3.10, 3.84), (1.40, -2.86, 3.76), (1.62, -2.20, 3.38), (1.70, -1.50, 2.86), (1.92, -.96, 2.70)), ((0, 1, 1), (.36, .70, .68), (-.34, .82, .62))),
    (PALE, .28, .1, ((.82, -3.12, 4.16), (1.20, -2.96, 4.20), (1.48, -2.30, 4.02), (1.64, -1.55, 3.68), (1.90, -.98, 3.74)), ((0, 1, 1), (-.32, .76, .66))),
    # tongues that break the outline, short ones blown out of it
    (PALE, .22, .2, ((.34, -3.05, 4.48), (.42, -2.72, 4.80), (.58, -2.20, 4.92), (.76, -1.55, 4.90)), ((0, 1, 1),)),
    (MID, .24, .2, ((.96, -3.00, 4.22), (1.28, -2.74, 4.44), (1.58, -2.28, 4.50), (1.86, -1.70, 4.56)), ((0, 1, 1), (.26, .72, .6))),
    (PALE, .22, .2, ((1.16, -3.02, 3.74), (1.50, -2.80, 3.66), (1.74, -2.38, 3.60), (1.92, -1.86, 3.72)), ((0, 1, 1),)),
    (MID, .23, .2, ((1.14, -2.96, 3.00), (1.48, -2.76, 2.66), (1.74, -2.40, 2.36), (1.92, -1.96, 2.26)), ((0, 1, 1),)),
    (DEEP, .22, .2, ((1.02, -2.86, 2.14), (1.32, -2.68, 1.68), (1.56, -2.40, 1.36), (1.78, -2.10, 1.24)), ((0, 1, 1),)),
    # strands that hang over the shoulder
    (PALE, .19, .1, ((1.28, -2.30, 3.90), (1.70, -1.90, 3.44), (1.82, -1.55, 2.54), (1.74, -1.40, 1.74), (1.90, -1.30, 1.36)), ((0, 1, 1), (.30, .66, .8))),
    (MID, .18, 0, ((1.22, -1.60, 4.06), (1.68, -1.10, 3.52), (1.76, -.80, 2.74), (1.68, -.68, 2.06)), ((0, 1, 1),)),
    # round the face: short and light, it falls beside brow and cheek
    (MID, .28, 1.1, ((.92, -3.10, 3.00), (1.14, -3.16, 2.52), (1.12, -3.08, 1.94), (.98, -2.96, 1.40), (1.04, -2.90, 1.14)), ((0, 1, 1), (.32, .72, .66))),
    (PALE, .26, 1.2, ((.96, -3.22, 3.60), (1.24, -3.34, 3.20), (1.28, -3.26, 2.64), (1.22, -3.14, 2.08), (1.42, -3.08, 1.74)), ((0, 1, 1), (.30, .66, .66))),
    (PALE, .25, 1.2, ((.70, -3.24, 4.26), (1.06, -3.42, 4.08), (1.32, -3.40, 3.56), (1.38, -3.28, 2.96), (1.66, -3.20, 2.56)), ((0, 1, 1), (.28, .70, .66), (-.25, .56, .56))),
    # out from under the crown over the ends of the brow
    (PALE, .17, 1.5, ((.36, -3.42, 4.30), (.82, -3.76, 4.18), (1.12, -3.66, 3.90), (1.20, -3.54, 3.46)), ((0, 1, 1),)),
    # the beard
    (DEEP, .26, 1.2, ((.34, -3.00, 2.48), (.44, -3.18, 1.96), (.38, -3.12, 1.42), (.22, -2.98, .98)), ((0, 1, 1),)),
    (MID, .29, 1.2, ((0, -3.04, 2.44), (0, -3.30, 1.92), (.01, -3.26, 1.36), (0, -3.12, .80)), ((0, 1, 1),)),
)
STRAP = ((30, 22, 78), (84, 62, 190), (140, 116, 236))


def before(b):
    X.drop(b, "Mane", lambda m, c: True)
    for tag in "LR":
        X.drop(b, "Ear" + tag, lambda m, c: True)
        p = b.pet.parts["Ear" + tag]
        p.verts, p.faces, p.cols, p.uvs, p.sign, p.seen = [], [], [], [], [], {}
    for name in ("Body", "Head", "LegFL", "LegFR", "LegHL", "LegHR", *SHINS):   # painted signs become the colour of the cubes, the gold ones come back as pieces of gold
        p = b.pet.parts[name]
        for i, c in enumerate(p.cols):
            if p.uvs[i] and c[0] > 200 and c[2] < 80:
                p.cols[i] = A((58, 42, 150.0)) if name == "Body" else A((246, 240, 236.0))
            if p.uvs[i] and min(p.cols[i]) > 205:                        # the lightest faces stay below white: the light of the game blinds them
                p.cols[i] = A(p.cols[i], float) * .93
        p.sign = [False] * len(p.sign)
    p = b.pet.parts["Head"]
    for i, f in enumerate(p.faces):                         # no dark patch on the bridge: nose and eyes are the only dark things in this face
        if p.uvs[i] and max(p.cols[i]) < 110 and np.mean([p.verts[j][1] for j in f]) < P[1] - .95 * K:
            p.cols[i] = A((216, 210, 224.0))
    for i in {j for f, u in zip(p.faces, p.uvs) if u for j in f}:           # a lower bridge: both eyes look past it
        v = p.verts[i]
        if v[2] > 4.02:                                     # the corners of the brow do not stand out beside the crown
            v[0] *= .80
        if v[1] < P[1] - .56 * K and v[2] > 3.40:
            v[2] = 3.40 + (v[2] - 3.40) * .55
    nose = F.hull([A((s * x, y, z)) * K + P for s in (1, -1) for x, y, z in ((.18, -1.28, .22), (.24, -1.50, .15), (.22, -1.56, .06), (.07, -1.58, -.07), (.10, -1.30, -.04), (.13, -1.60, .14))])
    b.solid("Head", [nose], (70, 44, 112))
    X.drop(b, "Tail", lambda m, c: True)                    # the tail is laid anew


def lock(path, out, wide, thick, colours):
    """one heavy lock along a bent line: three or four blocks, each a little narrower than the one before, the last with one blunt smooth tip"""
    path, out = A(path, float), A(out, float)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    s = far / far[-1]
    at = lambda t, q: A([np.interp(t, s, q[:, i]) for i in range(3)])                                          # noqa: E731
    cuts, size = ((0, .30, .56, .79, 1), (.84, 1.0, .84, .64)) if far[-1] > 1.5 else ((0, .40, .73, 1), (.90, 1.0, .72))
    q, c = [], []
    for i, (a, z, w) in enumerate(zip(cuts, cuts[1:], size)):
        p0, p1 = at(max(a - .05, 0), path), at(z, path)
        d = X.unit(p1 - p0)
        n = at((a + z) / 2, out)
        n = X.unit(n - d * (n @ d))
        side = np.cross(d, n)
        h = thick * (1.12 - .13 * i)
        steps = ((0, .92, 1), (1, 1.06, 1)) if z < 1 else ((0, .96, 1), (.58, .86, .92), (1, .34, .42))
        rows = [[p0 + (p1 - p0) * t + side * x * w * wide * k + n * y * h * e for x, y in ((1, -.5), (.72, .85), (-.72, .85), (-1, -.5))] for t, k, e in steps]
        col = F.ramp(colours, (a + z) / 2)
        first = len(q)
        for j, (r0, r1) in enumerate(zip(rows, rows[1:])):
            for k, shade in enumerate((-.10, .10, -.04, -.28)):
                q.append(A([r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]]))
                c.append(X.lighter(col, shade + .12 * (z == 1 and j)))
        q += [A(rows[0][::-1]), A(rows[-1])]
        c += [X.lighter(col, -.2), X.lighter(col, .16)]
        if sum(np.dot(p[0], np.cross(p[x], p[x + 1])) for p in q[first:] for x in range(1, len(p) - 1)) < 0:
            q[first:] = [p[::-1] for p in q[first:]]
    return F.Skin([p.view(X.Kept) for p in q], [np.clip(x, 0, 255) for x in c])


def bunch(b, part, colours, wide, front, pts, locks, s, dice, axis):
    """the locks of one bunch: a leading one on the line, thinner and shorter ones beside it that part from it towards their tips. axis(p) = the middle of the hair at a place"""
    line = F.curve(A(pts) * (s, 1, 1), 12)
    for k, (beside, long, size) in enumerate(locks):
        m = max(5, int(round(12 * min(1, long * dice.uniform(.94, 1.06)))) + 1)
        p = line[:m]
        way = np.gradient(p, axis=0)
        out = A([X.unit(X.unit(v - axis(v)) + A((0, -front, 0))) for v in p])
        side = A([X.unit(np.cross(w, o)) for w, o in zip(way, out)]) * s
        t = np.linspace(0, 1, m)[:, None]
        p = p + side * beside * (.70 + .62 * t) - out * .07 * (k > 0) + dice.uniform(-.035, .035, 3) * t
        b.put(part, lock(p, out, wide * size * dice.uniform(.93, 1.07), .19 * (.8 + .2 * size), colours), studs=False)


def mane(b):
    x, z = A((1.0, 0, 0)), A((0, 0, 1.0))
    core = [X.square(A((0, y, h)), x, z, w, t, .45 * w) for y, h, w, t in
            ((-3.05, 3.34, .74, .82), (-2.70, 3.36, 1.00, 1.08), (-2.0, 3.28, 1.14, 1.24), (-1.4, 3.12, 1.14, 1.20), (-.8, 3.0, 1.02, 1.0), (-.2, 2.92, .82, .78), (.2, 2.90, .56, .56))]
    chest = [X.square(A((0, y, h)), x, A((0, 1.0, 0)), w, t, .4 * t) for h, y, w, t in ((2.80, -2.55, .90, .42), (2.0, -2.56, .84, .40), (1.45, -2.44, .58, .28), (1.12, -2.40, .30, .16))]
    b.put("Mane", X.rings(core, [(46, 28, 120)]), X.rings(chest, [(40, 26, 108)]), studs=False)
    axis = lambda p: A((0, p[1], np.interp(p[1], (-2.0, .3), (3.3, 2.9)) if p[2] > 2.2 else 2.2))               # noqa: E731
    for s in (1, -1):
        dice = np.random.default_rng(5 + s)
        for colours, wide, front, pts, locks in FLOW:
            if pts[0][0] == 0 and s < 0:                    # a lock of the middle
                continue
            bunch(b, "Mane", colours, wide, front, pts, locks, s, dice, axis)


def dress(b, M):
    mane(b)
    for v in b.pet.parts["LegHL"].verts:                    # not in one plane with the body
        v[0] += .008
    for v in b.pet.parts["Jaw"].verts:                      # its sides do not lie in one plane with those of the head
        v[0] *= .985
    B = M["Head"]
    leaf = lambda at, out, long, wide: X.scale(at, out, (0, 0, 1), long, wide, "gold", .07)                      # noqa: E731
    row = []
    for x, z, long, wide in ((-.62, 4.20, .42, .15), (-.33, 4.16, .52, .16), (0, 4.12, .64, .20), (.33, 4.16, .52, .16), (.62, 4.20, .42, .15)):
        y = min(B.face((x + e, 0, z - .02), (0, -1, 0))[1] for e in (-.12, .12))
        row.append(A((x, max(y, -3.95) - .06, z)))
        b.put("Head", leaf(row[-1], (x * .5, -1, .10), long, wide), studs=False)
    for p, q in zip(row, row[1:]):
        b.put("Head", X.beam(p + (0, -.03, .02), q + (0, -.03, .02), (0, -1, 0), (0, 0, 1), .09, .13, GOLD[1]), studs=False)
    old = np.mean(X.points(b, "HeadGlow", lambda m, c: m[2] > 3.95 and abs(m[0]) < .1), 0)
    X.shift(b, "HeadGlow", lambda m, c: m[2] > 3.95 and abs(m[0]) < .1, row[2] + (0, -.15, .30) - old)
    for s, tag in ((1, "L"), (-1, "R")):                    # small ears that look out of the hair
        o = A((.80 * s, -3.16, 4.50))
        n = X.unit((.42 * s, -1, .10))
        r = X.unit(np.cross((.30 * s, 0, 1), n))
        u = np.cross(n, r)
        ro = lambda k, z, up=0: X.square(o + n * z + u * up, r, u, .19 * k, .25 * k, .09 * k)                    # noqa: E731, B023
        b.put("Ear" + tag, X.rings([ro(.8, -.16), ro(1, -.06), ro(.94, .05), ro(.44, .06, -.04), ro(.38, .01, -.04)], [(150, 138, 200), (196, 188, 222), (222, 216, 234), (168, 146, 206), (178, 152, 212)]), studs=False)
    for tag in SHINS:
        z0, z1 = (.66, 1.0) if tag[-2] == "F" else (.60, .88)
        lo, hi = M[tag].box(z0 + .04, z1 - .06)
        b.put(tag, X.cuff((lo[0], lo[1], z0), (hi[0], hi[1], z1), STRAP, "gold", .08, .05, stitches=False, buckle=False), studs=False)
        if tag[-2] == "F":
            x = (lo[0] + hi[0]) / 2
            set_, stone = X.jewel((x, lo[1] - .13, .83), (0, -1, 0), .15, LIGHT, "gold", 8)
            b.put(tag, set_, stone, studs=False)
    for tag, y in (("LegHL", 1.45), ("LegHR", 1.38)):       # the star on its haunch
        s = 1 if tag[-1] == "L" else -1
        x = max(abs(M[n].face((0, y + d, 2.36 + e), (s, 0, 0))[0]) for n in (tag, "Body") for d, e in ((0, 0), (.25, 0), (-.25, 0), (0, .35), (0, -.35)))
        star = lambda r, z: A([(s * (x + z), y + np.sin(a) * q, 2.36 + np.cos(a) * q) for a, q in ((np.pi * k / 4, r * (.32 if k % 2 else 1)) for k in range(8))])       # noqa: E731, B023
        b.put(tag, X.rings([star(.54, -.06), star(.54, .05), star(.44, .09), star(.40, .05), star(.12, .14)], [GOLD[0], GOLD[2], GOLD[0], GOLD[1]]), studs=False)
    stem = F.curve([(0, 1.9, 3.08), (.12, 2.75, 3.10), (.52, 3.35, 3.0), (.88, 3.70, 3.30), (.93, 3.73, 3.62)], 8)
    way = np.gradient(stem, axis=0)
    rows = []
    for q, d, r in zip(stem, way, np.linspace(.15, .10, 9)):
        x = X.unit(np.cross(d, (0, 0, 1)) if abs(X.unit(d)[2]) < .8 else (1.0, 0, 0))
        rows.append(X.square(q, x, np.cross(x, X.unit(d)), r, r, .04))
    b.put("Tail", X.rings(rows, [(214, 208, 222)] * 5 + [(120, 96, 190)] * 3), studs=False)
    root, dice = A((.93, 3.73, 3.44)), np.random.default_rng(3)                     # its tuft, a flame of locks that close over each other
    axis = lambda p: A((root[0], root[1], p[2] - .1))                                                          # noqa: E731
    for n, turn, out_, high, colours, wide in ((3, 40, .16, 1.34, MID, .22), (5, 0, .36, 1.04, DEEP, .24), (3, 30, .40, .66, PALE, .17)):
        for i in range(n):
            a = np.radians(360 / n * i + turn)
            e, h = A((np.cos(a), np.sin(a), 0)), high * (1, .84, 1.08, .92, 1.0)[i]
            bunch(b, "Tail", colours, wide, 0, [root + e * .06, root + e * out_ + A((0, 0, h * .34)), root + e * out_ * .92 + A((0, 0, h * .70)), root + e * out_ * .40 + A((0, 0, h))], ((0, 1, 1),), 1, dice, axis)
    B = M["Body"]                                           # the hem of the cape
    for s in (1, -1):
        xs = [abs(B.face((0, y, 3.16), (s, 0, 0))[0]) for y in np.linspace(.2, 1.75, 6)]
        x = max(xs)
        b.put("Body", X.beam((s * x, .10, 3.20), (s * x, 1.90, 3.20), (s, 0, 0), (0, 0, 1), .08, .13, GOLD[1]), studs=False)
        for i, y in enumerate(np.linspace(.62, 1.62, 3)):
            b.put("Body", X.scale((s * (x + .02), y, 3.16), (s, 0, .08), (0, 0, -1), (.58, .44)[i % 2], .22, CAPE, .06), studs=False)
