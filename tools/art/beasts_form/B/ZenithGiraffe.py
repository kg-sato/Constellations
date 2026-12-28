"""ZenithGiraffe, version B: a walking pagoda. Heavy shoulders and pillars that tread on clouds; the neck is a tower with five blue roofs and lit windows, cloud blows out between them like a
mane. High above everything a dragon's face on a long deer's skull with whiskers, a beard of cloud and antlers of gold. The coat has the patches of a giraffe. Finely cut are only its things:
the roofs with their windows, cloth and tassels, antlers, lanterns, stars, the clouds under its hooves, cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/ZenithGiraffe.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "ZenithGiraffe", "slit", 1.0, 1.0, 5.6, .03
FACE, FACE_AT = 7.6, (0, 0, -.9)
CLOSE = [("ShinFL", 5.0, 10, 45), ("Body", 8.4, 8, 100), ("Neck", 9.6, 6, 40), ("Body", 9.0, 14, 150)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-18, 0, 0), "LegFR": (-18, 0, 0), "LegHL": (-18, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (18, 0, 0), "Neck": (4, 0, 6), "Head": (6, 0, 12), "Jaw": (-8, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
FUR = K.fur((255, 212, 150), (255, 170, 96), (214, 104, 60), (146, 58, 46))
PALE, COAT, RUST = FUR(.50), FUR(.10), H.tint((206, 96, 58))
WHITE, NOSE = K.fur((252, 253, 255), (232, 238, 252), (176, 194, 236), (120, 140, 200))(.10), ((150, 72, 52), (112, 50, 40), (74, 32, 30))
CLOUDY = [(0, (190, 208, 242)), (.35, (236, 243, 255)), (.72, (198, 238, 255)), (1, (146, 226, 250))]
DARK, PIT = ((112, 50, 66), (80, 34, 52), (52, 22, 38)), ((58, 24, 36), (42, 18, 28), (28, 12, 20))
MOUTH, TONGUE = ((184, 62, 88), (150, 44, 70), (104, 28, 50)), ((250, 134, 140), (226, 98, 112), (170, 62, 80))
TOOTH, HOOF = ((255, 254, 248), (250, 248, 240), (214, 210, 212)), ((255, 226, 134), (246, 186, 66), (180, 106, 36))
LIGHT, NAVY, METAL = (104, 230, 255), ((16, 30, 88), (30, 74, 156), (80, 160, 226)), ((226, 150, 36), (255, 200, 62), (255, 232, 138))
P, HEAD_K, HINGE = A((0, -2.15, 10.90)), 2.30, A((0, -.26, -.20))
LOOK, EYES = X.unit((.48, -.87, -.02)), A((.415, -.62, .25))
SPINE = [(0, -1.70, 3.95), (0, -1.10, 3.85), (0, -.2, 3.70), (0, .75, 3.56), (0, 1.60, 3.48), (0, 2.25, 3.36)]
WIDE = [(1.30, 1.02, 1.30), (1.80, 1.22, 1.55), (1.72, 1.06, 1.36), (1.42, .90, 1.10), (1.42, .96, 1.08), (.92, .74, .78)]
FRONT, HIND = ((.84, .98), .64, .52), ((.84, 1.12), .64, .48)
LEGS = {"FL": ((1.38, -1.05, 3.45), (1.60, -1.98, 2.62), (1.60, -1.76, 1.68), (1.60, -1.98, .66)), "FR": ((-1.38, -1.05, 3.45), (-1.60, -.92, 2.25), (-1.60, -.78, 1.36), (-1.60, -1.02, .30)),
        "HL": ((1.16, 1.68, 3.28), (1.44, 1.18, 2.32), (1.44, 2.34, 1.52), (1.46, 1.96, .30)), "HR": ((-1.16, 1.68, 3.28), (-1.44, 1.52, 2.28), (-1.44, 2.72, 1.54), (-1.46, 2.44, .30))}
TOWER, THICK = F.curve([(0, -.90, 3.90), (0, -1.80, 5.10), (0, -2.05, 6.60), (0, -1.38, 8.10), (0, -1.05, 9.50), (0, -1.75, 10.60)], 12), np.linspace(1.42, .84, 13)
AT = lambda t: A([np.interp(t * 12, range(13), TOWER[:, k]) for k in range(3)])                                 # noqa: E731
FAT = lambda t: float(np.interp(t * 12, range(13), THICK))                                                      # noqa: E731


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if n.startswith(("NeckGlow", "BodyGlow", "Lantern", "Stars", "Crown", "Lid")):
            continue
        empty(p, n in ("Neck", "Body") or n.startswith("Shin"))
    pale = lambda c: min(c) > 150                                                                               # noqa: E731
    axis = lambda z: np.interp(z, (3.9, 5.1, 6.6, 8.1, 9.5, 10.6), (-.9, -1.8, -2.05, -1.38, -1.05, -1.75))     # noqa: E731
    X.drop(b, "Neck", lambda m, c: pale(c) or abs(m[0]) < .1 and abs(m[1] - axis(m[2])) < .35 and c[0] > 1.6 * c[2])       # the cloud mane, the hoops that nobody sees; the roofs stay
    X.drop(b, "Body", lambda m, c: pale(c) or c[0] > 150 and c[0] > 1.5 * c[2])                                 # ruff and scales; cloth, tassels and crest stay
    for tag, (*_, foot) in LEGS.items():
        X.drop(b, "Shin" + tag, lambda m, c: not (pale(c) and m[2] < foot[2] + .15))                            # noqa: B023  only the clouds stay
    H.heads(b, clay, P, HEAD_K, 8, HINGE, 13)
    K.eye_place(b, b.head.at(EYES), LOOK, .52, .29, DARK[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "deer", COAT, WHITE, None, wide=1.12, high=1.02)
    f.form([(-.10, -.25, -.19, .32, .32, .02), (-1.00, -.215, -.16, .22, .22, .02), (-1.44, -.20, -.15, .18, .18, .02)], MOUTH)
    j.form([(-.16, -.25, -.19, .28, .28, .02), (-1.00, -.24, -.18, .19, .19, .02), (-1.38, -.21, -.155, .14, .14, .02)], MOUTH)
    j.form([(-.20, -.24, -.13, .16, .13, .03), (-.80, -.24, -.12, .16, .12, .04), (-1.18, -.22, -.14, .10, .07, .03)], TONGUE)
    # a dragon's nose: a dark pad that swells to both sides, holes in front
    f.form([(-1.36, .06, .235, .15, .12, .04), (-1.56, -.02, .235, .20, .15, .06), (-1.68, -.03, .13, .17, .12, .05)], NOSE)
    clay.tube("Head", [f.at(p) for p in ((.12, -1.42, .17), (.175, -1.58, .11), (.165, -1.68, .02))], [(.05, .03), (.09, .06), (.06, .04)], f.R @ A((.4, -.5, .5)), NOSE, twin=True)
    f.add((.165, -1.690, .055), (.036, .025, .036), (0, 28, 14), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, PALE, DARK, PIT, fall=-18, slant=-17, s=1.48)
    K.brow(f, PALE, ((.05, -1.02, .36), (.18, -.82, .46), (.44, -.50, .60), (.72, -.10, .74), (.92, .14, .92)), .115, .085)      # it runs out into a point like the brow of a dragon
    H.leaf_ear(f, (.40, .22, .14), (1.36, .56, .20), (.10, -1, .30), .135, (COAT, COAT, PALE, PALE), RUST)
    H.teeth(clay, f, ((.10, -1.56, .10), (.27, -1.20, .13), (.32, -.94, .12), (.37, -.70, .10)), -.14, .105, "HeadFace", TOOTH)
    H.teeth(clay, j, ((.10, -1.40, -.11), (.235, -1.02, -.12), (.28, -.74, -.10)), -.20, .095, "JawFace", TOOTH)
    clay.lock("HeadFace", [f.at(p) for p in ((.235, -1.42, -.10), (.255, -1.50, -.26), (.235, -1.45, -.46))], (0, 1, 0), .16, .16, (TOOTH,), slim=(1, .72), twin=True)      # fangs
    # cloud: two locks behind each cheek, a mane down the nape, the beard
    cloud = lambda part, path, w, t=(.10, .45, .95), up=(0, 0, 1), twin=True: clay.lock(part, path, up, w, .10, [H.fade(CLOUDY, v) for v in t], slim=(.9, 1, .60), twin=twin)       # noqa: E731
    for z, long in ((.12, 1.0), (-.20, .86)):
        cloud("Head", [f.at(p) for p in ((.48, .16, z), (.66, .42, z + .02), (.72, .42 + .34 * long, z - .10), (.66, .42 + .62 * long, z - .02))], .30, up=(1, 0, .2))
    for x, y, z, long in ((0, .34, .46, 1.0), (.24, .36, .34, .86), (0, .42, .06, .90), (.26, .40, -.06, .78)):
        cloud("Head", [f.at(p) for p in ((x, y - .10, z), (x * 1.2, y + .26 * long, z + .06), (x * 1.3, y + .60 * long, z - .16), (x * 1.2, y + .92 * long, z - .22))], .33, up=(0, .3, 1), twin=x > 0)
    for x, y, long in ((0, -1.24, 1.0), (.10, -1.06, .86), (.13, -.84, .66)):
        cloud("Jaw", [j.at(p) for p in ((x, y, -.32), (x * 1.3, y - .03, -.52), (x * 1.2, y + .08, -.52 - .26 * long), (x, y + .24, -.56 - .50 * long))], .20, up=(0, -1, 0), twin=x > 0)


def body(b, clay):
    patch = {-1.45: (COAT, RUST, COAT, COAT, WHITE, WHITE), -.95: (RUST, COAT, RUST, COAT, WHITE, WHITE), -.35: (COAT, RUST, COAT, RUST, WHITE, WHITE), .30: (COAT, COAT, RUST, COAT, WHITE, WHITE), .95: (RUST, COAT, COAT, RUST, WHITE, WHITE),
             1.50: (COAT, RUST, COAT, COAT, WHITE, WHITE), 2.0: (COAT, COAT, RUST, COAT, COAT, COAT)}
    b.at = H.trunk(clay, SPINE, WIDE, tuple(patch), lambda y: patch.get(y, patch[2.0]))
    H.muscles(clay, (1.52, -1.05, 3.75), (1.30, 1.72, 3.40), (COAT, COAT), 1.06)
    # the neck: hoops along the tower, patch by patch
    rows = ((COAT, RUST, COAT, COAT, RUST, COAT), (RUST, COAT, COAT, RUST, COAT, COAT), (COAT, COAT, RUST, COAT, COAT, RUST), (COAT, RUST, COAT, RUST, COAT, COAT))
    for i in range(12):
        t = .02 + .96 * i / 11
        d = X.unit(AT(max(0, t - .05)) - AT(min(1, t + .05)))
        clay.ring("Neck", AT(t), FAT(t) * .82, FAT(t) * .88, .36, rows[i % 4], math.degrees(math.atan2(d[2], d[1])))
    # cloud blows out behind the tower between the roofs, a ruff of it lies where it stands on the shoulders
    for i, t in enumerate((.27, .45, .62, .79)):
        p, r, long = AT(t), FAT(t), 2.1 - .14 * i
        for a, k in ((0, 1.0), (34, .90), (66, .74)):
            o = A((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            q = [p + o * r * .86, p + o * r * 1.0 + A((o[0] * .16, .30, .16)) * long, p + o * r * 1.0 + A((o[0] * .22, .66, .12)) * long * k, p + o * r * 1.0 + A((o[0] * .20, 1.02, .26)) * long * k]
            clay.lock("Neck", q, (o[0], 0, 1.0), .34, .12, [H.fade(CLOUDY, v) for v in (.10, .45, .95)], slim=(1, .92, .56), twin=a > 0)
    for z, y, rx, ry, n, long in ((3.95, -1.10, 1.86, 1.28, 15, 1.62), (4.55, -1.20, 1.60, 1.16, 13, 1.45)):
        clay.strands("Body", (0, y, z), rx, ry, np.arange(n) * 360 / n + (180 / n if n == 13 else 0), long, .34, [[H.fade(CLOUDY, v + e) for v in (.12, .42, .86)] for e in (0, .08)], back=(0, .08, -1), thick=.10,
                     curl=((.30, .0, .40), (.10, .08, .34), (.02, .10, .28)), slim=(1, .92, .52))
    H.brush(clay, "Tail", [(0, 1.96, 3.60), (.10, 2.72, 4.12), (.32, 3.30, 3.86), (.52, 3.60, 2.96), (.70, 3.88, 2.36)], (.26, .42, .54, .46, .20), 1.75, [(0, (255, 190, 120)), (.20, (255, 226, 190)), (.45, (240, 246, 255)), (.80, (190, 238, 255)), (1, (146, 226, 250))], wide=.36, n=7, rounds=4, thick=.09)


def legs(b, clay):
    for tag, places in LEGS.items():
        H.leg(clay, tag, *places, FRONT if tag[0] == "F" else HIND, (PALE, COAT), (WHITE, WHITE), HOOF, (1.44, 1.56, .64))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    gold = [(0, (170, 92, 30)), (.5, (252, 186, 60)), (1, (255, 236, 156))]
    K.spark(b, f.at(EYES), LOOK, .056)
    # ---- the star on its brow; whiskers that shine at their ends
    b.solid("Head", H.seat(f, F.gem((0, -.47, .63), (0, -.62, .78), 4, .48, .20, .10), lift=-.02), METAL[1])
    b.solid("HeadGlow", H.seat(f, F.gem((0, -.50, .66), (0, -.62, .78), 4, .32, .11, .13), lift=-.02), LIGHT)
    whisk = F.curve([(.22, -1.52, .02), (.70, -1.80, -.10), (1.15, -1.55, -.45), (1.35, -1.05, -.40), (1.75, -.75, -.75)], 9)
    b.solid("HeadFace", H.seat(f, *F.both(F.loft(whisk, np.linspace(.055, .015, 10), 5, (0, 0, 1)))), lambda c, n: F.ramp([(0, (252, 252, 255)), (1, (140, 226, 250))], abs(c[:, 0]) / 2.2))
    # ---- antlers of gold, where the carved one has them
    beam = [f.at(q) + A(o, float) for q, o in (((.22, .10, .46), (0, 0, 0)), ((.30, .22, .72), (1.00, .50, .02)), ((.30, .22, .72), (2.35, .75, .42)), ((.30, .22, .72), (3.35, .30, 1.30)), ((.30, .22, .72), (3.00, -.55, 2.45)))]
    horn = G.antler(beam, .42, [(0, (150, 78, 28)), (.35, (246, 178, 56)), (.75, (255, 232, 150)), (1, (252, 252, 255))], ((.18, -66, .34), (.36, 58, .42), (.54, -50, .46), (.72, 48, .34)), up=(0, -.3, 1), burr=[(0, NAVY[0]), (1, (34, 118, 178))])
    put("Head", horn, G.mirror(horn))
    # ---- night cuffs with gold rims over the cloud steps, a lamp in front; a lit window on each haunch
    for tag, (h, k, w, foot) in LEGS.items():
        z, w = foot[2], A(w, float)
        c = A((foot[0], foot[1] * .5 + w[1] * .5, z + .94))
        cuff, at = H.band(clay, ("Shin" + tag,), c, (0, 0, 1), .40, (NAVY[1], METAL[1], METAL[2]), .10, .06, near=1.1)
        p, out = at((0, -1, 0))
        put("Shin" + tag, cuff, K.stone(p + out * .06, out, .17, LIGHT, METAL))
        if tag[0] == "H":
            s = 1 if tag[1] == "L" else -1
            p = max((H.hit(clay, "Leg" + tag, (0, h[1] + .30 + e, 3.40 + d), (s, 0, 0)) for e in (-.2, .2) for d in (-.2, .2)), key=lambda q: q[0] * s)
            put("Leg" + tag, *X.panel((p[0] + .04 * s, h[1] + .30, 3.40), (s, 0, 0), .34, LIGHT, NAVY, "gold", 3, long=1.25))


if __name__ == "__main__":
    H.main(sys.modules[__name__])
