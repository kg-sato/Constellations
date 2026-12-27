"""MillenniumCrane (Eternal): the crane that has danced for a thousand years. Its wings are folding screens of black lacquer and gold leaf, and on them the sun
rises and sets from panel to panel; its beak is a sword with a gold guard. It stands on one leg, taller than a house, while paper cranes circle below.
MOVE: one slow dance step: it folds both screens before its breast and bows (0 to 0.62 s), opens them, and they lift it off the ground, the beak to the sky
(1.05 s); it changes its feet in the air, floats (to 1.85 s) and comes down on its old foot (2.3 s).
EFFECT: a thin ring of gold twinkles on the ground as it leaves it; white and gold feathers (255, 206, 90) rise out of ScreenL and ScreenR, four of them circle
Crown; its suns light up. Written in src/client/Pets/Moves/S13.luau."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import _s13_time as T  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, hull, loft, window  # noqa: E402

A = np.array
WHITE, SHADE, INK, DARK = (252, 250, 248), (176, 182, 214), (36, 34, 54), (18, 16, 30)
RED, LIGHT = (222, 52, 44), (255, 214, 110)
GOLD = [(0, (146, 88, 30)), (.5, (236, 178, 66)), (1, (255, 234, 156))]
LEAF = [(0, (206, 140, 46)), (.5, (246, 196, 84)), (1, (255, 236, 160))]
LACQUER = [(0, (10, 9, 20)), (.5, (32, 29, 50)), (1, (84, 78, 116))]
QUILL = [(0, SHADE), (.4, WHITE), (.66, WHITE), (.72, (52, 48, 78)), (1, INK)]
DOWN = [(0, (170, 176, 210)), (.5, (240, 240, 248)), (1, (255, 255, 255))]
BLACK = [(0, INK), (.6, (62, 58, 92)), (1, (128, 122, 170))]
snow = lambda c, n: F.mix(WHITE, SHADE, np.clip(.30 - .75 * n[:, 2], 0, 1))         # noqa: E731


def panel(q, n, back=False):
    """a leaf of a folding screen through its four corners: a black frame round a field of gold leaf; back = the lacquer side"""
    c = q.mean(0)
    y = -T.unit(n)
    z = T.unit(A((0, 0, 1.0)) - y * y[2])
    x = np.cross(y, z)
    return G.place(G.plaque([((p - c) @ x, (p - c) @ z) for p in q], LACQUER if not back else GOLD, LEAF if not back else LACQUER, .10 if not back else .06, .07, .02, .03), c, n)


def wing(b, tag, side):
    name = "Wing" + tag
    m = (lambda s: s) if side > 0 else H.mirror
    put = lambda s: T.wear(b, name, m(s), LIGHT)                                    # noqa: E731
    b.part(name, "Body", "part", "flap", (.62 * side, .10, 6.25))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    arm = F.curve([(.45, .15, 6.10), (1.55, .45, 6.55), (2.55, .55, 7.65), (3.20, .30, 8.95), (3.55, .05, 9.85)], 6)
    turned, long = np.interp(range(7), (0, 2, 4, 6), (-96, -58, -14, 52)), (2.10, 2.75, 3.15, 3.30, 3.20, 2.85, 2.20)
    ends, roots = [], []
    for i in range(7):                                      # the hinges of the screen: every second one lies in front
        a, d = math.radians(turned[i]), (.40 if i % 2 else -.30)
        ends.append(arm[i] + A((math.cos(a), .20, math.sin(a))) * long[i] + (0, d, 0))
        roots.append(arm[i] + (0, d * .35 + .06, 0))
    for i in range(6):
        q = A([roots[i], roots[i + 1], ends[i + 1], ends[i]])
        n = T.unit(np.cross(q[2] - q[0], q[3] - q[1]))
        n = n if n[1] < 0 else -n
        q = q.mean(0) + (q - q.mean(0)) * .985
        put(panel(q + n * .03, n))
        put(panel(q - n * .03, -n, True))
        # the sun goes up from panel to panel and down again; hills of ink below it
        at = lambda u, v: (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v          # noqa: E731,B023
        high = (.70, .50, .36, .32, .42, .60)[i]
        put(T.disc(at(.5, high) + n * .13, n, (.24, .30, .36, .36, .32, .24)[i], .05, LIGHT, 10))
        p = [at(u, v) + n * .13 for u, v in ((.12, .92), (.88, .92), (.88, .80), (.62, .70 if i % 2 else .80), (.38, .80 if i % 2 else .68), (.12, .84))]
        put(G.solid([A(p) + n * h for h in (-.04, .03)], (62, 54, 84)))
        way = T.unit(ends[i] + ends[i + 1] - roots[i] - roots[i + 1])
        for u in (.22, .74):                                # feathers that reach out below each leaf
            e = q[3] * (1 - u) + q[2] * u
            put(G.fin(e - way * .55 - n * .02, way, np.cross(way, n), (1.75, 1.95)[u > .5] + .20 * (i > 2), .30, QUILL if i < 5 else BLACK, "leaf", .30))
        for u in (.25, .75):                                # short feathers lie over the hinges, in front and behind
            e = roots[i] * (1 - u) + roots[i + 1] * u
            put(G.fin(e + n * .17 - way * .34, way, np.cross(way, n), 1.10, .36, DOWN, "scale", .26))
            put(G.fin(e - n * .17 - way * .34, way, np.cross(way, n), 1.25, .36, DOWN, "scale", .26))
    bone = F.skin([loft(arm, [(.34, .30), (.36, .32), (.30, .27), (.26, .24), (.22, .20), (.18, .16), (.10, .10)], 7, (0, 1, 0))], 120, .05, 1).paint(snow)
    b.put(name, m(bone))
    for i in (2, 4):                                        # gold hinges on the arm
        put(T.ring(arm[i], arm[i + 1] - arm[i - 1], .30 - .03 * i / 2, .10, .10, GOLD, 10))
    put(H.feather(arm[6] - (0, 0, .3), A((.45, .05, 1.0)), 1.35, .20, BLACK, up=(0, -1, 0)))
    b.spot("Screen" + tag, A((4.3, .2, 8.0)) * (side, 1, 1), name)


def paper(at, way, k, colour):
    """a folded paper crane"""
    s = [hull([(0, -.35, 0), (0, .35, 0), (.13, 0, .02), (-.13, 0, .02), (0, 0, -.16), (0, .05, .16)]),
         hull([(.02, -.05, .16), (.05, -.15, .10), (.05, .18, .10), (.62, .10, .42), (.02, .10, .14)]), hull([(-.02, -.05, .16), (-.05, -.15, .10), (-.05, .18, .10), (-.62, .10, .42), (-.02, .10, .14)]),
         hull([(.05, -.25, .02), (-.05, -.25, .02), (0, -.30, -.06), (0, -.56, .40), (0, -.50, .42)]), hull([(0, -.56, .42), (.03, -.52, .36), (-.03, -.52, .36), (0, -.76, .28)]), hull([(.05, .25, .02), (-.05, .25, .02), (0, .30, -.06), (0, .74, .40)])]
    f = F.bare([(q[0] * k, q[1]) for q in s])
    f = G.place(f, at, way)
    f.c = [A(colour, float) if colour == LIGHT else A(colour, float) * (.80 + .20 * max(F.normal(q)[2], 0)) for q in f.q]
    return f


def build():
    b = F.Beast("MillenniumCrane", "Eternal", 8.0, 10.5)

    # ---- body: a lean egg, its breast raised
    b.part("Body", None, "part", "breathe", (0, .2, 5.4))
    body = F.skin([loft([(0, 1.85, 4.85), (0, 1.2, 5.05), (0, .3, 5.35), (0, -.5, 5.72), (0, -1.05, 6.12)], [(.44, .42), (.94, .80), (1.18, .98, 1.12), (1.10, .94, 1.22), (.70, .70)], 8, square=.92), blob((0, -.72, 5.42), (.98, .72, .92), (-24, 0, 0))], 220, .055, 2, True).paint(snow)
    b.put("Body", body)
    flow = lambda p, n: A((p[0] * .15, 1.0, -.55))                                  # noqa: E731
    b.put("Body", H.fur(body, [[(.25, 1.0, 5.8), (.75, .95, 5.3), (.55, .9, 4.6)], [(.25, .3, 6.2), (.90, .2, 5.6), (.70, .1, 4.7)], [(.25, -.45, 6.5), (.80, -.5, 5.9), (.60, -.6, 5.0)]], flow, 1.15, 4, DOWN, "covert", seed=3, both=True, full=1.6, thick=.24, lift=.5, sway=0), studs=False)
    front = lambda p, n: A((p[0] * .2, .15, -1.0))                                  # noqa: E731
    b.put("Body", H.fur(body, [[(.0, -.9, 5.1), (.55, -.75, 5.2)], [(.0, -1.2, 5.6), (.6, -.95, 5.7)]], front, .95, 3, DOWN, "covert", seed=5, both=True, full=1.6, thick=.24, lift=.5, sway=0), studs=False)
    # an obi of black and gold with a stone, ribbons and tassels
    axis = A((0, 1, -.42))
    T.wear(b, "Body", G.belt(body, (0, .55, 5.22), axis, .52, LACQUER, GOLD, gem=RED, jewels=(62, -62), buckle=180))
    for s in (1, -1):
        p, o = G.spot(body, (0, .55, 5.22), axis, 112 * s, .5)
        q = p + o * .14
        T.wear(b, "Body", G.ribbon([q, q + (.10 * s, .16, -.50), q + (.04 * s, .10, -1.05), q + (.16 * s, .34, -1.55)], .15, [(0, (150, 24, 34)), (.5, RED), (1, (255, 130, 100))], up=(s, 0, 0), curl=26))
        T.wear(b, "Body", G.place(G.tassel(.50, RED, GOLD), q + (0, -.22, -.10)))

    # ---- legs: black stilts with gold rings; one is lifted for the next step
    shank = T.coat((104, 98, 140), (52, 48, 76), DARK)
    for tag, s, hip, knee, heel, foot, lift in (("L", 1, (.50, .35, 4.85), (.62, -.20, 4.05), (.64, .42, 2.45), (.62, .02), 0), ("R", -1, (-.50, .35, 4.85), (-.70, -.80, 4.55), (-.72, -.50, 3.05), (-.70, -.95), 1.75)):
        up, low = T.birdleg(b, tag, hip, knee, heel, foot, ((.64, .86), .34, .21, .15), snow, lambda c, n, k=A(knee): np.where((np.linalg.norm(c - k, axis=1) < .52)[:, None], snow(c, n), shank(c, n)), GOLD, 2.0, .17, tris=(90, 230), lift=lift)
        h, k, w = A(hip), A(knee), A(heel)
        way = T.unit(k - h)
        b.put("Leg" + tag, G.scales(up, [[h * (1 - t) + k * t + q for q in ((-s * .5, -.5, 0), (s * .1, -.8, 0), (s * .8, 0, 0), (s * .1, .8, 0), (-s * .5, .5, 0))] for t in (.86, .46, .08)], way, 1.10, 5, DOWN, .46, 9), studs=False)
        T.wear(b, "Shin" + tag, G.neck_rings(low, [w + (A((*foot, lift + .3)) - w) * .22, w + (A((*foot, lift + .3)) - w) * .52], 3, .17, GOLD, .07))
        T.wear(b, "Shin" + tag, G.claw([w + (0, .10, 0), w + (0, .34, .06), w + (0, .50, .30)], .10, GOLD))
    b.spot("FootR", (-.70, -1.0, 1.75), "ShinR")

    # ---- neck: white, with the black throat of a crane
    b.part("Neck", "Body", "part", "nod", (0, -.80, 6.05))
    line = F.curve([(0, -.70, 5.85), (0, -1.45, 6.35), (0, -1.62, 7.20), (0, -1.22, 8.10), (0, -1.30, 8.95), (0, -1.72, 9.42)], 11)
    r = np.linspace(.54, .27, 12)
    neck = F.skin([loft(line, [(q * .92, q) for q in r], 8, (0, 1, 0))], 230, .045, 1).paint(snow)
    for i, z in enumerate((9.25, 8.80, 8.35, 7.90, 7.45, 7.00)):        # ink that runs down the throat
        neck.mark([window((0, -1.4, z), (0, 1, 0), [(-.30 + .03 * i, .28), (.30 - .03 * i, .28), (.22 - .02 * i, -.24), (0, -.44), (-.22 + .02 * i, -.24)], deep=1.2)], INK, False, least=-.05)
    b.put("Neck", neck)
    T.wear(b, "Neck", G.strap(neck, line[3], line[4] - line[2], .20, GOLD, None, .12, 12, round_=True))
    p, o = G.spot(neck, line[3], line[4] - line[2], 180)
    T.wear(b, "Neck", G.place(G.bell(.50, GOLD), p + o * .22 - (0, 0, .12)))
    lines = [[line[i] + (x, .4, 0) for x in (-.4, 0, .4)] for i in (2, 4, 6, 8)]
    b.put("Neck", H.fur(neck, lines, (0, .35, -1), .85, 3, DOWN, "covert", seed=6, full=1.5, thick=.24, lift=.6, sway=0), studs=False)

    # ---- head: a sword for a beak
    P = E.Frame((0, -1.92, 9.50), 1.18, (10, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(P.at((0, .22, -.10))))
    skull = hull([(.26, .46, .30), (.32, -.28, .40), (.42, .04, .10), (.40, -.40, .02), (.30, .40, -.26), (.28, -.46, -.24), (.18, .60, .06)], True)
    brow = hull([(.05, -.46, .34), (.10, -.72, .28), (.44, -.42, .46), (.60, .12, .62), (.48, -.24, .28), (.10, -.66, .18), (.22, -.04, .50)])
    head = F.skin(P(skull, *both(brow)), 210, .035, 1, True).paint(snow)
    head.mark([window(P.at((0, -.2, .6)), P.to((0, .30, -1)), [(-.24, -.45), (.24, -.45), (.34, .10), (.16, .60), (-.16, .60), (-.34, .10)], up=P.to((0, 1, .3)), deep=.9)], RED, False)
    head.mark([window(P.at((.4, .0, -.12)), P.to((-1, .1, 0)), [(-.55, .02), (.55, .10), (.45, -.40), (-.50, -.30)], deep=.7)], INK)
    E.eyes(b, head, P, (.36, -.34, .12), (-.74, .66, -.10), DARK, LIGHT, SHADE, 1.0)
    b.put("Head", head)
    steel = lambda c, n: F.mix((150, 156, 190), (255, 255, 255), np.clip(.5 + .6 * n[:, 2], 0, 1))        # noqa: E731
    T.wear(b, "Head", G.place(T.cog((0, 0, 0), (0, -1, 0), .40, 8, .07, GOLD, 0, .12), P.at((0, -.50, .02)), P.to((0, -1, 0))))        # the guard of the sword
    b.solid("Head", P(hull([(.17, -.50, .16), (.05, -.54, .28), (.19, -.52, -.06), (.03, -1.90, .10), (.09, -1.70, -.07), (.0, -2.62, -.26), (.0, -2.40, -.02)], True)), steel)
    b.solid("Head", P(loft([(0, -.54, .20), (0, -1.30, .16), (0, -2.05, .06)], [(.055, .07), (.045, .06), (.02, .03)], 4, phase=0)), lambda c, n: F.mix(T.ink(GOLD, .4), T.ink(GOLD, 1), np.clip(n[:, 2], 0, 1)))
    hinge = (0, -.26, -.14)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 15)
    b.solid("Jaw", J(hull([(.20, -.30, -.10), (.16, -.36, -.27), (.15, -.56, -.10), (.07, -1.60, -.10), (.03, -1.60, -.20), (0, -2.26, -.20)], True)), lambda c, n: np.where((n @ A(P.to(E.tongue_way(15))) > .8)[:, None], A((196, 70, 74), float), steel(c, n)))
    # feathers of ink and red that sweep back from the crown, a gold pin with a drop of light
    for x, long, up, ramp_ in ((0, 1.60, .42, [(0, (140, 22, 32)), (.5, RED), (1, (255, 150, 110))]), (.17, 1.45, .22, BLACK), (-.17, 1.45, .22, BLACK), (.27, 1.15, .02, BLACK), (-.27, 1.15, .02, BLACK)):
        b.put("Head", H.feather(P.at((x, .20, .30 - abs(x) * .5)), P.to((x * .9, 1, up)), long, .19, ramp_, up=P.to((x * 1.5, -.2, 1)), bend=.12), studs=False)
    for s in (1, -1):
        q = P.at((.36 * s, .22, .22))
        T.wear(b, "Head", G.fin(q - A((.5 * s, 0, 0)) * .3, P.to((s, .10, .34)), P.to((0, 1, 0)), .95, .10, GOLD, "leaf", .7))
        T.wear(b, "Head", G.place(G.earring(.52, GOLD, light=LIGHT), q + P.to((s, .10, .34)) * .70, (s * .3, -1, 0)), LIGHT)

    # ---- tail: a fall of black plumes
    b.part("Tail", "Body", "part", "swish", (0, 1.60, 4.98))
    b.put("Tail", H.fan((0, 1.45, 5.05), (0, 1, -.42), 2.0, 5, BLACK, 86, cover=DOWN), studs=False)
    for x, dz in ((0, 0), (.42, -.10), (-.42, -.10)):
        b.put("Tail", H.streamer([(x * .5, 1.4, 5.25), (x, 2.4, 5.35 + dz), (x * 1.6, 3.3, 4.55 + dz), (x * 2.0, 3.75, 3.25 + dz)], .34, [(0, INK), (.6, (70, 64, 104)), (.85, (250, 250, 252)), (1, WHITE)], (0, .3, 1), eye=T.ink(GOLD, .6)), studs=False)

    # ---- four paper cranes that circle round the leg it stands on
    c = A((.1, 0, 2.6))
    b.part("Ring", "Body", "part", "spin", tuple(c))
    for i in range(4):
        q = i * math.pi / 2 + .5
        d, z = A((math.sin(q), math.cos(q), 0)), (.55, -.35, .15, -.80)[i]
        T.wear(b, "Ring", paper(c + d * 2.35 + (0, 0, z), A((d[1], -d[0], .12)), 1.0 if i % 2 else 1.2, LIGHT if i % 2 else WHITE), LIGHT)

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Beak", P.at((0, -2.6, -.26)), "Head")
    b.spot("Crown", P.at((0, .2, .8)), "Head")
    return b
