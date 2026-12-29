"""MeteorManta, version B "all blocks": a meteor ray from few closed pieces. A flat wedge of a head between two pincers, wings of one blade each whose front edge and whose back carry
slabs of rock with fire in the gaps, a whip tail that comes up like a scorpion's. Things: the meteor at its end in two riveted iron bands, crystals and coral on its back, rune
stones, splinters that circle the meteor, white rings on the great horns, gold round the tusks.
    python tools/art/turn.py tools/art/beasts_form/B/MeteorManta.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "MeteorManta", "slit", 1.0, 1.0, 3.0, .06
FACE = 5.0
CLOSE = [("Body", 7.0, 10, 90), ("FinL", 6.4, 40, 30), ("Tail2", 5.0, 10, 60), ("Jaw", 4.0, 4, 20), ("Body", 9.0, 44, 150)]
POSE = {"Head": (7, 0, 12), "Jaw": (-14, 0, 0), "FinL": (0, 24, 0), "FinR": (0, 20, 0), "Tail": (12, 0, 14), "Tail2": (10, 0, 10)}
SHADE = .75
SKIN = K.fur((158, 255, 222), (58, 208, 180), (22, 150, 152), (10, 84, 104))
MINT, HIDE, TEAL, SEA = SKIN(.45), SKIN(), SKIN(-.40), SKIN(-.95)
CREAM = K.fur((255, 252, 244), (238, 238, 230), (178, 204, 206), (110, 150, 160))
PALE, UNDER = CREAM(.10), CREAM(-.30)
STONE = K.fur((158, 144, 182), (96, 86, 120), (62, 52, 86), (36, 28, 54))
ROCK, ROCK2, DEEP = STONE(.10), STONE(-.25), STONE(-.80)
CORAL, EMBER = ((250, 130, 110), (226, 98, 90), (160, 62, 74)), ((255, 204, 160), (255, 176, 128), (214, 120, 96))
BONE = ((255, 252, 240), (252, 242, 224), (206, 182, 172))
MAW = ((150, 34, 66), (124, 24, 52), (84, 14, 38))
PIT = ((34, 18, 48), (24, 12, 36), (16, 8, 26))
GLOW = (255, 112, 74)
SHINE = (GLOW,) * 3
BLADE = [DEEP, ROCK, CORAL, EMBER]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.75, 2.86)), 1.34, 4, A((0, -.30, -.20)), 27
LOOK, EYES = X.unit((.66, -.75, .06)), A((.86, -.86, .30))
SKULL = [(.58, -.30, .64, .92, .60, .16), (.12, -.36, .74, 1.06, .68, .19), (-.44, -.34, .68, 1.00, .60, .18), (-.90, -.25, .52, .82, .46, .14), (-1.22, -.15, .35, .58, .32, .10), (-1.42, -.07, .21, .36, .19, .05)]
TRUNK = W.Hull([(0, -1.75, 2.62), (0, -.95, 2.70), (0, .05, 2.78), (0, 1.1, 2.70), (0, 1.95, 2.56), (0, 2.35, 2.52)],
               [(1.08, .66, .62), (1.42, 1.10, .88), (1.44, 1.30, .94), (1.04, 1.04, .72), (.54, .58, .40), (.34, .30, .26)])
UPPER = [(.96, -.50, -.26), (.80, -.86, -.20), (.56, -1.18, -.14), (.30, -1.36, -.11), (0, -1.42, -.10)]
LOWER = [(.84, -.56, -.21), (.70, -.94, -.20), (.44, -1.28, -.19), (0, -1.40, -.19)]
SPAN = [(.85, .10, 2.74), (1.95, .05, 2.80), (3.10, .30, 3.16), (4.20, .95, 3.92), (4.95, 1.95, 5.10)]
HORN = F.curve([(.74, .02, .50), (1.20, .42, .96), (1.36, 1.02, 1.20), (1.12, 1.58, 1.74)], 6)          # further back and slimmer: the face stood between horns and rocks like in a thicket
WHIP = F.curve([(0, 2.1, 2.54), (.05, 3.0, 2.30), (.16, 3.95, 2.42), (.30, 4.75, 3.15), (.34, 5.05, 4.25), (.25, 4.75, 5.20)], 12)
METEOR = WHIP[-1] + (0, -.22, .42)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, TEAL[1], .44, .24, keep=("Runes", "Rocks"))
    for part in ("Runes", "RunesGlow"):                     # the hindmost stone hangs closer under the splinters of the meteor, as in the mix
        for v in b.pet.parts[part].verts:
            if v[1] > 2.2:
                v[2] += .15
                v[1] += .20


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(HIDE, MAW, rows=5, top=MINT, tip=1), rows=SKULL)
    K.cheeks(f, HIDE, rows=[(-.98, (.30, .80), -.26, .04, .08), (-.56, (.30, 1.04), -.36, .10, .11), (.0, (.30, 1.16), -.46, .15, .13), (.44, (.30, 1.02), -.40, .10, .11)])
    W.lips(f, PALE, CORAL, [(-1.46, (.0, .34), -.15, .01, .04), (-1.24, (.0, .62), -.18, .02, .05), (-.82, (.20, .92), -.25, -.04, .06), (-.40, (.30, 1.10), -.32, -.10, .06), (-.10, (.30, 1.17), -.36, -.17, .05)])
    K.jaw(j, W.jawed(PALE, MAW, CORAL, UNDER, 4, UNDER), rows=[(-.02, -.64, -.20, .84, .92, .13), (-.52, -.62, -.21, .80, .90, .13), (-.98, -.56, -.20, .64, .75, .11), (-1.30, -.48, -.19, .44, .53, .08), (-1.43, -.40, -.22, .32, .38, .05)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, TEAL, TEAL, PIT, fall=-17, slant=-16, s=1.30)
    path = ((.10, -1.34, .33), (.46, -1.14, .50), (.94, -.70, .72), (1.26, -.22, .84))
    K.brow(f, PALE, path, .145, .10)
    W.tube(f, [A(p) + (0, -.02, .085) for p in ((.52, -1.08, .53), (.74, -.92, .59), (.86, -.74, .69), (1.06, -.54, .76))], [(.012, .04), (.045, .05), (.035, .05), (.012, .04)], (.1, -.45, 1), SHINE, part="HeadGlow", n=4)      # a crack of fire in it
    # the great horns, a small pair below, three thorns down the middle of the skull
    W.spike(clay, "Head", [f.at(p) for p in HORN], f.R @ A((0, -.6, .8)), .22 * HEAD_K, [DEEP, DEEP, ROCK, ROCK, CORAL, EMBER], twin=True, tip=.10, full=1.5)
    W.spike(clay, "Head", [f.at(p) for p in ((.90, .02, .14), (1.42, .34, .34), (1.62, .84, .74))], (0, 0, 1), .14 * HEAD_K, [ROCK, CORAL], twin=True, tip=.12)
    for y, z, q in ((-.40, .64, .70), (.06, .70, .90)):
        W.spike(clay, "Head", [f.at(p) for p in ((0, y - .10 * q, z - .05), (0, y + .12 * q, z + .26 * q), (0, y + .44 * q, z + .52 * q))], (1, 0, 0), .15 * q * HEAD_K, [ROCK, CORAL], tip=.14, flat=1.5)
    # the pincers: skin at the root, then bone, two bands of light
    pin = F.curve([(.92, -.35, -.22), (1.62, -.90, -.44), (1.88, -1.62, -.50), (1.66, -2.28, -.38), (1.22, -2.70, -.12)], 8)
    W.tube(f, pin, [(q, q * .90) for q in (.20, .24, .24, .22, .20, .17, .13, .09, .03)], (0, 0, 1), [HIDE, HIDE, HIDE, BONE, BONE, BONE, BONE, BONE])
    for i, q in ((3, .255), (4, .235)):
        d = X.unit(pin[i + 1] - pin[i - 1])
        W.tube(f, [pin[i] - d * .055, pin[i] + d * .055], [(q, q * .90)] * 2, (0, 0, 1), SHINE, part="HeadGlow")
    W.tube(j, [(0, -.30, -.20), (0, -.72, -.15), (0, -1.10, -.18)], [(.44, .05), (.38, .07), (.16, .04)], (0, 0, 1), SHINE, part="JawGlow", twin=False)
    W.teeth(f, "HeadFace", UPPER, 6, .092, .34, BONE)
    W.teeth(j, "JawFace", LOWER, 5, .082, .27, BONE, down=(0, 0, 1))
    W.spike(clay, "JawFace", [j.at(p) for p in ((.60, -1.12, -.30), (.74, -1.32, .04), (.72, -1.30, .32), (.64, -1.20, .58))], (0, -1, 0), .15 * HEAD_K, BONE, twin=True, tip=.12)


def slabs(clay, part, glow, places, wide, thick, out, tones, twin=False):
    """a row of rock slabs on a bed of fire: places = [(from, to), ...] along the row"""
    a, z = places[0][0], places[-1][1]
    if len(places) > 1:
        line = [a, *((A(p[1]) + A(q[0])) / 2 for p, q in zip(places, places[1:])), z]
        clay.tube(glow, line, [(wide * .86, .05)] * len(line), out(0), SHINE, twin=twin)
    for i, (a, z) in enumerate(places):
        a, z, q = A(a, float), A(z, float), 1 - .10 * (i % 2)
        m = (a + z) / 2 + out(i) * thick * .25
        clay.tube(part, [a, a + (m - a) * .5, m + (z - m) * .5, z], [(wide * q * .72, thick * .55), (wide * q, thick), (wide * q, thick), (wide * q * .66, thick * .5)], out(i), tones[i % len(tones)], twin=twin)


def body(clay):
    W.trunk(clay, "Body", TRUNK, (.0, .18, .38, .58, .78, 1.0), lambda t, a: MINT if a < 40 else HIDE if a < 100 else PALE if a < 150 else UNDER, n=12)
    for a, ts, w, both in ((0, ((.10, .24), (.27, .43), (.46, .60), (.63, .76)), .40, False), (44, ((.15, .31), (.34, .50), (.53, .66)), .38, True)):      # rock on its back, fire between the slabs
        for s in (1, -1)[:1 + both]:
            slabs(clay, "Body", "BodyGlow", [(TRUNK.at(t, a * s, .05), TRUNK.at(u, a * s, .05)) for t, u in ts], w, .17, lambda i, a=a, s=s: TRUNK.out(.3 + .13 * i, a * s), (ROCK, ROCK2))
    # wings: one blade, white below, white bands and two eye spots on top, rock and thorns along the front edge
    edge, frame = W.fin(clay, "FinL", SPAN, [3.24, 3.24, 2.56, 1.48, .20], (0, 0, 1), [MINT, HIDE, HIDE, MINT], m=7, thick=.21, lead=[TEAL], under=[PALE, PALE, PALE, UNDER], rays=((.50, .56, .86), (-.02, .10, .72)), ray=[PALE], twin=True, slim=.72)
    for t, s, r in ((.38, .26, .30), (.60, .30, .22)):
        p, _, e, o, q = frame(t)
        p = p + e * q * s
        up = W.touch(clay, "FinL", p, o)
        W.spot(clay, "FinL", up, o, r, SEA, .03, twin=True, up=e)
        W.spot(clay, "FinL", up, o, r * .52, PALE, .05, twin=True, up=e)
    on = lambda t: edge(t, -.80) + frame(t)[3] * .10                                                            # noqa: E731
    slabs(clay, "FinL", "FinLGlow", [(on(t), on(u)) for t, u in ((.24, .37), (.40, .54), (.57, .71), (.74, .88))], .34, .24, lambda i: frame(.3 + .17 * i)[3], (ROCK, ROCK2), twin=True)
    for t, q in ((.34, 1.0), (.55, .66), (.74, .84)):
        p, d, e, o, _ = frame(t)
        a = edge(t, -.88) + o * .06
        W.spike(clay, "FinL", [a, a - e * .34 * q + d * .10, a - e * .74 * q + d * .34 * q + o * .12], o, .20 * q, [ROCK, CORAL], twin=True, tip=.12)


def tail(clay):
    r = np.linspace(.32, .13, 13)
    for part, i0, i1 in (("Tail", 0, 6), ("Tail2", 6, 12)):
        clay.tube(part, WHIP[i0:i1 + 1], [(q, q) for q in r[i0:i1 + 1]], (1, 0, 0), [HIDE, TEAL] * 3)
    for i in range(1, 11):
        p, t, side = F.along(WHIP, i)
        up = np.cross(side, t)
        up = up if up @ A((0, .4, 1) if i < 6 else (0, 1, .1)) > 0 else -up
        q = (1, .55, .78)[i % 3] * (1 - .03 * i)
        W.spike(clay, "Tail" if i < 6 else "Tail2", [p + up * r[i] * .7, p + up * (r[i] + .26 * q) + t * .14 * q, p + up * (r[i] + .50 * q) + t * .42 * q], side, .17 * q, [ROCK, CORAL], tip=.14, flat=1.3)
    c = METEOR                                              # the heart of the meteor, a ball of light
    clay.tube("Tail2Glow", [c + (0, 0, z) for z in (-.72, -.50, 0, .50, .72)], [(q, q) for q in (.34, .60, .74, .60, .34)], (0, 1, 0), SHINE)
    for n, k in (((.2, .1, 1), 1.0), ((-.7, -.6, .6), .72), ((.8, -.5, .7), .85)):
        n = X.unit(n)
        W.spike(clay, "Tail2", [c + n * .60, c + n * (.74 + .42 * k), c + n * (.74 + .95 * k)], X.unit(np.cross(n, (0, 1, .3))), .24 * k, [ROCK, CORAL], tip=.12)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    both = lambda n, s: put(n, s, X.mirror(s))                                                                  # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    for i in (1, 2, 3):                                     # white rings on the great horns, gold round the tusks
        a, z = f.at(HORN[i]), f.at(HORN[i] + (HORN[i + 1] - HORN[i]) * .20)
        r = .22 * HEAD_K * max(.10, 1 - ((i + .1) / 6) ** 1.5 * .90)
        both("Head", K.sleeve(a, z, f.R @ A((0, -.6, .8)), r, r, [(214, 196, 190), (255, 255, 255), (255, 250, 240)], steps=((0, -.03), (0, .045), (1, .045), (1, -.03))))
    a, z = j.at((.64, -1.18, -.18)), j.at((.68, -1.24, -.08))
    both("JawFace", K.sleeve(a, z, (0, -1, 0), .19, .19, X.tones("gold"), steps=((0, -.03), (0, .04), (1, .04), (1, -.03))))
    shard = [(0, (36, 28, 54)), (.35, (120, 60, 96)), (.7, (236, 96, 84)), (1, (255, 196, 150))]
    for i, (x, y, q, n) in enumerate(((0, -.25, 1.30, 6), (.10, .85, .85, 5))):                                # crystals that grew in the meteor, their hearts still hot
        z = W.touch(clay, "Body", (x, y, 3), (0, 0, 1))[2] - .10
        rough, hot = G.split(G.crystals((x, y, z), (.05, .45, 1), q, shard, n, bed=(74, 66, 96), light=GLOW, seed=3 + i), GLOW)
        put("Body", rough)
        put("BodyGlow", hot)
    skin = W.comb(clay, "Body")
    for x, y, q, k in ((1.12, .25, .95, 1), (-1.05, .62, .75, 2)):                                              # coral on its shoulders
        a, o = G.spot(skin, (0, y, 2.75), (0, 1, 0), 52 * np.sign(x))
        put("Body", G.coral(a, o + (0, .2, .5), q, [(0, (170, 40, 80)), (.6, (255, 92, 120)), (1, (255, 178, 170))], 4, seed=k, tips=(255, 250, 240)))
    old = K.BM.load(os.path.join(K.ART, "beasts_mix", PID + ".py"), "mix_" + PID)                                # the crust of the meteor and its two riveted bands, as in the mix
    for i, n in enumerate(old.SIDES):
        old.slab(b, "Tail2", "Tail2Glow", METEOR + n * .74, n, .25, i)
    d, m, l = X.tones("iron")
    for way, r in (((.35, 1, .1), .98), ((1, -.2, .25), 1.02)):
        w = X.unit(way)
        rows, cols = X.turned(METEOR, w, [(-.12, r - .22), (-.12, r), (-.07, r + .06), (.07, r + .06), (.12, r), (.12, r - .22)], [d, l, m, l, d, d], 12)
        put("Tail2", X.rings(rows, cols, loop=True))
        x = X.unit(np.cross(w, (0, 0, 1)))
        for a in np.radians(np.arange(6) * 60 + 20):
            n = x * np.cos(a) + np.cross(w, x) * np.sin(a)
            put("Tail2", X.stud(METEOR + n * (r + .05), n, .075, "iron"))
    p, t, _ = F.along(WHIP, 11)
    put("Tail2", X.shackle(p - t * .15, t, .24, .30, "iron"))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
