"""AngelCapybara, version A: the mascot shaped from many blocks. Mass, then shape (brow, cheek bone, lip halves, nose with its wings, shoulder blade, haunch, toes), then rows of
small blocks for the fur; every piece of gear lies on a form that carries it. The places come from the builder, wings and gear from the finished one"""
import math
import os

import numpy as np

import _fine as X
import _form
import beast_facets as F

GREY = 178 if os.environ.get("FORM_GREY") else None        # the test: one grey, no eyes, no gear
PUPIL, FIERCE, EYE = "round", 0, .95
LEAN, COUNT = 3, 34.404
A = np.array
TOP, COAT, SHADE, SOLE, CREAM = (212, 158, 101), (182, 127, 77), (146, 100, 63), (84, 56, 42), (255, 234, 202)
NOSE, LINE, IRIS = (104, 66, 54), (78, 44, 38), (94, 55, 30)
WHITE, GOLD, PALE, LIGHT = (255, 255, 255), (255, 200, 62), (255, 232, 138), (255, 226, 130)
METAL = ((226, 150, 36), GOLD, PALE)
TONES = ((78, 46, 36), (122, 78, 50), (182, 125, 75), (240, 190, 126))
_tuft = X.tuft


def blade(path, out, wide, high, cuts, cols, tone=1.0):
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
    q.c = [np.clip(A(c) * tone, 0, 255) for c in q.c]
    return q


def tuft(path, out, wide, high, shape, colours, tone=1.0, *a, **k):
    """the wings: long feathers with gold tips, short white ones over them, each a good third over the next"""
    tone = 1 - abs(1 - tone) * .5
    if shape == "feather":
        COUNT_[0] += 1                                      # the builder makes seventeen thin ones for each wing: here nine broad ones
        ROW[0] = 0
    if shape in ("feather", "covert") and COUNT_[0] and (COUNT_[0] - 1) % 17 % 2:
        return F.Skin([], [])
    ROW[0] += 1
    if shape == "feather":
        return blade(path, out, wide * 2.0, high, ((0, .60), (.40, 1.0), (.68, 1.06), (.90, .98), (1, .52)), ((236, 240, 252), WHITE, GOLD, PALE), tone)
    if shape == "covert":
        path = A(path, float) + (A(path[-1]) - A(path[0])) * (.50 if ROW[0] == 4 else .08)      # the shortest row lies behind the gold of the front edge
        return blade(path, out, wide * (1.45 if ROW[0] == 4 else 1.8), high, ((0, .78), (.66, 1.04), (1, .56)), ((240, 243, 252), WHITE), tone)
    return _tuft(path, out, wide, high, shape, colours, tone, *a, **k)


X.tuft = tuft
COUNT_, ROW = [0], [0]


gilt = lambda col: col[2] < .40 * col[0]                                                                        # noqa: E731


def box(x, y0, y1, z0, z1):
    return F.hull([(s * x, y, z) for s in (1, -1) for y in (y0, y1) for z in (z0, z1)])


def fresh(p, hard=False):
    """empties a part; hard = its loose pieces stay"""
    keep = [i for i, u in enumerate(p.uvs) if hard and not u]
    for k in ("faces", "cols", "uvs", "sign"):
        setattr(p, k, [getattr(p, k)[i] for i in keep])
    if not hard:
        p.verts, p.seen = [], {}


def grid(shapes, h=.25):
    """the trunk as cells, for all that asks where its surface is"""
    lo, dims = A((-2.5, -3.5, 0.0)), (20, 28, 20)
    p = lo + (np.argwhere(np.ones(dims, bool)) + .5) * h
    full = np.zeros(len(p), bool)
    for v, _ in shapes:
        full |= ((p > v.min(0)) & (p < v.max(0))).all(1)
    return lo, h, full.reshape(dims)


