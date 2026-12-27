"""TidepoolPlatypus (Celestial): a platypus drake that carries a tide pool full of starlight in a ring of rocks on its hump. A bill like the blade of an axe,
venom spurs that glow on its heels, a mantle of wet fur, and over its back it holds the armoured beaver tail like a hammer.
MOVE: it presses its bill to the ground and lifts the tail as high as it goes (0 to 0.6 s), slaps it down behind itself (0.75 s), the whole body jumps a little
(0.75 to 1.0 s), water slops out of the pool; it shakes its fur and lifts the bill (1.0 to 1.9 s).
EFFECT: where the tail hits (TailTip) a wall of blocky water rises (60, 150, 196 with crests of 255, 236, 140), 1.5 times its height, runs outward and falls; stars
of light jump out of Pool with it and fall back in; the seams of the tail flash at the slap."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s15_sea as Y  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, hull, loft, mix, window  # noqa: E402

BLUE, SKY, DEEP, NIGHT = (44, 134, 196), (112, 200, 232), (22, 70, 134), (18, 34, 84)
ORANGE, AMBER, RUST, CREAM = (255, 160, 48), (255, 206, 100), (190, 84, 34), (255, 246, 214)
GLOW, MAW = (255, 236, 130), (120, 30, 62)
FUR = [(0, NIGHT), (.45, DEEP), (.80, BLUE), (1, (150, 220, 240))]
HORN = [(0, RUST), (.4, ORANGE), (1, CREAM)]
hide = X.shade(SKY, BLUE, DEEP)
bill = X.shade(AMBER, ORANGE, RUST)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (130, 200), w=1.45, l=1.55, h=.40, toes=5, claw=1.25)
    up.paint(hide)
    low.paint(hide)
    low.mark(F.below(.78), ORANGE, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, CREAM)
    k, w, h = np.array(knee, float), np.array(hock, float), np.array(hip, float)
    s = np.sign(h[0])
    # webs that stand out between the claws
    x, y = foot
    b.solid("Shin" + tag, [hull([(x + a * 1.45 * .39 + d, y - 1.55 * q, z) for d, q, z in ((-.20, .30, .05), (.20, .30, .05), (0, .66, .02), (-.20, .30, .17), (.20, .30, .17), (0, .62, .09))]) for a in (-.75, -.25, .25, .75)], AMBER)
    b.solid("Shin" + tag, [M.hoop(k * .30 + w * .70, w - k, r[2] * 1.18, .07, .09, 10, bevel=1), M.hoop(k * .08 + w * .92, w - k, r[2] * 1.12, .06, .07, 10, bevel=1)], bill)
    ring = lambda t, q: [h * (1 - t) + k * t + (s * q * math.sin(a), -q * math.cos(a), 0) for a in np.linspace(.2, math.pi - .2, 5)]          # noqa: E731
    b.put("Leg" + tag, Hr.fur(up, [ring(.95, .7), ring(.45, .9)], (0, .35, -1), .95, 4, FUR, "tuft", 3), studs=False)
    if tag[0] == "H":                                       # the venom spur
        b.part("Shin" + tag + "Glow", "Shin" + tag, "glow", glow=GLOW)
        p = w + (.18 * s, .22, .10)
        path = [p, p + (.42 * s, .38, .10), p + (.62 * s, .95, .52), p + (.50 * s, 1.25, 1.05)]
        g = G.horn(path, .22, HORN, 3, socket=DEEP)
        c = curve(path, 12)
        b.put("Shin" + tag, g, studs=False)
        b.solid("Shin" + tag + "Glow", [loft([c[8], c[9], c[12] + (c[12] - c[11]) * .8], [.10, .15, 0], 5, (1, 0, 0))], GLOW)
        b.spot("Spur" + tag[1], c[12], "Shin" + tag)


def build():
    b = F.Beast("TidepoolPlatypus", "Celestial", 8.0, 9.5)
    b.part("Body", None, "part", "breathe", (0, .2, 2.8))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    line = [(0, -2.0, 2.72), (0, -1.35, 2.68), (0, -.5, 2.86), (0, .4, 3.0), (0, 1.3, 2.84), (0, 2.05, 2.55), (0, 2.5, 2.42)]
    r = [(.86, .84, .84), (1.18, .98, 1.10), (1.30, 1.10, 1.22), (1.32, 1.14, 1.24), (1.20, 1.0, 1.06), (.92, .78, .80), (.60, .56, .56)]
    body = F.skin([loft(line, r, 10, square=.92), *both(blob((.86, -1.15, 3.0), (.58, .82, .72)), blob((.82, 1.45, 2.7), (.62, .85, .85)))], 270, .06, 2, True).paint(hide)
    for y in np.arange(-1.9, 2.5, .55):
        body.mark([window((0, y, 2.10), (-1, 0, 0), [(-.28, 0), (.28, 0), (.28, -2), (-.28, -2)]), window((0, y, 2.10), (-1, 0, 0), [(-.28, -.02), (.28, -.02), (.05, .26)])], CREAM, **F.ROUND)
    b.put("Body", body)
    flank = lambda y, z: [(1.4, y, z), (1.25, y - .1, z + .75), (.65, y - .1, 4.3)]                              # noqa: E731
    b.put("Body", Hr.fur(body, [flank(.05, 2.75), flank(-1.05, 2.65)], (0, 1, -.38), 2.5, 4, FUR, "lock", 2, both=True, thick=.34, full=1.6), studs=False)
    for s in (1, -1):                                       # stars that shine through its hide, a stream of them down each flank
        for y, z, q in ((1.15, 2.55, .24), (1.62, 3.05, .17), (1.95, 2.45, .15), (.75, 2.15, .14), (2.25, 2.85, .11)):
            a, o = G.spot(body, (0, y, 2.6), (0, 1, 0), s * (90 - math.degrees(math.atan2(z - 2.6, 1.1))), .2)
            b.solid("BodyGlow", [gem(a + o * .03, o, 4, q, q * .30, .05)], GLOW)

    # ---- the pool: rocks in a ring, light that stands in it, what lives in it
    P = np.array((0, .30, 4.02))
    b.solid("Body", [loft([P + (0, 0, z) for z in (-.55, -.10, .22)], [(1.12, 1.30), (1.22, 1.40), (1.02, 1.18)], 10, (0, 1, 0))], X.shade((150, 166, 200), (96, 110, 154), (52, 60, 100)))
    for i in range(9):
        a = 2 * math.pi * i / 9
        q = (.52, .38, .46, .34, .56, .40)[i % 6]
        p = P + (1.14 * math.sin(a), -1.32 * math.cos(a), .20 + .12 * (i % 3))
        b.solid("Body", [X.rock(p, q, i + 3, (1, 1, 1.15), 12, (0, 0, 40 * i))], lambda c, n, k=i: mix((92, 104, 150) if k % 2 else (118, 132, 176), (206, 218, 236), np.clip(n[:, 2], 0, 1) * .8))
    b.part("PoolGlow", "Body", "glow", "bob", tuple(P), GLOW)
    b.solid("PoolGlow", [loft([P + (0, 0, z) for z in (.05, .36, .40)], [(.90, 1.06), (.92, 1.08), (.80, .96)], 10, (0, 1, 0))], GLOW)
    b.solid("PoolGlow", [gem(P + (x, y, z), (0, -.8, .5), 4, q, q * .28, .07, t) for x, y, z, q, t in ((.0, -.1, 1.55, .38, 0), (.55, .35, 1.15, .22, 12), (-.50, .1, 1.0, .20, -8), (.15, .6, 2.05, .18, 0))], GLOW)
    CORAL = [(0, (200, 50, 70)), (1, (255, 120, 100))]
    for at_, w, q, sd in (((-.95, .75, .30), (-.45, .35, 1), .62, 3), ((.98, .55, .30), (.5, .2, 1), .46, 8)):
        b.put("Body", Y.tree(P + at_, w, (.4, 1, 0), q, .13, 2, CORAL, [(0, (255, 214, 190)), (1, CREAM)], 38, seed=sd), studs=False)
    b.put("Body", Y.seastar(P + (.62, -1.22, .62), (.45, -1, .55), .46, HORN, dots=CREAM), studs=False)
    b.put("Body", Y.spire(P + (-.72, -1.15, .48), (-.35, -.25, 1), .85, .30, [(0, (255, 206, 180)), (1, CREAM)], 4, 6), studs=False)
    b.put("Body", Y.shell(P + (.05, 1.38, .15), (0, 1, .35), (0, 0, 1), .85, [(0, RUST), (.5, AMBER), (1, CREAM)], 5, 150, .25, 0, .07, rows=2), studs=False)
    for s, y in ((1, -.55), (-1, .5)):                      # it runs over: a fall of light down the flank
        q = np.array((1.12 * s, y, 4.1))
        b.solid("BodyGlow", [loft([q, q + (.22 * s, 0, -.10), q + (.36 * s, 0, -.55), q + (.40 * s, .04, -1.05)], [(.17, .06), (.15, .07), (.10, .06), 0], 5, (s, 0, .2))], GLOW)

    leg(b, "FL", (1.02, -1.25, 2.55), (1.55, -1.15, 1.62), (1.55, -1.85, .82), (1.62, -2.30), ((.60, .72), .46, .38))
    leg(b, "FR", (-1.02, -1.25, 2.55), (-1.55, -.70, 1.62), (-1.52, -1.05, .82), (-1.58, -1.40), ((.60, .72), .46, .38))
    leg(b, "HL", (.98, 1.45, 2.50), (1.50, .95, 1.55), (1.45, 1.90, .88), (1.52, 1.62), ((.62, .84), .48, .36))
    leg(b, "HR", (-.98, 1.45, 2.50), (-1.50, 1.10, 1.55), (-1.45, 2.10, .88), (-1.52, 1.84), ((.62, .84), .48, .36))

    # ---- head and bill
    H = E.Frame((0, -2.35, 3.05), 1.42, (8, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .2, 0))))
    skull = hull([(.52, .55, .62), (.66, .45, -.10), (.50, -.40, .60), (.76, -.05, .22), (.66, -.62, .16), (.62, -.60, -.14), (.60, .4, -.42)], True)
    brow = hull([(.08, -.62, .46), (.14, -.86, .42), (.62, -.72, .52), (.92, -.02, .72), (.78, -.38, .36), (.12, -.80, .28), (.36, -.12, .70)])
    cheek = hull([(.58, -.66, .02), (.88, -.20, .12), (.94, .22, -.06), (.76, .05, -.40), (.56, -.50, -.18)])
    head = F.skin(H(skull, *both(brow, cheek)), 250, .045, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MAW, .55, -.2, .1)
    head.mark([window(H.at((.70, -.30, -.02)), H.to((-.9, .5, 0)), [(-.34, .02), (.0, .16), (.40, .20), (.34, -.12), (-.1, -.16)], deep=.7, size=1.4)], CREAM)
    E.eyes(b, head, H, (.50, -.66, .27), (-.44, .89, -.10), NIGHT, GLOW, DEEP, 1.12)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    # the bill: thin, very broad, its edge ground like an axe
    out = [(.0, -2.36), (.46, -2.30), (.86, -2.06), (1.04, -1.66), (.92, -1.24), (.66, -.86), (.58, -.52)]
    lobe = lambda z0, z1, k, h: hull([(x * s, y, z0) for x, y in out for s in (1, -1)] + [(x * s * k, -.52 + (y + .52) * (.94 * k + .04), z1) for x, y in out for s in (1, -1)] + [(x * s, y, h) for x, y in ((.40, -.55), (.20, -1.1)) for s in (1, -1)])       # noqa: E731
    b.put("Head", F.bare(H(lobe(-.06, .10, .84, .34))).paint(bill), studs=True)
    b.solid("Head", H(hull([(x * s, y, z) for x, y in out for s in (1, -1) for z in (-.15, -.05)])), (255, 236, 184))                # the edge
    b.solid("Head", H(hull([(.34, -.46, .40), (.40, -.55, .10), (.26, -.98, .30), (.32, -.98, .10), (.12, -.55, .52), (.08, -1.36, .22)], True)), X.shade((255, 176, 80), (226, 106, 36), RUST))   # its shield
    b.solid("HeadFace", H(*both(hull([(.14, -1.86, .15), (.30, -1.76, .16), (.12, -1.66, .20), (.27, -1.60, .20), (.2, -1.75, .24)]))), RUST)
    for x0, x1, y1 in ((.40, .52, -1.98), (.58, .76, -1.72)):    # ribs that run to the edge, like those of a shell
        b.solid("Head", H(*both(loft([(x0, -.95, .20), ((x0 + x1) / 2, (y1 - .95) / 2, .19), (x1, y1, .10)], [(.03, .05), (.055, .06), (.02, .03)], 5))), X.shade((255, 232, 160), (250, 180, 70), RUST))
    b.solid("HeadFace", H(*X.teeth([(0, -2.28, -.13), (.44, -2.22, -.13), (.82, -1.98, -.13), (.98, -1.62, -.13), (.84, -1.20, -.13)], 9, (.20, .16), (.085, .07), 0, .1, -1, m=1)), CREAM)
    hinge = (0, -.35, -.18)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 21)
    low = [(.0, -2.10), (.40, -2.05), (.74, -1.84), (.88, -1.50), (.76, -1.10), (.56, -.70), (.52, -.30)]
    jaw = F.bare(J(hull([(x * s, y, -.20) for x, y in low for s in (1, -1)] + [(x * s * .84, -.3 + (y + .3) * .88, -.36) for x, y in low for s in (1, -1)] + [(.3, -.4, -.50), (-.3, -.4, -.50)]))).paint(bill)
    E.maw(jaw, H, E.tongue_way(21), MAW, .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*X.teeth([(0, -2.03, -.21), (.38, -1.98, -.21), (.70, -1.78, -.21), (.83, -1.48, -.21), (.72, -1.10, -.21)], 8, (.18, .14), (.08, .065), 0, .1, 1, m=1)), CREAM)
    b.solid("JawFace", J(loft([(0, -.4, -.18), (0, -1.0, -.12), (0, -1.55, -.13), (0, -1.80, -.17)], [(.40, .06), (.42, .08), (.32, .07), (.14, .03)], 7)), (240, 104, 120))
    # ears of fur, a ruff that frames the face, a medal of shell on a rope of pearls
    ruff = [H.at((.10, .22, .84)), H.at((.72, .20, .66)), H.at((.98, .20, .10)), H.at((.86, .18, -.42))]
    core = Hr.volume([H.at((0, .05, .10)), H.at((0, .50, .08)), H.at((0, 1.05, .0))], [(1.10, 1.10), (1.36, 1.30), (1.20, 1.10)], NIGHT)
    b.put("Head", core, Hr.face(core, ruff, 5, 1.55, FUR, out=.75, back=.95, seed=4)[0], studs=False)
    necklace = [(1.28 * math.sin(a), -2.10 - .62 * math.cos(a), 2.42 - .72 * math.cos(a)) for a in np.radians(np.linspace(-100, 100, 9))]
    b.put("Body", Y.pearls(necklace, .13, 17, n=5), studs=False)
    b.put("Body", Y.shell((0, -2.92, 1.98), (0, -1, -.10), (0, 0, -1), .72, [(0, RUST), (.5, AMBER), (1, CREAM)], 5, 150, .28, 0, .08, rows=2), studs=False)

    # ---- the tail: it stands over the back like a hammer
    path = curve([(0, 2.25, 2.55), (0, 3.20, 2.45), (0, 4.10, 3.05), (0, 4.45, 4.15), (0, 4.40, 5.30), (0, 4.05, 6.45), (0, 3.55, 7.15)], 12)
    b.part("Tail", "Body", "part", "swish", tuple(path[0]))
    s1 = F.skin([blob(path[0], (.60, .58, .58)), loft(path[:7], [(q, q) for q in np.linspace(.62, .42, 7)], 8, (0, -.5, 1))], 170, .05).paint(hide)
    b.put("Tail", s1)
    for i, q in ((2, 1.0), (3, .72), (4, 1.0), (5, .72)):        # rings of horn, large and small
        b.solid("Tail", [M.hoop(path[i], path[i + 1] - path[i - 1], np.linspace(.62, .42, 7)[i] * 1.0, .10 * q + .02, .13 * q, 10, bevel=.6)], bill)
    b.part("Tail2", "Tail", "part", "sway", tuple(path[6]))
    b.part("Tail2Glow", "Tail2", "glow", glow=GLOW)
    w = [(.42, .40), (.86, .34), (1.30, .34), (1.52, .32), (1.46, .28), (1.08, .22), (.55, .14)]
    pad = F.skin([loft(path[6:], w, 10, (0, -1, .15), square=.9)], 130, .06, 1, True).paint(X.shade(DEEP, NIGHT, NIGHT))
    c0 = np.array(path[6:])
    seeds = [c0[0] + (c0[-1] - c0[0]) * t + np.array((x, 0, 0)) + np.array((0, .28 * math.sin(math.pi * t) + e, 0)) for i, t in enumerate(np.linspace(.14, 1.0, 5)) for x in ((-1.2, -.42, .42, 1.2) if i % 2 else (-.82, 0, .82)) for e in (-.35, .35)]
    face = lambda p, n: abs(n[1]) + abs(n[2]) * .5 > .55                                                        # noqa: E731
    armour = pad.plates(seeds, lambda i, p, n: mix(mix(ORANGE, AMBER, np.clip(n[2] * .6 + .3, 0, 1)), RUST, .22 * (i % 3)), .11, .16, .8, keep=face)
    lit = [face(q.mean(0), F.normal(q)) and abs(q.mean(0)[0]) < 1.25 for q in pad.q]
    b.put("Tail2Glow", F.Skin([q for q, o in zip(pad.q, lit) if o], [c for c, o in zip(pad.c, lit) if o]))
    b.put("Tail2", F.Skin([q for q, o in zip(pad.q, lit) if not o], [c for c, o in zip(pad.c, lit) if not o]), armour)
    for i in range(1, 7):                                   # blades round its edge, large, middle, small
        t = Y.unit(path[6 + min(i + 1, 6)] - path[6 + i - 1])
        k = (1.0, .62, .8)[i % 3]
        f = G.fin(path[6 + i] + (w[i][0] * .92, 0, 0), np.array((1.0, 0, 0)) + t * (.45 + .25 * max(0, i - 3)), t, .85 * k, .30 * k + .06, HORN, "blade", .5)
        b.put("Tail2", f, G.mirror(f), studs=False)
    b.put("Tail2", G.fin(path[12] - (path[12] - path[11]) * .3, path[12] - path[11], (1, 0, 0), .95, .36, HORN, "leaf", .5), studs=False)
    b.spot("TailTip", path[11], "Tail2")
    b.spot("Pool", P + (0, 0, .6), "PoolGlow")
    b.spot("Mouth", H.at((0, -1.8, -.3)), "Head")
    return b
