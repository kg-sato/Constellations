"""A heavy horse, for every creature with whole hooves: its legs in two rigid parts, its hooves and its head.
    up, low, hoof = leg(hip, mid, joint, foot, r)       joint = the knee of a foreleg (bends forward), the hock of a hind leg (behind the foot)"""
import numpy as np

import beast_facets as F
from beast_facets import both, hull

A = np.array


def leg(hip, mid, joint, foot, r=((.42, .60), .27, .20), tris=(90, 130), hoof=(.34, .44, .46), top=(.10, .34)):
    """-> (upper Skin, lower Skin, [the hoof]). mid = where the elbow or stifle lies; r = (half width and depth at the hip), at the joint, of the cannon bone;
    hoof = (half width, half length, height)"""
    h, m, k = (A(p, float) for p in (hip, mid, joint))
    s = 1 if h[0] > 0 else -1
    (a, d), rk, rc = r
    w, l, t = hoof
    x, y = foot
    ankle, end = A((x, y + .16, t + .30)), A((x, y + .05, t * .75))
    up = F.skin([F.loft([h + (-top[0] * s, 0, top[1]), h, m, k, k + (k - m) * .12], [(a * .7, d * .7), (a, d), (a * .78, d * .68), rk, rk * .6], 8, (0, -1, 0))], tris[0])
    low = F.skin([F.blob(k, (rk * .96,) * 3), F.loft([k, k * .55 + ankle * .45, ankle, end], [rk * .92, rc, rc * 1.35, rc * 1.25], 7, (0, -1, 0))], tris[1], .04, 1)
    return up, low, [F.loft([(x, y, 0), (x, y, .07), (x, y + .07, t)], [(w, l, l * .8), (w, l, l * .8), (w * .72, l * .62, l * .62)], 8, (0, -1, 0))]


def skull():
    """the shapes of a head round its hinge, facing -Y: a deep cheek, a long nose, flared nostrils, a cheekbone that turns the eye to the front, a hard brow"""
    return [hull([(.28, .42, .36), (.34, -.25, .44), (.46, .02, .10), (.44, -.42, .06), (.34, .40, -.40), (.38, -.28, -.46)], True),
            hull([(.29, -.40, .36), (.17, -1.35, .17), (.22, -1.62, .08), (.25, -1.68, -.10), (.21, -1.60, -.22), (.33, -.50, -.26)], True),
            hull([(.11, -.20, .54), (.09, -1.30, .26), (.19, -1.20, .10), (.25, -.30, .34)], True),
            *both(hull([(.10, -1.52, .17), (.25, -1.44, .17), (.31, -1.62, -.02), (.13, -1.74, .02), (.26, -1.36, -.06)]),
                  hull([(.22, -.80, .06), (.21, -.80, .32), (.50, -.48, .04), (.50, -.44, .34), (.30, -.24, .0), (.26, -.30, .40)]),
                  hull([(.12, -.56, .42), (.42, -.70, .36), (.60, -.30, .54), (.52, .0, .46), (.20, -.10, .58), (.44, -.64, .22)]))]


def jaw():
    return hull([(.28, -.25, -.30), (.29, -.60, -.27), (.18, -1.50, -.23), (.13, -1.58, -.30), (.24, -.22, -.56), (.15, -.90, -.50), (.12, -1.46, -.42)], True)


def ear():
    """the L ear"""
    return hull([(.12, .06, .42), (.40, .06, .34), (.36, .26, .36), (.14, .24, .44), (.18, -.04, .66), (.42, .02, .70), (.30, .02, 1.12), (.32, .14, 1.02)])


def horn(root, way, long, r, turns=1.6, sides=4, rings=14):
    """a lance wound round itself; also -> the thread of light that runs in its groove"""
    root, way = A(root, float), A(way, float) / np.linalg.norm(way)
    x = np.cross(way, (1, 0, 0) if abs(way[0]) < .9 else (0, 1, 0))
    x /= np.linalg.norm(x)
    y = np.cross(way, x)
    v, f = [], []
    turn = lambda t: 2 * np.pi * turns * t                                                                     # noqa: E731
    for i in range(rings):
        t = i / rings
        for k in range(sides):
            g = turn(t) + 2 * np.pi * k / sides
            v.append(root + way * long * t + (x * np.cos(g) + y * np.sin(g)) * r * (1 - t) ** .85)
    v.append(root + way * long)
    for i in range(rings - 1):
        f += [(i * sides + k, i * sides + (k + 1) % sides, i * sides + sides + (k + 1) % sides, i * sides + sides + k) for k in range(sides)]
    last = (rings - 1) * sides
    f += [(last + k, last + (k + 1) % sides, rings * sides) for k in range(sides)] + [tuple(reversed(range(sides)))]
    f = [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]
    thread = []
    for t in np.linspace(.03, .90, 16):
        g = turn(t) + np.pi / sides
        thread.append(root + way * long * t + (x * np.cos(g) + y * np.sin(g)) * r * .76 * (1 - t) ** .85)
    return F.closed(v, f), F.loft(thread, np.linspace(.30, .10, 16) * r, 4, way)


def plate(at, out, wide, high, thick=.16, drop=.35):
    """a shield of armour: a broad top, a point below, a raised middle. out = the way it looks"""
    at, out = np.array(at, float), np.array(out, float) / np.linalg.norm(out)
    side = np.cross(out, (0, 0, 1))
    side /= np.linalg.norm(side)
    up = np.cross(side, out)
    p = lambda x, z, d: at + side * x * wide + up * z * high + out * d                                          # noqa: E731
    return hull([p(x, z, d) for x, z, d in ((-1, .75, -.1), (1, .75, -.1), (-1, .75, thick * .5), (1, .75, thick * .5), (0, 1, thick * .6), (-.9, -.2, -.1), (.9, -.2, -.1), (-.9, -.2, thick * .5), (.9, -.2, thick * .5),
                                            (0, -1 - drop, 0), (0, -.9 - drop, thick * .6), (0, .45, thick * 1.7), (0, -.35, thick * 1.7))])
