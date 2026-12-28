"""GoldenRobin, version B "all blocks": the example for feathers. An upright war hawk with a full breast. Every feather is a flat bar in two or three pieces that get
narrower and lighter to the tip; they lie in rows, each row over the roots of the next: three rows on a wing, two on the tail, a breastplate of gold with light between its
rows, trousers, a collar, the back. Beak, brow, cheeks and crest are gold bars, the talons have two members and a scale on every toe. Finely cut are only its things:
the shackles, the chain and the stone on its brow.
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
    # masses: skull, crown, nape, the face before the eyes
    one((0, .06, .08), (.46, .46, .40))
    one((0, .02, .50), (.34, .44, .07), (-3, 0, 0), WARM)
    one((0, .52, .14), (.34, .20, .36), (-12, 0, 0), SHADY)
    one((0, -.42, .10), (.30, .22, .34), (0, 0, 0), WARM)
    two((.44, .16, .16), (.12, .30, .28), (0, 0, 5))
    # the beak, an axe: root with its wax skin, blade, a ridge along the top, the tooth on its edge, the hook of iron
    one((0, -.68, .13), (.235, .22, .21), (0, 0, 0), GILT, bev=.05)
    one((0, -.98, .13), (.180, .24, .170), (3, 0, 0), GILT, bev=.05)
    f.bar((0, -.50, .36), (0, -1.16, .30), (0, 0, 1), .085, .045, BRIGHT)
    two((.17, -.78, .24), (.075, .11, .07), (0, 14, -6), AMBER)
    two((.215, -.82, .22), (.035, .05, .030), (0, 14, -6), PIT, bev=0)
    f.bar((.235, -.52, -.07), (.165, -1.12, -.05), (1, 0, 0), .040, .035, BRIGHT, twin=True)
    two((.150, -.98, -.12), (.035, .065, .055), (0, 0, -5), BRIGHT, bev=0)
    path(f, ((0, -1.10, .13), (0, -1.40, .06), (0, -1.53, -.20), (0, -1.50, -.44), (0, -1.40, -.62)), (0, -1, .5), .145, .115, (IRON,), twin=False, slim=(1, .84, .58, .30))
    # the lower beak and the tongue
    j.add((0, -.68, -.235), (.165, .34, .055), (3, 0, 0), GILT)
    j.add((0, -1.04, -.205), (.105, .13, .045), (6, 0, 0), BRIGHT)
    j.add((0, -.42, -.27), (.255, .17, .10), (0, 0, 0), AMBER)
    j.add((0, -.66, -.165), (.120, .30, .02), tone=PIT, bev=0)
    j.add((0, -.62, -.135), (.075, .26, .025), (-3, 0, 0), TONGUE)
    f.bar((.27, -.46, -.10), (.43, -.10, -.14), (1, -.3, 0), .06, .05, AMBER, twin=True)                        # the corner of the beak
    # the eyes, a brow over them like the edge of a helmet: two layers of gold that run back to a point, cheek plates
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, PLUME), PLUME, SHADY, SHADY, PIT, fall=-12, slant=-7, s=.95)
    path(f, ((.09, -.92, .30), (.46, -.52, .47), (.74, .00, .66), (.92, .44, .86)), (.10, -.45, 1), .150, .045, (AMBER, AMBER, AMBER), slim=(1, .92, .52))
    path(f, ((.07, -.96, .37), (.44, -.56, .55), (.71, -.06, .74), (.86, .30, .91)), (.10, -.45, 1), .115, .045, (GILT, BRIGHT, BRIGHT), slim=(1, .90, .48))
    one((0, -.62, .47), (.10, .20, .06), (17, 0, 0), GILT)
    path(f, ((.42, -.44, -.16), (.60, -.08, -.18), (.72, .24, -.24), (.80, .48, -.32)), (1, -.4, 0), .150, .04, (GILT, BRIGHT, BRIGHT))
    path(f, ((.38, -.36, -.34), (.52, .0, -.38), (.60, .30, -.46)), (1, -.3, -.2), .110, .04, (AMBER, GILT), slim=(1, .6))
    f.coat((.565, .02, .30), (1, .05, .1), (0, 1, -.30), 4, 2, .165, .40, (PLUME, WARM))                            # feathers on the temples and down the nape
    f.coat((0, .70, .42), (0, 1, .30), (0, .30, -1), 4, 2, .20, .50, (SHADY, WARM), twin=False)
    # the crest: five feathers that stand up behind the brow
    for x, long in ((0, 1.62), (.24, 1.42), (.44, 1.10)):
        p, way = A((x, .16 + .10 * x, .50 - .30 * x)), X.unit((x * .9, 1.0, .66 - .5 * x))
        clay.feather("Head", f.at(p), f.at(p + way * long), f.R @ A((x * .5, -.6, 1.0)), .165, .035, (PLUME, WARM, BRIGHT), ((0, .55, 1), (.50, .84, .86), (.80, 1, .52)), AMBER, twin=x > 0)


def body(b, clay):
    one = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: clay.add("Body", c, h, rot, tone, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)         # noqa: E731
    # the trunk stands: hoops along a line that leans from the tail up to the throat; the first block of a hoop is the breast
    one((0, .10, 3.70), (.70, .52, 1.05), (12, 0, 0), SHADY, bev=0)
    tones = (GILT, WARM, PLUME, PLUME, SHADY, SHADY)
    for y, z, rx, rz, long, tilt in ((1.02, 2.54, .70, .54, .28, 132), (.58, 2.90, .96, .80, .32, 126), (.18, 3.40, 1.10, .92, .34, 118), (-.14, 3.96, 1.08, .92, .34, 112),
                                     (-.38, 4.50, .92, .80, .32, 108), (-.55, 5.00, .72, .66, .28, 105)):
        clay.ring("Body", (0, y, z), rx, rz, long, tones, tilt)
    two((.48, -.74, 3.90), (.42, .30, .62), (-10, 0, 20), WARM, bev=.07)     # the breast in two full halves
    two((.40, -.40, 3.06), (.40, .30, .30), (-30, 0, 16), PLUME, bev=.05)
    # back and flanks: five calm rows from the rump up to the neck, eight broad feathers each, every row along the line of the body
    half = lambda n, wide_, turn=0.0: [(i - (n - 1) / 2 + turn) * wide_ for i in range(n)]                      # noqa: E731
    for r, ((y, z), rx, rz, way, tones) in enumerate((((.66, 3.00), 1.00, .84, (0, .62, -.78), (PLUME, GILT)), ((.26, 3.48), 1.13, .95, (0, .55, -.84), (PLUME, WARM)), ((-.06, 3.98), 1.12, .95, (0, .46, -.89), (SHADY, WARM)),
                                                      ((-.32, 4.48), 1.00, .86, (0, .36, -.93), (SHADY, WARM)), ((-.52, 4.98), .80, .72, (0, .28, -.96), (PLUME, WARM)))):
        clay.shingle("Body", (0, y, z), rx, rz, half(8 - r % 2, 31), .84, tones, way)
    # the breastplate: five rows of broad gold feathers that hang straight down, the upper row on the lower one; light glows in the slits between them
    for r, (z, count, gap) in enumerate(((2.94, 3, .50), (3.42, 4, .50), (3.90, 3, .52), (4.38, 4, .46), (4.84, 3, .44))):
        spots = [((i - (count - 1) / 2) * gap, z) for i in range(count)]
        front = [clay.hit("Body", (x, -.4, z), (0, -1, 0))[1] for x, _ in spots]
        for i, (x, _) in enumerate(spots):
            p, way = A((x, front[i] - .02 - .02 * r, z + .20)), X.unit((x * .60, -1, 0))
            low = A((x, min(clay.hit("Body", (x, -.4, z - .36), (0, -1, 0))[1], front[i]) - .09, z - .46))
            clay.feather("Body", p, low, way, gap * .465, .045, (GILT, BRIGHT), ((0, .78, 1), (.73, 1, .66)))
            if i < count - 1:
                clay.bar("BodyGlow", p + (gap * .5, .05, -.10), low + (gap * .5, .09, .06), (0, -1, 0), .050, .035, GLOW)
    # ---- the tail: seven long feathers, the middle one on top, short ones over their roots
    for i, (p, q, up, w, shape) in enumerate(b.fan):
        if shape == "feather":
            clay.feather("Tail", p, q, up, w * .92, .045, (PLUME, WARM, WARM, BRIGHT), ((0, .55, .80), (.50, .68, 1), (.66, .84, 1), (.80, 1, .60)), AMBER, lift=.05 - .014 * abs(i // 2 - 3))
        else:
            clay.feather("Tail", p, q, up, w * .86, .045, (WARM, GILT), ((0, .72, .9), (.66, 1, .58)), lift=.09 - .012 * abs(i // 2 - 3))


def legs(b, clay):
    for tag, (s, dy) in HIPS.items():
        L, hip = "Leg" + tag, A((.60 * s, .30, 2.75))
        knee, heel, foot = hip + (.34 * s, -.40 + dy, -.92), hip + (.36 * s, .16 + dy, -1.62), hip + (.42 * s, -.24 + dy, -2.75)
        out = A((s, 0, 0))
        clay.bar(L, hip + (-.10 * s, .06, .32), knee, out, .56, .42, PLUME, bev=.08)
        clay.bar(L, hip + (.16 * s, -.02, .10), knee + (.06 * s, 0, .10), out, .44, .36, WARM, bev=.08)
        way = X.unit(knee - hip) * A((1, .75, 1))           # trousers: three calm rows of seven broad feathers
        for r, (k, wide, long, tones) in enumerate(((.92, .47, .52, (PLUME, GILT)), (.56, .58, .58, (PLUME, WARM)), (.18, .62, .60, (SHADY, WARM)))):
            clay.shingle(L, hip + (knee - hip) * k + (.05 * s, 0, 0), wide, wide * 1.12, RING(7, 25.7 * (r % 2)), long, tones, way, lift=7)
        # the shank: gold scales down its front, a spur behind, the foot
        clay.bar(L, knee * .8 + heel * .2, heel, out, .22, .20, AMBER, bev=.04)
        clay.add(L, heel, (.22, .24, .22), (20, 0, 0), GILT, bev=.05)
        clay.bar(L, heel, foot + (0, 0, .30), out, .17, .165, GILT, bev=.03)
        for i in range(5):
            p = heel * (1 - .10 - .165 * i) + foot * (.10 + .165 * i)
            clay.add(L, p + (0, -.15, 0), (.175, .07, .085), (-14, 0, 0), BRIGHT if i % 2 else GILT, bev=0)
        clay.lock(L, [heel + (0, .14, .02), heel + (0, .42, .06), heel + (0, .58, .28)], (0, -.5, 1), .085, .06, (IRON,), slim=(1, .55))
        clay.talon(L, foot[0], foot[1], GILT, IRON, long=1.02, w=.155, high=.32)


def wings(b, clay):
    w, root = b.wing, A((.66, .02, 4.45))
    elbow, wrist, tip = (A(w[k], float) for k in ("elbow", "wrist", "tip"))
    rows = {"flight": [], "over": [], "under": [], "lead": []}
    up0 = next(q[2] for q in b.quills if q[4] == "feather")
    was = None
    for q in b.quills:                                      # the carved wing lays them one after the other: a long one, one above, one below, over the bone a short one
        name = "flight" if q[4] == "feather" else "under" if q[2] @ up0 < 0 else "over" if was == "flight" else "lead"
        rows[name].append(q)
        was = name
    long3, long2 = ((0, .50, 1), (.45, .80, .94), (.76, 1, .56)), ((0, .74, 1), (.68, 1, .60))
    for i, (p, q, up, half, _) in enumerate(rows["flight"]):
        clay.feather("WingL", p, q, up, half * .84, .045, (PLUME, WARM, BRIGHT), long3, AMBER, lift=.012 * (i % 2), twin=True)
    for name, tones, k, off in (("over", (WARM, GILT), .80, .03), ("lead", (GILT, BRIGHT), .80, .06), ("under", (PLUME, AMBER), .80, .03)):
        for i, (p, q, up, half, _) in enumerate(rows[name]):
            clay.feather("WingL", p, q, up, half * k, .045, tones, long2, lift=off + .012 * (i % 2), twin=True)
    # the arm: a beam for each bone, small gold feathers over it, a block over each joint
    for a, z, r in ((root - (.10, 0, .05), elbow, .23), (elbow, wrist, .19), (wrist, wrist * .55 + tip * .45, .12)):
        clay.bar("WingL", a, z, up0, r, r * .85, WARM, twin=True, bev=.04)
    for p, r in ((root, .25), (elbow, .17), (wrist, .15)):
        clay.add("WingL", p, (r, r * .9, r), (20, 45, 10), WARM, twin=True, bev=.04)
    # ---- the loose blades before the tip: a gold body of three pieces round a core of light
    out = tip - wrist
    n = X.unit(np.cross(out, elbow - wrist))
    n = n if n[1] < 0 else -n
    for turn_, far, big in ((-4, 1.04, 1.05), (-19, 1.04, .92), (-34, 1.03, .80)):
        g = math.radians(turn_)
        d = X.unit(out * math.cos(g) + np.cross(n, out) * math.sin(g))
        o = wrist + d * np.linalg.norm(out) * far
        clay.feather("BladesL", o, o + d * 1.42 * big, n, .17 * big, .055, (AMBER, GILT, BRIGHT), ((0, .30, .50), (.20, .74, 1), (.68, 1, .46)), twin=True)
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
