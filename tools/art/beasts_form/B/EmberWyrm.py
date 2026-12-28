"""EmberWyrm, version B: the black fire dragon. It stands upright on two legs in the ring of its own serpent's tail and wears its burning wings like a cloak: two horned peaks beside
the neck, sheets of fire that fall to the ground and part over a molten belly behind bars of black plate. A crown of seven horns, char that glows at every tip. Finely cut are only
its things: the golden rings of its hoard round the neck with a hot stone, the cuffs on the great horns, the stones with burning signs that circle round it.
    python tools/art/turn.py tools/art/beasts_form/B/EmberWyrm.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "EmberWyrm", "slit", 1.0, 1.05, 5.0, .05
FACE = 5.8
CLOSE = [("ShinL", 5.0, 14, 20), ("Body", 6.0, 6, 0), ("Coil5", 5.0, 20, 40), ("WingL", 7.6, 8, 60), ("Head", 6.4, 12, 150)]
POSE = {"WingL": (0, -34, 0), "WingR": (0, 34, 0), "LegL": (18, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-16, 0, 0), "Neck": (6, 0, 8), "Neck2": (6, 0, 10), "Head": (6, 0, 12), "Jaw": (-10, 0, 0), "Coil": (0, 0, 8)}
SHADE = .75
CHAR = K.fur((142, 92, 112), (88, 54, 72), (54, 32, 46), (32, 18, 30))
HIDE, TOP, LOW, NIGHT = CHAR(), CHAR(.55), CHAR(-.45), CHAR(-.95)
PLATE = ((150, 104, 116), (92, 60, 74), (50, 30, 42))
SMOKE, FLAME, HEAT = ((112, 70, 80), (80, 46, 58), (48, 26, 36)), ((255, 132, 62), (232, 86, 38), (164, 44, 30)), ((255, 226, 128), (255, 190, 78), (228, 120, 44))
TIP = [SMOKE, SMOKE, FLAME, HEAT]
SKIN = [((120, 28, 42), (98, 20, 36), (66, 12, 28)), ((178, 38, 42), (156, 30, 36), (112, 18, 30)), ((234, 76, 40), (214, 58, 32), (160, 34, 28)), ((255, 128, 46), (244, 104, 34), (196, 64, 28)), ((255, 190, 82), (255, 164, 56), (222, 108, 34))]
BONE = ((255, 248, 226), (252, 232, 202), (208, 170, 136))
PIT, GUM = ((44, 20, 30), (26, 10, 18), (16, 6, 12)), ((178, 48, 34), (150, 34, 26), (100, 18, 18))
LIGHT, FIRE = (255, 230, 90), (255, 116, 32)
GLOW, BED = (LIGHT,) * 3, (FIRE,) * 3
P, HEAD_K, TILT = A((0, -1.10, 8.35)), 1.42, 13
LOOK, EYES = X.unit((.56, -.82, .12)), A((.45, -.72, .23))
TRUNK = [(.95, 1.75, .80, .78), (.66, 2.32, .96, .86), (.38, 2.98, .96, .82), (.16, 3.66, 1.02, .88), (-.02, 4.34, 1.24, 1.00), (-.22, 4.96, 1.04, .86)]
NECK = F.curve([(0, -.10, 4.75), (0, -.40, 5.65), (0, -.15, 6.60), (0, -.30, 7.55), (0, -.95, 8.20)], 8)
THICK = np.linspace(.82, .54, 9)
LEGS = {"L": ((.72, .55, 2.35), (1.05, -.35, 1.62), (1.02, .55, .84), (1.05, -.15)), "R": ((-.72, .55, 2.35), (-1.05, -.15, 1.58), (-1.02, .85, .86), (-1.05, .20))}
BIG = [(.34, .16, .44), (1.05, .66, .98), (1.20, .86, 1.95), (.66, .62, 2.80)]
COIL = F.curve([(0, .85, 1.85), (-.15, 2.15, 1.10), (-1.45, 3.25, .58), (-3.05, 2.55, .50), (-3.95, .75, .46), (-3.45, -1.25, .42), (-1.95, -2.75, .40), (-.15, -3.25, .42), (1.35, -3.00, .72), (1.95, -2.95, 1.60)], 18)
ROUND = np.interp(np.arange(19), [0, 4, 11, 18], [.80, .56, .42, .19])
ROOT, ELBOW, WRIST = A((.50, .40, 4.75)), A((1.75, 1.10, 4.75)), A((2.05, .10, 7.35))
TIPS = [[WRIST, (2.05, -1.15, 5.3), (1.28, -2.05, 3.0), (.72, -2.15, 1.05)], [WRIST, (2.62, -.85, 5.1), (2.55, -1.60, 2.8), (2.05, -2.05, .75)],
        [WRIST, (2.95, .05, 5.0), (3.15, -.25, 2.7), (2.95, -.55, .62)], [WRIST, (2.75, .95, 5.0), (2.95, 1.25, 2.8), (2.75, 1.25, .75)]]
INNER = [WRIST, (1.95, 1.25, 5.2), (1.75, 1.75, 3.7), (1.70, 2.15, 2.5), (1.55, 2.30, 1.35)]


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.28, -.20), 27, EYES, LOOK, .36, .20, NIGHT[1], keep=("Runes", "RunesGlow"))


def head(b, clay):
    f, j = b.head, b.jaw
    horn = lambda q, pts, r, tones=TIP, slim=None, twin=True, n=4, up=(0, -1, .3): W.spike(clay, q.part, [q.at(p) for p in pts], r * HEAD_K, tones, q.R @ A(up, float), slim, twin, n)      # noqa: E731
    # a long skull with a ridge down its snout
    K.skull(f, HIDE, "snout", wide=1.12, high=1.04, long=1.06)
    K.cheeks(f, HIDE, "snout", wide=1.17)
    K.lips(f, TOP, "snout", GUM, wide=1.10, long=1.06)
    f.add((0, -1.00, -.150), (.23, .62, .02), tone=GUM, bev=0)
    clay.tube("Head", [f.at(p) for p in ((0, -.20, .66), (0, -.70, .50), (0, -1.24, .34), (0, -1.66, .27))], [(.17 * HEAD_K, .06), (.15 * HEAD_K, .08), (.12 * HEAD_K, .07), (.05 * HEAD_K, .03)], f.R @ A((0, -.2, 1)), TOP, n=4)
    f.add((.150, -1.66, .20), (.085, .11, .060), (8, -10, 12), TOP, twin=True, bev=.04)          # nostrils with fire in them
    f.add((.160, -1.775, .185), (.040, .03, .034), (8, -10, 12), GLOW, twin=True, part="HeadGlow", bev=0)
    W.eye(clay, f, EYES, LOOK, HIDE, FLAME, PIT, None, .96)
    K.brow(f, TOP, ((.08, -1.08, .33), (.26, -.88, .46), (.56, -.52, .62), (.88, -.02, .80)), .150, .100)
    # the crown of seven horns: a great pair that closes over the head, a pair outside it, tusks at the cheeks, one in the middle
    horn(f, F.curve(BIG, 6), .30, TIP, (1, 1.02, .92, .78, .60, .38, .10), n=8)
    horn(f, F.curve([(.50, .16, .18), (1.24, .74, .24), (1.66, 1.10, .80), (1.62, 1.12, 1.50)], 4), .21, TIP, (1, .94, .76, .48, .10), n=8)
    horn(f, F.curve([(.56, .06, -.10), (1.02, .30, -.36), (1.20, .02, -.72)], 3), .15, TIP[1:])
    horn(f, F.curve([(0, -.02, .56), (0, .30, 1.05), (0, .20, 1.60)], 3), .18, TIP[1:], twin=False)
    # the jaw hangs open, fire on its tongue
    K.jaw(j, HIDE, "snout", wide=1.10, long=1.06)
    j.add((0, -.90, -.228), (.20, .54, .02), tone=GUM, bev=0)
    j.add((0, -.72, -.180), (.140, .40, .035), (-4, 0, 0), GLOW, part="JawGlow", bev=0)
    j.add((0, -1.24, -.172), (.105, .16, .030), (6, 0, 0), GLOW, part="JawGlow", bev=0)
    W.teeth(clay, f, "HeadFace", [(.17, -1.66, -.06), (.27, -1.44, -.09), (.33, -1.04, -.15), (.43, -.62, -.21)], 6, BONE, .080, .48)
    W.teeth(clay, j, "JawFace", [(.12, -1.50, -.22), (.17, -1.32, -.22), (.22, -.98, -.235), (.29, -.52, -.235)], 5, BONE, .072, .40, 1)
    horn(j, ((.24, -.66, -.42), (.36, -.54, -.72), (.40, -.24, -.98)), .11, TIP[1:], up=(1, 0, 0))
    horn(j, ((0, -1.30, -.38), (0, -1.42, -.76), (0, -1.22, -1.10)), .13, TIP[1:], twin=False, up=(1, 0, 0))


def body(b, clay):
    W.trunk(clay, TRUNK, (NIGHT, HIDE, HIDE, HIDE, HIDE, HIDE))
    clay.tube("Body", [(.34, -.30, 5.02), (.84, .02, 4.76), (1.02, .26, 4.30), (.84, .30, 3.70)], [(.30, .28), (.50, .42), (.44, .36), (.18, .14)], (1, -.3, 0), HIDE, twin=True)      # shoulders
    # the molten belly behind bars of black plate, fire between them
    front = [A((0, clay.hit("Body", (0, 0, z), (0, -1, 0))[1], z)) for z in (1.80, 2.40, 3.00, 3.60, 4.20, 4.76)]
    clay.tube("BodyGlow", [p + (0, .10, 0) for p in front], [(w, .20) for w in (.46, .60, .62, .70, .78, .62)], (0, -1, 0), BED)
    for i, z in enumerate(np.linspace(1.92, 4.70, 7)):
        y = np.interp(z, [p[2] for p in front], [p[1] for p in front])
        w = np.interp(z, (1.8, 2.4, 3.6, 4.2, 4.8), (.52, .66, .76, .84, .66))
        clay.add("Body", (0, y - .12, z), (w, .10, .165), (-8, 0, 0), PLATE, bev=.06)
    # blades down the back
    for i, (y, z, rx, rz) in enumerate(TRUNK[1:]):
        p, q = A((0, y + rz * .80, z)), (.8, .95, 1.1, 1.2, 1.0)[i]
        W.spike(clay, "Body", [p, p + (0, .52 * q, .16 * q), p + (0, 1.02 * q, -.10 * q)], .24, TIP[1:], (0, 0, 1), (1, .72, .12))
    # the neck in two parts, fire under bars too
    up = [np.cross(X.unit(NECK[min(i + 1, 8)] - NECK[max(i - 1, 0)]), W.SIDE) for i in range(9)]           # to its nape
    W.spine(clay, "Neck", [A((0, .02, 4.40)), *NECK[:5]], [.84, *THICK[:5]], HIDE, HIDE, NIGHT, -1, .96, (1.0, .20, TIP[1:3]), 1)
    W.spine(clay, "Neck2", NECK[4:], THICK[4:], HIDE, HIDE, NIGHT, -1, .96, (.95, .18, TIP[1:3]))
    clay.add("Neck2", NECK[4], (THICK[4] * .90, THICK[4] * .90, THICK[4] * .84), (0, 0, 0), HIDE, bev=.18)
    for part, i0, i1 in (("Neck", 1, 4), ("Neck2", 4, 8)):
        clay.tube(part + "Glow", [NECK[i] - up[i] * THICK[i] * .86 for i in range(i0, i1 + 1)], [(THICK[i] * .56, .16) for i in range(i0, i1 + 1)], (0, -1, 0), BED)
        for i in range(i0, i1):
            m, d, t = (NECK[i] + NECK[i + 1]) / 2, X.unit(NECK[i + 1] - NECK[i]), (THICK[i] + THICK[i + 1]) / 2
            n = -np.cross(d, W.SIDE)
            clay.add(part, m + n * t * 1.06, (t * .66, .10, .165), tone=PLATE, bev=.05, R=np.stack([W.SIDE, -n, np.cross(W.SIDE, -n)], 1))


def coils(clay):
    """the serpent's tail lies round it in a ring and lifts its burning end in front"""
    for i, (i0, i1) in enumerate(((0, 4), (4, 8), (8, 12), (12, 15), (15, 18))):
        name = "Coil%s" % (i + 1 if i else "")
        end = [COIL[i1] + X.unit(COIL[min(i1 + 1, 18)] - COIL[i1 - 1]) * .16] if i < 4 else []                  # each runs a little into the next, so that no crack shows
        clay.tube(name, [*COIL[i0:i1 + 1], *end], [(q, q * .95) for q in (*ROUND[i0:i1 + 1], *[ROUND[i1] * .89 for _ in end])], (0, 0, 1), HIDE)
        if i:                                               # what the joint turns in
            d = COIL[i0 + 1] - COIL[i0 - 1]
            clay.add(name, COIL[i0], (ROUND[i0] * .84, ROUND[i0] * .84, ROUND[i0] * .82), (0, 0, np.degrees(np.arctan2(-d[0], d[1]))), HIDE, bev=.12)
        for k in range(max(i0, 1), i1):
            d = X.unit(COIL[k + 1] - COIL[k])
            m, r = (COIL[k] + COIL[k + 1]) / 2, (ROUND[k] + ROUND[k + 1]) / 2
            u = X.unit(A((0, 0, 1.0)) - d * d[2])
            q = .55 + .85 * r
            W.spike(clay, name, [m + u * r * .7, m + u * (r + .42 * q) + d * .14 * q, m + u * (r + .92 * q) + d * .50 * q], .17 + .10 * r, TIP[1:3], np.cross(u, d), (1, .70, .12))
    e, d = COIL[18], X.unit(COIL[18] - COIL[17])            # the flame at its end: three tongues round a heart of light
    x = np.cross(d, X.unit((1.0, .3, 0)))
    for s, long, w in ((0, 2.00, .30), (1, 1.25, .20), (-1, 1.45, .20)):
        W.spike(clay, "Coil5Face", [e - d * .24, e + d * .24 + x * .28 * s, e + d * long * .60 + x * .54 * s, e + d * long + x * .40 * s], w, (FLAME, FLAME, HEAT), x, (.5, 1, .70, .10))
    clay.tube("Coil5Glow", [e + d * .10, e + d * .50, e + d * 1.30], [(.10, .33), (.16, .35), (.03, .22)], x, GLOW, n=4)


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        W.drake_leg(clay, tag, h, k, w, (fx, fy), (HIDE, HIDE, HIDE, LOW, (LOW, NIGHT)), 1.28)
        clay.paw("Shin" + tag, fx, fy, (-.40, -.135, .135, .40), .125, LOW, BONE, None, wide=.52, long=1.12, high=1.10, hook=2.2)
        o = A(w) + (0, .20, 0)
        W.spike(clay, "Shin" + tag, [o, o + (0, .34, .12), o + (0, .60, .48)], .17, TIP[1:], (1, 0, 0))


