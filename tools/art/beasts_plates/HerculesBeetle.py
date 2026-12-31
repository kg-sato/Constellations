"""HerculesBeetle of plates (docs/VOXEL_LOOK.md, 8h): violet armour, a golden back with one streak of light on each wing case, the great horn, violet with a golden point; the lion of Hercules is a collar of four broad
orange blades laid back over its shoulders.    python tools/art/beasts_plates/HerculesBeetle.py"""
import numpy as np
from _plates import A, AHEAD, Line, Pet, frame, turn, unit

VIEW, HEAD = 38, ((0, -1.9, 2.1), 1.7)
POSES = {"step": {"LegFL": (0, 0, -16), "ShinFL": (-14, 0, 0), "LegHR": (0, 0, 14), "ShinHR": (12, 0, 0), "Head": (4, 0, 8), "Horn": (3, 0, 0)},
         "attack": {"Body": (-17, 0, 0), "Horn": (-10, 0, 0), "Head": (-18, 0, 0), "JawL": (0, 0, -16), "JawR": (0, 0, 16), "WingL": (14, -20, 0), "WingR": (14, 20, 0), "Mane": (12, 0, 0), "LegFL": (-24, 0, 0), "LegFR": (-24, 0, 0), "ShinFL": (28, 0, 0), "ShinFR": (28, 0, 0)}}
TONES = dict(armour=(98, 62, 128), face=(142, 100, 172), brow=(60, 34, 84), deep=(26, 14, 38), rim=(188, 150, 214), gold=(255, 166, 26), ember=(226, 92, 26), pale=(255, 224, 150), mane=(246, 104, 24), wine=(96, 28, 48), horn=(70, 42, 98), amber=(246, 134, 30), claw=(255, 178, 50))
LIGHT = (255, 238, 160)


def build():
    p = Pet("HerculesBeetle", TONES, .12)
    p.fade["gold"] = "ember", (0, 0, 2.7), (0, 0, .9)
    st = lambda y, z, w, below, above: (A(0, y, z), AHEAD, w, (below, above))                                   # noqa: E731
    calm = dict(edge=None, dull=.80, shine=.12)
    # the hind body, dark under the wing cases, then the shield: light burns in the groove between them
    p.row("Body", [st(3.35, 1.5, .60, .45, .4), st(2.1, 1.62, 1.4, .88, .8), st(.7, 1.7, 1.5, .95, .9)], "armour*.8", gap=lambda i: int(i > 0), **calm)
    p.ring("Body", st(.80, 1.8, 1.76, 1.0, 1.2), st(-1.0, 1.85, 1.45, .85, 1.05), "armour", edge="rim", dull=.80, by=[(.45, 1.88, (1.0, 1.3))], core=("BodyGlow", LIGHT))
    case = [st(3.75, 1.75, .85, .5, .50), st(2.45, 1.75, 1.80, .85, 1.2), st(.86, 1.75, 1.92, .9, 1.35)]
    for s, t in ((1, "L"), (-1, "R")):
        p.shell("Wing" + t, case, s, "gold", low=-.35, gap=.09, band=dict(on="above", wide=.14, at=.50, tone="pale", border="wine", ends=0, long=1, glow=("Wing%sGlow" % t, LIGHT)), **calm)
    # the great horn, violet with a golden point, one streak of light on each side, two teeth
    line = Line([(0, .10, 2.65, .86, .62), (0, -.55, 3.6, .72, .58), (0, -1.45, 4.55, .56, .52), (0, -2.45, 5.14, .42, .44), (0, -3.15, 5.0, .28, .31)], up=lambda s: (0, 1 - s, .2 + s))
    p.horn("Horn", line, 7, lambda i: "horn" if i < 4 else "amber" if i < 5 else "gold", .85, 16, edge=None, band=lambda i: dict(on="sides", wide=.22, tone="pale", border="horn*.6", ends=0, glow=("HornGlow", LIGHT)) if i < 4 else ())
    for s, long in ((.62, .70), (.84, .54)):
        o, R, w, t = line.at(s)
        p.fang("Horn", o - R[:, 2] * (t - .1), frame(R[:, 2] - R[:, 1] * .35, -R[:, 1]), long, .40, tones=("gold",), lean=0, bend=6)
    # the head, its horn and its jaws
    b = p.block("Head", (0, -1.25, 1.75), None, .1)
    b.box((-.80, .80), (-.60, .75), (-.60, .60), 0, "face").box((-.50, .50), (-.85, 0), (-.60, .30), 0, "face").box((-.30, .30), (-.80, .7), (.2, .80), 0, "brow").box((-.60, .60), (-.75, .5), (-.75, -.4), 0, "brow")
    p.eye(b, (.76, -1.74, 1.98), (.75, -1, .06), .80)
    nose = Line([(0, -1.80, 1.62, .36, .40), (0, -2.45, 1.58, .32, .38), (0, -3.05, 1.92, .28, .32), (0, -3.50, 2.60, .19, .24)], up=lambda s: (0, s, 1 - s))
    p.horn("Head", nose, 5, lambda i: "horn" if i < 3 else "amber" if i < 4 else "gold", .85, -10, edge=None)
    # the collar: two broad blades on each side, laid back over the shoulder
    for s in (1, -1):
        for a, y, lift in ((24, -1.02, .30), (60, -1.08, .42)):
            c, u = np.cos(np.radians(a)), np.sin(np.radians(a))
            out = unit((s * c, -.30, u))
            p.blade("Mane", ((4, 5), (3, 3), (2, 2), (1, 1)), A(s * c * 1.36, y, 1.85 + u * 1.0) + out * lift, frame(A(s * c * .62, 1, u * .50), out), .15, ("gold", "mane"), thick=(.67, 1.34))
    for s, t in ((1, "L"), (-1, "R")):
        p.fang("Jaw" + t, p.hinge["Jaw" + t] + (s * .20, .1, -.38), frame((-s * .62, 1, .08), (-s, 0, 0)), 1.6, (.34, .40), tones=("horn", "amber", "gold", "gold"), lean=0, bend=26)
        for q, foot in (("F", (.34, -.42)), ("H", (.32, .55))):                                                 # a thick upper arm in two plates, the knee, a slim shin in two, the foot with three claws
            a, k = p.hinge["Leg" + q + t], p.hinge["Shin" + q + t]
            e, out, d = A(k[0] + s * foot[0], k[1] + foot[1], 0), unit((s * .9, foot[1] * 1.3, 0)), unit(k - A(k[0] + s * foot[0], k[1] + foot[1], 0))
            leg = lambda *o, **more: p.limb(*o, ball=False, **{**dict(edge=None, dull=.80, shine=.12), **more})                 # noqa: E731, B023
            leg("Leg" + q + t, a, k + unit(k - a) * .06, .52, .42, "armour", 2, side=(0, 0, 1))
            leg("Shin" + q + t, k + d * .46, k - d * .26, .50, .44, "armour", 1, edge="rim")
            leg("Shin" + q + t, k - d * .24, e + d * .42, .33, .27, "armour", 2, core="armour*.45", h=.07)
            leg("Shin" + q + t, e + d * .44, e + (0, 0, .02), .29, .40, "horn", 1)
            for y in (-34, 0, 34):
                w = turn(z=y) @ out
                p.fang("Shin" + q + t, e + w * .30 + (0, 0, .22), frame(-w + (0, 0, .15), (0, 0, -1)), .62, .28, tones=("claw",), lean=0, bend=14)
    p.speck("HeadGlow"), p.speck("Motes")
    return p


if __name__ == "__main__":
    build().save()
