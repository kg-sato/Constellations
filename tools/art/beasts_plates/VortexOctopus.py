"""VortexOctopus of plates (docs/VOXEL_LOOK.md, 8h): a tall mantle in four great plates with a whirl of light on its brow, two horns, six arms on the ground that lie clear of each other and two raised ones; each arm is a
row of plates with one row of suckers, large at the root, small at the tip. Under it the vortex turns.    python tools/art/beasts_plates/VortexOctopus.py"""
import numpy as np
from _plates import A, Line, Pet, frame, turn, unit
from SpiralNautilus import arm, lay, plates

VIEW, HEAD = 34, ((.07, -.9, 4.3), 2.0)
POSES = {"swim": {"Body": (0, 0, 8), "Tentacle1": (0, 8, 10), "Tentacle8": (0, -8, 10), "Tentacle2": (0, 0, 14), "Tentacle3": (0, 0, 14), "Tentacle4": (0, 0, 14), "Tentacle5": (0, 0, 14), "Tentacle6": (0, 0, 14), "Tentacle7": (0, 0, 14), "Head": (6, 0, -6)},
         "attack": {"Body": (-8, 0, 0), "Head": (12, 0, 0), "Jaw": (24, 0, 0), "Tentacle1": (-14, 10, -18), "Tentacle8": (-14, -10, 18), "Tentacle2": (-20, 0, 0), "Tentacle7": (-20, 0, 0)}}
TONES = dict(violet=(98, 58, 226), lilac=(168, 104, 250), face=(86, 50, 206), brow=(48, 26, 150), deep=(26, 12, 78), pink=(226, 84, 214), cup=(246, 214, 246), hollow=(150, 36, 150), beak=(250, 146, 34), horn=(52, 28, 150), pale=(214, 190, 250), planet=(250, 160, 60), sand=(255, 214, 130))
LIGHT = (255, 222, 110)


def whirl(b, n, pitch, high, wide=1.05):
    """one spiral of whole squares, flat on the first two axes of a block: n = how many squares it reaches, pitch = how many lie from turn to turn, wide = half as wide as this"""
    x = np.arange(-n - 1, n + 2)
    X, Y = np.meshgrid(x, x, indexing="ij")
    far, a = np.hypot(X, Y), np.arctan2(Y, X) / (2 * np.pi) % 1
    middle = pitch * (np.round(far / pitch - a) + a)        # the line that is nearest to a square
    on = (abs(far - middle) < wide) & (middle > 0) & (middle < n) | (far < 1.2)
    for i, row in zip(x, on):                               # one box for each run of squares in a row
        for run in np.split(x, np.flatnonzero(np.diff(row.astype(int))) + 1):
            if row[run[0] + n + 1]:
                b.box((i * b.h, (i + 1) * b.h), (run[0] * b.h, (run[-1] + 1) * b.h), (0, high))
    b.o = b.at((-b.h / 2, -b.h / 2, 0))
    return on


