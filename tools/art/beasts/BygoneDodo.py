"""BygoneDodo (Divine): the bird that died out came back, and it wears its own fossil as armour. A terror bird as heavy as a bull, a beak like a headsman's axe,
ribs and vertebrae of old bone over blue feathers, a bone crest with amber light in its cracks, one foot raised to stamp.
MOVE: it lifts its head and looks down its beak at you (0 to 0.56 s), drives the axe into the ground (0.72 s), holds it there while the light in its
bones swells (to 1.25 s), tears it out (1.5 s) and stamps its raised foot (1.7 s).
EFFECT: at 0.72 s blocks and a ring of stone dust (196, 176, 146) from Beak, the ground turns to stone; at 1.12 s a ring of gold and green petals (130, 200, 90)
runs out over the same place; dust at FootR when it stamps. Written in src/client/Pets/Moves/S13.luau."""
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
from beast_facets import blob, both, horn, hull, loft  # noqa: E402

A = np.array
BLUE, PALE, NIGHT = (92, 122, 184), (164, 192, 236), (40, 54, 108)
IVORY, DARK, LIGHT, MOUTH = (250, 240, 220), (30, 26, 44), (255, 206, 90), (128, 40, 60)
BONE = [(0, (140, 112, 84)), (.35, (222, 200, 164)), (1, (255, 250, 234))]
SHAFT = [(0, NIGHT), (.45, BLUE), (.80, PALE), (1, (226, 238, 255))]
LONG = [(0, (34, 44, 96)), (.55, (76, 104, 172)), (.85, PALE), (1, IVORY)]
PLUME = [(0, (150, 172, 206)), (.4, IVORY), (1, (255, 252, 244))]
SHANK = T.coat((250, 206, 120), (204, 140, 70), (110, 66, 48))
down_ = T.coat(PALE, BLUE, NIGHT)
bony = lambda c, n: F.mix(A((176, 146, 108), float), A((255, 250, 234), float), np.clip(.50 + .55 * n[:, 2], 0, 1))      # noqa: E731