def drape(B, y0, y1, low, peak, thick, inner, border=None, rim=.13):
    """a cloth that lies over the back from flank to flank, closed on all sides: low = the height of its lower edge in front and behind, peak = in its middle"""
    c = B.lo + np.argwhere(B.solid) * B.h
    c = c[(c[:, 1] > y0 - B.h) & (c[:, 1] < y1)]
    pts = sorted({(round(x + i * B.h, 4), round(z + k * B.h, 4)) for x, _, z in c for i in (0, 1) for k in (0, 1)})
    over = []                                               # the upper half of the outline round the cubes
    for q in pts:
        while len(over) > 1 and (over[-1][0] - over[-2][0]) * (q[1] - over[-2][1]) - (over[-1][1] - over[-2][1]) * (q[0] - over[-2][0]) >= 0:
            over.pop()
        over.append(q)
    side = max(x for x, _ in pts) + .03
    line = [(-side, None), (-side, rim)] + [(x, z + .03) for x, z in over if abs(x) < side - .05 or z > low + .4] + [(side, rim), (side, None)]
    line[2], line[-3] = (-side, line[2][1]), (side, line[-3][1])
    ys = [y0, y0 + rim, (y0 + y1) / 2, y1 - rim, y1]
    edge = [low, low - (low - peak) * 2 * rim / (y1 - y0), peak, low - (low - peak) * 2 * rim / (y1 - y0), low]
    way = [A((-1.0, 0)), A((-1.0, 0))]
    flat = A([(x, 0 if z is None or z == rim else z) for x, z in line])
    for i in range(2, len(line) - 2):
        a, c_ = (X.unit(A((-(q[1] - p[1]), q[0] - p[0]))) for p, q in (((flat[i - 1][0], peak) if i == 2 else flat[i - 1], flat[i]), (flat[i], (flat[i + 1][0], peak) if i == len(line) - 3 else flat[i + 1])))
        way.append(X.unit(a + c_) / max(.6, X.unit(a + c_) @ a))
    way += [A((1.0, 0)), A((1.0, 0))]
    at = lambda r, k, t: A((line[k][0] + way[k][0] * t, ys[r], (edge[r] if line[k][1] is None else edge[r] + rim if line[k][1] == rim else line[k][1]) + way[k][1] * t))      # noqa: E731
    R_, K_, q, col = len(ys), len(line), [], []
    for r in range(R_ - 1):
        for k in range(K_ - 1):
            gold = border is not None and (r in (0, R_ - 2) or k in (0, K_ - 2))
            q += [[at(r, k, thick), at(r + 1, k, thick), at(r + 1, k + 1, thick), at(r, k + 1, thick)], [at(r, k, 0), at(r, k + 1, 0), at(r + 1, k + 1, 0), at(r + 1, k, 0)]]
            col += [border if gold else inner] * 2
    round_ = [(0, k) for k in range(K_)] + [(r, K_ - 1) for r in range(1, R_)] + [(R_ - 1, k) for k in range(K_ - 2, -1, -1)] + [(r, 0) for r in range(R_ - 2, 0, -1)]
    for a, c_ in zip(round_, round_[1:] + round_[:1]):
        q.append([at(*a, thick), at(*c_, thick), at(*c_, 0), at(*a, 0)])
        col.append(border if border is not None else inner)
    if sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for p in q for i in (1, 2)) < 0:
        q = [p[::-1] for p in q]
    return F.Skin([A(p).view(X.Kept) for p in q], [A(c, float) for c in col]), side


TRUNK = [box(1.72, -1.72, 2.03, 1.78, 3.48), box(1.44, -1.60, 2.02, 1.46, 3.70), box(1.28, -1.48, 2.21, 1.72, 3.98), box(.90, -1.36, 1.78, 1.72, 4.22)]      # what cloth and strap are cut for
FEET = {"FL": -1.50, "FR": -1.25, "HL": 1.50, "HR": 1.25}
CREAMS = ((250, 230, 200), (226, 198, 162), (196, 160, 126))
HORN = (58, 40, 36)


EYE_AT, LOOK = A((1.10, -3.10, 4.70)), X.unit((.74, -.67, .05))      # on the front corner of the skull, turned enough to be seen from the front


def before(b):
    parts = b.pet.parts
    for n in ("Head", "HeadFace"):
        fresh(parts[n])
    b.part("HeadGlow", "Head", "glow", None, None, IRIS)
    for s, tag in ((1, "L"), (-1, "R")):                    # the eyes: on the front corners of the skull beside and above the muzzle, turned 36 degrees forward
        p = parts["Lid" + tag]
        n, mid = LOOK * (s, 1, 1), EYE_AT * (s, 1, 1)
        r = X.unit(np.cross((0, 0, 1.0), n))
        ring = [mid + r * math.cos(t) * .30 + np.cross(n, r) * math.sin(t) * .215 for t in np.arange(10) * math.pi / 5]
        fresh(p)
        b.put("Lid" + tag, F.Skin([A(ring)], [A(COAT, float)]), studs=False)
        p.offs, p.way, p.pivot = [tuple(n)] * len(p.verts), (n, mid), None
        fresh(parts["Ear" + tag])
        p = parts["Wing" + tag]                             # the bones turn gold, the plates come out before the feathers
        bone = {i for g in X.groups_of(p.faces) if np.mean([p.cols[k] for k in g], 0)[0] < 225 for k in g for i in p.faces[k]}
        p.cols = [tuple(GOLD) if f[0] in bone else c for f, c in zip(p.faces, p.cols)]
        X.shift(b, "Wing" + tag, lambda mid, col: gilt(col) and abs(mid[0]) > 1.0, (0, -.09, .05))
    fresh(parts["Body"], True)
    X.drop(b, "Body", lambda mid, col: not (mid[1] > 1.2 and abs(mid[0]) > 1.4 or abs(mid[0]) > 1.3 and abs(mid[1] - .18) < .2 and mid[2] < 2.6))       # satchel and tassels stay
    for tag in FEET:
        fresh(parts["Leg" + tag])
        fresh(parts["Shin" + tag])
    fresh(parts["Tail"])


