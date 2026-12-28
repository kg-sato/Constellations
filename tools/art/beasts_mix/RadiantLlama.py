"""RadiantLlama in the MIX look: a qilin whose mane and tail are waves of blocks from magenta to white, antlers with rings of gold, a mail of gold scales down its throat, lames
of violet enamel on shoulders and haunches, cuffs with stones, clouds of blocks under its hooves"""
import importlib.util
import os

import numpy as np

import _fine as X
import _hair as Hair
import beast_facets as F


def of(name):
    """another file of this folder: the builder beside it has the same name"""
    s = importlib.util.spec_from_file_location("mix_" + name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


_tuft, SHAPES = X.tuft, dict(Hair.SHAPES)
WAVE, IGUANA, SCARAB = of("SirenManatee").wave, of("SunbaskIguana"), of("SunScarab")
PUPIL, FIERCE, EYE = "slit", .95, 1.15
SIZE = {"Head": .58, "Jaw": .58}
TILT = {"Head": 13, "Jaw": 30}
A = np.array
LIGHT, MAGENTA = (255, 150, 214), (214, 50, 150)
ENAMEL, SILK, NIGHT = ((214, 140, 46), (104, 62, 206), (255, 214, 104)), ((214, 140, 46), (226, 60, 150), (255, 214, 104)), ((40, 22, 92), (86, 50, 176), (160, 120, 240))
TURN = F.turn((13, 0, 0))
at = lambda *p: TURN @ A(p, float) * 1.62 + A((0, -2.72, 9.95))                                                  # noqa: E731  a place on its head, as in the builder


def tuft(path, out, wide, high, shape, *a, **k):
    """its hair is blown by a wind that only it feels: every lock bends"""
    if isinstance(shape, str) and shape in ("feather", "covert"):
        return _tuft(path, out, wide, high, shape, *a, **k)
    mane = len(path) == 13                                  # stream() of the builder: the long locks of the mane
    return WAVE(path, out, wide * (.86 if mane else 1), high, SHAPES[shape] if isinstance(shape, str) else shape, *a, **k, cut=(0, .32, .60, .83, 1) if mane else (0, .40, .74, 1))


X.tuft = tuft


def puffs(b, part, c, boxes):
    """a cloud of blocks"""
    got = [F.hull([A(c) + (x + i * p, y + j * q, z + k * h) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) for x, y, z, p, q, h in boxes]
    b.put(part, F.bare(got).paint(lambda p, n: F.mix((255, 158, 206), (244, 246, 255), np.clip(.62 + .6 * n[:, 2], 0, 1))), studs=False)


def before(b):
    parts = b.pet.parts
    for n, p in parts.items():                              # white goes blind in the light of the game
        if p.kind == "part":
            p.cols = [tuple(np.minimum(A(c, float), (226, 224, 247))) if u else c for c, u in zip(p.cols, p.uvs)]
    p = parts["Head"]                                       # a painted muzzle looks like a pig's
    p.cols = [(222, 214, 244) if u and c[0] > c[1] + 25 else c for c, u in zip(p.cols, p.uvs)]
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) > .5 and mid[2] > 10.8 and col[2] < col[0] - 20)              # antlers
    X.drop(b, "Neck", lambda mid, col: True)
    X.drop(b, "NeckGlow", lambda mid, col: True)
    X.drop(b, "Body", lambda mid, col: -1.2 < mid[1] < 2.0 and (mid[2] < 6.0 and abs(mid[0]) > .5 or mid[2] < 5.0 or min(col) > 150 or abs(mid[0]) < .3 and abs(mid[1] - .55) < .4 and mid[2] < 6.1))
    X.drop(b, "BodyGlow", lambda mid, col: abs(mid[0]) > .5)
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        p = parts["Leg" + tag]                              # the painted stars would be crumbs under the lames
        p.sign, p.cols = [False] * len(p.faces), [(222, 214, 244) if c[0] > c[1] + 40 else c for c in p.cols]
        X.drop(b, "Leg" + tag + "Glow", lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: min(col) > 150 or mid[2] > .62)
        if tag[0] == "F":
            X.drop(b, "Shin" + tag + "Glow", lambda mid, col: True)


def stone(b, part, p, out, r, up=(0, 0, 1)):
    SCARAB.light(b, part, p, out, r, up, LIGHT)


