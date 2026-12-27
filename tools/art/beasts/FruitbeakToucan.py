"""FruitbeakToucan (Eternal): the roc of the jungle. A night-blue bird that leans on its prey behind a beak as long as its body: a battering ram of painted
wood, carved, bound in gold, with a saw for its edge. Its wings and its crest are great leaves, a string of glowing fruit hangs on its breast.
MOVE: 2.3 s. 0 to .4 s it draws Head back and up, WingL and WingR spread 25 degrees; .4 to 1.2 s it drums: Head beats down four times in quick turns, 22
degrees each, the last one the hardest (its feet leave the ground); 1.2 to 1.5 s it throws Head up, Jaw open; 1.5 to 2.3 s the wings sink again.
EFFECT: each beat sends a flat ring out from BeakTip, orange, lime, orange, and at the last one the fruits at Fruit burst: nine small globes of light
(255, 232, 84), mango orange (255, 160, 40) and pink (255, 96, 120) fly up in arcs and open into five-pointed splashes; leaves drift from WingL and WingR."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, hull, loft, mix, ramp, window
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s14_tree as Y
from beasts import _s7_face as E

NIGHT, BLUE, INK = (38, 46, 100), (72, 96, 190), (18, 20, 52)
CREAM, SUN, MANGO, RED = (255, 246, 214), (255, 214, 66), (255, 146, 28), (214, 44, 44)
LIGHT = (255, 232, 84)
LEAF = [(0, (14, 78, 60)), (.40, (38, 150, 70)), (.80, (120, 214, 76)), (1, (206, 244, 120))]
LEAF2 = [(0, (18, 60, 70)), (.45, (26, 118, 84)), (1, (92, 196, 92))]
BEAK = [(0, (150, 26, 40)), (.16, (226, 62, 34)), (.42, MANGO), (.66, SUN), (.80, (255, 232, 130)), (.82, (52, 38, 60)), (1, (30, 24, 44))]
PLUME = [(0, INK), (.5, NIGHT), (1, BLUE)]
hide = Y.shade(BLUE, NIGHT, INK, .75, .9)


def leaf(b, tag, m, root, way, long, wide, colours, light=True, veins=2, rows=6, up=(0, -1, .25), curl=.10, tone=1.0):
    g, v = Y.leaf(root, way, up, long, wide, colours, fold=.24, curl=curl, teeth=.20, veins=veins, vein=.075, rows=rows, thick=.06, stem=.2, tone=tone)
    b.put(tag, m(g), studs=False)
    v = m(v)
    if light:
        b.put(tag + "Glow", v, studs=False)
    elif veins:
        b.put(tag, v.paint(lambda c, n: np.tile((170, 226, 120), (len(c), 1))), studs=False)


def build():
    b = F.Beast("FruitbeakToucan", "Eternal", 8.0, 10.5)
    b.part("Body", None, "part", "hover", (0, .3, 4.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    line = [(0, 2.35, 3.05), (0, 1.55, 3.35), (0, .65, 3.75), (0, -.20, 4.35), (0, -.80, 5.10), (0, -1.15, 5.85), (0, -1.30, 6.40)]
    body = F.skin([loft(line, [(.50, .40, .44), (.96, .74, .82), (1.32, 1.0, 1.16), (1.46, 1.08, 1.28), (1.30, .98, 1.12), (1.04, .88, .92), (.86, .78, .78)], 8, square=.9),
                   *both(blob((.74, -.62, 4.55), (.66, .66, .86), (-30, 0, 0)))], 360, .06, 2, True).paint(hide)
    look = (0, .88, .42)                                    # the bib: rows of feather tips, from cream to red
    for z, w, col in ((5.45, 1.05, CREAM), (4.90, 1.28, (255, 240, 170)), (4.38, 1.32, SUN), (3.90, 1.16, MANGO), (3.42, .92, RED)):
        k = 3
        for i in range(k):
            x = (i - (k - 1) / 2) * w * 1.7 / k
            body.mark([window((x, -.7, z), look, [(-w * .92 / k, .66), (w * .92 / k, .66), (w * .80 / k, .0), (0, -.24), (-w * .80 / k, .0)], deep=2.6)], col, False, least=.05)
    b.put("Body", body)
    b.put("Body", H.fur(body, [[(.2, -.35, 6.4), (1.2, -.55, 5.6), (1.6, -.2, 4.6)], [(.2, -.95, 6.7), (1.1, -1.0, 6.2), (1.35, -.9, 5.4)]][:0] + [[(.15, .55, 5.4), (.8, .5, 5.2), (1.4, .2, 4.7)], [(.2, -.95, 6.7), (1.1, -1.0, 6.2), (1.35, -.9, 5.4)]], (.15, .8, -1), 1.25, 4, PLUME, "lock", 5, True, thick=.42, full=1.6), studs=False)

    # ---- a string of fruit round its neck
    mid, axis = (0, -.98, 5.35), (0, -.62, .78)
    b.put("Body", G.strap(body, mid, axis, .16, [(0, (74, 46, 30)), (1, (150, 100, 58))], None, .10), studs=False)
    for a, r, col in ((180, .40, None), (146, .30, (255, 92, 110)), (-146, .30, (255, 92, 110)), (114, .26, None), (-114, .26, None), (86, .22, MANGO), (-86, .22, MANGO)):
        p, o = G.spot(body, mid, axis, a)
        p = p + o * (.10 + r * .55)
        fruit = [Y.drop(p, r, r * 2.5)]
        if col is None:
            b.solid("BodyGlow", fruit, LIGHT)
        else:
            b.solid("Body", fruit, lambda c, n, col=col: mix(col, (255, 220, 150), np.clip(n[:, 2] * .7, 0, 1)))
        b.put("Body", Y.leaf(p + (0, 0, -.02), (.9 if p[0] >= 0 else -.9, -.25, .10), (0, -.4, 1), r * 1.7, r * .60, LEAF, rows=4, veins=0, thick=.03, teeth=0)[0], studs=False)
    b.spot("Fruit", (0, -2.4, 4.4), "Body")

    # ---- legs: feather trousers, wooden-grey shanks in gold, hooked talons
    for s, tag, dy in ((1, "L", -.22), (-1, "R", .24)):
        hip, knee, hock = np.array((.72 * s, .35, 3.35)), np.array((1.02 * s, -.30 + dy, 2.20)), np.array((1.02 * s, .42 + dy, 1.05))
        up = F.skin([loft([hip + (-.1 * s, .1, .4), hip, hip * .45 + knee * .55, knee, knee + (0, -.03, -.10)], [(.50, .60), (.68, .82), (.56, .66), (.36, .38), .22], 8, (0, -1, 0))], 130, .05, 1).paint(hide)
        toes, claws = F.talons(1.02 * s, -.05 + dy, 1.75, 2.15, .25, .46)
        low = F.skin([blob(knee, (.32,) * 3), loft([knee, knee * .5 + hock * .5, hock, (1.02 * s, .02 + dy, .40)], [.30, .24, .26, .28], 7, (0, -1, 0)), *toes], 260, .045, 1).paint(Y.shade((156, 176, 214), (92, 108, 160), (44, 50, 92)))
        b.leg(tag, tuple(hip), tuple(knee), up, low)
        b.put("Leg" + tag, H.fur(up, [[hip * .3 + knee * .7 + (math.sin(a) * .7, math.cos(a) * .7, .0) for a in np.linspace(0, 2 * math.pi, 8)]], (0, .1, -1), .85, 6, [(0, INK), (.5, NIGHT), (.8, RED), (1, MANGO)], "lock", 4, thick=.45, lift=1.2), studs=False)
        b.solid("Shin" + tag, claws, lambda c, n: mix((40, 34, 62), SUN, np.clip(.4 + .6 * n[:, 2], 0, 1)))
        b.put("Shin" + tag, G.strap(low, hock * .75 + np.array((1.02 * s, .02 + dy, .40)) * .25, (0, .3, 1), .34, [(0, (120, 34, 40)), (1, (206, 70, 40))], G.GOLD, .09, 10), studs=False)

    # ---- head: small and round behind the ram
    f = E.Frame((0, -1.45, 6.55), 1.70, (10, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .15, -.15))))
    skull = hull([(.34, .52, .34), (.44, -.12, .54), (.76, .06, .14), (.88, -.30, .06), (.82, -.34, .34), (.42, .46, -.34), (.46, -.40, -.36), (.34, -.50, .36)], True)
    brow = hull([(.12, -.56, .44), (.18, -.78, .34), (.70, -.58, .54), (1.06, .10, .74), (1.00, -.24, .40), (.18, -.70, .24), (.34, -.05, .60)])
    head = F.skin(f(skull, *both(brow)), 200, .05, 1, True).paint(hide)
    head.mark([window(f.at((.5, -.24, .02)), f.to((-.86, .50, .0)), [(-.44, .30), (.06, .36), (.40, .20), (.42, -.16), (.10, -.36), (-.40, -.28)], size=f.k, deep=.9)], MANGO)
    head.mark([window(f.at((.5, -.24, .04)), f.to((-.86, .50, .0)), [(-.34, .20), (.04, .26), (.30, .14), (.30, -.10), (.06, -.24), (-.30, -.18)], size=f.k, deep=.9)], (70, 190, 240))
    E.eyes(b, head, f, (.76, -.40, .17), (-.30, .95, -.06), INK, LIGHT, NIGHT, .92, deep=.7)
    b.put("Head", head)

    # the ram: a tall painted beam, its edge a saw, bands of gold, a carved spiral and a star that glow
    c = curve([(0, -.34, .10), (0, -.90, .20), (0, -1.60, .14), (0, -2.20, -.10), (0, -2.56, -.52), (0, -2.60, -.86)], 10)
    tall, wide = (np.interp(np.linspace(0, 1, 11), [0, .12, .45, .75, .92, 1], v) for v in ([.40, .50, .46, .34, .18, .05], [.40, .43, .38, .27, .14, .04]))
    beak = F.bare(f(loft(c, [(w, t * 1.02, t * .72) for w, t in zip(wide, tall)], 10, (0, 0, 1) if True else 0, square=.80)))
    y0, long = f.at((0, -.4, 0))[1], 2.25 * f.k
    beak.paint(lambda p, n: ramp(BEAK, (y0 - p[:, 1]) / long + .06 * n[:, 2]) * (1 + .10 * n[:, 2:]))
    b.part("BeakGlow", "Head", "glow", glow=LIGHT)
    side = f.to((-1, .0, 0))
    turn_ = [(math.cos(a) * r, math.sin(a) * r) for a, r in zip(np.radians(np.linspace(-90, 560, 14)), np.linspace(.29, .05, 14))]     # a fruit's spiral
    carve = F.stroke(f.at((.4, -.98, .15)), side, turn_, [.062] * 14, size=f.k, deep=1.1)
    carve += F.at(f.at((.4, -1.64, .09)), F.star((0, 0, 0), side, 4, .24 * f.k, .075 * f.k, deep=1.1))
    b.put("BeakGlow", beak.inlay(carve, LIGHT, .05, least=.05))
    b.put("Head", beak, studs=False)
    for y, w in ((-.60, .24), (-1.32, .20), (-1.96, .18)):
        b.put("Head", G.strap(beak, f.at((0, y, .12 + .15 * (y + 1.3) * (y < -1.3))), f.to((0, 1, .12 if y > -1.5 else .30)), w * f.k * .8, G.GOLD, None, .10, 10), studs=False)
    saw = []
    for i, y in enumerate(np.linspace(-.72, -2.02, 8)):
        z = -.17 - .12 * max(0, -1.2 - y) - .20 * max(0, -1.7 - y)
        x = np.interp(-y, [.7, 1.4, 2.05], [.36, .32, .20])
        saw.append(hull([(x - .05, y - .075, z + .06), (x - .05, y + .075, z + .06), (x + .03, y - .075, z + .06), (x + .03, y + .075, z + .06), (x, y + .01, z - (.20 if i % 2 else .28))]))
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", f(*both(*saw)), CREAM)
    # a boss on the ram's back: a horn of wood in rings, and two short ones at the root
    top = G.horn([f.at(q) for q in ((0, -.62, .56), (0, -1.02, .98), (0, -1.62, 1.12), (0, -2.12, .90))], .20 * f.k, [(0, (120, 22, 40)), (.5, (232, 84, 34)), (1, SUN)], 5, socket=MANGO)
    b.put("Head", top, studs=False)
    hinge = (0, -.30, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(hinge)))
    J = f.open(hinge, 17)
    c2 = curve([(0, -.34, -.22), (0, -.90, -.22), (0, -1.55, -.26), (0, -2.05, -.38), (0, -2.30, -.58)], 6)
    lower = F.bare(J(loft(c2, [(w, .06, t) for w, t in zip((.36, .37, .33, .27, .20, .12, .03), (.26, .32, .29, .24, .17, .10, .03))], 8)))
    lower.paint(lambda p, n: ramp([(0, (150, 26, 40)), (.35, (222, 70, 34)), (.62, MANGO), (.72, (52, 38, 60)), (1, (30, 24, 44))], (y0 - p[:, 1]) / long))
    lower.c = [np.array((176, 36, 60), float) if F.normal(q) @ E.tongue_way(27) > .8 else col for q, col in zip(lower.q, lower.c)]
    b.put("Jaw", lower, studs=False)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(*[hull([(x - .05, y - .07, -.24), (x - .05, y + .07, -.24), (x + .03, y - .07, -.24), (x + .03, y + .07, -.24), (x, y, -.06)]) for x, y in ((.29, -.80), (.27, -1.10), (.23, -1.40), (.17, -1.70))])), CREAM)
    b.solid("JawFace", J(loft([(0, -.4, -.18), (0, -1.1, -.15), (0, -1.65, -.24)], [(.16, .05), (.14, .05), (.05, .03)], 6)), (255, 120, 140))
    b.spot("BeakTip", f.at((0, -2.6, -.6)), "Head")

    # ---- a crown of leaves on its head, the tail of leaves
    b.part("Crest", "Head", "part", "ruffle", tuple(f.at((0, .1, .45))))
    b.part("CrestGlow", "Crest", "glow", glow=LIGHT)
    for x, l, a in ((0, 2.5, .0), (.42, 2.1, .0), (-.42, 2.1, .0), (.86, 1.6, .0), (-.86, 1.6, .0)):
        leaf(b, "Crest", lambda q: q, f.at((x * .28, .06 + abs(x) * .16, .48 - abs(x) * .14)), (x * .95, .95, 1.15 - abs(x) * .45), l, .40, LEAF, x == 0, 2 if x == 0 else 0, 5, up=(x * .3, -1, .6), curl=.12)
    b.part("Tail", "Body", "part", "fan", (0, 2.1, 3.1))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    b.put("Tail", H.fan((0, 2.1, 3.05), (0, 1, -.30), 1.9, 3, [(0, INK), (.5, RED), (1, MANGO)], 70), studs=False)
    for x, l in ((0, 3.3), (.62, 2.8), (-.62, 2.8)):
        leaf(b, "Tail", lambda q: q, (x * .3, 2.05, 3.22 - abs(x) * .1), (x, 1.45, -.42), l, .66, LEAF, x == 0, 3 if x == 0 else 0, 6 if x == 0 else 5, up=(x * .3, .3, 1), curl=.10)

    # ---- wings: a bough for an arm, leaves for feathers, in three layers
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        w = "Wing" + tag
        b.part(w, "Body", "part", "flap", (1.05 * s, -.35, 5.15))
        b.part(w + "Glow", w, "glow", glow=LIGHT)
        sh, el, wr, end = (.85, -.30, 5.05), (2.35, .40, 6.10), (3.45, -.20, 7.35), (3.85, -.35, 8.05)
        b.put(w, m(Y.root([sh, el, wr, end], (.40, .34, .26, .12), [(0, INK), (.5, NIGHT), (1, BLUE)], 5, 7, seed=3)), studs=False)
        P = lambda t: np.array([np.interp(t, (0, 1, 2, 3), [q[i] for q in (sh, el, wr, end)]) for i in range(3)])        # noqa: E731
        for i, (t, way, long, wide) in enumerate(((2.9, (.45, .10, 1), 2.5, .58), (2.5, (1.0, .16, .62), 3.1, .66), (2.1, (1.15, .24, .10), 3.35, .70), (1.75, (1.05, .34, -.42), 3.2, .70), (1.3, (.82, .44, -.86), 2.9, .68), (.85, (.52, .52, -1.05), 2.55, .64), (.45, (.24, .56, -1.1), 2.1, .56))):
            leaf(b, w, m, P(t) + (0, .05 + .05 * i, 0), way, long, wide, LEAF, i < 5, 2, 6 if i < 4 else 5, curl=.08, tone=(1, .93)[i % 2])
        for i, (t, way, long) in enumerate(((2.45, (.85, .05, .60), 1.65), (1.75, (.95, .15, -.35), 1.75), (.95, (.50, .25, -.90), 1.6))):
            leaf(b, w, m, P(t) + (0, -.20, .06), way, long, .80, LEAF2, False, 0, 4, curl=.14)
        for i, t in enumerate(np.linspace(2.75, .15, 7)):   # small feathers that hide the arm: red with an orange edge, each over the next one
            a = np.interp(t, (0, 1, 2, 2.75), (-96, -62, -8, 40))
            d = np.array((math.cos(math.radians(a)), -.02, math.sin(math.radians(a))))
            b.put(w, m(H.feather(P(t) - d * .30 + (0, -.34 - .012 * i, .02), d, 1.16 - .16 * (i % 2), .50, [(0, INK), (.42, NIGHT), (.60, RED), (1, MANGO)], (0, -1, .1), shape="covert", thick=.24)), studs=False)
        b.put(w, m(G.claw([np.array(end) + (0, -.05, -.1), (4.0, -.62, 8.35), (4.05, -.95, 8.2)], .12, [(0, INK), (1, SUN)], G.GOLD)), studs=False)
        b.spot(w, (5.2 * s, .6, 7.2), w)
    return b
