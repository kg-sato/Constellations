"""Machine parts in chiselled planes: armour plates, joints, blades with a burning edge, hoops, a walker's leg. All closed shapes for Beast.solid
or F.bare; metal() gives a colour function that is lighter on top."""
import numpy as np

import beast_facets as F
from beast_facets import hull, loft, mix

X = (1, 0, 0)


def metal(light, dark):
    return lambda c, n: mix(light, dark, np.clip(.42 - .62 * n[:, 2], 0, 1))


def drum(at, axis, r, w, n=8):
    """a joint: a short bevelled cylinder, w = half its width"""
    at, a = np.asarray(at, float), np.asarray(axis, float) / np.linalg.norm(axis)
    return loft([at - a * w, at - a * w * .72, at + a * w * .72, at + a * w], [r * .74, r, r, r * .74], n, (0, 0, 1) if abs(a[2]) < .9 else (0, 1, 0))


def plate(at, look, up, outline, thick=.14, inset=.78, back=.06):
    """an armour plate with bevelled edges; outline = convex [(right, up), ...] as seen by somebody it looks at"""
    look, up, at = (np.asarray(q, float) for q in (look, up, at))
    look = look / np.linalg.norm(look)
    r = np.cross(up, look)
    r /= np.linalg.norm(r)
    u = np.cross(look, r)
    o = np.asarray(outline, float)
    m = o.mean(0)
    return hull([at + r * x + u * y + look * z for q, z in ((o, -back), (o, thick * .4), (m + (o - m) * inset, thick)) for x, y in q])


def blade(path, wide, thick, side, m=6, edge=1, hot=.30):
    """a curved blade in the plane that `side` stands on. wide = [half width at the root, middle, ...]; edge = 1 or -1: which side burns
    -> (blade, burning edge for a glow part)"""
    c = F.curve(path, m)
    w = np.interp(np.linspace(0, 1, m + 1), np.linspace(0, 1, len(wide)), wide)
    t = np.gradient(c, axis=0)
    s = np.cross(t, side)
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    rad = lambda k, q: [(max(a * k, 0), max(thick * min(1, a / max(wide)) * q, 0)) for a in w]        # noqa: E731
    return loft(c, rad(1, 1), 4, side, 0), loft(c + s * (w * edge * (1 - hot * .55))[:, None], rad(hot, .72), 4, side, 0)


def hoop(at, axis, r, wide, high, n=16, a0=0.0, arc=360.0, bevel=.7):
    """a ring (or a piece of one) round an axis: r = to its middle line, wide = half its width outward, high = half its height along the axis"""
    at, a = np.asarray(at, float), np.asarray(axis, float) / np.linalg.norm(axis)
    e = np.cross(a, (0, 1, 0) if abs(a[1]) < .9 else (1, 0, 0))
    e /= np.linalg.norm(e)
    g = np.cross(a, e)
    full = arc >= 360
    sec = [(-wide, -high * bevel), (-wide * bevel, -high), (wide * bevel, -high), (wide, -high * bevel), (wide, high * bevel), (wide * bevel, high), (-wide * bevel, high), (-wide, high * bevel)]
    if bevel >= 1:
        sec = [(-wide, -high), (wide, -high), (wide, high), (-wide, high)]
    k, m = len(sec), n if full else n + 1
    v = []
    for i in range(m):
        t = np.radians(a0 + arc * i / n)
        d = e * np.cos(t) + g * np.sin(t)
        v += [at + d * (r + x) + a * z for x, z in sec]
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % m) * k + (j + 1) % k, ((i + 1) % m) * k + j) for i in range(n) for j in range(k)]
    if not full:
        f += [tuple(range(k))[::-1], tuple((m - 1) * k + j for j in range(k))]
    return F.closed(v, f)


