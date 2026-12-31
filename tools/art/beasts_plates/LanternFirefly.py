"""LanternFirefly of plates (docs/VOXEL_LOOK.md, 8h): a beetle that hangs upright in the air; its hind body is one large lantern, light behind eight tall windows; a forked horn, two wings of two blades, wing cases
like a cape. No lance, no shield, no chains.    python tools/art/beasts_plates/LanternFirefly.py"""
import numpy as np
from AmbrosiaBee import CALM, claws, inset, leg, oval, plane, streak
from _plates import A, Line, Pet, frame

VIEW, HEAD = 38, ((0, -.5, 5.5), 1.45)
POSES = {"fly": {"WingL": (0, -22, 0), "WingR": (0, 22, 0), "Tail": (8, 0, 0), "LimbFL": (12, 0, 0), "LimbHR": (-10, 0, 0), "Head": (4, 0, 8)},
         "attack": {"Body": (10, 0, 0), "Tail": (-24, 0, 0), "Head": (12, 0, 0), "JawL": (0, 0, -14), "JawR": (0, 0, 14), "ArmL": (-22, 0, -10), "ArmR": (-22, 0, 10), "ForeL": (-14, 0, 0), "ForeR": (-14, 0, 0), "WingL": (0, 20, 12), "WingR": (0, -20, -12), "CaseL": (0, -14, 10), "CaseR": (0, 14, -10)}}
TONES = dict(armour=(36, 104, 116), night=(22, 58, 84), face=(138, 186, 204), brow=(24, 62, 88), deep=(16, 40, 60), orange=(246, 150, 34), gold=(255, 186, 48), leaf=(24, 116, 92), slate=(108, 156, 196))
LIGHT = (170, 255, 74)


