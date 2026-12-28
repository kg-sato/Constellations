"""_fine: the fine half of the MIX look (owner, 27 December: the cube body of B, but details that are finer and better than in A).
refine()   bevels the edges of a hard piece and lights them, so that metal, horn and leather look worked and not cut from paper
horn()     takes the place of beast_facets.horn: a cuff at the root, a darker root, a worn light tip
tuft()     takes the place of _hair.sweep: hair and feathers as a stack of blocks that ends in one smooth tip
eyes()     real eyes, found through the lids of the finished creature: rim, ball, iris, pupil, points of light, an upper and a lower lid
The pieces below them (cuff, buckle, rivets, links, bell ...) are made to sit on cubes: square rings, flat backs."""
import math

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import beast_facets as F

A = np.array
WHITE = A((255, 255, 255), float)
LEAN = [0]          # 0 to 3: how much has to be saved so that a creature keeps its share of triangles; the smallest pieces lose their bevels first
EDGE = .30          # how much lighter a bevelled edge is
SLIM = {}           # kind of a lock -> how wide it is against the builder's: a creature's own file may set it
TINT = {}           # id of a shape's list of faces -> (that list, one number per face: below 0 darker, above 0 lighter)


class Kept(np.ndarray):
    """a face that is finished: refine() leaves it alone"""


def unit(v):
    v = A(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def lighter(c, t):
    """t above 0: towards white, below 0: darker, a warm colour warmer (bone turns to horn, not to grey), a cool one cooler"""
    c = A(c, float)
    return F.mix(c, WHITE, t) if t >= 0 else c * (1 + t * A((.92, 1.12, 1.22) if c[0] > c[2] else (1.15, 1.10, .80)))


def drop(b, part, which):
    """takes the hard pieces out of a part for which which(middle, colour) holds"""
    p = b.pet.parts[part]
    if not p.faces:
        return
    v = A([tuple(q) for q in p.verts])
    up = {}

    def top(i):
        while up.setdefault(i, i) != i:
            i = up[i]
        return i
    ids = [i for i, u in enumerate(p.uvs) if not u or p.kind == "glow"]
    for i in ids:
        for j in p.faces[i][1:]:
            up[top(j)] = top(p.faces[i][0])
    groups = {}
    for i in ids:
        groups.setdefault(top(p.faces[i][0]), []).append(i)
    gone = set()
    for g in groups.values():
        w = v[sorted({j for i in g for j in p.faces[i]})]
        if which((w.min(0) + w.max(0)) / 2, np.mean([p.cols[i] for i in g], 0)):
            gone |= set(g)
    tags = getattr(p, "sign", None)
    if tags:
        p.sign = [t for i, t in enumerate(tags) if i not in gone]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [q for i, q in enumerate(getattr(p, k)) if i not in gone])


# ------------------------------------------------------------------------------------------------ bevelled edges

def islands(q):
    """the faces of a soup of polygons that hang together, and its corners made one -> (corners, faces, [[face, ...], ...])"""
    seen, v, f = {}, [], []
    for p in q:
        ids = []
        for x in np.asarray(p):
            k = tuple(np.round(x / 1e-4).astype(int))
            if k not in seen:
                seen[k] = len(v)
                v.append(x)
            if seen[k] not in ids:
                ids.append(seen[k])
        f.append(ids)
    up = list(range(len(v)))

    def top(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    for g in f:
        for j in g[1:]:
            up[top(j)] = top(g[0])
    out = {}
    for i, g in enumerate(f):
        if len(g) > 2:
            out.setdefault(top(g[0]), []).append(i)
    return A(v), f, list(out.values())


def picked(b, part, which):
    """the corners of the loose pieces for which which(middle, colour) holds"""
    p = b.pet.parts[part]
    v, out = A([tuple(q) for q in p.verts]), set()
    for g in groups_of(p.faces):
        ids = sorted({j for i in g for j in p.faces[i]})
        w = v[ids]
        if np.ptp(w, 0).max() < 2.4 and which((w.min(0) + w.max(0)) / 2, np.mean([p.cols[i] for i in g], 0)):
            out |= set(ids)
    return out


def points(b, part, which):
    return [tuple(b.pet.parts[part].verts[i]) for i in picked(b, part, which)]


def shift(b, part, which, by):
    p = b.pet.parts[part]
    for i in picked(b, part, which):
        p.verts[i] = p.verts[i] + Vector(by)


def groups_of(faces):
    """the numbers of the faces that hang together -> [[i, ...], ...]"""
    up = {}

    def top(i):
        while up.setdefault(i, i) != i:
            i = up[i]
        return i
    for g in faces:
        for j in g[1:]:
            up[top(j)] = top(g[0])
    out = {}
    for i, g in enumerate(faces):
        out.setdefault(top(g[0]), []).append(i)
    return list(out.values())


def refine(skin, unit_=1.0, most=90):
    """every piece with sharp edges gets a small bevel, lighter than its faces. unit_ = the creature's size against 7 studs"""
    if not skin.q or all(isinstance(p, Kept) for p in skin.q):
        return skin
    v, f, pieces = islands(skin.q)
    out = F.Skin([], [])
    for ids in pieces:
        keep = [np.asarray(skin.q[i]).view(Kept) for i in ids]
        box = np.sort(np.ptp(np.vstack(keep), 0))
        if isinstance(skin.q[ids[0]], Kept) or len(ids) > most or box[2] < (.16, .34, .60, .95)[LEAN[0]] * unit_:
            out.q += keep
            out.c += [skin.c[i] for i in ids]
            continue
        bm = bmesh.new()
        try:
            at = {}
            for i in ids:
                for j in f[i]:
                    if j not in at:
                        at[j] = bm.verts.new(v[j])
            for i in ids:
                bm.faces.new([at[j] for j in f[i]]).material_index = i % 32000
            bm.normal_update()
            sharp = math.radians(30 if len(ids) <= 16 else 62)
            edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0) > sharp]
            if not edges or any(len(e.link_faces) != 2 for e in bm.edges):
                raise ValueError
            w = min(.20 * max(box[0], .35 * box[1]), .055 * unit_)
            new = set(bmesh.ops.bevel(bm, geom=edges, offset=w, offset_type="OFFSET", segments=1, profile=.5, affect="EDGES", clamp_overlap=True)["faces"])
            q, c, size, was = [], [], {}, {}
            for g in bm.faces:
                p = A([tuple(x.co) for x in g.verts]).view(Kept)
                if len(p) > 2 and g.calc_area() > 1e-8:
                    q.append(p)
                    k = A(skin.c[g.material_index], float)
                    c.append(lighter(k, EDGE) if g in new else k)
                    size[tuple(k)] = size.get(tuple(k), 0) + g.calc_area()
            for i in ids:
                p = A(skin.q[i], float)
                was[tuple(A(skin.c[i], float))] = was.get(tuple(A(skin.c[i], float)), 0) + np.linalg.norm(sum(np.cross(p[j] - p[0], p[j + 1] - p[0]) for j in range(1, len(p) - 1))) / 2
            if not q or (np.sort(np.ptp(np.vstack(q), 0)) < .72 * box)[1:].any() or any(size.get(k, 0) < .25 * s for k, s in was.items() if s > .05 * sum(was.values())):
                raise ValueError                            # a thin star would shrink to a crumb, a thin post would take the colour beside it: it stays as it was
            out.q += q
            out.c += c
        except ValueError:
            out.q += keep
            out.c += [skin.c[i] for i in ids]
        bm.free()
    return out


