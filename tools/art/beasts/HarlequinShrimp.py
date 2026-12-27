"""HarlequinShrimp (Supreme): the undefeated champion of the reef. A mantis shrimp that rears up like a boxer, both hammer fists before its chest, eyes on
armoured stalks, plate behind plate in lime and orange, and a tail that opens like a painted fan. The gold belt round its waist has never changed its owner.
MOVE: it bounces twice on its legs (0 to 0.4 s), left fist (0.45 s), right fist (0.65 s), pulls both back as far as they go (0.7 to 1.1 s) and strikes with both
at once (1.15 s); it stands with raised fists and the tail fan wide open (1.3 to 2.0 s).
EFFECT: each punch flashes: a white bubble ring opens at FistL or FistR and collapses to a point with a four-pointed white star (0.15 s); at the double punch the
ring is as tall as the creature, lime and orange block shards fly out of it and a shock ring runs over the ground."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s15_sea as Y  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import curve, gem, horn, hull, loft, ramp, window  # noqa: E402

import _insect as I  # noqa: E402

LIME, LEMON, MOSS = (138, 236, 74), (212, 255, 132), (40, 150, 70)
FIRE, PEACH, RUST = (255, 118, 34), (255, 176, 84), (186, 52, 36)
TEAL, DEEP, INK = (24, 120, 134), (12, 62, 88), (12, 24, 52)
WHITE, GLOW = (255, 255, 255), (214, 255, 246)
green = X.shade(LEMON, LIME, MOSS)
fire = X.shade(PEACH, FIRE, RUST)
flesh = X.shade(TEAL, (18, 92, 112), DEEP)
bone = X.shade(WHITE, (240, 246, 240), (170, 190, 200))
FAN = [(0, DEEP), (.30, TEAL), (.52, LIME), (.74, LEMON), (.80, FIRE), (1, PEACH)]
FAN2 = [(0, RUST), (.40, FIRE), (.70, PEACH), (.76, TEAL), (1, DEEP)]


def spots(b, part, skin, places, q):
    """white spots with a dark rim, as on the real one"""
    comb = Hr.Comb(skin)
    for p in places:
        a, o = comb.near(p)
        ring = np.linspace(0, 2 * math.pi, 7)[:-1]
        x, y, _ = Y.axes(o, (0, .1, 1))
        for k, col, h in ((1.0, INK, .02), (.62, WHITE, .045)):
            base = [a + (x * math.cos(t) + y * math.sin(t)) * q * k for t in ring]
            b.solid(part, [hull([v + o * e for v in base for e in (-.05, h)])], col)


def fist(b, tag, s):
    """an arm folded like a boxer's: shoulder plate, forearm, the hammer"""
    v = lambda *p: np.array(p, float) * (s, 1, 1)                                                              # noqa: E731
    dy = 0 if s > 0 else -.38                               # the R fist is a little ahead
    sh, el, wr = v(1.02, -1.0, 4.70), v(2.22, -1.35, 3.72), v(2.02, -2.30 + dy, 4.72)
    b.part("Arm" + tag, "Body", "part", "snap", tuple(sh))
    b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=GLOW)
    n = "Arm" + tag
    b.solid(n, [loft([sh - v(.3, 0, -.05), sh, sh * .5 + el * .5, el], [.40, .52, .46, .40], 8), I.ball(el, .50), loft([el, el * .5 + wr * .5, wr], [.42, .58, .50], 8, (0, 1, 0))], flesh)
    for a, z, q, up in ((sh, el, .66, v(.5, -.3, 1)), (el, wr, .66, v(1, -.2, -.3))):
        b.put(n, Y.tergite(a * .55 + z * .45, z - a, up, q * .92, q * .98, np.linalg.norm(z - a) * .82, green, fire, .1), studs=False)
        f = G.fin(a * .4 + z * .6 + Y.unit(up) * q * .92, Y.unit(up) + Y.unit(z - a) * .5, z - a, .62, .24, [(0, RUST), (.5, FIRE), (1, WHITE)], "blade")
        b.put(n, f, studs=False)
    # the hammer: a block of chitin, narrow behind, a round striking face
    d = Y.unit(v(-.10, -1, .16))
    x, y, _ = Y.axes(d)
    c = wr + d * .55 + np.array((0, 0, .10))
    prof = [(-.62, .46, .50), (-.25, .86, .92), (.35, 1.02, 1.08), (.80, .96, 1.00), (1.10, .70, .74), (1.20, .40, .42)]
    ham = F.skin([loft([c + d * f for f, _, _ in prof], [(a, z) for _, a, z in prof], 10, (0, 0, 1), square=.86)], 200, .05, 1).paint(fire)
    b.put(n, ham)
    spots(b, n, ham, [c + d * f + x * a + y * z for f, a, z in ((.1, s * 1.1, .35), (.45, s * 1.1, -.30), (-.05, s * .9, -.5), (.2, s * .55, 1.1), (.55, -s * .2, 1.1), (.0, -s * .35, 1.0))], .17)
    b.solid(n, [M.hoop(c + d * 1.02, d, .74, .10, .12, 12, bevel=1)], bone)                                     # the ring of the striking face
    b.solid(n + "Glow", [gem(c + d * 1.16, d, 6, .58, .30, .14)], GLOW)
    b.solid(n, [M.hoop(c - d * .48, d, .62, .10, .13, 10, bevel=1), M.hoop(c - d * .24, d, .80, .07, .08, 10, bevel=1)], X.shade((255, 236, 150), (250, 190, 60), (180, 106, 34)))
    for i, a in enumerate((-50, 0, 50)):                    # knuckles
        o = y * math.cos(math.radians(a)) + x * math.sin(math.radians(a))
        b.put(n, G.fin(c + d * .62 + o * .92, o + d * .30, d, .50 if i == 1 else .38, .24, [(0, RUST), (.5, PEACH), (1, WHITE)], "scale", .6), studs=False)
    b.spot("Fist" + tag, c + d * 1.3, n)


