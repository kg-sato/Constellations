"""DialTriceratops, version B "all blocks": the sun beast of an old temple. Heavy shoulders and a high back in one closed piece with dark saddles in its colour, a narrow head with a beak of
ivory, two long horns and a short one with blue light between their pieces. Finely cut are only its things: the sundial that is its frill, the small sun, the cloth of honour with its
crystals, plates, cuffs, and the row of bones on back and tail.
    python tools/art/turn.py tools/art/beasts_form/B/DialTriceratops.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "DialTriceratops", "slit", 1.0, 1.0, 3.3, .12
FACE = 6.6
CLOSE = [("ShinFL", 4.8, 12, 50), ("Body", 7.6, 8, 90), ("Body", 8.0, 14, 160), ("Head", 5.6, 6, 90)]
POSE = {"LegFL": (20, 0, 0), "ShinFL": (-14, 0, 0), "LegFR": (-20, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (14, 0, 0), "LegHR": (20, 0, 0), "Head": (8, 0, 14), "Jaw": (-12, 0, 0), "Tail": (0, 0, 16)}
SHADE = .75
SKIN = K.fur((178, 248, 208), (96, 212, 158), (34, 128, 108), (16, 70, 66))
TOP, HIDE, LOW, NIGHT, MOSS = SKIN(.34), SKIN(), SKIN(-.40), SKIN(-.80), SKIN(-.62)
IVORY = ((255, 253, 240), (244, 234, 208), (190, 174, 146))
HORN = [H.three(c) for c in ((112, 134, 146), (156, 174, 176), (204, 208, 194), (240, 232, 210), (255, 253, 244))]
PIT, GUM, TONGUE = ((18, 34, 48), (14, 28, 40), (10, 20, 28)), ((160, 60, 104), (126, 44, 84), (86, 28, 58)), ((250, 134, 162), (236, 104, 140), (180, 66, 100))
BONE = ((255, 253, 240), (250, 244, 228), (204, 194, 178))
LIGHT, ROYAL = (44, 118, 255), ((18, 40, 116), (38, 84, 196), (120, 170, 255))
P, HEAD_K, HINGE = A((0, -2.62, 3.72)), 1.92, (0, -.20, -.26)
SIGHT, EYES = X.unit((.62, -.78, .10)), A((.475, -.58, .16))
LEGS = {"FL": ((1.14, -1.40, 2.95), (1.42, -1.62, 1.72), (1.40, -2.16), .58), "FR": ((-1.14, -1.40, 2.95), (-1.42, -1.10, 1.72), (-1.40, -1.24), .58),
        "HL": ((1.06, 1.60, 3.05), (1.34, 1.18, 1.82), (1.32, 1.78), .60), "HR": ((-1.06, 1.60, 3.05), (-1.34, 1.42, 1.82), (-1.32, 2.18), .60)}
BACK = [(0, 2.70, 3.22), (0, 2.10, 3.38), (0, 1.30, 3.50), (0, .30, 3.48), (0, -.80, 3.42), (0, -1.65, 3.42), (0, -2.25, 3.45)]
ROUND = [(.74, .62, .60), (1.22, .98, .92), (1.56, 1.26, 1.20), (1.60, 1.36, 1.38), (1.62, 1.36, 1.38), (1.48, 1.26, 1.24), (1.14, 1.02, 1.02)]
TAIL, THICK = F.curve([(0, 2.35, 3.25), (.05, 3.3, 2.95), (.30, 4.2, 2.62), (.70, 5.0, 2.75)], 8), np.linspace(.68, .12, 9)
LONGHORN = [(.36, -.26, .44), (.62, -.80, .98), (.72, -1.48, 1.12), (.66, -2.10, 1.50)]


def prepare(b, clay):
    every = lambda m, c: True                                                                                   # noqa: E731
    H.clear(b, keep={"Body": lambda m, c: m[2] > 2.45, "LegFL": every, "LegFR": every, "Tail": every}, whole=("BodyGlow", "GlowLegFL", "GlowLegFR", "Frill", "FrillGlow", "Shadow", "Sun", "SunGlow"))
    for tag, s in (("FL", 1), ("FR", -1)):                  # the plates lie on the new legs, not in them
        for n in ("Leg" + tag, "GlowLeg" + tag):
            X.shift(b, n, every, (.22 * s, -.06, 0))
    p = b.pet.parts["Frill"]
    p.uvs = [False] * len(p.faces)                          # the back of the dial is smooth too
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 10, HINGE, 25)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .40, .23, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, HIDE, rows=H.CERATOPS["skull"], wide=.98)
    K.cheeks(f, HIDE, "heavy", wide=.98, long=.80)
    K.lips(f, TOP, rows=H.CERATOPS["lip"], wide=.98, gum=GUM)
    K.jaw(j, HIDE, rows=H.CERATOPS["jaw"], wide=1.0)
    H.beak(f, j, IVORY, PIT, wide=.96)
    clay.tube("Body", [f.at(p) for p in ((0, .92, -.10), (0, .40, -.05), (0, .05, -.02))], [(1.28, 1.16), (1.12, 1.06), (.88, .86)], (0, 0, 1), HIDE)      # the neck
    f.add((0, -.62, -.215), (.31, .34, .02), tone=GUM, twin=False, bev=0)
    j.add((0, -.56, -.270), (.33, .34, .02), tone=GUM, bev=0)
    clay.tube("JawFace", [j.at(p) for p in ((0, -.30, -.26), (0, -.62, -.21), (0, -.92, -.24))], [(.36, .08), (.34, .09), (.15, .04)], j.R @ A((0, 0, 1.0)), TONGUE)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, TOP, NIGHT, PIT, fall=-17, slant=-16, s=1.20)
    K.brow(f, TOP, ((.06, -.94, .40), (.22, -.80, .46), (.50, -.50, .54), (.74, -.08, .58)), .130, .09)
    H.charged(f, LONGHORN, .215, 7, (2, 3, 4), HORN[:1] + HORN + HORN[-1:], LIGHT, twin=True, up=(1, 0, .2), grow=2.4)
    H.charged(f, [(0, -.86, .26), (0, -1.12, .66), (0, -1.12, 1.04)], .175, 4, (1, 2), HORN[1:], LIGHT)
    H.horn(f, ((.58, .06, -.20), (.96, .14, -.32), (1.16, .15, -.50), (1.24, .10, -.72)), (0, 1, 0), .155, HORN[1:], slim=(1, .84, .54, .06))      # horns of the cheeks
    H.teeth(f, "HeadFace", (.35, -.84, -.20), (.46, -.44, -.28), 4, .15, .054, BONE)


def sculpt(b, clay):
    head(b, clay)
    H.barrel(clay, BACK, ROUND, (TOP, TOP, HIDE, HIDE, LOW, IVORY), stripe=(MOSS, MOSS, MOSS, HIDE, LOW, IVORY), broad=.42)
    fine = [A(TAIL[i // 2]) if i % 2 == 0 else A(TAIL[i // 2]) * .5 + A(TAIL[i // 2 + 1]) * .5 for i in range(17)]
    calm, dark = H.round8(TOP, HIDE, IVORY), H.round8(MOSS, MOSS, IVORY)
    H.line(clay, [("Tail", 0, 16)], fine, [float(np.interp(i / 2, range(9), THICK)) for i in range(17)], [dark if i % 4 == 2 else calm for i in range(16)])
    for tag, (h, k, f, r) in LEGS.items():
        H.pillar(clay, tag, h, k, f, r, (TOP, HIDE, HIDE, LOW), IVORY, angles=(-46, 0, 46), nails=1.45, deep=1.08)


def gear(b, clay):
    f = b.head
    X.LEAN[0] = 2
    K.spark(b, f.at(EYES), f.R @ SIGHT, .046)
    for tag, (h, k, (x, y), r) in LEGS.items():             # royal cuffs with a stone
        s, z = 1 if tag[1] == "L" else -1, 1.22 if tag[0] == "F" else 1.28
        t = (z - .15) / (k[2] - .15)
        c = A((x * (1 - t) + k[0] * t, y * (1 - t) + k[1] * t, z))
        b.put("Shin" + tag, X.cuff(c - (r * .88, r * .95, .21), c + (r * .88, r * .95, .21), ROYAL, "gold", .10, .06, stitches=False, buckle=False, rivets=tag[0] == "F"), studs=False)
        o = A((0, -1.0, 0)) if tag[0] == "F" else A((s, 0, 0.0))
        at = c + o * (r * (.95 if tag[0] == "F" else .88) + .13)
        gold = X.tones("gold")
        b.put("Shin" + tag, X.rings([X.ring_of(8, at + o * h_, X.unit(np.cross((0, 0, 1.0), o)), A((0, 0, 1.0)), q) for h_, q in ((-.06, .23), (.04, .24), (.08, .18))], [gold[0], gold[2], gold[1]]), studs=False)
        b.put("GlowShin" + tag, K.stone(at + o * .09, o, .13, LIGHT, (LIGHT,) * 3), studs=False)
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
