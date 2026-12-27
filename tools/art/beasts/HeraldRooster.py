"""HeraldRooster (Sacred): the herald of the gods, a cockatrice. A rooster with a comb of flame that screams at the sunrise, the wings and the tail of a dragon, the winged
shin guards of Hermes and two snakes of gold wound round the end of its tail.
MOVE: 2.2 s. It sinks down with its neck drawn in (0 to .4), stamps LegL (.4), then stretches up to its toes, throws the Head back by 35 degrees with an open Jaw and tears both
wings wide open (.5 to .8); it crows for a second with a trembling Wattle (.8 to 1.8) and shakes itself (2.2).
EFFECT: while it crows sunrise rays, nine broad flat beams from gold (255, 210, 90) to red, turn slowly out of Sun on its breast; three rings of sound made of short golden
strokes leave Mouth; the comb burns twice as high; feathers of light fly from HeelL and HeelR at the stamp."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp
from beasts import _gear as G, _hair as H, _s11_greek as O, _s7_face as E
from beasts._head import Face

RED, FLAME, WINE = (226, 66, 44), (255, 122, 56), (122, 22, 40)
GOLD, SUN, AMBER = (255, 200, 62), (255, 232, 130), (214, 122, 24)
WHITE, DARK = (255, 252, 240), (52, 24, 38)
LIGHT = (255, 206, 80)
SKIN = [(0, WHITE), (.20, (255, 240, 180)), (.45, GOLD), (.72, FLAME), (1, (206, 40, 48))]
HACKLE = [(0, (196, 84, 22)), (.40, GOLD), (1, SUN)]
SCALE = [(0, WINE), (.5, RED), (1, FLAME)]
THIGH = [(0, WINE), (.55, RED), (.80, FLAME), (1, GOLD)]
BURN = [(0, (255, 214, 80)), (.35, (255, 140, 40)), (.75, (236, 48, 40)), (1, (176, 20, 44))]


def hide(c, n):
    return mix(mix(RED, FLAME, np.clip(n[:, 2], 0, 1) * .8), WINE, np.clip(-n[:, 2], 0, 1) * .85)


def gold(c, n):
    return mix(GOLD, AMBER, np.clip(.35 - .7 * n[:, 2], 0, 1))


def wing(b, tag, s):
    """a dragon's wing in the colours of a sunrise: an arm, four fingers, skins between them"""
    k, m = np.array((s, 1, 1)), (lambda q: q) if s > 0 else flip
    root, elbow, wrist = np.array((.72, -.05, 4.05)), np.array((1.95, .75, 4.75)), np.array((2.55, .15, 6.55))
    b.part("Wing" + tag, "Body", "part", "flap", tuple(root * k))
    tips = [[wrist, (3.55, .20, 7.75), (4.85, .55, 8.15)], [wrist, (3.95, .55, 6.55), (5.35, 1.15, 6.25)], [wrist, (3.60, .85, 5.35), (4.75, 1.65, 4.35)], [wrist, (2.95, 1.05, 4.55), (3.55, 1.95, 3.05)]]
    inner = [[wrist, elbow, (2.15, 1.75, 2.75)], [root + (0, .1, .1), (1.0, 1.0, 3.25), (1.05, 1.55, 2.55)]]
    lines = [*tips, *inner]
    for i, (a, c) in enumerate(zip(lines, lines[1:])):
        shape, grid, _ = F.web(a, c, .20, .10, 5, .06)
        o, far = wrist * k if i < 4 else root * k, 3.6 if i < 4 else 2.4
        b.put("Wing" + tag, F.bare([m(shape)]).paint(lambda p, n: ramp(SKIN, np.linalg.norm(p - o, axis=1) / far)), studs=False)       # noqa: B023
    arm = F.skin([m(loft([root - (.1, 0, 0), root * .5 + elbow * .5, elbow], [.40, .42, .30], 7, (0, 0, 1))), m(loft([elbow, elbow * .5 + wrist * .5, wrist], [.32, .33, .24], 7, (0, 1, 0))), m(blob(elbow, (.34,) * 3))], 170, .05, 1)
    b.put("Wing" + tag, arm.paint(hide))
    for t in tips:
        c = curve(t, 5)
        b.solid("Wing" + tag, [m(loft(c, [.17, .15, .13, .11, .08, .045], 5, (0, 1, 0)))], hide)
        d = O.unit(c[-1] - c[-2])
        q = G.claw([c[-1] - d * .08, c[-1] + d * .22, c[-1] + d * .42 + (0, 0, -.12)], .10, [(0, WINE), (1, SUN)], up=(0, 1, .2))
        b.put("Wing" + tag, q if s > 0 else H.mirror(q), studs=False)
    q = G.claw([wrist, wrist + (-.05, -.45, .45), wrist + (.05, -.95, .30)], .20, [(0, WINE), (.5, AMBER), (1, SUN)], cuff=G.GOLD, up=(0, 0, 1))
    b.put("Wing" + tag, q if s > 0 else H.mirror(q), studs=False)
    fringe = H.row(arm if s > 0 else H.mirror(arm), [root + (.15, -.32, .15), root * .5 + elbow * .5 + (0, -.30, .15), elbow + (0, -.25, .1)], (.5, .6, -1), 6, 1.0, HACKLE, "covert", 3, full=1.6)[0]
    b.put("Wing" + tag, fringe if s > 0 else H.mirror(fringe), studs=False)        # golden feathers over the shoulder
    b.spot("Wing" + tag, np.array(tips[0][-1]) * k, "Wing" + tag)


