"""CometTadpole (Epic): a comet eater. A frozen skull with a jaw as wide as itself, starlight burning in its throat, a tail of ice blades.
MOVE: 1.8 s. It draws back and opens the jaw by 25 degrees more (.0 to .5), the tail blades spread, it dashes three studs forward and snaps shut
(.5 to .8), then swims back in a small loop with the tail whipping twice (.8 to 1.8).
EFFECT: gold (255, 226, 90) light pours out of Mouth while it opens; at the snap a burst of flat ice splinters, white and light blue; during the dash
a comet's trail from TailTip and the two Fin spots: gold at the core, ice blue outside, in blocks that shrink."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, hull, loft, mix, window
from beasts import _fins, _ice as I
from beasts._bolt import fork_mark
from beasts._eye import eyes
from beasts._face import Face

LIGHT = (255, 226, 90)
DARK = (10, 30, 92)


def build():
    b = F.Beast("CometTadpole", "Epic", 7.8, 5.6)
    ice = lambda c, n: I.step(.62 + .34 * n[:, 2] + .30 * (I.chance(n) - .5))                   # noqa: E731
    b.part("Body", None, "part", "swim", (0, 1.0, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    trunk = curve([(0, -.3, 3.0), (0, .8, 3.0), (0, 1.9, 2.95), (0, 2.6, 2.95)], 5)
    b.put("Body", F.skin([loft(trunk, [(q, q * .96) for q in (1.42, 1.32, 1.12, .92, .78, .62)], 9)], 240, .06).paint(lambda c, n: I.step(.40 + .30 * n[:, 2] + .26 * (I.chance(n) - .5))))
    # ---- the skull
    f = Face(b, (0, -.35, 3.05), 1.0, LIGHT, 4, hinge=(0, -.42, -.55), gape=27)
    crown = [blob((0, -.92, .52), (1.62, 1.50, 1.28)), hull([(1.50, -.60, .10), (1.34, -1.90, .22), (.86, -2.66, .20), (.80, -2.62, -.30), (1.36, -1.86, -.40), (1.54, -.5, -.52), (1.2, -.2, -.6), (.9, -2.2, .62)], True)]
    brow = hull([(.10, -2.40, .82), (.14, -2.62, .66), (1.26, -2.06, 1.22), (1.80, -1.10, 1.46), (1.62, -1.72, .84), (.30, -2.46, .44), (.70, -1.3, 1.62), (1.5, -.7, 1.0)])
    cheek = hull([(1.30, -1.86, .16), (1.78, -1.0, .24), (1.74, -.42, -.20), (1.40, -1.62, -.46), (1.30, -.5, -.6)])
    head = f.skull([*crown, *both(brow, cheek)], 640, ice, DARK, .06)
    look = np.array((-.55, .82, -.12))
    eyes(f, head, (1.02, -2.02, .56), look, [(-.54, -.28), (-.46, .16), (.46, .48), (.62, .06), (.20, -.40)], [(-.30, -.13), (-.24, .06), (.26, .25), (.32, .04), (.06, -.17)], DARK, (24, 78, 184), 1.1)
    head.mark([window(f.at((.22, -2.6, .30)), (0, 1, 0), [(-.13, -.12), (.10, -.16), (.03, .20)], deep=.6)], DARK)                  # the holes of its nose
    # cracks in the ice of its brow: thin branches of different length, on one side only, for two mirrored ones would join to a figure
    head.mark(fork_mark(f.at((.15, -1.35, 1.7)), (-.1, .45, -1), 1.9, .13, 200, 4, 46, 2, deep=1.0), I.WHITE, False)
    # a comet drawn over the cheek: a round head and a tail in one curve
    crack = [F.stroke(f.at((1.6, -.72, .34)), (-1, .25, 0), [(-.62, -.16), (-.46, -.08), (-.18, .02), (.14, .06), (.52, .04)], (.08, .14, .09, .05, .015), deep=.9)]
    b.put("HeadGlow", *[head.inlay(c, LIGHT, .03, slope=0) for c in crack])
    b.put("Head", head)
    # ---- the jaw: wider than the skull, its teeth stand out over the lip
    f.jaw([hull([(1.52, -.45, -.52), (1.44, -.30, -1.10), (1.36, -1.95, -.52), (.88, -2.90, -.44), (.80, -2.92, -.96), (1.20, -1.9, -1.22), (.80, -.5, -1.42), (.40, -2.3, -1.36)], True),
           *both(hull([(1.40, -.9, -.6), (1.74, -.62, -.56), (1.72, -.30, -.98), (1.36, -1.3, -1.08), (1.2, -.4, -1.2)]))], 300, ice, DARK, .055)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", f.j(loft([(0, -.35, -.52), (0, -1.10, -.48), (0, -1.95, -.52), (0, -2.40, -.56)], [(.80, .10), (.84, .14), (.60, .10), (.20, .04)], 8)), LIGHT)
    b.solid("HeadGlow", f.h(blob((0, -.62, -.52), (.98, .46, .44))), LIGHT)

    def arc(front, side, back, z, n):
        """n places along half a jaw, from the front to the corner"""
        c = curve([(0, -front, z), (side * .62, -front * .93, z), (side, -front * .66, z), (side * 1.08, -back, z)], 24)
        return c[np.linspace(2, 24, n).astype(int)]

    up_, lo = arc(2.62, 1.36, 1.05, -.30, 7), arc(2.86, 1.40, 1.10, -.56, 7)
    out = lambda p: [q * (1, 1, 0) + (0, .9, 0) for q in p]                                     # noqa: E731
    size, tall, low = (.15, .20, .17, .20, .16, .15, .12), (.42, .84, .52, .74, .46, .42, .28), (.62, .46, .98, .50, .66, .40, .30)
    # The upper teeth keep to the gaps between the lower ones.
    mid = lambda p: [(p[i] + p[i + 1]) / 2 for i in range(6)] + [p[6]]                          # noqa: E731
    white = lambda c, n: mix((206, 236, 255), (255, 255, 255), .5 + .5 * n[:, 2])               # noqa: E731
    b.solid("HeadFace", f.h(*both(*_fins.teeth(up_, out(up_), size, tall, .10, .6))), white)
    lo = mid(lo)
    b.solid("JawFace", f.j(*both(*_fins.teeth(lo, out(lo), size, low, .16, .6, (0, 0, 1)))), white)
    # ---- the coma: great shards that the flight has swept back from the rim of the skull
    for i, t in enumerate((0, 38, 74, 112, 148)):
        a = math.radians(t)
        d = np.array((math.sin(a), 0, math.cos(a)))
        q = (1.12, .86, 1.06, .80, .72)[i]
        for k, (r0, y, long, w) in enumerate(((1.10, -.30, 1.95, .44), (.92, .35, 1.40, .34))):
            root = f.at(d * r0 + (0, y - .1, .42))
            tip = root + (d * (1.30 - .30 * k) + (0, 1.55 + .3 * k, 0)) * long * .62 * q
            I.grow(b, "Head", root, tip, w * (.8 + .2 * q), t > 0, .10, 1.0, .42, n=5, flat=.72, up=d)
    # somebody hunted it once: a harpoon still sticks in its skull
    b.put("Head", G.spear(f.at((-.98, -.62, 1.34)), (.42, -.28, -1), 2.5, G.WOOD, (240, 190, 60), G.IRON, .38), studs=False)
    # ---- fins: three blades each
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Fin" + tag, "Body", "part", "hover_fin", (1.0 * s, .9, 2.6))
        for d, long, w in (((1.0, .55, -.05), 2.25, .40), ((.86, .92, -.38), 1.80, .34), ((.60, 1.1, -.72), 1.35, .28)):
            o, d = np.array((.82, .85, 2.62)), np.array(d) / np.linalg.norm(d)
            e = o + d * long
            b.solid("Fin" + tag, [m(I.blade([o, o + d * long * .5 + (0, -.12, .10), e], w, (0, -.35, 1), .30))], I.tone(o * (s, 1, 1), e * (s, 1, 1), .34, .12, 1.0))
        b.spot("Fin" + tag, (2.6 * s, 2.1, 2.5), "Fin" + tag)
    # ---- the tail: a burning core, sheathed in blades that grow longer to the end
    line = curve([(0, 2.3, 2.95), (0, 3.4, 2.90), (.10, 4.6, 3.10), (.22, 5.8, 3.62), (.26, 6.7, 4.30)], 10)
    r = np.linspace(.66, .20, 11)
    b.part("Tail", "Body", "part", "swish", (0, 2.4, 2.95))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[5]))
    for part, i0, i1 in (("Tail", 0, 5), ("Tail2", 5, 10)):
        b.part(part + "Glow", part, "glow", glow=LIGHT)
        b.solid(part + "Glow", [loft(line[i0:i1 + 1], [(q * .96, q * .96) for q in r[i0:i1 + 1]], 7)], LIGHT)
    for i in range(0, 10, 2):
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        for k in range(5):
            a = math.radians(72 * k + (36 if i % 4 else 0))
            d = side * math.cos(a) + up * math.sin(a)
            long, w = 1.55 + .10 * i + .30 * (k % 2), .40 - .016 * i
            o = p + d * r[i] * .62 - t * .15
            mid_ = o + t * long * .5 + d * (.36 + .02 * i)
            e = o + t * long + d * (.42 + .05 * i)
            b.solid("Tail" if i < 5 else "Tail2", [I.blade([o, mid_, e], w, d, .30, 3)], I.tone(o, e, .34, .06, .98))
    p, t, side = F.along(line, 10)
    up = np.cross(side, t)
    for q, h_, long, w in ((0, 0, 2.3, .34), (.42, .10, 1.8, .28), (-.42, .10, 1.8, .28), (0, .62, 1.7, .28), (0, -.55, 1.6, .26)):          # the end flares out
        d = t + side * q + up * h_
        d /= np.linalg.norm(d)
        n = up if abs(q) or not h_ else side
        b.solid("Tail2", [I.blade([p - t * .5, p + d * long * .45, p + d * long], w, n, .34, 4)], I.tone(p - t * .5, p + d * long, .3, .1, 1))
    # what it has caught: lumps of a broken moon that circle over its back, gold in their cracks
    o = np.array((0, 3.75, 5.15))
    b.part("Moons", "Body", "part", "orbit", tuple(o))
    b.part("MoonsGlow", "Moons", "glow", glow=LIGHT)
    g = np.random.default_rng(5)
    for i, q in enumerate((.46, .24, .36, .20, .30)):
        a = math.radians(72 * i + 10 * (i % 2))
        c = o + np.array((math.cos(a), math.sin(a), 0)) * (1.02 + .10 * (i % 2)) + (0, 0, .16 * math.sin(i * 2.2))
        lump = g.normal(size=(18, 3))
        lump = lump / np.linalg.norm(lump, axis=1)[:, None] * q * g.uniform(.86, 1.08, (18, 1))
        b.solid("Moons", [hull(c + lump * (1.12, 1, .9))], lambda c_, n: mix((112, 124, 168), (40, 46, 88), np.clip(.45 - .6 * n[:, 2], 0, 1)))
        for d in ((math.cos(a), math.sin(a), .2), (-math.sin(a), math.cos(a), .5)):
            d = np.array(d) / np.linalg.norm(d)
            b.solid("MoonsGlow", [F.gem(c + d * q * .88, d, 3, q * .52, q * .16, q * .16, 40 * i)], LIGHT)
    b.spot("Mouth", f.j((np.array([(0, -2.4, -.4)]), []))[0][0][0], "Jaw")
    b.spot("TailTip", p + t * 1.6, "Tail2")
    return _fins.by_length(b, 11.0)