def head(p):
    B, M = p.block, p.mass
    c0, c1, c2 = CREAMS
    # ---- mass: skull, snout, jaw
    M("Head", [(-3.30, .80, 3.70, 4.88), (-2.75, .97, 3.62, 4.98), (-1.95, 1.0, 3.62, 5.0), (-1.55, .86, 3.75, 4.88)], .16)
    M("Head", [(-4.44, .60, 3.80, 4.62), (-4.25, .68, 3.70, 4.70), (-3.0, .78, 3.56, 4.80)], .13)
    M("Head", [(-4.05, .44, 3.42, 3.75), (-3.2, .66, 3.34, 3.95), (-2.1, .82, 3.40, 4.0)], .10, -.45)
    # ---- the long flat line from the nose to the brow, in steps
    B("Head", (0, -3.72, 4.80), (.60, 1.24, .20), (3, 0, 0), .55, .06)
    B("Head", (.42, -3.62, 4.70), (.30, 1.10, .24), (3, 14, -3), .20, .06, pair=True)
    B("Head", (0, -2.72, 4.99), (.96, .96, .22), (1, 0, 0), .75, .07)
    B("Head", (.66, -2.60, 4.94), (.50, 1.04, .22), (0, 12, 0), .45, .07, pair=True)
    # ---- the side of the snout, the corner before the eye
    B("Head", (.72, -3.66, 4.42), (.20, .98, .34), (0, 0, -5), .12, .06, "x", pair=True)
    B("Head", (.79, -3.42, 4.52), (.30, .42, .42), (0, 0, -30), .20, .07, "x", pair=True)
    # ---- cheeks: temple, bone, chewing muscle, corner of the jaw, the fold behind the lip
    B("Head", (1.05, -2.36, 4.62), (.28, .74, .60), (0, 0, 2), .18, .09, "x", (.86, .84), pair=True)
    B("Head", (1.04, -2.46, 4.02), (.42, 1.10, .66), (6, 0, 4), .02, .12, "x", (.84, .82), pair=True)
    B("Head", (.86, -2.00, 3.60), (.42, .60, .46), (14, 0, 4), -.38, .08, "x", (.84, .84), pair=True)
    B("Head", (.84, -3.18, 3.94), (.28, .54, .60), (0, 0, -16), -.10, .08, "x", (.86, .86), pair=True)
    B("Head", (.70, -3.56, 3.93), (.26, .62, .56), (0, 0, -8), -.22, .07, "x", (.9, .86), pair=True)
    # ---- the eye lies in its socket: floor, brow, lids, cheek bone, two corners; the brow falls a little to the outside, that makes it kind
    n = LOOK
    r = X.unit(np.cross((0, 0, 1.0), n))
    r = r if r[1] > 0 else -r
    S = np.stack([r, n, np.cross(r, n)], 1)
    S = S if S[2, 2] > 0 else S * (1, 1, -1)
    tilt = lambda a: S @ F.turn((0, a, 0))                                                                      # noqa: E731
    eye = lambda a, o, u: EYE_AT + S @ A((a, o, u))                                                             # noqa: E731
    B("Head", eye(.02, -.36, 0), (.84, .44, .74), S, -.3, 0, "y", pair=True)
    B("Head", eye(0, -.12, 0), (.58, .06, .42), S, 0, 0, "y", pair=True, colour=(46, 26, 24))
    B("Head", eye(.05, -.10, .315), (.86, .44, .15), tilt(-5), .60, .06, "y", pair=True)
    B("Head", eye(.01, -.06, .19), (.62, .32, .11), tilt(-3), -.10, .03, "y", pair=True)
    B("Head", eye(.0, -.07, -.21), (.58, .30, .09), S, .15, .03, "y", pair=True)
    for e in (1, -1):                                       # the corners of the lids: the opening is an almond made of blocks, not a window
        B("Head", eye(.262 * e, -.065, .115), (.20, .30, .10), tilt(34 * e), -.10, .03, "y", pair=True)
        B("Head", eye(.270 * e, -.075, -.145), (.16, .28, .09), tilt(-36 * e), .12, .03, "y", pair=True)
    B("Head", eye(.03, -.09, -.345), (.74, .44, .20), tilt(4), .45, .07, "y", pair=True)
    B("Head", eye(-.355, -.15, -.01), (.14, .34, .42), S, .20, .05, "y", pair=True)
    B("Head", eye(.385, -.11, -.01), (.16, .34, .44), S, .15, .05, "y", pair=True)
    # ---- lips: two soft halves with a groove between them, their thick edge below; a small lower lip and a chin lie further back, the dark gap between them smiles
    B("Head", (.375, -4.13, 4.01), (.74, .94, .56), (0, -3, -6), 0, .15, "-y", pair=True, colour=c0, whole=True)
    B("Head", (.374, -4.14, 3.765), (.77, .90, .13), (0, -9, -6), 0, .05, "-y", pair=True, colour=c1, whole=True)
    B("Head", (0, -4.30, 3.98), (.12, .36, .52), (0, 0, 0), 0, 0, "-y", colour=c2)
    B("Head", (0, -4.08, 3.685), (1.06, .58, .10), (0, 0, 0), 0, 0, "-y", colour=LINE)
    B("Head", (.61, -4.20, 3.745), (.30, .40, .10), (0, -28, -4), 0, 0, "-y", pair=True, colour=LINE)
    B("Head", (0, -4.13, 3.55), (.80, .62, .19), (0, 0, 0), 0, .06, "-y", colour=c1, whole=True)
    B("Head", (.52, -4.07, 3.62), (.32, .54, .16), (0, -28, -4), 0, .05, "-y", pair=True, colour=c1, whole=True)
    B("Head", (0, -4.02, 3.41), (.58, .50, .18), (-6, 0, 0), 0, .06, "-y", colour=c2)
    for x, z in ((.34, 3.98), (.46, 4.04), (.55, 3.96)):    # where the whiskers grow
        B("Head", (x, -4.598 + .105 * (x - .375), z), (.036, .04, .036), (0, 0, -6), 0, 0, "-y", pair=True, colour=(168, 124, 94))
    # ---- nose: one broad pad in steps, a wing on each side, the nostrils far apart, a bar down to the groove of the lip
    n0, n1 = (146, 98, 78), (118, 76, 60)
    B("Head", (0, -4.36, 4.73), (.92, .50, .16), (8, 0, 0), .2, .07, "z", colour=n0)
    B("Head", (.46, -4.34, 4.50), (.24, .44, .36), (0, 6, 24), 0, .08, "x", pair=True, colour=n1)
    B("Head", (0, -4.47, 4.50), (1.00, .40, .44), (4, 0, 0), 0, .10, "-y", colour=n1, whole=True)
    B("Head", (0, -4.50, 4.28), (.26, .24, .16), (0, 0, 0), 0, .05, "-y", colour=n1)
    B("HeadFace", (.31, -4.668, 4.485), (.135, .04, .18), (4, 14, 0), 0, 0, "-y", pair=True, colour=(36, 18, 18))
    B("Head", (.315, -4.640, 4.60), (.23, .09, .06), (4, 12, 0), .1, .02, "-y", pair=True, colour=n0)
    # ---- small round ears: a shell with a rim, a darker inside, a foot of fur
    o = X.unit((.62, -.78, .10))
    a = X.unit(np.cross((0, 0, 1.0), o))
    T = np.stack([a, o, np.cross(a, o)], 1)
    ear = lambda x, d, z: A((1.10, -1.94, 5.10)) + T @ A((x, d, z))                                              # noqa: E731
    for tag, side in (("EarL", 1), ("EarR", -1)):           # with broken corners, so it is round and still a block
        oct_ = lambda d, w, h, c, up=0.0: X.square(ear(0, d, up), a, T[:, 2], w, h, c)                          # noqa: E731
        p.add(tag, [oct_(-.10, .18, .19, .07), oct_(-.06, .235, .245, .09), oct_(.05, .235, .245, .09), oct_(.09, .20, .21, .08)], .45, None, side < 0)
        p.add(tag, [oct_(.02, .145, .15, .06, -.01), oct_(.105, .145, .15, .06, -.01)], 0, (132, 80, 68), side < 0)
        B(tag, ear(0, -.02, -.25), (.36, .30, .16), T, -.05, .05, "y", side=side)


