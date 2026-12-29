"""ScorpioScorpion, version B: the scorpion king. Two tails rise over its crown like the horns of a gate, each half one piece that swells from ring to ring, with a plate and a thorn on
every ring; six curved plates with golden hems lie over a low wide trunk; pincers as large as its head. Kept as they are: the tablets beside the tails. Finely cut are only its things:
the crown, the red heart, stones and stars of light, the golden crowns of the stings, hems and cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/ScorpioScorpion.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _s12_zodiac as Z  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "ScorpioScorpion", "slit", 1.0, 1.0, 2.2, .06
FACE = 4.8
CLOSE = [("ArmL", 5.0, 20, 50), ("Body", 6.0, 40, 145), ("TailL", 6.4, 6, 90), ("TailL2", 5.0, 6, 40), ("Body", 6.0, 60, 180)]
POSE = {"LegFL": (0, 0, 14), "ShinFL": (-8, 0, 0), "LegFR": (0, 0, 12), "LegHL": (0, 0, -12), "ShinHL": (8, 0, 0), "LegHR": (0, 0, -12), "Head": (-8, 0, 0), "Jaw": (-10, 0, 0), "ArmL": (0, 0, 14), "ArmR": (0, 0, -10),
        "TailL": (14, 0, 0), "TailL2": (16, 0, 0), "TailR": (-8, 0, 0)}
SHADE = .75
SKIN = K.fur((178, 160, 255), (108, 84, 234), (60, 46, 150), (30, 22, 78))
TOP, HIDE, LOW, NIGHT = SKIN(.42), SKIN(), SKIN(-.45), SKIN(-.92)
PALE = ((250, 240, 255), (222, 206, 255), (164, 142, 224))
GOLD, BRONZE = ((255, 234, 150), (246, 192, 84), (190, 118, 44)), ((232, 170, 84), (190, 122, 54), (126, 72, 34))
MASK = K.fur((255, 252, 255), (236, 226, 255), (182, 162, 232), (118, 94, 182))                  # a pale mask with red eyes: violet on violet nobody found the face
PIT, RED = ((34, 18, 50), (24, 12, 40), (14, 8, 28)), (255, 62, 60)
SHINE = (RED,) * 3
LEGS = {"F": A(((.98, -.80, 1.35), (2.05, -1.05, 2.30), (2.85, -1.55, 0))), "H": A(((.88, 1.35, 1.45), (1.80, 2.15, 2.30), (2.45, 3.05, 0))), "M": A(((1.08, -.10, 1.35), (2.35, .05, 2.42), (3.25, .10, 0))),
        "N": A(((1.02, .65, 1.40), (2.20, 1.10, 2.38), (3.05, 1.55, 0)))}
ROWS = ((-1.62, 1.20, .96), (-.92, 1.36, 1.10), (-.20, 1.42, 1.18), (.52, 1.36, 1.16), (1.22, 1.16, 1.04), (1.86, .88, .86))     # the plates of its back: y, half width, height
LINE, RINGS = F.curve([(.40, 2.05, 1.75), (.95, 3.05, 2.55), (1.45, 3.30, 4.05), (1.62, 2.70, 5.55), (1.50, 1.35, 6.62), (1.28, -.15, 6.80), (1.12, -1.15, 6.10)], 8), np.linspace(.56, .36, 9)
P, HEAD_K, EYES, LOOK = A((0, -1.62, 1.92)), 1.52, A((.345, -.68, .14)), X.unit((.46, -.88, .10))
DOWN = X.unit(X.unit(LINE[-1] - LINE[-2]) + (0, -.25, -.55))
IN = X.unit((-.30, -1, .02))                                # where the hands point
OUT = X.unit(np.cross(IN, (0, 0, 1.0)))
OUT = OUT if OUT[0] > 0 else -OUT
REACH = {"L": A((.18, .10, .30)), "R": A((0, -.25, 0))}


def plate(i, a, y, up=0.0):
    """a place on the plate number i of the back"""
    y0, w, h = ROWS[i]
    t, q = math.radians(a), (y - y0) / .72
    return A((math.sin(t) * (w * (.98 + .10 * q) + up), y, 1.50 + .05 * i + math.cos(t) * (h * (.84 + .16 * q) + up)))


def rise(i):
    """the outside of ring i of the L tail"""
    d = X.unit(LINE[i + 1] - LINE[i])
    u = -np.cross((1.0, 0, 0), d)
    return d, X.unit(u if u @ (LINE[i] - A((1.2, .6, 3.6))) > 0 else -u)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Sign", "Lid")):
            empty(p)
    for i in "123":
        empty(b.pet.parts["Sign" + i + "Glow"])             # thin lines that nobody can read: whole stars come in gear()
    b.head = Frame(clay, "Head", P, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), LOOK, .375, .215, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a low wedge
    skull=[(.36, -.32, .34, .46, .38, .11), (.02, -.38, .43, .58, .48, .14), (-.36, -.38, .39, .50, .40, .13), (-.68, -.36, .23, .30, .23, .09), (-.92, -.32, .06, .19, .14, .06)],
    cheek=[(-.62, (.08, .34), -.36, -.10, .06), (-.26, (.10, .62), -.38, .02, .10), (.06, (.10, .68), -.36, .08, .11), (.28, (.10, .56), -.28, .04, .09)])


def head(b, clay):
    f = b.head
    K.skull(f, MASK(), rows=HEAD["skull"])
    K.cheeks(f, MASK(-.15), rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, MASK()), MASK(), NIGHT, MASK(-.3), PIT, fall=-17, slant=-16, s=1.20)
    K.brow(f, TOP, ((.04, -1.00, .19), (.18, -.90, .33), (.44, -.66, .47), (.74, -.26, .56)), .115, .085)
    f.add((0, -.74, -.375), (.15, .12, .02), tone=SHINE, part="HeadFace", bev=0)
    at = lambda *q: P + A(q)                                                                                     # noqa: E731
    M.prong(clay, "Jaw", [at(.32, -.72, -.14), at(.60, -1.18, -.14), at(.48, -1.55, -.26), at(.14, -1.74, -.42)], (0, 0, 1), .19, .23, (BRONZE, GOLD, GOLD), 6, (.9, 1, .92, .70, .42, .10), twin=True)
    M.thorn(clay, "Jaw", [at(.18, -.78, -.26), at(.26, -1.08, -.42), at(.13, -1.24, -.70)], (0, -1, 0), .16, (PALE,), slim=(1, .7), twin=True)


def trunk(clay):
    for y, z, rx, rz, long in ((-1.50, 1.45, .92, .50, .26), (-.95, 1.44, 1.16, .66, .32), (-.20, 1.46, 1.24, .72, .38), (.60, 1.52, 1.18, .70, .38), (1.35, 1.60, 1.00, .62, .36), (2.00, 1.66, .76, .52, .30), (2.42, 1.70, .52, .38, .20)):
        clay.ring("Body", (0, y, z), rx, rz, long, (NIGHT, NIGHT, LOW, LOW, NIGHT, NIGHT))
    for i, (y, w, h) in enumerate(ROWS):                    # each plate stands with its golden hem over the next one, red light under the hem
        M.sheet(clay, "Body", lambda a, t, i=i: plate(i, a, t, .02), (-96, -66, -36, 0, 36, 66, 96), (y, y + .36, y + .72), HIDE, NIGHT, thick=.20, cut=.12)
        M.rail(clay, "Body", lambda a, t, i=i: plate(i, a, t, .02), [(a, y + .66) for a in (-95, -66, -36, 0, 36, 66, 95)], .075, .10, GOLD)
        M.rail(clay, "BodyGlow", lambda a, t, i=i: plate(i, a, t, -.12), [(a, y + .74) for a in (-80, -50, -18, 18, 50, 80)], .05, .07, SHINE)
        p = plate(i, 74, y + .36)
        M.thorn(clay, "Body", [p, p + (.26, .16, .10), p + (.50 - .03 * i, .40, .24)], (0, 0, 1), .19, (BRONZE, GOLD), slim=(1, .6), twin=True)
        if i in (2, 3, 4):
            p, q = plate(i, 24, y + .40), (.70, .95, .62)[i - 2]
            M.thorn(clay, "Body", [p - (0, 0, .06), p + A((.04, .10, .45)) * q, p + A((.12, .42, .90)) * q], (1, 0, 0), .22 * q + .04, (HIDE, TOP, PALE), slim=(1, .7), twin=True)


def tail(clay):
    for part, i0 in (("TailL", 0), ("TailL2", 4)):          # one piece for four rings
        line, size, tone = [], [], []
        for i in range(i0, i0 + 4):
            a, z, r = LINE[i], LINE[i + 1], RINGS[i]
            for t, q in ((.02, .78), (.22, 1.0), (.78, 1.02)):
                line.append(a + (z - a) * t)
                size.append((r * q, r * q * .90))
                tone.append(LOW if t > .1 else NIGHT)
        line.append(LINE[i0 + 4] + X.unit(LINE[i0 + 4] - LINE[i0 + 3]) * .10)
        size.append((RINGS[i0 + 4] * .80, RINGS[i0 + 4] * .72))
        M.bent(clay, part, line, size, (1.0, 0, 0), tone, twin=True)
        for i in range(i0, i0 + 4):
            (d, u), a, r, n = rise(i), LINE[i], RINGS[i], np.linalg.norm(LINE[i + 1] - LINE[i])
            clay.tube(part, [a + d * n * t + u * r * h for t, h in ((.04, .74), (.26, .92), (.80, .98), (1.06, .92))], [(r * q, r * w) for q, w in ((.42, .10), (.78, .22), (.84, .24), (.50, .12))], u, HIDE, twin=True)
            q = (.95, .75, 1.15, .8, 1.05, .7, .9, .6)[i] * r * 1.8
            p = a + d * n * .58 + u * r * 1.06
            M.thorn(clay, part, [p, p + u * q * .45 + d * q * .18, p + u * q * .80 + d * q * .68], X.unit(np.cross(d, u)), .30 * r + .03, (HIDE, TOP, PALE), slim=(1, .7), twin=True)
            clay.tube(part + "Glow", [a - d * .05, a + d * .07], [(r * .84, r * .76)] * 2, (1, 0, 0), SHINE, twin=True)
    # the sting: a bulb, a hooked blade of light
    e = LINE[-1]
    clay.tube("TailL2", [e - DOWN * .14, e + DOWN * .18, e + DOWN * .56, e + DOWN * .98], [(.30, .30), (.55, .55), (.54, .54), (.22, .22)], (1, 0, 0), HIDE, twin=True)
    t = e + DOWN * .80
    M.bent(clay, "TailL2Glow", [t, t + DOWN * .55 + (0, .10, 0), t + DOWN * 1.05 + (0, -.12, 0), t + DOWN * 1.35 + (0, -.62, .05)], [(.24, .27), (.22, .25), (.15, .17), (.02, .02)], (1, 0, 0), SHINE, twin=True)


def arms(clay):
    for t, x in (("L", 1), ("R", -1)):
        v = A((x, 1, 1))
        s, e, w = A((.92, -1.25, 1.35)) * v, A((2.35, -1.85, 1.95)) * v, (A((2.15, -3.05, 1.50)) + REACH[t]) * v
        M.arm(clay, "Arm" + t, s, e, w, (.42, .40, .36), (LOW, HIDE, LOW))
        for a, z in ((s, e), (e, w)):                       # a plate on each half, a golden thorn on it
            d, u, _ = M.axes(a, z, (0, 0, 1))
            n = np.linalg.norm(z - a)
            clay.tube("Arm" + t, [a + d * n * q + u * h for q, h in ((.16, .30), (.34, .42), (.74, .42), (.94, .32))], [(.20, .06), (.46, .16), (.44, .16), (.20, .06)], u, HIDE)
            M.thorn(clay, "Arm" + t, [a + d * n * .5 + u * .50, a + d * n * .62 + u * .82, a + d * n * .84 + u * 1.06], np.cross(d, u), .20, (BRONZE, GOLD), slim=(1, .62))
        at = lambda f, o, u: w + (IN * f + OUT * o + A((0, 0, u))) * v                                           # noqa: E731, B023
        clay.tube("Arm" + t, [at(-.20, 0, 0), at(.16, .02, .02), at(.60, .05, .04), at(1.02, .04, .02), at(1.22, .04, .0)], [(.30, .28), (.52, .42), (.68, .48), (.60, .38), (.40, .24)], (0, 0, 1), HIDE)
        for o, bow, big in ((.44, .55, 1.0), (-.36, -.42, .86)):
            path = [at(.80, o, .02), at(1.45, o + bow * .75, .06), at(2.10, o + bow * .55, .04), at(2.62, o * .16, 0)]
            sg = 1 if np.cross(X.unit(path[1] - path[0]), (0, 0, 1.0)) @ (OUT * v) * np.sign(bow) > 0 else -1     # its back looks away from the other blade
            M.prong(clay, "Arm" + t, path, (0, 0, sg), .32 * big, .37 * big, (HIDE, HIDE, TOP, TOP, PALE), 7, (.9, 1, .98, .84, .62, .36, .08), teeth=((.36, -.34), (.52, -.30), (.68, -.24), (.58, .46)))
        clay.tube("Arm" + t + "Glow", [at(.98, .05, 0), at(1.32, .05, 0)], [(.40, .22), (.24, .14)], (0, 0, 1), SHINE)


def legs(clay):
    for tag, (h, k, f) in LEGS.items():
        away = X.unit((k - h) * (1, 1, 0))
        for s, side in ((1, "L"), (-1, "R")):               # by hand: the kit does not know the twin of LegNL
            v = A((s, 1, 1))
            M.thigh(clay, "Leg" + tag + side, h * v, k * v, .30, (TOP, HIDE, LOW, NIGHT))
            M.shin(clay, "Shin" + tag + side, h * v, k * v, (f - away * .16) * v, .28, (TOP, HIDE, LOW, NIGHT), (BRONZE, GOLD), spikes=((.46, 1.2), (.68, 1.0)), reach=.80, claws=((-34, 1), (34, 1)))


def sculpt(b, clay):
    head(b, clay)
    trunk(clay)
    tail(clay)
    arms(clay)
    legs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    metal = Z.tone((160, 84, 40), (255, 234, 160), .42, .60)
    K.spark(b, b.head.at(EYES), LOOK, .038)
    at = lambda *q: tuple(P + A(q))                                                                             # noqa: E731
    # the crown of three ribbed blades and two more, a band over the brow with a stone
    for path, r in (([at(0, -.42, .50), at(0, -.58, 1.10), at(0, -.42, 1.75)], .19), ([at(.42, -.26, .46), at(.60, -.38, 1.02), at(.58, -.20, 1.52)], .16), ([at(.70, -.08, .36), at(1.02, -.18, .74), at(1.12, .02, 1.14)], .13)):
        s, _ = Z.ribbed(path, r, 3, .55, 6, (0, 1, 0), power=.8)
        b.solid("Head", [s] if path[0][0] == 0 else F.both(s), metal)
    b.solid("Head", [F.loft([at(-.80, -.18, .48), at(-.44, -.52, .60), at(0, -.70, .62), at(.44, -.52, .60), at(.80, -.18, .48)], [(.09, .10)] * 5, 6)], metal)
    gold, gems = Z.stone(at(0, -.84, .56), (0, -.8, .55), .16, points=4)
    b.solid("Head", gold, metal)
    b.solid("HeadGlow", gems, RED)
    # the red heart in its second plate, stones beside it
    top = plate(1, 0, -.34)
    gold, gems = Z.stone(tuple(top + (0, .22, .06)), (0, -.18, 1), .40, points=8)
    b.solid("Body", gold, metal)
    b.solid("BodyGlow", gems, RED)
    for i in (1, 3, 4):
        p, R = M.around(lambda a, y: plate(i, a, y, .05), 44, ROWS[i][0] + .32)                                 # noqa: B023
        for n, s in zip(("Body", "BodyGlow"), M.gem(p, R[:, 2], .17, RED)):
            put(n, s, X.mirror(s))
    # the stars of Scorpius climb along each tail, one on every ring, joined by a line; a golden crown round each sting
    for i in range(8):
        (d, u), a, z, r = rise(i), LINE[i], LINE[i + 1], RINGS[i]
        side = X.unit(np.cross(d, u))
        side, n = side if side[0] > 0 else -side, "TailL" + ("" if i < 4 else "2")
        o = (a + z) / 2 + side * r * 1.02
        star = F.bare([F.gem(o, side, 4, r * (.52 if i % 3 else .74), r * .20, .08), F.loft([a + side * r * .84, o, z + side * r * .84], [(.035, .05)] * 3, 4, side, 0)])
        M.both(b, n + "Glow", star)
        put_ = M.gem((a + z) / 2 + u * (r * 1.16) - d * .16, u, .10, RED)
        M.both(b, n, put_[0])
        M.both(b, n + "Glow", put_[1])
    e = LINE[-1]
    crown = [F.hull([e + DOWN * q + o * w + np.cross(DOWN, o) * k for q, w, k in ((.10, .52, -.18), (.10, .52, .18), (.10, .40, 0), (.50, .68, -.13), (.50, .68, .13), (.90, .52, 0), (.60, .46, 0))])
             for o in [np.stack(Z.plane(DOWN, (1, 0, 0))).T @ A((math.cos(t), math.sin(t))) for t in np.arange(4) * math.pi / 2 + .78]]
    from beasts import _insect as I
    s = F.bare([I.band(e + DOWN * .10, DOWN, .50, .16, .11, 8), *crown]).paint(metal)
    M.both(b, "TailL2", s)
    # the hands: a stone on each, a golden cuff round both blades and the wrist
    slope, ring = ((0, -.05), (.2, .09), (.8, .09), (1, -.05)), (GOLD[0], GOLD[1], GOLD[0], GOLD[2])
    for t, x in (("L", 1), ("R", -1)):
        v = A((x, 1, 1))
        w = (A((2.15, -3.05, 1.50)) + REACH[t]) * v
        put("Arm" + t, K.sleeve(w - IN * v * .02, w + IN * v * .16, (0, 0, 1), .46, .40, ring, slope))
        for o, bow, big in ((.44, .55, 1.0), (-.36, -.42, .86)):
            c = F.curve([w + (IN * f + OUT * q + A((0, 0, h))) * v for f, q, h in ((.80, o, .02), (1.45, o + bow * .75, .06), (2.10, o + bow * .55, .04), (2.62, o * .16, 0))], 8)
            d = X.unit(c[3] - c[1])
            put("Arm" + t, K.sleeve(c[2] - d * .08, c[2] + d * .08, (0, 0, 1), .37 * big, .33 * big, ring, slope))
        for n, s in zip(("Arm" + t, "Arm" + t + "Glow"), M.gem(w + (IN * .60 + OUT * .05) * v + (0, 0, .54), (0, 0, 1), .25, RED, n=8)):
            put(n, s)
    # a whole star on both sides of each tablet
    for i, (x, y, z, q, tilt) in enumerate(((2.55, .9, 4.35, .50, .25), (-2.62, .6, 4.75, .46, -.25), (0, 1.9, 5.05, .70, 0))):
        look = X.unit((tilt * 1.2, -1, .12))
        b.solid("Sign%dGlow" % (i + 1), [F.gem(A((x, y, z)) + look * .10 * e, look * e, (8, 6, 4)[i], q * (.62, .56, .80)[i], q * (.26, .28, .26)[i], .09) for e in (1, -1)], RED)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
