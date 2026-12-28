"""FrostMammoth in the MIX look: a queen's mount with a chamfron of navy and gold on its brow, gold rings on the tusks of ice, broad anklets with stones round its pillars of legs"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.25
LEAN, COUNT, SLIM = 3, 32, {"lock": .80}
TILT = {"Head": -6, "Jaw": -6}
A = np.array
NAVY, LIGHT = ((34, 30, 98), (70, 62, 172), (255, 220, 110)), (110, 228, 255)
P, K = A((0, -2.30, 4.95)), 1.62
HIDE, TOP, DEEP = (78, 110, 190), (122, 160, 230), (40, 56, 128)
_refine = X.refine
X.refine = lambda s, unit_=1.0, most=90: _refine(s, unit_ * 1.3, most)      # noqa: E731   only the larger pieces get bevels


def hide(s):
    s.c = [F.mix(F.mix(HIDE, TOP, max(0, F.normal(q)[2]) * .9), DEEP, max(0, -F.normal(q)[2]) * .8) for q in s.q]
    return s


def at(*p):
    return F.turn((-6, 0, 0)) @ A(p, float) * K + P


def before(b):
    p = b.pet.parts["Tusks"]
    b.tusks = [v.copy() for v in p.verts], list(p.faces), list(p.cols), list(p.uvs)
    y = at(0, -.35, 0)[1]
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) < .1 and mid[1] < y)
    X.drop(b, "HeadGlow", lambda mid, col: abs(mid[0]) < .1)
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) > 1.5 and mid[2] < 5.0 and (col[0] - col[2] > 60 or col[2] - col[0] > 95))      # the old earrings
    for n in ("EarL", "EarR", "Trunk", "Trunk2", "Trunk3"):                         # thin and curved: dress() builds them of plates and blocks that lie as they run
        p = b.pet.parts[n]
        old = [i for i, u in enumerate(p.uvs) if not u]
        p.sign = [False] * len(old)
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in old])


def dress(b, M):
    line = F.curve([at(0, -.72, -.02), at(0, -1.30, -.62), at(0, -1.95, -.62), at(0, -2.32, .02), at(0, -2.20, .78), at(0, -1.98, 1.22)], 9)
    r = np.linspace(.62, .27, 10)
    for n in ("Trunk", "Trunk2", "Trunk3"):                 # its rings lay just under the blocks: every second block is a step wider instead; the rim at the tip stays
        X.drop(b, n, lambda mid, col: np.linalg.norm(mid - line[-1]) > .42)
    for i in range(9):
        a, z = line[i], line[i + 1]
        d = X.unit(z - a)
        v = np.cross(d, (1.0, 0, 0))
        b.put(("Trunk", "Trunk2", "Trunk3")[i // 3], hide(X.rings([X.square(q, A((1.0, 0, 0)), v, w * g, w * g, .28 * w) for q, w, g in ((a - d * (.08 if i else .35), r[i], .92 + .12 * (i % 2)), (z + d * .08, r[i + 1], .92 + .12 * (i % 2)))], [HIDE])), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # the ears: a flap with a rim, a darker hollow, a ring with a stone at the lobe
        pts = [(.52, .10, .46), (.86, .30, .74), (1.26, .50, .52), (1.44, .60, .06), (1.24, .56, -.44), (.92, .44, -.72), (.62, .24, -.34)]
        o = X.unit((.52, -.86, .05))                        # out of the hollow, to the front
        mid = np.mean(pts, 0)
        row = lambda k, h: [at(*((mid + (A(q) - mid) * k + o * h) * (s, 1, 1))) for q in pts]                 # noqa: E731, B023
        e = X.rings([row(.90, -.10), row(1, -.05), row(1, .05), row(.86, .09), row(.74, .05), row(.30, .02)], [HIDE])
        n = len(pts)
        e.c = [A(((60, 84, 160), HIDE, TOP, (56, 70, 146), (92, 92, 168))[i // n] if i < 5 * n else HIDE if i == 5 * n else (92, 92, 168), float) for i in range(len(e.q))]
        b.put("Ear" + tag, e, studs=False)
        q = at(.98 * s, .42, -.74)
        set_, stone = X.jewel(q - A((0, 0, .46)), (0, -1, 0), .13, LIGHT, "gold", 6, long=1.4)
        b.put("Ear" + tag, X.link(q - A((0, 0, .10)), (0, 0, 1), (0, -1, 0), .46, .40, .06, "gold"), set_, stone, studs=False)
    p = b.pet.parts["Tusks"]                                # the step takes tusks for teeth and moves them: they go back into their place
    p.verts, p.faces, p.cols, p.uvs = b.tusks
    for s in (1, -1):
        c = [at(*(A(q) * (s, 1, 1))) for q in F.curve([(.44, -.62, -.28), (.74, -.95, -.98), (1.10, -1.62, -1.42), (1.24, -2.42, -1.18), (1.00, -2.92, -.52), (.66, -2.98, .05)], 18)]
        for k, r in ((7, .335), (12, .27)):
            d = X.unit(c[k + 1] - c[k - 1])
            rows, cols = X.turned(c[k], d, [(-.15, r * .8), (-.15, r * 1.08), (-.08, r * 1.22), (.08, r * 1.22), (.15, r * 1.08), (.15, r * .8)], [X.tones("gold")[t] for t in (0, 1, 2, 1, 0, 0)], 8)
            b.put("Tusks", X.rings(rows, cols, loop=True), studs=False)
    B = M["Head"]
    front = lambda x, z: B.face(B.back((x, 0, z)), B.R @ A((0, -1.0, 0)))                                     # noqa: E731
    z1, z0 = B.into(at(0, 0, .92))[2], B.into(at(0, 0, .40))[2]
    a, z = front(0, z1), front(0, z0)
    y = min(B.into(front(x, h))[1] for x in (-.25, 0, .25) for h in np.linspace(z0, z1, 5))
    a, z = B.back((0, y - .05, z1)), B.back((0, y - .05, z0))
    out = B.R @ A((0, -1.0, 0))
    b.put("Head", X.plate(a, out, z - a, .44, float(np.linalg.norm(z - a)) + .10, NAVY, .10, .26, ridge=False), studs=False)
    for s in (1, -1):
        b.put("Head", X.plate(a + B.R[:, 0] * .62 * s - out * .10, out + B.R[:, 0] * .35 * s, (z - a) * .8 + B.R[:, 0] * .22 * s, .26, .72, NAVY, .08, .20, ridge=False), studs=False)
    set_, stone = X.jewel(a * .5 + z * .5 + out * .12, out, .22, LIGHT, "gold", 8, long=1.25)
    b.put("Head", set_, studs=False)
    b.put("HeadGlow", stone, studs=False)
    for tag in ("ShinFL", "ShinFR", "ShinHL", "ShinHR"):
        lo, hi = M[tag].box(.86, 1.20)
        b.put(tag, X.cuff((lo[0], lo[1], .84), (hi[0], hi[1], 1.24), NAVY[:2] + ((128, 122, 230),), "gold", .10, .065, buckle=False), studs=False)
        if tag[4] == "F":
            b.put(tag, *X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .14, 1.04), (0, -1, 0), .18, LIGHT, "gold", 8), studs=False)
