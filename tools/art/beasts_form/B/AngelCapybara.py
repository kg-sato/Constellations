"""AngelCapybara, version B "all blocks": modelled from some hundred free blocks. The head is a deep blunt box that hardly tapers: a flat line from the nose to the crown,
nostrils high in front, eyes high and far back under a level brow, a split upper lip that hangs over a short jaw, heavy cheeks. A barrel on four pillars with shoulder blades,
elbows, haunches, hocks and webbed toes. Its feathers are flat bars in three rows with stepped golden ends. Finely cut are only its things: halo, laurel, shield, cloth, cuffs, plates.
    python tools/art/turn.py tools/art/beasts_form/B/AngelCapybara.py [grey out=<folder>] [pic=<jpg>]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE = "AngelCapybara", "round", 0, .95
SHADE = .72                                                 # how strong the baked shade is: many small forms make shade enough of their own
COAT = ((214, 160, 104), (184, 128, 78), (138, 92, 58))
BACK = ((226, 172, 112), (198, 142, 88), (150, 102, 64))
DEEP = ((176, 122, 76), (150, 101, 63), (110, 72, 48))
BELLY = ((222, 178, 128), (208, 162, 114), (170, 124, 84))
CREAM = ((250, 228, 194), (240, 212, 174), (204, 166, 130))
LIP = ((236, 204, 166), (222, 188, 150), (182, 142, 110))
SADDLE = ((160, 108, 74), (142, 93, 64), (104, 66, 50))         # the darker bridge of its nose
NOSE = ((122, 80, 68), (92, 58, 50), (62, 39, 37))
LINE = ((62, 36, 34), (52, 30, 30), (40, 24, 26))
SOLE = ((116, 80, 62), (92, 61, 49), (62, 41, 37))
CLAW = ((84, 62, 58), (58, 41, 41), (38, 27, 29))
INNER = ((212, 156, 130), (188, 130, 108), (152, 98, 84))
LIDS = ((190, 138, 90), (160, 110, 70), (120, 80, 54))
SNOW = ((248, 250, 255), (238, 243, 254), (208, 216, 240))
DOWN = ((240, 244, 255), (226, 233, 249), (196, 206, 234))
TIP = ((255, 226, 122), (255, 206, 74), (228, 160, 50))
WHITE, GOLD, PALE, LIGHT, IRIS = (255, 255, 255), (255, 200, 62), (255, 232, 138), (255, 226, 130), (94, 55, 30)
METAL = ((226, 150, 36), GOLD, PALE)
HEAD, NOD = (0, -2.30, 4.30), (3, 0, 0)
SIGHT, EYES = X.unit((.80, -.59, .06)), A((1.00, -.72, .37))   # the way it looks, the place of the L eye in the head


def prepare(b, clay):
    from beasts import _hair as W
    parts = b.pet.parts
    rec, old = [], W.sweep

    def note(path, out, wide, high, *a, **k):
        rec.append((A(path[0], float), A(path[-1], float), X.unit(np.mean(out, 0)), float(wide)))
        return F.Skin([], [])
    W.sweep = note                                          # where the carved wing has its feathers: seventeen places with four feathers each
    w = W.wing((1.0, -.35, 3.95), 5.6, [(0, WHITE), (1, WHITE)], [(0, WHITE), (1, WHITE)], fold=.14, lift=44, pitch=46, size=2, chord=1.08)
    W.sweep = old
    b.wing = [[rec[i] for i in range(k, len(rec), 4)] for k in range(4)], w["elbow"], w["wrist"], w["tip"]
    X.drop(b, "Body", lambda mid, col: not (mid[1] > 1.2 and mid[0] > 1.4 or abs(mid[0]) > 1.3 and abs(mid[1] - .18) < .2 and mid[2] < 2.6))       # satchel and tassels stay
    for n, p in parts.items():
        if n in ("Halo", "HaloGlow", "BodyGlow", "WingLGlow", "WingRGlow") or n.startswith(("Bird", "Lid")):
            continue
        empty(p, n == "Body")
    b.part("HeadGlow", "Head", "glow", None, None, IRIS)
    b.head = Frame(clay, "Head", HEAD, NOD)
    for s, tag in ((1, "L"), (-1, "R")):
        p = parts["Lid" + tag]
        n, mid = (b.head.R @ SIGHT) * (s, 1, 1), b.head.at(EYES) * (s, 1, 1)
        r = X.unit(np.cross((0, 0, 1.0), n))
        ring = [mid + r * math.cos(t) * .27 + np.cross(n, r) * math.sin(t) * .20 for t in np.arange(10) * math.pi / 5]
        empty(p)
        b.put("Lid" + tag, F.Skin([A(ring)], [A(LIDS[1], float)]), studs=False)
        p.offs, p.way, p.pivot = [tuple(n)] * len(p.verts), (n, mid), None


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    # masses: skull, the long deep muzzle in two steps, jaw
    one((0, -.08, .02), (.92, .78, .60))
    one((0, -.02, .63), (.68, .68, .11), (-2, 0, 0), BACK)
    one((0, -1.08, -.10), (.78, .50, .58))
    one((0, -1.74, .14), (.66, .46, .27))
    one((0, -.95, -.74), (.58, .72, .12), (5, 0, 0), DEEP)
    # the flat line from the nose to the crown, broken towards the sides
    one((0, -.98, .55), (.50, .62, .10), (4, 0, 0), BACK)
    one((0, -1.62, .47), (.42, .52, .09), (7, 0, 0), SADDLE)
    two((.72, -.02, .55), (.20, .62, .13), (0, 34, 0), BACK)
    two((.58, -1.02, .44), (.19, .56, .12), (4, 34, -5))
    two((.50, -1.64, .33), (.16, .46, .11), (7, 36, -7), SADDLE)
    one((0, -.52, .72), (.44, .16, .07), (10, 0, 0), BACK)
    # the nose: one broad flat pad of leather that wraps over the edge of the muzzle, two small notches in it, far apart, each under the ledge
    one((0, -2.16, .21), (.47, .13, .20), (0, 0, 0), NOSE)
    one((0, -2.08, .43), (.40, .23, .065), (9, 0, 0), NOSE)
    one((0, -2.245, .345), (.45, .12, .080), (5, 0, 0), NOSE)
    one((0, -2.26, .17), (.25, .11, .125), (0, 0, 0), NOSE)
    two((.455, -2.23, .18), (.062, .105, .155), (0, 0, 9), NOSE)
    one((0, -2.24, .045), (.42, .105, .055), (-6, 0, 0), NOSE)
    two((.33, -2.25, .19), (.10, .05, .10), (0, 0, 0), LINE, bev=0)
    one((0, -2.27, .0), (.07, .08, .07), (0, 45, 0), NOSE)
    # the mouth: a cream muzzle; the upper lip swells in two soft halves with a short cleft under the nose and steps up at the corners, the lower lip follows it,
    # and the thin line of the smile is the gap between them
    one((0, -1.70, -.26), (.69, .50, .22), (0, 0, 0), CREAM)
    two((.325, -1.99, -.250), (.305, .32, .200), (0, 0, 5), CREAM, bev=.080)
    two((.625, -1.86, -.215), (.13, .29, .175), (0, 0, 34), CREAM, bev=.050)
    two((.700, -1.42, -.23), (.050, .44, .170), (5, 0, -5), CREAM)
    one((0, -2.20, -.25), (.05, .05, .17), (0, 0, 0), LINE, bev=0)
    one((0, -1.72, -.48), (.46, .50, .07), (0, 0, 0), LINE, bev=0)
    one((0, -1.80, -.565), (.50, .44, .100), (0, 0, 0), LIP, bev=.030)
    two((.575, -1.78, -.500), (.15, .43, .100), (0, -26, 14), LIP, bev=.035)
    two((.665, -1.40, -.45), (.050, .43, .07), (5, -20, -5), LIP)
    one((0, -1.66, -.72), (.44, .44, .09), (-4, 0, 0), LIP)
    for x, z in ((.24, -.20), (.42, -.21), (.33, -.32)):    # where the whiskers sit
        two((x, -2.306 + .088 * (x - .325), z), (.020, .02, .020), (0, 45, 5), SADDLE, bev=0)
    two((.665, -1.80, .20), (.045, .28, .17), (6, 0, -3))   # the side of the muzzle: the wing of the nose, a hollow, the root of the cheek
    two((.60, -1.12, -.69), (.17, .46, .11), (9, 22, -5))
    two((.735, -.84, -.38), (.09, .12, .12), (28, 0, -8), BACK)
    # cheek bone from the muzzle to under the eye, the heavy muscle of the cheek, the corner of the jaw
    two((.86, -.98, .02), (.13, .62, .12), (9, 8, -8), BACK)
    two((.80, -1.02, -.24), (.08, .46, .18), (6, 0, -6))
    two((.95, -.24, -.24), (.18, .50, .34), (6, 0, 2), bev=.060)
    two((.86, -.34, -.57), (.22, .48, .13), (9, 26, 2), DEEP)
    two((.80, .22, -.48), (.24, .24, .20), (34, 0, 0), DEEP)
    two((.93, .22, .26), (.11, .50, .25), (0, 10, 2))
    one((0, .66, .20), (.72, .16, .40), (-10, 0, 0))
    two((.52, -.92, .45), (.23, .56, .11), (4, 22, -5), BACK)
    two((.66, -.50, .47), (.23, .30, .13), (4, 28, -4), BACK)
    hair = lambda p, out, flow, cols, rows, wide, long, tones, **k: clay.coat("Head", f.at(p), f.R @ A(out, float), f.R @ A(flow, float), cols, rows, wide, long, tones, **k)    # noqa: E731
    hair((1.13, -.26, -.20), (1, .02, .0), (0, 1, -.36), 4, 2, .17, .46, (BACK, COAT, DEEP))
    hair((.0, .12, .745), (0, 0, 1), (0, 1, -.02), 5, 1, .20, .50, (BACK,), twin=False, lift=5)
    # the eye in its socket: a facet of its own, eight blocks round the hollow, two lids; the brow is level and calm
    x = X.unit(np.cross((0, 0, 1.0), SIGHT))
    x = x if x[1] > 0 else -x                               # x to the back of the head, y into it, z up
    z = np.cross(x, -SIGHT)
    z = z if z[2] > 0 else -z
    e = Frame(clay, "Head", f.at(EYES), R=f.R @ np.stack([x, -SIGHT, z], 1), twin=True, tone=COAT)
    e.add((0, .17, .02), (.41, .14, .33), tone=COAT)
    e.add((0, .035, 0), (.31, .02, .23), tone=LINE, bev=0)
    e.add((.03, -.035, .305), (.31, .13, .065), (0, 2, 0), BACK)
    e.add((-.315, .01, .235), (.12, .10, .055), (0, -30, 0), BACK)
    e.add((.345, .01, .235), (.12, .10, .055), (0, 34, 0), BACK)
    e.add((.0, -.035, .172), (.29, .10, .060), (12, 2, 0), LIDS)
    e.add((.0, -.03, -.20), (.24, .085, .04), (-12, 0, 0), LIDS)
    e.add((.0, -.02, -.295), (.28, .12, .065), (0, -2, 0))
    e.add((-.32, .0, -.215), (.13, .11, .06), (0, 40, 0))
    e.add((.32, .0, -.215), (.13, .11, .06), (0, -40, 0))
    e.add((-.355, .015, .0), (.07, .10, .17), tone=COAT)
    e.add((.365, .015, .0), (.07, .11, .18), tone=COAT)
    # small round ears far back: a cup of eight blocks with a rim
    out = X.unit((.50, -.84, .18))
    x = X.unit(np.cross((0, 0, 1.0), out)) * -1
    g = Frame(clay, "EarL", (.92, -1.94, 5.07), R=np.stack([x, -out, X.unit(np.cross(x, -out))], 1), twin=True)
    if g.R[2, 2] < 0:
        g.R = g.R @ np.diag((1.0, 1, -1))
    g.add((0, .02, -.10), (.12, .09, .16), tone=COAT)
    g.add((0, .06, .13), (.20, .045, .19), tone=DEEP)
    g.add((0, .0, .33), (.15, .085, .05), tone=BACK)
    for q in (1, -1):
        g.add((.215 * q, .0, .13), (.05, .085, .15), tone=BACK if q > 0 else COAT)
        g.add((.175 * q, .0, .275), (.055, .08, .055), (0, 45, 0), BACK)
    g.add((0, .005, .12), (.16, .03, .15), tone=INNER)
    g.add((-.02, -.03, .02), (.10, .05, .05), (0, 20, 0), COAT)


def body(b, clay):
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, **k)                     # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    # the masses, inside: nothing of them shows but what lies between the hoops
    one((0, -.95, 2.96), (1.12, .95, .88), (0, 0, 0), DEEP)
    one((0, .75, 2.96), (1.24, 1.10, .92), (0, 0, 0), DEEP)
    one((0, 1.95, 2.80), (.92, .60, .76), (0, 0, 0), DEEP)
    one((0, -1.80, 3.66), (.74, .55, .60), (-26, 0, 0), DEEP)
    # the barrel: hoops of turned blocks, each a little wider or narrower than the last, light along the back, pale below
    round_ = (BACK, BACK, COAT, COAT, DEEP, BELLY)
    for y, z, rx, rz, long, tilt, under in ((-1.26, 2.94, 1.36, 1.13, .40, -3, ()), (-.56, 3.00, 1.53, 1.19, .42, 0, (0, 1, 2)), (.30, 2.98, 1.50, 1.17, .48, 0, (0, 1, 2)), (1.12, 2.96, 1.55, 1.19, .40, 0, ()),
                                            (1.78, 2.88, 1.43, 1.12, .34, -6, ())):
        clay.ring("Body", (0, y, z), rx, rz, long, round_, tilt, under=under)
    # neck: hoops that turn step by step from the line of the back to the line of the head, the nape a step higher
    for y, z, rx, rz, long, tilt in ((-1.66, 3.20, 1.22, 1.02, .30, -13), (-1.90, 3.52, 1.06, .89, .28, -23), (-2.10, 3.82, .93, .75, .26, -28)):
        clay.ring("Body", (0, y, z), rx, rz, long, (BACK, BACK, COAT, COAT, DEEP, DEEP), tilt)
    one((0, -1.66, 4.30), (.32, .50, .09), (-22, 0, 0), BACK)
    # chest: a full breast in front of the neck, the breast bone that carries the shield, a muscle on each side, the lower edge turned in
    one((0, -1.50, 2.58), (1.10, .56, .66))
    two((1.13, -1.62, 2.56), (.15, .38, .58), (0, 0, 15))
    one((0, -2.06, 2.56), (.42, .22, .58), (0, 0, 0), BACK)
    two((.62, -1.99, 2.46), (.42, .18, .44), (4, 0, 14))
    two((.60, -2.03, 2.98), (.44, .15, .12), (-6, -8, 13), BACK)
    one((0, -1.76, 1.98), (.74, .34, .13), (-24, 0, 0), DEEP)
    # the hind quarters: a croup that falls to the tail, two full round halves with a dark seam between them
    one((0, 2.16, 3.58), (.74, .46, .20), (-20, 0, 0), BACK, bev=.085)
    two((.88, 2.02, 3.32), (.34, .50, .20), (-13, 42, 0), BACK, bev=.070)
    one((0, 2.40, 3.17), (.54, .36, .26), (-31, 0, 0), BACK, bev=.085)
    one((0, 2.36, 2.60), (.24, .34, .64), (0, 0, 0), DEEP)
    two((.55, 2.40, 2.72), (.42, .40, .50), (-6, 0, -16), bev=.120)
    two((.56, 2.38, 2.22), (.37, .32, .22), (18, 0, -15), DEEP, bev=.060)
    two((1.12, 2.08, 2.90), (.24, .36, .56), (-6, 0, -26), bev=.070)
    # the fold before the thigh, the hair along the belly
    two((1.36, 1.16, 2.30), (.15, .20, .40), (-26, 0, 0), DEEP)
    for i in range(6):
        clay.hair("Body", (1.12, -.66 + .30 * i, 2.10), (.75, 0, -.65), (0, .75, -.7), .20, .38 + .06 * (i % 2), DEEP if i % 2 else COAT, 6)
    # hair in bunches where it is long: down the nape, on the breast beside the shield, over the croup, on the hind quarters
    clay.coat("Body", (0, -1.80, 4.41), (0, .42, 1), (0, 1, -.42), 4, 3, .19, .50, (BACK, COAT, COAT), twin=False)
    clay.coat("Body", (.69, -2.16, 2.34), (.24, -1, 0), (0, .16, -1), 3, 1, .20, .50, (COAT, BACK))
    clay.coat("Body", (0, 1.70, 4.03), (0, .20, 1), (0, 1, -.30), 5, 2, .20, .52, (BACK, COAT), twin=False)
    clay.coat("Body", (.66, 2.76, 2.50), (.28, 1, 0), (0, .06, -1), 3, 1, .20, .46, (COAT, BACK))
    clay.add("Tail", (0, 2.86, 2.84), (.19, .20, .17), (-32, 0, 0), COAT)
    clay.add("Tail", (0, 3.02, 2.66), (.13, .13, .13), (-52, 0, 0), DEEP)
    clay.add("Tail", (0, 3.02, 2.80), (.09, .16, .045), (-44, 0, 0), BACK)


def legs(b, clay):
    # ---- in front: shoulder blade, its cap, the point of the shoulder, upper arm, elbow
    far = lambda p, dy: (0, dy if p == "Shin" else dy * .35, 0)                                                 # noqa: E731
    fore = lambda p, c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add(p + "FL", c, h, rot, tone, twin=True, shift=far(p, .24), **k)      # noqa: E731
    hind = lambda p, c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add(p + "HL", c, h, rot, tone, twin=True, shift=far(p, -.19), **k)     # noqa: E731
    fore("Leg", (1.29, -1.27, 3.02), (.25, .40, .62), (-6, 0, 0), bev=.080)
    fore("Leg", (1.42, -1.22, 2.68), (.18, .38, .44), (-8, 0, 0), BACK, bev=.060)
    fore("Leg", (1.20, -1.62, 2.52), (.34, .24, .30), (14, 0, 10))
    fore("Leg", (1.16, -1.30, 2.12), (.50, .49, .48), (7, 0, 0))
    fore("Leg", (1.55, -1.22, 1.84), (.10, .35, .30), (10, 0, 0), BACK, bev=.040)
    fore("Leg", (1.20, -1.70, 2.02), (.31, .09, .30), (8, 0, 0), BACK)
    fore("Leg", (1.20, -.92, 1.74), (.29, .17, .20), (40, 0, 0), DEEP)
    for i in range(2):
        fore("Leg", (1.32 - .24 * i, -.76, 1.62), (.10, .06, .19), (24, 0, 0), COAT)
    fore("Shin", (1.14, -1.36, 1.46), (.46, .44, .31), (6, 0, 0))
    fore("Shin", (1.14, -1.42, 1.02), (.40, .40, .40), (3, 0, 0))
    fore("Shin", (1.15, -1.46, .60), (.36, .35, .16), (0, 0, 0), DEEP)
    # ---- behind: haunch with its cap, thigh, knee, calf, hock, the long middle foot
    hind("Leg", (1.04, 1.72, 2.72), (.42, .72, .66), (-10, 0, 0))
    hind("Leg", (1.45, 1.66, 2.46), (.14, .52, .48), (4, -4, 0), BACK, bev=.060)
    hind("Leg", (1.16, 1.46, 2.10), (.42, .54, .46), (18, 0, 0))
    hind("Leg", (1.52, 1.40, 1.78), (.09, .36, .28), (14, 0, 0), BACK, bev=.040)
    hind("Leg", (1.18, 1.08, 1.68), (.33, .20, .24), (24, 0, 0), BACK)
    hind("Leg", (.96, 2.36, 2.40), (.36, .22, .46), (12, 0, 0), DEEP)
    for i in range(3):
        hind("Leg", (1.40 - .26 * i, 2.40, 2.02 - .05 * i), (.11, .055, .22), (16, 0, 0), COAT if i % 2 else DEEP)
    hind("Shin", (1.13, 1.58, 1.34), (.42, .46, .34), (-18, 0, 0))
    hind("Shin", (1.12, 1.94, .98), (.36, .26, .24), (-18, 0, 0))
    hind("Shin", (1.12, 2.14, 1.06), (.15, .08, .12), (-18, 0, 0), DEEP)
    hind("Shin", (1.13, 1.82, .70), (.38, .35, .30), (8, 0, 0), DEEP)
    for tag, sg, far_ in (("L", 1, 0), ("R", -1, 1)):         # haunch: the hair of its hind edge
        clay.coat("LegH" + tag, (1.58 * sg, 1.84 - .07 * far_, 2.66), (sg, 0, 0), (0, .72, -.75), 4, 2, .17, .46, (BACK, COAT, DEEP), twin=False)
    # ---- paws: the back of the hand, knuckles, toes in two steps, webs between them, claws in their beds, a pad behind
    for put, y, xs, w, name in ((fore, -1.62, (-.33, -.11, .11, .33), .098, "fore"), (hind, 1.60, (-.27, 0, .27), .125, "hind")):
        put("Shin", (1.15, y, .33), (.41, .42, .16), (7, 0, 0), SOLE)
        put("Shin", (1.15, y - .20, .45), (.35, .20, .08), (15, 0, 0), SOLE)
        put("Shin", (1.15, y + .36, .13), (.30, .17, .125), (0, 0, 0), SOLE)
        for i, x in enumerate(xs):
            yaw = 34 * x
            d = A((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
            r = A((1.15 + x, y - .30, 0))
            put("Shin", r + d * .16 + (0, 0, .235), (w, .22, .12), (12, 0, yaw), SOLE)
            put("Shin", r + d * .36 + (0, 0, .30), (w * .92, .09, .05), (16, 0, yaw), SOLE)
            put("Shin", r + d * .42 + (0, 0, .13), (w * .94, .13, .115), (0, 0, yaw), SOLE)
            put("Shin", r + d * .56 + (0, 0, .13), (w * .56, .09, .055), (10, 0, yaw), CLAW)
            put("Shin", r + d * .66 + (0, 0, .085), (w * .36, .055, .035), (24, 0, yaw), CLAW, bev=0)
            if i:
                put("Shin", (1.15 + (x + xs[i - 1]) / 2, y - .48, .12), (.05, .17, .05), (6, 0, 34 * (x + xs[i - 1]) / 2), LINE, bev=0)


def wings(b, clay):
    rows, elbow, wrist, tip = b.wing
    root = A((1.0, -.35, 3.95))

    def quill(row, u, k=1.0):
        """the feather at place u (0 = the outermost) of a row, between the seventeen of the carved wing"""
        i = min(int(u), 15)
        t = u - i
        a, z = rows[row][i], rows[row][i + 1]
        p, q, o = (a[j] * (1 - t) + z[j] * t for j in range(3))
        return p, q, X.unit(o), (a[3] * (1 - t) + z[3] * t) * k

    def bar(p, q, o, a, z, wide, thick, tone, lift=0.0, bev=0):
        d = X.unit(q - p)
        up = X.unit(o - d * (o @ d))
        side = np.cross(d, up)
        long = np.linalg.norm(q - p)
        clay.add("WingL", p + (q - p) * (a + z) / 2 + up * lift, (wide, long * (z - a) / 2, thick), tone=tone, twin=True, bev=bev, R=np.stack([side, d, up], 1))
    # three rows of flat bars, each with stepped ends; a shaft on the long ones
    n = 11
    for i in range(n):
        p, q, o, w = quill(0, 16 * i / (n - 1), 1.40)
        e = .012 * (i % 2)
        bar(p, q, o, .0, .74, w, .045, SNOW, e)
        bar(p, q, o, .70, .89, w * .86, .040, TIP, e)
        bar(p, q, o, .86, 1.0, w * .52, .034, TIP, e)
        bar(p, q, o, .30, .80, .030, .060, DOWN, e)
    for row, n, k, thick in ((1, 10, 1.42, .042), (2, 9, 1.55, .042), (3, 8, 1.55, .05)):
        for i in range(n):
            p, q, o, w = quill(row, 16 * (i + .25) / (n - .5), k)
            tone = DOWN if (i + row) % 2 else SNOW
            bar(p, q, o, .0, .80, w, thick, tone, .010 * (i % 2))
            bar(p, q, o, .76, 1.0, w * .66, thick * .86, tone, .010 * (i % 2))
    # small coverts on the front of the arm: they hide where the long feathers meet
    n = 12
    for i in range(n):
        t = i / (n - 1) * 2.55
        a, z = ((root, elbow), (elbow, wrist), (wrist, tip))[min(int(t), 2)]
        p = a + (z - a) * (t - min(int(t), 2))
        q0, q1, o, _ = quill(0, 16 * (1 - i / (n - 1)))
        d = X.unit(q1 - q0)
        bar(p + o * -.02, p + d * (1.10 - .03 * i), o * -1, 0, .72, .20 - .005 * i, .035, SNOW if i % 2 else DOWN, .15 + .012 * (i % 2))
        bar(p + o * -.02, p + d * (1.10 - .03 * i), o * -1, .68, 1.0, .13 - .004 * i, .030, SNOW if i % 2 else DOWN, .15 + .012 * (i % 2))
    # the arm: a beam for each bone, a block over each joint
    for a, z, r in ((root - (.18, .02, .10), elbow, .24), (elbow, wrist, .19), (wrist, wrist * .55 + tip * .45, .13)):
        d = X.unit(z - a)
        s = X.unit(np.cross(d, (0, 1.0, 0)))
        clay.add("WingL", (a + z) / 2, (r, np.linalg.norm(z - a) / 2, r * .85), tone=DOWN, twin=True, R=np.stack([s, d, np.cross(s, d)], 1))
    for p, r in ((root, .33), (elbow, .25), (wrist, .21)):
        clay.add("WingL", p, (r, r * .9, r), (20, 45, 10), SNOW, twin=True)


def sculpt(b, clay):
    empty(b.pet.parts["Head"])                              # the round rims that the step gives every eye: here blocks hold it
    empty(b.pet.parts["HeadGlow"])
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    parts, f = b.pet.parts, b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    seat = lambda s: F.Skin([(np.asarray(q) @ f.R.T + f.o).view(X.Kept) for q in s.q], list(s.c))               # noqa: E731
    # ---- a large calm pupil with a clear point of light in each eye
    for s, tag in ((1, "L"), (-1, "R")):
        n, o = X.unit(parts["Lid" + tag].offs[0]), f.at(EYES) * (s, 1, 1)
        r = X.unit(np.cross((0, 0, 1.0), n))
        u = np.cross(n, r)
        put("Eye" + tag, X.rings([X.ring_of(10, o + n * d, r, u, w) for d, w in ((.040, .128), (.064, .118))], [(24, 16, 26)]))
        put("Eye" + tag, X.rings([X.ring_of(6, o + r * .040 + u * .050 + n * d, r, u, .040) for d in (.05, .074)], [WHITE]))
    # ---- the halo: a ring of gold round a ring of light, eight rays
    for n in ("Halo", "HaloGlow"):
        empty(parts[n])
    o = A(b.emit["Halo"], float)
    turnd = lambda sec, m=18: [[o + (math.sin(g) * r, -math.cos(g) * r, h) for r, h in sec] for g in np.arange(m) * 2 * math.pi / m]      # noqa: E731
    put("Halo", X.rings(turnd(((1.0, -.07), (1.09, -.12), (1.18, -.06), (1.18, .06), (1.09, .12), (1.0, .07))), [GOLD], loop=True))
    put("HaloGlow", X.rings(turnd(((.86, -.045), (1.02, -.05), (1.02, .05), (.86, .045))), [LIGHT], loop=True))
    for i in range(8):
        d = A((math.sin(i * math.pi / 4), -math.cos(i * math.pi / 4), 0))
        t = A((d[1], -d[0], 0))
        put("Halo", X.rings([[o + d * r + t * w * e + (0, 0, w * .7 * g) for e, g in ((1, 0), (0, 1), (-1, 0), (0, -1))] for r, w in ((1.12, .12), (1.62 if i % 2 == 0 else 1.44, .012))], [PALE]))
    # ---- the laurel: a wreath of ridged leaves in two rows that lies inside the ears and meets at a stone over the brow
    ring = lambda a, k=1.0: A((math.sin(a) * .74 * k, -.14 - math.cos(a) * .60 * k, 0))                         # noqa: E731
    put("Head", seat(X.rings([[ring(2 * math.pi * i / 14, k) + (0, 0, h) for k, h in ((.90, .70), (1.0, .70), (1.0, .86), (.90, .86))] for i in range(14)], [METAL[1]], loop=True)))
    for s in (1, -1):
        for i in range(7):
            a = math.radians(166 - 23.5 * i)
            o, q = ring(a * s), ring((a - .26) * s)
            way, out = X.unit(q - o), X.unit(A((o[0], o[1] + .14, 0)))
            for up, lift, long, wide in ((.62, .10, .46, .125), (-.22, .02, .42, .115)):
                put("Head", seat(K.leaf(o + out * (.03 + .02 * (up < 0)) + (0, 0, .76 + lift), out + (0, 0, .30), way + out * .16 + (0, 0, up), long, wide, .075, METAL)))
    put("Head", seat(K.stone(ring(0) + (0, -.05, .80), (0, -1, .15), .12, LIGHT, METAL)))
    # ---- the white cloth with its gold border and the star, the strap of the satchel
    cloth, side = K.drape(clay.edges("Body", -.84, 1.34), -.80, 1.35, 2.86, 2.34, .07, WHITE, GOLD)
    strap, _ = K.drape(clay.edges("Body", 1.60, 1.80), 1.58, 1.82, 2.95, 2.95, .05, (112, 66, 52))
    put("Body", cloth, strap)
    for s in (1, -1):
        put("Body", F.Skin([np.asarray(q).view(X.Kept) for q in F.bare([F.gem((s * (side + .07), -.02, 3.02), (s, 0, 0), 4, .44, .14, .07)]).q], [A(GOLD, float)] * 16))
    for own, x in ((lambda mid, col: mid[0] > 1.3 and mid[1] > 1.2 and mid[2] < 3.6, 1.60), (lambda mid, col: mid[0] > 1.2 and abs(mid[1] - .18) < .2 and mid[2] < 2.6, side + .03), (lambda mid, col: mid[0] < -1.2 and abs(mid[1] - .18) < .2 and mid[2] < 2.6, side + .03)):
        q = A(X.points(b, "Body", own))
        X.shift(b, "Body", own, (np.sign(q[0, 0]) * (x - np.abs(q[:, 0]).min()), 0, 0))
    # ---- the shield with the star, on the breast bone
    y = min(clay.hit("Body", (x, 0, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (2.0, 2.5, 3.0))
    put("Body", X.plate((0, y - .09, 3.16), (0, -1, .02), (0, 0, -1), .60, 1.26, METAL, .11, .24, False))
    own = lambda mid, col: mid[1] < -2.0                                                                        # noqa: E731
    X.shift(b, "BodyGlow", own, (0, y - .16 - max(q[1] for q in X.points(b, "BodyGlow", own)), -.10))
    # ---- a cuff on each wrist with a small wing, a stone on the front ones; plates on the shoulder, held by a strap
    for tag, x, y, z, w, d in (("FL", 1.14, -1.42, 1.02, .40, .40), ("FR", -1.14, -1.18, 1.02, .40, .40), ("HL", 1.13, 1.82, .74, .38, .35), ("HR", -1.13, 1.63, .74, .38, .35)):
        s = 1 if tag[1] == "L" else -1
        ro = lambda h, g: X.square(A((x, y, z + h)), *np.eye(3)[:2], w + g, d + g, .12)                         # noqa: E731, B023
        put("Shin" + tag, X.rings([ro(-.19, -.05), ro(-.19, .05), ro(-.11, .10), ro(.11, .10), ro(.19, .05), ro(.19, -.05)], [METAL[0], GOLD, GOLD, PALE, GOLD, GOLD], loop=True))
        for i, (long, h) in enumerate(((.60, .17), (.48, .04), (.36, -.09))):
            put("Shin" + tag, K.blade((x + (w + .12) * s, y - .05, z + h), (.16 * s, 1, .62 - .24 * i), (s, 0, .1), long, .11, (WHITE, WHITE)))
        if tag[0] == "F":
            put("Shin" + tag, K.stone((x, y - d - .10, z), (0, -1, 0), .14, LIGHT, METAL))
            yy = -1.30 if s > 0 else -1.22
            p = max((clay.hit("Leg" + tag, (0, yy + e, h), (s, 0, 0)) for e in (-.25, 0, .25) for h in (2.2, 2.6, 3.0)), key=lambda q: q[0] * s)
            X.LEAN[0] = 3
            put("Leg" + tag, X.lames((p[0] + .03 * s, yy, 3.08), (s, 0, .05), (0, 0, -1), .43, .66, 2, METAL, .08, .06))
            X.LEAN[0] = 0
            put("Leg" + tag, X.beam((p[0] + .02 * s, yy, 3.02), (p[0] - .13 * s, yy + .05, 3.56), (s, 0, .28), (0, 1, 0), .06, .34, (126, 76, 56)))
    # ---- plates of gold along the front edge of the wings, one over the next, each with a ridge
    rows, elbow, wrist, tip = b.wing
    root = A((1.0, -.35, 3.95))
    for a, z, n, wide in ((root, elbow, 3, .33), (elbow, wrist, 3, .28), (wrist, wrist * .55 + tip * .45, 2, .22)):
        d = X.unit(z - a)
        out = A((-.15, -1, .40))
        out = X.unit(out - d * (out @ d))
        for i in reversed(range(n)):
            q = K.leaf(a + (z - a) * (i - .02) / n + out * (.27 - .02 * i), out - d * .14, d, np.linalg.norm(z - a) / n * 1.34, wide * (1 - .05 * i), .13, METAL, ((0, .72), (.30, 1.0), (.68, .86), (1, .12)))
            put("WingL", q)
            put("WingR", X.mirror(q))


if __name__ == "__main__":
    me = sys.modules[__name__]
    K.run(PID, me)
    args = sys.argv[sys.argv.index("--") + 1:]
    pic = next((a[4:] for a in args if a.startswith("pic=")), None)
    if pic:
        grey = "grey" in args
        looks = [(0, 6), (38, 12), (90, 6), (180, 12), ("Head", 4.2, 4, 0), ("Head", 4.2, 8, 38)]
        extra = [("Head", 4.2, 4, 90), ("ShinFL", 4.4, 14, 40), ("Body", 6.0, 14, 150), ("Body", 5.0, 10, 55, (0, -1, 0)), ("Body", 5.0, 6, 180), ("WingL", 6.4, 8, 10)]
        K.sheet(K.shots(PID, F.OUT, looks + (extra if "more" in args else []), grey), pic)