# ------------------------------------------------------------------------------------------------ horns, claws, teeth

def horn(path, r, n=5, m=5, up=(0, 0, 1), flat=1.0, full=.7):
    """beast_facets.horn with a cuff at its root and a worn tip; its shades lie in TINT"""
    thin = (lambda t: 1 - t ** (1 / (1 - full + 1e-9))) if full else (lambda t: 1 - t)                          # noqa: E731
    if r < .06:                                             # a small tooth: only rounder
        at, k, n = [((0, .35, .72, 1), [1, thin(.35), thin(.72) * 1.05, 0], 5), ((0, .5, 1), [1, thin(.5), 0], 4), ((0, 1), [1, 0], 4)][max(0, LEAN[0] - 1)]
        shade = [-.10, 0, .10]
    elif LEAN[0] > 2 and r < .30:
        at, k, n = (0, .15, .55, 1), [1.08, 1.04, thin(.55), 0], 5
        shade = [-.50, -.12, .24]
    elif LEAN[0] and r < .30:
        at, k = (0, .12, .16, .50, .80, 1), [1.08, 1.12, .97, thin(.50), thin(.80), 0]
        shade, n = [-.50, -.55, -.16, .06, .36], 6 if LEAN[0] < 3 and r > .10 else 5
    else:
        at = (0, .07, .15, .19, .42, .66, .86, 1)
        k = [1.0, 1.12, 1.12, .98, thin(.42), thin(.66), thin(.86), .10 if r > .16 else 0]
        shade, n = [-.45, -.30, -.55, -.26, -.06, .10, .40], max(n, 6)
    c = F.curve(path, 48)
    s = F.loft([c[int(round(t * 48))] for t in at], [(r * q, r * flat * q) if q else 0 for q in k], n, up, 0)
    own = [x for x in shade for _ in range(n)]
    own += [-.3] + ([.45] if k[-1] else [])
    TINT[id(s[1])] = (s[1], (own + [0] * len(s[1]))[:len(s[1])])
    return s


_flip = F.flip


def flip(shape):
    out = _flip(shape)
    if id(shape[1]) in TINT:
        TINT[id(out[1])] = (out[1], TINT[id(shape[1])][1])
    return out


# ------------------------------------------------------------------------------------------------ hair and feathers

STEPS = {"lock": (0, .30, .58, .80), "tuft": (0, .34, .66), "slab": (0, .40, .80), "flame": (0, .26, .50, .74), "feather": (0, .36, .72), "covert": (0, .56)}


def tuft(path, out, wide, high, shape, colours, tone=1.0, ridge=0.0, slant=0.0, part=(0, 1)):
    """one lock or feather: blocks that get narrower step by step, the last one with a smooth, cut tip. Same arguments as _hair.sweep"""
    import _hair as H
    path, out = np.asarray(path, float), np.asarray(out, float)
    s = np.linspace(0, 1, len(path))
    prof = A(H.SHAPES[shape] if isinstance(shape, str) else shape, float)
    cut = [t for t in STEPS.get(shape if isinstance(shape, str) else "lock", STEPS["lock"]) if part[0] - .02 <= t < part[1] - .05] or [part[0]]
    cut[0] = max(cut[0], part[0]) if part[0] > 0 else 0
    cut.append(part[1])
    plume = shape in ("feather", "covert") or LEAN[0] > 0   # there are many of them: four corners instead of six
    if shape == "feather" and len(cut) > 3:                 # two broad blocks, or one when there is little room
        cut = [cut[0], cut[0] + (cut[-1] - cut[0]) * .52, cut[-1]] if LEAN[0] < 2 else [cut[0], cut[-1]]
    elif LEAN[0] > 1 and len(cut) > 3:                      # fewer steps
        cut = [cut[0], cut[0] + (cut[-1] - cut[0]) * .52, cut[-1]] if LEAN[0] < 3 else [cut[0], cut[-1]]
    wide, high = wide * SLIM.get(shape, 1), high * SLIM.get(shape, 1) ** .5
    stiff = shape not in ("feather", "covert")              # a lock is one straight wedge in steps: bent blocks look like splinters
    if stiff:
        high *= 1.35
        p0, p1 = path[0], path[-1]
        path = p0 + (p1 - p0) * s[:, None] + out.mean(0) * (np.sin(s * math.pi) * .10 * np.linalg.norm(p1 - p0))[:, None]
        out = np.tile(unit(out.mean(0)), (len(path), 1))
    line = lambda t, x: A([np.interp(t, s, x[:, i]) for i in range(3)])                                         # noqa: E731
    way = np.gradient(path, axis=0)
    q, c = [], []
    blade = shape in ("feather", "covert")                  # broad to the end, so that neighbours close: a thin tip leaves sky between the feathers of a wing
    around_ = ((1, -.40), (.84, .85), (-.84, .85), (-1, -.40)) if plume else ((1, -.45), (1, .62), (.78, .92), (-.78, .92), (-1, .62), (-1, -.45))
    shade = (.12, .06, .12, -.22) if plume else (-.10, .16, .06, .16, -.10, -.22)
    if shape == "feather":                                  # a rib below: its corners lie in the neighbours and are dark, so without the rib the whole underside of a wing is
        around_, shade = (*around_, (0, -.75)), (.12, .06, .12, -.04, -.04)
    m = len(around_)
    for i, (a, z) in enumerate(zip(cut, cut[1:])):
        last, mid = i == len(cut) - 2 and part[1] > .97, (a + z) / 2
        w = float(np.interp(a + (z - a) * (.35 if last else .5), prof[:, 0], prof[:, 1])) * wide
        h = float(np.interp(a + (z - a) * (.35 if last else .5), prof[:, 0], prof[:, 2])) * high * (1.12 - .10 * i)
        rows = []
        for t, k, e in ((a - .03 * (i > 0), 1, 1), (z, 1, 1)) if not last else ((a - .03, 1, 1), (a + (z - a) * .45, .90, .9), (z - (z - a) * .04, .30 if not stiff else .16, .34)) if not blade else (
                (a - .03, 1, 1), (a + (z - a) * .55, 1, .95), (z, .52, .5)) if len(cut) > 2 else (
                (a, .74, 1), (a + (z - a) * .74, 1.10, .9), (z, .52, .5)) if shape == "feather" else ((a, .70, 1), (a + (z - a) * .55, 1.10, 1), (z, .50, .5)):
            p, d = line(t, path), unit(line(t, way))
            up = unit(line(t, out) - d * (line(t, out) @ d))
            side = np.cross(d, up)
            rows.append([p + side * x * w * k + up * y * h * e for x, y in around_])
        col = np.clip(F.ramp(colours, float(mid)) * tone, 0, 255)
        for j, (r0, r1) in enumerate(zip(rows, rows[1:])):
            if blade and last:                              # each length of the last block has the colour that the carved feather has there: its bands and its tip
                at_ = (.81 if a > .6 else a + (z - a) * .25, .88)[j] if len(cut) > 2 else ((.54, .88) if shape == "feather" else (.3, .85))[j]
                col = np.clip(F.ramp(colours, float(at_)) * tone, 0, 255)
            for k in range(m):
                q.append(A([r0[k], r0[(k + 1) % m], r1[(k + 1) % m], r1[k]]))
                c.append(lighter(col, shade[k] + .10 * (last and j == 1)))
        q += [A(rows[0][::-1]), A(rows[-1])]
        c += [lighter(col, -.15), lighter(col, .26 if last else -.05)]
        n = (len(rows) - 1) * m + 2
        vol = sum(np.dot(p[0], np.cross(p[x], p[x + 1])) for p in q[-n:] for x in range(1, len(p) - 1))
        if vol < 0:
            q[-n:] = [p[::-1] for p in q[-n:]]
    return F.Skin([p.view(Kept) for p in q], [np.clip(x, 0, 255) for x in c])


