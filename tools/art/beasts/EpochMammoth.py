"""EpochMammoth (Supreme): the war mammoth that carries time itself. On its back stands an hourglass as tall as a house, held by gold and circled by two tilted
hour rings; its sand glows and rises instead of falling. Four gold tusks, a coat as dark as night with golden tips, plates with the sign of the hourglass, a
trunk that ends in a spiral. One foot is raised to trample.
MOVE: it rears with trunk and tusks up and trumpets (0.34 s), tramples with the left foot (0.64 s) and the right one (0.96 s), and sweeps its four tusks from
left to right (1.25 to 1.62 s); the hour rings turn with the second stamp and come back.
EFFECT: dark blocks and stone at FootL and FootR; with the second stamp a ring of turquoise sand (64, 224, 200) and a jet of sand straight up out of Sand; gold
sparks from Tusk in the sweep; the light flares from Glass. Written in src/client/Pets/Moves/S13.luau."""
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
from beast_facets import blob, both, curve, flip, hull, loft  # noqa: E402

A = np.array
NIGHT, DUSK, BLACK = (50, 40, 64), (104, 86, 120), (22, 17, 32)
LIGHT, DARK = (64, 224, 200), (14, 12, 24)
GOLD = [(0, (128, 72, 26)), (.5, (240, 178, 58)), (1, (255, 236, 152))]
TUSK = [(0, (132, 72, 24)), (.30, (228, 158, 44)), (.75, (255, 208, 84)), (1, (255, 246, 190))]
COAT = [(0, (16, 13, 26)), (.40, (44, 35, 58)), (.66, (84, 64, 88)), (.82, (206, 146, 72)), (1, (255, 218, 120))]
PLATE = [(0, (16, 40, 56)), (.5, (28, 86, 100)), (1, (92, 190, 186))]
hide = T.coat(DUSK, NIGHT, BLACK, .9)
GLASS = [(-.50, .84), (.50, .84), (.13, 0), (.50, -.84), (-.50, -.84), (-.13, 0)]    # the sign of the hourglass


def sign(size):
    """a plate in the shape of an hourglass with glowing sand in it, looks to -Y"""
    q = [(x * size, z * size) for x, z in GLASS]
    sand = [G.solid([[(x * size, y, z * size) for x, z in p] for y in (-.10 * size, -.24 * size)], LIGHT) for p in (((-.24, .56), (.24, .56), (.06, .20), (-.06, .20)), ((-.31, -.68), (.31, -.68), (.20, -.42), (-.20, -.42)))]
    return H.join([G.plaque(q, GOLD, PLATE, .11 * size, .14 * size, .02, .05 * size, .12), *sand])


def leg(b, tag, hip, knee, foot, r, lift=0.0):
    s = 1 if hip[0] > 0 else -1
    h, k, f = (A(q, float) for q in (hip, knee, (*foot, lift)))
    up = F.skin([loft([h + (-.12 * s, 0, .35), h, h * .5 + k * .5, k, k + (k - h) * .1], [(r * .85, r * .95), (r * 1.15, r * 1.40), (r * 1.02, r * 1.18), r * .94, r * .6], 8, (0, -1, 0))], 120)
    low = F.skin([blob(k, (r * .90,) * 3), loft([k, k * .5 + f * .5 + (0, .05, .1), f + (0, 0, .55), f + (0, -.06, .02)], [r * .90, r * .86, r * 1.0, r * 1.18], 9, (0, -1, 0))], 150, .05, 1)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide))
    for a in (-54, -18, 18, 54):                            # nails of gold
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        t = A((-d[1], d[0], 0))
        b.solid("Shin" + tag, [hull([f + d * r * q + t * w * r * .26 + (0, 0, z) for q, w, z in ((.82, -1, .0), (.82, 1, .0), (1.34, -.9, 0), (1.34, .9, 0), (.90, -.8, .46), (.90, .8, .46), (1.20, -.7, .34), (1.20, .7, .34))])], lambda c, n: F.mix(G.ink(GOLD, .3), G.ink(GOLD, 1), np.clip(.4 + .6 * n[:, 2], 0, 1)))
    way = f + (0, 0, .5) - k
    if tag[0] == "F":
        p, o = G.spot(low, k * .55 + (f + (0, 0, .5)) * .45, way, 180)
        T.wear(b, "Shin" + tag, G.place(G.greave(.80, GOLD, PLATE, light=LIGHT), p + o * .02, o, -way), LIGHT)
    T.wear(b, "Shin" + tag, G.strap(low, k * .25 + (f + (0, 0, .5)) * .75, way, .24, GOLD, None, .10, 10, round_=True))
    b.spot("Foot" + tag[1] if tag[0] == "F" else "Heel" + tag[1], f + (0, -.3, .1), "Shin" + tag)


