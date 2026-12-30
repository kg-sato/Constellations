"""HopliteBoar, version B "all blocks": the Calydonian boar as a phalanx of its own. Everything lies on its shoulders, the back falls away behind them; a long wedge of a snout with a disc, one
foreleg raised, bronze hooves, bristles with copper points. Finely cut are only its things: helmet with crest, shield, spears of light, war belt with its skirt, shoulder plates, greaves.
    python tools/art/turn.py tools/art/beasts_form/B/HopliteBoar.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
import _hoofs  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "HopliteBoar", "round", 1.0, 1.0, 3.0, .14
FACE = 5.0
CLOSE = [("ShinFL", 4.4, 12, 50), ("Body", 6.6, 8, 90), ("Body", 6.6, 14, 160), ("Body", 6.4, 8, -90)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-14, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (10, 0, 14), "Jaw": (-10, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
SKIN = K.fur((150, 122, 138), (96, 76, 90), (58, 44, 54), (34, 25, 34))
TOP, HIDE, LOW, NIGHT = SKIN(.30), SKIN(), SKIN(-.40), SKIN(-.80)
ROSE = ((224, 152, 140), (188, 112, 106), (128, 70, 72))
BRONZE = ((255, 206, 142), (222, 146, 80), (148, 84, 50))
COPPER = ((255, 198, 130), (228, 144, 88), (156, 90, 62))
TUSK = [H.three(c) for c in ((198, 120, 66), (228, 156, 92), (248, 206, 148), (255, 240, 206))]
BONE = ((255, 253, 246), (240, 240, 244), (190, 184, 196))
PIT, GUM = ((22, 15, 24), (18, 12, 20), (12, 8, 14)), ((132, 46, 66), (104, 32, 52), (70, 20, 36))
LIGHT, PLATE = (84, 190, 255), ((132, 72, 42), (226, 152, 84), (255, 222, 160))
BLUE, SNOW = ((74, 148, 255), (44, 112, 240), (24, 62, 170)), ((255, 255, 255), (232, 240, 255), (176, 190, 230))
P, HEAD_K, HINGE = A((0, -1.75, 3.45)), 1.42, (0, -.30, -.28)
SIGHT, EYES = X.unit((.56, -.81, .16)), A((.45, -.60, .20))
LEGS = {"FL": ((1.44, -.95, 2.85), (1.66, -1.35, 1.62), (1.66, -1.25, .86), (1.68, -1.50, 0)), "FR": ((-1.44, -.95, 2.85), (-1.66, -2.00, 2.05), (-1.66, -1.92, 1.30), (-1.68, -2.12, .62)),
        "HL": ((.80, 1.65, 2.65), (1.02, 1.12, 1.62), (1.00, 2.02, 1.04), (1.02, 1.80, 0)), "HR": ((-.80, 1.65, 2.65), (-1.02, 1.42, 1.60), (-1.00, 2.40, 1.06), (-1.02, 2.24, 0))}
BACK = [(0, 2.45, 2.74), (0, 2.00, 2.80), (0, 1.35, 2.90), (0, .55, 3.05), (0, -.25, 3.24), (0, -.95, 3.24), (0, -1.50, 3.14), (0, -1.92, 3.08)]
ROUND = [(.66, .60, .58), (1.02, .86, .82), (1.20, .98, .96), (1.42, 1.20, 1.14), (1.78, 1.58, 1.32), (1.86, 1.66, 1.36), (1.58, 1.34, 1.14), (1.20, 1.02, .98)]


def prepare(b, clay):
    tilt = K.turn((17, 0, 0))

    def helm(m, c):
        """bronze and gold on the head but for the snout and the tusks"""
        q = (A(m) - P) @ tilt / HEAD_K
        return c[0] > 120 and c[0] - c[2] > 60 and not (q[1] < -1.5 or q[1] < -.95 and abs(q[0]) > .2)
    H.clear(b, keep={"Head": helm}, whole=("Shield", "ShieldGlow", "Crest", "SpearsL", "SpearsLGlow", "SpearsR", "SpearsRGlow"))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 17, HINGE, 17)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .36, .21, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    size = dict(wide=1.22, long=1.0)
    K.skull(f, HIDE, high=1.06, **size)
    K.cheeks(f, HIDE, wide=1.16)
    K.lips(f, TOP, gum=GUM, **size)
    K.jaw(j, HIDE, **size)
    f.add((0, -.94, -.150), (.25, .60, .02), tone=GUM, twin=False, bev=0)
    j.add((0, -.84, -.228), (.22, .50, .02), tone=GUM, bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, HIDE, NIGHT, PIT, fall=-17, slant=-16, s=1.02)
    # the disc of the snout in one piece with its rim, burning nostrils
    clay.tube("Head", [f.at(p) for p in ((0, -1.52, .05), (0, -1.68, .04), (0, -1.80, .04), (0, -1.86, .045))], [(.27 * HEAD_K, .23 * HEAD_K), (.37 * HEAD_K, .31 * HEAD_K), (.37 * HEAD_K, .31 * HEAD_K), (.29 * HEAD_K, .24 * HEAD_K)],
              f.R @ A((0, 0, 1.0)), ROSE)
    f.add((.135, -1.862, .055), (.055, .02, .085), tone=PIT, twin=True, bev=0)
    f.add((.135, -1.898, .050), (.032, .02, .056), tone=(LIGHT,) * 3, twin=True, part="HeadGlow", bev=0)
    # tusks: a great pair that sweeps out of the jaw, a small pair above, a few teeth
    H.horn(j, F.curve([(.30, -1.02, -.36), (.66, -1.30, -.36), (.98, -1.62, .06), (.92, -1.70, .78)], 6), (.6, 0, -1), .21, TUSK, "Jaw", slim=(1, 1, .94, .82, .62, .36, .05))
    H.horn(f, ((.30, -1.10, -.02), (.58, -1.22, .02), (.71, -1.32, .20), (.72, -1.36, .44)), (1, 0, -1), .125, TUSK[1:], slim=(1, .90, .60, .08))
    H.teeth(j, "JawFace", (.24, -1.18, -.25), (.36, -.66, -.25), 3, .15, .05, BONE, up=1)
    H.ear(clay, "EarL", f, (.62, .50, .36), (.35, -.92, .15), ((.0, -.12), (.26, -.20), (.62, -.02), (.86, .40), (.44, .36), (.08, .18)), (TOP, ROSE), thick=.045)


def body(clay):
    H.barrel(clay, BACK, ROUND, (LOW, LOW, HIDE, HIDE, LOW, LOW))
    clay.tube("Body", [(.46, -2.02, 3.62), (.66, -2.10, 3.10), (.66, -1.92, 2.54), (.54, -1.50, 2.16)], [(.30, .12), (.48, .24), (.46, .24), (.32, .12)], (.3, -1, 0), HIDE, twin=True)      # the breast
    # bristles over hump and back, with copper points; the hump first
    for i, (y, z, w, n, long) in enumerate(((-1.20, 4.78, 1.00, 4, 1.40), (-.70, 4.84, 1.10, 5, 1.45), (.12, 4.52, 1.00, 5, 1.30), (1.04, 4.02, .80, 4, 1.15), (1.56, 3.74, .62, 3, 1.0))):
        stand = math.radians(50 - 6 * i)
        for q in range(n):
            x = w * (2 * q / (n - 1) - 1)
            o = X.unit((x * .55, 0, 1))
            H.spine(clay, "Body", A((x, y, z - .30 * (x / w) ** 2 * w)) - o * .16, o * math.sin(stand) + A((0, 1, .1)) * math.cos(stand), o, long * (1 + .12 * math.sin(q * 2.3 + i)), .17, (NIGHT, HIDE, COPPER))
    clay.strands("Body", (0, 1.30, 2.92), 1.20, 1.0, range(-105, 106, 42), 1.05, .40, ((HIDE, HIDE),), back=(0, 1, -.35), curl=((.10, .0, .52), (-.04, .02, .48)), slim=(1, .66))
    line = [(0, 2.35, 2.90), (.05, 2.80, 3.20), (.15, 3.05, 3.70), (.10, 2.98, 4.10)]        # the tail stands up, a tuft of blue
    H.line(clay, [("Tail", 0, 3)], line, (.20, .17, .13, .12), [HIDE, HIDE, TOP], up=(0, -.5, 1))
    for a in range(0, 360, 72):
        o = A((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        p = A((.11, 3.0, 3.86)) + o * .06
        clay.lock("Tail", [p, p + o * .20 + (0, 0, .28), p + o * .16 + (0, 0, .60), p + o * .04 + (0, 0, .84)], o, .16, .09, (BLUE, BLUE, SNOW), slim=(1, .95, .55))


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    for tag, (h, k, w, f) in LEGS.items():
        front, s = tag[0] == "F", 1 if tag[1] == "L" else -1
        n = len(clay.forms)
        H.trotter(clay, tag, h, k, w, f, ((.62, .96), .52, .36) if front else ((.66, .92), .45, .29), (TOP, HIDE, LOW), BRONZE, 1.08 if front else .98)
        clay.forms[n:] = clay.forms[n:-2]                   # a clean cloven hoof instead of its two tubes
        _hoofs.cloven(clay, "Shin" + tag, f[0], f[1], .90 if front else .82, 1.06 if front else .96, .58, BRONZE, f[2])
        for i, a in enumerate((40, 95, 150)):               # hair over the knee
            o = A((math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), 0))
            H.fringe(clay, "Leg" + tag, A(k) * .72 + A(h) * .28 + o * (.50 if front else .44), o, .86 - .10 * (i % 2), .30, (HIDE, HIDE, TOP), flow=(0, .25, -1), pieces=2, twin=False)


def gear(b, clay):
    from beasts import _gear as G, _s11_greek as O
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .038)
    H.back(b)
    # ---- the war belt with its skirt of leather, the strap that carries the shield
    war, pts = H.girdle(clay, .62, .20, PLATE)
    strap, _ = H.girdle(clay, -.30, .16, ((74, 36, 38), (126, 60, 52), (112, 52, 46)), thick=.07)
    put("Body", war, strap)
    for s in (1, -1):
        line = [H.bare(clay, "Body").hit("Body", (0, y, 2.86), (s, 0, 0)) + (.06 * s, 0, 0) for y in (.10, .36, .62, .95, 1.28)]
        a, c = O.strips(line, (s, 0, .1), (.05 * s, .12, -1), .92, .30, 6, .09)
        b.solid("Body", a, lambda p, n: F.ramp([(0, (124, 58, 50)), (1, (170, 92, 70))], np.clip(p[:, 2] - 1.9, 0, 1)))
        b.solid("Body", c, O.GOLD)
        b.solid("Body", [O.rail(line, (s, 0, .1), .09)], O.BRONZE)
    # ---- plates over the right shoulder, greaves in front, straps behind, gold rings on the great tusks
    x = min(clay.hit("Body", (0, y, z), (-1, 0, 0))[0] for y in (-1.45, -1.05, -.65) for z in (4.1, 3.6, 3.2))
    put("Body", X.lames((x - .10, -1.05, 4.25), (-1, -.20, .30), (0, 0, -1), .78, .92, 3, PLATE, .12))
    for tag, (h, k, w, _) in LEGS.items():
        k, w = A(k), A(w)
        if tag[0] == "F":
            d = X.unit(w - k)
            n = X.unit(A((0, -1.0, 0)) + d * d[1])
            put("Shin" + tag, X.plate(clay.hit("Shin" + tag, k * .6 + w * .4, n) - d * .36 + n * .07, n, d, .40, .74, PLATE, .10, .16))
        else:
            q = K.sleeve(k * .36 + w * .64, k * .14 + w * .86, (1, 0, 0), .32, .31, (PLATE[0], PLATE[2], PLATE[1], PLATE[0]), ((0, -.04), (.14, .08), (.86, .08), (1, -.04)))
            put("Shin" + tag, q)
    c = [b.jaw.at(p) for p in F.curve([(.30, -1.02, -.36), (.66, -1.30, -.36), (.98, -1.62, .06), (.92, -1.70, .78)], 6)]
    gold = [X.tones("gold")[i] for i in (0, 2, 1, 0)]
    for i, w in ((1, .30), (2, .29)):
        q = K.sleeve(c[i] * .75 + c[i + 1] * .25, c[i] * .35 + c[i + 1] * .65, b.jaw.R @ A((.6, 0, -1)), w, w, gold, ((0, -.04), (.14, .06), (.86, .06), (1, -.04)))
        put("Jaw", q, X.mirror(q))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
