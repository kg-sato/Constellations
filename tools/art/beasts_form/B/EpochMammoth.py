"""EpochMammoth, version B "all blocks": the war mammoth that carries time itself. A coat as dark as night with golden tips, a hump under an hourglass as tall as a house, one foot raised to
trample, the trunk rolled to a spiral, four tusks of gold. It has the head of the family, lower and broader than that of the FrostMammoth, behind a mask with three blades. Finely cut are
only its things: hourglass, hour rings, banners, cloth, mask, plates, cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/EpochMammoth.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "EpochMammoth", "slit", 1.0, 1.0, 4.0, .10
FACE = 6.8
CLOSE = [("ShinFL", 5.0, 10, 40), ("Body", 8.6, 8, 90), ("Body", 8.0, 14, 160), ("Trunk2", 5.4, 8, 70)]
POSE = {"LegFL": (18, 0, 0), "LegFR": (-18, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (20, 0, 0), "Head": (8, 0, 14), "Trunk": (8, 0, 0), "Trunk2": (10, 0, 0), "Trunk3": (10, 0, 0), "Jaw": (14, 0, 0),
        "Tail": (0, 0, 20), "EarL": (0, 0, -16), "EarR": (0, 0, 16)}
SHADE = .75
SKIN = K.fur((150, 128, 172), (92, 76, 110), (56, 46, 72), (34, 27, 46))
TOP, HIDE, LOW, NIGHT = SKIN(.34), SKIN(), SKIN(-.40), SKIN(-.80)
WOOL = K.fur((112, 92, 122), (68, 56, 84), (46, 37, 60), (28, 22, 40))
SOFT, MIDDAY, DUSK = WOOL(.20), WOOL(0), WOOL(-.36)
AMBER = ((248, 196, 104), (222, 160, 76), (150, 100, 62))       # the golden tips of the coat
WOOLLY, TIPPED = ((DUSK, MIDDAY, SOFT), (MIDDAY, SOFT, SOFT)), ((DUSK, MIDDAY, AMBER), (MIDDAY, SOFT, AMBER))      # only the lowest locks have golden tips
RUST = ((112, 94, 132), (90, 74, 108), (60, 50, 76))
LILAC = ((146, 104, 140), (120, 82, 118), (84, 56, 86))
GOLD = [H.three(c) for c in ((186, 112, 34), (232, 164, 48), (250, 200, 76), (255, 230, 140), (255, 248, 206))]
PIT = ((16, 12, 26), (13, 10, 22), (9, 7, 16))
LIGHT, TEAL = (64, 224, 200), ((16, 40, 56), (28, 86, 100), (92, 190, 186))
METAL = ((168, 98, 26), (246, 178, 48), (255, 226, 126))
P, HEAD_K = A((0, -2.65, 5.15)), 1.72
SIGHT, EYES = X.unit((.60, -.79, .06)), A((.53, -.63, .11))
LEGS = {"FL": ((1.12, -1.55, 3.30), (1.40, -2.45, 2.55), (1.42, -2.72), .68, 1.05), "FR": ((-1.12, -1.40, 3.20), (-1.26, -1.20, 1.85), (-1.28, -1.20), .68, 0),
        "HL": ((.98, 1.95, 3.0), (1.08, 1.70, 1.75), (1.10, 2.05), .62, 0), "HR": ((-.98, 1.95, 3.0), (-1.08, 1.50, 1.75), (-1.10, 1.55), .62, 0)}
HEAD = dict(skull=[(.52, -.28, .56, .46, .30, .12), (.28, -.46, .86, .60, .40, .17), (-.06, -.50, .98, .64, .42, .19), (-.34, -.48, .88, .61, .38, .17), (-.60, -.40, .56, .49, .33, .13), (-.82, -.32, .26, .39, .29, .11),
                   (-.96, -.28, .12, .36, .28, .10)], cheek=H.MAMMOTH["cheek"], jaw=H.MAMMOTH["jaw"])
COAT = [[(0, -2.45, 3.60), (1.05, -2.05, 3.42), (1.74, -.9, 3.34), (1.80, .45, 3.24), (1.56, 1.8, 3.16), (.90, 2.85, 3.16), (0, 3.10, 3.18)],
        [(0, -2.35, 4.40), (1.05, -2.00, 4.30), (1.70, -1.0, 4.20), (1.74, .2, 4.05), (1.54, 1.5, 3.85), (1.0, 2.50, 3.65), (0, 2.90, 3.70)],
        [(.62, -2.02, 5.25), (1.15, -1.40, 5.30), (1.20, -.6, 5.15)]]
SHINE = lambda m, c: c[0] > 1.45 * c[2] or c[2] > 1.30 * c[0] or min(c) > 120                                    # noqa: E731   gold, teal and light: its things, not its hair


def prepare(b, clay):
    keep = {n: SHINE for n in ("Body", "BodyGlow", "Head", "HeadGlow", "EarL", "EarR", "GlowShinFL", "GlowShinFR")}
    for tag, q in LEGS.items():                             # greaves and rings stay on the legs, the carved nails do not
        keep["Shin" + tag] = lambda m, c, z=q[4] + .5: SHINE(m, c) and m[2] > z
    H.clear(b, keep=keep,
            whole=("Glass", "GlassGlow", "Halo", "HaloGlow", "Halo2", "Halo2Glow", "Crown", "BannerL", "BannerLGlow", "BannerR", "BannerRGlow"))
    b.head = K.Frame(clay, "Head", P, (8, 0, 0), k=HEAD_K)
    b.line = F.curve([b.head.at(q) for q in ((0, -.74, -.05), (0, -1.12, -.62), (0, -1.26, -1.22), (0, -1.62, -1.66), (0, -2.12, -1.56), (0, -2.26, -1.10), (0, -1.96, -.86), (0, -1.74, -1.08))], 14)
    b.thick = np.linspace(.66, .20, 15)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .43, .24, LOW[1])


def head(b, clay):
    f = b.head
    H.elephant(clay, f, EYES, SIGHT, (TOP, HIDE, LILAC), PIT, s=1.14, rows=HEAD)
    clay.tube("Body", [f.at(p) for p in ((0, 1.05, -.14), (0, .45, -.10), (0, .10, -.06))], [(1.12, 1.22), (1.06, 1.18), (.84, .92)], (0, 0, 1), DUSK)       # the neck
    cap = [[f.at(q) for q in ((.46, -.14, .80), (.66, .10, .70), (.58, .42, .52), (.24, .62, .40), (0, .66, .36))], [f.at(q) for q in ((.08, -.02, 1.00), (.08, .16, .98), (.07, .34, .84), (.03, .50, .66), (0, .56, .60))]]
    H.pelt(clay, "Head", cap, (5, 4), WOOLLY, drop=lambda p: 1.25 if p[0] > .5 else 1.5, over=.42, lift=.14, back=.20)
    for i in range(3):
        H.fringe(clay, "Jaw", f.at((.29 - .06 * i, -.20 - .28 * i, -.62 - .02 * i)), (1, -.12 * i, -.2), 1.12 - .10 * abs(i - 1), .28, TIPPED[i % 2], flow=(-.08, .14, -1))
    H.fringe(clay, "Jaw", f.at((0, -1.0, -.62)), (0, -1, 0), .95, .25, TIPPED[0], flow=(0, .20, -1), twin=False)
    H.bellows(clay, (("Trunk", 0, 4, 2), ("Trunk2", 4, 8, 2), ("Trunk3", 8, 14, 3)), b.line, b.thick, (TOP, HIDE), RUST)
    # four tusks of gold, one sweep each
    b.tusks = [([f.at(q) for q in F.curve(path, 8)], w * HEAD_K) for path, w in (([(.52, -.66, -.24), (.94, -1.05, -.78), (1.30, -1.80, -.98), (1.34, -2.70, -.62), (1.06, -3.25, .22)], .215),
                                                                                 ([(.40, -.60, -.44), (.62, -.92, -1.08), (.86, -1.50, -1.52), (.88, -2.20, -1.50), (.66, -2.76, -1.02)], .160))]
    for c, w in b.tusks:
        clay.tube("Tusks", c, [(w * k, w * k) for k in (1, 1.02, .98, .92, .82, .68, .50, .28, .04)], (1, 0, 0), [GOLD[i] for i in (0, 0, 1, 1, 2, 2, 3, 4)], twin=True)


def body(b, clay):
    tones = (MIDDAY, MIDDAY, DUSK, DUSK, DUSK, DUSK)
    for y, z, rx, rz, long, tilt in ((-2.30, 4.40, 1.12, 1.08, .28, 8), (-1.70, 4.62, 1.46, 1.46, .34, 4), (-.95, 4.62, 1.58, 1.56, .38, 0), (-.10, 4.36, 1.60, 1.42, .42, -4), (.80, 4.12, 1.54, 1.26, .42, -6),
                                     (1.65, 3.92, 1.36, 1.12, .38, -8), (2.35, 3.66, 1.08, .92, .32, -14), (2.80, 3.48, .74, .66, .22, -18)):
        clay.ring("Body", (0, y, z), rx, rz, long, tones, tilt)
    clay.tube("Body", [(0, -2.15, 3.62), (0, -1.60, 3.36), (0, .10, 3.22), (0, 1.90, 3.10), (0, 2.60, 3.24)], [(.90, .60), (1.46, .76), (1.54, .76), (1.32, .72), (.74, .50)], (0, 0, 1), DUSK)
    hang = lambda p: 1.55 if p[1] < -2.1 else 1.02 if -1.75 < p[1] < -.75 or 1.4 < p[1] < 2.4 else 1.36         # noqa: E731
    H.pelt(clay, "Body", COAT, (10, 9, 3), [TIPPED, WOOLLY, WOOLLY], hang, bare=lambda p: p[2] > 3.5 and -.6 < p[1] < 1.6, lift=.12)
    clay.strands("Body", (0, 1.85, 3.80), 1.32, 1.12, range(-66, 67, 33), 1.35, .44, WOOLLY, back=(0, 1, -.55), curl=((.12, .0, .52), (.0, .06, .48)), slim=(1, .70))
    H.line(clay, [("Tail", 0, 3)], [(0, 2.60, 3.74), (0, 3.20, 3.64), (0, 3.58, 3.26), (0, 3.70, 2.70)], (.28, .26, .21, .16), [DUSK] * 3, up=(0, .3, 1))
    for i, a in enumerate((0, 72, 144, 216, 288)):
        o = A((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        H.fringe(clay, "Tail", A((0, 3.64, 3.10 - .16 * (i % 2))) + o * .12, o, 1.46 - .12 * (i % 3), .21, TIPPED[i % 2], lift=.12, twin=False)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    for tag, (h, k, f, r, lift) in LEGS.items():
        s, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        H.pillar(clay, tag, h, k, f, r, (TOP, HIDE, LOW, NIGHT), GOLD[1], hairy=DUSK, lift=lift)
        for i, a in enumerate((26, 78, 130) if front else (42, 94, 146)):
            for z, wide, long, turn, n in ((-.44, 1.06, 1.16, 0, 3), (.42, 1.10, 1.30, 24, 2)):
                q = math.radians(a + turn)
                o = A((math.sin(q) * s, -math.cos(q), 0))
                c = A(h) + (A(k) - A(h)) * max(0, -z) + (0, .04, max(0, z))
                H.fringe(clay, "Leg" + tag, c + o * (r * wide, r * 1.14 * wide, 0), o, long * (1 - .07 * (i % 2)), .44, (TIPPED if n == 3 else WOOLLY)[i % 2], pieces=n, twin=False)


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .044)
    H.back(b)                                               # the mask comes back
    gold = [X.tones("gold")[i] for i in (0, 2, 1, 0)]
    for i in (1, 3, 5):                                     # rings of gold round the trunk
        a, z, w = A(b.line[i]), A(b.line[i + 1]), (b.thick[i] + b.thick[i + 1]) / 2
        put("Trunk" if i < 4 else "Trunk2", K.sleeve(a + (z - a) * .28, a + (z - a) * .72, (1, 0, 0), w * 1.02, w * .96, gold, ((0, -.04), (.14, .09), (.86, .09), (1, -.04))))
    teal = [TEAL[i] for i in (0, 2, 1, 0)]
    for c, w in b.tusks:                                    # cuffs of dark steel with a light in each
        for i in (2, 4):
            a, z = c[i] * .72 + c[i + 1] * .28, c[i] * .28 + c[i + 1] * .72
            q = K.sleeve(a, z, (1, 0, 0), w * (1.0 if i == 2 else .84), w * (1.0 if i == 2 else .84), teal, ((0, -.04), (.14, .08), (.86, .08), (1, -.04)))
            put("Tusks", q, X.mirror(q))
            o = X.unit(np.cross(z - a, (0, 0, 1.0)))
            o = o if o[0] > 0 else -o
            for s in (1, -1):
                put("TusksGlow", K.stone(((a + z) / 2 + o * (w * (1.0 if i == 2 else .84) + .08)) * (s, 1, 1), o * (s, 1, 1), .10, LIGHT, (LIGHT,) * 3, 6))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