def build():
    b = F.Beast("EpochMammoth", "Supreme", 8.0, 12.0)

    # ---- body: a hill with a hump, its coat hangs to its knees
    b.part("Body", None, "part", "breathe", (0, .2, 4.0))
    body = F.skin([loft([(0, -2.2, 4.30), (0, -1.4, 4.50), (0, -.4, 4.42), (0, .7, 4.18), (0, 1.7, 3.92), (0, 2.5, 3.62), (0, 2.95, 3.35)],
                        [(1.2, 1.12), (1.62, 1.48), (1.72, 1.46, 1.45), (1.60, 1.30), (1.40, 1.15), (1.05, .90), (.60, .52)], 9, square=.88), blob((0, -1.15, 5.65), (1.05, 1.0, .62))], 270, .07, 2, True).paint(hide)
    b.put("Body", body)
    skirt = H.volume([(0, -2.3, 3.60), (0, -1.4, 3.45), (0, -.3, 3.35), (0, .9, 3.15), (0, 2.0, 3.05), (0, 3.05, 3.10)], [(1.0, .95), (1.64, 1.60), (1.80, 1.70), (1.70, 1.60), (1.42, 1.48), (.66, .90)], COAT[0][1])
    fall = lambda p, n: A((p[0] * .10, np.clip(p[1] * .08, -.12, .2), -1))         # noqa: E731
    low = [[(0, -2.45, 2.95), (1.05, -2.05, 2.70), (1.72, -.9, 2.55), (1.78, .45, 2.45), (1.54, 1.8, 2.35), (.88, 2.9, 2.50), (0, 3.15, 2.65)]]
    mid = [[(.95, -2.15, 3.70), (1.70, -1.1, 3.60), (1.78, .1, 3.45), (1.60, 1.4, 3.25), (1.1, 2.6, 3.10), (0, 3.10, 3.25)], [(1.05, -1.9, 4.70), (1.62, -.9, 4.60), (1.64, .3, 4.35), (1.45, 1.6, 4.0), (.85, 2.5, 3.8), (0, 2.9, 3.7)]]
    coat = [H.fur(skirt, low, fall, 1.80, 7, COAT, "lock", seed=3, both=True, drop=1.6, thick=.44), H.fur(skirt + body, mid, fall, 1.75, 5, COAT, "lock", seed=5, both=True, drop=.8, thick=.42, full=1.55)]
    b.put("Body", skirt, *coat, studs=False)

    leg(b, "FL", (1.12, -1.55, 3.30), (1.40, -2.45, 2.55), (1.42, -2.72), .68, 1.05)
    leg(b, "FR", (-1.12, -1.40, 3.20), (-1.26, -1.20, 1.85), (-1.28, -1.20), .68)
    leg(b, "HL", (.98, 1.95, 3.0), (1.08, 1.70, 1.75), (1.10, 2.05), .62)
    leg(b, "HR", (-.98, 1.95, 3.0), (-1.08, 1.50, 1.75), (-1.10, 1.55), .62)

    # ---- the war gear: a cloth, plates on the shoulders and haunches
    over = skirt + body
    T.wear(b, "Body", G.cloth(over, [(0, -.75, 4.1), (0, 1.75, 3.9)], 92, PLATE, GOLD, lift=.20, point=.20))
    for s in (1, -1):
        p, o = G.spot(over, (0, .48, 3.95), (0, 1, 0), s * 62)
        T.wear(b, "Body", G.place(sign(.92), p + o * .36, o), LIGHT)
        p, o = G.spot(over, (0, -1.55, 4.1), (0, 1, 0), s * 66)
        T.wear(b, "Body", G.place(G.pauldron(1.05, GOLD, PLATE, 3, spike=TUSK), p + o * .30, o + A((0, -.35, .1))))
    # the seat of the hourglass
    base = A((0, .42, 5.62))
    ring8 = lambda k, z: base + A([(math.sin(a) * k, math.cos(a) * k, z) for a in (np.arange(8) + .5) * math.pi / 4])      # noqa: E731
    T.wear(b, "Body", G.solid([ring8(1.42, -.55), ring8(1.62, -.12), ring8(1.72, .10), ring8(1.50, .20), ring8(1.36, .20)], lambda i, k: G.ink(GOLD if i in (1, 2) else PLATE, (.4, .5, .75, .95, .4, .5)[i + 1], 1 - .07 * (k % 2))))
    for a in range(8):
        q = (a + .5) * math.pi / 4
        d = A((math.sin(q), math.cos(q), 0))
        T.wear(b, "Body", G.fin(base + d * 1.55 + (0, 0, .05), d * .55 + A((0, 0, 1)), d, .80, .20, GOLD, "scale", .5))

    # ---- the hourglass, its rings and the sand that rises out of it
    high = 3.75
    b.part("Glass", "Body", "part", "follow", tuple(base))
    T.wear(b, "Glass", G.place(T.hourglass(high, 1.12, GOLD, LIGHT, pillars=6, n=12), base + (0, 0, .18)), LIGHT)
    T.wear(b, "Glass", G.place(T.cog((0, 0, 0), (0, 0, 1), .80, 10, .12, GOLD, 0), base + (0, 0, .30 + high)))
    for name, r, tilt, z in (("Halo", 1.72, (16, 8, 0), .54), ("Halo2", 2.12, (-13, -15, 0), .50)):
        c = base + (0, 0, .18 + high * z)
        ax = F.turn(tilt) @ A((0, 0, 1.0))
        b.part(name, "Glass", "part", "spin", tuple(c))
        T.wear(b, name, T.ring(c, ax, r, .11, .15, GOLD, 18))
        T.wear(b, name, T.strokes(c, ax, r - .12, r + .24, 12, .060, LIGHT, .10, both=True), LIGHT)
    top = base + (0, 0, high + .75)
    b.part("Crown", "Glass", "glow", "float", tuple(top), LIGHT)
    for i, (x, y, z, k) in enumerate(((0, 0, .45, .40), (.48, .12, .10, .24), (-.44, .20, .30, .28), (.12, -.46, .02, .20), (-.20, .42, .92, .18), (.30, -.10, 1.12, .15))):        # sand in grains like cut stones
        b.solid("Crown", [loft([top + (x, y, z - k), top + (x, y, z), top + (x, y, z + k)], [0, k * .62, 0], 5, (0, 1, 0))], LIGHT)

    # ---- two banners behind it, with our star
    for s in (1, -1):
        still, lit = G.split(G.place(G.banner(3.3, 1.15, 1.75, G.ink(PLATE, .5), GOLD, light=LIGHT), (.95 * s, 2.55, 4.05), (0, -1, 0), (.34 * s, .50, 1)), LIGHT)
        n = "Banner" + ("L" if s > 0 else "R")
        b.part(n, "Body", "part", "twitch", (.95 * s, 2.55, 4.10))
        b.put(n, still, studs=False)
        b.part(n + "Glow", n, "glow", glow=LIGHT)
        b.put(n + "Glow", lit, studs=False)

    # ---- head: lowered behind its tusks
    P = E.Frame((0, -2.65, 5.15), 1.72, (8, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P.at((0, .30, -.05))))
    skull = hull([(.36, .42, .90), (.38, -.24, 1.0), (.62, .10, .55), (.64, -.42, .36), (.66, .42, -.10), (.60, -.54, -.14), (.48, .42, -.50), (.44, -.48, -.46), (.30, -.56, .60)], True)
    root = hull([(.30, -.40, .40), (.26, -.92, .10), (.36, -.62, -.22), (.26, -.94, -.26), (.30, -.44, -.44)], True)
    socket = blob((.44, -.62, -.24), (.28, .34, .32), (20, 0, 0))
    brow = hull([(.10, -.58, .44), (.14, -.80, .32), (.60, -.54, .46), (.80, -.08, .56), (.72, -.42, .24), (.16, -.76, .20), (.42, -.18, .60)])
    neck = loft([P.at((0, .95, -.10)), P.at((0, .45, -.12)), P.at((0, .05, -.10))], [(1.10, 1.20), (1.05, 1.15), (.80, .85)], 8)
    head = F.skin(P(skull, root, *both(socket, brow)) + [neck], 400, .055, 1, True).paint(hide)
    E.eyes(b, head, P, (.50, -.60, .10), (-.60, .78, -.10), DARK, LIGHT, BLACK, .92)
    b.put("Head", head)
    T.wear(b, "Head", H.fur(head, [[P.at((.0, .44, .58)), P.at((.56, .36, .48))], [P.at((0, .14, .94)), P.at((.46, .12, .78)), P.at((.64, .08, .42))]], lambda p, n: A((p[0] * .9, .35, -.75)), 1.35, 3, COAT, "lock", seed=8, both=True, thick=.46, full=1.55))
    # a mask of gold and dark steel with a blade on top and the hourglass on the brow
    T.wear(b, "Head", G.place(G.brow(1.18, GOLD, PLATE, light=LIGHT), P.at((0, -.66, .60)), P.to((0, -1, .36))), LIGHT)
    for x, z, ln in ((0, .96, 1.55), (.26, .86, 1.10), (-.26, .86, 1.10)):
        T.wear(b, "Head", G.fin(P.at((x, -.18, z)), P.to((x * 1.3, .25, 1)), P.to((0, 1, 0)), ln, .30, TUSK, "plate", .34))
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.60, .10, .46), (.62, .24, -.12), (1.12, .40, .66), (1.46, .55, .10), (1.18, .54, -.58), (.70, .36, .44), (1.18, .64, .10), (.74, .42, -.34)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(P.at((.62 * s, .15, .15))))
        b.put("Ear" + tag, F.bare(P(e if s > 0 else flip(e))).paint(hide))
        for k in (0, 1):
            T.wear(b, "Ear" + tag, T.ring(P.at(((1.24 - .10 * k) * s, .56, -.40 - .22 * k)), P.to((s, -.2, .3)), .17 * P.k * .6, .05, .06, GOLD, 8))

    # ---- the trunk: three parts, gold rings, and at its end a spiral
    line = curve([P.at(q) for q in ((0, -.74, -.05), (0, -1.12, -.62), (0, -1.26, -1.22), (0, -1.62, -1.66), (0, -2.12, -1.56), (0, -2.26, -1.10), (0, -1.96, -.86), (0, -1.74, -1.08))], 14)
    r = np.linspace(.66, .20, 15)
    up = None
    for name, i0, i1 in (("Trunk", 0, 4), ("Trunk2", 4, 8), ("Trunk3", 8, 14)):
        b.part(name, up or "Head", "part", "trunk", tuple(line[i0]))
        b.put(name, F.skin([blob(line[i0], (r[i0] * .96,) * 3), loft(line[i0:i1 + 1], [(q, q * 1.02) for q in r[i0:i1 + 1]], 8, (1, 0, 0))], 110, .045, 1).paint(hide))
        for i in range(i0, i1):
            q, t = line[i] * .5 + line[i + 1] * .5, T.unit(line[i + 1] - line[i])
            w, gold = (r[i] + r[i + 1]) / 2, i in (1, 3, 5, 7)
            b.solid(name, [loft([q - t * .12, q, q + t * .12], [w * .97, w * (1.20 if gold else 1.10), w * .97], 8, (1, 0, 0))], (lambda c, n: F.mix(G.ink(GOLD, .3), G.ink(GOLD, 1), np.clip(.5 + .5 * n[:, 2], 0, 1))) if gold else (lambda c, n: F.mix(BLACK, DUSK, .45 + .45 * n[:, 2])))
        up = name
    b.spot("Trunk", line[-1], "Trunk3")

    # ---- four tusks of gold, cuffs of dark steel with a light in each
    b.part("Tusks", "Head", "face")
    b.part("TusksGlow", "Head", "glow", glow=LIGHT)
    for path, w in (([(.48, -.62, -.20), (.96, -1.05, -.78), (1.36, -1.80, -.98), (1.42, -2.70, -.62), (1.08, -3.25, .22)], .235), ([(.36, -.60, -.42), (.62, -.92, -1.08), (.86, -1.50, -1.52), (.88, -2.20, -1.50), (.66, -2.76, -1.02)], .175)):
        path = [P.at(q) for q in path]
        g = H.join([G.horn(path, w * P.k, TUSK, 0, P.to((0, .4, -1)), .20, .9, socket=DUSK), G.cuffs(path, w * P.k, (.24, .44), .055, PLATE, P.to((0, .4, -1)), .20, .9, light=LIGHT)])
        for m in (g, H.mirror(g)):
            still, lit = G.split(m, LIGHT)
            b.put("Tusks", still, studs=False)
            b.put("TusksGlow", lit, studs=False)
    b.spot("Tusk", P.at((1.08, -3.25, .22)), "Head")
    b.part("Jaw", "Head", "part", "snap", tuple(P.at((0, -.2, -.45))))
    chin = P(hull([(.34, -.05, -.42), (.30, -.10, -.76), (.22, -.90, -.64), (.10, -1.06, -.64), (.13, -.86, -.84)], True))
    b.put("Jaw", F.skin(chin, 70, .05, 1, True).paint(hide))
    b.put("Jaw", H.row(F.bare(chin), [P.at((0, -.86, -.84)), P.at((.30, -.25, -.76))], (0, .05, -1), 2, 1.5, COAT, seed=4, both=True, drop=1.4)[0], studs=False)

    b.part("Tail", "Body", "part", "swish", (0, 2.9, 3.70))
    b.put("Tail", H.tail([(0, 2.8, 3.75), (0, 3.45, 3.60), (0, 3.75, 2.70), (0, 3.70, 1.60)], .36, COAT, "horse")[0], studs=False)
    b.spot("Glass", base + (0, 0, high / 2), "Glass")
    b.spot("Sand", base + (0, 0, high + .45), "Glass")
    b.spot("Mouth", P.at((0, -1.0, -.5)), "Head")
    return b
