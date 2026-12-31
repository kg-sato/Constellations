"""LeafsailAnt of plates (docs/VOXEL_LOOK.md, 8h): a red ant with three clear parts to its body, a cream face over two great jaws, six long legs, and one leaf that stands on its back like a sail.
python tools/art/beasts_plates/LeafsailAnt.py"""
import numpy as np
from AmbrosiaBee import CALM, inset, oval, plane, stride
from _plates import A, Line, Pet, frame

VIEW, HEAD = 40, ((-.08, -1.8, 2.2), 1.45)
POSES = {"step": {"LegFL": (0, 0, -14), "LegMR": (0, 0, -12), "LegHL": (0, 0, -12), "ShinFL": (-10, 0, 0), "LegFR": (0, 0, -8), "Mast": (4, 0, 6), "Head": (4, 0, 8)},
         "attack": {"Body": (-10, 0, 0), "Head": (-12, 0, 0), "JawL": (0, 0, -20), "JawR": (0, 0, 20), "Mast": (12, 0, 0), "Tail": (14, 0, 0), "FeelerL": (-12, 0, 0), "FeelerR": (-12, 0, 0), "LegFL": (-20, 0, 0), "LegFR": (-20, 0, 0)}}
TONES = dict(red=(222, 40, 26), ember=(240, 92, 30), wine=(132, 16, 32), face=(246, 208, 132), brow=(196, 28, 26), deep=(74, 10, 26), leaf=(36, 150, 40), lime=(122, 216, 58), wood=(120, 74, 40), gold=(255, 190, 76), peach=(255, 160, 104), shin=(166, 22, 38))
LIGHT = (196, 255, 110)


