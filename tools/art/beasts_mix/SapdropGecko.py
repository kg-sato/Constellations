"""SapdropGecko in the MIX look: gold cuffs with a stone of amber round its square wrists, drops of sap in gold caps on its lower horns, a gold ring with two hanging
drops where the leaf grows out of its tail; the sac of sap in fewer planes"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .85, 1.0
TILT = {"Head": 6, "Jaw": 30}
LEAN, COUNT = 3, 32
LIGHT, BLUE, SKY, NAVY, CREAM = (255, 206, 84), (34, 134, 232), (92, 198, 255), (18, 54, 142), (240, 214, 172)
A = np.array


def before(b):
    for tag in ("ShinFL", "ShinFR"):
        X.drop(b, tag, lambda mid, col: mid[2] > 1.0)
        X.drop(b, tag + "Glow", lambda mid, col: True)
    X.drop(b, "Body", lambda mid, col: col[1] > col[0] * 1.15 and col[1] > col[2] * 1.1)      # the vine and its two flowers sank into the cubes
    X.drop(b, "Body", lambda mid, col: col[2] > 120 and col[0] > 200 and abs(mid[0]) > .5 and -1.7 < mid[1] < 0 and mid[2] > 2.8)
    X.drop(b, "BodyGlow", lambda mid, col: mid[1] < -.6)
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .2 and col[0] > 200 and col[2] > 120)      # the plates of the belly: its cubes are cream instead
    X.drop(b, "Dewlap", lambda mid, col: True)


def drop(b, part, glow, at, long, r):
    """a drop of sap that hangs in a gold cap"""
    at = A(at, float)
    d, m, l = X.tones("gold")
    X_, Y_, Z = np.eye(3)
    b.put(part, X.rings([X.ring_of(6, at + Z * z, X_, Y_, r * k) for z, k in ((.10, .25), (.03, .55), (-.10, .80), (-.16, .62))], [l, m, d]), X.link(at + Z * .15, Z, Y_, .16, .13, .028, "gold"), studs=False)
    s = F.bare([F.loft([at - Z * long * t for t in (.08, .35, .66, .86, 1)], [r * k for k in (.40, .66, 1.0, .82, .2)], 6, (0, 1, 0))])
    b.put(glow, s.paint(lambda c, n: F.mix((232, 132, 24), (255, 220, 120), np.clip(.5 + .5 * n[:, 2], 0, 1))), studs=False)


def sac(b):
    """the sac of sap: amber that darkens downwards, six ribs of hide, a drop at its end"""
    amber = [(0, (150, 62, 14)), (.45, (232, 132, 24)), (1, (255, 206, 96))]
    mids = F.curve([(0, -2.55, 4.90), (0, -2.75, 4.35), (0, -2.72, 3.65), (0, -2.45, 2.95), (0, -2.18, 2.45)], 8)
    wide = np.interp(np.linspace(0, 1, 9), [0, .22, .50, .78, 1], [.40, .86, 1.04, .72, .16])
    deep = np.interp(np.linspace(0, 1, 9), [0, .22, .50, .78, 1], [.34, .66, .82, .62, .14])
    keep = lambda k: F.Skin([np.asarray(q).view(X.Kept) for q in k.q], k.c)                                    # noqa: E731
    k = F.bare([F.loft(mids, list(zip(wide, deep)), 12, (0, 1, 0), 0)]).paint(lambda c, n: F.ramp(amber, np.clip(.15 + (4.9 - c[:, 2]) / 3.4, 0, 1)) * (1 + .10 * n[:, 2:]))
    b.put("Dewlap", keep(k), studs=False)
    for a in np.radians((-112, -72, -32, 32, 72, 112)):
        path = [p + (w * 1.05 * np.sin(a), -d * 1.05 * np.cos(a), 0) for p, w, d in zip(mids, wide, deep)]
        k = F.bare([F.loft(path[1:], [.085, .10, .115, .115, .115, .10, .085, .06], 4, (0, 1, .1))])
        b.put("Dewlap", keep(k.paint(lambda c, n: F.mix(F.mix(BLUE, SKY, np.clip(n[:, 2] + .3, 0, 1)), NAVY, np.clip(-n[:, 2], 0, 1)))), studs=False)
    k = F.bare([F.loft([mids[-1] + (0, 0, z) for z in (.16, -.06, -.29, -.45, -.56)], [.04, .10, .23, .21, .07], 6, (0, 1, 0))])
    b.put("Dewlap", keep(k.paint(lambda c, n: F.ramp(amber, np.clip(.5 + .5 * n[:, 2], 0, 1)))), studs=False)


def lips(b, M):
    """the red of the mouth stays inside: what looks to the side or to the front is hide"""
    for part, way in (("Head", -1), ("Jaw", 1)):
        p, B = b.pet.parts[part], M[part]
        q = B.into([tuple(v) for v in p.verts])
        front = q[:, 1].min() + 3 * B.h
        for i, f in enumerate(p.faces):
            n, c = F.normal(q[list(f)]), p.cols[i]
            if c[0] > 1.7 * c[2] and c[0] > 2 * c[1] and n[2] * way < .5 and (abs(n[0]) > .5 or q[list(f)][:, 1].min() < front):
                p.cols[i] = BLUE


def dress(b, M):
    from beasts import _s7_face as E
    lips(b, M)
    sac(b)
    p = b.pet.parts["Body"]
    v = A([tuple(q) for q in p.verts])
    for i, f in enumerate(p.faces):
        n, m = F.normal(v[list(f)]), v[list(f)].mean(0)
        if abs(m[0]) < .62 and (n[2] < -.9 or n[1] < -.9) and p.cols[i][2] > p.cols[i][0]:
            p.cols[i] = CREAM
    for tag in ("ShinFL", "ShinFR"):
        lo, hi = M[tag].box(1.22, 1.62)
        b.put(tag, X.cuff((lo[0], lo[1], 1.20), (hi[0], hi[1], 1.66), "leather", "gold", .08, .055, buckle=False, stitches=False, rivets=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, 1.43), (0, -1, 0), .17, LIGHT, "gold", 8, long=1.25)
        b.put(tag, set_, studs=False)
        b.put(tag + "Glow", stone, studs=False)
    for tag in ("ShinHL", "ShinHR"):
        lo, hi = M[tag].box(1.02, 1.24)
        c, h = (lo + hi) / 2, (hi - lo) / 2
        d, m, l = X.tones("gold")
        ro = lambda z, g: X.square(A((c[0], c[1], z)), *np.eye(3)[:2], h[0] + g, h[1] + g, .32 * min(h[:2]))    # noqa: E731, B023
        b.put(tag, X.rings([ro(1.00, -.05), ro(1.00, .07), ro(1.08, .13), ro(1.18, .13), ro(1.26, .07), ro(1.26, -.05)], [d, m, l, m, d, d], loop=True), studs=False)
    o, way = A((0, 4.93, 4.00)), A((0, -.33, 1.0))
    b.put("Tail", X.shackle(o, way, .38, .36, "gold", (0, 1, 0)), studs=False)
    for s in (1, -1):
        b.put("Tail", X.chain([o + (.44 * s, 0, 0), o + (.54 * s, .02, -.36)], .22, .13, .03, "gold", (1, 0, 0)), studs=False)
        drop(b, "Tail", "Tail", o + (.54 * s, .02, -.56), .52, .15)
    f = E.Frame((0, -1.98, 5.42), 1.55, (6, 0, 0))
    for s in (1, -1):
        p, q = f.at((1.25 * s, .78, .50)), f.at((1.31 * s, .96, .47))
        b.put("Head", X.rings(*X.turned(p, q - p, [(-.09, .15), (-.09, .27), (.09, .27), (.09, .15)], [X.tones("gold")[2], X.tones("gold")[1], X.tones("gold")[0], X.tones("gold")[0]], 8), loop=True), studs=False)
        drop(b, "Head", "HeadGlow", p + (0, 0, -.46), .50, .15)