# ------------------------------------------------------------------------------------------------ closed pieces from rings

def rings(rows, colours, loop=False):
    """a closed solid through rings of places with the same number of corners; colours = one per step between two rings (and, open, for both ends).
    Faces that look up are a little lighter"""
    rows = [A(r, float) for r in rows]
    q, c, n = [], [], len(rows[0])
    for i in range(len(rows) - (not loop)):
        a, b = rows[i], rows[(i + 1) % len(rows)]
        for k in range(n):
            q.append(A([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]))
            c.append(A(colours[i % len(colours)], float))
    if not loop:
        q += [rows[0][::-1], rows[-1]]
        c += [A(colours[0], float), A(colours[-1], float)]
    if sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for p in q for i in range(1, len(p) - 1)) < 0:
        q = [p[::-1] for p in q]
    return F.Skin([p.view(Kept) for p in q], [np.clip(x * (1 + .07 * F.normal(p)[2]), 0, 255) for p, x in zip(q, c)])


def ring_of(n, at, r, u, x, y=None, turn=.5):
    """n corners round a middle, x and y = half widths along r and u"""
    a = 2 * math.pi * (np.arange(n) + turn) / n
    return at + np.outer(np.cos(a) * x, r) + np.outer(np.sin(a) * (x if y is None else y), u)


def join(*skins):
    return F.Skin([q for s in skins for q in s.q], [c for s in skins for c in s.c])


def mirror(s):
    return F.Skin([(np.asarray(q)[::-1] * A((-1, 1, 1))).view(Kept) for q in s.q], list(s.c))


METAL = {"gold": ((168, 98, 26), (246, 178, 48), (255, 226, 126)), "iron": ((54, 60, 84), (124, 136, 168), (206, 218, 240)), "silver": ((112, 124, 168), (204, 214, 240), (255, 255, 255)),
         "leather": ((62, 38, 40), (112, 66, 52), (170, 112, 80)), "night": ((22, 22, 48), (44, 46, 92), (90, 96, 160)), "bronze": ((110, 58, 30), (190, 112, 52), (240, 176, 96))}


def tones(m):
    return [A(c, float) for c in (METAL[m] if isinstance(m, str) else m)]


def stud(at, out, r, metal="gold", n=6, high=.62):
    """a rivet with a rim and a round head"""
    d, m, l = tones(metal)
    out = unit(out)
    x = unit(np.cross(out, (0, 0, 1) if abs(out[2]) < .9 else (0, 1, 0)))
    y = np.cross(out, x)
    at = A(at, float)
    return rings([ring_of(n, at - out * r * .5, x, y, r), ring_of(n, at + out * r * .16, x, y, r), ring_of(n, at + out * r * .22, x, y, r * .66), ring_of(n, at + out * r * high, x, y, r * .34)], [d, m, m, l])


def jewel(at, out, r, colour, metal="gold", n=8, up=(0, 0, 1), long=1.0):
    """a cut stone in a setting: -> (setting with four claws, the stone). long = its height against its width"""
    d, m, l = tones(metal)
    at, out = A(at, float), unit(out)
    x = unit(np.cross(up, out)) if abs(unit(up) @ out) < .95 else unit(np.cross((0, 1, 0), out))
    y = np.cross(out, x)
    ro = lambda k, z: ring_of(n, at + out * z * r, x, y, r * k, r * k * long)                                     # noqa: E731
    set_ = [rings([ro(1.30, -.5), ro(1.34, .10), ro(1.22, .26), ro(1.0, .28), ro(.98, -.5)], [d, l, m, d, d], loop=True)]
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        w = x * math.cos(a) + y * math.sin(a) * long
        t = unit(np.cross(out, w))
        p = at + w * r
        set_.append(rings([[p + t * s * r * .14 + w * e * r + out * z * r for s, z in ((-1, .1), (1, .1), (1, h), (-1, h))] for e, h in ((.26, .30), (.02, .46), (-.22, .50))], [m, l]))
    c = A(colour, float)
    stone = rings([ro(1.0, -.3), ro(1.0, .20), ro(.62, .52)], [lighter(c, -.25), lighter(c, .12), lighter(c, .45)])
    return join(*set_), stone


def link(at, way, out, long, wide, r, metal="iron"):
    """one round link of a chain, eight-cornered"""
    d, m, l = tones(metal)
    way, out = unit(way), unit(out)
    side = np.cross(way, out)
    rows = []
    m_, sect = (10, ((1, 0), (0, 1), (-1, 0), (0, -1))) if LEAN[0] < 2 else (8, ((1, -.5), (0, .9), (-1, -.5)))
    for i in range(m_):
        a = 2 * math.pi * (i + .5) / m_
        e = way * math.cos(a) * long / 2 + side * math.sin(a) * wide / 2
        w = unit(way * math.cos(a) * wide + side * math.sin(a) * long)
        rows.append([A(at, float) + e + w * r * x + out * r * y for x, y in sect])
    s = rings(rows, [m], loop=True)
    s.c = [np.clip(F.ramp([(-1, d), (.1, m), (1, l)], float(F.normal(q)[2] * .7 + F.normal(q)[1] * -.3)), 0, 255) for q in s.q]
    return s