def build():
    p = Pet("LeafsailAnt", TONES, .1)
    m, spots = p.mid, {}
    p.fade["red"] = "wine", (0, 0, 2.5), (0, 0, .6)
    st = lambda y, z, w, t: (A(m, y, z), oval((0, -1, .06), (0, 0, 1)), w, t)                                   # noqa: E731
    # the hind body: a full oval, cut twice, light in the cuts; before it a thin waist with its knot, and the narrow chest in two
    o, R, r = A(m, 3.10, 2.24), oval((0, -1, .06), (0, 0, 1)), A(.90, 1.04, .90)
    b, light = p.block("Tail", o, R, .16).egg((0, 0, 0), r, "red", power=2.45), p.light("TailGlow", LIGHT, o, R, .16).egg((0, 0, 0), r, power=2.45)
    for a, z in ((-.48, -.32), (.32, .48)):
        b.box((-9, 9), (a, z), (-9, 9), cut=True)
    light.box((-9, 9), (-9, -.48), (-9, 9), cut=True).box((-9, 9), (-.32, .32), (-9, 9), cut=True).box((-9, 9), (.48, 9), (-9, 9), cut=True)
    p.ring("Body", st(2.35, 1.96, .15, .15), st(.50, 1.90, .15, .15), "shin", gap=0, h=.075, **CALM)
    p.block("Body", (m, 1.42, 1.96), None, .09).box((-.27, .27), (-.135, .135), (-.27, .27), 0, "shin*1.2")
    p.ring("Body", st(.76, 1.98, .34, .34), st(.10, 2.12, .56, .54), "red", gap=0, h=.13, **CALM)
    p.ring("Body", st(.12, 2.16, .66, .62), st(-.80, 2.20, .48, .46), "red", h=.15, **CALM, by=[(.5, .68, .66)])
    p.speck("BodyGlow"), p.speck("SailBack"), p.speck("SailBackGlow"), p.speck("Leaves")
    # the head: broad behind, narrow at the jaws
    b = p.block("Head", (m, -1.42, 2.20), None, .09)
    b.box((-.81, .81), (-.27, .54), (-.36, .54), 0, "face").box((-.63, .63), (-.54, .45), (-.54, .36), 0, "face").box((-.36, .36), (-.72, 0), (-.63, .27), 0, "face").box((-.27, .27), (-.63, .54), (.27, .72), 0, "brow").box((-.45, .45), (-.63, .2), (-.72, -.45), 0, "wine").paint((-9, 9), (-9, -.40), (-9, -.27), "wine")
    p.eye(b, (m + .72, -1.84, 2.30), (.75, -1, .06), .72, (139, 239, 47))
    p.speck("HeadGlow")
    for s, t in ((1, "L"), (-1, "R")):
        # jaws like two hooks, each with one blunt tooth inside, and feelers with an elbow
        at = lambda x, y, z, w: (m + s * x, y, z, w)                                                            # noqa: E731, B023
        jaw = Line([at(.38, -1.80, 1.60, .21), at(.82, -2.24, 1.52, .22), at(.96, -2.70, 1.38, .19), at(.72, -3.12, 1.22, .15), at(.46, -3.30, 1.13, .12)], up=(0, .3, 1))
        p.horn("Jaw" + t, jaw, 5, lambda i: "wine" if i < 2 else "red" if i < 5 else "gold", .44, 0, edge=None)
        o, R, w, _ = jaw.at(.60)
        p.fang("Jaw" + t, o, frame((s * 1, .25, 0), (0, -1, 0)), .44, .20, tones=("gold",), lean=0, bend=8)
        spots["Jaw" + t] = A(at(.30, -3.62, 1.02, 0)[:3])
        e = p.hinge["Feeler" + t]
        p.horn("Feeler" + t, Line([(*(e + (0, .25, .18)), .13), (*(e + (s * .55, .02, .92)), .13), (*(e + (s * .78, -.12, 1.05)), .13), (*(e + (s * 1.60, -.92, 1.28)), .10)], up=(0, 1, 1)), 5, lambda i: "wine" if i < 5 else "gold", .30, 6, edge=None)
        for q in ("Jaw%sGlow", "Feeler%sGlow"):
            p.speck(q % t)
    # the sail: one leaf on its stalk
    R = plane((.03, .10, 1), (np.cos(np.radians(20)), np.sin(np.radians(20)), 0))
    edge = [(.62, .10), (.78, .80), (1.02, 1.26), (1.50, 1.62), (1.62, 1.34), (2.22, 1.52), (2.34, 1.20), (2.95, 1.10), (3.05, .84), (3.62, .54), (4.52, 0)]
    edge = [(a, b * 1.12) for a, b in edge]
    leaf = A([*edge, *[(a, -b) for a, b in edge[-2::-1]]])
    o = p.hinge["Mast"]
    b = p.fin("Mast", o, R, leaf, inset(leaf, .15), [((.70, 0), (3.82, 0), .17, .12, ("MastGlow", LIGHT)), *[((a, e * .02), (a + .62, e * .92 * k), .11, .11, ("MastGlow", LIGHT)) for e in (1, -1) for a, k in ((1.25, 1.12), (2.15, .84))]], rim="lime", tone="leaf", h=.115)
    p.horn("Mast", Line([(*(o - (0, 0, .30)), .17), (*(o + R[:, 1] * .80), .13)], up=(0, 1, 0)), 2, ("wood", "wood"), .1, 0, edge=None)
    # six long legs
    for q, foot, toe in (("FL", (1.84, -1.90), (.5, -1, 0)), ("FR", (-2.10, -1.55), (-.5, -1, 0)), ("ML", (2.26, .02), (1, -.75, 0)), ("MR", (-2.40, .34), (-1, -.75, 0)), ("HL", (2.14, 2.20), (1, -.45, 0)), ("HR", (-2.22, 2.50), (-1, -.45, 0))):
        stride(p, "Leg" + q, "Shin" + q, p.hinge["Leg" + q], p.hinge["Shin" + q], (*foot, 0), (.27, .13, .17), ("red", "shin", "wine"), "peach", "gold", toe)
    return p, spots


if __name__ == "__main__":
    p, spots = build()
    p.save(spots)
