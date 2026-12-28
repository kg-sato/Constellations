"""SunScarab in the MIX look: the first of all creatures. Feathers of enamel in gold frames, wing cases of overlapping plates with stones of light, plates with gold rims laid along
every limb, cuffs under the hands that carry the sun, the teeth of a digger down every shin"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F


def of(name):
    """another file of this folder: the builder beside it has the same name"""
    s = importlib.util.spec_from_file_location("mix_" + name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


of("DawnFalcon")                                            # its feathers of enamel take the place of the builders' own
PUPIL, FIERCE, EYE = "slit", 1.0, 1.22
TILT, BARE = {"Head": 6}, ("Head",)
SIZE = {"ShinFL": 1.15, "ShinFR": 1.15, "ShinHL": 1.15, "ShinHR": 1.15, "Body": 1.15, "Head": .58}
A, UP = np.array, np.array((0, 0, 1.0))
LIGHT, AMBER = (255, 234, 138), (255, 206, 92)
VIOLET, ROSE, NIGHT = ((150, 84, 30), (92, 62, 206), (255, 216, 108)), ((150, 84, 30), (244, 92, 132), (255, 216, 108)), ((22, 18, 58), (52, 40, 126), (110, 90, 210))
LEGS = (("F", (1.30, -.10, 3.45), (3.05, -.75, 4.15), (3.75, -1.95, 0)), ("H", (1.20, 1.90, 2.75), (2.95, 2.90, 3.65), (3.75, 4.35, 0)))
EDGE = A([(1.05, .10, 5.05), (2.75, .72, 5.35), (4.45, .72, 6.25), (5.75, .10, 7.80), (6.15, -1.00, 9.85)])      # the arm of its wing, as in the builder
ARM = A((1.42, -1.55, 4.55)), A((2.62, -2.30, 6.25)), A((1.42, -1.85, 7.95))


def light(b, part, at, out, r, up=(0, 0, 1), colour=LIGHT):
    """a stone of light in a six-cornered setting: this creature has many, and the kit's jewel costs four times as much"""
    o = X.unit(out)
    x = X.unit(np.cross(A(up, float), o))
    y = np.cross(o, x)
    ro = lambda k, z: X.ring_of(6, A(at, float) + o * z * r, x, y, r * k, turn=0)                                # noqa: E731
    d, m, l = X.tones("gold")
    b.put(part, X.rings([ro(1.38, -.8), ro(1.42, .12), ro(1.12, .36)], [m, l]), studs=False)
    b.put(part + "Glow", X.rings([ro(1.0, .2), ro(.62, .64)], [colour]), studs=False)


def lay(b, B, part, a, z, out, wide, metal, point=.2, stone=0.0):
    """a plate along a slanting limb from a to z: it lies on the highest cube under it. stone = the size of a light in its middle"""
    w = X.unit(z - a)
    o = X.unit(A(out, float) - w * (A(out, float) @ w))
    x = np.cross(w, o)
    deep = max((B.face(a + (z - a) * t + x * k * wide * .6, o) - a) @ o for t in (.15, .4, .65, .9) for k in (-1, 0, 1))
    at = a + o * (deep + .03)
    b.put(part, X.plate(at, o, w, wide, np.linalg.norm(z - a), metal, .10, point, metal is ROSE, False), studs=False)
    if stone:
        light(b, part, at + (z - a) * .5 + o * .10, o, stone, tuple(w))


def before(b):
    c = F.curve(EDGE, 60)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    b.thumb = c[int(np.argmin(abs(t / t[-1] - .53)))]
    for s, side in ((1, "L"), (-1, "R")):
        v = A((s, 1, 1))
        arm = lambda x, i: np.interp(abs(x), EDGE[:, 0], EDGE[:, i])                                            # noqa: E731
        X.drop(b, "Wing" + side + "Glow", lambda mid, col: mid[1] > arm(mid[0], 1) + .1 and abs(mid[2] - arm(mid[0], 2)) < .4)      # stones behind the arm of the wing: nobody sees both sides
        X.drop(b, "Wing" + side, lambda mid, col: np.linalg.norm(mid * v - b.thumb - (0, -.28, .55)) < .3)
        for tag, _, k, _ in LEGS:
            X.drop(b, "Leg" + tag + side, lambda mid, col: True)
            X.drop(b, "Shin" + tag + side, lambda mid, col: np.linalg.norm(mid - A(k) * v) > .75)
        X.drop(b, "Arm" + side, lambda mid, col: True)
        X.drop(b, "Arm" + side + "Glow", lambda mid, col: True)
        X.drop(b, "Case" + side, lambda mid, col: True)
        X.drop(b, "Case" + side + "Glow", lambda mid, col: True)
    X.drop(b, "Sun", lambda mid, col: abs(mid[1] + 1.0) < .06 and np.hypot(mid[0], mid[2] - 9.55) > 1.95 and col[2] < 150)      # its rays
    X.drop(b, "Body", lambda mid, col: mid[2] > 4.6 and mid[1] > -1.6 and abs(mid[0]) > .7 and abs(mid[0]) < 1.8)                 # inlays that sank into the shoulders
    X.drop(b, "Body", lambda mid, col: mid[2] < 2.6 and 1.0 < mid[1] < 2.3 and abs(mid[0]) < .1 and col[2] < 130)                  # belly plates that nobody can see
    X.drop(b, "Jaw", lambda mid, col: min(col) > 150 or abs(mid[0]) < .52)


