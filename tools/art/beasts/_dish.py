"""A bowl that listens or sends: a bat's ear, a radar dish, an antenna crest. Closed, with a thick rim."""
import numpy as np

import beast_facets as F


def frame(look, up):
    look, up = np.asarray(look, float), np.asarray(up, float)
    look = look / np.linalg.norm(look)
    r = np.cross(up, look)
    r /= np.linalg.norm(r)
    return r, np.cross(look, r), look


def dish(at, look, up, outline, deep=.45, thick=.10, rings=3, bands=(), lift=.05):
    """at = the middle of the rim, look = where the bowl opens to, outline = [(right, up), ...] of the rim.
    bands = [(from, to), ...] shares of the radius -> (the bowl, [rings that lie in it, for a glow part], fn(share) -> the bottom at that share)"""
    r, u, d = frame(look, up)
    at, o = np.asarray(at, float), np.asarray(outline, float)
    n = len(o)
    ring = lambda t, back=0.0: [at + (r * x + u * y) * t - d * (deep * (1 - t * t) + back) for x, y in o]        # noqa: E731
    share = np.linspace(1, 0, rings + 1)[:-1]
    side = []
    for back in (0, thick):
        side.append([ring(t, back if t < 1 else back * .8) for t in share])
    v = [p for s in side for q in s for p in q] + [at - d * deep, at - d * (deep + thick)]
    f, m = [], rings * n
    for i in range(rings - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            f += [(a, b, b + n, a + n), (m + a, m + a + n, m + b + n, m + b)]
    for k in range(n):
        a, b = (rings - 1) * n + k, (rings - 1) * n + (k + 1) % n
        f += [(a, b, 2 * m), (m + b, m + a, 2 * m + 1), (k, m + k, m + (k + 1) % n, (k + 1) % n)]
    out = []
    for t0, t1 in bands:
        w = [p for t, e in ((t0, -lift), (t1, -lift), (t1, .04), (t0, .04)) for p in ring(t, e)]
        g = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % 4) * n + (k + 1) % n, ((i + 1) % 4) * n + k) for i in range(4) for k in range(n)]
        out.append(F.closed(w, g))
    return F.closed(v, f), out, lambda t=0.0: at - d * deep * (1 - t * t)
