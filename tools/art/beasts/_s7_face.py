"""What the creatures of Mars share: the space of a head, eyes under a brow, a jaw that stands open, rows of teeth, and fire.
    H = Frame(place, size, rot); H(*shapes) sets shapes made round (0, 0, 0) in place; H.open(hinge, angle) does it for the open jaw.
A flame is one full body with a belly that swings into a hooked tip, with small licks at its side; no spikes, no hair. The kit's glow parts
have one colour, so a flame is a shell of colours (kind "face") round a heart of light (kind "glow")."""
import math

import numpy as np

import beast_facets as F

EYE = [(-.36, -.10), (-.22, .15), (.32, .26), (.38, .0), (.05, -.23)]           # the dark socket, right = to the outside
LIGHT = [(-.24, -.07), (-.15, .06), (.24, .17), (.25, .03), (.02, -.11)]        # the light in it
BURN = [(0, (255, 232, 110)), (.30, (255, 176, 40)), (.62, (250, 96, 24)), (1, (196, 34, 24))]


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


def eyes(b, head, frame, at, look, dark, glow, lid, size=1.0, socket=EYE, light=LIGHT, lift=.035, deep=.9):
    """cuts both eyes into the head's Skin and adds HeadGlow and the lids. Call it before b.put("Head", head)"""
    at, look, k = frame.at(at), frame.to(look), size * frame.k / 1.28
    head.mark([F.window(at, look, socket, deep=deep, size=k)], dark)
    b.part("HeadGlow", "Head", "glow", glow=glow)
    shine = head.inlay([F.window(at, look, light, deep=deep, size=k)], glow, lift)
    b.put("HeadGlow", shine)
    for s in "LR":
        b.lid(s, shine, lid)


def maw(skin, frame, way, colour, least=.6, front=-.42, below=0.0):
    """colours what looks into the mouth: way = where the surface faces in the head's space"""
    d = frame.to(way)
    for i, q in enumerate(skin.q):
        p = frame.m.T @ (q.mean(0) - frame.p) / frame.k
        if F.normal(q) @ d > least and p[1] < front and p[2] < below:
            skin.c[i] = np.array(colour, float)
    return skin


def tongue_way(angle):
    """the way the floor of a jaw looks that stands open by `angle`"""
    a = math.radians(angle)
    return 0, -math.sin(a), math.cos(a)


def row(a, b, n, long, r=.065, way=-1, lean=0.0):
    """n teeth on each side from a to b, every second one shorter. way = -1 down, 1 up; long = the length at a and at b"""
    a, b, out = np.array(a, float), np.array(b, float), []
    for i in range(n):
        t = i / max(1, n - 1)
        p, q = a + (b - a) * t, (long[0] + (long[1] - long[0]) * t) * (.72 if i % 2 else 1)
        out += F.both(F.horn([p, p + (0, lean * q, way * q)], r * (.85 if i % 2 else 1), 4, 1, up=(0, 1, 0), full=0))
    return out


def body(root, way, side, long, wide, swing=.22, flat=.62, n=6):
    """one flame: from the root along `way`, its belly out to `side`, its tip hooked back"""
    root, way, side = (np.array(q, float) for q in (root, way, side))
    way = way / np.linalg.norm(way)
    side = side - way * (side @ way)
    side /= np.linalg.norm(side)
    up = np.cross(way, side)
    line = F.curve([root, root + way * long * .30 + side * swing * long * .55, root + way * long * .66 - side * swing * long * .25, root + way * long + side * swing * long * .45], 6)
    r = [.62, 1.0, .98, .76, .48, .24, 0]
    return F.loft(line, [(wide * q, wide * q * flat) if q else 0 for q in r], n, up, 0)


def flame(root, way, side, long, wide, swing=.22, licks=2, flat=.62):
    """-> (shells, hearts): a flame with licks at both sides"""
    root, way, side = (np.array(q, float) for q in (root, way, side))
    way = way / np.linalg.norm(way)
    side = side - way * (side @ way)
    side /= np.linalg.norm(side)
    shells = [body(root, way, side, long, wide, swing, flat)]
    for i in range(licks):
        s = 1 if i % 2 == 0 else -1
        shells.append(body(root + side * s * wide * .45 + way * long * .02, way + side * s * (.42 - .1 * i), side * s, long * (.62 - .12 * i), wide * .58, swing * .9, flat, 5))
    return shells, [body(root - way * long * .02, way, side, long * .62, wide * .66, swing, flat * 1.75, 5)]


def tone(root, long, stops=BURN):
    root = np.array(root, float)
    return lambda c, n: F.ramp(stops, np.linalg.norm(c - root, axis=1) / long)


def scales(skin, lines, flow, size, count, both=True, high=.16):
    """rows of armour scales that lie on a skin, each a kite with a ridge, its tip over the next one -> shapes. lines = one line of places per row,
    size = the length of a scale in each row, so that rows go large, middle, small"""
    import _hair
    comb, out = _hair.Comb(skin), []
    for j, line in enumerate(lines):
        q = size[j % len(size)]
        for p in _hair.spaced(line, count - j % 2)[0]:
            p, n = comb.near(p)
            d = np.array(flow, float) - n * (np.array(flow, float) @ n)
            d /= max(np.linalg.norm(d), 1e-9)
            s = np.cross(d, n)
            at = [p + d * a * q + s * b * q + n * c * q for a, b, c in ((-.42, -.20, -.10), (-.42, .20, -.10), (0, -.44, -.08), (0, .44, -.08), (.62, 0, -.02), (-.30, 0, high), (.30, 0, high * 1.25), (0, -.30, high * .5), (0, .30, high * .5))]
            shape = F.hull(at)
            out += [shape, F.flip(shape)] if both and abs(p[0]) > .05 else [shape]
    return out
