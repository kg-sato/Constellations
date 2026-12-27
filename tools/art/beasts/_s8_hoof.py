"""Legs with cloven hooves. Use: from beasts import _s8_hoof"""
import numpy as np

import beast_facets as F

A = np.array


def hoof(x, y, w=.6, l=.8, h=.42):
    """two toes on the ground, their middle at x, y"""
    return [F.hull([(x + s * w * a, y + l * c, z) for a, c, z in ((.05, .46, 0), (.50, .40, 0), (.05, -.54, 0), (.38, -.46, 0), (.05, .34, h), (.40, .28, h), (.05, -.20, h * .96), (.36, -.16, h * .96))]) for s in (1, -1)]


def limb(hip, knee, hock, foot, r, tris=(190, 210), top=(.12, .35), w=.6, l=.8, h=.42):
    """one leg in its two rigid parts -> (upper Skin, lower Skin, the hooves). r = (half width and depth at the hip), at the knee, at the hock.
    foot = (x, y) or (x, y, height above the ground)"""
    hi, k, c = (A(p, float) for p in (hip, knee, hock))
    s = 1 if hi[0] > 0 else -1
    (a, d), rk, rh = r
    f = A((*foot, 0)[:3], float)
    ankle = f + (0, .10 * l, h + .18)
    up = F.skin([F.loft([hi + (-top[0] * s, 0, top[1]), hi, hi * .5 + k * .5, k, k + (k - hi) * .10], [(a * .7, d * .7), (a, d), (a * .80, d * .76), rk, rk * .6], 8, (0, -1, 0))], tris[0])
    low = F.skin([F.blob(k, (rk * .95,) * 3), F.loft([k, k * .5 + c * .5, c, c * .45 + ankle * .55, ankle, f + (0, 0, h * .8)], [rk * .95, rh * 1.12, rh, rh * .92, rh * 1.18, rh * 1.05], 8, (0, -1, 0))], tris[1], .04, 1)
    return up, low, [F.move(q, (0, 0, f[2])) for q in hoof(f[0], f[1], w, l, h)]
