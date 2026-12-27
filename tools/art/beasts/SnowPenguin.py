"""SnowPenguin (Divine): the emperor warlord. As broad as a gate, a breastplate of cracked ice in a gold rim, a crown of ice, flippers like war blades.

MOVE: plants its feet and crosses both blades before its chest (0.0 to 0.6 s), throws them open with a roar (0.6 to 0.85 s), stands with its arms wide (to 1.6 s), lowers them (to 2.1 s).
EFFECT: at 0.85 s a ring of blizzard runs out over the ground from Chest: white flakes and small panes of deep blue ice that turn; a short cyan glint on BladeL and BladeR."""
import math

import numpy as np

import beast_facets as F
from beast_facets import both, curve, flip, gem, horn, hull, loft, mix, move, window
from beasts import _face as H
from beasts import _hair as W
from beasts import _gear as G
from beasts import _ice as I

NAVY, TOP, NIGHT = (34, 54, 116), (66, 96, 176), (16, 24, 62)
SNOW, SHADE, GOLD, BRASS = (248, 252, 255), (176, 196, 232), (255, 200, 56), (206, 124, 26)
LIGHT = (120, 240, 255)


def coat(c, n):
    return mix(mix(NAVY, TOP, np.clip(n[:, 2] * 1.1 + .05, 0, 1)), NIGHT, np.clip(-n[:, 2], 0, 1) * .8)


def white(c, n):
    return mix(SNOW, SHADE, np.clip(.2 - .7 * n[:, 2], 0, 1))


def gold(c, n):
    return mix(BRASS, GOLD, .45 + .55 * n[:, 2])


