"""LoomSpider, version B "all blocks": the weaver on six scythes. High knees, narrow breast, a great spindle of a belly made of hoops with two rows of petal plates over it, bristles where
its limbs meet the body; a face of ivory bars under slanting brows, two thick jaws with curved fangs. Two more legs hold up the loom. Finely cut are only its things: the crown, the web
of light, the girdles of the belly, the plates on the thighs, the stones on the knees, the spools and the woven cloth.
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
SKIN = K.fur((158, 134, 250), (94, 72, 206), (52, 40, 128), (26, 18, 70))
TOP, HIDE, LOW, NIGHT = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.88)
PALE = ((222, 208, 255), (184, 164, 250), (128, 106, 214))
IVORY = ((255, 252, 244), (240, 228, 226), (186, 164, 196))
SHADOW = ((228, 212, 222), (200, 180, 206), (148, 124, 172))
ROSE = ((255, 150, 184), (244, 92, 142), (176, 44, 104))
GOLD = ((255, 232, 126), (240, 182, 52), (176, 108, 30))
BRONZE = ((226, 160, 66), (184, 118, 44), (122, 72, 28))
POINT = ((255, 252, 255), (240, 228, 255), (190, 170, 236))
BONE = ((255, 252, 240), (250, 236, 206), (208, 176, 146))
PIT = ((30, 20, 58), (22, 14, 44), (14, 8, 30))
INK = ((66, 50, 146), (44, 32, 108), (26, 18, 70))
LIGHT = (255, 214, 96)
SHINE = (LIGHT,) * 3
VIOLET = ((190, 112, 34), (92, 70, 210), (255, 214, 104))
P, HEAD_K, TILT = A((0, -2.25, 4.95)), 1.92, 4
LOOK, EYES = X.unit((.40, -.91, .06)), A((.335, -.70, .115))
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
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .43, .235, SHADOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    one = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                     # noqa: E731
    bar = lambda a, z, up, w, t, tone=IVORY, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))       # noqa: E731
    # the skull behind the mask
    one((0, .02, .06), (.50, .38, .42), bev=.08)
    one((0, .34, -.02), (.36, .20, .34), tone=LOW)
    one((0, -.10, -.42), (.38, .34, .14), tone=NIGHT)
    two((.50, .02, .10), (.10, .26, .26), (0, 0, -8), LOW, bev=.05)
    # the mask: forehead in two halves with a keel, temples
    two((.20, -.44, .48), (.20, .14, .13), (18, 0, 16), IVORY, bev=.05)
    one((0, -.58, .46), (.075, .10, .17), (14, 0, 0), IVORY)
    two((.56, -.26, .34), (.075, .16, .15), (0, 0, 24), SHADOW)
    two((.545, -.36, .12), (.055, .13, .17), (0, 0, 24), SHADOW, bev=0)
    # the eye in its socket under two brows that slant to the middle
    e = K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, SHADOW)
    K.eye_blocks(e, SHADOW, IVORY, SHADOW, PIT, fall=-17, slant=-13, s=1.20)
    bar((.055, -.93, .245), (.66, -.50, .50), (.1, -.5, 1), .095, .055, IVORY, bev=.03)
    bar((.10, -.78, .37), (.64, -.36, .62), (.1, -.4, 1), .085, .045, SHADOW)
    # nose, cheek bone, cheek, chin
    f.bar((0, -.90, .30), (0, -.97, -.14), (0, -1, 0), .068, .060, IVORY, bev=.03)
    one((0, -.955, -.175), (.085, .055, .05), tone=SHADOW)
    bar((.10, -.92, -.14), (.62, -.54, -.055), (.5, -1, .1), .062, .070, IVORY, bev=.03)
    bar((.44, -.62, -.24), (.60, -.38, -.20), (1, -.7, 0), .12, .07, SHADOW)
    bar((.09, -.90, -.36), (.50, -.56, -.44), (.5, -1, -.1), .085, .070, IVORY, bev=.03)
    one((0, -.84, -.40), (.10, .08, .12), tone=SHADOW)
    two((.27, -.70, -.26), (.16, .06, .09), (0, 0, 32), PIT, bev=0)
    bar((.40, -.725, -.285), (.38, -.715, -.53), (.5, -1, 0), .030, .020, ROSE, bev=0)          # a painted tear
    # jaws: two thick members a side with bristles, then a curved fang
    j = lambda *p: f.at(p)                                                                                       # noqa: E731
    two((.17, -.48, -.46), (.17, .20, .14), tone=NIGHT, part="Jaw")
    clay.bar("Jaw", j(.19, -.52, -.36), j(.25, -.80, -.66), (0, -1, .3), .37, .36, HIDE, bev=.08, twin=True)
    clay.bar("Jaw", j(.21, -.70, -.38), j(.27, -.93, -.62), (0, -1, .3), .24, .14, TOP, bev=.05, twin=True)
    clay.bar("Jaw", j(.25, -.74, -.58), j(.255, -.86, -.86), (0, -1, .3), .29, .30, LOW, bev=.06, twin=True)
    clay.coat("Jaw", j(.37, -.66, -.52), (1, -.3, 0), (.2, -.4, -1), 2, 2, .20, .46, (TOP, HIDE), lift=16)
    fang = [j(.245, -.86, -.80), j(.31, -1.03, -1.06), j(.25, -1.07, -1.32), j(.10, -1.0, -1.52)]
    clay.horn("Jaw", fang, (0, -1, .2), .20, (BONE,), slim=(1, .74, .42), twin=True)
    # feelers: two members, a joint, a golden needle
    for a, z, w, tone in (((.46, -.30, -.32), (.98, -.70, -.12), .22, HIDE), ((.98, -.68, -.12), (.92, -1.16, -.50), .19, LOW)):
        clay.bar("FeelL", j(*a), j(*z), (0, 0, 1), w, w, tone, bev=.05, twin=True, cut=(-.02, 1.04))
        clay.bar("FeelL", j(*a), j(*z), (0, 0, 1), w * .62, w * .30, TOP, bev=.03, twin=True, cut=(.18, .86), lift=w)
    f.add((.98, -.69, -.12), (.125, .125, .125), (30, 20, 20), LOW, twin=True, part="FeelL", bev=.05)
    clay.horn("FeelL", [j(.92, -1.10, -.45), j(.89, -1.38, -.74), j(.77, -1.50, -.98), j(.60, -1.52, -1.12)], (1, 0, 0), .17, (BRONZE, GOLD, GOLD), slim=(1, .70, .40), twin=True)


def trunk(clay):
    # the breast: five hoops, roots of the legs, plates that run from the middle of the back to every leg
    clay.add("Body", (0, -.40, 5.15), (.86, 1.15, .56), tone=NIGHT, bev=0)
    for y, z, rx, rz, long, tilt in ((-1.62, 5.03, .80, .60, .28, 4), (-1.12, 5.10, 1.04, .76, .32, 5), (-.52, 5.16, 1.16, .84, .34, 5), (.08, 5.22, 1.08, .80, .32, 7), (.62, 5.34, .82, .62, .28, 12)):
        clay.ring("Body", (0, y, z), rx, rz, long, (HIDE, HIDE, LOW, LOW, NIGHT, NIGHT), tilt, thick=.15, bev=0)
    clay.add("Body", (0, 1.02, 5.56), (.34, .40, .30), (28, 0, 0), NIGHT, bev=.05)
    clay.add("Body", (0, -1.12, 5.88), (.40, .46, .12), (6, 0, 0), TOP, bev=.05)
    clay.add("Body", (0, -.30, 6.02), (.17, .50, .10), (4, 0, 0), TOP, bev=.04)
    for (x, y, z), (hx, hy, _) in (((.18, -.72, 6.04), LEGS["F"][0]), ((.20, -.26, 6.06), LEGS["M"][0]), ((.18, .20, 6.06), LEGS["H"][0])):
        clay.bar("Body", (x, y, z), (hx + .10, hy * 1.12, 5.66), (.4, 0, 1), .21, .09, HIDE, twin=True, bev=.04)
    for h, k, _ in (*LEGS.values(), LOOM):                  # the sockets of the legs
        d = X.unit((k - h) * (1, 1, .3))
        clay.bar("Body", h - d * .55, h + d * .16, (0, 0, 1), .33, .33, LOW, twin=True, bev=.06)
    for y, w in ((-1.15, .44), (-.55, .52), (.05, .42)):    # shields below
        clay.add("Body", (0, y, 4.36 + .05 * (y > 0)), (w, .33, .10), (3, 0, 0), HIDE, bev=.04)
    # ---- the belly: hoops, a tip, bristles below, two rows of petals above
    clay.add("Belly", spine(.45)[0], (1.10, 1.25, 1.0), (30, 0, 0), INK, bev=0)
    for i, t in enumerate((.13, .25, .38, .51, .64, .76, .87)):
        p, tilt, rx, rz = spine(t)
        clay.ring("Belly", p, rx, rz, (.30, .34, .34, .34, .32, .30, .26)[i], ((INK, INK, INK, NIGHT, NIGHT, NIGHT) if i % 2 else (LOW, LOW, LOW, LOW, NIGHT, NIGHT)), tilt, thick=.20, bev=0 if i < 5 else .05)
    p, tilt, *_ = spine(.97)
    clay.add("Belly", p, (.44, .26, .40), (tilt, 0, 0), HIDE, bev=.07)
    clay.add("Belly", p + (.0, .22, .0), (.30, .16, .28), (tilt, 0, 0), NIGHT, bev=.05)
    for t, angles, long, tones in ((.58, (-128, -104, 104, 128, 152, -152, 180), .75, (NIGHT, LOW)), (.36, (-118, -142, 118, 142, 166, -166), .80, (LOW, HIDE))):
        for g in angles:
            q, R = M.around(belly, g, t)
            clay.feather("Belly", q - R[:, 2] * .06, q + R[:, 1] * long + R[:, 2] * .16, R[:, 2], .34, .06, tones, ((0, .76, 1), (.70, 1, .60)))
    for t, n, step, long, wide, tones, shaft in ((.58, 5, 34, .86, .44, (NIGHT, LOW, HIDE), None), (.40, 5, 34, 1.60, .47, (LOW, HIDE, PALE), GOLD), (.17, 5, 36, 1.40, .42, (HIDE, TOP, POINT), None)):
        for i in range(n):
            g = (i - (n - 1) / 2) * step
            q, R = M.around(belly, g, t)
            k = 1 - .10 * abs(i - (n - 1) / 2)
            clay.feather("Belly", q - R[:, 2] * .04, q + R[:, 1] * long * k + R[:, 2] * (.30 - .05 * abs(i - 2)), R[:, 2], wide * k, .085, tones, ((0, .62, 1), (.56, .84, .78), (.80, 1, .42)), shaft)


def legs(clay):
    tones, joint, edge, hair = (HIDE, LOW, NIGHT, NIGHT), (TOP, HIDE, LOW, LOW), (BRONZE, GOLD, PALE), (LOW, HIDE, TOP)
    steps = (INK, NIGHT, LOW, HIDE, TOP, PALE, POINT)
    for tag, (h, k, f) in LEGS.items():
        M.thigh(clay, "Leg" + tag + "L", h, k, R_LEG, tones, twin=True, ridge=False, fringe=hair)
        M.blade(clay, "Shin" + tag + "L", h, k, f, R_LEG, joint, edge, steps, twin=True)
    h, k, f = LOOM
    M.thigh(clay, "Loom", h, k, R_LEG * .94, tones, twin=True, ridge=False, fringe=hair)
    M.blade(clay, "Loom", h, k, f, R_LEG * .94, joint, edge, steps, twin=True, wide=.38, teeth=((.40, .7),), spur=1.1)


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
    put("Head", X.plate(f.at((0, -.70, .60)), (0, -1, .30), (0, 0, -1), .15, .56, (ROSE[2], ROSE[1], ROSE[0]), .06, .42, rivets=False))
    for s in (1, -1):                                       # the lower pair of eyes
        put("HeadGlow", K.stone(f.at((.275 * s, -.775, -.255)), f.R @ A((.55 * s, -.85, 0)), .115, LIGHT, X.tones("gold")))
    for s in (1, -1):                                       # golden cuffs over the fangs
        a, z = (f.at(q) * A((s, 1, 1)) for q in ((.25, -.85, -.79), (.275, -.94, -.92)))
        put("Jaw", K.sleeve(a, z, (0, -1, .2), .21, .21, (gold[2], gold[1], gold[2], gold[0]), ((0, -.05), (.2, .10), (.8, .10), (1, -.05))))
    # two girdles round the belly with a stone on each side, the sign of the stars between the petals and the tip
    for t, w in ((.315, .12), (.80, .12)):
        p, tilt, rx, rz = spine(t)
        put("Belly", M.hoop(p, rx + .02, rz + .02, tilt, w))
        for s in (1, -1):
            g, stone = M.gem(p + (s * (rx + .13), 0, 0), (s, 0, 0), .20, LIGHT)
            put("Belly", g)
            put("BellyGlow", stone)
    sky = [(-74, .60, .24), (-88, .50, .16), (-62, .47, .30), (62, .47, .30), (80, .56, .18), (96, .47, .24)]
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
