"""What the creatures of the Starsea Lagoon share: scallop shells, pearls, sea stars, corals that branch, spiral shells and lances, wings of breaking waves,
banded plumes, rings of shrimp armour, bubbles, and lids for an eye that sits on the body. Everything gives back Skins with their colours
(b.put(part, skin, studs=False)) or closed shapes.
    python tools/art/turn.py tools/art/beasts/_s15_sea.py            checks that every shape is closed"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from _hair import join, mirror, unit  # noqa: E402,F401

A = np.array
PEARL = [(0, (176, 168, 206)), (.45, (244, 236, 246)), (1, (255, 255, 255))]


def axes(look, up=(0, 0, 1)):
    """-> (right, up, out) of a piece that looks along `look`"""
    d = unit(look)
    r = np.cross(up, d)
    r = unit(r if np.linalg.norm(r) > .05 else np.cross((0, 1.0, 0), d))
    return r, np.cross(d, r), d


def shell(at, look, up, r, colours, ribs=7, spread=150, dome=.24, curl=.0, thick=.05, low=.72, rows=4, knob=True):
    """a scallop: ribs that fan out from a hinge at `at`, a wavy rim, its hollow turned away from `look`. colours = a ramp from the hinge to the rim,
    low = how short the outer ribs are, curl = how far the rim bends towards `look` (96 triangles a rib with 4 rows, 72 with 3)"""
    x, y, z = axes(look, up)
    m = ribs * 2 + 1
    a = np.radians(np.linspace(-spread / 2, spread / 2, m))
    t = np.linspace(0, 1, rows + 1) ** .85
    g = []
    for j, w in enumerate(a):
        ridge = j % 2
        far = r * (low + (1 - low) * math.cos(w * 180 / spread)) * (1.0 if ridge else .915)
        way = x * math.sin(w) + y * math.cos(w)
        g.append([A(at, float) + way * far * (.07 + .93 * q) + z * r * (dome * math.sin(math.pi * min(q * .80 + .04, 1)) + (.055 * q ** .7 if ridge else 0) + curl * q ** 3) for q in t])
    g = A(g)
    back = g - z * thick * r - z * r * .02
    q, c = [], []

    def add(p, col, k=1.0):
        q.append(A(p))
        c.append(G.ink(colours, col, k))
    for j in range(m - 1):
        for i in range(rows):
            k = 1.08 if j % 2 else .92
            s = (t[i] + t[i + 1]) / 2
            add([g[j, i], g[j, i + 1], g[j + 1, i + 1], g[j + 1, i]], s, k)
            add([back[j, i], back[j + 1, i], back[j + 1, i + 1], back[j, i + 1]], s * .8, .80 * k)
        add([g[j, -1], back[j, -1], back[j + 1, -1], g[j + 1, -1]], 1, 1.1)
        add([g[j, 0], g[j + 1, 0], back[j + 1, 0], back[j, 0]], 0)
    for j, e in ((0, 1), (m - 1, -1)):
        for i in range(rows):
            p = [g[j, i], back[j, i], back[j, i + 1], g[j, i + 1]]
            add(p if e > 0 else p[::-1], t[i], .9)
    vol = sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for p in q for i in range(1, len(p) - 1))
    s = F.Skin(q if vol > 0 else [p[::-1] for p in q], c)
    if knob:                                                # the two ears at its hinge
        o = A(at, float) + z * r * .04
        ear = F.bare([F.hull([o + x * a_ * r + y * b_ * r + z * c_ * r for a_, b_, c_ in ((-.20, .10, -.05), (.20, .10, -.05), (-.24, -.05, -.05), (.24, -.05, -.05), (-.13, .13, .09), (.13, .13, .09), (-.15, -.03, .08), (.15, -.03, .08))])])
        ear.c = [G.ink(colours, .1, 1.05 + .1 * F.normal(p)[2]) for p in ear.q]
        s = join([s, ear])
    return s


def pearl(at, r, colours=PEARL, n=6):
    """a round pearl with a bright top (44 triangles)"""
    p = A(at, float)
    row = lambda h, k: [p + (math.sin(i * 2 * math.pi / n) * r * k, math.cos(i * 2 * math.pi / n) * r * k, h * r) for i in range(n)]          # noqa: E731
    return G.solid([row(-.95, .36), row(-.42, .95), row(.42, .95), row(.95, .36)], lambda i, k: G.ink(colours, (0, .2, .55, .9, 1)[i + 1], 1.04 - .05 * (k % 2)))


def pearls(line, r, count=None, colours=PEARL, n=5, big=0.0):
    """a string of pearls along a line; big = how much larger the middle ones are"""
    c = F.curve(line, 40)
    far = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
    count = count or max(2, int(far / (2 * r * (1 + big * .5))))
    p = H.spaced(c, count)[0]
    return join([pearl(q, r * (1 + big * math.sin(math.pi * (i + .5) / count)), colours, n) for i, q in enumerate(p)])


def seastar(at, look, r, colours, up=(0, 0, 1), points=5, fat=.44, thick=.30, dots=None):
    """a sea star that clings to something: five blunt arms with a ridge (70 triangles, with dots 30 more)"""
    x, y, z = axes(look, up)
    p, out = A(at, float), []
    for i in range(points):
        a = 2 * math.pi * i / points
        d, s = x * math.sin(a) + y * math.cos(a), x * math.cos(a) - y * math.sin(a)
        k = 1 + .10 * (i % 2)
        rows = [[p + s * r * .30 * e - z * r * .05 for e in (-1, 1)] + [p + z * r * thick], [p + d * r * .55 * k + s * r * .23 * e - z * r * .05 for e in (-1, 1)] + [p + d * r * .55 * k + z * r * thick * .8],
                [p + d * r * k + s * r * .09 * e - z * r * .05 for e in (-1, 1)] + [p + d * r * .97 * k + z * r * thick * .35]]
        out.append(G.solid(rows, lambda i, k: G.ink(colours, (0, .3, .75, 1)[i + 1], (.8, 1.0, 1.12)[k % 3])))
        if dots is not None:
            out.append(G.place(G.stone(r * .10, dots, 4), p + d * r * .50 * k + z * r * thick * .78, z, d))
    if dots is not None:
        out.append(G.place(G.stone(r * .17, dots, 4), p + z * r * thick * .95, z, y))
    return join(out)


def tree(at, way, side, long, r, depth, colours, tips, spread=38, kids=2, seed=1, level=0, light=None, flat=.35, taper=.72, ends=None):
    """a coral that branches in one plane like an antler: thick arms with knots, blunt pale tips (30 triangles an arm). side = the plane it spreads in,
    flat = how far it leaves that plane, light = the tips of the last twigs glow, ends = a list that gets their places"""
    rnd = np.random.default_rng(seed)
    d = unit(way)
    s = unit(A(side, float) - d * (A(side, float) @ d))
    o = np.cross(d, s)
    p = A(at, float)
    q = unit(d + s * rnd.uniform(-.10, .10) + o * rnd.uniform(-.1, .1) * flat)
    end = p + q * long
    e = G.Stem([p - d * r * .4, p + d * long * .5, end], r, s, .15, .9, 5, 3)
    last = depth == 0
    n, x = 5, level / (level + depth + 1e-9) if level + depth else 0
    cols = lambda i, k: G.ink(colours, min(1, x * .75 + .12 * (i + 1)), 1.07 - .13 * (k % 2))                    # noqa: E731
    fat = lambda f: r * (1 - (1 - taper) * f)                                                                  # noqa: E731
    rows = [e.row(0, 1.18, wide=fat(0)), e.row(.30, .92, wide=fat(.3)), e.row(.56, 1.10, wide=fat(.56)), e.row(.95, 1.0, wide=fat(1))]
    if last:
        cap = [e.row(.88, 1.16, wide=fat(1)), e.row(1.0, 1.2, wide=fat(1)), e.row(1.10, .55, wide=fat(1))]
        out = [G.solid(rows, cols), G.solid(cap, light if light is not None else lambda i, k: G.ink(tips, .4 + .3 * i, 1.05 - .08 * (k % 2)))]
        if ends is not None:
            ends.append(end)
        return join(out)
    rows.append([e.at(1)[0] + e.at(1)[1] * r * .5])
    out = [G.solid(rows, cols)]
    turns = np.linspace(-1, 1, kids) * spread
    for i, a in enumerate(turns):
        a = math.radians(a + rnd.uniform(-7, 7))
        w = d * math.cos(a) + s * math.sin(a) + o * flat * (1 if (i + level) % 2 else -1) * .45
        out.append(tree(end - d * r * .3, w, s, long * (.86 if i % 2 == level % 2 else .66) * rnd.uniform(.92, 1.06), r * taper * .92, depth - 1, colours, tips, spread * .92, kids, seed * 7 + i, level + 1, light, flat, taper, ends))
    if level < 2:                                           # a short knob halfway
        k = 1 if seed % 2 else -1
        w = unit(d * .7 + s * k)
        m = p + d * long * .45
        g = G.Stem([m, m + w * long * .2, m + w * long * .36], r * .66, d, .1, 1, 5, 3)
        out.append(G.solid([g.row(0, 1.1, wide=r * .66), g.row(.7, 1, wide=r * .6), g.row(1.0, .55, wide=r * .6)], lambda i, k: G.ink(tips, .5) if i >= 1 else cols(i, k)))
    return join(out)


def drill(a, b, r0, r1, turns, colours, groove, lobes=3, m=18, deep=.70, up=(0, 0, 1)):
    """a twisted lance or tusk from a to b: `lobes` ridges that wind round it (12 triangles a step and lobe). groove = its colour between them"""
    a, b = A(a, float), A(b, float)
    x, y, d = axes(b - a, up)
    n, rows = lobes * 2, []
    for i in range(m + 1):
        t = i / m
        r = r0 + (r1 - r0) * t ** 1.05
        w = 2 * math.pi * turns * t
        rows.append([a + (b - a) * t + (x * math.cos(w + k * 2 * math.pi / n) + y * math.sin(w + k * 2 * math.pi / n)) * r * (1 if k % 2 == 0 else deep) for k in range(n)])
    rows.append([b + d * r1 * 2.6])
    return G.solid(rows, lambda i, k: G.ink(colours, (i + 1) / m, 1.06) if k % 2 else G.ink(groove, (i + 1) / m, .95))


def spire(at, way, long, r, colours, turns=4, n=7, lip=None):
    """a tall snail shell that stands on its opening: whorls with a shoulder, smaller and smaller, tilted like a screw (14 triangles a whorl and side)"""
    x, y, d = axes(way, (0, 1, 0))
    p, rows, tone, z = A(at, float), [], [], 0.0
    size = .70 ** np.arange(turns)
    step = size / size.sum() * long * .92
    for i in range(turns):
        w = r * size[i]
        for h, k in ((.0, .80), (.28, 1.06), (.72, .98), (1.0, .66)):
            rows.append([p + d * (z + step[i] * h + math.sin(a - .8 * i) * w * .16) + (x * math.cos(a) + y * math.sin(a)) * w * k for a in np.arange(n) * 2 * math.pi / n])
            tone.append((i + h) / turns)
        z += step[i]
    rows.append([p + d * long])
    return G.solid(rows, lambda i, k: G.ink(lip, .5) if lip is not None and i < 0 else G.ink(colours, tone[min(max(i, 0), len(tone) - 1)], (1.10, 1.0, .82, .74)[max(i, 0) % 4] * (1 - .05 * (k % 2))))


HOOK = ((0, 0), (.24, -.07), (.50, -.10), (.74, -.04), (.91, .09), (.985, .24), (.94, .36), (.84, .40))              # a breaking wave from the side


def wave_fan(at, look, start, end, longs, wide, colours, up=(0, 0, 1), hook=1.0, foam=None, lap=.045, high=.20, spread=.10):
    """a wing of water: waves side by side like the feathers of a bird, their broad side turned to `look`, each breaking in a hook at its end.
    start, end = degrees of the first and the last one against `up` (towards the right of who looks at it), longs = their lengths, foam = the colour of
    drops that fly off the hooks, spread = how far the roots stand apart -> Skin (about 60 triangles a wave)"""
    x, y, z = axes(look, up)
    n, out = len(longs), []
    for i, long in enumerate(longs):
        a = math.radians(start + (end - start) * i / max(n - 1, 1))
        d, s = x * math.sin(a) + y * math.cos(a), y * math.sin(a) - x * math.cos(a)
        s = s * (1 if hook > 0 else -1)
        o = A(at, float) + s * -spread * i * (1 if hook > 0 else -1) - z * lap * i * long * .3
        p = [o + d * u * long + s * v * long * abs(hook) + z * (.10 * long * math.sin(u * 2.6)) for u, v in HOOK]
        c = F.curve(p, 16)
        w = wide * long ** .8
        out.append(H.sweep(c, np.tile(z, (17, 1)), w, w * high / .34 * .5, ((0, .40, .8), (.20, .84, 1), (.44, 1, 1), (.64, .84, .9), (.80, .56, .8), (.92, .28, .6), (1, 0, 0)), colours, 1.06 if i % 2 else .96, .15))
        if foam is not None:
            t = unit(c[13] - c[11])
            for k, (f, q) in enumerate(((14, .24),)):
                out.append(pearl(c[f] + unit(c[f] - o) * w * (.30 + .22 * k) + t * w * .2, q * w ** .5, foam, 5))
    return join(out)


def plume(path, out, wide, a, b, bands=7, light=None, high=.17, chevron=.75, root=.26, full=.40, rib=None):
    """a broad flat plume like a silk pennant: wide bands of colour a and narrow ones of colour b that meet in a V along its rib, a notch in its edge at every
    band, a long taper to its point (8 triangles a band). out = the way its broad side looks, root = how narrow it starts, full = where it is widest,
    light = its last leaf glows, rib = the colour of a quill that runs along its broad side"""
    c = F.curve(path, 40)
    s = np.linspace(0, 1, 41)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    u = A(out, float) - t * (t @ A(out, float))[:, None]
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    d = np.cross(t, u)
    fat = lambda f: wide * np.interp(f, (0, full * .5, full, .68, .86, 1), (root, .78, 1, .82, .50, .10))        # noqa: E731
    at = lambda f: tuple(A([np.interp(f, s, m[:, i]) for i in range(3)]) for m in (c, t, u, d))                 # noqa: E731

    def row(f, k=1.0):
        p, q, n, e = at(f)
        w = fat(f) * k
        return [p + e * w, p + n * w * high * 1.6 + q * chevron * w, p - e * w, p - n * w * high + q * chevron * w]
    step = A([1.45 if i % 2 == 0 else .62 for i in range(bands)]) * np.linspace(1.15, .85, bands)
    cuts, rows, tone = np.r_[0, np.cumsum(step)] / step.sum() * .80, [], []
    for i in range(bands):                                  # every band starts wider than the one before it ends: the cut edge of a feather
        rows += [row(cuts[i], 1.06), row(cuts[i + 1] - .004, .86)]
        tone += [i, i]
    got = [G.solid(rows + [row(.815, .5)], lambda i, k: G.ink(a if tone[min(max(i, 0), len(tone) - 1)] % 2 == 0 else b, max(i, 0) / len(tone), 1.07 if k in (0, 3) else .88))]
    got.append(G.solid([row(.775, .6), row(.83, 1.04), row(.91, .98), [c[-1] + t[-1] * wide * .3]], light if light is not None else (lambda i, k: G.ink(b, 1, 1.05 if k in (0, 3) else .92))))
    if rib is not None:
        q = [at(f) for f in (.0, .20, .42, .64, .80)]
        got.append(F.bare([F.loft([p + n * fat(f) * high * 1.7 for (p, _, n, _), f in zip(q, (.0, .20, .42, .64, .80))], [(wide * k, wide * k * .7) for k in (.11, .10, .085, .06, .025)], 4, q[2][2], 0)]))
        got[-1].c = [G.ink(rib, .6, 1.0 + .2 * F.normal(k)[2]) for k in got[-1].q]
    return join(got)


def bubble(at, r, look=(0, -1, 0), n=10):
    """-> closed shapes for a glow part: a thin ring and a small shine in it (90 triangles)"""
    from _mech import hoop
    x, y, z = axes(look)
    p = A(at, float)
    return [hoop(p, z, r, r * .09, r * .09, n, bevel=1), F.gem(p + (y - x) * r * .42 + z * r * .05, z, 2, r * .34, r * .16, r * .08, 45)]


def lids(b, eye, colour, parent="Body"):
    """the two lids of one eye (a Skin from inlay) that sits on another part than Head: the L half and the R half.
    parent = {"L": part, "R": part}: two eyes on two parts, a lid for each"""
    for side in "LR":
        x = [i for i, q in enumerate(eye.q) if (q.mean(0)[0] > 0) == (side == "L")]
        p = b.part("Lid" + side, parent if isinstance(parent, str) else parent[side], "lid", "follow")
        mid = np.vstack(eye.q if isinstance(parent, str) else [eye.q[i] for i in x]).mean(0)
        b.put("Lid" + side, F.Skin([mid + (eye.q[i] - mid) * 1.12 for i in x], [A(colour, float)] * len(x)))
        out = F.normal(max((eye.q[i] for i in x), key=lambda q: abs(F.normal(q)[1])))
        p.offs = [tuple(out) for _ in p.verts]


def lean(b, degrees, about=(0, 0, 0)):
    """turns the whole finished creature about x: below 0 its nose goes up. Call it last, before the size is set"""
    from mathutils import Matrix, Vector
    m, o = Matrix.Rotation(math.radians(degrees), 3, "X"), Vector(about)
    for p in b.pet.parts.values():
        p.verts = [m @ (Vector(v) - o) + o for v in p.verts]
        if p.pivot is not None:
            p.pivot = m @ (Vector(p.pivot) - o) + o
        if getattr(p, "offs", None):
            p.offs = [tuple(m @ Vector(v)) for v in p.offs]
    b.emit = {n: m @ (Vector(v) - o) + o for n, v in b.emit.items()}
    return b


PADDLE = ((0, -.30, .30, .9), (.28, -.78, .78, 1), (.62, -1, 1, .8), (.90, -.70, .70, .5), (1, 0, 0, 0))       # a rounded blade for G.fin(shape=PADDLE)


def tergite(p, t, up, w, h, long, plate, trim, tip=.35, flare=.12):
    """one ring of a shrimp's armour over the back of a body: a domed plate that covers the next one, its rear rim in a second colour, a point on each side.
    p = middle of the body there, t = the way to the tail, w, h = half its width and its height, plate, trim = fn(places, directions) -> colours (60 triangles)"""
    t = unit(t)
    u = unit(A(up, float) - t * (A(up, float) @ t))
    s = np.cross(t, u)
    arch = ((-1.0, -.12), (1.0, -.12), (-.90, .48), (.90, .48), (-.45, .90), (.45, .90), (0, 1.0))
    at = lambda f, k, a: [A(p, float) + t * f * long + s * x * w * k + u * z * h * k for x, z in a]            # noqa: E731
    main = F.hull(at(-.50, .90, arch) + at(.42, 1 + flare, arch))
    side = [A(p, float) + t * .62 * long + s * k * w * (1 + flare) * 1.02 - u * h * tip for k in (1, -1)]
    rim = F.hull(at(.30, 1.05 + flare, arch) + at(.50, 1.05 + flare, arch) + side)
    out = [F.bare([main]).paint(plate), F.bare([rim]).paint(trim)]
    return join(out)


def rays(at, look, r0, long, count, wide, colours, up=(0, 0, 1), start=0.0, arc=360.0, thick=.4, sizes=(1, .62), shape="leaf"):
    """flat rays round a middle, large and small in turns (22 to 40 triangles each)"""
    x, y, z = axes(look, up)
    out = []
    for i in range(count):
        a = math.radians(start + arc * (i / count if arc >= 360 else i / max(count - 1, 1)))
        d = x * math.sin(a) + y * math.cos(a)
        k = sizes[i % len(sizes)]
        out.append(G.fin(A(at, float) + d * r0, d, np.cross(d, z), long * k, wide * (.5 + .5 * k), colours, shape, thick))
    return join(out)


def test():
    ramp = [(0, (90, 0, 0)), (1, (255, 0, 0))]
    things = {"shell": shell((0, 0, 0), (0, -1, 0), (0, 0, 1), 1, ramp), "pearl": pearl((0, 0, 0), 1), "pearls": pearls([(0, 0, 0), (1, 0, .3), (2, 0, 0)], .1, big=.5),
              "seastar": seastar((0, 0, 0), (0, -1, .2), 1, ramp, dots=(255, 255, 255)), "tree": tree((0, 0, 0), (0, 0, 1), (1, 0, 0), 1, .12, 3, ramp, ramp, light=(9, 9, 9)),
              "drill": drill((0, 0, 0), (0, -3, 1), .2, .03, 3, ramp, ramp), "spire": spire((0, 0, 0), (0, 0, 1), 1.4, .5, ramp),
              "wave_fan": wave_fan((0, 0, 0), (0, -1, 0), 0, 90, (1, 2, 1), .2, ramp, foam=ramp), "plume": plume([(0, 0, 0), (0, .2, 1), (0, .9, 2)], (0, -1, 0), .3, ramp, ramp, light=(9, 9, 9)),
              "rays": rays((0, 0, 0), (0, -1, 0), 1, 1, 8, .2, ramp), "bubble": F.bare(bubble((0, 0, 0), 1))}
    for name, s in things.items():
        assert not H.holes(s), name
        assert np.isfinite(np.vstack(s.q)).all(), name
        print("%-10s closed, %d triangles" % (name, H.tris(s)), flush=True)
    print("TEST OK", flush=True)


if __name__ == "__main__":
    test()
