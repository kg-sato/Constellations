"""BeamCow in the MIX look: in front a beast of cubes, behind a machine of square shells over a core of light; a real eye on its right, a camera lens with a shutter on its left; gold rimmed
plates on shoulders and shins, a war girth with lamps, a cast bell"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", 1.0, 1.45
A = np.array
_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large pieces get lit edges: the triangles go into the new gear"""
    was, X.LEAN[0] = X.LEAN[0], max(X.LEAN[0], 3)
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine
LIGHT = (90, 255, 150)
WHITE, GREY, NAVY, DUSK, DARK = (222, 228, 246), (170, 178, 216), (48, 46, 98), (70, 64, 134), (34, 32, 62)
FIELD, GOLD = ((26, 24, 60), (66, 62, 140), (255, 208, 100)), ((168, 98, 26), (246, 184, 60), (255, 230, 136))
PLACE, LOOK = (.44, -.72, .24), (-.46, .87, -.14)
SHELLS = ((.52, 1.20, 3.32), (.98, 1.27, 3.34), (1.42, 1.29, 3.34), (1.86, 1.22, 3.32), (2.30, 1.04, 3.26))
HIND = {"HL": ((1.20, 1.72, 3.12), (1.36, 1.26, 1.90), (1.30, 2.16, 1.14), (1.32, 1.92)), "HR": ((-1.20, 1.72, 3.12), (-1.36, 1.60, 1.88), (-1.30, 2.56, 1.16), (-1.32, 2.36))}
real = X.eyes


def flat(b, part, colours):
    p, c = b.pet.parts[part], A(colours, float)
    p.cols = [tuple(c[np.argmin(np.linalg.norm(c - q, axis=1))]) if u else q for q, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)


def block(lo, hi, cut, c):
    lo, hi, c = A(lo, float), A(hi, float), A(c, float)
    m, h = (lo + hi) / 2, (hi - lo) / 2
    row = lambda e, g: X.square(m + (0, 0, e), A((1.0, 0, 0)), A((0, 1.0, 0)), h[0] - g, h[1] - g, cut * 1.4)    # noqa: E731
    return X.rings([row(-h[2], cut), row(-h[2] + cut, 0), row(h[2] - cut, 0), row(h[2], cut)], [X.lighter(c, -.20), c, X.lighter(c, .22)])