def chain(path, long=.26, wide=.17, r=.034, metal="iron", out=(0, -1, 0)):
    """links along a line, every second one turned by a quarter"""
    p = A(path, float)
    gone = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = max(2, int(round(gone[-1] / (long * .72))))
    at = lambda t: A([np.interp(t, gone, p[:, i]) for i in range(3)])                                            # noqa: E731
    got = []
    for i in range(n):
        t = gone[-1] * (i + .5) / n
        w = unit(at(min(t + .05, gone[-1])) - at(max(t - .05, 0)))
        o = unit(A(out, float) - w * (A(out, float) @ w))
        got.append(link(at(t), w, o if i % 2 else np.cross(w, o), long, wide, r, metal))
    return join(*got)


def square(at, x, y, hx, hy, cut):
    """the eight corners of a square with cut corners; hx, hy = half its sides"""
    return [at + x * a + y * b for a, b in ((hx, -hy + cut), (hx, hy - cut), (hx - cut, hy), (-hx + cut, hy), (-hx, hy - cut), (-hx, -hy + cut), (-hx + cut, -hy), (hx - cut, -hy))]


def cuff(lo, hi, body="leather", trim="gold", thick=.09, rim=.055, stitches=True, buckle=True, front=(0, -1, 0), rivets=True, tilt=0.0):
    """a cuff made for a square leg: a strap with a rim above and below, a buckle in front, rivets, a row of stitches. lo, hi = corners of the box that it goes round
    (the cubes of the leg between two heights)"""
    lo, hi = A(lo, float), A(hi, float)
    mid, (hx, hy, hz) = (lo + hi) / 2, (hi - lo) / 2
    d, m, l = tones(body)
    X, Y, Z = np.eye(3)
    t = thick
    ro = lambda z, g: square(mid + Z * z, X, Y, hx + g, hy + g, .32 * min(hx, hy))                               # noqa: E731
    got = [rings([ro(-hz, -.06), ro(-hz, t), ro(hz, t), ro(hz, -.06)], [d, m, d, d], loop=True)]
    dt, mt, lt = tones(trim)
    for e in (-1, 1):
        z = e * (hz - rim * .2)
        if LEAN[0] > 1:
            got.append(rings([ro(z - rim, -.05), ro(z - rim, t + rim), ro(z + rim, t + rim), ro(z + rim, -.05)], [dt, lt, dt, dt], loop=True))
            continue
        got.append(rings([ro(z - rim, -.05), ro(z - rim, t + rim * .7), ro(z - rim * .4, t + rim * 1.25), ro(z + rim * .4, t + rim * 1.25), ro(z + rim, t + rim * .7), ro(z + rim, -.05)], [dt, mt, lt, mt, dt, dt], loop=True))
    f = unit(front)
    x = np.cross(f, Z)
    reach = abs(f @ A((hx, hy, 0))) + t
    face = mid + f * reach
    wide = abs(x @ A((hx, hy, 0)))
    if stitches and LEAN[0] < 2:
        for s in (-1, 1):
            for i in range(3):
                p = face + x * s * wide * (.50 + .17 * i)
                got.append(rings([[p + x * a * .035 + Z * b * hz * .10 + f * o for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o in (-.02, .018)], [l]))
    if buckle:
        b = hz * .74
        fr = lambda k, o: [face + x * a * b * 1.05 * k + Z * c * b * k + f * o for a, c in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]      # noqa: E731
        got.append(rings([fr(1.0, -.02), fr(1.0, .07), fr(.88, .10), fr(.62, .07), fr(.62, -.02)], [dt, lt, mt, dt, dt], loop=True))
        got.append(rings([[face + x * a + Z * c * b * .13 + f * o for a, c, o in ((s, -1, .05), (s, 1, .05), (s, 1, h), (s, -1, h))] for s, h in ((-b * .95, .115), (0, .15), (b * .55, .10))], [lt]))
    if rivets:
        for s in (-1, 1):
            for w in (-1, 1):
                got.append(stud(mid + X * s * (hx + t) + Y * w * hy * .42, (s, 0, 0), min(.32 * hz, .07), trim))
    return join(*got)


def turned(at, way, prof, colours, n=10, up=(0, 0, 1)):
    """a piece turned on a lathe: prof = [(along, radius), ...], from the outside to the inside of a ring or from end to end"""
    w = unit(way)
    x = unit(np.cross(w, up if abs(w @ unit(up)) < .9 else (0, 1, 0)))
    return [ring_of(n, A(at, float) + w * a, x, np.cross(w, x), r) for a, r in prof], colours


def shackle(at, way, r, high, metal="iron", lock=(0, -1, 0)):
    """an iron ring round a round shank: two rims, a hinge behind, a lock with a keyhole in front"""
    d, m, l = tones(metal)
    h = high / 2
    rows, cols = turned(at, way, [(-h, r * .86), (-h, r * 1.16), (-h * .72, r * 1.26), (-h * .42, r * 1.16), (h * .42, r * 1.16), (h * .72, r * 1.26), (h, r * 1.16), (h, r * .86)], [d, l, m, d, m, l, m, d])
    got = [rings(rows, cols, loop=True)]
    w = unit(way)
    f = unit(A(lock, float) - w * (A(lock, float) @ w))
    x = np.cross(w, f)
    box = lambda c, sx, sy, o0, o1, col: rings([[A(at, float) + f * o + x * a * sx * k + w * (b * sy * k + c) for a, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))] for o, k in o0], col)       # noqa: E731
    got.append(box(0, r * .50, high * .62, ((r * .9, 1), (r * 1.42, 1), (r * 1.52, .84)), None, [m, l]))
    got.append(box(high * .06, r * .13, r * .13, ((r * 1.5, 1), (r * 1.56, 1)), None, [d * .5]))
    got.append(box(-high * .16, r * .06, high * .16, ((r * 1.5, 1), (r * 1.56, 1)), None, [d * .5]))
    hinge = [-f * r * 1.24 + w * a for a in (-h * .95, h * .95)]
    got.append(rings(*turned(A(at, float) - f * r * 1.24, w, [(-h * 1.05, r * .16), (-h * .4, r * .20), (h * .4, r * .20), (h * 1.05, r * .16)], [l, m, l], 6)))
    return join(*got)


def scale(at, out, down, long, wide, metal="gold", thick=.07):
    """a feather of metal: a rim, a groove, a raised middle with a ridge. at = the middle of its upper edge"""
    d, m, l = tones(metal)
    out = unit(out)
    down = unit(A(down, float) - out * (A(down, float) @ out))
    x = np.cross(down, out)
    line = A([(-1, .0), (1, .0), (1.0, .56), (.62, .84), (0, 1.0), (-.62, .84), (-1.0, .56)])
    mid = A((0, .46))
    row = lambda k, z: [A(at, float) + x * p[0] * wide + down * p[1] * long + out * z * thick for p in mid + (line - mid) * k]       # noqa: E731
    return rings([row(1, -.7), row(.93, .9), row(.74, .40), row(.44, 1.1)], [l, m, F.mix(m, l, .35)])


