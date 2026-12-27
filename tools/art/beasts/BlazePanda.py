"""BlazePanda (Mythic): a fire panda as heavy as a gorilla. It stands on its burning fists, shoulders high and rump low, red fur in layers like armour on back
and shoulders, a cream mask with burning brows, and a great ringed tail.
MOVE: it rises on its hind legs and beats its fists together before the chest (0 to 0.7 s), roars standing with both arms thrown wide (0.7 to 1.5 s), then
drops and hammers both fists into the ground (1.5 to 1.9 s).
EFFECT: at the clap both fists burst into tall flames at FistL and FistR (255, 214, 80 to 236, 110, 50); at the landing two flat rings of blocky fire run out from
the fists and meet, with a spray of sparks; Brow burns higher during the roar."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, horn, hull, loft, mix  # noqa: E402

RED, FLAME, RUST = (232, 98, 44), (255, 142, 62), (150, 44, 34)
CREAM, SHADE, DARK, WINE = (255, 240, 220), (226, 176, 150), (74, 26, 36), (112, 40, 46)
LIGHT, MOUTH = (255, 214, 80), (140, 28, 40)
COAT = [(0, (120, 30, 32)), (.45, RED), (1, (255, 172, 84))]
MASK = [(0, (214, 140, 108)), (.5, CREAM), (1, (255, 252, 244))]


def fur(c, n):
    return mix(mix(RED, FLAME, np.clip(n[:, 2], 0, 1) * .7), RUST, np.clip(-n[:, 2] + .1, 0, 1) * .85)


def dark(c, n):
    return mix(mix(DARK, WINE, np.clip(n[:, 2] + .2, 0, 1)), (44, 14, 24), np.clip(-n[:, 2], 0, 1) * .7)


def leg(b, tag, hip, knee, hock, foot, r, tris, **paw):
    up, low, claws = F.limb(hip, knee, hock, foot, r, tris, top=(.3, .4), **paw)
    s, k = np.sign(hip[0]), np.array(knee, float)
    up.paint(fur if tag[0] == "F" else dark)
    b.leg(tag, hip, knee, up, low.paint(dark))
    b.solid("Shin" + tag, claws, CREAM)
    if tag[0] == "F":                                       # a wrist guard with studs of light
        w = np.array(hock, float)
        b.put("Shin" + tag, G.strap(low, w * .52 + k * .48, (0, 0, 1), .46, [(0, (54, 22, 30)), (1, (120, 50, 48))], G.GOLD, .10, 10), studs=False)
    if tag[0] == "F":                                       # the coat ends over the elbow in a ragged cuff of fur
        h = np.array(hip, float)
        for i, (t, long) in enumerate(((.84, .95), (.36, 1.15))):
            m = h + (k - h) * t
            ring = [m + (s * .45, .75, 0), m + (s * .80, .25, 0), m + (s * .80, -.35, 0), m + (s * .2, -.85, 0), m + (-s * .5, -.6, 0)]
            b.put("Leg" + tag, Hr.fur(up, [ring], (0, .25, -1), long, 5, COAT, seed=3 + i), studs=False)


def fist(b, tag, hock, foot):
    """fire round the wrist: three flames that lean back and out, a heart of light in each"""
    s, w = np.sign(foot[0]), np.array(hock, float)
    b.part("Fist" + tag, "Shin" + tag, "face")
    b.part("Fist" + tag + "Glow", "Shin" + tag, "glow", glow=LIGHT)
    for at, way, long, wide in (((s * .52, .16, -.02), (s * .55, .35, 1), 2.05, .52), ((s * .10, .52, -.05), (s * .1, .75, 1), 1.80, .48), ((s * .42, -.42, -.12), (s * .6, -.15, 1), 1.35, .36)):
        root = w + at
        shells, hearts = E.flame(root, way, (0, 1, 0) if abs(way[0]) > .3 else (1, 0, 0), long, wide, .22, 1)
        b.solid("Fist" + tag, shells, E.tone(root, long))
        b.solid("Fist" + tag + "Glow", hearts, LIGHT)
    for i in range(4):                                      # knuckles that glow through
        x = (2 * i / 3 - 1) * .55
        b.solid("Fist" + tag + "Glow", [F.gem((foot[0] + x, foot[1] - .62 + .10 * x * x, .56), (0, -.8, .6), 4, .15, .09, .06, 45)], LIGHT)
    b.spot("Fist" + tag[1], w + (s * .2, .1, .3), "Shin" + tag)


def build():
    b = F.Beast("BlazePanda", "Mythic", 7.2, 7.6)
    b.part("Body", None, "part", "breathe", (0, .2, 3.1))
    body = F.skin([loft([(0, -2.05, 4.00), (0, -1.45, 4.00), (0, -.6, 3.70), (0, .4, 3.18), (0, 1.2, 2.74), (0, 1.95, 2.52)],
                        [(.86, .80, .80), (1.28, 1.0, 1.12), (1.40, 1.0, 1.26), (1.30, .88, 1.10), (1.16, .82, .92), (.70, .58, .58)], 8, square=.88),
                   *both(blob((.96, -1.20, 4.36), (.76, .96, .74)), blob((.74, 1.35, 2.75), (.56, .80, .66)))], 220, .065, 2, True).paint(fur)
    body.c = [np.array(dark(q.mean(0)[None], F.normal(q)[None])[0]) if F.normal(q)[2] < -.35 else c for q, c in zip(body.q, body.c)]
    b.put("Body", body)
    # layers of fur over back and shoulders, the hind ones first
    coat = body
    for i, y in enumerate((1.0, .30, -.40, -1.10)):
        z = np.interp(y, (-1.45, -.6, .4, 1.2), (5.2, 4.8, 4.1, 3.6))
        ln = [(0, y, z), (.60, y - .05, z - .12), (1.15, y - .10, z - .55), (1.42, y - .10, z - 1.25), (1.38, y - .05, z - 1.80)]
        layer = Hr.fur(body, [ln], (0, 1, -.42), 1.28 + .12 * i, 4, COAT, both=True, seed=7 + i, thick=.42)
        coat = coat + layer
        b.put("Body", layer, studs=False)

    # ---- a champion's belt with a sun of fire on it
    sash, sun = G.split(G.belt(coat, (0, .66, 3.0), (0, 1, -.30), .52, [(0, (70, 20, 34)), (1, (150, 36, 52))], G.GOLD, light=LIGHT, jewels=(68, -68)), LIGHT)
    b.put("Body", sash, studs=False)
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    b.put("BodyGlow", sun, studs=False)

    front, hind = ((.70, .88), .60, .60), ((.64, .88), .52, .44)
    fl, fr = ((1.80, -1.45, 2.05), (1.80, -1.98, 1.02), (1.84, -2.26)), ((-1.80, -1.05, 2.05), (-1.80, -1.32, 1.02), (-1.84, -1.58))
    leg(b, "FL", (1.36, -1.35, 3.60), *fl, front, (150, 260), w=1.72, l=1.66, h=.78, toes=4, claw=1.2)
    leg(b, "FR", (-1.36, -1.35, 3.60), *fr, front, (150, 260), w=1.72, l=1.66, h=.78, toes=4, claw=1.2)
    leg(b, "HL", (.98, 1.45, 2.65), (1.30, .85, 1.50), (1.26, 1.60, .82), (1.30, 1.36), hind, (120, 220), w=1.30, l=1.42, h=.52, toes=4, claw=1.0)
    leg(b, "HR", (-.98, 1.45, 2.65), (-1.30, 1.05, 1.50), (-1.26, 1.92, .82), (-1.30, 1.70), hind, (120, 220), w=1.30, l=1.42, h=.52, toes=4, claw=1.0)
    fist(b, "FL", fl[1], fl[2])
    fist(b, "FR", fr[1], fr[2])

    # ---- head: broad, short muzzle, a mask of cream
    H = E.Frame((0, -2.75, 4.35), 1.55, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .25, 0))))
    skull = hull([(.52, .45, .60), (.56, -.34, .66), (.82, .0, .26), (.78, -.48, .06), (.60, .42, -.34), (.54, -.55, -.26)], True)
    muzzle = hull([(.32, -.42, .36), (.22, -1.02, .24), (.28, -1.18, .12), (.38, -1.10, -.04), (.38, -1.02, -.20), (.26, -1.18, -.16), (.50, -.5, -.22)], True)
    bridge = hull([(.18, -.38, .70), (.14, -1.0, .32), (.22, -.92, .18), (.30, -.38, .44)], True)
    brow = hull([(.10, -.60, .48), (.16, -.86, .46), (.70, -.62, .68), (.84, -.22, .78), (.76, -.44, .46), (.14, -.78, .32), (.44, -.14, .70)])
    cheek = hull([(.52, -.72, .0), (.92, -.26, .12), (1.0, .02, -.22), (.72, -.50, -.42), (.44, -.4, -.14)])
    head = F.skin(H(skull, muzzle, bridge, *both(brow, cheek)), 270, .048, 1, True).paint(fur)
    look = (0, 1, 0)
    head.mark([F.window(H.at((.34, -.8, -.08)), H.to(look), p, deep=2.2, size=H.k) for p in ([(-.36, -.34), (.24, -.34), (.52, .02), (.26, .16), (-.12, .12), (-.36, .30)],)], CREAM, least=.02)       # muzzle and cheeks
    head.mark([F.window(H.at((.34, -.8, .62)), H.to((0, .8, -.55)), [(-.16, -.10), (.36, .0), (.30, .16), (-.10, .10)], deep=1.2, size=H.k)], CREAM)                                                       # brow spots
    head.mark(F.stroke(H.at((.5, -.7, .0)), H.to((-.55, .8, -.1)), [(-.02, .18), (.06, -.12), (.10, -.44)], (.30, .20, .05), size=H.k, deep=1.2), WINE)                                                         # tear streaks
    E.maw(head, H, (0, 0, -1), MOUTH, .55)
    E.eyes(b, head, H, (.42, -.68, .24), (-.46, .87, -.18), (44, 10, 22), LIGHT, RUST, 1.0)
    b.put("Head", head)
    b.solid("Head", H(hull([(.17, -1.04, .34), (.20, -1.14, .22), (.10, -1.26, .14), (.10, -1.24, .02), (.16, -1.02, .16)], True)), (46, 16, 26))
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*both(horn([(.29, -1.06, -.10), (.32, -1.14, -.32), (.29, -1.06, -.54)], .095, 5, 3, up=(0, 1, 0), full=.5)), *E.row((.38, -.92, -.15), (.46, -.60, -.17), 3, (.20, .16), .065), *E.row((.06, -1.17, -.12), (.17, -1.16, -.12), 2, (.14, .16), .05)), (255, 250, 236))
    hinge = (0, -.28, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 27)
    jaw = F.skin(J(hull([(.48, -.14, -.20), (.46, -.24, -.58), (.30, -1.00, -.24), (.28, -1.06, -.40), (.20, -.94, -.62), (.52, -.50, -.28)], True)), 130, .042, 1, True).paint(lambda c, n: mix(CREAM, SHADE, np.clip(.4 - n[:, 2], 0, 1)))
    E.maw(jaw, H, E.tongue_way(27), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.21, -.98, -.28), (.22, -1.04, -.08), (.20, -.97, .10)], .085, 5, 3, up=(0, 1, 0), full=.5)), *E.row((.30, -.82, -.26), (.42, -.50, -.24), 3, (.18, .14), .06, 1)), (255, 250, 236))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", J(loft([(0, -.24, -.16), (0, -.58, -.14), (0, -.90, -.20)], [(.26, .08), (.23, .07), (.10, .04)], 6)), LIGHT)
    # brows that burn
    b.part("Brow", "Head", "face")
    for s in (1, -1):
        root = H.at((.50 * s, -.42, .72))
        shells, hearts = E.flame(root, (s * .62, .55, .80), (s, 0, -.5), 1.45, .27, .24, 1)
        b.solid("Brow", shells, E.tone(root, 1.4))
        b.solid("HeadGlow", hearts, LIGHT)
    # cheeks: long fur that frames the face
    line = [H.at(p) for p in ((.62, -.10, .66), (.86, -.06, .22), (.92, -.08, -.20), (.70, -.20, -.50), (.36, -.24, -.66))]
    ruff, _ = Hr.row(head, line, lambda p, n: np.array((np.sign(p[0]) * .45, .9, -.5)), 5, 1.0, MASK, both=True, seed=2, lift=.8, curl=.02, thick=.44, sizes=(1.0, .8, .92))
    b.put("Head", ruff, studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(H.at((.62 * s, .12, .58))))
        ear = hull([(.42, .10, .54), (.82, .12, .36), (.44, .34, .50), (.80, .34, .34), (.66, .16, 1.12), (.98, .18, .98), (1.08, .22, .62), (.70, .32, 1.04), (1.0, .32, .86)])
        inner = hull([(.52, .04, .60), (.82, .06, .44), (.70, .08, .98), (.94, .10, .86), (.98, .12, .64), (.70, .20, .70)])
        b.put("Ear" + tag, F.bare(H(ear if s > 0 else flip(ear))).paint(dark), studs=False)
        b.solid("Ear" + tag, H(inner if s > 0 else flip(inner)), CREAM)
        if s > 0:
            ring, drop = G.split(G.place(G.earring(.42, light=LIGHT), H.at((1.02, .16, .62)), (.4, -1, 0)), LIGHT)
            b.put("EarL", ring, studs=False)
            b.part("EarLGlow", "EarL", "glow", glow=LIGHT)
            b.put("EarLGlow", drop, studs=False)

    # ---- tail: thick, ringed, its end on fire
    b.part("Tail", "Body", "part", "swish", (0, 1.9, 2.75))
    b.part("TailFace", "Tail", "face")
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = F.curve([(0, 1.7, 2.65), (.15, 2.75, 2.60), (.80, 3.75, 3.10), (1.20, 3.95, 4.35), (.85, 3.55, 5.35)], 12)
    fat = np.interp(np.arange(13), [0, 3, 7, 10, 12], [.42, .66, .80, .70, .40])
    for i in range(6):                                      # ring by ring, each ends in a skirt of fur that lies over the next one
        j, col = 2 * i, (RUST, CREAM, RED, CREAM, RED, CREAM)[i]
        piece = F.bare([loft(line[j:j + 3], [fat[j] * .94, fat[j + 1], fat[j + 2] * .96], 8, (1, 0, 0))]).paint(lambda c, n: np.array(col, float) * (.86 + .16 * n[:, 2:]))
        b.put("Tail", piece)
        p, d, side = F.along(line, j + 1)
        up = np.cross(side, d)
        if i in (0, 5):
            continue
        ring = [p + (side * math.cos(a) + up * math.sin(a)) * fat[j + 1] for a in np.linspace(0, 2 * math.pi, 7)]
        ln = np.linalg.norm(line[j + 2] - line[j]) * 1.15
        b.put("Tail", Hr.fur(piece, [ring], tuple(d), ln, 6, [(0, np.array(col) * .72), (.5, col), (1, np.clip(np.array(col) * 1.12, 0, 255))], seed=i, lift=1.1), studs=False)
    end, d, side = F.along(line, 12)
    shells, hearts = E.flame(end - d * .30, d, side, 1.7, .46, .22, 2)
    b.solid("TailFace", shells, E.tone(end, 1.6))
    b.solid("TailGlow", hearts, LIGHT)
    b.part("Embers", "Tail", "glow", "orbit", tuple(end + d * .4), LIGHT)   # embers that circle the burning end
    b.solid("Embers", [F.gem(end + d * h + np.array((math.sin(a), math.cos(a), 0)) * q, (math.cos(a), math.sin(a), .6), 2, z, z * .5, z * .4, 45) for a, h, q, z in ((.4, .2, .95, .16), (2.5, .8, .85, .12), (4.4, 1.2, .70, .10))], LIGHT)

    b.spot("Mouth", H.at((0, -1.0, -.4)), "Jaw")
    b.spot("Brow", H.at((0, -.4, 1.2)), "Head")
    b.spot("TailTip", end + d * .8, "Tail")
    return b
