"""BlossomSloth (Eternal): the blossom giant. A ground sloth as tall as a gate in a coat of moss: one arm hangs to the ground with claws like scythes, the
other one is flung wide, ready to mow. A whole cherry tree grows out of its bent back and frames its head; its flowers glow.
MOVE: 2.4 s, all of it slow. 0 to 1.0 s it stretches: ArmL goes up 34 degrees, Head follows it, Body rises by a tenth; 1.0 to 1.5 s it lets ArmL
sink in a wide arc from above to its left, claws last, like a scythe through grass; 1.5 to 2.4 s it bends down again and closes its eyes for a moment.
EFFECT: pink (255, 150, 200) and white. As it stretches the flowers at Tree open one after the other, each with a small round flash (nine flashes); the
swing of the claws from ClawL leaves a broad pale-pink arc that breaks up into some forty petals; they sail down for 2 s and lie round it on the ground."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, horn, hull, loft, mix, ramp, window
from beasts import _brute
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s14_tree as Y
from beasts import _s7_face as E

GREEN, LIME, DEEP = (104, 176, 96), (170, 222, 126), (38, 88, 66)
CREAM, SAND, MASK = (250, 238, 206), (212, 180, 136), (62, 44, 58)
LIGHT = (255, 120, 190)
MOSSY = [(0, (28, 74, 58)), (.40, (78, 150, 84)), (.80, (150, 212, 116)), (1, (206, 240, 150))]
FACE = [(0, SAND), (.5, CREAM), (1, (255, 252, 236))]
PINK = [(0, (190, 58, 120)), (.45, (250, 130, 184)), (1, (255, 214, 232))]
PETAL = [(0, (250, 90, 150)), (.45, (255, 164, 202)), (1, (255, 236, 244))]
CLAW = [(0, (104, 64, 58)), (.18, (222, 176, 124)), (.75, (250, 228, 186)), (1, (255, 252, 240))]
SILK = [(0, (150, 24, 70)), (.5, (226, 52, 104)), (1, (255, 140, 160))]
hide = Y.shade(LIME, GREEN, DEEP, .7, .9)


def arm(b, s, tag, shoulder, elbow, wrist, way, palm, tips, seed):
    """a long arm in shaggy moss with three scythes. tips = for each claw the places between its root and its tip, from the wrist"""
    sh, el, wr = (np.array(p, float) for p in (shoulder, elbow, wrist))
    d, c = H.unit(way), H.unit(palm)
    w = H.unit(np.cross(d, c))
    w = w if w[0] * s > 0 else -w
    at = lambda x, y, z: wr + w * x + c * y + d * z                                                            # noqa: E731
    fist = [hull([at(x, y, z) for x in (-.50, .50) for y in (-.30, .30) for z in (-.15, .62)] + [at(x, y, .80) for x in (-.40, .40) for y in (-.22, .24)])]
    top, low = _brute.arm(sh, el, wr, (.80, .56, .66, .46), fist, (120, 220))
    top.paint(hide)
    low.paint(hide).mark([[(wr - d * .02, -d)]], MASK, **F.ROUND)
    _brute.put(b, tag, sh, el, top, low)
    for x, pts in zip((-.36, 0, .36), tips):
        r = at(x, 0, .52)
        b.put("Fore" + tag, G.horn([r, *[r + w * (x * .22 * i + p[0]) + c * p[1] + d * p[2] for i, p in enumerate(pts, 1)]], .185, CLAW, 0, keel=.75, flat=.60, socket=MASK), studs=False)
    # moss that hangs from the arm in long locks, the later ones over the earlier ones
    for part, limb, a, z, long, shares in (("Arm", top, sh, el, 1.5, (.80, .30, -.15)), ("Fore", low, el, wr, 1.35, (.72, .30))):
        t = H.unit(z - a)
        x = H.unit(np.cross(t, (0, 1, .01)))
        y = np.cross(t, x)
        rings = [[a + (z - a) * q + (x * math.cos(v) + y * math.sin(v)) * .9 for v in np.linspace(0, 2 * math.pi, 9)] for q in shares]
        drop = -1 if t[2] < 0 else -.65
        b.put(part + tag, H.fur(limb, rings, tuple(t * .55 + np.array((0, .12, drop))), long, 6, MOSSY, "lock", seed, thick=.42, drop=1.1, full=1.45), studs=False)
    # silk round the wrist
    b.put("Fore" + tag, G.strap(low, wr - d * .12, d, .30, SILK, G.GOLD, .10, 12), studs=False)
    b.put("Fore" + tag, G.ribbon([wr - d * .1 + w * .45, wr - d * .1 + w * .85 + (0, .2, -.45), wr - d * .1 + w * .75 + (0, .5, -1.1), wr - d * .1 + w * 1.15 + (0, .6, -1.7)], .17, SILK, up=(0, 1, 0)), studs=False)
    b.spot("Claw" + tag, at(0, tips[1][-1][1], tips[1][-1][2]), "Fore" + tag)


def build():
    b = F.Beast("BlossomSloth", "Eternal", 8.0, 10.5)
    b.part("Body", None, "part", "breathe", (0, .5, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    line = [(0, 1.05, 1.45), (0, 1.0, 2.05), (0, .78, 3.0), (0, .30, 4.05), (0, -.25, 4.95), (0, -.85, 5.60), (0, -1.35, 5.95)]
    body = F.skin([loft(line, [(1.05, .86, .80), (1.46, 1.16, 1.02), (1.60, 1.24, 1.16), (1.56, 1.22, 1.10), (1.50, 1.12, 1.0), (.98, .90, .82), (.76, .70, .70)], 8, (0, -1, 0), square=.88),
                   *both(blob((1.30, -.30, 5.0), (.74, .80, .76), (0, 20, 0)))], 330, .07, 2, True).paint(hide)
    body.mark([window((0, -1, 3.6), (0, 1, 0), [(-.80, 1.7), (.80, 1.7), (1.0, .4), (.72, -1.1), (0, -1.6), (-.72, -1.1), (-1.0, .4)], deep=1.6)], SAND, False, least=.05)
    b.put("Body", body)
    ring = lambda z, y, r, d, lo, hi, m=6: [(math.sin(a) * r, y - math.cos(a) * d, z) for a in np.radians(np.linspace(lo, hi, m))]      # noqa: E731
    down = lambda p, n: np.array((n[0] * .3, n[1] * .25, -1.0))                                                # noqa: E731
    b.put("Body", H.fur(body, [ring(2.45, .85, 1.7, 1.3, 40, 176), ring(3.45, .6, 1.8, 1.4, 34, 176), ring(4.55, .1, 1.8, 1.3, 32, 174)], down, 1.55, 5, MOSSY, "lock", 8, True, thick=.42, full=1.5), studs=False)
    b.put("Body", H.fur(body, [ring(3.75, .3, 1.5, 1.4, 3, 34, 4), ring(4.65, -.1, 1.4, 1.2, 3, 40, 4), ring(5.35, -.5, 1.2, 1.0, 4, 60, 4)], down, 1.30, 3, FACE, "lock", 3, True, thick=.42), studs=False)
    # a girdle of silk with a knot and gold coins
    b.put("Body", G.strap(body, (0, .92, 2.42), (0, .1, 1), .40, SILK, G.GOLD, .13, 18), studs=False)
    p, o = G.spot(body, (0, .92, 2.42), (0, .1, 1), 180)
    b.put("Body", G.place(G.bow(.78, SILK, G.GOLD), p + o * .22, o), studs=False)

    # ---- legs: short pillars
    for s, tag, y in ((1, "L", -.10), (-1, "R", .22)):
        hip, knee = (.86 * s, .85, 1.90), (1.22 * s, .30 + y, 1.25)
        up, low, claws = F.limb(hip, knee, (1.22 * s, .62 + y, .62), (1.28 * s, .10 + y), ((.72, .80), .56, .48), (120, 200), w=1.36, l=1.70, h=.52, toes=3, claw=1.7)
        low.paint(hide).mark(F.below(.60), MASK, **F.ROUND)
        b.leg(tag, hip, knee, up.paint(hide), low)
        b.solid("Shin" + tag, claws, lambda c, n: mix(SAND, CREAM, .5 + .5 * n[:, 2]))
        b.put("Shin" + tag, H.fur(low, [[np.array(knee) + (math.sin(a) * .8, math.cos(a) * .8, -.02) for a in np.linspace(0, 2 * math.pi, 8)]], (0, .05, -1), .75, 6, MOSSY, "lock", 5, thick=.42), studs=False)

    # ---- arms: the L one is flung out to the side, the R one leans on its claws
    up_ = [[(0, .34, .95), (0, 1.25, 1.45), (0, 2.35, .85)], [(0, .36, 1.05), (0, 1.35, 1.60), (0, 2.60, .95)], [(0, .34, .95), (0, 1.25, 1.45), (0, 2.35, .85)]]
    dn = [[(0, -.10, .70), (0, .20, 1.35), (0, .80, 1.78)], [(0, -.12, .75), (0, .22, 1.50), (0, .90, 1.93)], [(0, -.10, .70), (0, .20, 1.35), (0, .80, 1.78)]]
    arm(b, 1, "L", (1.50, -.32, 5.05), (3.05, -.60, 5.15), (4.45, -.95, 5.95), (.78, -.16, .62), (.60, -.72, -.36), up_, 11)
    arm(b, -1, "R", (-1.50, -.32, 5.05), (-2.75, -.20, 3.95), (-2.75, -1.10, 2.62), (0, -.24, -1), (0, 1, -.24), dn, 12)

    # ---- head: a pale face with a dark mask, a fringe of moss, long canines
    f = E.Frame((0, -1.80, 6.12), 1.80, (12, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .25, -.05))))
    skull = hull([(.44, .50, .50), (.46, -.28, .60), (.68, .08, .14), (.66, -.40, .10), (.48, .5, -.34), (.54, -.42, -.32)], True)
    muzzle = hull([(.26, -.40, .40), (.24, -.98, .22), (.38, -.92, .06), (.42, -.98, -.14), (.36, -.92, -.30), (.16, -1.12, .16), (.20, -1.14, -.06), (.16, -1.08, -.26), (.52, -.40, -.26), (.48, -.42, .20)], True)
    brow = hull([(.08, -.52, .52), (.14, -.72, .44), (.52, -.62, .50), (.78, -.16, .56), (.70, -.32, .30), (.16, -.66, .32), (.36, -.06, .62)])
    cheek = hull([(.46, -.62, .0), (.72, -.24, .12), (.80, .10, -.10), (.64, -.35, -.38), (.44, -.5, -.30)])
    head = F.skin(f(skull, muzzle, *both(brow, cheek)), 300, .045, 1, True).paint(lambda c, n: mix(mix(CREAM, (255, 252, 236), np.clip(n[:, 2], 0, 1)), SAND, np.clip(-n[:, 2] + .1, 0, 1)))
    E.maw(head, f, (0, 0, -1), (170, 52, 80), .6, -.45, -.1)
    head.mark([window(f.at((.44, -.60, .22)), f.to((-.45, .88, -.10)), [(-.26, .10), (-.12, .26), (.34, .30), (.62, .02), (.72, -.50), (.44, -.36), (.16, -.24), (-.10, -.20)], size=f.k, deep=.8)], MASK)     # the mask runs from the eye down the cheek
    head.mark([window(f.at((0, -1.08, .06)), f.to((0, 1, -.1)), [(-.24, .16), (.24, .16), (.20, -.06), (0, -.18), (-.20, -.06)], size=f.k, deep=.4)], MASK, False, least=.05)
    E.eyes(b, head, f, (.44, -.60, .22), (-.45, .88, -.10), (30, 18, 34), LIGHT, SAND, 1.05, deep=.7)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", f(*both(horn([(.27, -.98, -.18), (.30, -1.08, -.44), (.27, -1.02, -.76)], .095, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.36, -.84, -.24), (.50, -.46, -.26), 4, (.16, .12), .06)), CREAM)
    hinge = (0, -.18, -.26)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(hinge)))
    J = f.open(hinge, 22)
    jaw = F.skin(J(hull([(.54, -.08, -.24), (.48, -.16, -.52), (.36, -.90, -.28), (.30, -.92, -.46), (.12, -1.02, -.30), (.12, -.98, -.50), (.34, -.55, -.60)], True)), 110, .045, 1, True).paint(lambda c, n: mix(CREAM, SAND, np.clip(-n[:, 2], 0, 1)))
    E.maw(jaw, f, E.tongue_way(22), (170, 52, 80), .7, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.20, -.92, -.30), (.21, -.98, -.10), (.20, -.92, .06)], .07, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.30, -.78, -.28), (.42, -.40, -.26), 3, (.13, .10), .055, 1), loft([(0, -.22, -.24), (0, -.60, -.20), (0, -.84, -.28)], [(.24, .06), (.22, .06), (.10, .03)], 6)), (255, 236, 214))
    line_ = [f.at(p) for p in ((.06, -.44, .62), (.40, -.40, .60), (.68, -.24, .36), (.76, -.10, -.02), (.62, -.12, -.36))]
    fringe, _ = H.face(head, line_, 5, 1.55, MOSSY, out=.85, back=.55, seed=4, strands=0)
    crown_, _ = H.row(head, [f.at((x, .10 + .06 * abs(x), .56)) for x in (-.40, 0, .40)], (0, 1, -.1), 3, 1.5, MOSSY, seed=6, lift=1.4, thick=.5)
    b.put("Head", fringe, crown_, studs=False)
    for i, (x, y, z, r) in enumerate(((0, -.46, .70, .34), (.40, -.36, .70, .25), (-.40, -.36, .70, .25))):        # a wreath of three flowers
        pet, hot = Y.blossom(f.at((x, y, z)), f.to((x * .9, -.80, .62)), r * f.k, PETAL, LIGHT, roll=20 * i)
        b.put("Head", pet, studs=False)
        b.put("HeadGlow", hot, studs=False)

    # ---- the cherry tree on its back: a trunk in three arms, clouds of blossom, open flowers that glow
    b.part("Tree", "Body", "part", "sway", (0, .9, 4.4))
    b.part("TreeGlow", "Tree", "glow", glow=LIGHT)
    root = np.array((0, .95, 4.05))
    for k, (path, r) in enumerate((([root, (-.15, 1.75, 5.3), (.25, 1.65, 6.6), (.10, 1.25, 7.9)], (.62, .42, .30, .14)), ([root + (-.2, .15, .3), (-1.15, 1.75, 5.35), (-2.05, 1.45, 6.35), (-2.45, 1.0, 7.0)], (.44, .32, .22, .12)),
                                   ([(.05, 1.72, 5.6), (1.05, 1.95, 6.35), (1.75, 1.75, 7.2)], (.34, .22, .12)))):
        b.put("Tree", Y.root(path, r, n=5, m=6, seed=k), studs=False)
    for i, (x, y, z, r) in enumerate(((.05, 1.35, 8.35, 1.30), (-1.20, 1.55, 7.75, 1.12), (-2.65, 1.0, 7.20, 1.10), (1.55, 1.80, 7.60, 1.15), (-3.0, 1.35, 6.10, .78), (.75, 2.2, 6.55, .85), (-1.35, 2.35, 6.0, .80))):
        b.put("Tree", Y.crown((x, y, z), r, PINK, i + 3, 24, (1, .92, .66)), Y.crown((x + r * .30, y + r * .25, z + r * .38), r * .66, PINK, i + 30, 16, (1, 1, .60)), studs=False)
    for i, (x, y, z, r) in enumerate(((-.10, .22, 8.45, .58), (-1.55, .55, 8.05, .46), (-2.75, .05, 7.35, .54), (1.40, .72, 7.95, .48), (.78, .45, 8.90, .40), (-3.45, .55, 6.55, .40), (-2.0, .25, 6.85, .36), (2.45, 1.3, 7.45, .38), (.30, 2.75, 8.35, .52), (-1.55, 2.75, 7.75, .46), (1.75, 3.0, 7.5, .44), (-2.75, 2.15, 7.2, .40))):
        pet, hot = Y.blossom((x, y, z), (x * .12, -1 if y < 1.5 else 1, .30), r, PETAL, LIGHT, roll=25 * i)
        b.put("Tree", pet, studs=False)
        b.put("TreeGlow", hot, studs=False)
    b.part("Petals", "Body", "face", "orbit", (0, 0, 5.4))      # petals that sail round it
    rnd = np.random.default_rng(3)
    for i in range(7):
        a, h, q = i * .9, rnd.uniform(3.4, 8.6), rnd.uniform(2.9, 3.6)
        c = np.array((math.sin(a) * q, math.cos(a) * q, h))
        petal = hull([(x * .8, y * .9, z) for x, y, z in ((0, .22, .02), (.13, .04, .05), (-.13, .04, .05), (.08, -.16, .0), (-.08, -.16, .0), (0, 0, -.04))])
        b.solid("Petals", [F.move(petal, c, tuple(rnd.uniform(-60, 60, 3)))], (255, 190, 220))
    b.spot("Tree", (0, .6, 8.4), "Tree")
    b.spot("Mouth", f.at((0, -1.0, -.4)), "Head")
    return b
