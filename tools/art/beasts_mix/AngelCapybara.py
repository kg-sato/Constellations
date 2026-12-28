"""AngelCapybara in the MIX look, the mascot: a long high box of a head with a blunt square muzzle, a flat line from the nose to the ears, large nostrils far apart, small calm eyes
high up and far back, small round ears, a quiet smile in one line; a round barrel on short strong legs. Head, body, legs and tail are drawn here for cubes, only their places
come from the builder. Broad feathers that close the wings in three rows, white, white and gold; a clean white cloth, the star shield, gold on shoulders and shins"""
import math

import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 0, .95
LEAN, COUNT = 3, 34.404                                         # cubes of .25 on the body; the head is laid from blocks in steps of .16
A = np.array
TOP, COAT, SHADE, SOLE, CREAM = (212, 158, 101), (182, 127, 77), (146, 100, 63), (84, 56, 42), (255, 234, 202)
NOSE, LINE, IRIS = (104, 66, 54), (78, 44, 38), (94, 55, 30)
WHITE, GOLD, PALE, LIGHT = (255, 255, 255), (255, 200, 62), (255, 232, 138), (255, 226, 130)
METAL = ((226, 150, 36), GOLD, PALE)
BLUNT = -4.64                                               # the front of the muzzle: the box of the creature ends at -4.75, nose and nostrils need the rest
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


def coat(c, n):
    """one brown on the sides, a lighter one on top, a darker one below: large calm planes"""
    return np.where((n[:, 2] > .55)[:, None], A(TOP, float), np.where((n[:, 2] < -.55)[:, None], A(SHADE, float), A(COAT, float)))


def fresh(p, hard=False):
    """empties a part; hard = its loose pieces stay"""
    keep = [i for i, u in enumerate(p.uvs) if hard and not u]
    for k in ("faces", "cols", "uvs", "sign"):
        setattr(p, k, [getattr(p, k)[i] for i in keep])
    if not hard:
        p.verts, p.seen = [], {}


def before(b):
    X.LEAN[0] = 0                                           # only what the builder makes is lean, not the face and the gear
    parts = b.pet.parts
    # ---- the head
    p = parts["Head"]
    fresh(p)
    fresh(parts["HeadFace"])
    b.part("HeadGlow", "Head", "glow", None, None, IRIS)
    for s, tag in ((1, "L"), (-1, "R")):                    # the eyes: on the front corners of the skull beside and above the muzzle, turned 36 degrees forward
        p = parts["Lid" + tag]
        n, mid = X.unit((.80 * s, -.59, .06)), A((1.07 * s, -3.06, 4.71))
        r = X.unit(np.cross((0, 0, 1.0), n))
        ring = [mid + r * math.cos(t) * .30 + np.cross(n, r) * math.sin(t) * .215 for t in np.arange(10) * math.pi / 5]
        fresh(p)
        b.put("Lid" + tag, F.Skin([A(ring)], [A(COAT, float)]), studs=False)
        p.offs, p.way = [tuple(n)] * len(p.verts), (n, mid)
        old = A((.745 * s, -3.178, 4.564))                  # a blink scales the lid from its hinge; the check lets that move by no more than this
        p.pivot = Vector(old + np.clip(mid + (0, 0, .28) - old, -.145, .145))
        fresh(parts["Ear" + tag])
    # ---- body, legs, tail
    p = parts["Body"]
    fresh(p, True)
    X.drop(b, "Body", lambda mid, col: not (mid[1] > 1.2 and abs(mid[0]) > 1.4 or abs(mid[0]) > 1.3 and abs(mid[1] - .18) < .2 and mid[2] < 2.6))       # satchel and tassels stay
    for s, tag in ((1, "L"), (-1, "R")):                    # the bones turn gold, the plates come out before the feathers
        p = parts["Wing" + tag]
        bone = {i for g in X.groups_of(p.faces) if np.mean([p.cols[k] for k in g], 0)[0] < 225 for k in g for i in p.faces[k]}
        p.cols = [tuple(GOLD) if f[0] in bone else c for f, c in zip(p.faces, p.cols)]
        X.shift(b, "Wing" + tag, lambda mid, col: gilt(col) and abs(mid[0]) > 1.0, (0, -.09, .05))
    for tag, y in (("FL", -1.50), ("FR", -1.25), ("HL", 1.50), ("HR", 1.25)):
        s, hind = 1 if tag[1] == "L" else -1, tag[0] == "H"
        side = lambda x0, x1, y0, y1, z0, z1, s=s: F.hull([(x * s, v, h) for x in (x0, x1) for v in (y0, y1) for h in (z0, z1)])      # noqa: E731
        up = [side(.50, 1.75, y - .50 - .25 * hind, y + .50 + .25 * hind, 1.50, 3.25), side(.50, 1.50, y - .50, y + .50, 1.00, 2.50)]
        skin, claws = F.paw(1.12 * s, y - .30, w=1.20, l=1.36, h=.50, toes=3, claw=.50)
        fresh(parts["Leg" + tag])
        fresh(parts["Shin" + tag])
        b.put("Leg" + tag, F.bare(up).paint(coat))
        b.put("Shin" + tag, F.bare([side(.625, 1.625, y - .50, y + .50, .25, 1.75), *skin]).paint(coat).mark(F.below(.52), SOLE, **F.ROUND))
        b.solid("Shin" + tag, claws, (58, 40, 36))
    fresh(parts["Tail"])
    tail = F.bare([F.hull([(x * .19, y, h) for x in (-1, 1) for y, h in ((2.60, 2.70), (2.60, 3.12), (3.06, 2.52), (3.00, 2.94))] + [(0, 3.25, 2.50)])]).paint(lambda c, n: np.tile(A(COAT, float) * .92, (len(c), 1)))
    b.put("Tail", F.Skin([np.asarray(q).view(X.Kept) for q in tail.q], tail.c), studs=False)


