"""TwinkleSeahorse of plates (docs/VOXEL_LOOK.md, 8h): a seahorse that stands in one clear S: a pink breast of broad rings with a pale front that bears one large star, a tail banded in violet and curled up before it, two
wings of the night with a star each, and one white horn that stands up from its crown and leans back.    python tools/art/beasts_plates/TwinkleSeahorse.py"""
import numpy as np
from _plates import A, Line, Pet, fan, frame, inner, turn, unit

VIEW, HEAD = 42, ((0, -.75, 5.7), 1.7)
POSES = {"swim": {"Body": (6, 0, 0), "Neck": (6, 0, 7), "Head": (6, 0, 8), "Tail": (-12, 0, 0), "FinL": (0, -18, 14), "FinR": (0, 18, -14)},
         "attack": {"Body": (14, 0, 0), "Neck": (14, 0, 0), "Head": (18, 0, 0), "Jaw": (10, 0, 0), "Tail": (16, 0, 0), "FinL": (0, 16, -20), "FinR": (0, -16, 20)}}
TONES = dict(pink=(242, 52, 150), violet=(104, 48, 214), belly=(246, 236, 250), gold=(255, 166, 26), deep=(70, 14, 84), face=(246, 62, 158), brow=(150, 22, 108), horn=(250, 250, 255), mouth=(196, 18, 92), night=(74, 40, 190), fang=(250, 250, 244))
LIGHT = (255, 230, 120)
# its middle line from the tip of the tail to the back of the head: (x, y, z, half its width, half its depth)
LINE = [(0, .46, 1.14, .15, .15), (0, .16, 1.40, .20, .20), (0, -.22, 1.02, .26, .26), (0, .08, .46, .32, .32), (0, .72, .42, .37, .38), (0, 1.12, 1.05, .42, .44), (0, 1.02, 1.75, .52, .56), (0, .64, 2.40, .70, .78), (0, .28, 3.20, .86, 1.0), (0, .48, 4.0, .72, .80),
        (0, .80, 4.62, .52, .54), (0, .62, 5.20, .44, .46), (0, .06, 5.60, .42, .46)]


def star(k, wide=.72):
    """a star with four long points: k = how high"""
    q = [(0, 1), (.11, .52), (.24, .24), (.52, .11)]
    q = q + [(a, -b) for a, b in [(1, 0), *q[:0:-1]]]
    return A([(x * wide, y) for x, y in q + [(-x, -y) for x, y in q]]) * k


