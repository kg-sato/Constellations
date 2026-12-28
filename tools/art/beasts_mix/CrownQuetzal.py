"""CrownQuetzal in the MIX look: a back of jade cubes under rows of cut feathers with a rim, a wheel of broad plumes with an eye of light each, bands of gold with a
stone of jade round its coils"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
TILT = {"Head": 12, "Jaw": 42}
LEAN, COUNT = 3, 35
A = np.array
LIGHT = (255, 210, 84)
JADE, FOREST = (22, 168, 108), (8, 104, 80)
SCALE = (((8, 92, 76), (22, 176, 112), (170, 250, 204)), ((8, 74, 70), (12, 140, 98), (126, 230, 178)))
PLUME = (((8, 58, 58), (14, 128, 92), (112, 232, 170)), ((8, 46, 52), (10, 104, 82), (70, 200, 140)))
SUNNY = (((186, 70, 30), (244, 140, 46), (255, 226, 130)), ((160, 50, 30), (228, 104, 38), (255, 196, 96)))
POINTS = [(0, -1.75, 9.05), (0, -1.45, 8.35), (0, -.70, 7.45), (0, .35, 6.75), (-.10, 1.35, 6.05), (-.05, 2.15, 5.15), (.75, 2.15, 4.10), (1.85, 1.05, 3.40), (1.85, -.55, 2.75), (.45, -1.45, 2.10), (-1.15, -.95, 1.55),
          (-1.95, .45, 1.25), (-1.45, 1.95, 1.20), (-.10, 2.75, 1.45), (1.30, 2.90, 1.95)]
PARTS = (("Neck", 0, 7), ("Body", 7, 15), ("Tail", 15, 22), ("Tail2", 22, 30), ("Tail3", 30, 37), ("Tail4", 37, 42))


def spine():
    """the builder's own line: (places, direction, where the back looks, side, thickness)"""
    line = F.curve(POINTS, 42)
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    tn = np.linspace(0, 1, 43)
    w = np.interp(tn, [.26, .46], [0, 1])[:, None]
    back = A((0, 1, .1)) * (1 - w) + (A((0, 0, 1.0)) + (line - (0, .6, 0)) * (.22, .22, 0)) * w
    back -= t * np.sum(back * t, axis=1, keepdims=True)
    back /= np.linalg.norm(back, axis=1, keepdims=True)
    return line, t, back, np.cross(t, back), np.interp(tn, [0, .10, .24, .36, .55, .80, 1], [.58, .60, .92, .84, .74, .52, .20])


def before(b):
    line, *_ = spine()
    for part, _, _ in PARTS:
        X.drop(b, part, lambda mid, col: col[1] > col[0] * 1.15 and not (part == "Body" and mid[1] < -.2))      # noqa: B023  the feathers of its back
    for part, i in (("Tail2", 25), ("Tail3", 33)):          # the thin rings sank into the cubes
        X.drop(b, part, lambda mid, col: col[0] > col[2] * 1.5 and np.linalg.norm(mid - line[i]) < .30)       # noqa: B023
    X.drop(b, "Ruff", lambda mid, col: True)
    X.drop(b, "RuffGlow", lambda mid, col: True)


def plume(at, out, way, long, wide, tones, thick=.07):
    """a broad feather: narrow at its root, a round end, a rim, a groove and a rib"""
    d, m, l = X.tones(tones)
    w = X.unit(way)
    o = X.unit(A(out, float) - w * (A(out, float) @ w))
    x = np.cross(w, o)
    line = A([(-.30, 0), (.30, 0), (.62, .40), (1.0, .74), (.70, .93), (0, 1.0), (-.70, .93), (-1.0, .74), (-.62, .40)])
    mid = A((0, .62))
    row = lambda k, z: [A(at, float) + x * p[0] * wide + w * p[1] * long + o * z * thick for p in mid + (line - mid) * A((k, 1 - (1 - k) * .5))]      # noqa: E731
    return X.rings([row(1, -.7), row(.94, .8), row(.70, .35), row(.20, 1.2)], [l, m, F.mix(m, d, .35)])


