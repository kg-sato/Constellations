"""HarlequinShrimp of plates (docs/VOXEL_LOOK.md, 8h): a mantis shrimp that stands up to box: three great back plates run in one curve from the head to a tail fan like an open hand, blue and green with one orange hem;
two orange clubs with one star each on arms held up, six slim legs, two eyes on stalks.    python tools/art/beasts_plates/HarlequinShrimp.py"""
import numpy as np
from _plates import A, Line, Pet, along, frame, turn, unit
from AmbrosiaBee import oval
from SpiralNautilus import plates

VIEW, HEAD = 40, ((0, -2.5, 5.2), 1.7)
POSES = {"walk": {"LegFL": (0, 0, -14), "ShinFL": (-12, 0, 0), "LegMR": (0, 0, 12), "LegHL": (0, 0, 12), "LegHR": (0, 0, -12), "Head": (4, 0, -8), "Tail": (6, 0, 10), "ArmL": (6, 0, 0), "ArmR": (-6, 0, 0)},
         "attack": {"Body": (-6, 0, 0), "Head": (6, 0, 0), "Jaw": (18, 0, 0), "ArmL": (-24, 0, -12), "ArmR": (10, 0, 6), "Tail": (-14, 0, 0), "EarL": (0, 0, 8), "EarR": (0, 0, -8), "FeelL": (12, 0, 0), "FeelR": (12, 0, 0)}}
TONES = dict(green=(120, 206, 34), blue=(18, 122, 176), night=(16, 66, 118), deep=(10, 34, 66), red=(206, 30, 36), face=(128, 214, 40), brow=(238, 84, 22), orange=(250, 112, 26), gold=(255, 184, 52), cream=(250, 244, 226), mint=(190, 240, 214))
LIGHT = (214, 255, 246)