HAMS = [F.hull([(s * x, y, z) for x in (.22, 1.12) for y in (1.50, 2.96) for z in (1.47, 2.68)]) for s in (1, -1)]
TRUNK = [box(1.72, -1.72, 2.03, 1.78, 3.48), box(1.44, -1.60, 2.02, 1.46, 3.70), box(1.28, -1.48, 2.21, 1.72, 3.98), box(.90, -1.36, 1.78, 1.72, 4.22),       # barrel: large planes, few steps
         box(1.29, -2.22, -1.40, 1.80, 3.40), box(1.00, -2.92, -1.20, 3.06, 4.40), box(1.42, 1.50, 2.52, 1.60, 3.40), box(.80, 1.50, 2.74, 1.97, 3.12), *HAMS]      # chest, neck, rump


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


def dress(b, M):
    parts = b.pet.parts
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    kept = lambda k: F.Skin([np.asarray(q).view(X.Kept) for q in k.q], k.c)                                     # noqa: E731
    shape = lambda pts, dark, light: kept(F.bare([F.hull(pts)]).paint(lambda c, n: F.mix(dark, light, np.clip(.35 + .65 * n[:, 2], 0, 1))))      # noqa: E731
    # ---- the head: blocks with broken edges, brown and cream, no plane in the plane of another
    X.drop(b, "Head", lambda mid, col: True)                # the spiky laurel, and the round rims that the step gives every eye: here it lies between two level lids
    fresh(parts["HeadGlow"])
    lay = lambda *boxes: put("Head", kept(F.bare(boxes).paint(coat)))                                          # noqa: E731
    pale = lambda *boxes: put("Head", kept(F.bare(boxes).paint(lambda c, n: np.where((n[:, 2] < -.55)[:, None], A(CREAM, float) * .86, A(CREAM, float)))))      # noqa: E731
    lay(box(1.19, -2.62, -1.71, 4.00, 4.90), box(.86, -3.31, -1.55, 3.55, 4.91), box(.85, -3.15, -1.70, 3.38, 5.06), box(1.02, -2.68, -1.63, 4.01, 5.05), box(1.10, -3.12, -1.72, 3.53, 4.27), box(.74, -3.56, -2.9, 4.20, 4.92))             # skull
    lay(box(1.26, -2.88, -1.60, 3.64, 4.10))                                                                # cheeks
    lay(box(.73, BLUNT + .16, -3.0, 4.30, 4.56), box(.59, BLUNT, -3.0, 4.30, 4.62), box(.60, BLUNT + .16, -3.0, 4.30, 4.77), box(.735, -3.95, -3.0, 3.56, 4.31))      # muzzle
    pale(box(.74, BLUNT + .16, -3.95, 3.66, 4.30), box(.60, BLUNT + .005, -3.95, 3.66, 4.30), box(.61, BLUNT + .16, -3.80, 3.52, 3.70), box(.49, BLUNT + .32, -3.70, 3.40, 3.58))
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
    # ---- nose: one broad pad over the upper edge of the muzzle, the nostrils far apart
    y, top = BLUNT, 4.78
    pad = [(e * a * .93, y + o, top + h) for e in (-1, 1) for a, o, h in ((.46, -.05, -.17), (.58, -.05, -.30), (.52, -.06, -.46), (.22, -.06, -.60), (.60, .10, -.22), (.62, .22, -.10), (.52, .20, .04), (.34, .52, .04), (.44, -.02, -.12), (.60, .08, -.40), (.20, .03, -.62))]
    put("Head", shape(pad, A(NOSE) * .74, (158, 108, 84)))
    for e in (1, -1):                                       # large nostrils, a comma each: a soft rim and the dark in it
        o, out = A((e * .345, y - .0605, top - .335)), A((0, -1.0, 0))
        x = X.unit(np.cross((0, 0, 1.0), out))
        z = np.cross(out, x)
        t = math.radians(32 * e)
        x, z = x * math.cos(t) + z * math.sin(t), z * math.cos(t) - x * math.sin(t)
        ro = lambda k, d: X.ring_of(10, o + out * d, x, z, .080 * k, .125 * k)                                   # noqa: E731, B023
        put("HeadFace", X.rings([ro(1.0, -.03), ro(1.0, .006), ro(.88, .012)], [(48, 26, 24), (34, 16, 18)]))      # what lies on HeadFace keeps its colour: the light of the step would turn it grey
    # ---- the smile: one line, one end a little higher than the other
    a = np.linspace(-1, 1, 15)
    pts = np.c_[a * .44, 3.86 + .15 * np.abs(a) ** 2.6 + .035 * np.cos(np.clip(a * 4.2, -math.pi, math.pi)) + .025 * a * np.abs(a)]
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    k = .030 * (1 - .75 * np.abs(a) ** 5)
    put("HeadFace", X.rings([[(q[0] - d[1] * c * r, y + o, q[1] + d[0] * c * r) for c, o in ((-1, .04), (-1, -.012), (1, -.012), (1, .04))] for q, d, r in zip(pts, t, k)], [LINE]))
    for e in (1, -1):
        for x, z in ((.26, 4.07), (.37, 4.13), (.28, 4.20)):
            put("HeadFace", X.rings([[(e * x + a * r, y + o, z + c * r) for a, c in ((-1, 0), (0, -1), (1, 0), (0, 1))] for o, r in ((.03, .024), (-.008, .024))], [(150, 104, 78)]))
    # ---- eyes: a level upper lid, a clear point of light; ears
    for s, tag in ((1, "L"), (-1, "R")):
        p = parts["Lid" + tag]
        n, ring = X.unit(p.offs[0]), A([tuple(q) for q in p.verts])
        mid = (ring.min(0) + ring.max(0)) / 2
        r = X.unit(A((n[1], -n[0], 0)) * -s)                # level, to the back of the head
        r = r if r[1] > 0 else -r
        u = np.cross(n, r) * np.sign(np.cross(n, r)[2])
        w, q = np.ptp((ring - mid) @ r) / 2.88, np.ptp((ring - mid) @ u) / 3.12
        o = mid - n * ((mid - ring.mean(0)) @ n)
        at = lambda a, c, d: o + r * a * w + u * c * q + n * d * w                                               # noqa: E731, B023
        # a facet of its own for the eye on the corner of the skull; a level upper lid (its outer end a hair higher, so that
        # it looks level from the front too), a lower one
        put("Head", kept(F.bare([F.hull([at(a, c, d) for a, c, d in ((-1.95, -1.6, -.06), (-1.95, 1.6, -.06), (-1.7, -2.0, -.06), (-1.7, 1.95, -.06), (1.8, -2.0, -.06), (1.8, 1.95, -.06), (2.0, -1.6, -.06), (2.0, 1.6, -.06),
                                                                     (-1.4, -1.9, -1.8), (-1.4, 1.9, -1.8), (1.4, -1.9, -1.8), (1.4, 1.9, -1.8))])]).paint(coat)))
        put("Head", kept(F.bare([F.hull([at(a, c, -.40 + .13 * e) for e in (0, 1) for a, c in ((1.66 * math.cos(g), 1.72 * math.sin(g)) for g in np.arange(12) * math.pi / 6)])]).paint(lambda c, m: np.tile(A((46, 26, 24), float), (len(c), 1)))))
        edge, over = [(a, .70 + .075 * a) for a in (-1.80, 0, 1.80)], [(1.84 * math.cos(g), 1.92 * math.sin(g)) for g in np.radians((20, 50, 130, 160))]
        put("Head", shape([at(a, c, d) for a, c in edge + over for d in (-.2, .34)] + [at(a * .92, .96 + .075 * a, .46) for a, _ in edge], (150, 100, 62), (214, 158, 104)))
        edge, over = [(a, -1.26 - .22 * (a == 0)) for a in (-1.62, 0, 1.62)], [(1.80 * math.cos(g), -1.86 * math.sin(g)) for g in np.radians((24, 60, 120, 156))]
        put("Head", shape([at(a, c, d) for a, c in edge + over for d in (-.2, .20)], (150, 100, 62), (204, 148, 96)))
        put("Eye" + tag, X.rings([X.ring_of(6, at(-.20, .12, d), r, u, .33 * q) for d in (.24, .33)], [WHITE]))
        c, out = A((1.07 * s, -1.90, 5.12)), X.unit((.62 * s, -.78, .10))      # a small round ear that listens forward
        a, z = X.unit(np.cross((0, 0, 1.0), out)), None
        z = np.cross(out, a)
        ro = lambda k, d: X.ring_of(8, c + out * d, a, z, .25 * k, .27 * k)                                      # noqa: E731, B023
        put("Ear" + tag, X.rings([ro(.80, -.12), ro(1, -.05), ro(1, .04), ro(.84, .10)], [SHADE, TOP, TOP]), X.rings([ro(.62, .05), ro(.56, .125)], [(116, 72, 58)]))
    # ---- the white cloth with its gold border and the star, the strap of the satchel
    b.put("Body", kept(F.bare(TRUNK).paint(coat)), studs=False)
    B = type(M["LegFL"])(np.eye(3), np.zeros(3), *grid(TRUNK))
    cloth, side = drape(B, -1.0, 1.35, 2.86, 2.34, .07, WHITE, GOLD)
    strap, _ = drape(B, 1.60, 1.86, 1.75, 1.75, .05, (112, 66, 52))
    put("Body", cloth, strap)
    for s in (1, -1):
        put("Body", F.Skin([np.asarray(q).view(X.Kept) for q in F.bare([F.gem((s * (side + .07), -.02, 3.02), (s, 0, 0), 4, .44, .14, .07)]).q], [A(GOLD, float)] * 16))
    for own, x in ((lambda mid, col: mid[0] > 1.3 and mid[1] > 1.2 and mid[2] < 3.6, 1.90), (lambda mid, col: mid[0] > 1.2 and abs(mid[1] - .18) < .2 and mid[2] < 2.6, 1.74), (lambda mid, col: mid[0] < -1.2 and abs(mid[1] - .18) < .2 and mid[2] < 2.6, 1.74)):
        q = A(X.points(b, "Body", own))                     # satchel and tassels hang on the rounder barrel
        X.shift(b, "Body", own, (np.sign(q[0, 0]) * (x - np.abs(q[:, 0]).min()), 0, 0))
    # ---- the shield with the star
    p = B.face((0, 0, 2.7), (0, -1, 0))
    put("Body", X.plate((0, p[1] - .10, 3.18), (0, -1, .02), (0, 0, -1), .66, 1.36, METAL, .11, .22, False))
    own = lambda mid, col: mid[1] < -2.0                                                                        # noqa: E731
    X.shift(b, "BodyGlow", own, (0, p[1] - .17 - max(q[1] for q in X.points(b, "BodyGlow", own)), -.13))
    # ---- gold on shoulders and shins, a small white wing on each cuff
    for tag in ("FL", "FR", "HL", "HR"):
        s = 1 if tag[1] == "L" else -1
        lo, hi = M["Shin" + tag].box(.86, 1.22)
        m, w = (lo + hi) / 2, (hi - lo) / 2
        ro = lambda h, g: X.square(A((m[0], m[1], h)), *np.eye(3)[:2], w[0] + g, w[1] + g, .30)                   # noqa: E731, B023
        put("Shin" + tag, X.rings([ro(.82, -.05), ro(.82, .07), ro(.90, .13), ro(1.16, .13), ro(1.24, .07), ro(1.24, -.05)], [METAL[0], GOLD, GOLD, PALE, GOLD, GOLD], loop=True))
        for i, (long, h) in enumerate(((.62, .20), (.50, .06), (.38, -.08))):
            o, way = A((hi[0] + .16 if s > 0 else lo[0] - .16, (lo[1] + hi[1]) / 2 - .05, 1.03 + h)), X.unit((.16 * s, 1, .62 - .24 * i))
            put("Shin" + tag, blade([o + way * long * t for t in np.linspace(0, 1, 5)], [(s, 0, .1)] * 5, .12, .05, ((0, .8), (.6, 1), (1, .5)), (WHITE, WHITE)))
        if tag[0] == "F":
            put("Shin" + tag, *X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .13, 1.03), (0, -1, 0), .16, LIGHT, "gold", 8))
            L = M["Leg" + tag]
            lo, hi = L.box(1.5, 3.1)
            y_ = (lo[1] + hi[1]) / 2
            p = max((L.face((9 * s, y_ + d, z), (s, 0, 0)) for d in (-.4, 0, .4) for z in (1.75, 2.1, 2.5, 2.8)), key=lambda q: q[0] * s if abs(q[0]) < 8 else 0)      # a ray that meets nothing comes back as it was
            X.LEAN[0] = 3                                   # without rivets
            put("Leg" + tag, X.lames((p[0] + .02 * s, y_, 3.0), (s, 0, .04), (0, 0, -1), .60, .62, 3, METAL, .08, .06))
            X.LEAN[0] = 0
