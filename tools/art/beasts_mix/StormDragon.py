"""StormDragon in the MIX look: plates of silver with gold rims down breast and throat, a collar with thorns and the stone of the storm, spiked bracers with buckles,
gold cuffs on the great horns"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, .94                      # larger sockets cut its broad snout off
LEAN, COUNT, SIZE = 3, 30, {"Head": .58}
A = np.array
HIDE, TOP, DEEP = (34, 158, 186), (92, 218, 234), (18, 58, 108)
X.refine = lambda s, unit_=1.0, most=90: s                  # noqa: E731   its sails, spines and blades are many: they keep their facets, the gear has bevels of its own
LIGHT, SILVER, NAVY = (255, 238, 104), ((92, 108, 150), (190, 204, 232), (255, 226, 130)), ((16, 40, 88), (30, 78, 140), (92, 170, 220))


def hide(s):
    s.c = [F.mix(F.mix(HIDE, TOP, max(0, F.normal(q)[2]) * .7), DEEP, max(0, -F.normal(q)[2]) * .7) for q in s.q]
    return s


def snout(b, B):
    """the upper jaw in four steps, when the sockets of the eyes have cut the cubes of it off"""
    g = B.snout
    c = B.lo + 0
    i = np.floor((A(((g["x0"] + g["x1"]) / 2, (g["y0"] + g["y1"]) / 2, (g["z0"] + g["z1"]) / 2)) - c) / B.h).astype(int)
    if (i >= 0).all() and (i < B.solid.shape).all() and B.solid[tuple(i)]:
        return
    mid, long = (g["x0"] + g["x1"]) / 2, g["y1"] + .5 - g["y0"]
    w0, w1, z1 = (g["x1"] - g["x0"]) / 2, max(g["x1"] - g["x0"], g["wide"]) / 2, max(g["z1"], g["top"])
    for k in range(4):
        a, z = g["y0"] + long * k / 4, g["y0"] + long * (k + 1) / 4 + .04
        w, top = w0 + (w1 - w0) * k / 3 + .03 * k, g["z1"] + (z1 - g["z1"]) * k / 3 + .04 * k
        h = (top - g["z0"]) / 2
        sec = lambda y, q=1.0: X.square(A((mid, y, g["z0"] + h)), A((1.0, 0, 0)), A((0, 0, 1.0)), w * q, h * q, .22 * h)      # noqa: E731, B023
        b.put("Head", X.seat(hide(X.rings([sec(a, .93), sec(a + .05), sec(z)], [HIDE])), B), studs=False)
        if k:
            b.put("Head", X.seat(hide(X.rings([X.square(A((mid, y, top)), A((1.0, 0, 0)), A((0, 0, 1.0)), w * .36, .09, .03) for y in (a - .05, z)], [HIDE])), B), studs=False)


def before(b):
    p = b.pet.parts["HeadFace"]                             # every second of the small upper teeth
    v = A([tuple(q) for q in p.verts])
    g = X.groups_of(p.faces)
    size = [np.ptp(v[sorted({j for i in q for j in p.faces[i]})], 0).max() for q in g]
    gone = {i for k, (q, z) in enumerate(zip(g, size)) if z < .6 * max(size) and k % 2 for i in q}
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [q for i, q in enumerate(getattr(p, k)) if i not in gone])
    for n in ("WingL", "WingR"):                            # the arms of the wings: dress() builds them of blocks
        p = b.pet.parts[n]
        old = [i for i, u in enumerate(p.uvs) if not u]
        p.sign = [False] * len(old)
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in old])
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .06 and mid[2] < 3.0 and mid[1] < -1.0)
    X.drop(b, "Neck", lambda mid, col: abs(mid[0]) < .06)


def dress(b, M):
    for n, by in (("LegFL", (.012, .015, .010)), ("LegFR", (-.012, .015, .010))):      # a hair aside: some of its faces lay in one plane with those of its neighbour
        for v in b.pet.parts[n].verts:
            v.x, v.y, v.z = v.x + by[0], v.y + by[1], v.z + by[2]
    B, N = M["Body"], M["Neck"]
    if M["Head"].snout:
        snout(b, M["Head"])
        g = M["Head"].snout
        wide = g["x1"] - g["x0"]
        for s in (1, -1):
            b.put("Head", X.seat(X.hole(((g["x0"] + g["x1"]) / 2 + .28 * wide * s, g["y0"], g["z0"] + .60 * (g["z1"] - g["z0"])), (.12 * s, -1, 0), .080 * wide, TOP, 30 * s), M["Head"]), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        c = F.curve([(.45, -.60, 2.95), (1.25, .05, 3.95), (1.95, .55, 4.65), (2.45, -.15, 5.5), (2.95, -.95, 6.25)], 8)
        r = (.47, .45, .42, .38, .36, .33, .31, .30)
        for k, (a, z) in enumerate(zip(c, c[1:])):
            d = X.unit(z - a)
            u = X.unit(np.cross(d, (0, 1, 0)))
            v, w = np.cross(d, u), r[k] * (1.0 if k % 2 == 0 else .90)
            q = hide(X.rings([X.square(p, u, v, w, w, .28 * w) for p in (a - d * .08, z + d * .08)], [HIDE]))
            b.put("Wing" + tag, q if s > 0 else X.mirror(q), studs=False)
    for z, w in ((1.98, .62), (2.44, .74)):                 # the breast, from below
        y = min(B.face((e * w * .6, 0, z + g), (0, -1, 0))[1] for e in (-1, 0, 1) for g in (-.3, 0, .2))
        b.put("Body", X.plate((0, y - .04, z + .30), (0, -1, -.12), (0, 0, -1), w, .72, SILVER, .10, .14), studs=False)
    for y, w in ((-1.10, .72),):                 # and the belly, that one sees when it flies
        z = min(B.face((e * w * .6, y + g, 0), (0, 0, -1))[2] for e in (-1, 0, 1) for g in (-.2, .2))
        b.put("Body", X.plate((0, y - .32, z - .03), (0, 0, -1), (0, 1, 0), w, .66, SILVER, .08, .10, ridge=False, rivets=False), studs=False)
    line = F.curve([(0, -1.7, 3.0), (0, -2.5, 3.42), (0, -3.25, 3.62), (0, -3.95, 3.50)], 5)
    for k, w in ((1, .60), (3, .52)):   # the throat, from the breast to the jaw
        z = min(N.face((e * w * .6, line[k][1] + g, 0), (0, 0, -1))[2] for e in (-1, 0, 1) for g in (-.2, .2))
        b.put("Neck", X.plate((0, line[k][1] - .34, z - .03 - .012 * k), (0, -.12, -1), (0, 1, -.1), w, .66, SILVER, .08, .10, ridge=False, rivets=False), studs=False)
    # the collar: a band round the thick neck with thorns, the stone of the storm in front of the breast
    p, d = (line[1] + line[2]) / 2, X.unit(line[2] - line[1])
    x = A((1.0, 0, 0))
    u = np.cross(d, x)
    u = u if u[2] > 0 else -u
    lo, hi = N.box(0, 9, lambda q: np.abs(q[:, 1] - p[1]) < .22)
    p = A((0, p[1], (lo[2] + hi[2]) / 2))
    hx, hz = (hi[0] - lo[0]) / 2 + .03, (hi[2] - lo[2]) / 2 + .03
    y = A((0, 1.0, 0))
    z_ = A((0, 0, 1.0))
    sq = lambda t, k: X.square(p + y * .22 * t, x, z_, hx + k, hz + k, .34 * hx)                               # noqa: E731
    gold = X.tones("gold")
    navy = X.tones(NAVY)
    b.put("Neck", X.rings([sq(-1, -.05), sq(-1, .13), sq(-.62, .17), sq(-.55, .10), sq(.55, .10), sq(.62, .17), sq(1, .13), sq(1, -.05)], [gold[0], gold[2], gold[1], navy[1], gold[1], gold[2], gold[0], gold[0]], loop=True), studs=False)
    for a in (-90, -48, 0, 48, 90):
        o = A((np.sin(np.radians(a)), 0, np.cos(np.radians(a))))
        q = p + A((np.clip(o[0] * 1.5, -1, 1) * hx, 0, np.clip(o[2] * 1.5, -1, 1) * hz)) + o * .06
        b.put("Neck", X.stud(q, o, .15, "gold", 8, .4), X.claw([q, q + o * .30, q + o * .56 + (0, .12, 0)], .11, (220, 228, 244)), studs=False)
    for tag in ("ShinFL", "ShinFR", "ShinHL", "ShinHR"):
        front = tag[4] == "F"
        z0, z1 = (.86, 1.16) if front else (.62, .88)
        lo, hi = M[tag].box(z0, z1)
        b.put(tag, X.cuff((lo[0], lo[1], z0), (hi[0], hi[1], z1), NAVY, "gold", .10, .055, buckle=front, stitches=False, rivets=False), studs=False)
        if front:
            s = 1 if tag[-1] == "L" else -1
            e = A((hi[0] + .08 if s > 0 else lo[0] - .08, 0, (z0 + z1) / 2))
            for t in (.30, .70):
                q = e + (0, lo[1] + (hi[1] - lo[1]) * t, 0)
                b.put(tag, X.claw([q, q + (.22 * s, 0, .05), q + (.40 * s, 0, .20)], .10, (220, 228, 244)), studs=False)
