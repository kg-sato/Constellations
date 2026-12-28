"""FrozenHydra in the MIX look: a body of cubes in the colours of its panes with windows of mint light framed in ice, three heads that all have real eyes,
scales of pale ice down each throat, silver collars with locks and torn chains, necks and tail of glacier blocks"""
import sys

import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": 12, "Jaw": 38, "HeadL": 8, "JawL": 38, "HeadR": 4, "JawR": 22}
SIZE = {"Head": .58, "HeadL": .72, "HeadR": .72, "JawL": .72, "JawR": .72, "ShinFL": .75, "ShinFR": .75, "ShinHL": .75, "ShinHR": .75}
LEAN, COUNT = 3, 29
sys.modules["__main__"].MOST = 11600                        # ten of the Winter Egg stand in one film
A = np.array
NIGHT, DEEP, BLUE, SKY, PALE, WHITE = (24, 30, 74), (30, 58, 142), (48, 108, 210), (118, 190, 246), (198, 234, 255), (240, 250, 255)
ICE, MINT = (BLUE, SKY, PALE), (140, 255, 222)
NECKS = {"Neck": ([(0, -1.35, 3.70), (0, -2.15, 4.65), (0, -1.75, 5.85), (0, -1.65, 7.00), (0, -2.35, 7.75)], .86, .50),
         "NeckL": ([(.95, -1.20, 3.60), (2.00, -1.95, 4.05), (2.45, -1.95, 5.05), (2.55, -2.35, 5.85), (2.75, -3.15, 6.15)], .72, .42),
         "NeckR": ([(-.95, -1.20, 3.60), (-2.10, -2.10, 3.60), (-2.75, -2.85, 4.05), (-2.75, -3.30, 4.75), (-2.70, -4.05, 4.80)], .72, .42)}
HEADS = (("HeadL", "2", (2.80, -3.35, 6.25), 14, 8), ("HeadR", "3", (-2.70, -4.25, 4.85), -12, 4))
_refine = X.refine
X.refine = lambda s, unit_=1.0, most=90: _refine(s, unit_ * 2.4, most)      # noqa: E731   facets of ice need no bevel


def shard(p, way, long, r, n=4, cols=(DEEP, SKY, WHITE)):
    p, d = A(p, float), X.unit(way)
    x = X.unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)))
    y = np.cross(d, x)
    return X.rings([X.ring_of(n, p + d * long * t, x, y, r * k) for t, k in ((0, .55), (.28, 1), (1, .05))], list(cols[1:]))