def bar(a, z, sizes, cols, flat_=1.0):
    """a square limb of blocks"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    y = X.unit(A((0, -1.0, 0)) - d * -d[1])
    x = np.cross(d, y)
    n, got = len(sizes), []
    for i, w in enumerate(sizes):
        p, q = a + (z - a) * i / n - d * .03 * (i > 0), a + (z - a) * (i + 1) / n
        row = lambda o, k: X.square(o, x, y, w * k, w * k * flat_, .30 * w)                                      # noqa: E731, B023
        c = A(cols[i % len(cols)], float)
        got.append(X.rings([row(p, .84), row(p + d * w * .2, 1), row(q - d * w * .2, 1), row(q, .84)], [X.lighter(c, .3), c, X.lighter(c, -.12)]))
    return X.join(*got)


def frame(B, c, d, half):
    """the box of the cubes round a line through c along d -> (turn, lower corner, upper corner)"""
    c, d = A(c, float), X.unit(d)
    x = X.unit(np.cross(d, (0, 0, 1.0))) if abs(d[2]) < .9 else A((1.0, 0, 0))
    R = np.stack([x, np.cross(d, x), d], 1)
    q = (B.back(B.lo + (np.argwhere(B.solid) + .5) * B.h) - c) @ R
    q = q[np.abs(q[:, 2]) < half + B.h * .45]
    return R, q.min(0) - B.h * .5, q.max(0) + B.h * .5


def eyes(b, size, pupil, fierce):
    """a real eye on its right side; on its left the lens of the mask gets a shutter and a pupil that slide to look"""
    parts = b.pet.parts
    parts["LidL"].kind = "rest"
    got = real(b, size, pupil, fierce)
    parts["LidL"].kind = "lid"
    f = b.heads[0]
    n = X.unit((.46, -.88, .05))
    c = f.at((.56, -.80, .25)) + n * .33
    r = X.unit(np.cross((0, 0, 1.0), n))
    u = np.cross(n, r)
    b.part("EyeL", "Head", "face", None, tuple(c))
    b.part("EyeLGlow", "EyeL", "glow", None, tuple(c), LIGHT)
    ro = lambda k, z, m=12: X.ring_of(m, c + n * z, r, u, k)                                                     # noqa: E731
    b.put("EyeL", X.rings([ro(.15, -.10), ro(.27, -.10), ro(.27, .02), ro(.23, .07), ro(.17, .05)], [(24, 22, 44), (74, 70, 112), (156, 152, 200), (40, 38, 66), (24, 22, 44)], loop=True), studs=False)
    b.put("EyeL", X.rings([ro(.18, -.08), ro(.18, -.01)], [(10, 16, 26)]), studs=False)
    for i in range(6):
        t = np.pi / 3 * i
        v = lambda q, w: c + (r * np.cos(t + w) + u * np.sin(t + w)) * q                                         # noqa: E731, B023
        b.put("EyeL", X.rings([[v(.18, -.5) + n * z, v(.18, .42) + n * z, v(.11, .50) + n * z] for z in (.0, .035)], [((46, 42, 76), (66, 62, 100))[i % 2]]), studs=False)
    b.put("EyeLGlow", X.rings([ro(.12, -.03, 8), ro(.12, .01, 8), ro(.09, .03, 8)], [LIGHT]), studs=False)
    b.put("EyeL", X.rings([ro(.05, .0, 6), ro(.045, .045, 6)], [(8, 26, 30)]), X.rings([X.ring_of(6, c + r * .06 + u * .07 + n * z, r, u, .028) for z in (.01, .06)], [X.WHITE]), studs=False)
    return got


def before(b):
    X.eyes = eyes
    parts, f = b.pet.parts, b.heads[0]
    for s, tag in ((1, "L"), (-1, "R")):
        k = A((s, 1, 1))
        parts["Lid" + tag].way = X.unit(-(F.turn((f.tilt, 0, 0)) @ (A(LOOK) * k))), f.at(A(PLACE) * k)
    X.drop(b, "Body", lambda mid, col: mid[1] > -2.05 and mid[1] < -1.0 and mid[2] > 4.0 and max(col) < 215 and mid[1] < f.at((0, .9, 0))[1])     # the second row of the mane, behind the ring
    X.drop(b, "Head", lambda mid, col: col[2] > col[0] * 1.4 and abs(mid[0]) < .95 and mid[2] > f.at((0, -.3, .5))[2] and mid[1] > f.at((0, -1.0, 0))[1] and not mid[0] > .5)      # the forelock: it hid the blaze and the brow
    flat(b, "Head", [DUSK, (150, 40, 90), (226, 228, 246)])
    flat(b, "Body", [WHITE, NAVY])
    for tag in ("FL", "FR"):
        flat(b, "Leg" + tag, [WHITE, NAVY])
        flat(b, "Shin" + tag, [WHITE, NAVY])
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Leg" + tag + "Glow", lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .52 and (col[0] > col[2] * 1.1 or mid[2] > 1.0))
        X.drop(b, "Glow" + tag, lambda mid, col: True)
        if "Shin" + tag + "Glow" in parts:
            X.drop(b, "Shin" + tag + "Glow", lambda mid, col: True)
    X.drop(b, "Body", lambda mid, col: -1.0 < mid[1] < .45 or mid[1] < .95 and mid[1] > 0 and mid[2] > 4.1 or abs(mid[0]) < .12 and .4 < mid[1] < 2.45 and 3.0 < mid[2] < 3.5)
    X.drop(b, "BodyGlow", lambda mid, col: mid[2] < 3.95)
    # the machine: a dark frame, a core of light, five square shells
    ex, ez = A((1.0, 0, 0)), A((0, 0, 1.0))
    box = lambda rows, cols: X.rings([X.square(A((0, y, z)), ex, ez, w, w * .92, .30 * w) for y, w, z in rows], cols)                 # noqa: E731
    b.put("Body", box([(.50, .98, 3.30), (2.10, .92, 3.30), (2.80, .56, 3.18)], [DARK]), studs=False)
    b.put("BodyGlow", box([(.80, 1.10, 3.32), (1.70, 1.10, 3.32), (2.36, .92, 3.28)], [LIGHT]), studs=False)
    for i, (y, w, z) in enumerate(SHELLS):
        c = A(NAVY if i == 1 else WHITE, float)
        b.put("Body", box([(y - .19, w * .92, z), (y - .11, w * 1.02, z), (y + .12, w * .98, z), (y + .20, w * .86, z)], [X.lighter(c, .3), c, X.lighter(c, -.22)]), studs=False)
        if i in (0, 2):
            for s in (1, -1):
                b.put("Body", X.stud((s * w * 1.0, y, z + .30), (s, 0, 0), .08, "gold", 5), studs=False)
    d, m, l = X.tones("gold")
    ring = lambda y, w, z: X.square(A((0, y, z)), ex, ez, w, w * .92, .30 * w)                                    # noqa: E731
    b.put("Body", X.rings([ring(.20, 1.10, 3.32), ring(.20, 1.24, 3.32), ring(.25, 1.32, 3.32), ring(.33, 1.32, 3.32), ring(.38, 1.24, 3.32), ring(.38, 1.10, 3.32)], [d, m, l, m, d, d], loop=True), studs=False)
    for tag, (h, k, c, foot) in HIND.items():
        h, k, c = A(h), A(k), A(c)
        s = 1 if h[0] > 0 else -1
        x, ankle = A((s, 0, 0)), A((*foot, 0.0)) + (0, .16, .66)
        for n in ("Leg", "Shin"):
            X.drop(b, n + tag, lambda mid, col: min(col) > 105 and abs(col[0] - col[2]) < 75)
        b.put("Leg" + tag, bar(h * .84 + k * .16 + x * .05, h * .12 + k * .88 + x * .04, (.46, .48, .40), [WHITE, WHITE, GREY], 1.50), studs=False)
        b.put("Shin" + tag, bar(k * .80 + c * .20, k * .14 + c * .86, (.38, .33), [WHITE, GREY], 1.18), bar(c * .74 + ankle * .26, c * .06 + ankle * .94, (.31, .34), [GREY, WHITE], 1.05), studs=False)
        p = h * .42 + k * .58 + x * .55
        b.put("Leg" + tag + "Lamp", X.beam(p + (0, .0, .24), p + (0, -.03, -.20), x, (0, 1, 0), .07, .09, LIGHT), studs=False)
    low = lambda mid, col: mid[2] < 1.75 and col[0] > col[2]                                                     # noqa: E731
    old = A(X.points(b, "Ring", low))
    b.bell = (old.min(0) + old.max(0)) / 2, old[:, 2].max()
    X.drop(b, "Ring", low)


def dress(b, M):
    def lamp(part, glow, p, out, r):
        """a round lamp in a gold ring"""
        p, out = A(p, float), X.unit(out)
        b.put(part, X.stud(p, out, r * 1.5, GOLD, 8, .25), studs=False)
        b.put(glow, X.stud(p + out * r * .25, out, r, (LIGHT, LIGHT, LIGHT), 6, .5), studs=False)
    cup, clap = X.bell((*b.bell[0][:2], b.bell[1] - .16), .47)
    clap.c = [A((96, 60, 40), float)] * len(clap.c)
    b.put("Ring", cup, clap, studs=False)
    for tag, y, z in (("FL", -1.50, 3.62), ("FR", -1.60, 3.62)):
        s = 1 if tag[1] == "L" else -1
        L, S = M["Leg" + tag], M["Shin" + tag]
        x = max(abs(L.face((0, y, z - e), (s, 0, 0))[0]) for e in (.3, .7, 1.1))
        for i in (2, 1, 0):                                 # three lames, the upper one on top
            b.put("Leg" + tag, X.plate((s * (x + .04 + .035 * (2 - i)), y, z - .42 * i), (s, 0, .14), (0, 0, -1), .52 - .05 * i, .60, FIELD, .09, .06 + .06 * i, ridge=False, rivets=False), studs=False)
        lamp("Leg" + tag, "Leg" + tag + "Glow", (s * (x + .16), y, z - .30), (s, 0, .14), .15)
        z0 = .72 if tag == "FL" else 1.12
        lo, hi = S.box(z0, z0 + .24)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], z0 - .02), (hi[0], hi[1], z0 + .20), GOLD, "gold", .06, .045, stitches=False, buckle=False, rivets=False), studs=False)
        mid, hx, hy = (lo + hi) / 2, (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2
        ro = lambda v, g: X.square(A((mid[0], mid[1], v)), A((1.0, 0, 0)), A((0, 1.0, 0)), hx + g, hy + g, .3 * min(hx, hy))           # noqa: E731, B023
        b.put("Glow" + tag, X.rings([ro(z0 + .26, -.08), ro(z0 + .26, .07), ro(z0 + .35, .07), ro(z0 + .35, -.08)], [LIGHT], loop=True), studs=False)
    B = M["Body"]                                           # the girth: night blue with gold rims, a lamp on each side
    c = A((0, -.42, 3.4))
    R, lo, hi = frame(B, c, (0, 1, 0), .24)
    s_ = X.cuff((lo[0], lo[1], -.24), (hi[0], hi[1], .24), FIELD[:2] + ((104, 98, 190),), "gold", .08, .06, stitches=False, buckle=False, rivets=False, front=(1, 0, 0))
    b.put("Body", F.Skin([(np.asarray(q) @ R.T + c).view(X.Kept) for q in s_.q], s_.c), studs=False)
    for s in (1, -1):
        lamp("Body", "BodyGlow", (s * (max(abs(lo[0]), hi[0]) + .10), c[1], 3.5), (s, 0, 0), .17)
    H, f = M["Head"], b.heads[0]
    a, z = f.at((-.12, -1.0, .47)), f.at((-.98, -.34, .70))     # the beast's own brow: a ridge of horn, as heavy as the mask on the other side
    n, w = X.unit((-.44, -.88, .10)), X.unit(z - a)
    n = X.unit(n - w * (n @ w))
    u = np.cross(n, w)
    u = u if u[2] > 0 else -u
    b.put("Head", X.beam(a, z, n, u, .24, .34, (92, 84, 164)), X.beam(a + u * .20 - n * .10, (a + z) / 2 + (z - a) * .30 + u * .22 - n * .10, n, u, .20, .24, DUSK), studs=False)
    q = lambda *p: H.into(f.at(p))                                                                               # noqa: E731
    b.put("Head", X.seat(block(q(-.50, -1.17, -.30), q(.50, -.80, .16), .10, (104, 96, 158)), H), studs=False)
