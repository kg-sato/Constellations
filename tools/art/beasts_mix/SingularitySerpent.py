"""SingularitySerpent in the MIX look: its ring is a chain of blocks that lie along the bend, gold, gold and black, each with a plate on its back, one on each flank and one on the belly
(cubes that all lie straight would tear the bands apart); a crown forged from golden blades with set stones"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .80, 1.12
LEAN, COUNT = 3, 36
TILT = {"Head": 9, "Jaw": 39}
A = np.array
LIGHT = (190, 120, 255)
P, K = A((.02, -1.80, 7.12)), 1.36
t_ = np.radians(9)
R = A(((1, 0, 0), (0, np.cos(t_), -np.sin(t_)), (0, np.sin(t_), np.cos(t_))))
at = lambda p: R @ A(p, float) * K + P                                                                           # noqa: E731
GOLD, BLACK, BELLY = ((150, 84, 28), (238, 172, 48), (255, 220, 122)), ((18, 12, 34), (48, 36, 80), (92, 74, 142)), ((52, 30, 112), (98, 58, 180), (146, 104, 226))
# the line of the carved body, its half widths and its parts (tools/art/beasts/SingularitySerpent.py)
C = A((0, .25, 4.35))
a_ = np.radians((38, 78, 118, 158, 198, 238, 270, 292))
LINE = F.curve([(.10, -1.45, 7.00), (.66, -.75, 7.50), *np.c_[C[0] + 3.0 * np.sin(a_), C[1] + A((.15, .30, .35, .30, .20, .05, -.15, -.60)), C[2] + 3.0 * np.cos(a_)], (-2.62, -1.75, 6.05), (-2.02, -2.65, 6.0)], 37)
WIDE = np.interp(np.arange(38), (0, 3, 8, 18, 28, 37), (.62, .74, .88, .84, .58, .20))
PARTS = {"Body": (0, 19), "Tail": (19, 26), "Tail2": (26, 32), "Tail3": (32, 37)}


def before(b):
    for name in PARTS:                                      # only its blades and its ball joints stay
        p = b.pet.parts[name]
        on = [i for i, u in enumerate(p.uvs) if not u]
        p.faces, p.cols, p.uvs = ([x[i] for i in on] for x in (p.faces, p.cols, p.uvs))
        p.sign = [False] * len(on)
    c = at((0, .06, .66))
    up = R @ X.unit((0, .10, 1))
    b.crown = c, up
    X.drop(b, "Head", lambda mid, col: -.2 < (mid - c) @ up < 1.3 and np.linalg.norm(np.cross(mid - c, up)) < .95)
    for s in "LR":                                          # the eye comes out from under brow and cheek
        p = b.pet.parts["Lid" + s]
        c = np.mean([tuple(q) for q in p.verts], 0)
        X.drop(b, "HeadGlow", lambda mid, col: np.linalg.norm(mid - c) < .45)      # noqa: B023  the old slit of light bulges out before the new eye
        p.verts = [q + X.Vector(tuple(p.way[0] * .11 + A((.07 if s == "L" else -.07, 0, 0)))) for q in p.verts]


def block(p, x, y, t, hx, hy, long, tones, cut=.28):
    """one block of the chain: broken edges round both ends, lit"""
    d, m, l = X.tones(tones)
    ro = lambda z, k: X.square(p + t * z, x, y, hx * k, hy * k, cut * min(hx, hy) * k)                           # noqa: E731
    e = .12 * long
    return X.rings([ro(-long / 2, .86), ro(-long / 2 + e, 1), ro(long / 2 - e, 1), ro(long / 2, .86)], [l, m, l])


def pad(p, x, y, out, hx, hy, h, tones):
    """a low plate with a broken edge on the face of a block"""
    d, m, l = X.tones(tones)
    row = lambda z, k: [p + x * a * hx * k + y * c * hy * k + out * z for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]      # noqa: E731
    return X.rings([row(-.04, 1), row(h * .55, 1), row(h, .84)], [m, l, m])


def dress(b, M):
    for name, (i0, i1) in PARTS.items():
        for i in range(i0, i1):
            t = LINE[i + 1] - LINE[i]
            long = np.linalg.norm(t)
            t = t / long
            o = X.unit((LINE[i] + LINE[i + 1]) / 2 - C)
            o = X.unit(o * (1, .15, 1) - t * (o * (1, .15, 1) @ t))
            s, p, r = np.cross(t, o), (LINE[i] + LINE[i + 1]) / 2, (WIDE[i] + WIDE[i + 1]) / 2
            black = i % 3 == 2
            tone = BLACK if black else GOLD
            k = .90 if black else 1.0
            got = [block(p, s, o, t, r * .86 * k, r * .86 * k, long * 1.08, tone)]
            got.append(pad(p - o * r * .86 * k, s, t, -o, r * .58, long * .44, r * .16, BELLY))
            if not black:
                got.append(pad(p + o * r * .86, s, t, o, r * .56, long * .38, r * .16, GOLD))
                got += [pad(p + s * e * r * .86, o, t, s * e, r * .52, long * .38, r * .15, GOLD) for e in (1, -1)]
            b.put(name, *got, studs=False)
    c, up = b.crown
    top = max((M["Head"].face(c + R @ A((np.sin(q) * g, -np.cos(q) * g, 0)), up) - c) @ up for q in np.radians(np.arange(0, 360, 30)) for g in (.3, .76))
    c = c + up * (top - .06)
    d, m, l = X.tones("gold")
    b.put("Head", X.rings(*X.turned(c, up, [(0, .50), (0, .74), (.07, .80), (.13, .74), (.23, .74), (.29, .80), (.36, .72), (.36, .50)], [d, l, m, d, m, l, m, d], 12), loop=True), studs=False)
    for i in range(8):
        a = np.pi / 4 * i
        o = X.unit(R @ A((np.sin(a), -np.cos(a), 0)))
        big = i % 2 == 0
        b.put("Head", X.scale(c + o * .69 + up * .28, o + up * -.12, up, .78 if big else .48, .23 if big else .17, "gold", .06), studs=False)
        if i in (0, 1, 7, 2, 6):
            set_, stone = X.jewel(c + o * .76 + up * .18, o, .12 if i == 0 else .08, LIGHT, "gold", 6, up=up)
            b.put("Head", set_, studs=False)
            b.put("HeadGlow", stone, studs=False)
