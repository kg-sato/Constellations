"""VoidKitsune, version B "all blocks": a tall slender fox with a face of white porcelain. The mask is one clean form with a rim of gold, violet strokes on brow and cheeks; behind it lies
the dark. Ears like blades, a deep ruff of long white locks, black stockings, one paw raised. Nine tails stand behind it like a wheel: each one closed body with a few broad
locks on it, white at the root and violet at the end, with a flame of foxfire on its tip. Finely cut are only its things: the rope with the bell and its tassels, the plate on its brow, the
earrings, the cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/VoidKitsune.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "VoidKitsune", "slit", 1.0, 1.0, 4.4, .09
FACE = 5.0
CLOSE = [("ShinFR", 3.4, 14, -40), ("Neck", 5.4, 10, 75), ("Tail2L", 6.0, 12, 160)]
POSE = {"LegFL": (-20, 0, 0), "ShinFL": (30, 0, 0), "LegFR": (24, 0, 0), "LegHL": (24, 0, 0), "LegHR": (-24, 0, 0), "ShinHR": (18, 0, 0), "Neck": (6, 0, 12), "Head": (6, 0, 14), "Jaw": (-12, 0, 0),
        "Tail2L": (0, 14, 0), "Tail3R": (0, -14, 0)}
SHADE = .75
FUR = K.fur((246, 242, 255), (222, 212, 248), (168, 150, 222), (110, 90, 180))
LIGHT, COAT, LOW = FUR(.45), FUR(.10), FUR(-.26)
PORCELAIN = K.fur((248, 247, 255), (230, 228, 248), (178, 170, 222), (124, 112, 190))
MASK, PALE = PORCELAIN(.12), PORCELAIN(.50)
VOID = [((74, 50, 138), (48, 32, 98), (30, 18, 64)), ((58, 38, 112), (38, 24, 80), (24, 14, 52))]
VIOLET = ((160, 100, 252), (128, 68, 238), (88, 40, 176))
LILAC = ((206, 176, 252), (180, 142, 246), (134, 98, 206))
DEEP = ((110, 58, 206), (80, 38, 166), (52, 22, 118))
PIT = ((26, 14, 54), (18, 10, 40), (12, 6, 28))
GLOW = ((132, 72, 255),) * 3
FLAME = [DEEP, VIOLET, VIOLET, LILAC]
CLAW = ((255, 236, 156), (246, 196, 78), (190, 130, 44))
METAL = ((168, 98, 26), (246, 178, 48), (255, 226, 126))
T = dict(light=PALE, coat=MASK, nose=VOID[0], pit=PIT, gum=((116, 40, 156), (90, 28, 126), (60, 18, 90)), tongue=GLOW, tooth=((255, 253, 246), (250, 246, 236), (208, 202, 216)), glow=True)
LEG = .92
LEGS = {"FL": ((.62, -1.35, 3.10), (.76, -2.10, 2.55), (.74, -2.50, 1.75), (.74, -2.86)), "FR": ((-.62, -1.35, 3.10), (-.74, -1.10, 1.90), (-.72, -1.42, .90), (-.74, -1.66)),
        "HL": ((.60, 1.35, 3.20), (.88, .78, 2.00), (.84, 1.92, 1.20), (.88, 1.62)), "HR": ((-.60, 1.35, 3.20), (-.88, 1.05, 2.00), (-.84, 2.26, 1.20), (-.88, 2.00))}
LIFT, DIP = 1.18, 38                                        # the raised paw: how high, how many degrees it hangs down
ROPE, AXIS = A((0, -2.02, 4.62)), X.unit((0, -.42, 1))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Foxfire")):            # the foxfires that fly beside it stay
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.34, 5.98), 1.46, (0, -.22, -.20), 25, (.385, -.76, .25), (.53, -.84, .12), DEEP[1], (13, 0, 0))


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "snout", w=.88, high=1.0, long=1.04, snout=[VOID[1], MASK, MASK, MASK, MASK, MASK])
    U.eyes(h, MASK, VIOLET, VOID[1], PIT, s=.74, slant=-20)
    U.brow(h, PALE, ((.02, -1.06, .32), (.18, -.86, .43), (.44, -.52, .585), (.74, -.06, .74)), .120, .085, ends=(.38, 1, .95, .30))
    h.tube([(.0, .03, .672), (.212, .03, .672), (.385, .03, .515), (.452, .03, .27), (.520, .03, .222), (.622, .03, .095), (.622, .03, -.28), (.510, .03, -.415), (.300, .03, -.440)], [(.045, .055)] * 8 + [(.026, .04)], (0, -1, .2), CLAW, twin=True, n=4)      # the rim of the mask
    # paint on the porcelain: three strokes a cheek, the middle one of gold; two down the nose
    for i, z in enumerate((.055, -.075, -.205)):
        U.stroke(h, [(.375, -.70 + .02 * i, z - .05), (.500, -.44, z), (.575, -.16 - .03 * i, z + .035)], .034, (1, -.45, .10), CLAW if i == 1 else VIOLET, True)
    U.stroke(h, [(.085, -.92, .385), (.100, -1.06, .345), (.088, -1.20, .305)], .028, (.2, -.2, 1), VIOLET, True)
    # locks that stand out behind the mask
    for p, d, long, w in (((.44, .10, .02), (.62, 1, .06), 1.15, .22), ((.40, .12, -.24), (.50, 1, -.34), 1.10, .20), ((.30, .24, .40), (.36, 1, .22), 1.15, .22)):
        p, d = A(p), X.unit(d)
        h.lock([p, p + d * long * .4 + (.05, 0, .02), p + d * long * .74 + (.06, 0, .0), p + d * long], (1, -.3, .3), w, .10, (COAT, LIGHT, LIGHT), slim=(1, .86, .42), twin=True)
    ear = lambda q: A((.36, .14, .46)) * (1 - q) + A((.86, .18, 2.12)) * q                                       # noqa: E731
    U.ear_point(h, ("EarL", "EarR"), ear(0), ear(1), (.22, -.96, .10), ([COAT, COAT, COAT, VOID[0]], VIOLET), w=.25)


def neck(clay):
    """a ruff of long locks that hang down over each other, three rounds"""
    clay.tube("Neck", [(0, -1.40, 3.70), (0, -1.70, 4.40), (0, -1.92, 5.10), (0, -1.96, 5.70), (0, -2.02, 6.16)], [(.80, .82), (.96, .92), (.84, .80), (.66, .60), (.44, .40)], (0, -1, 0), COAT)
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    hang = ((.42, 0, .38), (.10, 0, .34), (-.16, 0, .28))
    for (y, z), rx, rz, n, turn, long, w in (((-1.66, 4.42), .92, .86, 10, 18, 1.45, .36), ((-1.90, 5.02), .82, .76, 10, 0, 1.55, .35), ((-1.96, 5.68), .62, .54, 9, 20, 1.50, .32)):
        clay.strands("Neck", (0, y, z), rx, rz, ring(n, turn), long, w, ((COAT, LIGHT, LIGHT), (COAT, COAT, LIGHT)), back=(0, .16, -1), curl=hang, thick=.085)


def body(clay):
    top = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    if getattr(K, "VOXEL", 0):                          # in the look of the game: one clean closed trunk with its neck, its rows stand in _bare_dogs.py
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, COAT)
    else:
        U.trunk(clay, ((-1.70, 3.34, .74, .74, .30, 0, top), (-1.24, 3.24, .92, .92, .32, 0, top), (-.62, 3.24, .94, .90, .33, 2, top), (.02, 3.36, .81, .72, .33, 6, top), (.64, 3.45, .72, .60, .32, 3, top),
                       (1.24, 3.48, .76, .61, .32, 0, top), (1.80, 3.47, .66, .56, .28, -4, top)))
        U.muscle(clay, "Body", [(.42, -1.60, 3.62), (.62, -1.10, 3.78), (.60, -.50, 3.68), (.50, .02, 3.56)], .30, .18, (.7, 0, 1), LIGHT)
    clay.strands("Body", (0, -1.66, 2.86), .60, .46, (124, 152, 180, 208, 236), .95, .24, ((LIGHT,),), back=(0, .24, -1), curl=((.16, 0, .40), (.02, 0, .34), (-.14, 0, .26)), thick=.06)
    for s in (1, -1):                                       # three strokes of foxfire on the flank
        for y, z, q in ((-.12, 3.66, 1.0), (.36, 3.66, .84), (.82, 3.66, .68)):
            p = [clay.hit("Body", (0, y + a * q, z + c * q), (s, 0, 0)) + (.008 * s, 0, 0) for a, c in ((-.10, -.30), (.02, .0), (.14, .28))]
            clay.tube("BodyGlow", p, [(.02, .04), (.070 * q, .045), (.02, .04)], (s, 0, .1), GLOW, n=4)


def tails(clay):
    """nine closed tails in a wheel, pairs with one name; on each a few broad locks, a flame at its end"""
    root = A((0, 1.95, 3.62))
    skin = [COAT, LIGHT, COAT, LILAC, VIOLET, DEEP]
    for i in range(9):
        q = i - 4
        name = "Tail" if q == 0 else "Tail%d%s" % (abs(q), "L" if q > 0 else "R")
        a = np.radians(q * 20.5)
        d, side = A((np.sin(a), 0, np.cos(a))), A((np.cos(a), 0, -np.sin(a))) * (1 if q >= 0 else -1)
        long, back = (6.3, 6.0, 5.9, 5.5, 5.0)[abs(q)], .35 * (i % 2)
        o = root + (.13 * q, -.05 * abs(q), -.12 * abs(q))
        line = F.curve([o, o + d * long * .20 + (0, .55 + back, -.15), o + d * long * .45 + side * .32 + (0, .95 + back * 1.6, 0), o + d * long * .72 - side * .10 + (0, .85 + back * 1.6, 0), o + d * long * .90 - side * .25 + (0, .45 + back * 1.4, 0)], 6)
        fat = (.62 - .03 * abs(q)) * A((.24, .62, .92, 1.0, .80, .50, .26))
        clay.tube(name, line, [(w, w * .84) for w in fat], (0, -1, 0), skin)
        for k, n, l, tones in ((1, 5, .30, (COAT, LIGHT, LIGHT)), (3, 5, .32, (LIGHT, LILAC, VIOLET))):         # locks that lie along it, their tips free
            w = X.unit(A(line[k + 1]) - A(line[k]))
            clay.strands(name, line[k], fat[k] * .92, fat[k] * .80, np.arange(n) * 72 + 36 * (k > 1), long * l, .27, (tones,), back=w + (0, .001, 0), curl=((.34, 0, .40), (.10, 0, .34), (-.06, 0, .26)), thick=.07, slim=(1, .84, .42))
        e, w = A(line[-1]), X.unit(A(line[-1]) - A(line[-2]))
        at = lambda t, x=0.0: e + w * t + side * x                                                              # noqa: E731, B023
        clay.tube(name, [at(-.40), at(.05, .05), at(.55, .02), at(1.05, -.06), at(1.42, .05)], [(.20, .16), (.43, .33), (.39, .30), (.19, .15), (.035, .03)], (0, -1, 0), FLAME)
        clay.tube(name + "Glow", [at(-.10, .02) + (0, -.17, 0), at(.24, .04) + (0, -.25, 0), at(.62, .0) + (0, -.23, 0), at(1.0, -.05) + (0, -.12, 0)], [(.10, .10), (.24, .13), (.18, .12), (.03, .05)], (0, -1, 0), GLOW)


def legs(clay):
    fur = (LIGHT, COAT, COAT, VOID[0], VOID)
    paw = dict(wide=.40, long=.98, high=.92, hook=1.9)
    U.legs(clay, {t: p for t, p in LEGS.items() if t != "FL"}, fur, LEG, CLAW, None, hind=.90, toes=(-.30, -.10, .10, .30), w=.092, **paw)
    h, k, w, (x, y) = LEGS["FL"]                            # the raised paw: made on the ground, then lifted and turned
    clay.leg("FL", h, k, w, (x, y), fur, s=LEG, tuft=False)
    clay.forms.pop()
    n, R, o, m = len(clay.all), K.turn((DIP, 0, 0)), A((x, y + .3, .3)), len(clay.__dict__.get("claws", ()))
    clay.paw("ShinFL", x, y, (-.30, -.10, .10, .30), .092, VOID[1], CLAW, None, **paw)
    for q in clay.all[n:]:
        q["c"], q["R"], q["bev"] = R @ (q["c"] - o) + o + (0, 0, LIFT), R @ q["R"], q["bev"] if q["k"] < n + 3 else 0
    for _, q in clay.__dict__.get("claws", [])[m:]:          # in the look of the game the claws are pieces of their own: they had stayed on the ground
        q["V"] = (q["V"] - o) @ R.T + o + (0, 0, LIFT)
    foot, k, w = R @ (A((x, y + .20, .34)) - o) + o + (0, 0, LIFT), A(k), A(w)
    clay.tube("ShinFL", [k - X.unit(w - k) * .16, k + (w - k) * .16, k + (w - k) * .60, w, foot], [(a * LEG, c * LEG) for a, c in ((.25, .22), (.31, .26), (.24, .21), (.25, .22), (.25, .23))], (1, 0, 0), [COAT, COAT, VOID[0], VOID[1]])


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    if not getattr(K, "VOXEL", 0):
        neck(clay)
    body(clay)
    tails(clay)
    legs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    h = b.head
    U.spark(b, h)
    # ---- a golden plate like a flame on the brow, a stone in it
    o, d = X.unit((0, -.62, .80)), X.unit((0, -.80, -.62))
    p = A((0, -.42, .628))
    put("Head", h.seat(X.plate(p - d * .30, o, d, .15, .66, METAL, .05, .22, ridge=False, rivets=False)))
    set_, stone = X.jewel(p + o * .06, o, .085, (170, 110, 255), "gold", 8, up=-d, long=1.5)
    put("Head", h.seat(set_))
    put("HeadGlow", h.seat(stone))
    for s, tag in ((1, "L"), (-1, "R")):
        put("Ear" + tag, G.place(G.earring(.30, gem=GLOW[0]), h.at((.735 * s, .15, 1.04)), (0, -1, 0)))
    # ---- a rope of two golden strands round the ruff, the bell with a tassel on both sides
    e1, e2 = A((1.0, 0, 0)), X.unit(np.cross(AXIS, (1, 0, 0)))
    m = 20
    for ph in (0, np.pi):
        a = np.arange(m) * 2 * np.pi / m
        k = a * 5 + ph
        path = [ROPE + (e1 * np.cos(q) * 1.24 + e2 * np.sin(q) * 1.20) * (1 + .09 * np.cos(w)) + AXIS * .11 * np.sin(w) for q, w in zip(a, k)]
        rows = []
        for i in range(m):
            t = X.unit(path[(i + 1) % m] - path[i - 1])
            x = X.unit(np.cross(t, AXIS))
            y = np.cross(x, t)
            rows.append([path[i] + x * .15 * u + y * .15 * v for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))])
        put("Neck", X.rings(rows, [METAL[1] if ph else METAL[2]], loop=True))
    front = ROPE - e2 * 1.40 if e2[1] > 0 else ROPE + e2 * 1.40
    cup, clap = X.bell(front + (0, -.10, -.10), .40, n=10)
    put("Bell", cup, clap)
    for x in (-.62, .62):
        put("Bell", G.place(G.tassel(.62, [(0, DEEP[1]), (.5, VIOLET[1]), (1, LILAC[0])]), ROPE + e1 * x * 1.2 + (front - ROPE) * .94, (0, -1, 0)))
    for tag in ("FR", "HL", "HR"):
        U.band(b, tag, LEGS[tag], .84 if tag[0] == "F" else .82, .13, LEG, U.rims(METAL, VOID[0]), U.RIMS)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
