"""The game's block clouds as pieces of a creature: chamfered blocks of a few sizes that sit in each other, light on top, sky blue below."""
import numpy as np

import beast_facets as F


def block(at, size, rot=(0, 0, 0), cut=.22):
    """one chamfered block; size = its half lengths, cut = how much of the smallest one the edges lose"""
    s = np.array(size, float)
    c = cut * s.min()
    pts = [(x * (s[0] - c * (i != 0)), y * (s[1] - c * (i != 1)), z * (s[2] - c * (i != 2))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for i in range(3)]
    return F.move(F.hull(pts), at, rot)


def tone(top, low, base, high):
    """a colour function: `top` on what looks up and out, `low` on what looks down, a little darker from `high` to `base`"""
    def fn(c, n):
        k = np.clip(.72 + .62 * n[:, 2], 0, 1) * (.80 + .20 * np.clip((c[:, 2] - base) / (high - base), 0, 1))
        return F.mix(low, top, k)
    return fn