def panel(at, out, r, light, bed="night", metal="gold", seed=1, up=(0, 0, 1), long=1.0):
    """a window of light in a body: a bed, a thin metal rim, a plate of light with cut edges -> (what is solid, the light)"""
    d, m, l = tones(bed)
    dm, mm, lm = tones(metal)
    out = unit(out)
    x = unit(np.cross(up, out)) if abs(unit(up) @ out) < .95 else A((1.0, 0, 0))
    y = np.cross(out, x)
    rnd = np.random.default_rng(seed)
    a = 2 * math.pi * (np.arange(6) + rnd.uniform(-.22, .22, 6)) / 6
    k = rnd.uniform(.84, 1.14, 6) * r
    ro = lambda q, z: A(at, float) + np.outer(np.cos(a) * k * q, x) + np.outer(np.sin(a) * k * q * long, y) + out * z * r      # noqa: E731
    frame = rings([ro(1.34, -.7), ro(1.34, .12), ro(1.20, .24), ro(1.06, .24), ro(1.0, .10), ro(1.0, -.7)], [m, l, mm, lm, dm, d], loop=True)
    glow = rings([ro(1.02, -.4), ro(1.02, .10), ro(.80, .26)], [light])
    return frame, glow


def bell(at, r, metal="gold", n=12):
    """a hanging bell with a ring, a shoulder, two raised bands, a heavy lip and a hollow -> (the bell, its clapper)"""
    d, m, l = tones(metal)
    at = A(at, float)
    X, Y, Z = np.eye(3)
    ro = lambda z, k: ring_of(n, at + Z * z * r, X, Y, r * k)                                                     # noqa: E731
    prof = [(.0, .16), (-.06, .34), (-.22, .54), (-.40, .60), (-.42, .67), (-.52, .67), (-.54, .61), (-.92, .70), (-.94, .78), (-1.03, .79), (-1.06, .74), (-1.24, .95), (-1.38, 1.02), (-1.46, .96), (-1.40, .80), (-1.05, .56), (-.6, .45)]
    cols = [l, l, m, d, l, m, d, m, l, m, d, m, l, d, d, d]
    body = [rings([ro(*q) for q in prof], [A(c) for c in cols]), link(at + Z * r * .16, Z, Y, r * .52, r * .46, r * .09, metal)]
    clap = rings([ring_of(8, at + Z * z * r, X, Y, r * k) for z, k in ((-1.2, .07), (-1.36, .10), (-1.44, .22), (-1.62, .24), (-1.72, .12))], [WHITE])
    return join(*body), clap


# ------------------------------------------------------------------------------------------------ what every head needs after the cubes

def thin(b, part, which, k):
    """makes the loose pieces for which which(middle, colour, height) holds slimmer round their own upright axis"""
    p = b.pet.parts[part]
    v = A([tuple(q) for q in p.verts])
    for g in groups_of(p.faces):
        ids = sorted({j for i in g for j in p.faces[i]})
        w = v[ids]
        lo, hi = w.min(0), w.max(0)
        if which((lo + hi) / 2, np.mean([p.cols[i] for i in g], 0), hi[2] - lo[2]):
            o = np.argsort(w[:, 2])
            n = max(1, len(o) // 4)
            a, z = w[o[:n]].mean(0), w[o[-n:]].mean(0)
            for i, q in zip(ids, w):
                c = a + (z - a) * (q[2] - a[2]) / max(z[2] - a[2], 1e-6)
                p.verts[i] = Vector((c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k, q[2]))


def teeth(b, M, sockets):
    """no tooth floats and none drowns: each one is moved along its head's upright until its root is in the cubes and its point is out of them; what finds no hold goes"""
    parts = b.pet.parts
    for name in list(b.pet.order):
        p = parts[name]
        if p.kind != "face" or not p.faces or p.parent not in M or name not in (p.parent + "Face", p.parent + "Teeth") or not p.parent.startswith(("Head", "Jaw", "TwinHead", "TwinJaw")):
            continue                                        # a mane, a whisker, a tusk of its own part, a veil: not teeth
        B = M[p.parent]
        up = -1 if p.parent.startswith("Jaw") else 1
        v = A([tuple(q) for q in p.verts])
        full = lambda q: (lambda c: (c >= 0).all() and (c < B.solid.shape).all() and B.solid[tuple(c)])(np.floor((q - B.lo) / B.h).astype(int))      # noqa: E731, B023
        gone, head = set(), parts[p.parent]
        near = BVHTree.FromPolygons([tuple(q) for q in head.verts], head.faces).find_nearest

        def rooted(q):
            """in or on a hard piece of the head, a beak for example"""
            at, n, _, d = near(Vector(q))
            return d < .6 * B.h or (Vector(q) - at).dot(n) < 0                                                  # noqa: B023
        for g in groups_of(p.faces):
            ids = sorted({j for i in g for j in p.faces[i]})
            w = B.into(v[ids])
            mid = v[ids].mean(0)
            if any(np.linalg.norm(mid - s[2]) < np.ptp(s[1], 0).max() * .6 for s in sockets):
                continue                                    # the ball of an eye
            z = w[:, 2] * up
            high, wide_ = np.ptp(z), max(np.ptp(w[:, 0]), np.ptp(w[:, 1]))
            if high < wide_ * .55:
                continue                                    # a tongue, a palate
            root, tip = w[z > z.max() - .12 * high].mean(0), w[z < z.min() + .1 * high].mean(0)
            step, found = np.zeros(3), False
            for d in np.arange(0, 3.6, .2) * B.h:
                if full(root + (0, 0, up * (d + .15 * B.h))):
                    step, found = A((0, 0, up * d)), True
                    break
            if not found:
                for d in np.arange(.2, 2.6, .2) * B.h:
                    q = A((-np.sign(root[0]) * d, 0, 0))
                    if full(root + q + (0, 0, up * .15 * B.h)):
                        step, found = q, True
                        break
            if not found and rooted(B.back(root)):
                continue                                    # it stays where it is
            for d in np.arange(0, 3.1, .2) * B.h:           # its point has to look out
                if found and not full(tip + step - (0, 0, up * d)):
                    step = step - A((0, 0, up * d))
                    break
            else:
                found = False
            if not found:
                print("LOST", name, "a piece of", np.round(np.ptp(w, 0), 2).tolist(), "at", np.round(mid, 2).tolist())
                gone |= set(g)
                continue
            for i, q in zip(ids, w):
                p.verts[i] = Vector(B.back(q + step))
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [q for i, q in enumerate(getattr(p, k)) if i not in gone])


