"""RingletSeal (Mythic): a reared, roaring walrus of Saturn's rings. Tusks of ice like swords, a floating gold ring round its neck, a ridge of ice down its hunched back.

MOVE: rears its head back (0.0 to 0.6 s), slams both tusks down before it (0.6 to 0.8 s, the body dips), holds, shakes its neck so that the ring whirls (1.0 to 2.0 s).
EFFECT: at 0.8 s deep blue to white ice spikes shoot out of the ground in a fan from TuskL and TuskR, white frost dust; the ring (Ring) sheds gold sparks as it whirls."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, gem, horn, hull, loft, mix, move, stroke, window
from beasts import _face as H
from beasts import _gear as G
from beasts import _ice as I

CREAM, TAN, UMBER, FOLD = (255, 242, 204), (226, 172, 104), (146, 84, 54), (92, 48, 40)
GOLD, BRASS = (255, 200, 60), (214, 138, 28)
LIGHT = (140, 240, 255)


def hide(c, n):
    return mix(mix(TAN, CREAM, np.clip(n[:, 2] * 1.3 + .25, 0, 1)), UMBER, np.clip(-n[:, 2] * 1.1 - .1, 0, 1))


def back(c, n):
    return mix(UMBER, (184, 116, 70), .5 + .5 * n[:, 2])


def gold(c, n):
    return mix(BRASS, GOLD, .45 + .55 * n[:, 2])


def build():
    b = F.Beast("RingletSeal", "Mythic", 7.4, 7.5)

    # ---- body: a mountain of muscle that rears up in front
    b.part("Body", None, "part", "breathe", (0, .3, 1.8))
    spine = [(0, 3.5, .62), (0, 2.7, .82), (0, 1.7, 1.25), (0, .6, 1.75), (0, -.4, 2.45), (0, -1.05, 3.35), (0, -1.45, 4.25), (0, -1.65, 4.75)]
    body = F.skin([loft(spine, [(.42, .36), (.82, .66, .62), (1.26, 1.0, 1.02), (1.52, 1.22, 1.5), (1.50, 1.26, 1.5), (1.22, 1.08, 1.12), (1.0, .92, .92), (.8, .8, .8)], 9, square=.9),
                   *both(blob((.95, -.55, 2.75), (.72, .85, .95), (-20, 0, 0)), blob((.75, 1.3, 1.25), (.7, 1.0, .75)))], 460, .06, 2, True).paint(hide)
    for y, z, q in ((-1.0, 3.75, .62), (-.7, 3.2, .8), (.55, 1.9, .9), (1.35, 1.6, .8), (2.1, 1.25, .62)):          # deep folds in the hide
        body.mark(stroke((0, y, z), (-1, 0, 0), [(-.30 * q, -.95 * q), (-.10 * q, -.3 * q), (-.02, .3 * q), (.24 * q, .85 * q)], (.02, .10, .12, .02)), FOLD)
    # a dark back with a jagged border over the pale flanks
    for (y0, z0), (y1, z1) in zip(((-1.75, 3.75), (-1.0, 3.35), (-.35, 2.45), (.35, 2.35), (.85, 1.55), (1.55, 1.75), (2.0, 1.02), (2.7, 1.12)),
                                  ((-1.0, 3.35), (-.35, 2.45), (.35, 2.35), (.85, 1.55), (1.55, 1.75), (2.0, 1.02), (2.7, 1.12), (3.9, .65))):
        body.mark([window((0, 0, 0), (-1, 0, 0), [(y0, z0), (y1, z1), (y1, 7), (y0, 7)])], (164, 98, 62), **F.ROUND)
    b.put("Body", body)
    belly = [(0, -2.05, 4.1), (0, -1.95, 3.35), (0, -1.75, 2.6), (0, -1.45, 1.85), (0, -1.0, 1.15), (0, -.3, .7)]
    b.solid("Body", F.scutes(belly, [.62, .78, .92, .98, .9, .8], [.24, .22, .2, .2, .2, .1], lambda i: (0, -1, -.25 - .12 * i), .12), lambda c, n: mix(TAN, CREAM, .8 + .5 * n[:, 2]))

    # ---- the ridge: ice that grew out of its back, a great cluster, a middle one, a small one
    I.bed(b, "Body", (0, 1.28, 2.76), (0, .66, 1), 1.95, 8, LIGHT, spread=52, seed=2)
    I.bed(b, "Body", (0, 2.10, 1.92), (0, .85, 1), 1.20, 6, spread=50, seed=5)
    I.bed(b, "Body", (0, 2.85, 1.25), (0, .95, 1), .70, 4, spread=48, seed=3)

    # ---- flippers: the front ones carry the weight, the hind ones lie behind
    for tag, s, dy in (("L", 1, -.18), ("R", -1, .22)):
        m = (lambda q: q) if s > 0 else flip
        hip, elbow, wrist = (1.10, -.65, 2.1), (1.98, -.55 + dy, 1.25), (1.95, -1.05 + dy, .42)
        b.part("LegF" + tag, "Body", "part", "leg", (hip[0] * s, *hip[1:]))
        paddle = hull([(1.5, -.70 + dy, .0), (2.35, -.62 + dy, .0), (1.55, -.8 + dy, .62), (2.25, -.75 + dy, .62), (1.40, -1.9 + dy, 0), (1.45, -1.85 + dy, .30),
                       (2.95, -1.55 + dy, 0), (2.85, -1.5 + dy, .28), (2.2, -2.25 + dy, 0), (2.2, -2.2 + dy, .30)])
        arm = F.skin([m(loft([(.75, -.65, 2.4), hip, elbow, wrist], [(.5, .55), (.72, .74), (.56, .56), (.44, .44)], 8, (0, -1, 0))), m(paddle)], 260, .05, 1).paint(hide)
        arm.mark(stroke((2.0 * s, -.8 + dy, 1.0), (-s, 0, 0), [(-.5, .3), (0, .1), (.5, .25)], (.02, .10, .02)), FOLD, False)
        b.put("LegF" + tag, arm)
        for i, (x, y) in enumerate(((1.52, -1.86), (1.88, -2.10), (2.26, -2.18), (2.62, -1.88), (2.86, -1.54))):
            d = np.array((x - 1.95, y + .9, 0)) / np.linalg.norm((x - 1.95, y + .9))
            p = np.array((x, y + dy, .16)) - d * .12
            I.lock(b, "LegF" + tag, [p * (s, 1, 1), (p + d * .32 + (0, 0, .06)) * (s, 1, 1), (p + d * .62 - (0, 0, .13)) * (s, 1, 1)], .13, I.FROST, up=(0, 0, 1), m=2)
        b.part("LegH" + tag, "Body", "part", "leg", (.45 * s, 3.15, .62))
        fan = F.skin([m(hull([(.12, 2.9, .30), (.72, 2.8, .30), (.15, 2.9, .85), (.68, 2.8, .85), (.35, 3.6, .10), (.95, 3.4, .10), (.4, 3.6, .55), (.92, 3.4, .5)])),
                      *[m(loft([(.6, 3.3, .32), (.6 + .55 * q, 4.1, .24), (.6 + .95 * q, 4.85 - .28 * abs(q), .14)], [(.28, .22), (.26, .14), (.10, .07)], 6)) for q in (-.35, .3, 1.0)]], 130, .05, 1)
        b.put("LegH" + tag, fan.paint(hide))
    b.part("Tail", "Body", "part", "wag", (0, 3.4, .75))
    I.bed(b, "Tail", (0, 3.55, .85), (0, 1.2, .7), .95, 5, spread=44, seed=7)

    # ---- head: broad and low, whisker pads like fists, brows of bone
    P, K = np.array((0, -2.05, 4.95)), 1.30
    h = H.placed(P, K, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, -.05)))
    skull = hull([(.42, .55, .50), (.46, -.40, .56), (.72, .05, .18), (.70, -.48, .06), (.52, .45, -.42), (.50, -.55, -.26)], True)
    snout = hull([(.30, -.40, .46), (.30, -1.02, .30), (.34, -1.22, .06), (.52, -.5, -.14), (.36, -1.05, -.16)], True)
    pads = both(blob((.34, -1.10, -.10), (.38, .40, .36), (0, 0, 12)))
    brow = hull([(.08, -.62, .52), (.14, -.90, .46), (.64, -.58, .60), (.84, -.08, .68), (.74, -.42, .38), (.14, -.84, .30), (.40, -.10, .68)])
    cheek = hull([(.50, -.62, .02), (.86, -.20, .10), (.88, .16, -.22), (.62, -.45, -.34), (.44, -.3, -.1)])
    head = F.skin(h(skull, snout, *pads, *both(brow, cheek)), 480, .04, 1, True).paint(hide)
    H.roof(head, (116, 36, 60), lambda c, n: n[2] < -.6 and c[1] < P[1] - .3 * K and c[2] < P[2] - .05)
    head.mark([window(h((np.array([(0, -1.3, .16)]), []))[0][0][0], (0, 1, 0), [(-.20, .14), (.20, .14), (.10, -.12), (-.10, -.12)], deep=.4)], (70, 34, 34), False)
    for x, z in ((.16, .02), (.34, .08), (.50, -.02), (.26, -.18), (.44, -.22)):                                     # where the whiskers grow
        head.mark([window(P + np.array((x, -1.2, z - .06)) * K, (0, 1, 0), [(-.05, 0), (0, .05), (.05, 0), (0, -.05)], deep=.6)], FOLD)
    H.eyes(b, head, P + np.array((.46, -.62, .22)) * K, (-.50, .84, -.16), LIGHT, UMBER, size=1.05)
    b.part("HeadFace", "Head", "face")
    for x, z, d in ((.60, .02, .75), (.62, -.16, .85), (.56, -.32, .72)):                                            # bristles, thick as thorns
        b.solid("HeadFace", h(*both(horn([(x, -1.18, z), (x + d * .5, -1.42, z + .02), (x + d, -1.30, z - .22)], .055, 4, 3, up=(0, 0, 1), full=.4))), (255, 252, 240))
    # tusks: two swords of ice, gold bands where they leave the lip
    for s, tag in ((1, "L"), (-1, "R")):
        path = [np.array(p) * (s, 1, 1) for p in ((.30, -1.12, -.20), (.42, -1.38, -.85), (.50, -1.42, -1.55), (.46, -1.18, -2.30))]
        t = h(horn(path, .235, 6, 7, up=(0, 1, 0), flat=.8, full=.55))[0]
        b.solid("Head", [t], I.tone(P + path[0] * K, P + path[-1] * K, .42, .0, 1.0))
        b.solid("Head", h(loft([np.array((.31 * s, -1.16, -.34)), np.array((.36 * s, -1.28, -.58))], [(.29, .26), (.27, .24)], 7, (0, 1, 0))), gold)
        b.spot("Tusk" + tag, P + path[-1] * K, "Head")
    # a crown of ice on the brow, out of one bed
    I.bed(b, "Head", h((np.array([(0, .10, .58)]), []))[0][0][0], (0, .22, 1), 1.55, 7, spread=58, wide=.18, seed=4)
    # jaw: a short wide roar between the tusks
    hinge = np.array((0, -.20, -.26))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(34, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.46, -.05, -.22), (.42, -.10, -.62), (.24, -.98, -.28), (.22, -1.02, -.46), (.18, -.85, -.68)], True)), 130, .04, 1, True).paint(hide)
    a = math.radians(38)
    b.put("Jaw", H.roof(jaw, (200, 60, 84), lambda c, n: n @ np.array((0, -math.sin(a), math.cos(a))) > .8))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*H.teeth((.10, -.92, -.30), (.30, -.42, -.24), 4, -.20, .06)), (255, 252, 240))
    b.solid("HeadFace", h(*H.teeth((.12, -1.06, -.30), (.48, -.45, -.22), 4, .20, .06)), (255, 252, 240))

    # ---- the ring of Saturn round its neck: gold segments, ice between them; a torc on the neck itself
    mid = np.array((0, -1.42, 4.02))
    b.part("Ring", "Head", "part", "spin", tuple(mid))
    b.part("RingGlow", "Ring", "glow", glow=LIGHT)
    count = 12
    for i in range(count):
        g = [2 * math.pi * (i + q) / count for q in (.07, .5, .93)]
        ring = lambda r, z: [mid + (math.sin(x) * r, -math.cos(x) * r, z) for x in g]                               # noqa: E731
        b.solid("Ring", [hull(ring(1.22, .08) + ring(1.22, -.08) + ring(1.42, .15) + ring(1.42, -.15) + ring(1.62, .05) + ring(1.62, -.05))], gold)
        x = 2 * math.pi * i / count
        d = np.array((math.sin(x), -math.cos(x), 0))
        if i % 2 == 0:
            b.solid("RingGlow", [gem(mid + d * 1.62, d, 4, .19, .08, .08)], LIGHT)
    b.spot("Mouth", P + np.array((0, -1.0, -.5)) * K, "Head")
    b.spot("Ring", mid, "Ring")
    b.spot("Back", (0, .2, 4.2), "Body")
    # ---- what a long life left on it: a broken harpoon in the back, barnacles, snow on the shoulders
    b.put("Body", G.spear((1.08, .98, 2.62), (-.52, .10, -.85), 2.5, metal=G.GOLD, wrap=(150, 34, 60)), G.arrow((-1.18, 1.05, 2.05), (.75, -.15, -.6), 1.1, broken=True),
          G.barnacles(body, [(1.30, .95, 1.85), (-1.42, .30, 2.0), (-.95, 1.9, 1.35), (1.0, 2.0, 1.2)], .21, ((0, (92, 128, 190)), (1, (240, 250, 255)))), studs=False)
    for s, tag, dy in ((1, "L", -.18), (-1, "R", .22)):     # gold rings on the front flippers
        b.solid("LegF" + tag, [loft([(1.98 * s, -.72 + dy, .92), (1.97 * s, -.80 + dy, .76), (1.96 * s, -.88 + dy, .60)], [.50, .57, .50], 8, (0, -1, 0))], gold)
    return b