def dress(b, M):
    from beasts import _s7_face as E
    line, t, back, side, fat = spine()
    for part, a, z in PARTS:                                # the back is green, the belly stays ivory
        p = b.pet.parts[part]
        v = A([tuple(q) for q in p.verts])
        for i, f in enumerate(p.faces):
            c = p.cols[i]
            if min(c) < 110:
                continue
            n, m = F.normal(v[list(f)]), v[list(f)].mean(0)
            k = a + int(np.argmin(np.linalg.norm(line[a:z + 1] - m, axis=1)))
            h = (m - line[k]) @ back[k]
            if h > -.18 * fat[k] and n @ back[k] > -.5:
                p.cols[i] = tuple(X.lighter(JADE if h > .45 * fat[k] else FOREST, .10 * n[2]))
        for i in range(max(a, 1), z):
            for e in (0,) if i % 2 or part in ("Tail3", "Tail4") else (-.62, .62):
                o = X.unit(back[i] * np.cos(e * 1.25) + side[i] * np.sin(e * 1.25))
                k = fat[i] / .8
                b.put(part, X.scale(line[i] + o * fat[i] * 1.12, o - t[i] * .22, t[i], 1.02 * k + .16, .36 * k + .05, SCALE[i % 2], .09), studs=False)
    for i, part in ((25, "Tail2"), (33, "Tail3")):
        d, m, l = X.tones("gold")
        r = fat[i] * 1.24
        b.put(part, X.rings(*X.turned(line[i], t[i], [(-.20, r * .7), (-.20, r * 1.04), (-.13, r * 1.12), (-.07, r), (.07, r), (.13, r * 1.12), (.20, r * 1.04), (.20, r * .7)], [d, l, m, d, m, l, m, d], 8), loop=True), studs=False)
        if part == "Tail2":                                 # the one that is seen from the front carries a stone
            set_, stone = X.jewel(line[i] + back[i] * r * 1.0, back[i], .17, (60, 226, 160), "gold", 8, t[i])
            b.put(part, set_, stone, studs=False)
    f = E.Frame((0, -1.95, 9.25), 1.62, (12, 0, 0))
    B, p = M["Head"], b.pet.parts["Head"]                   # its brow and the bridge are jade, only the snout is ivory
    v = B.into([tuple(q) for q in p.verts])
    top = max(r[:, 2].max() for r, _, _ in B.eyes) - 1.5 * B.h
    for i, g in enumerate(p.faces):
        m = v[list(g)].mean(0)
        if min(p.cols[i]) > 120 and m[2] > top:
            p.cols[i] = tuple(X.lighter(JADE, .12 * F.normal(v[list(g)])[2]))
    g = B.snout
    if g:
        w, t = g["x1"] - g["x0"], g["z1"] - g["z0"]
        for e in (1, -1):                                   # nostrils on the front of the snout
            b.put("Head", X.seat(X.hole(((g["x0"] + g["x1"]) / 2 + .26 * w * e, g["y0"], g["z1"] - .42 * t), (0, -1, 0), .13 * w, (196, 214, 206), 24 * e), B), studs=False)
    curl = [[(-.13, -1.40, .24), (.13, -1.40, .24), (-.13, -1.66, .22), (.13, -1.66, .22), (-.12, -1.44, .44), (.12, -1.44, .44), (-.12, -1.72, .42), (.12, -1.72, .42)],
            [(-.10, -1.50, .42), (.10, -1.50, .42), (-.10, -1.72, .40), (.10, -1.72, .40), (-.08, -1.60, .62), (.08, -1.60, .62), (-.08, -1.80, .58), (.08, -1.80, .58)],
            [(-.06, -1.63, .60), (.06, -1.63, .60), (-.06, -1.79, .57), (.06, -1.79, .57), (-.03, -1.80, .80), (.03, -1.80, .80), (0, -1.90, .74)]]
    for i, c in enumerate(curl):                            # the nose turns up in three blocks, as on the old temples
        b.put("Head", F.bare(f(F.hull(c))).paint(lambda q, n: np.tile(X.lighter((22, 176, 112), .18 * i), (len(q), 1))), studs=False)        # noqa: B023
    ax, o = f.to((0, -1, -.05)), f.at((0, .30, .10))
    zz = X.unit(A((0, 0, 1.0)) - ax * ax[2])
    xx = np.cross(zz, ax)
    for n, r0, long, wide, cols, tilt, y, eye in ((15, .50, 2.80, .46, PLUME, .42, .16, True), (13, .56, 1.62, .36, SUNNY, .20, .0, False)):
        for i in range(n):
            a = 2 * np.pi * (i + (0 if eye else .5)) / n
            d = xx * np.sin(a) + zz * np.cos(a)
            ln = long * (1.0 if i % 2 == 0 else .84) * (1 if d[2] > -.5 else .82)
            root, way = o + d * r0 - ax * (y + .05 * (i % 2)), X.unit(d - ax * tilt)
            b.put("Ruff", plume(root, ax, way, ln, wide, cols[i % 2]), studs=False)
            if eye:                                         # an eye of light on each long plume
                up = X.unit(ax - way * (ax @ way))
                b.put("RuffGlow", F.bare([F.gem(root + way * ln * .74 + up * .06, up, 2, .24, .13, .10, -np.degrees(a))]), studs=False)
