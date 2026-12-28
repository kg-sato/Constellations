"""OrbitDrone, version B: a watcher from an orbit nobody remembers. One great eye with a shutter under a hood like a helmet, a chin with two mandibles, a ring that turns round it with four
scythes on it, two scouts over its shoulders. Its shells are smooth closed pieces with one clean seam; frame, engines, blades and the lens in its rings are the finely made machine.
    python tools/art/turn.py tools/art/beasts_form/B/OrbitDrone.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, X, Frame  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "OrbitDrone", "slit", 1.0, 1.0, 4.2
FACE = 5.0
CLOSE = [("ArmA", 5.0, 14, 35), ("Body", 5.4, 30, 150), ("ThrusterL", 4.0, 14, 130), ("ScoutL", 2.6, 6, 20), ("Ring", 7.0, 24, 30)]
POSE = {"Ring": (0, 0, 30), "ArmA": (0, 14, 0), "ArmB": (14, 0, 0), "ThrusterL": (24, 0, 0), "ScoutL": (0, 0, 30)}
SHADE = .75
WHITE = ((244, 248, 255), (216, 225, 245), (142, 155, 200))
SHELL = ((226, 233, 250), (192, 203, 232), (122, 136, 182))
SEAM = ((70, 84, 128), (50, 62, 102), (26, 34, 64))
E, LOOK = A((0, -1.16, 4.06)), X.unit((0, -1, -.10))
R_, U = A((1.0, 0, 0)), np.cross((1.0, 0, 0), LOOK) * -1
LIGHT, NAVY, DARK = (60, 230, 255), ((22, 30, 66), (54, 76, 130), (112, 138, 196)), (12, 18, 40)
HOOD = [(1.76, 4.98, 5.26, .22, .16, .06), (1.44, 4.74, 5.52, .66, .46, .14), (.70, 4.62, 5.76, 1.32, .76, .22), (-.40, 4.72, 5.82, 1.42, .82, .22), (-1.28, 4.80, 5.46, 1.06, .56, .15), (-1.74, 4.74, 5.02, .36, .20, .07)]
CHIN = [(-.16, 2.66, 3.18, .46, .62, .10), (-.42, 2.52, 3.24, .60, .78, .13), (-1.20, 2.44, 3.18, .42, .62, .13), (-1.52, 2.58, 3.06, .20, .32, .07)]

_shots = K.shots                                            # it has no head: the pictures of the face show the body
K.shots = lambda pid, folder, looks, *a, **k: _shots(pid, folder, [("Body", *v[1:]) if v[0] == "Head" else v for v in looks], *a, **k)


def prepare(b, clay):
    for n, p in b.pet.parts.items():                        # the cast shells go, what is bolted and turned stays
        if p.kind == "part":
            K.empty(p, True)
    for s in "LR":                                          # one eye, so both lids are the whole lid, one in the place of the other: two halves gape while they are not quite shut
        p = b.pet.parts["Lid" + s]
        K.empty(p)
        b.put("Lid" + s, X.rings([X.ring_of(16, E + LOOK * z, R_, U, r) for r, z in ((.58, .36), (.60, .52), (.50, .56))], [(40, 54, 92), (62, 80, 128), (50, 66, 108)]), studs=False)
        p.offs, p.kind = [tuple(LOOK)] * len(p.verts), "shutter"        # X.eyes must not make two eyes of it
    X.drop(b, "BodyGlow", lambda mid, col: np.linalg.norm(mid - E) < .62 and abs(mid[0]) < .1 and mid[1] < -1.3)
    X.drop(b, "BodyFace", lambda mid, col: True)


def sculpt(b, clay):
    f = Frame(clay, "Body", (0, 0, 0))
    f.form(HOOD, WHITE)
    B.line(f, HOOD, .16, SEAM, .022, .018)
    f.form(CHIN, WHITE)
    B.line(f, CHIN, -.86, SEAM, .018, .014)
    B.plate(clay, "Body", (.48, 1.06, 4.84), (.40, 1.04, 3.76), (.42, 1, .10), .48, .17, WHITE, .12, twin=True)
    for s, tag in ((1, "L"), (-1, "R")):
        p, d = A((1.62 * s, 1.02, 5.02)), X.unit((.10 * s, .94, -.34))
        clay.tube("Thruster" + tag, [p - d * .88, p - d * .54, p + d * .10, p + d * .50], [(r, r) for r in (.28, .52, .56, .40)], (0, 0, 1), WHITE, cut=.586)
    o, r = A((0, .05, 3.32)), 2.30
    for i, tag in enumerate("ABCD"):
        B.arc(clay, "Ring", o, r, 90 * i + 22, 90 * i + 68, .28, .28, SHELL if i % 2 else WHITE)
        a = np.radians(45 + 90 * i)
        d, t = A((np.cos(a), np.sin(a), 0)), A((-np.sin(a), np.cos(a), 0))
        at = lambda out, up: o + d * out + (0, 0, up)                                                           # noqa: E731, B023
        clay.tube("Arm" + tag, [at(2.46, .28), at(2.72, .50), at(3.10, .86), at(3.40, 1.13)], [(.24, .24), (.37, .35), (.34, .31), (.21, .19)], t, WHITE)


def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    for s in "LR":
        b.pet.parts["Lid" + s].kind = "lid"
    # ---- the lens instead of an eye: shutter blades that lie over each other, a ring of light that turns to look, marks of a scale, a slit
    disc = lambda r, z, n=16, k=1.0, c=(0, 0): X.ring_of(n, E + LOOK * z + R_ * c[0] + U * c[1], R_, U, r, r * k)       # noqa: E731
    put("BodyFace", X.rings([disc(.64, .10), disc(.64, .26)], [DARK]))
    for i in range(8):
        a = 2 * np.pi * i / 8
        p = lambda t, r, z: E + LOOK * z + (R_ * np.cos(a + t) + U * np.sin(a + t)) * r                          # noqa: E731, B023
        put("BodyFace", X.rings([[p(0, .62, z), p(.86, .62, z + .05), p(.80, .47, z + .05), p(.30, .44, z + .02)] for z in (.26, .32)], [NAVY[1] if i % 2 else NAVY[2]]))
    at = tuple(E + LOOK * .30)
    b.part("EyeL", "Body", "face", None, at)
    b.part("EyeLGlow", "EyeL", "glow", None, at, LIGHT)
    put("EyeLGlow", X.rings([disc(.45, .24), disc(.45, .40), disc(.40, .44)], [LIGHT]))
    put("EyeL", X.rings([disc(.50, .21), disc(.50, .42), disc(.46, .48), disc(.42, .455), disc(.42, .21)], [DARK, NAVY[2], NAVY[1], DARK, DARK], loop=True))
    for i in range(12):
        a = 2 * np.pi * (i + .5) / 12
        d, t = R_ * np.cos(a) + U * np.sin(a), U * np.cos(a) - R_ * np.sin(a)
        put("EyeL", X.rings([[E + LOOK * z + d * r + t * w for r, w in ((.40, -.018), (.40, .018), (.30, .012), (.30, -.012))] for z in (.43, .455)], [DARK]))
    put("EyeL", X.rings([disc(.10, .43, 8, 3.1), disc(.10, .49, 8, 3.1), disc(.07, .51, 8, 3.0)], [DARK]),
        X.rings([disc(.075, .45, 6, 1, (.19, .19)), disc(.075, .50, 6, 1, (.19, .19))], [(255, 255, 255)]), X.rings([disc(.035, .45, 6, 1, (-.17, -.20)), disc(.035, .50, 6, 1, (-.17, -.20))], [(255, 255, 255)]))
    # ---- lamps in the hood, rivets, a riveted plate on each piece of the ring
    for s in (1, -1):
        p = clay.hit("Body", (0, .60, 5.12), (s, 0, .2))
        frame, light = X.panel(p, (s, 0, .30), .15, LIGHT, NAVY, "silver", 3, up=(0, 0, 1), long=.8)
        put("Body", frame)
        put("BodyGlow", light)
        for y in (-.70, 1.02):
            put("Body", X.stud(clay.hit("Body", (0, y, 4.96), (s, 0, 0)), (s, 0, .1), .09, "silver", 8))
    for i in range(4):
        a = np.radians(90 * i)
        d = A((np.cos(a), np.sin(a), 0))
        put("Ring", X.plate(A((0, .05, 3.32)) + d * 2.58 + (0, 0, .20), d, (0, 0, -1), .42, .40, SEAM[::-1], .06))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
