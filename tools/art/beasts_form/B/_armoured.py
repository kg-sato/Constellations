"""_armoured: what insects, spiders and crabs share in version B "all blocks" (kit: _blocks.py, how: docs/FORM_LOOK.md). They wear their skeleton outside, so every limb is a beam with
plates laid on it, and every back is a dome of plates.
shell   plates on a curved surface: wing cases, neck shields, the back of a crab. surf(a, y) -> a place in the world, a = degrees from the top to the left side, y = along the body
rail    a raised edge along a line on such a surface            hoop    a finely cut metal ring round a body, for gear()
thigh   Leg<tag>: hip, core, upper plate, two side plates, the muscle below, a fringe of bristles
shin    Shin<tag>: knee, three beams, keel, spikes, a foot of claws      blade   the other lower leg: one long scythe that stands on its point
prong   a heavy horn or a mandible of beams with a ridge, growth rings and teeth       spike   a thorn of plain bars, for all that is small
gem     a cut stone in a plain ring of metal, a third of the triangles of X.jewel
All lines are in the world; twin=True adds the other side."""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X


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


def shell(clay, part, surf, angles, ys, tone, thick=.10, lean=0, lap=1.05, lift=0, **k):
    """rows of plates between the lines `angles` and `ys`. tone(row, column) -> the tone of a plate, or None for a hole, or (tone, how much higher it lies).
    lean = degrees that the hind edge of every plate stands off, so that it lies on the next one"""
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        for j, (a0, a1) in enumerate(zip(angles, angles[1:])):
            t = tone(i, j)
            if t is None:
                continue
            t, more = t if len(t) == 2 else (t, 0)
            a, y = (a0 + a1) / 2, (y0 + y1) / 2
            p, R = around(surf, a, y)
            R = R @ K.turn((lean, 0, 0))
            clay.add(part, p + R[:, 2] * (lift + more - thick), (np.linalg.norm(surf(a1, y) - surf(a0, y)) / 2 * lap, np.linalg.norm(surf(a, y1) - surf(a, y0)) / 2 * lap, thick), tone=t, R=R, **k)


def rail(clay, part, surf, line, wide, thick, tone, **k):
    """a raised edge: line = [(a, y), ...] on the surface"""
    for (a0, y0), (a1, y1) in zip(line, line[1:]):
        clay.bar(part, surf(a0, y0), surf(a1, y1), around(surf, (a0 + a1) / 2, (y0 + y1) / 2)[1][:, 2], wide, thick, tone, cut=(-.05, 1.05), **k)


def hoop(c, rx, rz, tilt, wide, metal="gold", thick=.08, n=10):
    """a ring of metal that sits close on clay.ring(c, rx, rz, tilt=tilt); wide = half its width"""
    d, m, l = X.tones(metal)
    T, w = K.turn((tilt, 0, 0)), 1 / math.cos(math.pi / n)
    ro = lambda t, g: [A(c, float) + T @ A((-math.sin(a) * (rx + g) * w, t, math.cos(a) * (rz + g) * w)) for a in (np.arange(n) + .5) * 2 * math.pi / n]        # noqa: E731
    return X.rings([ro(-wide, -.12), ro(-wide, thick * .5), ro(-wide * .6, thick), ro(wide * .6, thick), ro(wide, thick * .5), ro(wide, -.12)], [d, l, m, l, d, d], loop=True)


def gem(at, out, r, light, metal="gold", n=6):
    """a cut stone in a ring of metal -> (the ring, the stone)"""
    d, m, l = X.tones(metal)
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0) if abs(o[2]) < .9 else (0, 1.0, 0), o))
    y = np.cross(o, x)
    ro = lambda k, z: X.ring_of(n, A(at, float) + o * z * r, x, y, r * k)                                         # noqa: E731
    return X.rings([ro(1.42, -.6), ro(1.36, .22), ro(.96, .30), ro(.90, -.6)], [m, l, d, d], loop=True), X.rings([ro(1.0, -.3), ro(1.0, .22), ro(.58, .56)], [light])


def spike(clay, part, path, up, r, tones, slim=(1, .56, .30), **k):
    """a thorn or a tooth of square bars without broken edges"""
    path = [A(p, float) for p in path]
    for i, (a, z) in enumerate(zip(path, path[1:])):
        w = r * slim[min(i, len(slim) - 1)]
        clay.bar(part, a, z, up, w, w, tones[min(i, len(tones) - 1)], cut=(-.10 if i else 0, 1), **k)


