"""NebulaDragon in the MIX look: silver plates down neck and breast, three lames on each shoulder and haunch, greaves, scales on the bridge of its snout"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.25
TILT = {"Head": 8, "Jaw": 33}
HIDE = ((58, 26, 140), (112, 64, 214), (176, 130, 255))
throat = lambda z: np.interp(z, (3.85, 4.75, 5.65, 6.45, 6.95), (-1.55, -2.12, -2.10, -2.35, -2.95))         # noqa: E731


def before(b):
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .75)
    X.drop(b, "Neck", lambda mid, col: mid[1] < throat(mid[2]) - .1)
    X.drop(b, "Body", lambda mid, col: mid[2] < 2.9 or mid[1] < -1.2 and abs(mid[0]) < .6 and mid[2] < 4.4)


def dress(b, M):
    for i, z in enumerate((4.42, 4.84, 5.26, 5.68, 6.10)):  # from below, so that the upper one lies on the lower one
        p = M["Neck"].face((0, throat(z), z), (0, -1, 0))
        q = M["Neck"].face((0, throat(z), z - .3), (0, -1, 0))
        b.put("Neck", X.plate((0, min(p[1], q[1]) - .03 - .012 * i, z + .16), (0, -1, .16), (0, 0, -1), .44 - .028 * i, .50, "silver", .07, .12, rivets=False), studs=False)
    for z, w in ((2.86, .50), (3.34, .60)):                  # higher up the neck stands before the breast
        p = M["Body"].face((0, 0, z), (0, -1, 0))
        b.put("Body", X.plate((0, p[1] - .03, z + .22), (0, -1, .10), (0, 0, -1), w, .56, "silver", .08, .10, ridge=z != 3.34, rivets=z != 3.34), studs=False)
    front = M["Body"].face((0, 0, 3.34), (0, -1, 0))[1]     # the star of its breast lies in the middle plate
    g = b.pet.parts["BodyGlow"]
    ids = X.picked(b, "BodyGlow", lambda mid, col: mid[1] < -1.8)
    if ids:
        X.shift(b, "BodyGlow", lambda mid, col: mid[1] < -1.8, (0, front - .10 - np.mean([g.verts[i][1] for i in ids]), 0))
    for tag, y, z in (("FL", -1.22, 3.42), ("FR", -1.12, 3.42), ("HL", 1.62, 3.30), ("HR", 1.54, 3.30)):
        s = 1 if tag[1] == "L" else -1
        x = max(abs(M["Leg" + tag].face((0, y, z - d), (s, 0, 0))[0]) for d in (.2, .6))
        b.put("Leg" + tag, X.lames((s * (x + .04), y, z), (s, 0, .12), (0, 0, -1), .50, .56, 3, "silver", .08), studs=False)
        x, z = 1.24 * s if tag[0] == "F" else 1.08 * s, 1.62
        p = M["Shin" + tag].face((x, 0, z - .2), (0, -1, 0))
        b.put("Shin" + tag, X.plate((x, p[1] - .03, z), (0, -1, .08), (0, 0, -1), .25, .60, "silver", .07, .22), studs=False)
    B = M["Head"]
    if B.snout:                                             # scales on the bridge, the front one on top
        g = B.snout
        c, long = (g["x0"] + g["x1"]) / 2, g["y1"] - g["y0"]
        for i, t in enumerate((.86, .58, .30)):
            y = g["y0"] + long * t
            z = B.into(B.face(B.back((c, y - .1, g["z0"])), B.R[:, 2]))[2]
            b.put("Head", X.seat(X.scale((c, y + .16, z + .02), (0, -.22, 1), (0, -1, 0), .42, .19 - .02 * i, HIDE, .06), B), studs=False)
