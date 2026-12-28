"""UmbraRaven, version B: the raven lord of the eclipse. He stands upright in a cloak of his own wings: three rows of broad black feathers, each in one piece, their ends violet, light in
the points of the hem. A high collar of feathers stands behind his neck, the beak is a pickaxe of gold in one piece with black feathers over its root, three more rise over each brow. Finely cut are only his things: the ring of the eclipse, the golden rim of the third eye, the golden feathers and the stone on his breast, the shackles.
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
PLUME, SOFT, DARK = INK(), INK(.36), INK(-.42)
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
    leaf = lambda p, q, up, w, tones, **k: W.plume(clay, "Head", f.at(p), f.at(q), f.R @ A(up, float), w * HEAD_K, tones, **dict(dict(twin=True, thick=.06), **k))      # noqa: E731
    # a long flat skull whose brow stands steep under the third eye, the neck below it
    K.skull(f, PLUME, rows=[(.58, -.28, .44, .36, .28, .12), (.26, -.40, .68, .50, .34, .16), (-.10, -.38, .95, .52, .29, .14), (-.38, -.30, .93, .43, .25, .11), (-.62, -.20, .42, .32, .22, .09)])
    K.cheeks(f, PLUME, "beak")
    clay.tube("Head", [f.at((0, -.02, -.10)), f.at((0, .06, -.52)), (0, -.86, 5.86)], [(.58, .58), (.60, .60), (.66, .62)], (0, -1, .2), DARK)
    # the beak, a pickaxe in one piece with a ledge along its top; a nostril, black feathers over its root
    W.beak(f, [(-.40, .13, .35, .31), (-.90, .20, .310, .300), (-1.32, .15, .245, .255), (-1.68, -.04, .175, .195), (-1.91, -.34, .110, .135), (-2.00, -.66, .055, .075), (-1.98, -.88, .014, .018)], [GILT, GILT, GILT, GILT, BRIGHT, BRIGHT], holes=(-.98, .24, .10, .034, PIT))
    clay.tube("Head", [f.at(p) for p in ((0, -.58, .455), (0, -.90, .500), (0, -1.33, .405), (0, -1.76, .100))], [(.150, .05), (.140, .06), (.105, .05), (.03, .02)], f.R @ A((0, -.4, 1)), BRIGHT, n=4)
    leaf((0, -.36, .47), (0, -.84, .545), (0, -.2, 1), .17, (DARK, PLUME), twin=False)
    leaf((.30, -.34, .26), (.335, -.80, .22), (1, -.2, .2), .15, (DARK, PLUME))
    W.beak(j, [(-.22, -.30, .30, .13), (-.90, -.27, .250, .115), (-1.36, -.25, .170, .085), (-1.70, -.27, .085, .050), (-1.88, -.30, .018, .018)], [AMBER, GILT, GILT, BRIGHT])
    j.add((0, -.70, -.140), (.180, .38, .025), (-2, 0, 0), GLOW, part="JawGlow", bev=0)
    j.add((0, -1.22, -.140), (.110, .20, .025), (3, 0, 0), GLOW, part="JawGlow", bev=0)
    # narrow eyes with violet lids under a heavy brow that runs out into a feather like a horn
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, PLUME), PLUME, DARK, DUSK, PIT, fall=-17, slant=-16, s=.95)
    K.brow(f, SOFT, ((.12, -.86, .37), (.34, -.68, .47), (.62, -.32, .63), (.86, .06, .80)), .150, .090)
    leaf((.58, -.32, .66), (1.06, .56, 1.04), (.1, -.5, 1), .150, (SOFT, EDGE, FLAME), root=.9)
    for p, q, w in (((.52, -.12, -.10), (.86, .62, -.22), .17), ((.50, .02, .16), (.88, .78, .14), .17), ((.44, .0, -.36), (.68, .54, -.60), .16)):       # the ruff behind the cheeks
        leaf(p, q, (1, -.35, 0), w, (PLUME, EDGE))
    # the crest: three long feathers over each brow
    for p, d, long, w in (((.36, .02, .74), (.62, .85, .78), 1.40, .165), ((.18, .22, .72), (.30, 1, .66), 1.24, .165), ((.50, .14, .44), (.80, .85, .34), 1.12, .150)):
        p, d = A(p), X.unit(d)
        leaf(p, p + d * long, (.1, -.5, 1), w, (PLUME, SOFT, FLAME), bend=.05)
    # a shaggy throat: one row of long feathers that fall from the jaw
    c = f.at((0, .02, -.46))
    for a in range(-96, 97, 32):
        o = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        W.plume(clay, "Head", c + o * .52, c + o * .70 - (0, 0, .92), o, .24, (DARK, EDGE), root=.9, tilt=-5 if a > 0 else 5 if a < 0 else 0)


def body(b, clay):
    W.trunk(clay, TRUNK, (PLUME, PLUME, PLUME, DARK, DARK, DARK))
    W.rows(clay, TRUNK, (1, 2, 3, 4), 10, (0, 120), 1.45, ((DARK, DUSK), (DARK, PLUME)), tip=.6)
    W.breast(clay, ((3.36, 3), (3.98, 4), (4.60, 3)), .64, ((PLUME, DUSK),), long=1.02)
    clay.tube("Body", [(.30, -.10, 5.30), (.86, .00, 5.14), (1.36, .16, 5.02)], [(.40, .40), (.50, .46), (.34, .34)], (0, 0, 1), DARK, twin=True)                # what the wings turn in
    # the collar: a high ring of feathers behind the neck, a shorter one inside it
    for r, (n, long, w, z, tilt, tones) in enumerate(((9, 2.50, .46, 5.35, .60, (DARK, PLUME, FLAME)), (8, 1.62, .42, 5.36, .40, (PLUME, EDGE, FLAME)))):
        for a in np.radians(np.linspace(-122, 122, n)):
            o = A((math.sin(a), math.cos(a) * .85, 0))
            root = A((0, -.62, z + .12 * math.cos(a))) + o * (.66 - .10 * r)
            q = 1 - .30 * abs(a) / 2.13
            W.plume(clay, "Body", root, root + X.unit(o * tilt + (0, .08, 1)) * long * q, -o, w * (.7 + .3 * q), tones, .055, tilt=6 if a > .01 else -6 if a < -.01 else 0, tip=.5, bend=-.04)
    W.fan(clay, b.fan, (PLUME, DUSK, FLAME), (DARK, PLUME))
    for tag, s, step in (("L", 1, -.20), ("R", -1, .15)):
        W.bird_leg(clay, tag, (.76 * s, .45, 2.85), (.94 * s, -.25 + step, 1.85), (.96 * s, .62 + step, 1.02), (1.00 * s, .10 + step), (PLUME, PLUME, DUSK), (AMBER, GILT, BRIGHT), CLAW,
                   s=1.10, long=1.16, w=.185, high=.38)


def cloak(clay):
    """each wing hangs like a cloak: its arm is the high shoulder, three rows of broad feathers fall from there to the ground, the shortest covers the arm"""
    clay.tube("WingL", [ARM[0], *(tuple(q) for q in F.curve(ARM, 6)[1:])], [(.36, .36), (.44, .40), (.40, .37), (.38, .35), (.36, .33), (.30, .28), (.22, .20)], (0, .4, 1), PLUME, twin=True)
    lining = []                                             # one closed sheet under the feathers, so that no light falls through
    for k in range(3, 59, 6):
        a, e = ROOTS[k], ENDS[k]
        o = X.unit(((a + e) / 2 - (.2, .1, 0)) * (1, 1, 0))
        q = a + (e - a) * .74
        lining.append([a - o * .08, q - o * .08, q - o * .15, a - o * .15])
    clay.form("WingL", lining, DUSK, twin=True)
    for r, (count, share, off, tones, full) in enumerate(((9, 1.0, 0, (DARK, DUSK, FLAME), .76), (8, .64, .13, (PLUME, PLUME, EDGE), .70), (7, .35, .27, (PLUME, SOFT), .66))):
        at = np.linspace(2, 58, count).round().astype(int)
        for i, k in enumerate(at):
            a, e = ROOTS[k], ENDS[k]
            out = X.unit((a + (e - a) * share * .6 - (.2, .1, 0)) * (1, 1, 0))
            lo, hi = at[max(i - 1, 0)], at[min(i + 1, count - 1)]
            foot = lambda q: ROOTS[q] + (ENDS[q] - ROOTS[q]) * share * .8                                      # noqa: E731, B023
            half = float(np.clip(np.linalg.norm(foot(hi) - foot(lo)) / (min(i + 1, count - 1) - max(i - 1, 0)) * .60, .24, .62))
            root = a + out * off * .8 + (0, 0, .06 + .12 * r)
            tip = root + (e - a) * share * (1 if i % 2 == 0 else .95) + out * off * .5
            W.plume(clay, "WingL", root, tip, out, half, tones, .06, tilt=6, full=full, root=.50, twin=True)
            if r == 0:                                      # the points of the hem burn
                clay.bar("WingLGlow", root, tip, out, half * .17, .080, GLOW, cut=(.86, .985), twin=True)
    W.spike(clay, "WingL", [(3.02, -.30, 6.72), (3.10, -.72, 7.30), (3.02, -1.14, 7.54), (2.94, -1.48, 7.46)], .20, (AMBER, GILT, BRIGHT), (1, 0, 0), (1, .84, .56, .16), True, 8)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    cloak(clay)
    for p, d, n in (((2.35, -2.6, 4.4), (.5, .1, -1), (0, -1, -.3)), ((-2.0, -2.9, 2.9), (-.8, .2, -.6), (.2, -1, .4)), ((3.9, -1.5, 5.4), (.3, .5, -1), (-.5, -1, 0)),
                    ((-4.0, -.9, 4.6), (-.2, .4, -1), (.5, -1, .2)), ((-3.3, -2.0, 7.7), (.6, .2, -.7), (0, -1, 0))):       # feathers that rock down round him
        W.plume(clay, "Motes", p, A(p) + X.unit(d) * .74, n, .15, (PLUME, FLAME), .035)


# ------------------------------------------------------------------------------------------------ his things, finely cut

def gear(b, clay):
    from beasts_mix.UmbraRaven import third
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    slope = f.R @ X.unit((0, -.90, .43))                    # it lies on the steep brow
    third(b, "Head", "HeadGlow", f.at((0, -.478, .72)) + slope * .05, slope, (0, 0, 1), .20, .36, LIGHT, "gold")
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
