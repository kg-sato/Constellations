"""RadiantLlama (Ascended): a radiant qilin, the walker on the first light. A tall white llama with antlers of gold, a mane and a tail of dawn, armour of
enamel, and a silk of heaven that floats round it like an arch. It never touches the ground: clouds stand under its hooves.

MOVE: 2.4 s. 0 to .4 it lowers its head and gathers itself; .4 to .9 it lifts LegFL high and sets the hoof down on the air; .9 to 1.6 the whole body climbs
two steps up as if on stairs, mane, tail and silk (Silk) streaming back; 1.6 it stands up there, head high; 1.9 to 2.4 it sinks back softly.
EFFECT: where a hoof touches the air (HoofL, HoofR, HoofHL, HoofHR) a flat ring of rose light (255, 150, 214) opens like a ripple on water, with a small white
cloud under it; from ring to ring runs a path of light, rose to gold, that stays for one second and then breaks up into petals of light; the tips of the antlers
(AntlerL, AntlerR) shine at the highest point."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, window
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s16_dawn as D
from beasts import _s8_hoof as hoofs

A = np.array
WHITE, LILAC, BLUSH = (255, 251, 246), (206, 178, 236), (255, 196, 220)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
ROSE, MAGENTA, VIOLET, DEEP = (255, 96, 170), (206, 40, 142), (98, 54, 190), (58, 30, 124)
LIGHT = (255, 150, 214)
ENAMEL = [(0, DEEP), (.5, VIOLET), (1, (150, 104, 240))]
DAWN = [(0, MAGENTA), (.24, ROSE), (.50, (255, 158, 196)), (.74, (255, 220, 226)), (1, (255, 252, 246))]
IVORY = [(0, BRONZE), (.35, GOLD), (.8, (255, 236, 160)), (1, (255, 252, 240))]


def coat(c, n):
    return mix(WHITE, LILAC, np.clip(.26 - .62 * n[:, 2], 0, 1))


def mist(c, n):
    return mix(mix(WHITE, BLUSH, np.clip(.45 - .6 * n[:, 2], 0, 1)), ROSE, np.clip(-.35 - .7 * n[:, 2], 0, 1))


def lit(b, part, piece, m=lambda q: q):
    """puts a piece of gear on a part, its light on the glow part"""
    a, g = G.split(piece, LIGHT)
    b.put(part, m(a), studs=False)
    if g.q:
        b.part(part + "Glow", part, "glow", glow=LIGHT)
        b.put(part + "Glow", m(g))


def stream(root, out, long, rise, wide, tone, wave=1.0):
    """one long lock that leaves the neck along `out`, turns back into the wind and ends in a hook"""
    o = D.unit(out)
    side = A((o[0], 0, 0))
    pts = [root - o * .12, root + o * long * .16 + A((0, .06, .05)) * long, root + o * long * .20 + side * long * .12 + A((0, .34, .10 * wave + rise * .3)) * long,
           root + o * long * .16 + side * long * .22 + A((0, .68, rise * .8 - .07 * wave)) * long, root + o * long * .14 + side * long * .20 + A((0, 1.0, rise * 1.1 + .12 * wave)) * long]
    c = curve(pts, 12)
    up = np.array([D.unit(o * (1 - t * .5) + A((0, -.15, .55)) * (t + .25)) for t in np.linspace(0, 1, 13)])
    return H.sweep(c, up, wide, wide * .55, "lock", DAWN, tone, .15)


def leg(b, tag, hip, knee, hock, foot, r, seed):
    up, low, feet = hoofs.limb(hip, knee, hock, foot, r, (110, 110), w=.88, l=1.14, h=.58)
    s = 1 if hip[0] > 0 else -1
    up.paint(coat)
    m_ = A(hip, float) * .30 + A(knee, float) * .70         # a star of dawn on every thigh
    for d, q in (((0, 0, 0), .42), ((0, .30, .40), .19), ((0, -.26, -.36), .15)):
        up.mark(F.at(m_ + d, F.star((0, 0, 0), (-s, 0, 0), 4, q, q * .30)), ROSE, False)
    b.leg(tag, hip, knee, up, low.paint(coat))
    b.solid("Shin" + tag, feet, D.gold)
    x, y, z = (*foot, 0)[:3]
    k, w = A(knee, float), A((x, y + .1, z + .75))
    b.put("Shin" + tag, G.strap(low, k * .16 + w * .84, w - k, .20, GOLD, None, .10, 8, round_=True), studs=False)
    # a cloud under and round every hoof
    b.put("Shin" + tag, F.skin(D.cloud((x, y + .02, z + .10), 1.36, seed, 7, .54), 120, .06, 1).paint(mist), studs=False)
    if tag[0] == "F":                                       # greaves and shoulder guards
        d = D.unit(k - A(hock))
        o = D.unit(A((0, -1, 0)) - d * (A((0, -1, 0)) @ d))
        lit(b, "Shin" + tag, G.place(G.greave(.66, GOLD, ENAMEL, light=LIGHT), k * .52 + A(hock) * .48 + o * r[1] * .72, o, d))
    h, t = A(hip, float), A(knee, float) - A(hip, float)
    lit(b, "Leg" + tag, G.place(G.pauldron(1.16 if tag[0] == "F" else 1.06, GOLD, ENAMEL, lames=2, light=LIGHT), h + (r[0][0] * .84 * s, -.04, .22) + t * .04, (s, -.12, .24), (0, .10, 1)))
    b.spot("Hoof" + ("H" if tag[0] == "H" else "") + tag[1], (x, y, z), "Shin" + tag)


def build():
    b = F.Beast("RadiantLlama", "Ascended", 8.0, 14)

    # ---- body: a deep breast held high, a drawn-in waist
    b.part("Body", None, "part", "breathe", (0, .3, 5.0))
    spine = [(0, -1.85, 5.62), (0, -1.35, 5.40), (0, -.45, 5.15), (0, .55, 5.0), (0, 1.35, 4.98), (0, 2.0, 4.98), (0, 2.5, 4.85)]
    wide = [(.90, .80, .90), (1.36, 1.04, 1.46), (1.38, 1.02, 1.42), (1.14, .90, 1.02), (1.06, .86, .88), (1.18, .92, .96), (.62, .58, .56)]
    body = F.skin([loft(spine, wide, 8, square=.9), *both(blob((.86, -1.25, 5.35), (.68, .94, 1.08)), blob((.80, 1.75, 5.02), (.66, .98, .90))),
                   loft([(0, -1.2, 5.5), (0, -1.75, 6.15), (0, -2.0, 6.7)], [1.20, 1.08, .90], 8)], 240, .06, 2, True).paint(coat)
    b.put("Body", body)

    front, hind = ((.74, .96), .50, .35), ((.78, 1.14), .54, .35)
    leg(b, "FL", (1.10, -1.30, 5.05), (1.30, -2.55, 4.20), (1.30, -2.45, 2.85), (1.32, -2.75, 1.85), front, 2)
    leg(b, "FR", (-1.10, -1.30, 5.0), (-1.24, -1.18, 3.05), (-1.24, -1.10, 1.45), (-1.24, -1.42), front, 3)
    leg(b, "HL", (1.04, 1.80, 4.85), (1.26, 1.05, 3.35), (1.26, 2.35, 2.05), (1.26, 1.85), hind, 4)
    leg(b, "HR", (-1.04, 1.80, 4.85), (-1.26, 1.55, 3.35), (-1.26, 2.95, 2.05), (-1.26, 2.62), hind, 5)

    # ---- the cloth of enamel and gold, a girth, tassels
    lit(b, "Body", G.saddle(body, (0, .55, 4.98), 1.75, .80, 98, ENAMEL, GOLD, [(0, MAGENTA), (1, ROSE)], light=LIGHT, stripe=ROSE, seat_=False))
    p, o = (0, -2.84, 5.62), (0, -1, -.10)
    lit(b, "Body", G.place(G.chest(1.2, GOLD, ENAMEL, light=LIGHT), p, o))
    b.spot("Heart", (0, -3.1, 5.6), "Body")
    # on its back a throne of clouds
    b.put("Body", F.skin(D.cloud((0, .55, 6.02), .78, 9, 7, .55, (1, 1.15)), 130, .06, 1).paint(mist), studs=False)
    b.solid("Body", [loft([(0, .55, 6.30), (0, .55, 6.44), (0, .55, 6.56)], [.52, .60, .42], 8, (0, 1, 0))], D.gold)
    lit(b, "Body", G.join([G.place(G.stone(.40, LIGHT, 8, .9), (0, .55, 6.56), (0, 0, 1), (0, 1, 0)),
                           *[G.fin((math.cos(a) * .46, .55 + math.sin(a) * .46, 6.42), (math.cos(a) * .8, math.sin(a) * .8, 1), (-math.sin(a), math.cos(a), 0), .78, .24, [(0, MAGENTA), (.5, ROSE), (1, WHITE)], "leaf", .3) for a in np.arange(8) * math.pi / 4]]))

    # ---- neck: tall as a tower, plates of gold down its front
    b.part("Neck", "Body", "part", "nod", (0, -1.70, 6.0))
    line = curve([(0, -1.45, 5.75), (0, -2.10, 6.75), (0, -2.28, 7.85), (0, -2.28, 8.95), (0, -2.62, 9.72)], 8)
    thick = np.interp(np.linspace(0, 1, 9), [0, .3, .7, 1], [.98, .76, .62, .58])
    neck = F.skin([loft(line, [(t * .92, t * 1.04) for t in thick], 8, (0, 1, 0))], 130, .055, 1).paint(coat)
    b.put("Neck", neck)
    b.solid("Neck", F.scutes(line[1:8], thick[1:8] * .80, thick[1:8] * .96, lambda i: (0, -1, -.15), .13), D.gold)
    lit(b, "Neck", G.neck_rings(neck, [line[2], line[3]], 2, .24, GOLD, .13))
    a = line[2] + (0, -.98, -.20)
    lit(b, "Neck", G.place(G.tag(.62, GOLD, light=LIGHT), a, (0, -1, .1)))

    # ---- head: the long face of a llama with the brow and the fangs of a dragon
    P, K = A((0, -2.72, 9.95)), 1.62
    h = _face.placed(P, K, (13, 0, 0))
    at = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Neck", "part", "nod", tuple(at(0, .15, -.1)))
    b.part("HeadFace", "Head", "face")
    skull = hull([(.32, .46, .42), (.40, -.30, .52), (.54, .04, .14), (.52, -.44, .04), (.38, .42, -.32), (.36, -.45, -.30)], True)
    nose = hull([(.27, -.36, .42), (.17, -1.18, .20), (.27, -1.42, .10), (.31, -1.40, -.10), (.24, -1.42, -.22), (.38, -.46, -.24), (.12, -1.52, .02)], True)
    ridge = hull([(.12, -.24, .62), (.10, -1.10, .30), (.18, -1.02, .16), (.26, -.30, .40)], True)
    brow = hull([(.09, -.58, .45), (.14, -.86, .40), (.52, -.52, .60), (.72, -.02, .74), (.58, -.34, .38), (.13, -.78, .28), (.32, -.10, .60)])
    cheek = hull([(.34, -.66, -.02), (.60, -.22, .08), (.62, .10, -.18), (.50, -.28, -.38), (.30, -.42, -.16)])
    lip = hull([(.10, -1.36, .16), (.27, -1.30, .16), (.34, -1.46, .0), (.30, -1.44, -.20), (.09, -1.54, -.20), (.08, -1.58, .04)])
    head = F.skin(h(skull, nose, ridge, *both(brow, cheek, lip)), 380, .04, 1, True).paint(coat)
    _face.roof(head, (150, 26, 96), lambda c, n: n[2] < -.55 and c[1] < P[1] - .45 * K and c[2] < P[2] + .1)
    head.mark([window(at(0, -1.4, -.02), (0, 1, -.1), [(-.22, .16), (.22, .16), (.30, .0), (.16, -.26), (-.16, -.26), (-.30, .0)], deep=.42, size=K)], BLUSH, False)
    head.mark([window(at(.16, -1.5, .03), (-.25, .95, 0), [(-.05, .06), (.08, .08), (.07, -.05)], deep=.4, size=K)], DEEP)
    head.mark(F.stroke(at(.5, -.7, -.02), (-.95, .3, 0), [(-.55, -.34), (-.10, -.12), (.34, .02)], (.02, .13, .02), deep=.7, size=K), ROSE)
    _face.eyes(b, head, at(.38, -.62, .20), (-.60, .78, -.06), LIGHT, LILAC, (52, 14, 84), 1.18, .62)
    lit(b, "Head", G.place(G.brow(.80, GOLD, ENAMEL, light=LIGHT), at(0, -.66, .58), (0, -.66, .75), (0, .75, .66)))
    b.solid("HeadFace", h(*both(horn([(.24, -1.30, -.14), (.29, -1.42, -.40), (.25, -1.40, -.62)], .085, 5, 3, up=(0, 1, 0), full=.45), *[horn([(.25 + .02 * i, -1.08 + .16 * i, -.18), (.25 + .02 * i, -1.08 + .16 * i, -.34)], .062, 4, 1, up=(0, 1, 0), full=0) for i in range(4)])), (255, 252, 236))
    hinge = A((0, -.26, -.24))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    shut = lambda *q: h(*[F.move(s, rot=(17, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(shut(hull([(.33, -.14, -.20), (.30, -.24, -.50), (.20, -1.28, -.25), (.17, -1.34, -.38), (.12, -1.16, -.50), (.33, -.50, -.28)], True)), 90, .038, 1, True).paint(coat)
    t = math.radians(30)
    _face.roof(jaw, (255, 120, 160), lambda c, n: n @ A((0, -math.sin(t), math.cos(t))) > .8)
    b.put("Jaw", jaw)
    b.solid("Jaw", shut(*both(horn([(.14, -1.22, -.26), (.15, -1.28, -.08), (.13, -1.22, .06)], .06, 5, 3, up=(0, 1, 0), full=.45))), (255, 252, 236))
    beard, _, _ = H.tail([at(0, -.92, -.55), at(0, -1.02, -.95), at(0, -.90, -1.35), at(0, -1.0, -1.75)], .24, DAWN, "brush", rows=(), count=6, seed=4)
    b.put("Jaw", beard, studs=False)
    # the long feelers of a qilin, gold turning into light
    for s, tag in ((1, "L"), (-1, "R")):
        m, m2 = ((lambda q: q), (lambda q: q)) if s > 0 else (flip, H.mirror)
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.34 * s, .18, .42)))
        e = curve([at(.30, .16, .38), at(.56, .20, .86), at(.68, .16, 1.32), at(.50, .04, 1.72)], 5)
        b.put("Ear" + tag, F.bare([m(loft(e, [(.17, .15), (.31, .16), (.33, .15), (.24, .11), (.12, .07), 0], 6, (0, -1, .1)))]).paint(coat), studs=False)
        b.put("Ear" + tag, F.bare([m(loft(e[1:5] + (0, -.13, .02), [(.10, .05), (.20, .07), (.15, .06), (.04, .03)], 6, (0, -1, .1)))]).paint(lambda c, n: np.tile(A(ROSE, float), (len(c), 1))), studs=False)
        b.part("Whisker" + tag, "Head", "part", "sway", tuple(at(.28 * s, -1.40, .02)))
        w = curve([at(.28, -1.42, -.02), at(.60, -1.52, -.16), at(.78, -1.12, -.66), at(1.06, -.55, -.92), at(1.45, -.05, -.72), at(1.70, .50, -.80)], 10)
        b.put("Whisker" + tag, F.bare([m(loft(w, [*np.linspace(.095, .05, 10), 0], 5))]).paint(lambda c, n: F.ramp(DAWN, np.abs(c[:, 0]) / 2.6)), studs=False)
        lit(b, "Head", H.join([G.antler([at(.22, .10, .52), at(.80, .46, 1.02), at(1.70, .56, 1.30), at(2.12, .10, 2.05)], .27, IVORY, ((.18, -62, .44), (.40, 60, .52), (.60, -52, .46), (.78, 44, .34)), burr=BRONZE)]), m2)
        for q, z in ((at(2.10, .12, 2.02), .46),):
            b.part("HeadGlow", "Head", "glow", glow=LIGHT) if "HeadGlow" not in b.pet.parts else None
            b.solid("HeadGlow", [m(gem(q, (0, -1, .1), 4, z, z * .34, z * .5))], LIGHT)
        b.spot("Antler" + tag, at(2.1 * s, .12, 2.02), "Head")
    b.spot("Mouth", at(0, -1.4, -.3), "Jaw")

    # ---- the mane: dawn itself, blown back by a wind that only it feels
    b.part("Mane", "Neck", "part", "sway", (0, -1.9, 8.2))
    core = H.volume([(0, -2.35, 10.15), (0, -1.92, 9.55), (0, -1.72, 8.65), (0, -1.66, 7.65), (0, -1.35, 6.75), (0, -.85, 6.25)], [(.26, .34), (.50, .58), (.60, .66), (.64, .68), (.60, .60), (.20, .22)], DAWN[0][1])
    b.put("Mane", core, studs=False)
    b.part("ManeGlow", "Mane", "glow", glow=LIGHT)
    root_, rnd = curve([(0, -2.30, 10.05), (0, -1.95, 9.45), (0, -1.75, 8.60), (0, -1.70, 7.60), (0, -1.45, 6.80), (0, -1.05, 6.30)], 40), np.random.default_rng(8)
    for angle, count, long, wide_ in ((112, 6, 3.0, .38), (74, 6, 3.9, .45), (36, 7, 4.5, .47), (0, 7, 4.9, .48)):
        for i in range(count):
            u = (i + (.5 if angle % 72 else .25)) / count
            q = root_[int(u * 39)]
            a = math.radians(angle)
            out = A((math.sin(a), math.cos(a), .12))
            r = np.interp(u, (0, .3, .8, 1), (.40, .62, .62, .40))
            lock = stream(q + out * r * (1, .9, 0), out, long * np.interp(u, (0, .35, 1), (.86, 1, .62)) * rnd.uniform(.88, 1.1), np.interp(u, (0, 1), (.42, -.10)), wide_, rnd.uniform(.95, 1.08), (-1) ** i)
            part, both_ = "ManeGlow" if (i + angle // 36) % 4 == 1 else "Mane", (lock,) if angle == 0 else (lock, H.mirror(lock))
            b.put(part, *both_, studs=False)
    ruff = H.fur(F.Skin(body.q + neck.q), [[(1.0, -1.75, 5.72), (.6, -2.35, 5.72), (0, -2.6, 5.75)], [(.92, -1.75, 6.35), (.55, -2.45, 6.40), (0, -2.75, 6.45)]], (0, .25, -1), 1.05, 4, [(0, LILAC), (.4, BLUSH), (1, WHITE)], "lock", 7, True, thick=.42, lift=1.0)
    b.put("Body", ruff, studs=False)
    top, _ = H.row(head, [at(-.22, .12, .58), at(.22, .12, .58)], (0, .55, 1), 3, 1.3, DAWN, seed=3, curl=.25, cling=.2)
    b.put("Head", top, studs=False)

    # ---- the tail: a high flame of the same dawn
    b.part("Tail", "Body", "part", "swish", (0, 2.35, 5.1))
    hair, _, end = H.tail([(0, 2.30, 5.10), (0, 3.10, 5.25), (0, 4.15, 6.05), (0, 4.45, 7.55), (0, 5.05, 8.85), (0, 6.35, 9.45)], 1.36, DAWN, "flame", count=7, seed=3)
    b.put("Tail", hair, studs=False)
    b.spot("TailTip", tuple(end), "Tail")

    # ---- the silk of heaven: one long band that floats round it as an arch and ends in two waves
    b.part("Silk", "Body", "part", "float", (0, .4, 8.0))
    left = [(5.35, .55, 4.55), (4.60, -.35, 3.35), (3.55, -1.15, 3.55), (2.85, -.55, 4.85), (3.30, .45, 6.60), (3.15, .85, 8.60), (1.90, .55, 10.55), (0, .85, 11.35)]
    path = left + [tuple(A(q) * (-1, 1, 1)) for q in left[-2::-1]]
    face_ = [(.3, -.7, .8), (.2, -.8, .7), (.4, -.9, .3), (.6, -.9, .1), (.5, -1, .1), (.45, -.95, .3), (.25, -.85, .6), (0, -.8, .75)]
    face_ = face_ + [tuple(A(q) * (-1, 1, 1)) for q in face_[-2::-1]]
    SILK = [(0, (255, 226, 150)), (.12, ROSE), (.34, MAGENTA), (.5, VIOLET), (.66, MAGENTA), (.88, ROSE), (1, (255, 226, 150))]
    b.put("Silk", D.band(path, face_, [.04, .40, .52, .50, .52, .56, .52, .56, .52, .50, .52, .40, .04], SILK, GOLD, .045, .12, 38), studs=False)
    b.part("SilkGlow", "Silk", "glow", glow=LIGHT)
    c = curve(path, 40)
    b.solid("SilkGlow", [gem(c[i] + (0, -.10, .05), (0, -1, .3), 4, q, q * .32, q * .3) for i, q in ((8, .26), (12, .34), (16, .28), (20, .46), (24, .28), (28, .34), (32, .26))], LIGHT)
    b.spot("Silk", (0, .85, 11.35), "Silk")
    # stars that walk with it on their own ring
    b.part("Stars", "Body", "part", "orbit", (0, .3, 3.0))
    b.part("StarsGlow", "Stars", "glow", glow=LIGHT)
    for i in range(7):
        a = 2 * math.pi * i / 7
        d = A((math.cos(a), math.sin(a), 0))
        p = A((0, .3, 3.0)) + d * 3.9 + A((0, 0, .55 * (-1) ** i))
        b.solid("StarsGlow", [gem(p, d, 4, (.52, .34)[i % 2], (.17, .11)[i % 2], .16)], LIGHT)
        b.solid("Stars", [gem(p, d, 4, (.26, .18)[i % 2], (.14, .10)[i % 2], .19, 45)], GOLD)
    return b
