"""SeleneSwan in the MIX look: clasps of gold on her shanks, a breastplate of silver feathers under the moon, moonstones in the collar"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
BARE = ("Head",)
SIZE = {"Neck": .72, "Neck2": .72}
X.STEPS.update(feather=(0, .70), covert=(0,))          # four wings: a covert is one block, a long feather two, the second one its blue tip
SILVER = ((88, 108, 190), (176, 194, 240), (240, 246, 255))
STONE = (150, 190, 255)


def before(b):
    X.drop(b, "Body", lambda mid, col: mid[1] < -.9 and 2.9 < mid[2] < 4.7)
    for s, tag, y in ((1, "L", -.22), (-1, "R", .20)):
        c = np.array((.76 * s, .44 + y, 1.26)) * .16 + np.array((.82 * s, .10 + y, 0)) * .84 + (0, 0, .06)
        X.drop(b, "Leg" + tag, lambda mid, col: np.linalg.norm(mid - c) < .16 or mid[2] > 1.3 and min(col) > 100)      # noqa: B023  the old ring, the tufts on the thigh

        for n in ("Wing" + tag, "Fin" + tag):               # the moonstones at the wrists stand clear of the feathers
            X.shift(b, n, lambda mid, col: col[0] > 1.15 * col[2], (0, -.16, 0))
            X.shift(b, n + "Glow", lambda mid, col: True, (0, -.16, 0))


def dress(b, M):
    B = M["Body"]
    for z, count, gap in ((3.02, 3, .44), (3.40, 4, .42), (3.78, 3, .42), (4.12, 2, .42)):
        for x in (np.arange(count) - (count - 1) / 2) * gap:
            y = min(B.face((x + dx, 0, z - dz), (0, -1, 0))[1] for dx in (-.1, .1) for dz in (.05, .35))
            b.put("Body", X.scale((x, y - .06, z + .10), np.array((x * .5, -1, -.12)), (0, .10, -1), .64, gap * .54, SILVER, .07), studs=False)
    for s, tag, y in ((1, "L", -.22), (-1, "R", .20)):
        heel, foot = np.array((.76 * s, .44 + y, 1.26)), np.array((.82 * s, .10 + y, 0))
        b.put("Leg" + tag, X.shackle(heel * .30 + foot * .70, heel - foot, .25, .30, "gold"), studs=False)