def trunk(p):
    B, M = p.block, p.mass
    # ---- mass: barrel, neck, breast
    M("Body", [(-1.80, 1.28, 1.90, 3.55), (-1.0, 1.62, 1.76, 3.86), (.2, 1.70, 1.72, 3.92), (1.4, 1.64, 1.74, 3.84), (2.2, 1.36, 1.84, 3.50), (2.66, 1.02, 2.0, 3.10)], .40)
    M("Body", [(-2.80, .84, 3.04, 4.24), (-2.0, 1.02, 2.80, 4.50), (-1.1, 1.20, 2.6, 4.30)], .22)
    M("Body", [(-2.40, .92, 2.02, 3.24), (-2.2, 1.12, 1.90, 3.36), (-1.4, 1.34, 1.84, 3.5)], .20, -.1)
    # ---- the line of the back: nape in steps, withers, back, croup
    B("Body", (0, -1.60, 4.56), (.86, .62, .34), (-12, 0, 0), .55, .08)
    B("Body", (0, -1.18, 4.36), (1.06, .60, .32), (-14, 0, 0), .45, .08)
    B("Body", (0, .20, 4.03), (1.74, 2.5, .34), (0, 0, 0), .5, .08)
    B("Body", (.98, .20, 3.80), (.70, 2.5, .30), (0, 28, 0), .3, .06, pair=True)
    B("Body", (0, 1.86, 3.84), (1.30, 1.0, .36), (-13, 0, 0), .6, .09)
    B("Body", (0, 2.40, 3.46), (1.14, .72, .38), (-34, 0, 0), .4, .09)
    B("Body", (.92, 1.96, 3.54), (.74, 1.02, .40), (-14, 26, 0), .35, .09, pair=True)
    # ---- neck: the strong muscle from the jaw to the breast, the throat
    B("Body", (.96, -1.80, 4.00), (.36, .86, .74), (12, 0, -4), .10, .10, "x", (.84, .84), pair=True)
    B("Body", (.90, -1.96, 3.36), (.56, .80, .72), (10, 0, -8), -.10, .12, "x", (.84, .84), pair=True, whole=True)
    B("Body", (0, -2.64, 3.02), (.92, .52, .46), (-20, 0, 0), -.62, .09, "-y")
    # ---- breast: collar bones, two halves, the keel below
    B("Body", (.64, -2.20, 3.16), (1.00, .46, .30), (0, 9, 14), .42, .08, "-y", pair=True, whole=True)
    B("Body", (.58, -2.28, 2.56), (.94, .46, .88), (4, 0, 12), .05, .11, "-y", pair=True, whole=True)
    B("Body", (0, -2.10, 1.96), (.90, .56, .34), (-14, 0, 0), -.55, .08, "-y")
    B("Body", (.70, -1.98, 1.96), (.60, .56, .36), (-10, 0, 16), -.45, .08, "-y", pair=True)
    # ---- ribs and belly
    B("Body", (1.57, -.40, 3.02), (.30, 1.20, .96), (4, 0, 0), .10, .10, "x", (.86, .84), pair=True)
    B("Body", (1.55, .86, 3.00), (.30, 1.16, .92), (-5, 2, 1), .06, .10, "x", (.86, .84), pair=True)
    for i, y in enumerate((-.62, .10, .82)):
        B("Body", (1.60, y, 2.18), (.30, .60, .90), (12, 8, 0), -.05 - .06 * i, .08, "x", (.84, .88), pair=True)
    B("Body", (0, .10, 1.66), (2.30, 2.9, .28), (0, 0, 0), -.8, .10, "-z")
    B("Body", (1.18, .16, 1.76), (.50, 2.6, .30), (0, -24, 0), -.55, .07, "-z", pair=True)
    B("Body", (1.32, 1.06, 1.94), (.50, .56, .62), (-22, 0, 0), -.25, .08, "x", (.8, .8), pair=True)
    # ---- the round behind
    B("Body", (.56, 2.60, 2.50), (1.00, .60, 1.06), (8, 0, -10), .02, .13, "y", pair=True, whole=True)
    B("Body", (.62, 2.46, 1.84), (.84, .60, .46), (22, 0, -10), -.42, .09, "y", pair=True)
    B("Tail", (0, 2.92, 2.94), (.44, .40, .40), (-24, 0, 0), .35, .07, "y")
    B("Tail", (0, 3.10, 2.70), (.32, .30, .40), (-10, 0, 0), .0, .06, "y", (.7, .8))


