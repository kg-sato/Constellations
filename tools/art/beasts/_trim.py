"""Small pieces that finish a creature: a blade that grows out of a plate, a ring round a limb, a bell, an anchor."""
import numpy as np

import beast_facets as F


def thorn(root, tip, along, wide, thick=.35, hook=.25):
    """a blade with a ridge that grows out of a plate: a broad foot along `along`, a hooked edge, a worn tip. thick against wide"""
    a, t, s = (np.array(p, float) for p in (root, tip, along))
    s /= np.linalg.norm(s)
    d = t - a
    n = np.cross(d, s)
    n *= wide * thick / np.linalg.norm(n)
    m = a + d * .55 - s * wide * hook
    return F.hull([a - s * wide - d * .15, a + s * wide - d * .15, a + n - d * .1, a - n - d * .1, a + d * .18 + n * 1.15, a + d * .18 - n * 1.15, a + s * wide * .7 + d * .3,
                   m - s * wide * .45, m + s * wide * .30, m + n * .6, m - n * .6, t + s * wide * .06, t - s * wide * .06 + d * .02])


def band(at, way, r, wide, rise=.06, n=8):
    """a bevelled ring round a limb: closed, the limb runs through it. r = half width or (side, up)"""
    at, d = np.array(at, float), np.array(way, float) / np.linalg.norm(way)
    q = np.array((r, r) if np.isscalar(r) else r, float)
    return F.loft([at + d * wide * x for x in (-.5, -.3, .3, .5)], [tuple(q), tuple(q + rise), tuple(q + rise), tuple(q)], n, (0, 0, 1) if abs(d[2]) < .8 else (0, 1, 0))


def bell(at, r, tilt=(0, 0, 0)):
    """a hanging bell, its loop at `at` -> (the bell, its clapper)"""
    prof = [(0, .10), (-.10, .34), (-.30, .52), (-.95, .66), (-1.20, .92), (-1.34, .92)]
    v = [F.loft([(0, 0, z * r) for z, _ in prof], [q * r for _, q in prof], 8, (0, 1, 0)), F.loft([(0, 0, z * r) for z in (.22, .10, -.06)], [.10 * r, .20 * r, .12 * r], 6, (0, 1, 0))]
    c = F.loft([(0, 0, z * r) for z in (-1.30, -1.44, -1.62)], [.14 * r, .28 * r, .12 * r], 6, (0, 1, 0))
    return [F.move(q, at, tilt) for q in v], [F.move(c, at, tilt)]


def anchor(at, size, tilt=(0, 0, 0)):
    """an anchor that hangs from its ring at `at`, flat across x"""
    k = lambda *p: tuple(q * size for q in p)       # noqa: E731
    arm = [k(0, -.02, -1.50), k(0, -.34, -1.44), k(0, -.62, -1.18), k(0, -.74, -.86)]
    out = [F.loft([k(0, 0, 0), k(0, 0, -.20), k(0, 0, -1.40), k(0, 0, -1.62)], [.07 * size, .10 * size, .12 * size, .05 * size], 6, (0, 1, 0)),
           F.loft([k(0, -.46, -.30), k(0, -.40, -.30), k(0, .40, -.30), k(0, .46, -.30)], [.05 * size, .09 * size, .09 * size, .05 * size], 6)]
    fluke = F.hull([k(x, y, z) for x, y, z in ((-.05, -.66, -.98), (.05, -.66, -.98), (0, -.92, -.62), (-.20, -.66, -.72), (.20, -.66, -.72), (0, -.56, -.70))])
    for side in (1, -1):
        out += [F.move((q[0] * (1, side, 1), q[1] if side > 0 else [tuple(reversed(f)) for f in q[1]])) for q in (F.loft(arm, [.13 * size, .13 * size, .11 * size, .07 * size], 6, (1, 0, 0)), fluke)]
    ring = F.loft([k(-.05, 0, .10), k(-.03, 0, .10), k(.03, 0, .10), k(.05, 0, .10)], [.13 * size, .17 * size, .17 * size, .13 * size], 8, (0, 0, 1))
    return [F.move(q, at, tilt) for q in (*out, ring)]
