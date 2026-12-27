"""SunbaskIguana (Secret): the iguana that drank the first sun. Half a sun of carved stone stands on its back, nine straight solar spines for its rays; it wears a
crown of long quetzal plumes, jade and gold round its neck, and carries its heavy tail like a war club set with blades of black glass.

MOVE: 2.7 s. 0 to .3 it presses its belly to the ground with bowed head; .1 to 1.0 the nine spines charge one after another from the neck to the tail (Spine1 to
Spine9) while its back trembles; 1.1 it heaves its front up, mouth wide open; 1.1 to 1.8 it holds the flare; 2.7 rest.
EFFECT: each spine that charges sends a short warm glow (255, 226, 110) down into the stone (Stone); at 1.1 a solar flare: an arch of orange and pale gold light leaps from
Spine1 over the back to Spine9 like a loop on the edge of the sun, a wave of heat runs flat over the ground, and sparks fall like seeds from TailTip."""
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
LIME, LEAF, JADE, PINE = (160, 238, 60), (196, 252, 96), (20, 146, 96), (8, 74, 72)
ORANGE, FIRE, CREAM = (255, 142, 34), (236, 74, 32), (255, 246, 206)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
GLASS = [(0, (30, 18, 58)), (.6, (66, 42, 120)), (1, (190, 160, 250))]
LIGHT = (255, 232, 116)
hide = D.tone(JADE, LEAF, .50, .58)
PLUME = [(0, PINE), (.35, JADE), (.68, LIME), (.86, ORANGE), (1, HONEY)]
SUNSTONE = A((0, .55, 3.45))


def lit(b, part, piece):
    """puts a piece of gear on a part, its light on the glow part"""
    a, g = G.split(piece, LIGHT)
    b.put(part, a, studs=False)
    if g.q:
        b.part(part + "Glow", part, "glow", glow=LIGHT)
        b.put(part + "Glow", g)


def near(skin, p, far):
    """only the pieces of a skin near a place, so that a strap does not run round the foot too"""
    return F.Skin([q for q in skin.q if np.linalg.norm(q.mean(0) - p) < far])


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (130, 220), (.05, .30), w=1.35, l=1.7, h=.46, toes=4, claw=1.7)
    s = 1 if hip[0] > 0 else -1
    up.paint(hide)
    mid = A(hip, float) * .5 + A(knee, float) * .5
    for i, y in enumerate((-.42, .0, .42)):                 # bars of fire over the thigh
        up.mark([window(mid + (0, y, 0), (-s * .7, 0, -.7), [(-.11, .7), (.11, .7), (.0, -.75)])], ORANGE, False)
    b.leg(tag, hip, knee, up, low.paint(hide))
    b.solid("Shin" + tag, claws, lambda c, n: mix(GLASS[0][1], GLASS[2][1], .25 + .6 * np.clip(n[:, 2], 0, 1)))
    k, w = A(knee, float), A(hock, float)
    b.put("Shin" + tag, G.strap(near(low, k * .5 + w * .5, .75), k * .5 + w * .5, w - k, .34, [(0, FIRE), (1, ORANGE)], G.GOLD, .12, 10), studs=False)
    o = D.unit((s, -.1, .75))
    lit(b, "Leg" + tag, G.place(G.pauldron(.80, G.GOLD, [(0, PINE), (1, JADE)], lames=2, light=LIGHT), mid + o * (r[0][0] * .78) + (0, 0, .02), o, D.unit(A(hip, float) - k) + (0, 0, .2)))
    for q in range(3):                                      # a comb of blades behind the elbow
        p = k * (1 - .22 * q) + w * .22 * q + (0, .22, 0)
        b.put("Shin" + tag, G.fin(p, (s * .35, 1, .35 - .2 * q), (0, 0, 1), (.70, .52, .38)[q], .20, [(0, JADE), (.5, LIME), (1, CREAM)], "blade", .45), studs=False)


