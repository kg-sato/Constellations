"""GlacierOx (Sacred): a glacier yak that lowers its head to charge. It carries a glacier on its shoulders, its horns are broken off an iceberg, its long coat hangs frozen to the ground.

MOVE: scrapes the ground with FR (0.0 to 0.6 s), lowers its head and pushes forward a body's length (0.6 to 1.1 s), throws its horns up (1.1 to 1.4 s), steps back (to 2.2 s).
EFFECT: white snorts of frost from NoseL and NoseR at 0.3 and 0.6 s; at 1.1 s a wall of ice, deep blue at the foot and white at the top, rises before Horns piece by piece and breaks at 1.8 s."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, hull, loft, mix, move, window
from beasts import _face as H
from beasts import _hair as W
from beasts import _gear as G
from beasts import _ice as I
from beasts import _s8_hoof as hoofs

BROWN, WARM, DARK, HORN = (150, 84, 50), (196, 124, 74), (66, 34, 30), (44, 26, 30)
CREAM, SHADE = (250, 236, 214), (206, 172, 140)
LIGHT = (130, 236, 255)
COAT = [(0, DARK), (.40, BROWN), (.74, WARM), (.90, (226, 196, 172)), (1, (232, 248, 255))]
BELLY = [(0, DARK), (.35, (112, 60, 42)), (.66, BROWN), (.80, (150, 176, 220)), (1, (236, 250, 255))]


def hide(c, n):
    return mix(mix(BROWN, WARM, np.clip(n[:, 2], 0, 1)), DARK, np.clip(-n[:, 2] * .9 + .1, 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, feet = hoofs.limb(hip, knee, hock, foot, r, (130, 170), w=1.06, l=1.18, h=.58)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide).mark(F.below(.95), CREAM, **F.ROUND))
    b.solid("Shin" + tag, feet, lambda c, n: I.step(.18 + .30 * n[:, 2] + .5 * (I.chance(n) - .3)))


def build():
    b = F.Beast("GlacierOx", "Sacred", 7.6, 8.4)

    # ---- body: all shoulder, the back falls away behind the hump
    b.part("Body", None, "part", "breathe", (0, .2, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, -2.0, 3.10), (0, -1.45, 3.35), (0, -.6, 3.45), (0, .4, 3.15), (0, 1.4, 2.95), (0, 2.2, 2.90), (0, 2.65, 2.75)],
                        [(.86, .84, 1.0), (1.26, 1.18, 1.36), (1.34, 1.24, 1.42), (1.22, .96, 1.16), (1.10, .80, .96), (.98, .74, .82), (.56, .50, .52)], 9, square=.88),
                   *both(blob((.70, -1.15, 3.65), (.60, .85, .75)), blob((.62, 1.75, 2.95), (.52, .78, .66)))], 360, .06, 2, True).paint(hide)
    b.put("Body", body)
    # the long coat: a closed skirt that hangs from the flanks almost to the ground, frozen at the hem
    skirt = W.volume([(0, -2.35, 2.75), (0, -1.6, 2.65), (0, -.5, 2.55), (0, .7, 2.45), (0, 1.8, 2.45), (0, 2.75, 2.65)], [(.72, .80), (1.24, 1.28), (1.40, 1.42), (1.34, 1.34), (1.14, 1.22), (.52, .70)], DARK)
    fall = lambda p, n: np.array((p[0] * .10, np.clip(p[1] * .10, -.15, .25), -1))                                  # noqa: E731
    lines = [[(0, -2.45, 2.25), (.80, -2.15, 2.15), (1.36, -1.1, 2.05), (1.42, .2, 1.95), (1.24, 1.5, 1.95), (.75, 2.5, 2.15), (0, 2.85, 2.35)],
             [(.30, -2.40, 2.95), (1.18, -1.75, 2.90), (1.38, -.7, 2.85), (1.36, .4, 2.75), (1.18, 1.5, 2.70), (.60, 2.50, 2.75)],
             [(.72, -2.0, 3.55), (1.22, -1.2, 3.70), (1.24, -.2, 3.60), (1.12, .8, 3.35), (.90, 1.8, 3.20), (.45, 2.45, 3.10)]]
    coat = [W.fur(skirt, lines[:1], fall, 1.75, 9, BELLY, "lock", seed=3, both=True, drop=1.6, thick=.42), W.fur(skirt + body, lines[1:], fall, 1.45, 8, COAT, "lock", seed=5, both=True, drop=.8, thick=.42)]
    b.put("Body", skirt, *coat, studs=False)

    # ---- the glacier it carries: one great cluster on the hump, light in its cores, smaller ones towards the rump and on the shoulders
    I.bed(b, "Body", (0, -.55, 4.52), (0, .06, 1), 2.35, 8, LIGHT, spread=50, wide=.24, seed=2)
    I.bed(b, "Body", (0, .98, 3.98), (0, .45, 1), 1.45, 6, LIGHT, spread=50, wide=.23, seed=6)
    I.bed(b, "Body", (.84, -1.20, 4.18), (.75, -.12, .9), 1.05, 5, None, True, 46, .23, 4)

    front, hind = ((.52, .62), .42, .36), ((.52, .74), .42, .33)
    leg(b, "FL", (.86, -1.35, 2.55), (.94, -1.50, 1.55), (.96, -1.50, .95), (.98, -1.72), front)
    leg(b, "FR", (-.86, -1.35, 2.55), (-.94, -1.12, 1.55), (-.96, -1.02, .95), (-.98, -1.12), front)
    leg(b, "HL", (.74, 1.75, 2.55), (.88, 1.42, 1.72), (.88, 2.12, 1.08), (.90, 1.90), hind)
    leg(b, "HR", (-.74, 1.75, 2.55), (-.88, 1.30, 1.72), (-.88, 1.90, 1.08), (-.90, 1.60), hind)

    # ---- head: low, broad, the brow like a ram
    P, K = np.array((0, -2.62, 3.05)), 1.42
    h = H.placed(P, K, (16, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .3, .1)))
    skull = hull([(.50, .50, .56), (.52, -.38, .62), (.70, .05, .24), (.66, -.48, .08), (.50, .42, -.36), (.48, -.55, -.28)], True)
    muzzle = hull([(.36, -.42, .46), (.30, -1.22, .26), (.40, -1.44, .10), (.46, -1.36, -.10), (.40, -1.34, -.28), (.48, -.5, -.28)], True)
    nose = hull([(.12, -1.30, .28), (.40, -1.24, .24), (.16, -1.58, .16), (.44, -1.46, .06), (.16, -1.56, -.10), (.42, -1.44, -.12)])
    brow = hull([(.10, -.62, .54), (.16, -.92, .48), (.62, -.56, .62), (.80, -.10, .70), (.70, -.40, .40), (.16, -.84, .34), (.42, -.10, .68)])
    cheek = hull([(.48, -.66, .02), (.78, -.22, .10), (.80, .10, -.20), (.60, -.45, -.38), (.42, -.35, -.14)])
    head = F.skin(h(skull, muzzle, *both(nose, brow, cheek)), 460, .042, 1, True).paint(hide)
    head.mark([window(at(0, -1.45, .02), (0, 1, .2), [(-.36, .24), (.36, .24), (.46, .0), (.36, -.34), (-.36, -.34), (-.46, .0)], size=K, deep=.42)], CREAM, False, least=.05)
    head.mark([window(at(.27, -1.5, .06), (-.35, .94, 0), [(-.13, -.02), (-.02, .11), (.13, .08), (.10, -.09), (-.06, -.12)], size=K, deep=.4)], HORN)
    H.eyes(b, head, at(.48, -.70, .24), (-.52, .84, -.10), LIGHT, DARK, size=1.05, deep=.8)
    for s, tag in ((1, "L"), (-1, "R")):
        b.spot("Nose" + tag, at(.27 * s, -1.6, .06), "Head")
        e = hull([(.60, .10, .20), (.66, .32, .02), (1.18, .28, .16), (1.05, .42, -.10), (1.52, .42, -.12), (.95, .20, -.02)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.62 * s, .2, .1)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(hide))
    hinge = np.array((0, -.25, -.26))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(15, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.42, -.10, -.26), (.38, -.18, -.58), (.36, -1.24, -.30), (.32, -1.30, -.46), (.22, -1.1, -.62)], True)), 100, .04, 1, True).paint(hide)
    b.put("Jaw", H.roof(jaw, (130, 40, 56), lambda c, n: n[2] > .75))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*H.teeth((.08, -1.22, -.32), (.30, -1.05, -.30), 3, -.17, .07)), CREAM)
    beard = W.row(jaw, [at(0, -1.05, -.80), at(.30, -.70, -.78)], (0, .3, -1), 2, 1.15, BELLY, seed=4, both=True, drop=1.2, full=1.5)[0]
    b.put("Jaw", beard, studs=False)
    fore = W.fur(head, [[at(.0, -.42, .66), at(.40, -.34, .66)], [at(.0, -.08, .62), at(.46, .0, .62)]], lambda p, n: np.array((np.sign(p[0]) * .35, -1, -.35)), .82, 2, COAT, "lock", seed=6, both=True, lift=1.1, thick=.5)
    b.put("Head", fore, studs=False)

    # ---- horns: two arms of a glacier, block on block
    b.part("HeadFace", "Head", "face")
    line = curve([(.42, .14, .46), (1.12, .22, .62), (1.92, -.10, .72), (2.42, -.72, 1.12), (2.36, -1.22, 1.86)], 5)
    r = (.34, .38, .34, .28, .20, 0)
    for s in (1, -1):
        k = np.array((s, 1, 1))
        for i in range(5):
            a, z = line[i], line[i + 1]
            d = (z - a) / np.linalg.norm(z - a)
            last = i == 4
            q = loft([a - d * .10, a * .45 + z * .55, z + d * (.32 if last else .10)], [r[i] * .92, r[i] * 1.10, 0 if last else r[i + 1] * .82], 6, (0, 0, 1), i * .5)
            g = h(q if s > 0 else flip(q))[0]
            b.solid("Head", [g], lambda c, n: I.step(.10 + .17 * i + .24 * n[:, 2] + .5 * (I.chance(n) - .5)))      # noqa: B023
        for i, (dx, dy, dz), q in ((1, (.18, .45, .62), .17), (2, (.42, .35, .60), .17), (3, (.60, .05, .42), .13), (2, (.15, .10, -.55), .13)):
            p = line[i]
            o, t = h((np.array([p * k, (p + (dx, dy, dz)) * k]), []))[0][0]
            I.grow(b, "Head", o, t, q * K, low=.25)
    b.spot("Horns", at(0, -1.2, 1.2), "Head")
    b.spot("Mouth", at(0, -1.3, -.3), "Jaw")
    b.spot("Back", (0, -.3, 5.6), "Body")

    b.part("Tail", "Body", "part", "wag", (0, 2.45, 3.05))
    hair, _, _ = W.tail([(0, 2.35, 3.05), (0, 2.95, 2.95), (0, 3.25, 2.2), (0, 3.15, 1.1)], .42, COAT, "horse")
    b.put("Tail", hair, studs=False)
    # ---- a herdsman's belt with a bell under the throat, ropes round the horns with ribbons and frozen lanterns that swing from them
    b.put("Body", G.collar(skirt + coat[0] + coat[1], (0, -1.70, 3.05), (0, -.80, .60), .34, [(0, (30, 40, 110)), (.5, (48, 70, 168)), (1, (96, 130, 226))], G.GOLD, "bell", .74, 10, front=180), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        k = np.array((s, 1, 1))
        for i, w in ((1, .44), (3, .35)):                   # ropes, three turns each, a blue ribbon at the inner one
            a, z = line[i], line[i + 1]
            d = (z - a) / np.linalg.norm(z - a)
            for j in range(3):
                c = a * .9 + z * .1 + d * (.11 * j - .11)
                q = loft([c - d * .055, c, c + d * .055], [w * .94, w * (1.10 + .03 * (j == 1)), w * .94], 8, (.12, 0, 1), .5 * j)
                b.solid("Head", h(q if s > 0 else flip(q)), lambda c_, n: mix((112, 78, 60), (232, 206, 164), .5 + .5 * n[:, 2] - .12 * (j % 2)))         # noqa: B023
        p = [h((np.array([np.array(q) * k]), []))[0][0][0] for q in (line[1] + (.06, .30, .10), line[1] + (.16, .85, -.02), line[1] + (.10, 1.25, -.42), line[1] + (.30, 1.60, -.85))]
        b.put("Head", G.ribbon(p, .17, [(0, (30, 50, 140)), (.5, (62, 104, 220)), (1, (170, 206, 255))], (0, .4, 1)), studs=False)
        low = h((np.array([(line[3] + (0, 0, -.36)) * k]), []))[0][0][0]
        still, glow = G.split(G.place(G.lantern(.92, G.IRON, LIGHT), low + (0, 0, .06)), LIGHT)
        b.part("Lantern" + tag, "Head", "part", "wave", tuple(low))
        b.part("Lantern" + tag + "Glow", "Lantern" + tag, "glow", glow=LIGHT)
        b.put("Lantern" + tag, still, studs=False)
        b.put("Lantern" + tag + "Glow", glow)
        b.spot("Lantern" + tag, low - (0, 0, .5), "Lantern" + tag)
    return b
