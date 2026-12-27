"""ZeusEagle (Eternal): the eagle that carries the bolt. A thundercloud with wings: dark storm feathers with burning ones among them, a white head under a golden laurel,
and in its talons the thunderbolt of Zeus, longer than a man.
MOVE: 2.4 s. It draws both wings high and hangs still (WingL, WingR 25 degrees up, 0 to .6), the bolt trembles in its talons; at .9 it beats down with both wings, throws its
legs forward (TalonL, TalonR 40 degrees) and hurls Bolt; it strikes
before it (.94), trembles there until 1.2 while the eagle soars, and flies back into its talons by 1.8.
EFFECT: at .9 Bolt flies ahead and strikes the ground as one tree of yellow light (255, 236, 110) whose trunk splits again and again, a square ring of dust and a low white flash
under it; until then small square sparks jump between SparkL and SparkR; the thundercloud under it (Cloud) lights up from inside twice."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp
from beasts import _blocks, _bolt, _gear as G, _hair as H, _s11_greek as O
from beasts._head import Face

BLUE, DEEP, NIGHT = (58, 104, 226), (30, 48, 150), (24, 30, 84)
WHITE, MIST = (253, 253, 255), (184, 202, 242)
GOLD, HONEY = (255, 200, 60), (222, 140, 30)
LIGHT = (255, 232, 96)
FLIGHT = [(0, NIGHT), (.40, DEEP), (.66, BLUE), (.78, (150, 190, 255)), (1, WHITE)]
COVERT = [(0, NIGHT), (.55, DEEP), (1, (74, 118, 232))]
LEAD = [(0, (120, 146, 214)), (.6, (206, 220, 252)), (1, WHITE)]
RUFF = [(0, MIST), (.45, WHITE), (1, WHITE)]
MAIL = [(0, NIGHT), (.5, BLUE), (1, (120, 168, 255))]


def plume(c, n):
    return mix(mix(DEEP, BLUE, np.clip(n[:, 2] + .4, 0, 1)), NIGHT, np.clip(-n[:, 2], 0, 1) * .8)


def white(c, n):
    return mix(WHITE, MIST, np.clip(.2 - n[:, 2], 0, 1))


def gold(c, n):
    return mix(GOLD, HONEY, np.clip(.35 - .7 * n[:, 2], 0, 1))


def build():
    b = F.Beast("ZeusEagle", "Eternal", 8.0, 10.5)

    # ---- body: upright in the air, the breast thrown out
    b.part("Body", None, "part", "hover", (0, 0, 3.9))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 1.75, 2.75), (0, 1.05, 2.90), (0, .30, 3.30), (0, -.35, 3.95), (0, -.62, 4.65), (0, -.72, 5.25)],
                        [(.48, .40, .38), (.86, .72, .70), (1.16, .98, 1.04), (1.24, .96, 1.12), (.96, .80, .90), (.68, .62, .66)], 8, square=.92),
                   *both(blob((.58, -.62, 3.90), (.56, .56, .80), (-16, 0, 0)), blob((.92, .10, 4.40), (.46, .56, .56)))], 300, .06, 2, True).paint(plume)
    b.put("Body", body)
    # mail of dark feathers below, the white ruff over it
    rows = [[(0, y, z), (w * .6, y + .22, z), (w, y + .75, z + .05)] for z, y, w in ((2.75, -.55, .95), (3.20, -1.05, 1.10), (3.65, -1.40, 1.15))]
    b.put("Body", H.fur(body, rows, (0, .20, -1), .98, 4, MAIL, "covert", both=True, seed=2, full=1.6, lift=1.1), studs=False)
    rows = [[(0, y, z), (w * .7, y + .25, z), (w, y + .80, z), (w * .6, y + 1.35, z + .05), (0, y + 1.5, z + .05)] for z, y, w in ((4.45, -1.62, 1.0), (4.95, -1.60, .86), (5.42, -1.55, .76))]
    b.put("Body", H.fur(body, rows, lambda p, n: (np.sign(p[0]) * .15, n[1] * .3, -1), 1.15, 5, RUFF, "lock", both=True, seed=4, full=1.6, lift=1.4), studs=False)

    # the aegis: a breastplate under the ruff
    metal, gem_ = G.split(G.place(G.chest(.80, G.GOLD, [(0, DEEP), (1, (90, 140, 255))], light=LIGHT), (0, -1.62, 3.34), (0, -1, -.36)), LIGHT)
    b.put("Body", metal, studs=False)
    b.put("BodyGlow", gem_, studs=False)

    # ---- head
    f = Face(b, (0, -1.02, 5.72), 1.50, LIGHT, tilt=10, gape=26, hinge=(0, -.36, -.16))
    skull = hull([(.32, .55, .42), (.40, -.36, .50), (.56, .05, .12), (.54, -.44, .02), (.40, .46, -.34), (.36, -.50, -.30), (.22, .70, .12)], True)
    brow = hull([(.06, -.62, .38), (.11, -.98, .28), (.56, -.54, .56), (.84, .10, .80), (.64, -.32, .34), (.11, -.88, .16), (.30, -.10, .58)])
    head = F.skin(f.h(skull, *both(brow)), 300, .042, 1, True).paint(white)
    f.eyes(head, (.46, -.42, .16), (-.70, .70, -.12), [(-.38, -.16), (-.26, .14), (.40, .32), (.60, .12), (.10, -.28)], [(-.22, -.08), (-.14, .06), (.23, .20), (.25, .03), (.03, -.13)], (22, 26, 70), MIST, deep=.5)
    b.put("Head", head)
    beak = hull([(.26, -.42, .26), (.12, -.62, .38), (.31, -.44, -.13), (.14, -1.24, .26), (.23, -1.16, -.09), (.06, -1.46, .12), (.09, -1.48, -.14)], True)
    hook = horn([(0, -1.24, .08), (0, -1.58, .0), (0, -1.66, -.38), (0, -1.50, -.66)], .19, 6, 5, up=(1, 0, 0), full=.5)
    b.solid("Head", f.h(beak, hook), lambda c, n: np.where((c[:, 2] < f.at((0, -1.55, -.28))[2])[:, None], np.array((44, 40, 78), float), gold(c, n)))
    b.solid("Head", f.h(*both(hull([(.17, -.88, .25), (.24, -.84, .19), (.20, -1.0, .19), (.23, -.98, .12), (.12, -.92, .17)]))), (60, 40, 50))
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(f.hinge)))
    b.solid("Jaw", f.j(hull([(.31, -.32, -.14), (.26, -.40, -.38), (.18, -1.10, -.16), (.07, -1.28, -.14), (.11, -1.02, -.36)], True)), lambda c, n: np.where((n[:, 2] > .6)[:, None], np.array((150, 40, 60), float), mix(HONEY, (150, 84, 26), .3)))
    b.solid("Jaw", f.j(hull([(.11, -.42, -.12), (.11, -.88, -.12), (0, -1.06, -.12), (0, -.7, -.05), (.06, -.45, -.06)], True)), (240, 104, 120))
    # the feathers at the back of its head stand up in anger, the laurel holds them
    for x, y, long, lift in ((0, .30, 1.55, .55), (.22, .28, 1.35, .40), (-.22, .28, 1.35, .40), (.40, .26, 1.10, .15), (-.40, .26, 1.10, .15), (.12, .10, 1.10, .95), (-.12, .10, 1.10, .95)):
        b.put("Head", H.feather(f.at((x, y, .40 - abs(x) * .30)), (x * 1.0, 1, lift), long, .27, [(0, MIST), (.5, WHITE), (.72, (150, 190, 255)), (1, BLUE)], up=(x * 1.6, -.3, 1), bend=.10), studs=False)
    b.put("Head", G.place(G.laurel(.66, G.GOLD, None, 6, 44), f.at((0, .02, .42)), (0, -1, .20), (0, .20, 1), 1.50), studs=False)

    # ---- the wings: storm cloud at the shoulder, night-blue coverts, white tips, lightning between the flight feathers
    W = dict(fold=.42, lift=58, pitch=74, sweep_=6, size=2, lead=LEAD, chord=1.22, seed=3)     # raised like on a coat of arms, the feathers hang like a curtain
    at = (.95, .05, 4.70)
    w = H.wing(at, 6.9, FLIGHT, COVERT, **W)
    knot, tip = np.array(w["wrist"], float), np.array(w["tip"], float)
    m_ = F.turn((0, 0, W["sweep_"]))                        # the plane its feathers lie in: along the wing, and down behind it
    out, back, q = m_ @ np.array((1, 0, 0)), m_ @ np.array((0, 1, 0)), math.radians(W["lift"])
    out = out * math.cos(q) + np.array((0, 0, 1)) * math.sin(q)
    face, q = np.cross(out, back), math.radians(W["pitch"])
    down, face = back * math.cos(q) - face * math.sin(q), face * math.cos(q) + back * math.sin(q)
    for s, tag in ((1, "L"), (-1, "R")):
        m, fl = ((lambda q: q), (lambda q: q)) if s > 0 else (H.mirror, F.flip)
        b.part("Wing" + tag, "Body", "part", "flap", (at[0] * s, at[1], at[2]))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        b.put("Wing" + tag, m(w["arm"]), m(w["hand"]), studs=False)
        for a, r0, long in ((50, .55, 4.15), (66, .50, 3.95), (82, .45, 3.70), (99, .40, 3.35)):          # among the flight feathers some burn: longer than the others
            d = out * math.cos(math.radians(a)) + down * math.sin(math.radians(a))
            q = H.feather(knot + d * r0, d, long, .27, [(0, LIGHT), (1, LIGHT)], face, thick=.85)
            b.put("Wing" + tag + "Glow", m(q), studs=False)
        b.spot("Wing" + tag, tip * (s, 1, 1), "Wing" + tag)

    # ---- legs thrust forward, their feathers like breeches; both talons hold the bolt
    grip = np.array((0, -2.05, 2.05))
    for s, tag in ((1, "L"), (-1, "R")):
        hip = np.array((.66 * s, .05, 3.05))
        knee, heel = np.array((.92 * s, -.82, 2.62)), np.array((.95 * s, -1.05, 2.08))
        b.part("Talon" + tag, "Body", "part", "follow", tuple(hip))        # no walking leg: the flight would tuck it away from the bolt
        thigh = F.skin([loft([hip + (-.1 * s, .2, .25), hip, knee, knee * .5 + heel * .5], [(.44, .56), (.60, .74), (.50, .54), (.28, .28)], 8, (0, 0, 1))], 100, .05, 1).paint(plume)
        b.put("Talon" + tag, thigh)
        b.put("Talon" + tag, H.fur(thigh, [[knee + (.45 * s, .15, .1), knee + (.1 * s, -.35, .25), knee + (-.40 * s, .1, .1)], [knee + (.45 * s, .5, .3), knee + (.1 * s, .1, .55), knee + (-.4 * s, .5, .3)]], (0, -.5, -1), .75, 3, MAIL, "covert", full=1.6), studs=False)
        foot = np.array((.95 * s, grip[1] + .55, grip[2] + .10))
        b.put("Talon" + tag, F.skin([loft([knee * .5 + heel * .5, heel, foot], [.27, .25, .30], 7, (0, 0, 1)), blob(foot, (.34, .34, .30))], 100, .045, 1).paint(gold), studs=False)
        b.put("Talon" + tag, G.neck_rings(F.bare([loft([heel + (0, .1, .1), foot - (0, .1, .02)], [.26, .28], 8, (0, 0, 1))]), [heel * .7 + foot * .3, heel * .3 + foot * .7], 1, .20, G.GOLD, .10), studs=False)
        for x in (-.26, 0, .26):                            # the toes close over the bolt, one from behind below it
            r = foot + (x, -.12, .02)
            c = [r, r + (x * .35, -.42, .26), r + (x * .45, -.78, .04), r + (x * .40, -.84, -.34)]
            b.solid("Talon" + tag, [loft(F.curve(c, 4), [.17, .17, .16, .14, .11], 6, (1, 0, 0))], gold)
            b.put("Talon" + tag, G.claw([c[3] + (0, .02, .06), c[3] + (0, .16, -.24), c[3] + (0, .38, -.36)], .13, [(0, (40, 38, 76)), (1, (110, 116, 170))], up=(0, -1, -.4)), studs=False)
        r = foot + (0, .05, -.18)
        b.solid("Talon" + tag, [loft([r, r + (0, -.16, -.30), r + (0, -.44, -.40)], [.16, .16, .12], 6, (1, 0, 0))], gold)

    # ---- the thunderbolt as on Greek vases: a golden grip, at each end a cup from which five prongs of light open like a lily. No zigzags (docs/CREATURE_BRIEF.md, signs)
    b.part("Bolt", "Body", "part", "sway", tuple(grip))
    b.part("BoltGlow", "Bolt", "glow", glow=LIGHT)
    way = {s: O.unit((1.0 * s, -.10, .16 * s)) for s in (1, -1)}
    end = lambda s, t: grip + (.55 * s, 0, 0) + way[s] * t                                                       # noqa: E731
    rod = [(.80, .15), (.66, .24), (.50, .15), (0, .15)]
    b.solid("Bolt", [loft([end(-1, t) for t, _ in rod] + [grip] + [end(1, t) for t, _ in rod[::-1]], [r for _, r in rod] + [.20] + [r for _, r in rod[::-1]], 8, (0, 0, 1))], O.GOLD)
    for s in (1, -1):
        up = O.unit((0, 0, 1) - way[s] * way[s][2])
        at_ = lambda t, z: end(s, t) + up * z                                                                    # noqa: E731, B023
        b.solid("Bolt", [loft([at_(t, 0) for t in (.74, .90, 1.12, 1.18)], [.15, .20, .34, .28], 8, (0, 0, 1))], O.GOLD)
        # the middle one: straight and longest. All five start in one point inside the cup, so that the far twin (beast_far.py) keeps the bundle as one piece
        prongs = [loft([at_(t, 0) for t in (.95, 1.25, 1.8, 2.6, 3.5, 4.4)], [0, .13, .16, .19, .13, 0], 6, up)]
        # two on each side open outward, all five in one plane as on the vases: prongs all round would be a cross with bent arms when seen from the end
        for z, line in ((z, q) for z in (1, -1) for q in (((.95, 0), (1.30, .46), (1.72, .74), (2.12, .90), (2.42, 1.14)), ((.95, 0), (1.75, .26), (2.45, .40), (3.0, .56), (3.40, .84)))):
            prongs.append(loft(curve([at_(t, z * q) for t, q in line], 6), [0, .14, .17, .16, .13, .08, 0], 6, (0, 1, 0)))
        for a, e, w_, seed in (((3.0, .10), (3.95, .52), .055, 1), ((3.0, -.10), (3.9, -.50), .05, 2), ((2.0, .88), (2.95, 1.22), .05, 4)):      # small sparks that branch off
            prongs += _bolt.fork(at_(*a), at_(*e), (0, -1, 0), w_, 3, 46, seed=seed)
        b.solid("BoltGlow", prongs, LIGHT)
        b.spot("Spark" + ("L" if s > 0 else "R"), end(s, 3.3), "Bolt")

    # ---- tail: a broad fan, white at the edge
    b.part("Tail", "Body", "part", "fan", (0, 1.55, 2.90))
    b.put("Tail", H.fan((0, 1.40, 2.92), (0, 1, -.55), 3.1, 7, FLIGHT, 86, up=(0, .55, 1), cover=COVERT, bend=.05, point=.24), studs=False)

    # ---- it rises out of the storm: a cloud under its tail, dark, with light in its belly
    b.part("Cloud", "Body", "part", "float", (0, .9, 1.2))
    b.part("CloudGlow", "Cloud", "glow", glow=LIGHT)
    puffs = ((0, .75, 1.45, .98), (.98, .50, 1.22, .76), (-.98, .70, 1.15, .82), (.62, 1.70, 1.32, .78), (-.58, 1.82, 1.42, .72), (1.72, .95, 1.02, .52), (-1.78, 1.05, .98, .56), (.10, -.12, 1.02, .58), (1.30, 1.65, 1.02, .46), (-1.32, .10, .88, .46))
    ball = lambda p, q: (np.sign(p[0]) * np.abs(p[0]) ** .80 * (q * 1.02, q, q * .80), p[1])                      # noqa: E731  a round puff with a hint of the block
    b.solid("Cloud", [F.move(ball(blob((0, 0, 0), (1, 1, 1)), q), (x, y, z), (0, 0, 40 * x)) for x, y, z, q in puffs],
            lambda c, n: ramp([(-1, (40, 48, 118)), (-.45, (78, 96, 176)), (-.05, (190, 208, 248)), (.4, (236, 243, 255)), (1, (255, 255, 255))], n[:, 2]))
    b.solid("CloudGlow", [_blocks.block((x, y, z), (q, q, q * .6), (4, 6, 14), .36) for x, y, z, q in ((.05, .60, .72, .62), (.80, 1.10, .70, .42), (-.85, .85, .58, .46))], LIGHT)      # it glows from inside, below
    b.spot("Mouth", f.at((0, -1.3, -.3)), "Head")
    b.spot("Bolt", grip, "Bolt")
    b.spot("Cloud", (0, .9, 1.2), "Cloud")
    return b
