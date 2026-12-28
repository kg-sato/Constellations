"""MillenniumCrane in the MIX look: a neck and wing arms of white blocks, an ink throat, a breast of broad feathers in rows, black stilts with square toes"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F


def mate(pid):
    spec = importlib.util.spec_from_file_location("mix_" + pid, os.path.join(os.path.dirname(os.path.abspath(__file__)), pid + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C, P = mate("StarclawCrab"), mate("PiscesTwins")            # their limbs of blocks, their lighter feathers

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
LEAN = 2
TILT = {"Head": 10, "Jaw": 25}
A = np.array
SNOW, INK = ((168, 174, 212), (224, 230, 248), (240, 246, 255)), ((22, 20, 38), (56, 52, 84), (112, 106, 152))
PLUME = ((166, 174, 212), (222, 230, 248), (250, 250, 255))
NECK = F.curve([(0, -.70, 5.85), (0, -1.45, 6.35), (0, -1.62, 7.20), (0, -1.22, 8.10), (0, -1.30, 8.95), (0, -1.72, 9.42)], 11)
ARM = F.curve([(.45, .15, 6.10), (1.55, .45, 6.55), (2.55, .55, 7.65), (3.20, .30, 8.95), (3.55, .05, 9.85)], 6)


def before(b):
    P.again(b, "MillenniumCrane", fin=None)
    pale = lambda m, c: c[2] > c[0] and c[0] > 150                                                               # noqa: E731
    X.drop(b, "Body", pale)                                 # the crumpled small feathers
    X.drop(b, "Neck", pale)
    for n in ("Neck", "WingL", "WingR"):
        C.skinless(b, n)
    C.shank(b, "ShinL", (.62, -.20, 4.05), (.64, .42, 2.45), (.62, .02), (.32, .20, .15), INK, 0, 2.0, .17)
    C.shank(b, "ShinR", (-.70, -.80, 4.55), (-.72, -.50, 3.05), (-.70, -.95), (.32, .20, .15), INK, 1.75, 2.0, .17)


def dress(b, M):
    r = np.linspace(.50, .27, 12)
    side = A((1.0, 0, 0))
    for a, z in ((0, 2), (2, 5), (5, 8), (8, 11)):          # the neck in four blocks, ink runs down its throat
        p, q = NECK[a], NECK[z]
        d = X.unit(q - p)
        f = np.cross(side, d)
        f = f if f[1] < 0 else -f
        b.put("Neck", C.bar(p - d * .16, q + d * .10, side, r[a], r[a] * 1.04, SNOW, r[z] / r[a]), studs=False)
        if a:
            b.put("Neck", C.bar(p - d * .04 + f * r[a] * .92, q + d * .06 + f * r[z] * .92, side, r[a] * .56, .11, INK, r[z] / r[a]), studs=False)
    B = M["Body"]
    for z, count, gap in ((5.02, 3, .50), (5.40, 4, .48), (5.78, 5, .44), (6.12, 4, .42)):
        for x in (np.arange(count) - (count - 1) / 2) * gap:
            way = X.unit((x * .5, -1, 0))
            y = min(B.face((x + e, 0, z - g), (0, -1, 0))[1] for e in (-.1, .1) for g in (.05, .3, .5))
            b.put("Body", X.scale((x, y - .05, z + .06), way + A((0, 0, .20)), (0, 0, -1), .72, gap * .55, PLUME, .07), studs=False)
    for z, y in ((5.75, -.30), (5.45, .30), (5.15, .90)):   # and one row over each flank
        for s in (1, -1):
            for g in (0, .52):
                x = B.face((0, y + .1, z - g), (s, 0, 0))[0]
                b.put("Body", X.scale((x + .05 * s, y - .30, z - g), (s, 0, .10), (0, 1, -.35), .86, .30, PLUME, .07), studs=False)
    for s, t in ((1, "L"), (-1, "R")):
        g, q = A((0, 1.0, 0)), A((s, 1, 1))
        for (a, z), w in zip(((0, 2), (2, 4), (4, 6)), (.36, .30, .22)):
            d = (ARM[z] - ARM[a]) * .08
            b.put("Wing" + t, C.bar((ARM[a] - d) * q, (ARM[z] + d) * q, g, w, w, SNOW, .84), studs=False)
