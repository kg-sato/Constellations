"""SunrisePeacock in the MIX look: a pectoral of cast gold feathers with the stone in its middle, eyes that lie free under the gold brow"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, .92
SIZE = {"LegL": .90, "LegR": .93}                           # their planes may not meet those of the body
A = np.array
LIGHT = (112, 246, 255)


def before(b):
    X.drop(b, "Body", lambda mid, col: mid[1] < -.7 and mid[2] < 3.2 and min(col) > 120)                       # the fur behind the pectoral
    X.drop(b, "Body", lambda mid, col: mid[1] < -.8 and col[2] < 130 and 2.3 < mid[2] < 3.7)                   # the old pectoral sank into the breast
    X.drop(b, "BodyGlow", lambda mid, col: True)


def dress(b, M):
    B = M["Body"]
    for x, z, w, l in ((-.62, 3.18, .19, .62), (.62, 3.18, .19, .62), (-.34, 2.94, .21, .74), (.34, 2.94, .21, .74), (0, 2.76, .25, .84)):
        y = min(min(B.face((x + d, 0, z - e), (0, -1, 0))[1] for d in (-.1, .1) for e in (.1, .5)), -.9)
        b.put("Body", X.scale((x, y - .07 - .03 * (x == 0), z), (x * .5, -1, .06), (x * .35, 0, -1), l, w, "gold", .09), studs=False)
        if x == 0:
            set_, stone = X.jewel((0, y - .20, z - .34), (0, -1, .05), .17, LIGHT, "gold", 8, long=1.3)
            b.put("Body", set_, studs=False)
            b.put("BodyGlow", stone, studs=False)
