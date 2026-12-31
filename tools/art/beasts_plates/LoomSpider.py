"""LoomSpider of plates (docs/VOXEL_LOOK.md, 8h): a tall spider: six legs stand, the two in front hold up its loom, one large web of light; all eight long and thin with a sharp knee; a large round hind body with a
pink band and a belt of light, out of which a broad cloth falls; a pale face with two great eyes and two small ones.    python tools/art/beasts_plates/LoomSpider.py"""
import numpy as np
from AmbrosiaBee import oval
from _plates import A, Line, Pet, along, frame, turn, unit
from SpiralNautilus import plates

VIEW, HEAD = 36, ((0, -2.9, 2.9), 1.35)
POSES = {"walk": {"LegFL": (0, 0, -16), "ShinFL": (-12, 0, 0), "LegFR": (0, 0, 10), "LegHL": (0, 0, 14), "LegHR": (0, 0, -14), "ShinHR": (12, 0, 0), "Belly": (0, 0, 6), "Cloth": (0, 0, 14), "Head": (4, 0, -8)},
         "attack": {"Body": (-10, 0, 0), "Head": (-8, 0, 0), "Jaw": (-18, 0, 0), "Loom": (16, 0, 0), "LegFL": (-18, 0, 0), "LegFR": (-18, 0, 0), "FeelL": (-16, 0, 12), "FeelR": (-16, 0, -12), "Cloth": (18, 0, 0)}}
TONES = dict(armour=(84, 60, 176), brow=(56, 38, 130), deep=(24, 16, 62), pink=(238, 48, 150), lilac=(176, 158, 250), orange=(246, 138, 34), gold=(255, 186, 52), pale=(232, 236, 246), face=(224, 228, 242), fang=(248, 240, 222))
LIGHT = (255, 214, 96)


