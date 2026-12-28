"""RadiantLlama, version B: a qilin of the dawn, tall as a tower. Long pillars that tread on soft clouds, a high neck with gold scales down its throat, a long face with fangs and a gold
brow. Its mane is the dawn itself: four fans of long locks that a wind only it feels blows back, magenta at the root and white at the ends, some of them light; the tail is a high flame of
the same. Finely cut are only its things: armour, saddle and throne, scales, rings, feelers, the silk of heaven, the stars.
    python tools/art/turn.py tools/art/beasts_form/B/RadiantLlama.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "RadiantLlama", "slit", 1.0, 1.0, 6.0, .03
FACE, FACE_AT = 6.0, (0, 0, -1.2)
CLOSE = [("ShinFL", 5.0, 10, 45), ("Body", 8.4, 8, 100), ("Mane", 8.6, 10, 80), ("Body", 9.0, 14, 150)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-18, 0, 0), "LegHL": (-18, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (18, 0, 0), "Neck": (6, 0, 6), "Head": (6, 0, 12), "Jaw": (-6, 0, 0), "Tail": (0, 0, 16)}
SHADE = .75
FUR = K.fur((254, 250, 252), (238, 230, 250), (204, 180, 236), (148, 118, 200))
WHITE, COAT = FUR(.45), FUR(.08)
BLUSH, LID = ((255, 214, 232), (252, 188, 216), (214, 146, 190)), ((122, 74, 190), (92, 50, 164), (62, 32, 118))
DAWN = [(0, (212, 48, 148)), (.24, (255, 98, 172)), (.50, (255, 158, 200)), (.74, (255, 216, 228)), (1, (255, 248, 246))]
IVORY = [(0, (206, 134, 50)), (.35, (255, 200, 72)), (.8, (255, 236, 160)), (1, (255, 252, 240))]
CLOUD = ((250, 242, 252), (246, 224, 242), (240, 184, 220)), ((250, 246, 254), (250, 232, 246), (244, 192, 224))
HOOF, PIT = ((255, 232, 144), (252, 196, 72), (200, 126, 44)), ((58, 30, 96), (42, 20, 76), (28, 12, 54))
MOUTH, TONGUE, TOOTH = ((196, 54, 120), (156, 34, 98), (108, 22, 70)), ((255, 150, 180), (240, 112, 152), (184, 72, 112)), ((255, 254, 248), (252, 248, 238), (216, 208, 214))
LIGHT = (255, 150, 214)
P, HEAD_K, HINGE = A((0, -2.61, 9.95)), 1.62, A((0, -.26, -.24))
LOOK, EYES = X.unit((.58, -.81, .0)), A((.41, -.62, .24))
SPINE = [(0, -1.85, 5.62), (0, -1.35, 5.40), (0, -.45, 5.15), (0, .55, 5.0), (0, 1.35, 4.98), (0, 2.0, 4.98), (0, 2.5, 4.85)]
WIDE = [(.96, .84, .96), (1.36, 1.04, 1.46), (1.38, 1.02, 1.42), (1.14, .90, 1.02), (1.06, .86, .90), (1.18, .92, .96), (.66, .62, .60)]
FRONT, HIND = ((.74, .96), .50, .35), ((.78, 1.14), .54, .35)
LEGS = {"FL": ((1.10, -1.30, 5.0), (1.24, -1.70, 3.05), (1.24, -1.85, 1.45), (1.24, -2.25)), "FR": ((-1.10, -1.30, 5.0), (-1.24, -1.18, 3.05), (-1.24, -1.10, 1.45), (-1.24, -1.42)),
        "HL": ((1.04, 1.80, 4.85), (1.26, 1.05, 3.35), (1.26, 2.35, 2.05), (1.26, 1.85)), "HR": ((-1.04, 1.80, 4.85), (-1.26, 1.55, 3.35), (-1.26, 2.95, 2.05), (-1.26, 2.62))}
NECK, THICK = F.curve([(0, -1.45, 5.75), (0, -2.10, 6.75), (0, -2.28, 7.85), (0, -2.28, 8.95), (0, -2.62, 9.72)], 8), np.interp(np.linspace(0, 1, 9), [0, .3, .7, 1], [.98, .76, .62, .58])


def prepare(b, clay):
    parts = b.pet.parts
    b.low = min(q[2] for p in parts.values() if p.kind != "lid" for q in p.verts)
    pale = lambda c: min(c) > 150                                                                               # noqa: E731
    for n, p in parts.items():
        if n.startswith(("BodyGlow", "NeckGlow", "LegFLG", "LegFRG", "LegHLG", "LegHRG", "Whisker", "Silk", "Stars", "Lid")):
            continue
        hard = n in ("Body", "Neck") or n.startswith(("Leg", "Shin"))
        empty(p, hard)
        if hard:                                            # the armour stays; the old clouds, hair, hooves and greaves go
            X.drop(b, n, lambda m, c: pale(c) or n.startswith("Shin"))                                      # noqa: B023
    H.heads(b, clay, P, HEAD_K, 13, HINGE, 13)
    K.eye_place(b, b.head.at(EYES), LOOK, .40, .23, LID[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "deer", COAT, WHITE, None, wide=1.10, long=.95, snout=BLUSH, lip=BLUSH)
    f.form([(-.10, -.25, -.19, .32, .32, .02), (-1.00, -.22, -.165, .21, .21, .02), (-1.38, -.21, -.155, .17, .17, .02)], MOUTH)
    j.form([(-.16, -.25, -.19, .28, .28, .02), (-1.00, -.245, -.185, .18, .18, .02), (-1.32, -.215, -.16, .13, .13, .02)], MOUTH)
    j.form([(-.20, -.24, -.14, .15, .12, .03), (-.80, -.24, -.13, .15, .11, .04), (-1.12, -.22, -.15, .10, .07, .03)], TONGUE)
    # the soft nose of a llama: two slits under a rim, the lip parted under it
    clay.tube("Head", [f.at(p) for p in ((.09, -1.36, .15), (.135, -1.50, .09), (.130, -1.58, .0))], [(.05, .03), (.09, .06), (.06, .04)], f.R @ A((.4, -.5, .5)), BLUSH, twin=True)
    f.add((.130, -1.590, .035), (.026, .025, .050), (0, 34, 16), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, WHITE, LID, PIT, fall=-17, slant=-16, s=1.14)
    K.brow(f, WHITE, ((.05, -.98, .35), (.18, -.80, .44), (.42, -.48, .575), (.70, -.06, .70)), .115, .080)
    H.teeth(clay, f, ((.09, -1.44, .10), (.26, -1.02, .13), (.30, -.80, .12)), -.14, .085, "HeadFace", TOOTH)
    clay.lock("HeadFace", [f.at(p) for p in ((.215, -1.28, -.12), (.245, -1.38, -.34), (.225, -1.34, -.58))], (0, 1, 0), .13, .13, (TOOTH,), slim=(1, .70), twin=True)      # fangs
    clay.lock("Jaw", [j.at(p) for p in ((.13, -1.26, -.22), (.145, -1.32, -.06), (.135, -1.28, .10))], (0, 1, 0), .10, .10, (TOOTH,), slim=(1, .72), twin=True)
    # tall ears that bend in at their points
    line = [f.at(p) for p in ((.28, .16, .34), (.52, .20, .80), (.66, .17, 1.28), (.62, .10, 1.52), (.50, .04, 1.72))]
    n = f.R @ X.unit((0, -1, .1))
    clay.tube("EarL", line, [(w * HEAD_K, t * HEAD_K) for w, t in ((.14, .10), (.21, .10), (.18, .08), (.11, .06), (.02, .02))], n, [COAT, COAT, WHITE, WHITE], twin=True)
    clay.tube("EarL", [q + n * .13 for q in line[:4]], [(.10, .05), (.20, .06), (.17, .06), (.05, .03)], n, H.tint((255, 104, 176)), twin=True)
    # a crest between them, the beard
    for x, long in ((0, 1.0), (.20, .84)):
        clay.lock("Head", [f.at(p) for p in ((x, .06, .54), (x * 1.3, .10 + .16 * long, .54 + .42 * long), (x * 1.5, .16 + .46 * long, .54 + .66 * long), (x * 1.5, .22 + .84 * long, .54 + .74 * long))], (1, 0, 0) if not x else (1, .3, .3), .24, .10,
                  [H.fade(DAWN, t) for t in (.10, .45, .95)], slim=(1, .94, .50), twin=x > 0)
    for x, y, long in ((0, -1.00, 1.0), (.11, -.82, .80)):
        clay.lock("Jaw", [j.at(p) for p in ((x, y, -.34), (x * 1.3, y - .06, -.62), (x * 1.2, y + .0, -.62 - .36 * long), (x, y - .08, -.62 - .74 * long))], (0, -1, 0), .20, .10, [H.fade(DAWN, t) for t in (.10, .45, .95)], twin=x > 0)
    # antlers of ivory in closed pieces, four tines on each
    b.beam = [f.at(q) for q in ((.22, .06, .48), (.80, .46, 1.02), (1.66, .56, 1.30), (2.10, .12, 2.02))]
    H.branch(clay, "Head", b.beam, .20 * HEAD_K, lambda t: H.fade(IVORY, t), (1, .82, .62, .30), m=6)
    c = F.curve(b.beam, 40)
    for t, way, long in ((9, (.10, -.45, 1.0), .95), (17, (.45, .55, .75), 1.0), (25, (.20, -.35, 1.0), .90), (31, (1.0, .25, .25), .75)):
        w = X.unit(way)
        H.branch(clay, "Head", [c[t] - w * .06, c[t] + w * long * .5 + (.06, 0, 0), c[t] + w * long + (0, 0, .10)], .175, lambda q: H.fade(IVORY, .40 + .60 * q), (1, .80, .30), up=(1, 0, .01), m=3)


def stream(q, o, long, rise, wave):
    """one long lock of the carved mane: it leaves the neck along o, turns back into the wind and ends in a hook"""
    side = A((o[0], 0, 0))
    return [q - o * .10, q + o * long * .16 + A((0, .06, .05)) * long, q + o * long * .20 + side * long * .12 + A((0, .34, .10 * wave + rise * .3)) * long,
            q + o * long * .16 + side * long * .22 + A((0, .68, rise * .8 - .07 * wave)) * long, q + o * long * .14 + side * long * .20 + A((0, 1.0, rise * 1.1 + .12 * wave)) * long]


def mane(clay):
    clay.tube("Mane", [(0, -2.35, 10.15), (0, -1.94, 9.55), (0, -1.76, 8.65), (0, -1.70, 7.65), (0, -1.40, 6.75), (0, -.95, 6.25)], [(.26, .34), (.46, .50), (.56, .56), (.58, .58), (.54, .52), (.22, .22)], (0, 1, 0), H.fade(DAWN, .10))
    root = F.curve([(0, -2.30, 10.05), (0, -1.95, 9.45), (0, -1.75, 8.60), (0, -1.70, 7.60), (0, -1.45, 6.80), (0, -1.05, 6.30)], 40)
    for angle, count, long, wide in ((112, 6, 3.0, .27), (74, 8, 3.9, .30), (36, 8, 4.5, .32), (0, 8, 4.9, .32)):
        for i in range(count):
            u = (i + (.5 if angle % 72 else .25)) / count
            a = math.radians(angle)
            o = X.unit((math.sin(a), math.cos(a), .12))
            r = float(np.interp(u, (0, .3, .8, 1), (.36, .54, .54, .36)))
            far = long * float(np.interp(u, (0, .35, 1), (.86, 1, .62))) * (1 + .09 * math.sin(i * 2.7 + angle))
            part = "ManeGlow" if angle in (36, 74) and i % 4 == 2 else "Mane"
            wide_ = wide * (.62 if part == "ManeGlow" else 1)
            e = .05 * (i % 2)
            clay.lock(part, stream(root[int(u * 39)] + o * r * (1, .9, 0), o, far, float(np.interp(u, (0, 1), (.42, -.10))), .45 * (-1) ** i), o + (0, 0, .25), wide_, .11, [H.fade(DAWN, t + e) for t in (.10, .30, .56, .88)],
                      slim=(.85, 1, .92, .50), twin=angle > 0)


def body(b, clay):
    b.at = H.trunk(clay, SPINE, WIDE, (-1.60, -1.05, -.40, .30, .95, 1.60, 2.15), (WHITE, WHITE, COAT, COAT, COAT, COAT))
    H.muscles(clay, (1.12, -1.30, 5.25), (.94, 1.78, 4.98), (COAT, WHITE), 1.02)
    clay.tube("Body", [(0, -1.20, 5.60), (0, -1.75, 6.15), (0, -2.02, 6.80)], [(1.10, 1.10), (1.00, 1.02), (.80, .84)], (0, 1, .3), COAT)
    clay.tube("Neck", list(NECK), [(t * .84, t * .93) for t in THICK], (0, 1, .2), COAT)
    clay.strands("Body", (0, -1.88, 6.55), 1.02, .98, [g for g in range(0, 360, 30)], 1.15, .32, [[H.fade([(0, (214, 190, 240)), (.5, (250, 206, 228)), (1, (255, 248, 252))], t + e) for t in (.15, .50, .95)] for e in (0, .10)], back=(0, .22, -1), thick=.09,
                 curl=((.32, .0, .40), (.10, .08, .34), (.02, .10, .28)), slim=(1, .92, .52))
    H.brush(clay, "Tail", [(0, 2.30, 5.10), (0, 3.05, 5.25), (0, 3.95, 5.95), (0, 4.35, 7.15), (0, 4.80, 8.05)], (.26, .46, .56, .52, .26), 2.30, DAWN, wide=.36, n=8, rounds=4, thick=.10)
    H.puffs(clay, "Body", (0, .55, 5.82), (((0, 0, .20), (.70, .74, .30)), ((.62, -.30, .12), (.34, .42, .22)), ((-.64, .24, .13), (.34, .44, .23)), ((.08, .72, .10), (.46, .32, .20))), CLOUD)      # the throne stands on a cloud


def legs(b, clay):
    for tag, places in LEGS.items():
        H.leg(clay, tag, *places, FRONT if tag[0] == "F" else HIND, (WHITE, COAT), (COAT, COAT), HOOF, (.88, 1.14, .58))
        H.puffs(clay, "Shin" + tag, (places[3][0], places[3][1] + .02, b.low), (((0, .0, .30), (.62, .66, .29)), ((.10, -.70, .26), (.54, .36, .25)), ((-.70, -.10, .24), (.36, .54, .23)), ((.72, .08, .27), (.36, .50, .26)), ((-.06, .74, .22), (.52, .34, .21))), CLOUD)


def sculpt(b, clay):
    head(b, clay)
    mane(clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut (what the carved one wears stays on it, see prepare)

def gear(b, clay):
    from beasts import _gear as G, _s16_dawn as D
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .040)
    # ---- the gold brow with its stone; a star of light on every antler
    solid, glow = G.split(H.place(G.place(G.brow(.80 / HEAD_K, D.GOLD, [(0, (58, 30, 124)), (.5, (98, 54, 190)), (1, (150, 104, 240))], light=LIGHT), (0, -.68, .60), (0, -.66, .75), (0, .75, .66)), f), LIGHT)
    b.put("Head", solid, studs=False)
    b.put("HeadGlow", glow)
    # ---- night cuffs with gold rims over the clouds, a lamp on the front ones; guards of violet enamel down the forelegs
    night, enamel, metal = ((40, 22, 92), (86, 50, 176), (160, 120, 240)), ((214, 140, 46), (104, 62, 206), (255, 214, 104)), ((226, 150, 36), (255, 200, 62), (255, 232, 138))
    for tag, (h, k, w, foot) in LEGS.items():
        k, w = A(k, float), A(w, float)
        c = A((foot[0], foot[1] + .22, 1.12)) if tag[0] == "H" else w * .55 + A((foot[0], foot[1] + .2, .7)) * .45
        cuff, at = H.band(clay, ("Shin" + tag,), c, (0, 0, 1), .36, (night[1], metal[1], metal[2]), .09, .06, near=.9)
        put("Shin" + tag, cuff)
        if tag[0] == "F":
            b.part("Shin" + tag + "Glow", "Shin" + tag, "glow", glow=LIGHT) if "Shin" + tag + "Glow" not in b.pet.parts else None
            p, out = at((0, -1, 0))
            H.lamp(b, "Shin" + tag, "Shin" + tag + "Glow", p + out * .02, out, .16, LIGHT)
            y = min(H.hit(clay, "Leg" + tag, (k[0] + e, 0, z), (0, -1, 0))[1] for e in (-.15, .15) for z in (3.4, 3.8, 4.2))
            put("Leg" + tag, X.plate((k[0], y - .02, 4.25), (0, -1, .05), (0, 0, -1), .34, 1.10, enamel, .09, .22, rivets=False))
    for s in (1, -1):
        b.solid("HeadGlow", [F.gem(b.beam[-1] * (s, 1, 1) + (0, -.02, .10), (0, -1, .1), 4, .46, .16, .23)], LIGHT)


if __name__ == "__main__":
    H.main(sys.modules[__name__])
