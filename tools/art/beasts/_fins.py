"""Shared fins, teeth and sizes for creatures that swim or float (from beasts import _fins)."""
import numpy as np

import beast_facets as F


def fin(path, chords, thick=.10, up=(0, 0, 1), rim=(0, .16, 0), m=6):
    """a scythe-shaped fin along its span -> (the fin, a thinner copy moved by `rim` that shows as a bright edge behind it).
    chords = its depth from front to back along the span, 0 = a point; thick = its half thickness against half its depth;
    up = the direction it is thin in"""
    c = F.curve(path, m)
    w = np.interp(np.linspace(0, 1, m + 1), np.linspace(0, 1, len(chords)), chords) / 2
    at = np.linspace(.35, 1, m + 1)[:, None]                # the edge starts narrow at the root
    return (F.loft(c, [(q, q * thick) if q > 1e-6 else 0 for q in w], 6, up, 0),
            F.loft(c + at * np.array(rim, float), [(q, q * thick * .3) if q > 1e-6 else 0 for q in w], 6, up, 0))


def teeth(line, out, size, long, lean=0.0, flat=.45, down=(0, 0, -1)):
    """broad pointed teeth along a jaw. line = where they stand, out = the way they face at each place, size and long = per tooth"""
    p, got = np.asarray(line, float), []
    for i, (a, o) in enumerate(zip(p, np.asarray(out, float))):
        d = np.array(down, float) + o * lean
        got.append(F.horn([a, a + d / np.linalg.norm(d) * long[i]], size[i], 4, 1, up=o, flat=flat, full=0))
    return got


def by_length(b, studs):
    """sets the height in the game so that the creature's longer side on the ground measures `studs`"""
    v = np.array([tuple(p) for n in b.pet.order if b.pet.parts[n].kind != "lid" for p in b.pet.parts[n].verts])
    size = np.ptp(v, axis=0)
    b.game = round(float(studs * size[2] / max(size[:2])), 2)
    return b
