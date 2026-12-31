"""TeslaEel of plates (docs/VOXEL_LOOK.md, 8h): an electric eel that rises out of one clear turn of its body: wide blue plates, every third one gold; its belly shines and so does its throat; a long lean golden head
with an open jaw under a row of three blades, a fin on each side.    python tools/art/beasts_plates/TeslaEel.py"""
import numpy as np
from _plates import A, Line, Pet, fan, frame, inner, turn, unit

VIEW, HEAD = 40, ((0, -1.1, 5.1), 1.9)
POSES = {"swim": {"Body": (0, 0, 6), "Neck": (0, 0, -9), "Head": (0, 0, 10), "Tail": (0, 0, 10), "Tail2": (0, 0, 12), "Tail3": (0, 0, 14), "FinL": (0, -14, 0), "FinR": (0, 14, 0)},
         "attack": {"Body": (8, 0, 3), "Neck": (24, 0, 0), "Head": (-16, 0, 0), "Jaw": (-24, 0, 0), "FinL": (0, 10, 22), "FinR": (0, -10, -22), "Tail": (0, 0, -6)}}
TONES = dict(armour=(34, 62, 206), gold=(255, 166, 26), ember=(232, 96, 30), face=(255, 180, 36), brow=(214, 104, 20), deep=(14, 16, 62), pale=(120, 240, 255), mouth=(196, 24, 88), fang=(250, 250, 240))
LIGHT = (90, 240, 255)
# its middle line from the tip of the tail to the back of the head: (x, y, z, half its width)
LINE = [(-2.80, -.66, 1.62, .24), (-2.68, -1.14, 1.02, .34), (-1.75, -1.52, .66, .44), (-.10, -1.42, .64, .54), (1.24, -.72, .70, .62), (1.74, .60, .74, .67), (1.02, 1.78, .78, .70), (-.22, 2.05, .85, .73), (-1.25, 1.42, 1.08, .74), (-1.45, .50, 1.55, .74),
        (-.82, -.16, 2.12, .73), (-.15, -.32, 2.70, .73), (.25, -.09, 3.26, .71), (.42, .35, 3.86, .68), (.28, .52, 4.45, .62), (.08, .20, 5.05, .58)]
PARTS = (("Tail3", 0, 3, 3), ("Tail2", 3, 5, 3), ("Tail", 5, 7, 2), ("Body", 7, 13, 6), ("Neck", 13, 15, 1))              # part, from, to (points of the line), how many plates