def dress(b, M):
    for s, side in ((1, "L"), (-1, "R")):
        v = A((s, 1.0, 1.0))
        for tag, hip, knee, foot in LEGS:
            i, k, f = A(hip) * v, A(knee) * v, A(foot) * v
            n, e = tag + side, k * .16 + f * .84
            lay(b, M["Leg" + n], "Leg" + n, i * .72 + k * .28, i * .02 + k * .98, UP, .42, VIOLET)
            q = X.unit(e - k)
            o = X.unit(A((s, .12 * np.sign(foot[1]), .25)) - q * (A((s, .12 * np.sign(foot[1]), .25)) @ q))
            for u, l in ((.22, .75), (.46, 1.20), (.72, .85)):                                # the teeth of a digger
                c = k + (e - k) * u + o * .28
                b.put("Shin" + n, X.claw([c, c + (o + q * .55) * l * .5, c + (o * .8 + q * 1.0) * l * .9], l * .19, AMBER, up=(0, .02, 1)), studs=False)
            for x, y in ((.55, -.75), (.75, .45), (-.45, -.35)):
                c = e + A((x * s, y, 0))
                b.put("Shin" + n, X.claw([e - q * .18, e * .45 + c * .55 + (0, 0, .30), A((c[0] * 1.02, c[1] * 1.02, .02))], .22, AMBER, up=(.02, 0, 1)), studs=False)
            lay(b, M["Shin" + n], "Shin" + n, k * .80 + e * .20, k * .22 + e * .78, (.25 * s, -1, 0), .34, ROSE, .16)
        sh, el, wr = (q * v for q in ARM)
        n = "Arm" + side
        lay(b, M[n], n, sh * .80 + el * .20, sh * .05 + el * .95, (.1 * s, -1, .1), .36, VIOLET, .16, .15)
        lay(b, M[n], n, el * .95 + wr * .05, el * .38 + wr * .62, (s, -.45, .1), .34, ROSE, .14)
        lo, hi = M[n].box(7.16, 7.52, lambda p: abs(p[:, 0]) < 2.3)
        b.put(n, X.cuff((lo[0], lo[1], 7.12), (hi[0], hi[1], 7.54), NIGHT, "gold", .10, .07, stitches=False, buckle=False, rivets=False), studs=False)
        light(b, n, ((lo[0] + hi[0]) / 2, lo[1] - .12, 7.33), (0, -1, 0), .22)
        e = X.unit(wr - el)
        o = X.unit(A((s, -.25, .1)) - e * (A((s, -.25, .1)) @ e))
        for t, l in ((.20, .70), (.44, 1.05), (.70, .75)):
            c = el * (1 - t) + wr * t + o * .30 + (0, .16, 0)
            b.put(n, X.claw([c, c + (o + e * .35) * l * .5, c + (o * .8 + e * .8) * l * .9], l * .19, AMBER, up=(0, 1, .02)), studs=False)
        for x, y in ((-.55, -.62), (-.30, .62), (-.95, 0)):
            b.put(n, X.claw([wr - e * .10, wr + (x * .35 * s, y * .75, .22), wr + (x * s, y * .62, .55)], .17, AMBER, up=(0, .02, 1)), studs=False)
        b.put("Wing" + side, X.claw([(b.thumb + q) * v for q in ((-.02, -.05, .12), (.10, -.22, .62), (-.10, -.55, 1.02))], .15, AMBER, up=(1, 0, .02)), studs=False)
        # the wing case, thrown open: four plates that slide under each other
        root, tip = A((.80, .55, 4.80)) * v, A((3.40, 4.40, 5.35)) * v
        d, long = X.unit(tip - root), np.linalg.norm(tip - root)
        o = X.unit(A((.50 * s, -.42, 1.0)) - d * (A((.50 * s, -.42, 1.0)) @ d))
        for j, (t, w, l, h) in reversed(list(enumerate(((.0, .82, 1.75, .40), (.22, 1.04, 1.70, .36), (.45, .98, 1.60, .27), (.66, .72, 1.50, .14))))):
            p = root + d * long * t + o * (h + .22)
            b.put("Case" + side, X.plate(p, o - d * .10, d, w, l, VIOLET if j % 2 == 0 else NIGHT[:2] + ((255, 216, 108),), .13, .22 if j == 3 else .10, False, False), studs=False)
            if j < 3:
                light(b, "Case" + side, p + d * l * .62 + o * .13, o - d * .10, (.22, .28, .22)[j], tuple(d))
        line = F.curve([A(q) * 1.55 + (0, -2.45, 5.0) for q in ((.40, -.52, -.22), (.86, -.98, -.30), (.72, -1.46, -.42), (.16, -1.66, -.56))], 20) * v
        b.put("Jaw", X.claw([A(q) * (1.55 * s, 1.55, 1.55) + (0, -2.45, 5.0) for q in ((.24, -.60, -.30), (.38, -.94, -.56), (.14, -1.10, -.88))], .20, AMBER, up=(0, 0, 1)), studs=False)
        for t, l in ((7, .28), (11, .34), (15, .26)):       # teeth on the inner edge of its jaws
            c = line[t]
            b.put("Jaw", X.claw([c + (-.08 * s, .03, 0), c + (-(.08 + l * .5) * s, .02, 0), c + (-(.08 + l) * s, .03, -.03)], .10, (255, 244, 214), up=(0, 0, 1)), studs=False)
    c = A((0, -1.0, 9.55))                                  # the rays behind the sun, long and short in turns
    for i in range(12):
        a, long, r = np.radians(30 * i), (1.40, .80)[i % 2], (.27, .20)[i % 2]
        d, x = A((np.sin(a), 0, np.cos(a))), A((np.cos(a), 0, -np.sin(a)))
        ro = lambda t, k: [c + d * (1.88 + t * long) + x * k * r * u + A((0, k * r * v * .8, 0)) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]      # noqa: E731, B023
        b.put("Sun", X.rings([ro(-.06, .55), ro(.36, 1), ro(1, .04)], [(236, 132, 50), (255, 216, 100)]), studs=False)
