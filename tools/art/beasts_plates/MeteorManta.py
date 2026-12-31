"""MeteorManta of plates (docs/VOXEL_LOOK.md, 8h): one flat wide diamond. Its back is a low hill of broad steps that falls from the head to the tail in one line, the wings run out of its whole length, broad at the root and
pointed at the tip, with one band of fire along their front edge and one plate line; two lobes lead into the wide mouth, the whip of the tail carries the meteor.    python tools/art/beasts_plates/MeteorManta.py"""
import numpy as np
from AmbrosiaBee import inset
from _plates import A, Line, Pet, frame, turn, unit

VIEW, HEAD = 40, ((0, -2.3, 1.2), 2.0)
POSES = {"swim": {"Body": (-4, 0, 0), "FinL": (0, -22, 0), "FinR": (0, 22, 0), "Tail": (0, 0, 14), "Tail2": (0, 0, 14), "Head": (0, 0, -8)},
         "attack": {"Body": (16, 0, 0), "Head": (-14, 0, 0), "Jaw": (24, 0, 0), "FinL": (0, 24, 0), "FinR": (0, -24, 0), "Tail": (-18, 0, 0), "Tail2": (24, 0, 0)}}
TONES = dict(skin=(20, 206, 196), sea=(22, 104, 214), rock=(92, 72, 158), night=(44, 34, 96), face=(24, 214, 200), brow=(66, 50, 124), deep=(18, 22, 70), pale=(236, 246, 244), mouth=(150, 22, 52), fang=(250, 250, 244), coal=(62, 46, 112))
LIGHT = (255, 112, 74)


