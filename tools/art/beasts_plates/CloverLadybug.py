"""CloverLadybug of plates (docs/VOXEL_LOOK.md, 8h): one round red dome in two wing cases with seven large black dots, a dark shield and head with cream cheeks, six legs, and on its horn one large clover
with four leaves.    python tools/art/beasts_plates/CloverLadybug.py"""
import numpy as np
from AmbrosiaBee import inset, stride
from _plates import A, Line, Pet, frame, turn, unit

VIEW, HEAD = 40, ((0, -1.4, 3.0), 1.35)
POSES = {"step": {"ArmL": (-10, 0, -10), "LegFR": (0, 0, 14), "ShinFR": (-10, 0, 0), "LegHL": (0, 0, -14), "Head": (4, 0, 8)},
         "attack": {"Body": (-10, 0, 0), "Head": (-14, 0, 0), "JawL": (0, 0, -18), "JawR": (0, 0, 18), "WingL": (-14, -38, -24), "WingR": (-14, 38, 24), "UnderL": (0, -12, -48), "UnderR": (0, 12, 48), "ArmL": (-24, 0, 0), "ArmR": (-24, 0, 0)}}
TONES = dict(red=(236, 34, 30), wine=(150, 14, 34), dark=(60, 54, 82), night=(48, 42, 66), face=(66, 58, 90), cream=(250, 240, 214), brow=(42, 36, 60), deep=(40, 34, 58), leaf=(30, 158, 44), lime=(112, 232, 64), moss=(20, 140, 48), claw=(244, 236, 214), pale=(150, 140, 186))
LIGHT = (168, 255, 84)


def dot(p, part, at, look, r, tone="ink", half=0):
    """a round dot, a thin disc of fine blocks sunk into the last large block of a part, whose own corners take its colour; half = only its left (1) or right (-1) half"""
    under = next(b for b in p.cells[part][::-1] if b.h > .1)
    under.ops.append(("paint", A([(v - r * .9, v + r * .9) for v in A(at) - under.o]), r * .9, 2.0, tone, None))
    n = unit(look)
    x = unit(np.cross((0, 0, 1), n))
    b = p.block(part, at, np.stack([n, x, np.cross(n, x)], 1), .09)
    b.outline((-.36, .09), [(r * np.cos(w), r * np.sin(w)) for w in np.linspace(0, 2 * np.pi, 24, endpoint=False)], tone)
    if half:
        b.box((-9, 9), sorted((0, half * 9 * np.sign(n[1]))), (-9, 9), cut=True)


