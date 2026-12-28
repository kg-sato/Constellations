"""LunaMoth, version B: the queen of the night moths, upright in the air. Four great wings, each one thick plate with slanting edges and a violet hem, an eye that stares through each of
them; a ruff of long cream fur, a hind body in one piece that curls forward in bands of mint and violet, four arms with two scythes to a hand, a narrow violet mask. Kept as they are: her
antennae like combs and the stardust. Finely cut are only her things: diadem, jewel and chain, bangles, the eyes on the wings.
    python tools/art/turn.py tools/art/beasts_form/B/LunaMoth.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _moon  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LunaMoth", "slit", 1.0, 1.0, 4.2, .07
FACE = 4.6
CLOSE = [("Shin1L", 4.0, 8, 40), ("WingL", 6.4, 6, 0), ("Body", 4.6, 8, 60), ("Tail", 5.0, 8, 110), ("Body", 5.0, 14, 170)]
POSE = {"Leg1L": (-16, 0, 0), "Shin1L": (-12, 0, 0), "Leg1R": (12, 0, 0), "Leg2L": (12, 0, 0), "Leg2R": (-12, 0, 0), "Head": (-8, 0, 12), "Tail": (12, 0, 8), "WingL": (0, 0, 20), "WingR": (0, 0, -20), "FinL": (0, 0, 14), "FinR": (0, 0, -14)}
SHADE = .75
COAT = K.fur((190, 112, 200), (116, 54, 132), (74, 30, 92), (44, 18, 60))
TOP, HIDE, LOW, NIGHT = COAT(.42), COAT(), COAT(-.42), COAT(-.90)
MINT = K.fur((206, 255, 192), (138, 228, 150), (72, 172, 122), (40, 116, 96))
CREAM, BONE = ((255, 252, 234), (255, 246, 220), (214, 186, 186)), ((238, 206, 214), (218, 178, 196), (158, 112, 144))
RUFF = K.fur((255, 253, 238), (250, 232, 214), (224, 176, 194), (180, 124, 160))
WING = [((132, 226, 152), (96, 200, 134), (58, 146, 104)), ((178, 246, 170), (150, 232, 154), (92, 176, 122)), ((204, 252, 190), (178, 244, 168), (118, 192, 134)), ((226, 254, 208), (206, 252, 188), (148, 204, 152)), ((250, 254, 228), (238, 252, 212), (186, 212, 172))]
HEM, TIP = ((134, 66, 150), (98, 42, 112), (60, 24, 76)), ((176, 98, 184), (150, 74, 156), (94, 42, 104))
PIT, LIGHT, DEEP, PLUM = ((36, 16, 48), (26, 10, 36), (16, 6, 24)), (255, 120, 196), (44, 18, 58), (92, 38, 104)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, EYES, LOOK = A((0, -.52, 6.02)), 1.22, 8, A((.375, -.60, .13)), X.unit((.50, -.85, .18))
HIND = F.curve([(0, .15, 4.45), (0, .55, 3.70), (0, .82, 2.80), (0, .62, 1.90), (0, .02, 1.36), (0, -.62, 1.42)], 9)
WIDE = A([.54, .68, .76, .74, .67, .58, .48, .36, .25, .12])
ARMS = (("1", (.52, -.32, 5.05), (1.42, -1.00, 5.62), (1.30, -2.35, 5.02), .27), ("2", (.50, -.34, 4.52), (1.30, -.95, 4.12), (.92, -1.85, 3.22), .23))
# the wings: front edge and back edge as (outward, up) from the root, where the eye sits, its size, how far the wing leans back, how far the eye rolls
WINGS = (("WingL", (.34, .12, 5.12), [(0, 0), (.95, 1.30), (2.30, 2.70), (3.70, 3.40), (4.95, 3.55)], [(0, -.45), (1.05, -.35), (2.45, -.20), (3.85, .85), (4.95, 3.40)], (2.72, 1.28), .92, math.radians(16), 16),
         ("FinL", (.34, .42, 4.72), [(.1, 0), (1.55, .10), (2.75, -.62), (2.95, -1.75), (2.60, -2.75), (3.05, -3.95), (2.75, -5.10)],
          [(0, -.45), (.42, -1.15), (.95, -2.05), (1.55, -2.75), (1.95, -3.20), (2.35, -4.10), (2.62, -5.05)], (1.90, -1.25), .56, math.radians(16) + .10, 10))


def spread(root, back):
    return lambda u, v: A((root[0] + u * math.cos(back), root[1] + u * math.sin(back) + .035 * u * u, root[2] + v))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Ear", "Dust", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .39, .225, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a narrow mask, round above, a small mouth between the mandibles
    skull=[(.36, -.26, .46, .34, .38, .11), (.04, -.38, .56, .44, .50, .15), (-.28, -.44, .53, .36, .46, .14), (-.54, -.46, .40, .24, .30, .10), (-.74, -.42, .20, .15, .18, .06), (-.83, -.34, .06, .11, .12, .04)],
    cheek=[(-.44, (.07, .28), -.42, -.16, .06), (-.16, (.09, .48), -.42, -.02, .09), (.14, (.09, .52), -.35, .06, .09), (.30, (.09, .44), -.26, .03, .07)])


def head(b, clay):
    f = b.head
    K.skull(f, HIDE, rows=HEAD["skull"])
    K.cheeks(f, HIDE, rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, LOW, TOP, PIT, fall=-17, slant=-16, s=1.06)
    K.brow(f, TOP, ((.045, -.90, .18), (.20, -.80, .34), (.46, -.54, .50), (.78, -.08, .68)), .125, .085)
    for path, w in ((((.14, -.56, -.28), (.50, -.94, -.44), (.42, -1.34, -.68), (.04, -1.52, -.80)), .19), (((.10, -.62, -.36), (.17, -.86, -.66), (.05, -.98, -.90)), .085)):
        M.prong(clay, "Head", [f.at(q) for q in path], (0, .3, 1), w, w * 1.15, (BONE, CREAM, CREAM), 6, (.8, 1, .94, .74, .44, .06), twin=True)


def body(clay):
    M.bent(clay, "Body", [(0, .16, 4.06), (0, .11, 4.55), (0, .07, 5.02), (0, -.12, 5.50), (0, -.36, 5.92)], [(.56, .54), (.78, .72), (.88, .76), (.62, .58), (.44, .42)], (1.0, 0, 0), HIDE)
    clay.tube("Body", [(.24, -.04, 5.06), (.62, -.20, 5.12), (.84, -.30, 5.10)], [(.42, .42), (.42, .42), (.26, .26)], (0, 0, 1), HIDE, twin=True)
    for z, y, w in ((4.62, -.62, .46), (4.32, -.52, .42), (4.06, -.42, .34)):                                      # pale shields on her front
        clay.lock("Body", [(0, y + .04, z + .30), (0, y - .06, z), (0, y - .02, z - .26)], (0, -1, 0), w, .12, (CREAM,), slim=(1, .84))
    # the ruff: two rounds of long locks over a soft base in nearly their own colour
    M.bent(clay, "Body", [(0, .02, 5.04), (0, -.10, 5.42), (0, -.28, 5.80)], [(.92, .82), (.86, .78), (.56, .54)], (1.0, 0, 0), RUFF(-.35))
    for z, y, rx, rz, turn, long, tones in ((5.26, .0, .94, .84, 0, .96, ((RUFF(-.35), RUFF(-.1), RUFF(.2)), (RUFF(-.45), RUFF(-.2), RUFF(.1)))), (5.62, -.14, .76, .70, 15, 1.0, ((RUFF(-.1), RUFF(.2), RUFF(.5)), (RUFF(-.2), RUFF(.1), RUFF(.4))))):
        clay.strands("Body", (0, y, z), rx, rz, np.arange(12) * 30 + turn, long, .28, tones, back=(0, .06, -1), curl=((.50, .0, .40), (.14, .0, .34), (-.06, .0, .30)), thick=.085, slim=(1, .84, .50))
    # the hind body: one piece, bands of mint and violet, a sting of light
    line, size, tone = [], [], []
    for i in range(8):
        for t, q in ((.0, .92), (.16, 1.05), (.78, 1.05)):
            w = (WIDE[i] * (1 - t) + WIDE[i + 1] * t) * q
            line.append(HIND[i] * (1 - t) + HIND[i + 1] * t)
            size.append((w, w * .96))
            tone.append((MINT(-.1), MINT())[t > 0] if i % 2 else (LOW, HIDE)[t > 0])
    M.bent(clay, "Tail", [*line, HIND[-1]], [*size, (.13, .13)], (1.0, 0, 0), tone)
    d = X.unit(HIND[-1] - HIND[-2])
    M.thorn(clay, "TailGlow", [HIND[-1] - d * .24, HIND[-1] + d * .45, HIND[-1] + d * .95 + (0, 0, .30)], (1, 0, 0), .19, (SHINE,), slim=(1, .8))


def wings(b, clay):
    b.eyes = []
    for part, root, lead, trail, eye, size, back, roll in WINGS:
        turn, m, cols = spread(root, back), 9, (0, .32, .62, .86, 1)
        a, c = (F.curve([(u, v, 0) for u, v in q], m)[:, :2] for q in (lead, trail))
        c[1:-1] += (c - a)[1:-1] * np.where(np.arange(1, m) % 2, .10, -.05)[:, None]                              # a notched back edge
        surf = M.net([[turn(*(p * (1 - t) + q * t)) + (0, -.16 * math.sin(math.pi * t) * min(1, i / 3), 0) for t in cols] for i, (p, q) in enumerate(zip(a, c))])
        M.sheet(clay, part, surf, (0, 10, 20, 30, 40), tuple(range(0, 91, 10)), lambda i, j: TIP if i == 8 else HEM if j == 3 else WING[min(i * 5 // 8, 4)], WING[1], thick=.18, cut=.09, lift=.09, twin=True)
        clay.tube(part, [turn(*p) for p in a], [(q, q) for q in (.21, .20, .18, .16, .14, .12, .11, .10, .08, .04)], (0, 1, 0), HIDE, twin=True)               # its front edge
        near = min(((np.linalg.norm((surf(x, y) - turn(*eye))[[0, 2]]), x, y) for x in range(4, 37, 2) for y in range(4, 86, 2)))
        p, R = M.around(surf, *near[1:])
        b.eyes.append((part, A((turn(*eye)[0], p[1], turn(*eye)[2])), -R[:, 2] if R[1, 2] > 0 else R[:, 2], size, roll))
        if part == "WingL":                                 # thorns on it
            for i in (3, 5, 7):
                o, q = turn(*a[i]), (.80, .50, .66)[i % 3]
                n = X.unit(o - turn(*(a[i] - A((-.30, .42)))))
                d = X.unit(turn(*a[i + 1]) - turn(*a[i - 1]))
                M.thorn(clay, part, [o - n * .04, o + n * q * .5 + d * q * .06, o + n * q * .95 + d * q * .34], (0, 1, 0), .20 * q + .04, (BONE, CREAM), slim=(1, .7), twin=True)


def limbs(clay):
    for n, h, k, e, r in ARMS:
        for x, side in ((1, "L"), (-1, "R")):               # by hand: the kit does not know the twin of Leg1L
            v = A((x, 1, 1))
            h_, k_, e_ = A(h) * v, A(k) * v, A(e) * v
            d, t = k_ - h_, X.unit(e_ - k_)
            clay.tube("Leg" + n + side, [h_ - d * .18, h_ + d * .12, h_ + d * .45, h_ + d * .84, k_], [(q * r, q * r) for q in (.85, 1.18, 1.22, .94, .8)], (0, -1, .1), HIDE)
            for q in (.42, .70):
                p = h_ + d * q + (0, 0, r * .8)
                M.thorn(clay, "Leg" + n + side, [p, p + (0, .06, r * 1.0), p + (0, .20, r * 1.9)], (1, 0, 0), r * .55, (MINT(-.2), MINT(.4)), slim=(1, .7))
            clay.add("Shin" + n + side, k_, (r * .95,) * 3, (20, 30, 10), LOW, bev=r * .28)
            g = e_ - k_
            clay.tube("Shin" + n + side, [k_, k_ + g * .20, k_ + g * .48, k_ + g * .74], [(r * .78, r * .78), (r, r), (r * .84, r * .84), (r * .90, r * .80)], (0, 0, 1), HIDE)
            for q in (-1, 1):                               # two scythes to a hand
                w = k_ + g * .66 + (q * r * .70, 0, 0)
                M.thorn(clay, "Shin" + n + side, [w, w + t * .50 + (q * r * .9, 0, .16), w + t * .95 + (q * r * .8, 0, -.10), w + t * 1.05 + (q * r * .3, 0, -.56)], (1, 0, .1), r * .94, (BONE, CREAM, CREAM), slim=(1, .90, .56))


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    wings(b, clay)
    limbs(clay)


# ------------------------------------------------------------------------------------------------ her things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    flat = lambda col, *s: F.bare(list(s)).paint(lambda c, n: np.tile(A(col, float), (len(c), 1)))               # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    put("Head", G.place(G.brow(.62 * f.k, G.GOLD, [(0, DEEP), (.5, PLUM), (1, (150, 74, 156))], (255, 160, 214)), f.at((0, -.88, .50)), (0, -1, .55)))
    put("HeadGlow", K.stone(f.at((0, -.88, .50)) + (0, -.12, .25), (0, -1, .55), .13, LIGHT, X.tones("gold")))
    jewel, shine = G.split(G.place(G.tag(.80, G.GOLD, LIGHT, LIGHT), (0, -1.10, 4.98), (0, -1, -.10)), LIGHT)
    put("Body", jewel)
    put("BodyGlow", shine)
    for s in (1, -1):
        put("Body", X.chain([(.10 * s, -1.08, 5.34), (.46 * s, -.92, 5.56), (.74 * s, -.52, 5.76)], .20, .15, .035, "gold"))
    # an eye that stares through every wing, a slit in it, a heavy brow over it
    octo = lambda r, sx, sy: [(math.cos((i + .5) * math.pi / 4) * r * sx, math.sin((i + .5) * math.pi / 4) * r * sy) for i in range(8)]                       # noqa: E731
    for part, e, n, size, roll in b.eyes:
        right = X.unit(np.cross(-n, (0, 0, 1.0)))
        up, q = np.cross(right, -n), math.radians(roll)
        if right[0] < 0:
            right = -right
        right, up = right * math.cos(q) + up * math.sin(q), up * math.cos(q) - right * math.sin(q)
        disc = lambda pts, deep: F.hull([e + right * x * size + up * y * size + n * d for x, y in pts for d in (-deep, deep)])                              # noqa: E731, B023
        for col, pts, deep in ((PLUM, octo(1.26, 1.2, .92), .15), ((255, 248, 222), octo(.95, 1.2, .92), .18), (DEEP, octo(.76, 1.2, .95), .21), ((132, 62, 142), [(0, .52), (.14, 0), (0, -.52), (-.14, 0)], .29),
                               ((132, 62, 142), [(-1.20, -.10), (-1.10, .26), (1.10, 1.02), (1.30, .60), (.2, .34)], .33)):
            M.both(b, part, flat(col, disc(pts, deep)))
        M.both(b, part + "Glow", flat(LIGHT, disc(octo(.58, 1.2, .95), .25)))
    for i in (1, 3, 5):                                     # lights along the hind body
        p, t, side = F.along(HIND, i)
        c = np.cross(side, t)
        side = side if side[0] > 0 else -side
        d = X.unit(side - c * .35 * (1 if c[1] > 0 else -1))
        M.both(b, "TailGlow", G.place(G.stone(.13 - .008 * i, LIGHT, 6, .5), p + d * WIDE[i] * 1.06, d))
    for n, h, k, e, r in ARMS:                              # the bangles of a queen
        for x, side in ((1, "L"), (-1, "R")):
            v = A((x, 1, 1))
            for q in (.26, .40):
                b.solid("Shin" + n + side, [_moon.ring((A(k) + (A(e) - A(k)) * q) * v, (A(e) - A(k)) * v, r * 1.12, .045, 8, 1.4)], (255, 204, 92))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
