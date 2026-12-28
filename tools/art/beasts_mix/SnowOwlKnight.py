"""SnowOwlKnight in the MIX look: a cuirass of three plates on the square breast with a set stone, a belt with a buckle over the red tabard, greaves,
feathers of cast silver on the helmet; broad feathers with black bars and tips of ice that close its wings, six-armed flakes round it"""
import math
import sys

import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
LEAN, COUNT, SIZE = 3, 29, {"Head": .62}
sys.modules["__main__"].MOST = 11700                        # ten of the Winter Egg stand in one film
A = np.array
STEEL, FROST, LIGHT = ((46, 66, 122), (84, 114, 178), (232, 242, 255)), (168, 232, 255), (255, 196, 66)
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
    """the long feathers of wings and tail are broad and overlap to one closed shield: snow, a black bar, a tip of ice"""
    if shape == "feather" and max(colours[-1][1]) == 255 and len(colours) > 5:
        return blade(path, out, wide * 1.06, high, ((0, .58), (.32, 1.0), (.62, 1.10), (.86, 1.02), (1, .56)), ((196, 212, 240), (232, 241, 255), (58, 66, 100), FROST), tone)
    return _tuft(path, out, wide, high, shape, colours, tone, *a, **k)


X.tuft = tuft
_refine = X.refine
X.refine = lambda s, unit_=1.0, most=90: _refine(s, unit_ * 2.0, most)      # noqa: E731   only the larger pieces get bevels


def lay(B, x, z1, z0, wide):
    """a plate that lies on the slope of the breast between two heights -> (its upper middle, the way down)"""
    y = lambda z: min(B.face((x + e, 0, z), (0, -1, 0))[1] for e in (-wide * .7, 0, wide * .7))              # noqa: E731
    zs = np.linspace(z1 - .08, z0 + .08, 7)
    ys = A([y(z) for z in zs])
    k = (ys[-1] - ys[0]) / (zs[-1] - zs[0])
    return A((x, z1 * 0 + (ys - k * (zs - z1)).min() - .05, z1)), A((0, -k, -1.0))


def flake(at, out, r):
    """a flake of ice with six arms"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1), o))
    y = np.cross(o, x)
    star = lambda k, z: [A(at, float) + (x * math.sin(a) + y * math.cos(a)) * r * k * (1 if i % 2 == 0 else .34) + o * z * r for i, a in enumerate(np.arange(12) * math.pi / 6)]      # noqa: E731
    return X.rings([star(.55, -.13), star(1, 0), star(.55, .13)], [(150, 214, 250), (226, 246, 255)])


def before(b):
    X.drop(b, "Body", lambda mid, col: mid[1] < -1.05 and mid[2] > 3.25 or abs(mid[0]) < .05 and (mid[2] > 4.4 or 2.55 < mid[2] < 2.98) or 2.55 < mid[2] < 2.9 and abs(mid[0]) > 1.2 and abs(mid[1]) < .9)
    for tag in "LR":
        X.drop(b, "Leg" + tag, lambda mid, col: mid[2] > .55 and abs(abs(mid[0]) - 1.04) < .06)
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) > 1.3 and mid[1] > -1.0 and mid[2] > 6.0)
    X.drop(b, "Flakes", lambda mid, col: True)


def dress(b, M):
    for n in ("EyeLGlow", "EyeRGlow"):                      # a hair back: it lay in one plane with the ring round it (forward it would cover the star)
        for v in b.pet.parts[n].verts:
            v.y += .010
    B, f = M["Body"], b.heads[0]
    for _, mid, way in M["Head"].eyes:                      # one white cube looked out under each eye
        o = mid + way * .07 - A((0, 0, .37))
        b.put("Head", X.seat(X.beam(o - (.19, 0, 0), o + (.19, 0, 0), way, (0, 0, 1), .06, .17, (24, 26, 50)), M["Head"]), studs=False)
    lo, hi = B.box(2.60, 2.95)
    b.put("Body", X.cuff((lo[0], lo[1], 2.58), (hi[0], hi[1], 2.96), STEEL, "silver", .13, .06, rivets=False), studs=False)
    flag = lambda mid, col: abs(mid[0]) < .05 and mid[2] < 2.55 and mid[1] < -.9                              # noqa: E731
    q = X.points(b, "Body", flag)
    if q:                                                   # the tabard hangs from the belt
        X.shift(b, "Body", flag, (0, lo[1] - .13 - max(p[1] for p in q), .06))
    for s in (1, -1):                                       # the cuirass: two flank plates under a middle one
        p, dn = lay(B, .80 * s, 4.44, 3.34, .40)
        b.put("Body", X.plate(p, A((.20 * s, -1, 0)) - (0, 0, dn[1]), dn, .46, 1.10, STEEL, .08, .12, ridge=False), studs=False)
    p, dn = lay(B, 0, 4.66, 3.30, .50)
    out = A((0, -1.0, -dn[1]))
    b.put("Body", X.plate(p - (0, .12, 0), out, dn, .62, 1.30, STEEL, .10, .24), studs=False)
    b.put("Body", X.scale(p - (0, .24, 0) + dn * .16, out, dn, .86, .38, "silver", .07), studs=False)
    b.put("Body", *X.jewel(p - (0, .34, 0) + dn * .52, out, .20, LIGHT, "gold", 8, long=1.15), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        y = min(M["Leg" + tag].face((1.04 * s, 0, z), (0, -1, 0))[1] for z in (.8, 1.0, 1.2, 1.4) for _ in (0,))
        y = min([y] + [M["Leg" + tag].face((1.04 * s + e, 0, z), (0, -1, 0))[1] for e in (-.25, .25) for z in (.9, 1.3)])
        b.put("Leg" + tag, X.plate((1.04 * s, y - .05, 1.46), (0, -1, .06), (0, 0, -1), .34, .80, STEEL, .08, .20), studs=False)
        for i in range(3):                                  # wings of the helmet: cast feathers, fanned from one rosette
            b.put("Head", X.scale(f.at((.80 * s, -.02 + .10 * i, .26)), (s, -.12, .15), (.22 * s, .62 + .42 * i, 1 - .36 * i), 1.42 - .26 * i, .21, "silver", .07), studs=False)
        b.put("Head", X.stud(f.at((.83 * s, .04, .30)), (s, 0, .1), .20, "gold", 8), studs=False)
        for p in ((.30, -.47, .60), (.66, -.30, .46), (.60, .44, .17)):
            b.put("Head", X.stud(f.at((p[0] * s, p[1], p[2])), (p[0] * s, p[1], .5), .07, "silver"), studs=False)
    for x, y, z, q in ((2.05, -.55, 6.75, .44), (-2.15, -.25, 6.45, .38), (-1.35, .9, 7.35, .34), (1.55, 1.0, 7.25, .34)):
        b.put("Flakes", flake((x, y, z), (x * .3, -1, .1), q), studs=False)
