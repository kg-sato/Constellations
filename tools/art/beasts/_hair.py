"""Hair, fur, tails, flames and feathered wings for the creatures (owner, 2026-12-27: "you dont have the ability to accurately recreate hair").

Why the good examples read as hair, and what this file does about it:
- Hair is one closed MASS. So everything starts from a dark under-volume (volume()), and no gap ever shows the body.
- Locks LIE on that mass and follow one flow, back and down from a parting. They never stand on it like the rays of a sun. Here each lock is
  combed over the surface step by step, its root sunk in, its tip just above the roots of the next row, like the slates of a roof.
- Locks are wide (1:2 to 1:4), thick, with a ridge, widest in the middle, in three sizes, a little S-shaped, and every neighbour overlaps.
- The colour runs from a dark root to a light tip, so that each lock stands out from the one below it.
- A wing is a strong bent arm, small coverts over it, then broad flight feathers that overlap like the slats of a blind: one closed surface.

    import _hair as H          (the folder of the creature files is on the path once this line stands above: sys.path.insert(0, os.path.dirname(__file__)))

Hints: few rings of LONG locks (about 2 units) read as hair, many short ones as a pine cone; "lock" is the style for manes and hair, "slab" for the wool of ox, ram and mammoth.
An odd number in a ring puts one lock on the parting, an even number leaves the volume bare there. Give a wing a pitch of 40 to 50 or it is a thin
line from the front. The light step (petlight) splits long triangles: a mane grows by about half on its way into the game file.

Everything gives back Skins (closed solids with their colours): b.put("Mane", hair, studs=False), and b.put("ManeGlow", glow, studs=False).
Colours are ramps from root to tip: [(0, DARK), (.5, MAIN), (1, LIGHT)]. x > 0 is the creature's L side; H.mirror(skin) makes the other one.

volume   core = H.volume([(0, -2.9, 3.8), (0, -2.2, 3.7), (0, -1.2, 3.2)], [(1.0, 1.1), (1.4, 1.5), (1.0, .9)], NIGHT)
mane     hair, glow = H.mane(core, [((0, -2.8, 3.8), 13, 1.2), ((0, -2.3, 3.7), 13, 1.4)], RAMP, "lock", fall=.6, seed=1)
face     hair, glow = H.face(core + head, [(0, -3, 4.8), (1, -3, 4.2), (1, -3, 3)], 7, 1.5, RAMP)      locks that frame the face, both sides
row      hair, glow = H.row(neck, [(0, -2, 4), (0, -1, 3.8)], (1, .4, -.6), 5, 1.1, RAMP)          one row of locks from a line of roots
fur      ruff = H.fur(body, [[(.8, -1.6, 3.4), (.5, -1.9, 2.6), (0, -2, 2.3)]], (0, .5, -1), .5, 5, RAMP, both=True)
tail     hair, glow, end = H.tail([(0, 2, 3), (0, 3, 3.4), (.3, 4, 4.4)], .55, RAMP, "brush")      "brush" fox or wolf, "tuft" lion, "horse", "flame"
crest    hair, glow = H.crest(neck, [(0, -2.4, 5), (0, -1.4, 4), (0, -.6, 3.6)], RAMP, side=1)     a horse's mane that falls to one side
feather  f = H.feather((0, 0, 5), (0, 1, .5), 1.4, .2, RAMP)                                       one broad blade with a quill ridge
wing     w = H.wing((.8, -.4, 3.4), 3.6, RAMP, ARM_RAMP, fold=.4, lift=35, pitch=45, size=1)        w["arm"], w["hand"], w["wrist"], w["tip"]
fan      f = H.fan((0, 1.5, 2.7), (0, 1, .2), 1.7, 5, RAMP, spread=70)                              a bird's tail
streamer s = H.streamer([(0, 2, 3), (.4, 4, 3.4), (.8, 6, 2.6)], .22, RAMP)                         a phoenix's long tail feather
A mane of fire: mane(core, rings, FIRE, "flame", fall=-.5) and row(..., style="flame"); glow = its yellow heart for a glow part.

    python tools/art/turn.py tools/art/beasts/_hair.py [sheet]        checks that every shape is closed; sheet = one of each in a picture (qa/beasts/hair_sheet.jpg)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import beast_facets as F  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

A = np.array

# how a lock is cut: share of its length, half width, height of its ridge, all against its widest place. The last ring is a point (0) or a cut end
SHAPES = {
    "lock": ((0, .62, .6), (.24, .95, 1), (.50, .96, 1), (.78, .52, .7), (1, 0, 0)),
    "tuft": ((0, .75, .5), (.38, 1, 1), (.72, .66, .7), (1, 0, 0)),
    "slab": ((0, .86, .5), (.45, 1, .95), (.88, .98, 1), (1, .80, .62)),
    "flame": ((0, .80, .6), (.24, 1, 1), (.50, .74, .85), (.76, .40, .5), (1, 0, 0)),
    "feather": ((0, .50, .9), (.32, .90, 1), (.72, 1, .8), (.90, .74, .6), (1, .26, .4)),
    "covert": ((0, .55, .8), (.55, 1, 1), (1, .42, .5)),
}
SIZES = (1.0, .78, .92, .66, 1.0, .84, .72)          # big, small, middle: neighbours never have the same length


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def mirror(skin):
    return F.Skin([q[::-1] * A((-1, 1, 1)) for q in skin.q], list(skin.c))


def join(skins):
    out = F.Skin([], [])
    for s in skins:
        out.q += s.q
        out.c += s.c
    return out


def sweep(path, out, wide, high, shape, colours, tone=1.0, ridge=0.0, slant=0.0, part=(0, 1)):
    """one closed lock along a path. out = the way up at each point, ridge = how far its ridge lies beside the middle (-1 to 1).
    part = only this share of it, as a closed piece of its own"""
    path, out = np.asarray(path, float), np.asarray(out, float)
    at = np.linspace(0, 1, len(path))
    prof = A(SHAPES[shape] if isinstance(shape, str) else shape, float)     # or rings of its own
    s = prof[:, 0]
    if part != (0, 1):
        s = np.unique(np.r_[part[0], s[(s > part[0] + .04) & (s < part[1] - .04)], part[1]])
    p = np.stack([np.interp(s, at, path[:, i]) for i in range(3)], 1)
    fine = np.gradient(path, axis=0)
    t = np.stack([np.interp(s, at, fine[:, i]) for i in range(3)], 1)
    n = np.stack([np.interp(s, at, out[:, i]) for i in range(3)], 1)
    w, h = (np.interp(s, prof[:, 0], prof[:, i]) for i in (1, 2))
    v, f, own, rings = [], [], [], []
    for i in range(len(s)):
        if w[i] < 1e-6:
            rings.append([len(v)])
            v.append(p[i])
            continue
        d = unit(t[i])
        up = unit(n[i] - d * (n[i] @ d))
        side = np.cross(d, up)
        a, b = w[i] * wide, h[i] * high
        if shape == "slab":
            cut = slant * a if i == len(s) - 1 else 0
            ring = [side * a - up * b * .45 + d * cut, side * a * .84 + up * b + d * cut * .84, -side * a * .84 + up * b * .92 - d * cut * .84, -side * a - up * b * .45 - d * cut]
        else:
            ring = [side * a, side * a * ridge + up * b, -side * a, side * a * ridge * .5 - up * b * (.8 if shape in ("feather", "covert") else .55)]
        rings.append(list(range(len(v), len(v) + 4)))
        v += [p[i] + r for r in ring]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(4):
            q = [a[k], a[(k + 1) % 4], b[(k + 1) % len(b)], b[k % len(b)]]
            f.append(q if len(b) > 1 else q[:3])
            own.append((s[i] + s[i + 1]) / 2)
    f.append(rings[0][::-1])
    own.append(s[0])
    if len(rings[-1]) > 1:
        f.append(rings[-1])
        own.append(s[-1])
    v = A(v)
    vol = sum(np.dot(v[q[0]], np.cross(v[q[i]], v[q[i + 1]])) for q in f for i in range(1, len(q) - 1))
    return F.Skin([v[q if vol > 0 else q[::-1]] for q in f], list(np.clip(F.ramp(colours, A(own)) * tone, 0, 255)))


class Comb:
    """a surface that hair lies on"""
    def __init__(self, skin, soft=None):
        v, f = [], []
        for q in skin.q:
            f.append(tuple(range(len(v), len(v) + len(q))))
            v += [tuple(p) for p in q]
        self.tree = BVHTree.FromPolygons(v, f)
        self.soft = soft or .12 * np.ptp(A(v), axis=0).max()

    def near(self, p):
        """the place on the surface next to p and the direction out of it, evened out over its neighbourhood"""
        q, n, _, far = self.tree.find_nearest(Vector(p))
        got = [(A(m), 1 - d / (far + self.soft)) for _, m, _, d in self.tree.find_nearest_range(Vector(p), far + self.soft)]
        out = sum(m * w for m, w in got) if got else A(n)
        return A(q), unit(out if np.linalg.norm(out) > .1 else A(n))

    def out(self, middle, way):
        """where a ray from inside meets the surface"""
        q = self.tree.ray_cast(Vector(middle), Vector(way))[0]
        return A(q) if q is not None else self.near(middle)[0]

    def lay(self, root, flow, long, sink, lift, curl=0.0, sway=0.0, turn=0.0, cling=.75, drop=0.0, m=12):
        """a path that is combed over the surface from its root along flow (a direction or fn(place, out)): the root lies `sink` under it, the tip `lift` over it,
        curl bends the tip away, sway makes it an S, turn lays it over to one side (degrees), drop lets it hang free where the surface
        turns under (below 0: it blows upward everywhere) -> (path, the way up at each point)"""
        p, n = self.near(root)
        d, path, ups = None, [p], [n]
        for _ in range(m):
            want = A(flow(p, n) if callable(flow) else flow, float)
            want = unit(want - n * (want @ n))
            if turn:
                a = math.radians(turn)
                want = want * math.cos(a) + np.cross(n, want) * math.sin(a)
            d = want if d is None else unit(d * .55 + want * .45)
            free = abs(drop) * (min(max(.35 - n[2], 0), 1) if drop > 0 else 1)
            d = unit(d - A((0, 0, math.copysign(.42 * free, drop))))
            p = p + d * long / m
            q, n = self.near(p)
            high = (p - q) @ n
            p = p - n * high * (1 if high < 0 else cling * (1 - min(free, 1) * .85))
            path.append(p)
            ups.append(n)
        path, ups = A(path), A(ups)
        s = np.linspace(0, 1, m + 1)[:, None]
        way = np.gradient(path, axis=0)
        side = np.cross(way, ups)
        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
        path = path + ups * (-sink * (1 - s) ** 2 + lift * s ** 1.2 + curl * s ** 3.2) + side * sway * np.sin(s * 2 * math.pi) * s ** .5
        return path, ups


def spaced(line, count, closed=False):
    """count places at even distances along a line, half a step in from both ends"""
    p = A(line, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = (np.arange(count) + (0 if closed else .5)) * d[-1] / count
    return np.stack([np.interp(t, d, p[:, i]) for i in range(3)], 1), d[-1] / count


def volume(line, radii, colour, n=12):
    """the closed mass under a mane or a tail, along a line. radii per point: r, (side, up) or (side, up, down)"""
    s = F.bare([F.loft(line, radii, n)])
    s.c = [A(colour, float)] * len(s.q)
    return s


def locks(comb, roots, gap, flow, long, colours, style, rnd, first=0, full=1.35, thick=.42, lift=.9, curl=0.0, sway=.06, cling=.75, light=None, sizes=SIZES, strands=0, drop=0.0):
    """the locks of one row -> [(hair, glow or None)]. gap = distance between roots; everything else against the lock's own width.
    strands = every n-th gap wears a slim lock on top of the others"""
    out = []
    for i, r in enumerate(roots):
        k = sizes[(i + first) % len(sizes)] if style != "slab" else 1 - .16 * ((i + first) % 3 == 1)
        w = gap * .5 * full * (.86 + .22 * k) * rnd.uniform(.94, 1.08)
        h, ln = w * 2 * thick * rnd.uniform(.88, 1.12) * .62, long * k * rnd.uniform(.94, 1.06)
        path, ups = comb.lay(r, flow, ln, h * .5, h * lift * (.7 + .6 * k), curl * ln, sway * ln * rnd.uniform(.7, 1.2) * (-1 if first % 4 else 1), rnd.uniform(-7, 7), cling, drop)
        a = (path, ups, w, h, style, colours, rnd.uniform(.93, 1.07), rnd.uniform(-.28, .28), rnd.uniform(-.30, .30))
        if light and light[0] == "tips" and k > .8:
            out.append((sweep(*a, part=(0, 1 - light[1])), sweep(*a[:3], h * .92, *a[4:], part=(1 - light[1] - .015, 1))))
        elif light and light[0] == "cores" and (i + first) % light[1] == 0:
            out.append((sweep(*a), sweep((path + ups * h * .75)[:9], ups[:9], w * .55, h * .7, "tuft", colours)))
        else:
            out.append((sweep(*a), None))
        if strands and (i + first) % strands == 0:
            path, ups = comb.lay(r, flow, ln * .86, 0, h * 1.9, (curl + .04) * ln, -sway * ln, rnd.uniform(6, 12) * (1 if i % 2 else -1), cling, drop)
            out.append((sweep(path + ups * h * .5, ups, w * .46, h * .7, "tuft", colours, 1.12, rnd.uniform(-.3, .3)), None))
    return out


def split(got):
    return join([a for a, _ in got]), join([b for _, b in got if b])


def row(skin, line, flow, count, long, colours, style="lock", seed=1, both=False, **how):
    """one row of locks from a line of roots on a skin -> (hair, glow). flow = a direction or fn(place, out); both = also on the other side.
    how: full (overlap, 1.35), thick, lift, curl, sway, cling, light=("tips", .25) or ("cores", 3)"""
    comb = skin if isinstance(skin, Comb) else Comb(skin)
    roots, gap = spaced(line, count)
    hair, glow = split(locks(comb, roots, gap, flow, long, colours, style, np.random.default_rng(seed), **how))
    return (join([hair, mirror(hair)]), join([glow, mirror(glow)])) if both else (hair, glow)


def fur(skin, lines, flow, long, count, colours, style="tuft", seed=1, both=False, **how):
    """rows of short tufts that lie close, like slates: the first line is the lowest row, each next one covers its roots -> Skin"""
    comb = Comb(skin)
    how = {"thick": .36, "lift": .8, "sway": .04, "full": 1.45, **how}
    return join([row(comb, ln, flow, max(1, count - (i % 2 if count > 2 else 0)), long, colours, style, seed + i, both, **how)[0] for i, ln in enumerate(lines)])


def mane(core, rings, colours, style="lock", fall=.6, part=.35, end=180, seed=1, sizes=SIZES, **how):
    """a mane on its volume -> (hair with its volume, glow). rings from the face to the back: (middle, number of locks all round, length[, colours[, end]]).
    fall: 1 = hangs down, 0 = straight back, -1 = blown up. part = how far the locks on top lean to their side. end = degrees from the top where the ring stops
    (180 = also below the chin). Both sides are the same, as the creatures are"""
    comb, rnd = Comb(core), np.random.default_rng(seed)
    how = {**{"lock": dict(thick=.40, curl=.05, strands=3), "slab": dict(thick=.40, lift=.75, sway=0, full=1.18), "flame": dict(thick=.62, curl=.16, sway=.10, cling=.35, lift=1.2)}[style], "drop": fall, **how}
    mids = A([r[0] for r in rings], float)

    def flow(p, n):
        i = int(np.argmin(np.linalg.norm(mids - p, axis=1)))
        o = unit(A((p[0], 0, p[2] - mids[i][2])))
        low, flank = max(0, -o[2]), abs(o[0])
        return A((np.sign(p[0]) * part * max(0, o[2]) * min(1, abs(p[0]) * 8), 1 - .75 * low * max(0, fall), -fall * (.12 + .75 * flank + 1.1 * low)))

    got = []
    for i, ring in enumerate(rings):
        mid, count, long = ring[:3]
        cols, stop = ring[3] if len(ring) > 3 and ring[3] else colours, ring[4] if len(ring) > 4 else end
        axis = unit(mids[min(i + 1, len(mids) - 1)] - mids[max(i - 1, 0)]) if len(mids) > 1 else A((0, 1, 0))
        up = unit(A((0, 0, 1)) - axis * axis[2])
        side = A((1, 0, 0))
        half, odd = count // 2, count % 2                     # odd = one lock in the middle on top
        step = stop / (half + odd / 2) if stop < 180 else 360 / count
        t = np.radians([(j + (1 if odd else .5)) * step for j in range(half)])
        roots = [comb.out(mid, up * math.cos(a) + side * math.sin(a)) for a in t]
        gap = np.mean([np.linalg.norm(a - b) for a, b in zip(roots, roots[1:])]) if half > 1 else long * .4
        mine = locks(comb, roots, gap, flow, long, cols, style, rnd, i * 2, sizes=sizes, **how)
        for h, g in mine:
            got += [(h, g), (mirror(h), mirror(g) if g else None)]
        if odd:
            got += locks(comb, [comb.out(mid, up)], gap, flow, long, cols, style, rnd, 0, sizes=(1.06,), **{**how, "sway": 0})
    hair, glow = split(got)
    return join([core, hair]), glow


TAILS = {       # share of the length: share of the full width; then: number of locks, how far they are twisted (degrees), where the locks end
    "brush": (((0, .30), (.18, .50), (.42, .86), (.64, 1), (.82, .72), (1, .05)), 8, 45, (1, .82, .94, .76, .98, .86, .92, .80)),
    "tuft": (((0, .24), (.48, .18), (.56, .36), (.70, 1), (.85, .74), (1, .05)), 5, 60, (1, .84, .95, .78, .90)),
    "horse": (((0, .45), (.14, .80), (.42, 1), (.70, .84), (.88, .52), (1, .05)), 7, 25, (1, .86, .95, .80, .98, .90, .84)),
    "flame": (((0, .42), (.18, .86), (.40, 1), (.62, .72), (.82, .42), (1, .05)), 6, 70, (1, .70, .88, .62, .94, .78))}


def face(skin, line, count, long, colours, out=.55, back=.35, seed=1, both=True, **how):
    """the locks that frame a face -> (hair, glow). line = the hairline of the L side from the parting on top down past the cheek to the chin;
    the locks run down along it and `out` from it, so that one sees them from the front. skin = the mane's volume, better with the head: core + head"""
    ln = A(line, float)
    mid = A((0, ln[:, 1].mean(), (ln[:, 2].max() + ln[:, 2].min()) / 2))

    def flow(p, n):
        i = min(int(np.argmin(np.linalg.norm(ln - p, axis=1))), len(ln) - 2)
        o = unit((p - mid) * (1, 0, 1))
        return unit(ln[i + 1] - ln[i]) + o * out + A((0, back, 0))

    return row(skin, ln, flow, count, long, colours, "lock", seed, both, **{"thick": .42, "curl": .06, "strands": 3, "drop": .5, "full": 1.45, **how})


