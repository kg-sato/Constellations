"""SnowLeopard, version B "all blocks": a long low cat of the high snow with wings of ice. A small flat face with a dark nose, the shoulder blades above the back, broad soft paws; a tail as
thick as a leg and as long as the body, one closed piece with dark bands, that curls over its back. Rosettes lie in the coat, dark with a grey heart. Each wing is a short strong arm with
five long blades of ice in one row and three short ones over their roots. Finely cut are only its things: the plates of frost on shoulders and shins, the chain with the violet stone,
the band on its tail.
    python tools/art/turn.py tools/art/beasts_form/B/SnowLeopard.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "SnowLeopard", "slit", 1.0, 1.0, 2.5
FACE = 4.4
CLOSE = [("ShinFL", 3.4, 14, 50), ("Body", 6.0, 14, 145), ("WingL", 6.0, 6, 20), ("Tail", 5.0, 12, 60)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (-10, 0, 22), "Jaw": (-10, 0, 0), "Tail": (0, 0, 14), "WingL": (0, -22, 0), "WingR": (0, 22, 0)}
SHADE = .75
SNOW = K.fur((242, 242, 252), (216, 216, 240), (164, 162, 212), (110, 108, 172))
LIGHT, COAT, LOW = SNOW(.50), SNOW(.12), SNOW(-.24)
INK, SLATE = ((92, 86, 146), (66, 60, 112), (42, 38, 78)), ((156, 150, 200), (128, 122, 176), (90, 84, 136))
ICE = [((60, 118, 220), (38, 90, 196), (22, 60, 150)), ((92, 158, 240), (62, 128, 224), (36, 90, 180)), ((158, 214, 252), (122, 188, 246), (78, 142, 212)), ((240, 250, 255), (212, 238, 254), (154, 200, 238))]
PIT = ((34, 28, 66), (26, 20, 52), (18, 14, 38))
VIOLET = ((140, 104, 255),) * 3
FROST, SILVER = ((54, 104, 204), (126, 192, 246), (232, 246, 255)), ((112, 124, 168), (204, 214, 240), (255, 255, 255))
T = dict(light=LIGHT, coat=COAT, nose=INK, pit=PIT, gum=((158, 52, 108), (126, 38, 88), (86, 26, 62)), tongue=((250, 124, 170), (230, 94, 146), (180, 62, 112)), tooth=((255, 255, 255), (248, 248, 255), (206, 206, 226)))
LEG = 1.04
LEGS = {"FL": ((.80, -1.40, 2.45), (.98, -1.62, 1.35), (1.0, -2.10, .70), (1.02, -2.45)), "FR": ((-.80, -1.40, 2.45), (-1.02, -.62, 1.42), (-1.02, -.98, .66), (-1.04, -1.20)),
        "HL": ((.72, 1.75, 2.55), (.94, 1.15, 1.45), (.92, 2.10, .88), (.94, 1.85)), "HR": ((-.72, 1.75, 2.55), (-.96, 1.52, 1.42), (-.94, 2.62, .92), (-.96, 2.42))}
TAIL = F.curve([(0, 2.35, 2.75), (.10, 3.25, 2.35), (.45, 4.20, 2.05), (.95, 5.00, 2.55), (1.12, 5.20, 3.75), (.85, 4.75, 4.85), (.45, 4.20, 5.45)], 17)
ROOT, WRIST = A((.62, -.85, 3.15)), A((1.55, -.70, 4.35))   # the joints of the wing, as the carved one has them


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Floes")):              # the splinters that float over its back stay
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.80, 3.08), 1.28, (0, -.34, -.20), 22, (.405, -.68, .215), (.52, -.85, .08), INK[1], (4, 0, 0), wide=.285, high=.15)


def spot(clay, part, y, z, s, r, seed):
    """a rosette of the coat: a dark broken plate with a grey heart"""
    U.wound(clay, part, clay.hit(part, (0, y, z), (s, 0, 0)) - (.02 * s, 0, 0), (s, 0, .08), r * .84, seed, INK, SLATE, heart="", high=.42, step=.42)


def head(b, clay):
    h, j = b.head, b.jaw
    U.face(h, j, T, "cat", w=.98, high=.90, long=1.05)
    U.eyes(h, COAT, INK, INK, PIT, s=.76, slant=-17)
    U.brow(h, LIGHT, ((.04, -.92, .25), (.20, -.80, .36), (.45, -.54, .490), (.67, -.18, .55)), .130, .085)
    for x, y, z, r in ((.0, -.30, .525, .075), (.125, -.10, .572, .065), (.245, .12, .565, .070)):                 # dark marks on its crown
        for s in (1, -1)[:2 if x else 1]:
            clay.form("Head", [[h.at((x * s + a * r * q, y + c * r * q, z + e)) for a, c in ((0, -1.3), (1, 0), (0, 1.3), (-1, 0))] for q, e in ((1, -.05), (1, .018), (.7, .030))], INK)
    for i, (z, long) in enumerate(((.10, .60), (-.12, .78), (-.30, .62))):                                       # a ruff of snow behind the cheeks
        a = A((.50 - .03 * i, -.04 + .04 * i, z))
        h.lock([a, a + A((.26, .34, .0)) * long, a + A((.36, .78, -.06)) * long, a + A((.36, 1.12, -.14)) * long], (1, -.3, .1), .16, .10, (COAT, LIGHT, LIGHT), slim=(1, .84, .42), twin=True)
    U.ear_round(h, ("EarL", "EarR"), (.44, .10, .42), (.74, .30, .84), (.30, -.86, .42), (COAT, INK, LIGHT), w=.18)


def body(clay):
    top = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    U.trunk(clay, ((-1.86, 2.36, .82, .74, .32, 0, top), (-1.26, 2.28, .97, .86, .35, 0, top), (-.60, 2.18, .95, .79, .35, 0, top), (.08, 2.15, .88, .69, .35, 4, top), (.76, 2.24, .81, .64, .35, 8, top),
                   (1.42, 2.44, .81, .65, .33, 8, top), (2.02, 2.62, .87, .71, .31, 2, top), (2.44, 2.64, .64, .56, .17, -8, top)))
    U.tail(clay, "Body", [(0, -1.60, 2.60), (0, -2.10, 2.78), (0, -2.52, 2.94), (0, -2.84, 3.04)], (.76, .70, .60), COAT)
    U.muscle(clay, "Body", [(.46, -1.86, 2.76), (.58, -1.36, 3.10), (.60, -.76, 2.98), (.52, -.10, 2.66)], .34, .24, (.6, 0, 1), LIGHT)            # the shoulder blades
    U.muscle(clay, "Body", [(.54, 1.10, 2.82), (.66, 1.70, 3.04), (.58, 2.18, 2.94), (.36, 2.48, 2.72)], .36, .22, (.6, .1, 1), LIGHT)
    clay.strands("Body", (0, -1.86, 2.30), .72, .56, (112, 140, 180, 220, 248), 1.10, .29, ((COAT, LIGHT, LIGHT),), back=(0, .30, -1), curl=((.18, 0, .40), (.02, 0, .34), (-.14, 0, .26)), thick=.07)
    # ---- the tail: one closed piece with dark bands, its end dark
    r = np.interp(np.arange(18), (0, 4, 10, 14, 17), (.28, .33, .46, .42, .20))
    clay.tube("Tail", TAIL, [(q, q) for q in r], (1, 0, 0), [INK if i in (4, 7, 10, 13) or i > 14 else COAT for i in range(17)], cut=.42)
    # ---- ice that grows out of its neck between the wings
    for x, y, z, way, long, w in ((0, -.96, 3.02, (0, .45, 1), .86, .15), (.24, -.70, 2.96, (.35, .60, 1), .66, .12), (-.24, -.78, 2.96, (-.35, .55, 1), .72, .12), (0, -.46, 2.86, (0, .85, .8), .62, .12)):
        U.shard(clay, "Body", (x, y, z), way, long, w, ICE[1:], foot=1.0)


def wings(clay):
    """a short strong arm, five long blades of ice, three short ones over their roots"""
    face = A((.45, -.62, .55))
    clay.tube("WingL", [ROOT - (.16, 0, .22), ROOT * .5 + WRIST * .5 + (.12, .10, 0), WRIST, WRIST + (.16, -.10, .30)], [(.30, .30), (.29, .27), (.27, .25), (.10, .10)], (0, -1, .3), [ICE[0], ICE[1], ICE[2]], twin=True)
    ends = (((3.15, .55, 6.55), .36), ((3.85, 1.50, 5.65), .39), ((3.80, 2.35, 4.75), .37), ((3.25, 2.75, 3.95), .33), ((2.40, 2.75, 3.35), .29))
    for i, (e, w) in enumerate(ends):
        o, e = WRIST * (1 - .19 * i) + ROOT * .19 * i + (0, .05, -.03), A(e)
        d, lift = e - o, A((.26, -.18, .30 - .05 * i)) - face * .035 * i
        clay.tube("WingL", [o - d * .05, o + d * .30 + lift * .72, o + d * .66 + lift * .80, o + d * .88 + lift * .34, e], [(w * .34, .07), (w * .92, .10), (w, .085), (w * .66, .06), (.03, .02)], face, [ICE[0], ICE[1], ICE[2], ICE[3]], twin=True, n=4)
    for i, (t, long, w) in enumerate(((.06, 1.10, .25), (.36, 1.25, .26), (.66, 1.10, .25))):
        o = WRIST * (1 - t) + ROOT * t + face * .16
        d = X.unit(A(ends[min(i * 2, 4)][0]) - o) * long
        clay.tube("WingL", [o - d * .10, o + d * .40 + face * .07, o + d * .78 + face * .05, o + d], [(w * .34, .06), (w, .09), (w * .74, .07), (.03, .02)], face, [ICE[1], ICE[2], ICE[3]], twin=True, n=4)
    for way, long, w in (((.10, -.60, .80), .74, .13), ((.55, -.45, .60), .52, .10), ((-.35, -.40, .75), .50, .10)):
        for s in (1, -1):
            U.shard(clay, "WingL" if s > 0 else "WingR", (WRIST + (0, -.06, .02)) * (s, 1, 1), A(way) * (s, 1, 1), long, w, ICE[1:], foot=1.0)


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b, clay)
    body(clay)
    wings(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, COAT, (COAT, LIGHT)), LEG, ICE[2], None, hind=1.08, toes=(-.35, -.117, .117, .35), w=.110, wide=.46, long=1.04, high=1.08, hook=1.8)
    if getattr(K, "VOXEL", 0):                              # in the look of the game _fix_cats.py paints the rosettes: they had become black blocks
        return
    for s in (1, -1):
        for i, (y, z, r) in enumerate(((-.40, 2.28, .20), (-.08, 1.94, .15), (.06, 2.50, .17), (.32, 2.18, .20), (.62, 2.52, .15), (.72, 2.12, .15), (.98, 2.44, .13))):
            spot(clay, "Body", y, z, s, r, i + 2 + (s > 0))
    for tag, places in (("HL", ((1.62, 2.74, .20), (1.92, 2.30, .17), (1.36, 2.20, .15))), ("HR", ((1.62, 2.74, .20), (1.98, 2.32, .17), (1.52, 2.14, .15)))):
        for i, (y, z, r) in enumerate(places):
            spot(clay, "Leg" + tag, y, z, 1 if tag[1] == "L" else -1, r, i + 4)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    h = b.head
    U.spark(b, h)
    b.solid("HeadGlow", [F.gem(h.at((0, -.56, .47)), h.R @ A((0, -.60, .82)), 4, .20, .07, .09)], VIOLET[0])     # the star on its brow
    for s, side in ((1, "L"), (-1, "R")):                   # a violet star on two blades of each wing
        for e, o in (((3.15, .55, 6.55), 0), ((3.80, 2.35, 4.75), 2)):
            p, out = (WRIST * (1 - .19 * o) + ROOT * .19 * o) * .40 + A(e) * .60 + (.22, -.16, .26), A((.45 * s, -.62, .55))
            U.star(b, clay, "Wing" + side + "Glow", clay.hit("Wing" + side, p * (s, 1, 1), out), out, .23, VIOLET[0])
    X.LEAN[0] = 2
    for tag in ("FL", "FR"):                                # plates of frost on shoulders and shins
        s, (hip, k, w, _) = 1 if tag == "FL" else -1, LEGS[tag]
        p = max((clay.hit("Leg" + tag, (0, hip[1] + .04 + e, z), (s, 0, 0)) for e in (-.2, 0, .2) for z in (2.2, 2.6)), key=lambda q: q[0] * s)
        put("Leg" + tag, X.lames((p[0] - .01 * s, hip[1] + .02, 2.86), (s, -.05, .12), (0, 0, -1), .46, .54, 3, FROST, .08))
        k, w = A(k), A(w)
        d = X.unit(w - k)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        if not getattr(K, "VOXEL", 0):                      # there they sink into the knees
            put("Shin" + tag, X.lames(k + d * .02 + n * (.30 * LEG), n, d, .27, .42, 2, FROST, .07))
    way = [clay.hit("Body", (x, 0, z), (0, -1, 0)) + (0, -.06, 0) for x, z in ((-.70, 2.78), (-.40, 2.46), (0, 2.28), (.40, 2.46), (.70, 2.78))]
    put("Body", X.chain(way, .36, .25, .05, "silver"), *[X.stud(way[i], (.7 * (1 if i else -1), -1, .2), .15, "silver", 8) for i in (0, -1)])
    X.LEAN[0] = 0
    set_, stone = X.jewel(way[2] + (0, -.10, -.20), (0, -1, 0), .22, (206, 150, 255), "silver", 8, long=1.25)
    put("Body", set_)
    put("BodyGlow", stone)
    a, z = A(TAIL[5]), A(TAIL[6])                           # the band of silver on its tail
    put("Tail", K.sleeve(a * .7 + z * .3, a * .3 + z * .7, (1, 0, 0), .37, .37, [SILVER[0], SILVER[1], SILVER[2], SILVER[1], SILVER[0]], ((0, -.10), (0, .05), (.5, .10), (1, .05), (1, -.10)), cut=.42))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
