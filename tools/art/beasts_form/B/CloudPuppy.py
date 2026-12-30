"""CloudPuppy, version B "all blocks": a storm-blue mastiff, as broad as it is long. A short wide head with hanging lips, wrinkles over the brows and an underjaw that carries two
tusks; short hair, so broad smooth muscles. Its mane and its tail are heaps of cloud, bevelled like the clouds of the game, with small forks of lightning in them. Drops of
rain lie on flank and thigh. Finely cut are only its things: the bell on its chain and the strapped cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/CloudPuppy.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "CloudPuppy", "round", 1.0, 1.0, 2.8
FACE = 4.8
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.0, 14, 145), ("Tail", 4.4, 12, 60)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (10, 0, 22), "Jaw": (-10, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
FUR = K.fur((162, 204, 255), (100, 148, 232), (58, 90, 180), (34, 50, 118))
LIGHT, COAT, LOW = FUR(.45), FUR(.08), FUR(-.28)
MASK = [((104, 80, 104), (74, 54, 76), (48, 34, 52)), ((84, 62, 84), (58, 42, 60), (38, 26, 42)), ((62, 46, 64), (44, 32, 48), (28, 20, 32))]
CLOUD = ((240, 246, 255), (208, 224, 250), (142, 180, 238))
PALE = ((250, 252, 255), (228, 238, 253), (176, 204, 246))
BONE = ((255, 250, 236), (248, 238, 218), (206, 192, 184))
PIT = ((24, 18, 34), (18, 14, 28), (14, 10, 22))
BLAZE, RAIN = ((110, 226, 255),) * 3, ((246, 250, 255), (226, 238, 253), (180, 206, 244))
METAL, NIGHT = ((168, 98, 26), (246, 178, 48), (255, 226, 126)), ((22, 22, 48), (44, 46, 92), (90, 96, 160))
T = dict(light=MASK[0], coat=COAT, nose=((52, 42, 66), (34, 26, 46), (22, 16, 32)), pit=PIT, gum=((176, 52, 88), (142, 38, 74), (100, 26, 56)),
         tongue=((250, 118, 146), (232, 92, 124), (184, 62, 98)), tooth=BONE)
LEG = 1.34
LEGS = {"FL": ((1.02, -1.35, 2.65), (1.18, -1.30, 1.60), (1.20, -1.98, .80), (1.22, -2.40)), "FR": ((-1.02, -1.35, 2.65), (-1.18, -.92, 1.56), (-1.20, -1.06, .76), (-1.22, -1.30)),
        "HL": ((.78, 1.45, 2.6), (1.02, 1.02, 1.60), (1.0, 1.96, .94), (1.02, 1.76)), "HR": ((-.78, 1.45, 2.6), (-1.02, .84, 1.60), (-1.0, 1.60, .92), (-1.02, 1.36))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.50, 3.62), 1.38, (0, -.34, -.24), 19, (.485, -.70, .22), (.42, -.88, .12), MASK[1][1], (8, 0, 0), wide=.27, high=.15)


# a mastiff's head: a skull as broad as a block, a snout that is short, deep and square
ROWS = dict(skull=[(.44, -.20, .52, .54, .44, .14), (.10, -.30, .62, .66, .52, .17), (-.30, -.30, .60, .65, .47, .15), (-.58, -.22, .46, .52, .34, .12), (-.84, -.14, .36, .42, .28, .10), (-1.10, -.12, .31, .385, .25, .09), (-1.20, -.06, .27, .34, .21, .07)],
            cheek=[(-.80, (.16, .46), -.22, .0, .06), (-.46, (.16, .68), -.36, .10, .10), (-.04, (.16, .82), -.46, .13, .13), (.30, (.16, .70), -.38, .08, .11)],
            jaw=[(-.04, -.60, -.26, .50, .48, .10), (-.50, -.58, -.28, .46, .43, .09), (-.94, -.56, -.28, .39, .37, .08), (-1.20, -.54, -.24, .34, .32, .08), (-1.30, -.48, -.28, .27, .26, .05)],
            lip=[(-1.21, (.02, .30), -.20, .02, .06), (-1.04, (.02, .44), -.30, .04, .08), (-.78, (.10, .555), -.46, .00, .10), (-.50, (.14, .62), -.44, -.08, .09), (-.30, (.16, .60), -.36, -.14, .06)])
MOUTH = dict(nose=(-1.20, .165, .185, .110), ledge=(-1.12, .285, .165, .110), hole=(.100, -1.275, .165), split=(-1.215, -.03, .095), pad=None, palate=(-.80, -.205, .36, .36), floor=(-.74, -.262, .36, .46),
             up=((.30, -1.10, -.14), (.31, -1.17, -.50), .078), low=((.285, -1.17, -.26), (.345, -1.30, .30), .105), front=(-1.150, -.20), tongue=(.24, -.62, .36, -1.00, .13),
             rows=(((.36, -.94, -.26), (.44, -.62, -.34)), ((.375, -.86, -.235), (.41, -.56, -.235))))


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "snout", rows=ROWS, bite=MOUTH, teeth=3, snout=[COAT, COAT, COAT, MASK[0], MASK[0], MASK[1]])
    U.eyes(h, COAT, MASK[0], MASK[1], PIT, s=.72, fall=-14)
    U.gleam(h, BLAZE, .30)
    U.brow(h, LIGHT, ((.04, -.90, .40), (.24, -.82, .50), (.56, -.60, .60), (.84, -.24, .66)), .150, .100)
    h.tube([(-.30, -.36, .60), (0, -.42, .625), (.30, -.36, .60)], [(.05, .05), (.085, .06), (.05, .05)], (0, -.3, 1), LIGHT)      # a wrinkle over the brows
    U.ear_point(h, ("EarL", "EarR"), (.50, .12, .42), (.96, .46, 1.12), (.25, -.90, .30), (MASK[1], ((224, 146, 166), (200, 118, 140), (150, 80, 108))), w=.25)


def mane(clay):
    side = lambda i: (6 * (i % 3 - 1), -9 * (i % 2), 14 * (i % 3 - 1))                                           # noqa: E731
    big = [((0, -1.52, 4.66), (.66, .56, .52), (0, 0, 4)), ((0, -.62, 4.42), (.80, .70, .56), (0, 0, -3)), ((0, .24, 3.98), (.54, .52, .40), (0, 0, 5)), ((.16, -1.10, 5.08), (.40, .38, .34), (0, 0, 14))]
    flank = [((.78, -1.72, 4.42), (.54, .50, .50)), ((1.10, -.96, 4.08), (.62, .68, .60)), ((1.22, -1.86, 3.68), (.54, .54, .60)), ((1.46, -1.02, 3.30), (.48, .62, .58)), ((.78, -.06, 3.98), (.54, .56, .46)),
             ((1.14, -1.96, 2.88), (.52, .46, .54)), ((.62, -2.18, 2.40), (.54, .46, .50)), ((1.62, -1.62, 3.98), (.30, .32, .30)), ((1.52, -.36, 3.86), (.30, .34, .28))]
    U.cloud(clay, "Mane", big + [(c, s, side(i)) for i, (c, s) in enumerate(flank)] + [((0, -2.24, 2.12), (.48, .40, .46), (0, 0, 0))], CLOUD)
    # small puffs sit on the large ones: that is what makes a heap of a wall
    U.cloud(clay, "Mane", [((1.02, -1.36, 4.62), (.27, .28, .25), (0, 8, 20)), ((.46, -.30, 4.78), (.28, .32, .24), (0, -8, 12)), ((1.62, -.62, 3.62), (.24, .27, .26), (0, 0, -16)), ((1.66, -1.38, 3.10), (.24, .26, .28), (0, 6, 14)),
                           ((1.42, -2.16, 3.20), (.24, .22, .26), (0, 0, 24)), ((.98, -2.36, 2.52), (.24, .20, .24), (0, 10, 10)), ((.40, -2.52, 2.12), (.24, .18, .24), (0, 0, -12)), ((1.02, .34, 3.86), (.25, .26, .22), (0, 0, 18)),
                           ((.40, -1.86, 4.98), (.26, .24, .24), (0, 0, -20))], PALE)
    for s in (1, -1):
        m = lambda *p: A(p) * (s, 1, 1)                                                                          # noqa: E731, B023
        U.bolt(clay, "ManeGlow", m(1.60, -.92, 3.10), m(1.76, -.66, 1.66), (s, 0, 0), .115, BLAZE, 3, 46, 1)
        U.bolt(clay, "ManeGlow", m(1.40, -2.20, 2.90), m(1.36, -2.40, 1.74), (.5 * s, -1, 0), .090, BLAZE, 2, 40, 4)
        U.bolt(clay, "ManeGlow", m(1.14, .16, 3.66), m(1.12, .66, 2.30), (s, 0, 0), .090, BLAZE, 2, 44, 6)


def drop(clay, part, y, z, s, q):
    """a drop of rain that lies on the L or the R side of a part"""
    p = clay.hit(part, (0, y, z), (s, 0, 0))
    ring = lambda k, h: [p + (h * s, a * q * k, c * q * k) for a, c in ((0, .54), (.13, .16), (.20, -.08), (.12, -.27), (-.12, -.27), (-.20, -.08), (-.13, .16))]                 # noqa: E731
    clay.form(part, [ring(1, -.14), ring(1, .025), ring(.78, .055)], RAIN)


def body(clay):
    fur = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    if getattr(K, "VOXEL", 0):                          # in the look of the game: one clean closed trunk with its neck, its rows stand in _bare_dogs.py
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, COAT)
    else:
        U.trunk(clay, ((-1.72, 2.86, 1.06, .96, .36, 0, fur), (-1.02, 2.72, 1.28, 1.06, .37, 0, fur), (-.32, 2.72, 1.20, .98, .36, 3, fur), (.34, 2.80, 1.00, .80, .34, 5, fur),
                       (.96, 2.86, .90, .68, .34, 0, fur), (1.56, 2.82, .98, .74, .33, -2, fur), (2.02, 2.76, .72, .58, .24, -8, fur)))
        U.muscle(clay, "Body", [(.24, -1.92, 2.90), (.58, -1.98, 2.50), (.56, -1.80, 2.08), (.34, -1.50, 1.84)], .42, .20, (.25, -1, -.1), COAT)                         # breast, hind quarters
        U.muscle(clay, "Body", [(.66, .80, 3.14), (.74, 1.38, 3.24), (.64, 1.86, 3.12), (.40, 2.16, 2.82)], .36, .20, (.6, .1, 1), LIGHT)
    # ---- a tail of cloud that towers up
    U.cloud(clay, "Tail", [((0, 2.12, 3.10), (.46, .44, .40), (12, 0, 0)), ((.06, 2.62, 3.50), (.58, .52, .48), (8, 0, 14)), ((-.08, 3.06, 4.06), (.64, .56, .54), (4, 0, -12)), ((.10, 3.16, 4.74), (.56, .52, .50), (0, 0, 16)),
                           ((-.02, 2.96, 5.34), (.42, .40, .40), (-8, 0, -14))], CLOUD)
    U.cloud(clay, "Tail", [((.56, 3.10, 4.44), (.30, .30, .28), (0, 8, 20)), ((-.52, 3.02, 4.70), (.30, .30, .28), (0, 0, 24)), ((-.48, 2.94, 3.72), (.26, .28, .26), (0, 0, -18)), ((.42, 3.36, 3.80), (.24, .24, .24), (0, 0, 30)),
                           ((.24, 3.30, 5.12), (.24, .24, .22), (0, 0, 10))], PALE, twin=False)
    U.bolt(clay, "TailGlow", (.46, 3.34, 3.70), (.62, 3.52, 2.60), (.6, 1, 0), .095, BLAZE, 2, 44, 3)
    U.bolt(clay, "TailGlow", (-.54, 3.36, 4.20), (-.80, 3.54, 3.24), (-.6, 1, 0), .080, BLAZE, 2, 42, 8)


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    mane(clay)
    body(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, LOW, (MASK[1], MASK[1])), LEG, BONE, None, toes=(-.33, 0, .33), w=.155, wide=.53, long=1.05, high=1.20, hook=2.1)
    for s, tag in ((1, "HL"), (-1, "HR")) if not getattr(K, "VOXEL", 0) else ():         # in the look of the game the drops became grey crosses
        y, z = LEGS[tag][0][1], 2.42
        for dy, dz, q in ((-.18, .20, .84), (.22, -.04, .62), (-.08, -.40, .46)):
            drop(clay, "Leg" + tag, y + dy, z + dz, s, q)
        for y, z, q in ((.42, 2.86, .70), (.86, 3.06, .50)):
            drop(clay, "Body", y, z, s, q)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    cup, clap = X.bell((0, -2.86, 2.40), .42, n=10)
    put("Bell", cup)
    put("BellGlow", clap)
    set_, stone = X.jewel((0, -3.15, 2.11), (0, -1, .20), .10, BLAZE[0], "gold", 8)
    put("Bell", set_)
    put("BellGlow", stone)
    X.LEAN[0] = 2
    for s in (1, -1):
        p = clay.hit("Mane", (1.02 * s, 0, 2.86), (0, -1, 0))
        put("Mane", X.chain([p, (.66 * s, -2.78, 2.74), (.32 * s, -2.86, 2.60), (.05 * s, -2.86, 2.50)], .28, .19, .040, "gold"), X.stud(p, (.45 * s, -1, .1), .12, "gold", 8))
    X.LEAN[0] = 0
    for tag in ("FL", "FR"):
        c, d = U.band(b, tag, LEGS[tag], .60, .20, LEG, U.rims(METAL, (NIGHT[2], NIGHT[1], NIGHT[0])), U.RIMS)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        U.buckle(b, "Shin" + tag, c + n * (.295 * LEG + .06), n, -d, .17, METAL)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
