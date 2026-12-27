"""Shared crystals: six flat sides, a small cut face at the end. They read as sugar, ice or prism, not as spikes or hair."""
import numpy as np

import beast_facets as F


def crystal(root, way, long, r, n=6, cut=.30, slant=.45, up=(0, 0, 1)):
    """one crystal from the root along `way`; cut = the share of its length that the point takes, slant = how far the point sits off the middle"""
    root, way = np.array(root, float), np.array(way, float)
    way /= np.linalg.norm(way)
    up = np.array(up if abs(way @ np.array(up, float)) < .95 else (0, 1, 0), float)
    side = np.cross(way, up)
    side /= np.linalg.norm(side)
    return F.loft([root - way * long * .12, root + way * long * (1 - cut), root + way * long + side * r * slant], [r * .80, r, r * .26], n, up)


def cluster(root, way, long, r, spread=.55, n=6, small=2):
    """a big crystal with smaller ones at its foot -> [shapes]"""
    root, way = np.array(root, float), np.array(way, float)
    way /= np.linalg.norm(way)
    side = np.cross(way, (0, 1, 0) if abs(way[1]) < .9 else (1, 0, 0))
    side /= np.linalg.norm(side)
    out = [crystal(root, way, long, r, n)]
    for i in range(small):
        s = 1 if i % 2 == 0 else -1
        out.append(crystal(root + side * s * r * .75, way + side * s * spread, long * (.60 - .10 * i), r * .62, n))
    return out


def tint(root, long, low, mid, high):
    """dark at the foot, bright at the point, and every flat side a little different"""
    root = np.array(root, float)

    def tone(c, n):
        t = np.linalg.norm(c - root, axis=1) / long
        return F.ramp([(0, low), (.45, mid), (1, high)], t + .16 * n[:, 2] + .07 * np.sin(n[:, 0] * 9 + n[:, 1] * 5))
    return tone