def build():
    p = Pet("HarlequinShrimp", TONES, .11)
    calm = dict(edge=None, dull=.82, shine=.12)
    # three great plates over the back, each swollen in its middle, one pale edge each; the belly of the front two is cream
    st = [(A(0, y, z), oval(d, (0, 1, .35)), w, t) for y, z, d, w, t in ((2.60, 1.94, (0, -1, -.30), .62, .44), (.62, 1.96, (0, -1, .32), 1.10, .80), (-.86, 2.86, (0, -.66, .75), 1.12, .88), (-1.60, 4.46, (0, -.14, 1), .74, .66))]
    swell = lambda i, k: (.5, (st[i][2] + st[i + 1][2]) / 2 * k, (st[i][3] + st[i + 1][3]) / 2 * k)             # noqa: E731
    p.row("Body", st, ("blue", "blue", "green").__getitem__, h=.21, rc=.66, edge="mint", dull=.66, shine=.14, gap=lambda i: 2 * int(i > 0), core=None, by=lambda i: [swell(i, 1.12)],
          band=lambda i: dict(on="below", wide=.70, tone="cream", border="orange", ends=1, long=1) if i else ())

    p.glow["BodyGlow"] = LIGHT
    for (o, R, w, t), part in zip(st[1:3], ("Body", "BodyGlow")):                                            # the dark in the first groove, light in the second
        p.ring(part, (o - R[:, 1] * .16, R, w - .24, t - .24), (o + R[:, 1] * .40, R, w - .24, t - .24), "deep", h=.1, rc=.66, edge=None, core=None, gap=0)

    def leg(part, shin, a, k, foot, w):
        """the thigh in one plate, the shin in two, one long claw"""
        k, foot = A(k), A(foot)
        side = unit(np.cross(k - a, (0, 0, 1)))
        p.joint(part, a, w * .62, along(a, k, side))
        p.limb(part, a, k, w, w * .86, "blue", 1, side, ball=False, **calm)
        mid, tip = k * .55 + foot * .45 + unit((foot - a) * (1, 1, 0)) * .14, k * .24 + foot * .76 + unit((foot - a) * (1, 1, 0)) * .06
        p.joint(shin, k, w * .98, along(k, mid, side), "night")
        plates(p, shin, Line([(*k, w * .92), (*mid, w * .80), (*tip, w * .60)], lambda s: k - a), (.05, .56, 1), "blue", h=.07, rc=.4, gap=lambda i: int(i > 0), **calm)
        p.fang(shin, tip, frame(tip - foot, (a - foot) * (1, 1, 0)), np.linalg.norm(tip - foot) * .97, w * 1.0, tones=("orange", "orange", "gold", "gold"), lean=0, bend=0)
    fist = {}
    for s, t in ((1, "L"), (-1, "R")):
        for q, foot in (("F", (2.30, -1.35)), ("M", (2.42, .54)), ("H", (2.22, 2.42))):
            leg("Leg" + q + t, "Shin" + q + t, p.hinge["Leg" + q + t], p.hinge["Shin" + q + t], (foot[0] * s, foot[1], 0), .30)
        # the arm, bent like a boxer's: down to the elbow beside the body, up again to the club; the left one guards, the right one is out in front
        a = p.hinge["Arm" + t]
        elbow, o = (A(2.44, -1.12, 2.88), A(1.70, -2.90, 3.56)) if s > 0 else (A(-2.16, -1.62, 2.80), A(-2.30, -3.30, 3.50))
        d = unit(o - elbow)
        plate = lambda q, z, w0, w1: p.limb("Arm" + t, q, z, w0, w1, "blue", 1, ball=False, gap=1, edge="mint", dull=.62, shine=.20, h=.1)     # noqa: E731, B023
        p.joint("Arm" + t, a, .34, along(a, elbow))
        plate(a, elbow - unit(elbow - a) * .26, .31, .33)
        p.joint("Arm" + t, elbow, .36, along(elbow, o), "night")
        plate(elbow + d * .26, o - d * .50, .30, .32)
        b = p.block("Arm" + t, o, frame((0, 0, 1), -unit(d * (1, 1, .3))), .10)
        b.slab([(-.62, .48, -.48, .48), (-.42, .58, -.58, .58), (.28, .58, -.58, .58), (.46, .46, -.46, .46)], .40, "orange").slab([(.44, .48, -.48, .48), (.70, .48, -.48, .48)], .16, "gold").paint((-.41, .41), (-9, -.48), (-.41, .41), "red")
        g, h = p.light("Arm%sGlow" % t, LIGHT, b.at((0, -.60, 0)), b.R, .076), .076
        for i, x in enumerate((1, 1, 5, 4, 3, 4, 4)):       # its star, drawn in rows from the top, each so many squares to both sides
            g.box((-x * h, x * h), (-h, h), ((3 - i) * h, (4 - i) * h))
        for i, x in ((5, 1), (6, 2)):
            g.box((-x * h, x * h), (-9, 9), ((3 - i) * h, (4 - i) * h), cut=True)
        fist["Fist" + t] = b.at((0, -.85, 0))
        # the feelers: two strong horns that sweep back
        f = Line([(s * .42, -1.85, 4.85, .24), (s * .80, -1.92, 6.10, .21), (s * 1.42, -1.50, 7.25, .17), (s * 2.10, -.70, 7.98, .12)], up=(0, 1, .4))
        p.horn("Feel" + t, f, 6, lambda i: "orange" if i < 4 else "gold", .40, 0, edge=None)
    # the head: a short green snout under an orange ridge, two orange jaws
    b = p.block("Head", (0, -2.20, 4.50), None, .10)
    b.box((-.80, .80), (-.40, .8), (-.5, .5), 0, "face").box((-.60, .60), (-.90, 0), (-.5, .4), 0, "face").box((-.40, .40), (-1.20, 0), (-.5, .1), 0, "face*1.06")
    b.paint((-9, 9), (-9, -.9), (-.3, -.2), "deep")
    b.box((-.20, .20), (-1.00, .8), (.1, .6), 0, "orange")
    for s in (1, -1):
        jaw = Line([(s * .50, -2.35, 4.12, .24), (s * .74, -2.95, 3.94, .22), (s * .56, -3.42, 3.84, .17)], up=(0, 0, 1))
        p.horn("Jaw", jaw, 3, lambda i: "orange", .36, 0, edge=None)
    # its two eyes, each a block on a stalk
    balls = [p.block("Ear" + t, (s * 1.02, -2.72, 5.66), turn(z=8 * s), .09).box((-.63, .63), (-.45, .54), (-.45, .54), 0, "green") for s, t in ((1, "L"), (-1, "R"))]
    p.eye(balls, (1.06, -3.16, 5.66), (.30, -1, .02), 1.0, (47, 239, 197), slant=15, brow=3.0, beam=2, part="EarL", face="EarLFace")
    p.cells["EarR"] += p.cells["EarL"][-2:]                 # the kit gives both eyes to one part: the right one goes to its own stalk
    del p.cells["EarL"][-2:]
    both = p.parts.pop("EarLFace")
    for t, s in (("L", 1), ("R", -1)):
        p.parts["Ear%sFace" % t] = [q for q in both if q["V"][:, 0].mean() * s > 0]
        p.limb("Ear" + t, (s * .34, -2.02, 4.72), (s * .86, -2.55, 5.36), .24, .22, "orange", 1, (0, 1, 0), **calm)
        p.speck("Ear%sGlow" % t)
    # the fan of its tail: five equal plates side by side in one sheet, like the fingers of an open hand; blue, then an arc of light, green, one orange hem
    up, o = unit(A(0, .46, .89)), p.hinge["Tail"] + (0, .14, -.02)
    n, half = np.cross((1, 0, 0), up), np.tan(np.radians(17.2))
    leaf = A([(.30, .30 * half), (2.14, 2.14 * half), (2.40, .56), (2.58, .30), (2.58, -.30), (2.40, -.56), (2.14, -2.14 * half), (.30, -.30 * half)])
    heart = np.where(leaf[:, :1] > 1, leaf - (.20, 0), leaf) * (1, .90)
    for a in (0, 35, -35, 70, -70):
        d = up * np.cos(np.radians(a)) + A(np.sin(np.radians(a)), 0, 0)
        b = p.fin("Tail", o, np.stack([n, d, np.cross(n, d)], 1), leaf, heart, rim="orange", tone="green", h=.10)
        b.stripe((-9, 9), [(0, 9), (1.32, 9), (1.32, -9), (0, -9)], "blue").stripe((-9, 9), [(1.22, 9), (1.32, 9), (1.32, -9), (1.22, -9)], "night").stripe((-9, 9), [(1.52, 9), (1.62, 9), (1.62, -9), (1.52, -9)], "night")
        for e in (1, -1):
            p.light("TailGlow", LIGHT, b.o + b.R @ A(e * .15, .02, 0), b.R, .10).outline((0, .1) if e > 0 else (-.1, 0), [(1.32, 1.42 * half * .82), (1.52, 1.42 * half * .82), (1.52, -1.42 * half * .82), (1.32, -1.42 * half * .82)])
    p.block("Tail", o - n * .02, np.stack([n, up, np.cross(n, up)], 1), .10).outline((-.1, .1), [(r * np.cos(q), r * np.sin(q)) for r, q in ((1.9, np.radians(v)) for v in np.arange(-84, 85, 12))] + [(0, -.3), (0, .3)], "night")
    p.joint("Tail", p.hinge["Tail"], .44, tone="blue*.8")
    p.speck("Planet", (0, -.2, 2.2))
    return p, fist


if __name__ == "__main__":
    pet, moved = build()
    pet.save(moved)