def thigh(clay, part, h, k, r, tones, twin=False, ridge=True, fringe=None):
    """the upper leg from the hip h to the knee k. tones = (light, coat, shade, joint), ridge = a second plate on the upper one (leave it out under a thing), fringe = the tones of its bristles"""
    light, coat, shade, joint = tones
    h, k = A(h, float), A(k, float)
    d, u, s = axes(h, k, (0, 0, 1))
    n, soft = np.linalg.norm(k - h), .04 if r > .4 else 0        # broken edges only on a thick limb
    clay.add(part, h, (1.12 * r, 1.05 * r, 1.12 * r), tone=joint, R=np.stack([np.cross(d, u), d, u], 1), twin=twin, bev=.07)
    clay.bar(part, h, k, u, .80 * r, .84 * r, shade, cut=(-.05, 1), bev=.05, twin=twin)
    clay.bar(part, h, k, u, 1.02 * r, .34 * r, coat, cut=(.14, .86), lift=.78 * r, bev=.06, twin=twin)
    if ridge:
        clay.bar(part, h, k, u, .56 * r, .22 * r, light, cut=(.20, .74), lift=1.14 * r, bev=.04, twin=twin)
    for e in (1, -1):
        clay.bar(part, h + s * e * .82 * r, k + s * e * .66 * r, s * e, .56 * r, .22 * r, coat, cut=(.20, .90), bev=soft, twin=twin)
    clay.bar(part, h, k, -u, .60 * r, .34 * r, joint, cut=(.22, .74), lift=.74 * r, bev=soft, twin=twin)
    clay.bar(part, h, k, u, .98 * r, .98 * r, light, cut=(1 - .52 * r / n, 1 - .20 * r / n), twin=twin, bev=soft)      # the rim before the knee
    if fringe:
        clay.coat(part, h + (k - h) * .30 - u * .86 * r, -u, d - u * .5, 2, 3, .62 * r, 1.5 * r, fringe, lift=26, thick=.05, twin=twin)


def knee(clay, part, h, k, f, r, tones, twin=False):
    """the block that covers the joint in every pose, and a cap on it; it turns with the lower leg"""
    light, coat, _, joint = tones
    d = X.unit(X.unit(k - h) + X.unit(f - k))
    u = X.unit(X.unit(k - h) - X.unit(f - k))               # away from the bend
    s = np.cross(d, u)
    clay.add(part, k, (.94 * r, 1.0 * r, 1.0 * r), tone=joint, R=np.stack([s, d, u], 1), twin=twin, bev=.09)
    clay.add(part, k + u * .92 * r, (.74 * r, .80 * r, .26 * r), tone=coat, R=np.stack([s, d, u], 1), twin=twin, bev=.06)
    return u


def shin(clay, part, h, k, f, r, tones, claw, twin=False, spikes=((.40, .8), (.60, 1.0), (.80, .8)), reach=1.0, keel=True):
    """the lower leg of a beetle, a crab or an ant: it flares towards its end, spikes stand on its outside, two claws and a spur hold the ground at f. claw = tones from the root to the tip"""
    light, coat, shade, joint = tones
    h, k, f = (A(q, float) for q in (h, k, f))
    knee(clay, part, h, k, f, r, tones, twin)
    away = X.unit((k - h) * (1, 1, 0))
    d, o, s = axes(k, f, away)
    for a, z, w, t, tone in ((.0, .40, .78, .76, shade), (.30, .70, .70, .66, coat), (.60, .90, .82, .74, shade)):
        clay.bar(part, k, f, o, w * r, t * r, tone, cut=(a, z), bev=.05, twin=twin)
    clay.bar(part, k, f, o, .92 * r, .84 * r, light, cut=(.80, .87), twin=twin)                              # the rim over the foot
    if keel:
        clay.bar(part, k, f, o, .40 * r, .22 * r, light, cut=(.14, .76), lift=.78 * r, bev=.03, twin=twin)
    for t, q in spikes:
        p = k + (f - k) * t + o * .56 * r
        spike(clay, part, [p, p + o * .66 * r * q + d * .30 * r * q, p + o * 1.12 * r * q + d * .92 * r * q], s, .32 * r * q, (joint, claw[-1]), slim=(1, .56), twin=twin)
    g = k + (f - k) * .93
    g[2] = max(g[2], .50 * r)
    clay.add(part, g, (.60 * r, .62 * r, .48 * r), (0, 0, math.degrees(math.atan2(away[0], -away[1]))), joint, twin=twin, bev=.05)
    for a, q in ((-36, 1), (36, 1), (180, .62)):
        c, e = math.cos(math.radians(a)), math.sin(math.radians(a))
        w = A((away[0] * c - away[1] * e, away[0] * e + away[1] * c, 0)) * r * q * reach
        at = lambda t, z: g * (1, 1, 0) + w * t + (0, 0, z * r)                                                     # noqa: E731, B023
        clay.horn(part, [at(.25, .60), at(1.15, .98), at(2.0, .66), at(2.60, .05)], (0, 0, 1), .40 * r * q ** .5, claw, slim=(1, .78, .46), twin=twin)


