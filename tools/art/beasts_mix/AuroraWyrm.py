"""AuroraWyrm in the MIX look: a body of vertebrae cut from clear ice with the northern lights burning between them, antlers of frozen boughs with silver cuffs,
a crown of silver plates with the stone of the lights, a collar with the same stone, chains with drops of ice from its antlers"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.40
LEAN, COUNT = 3, 32
A = np.array
NIGHT, DEEP, SEA, GLASS, PALE, WHITE = (20, 40, 84), (30, 80, 136), (58, 142, 188), (150, 214, 240), (206, 238, 252), (240, 252, 255)
ICE = [(0, NIGHT), (.20, DEEP), (.42, SEA), (.64, GLASS), (.84, PALE), (1, WHITE)]
SILVER, FROST = ((104, 128, 172), (196, 218, 242), (255, 255, 255)), ((62, 138, 186), (132, 202, 234), (236, 250, 255))
GREEN, TEAL = (120, 255, 170), (90, 246, 230)
SKINS = ("Tail2", "Tail", "Body", "Chest", "Neck")
_refine = X.refine
X.refine = lambda s, unit_=1.0, most=90: _refine(s, unit_ * 2.0, most)      # noqa: E731   blades of ice keep their facets


def line_of():
    c = F.curve([(4.05, -1.75, 2.05), (4.25, -.55, .95), (3.55, 1.25, .60), (1.75, 2.75, .66), (-.65, 3.05, .74), (-2.75, 1.80, .82), (-3.15, -.45, 1.02), (-1.95, -2.35, 1.55), (.35, -2.55, 2.35), (1.95, -1.20, 3.35),
                 (1.70, .70, 4.40), (.10, 1.45, 5.40), (-1.05, .75, 6.45), (-.85, -.35, 7.55), (-.15, -.95, 8.60), (.0, -1.55, 9.35)], 60)
    return c, np.interp(np.arange(61), [0, 8, 20, 30, 40, 50, 60], [.12, .36, .68, .90, .90, .74, .62])


def iced(s, seed=0, lift=0.0):
    """every facet its own step of clear ice"""
    for i, q in enumerate(s.q):
        s.c[i] = F.ramp(ICE, float(np.clip(.52 + .36 * F.normal(q)[2] + .20 * (((i * 7 + seed * 5) % 9) / 8 - .5) + lift, 0, 1)))
    return s


def drop_of(p, long, r):
    x, y = A((1.0, 0, 0)), A((0, 1.0, 0))
    return X.rings([X.ring_of(5, A(p, float) + (0, 0, -long * t), x, y, r * k) for t, k in ((0, .25), (.55, 1), (.80, .72), (1, .08))], list(FROST))


def snout(b, B):
    """smaller nostrils that lean outwards, plates of ice down the bridge"""
    g = B.snout
    if not g:
        return
    c, wide, high = (g["x0"] + g["x1"]) / 2, g["x1"] - g["x0"], g["z1"] - g["z0"]
    X.drop(b, "Head", lambda mid, col: (lambda q: abs(q[1] - g["y0"]) < .14 and q[2] > g["z0"] + .25 * high and abs(q[0]) < wide)(B.into(mid)))
    for s in (1, -1):
        b.put("Head", X.seat(X.hole((c + .27 * wide * s, g["y0"], g["z0"] + .62 * high), (.12 * s, -1, 0), .085 * wide, (112, 178, 212), 32 * s), B), studs=False)
    long = g["y1"] - g["y0"]
    for i, t in enumerate((.90, .60, .30)):
        y = g["y0"] + long * t
        z = B.into(B.face(B.back((c, y - .1, g["z0"])), B.R[:, 2]))[2]
        b.put("Head", X.seat(X.scale((c, y + .12, z + .03), (0, -.20, 1), (0, -1, 0), .30 * long, .22 * wide * (1.15 - .12 * i), FROST, .07), B), studs=False)


def before(b):
    parts, f = b.pet.parts, b.heads[0]
    b.whisk = {n: ([v.copy() for v in parts[n].verts], list(parts[n].faces), list(parts[n].cols), list(parts[n].uvs)) for n in ("WhiskerL", "WhiskerR")}
    for n in SKINS:                                         # the rings of the shell: dress() cuts them as blocks
        p = parts[n]
        old = [i for i, u in enumerate(p.uvs) if not u]
        p.sign = [False] * len(old)
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in old])
    up, front = f.at((0, 0, .98))[2], f.at((0, -.45, 0))[1]
    X.drop(b, "Head", lambda mid, col: mid[2] > up and abs(mid[0]) > .45 or mid[1] < front and abs(mid[0]) < .2)
    X.drop(b, "HeadGlow", lambda mid, col: f.at((0, .6, 0))[1] > mid[1] > f.at((0, -.62, 0))[1] and abs(mid[0]) > .5 and mid[2] < up)


def dress(b, M):
    line, w = line_of()
    f, B = b.heads[0], M["Head"]
    for n, (v, faces, cols, uvs) in b.whisk.items():
        p = b.pet.parts[n]
        p.verts, p.faces, p.cols, p.uvs = v, faces, cols, uvs
    for name, a, z in (("Tail2", 1, 9), ("Tail", 9, 19), ("Body", 19, 32), ("Chest", 32, 44), ("Neck", 45, 60)):
        for i in range(a, z, 2 if name == "Neck" else 1):   # the neck is wound closer: fewer, thicker blocks, so that its light shows
            p, d, side = F.along(line, i)
            q = np.linalg.norm(line[i + 1] - line[i]) * (1.9 if name == "Neck" else 1)
            up = np.cross(side, d)
            r = w[i] * (1.09 if i % 2 else 1.0)
            rows = ((-.33, .90), (-.24, 1.0), (.20, 1.0), (.31, .90)) if i > 18 else ((-.33, 1.0), (.29, .94))
            b.put(name, iced(X.rings([X.square(p + d * q * t, side, up, r * k, r * k * .97, .34 * r * k) for t, k in rows], [GLASS]), i, .05 * (i % 2)), studs=False)
    # antlers: a bough in four pieces, each a step slimmer, tines with a worn tip, a silver cuff with a stone at the root
    for s in (1, -1):
        m = (lambda k: k) if s > 0 else X.mirror
        c = F.curve([f.at(q) for q in ((.34, .06, .46), (.80, .42, 1.02), (1.02, .36, 1.62), (1.50, .74, 2.12), (1.62, .52, 2.86))], 12)
        for j, (a, z, r0, r1) in enumerate(((0, 3, .36, .29), (3, 6, .27, .22), (6, 9, .20, .15), (9, 12, .135, .05))):
            pts = c[a:z + 1]
            ways = [X.unit(pts[min(k + 1, 3)] - pts[max(k - 1, 0)]) for k in range(4)]
            rows = []
            for k, (p, d) in enumerate(zip(pts, ways)):
                x = X.unit(np.cross(d, (0, 1, 0)))
                rows.append(X.ring_of(6, p - d * (.06 if k == 0 else 0), x, np.cross(d, x), r0 + (r1 - r0) * k / 3))
            t = X.rings(rows, [GLASS])
            for k, q in enumerate(t.q):
                t.c[k] = F.ramp(ICE, float(np.clip(.22 + .17 * j + .05 * (k // 6) + .16 * F.normal(q)[2] + .08 * (k % 2), 0, 1)))
            b.put("Head", m(t), studs=False)
        for k, way, long, r in ((3, (.60, -.80, .50), 1.35, .19), (5, (.15, .90, .55), 1.70, .18), (7, (.80, -.50, .55), 1.45, .155), (8, (-.55, .55, .65), 1.15, .13), (10, (.65, -.25, .70), .90, .10)):
            d = X.unit(way)
            p = c[k]
            b.put("Head", m(X.claw([p, p + d * long * .55, p + d * long + (0, 0, .18 * long)], r, (164, 220, 242))), studs=False)
        d = X.unit(c[2] - c[0])
        rows, cols = X.turned(c[1], d, [(-.17, .30), (-.17, .43), (-.09, .47), (.09, .45), (.17, .39), (.17, .28)], [SILVER[0], SILVER[2], SILVER[1], SILVER[2], SILVER[0], SILVER[0]], 8)
        b.put("Head", m(X.rings(rows, cols, loop=True)), studs=False)
        o = X.unit(A((0, -1.0, .1)) - d * (A((0, -1.0, .1)) @ d))
        set_, stone = X.jewel(c[1] + o * .46, o, .13, TEAL, SILVER, 6)
        b.put("Head", m(set_), studs=False)
        b.put("HeadGlow", m(stone), studs=False)
        a, z = c[3] + X.unit((.60, -.80, .50)) * 1.0, f.at((.70, -.16, .52))          # a chain from the first tine to the temple, drops of ice on it
        sag = [a + (z - a) * t - (0, 0, .62 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 7)]
        b.put("Head", m(X.chain(sag, .30, .21, .042, SILVER, (1, 0, 0))), *[m(drop_of(sag[k] - A((0, 0, .06)), l, .075)) for k, l in ((1, .34), (3, .50), (5, .34))], studs=False)
    # the crown: plates of silver that stand on the brow, the stone of the lights in the middle one
    top = max(r[:, 2].max() for r, _, _ in B.eyes) + 2 * B.h
    y = min(B.into(B.face(B.back((x, 0, top - .6 * B.h)), B.R @ A((0, -1.0, 0))))[1] for x in (-.3, 0, .3))
    for x, high, wide, back in ((.98, .62, .22, .34), (.54, .84, .25, .14), (0, 1.30, .32, 0)):
        for s in (1, -1) if x else (1,):
            b.put("Head", X.seat(X.plate((x * s, y + back - .02 + .16 * high, top - .12 + high), (.35 * x * s, -1, .22), (-.10 * x * s, .22, -1), wide, high, (FROST[0], FROST[1], SILVER[2]), .08, .0, rivets=False), B), studs=False)
    set_, stone = X.jewel((0, y - .16, top + .42), (0, -1, .22), .21, GREEN, SILVER, 8, long=1.35)
    b.put("Head", X.seat(set_, B), studs=False)
    b.put("HeadGlow", X.seat(stone, B), studs=False)
    for s in (1, -1):                                       # light runs along its cheeks
        e = max((e for e in B.eyes), key=lambda e: e[1][0] * s)[1]
        for g, z, r in ((.16, -.50, .10), (.42, -.42, .125), (.70, -.30, .15)):
            x = abs(B.into(B.face(B.back((0, e[1] + g, e[2] + z)), B.R[:, 0] * s))[0])
            b.put("HeadGlow", X.seat(X.rings([X.ring_of(6, A(((x + h) * s, e[1] + g, e[2] + z)), A((0, 1.0, 0)), A((0, 0, 1.0)), r * k) for h, k in ((-.06, 1), (.03, 1), (.07, .6))], [GREEN]), B), studs=False)
    snout(b, B)
    # collar and tail band of silver
    for name, i, stone_ in (("Neck", 49, GREEN), ("Body", 27, None), ("Tail", 13, None)):
        p, d, side = F.along(line, i)
        up, r, h = np.cross(side, d), w[i] * 1.12, .15 + .10 * w[i]
        sq = lambda t, k: X.square(p + d * h * t, side, up, r * k, r * k * .97, .34 * r * k)                      # noqa: E731, B023
        b.put(name, X.rings([sq(-1, .9), sq(-1, 1.05), sq(-.72, 1.14), (sq(-.45, 1.05)), sq(.45, 1.05), sq(.72, 1.14), sq(1, 1.05), sq(1, .9)], [SILVER[0], SILVER[2], SILVER[1], FROST[0], SILVER[1], SILVER[2], SILVER[0], SILVER[0]], loop=True), studs=False)
        for o in (side, -side, up):
            b.put(name, X.stud(p + o * r * 1.03, o, .11 + .05 * w[i], SILVER, 6), studs=False)
        if stone_:
            set_, light = X.jewel(p - up * r * 1.10, -up, .27, stone_, SILVER, 8, up=d, long=1.15)
            b.put(name, set_, studs=False)
            b.put(name + "Glow", light, studs=False)
