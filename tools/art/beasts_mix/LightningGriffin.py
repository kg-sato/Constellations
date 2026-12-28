"""LightningGriffin in the MIX look: a royal shield with a gold rim on the breast, held by round links, a chamfron of plates over the beak with a charged stone,
bracelets with stones over its talons, bands on the lion's legs"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
LEAN = 2
A = np.array
ROYAL, SKY, LIGHT = ((18, 30, 96), (44, 78, 190), (255, 214, 92)), (120, 214, 255), (110, 224, 255)


_tuft = X.tuft


def blade(path, out, wide, high, cuts, cols, tone):
    """one broad flat feather: cuts = (share of its length, share of its width), a colour for each piece between two of them"""
    path, out = A(path, float), A(out, float)
    s, way, rows = np.linspace(0, 1, len(path)), np.gradient(path, axis=0), []
    at = lambda t, m: A([np.interp(t, s, m[:, i]) for i in range(3)])                                          # noqa: E731
    for t, k in cuts:
        p, d = at(t, path), X.unit(at(t, way))
        up = X.unit(at(t, out) - d * (at(t, out) @ d))
        side = np.cross(d, up)
        rows.append([p + side * x * wide * k + up * y * high for x, y in ((1, -.4), (.86, .85), (-.86, .85), (-1, -.4))])
    q = X.rings(rows, cols)
    q.c = [np.clip(X.lighter(c, .12 if i % 4 in (0, 2) else 0) * tone, 0, 255) for i, c in enumerate(q.c)]
    return q


def tuft(path, out, wide, high, shape, colours, tone=1.0, *a, **k):
    """the long feathers of its wings: broad, deep blue, a bright band, white ends"""
    if shape == "feather" and tuple(colours[-1][1]) == (252, 252, 255):
        return blade(path, out, wide * 1.14, high, ((0, .60), (.36, 1.0), (.62, 1.08), (.76, 1.06), (1, .52)), ((30, 60, 164), (58, 128, 244), (132, 194, 255), (238, 245, 255)), tone)
    return _tuft(path, out, wide, high, shape, colours, tone, *a, **k)


X.tuft = tuft


def stone(b, part, at, out, r, n=8, long=1.0, up=(0, 0, 1)):
    set_, light = X.jewel(at, out, r, LIGHT, "gold", n, up, long)
    b.put(part, set_, studs=False)
    b.put(part + "Glow" if part + "Glow" in b.pet.parts else part, light, studs=False)


def before(b):
    f = b.heads[0]
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .85 and mid[1] < -2.4 and mid[2] < 4.0 and col.min() < 165)
    X.drop(b, "BodyGlow", lambda mid, col: True)
    y0, y1 = f.at((0, -.88, 0))[1], f.at((0, -.22, 0))[1]
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) < .12 and y0 < mid[1] < y1 and mid[2] > f.at((0, 0, .36))[2])
    X.drop(b, "HeadGlow", lambda mid, col: abs(mid[0]) < .12)


def dress(b, M):
    f = b.heads[0]
    o = A((0, -2.60, 3.98))                                 # the shield: field, second shield, stone
    out, dn = X.unit((0, -1, -.14)), A((0, .14, -1.0))
    b.put("Body", X.plate(o, out, dn, .68, 1.34, ROYAL, .10, .30, ridge=False), X.scale(o + dn * .22 + out * .09, out, dn, .98, .40, "gold", .08), studs=False)
    stone(b, "Body", o + dn * .62 + out * .18, out, .21, 8, 1.15)
    for s in (1, -1):
        way = [(.60 * s, -2.62, 3.86), (.86 * s, -2.46, 3.70), (1.06 * s, -2.10, 3.74), (1.20 * s, -1.66, 3.94)]
        b.put("Body", X.chain(way, .36, .25, .052, "gold"), X.stud(way[0], out, .10, "gold", 8), X.stud(way[-1], (s, -.5, .2), .15, "gold", 8), studs=False)
    # the chamfron: a plate from the crown to the root of the beak, two that sweep back over the brows
    for s in (1, -1):
        for q, long, wide in (((.16, -.60, .60), 1.10, .20), ((.13, -.72, .50), .84, .17)):
            b.put("Head", X.scale(f.at((q[0] * s, q[1], q[2])), (.25 * s, -.45, 1), (.62 * s, .80, .42), long, wide, "gold", .07), studs=False)
    b.put("Head", X.plate(f.at((0, -.30, .70)), (0, -.62, .78), (0, -.80, -.55), .24, .92, ROYAL, .08, .34, ridge=False), studs=False)
    stone(b, "Head", f.at((0, -.62, .60)), (0, -.62, .78), .14, 6, 1.5)
    for tag in ("ShinFL", "ShinFR"):
        lo, hi = M[tag].box(.78, 1.10)
        b.put(tag, X.cuff((lo[0], lo[1], .78), (hi[0], hi[1], 1.14), ROYAL[:2] + ((90, 130, 230),), "gold", .10, .055, buckle=False), studs=False)
        stone(b, tag, ((lo[0] + hi[0]) / 2, lo[1] - .13, .96), (0, -1, 0), .14)
    for tag in ("ShinHL", "ShinHR"):
        lo, hi = M[tag].box(.72, .96)
        b.put(tag, X.cuff((lo[0], lo[1], .72), (hi[0], hi[1], .98), ROYAL[:2] + ((90, 130, 230),), "gold", .08, .045, stitches=False, buckle=False), studs=False)