def seat(skin, B):
    """a piece built in the space of a turned grid (a head: B.box(), B.snout and the sockets are in it) set into the world"""
    return F.Skin([B.back(np.asarray(q)).view(Kept) for q in skin.q], list(skin.c))


def beam(a, z, out, up, thick, high, colour):
    """a bar with broken edges from a to z that lies on a surface: out = away from it"""
    a, z, o, u = A(a, float), A(z, float), unit(out), unit(up)
    sec = ((-.5, -.5), (.62, -.5), (1.0, -.22), (1.0, .22), (.62, .5), (-.5, .5))
    row = lambda p, k: [p + o * x * thick * k + u * y * high * k for x, y in sec]                               # noqa: E731
    w = unit(z - a) * min(thick, high) * .4
    s = rings([row(a, .72), row(a + w, 1), row(z - w, 1), row(z, .72)], [colour])
    s.c = [lighter(c, .16) if F.normal(q) @ (o + u) > .9 else c for q, c in zip(s.q, s.c)]
    return s


def snouts(b, M):
    """what the cubes of a snout cannot show: a lip line round a small one, a rim and a dark hole for each nostril (not on a creature that has a nose or a beak)"""
    for name, B in M.items():
        s = getattr(B, "snout", None)
        if not s:
            continue
        base = A(s["base"], float)
        w, t, y = s["x1"] - s["x0"], s["z1"] - s["z0"], s["y0"]
        if s["small"]:
            lip, h = lighter(base, -.42), B.h * .62
            for e in (-1, 1):
                x = s["x1"] if e > 0 else s["x0"]
                b.put(name, seat(beam((x, y - .1 * h, s["z0"] + h * .5), (s["wide"] * e / 2 + (s["x0"] + s["x1"]) / 2, s["y1"], s["z0"] + h * .5), (e, 0, 0), (0, 0, 1), h * .55, h, lip), B), studs=False)
            b.put(name, seat(beam((s["x0"] - .3 * h, y, s["z0"] + h * .5), (s["x1"] + .3 * h, y, s["z0"] + h * .5), (0, -1, 0), (0, 0, 1), h * .55, h, lip), B), studs=False)
        if not s["nosed"]:
            r = min(.15 * w, .19 * t)
            for e in (-1, 1):
                c = A(((s["x0"] + s["x1"]) / 2 + e * .25 * w, y, s["z1"] - .36 * t))
                b.put(name, seat(hole(c, (0, -1, 0), r, lighter(base, .14), turn=22 * e), B), studs=False)


def hole(at, out, r, colour, turn=0):
    """a nostril: a raised rim and a dark hole, a little higher than wide and leaning"""
    o = unit(out)
    x = unit(np.cross((0, 0, 1), o)) if abs(o[2]) < .9 else A((1.0, 0, 0))
    y = np.cross(o, x)
    t = math.radians(turn)
    x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t)
    ro = lambda k, z: ring_of(8, A(at, float) + o * z * r, x, y, r * k, r * k * 1.3)                              # noqa: E731
    return join(rings([ro(1.35, -.6), ro(1.35, .16), ro(1.1, .46), ro(.78, .40), ro(.66, -.6)], [colour, lighter(colour, .25), colour, lighter(colour, -.4), colour], loop=True), rings([ro(.74, -.6), ro(.70, .06)], [(14, 10, 22)]))


def nose(b, B, name, colour, wide=.92, high=.52):
    """a nose of its own on the front of a snout, with both nostrils (the pad of a dog, a lion, a kangaroo)"""
    s = B.snout
    c, w, t = (s["x0"] + s["x1"]) / 2, (s["x1"] - s["x0"]) * wide / 2, (s["z1"] - s["z0"]) * high
    y, z, d = s["y0"], s["z1"] + .12 * B.h, max(.7 * B.h, .10 * w)
    pts = [(c + e * w * k, y + o * d, z - t * q) for e in (-1, 1) for k, o, q in ((.72, 1.4, -.02), (1, 1.2, .36), (.42, 1.2, 1.0), (.62, -1.0, .08), (.88, -.9, .42), (.34, -.8, .92), (.60, .4, -.06))]
    pad = refine(F.bare([F.hull(pts)]).paint(lambda p, n: F.mix(A(colour, float) * .8, lighter(colour, .22), np.clip(.45 + .55 * n[:, 2], 0, 1))), 1.0)
    b.put(name, seat(pad, B), *[seat(hole((c + e * w * .44, y - .95 * d, z - t * .50), (e * .25, -1, 0), .17 * w, lighter(colour, .12), 24 * e), B) for e in (-1, 1)], studs=False)


# ------------------------------------------------------------------------------------------------ armour and what hangs on it

def plate(at, out, down, wide, long, metal="silver", thick=.07, point=.0, ridge=True, rivets=True):
    """a plate with a rim, a sunken field, a ridge down its middle and a rivet in each corner. at = the middle of its upper edge, wide = half its width, point = how far
    its lower edge runs out into a point"""
    d, m, l = tones(metal)
    o = unit(out)
    dn = unit(A(down, float) - o * (A(down, float) @ o))
    x = np.cross(dn, o)
    line = A([(-.72, 0), (.72, 0), (1, .14), (1, .84), (.66, 1), (0, 1 + point), (-.66, 1), (-1, .84), (-1, .14)])
    mid = A((0, .5))
    row = lambda k, z, g=1.0: [A(at, float) + x * p[0] * wide + dn * p[1] * long + o * z * thick for p in mid + (line - mid) * A((k, 1 - (1 - k) * g))]      # noqa: E731
    g = wide / long
    got = [rings([row(1, -1.0), row(1, .55), row(.90, 1.0, g), row(.80, .95, g), row(.74, .35, g)], [d, l, l, d, m])]
    if ridge:
        c = lambda q, w, z: [A(at, float) + dn * long * q + x * e * w * wide + o * thick * y for e, y in ((-1, .2), (0, z), (1, .2))]       # noqa: E731
        got.append(rings([c(.16, .10, .9), c(.5, .24, 1.7), c(.84 + point * .6, .08, .8)], [F.mix(m, l, .45)]))
    if rivets and LEAN[0] < 3:
        for a, q in ((-.80, .15), (.80, .15), (-.80, .82), (.80, .82)):
            got.append(stud(A(at, float) + x * a * wide + dn * q * long + o * thick * .8, o, min(.10 * wide, .05), metal, 6))
    return join(*got)


def lames(at, out, down, wide, long, count=3, metal="silver", thick=.07, lean=.16):
    """plates that overlap down a shoulder, a haunch, a neck or a tail like the armour of a crab, the upper one on top"""
    o, dn = unit(out), unit(down)
    got = []
    for i in range(count):
        k = 1 - .10 * i
        got.append(plate(A(at, float) + dn * long * .70 * i - o * thick * .25 * i, o + dn * -lean, dn, wide * k, long, metal, thick, .16 if i == count - 1 else .06, i == 0 or count < 3, i == 0))
    return join(*got)