def tail(line, wide, colours, style="brush", rows=None, count=None, seed=1, under=None, light=None, twist=None, flick=.35):
    """a whole tail along a line from the body to its tip -> (Skin, glow, the tip). wide = half its width at the fattest place. The colours run along the whole tail.
    brush: thin at the root, fat at two thirds, pointed; tuft: a thin tail with a full end; horse: falls as one full body of long locks; flame: tongues of fire.
    count long locks start at the root, swell and close to one point; rows = shares of the length where short locks peel off; flick = how far those stand off"""
    prof, many, turned, ends = TAILS[style]
    count, twist, rnd = count or many, turned if twist is None else twist, np.random.default_rng(seed)
    rows = rows if rows is not None else {"brush": (.30,), "flame": (.22,)}.get(style, ())
    c = F.curve(line, 32)
    s = np.linspace(0, 1, 33)
    way = np.gradient(c, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    x = [unit(np.cross(way[0], (0, 0, 1) if abs(way[0][2]) < .8 else (1, 0, 0)))]           # a frame that never turns over along the line
    for t in way[1:]:
        x.append(unit(x[-1] - t * (x[-1] @ t)))
    x = A(x)
    y = np.cross(way, x)
    fat = np.interp(s, *zip(*prof)) * wide
    start = .48 if style == "tuft" else 0
    long = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
    core = F.bare([F.loft(c[:29:4], [f * (.66 if style != "tuft" or i * 4 / 32 > start else 1) * min(1, 1.12 - i / 8) ** .8 if i < 7 else 0 for i, f in enumerate(fat[:29:4])], 6, x[0] if abs(x[0] @ way[-1]) < .8 else y[0])])
    near = lambda p: s[np.argmin(np.linalg.norm(c - p, axis=1))]                    # noqa: E731
    core.c = [F.ramp(under or colours, near(q.mean(0))) * (.62 if near(q.mean(0)) > start else 1) for q in core.q]

    def strand(angle, a, b, slim, off, tone):
        """a lock that lies on the body of the tail from a to b"""
        u = np.linspace(a, b, 13)
        r = np.interp(u, s, fat)
        t = np.radians(angle + twist * (u - a) / max(1 - start, .1))
        at = lambda m: np.stack([np.interp(u, s, m[:, i]) for i in range(3)], 1)    # noqa: E731
        out = at(x) * np.cos(t)[:, None] + at(y) * np.sin(t)[:, None]
        v = (u - a) / (b - a)
        path = at(c) + out * (r * .62 + off * wide * v ** 2.5)[:, None]
        k = (0, .18, .38, .58, .80, 1) if slim == 1 else (0, .34, .70, 1)
        w = np.interp(k, v, r) * math.sin(math.pi / count) * 1.22 * slim
        w = w * np.interp(k, (0, .55, .86, 1), (1, 1, .8, 0))
        rings = tuple((q, h, h) for q, h in zip(k, w))
        cols = [(q, tuple(F.ramp(colours, a + q * (b - a)))) for q in np.linspace(0, 1, 7)]
        return sweep(path, out, 1, .85, rings, cols, tone, rnd.uniform(-.25, .25))

    hair, glow = [], []
    for i in range(count):
        b = start + (1 - start) * ends[i % len(ends)]
        hair.append(strand(i * 360 / count, start, b, 1, flick if b < .97 else 0, (1, .84, 1.08, .92, 1.0, .86, 1.1)[i % 7]))
        if light and i % (light[1] if light[0] == "cores" else 2) == 0:
            glow.append(strand((i + .5) * 360 / count, start, start + (b - start) * .66, .5, .16, 1))
    for j, a in enumerate(rows):
        for i in range(count):
            hair.append(strand((i + .5 + .25 * j) * 360 / count, a, min(a + .36 + .10 * (i % 2), .97), .62, flick * rnd.uniform(.7, 1.2), rnd.uniform(.98, 1.12)))
    return join([core, *hair]), join(glow), c[-1]


def crest(neck, line, colours, side=1, long=2.2, count=9, seed=1, down=(.35, -1.0), **how):
    """a horse's mane: roots along the top of the neck, long locks that fall to one side, a short row over them and a few on the other side -> (hair, glow).
    down = how much the locks run back and down; long about three times the neck's half height"""
    comb = Comb(neck)
    ln = A(line, float)
    over = [ln + (side * .10, 0, 0), ln]
    way = lambda s: (lambda p, n: A((s * 1.0, down[0], down[1] if s * p[0] > .02 else -.1)))      # noqa: E731
    how = {"thick": .44, "sway": .10, "full": 1.7, "lift": 1.0, "drop": .6, "strands": 3, "sizes": (1, .86, .95, .80), **how}
    a = row(comb, over[0], way(side), count, long, colours, "lock", seed, **how)
    b = row(comb, over[1], way(side), count - 1, long * .60, colours, "lock", seed + 1, **how)
    c = row(comb, ln, way(-side), max(3, count - 3), long * .30, colours, "lock", seed + 2, **{**how, "strands": 0})
    return join([a[0], b[0], c[0]]), join([a[1], b[1], c[1]])


# ------------------------------------------------------------------------------------------------ feathers

def feather(root, way, long, wide, colours, up=(0, 0, 1), bend=0.0, sweep_=0.0, tilt=0.0, tone=1.0, thick=.20, shape="feather"):
    """one broad blade with a ridge on both sides and a cut, rounded end. wide = half its width (long / 9 to long / 7), bend = the tip goes up (+) or down,
    sweep_ = the tip goes to its side, tilt = turned about its own quill, so that neighbours overlap. shape = "covert" for short ones (half the triangles)"""
    d = unit(way)
    n = unit(A(up, float) - d * (A(up, float) @ d))
    side = np.cross(d, n)
    a = math.radians(tilt)
    s = np.linspace(0, 1, 9)[:, None]
    path = A(root, float) + d * long * s + n * bend * long * s ** 2 + side * sweep_ * long * s ** 2
    return sweep(path, np.tile(n * math.cos(a) + side * math.sin(a), (9, 1)), wide, wide * thick, shape, colours, tone)


def wing(at, long, colours, arm, fold=0.0, lift=20, pitch=40, sweep_=0, size=1, under=None, seed=1, droop=0.0, chord=1.0, lead=None):
    """the wing of the L side -> dict: arm and hand (Skins; both in one part, or the hand in a part of its own that hinges at `wrist`), elbow, wrist, tip.
    at = shoulder, long = from the shoulder to the tip when it is spread, fold = 0 spread, .5 half open, .8 to 1 shut against the flank (then lift about -75 and pitch 0),
    lift = degrees it is raised, pitch = degrees its feathers hang down behind the arm, so that one sees the wing from the front too (folded: about 0),
    sweep_ = degrees it is turned back, size = 0 Common (few large feathers), 1, 2 phoenix (three rows, long tips),
    colours = ramp of the flight feathers, arm = ramp of the coverts, under = ramp of the coverts below, chord = how deep the wing is"""
    rnd = np.random.default_rng(seed)
    bent = lambda *a: math.radians(np.interp(fold, (0, .5, 1), a))                   # noqa: E731
    ray = lambda a: A((math.cos(a), math.sin(a), 0))                                # noqa: E731
    primes, seconds = ((5, 4), (7, 6), (9, 8))[size]
    hum, fore, hand = bent(24, 52, 98), bent(-16, -34, -66), bent(14, 40, 88)
    shoulder = np.zeros(3)
    elbow = ray(hum) * .23 * long + (0, 0, .015 * long)
    wrist = elbow + ray(fore) * .27 * long + (0, 0, .03 * long)
    knuckle = wrist + ray(hand) * .15 * long + (0, 0, .005 * long)
    # frame: x out, y back, z up; turned about the back axis by lift, about the up axis by sweep_
    x, y = A((1, 0, 0.0)), A((0, 1, 0.0))
    a, b = math.radians(lift), math.radians(sweep_)
    x, y = x * math.cos(b) + y * math.sin(b), y * math.cos(b) - x * math.sin(b)
    x = x * math.cos(a) + A((0, 0, 1)) * math.sin(a)
    z, c = np.cross(x, y), math.radians(pitch)
    y, z = y * math.cos(c) - z * math.sin(c), z * math.cos(c) + y * math.sin(c)
    frame = A([x, y, z])
    put = lambda p: A(p) @ frame + A(at, float)                                     # noqa: E731
    r = long * (.052, .046, .042)[size]

    def bone(pts, radii):
        s = F.bare([F.loft([put(p) for p in pts], [(q, q * .8) for q in radii], 6, z)])
        s.c = [A(F.ramp(arm, .15), float)] * len(s.q)
        return s

    def line(t):
        """root of a flight feather: 0 at the knuckle, 1 at the wrist, 2 at the elbow, 3 near the shoulder; and its direction in degrees"""
        p = [knuckle, wrist, elbow, shoulder - (.02 * long, 0, 0)]
        i = min(int(t), 2)
        q = p[i] * (1 - t + i) + p[i + 1] * (t - i)
        far = np.interp(t, (0, 1, 2, 3), [math.degrees(hand) + bent(4, 4, 0) * 57.3, *np.degrees([bent(66, 82, 92), bent(88, 96, 94), bent(98, 104, 96)])])
        return q, math.radians(far)

    # flight feathers from the tip inwards; each a little higher at its inner edge than the next one
    # even steps along the trailing edge, so that it stays closed however the wing is bent
    reach = lambda t: np.interp(t, (0, .25, 1, 2, 3), A(((1.18 if size == 2 else .94), (1.14 if size == 2 else 1.0), .84 * chord, .76 * chord, .66 * chord))) * long * .46     # noqa: E731
    many = np.linspace(0, 3, 61)
    edge = A([line(q)[0] + ray(line(q)[1]) * reach(q) * .72 for q in many])
    gone = np.r_[0, np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))]
    t = np.interp(np.linspace(0, gone[-1], primes + seconds), gone, many)
    primes = int((t < 1.02).sum())
    size_ = reach(t)
    roots, ways = zip(*(line(q) for q in t))
    ways = [ray(w) for w in ways]
    at7 = [p + w * q * .72 for p, w, q in zip(roots, ways, size_)]
    wide = [.5 * 1.42 * max(np.linalg.norm(at7[i] - at7[j]) for j in (i - 1, i + 1) if 0 <= j < len(t)) for i in range(len(t))]
    wide = np.clip(wide, size_ / 11, size_ / 3.6)
    shut_ = 1 - .45 * max(0, fold - .5) * 2                # a folded wing is flat and its coverts are small
    if fold >= .8:                                        # shut: three lengths of feathers lie along the flank and end in one point over the tail
        n = z * 1.0
        high, thin = .23 * long * chord, .055 * long
        put = lambda x_, y_, z_: A((x_, y_, z_)) @ frame + A(at, float)             # noqa: E731, F811
        core = F.bare([F.loft([put(high * m, y_ * long, 0) for y_, m in ((-.075, .46), (-.02, .48), (.12, .50), (.32, .44), (.52, .36))],
                              [(high * h, thin * d) for h, d in ((.24, .5), (.47, 1), (.50, 1), (.36, .8), (.12, .4))], 8, n)])
        core.c = [A(F.ramp(arm, .2), float)] * len(core.q)
        got = {"arm": [core], "hand": []}
        #          part, feathers, front end, rear end of the topmost and of the lowest one, how far out it lies, its ramp, cut
        rows = (("hand", (3, 4, 5)[size], .16, .88, .60, .35, colours, "feather"), ("arm", (4, 5, 6)[size], .06, .60, .42, .85, colours, "feather"),
                ("arm", (4, 5, 6)[size], -.02, .36, .27, 1.20, arm, "covert"), ("arm", (3, 4, 5)[size], -.085, .20, .12, 1.42, lead or arm, "covert"))
        for where, count, front, far, near, out, cols, cut in rows:
            for i in range(count):
                u = (i + .5) / count                                                # 0 at the upper edge, 1 at the lower one
                a = put(high * (.06 + .88 * u), front * long, thin * out * (1 - (2 * u - 1) ** 2 * .45))
                e = put(high * (.36 + (u - .5) * (.18 if where == "hand" else .62 if cut == "feather" else .86)), (far + (near - far) * u) * long, thin * out * .55 * (1 - (2 * u - 1) ** 2 * .3))
                w = high / count * (.80 if cut == "feather" else .74)
                got[where].append(feather(a, e - a, np.linalg.norm(e - a), w, cols, n + x * (2 * u - 1) * .62, -.02, 0, -17, rnd.uniform(.93, 1.07), .12, cut))
        return {"arm": join(got["arm"]), "hand": join(got["hand"]), "elbow": put(high * .3, .1 * long, 0), "wrist": put(high * .5, -.08 * long, 0), "tip": put(high * .36, .88 * long, 0)}
    parts = {"arm": [bone([shoulder - ray(hum) * .03 * long, elbow * .5, elbow, wrist], (r * 1.25, r * 1.2, r, r * .72))], "hand": [bone([wrist - ray(hand) * .02 * long, wrist * .4 + knuckle * .6, knuckle + ray(hand) * .03 * long], (r * .74, r * .62, r * .3))]}

    def one(p, w, q, half, cols, up, high, tilt, bend, shape="covert"):
        return feather(put(p + (0, 0, high)), w @ frame, q, half, cols, z * up, bend, -.05, tilt, rnd.uniform(.95, 1.05), shape=shape)

    for i in range(len(t)):
        side = "hand" if i < primes else "arm"
        q = size_[i] * rnd.uniform(.98, 1.02)
        parts[side].append(one(roots[i], ways[i], q, wide[i], colours, 1, 0, 9, .05 - droop - .10 * (i >= primes), "feather"))
        # coverts above, a row below, and over the arm a last short row
        grow = 1.12
        parts[side].append(one(roots[i], ways[i], q * .50, wide[i] * grow, arm, 1, r * .42 * shut_, 9, -.10))
        parts[side].append(one(roots[i] - ways[i] * r * 1.1, ways[i], q * .54, wide[i] * grow, under or arm, -1, -r * .62, -9, -.10))
        if i % 2 == 0 or size == 2:                       # from the front edge over the bone
            parts[side].append(one(roots[i] - ways[i] * r * 1.15, ways[i], q * .34, wide[i] * (1.2 if size == 2 else 1.75) * shut_, lead or arm, 1, r * .80 * shut_, 9, -.20 * shut_))
    tip = put(roots[0] + ways[0] * size_[0])
    return {"arm": join(parts["arm"]), "hand": join(parts["hand"]), "elbow": put(elbow), "wrist": put(wrist), "tip": tip}


