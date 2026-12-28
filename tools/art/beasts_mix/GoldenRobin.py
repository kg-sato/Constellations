"""GoldenRobin in the MIX look: a breastplate of cast gold feathers over molten light, locked shackles, a helmet brow in two layers"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", .9, 1.0
LIGHT = (255, 112, 36)
A = np.array


def before(b):
    parts = b.pet.parts
    body, glow = parts["Body"], parts["BodyGlow"]           # the field of light in the chest closes the body again: the light comes back between the feathers
    X.drop(b, "Body", lambda mid, col: mid[1] < -.30 and col[1] > 120 and mid[2] < 5.05 and abs(mid[0]) < 1.0)
    n = len(body.verts)
    body.verts += [Vector(v) for v in glow.verts]
    body.faces += [tuple(i + n for i in f) for f in glow.faces]
    body.cols += [(214, 84, 30)] * len(glow.faces)
    body.uvs += [True] * len(glow.faces)
    body.sign += [False] * len(glow.faces)
    glow.verts, glow.faces, glow.cols, glow.uvs, glow.seen = [], [], [], [], {}
    for tag in "LR":
        X.drop(b, "Leg" + tag, lambda mid, col: col[2] > col[0] and mid[2] > .45)
    X.drop(b, "Head", lambda mid, col: mid[2] > b.heads[0].at((0, 0, .34))[2] and col[1] > 140 and b.heads[0].at((0, -.75, 0))[1] < mid[1] < b.heads[0].at((0, .05, 0))[1])


def dress(b, M):
    B = M["Body"]
    rows = ((3.05, 3, .46), (3.50, 4, .46), (3.95, 5, .44), (4.40, 4, .46), (4.85, 3, .46), (5.16, 2, .44))
    for z, count, gap in rows:
        xs = (np.arange(count) - (count - 1) / 2) * gap
        for x in xs:
            way = X.unit((x * .55, -1, 0))
            y = min(B.face((x + dx, 0, z - dz), (0, -1, 0))[1] for dx in (-.1, .1) for dz in (.05, .3, .5))
            y = max(y, -1.65)
            b.put("Body", X.scale((x, y - .05, z + .06), way + A((0, 0, .16)), (0, 0, -1), .70, gap * .53, "gold", .07), studs=False)
            if abs(x) > 1.6 * gap:
                continue
            b.put("BodyGlow", X.rings([[(x + a * gap * .5, y + o, z - .52 + c) for a, c in ((-1, -.05), (1, -.05), (1, .12), (-1, .12))] for o in (.10, -.045)], [LIGHT]), studs=False)
    for s, tag, dy in ((1, "L", -.30), (-1, "R", .14)):
        hip = A((.60 * s, .30, 2.75))
        heel, foot = hip + (.36 * s, .16 + dy, -1.62), hip + (.42 * s, -.24 + dy, -2.75)
        o = heel * .56 + foot * .44
        b.put("Leg" + tag, X.shackle(o, heel - foot, .32, .34, "iron"), studs=False)
        if s > 0:
            b.put("Leg" + tag, X.chain([o + (.34, .10, 0), o + (.60, .34, -.28), o + (.72, .76, -.50), o + (.60, 1.16, -.55)], .26, .17, .036, "iron", (0, 0, 1)), studs=False)
    f = b.heads[0]
    pts = A([(.05, -.62, .42), (.10, -.98, .32), (.52, -.56, .52), (.96, .42, .96), (.62, -.28, .36), (.10, -.86, .22), (.24, -.08, .60), (.50, .30, .74)])
    mid = pts.mean(0)
    for k, off, col in ((1.0, (0, 0, 0), "bronze"), (.80, (.02, -.055, .05), "gold")):
        d, m, l = X.tones(col)
        shape = F.hull(mid + (pts - mid) * k + A(off))
        for q in f.h(*F.both(shape)):
            b.put("Head", X.refine(F.bare([q]).paint(lambda c, n: F.mix(F.mix(m, l, np.clip(n[:, 2], 0, 1)), d, np.clip(-n[:, 2] + .1, 0, 1))), .8), studs=False)
    set_, stone = X.jewel(f.at((0, -.72, .44)), (0, -.62, .8), .115, LIGHT, "gold", 6, long=1.3)
    b.put("Head", set_, studs=False)
    b.put("HeadGlow", stone, studs=False)
    for s in (1, -1):
        for p in ((.30, -.62, .555), (.55, -.14, .745), (.76, .20, .905)):
            b.put("Head", X.stud(f.at((p[0] * s, p[1], p[2])), (.25 * s, -.6, .8), .045, "gold"), studs=False)
