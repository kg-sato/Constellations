"""_head: a head with eyes, lids, an open jaw and teeth, built in its own small space (front -Y, up +Z, the neck at (0, 0, 0)).
    f = Face(b, P, K, light, ...)      P = its place, K = its size, tilt = how far the nose points down, gape = how far the jaw is open (degrees)
    f.h(shape, ...) sets shapes in place, f.j(shape, ...) the same on the open jaw, f.at(point) one point."""
import numpy as np

import beast_facets as F


def row(a, b, n, r, long, both=True):
    """n teeth from a to b, long < 0 = they stand up"""
    a, b = np.array(a, float), np.array(b, float)
    t = [F.horn([p, p + (0, 0, -long)], r, 4, 1, up=(0, 1, 0), full=0) for p in (a + (b - a) * u for u in np.linspace(0, 1, n))]
    return F.both(*t) if both else t


class Face:
    def __init__(self, b, P, K, light, tilt=0, parent="Body", hinge=(0, -.32, -.2), gape=25):
        self.b, self.P, self.K, self.light, self.tilt, self.hinge, self.gape = b, np.array(P, float), K, light, tilt, np.array(hinge, float), gape
        b.part("Head", parent, "part", "nod", tuple(self.at((0, .2, 0))))
        b.part("HeadFace", "Head", "face")
        b.part("HeadGlow", "Head", "glow", glow=light)

    def h(self, *shapes):
        return [(F.move(s, rot=(self.tilt, 0, 0))[0] * self.K + self.P, s[1]) for s in shapes]

    def j(self, *shapes):
        return self.h(*[F.move(s, rot=(self.gape, 0, 0), about=self.hinge) for s in shapes])

    def at(self, p):
        return self.h((np.array([p], float), []))[0][0][0]

    def skull(self, shapes, tris, paint, mouth, voxel=.042):
        """the skin of the head with the roof of the mouth in its colour; put it on "Head" after the markings"""
        s, back, top = F.skin(self.h(*shapes), tris, voxel, 1, True).paint(paint), self.at((0, -.42, 0))[1], self.at((0, -.42, 0))[2]
        s.c = [np.array(mouth, float) if F.normal(q)[2] < -.55 and q.mean(0)[1] < back and q.mean(0)[2] < top else c for q, c in zip(s.q, s.c)]
        return s

    def eyes(self, skin, place, look, socket, slit, dark, lid, deep=.9, lift=.035):
        """a dark socket and a slit of light on both sides, and the lids. socket, slit = outlines (outward, up) seen along `look`"""
        at, look = self.at(place), F.turn((self.tilt, 0, 0)) @ np.array(look, float)
        if socket:
            skin.mark([F.window(at, look, socket, deep=deep)], dark)
        light = skin.inlay([F.window(at, look, slit, deep=deep)], self.light, lift)
        self.b.put("HeadGlow", light)
        for s in "LR":
            self.b.lid(s, light, lid)
        return light

    def jaw(self, shapes, tris, paint, mouth, voxel=.038):
        self.b.part("Jaw", "Head", "part", "snap", tuple(self.at(self.hinge)))
        self.b.part("JawFace", "Jaw", "face")
        s = F.skin(self.j(*shapes), tris, voxel, 1, True).paint(paint)
        up = F.turn((self.tilt + self.gape, 0, 0)) @ np.array((0, 0, 1.0))
        s.c = [np.array(mouth, float) if F.normal(q) @ up > .8 else c for q, c in zip(s.q, s.c)]
        self.b.put("Jaw", s)
