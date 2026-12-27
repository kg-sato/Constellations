"""_bolt: lightning as a closed solid: tails, horns, veins and signs; and wear(), which puts a piece of _gear on a part."""
import os
import sys

import numpy as np

from beast_facets import loft

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402


def bolt(a, b, look, w=.2, zig=.3, jogs=1, flat=.35, root=.7, thin=.7):
    """a zigzag from a to its point at b that shows its broad side to `look`. w = half its width, zig = how far it jumps to the side,
    jogs = how often, flat = its thickness against its width, root = its width at a, thin = how much of the width is gone before the point"""
    a, b = np.array(a, float), np.array(b, float)
    side = np.cross(b - a, look)
    side = side / np.linalg.norm(side) * zig
    path, r, total, t = [a], [w * root], jogs + 1 + .3 * jogs, 0
    for _ in range(jogs):
        for step, s in ((1, 1), (.3, -1)):
            t += step / total
            path.append(a + (b - a) * t + side * s)
            r.append(w * (1 - thin * t))
    return loft([*path, b], [(q, q * flat) for q in r] + [0], 4, look, 0)


def wear(b, part, *skins, light=None):
    """puts pieces of _gear on a part; what has the colour `light` goes on its glow part, which is made if it is not there yet
    (Glow<part> for a leg, because names that begin with Leg or Shin are legs)"""
    lit = "Glow" + part if part.startswith(("Leg", "Shin")) else part + "Glow"
    for s in skins:
        s, glow = G.split(s, light) if light is not None else (s, None)
        b.put(part, s, studs=False)
        if glow and glow.q:
            if lit not in b.pet.parts:
                b.part(lit, part, "glow", glow=light)
            b.put(lit, glow, studs=False)