def build():
    p = Pet("CloverLadybug", TONES, .11)
    p.tones["ink"] = (34, 28, 48)
    p.fade["red"] = "wine", (0, 0, 2.6), (0, 0, .9)
    # the belly, and the shield behind the head with a cream patch at each side
    back = p.block("Body", (0, 1.05, 1.45), None, .2).egg((0, 0, 0), (1.76, 1.42, 1.50), "night", power=2.6).box((-9, 9), (-9, 9), (-9, -.7), cut=True)
    light = p.light("BodyGlow", LIGHT, (0, 1.05, 1.45), None, .2).egg((0, 0, 0), (1.76, 1.42, 1.50), power=2.6).box((-9, 9), (-9, 9), (-9, .2), cut=True).box((1.2, 9), (-9, 9), (-9, 9), cut=True, both=True)
    for a, z in ((-9, .2), (.4, .8), (1.0, 9)):             # two bars of light across its back, seen when the cases open
        light.box((-9, 9), (a, z), (-9, 9), cut=True)
    for a in (.2, .8):
        back.box((-1.2, 1.2), (a, a + .2), (.2, 9), cut=True)
    p.block("Body", (0, -.36, 2.02), None, .15).slab([(-.45, 1.20, -.75, .75), (.45, 1.50, -.90, .90)], .32, "dark")
    for s in (1, -1):                                       # one round cream spot on each side of it
        dot(p, "Body", (s * 1.37, -.40, 2.30), (s * .92, -.36, .10), .40, "cream")
    # the dome: round every way, in two wing cases, with seven dots
    r, k = A(2.14, 1.88, 2.13), 2.45
    for s, t in ((1, "L"), (-1, "R")):
        o = A(s * .07, 1.04, 1.46)
        b = p.block("Wing" + t, o, None, .21)
        b.egg((0, 0, 0), r, "red", power=k).egg((0, 0, 0), r - .32, cut=True, power=k).box(sorted((0, -s * 9)), (-9, 9), (-9, 9), cut=True).box((-9, 9), (-9, 9), (-9, -.21), cut=True).box((-9, 9), (-9, -1.22), (-9, 9), cut=True)
        for q, wide in (((0, -.26, .96), .42), ((.80, -.28, .52), .46), ((.52, .46, .74), .46), ((.80, .72, .16), .42)):
            q = A(q) * (s, 1, 1)
            at = q / (np.abs(q / r) ** k).sum() ** (1 / k)
            look = unit(np.sign(at) * np.abs(at / r) ** (k - 1) / r) if q[0] else A(0, -.05, 1)                 # the top of the dome is flat
            dot(p, "Wing" + t, o + at - look * (.03 if q[0] else .10), look, wide, half=s * (q[0] == 0))
        # the thin wing under it
        line = A([(0, .2), (.8, .40), (1.45, .2), (1.45, -.30), (.7, -.40), (0, -.2)])
        p.fin("Under" + t, (s * .56, .50, 3.03), np.stack([(0, .12, .99), unit((s * .10, .97, -.12)), (1, 0, 0)], 1), line, inset(line, .13), [((.36, 0), (1.17, 0), .09, .18, ("Under%sGlow" % t, LIGHT))], rim="cream", tone="moss", h=.09, thick=(.67, 1.34))
    # the head
    b = p.block("Head", (0, -1.05, 2.78), None, .1)
    b.box((-.80, .80), (-.55, .60), (-.50, .55), 0, "face").box((-.55, .55), (-.75, .1), (-.62, .30), 0, "face").box((-.30, .30), (-.70, .5), (.2, .72), 0, "dark").box((-.42, .42), (-.85, 0), (-.72, -.34), 0, "dark")
    p.eye(b, (.76, -1.54, 2.92), (.75, -1, .06), .80, (142, 239, 47), tones=("cream", "brow", "cream"))
    for i, s in ((-4, 1), (-2, -1)):                        # the corner of the frame that would stand over the brow beside the nose
        p.cells["Head"][i].box(sorted((-s * .13, -s * 9)), (-9, 9), (.17, 9), cut=True)
    p.speck("HeadGlow")
    for s, t in ((1, "L"), (-1, "R")):
        p.fang("Jaw" + t, p.hinge["Jaw" + t] + (s * .16, .1, -.24), frame((-s * .55, 1, .10), (-s, 0, 0)), 1.25, (.28, .34), tones=("wine", "red", "red", "cream"), lean=0, bend=24)
    # its horn, that grows into the stalk of the clover
    line = Line([(0, -.98, 3.20, .26), (0, -1.16, 3.80, .20), (0, -1.50, 4.42, .16), (0, -1.84, 4.88, .14)], up=(0, 1, .6))
    p.horn("Head", line, 4, lambda i: "dark" if i < 2 else "moss", .2, 0, edge=None)
    o, R = A(0, -2.02, 4.92), turn(x=8) @ A([(0, 1, 0), (1, 0, 0), (0, 0, 1)]).T
    for a in np.radians((45, 135, 225, 315)):               # four hearts in one grid, so that a straight cross of air parts them
        heart = A([(.13, 0), (.36, .19), (.84, .64), (1.10, .60), (1.27, .38), (1.24, .20), (1.00, 0), (1.24, -.20), (1.27, -.38), (1.10, -.60), (.84, -.64), (.36, -.19)]) * .70 @ A([(np.cos(a), np.sin(a)), (-np.sin(a), np.cos(a))])
        p.fin("Clover", o, R, heart, inset(heart, .09), rim="lime", tone="leaf", h=.075)
    p.block("Clover", o, R, .06).box((-.06, .06), (-.24, .24), (-.24, .24), 0, "leaf")
    p.light("CloverGlow", LIGHT, o, R, .075).box((-.225, .225), (-.15, .15), (-.15, .15))
    # six legs
    for s, t in ((1, "L"), (-1, "R")):
        look = (.29, .16, .20), ("dark", "dark", "night"), "pale", "claw"
        stride(p, "Arm" + t, "Arm" + t, p.hinge["Arm" + t], (s * 1.60, -1.28, 1.92), (s * 1.56, -2.12 if s > 0 else -1.94, 0), *look, (s * .4, -1, 0))
        for q, fx, toe in (("F", (.24, -.14), (1, -.8, 0)), ("H", (.22, .52), (1, -.45, 0))):
            k = p.hinge["Shin" + q + t] + ((s * .32, .04, .02) if q == "H" else (s * .08, 0, 0))       # the hind knees stand clear of the dome
            stride(p, "Leg" + q + t, "Shin" + q + t, p.hinge["Leg" + q + t], k, (k[0] + s * fx[0], k[1] + fx[1], 0), *look, (s * toe[0], *toe[1:]))
    return p


if __name__ == "__main__":
    build().save(spots=dict(Horn=A(0, -2.02, 4.92)))
