"""EmberWyrm in the MIX look: black plates with a gold rim on a bed of fire down its front, two gold rings round its neck with a hot stone"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.08
TILT = {"Head": 13, "Jaw": 40}
A = np.array
FIRE, HOT = (255, 104, 26), (255, 230, 90)
CHAR = ((26, 14, 24), (84, 50, 64), (255, 190, 84))
NECK = F.curve([(0, -.10, 4.75), (0, -.40, 5.65), (0, -.15, 6.60), (0, -.30, 7.55), (0, -.95, 8.20)], 8)
KEPT = {}


def away(b, names):
    """flames are no teeth: they wait outside while the step sets the teeth"""
    for n in names:
        p = b.pet.parts[n]
        KEPT[n] = p.verts, p.faces, p.cols, p.uvs
        p.verts, p.faces, p.cols, p.uvs = [], [], [], []


def back(b):
    for n, (v, f, c, u) in KEPT.items():
        p = b.pet.parts[n]
        p.verts, p.faces, p.cols, p.uvs = v, f, c, u


def crumbs(b, part, most):
    """the small scales of the carved twin drown in the cubes: what is dark and smaller than `most` goes"""
    p = b.pet.parts[part]
    v = A([tuple(q) for q in p.verts])
    ids, gone = [i for i, u in enumerate(p.uvs) if not u], set()
    for g in X.groups_of([p.faces[i] for i in ids]):
        g = [ids[i] for i in g]
        w = v[sorted({j for i in g for j in p.faces[i]})]
        if np.ptp(w, 0).max() < most and max(np.mean([p.cols[i] for i in g], 0)) < 140:
            gone |= set(g)
    for k in ("faces", "cols", "uvs", "sign"):
        setattr(p, k, [q for i, q in enumerate(getattr(p, k)) if i not in gone])


def before(b):
    away(b, ["Coil5Face", "WingLFace", "WingRFace"])
    for part in ("Body", "Neck", "Neck2", "LegL", "LegR"):
        crumbs(b, part, .78)
    X.drop(b, "Body", lambda m, c: m[1] < -.55 and max(c) < 160)                      # the old bars, half sunk
    X.drop(b, "BodyGlow", lambda m, c: True)
    X.drop(b, "Neck", lambda m, c: c[0] > 180 and c[1] > 130)                         # the round rings
    X.drop(b, "NeckGlow2", lambda m, c: True)
    parts = b.pet.parts
    X.drop(b, "HeadGlow", lambda m, c: m[2] < 8.95)          # the cracks in its cheeks break up on the cubes, the nostrils are new: only the stones of its horns stay
    for tag, s in (("LidL", 1), ("LidR", -1)):              # the eyes a little farther apart: the bridge of the snout needs its cubes between them
        p = parts[tag]
        for v in p.verts:
            v[0] += .12 * s
        if getattr(p, "way", None) is not None:
            p.way = p.way[0], A(p.way[1]) + (.12 * s, 0, 0)


def fit(blocks, o, way, wide):
    """the band's middle and half its sides, so that it goes round every cube between its rims"""
    w, x = X.unit(way), A((1.0, 0, 0))
    y = np.cross(w, x)
    d = np.vstack([B.c + B.lo + (np.argwhere(B.solid) + .5) * B.h for B in blocks]) - o
    d, h = d[(abs(d @ w) < wide / 2 + .12) & (np.linalg.norm(d, axis=1) < 2.1)], max(B.h for B in blocks) / 2
    lo, hi = (d @ y).min(), (d @ y).max()
    return o + y * (lo + hi) / 2, abs(d @ x).max() + h + .02, (hi - lo) / 2 + h + .02


def hoop(o, way, hx, hy, wide, body, trim, thick=.10):
    """a square band round a slanting neck: a strap with a raised rim on both sides"""
    (d, m, _), (dt, mt, lt) = X.tones(body), X.tones(trim)
    w, x = X.unit(way), A((1.0, 0, 0))
    y = np.cross(w, x)
    ro = lambda a, g: X.square(A(o, float) + w * a * wide / 2, x, y, hx + g, hy + g, .34 * min(hx, hy))          # noqa: E731
    e = 1 - .22 / wide * .5
    return X.rings([ro(-1, -.2), ro(-1, thick), ro(-e, thick * 1.7), ro(-e * .72, thick), ro(e * .72, thick), ro(e, thick * 1.7), ro(1, thick), ro(1, -.2)], [dt, lt, mt, m, mt, lt, dt, d], loop=True)


def fill(b, B, colour):
    """nobody looks through the head between snout and eyes"""
    g = B.snout
    c, x = (g["x0"] + g["x1"]) / 2, .28 * (g["x1"] - g["x0"])
    y0, y1 = g["y1"] - .15, np.mean([m[1] for _, m, _ in B.eyes]) + .45
    b.put("Head", X.seat(X.rings([[(c + s * x, y, z) for s, z in ((-1, g["z0"] + .03), (1, g["z0"] + .03), (1, g["top"]), (-1, g["top"]))] for y in (y0, y1)], [colour]), B), studs=False)