def legs(p):
    B = p.block
    foot, toe, sole = (118, 78, 56), (96, 62, 46), SOLE
    for tag, y in FEET.items():
        s, L, S = 1 if tag[1] == "L" else -1, "Leg" + tag, "Shin" + tag
        B(S, (1.12, y - (.46 if tag[0] == "F" else .42), 1.62), (.62, .20, .46), (-6, 0, 0), .15, .07, "-y", (.84, .8), side=s)      # the muscle before the shank
        if tag[0] == "F":
            B(L, (1.02, y + .04, 2.30), (1.00, .96, 1.80), (0, 0, 0), -.3, .10, "x", side=s)
            B(L, (1.40, y + .16, 2.98), (.62, 1.24, 1.06), (-10, -6, 0), .30, .16, "x", (.86, .84), side=s, whole=True)       # shoulder blade
            B(L, (1.41, y - .30, 2.46), (.62, .80, .78), (-10, 0, 0), .10, .14, "x", (.84, .84), side=s, whole=True)         # point of the shoulder
            B(L, (1.36, y + .10, 2.04), (.70, 1.06, .72), (7, 0, 0), .0, .13, "x", (.86, .84), side=s, whole=True)          # upper arm
            B(L, (1.30, y + .62, 1.82), (.54, .36, .46), (24, 0, 0), .12, .08, "y", (.8, .8), side=s)                        # elbow
            B(S, (1.12, y + .06, 1.48), (.96, .94, .60), (0, 0, 0), .0, .10, "-z", (.86, .86), side=s, whole=True)            # forearm
        else:
            B(L, (1.00, y + .16, 2.24), (.96, 1.20, 1.60), (0, 0, 0), -.3, .10, "x", side=s)
            B(L, (1.24, y + .06, 3.14), (.72, 1.16, .60), (-8, 14, 0), .42, .11, "x", (.84, .84), side=s, whole=True)          # hip
            B(L, (1.30, y + .22, 2.56), (.78, 1.56, 1.22), (-12, 0, 0), .14, .16, "x", (.84, .82), side=s, whole=True)         # haunch
            B(L, (1.36, y - .48, 1.98), (.64, .64, .74), (20, 0, 0), .05, .11, "x", (.84, .82), side=s, whole=True)            # knee
            B(L, (1.24, y + .72, 1.98), (.62, .56, .80), (-22, 0, 0), -.15, .10, "y", (.84, .82), side=s, whole=True)          # behind the thigh
            B(S, (1.12, y + .08, 1.50), (.90, .98, .60), (-10, 0, 0), .0, .10, "-z", (.86, .82), side=s, whole=True)          # shank
            B(S, (1.12, y + .46, .66), (.52, .36, .46), (-10, 0, 0), .15, .08, "y", (.8, .8), side=s)                        # heel
        B(S, (1.12, y, 1.00), (.74, .74, .70), (0, 0, 0), -.30, .08, "x", side=s, whole=True)                                # wrist, narrower above and below the cuff
        B(S, (1.12, y - .04, .66), (.86, .84, .24), (4, 0, 0), .02, .07, "-y", side=s, whole=True)
        B(S, (1.12, y - .16, .47), (.90, .84, .28), (10, 0, 0), 0, .08, "z", side=s, colour=foot)                            # back of the foot
        B(S, (1.12, y - .16, .22), (1.04, 1.00, .42), (0, 0, 0), 0, .09, "z", side=s, colour=toe, whole=True)
        count = 4 if tag[0] == "F" else 3
        for i in range(count):
            q = 2 * i / (count - 1) - 1
            a, w = 9 * q, 1.12 / count
            way = F.turn((0, 0, a)) @ A((0, -1.0, 0))
            o = A((1.12 + q * (.56 - w / 2), y - .58, 0))
            B(S, o + way * .16 + (0, 0, .20), (w * .92, .52, .36), (5, 0, a), 0, .09, "z", side=s, colour=toe, whole=True)      # toe
            B(S, o + way * .30 + (0, 0, .375), (w * .60, .20, .07), (12, 0, a), 0, .02, "z", side=s, colour=foot)               # bed of the claw
            B(S, o + way * .44 + (0, 0, .15), (w * .52, .22, .16), (14, 0, a), 0, .03, "-y", (.66, .6), side=s, colour=HORN)
        B(S, (1.12, y + .34, .15), (.74, .28, .26), (0, 0, 0), 0, .06, "y", side=s, colour=sole)

