"""_soft: what the soft and the shelled bodies share (AlienJelly SaucerSquid VortexOctopus SpiralNautilus CloudSlime CoilSnail LavaTortoise). Every function takes its places from the
carved builder; what makes one creature differ from the others stands in its own file.
    arm     a tentacle: soft blocks along its line, broad plates on its back that overlap, a paler belly with cups in two rows
    hood    a mantle, a bell or a hump: rows of broad plates round a line that may lean, over a dark core
    spot    a mark that sits in the skin: a dark rim, a bright field
    scute   one plate of a shell in terraces, each step smaller than the one below; it leaves a slit to its neighbour for light or shade
    trunk   a neck or a tail with folds: two crossed blocks for each stretch of a line, a shield below, broad folds on the sides"""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X


def stretches(line, ridge=(0, 0, 1)):
    """for each stretch of a line: its ends, its direction, the way to the ridge and to its left side"""
    for a, z in zip(line, line[1:]):
        a, z = A(a, float), A(z, float)
        d = X.unit(z - a)
        up = X.unit(A(ridge, float) - d * (A(ridge, float) @ d))
        yield a, z, d, up, np.cross(d, up)


def blend(one, two, t):
    """a coat (K.fur) between two others, for limbs that change their colour to the tip"""
    return K.fur(*(F.mix(A(p, float), A(q, float), t) for p, q in zip(one()[:4], two()[:4])))


def cup(clay, part, p, out, r, rim, hole=None, **k):
    """a sucker: a square block that stands on the skin, with hole = the tone of its sunken middle"""
    out = X.unit(out)
    x = X.unit(np.cross(out, (0, 0, 1.0)) if abs(out[2]) < .9 else np.cross(out, (0, 1.0, 0)))
    clay.bar(part, p - x * r, p + x * r, out, r, r * .55, rim, **k)
    if hole:
        clay.bar(part, p - x * r * .52, p + x * r * .52, out, r * .52, r * .20, hole, lift=r * .46, **k)


def arm(clay, part, c, w, down, tone, belly, rim, hole=None, cups=range(2, 9), rich=3, flat=.82):
    """c, w = places and half widths along it (as the carved tentacle has them), down(k) = where its belly looks, tone(k) = the coat of its stretch k, cups = the stretches
    that carry suckers, rich = so many stretches from the root are rounded by a second block"""
    n = len(c) - 1
    for k in range(n):
        a, z = A(c[k], float), A(c[k + 1], float)
        t = X.unit(z - a)
        d = X.unit(A(down(k), float) - t * (A(down(k), float) @ t))
        r, coat = (w[k] + w[k + 1]) / 2, tone(k)
        clay.bar(part, a, z, -d, r * .98, r * flat * .76, coat(-.25 if k % 2 else -.05), cut=(-.10, 1.12), bev=.07 if k <= rich else 0)
        if k < rich:
            clay.bar(part, a, z, -d, r * .74, r * flat, coat(-.05), cut=(-.06, 1.08))
        # a broad plate on its back, each one over the root of the next
        clay.bar(part, a - d * r * flat * .92, z - d * r * flat * 1.04, -d, r * .64, max(.035, r * .13), coat(.30 if k % 2 else .16), cut=(-.12, .96))
        clay.bar(part, a, z, d, r * .66, r * .14, belly, cut=(-.05, 1.05), lift=r * flat * .80)
        if k in cups:
            for s in (1, -1):
                cup(clay, part, (a + z) / 2 + d * r * flat * 1.02 + np.cross(t, d) * s * r * .42, d, max(.045, r * .24), rim, hole)


