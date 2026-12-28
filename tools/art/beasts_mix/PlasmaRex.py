"""PlasmaRex in the MIX look: locked iron shackles with torn chains, a square iron collar with spikes and a stone of plasma"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .85, 1.3
TILT = {"Head": 6, "Jaw": 40}
A = np.array
LIGHT = (255, 240, 120)
LINE = F.curve([(0, -1.35, 5.05), (0, -1.95, 5.65), (0, -2.25, 6.30), (0, -2.65, 6.90)], 5)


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


def metal(c):
    return max(c) - min(c) < 45 and c[0] < 200 or c[0] > 190 and c[1] > 130 and c[2] < 130


def nostrils(b, B, colour):
    g = B.snout
    w, t, c = g["x1"] - g["x0"], g["z1"] - g["z0"], (g["x0"] + g["x1"]) / 2
    for e in (-1, 1):
        b.put("Head", X.seat(X.hole((c + e * .25 * w, g["y0"], g["z1"] - .36 * t), (0, -1, 0), min(.11 * w, .14 * t), colour, 22 * e), B), studs=False)


def fill(b, B, colour):
    """nobody looks through the head between snout and eyes"""
    g = B.snout
    c, x = (g["x0"] + g["x1"]) / 2, .28 * (g["x1"] - g["x0"])
    y0, y1 = g["y1"] - .15, np.mean([m[1] for _, m, _ in B.eyes]) + .45
    b.put("Head", X.seat(X.rings([[(c + s * x, y, z) for s, z in ((-1, g["z0"] + .03), (1, g["z0"] + .03), (1, g["top"]), (-1, g["top"]))] for y in (y0, y1)], [colour]), B), studs=False)


def slim(v, part):
    v = A(tuple(v))
    v[0] *= np.interp(v[1], (-5.6, -4.3, -3.6), (.72, .82, 1.0))
    if part == "Head" and v[1] < -3.95 and v[2] > 7.2:
        v[2] = 7.2 + (v[2] - 7.2) * .48
    return v


def before(b):
    for part in ("BodySail", "NeckSail"):                   # the low side rows: they cost all other pieces their bevels
        X.drop(b, part, lambda m, c: abs(m[0]) > .25)
    away(b, ["NeckSail", "BodySail", "TailSail", "Tail2Sail"])
    for tag in ("ShinL", "ShinR"):
        X.drop(b, tag, lambda m, c: .8 < m[2] < 1.45 and c[1] > 60 and min(c) < 190 or .3 < m[2] < .9 and metal(c))
    for part in ("Body", "Neck", "LegL", "LegR"):           # the small scales drown in the cubes
        X.drop(b, part, lambda m, c: c[0] > 90 and c[1] < 85)
        b.pet.parts[part].sign = [False] * len(b.pet.parts[part].sign)       # the stripes are painted on the cubes
    X.drop(b, "BodyGlow", lambda m, c: True)
    X.drop(b, "HeadFace", lambda m, c: abs(m[0]) < .36 and m[1] < -5.2)               # front teeth that only show as crumbs over the lip
    X.drop(b, "Head", lambda m, c: m[1] < -5.35 and max(c) < 90)
    parts = b.pet.parts                                     # a slimmer and lower snout, eyes a little farther apart: both look past it
    for part in ("Head", "HeadFace", "Jaw", "JawFace"):
        p = parts[part]
        for g in X.groups_of(p.faces):
            ids = {n for i in g for n in p.faces[i]}
            if any(p.uvs[i] for i in g):
                for n in ids:
                    p.verts[n] = Vector(slim(p.verts[n], part))
            else:                                           # a horn or a tooth moves as a whole
                m = np.mean([tuple(p.verts[n]) for n in ids], 0)
                if m[1] < -4.0 and m[2] < 8.4:
                    for n in ids:
                        p.verts[n] = p.verts[n] + Vector(slim(m, part) - m)
    for tag, s in (("LidL", 1), ("LidR", -1)):
        p = parts[tag]
        for v in p.verts:
            v[0] += .15 * s
        if getattr(p, "way", None) is not None:
            p.way = p.way[0], A(p.way[1]) + (.15 * s, 0, 0)



def hoop(o, way, hx, hy, wide, body, trim, thick=.10):
    """a square band round a slanting neck: a strap with a raised rim on both sides"""
    (d, m, _), (dt, mt, lt) = X.tones(body), X.tones(trim)
    w, x = X.unit(way), A((1.0, 0, 0))
    y = np.cross(w, x)
    ro = lambda a, g: X.square(A(o, float) + w * a * wide / 2, x, y, hx + g, hy + g, .34 * min(hx, hy))          # noqa: E731
    e = 1 - .22 / wide * .5
    return X.rings([ro(-1, -.2), ro(-1, thick), ro(-e, thick * 1.7), ro(-e * .72, thick), ro(e * .72, thick), ro(e, thick * 1.7), ro(1, thick), ro(1, -.2)], [dt, lt, mt, m, mt, lt, dt, d], loop=True)


def dress(b, M):
    back(b)
    nostrils(b, M["Head"], (226, 84, 60))
    fill(b, M["Head"], (92, 14, 32))
    for s in (1, -1):                                       # the light between its ribs
        for i, (y, z) in enumerate(((-1.02, 4.42), (-.56, 4.34))):
            frame, light = X.panel(M["Body"].face((0, y, z), (s, 0, 0)) + (.03 * s, 0, 0), (s, 0, 0), .19, LIGHT, ((74, 12, 26), (128, 22, 38), (220, 74, 52)), "bronze", i + 2, long=2.1 - .3 * i)
            b.put("Body", frame, studs=False)
            b.put("BodyGlow", light, studs=False)
    for tag, s in (("ShinL", 1), ("ShinR", -1)):
        lo, hi = M[tag].box(1.02, 1.32)
        o = A(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 1.16))
        r = max(hi[0] - lo[0], hi[1] - lo[1]) / 2
        b.put(tag, X.shackle(o, (0, 0, 1), r * 1.06, .40, "iron"), studs=False)
        p = o + (s * r * 1.3, .05, 0)
        b.put(tag, X.chain([p, p + (.20 * s, .08, -.28), p + (.26 * s, .30, -.66), p + (.30 * s, .74, -.92)][:4 if s > 0 else 3], .36, .24, .055, "iron", (1, 0, 0)), studs=False)
    o, way = (LINE[1] + LINE[2]) / 2, LINE[2] - LINE[1]
    b.put("Neck", hoop(o, way, .80, .90, .44, "iron", "gold"), studs=False)
    y = X.unit(np.cross(way, (1, 0, 0)))
    y = y if y[1] < 0 else -y
    set_, stone = X.jewel(o + y * 1.06, y, .24, LIGHT, "gold", 8, up=way)
    b.put("Neck", set_, studs=False)
    b.put("NeckGlow", stone, studs=False)
    for s in (-1, 1):
        for k in (-.45, .15, .70):
            p = o + A((s * .88, 0, 0)) + y * k
            b.put("Neck", X.claw([p, p + (.20 * s, 0, 0) + y * .04, p + (.46 * s, 0, 0) + y * .12], .12, (206, 214, 236), (0, 0, 1)), studs=False)
