"""SabreCub, version B "all blocks": the sabre-toothed cat of the ice age, all its weight in the shoulders: a hump higher than its head, a back that falls to low strong haunches, paws like
shovels. A short broad face with two sabres of amber as long as the head, a cream ruff that hangs from the jaw, a dark crest from brow to back. Sand-coloured coat with broad stripes
that end in points, three scars of light on shoulder and haunch. Finely cut are only its things: the rings on the sabres, the necklace of claws, the broken spear, the leather cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/SabreCub.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SabreCub", "slit", 1.0, 1.0, 3.6, .14
FACE = 6.2
CLOSE = [("ShinFL", 4.6, 14, 50), ("Body", 7.4, 14, 145), ("Head", 6.2, 6, 90)]
POSE = {"LegFL": (26, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-24, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (22, 0, 0), "Head": (8, 0, 18), "Jaw": (-18, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
FUR = K.fur((255, 222, 160), (236, 180, 106), (176, 114, 74), (108, 64, 52))
LIGHT, COAT, LOW = FUR(.45), FUR(.06), FUR(-.26)
UMBER = ((138, 84, 58), (108, 62, 44), (70, 40, 34))
CREAM = [((255, 248, 232), (248, 236, 214), (208, 186, 164)), ((244, 222, 188), (232, 204, 164), (184, 150, 120))]
CREST = [((112, 66, 50), (86, 48, 40), (56, 30, 30)), ((176, 108, 66), (146, 84, 52), (98, 54, 40)), ((236, 172, 102), (214, 146, 80), (156, 98, 60))]
AMBER = [((232, 128, 40), (200, 96, 22), (138, 58, 14)), ((255, 178, 66), (244, 148, 34), (190, 98, 18)), ((255, 238, 170), (255, 216, 116), (224, 158, 60))]
NOSE, PIT = ((112, 66, 72), (84, 46, 54), (54, 28, 36)), ((44, 26, 36), (32, 18, 28), (22, 12, 20))
CLAW = ((150, 120, 114), (112, 84, 82), (72, 50, 54))
GLOW = ((64, 224, 200),) * 3
GOLD, LEATHER, BONE = ((168, 98, 26), (246, 178, 48), (255, 226, 126)), ((62, 38, 40), (112, 66, 52), (170, 112, 80)), (250, 236, 206)
BRONZE = ((110, 58, 30), (190, 112, 52), (240, 176, 96))
T = dict(light=CREAM[0], coat=COAT, jaw=CREAM[1], nose=NOSE, pit=PIT, gum=((166, 48, 80), (134, 34, 64), (92, 22, 44)), tongue=((255, 130, 154), (240, 98, 128), (190, 64, 96)), tooth=((255, 253, 244), (250, 245, 230), (212, 202, 190)))
LEG = 1.50
LEGS = {"FL": ((1.12, -1.55, 3.80), (1.46, -1.30, 2.25), (1.42, -2.00, 1.05), (1.44, -2.60)), "FR": ((-1.12, -1.40, 3.75), (-1.46, -.86, 2.25), (-1.42, -1.35, 1.05), (-1.44, -1.80)),
        "HL": ((.84, 2.05, 3.30), (1.16, 1.35, 1.95), (1.08, 2.62, 1.22), (1.12, 2.36)), "HR": ((-.84, 2.05, 3.30), (-1.16, 1.70, 1.95), (-1.08, 3.10, 1.22), (-1.12, 2.86))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Star")):               # the splinters of amber that circle over it stay
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.95, 4.95), 1.86, (0, -.28, -.20), 38, (.41, -.68, .25), (.50, -.86, .10), PIT[1], (6, 0, 0), wide=.27, high=.145)


def stripe(clay, part, places, s, w, tone=UMBER):
    """a stripe of the coat that ends in a point: it lies on the skin of the L or R side"""
    U.follow(clay, part, [clay.hit(part, (0, y, z), (s, 0, 0)) for y, z in places], (s, 0, .10), w, tone, ends=(.75, .12), thick=.045, n=8)


def head(b, clay):
    h, j = b.head, b.jaw
    U.face(h, j, T, "cat", w=1.10, high=1.0, long=1.23, fangs=False, teeth=3)
    U.eyes(h, COAT, UMBER, NOSE, PIT, s=.72)
    U.gleam(h, GLOW, .30)
    U.brow(h, LIGHT, ((.04, -1.00, .27), (.22, -.86, .42), (.48, -.58, .555), (.72, -.20, .63)), .140, .095)
    # the sabres, and the short fangs below
    h.tube([(.205, -1.19, -.10), (.232, -1.325, -.42), (.236, -1.340, -.78), (.222, -1.240, -1.16), (.200, -1.06, -1.46)], [(.125, .125), (.122, .120), (.100, .098), (.066, .064), (.016, .016)], (0, -1, .2), [AMBER[0], AMBER[1], AMBER[1], AMBER[2]],
           twin=True, part="HeadFace")
    j.lock([(.130, -1.06, -.24), (.140, -1.10, -.10), (.146, -1.11, .02), (.145, -1.08, .12)], (0, -1, 0), .066, .066, (T["tooth"],), slim=(1, .66, .30), twin=True, part="JawFace")
    for i, z in enumerate((.02, -.14)):                     # stripes of the cheek, whiskers of dark quill
        U.stroke(h, [(.505, -.70 + .05 * i, z - .03), (.655, -.42, z), (.765, -.08, z + .02)], .050, (1, -.45, .10), UMBER, True, ends=(.25, 1))
        a = A((.30, -1.10, -.05 - .06 * i))
        h.tube([a, a + (.34, .02, .02 - .06 * i), a + (.72, .22, .02 - .15 * i)], [(.016, .016), (.013, .013), (.005, .005)], (0, 0, 1), UMBER, twin=True, n=4)
    U.stroke(h, [(0, -.70, .395), (0, -.34, .580), (0, .06, .645)], .085, (0, -.3, 1), UMBER, ends=(.3, 1))
    for x in (.36, .50):                                    # an old scar over its left eye
        U.stroke(h, [(x + .03, -.34, .62), (x, -.56, .62), (x - .03, -.76, .60)], .026, (.10, -.45, 1), CREAM[0], ends=(.5, .5))
    ears = ("EarL", "EarR")
    U.ear_round(h, ears, (.52, .10, .46), (.86, .14, .98), (.30, -1, .10), (COAT, ((186, 104, 100), (150, 74, 74), (104, 48, 52)), CREAM[1]), w=.19)
    # ---- the ruff hangs from cheek and jaw, a crest stands between the ears; neck and hair turn with the head
    P = h.at((0, .30, -.10))
    clay.tube("Head", [h.at((0, -.02, .02)), h.at((0, .34, -.06)), h.at((0, .66, -.16))], [(1.02, 1.02), (1.12, 1.12), (1.02, 1.02)], (0, 0, 1), COAT)
    clay.strands("Head", P + (0, -.16, .04), 1.02, 1.08, [*range(74, 287, 26)], 1.85, .34, ((CREAM[1], CREAM[0], CREAM[0]), (CREAM[1], CREAM[1], CREAM[0])), back=(0, .62, -.62), curl=((.66, .04, .42), (.18, .10, .34), (-.10, .10, .26)), thick=.10)
    clay.strands("Head", P + (0, .06, .14), .98, 1.06, (-64, -38, -13, 13, 38, 64), 1.75, .36, ((CREST[0], CREST[1], CREST[2]), (CREST[0], CREST[1], CREST[1])), back=(0, 1, .14), curl=((.72, -.06, .42), (.26, .06, .34), (.02, .18, .26)), thick=.10)
    for x, long in ((0, 1.05), (.24, .80), (-.24, .80)):    # a beard that hangs from the chin
        a = j.at((x / 1.86, -1.00, -.40))
        clay.lock("Jaw", [a, a + (x * .10, -.02, -long * .40), a + (x * .12, .02, -long * .76), a + (x * .08, .10, -long)], (0, -1, 0), .20, .12, (CREAM[1], CREAM[0], CREAM[0]))


def body(clay):
    top = (LIGHT, COAT, COAT, COAT, LOW, CREAM[1])
    U.trunk(clay, ((-2.02, 4.22, 1.18, 1.12, .34, 0, top), (-1.38, 4.08, 1.38, 1.28, .37, -4, top), (-.66, 3.86, 1.36, 1.24, .37, -9, top), (.06, 3.66, 1.18, 1.04, .37, -10, top), (.76, 3.52, 1.02, .88, .36, -6, top),
                   (1.44, 3.44, .96, .82, .35, -2, top), (2.12, 3.40, .97, .84, .34, 0, top), (2.72, 3.30, .74, .66, .24, -10, top)))
    clay.tube("Body", [(0, -2.20, 4.92), (0, -1.60, 5.22), (0, -.90, 5.18), (0, -.20, 4.72), (0, .40, 4.40)], [(.44, .26), (.74, .40), (.76, .42), (.54, .30), (.24, .14)], (0, 0, 1), COAT)      # the hump
    U.muscle(clay, "Body", [(.86, -2.10, 4.40), (1.12, -1.50, 4.66), (1.08, -.76, 4.46), (.92, -.02, 4.10)], .50, .28, (.7, 0, 1), LIGHT)
    U.muscle(clay, "Body", [(.74, 1.20, 3.82), (.84, 1.90, 3.96), (.72, 2.50, 3.76), (.46, 2.92, 3.36)], .42, .24, (.6, .1, 1), LIGHT)
    for s in (1, -1):                                       # broad stripes down the flank
        for y, z0, z1, w in () if getattr(K, "VOXEL", 0) else ((-.36, 4.30, 3.06, .15), (1.02, 4.00, 2.98, .15), (1.44, 3.92, 3.20, .13)):
            stripe(clay, "Body", [(y + .06 * i, z0 + (z1 - z0) * i / 3) for i in range(4)], s, w)
    # the crest runs on over the hump, the breast hangs full of cream-coloured hair
    for y, z, long, n in () if getattr(K, "VOXEL", 0) else ((.46, 4.36, 1.35, 3), (-.22, 4.74, 1.60, 4), (-.94, 5.20, 1.75, 4)):
        clay.strands("Body", (0, y, z - .36), .52, .40, np.linspace(-66, 66, n), long, .33, ((CREST[0], CREST[1], CREST[2]), (CREST[0], CREST[1], CREST[1])), curl=((.60, -.02, .42), (.18, .16, .34), (-.02, .24, .26)), thick=.10)
    if not getattr(K, "VOXEL", 0):
        clay.strands("Body", (0, -2.02, 3.72), .92, .62, (112, 138, 166, 194, 222, 248), 1.60, .36, ((CREAM[1], CREAM[0], CREAM[0]),), back=(0, .18, -1), curl=((.20, 0, .40), (.02, 0, .34), (-.14, 0, .26)), thick=.09)
    line = [A(q, float) for q in ((0, 2.70, 3.45), (0, 3.36, 3.58), (.08, 3.92, 4.04), (.14, 4.16, 4.60))]
    clay.tube("Tail", line, [(.26, .24), (.32, .30), (.36, .34), (.16, .15)], (1, 0, 0), [CREST[1], CREST[1], CREST[0]])
    for i, r, long, tones in ((0, .26, 1.12, (CREST[1], CREST[1], CREST[2])), (1, .32, 1.12, (CREST[0], CREST[1], CREST[2]))):
        clay.strands("Tail", line[i], r, r, np.arange(6) * 60 + 30 * i, long, .26, (tones,), back=line[i + 1] - line[i], curl=((.46, -.06, .40), (.10, -.14, .34), (-.10, -.20, .26)), thick=.075)
    # amber that has grown out of its back
    for s, y, k, seed in () if getattr(K, "VOXEL", 0) else ((1, -.55, 1.30, 3), (-1, -1.05, 1.60, 5), (1, 1.95, .92, 8)):
        o = X.unit((np.sin(np.radians(34)) * s, 0, np.cos(np.radians(34))))
        p, dice = clay.hit("Body", (0, y, 3.9), o), np.random.default_rng(seed)
        for i, (a, long) in enumerate(((0, 1.0), (72, .66), (150, .56), (215, .72), (290, .50))):
            side = A((np.cos(np.radians(a)), np.sin(np.radians(a)), 0)) * (0 if i == 0 else 1)
            U.crystal(clay, "Body", p - o * .06 + side * .17 * k, o + A((0, .40, .30)) + side * .62, k * long * dice.uniform(.92, 1.05), .17 * k * (.78 + .22 * long), AMBER)


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b, clay)
    body(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, COAT, (COAT, CREAM[0])), LEG, CLAW, None, hind=1.32, **(dict(toes=(-.60, -.20, .20, .60), w=.185, wide=.78, long=1.30, high=1.28, hook=2.5) if getattr(K, "VOXEL", 0) else dict(toes=(-.80, -.267, .267, .80), w=.245, wide=1.02, long=1.50, high=1.44, hook=2.8)),
           back=dict(xs=(-.42, -.14, .14, .42), w=.130, wide=.53, long=1.14, high=1.12, hook=2.1))
    for tag, (h, k, *_) in LEGS.items():
        s, h, k = 1 if tag[1] == "L" else -1, A(h), A(k)
        for t, w in () if getattr(K, "VOXEL", 0) else ((.18, .13), (.50, .12), (.82, .10)):       # in the look of the game _fix_cats.py paints the stripes: they had become brown squares
            m = h * (1 - t) + k * t
            stripe(clay, "Leg" + tag, [(m[1] + .52, m[2] + .16), (m[1] + .18, m[2] + .04), (m[1] - .22, m[2] - .08)], s, w)
    for s in (1, -1):                                       # three scars of light on the open flank, slanting back, the middle one longest
        for i in () if getattr(K, "VOXEL", 0) else (-1, 0, 1):
            y, long = .32 + .25 * i, .74 if i else .98
            q = [clay.hit("Body", (0, y - .14, 3.66 + long / 2), (s, 0, 0)), clay.hit("Body", (0, y + .14, 3.66 - long / 2), (s, 0, 0))]
            if U.follow(clay, "Body", q, (s, 0, .10), .085, UMBER, ends=(.30, .30), thick=.045, free=True):
                U.follow(clay, "Body", q, (s, 0, .10), .046, GLOW, "BodyGlow", ends=(.25, .25), thick=.045, lift=.024)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    h = b.head
    U.spark(b, h)
    for x in (1, -1):                                       # a ring of gold on each sabre
        a, z = A((.222 * x, -1.275, -.27)), A((.231 * x, -1.315, -.37))
        put("HeadFace", h.seat(K.sleeve(a, z, (0, -1, .2), .124, .122, [GOLD[0], GOLD[1], GOLD[2], GOLD[1], GOLD[0]], ((0, -.03), (0, .016), (.5, .040), (1, .016), (1, -.03)))))
    o, way = clay.hit("Body", (0, -1.75, 4.2), X.unit((np.sin(np.radians(52)), 0, np.cos(np.radians(52))))), X.unit((-.50, -.50, -.85))
    put("Body", G.spear(o, way, 2.6, wrap=(40, 130, 130), deep=.3))
    # ---- a thong round its neck with claws and two pieces of amber
    ring = lambda a: h.at((np.sin(a) * .70, -.02 - .10 * abs(np.cos(a)), -.12 - np.cos(a) * .60))                # noqa: E731
    row = [ring(np.radians(a)) for a in (-96, -64, -32, 0, 32, 64, 96)]
    put("Head", X.rings([X.square(p + (0, -.10, 0), X.unit(np.cross(X.unit(row[min(i + 1, 6)] - row[max(i - 1, 0)]), (0, 1.0, 0))), A((0, 1.0, 0)), .07, .08, .03) for i, p in enumerate(row)], [LEATHER[1]]))
    for i, r in ((1, 1.0), (2, .8), (4, .8), (5, 1.0)):
        p = row[i] + (0, -.22, -.02)
        put("Head", X.link(p, (0, 0, 1), (0, -1, 0), .22, .20, .038, "gold"), X.claw([p + (0, 0, -.06), p + (0, -.05, -.38 * r), p + (.02, .08, -.72 * r)], .115, BONE if r == 1 else AMBER[1][1]))
    for tag in ("FL", "FR"):                                # leather cuffs with a buckle, a claw and a piece of amber hang from them
        c, d = U.band(b, tag, LEGS[tag], .60, .24, LEG, U.rims(BRONZE, (LEATHER[2], LEATHER[1], LEATHER[0])), U.RIMS)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        U.buckle(b, "Shin" + tag, c + n * (.29 * LEG + .06), n, -d, .19, BRONZE)
        for x, r in ((-.27, .8), (.27, 1.0)):
            p = c + n * (.29 * LEG + .10) + d * .22 + (x, 0, 0)
            put("Shin" + tag, X.link(p, (0, 0, 1), (0, -1, 0), .20, .18, .035, "bronze"), X.claw([p + (0, 0, -.06), p + (0, -.04, -.28 * r), p + (.02, .06, -.52 * r)], .085, BONE if r < 1 else AMBER[1][1]))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
