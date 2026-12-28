"""MarbleCerberus in the MIX look: windows of blue fire with gold rims in the marble, cuffs on square legs, round links"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.0
TILT = {"Head": 7, "HeadL": 13, "HeadR": -20, "Jaw": 40, "JawL": 29, "JawR": 9}
SIZE = {"HeadL": .62, "HeadR": .62, "JawL": .62, "JawR": .62}     # two small heads: fewer and larger cubes
A = np.array


def before(b):
    parts = b.pet.parts
    stone = max((tuple(c) for c, u in zip(parts["Body"].cols, parts["Body"].uvs) if u), key=sum)
    for n in ("Body", "LegFL", "LegFR", "LegHL", "LegHR"):  # the painted cracks: their light comes back as windows
        p = parts[n]
        p.cols = [tuple(A(stone) * .92) if u and c[2] > c[0] * 1.6 else c for c, u in zip(p.cols, p.uvs)]
        p.sign = [False] * len(p.faces)
        g = parts[n + "Glow"]
        b.light = g.glow
        g.verts, g.faces, g.cols, g.uvs, g.seen = [], [], [], [], {}
    for n in ("Head", "HeadL", "HeadR"):                    # scars and cracks make noise on a small head
        p = parts[n]
        p.cols = [tuple(A(stone) * .97) if u and c[2] > c[0] * 1.6 else c for c, u in zip(p.cols, p.uvs)]
        if n != "Head":
            X.drop(b, n, lambda mid, col: col[2] > col[0] * 1.3 and mid[1] > -3.6)
            X.drop(b, n + "Glow", lambda mid, col: True)
    X.thin(b, "HeadFace", lambda mid, col, high: high > .34, .58)
    X.thin(b, "JawFace", lambda mid, col, high: high > .34, .70)
    X.drop(b, "Body", lambda mid, col: col[2] > col[0] * 1.3 and abs(mid[0]) > .7 and mid[1] > -.4)
    X.drop(b, "Body", lambda mid, col: mid[1] < -2.4 and mid[2] < 3.95)
    X.drop(b, "Chain", lambda mid, col: True)
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .70)


def window(b, M, part, at, out, r, seed, long=1.0):
    p = M[part].face(at, out)
    frame, light = X.panel(p, out, r, b.light, "night", "gold", seed, long=long)
    b.put(part, frame, studs=False)
    b.put(part + "Glow", light, studs=False)


def dress(b, M):
    window(b, M, "Body", (0, -1, 3.0), (0, -1, 0), .46, 3)
    window(b, M, "Body", (.72, -1, 3.35), (0, -1, 0), .20, 4)
    window(b, M, "Body", (-.66, -1, 2.72), (0, -1, 0), .18, 5)
    for s in (1, -1):
        for y, z, r, i in ((1.02, 3.52, .22, 6), (.42, 3.34, .16, 7)):
            window(b, M, "Body", (0, y, z), (s, 0, 0), r, i, .85)
    for tag, y, z in (("FL", -1.28, 2.55), ("FR", -1.12, 2.55), ("HL", 1.62, 2.62), ("HR", 1.72, 2.62)):
        s = 1 if tag[1] == "L" else -1
        window(b, M, "Leg" + tag, (1.3 * s, y, z), (s, 0, 0), .30, 9 + len(tag), 1.2)
    for tag, z in (("FL", 1.16), ("FR", 1.16)):
        lo, hi = M["Shin" + tag].box(z - .2, z + .2)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], z - .22), (hi[0], hi[1], z + .22), "night", "gold", .09, .055, rivets=False), studs=False)
    for tag, z in (("HL", 1.02), ("HR", 1.02)):
        lo, hi = M["Shin" + tag].box(z - .12, z + .12)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], z - .15), (hi[0], hi[1], z + .15), ((236, 170, 52), (255, 214, 110), (255, 236, 160)), "gold", .12, .025, stitches=False, buckle=False, rivets=False), studs=False)
    b.put("Body", X.chain([(-1.34, -2.62, 3.80), (-.75, -2.82, 3.44), (0, -2.98, 3.70), (.75, -2.82, 3.44), (1.34, -2.62, 3.80)], .52, .34, .07, "gold"), studs=False)
    b.put("Chain", X.chain([(2.02, -2.02, 3.62), (2.25, -2.12, 3.0), (2.22, -2.04, 2.3), (2.36, -2.1, 1.75)], .52, .34, .07, "gold"), studs=False)