def blade(clay, part, h, k, f, r, tones, edge, steps, twin=False, wide=.42, bend=.50, teeth=((.34, .9), (.58, .66)), spur=1.25, m=7):
    """the lower leg as a scythe: one long blade in the plane of the leg, in steps from the knee to its point, with a cutting edge outside, a rib along both flat sides and teeth on its
    back. tones as in thigh, edge = the tones of the edge and the spur, steps = the tones of the blade from the knee to the point, bend = how far the point turns in, m = the number of steps"""
    light, coat, shade, joint = tones
    h, k, f = (A(q, float) for q in (h, k, f))
    u = knee(clay, part, h, k, f, r, (light, coat, shade, joint), twin)
    away = X.unit((k - h) * (1, 1, 0))
    d, o, s = axes(k, f, away)
    at = lambda t: k + (f - k) * t - o * bend * float(np.interp(t, (0, .3, .6, .85, 1), (-.10, -.45, .10, .50, 1)))      # noqa: E731
    half = lambda t: wide * float(np.interp(t, (0, .10, .28, .60, .85, 1), (.62, .92, 1, .68, .36, .08)))          # noqa: E731
    thick = lambda t: float(np.interp(t, (0, .3, 1), (.58, .50, .16))) * r                                         # noqa: E731
    ts = .02 + .98 * (1 - (1 - np.linspace(0, 1, m + 1)) ** 1.25)
    for i, (a, z) in enumerate(zip(ts, ts[1:])):
        t = (a + z) / 2
        p, q = at(a), at(z)
        e, n, _ = axes(p, q, o)
        last = i == m - 1
        clay.bar(part, p, q, s, half(t), thick(t), steps[min(i * len(steps) // m, len(steps) - 1)], cut=(-.10, 1 if last else 1.04), bev=0 if i else .04, twin=twin)
        if not last:
            clay.bar(part, p + n * half(t), q + n * half(t), s, .085, thick(t) * .62, edge[0], cut=(-.06, 1.06), twin=twin)
        if i < m - 2:
            clay.bar(part, p - n * half(t) * .10, q - n * half(t) * .10, s, half(t) * .30, thick(t) * 1.42, steps[min((i + 1) * len(steps) // m, len(steps) - 1)], cut=(-.02, .90), twin=twin)
    for t, q in teeth:
        p = at(t) - o * half(t) * .8
        spike(clay, part, [p, p - o * .30 * q + d * .16 * q, p - o * .46 * q + d * .60 * q], s, .15 * q, (shade, edge[-1]), slim=(1, .5), twin=twin)
    if spur:
        spike(clay, part, [k + u * r * .7, k + u * (r + .30 * spur) + o * .06, k + u * (r + .62 * spur) + o * .20], s, .40 * r, (edge[0], edge[1]), slim=(1, .5), twin=twin)
    return at


def prong(clay, part, path, side, wide, high, tones, m=6, slim=(1, .95, .86, .74, .55, .30), ridge=None, rings=(), teeth=(), twin=False):
    """a heavy horn along a line that lies in one plane. side = square to that plane, wide = half its size along side, high = in the plane, tones = from the root to the tip, ridge = the
    tone of the bars on its back, rings = (place, tone) of growth rings, teeth = (place on the line 0 to 1, length: above 0 on its back, below 0 on its belly) -> the line"""
    c, side = F.curve(path, m), X.unit(side)
    for i in range(m):
        a, z, q = c[i], c[i + 1], slim[min(i * len(slim) // m, len(slim) - 1)]
        n = np.cross(X.unit(z - a), side)
        clay.bar(part, a, z, side, high * q, wide * q, tones[min(i * len(tones) // m, len(tones) - 1)], cut=(-.10 if i else 0, 1 if i == m - 1 else 1.06), bev=.06, twin=twin)
        if ridge and i < m - 1:
            clay.bar(part, a, z, n, wide * q * .56, high * q * .22, ridge, cut=(.02, .94), lift=high * q, twin=twin)
    at = lambda t: (A([np.interp(t * m, range(m + 1), c[:, j]) for j in range(3)]), X.unit(c[min(int(t * m), m - 1) + 1] - c[min(int(t * m), m - 1)]), float(np.interp(t * m, np.linspace(0, m - 1, len(slim)), slim)))      # noqa: E731
    for t, tone in rings:
        p, d, q = at(t)
        clay.bar(part, p - d * .07, p + d * .07, side, high * q * 1.13, wide * q * 1.16, tone, bev=.03, twin=twin)
    for t, long in teeth:
        p, d, q = at(t)
        n, l = np.cross(d, side) * math.copysign(1, long), abs(long)
        p = p + n * high * q * .75
        spike(clay, part, [p, p + n * l * .52 + d * l * .10, p + n * l * .92 + d * l * .42], side, .26 * l, (tones[0], tones[-1]), slim=(1, .52), twin=twin)
    return at
