"""MagmaHound in the MIX look: the spiked iron collar it tore from the wall, a broken chain, iron cuffs with a hot stone"""
import numpy as np

from mathutils import Vector

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": 0, "Jaw": 25}
SLIM = {"flame": .80}
A = np.array
LAVA, LEGS = (255, 122, 36), ("FL", "FR", "HL", "HR")


ROCK = ((38, 28, 38), (92, 78, 96), (150, 132, 150))
P, K = A((0, -2.75, 3.72)), 1.28


def before(b):
    parts = b.pet.parts
    for tag in ("ShinFL", "ShinFR"):
        X.drop(b, tag, lambda m, c: m[2] > .72)
    body, glow = parts["Body"], parts["BodyGlow"]           # the heart of fire becomes the body of cubes, the light comes back round slabs of basalt
    keep = [i for i, u in enumerate(body.uvs) if not u]
    body.faces, body.cols, body.uvs, body.sign = ([x[i] for i in keep] for x in (body.faces, body.cols, body.uvs, body.sign))
    n = len(body.verts)
    body.verts += [Vector(v) for v in glow.verts]
    for f in glow.faces:
        v = [A(tuple(glow.verts[i])) for i in f[:3]]
        z = X.unit(np.cross(v[1] - v[0], v[2] - v[0]))[2]
        body.faces.append(tuple(i + n for i in f))
        body.cols.append(X.lighter(ROCK[1], .30 * z if z > 0 else .45 * z))
        body.uvs.append(True)
        body.sign.append(False)
    for g in (glow, *(parts["Fire" + t] for t in LEGS)):
        g.verts, g.faces, g.cols, g.uvs, g.seen = [], [], [], [], {}
    X.drop(b, "HeadFace", lambda m, c: abs(m[0]) < .27 and m[1] < P[1] - 1.38 * K)     # front teeth that only show as crumbs over the lip
    X.drop(b, "HeadGlow", lambda m, c: m[1] < P[1] - .84 * K)                         # light where the new nostrils sit, and the crack that the lower snout leaves in the air
    p = parts["Head"]                                       # a lower bridge: both eyes look past it
    for i in {j for f, u in zip(p.faces, p.uvs) if u for j in f}:
        v = p.verts[i]
        if v[1] < P[1] - .60 * K and v[2] > P[2]:
            v[2] = P[2] + (v[2] - P[2]) * .60


def slab(b, part, glow, at, out, r, seed, long=1.0):
    """a slab of basalt with broken edges on a bed of lava"""
    rnd = np.random.default_rng(seed)
    at = A(at) - A(out) * .06
    x = X.unit(np.cross((0, 0, 1), out)) if abs(out[2]) < .9 else A((1.0, 0, 0))
    y = np.cross(out, x)
    a = 2 * np.pi * (np.arange(6) + rnd.uniform(-.25, .25, 6)) / 6
    k = rnd.uniform(.84, 1.12, 6) * r
    ro = lambda q, z: A(at) + np.outer(np.cos(a) * k * q, x) + np.outer(np.sin(a) * k * q * long, y) + A(out) * z                     # noqa: E731
    tone = [X.lighter(c, rnd.uniform(-.18, .14)) for c in ROCK]
    b.put(glow, X.rings([ro(1.24, -.10), ro(1.24, .045), ro(1.10, .07)], [LAVA]), studs=False)
    b.put(part, X.rings([ro(1.0, -.16), ro(1.0, .15), ro(.82, .23), ro(.30, .27)], [tone[0], tone[2], tone[1]]), studs=False)



def hoop(o, way, hx, hy, wide, body, trim, thick=.10):
    """a square band round a slanting neck: a strap with a raised rim on both sides"""
    (d, m, _), (dt, mt, lt) = X.tones(body), X.tones(trim)
    w, x = X.unit(way), A((1.0, 0, 0))
    y = np.cross(w, x)
    ro = lambda a, g: X.square(A(o, float) + w * a * wide / 2, x, y, hx + g, hy + g, .34 * min(hx, hy))          # noqa: E731
    e = 1 - .22 / wide * .5
    return X.rings([ro(-1, -.2), ro(-1, thick), ro(-e, thick * 1.7), ro(-e * .72, thick), ro(e * .72, thick), ro(e, thick * 1.7), ro(1, thick), ro(1, -.2)], [dt, lt, mt, m, mt, lt, dt, d], loop=True)