def collar(lo, hi, body="leather", trim="gold", hang=None, drop_=.10):
    """a cuff for a neck with a ring in front; hang = (setting, stone) of jewel(), or a (bell, clapper), already set at the place that ring_place() gives"""
    at = ring_place(lo, hi)
    return join(cuff(lo, hi, body, trim, .10, .06, buckle=False), link(at, (0, 0, 1), (0, -1, 0), .30, .30, .05, trim))


def ring_place(lo, hi):
    lo, hi = A(lo, float), A(hi, float)
    return A(((lo[0] + hi[0]) / 2, lo[1] - .20, lo[2] - .06))


def aside(path):
    """the axis that a line runs along least: loft() needs one that is never the line's own direction"""
    d = np.diff(A(path, float), axis=0)
    d = np.abs(d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12)).max(0)
    return tuple(np.eye(3)[int(np.argmin(d))])


def ringed_horn(path, r, colour, count=5, tip=.72, metal=None):
    """a hero's horn: a cuff at the root (of metal when `metal` is given), `count` rings that stand closer towards the root, a worn light tip"""
    c = F.curve(path, 60)
    at = lambda t: c[int(round(t * 60))]                                                                         # noqa: E731
    wide = lambda t: 1 - t ** 2.2                                                                                # noqa: E731
    ts, ks, cols = [0, .05, .09], [1.18, 1.18, .98], [-.5, -.5, -.3]
    for i in range(count):
        t = .09 + (tip - .09) * ((i + 1) / count) ** 1.15
        p = .09 + (tip - .09) * (i / count) ** 1.15
        ts += [p + (t - p) * .80, t]
        ks += [wide(t) * 1.13, wide(t) * .93]
        cols += [-.22 + .30 * i / count, -.42]
    ts += [tip + (1 - tip) * .6, 1]
    ks += [wide(tip + (1 - tip) * .6), .04]
    cols += [.22, .45]
    s = F.loft([at(t) for t in ts], [r * k for k in ks], 7, aside(c), 0)
    own = [x for x in cols for _ in range(7)]
    k = F.bare([s])
    base = A(colour, float)
    k.c = [lighter(base, (own + [0] * len(k.q))[i]) for i in range(len(k.q))]
    if metal:
        d, m, l = tones(metal)
        k.c = [l if i < 7 else m if i < 14 else q for i, q in enumerate(k.c)]
    return F.Skin([np.asarray(q).view(Kept) for q in k.q], k.c)


def claw(path, r, colour, up=None):
    """a claw with a cuticle and a worn tip (the builders' own claws already become this by themselves)"""
    s = horn(path, r, up=up or aside(path), full=.45)
    k = F.bare([s])
    return F.Skin([np.asarray(q).view(Kept) for q in k.q], [np.clip(lighter(colour, t), 0, 255) for t in TINT[id(s[1])][1]])


tooth = claw


# ------------------------------------------------------------------------------------------------ eyes

