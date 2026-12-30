"""StarclawCrab, version B: a fortress that walks. One broad smooth shell with bone blades along its edge, a low wide face under a heavy brow with a portcullis of teeth, six armoured legs,
one long jagged claw and the great star claw: a five-sided palm with two blades that bow outwards and meet again. Kept as they are: the castle of the MIX look with its gate, bridge and
banner, coral, feelers. Finely cut are only these things, the stars of light, the rings round the wrist and the bosses.
    python tools/art/turn.py tools/art/beasts_form/B/StarclawCrab.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _insect as I, _s12_zodiac as Z  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "StarclawCrab", "slit", 1.0, 1.0, 2.2, .08
FACE = 5.0
CLOSE = [("ArmR", 4.6, 10, -40), ("ArmL", 6.0, 6, 20), ("ShinFL", 4.4, 14, 60), ("Body", 7.4, 30, 160), ("ArmL", 6.0, 6, 180)]
POSE = {"LegFL": (0, 0, 14), "ShinFL": (-8, 0, 0), "LegFR": (0, 0, 12), "LegHL": (0, 0, -12), "ShinHL": (8, 0, 0), "LegHR": (0, 0, -12), "Head": (-8, 0, 0), "Jaw": (-10, 0, 0), "ArmL": (0, 0, 12), "ArmR": (0, 0, -14)}
SHADE = .75
SKIN = K.fur((255, 140, 96), (238, 60, 48), (158, 20, 46), (92, 12, 38))
TOP, HIDE, LOW, NIGHT = SKIN(.40), SKIN(), SKIN(-.42), SKIN(-.90)
BONE, STONE = ((255, 248, 234), (246, 222, 200), (196, 156, 148)), (246, 214, 186)
PIT, LIGHT = ((58, 14, 40), (44, 10, 32), (28, 6, 22)), (90, 236, 255)
SHINE = (LIGHT,) * 3
PALE = Z.tone((186, 142, 140), (255, 244, 226), .7)
P, HEAD_K, EYES, LOOK = A((0, -1.45, 1.72)), 1.42, A((.46, -.55, .08)), X.unit((.36, -.93, .08))
LEGS = {"F": A(((1.55, -.55, 1.55), (2.75, -.62, 2.55), (3.35, -1.05, 0))), "H": A(((1.10, 1.10, 1.50), (2.05, 2.05, 2.30), (2.60, 2.95, 0))), "M": A(((1.55, .35, 1.50), (2.90, .72, 2.60), (3.65, .95, 0)))}
SHELL = ((-1.62, .92, .52, 2.08), (-1.24, 1.60, .70, 2.06), (-.62, 2.08, .84, 2.03), (.10, 2.26, .88, 1.98), (.74, 2.00, .84, 1.93), (1.34, 1.52, .72, 1.88), (1.70, .88, .50, 1.84))      # y, half width, half height, middle
RIM = [((.98, -1.62, 2.05), (.35, -1, .10), .46), ((1.62, -1.25, 2.05), (.75, -.85, .15), .60), ((2.10, -.62, 2.02), (1, -.45, .18), .92), ((2.28, .10, 1.96), (1, .05, .20), .66), ((2.00, .74, 1.90), (1, .45, .18), .82),
       ((1.55, 1.36, 1.84), (.75, .95, .14), .56), ((.85, 1.72, 1.80), (.40, 1, .12), .66)]
# the great claw: the middle of its palm, the way it looks, angles count from the top
C0, FRONT = A((3.12, -2.45, 4.35)), X.unit((-.12, -1, .06))
RIGHT, UP = Z.plane(-FRONT)
palm = lambda deg, q, y=0.0: C0 + (RIGHT * math.sin(math.radians(deg)) + UP * math.cos(math.radians(deg))) * q + FRONT * y      # noqa: E731
STAR = A((1.75, -1.05, 1.95)), A((3.05, -1.75, 1.75)), A((3.05, -2.25, 2.75))
LANCE = A((-1.72, -1.10, 1.80)), A((-2.75, -1.95, 1.95)), A((-2.30, -2.95, 1.45))
GO = X.unit((.34, -1, -.04))                                # where the long claw points


def dome(a, y, up=0.0):
    q = [s[0] for s in SHELL]
    rx, rz, z = (float(np.interp(y, q, [s[i] for s in SHELL])) for i in (1, 2, 3))
    t = math.radians(a)
    return A((math.sin(t) * (rx + up), y, z + math.cos(t) * (rz + up)))


def prepare(b, clay):
    b.mix = K.BM.load(os.path.join(K.ART, "beasts_mix", PID + ".py"), "mix_" + PID)
    b.mix.before(b)
    b.mix.skinless(b, "Body")                               # the old shell goes, gate, bridge, chains and coral stay
    X.drop(b, "Body", lambda m, c: m[2] < 2.25 and not b.mix.gate(m))
    X.drop(b, "BodyGlow", lambda m, c: m[2] < 2.62 and not b.mix.gate(m))
    for n, p in b.pet.parts.items():
        if not n.startswith(("Body", "Banner", "Feel", "Lid")):
            empty(p)
    b.head = Frame(clay, "Head", P, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), LOOK, .43, .245, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # low and wide, the mouth hangs under it
    skull=[(.22, -.40, .26, .56, .54, .11), (-.04, -.46, .34, .68, .66, .15), (-.30, -.42, .32, .60, .54, .14), (-.50, -.34, .20, .42, .32, .10), (-.64, -.26, .06, .28, .20, .07)],
    cheek=[(-.48, (.10, .42), -.42, -.16, .07), (-.20, (.12, .72), -.44, -.04, .10), (.10, (.12, .74), -.40, .02, .11), (.22, (.12, .64), -.32, .0, .09)])


def head(b, clay):
    f = b.head
    K.skull(f, HIDE, rows=HEAD["skull"])
    K.cheeks(f, HIDE, rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, HIDE), HIDE, LOW, TOP, PIT, fall=-17, slant=-16, s=1.16)
    K.brow(f, TOP, ((.05, -.78, .13), (.22, -.70, .28), (.52, -.48, .42), (.86, -.12, .50)), .135, .095)
    at = lambda *q: P + A(q)                                                                                     # noqa: E731
    # a portcullis: two plates of the jaw, long teeth before it, a tusk on each side
    clay.tube("Jaw", [at(0, -.52, -.12), at(0, -.62, -.30), at(0, -.56, -.62)], [(.52, .20), (.50, .20), (.34, .12)], (0, -1, 0), LOW)
    for x, long in ((.085, .46), (.245, .58), (.40, .42)):
        M.thorn(clay, "Jaw", [at(x, -.78, -.24), at(x, -.86, -.12 - long * .55), at(x * .94, -.84, -.12 - long)], (0, -1, 0), .085, (BONE,), slim=(1, .72), twin=True)
    M.prong(clay, "HeadFace", [at(.42, -.62, -.34), at(.68, -.95, -.44), at(.40, -1.24, -.54)], (0, 0, 1), .11, .13, (BONE,), 5, (1, 1, .8, .5, .12), twin=True)
    f.add((0, -.535, -.25), (.27, .012, .11), tone=SHINE, part="HeadGlow", bev=0)                                  # light behind the teeth


def shell(clay):
    for i, (y, rx, rz, z) in enumerate(SHELL):
        clay.ring("Body", (0, y, z), rx, rz, .30, (HIDE, HIDE, HIDE, LOW, LOW, NIGHT), n=12)
    clay.tube("Body", [A(p) * (1.0, 1.0, 1) for p, _, _ in RIM], [(.15, .13)] * len(RIM), (0, 0, 1), BONE, twin=True)
    for p, w, q in RIM:                                     # the blades of its edge
        p, w = A(p), X.unit(w)
        M.thorn(clay, "Body", [p - w * .10, p + w * q * .5 + (0, 0, .03), p + w * q + (0, 0, .10)], (0, 0, 1), .26 * q + .06, (BONE,), slim=(1, .62), twin=True)
    clay.tube("Body", [(1.02, -1.38, 2.36), (1.34, -.86, 2.62), (1.44, -.20, 2.66), (1.18, .60, 2.56)], [(.14, .08), (.40, .20), (.44, .22), (.16, .08)], (.4, 0, 1), TOP, twin=True)


def arms(clay):
    # ---- the great claw
    s, e, w = STAR
    M.arm(clay, "ArmL", s - (.2, 0, 0), e, w + (0, 0, .4), (.54, .54, .52), (LOW, HIDE, LOW))
    for a, z, u in ((s, e, (0, -.4, 1)), (e, w, (.1, -1, .2))):
        d, u, _ = M.axes(a, z, u)
        n = np.linalg.norm(z - a)
        clay.tube("ArmL", [a + d * n * q + u * h for q, h in ((.06, .42), (.28, .56), (.78, .56), (1.0, .42))], [(.24, .08), (.52, .20), (.52, .20), (.24, .08)], u, TOP)
    ring = lambda q, y: A([palm(72 * i + 36, q, y) for i in range(5)])                                           # noqa: E731
    clay.form("ArmL", [ring(.70, -.42), ring(1.06, -.26), ring(1.10, .10), ring(.72, .42)], [LOW, HIDE, HIDE])
    clay.tube("ArmL", [w + (0, -.06, .30), palm(180, 1.30), palm(180, .60)], [(.40, .36), (.44, .36), (.50, .34)], FRONT, HIDE)
    for g in (108, -108):                                   # the two side points of the star, tipped with bone
        clay.tube("ArmL", [palm(g, .50), palm(g, 1.02), palm(g, 1.50)], [(.72, .34), (.60, .34), (.32, .24)], FRONT, [HIDE, TOP])
        M.thorn(clay, "ArmL", [palm(g, 1.42), palm(g, 1.76), palm(g, 2.12)], FRONT, .31, (BONE,), slim=(1, .66))
    for x in (1, -1):                                       # the two blades that bow outwards and meet again
        path = [palm(36 * x, .62, .02), palm(40 * x, 1.40, .05), palm(29 * x, 2.10, .04), palm(11 * x, 2.66)]
        M.prong(clay, "ArmL", path, FRONT * -x, .42, .58, (LOW, HIDE, HIDE, TOP, TOP, BONE), 8, (.86, 1.0, 1.0, .90, .74, .52, .28, .05), teeth=((.34, -.40), (.48, -.36), (.62, -.30), (.75, -.22), (.42, .66)))
        c = F.curve(path, 8)
        clay.tube("ArmLGlow", [c[i] + FRONT * (.40 - .035 * i) for i in (1, 2, 3, 4, 5, 6)], [(q, .06) for q in (.02, .06, .07, .06, .05, .02)], FRONT, SHINE)
    # ---- the long claw
    s, e, w = LANCE
    M.arm(clay, "ArmR", s + (.2, 0, 0), e, w, (.44, .44, .40), (LOW, HIDE, LOW))
    for a, z in ((s, e), (e, w)):
        d, u, _ = M.axes(a, z, (0, 0, 1))
        n = np.linalg.norm(z - a)
        clay.tube("ArmR", [a + d * n * q + u * h for q, h in ((.10, .34), (.30, .46), (.76, .46), (.96, .34))], [(.20, .07), (.46, .18), (.46, .18), (.20, .07)], u, TOP)
        M.thorn(clay, "ArmR", [a + d * n * .5 + u * .54, a + d * n * .64 + u * .84, a + d * n * .88 + u * 1.04], np.cross(d, u), .20, (BONE,), slim=(1, .62))
    at = lambda f, z: w + GO * f + A((0, 0, z))                                                                  # noqa: E731
    clay.tube("ArmR", [at(-.20, .0), at(.16, .02), at(.55, .06), at(.96, .10), at(1.14, .10)], [(.32, .34), (.42, .50), (.46, .56), (.38, .46), (.24, .30)], (0, 0, 1), HIDE)
    side = np.cross(GO, (0, 0, 1.0))
    for z, bow, big, x in ((.34, .34, 1.0, 1), (-.14, -.30, .80, -1)):
        path = [at(.70, z), at(1.40, z + bow), at(2.0, z + bow * .8), at(2.58, z * .3)]
        M.prong(clay, "ArmR", path, side * x, .27 * big, .34 * big, (HIDE, HIDE, TOP, TOP, BONE), 7, (.9, 1, .96, .80, .56, .32, .06), teeth=((.34, -.30), (.50, -.26), (.66, -.20)))
    clay.tube("ArmRGlow", [at(.98, .12), at(1.30, .10)], [(.22, .20), (.12, .12)], (0, 0, 1), SHINE)


def legs(clay):
    for tag, (h, k, f) in LEGS.items():
        away = X.unit((k - h) * (1, 1, 0))
        M.thigh(clay, "Leg" + tag + "L", h, k, .38, (TOP, HIDE, LOW, NIGHT), twin=True)
        M.shin(clay, "Shin" + tag + "L", h, k, f - away * .18, .35, (TOP, HIDE, LOW, NIGHT), (BONE,), twin=True, spikes=((.50, 1.1), (.72, .9)), reach=.74, claws=((-34, 1), (34, 1)))


def sculpt(b, clay):
    head(b, clay)
    shell(clay)
    arms(clay)
    legs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

class Castle:
    """of all that the MIX look adds, only what stands on its back"""
    def __init__(self, b):
        self.b, self.pet = b, b.pet

    def put(self, n, *s, **k):
        if n.startswith("Body"):
            self.b.put(n, *s, **k)


def sign(b, a, y, size, part="BodyGlow"):
    """a four-pointed star in a ring of eight short dashes, laid on the shell"""
    p, R = M.around(dome, a, y)
    spot = lambda t, q: dome(a + math.sin(t) * q * size / np.linalg.norm(dome(a + 1, y) - dome(a, y)), y + math.cos(t) * q * size, .03)                 # noqa: E731
    dash = [F.loft([spot(t + d, .80) for d in (-.17, 0, .17)], [(.05, .04)] * 3, 4, R[:, 2], 0) for t in np.radians(np.arange(8) * 45 + 22.5)]
    b.solid(part, [*dash, F.gem(p + R[:, 2] * .04, R[:, 2], 4, .54 * size, .18 * size, .10)], LIGHT)


def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, b.head.at(EYES), LOOK, .042)
    b.mix.LEGS = ()
    b.mix.dress(Castle(b), None)
    for a in (66, -66):
        sign(b, a, -.62, .56)
    o, back = A((0, 2.02, 1.88)), A((0, 1.0, .05))          # and one flat on the end of the shell, under the castle
    spot = lambda t, q: o + A((math.sin(t) * q, 0, math.cos(t) * q)) * .46 + back * .02                           # noqa: E731
    b.solid("BodyGlow", [F.gem(o + back * .03, back, 4, .25, .085, .08), *[F.loft([spot(t + d, .80) for d in (-.17, 0, .17)], [(.04, .04)] * 3, 4, back, 0) for t in np.radians(np.arange(8) * 45 + 22.5)]], LIGHT)
    # two rings of bone round the great wrist, light between them; the star in the palm, bosses round it
    w = STAR[2]
    b.solid("ArmL", [I.band(w + (0, -.12, z), (0, 0, 1), .76, .16, .08, 8) for z in (.10, .44)], PALE)
    b.solid("ArmLGlow", [I.band(w + (0, -.12, .27), (0, 0, 1), .72, .14, .06, 8)], LIGHT)
    b.solid("ArmL", [F.gem(palm(0, 0, .36), FRONT, 5, .92, .46, .22)], Z.tone((190, 110, 90), (255, 244, 226), .6))
    b.solid("ArmLGlow", [F.gem(palm(0, 0, .46), FRONT, 5, .74, .32, .24), F.gem(palm(0, 0, -.44), -FRONT, 5, .70, .30, .16)], LIGHT)
    for i in range(5):
        put("ArmL", X.stud(palm(72 * i + 36, .82, .32), FRONT, .11, (BONE[2], BONE[1], BONE[0]), 6))
    # a cuff round the long arm, bosses on both elbows
    s, e, w = LANCE
    put("ArmR", K.sleeve(e + (w - e) * .58, e + (w - e) * .78, (0, 0, 1), .44, .46, ((110, 40, 60), BONE[1], (150, 60, 74), BONE[1], BONE[0], BONE[2]), ((0, -.05), (0, .08), (.2, .08), (.8, .08), (1, .08), (1, -.05))))
    for part, (s, e, w), r in (("ArmL", STAR, .56), ("ArmR", LANCE, .46)):
        q = X.unit(X.unit(e - s) - X.unit(w - e))
        put(part, X.stud(e + q * r * 1.06, q, .17, (BONE[2], BONE[1], BONE[0]), 6))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
