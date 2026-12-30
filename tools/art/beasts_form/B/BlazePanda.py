"""BlazePanda, version B "all blocks": a fire panda as heavy as a gorilla. It stands on its burning fists, shoulders high and rump low; a broad short face with a cream mask, a ruff of long
locks, red fur in four rows over the back, forearms like pillars, a great ringed tail in one piece whose rings lie one over the next. The flames stay as they were cut. Finely cut are only its
things: the belt with its suns, wrist guards, the ring in its ear.
    python tools/art/turn.py tools/art/beasts_form/B/BlazePanda.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "BlazePanda", "round", 1.0, 1.0, 3.2, .12
FACE = 5.0
CLOSE = [("ShinFL", 5.0, 12, 50), ("Body", 7.0, 8, 90), ("Tail", 6.0, 14, 150), ("Head", 4.6, 6, 90)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (10, 0, 16), "Jaw": (-12, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
FUR, WINE = K.fur((255, 172, 92), (234, 108, 52), (164, 54, 38), (104, 28, 32)), K.fur((146, 66, 66), (96, 38, 46), (62, 22, 34), (38, 12, 22))
TOP, RED, RUST = FUR(.42), FUR(), FUR(-.50)
DARK, DEEP = WINE(), WINE(-.60)
MILK = K.fur((255, 240, 214), (250, 220, 184), (214, 158, 126), (150, 96, 84))
CREAM, PALE = MILK(-.05), MILK(.25)
PIT, GUM = ((40, 12, 20), (32, 9, 16), (22, 6, 12)), ((168, 48, 58), (134, 32, 44), (92, 20, 32))
BONE = ((255, 253, 242), (250, 242, 226), (206, 188, 178))
LIGHT, FIRE = (255, 214, 80), (255, 84, 32)
P, HEAD_K, HINGE = A((0, -2.75, 4.35)), 1.55, (0, -.28, -.22)
SIGHT, EYES = X.unit((.52, -.85, .12)), A((.44, -.66, .22))
LEGS = {"FL": ((1.36, -1.35, 3.60), (1.80, -1.45, 2.05), (1.80, -1.98, 1.02), (1.84, -2.26)), "FR": ((-1.36, -1.35, 3.60), (-1.80, -1.05, 2.05), (-1.80, -1.32, 1.02), (-1.84, -1.58)),
        "HL": ((.98, 1.45, 2.65), (1.30, .85, 1.50), (1.26, 1.60, .82), (1.30, 1.36)), "HR": ((-.98, 1.45, 2.65), (-1.30, 1.05, 1.50), (-1.26, 1.92, .82), (-1.30, 1.70))}
TAIL = F.curve([(0, 1.7, 2.65), (.15, 2.75, 2.60), (.80, 3.75, 3.10), (1.20, 3.95, 4.35), (.85, 3.55, 5.35)], 12)
FAT = np.interp(np.arange(13), [0, 3, 7, 10, 12], [.42, .66, .80, .70, .40])


def prepare(b, clay):
    top = b.pet.parts["Head"].pivot[2] + .6
    H.clear(b, keep={"HeadGlow": lambda m, c: m[2] > top}, whole=("FistFL", "FistFLGlow", "FistFR", "FistFRGlow", "Brow", "TailFace", "TailGlow", "Embers"))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 4, HINGE, 27)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .40, .23, DEEP[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, RED)
    K.skull(f, RED, "cat", wide=1.18, high=1.04, long=1.0)
    K.cheeks(f, CREAM, "cat", wide=1.20)
    K.lips(f, PALE, "cat", wide=1.10, long=1.02)
    K.jaw(j, CREAM, "cat", wide=1.10, long=1.0)
    one((0, -.70, -.240), (.24, .40, .02), (0, 0, 0), GUM, bev=0)
    j.add((0, -.62, -.250), (.24, .36, .02), tone=GUM, bev=0)
    j.add((0, -.44, -.200), (.20, .24, .035), (-3, 0, 0), (LIGHT,) * 3, part="JawGlow", bev=0)
    j.add((0, -.78, -.200), (.15, .13, .032), (7, 0, 0), (LIGHT,) * 3, part="JawGlow", bev=0)
    one((0, -1.12, .10), (.15, .09, .085), (0, 0, 0), DARK, bev=.045)
    two((.07, -1.215, .095), (.032, .02, .030), (0, 45, 0), PIT, bev=0)
    one((0, -.62, .465), (.10, .26, .05), (34, 0, 0), TOP, bev=.03)
    # the eye in a dark field from which a streak runs down the cheek; a brow of cream
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, RED), RED, CREAM, DARK, PIT, fall=-17, slant=-16, s=1.12)
    clay.lock("Head", [f.at(p) for p in ((.545, -.72, .02), (.60, -.66, -.14), (.60, -.60, -.32))], f.R @ A((.6, -.8, 0)), .115 * HEAD_K, .035 * HEAD_K, (DARK,), slim=(1, .60), twin=True)
    K.brow(f, CREAM, ((.05, -.98, .34), (.22, -.84, .46), (.52, -.56, .60), (.80, -.20, .64)), .135, .10)
    # teeth
    H.horn(f, ((.25, -1.02, -.10), (.27, -1.08, -.32), (.255, -1.00, -.54)), (0, -1, 0), .090, (BONE,), "HeadFace", slim=(1, .78, .12), n=4)
    H.horn(j, ((.18, -.93, -.32), (.19, -.99, -.08), (.18, -.92, .12)), (0, -1, 0), .080, (BONE,), "JawFace", slim=(1, .78, .12), n=4)
    H.teeth(f, "HeadFace", (.35, -.88, -.20), (.44, -.56, -.24), 3, .17, .058, BONE)
    H.teeth(j, "JawFace", (.27, -.78, -.27), (.35, -.46, -.27), 3, .16, .054, BONE, up=1)
    # the ruff: long locks that frame the face and lie back along the neck
    for i, (p, long) in enumerate((((.60, -.02, .54), .80), ((.72, -.04, .22), .98), ((.76, -.06, -.10), 1.02), ((.68, -.10, -.38), .98), ((.42, -.14, -.52), .86))):
        o = X.unit((p[0], -.1, p[2] - .05))
        q = f.at(p)
        clay.lock("Head", [q - f.R @ o * .10, q + f.R @ (o * .50 + A((0, .80, -.10))) * long * .62, q + f.R @ (o * .62 + A((0, 1.0, -.30))) * long * 1.10], f.R @ o, .30, .11, (CREAM, PALE), slim=(1, .72), twin=True)
    H.ear(clay, "EarL", f, (.56, .14, .50), (.18, -.98, .05), ((-.14, .0), (.26, -.10), (.46, .16), (.38, .50), (.10, .64), (-.10, .36)), (DARK, CREAM), thick=.06)


def body(clay):
    tones = (RED, RED, RED, RED, DARK, DARK)
    for y, z, w, up, down in ((-2.02, 4.02, .96, .84, .84), (-1.50, 4.08, 1.46, 1.12, 1.12), (-.85, 3.90, 1.56, 1.14, 1.24), (-.10, 3.50, 1.42, 1.02, 1.18), (.65, 3.10, 1.32, .92, 1.06), (1.35, 2.76, 1.20, .86, .94), (1.90, 2.60, .92, .70, .74)):
        clay.ring("Body", (0, y, z + (up - down) / 2), w, (up + down) / 2, .36, tones, -20)
    clay.tube("Body", [(.40, -2.06, 4.40), (.60, -2.10, 3.90), (.60, -1.86, 3.36), (.44, -1.44, 3.00)], [(.28, .12), (.48, .24), (.46, .24), (.30, .12)], (.25, -1, -.2), RED, twin=True)      # the breast
    if getattr(K, "VOXEL", 0):                              # without its ruff the head needs a neck to stand on
        clay.tube("Body", [(0, -.90, 3.95), (0, -1.70, 4.22), (0, -2.45, 4.36), (0, -2.90, 4.40)], [(1.30, 1.10), (1.22, 1.06), (1.04, .94), (.80, .74)], (0, 0, 1), RED)
    # four rows of broad locks over the back, the hind one first
    for i, (y, z, rx, rz) in () if getattr(K, "VOXEL", 0) else enumerate(((1.00, 2.98, 1.26, .92), (.25, 3.40, 1.36, 1.00), (-.50, 3.80, 1.50, 1.12), (-1.25, 4.10, 1.46, 1.12))):
        clay.strands("Body", (0, y, z), rx, rz, range(-96 + 16 * (i % 2), 97, 32), 1.34, .50, ((RED, TOP), (RUST, RED)), back=(0, 1, -.50), curl=((.14, .0, .52), (.0, .02, .48)), slim=(1, .72), thick=.08)


def tail(clay):
    p, s, tone = [], [], []
    for i in range(6):                                      # each ring swells to its end and lies over the next one
        a, m, z = (A(TAIL[2 * i + k]) for k in (0, 1, 2))
        for q, k in ((a, .84 if i else 1), (m, 1.02), (m * .25 + z * .75, 1.14)):
            p.append(q)
            s.append((float(np.interp(2 * i + (0, 1, 1.75)[len(p) % 3 - 1], np.arange(13), FAT)) * k,) * 2)
        tone += [(RUST, CREAM, RED, CREAM, RED, CREAM)[i]] * 3
    clay.tube("Tail", [*p, A(TAIL[12])], [*s, (.34, .34)], (1, 0, 0), tone, cut=.45)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    tail(clay)
    for tag, (h, k, w, (x, y)) in LEGS.items():
        front = tag[0] == "F"
        clay.leg(tag, h, k, w, (x, y), (TOP, RED, DARK, DARK, (DARK, DARK)) if front else (DARK, DARK, DARK, DARK, (DARK, DARK)), s=1.86 if front else 1.42, tuft=False)
        H.dye(clay, "Shin" + tag, [DARK])
        s = 1 if tag[1] == "L" else -1
        if front:                                           # the coat ends over the elbow in broad locks
            for i, a in enumerate((20, 75, 130)):
                o = A((math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), 0))
                H.fringe(clay, "Leg" + tag, A(k) * .62 + A(h) * .38 + o * (.62, .74, .66)[i], o, 1.12 - .08 * (i % 2), .44, (RED, TOP), flow=(0, .22, -1), pieces=2, twin=False)
            clay.paw("Shin" + tag, x, y, (-.51, -.17, .17, .51), .155, DARK, BONE, wide=.68, long=1.30, high=1.35, hook=2.4)
        else:
            clay.paw("Shin" + tag, x, y, (-.39, -.13, .13, .39), .120, DARK, BONE, wide=.52, long=1.15, high=1.1, hook=2.0)


def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .042)
    H.back(b)
    gold = X.tones("gold")
    sash, pts = H.girdle(clay, .62, .26, (gold[0], gold[2], (126, 32, 48)), thick=.14, off=.10)       # the belt over the coat, a sun on its ridge and on each flank
    put("Body", sash)
    for i in (0, 3, 10):
        p, d = pts[i]
        if i == 0:
            p, d = A((0, p[1], p[2] + .02)), A((0, 0, 1.0))
        put("Body", X.rings([X.ring_of(8, p + d * h, X.unit(np.cross((0, 1.0, 0), d)), A((0, 1.0, 0)), r) for h, r in ((-.06, .30), (.05, .31), (.10, .24))], [gold[0], gold[2], gold[1]]))
        put("BodyGlow", K.stone(p + d * .10, d, .17, LIGHT, (LIGHT,) * 3))
    for tag in ("FL", "FR"):                                # wrist guards with a stone of fire
        _, k, w, _ = (A(q) for q in LEGS[tag])
        o = k * .48 + w * .52
        c = A((o[0], o[1], 1.55))
        put("Shin" + tag, X.cuff(c - (.60, .62, .27), c + (.60, .62, .27), "leather", "gold", .08, .07, buckle=False, rivets=False), K.stone(c + (0, -.74, 0), (0, -1, 0), .20, FIRE, gold))
    ring, drop = G.split(G.place(G.earring(.42, light=LIGHT), f.at((1.00, .12, .60)), (.4, -1, 0)), LIGHT)
    put("EarL", ring)
    put("EarLGlow", drop)
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