def build():
    b = F.Beast("HarlequinShrimp", "Supreme", 8.0, 12.0)
    b.part("Body", None, "part", "breathe", (0, .6, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    line = curve([(0, -1.05, 5.25), (0, -.72, 4.40), (0, -.10, 3.40), (0, .85, 2.55), (0, 1.95, 2.12), (0, 3.05, 2.08), (0, 3.95, 2.45)], 12)
    wide = np.interp(np.arange(13), (0, 3, 6, 9, 12), (.84, 1.16, 1.12, 1.02, .66))
    body = F.skin([loft(line, [(w, w * .86) for w in wide], 9, (0, 1, .3))], 260, .06, 2, True).paint(flesh)
    b.put("Body", body)
    # ---- the front: broad plates of the belly, light between them
    front = [line[i] for i in range(0, 8)]
    down = lambda i: np.cross(front[min(i + 1, 7)] - front[i], (1, 0, 0)) * (1 if np.cross(front[min(i + 1, 7)] - front[i], (1, 0, 0))[1] < 0 else -1)         # noqa: E731
    b.solid("BodyGlow", F.scutes(front[:6], wide[:8] * .74, wide[:8] * .74, down, .06), GLOW)
    for i in range(5):
        a, z = front[i], front[i + 1]
        o = Y.unit(down(i))
        t = Y.unit(z - a)
        w = wide[i]
        b.solid("Body", [hull([p + np.array((x * w, 0, 0)) + o * w * q for p, k in ((a + (z - a) * .10, .92), (z - (z - a) * .06, 1.0)) for x, q in ((-.80 * k, .56), (.80 * k, .56), (-.52 * k, .98), (.52 * k, .98))] + [z + t * .10 + o * w * 1.06])], X.shade((255, 226, 160), PEACH, FIRE) if i % 2 else bone)
    # ---- the back: ring behind ring
    for i in range(1, 12):
        t = Y.unit(line[min(i + 1, 12)] - line[i - 1])
        up = np.cross((1, 0, 0), t)
        up = up if up @ np.array((0, .7, .7)) > 0 else -up
        b.put("Body", Y.tergite(line[i], t, up, wide[i] * 1.12, wide[i] * 1.14, np.linalg.norm(line[1] - line[0]) * 1.12, green if i % 3 else X.shade((90, 200, 200), TEAL, DEEP), fire, .30, .08), studs=False)
    crest = [line[i] + Y.unit((0, .8, .8)) * wide[i] * 1.25 for i in range(2, 12)]
    k = F.bare([loft(line, [w * 1.18 for w in wide], 8, (0, 1, .3))])
    solid, lit = G.split(G.crest(k, crest, 7, 1.15, [(0, RUST), (.45, FIRE), (1, (255, 226, 150))], "blade", lean=.6, rise=(.8, 1, .7), light=GLOW), GLOW)
    b.put("Body", solid, studs=False)
    b.put("BodyGlow", lit, studs=False)
    for i, (a, q) in ((2, (38, .17)), (3, (66, .13)), (4, (30, .15)), (7, (44, .17)), (8, (72, .13)), (9, (34, .14)), (10, (58, .12))):       # its spots run on down the back
        for s in (1, -1):
            t = Y.unit(line[i + 1] - line[i - 1])
            u = np.cross((1, 0, 0), t)
            u = u if u @ np.array((0, .7, .7)) > 0 else -u
            o = Y.unit(u * math.cos(math.radians(a)) + np.array((s * 1.0, 0, 0)) * math.sin(math.radians(a)))
            c = line[i] + o * wide[i] * 1.13
            x, y, _ = Y.axes(o, tuple(t))
            for big, col, h in ((1.0, INK, .05), (.62, WHITE, .085)):
                b.solid("Body", [hull([c + (x * math.cos(g) + y * math.sin(g)) * q * big + o * e for g in np.linspace(0, 2 * math.pi, 7)[:-1] for e in (-.10, h)])], col)
    # ---- the belt of the champion
    mid = line[5]
    wa = Y.unit(line[6] - line[4])
    belt = G.strap(k, mid, wa, .46, [(0, INK), (1, (50, 60, 120))], G.GOLD, .10, 16)
    b.put("Body", belt, studs=False)
    o = Y.unit(np.cross(wa, (1, 0, 0)))
    o = o if o[1] < 0 else -o
    p = mid + o * wide[5] * 1.22
    med = Hr.join([G.plaque([(.86 * math.sin(a) * q, .72 * math.cos(a) * q) for i, a in enumerate(np.linspace(0, 2 * math.pi, 17)[:-1]) for q in (1.0 if i % 2 == 0 else .86,)], G.GOLD, [(0, (150, 24, 60)), (1, (226, 60, 80))], .11, .14, .12, bend=.12),
                   G.place(Y.seastar((0, 0, 0), (0, -1, 0), .46, G.GOLD), (0, -.22, 0))])
    solid, lit = G.split(Hr.join([med, G.place(G.stone(.13, GLOW), (0, -.36, 0))]), GLOW)
    b.put("Body", G.place(solid, p, o, (0, 0, 1)), studs=False)
    b.put("BodyGlow", G.place(lit, p, o, (0, 0, 1)), studs=False)
    for s in (1, -1):
        q, w = G.spot(k, mid, wa, 180 + 62 * s, .46)
        b.put("Body", G.place(G.plaque([(-.24, .24), (.24, .24), (.24, -.24), (-.24, -.24)], G.GOLD, [(0, (150, 24, 60)), (1, (226, 60, 80))], .06, .10, .06), q + w * .06, w, -wa), studs=False)

    # ---- six legs of fire
    for tag, up, hip, knee, foot, r in (("F", None, (.62, .55, 2.45), (1.95, .15, 2.75), (2.55, -.35, 0), .27), ("M", "F", (.66, 1.55, 2.05), (2.10, 1.55, 2.55), (2.78, 1.55, 0), .26), ("H", None, (.60, 2.60, 1.95), (1.90, 3.0, 2.40), (2.45, 3.55, 0), .25)):
        for s, side in ((1, "L"), (-1, "R")):
            h, kn, f = (tuple(np.array(q) * (s, 1, 1)) for q in (hip, knee, foot))
            if up:
                b.part("Leg" + tag + side, "Leg" + up + side, "part", "leg", h)
                b.part("Shin" + tag + side, "Leg" + tag + side, "part", "shin", kn)
            I.leg(b, tag + side, h, kn, f, r, flesh, fire, bone, 1, not up)

    # ---- head: a wedge under a beak plate, two mandibles, stalks with eyes that see everything
    H = E.Frame((0, -1.28, 5.62), 1.12, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .3, -.1))))
    head = F.skin(H(hull([(.72, .55, .30), (.80, .25, -.30), (.62, -.35, .42), (.70, -.42, -.20), (.36, -.80, .22), (.40, -.78, -.25), (.50, .60, -.55)], True)), 170, .045, 1, True).paint(green)
    head.mark([window(H.at((0, -.8, -.12)), (0, 1, 0), [(-.36, .08), (0, .20), (.36, .08), (.22, -.30), (0, -.36), (-.22, -.30)], deep=.5, size=1.12)], INK, False)
    b.put("Head", head)
    b.solid("Head", H(*E.row((.05, -.84, .06), (.30, -.80, .0), 3, (.20, .14), .05), *E.row((.05, -.84, -.40), (.20, -.82, -.34), 2, (.16, .12), .05, 1)), WHITE)
    b.put("Head", Y.tergite(H.at((0, .02, .22)), H.to((0, 1, .20)), (0, 0, 1), 1.02, .62, 1.35, green, fire, .25), studs=False)
    b.solid("Head", H(hull([(.26, -.20, .66), (.18, -.95, .44), (.05, -1.42, .30), (.30, -.30, .46), (.16, -.95, .30), (.06, .10, .88)], True)), fire)       # the beak plate
    b.put("Head", G.fin(H.at((0, -.30, .72)), H.to((0, .55, 1)), H.to((0, 1, 0)), .95, .30, [(0, RUST), (.5, FIRE), (1, WHITE)], "blade"), studs=False)
    hinge = (0, -.45, -.12)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    for s in (1, -1):                                       # mandibles: hooked, with teeth on the inside
        b.solid("Jaw", H(horn([(.42 * s, -.50, -.14), (.62 * s, -.98, -.30), (.42 * s, -1.38, -.42), (.06 * s, -1.50, -.46)], .22, 6, 5, up=(0, 0, 1), flat=.8, full=.55)), fire)
        b.solid("Jaw", H(*[horn([(x * s, y, -.40), (x * s * .55, y - .02, -.45)], .07, 4, 1, up=(0, 0, 1), full=0) for x, y in ((.44, -1.05), (.36, -1.22), (.24, -1.36))]), WHITE)
        b.solid("Jaw", H(loft([(.20 * s, -.62, -.40), (.34 * s, -.95, -.78), (.26 * s, -1.05, -1.20), (.10 * s, -1.22, -1.42)], [.10, .12, .08, .02], 5, (0, 1, 0))), green)       # feelers below the mouth
    eyes = F.Skin([], [])
    for s, tag in ((1, "L"), (-1, "R")):
        a, z = H.at((.44 * s, -.42, .46)), H.at((.92 * s, -.92, 1.12))
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(a))
        b.part("Ear" + tag + "Face", "Ear" + tag, "face")
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=GLOW)
        b.solid("Ear" + tag, [loft([a, a * .6 + z * .4, a * .15 + z * .85], [.20, .15, .22], 7, (0, 1, 0))], fire)
        d = Y.unit((-.20 * s, -1, -.02))
        x, y, _ = Y.axes(d, (.38 * s, 0, 1))
        ball = loft([z + y * q for q in (-.52, -.34, .0, .34, .52)], [(.26, .24), (.40, .38), (.44, .42), (.40, .38), (.26, .24)], 9, d)
        b.solid("Ear" + tag, [ball], X.shade((60, 72, 130), (30, 36, 84), INK))
        slit = [(-.36, -.17), (-.02, -.19), (.30, .02), (.37, .24), (.05, .13)]                      # a slanted slit of light, low inside, high outside
        t = F.bare([hull([z + x * u * s * k + y * v * k + d * e for u, v in slit for e, k in ((.28, 1.0), (.47, .80))])])
        eyes.q += t.q
        b.solid("Ear" + tag, [hull([z + x * u + y * v + d * e for u, v, e in ((-.54 * s, .0, .56), (.50 * s, .42, .44), (-.36 * s, .34, .40), (.30 * s, .72, .20), (.74 * s, .78, -.10), (-.34 * s, .44, -.36), (.40 * s, .66, -.44), (-.52 * s, .12, .1), (.56 * s, .36, -.1), (1.0 * s, .92, -.55))])], green)      # its brow
    eyes.c = [np.array(GLOW, float)] * len(eyes.q)
    for s, tag in ((1, "L"), (-1, "R")):
        x = [i for i, q in enumerate(eyes.q) if q.mean(0)[0] * s > 0]
        b.put("Ear" + tag + "Glow", F.Skin([eyes.q[i] for i in x], [eyes.c[i] for i in x]))
    Y.lids(b, eyes, MOSS, {"L": "EarL", "R": "EarR"})
    # feelers: two broad oars and two long whips on each side
    for s, tag in ((1, "L"), (-1, "R")):
        side = (lambda q: q) if s > 0 else G.mirror
        b.part("Feel" + tag, "Head", "part", "wave", tuple(H.at((.60 * s, -.30, .05))))
        oar = G.fin(H.at((.62, -.32, .0)), H.to((1, .05, .30)), H.to((0, .6, -1)), 1.75, .46, FAN2, Y.PADDLE, .22, edge=WHITE)
        b.put("Feel" + tag, side(oar), studs=False)
        for q in (1.0, .74):
            w = [H.at((.30, -.72, .30)), H.at((.70 * q, -1.55, 1.0 * q)), H.at((1.7 * q, -1.7, 2.2 * q)), H.at((2.9 * q, -.7, 2.9 * q)), H.at((3.6 * q, .6, 2.7 * q))]
            t = F.bare([loft(curve(w, 10), np.linspace(.085, .02, 11), 5, (0, 1, 0))]).paint(lambda c, n: ramp([(0, RUST), (.5, FIRE), (1, LEMON)], np.linalg.norm(c - w[0], axis=1) / 4.0))
            b.put("Feel" + tag, side(t), studs=False)
    fist(b, "L", 1)
    fist(b, "R", -1)

    # ---- the tail: a painted fan
    e = line[12]
    b.part("Tail", "Body", "part", "swish", tuple(e))
    b.part("TailGlow", "Tail", "glow", glow=GLOW)
    d = Y.unit((0, .42, .92))
    n = Y.unit((0, -.92, .42))                              # its painted side looks forward and up
    x = np.array((1.0, 0, 0))
    b.solid("Tail", [loft([e - d * .4, e, e + d * .5], [(.52, .46), (.56, .46), (.40, .24)], 8, n)], flesh)
    for i, (a, long, w, cols) in enumerate(((80, 2.9, .74, FAN2), (48, 3.6, .90, FAN), (20, 3.4, .72, FAN2))):
        for s in (1, -1):
            r = math.radians(a) * s
            w_ = d * math.cos(r) + x * math.sin(r)
            f = G.fin(e + w_ * .15 - n * (.10 + .07 * (2 - i)), w_, np.cross(w_, n), long, w, cols, Y.PADDLE, .14, edge=WHITE)
            b.put("Tail", f, studs=False)
            c = e + w_ * long * .60 - n * (.10 + .07 * (2 - i))
            for k in (1, -1):                               # an eye on every blade
                b.solid("Tail", [gem(c + n * k * .07, n * k, 6, .32, .26, .06)], INK)
                b.solid("TailGlow", [gem(c + n * k * .10, n * k, 4, .22, .09, .07)], GLOW)
            if i < 2:
                b.put("Tail", G.fin(e + w_ * long * .92 - n * .1, w_, np.cross(w_, n), .55, .15, [(0, RUST), (1, WHITE)], "leaf", .5), studs=False)
    b.put("Tail", G.fin(e + n * .08, d, x, 3.55, .66, [(0, MOSS), (.5, LIME), (.8, LEMON), (.82, FIRE), (1, PEACH)], Y.PADDLE, .34, edge=WHITE), studs=False)
    b.put("Tail", *[G.fin(e + d * 3.2 + x * q * .32, d + x * q * .35, x, .70 - .18 * abs(q), .15, [(0, RUST), (1, WHITE)], "leaf", .5) for q in (-1, 0, 1)], studs=False)
    b.spot("Tail", e + d * 3.7, "Tail")

    b.part("Planet", "Body", "glow", "orbit", (0, .4, 3.6), GLOW)              # bubbles that circle the champion
    for a, z, r, q in ((.3, 1.4, 3.3, .24), (1.9, .2, 3.5, .16), (3.3, 1.9, 3.2, .20), (4.8, .6, 3.6, .28)):
        c = np.array((r * math.sin(a), .4 - r * math.cos(a), 3.6 + z))
        b.solid("Planet", Y.bubble(c, q, (math.sin(a), -math.cos(a), .1), 8), GLOW)
    b.spot("Mouth", H.at((0, -1.4, -.4)), "Head")
    return b
