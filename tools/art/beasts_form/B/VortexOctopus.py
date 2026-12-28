"""VortexOctopus, version B "all blocks": the kraken that drinks planets. A tall hood of broad overlapping plates that leans back to a point, a heavy brow over broad eyes, a hooked
beak between feelers, eight arms of soft blocks with plates on their backs and cups below. Finely cut are only its things: the golden clasps, the plate on its brow, the
medallion with the galaxy, the planet and the whirl.
    python tools/art/turn.py tools/art/beasts_form/B/VortexOctopus.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _soft as S  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "VortexOctopus", "wide", .72, 1.0, 4.6, .09
FACE, AIM = 5.2, (0, -1.9, -1.75)
CLOSE = [("Tentacle1", 5.0, 6, 10), ("Tentacle8", 5.4, 6, -30), ("Head", 7.5, 14, 145), ("Tentacle2", 5.4, 20, 40), ("Body", 6.4, 10, 20, (0, 0, -1.4))]
POSE = {"Tentacle1": (0, 0, 10), "Tentacle8": (0, 0, -10), "Tentacle2": (8, 0, 10), "Tentacle4": (-8, 0, 8), "Tentacle6": (0, 8, 0), "Head": (8, 0, 14), "FeelL": (10, 0, 0), "Jaw": (12, 0, 0)}
SHADE = .75
HIDE = K.fur((186, 142, 255), (114, 66, 224), (66, 36, 154), (36, 20, 96))
ROSY = K.fur((255, 206, 240), (246, 112, 206), (176, 52, 164), (104, 28, 118))
TOP, SKIN, LOW, NIGHT = HIDE(.42), HIDE(), HIDE(-.42), HIDE(-.90)
PINK = ((255, 146, 218), (242, 106, 198), (186, 62, 160))
PALE = ((255, 222, 244), (252, 196, 232), (206, 140, 196))
HORN = (((88, 58, 156), (66, 40, 126), (42, 24, 88)), ((132, 98, 196), (104, 72, 168), (70, 44, 124)), ((214, 184, 226), (188, 154, 208), (136, 104, 168)), ((255, 236, 228), (250, 222, 216), (198, 166, 178)))
BEAK = (((156, 86, 74), (124, 62, 66), (82, 38, 52)), ((250, 170, 86), (226, 138, 58), (166, 88, 50)), ((255, 206, 122), (248, 178, 86), (194, 118, 60)), ((255, 240, 186), (255, 224, 150), (212, 158, 96)))
PIT = ((30, 14, 60), (22, 10, 48), (16, 8, 38))
GLOW = (255, 222, 110)
SHINE = (GLOW,) * 3
METAL = ((186, 112, 40), (255, 192, 66), (255, 232, 150))
EYES, LOOK = A((.84, -1.56, 4.10)), X.unit((.50, -.86, .05))
HOOD = [(0, -.35, 3.45), (0, -.32, 4.2), (0, -.05, 5.1), (0, .50, 6.15), (0, 1.25, 7.15), (0, 2.0, 7.95), (0, 2.75, 8.55), (0, 3.35, 9.0)]
WIDE = [(1.16, 1.04), (1.42, 1.22), (1.62, 1.42), (1.66, 1.46), (1.34, 1.16), (.88, .78), (.46, .42), (.14, .14)]
# the lines of its arms, as in the carved builder: path, widths at root and tip, stretches, axis, where the cups look, place of the clasp
GRIP = [(.62, -.55, 3.15), (1.75, -1.35, 2.75), (3.10, -1.75, 3.10), (3.95, -1.70, 4.40), (3.65, -1.60, 5.75), (2.65, -1.65, 6.10), (2.15, -1.85, 5.35), (2.55, -2.10, 4.80)]
WHIP = [(-.62, -.55, 3.15), (-1.85, -1.35, 2.65), (-3.20, -1.70, 2.95), (-4.05, -1.55, 4.15), (-3.85, -1.45, 5.55), (-3.05, -1.70, 6.45), (-2.15, -2.25, 6.55), (-1.75, -2.75, 6.05)]
ARMS = {}
for i_, a0 in enumerate((338, 28, 78, 128, 178, 218), 2):
    a_ = np.radians(a0 + A((0, 14, 34, 58, 82, 104, 118)))
    r_ = A((.70, 1.45, 2.25, 3.00, 3.55, 3.70, 3.30)) * (1.0 if i_ % 2 else .90)
    ARMS[i_] = (np.c_[np.cos(a_) * r_, np.sin(a_) * r_, A((3.10, 2.75, 1.85, 1.05, .70, .95, 1.55)) + (.0 if i_ % 2 else .22)], .52, .10, 11, (0, 0, 1), lambda k: A((0, 0, -1.0)), .34)


def turning(path, ball):
    """where the cups of a raised arm look: down near the body, to the front at its elbow, then to what it holds"""
    c = F.curve(path, 15)
    return lambda k: A([(0, -.3, -1.0), (0, -.45, -1.0), (0, -.9, -.8)][k - 2]) if 2 <= k <= 4 else A((0, -.3, -1.0)) if k < 2 else X.unit(A(ball) - c[k]) + ((0, -1.1, 0) if k == 5 else (0, -.35, 0) if k == 6 else (0, 0, 0))


def line_of(i):
    from beasts import _s10_abyss as W
    path, r0, r1, m, up, down, at = ARMS[i]
    _, c, w = W.tentacle(path, r0, r1, m, 7, up, .75)
    return A(c, float), w, m, down, int(m * at)


ARMS[1] = (GRIP, .54, .11, 15, (0, 1, 0), turning(GRIP, (2.92, -1.78, 5.15)), .30)
ARMS[8] = (WHIP, .54, .20, 15, (0, 1, 0), turning(WHIP, (-2.2, -1.9, 4.6)), .30)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Planet", "Whirl")):
            empty(p)
    K.eye_place(b, EYES, LOOK, .42, .28, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    one = lambda c, h, rot=(0, 0, 0), tone=SKIN, **k: clay.add("Head", c, h, rot, tone, **k)                     # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=SKIN, **k: clay.add("Head", c, h, rot, tone, twin=True, **k)          # noqa: E731
    bar = lambda a, z, up, w, t, tone=SKIN, **k: clay.bar("Head", a, z, up, w, t, tone, **dict(dict(twin=True, bev=.04), **k))      # noqa: E731
    # the hood: broad plates in rows that climb to the point; the lowest row leaves the face free
    rows = lambda i: ((LOW, SKIN), (SKIN, TOP))[i % 2]                                                          # noqa: E731
    S.hood(clay, "Head", HOOD[1:], WIDE[1:], rows, 9, NIGHT)
    clay.shingle("Head", HOOD[0], *WIDE[0], [-162, -126, -90, 90, 126, 162, 198], 1.0, (LOW, SKIN), A(HOOD[1]) - HOOD[0], lift=16, thick=.06)
    one((0, -.34, 3.72), (1.12, .96, .52), tone=LOW, bev=.08)
    one((0, -1.02, 4.30), (.92, .42, .52), tone=LOW, bev=.06)
    clay.horn("Head", [HOOD[-2], HOOD[-1], (0, 3.62, 9.18)], (1, 0, 0), .24, (SKIN, TOP), slim=(1, .5))
    # swellings behind the brow
    two((1.36, .30, 5.55), (.34, .72, .62), (-32, 0, 0), SKIN, bev=.10)
    two((1.52, .20, 5.45), (.24, .48, .40), (-32, 0, 0), TOP, bev=.08)
    # brow: two heavy beams a side, one over the other, that fall to the beak
    bar((.14, -1.92, 4.44), (1.30, -1.62, 4.92), (0, -.5, 1), .20, .15, TOP, bev=.05)
    bar((1.14, -1.68, 4.86), (1.94, -.70, 5.30), (.2, -.4, 1), .18, .14, SKIN, bev=.05)
    bar((.26, -1.60, 4.76), (1.52, -1.10, 5.32), (0, -.5, 1), .24, .16, SKIN, bev=.05)
    one((0, -1.62, 4.62), (.24, .26, .30), (20, 0, 0), LOW, bev=.05)
    # cheeks, a fold under each eye, the soft skin round the beak
    K.eye_blocks(K.eye_frame(clay, "Head", EYES, LOOK, SKIN), SKIN, LOW, LOW, PIT, fall=-13, slant=-8, s=1.24)
    two((1.26, -.96, 3.84), (.28, .44, .30), (0, 0, 26), SKIN, bev=.12)
    two((1.42, -.98, 3.98), (.16, .34, .12), (-8, 0, 26), TOP, bev=.05)
    two((1.14, -1.18, 3.44), (.36, .34, .20), (-10, 12, 20), LOW, bev=.05)
    two((.56, -1.52, 3.66), (.24, .22, .26), (0, 0, 14), SKIN, bev=.05)
    one((0, -1.34, 3.40), (.52, .34, .34), tone=((214, 72, 168), (188, 48, 150), (128, 30, 110)), bev=.05)
    # the beak hooks down; the lower one opens under it
    path = [A(q, float) for q in ((0, -1.30, 3.84), (0, -1.80, 3.84), (0, -2.14, 3.52), (0, -2.24, 3.14), (0, -2.16, 2.86))]
    clay.lock("Head", path, (0, -.6, 1), .36, .24, BEAK, slim=(1, .84, .60, .32), bev=.04)
    clay.lock("Head", [q + g for q, g in zip(path, A([(0, .02, .20), (0, -.06, .22), (0, -.22, .12), (0, -.17, .02), (0, -.10, -.06)]))], (0, -.6, 1), .17, .13, BEAK[2:], slim=(1, .82, .60, .36))       # its keel
    two((.27, -1.72, 3.94), (.05, .12, .05), (-12, 0, 0), PIT, bev=0)
    clay.lock("Jaw", [(0, -1.20, 3.12), (0, -1.60, 2.96), (0, -1.94, 2.92), (0, -2.08, 3.06)], (0, 0, 1), .28, .10, BEAK[1:], slim=(1, .70, .34), bev=.03)
    clay.add("Jaw", (0, -1.42, 3.12), (.17, .26, .05), (8, 0, 0), ((255, 150, 200), (236, 110, 178), (180, 66, 140)), bev=0)
    # bright spots low on the flanks, a fin of thorns on the ridge
    for y, z, r in ((.62, 5.02, .25), (1.02, 5.72, .22), (1.45, 6.42, .17), (1.92, 7.04, .13)):
        p = clay.hit("Head", (0, y, z), (1, .25, 0))
        S.spot(clay, "Head", p, (1, .25, .10), r, NIGHT, PINK, 1.0, twin=True)
    for i, t in enumerate(np.linspace(.40, .93, 7)):
        n = t * (len(HOOD) - 1)
        j = min(int(n), len(HOOD) - 2)
        a, z = A(HOOD[j]), A(HOOD[j + 1])
        d = X.unit(z - a)
        up, r = np.cross((1.0, 0, 0), d) * -1, WIDE[j][1] + (WIDE[j + 1][1] - WIDE[j][1]) * (n - j)
        up = up if up[1] < 0 else -up
        p, q = a + (z - a) * (n - j) + up * (r + .02), .92 - .07 * i
        clay.lock("Head", [p - up * .14 - d * .10, p + up * .30 * q + d * .26 * q, p + up * .52 * q + d * .74 * q], (1, 0, 0), .25 * q, .07, (LOW, PINK), slim=(1, .5))
    # horns: a great pair, a second one behind it, thorns on the cheeks
    great = F.curve([(1.20, -.40, 5.40), (2.05, -.55, 5.95), (2.55, -.45, 7.15), (2.05, -.10, 8.55)], 6)
    clay.horn("Head", great, (0, -1, 0), .36, (HORN[0], HORN[0], HORN[1], HORN[1], HORN[2], HORN[3]), slim=(1, .92, .82, .70, .54, .34), twin=True)
    for i in range(1, 5):
        clay.bar("Head", great[i], great[i] + (great[i + 1] - great[i]) * .18, (0, -1, 0), .36 * (1.06 - .10 * i), .36 * (1.06 - .10 * i), HORN[min(i // 2, 2)], twin=True)
    clay.horn("Head", [(1.40, .55, 6.05), (2.00, .88, 6.35), (2.26, 1.16, 6.72), (2.36, 1.38, 7.08)], (0, 0, 1), .20, HORN[1:], slim=(1, .70, .36), twin=True)
    clay.horn("Head", [(1.40, -.78, 3.86), (1.82, -1.00, 3.72), (2.06, -1.32, 3.80), (2.14, -1.52, 3.98)], (0, 0, 1), .13, HORN[1:], slim=(1, .70, .36), twin=True)
    # feelers on both sides of the beak, long ones and short ones
    for x, y, long in ((.42, -1.42, 1.0), (.68, -1.34, 1.35), (.96, -1.18, 1.1), (1.20, -.90, .85)):
        q = [(x, y, 3.36), (x + .10, y - .24, 2.95), (x + .16, y - .27, 3.0 - .75 * long), (x + .30, y - .48, 3.0 - 1.15 * long), (x + .42, y - .80, 3.05 - 1.12 * long)]
        clay.horn("FeelL", q, (0, -1, .2), .16, (SKIN, ROSY(-.2), ROSY(.1), PALE), slim=(1, .80, .58, .32), twin=True)


def sculpt(b, clay):
    empty(b.pet.parts["BodyGlow"])                          # X.eyes drew a line of light round the eyes in it
    # ---- the hub: a soft middle, a bulge at the root of every arm, the skin that hangs between the arms like a skirt
    clay.add("Body", (0, 0, 3.26), (.98, .90, .66), (0, 0, 22), LOW, bev=.10)
    clay.add("Body", (0, 0, 3.26), (.90, .98, .60), (0, 0, -22), SKIN, bev=.10)
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        clay.add("Body", (.92 * math.cos(a), .86 * math.sin(a), 3.06), (.40, .40, .40), (0, 0, i * 45 + 22.5), SKIN if i % 2 else LOW, bev=.10)
    clay.shingle("Body", (0, .02, 3.12), 1.18, 1.10, range(-180, 180, 45), .84, (LOW, PINK), (0, .06, -1), lift=26, thick=.05, tip=.62)
    head(b, clay)
    for i in ARMS:
        c, w, m, down, k0 = line_of(i)
        name, raised = "Tentacle%d" % i, i in (1, 8)

        def tone(k):
            coat = S.blend(HIDE, ROSY, float(np.clip((k - m * .50) / (m * .50), 0, 1)) * .72)
            return (lambda s: coat(s - .50)) if k % 3 == 1 and k > 4 else coat
        S.arm(clay, name, c, w, down, tone, PINK, PALE, ((214, 72, 168), (190, 52, 152), (130, 32, 112)) if raised else None, range(2, 13) if raised else range(2, 8), 4 if raised else 3)
        clay.horn(name, [c[-1], c[-1] + (c[-1] - c[-2]) * .55], -A(down(m - 1), float), w[-1] * .72, (PALE,))
        for j in ((5, 7, 9) if raised else (5, 8)):         # points of light on its back
            t = X.unit(c[j + 1] - c[j])
            d = A(down(j), float)
            d = X.unit(d - t * (d @ t))
            e = X.unit(t + np.cross(t, d))
            p = (c[j] + c[j + 1]) / 2 - d * w[j] * .98
            clay.bar(name + "Glow", p - e * .10, p + e * .10, -d, .10, .05, SHINE)
    c, w, m, down, _ = line_of(8)                           # hooks on the club of the arm that strikes
    for j, q in ((10, .8), (12, 1.0), (14, 1.2)):
        t = X.unit(c[j + 1] - c[j - 1] if j < 14 else c[j] - c[j - 1])
        d = A(down(j), float)
        d = X.unit(d - t * (d @ t))
        for s in (1, -1):
            o, side = c[j] + d * w[j] * .5, np.cross(t, d) * s
            clay.horn("Tentacle8", [o + side * .12, o + side * .30 + d * .38 * q, o + side * .22 + d * .74 * q - t * .22 * q], t, .105 * q, HORN[1:3] + HORN[3:], slim=(1, .5))


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _s10_abyss as W
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, EYES, LOOK, .052)
    for i in ARMS:                                          # a golden clasp round every arm, a stone on those that one sees from the front
        c, w, m, down, k = line_of(i)
        a, z, r = c[k], c[k + 1], (w[k] + w[k + 1]) / 2
        t = X.unit(z - a)
        d = A(down(k), float)
        d = X.unit(d - t * (d @ t))
        mid = (a + z) / 2
        put("Tentacle%d" % i, K.sleeve(mid - t * .17, mid + t * .17, -d, r * 1.06, r * .98, [METAL[0], METAL[2], METAL[1], METAL[2], METAL[0], METAL[0]], ((0, -.05), (0, .10), (.28, .05), (.72, .05), (1, .10), (1, -.05))))
        if i in (1, 2, 3, 8):
            put("Tentacle%d" % i, K.stone(mid - d * (r * .98 + .06), -d, .15, GLOW, METAL))
    y = clay.hit("Head", (0, 0, 4.86), (0, -1, 0))[1]
    solid, shine = G.split(G.place(G.brow(.92, G.GOLD, (74, 34, 160), light=GLOW), (0, y - .08, 4.66), (0, -1, .30)), GLOW)
    put("Head", solid)
    put("HeadGlow", shine)
    o = X.unit((0, -.93, .36))                              # the galaxy on its forehead in a dark medallion
    p = max((clay.hit("Head", (q, 0, 5.90 + g), o) for q in (-.4, 0, .4) for g in (-.4, 0, .4)), key=lambda q: q @ o)
    p = A((0, 0, 5.90)) + o * ((p - A((0, 0, 5.90))) @ o - .04)
    e = X.unit(np.cross((0, 0, 1), o))
    ro = lambda k, h: X.ring_of(12, p + o * h, e, np.cross(o, e), k)                                             # noqa: E731
    put("Head", X.rings([ro(.84, -.7), ro(.84, .06), ro(.78, .12), ro(.71, .12), ro(.68, .03), ro(.68, -.7)], [(60, 32, 140), METAL[2], METAL[1], METAL[0], (30, 16, 70), (30, 16, 70)], loop=True),
        X.rings([ro(.70, -.7), ro(.69, .02)], [(30, 16, 74)]))
    b.solid("BodyGlow", [W.swirl(p + o * .06, o, .17, .62, 270, .115, .05, a, 10) for a in (0, 180)], GLOW)
    put("BodyGlow", X.rings([X.ring_of(8, p + o * h, e, np.cross(o, e), k) for k, h in ((.14, 0), (.14, .08), (.06, .13))], [GLOW]))


if __name__ == "__main__":
    S.main(sys.modules[__name__])