def build():
    b = F.Beast("SnowPenguin", "Divine", 7.6, 9.0)

    # ---- a body like a tower
    b.part("Body", None, "part", "breathe", (0, .1, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, .25, .72), (0, .15, 1.35), (0, .05, 2.3), (0, -.05, 3.3), (0, -.15, 4.2), (0, -.28, 4.9), (0, -.38, 5.4)],
                        [(1.10, .90, .90), (1.62, 1.28, 1.10), (1.86, 1.46, 1.20), (1.96, 1.38, 1.24), (1.84, 1.16, 1.20), (1.16, .90, .94), (.78, .72, .74)], 9, (0, -1, 0), square=.9),
                   *both(F.blob((1.52, -.05, 4.28), (.72, .80, .66), (0, 20, 0)))], 420, .06, 2, True).paint(coat)
    look = (0, 1, 0)
    front = [(-1.05, 1.62), (1.05, 1.62), (1.50, .75), (1.46, -1.0), (.85, -2.25), (-.85, -2.25), (-1.46, -1.0), (-1.50, .75)]
    body.mark([window((0, -1, 3.0), look, front)], SNOW, False, least=.02)
    b.put("Body", body)
    # the breastplate: a gold rim, in it panes of ice
    plate = body.inlay([window((0, -1, 3.05), look, [(-.95, 1.35), (.95, 1.35), (1.28, .70), (1.22, -.75), (.55, -1.75), (0, -2.05), (-.55, -1.75), (-1.22, -.75), (-1.28, .70)])], GOLD, .20, False, .3, least=.02)
    inner = [window((0, -1, 3.05), look, [(-.78, 1.17), (.78, 1.17), (1.10, .62), (1.05, -.68), (.48, -1.55), (0, -1.80), (-.48, -1.55), (-1.05, -.68), (-1.10, .62)])]
    ice = plate.inlay(inner, SNOW, .02, False, .2, least=.02)
    seeds = [(x, -1.55, 3.05 + z) for x, z in ((-.55, .88), (.42, .95), (-.80, .28), (.02, .40), (.78, .35), (-.42, -.18), (.38, -.12), (.88, -.38), (-.86, -.55), (-.05, -.72), (.45, -.95), (-.42, -1.18), (.08, -1.45))]
    b.put("Body", plate.paint(gold), I.panes(ice, seeds, .055, .09, .0, .75, keep=lambda c, n: n[1] < -.25), studs=False)
    b.solid("BodyGlow", [gem((0, -1.86, 3.42), (0, -1, .06), 4, .46, .16, .16)], LIGHT)
    # a gorget of gold round the neck
    neck = [(0, -.26, 4.72), (0, -.32, 5.02)]
    b.solid("Body", [loft(neck, [(1.26, 1.06, 1.04), (1.02, .90, .90)], 10, (0, -1, 0))], gold)
    for x, z, r in ((0, 1.0, .17), (.42, .8, .13), (-.42, .8, .13)):                                                # and icicles that hang from it
        I.grow(b, "Body", (x, -1.26 + abs(x) * .3, 4.84), (x, -1.62 + abs(x) * .3, 4.84 - z), r, low=.1, up=(0, 1, 0))

    # ---- legs like pillars, feet like anchors
    for s, tag, dy in ((1, "L", -.18), (-1, "R", .14)):
        hip = (.86 * s, .10, 1.42)
        b.part("Leg" + tag, "Body", "part", "leg", hip)
        foot, claws = F.paw(.98 * s, -.35 + dy, 1.36, 1.75, .56, 3, 1.35)
        b.put("Leg" + tag, F.skin([loft([(.75 * s, .10, 1.75), hip, (.94 * s, .05 + dy, .75), (.96 * s, -.05 + dy, .35)], [(.6, .62), (.76, .80), (.64, .66), (.62, .66)], 8, (0, -1, 0)), *foot], 260, .05, 1)
              .paint(coat).mark(F.below(.70), GOLD, **F.ROUND).mark(F.below(.58), (236, 156, 34), **F.ROUND))
        b.solid("Leg" + tag, claws, lambda c, n: I.step(.42 + .4 * n[:, 2] + .3 * (I.chance(n) - .5)))
    b.part("Tail", "Body", "part", "wag", (0, 1.1, 1.0))
    for x, l, r in ((0, 1.5, .30), (.36, 1.15, .22), (-.36, 1.15, .22)):
        b.solid("Tail", [I.blade([(x * .6, .85, 1.12), (x, 1.2 + l * .4, .72), (x * 1.6, 1.1 + l, .42)], r * 1.3, (0, .3, 1), .5)], coat)
        I.grow(b, "Tail", (x * 1.05, 1.0 + l * .5, .80), (x * 1.8, 1.25 + l * 1.08, .42), r * .62)

    # ---- the flippers: a blade of ice along each, plates of gold and crystals on the shoulder
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        root, elbow, wrist, tip = (1.82, -.10, 4.45), (2.95, .02, 3.65), (3.55, -.42, 2.40), (3.55, -.95, .95)
        b.part("Wing" + tag, "Body", "part", "flap", (root[0] * s, *root[1:]))
        arm = F.skin([m(loft(curve([(1.40, -.05, 4.5), root, elbow, wrist, tip], 6), [(.45, .50), (.56, .64), (.42, .70), (.34, .74), (.28, .66), (.20, .46), (.08, .16)], 8, (0, -1, 0)))], 190, .05, 1).paint(coat)
        b.put("Wing" + tag, arm)
        edge = curve([(2.85, .16, 4.35), (3.92, -.08, 3.30), (4.45, -.72, 1.80), (4.0, -1.45, .20)], 5)
        core = curve([(2.60, .05, 3.65), (3.28, -.22, 2.80), (3.56, -.72, 1.70), (3.66, -1.25, .55)], 5)
        for i in range(5):                                  # the cutting edge, pane by pane
            a, c, p, q = edge[i], edge[i + 1], core[i], core[i + 1]
            y = np.array((0, .13 - .02 * i, 0))
            pane = m(hull([p + y, p - y, q + y, q - y, a + (c - a) * .06, c, (a + c) / 2 + (.10, 0, .04)]))
            b.solid("Wing" + tag, [pane], lambda c_, n: I.step((.12, .42, .22, .55, .8)[i] + .28 * n[:, 2] + .45 * (I.chance(n) - .5)))
        guard = G.place(G.pauldron(.98, G.GOLD, [(0, NIGHT), (.5, NAVY), (1, TOP)], 3), (2.32, -.42, 4.70), (.80, -.62, .28), (-.30, .05, 1))
        b.put("Wing" + tag, guard if s > 0 else W.mirror(guard), studs=False)
        still = G.crystals((1.92, .06, 5.02), (.42, .10, 1), 1.85, I.ICE, 7, 52, [(0, I.BLUE), (1, I.WHITE)], wide=.22, seed=2)
        b.put("Wing" + tag, still if s > 0 else G.mirror(still), studs=False)
        b.spot("Blade" + tag, (4.2 * s, -1.0, 1.4), "Wing" + tag)

    # ---- the scarf: a broad gold band that streams behind
    b.part("Scarf", "Body", "part", "sway", (0, .55, 4.85))
    for x, l in ((-.34, 2.3), (.30, 2.9)):
        c = curve([(x, .50, 4.95), (x * 1.6, 1.15, 4.55), (x * 2.2, 1.55, 3.6), (x * 2.6, 2.25, 4.85 - l)], 5)
        b.solid("Scarf", [loft(c, [(.24, .06), (.30, .06), (.34, .06), (.36, .06), (.38, .06), 0], 4, (0, 1, .4), .5)], lambda p, n: np.where((np.floor((5.2 - p[:, 2]) * 1.6) % 2 == 0)[:, None], gold(p, n), coat(p, n)))

    # ---- head: small for the body, all beak and brow
    P, K = np.array((0, -.62, 5.72)), 1.28
    h = H.placed(P, K, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .15, -.2)))
    skull = hull([(.36, .58, .46), (.42, -.36, .50), (.60, .05, .12), (.56, -.46, .02), (.46, .50, -.40), (.40, -.50, -.30), (.24, .74, .05)], True)
    brow = hull([(.07, -.60, .40), (.11, -.92, .34), (.56, -.52, .54), (.76, .06, .70), (.64, -.32, .34), (.12, -.84, .22), (.32, -.10, .56)])
    head = F.skin(h(skull, *both(brow)), 320, .04, 1, True).paint(coat)
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    head.mark([window(at(.6, .12, -.02), (-1, .15, 0), [(-.34, -.40), (.22, -.52), (.42, -.05), (.30, .40), (-.05, .34), (-.30, .02)], size=K, deep=.8)], GOLD)
    head.mark([window(at(.6, .12, -.02), (-1, .15, 0), [(-.20, -.50), (.22, -.62), (.30, -.16), (-.1, -.12)], size=K, deep=.8)], SNOW)
    H.eyes(b, head, at(.46, -.44, .16), (-.62, .76, -.14), LIGHT, NIGHT, size=1.05, deep=.55)
    up_ = hull([(.25, -.44, .22), (.12, -.62, .34), (.28, -.46, -.12), (.13, -1.42, .20), (.20, -1.30, -.08), (.05, -1.66, .06), (.07, -1.68, -.14)], True)
    hook = horn([(0, -1.46, .04), (0, -1.74, -.06), (0, -1.78, -.34), (0, -1.68, -.52)], .15, 5, 4, up=(1, 0, 0), full=.5)
    b.solid("Head", h(up_, hook), lambda c, n: np.where((c[:, 1] < P[1] - 1.3 * K)[:, None], np.array(NIGHT, float), mix((226, 116, 24), GOLD, .5 + .6 * n[:, 2])))
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", h(*H.teeth((.10, -1.34, -.08), (.25, -.66, -.10), 5, .17, .055)), SNOW)
    hinge = np.array((0, -.36, -.16))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(24, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    b.solid("Jaw", open_(hull([(.28, -.34, -.14), (.24, -.40, -.38), (.17, -1.24, -.15), (.06, -1.48, -.13), (.10, -1.1, -.36)], True)), lambda c, n: np.where((n[:, 2] > .6)[:, None], np.array((172, 40, 66), float), mix((206, 96, 22), GOLD, .3 + .4 * n[:, 2])))
    b.solid("Jaw", open_(hull([(.11, -.42, -.12), (.10, -1.0, -.12), (0, -1.18, -.12), (0, -.8, -.05), (.06, -.45, -.06)], True)), (242, 108, 130))
    # the crown: a gold band, seven crystals, the middle one the highest
    band = lambda r, z: [np.array((r[0] * math.sin(q), .10 - r[1] * math.cos(q), z)) for q in np.linspace(0, 2 * math.pi, 11)[:-1]]        # noqa: E731
    b.solid("Head", h(hull(band((.56, .62), .44) + band((.62, .68), .70))), gold)
    for i, q in enumerate((0, 38, 78, 122)):
        d = np.array((math.sin(math.radians(q)), -math.cos(math.radians(q)), 0))
        l = (1.10, .82, .66, .60)[i]
        I.grow(b, "Head", at(*(d * (.50, .56, 0) + (0, .10, .56))), at(*(d * (.78, .72, 0) + (0, .14 + .1 * (i == 0), .62 + l))), (.20, .16, .14, .14)[i] * K, i > 0, n=6 if i == 0 else 5)
    b.solid("HeadGlow", h(gem((0, -.60, .57), (0, -1, .05), 4, .20, .09, .10)), LIGHT)

    b.spot("Chest", (0, -1.9, 3.4), "Body")
    b.spot("Mouth", at(0, -1.4, -.25), "Jaw")
    b.spot("Crown", at(0, 0, 1.4), "Head")
    # ---- the warlord's gear: a broad belt, a banner on the back with his star
    b.put("Body", G.belt(body, (0, .12, 1.52), (0, 0, 1), .34, [(0, (30, 20, 40)), (.5, (70, 48, 66)), (1, (126, 92, 108))], G.GOLD, (60, 190, 255), jewels=(128, -128), buckle=180), studs=False)
    flag = G.banner(4.5, 1.35, 1.9, (28, 74, 186), G.GOLD, sign=(240, 250, 255))
    b.part("Banner", "Body", "part", "sway", (-.55, 1.25, 3.0))
    b.put("Banner", G.place(flag, (-.62, 1.32, 2.75), (0, -1, .12), (-.10, .22, 1)), studs=False)
    return b
