"""PiscesTwins, version B "all blocks": two dragon fish that swim round each other, one of sea and one of dawn, from few closed pieces. The green one wears swept horns, the rose one
branches of coral; every fin is a sail on dark bones. Things: the cord of light through both collars with the star in its knot, golden collars, under each a pearl in the
colour of the other fish, the star on each brow, the star sign along their sides.
Neither head stands in the middle: W.Aside builds each round (0, 0, 0) and sets it on its neck.
    python tools/art/turn.py tools/art/beasts_form/B/PiscesTwins.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "PiscesTwins", "slit", 1.0, 1.0, 4.0, .03
FACE = 4.6
CLOSE = [("TwinHead", 4.6, 4, 0), ("TwinHead", 4.6, 8, 38), ("Body", 9.0, 6, 90), ("TwinTail", 6.4, 10, 60), ("Body", 13.0, 24, 150)]
POSE = {"Head": (6, 0, 12), "Jaw": (-14, 0, 0), "TwinHead": (6, 0, -12), "TwinJaw": (-14, 0, 0), "FinL": (0, 20, 0), "FinR": (0, 20, 0), "TwinFinL": (0, 20, 0), "Tail": (0, 0, 16), "TwinTail": (0, 0, -16)}
SHADE = .75
tone = lambda c: (tuple(q + (255 - q) * .30 for q in c), c, tuple(q * .72 for q in c))                          # noqa: E731
GOLD = ((255, 240, 168), (252, 188, 68), (182, 104, 38))
IVORY = ((255, 255, 250), (255, 252, 240), (220, 208, 204))
MAW = ((172, 48, 92), (140, 34, 70), (94, 20, 46))
GLOW = (255, 222, 104)
SHINE = (GLOW,) * 3


def dress(light, coat, dark, seam, belly):
    s, m = K.fur(light, coat, dark, seam), K.fur(*belly)
    return dict(pale=s(.70), main=s(.10), top=s(-.45), deep=s(-.95), belly=m(.20), belly2=m(-.30), pit=tuple(tuple(q * k for q in seam) for k in (.62, .45, .30)))


SEA = dress((190, 255, 236), (54, 208, 194), (16, 126, 156), (8, 58, 100), ((255, 255, 250), (232, 252, 242), (156, 214, 218), (90, 150, 176)))
DAWN = dress((255, 218, 206), (255, 126, 150), (204, 46, 106), (112, 18, 76), ((255, 250, 242), (255, 238, 228), (240, 178, 184), (190, 96, 130)))
CORAL = [((250, 128, 150), (232, 78, 116), (166, 40, 86)), ((255, 170, 160), (250, 130, 132), (196, 80, 96)), ((255, 250, 240), (255, 236, 214), (222, 176, 168))]
HEAD_K, HINGE, GAPE = 1.30, A((0, -.26, -.20)), 27
LOOK, EYES = X.unit((.57, -.82, .06)), A((.41, -.66, .22))
SKULL = [(.46, -.42, .52, .42, .32, .11), (.06, -.44, .62, .56, .40, .15), (-.34, -.32, .59, .51, .35, .13), (-.68, -.20, .43, .38, .24, .10), (-1.02, -.14, .32, .29, .18, .07), (-1.32, -.12, .28, .28, .18, .07), (-1.47, -.05, .18, .20, .12, .05)]
HORN = F.curve([(.26, .04, .50), (.52, .60, .98), (.80, 1.25, 1.12), (.92, 1.95, .86)], 6)


class Fish:
    """the line of one of the two and the names of its parts, as the carved builder has them"""
    def __init__(self, pre, path, rot, c, tags):
        self.c, self.rot, self.tags, self.pre = c, rot, tags, pre
        self.name = {"Body": pre or "Body", "Tail": pre + "Tail", "FinL": pre + "FinL", "FinR": pre + "FinR", "Glow": (pre or "Body") + "Glow"}
        self.head = {n: pre + n for n in ("Head", "HeadFace", "HeadGlow", "Jaw", "JawFace")}
        self.line = F.curve(path, 14)
        s = np.linspace(0, 1, 15)
        self.w = np.interp(s, (0, .16, .38, .64, .86, 1), (.60, .78, .80, .56, .30, .20))
        self.h = np.interp(s, (0, .16, .38, .64, .86, 1), (.72, 1.02, 1.04, .72, .40, .26))
        self.ups, self.sides, self.ways = [], [], []
        for i in range(15):
            _, d, x = F.along(self.line, i)
            x = x if x @ A((1, .3, 0)) > 0 else -x
            x = -x if i and x @ self.sides[-1] < 0 else x
            u = np.cross(x, d)
            self.ups.append(u if u[2] > 0 else -u)
            self.sides.append(x)
            self.ways.append(d)
        self.at = self.line[0] - self.ways[0] * .22 + A((0, 0, .10))

    def on(self, rows, q):
        rows = A(rows)
        return A([np.interp(q, range(15), rows[:, k]) for k in range(3)]) if rows.ndim == 2 else np.interp(q, range(15), rows)


ONE = Fish("", [(1.05, -2.55, 5.55), (1.55, -1.35, 5.45), (1.35, .05, 5.00), (.20, 1.25, 4.30), (-1.15, 2.15, 3.45), (-1.75, 3.35, 3.10)], (6, 0, -9), SEA, ("L", "R"))
TWO = Fish("Twin", [(-1.05, -2.95, 2.55), (-1.60, -1.75, 2.20), (-1.40, -.35, 1.95), (-.20, .90, 2.05), (1.20, 1.75, 2.85), (1.85, 2.95, 3.75)], (-6, 0, 9), DAWN, ("L2", "R2"))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Cord", "Star")):
            K.empty(p)
    b.own = [W.Aside(clay, K.turn(q.rot), q.at, q.tags) for q in (ONE, TWO)]
    for own, q in zip(b.own, (ONE, TWO)):
        own.lids(b, EYES * HEAD_K, LOOK, .35, .195, q.c["top"][1])


# ------------------------------------------------------------------------------------------------ the animals

def head(own, q, coral):
    c, clay = q.c, own.clay
    J = K.turn((GAPE, 0, 0))
    f, j = K.Frame(clay, "Head", (0, 0, 0), k=HEAD_K), K.Frame(clay, "Jaw", (HINGE - J @ HINGE) * HEAD_K, R=J, k=HEAD_K)
    K.skull(f, W.jawed(c["main"], MAW, rows=6, top=c["top"], tip=1), rows=SKULL)
    K.cheeks(f, c["main"], rows=[(-.76, (.12, .37), -.23, -.02, .05), (-.38, (.20, .58), -.35, .06, .08), (.04, (.20, .74), -.45, .11, .10), (.36, (.20, .62), -.41, .07, .09)])
    W.lips(f, c["pale"], MAW, [(-1.51, (.0, .19), -.13, -.01, .04), (-1.28, (.0, .305), -.16, .0, .05), (-.86, (.10, .37), -.20, -.03, .05), (-.48, (.16, .53), -.26, -.08, .05), (-.18, (.20, .64), -.31, -.14, .04)])
    K.jaw(j, W.jawed(c["main"], MAW, MAW, c["belly2"], 4, c["belly"]), rows=[(-.06, -.56, -.19, .35, .42, .11), (-.50, -.52, -.20, .31, .37, .10), (-.96, -.45, -.19, .21, .26, .07), (-1.28, -.39, -.18, .16, .19, .05), (-1.40, -.33, -.21, .10, .13, .03)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, c["main"]), c["main"], c["top"], c["deep"], c["pit"], fall=-17, slant=-16, s=1.02)
    K.brow(f, c["pale"], ((.06, -.98, .36), (.25, -.82, .47), (.51, -.46, .59), (.72, -.04, .70)), .115, .085)
    for s in (1, -1):
        W.spot(clay, "Head", f.at((.12 * s, -1.42, .20)), (.4 * s, -.7, .7), .060, c["pit"], .02)
    W.tube(j, [(0, -.30, -.20), (0, -.70, -.14), (0, -1.0, -.14), (0, -1.18, -.17)], [(.21, .05), (.21, .07), (.15, .06), (.07, .03)], (0, 0, 1), tone((255, 120, 140)), part="JawFace", twin=False)
    W.teeth(f, "HeadFace", [(.44, -.52, -.21), (.35, -.90, -.16), (.29, -1.26, -.14), (.16, -1.46, -.12)], 6, .050, .19, IVORY, grow=(.8, 1))
    W.teeth(j, "JawFace", [(.34, -.52, -.20), (.24, -.92, -.19), (.17, -1.24, -.18), (.08, -1.38, -.19)], 6, .046, .17, IVORY, down=(0, 0, 1), grow=(.8, 1))
    W.spike(clay, "HeadFace", [f.at(p) for p in ((.23, -1.32, -.08), (.27, -1.40, -.28), (.24, -1.33, -.50))], (0, -1, 0), .075 * HEAD_K, IVORY, twin=True, tip=.12)
    barb = F.curve([(.24, -1.34, .12), (.60, -1.62, .04), (1.02, -1.42, -.20), (1.30, -.92, -.32), (1.52, -.38, -.20), (1.64, .02, .10)], 14)      # 30 December: one sweep that ends in a point, it had been bent wire
    W.tube(f, barb, [(r, r) for r in np.linspace(.066, .010, 15)], (0, 0, 1), [c["main"]] * 8 + [c["pale"]] * 6, part="HeadFace", n=5)
    for y, z, l in ((.10, .30, .80), (.15, -.02, .98), (.20, -.32, .70)):                                      # gills: three blades that stand out behind the cheek
        o, d, e = f.at((.44, y - .08, z)), X.unit((.85, .95, z * .9)), A((0, .3, -1.0))
        W.fin(clay, "Head", [o, o + d * l * .6, o + d * l * 1.2], [.50 * l, .64 * l, .07], np.cross(d, e), [c["deep"], c["main"], c["pale"]], m=3, thick=.26, back=e, lead=[GOLD], twin=True)
    if coral:                                               # branches of coral
        main = F.curve([(.24, .06, .50), (.62, .34, 1.10), (.78, .30, 1.68), (.70, .02, 2.18)], 6)
        W.spike(clay, "Head", [f.at(p) for p in main], (0, -.3, 1), .15 * 1.2, [CORAL[0], CORAL[0], CORAL[1], CORAL[1], CORAL[2], CORAL[2]], twin=True, tip=.14)
        for i, d, l in ((1.4, (.80, -.40, .55), .42), (2.6, (.35, .80, .75), .48), (4.0, (.85, -.20, .70), .42)):
            o, d = main[int(i)] + (main[int(i) + 1] - main[int(i)]) * (i % 1), X.unit(d)
            W.spike(clay, "Head", [f.at(p) for p in (o - d * .05, o + d * l * .5, o + d * l + (0, 0, .08))], (0, -1, .3), .115, [CORAL[1], CORAL[2]], twin=True, tip=.14)
        a = main
    else:                                                   # swept horns
        W.spike(clay, "Head", [f.at(p) for p in HORN], (0, -.4, 1), .235, [c["deep"], c["top"], c["top"], c["pale"], IVORY, IVORY], twin=True, tip=.10, full=1.4)
        a = HORN
    W.tube(f, [a[0] - (a[1] - a[0]) * .12, a[0] + (a[1] - a[0]) * .45], [(.225, .225), (.205, .205)] if not coral else [(.175, .175), (.165, .165)], (0, -.4, 1), GOLD)
    own.set(q.head)


def fish(clay, q):
    c, n = q.c, q.name
    skin = lambda i, a: c["top"] if a < 40 else c["main"] if a < 112 else c["belly"] if i % 2 else c["belly2"]   # noqa: E731
    for part, i0, i1 in ((n["Body"], 0, 8), (n["Tail"], 8, 14)):
        r = slice(i0, i1 + 1)
        W.limb(clay, part, q.line[r], q.ups[r], [(a, h * .96) for a, h in zip(q.w[r], q.h[r])], skin, n=10)
    W.joint(clay, n["Tail"], q.line[8], q.ways[8], q.ups[8], (q.w[8], q.h[8] * .96), skin)
    for i in range(1, 11):                                  # one row of broad scales on each shoulder, smaller to the tail
        part, k = (n["Body"] if i < 8 else n["Tail"]), .34 + q.w[i] * .30
        for s in (1, -1):
            g = np.radians(50)
            o = X.unit(q.sides[i] * s * np.sin(g) / q.w[i] + q.ups[i] * np.cos(g) / q.h[i])
            p = q.line[i] + q.sides[i] * s * np.sin(g) * q.w[i] * .97 + q.ups[i] * np.cos(g) * q.h[i] * .93
            clay.tube(part, [p - q.ways[i] * .16, p + q.ways[i] * k * .5 + o * .06, p + q.ways[i] * k * 1.15 + o * .09], [(k * .62, .05), (k * .70, .07), (k * .22, .04)], o, [c["main"], c["pale"]], n=4)
    # sails: a high one on the back, a low one under it, fans at the breast and at the tail
    veil, bone = [c["deep"], c["top"], c["main"], c["pale"]], [c["deep"], c["top"], c["pale"]]
    on = q.on
    idx = (1, 3.0, 5.0, 7.2)
    roots = [on(q.line, k) + on(q.ups, k) * on(q.h, k) * .80 for k in idx]
    W.fan(clay, n["Body"], [(r, r + on(q.ups, k) * (l + .05) + on(q.ways, k) * l * .72) for r, k, l in zip(roots, idx, (.80, 1.75, 1.60, .65))], q.sides[4], veil, .06, bone, .095, .24, .10)
    idx = (9.4, 10.8, 12.2)
    roots = [on(q.line, k) - on(q.ups, k) * on(q.h, k) * .75 for k in idx]
    W.fan(clay, n["Tail"], [(r, r - on(q.ups, k) * l + on(q.ways, k) * l * .9) for r, k, l in zip(roots, idx, (.70, .92, .45))], q.sides[11], veil, .05, bone, .070, .24, .10)
    e, d, s, u = q.line[14], q.ways[14], q.sides[14], q.ups[14]
    for k in (1, -1):                                       # the tail: two veils that open like a bird's
        bones = [(e - d * .12 + u * k * .16 * v + s * .04 * k, e + (d * a + u * k * g + s * k * z) * 2.1) for v, (a, g, z) in zip((.2, .7, 1.2), ((1.0, .12, .05), (1.24, .74, .26), (.62, 1.16, .32)))]
        W.fan(clay, n["Tail"], bones, s, veil, .06, bone, .095, .26, .10)
    for k, tag in ((1, "FinL"), (-1, "FinR")):
        i = 2
        root, o = q.line[i] + q.sides[i] * k * q.w[i] * .80 - q.ups[i] * q.h[i] * .32, q.sides[i] * k
        bones = [(root + q.ways[i] * .17 * v, root + o * a + q.ways[i] * g - q.ups[i] * z) for v, (a, g, z) in enumerate(((1.55, -.10, -.35), (2.10, .85, -.05), (1.80, 1.75, .35), (.85, 1.85, .70)))]
        W.fan(clay, n[tag], bones, q.ups[i], veil, .07, bone, .110, .22, .10)
        clay.tube(n[tag], [root - o * .22, root + o * .10, root + o * .34], [(.34, .24), (.36, .25), (.24, .15)], q.ups[i], c["main"])


def sculpt(b, clay):
    for n in ("TwinHead", "TwinHeadGlow"):                  # the kit clears the round rims of the eyes only from a part called Head
        K.empty(b.pet.parts[n])
    for own, q in zip(b.own, (ONE, TWO)):
        head(own, q, q is TWO)
        fish(clay, q)


# ------------------------------------------------------------------------------------------------ their things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    d, m, l = X.tones("gold")
    for own, q, stone in zip(b.own, (ONE, TWO), ((255, 122, 150), (48, 214, 200))):
        own.spark(b, EYES * HEAD_K, LOOK, .040)
        o = own.m @ X.unit((0, -.62, .78))                  # the star on its brow
        p = W.touch(clay, q.head["Head"], own.at(A((0, -.46, .56)) * HEAD_K), o)
        b.solid(q.head["Head"], [F.gem(p + o * .05, o, 4, .50, .22, .10)], lambda c, n: F.mix(d, l, np.clip(.45 + .6 * n[:, 2], 0, 1)))
        b.solid(q.head["HeadGlow"], [F.gem(p + o * .10, o, 4, .34, .12, .12)], GLOW)
        pts = {}                                            # the stars of Pisces along its side
        for k in (1, -1):
            for i in (3, 5, 7, 9):
                a = q.sides[i] * k
                pts[k, i] = W.touch(clay, q.name["Body"] if i < 8 else q.name["Tail"], q.line[i] - q.ups[i] * q.h[i] * (.24 if i in (5, 9) else .02), a) + a * .03, a
            for i, r in ((3, .32), (5, .20), (7, .26), (9, .18)):
                b.solid(q.name["Glow"], [F.gem(pts[k, i][0], pts[k, i][1], 4, r, r * .29, .10)], GLOW)
            for i in (3, 5):
                (p, a), (z, e) = pts[k, i], pts[k, i + 2]
                h = W.touch(clay, q.name["Body"], (p + z) / 2, a + e) + X.unit(a + e) * .03
                put(q.name["Glow"], X.beam(p, h, a, q.ups[i], .05, .06, GLOW), X.beam(h, z, e, q.ups[i], .05, .06, GLOW))
        c = q.line[1] * .4 + q.line[2] * .6                 # a collar of gold where the cord is tied, a pearl in the colour of the other fish below it
        w, h, v = q.w[1] * .4 + q.w[2] * .6, (q.h[1] * .4 + q.h[2] * .6) * .97, q.ways[1]
        body = q.name["Body"]
        put(body, W.band(c, v, q.ups[1], (w, h), [d, m, l, m, tuple(q.c["top"][1]), m, l, m, d, d], ((-.22, -.08), (-.22, .07), (-.16, .13), (-.10, .13), (-.08, .06), (.08, .06), (.10, .13), (.16, .13), (.22, .07), (.22, -.08))))
        p = W.touch(clay, body, c, (0, 0, -1)) + (0, 0, -.10)
        put(body, X.link(p + (0, -.02, -.06), (0, 0, 1), (0, -1, 0), .34, .30, .055, "gold"), *X.jewel(p + (0, -.06, -.46), (0, -1, 0), .20, stone, "gold", 8, long=1.15))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