def wings(clay):
    webs = [(TIPS[0], TIPS[1]), (TIPS[1], TIPS[2]), (TIPS[2], TIPS[3]), (TIPS[3], INNER)]
    for i, (a, c) in enumerate(webs):
        out = X.unit(((A(a[2]) + A(c[2])) / 2) * (1, 1, 0))
        W.skin(clay, "WingL", a, c, out, SKIN, ((0, 1), (.5, .86), (1, 1)), .035, (.08, .07, .07, .04)[i])
        for u, t1, high, w in ((.24, .93, .40, .12), (.50, .86, .56, .17), (.76, .93, .36, .12)):         # the skin burns: a flame stands in every bay of the hem
            p, n = W.on_skin(a, c, t1, u, out, .05)
            q, m = W.on_skin(a, c, t1 - high * .45, u, out, .05)[0], W.on_skin(a, c, t1 - high, u, out, .05)[0]
            clay.tube("WingLGlow", [p, q, m], [(w * .45, .095), (w, .095), (.02, .05)], n, GLOW, twin=True, n=4)
    d, e = X.unit(ELBOW - ROOT), X.unit(WRIST - ELBOW)
    clay.tube("WingL", [ROOT - d * .20, ROOT + (ELBOW - ROOT) * .5 + (0, .08, -.06), ELBOW - d * .12, ELBOW + e * .24, ELBOW + (WRIST - ELBOW) * .55, WRIST + e * .10], [(.40, .40), (.40, .38), (.34, .34), (.35, .34), (.30, .28), (.28, .26)], (0, 1, .1), [LOW, HIDE, LOW, HIDE, TOP], twin=True)
    for t in TIPS:
        c = F.curve(t, 5)
        clay.tube("WingL", c, [(w, w * 1.1) for w in (.18, .165, .145, .12, .09, .055)], X.unit(A(t[2]) * (1, 1, 0)), [TOP, HIDE, HIDE, HIDE, HIDE], twin=True, n=4)
        d = X.unit(c[5] - c[4])
        W.spike(clay, "WingL", [c[5] - d * .10, c[5] + d * .22, c[5] + d * .42], .105, (BONE,), (1, 0, 0), None, True)
    # the horned peaks beside the neck
    W.spike(clay, "WingL", F.curve([WRIST - (0, 0, .15), WRIST + (.18, .10, .75), WRIST + (-.10, -.10, 1.45), WRIST + (-.50, -.45, 1.95)], 4), .30, TIP, (0, 1, 0), (1, .92, .74, .46, .10), True, 8)
    W.spike(clay, "WingL", [WRIST, WRIST + (.55, .25, .45), WRIST + (.80, .45, 1.10)], .20, TIP[1:], (0, 1, 0), None, True)
    W.spike(clay, "WingL", [WRIST, WRIST + (.05, -.45, .30), WRIST + (-.15, -.85, .75)], .18, TIP[1:], (1, 0, 0), None, True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(clay)
    coils(clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .042)
    gold = X.tones("gold")
    band = [gold[0], gold[2], gold[1], gold[2], gold[0], gold[0]]
    rims = ((0, -.05), (0, .12), (.28, .08), (.72, .08), (1, .12), (1, -.05))
    # the hoard it wears: two heavy rings round the neck, a hot stone on the lower one
    for i, wide in ((1.05, .17), (2.0, .15)):
        k, u = int(i), i - int(i)
        o, d, t = NECK[k] * (1 - u) + NECK[k + 1] * u, X.unit(NECK[k + 1] - NECK[k]), np.interp(i, range(9), THICK)
        n = -np.cross(d, W.SIDE)
        o = o + n * .05
        put("Neck", K.sleeve(o - d * wide, o + d * wide, n, t + .05, t + .17, band, rims, .42))
        if i < 2:
            ring, stone = X.jewel(o + n * (t + .30), n, .24, LIGHT, "gold", 8, up=d)
            put("Neck", ring)
            put("NeckGlow2", stone)
    # golden cuffs with a stone on the great horns
    line = [f.at(p) for p in F.curve(BIG, 6)]
    for i in (1, 2):
        a, z = line[i], line[i] + (line[i + 1] - line[i]) * .30
        up, r = f.R @ X.unit((0, -1, .3)), .30 * HEAD_K * (1.02, .92)[i - 1]
        d = X.unit(z - a)
        n = X.unit(up - d * (up @ d))
        cuff, gem = K.sleeve(a, z, up, r, r, band, ((0, -.05), (0, .06), (.3, .09), (.7, .09), (1, .06), (1, -.05))), K.stone((a + z) / 2 + n * (r + .10), n, .13, LIGHT, gold)
        put("Head", cuff, X.mirror(cuff))
        put("HeadGlow", gem, X.mirror(gem))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
