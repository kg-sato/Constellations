"""ZenithGiraffe (Supreme): the sky tower. A qilin whose neck is a pagoda: five roofs with turned-up corners climb it, light burns in the windows between them,
antlers of gold carry two lanterns above the clouds, and it walks on clouds of its own.

MOVE: it stands with its head in the sky; it bows the whole neck slowly down to the player (0.0 to 0.9 s), looks at him from close by, the lanterns swing (0.9 to
1.4 s), breathes out and raises the tower again (1.4 to 2.4 s).
EFFECT: while the neck comes down, stars (120, 230, 255 and white) run along Stars from Crown to Base and drop off every roof like water, eight at a time; where they
meet the ground small lotus rings of light open; the windows go out from the top and light up again from below; a soft beam falls from Crown at the end."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _blocks as K  # noqa: E402
import _face as H  # noqa: E402
import _gear as G  # noqa: E402
import _hair as W  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import _s8_hoof as hoofs  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, move, window  # noqa: E402

PEACH, APRICOT, RUST, DARK = (255, 146, 70), (255, 200, 132), (196, 74, 44), (74, 30, 50)
WHITE, MIST = (252, 252, 255), (176, 196, 236)
NAVY, SEA, SKY = (22, 44, 108), (34, 118, 178), (140, 226, 250)
GOLD = [(0, (170, 92, 30)), (.5, (252, 186, 60)), (1, (255, 236, 156))]
LIGHT = (104, 230, 255)
ROOF = [(0, (16, 30, 88)), (.55, (26, 74, 146)), (1, (52, 142, 206))]
CLOUDY = [(0, MIST), (.35, WHITE), (.72, (196, 240, 255)), (1, SKY)]
METAL = Z.tone((170, 92, 30), (255, 236, 156), .42, .60)
CLOUD = K.tone(WHITE, (150, 184, 240), 0, 1.2)


def hide(c, n):
    return mix(mix(PEACH, APRICOT, np.clip(n[:, 2], 0, 1) * .8), RUST, np.clip(-n[:, 2] * .85, 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, feet = hoofs.limb(hip, knee, hock, foot, r, (150, 190), w=1.52, l=1.66, h=.64)
    z = foot[2]
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide).mark(F.below(z + .92), WHITE, **F.ROUND).mark(F.below(z + .82), NAVY, **F.ROUND))
    b.solid("Shin" + tag, feet, METAL)
    s, k, w, f = np.sign(hip[0]), np.array(knee, float), np.array(hock, float), np.array(foot, float)
    # scales of armour on thigh and shoulder, a wisp of cloud over the hoof, a cloud under it
    h = np.array(hip, float)
    rows = [[h * (1 - t) + k * t + (s * x, y, 0) for t in (0, .45, .9)] for x, y in ((.4, -.50), (.6, .15))]
    b.put("Leg" + tag, G.scales(up, rows, k - h, .60, 3, [(0, RUST), (.5, PEACH), (1, APRICOT)], .56), studs=False)
    back = [w + (-.20, .10, .12), w + (0, .16, .18), w + (.20, .10, .12)]
    b.put("Shin" + tag, W.row(low, back, (0, .9, .45), 3, .95, CLOUDY, seed=3, lift=1.6, curl=.22, thick=.55)[0], studs=False)
    for x, y, q in ((0, -.06, .94), (.70, .50, .60), (-.70, -.28, .64)):
        b.solid("Shin" + tag, [K.block((f[0] + x, f[1] + y, z - q * .30), (q, q * .92, q * .52), (0, 0, 25 * x), .30)], CLOUD)


def roof(mid, axis, inner, wide, high, turn=0.0):
    """one storey: eight ridges, corners that turn up, a deep eave -> Skin"""
    mid, axis = np.array(mid, float), Z.unit(axis)
    x, y = Z.plane(axis, (0, 1, 0))
    a = np.arange(8) * math.pi / 4 + turn
    d = x[None] * np.sin(a)[:, None] + y[None] * np.cos(a)[:, None]
    corner = np.arange(8) % 2 == 0
    ring = lambda q, h: mid + d * np.broadcast_to(q, 8)[:, None] + axis * np.broadcast_to(h, 8)[:, None]           # noqa: E731
    e = np.where(corner, wide * 1.16, wide * .92)
    up = np.where(corner, high * .42, .0)
    rows = [ring(inner, high), ring(inner + (wide - inner) * .40, high * .42), ring(e * .98, up + .02), ring(e, up - .10 * high - .05), ring(inner + (wide - inner) * .45, .04 * high), ring(inner * .92, -.04)]
    tint = lambda i, k: G.ink(ROOF, (.45, .85, .1, .0, .05, .3)[i % 6], 1.12 if k in (0, 2, 4, 6) else .92) if i != 2 else G.ink(GOLD, .7)       # noqa: E731
    return G.solid(rows, tint, loop=True), [p for p, c in zip(ring(e * 1.0, up - .02), corner) if c]


def build():
    b = F.Beast("ZenithGiraffe", "Supreme", 8.0, 12.0)
    b.part("Body", None, "part", "breathe", (0, .2, 3.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- body: deep in the chest, high in the shoulder, the back falls away
    body = F.skin([loft([(0, -1.70, 3.95), (0, -1.10, 3.85), (0, -.2, 3.70), (0, .75, 3.56), (0, 1.60, 3.48), (0, 2.25, 3.36)],
                        [(1.25, 1.02, 1.25), (1.80, 1.22, 1.55), (1.72, 1.06, 1.36), (1.40, .88, 1.08), (1.42, .96, 1.08), (.92, .74, .78)], 9, square=.9),
                   *both(blob((1.42, -.95, 3.85), (.74, .90, 1.18), (8, 0, 0)), blob((1.16, 1.72, 3.36), (.80, 1.10, 1.08), (-10, 0, 0)), blob((.60, -1.80, 3.35), (.74, .62, .90)))], 420, .055, 1, True).paint(hide)
    body.mark([window((0, 0, 2.86), (-1, 0, 0), [(-1.9, .28), (-1.3, .22), (0, .16), (1.0, .10), (1.0, -.6), (-1.9, -.6)])], WHITE, least=-.35)
    b.put("Body", body)
    ground = Z.Ground(body)
    rows = [[(2.0, y, z) for y in (-1.35, -.4, .8, 2.0)] for z in (3.20, 3.78)]
    b.put("Body", G.scales(body, rows, (0, 1, -.35), .80, 6, [(0, RUST), (.5, PEACH), (1, APRICOT)], .56, both=True), studs=False)
    b.put("Body", G.crest(body, [(0, 1.05, 4.2), (0, 1.65, 4.2), (0, 2.2, 3.9)], 3, .80, ROOF, edge=(255, 214, 110)), studs=False)

    # ---- a cloth of the night sky over its back, Camelopardalis (the giraffe among the stars) sewn into it
    cloth = G.cloth(body, [(0, -.62, 3.6), (0, .98, 3.5)], 94, [(0, (14, 26, 74)), (.6, NAVY), (1, SEA)], GOLD, .30, .07)
    b.put("Body", cloth, studs=False)
    lines, stars, _ = Z.sky(Z.Ground(cloth), (0, .24, 3.62), (-1, 0, -.15), [(-.48, .50, 1.1), (-.40, .24, .8), (-.20, .0, 1.1), (.30, .06, .9), (.42, -.36, 1.0), (-.10, -.42, .9)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 2)], 1.0, .05, .16)
    b.solid("BodyGlow", lines + stars, LIGHT)
    for y in (-.66, 1.02):
        p, o = G.spot(cloth, (0, y * .85, 3.5), (0, 1, 0), 97, .1)
        t = G.place(G.tassel(.42, [(0, SEA), (1, SKY)], GOLD), p + o * .10 + (0, 0, -.02), (0, -1, 0))
        b.put("Body", t, G.mirror(t), studs=False)

    front, hind = ((.84, .98), .64, .52), ((.84, 1.12), .64, .48)
    z = .30                                                 # it walks on clouds
    leg(b, "FL", (1.38, -1.05, 3.45), (1.60, -1.98, 2.62), (1.60, -1.76, 1.68), (1.60, -1.98, z + .36), front)
    leg(b, "FR", (-1.38, -1.05, 3.45), (-1.60, -.92, 2.25), (-1.60, -.78, 1.36), (-1.60, -1.02, z), front)
    leg(b, "HL", (1.16, 1.68, 3.28), (1.44, 1.18, 2.32), (1.44, 2.34, 1.52), (1.46, 1.96, z), hind)
    leg(b, "HR", (-1.16, 1.68, 3.28), (-1.44, 1.52, 2.28), (-1.44, 2.72, 1.54), (-1.46, 2.44, z), hind)

    # ---- the neck: the tower
    b.part("Neck", "Body", "part", "nod", (0, -1.10, 4.10))
    b.part("NeckGlow", "Neck", "glow", glow=LIGHT)
    line = curve([(0, -.90, 3.90), (0, -1.80, 5.10), (0, -2.05, 6.60), (0, -1.38, 8.10), (0, -1.05, 9.50), (0, -1.75, 10.60)], 12)
    r = np.linspace(1.42, .84, 13)
    neck = F.skin([loft(line, [(q * .94, q) for q in r], 8, (0, 1, 0))], 260, .05, 1, True).paint(hide)
    b.put("Neck", neck)
    tower = Z.Ground(neck)
    at_ = lambda t: np.array([np.interp(t * 12, range(13), line[:, k]) for k in range(3)])                         # noqa: E731
    fat = lambda t: np.interp(t * 12, range(13), r)                                                              # noqa: E731
    way = lambda t: Z.unit(at_(min(t + .04, 1)) - at_(max(t - .04, 0)) + np.array((0, 0, .5)))                    # noqa: E731
    storeys = ((.17, 3.45, .84), (.36, 2.98, .74), (.54, 2.54, .66), (.71, 2.16, .56), (.86, 1.80, .46))
    for i, (t, wide, high) in enumerate(storeys):
        m, d, q = at_(t), way(t), fat(t)
        shape, corners = roof(m, d, q * .98, wide, high)
        b.put("Neck", shape, studs=False)
        b.solid("Neck", [Z.ring(m + d * (high + .02), d, q * .92, .12, .12, 12, (0, 1, 0))], METAL)
        for c in corners:                                   # a star hangs under every corner
            b.solid("NeckGlow", [gem(c + (0, 0, -.20), c - m, 4, .16, .06, .06)], LIGHT)
        # windows between this roof and the next: three bays of light in gold frames
        n = (t + (storeys[i + 1][0] if i < 4 else .97)) / 2 + .025
        o = at_(n)
        for a in (0, 62, -62) if i < 3 else (58, -58):
            k = math.radians(a)
            hit = tower.hit(o, (math.sin(k), -math.cos(k), 0))
            if hit is None:
                continue
            w, u = (.31, .37) if i < 3 else (.25, .29)
            arch = [(-w, -u), (w, -u), (w, u * .5), (0, u), (-w, u * .5)]
            look = np.array((math.sin(k), -math.cos(k), 0))
            b.put("Neck", G.place(G.plaque([(x * 1.35, y * 1.28) for x, y in arch], GOLD, NAVY, .05, .08, .01, .06), hit[0], look), studs=False)
            x, y = Z.plane(-look)
            b.solid("NeckGlow", [hull([hit[0] + x * e * .86 + y * h_ * .90 + look * g for e, h_ in arch for g in (.02, .13)])], LIGHT)
    # the mane blows out behind the tower like cloud
    for i, (t0, t1) in enumerate(((.24, .33), (.43, .51), (.60, .68), (.77, .84))):
        rows_ = [at_(t0) + (0, fat(t0), 0), at_(t1) + (0, fat(t1), 0)]
        side = [p + (.54, -.16, 0) for p in rows_]
        b.put("Neck", W.row(neck, rows_, (0, 1, .10), 2, 2.15 - .12 * i, CLOUDY, seed=5 + i, lift=2.6, curl=.20, thick=.5, cling=.2)[0],
              W.row(neck, side, (.45, 1, -.05), 2, 1.80 - .10 * i, CLOUDY, seed=9 + i, both=True, lift=2.2, curl=.18, thick=.5, cling=.2)[0], studs=False)
    b.spot("Base", at_(.05), "Body")
    # a ruff of cloud where the tower stands on the shoulders
    chest = [[(0, -2.35, 3.35), (.95, -2.10, 3.40), (1.75, -1.35, 3.80), (1.90, -.35, 4.10)], [(.30, -2.25, 4.05), (1.10, -1.90, 4.10), (1.60, -1.15, 4.50), (1.35, -.30, 4.75)]]
    b.put("Body", W.fur(F.Skin(body.q + neck.q, body.c + neck.c), chest, lambda p, n: np.array((p[0] * .3, .35, -1)), 1.80, 5, CLOUDY, "lock", seed=3, both=True, lift=1.3, drop=.5), studs=False)

    # ---- head: a dragon's face on a deer's skull, looking down from the sky
    P, KK = np.array((0, -2.15, 10.90)), 2.30
    h = H.placed(P, KK, (8, 0, 0))
    at = lambda *q: h((np.array([q], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Neck", "part", "nod", tuple(P + (0, .30, -.10)))
    b.part("HeadFace", "Head", "face")
    skull = hull([(.36, .44, .44), (.40, -.32, .54), (.56, .02, .18), (.54, -.46, .04), (.38, .42, -.34), (.38, -.52, -.24)], True)
    muzzle = hull([(.27, -.40, .42), (.16, -1.32, .14), (.23, -1.56, .10), (.29, -1.50, -.06), (.28, -1.46, -.18), (.20, -1.66, -.04), (.40, -.52, -.22)], True)
    snout = hull([(.08, -1.34, .18), (.23, -1.38, .16), (.10, -1.60, .26), (.23, -1.54, .18), (.12, -1.68, .04), (.27, -1.60, .0)])
    ridge = hull([(.12, -.34, .62), (.07, -1.12, .26), (.15, -1.0, .14), (.23, -.36, .38)], True)
    brow = hull([(.08, -.60, .54), (.13, -.94, .42), (.60, -.68, .58), (.90, -.06, .88), (.68, -.42, .46), (.13, -.84, .28), (.38, -.10, .66)])
    cheek = hull([(.40, -.70, .0), (.68, -.26, .10), (.80, .16, -.08), (.58, -.28, -.36), (.36, -.38, -.12)])
    head = F.skin(h(skull, muzzle, ridge, *both(snout, brow, cheek)), 480, .04, 1, True).paint(hide)
    mouth = at(0, -.45, .02)
    H.roof(head, (150, 44, 70), lambda c, n: n[2] < -.45 and c[1] < mouth[1] and c[2] < mouth[2] - .3 * (mouth[1] - c[1]))
    head.mark([window(at(0, -.9, .1), (-1, 0, 0), [(-.75, .10), (.50, -.02), (.55, -.42), (-.75, -.42)], size=KK, roll=0)], WHITE, least=.25)
    H.eyes(b, head, at(.40, -.62, .26), (-.42, .90, .0), LIGHT, RUST, DARK, size=1.40, deep=1.1, roll=8)
    b.solid("HeadGlow", h(gem((0, -.50, .66), (0, -.62, .78), 4, .32, .11, .13)), LIGHT)
    b.solid("Head", h(gem((0, -.47, .63), (0, -.62, .78), 4, .48, .20, .10)), METAL)
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.40, .10, .20), (.46, .30, .06), (1.00, .30, .22), (.88, .44, -.02), (1.36, .56, .20), (.74, .18, .02)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.42 * s, .2, .12)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(hide))
    fang = both(F.horn([(.24, -1.48, -.08), (.26, -1.56, -.28), (.24, -1.50, -.48)], .075, 5, 3, up=(0, 1, 0), full=.45))
    b.solid("HeadFace", h(*fang, *H.teeth((.30, -1.28, -.13), (.40, -.66, -.15), 5, .15, .05)), (255, 255, 250))
    whisk = curve([(.26, -1.52, .06), (.70, -1.80, -.10), (1.15, -1.55, -.45), (1.35, -1.05, -.40), (1.75, -.75, -.75)], 9)
    b.solid("HeadFace", h(*both(loft(whisk, np.linspace(.065, .015, 10), 5, (0, 0, 1)))), lambda c, n: F.ramp([(0, WHITE), (1, SKY)], abs(c[:, 0]) / 2.2))
    hinge = np.array((0, -.26, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(15, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.36, -.14, -.18), (.32, -.24, -.46), (.22, -1.40, -.22), (.20, -1.48, -.34), (.14, -1.26, -.50), (.38, -.55, -.24)], True)), 130, .04, 1, True).paint(lambda c, n: mix(WHITE, MIST, np.clip(.3 - .7 * n[:, 2], 0, 1)))
    a = math.radians(23)
    b.put("Jaw", H.roof(jaw, (150, 44, 70), lambda c, n: n @ np.array((0, -math.sin(a), math.cos(a))) > .8))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(F.horn([(.15, -1.38, -.24), (.16, -1.43, -.07), (.14, -1.36, .08)], .065, 5, 3, up=(0, 1, 0), full=.45)), *H.teeth((.21, -1.18, -.24), (.33, -.62, -.23), 4, -.14, .05)), (255, 255, 250))
    chin = at(0, -1.12, -.80)
    beard, _, _ = W.tail([chin + (0, .05, .28), chin + (0, .04, -.05), chin + (0, .10, -.60), chin + (0, .42, -1.15)], .30, CLOUDY, "brush", count=5, rows=(), seed=7)
    b.put("Jaw", beard, studs=False)
    line_ = [at(.40, .02, .52), at(.62, .10, .22), at(.66, .12, -.10), at(.48, .06, -.42)]
    b.put("Head", W.face(head, line_, 4, .95, CLOUDY, seed=4, out=.7, back=.8, strands=0, lift=1.5)[0], studs=False)

    nape = [[at(-.30, .30, .46), at(0, .34, .52), at(.30, .30, .46)], [at(-.36, .42, .05), at(0, .46, .10), at(.36, .42, .05)]]
    b.put("Head", *[W.row(head, q, (0, 1, -.55), 3, l, CLOUDY, seed=11 + i, lift=1.8, curl=.16, thick=.5, cling=.3)[0] for i, (q, l) in enumerate(zip(nape, (2.3, 2.0)))], studs=False)

    # ---- antlers of gold, a star on every point, a lantern in each
    b.part("CrownGlow", "Head", "glow", glow=LIGHT)
    beam = [at(*q) + np.array(o) for q, o in (((.22, .10, .50), (0, 0, 0)), ((.30, .22, .72), (1.00, .50, .02)), ((.30, .22, .72), (2.35, .75, .42)), ((.30, .22, .72), (3.35, .30, 1.30)), ((.30, .22, .72), (3.00, -.55, 2.45)))]
    tines = ((.18, -66, .34), (.36, 58, .42), (.54, -50, .46), (.72, 48, .34))
    horn_ = G.antler(beam, .42, [(0, (150, 78, 28)), (.35, (246, 178, 56)), (.75, (255, 232, 150)), (1, WHITE)], tines, up=(0, -.3, 1), burr=[(0, NAVY), (1, SEA)])
    b.put("Head", horn_, G.mirror(horn_), studs=False)
    tips = [beam[-1]]
    e = G.Stem(beam, .42, (0, -.3, 1), .2, .8, 5, 1.7)
    for s_, turn_, long_ in tines:
        p, t, u, d = e.at(s_)
        q = math.radians(turn_)
        w = t * math.cos(q) + u * math.sin(q) + d * .25 * np.sign(turn_)
        tips.append(p + w * long_ * e.long * .85 + t * long_ * e.long * .22)
    b.solid("CrownGlow", both(*[gem(p + Z.unit(p - at(0, .1, .3)) * .10, (0, -1, .1), 4, .30 if i == 0 else .22, .08, .08) for i, p in enumerate(tips)]), LIGHT)
    hang = tips[2] + np.array((0, 0, -.06))
    for s, tag in ((1, "L"), (-1, "R")):
        p = hang * (s, 1, 1)
        n = "Lantern" + tag
        b.part(n, "Head", "part", "sway", tuple(p))
        b.part(n + "Glow", n, "glow", glow=LIGHT)
        lamp, glow = G.split(G.place(G.lantern(1.25, GOLD, LIGHT), p, (0, -1, 0)), LIGHT)
        b.put(n, lamp, studs=False)
        b.put(n + "Glow", glow, studs=False)
        b.spot(n, p + (0, 0, -.5), n)
    b.spot("Crown", at(0, 0, 1.6), "Head")
    b.spot("Mouth", at(0, -1.55, -.35), "Jaw")

    # ---- a string of stars that winds round the tower
    b.part("Stars", "Neck", "part", "orbit", (0, -1.25, 7.0))
    b.part("StarsGlow", "Stars", "glow", glow=LIGHT)
    turns, n = 1.6, 23
    way_ = [np.array((0, -1.25, 0)) + (math.sin(q) * w, -math.cos(q) * w, z_) for q, w, z_ in zip(np.linspace(.6, .6 + 2 * math.pi * turns, n), np.linspace(4.05, 3.15, n), np.linspace(5.1, 9.7, n))]
    for i in range(0, n, 3):
        o = way_[i] - np.array((0, -1.25, way_[i][2]))
        b.solid("Stars", [hull([way_[i] + np.array(q) * .13 for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))])], METAL)     # a core of its own: without one the part is dropped and its lights stand still
        b.solid("StarsGlow", [gem(way_[i], o, 4, (.42, .26, .34)[i // 3 % 3], .11, .11)], LIGHT)

    b.part("Tail", "Body", "part", "swish", (0, 2.10, 3.65))
    tail, _, end = W.tail([(0, 2.00, 3.60), (.10, 2.95, 4.20), (.35, 3.80, 3.90), (.55, 4.25, 2.80), (.80, 5.05, 2.10)], 1.08, [(0, PEACH), (.22, APRICOT), (.45, WHITE), (.80, (190, 240, 255)), (1, SKY)], "horse", seed=6)
    b.put("Tail", tail, studs=False)
    b.spot("Tail", end, "Tail")
    return b