def before(b):
    from beasts import _ice as I
    parts = b.pet.parts
    body, glow = parts["Body"], parts["BodyGlow"]           # the plates go; the core that shone between them becomes the body, in the colours of the panes
    core = max(X.groups_of(glow.faces), key=len)
    seeds = [(0, y, 4.3 - .12 * abs(y)) for y in (-1.5, -.3, .9, 1.95)] + [(0, y, 1.7) for y in (-1.0, .4, 1.8)] + [(0, 2.9, 2.5), (0, -2.4, 3.0)]
    for y, z in ((-1.55, 3.60), (-.45, 3.75), (.65, 3.60), (1.75, 3.2), (-1.0, 2.70), (.20, 2.70), (1.35, 2.5)):
        seeds += [(1.75, y, z), (-1.75, y, z)]
    seeds = A(seeds, float)
    pane = I.chance(seeds * 1.7)
    old = [i for i, u in enumerate(body.uvs) if not u]
    body.sign = [False] * len(old)
    for k in ("faces", "cols", "uvs"):
        setattr(body, k, [getattr(body, k)[i] for i in old])
    n = len(body.verts)
    body.verts += [Vector(v) for v in glow.verts]
    for i in core:
        p = A([tuple(glow.verts[j]) for j in glow.faces[i]])
        up = X.unit(np.cross(p[1] - p[0], p[2] - p[0]))[2]
        q = pane[int(np.argmin(np.linalg.norm(seeds - p.mean(0), axis=1)))]
        body.faces.append(tuple(j + n for j in glow.faces[i]))
        body.cols.append(tuple(F.ramp([(0, NIGHT), (.25, DEEP), (.50, BLUE), (.74, SKY), (1, PALE)], float(np.clip(.10 + .56 * q + .30 * up, 0, 1)))))
        body.uvs.append(True)
        body.sign.append(False)
    keep = [i for i in range(len(glow.faces)) if i not in set(core)]
    for k in ("faces", "cols", "uvs"):
        setattr(glow, k, [getattr(glow, k)[i] for i in keep])
    body.seen = {}
    for n in (*NECKS, "Tail", "Tail2"):                     # their skins go: dress() builds them of blocks that lie as they run
        p = parts[n]
        if n in NECKS:
            X.drop(b, n, lambda mid, col: True)
        old = [i for i, u in enumerate(p.uvs) if not u]
        p.sign = [False] * len(old)
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in old])
    for n in ("HeadFace", "HeadLFace", "HeadRFace"):        # every second of the small teeth
        g = [q for q in X.groups_of(parts[n].faces)]
        v = A([tuple(q) for q in parts[n].verts])
        size = [np.ptp(v[sorted({j for i in q for j in parts[n].faces[i]})], 0).max() for q in g]
        gone = {i for k, (q, z) in enumerate(zip(g, size)) if z < .6 * max(size) and k % 2 for i in q}
        for k in ("faces", "cols", "uvs"):
            setattr(parts[n], k, [q for i, q in enumerate(getattr(parts[n], k)) if i not in gone])
    for name, k, P, yaw, tilt in HEADS:                     # lids for the side heads, only until their eyes stand (the carved twin has none)
        R = F.turn((0, 0, yaw)) @ F.turn((tilt, 0, 0))
        X.drop(b, name, lambda mid, col: (lambda q: abs(q[0]) < .45 and .35 < q[1] < 1.0 and -.3 < q[2] < .45)((mid - A(P)) @ R / 1.14))      # slates that the frill and the horns hide
        g = parts[name + "Glow"]
        v = A([tuple(q) for q in g.verts])
        for s, side in ((1, "L"), (-1, "R")):
            tris = [v[list(f)] for f in g.faces if ((v[list(f)].mean(0) - P) @ R)[0] * s > 0]
            b.part("Lid" + side + k, name, "lid", "follow")
            b.put("Lid" + side + k, F.Skin(tris, [A(NIGHT, float)] * len(tris)))
            parts["Lid" + side + k].way = -(R @ X.unit((-.50 * s, .84, -.18))), R @ A((.41 * s, -.74, .23)) * 1.14 + A(P)


def spine(b, name, c, r, wide=.94):
    """a neck or a tail of glacier blocks, one behind the other, every second one a little smaller"""
    for k, (a, z) in enumerate(zip(c, c[1:])):
        d = X.unit(z - a)
        u = X.unit(np.cross(d, (1, 0, 0)) if abs(d[0]) < .8 else np.cross(d, (0, 1, 0)))
        v = np.cross(d, u)
        w = r[k] * (1.0 if k % 2 == 0 else .88)
        s = X.rings([X.square(q, u, v, w, w * wide, .30 * w) for q in (a - d * .07, z + d * .07)], [BLUE])
        s.c = [F.ramp([(0, NIGHT), (.30, DEEP), (.60, BLUE), (.86, SKY), (1, PALE)], float(np.clip(.40 + .42 * F.normal(q)[2] + .16 * (k % 2) - .10 * abs(F.normal(q) @ d), 0, 1))) for q in s.q]
        b.put(name, s, studs=False)


