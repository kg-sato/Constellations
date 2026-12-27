"""Pieces shared by the creatures of section 2 (Rainbow Cloudlands): a head's own space, eyes under a brow, the inside of a mouth, teeth.
    H = Frame(place, size, rot); H(*shapes) sets shapes made round (0, 0, 0) in place; H.open(hinge, angle) does it for a jaw that stands open."""
import math

import numpy as np
from mathutils import Vector

import beast_facets as F
from beasts._hair import Comb

EYE = [(-.36, -.10), (-.22, .15), (.32, .26), (.38, .0), (.05, -.23)]           # the dark socket, right = to the outside
LIGHT = [(-.24, -.07), (-.15, .06), (.24, .17), (.25, .03), (.02, -.11)]        # the light in it


class Frame:
    def __init__(self, place, size=1.0, rot=(0, 0, 0)):
        self.p, self.k, self.m = np.array(place, float), size, F.turn(rot)

    def at(self, p):
        return self.m @ np.array(p, float) * self.k + self.p

    def to(self, d):
        return self.m @ np.array(d, float)

    def __call__(self, *shapes):
        return [(s[0] @ self.m.T * self.k + self.p, s[1]) for s in shapes]

    def open(self, hinge, angle):
        return lambda *shapes: self(*[F.move(s, rot=(angle, 0, 0), about=hinge) for s in shapes])


def eyes(b, head, H, at, look, dark, glow, lid, size=1.0, socket=EYE, light=LIGHT, lift=.035, deep=.9):
    """cuts both sockets into the head's Skin, sets a bevelled plate of light in each (HeadGlow) and adds the lids. Before b.put("Head", head)"""
    at, look, k = H.at(at), H.to(look) / np.linalg.norm(look), size * H.k
    head.mark([F.window(at, look, socket, deep=deep, size=k)], dark)
    r = np.cross(look, (0, 0, 1))
    r /= np.linalg.norm(r)
    u, tree, mid = np.cross(r, look), Comb(head).tree, np.mean(light, 0)
    hits = [(x * k, y * k, tree.ray_cast(Vector(at + r * x * k + u * y * k - look * deep), Vector(look), 2 * deep)[3]) for x, y in [*light, mid]]
    hits = np.array([(x, y, q - deep) for x, y, q in hits if q is not None])
    lie = np.linalg.lstsq(np.c_[hits[:, :2], np.ones(len(hits))], hits[:, 2], rcond=None)[0] if len(hits) > 3 else np.array((0, 0, hits[:, 2].mean()))      # the plane in which the face lies there
    near, far = -min(.05 * k, max(0, (hits[:, :2] @ lie[:2] + lie[2] - hits[:, 2]).max())), .10 * k
    flat = lambda x, y: at + r * x * k + u * y * k + look * (lie[0] * x * k + lie[1] * y * k + lie[2])                                      # noqa: E731
    ring = lambda s, d: [flat(mid[0] + (x - mid[0]) * s, mid[1] + (y - mid[1]) * s) + look * d for x, y in light]                          # noqa: E731
    b.part("HeadGlow", "Head", "glow", glow=glow)
    shine = F.bare(F.both(F.hull(ring(.86, near - lift) + ring(1, near) + ring(1, far)))).paint(lambda c, n: np.tile(np.array(glow, float), (len(c), 1)))
    b.put("HeadGlow", shine)
    for s in "LR":
        b.lid(s, shine, lid)


def maw(skin, H, way, colour, least=.6, front=-.42, below=0.0):
    """colours what looks into the mouth: way = where that surface faces in the head's space"""
    d = H.to(way)
    for i, q in enumerate(skin.q):
        p = H.m.T @ (q.mean(0) - H.p) / H.k
        if F.normal(q) @ d > least and p[1] < front and p[2] < below:
            skin.c[i] = np.array(colour, float)
    return skin


def floor(angle):
    """the way the floor of a jaw looks that stands open by `angle`"""
    a = math.radians(angle)
    return 0, -math.sin(a), math.cos(a)


def row(a, b, n, long, r=.065, way=-1):
    """n teeth on each side from a to b, every second one shorter. way = -1 down, 1 up; long = the length at a and at b"""
    a, b, out = np.array(a, float), np.array(b, float), []
    for i in range(n):
        t = i / max(1, n - 1)
        p, q = a + (b - a) * t, (long[0] + (long[1] - long[0]) * t) * (.72 if i % 2 else 1)
        out += F.both(F.horn([p, p + (0, 0, way * q)], r * (.85 if i % 2 else 1), 4, 1, up=(0, 1, 0), full=0))
    return out


def bumps(comb, places, n=6, high=.45, long=1.0, flow=(0, 1, 0)):
    """warts and scales that sit on a surface (comb = _hair.Comb of its Skin): places = (x, y, z, radius); long > 1 stretches them along `flow`"""
    out = []
    for *p, r in places:
        q, up = comb.near(p)
        t = np.array(flow, float) - up * (np.array(flow, float) @ up)
        t /= np.linalg.norm(t)
        s = np.cross(up, t)
        ring = lambda k, h: [q + (t * np.cos(a) * long + s * np.sin(a)) * r * k + up * h for a in 2 * np.pi * np.arange(n) / n]                 # noqa: E731
        out.append(F.hull(ring(1, -r * .3) + ring(.92, r * high * .5) + ring(.50, r * high)))
    return out
