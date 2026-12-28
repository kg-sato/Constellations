"""CloudSlime in the MIX look: an iron cuff with a lock and a torn chain round one square wrist, fingers on both fists"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.0
SIZE = {"ArmL": .93, "ArmR": .93}                         # arms and trunk both stand on the ground: with cubes of one size their level faces shared a plane
TILT = {"Head": 6, "Jaw": 20}
A = np.array
JELLY = (250, 112, 182)


def before(b):
    X.drop(b, "ArmL", lambda mid, col: abs(col[0] - col[2]) < 60 and col[0] < 200 and mid[2] > .3 and mid[1] > -1.75)      # the old cuff hung askew round the square arm


def dress(b, M):
    B = M["ArmL"]
    lo, hi = B.box(1.56, 1.70)
    z0, z1 = 1.40, 1.80
    b.put("ArmL", X.cuff((lo[0], lo[1], z0), (hi[0], hi[1], z1), "iron", "silver", .10, .07, stitches=False, buckle=False), studs=False)
    mid = (lo + hi) / 2
    f = A((mid[0], lo[1] - .10, (z0 + z1) / 2))
    for w, h, y0, y1, col in ((.26, .30, .02, .16, "iron"), (.20, .24, .14, .20, "silver")):
        d, m, l = X.tones(col)
        ro = lambda k, y: [f + (x * w * k, -y, z * h * k) for x, z in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))]      # noqa: E731, B023
        b.put("ArmL", X.rings([ro(1, y0), ro(1, y1), ro(.86, y1 + .04)], [m, l]), studs=False)
    b.put("ArmL", X.rings([[f + (x * .05, -y, z * .11 - .02) for x, z in ((-1, -1), (1, -1), (.6, 1), (-.6, 1))] for y in (.22, .26)], [(20, 22, 38)]), studs=False)
    o = A((hi[0] + .12, mid[1], z0 + .10))
    b.put("ArmL", X.stud(o, (1, 0, 0), .11, "silver", 8), X.chain([o + (.06, 0, -.04), o + (.14, -.02, -.40), o + (.12, -.05, -.98)], .34, .22, .045, "iron", (1, 0, 0)), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        B = M["Arm" + tag]
        lo, hi = B.box(.05, .75, lambda p: p[:, 1] < -1.0)
        w = (hi[0] - lo[0]) / 3
        for i in range(3):
            x = lo[0] + w * (i + .5)
            y = B.face((x, 0, .35), (0, -1, 0))[1]
            k = w * .44
            pts = [(x + a * k, y + c, z) for a in (-1, 1) for c, z in ((.10, .03), (-.20, .03), (-.30, .22), (-.24, .52), (.10, .66))]
            b.put("Arm" + tag, X.refine(F.bare([F.hull(pts)]).paint(lambda c, n: F.mix(F.mix(JELLY, (255, 204, 232), np.clip(n[:, 2], 0, 1) * .7), (206, 44, 136), np.clip(-n[:, 2], 0, 1) * .6)), 1.3), studs=False)
