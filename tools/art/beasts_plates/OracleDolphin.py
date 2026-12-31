"""OracleDolphin of plates (docs/VOXEL_LOOK.md, 8h): a dolphin that leaps in one clear bow. Its back is the night in broad plates, along each flank runs one band of starlight from the light on its forehead to its tail;
under the bow hovers the sphere of the oracle, a golden world in a broad ring.    python tools/art/beasts_plates/OracleDolphin.py"""
import numpy as np
from _plates import A, CALM, Line, Pet, frame, inner, turn, unit

VIEW, HEAD = 58, ((0, -2.6, 3.2), 1.55)
POSES = {"swim": {"Body": (-8, 0, 0), "Neck": (6, 0, 6), "Head": (6, 0, 6), "Tail": (18, 0, 0), "FinL": (0, 18, 0), "FinR": (0, -18, 0)},
         "attack": {"Body": (12, 0, 0), "Neck": (-8, 0, 0), "Head": (-8, 0, 0), "Jaw": (18, 0, 0), "Tail": (-22, 0, 0), "FinL": (0, -22, 0), "FinR": (0, 22, 0)}}
TONES = dict(night=(40, 24, 132), rose=(226, 62, 178), pink=(250, 132, 204), belly=(250, 226, 244), gold=(255, 166, 26), star=(255, 208, 112), deep=(24, 16, 84), face=(250, 132, 204), mouth=(206, 28, 96), dark=(26, 18, 46))
LIGHT = (255, 224, 110)
MID = A(0, .51, .98)                                       # the middle of the sphere
LINE = [(0, 3.10, .98, .20, .20), (0, 2.96, 1.75, .30, .34), (0, 2.55, 2.70, .46, .54), (0, 1.75, 3.50, .66, .76), (0, .55, 3.88, .82, .92), (0, -.55, 3.78, .84, .92), (0, -1.30, 3.42, .78, .82), (0, -1.80, 3.20, .70, .74)]


