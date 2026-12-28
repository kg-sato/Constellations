"""CircuitCobra in the MIX look: coils and tail of blocks that follow each other like links, a strip of light and chips on their outer side, steel plates that overlap down the throat,
a clean hood behind the conductor paths, a calm violet hide"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.2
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
HIDE, TOP, DEEP = (72, 58, 148), (100, 82, 194), (34, 26, 78)
STEEL, CHIP = ((116, 108, 176), (196, 190, 236), (246, 244, 255)), ((24, 18, 50), (58, 48, 104), (120, 106, 190))
PLACE, LOOK = (.50, -.74, .16), (-.58, .78, -.14)
neck = F.curve([(0, 1.30, 3.40), (0, 1.14, 4.30), (0, .72, 5.30), (0, .08, 6.20), (0, -.62, 6.95)], 9)
turns = np.radians(np.linspace(-60, 960, 42))
t = np.linspace(0, 1020 / 360, 42)
rad, up = np.where(t < 2.25, 3.15 - .86 * t, np.interp(t, [2.25, 2.84], [1.215, .10])), .70 + .70 * np.clip(t - .45, 0, 1.9)
coil = np.c_[np.cos(turns) * rad, 1.30 + np.sin(turns) * rad, up]
tail = F.curve([coil[1], coil[0], (.45, -2.26, .60), (-1.10, -2.62, .54), (-2.55, -2.36, .62), (-3.30, -2.00, 1.24), (-3.52, -1.84, 2.02)], 9)
thick = np.interp(t, [0, .3, 1, 2.9], [.62, .74, .78, .70])
of = lambda i: "Coil3" if i < 14 else "Coil2" if i < 28 else "Coil"                                             # noqa: E731


def flat(b, part, colours):
    p, c = b.pet.parts[part], A(colours, float)
    p.cols = [tuple(c[np.argmin(np.linalg.norm(c - q, axis=1))]) if u else q for q, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)


def wipe(b, part):
    p = b.pet.parts[part]
    p.verts, p.faces, p.cols, p.uvs, p.seen, p.sign = [], [], [], [], {}, []


def link(o, z, r0, r1, out, col):
    """one block of the snake between two places, with broken ends"""
    d = z - o
    w = X.unit(d)
    out = X.unit(out - w * (out @ w))
    up_ = np.cross(w, out)
    sq = lambda e, r: [e + out * x * r + up_ * y * r * .94 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]       # noqa: E731
    return X.rings([sq(o - d * .16, r0 * .84), sq(o + d * .02, r0), sq(z - d * .06, r1), sq(z + d * .12, r1 * .84)], [X.lighter(col, .22), col, X.lighter(col, .12)]), w, out, up_


def hood(b, s, tag):
    """the board of the hood without its cuts, the paths of light lie on it; its chip in the fine cut"""
    from beasts import _insect as I
    k = A((s, 1, 1))
    X.drop(b, "Hood" + tag, lambda mid, col: col[0] < 112)
    n9 = F.curve([(0, 1.30, 3.40), (0, 1.14, 4.30), (0, .72, 5.30), (0, .08, 6.20), (0, -.62, 6.95)], 9)
    z = A([3.10, 4.00, 5.00, 6.00, 7.00, 7.90, 8.50])
    wide = A([.12, 2.00, 3.60, 4.60, 4.60, 3.40, 1.10])
    y = np.interp(z, n9[:, 2], n9[:, 1]) + A([0, 0, .05, .15, .45, .95, 1.35])
    grid = A([[(.16 + (wide[i] - .16) * u, y[i] - .12 - .56 * u ** 2 * wide[i] / 2.6 + .10 * u, z[i] + .20 * u * (wide[i] / 2.6)) for u in np.linspace(0, 1, 6)] for i in range(7)])
    board = F.bare([I.sheet(grid, .13)])
    board.paint(lambda c, n: np.where((n[:, 1] < .1)[:, None], F.mix((20, 100, 96), (34, 154, 132), np.clip((c[:, 2] - 3.4) / 6, 0, 1)), np.tile(A(HIDE, float), (len(c), 1))))
    mid = (2.55, 5.95)
    near = sorted((q for q in board.q if F.normal(q)[1] < -.2), key=lambda q: np.hypot(*(q.mean(0)[[0, 2]] - mid)))[:8]
    out = X.unit(sum(F.normal(q) for q in near))
    c = near[0].mean(0)
    o = A((mid[0], 0, mid[1]), float)
    o[1] = c[1] - ((o - c)[[0, 2]] @ out[[0, 2]]) / out[1]
    skin = F.Skin([q.view(X.Kept) for q in board.q], board.c)
    b.put("Hood" + tag, skin if s > 0 else X.mirror(skin), studs=False)
    o, out = (o + out * .04) * k, out * k
    d, m, l = X.tones(CHIP)
    rows, cols = X.turned(o, out, [(-.06, .60), (-.06, .74), (.10, .74), (.17, .66), (.12, .60)], [d, m, l, m, d], 8)
    b.put("Hood" + tag, X.rings(rows, cols, loop=True), X.rings([X.ring_of(8, o + out * e, *[(v, np.cross(out, v)) for v in [X.unit(np.cross(out, (0, 0, 1.0)))]][0], .62) for e in (-.05, .07)], [d * .7]), studs=False)
    side = X.unit(np.cross((0, 0, 1.0), out))
    for i in range(8):
        a = np.pi / 4 * (i + .5)
        w = side * np.cos(a) + np.cross(out, side) * np.sin(a)
        b.put("Hood" + tag, X.beam(o + w * .70 + out * .02, o + w * .98 + out * .02, out, np.cross(out, w), .07, .14, STEEL[1]), studs=False)


def before(b):
    f = b.heads[0]
    for s, tag in ((1, "L"), (-1, "R")):                    # how one looks into the eyes
        k = A((s, 1, 1))
        b.pet.parts["Lid" + tag].way = X.unit(-(F.turn((f.tilt, 0, 0)) @ (A(LOOK) * k))), f.at(A(PLACE) * k)
        hood(b, s, tag)
    for n in ("Coil", "Coil2", "Coil3"):
        wipe(b, n)
        wipe(b, n + "Glow")
    for n in ("Body", "Neck"):
        flat(b, n, [HIDE])
    flat(b, "Head", [HIDE, TOP, (150, 30, 120)])
    top = f.at((0, -.2, .40))[2]
    X.drop(b, "HeadGlow", lambda mid, col: abs(mid[0]) < .75 and mid[2] > top and mid[1] > f.at((0, -.62, 0))[1] and mid[2] < f.at((0, -.2, .64))[2])      # the cut paths on its skull: two bars follow
    p = b.pet.parts["Head"]                                 # the colour of the mouth stays inside
    front = min(v[1] for v in p.verts)
    p.cols = [HIDE if u and c[0] > 130 and np.mean([p.verts[i][1] for i in g]) < front + .9 else c for c, u, g in zip(p.cols, p.uvs, p.faces)]
    X.drop(b, "Neck", lambda mid, col: min(col) > 120)      # the old plates of the throat
    mid = A((0, 1.30, 0))
    for i in range(41):                                     # the coils, link by link
        n = of(i)
        o, z = coil[i], coil[i + 1]
        way = ((o + z) / 2 - mid) * (1, 1, 0)
        r0, r1 = thick[i] * .93, thick[i + 1] * .93
        s_, w, out, up_ = link(o, z, r0, r1, way, A((HIDE, TOP)[i % 2], float) if i % 4 != 3 else A(DEEP, float) * 1.35)
        b.put(n, s_, studs=False)
        c, r = (o + z) / 2, (r0 + r1) / 2
        ln = np.linalg.norm(z - o) * .5
        if i % 4 == 3:                                      # a chip with four pins
            set_, stone = X.jewel(c + out * (r + .02) + up_ * .14 * np.sign(up_[2]), out, .22, ((176, 108, 255), LIGHT)[i // 4 % 2], CHIP, 4, up=up_)
            b.put(n, set_, studs=False)
            b.put(n + ("Glow" if i // 4 % 2 else ""), stone, studs=False)
        else:                                               # a strip of light, high and low by turns
            h = up_ * (.20 if i % 4 != 1 else -.12) * np.sign(up_[2])
            m = c + out * r + h
            b.put(n + "Glow", X.rings([[m + w * ln * k * x + up_ * .06 * k * y + out * e for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, k in ((-.05, 1), (.055, .9))], [LIGHT]), studs=False)
    p = b.pet.parts["Tail"]
    on = [i for i, u in enumerate(p.uvs) if not u]          # the plug and its rings stay
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in on])
    p.sign = [False] * len(on)
    r = np.linspace(.62, .27, 10)
    for i in range(9):
        b.put("Tail", link(tail[i], tail[i + 1], r[i], r[i + 1], A((0, 0, 1.0)) if i < 6 else A((0, -1.0, .2)), A((HIDE, TOP)[i % 2], float))[0], studs=False)


def dress(b, M):
    H, f = M["Head"], b.heads[0]
    for s in (1, -1):
        a, z = (H.into(H.face(f.at((.26 * s, y, .6)), H.R[:, 2])) for y in (-.34, .06))
        v = min(a[2], z[2])
        b.put("HeadGlow", X.seat(X.beam((a[0], a[1], v), (z[0], z[1], v), (0, 0, 1), (1, 0, 0), .06, .10, LIGHT), H), studs=False)
    N = M["Neck"]
    for i in range(1, 9):                                   # from below, the upper one on top
        p, way, _ = F.along(neck, i)
        way = X.unit(way)
        out = np.cross(way, (1.0, 0, 0))
        out = out if out[1] < 0 else -out
        r = max((N.face(p + way * d, out) - p) @ out for d in (-.3, 0, .3))
        w = .84 - .034 * i
        b.put("Neck", X.plate(p + out * (min(r, 1.05) + .03) + way * .36, out + way * .16, -way, w, .76, STEEL, .10, .10, ridge=False, rivets=False), studs=False)
    for names, by in ((("HeadGlow",), (0, -.012, 0)),):      # no two parts keep a face in one plane
        for n in names:
            for v in b.pet.parts[n].verts:
                v += Vector(by)