def coat(p):
    """rows of small blocks: at the edges where a capybara's hair is longer, never all over"""
    # the ruff behind the cheeks: three rows round the neck from the nape to the throat, on one clean round
    way = X.unit((0, 1, -.16))
    for y, a, c, h, long, t, first in ((-1.12, 1.30, 3.66, .98, .46, .0, 16), (-1.42, 1.25, 3.68, 1.00, .46, .12, 5), (-1.72, 1.18, 3.70, 1.00, .46, .24, 16)):
        for i, q in enumerate(np.radians(np.arange(first, 104, 21))):
            at, out = A((a * math.sin(q), y, c + h * math.cos(q))), X.unit((math.sin(q) / a, -.22, math.cos(q) / h))
            p.block("Body", at, (long * (1, .88, .95)[i % 3], .15, .43), _form.frame(way, out), t + (.08, -.08, .03)[i % 3] + .25 * math.cos(q), .04, "x", (.6, .72), pair=True)
    # the bib beside the shield, the lower rows first
    for k, (z, t) in enumerate(((2.10, -.30), (2.38, -.12), (2.66, .02), (2.94, .16))):
        for i, x in enumerate((.50, .80, 1.10)):
            out = X.unit((.10 + .30 * (i == 2), -1, .10))
            p.block("Body", (x + .05 * (k % 2), -2.50 + .06 * (i == 2) - .02 * k, z), ((.42, .38, .40)[(i + k) % 3], .12, .30), _form.frame((0, 0, -1), out), t + (.07, -.07, .02)[(i + 2 * k) % 3], .04, "x", (.6, .74), pair=True)
    # the fringe of the belly
    p.fur("Body", [((1.0, y, 1.92), (1, 0, 0)) for y in np.linspace(-.95, 1.15, 9)], (.05, .35, -1), .42, .26, .11, -.30)
    # croup and behind, the lower rows first
    for z, t, xs in ((2.02, -.30, (.30, .58, .86)), (2.36, -.12, (.20, .48, .76, 1.02)), (2.70, .06, (.34, .62, .90)), (3.02, .22, (.24, .52, .80, 1.04)), (3.32, .40, (.14, .42, .70))):
        p.fur("Body", [((x, 1.4, z - .06 * x), (.10, 1, .12)) for x in xs], (.04, .35, -1), .42, .31, .12, t)
    for tag, y in FEET.items():
        s, L, S = 1 if tag[1] == "L" else -1, "Leg" + tag, "Shin" + tag
        rows = [((1.36 * s, y + .2, z), (.2 * s, 1, 0)) for z in ((2.56, 2.86, 3.16) if tag[0] == "F" else (2.20, 2.54, 2.88))]
        p.fur(L, rows, (.05 * s, .5, -1), .40, .34, .12, .08, flat=.3, pair=False)
        p.fur(L if tag[0] == "F" else S, [((1.12 * s + x, y, 1.80 if tag[0] == "F" else 1.62), (0, 1, 0)) for x in (-.18, .08)], (0, .4, -1), .36, .25, .11, -.08, pair=False)


