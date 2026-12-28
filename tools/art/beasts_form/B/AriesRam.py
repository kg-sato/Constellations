"""AriesRam, version B: the ram of the golden fleece, that breaks gates. A chest like a gate under soft square cushions of gold wool laid in courses, the head high and drawn in, the bent
nose of a ram. Its horns leave the brow outwards and wind twice round a burning star: two galaxies turned to the front. Finely cut are only its things: collar and bell, cuffs, knee plates,
the stars that travel round it.
    python tools/art/turn.py tools/art/beasts_form/B/AriesRam.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "AriesRam", "wide", 1.0, 1.0, 3.6, .12
FACE, FACE_AT = 4.6, (0, -.6, -1.0)
CLOSE = [("ShinFL", 3.6, 10, 45), ("Body", 6.4, 10, 100), ("Head", 7.0, 8, 60), ("Body", 6.4, 16, 160)]
POSE = {"LegFL": (26, 0, 0), "ShinFL": (-22, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (20, 0, 0), "LegHR": (22, 0, 0), "Head": (8, 0, 10), "Jaw": (-6, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
HIDE = K.fur((255, 249, 238), (244, 230, 214), (208, 176, 158), (150, 112, 108))
CREAM, SAND = HIDE(.45), HIDE(.05)
WOOL = [((255, 230, 122), c, (230, 146, 44)) for c in ((255, 204, 70), (252, 196, 60), (255, 212, 88), (248, 188, 54))]       # tones that lie close together
UNDER = K.fur((250, 200, 70), (236, 168, 46), (196, 118, 34), (150, 78, 28))(0)
DARK, PIT = ((112, 62, 62), (78, 40, 46), (50, 26, 32)), ((48, 22, 30), (36, 16, 24), (24, 10, 16))
HOOF = ((255, 214, 96), (232, 162, 44), (166, 96, 30))
SPIRAL = [(0, (150, 64, 36)), (.10, (232, 142, 32)), (.34, (255, 198, 52)), (.66, (255, 232, 134)), (.86, (255, 178, 158)), (1, (255, 226, 214))]
LIGHT, ROSE, METAL = (255, 72, 92), ((110, 24, 44), (206, 48, 70), (255, 130, 140)), ((226, 150, 36), (255, 200, 62), (255, 232, 138))
P, HEAD_K = A((0, -2.03, 5.45)), 1.36
LOOK, EYES = X.unit((.56, -.83, .02)), A((.44, -.64, .26))
SPINE = [(0, -1.75, 3.55), (0, -1.25, 3.45), (0, -.4, 3.40), (0, .5, 3.36), (0, 1.3, 3.34), (0, 1.95, 3.22)]
WIDE = [(.90, .95, 1.10), (1.26, 1.18, 1.24), (1.32, 1.18, 1.18), (1.26, 1.10, 1.06), (1.18, 1.04, 1.0), (.74, .70, .70)]
FRONT, HIND = ((.54, .66), .41, .32), ((.58, .84), .43, .31)
LEGS = {"FL": ((.78, -1.25, 3.00), (.92, -1.62, 1.98), (.92, -1.62, 1.12), (.94, -1.88)), "FR": ((-.78, -1.25, 3.00), (-.92, -1.10, 1.95), (-.92, -1.00, 1.12), (-.94, -1.18)),
        "HL": ((.72, 1.35, 3.00), (.88, 1.02, 2.05), (.88, 1.86, 1.26), (.90, 1.62)), "HR": ((-.72, 1.35, 3.00), (-.88, 1.25, 2.02), (-.88, 2.20, 1.28), (-.90, 2.02))}


def spiral():
    """the line of the L horn as the carved one has it, in the space of the head -> (its places, the way the wheel looks, the middle of the wheel)"""
    turn_ = math.radians(40)
    out, back = A((math.cos(turn_), -math.sin(turn_), 0)), A((math.sin(turn_), math.cos(turn_), 0))
    mid, up, t = A((1.62, .30, .20)), A((0, 0, 1.0)), np.linspace(0, 1, 26)
    a, rad = math.radians(98) + 2 * math.pi * 2.15 * t, 1.46 * (1 - t) ** .86 + .14
    wheel = mid + back * (-np.cos(a) * rad)[:, None] + up * (np.sin(a) * rad)[:, None] + out * (.62 * t ** 1.3)[:, None]
    return np.vstack([[(.20, -.16, .56), (.52, -.02, 1.02)], wheel]), out, mid


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Bell", "Star", "Lid")):
            empty(p)
    H.heads(b, clay, P, HEAD_K, 22, (0, -.24, -.26), 7)
    K.eye_place(b, b.head.at(EYES), LOOK, .33, .19, DARK[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "ram", SAND, CREAM, None, wide=1.12, high=1.08, long=.91)
    f.form([(-1.06, .24, .475, .17, .13, .04), (-1.24, .02, .335, .27, .19, .07), (-1.385, -.02, .20, .22, .16, .05)], DARK)       # the dark end of the nose
    f.add((.13, -1.412, .085), (.050, .03, .040), (0, 30, 12), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, SAND)
    K.eye_blocks(e, SAND, CREAM, DARK, PIT, fall=-17, slant=-16, s=.98)
    K.brow(f, CREAM, ((.10, -1.00, .52), (.24, -.82, .60), (.48, -.56, .66), (.72, -.16, .66)), .125, .090)
    H.leaf_ear(f, (.44, .18, .04), (1.12, .46, -.40), (.10, -1, .15), .125, (SAND, SAND, CREAM, CREAM), DARK)
    H.teeth(clay, j, ((.07, -1.15, -.13), (.19, -1.06, -.12)), -.27, .085, "JawFace", CREAM)
    # curls of wool between the horns and under the chin
    for i, (x, y, z, q) in enumerate(((0, -.16, .80, .28), (0, .24, .76, .32), (.30, .40, .50, .28))):
        H.pad(clay, "Head", f.at((x, y, z)), f.R @ A((x, .1 + y * .5, 1)), A((q, q, q * .72)) * HEAD_K, WOOL[i], along=f.R @ A((0, 1.0, 0)), twin=x > 0)
    for i, (x, y, z, q) in enumerate(((0, -.98, -.62, .20), (.17, -.70, -.62, .19), (0, -.88, -.90, .15))):
        H.pad(clay, "Jaw", j.at((x, y, z)), j.R @ A((x, -.3, -1)), A((q, q, q * .8)) * HEAD_K, WOOL[i + 1], along=j.R @ A((0, 1.0, 0)), twin=x > 0)
    # the horns: one closed piece a side that winds twice, with rings of growth
    path, out, _ = spiral()
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    s, n = s / s[-1], 25
    line, size, tones = [], [], []
    for i in range(n):
        for t, k in ((i / n, 1.0), ((i + .90) / n, .86)):
            line.append(f.at([np.interp(t, s, path[:, c]) for c in range(3)]))
            size.append(((.47 * (1 - t) ** .74 * k + .015) * HEAD_K,) * 2)
            tones.append(H.fade(SPIRAL, (i + .5) / n))
    clay.tube("Head", line, size, f.R @ out, tones[:-1], twin=True)
    b.thread = path, s, out


def body(b, clay):
    b.at = H.trunk(clay, SPINE, WIDE, (-1.55, -1.0, -.4, .25, .9, 1.55), (UNDER,) * 6)
    clay.tube("Body", [(0, -1.30, 3.90), (0, -1.72, 4.50), (0, -1.98, 5.15)], [(.92, 1.00), (.74, .84), (.56, .62)], (0, 1, .3), SAND)
    clay.tube("Body", [(0, -1.70, 4.10), (0, -2.05, 3.40), (0, -1.86, 2.70), (0, -1.30, 2.36)], [(.44, .12), (.80, .28), (.72, .28), (.30, .10)], (0, -1, 0), CREAM)
    # the fleece: courses of cushions round the barrel, every second course half a cushion further, large on the back and smaller at the hem
    for j, y in enumerate((-1.05, -.45, .15, .75, 1.35, 1.88)):
        z, rx, up, down = b.at(y)
        for i, a in enumerate((0, 36, 70, 102, 130) if j % 2 == 0 else (18, 53, 86, 117)):
            t = math.radians(a)
            o = A((math.sin(t), .10 * (y - .3), math.cos(t)))
            p = H.hit(clay, "Body", (0, y, z), o) if j else A((math.sin(t) * rx, y, z + math.cos(t) * (up if a < 90 else down)))
            q = float(np.interp(a, (0, 60, 130), (.42, .40, .34))) * (1 if y < 1.8 else .86)
            H.pad(clay, "Body", p, o, (q * 1.04, .37 + .03 * ((i + j) % 3), .30 + .03 * ((i * 2 + j) % 3)), WOOL[(i + j) % 4], twin=a > 0, bev=.52)
    # up the back of the neck and round the breast
    for i, (x, y, z, q) in enumerate(((0, -.80, 4.72, .44), (0, -1.12, 5.26, .36), (.56, -.98, 4.46, .40), (.66, -1.40, 4.94, .33), (.94, -1.36, 4.10, .40), (.90, -1.80, 3.66, .37), (.44, -2.18, 3.98, .36), (0, -2.36, 3.60, .38), (.52, -2.18, 3.26, .35), (.0, -2.22, 2.90, .33), (.92, -1.66, 3.02, .33))):
        o = X.unit(A((x * 1.2, (y + 1.2) * (1 if z < 4.3 or y < -1.3 else -.2) + (.7 if z > 4.4 and x < .6 else 0), .12)))
        H.pad(clay, "Body", (x, y, z), o, (q * 1.04, q, .32), WOOL[i % 4], along=(0, .25, 1), twin=x > 0, bev=.52)
    for i, (y, z, q) in enumerate(((2.22, 3.46, .36), (2.50, 3.14, .32), (2.62, 2.78, .24))):
        clay.add("Tail", (0, y, z), (q, q * .80, q * .84), (-34, 0, 0), WOOL[i], bev=.30 * q)


def legs(b, clay):
    for tag, places in LEGS.items():
        r = FRONT if tag[0] == "F" else HIND
        H.leg(clay, tag, *places, r, (CREAM, SAND), (DARK, DARK), HOOF, (.92, 1.05, .58))
        s, h, k = 1 if tag[1] == "L" else -1, A(places[0], float), A(places[1], float)
        for i, (t, y, q) in enumerate(((.02, -.34, .36), (.10, .32, .40), (.52, .02, .36))):       # wool that hangs over shoulder and thigh
            p = H.hit(clay, "Leg" + tag, h * (1 - t) + k * t + (0, y * r[0][1] * 1.5, 0), (s, 0, 0))
            H.pad(clay, "Leg" + tag, p, (s, 0, .08), (q * .96, q * .90, .24), WOOL[(i + 1) % 4], along=(0, 0, 1), twin=False, bev=.52)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _s12_zodiac as Z
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .034)
    # ---- a plate of gold with a stone of light on its brow
    b.solid("Head", H.seat(f, F.gem((0, -.62, .66), (0, -.60, .80), 4, .44, .20, .12), lift=.06), METAL[1])
    b.solid("HeadGlow", H.seat(f, F.gem((0, -.66, .72), (0, -.60, .80), 4, .28, .12, .12), lift=.06), LIGHT)
    # ---- the light of the galaxies: a thread along each horn, a burning star in its middle, small ones on its arms
    path, s, out = b.thread
    _, thread = Z.ribbed(path, .47, 26, .10, 6, out, .95, .15, .74, .10, side=out, out=.98)
    mid = spiral()[2]
    for q in (1, -1):
        m = A((q, 1, 1))
        b.solid("HornGlow", H.seat(f, thread if q > 0 else F.flip(thread)), LIGHT)
        w, hub = X.unit(f.R @ (out * m)), f.at((mid + out * .62) * m)
        b.solid("HornGlow", [F.gem(hub + w * .20, w, 8, .50 * HEAD_K, .21 * HEAD_K, .22), F.gem(hub + w * .12, w, 4, .80 * HEAD_K, .13 * HEAD_K, .10, 22)], LIGHT)
        for i in (4, 8, 12, 16, 20):
            b.solid("HornGlow", [F.gem(f.at(path[i] * m) + w * (.47 * (1 - s[i]) ** .74 * HEAD_K + .03), w, 4, .27 - .008 * i, .085, .08)], LIGHT)
    # ---- Aries on both flanks: a bent line of four stars on the fleece
    lines, stars, _ = Z.sky(H.Ground(clay, "Body"), (0, .55, 3.62), (-1, 0, .0), [(-1.10, -.28, 1.3), (-.70, .16, 1.6), (.45, .42, 1.3), (1.30, -.10, 1.1)], [(0, 1), (1, 2), (2, 3)], 1.0, .09, .25, step=.18, lift=.07)
    b.solid("BodyGlow", lines + stars, LIGHT)
    # ---- the red collar with its gold rims, from which the bell hangs
    put("Body", H.band(clay, ("Body",), (0, -1.72, 4.40), (0, -.42, .90), .32, (ROSE[1], METAL[1], METAL[2]), .10, .05, near=1.25)[0])
    # ---- rose cuffs with gold rims on all legs, knee plates with a stone in front
    for tag, (h, k, w, foot) in LEGS.items():
        k = A(k, float)
        cuff, at = H.band(clay, ("Shin" + tag,), (foot[0], foot[1] + .20, .88), (0, 0, 1), .34, (ROSE[1], METAL[1], METAL[2]), .07, .05, near=.8)
        put("Shin" + tag, cuff)
        for s in (-1, 1):
            p, o = at((s, -.4, 0))
            put("Shin" + tag, X.stud(p, o, .07, "gold", 5))
        if tag[0] == "F":
            y = min(H.hit(clay, n + tag, (k[0] + e, 0, k[2] + d), (0, -1, 0))[1] for n in ("Shin", "Leg") for d in (-.3, -.1, .1) for e in (-.12, .12))
            put("Shin" + tag, X.plate((k[0], y - .03, k[2] + .30), (0, -1, .10), (0, 0, -1), .30, .72, "gold", .09, .20, ridge=False, rivets=False), *X.jewel((k[0], y - .11, k[2] - .02), (0, -1, .05), .13, LIGHT, ROSE, 8, long=1.3))


if __name__ == "__main__":
    H.main(sys.modules[__name__])