def foot(x, y, w=.9, l=1.2, h=.42, toes=3):
    """-> (plates, claws)"""
    base = [hull([(x + a * w * .36, y + l * .34, 0) for a in (-1, 1)] + [(x + a * w * .28, y + l * .26, h * 1.35) for a in (-1, 1)]
                 + [(x + a * w * .44, y - l * .10, 0) for a in (-1, 1)] + [(x + a * w * .34, y - l * .10, h * 1.25) for a in (-1, 1)])]
    claws = []
    for i in range(toes):
        q = 2 * i / (toes - 1) - 1
        cx, r, tip = x + q * w * .36, w * .42 / toes, y - l * (.50 - .10 * q * q)
        base.append(hull([(cx + a * r, y - l * .02, z) for a in (-1, 1) for z in (0, h * .95)] + [(cx + a * r, tip + .08, z) for a in (-1, 1) for z in (0, h * .72)] + [(cx + a * r * .6, tip - .04, h * .2) for a in (-1, 1)]))
        claws.append(hull([(cx + a * r * .55, tip + .06, z) for a in (-1, 1) for z in (.03, h * .55)] + [(cx, tip - .40, .0), (cx, tip - .22, h * .46)]))
    return base, claws


def leg(hip, knee, hock, at, r=.40, **foot_):
    """a walker's leg in its two rigid parts -> dict of shapes: frame and armour of the upper and the lower part, claws. at = (x, y) of the foot"""
    h, k, w = (np.asarray(p, float) for p in (hip, knee, hock))
    s, e = np.sign(h[0]), np.array((at[0], at[1] + .20, .34))
    up = (0, -1, 0)
    plates, claws = foot(*at, **foot_)
    return {
        "frame_up": [drum(h, X, r * 1.05, r * .85), loft([h, k], [r * .5, r * .45], 6, up), drum(k, X, r * .74, r * .92)],
        "up": [loft([h + (s * .10, 0, r * .95), h * .78 + k * .22 + (s * .06, 0, 0), h * .38 + k * .62, h * .16 + k * .84],
                    [(r * .62, r * 1.05), (r * 1.02, r * 1.62), (r * .86, r * 1.16), (r * .62, r * .74)], 8, up, square=.8)],
        "frame_low": [drum(k, X, r * .70, r * 1.02), loft([k, w], [r * .42, r * .38], 6, up), drum(w, X, r * .56, r * .74), loft([w, e], [r * .36, r * .40], 6, up)],
        "low": [loft([k * .76 + w * .24, k * .56 + w * .44, k * .14 + w * .86], [(r * .60, r * .70), (r * .80, r * .98), (r * .56, r * .60)], 8, up, square=.8),
                loft([w * .72 + e * .28, w * .45 + e * .55, w * .1 + e * .9], [(r * .50, r * .50), (r * .68, r * .66), (r * .60, r * .60)], 8, up, square=.8), *plates],
        "claws": claws}


def bolt(at, look, r=.07):
    """a six-sided bolt head"""
    at, d = np.asarray(at, float), np.asarray(look, float) / np.linalg.norm(look)
    return loft([at - d * r * .6, at + d * r * .8], [r, r * .74], 6, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))


def hose(path, r, m=9):
    """a ribbed cable between two places"""
    c = F.curve(path, m)
    up = (1, 0, 0) if np.ptp(c[:, 0]) < .5 * max(np.ptp(c[:, 1]), np.ptp(c[:, 2])) else (0, 1, .2)
    return loft(c, [r * (1.18 if i % 2 else .86) for i in range(m + 1)], 6, up)


def vent(at, look, up, wide, high, n=3, thick=.07):
    """slats that lie over each other -> [plates]"""
    look, up, at = (np.asarray(q, float) for q in (look, up, at))
    up = up / np.linalg.norm(up)
    step = high / n
    return [plate(at + up * (i - (n - 1) / 2) * step, look, up, [(-wide / 2, step * .34), (wide / 2, step * .34), (wide / 2, -step * .34), (-wide / 2, -step * .34)], thick, .78, .08) for i in range(n)]


def chain(path, r, n, thick=.30):
    """n links of a chain along a path, each turned against the next one -> [links]"""
    c = F.curve(path, n)
    out = []
    for i in range(n):
        d = c[i + 1] - c[i]
        t = d / np.linalg.norm(d)
        s = np.cross(t, (1, 0, 0) if abs(t[0]) < .8 else (0, 1, 0))
        s /= np.linalg.norm(s)
        axis = s if i % 2 else np.cross(t, s)
        link = hoop((c[i] + c[i + 1]) / 2, axis, r, r * thick, r * thick, 6, 0, bevel=1)
        m = (c[i] + c[i + 1]) / 2
        out.append((link[0] + np.outer((link[0] - m) @ t, t) * max(0, np.linalg.norm(d) * .62 / r - 1), link[1]))      # stretched, so that it reaches the next one
    return out