def half_sun(b):
    """the sun of stone: rings of carved tiles round a burning middle, straight spines for its rays"""
    b.part("StoneGlow", "Body", "glow", glow=LIGHT)
    at = lambda r, a, x=0: SUNSTONE + A((x, math.cos(a) * r * 1.12, math.sin(a) * r))                               # noqa: E731
    for r0, r1, n, w, cols in ((.72, 1.22, 7, .30, (FIRE, ORANGE)), (1.26, 1.86, 9, .26, (JADE, LIME)), (1.90, 2.20, 11, .30, (GOLD, HONEY))):
        for i in range(n):
            a0, a1 = (math.pi * (1.10 * (i + e) / n - .05) for e in (.03, .97))
            m, c = (a0 + a1) / 2, cols[i % 2]
            b.solid("Body", [hull([at(r, a, s * w * k) for s in (1, -1) for r, a, k in ((r0, a0, 1), (r0, a1, 1), (r1, a0, .88), (r1, a1, .88), ((r0 + r1) / 2, m, 1.28))])], lambda p, q, c=c: np.tile(A(c, float), (len(p), 1)) * (1 + .12 * q[:, 2:]))
    b.solid("StoneGlow", [loft([SUNSTONE + (x, 0, .06) for x in (-.36, -.24, .24, .36)], [(.48, .48), (.78, .74), (.78, .74), (.48, .48)], 12, (0, 0, 1)), loft([SUNSTONE + (x, 0, 0) for x in (-.13, .13)], [(2.3, 2.05)] * 2, 14, (0, 0, 1))], LIGHT)
    b.solid("Body", [flip(q) if s < 0 else q for s in (1, -1) for q in [gem(SUNSTONE + (.36, 0, .08), (1, 0, 0), 8, .62, .24, .10)]], GOLD)
    for i in range(9):
        a = math.pi * (.045 + .1138 * (8 - i))
        long = (1.65, 2.35, 2.05, 3.0, 3.35, 2.8, 2.15, 2.2, 1.45)[i]
        d = A((0, math.cos(a) * 1.04, math.sin(a)))
        d /= np.linalg.norm(d)
        o = at(2.06, a)
        back = A((0, 1.0, 0)) if a > .5 else A((0, 0, 1.0))
        b.put("Body", G.fin(o, d, back, long, .46, [(0, FIRE), (.35, ORANGE), (.75, GOLD), (1, CREAM)], "leaf", .48), studs=False)
        b.part("Spine%d" % (i + 1), "Body", "glow", glow=LIGHT)
        b.put("Spine%d" % (i + 1), G.fin(o + d * long * .12, d, back, long * .56, .15, LIGHT, "leaf", 1.65))
        b.spot("Spine%d" % (i + 1), o + d * long, "Body")
    b.spot("Stone", SUNSTONE, "Body")