def build():
    p = Pet("MeteorManta", TONES, .1)
    calm = dict(edge=None, dull=.84, shine=.10)
    p.fade["skin"] = "sea", (0, .3, 0), (0, 2.0, 0)
    # the back: a low hill of three broad steps, each a leaf that is widest at the shoulders and runs out towards the tail
    flat = A([(0, 0, 1), (1, 0, 0), (0, 1, 0)]).T            # the frame of a plate that lies: (up, to its left, behind)
    leaf = lambda *q: A([*q, *[(-x, y) for x, y in q[::-1]]])                                                    # noqa: E731    half an outline (x, y) from the front to the back
    b = p.block("Body", (0, 0, 0), flat, .17)
    b.outline((.52, 1.03), leaf((1.20, -1.5), (1.38, -1.0), (1.42, -.3), (1.30, .4), (.98, 1.05), (.55, 1.6), (.34, 2.0)), "skin")
    for top, q in ((1.20, ((1.0, -1.5), (1.10, -.9), (1.02, -.1), (.76, .7), (.40, 1.4), (.20, 1.8))), (1.37, ((.68, -1.5), (.74, -.9), (.62, -.1), (.36, .6), (.18, 1.0)))):
        b.outline((.6, top), leaf(*q), "skin")
    p.block("Body", (0, 0, 0), flat, .13).outline((.34, .60), leaf((.98, -1.4), (1.10, -.8), (1.02, .1), (.70, .9), (.28, 1.6)), "pale")
    p.speck("BodyGlow")
    for s, t in ((1, "L"), (-1, "R")):
        # a wing: a broad inner plate and an outer one that rises a little more and ends in a point; the band of fire runs on over both
        a, c = np.radians((5, 21))
        sheet = lambda e, up: (lambda x, y: np.stack([np.cross(x, y), x, y], 1))(A(s * np.cos(e), 0, np.sin(e)), unit(A(-s * np.sin(e) * up, 1, np.cos(e) * up)))      # noqa: E731, B023    its back edge lies higher
        o = A(s * 1.05, 0, .93)
        q = o + A(s * np.cos(a), 0, np.sin(a)) * 1.34
        inside = A([(-.6, -1.52), (-.2, -1.48), (.4, -1.34), (1.36, -.92), (1.36, 1.10), (.7, 1.16), (.2, 1.34), (-.6, 1.4)])
        outside = A([(-.06, -.92), (.45, -.66), (.95, -.30), (1.35, .10), (1.66, .56), (1.84, 1.10), (1.50, .98), (1.0, .96), (.5, 1.02), (-.06, 1.10)])
        p.fin("Fin" + t, o, sheet(a, .10), inside, inset(inside, .15), [((.12, -.98), (1.7, -.40), .17, .17, ("Fin%sGlow" % t, LIGHT))], rim="rock", tone="skin", h=.12)
        p.fin("Fin" + t, q, sheet(c, .20), outside, inset(outside, .15), [((-.4, -.60), (1.30, .56), .17, .10, ("Fin%sGlow" % t, LIGHT))], rim="rock", tone="skin", h=.12)
        # the lobes beside its mouth, white in front
        lobe = Line([(s * .98, -2.05, .68, .25, .22), (s * 1.50, -2.50, .54, .23, .24), (s * 1.76, -3.15, .50, .19, .24), (s * 1.52, -3.75, .50, .12, .16)])
        p.horn("Head", lobe, 6, lambda i: "face" if i < 3 else "pale", .36, edge=None)
        p.glow["HeadGlow"] = LIGHT
        p.ring("HeadGlow", *[(c_, T, w * 1.45, k * 1.38) for c_, T, w, k in map(lobe.at, (.45, .56))], "rock", gap=0, core=None, edge=None, h=.08)
    # the head: the hill runs on and falls to a broad lip, no higher than the back
    b = p.block("Head", (0, 0, -.035), flat, .1)
    b.outline((.80, 1.09), leaf((.66, -2.72), (.92, -2.55), (1.10, -2.2), (1.20, -1.7), (1.20, -1.1)), "face")
    for top, q in ((1.24, ((.60, -2.45), (.84, -2.25), (1.0, -1.85), (1.04, -1.1))), (1.40, ((.40, -2.05), (.76, -1.85), (.90, -1.5), (.76, -1.1)))):
        b.outline((.9, top), leaf(*q), "face")
    b.paint((.7, .91), (-9, 9), (-9, -1.7), "pale")
    p.block("Head", (0, 0, 0), flat, .1).outline((.70, .84), leaf((.5, -2.5), (.75, -2.2), (.8, -1.2)), "mouth")
    p.eye(b, (1.08, -2.02, 1.20), (1, -1.0, .22), .72, (239, 88, 47), slant=15, brow=4.4, beam=2)
    j = p.block("Jaw", (0, 0, 0), flat, .1)
    j.outline((.16, .50), leaf((.60, -2.60), (.84, -2.42), (.98, -2.0), (1.0, -1.4)), "face").outline((.34, .9), leaf((.42, -2.42), (.62, -2.25), (.72, -1.4)), "cut").paint((-9, .27), (-9, 9), (-9, 9), "pale")
    j.ops[1] = (*j.ops[1][:5], True)
    p.block("Jaw", (0, 0, 0), flat, .1).outline((.26, .38), leaf((.42, -2.42), (.62, -2.25), (.72, -1.4)), "mouth")
    p.cuboid("JawGlow", (0, -1.45, .58), np.eye(3), (-.5, -.05, -.2), (.5, .1, .2), "mouth", LIGHT)
    for s in (1, -1):
        p.fang("HeadFace", (s * .42, -2.60, .80), frame((0, 0, 1), (0, 1, 0)), .34, .20)
        p.fang("JawFace", (s * .78, -2.46, .40), frame((s * .25, -.1, 1), (0, 1, 0)), .66, .26, True)
    # the whip of its tail
    line = Line([(0, 1.80, .82, .30), (.04, 2.3, .70, .27), (.10, 2.80, .74, .25), (.16, 3.25, 1.02, .23), (.18, 3.44, 1.55, .22), (.18, 3.26, 2.6, .22)], up=lambda s: (0, -np.sin(s * 2.0), np.cos(s * 2.0) + .05))
    m = line.mark
    p.rings("Tail", line, np.linspace(0, m[2], 3), "sea", gap=lambda i: int(i > 0), **calm)
    p.rings("Tail2", line, np.linspace(m[2], 1, 5), "sea", **calm)
    p.joint("Tail2", line.at(m[2])[0], .19)
    # the meteor: a ball of a few large rocks, fire between them
    o, R = p.spot["Stone"] + (0, 0, .50), turn(z=18, x=14)
    p.light("Tail2Glow", LIGHT, o, R, .2).egg((0, 0, 0), .58, power=2.5)
    r = p.block("Tail2", o, R, .2).egg((0, 0, 0), .80, "coal", power=2.4)
    for T, at in ((turn(x=24, y=-18), .13), (turn(x=80, z=24), -.18), (turn(y=62, x=-28), .24)):                   # three cracks, each its own way
        r.hole(o, R @ T, (-9, 9), (-9, 9), (at - .13, at + .13))
    for a, z in ((40, .1), (165, .4), (285, -.3)):
        c = turn(z=a) @ A(1.12, 0, z)
        p.block("Rocks", o + c, turn(a, 20, a), .11).box((-.165, .165), (-.11, .11), (-.11, .11), 0, "rock")
    p.speck("Runes"), p.speck("RunesGlow")
    p.moved = dict(Stone=o, WingL=A(3.75, 1.0, 1.66), WingR=A(-3.75, 1.0, 1.66))
    return p


if __name__ == "__main__":
    q = build()
    q.save(q.moved)
