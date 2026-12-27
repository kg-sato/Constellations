"""A crisp eye: one bevelled plate of light in a dark socket, set as deep as the face is there, with its lids. For a head made with _face.Face."""
import numpy as np

import beast_facets as F
from beasts import _mech as M


def depth(skin, at, look, pts):
    """how far along `look` the surface lies under each point (right, up) of an outline: [distance, ...]"""
    r = np.cross(look, (0, 0, 1))
    r /= np.linalg.norm(r)
    u, got = np.cross(r, look), []
    for x, y in pts:
        p, hit = at + r * x + u * y, []
        for q in skin.q:
            for i in range(1, len(q) - 1):
                a, e, g = q[0], q[i] - q[0], q[i + 1] - q[0]
                n = np.cross(e, g)
                k = n @ look
                if k > -1e-9:
                    continue                                # it looks away from us
                s = ((a - p) @ n) / k
                w = p + look * s - a
                v = np.cross(e, w) @ n, np.cross(w, g) @ n
                if min(v) >= 0 and sum(v) <= n @ n:
                    hit.append(s)
        if hit:
            got.append(min(hit))
    return got


def eyes(f, skin, place, look, socket, slit, dark, lid, deep=.9, thick=.07, inset=.86):
    """socket, slit = outlines (outward, up) of the L eye seen along `look` (into the face)"""
    at, look = f.at(place), F.turn((f.tilt, 0, 0)) @ np.array(look, float)
    look /= np.linalg.norm(look)
    skin.mark([F.window(at, look, socket, deep=deep)], dark)
    d = depth(skin, at, look, [*slit, np.mean(slit, 0)]) or [0]
    eye = F.bare(F.both(M.plate(at + look * min(d), -look, (0, 0, 1), slit, thick, inset, max(d) - min(d) + .05)))
    f.b.put("HeadGlow", eye)
    for s in "LR":
        f.b.lid(s, eye, lid)
    return eye


def stars(skin, places, look, both=True, thick=.035, n=4, thin=.27):
    """flat stars that lie on a surface: places = [(x, y, z, size), ...], each moved along `look` until it touches -> closed shapes for Beast.solid"""
    look, got = np.array(look, float) / np.linalg.norm(look), []
    tip = A_ if abs(look[2]) < .95 else np.array((0, 1.0, 0))
    for *p, q in places:
        p = np.array(p, float) - look * 5
        hit = []
        for f in skin.q:
            k = F.normal(f)
            if k @ look < -.05 and F.clip(f, _pin(p, look, tip))[0] is not None:
                hit.append((((f[0] - p) @ k) / (look @ k), k))
        if hit:
            s, k = min(hit, key=lambda h: h[0])
            got.append(F.gem(p + look * s, k, n, q, q * thin, thick))
    return F.both(*got) if both else got


A_ = np.array((0, 0, 1.0))


def _pin(p, look, up):
    return F.window(p, look, [(-.004, -.004), (.004, -.004), (.004, .004), (-.004, .004)], up=up)
