"""OrbitDrone in the MIX look: a lens instead of an eye (shutter blades, a ring of light that turns to look, a slit), a hood of stacked
blocks with dark seams, riveted panels"""
import math

import numpy as np

import _fine as X
import beast_facets as F

LIGHT = (60, 230, 255)
E, L = np.array((0, -1.16, 4.06)), X.unit((0, -1, -.10))
R_, U = np.array((1.0, 0, 0)), np.cross((1.0, 0, 0), L) * -1
WHITE, NAVY = ((132, 146, 190), (220, 228, 248), (255, 255, 255)), ((22, 30, 66), (54, 76, 130), (112, 138, 196))
DARK = (12, 18, 40)



def hard(b, part, off=lambda lo, hi: False, soft=lambda lo, hi: False):
    """a machine is no fur: the plates that the step would turn into cubes stay plates and get lit edges (loose cubes would get lost besides). off(low, high) = pieces
    that go, soft = pieces that become cubes all the same"""
    p = b.pet.parts[part]
    mine = [i for i, u in enumerate(p.uvs) if u]
    q, c = [np.array([tuple(p.verts[j]) for j in p.faces[i]]) for i in mine], [np.array(p.cols[i], float) for i in mine]
    pieces = X.islands(q)[2]
    size = [(v.min(0), v.max(0)) for v in (np.vstack([q[i] for i in g]) for g in pieces)]
    left = {mine[i] for g, s in zip(pieces, size) if soft(*s) for i in g}
    rest = [i for i, u in enumerate(p.uvs) if not u or i in left]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in rest])
    p.sign = [False] * len(rest)
    for g, s in zip(pieces, size):
        if not off(*s) and not soft(*s):
            b.put(part, F.Skin([q[i] for i in g], [c[i] for i in g]), studs=False)


def slab(z0, z1, x0, x1, y0, y1, cut, colours):
    """a block with cut corners and a broken upper and lower edge"""
    d, m, l = colours
    ro = lambda z, k: X.square(np.array(((x0 + x1) / 2, (y0 + y1) / 2, z)), np.array((1.0, 0, 0)), np.array((0, 1.0, 0)), (x1 - x0) / 2 - k, (y1 - y0) / 2 - k, cut)       # noqa: E731
    return X.rings([ro(z0, .06), ro(z0 + .05, 0), ro(z1 - .06, 0), ro(z1, .06)], [d, m, l])


def before(b):
    hard(b, "Body", lambda lo, hi: hi[2] > 5.5 and hi[0] - lo[0] > 2)      # the hood comes back as a stack of blocks
    for n in list(b.pet.order):
        if n.startswith(("Arm", "Ring", "Scout", "Thruster")) and b.pet.parts[n].kind == "part":
            hard(b, n)
    for s in "LR":                                          # one eye with a shutter in two halves: it stays, the step must not make two eyes of it
        b.pet.parts["Lid" + s].kind = "shutter"
    lens = lambda mid, col: np.linalg.norm(mid - E) < .62 and abs(mid[0]) < .1 and mid[1] < -1.3                     # noqa: E731
    X.drop(b, "BodyGlow", lens)
    X.drop(b, "BodyFace", lambda mid, col: True)


def dress(b, M):
    for s in "LR":
        b.pet.parts["Lid" + s].kind = "lid"
    disc = lambda r, z, n=16, k=1.0, c=(0, 0): X.ring_of(n, E + L * z + R_ * c[0] + U * c[1], R_, U, r, r * k)       # noqa: E731
    b.put("BodyFace", X.rings([disc(.64, .10), disc(.64, .26)], [DARK]), studs=False)
    for i in range(8):                                      # the blades of the shutter lie over each other in a turn
        a = 2 * math.pi * i / 8
        p = lambda t, r, z: E + L * z + (R_ * math.cos(a + t) + U * math.sin(a + t)) * r                             # noqa: E731, B023
        b.put("BodyFace", X.rings([[p(0, .62, z), p(.86, .62, z + .05), p(.80, .47, z + .05), p(.30, .44, z + .02)] for z in (.26, .32)], [NAVY[1] if i % 2 else NAVY[2]]), studs=False)
    at = tuple(E + L * .30)
    b.part("EyeL", "Body", "face", None, at)
    b.part("EyeLGlow", "EyeL", "glow", None, at, LIGHT)
    b.put("EyeLGlow", X.rings([disc(.45, .24), disc(.45, .40), disc(.40, .44)], [LIGHT]), studs=False)
    b.put("EyeL", X.rings([disc(.50, .21), disc(.50, .42), disc(.46, .48), disc(.42, .455), disc(.42, .21)], [DARK, NAVY[2], NAVY[1], DARK, DARK], loop=True), studs=False)
    for i in range(12):                                     # marks of a scale round the light
        a = 2 * math.pi * (i + .5) / 12
        d, t = R_ * math.cos(a) + U * math.sin(a), U * math.cos(a) - R_ * math.sin(a)
        b.put("EyeL", X.rings([[E + L * z + d * r + t * w for r, w in ((.40, -.018), (.40, .018), (.30, .012), (.30, -.012))] for z in (.43, .455)], [DARK]), studs=False)
    b.put("EyeL", X.rings([disc(.10, .43, 8, 3.1), disc(.10, .49, 8, 3.1), disc(.07, .51, 8, 3.0)], [DARK]),
          X.rings([disc(.075, .45, 6, 1, (.19, .19)), disc(.075, .50, 6, 1, (.19, .19))], [(255, 255, 255)]), X.rings([disc(.035, .45, 6, 1, (-.17, -.20)), disc(.035, .50, 6, 1, (-.17, -.20))], [(255, 255, 255)]), studs=False)
    for z0, z1, x, y0, y1 in ((4.62, 4.98, 1.34, -1.30, 1.34), (5.03, 5.33, 1.22, -1.12, 1.46), (5.38, 5.62, .90, -.84, 1.40), (5.67, 5.84, .50, -.42, 1.10)):
        b.put("Body", slab(z0, z1, -x, x, y0, y1, .26, WHITE), studs=False)
        b.put("Body", slab(z0 - .12, z0 + .06, .10 - x, x - .10, y0 + .10, y1 - .10, .22, NAVY), studs=False)
    for s in (1, -1):
        p = np.array((1.22 * s, .40, 5.18))
        frame, light = X.panel(p, (s, 0, 0), .15, LIGHT, NAVY, "silver", 3, up=(0, 0, 1), long=.8)
        b.put("Body", frame, studs=False)
        b.put("BodyGlow", light, studs=False)
        for y in (-.80, .95):
            b.put("Body", X.stud((1.34 * s, y, 4.80), (s, 0, 0), .10, "silver", 8), X.stud((1.22 * s, y + .1, 5.18), (s, 0, 0), .07, "silver", 6), studs=False)
    for i in range(4):                                      # a riveted plate on each piece of armour of the ring
        a = math.radians(90 * i)
        d = np.array((math.cos(a), math.sin(a), 0))
        b.put("Ring", X.plate(np.array((0, .05, 3.32)) + d * 2.58 + (0, 0, .22), d, (0, 0, -1), .52, .44, WHITE, .06), studs=False)
