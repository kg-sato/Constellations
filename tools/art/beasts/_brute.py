"""Shared arms of creatures that stand on two legs: a shoulder and upper arm, a forearm with a hand, fingers that end in claws."""
import numpy as np

import beast_facets as F


def hand(wrist, down, palm, side, s=1.0, fingers=4, curl=.5, long=1.0, thumb=True):
    """a hand that points `down` and closes towards `palm`; side = 1 for the creature's L hand -> (shapes to melt together, claws)"""
    d, c = (np.array(q, float) / np.linalg.norm(q) for q in (down, palm))
    c = c - d * (c @ d)
    c /= np.linalg.norm(c)
    w, o = np.cross(d, c), np.array(wrist, float)
    w = w if w[0] * side > 0 else -w                        # towards the outside
    at = lambda x, y, z: o + (w * x + c * y + d * z) * s                                                        # noqa: E731
    flesh = [F.hull([at(x * q, y, z) for q in (-1, 1) for x, y, z in ((.30, -.20, -.12), (.30, .20, -.12), (.46, -.24, .42), (.46, .20, .42), (.42, -.18, .74), (.42, .16, .74))])]
    claws = []
    for i in range(fingers):
        q = 2 * i / (fingers - 1) - 1
        r, n = .50 / fingers, long * (1 - .14 * q * q)
        p = [at(q * .34, .0, .62), at(q * .40, .05 + .10 * curl, .62 + .36 * n), at(q * .42, .10 + .52 * curl, .62 + .66 * n)]
        flesh.append(F.loft(p, [(r * s, r * 1.15 * s), (r * 1.02 * s, r * 1.2 * s), (r * .84 * s, r * .9 * s)], 6, c))
        t = (p[2] - p[1]) / np.linalg.norm(p[2] - p[1])
        claws.append(F.horn([p[2] - t * .10 * s, p[2] + t * .30 * s, p[2] + (t * .52 + c * .26 * curl) * s], r * .82 * s, 4, 3, up=c, full=.45))
    if thumb:
        p = [at(-.38, .04, .18), at(-.66, .16, .42), at(-.68, .34, .70)]
        flesh.append(F.loft(p, [.17 * s, .16 * s, .12 * s], 6, c))
        t = (p[2] - p[1]) / np.linalg.norm(p[2] - p[1])
        claws.append(F.horn([p[2] - t * .08 * s, p[2] + t * .26 * s, p[2] + (t * .44 + c * .16) * s], .12 * s, 4, 3, up=c, full=.45))
    return flesh, claws


def arm(shoulder, elbow, wrist, r, end=(), tris=(170, 330), back=(0, 1, 0)):
    """an arm in its two rigid parts -> (upper Skin, lower Skin). r = at the shoulder, at the elbow, the thickest place of the forearm, at the wrist;
    end = shapes that belong to the hand; back = the way the elbow points"""
    s, e, w = (np.array(q, float) for q in (shoulder, elbow, wrist))
    up = np.array(back, float)
    top = F.skin([F.blob(s, (r[0],) * 3), F.loft([s, s * .5 + e * .5, e, e + (e - s) * .08], [r[0] * .92, r[0] * .80, r[1], r[1] * .7], 8, up)], tris[0], .05)
    low = F.skin([F.blob(e, (r[1] * .94,) * 3), F.loft([e, e * .62 + w * .38, e * .2 + w * .8, w], [r[1] * .9, r[2], (r[2] + r[3]) / 2, r[3]], 8, up), *end], tris[1], .045)
    return top, low


def put(b, tag, shoulder, elbow, top, low):
    """Arm<tag> turns about the shoulder, Fore<tag> about the elbow"""
    b.part("Arm" + tag, "Body", "part", "pound", tuple(shoulder))
    b.part("Fore" + tag, "Arm" + tag, "part", "pound", tuple(elbow))
    b.put("Arm" + tag, top)
    b.put("Fore" + tag, low)