def build():
    p = Pet("OracleDolphin", TONES, .1)
    calm = dict(edge=None, dull=.86, shine=.10)
    line = Line(LINE, lambda s: A(0, np.interp(s, np.linspace(0, 1, 400), line.p[:, 1]) - .5, np.interp(s, np.linspace(0, 1, 400), line.p[:, 2]) - 1.2))
    m = line.mark

    def plates(part, s, keep, band=lambda i: (), gap=lambda i: 1):
        """rows along the line whose plates keep one size (keep = 0) or half of their taper (.5): one clear step from plate to plate, none on a plate"""
        q, got = [line.at(u) for u in s], []
        for i, (a, z) in enumerate(zip(q, q[1:])):
            size = lambda e: [(a[j] + z[j]) / 2 + (e[j] - (a[j] + z[j]) / 2) * keep for j in (2, 3)]             # noqa: E731, B023
            p.h = np.linalg.norm(z[0] - a[0]) / max(2, round(np.linalg.norm(z[0] - a[0]) / .2)) / 2          # an even number of squares along a plate: with an odd one ring() lays the groove shut
            got.append(p.ring(part, (*a[:2], *size(a)), (*z[:2], *size(z)), "rose", band=band(i), gap=gap(i), h=.12, **calm))
            if gap(i):                                      # its dark core ends where the plate ends: it would show on a neighbour that is just one step smaller
                core = p.cells[part][-2].ops[0][1]
                core[:, 0] = np.maximum(core[:, 0], -got[-1].ops[0][1][:, 0].max())
        p.h = .1
        return got

    def coat(rows, wide=()):
        """night above, a rose flank, a pale belly; wide = how broad the band of starlight is painted on the parts that have no light of their own"""
        for i, b in enumerate(rows):
            low, high = b.ops[0][1][:, 3].min(), b.ops[0][1][:, 4].max()
            z = low + (high - low) * .46
            b.paint((-9, 9), (-9, 9), (-9, low + (high - low) * .28), "belly").paint((-9, 9), (-9, 9), (z, 9), "night")
            if wide:
                b.paint((-9, 9), (-9, 9), (z, z + wide[i]), "star")
    coat(plates("Tail", np.linspace(0, m[3], 4), .6, gap=lambda i: int(i > 0)), (.08, .12, .2))
    coat(plates("Body", np.linspace(m[3], m[5] + .035, 4), 0, gap=lambda i: 0, band=lambda i: dict(on="sides", at=(.06, .10, .06)[i], wide=(.17, .24, .17)[i], tone="star", border="night", ends=1, glow=("BodyGlow", LIGHT))))
    coat(plates("Neck", [m[5] + .03, m[7]], 0, gap=lambda i: 0), (.2,))
    for s in (1, -1):                                       # a few stars over it
        for u, z, k in ((.13, .44, 1.2), (.80, .45, 1.6)):
            o, R, w, t = line.at(m[3] + (m[5] - m[3]) * u)
            q = p.light("BodyGlow", LIGHT, o + R @ A(s * (w - .02), 0, t * z), R, .05)
            q.box((-.06, .06), (-.10 * k, .10 * k), (-.05, .05)).box((-.06, .06), (-.05, .05), (-.10 * k, .10 * k))
    p.joint("Tail", line.at(m[3])[0], .50, line.at(m[3])[1], long=.5)
    p.joint("Neck", line.at(m[5] + .035)[0], .60, line.at(m[5])[1], long=.5)
    # the tall fin of its back, its flukes, its two flippers
    fin = A([(-.35, 1.0), (.5, .70), (1.15, .15), (1.62, -.60), (1.85, -1.30), (1.30, -1.05), (.6, -.75), (-.35, -.80)])
    p.fin("Body", (0, .35, 4.50), frame((0, -1, 0), (0, 0, 1)), fin, inner(fin, .86, (.1, 0)), [((.25, .12), (1.45, -.72), .20, .12, "rose")], rim="gold", tone="night", h=.115)
    for s, t in ((1, "L"), (-1, "R")):
        o, R = line.at(0)[:2]
        fluke = A([(-.1, .42), (.8, .36), (1.5, -.10), (2.0, -.80), (1.15, -.62), (.5, -.50), (-.1, -.30)])
        p.fin("Tail", o + (0, 0, .05), frame(R[:, 1], R[:, 2]) @ np.diag((1, 1, 1)) if 0 else np.stack([R[:, 2], A(s, 0, 0), R[:, 1]], 1), fluke, inner(fluke, .84, (.1, 0)), [((.35, .05), (1.55, -.42), .15, .08, "rose")], rim="gold", tone="night", h=.1)
        flip = A([(-.2, .40), (.6, .38), (1.15, .12), (1.55, -.38), (1.62, -.62), (1.0, -.48), (.4, -.42), (-.2, -.40)])
        x = unit((s * .90, .02, -.34))
        p.fin("Fin" + t, p.hinge["Fin" + t] + (s * .18, -.05, -.10), frame((0, -1, -.1), x)[:, [0, 1, 2]], flip, inner(flip, .84, (.1, 0)), [((.3, .02), (1.28, -.28), .14, .08, "rose")], rim="gold", tone="night", h=.1)
    # the head: a round forehead over a slim beak that smiles
    b = p.block("Head", (0, -2.2, 3.1), None, .09)
    b.slab([(-.54, .48, .0, .54), (-.18, .62, .0, .72), (.55, .70, .0, .84), (.85, .66, .0, .78)], .32, "face")
    b.box((-.45, .45), (-.54, .81), (-.36, .36), 0, "face").box((-.63, .63), (-.36, .81), (-.45, .36), 0, "face").box((-.72, .72), (-.18, .81), (-.54, .45), 0, "face")
    b.box((-.36, .36), (-.90, 0), (-.36, -.09), 0, "face").box((-.27, .27), (-1.35, 0), (-.36, -.18), 0, "face").box((-.18, .18), (-1.53, 0), (-.36, -.18), 0, "face").paint((-9, 9), (-9, 9), (.45, 9), "night")
    b.paint((-9, 9), (-9, 9), (-9, -.27), "belly")
    p.eye(b, (.68, -2.26, 3.27), (1, -.62, .02), .60, (239, 198, 47), rows=CALM, tones=("face", "face", "face"), proud=-1)
    del p.cells["Head"][-1], p.cells["Head"][-2]            # a friendly face has no brows
    c = p.block("Head", (0, -2.2, 3.1), None, .09)          # its cheeks: the line of the mouth goes on from the gap of the beak and rises behind the eye; all below it is pale
    c.box((-.45, .45), (-.63, .81), (-.54, -.27), 0, "face").box((-.63, .63), (-.45, .81), (-.54, -.27), 0, "face").box((-.72, .72), (-.27, .81), (-.54, -.27), 0, "face").box((-.72, .72), (.36, .72), (-.36, .09), 0, "face")
    for y, z in ((-.63, -.45), (.09, -.36), (.27, -.27), (.45, -.18), (.54, -.09)):
        c.paint((-9, 9), (y, 9), (-9, z), "belly").paint((-9, 9), (y, .63), (z, z + .09), "dark").paint((-9, 9), (y, 9), (z + .09, 9), "face")
    c.paint((-9, 9), (.63, 9), (-9, -.09), "belly")
    p.light("HeadGlow", LIGHT, (0, -2.74, 3.44), None, .09).box((-.09, .09), (-.05, .5), (-.27, .27), 0).box((-.18, .18), (-.05, .5), (-.18, .18), 0).box((-.27, .27), (-.05, .5), (-.09, .09), 0)
    j = p.block("Jaw", p.hinge["Jaw"], None, .09)
    j.box((-.36, .36), (-.81, .2), (-.27, -.0), 0, "belly").box((-.18, .18), (-1.44, 0), (-.27, -.0), 0, "belly").paint((-9, 9), (-9, 9), (-.10, 9), "dark").paint((-.27, .27), (-1.35, .2), (-.10, 9), "mouth")
    p.speck("JawFace", p.hinge["Jaw"] + (0, -.3, -.28))
    # the sphere: a golden world with a broad belt of light, in a flat ring
    T, c = turn(x=12, y=18), A([(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * np.pi, 33)[:-1]])
    F = T @ A([(0, 1, 0), (0, 0, 1), (1, 0, 0)])
    p.light("StarGlow", LIGHT, MID, T, .13).egg((0, 0, 0), .65, power=2.3).box((-9, 9), (-9, 9), (.26, 9), 0, cut=True).box((-9, 9), (-9, 9), (-9, -.26), 0, cut=True)
    p.block("Star", MID, T, .13).egg((0, 0, 0), .65, "gold", power=2.3).box((-9, 9), (-9, 9), (-.26, .26), 0, cut=True)
    r = p.block("Star", MID, F, .1).outline((-.06, .06), c * 1.10, "rose")
    r.ops.append(("outline", ((-9, 9), c * .84), 0, 2.0, "cut", True))
    p.moved = dict(Orb=MID)
    return p


if __name__ == "__main__":
    q = build()
    q.save(q.moved)