def fan(at, way, long, count, colours, spread=70, up=(0, 0, 1), cover=None, bend=.06, point=.18, seed=1):
    """a bird's tail: broad feathers that overlap from the middle outwards, the middle one on top and longest, short coverts over their roots -> Skin"""
    rnd, d = np.random.default_rng(seed), unit(way)
    n = unit(A(up, float) - d * (A(up, float) @ d))
    side = np.cross(d, n)
    step = math.radians(spread) / max(count - 1, 1)
    out = []
    for i in range(count):
        q = i - (count - 1) / 2
        a, off = q * step, abs(q) / max((count - 1) / 2, 1)
        w = d * math.cos(a) + side * math.sin(a)
        ln = long * (1 - point * off ** 1.5)
        half = min(max(.5 * 1.45 * ln * .72 * step, ln / 10), ln / 5)
        root = A(at, float) + side * q * half * .35 - n * abs(q) * half * .13
        lean = -10 * np.sign(q) if q else 0
        out.append(feather(root, w, ln, half, colours, n, bend, 0, lean, rnd.uniform(.95, 1.05)))
        out.append(feather(root + n * half * .18 - w * half * .12, w, ln * .46, half * 1.1, cover or colours, n, -.04, 0, lean, rnd.uniform(.95, 1.05), shape="covert"))
    return join(out)


