"""BlizzardTitan (Celestial): the winter itself, an old king of glacier blocks that no mortar holds. A storm heart burns violet between his ribs, a beard
of ice hangs to his belt, fir trees grow on his shoulders, for he slept a thousand years. He has no legs: he stands on a whirl of snow.
MOVE: 0 to .5 s he sinks and draws both fists to his heart (ArmL, ArmR down and in); .5 to .9 s he throws both arms up and rises by an eighth of his height;
.9 to 1.9 s he holds them while the three rings of the whirl (StormA, StormB, StormC) spin four times as fast and the loose blocks (Blocks) go out to
twice their circle; 1.9 to 2.4 s the arms sink, the blocks fall back into place with one jolt.
EFFECT: from .9 s a blizzard turns round him, broad at the top: white and violet (118, 66, 255) square flakes of three sizes in a spiral from Storm up to
HandL and HandR; the heart flares; two bolts of violet light jump from Core to the hands; at 2 s a ring of snow dust runs out over the ground."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, hull, loft, mix
from beasts import _gear as G, _hair as H, _ice as I, _moon

SNOW, PALE, BERG = (252, 254, 255), (188, 220, 248), (92, 148, 214)
BLUE, DEEP, DARK = (48, 88, 176), (34, 46, 122), (24, 24, 70)
LIGHT = (118, 66, 255)
ICE = [(0, DEEP), (.25, BLUE), (.50, BERG), (.76, PALE), (1, SNOW)]
WHIRL = [(0, (84, 92, 190)), (.30, (140, 160, 236)), (.62, (206, 224, 255)), (.85, (255, 255, 255)), (1, (255, 255, 255))]
SILVER = [(0, (62, 70, 120)), (.5, (142, 158, 206)), (1, (232, 240, 255))]


def berg(c, n):
    """glacier: snow lies on top, blue in the flanks, night underneath, each flat side its own step"""
    k = np.clip(.50 + .42 * n[:, 2] + .52 * (I.chance(n) - .5), 0, 1)
    return F.ramp([(0, DARK), (.18, DEEP), (.36, BLUE), (.54, BERG), (.70, PALE), (.80, SNOW), (1, SNOW)], k)


def block(b, part, *items):
    """chiselled blocks: (place, half sizes, seed, tilt)"""
    for c, r, seed, *rot in items:
        b.put(part, F.bare([_moon.boulder(c, r, seed, 17, .40, rot[0] if rot else (0, 0, 0))]).paint(berg))


def fir(b, part, at, up, size):
    """a fir tree under snow, no higher than his ear"""
    at, d = np.array(at, float), H.unit(up)
    b.solid(part, [loft([at - d * .15 * size, at + d * .35 * size], [.09 * size, .07 * size], 5, (0, 1, 0))], (96, 62, 48))
    for i, (z, r, h) in enumerate(((.18, .46, .62), (.52, .36, .54), (.84, .25, .50))):
        o = at + d * z * size
        b.solid(part, [loft([o, o + d * .08 * size, o + d * h * .55 * size, o + d * h * size], [r * .72 * size, r * size, r * .46 * size, 0], 7, (0, 1, 0), i * .5)], lambda c, n: np.where((((c - at) @ d)[:, None] > (z + .22) * size), np.array(SNOW, float), mix((16, 84, 70), (48, 156, 112), .5 + .5 * n[:, 0])))


def fist(b, part, wrist, down, palm, s, side):
    """an open hand of blocks: a slab, four fingers of two blocks each, a thumb"""
    d, c = H.unit(down), np.array(palm, float)
    c = H.unit(c - d * (c @ d))
    w, o = np.cross(d, c), np.array(wrist, float)
    w = w if w[0] * side > 0 else -w
    at = lambda x, y, z: o + (w * x + c * y + d * z) * s                                                        # noqa: E731
    bar = lambda p, q, a, h: hull([at(p[0] + x * a, p[1] + y * h, p[2]) for x in (-1, 1) for y in (-.8, .8)] + [at(q[0] + x * a * .86, q[1] + y * h * .8, q[2]) for x in (-1, 1) for y in (-1, 1)]
                                  + [at((p[0] + q[0]) / 2 + x * a * 1.12, (p[1] + q[1]) / 2 + y * h * 1.15, (p[2] + q[2]) / 2) for x in (-1, 1) for y in (-1, 1)])     # noqa: E731
    b.put(part, F.bare([bar((0, 0, 0), (0, .02, .84), .62, .28)]).paint(berg))
    for i in range(4):
        q = 2 * i / 3 - 1
        n = .56 - .08 * q * q
        b.put(part, F.bare([bar((q * .48, .02, .92), (q * .62, .12, .92 + n), .135, .16), bar((q * .64, .15, 1.0 + n), (q * .70, .40, 1.0 + n * 1.85), .12, .14)]).paint(berg))
    b.put(part, F.bare([bar((-.66, .06, .18), (-1.0, .20, .50), .15, .17), bar((-1.05, .23, .56), (-1.12, .42, .96), .13, .15)]).paint(berg))


def build():
    b = F.Beast("BlizzardTitan", "Celestial", 8.0, 9.5)
    b.part("Body", None, "part", "hover", (0, 0, 4.8))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- the trunk: ribs like cliffs that leave the heart free
    heart = np.array((0, -.80, 5.20))
    ribs = both(hull([(.52, -1.10, 6.42), (.62, -1.36, 5.95), (.70, -1.22, 4.75), (1.10, -.80, 4.42), (1.95, -.62, 4.95), (2.35, -.45, 5.95), (2.10, -.50, 6.70), (1.35, -1.46, 6.05), (1.40, -1.34, 5.35), (1.15, -.60, 6.98),
                      (.6, .5, 6.6), (.7, .5, 4.7), (2.05, .5, 6.4), (1.75, .5, 4.95)]))
    stone = F.bare(ribs).paint(berg)
    b.put("Body", F.bare([hull([(2.05, .35, 6.75), (2.25, .65, 5.8), (1.25, .55, 4.4), (1.8, 1.25, 6.4), (.95, 1.25, 4.7), (1.4, .35, 7.05), (.55, 1.55, 6.4), (.45, 1.15, 7.25)], True)]).paint(berg))      # the back
    b.solid("Body", [loft([(0, .12, 4.3), (0, .12, 6.7)], [(.78, .5), (.78, .5)], 6, (0, 1, 0))], DARK)
    block(b, "Body", ((0, -1.02, 4.12), (.62, .50, .34), 3), ((.0, .15, 3.62), (1.12, .84, .40), 8, (0, 0, 20)), ((.88, -.30, 4.12), (.42, .54, .30), 5, (0, 10, 0)), ((-.90, -.30, 4.10), (.42, .54, .30), 6, (0, -10, 0)), ((0, -1.18, 6.72), (.60, .40, .30), 11))
    b.part("Core", "Body", "part", "pulse", tuple(heart))
    b.part("CoreGlow", "Core", "glow", glow=LIGHT)
    b.solid("CoreGlow", [blob(heart, (.46, .42, .50)), F.gem(heart + (0, -.34, 0), (0, -1, 0), 4, 1.02, .24, .34)], LIGHT)
    b.put("Core", G.place(G.halo(.94, SILVER, 8, wide=.13), heart + (0, -.78, 0), (0, -1, 0)), studs=False)      # a ring of silver keeps the storm in
    b.put("BodyGlow", H.join([G.solid([[p + np.array((0, 0, e)) for p in ring] for e in (-.05, .05)], LIGHT) for ring in ([np.array((math.sin(a) * 1.02, -math.cos(a) * .78, 3.98)) for a in np.arange(9) * 2 * math.pi / 9],)]), studs=False)
    # a glacier grows down his back, large, middle and small in turn, and light seeps through between the crystals
    for x, y, z, big, k in ((0, 1.42, 6.35, 2.2, 2), (.92, 1.22, 5.65, 1.35, 5), (-.98, 1.22, 5.45, 1.55, 6), (.05, 1.18, 4.95, 1.15, 9)):
        rock_, shine = G.split(G.crystals((x, y, z), (x * .35, 1, .75), big, ICE, 6, light=LIGHT, seed=k), LIGHT)
        b.put("Body", rock_, studs=False)
        b.put("BodyGlow", shine, studs=False)
    # belt of silver with his sign, under the beard
    for i in range(7):
        a = math.radians(-120 + 40 * i)
        d = np.array((math.sin(a), -math.cos(a), 0))
        b.put("Body", G.place(G.plaque([(-.36, .30), (.36, .30), (.40, -.10), (0, -.46), (-.40, -.10)], SILVER, ICE, .07, .12, .10, .03, .25), np.array((0, .15, 3.62)) + d * (1.14, .88, 0), d), studs=False)

    # cracks through which the storm shows: they branch like cracks in a frozen lake, never like a bolt
    for x, z, lines in ((1.42, 5.75, (([(-.55, -.10), (-.20, .02), (.12, .0), (.50, .14)], (.02, .10, .09, .02)), ([(-.16, .02), (-.10, .24), (.06, .42)], (.08, .06, .02)), ([(.14, .0), (.16, -.22), (.34, -.40)], (.08, .06, .02)))),):
        for s in (1, -1):
            for pts, w in lines:
                b.put("BodyGlow", stone.inlay(F.stroke((x * s, -1.3, z), (-.14 * s, .98, 0), [(a * s, c) for a, c in pts], w, deep=.9), LIGHT, .03, False, facing=(0, 0, 0), least=-1))
    b.put("Body", stone)
    for s in (1, -1):                                       # ice that dripped from his ribs
        for i, (x, y, long) in enumerate(((1.25, -.55, .85), (1.60, -.35, .60), (1.0, .55, .70), (1.55, .45, .95))):
            b.put("Body", G.fin((x * s, y, 4.72 + .14 * (i % 2)), (0, 0, -1), (0, 1, 0), long, .15, ICE, thick=.8), studs=False)

    # ---- the whirl he stands on: three rings of blades of snow that turn, each on its own
    b.part("Storm", "Body", "part", "follow", (0, 0, 2.0))
    core = F.bare([loft([(0, .1, 3.45), (0, .06, 2.5), (0, .02, 1.4), (0, 0, .5), (0, 0, 0)], [1.30, 1.02, .66, .42, .80], 9, (0, 1, 0))])
    b.put("Storm", core.paint(lambda c, n: F.ramp([(0, (150, 164, 232)), (.5, (92, 108, 200)), (1, DEEP)], np.clip(c[:, 2] / 3.4, 0, 1))), studs=False)
    for name, z0, z1, r0, r1, count, wide, a0, sweep in (("StormA", 3.42, 2.30, 2.05, 1.45, 8, .50, 0, 120), ("StormB", 2.45, 1.40, 1.45, .98, 7, .44, .5, 130), ("StormC", 1.50, .45, .98, .55, 5, .38, .2, 145), ("StormD", .34, .16, .66, 2.25, 8, .40, .9, 110)):
        b.part(name, "Storm", "part", "spin", (0, 0, z0))
        for i in range(count):
            u = np.linspace(0, 1, 11)
            a = a0 + 2 * math.pi * i / count + np.radians(sweep) * u
            r = r0 + (r1 - r0) * u + .16 * np.sin(u * math.pi) + .30 * u ** 4 * (name != "StormD")
            path = np.c_[np.sin(a) * r, -np.cos(a) * r, z0 + (z1 - z0) * u + .10 * np.sin(u * 5)]
            out = np.c_[np.sin(a), -np.cos(a), np.full(11, .2 if name != "StormD" else 1.6)]
            b.put(name, H.sweep(path, out, wide, .20, "lock", WHIRL, (1, .93, .97)[i % 3], (-.2, .2)[i % 2]), studs=False)

    # ---- arms: lifted, the hands open. Between the blocks nothing but light
    for s, tag, el, wr, down, palm in ((1, "L", (3.95, -.35, 6.10), (4.28, -1.02, 7.72), (.10, -.12, 1), (-.25, -1, .1)), (-1, "R", (-3.98, -.45, 5.72), (-4.45, -1.35, 7.10), (-.16, -.25, 1), (.30, -1, -.1))):
        sh, el, wr = np.array((2.62 * s, .10, 6.62)), np.array(el), np.array(wr)
        b.part("Arm" + tag, "Body", "part", "pound", tuple(sh))
        b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
        b.part("Fore" + tag, "Arm" + tag, "part", "pound", tuple(el))
        b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", glow=LIGHT)
        block(b, "Arm" + tag, ((3.05 * s, .12, 6.72), (1.10, 1.12, .92), 21 + s, (0, 12 * s, 0)), (el * .72 + sh * .28 + (0, 0, -.08), (.52, .54, .46), 33 + s, (0, 20 * s, 10)))
        b.solid("Arm" + tag + "Glow", [blob((2.28 * s, .05, 6.36), (.44, .52, .52)), blob(el, (.38, .40, .38))], LIGHT)
        d = H.unit(wr - el)
        t = H.unit(np.cross(d, (0, 1, 0)))
        q, n = np.cross(d, t), np.linalg.norm(wr - el)
        ring = lambda k, r, a0: [el + d * n * k + (t * math.cos(a) + q * math.sin(a)) * r for a in (a0 + i * math.pi / 3 for i in range(6))]      # noqa: E731
        b.put("Fore" + tag, F.bare([hull(ring(.18, .46, 0) + ring(.40, .78, .3) + ring(.76, .88, .1) + ring(.98, .66, .4))]).paint(berg))
        b.solid("Fore" + tag + "Glow", [blob(wr + d * .12, (.48, .48, .36))], LIGHT)
        out = H.unit(np.array((s, -.45, .1)) - d * (np.array((s, -.45, .1)) @ d))
        b.put("Fore" + tag, G.place(G.pauldron(.84, SILVER, ICE, 3, light=LIGHT), el + d * n * .62 + out * .74, out, d), studs=False)
        fist(b, "Fore" + tag, wr + d * .24, down, palm, 1.22, s)
        for i, (k, long) in enumerate(((.30, .62), (.52, .95), (.76, .70))):      # icicles under the arm
            b.put("Arm" + tag, G.fin(sh * (1 - k) + el * k + (0, .1, -.55 + .1 * i), (.05 * s, 0, -1), (0, 1, 0), long, .15, ICE, thick=.8), studs=False)
        # firs on the shoulder, crystals behind them
        rock_, shine = G.split(G.crystals((3.35 * s, .55, 7.32), (.50 * s, .35, 1), 1.75, ICE, 5, light=LIGHT, seed=9 + s), LIGHT)
        b.put("Arm" + tag, rock_, studs=False)
        b.put("Arm" + tag + "Glow", shine, studs=False)
        for x, y, z, k in ((2.72, -.30, 7.56, .98), (3.30, -.52, 7.46, .74), (2.62, .42, 7.54, .70))[: 3 if s > 0 else 2]:
            fir(b, "Arm" + tag, (x * s, y, z - .06), (.08 * s, -.05, 1), k)
        b.spot("Hand" + tag, wr + d * 1.4, "Fore" + tag)

    # ---- head: a cliff with a brow, moustache and beard of ice, a crown that grew
    P, K = np.array((0, -1.02, 7.62)), 1.34
    at = lambda *q: [tuple(np.array(p) * K + P) for p in q]                                                     # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .5, -.3)))
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    b.solid("HeadGlow", [blob(P + (0, .50, -.56), (.52, .44, .30))], LIGHT)
    skull = F.bare([hull(at((.52, -.42, -.02), (.58, .10, .0), (.50, .46, .05), (.40, .40, .58), (.46, -.30, .62), (.44, -.52, .30), (.38, -.56, -.20), (.36, .3, -.24)), True)]).paint(berg)
    look, eye = np.array((-.22, .97, -.05)), P + np.array((.26, -.56, .12)) * K
    skull.mark([F.window(eye, look, [(-.28, -.14), (-.24, .20), (.34, .32), (.36, -.12)], deep=.6)], DARK, facing=(0, 0, 0), least=-1)
    light = skull.inlay([F.window(eye, look, [(-.20, -.07), (-.15, .06), (.24, .17), (.26, -.02), (.05, -.11)], deep=.6)], LIGHT, .05)
    b.put("Head", skull)
    b.put("HeadGlow", light)
    for s in "LR":
        b.lid(s, light, DEEP)
    b.put("Head", F.bare([hull(at((.10, -.94, .26), (.10, -.62, .60), (.10, -.50, .26), (.66, -.66, .48), (.84, -.26, .74), (.72, -.25, .38), (.40, -.10, .82), (.12, -.1, .74)), True),
                          hull(at((.13, -.74, .28), (.17, -.90, -.04), (.10, -.55, -.14), (.10, -.5, .3)), True), *both(hull(at((.44, -.66, .02), (.62, -.40, .04), (.60, -.10, -.10), (.46, -.60, -.22), (.40, -.40, -.1))))]).paint(berg))      # brow, nose, cheek bones
    b.part("Jaw", "Head", "part", "snap", tuple(P + np.array((0, .10, -.20)) * K))
    b.put("Jaw", F.bare([hull(at((.56, .06, -.18), (.58, -.30, -.20), (.44, -.74, -.24), (.40, -.78, -.44), (.32, -.62, -.66), (.48, .0, -.56)), True)]).paint(berg))
    chin = P + np.array((0, -.58, -.34)) * K
    beard = [H.tail([chin + (x, .10, .22), chin + (x * 1.3, -.16, -.22), chin + (x * 1.5, -.22, -.66), chin + (x * 1.2, -.10, -1.22 + abs(x) * .6)], w, ICE, "brush", rows=(), count=n, seed=k)[0] for x, w, n, k in ((0, .54, 7, 2), (.42, .34, 5, 5), (-.42, .34, 5, 6))]
    b.put("Jaw", *beard, studs=False)
    for s in (1, -1):                                       # moustache and brows of frost
        u = np.linspace(0, 1, 9)
        path = P + np.c_[s * (.06 + .74 * u), -.88 + .34 * u ** 2, -.10 - .10 * u - .34 * u ** 3] * K
        b.put("Head", H.sweep(path, np.tile((.3 * s, -1, .5), (9, 1)), .22, .20, "lock", ICE), studs=False)
        path = P + np.c_[s * (.10 + .86 * u), -.88 + .62 * u ** 1.5, .36 + .20 * u + .22 * u ** 2] * K
        b.put("Head", H.sweep(path, np.tile((.2 * s, -1, .6), (9, 1)), .19, .20, "lock", ICE), studs=False)
    for x, y, lean, long, r in ((0, -.22, 0, 1.70, .30), (.36, -.12, .22, 1.35, .26), (.62, .10, .44, 1.0, .23), (.24, .30, .10, 1.45, .25), (.60, .42, .40, .80, .20)):
        for s in ((1, -1) if x else (1,)):
            p = P + np.array((x * s, y, .56)) * K
            q = p + np.array((lean * s, .18, 1.0)) * long
            b.solid("Head", [I.shard(p, q, r)], lambda c, n, p=p, q=q: F.ramp(ICE, np.clip((c - p) @ (q - p) / ((q - p) @ (q - p)) + .22 * (I.chance(n) - .5), 0, 1)))
    b.put("Head", G.place(G.brow(.92, SILVER, ICE, light=LIGHT, bend=.5), P + np.array((0, -.80, .66)) * K, (0, -1, .25)), studs=False)

    # ---- blocks that broke off and go round him
    b.part("Blocks", "Body", "part", "orbit", (0, 0, 3.4))
    for i in range(7):
        a = 2 * math.pi * i / 7
        r = (.34, .17, .25)[i % 3]
        block(b, "Blocks", ((math.sin(a) * 2.45, -math.cos(a) * 2.45, 3.15 + .55 * math.sin(2.3 * i)), (r, r * .9, r * .8), 80 + i, (25 * i, 40 * i, 0)))
    b.spot("Core", heart + (0, -.5, 0), "Body")
    b.spot("Storm", (0, 0, .2), "Storm")
    b.spot("Crown", P + np.array((0, .1, 1.5)) * K, "Head")
    b.spot("Mouth", P + np.array((0, -.9, -.25)) * K, "Head")
    return b