def build():
    b = F.Beast("BygoneDodo", "Divine", 8.0, 8.5)

    # ---- body: a barrel that leans forward over its feet
    b.part("Body", None, "part", "breathe", (0, .4, 4.1))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 2.65, 4.55), (0, 2.0, 4.42), (0, 1.1, 4.25), (0, 0, 4.15), (0, -1.0, 4.30), (0, -1.75, 4.85), (0, -2.1, 5.55)],
                        [(.50, .46), (1.05, .92), (1.52, 1.26, 1.30), (1.70, 1.34, 1.50), (1.56, 1.24, 1.46), (1.16, 1.0, 1.16), (.86, .84)], 9, square=.9),
                   *both(blob((.95, .55, 3.75), (.68, .92, .82)))], 330, .065, 2, True).paint(down_)
    body.mark([F.window((0, -1.6, 4.2), (0, 1, 0), [(-1.3, 1.5), (1.3, 1.5), (1.6, -.1), (1.1, -1.4), (-1.1, -1.4), (-1.6, -.1)], deep=2.0)], (196, 208, 232), False, least=.05)
    b.put("Body", body)
    # feathers like slates: long ones over rump and flanks, short ones on the breast
    flow = lambda p, n: A((0, 1.0, -.22))             # noqa: E731
    rows = [[(.35, 1.95, 5.2), (1.05, 1.9, 4.6)], [(.40, 1.2, 5.5), (1.35, 1.1, 4.8), (1.46, 1.05, 4.0)], [(.35, .4, 5.5), (1.4, .1, 4.9), (1.66, .1, 4.0)],
            [(.35, -.5, 5.6), (1.3, -.7, 5.0), (1.55, -.8, 4.0)]]
    calm = dict(both=True, sizes=(1,), sway=0, cling=1, drop=0, thick=.20, lift=.45, full=1.45)        # rows as even as the slates of a roof
    for i, ln in enumerate(rows):
        b.put("Body", H.row(body, ln, flow, (2, 4, 4, 4)[i], (1.25, 1.50, 1.50, 1.45)[i], SHAFT, "feather", 3 + i, **calm)[0], studs=False)
    front = lambda p, n: A((p[0] * .25, .10, -1.0))                                # noqa: E731
    b.put("Body", H.fur(body, [[(.0, -1.2, 3.2), (1.0, -1.0, 3.2)], [(.0, -1.6, 3.7), (1.35, -1.25, 3.8)], [(.0, -1.9, 4.2), (1.40, -1.40, 4.4)], [(.0, -2.2, 4.7), (1.15, -1.70, 5.0)], [(.0, -2.5, 5.2), (.85, -2.0, 5.5)]], front, 1.05, 4, PLUME, "covert", seed=6, both=True, full=1.6, thick=.24, lift=.5, sway=0), studs=False)

    # ---- the fossil it wears: vertebrae along the back, ribs that close round the flanks, a light in every gap
    spine = [(0, -1.55, 5.95), (0, -.7, 5.75), (0, .3, 5.55), (0, 1.3, 5.45), (0, 2.2, 5.25)]
    T.wear(b, "Body", G.crest(body, spine, 7, 1.05, BONE, "blade", (1, .74, .86), .40, .50, (.8, 1.0, .6), thick=.42))
    for i, y in enumerate((-1.0, -.35, .32, .98)):
        on = G.girth(body, (0, y, 4.25), (0, 1, .02), .35)
        for s in (1, -1):
            pts = [(lambda q: q[0] + q[1] * (.15 if 30 < a < 130 else .10) + (0, (a / 150) ** 2 * -.30, 0))(on(s * a)) for a in (4, 34, 66, 98, 126, 146 - 6 * i)]
            T.wear(b, "Body", F.bare([loft(F.curve(pts, 8), [(q, q * .72) for q in (.20, .19, .18, .17, .16, .145, .125, .10, .05)], 5, (0, 1, 0))]).paint(bony))
        for x in (-1, 1):                                   # vertebrae: a block with two wings
            p, o = on(x * 8)
            T.wear(b, "Body", G.fin(p + o * .02, (x, 0, .30), (0, 1, 0), .55, .24, BONE, "scale", .6))
        p, o = on(180)
        T.wear(b, "Body", F.bare([hull([p + (x, dy, z) for x in (-.26, .26) for dy in (-.24, .24) for z in (.10, -.05)] + [p + (0, dy, -.16) for dy in (-.14, .14)])]).paint(bony))
    for s in (1, -1):                                       # a coiled shell on each hip
        p, o = G.spot(body, (0, 1.65, 4.3), (0, 1, 0), s * 62)
        T.wear(b, "Body", T.ammonite(p + o * .10, o, .62, T.STONE, roll=-40 * s))
        T.wear(b, "Body", G.place(G.stone(.13, LIGHT), p + o * .24, o), LIGHT)

    # ---- legs: one stands, one is raised to stamp
    legs = (("L", 1, (1.02, .55, 3.55), (1.38, -.45, 2.55), (1.34, .62, 1.42), (1.38, -.05), 0), ("R", -1, (-1.02, .55, 3.55), (-1.34, -.80, 2.92), (-1.30, -.20, 1.80), (-1.30, -1.05), .75))
    for tag, s, hip, knee, heel, foot, lift in legs:
        up, low = T.birdleg(b, tag, hip, knee, heel, foot, ((.74, .98), .50, .36, .30), down_, lambda c, n, k=A(knee): np.where((np.linalg.norm(c - k, axis=1) < .66)[:, None], down_(c, n), SHANK(c, n)), [(0, (52, 40, 48)), (1, (150, 128, 120))], 2.5, .31, lift=lift, tris=(150, 280))
        h, k, w = A(hip), A(knee), A(heel)
        way = T.unit(k - h)
        hang = [[h * (1 - t) + k * t + (s * .1, -.5, 0), h * (1 - t) + k * t + (s * .7, 0, 0), h * (1 - t) + k * t + (s * .1, .6, 0)] for t in (.80, .45, .12)]
        b.put("Leg" + tag, G.scales(up, hang, way, .95, 4, SHAFT, .52, 8), studs=False)
        d = T.unit(w - k)
        f = T.unit(A((0, -1.0, 0)) + d * d[1])
        for i in range(3):                                  # horn plates down the front of the shank
            c = k * (.72 - .30 * i) + w * (.28 + .30 * i) + f * (.36 - .03 * i)
            T.wear(b, "Shin" + tag, G.fin(c - d * .30, d + f * .10, np.cross(d, f), .62 - .06 * i, .30 - .03 * i, [(0, (150, 90, 52)), (1, (255, 216, 140))], "scale", .36))
        if s > 0:                                           # a ring round one ankle, from the time when it was kept
            m = w * .55 + A((*foot, .4)) * .45
            T.wear(b, "Shin" + tag, G.strap(low, m, w - A((*foot, .4)), .30, T.BRASS, None, .12, 10, round_=True))
        T.wear(b, "Shin" + tag, G.claw([w + (0, .16, .05), w + (0, .58, .16), w + (0, .86, .62)], .17, BONE))
    b.spot("FootR", (-1.3, -1.3, .6), "ShinR")

    # ---- wings: too small to fly, with a hand of bone claws
    w = H.wing((1.35, -.95, 5.0), 2.5, LONG, SHAFT, fold=.52, lift=16, pitch=34, size=0, sweep_=14)
    for tag, side in (("L", lambda q: q), ("R", H.mirror)):
        s = 1 if tag == "L" else -1
        b.part("Wing" + tag, "Body", "part", "flap", (1.40 * s, -.95, 5.0))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)
        for i, (x, z) in enumerate(((.0, .10), (.16, -.06), (-.14, .20))):
            p = w["wrist"] + (x, -.05, z)
            b.put("Wing" + tag, side(G.claw([p, p + (.22, -.42, .16), p + (.26, -.72, -.10)], .11, BONE)), studs=False)

    # ---- neck and head: a skull mask over blue feathers
    P = E.Frame((0, -2.35, 6.12), 1.95, (9, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P.at((0, .25, -.2))))
    neck = loft([P.at((0, .30, -.60)), P.at((0, .22, -.25)), P.at((0, .10, .05))], [(.76, .80), (.82, .84), (.70, .74)], 8, (0, -1, 0))
    skull = hull([(.32, .48, .38), (.40, -.34, .46), (.50, .02, .12), (.48, -.42, .02), (.40, .40, -.34), (.36, -.44, -.30)], True)
    head = F.skin(P(skull) + [neck], 260, .055, 1, True).paint(down_)
    at, look = P.at((.40, -.40, .17)), P.to((-.74, .66, -.12))
    head.mark([F.window(at, look, [(-.36, -.16), (-.24, .20), (.32, .32), (.44, .06), (.10, -.28)], deep=.9, size=1.45)], DARK)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    shine = head.inlay([F.window(at, look, [(-.20, -.07), (-.12, .07), (.20, .17), (.21, .03), (.03, -.10)], deep=.9, size=1.35)], LIGHT, .045)
    b.put("HeadGlow", shine)
    b.put("Head", head)
    for tag in "LR":
        b.lid(tag, shine, NIGHT)
    ruff = [[P.at((.0, .52, -.55)), P.at((.42, .34, -.60)), P.at((.46, .0, -.62))], [P.at((.0, .56, -.15)), P.at((.46, .30, -.18)), P.at((.52, .06, -.34))], [P.at((.0, .50, .25)), P.at((.36, .30, .22))]]
    b.put("Head", H.fur(head, ruff, lambda p, n: A((p[0] * .5, .45, -1)), 1.05, 4, SHAFT, "covert", seed=9, both=True, full=1.5, lift=1.3), studs=False)
    # the mask: brows, cheek bones, a comb of three blades with amber light in their cracks
    mask = both(hull([(.03, -.52, .44), (.12, -.92, .44), (.52, -.54, .52), (.74, .10, .72), (.60, -.26, .32), (.12, -.86, .28), (.26, -.04, .60), (.03, .10, .62)]),
                hull([(.34, -.66, -.04), (.56, -.34, .02), (.66, .06, -.14), (.52, -.10, -.42), (.36, -.50, -.30)]))
    b.solid("Head", P(*mask), bony)
    for x, y, long, wide, up in ((0, -.10, 1.05, .40, 1), (.24, .06, .80, .30, .62), (.42, .16, .52, .22, .30)):
        for s in ((1, -1) if x else (1,)):
            root, way = P.at((x * s, y, .42 - x * .25)), P.to((x * s * 1.5, .62, up))
            T.wear(b, "Head", G.fin(root, way, P.to((0, 1, -.4)), long * P.k, wide * P.k, BONE, "plate", .24))
            T.wear(b, "Head", G.fin(root + T.unit(way) * .30, way, P.to((0, 1, -.4)), long * P.k * .52, wide * P.k * .22, LIGHT, "leaf", 1.5), LIGHT)
    # the axe: a deep narrow beak, its edge light, its hook dark
    tone = lambda c, n: F.mix(F.ramp([(-1.9 * P.k, (74, 56, 58)), (-1.50 * P.k, (138, 104, 80)), (-1.10 * P.k, (240, 206, 150)), (0, (255, 234, 192))], c[:, 1] - P.p[1]), IVORY, np.clip(n[:, 2] * .5, 0, 1)) * (1 + .10 * n[:, 2:])        # noqa: E731
    b.solid("Head", P(hull([(.30, -.42, .36), (.12, -.60, .64), (.34, -.46, -.16), (.11, -1.20, .62), (.10, -1.50, .42), (.24, -1.05, .10), (.20, -1.08, -.20), (.13, -1.52, -.12)], True)), tone)
    b.solid("Head", P(horn([(0, -1.30, .28), (0, -1.68, .22), (0, -1.90, -.16), (0, -1.80, -.66)], .30, 6, 5, up=(1, 0, 0), full=.6)), tone)
    b.solid("Head", P(*both(hull([(.15, -.94, .46), (.23, -.84, .36), (.17, -1.12, .38), (.21, -1.06, .28), (.12, -.98, .34)]))), DARK)
    b.solid("Head", P(*both(*[hull([(.31 - .035 * i, -.50 - .20 * i, -.10), (.31 - .035 * i, -.68 - .20 * i, -.10), (.25 - .035 * i, -.59 - .20 * i, -.10), (.28 - .035 * i, -.62 - .20 * i, -.33 - .03 * (i % 2))]) for i in range(5)])), IVORY)
    hinge = (0, -.30, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 24)
    b.solid("Jaw", J(hull([(.34, -.26, -.18), (.28, -.34, -.62), (.20, -1.16, -.22), (.08, -1.36, -.14), (.10, -1.06, -.62), (.12, -.5, -.72)], True)),
            lambda c, n: np.where((n @ A(P.to(E.tongue_way(24))) > .8)[:, None], A(MOUTH, float), tone(c, n)))
    b.solid("Jaw", J(hull([(.15, -.36, -.18), (.13, -.90, -.17), (0, -1.14, -.17), (0, -.7, -.06)], True)), (222, 92, 110))

    # ---- an hourglass on a cord of brass round its neck
    ring_ = P.at((0, .24, -.42))
    T.wear(b, "Head", G.strap(F.bare([neck]), ring_, P.to((0, .25, 1)), .26, T.BRASS, None, .13, 12, round_=True))
    p, o = G.spot(F.bare([neck]), ring_, P.to((0, .25, 1)), 180)
    b.part("Glass", "Head", "part", "wave", tuple(p + o * .14))
    T.wear(b, "Glass", G.place(T.hourglass(1.25, .36, T.BRASS, LIGHT), p + o * .42 - (0, 0, 1.52)), LIGHT)
    T.wear(b, "Glass", G.chain([p + o * .10, p + o * .34 - (0, 0, .22)], .30, T.BRASS))

    # ---- tail: curled plumes, and what the ages have left of its crown: bones and amber that turn round the crest
    b.part("Tail", "Body", "part", "wag", (0, 2.35, 4.75))
    for i, (x, long, lean) in enumerate(((0, 2.5, 1.25), (.42, 2.2, .95), (-.42, 2.2, .95), (.80, 1.7, .55), (-.80, 1.7, .55))):
        b.put("Tail", H.feather((x * .5, 2.30, 4.80 - abs(x) * .3), (x * .9, .75, lean), long, .40, PLUME, up=(0, -1, .4), bend=.52, tilt=10 * np.sign(x)), studs=False)
    b.put("Tail", H.fan((0, 2.20, 4.60), (0, 1, -.10), 1.7, 5, LONG, 90, cover=SHAFT), studs=False)
    c = P.at((0, .10, .95))
    b.part("Crown", "Head", "part", "spin", tuple(c))
    for i in range(6):
        a = i * math.pi / 3
        d = A((math.sin(a), math.cos(a), 0))
        p = c + d * 1.65 + (0, 0, .22 * math.sin(i * 2.2) - .1)
        T.wear(b, "Crown", T.ammonite(p, d, .34, BONE, 1.7, 14, 50 * i) if i % 2 else G.place(F.bare([F.gem((0, 0, 0), (0, -1, 0), 2, .36, .15, .13)]).paint(lambda c_, n: np.tile(A(LIGHT, float), (len(c_), 1))), p, d, (.3, .2, 1)), LIGHT)

    b.spot("Beak", P.at((0, -1.8, -.66)), "Head")
    b.spot("Crest", P.at((0, .3, 1.3)), "Head")
    b.spot("Heart", (0, -1.9, 4.2), "Body")
    return b