def dress(b, M):
    for tag, y, z, x0, y0 in (("FL", -1.30, 5.62, 1.24, -2.25), ("FR", -1.22, 5.62, -1.24, -1.42), ("HL", 1.72, 5.50, 1.26, 1.85), ("HR", 1.72, 5.50, -1.26, 2.62)):
        low = M["Body"].c[2]
        s, n = 1 if tag[1] == "L" else -1, "Leg" + tag
        x = max(abs(M[n].face((0, y, z - d), (s, 0, 0))[0]) for d in (.3, .7, 1.1))
        IGUANA.lames(b, n, (s * (x + .06), y, z), (s, 0, .10), .72, .80, ENAMEL, 3, .10)
        stone(b, n, (s * (x + .22), y, z - .40), (s, 0, .10), .20)
        n = "Shin" + tag
        z0, z1 = (1.45, 1.95) if tag[0] == "F" else (1.30, 1.62)
        lo, hi = M[n].box(z0 - low, z1 - low)                # the grid begins at the creature's lowest point
        b.put(n, X.cuff((lo[0], lo[1], z0), (hi[0], hi[1], z1), NIGHT, "gold", .10, .065, stitches=False, buckle=False, rivets=False), studs=False)
        if tag[0] == "F":
            stone(b, n, ((lo[0] + hi[0]) / 2, lo[1] - .14, (z0 + z1) / 2), (0, -1, 0), .19)
        puffs(b, n, (x0, y0, low), ((0, 0, .52, .68, .68, .46), (.10, -.76, .34, .58, .38, .33), (-.74, -.10, .31, .38, .56, .30), (.76, .08, .35, .38, .52, .34), (-.06, .78, .29, .54, .36, .28)))
    for tag, y in (("FL", -1.9), ("FR", -1.35)):            # guards of violet enamel down the front of its forelegs
        x = 1.2 if tag[1] == "L" else -1.2
        p = min((M["Leg" + tag].face((x + e, 0, z), (0, -1, 0)) for e in (-.2, .2) for z in (3.9, 3.4, 3.0)), key=lambda q: q[1])
        b.put("Leg" + tag, X.plate((x, p[1] - .04, 4.05), (0, -1, .05), (0, 0, -1), .34, 1.15, ENAMEL, .09, .22, rivets=False), studs=False)
    for s in (1, -1):                                       # a cloth of magenta enamel over its flanks
        x = max(abs(M["Body"].face((0, y, z), (s, 0, 0))[0]) for y in (.1, .8) for z in (4.8, 5.3))
        b.put("Body", X.plate((s * (x + .05), .42, 5.72), (s, 0, .06), (0, 0, -1), .60, 1.25, SILK, .10, .24), studs=False)
        stone(b, "Body", (s * (x + .20), .42, 5.20), (s, 0, .06), .19)
    puffs(b, "Body", (0, .55, 5.82), ((0, 0, .20, .70, .74, .30), (.62, -.30, .12, .34, .42, .22), (-.64, .24, .13, .34, .44, .23), (.08, .72, .10, .46, .32, .20)))
    B = M["Neck"]
    for i, z in enumerate(np.linspace(8.86, 6.55, 7)):      # gold scales down its throat, wider towards the breast
        p = min((B.face((x, 0, z - d), (0, -1, 0)) for x in (-.25, .25) for d in (.05, .35)), key=lambda q: q[1])
        b.put("Neck", X.scale((0, p[1] - .05 - .015 * (i % 2), z + .14), (0, -1, .14), (0, 0, -1), .62, .40 + .035 * i, "gold", .10), studs=False)
    stone(b, "Neck", (0, p[1] - .22, 6.36), (0, -1, .1), .26)
    B = M["Head"]
    X.nose(b, B, "Head", MAGENTA, .86, .46)
    g = B.snout                                             # gold scales on the bridge of its nose, the front one on top
    for i, t in enumerate((.96, .62, .28)):
        y = g["y0"] + (g["y1"] - g["y0"]) * t
        z = B.into(B.face(B.back(((g["x0"] + g["x1"]) / 2, y - .1, g["z0"])), B.R[:, 2]))[2]
        b.put("Head", X.seat(X.scale(((g["x0"] + g["x1"]) / 2, y + .18, z + .03), (0, -.22, 1), (0, -1, 0), .50, .20 - .02 * i, "gold", .07), B), studs=False)
    for s in (1, -1):                                       # antlers: a beam in four rings, tines with worn tips
        k = (lambda q: q) if s > 0 else X.mirror
        beam = [at(.22, .10, .50), at(.80, .46, 1.02), at(1.66, .56, 1.30), at(2.10, .12, 2.02)]
        horn = X.ringed_horn(beam, .27, (255, 214, 110), 4, .70, "gold")
        horn.c = [X.lighter(q, .28) for q in horn.c]
        b.put("Head", k(horn), studs=False)
        c = F.curve(beam, 40)
        for t, way, long in ((9, (.10, -.45, 1.0), .95), (17, (.45, .55, .75), 1.0), (25, (.20, -.35, 1.0), .90), (31, (1.0, .25, .25), .75)):
            w = X.unit(way)
            b.put("Head", k(X.claw([c[t] - w * .06, c[t] + w * long * .5 + (.06, 0, 0), c[t] + w * long + (.0, 0, .10)], .15, (255, 226, 150), up=(1, 0, .01))), studs=False)
