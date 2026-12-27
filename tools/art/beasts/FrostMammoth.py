"""FrostMammoth (Divine): a trumpeting mountain. Trunk raised, tusks of ice that sweep to the ground and up again, a coat that hangs to its feet, wings of cracked frost.

MOVE: rears its head back and spreads its wings (0.0 to 0.5 s), trumpets with the trunk straight up (0.5 to 1.5 s, it trembles), stamps both front feet (1.6 s), folds its wings (to 2.3 s).
EFFECT: from Trunk a spiral of snow and small blue panes climbs 0.5 to 1.5 s and falls all round as a snow storm; at 1.6 s a ring of frost runs over the ground."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, hull, loft, mix, window
from beasts import _face as H
from beasts import _hair as W
from beasts import _gear as G
from beasts import _ice as I
from beasts import _s8_wing

HIDE, TOP, DEEP = (74, 106, 186), (118, 156, 226), (36, 50, 120)
CREAM, SAND = (255, 238, 212), (214, 178, 146)
LIGHT = (130, 240, 255)
COAT = [(0, (92, 96, 160)), (.28, (190, 184, 206)), (.58, (246, 228, 204)), (.80, (255, 244, 226)), (1, (226, 244, 255))]


def hide(c, n):
    return mix(mix(HIDE, TOP, np.clip(n[:, 2] * 1.1, 0, 1)), DEEP, np.clip(-n[:, 2], 0, 1) * .8)


def leg(b, tag, hip, knee, foot, r):
    s = 1 if hip[0] > 0 else -1
    h_, k, f = (np.array(q, float) for q in (hip, knee, (*foot, 0)))
    up = F.skin([loft([h_ + (-.12 * s, 0, .35), h_, h_ * .5 + k * .5, k, k + (k - h_) * .1], [(r * .8, r * .9), (r * 1.1, r * 1.35), (r * 1.0, r * 1.15), r * .92, r * .6], 8, (0, -1, 0))], 130)
    low = F.skin([blob(k, (r * .88,) * 3), loft([k, k * .5 + f * .5 + (0, .05, 0), f + (0, 0, .55), f + (0, -.06, .02)], [r * .88, r * .84, r * .98, r * 1.14], 9, (0, -1, 0))], 170, .05, 1)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide).mark(F.below(.62), DEEP, **F.ROUND))
    for a in (-52, -18, 18, 52):                            # broad nails
        d = np.array((np.sin(np.radians(a)), -np.cos(np.radians(a)), 0))
        t = np.array((-d[1], d[0], 0))
        b.solid("Shin" + tag, [hull([f + d * r * q + t * w * r * .24 + (0, 0, z) for q, w, z in ((.80, -1, .0), (.80, 1, .0), (1.26, -.9, 0), (1.26, .9, 0), (.90, -.8, .42), (.90, .8, .42), (1.16, -.7, .30), (1.16, .7, .30))])], lambda c, n: mix(SAND, CREAM, .5 + .6 * n[:, 2]))


def build():
    b = F.Beast("FrostMammoth", "Divine", 8.0, 10.0)

    # ---- body: high in front, sloping back
    b.part("Body", None, "part", "breathe", (0, .2, 3.8))
    body = F.skin([loft([(0, -1.95, 4.25), (0, -1.3, 4.35), (0, -.4, 4.20), (0, .6, 3.95), (0, 1.5, 3.70), (0, 2.25, 3.45), (0, 2.65, 3.25)],
                        [(1.15, 1.10, 1.1), (1.50, 1.36, 1.35), (1.56, 1.30, 1.38), (1.46, 1.18, 1.26), (1.30, 1.05, 1.12), (1.0, .82, .92), (.6, .5, .6)], 9, square=.88)], 300, .06, 2, True).paint(hide)
    b.put("Body", body)
    skirt = W.volume([(0, -2.05, 3.55), (0, -1.3, 3.40), (0, -.3, 3.30), (0, .8, 3.10), (0, 1.8, 3.0), (0, 2.75, 3.05)], [(.95, .90), (1.52, 1.52), (1.66, 1.62), (1.56, 1.52), (1.32, 1.42), (.62, .85)], COAT[0][1])
    fall = lambda p, n: np.array((p[0] * .10, np.clip(p[1] * .08, -.12, .2), -1))                                   # noqa: E731
    lines = [[(0, -2.20, 2.95), (.95, -1.85, 2.70), (1.58, -.8, 2.55), (1.64, .4, 2.45), (1.42, 1.6, 2.35), (.80, 2.60, 2.50), (0, 2.85, 2.65)],
             [(.90, -1.95, 3.55), (1.55, -1.0, 3.50), (1.64, .1, 3.35), (1.48, 1.3, 3.15), (1.0, 2.35, 3.05), (0, 2.80, 3.20)],
             [(1.0, -1.70, 4.45), (1.48, -.8, 4.35), (1.50, .3, 4.10), (1.32, 1.4, 3.85), (.80, 2.25, 3.65), (0, 2.6, 3.65)],
             [(.45, -1.55, 5.45), (.85, -.7, 5.35), (.85, .3, 5.0), (.72, 1.35, 4.60), (.35, 2.1, 4.20)],
             [(.22, -1.55, 5.62), (.28, -.7, 5.55), (.28, .3, 5.15), (.24, 1.35, 4.72), (.12, 2.1, 4.30)]]
    coat = [W.fur(skirt, lines[:1], fall, 1.85, 8, COAT, "lock", seed=3, both=True, drop=1.6, thick=.42), W.fur(skirt + body, lines[1:], fall, 1.65, 6, COAT, "lock", seed=5, both=True, drop=.8, thick=.42)]
    b.put("Body", skirt, *coat, studs=False)

    leg(b, "FL", (1.02, -1.30, 3.05), (1.12, -1.50, 1.75), (1.14, -1.72), .62)
    leg(b, "FR", (-1.02, -1.30, 3.05), (-1.12, -1.10, 1.75), (-1.14, -1.05), .62)
    leg(b, "HL", (.88, 1.75, 2.85), (.98, 1.55, 1.65), (1.0, 1.85), .58)
    leg(b, "HR", (-.88, 1.75, 2.85), (-.98, 1.38, 1.65), (-1.0, 1.42), .58)

    # ---- head: a dome of bone, small burning eyes
    P, K = np.array((0, -2.30, 4.95)), 1.62
    h = H.placed(P, K, (-6, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, -.1)))
    skull = hull([(.34, .40, .92), (.36, -.22, 1.02), (.58, .10, .55), (.62, -.42, .38), (.64, .40, -.10), (.58, -.52, -.12), (.46, .40, -.50), (.42, -.48, -.46), (.30, -.55, .62)], True)
    root = hull([(.30, -.40, .42), (.24, -.92, .12), (.34, -.62, -.20), (.24, -.96, -.22), (.30, -.44, -.42)], True)
    socket = blob((.44, -.62, -.22), (.26, .32, .30), (20, 0, 0))
    brow = hull([(.10, -.56, .44), (.14, -.76, .32), (.58, -.50, .44), (.74, -.10, .50), (.68, -.40, .24), (.16, -.72, .20), (.40, -.18, .56)])
    head = F.skin(h(skull, root, *both(socket, brow)), 440, .045, 1, True).paint(hide)
    head.mark(F.stroke(at(.30, -.7, .7), (-.2, .95, -.25), [(-.05, .5), (.10, .16), (-.02, -.10)], (.02, .12, .02), deep=.6, size=K), CREAM)
    H.eyes(b, head, at(.50, -.56, .10), (-.62, .77, -.10), LIGHT, DEEP, dark=(12, 16, 52), size=1.0, deep=.7)
    b.put("Head", W.fur(head, [[at(.0, .42, .60), at(.50, .34, .50)], [at(0, .12, .96), at(.42, .10, .80), at(.60, .06, .45)], [at(.05, -.20, 1.02), at(.38, -.14, .88)]], lambda p, n: np.array((p[0] * .9, .25, -.75)), 1.15, 3, COAT, "lock", seed=8, both=True, thick=.45, full=1.5), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.58, .10, .42), (.60, .22, -.10), (1.02, .42, .52), (1.28, .55, .05), (1.02, .52, -.48), (.66, .34, .40), (1.05, .62, .10), (.70, .40, -.30)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.60 * s, .15, .15)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(hide))

    # ---- the trunk in three parts, raised; ridges on its upper side
    line = curve([at(0, -.72, -.02), at(0, -1.30, -.62), at(0, -1.95, -.62), at(0, -2.32, .02), at(0, -2.20, .78), at(0, -1.98, 1.22)], 9)
    r = np.linspace(.62, .27, 10)
    up = None
    for j, name in enumerate(("Trunk", "Trunk2", "Trunk3")):
        i0, i1 = 3 * j, 3 * j + 3
        b.part(name, up or "Head", "part", "trunk", tuple(line[i0]))
        s = F.skin([blob(line[i0], (r[i0] * .96,) * 3), loft(line[i0:i1 + 1], [(q, q * 1.02) for q in r[i0:i1 + 1]], 8, (1, 0, 0))], 110, .045, 1).paint(hide)
        b.put(name, s)
        for i in range(i0, i1):                             # rings of thicker hide
            p, t, _ = F.along(line, i)
            q = p * .5 + line[i + 1] * .5
            t = (line[i + 1] - p) / np.linalg.norm(line[i + 1] - p)
            w = (r[i] + r[i + 1]) / 2
            b.solid(name, [loft([q - t * .11, q, q + t * .11], [w * .96, w * 1.12, w * .96], 8, (1, 0, 0))], lambda c, n: mix(DEEP, TOP, .55 + .45 * n[:, 2]))
        up = name
    tip, t = line[-1], (line[-1] - line[-2]) / np.linalg.norm(line[-1] - line[-2])
    b.solid("Trunk3", [loft([tip - t * .1, tip + t * .16], [r[-1] * 1.05, r[-1] * 1.35], 8, (1, 0, 0))], TOP)
    b.solid("Trunk3", [loft([tip + t * .10, tip + t * .19], [r[-1] * .9, r[-1] * .95], 8, (1, 0, 0))], (52, 40, 96))
    b.spot("Trunk", tip + t * .3, "Trunk3")

    # ---- tusks: down, forward, up and in again
    b.part("Tusks", "Head", "face")
    for s in (1, -1):
        c = curve([np.array(p) * (s, 1, 1) for p in ((.44, -.62, -.28), (.74, -.95, -.98), (1.10, -1.62, -1.42), (1.24, -2.42, -1.18), (1.00, -2.92, -.52), (.66, -2.98, .05))], 9)
        q = h(loft(c, [.21, .215, .21, .20, .185, .165, .14, .11, .07, 0], 7, (0, 0, 1)))[0]
        b.solid("Tusks", [q], lambda c_, n: I.step(.02 + 1.02 * np.array([np.argmin(np.linalg.norm(h((c, []))[0][0] - p, axis=1)) for p in c_]) / 9 + .16 * n[:, 2] + .30 * (I.chance(n) - .5)))        # noqa: B023
        for i, w in ((0, .27), (1, .26)):
            d = (c[i + 1] - c[i]) / np.linalg.norm(c[i + 1] - c[i])
            b.solid("Tusks", h(loft([c[i] + d * .10, c[i] + d * .20, c[i] + d * .30], [w * .94, w, w * .94], 8, (0, 0, 1))), lambda c_, n: mix(SAND, CREAM, .55 + .5 * n[:, 2]))
        b.spot("Tusk" + ("L" if s > 0 else "R"), h((c, []))[0][0][-1], "Head")
    b.part("Jaw", "Head", "part", "snap", tuple(at(0, -.2, -.45)))
    b.put("Jaw", F.skin(h(hull([(.32, -.05, -.42), (.28, -.10, -.72), (.20, -.86, -.62), (.10, -1.06, -.62), (.12, -.86, -.80)], True)), 70, .045, 1, True).paint(hide))
    b.put("Jaw", W.row(F.bare(h(hull([(.32, -.05, -.42), (.28, -.10, -.72), (.20, -.86, -.62), (.10, -1.06, -.62), (.12, -.86, -.80)], True))), [at(0, -.86, -.80), at(.28, -.25, -.72)], (0, .05, -1), 2, 1.1, COAT, seed=4, both=True, drop=1.4)[0], studs=False)

    # ---- wings of frost
    for s, tag in ((1, "L"), (-1, "R")):
        _s8_wing.wing(b, tag, s, (1.05, -.35, 5.0), (2.35, .45, 6.35), (2.75, -.25, 7.95),
                      [((3.85, .05, 8.75), (5.25, .95, 8.85)), ((4.20, .70, 7.80), (5.75, 1.95, 7.15)), ((3.85, 1.25, 6.75), (5.0, 2.75, 5.55))], [((2.35, 1.55, 5.55), (2.75, 2.75, 4.75)), ((1.35, .55, 4.85), (1.55, 1.75, 4.45))], .25)
        b.spot("Wing" + tag, (4.6 * s, 1.0, 7.6), "Wing" + tag)
    b.part("Tail", "Body", "part", "swish", (0, 2.65, 3.55))
    b.put("Tail", W.tail([(0, 2.55, 3.60), (0, 3.15, 3.35), (0, 3.35, 2.45), (0, 3.30, 1.45)], .34, COAT, "horse")[0], studs=False)
    b.spot("Back", (0, 0, 5.4), "Body")
    # ---- a queen's mount: a saddle cloth with tassels, a brow plate with a stone, rings in the ears, flakes of snow round the trunk
    navy = [(0, (30, 26, 92)), (.5, (62, 54, 160)), (1, (120, 116, 224))]
    b.put("Body", G.saddle(skirt + body + coat[1], (0, .85, 3.65), 1.9, 1.05, 88, navy, G.GOLD, gem=(90, 220, 255), stripe=(240, 246, 255)), studs=False)
    still, glow = G.split(G.place(G.brow(.62 * K * .62, G.GOLD, navy, light=LIGHT), at(0, -.66, .50), (0, -1, .28)), LIGHT)
    b.put("Head", still, studs=False)
    b.put("HeadGlow", glow)
    for s in (1, -1):
        b.put("Head", G.place(G.earring(.62, G.GOLD, (90, 200, 255)), at(1.10 * s, .52, -.40)), studs=False)
    b.part("Flakes", "Head", "glow", "float", tuple(tip), glow=(214, 246, 255))
    for x, y, z, q in ((.95, -.15, .15, .36), (-1.05, .10, .55, .30), (.35, .30, 1.05, .26), (-.55, -.45, 1.15, .20)):
        b.solid("Flakes", [F.gem(tip + (x, y, z), (.2 * x, -1, .15), 4, q, q * .34, q * .2)], (214, 246, 255))
    return b
