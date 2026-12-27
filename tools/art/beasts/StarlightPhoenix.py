"""StarlightPhoenix (Divine): a phoenix of starlight that strikes from the air. Wings of layered fire in pink and gold, long plumes, open talons.

MOVE: wraps its wings and plumes round itself and sinks (0.7 s), trembles as a closed bud (0.3 s), bursts open with the wings thrown wide and the head up (0.3 s), floats down (0.7 s); 2.0 s in all.
EFFECT: while it is closed, pink embers are drawn in to Heart; on the burst a rebirth fire of pink and gold flame blocks rises in a ring under it, four-pointed stars fly from WingL and WingR, gold sparks fall from Plume1 to Plume5."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, gem, horn, hull, loft, mix, move, window
from beasts import _gear as G
from beasts import _hair as H

WINE, PINK, CORAL = (150, 14, 96), (255, 56, 166), (255, 122, 74)
GOLD, AMBER, WHITE = (255, 204, 64), (226, 128, 24), (255, 246, 214)
FIRE = [(0, WINE), (.28, PINK), (.58, CORAL), (.80, GOLD), (1, WHITE)]
COVER = [(0, WINE), (.45, (236, 40, 150)), (1, (255, 112, 180))]
GLOW = (255, 218, 104)


def down_(c, n):
    return mix(PINK, WINE, np.clip(.42 - .55 * n[:, 2] - .1 * n[:, 1], 0, 1))


def gold(c, n):
    return mix(AMBER, GOLD, np.clip(.5 + .6 * n[:, 2], 0, 1))


def build():
    b = F.Beast("StarlightPhoenix", "Divine", 8.0, 10.5)

    # ---- body, reared up in the air
    b.part("Body", None, "part", "hover", (0, 0, 3.8))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    body = F.skin([loft([(0, 1.45, 2.80), (0, .80, 2.98), (0, .05, 3.42), (0, -.50, 4.05), (0, -.62, 4.70), (0, -.55, 5.15)],
                        [(.40, .34, .34), (.78, .66, .62), (1.04, .92, .94), (1.04, .88, 1.0), (.78, .70, .78), (.54, .52, .54)], 8, square=.92),
                   *both(blob((.46, -.75, 3.95), (.50, .50, .72), (-14, 0, 0)))], 300, .05, 2, True).paint(down_)
    b.put("Body", body)
    chest = [[(.80, -.85, z), (.48, -1.25, z - .10), (0, -1.45, z - .2)] for z in (3.05, 3.40, 3.75, 4.10, 4.45)]
    b.put("Body", H.fur(body, chest, (0, .15, -1), .74, 3, [(0, CORAL), (.6, GOLD), (1, WHITE)], both=True), studs=False)
    plate = G.chest(.74, G.GOLD, [(0, WINE), (.5, (210, 30, 130)), (1, PINK)], gem=WINE)
    b.put("Body", G.place(plate, (0, -1.50, 4.28), (0, -1, .16)), studs=False)                                  # a breastplate with the star that is its heart
    b.solid("BodyGlow", [gem((0, -1.72, 4.34), (0, -1, .16), 4, .56, .18, .17)], GLOW)

    # ---- neck with a collar of flames
    b.part("Neck", "Body", "part", "nod", (0, -.55, 4.8))
    neck = F.skin([loft([(0, -.60, 4.55), (0, -.42, 5.25), (0, -.55, 5.95), (0, -.95, 6.45)], [.66, .52, .45, .44], 8, (0, 1, 0))], 110, .05, 1, True).paint(down_)
    b.put("Neck", neck)
    ring = lambda z, y, r: [(0, y + r, z + .1), (r * .8, y + r * .5, z), (r, y - r * .2, z - .1), (r * .6, y - r * .9, z - .2)]       # noqa: E731
    b.put("Neck", H.fur(neck, [ring(4.95, -.5, .62), ring(5.45, -.42, .52), ring(5.95, -.55, .46)], lambda p, n: (p[0] * .5, .30 if p[1] > -.5 else -.12, -1), .72, 4, [(0, WINE), (.5, PINK), (1, CORAL)], both=True), studs=False)

    # ---- head
    P, K = np.array((0, -1.12, 6.50)), 1.30

    def h(*shapes):
        return [(move(s, rot=(6, 0, 0))[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Neck", "part", "nod", tuple(P + (0, .2, -.1)))
    skull = hull([(.32, .52, .40), (.40, -.36, .50), (.54, .05, .10), (.52, -.44, .02), (.38, .44, -.32), (.34, -.50, -.28), (.20, .66, .10)], True)
    brow = hull([(.07, -.62, .42), (.12, -.96, .34), (.54, -.52, .58), (.74, .16, .86), (.60, -.30, .36), (.12, -.86, .22), (.30, -.10, .60)])
    head = F.skin(h(skull, *both(brow)), 330, .04, 1, True).paint(down_)
    look = np.array((-.72, .68, -.12))
    eye = h((np.array([(.46, -.40, .17)]), []))[0][0][0]
    head.mark([window(eye, look, [(-.36, -.12), (-.24, .14), (.34, .30), (.56, .12), (.10, -.24)], deep=.42)], (70, 6, 58))
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    light = head.inlay([window(eye, look, [(-.22, -.06), (-.13, .07), (.21, .19), (.24, .04), (.03, -.10)], deep=.7)], GLOW, .035)
    b.put("HeadGlow", light)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, WINE)
    beak = hull([(.24, -.42, .24), (.10, -.62, .36), (.28, -.44, -.12), (.12, -1.16, .22), (.20, -1.08, -.08), (.05, -1.34, .08), (.07, -1.36, -.14)], True)
    hook = horn([(0, -1.16, .06), (0, -1.44, -.02), (0, -1.50, -.32), (0, -1.38, -.56)], .16, 5, 4, up=(1, 0, 0), full=.5)
    b.solid("Head", h(beak, hook), gold)
    b.solid("Head", h(*both(hull([(.15, -.86, .22), (.21, -.82, .16), (.17, -.98, .16), (.20, -.96, .10), (.10, -.9, .15)]))), (90, 24, 40))
    hinge = np.array((0, -.34, -.16))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(26, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    b.solid("Jaw", open_(hull([(.30, -.32, -.14), (.25, -.38, -.38), (.16, -1.04, -.16), (.06, -1.22, -.14), (.10, -.96, -.36)], True)), lambda c, n: np.where((n[:, 2] > .6)[:, None], np.array((150, 14, 70), float), gold(c, n)))
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", open_(hull([(.10, -.42, -.12), (.10, -.80, -.12), (0, -.98, -.12), (0, -.66, -.05), (.06, -.45, -.06)], True)), GLOW)
    # crest: five long blades swept back, the middle one burns
    at = lambda q: h((np.array([q], float), []))[0][0][0]                                                       # noqa: E731
    b.put("Head", H.fan(at((0, .16, .34)), (0, 1.0, .95), 2.35, 7, FIRE, spread=112, up=(0, -.95, 1.0), cover=COVER, bend=.12, point=.42), studs=False)
    for x, z, long in ((0, 1.05, 1.15), (.58, .76, .95), (-.58, .76, .95)):
        b.put("HeadGlow", H.feather(at((x * .30, -.02, .46 - abs(x) * .14)), (x * .62, 1.0, z), long, .14, FIRE, (x, -.5, 1), bend=.22), studs=False)

    # ---- wings, thrown up and open
    W = dict(fold=.10, lift=40, pitch=62, sweep_=8, size=2, under=COVER, lead=[(0, WINE), (1, PINK)], chord=1.12)
    w = H.wing((.62, -.10, 4.62), 5.6, FIRE, COVER, **W)
    knot, tip = np.array(w["wrist"]), np.array(w["tip"])
    out = (tip - knot) / np.linalg.norm(tip - knot)
    veins = []
    down = np.array((0, .45, -1.0))
    down -= out * (down @ out)
    down /= np.linalg.norm(down)
    face = np.cross(out, down) * -np.sign(np.cross(out, down)[1])
    for i in range(5):                                      # slim blades of light that lie on the feathers
        a = math.radians(8 + 17 * i)
        way = out * math.cos(a) + down * math.sin(a)
        veins.append(H.feather(knot + face * .20 + way * .55, way, 1.70 - .10 * i, .13, FIRE, face, bend=-.05, thick=.40))
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        b.part("Wing" + tag, "Body", "part", "flap", (.62 * s, -.10, 4.62))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=GLOW)
        b.put("Wing" + tag, m(w["arm"]), m(w["hand"]), studs=False)
        b.put("Wing" + tag + "Glow", *[m(v) for v in veins], studs=False)

    # ---- legs: thrust forward, talons open
    for s, tag, dy in ((1, "L", -.18), (-1, "R", .10)):
        hip = np.array((.50 * s, .05, 3.0))
        knee, heel = hip + (.16 * s, -.62 + dy, -.42), hip + (.20 * s, -.42 + dy, -1.28)
        foot = heel + (.02 * s, -.42, -.52)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.1 * s, .15, .25), hip, knee, knee * .55 + heel * .45], [(.34, .46), (.48, .62), (.40, .44), (.22, .24)], 8, (0, -1, .3))], 90, .05, 1).paint(down_)
        b.put("Leg" + tag, thigh)
        b.put("Leg" + tag, H.fur(thigh, [[knee + (.36 * s, .1, -.05), knee + (0, -.4, 0), knee + (-.34 * s, .1, -.05)]], (0, .25, -1), .55, 4, [(0, PINK), (1, GOLD)]), studs=False)
        toes, claws = F.talons(0, 0, l=1.75, r=.20)
        place = lambda q, foot=foot, s=s: move(q, tuple(foot), (-34, 0, 8 * s))                                 # noqa: E731
        b.put("Leg" + tag, F.skin([loft([knee * .5 + heel * .5, heel, foot + (0, .05, .20)], [.20, .20, .19], 7, (0, -1, 0)), *[place(q) for q in toes]], 230, .04, 1).paint(gold), studs=False)
        b.solid("Leg" + tag, [place(q) for q in claws], (104, 14, 70))
        ankle = F.bare([loft([knee * .4 + heel * .6, heel, foot + (0, .05, .20)], [.21, .21, .20], 8, (0, -1, 0))])
        b.put("Leg" + tag, G.strap(ankle, heel * .55 + foot * .45, foot - heel, .20, G.GOLD, (255, 240, 170), thick=.08), studs=False)
        b.part("Ribbon" + tag, "Leg" + tag, "part", "stream", tuple(heel + (0, .15, 0)))
        a = heel * .55 + foot * .45 + (0, .22, 0)
        b.put("Ribbon" + tag, G.ribbon([a, a + (.16 * s, .55, .05), a + (.10 * s, 1.15, -.35), a + (.34 * s, 1.75, -.30)], .15, [(0, WINE), (.5, PINK), (1, GOLD)]), studs=False)

    # ---- tail: a fan at the root, five long plumes that sweep down and curl
    b.part("Tail", "Body", "part", "stream", (0, 1.35, 2.82))
    b.part("TailGlow", "Tail", "glow", glow=GLOW)
    b.put("Tail", H.fan((0, 1.15, 2.92), (0, 1, -.42), 2.0, 5, FIRE, spread=95, up=(0, .4, 1), cover=COVER), studs=False)
    up = (0, .94, .34)
    for i, (x, long) in enumerate(((0, 1.0), (.85, .92), (-.85, .92), (1.75, .74), (-1.75, .74))):
        q = [(x * .10, 1.15, 2.86), (x * .48, 1.15 + 1.25 * long, 2.40), (x * .92, 1.15 + 2.15 * long, 1.35), (x * 1.20, 1.15 + 2.35 * long, .10), (x * 1.42, 1.15 + 1.75 * long, 2.86 - 3.9 * long)]
        b.put("Tail", H.streamer(q, .42 - .04 * abs(x), FIRE, up), studs=False)
        c = curve(q, 9)
        d = (c[8] - c[6]) / np.linalg.norm(c[8] - c[6])
        n = np.array(up) - d * (np.array(up) @ d)
        n /= np.linalg.norm(n)
        b.solid("TailGlow", [gem(c[7], n, 4, .34, .13, .17)], GLOW)
        b.spot("Plume%d" % (i + 1), c[8], "Tail")

    # ---- a crown of stars that floats over it
    collar_ = F.bare([loft([(0, -.60, 4.55), (0, -.46, 5.10), (0, -.42, 5.40)], [.80, .72, .66], 10, (0, 1, 0))])       # gold rings where the neck meets the breast
    b.put("Neck", G.neck_rings(collar_, [(0, -.56, 4.72), (0, -.50, 4.98)], 2, .17, G.GOLD), studs=False)
    b.part("Stars", "Head", "glow", "float", tuple(P + (0, .6, 2.2)), GLOW)
    for a, q in ((0, .34), (30, .25), (-30, .25), (58, .19), (-58, .19)):
        r = math.radians(a)
        b.solid("Stars", [gem(P + (math.sin(r) * 1.75, .55, math.cos(r) * 1.75 + .75), (0, -1, .1), 4, q, q * .28, .09)], GLOW)

    b.spot("Heart", (0, -1.7, 4.05), "Body")
    b.spot("WingL", tuple(knot * .5 + tip * .5), "WingL")
    b.spot("WingR", tuple((knot * .5 + tip * .5) * (-1, 1, 1)), "WingR")
    b.spot("Mouth", at((0, -1.2, -.3)), "Head")
    return b