def build():
    p = Pet("TwinkleSeahorse", TONES, .1)
    calm = dict(edge=None, dull=.84, shine=.10)

    def back(s):                                            # in the curl its back looks outwards, above it to the rear
        u, o = np.clip((s - m[5]) / (m[7] - m[5]), 0, 1), [np.interp(s, np.linspace(0, 1, 400), c) for c in line.p.T]
        return unit(A(0, o[1] - .42, o[2] - .98)) * (1 - u) + A(0, 1, 0) * u
    m = Line(LINE).mark
    line = Line(LINE, back)

    def plates(part, s, tone, front=True, gap=lambda i: 1, **how):
        """rows whose plates keep half of their taper: a clear step from plate to plate, few on a plate; front = the pale side"""
        q = [line.at(u) for u in s]
        for i, (a, z) in enumerate(zip(q, q[1:])):
            size = lambda e: [(a[j] + z[j]) / 2 + (e[j] - (a[j] + z[j]) / 2) * .45 for j in (2, 3)]              # noqa: E731, B023
            p.h = np.linalg.norm(z[0] - a[0]) / max(2, round(np.linalg.norm(z[0] - a[0]) / .2)) / 2          # an even number of squares along a plate: with an odd one ring() lays the groove shut
            b = p.ring(part, (*a[:2], *size(a)), (*z[:2], *size(z)), tone(i), gap=gap(i), **{**calm, **how})
            if gap(i):                                      # its dark core ends where the plate ends: it would show on a neighbour that is just one step smaller
                core = p.cells[part][-2].ops[0][1]
                core[:, 0] = np.maximum(core[:, 0], -b.ops[0][1][:, 0].max())
            if front:
                wide = (size(a)[0] + size(z)[0]) / 2
                b.paint((-.62 * wide, .62 * wide), (-9, 9), (-9, 0), "belly")
        p.h = .1
    plates("Tail", np.linspace(0, m[6], 10), lambda i: ("violet", "pink")[i % 2], False, lambda i: int(i > 0))
    plates("Body", np.linspace(m[6], m[9] + .02, 5), lambda i: "pink", gap=lambda i: int(i > 0), h=.13)
    plates("Neck", np.linspace(m[9] + .02, 1, 4), lambda i: "pink", h=.11)
    p.joint("Tail", line.at(m[6])[0], .44, line.at(m[6])[1], long=.6)
    p.joint("Neck", line.at(m[9] + .02)[0], .60, line.at(m[9] + .02)[1], long=.6)
    p.joint("Head", line.at(.985)[0], .40, line.at(.985)[1], long=.8)
    # the star on its breast
    o, R, w, t = line.at((m[7] + m[8]) / 2 + .055)
    p.light("BodyGlow", LIGHT, o - R[:, 2] * (t - .04), R[:, [2, 0, 1]], .06).outline((-.06, .24), star(.78))
    # a small fin on its back
    leaf = A([(-.3, .75), (.45, .62), (.85, .10), (.70, -.45), (-.3, -.62)])
    p.fin("Body", line.at(m[8] - .02)[0] + (0, .92, 0), frame((0, -.25, 1), (0, 1, .25)), leaf, inner(leaf, .80, (-.1, 0)), rim="gold", tone="night", h=.115)
    # its wings: the night with one star in each
    for s, t in ((1, "L"), (-1, "R")):
        wing = fan((0, 0), [(1.0, 2.25), (2.30, 1.35), (2.35, -.20), (1.1, -1.20)], .84, (-.2, .55), (-.2, -.50))
        T, q = frame((0, .10, 1), (s, .36, 0)), p.hinge["Fin" + t] + (s * .22, .22, .0)
        p.fin("Fin" + t, q, T, wing, inner(wing, .88), [(A(e) * .28, A(e) * .78, .13, .25, ("Fin%sGlow" % t, LIGHT)) for e in ((1.50, 1.62), (2.05, .42))], rim="gold", tone="night", h=.12)
        ear = fan((0, 0), [(.75, .85), (1.10, .10), (.72, -.62)], .80, (-.1, .32), (-.1, -.32))
        p.fin("Head", (s * .42, .22, 5.72), frame((0, .25, 1), (s, .55, 0)), ear, inner(ear, .80), rim="gold", tone="night", h=.1)
    # the head: long and lean, each step narrower and lower; a golden bridge
    R, o = turn(x=12), p.hinge["Head"] + (0, 0, .02)
    b = p.block("Head", o, R, .1)
    b.box((-.52, .52), (-.6, .5), (-.2, .6), 0, "face").box((-.40, .40), (-1.0, 0), (-.2, .4), 0, "face").box((-.27, .27), (-1.9, -.9), (-.2, .2), 0, "face").box((-.42, .42), (-.3, .4), (.5, .75), 0, "face")
    for y0, y1, z in ((-1.6, -.8, .3), (-.9, -.4, .6), (-.5, .1, .9)):
        b.box((-.2, .2), (y0, y1), (z - .3, z), 0, "gold")
    b.box((-.37, .37), (-2.0, -1.7), (-.2, .3), 0, "face").box((.1, .3), (-2.1, -1.8), (.0, .2), 0, cut=True, both=True).paint((-.35, .35), (-1.81, -1.6), (-.05, .25), "deep")
    b.box((-.17, .17), (-1.8, .2), (-.4, -.1), 0, cut=True).paint((-9, 9), (-9, -.2), (-.21, -.1), "brow")
    p.eye(b, b.at((.47, -.72, .27)), R @ A(1, -1.05, .06), .68, (239, 204, 47), up=R @ A(0, 0, 1), slant=17, brow=3.4, beam=2)
    J = R @ turn(x=24)
    j = p.block("Jaw", p.hinge["Jaw"], J, .1)
    j.box((-.36, .36), (-.5, .3), (-.42, -.08), 0, "face").box((-.27, .27), (-1.4, -.4), (-.32, -.08), 0, "face").box((-.17, .17), (-1.2, .2), (-.2, .2), 0, cut=True).paint((-.2, .2), (-1.25, .2), (-.35, -.19), "mouth").paint((-9, 9), (-9, -.1), (-.2, .1), "brow")
    for s in (1, -1):
        p.fang("HeadFace", b.at((s * .30, -1.84, -.16)), R, .46, .18)
        p.fang("JawFace", j.at((s * .2, -1.24, -.12)), J, .30, .16, True)
    # the horn: it stands up from its crown and leans back
    horn = Line([(0, -.42, 5.95, .27, .27), (0, -.28, 6.50, .21, .21), (0, -.08, 7.02, .14, .14), (0, .16, 7.50, .08, .08)], up=lambda s: (0, 1, 0))
    p.horn("Head", horn, 6, lambda i: "gold" if i < 1 else "horn", .20, 4, edge=None, h=.055)
    p.speck("HeadGlow", o + (0, .1, .2)), p.speck("Ribbon", o + (0, .1, .3)), p.speck("Stars")
    p.moved = dict(Lance=horn.at(1)[0] + (0, .1, .2), Heart=line.at(m[8])[0] - line.at(m[8])[1][:, 2] * 1.0)
    return p


if __name__ == "__main__":
    q = build()
    q.save(q.moved)