def streamer(path, wide, colours, up=(0, 0, 1), eye=None):
    """a long tail feather: a slim blade that swells to a broad leaf at its end. eye = (colour) of the leaf's middle -> Skin"""
    c = F.curve(path, 9)
    half = A((.45, .5, .5, .48, .5, .62, .95, 1.0, .62)) * wide
    s = F.bare([F.loft(c, [*[(h, h * .22) for h in half], 0], 4, up, 0)])
    at = lambda p: np.argmin(np.linalg.norm(c - p, axis=1)) / 9                      # noqa: E731
    s.c = [A(F.ramp(colours, at(q.mean(0))), float) for q in s.q]
    if eye is not None:
        d = unit(c[8] - c[6])
        n = unit(A(up, float) - d * (A(up, float) @ d))
        for k in (1, -1):
            e = F.bare([F.gem(c[7] + n * k * wide * .16, n * k, 4, wide * .55, wide * .42, wide * .12)])
            e.c = [A(eye, float)] * len(e.q)
            s = join([s, e])
    return s


def holes(skin):
    """edges that do not have exactly one partner"""
    n = {}
    key = lambda p: tuple(np.round(p / 1e-5).astype(int))                           # noqa: E731
    for q in skin.q:
        k = [key(p) for p in q]
        for a, b in zip(k, k[1:] + k[:1]):
            n[(a, b)] = n.get((a, b), 0) + 1
    return sum(1 for (a, b), c in n.items() if n.get((b, a), 0) != c)


