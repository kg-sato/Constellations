"""PhotonMantis, version B: a mantis taller than a door. A slim chest that stands upright in one piece, a belly that swells from ring to ring with light in the gaps, four high legs that grow
dark towards the ground, a broad triangle of a head with great dark eyes under a silver brow, glass wings with veins of light. Finely cut are only its things: the scythes of light with
their silver backs and hinges, the collar, plates and stones, the swords at its end, the ring of rays.
    python tools/art/turn.py tools/art/beasts_form/B/PhotonMantis.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _insect as I, _mech as Me, _s9_cyber as C  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "PhotonMantis", "round", 1.0, 1.0, 4.2, .06
FACE = 5.0
CLOSE = [("ForeL", 5.4, 6, 30), ("Tail", 6.4, 14, 120), ("Body", 6.4, 6, 40), ("WingL", 7.0, 6, 180), ("ShinFL", 5.4, 8, 60)]
POSE = {"LegFL": (0, 0, 14), "ShinFL": (-8, 0, 0), "LegFR": (0, 0, 12), "LegHL": (0, 0, -12), "ShinHL": (8, 0, 0), "LegHR": (0, 0, -12), "Head": (8, 0, 16), "Jaw": (-10, 0, 0), "ArmL": (-20, 0, 0), "ForeL": (-14, 0, 0),
        "ArmR": (14, 0, 0), "WingL": (0, -14, 0), "WingR": (0, 14, 0), "Tail": (8, 0, 10)}
SHADE = .75
SKIN = K.fur((196, 250, 104), (104, 202, 54), (40, 122, 60), (16, 62, 52))
TOP, HIDE, LOW, MOSS, NIGHT = SKIN(.45), SKIN(), SKIN(-.40), SKIN(-.75), SKIN(-1.05)
SILVER, STEEL = ((252, 253, 255), (214, 222, 242), (150, 160, 196)), ((206, 214, 236), (166, 176, 206), (112, 122, 160))
EYE_DARK, PIT = ((24, 82, 96), (14, 54, 66), (8, 32, 42)), ((8, 34, 44), (6, 24, 34), (4, 16, 24))
GLASS = [((150, 232, 120), (108, 202, 92), (64, 150, 70)), ((184, 244, 176), (146, 224, 150), (92, 172, 116)), ((206, 250, 232), (174, 238, 218), (116, 190, 180)), ((236, 254, 255), (212, 246, 250), (152, 206, 218))]
LIGHT = (90, 230, 255)
SHINE = (LIGHT,) * 3
METAL, GREEN = ((112, 122, 162), (206, 214, 236), (250, 252, 255)), ((40, 120, 44), (124, 214, 60), (208, 255, 140))
P, HEAD_K, TILT, EYES, LOOK = A((0, -1.66, 7.28)), 1.42, 6, A((.60, -.42, .20)), X.unit((.50, -.86, .06))
LEGS = {"FL": A(((.62, -.05, 3.44), (2.30, -.92, 4.72), (3.05, -2.05, 0))), "FR": A(((-.62, -.05, 3.44), (-2.30, -.62, 4.66), (-3.05, -1.45, 0))),
        "HL": A(((.62, .72, 3.34), (2.20, 1.85, 4.62), (3.00, 2.75, 0))), "HR": A(((-.62, .72, 3.34), (-2.20, 2.15, 4.62), (-3.00, 3.35, 0)))}
ARMS = {"L": (A((.62, -1.22, 6.20)), A((2.35, -1.55, 7.42)), [(2.95, -2.75, 8.10), (2.90, -4.15, 7.30), (2.15, -4.95, 5.55)]),
        "R": (A((-.62, -1.22, 6.20)), A((-2.35, -2.05, 6.05)), [(-3.10, -3.15, 6.62), (-3.10, -4.45, 5.70), (-2.30, -5.10, 3.95)])}
CHEST = F.curve([(0, 1.05, 3.30), (0, .35, 3.42), (0, -.28, 4.10), (0, -.78, 5.05), (0, -1.12, 6.10), (0, -1.32, 6.72)], 10)
THICK = np.interp(np.linspace(0, 1, 11), [0, .2, .42, .62, .82, 1], [.58, .74, .56, .48, .62, .42])
BELLY = F.curve([(0, .85, 3.30), (0, 1.8, 3.30), (0, 2.9, 3.16), (0, 4.0, 3.32), (0, 4.95, 3.92), (0, 5.45, 4.72)], 7)
WIDE = np.interp(np.linspace(0, 1, 8), [0, .3, .55, .8, 1], [.62, .98, .96, .66, .26])
RING, AXIS = A((0, -1.27, 6.56)), X.unit((0, -.30, .95))    # the collar
FEEL = F.curve([(.20, -.24, .56), (.40, -.42, 1.10), (.72, .10, 1.55), (1.02, 1.10, 1.62), (1.22, 1.95, 1.30)], 6)
PANES = (((.40, .20, 5.05), (3.05, 2.30, 9.60), 1.22, (.15, -1, .30)), ((.42, .45, 4.75), (4.85, 2.60, 6.65), 1.10, (.10, -1, .35)))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Halo", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .52, .30, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a triangle that stands on its point
    skull=[(.30, -.12, .42, .20, .36, .10), (.02, -.36, .54, .26, .50, .13), (-.22, -.58, .52, .19, .42, .12), (-.44, -.66, .42, .13, .26, .08), (-.56, -.60, .26, .09, .15, .05)],
    cheek=[(-.36, (.06, .24), -.56, -.22, .06), (-.10, (.08, .40), -.50, -.02, .09), (.14, (.08, .40), -.34, .08, .09)])


def head(b, clay):
    f = b.head
    K.skull(f, HIDE, rows=HEAD["skull"])
    K.cheeks(f, HIDE, rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, LOW, EYE_DARK, PIT, fall=-15, slant=-12, s=1.44)
    K.brow(f, SILVER, ((.05, -.70, .24), (.24, -.66, .42), (.62, -.46, .60), (1.10, .04, .80)), .135, .090)
    clay.tube("Head", [f.at(p) for p in ((0, -.68, .20), (0, -.56, .56), (0, -.18, .78), (0, .30, .94))], [(.07, .05), (.11, .12), (.11, .12), (.04, .05)], f.R @ A((0, -.8, .6)), TOP)                 # a crest
    f.add((0, -.56, -.50), (.075, .05, .10), tone=SHINE, part="HeadGlow", bev=0)
    clay.lock("HeadFace", [f.at(p) for p in ((.13, -.50, -.40), (.20, -.62, -.54), (.15, -.66, -.70))], (0, -1, 0), .09, .07, (STEEL,), slim=(1, .7), twin=True)
    M.prong(clay, "Jaw", [f.at(p) for p in ((.17, -.36, -.46), (.38, -.64, -.62), (.28, -.84, -.94), (.04, -.80, -1.12))], (1, .5, .2), .13, .16, (STEEL, SILVER, SILVER), 6, (.9, 1, .9, .66, .36, .08), twin=True)
    M.prong(clay, "Jaw", [f.at(p) for p in ((.26, -.22, -.38), (.50, -.38, -.62), (.44, -.52, -.92))], (0, 1, .3), .09, .11, (STEEL, SILVER), 4, (1, .9, .6, .1), twin=True)
    line = [f.at(p) for p in FEEL]                          # feelers with two lamps and a drop of light
    clay.tube("EarL", line, [(.10, .10), (.09, .09), (.09, .10), (.08, .12), (.07, .13), (.06, .11), (.04, .06)], (0, 0, 1), TOP, twin=True)
    clay.tube("EarLGlow", [line[-1] + (line[-1] - line[-2]) * q for q in (-.10, .05, .20, .30)], [(.05, .05), (.12, .12), (.12, .12), (.05, .05)], (0, 0, 1), SHINE, twin=True)


def body(clay):
    M.bent(clay, "Body", CHEST, [(q, q * 1.02) for q in THICK], (1.0, 0, 0), [LOW, LOW, HIDE, HIDE, HIDE, HIDE, HIDE, HIDE, TOP, TOP])
    clay.tube("Body", [(.20, .35, 3.42), (.62, .34, 3.44), (.98, .30, 3.62)], [(.60, .40), (.62, .40), (.34, .26)], (0, 0, 1), LOW, twin=True)                        # the roots of the legs
    clay.tube("Body", [(.10, -1.02, 6.00), (.46, -1.16, 6.18), (.74, -1.22, 6.24)], [(.34, .34), (.40, .38), (.28, .28)], (0, 0, 1), HIDE, twin=True)                  # and of the arms
    g = np.cross(AXIS, (1.0, 0, 0))
    for i in range(12):                                     # a collar of blades, large and small in turns
        t = math.radians(30 * i + 15)
        d, q = A((1.0, 0, 0)) * math.cos(t) + g * math.sin(t), 1.0 if i % 2 else .58
        M.thorn(clay, "Body", [RING + d * .50, RING + d * (.68 + .52 * q) + AXIS * .16 * q, RING + d * (.70 + 1.05 * q) + AXIS * .42 * q], AXIS, .21 * (.7 + .3 * q), (STEEL, SILVER) if i % 2 else (HIDE, TOP), slim=(1, .7))
    # the belly: one piece that swells from ring to ring, light in every gap
    line, size, tone = [], [], []
    for i in range(7):
        a, z = BELLY[i], BELLY[i + 1]
        for t, q in ((.0, .80), (.16, 1.02), (.66, 1.04), (.86, .84)):
            w = WIDE[i] * (1 - t) + WIDE[i + 1] * t
            line.append(a + (z - a) * t)
            size.append((w * q, w * q * .95))
            tone.append({.66: LOW, .86: NIGHT}.get(t, HIDE))
    line.append(BELLY[-1])
    size.append((WIDE[-1] * .7, WIDE[-1] * .7))
    M.bent(clay, "Tail", line, size, (1.0, 0, 0), tone)
    for i in range(1, 7):
        d = X.unit(BELLY[i + 1] - BELLY[i])
        M.bent(clay, "TailGlow", [BELLY[i] - d * .09, BELLY[i] + d * .02], [(WIDE[i] * .90, WIDE[i] * .86)] * 2, (1.0, 0, 0), SHINE)


def limbs(clay):
    for tag, (h, k, f) in LEGS.items():
        away = X.unit((k - h) * (1, 1, 0))
        M.thigh(clay, "Leg" + tag, h, k, .40, (TOP, HIDE, LOW, LOW), ridge=False)
        M.shin(clay, "Shin" + tag, h, k, f - away * .16, .34, (HIDE, HIDE, MOSS, NIGHT), (STEEL, SILVER), spikes=((.58, 1.1), (.76, .9)), reach=.84, claws=((-34, 1), (34, 1)))
    for t, (s, e, _) in ARMS.items():                       # the upper arm with its teeth; the scythe on it is a thing
        d, u, n = M.axes(s, e, (0, 0, 1))
        long = np.linalg.norm(e - s)
        clay.tube("Arm" + t, [s - d * .20, s + d * long * .14, s + d * long * .50, s + d * long * .86, e], [(.30, .32), (.38, .46), (.40, .56), (.28, .32), (.22, .24)], u, [LOW, HIDE, HIDE, LOW])
        for q, k in ((.26, .7), (.43, 1.0), (.60, .8), (.77, .55)):
            p = s + d * long * q - u * .34
            M.thorn(clay, "Arm" + t, [p, p - u * .34 * k + d * .04, p - u * .62 * k + d * .16], n, .16 * k + .03, (STEEL, SILVER), slim=(1, .66))
        for x in (1, -1):
            clay.tube("Arm" + t + "Glow", [s + d * long * q + n * x * w for q, w in ((.24, .34), (.46, .39), (.68, .34))], [(.05, .05), (.08, .06), (.05, .05)], n * x, SHINE, n=4)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    limbs(clay)
    b.panes = [M.wing(clay, "WingL", r, t, w, u, GLASS, SILVER, SHINE) for r, t, w, u in PANES]


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    silver, steel, green = Me.metal((244, 248, 255), (142, 152, 190)), Me.metal((196, 206, 230), (92, 100, 140)), Me.metal((178, 252, 76), (52, 142, 46))
    K.spark(b, f.at(EYES), f.R @ LOOK, .060)
    b.solid("HeadGlow", [F.gem(f.at((0, -.64, .52)), f.R @ A((0, -.8, .5)), 4, .24, .085, .10)], LIGHT)
    # plates down the chest with a stone each, green plates with a thorn down the back
    for i, k in ((3, .80), (5, .84), (7, .96)):
        p, t, _ = F.along(CHEST, i)
        t = X.unit(t)
        front = np.cross(t, (1.0, 0, 0))
        front = front if front[1] < 0 else -front
        for o, metal in ((front, METAL), (-front, GREEN)):
            q = p + o * (THICK[i] * 1.02 + .03)
            put("Body", X.plate(q + t * .38 * k, o, -t, .46 * k, .80 * k, metal, .10, .22, ridge=o is not front, rivets=False))
            if o is front:
                ring, stone = M.gem(q + o * .10, o, .15 * k, LIGHT, METAL)
                put("Body", ring)
                put("BodyGlow", stone)
            else:
                put("Body", X.claw([q, q + o * .30 - t * .06, q + o * .58 - t * .26], .15 * k, (206, 214, 236)))
    b.solid("Body", [Me.hoop(RING, AXIS, .60, .13, .14, 12)], silver)
    b.solid("BodyGlow", [Me.hoop(RING + AXIS * .03, AXIS, .73, .035, .05, 12, bevel=1)], LIGHT)
    # a plate on every ring of the belly, two swords of light at its end
    for i in range(7):
        d = BELLY[i + 1] - BELLY[i]
        u = X.unit(np.cross((1.0, 0, 0), d))
        r = (WIDE[i] + WIDE[i + 1]) / 2
        put("Tail", X.plate(BELLY[i] + d * .10 + u * (r * .98 + .02), u - X.unit(d) * .05, d, r * .50, .66 * np.linalg.norm(d), METAL if i % 2 == 0 else GREEN, .09, .16, rivets=False))
    for s in (1, -1):
        cut, fire = C.sword(BELLY[-1] + (.08 * s, -.05, -.05), BELLY[-1] + (.72 * s, .75, 1.35), (0, 1, -.5), .20, .07, s)
        b.solid("Tail", [cut], silver)
        b.solid("TailGlow", [fire], LIGHT)
    # the scythes: a hinge, a silver back, a whole blade of light, two green bands
    for tag, (sh, e, sweep) in ARMS.items():
        d = X.unit(e - sh)
        up = np.cross(d, (0, -1.0, 0))
        up = X.unit(up if up[2] > 0 else -up)
        n = np.cross(d, up)
        b.solid("Fore" + tag, [Me.drum(e, n, .36, .32), Me.bolt(e + n * .34, n, .15), Me.bolt(e - n * .34, -n, .15)], silver)
        path = [e] + [A(p, float) for p in sweep]
        far = lambda q: np.linalg.norm(q[0] - (sh - (0, 0, 2.2)), axis=1).mean()                                  # noqa: E731, B023
        one, two = (Me.blade(path, [.30, .62, .60, .42, 0], .15, n, 9, x, .34) for x in (1, -1))
        cut, fire = two if far(two[1]) > far(one[1]) else one
        b.solid("Fore" + tag, [fire], silver)
        b.solid("Fore" + tag + "Glow", [cut], LIGHT)
        c = F.curve(path, 9)
        b.solid("Fore" + tag, [I.band(c[i], c[i + 1] - c[i - 1], (.17, .36 if i < 3 else .40), .16, .05, 6) for i in (1, 3)], green)
        long = np.linalg.norm(e - sh)
        put("Arm" + tag, X.plate(sh + d * long * .20 + up * .52, up, d, .28, .74 * long, METAL, .10, .20, rivets=False))
    # legs: silver plates on thigh and shin, a stud on the knee
    for tag, (h, k, e) in LEGS.items():
        d, u, _ = M.axes(h, k, (0, 0, 1))
        put("Leg" + tag, X.plate(h + d * .40 + u * .42, u, d, .27, 1.20, METAL, .10, .16, rivets=False))
        away = X.unit((k - h) * (1, 1, 0))
        d, o, _ = M.axes(k, e - away * .16, away)
        put("Shin" + tag, X.plate(k + d * .36 + o * .27, o, d, .22, 1.55, METAL, .10, .22, rivets=False))
        q = X.unit(X.unit(k - h) - d)
        put("Shin" + tag, X.stud(k + q * .36, q, .14, "silver", 6))
    # an eye of light near the tip of every wing
    for surf in b.panes:
        p, R = M.around(surf, 17, 34)
        n = R[:, 2]
        for part, s in (("WingL", F.bare([Me.drum(p, n, .44, .10, 8)]).paint(lambda c, k: np.tile(A((18, 74, 48.0)), (len(c), 1)))),
                        ("WingLGlow", F.bare([Me.hoop(p, n, .33, .05, .13, 8, 22.5, bevel=1), F.gem(p, n, 2, .26, .09, .14)]).paint(lambda c, k: np.tile(A(LIGHT, float), (len(c), 1))))):
            M.both(b, part, s)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