def hood(clay, part, line, radii, tones, n=9, core=None, over=.20, lift=.075, thick=.06):
    """rows of broad plates round a line in the middle plane, from its foot to its top, like the staves of a barrel: every plate lies along the wall and gets narrower with it.
    radii = (half width, half depth) at every place of the line, tones(i) = (plate, its upper end) of row i, n = how many a row; the rows stand one behind the other, or
    their corners would stick through each other. over = how far a plate reaches past the foot of the next row, on top of it"""
    line = [A(p, float) for p in line]
    axis = [X.unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]) for i in range(len(line))]
    x = A((1.0, 0, 0))

    def wall(i, g):
        u = np.cross(x, axis[i])                            # to the front, or up where the line leans back
        return line[i] + x * math.sin(g) * radii[i][0] + u * math.cos(g) * radii[i][1], X.unit(x * math.sin(g) / radii[i][0] + u * math.cos(g) / radii[i][1])
    for i in range(len(line) - 1):
        if core:
            m = (radii[i][0] + radii[i + 1][0]) / 2, (radii[i][1] + radii[i + 1][1]) / 2
            for p, q in ((.84, .58), (.58, .84)):
                clay.bar(part, line[i], line[i + 1], np.cross(axis[i], x), m[0] * p, m[1] * q, core, cut=(-.10, 1.08))
        for k in range(n):
            g = 2 * math.pi * k / n
            (a, oa), (z, oz) = wall(i, g), wall(i + 1, g)
            o = X.unit(oa + oz)
            wide = [math.pi / n * math.hypot(r_[0] * math.cos(g), r_[1] * math.sin(g)) * .985 for r_ in (radii[i], radii[i + 1])]
            for (t0, t1), w, tone in zip(((-.04, .56), (.50, 1 + over)), ((wide[0] * .75 + wide[1] * .25), (wide[0] * .30 + wide[1] * .70)), tones(i)):
                clay.bar(part, a, z + o * lift, o, w, thick, tone, cut=(t0, t1))


def spot(clay, part, p, out, r, rim, field, high=1.0, **k):
    """a mark in the skin, a square that stands on a corner: p = its middle on the skin"""
    out = X.unit(out)
    x = X.unit(np.cross(out, (0, 0, 1.0)))
    d = X.unit(x + np.cross(out, x) * high)
    clay.bar(part, p - d * r, p + d * r, out, r, .05, rim, **k)
    clay.bar(part, p - d * r * .68, p + d * r * .68, out, r * .68, .04, field, lift=.04, **k)


def scute(clay, part, p, out, up, wide, high, tones, steps=((1, .0, .16), (.74, .13, .12), (.44, .23, .09)), bev=.05, **k):
    """one plate of a shell: p = its middle on the wall, out = away from it, up = along it, wide, high = half sizes, steps = (size, how far out, half thickness), tones = one a step"""
    up = X.unit(A(up, float) - X.unit(out) * (A(up, float) @ X.unit(out)))
    for i, ((q, far, thick), tone) in enumerate(zip(steps, tones)):
        clay.bar(part, p - up * high * q, p + up * high * q, out, wide * q, thick, tone, lift=far, bev=bev if i == 1 else 0, **k)


def trunk(clay, part, line, radii, coat, shield=None, ridge=(0, 0, 1), folds=True):
    """a neck or a tail with folds in its skin: one broad fold a side on every stretch, each over the root of the next; coat = K.fur, shield = tones of the plates below"""
    for i, (a, z, d, up, x) in enumerate(stretches(line, ridge)):
        r, long = (radii[i] + radii[i + 1]) / 2, np.linalg.norm(z - a)
        clay.bar(part, a, z, up, r * .96, r * .72, coat(-.30 if i % 2 else -.10), cut=(-.10, 1.12), bev=.08)
        clay.bar(part, a, z, up, r * .72, r * .97, coat(-.10 if i % 2 else -.30), cut=(-.06, 1.08))
        if folds:
            for s in (1, -1):
                o = X.unit(x * s + up * .12)
                q = (a + z) / 2 + o * r * .93
                clay.bar(part, q - d * long * .55, q + d * long * .58 + o * r * .07, o, r * .62, .06, coat(.22 if i % 2 else .05), bev=.03)
        if shield:
            m = (a + z) / 2 - up * r * .99
            clay.bar(part, m - d * .60 * long, m + d * .52 * long - up * r * .08, -up, r * .70, .11, shield)


def main(own):
    """K.main with one more word in the creature's file: AIM = how far the face lies from the middle of its head, for heads that carry a tall hood or a shell"""
    aim, old = getattr(own, "AIM", None), K.shots
    if aim:
        K.shots = lambda pid, folder, looks, *a, **k: old(pid, folder, [(*v, aim) if v[0] == "Head" and len(v) == 4 else v for v in looks], *a, **k)
    K.main(own)
