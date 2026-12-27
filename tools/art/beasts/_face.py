"""What nearly every head needs: a place to stand, eyes under a brow, a roof to the mouth, rows of teeth. Use: from beasts import _face as H"""
import numpy as np

import beast_facets as F

A = np.array
SOCKET = [(-.34, -.10), (-.20, .16), (.30, .28), (.36, .02), (.05, -.22)]
GLEAM = [(-.22, -.07), (-.13, .07), (.21, .17), (.23, .03), (.02, -.10)]


def placed(P, K=1.0, rot=(0, 0, 0)):
    """-> h(*shapes): shapes made round the hinge (0, 0, 0) of a head, set in their place"""
    return lambda *shapes: [(F.move(s, rot=rot)[0] * K + A(P), s[1]) for s in shapes]


def eyes(b, head, eye, look, light, lid, dark=(16, 10, 30), size=1.0, deep=.9, socket=1.0, roll=0.0, glow="HeadGlow"):
    """a dark socket and a small burning eye on both sides of the skin `head`; puts the head on its part and adds the lids"""
    head.mark([F.window(eye, look, SOCKET, deep=deep, size=size * socket, roll=roll)], dark)
    b.part(glow, "Head", "glow", glow=light)
    burn = head.inlay([F.window(eye, look, GLEAM, deep=deep, size=size, roll=roll)], light, .035)
    b.put(glow, burn)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, burn, lid)


def roof(skin, colour, inside):
    """paints the facets of a mouth: inside = fn(place, direction) -> bool"""
    skin.c = [A(colour, float) if inside(q.mean(0), F.normal(q)) else c for q, c in zip(skin.q, skin.c)]
    return skin


def teeth(a, z, count, long, r, grow=1.0, up=(0, 1, 0)):
    """a row of teeth on both sides from a to z (places); long < 0 = they stand up; grow = the last tooth against the first"""
    out = []
    for i in range(count):
        t = i / max(count - 1, 1)
        p, q = A(a, float) * (1 - t) + A(z, float) * t, 1 + (grow - 1) * t
        out += F.both(F.horn([p, p - (0, 0, long * q)], r * q, 4, 1, up=up, full=0))
    return out


from beasts._head import Face, row  # noqa: E402,F401  CloverLadybug takes these two from here