def build():
    p = Pet("LanternFirefly", TONES, .1)
    # the lantern: a barrel of light in a cage of eight broad bars under a roof of two plates, a golden foot
    o, up = A(0, .42, 1.62), oval((0, 0, 1), (0, 1, 0))
    rows = lambda g: [(v, w + g, -w - g, w + g) for v, w in ((-1.30, .46), (-1.06, .74), (-.70, .98), (-.20, 1.10), (.45, 1.10), (1.0, .94))]          # noqa: E731
    p.light("TailGlow", LIGHT, o, up, .12).slab(rows(0), .62).box((-9, 9), (.80, 9), (-9, 9), cut=True)
    cage = p.block("Tail", o, up, .12).slab(rows(.12), .68, "night")
    for a, z in ((.12, .60), (-.60, -.12)):
        cage.box((a, z), (-1.02, .72), (-9, 9), cut=True).box((-9, 9), (-1.02, .72), (a, z), cut=True)
    s = lambda z, w: (A(0, .42, z), up, w, w)                                                                   # noqa: E731
    p.ring("Tail", s(2.42, 1.22), s(2.80, .96), "armour", h=.24, gap=0, **CALM)
    p.ring("Tail", s(2.78, .84), s(3.16, .52), "armour*.8", h=.24, gap=0, **CALM)
    p.ring("Tail", s(.10, .26), s(.42, .52), "gold", h=.15, gap=0, **CALM)
    p.fang("Tail", (0, .42, .16), np.eye(3), .20, .34, tones=("orange", "gold", "gold", "gold"), lean=0, bend=0)
    p.speck("Motes")
    # the chest in two plates, the broad shield behind the head that all fireflies have
    c = lambda y, z, w, t, lean: (A(0, y, z), oval((0, -np.sin(np.radians(lean)), np.cos(np.radians(lean))), (0, 1, 0)), w, t)                                         # noqa: E731
    p.ring("Body", c(.44, 2.92, .52, .46, 6), c(.34, 3.66, .80, .62, 10), "armour*.8", gap=0, h=.16, **CALM)
    p.ring("Body", c(.34, 3.64, .92, .72, 10), c(.06, 4.62, 1.04, .72, 16), "armour", h=.2, **CALM)
    p.speck("BodyGlow")
    shield = A([(0, -1.18), (.55, -1.10), (1.0, -.74), (1.20, -.2), (1.20, .2), (1.0, .74), (.55, 1.10), (0, 1.18), (-.3, .9), (-.3, -.9)])
    p.fin("Body", (0, .30, 4.62), np.stack([(0, -.94, .34), (0, .34, .94), (1, 0, 0)], 1), shield, inset(shield, .20), rim="orange", tone="armour", h=.11, thick=(1, 2))
    # the head, its jaws, the forked horn
    b = p.block("Head", (0, -.42, 5.20), None, .09)
    b.box((-.72, .72), (-.45, .52), (-.36, .52), 0, "face").box((-.54, .54), (-.54, .40), (-.62, -.3), 0, "face").box((-.36, .36), (-.63, 0), (-.36, .22), 0, "face").box((-.27, .27), (-.63, 0), (-.72, -.3), 0, "face*.86").box((-.27, .27), (-.60, .45), (.2, .66), 0, "brow")
    p.eye(b, (.68, -.82, 5.34), (.75, -1, .06), .74, (149, 239, 47))
    p.horn("Head", Line([(0, -.42, 5.66, .36), (0, -.72, 6.30, .30), (0, -1.02, 6.84, .25)], up=(0, 1, .5)), 3, lambda i: "night", .1, 0, edge=None,
           band=dict(on="below", wide=.34, tone="gold", border="night*.6", ends=0, glow=("HeadGlow", LIGHT)))
    for s, t in ((1, "L"), (-1, "R")):
        p.horn("Head", Line([(s * .04, -1.00, 6.62, .23), (s * .62, -1.18, 6.94, .21), (s * .98, -1.36, 7.32, .18), (s * .92, -1.48, 7.62, .15)], up=(0, 1, .3)), 5, lambda i: "night" if i < 3 else "orange", .40, 10 * s, edge=None)
        p.fang("Jaw" + t, p.hinge["Jaw" + t] + (s * .12, .1, -.10), frame((-s * .55, 1, .08), (-s, 0, 0)), 1.25, (.24, .28), tones=("night", "night", "orange", "orange"), lean=0, bend=26)
        # two blades in one wing, one long streak of light in each
        for tip, long, wide in (((3.36, 1.10, 2.85), 4.42, 1.0), ((3.30, 1.00, -.20), 3.46, .84)):
            line = A([(0, .16), (.22, .40), (.50, .54), (.75, .44), (.93, .18), (1, -.06), (.90, -.28), (.68, -.46), (.38, -.40), (0, -.16)]) * (long, wide)
            b = p.fin("Wing" + t, p.hinge["Wing" + t] + (s * .1, .1, 0), plane((s * tip[0], *tip[1:]), (0, 0, 1)), line, inset(line, .13), rim="slate", tone="leaf", h=.11)
            streak(p, b, "Wing%sGlow" % t, LIGHT, A([(.18, .02), (.30, .19), (.48, .27), (.66, .24), (.80, .10), (.83, -.02), (.74, -.16), (.55, -.24), (.32, -.18)]) * (long, wide), "leaf*.42")
        # the wing case: hard, dark, with an orange rim, open like a cape
        line = A([(-.1, .36), (.7, .62), (1.6, .62), (2.3, .34), (2.62, -.05), (2.2, -.42), (1.3, -.60), (.5, -.52), (-.1, -.30)])
        p.fin("Case" + t, p.hinge["Case" + t] + (s * .30, .30, 0), plane((s * 1.30, .62, -2.0), (s * 1, .35, .7)), line, inset(line, .15), [((.62, 0), (1.9, 0), .11, .11, ("Case%sGlow" % t, LIGHT))], rim="orange", tone="armour", h=.11, thick=(1, 2))
        # two arms and four legs
        a, k = p.hinge["Arm" + t], p.hinge["Fore" + t]
        f = k + (s * .16, -1.0, .52)
        leg(p, "Arm" + t, a, k, wide=(.40, .30), tones=("armour",))
        leg(p, "Fore" + t, k, f, wide=(.30, .24), tones=("armour",))
        claws(p, "Fore" + t, f, (-s * .10, -1, .5), "orange", .56, .20, (-30, 0, 30), up=(0, -.5, 1), bend=18)
        p.speck("Fore%sGlow" % t)
        for q, foot in (("F", (1.42, -1.16, 1.80)), ("H", (1.78, .44, 1.40))):
            a, k, f = p.hinge["Limb" + q + t], p.hinge["Low" + q + t], A(s * foot[0], *foot[1:])
            leg(p, "Limb" + q + t, a, k, wide=(.28, .26), tones=("armour",))
            leg(p, "Low" + q + t, k, f, wide=(.24, .17), tones=("night",))
            claws(p, "Low" + q + t, f, (s * .15, -.2, -1), "orange", .46, .18, (-26, 26), up=(0, -1, 0), bend=-12)
    return p


if __name__ == "__main__":
    build().save(spots=dict(Lance=A(-1.85, -1.3, 4.6)))
