"""LunaMoth of plates (docs/VOXEL_LOOK.md, 8h): a white moth between four pale green wings with a violet rim; on each wing one great eye of light, the hind wings run out into two long tails; feelers like combs,
a slim hind body in broad bands.    python tools/art/beasts_plates/LunaMoth.py"""
import numpy as np
from AmbrosiaBee import CALM, claws, inset, leg, oval, plane
from _plates import A, Line, Pet, frame

VIEW, HEAD = 34, ((0, -.45, 5.55), 1.3)
POSES = {"fly": {"WingL": (0, 0, -24), "WingR": (0, 0, 24), "FinL": (0, 0, -18), "FinR": (0, 0, 18), "Tail": (8, 0, 0), "Head": (4, 0, 8), "Leg1L": (8, 0, 0)},
         "attack": {"Body": (8, 0, 0), "WingL": (0, 6, 24), "WingR": (0, -6, -24), "FinL": (0, 4, 18), "FinR": (0, -4, -18), "Tail": (-20, 0, 0), "Leg1L": (-18, 0, -8), "Leg1R": (-18, 0, 8), "Head": (-10, 0, 0)}}
TONES = dict(white=(238, 242, 250), face=(226, 230, 244), brow=(116, 48, 164), violet=(116, 48, 164), night=(60, 24, 96), deep=(66, 30, 104), green=(126, 228, 156), pale=(196, 246, 206), lilac=(224, 196, 240), cream=(252, 246, 222))
LIGHT = (255, 132, 208)


def disc(a, b, r):
    return A([(a + r * np.cos(np.radians(w)), b + r * np.sin(np.radians(w))) for w in range(15, 375, 30)])


def build():
    p = Pet("LunaMoth", TONES, .1)
    # the slim hind body, bent forward, in broad bands; the chest and the collar white
    line = Line([(0, -.42, 1.50, .16), (0, .10, 1.62, .34), (0, .56, 2.02, .48), (0, .78, 2.66, .56), (0, .66, 3.36, .56), (0, .40, 4.02, .44)], up=lambda s: (0, .5 + .5 * s, s - .7))
    p.rings("Tail", line, (0, .22, .45, .72, 1), lambda i: ("violet", "green")[i % 2], gap=lambda i: int(i > 0), h=.12, **CALM)
    p.speck("TailGlow")
    c = lambda y, z, w, t, lean: (A(0, y, z), oval((0, -np.sin(np.radians(lean)), np.cos(np.radians(lean))), (0, 1, 0)), w, t)                                         # noqa: E731
    p.ring("Body", c(.38, 3.84, .56, .50, 14), c(.20, 4.42, .74, .66, 18), "violet", gap=0, h=.15, **CALM)
    p.ring("Body", c(.20, 4.40, .86, .78, 18), c(-.18, 5.14, .82, .72, 26), "white", h=.18, **CALM, by=[(.5, .90, .82)])
    p.speck("BodyGlow"), p.speck("Dust"), p.speck("DustGlow"), p.speck("Crown", (0, -.4, 5.4)), p.speck("CrownGlow", (0, -.4, 5.4))
    # the head: small and round, great eyes
    b = p.block("Head", (0, -.46, 5.48), None, .09)
    b.box((-.72, .72), (-.36, .45), (-.36, .45), 0, "face").box((-.54, .54), (-.45, .54), (-.54, .60), 0, "face").box((-.27, .27), (-.60, .3), (-.36, .45), 0, "face").box((-.18, .18), (-.54, .3), (-.63, -.27), 0, "lilac")
    p.eye(b, (.66, -.82, 5.54), (.75, -1, .06), .72, (239, 47, 155))
    for s, t in ((1, "L"), (-1, "R")):
        p.fang("HeadFace", (s * .24, -.92, 4.92), frame((-s * .20, .15, .95), (-s, .2, 0)), .62, (.18, .22), tones=("violet",), lean=0, bend=18)
        # a feeler like a comb: a stem with four broad teeth on each side
        R = plane((s * .86, -.12, 1.0), (s * 1, 0, -.86))
        b = p.block("Ear" + t, p.hinge["Ear" + t], R, .11).box((-.11, .11), (0, 2.09), (-.11, .11), 0, "lilac")
        for y, long in ((.44, .44), (.88, .66), (1.32, .66), (1.76, .44)):
            b.box((-.11, .11), (y, y + .33), (-long, long), 0, "cream")
        b.paint((-9, 9), (-9, 9), (-.11, .11), "lilac")
        # the wings: thick sheets, green in a violet rim, a great eye on each
        fore = A([(0, .15), (.80, 1.05), (1.80, 2.05), (3.00, 2.86), (4.30, 3.28), (4.36, 2.70), (3.86, 1.80), (3.56, .95), (3.10, .20), (2.20, -.30), (1.10, -.42), (0, -.25)])
        hind = A([(0, .20), (.90, .42), (1.90, .16), (2.52, -.50), (2.62, -1.35), (2.36, -2.10), (2.46, -3.05), (2.72, -4.00), (2.62, -4.28), (2.18, -4.24), (1.86, -3.20), (1.52, -2.30), (.86, -1.76), (.34, -1.05), (0, -.30)])
        for part, line, (x, z, r) in (("Wing", fore, (2.40, 1.14, .86)), ("Fin", hind, (1.56, -.90, .62))):
            o, R, n = p.hinge[part + t] + (s * .1, .1, 0), plane((s * 1, .42, 0), (0, .14, 1)), part + t + "Glow"
            b = p.fin(part + t, o, R, line, inset(line, .17), rim="violet", tone="green", h=.12)
            for k, tone in ((1, "night"), (.78, "white"), (.56, "night")):
                b.stripe((-9, 9), disc(x, z, r * k), tone)
            for e in (1, -1):
                q = p.light(n, LIGHT, o + R @ A(e * 1.5, .07, .09) * .12, R, .12)
                q.outline((0, .12) if e > 0 else (-.12, 0), disc(x, z, r * .56)).box((-9, 9), (x - .12, x + .12), (z - r * .40, z + r * .40), cut=True)
        # six legs; the hindmost pair is folded against the body
        for q, f in (("1", (2.02, -1.52, 4.46)), ("2", (1.62, -1.26, 2.96))):
            a, k, f = p.hinge["Leg" + q + t], p.hinge["Shin" + q + t], A(s * f[0], *f[1:])
            leg(p, "Leg" + q + t, a, k, wide=(.24, .21), tones=("violet",))
            leg(p, "Shin" + q + t, k, f, wide=(.19, .15), tones=("violet",))
            claws(p, "Shin" + q + t, f, unit_(f - k) + (0, -.2, -.35), "lilac", .66, .17, (-22, 22), up=(0, -.5, 1), bend=14)
        leg(p, "Body", (s * .40, .16, 4.02), (s * .88, -.14, 3.40), (s * .74, -.40, 2.72), wide=(.18, .16, .11), tones=("violet", "violet"))
    return p


def unit_(v):
    return A(v) / np.linalg.norm(v)


if __name__ == "__main__":
    build().save()