def eyes(b, size=1.12, pupil="slit", fierce=1.0):
    """gives every head real eyes in the place of its slits of light. New parts: Eye<L|R> (rim of the iris, pupil, points of light; it slides to look) and
    Eye<L|R>Glow (the iris). Lid<L|R> stays the closed lid. -> [(name of the head, outline of the socket, middle, direction), ...] for the cubes"""
    parts, got = b.pet.parts, []
    lids = [n for n in list(b.pet.order) if parts[n].kind == "lid" and n[:4] in ("LidL", "LidR") and parts[n].faces]      # not every part that hides is an eyelid
    mids = {n: np.mean([tuple(q) for q in parts[n].verts], 0) for n in lids}
    for name in lids:
        p = parts[name]
        tag = name[3:]
        twin = "Lid" + ("R" if tag[0] == "L" else "L") + tag[1:]
        v = A([tuple(q) for q in p.verts])
        mid = (v.min(0) + v.max(0)) / 2
        way = getattr(p, "way", None)
        if way is None:
            m = A([np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]) for f in p.faces])
            n, area = m.sum(0), np.linalg.norm(m, axis=1)
            if np.linalg.norm(n) > .3 * area.sum():
                n = unit(n)                                 # the patch has no back: what is left over looks out of the face
            else:                                           # a closed plate: its broadest side that does not look up or down, away from the middle of the head
                side = m / np.maximum(area, 1e-12)[:, None]
                n = side[int(np.argmax((area * (np.abs(side @ side.T) > .97)).sum(1) * (np.abs(side[:, 2]) < .6)))]
                q = parts[p.parent] if p.parent in parts and parts[p.parent].verts else None
                back = mid - np.mean([tuple(x) for x in q.verts], 0) if q else A((0, -1.0, 0))
                way = (n if n @ back > 0 else -n), mid
        elif len(way) == 3:                                 # only a direction
            way = unit(way), mid
        if way is not None:                                 # the builder or the creature's own file said how one looks into this eye; the patch itself may run round a corner
            n, at = way
            g = [(np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]), v[list(f)].mean(0)) for f in p.faces]
            flat = [(np.linalg.norm(m), c @ n) for m, c in g if m @ n > .6 * np.linalg.norm(m)]
            deep_ = sum(a * d for a, d in flat) / sum(a for a, _ in flat) if flat else mid @ n
            mid = at + n * (deep_ - at @ n)
        out = mids[name] - mids[twin] if twin in mids else A((1.0 if tag[0] == "L" else -1.0, 0, 0))
        r = unit(out - n * (out @ n))
        u = np.cross(n, r)
        u = u if u[2] > 0 else -u
        x, y = (v - mid) @ r / 1.12, (v - mid) @ u / 1.12
        N = (14, 14, 12, 8)[LEAN[0]]
        ang = 2 * math.pi * (np.arange(N) + .5) / N
        pts = np.c_[x, y]
        # the outline as seen from its middle: the farthest reach of the patch in 18 directions, evened out
        W, Q = np.ptp(x) / 2, max(np.ptp(y) / 2, .42 * np.ptp(x) / 2)
        sup = lambda a: max(pts @ A((math.cos(a), math.sin(a))))                                                # noqa: E731
        rho = []
        for a in ang:
            d = A((math.cos(a), math.sin(a)))
            rho.append(min(sup(t) / max(d @ A((math.cos(t), math.sin(t))), 1e-6) for t in np.radians(np.arange(0, 360, 6)) if d @ A((math.cos(t), math.sin(t))) > .1))
        px, py = np.cos(ang) * rho, np.sin(ang) * rho
        py = py * Q / max(np.ptp(py) / 2, 1e-6)
        W, Q = W * size, Q * size
        px, py = px * size, py * size
        ro = lambda kx, ky, z: mid + np.outer(px * kx, r) + np.outer(py * ky, u) + n * z * W                      # noqa: E731, B023
        head, colour = p.parent, A(p.cols[0], float)
        glow = next((g for g in b.pet.order if parts[g].kind == "glow" and parts[g].parent == head), None)
        light = A(parts[glow].glow if glow and getattr(parts[glow], "glow", None) is not None else (120, 230, 255), float)
        dark = A((20, 16, 34), float)
        # the old slit of light goes
        for g in [g for g in b.pet.order if parts[g].kind == "glow" and parts[g].parent == head]:
            P = parts[g]
            w = A([tuple(q) for q in P.verts]) if P.verts else np.zeros((0, 3))
            drop = set()
            for ids in groups_of(P.faces):
                m = w[sorted({j for i in ids for j in P.faces[i]})]
                m = (m.min(0) + m.max(0)) / 2 - mid
                if abs(m @ r) < W * .8 and abs(m @ u) < Q and abs(m @ n) < W:
                    drop |= set(ids)
            for k in ("faces", "cols", "uvs"):
                setattr(P, k, [q for i, q in enumerate(getattr(P, k)) if i not in drop])
        # rim, floor, ball
        put = lambda part, *s: b.put(part, *s, studs=False)                                                    # noqa: E731
        edge = lighter(colour, .18)
        if LEAN[0] < 3:
            put(head, rings([ro(1.80, 2.02, -.70), ro(1.80, 2.02, .10), ro(1.70, 1.88, .20), ro(1.52, 1.66, .16), ro(1.46, 1.58, .02), ro(1.46, 1.58, -.70)], [colour, lighter(colour, .08), edge, dark, dark, dark], loop=True))
        else:
            put(head, rings([ro(1.80, 2.02, -.70), ro(1.76, 1.96, .18), ro(1.50, 1.64, .16), ro(1.46, 1.58, -.70)], [colour, edge, dark, dark], loop=True))
        put(head, rings([ro(1.50, 1.62, -.70), ro(1.50, 1.62, -.10)], [dark]))
        deep = F.mix(light, dark, .84)
        face = head + "Face"
        if face not in parts:
            b.part(face, head, "face")
        put(face, rings([ro(1.40, 1.50, -.22), ro(1.32, 1.40, -.02), ro(1.02, 1.06, .09), ro(.55, .55, .13)], [dark, F.mix(light, dark, .72), deep, deep]))
        if glow:                                            # a thin line of light between rim and ball; when it has to be lean only where the glow part would be empty without it
            line_ = [ro(1.47, 1.59, -.16), ro(1.47, 1.59, .01), ro(1.40, 1.50, .01), ro(1.40, 1.50, -.16)]       # well above the floor of the socket, below its rim
            if LEAN[0] > 2:
                line_ = [line_[0], line_[1], line_[2]]
            if LEAN[0] < 3 or len(parts[glow].faces) in (0, N * 6):
                put(glow, rings(line_, [light], loop=True))
        # iris, pupil, points of light
        eye = "Eye" + tag
        R = Q * 1.0
        c = mid - r * W * .10 - u * Q * .02
        b.part(eye, head, "face", None, tuple(c + n * W * .12))
        b.part(eye + "Glow", eye, "glow", None, tuple(c + n * W * .12), light)
        disc = lambda k, z, m=(12, 12, 10, 8)[LEAN[0]], ky=None, at=c: ring_of(m, at + n * z * W, r, u, R * k, R * (ky or k))           # noqa: E731, B023
        put(eye + "Glow", rings([disc(1.0, -.02), disc(1.0, .16), disc(.90, .20)], [light]))
        put(eye, rings([disc(1.18, .0), disc(1.18, .13), disc(1.08, .21), disc(.95, .19), disc(.95, .0)], [dark], loop=True))
        star = A([c + n * z * W + (r * math.cos(a) + u * math.sin(a)) * R * k for z in (.17, .215) for a, k in ((math.pi * i / 7, .80 if i % 2 else .54) for i in range(14))])
        put(eye, rings([star[:14], star[14:]], [F.mix(light, dark, .42)]))
        px_, py_ = {"slit": (.20, .84), "round": (.40, .42), "wide": (.62, .24)}[pupil]
        put(eye, rings([disc(px_, .17, 8, py_), disc(px_, .235, 8, py_), disc(px_ * .7, .25, 8, py_ * .8)], [dark]))
        for dx, dy, k in ((.36, .40, .22), (-.34, -.42, .10))[:2 if LEAN[0] < 3 else 1]:
            put(eye, rings([ring_of(6, c + r * R * dx + u * R * dy + n * z * W, r, u, R * k) for z in (.2, .29)], [WHITE]))
        # the lids: a heavy upper one that hangs low at the nose, a narrow lower one
        top, low = [], []
        xs = np.linspace(-1.72, 1.72, 6 if LEAN[0] < 3 else 5) * (np.ptp(px) / 2)
        ox = (px.max() + px.min()) / 2
        o = np.argsort(px)
        up_, dn = [i for i in o if py[i] >= 0], [i for i in o if py[i] < 0]
        for x_ in xs:
            q = (x_ + ox) / 1.76
            yt, yb = np.interp(q, px[up_], py[up_]) * 1.92, np.interp(q, px[dn], py[dn]) * 1.92
            t = (x_ / (np.ptp(px) / 2) / 1.72 + 1) / 2     # 0 at the nose, 1 outside
            hang = min(yt - .10 * Q, Q * (1.10 - .90 * fierce + (.30 + .55 * fierce) * t))
            at = mid + r * (x_ + ox)
            top.append([at + u * a + n * z * W for a, z in ((yt + .16 * Q, -.5), (yt + .22 * Q, .24), (yt - .02 * Q, .42), (hang + .10 * Q, .40), (hang, .32), (hang + .05 * Q, .0))])
            low.append([at + u * a + n * z * W for a, z in ((yb - .12 * Q, -.5), (yb - .16 * Q, .18), (yb + .02 * Q, .27), (yb + .24 * Q, .24), (yb + .22 * Q, .0))])
        for rows, cols in ((top, [lighter(colour, -.08), lighter(colour, .20), colour, lighter(colour, .34), dark, dark]), (low, [lighter(colour, -.16), lighter(colour, .10), lighter(colour, .26), dark, dark])):
            s = rings(rows, [colour])
            m = len(rows[0])
            s.c = [A(cols[i % m], float) for i in range(len(s.q) - 2)] + [colour, colour]
            put(head, s)
        # the closed lid
        p.verts, p.faces, p.cols, p.uvs = [], [], [], []
        p.__dict__["seen"] = {}
        put(name, rings([ro(1.44, 1.56, -.05), ro(1.38, 1.46, .24), ro(.85, .88, .31), ro(.80, .20, .33)], [lighter(colour, -.1), colour, lighter(colour, .10), lighter(colour, .2)]))
        p.offs = [tuple(n) for _ in p.verts]
        got.append((head, ro(1.80, 2.02, 0.0), mid, n))
    return got
