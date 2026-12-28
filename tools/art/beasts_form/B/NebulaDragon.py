"""NebulaDragon, version B "all blocks": the example for skin wings, scales and long limbs. Neck and tail are one turned block for each stretch of a curved line, with a shield
in front (or below), scales on the sides and a thorn on the ridge. A wing is an arm of beams, four fingers of tapering bars and a skin of overlapping planks between them that
goes from night to pink; its hollow edge is made of steps. Horns are square pieces, each thinner and turned to the next. Finely cut are only its things: the silver plates on
shoulders, haunches and shins, the star on its breast and the stone on its brow.
    python tools/art/turn.py tools/art/beasts_form/B/NebulaDragon.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "NebulaDragon", "slit", 1.0, 1.0, 4.4, .09
FACE = 4.6
CLOSE = [("ShinFL", 4.4, 12, 50), ("Body", 6.4, 16, 145), ("Neck", 4.6, 6, 60), ("WingL", 6.8, 6, 0), ("Tail2", 4.8, 14, 60)]
POSE = {"LegFL": (26, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-24, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Neck": (8, 0, 14), "Head": (8, 0, 14), "Jaw": (-10, 0, 0),
        "Tail": (0, 0, 16), "Tail2": (0, 0, 18), "WingL": (0, -24, 0), "WingR": (0, 24, 0)}
SHADE = .75
SKIN = K.fur((180, 142, 252), (98, 62, 190), (54, 32, 126), (30, 18, 80))
TOP, HIDE, LOW, NIGHT = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.88)
SILVER = ((244, 244, 255), (208, 208, 234), (144, 140, 192))
STEEL = ((196, 194, 226), (152, 148, 198), (104, 98, 158))
BONE = ((255, 252, 250), (242, 238, 248), (188, 180, 212))
GUM = ((176, 48, 140), (142, 34, 114), (98, 22, 84))
PIT = ((30, 14, 60), (22, 10, 46), (16, 8, 36))
GLOW = (255, 120, 244)
SHINE = (GLOW,) * 3
NEBULA = [((58, 34, 138), (50, 28, 122), (38, 20, 98)), ((88, 38, 164), (76, 32, 146), (58, 24, 118)), ((128, 42, 184), (112, 38, 168), (86, 28, 136)), ((172, 48, 196), (154, 44, 184), (118, 34, 150)),
          ((216, 74, 208), (196, 62, 200), (152, 46, 164)), ((250, 124, 216), (236, 104, 210), (190, 78, 182)), ((255, 176, 232), (252, 156, 226), (214, 118, 198))]
METAL = ((112, 124, 168), (204, 214, 240), (246, 248, 255))
P, HEAD_K, TILT, HINGE, GAPE = A((0, -3.05, 7.10)), 1.34, 8, A((0, -.30, -.20)), 25
LOOK, EYES = X.unit((.54, -.83, .14)), A((.42, -.74, .23))
LEGS = {"FL": ((.98, -1.3, 3.2), (1.38, -.92, 1.96), (1.24, -1.72, .86), (1.24, -2.10)), "FR": ((-.98, -1.3, 3.2), (-1.38, -.58, 1.92), (-1.24, -1.14, .84), (-1.24, -1.46)),
        "HL": ((.80, 1.75, 3.05), (1.10, 1.24, 1.86), (1.06, 2.34, 1.10), (1.10, 2.10)), "HR": ((-.80, 1.75, 3.05), (-1.10, 1.04, 1.86), (-1.06, 1.94, 1.06), (-1.10, 1.64))}
NECK = F.curve([(0, -1.55, 3.85), (0, -2.12, 4.75), (0, -2.10, 5.65), (0, -2.35, 6.45), (0, -2.95, 6.95)], 8)
TAIL = F.curve([(0, 2.2, 3.0), (.12, 3.3, 2.72), (.52, 4.4, 2.22), (1.12, 5.3, 2.05), (1.62, 6.05, 2.45), (1.72, 6.45, 3.25)], 12)
# the wing, as tools/creature_bones.py knows it: its joints are measured from these places, so they must stay
ROOT, ELBOW, WRIST = A((.45, -.75, 3.85)), A((2.05, .35, 5.35)), A((2.75, -.55, 7.05))
TIPS = [[WRIST, (3.9, -.25, 8.35), (5.35, .75, 8.75)], [WRIST, (4.25, .55, 7.35), (5.75, 1.95, 6.85)], [WRIST, (3.95, 1.25, 6.25), (5.0, 2.95, 5.0)], [WRIST, (3.15, 1.45, 5.35), (3.7, 3.35, 3.7)]]
INNER, SIDE = [ELBOW, (1.75, 1.45, 4.5), (1.75, 2.85, 3.35)], [ROOT, (.62, .55, 3.75), (.72, 1.75, 3.45)]


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .36, .20, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=HIDE, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))        # noqa: E731
    horn = lambda q, pts, up, r, tones, part=None, twin=True, slim=(1, .84, .66, .46, .24): clay.horn(part or q.part, [q.at(p) for p in pts], q.R @ A(up, float), r * HEAD_K, tones, slim=slim, twin=twin)      # noqa: E731
    # masses: skull, the long snout in three steps, the roof of the mouth
    one((0, .02, .18), (.48, .46, .36))
    one((0, -.02, .57), (.32, .40, .07), (6, 0, 0), TOP)
    one((0, -.88, .16), (.215, .54, .20))
    one((0, -1.04, -.02), (.285, .66, .095), (0, 0, 0), LOW)
    one((0, -1.62, .06), (.235, .26, .15), (0, 0, 0), HIDE, bev=.05)
    one((0, -.98, -.122), (.215, .70, .02), (0, 0, 0), GUM, bev=0)
    # a ridge of scales from the brow to the nose, the front one under the next
    for i, (y, z, w) in enumerate(((-1.42, .27, .115), (-1.16, .33, .125), (-.90, .39, .135), (-.64, .47, .15), (-.38, .57, .17))):
        one((0, y, z), (w, .19, .045), (17, 0, 0), TOP if i % 2 else HIDE)
    # the nose: two raised rims with a dark hole each, a small horn over each of them
    two((.155, -1.74, .20), (.085, .14, .070), (10, -12, 9), TOP, bev=.035)
    two((.165, -1.885, .185), (.040, .02, .034), (10, -12, 9), PIT, bev=0)
    horn(f, ((.14, -1.64, .22), (.175, -1.46, .37), (.180, -1.22, .46)), (0, 0, 1), .055, (STEEL, BONE), slim=(1, .55))
    # lips: the upper one rises over the fang and falls to the corner of the mouth; wrinkles above it
    bar((.200, -1.86, .0), (.275, -1.48, .03), (1, -.2, 0), .075, .050, TOP, bev=.03)
    bar((.275, -1.52, .0), (.345, -.62, -.10), (1, 0, 0), .070, .050)
    bar((.250, -1.60, -.075), (.330, -.52, -.165), (1, 0, 0), .025, .040, GUM, bev=0)
    for i in range(3):
        bar((.245 + .012 * i, -1.34 + .20 * i, .07), (.165, -1.22 + .20 * i, .30 + .02 * i), (1, 0, .3), .045, .035, TOP if i % 2 == 0 else HIDE, bev=0)
    # cheek bone, cheek, jaw muscle, temple
    bar((.30, -1.02, .05), (.66, -.22, .12), (.8, -.5, .2), .085, .10, TOP)
    bar((.34, -.84, -.09), (.64, -.04, -.10), (1, -.3, 0), .12, .11)
    two((.51, -.04, -.22), (.12, .30, .16), (18, 0, 0), LOW)
    two((.50, -.08, .30), (.12, .32, .20), (0, 0, -6), LOW)
    f.coat((.62, .0, -.02), (1, 0, 0), (0, 1, -.15), 3, 2, .17, .32, (HIDE, LOW))
    # the eye under two heavy brows
    e = K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE)
    K.eye_blocks(e, HIDE, LOW, NIGHT, PIT, fall=-17, slant=-13, s=.98)
    bar((.10, -1.00, .35), (.62, -.38, .57), (.1, -.5, 1), .090, .080, TOP, bev=.03)
    bar((.17, -.76, .49), (.72, -.10, .72), (.1, -.4, 1), .100, .070, HIDE)
    two((.38, -.20, .53), (.20, .30, .10), (6, 16, 0), LOW)
    # horns: a great pair that sweeps back, a second pair below, thorns on the cheeks
    great = F.curve([(.36, .06, .50), (.62, .62, .92), (.78, 1.35, 1.12), (.66, 2.15, 1.62)], 6)
    horn(f, great, (0, -.4, 1), .200, (STEEL, SILVER, SILVER, BONE, BONE, BONE), slim=(1, .90, .78, .62, .44, .24))
    for i in (1, 2, 3):                                     # growth rings
        a, z = great[i], great[i] + (great[i + 1] - great[i]) * .16
        f.bar(a, z, (0, -.4, 1), .200 * (1.06 - .11 * i), .200 * (1.06 - .11 * i), STEEL, twin=True, bev=0)
    horn(f, ((.50, .16, .18), (.86, .66, .30), (1.06, 1.20, .24), (1.06, 1.68, .48)), (0, 0, 1), .135, (STEEL, SILVER, BONE), slim=(1, .72, .36))
    horn(f, ((.58, .0, -.14), (.86, .36, -.22), (.96, .78, -.14)), (0, 0, 1), .095, (STEEL, BONE), slim=(1, .5))
    # the jaw hangs open, a tongue of light in it, a horn under the chin and one on each corner
    j.add((0, -.92, -.33), (.21, .66, .090), tone=LOW)
    j.add((0, -.36, -.32), (.35, .26, .13), tone=LOW)
    j.add((0, -1.58, -.31), (.165, .15, .11), tone=HIDE, bev=.05)
    j.add((.225, -.98, -.27), (.05, .58, .07), (0, 0, -7), HIDE, twin=True)
    j.add((0, -.96, -.232), (.190, .60, .02), tone=GUM, bev=0)
    j.add((0, -.70, -.165), (.145, .40, .035), (-3, 0, 0), SHINE, part="JawGlow", bev=0)
    j.add((0, -1.22, -.165), (.105, .18, .030), (7, 0, 0), SHINE, part="JawGlow", bev=0)
    horn(j, ((0, -1.46, -.36), (0, -1.50, -.68), (0, -1.32, -.94)), (0, 1, 0), .095, (STEEL, BONE), twin=False, slim=(1, .5))
    horn(j, ((.24, -.68, -.36), (.31, -.58, -.62), (.34, -.34, -.84)), (0, 1, 0), .085, (STEEL, BONE), slim=(1, .5))
    # teeth
    horn(f, ((.200, -1.72, -.02), (.205, -1.76, -.24), (.200, -1.74, -.44)), (0, -1, 0), .066, (BONE,), "HeadFace", slim=(1, .5))
    horn(j, ((.125, -1.60, -.24), (.130, -1.63, -.04), (.128, -1.60, .12)), (0, -1, 0), .056, (BONE,), "JawFace", slim=(1, .5))
    f.add((.065, -1.86, -.13), (.038, .028, .065), tone=BONE, twin=True, part="HeadFace", bev=0)
    for i in range(6):
        f.add((.265 + .015 * i, -1.52 + .17 * i, -.175), (.028, .050, .095 - .009 * i), (0, 0, -5), BONE, twin=True, part="HeadFace", bev=0)
    for i in range(5):
        j.add((.190 + .019 * i, -1.40 + .18 * i, -.190), (.027, .050, .080 - .008 * i), (0, 0, -6), BONE, twin=True, part="JawFace", bev=0)


def neck_tail(clay):
    thick = np.linspace(.74, .50, 9)
    for i in range(8):
        a, z = A(NECK[i]), A(NECK[i + 1])
        d = X.unit(z - a)
        up = np.cross((1.0, 0, 0), d)                       # to the ridge of the neck
        up = up if up[1] > 0 else -up
        r, m = thick[i], (a + z) / 2
        clay.bar("Neck", a, z, up, r * .80, r * .98, HIDE if i % 2 else LOW, cut=(-.10, 1.12), bev=.08)
        clay.bar("Neck", a, z, up, r * .98, r * .70, LOW if i % 2 else HIDE, cut=(-.05, 1.05), bev=.022)
        # shields down the throat, the upper one over the lower one
        clay.add("Neck", m - up * r * .98 + d * .05, (r * .62, .30, .10), tone=SILVER, bev=.04, R=np.stack([A((1.0, 0, 0)), X.unit(d - up * .20), np.cross((1.0, 0, 0), X.unit(d - up * .20))], 1))
        clay.add("Neck", m - up * r * 1.05 + d * .02, (r * .40, .20, .08), tone=BONE, bev=0, R=np.stack([A((1.0, 0, 0)), X.unit(d - up * .20), np.cross((1.0, 0, 0), X.unit(d - up * .20))], 1))
        for g, w in ((50, .20), (92, .22)):                 # scales on its sides
            o = A((math.sin(math.radians(g)), 0, 0)) + up * math.cos(math.radians(g))
            clay.hair("Neck", m + A((o[0] * r * .98, 0, 0)) + up * (o @ up) * r * .96 + d * .22, o, -d, w * 1.5, .44, TOP if (i + (g > 60)) % 2 else HIDE, 13, .05)
        if i:
            q = .70 - .05 * i
            clay.lock("NeckGlow" if i % 2 else "Neck", [m + up * r * .85, m + up * (r + .34 * q) - d * .16 * q, m + up * (r + .80 * q) - d * .44 * q], (1, 0, 0), .24 * q, .088 if i % 2 else .070, (SHINE,) if i % 2 else (STEEL, BONE), slim=(1, .5))
    # ---- the tail
    rad = np.linspace(.50, .13, 13)
    clay.add("Tail2", TAIL[6], (rad[6] * .95,) * 3, (20, 30, 10), LOW, bev=.05)
    for i in range(12):
        a, z = A(TAIL[i]), A(TAIL[i + 1])
        d = X.unit(z - a)
        x = X.unit(np.cross(d, (0, 0, 1.0)))
        up, r, m, part = np.cross(x, d), rad[i], (a + z) / 2, "Tail" if i < 6 else "Tail2"
        clay.bar(part, a, z, up, r * .98, r * .74, HIDE if i % 2 else LOW, cut=(-.08, 1.10), bev=.06)
        clay.bar(part, a, z, up, r * .74, r * .98, LOW if i % 2 else HIDE, cut=(-.04, 1.04))
        clay.bar(part, a, z, up, r * .58, r * .16, SILVER if i % 2 else STEEL, cut=(.04, .94), lift=-r * .98)
        if i < 9:
            for s in (1, -1):
                o = X.unit(x * s + up * .45)
                clay.hair(part, m + o * r * .96 - d * .20, o, d, r * .86, .44, TOP if i % 2 else HIDE, 13, .045, twin=False)
        q = .60 - .032 * i
        clay.lock(part, [m + up * r * .85, m + up * (r + .30 * q) + d * .20 * q, m + up * (r + .68 * q) + d * .55 * q], x, .24 * q, .065, (STEEL, BONE), slim=(1, .5))
    e, d = A(TAIL[12]), X.unit(A(TAIL[12]) - A(TAIL[11]))
    x = X.unit(np.cross(d, (0, 0, 1.0)) if abs(d[2]) < .95 else (1.0, 0, 0))
    for s in (1, -1):                                       # the blade at its end: two wings of silver, light between them
        clay.lock("Tail2", [e - d * .25, e + d * .10 + x * s * .40, e + d * .62 + x * s * .34], np.cross(x, d), .15, .05, (STEEL, BONE), slim=(1, .6))
    clay.lock("Tail2Glow", [e - d * .10, e + d * .55, e + d * 1.0, e + d * 1.34], np.cross(x, d), .17, .085, (SHINE,), slim=(1, .64, .28))


def body(b, clay):
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    clay.add("Body", (0, -.80, 3.35), (.74, 1.20, .78), tone=NIGHT, bev=0)
    clay.add("Body", (0, 1.20, 3.12), (.62, 1.20, .52), tone=NIGHT, bev=0)
    ring = (NIGHT, NIGHT, HIDE, HIDE, LOW, LOW)
    for y, z, rx, rz, long, tilt in ((-1.86, 3.50, .92, .96, .34, -4), (-1.25, 3.42, 1.05, 1.05, .37, 0), (-.58, 3.32, 1.07, 1.05, .37, 3), (.08, 3.24, .95, .90, .36, 4), (.72, 3.16, .84, .73, .36, 3),
                                     (1.32, 3.12, .83, .69, .34, 0), (1.92, 3.10, .88, .72, .32, -4), (2.40, 3.02, .64, .54, .22, -8)):
        clay.ring("Body", (0, y, z), rx, rz, long, ring, tilt, thick=.15)
    # the foot of the neck, breast, muscles before the shoulder
    clay.add("Body", (0, -1.62, 3.98), (.80, .50, .50), (-30, 0, 0), LOW, bev=.08)
    two((.62, -1.98, 3.30), (.34, .26, .52), (6, 0, 16), TOP, bev=.07)
    two((.86, -1.40, 3.86), (.26, .60, .24), (-14, 26, 0), HIDE, bev=.06)
    # shields from the breast to the belly
    for (y, z), w, way in (((-2.10, 3.92), .50, (0, -1, .20)), ((-2.20, 3.42), .56, (0, -1, -.05)), ((-2.02, 2.92), .60, (0, -1, -.45)), ((-1.62, 2.50), .60, (0, -.5, -1)), ((-1.02, 2.30), .56, (0, -.1, -1)),
                           ((-.36, 2.30), .50, (0, 0, -1)), ((.28, 2.38), .44, (0, .1, -1)), ((.90, 2.46), .40, (0, .1, -1))):
        n = X.unit(way)
        t = X.unit(np.cross((1.0, 0, 0), n))
        clay.add("Body", (0, y, z), (w, .33, .12), tone=SILVER, bev=.04, R=np.stack([A((1.0, 0, 0)), t, n], 1))
    # the ragged edge of the night on its back, scales on the flank and the croup, thorns along the ridge
    for i in range(7):
        clay.hair("Body", (.90 - .02 * i, -.72 + .42 * i, 3.80 - .06 * i), (1, 0, .40), (0, .30, -1), .27, .40 + .20 * (i % 2), NIGHT, 6)
    clay.coat("Body", (1.02, -.62, 3.10), (1, 0, -.10), (0, 1, -.10), 3, 4, .26, .42, (TOP, HIDE, HIDE, LOW), lift=12, thick=.05)
    clay.coat("Body", (0, 1.70, 3.80), (0, .2, 1), (0, 1, -.22), 4, 2, .26, .42, (LOW, HIDE), lift=12, thick=.05, twin=False)
    for i, y in enumerate((-.95, -.35, .28, .90, 1.50, 2.10)):
        z, q = (4.30, 4.24, 4.04, 3.80, 3.74, 3.66)[i], (.95, 1.0, .9, .78, .72, .62)[i]
        clay.lock("BodyGlow" if i % 2 else "Body", [(0, y, z - .20), (0, y + .20 * q, z + .34 * q), (0, y + .62 * q, z + .74 * q)], (1, 0, 0), .25 * q, .095 if i % 2 else .078, (SHINE,) if i % 2 else (STEEL, BONE), slim=(1, .5))


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        s, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        clay.leg(tag, h, k, w, (fx, fy), (TOP, HIDE, LOW, NIGHT, (LOW, NIGHT)), s=1.22, tuft=False)
        clay.paw("Shin" + tag, fx, fy, (-.38, -.127, .127, .38), .115, LOW, BONE, GUM, wide=.47, long=1.02, high=1.05, hook=1.9)
        o = A(k) + (0, .34, 0) if front else A(w) + (0, .22, 0)       # a spur at the elbow or the heel
        clay.horn("Shin" + tag, [o, o + (0, .30, .10), o + (0, .60, .40)], (1, 0, 0), .115, (STEEL, BONE), slim=(1, .5))
        clay.coat("Leg" + tag, A(h) * .35 + A(k) * .65 + (.34 * s, 0, .10), (s, 0, .1), (0, .25, -1), 3, 2, .22, .36, (TOP, HIDE), lift=12, thick=.045, twin=False)


def wings(clay):
    out = X.unit(np.cross(A(TIPS[1][-1]) - WRIST, A(TIPS[3][-1]) - WRIST))
    webs = [(TIPS[0], TIPS[1]), (TIPS[1], TIPS[2]), (TIPS[2], TIPS[3]), (TIPS[3], [WRIST, *INNER]), (INNER, SIDE)]
    for i, (a, c) in enumerate(webs):
        clay.web("WingL", a, c, out, NEBULA if i < 4 else NEBULA[:5] + [NEBULA[4], NEBULA[5]])
        del clay.all[-4:]                                   # its last band, short steps across the finger ends, looks like torn bits: strips along the fingers stand there
        # stars in the skin: small squares of light that stand on a corner
        for t, u, r in (((.62, .5, .115), (.42, .28, .065)), ((.56, .52, .10), (.74, .22, .060)), ((.40, .5, .070), (.66, .48, .105)), ((.62, .5, .085),), ((.55, .5, .070),))[i]:
            at = lambda line: A([np.interp(t, np.linspace(0, 1, len(line)), A(line, float)[:, q]) for q in range(3)])        # noqa: E731, B023
            p, q = at(a), at(c)
            n = X.unit(np.cross(q - p, at(a) - A(a[0], float)))
            n = n if n @ out > 0 else -n
            d = X.unit(X.unit(q - p) + np.cross(n, X.unit(q - p)))
            m = p + (q - p) * u + n * .10 * np.linalg.norm(q - p) * math.sin(math.pi * min(t, .8)) * (1 - abs(2 * u - 1))
            clay.bar("WingLGlow", m - d * r, m + d * r, n, r, .075, SHINE, twin=True)
    # the arm in four beams with its muscle, blocks over the joints
    for a, z, r, tone in ((ROOT, (1.2, -.05, 4.75), .33, LOW), ((1.2, -.05, 4.75), ELBOW, .28, HIDE), (ELBOW, (2.45, -.1, 6.2), .25, HIDE), ((2.45, -.1, 6.2), WRIST, .21, LOW)):
        clay.bar("WingL", a, z, (0, 1, 0), r, r, tone, twin=True, bev=.06, cut=(-.08, 1.08))
    clay.bar("WingL", (.80, -.52, 4.32), (1.72, .05, 5.10), (0, -1, 0), .20, .16, TOP, twin=True, bev=.05, lift=.16)
    clay.bar("WingL", (2.12, .10, 5.55), (2.52, -.28, 6.50), (0, -1, 0), .16, .13, TOP, twin=True, bev=.04, lift=.13)
    clay.add("WingL", ELBOW, (.29, .29, .29), (20, 40, 10), LOW, twin=True, bev=.06)
    clay.add("WingL", WRIST, (.27, .27, .27), (20, 40, 10), TOP, twin=True, bev=.06)
    # fingers: tapering bars with a knuckle in the middle and a claw at the end
    for t in TIPS:
        c = A(F.curve(t, 4), float)
        for i, (a, z) in enumerate(zip(c, c[1:])):
            r = (.135, .110, .085, .060)[i]
            clay.bar("WingL", a, z, out, r, r * 1.15, TOP if i % 2 else HIDE, twin=True, cut=(-.05, 1.05))
        for t0, t1, wide in ((.70, .87, .19), (.84, .97, .115)):    # the skin runs out along the finger in two narrowing steps
            clay.bar("WingL", *(A([np.interp(k, np.linspace(0, 1, 5), c[:, q]) for q in range(3)]) for k in (t0, t1)), out, wide, .026, NEBULA[5], twin=True)
        clay.add("WingL", c[2], (.13, .13, .13), (30, 30, 0), LOW, twin=True, bev=0)
        d = X.unit(c[4] - c[3])
        clay.horn("WingL", [c[4] - d * .08, c[4] + d * .20, c[4] + d * .42 + (0, 0, -.10)], out, .078, (STEEL, BONE), slim=(1, .5), twin=True)
    clay.horn("WingL", [WRIST, (2.75, -.95, 7.35), (2.62, -1.22, 7.66), (2.50, -1.36, 7.96)], (1, 0, 0), .150, (STEEL, SILVER, BONE), slim=(1, .66, .32), twin=True)
    clay.horn("WingL", [ELBOW, (2.25, .70, 5.75), (2.35, 1.05, 6.15)], (1, 0, 0), .115, (STEEL, BONE), slim=(1, .5), twin=True)


def sculpt(b, clay):
    head(b, clay)
    neck_tail(clay)
    body(b, clay)
    legs(clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .036)
    put("HeadGlow", K.stone(f.at((0, -.42, .665)), f.R @ A((0, -.45, .9)), .11, GLOW, METAL))
    y = clay.hit("Body", (0, 0, 3.42), (0, -1, 0))[1]       # the star on its breast, set in silver
    put("Body", X.plate((0, y - .02, 3.86), (0, -1, -.04), (0, 0, -1), .40, .84, "silver", .07, .22, False))
    b.solid("BodyGlow", [F.gem((0, y - .16, 3.40), (0, -1, -.04), 4, .38, .14, .12)], GLOW)
    X.LEAN[0] = 3
    for tag, (h, k, w, _) in LEGS.items():                  # two plates over each shoulder and haunch, one on each shin
        s, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        h, k, w = (A(q, float) for q in (h, k, w))
        yy = h[1] + (.02 if front else -.06)
        x = max(abs(clay.hit("Leg" + tag, (0, yy + e, h[2] - g), (s, 0, 0))[0]) for e in (-.2, 0, .2) for g in (-.2, .1, .45))
        put("Leg" + tag, X.lames((s * (x + .04), yy, h[2] + .40), (s, 0, .10), (0, 0, -1), .44, .64, 2, "silver", .08))
        if front:
            d = X.unit(w - k)
            n = X.unit(A((0, -1.0, 0)) + d * d[1])
            put("Shin" + tag, X.plate(k + d * .10 + n * .40, n, d, .25, .72, "silver", .07, .20))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