def build():
    b = F.Beast("HeraldRooster", "Sacred", 8.0, 8.0)

    # ---- body: chest out, neck up, the tail of a dragon behind it
    b.part("Body", None, "part", "breathe", (0, .1, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 1.75, 2.85), (0, 1.10, 2.90), (0, .30, 3.05), (0, -.45, 3.45), (0, -.80, 4.15), (0, -.72, 4.95), (0, -.78, 5.60)],
                        [(.54, .52, .48), (.86, .74, .76), (1.08, .90, 1.02), (1.10, .92, 1.10), (.82, .74, .86), (.58, .58, .60), (.50, .50, .50)], 8, square=.92),
                   *both(blob((.52, -.62, 3.35), (.54, .56, .78), (-18, 0, 0)))], 300, .06, 2, True).paint(hide)
    b.put("Body", body)
    # scales on the breast, golden hackles that fall over neck and shoulders
    rows = [[(-w, y + .55, z + .10), (-w * .55, y + .12, z), (0, y, z - .05), (w * .55, y + .12, z), (w, y + .55, z + .10)] for z, y, w in ((2.55, -.75, .95), (2.95, -1.10, 1.0), (3.35, -1.30, 1.0))]
    b.put("Body", G.scales(body, rows, (0, .1, -1), .66, [6, 6, 6], SCALE, .52, 12), studs=False)
    ring = lambda z, y, w, d: [(0, y, z), (w * .7, y + .25, z), (w, y + d * .5, z), (w * .7, y + d * .85, z + .05), (0, y + d, z + .05)]                # noqa: E731
    b.put("Body", H.fur(body, [ring(4.35, -1.55, .92, 1.75), ring(4.90, -1.38, .72, 1.35), ring(5.40, -1.32, .60, 1.12)], lambda p, n: (n[0] * .5, n[1] * .45, -1), 1.35, 7, HACKLE, "lock", 4, True, thick=.46, lift=1.4, full=1.55, curl=.06), studs=False)
    # the sun on its breast
    metal, disc = G.split(G.place(G.jewel(.36, None, G.GOLD, LIGHT, 8), (0, -1.62, 3.70), (0, -1, -.05)), LIGHT)
    rays = [G.place(G.fin((0, -.02, .40), (0, 0, 1), (1, 0, 0), .58 if i % 2 == 0 else .36, .13, G.GOLD, "leaf", .5), (0, -1.60, 3.70), (0, -1, -.05), roll=i * 36) for i in range(10)]
    b.put("Body", metal, *rays, studs=False)
    b.put("BodyGlow", disc, studs=False)
    b.spot("Sun", (0, -1.9, 3.70), "Body")

    # ---- legs of a fighting cock: scaled shanks, spurs, the winged guards of the herald
    for s, tag, dy in ((1, "L", -.30), (-1, "R", .25)):
        hip = np.array((.66 * s, .15, 2.75))
        knee, heel, foot = hip + (.18 * s, -.42 + dy, -.72), hip + (.18 * s, .32 + dy, -1.38), hip + (.20 * s, -.10 + dy, -2.75)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.1 * s, .05, .35), hip, knee, knee * .5 + heel * .5], [(.42, .54), (.60, .76), (.48, .56), (.27, .29)], 8, (0, -1, 0))], 110, .05, 1).paint(hide)
        b.put("Leg" + tag, thigh)
        b.put("Leg" + tag, H.fur(thigh, [[knee + (.45 * s, .25, .0), knee + (.1 * s, -.45, .0), knee + (-.42 * s, .25, .0)], [knee + (.5 * s, .35, .45), knee + (.1 * s, -.40, .45), knee + (-.42 * s, .35, .45)]], (0, .30, -1), .74, 6, THIGH, "covert", 5, full=1.6), studs=False)
        toes, claws = F.talons(foot[0], foot[1], l=2.15, r=.25, h=.40)
        shank = F.skin([loft([knee * .6 + heel * .4, heel, heel * .4 + foot * .6, foot + (0, 0, .25)], [.27, .29, .24, .29], 7, (0, -1, 0)), *toes], 250, .045, 1)
        b.put("Leg" + tag, shank.paint(gold), studs=False)
        b.solid("Leg" + tag, claws, DARK)
        mid = heel * .55 + foot * .45
        b.put("Leg" + tag, G.place(G.greave(.60, [(0, (150, 70, 24)), (1, SUN)], [(0, (240, 240, 250)), (1, WHITE)], .8), mid + (0, -.34, 0), (0, -1, -.05), heel - foot), studs=False)
        b.put("Leg" + tag, G.claw([mid + (0, .18, .10), mid + (0, .62, .12), mid + (0, 1.0, .52)], .15, [(0, AMBER), (1, WHITE)], cuff=G.GOLD, up=(0, 0, -1)), studs=False)          # spur
        for i, (long, z) in enumerate(((1.30, .95), (1.10, .50), (.85, .10))):     # a small wing on the outer side of each guard
            b.put("Leg" + tag, H.feather(mid + (.30 * s, -.05 + .05 * i, .20 - .16 * i), (.42 * s, .85, z), long, .19, [(0, AMBER), (.3, GOLD), (.55, WHITE), (1, WHITE)], up=(s, -.4, .1), bend=.10), studs=False)
        b.spot("Heel" + tag, mid + (.4 * s, .7, .5), "Leg" + tag)

    # ---- head, thrown up to crow
    f = Face(b, (0, -.98, 5.95), 1.36, LIGHT, tilt=-16, gape=36, hinge=(0, -.34, -.16))
    skull = hull([(.32, .50, .42), (.40, -.36, .48), (.52, .05, .12), (.52, -.44, .02), (.38, .44, -.34), (.36, -.50, -.30), (.20, .64, .10)], True)
    brow = hull([(.06, -.60, .38), (.12, -.94, .28), (.55, -.52, .54), (.80, .10, .76), (.62, -.30, .34), (.12, -.84, .18), (.30, -.10, .56)])
    head = F.skin(f.h(skull, *both(brow)), 280, .042, 1, True).paint(hide)
    f.eyes(head, (.45, -.42, .16), (-.70, .70, -.12), [(-.38, -.16), (-.26, .14), (.40, .32), (.58, .12), (.10, -.27)], [(-.22, -.08), (-.14, .06), (.23, .20), (.25, .03), (.03, -.13)], DARK, WINE, deep=.5)
    b.put("Head", head)
    beak = hull([(.24, -.42, .24), (.11, -.60, .36), (.28, -.44, -.12), (.12, -1.20, .22), (.20, -1.10, -.08), (.05, -1.42, .08), (.07, -1.44, -.12)], True)
    hook = horn([(0, -1.20, .06), (0, -1.50, -.02), (0, -1.58, -.30), (0, -1.46, -.52)], .16, 5, 4, up=(1, 0, 0), full=.5)
    b.solid("Head", f.h(beak, hook), gold)
    b.solid("Head", f.h(*both(hull([(.15, -.86, .22), (.22, -.82, .16), (.18, -.98, .16), (.21, -.96, .10), (.10, -.9, .15)]))), DARK)
    b.part("HeadTeeth", "Head", "face")
    b.solid("HeadTeeth", f.h(*E.row((.22, -.62, -.10), (.13, -1.12, -.06), 4, (.17, .13), .05)), WHITE)          # a cockatrice has teeth in its beak
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(f.hinge)))
    up = F.turn((f.tilt + f.gape, 0, 0)) @ np.array((0, 0, 1.0))
    b.solid("Jaw", f.j(hull([(.29, -.32, -.14), (.25, -.40, -.38), (.16, -1.06, -.16), (.06, -1.24, -.14), (.10, -.98, -.36)], True)), lambda c, n: np.where((n @ up > .8)[:, None], np.array((150, 20, 50), float), gold(c, n)))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", f.j(hull([(.10, -.42, -.12), (.10, -.86, -.12), (0, -1.06, -.06), (0, -.7, -.04), (.06, -.45, -.06)], True)), LIGHT)
    b.part("Wattle", "Jaw", "part", "sway", tuple(f.at((0, -.55, -.52))))
    for s in (1, -1):                                       # the wattles hang like two flames upside down
        a = f.j(([np.array(p, float) for p in ((.12 * s, -.52, -.32),)], []))[0][0][0]
        b.solid("Wattle", [E.body(a, (.06 * s, -.05, -1), (.6 * s, -.3, 0), 1.25, .27, .16, .5, 6)], lambda c, n: ramp([(0, WINE), (.5, RED), (1, FLAME)], (a[2] - c[:, 2]) / 1.2))       # noqa: B023
    # the comb: five tongues of fire in the rhythm of a rooster's comb, light in their hearts
    b.part("Comb", "Head", "part", "wave", tuple(f.at((0, 0, .50))))
    b.part("CombGlow", "Comb", "glow", glow=LIGHT)
    for y, long, wide, lean in ((-.56, .95, .24, -.40), (-.26, 1.45, .31, -.12), (.08, 1.85, .35, .22), (.38, 1.55, .31, .60), (.60, 1.15, .25, 1.05)):
        root, way = f.at((0, y, .40 - .10 * abs(y))), F.turn((f.tilt, 0, 0)) @ np.array((0, lean, 1.0))
        shells, hearts = E.flame(root, way, (0, 1, .1), long * 1.2, wide * 1.25, .24, 1, .80)
        b.solid("Comb", shells, E.tone(root, long * 1.15, BURN))
        b.solid("CombGlow", hearts, LIGHT)

    # ---- the tail: a dragon's, with plates; it rises behind the bird and carries the staff of the herald
    b.part("Tail", "Body", "part", "swish", (0, 1.60, 2.90))
    line = curve([(0, 1.45, 2.90), (0, 2.45, 2.55), (0, 3.45, 2.55), (.10, 4.25, 3.25), (.15, 4.45, 4.35), (.10, 4.05, 5.40)], 14)
    r = np.interp(np.arange(15), (0, 4, 14), (.56, .42, .16))
    tail = F.skin([loft(line, [(q * .95, q) for q in r], 8, (1, 0, 0))], 210, .055, 1).paint(hide)
    b.put("Tail", tail)
    down = []
    for i in range(15):
        p, t, side = F.along(line, i)
        o = np.cross((1.0, 0, 0), t)
        down.append(o if o[2] < 0 or o[1] > 0 and i > 8 else -o)
    b.solid("Tail", F.scutes(line[:14], r[:14] * .82, r[:14] * .98, lambda i: down[i], .08), gold)
    b.put("Tail", G.crest(tail, [line[i] - np.array(down[i]) * r[i] for i in range(0, 13, 2)], 9, .95, SCALE, "plate", edge=G.GOLD, rise=(1.0, .9, .55)), studs=False)
    e, d = line[-1], O.unit(line[-1] - line[-2])
    x = np.array((1.0, 0, 0))
    y = np.cross(d, x)
    b.solid("Tail", [loft([e - d * .15, e + d * .1, e + d * 1.85, e + d * 1.95], [.14, .09, .08, .05], 6, x)], O.GOLD)
    for k in (1, -1):                                       # two snakes wound round the staff
        t = np.linspace(0, 1, 13)
        c = [e + d * (.10 + 1.55 * q) + (x * math.cos(q * 8.2 + (0 if k > 0 else math.pi)) + y * math.sin(q * 8.2 + (0 if k > 0 else math.pi)) * .8) * (.12 + .22 * math.sin(math.pi * q)) for q in t]
        b.solid("Tail", [loft(c, [.03, .055, .07, .075, .075, .075, .075, .075, .075, .075, .07, .09, .05], 5, d)], lambda p, n: mix(WHITE, (200, 206, 230), np.clip(.4 - n[:, 2], 0, 1)))
        for i, (long, lift) in enumerate(((1.20, .75), (1.0, .35), (.75, -.02))):          # and its pair of wings
            b.put("Tail", H.feather(e + d * (1.62 - .12 * i), x * k + d * lift, long, .17, [(0, AMBER), (.35, GOLD), (.6, WHITE), (1, WHITE)], up=y, bend=.06), studs=False)
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    b.solid("TailGlow", [blob(e + d * 2.08, (.20, .20, .20))], LIGHT)

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Mouth", f.at((0, -1.4, -.1)), "Head")
    b.spot("TailTip", e + d * 2.1, "Tail")
    return b