def build():
    p = Pet("TeslaEel", TONES, .1)
    p.mid = p.hinge["Head"][0]
    p.fade["face"] = "ember", (0, 0, 5.4), (0, 0, 4.0)

    def back(s):                                            # in the coil its belly lies on the ground, in the column it looks to the front
        u, o = np.clip((s - line.mark[8]) / (line.mark[11] - line.mark[8]), 0, 1), [np.interp(s, np.linspace(0, 1, 400), c) for c in line.p.T]
        return -(unit(A(o[0], o[1] - .4, 0) / 1.6 + (0, 0, -1.9)) * (1 - u) + A(0, -1, .1) * u)
    line, count = Line(LINE, back), 1
    for part, a, z, n in PARTS:
        gold = lambda i, c=count: (i + c) % 3 == 2                                                              # noqa: E731
        p.rings(part, line, np.linspace(line.mark[a], line.mark[z], n + 1), lambda i: "gold" if gold(i) else "armour", edge=lambda i: "gold*1.3" if gold(i) else "armour*1.6", dull=.76, shine=.15, gap=lambda i, t=part: int(i > 0 or t != "Tail3"),
                band=dict(on="below", wide=.64, tone="pale", border="deep", glow=(part + "Glow", LIGHT)))
        count += n
        if part != "Body":                                  # the tails hang on the body with their thick end
            o, R, w, _ = line.at(line.mark[z if part != "Neck" else a])
            p.joint(part, o, w * .82, R, long=.5)
    for i in (1, 2, 3):                                     # no hoops any more: their places in the body still spark
        for t in ("", "Glow"):
            p.speck("Ring%d%s" % (i, t), line.at(line.mark[2])[0] if i == 3 else None)
    o, R = line.at(0)[:2]                                   # a leaf at the end of its tail
    leaf = A([(-.2, .30), (.45, .85), (1.45, 0), (.45, -.85), (-.2, -.30)])
    p.fin("Tail3", o, frame(R[:, 2], -R[:, 1]), leaf, inner(leaf, .80, (.2, 0)), rim="gold", tone="armour")
    # the two fins behind its jaws, two broad stripes of light each
    for s, t in ((1, "L"), (-1, "R")):
        leaf = fan((0, 0), [(1.90, 1.10), (1.95, -.30), (1.0, -1.65)], .84, (0, .60), (0, -.85))
        p.fin("Fin" + t, p.hinge["Fin" + t] + (s * .25, 0, 0), frame((0, 0, 1), (s, .34, 0)), leaf, inner(leaf, .88), [(A(q) * .30, A(q) * .80, .11, .24, ("Fin%sGlow" % t, LIGHT)) for q in ((1.98, .45), (1.52, -1.02))], rim="gold", tone="armour")
    # the head: long and lean, each step narrower and lower than the one behind it; a blue ridge down its bridge, a blue lip
    R, o = turn(x=7), p.hinge["Head"]
    b = p.block("Head", o, R, .1)
    b.box((-.70, .70), (-.9, .6), (-.4, .8), 0, "face").box((-.60, .60), (-1.4, -.8), (-.4, .6), 0, "face").box((-.50, .50), (-2.0, -1.3), (-.4, .3), 0, "face").box((-.40, .40), (-2.6, -1.9), (-.4, .2), 0, "face").box((.5, .9), (-.5, .3), (-.9, .3), 0, "face", both=True)
    for y0, y1, z in ((-2.0, -1.2, .5), (-1.5, -.7, .8), (-1.0, .5, 1.0)):
        b.box((-.2, .2), (y0, y1), (z - .4, z), 0, "armour")
    b.box((.1, .3), (-2.7, -2.4), (-.1, .1), 0, cut=True, both=True).paint((-.35, .35), (-2.41, -2.2), (-.15, .15), "deep")
    b.box((-.30, .30), (-2.4, .2), (-.6, -.2), 0, cut=True).box((-.35, .35), (-2.3, .2), (-.3, -.2), 0, "mouth").paint((-9, 9), (-9, -.5), (-.41, -.3), "armour")
    p.eye(b, b.at((.70, -1.16, .26)), R @ A(1, -.85, .12), .84, LIGHT, up=R @ A(0, 0, 1))
    J = R @ turn(x=30)
    j = p.block("Jaw", p.hinge["Jaw"], J, .1)
    j.box((-.60, .60), (-.8, .4), (-.5, -.1), 0, "face").box((-.50, .50), (-1.4, -.7), (-.5, -.1), 0, "face").box((-.40, .40), (-2.0, -1.3), (-.5, 0), 0, "face")
    j.box((-.30, .30), (-1.8, .2), (-.2, .2), 0, cut=True).paint((-9, 9), (-9, -.4), (-.2, .1), "armour").paint((-.29, .29), (-1.79, .2), (-.35, -.19), "mouth")
    p.light("JawGlow", LIGHT, j.at((0, -.8, -.18)), J, .06).box((-.12, .12), (-.8, .8), (-.06, .06))
    for s in (1, -1):
        p.fang("HeadFace", b.at((s * .32, -2.36, -.35)), R, 1.05, .26), p.fang("HeadFace", b.at((s * .44, -1.70, -.35)), R, .55, .22)
        p.fang("JawFace", j.at((s * .30, -1.80, -.1)), J, .34, .22, True)
    # three blades in one row down the middle of its head, as on the wyrm's back
    for y, lean, k in ((-.62, 24, .80), (.10, 36, 1.0), (.74, 58, .80)):
        up = R @ A(0, np.sin(np.radians(lean)), np.cos(np.radians(lean)))
        p.blade("Head", ((3, 3), (4, 4), (3, 4), (2, 3), (1, 2)), b.at((0, y, .72)), frame(up, R[:, 0]), .14 * k, ("gold", "armour"), vein=("HeadGlow", LIGHT, 5, 12))
    return p


if __name__ == "__main__":
    build().save()
