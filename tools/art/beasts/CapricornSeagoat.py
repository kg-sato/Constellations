"""CapricornSeagoat (Eternal): the goat that climbs out of the sea. It rears on its own coiled dragon-fish tail, hooves in the air, breakers for a mane; two
horns like scimitars, notched for every year, sweep back over its whole body.

MOVE: it coils down behind its own wave (0.0 to 0.5 s), surges up to its full height, hooves beating twice (0.5 to 1.2 s), tosses the horns in a wide half circle
(1.2 to 1.7 s) and sinks back onto its tail (to 2.4 s).
EFFECT: a wave in three steps (deep teal 12, 96, 120; 40, 196, 176; white foam) rises under Belly at 0.5 s, carries it and breaks forwards at 1.2 s; at the toss the
notches of the horns light up from root to tip (170, 120, 255) and throw a crescent of violet drops from HornL to HornR; the stars on its tail blink in turn."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _face as H  # noqa: E402
import _gear as G  # noqa: E402
import _hair as W  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import _s8_hoof as hoofs  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, move, window  # noqa: E402

TEAL, AQUA, DEEP, ABYSS = (22, 160, 150), (96, 232, 206), (10, 92, 112), (8, 44, 74)
WHITE, MIST = (246, 254, 252), (160, 204, 222)
VIOLET, LILAC = (124, 78, 226), (206, 178, 255)
LIGHT = (160, 96, 255)
WAVE = [(0, ABYSS), (.28, DEEP), (.55, TEAL), (.78, AQUA), (.86, WHITE), (1, WHITE)]
HORN = [(0, (58, 46, 112)), (.35, (120, 96, 190)), (.75, (214, 204, 246)), (1, (255, 255, 255))]
SILVER = [(0, (92, 116, 160)), (.5, (190, 214, 236)), (1, (255, 255, 255))]
FIN = [(0, DEEP), (.45, TEAL), (.78, (120, 110, 236)), (1, LILAC)]


def scale(c, n):
    """sea green above, paler where it turns under"""
    return mix(mix(TEAL, AQUA, np.clip(n[:, 2], 0, 1) * .7), DEEP, np.clip(-n[:, 2] * .9, 0, 1))


def coat(c, n):
    """white in front, wet and green towards the belly"""
    white = mix(WHITE, MIST, np.clip(.32 - .7 * n[:, 2], 0, 1))
    return mix(white, scale(c, n), np.clip((3.55 - c[:, 2] + .5 * np.sin(c[:, 1] * 3)) / .06, 0, 1))


def white(c, n):
    return mix(WHITE, MIST, np.clip(.32 - .7 * n[:, 2], 0, 1))


def breaker(root, back, up, long, wide):
    """one wave: a full body of water that rises on its back, bends over and breaks, white along its lip; it ends in a point at both sides -> Skin"""
    root, b_, u = np.array(root, float), Z.unit(back), np.array(up, float)
    u = Z.unit(u - b_ * (u @ b_))
    s = np.cross(b_, u)
    cut = [(-.30, -.22), (.08, .30), (.46, .72), (.88, .94), (1.24, .84), (1.42, .46), (1.16, .60), (.96, .50), (.88, .22), (1.06, -.22)]
    tint = [(.06, .9), (.36, .95), (.68, 1.04), (.95, 1), (1, .96), (.80, .92), (.62, .80), (.40, .72), (.20, .72), (0, .5)]
    ring = lambda x, k, drag: [root + (b_ * (a * k + drag) + u * c * k) * long + s * wide * x for a, c in cut]          # noqa: E731
    rows = [root + (b_ * .10 - u * .20) * long + s * wide, ring(.50, .72, -.06), ring(.0, 1.0, .08), ring(-.50, .80, -.03), root + (b_ * .10 - u * .20) * long - s * wide]
    return G.solid(rows, lambda i, k: G.ink(WAVE, tint[k][0], tint[k][1]))


def foreleg(b, tag, s, lift):
    """a leg that beats the air: made standing, then turned about shoulder and knee"""
    hip, knee = np.array((.66 * s, -1.05, 4.05)), np.array((.86 * s, -1.95, 3.60 + lift))
    up = F.skin([loft([hip + (-.1 * s, .1, .45), hip, hip * .5 + knee * .5, knee, knee + (knee - hip) * .1], [(.36, .46), (.48, .60), (.38, .44), .31, .18], 8, (0, 0, 1))], 170)
    low, _, feet = hoofs.limb(hip, knee, knee + (0, -.02, -.80), (.88 * s, -2.05, knee[2] - 1.62), ((.4, .5), .31, .21), (100, 200), w=.66, l=.84, h=.46)[1], None, hoofs.hoof(.88 * s, -2.05, .66, .84, .46)
    turn_ = (-38 if s > 0 else -14, 0, 0)
    spin = lambda q: (q - knee) @ F.turn(turn_).T + knee                                                          # noqa: E731
    low.q = [spin(q) for q in low.q]
    b.part("Arm" + tag, "Body", "part", "wave", tuple(hip))
    b.part("Fore" + tag, "Arm" + tag, "part", "wave", tuple(knee))
    b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", glow=LIGHT)
    b.put("Arm" + tag, up.paint(white))
    b.put("Fore" + tag, low.paint(white))
    b.solid("Fore" + tag, [(spin(q[0] + (0, 0, knee[2] - 1.62)), q[1]) for q in feet], Z.tone((84, 60, 150), LILAC, .5))
    # feathers of foam over the hoof, a silver guard on the knee
    ankle = spin(np.array([(.88 * s, -1.96, knee[2] - 1.0)]))[0]
    d = Z.unit(spin(np.array([(.88 * s, -1.96, knee[2] - 2.0)]))[0] - ankle)
    ring = Z.Ground(low)
    for a in range(5):
        o = np.array((math.sin(a * 1.2566), 0, 0)) + np.cross(d, (1, 0, 0)) * math.cos(a * 1.2566)
        b.put("Fore" + tag, W.feather(ankle + o * .14, d + o * .55, .62, .20, [(0, MIST), (.5, WHITE), (1, AQUA)], o, shape="covert", thick=.4), studs=False)
    g = G.place(G.greave(.40, SILVER, [(0, ABYSS), (.5, DEEP), (1, TEAL)], light=LIGHT), knee + np.array((0, -.30, .06)), spin(knee + np.array([(0, -1, .1)]))[0] - knee, spin(knee + np.array([(0, .1, 1)]))[0] - knee)
    solid, glow = G.split(g, LIGHT)
    b.put("Fore" + tag, solid, studs=False)
    b.put("Fore" + tag + "Glow", glow, studs=False)
    b.spot("Hoof" + tag, spin(np.array([(.88 * s, -2.2, knee[2] - 1.55)]))[0], "Fore" + tag)
    del ring


def sail(b, tag, s):
    """a fin like a wing behind the shoulder: bones, a skin of sea and violet, a light at every tip"""
    root = np.array((.70, .10, 3.55))
    tips = [(2.05, -.10, 5.55), (2.90, 1.05, 4.85), (2.85, 1.90, 3.75), (1.85, 2.00, 2.70)]
    roots = [root + (0, .17 * i - .1, .12 - .21 * i) for i in range(4)]
    b.part("Wing" + tag, "Body", "part", "flap", tuple(root * (s, 1, 1)))
    b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
    q = G.sail(roots, tips, .09, FIN, [(0, ABYSS), (.5, DEEP), (1, AQUA)], sag=.22, dots=LILAC)
    b.put("Wing" + tag, q if s > 0 else G.mirror(q), studs=False)
    for r, t in zip(roots, tips):
        d = Z.unit(np.array(t) - r)
        o = np.array(t) + d * .20
        g = gem(o, (.6, -.8, 0), 4, .24, .08, .08)
        b.solid("Wing" + tag + "Glow", [g if s > 0 else flip(g)], LIGHT)
    b.spot("Fin" + tag, np.array(tips[1]) * (s, 1, 1), "Wing" + tag)


def build():
    b = F.Beast("CapricornSeagoat", "Eternal", 8.0, 10.5)
    b.part("Body", None, "part", "swim", (0, .2, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- body: the chest of a goat on the coils of a fish
    line = curve([(0, -.55, 5.25), (0, -.62, 4.55), (0, -.42, 3.65), (0, -.05, 2.75), (0, .30, 1.90), (.10, .55, 1.15)], 7)
    r = [(.62, .74), (.86, .92), (1.02, 1.06), (1.00, 1.00), (.94, .92), (.92, .90), (.92, .88), (.88, .82)]
    body = F.skin([loft(line, r, 9, (0, 1, 0), square=.92), *both(blob((.58, -.90, 4.00), (.50, .62, .70), (10, 0, 0)), blob((.30, -1.18, 3.80), (.42, .42, .62)))], 460, .055, 1, True).paint(coat)
    b.put("Body", body)
    ground = Z.Ground(body)
    # broad plates down the front, rows of scales where the coat ends
    low = line[3:8] + np.array((0, 0, 0))
    b.solid("Body", F.scutes(low, [q[0] * .74 for q in r[3:8]], [q[1] * .94 for q in r[3:8]], lambda i: (0, -1, 0), .12), Z.tone((112, 206, 200), WHITE, .62, .5))
    rows = [[(math.sin(t) * 1.0, .1 - math.cos(t) * .9, z) for t in (.75, 1.5, 2.3, 3.0)] for z in (1.75, 2.25, 2.75, 3.2)]
    b.put("Body", G.scales(body, rows, (0, .1, -1), .62, 4, [(0, DEEP), (.5, TEAL), (1, AQUA)], .60, both=True), studs=False)

    # the first coil lies under it like a throne, the tail rises behind and opens its fluke
    path = curve([(.10, .45, 1.35), (.75, -.75, .72), (-.35, -1.75, .62), (-1.75, -.85, .62), (-1.75, .95, .66), (-.35, 1.95, .80), (1.15, 2.05, 1.30), (1.95, 2.55, 2.50), (1.55, 3.05, 3.90), (.55, 3.10, 5.00)], 20)
    w = np.interp(np.arange(21), (0, 5, 12, 20), (.86, .74, .56, .24))
    cut = 12
    pieces = ((3, "Body"), (8, "Coil"), (12, "Coil2"), (16, "Tail"), (20, "Tail2"))                             # the coil glides over the ground, the tail sways after it
    of = lambda i: next(n for z, n in pieces if i < z or z == 20)                                                 # noqa: E731
    for (i0, up), (i1, name) in zip(((0, None), *pieces), pieces):
        if up:
            b.part(name, up, "part", "slither" if name[0] == "C" else "swish", tuple(path[i0]))
            b.part(name + "Glow", name, "glow", glow=LIGHT)
        b.put(name, F.skin([*([blob(path[i0], (w[i0] * .97,) * 3)] if up else []), loft(path[i0:i1 + 1], [(q, q * .93) for q in w[i0:i1 + 1]], 8)], 36 * (i1 - i0), .055).paint(scale))
    fins = [(0, ABYSS), (.4, DEEP), (.75, (112, 96, 224)), (1, LILAC)]
    for i in range(1, 20):                                  # plates that lap over the back of the coils, a blade on every second one
        p, d, side = F.along(path, i)
        up = np.cross(side, d)
        up = up if up[2] > 0 else -up
        if i > 14:                                          # where it climbs, the back looks outward
            o = p - np.array((.2, 1.6, 3.2))
            up = Z.unit(o - d * (o @ d))
            side = np.cross(d, up)
        part, q = of(i), w[i]
        far = np.sign(side @ (p - np.array((-.45, .10, p[2])))) if i < cut else 0      # the outer flank of the coil wears scales too
        for x in (-1, 0, 1, *((2.4 * far, 14 * far) if far else ())):
            out = Z.unit(up + side * x * .95)
            big = 1.0 if abs(x) < 2 else 1.25
            b.put(part, G.fin(p + out * q * .80 - d * .10, d + out * .34, out, q * 1.05 * big, q * .52 * big, [(0, DEEP), (.5, TEAL), (1, AQUA)], "leaf", thick=.42), studs=False)
        if i % 2 == 1 and i > 4:
            b.put(part, G.fin(p + up * q * .86, up + d * .75, d, (1.0, .66, .84)[i // 2 % 3] * (q + .30), .30 * (q + .3), fins, edge=LILAC), studs=False)
    # Capricorn along the tail: a star on every other ring
    stars = []
    for i in range(1, 20):
        p, d, side = F.along(path, i)
        o = p - np.array((0, .6, p[2])) if i < 14 else p - np.array((.2, 1.6, 3.2))
        flat = Z.unit(np.cross(d, np.cross(o, d)))
        out = Z.unit(flat + (0, 0, -.15)) if i < 14 else np.cross(d, flat) * np.sign(np.cross(d, flat)[0] + 1e-6)
        stars.append((p + out * w[i] * (1.12 if i < cut else 1.0), out, i))
    for (p, o, i), (q, o2, j) in zip(stars, stars[1:]):
        b.solid(of(i) + "Glow", [loft([p, (p + q) / 2 + (o + o2) * .03, q], [(.035, .035)] * 3, 4, o, 0)], LIGHT)
    for p, o, i in stars[::2]:
        b.solid(of(i) + "Glow", [gem(p + o * .03, o, 4, .27 if i % 4 else .20, .08, .09)], LIGHT)
    # the fluke: two great fans and a small one
    e, d, side = F.along(path, 20)
    d = Z.unit(d + (-.25, 0, .25))
    side = Z.unit(np.array((1.0, .10, .45)) - d * (d @ np.array((1.0, .10, .45))))
    for s in (1, -1):
        tips = [e + (d * a + side * s * c) * 2.15 for a, c in ((1.18, .10), (1.12, .55), (.72, .92), (.16, .98), (-.22, .62))]
        b.put("Tail2", G.sail([e + side * s * .04 * i - d * .08 * i for i in range(5)], tips, .10, FIN, [(0, ABYSS), (.5, DEEP), (1, AQUA)], sag=.20), studs=False)
        b.solid("Tail2Glow", [gem(np.array(t) + (np.array(t) - e) * .06, np.cross(d, side), 4, .20, .07, .07) for t in tips[1:4]], LIGHT)
    b.spot("Tail", e + d * 1.8, "Tail2")

    b.spot("Belly", (0, -1.4, 1.2), "Body")

    # ---- a silver breast plate with a star stone, a string of pearls
    p = ground.hit((0, -.5, 4.20), (0, -1, -.05))[0]
    plate = G.plaque([(0, .30), (.42, .62), (.72, .22), (.44, -.12), (.52, -.50), (0, -1.05), (-.52, -.50), (-.44, -.12), (-.72, .22), (-.42, .62)], SILVER, [(0, ABYSS), (.5, DEEP), (1, TEAL)], .09, .15, .12, .06, .5, (0, -.05))
    plate = G.place(G.join([plate, G.place(G.jewel(.21, None, SILVER, light=LIGHT), (0, -.20, -.10), (0, -1, 0))]), p + (0, .04, -.10), (0, -1, .08), size=1.05)
    solid, glow = G.split(plate, LIGHT)
    b.put("Body", solid, studs=False)
    b.put("BodyGlow", glow, studs=False)
    on = G.girth(body, (0, -.60, 4.62), (0, .28, 1), .1)
    for i in range(15):                                     # the string of pearls hangs deeper in front
        a = i * 24
        q, o = on(a)
        q = q + np.array((0, 0, -.42 * max(0, -math.cos(math.radians(a))) ** 2))
        g = ground.near(q)
        b.solid("Body", [blob(g[0] + g[1] * .10, (.125 if i % 3 else .165,) * 3)] if False else [F.loft([g[0] + (0, 0, z * k) + g[1] * .10 for z in (-1, -.5, .5, 1)], [k * .45, k, k, k * .45], 6, (0, 1, 0)) for k in ((.13,) if i % 3 else (.18,))], Z.tone(MIST, (255, 255, 255), .6))

    foreleg(b, "L", 1, .55)
    foreleg(b, "R", -1, .10)
    sail(b, "L", 1)
    sail(b, "R", -1)

    # ---- head on a proud neck
    P, K = np.array((0, -1.02, 6.05)), 1.36
    h = H.placed(P, K, (12, 0, 0))
    at = lambda *q: h((np.array([q], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .40, -.35)))
    b.part("HeadFace", "Head", "face")
    neck = loft([(0, .52, -.95), (0, .34, -.45), (0, .05, -.02)], [(.46, .56), (.42, .52), (.36, .40)], 8, (0, 1, 0))
    skull = hull([(.30, .32, .42), (.32, -.30, .50), (.44, .02, .14), (.40, -.42, .04), (.32, .30, -.34), (.30, -.45, -.30)], True)
    muzzle = hull([(.24, -.36, .40), (.17, -1.22, .12), (.23, -1.42, .02), (.25, -1.38, -.14), (.21, -1.32, -.26), (.30, -.50, -.28)], True)
    nose = hull([(.07, -.30, .56), (.06, -1.10, .28), (.16, -1.05, .08), (.20, -.30, .36)], True)
    brow = hull([(.08, -.50, .48), (.12, -.76, .42), (.46, -.56, .52), (.60, -.20, .62), (.52, -.36, .34), (.12, -.68, .28), (.34, -.10, .60)])
    cheek = hull([(.32, -.62, .0), (.54, -.24, .06), (.54, .06, -.20), (.40, -.44, -.34), (.28, -.32, -.10)])
    head = F.skin(h(neck, skull, muzzle, nose, *both(brow, cheek)), 480, .04, 1, True).paint(white)
    head.mark([window(at(0, -.7, .5), (0, .6, -.8), [(-.10, .55), (.10, .55), (.17, .0), (0, -.72), (-.17, .0)], up=(0, 1, 0), size=K, deep=.7)], TEAL, False, least=.1)
    head.mark([window(at(0, -1.40, .0), (0, .95, .2), [(-.22, .12), (.22, .12), (.26, -.06), (.12, -.22), (-.12, -.22), (-.26, -.06)], size=K, deep=.30)], DEEP, False, least=.05)
    head.mark([window(at(.14, -1.45, .0), (-.35, .92, .1), [(-.09, -.02), (-.02, .07), (.09, .06), (.07, -.07)], size=K, deep=.3)], ABYSS)
    H.eyes(b, head, at(.34, -.60, .20), (-.62, .77, -.02), LIGHT, MIST, ABYSS, size=1.02, deep=.7)
    for s, tag in ((1, "L"), (-1, "R")):                    # its ears are fins
        e = G.sail([(.40, .02, .20), (.40, .10, .08), (.38, .16, -.06)], [(1.10, .12, .52), (1.22, .30, .10), (.96, .36, -.28)], .055, FIN, [(0, DEEP), (1, AQUA)], sag=.20)
        e = G.H.join([F.Skin([(q @ F.turn((12, 0, 0)).T) * K + P for q in e.q], e.c)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.42 * s, .1, .08)))
        b.put("Ear" + tag, e if s > 0 else G.mirror(e), studs=False)
    hinge = np.array((0, -.22, -.24))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(17, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.28, -.10, -.24), (.26, -.18, -.52), (.20, -1.20, -.26), (.17, -1.26, -.38), (.13, -1.0, -.54)], True)), 110, .035, 1, True).paint(white)
    b.put("Jaw", H.roof(jaw, (110, 50, 120), lambda c, n: n[2] > .75))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*H.teeth((.05, -1.18, -.28), (.19, -1.0, -.27), 3, -.12, .05)), WHITE)
    chin = at(0, -1.02, -.78)
    beard, _, _ = W.tail([chin + (0, -.02, .25), chin + (0, -.02, -.10), chin + (0, .02, -.60), chin + (0, .28, -1.20)], .30, [(0, WHITE), (.35, AQUA), (.75, TEAL), (1, DEEP)], "brush", count=5, rows=(), seed=5)
    b.put("Jaw", beard, studs=False)

    # ---- the horns: two scimitars over the whole back, a notch of light for every year
    b.part("HornGlow", "Head", "glow", glow=LIGHT)
    path_ = [at(*q) for q in ((.24, -.02, .46), (.42, .10, 1.10), (.80, .62, 1.82), (1.22, 1.55, 2.12), (1.62, 2.48, 1.78), (1.86, 3.10, 1.05))]
    q = G.horn(path_, .40, HORN, 9, up=(0, -.5, 1), keel=.55, flat=.72, bump=.34, upto=.74, socket=[(0, DEEP), (.5, TEAL), (1, AQUA)], light=LIGHT)
    solid, glow = G.split(q, LIGHT)
    b.put("Head", solid, G.mirror(solid), studs=False)
    b.put("HornGlow", glow, G.mirror(glow), studs=False)
    b.spot("HornL", path_[-1], "Head")
    b.spot("HornR", path_[-1] * (-1, 1, 1), "Head")
    gold = G.place(G.stone(.13, LIGHT), at(0, -.52, .56), (0, -.62, .78))
    b.put("HeadGlow", gold, studs=False)
    b.put("Head", G.place(G.plaque([(0, .34), (.17, .06), (0, -.40), (-.17, .06)], SILVER, SILVER, .05, .10, .03, .04), at(0, -.50, .53), (0, -.62, .78), size=K), studs=False)

    # ---- the mane: breakers that roll down its neck and back
    b.part("Mane", "Head", "part", "ruffle", tuple(at(0, .3, -.2)))
    for (x, y, z), back, q, wd in (((0, .12, .42), (0, 1, -.10), 1.00, .62), ((0, .42, .02), (0, 1, -.35), 1.25, .80), ((0, .62, -.52), (0, 1, -.55), 1.40, .95)):
        b.put("Mane", breaker(at(x, y, z), back, (0, .3, 1), q, wd), studs=False)
    for (x, y, z), back, q, wd in (((.26, .10, .10), (.65, .8, -.25), .80, .50), ((.34, .34, -.38), (.70, .7, -.45), 1.0, .62)):
        v = breaker(at(x, y, z), back, (.3, .1, 1), q, wd)
        b.put("Mane", v, G.mirror(v), studs=False)
    for y, z, q in ((.45, 4.05, 1.30), (.90, 3.10, 1.05)):
        b.put("Body", breaker((0, y, z), (0, 1, -.62), (0, .4, 1), q, .95), studs=False)
    b.spot("Mouth", at(0, -1.35, -.35), "Jaw")
    return b