def dress(b, M):
    parts = b.pet.parts
    X.drop(b, "Head", lambda mid, col: True)                # the round rims that the step gives every eye: here it lies in a socket of blocks
    fresh(parts["HeadGlow"])
    p = _form.Pile(TONES, None if GREY is None else (GREY,) * 3)
    if GREY is not None:
        fresh(parts["HeadFace"])
    own = (lambda m, c: m[0] > 1.3 and m[1] > 1.2), (lambda m, c: m[0] > 1.2 and m[1] < 1), (lambda m, c: m[0] < -1.2 and m[1] < 1)
    hung = [X.picked(b, "Body", w) for w in own]            # satchel and tassels, as long as they are alone in the part
    head(p)
    trunk(p)
    legs(p)
    coat(p)
    p.lay(b)
    if GREY is not None:
        q = parts["Body"]
        q.faces, q.cols, q.uvs = ([k[i] for i, f in enumerate(q.faces) if not hung[0] & set(f)] for k in (list(q.faces), q.cols, q.uvs))
        for n, q in parts.items():
            if n not in ("Body", "Head", "HeadFace", "EarL", "EarR", "Tail") and not n.startswith(("Leg", "Shin")):
                fresh(q)
        return
    gear(b, p, hung)


def ribbon(line, wide, colour, thick=.07):
    """a strap of leather along a line of places round the y axis"""
    line = [A(q, float) for q in line]
    way = [X.unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]) for i in range(len(line))]
    out = [np.cross(t, (0, -1.0, 0)) for t in way]
    if sum(o @ (q - line[0] * (0, 1, 0)) for o, q in zip(out, line)) < 0:
        out = [-o for o in out]
    w = A((0, wide / 2, 0))
    return X.rings([[q - w - o * .06, q - w + o * thick, q + w + o * thick, q + w - o * .06] for q, o in zip(line, out)], [colour])


