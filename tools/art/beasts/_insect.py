"""Shared pieces of an insect: a thin curved sheet (wing case, plate, ear), a jointed leg in armour, a glass wing with veins."""
import numpy as np

import beast_facets as F
from beasts._trim import band, thorn


def sheet(grid, thick=.08):
    """a closed plate over a grid of points (rows x columns x 3); it is thick on the side of its normal"""
    g = np.asarray(grid, float)
    m, w = g.shape[:2]
    n = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    v, o, f = np.vstack([(g + n * thick / 2).reshape(-1, 3), (g - n * thick / 2).reshape(-1, 3)]), m * w, []
    for i in range(m - 1):
        for j in range(w - 1):
            a, b, c, d = i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j
            f += [(a, b, c), (a, c, d), (o + c, o + b, o + a), (o + d, o + c, o + a)]
    rim = list(range(w)) + [i * w + w - 1 for i in range(1, m)] + [(m - 1) * w + j for j in range(w - 2, -1, -1)] + [i * w for i in range(m - 2, 0, -1)]
    f += [(y, x, o + x, o + y) for x, y in zip(rim, rim[1:] + rim[:1])]
    return F.closed(v, f)


def ball(at, r):
    """a joint of few facets"""
    at = np.array(at, float)
    return F.loft([at + (0, 0, z * r) for z in (-1, -.5, .5, 1)], [r * .45, r, r, r * .45], 6, (0, 1, 0))


def leg(b, tag, hip, knee, foot, r, colour, plate, claw, spikes=2, motion=True):
    """a leg with two joints: a thigh in armour, a thin shin with spikes and two claws. Leg<tag> and Shin<tag>"""
    h, k, e = (np.array(p, float) for p in (hip, knee, foot))
    if motion:
        b.part("Leg" + tag, "Body", "part", "leg", tuple(h))
        b.part("Shin" + tag, "Leg" + tag, "part", "shin", tuple(k))
    s, d, q = 1 if h[0] > 0 else -1, k - h, e - k
    out = np.cross(d, (0, -s, 0))                           # away from the ground
    out = out / np.linalg.norm(out) * (1 if out[2] > 0 else -1)
    b.solid("Leg" + tag, [F.loft([h - d * .12, h + d * .25, h + d * .75, k + d * .02], [r * .8, r * 1.15, r * .95, r * .62], 6, (0, -1, 0))], colour)
    t = np.cross(d / np.linalg.norm(d), out)
    b.solid("Leg" + tag, [F.hull([h + d * a + t * x * r + out * z * r for a, x, z in ((.16, -.95, .55), (.16, .95, .55), (.22, 0, 1.55), (.70, -.85, .55), (.70, .85, .55), (.66, 0, 1.5), (1.04, 0, .95))])], plate)
    back = np.cross(q / np.linalg.norm(q), (0, 1, 0)) * s
    back = back if back[0] * s > 0 else -back
    b.solid("Shin" + tag, [ball(k, r * .92), F.loft([k + q * .02, k + q * .22, k + q * .66, k + q * .93], [r * .80, r * .96, r * .66, r * .44], 6, (0, -1, 0))], colour)
    # a greave with a ridge over the outside of the shin, blades under it, large and small, a ring over the claws
    u = q / np.linalg.norm(q)
    v = np.cross(u, back)
    b.solid("Shin" + tag, [F.hull([k + q * a + v * x * r + back * y * r for a, x, y in ((-.05, -.62, .75), (-.05, .62, .75), (.04, 0, 1.55), (.16, -.86, .60), (.16, .86, .60), (.40, -.60, .55), (.40, .60, .55), (.34, 0, 1.30), (.56, 0, .72))])], plate)
    b.solid("Shin" + tag, [thorn(k + q * a + back * r * .3, k + q * (a + .15 * z) + back * r * 2.3 * z, q, r * .75 * z) for a, z in zip((.58, .74), (.8, .5))][:spikes], plate)
    b.solid("Shin" + tag, [band(k + q * .87, q, r * .50, .12, .05, 6)], claw)
    for y in (-1, 1):
        tip = k + q * .90
        b.solid("Shin" + tag, [F.horn([tip, tip + (s * r * .55, y * r * .8 - r * .3, -.02), np.array((e[0] + s * r * 1.1, e[1] + y * r * 1.7 - r * .8, .01))], r * .40, 4, 2, up=(0, 0, 1), full=.4)], claw)


def pane(root, tip, wide, up, bow=.12, cols=5, shape=(.34, .78, 1.0, .92, .62, .16)):
    """the grid of a long wing: rows from root to tip, columns from its front edge to its back edge"""
    root, tip, up = (np.array(p, float) for p in (root, tip, up))
    d = tip - root
    side = np.cross(d, up)
    side /= np.linalg.norm(side)
    n = np.cross(side, d / np.linalg.norm(d))
    rows = []
    for i, q in enumerate(shape):
        t = i / (len(shape) - 1)
        mid = root + d * t + n * bow * np.linalg.norm(d) * np.sin(np.pi * t)
        rows.append([mid + side * wide * (u * q + .10 * q) for u in np.linspace(-.42, .58, cols)])
    return np.array(rows), n
