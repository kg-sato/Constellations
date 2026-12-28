"""AmbrosiaBee, version B: the empress of the bees, upright in the air. A dark breast under a ruff of long cream fur, a great hanging hind body in one piece with broad bands of honey, a
narrow golden mask with a heavy brow, four wings of golden glass with a net of cells. Finely cut are only its things: the crown of wax towers, lance and shield, the breast plate, shoulder
plates, cuffs, the cells of light on its bands.
    python tools/art/turn.py tools/art/beasts_form/B/AmbrosiaBee.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _insect, _s11_greek as O  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "AmbrosiaBee", "slit", 1.0, 1.0, 4.2, .07
FACE = 5.0
CLOSE = [("ArmL", 5.0, 8, 30), ("Tail", 5.4, 10, 130), ("Body", 5.0, 8, 60), ("WingL", 6.4, 6, 180), ("Leg1L", 3.6, 8, 50)]
POSE = {"Leg1L": (16, 0, 0), "Leg2L": (-14, 0, 0), "Leg1R": (-12, 0, 0), "Leg2R": (14, 0, 0), "Head": (-8, 0, 12), "ArmL": (-14, 0, 0), "ArmR": (16, 0, 0), "Tail": (12, 0, 8), "WingL": (0, -20, 0), "WingR": (0, 20, 0),
        "UnderL": (0, 14, 0), "UnderR": (0, -14, 0)}
SHADE = .75
COAT = K.fur((150, 116, 104), (84, 62, 58), (52, 36, 36), (28, 20, 24))
TOP, HIDE, LOW, NIGHT = COAT(.40), COAT(), COAT(-.42), COAT(-.90)
HONEY = K.fur((255, 232, 122), (252, 186, 44), (198, 118, 26), (128, 72, 20))
GOLD, AMBER = ((255, 238, 150), (246, 196, 70), (190, 122, 36)), ((234, 168, 62), (196, 124, 38), (134, 78, 26))
RUFF = K.fur((255, 252, 240), (246, 230, 196), (212, 176, 124), (160, 116, 70))
HORN = (((74, 52, 50), (54, 38, 38), (32, 22, 26)), ((160, 96, 46), (124, 70, 34), (78, 42, 24)), ((236, 170, 70), (206, 134, 46), (144, 86, 30)), ((255, 240, 160), (255, 222, 112), (206, 154, 60)))
GLASS = [((236, 164, 54), (206, 126, 34), (146, 82, 24)), ((255, 212, 92), (250, 188, 58), (190, 128, 40)), ((255, 238, 168), (255, 224, 132), (204, 162, 84)), ((255, 252, 236), (255, 244, 212), (214, 188, 146))]
PIT, LIGHT = ((34, 24, 28), (24, 16, 20), (14, 10, 14)), (255, 176, 40)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, EYES, LOOK = A((0, -.42, 5.98)), 1.36, 8, A((.405, -.60, .12)), X.unit((.50, -.85, .18))
BREAST = [(0, .25, 3.50), (0, .10, 4.0), (0, -.05, 4.7), (0, -.15, 5.3), (0, -.30, 5.86)]
HIND = F.curve([(0, .15, 3.80), (0, .75, 3.35), (0, 1.55, 2.60), (0, 1.90, 1.60), (0, 1.55, .80), (0, .85, .45)], 10)
WIDE = np.interp(np.arange(11), (0, 1, 3, 5, 7, 9, 10), (.42, .78, 1.30, 1.38, 1.02, .48, .28))
WAY = np.gradient(HIND, axis=0)
WAY = WAY / np.linalg.norm(WAY, axis=1, keepdims=True)
aft = lambda t: A([np.interp(t, range(11), HIND[:, j]) for j in range(3)])                                       # noqa: E731
broad = lambda t: float(np.interp(t, range(11), WIDE))                                                           # noqa: E731
ARMS = {"L": A(((.92, -.15, 5.05), (1.62, -.55, 4.35), (1.62, -1.55, 4.72))), "R": A(((-.92, -.15, 5.05), (-1.72, -.30, 4.30), (-1.95, -1.30, 4.75)))}
LEGS = (("Leg1", A(((.62, -.10, 4.25), (1.35, -.55, 3.55), (.98, -.95, 2.50))), .22), ("Leg2", A(((.52, .25, 3.85), (1.30, .30, 2.95), (.95, .05, 1.75))), .24))
PANES = (("WingL", (.40, .55, 5.10), (4.35, 1.75, 7.35), 1.90, (.45, 1, -.35), (.30, .62, .90, 1.0, .86, .40)), ("UnderL", (.42, .62, 4.70), (3.75, 1.75, 4.35), 1.45, (.05, 1, .25), (.30, .66, .95, 1.0, .82, .36)))
six = lambda r, roll=0.0: [(math.sin(a) * r, math.cos(a) * r) for a in np.radians(np.arange(6) * 60 + roll)]      # noqa: E731


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .41, .235, HONEY(-.5)[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a narrow mask that runs down to a small mouth
    skull=[(.36, -.28, .46, .36, .42, .11), (.04, -.40, .55, .46, .56, .14), (-.28, -.48, .52, .36, .50, .13), (-.54, -.54, .40, .22, .33, .10), (-.76, -.52, .20, .135, .19, .06), (-.85, -.44, .06, .10, .12, .04)],
    cheek=[(-.44, (.07, .28), -.48, -.18, .06), (-.16, (.10, .52), -.47, -.02, .10), (.14, (.10, .56), -.38, .08, .10), (.30, (.10, .48), -.28, .04, .08)])


def head(b, clay):
    f = b.head
    K.skull(f, HONEY(), rows=HEAD["skull"])
    K.cheeks(f, HONEY(-.15), rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HONEY()), HONEY(), HONEY(-.4), HORN[1], PIT, fall=-17, slant=-16, s=1.12)
    K.brow(f, HONEY(.5), ((.045, -.94, .20), (.20, -.84, .36), (.50, -.56, .54), (.88, -.06, .80)), .135, .090)
    f.add((0, -.80, -.36), (.115, .10, .16), (-8, 0, 0), AMBER, bev=.05)
    M.prong(clay, "Head", [f.at(p) for p in ((.12, -.68, -.38), (.44, -.96, -.52), (.36, -1.28, -.68), (.05, -1.38, -.78))], (0, .3, 1), .13, .16, HORN, 6, (.9, 1, .94, .74, .44, .10), twin=True)
    line = F.curve([f.at(p) for p in ((.26, -.46, .34), (.62, -1.05, .82), (1.22, -1.10, 1.25), (1.78, -.62, 1.38), (2.15, -.05, 1.10))], 7)
    clay.tube("EarL", line, [(q, q) for q in (.13, .10, .12, .09, .10, .08, .08, .03)], (0, 1, 0), [HORN[0], HORN[0], HORN[1], HORN[1], HORN[2], HORN[2], HORN[3]], twin=True)


def body(clay):
    M.bent(clay, "Body", BREAST, [(.52, .50), (.80, .76), (1.02, .92), (.90, .82), (.52, .52)], (1.0, 0, 0), HIDE)
    clay.tube("Body", [(.40, -.02, 5.02), (.84, -.10, 5.06), (1.12, -.14, 5.04)], [(.44, .42), (.44, .42), (.26, .26)], (0, 0, 1), HIDE, twin=True)
    # the ruff: two rounds of long locks over a soft base in nearly their own colour
    M.bent(clay, "Body", [(0, -.08, 5.08), (0, -.12, 5.46), (0, -.22, 5.84)], [(1.02, .92), (.96, .88), (.62, .60)], (1.0, 0, 0), RUFF(-.35))
    for z, y, rx, rz, turn, long, tones in ((5.34, -.08, 1.04, .94, 0, 1.05, ((RUFF(-.35), RUFF(-.1), RUFF(.2)), (RUFF(-.45), RUFF(-.2), RUFF(.1)))), (5.70, -.16, .84, .80, 15, 1.10, ((RUFF(-.1), RUFF(.2), RUFF(.5)), (RUFF(-.2), RUFF(.1), RUFF(.4))))):
        clay.strands("Body", (0, y, z), rx, rz, np.arange(12) * 30 + turn, long, .31, tones, back=(0, .06, -1), curl=((.50, .0, .40), (.14, .0, .34), (-.06, .0, .30)), thick=.09, slim=(1, .84, .50))
    # the hind body: one piece, dark, with four broad bands of honey between golden hems
    line, size, tone = [HIND[0]], [(WIDE[0] * .9, WIDE[0] * .85)], [LOW]
    for i in (1, 3, 5, 7):
        for t, q, c in ((-.42, .95, GOLD), (-.34, 1.09, GOLD), (-.20, 1.10, HONEY()), (.30, 1.12, HONEY()), (.80, 1.12, GOLD), (.95, 1.10, GOLD), (1.03, .95, LOW)):
            line.append(aft(i + t))
            size.append((broad(i + t) * q, broad(i + t) * q * .95))
            tone.append(c)
    M.bent(clay, "Tail", [*line, aft(9.2), HIND[-1]], [*size, (broad(9.2), broad(9.2) * .95), (.24, .24)], (1.0, 0, 0), [*tone, LOW])
    e, d = HIND[-1], WAY[-1]
    M.prong(clay, "Tail", [e - d * .25, e + d * .75 + (0, 0, -.02), e + d * 1.75 + (0, 0, .35)], (1, 0, 0), .28, .30, HORN, 6, (1, 1, .86, .64, .38, .05))


def limbs(clay):
    for t, (s, e, w) in ARMS.items():
        M.arm(clay, "Arm" + t, s, e, w, (.32, .28, .24), (HIDE, LOW, HIDE))
        clay.add("Arm" + t, w, (.25, .25, .25), (20, 20, 20), LOW, bev=.08)
        for k in (-1, 1):                                   # the hand closes round the shaft
            M.thorn(clay, "Arm" + t, [w + (k * .12, -.08, .12), w + (k * .36, -.36, .06), w + (k * .10, -.50, -.16)], (0, 0, 1), .14, HORN[1:], slim=(1, .8))
    for n, (h, k, e), r in LEGS:
        for x, side in ((1, "L"), (-1, "R")):               # by hand: the kit does not know the twin of Leg1L
            v = A((x, 1, 1))
            q = (e - k) * v
            M.arm(clay, n + side, h * v, k * v, k * v + q * .88, (r * 1.15, r * 1.05, r * .72), (HIDE, LOW, HIDE))
            M.thorn(clay, n + side, [k * v + q * .80, k * v + q * 1.04 + (0, -.14, 0), k * v + q * 1.14 + (0, -.46, .02)], (1, 0, 0), r * .70, HORN[1:], slim=(1, .8))


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    limbs(clay)
    b.panes = [(n, M.wing(clay, n, r, t, w, u, GLASS, HIDE, comb=AMBER, shape=s)) for n, r, t, w, u, s in PANES]


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    glow = lambda *s: F.bare(list(s)).paint(lambda c, n: np.tile(A(LIGHT, float), (len(c), 1)))                  # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    metal, gem = G.split(G.place(G.chest(.80, G.GOLD, [(0, (120, 66, 20)), (1, (255, 196, 60))], light=LIGHT), (0, -1.00, 4.58), (0, -1, -.08)), LIGHT)
    put("Body", metal)
    put("BodyGlow", gem)
    b.solid("Body", [O.rail(O.ring((0, .20, 3.72), (0, .2, 1), (.68, .66), 10, up=(0, -1, 0)), lambda p: p - A((0, .2, 3.72)), .12)], O.GOLD)
    for i in (1, 3, 5, 7):                                  # cells on the bands: a wall of gold round a drop of light
        r, up = broad(i + .45) * 1.12, np.cross((1.0, 0, 0), WAY[i])
        up = up if up[1] > 0 else -up
        for g in ((0, 48, -48, 96, -96) if i in (3, 5) else (24, -24, 76, -76)):
            o = up * math.cos(math.radians(g)) + A((1.0, 0, 0)) * math.sin(math.radians(g))
            size, at = .34 * r, aft(i + .35) + o * r * (.98 if g % 90 else .97)
            wall = G.solid([[(x * k, y, z * k) for x, z in six(size, 30)] for k, y in ((1.0, .08), (1.0, -.09), (.74, -.09), (.70, .03))], lambda n, k: G.ink(G.GOLD, (.2, .3, .9, .2, .2)[n + 1], 1 - .06 * (k % 2)), loop=True)
            put("Tail", G.place(wall, at, o, WAY[i]))
            put("TailGlow", G.place(G.solid([[(x * .74, .02, z * .74) for x, z in six(size, 30)], [(x * .60, -.05, z * .60) for x, z in six(size, 30)], [(0, -.09, 0)]], LIGHT), at, o, WAY[i]))
    # a cell of light near the tip of every wing
    for n, surf in b.panes:
        p, R = M.around(surf, 18, 40)
        M.both(b, n + "Glow", glow(*[F.gem(p + R[:, 2] * k * .07, R[:, 2] * k, 6, .24, .19, .06) for k in (1, -1)]))
    # shoulder plates and cuffs
    for t, (s, e, w) in ARMS.items():
        x = 1 if t == "L" else -1
        put("Arm" + t, G.place(G.pauldron(.58, G.GOLD, [(0, (150, 84, 20)), (1, (255, 200, 70))], 2), s + (.24 * x, 0, .20), (x, -.25, .55)))
        b.solid("Arm" + t, [_insect.band(e * .45 + w * .55, w - e, .30, .34, .07, 6)], O.GOLD)
    for n, (h, k, e), r in LEGS:
        for x, side in ((1, "L"), (-1, "R")):
            v = A((x, 1, 1))
            b.solid(n + side, [_insect.band((k + (e - k) * .42) * v, (e - k) * v, r * 1.02, r * 1.3, .06, 6)], O.GOLD)
    # the lance in its right hand
    grip, d = A((-1.95, -1.48, 4.75)), X.unit((-.10, -.34, 1.0))
    butt, tip, n = grip - d * 3.1, grip + d * 3.6, X.unit(np.cross(d, (1.0, 0, 0)))
    wood = lambda c, q: F.mix((150, 84, 40), (214, 140, 70), .5 - .5 * q[:, 1])                                  # noqa: E731
    b.solid("ArmR", [F.loft([butt, grip - d * .8], [.10, .11], 6, n), F.loft([grip + d * .5, tip - d * 1.2], [.11, .09], 6, n)], wood)
    b.solid("ArmR", [F.loft([grip - d * .85, grip - d * .75, grip + d * .45, grip + d * .55], [.12, .15, .15, .12], 6, n)], (84, 62, 58))
    b.solid("ArmR", [F.loft([grip + d * .5, grip + d * .62, grip + d * .95, grip + d * 1.02], [.13, .34, .15, .12], 8, n), F.loft([butt - d * .55, butt - d * .1, butt + d * .1], [0, .19, .13], 6, n)], O.GOLD)
    q, root = np.cross(d, n), tip - d * 1.35
    b.solid("ArmR", [F.loft([root - d * .20, root, root + d * .12], [.12, .22, .16], 6, n),
                     F.hull([root + d * .05 + q * .12, root + d * .05 - q * .12, root + d * .45 + q * .36, root + d * .45 - q * .36, root + d * .42 + n * .12, root + d * .42 - n * .12, tip])], O.GOLD)
    b.solid("ArmRGlow", [F.hull([root + d * .30 + q * .10, root + d * .30 - q * .10, root + d * .95, root + d * .16, root + d * .45 + n * .17, root + d * .45 - n * .17])], LIGHT)
    # the shield on its left arm: seven cells, the middle one burns
    at, look = A((1.82, -1.86, 4.55)), X.unit((.42, -1, .05))
    put("ArmL", G.place(G.plaque(six(1.12), G.GOLD, [(0, (52, 36, 36)), (1, (112, 80, 72))], .15, .16, .10, .07), at, look))
    r = X.unit(np.cross((0, 0, 1.0), look))
    for a in range(7):
        x, z = (0, 0) if a == 6 else six(.56, 30)[a]
        p = at + r * x + np.cross(look, r) * -z + look * (.26 if a == 6 else .12)
        cell = G.solid([[(u * .27, .10, v * .27) for u, v in six(1)], [(u * .27, -.05, v * .27) for u, v in six(1)], [(u * .19, -.10, v * .19) for u, v in six(1)]], LIGHT if a == 6 else (lambda i, k: G.ink(G.GOLD, .45 + .25 * i, 1 - .06 * (k % 2))))
        put("ArmLGlow" if a == 6 else "ArmL", G.place(cell, p, look))
    # the crown is a piece of comb: towers of wax with light in each
    for x, y, z, r, high in ((0, -.40, .50, .23, .82), (.36, -.26, .50, .20, .60), (-.36, -.26, .50, .20, .60), (.60, .06, .42, .17, .42), (-.60, .06, .42, .17, .42), (.19, .12, .50, .20, .50), (-.19, .12, .50, .20, .50)):
        a, u = A((x, y, z)), X.unit((x * .55, -.10 + y * .3, 1))
        s = X.unit(np.cross(u, (0, 1.0, 0)))
        v = np.cross(s, u)
        rim = lambda k, h: [a + (s * math.sin(t) + v * math.cos(t)) * r * k + u * h for t in np.radians(np.arange(6) * 60)]     # noqa: E731, B023
        c = G.solid([rim(.9, -.2), rim(1.0, .1), rim(1.0, high * .84), rim(1.18, high * .88), rim(1.18, high), rim(.80, high), rim(.72, high - .10), [a + u * (high - .12)]], lambda i, k: G.ink(G.GOLD, (.1, .3, .5, .7, .95, 1, .2, .1, .1)[i + 1], 1 - .07 * (k % 2)))
        put("Head", F.Skin([q @ f.R.T * f.k + f.o for q in c.q], c.c))
        t = F.hull([*rim(.66, high - .16), *rim(.50, high - .02), a + u * (high + .10)])
        b.solid("HeadGlow", [(t[0] @ f.R.T * f.k + f.o, t[1])], LIGHT)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