def tris(skin):
    return sum(len(q) - 2 for q in skin.q)


def test():
    red = [(0, (90, 0, 0)), (1, (255, 0, 0))]
    core = volume([(0, -1, 0), (0, 0, 0), (0, 1, 0)], [(1, 1), (1.3, 1.4), (.8, .8)], (40, 0, 0))
    things = {style: mane(core, [((0, -.8, 0), 13, 1.2), ((0, -.1, 0), 12, 1.2)], red, style, light=("tips", .25)) for style in ("lock", "slab", "flame")}
    line = [(0, 0, 0), (0, 1, .2), (0, 2, 1)]
    things |= {style: tail(line, .5, red, style)[:2] for style in ("brush", "tuft", "horse")}
    things["fur"] = (fur(core, [[(0, -.9, .8), (.9, -.9, 0)]], (0, 1, 0), .4, 4, red, both=True),)
    things["crest"] = crest(core, [(0, -.9, 1), (0, .9, 1)], red)
    things |= {"wing%d" % n: tuple(wing((0, 0, 0), 4, red, red, n / 2, size=n)[k] for k in ("arm", "hand")) for n in range(3)}
    things["fan"] = (fan((0, 0, 0), (0, 1, 0), 2, 5, red), streamer(line, .2, red))
    for name, skins in things.items():
        for s in skins:
            assert not holes(s), name
            assert np.isfinite(np.vstack(s.q)).all() if s.q else True, name
        print("%-6s closed, %d triangles" % (name, sum(tris(s) for s in skins)), flush=True)
    print("TEST OK", flush=True)


