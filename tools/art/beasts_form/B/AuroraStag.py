"""AuroraStag, version B "all blocks": the king of the polar night. A tall deer with a chest like a ship's bow; a long narrow face with a hard brow that looks straight at one,
antlers of square night-blue beams with a knuckle in every fork, a ruff of frost in four rounds of broad locks that hang down to its breast. Finely cut are only its things:
the northern lights, the plates of ice on its back, icicles, the stars on their chains, the silver rings and the standing stones.
    python tools/art/turn.py tools/art/beasts_form/B/AuroraStag.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "AuroraStag", "wide", .85, 1.0, 5.0, .09
FACE, FACE_AT = 6.6, (0, 0, -2.6)
CLOSE = [("Head", 11, 6, 20), ("ShinFL", 4.6, 12, 45), ("Body", 7.4, 14, 140), ("Neck", 6.4, 4, 60), ("Neck", 6.4, 10, 180)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-24, 0, 0), "LegFR": (-24, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (22, 0, 0), "Neck": (8, 0, 8), "Head": (8, 0, 12), "Jaw": (-8, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
FUR = K.fur((244, 249, 255), (204, 219, 247), (136, 156, 220), (84, 92, 184))
WHITE, COAT, MID, DUSK = FUR(.50), FUR(.10), FUR(-.25), FUR(-.62)
INDIGO = ((92, 72, 186), (62, 44, 146), (38, 26, 100))
VIOLET = ((190, 134, 255), (146, 84, 236), (88, 46, 168))
ROOT, FROST, TIP = ((134, 156, 238), (104, 124, 222), (70, 82, 180)), ((198, 218, 255), (164, 188, 247), (118, 140, 222)), ((250, 252, 255), (228, 239, 255), (182, 203, 247))
NOSE = ((104, 74, 190), (68, 46, 146), (40, 26, 96))
PIT = ((34, 20, 70), (26, 16, 56), (18, 12, 42))
GUM = ((120, 54, 150), (92, 40, 126), (62, 28, 92))
LIGHT, SILVER, ICE = (96, 255, 220), ((112, 124, 168), (204, 214, 240), (255, 255, 255)), ((24, 84, 196), (84, 166, 240), (216, 242, 255))
P, HEAD_K, TILT = A((0, -3.12, 7.55)), 1.72, 24
LOOK, EYES = X.unit((.60, -.80, .02)), A((.40, -.60, .25))
SPINE = [(0, -2.15, 4.45), (0, -1.50, 4.25), (0, -.55, 4.10), (0, .5, 4.10), (0, 1.35, 4.22), (0, 2.05, 4.28), (0, 2.65, 4.15)]
WIDE = [(1.02, 1.0, 1.10), (1.50, 1.20, 1.55), (1.50, 1.14, 1.45), (1.26, .98, 1.12), (1.12, .92, .96), (1.18, .98, 1.02), (.66, .64, .64)]
FRONT, HIND = ((.76, .98), .54, .38), ((.80, 1.14), .56, .38)
LEGS = {"FL": ((1.06, -1.45, 4.0), (1.18, -1.75, 2.25), (1.18, -1.85, 1.20), (1.20, -2.12)), "FR": ((-1.06, -1.45, 4.0), (-1.18, -1.28, 2.25), (-1.18, -1.20, 1.20), (-1.20, -1.34)),
        "HL": ((.92, 1.90, 4.0), (1.12, 1.38, 2.75), (1.10, 2.66, 1.66), (1.12, 2.30)), "HR": ((-.92, 1.90, 4.0), (-1.12, 1.20, 2.75), (-1.10, 2.34, 1.62), (-1.12, 1.86))}
HOOF = (.94, 1.20, .56)
# the beams and tines of the L antler as the carved one has them, (path, thickness)
BEAM = [(.24, .05, .42), (.58, .55, 1.15), (1.25, .85, 2.0), (1.95, .55, 2.95), (1.95, -.05, 3.95)]
TINES = [([(.36, .25, .72), (.58, -.45, 1.02), (.62, -.92, 1.62)], .13), ([(.78, .68, 1.42), (1.42, .15, 1.62), (1.80, -.30, 2.25)], .13), ([(1.18, .82, 1.92), (2.05, 1.15, 2.05), (2.75, 1.10, 2.75)], .13),
         ([(1.70, .70, 2.55), (2.45, .75, 2.95), (2.95, .45, 3.75)], .12), ([(1.92, .50, 3.05), (1.50, .75, 3.75), (1.42, .60, 4.55)], .12), ([(2.52, .74, 3.05), (2.95, 1.05, 3.25), (3.35, 1.05, 3.70)], .08)]


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Aurora", "Lid")):
            empty(p)
    H.heads(b, clay, P, HEAD_K, TILT, (0, -.30, -.20), 5)
    b.horns = Frame(clay, "Head", P + (0, .06, .20), k=1.22, twin=True)
    K.eye_place(b, b.head.at(EYES), LOOK, .40, .23, INDIGO[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=COAT, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))      # noqa: E731
    H.longface(f, j, (WHITE, COAT, MID, DUSK), GUM)
    # the nose: a broad pad with its own step, two nostrils that open to the side, the split under it
    one((0, -1.655, .035), (.150, .065, .105), (0, 0, 0), NOSE, bev=.035)
    one((0, -1.59, .150), (.128, .11, .034), (13, 0, 0), NOSE)
    two((.088, -1.712, .045), (.036, .022, .040), (0, -20, 14), PIT, bev=0)
    one((0, -1.655, -.085), (.020, .04, .05), (0, 0, 0), NOSE, bev=0)
    two((.168, -1.52, .03), (.050, .13, .090), (0, 0, 8), bev=.03)
    # a dark blaze down the bridge, as the carved one has it
    one((0, -.98, .318), (.055, .40, .035), (12, 0, 0), INDIGO, bev=0)
    # the eye: brow and lids fall to the nose, a dark stroke runs from it to the ear; the bone of the brow lies over it in two steps
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, INDIGO, INDIGO, PIT, fall=-13, slant=-10, s=1.12)
    e.bar((.40, -.03, .02), (.76, .22, .13), (.4, -1, 0), .06, .07, INDIGO)
    bar((.105, -.86, .35), (.55, -.38, .50), (.1, -.5, 1), .062, .055, WHITE, bev=.03)
    bar((.17, -.56, .465), (.55, -.10, .55), (.1, -.4, 1), .085, .055)
    two((.30, -.04, .50), (.18, .28, .09), (6, 14, 0), MID)
    two((.21, .08, .56), (.145, .15, .10), (0, 0, 0), DUSK, bev=.03)                 # what the antlers grow out of
    # hair of the jowl that lies back into the ruff
    f.coat((.50, .06, -.10), (1, 0, 0), (0, 1, -.45), 3, 2, .12, .34, (WHITE, COAT, MID))
    f.coat((.42, .20, -.36), (1, 0, -.5), (0, 1, -.6), 2, 2, .12, .34, (COAT, MID))
    f.coat((0, .50, .30), (0, 1, .25), (0, .2, -1), 3, 2, .20, .42, (WHITE, COAT, MID), twin=False)
    # the ears stand out sideways: a leaf in four steps, a rim on both sides of a dark inside
    a, z = A((.38, .26, .28)), A((1.40, .78, .60))
    up = X.unit((.20, -.75, .62))
    for c, w, t, tone in (((0, .30), .120, .060, COAT), ((.22, .66), .175, .050, COAT), ((.60, .86), .125, .045, WHITE), ((.82, 1.0), .060, .040, WHITE)):
        f.bar(a, z, up, w, t, tone, twin=True, part="EarL", cut=c, bev=0)
    side = np.cross(X.unit(z - a), up)
    for s in (-1, 1):
        f.bar(a + (z - a) * .24 + side * .150 * s, a + (z - a) * .84 + side * .080 * s, up, .036, .055, WHITE, twin=True, part="EarL", lift=.045, bev=0)
    f.bar(a, z, up, .105, .03, INDIGO, twin=True, part="EarL", cut=(.12, .66), lift=.050, bev=0)
    f.bar(a, z, up, .060, .03, INDIGO, twin=True, part="EarL", cut=(.62, .82), lift=.046, bev=0)


def antlers(b, clay):
    g = b.horns
    root = A(BEAM[0])
    night = [(0, (54, 38, 138)), (.35, (90, 60, 200)), (.65, (158, 88, 244)), (1, (214, 152, 255))]

    def tone(p):
        c = F.ramp(night, float(np.linalg.norm(A(p) - root)) / 4.6)
        c = A(c, float).reshape(-1)[:3]
        return tuple(np.clip(c * 1.22 + 14, 0, 255)), tuple(c), tuple(c * .66)
    up = (0, 1, 0)
    for path, r, slim in [(BEAM, .225, (1, .88, .74, .58)), *((p, r * 1.06, (1, .72)) for p, r in TINES)]:
        path = [A(q) for q in path]
        for i, (a, z) in enumerate(zip(path, path[1:])):
            w = r * slim[i]
            g.bar(a, z, up, w, w, tone((a + z) / 2), cut=(-.06 if i else 0, .5), bev=.022 if r > .2 else 0)
            g.bar(a, z, up, w * .84, w * .84, tone(a * .25 + z * .75), cut=(.46, 1), bev=0)
            if i:
                g.add(a, (w * 1.12,) * 3, (20, 25, 40), tone(a), bev=0)                # a knuckle covers the bend
        a, d = path[-1], X.unit(path[-1] - path[-2])        # the end is light
        w = max(r * slim[len(path) - 2], .062)
        t = 1 if r > .1 else .4                             # the outermost one ends where the box of the creature ends
        g.bar(a - d * .30, a + d * .12 * t, up, w * 1.14, w * 1.14, INDIGO, part="AntlerGlow", bev=0)
        g.bar(a + d * .08 * t, a + d * .30 * t, up, w * .66, w * .66, INDIGO, part="AntlerGlow", bev=0)


def ruff(clay):
    H.neck(clay, "Neck", [(0, -1.65, 4.45), (0, -2.20, 5.25), (0, -2.38, 6.1), (0, -2.60, 6.85), (0, -3.0, 7.45)], ((1.10, 1.28), (.60, .72)), 2, (COAT, COAT, COAT, MID, MID, DUSK), DUSK, span=(.72, 1))
    H.mane(clay, "Neck", [((0, -2.26, 4.58), 1.46, 1.24, (0, .10, -1), 12, 1.50, .38), ((0, -2.42, 5.30), 1.36, 1.26, (0, .14, -1), 12, 1.60, .36),
                          ((0, -2.58, 6.04), 1.08, 1.08, (0, .20, -1), 12, 1.50, .29), ((0, -2.86, 6.84), .70, .78, (0, .34, -1), 11, 1.35, .23)], ((ROOT, FROST, TIP), (FROST, FROST, TIP)), ROOT)


def body(b, clay):
    b.at = H.trunk(clay, SPINE, WIDE, (-1.75, -1.05, -.35, .35, 1.05, 1.75, 2.35), (WHITE, COAT, COAT, COAT, MID, DUSK), DUSK)
    H.quarters(clay, (1.02, -1.35, 4.35), (.86, 1.90, 4.18), (WHITE, COAT, MID), 1.12)
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, **k)                     # noqa: E731
    # the breast: a keel in front, a muscle on each side
    one((0, -2.20, 3.86), (.40, .34, .66), (12, 0, 0), WHITE, bev=.08)
    clay.add("Body", (.62, -2.06, 3.72), (.42, .28, .56), (10, 0, 24), COAT, twin=True, bev=.08)
    one((0, -1.72, 3.10), (.62, .44, .22), (-20, 0, 0), MID, bev=.05)
    for i in range(5):                                      # hair along the belly
        z, rx, up, down = b.at(-.8 + .42 * i)
        clay.hair("Body", (rx * .46, -.8 + .42 * i, z - down * .86), (.5, 0, -1), (0, .8, -.7), .30, .56 + .10 * (i % 2), MID if i % 2 else DUSK, 9)
    H.brush(clay, "Tail", [(0, 2.45, 4.45), (0, 2.95, 4.55), (0, 3.28, 4.25), (0, 3.44, 3.65)], .22, .62, ((ROOT, FROST, TIP), (FROST, TIP, TIP)), wide=.17, n=6, rounds=2)


def legs(b, clay):
    for tag, places in LEGS.items():
        H.leg(clay, tag, *places, FRONT if tag[0] == "F" else HIND, (WHITE, COAT, MID), (VIOLET, INDIGO), (VIOLET, ((226, 190, 255), (190, 134, 255), (120, 70, 206))), HOOF)


def sculpt(b, clay):
    head(b, clay)
    antlers(b, clay)
    ruff(clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def pane(at, down, out, wide, long, point):
    """a plate of ice with a pale rim round a sunken field. at = the middle of its upper edge, point = how far its lower edge runs out into a point"""
    o = X.unit(out)
    d = X.unit(A(down, float) - o * (A(down, float) @ o))
    x = np.cross(d, o)
    line = A([(-1, 0), (1, 0), (1, .82), (.60, 1), (0, 1 + point), (-.60, 1), (-1, .82)])
    row = lambda k, z: [A(at, float) + x * p[0] * wide + d * p[1] * long + o * z for p in A((0, .5)) + (line - (0, .5)) * k]       # noqa: E731
    return X.rings([row(1, -.09), row(1, .05), row(.86, .085), row(.76, .03)], [ICE[0], ICE[2], ICE[0], ICE[1]])


def gear(b, clay):
    from beasts import _gear as G, _ice as I
    f, g = b.head, b.horns
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    out = lambda n, p, w: clay.hit(n, p, w)                                                                    # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .040)
    X.LEAN[0] = 3
    # ---- the star on its brow, in a silver setting; the star at the breast
    q, w = f.at((0, -.50, .52)), f.R @ X.unit((0, -.5, .9))
    put("Head", K.stone(q, w, .15, SILVER[1], SILVER))
    b.solid("HeadGlow", [F.gem(q + w * .12, w, 4, .50, .17, .12)], LIGHT)
    q = min((out("Neck", (x, 0, z), (0, -1, 0)) for x in (-.15, 0, .15) for z in (3.7, 3.9)), key=lambda p: p[1]) * (0, 1, 1)
    put("Body", K.stone(q - (0, .02, 0), (0, -1, -.1), .20, SILVER[1], SILVER))
    b.solid("BodyGlow", [F.gem(q - (0, .14, 0), (0, -1, -.1), 4, .56, .19, .12)], LIGHT)
    # ---- the caparison: four plates of ice down the back, two rows on each flank, the lower ones pointed; icicles hang from under them
    for y, wide in ((2.20, .60), (1.54, .68), (.88, .72), (.22, .72)):
        z = max(out("Body", (x, y + e, 5), (0, 0, 1))[2] for x in (0, .4) for e in (-.3, 0, .3))
        put("Body", pane((0, y - .42, z + .06), (0, 1, 0), (0, .12, 1), wide, .82, .16))
        for s, side in ((1, "L"), (-1, "R")):
            x = max(abs(out(n, (0, y + e, h), (s, 0, 0))[0]) for n in ("Body", "LegH" + side) for e in (-.25, .25) for h in (z - .30, z - .62))
            for i in (1, 0):
                put("Body", pane((s * (x + .05 + .04 * (1 - i)), y, z - .08 - .48 * i), (0, 0, -1), (s, 0, .16), .325 - .02 * i, .64, .12 + .22 * i))
            if y < 2:
                I.grow(b, "Body", (s * (x - .02), y + .33, z - .72), (s * (x + .02), y + .36, z - (2.1 if y < .5 else 1.75)), .14, low=.15, up=(0, 1, 0), kids=0)
    for x, y, long, r in ((0, -1.44, .62, .12), (.10, -1.22, .44, .10), (-.10, -1.18, .40, .09)):       # its beard
        q = b.jaw.at((x, y, -.33))
        I.grow(b, "Jaw", q, q - (0, -.04, long), r, low=.15, up=(0, 1, 0), kids=0)
    # ---- silver on the antlers: a ring with a violet stone at the foot of each beam, one above the first fork; a star on a chain under two tines
    for s in (1, -1):
        m = A((s, 1, 1))
        for i, t, r in ((0, .56, .225), (1, .42, .20)):
            a, z = (g.at(A(BEAM[k]) * m) for k in (i, i + 1))
            c, d = a + (z - a) * t, X.unit(z - a) * .13
            put("Head", K.sleeve(c - d, c + d, (0, 1, 0), r * 1.22, r * 1.22, [SILVER[0], SILVER[2], SILVER[1], SILVER[2], SILVER[0], SILVER[0]], ((0, -.04), (0, .06), (.3, .10), (.7, .10), (1, .06), (1, -.04))))
            if not i:
                n = X.unit(A((0, -1.0, 0)) + d * d[1] / (d @ d))
                put("Head", K.stone(c + n * (r * 1.22 + .10), n, .11, VIOLET[0], SILVER, 6))
        for p, long in (((2.05, 1.12, 2.00), .95), ((1.45, .13, 1.60), .72)):
            o = g.at(A(p) * m)
            put("Head", G.chain([o + (0, 0, .02), o - (0, 0, long * .5), o - (0, 0, long)], .36, [(0, SILVER[0]), (.5, SILVER[1]), (1, SILVER[2])]))
            b.solid("AntlerGlow", [F.gem(o - (0, 0, long + .26), (0, -1, 0), 4, .34, .12, .11)], LIGHT)
    # ---- a silver ring with a violet band over every hoof, a stone of light on the front ones
    for tag, (h, k, c, foot) in LEGS.items():
        top = A((foot[0], foot[1] + .12, .70))
        a, z = top, top + (0, .06 if tag[0] == "H" else (c[1] - foot[1]) * .3, .30)
        put("Shin" + tag, K.sleeve(a, z, (0, -1, 0), .36, .37, [SILVER[0], SILVER[2], VIOLET[1], VIOLET[1], SILVER[2], SILVER[0], SILVER[0]], ((0, -.06), (0, .12), (.26, .06), (.74, .06), (1, .12), (1, -.06)), .32))
        if tag[0] == "F":
            put("Shin" + tag, K.stone((a + z) / 2 - (0, .46, 0), (0, -1, 0), .13, LIGHT, SILVER, 6))
    # ---- the standing stones that circle it, a star of light on both faces of each (from the MIX look)
    d, m, l = ((58, 44, 140), (104, 92, 200), (190, 186, 250))
    for i, k in enumerate((1.0, .8, .92, .76, .88)):
        a = 2 * math.pi * (i + .3) / 5
        o = A((math.sin(a), -math.cos(a), 0))
        c, side = o * 3.35 + (0, 0, 1.45 + .35 * math.sin(2.1 * i)), np.cross((0, 0, 1.0), o)
        row = lambda z, q: [c + side * x * .34 * k * q + o * y * .30 * k * q + A((0, 0, z * k)) for x, y in ((-.66, -.5), (.66, -.5), (1, -.2), (1, .2), (.66, .5), (-.66, .5), (-1, .2), (-1, -.2))]       # noqa: E731, B023
        put("Runes", X.rings([row(-.86, .30), row(-.52, 1), row(.40, 1), row(.80, .42)], [d, m, l]))
        b.solid("RunesGlow", [F.gem(c + o * e * .155 * k + (0, 0, -.04), o * e, 4, .27 * k, .09 * k, .06) for e in (1, -1)], LIGHT)
    X.LEAN[0] = 0


if __name__ == "__main__":
    H.main(sys.modules[__name__])
