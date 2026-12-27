"""Cyber Mothership: colours of skins and metal, circuit lines that lie on a surface, blades of light in a steel grip, floating rings.
    from beasts import _s9_cyber as C"""
import numpy as np

import beast_facets as F
from beast_facets import flip, hull, loft, mix
from beasts import _gear as G
from beasts import _mech as M

A = np.array


def tone(top, base, deep, speck=.05):
    """a skin: lighter on the back, dark below, every facet a little different"""
    def fn(c, n):
        k = mix(mix(base, top, np.clip(n[:, 2], 0, 1) * .85), deep, np.clip(-n[:, 2], 0, 1) * .8)
        return k * (1 + speck * np.sin(c[:, 0] * 5.1 + c[:, 1] * 3.7 + c[:, 2] * 4.3))[:, None]
    return fn


def wear(b, name, skin, light):
    """puts a piece of _gear on a part, its light on the part's glow twin (made here if it is missing)"""
    solid, glow = G.split(skin, light)
    b.put(name, solid, studs=False)
    if glow.q:
        if name + "Glow" not in b.pet.parts:
            b.part(name + "Glow", name, "glow", glow=light)
        b.put(name + "Glow", glow)


def side(s):
    """shapes are made for the L side; side(-1) mirrors them"""
    return (lambda q: q) if s > 0 else flip


def trace(at, look, lines, wide=.07, pad=.10, **k):
    """conductor paths: lines = [[(right, up), ...], ...] seen along `look`, each ends in a pad -> windows for Skin.inlay"""
    out = []
    for p in lines:
        out += F.stroke(at, look, p, [wide] * len(p), **k)
        if pad:
            x, y = p[-1]
            out.append(F.window(at, look, [(x + pad * np.cos(t), y + pad * np.sin(t)) for t in np.radians(np.arange(8) * 45 + 22.5)], **k))
    return out


def lamp(at, look, r, high=.05, n=6):
    """a flat lamp or button: 20 triangles"""
    at, d = A(at, float), A(look, float) / np.linalg.norm(look)
    return loft([at - d * high, at + d * high], [r, r * .72], n, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))


def rod(a, b, r, n=6):
    a, b = A(a, float), A(b, float)
    d = b - a
    return loft([a, a + d * .06, a + d * .94, b], [r * .7, r, r, r * .7], n, (1, 0, 0) if abs(d[0]) < .8 * np.linalg.norm(d) else (0, 0, 1))


def beam(path, wide, thick, face, m=7):
    """a blade of light: flat, with a ridge, broad in its middle, drawn to a point. face = the way its flat side looks"""
    c = F.curve(path, m)
    t = np.linspace(0, 1, m + 1)
    w = np.interp(t, [0, .12, .55, .85, 1], [.55, 1, .92, .55, 0]) * wide
    return loft(c, [(a, thick * a / wide) if a > 1e-6 else 0 for a in w], 4, face, 0)


def fin(root, tip, back, wide, thick=.10, cut=.35):
    """a stealth fin: a flat blade with a bevel, straight in front and cut off behind. back = the way its broad side runs"""
    r, t, s = A(root, float), A(tip, float), A(back, float) / np.linalg.norm(back)
    n = np.cross(t - r, s)
    n *= thick / np.linalg.norm(n)
    p = [r - s * wide * .5, r + s * wide * .5, t + s * wide * cut * .9, t]
    m = (r + t) / 2 + s * wide * .12
    return hull([q + n * k for q in p[:2] for k in (-1, 1)] + [q + n * k * .18 for q in p[2:] for k in (-1, 1)] + [m + n * .8, m - n * .8])


def sword(root, tip, face, wide, thick=.09, edge=1, hot=.30):
    """a straight blade with shoulders and a slanted tip. face = the way its flat side looks, edge = 1 or -1: the side that burns
    -> (blade, burning edge for a glow part)"""
    r, t, f = A(root, float), A(tip, float), A(face, float)
    d = t - r
    f = f - d * (f @ d) / (d @ d)
    f /= np.linalg.norm(f)
    s = np.cross(d / np.linalg.norm(d), f) * edge * wide
    p = lambda x, y, z: r + d * x + s * y + f * thick * z                                                       # noqa: E731
    out = [(0, -.34), (0, .40), (.10, .78), (.16, 1.0 - hot), (1.0, .34), (.76, -.62), (.20, -1.0), (.12, -.62)]
    body = hull([p(x, y, z * .22) for x, y in out for z in (-1, 1)] + [p(.02, 0, 1), p(.02, 0, -1), p(.20, -.10, 1), p(.20, -.10, -1), p(.78, .02, .8), p(.78, .02, -.8)])
    burn = hull([p(x, y, z * .20) for x, y in ((.13, .62), (.17, 1.0), (.30, 1.06), (1.05, .40), (.97, .10)) for z in (-1, 1)] + [p(.24, .72, .62), p(.24, .72, -.62), p(.80, .40, .5), p(.80, .40, -.5)])
    return body, burn


def cuff(at, way, r, wide, n=8):
    """a shackle: a bevelled band with four bolts -> (shapes, [its strip of light])"""
    d = A(way, float) / np.linalg.norm(way)
    at = A(at, float)
    return [M.hoop(at + d * e * wide * .62, d, r + .05, .09, wide * .34, n, 22.5) for e in (-1, 1)], [M.hoop(at, d, r + .03, .06, wide * .30, n, 22.5, bevel=1)]
