"""_soft: what the soft and the shelled bodies share (AlienJelly SaucerSquid VortexOctopus SpiralNautilus CloudSlime CoilSnail LavaTortoise). Every function takes its places from the
carved builder; what makes one creature differ from the others stands in its own file.
    arm     a tentacle in one closed piece: light along its back, a paler belly with cups in two rows
    hood    a mantle, a bell or a hump: one closed piece round a line that may lean
    keep    the finely cut things of a carved part, so that they can come back in gear()
    seat    where such a mark lies flat on the skin
    spot    a mark that sits in the skin: a dark rim, a bright field
    scute   one plate of a shell, a closed piece with wide slopes; it leaves a slit to its neighbour for light or shade
    trunk   a neck or a tail in one closed piece that carries its own pale throat and belly"""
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


def arm(clay, part, c, w, down, tone, belly, rim, hole=None, cups=range(2, 9), tip=None, flat=.82):
    """c, w = places and half widths along it (as the carved tentacle has them), down(k) = where its belly looks, tone(k) = the coat of its stretch k, cups = the stretches
    that carry suckers, tip = the tone of a point that runs out beyond the last place"""
    c, w, n = [A(p, float) for p in c], list(w), len(c) - 1
    look = [X.unit(A(down(k), float)) for k in range(n)]
    look = [look[0], *(X.unit(a + z) for a, z in zip(look, look[1:])), look[-1]]
    if tip:
        c, w, look = [*c, c[-1] + (c[-1] - c[-2]) * .60], [*w, w[-1] * .30], [*look, look[-1]]
    rings, tones = [], []
    for i, (p, r, d) in enumerate(zip(c, w, look)):
        t = X.unit(c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)])
        d = X.unit(d - t * (d @ t))
        rings.append(X.square(p, np.cross(t, d), -d, r * .98, r * flat, r * .30))
    for k in range(n):
        q = tone(k)
        tones.append([q(-.10), q(.12), q(.30), q(.12), q(-.10), q(-.35), belly, q(-.35)])
        if k in cups:
            a, z = c[k], c[k + 1]
            t = X.unit(z - a)
            d = X.unit(look[k] - t * (look[k] @ t))
            r = (w[k] + w[k + 1]) / 2
            for s in (1, -1):
                cup(clay, part, (a + z) / 2 + d * r * flat * .98 + np.cross(t, d) * s * r * .40, d, max(.05, r * .25), rim, hole)
    clay.form(part, rings, tones + [tip] * bool(tip), k=len(clay.all) + len(clay.forms))


def hood(clay, part, line, radii, tones, n=10):
    """one closed piece round a line in the middle plane, from its foot to its top: a mantle, a bell, a hump. radii = (half width, half depth) at every place of the line,
    tones = one for each stretch, or for each stretch a list of n from the front round its left side"""
    line, x, rings = [A(p, float) for p in line], A((1.0, 0, 0)), []
    for i, p in enumerate(line):
        d = X.unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)])
        u = np.cross(x, d)                                  # to the front, or up where the line leans back
        g = 2 * math.pi * (np.arange(n) - .5) / n
        rings.append([p + (x * math.sin(q) * radii[i][0] + u * math.cos(q) * radii[i][1]) / math.cos(math.pi / n) for q in g])
    clay.form(part, rings, list(tones), k=len(clay.all) + len(clay.forms))


def keep(b, part, which=lambda mid: True):
    """the finely cut things that sit on a carved part (horns, a helmet, a golden rim), taken out of it for gear(): K.run empties every part whose name begins with Head"""
    p = b.pet.parts[part]
    q = [A([tuple(p.verts[j]) for j in f]) for f, u in zip(p.faces, p.uvs) if not u]
    c = [x for x, u in zip(p.cols, p.uvs) if not u]
    on = [i for i, g in enumerate(q) if which(g.mean(0))]
    return F.Skin([q[i].view(X.Kept) for i in on], [A(c[i], float) for i in on])


def seat(clay, part, p, way, e=.10):
    """where a mark lies flat on a part: the place that a line against `way` through p meets, and the way the surface looks there"""
    way = X.unit(way)
    x = X.unit(np.cross(way, (0, 0, 1.0)) if abs(way[2]) < .9 else np.cross(way, (0, 1.0, 0)))
    y = np.cross(way, x)
    a, c, d = (clay.hit(part, A(p, float) + q * e, way) for q in (x, y, -x - y))
    n = X.unit(np.cross(c - a, d - a))
    return (a + c + d) / 3, n if n @ way > 0 else -n


def spot(clay, part, p, out, r, rim, field, high=1.0, **k):
    """a mark in the skin, a square that stands on a corner: p = its middle on the skin"""
    out = X.unit(out)
    x = X.unit(np.cross(out, (0, 0, 1.0)))
    d = X.unit(x + np.cross(out, x) * high)
    clay.bar(part, p - d * r, p + d * r, out, r, .05, rim, **k)
    clay.bar(part, p - d * r * .68, p + d * r * .68, out, r * .68, .04, field, lift=.04, **k)


def scute(clay, part, p, out, up, wide, high, tones, steps=((1, -.12), (1, .10), (.70, .25), (.40, .31)), **k):
    """one plate of a shell in one closed piece with wide slopes: p = its middle on the wall, out = away from it, up = along it, wide, high = half sizes, steps = (size, how far
    out), tones = one between two steps, the last one is its top"""
    out = X.unit(out)
    up = X.unit(A(up, float) - out * (A(up, float) @ out))
    x = np.cross(out, up)
    clay.form(part, [X.square(A(p, float) + out * far, x, up, wide * q, high * q, min(wide, high) * q * .26) for q, far in steps], list(tones), k=len(clay.all) + len(clay.forms), **k)


def trunk(clay, part, line, radii, coat, shield=None, ridge=(0, 0, 1), deep=1.0):
    """a neck or a tail in one closed piece: coat = K.fur, light on its ridge, shield = the tone of its throat or belly, deep = how high it is against its width"""
    side = [coat(-.05), coat(.05), coat(.32), coat(.05), coat(-.05), *([shield] * 3 if shield else [coat(-.35)] * 3)]
    clay.tube(part, line, [(r, r * deep) for r in radii], ridge, [side] * (len(line) - 1))


def main(own):
    """K.main with two more words in the creature's file: HEAD = the part that carries the face, for bodies that are all head; AIM = how far the face lies from its middle"""
    head, aim, old = getattr(own, "HEAD", "Head"), getattr(own, "AIM", (0, 0, 0)), K.shots
    K.shots = lambda pid, folder, looks, *a, **k: old(pid, folder, [(head, *v[1:], aim) if v[0] == "Head" and len(v) == 4 else v for v in looks], *a, **k)
    K.main(own)