def face(b, B):
    """brows of black plate with a gold edge that sweep back to the horns, scales down the bridge, a small horn on the nose, fire in the nostrils"""
    t = np.radians(13)
    head = lambda q: A((0, -1.10, 8.35)) + 1.42 * np.stack([q[:, 0], q[:, 1] * np.cos(t) - q[:, 2] * np.sin(t), q[:, 1] * np.sin(t) + q[:, 2] * np.cos(t)], 1)       # noqa: E731
    pts = A([(.05, -.66, .50), (.10, -1.04, .42), (.66, -.60, .60), (.94, .06, .92), (.76, -.38, .40), (.10, -.94, .28), (.40, -.04, .72)])
    for k, off, col in ((1.06, (0, 0, .05), CHAR[2]), (.88, (.01, -.05, .11), CHAR[1])):
        for q in F.both(F.hull(head(pts.mean(0) + (pts - pts.mean(0)) * k + A(off)))):
            b.put("Head", X.refine(F.bare([q]).paint(lambda c, n, col=col: F.mix(A(col, float) * .7, X.lighter(col, .04), np.clip(.3 + .7 * n[:, 2], 0, 1)))), studs=False)
    g = B.snout
    c, long = (g["x0"] + g["x1"]) / 2, g["y1"] - g["y0"]
    top = lambda y: B.into(B.face(B.back((c, y, g["z0"])), B.R[:, 2]))[2]                                      # noqa: E731
    for i, u in enumerate((.92, .66, .42)):
        y = g["y0"] + long * u
        b.put("Head", X.seat(X.scale((c, y + .16, top(y - .1) + .03), (0, -.22, 1), (0, -1, 0), .46, .24 - .03 * i, CHAR, .07), B), studs=False)
    y = g["y0"] + .20
    b.put("Head", X.seat(X.claw([(c, y, top(y) - .06), (c, y + .02, top(y) + .20), (c, y + .20, top(y) + .46)], .13, (116, 50, 44), (1, 0, 0)), B), studs=False)
    w, h = g["x1"] - g["x0"], g["z1"] - g["z0"]
    for e in (-1, 1):
        o, r = A((c + e * .25 * w, g["y0"], g["z1"] - .36 * h)), min(.15 * w, .19 * h) * .62
        b.put("HeadGlow", X.seat(X.rings([X.ring_of(6, o + (0, d, 0), A((1.0, 0, 0)), A((0, 0, 1.0)), r, r * 1.3) for d in (.03, -.035)], [FIRE]), B), studs=False)


def dress(b, M):
    back(b)
    fill(b, M["Head"], (60, 30, 44))
    face(b, M["Head"])
    for i in range(2, 6):                                   # what lies on the ground shares the height of its cubes with its neighbour: they would flicker
        for v in b.pet.parts["Coil%d" % i].verts:
            v[2] += (.0133, .040)[i % 2]                    # half steps of what the cubes were moved by already
    B = M["Body"]                                           # the molten front
    rows = ((2.02, .44), (2.50, .52), (2.98, .54), (3.46, .60), (3.94, .66), (4.42, .60))
    for i, (z, w) in enumerate(rows):
        y = min(B.face((x, 0, z + d), (0, -1, 0))[1] for x in (-.3, 0, .3) for d in (0, .2, .4))
        bed = lambda o, k: X.square(A((0, y + o, z + .22)), A((1.0, 0, 0)), A((0, 0, 1.0)), w * 1.22 * k, .27 * k, .08)                 # noqa: E731, B023
        b.put("BodyGlow", X.rings([bed(.20, 1), bed(-.05, 1), bed(-.08, .94)], [FIRE]), studs=False)
        b.put("Body", X.plate((0, y - .10, z + .42), (0, -1, .10), (0, 0, -1), w, .40, CHAR, .08, .16, ridge=True, rivets=False), studs=False)
    for i, (k, wide) in enumerate(((1.12, .34), (2.0, .30))):                           # the gold of its hoard round the neck
        u, j = k - int(k), int(k)
        o, t = NECK[j] * (1 - u) + NECK[j + 1] * u, NECK[j + 1] - NECK[j]
        o, hx, hy = fit((M["Neck"],), o, t, wide)
        b.put("Neck", hoop(o, t, hx, hy, wide, "gold", "gold", .09), studs=False)
        y = np.cross(X.unit(t), (1.0, 0, 0))
        y = y if y[1] < 0 else -y
        if i:
            continue
        set_, stone = X.jewel(o + y * (hy + .14), y, .22, HOT, "gold", 8, up=t)
        b.put("Neck", set_, studs=False)
        b.put("NeckGlow2", stone, studs=False)
