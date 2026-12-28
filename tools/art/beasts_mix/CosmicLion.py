"""CosmicLion in the MIX look: a mane of wide stepped locks that flow back from the face, a gold crown with the star in it, gold bracers, a night cape with a fringe of gold"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .9, 1.25
TILT = {"Head": 0, "Jaw": 27}
A = np.array
P, K = A((0, -2.86, 3.32)), 1.22
LOCKS = [[(0, (84, 40, 176)), (.30, (150, 66, 232)), (.65, (222, 92, 236)), (1, (255, 190, 250))],
         [(0, (54, 32, 140)), (.40, (104, 50, 204)), (.78, (150, 66, 230)), (1, (232, 120, 242))],
         [(0, (40, 28, 112)), (.40, (82, 44, 180)), (.78, (124, 56, 214)), (1, (196, 92, 236))]]
GOLD, LIGHT = ((150, 88, 22), (236, 166, 40), (255, 222, 120)), (120, 236, 255)
CAPE = ((150, 88, 22), (58, 42, 150), (255, 206, 90))
SHINS = ("ShinFL", "ShinFR", "ShinHL", "ShinHR")
# rows of the mane from the face to the back: place, reach of the roots, how far out, back and down a lock goes, its length and half its width, how many on one side, palette
ROWS = ((-3.02, .94, .95, .34, .34, 1.12, .29, 8, 0, 1),
        (-2.66, 1.02, .74, .80, .40, 1.34, .36, 7, 1, 0),
        (-2.18, 1.14, .52, 1.0, .46, 1.50, .42, 6, 2, 1),
        (-1.62, 1.16, .32, 1.0, .46, 1.50, .44, 6, 1, 0),
        (-1.08, 1.00, .14, 1.0, .50, 1.45, .44, 5, 2, 1))
LOCK = ((0, .80, .6), (.20, 1, 1), (.45, .92, .95), (.70, .76, .8), (.88, .58, .66), (1, .40, .4))          # broad to the end: a lock, no spike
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
    p = b.pet.parts["Head"]                                 # a lower bridge: both eyes look past it
    for i in {j for f, u in zip(p.faces, p.uvs) if u for j in f}:
        v = p.verts[i]
        if v[1] < P[1] - .56 * K and v[2] > 3.40:
            v[2] = 3.40 + (v[2] - 3.40) * .55
    nose = F.hull([A((s * x, y, z)) * K + P for s in (1, -1) for x, y, z in ((.17, -1.28, .19), (.23, -1.45, .13), (.21, -1.50, .05), (.07, -1.52, -.07), (.10, -1.30, -.04), (.12, -1.54, .13))])
    b.solid("Head", [nose], (70, 44, 112))
    X.drop(b, "Tail", lambda m, c: True)                    # the tail is laid anew


def mane(b):
    core = [X.square(A((0, y, z)), A((1.0, 0, 0)), A((0, 0, 1.0)), w, h, .5 * w) for y, z, w, h in
            ((-3.00, 3.34, .86, .92), (-2.62, 3.36, 1.08, 1.16), (-2.0, 3.30, 1.22, 1.30), (-1.4, 3.16, 1.18, 1.24), (-.8, 3.0, 1.04, 1.02), (-.2, 2.92, .84, .80), (.3, 2.90, .60, .60))]
    b.put("Mane", X.rings(core, [LOCKS[2][0][1]]), studs=False)
    for y, reach, a, back, fall, long, wide, n, tone, half in ROWS[::-1]:
        for i in range(n + 1):
            deg = (i + .5 * half) * 180 / n
            if deg > 181 or y < -3 and abs(deg - 42) < 13:  # the ears need their place
                continue
            t = np.radians(deg)
            for s in ((1,) if deg in (0, 180) else (1, -1)):
                e = A((np.sin(t) * s, 0, np.cos(t)))
                under = max(0, -e[2])
                if y > -2 and under > .6:                   # the last row lies on the shoulders only
                    continue
                root = A((0, y, 3.34 - .10 * (y + 3.0))) + e * (reach * 1.02, 0, reach * (1.0 + .06 * under))
                up = a * (.62 + .38 * abs(e[0])) if e[2] > 0 else a
                rest = (.55 if y > -1.2 else .22 if y > -1.8 else 0) * max(0, e[2])          # the last rows come to rest on the back
                way = X.unit(e * up + A((0, back * (1 - .45 * under), 0)) - A((0, 0, fall * (abs(e[0]) + .3 * under) + rest)))
                out = X.unit(e - way * (e @ way)) if y > -3 else X.unit(A((0, -1.0, 0)) + e * .35)
                size = (1.0, .84, 1.12)[(i * 2 + tone) % 3]  # large, small, middle: no two neighbours alike
                q = long * (size + .18 * under)
                path = np.linspace(root - way * .18, root + way * q, 6)
                b.put("Mane", X.tuft(path, np.tile(out, (6, 1)), wide * (.5 + .5 * size + .08 * abs(e[0])), .19, LOCK, LOCKS[(tone + i) % 2 if y < -2.5 else tone if i % 2 else 1]), studs=False)


def dress(b, M):
    mane(b)
    for v in b.pet.parts["Jaw"].verts:                      # its sides do not lie in one plane with those of the head
        v[0] *= .985
    B = M["Head"]
    leaf = lambda at, out, long, wide: X.scale(at, out, (0, 0, 1), long, wide, "gold", .07)                      # noqa: E731
    row = []
    for x, z, long, wide in ((-.62, 4.20, .42, .15), (-.33, 4.16, .55, .17), (0, 4.10, .78, .21), (.33, 4.16, .55, .17), (.62, 4.20, .42, .15)):
        y = min(B.face((x + e, 0, z - .02), (0, -1, 0))[1] for e in (-.12, .12))
        row.append(A((x, max(y, -3.95) - .06, z)))
        b.put("Head", leaf(row[-1], (x * .5, -1, .10), long, wide), studs=False)
    for p, q in zip(row, row[1:]):
        b.put("Head", X.beam(p + (0, -.03, .02), q + (0, -.03, .02), (0, -1, 0), (0, 0, 1), .09, .13, GOLD[1]), studs=False)
    old = np.mean(X.points(b, "HeadGlow", lambda m, c: m[2] > 3.95 and abs(m[0]) < .1), 0)
    X.shift(b, "HeadGlow", lambda m, c: m[2] > 3.95 and abs(m[0]) < .1, row[2] + (0, -.24, .34) - old)
    for s, tag in ((1, "L"), (-1, "R")):                    # round ears of a lion before the mane
        o = A((.98 * s, -3.24, 4.34))
        n = X.unit((.30 * s, -1, .12))
        r = X.unit(np.cross((0, 0, 1), n))
        u = np.cross(n, r)
        ro = lambda k, z: X.square(o + n * z, r, u, .27 * k, .31 * k, .11 * k)                                       # noqa: E731, B023
        b.put("Ear" + tag, X.rings([ro(.8, -.16), ro(1, -.08), ro(1, .06), ro(.72, .10), ro(.66, .02)], [(168, 158, 214), (206, 198, 228), (228, 222, 236), (112, 60, 150), (150, 76, 176)]), studs=False)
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
    root, up = A((.93, 3.73, 3.50)), A((0, 0, 1.0))         # its tuft: a skirt of six locks, five that stand in it
    for n, out_, lift, long, wide in ((6, .52, 0, .72, .25), (5, .20, .22, .98, .23)):
        for i in range(n):
            a = np.radians(360 / n * i + 15 * n)
            e = A((np.cos(a), np.sin(a), 0))
            path = np.linspace(root + e * .10 + up * lift, root + e * (.10 + out_ * long) + up * (lift + long), 6)
            b.put("Tail", X.tuft(path, np.tile(X.unit(e - up * out_ * .5), (6, 1)), wide, .17, LOCK, LOCKS[i % 2 if n == 6 else 0]), studs=False)
    B = M["Body"]                                           # the hem of the cape
    for s in (1, -1):
        xs = [abs(B.face((0, y, 3.16), (s, 0, 0))[0]) for y in np.linspace(-.5, 1.75, 8)]
        x = max(xs)
        b.put("Body", X.beam((s * x, -.60, 3.20), (s * x, 1.90, 3.20), (s, 0, 0), (0, 0, 1), .08, .13, GOLD[1]), studs=False)
        for i, y in enumerate(np.linspace(-.30, 1.62, 5)):
            b.put("Body", X.scale((s * (x + .02), y, 3.16), (s, 0, .08), (0, 0, -1), (.58, .44)[i % 2], .22, CAPE, .06), studs=False)