def build():
    p = Pet("VortexOctopus", TONES, .11)
    m = p.mid
    p.fade["violet"] = "lilac", (0, 0, 4.6), (0, 1.6, 8.0)
    # the mantle leans back over the eyes: four great plates
    line = Line([(m, -.15, 4.2, 1.42, 1.30), (m, .10, 5.2, 1.56, 1.40), (m, .55, 6.3, 1.40, 1.22), (m, 1.15, 7.4, 1.02, .90), (m, 1.80, 8.30, .52, .46)], up=(0, -1, .5))
    plates(p, "Head", line, (0, .22, .66), "violet", h=.22, rc=.55, edge=None, dull=.86, shine=.10, gap=2)
    p.rings("Head", line, (.66, 1), "violet", h=.22, rc=.55, edge=None, dull=.86, shine=.10, gap=2)
    p.ring("Head", line.at(.97), line.at(1), "violet", h=.15, core=None, gap=0, edge=None)
    o, R, w, t = line.at(.44)
    whirl(p.light("BodyGlow", LIGHT, o + R[:, 2] * (t - .02), R, .104), 9, 5, .104)
    for e in (1, -1):
        horn = Line([(m + e * 1.15, -.25, 5.25, .40), (m + e * 1.85, -.45, 5.55, .36), (m + e * 2.10, -.60, 6.35, .28), (m + e * 1.92, -.65, 7.05, .20)], up=(0, 1, 0))
        p.horn("Head", horn, 5, lambda i: "horn" if i < 3 else "pale", .5, 8, edge=None)
    # the face: two broad brows, a beak
    b = p.block("Head", (m, -.6, 3.75), None, .11)
    b.box((-1.32, 1.32), (-.77, 1.6), (-.88, .77), .2, "face").box((-.88, .88), (-1.10, 0), (-.77, .66), 0, "face")
    p.eye(b, (m + 1.10, -1.30, 3.80), (1, -1.25, .04), 1.2, (239, 196, 47), slant=14, brow=3.2)
    p.fang("Head", (m, -1.55, 3.85), frame((0, .45, .9), (0, 1, 0)), 1.35, (.66, .70), tones=("beak",) * 4, lean=0, bend=-22, steps=((.34, 1), (.28, .80), (.24, .56), (.16, .34)))
    p.block("Jaw", p.hinge["Jaw"], None, .09).box((-.27, .27), (-.72, .3), (-.18, .09), 0, "beak*.85").box((-.18, .18), (-.90, -.6), (-.09, .09), 0, "beak*.85")
    # the body, where the arms begin
    b = p.block("Body", (m, -.05, 2.85), None, .13)
    b.box((-1.04, 1.04), (-.91, .91), (-.65, .52), .3, "violet*.8").box((-.78, .78), (-.65, .65), (-.91, 0), .3, "violet*.7")
    skin, spots = dict(tone="violet", under="pink", cups=("cup", "hollow")), {}
    low = [(0, 0), (.85, .02), (1.60, -.85), (2.20, -2.05), (2.80, -2.42), (3.20, -1.90), (3.24, -1.20)]
    for t, way in ((2, 32), (7, -32), (3, 104), (6, -104), (4, 154), (5, -154)):
        q = [(u, z + (3.0 - p.hinge["Tentacle%d" % t][2]) * (u > 1.7)) for u, z in low]
        spots["Tip%d" % t] = arm(p, t, [way, *q], (.46, .10), 9, **skin)[0]
        p.speck("Tentacle%dGlow" % t)
    ball = p.hinge["Planet"]
    around = lambda q, y: unit(A(q[0] - ball[0], 0, q[2] - ball[2])) + (0, .8, 0)                                # noqa: E731    the one arm holds its planet, its suckers look to it
    spots["Tip1"] = arm(p, 1, [A(1.55, -.38, 2.74), A(2.75, .08, 3.16), A(3.62, .38, 3.92), A(3.88, .45, 4.75), A(3.5, .45, 5.52), A(2.8, .45, 5.86), A(2.2, .40, 5.62)], (.44, .10), 10, around, **skin)[0]
    spots["Tip8"] = arm(p, 8, [A(-1.45, -.62, 2.95), A(-2.55, -.75, 3.35), A(-3.30, -.85, 4.35), A(-3.45, -.95, 5.40), A(-3.10, -1.05, 6.20), A(-2.45, -1.10, 6.40)], (.44, .10), 10, lambda q, y: A(0, 1, 0), **skin)[0]
    p.speck("HeadGlow"), p.speck("Tentacle1Glow"), p.speck("Tentacle8Glow"), p.speck("FeelL"), p.speck("FeelR")
    b = p.block("Planet", ball, turn(x=14, y=10), .14)
    b.egg((0, 0, 0), .56, "planet", power=2.2).paint((-9, 9), (-9, 9), (-.14, .14), "sand")
    p.light("PlanetGlow", LIGHT, ball, lay(turn(x=14, y=10)), .10).slab([(0, .85, -.85, .85), (.1, .85, -.85, .85)], .8).slab([(-1, .65, -.65, .65), (1, .65, -.65, .65)], .6, cut=True)
    # the vortex: a funnel of turned plates that gets smaller downwards, and the whirl of light on the ground
    for i, (z, r) in enumerate(((1.75, .85), (1.30, .66), (.85, .48), (.42, .30))):
        p.block("Whirl", (m, -.05, z), turn(z=24 * i), .11).box((-r, r), (-r, r), (-.2, .2), 0, "pink*%.2f" % (1 - .1 * i))
    whirl(p.light("WhirlGlow", LIGHT, (m, -.05, .02), None, .22), 9, 5, .2)
    return p, spots


if __name__ == "__main__":
    pet, moved = build()
    pet.save(moved)
