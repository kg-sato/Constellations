"""BlizzardTitan in the MIX look: hands of glacier blocks with real fingers, a whirl of snow in turning bands from violet to white, its storm heart in a heavy ring of
silver that hangs on four chains, blocks that circle it"""
import math

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.25
LEAN, COUNT = 3, 32
A = np.array
SNOW, PALE, BERG, BLUE, DEEP, DARK = (236, 246, 255), (188, 220, 248), (92, 148, 214), (52, 94, 184), (38, 52, 132), (28, 28, 78)
RAMP = [(0, DARK), (.18, DEEP), (.36, BLUE), (.54, BERG), (.72, PALE), (.86, SNOW), (1, SNOW)]
LIGHT = (176, 104, 255)
WHIRL = [(0, (92, 98, 204)), (.35, (142, 160, 240)), (.68, (204, 220, 255)), (1, (240, 248, 255))]


def berg(s, seed=0):
    for i, q in enumerate(s.q):
        s.c[i] = F.ramp(RAMP, float(np.clip(.48 + .40 * F.normal(q)[2] + .26 * (((i * 5 + seed * 7) % 11) / 10 - .5), 0, 1)))
    return s


def slab(p, q, w, c, a, h, seed=0, k=.90):
    """a block from p to q: half as wide as a along w, half as thick as h along c"""
    p, q = A(p, float), A(q, float)
    return berg(X.rings([X.square(e, w, c, a * g, h * g, .28 * min(a, h) * g) for e, g in ((p, 1.0), (q, k))], [BLUE]), seed)


def clear(p):
    """the skin of a part goes, its hard pieces stay"""
    old = [i for i, u in enumerate(p.uvs) if not u]
    p.sign = [False] * len(old)
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in old])


def before(b):
    for n in ("ForeL", "ForeR", "Blocks"):
        clear(b.pet.parts[n])
    for n in ("ForeL", "ForeR"):                            # the old guards would sink into the new blocks
        X.drop(b, n, lambda mid, col: True)
    X.drop(b, "BodyGlow", lambda mid, col: 1.0 < abs(mid[0]) < 2.0 and mid[1] < -.8)      # crumbs of the painted cracks
    for n in ("StormA", "StormB", "StormC", "StormD", "Core"):
        X.drop(b, n, lambda mid, col: True)


