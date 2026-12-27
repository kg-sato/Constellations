"""EarthdiverBeaver (Eternal): the shaper of the first land. It dived to the ground of the endless water and came up with the earth on its back: an island with
grass, standing stones and a tree in blossom. Teeth like chisels, tusks in rings of gold, and a tail of stone plates with green light in every crack.

MOVE: 2.2 s. 0 to .6 the stone tail (Tail, Tail2) rises high over the island; .6 to .8 it comes down with its whole weight and the front of the body lifts off the
ground; .8 it hits, everything on the back jumps once (Tree, Rocks); .9 to 1.6 it leans forward and growls; 2.2 rest.
EFFECT: from TailTip a ring of green light (128, 246, 112) runs through the ground; behind it land rises: six blocks of earth with grass on top push up in a half
circle, the ones at PawL and PawR first, a flower opens on each, and they sink back when it rests; clods and rose petals fall from Tree."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, window
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s12_zodiac as Z
from beasts import _s16_dawn as D

A = np.array
FUR_D, FUR, FUR_L, CREAM = (112, 50, 34), (204, 112, 50), (255, 178, 92), (255, 234, 192)
ROCK, SLATE, PALE = (92, 82, 124), (142, 130, 170), (206, 198, 222)
GRASS, MEADOW, MOSS = (112, 208, 74), (190, 244, 110), (44, 124, 70)
ROSE, PETAL = (255, 116, 158), (255, 214, 224)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
LIGHT = (132, 255, 116)
hide = D.tone(FUR_D, FUR_L, .44, .58)
HAIR = [(0, FUR_D), (.42, FUR), (1, FUR_L)]
STONE = [(0, ROCK), (.5, SLATE), (1, PALE)]
stone = D.tone(ROCK, PALE, .42, .55)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (120, 220), (.10, .30), w=1.75, l=2.0, h=.66, toes=4, claw=1.5)
    s = 1 if hip[0] > 0 else -1
    b.leg(tag, hip, knee, up.paint(hide), low.paint(lambda c, n: mix(hide(c, n), A((74, 38, 44), float), np.clip(1.25 - c[:, 2] * 1.1, 0, 1))))
    b.solid("Shin" + tag, claws, stone)
    h, k, w = (A(p, float) for p in (hip, knee, hock))
    b.put("Leg" + tag, H.fur(up, [[k + (.5 * s, -.5, .25), k + (.6 * s, .0, .25), k + (.5 * s, .55, .25)], [h * .55 + k * .45 + (.6 * s, -.7, .1), h * .55 + k * .45 + (.7 * s, .0, .1), h * .55 + k * .45 + (.6 * s, .7, .1)]], (0, .40, -1), 1.15, 4, HAIR, "tuft", 3 + ord(tag[0]), thick=.46, lift=1.2, curl=.08), studs=False)
    d = D.unit(k - w)
    p = k * .30 + w * .70
    part = F.Skin([q for q in low.q if np.linalg.norm(q.mean(0) - p) < .75])
    b.put("Shin" + tag, G.strap(part, p, d, .30, G.GOLD, None, .12, 9, round_=True), studs=False)
    b.spot("Paw" + tag[1] if tag[0] == "F" else "Heel" + tag[1], (foot[0], foot[1] - .9, .1), "Shin" + tag)


def build():
    b = F.Beast("EarthdiverBeaver", "Eternal", 8.0, 10.5)

    # ---- body: as broad as a hill
    b.part("Body", None, "part", "breathe", (0, .3, 2.8))
    spine = [(0, -2.25, 3.05), (0, -1.55, 3.05), (0, -.45, 3.10), (0, .75, 3.00), (0, 1.75, 2.80), (0, 2.50, 2.55), (0, 2.95, 2.45)]
    wide = [(1.20, 1.15), (1.78, 1.50), (2.02, 1.62), (2.06, 1.60), (1.86, 1.42), (1.30, 1.05), (.70, .60)]
    body = F.skin([loft(spine, wide, 9, square=.92), *both(blob((1.35, -1.35, 3.25), (.85, 1.0, 1.05)), blob((1.32, 1.45, 2.75), (.90, 1.10, .98)))], 260, .07, 2, True).paint(hide)
    b.put("Body", body)
    for z, y0, y1, n, long, style in ((2.30, -.30, 2.45, 8, 1.55, "lock"), (3.00, -.35, 2.30, 7, 1.60, "lock"), (3.75, -.35, 1.95, 6, 1.45, "tuft")):      # three rows of long locks, the upper ones over the lower
        line = [(2.3 - .28 * abs(q - .35), y0 + (y1 - y0) * q, z - .12 * q) for q in np.linspace(0, 1, 5)]
        b.put("Body", H.row(body, line, (0, .62, -1), n, long, HAIR, style, int(z * 10), True, full=1.50, thick=.50, lift=1.5, curl=.10, sway=.10, cling=.45)[0], studs=False)
    b.put("Body", H.fur(body, [[(1.1, -2.1, 2.2), (.5, -2.4, 2.1), (0, -2.5, 2.05)], [(1.3, -2.1, 3.0), (.6, -2.6, 2.9), (0, -2.7, 2.85)]], (0, .15, -1), 1.25, 3, [(0, FUR), (.45, FUR_L), (1, CREAM)], "lock", 6, True, thick=.45), studs=False)
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    for y in (-.62,):                                       # the girth that ties the island on
        for part, s in zip(("Body", "BodyGlow"), G.split(G.belt(body, (0, y, 3.05), (0, 1, 0), .52, [(0, (84, 40, 74)), (1, (150, 76, 124))], G.GOLD, None, LIGHT, (76, -76, 112, -112)), LIGHT)):
            b.put(part, s, studs=False)
    front, hind = ((.82, .95), .62, .50), ((.90, 1.20), .66, .50)
    leg(b, "FL", (1.45, -1.40, 2.75), (1.85, -1.10, 1.75), (1.72, -1.72, .95), (1.75, -2.10), front)
    leg(b, "FR", (-1.45, -1.40, 2.75), (-1.85, -.80, 1.75), (-1.72, -1.15, .95), (-1.75, -1.40), front)
    leg(b, "HL", (1.38, 1.55, 2.50), (1.90, .95, 1.75), (1.72, 1.95, 1.0), (1.78, 1.55), hind)
    leg(b, "HR", (-1.38, 1.55, 2.50), (-1.90, 1.25, 1.75), (-1.72, 2.45, 1.0), (-1.78, 2.15), hind)

    # ---- the island: layers of stone, a crown of grass that hangs over the edge
    c = A((0, .45, 0))
    ring = lambda z, w, l, e=0.0: [c + A((math.cos(a) * w * (1 + e * math.sin(3 * a + z)), math.sin(a) * l * (1 + e * math.sin(3 * a + z)), z)) for a in np.linspace(0, 2 * math.pi, 12)[:-1]]     # noqa: E731
    b.put("Body", G.solid([ring(4.05, 1.45, 1.70, .06), ring(4.42, 1.90, 2.15, .08), ring(4.50, 1.78, 2.02, .08), ring(4.92, 2.22, 2.48, .09), ring(5.0, 2.10, 2.36, .09), ring(5.32, 2.34, 2.62, .08), ring(5.36, 1.6, 1.8)],
                           lambda i, k: G.ink(STONE, (.05, .10, .30, .28, .55, .50, .8, .8)[i + 1], 1 - .10 * (k % 2))), studs=False)
    b.put("Body", G.solid([ring(5.22, 2.38, 2.66, .08), ring(5.44, 2.44, 2.72, .08), ring(5.62, 2.10, 2.36, .08), ring(5.74, 1.10, 1.25)], lambda i, k: G.ink([(0, MOSS), (.5, GRASS), (1, MEADOW)], (.2, .45, .75, .95, .95)[min(i + 1, 4)], 1 - .07 * (k % 2))), studs=False)
    for i in range(11):                                     # sods that hang down
        a = 2 * math.pi * i / 11 + .2
        p, l = c + A((math.cos(a) * 2.42, math.sin(a) * 2.70, 5.42)), (.95, .55, .75)[i % 3]
        t = A((-math.sin(a), math.cos(a), 0)) * .34
        o = A((math.cos(a), math.sin(a), 0))
        b.solid("Body", [hull([p + t - o * .2, p - t - o * .2, p + t + o * .10, p - t + o * .10, p + t * .6 + o * .08 - (0, 0, l * .6), p - t * .6 + o * .08 - (0, 0, l * .6), p - o * .05 - (0, 0, l), p + o * .14 - (0, 0, l * .4)])], D.tone(MOSS, MEADOW, .45, .6))
    for i, (x, y, tall, w, lean) in enumerate(((-1.25, -.75, 1.95, .40, -.10), (-1.62, .55, 1.40, .34, -.16), (1.35, -1.05, 1.25, .34, .12))):     # standing stones with star signs
        o, u = A((x, y, 5.50)), D.unit((lean, .02, 1))
        s = D.unit(np.cross((0, -1, 0), u))
        b.put("Body", F.bare([hull([o + s * a * w * k + u * h + A((0, e * w * .55 * k, 0)) for h, k in ((-.2, 1.1), (tall * .8, .92), (tall, .58)) for a in (-1, 1) for e in (-1, 1)])]).paint(stone), studs=False)
        for y in (-1, 1):
            b.solid("BodyGlow", D.sign(("moon", "drop", "star")[i], o + u * tall * .50 + (0, y * w * .56, 0), (0, y, 0), u, w * 1.75), LIGHT)
    # the first tree, in blossom
    b.part("Tree", "Body", "part", "sway", (.35, 1.05, 5.6))
    trunk = curve([(.35, 1.05, 5.45), (.10, .95, 6.35), (.45, .90, 7.15), (.25, .75, 7.95)], 7)
    WOOD = D.tone((84, 48, 52), (176, 116, 84), .5, .6)
    b.solid("Tree", [loft(trunk, [.50, .36, .30, .27, .25, .22, .19, .14], 7, (0, 1, 0)), loft([trunk[4], (1.10, .75, 7.55), (1.55, .70, 7.95)], [.18, .14, .08], 5, (0, 1, 0)), loft([trunk[3], (-.55, 1.15, 7.15), (-1.05, 1.25, 7.65)], [.17, .13, .08], 5, (0, 1, 0)),
                     *[loft([trunk[0] + (0, 0, .15), trunk[0] + (math.cos(a) * .55, math.sin(a) * .55, .02), trunk[0] + (math.cos(a) * .95, math.sin(a) * .95, -.05)], [.20, .14, .05], 5) for a in (.3, 2.2, 3.9, 5.2)]], WOOD)
    leaves = F.skin([blob((.25, .75, 8.55), (1.30, 1.25, .82)), blob((1.55, .65, 8.25), (.82, .84, .58)), blob((-1.10, 1.25, 8.05), (.88, .86, .60)), blob((.10, -.15, 8.15), (.76, .74, .52)), blob((.35, 1.75, 8.20), (.80, .78, .54)), blob((.75, .70, 9.10), (.72, .72, .46))], 300, .08, 1)
    b.put("Tree", leaves.paint(D.tone((214, 60, 120), PETAL, .42, .62)), studs=False)
    for i, (x, y, z) in enumerate(((1.2, -.35, 8.55), (-.5, -.5, 8.75), (-1.55, .65, 8.35), (1.95, .9, 8.65), (.2, .1, 9.35), (.6, -.55, 8.35), (-.6, 2.0, 8.6))):
        b.put("Tree", *[G.fin((x, y, z), D.unit(A((x - .2, y - .7, 1.2 * (z - 8.2)))) * .5 + A((math.cos(a), math.sin(a), .2)), (0, 0, 1), .34, .15, [(0, ROSE), (1, (255, 255, 250))], "leaf", .4) for a in np.arange(5) * 1.2566][:4], studs=False)
    b.spot("Tree", (.3, .7, 8.6), "Tree")
    b.put("Body", G.vine(F.Skin(body.q), [(-2.0, -1.2, 4.0), (-2.2, -.2, 3.2), (-2.0, .9, 2.6), (-1.7, 1.9, 2.9)], .075, [(0, MOSS), (1, GRASS)], 6, ROSE, 2), studs=False)
    # clods of earth that float round it
    b.part("Rocks", "Body", "part", "orbit", (0, .3, 4.6))
    for i, (r, z, q) in enumerate(((3.35, 5.3, .46), (3.55, 6.2, .34), (3.30, 4.6, .38), (3.60, 6.9, .28))):
        a = i * 1.75 + .4
        o = A((math.cos(a) * r, .3 + math.sin(a) * r, z))
        rnd = np.random.default_rng(i)
        b.solid("Rocks", [hull([o + A((math.cos(t) * q * k, math.sin(t) * q * k, h * q)) for h, k in ((-.05, 1), (-.5, .75), (-1.1, .25)) for t in np.linspace(0, 2 * math.pi, 7)[:-1] + rnd.uniform(0, .5)])], stone)
        b.solid("Rocks", [loft([o + (0, 0, h * q) for h in (-.10, .16, .32)], [q * 1.12, q * 1.12, q * .80], 7, (0, 1, 0))], D.tone(MOSS, MEADOW, .5, .5))

    # ---- head: broad as a door, brow of clay marks, chisels of gold
    P, K = A((0, -2.75, 3.95)), 2.0
    h = _face.placed(P, K, (6, 0, 0))
    at = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(at(0, .3, -.1)))
    b.part("HeadFace", "Head", "face")
    skull = hull([(.46, .50, .42), (.52, -.22, .54), (.72, .06, .12), (.70, -.38, .0), (.52, .46, -.40), (.52, -.40, -.36)], True)
    nose = hull([(.42, -.28, .44), (.26, -.86, .32), (.38, -.98, .16), (.44, -.98, -.06), (.36, -1.0, -.20), (.54, -.40, -.24), (.16, -1.06, .10)], True)
    ridge = hull([(.16, -.20, .66), (.15, -.78, .44), (.28, -.70, .26), (.32, -.26, .44)], True)
    brow = hull([(.10, -.52, .50), (.16, -.80, .46), (.66, -.48, .60), (.86, .02, .66), (.70, -.28, .36), (.15, -.70, .32), (.40, -.04, .62)])
    pad = hull([(.10, -1.04, .10), (.40, -.96, .14), (.52, -.84, -.08), (.42, -.94, -.28), (.08, -1.08, -.24), (.24, -1.12, -.06)])
    cheek = hull([(.50, -.62, -.02), (.80, -.18, .08), (.82, .14, -.18), (.70, -.24, -.46), (.46, -.50, -.26)])
    head = F.skin(h(skull, nose, ridge, *both(brow, cheek, pad)), 330, .05, 1, True).paint(hide)
    _face.roof(head, (120, 28, 44), lambda c, n: n[2] < -.55 and c[1] < P[1] - .40 * K and c[2] < P[2])
    head.mark([window(at(0, -.98, .0), (0, 1, 0), [(-.46, .12), (.46, .12), (.52, -.10), (.36, -.34), (-.36, -.34), (-.52, -.10)], size=K, deep=.55)], CREAM, False)
    b.solid("Head", h(hull([(.10, -1.02, .30), (.22, -1.04, .20), (.12, -1.14, .06), (.05, -1.10, .02), (.14, -.90, .34)], True)), D.tone((44, 24, 44), (110, 70, 100), .4, .6))
    for x, l in ((.0, .34), (.17, .26), (.34, .20)):        # marks of white clay on the brow
        head.mark([window(at(x, -.50, .58), (0, .5, -.86), [(-.05, -l), (.05, -l), (.03, l), (-.03, l)], size=K, deep=.8)], CREAM)
    _face.eyes(b, head, at(.50, -.60, .17), (-.55, .83, -.06), LIGHT, FUR_D, (30, 14, 30), 1.55, .75)
    # two chisels above, two below, and the tusks
    ivory = lambda c, n: F.ramp([(0, (255, 250, 226)), (.55, (255, 206, 104)), (1, (222, 120, 36))], np.clip((c[:, 2] - at(0, -1, -.95)[2]) / (1.0 * K) * 1.1, 0, 1)) * (1 + .08 * n[:, 2:])     # noqa: E731
    b.solid("HeadFace", h(*both(hull([(.02, -.98, -.10), (.25, -.94, -.10), (.02, -1.12, -.12), (.24, -1.08, -.12), (.03, -1.14, -.62), (.25, -1.09, -.62), (.03, -1.04, -.88), (.23, -1.00, -.86), (.05, -.96, -.55), (.22, -.92, -.55)]))), ivory)
    hinge = A((0, -.18, -.28))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    b.part("JawFace", "Jaw", "face")
    open_ = lambda *q: h(*[F.move(s, rot=(20, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.50, -.06, -.26), (.48, -.16, -.62), (.32, -.84, -.30), (.28, -.90, -.48), (.22, -.76, -.68), (.50, -.40, -.32)], True)), 100, .048, 1, True).paint(D.tone(FUR, CREAM, .5, .5))
    _face.roof(jaw, (120, 28, 44), lambda c, n: n @ A((0, -.44, .90)) > .8)
    b.put("Jaw", jaw)
    b.solid("JawFace", open_(*both(hull([(.02, -.76, -.32), (.19, -.74, -.32), (.02, -.88, -.32), (.18, -.86, -.32), (.03, -.90, .06), (.17, -.88, .06), (.03, -.82, .12)]))), (255, 214, 120))
    for m in (lambda q: q, H.mirror):
        b.put("Jaw", m(G.tusk(open_((A([(.40, -.52, -.36), (.78, -.86, -.40), (.92, -1.10, -.02), (.80, -1.20, .46)]), []))[0][0], .26, [(0, (190, 130, 80)), (.3, CREAM), (1, (255, 255, 246))], G.GOLD, (.24, .38), socket=FUR_D)), studs=False)
    b.put("Head", H.fur(head, [[at(.80, -.05, -.30), at(.70, .15, -.42)], [at(.90, -.05, -.02), at(.80, .22, -.05)], [at(.84, .02, .30), at(.70, .28, .38)]], (.30, .75, -.55), 1.25, 3, [(0, FUR_D), (.4, FUR_L), (1, CREAM)], "lock", 6, True, thick=.45), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.54 * s, .12, .46)))
        o, d = at(.62, .10, .60), D.unit((.55, -.25, .80))
        b.solid("Ear" + tag, [m(loft([o - A((0, 1, .2)) * .20, o - A((0, 1, .2)) * .10, o + A((0, 1, .2)) * .14], [.44, .50, .34], 8, d))], hide)
        b.solid("Ear" + tag, [m(loft([o - A((0, 1, .2)) * .26, o - A((0, 1, .2)) * .12], [.26, .30], 7, d))], ROSE)
    b.put("EarL", G.place(G.earring(.34, G.GOLD, (70, 190, 120)), at(.86, .02, .56), (0, -1, 0)), studs=False)
    b.spot("Mouth", at(0, -1.0, -.5), "Head")

    # ---- the tail: a paddle of stone plates, raised to strike; green light in the cracks
    b.part("Tail", "Body", "part", "swish", (0, 2.60, 2.6))
    root = curve([(0, 2.55, 2.55), (0, 3.45, 2.75), (0, 4.15, 3.45)], 5)
    b.put("Tail", F.skin([loft(root, [(.92, .80), (.86, .72), (.80, .62), (.78, .54), (.80, .46), (.84, .42)], 8)], 100, .06).paint(hide))
    b.put("Tail", G.strap(F.bare([loft(root[2:], [(.80, .62), (.78, .54), (.80, .46), (.84, .42)], 8)]), root[4], root[5] - root[3], .36, G.GOLD, None, .14, 10, round_=True), studs=False)
    b.part("Tail2", "Tail", "part", "swish", tuple(root[5]))
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    line = curve([root[5] - (0, .05, .1), (0, 4.65, 4.35), (0, 4.95, 5.50), (0, 5.05, 6.75), (0, 5.00, 7.75)], 8)
    halves = np.interp(np.linspace(0, 1, 9), [0, .22, .55, .82, 1], [.74, 1.30, 1.78, 1.62, .80])
    paddle = F.bare([loft(line, [(w, .26) for w in halves], 8, (0, -1, .2))])
    seeds = [line[i] + A((x * halves[i], s * .3, 0)) for i, xs in ((0, (.12,)), (1, (-.62, .40)), (2, (-.05, .85)), (3, (-.80, .38)), (4, (-.22, .82)), (5, (-.85, .30)), (6, (-.30, .70)), (7, (-.75, .15)), (8, (.48,))) for x in xs for s in (1, -1)]      # uneven, as stone breaks
    b.put("Tail2", paddle.plates(seeds, lambda i, p, n: G.ink(STONE, .25 + .5 * (i * 7 % 5) / 5 + .2 * n[2], 1.0), .15, .16), studs=False)
    b.put("Tail2Glow", paddle)
    for i, (k, s) in enumerate(((2, 1), (4, 1), (6, 1), (2, -1), (4, -1), (6, -1))):         # broken edges that stand out like teeth
        p = line[k] + A((halves[k] * s * .95, 0, 0))
        b.put("Tail2", G.fin(p, A((s, 0, .55)), (0, 0, 1), (.62, .80, .66)[i % 3], .30, STONE, "blade", .7), studs=False)
    b.put("Tail2", *[G.tuft(F.Skin(paddle.q), line[k] + A((x, .3 * s, 0)), .55, [(0, MOSS), (.5, GRASS), (1, MEADOW)], k) for k, x, s in ((7, .5, 1), (7, -.6, -1), (3, -1.0, 1))], studs=False)
    b.spot("TailTip", line[-1], "Tail2")
    return b