def sheet():
    """one of each on a plain stand-in, three quarters from the front; without the light of petlight"""
    import bpy
    import studlib as S
    fur_, coat = (150, 104, 74), [(0, (150, 74, 44)), (.5, (232, 140, 66)), (1, (255, 226, 160))]
    fire = [(0, (255, 226, 96)), (.35, (255, 160, 30)), (.7, (244, 84, 20)), (1, (176, 24, 20))]
    flight = [(0, (150, 40, 30)), (.55, (226, 70, 30)), (.76, (255, 150, 30)), (1, (255, 226, 110))]
    cover = [(0, (170, 50, 34)), (1, (244, 116, 50))]
    ball = volume([(0, -1.1, 0), (0, -.7, 0), (0, 0, 0), (0, .8, -.2), (0, 1.3, -.4)], [.8, 1.2, 1.4, 1.1, .6], (70, 34, 26))
    body = volume([(0, -1.6, .5), (0, -1, .3), (0, 0, 0), (0, 1.2, 0), (0, 1.8, 0)], [.5, .8, 1, .8, .4], fur_)
    neck = volume([(0, -2, 2.4), (0, -1.5, 2.1), (0, -.8, 1.2), (0, .2, .2), (0, 1.2, 0)], [(.3, .4), (.4, .55), (.45, .75), (.6, .9), (.7, .8)], fur_)
    rings = [((0, -.8, 0), 13, 1.8), ((0, -.2, 0), 13, 1.8), ((0, .4, -.1), 11, 1.4)]
    slabs = [((0, y, z), n, .95) for y, z, n in ((-.85, 0, 12), (-.4, 0, 13), (.05, 0, 12), (.5, -.1, 11), (.9, -.2, 9))]
    back = [(0, 0, 0), (0, 1, .1), (0, 2, .5), (0, 3, 1.4)]
    spread, half_, shut = (wing((0, 0, 0), 4, flight, cover, f, a, p, size=n) for f, a, p, n in ((0, 24, 45, 2), (.5, 40, 45, 1), (1, -72, 0, 1)))
    things = [mane(ball, rings, coat, "lock"), mane(ball, slabs, coat, "slab"), mane(ball, rings, fire, "flame", fall=-.7, light=("cores", 3)),
              (body, fur(body, [[(0, .2, 1), (.8, .2, .4), (.8, .2, -.6)], [(0, -.5, 1), (.8, -.5, .5), (.8, -.5, -.5)], [(0, -1.1, 1), (.7, -1.1, .4), (.5, -1.1, -.5)]], (0, 1, -.3), .8, 5, coat, both=True)),
              tail(back, .6, coat, "brush")[:2], tail(back, .5, coat, "tuft")[:2], tail([(0, 0, 2.6), (0, .5, 2.7), (0, .9, 1.8), (0, .9, .4)], .42, coat, "horse")[:2], tail(back, .6, fire, "flame", light=("cores", 3))[:2],
              (neck, *crest(neck, [(0, -2, 2.8), (0, -1.5, 2.7), (0, -.8, 2.0), (0, .1, 1.1)], coat)),
              (fan((0, 0, 1), (0, 1, .3), 2, 7, flight, 90, cover=cover), streamer([(0, 0, 1), (.4, 1.6, 1.5), (.9, 3.2, 1)], .24, flight, eye=(60, 200, 255)), streamer([(0, 0, 1), (-.4, 1.6, 1.5), (-.9, 3.2, 1)], .24, flight, eye=(60, 200, 255))),
              (spread["arm"], spread["hand"]), (half_["arm"], half_["hand"], mirror(half_["arm"]), mirror(half_["hand"])), (shut["arm"], shut["hand"])]
    views = [(38, 12)] * 4 + [(60, 14)] * 4 + [(-300, 14), (160, 48), (18, 10), (20, 10), (82, 10)]
    sides, got = [mane(ball, rings, coat, "lock"), mane(ball, slabs, coat, "slab")], []
    things, views = things + sides + [(spread["arm"], spread["hand"])], views + [(90, 8), (90, 8), (165, 20)]
    for skins, (yaw, elev) in zip(things, views):
        F.stage()
        s = join(skins)
        v = np.vstack(s.q)
        me = bpy.data.meshes.new("m")
        ends = np.cumsum([0] + [len(q) for q in s.q])
        me.from_pydata([tuple(p) for p in v - (0, 0, v[:, 2].min())], [], [tuple(range(a, b)) for a, b in zip(ends, ends[1:])])
        col = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for f, c in zip(me.polygons, s.c):
            for i in f.loop_indices:
                col.data[i].color_srgb = (*(np.clip(c, 0, 255) / 255), 1)
        o = bpy.data.objects.new("o", me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(S.vc_mat("Col"))
        got.append(F.fit([o], elev, yaw, 560, 480))
    F.save(np.vstack([np.hstack(got[i:i + 4]) for i in (12, 8, 4, 0)]), os.path.join(F.QA, "hair_sheet.jpg"))


if __name__ == "__main__":
    test()
    if "sheet" in sys.argv:
        sheet()