def build():
    p = Pet("LoomSpider", TONES, .10)
    calm = dict(edge=None, dull=.82, shine=.12)
    # the narrow front body, and behind its thin waist the hind body: large and round, one pink band, one belt of light
    plates(p, "Body", Line([(0, .10, 3.50, .40, .34), (0, -.70, 3.42, .82, .58), (0, -1.55, 3.38, .80, .56), (0, -2.20, 3.30, .58, .46)]), (0, .45, 1), "armour", h=.13, rc=.6, **calm)
    end, front, R = A(0, 3.46, 4.70), A(0, .20, 3.98), oval((0, -1, -.22), (0, 0, 1))
    full = lambda u: 1.54 * (1 - abs(2 * u - .92) ** 2.5 * .80) ** .5                                             # noqa: E731    half its width along the way from its end to the waist
    st = lambda u: (end * (1 - u) + front * u, R, full(u), full(u) * .90)                                       # noqa: E731
    cut = (0, .22, .50, .58, .84, 1)
    p.row("Belly", [st(u) for u in cut], ("armour", "armour", "armour", "pink", "armour").__getitem__, h=.21, rc=.62, gap=lambda i: int(i > 0), **calm,
          by=lambda i: [((u - cut[i]) / (cut[i + 1] - cut[i]), *st(u)[2:]) for u in np.arange(.05, 1, .10) if cut[i] < u < cut[i + 1]])
    w = full(.54) + .06
    p.glow["BellyGlow"] = LIGHT
    p.ring("BellyGlow", (*st(.515)[:2], w, w * .90), (*st(.565)[:2], w, w * .90), "gold", h=.21, rc=.62, edge=None, core=None, gap=0)
    p.joint("Belly", (0, .02, 3.68), .40)
    # the cloth that it weaves: one ribbon with two broad stripes
    cloth = Line([(0, 3.24, 4.66, .34, .08), (0, 3.74, 4.62, .50, .08), (0, 4.02, 3.90, .54, .08), (0, 3.92, 2.80, .54, .08), (0, 3.70, 1.80, .54, .08), (0, 3.96, .95, .54, .08)], up=lambda s: (0, s, 1.05 - s))
    plates(p, "Cloth", cloth, (0, .16, .36, .56, .76, .90, 1), lambda i: ("pink", "gold", "pink", "armour", "pink", "gold")[5 - i], h=.09, rc=.01, edge=None, dull=.9, shine=.05, gap=0)

    def stilt(upper, lower, a, k, f, w, knee=.72):
        """a long thin leg: a short thigh up to a sharp knee, a shin in two plates that falls (or rises) to a point; each plate with a groove behind it and one pale edge"""
        a, k, f = A(a), A(k), A(f)
        d, e, long = unit(k - a), unit(f - k), np.linalg.norm(f - k)
        side, out = unit(np.cross(d, e)), unit(d - e)       # the knee points away from both
        plate = lambda part, q, z, w0, w1: p.limb(part, q, z, w0, w1, "armour", 1, side, ball=False, gap=1, edge="lilac", dull=.62, shine=.20, h=.06)                    # noqa: E731
        p.joint(upper, a, w * 1.1, along(a, k, side))
        plate(upper, a, k - d * w * .5, w * 1.05, w * 1.05)
        p.joint(lower, k, w * .98, along(k, f, side), "brow")
        if knee:
            p.fang(lower, k - out * w * .6, frame(out, d), knee, (w * 2.1, w * 2.3), True, tones=("brow*1.3", "brow*1.3", "orange", "gold"), lean=0, bend=0, steps=((.42, 1), (.26, .72), (.18, .50), (.14, .28)))
        plate(lower, k + e * w * .7, k + e * long * .46, w * .92, w * .84)
        p.joint(lower, k + e * long * .47, w * .72, along(k, f, side))
        plate(lower, k + e * long * .47, k + e * long * .80, w * .76, w * .66)
        p.fang(lower, k + e * long * .79, frame(-e, side), long * .206, w * 1.16, tones=("orange", "orange", "gold", "gold"), lean=0, bend=0)
    for s, t in ((1, "L"), (-1, "R")):
        for q, foot in (("F", (2.45, -3.45)), ("M", (3.12, -.98)), ("H", (2.62, 2.00))):
            stilt("Leg" + q + t, "Shin" + q + t, p.hinge["Leg" + q + t], p.hinge["Shin" + q + t], (foot[0] * s, foot[1], 0), .175)
            p.speck("Shin%s%sGlow" % (q, t))
        stilt("Loom", "Loom", (s * .45, -1.70, 3.45), (s * 1.92, -2.05, 4.40), (s * 2.16, -2.46, 7.13), .175, 0)     # the two in front hold the loom
        # its feelers beside the jaws
        a, k, tip = p.hinge["Feel" + t], A(s * 1.22, -2.98, 2.60), A(s * 1.16, -3.42, 1.95)
        p.limb("Feel" + t, a, k, .15, .13, "armour", 1, (0, 0, 1), **calm)
        p.joint("Feel" + t, k, .14, along(k, tip), "brow")
        p.fang("Feel" + t, k, frame(k - tip, (0, 1, 0)), .95, .23, tones=("armour", "armour", "orange", "orange"), lean=0, bend=8)
    # the loom: one web that hangs between them, eight threads and three rings that sag
    o, wide = A(0, -2.44, 5.62), .052

    def thread(a, z, w, y):
        a, z = (o + (q[0], y, q[1]) for q in (a, z))
        p.cuboid("LoomGlow", a, along(a, z, (0, 1, 0)), (-.05, -w, -w), (.05, np.linalg.norm(z - a) + w, w), "deep", LIGHT)
    ends = A([(2.0, 0), (2.06, 1.36), (0, 1.40), (-2.06, 1.36), (-2.0, 0), (-1.86, -1.10), (0, -1.24), (1.86, -1.10)])
    for i in range(8):                                      # each lies a little before or behind its neighbours: no two faces in one plane
        thread((0, 0), ends[i], wide * 1.3, .024 * (i % 4) - .036)
        for j, u in enumerate((.40, .67, .94)):
            a, z = ends[i] * u, ends[(i + 1) % 8] * u
            thread(a, (a + z) * .42, wide, .06), thread((a + z) * .42, z, wide, -.06)
    # the pale face
    b = p.block("Head", (0, -2.55, 3.20), None, .09)
    b.box((-.80, .80), (-.35, .7), (-.6, .7), 0, "face").box((-.70, .70), (-.65, 0), (-.7, .6), 0, "face").box((-.40, .40), (-.75, 0), (-.7, .3), 0, "face")
    p.eye(b, (.62, -3.04, 3.16), (1, -1.35, .04), .90, (239, 190, 47), slant=14, brow=3.2, beam=2, tones=("face", "brow", "face*1.1"))
    q = p.block("Head", (0, -2.86, 3.86), turn(x=34), .10)   # its two small eyes on the slope of its brow
    q.box((-.60, .60), (-.30, .8), (-.4, .1), 0, "face")
    for e in (1, -1):
        p.cuboid("Head", q.at((e * .42, .02, .1)), q.R, (-.13, -.13, -.1), (.13, .13, .04), "dark")
        p.cuboid("HeadGlow", q.at((e * .42, .02, .1)), q.R, (-.08, -.08, -.1), (.08, .08, .075), "deep", LIGHT)
    j = p.block("Jaw", p.hinge["Jaw"], turn(x=8), .09)
    j.box((.045, .54), (-.45, .36), (-.72, .18), 0, "armour", both=True).box((.09, .45), (-.54, 0), (-.54, .09), 0, "armour*1.15", both=True)
    for e in (1, -1):
        p.fang("Jaw", j.at((e * .30, -.10, -.62)), turn(x=8) @ turn(y=-6 * e), .95, (.30, .34), lean=14, bend=14)
    p.speck("Crown", (0, -2.3, 3.2)), p.speck("CrownGlow", (0, -2.3, 3.2)), p.speck("Spools", (0, -1.0, 3.4))
    return p


if __name__ == "__main__":
    build().save()
