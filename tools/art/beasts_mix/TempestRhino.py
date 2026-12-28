"""TempestRhino in the MIX look: a body of storm-blue cubes with seams of light between its girdles, silver lames on shoulders and haunches with a cast thorn or a
charged stone, straps with buckles round its pillars of legs, nostrils on the bridge of its snout"""
import math

import numpy as np
from mathutils import Vector

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
A = np.array
LIGHT, STEEL = (80, 234, 255), ((58, 72, 132), (96, 116, 186), (232, 242, 255))


def before(b):
    parts, f = b.pet.parts, b.heads[0]
    body, glow = parts["Body"], parts["BodyGlow"]           # the plates go; the core that shone between them becomes the body, girdle by girdle
    core = max(X.groups_of(glow.faces), key=len)
    seeds = []
    for y, z in ((-2.55, 3.1), (-1.25, 3.2), (.15, 3.05), (1.55, 3.0), (2.6, 2.85)):
        seeds += [(0, y, z + 1.25), (1.45, y + .06, z - .15), (-1.45, y + .06, z - .15), (0, y, z - 1.3)]
    seeds = A(seeds, float)
    old = [i for i, u in enumerate(body.uvs) if not u]
    body.sign = [False] * len(old)
    for k in ("faces", "cols", "uvs"):
        setattr(body, k, [getattr(body, k)[i] for i in old])
    n = len(body.verts)
    body.verts += [Vector(v) for v in glow.verts]
    for i in core:
        p = A([tuple(glow.verts[j]) for j in glow.faces[i]])
        up = X.unit(np.cross(p[1] - p[0], p[2] - p[0]))[2]
        q = .5 + .5 * math.sin(2.1 * int(np.argmin(np.linalg.norm(seeds - p.mean(0), axis=1))))
        c = A((92, 114, 182)) * (1 - q) + A((62, 78, 140)) * q
        body.faces.append(tuple(j + n for j in glow.faces[i]))
        body.cols.append(tuple(c + (A((150, 174, 226)) - c) * max(0, up) * .45 if up > -.3 else c * .62))
        body.uvs.append(True)
        body.sign.append(False)
    keep = [i for i in range(len(glow.faces)) if i not in set(core)]
    for k in ("faces", "cols", "uvs"):
        setattr(glow, k, [getattr(glow, k)[i] for i in keep])
    body.seen, glow.seen = {}, {}
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .62)
        if "GlowLeg" + tag in parts:
            X.drop(b, "GlowLeg" + tag, lambda mid, col: True)
    y = f.at((0, -1.28, 0))[1]
    X.drop(b, "Head", lambda mid, col: mid[1] < y and abs(mid[0]) > .25)
    n = [0]

    def every_second(mid, col):                             # the upper row met the lower one: pegs, not teeth
        n[0] += 1
        return n[0] % 2 == 0
    X.drop(b, "HeadFace", every_second)


def dress(b, M):
    for n, by in (("HeadGlow", (.0, -.012, .012)),):      # a hair aside: some of its faces lay in one plane with those of its neighbour
        for v in b.pet.parts[n].verts:
            v.x, v.y, v.z = v.x + by[0], v.y + by[1], v.z + by[2]
    f, H = b.heads[0], M["Head"]                            # a heavy ring through its nose, nostrils on both sides
    top, y = f.at((0, -1.40, .30))[2], f.at((0, -1.20, 0))[1]
    ring = lambda mid, col: mid[1] < y and mid[2] < top and abs(mid[0]) < .12                                  # noqa: E731
    X.drop(b, "Head", ring)
    X.drop(b, "HeadGlow", ring)
    g = H.snout
    if g:
        c, wide, high = (g["x0"] + g["x1"]) / 2, g["x1"] - g["x0"], g["z1"] - g["z0"]
        for s in (1, -1):
            b.put("Head", X.seat(X.hole((c + .30 * wide * s, g["y0"], g["z0"] + .60 * high), (.15 * s, -1, 0), .085 * wide, (104, 122, 190), 30 * s), H), studs=False)
        o = A((c, g["y0"] - .13, g["z0"] + .30 * high))
        b.put("Head", X.seat(X.link(o, (0, 0, 1), (0, -1, .15), .48, .44, .062, "silver"), H), *[X.seat(X.stud(o + (.18 * s, .10, .17), (0, -1, 0), .10, "silver", 8), H) for s in (1, -1)], studs=False)
        set_, stone = X.jewel(o + (0, -.10, -.26), (0, -1, 0), .11, LIGHT, "silver", 6, long=1.3)
        b.put("Head", X.seat(set_, H), studs=False)
        b.put("HeadGlow", X.seat(stone, H), studs=False)
    B = M["Body"]
    for y, zs in ((-1.86, (3.98, 3.40, 2.85)), (-.56, (3.86, 3.30, 2.70, 2.16)), (.84, (3.76, 3.20, 2.62, 2.10)), (2.04, (3.66, 3.10, 2.60))):      # the seams: strokes of light down both flanks
        for s in (1, -1):
            for i, (a, z) in enumerate(zip(zs, zs[1:])):
                e = .09 * (1 if i % 2 else -1)
                x = max(abs(B.face((0, y + g, h), (s, 0, 0))[0]) for g, h in ((-e, a - .08), (0, (a + z) / 2), (e, z + .08)))
                b.put("BodyGlow", X.beam((x * s, y - e, a), (x * s, y + e, z), (s, 0, 0), (0, 1, 0), .06, .15 - .02 * i, LIGHT), studs=False)
    for tag, y, z in (("FL", -1.56, 3.42), ("FR", -1.46, 3.42), ("HL", 1.50, 3.34), ("HR", 1.60, 3.34)):
        s = 1 if tag[1] == "L" else -1
        L = M["Leg" + tag]
        x = max(abs(L.face((0, y + e, z - d), (s, 0, 0))[0]) for d in (.2, .7, 1.1) for e in (-.3, .3))
        out = X.unit((s, -.06, .12))
        b.put("Leg" + tag, X.lames((s * (x + .05), y, z), out, (0, 0, -1), .66, .72, 3, STEEL, .10), studs=False)
        p = A((s * (x + .16), y, z - .34))
        if tag[0] == "F":                                   # a cast thorn on each shoulder
            b.put("Leg" + tag, X.stud(p, out, .26, "silver", 8, .4), X.claw([p, p + out * .55, p + out * .95 + (0, 0, .28)], .19, (206, 218, 244)), studs=False)
        else:
            set_, stone = X.jewel(p + out * .04, out, .22, LIGHT, "silver", 8)
            b.put("Leg" + tag, set_, studs=False)
            b.put("GlowLeg" + tag, stone, studs=False)
        lo, hi = M["Shin" + tag].box(.96, 1.34)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .96), (hi[0], hi[1], 1.38), "night", "silver", .11, .065), studs=False)
