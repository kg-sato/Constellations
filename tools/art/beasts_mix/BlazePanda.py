"""BlazePanda in the MIX look: laced wrist guards with a buckle and a stone of fire over the burning fists"""
import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
TILT = {"Head": 4, "Jaw": 31}
FIRE = (255, 84, 32)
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


def before(b):
    away(b, ["FistFL", "FistFR", "Brow", "TailFace"])
    X.drop(b, "HeadFace", lambda m, c: abs(m[0]) < .36 and m[1] < -4.25)              # front teeth that only show as crumbs over the lip
    for tag in ("ShinFL", "ShinFR"):
        X.drop(b, tag, lambda m, c: m[2] > 1.1)


def dress(b, M):
    back(b)
    for tag in ("ShinFL", "ShinFR"):
        lo, hi = M[tag].box(1.34, 1.80)
        b.put(tag, X.cuff((lo[0], lo[1], 1.28), (hi[0], hi[1], 1.86), "leather", "gold", .10, .07, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .13, 1.57), (0, -1, 0), .19, FIRE, "gold", 8)
        b.put(tag, set_, stone, studs=False)
