"""GoldenRobin, version B: the example for birds. An upright war hawk with a full breast. Trunk, thighs and shanks are single closed pieces, so are the skull and the beak with
its hook. Every feather is one closed piece too: three clear rows on a wing, two on the tail, a breastplate of gold with light between its rows, trousers, the back. Finely cut
are only its things: the shackles, the chain and the stone on its brow.
    python tools/art/turn.py tools/art/beasts_form/B/GoldenRobin.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "GoldenRobin", "round", .9, 1.0, 3.6
FACE = 4.2
CLOSE = [("LegL", 3.8, 12, 50), ("Body", 5.2, 10, 150), ("Body", 4.4, 6, 20), ("WingL", 6.0, 8, 10), ("Tail", 5.4, 30, 170)]
POSE = {"WingL": (0, -30, 0), "WingR": (0, 30, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Head": (10, 0, 24), "Tail": (12, 0, 0), "Jaw": (-8, 0, 0)}
SHADE = .75
RED = K.fur((250, 138, 46), (206, 74, 32), (146, 38, 32), (96, 22, 34))
GOLD = K.fur((255, 230, 118), (255, 186, 46), (228, 122, 28), (178, 72, 26))
PLUME, WARM, SHADY = RED(), RED(.45), RED(-.45)
BRIGHT, GILT, AMBER = GOLD(.45), GOLD(), GOLD(-.45)
DEEP = ((170, 46, 34), (132, 32, 34), (88, 20, 32))
IRON = ((104, 60, 66), (74, 38, 46), (44, 22, 32))
PIT = ((54, 22, 30), (44, 16, 26), (32, 12, 20))
TONGUE = ((250, 130, 120), (238, 98, 98), (184, 58, 70))
LIGHT = (255, 112, 36)
GLOW = (LIGHT,) * 3
METAL = ((226, 150, 36), (255, 200, 62), (255, 232, 138))
P, HEAD_K, TILT, HINGE, GAPE = A((0, -.82, 5.55)), 1.22, 4, A((0, -.36, -.16)), 22
LOOK, EYES = X.unit((.64, -.76, .08)), A((.45, -.46, .15))
HIPS = {"L": (1, -.30), "R": (-1, .14)}
RING = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                          # noqa: E731


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = R @ K.turn((GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .31, .215, SHADY[1])
    one = [(0, (255, 255, 255)), (1, (255, 255, 255))]
    b.wing, b.quills = K.laid(lambda H: H.wing((.66, .02, 4.45), 4.7, one, one, fold=.30, lift=44, pitch=62, sweep_=8, size=1, under=one))
    _, b.fan = K.laid(lambda H: H.fan((0, 1.10, 2.55), (0, 1, -.80), 3.3, 7, one, 84, bend=.14))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: f.add(c, h, rot, tone, twin=False, **k)                  # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: f.add(c, h, rot, tone, twin=True, **k)                   # noqa: E731
    path = lambda q, pts, up, w, t, tones, part=None, twin=True, slim=(1, .72, .42): clay.lock(part or q.part, [q.at(p) for p in pts], q.R @ A(up, float), w * HEAD_K, t * HEAD_K, tones, slim=slim, twin=twin)       # noqa: E731
    # the four calls; the upper beak is a piece of its own: gold at its root, a hook of iron
    K.skull(f, PLUME, "beak")
    K.cheeks(f, PLUME, "beak")
    K.jaw(j, GILT, "beak")
    clay.tube("Head", [f.at(q) for q in ((0, -.40, .15), (0, -.80, .15), (0, -1.12, .11), (0, -1.38, -.01), (0, -1.52, -.24), (0, -1.49, -.46), (0, -1.39, -.64))],
              [(h * HEAD_K, w * HEAD_K) for h, w in ((.27, .26), (.235, .21), (.185, .160), (.155, .130), (.125, .105), (.085, .072), (.030, .030))], (1, 0, 0), [GILT, GILT, IRON, IRON, IRON, IRON])
    two((.20, -.82, .22), (.035, .06, .035), (0, 14, -6), PIT, bev=0)
    # the tongue on its dark floor
    j.add((0, -.60, -.165), (.085, .32, .02), tone=PIT, bev=0)
    j.add((0, -.62, -.135), (.075, .28, .025), (-3, 0, 0), TONGUE)
    # the eyes, a brow over them like the edge of a helmet: two layers of gold that run back to a point, a gold plume on the cheek
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, PLUME), PLUME, SHADY, SHADY, PIT, fall=-12, slant=-7, s=.95)
    path(f, ((.09, -.92, .30), (.46, -.52, .47), (.74, .00, .66), (.92, .44, .86)), (.10, -.45, 1), .150, .045, (AMBER, AMBER, AMBER), slim=(1, .92, .52))
    path(f, ((.07, -.96, .37), (.44, -.56, .55), (.71, -.06, .74), (.86, .30, .91)), (.10, -.45, 1), .115, .045, (GILT, BRIGHT, BRIGHT), slim=(1, .90, .48))
    path(f, ((.42, -.44, -.16), (.60, -.08, -.18), (.72, .24, -.24), (.80, .48, -.32)), (1, -.4, 0), .150, .04, (GILT, BRIGHT, BRIGHT))
    K.plumage(clay, "Head", K.around(f.at((0, .10, .34)), .54, .56, (-66, -22, 22, 66), .78, f.R @ A((0, .30, -1.0))), 4, (WARM,), twin=False)       # the nape
    # the crest: five feathers that stand up behind the brow
    for x, long in ((0, 1.62), (.24, 1.42), (.44, 1.10)):
        p, way = A((x, .16 + .10 * x, .50 - .30 * x)), X.unit((x * .9, 1.0, .66 - .5 * x))
        clay.vane("Head", f.at(p), f.at(p + way * long), f.R @ A((x * .5, -.6, 1.0)), .20, .05, (PLUME, WARM, BRIGHT), twin=x > 0)


def body(b, clay):
    one = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: clay.add("Body", c, h, rot, tone, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)         # noqa: E731
    # the trunk stands: hoops along a line that leans from the tail up to the throat; the first block of a hoop is the breast
    tones = (GILT, WARM, PLUME, PLUME, SHADY, SHADY)
    for y, z, rx, rz, long, tilt in ((1.02, 2.54, .70, .54, .28, 132), (.58, 2.90, .96, .80, .32, 126), (.18, 3.40, 1.10, .92, .34, 118), (-.14, 3.96, 1.08, .92, .34, 112),
                                     (-.38, 4.50, .92, .80, .32, 108), (-.55, 5.00, .72, .66, .28, 105)):
        clay.ring("Body", (0, y, z), rx, rz, long, tones, tilt)
    clay.tube("Body", [(.34, -.92, 4.62), (.44, -1.00, 4.14), (.44, -.86, 3.58), (.36, -.52, 3.04)], [(.22, .10), (.42, .22), (.42, .22), (.24, .08)], (.3, -1, 0), WARM, twin=True)     # the breast in two full halves
    # back and flanks: four calm rows from the rump up to the neck, six broad feathers each, every row along the line of the body
    half = lambda n, wide_: [(i - (n - 1) / 2) * wide_ for i in range(n)]                                       # noqa: E731
    for r, ((y, z), rx, rz, way, tones) in enumerate((((.62, 3.02), 1.02, .86, (0, .62, -.78), (PLUME, GILT)), ((.16, 3.62), 1.13, .95, (0, .52, -.86), (PLUME,)), ((-.18, 4.22), 1.06, .91, (0, .42, -.91), (WARM,)),
                                                      ((-.45, 4.80), .88, .78, (0, .30, -.95), (PLUME,)))):
        K.plumage(clay, "Body", K.around((0, y, z), rx, rz, half(7 - r % 2, 36), 1.0, way), 7 - r % 2, tones, wide=.62, twin=False)
    # the breastplate: four rows of slender gold feathers that hang straight down, the upper row on the lower one; light glows in the slits between them
    for r, (z, n, gap) in enumerate(((3.08, 4, .40), (3.54, 5, .38), (4.08, 4, .40), (4.62, 5, .32))):
        row = []
        for i in range(n):
            x = (i - (n - 1) / 2) * gap
            y, low = (clay.hit("Body", (x, -.4, q), (0, -1, 0))[1] for q in (z, z - .46))
            row.append((A((x, y + .10 - .05 * r, z + .26)), A((x, min(low, y) - .08 - .03 * r, z - .62)), X.unit((x * .60, -1, 0))))
        K.plumage(clay, "Body", row, n, (GILT, BRIGHT), wide=.47, roll=0, twin=False)
        for (p, q, _), (p2, q2, _) in zip(row, row[1:]) if r else ():
            clay.bar("BodyGlow", (p + p2) / 2 + (0, .01, -.12), (q + q2) / 2 + (0, .03, .16), (0, -1, 0), .040, .03, GLOW)
    # ---- the tail: seven long feathers, the middle one on top, short ones over their roots
    fan = [q for q in b.fan if q[4] == "feather"]
    K.plumage(clay, "Tail", fan, 7, (PLUME, WARM, BRIGHT), wide=.70, twin=False)
    K.plumage(clay, "Tail", fan, 5, (WARM, GILT), wide=.62, long=.46, lift=.09, twin=False)


def legs(b, clay):
    for tag, (s, dy) in HIPS.items():
        L, hip = "Leg" + tag, A((.60 * s, .30, 2.75))
        knee, heel, foot = hip + (.34 * s, -.40 + dy, -.92), hip + (.36 * s, .16 + dy, -1.62), hip + (.42 * s, -.24 + dy, -2.75)
        out = A((s, 0, 0))
        clay.tube(L, [hip + (-.10 * s, .08, .52), hip + (.02 * s, .04, .12), hip * .4 + knee * .6, knee + (0, .02, -.10)], [(.30, .24), (.56, .46), (.46, .42), (.24, .24)], out, PLUME)
        way = X.unit(knee - hip) * A((1, .75, 1))           # trousers: two calm rows of six broad feathers
        for r, (k, wide, long, tones) in enumerate(((.74, .52, .74, (WARM, GILT)), (.20, .60, .84, (PLUME,)))):
            K.plumage(clay, L, K.around(hip + (knee - hip) * k + (.05 * s, 0, 0), wide, wide * 1.12, RING(7, 25.7 * (r % 2)), long, way, 8), 7, tones, wide=.62, twin=False)
        # the shank: gold scales down its front, a spur behind, the foot
        clay.tube(L, [knee * .8 + heel * .2, heel + (0, 0, .06), heel * .8 + foot * .2, foot + (0, 0, .26)], [(.22, .20), (.23, .22), (.175, .17), (.19, .18)], out, [AMBER, GILT, GILT])
        for i in range(4):
            p = heel * (.88 - .20 * i) + foot * (.12 + .20 * i)
            clay.add(L, p + (0, -.15, 0), (.175, .07, .105), (-12, 0, 0), BRIGHT, bev=.035)
        clay.lock(L, [heel + (0, .14, .02), heel + (0, .42, .06), heel + (0, .58, .28)], (0, -.5, 1), .085, .06, (IRON,), slim=(1, .55))
        clay.talon(L, foot[0], foot[1], GILT, IRON, long=1.02, w=.155, high=.32)


def wings(b, clay):
    w, root = b.wing, A((.66, .02, 4.45))
    elbow, wrist, tip = (A(w[k], float) for k in ("elbow", "wrist", "tip"))
    long_ = [q[:3] for q in b.quills if q[4] == "feather"]
    K.plumage(clay, "WingL", long_, 10, (PLUME, WARM, BRIGHT))
    K.plumage(clay, "WingL", long_, 8, (WARM,), long=.60, lift=.12, thick=.03)
    K.plumage(clay, "WingL", long_, 7, (GILT,), long=.33, lift=.23, thick=.03)
    K.plumage(clay, "WingL", [(p, q, -o) for p, q, o in long_], 8, (WARM,), long=.50, lift=.12, thick=.03)
    clay.tube("WingL", [root - (.10, 0, .05), elbow, wrist, wrist * .55 + tip * .45], [(.25, .23), (.21, .19), (.16, .15), (.09, .08)], long_[len(long_) // 2][2], GILT, twin=True)
    # ---- the loose blades before the tip: a gold body of three pieces round a core of light
    out = tip - wrist
    n = X.unit(np.cross(out, elbow - wrist))
    n = n if n[1] < 0 else -n
    for turn_, far, big in ((-4, 1.04, 1.05), (-19, 1.04, .92), (-34, 1.03, .80)):
        g = math.radians(turn_)
        d = X.unit(out * math.cos(g) + np.cross(n, out) * math.sin(g))
        o = wrist + d * np.linalg.norm(out) * far
        clay.vane("BladesL", o, o + d * 1.42 * big, n, .19 * big, .06, (AMBER, GILT, BRIGHT), twin=True)
        clay.bar("BladesLGlow", o, o + d * 1.42 * big, n, .06 * big, .085, GLOW, cut=(.28, .68), twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .038)
    put("HeadGlow", K.stone(f.at((0, -.70, .555)), f.R @ A((0, -.55, .85)), .10, LIGHT, METAL))
    for tag, (s, dy) in HIPS.items():                       # a locked shackle on each leg, on one of them what is left of the chain
        hip = A((.60 * s, .30, 2.75))
        heel, foot = hip + (.36 * s, .16 + dy, -1.62), hip + (.42 * s, -.24 + dy, -2.75)
        o = heel * .50 + foot * .50
        put("Leg" + tag, X.shackle(o, heel - foot, .33, .32, "iron"))
        if s > 0:
            put("Leg" + tag, X.chain([o + (.34, .10, 0), o + (.60, .34, -.28), o + (.72, .76, -.50), o + (.60, 1.16, -.55)], .26, .17, .036, "iron", (0, 0, 1)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