def dress(b, M):
    for s, tag, el, wr, down, palm in ((1, "L", (3.95, -.35, 6.10), (4.28, -1.02, 7.72), (.10, -.12, 1), (-.25, -1, .1)), (-1, "R", (-3.98, -.45, 5.72), (-4.45, -1.35, 7.10), (-.16, -.25, 1), (.30, -1, -.1))):
        part, el, wr = "Fore" + tag, A(el), A(wr)
        d, n = X.unit(wr - el), np.linalg.norm(wr - el)
        c = X.unit(A(palm, float) - d * (A(palm, float) @ d))
        w = np.cross(d, c)
        for i, (a, z, x, y) in enumerate(((.16, .46, .62, .60), (.40, .92, .86, .80))):          # the forearm: two blocks, the upper one heavier
            b.put(part, slab(el + d * n * a, el + d * n * z, w, c, x, y, 3 * i + s), studs=False)
        side = w if w[0] * s > 0 else -w                    # a guard of silver on the outside: two lames and the stone of the storm
        q = el + d * n * .93 + side * .92
        b.put(part, X.lames(q, side, -d, .62, .66, 2, "silver", .10), *X.jewel(q - d * .30 + side * .14, side, .20, LIGHT, "silver", 8), studs=False)
        d = X.unit(down)
        c = X.unit(A(palm, float) - d * (A(palm, float) @ d))
        w = np.cross(d, c)
        w = w if w[0] * s > 0 else -w
        o = wr + X.unit(wr - el) * .24
        at = lambda x, y, z: o + (w * x + c * y + d * z) * 1.22                                               # noqa: E731, B023
        b.put(part, slab(at(0, 0, .0), at(0, .02, .86), w, c, .78, .36, 5 + s, 1.0), slab(at(0, -.24, .16), at(0, -.24, .70), w, c, .56, .14, 8 + s), studs=False)
        frame, light = X.panel(at(0, .38, .46), c, .34, LIGHT, (DEEP, BLUE, BERG), (BERG, PALE, SNOW), 3 + s, up=d)      # the storm burns in its palm
        b.put(part, frame, studs=False)
        b.put(part + "Glow", light, studs=False)
        for i in range(4):
            q = 2 * i / 3 - 1
            h = .56 - .08 * q * q
            bones = (((q * .46, .02, .88), (q * .58, .12, .94 + h), .175, .20), ((q * .59, .14, .98 + h), (q * .68, .42, 1.0 + h * 1.85), .150, .175))
            for j, (p0, p1, x, y) in enumerate(bones):
                p0, p1 = at(*p0), at(*p1)
                e = X.unit(p1 - p0)
                u = X.unit(w - e * (w @ e))
                b.put(part, slab(p0, p1, u, np.cross(e, u), x, y, i + 3 * j, .92), studs=False)
        for j, (p0, p1) in enumerate((((-.58, .06, .14), (-1.0, .20, .50)), ((-1.0, .22, .52), (-1.12, .42, .98)))):
            p0, p1 = at(*p0), at(*p1)
            e = X.unit(p1 - p0)
            u = X.unit(w - e * (w @ e))
            b.put(part, slab(p0, p1, u, np.cross(e, u), .19 - .02 * j, .21 - .02 * j, 4 + j), studs=False)
    for i in range(7):                                      # the blocks that broke off
        a, r = 2 * math.pi * i / 7, (.36, .20, .28)[i % 3]
        p = A((math.sin(a) * 2.45, -math.cos(a) * 2.45, 3.15 + .55 * math.sin(2.3 * i)))
        R = F.turn((25 * i, 14 * i, 40 * i))
        b.put("Blocks", slab(p - R[:, 2] * r * .8, p + R[:, 2] * r * .8, R[:, 0], R[:, 1], r, r * .9, i, .92), studs=False)
    # the whirl: bands of snow that turn as they fall
    for name, z0, z1, r0, r1, count, wide, a0, sweep in (("StormA", 3.42, 2.30, 2.05, 1.45, 8, .46, 0, 120), ("StormB", 2.45, 1.40, 1.45, .98, 7, .40, .5, 130), ("StormC", 1.50, .45, .98, .55, 5, .36, .2, 145), ("StormD", .34, .16, .66, 2.25, 8, .36, .9, 110)):
        for i in range(count):
            u = np.linspace(0, 1, 7)
            a = a0 + 2 * math.pi * i / count + np.radians(sweep) * u
            r = r0 + (r1 - r0) * u + .16 * np.sin(u * math.pi) + .30 * u ** 4 * (name != "StormD")
            path = np.c_[np.sin(a) * r, -np.cos(a) * r, z0 + (z1 - z0) * u + .10 * np.sin(u * 5)]
            rows = []
            for k in range(7):
                d = X.unit(path[min(k + 1, 6)] - path[max(k - 1, 0)])
                o = A((math.sin(a[k]), -math.cos(a[k]), .2 if name != "StormD" else 1.6))
                o = X.unit(o - d * (o @ d))
                x, w = np.cross(d, o), wide * (.45, .92, 1.0, .95, .80, .52, .08)[k]
                rows.append([path[k] + x * w * e + o * g for e, g in ((-1, -.06), (1, -.06), (.72, .17), (-.72, .17))])
            s = X.rings(rows, [F.ramp(WHIRL, min(1, .02 + .19 * k + .10 * (i % 2))) for k in range(6)])
            b.put(name, s, studs=False)
    for s in (1, -1):                                       # cracks through which the storm shows, framed in ice
        for x, z, r, k in ((1.42, 5.90, .27, 4), (1.66, 5.30, .20, 7)):
            p = M["Body"].face((x * s, 0, z), (0, -1, 0))
            frame, light = X.panel(p, (0, -1, 0), r, LIGHT, (DEEP, BLUE, BERG), (BERG, PALE, SNOW), k, long=1.35)
            b.put("Body", frame, studs=False)
            b.put("BodyGlow", light, studs=False)
    # the ring that keeps the storm in, on four chains
    heart = A((0, -.80, 5.20))
    o, y = heart + (0, -.80, 0), A((0, -1.0, 0))
    rows, cols = X.turned(o, y, [(-.12, .86), (-.12, 1.05), (-.02, 1.16), (.09, 1.05), (.12, .95), (.06, .86)], [X.tones("silver")[k] for k in (0, 1, 2, 1, 1, 0)], 12)
    b.put("Core", X.rings(rows, cols, loop=True), studs=False)
    for a in (45, 135, 225, 315):
        d = A((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        b.put("Core", X.stud(o + d * 1.0 + y * .06, y, .17, "silver", 8), studs=False)
        z = M["Body"].face(heart + d * 1.95, (0, -1, 0))
        q = [o + d * 1.12, (o + d * 1.12) * .5 + z * .5 + (0, -.05, -.06), z + (0, -.06, 0)]
        b.put("Core", X.chain(q, .42, .29, .065, "silver"), studs=False)
        b.put("Body", X.stud(z, y, .20, "silver", 8), studs=False)
    for a in (0, 90, 180, 270):                             # its claws reach in towards the light
        d = A((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        b.put("Core", X.claw([o + d * 1.02 + y * .05, o + d * 1.30 + y * .10, o + d * 1.62 + y * .02], .13, (206, 218, 244)), studs=False)
