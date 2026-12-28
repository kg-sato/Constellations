"""_armoured: what insects, spiders and crabs share in version B (kit: _blocks.py, how: docs/FORM_LOOK.md). They wear their skeleton outside, so all of it is few closed pieces with wide
cut edges: a limb is one beam that swells and thins, a wing case one curved plate, a scythe one blade.
sheet   ONE closed curved plate with slanting edges: wing cases, neck shields, the back of a crab, petals. surf(a, y) -> a place in the world (a = degrees from the top to the left side)
bent    a tube for a tail or a horn that bends far              hoop, gem    a metal ring round a body, a stone in a plain setting: for gear()
thigh   Leg<tag>: one beam from the hip to the knee, a long plate on it, a fringe of bristles
shin    Shin<tag>: knee, one beam that flares towards the foot, spikes, claws          blade   the other lower leg: a scythe that stands on its point
arm     a raised foreleg in one part: upper arm, elbow, lower arm                       net     a surface for sheet() through a grid of places (rows along the body)
wing    a glass wing: one thin closed plate, a strong front edge, veins of light
patch   a flat spot that lies on a surface                                               both    puts a finely cut thing on both sides
prong   a heavy horn or a mandible with a ridge, growth rings and teeth                thorn   a small pointed piece: a spike, a tooth, a claw
All lines are in the world; twin=True adds the other side."""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X
from beasts import _insect as I  # noqa: E402


def axes(a, z, up):
    """-> along the line from a to z, up as far as it stands square to that line, and across"""
    d = X.unit(A(z, float) - A(a, float))
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    return d, u, np.cross(d, u)


def around(surf, a, y):
    """a place on a surface and its frame there (columns: across, along, out)"""
    s = X.unit(surf(a + 1, y) - surf(a - 1, y))
    n = X.unit(np.cross(s, surf(a, y + .03) - surf(a, y - .03)))
    return surf(a, y), np.stack([s, np.cross(n, s), n], 1)