def dress(b, M):
    for v in b.pet.parts["HeadGlow"].verts:                 # not in one plane with the head
        v[1] -= .014
    B = M["Body"]
    for s in (1, -1):
        for i, (y, z, r) in enumerate(((-.30, 3.42, .34), (.42, 3.26, .33), (1.05, 3.12, .28), (-.42, 2.72, .33), (.30, 2.58, .32), (.96, 2.52, .28), (.0, 2.12, .20))):
            slab(b, "Body", "BodyGlow", B.face((0, y, z), (s, 0, 0)), (s, 0, 0), r, i + 10 * (s > 0), .95)
    for i, (y, z, r) in enumerate(((2.45, 2.95, .30), (2.45, 2.42, .30))):
        slab(b, "Body", "BodyGlow", B.face((0, 0, z), (0, 1, 0)), (0, 1, 0), r, i + 40, .8)
    for tag, y, z in (("FL", -1.25, 2.55), ("FR", -1.12, 2.55), ("HL", 1.40, 2.50), ("HR", 1.32, 2.50)):
        s = 1 if tag[1] == "L" else -1
        for i, (dy, dz, r) in enumerate(((.02, .36, .34), (-.16, -.28, .27), (.28, -.16, .22))):
            slab(b, "Leg" + tag, "Fire" + tag, M["Leg" + tag].face((0, y + dy, z + dz), (s, 0, 0)), (s, 0, 0), r, i + 20 + len(tag) * s, 1.1)
    for tag in ("LidL", "LidR"):                            # the closed lid hangs from where the carved one hung
        v = A([tuple(q) for q in b.pet.parts[tag].verts])
        b.pet.parts[tag].pivot = Vector(((v[:, 0].min() + v[:, 0].max()) / 2, (v[:, 1].min() + v[:, 1].max()) / 2 - .10, v[:, 2].max()))
    o, way = A((0, -2.02, 3.34)), X.unit((0, -1, .30))
    b.put("Body", hoop(o, way, 1.12, 1.10, .46, "iron", "iron", .08), studs=False)
    y = np.cross(way, (1, 0, 0))
    y = y if y[2] < 0 else -y                               # down and forward
    for a in (-84, -56, -28, 0, 28, 56, 84):                # spikes on the free half, the middle one carries the ring
        d = A((1.0, 0, 0)) * np.sin(np.radians(a)) + y * np.cos(np.radians(a))
        k = 1.24 / max(abs(d[0]), np.linalg.norm(d[1:]), abs(np.sin(np.radians(a))) * .5 + np.cos(np.radians(a)) * .5 + .30)
        p = o + d * k
        if a:
            b.put("Body", X.claw([p - d * .08, p + d * .22, p + d * .52], .13, (206, 214, 236), (0, -1, 0)), X.stud(p - d * .02, d, .19, "iron", 8, .3), studs=False)
        else:
            b.put("Body", X.link(p + d * .10, d, (1, 0, 0), .44, .40, .07, "iron"), X.chain([p + d * .30, p + d * .58 + (0, -.02, -.12), p + (.10, -.06, -1.06), p + (.16, .02, -1.36)], .38, .25, .06, "iron", (1, 0, 0)), studs=False)
    for tag, s in (("ShinFL", 1), ("ShinFR", -1)):
        lo, hi = M[tag].box(1.02, 1.42)
        b.put(tag, X.cuff((lo[0], lo[1], .98), (hi[0], hi[1], 1.46), "iron", "iron", .09, .06, stitches=False, buckle=False, rivets=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .12, 1.22), (0, -1, 0), .15, LAVA, "iron", 8)
        b.put(tag, set_, stone, studs=False)
        for y_ in (.28, .72):
            p = A((hi[0] + .08 if s > 0 else lo[0] - .08, lo[1] + (hi[1] - lo[1]) * y_, 1.22))
            b.put(tag, X.claw([p, p + (.18 * s, 0, .03), p + (.40 * s, 0, .10)], .11, (206, 214, 236), (0, 1, 0)), studs=False)
