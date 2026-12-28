"""AngelCapybara in the MIX look: the same calm, broad animal. Large warm brown eyes with a kind lid, a broad flat nose, its quiet smile drawn as one fine line;
a breastplate with the star, shoulder plates that overlap, cream cuffs with gold rims, a strap that holds its satchel. The wings are built lean and get their gold tips
here, so that the face can have every detail. The fur of the carved one is left out: on cubes it looked like bricks"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 0, 1.25
TILT = {"Head": 2}
BARE = ("Head",)
LEAN, COUNT = 3, 34
A = np.array
P, K = A((0, -2.42, 4.18)), 1.52                            # the place and the size of its head in the builder
at = lambda *p: F.turn((2, 0, 0)) @ A(p, float) * K + P                                                         # noqa: E731
DARK, CREAM, COAT = (92, 54, 44), (246, 220, 180), (188, 126, 78)
CLOTH, LIGHT = ((226, 190, 140), (255, 240, 206), (255, 250, 232)), (255, 226, 130)
GOLD, PALE = (255, 204, 70), (255, 230, 134)
gilt = lambda col: col[2] < .33 * col[0]                                                                        # noqa: E731


def before(b):
    X.LEAN[0] = 0                                           # from here on in full detail: only the feathers of the builder are lean
    parts = b.pet.parts
    p = parts["HeadFace"]
    p.verts, p.faces, p.cols, p.uvs, p.sign, p.seen = [], [], [], [], [], {}
    b.part("HeadGlow", "Head", "glow", None, None, (122, 72, 38))
    p = parts["Head"]
    for i, f in enumerate(p.faces):                         # the painted nose, smile and sockets
        if p.uvs[i] and max(p.cols[i]) < 90:
            q = (np.mean([tuple(p.verts[j]) for j in f], 0) - P) @ F.turn((2, 0, 0)) / K
            p.cols[i] = CREAM if q[1] < -1.0 and q[2] < .12 else COAT
    X.drop(b, "Head", lambda mid, col: not gilt(col))
    X.drop(b, "Body", lambda mid, col: mid[1] > 1.2 and abs(mid[0]) < 1.45 or mid[1] < -1.6)
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: gilt(col) and mid[2] > .6)


def tips(p, root):
    """the outer half of every long feather turns gold"""
    v = A([tuple(q) for q in p.verts])
    for g in X.groups_of(p.faces):
        w = v[sorted({j for i in g for j in p.faces[i]})]
        far = np.linalg.norm(w - root, axis=1)
        a, z = w[far.argmin()], w[far.argmax()]
        long = np.linalg.norm(z - a)
        if long < 1.45 or np.mean([p.cols[i] for i in g], 0)[2] < 150:
            continue
        for i in g:
            t = ((v[list(p.faces[i])] - a) @ (z - a) / long ** 2)
            if t.min() > .30:
                n = np.cross(v[p.faces[i][1]] - v[p.faces[i][0]], v[p.faces[i][2]] - v[p.faces[i][0]])
                p.cols[i] = tuple(F.mix(GOLD, PALE, float(np.clip(n[2] / max(np.linalg.norm(n), 1e-9), 0, 1))))


def dress(b, M):
    parts = b.pet.parts
    for s, tag in ((1, "L"), (-1, "R")):
        tips(parts["Wing" + tag], A((1.0 * s, -.35, 3.95)))
    # ---- the face: a flat broad nose with two slanting nostrils, a smile
    B = M["Head"]
    front = lambda x, z: B.into(B.face(at(x, -1.2, z), B.R @ A((0, -1.0, 0))))                                   # noqa: E731
    top, y = B.into(at(0, 0, .30))[2], min(front(x, .2)[1] for x in (-.2, 0, .2))
    pts = [(e * w, y + o, top - z) for e in (-1, 1) for w, o, z in ((.30, -.10, -.02), (.50, -.10, .16), (.46, -.12, .30), (.16, -.14, .44), (.34, .10, -.02), (.54, .12, .18), (.18, .12, .46), (.26, -.20, .10), (.24, -.20, .28))]
    b.put("Head", X.seat(X.refine(F.bare([F.hull(pts)]).paint(lambda c, n: F.mix(A(DARK, float) * .75, (150, 100, 80), np.clip(.35 + .65 * n[:, 2], 0, 1))), 1.2), B), studs=False)
    for e in (1, -1):
        b.put("Head", X.seat(X.hole((e * .29, y - .17, top - .19), (e * .35, -1, .05), .062, (110, 68, 56), 34 * e), B), studs=False)
    line = [(0, .04), (0, -.09), (.13, -.145), (.27, -.135), (.37, -.07)]
    for s in (1, -1):
        for i, (p0, p1) in enumerate(zip(line, line[1:])):
            if i or s > 0:
                g0, g1 = front(p0[0] * s, p0[1]), front(p1[0] * s, p1[1])
                y_ = min(g0[1], g1[1]) - .005
                b.put("Head", X.seat(X.beam((g0[0], y_, g0[2]), (g1[0], y_, g1[2]), (0, -1, 0), np.cross((0, -1.0, 0), X.unit((g1[0] - g0[0], 0, g1[2] - g0[2]))), .035, .062, DARK), B), studs=False)
    for tag in "LR":                                        # heavy upper lids, lower to the outside: calm, not fierce. The closed lid says where the eye is
        p = parts["Lid" + tag]
        n, ring = X.unit(p.offs[0]), A([tuple(q) for q in p.verts])
        mid = (ring.min(0) + ring.max(0)) / 2
        r = X.unit(np.cross(n, (0, 0, 1.0)))
        r = r if r[1] > 0 else -r                           # to the back of the head
        u = np.cross(n, r) * np.sign(np.cross(n, r)[2])
        x, y = (ring - mid) @ r, (ring - mid) @ u
        w, q = np.ptp(x) / 2.88, np.ptp(y) / 3.12           # half the eye, as eyes() counts it
        flat = lambda a, c, d: mid + r * a + u * c + n * (d * w - (mid - ring.mean(0)) @ n)                      # noqa: E731, B023
        edge = [(a * w, (.62 - .11 * a) * q) for a in np.linspace(-1.62, 1.62, 5)]
        top = [(1.68 * w * np.cos(t), 1.85 * q * np.sin(t)) for t in np.radians((28, 55, 90, 125, 152))]
        pts = [flat(a, c, d) for a, c in edge + top for d in (-.1, .36)] + [flat(a * .8, c + .22 * q, .56) for a, c in edge[1:-1]]
        b.put("Head", X.refine(F.bare([F.hull(pts)]).paint(lambda c, m: F.mix((146, 92, 56), (214, 154, 100), np.clip(.3 + .7 * m[:, 2], 0, 1))), .7), studs=False)
    # ---- the breastplate with its star, the strap of the satchel
    B = M["Body"]
    p = B.face((0, 0, 2.9), (0, -1, 0))
    b.put("Body", X.plate((0, p[1] - .11, 3.46), (0, -1, .04), (0, 0, -1), .70, 1.45, "gold", .12, .22, False), studs=False)
    own = lambda mid, col: mid[1] < -2.0                                                                        # noqa: E731
    X.shift(b, "BodyGlow", own, (0, B.face((0, 0, 2.82), (0, -1, 0))[1] - .22 - max(q[1] for q in X.points(b, "BodyGlow", own)), 0))
    lo, hi = B.box(-9, 9, lambda q: (q[:, 1] > 1.56) & (q[:, 1] < 1.90))
    s = X.cuff((lo[0], -hi[2], 1.60), (hi[0], -lo[2], 1.86), "leather", "leather", .05, .035, stitches=False, buckle=False, rivets=False)
    b.put("Body", F.Skin([np.c_[q[:, 0], q[:, 2], -q[:, 1]].view(X.Kept) for q in s.q], s.c), studs=False)
    # ---- shoulders and cuffs
    for tag in ("FL", "FR", "HL", "HR"):
        s = 1 if tag[1] == "L" else -1
        lo, hi = M["Shin" + tag].box(.92, 1.30)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .90), (hi[0], hi[1], 1.32), CLOTH, "gold", .12, .035, stitches=False, buckle=False, rivets=False), studs=False)
        if tag[0] == "F":
            set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .14, 1.11), (0, -1, 0), .17, LIGHT, "gold", 8)
            b.put("Shin" + tag, set_, stone, studs=False)
            L = M["Leg" + tag]
            lo, hi = L.box(1.6, 3.0)
            y = (lo[1] + hi[1]) / 2
            p = max((L.face((9 * s, y + d, z), (s, 0, 0)) for d in (-.4, 0, .4) for z in (1.75, 2.1, 2.5, 2.8)), key=lambda q: q[0] * s if abs(q[0]) < 8 else 0)      # a ray that meets nothing comes back as it was
            X.LEAN[0] = 3                                   # without rivets
            b.put("Leg" + tag, X.lames((p[0] + .06 * s, y, 3.02), (s, 0, .10), (0, 0, -1), .62, .66, 3, "gold", .10), studs=False)
            X.LEAN[0] = 0