def sheet(clay, part, surf, angles, ys, tone, under, thick=.14, cut=.10, lift=0, twin=False):
    """one closed plate on a surface, over all `angles` and `ys`; its four edges slant down over the width `cut`. tone = one tone or tone(row, column), under = the tone of its inside,
    lift = how high its face lies over the surface"""
    da, dy = (cut / np.linalg.norm(surf(q + 1, w) - surf(q, w)) for q, w in ((angles[0], ys[len(ys) // 2]), (angles[-1] - 1, ys[len(ys) // 2])))
    cols = [angles[0] + da, *angles[1:-1], angles[-1] - dy]
    long = np.linalg.norm(surf(angles[len(angles) // 2], ys[-1]) - surf(angles[len(angles) // 2], ys[0])) / (ys[-1] - ys[0])
    rows = [ys[0], ys[0] + cut / long, *ys[1:-1], ys[-1] - cut / long, ys[-1]]
    m, rings, tones = len(cols), [], []
    for i, y in enumerate(rows):
        end = i in (0, len(rows) - 1)
        put = lambda a, h: (lambda p, R: p + R[:, 2] * h)(*around(surf, a, min(max(y, ys[0] + .031), ys[-1] - .031) if end else y)) + (surf(a, y) - surf(a, min(max(y, ys[0] + .031), ys[-1] - .031)) if end else 0)     # noqa: E731, B023
        low = lift - thick * .75
        rings.append(A([put(angles[0], low), *[put(a, low if end else lift) for a in cols], put(angles[-1], low), *[put(a, low if end else lift - thick) for a in cols[::-1]]]))
    get = tone if callable(tone) else lambda i, j: tone
    for i in range(len(rows) - 1):
        r = min(max(i - 1, 0), len(ys) - 2)
        tones.append([get(r, 0), *[get(r, j) for j in range(m - 1)], get(r, m - 2), *[under] * (m + 1)])
    clay.form(part, rings, tones, twin=twin, solid=False, k=len(clay.all) + len(clay.forms))


def net(grid):
    """surf(a, y) through a grid of places, rows along y: a and y count its columns and rows in tens (0, 10, 20 ...)"""
    g = A(grid, float)

    def surf(a, y):
        i, j = (int(min(max(q // 10, 0), n - 2)) for q, n in ((y, g.shape[0]), (a, g.shape[1])))
        u, v = y / 10 - i, a / 10 - j
        return (g[i, j] * (1 - v) + g[i, j + 1] * v) * (1 - u) + (g[i + 1, j] * (1 - v) + g[i + 1, j + 1] * v) * u
    return surf


def wing(clay, part, root, tip, wide, up, tones, rim, glow=None, comb=None, shape=(.22, .62, .95, 1.0, .80, .22), bow=.07, thick=.08, lead=.13, veins=((2, 2), (0, 3), (3, 4)), twin=True):
    """an insect's wing from its root to its tip: tones = from the root to the tip, rim = the tone of its strong front edge, glow = the tone of its veins (they go into part + "Glow"),
    veins = (column at the root, column at the tip) of 5, comb = the tone of a net of cells on it, wide and shape = as in _insect.pane -> its surface (a = 0 to 40 from the front edge back, y = 0 to 50 from the root out)"""
    grid, n = I.pane(root, tip, wide, up, bow, 5, shape)
    if np.cross(grid[2, 1] - grid[2, 0], grid[3, 0] - grid[2, 0]) @ n < 0:
        n = -n
    surf, last = net(grid), 10 * (len(grid) - 1)
    sheet(clay, part, surf, (0, 10, 20, 30, 40), tuple(range(0, last + 1, 10)), lambda i, j: tones[min(i * len(tones) // (len(grid) - 1), len(tones) - 1)], tones[len(tones) // 2], thick=thick, cut=.06, lift=thick / 2, twin=twin)
    m = len(grid)
    clay.tube(part, [q for q in grid[:, 0]], [(lead * q, lead * q) for q in np.interp(np.linspace(0, 1, m), (0, .2, 1), (1, 1.1, .35))], up, rim, twin=twin)
    if glow:
        for c0, c1 in veins:
            clay.tube(part + "Glow", [surf(10 * float(np.interp(y, (0, last), (c0, c1))), y) for y in (last * .06, last * .35, last * .65, last * .90)], [(q, thick / 2 + .035) for q in (.05, .06, .05, .025)], up, glow, twin=twin, n=4)
    if comb:
        for i in range(1, m):                               # a zigzag from row to row makes the cells
            s = [((1, i - 1), (2, i)), ((3, i - 1), (2, i)), ((0, i), (1, i))] if i % 2 else [((2, i - 1), (1, i)), ((2, i - 1), (3, i)), ((3, i), (4, i))]
            for (a0, y0), (a1, y1) in s:
                clay.tube(part, [surf(10 * a0, 10 * y0), surf(5 * (a0 + a1), 5 * (y0 + y1)), surf(10 * a1, 10 * y1)], [(.05, thick / 2 + .04)] * 3, up, comb, twin=twin, n=4)
    return surf


def patch(clay, part, surf, a, y, r, tone, high=.06, n=8, twin=False):
    """a flat round spot with a slanting edge that follows the surface; r = its radius"""
    da, dy = 1 / np.linalg.norm(surf(a + 1, y) - surf(a, y)), .1 / np.linalg.norm(surf(a, y + .1) - surf(a, y))
    ring = lambda k, h: A([(lambda p, R: p + R[:, 2] * h)(*around(surf, a + math.sin(t) * r * k * da, y + math.cos(t) * r * k * dy)) for t in (np.arange(n) + .5) * 2 * math.pi / n])      # noqa: E731
    clay.form(part, [ring(.9, -.10 - high * .4), ring(1, high * .3), ring(.84, high)], tone, twin=twin, k=len(clay.forms))


def both(b, part, *skins):
    """a thing for the L side, and its mirror image for the R side"""
    b.put(part, *skins, studs=False)
    b.put(K.other(part), *[X.mirror(s) for s in skins], studs=False)


def rail(clay, part, surf, line, wide, thick, tone, twin=False):
    """a raised edge in one piece: line = [(a, y), ...] on the surface"""
    mid = line[len(line) // 2]
    clay.tube(part, [surf(a, y) for a, y in line], [(wide, thick)] * len(line), around(surf, *mid)[1][:, 2], tone, twin=twin, n=4)


def hoop(c, rx, rz, tilt, wide, metal="gold", thick=.08, n=10):
    """a ring of metal that sits close on clay.ring(c, rx, rz, tilt=tilt); wide = half its width"""
    d, m, l = X.tones(metal)
    T, w = K.turn((tilt, 0, 0)), 1 / math.cos(math.pi / n)
    ro = lambda t, g: [A(c, float) + T @ A((-math.sin(a) * (rx + g) * w, t, math.cos(a) * (rz + g) * w)) for a in (np.arange(n) + .5) * 2 * math.pi / n]        # noqa: E731
    return X.rings([ro(-wide, -.14), ro(-wide * .55, thick), ro(wide * .55, thick), ro(wide, -.14)], [m, l, m, d], loop=True)


def bent(clay, part, line, sizes, side, tones, twin=False):
    """clay.tube for a line that bends far in one plane: side = square to that plane; sizes = (half width along side, half thickness in the plane)"""
    clay.tube(part, line, [(t, w) for w, t in sizes], side, tones, twin=twin)


def gem(at, out, r, light, metal="gold", n=6):
    """a cut stone in a ring of metal -> (the ring, the stone)"""
    d, m, l = X.tones(metal)
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0) if abs(o[2]) < .9 else (0, 1.0, 0), o))
    y = np.cross(o, x)
    ro = lambda k, z: X.ring_of(n, A(at, float) + o * z * r, x, y, r * k)                                         # noqa: E731
    return X.rings([ro(1.42, -.6), ro(1.36, .22), ro(.96, .30), ro(.90, -.6)], [m, l, d, d], loop=True), X.rings([ro(1.0, -.3), ro(1.0, .22), ro(.58, .56)], [light])


def thorn(clay, part, path, up, r, tones, slim=(1, .62, .30), twin=False):
    """a spike, a tooth, a claw: one piece that runs to a point"""
    n = len(path) - 1
    w = [slim[min(i, len(slim) - 1)] for i in range(n)]
    size = [w[0], *[(a + z) / 2 for a, z in zip(w, w[1:])], .13]
    clay.tube(part, path, [(r * q, r * q) for q in size], up, [tones[min(i, len(tones) - 1)] for i in range(n)], twin=twin, n=4)


def thigh(clay, part, h, k, r, tones, twin=False, ridge=True, fringe=None):
    """the upper leg from the hip h to the knee k in one piece. tones = (light, coat, shade, joint), ridge = the long plate on it (leave it out under a thing), fringe = the tones of its bristles"""
    light, coat, shade, joint = tones
    h, k = A(h, float), A(k, float)
    d, u, s = axes(h, k, (0, 0, 1))
    n = np.linalg.norm(k - h)
    clay.tube(part, [h - d * .85 * r, h - d * .05 * r, h + d * .28 * n, h + d * .68 * n, k - d * .30 * r, k + d * .20 * r], [(q * r, w * r) for q, w in ((.70, .72), (1.04, 1.06), (1.10, 1.12), (.94, .94), (.80, .82), (.62, .64))],
              u, [joint, coat, coat, coat, shade], twin=twin)
    if ridge:
        clay.tube(part, [h + d * q * n + u * r * w for q, w in ((.10, .92), (.30, 1.02), (.66, .90), (.86, .72))], [(q * r, w * r) for q, w in ((.30, .10), (.70, .30), (.58, .28), (.24, .10))], u, light, twin=twin)
    if fringe:
        for i, t in enumerate((.24, .40, .56)):
            p = h + (k - h) * t - u * r * .84
            clay.lock(part, [p, p - u * r * .8 + d * r * .5, p - u * r * 1.2 + d * r * 1.5], -u + d * .4, .52 * r, .16 * r, fringe, slim=(1, .7, .4), twin=twin)


def knee(clay, part, h, k, f, r, tone, twin=False):
    """the one block that covers the joint in every pose; it turns with the lower leg -> away from the bend"""
    d = X.unit(X.unit(k - h) + X.unit(f - k))
    u = X.unit(X.unit(k - h) - X.unit(f - k))
    clay.add(part, k, (.96 * r, 1.04 * r, 1.04 * r), tone=tone, R=np.stack([np.cross(d, u), d, u], 1), twin=twin, bev=.30 * r)
    return u


def shin(clay, part, h, k, f, r, tones, claw, twin=False, spikes=((.58, 1.0), (.84, .9)), reach=.7, claws=((-36, 1), (36, 1), (180, .62)), keel=False):
    """the lower leg of a beetle, a crab or an ant: one beam that flares towards its end, spikes on its outside, claws that hold the ground at f. claw = tones from the root to the tip"""
    light, coat, shade, joint = tones
    h, k, f = (A(q, float) for q in (h, k, f))
    knee(clay, part, h, k, f, r, coat, twin)
    away = X.unit((k - h) * (1, 1, 0))
    d, o, s = axes(k, f, away)
    clay.tube(part, [k + (f - k) * t for t in (0, .22, .52, .82, .93)], [(q * r, w * r) for q, w in ((.80, .78), (.86, .84), (.68, .66), (.88, .82), (.70, .66))], o, [coat, coat, shade, joint], twin=twin)
    if keel:
        clay.tube(part, [k + (f - k) * t + o * r * w for t, w in ((.10, .74), (.30, .84), (.55, .70), (.74, .70))], [(q * r, w * r) for q, w in ((.16, .08), (.36, .24), (.30, .22), (.12, .08))], o, light, twin=twin)
    for t, q in spikes:
        p = k + (f - k) * t + o * .50 * r
        thorn(clay, part, [p, p + o * .74 * r * q + d * .30 * r * q, p + o * 1.15 * r * q + d * .98 * r * q], s, .36 * r * q, (joint, claw[-1]), slim=(1, .62), twin=twin)
    g = k + (f - k) * .93
    g[2] = max(g[2], .50 * r)
    clay.add(part, g, (.64 * r, .66 * r, .48 * r), (0, 0, math.degrees(math.atan2(away[0], -away[1]))), joint, twin=twin, bev=.16 * r)
    for a, q in claws:
        c, e = math.cos(math.radians(a)), math.sin(math.radians(a))
        w = A((away[0] * c - away[1] * e, away[0] * e + away[1] * c, 0)) * r * q * reach
        at = lambda t, z: g * (1, 1, 0) + w * t + (0, 0, z * r)                                                     # noqa: E731, B023
        clay.lock(part, [at(.25, .52), at(1.15, .86), at(2.0, .60), at(2.60, .04)], (0, 0, 1), .42 * r * q ** .5, .40 * r * q ** .5, claw, slim=(1, .78, .44), twin=twin)


def arm(clay, part, s, e, w, r, tones, twin=False):
    """a raised foreleg from the shoulder s over the elbow e to the wrist w. r = (at the shoulder, at the elbow, at the wrist), tones = (upper arm, elbow, lower arm)"""
    s, e, w = (A(q, float) for q in (s, e, w))
    for a, z, p, q, tone in ((s, e, r[0], r[1], tones[0]), (e, w, r[1], r[2], tones[2])):
        up = X.unit(np.cross(z - a, (.3, 1.0, .2)))
        clay.tube(part, [a - (z - a) * .06, a + (z - a) * .14, a + (z - a) * .45, a + (z - a) * .84, z], [(k, k) for k in (p * .80, p, (p + q) * .56, q * .92, q * .80)], up, tone, twin=twin)
    knee(clay, part, s, e, w, r[1] * 1.10, tones[1], twin)


def blade(clay, part, h, k, f, r, steps, edge, joint, twin=False, wide=.42, bend=.50, teeth=((.34, .9), (.58, .66)), spur=1.25):
    """the lower leg as a scythe: one long blade in the plane of the leg from the knee to its point, a cutting edge outside, a rib along both flat sides, teeth on its back.
    steps = the tones of the blade from the knee to the point, edge = the tones of edge and spur, joint = the tone of the knee, bend = how far the point turns in"""
    h, k, f = (A(q, float) for q in (h, k, f))
    u = knee(clay, part, h, k, f, r, joint, twin)
    d, o, s = axes(k, f, X.unit((k - h) * (1, 1, 0)))
    at = lambda t: k + (f - k) * t - o * bend * float(np.interp(t, (0, .3, .6, .85, 1), (-.10, -.45, .10, .50, 1)))          # noqa: E731
    half = lambda t: wide * float(np.interp(t, (0, .10, .28, .60, .85, 1), (.62, .92, 1, .68, .36, .06)))          # noqa: E731
    thick = lambda t: float(np.interp(t, (0, .3, 1), (.62, .54, .12))) * r                                         # noqa: E731
    ts = 1 - (1 - np.linspace(0, 1, len(steps) + 1)) ** 1.25
    clay.tube(part, [at(t) for t in ts], [(half(t), thick(t)) for t in ts], s, list(steps), twin=twin)
    e = [t for t in ts if t < .93]
    clay.tube(part, [at(t) + o * half(t) for t in e], [(.095, thick(t) * .62) for t in e], s, edge[0], twin=twin)
    clay.tube(part, [at(t) - o * half(t) * .10 for t in e[1:]], [(half(t) * .30, thick(t) * (1.40 if i else 1.0)) for i, t in enumerate(e[1:])], s, list(steps[2:len(e)]) or steps[0], twin=twin)
    for t, q in teeth:
        p = at(t) - o * half(t) * .75
        thorn(clay, part, [p, p - o * .30 * q + d * .16 * q, p - o * .46 * q + d * .66 * q], s, .17 * q, (steps[min(int(t * len(steps)), len(steps) - 1)], edge[-1]), slim=(1, .6), twin=twin)
    if spur:
        thorn(clay, part, [k + u * r * .7, k + u * (r + .30 * spur) + o * .06, k + u * (r + .66 * spur) + o * .20], s, .42 * r, (edge[0], edge[1]), slim=(1, .6), twin=twin)
    return at


def prong(clay, part, path, side, wide, high, tones, m=7, slim=(.94, 1, .92, .80, .64, .42, .12), ridge=None, rings=(), teeth=(), twin=False):
    """a heavy horn in one piece along a line that lies in one plane. side = square to that plane, wide = half its size along side, high = in the plane, tones = from the root to the tip,
    slim = its size from the root to the tip, ridge = the tone of a second piece on its back, rings = (place, tone) of growth rings, teeth = (place on the line 0 to 1, length: above 0 on
    its back, below 0 on its belly) -> a place on it, its direction and its size there"""
    c, side = F.curve(path, m), X.unit(side)
    size = [float(np.interp(i / m, np.linspace(0, 1, len(slim)), slim)) for i in range(m + 1)]
    pick = lambda i: tones[min(i * len(tones) // m, len(tones) - 1)]                                             # noqa: E731
    clay.tube(part, c, [(high * q, wide * q) for q in size], side, [pick(i) for i in range(m)], twin=twin)
    way = [X.unit(c[min(i + 1, m)] - c[max(i - 1, 0)]) for i in range(m + 1)]
    if ridge:
        clay.tube(part, [c[i] + np.cross(way[i], side) * high * size[i] * .92 for i in range(m)], [(wide * q * .58, high * q * .24) for q in size[:m]], np.cross(way[m // 2], side), ridge, twin=twin)
    at = lambda t: (A([np.interp(t * m, range(m + 1), c[:, j]) for j in range(3)]), way[int(round(t * m))], float(np.interp(t * m, range(m + 1), size)))      # noqa: E731
    for t, tone in rings:
        p, d, q = at(t)
        clay.bar(part, p - d * .08, p + d * .08, side, high * q * 1.12, wide * q * 1.14, tone, bev=.06, twin=twin)
    for t, long in teeth:
        p, d, q = at(t)
        n, l = np.cross(d, side) * math.copysign(1, long), abs(long)
        p = p + n * high * q * .70
        thorn(clay, part, [p, p + n * l * .50 + d * l * .10, p + n * l * 1.0 + d * l * .42], side, .30 * l, (pick(int(t * m)), tones[-1]), slim=(1, .62), twin=twin)
    return at