def gear(b, p, hung):
    parts = b.pet.parts
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    kept = lambda k: F.Skin([np.asarray(q).view(X.Kept) for q in k.q], k.c)                                     # noqa: E731
    # ---- the laurel: cast leaves in two rows that meet over the brow, a stone between them
    ring = lambda a, k=1.0: A((math.sin(a) * 1.00 * k, -2.34 - math.cos(a) * .82 * k, 0))                       # noqa: E731
    put("Head", X.rings([[ring(2 * math.pi * i / 20, k) + (0, 0, h) for k, h in ((.90, 5.02), (1.0, 5.02), (1.0, 5.15), (.90, 5.15))] for i in range(20)], [METAL[1]], loop=True))
    for s in (1, -1):
        for i in range(9):
            a = math.radians(166 - 18.2 * i)
            o, q = ring(a * s), ring((a - .22) * s)
            way, out = X.unit(q - o), X.unit(A((o[0], o[1] + 2.34, 0)))
            for up, lift, long in ((.95, .11, .56), (-.02, .03, .46)):
                put("Head", X.scale(o + out * (.015 + .03 * (up < 0)) + (0, 0, 5.07 + lift), out + (0, 0, .25), way + (0, 0, up), long, .125, METAL, .05))
    put("Head", *X.jewel(ring(0) + (0, -.05, 5.14), (0, -1, .15), .13, LIGHT, METAL, 8, long=1.15))
    for s, tag in ((1, "L"), (-1, "R")):                    # a clear point of light in each eye
        n, mid = parts["Lid" + tag].way
        n = X.unit(n)
        r = X.unit(A((n[1], -n[0], 0)) * -s)
        r = r if r[1] > 0 else -r
        u = np.cross(n, r) * np.sign(np.cross(n, r)[2])
        put("Eye" + tag, X.rings([X.ring_of(6, A(mid) - r * .04 + u * .02 + n * d * .2, r, u, .045) for d in (.24, .33)], [WHITE]))
    # ---- the white cloth with its gold border and the star, the strap of the satchel
    B = type("Cells", (), {})()
    B.lo, B.h, B.solid = grid(TRUNK)
    cloth, side = drape(B, -1.0, 1.35, 2.86, 2.34, .07, WHITE, GOLD)
    put("Body", cloth)
    for tag in "LR":                                        # the edge of one feather came through the cloth beside the star
        for v in parts["Wing" + tag].verts:
            if side - .2 < abs(v[0]) < side + .24 and .40 < v[1] < .90 and 2.6 < v[2] < 3.3:
                v[0] = np.sign(v[0]) * (side - .2)
    for s in (1, -1):
        put("Body", F.Skin([np.asarray(q).view(X.Kept) for q in F.bare([F.gem((s * (side + .07), -.02, 3.02), (s, 0, 0), 4, .44, .14, .07)]).q], [A(GOLD, float)] * 16))
    # ---- the strap of the satchel lies on the croup and the haunches, satchel and tassels hang on what is there now
    y, mid = 1.72, A((0, 1.72, 2.75))
    line = []
    for q in np.radians(np.arange(-118, 119, 14.75)):
        v = (math.sin(q), 0, math.cos(q))
        far = max((p.hit(n, mid + (0, d, 0), v)[0] - (0, d, 0) for d in (-.12, 0, .12) for n in ("Body", "LegHL" if q > 0 else "LegHR") if n == "Body" or abs(q) > .9), key=lambda k: np.linalg.norm(k - mid))
        while len(line) > 1 and np.cross(line[-1] - line[-2], far - line[-2])[1] <= 0:      # it is drawn tight: it bridges every hollow
            line.pop()
        line.append(far)
    put("Body", ribbon(line, .24, (112, 60, 42)))
    for ids, x in zip(hung, (max(q[0] for q in line) + .06, side + .01, side + .01)):
        v = parts["Body"].verts
        near = min(abs(v[k][0]) for k in ids)
        for k in ids:
            v[k][0] += np.sign(v[k][0]) * (x - near)
    # ---- the shield with the star, on two straps over the collar bones
    y = -2.60
    put("Body", X.plate((0, y, 3.18), (0, -1, .02), (0, 0, -1), .66, 1.36, METAL, .11, .22, False))
    strap = lambda n, *at: put(n, X.beam(*at, .06, .20, (126, 62, 40)))                                         # noqa: E731
    for s in (1, -1):
        strap("Body", (.50 * s, y + .06, 3.10), (.98 * s, -2.10, 3.42), (.35 * s, -1, .25), (0, 0, 1))
    own = lambda mid, col: mid[1] < -2.0                                                                        # noqa: E731
    X.shift(b, "BodyGlow", own, (0, y - .07 - max(q[1] for q in X.points(b, "BodyGlow", own)), -.13))
    # ---- gold on shoulders and shins, a small white wing on each cuff
    for tag, y in FEET.items():
        s = 1 if tag[1] == "L" else -1
        lo, hi = A((1.12 * s - .42, y - .42)), A((1.12 * s + .42, y + .42))
        m, w = (lo + hi) / 2, (hi - lo) / 2
        ro = lambda h, g: X.square(A((m[0], m[1], h)), *np.eye(3)[:2], w[0] + g, w[1] + g, .24)                   # noqa: E731, B023
        put("Shin" + tag, X.rings([ro(.82, -.07), ro(.82, .05), ro(.90, .11), ro(1.10, .11), ro(1.18, .05), ro(1.18, -.07)], [METAL[0], GOLD, GOLD, PALE, GOLD, GOLD], loop=True))
        for i, (long, h) in enumerate(((.62, .20), (.50, .06), (.38, -.08))):
            o, way = A((hi[0] + .14 if s > 0 else lo[0] - .14, y - .05, 1.0 + h)), X.unit((.16 * s, 1, .62 - .24 * i))
            put("Shin" + tag, blade([o + way * long * t for t in np.linspace(0, 1, 5)], [(s, 0, .1)] * 5, .12, .05, ((0, .8), (.6, 1), (1, .5)), (WHITE, WHITE)))
        if tag[0] == "F":
            put("Shin" + tag, *X.jewel((m[0], lo[1] - .11, 1.0), (0, -1, 0), .15, LIGHT, "gold", 8))
            up = [p.hit("Leg" + tag, (1.0 * s, y + .10, z), (s, 0, d))[0] + A((s * .03, 0, .02)) for z, d in ((2.9, 0), (3.2, .15), (3.2, .9))] + [A((1.25 * s, y + .30, 3.84))]
            put("Leg" + tag, ribbon(up, .34, (126, 62, 40)))    # the strap that holds them runs over the shoulder under the cloth
            put("Leg" + tag, X.lames((1.74 * s, y + .06, 3.02), (s, 0, .06), (0, 0, -1), .52, .56, 3, METAL, .08, .06))
