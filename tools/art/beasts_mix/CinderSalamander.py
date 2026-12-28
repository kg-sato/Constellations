"""CinderSalamander in the MIX look: gold cuffs with a stone of embers over the paws, windows of embers in its flanks"""
import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": 2, "Jaw": 32}
EMBER, COAL = (255, 112, 28), ((30, 22, 30), (70, 52, 60), (130, 100, 100))
KEPT = {}


def away(b, names):
    """flames and sails are no teeth: they wait outside while the step sets the teeth"""
    for n in names:
        p = b.pet.parts[n]
        KEPT[n] = p.verts, p.faces, p.cols, p.uvs
        p.verts, p.faces, p.cols, p.uvs = [], [], [], []


def back(b):
    for n, (v, f, c, u) in KEPT.items():
        p = b.pet.parts[n]
        p.verts, p.faces, p.cols, p.uvs = v, f, c, u


def nostrils(b, B, colour):
    g = B.snout
    w, t, c = g["x1"] - g["x0"], g["z1"] - g["z0"], (g["x0"] + g["x1"]) / 2
    for e in (-1, 1):
        b.put("Head", X.seat(X.hole((c + e * .25 * w, g["y0"], g["z1"] - .36 * t), (0, -1, 0), min(.11 * w, .14 * t), colour, 22 * e), B), studs=False)


def before(b):
    away(b, ["TailFace"])
    for v in b.pet.parts["BodyGlow"].verts:                 # not in one plane with the cubes under it
        v[2] += .025
    X.drop(b, "Body", lambda m, c: abs(m[0]) > .55 and c[1] > 90 and c[2] < 110)     # the scales of the flanks drown in the cubes
    X.drop(b, "Head", lambda m, c: m[1] < -4.3 and max(c) < 110)                      # and so do the old nostrils


def dress(b, M):
    back(b)
    for v in b.pet.parts["Tail"].verts:                     # not in one plane with the body
        v[0], v[2] = v[0] + .02, v[2] + .02
    nostrils(b, M["Head"], (255, 206, 80))
    for tag in ("ShinFL", "ShinFR", "ShinHL", "ShinHR"):
        lo, hi = M[tag].box(.72, 1.0)
        b.put(tag, X.cuff((lo[0], lo[1], .70), (hi[0], hi[1], 1.06), "night", "gold", .08, .055, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .11, .88), (0, -1, 0), .14, EMBER, "gold", 8)
        b.put(tag, set_, stone, studs=False)
    B = M["Body"]
    for s in (1, -1):
        for i, (y, z, r) in enumerate(((-.42, 1.72, .27), (.22, 1.52, .23), (.80, 1.42, .19))):
            frame, light = X.panel(B.face((0, y, z), (s, 0, 0)) + (.03 * s, 0, 0), (s, 0, 0), r, EMBER, COAL, "gold", i + 3)
            b.put("Body", frame, studs=False)
            b.put("BodyGlow", light, studs=False)
