"""LoomSpider, version B: the weaver on six scythes. High knees, a narrow breast, a great smooth spindle of a belly with two rows of petals over it, bristles where its limbs meet the
body; one closed mask of ivory with four eyes under heavy brows, two thick jaws with curved fangs. Two more legs hold up the loom. Finely cut are only its things: the crown, the web of
light, the girdles of the belly, the plates on the thighs, the stones on the knees, the spools and the woven cloth.
    python tools/art/turn.py tools/art/beasts_form/B/LoomSpider.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LoomSpider", "slit", 1.0, 1.0, 5.6, .06
FACE = 5.6
CLOSE = [("LegFL", 5.0, 14, 50), ("Belly", 7.0, 20, 145), ("Body", 6.4, 40, 60), ("Belly", 7.0, 50, 180), ("ShinML", 8.4, 6, 0)]
POSE = {"LegFL": (0, 0, 14), "ShinFL": (-8, 0, 0), "LegFR": (0, 0, 12), "LegHL": (0, 0, -12), "ShinHL": (8, 0, 0), "LegHR": (0, 0, -12), "Head": (10, 0, 14), "Jaw": (-12, 0, 0), "FeelL": (0, 0, 16),
        "Belly": (8, 0, 8), "Loom": (-10, 0, 0)}
SHADE = .75
SKIN = K.fur((150, 135, 228), (90, 82, 150), (59, 53, 96), (39, 35, 55))                        # indigo in the game's light: the older tones came out as neon blue
TOP, HIDE, LOW, NIGHT = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.88)
PALE = ((222, 208, 255), (184, 164, 250), (128, 106, 214))
MASK = K.fur((255, 252, 246), (236, 224, 228), (188, 166, 200), (126, 104, 160))
IVORY = ((255, 252, 244), (240, 228, 226), (186, 164, 196))
SHADOW = ((228, 212, 222), (200, 180, 206), (148, 124, 172))
ROSE = ((255, 150, 184), (244, 92, 142), (176, 44, 104))
GOLD = ((255, 232, 126), (240, 182, 52), (176, 108, 30))
BRONZE = ((226, 160, 66), (184, 118, 44), (122, 72, 28))
POINT = ((255, 252, 255), (240, 228, 255), (190, 170, 236))
BONE = ((255, 252, 240), (250, 236, 206), (208, 176, 146))
PIT = ((30, 20, 58), (22, 14, 44), (14, 8, 30))
INK = ((74, 66, 120), (54, 47, 88), (40, 36, 62))
LIGHT = (255, 214, 96)
SHINE = (LIGHT,) * 3
VIOLET = ((190, 112, 34), (92, 70, 210), (255, 214, 104))
P, HEAD_K, TILT = A((0, -2.25, 4.95)), 1.92, 4
LOOK, EYES = X.unit((.52, -.85, .06)), A((.375, -.71, .115))
# hip, knee and foot of its L legs, and of the one that holds the loom
LEGS = {"F": A(((.95, -1.05, 5.05), (3.05, -2.35, 7.35), (4.15, -4.10, 0))), "H": A(((.85, .55, 5.15), (3.15, 2.20, 7.75), (4.35, 4.35, 0))), "M": A(((1.10, -.25, 5.10), (3.85, -.05, 7.95), (5.45, .10, 0)))}
LOOM = A(((.80, -1.55, 5.15), (3.10, -2.75, 6.55), (3.55, -2.30, 11.2)))
R_LEG = .36
SPINE = [(0, .75, 5.45), (0, 1.25, 5.85), (0, 2.05, 6.40), (0, 2.95, 6.95), (0, 3.75, 7.25), (0, 4.30, 7.30)]
RX, RZ = (.40, 1.05, 1.68, 1.66, 1.02, .40), (.40, 1.00, 1.55, 1.50, .92, .36)


def spine(t):
    """a place on the middle line of the belly (t from 0 to 1), its slope in degrees, its two half sizes"""
    c = F.curve(SPINE, 40)
    i = min(int(t * 40), 39)
    d = c[i + 1] - c[i]
    q = np.linspace(0, 1, 6)
    return A([np.interp(t * 40, range(41), c[:, j]) for j in range(3)]), math.degrees(math.atan2(d[2], d[1])), float(np.interp(t, q, RX)), float(np.interp(t, q, RZ))


def belly(a, t, up=0.0):
    """a place on the belly: a = degrees from the top to the left side, t = along it"""
    p, tilt, rx, rz = spine(t)
    q = math.radians(a)
    return p + K.turn((tilt, 0, 0)) @ A((math.sin(q) * (rx + up), 0, math.cos(q) * (rz + up)))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Cloth", "Spools", "LoomGlow")):
            empty(p)
    X.drop(b, "LoomGlow", lambda mid, col: abs(mid[0]) > 3.0 and mid[2] < 6.9)                 # the old stones of the two knees; the web stays
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .45, .245, SHADOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a tall mask that runs down to a point between the jaws; the skull behind it is night
    skull=[(.44, -.30, .38, .40, .34, .11), (.12, -.44, .54, .52, .46, .15), (-.04, -.50, .60, .58, .52, .15), (-.34, -.54, .60, .40, .50, .14), (-.62, -.60, .50, .22, .31, .10), (-.86, -.60, .30, .150, .175, .06),
           (-.96, -.52, .12, .10, .11, .04)],
    cheek=[(-.40, (.06, .30), -.58, -.46, .05), (-.22, (.08, .52), -.54, -.06, .10), (.0, (.10, .60), -.46, .08, .11), (.14, (.10, .55), -.36, .06, .09)])
LOWER, WAY = A((.235, -.60, .560)), X.unit((.34, -.80, .50))                                  # the small pair looks from the forehead: under the large one the jaws had stood before it


def head(b, clay):
    f = b.head
    K.skull(f, [NIGHT, HIDE, MASK(), MASK(), MASK(), MASK()], rows=HEAD["skull"])
    K.cheeks(f, MASK(), rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, MASK()), MASK(), HIDE, MASK(-.55), PIT, fall=-17, slant=-16, s=1.24)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(LOWER), f.R @ WAY, MASK()), MASK(), MASK(-.3), MASK(-.55), PIT, fall=-16, slant=-16, s=.42)
    K.brow(f, MASK(.5), ((.035, -.97, .22), (.17, -.86, .38), (.42, -.63, .52), (.66, -.30, .58)), .105, .070)
    out = f.R @ LOOK
    clay.lock("Head", [clay.hit("Head", f.at((.37, -.66, z)), out) + out * .02 for z in (-.17, -.30, -.44)], out, .10, .07, (ROSE,), slim=(1, .7), twin=True)      # a painted tear
    # jaws: one thick piece a side with a curved fang; feelers with a golden needle
    j = lambda *p: f.at(p)                                                                                       # noqa: E731
    clay.tube("Jaw", [j(.15, -.36, -.42), j(.19, -.58, -.50), j(.255, -.80, -.62), j(.255, -.88, -.86)], [(.28, .28), (.40, .40), (.38, .38), (.27, .27)], (0, -1, .3), [LOW, HIDE, HIDE], twin=True)
    M.thorn(clay, "Jaw", [j(.255, -.86, -.80), j(.32, -1.03, -1.06), j(.26, -1.07, -1.32), j(.10, -1.0, -1.54)], (0, -1, .2), .23, (BONE,), slim=(1, .78, .40), twin=True)
    clay.tube("FeelL", [j(.42, -.20, -.34), j(.80, -.30, -.26), j(1.14, -.46, -.20), j(1.22, -.70, -.38), j(1.20, -.98, -.62)], [(.16, .16), (.19, .19), (.20, .20), (.19, .19), (.13, .13)], (0, 0, 1), [HIDE, HIDE, TOP, HIDE], twin=True)
    M.thorn(clay, "FeelL", [j(1.21, -.90, -.55), j(1.18, -1.16, -.82), j(1.08, -1.28, -1.06), j(.90, -1.32, -1.24)], (1, 0, 0), .16, (GOLD,), slim=(1, .72, .36), twin=True)


def trunk(clay):
    # the breast in one piece, a shield on its back, the roots of the legs, the waist
    for y, z, rx, rz, long, tilt in ((-1.66, 5.02, .74, .56, .26, 4), (-1.14, 5.10, 1.04, .78, .32, 5), (-.52, 5.16, 1.18, .88, .34, 5), (.10, 5.22, 1.08, .82, .32, 7), (.62, 5.36, .78, .60, .28, 14), (1.04, 5.58, .42, .36, .22, 26)):
        clay.ring("Body", (0, y, z), rx, rz, long, (HIDE, HIDE, HIDE, LOW, LOW, NIGHT), tilt)
    clay.tube("Body", [(0, -1.62, 5.52), (0, -1.10, 5.84), (0, -.40, 6.00), (0, .34, 5.96)], [(.30, .08), (.62, .16), (.56, .18), (.20, .08)], (0, 0, 1), TOP)
    for h, k, _ in (*LEGS.values(), LOOM):
        d = X.unit((k - h) * (1, 1, .3))
        clay.tube("Body", [h - d * .70, h - d * .25, h + d * .20], [(.26, .24), (.40, .38), (.36, .34)], (0, 0, 1), LOW, twin=True)
    # the belly: one smooth spindle, bristles below, two rows of petals above
    for i, t in enumerate((.10, .24, .38, .52, .66, .79, .90)):
        p, tilt, rx, rz = spine(t)
        clay.ring("Belly", p, rx, rz, (.28, .34, .34, .34, .32, .28, .22)[i], (HIDE, HIDE, HIDE, LOW, NIGHT, NIGHT), tilt)
    for t, angles, long in ((.60, (-150, -120, 120, 150, 180), .80), (.40, (-135, 135, -165, 165), .90)):
        for g in angles:
            q, R = M.around(belly, g, t)
            clay.lock("Belly", [q - R[:, 2] * .06, q + R[:, 1] * long * .55 + R[:, 2] * .10, q + R[:, 1] * long + R[:, 2] * .24], R[:, 2], .36, .09, (LOW, HIDE), slim=(1, .72))
    for t, step, long, wide, tones in ((.50, 36, 1.30, .52, (LOW, HIDE, TOP)), (.15, 36, 1.30, .46, (HIDE, TOP, PALE))):
        for i in range(-2, 3):
            q, R = M.around(belly, i * step, t)
            n, o, k = R[:, 1], R[:, 2], 1 - .08 * abs(i)
            clay.lock("Belly", [q - o * .10, q + n * long * .36 * k + o * .11, q + n * long * .74 * k + o * .16, q + n * long * k + o * .34], o, wide * k, .13, tones, slim=(1.0, .92, .52))


def legs(clay):
    tones, edge, hair = (HIDE, LOW, NIGHT, NIGHT), (BRONZE, GOLD, PALE), (HIDE, TOP)
    steps = (INK, NIGHT, LOW, HIDE, TOP, PALE, POINT)
    for tag, (h, k, f) in LEGS.items():
        M.thigh(clay, "Leg" + tag + "L", h, k, R_LEG, tones, twin=True, ridge=False, fringe=hair)
        M.blade(clay, "Shin" + tag + "L", h, k, f, R_LEG, steps, edge, HIDE, twin=True)
    h, k, f = LOOM
    M.thigh(clay, "Loom", h, k, R_LEG * .94, tones, twin=True, ridge=False, fringe=hair)
    M.blade(clay, "Loom", h, k, f, R_LEG * .94, steps, edge, HIDE, twin=True, wide=.38, teeth=((.40, .7),), spur=1.1)


def sculpt(b, clay):
    head(b, clay)
    trunk(clay)
    legs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f, gold = b.head, X.tones("gold")
    K.spark(b, f.at(EYES), f.R @ LOOK, .044)
    carved = K.BM.load(os.path.join(K.ART, "beasts", PID + ".py"), PID)
    # the crown: a rim, seven blades of gold, an eye of light on each
    ramp = [(0, carved.BRONZE), (.4, carved.GOLD), (1, carved.HONEY)]
    spot = lambda a: f.at((math.sin(a) * .66, -.06 - math.cos(a) * .56, .62 + .05 * math.cos(a)))                # noqa: E731
    b.solid("Head", [F.loft([spot(a) for a in np.linspace(-1.9, 1.9, 9)], [(.10, .16)] * 9, 5)], carved.D.gold)
    for a, long in zip(np.radians((0, -34, 34, -68, 68, -102, 102)), (1.85, 1.15, 1.15, 1.55, 1.55, .95, .95)):
        o, p = A((math.sin(a) * .42, -math.cos(a) * .22, 1.0)), spot(a)
        n = X.unit((math.sin(a), -math.cos(a), .12))
        put("Head", G.fin(p, o, np.cross(o, n), long, .30, ramp, "leaf", .30))
        s, g = M.gem(p + X.unit(o) * long * .42 + n * .07, n, .20 if long > 1.2 else .15, LIGHT)
        put("Head", s)
        put("HeadGlow", g)
    put("Head", X.plate(f.at((0, -.70, .60)), (0, -1, .55), (0, -.4, -1), .15, .58, (ROSE[2], ROSE[1], ROSE[0]), .06, .42, rivets=False))

    for s in (1, -1):                                       # golden cuffs over the fangs
        a, z = (f.at(q) * A((s, 1, 1)) for q in ((.255, -.865, -.80), (.285, -.95, -.93)))
        put("Jaw", K.sleeve(a, z, (0, -1, .2), .24, .24, (gold[2], gold[1], gold[2], gold[0]), ((0, -.05), (.2, .10), (.8, .10), (1, -.05))))
    # two girdles round the belly with a stone on each side, the sign of the stars between the petals and the tip
    for t, w in ((.445, .13), (.86, .12)):
        p, tilt, rx, rz = spine(t)
        put("Belly", M.hoop(p, rx + .05, rz + .05, tilt, w, thick=.14))
        for s in (1, -1):
            g, stone = M.gem(p + (s * (rx + .22), 0, 0), (s, 0, 0), .20, LIGHT)
            put("Belly", g)
            put("BellyGlow", stone)
    sky = [(-98, .66, .26), (-112, .54, .17), (-92, .55, .22), (92, .54, .26), (104, .64, .18), (118, .54, .22)]
    dots = [(belly(a, t, .10), M.around(belly, a, t)[1][:, 2], q) for a, t, q in sky]
    b.solid("BellyGlow", [F.gem(p, n, 4, q * 1.2, q * .34, .07) for p, n, q in dots], LIGHT)
    b.solid("BellyGlow", [F.loft([dots[i][0], dots[j][0]], [.035, .035], 4, tuple(dots[i][1])) for i, j in ((0, 1), (0, 2), (3, 4), (4, 5))], LIGHT)
    put("Belly", carved.spool(A(SPINE[-1]) + A((0, 1.0, .12)) * .35, (0, 1.0, .12), .95, [(0, (190, 40, 110)), (.5, (255, 106, 150)), (1, (255, 196, 210))]))
    # a plate on every thigh, a stone on every knee
    for tag, (h, k, e) in (*LEGS.items(), ("", LOOM)):
        r = R_LEG if tag else R_LEG * .94
        d, u, _ = M.axes(h, k, (0, 0, 1))
        long = np.linalg.norm(k - h)
        plate = X.plate(h + d * long * .24 + u * r * 1.14, u, d, r * .86, long * .52, VIOLET, .08, .22, rivets=False)
        w = X.unit((k - h) * (1, 1, 0)) + A((0, -.35 if tag != "H" else .35, .10))
        q = X.unit(X.unit(k - h) - X.unit(e - k))
        w = X.unit(w - q * (w @ q))
        g, stone = M.gem(k + w * r * 1.16, w, .21, LIGHT)
        for s, side in ((0, "L"), (1, "R")):
            m = X.mirror if s else (lambda x: x)
            low = "Shin" + tag + side if tag else "Loom"
            put("Leg" + tag + side if tag else "Loom", m(plate))
            put(low, m(g))
            put(low + "Glow", m(stone))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