def dress(b, M):
    for n, by in (("LegFL", (.013, .010, .012)),):      # a hair aside: some of its faces lay in one plane with those of its neighbour
        for v in b.pet.parts[n].verts:
            v.x, v.y, v.z = v.x + by[0], v.y + by[1], v.z + by[2]
    for _, k, *_ in HEADS:
        for side in "LR":
            del b.pet.parts["Lid" + side + k]
            b.pet.order.remove("Lid" + side + k)
    for (x, y, z), out, r, long, seed in (((.86, 0, 2.70), (0, -1, 0), .30, 1.35, 3), ((-.74, 0, 2.50), (0, -1, 0), .24, 1.2, 4), ((1, -.10, 3.30), (1, 0, 0), .34, 1.3, 5), ((1, .62, 2.86), (1, 0, 0), .24, 1.2, 6), ((-1, .05, 3.24), (-1, 0, 0), .34, 1.4, 7)):
        p = M["Body"].face((x, y, z), out)
        frame, light = X.panel(p, out, r, MINT, (DEEP, BLUE, SKY), (SKY, PALE, WHITE), seed, long=long)
        b.put("Body", frame, studs=False)
        b.put("BodyGlow", light, studs=False)
    for name, (path, r0, r1) in NECKS.items():
        c, r = F.curve(path, 7), np.linspace(r0, r1, 8)
        spine(b, name, c, r)
        for k in range(1, 7):
            d = X.unit(c[k + 1] - c[k - 1])
            f = A((0, -1, -.35)) if name != "Neck" else A((0, -1.0, 0))
            f = X.unit(f - d * (f @ d))
            if k > 1 or name == "Neck":                     # scales of pale ice down the throat, a ridge of splinters behind
                b.put(name, X.scale(c[k] + f * r[k] * 1.04 + d * .30, f + d * .14, -d, .92, r[k] * .74, ICE if k % 2 else (SKY, PALE, WHITE), .09), studs=False)
            if k % 2:
                b.put(name, shard(c[k] - f * r[k] * .80, -f + d * .7, .95 - .05 * k, .17), studs=False)
        k = 3 if name == "Neck" else 4                      # the silver that it tore loose
        d, w = X.unit(c[k + 1] - c[k - 1]), r[k] * 1.03
        f = X.unit(A((0, -1.0, 0)) - d * -d[1])
        u = X.unit(np.cross(d, (1, 0, 0)) if abs(d[0]) < .8 else np.cross(d, (0, 1, 0)))
        sq = lambda t, g: X.square(c[k] + d * t, u, np.cross(d, u), w + g, w * .94 + g, .30 * w)               # noqa: E731, B023
        b.put(name, X.rings([sq(-.22, -.06), sq(-.22, .10), sq(-.14, .15), sq(.14, .15), sq(.22, .10), sq(.22, -.06)], [(150, 168, 210), (232, 242, 255), (176, 194, 230), (232, 242, 255), (120, 136, 182), (120, 136, 182)], loop=True), studs=False)
        if name != "Neck":
            s = 1 if name == "NeckL" else -1
            x = X.unit(np.cross(d, f))
            lock = lambda o, q, z: X.square(c[k] + f * (w + .08 + o), x, d, .20 * q, .26 * q, .06)                    # noqa: E731, B023
            p = c[k] + f * (w + .20) - d * .20
            b.put(name, X.rings([lock(-.05, 1, 0), lock(.12, 1, 0), lock(.17, .8, 0)], [(150, 168, 210), (232, 242, 255)]), X.chain([p, p + (.04 * s, -.10, -.42), p + (.10 * s, -.04, -.90), p + (.04 * s, .0, -1.30)], .52, .36, .075, "silver"), studs=False)
    c = F.curve([(0, 2.05, 2.62), (0, 3.20, 2.05), (.30, 4.30, 1.45), (1.05, 5.30, 1.20), (2.00, 5.85, 1.45), (2.65, 5.85, 2.05)], 14)
    w = np.linspace(.76, .22, 15)
    spine(b, "Tail", c[[0, 2, 4, 6, 8]], w[[0, 2, 4, 6]])
    spine(b, "Tail2", c[[8, 10, 12, 14]], w[[8, 10, 12]])
    for name, k in (("Head", ""), ("HeadL", "2"), ("HeadR", "3")):
        B = M[name]
        X.drop(b, name + "Face", lambda mid, col: col.min() > 105 and B.into(mid)[2] > min(e[1][2] for e in B.eyes) - .30)      # noqa: B023   a tooth that the step pushed up into the eye
        if k:                                               # the side heads are small: their eyes need no star behind the pupil
            for side in "LR":
                p = b.pet.parts["Eye" + side + k]
                gone = {i for g in X.groups_of(p.faces) if len(g) == 52 for i in g}
                for q in ("faces", "cols", "uvs"):
                    setattr(p, q, [x for i, x in enumerate(getattr(p, q)) if i not in gone])
