"""DustArmadillo in the MIX look: a shell laid of blocks like masonry, two shields of sand and four rings of clay between them, plates that overlap down the legs, the club
on its tail is one block of moon rock in an iron band"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.12
SIZE = {"LegFL": 1.04, "LegFR": 1.04, "LegHL": 1.04, "LegHR": 1.04}      # no face of a leg in one plane with its shin
SAND, CLAY = ((128, 80, 92), (232, 184, 128), (255, 232, 190)), ((92, 56, 80), (170, 112, 112), (226, 172, 150))



def ball(a, y, h):
    """the place on the shell of the builder: a degrees from the top, h outside of it"""
    r, t = np.sqrt(max(.02, 1 - ((y - .30) / 2.25) ** 2)), np.radians(a)
    p = np.array((1.86 * r * np.sin(t), y, 2.45 + 2.40 * r * np.cos(t)))
    return p + X.unit((p[0] / 1.86 ** 2, (y - .30) / 2.25 ** 2, (p[2] - 2.45) / 2.40 ** 2)) * h


def before(b):
    p = b.pet.parts["Body"]                                 # the great smooth sheets of the shell go
    v = np.array([tuple(q) for q in p.verts])
    gone = {i for g in X.groups_of(p.faces) if np.ptp(v[sorted({j for i in g for j in p.faces[i]})], 0).max() > 2.3 for i in g if not p.uvs[i]}
    keep = [i for i in range(len(p.faces)) if i not in gone]
    p.sign = [p.sign[i] for i in keep]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in keep])
    t = b.pet.parts["Tail"]                                 # the club comes back as one clean block
    keep = [i for i, u in enumerate(t.uvs) if not u]
    b.club = np.mean([tuple(t.verts[j]) for i, u in enumerate(t.uvs) if u for j in t.faces[i]], 0)
    for k in ("faces", "cols", "uvs"):
        setattr(t, k, [getattr(t, k)[i] for i in keep])
    t.sign = [False] * len(keep)
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .62 and col[0] > 1.25 * col[2])
        for q in b.pet.parts["Leg" + tag].verts:            # a flat top: round ones stuck out of the shell as single cubes
            q.z = min(q.z, 2.10)
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) > 1.7 and abs(mid[2] - 2.86) < .5 and -.5 < mid[1] < 1.3)      # the thin row of spikes along each flank


def dress(b, M):
    for n, (y0, y1, g, tones) in enumerate(((-1.68, -1.12, .10, SAND), (-1.08, -.52, .15, SAND), *((-.48 + .37 * i, -.14 + .37 * i, .06 + .05 * (i % 2), CLAY) for i in range(4)), (1.02, 1.60, .15, SAND), (1.64, 2.28, .08, SAND))):
        d, m, l = X.tones(tones)
        edge = np.linspace(-112, 112, 10) if n % 2 else np.r_[-112, np.linspace(-112, 112, 10)[:-1] + 12.4, 112]
        for i, (a0, a1) in enumerate(zip(edge, edge[1:])):
            mid = np.mean([ball(a, y, g) for a in (a0, a1) for y in (y0, y1)], 0)
            row = lambda k, h: [mid + (ball(a, y, g) - mid) * k + (ball(a, y, h) - ball(a, y, 0)) for a, y in ((a0, y0), (a1, y0), (a1, y1), (a0, y1))]       # noqa: E731, B023
            up = .5 + .5 * np.cos(np.radians((a0 + a1) / 2))
            c = F.ramp([(0, F.mix(d, m, .45)), (.5, m), (1, F.mix(m, l, .55))], up) * (1, .95, 1.03)[(i + n) % 3]
            b.put("Body", X.rings([row(.97, -.30), row(.97, 0), row(.86, .09)], [c * .9, X.lighter(c, .22), c]), studs=False)
    for a in (-56, -14, 14, 56):
        b.put("Body", X.stud(ball(a, -.66, .23), ball(a, -.66, 1) - ball(a, -.66, 0), .10, "bronze", 8), studs=False)
    for tag, y in (("FL", -1.22), ("FR", -1.10), ("HL", 1.12), ("HR", 1.20)):
        s = 1 if tag[1] == "L" else -1
        lo, hi = M["Leg" + tag].box(1.05, 2.0, lambda q: abs(q[:, 1] - y) < .5)      # noqa: B023
        b.put("Leg" + tag, X.lames((hi[0] + .10 if s > 0 else lo[0] - .10, y, 1.94), (s, 0, .10), (0, 0, -1), .46, .46, 3, SAND, .08), studs=False)
        lo, hi = M["Shin" + tag].box(.62, 1.0)
        b.put("Shin" + tag, X.plate(((lo[0] + hi[0]) / 2, lo[1] - .03, 1.04), (0, -1, 0), (0, 0, -1), .30, .48, CLAY, .07, .12, rivets=False), studs=False)
    e = b.club
    r = .50
    cube = [(x * a, y * c, z * d) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for a, c, d in ((r, r * .72, r * .72), (r * .72, r, r * .72), (r * .72, r * .72, r))]
    d, m, l = X.tones(SAND)
    b.put("Tail", X.refine(F.bare([F.hull(e + np.array(cube))]).paint(lambda c, n: F.ramp([(0, d), (.5, m), (1, l)], .5 + .5 * n[:, 2])), 1.0), studs=False)
    b.put("Tail", X.cuff(e + (-r, -r, -.09), e + (r, r, .09), "iron", "iron", .05, .03, stitches=False, buckle=False), studs=False)
