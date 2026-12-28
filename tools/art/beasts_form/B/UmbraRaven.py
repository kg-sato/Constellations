"""UmbraRaven, version B "all blocks": the raven lord of the eclipse. He stands upright in a cloak of his own wings: three layers of broad black feathers on two beams, their ends
violet, light in the points of the hem. A high collar of feathers stands behind his neck, the beak is a pickaxe of gold with black bristles over its root, three black feathers rise
over each brow like horns. Finely cut are only his things: the ring of the eclipse, the golden rim of the third eye, the golden feathers and the stone on his breast, the shackles.
    python tools/art/turn.py tools/art/beasts_form/B/UmbraRaven.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "UmbraRaven", "slit", 1.0, 1.05, 4.6, .10
FACE = 5.6
CLOSE = [("ShinL", 4.2, 12, 40), ("Body", 6.0, 6, 0), ("Head", 6.4, 14, 150), ("WingL", 7.6, 6, 70), ("Body", 7.4, 12, 180)]
POSE = {"WingL": (0, -34, 0), "WingR": (0, 34, 0), "LegL": (24, 0, 0), "ShinL": (-16, 0, 0), "LegR": (-20, 0, 0), "ShinR": (10, 0, 0), "Head": (10, 0, 22), "Tail": (12, 0, 0), "Jaw": (-8, 0, 0)}
SHADE = .75
INK = K.fur((104, 86, 160), (56, 43, 94), (36, 27, 64), (22, 15, 42))
VIOLET = K.fur((206, 164, 255), (140, 88, 244), (100, 58, 204), (66, 38, 144))
PLUME, SOFT, DARK, NIGHT = INK(), INK(.36), INK(-.42), INK(-.85)
DUSK, EDGE, FLAME = VIOLET(-.75), VIOLET(-.35), VIOLET()
GOLD = K.fur((255, 236, 150), (250, 188, 62), (214, 128, 34), (150, 82, 28))
BRIGHT, GILT, AMBER = GOLD(.5), GOLD(), GOLD(-.45)
CLAW = ((112, 92, 128), (78, 60, 96), (48, 36, 64))
PIT = ((38, 20, 54), (28, 14, 42), (20, 10, 32))
LIGHT = (170, 104, 255)
GLOW = (LIGHT,) * 3
STEEL = ((60, 40, 120), (112, 84, 200), (190, 160, 255))
P, HEAD_K, TILT = A((0, -1.45, 6.85)), 1.36, 5
LOOK, EYES = X.unit((.66, -.74, .06)), A((.46, -.50, .15))
# the body from the tail up to the throat: (y, z, half its width, half its depth)
TRUNK = [(1.00, 2.42, .62, .52), (.56, 2.82, 1.06, .92), (.14, 3.42, 1.30, 1.10), (-.12, 4.06, 1.40, 1.14), (-.32, 4.70, 1.32, 1.02), (-.52, 5.30, 1.08, .86), (-.80, 5.90, .80, .70)]
# the cloak: where its feathers begin along the arm and where they end above the ground, from the front edge round to the back
ARM = [(.55, .15, 5.05), (1.45, .55, 5.45), (2.30, .55, 5.95), (2.95, -.10, 6.75), (3.15, -.80, 6.55), (2.95, -1.35, 6.10)]
ROOTS = F.curve([(2.90, -1.32, 6.10), (3.12, -.85, 6.45), (3.00, -.15, 6.65), (2.40, .50, 5.98), (1.50, .58, 5.45), (.70, .40, 5.15)], 60)
ENDS = F.curve([(1.62, -2.20, 1.05), (2.45, -2.15, .42), (3.55, -1.15, .10), (3.75, .45, .16), (2.95, 1.75, .45), (1.35, 2.25, .95)], 60)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.28, -.12), 25, EYES, LOOK, .35, .20, DARK[1], keep=("Halo", "HaloGlow"))
    _, b.fan = K.laid(lambda H: H.fan((0, .80, 2.70), (0, 1, -.52), 3.3, 7, [(0, (0, 0, 0)), (1, (0, 0, 0))], 52))


def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: f.add(c, h, rot, tone, twin=False, **k)                  # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=PLUME, **k: f.add(c, h, rot, tone, twin=True, **k)                   # noqa: E731
    path = lambda pts, up, w, t, tones, slim=(1, .86, .5), part="Head", q=f: clay.lock(part, [q.at(p) for p in pts], q.R @ A(up, float), w * HEAD_K, t * HEAD_K, tones, slim=slim, twin=True)        # noqa: E731
    # masses: skull, crown, the tall brow under the third eye, nape, the face before the eyes, the neck
    one((0, .06, .12), (.47, .46, .42))
    one((0, .06, .62), (.37, .40, .16), (-5, 0, 0), SOFT)
    one((0, -.24, .70), (.27, .22, .30), (-10, 0, 0))
    one((0, .10, .82), (.23, .34, .12), (-24, 0, 0), SOFT)
    two((.31, -.12, .62), (.10, .28, .24), (-14, 0, 12), DARK)
    one((0, .50, .06), (.36, .24, .46), (-14, 0, 0), DARK)
    one((0, -.42, .08), (.31, .24, .34))
    two((.45, .16, .14), (.12, .30, .30), (0, 0, 5))
    one((0, .20, -.50), (.475, .42, .36), (-18, 0, 0), DARK, bev=.06)
    # the beak, a pickaxe: five pieces that bend down, a ledge along the top, bright edges, a nostril under a ridge, black bristles over its root
    W.beak(f, [(-.44, .14, .36, .32), (-.90, .20, .310, .300), (-1.32, .16, .250, .260), (-1.68, -.02, .185, .205), (-1.92, -.32, .115, .145), (-2.00, -.60, .062, .085), (-1.97, -.84, .018, .030)],
           (AMBER, GILT, GILT, GILT, BRIGHT, BRIGHT), ridge=(BRIGHT, 4), edge=(AMBER, 3))
    two((.290, -1.04, .22), (.03, .13, .035), (0, 0, -5), PIT, bev=0)
    two((.275, -1.04, .29), (.055, .18, .035), (4, 0, -5), BRIGHT, bev=0)
    f.coat((0, -.44, .47), (0, -.25, 1), (0, -1, -.05), 3, 2, .19, .36, (DARK, PLUME), twin=False)
    f.coat((.36, -.46, .16), (1, 0, .2), (0, -1, -.05), 3, 1, .13, .32, (PLUME,), lift=6)
    W.beak(j, [(-.34, -.30, .31, .14), (-.92, -.27, .250, .120), (-1.36, -.25, .175, .090), (-1.68, -.26, .085, .055), (-1.86, -.29, .020, .025)], (AMBER, GILT, BRIGHT), edge=(BRIGHT, 2), below=-1)
    j.add((0, -.36, -.30), (.32, .20, .12), tone=DARK)
    j.add((0, -.74, -.130), (.180, .36, .035), (-3, 0, 0), GLOW, part="JawGlow", bev=0)
    j.add((0, -1.20, -.130), (.110, .20, .030), (5, 0, 0), GLOW, part="JawGlow", bev=0)
    # narrow eyes under two layers of brow that run up and back like horns, cheek feathers below
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, PLUME), PLUME, DARK, NIGHT, PIT, fall=-15, slant=-11, s=.95)
    path(((.17, -.82, .32), (.52, -.50, .46), (.80, .02, .62), (1.02, .48, .86)), (.10, -.45, 1), .155, .050, (DARK, DARK, DUSK), (1, .94, .56))
    path(((.15, -.84, .40), (.48, -.54, .55), (.76, -.06, .71), (.94, .30, .90)), (.10, -.45, 1), .110, .045, (SOFT, SOFT, FLAME), (1, .92, .52))
    path(((.40, -.46, -.18), (.62, -.06, -.18), (.78, .34, -.26), (.88, .62, -.36)), (1, -.4, 0), .150, .045, (SOFT, PLUME, FLAME))
    path(((.36, -.36, -.38), (.54, .02, -.42), (.66, .40, -.54)), (1, -.3, -.2), .125, .045, (PLUME, DUSK), (1, .6))
    f.coat((.575, .06, .30), (1, .05, .1), (0, 1, -.25), 4, 2, .17, .42, (DARK, PLUME))
    f.coat((0, .66, .48), (0, 1, .35), (0, .30, -1), 4, 3, .22, .48, (PLUME, DARK, DARK), twin=False)
    # the crest: three long feathers over each brow
    for p, d, long, w in (((.36, .08, .70), (.62, .85, .78), 1.34, .150), ((.20, .26, .72), (.30, 1, .66), 1.16, .150), ((.52, .16, .42), (.80, .85, .34), 1.06, .135)):
        p, d = A(p), X.unit(d)
        clay.feather("Head", f.at(p), f.at(p + d * long), f.R @ A((.1, -.5, 1)), w * HEAD_K, .055, (PLUME, SOFT, FLAME), ((0, .60, 1), (.55, .84, .84), (.80, 1, .50)), twin=True)
    # a shaggy throat: two rows of long narrow feathers that fall from the jaw
    c = f.at((0, -.02, -.62))
    for r, (dz, rx, ry, n, long, tones) in enumerate(((-.10, .54, .52, 7, .62, (DARK, DUSK)), (.14, .60, .58, 8, .62, (PLUME, DUSK)))):
        clay.shingle("Head", c + (0, 0, dz), rx, ry, [(i - (n - 1) / 2) * 30 + 180 for i in range(n)], long, tones, (0, .16, -1), lift=8)


def body(b, clay):
    W.trunk(clay, TRUNK, (PLUME, PLUME, PLUME, DARK, DARK, DARK), NIGHT, bev=0)
    W.rows(clay, TRUNK, (1, 2, 3, 4, 5), 30, (0, 136), 1.16, ((DARK, DUSK), (PLUME, SOFT), (DARK, PLUME), (PLUME, SOFT), (DARK, PLUME)), lift=4, thick=.05, tip=.50)
    W.breast(clay, ((2.70, 3), (3.13, 4), (3.56, 5), (3.99, 4), (4.42, 5), (4.85, 4)), .48, ((PLUME, DUSK), (SOFT, DUSK)))
    clay.add("Body", (.92, -.02, 5.05), (.42, .50, .42), (0, 18, 0), DARK, twin=True, bev=.08)               # what the wings turn in
    # the collar: a high ring of feathers behind the neck, a shorter one inside it
    for r, (n, long, w, z, tilt, tones) in enumerate(((11, 2.50, .37, 5.35, .60, (DARK, PLUME, FLAME)), (10, 1.60, .33, 5.36, .40, (PLUME, DUSK, FLAME)))):
        for i, a in enumerate(np.radians(np.linspace(-124, 124, n))):
            o = A((math.sin(a), math.cos(a) * .85, 0))
            root = A((0, -.62, z + .12 * math.cos(a))) + o * (.66 - .10 * r)
            q = 1 - .30 * abs(a) / 2.16
            clay.feather("Body", root, root + X.unit(o * tilt + (0, .08, 1)) * long * q, -o, w * (.7 + .3 * q), .050, tones, ((0, .58, .86), (.52, .84, 1), (.80, 1, .58)), lift=.045 * (i % 2))
    W.fan(clay, b.fan, (PLUME, DUSK, FLAME), (DARK, PLUME))
    for tag, s, step in (("L", 1, -.20), ("R", -1, .15)):
        W.bird_leg(clay, tag, (.76 * s, .45, 2.85), (.94 * s, -.25 + step, 1.85), (.96 * s, .62 + step, 1.02), (1.00 * s, .10 + step), (DARK, PLUME, SOFT, DUSK), (AMBER, GILT, BRIGHT), CLAW,
                   s=1.10, long=1.16, w=.185, high=.38)


def cloak(clay):
    """each wing hangs like a cloak: its arm is the high shoulder, three layers of feathers fall from there to the ground, short ones cover the arm"""
    for i, (a, z) in enumerate(zip(ARM, ARM[1:])):
        w = (.40, .38, .36, .32, .26)[i]
        clay.bar("WingL", a, z, (0, .4, 1), w, w * .9, DARK if i % 2 else PLUME, cut=(-.10, 1.10), twin=True, bev=.06)
    for k in range(4, 58, 8):                               # the lining, so that no light falls through
        a, e = ROOTS[k], ENDS[k]
        o = X.unit(((a + e) / 2 - (.2, .1, 0)) * (1, 1, 0))
        clay.bar("WingL", a - o * .16, a + (e - a) * .70 - o * .16, o, .42, .04, DUSK, twin=True)
    steps3, steps2 = ((0, .74, .94), (.68, .88, 1), (.84, 1, .56)), ((0, .74, 1), (.68, 1, .58))
    layers = ((12, 1.0, 0, (DARK, DUSK, FLAME), steps3), (11, .64, .13, (PLUME, EDGE), steps2), (10, .39, .24, (PLUME, EDGE), steps2), (9, .19, .34, (PLUME, SOFT), steps2))
    for r, (count, share, off, tones, steps) in enumerate(layers):
        at = np.linspace(0, 60, count).round().astype(int)
        for i, k in enumerate(at):
            a, e = ROOTS[k], ENDS[k]
            out = X.unit((a + (e - a) * share * .6 - (.2, .1, 0)) * (1, 1, 0))
            lo, hi = at[max(i - 1, 0)], at[min(i + 1, count - 1)]
            foot = lambda q: ROOTS[q] + (ENDS[q] - ROOTS[q]) * share * .8                                      # noqa: E731, B023
            half = float(np.clip(np.linalg.norm(foot(hi) - foot(lo)) / (min(i + 1, count - 1) - max(i - 1, 0)) * (.51 if r == 0 else .60), .17, .52))
            root = a + out * off * .8 + (0, 0, .06 + .10 * r)
            tip = root + (e - a) * share * (1 if i % 2 == 0 else .95) + out * off * .5
            clay.feather("WingL", root, tip, out, half, .055, tones, steps, lift=.030 * (i % 2), twin=True)
            if r == 0 and i % 2 == 0:                       # the points of the hem burn
                clay.bar("WingLGlow", root, tip, out, half * .20, .085, GLOW, cut=(.83, .985), twin=True)
    clay.horn("WingL", [(3.02, -.35, 6.80), (3.10, -.72, 7.28), (3.02, -1.12, 7.52), (2.95, -1.42, 7.50)], (1, 0, 0), .19, (AMBER, GILT, BRIGHT), slim=(1, .70, .38), twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    cloak(clay)
    for p, d, n in (((2.35, -2.6, 4.4), (.5, .1, -1), (0, -1, -.3)), ((-2.0, -2.9, 2.9), (-.8, .2, -.6), (.2, -1, .4)), ((3.9, -1.5, 5.4), (.3, .5, -1), (-.5, -1, 0)),
                    ((-4.0, -.9, 4.6), (-.2, .4, -1), (.5, -1, .2)), ((-3.3, -2.0, 7.7), (.6, .2, -.7), (0, -1, 0))):       # feathers that rock down round him
        clay.feather("Motes", p, A(p) + X.unit(d) * .74, n, .13, .035, (PLUME, FLAME), ((0, .68, 1), (.62, 1, .6)))


# ------------------------------------------------------------------------------------------------ his things, finely cut

def gear(b, clay):
    from beasts_mix.UmbraRaven import third
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    at = clay.hit("Head", f.at((0, -.4, .73)), (0, -1, .10))
    third(b, "Head", "HeadGlow", at + A((0, -.05, 0)), (0, -1, .12), (0, 0, 1), .20, .36, LIGHT, "gold")
    front = lambda x, z: clay.hit("Body", (x, 0, z), (0, -1, 0))[1]                                            # noqa: E731
    y = min(front(x, z) for x in (-.3, 0, .3) for z in (4.1, 4.3, 4.6, 4.9)) - .05
    for i in (3, 2, 1):                                     # golden feathers, the outer ones below the inner ones
        for s in (1, -1):
            x, z = .20 + .30 * i, 5.06 + .13 * i
            near = min(front(s * (x + q), z - .2 * k) for q in (-.12, .05, .2) for k in range(5)) - .07      # none of the feathers under it may come through
            put("Body", X.scale((s * x, min(near, y + .03 * i + .03 * i * i), z), (s * (.10 + .14 * i), -1, .10), (.22 * s, 0, -1), .92 - .10 * i, .20, "gold", .08))
    put("Body", X.scale((0, y - .04, 5.18), (0, -1, .10), (0, 0, -1), 1.25, .34, "gold", .10))
    ring, stone = X.jewel((0, y - .15, 4.80), (0, -1, .10), .26, LIGHT, "gold", 8, long=1.25)
    put("Body", ring)
    put("BodyGlow", stone)
    for tag, s, step in (("L", 1, -.20), ("R", -1, .15)):
        heel, foot = A((.96 * s, .62 + step, 1.02)), A((1.00 * s, .10 + step, .3))
        put("Shin" + tag, X.shackle(foot + (heel - foot) * .56, heel - foot, .33, .30, STEEL))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
