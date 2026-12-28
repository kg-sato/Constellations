"""ScorpioScorpion in the MIX look: tails, arms and legs of hewn blocks under plates, a stepped back with gold hems, tablets with a cut star, a stone in each tail joint"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks

PUPIL, FIERCE, EYE = "slit", .85, 1.2
LEAN = 3
A = np.array
RED = (255, 62, 60)
HIDE, PLATE = ((26, 20, 66), (52, 42, 126), (92, 76, 190)), ((58, 44, 160), (112, 88, 236), (176, 158, 255))
GOLD = ((168, 98, 26), (246, 178, 48), (255, 226, 126))
C.UNDER.append(HIDE[1])
LEGS = (("F", (.98, -.80, 1.35), (2.05, -1.05, 2.30), (2.85, -1.55, 0), .25), ("H", (.88, 1.35, 1.45), (1.80, 2.15, 2.30), (2.45, 3.05, 0), .25), ("M", (1.08, -.10, 1.35), (2.35, .05, 2.42), (3.25, .10, 0), .26),
        ("N", (1.02, .65, 1.40), (2.20, 1.10, 2.38), (3.05, 1.55, 0), .26))
ROWS = ((-1.62, 1.20, .96), (-.92, 1.36, 1.10), (-.20, 1.42, 1.18), (.52, 1.36, 1.16), (1.22, 1.16, 1.04), (1.86, .88, .86))
gold = lambda m, c: c[0] > c[2] * 1.15                                                                           # noqa: E731
LINE = F.curve([(.40, 2.05, 1.75), (.95, 3.05, 2.55), (1.45, 3.30, 4.05), (1.62, 2.70, 5.55), (1.50, 1.35, 6.62), (1.28, -.15, 6.80), (1.12, -1.15, 6.10)], 8)
R = np.linspace(.56, .36, 9)


def before(b):
    parts = b.pet.parts
    for s in "LR":
        for tag, *_ in LEGS:
            C.bare_limb(b, "Leg" + tag + s, gold)
            C.bare_limb(b, "Shin" + tag + s, gold)
        m = 1 if s == "L" else -1
        C.bare_limb(b, "Arm" + s, lambda q, c, m=m: gold(q, c) and not (abs(q[1] + 1.6) < .55 and q[2] > 2.3) or q[1] < -4.0)
        for n in ("Tail" + s, "Tail" + s + "2"):            # what stays: the blades and, at the end, the bulb with its crown
            p = parts[n]
            v = A([tuple(q) for q in p.verts])
            out = set()
            for g in X.groups_of(p.faces):
                w = v[sorted({j for i in g for j in p.faces[i]})]
                mid = (w.min(0) + w.max(0)) / 2
                back = np.ptp(w, 0).max() > .5 and len(g) > 20 and np.mean([p.cols[i][0] for i in g]) < 150
                if any(p.uvs[i] for i in g) or back and not (n.endswith("2") and mid[1] < -1.25):
                    out |= set(g)
            for k in ("faces", "cols", "uvs"):
                setattr(p, k, [q for i, q in enumerate(getattr(p, k)) if i not in out])
            p.sign = [False] * len(p.faces)
    X.drop(b, "Body", lambda m, c: m[2] < 2.75 and np.linalg.norm(m - A((0, -.02, 2.72))) > .5 and not (gold(m, c) and abs(m[0]) > 1.0))
    X.drop(b, "BodyGlow", lambda m, c: abs(m[0]) > .3)
    for i in "123":
        X.drop(b, "Sign" + i + "Glow", lambda m, c: True)


def dress(b, M):
    for i, (y, w, h) in enumerate(ROWS):                    # the back: three steps up to its ridge, a gold hem behind each plate
        z0, big = 1.52 + .05 * i, .60
        for k, up, hem in ((1.05, .50, True), (.76, .80, True), (.40, 1.02, i != 2)):
            z = z0 + h * up / 2 - .05
            b.put("Body", C.block((0, y + big * .50, z), (w * k, big * .52, h * up / 2 + .05), PLATE, .97, .22), studs=False)
            if hem and i < 5:
                q = A((0, y + big * .93, z + .035))
                b.put("Body", X.rings([X.ring_of(4, q + (0, 0, a), A((1.0, 0, 0)), A((0, 1.0, 0)), (w * k + c) * 2 ** .5, .075 * 2 ** .5) for a, c in ((-h * up / 2 - .06, .05), (h * up / 2 + .01, .05), (h * up / 2 + .06, .02))], GOLD[1:]), studs=False)
        if i in (1, 3, 4):
            for s in (1, -1):
                at = A((s * w * .58, y + big * .42, z0 + h * .80))
                b.put("Body", X.rings([X.ring_of(6, at + (0, 0, a), A((1.0, 0, 0)), A((0, 1.0, 0)), c) for a, c in ((-.05, .19), (.05, .19), (.10, .15))], GOLD[1:]), studs=False)
                b.put("BodyGlow", X.rings([X.ring_of(6, at + (0, 0, a), A((1.0, 0, 0)), A((0, 1.0, 0)), c) for a, c in ((.05, .13), (.13, .12), (.18, .06))], [RED]), studs=False)
    X.shift(b, "Body", lambda m, c: np.linalg.norm(m - A((0, -.02, 2.72))) < .5, (0, .06, .10))
    X.shift(b, "BodyGlow", lambda m, c: np.linalg.norm(m - A((0, -.02, 2.75))) < .6, (0, .06, .10))
    for m, s in ((1, "L"), (-1, "R")):
        for tag, h, k, f, r in LEGS:
            C.leg(b, tag + s, *(A(q) * (m, 1, 1) for q in (h, k, f)), r * 1.1, HIDE, PLATE, (246, 190, 80))
        for i in range(8):
            a, z = LINE[i], LINE[i + 1]
            d = X.unit(z - a)
            up = -np.cross((1.0, 0, 0), d)
            up = X.unit(up if up @ (a - A((1.2, .6, 3.6))) > 0 else -up)
            side, r, q = X.unit(np.cross(d, up)), R[i], A((m, 1, 1))
            n = "Tail" + s + ("" if i < 4 else "2")
            b.put(n, C.bar((a + d * .05) * q, (z - d * .03) * q, side * q, r * .96, r * .82, HIDE, .97), C.bar((a + d * .10 + up * r * .86) * q, (z + d * .05 + up * r * .90) * q, side * q, r * .80, r * .26, PLATE, .92), studs=False)
        off = A((.18, .10, .30)) if m > 0 else A((0, -.25, 0))
        sh, el, wr = A((.80, -1.20, 1.35)), A((2.35, -1.85, 1.95)), A((2.15, -3.05, 1.50)) + off
        d, g, u, n = X.unit(el - sh), X.unit(wr - el), A((0, 0, 1.0)), "Arm" + s
        q, side, flat = A((m, 1, 1)), X.unit(np.cross(d, (0, 0, 1))), X.unit(np.cross(g, (0, 0, 1)))
        put = lambda a, z, x, w, h, c, k=1.0: b.put(n, C.bar(a * q, z * q, x * q, w, h, c, k), studs=False)        # noqa: E731, B023
        put(sh, el, side, .36, .36, HIDE)
        put(sh + d * .40 + u * .36, el - d * .32 + u * .36, side, .46, .17, PLATE)
        put(el - d * .44, el + d * .44, side, .46, .46, PLATE)
        put(el + g * .1, wr, flat, .36, .36, HIDE)
        put(el + g * .50 + u * .36, wr - g * .12 + u * .36, flat, .46, .17, PLATE)
        o = X.unit(A((-.30, -1, .02)))
        t = X.unit(np.cross(o, (0, 0, 1)))
        put(wr - o * .08, wr + o * 1.06, t, .60, .42, PLATE, .86)
        put(wr + o * .10 + u * .40, wr + o * .30 + u * .40, t, .52, .12, GOLD)
        for e in (-1, 1):
            b.put(n, X.stud((el + side * e * .46) * q, side * e * q, .15, "gold", 6), studs=False)
    for i, (x, y, z, k, tilt) in enumerate(((2.55, .9, 4.35, .50, .25), (-2.62, .6, 4.75, .46, -.25), (0, 1.9, 5.05, .70, 0))):
        look = X.unit((tilt * 1.2, -1, .12))
        c = A((x, y, z))
        for e in (1, -1):
            b.put("Sign%dGlow" % (i + 1), F.bare([F.gem(c + look * .10 * e, look * e, (8, 6, 4)[i], k * (.62, .56, .80)[i], k * (.26, .28, .26)[i], .09)]), studs=False)