def build():
    b = F.Beast("SunbaskIguana", "Secret", 8.0, 13)

    # ---- body: broad and low, a belly of cream scales
    b.part("Body", None, "part", "breathe", (0, .4, 2.6))
    spine = [(0, -2.05, 2.95), (0, -1.45, 2.80), (0, -.55, 2.62), (0, .5, 2.60), (0, 1.4, 2.60), (0, 2.15, 2.55), (0, 2.75, 2.42)]
    wide = [(.72, .72), (1.16, .96), (1.36, 1.00), (1.42, 1.02), (1.28, .96), (1.02, .82), (.66, .60)]
    body = F.skin([loft(spine, wide, 9, square=.9), *both(blob((.98, -1.25, 2.85), (.62, .80, .72)), blob((.92, 1.65, 2.62), (.60, .84, .66)))], 330, .06, 2, True).paint(hide)
    for y in (-1.55, -.75, .05, .85, 1.65, 2.35):           # flames that hang from the back over the flanks
        body.mark([window((0, y, 3.0), (-1, 0, 0), [(-.20, .8), (.20, .8), (.13, .05), (-.02, -.62), (-.16, .02)])], ORANGE, **F.ROUND)
    b.put("Body", body)
    b.solid("Body", F.scutes([(0, -2.15, 2.85), (0, -1.55, 2.2), (0, -.7, 1.80), (0, .3, 1.68), (0, 1.3, 1.72), (0, 2.2, 1.86)], [.60, .84, .96, .98, .88, .7], [.10, .06, .02, .02, .02, .02], lambda i: (0, -.7, -.7) if i < 1 else (0, -.12, -1), .12), D.tone((226, 184, 120), CREAM, .75, .5))
    half_sun(b)
    front, hind = ((.62, .78), .46, .34), ((.66, .92), .50, .35)
    leg(b, "FL", (1.10, -1.35, 2.80), (2.35, -.85, 2.15), (2.25, -1.85, .95), (2.35, -2.25), front)
    leg(b, "FR", (-1.10, -1.35, 2.80), (-2.35, -.55, 2.15), (-2.25, -1.25, .95), (-2.35, -1.50), front)
    leg(b, "HL", (1.02, 1.65, 2.60), (2.40, .95, 2.20), (2.15, 2.45, 1.05), (2.35, 2.05), hind)
    leg(b, "HR", (-1.02, 1.65, 2.60), (-2.40, 1.25, 2.20), (-2.15, 2.95, 1.05), (-2.35, 2.65), hind)

    # ---- neck, raised; a dewlap like a sail; jade beads and a sun of gold
    b.part("Neck", "Body", "part", "nod", (0, -1.75, 3.2))
    line = curve([(0, -1.55, 2.95), (0, -2.35, 3.60), (0, -2.95, 4.45), (0, -3.45, 5.20)], 6)
    thick = np.linspace(1.06, .76, 7)
    neck = F.skin([loft(line, [(t * .92, t) for t in thick], 8, (0, 1, 0))], 130, .055, 1).paint(hide)
    b.put("Neck", neck)
    lap = [[(x, y, z) for x in (0,) for y, z in ((-3.65, 4.60), (-3.55, 3.70), (-3.10, 2.95), (-2.35, 2.65))], [(0, y, z) for y, z in ((-4.25, 4.35), (-4.35, 3.30), (-3.80, 2.35), (-2.75, 2.05))]]
    b.solid("Neck", [hull([A(p) + (s * w, 0, 0) for g, w in ((lap[0], .26), (lap[1], .07)) for p in (g[i], g[i + 1]) for s in (1, -1)]) for i in range(3)], lambda c, n: F.ramp([(0, ORANGE), (.6, FIRE), (1, GOLD)], np.clip((3.4 - c[:, 2]) * .35 - (c[:, 1] + 3.4) * .5, 0, 1)))
    for i, (y, z) in enumerate(((-4.32, 3.95), (-4.18, 2.88), (-3.35, 2.15))):
        b.put("Neck", G.fin((0, y, z), D.unit((0, -.8 + .35 * i, -.35 - .3 * i)), (1, 0, 0), .55, .18, [(0, FIRE), (.6, GOLD), (1, CREAM)], "leaf", .8), studs=False)
    for m, (p, q) in enumerate(((line[2], .56), (line[4], .46))):
        c = [G.spot(neck, p, line[4] - line[2], a, .3) for a in range(0, 360, 45)]
        b.put("Neck", G.strap(neck, p, line[4] - line[2], .20, G.GOLD, None, .08, 10, round_=True), *[G.place(G.stone(.23, (JADE, FIRE, LIME)[i % 3], 6, .7), x + o * .10, o) for i, (x, o) in enumerate(c)], studs=False)

    # ---- head: a deep jaw, the round shield of an iguana on its cheek, teeth like a saw
    P, K = A((0, -3.65, 5.35)), 1.70
    h = _face.placed(P, K, (10, 0, 0))
    at = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Neck", "part", "nod", tuple(at(0, .2, -.1)))
    b.part("HeadFace", "Head", "face")
    skull = hull([(.38, .46, .42), (.44, -.36, .52), (.64, .02, .14), (.62, -.46, .02), (.46, .42, -.36), (.44, -.55, -.28)], True)
    nose = hull([(.34, -.40, .42), (.22, -1.18, .28), (.32, -1.40, .16), (.38, -1.38, -.06), (.36, -1.34, -.18), (.48, -.5, -.22), (.14, -1.50, .06)], True)
    ridge = hull([(.13, -.36, .64), (.12, -1.05, .40), (.24, -.98, .22), (.26, -.36, .42)], True)
    brow = hull([(.09, -.66, .46), (.15, -.96, .42), (.60, -.58, .62), (.78, -.06, .78), (.64, -.38, .40), (.14, -.86, .30), (.36, -.10, .62)])
    cheek = hull([(.44, -.80, .0), (.72, -.32, .10), (.76, .16, -.12), (.66, -.22, -.46), (.42, -.50, -.22)])
    snout = hull([(.12, -1.22, .34), (.28, -1.26, .32), (.15, -1.44, .36), (.28, -1.42, .28), (.16, -1.54, .14), (.32, -1.50, .10)])
    head = F.skin(h(skull, nose, ridge, *both(brow, cheek, snout)), 330, .042, 2, True).paint(hide)
    _face.roof(head, (150, 30, 50), lambda c, n: n[2] < -.55 and c[1] < P[1] - .42 * K and c[2] < P[2] + .1)
    for i in range(3):                                      # stripes of fire down the nose
        head.mark([window(at(0, -.62 - .26 * i, .5), (0, .35, -.94), [(-.34 + .06 * i, .05), (0, .17), (.34 - .06 * i, .05), (0, -.02)], size=K, deep=.5)], ORANGE, False)
    _face.eyes(b, head, at(.45, -.68, .20), (-.58, .80, -.10), LIGHT, JADE, (30, 14, 40), 1.35, .66)
    for s in (1, -1):
        b.put("Head", G.place(G.jewel(.30, JADE, G.GOLD, None, 8), at(.72 * s, -.02, -.24), (s, -.15, -.05)), studs=False)      # the shield on its cheek
    b.solid("HeadFace", h(*both(*[horn([(.17 + .055 * i, -1.36 + .17 * i, -.15), (.17 + .055 * i, -1.37 + .17 * i, (-.40, -.32)[i % 2])], .085, 4, 1, up=(0, 1, 0), full=0) for i in range(5)])), (255, 252, 230))
    hinge = A((0, -.30, -.22))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[F.move(s, rot=(26, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.44, -.16, -.20), (.42, -.28, -.56), (.28, -1.26, -.24), (.24, -1.32, -.40), (.18, -1.14, -.58), (.46, -.52, -.28)], True)), 100, .04, 1, True).paint(hide)
    _face.roof(jaw, (150, 30, 50), lambda c, n: n @ A((0, -.58, .81)) > .8)
    b.put("Jaw", jaw)
    b.solid("Jaw", open_(*both(*[horn([(.15 + .06 * i, -1.22 + .17 * i, -.26), (.15 + .06 * i, -1.23 + .17 * i, (-.04, -.10)[i % 2])], .075, 4, 1, up=(0, 1, 0), full=0) for i in range(5)])), (255, 252, 230))
    b.solid("Jaw", open_(hull([(.14, -.42, -.18), (.14, -1.0, -.17), (.05, -1.24, -.10), (.05, -.6, -.08)], True)), FIRE)
    b.spot("Mouth", at(0, -1.3, -.4), "Jaw")

    # ---- the crown: a band of gold and stones, plumes of the quetzal behind it
    b.part("Crown", "Head", "part", "ruffle", tuple(at(0, .30, .45)))
    c0, look = at(0, .30, .34), D.unit((0, -1, .30))
    x, y = A((1.0, 0, 0)), D.unit(np.cross(look, (-1.0, 0, 0)))
    y = y if y[2] > 0 else -y
    for row, (n, spread, r, long, wide_, cols, back_) in enumerate(((11, 202, .72, 3.0, .40, PLUME, .16), (10, 184, .70, 1.65, .36, [(0, FIRE), (.6, ORANGE), (1, HONEY)], .0))):
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * spread / (n - 1))
            d = x * math.sin(a) + y * math.cos(a) - look * .16
            k = (1 - .34 * (abs(a) / 1.76) ** 1.5) * (1 if i % 2 == 0 or row else .88)
            b.put("Crown", H.feather(c0 + d * r - look * (back_ + .05 * (i % 2)), d, long * k, wide_, cols, look, -.10, thick=.24), studs=False)
    b.solid("Crown", [loft([c0 - look * .02, c0 - look * .14], [.98, .94], 12, y)], D.tone(PINE, JADE, .5, .5))      # the plate behind the band
    b.put("Crown", D.rays(c0 + look * .02, look, .0, 7, .92, [(0, FIRE), (.5, ORANGE), (1, HONEY)], .17, (1, .8), -84, 168, up=y, thick=.3), studs=False)
    band = [c0 + (x * math.sin(a) * .98 + y * math.cos(a) * .98) + look * .10 for a in np.linspace(-1.85, 1.85, 11)]
    b.solid("Crown", [loft(band, [(.20, .22)] * 11, 6, look)], D.gold)
    for i in range(5):
        a = (i - 2) * .72
        lit(b, "Crown", G.place(G.jewel(.24 if i % 2 == 0 else .18, FIRE if i % 2 else None, G.GOLD, None if i % 2 else LIGHT, 5), c0 + (x * math.sin(a) + y * math.cos(a)) * .98 + look * .30, look))
    b.spot("Crown", c0 + y * 2.4, "Crown")

    # ---- the tail: whorls of spines, bands of gold, at its end a club with teeth of black glass
    line = curve([(0, 2.45, 2.45), (.05, 3.40, 2.05), (.45, 4.25, 1.50), (1.25, 4.80, 1.15), (2.15, 4.80, 1.35), (2.75, 4.50, 2.05)], 14)
    r = np.interp(np.linspace(0, 1, 15), [0, .3, .7, 1], [.82, .74, .54, .36])
    b.part("Tail", "Body", "part", "swish", tuple(line[0] + (0, .1, 0)))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[7]))
    b.put("Tail", F.skin([loft(line[:8], [(q, q * .92) for q in r[:8]], 8)], 130, .055).paint(hide))
    b.put("Tail2", F.skin([blob(line[7], (r[7] * .95,) * 3), loft(line[7:], [(q, q * .92) for q in r[7:]], 8)], 120, .05).paint(hide))
    for i in range(1, 14):
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        up = up if up[2] > 0 else -up
        part, q = "Tail" if i < 7 else "Tail2", r[i]
        if i % 3 == 2:
            b.solid(part, [Z.ring(p, t, q * .94, .24, .14, 9)], D.gold)
            continue
        for a in ((-58, 0, 58) if i % 3 == 0 else (-28, 28)):
            o = up * math.cos(math.radians(a)) + side * math.sin(math.radians(a))
            b.put(part, G.fin(p + o * q * .84, o + t * .75, t, (.95 if a == 0 else .66) * (1 - .035 * i) + .1, .22, [(0, PINE), (.35, JADE), (.7, LIME), (1, CREAM)] if i % 3 else [(0, FIRE), (.6, ORANGE), (1, HONEY)], "blade", .5), studs=False)
    e, t, side = F.along(line, 14)
    w = D.unit(np.cross(t, (0, 0, 1)) * .45 + A((0, 0, 1)))
    w = D.unit(w - t * (w @ t))
    n = np.cross(w, t)
    club = lambda u, v, z: e + t * u + w * v + n * z                                                              # noqa: E731
    b.solid("Tail2", [loft([club(-.3, 0, 0), club(.15, 0, 0), club(.7, 0, 0), club(2.0, 0, 0), club(2.45, 0, 0)], [(.26, .24), (.34, .26), (.60, .22), (.66, .20), (.40, .14)], 8, n)], D.tone(BRONZE, ORANGE, .55, .5))
    for u in (.12, .75, 1.38, 2.0):
        b.solid("Tail2", [hull([club(u + a, v, z) for a in (-.09, .09) for v, z in ((-.70, .10), (-.70, -.10), (.70, .10), (.70, -.10), (-.35, .29), (.35, .29), (-.35, -.29), (.35, -.29))])] if u > .2 else [Z.ring(e + t * u, t, .30, .24, .12, 9)], D.gold)
    for i, u in enumerate((.92, 1.36, 1.80, 2.24)):
        for v in (1, -1):
            b.put("Tail2", G.fin(club(u, v * (.56 if i < 3 else .40), 0), w * v + t * .32, t, .70, .24, GLASS, "leaf", .42), studs=False)
    b.put("Tail2", G.fin(club(2.3, 0, 0), t, w, .85, .26, GLASS, "leaf", .5), studs=False)
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    b.solid("Tail2Glow", [gem(club(1.06 + .63 * k, 0, z), n * np.sign(z), 4, .24, .10, .10) for k in (0, 1) for z in (.20, -.20)], LIGHT)
    b.spot("TailTip", club(2.6, 0, 0), "Tail2")
    return b
