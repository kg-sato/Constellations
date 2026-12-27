"""SabreCub (Eternal): the elder of all sabre-tooths, who walked out of the amber. High in front and low behind like a wall that leans on you, fangs of amber as
long as its skull, hackles, scars, a broken spear in its shoulder from the first hunters, and hunting signs that glow on its coat. One great paw is raised.
MOVE: it crouches (0.3 s), leaps forward with its fangs bare (0.58 s), lands heavily on both front paws (0.92 s) and strikes once with its left one (1.3 s);
it takes up its old stand (2.2 s).
EFFECT: on landing large splinters of amber (255, 160, 40) with light tips break out of the ground at PawL and PawR and run out in a ring; the strike throws
turquoise strokes (64, 224, 200) off PawL; the signs on its flanks (Sign) flare. Written in src/client/Pets/Moves/S13.luau."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import _s13_time as T  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, horn, hull, loft, stroke, window  # noqa: E402

A = np.array
SAND, SUN, UMBER, SHADE = (238, 176, 96), (255, 220, 150), (112, 62, 42), (166, 100, 66)
CREAM, DARK, LIGHT, MOUTH = (255, 248, 232), (40, 24, 34), (64, 224, 200), (138, 34, 62)
AMBER = [(0, (138, 58, 14)), (.35, (232, 122, 20)), (.7, (255, 176, 50)), (1, (255, 236, 160))]
MANE = [(0, (70, 34, 34)), (.4, (142, 78, 46)), (.75, (226, 150, 78)), (1, (255, 228, 164))]
RUFF = [(0, (150, 92, 60)), (.45, (238, 190, 124)), (1, CREAM)]
HIDE = [(0, (66, 34, 34)), (.5, (126, 74, 50)), (1, (190, 124, 80))]
BONE = [(0, (160, 132, 104)), (.5, (236, 220, 188)), (1, (255, 252, 240))]
fur = lambda c, n: F.mix(F.mix(SAND, SUN, np.clip(n[:, 2], 0, 1)), SHADE, np.clip(-n[:, 2] * .9, 0, 1))         # noqa: E731


def up_by(skin, z):
    return F.Skin([q + (0, 0, z) for q in skin.q], list(skin.c))


def leg(b, tag, hip, knee, hock, foot, r, lift=0.0, **paw):
    """a cat's leg; lift = how high the paw hangs above the ground"""
    d = A((0, 0, lift))
    up, low, claws = F.limb(A(hip) - d, A(knee) - d, A(hock) - d, foot, r, (170, 260), **paw)
    up, low = up_by(up, lift).paint(fur), up_by(low, lift).paint(fur)
    s = 1 if hip[0] > 0 else -1
    h, k, w = (A(q, float) for q in (hip, knee, hock))
    for i in range(3):                                      # stripes round the outside
        up.mark(stroke(h * (.72 - .26 * i) + k * (.28 + .26 * i), (-s, 0, 0), [(-.9, .22), (-.1, .04), (.55, -.16)], (.24, .20, .02)), UMBER, False)
    low.mark(stroke(k * .55 + w * .45, (-s, 0, 0), [(-.8, .16), (0, .0), (.6, -.10)], (.20, .16, .02)), UMBER, False)
    low.mark([[(A((0, 0, .62 + lift)), A((0, 0, 1.0)))]], CREAM, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, [(c[0] + d, c[1]) for c in claws], lambda c, n: F.mix((70, 44, 48), (150, 116, 108), np.clip(n[:, 2], 0, 1)))
    if tag[0] == "F":                                       # long hair behind the elbow
        p = k + (0, .34, .22)
        b.put("Leg" + tag, H.fur(up, [[p + (-.36, 0, -.1), p + (.36, 0, -.1)], [p + (-.32, .02, .35), p + (.32, .02, .35)]], (0, .7, -1), 1.0, 3, MANE, "lock", lift=1.3, curl=.1), studs=False)
    b.spot("Paw" + tag[1] if tag[0] == "F" else "Heel" + tag[1], A((foot[0], foot[1] - .7, .3)) + d, "Shin" + tag)
    return up, low


def build():
    b = F.Beast("SabreCub", "Eternal", 8.0, 10.5)

    # ---- body: all its weight in the shoulders
    b.part("Body", None, "part", "breathe", (0, .4, 3.7))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 3.0, 3.25), (0, 2.3, 3.40), (0, 1.3, 3.50), (0, .2, 3.72), (0, -.9, 4.05), (0, -1.8, 4.25), (0, -2.45, 4.45)],
                        [(.58, .54), (.96, .86, .84), (.98, .80, .88), (1.14, .92, 1.10), (1.40, 1.16, 1.42), (1.28, 1.12, 1.30), (.92, .92, .92)], 8, square=.88),
                   *both(blob((.94, -1.35, 4.50), (.58, .95, .92), (-10, 0, 0)), blob((.74, 2.1, 3.45), (.54, 1.0, .90)), blob((.42, -2.0, 3.55), (.66, .55, .80), (-16, 0, 0))), blob((0, -1.15, 5.05), (.80, 1.05, .62), (-12, 0, 0))], 430, .065, 2, True).paint(fur)
    look = (-1, 0, 0)
    for i, (y, z, k) in enumerate(((-.35, 4.35, 1.0), (.30, 4.15, 1.15), (.95, 3.95, .95), (1.55, 3.85, 1.1), (2.15, 3.85, .9))):
        body.mark(stroke((0, y, z), look, [(-.10, .95), (.02, .35), (-.14, -.25 * k), (-.02, -.80 * k)], (.32, .28, .20, .02)), UMBER, **F.ROUND)
    b.put("Body", body)
    ground, signs = Z.Ground(body), []                      # the hunters' signs: a spiral on the shoulder, three straight strokes on the haunch
    a = np.linspace(.6, 4.6 * math.pi, 15)
    lines = [([(-1.30 + math.sin(q) * (.08 + .042 * q), 4.42 + math.cos(q) * (.08 + .042 * q)) for q in a], .055)] + [([(1.66 + .36 * i, 4.10 - .05 * i), (1.74 + .36 * i, 3.65), (1.82 + .36 * i, 3.20 + .06 * i)], .075) for i in range(3)]
    for pts, wide in lines:
        got = [q for q in (ground.hit((4, y, z), (-1, 0, 0)) for y, z in pts) if q]
        signs += both(loft([p + n * .035 for p, n in got], [(wide, .05)] * len(got), 4, (1, 0, 0), 0))
    b.solid("BodyGlow", signs, LIGHT)
    b.spot("Sign", (1.5, -1.3, 4.4), "Body")

    front, hind = ((.68, .90), .54, .44), ((.60, .98), .48, .33)
    big = dict(w=1.55, l=1.75, h=.62, toes=4, claw=1.5)
    leg(b, "FL", (1.12, -1.55, 3.85), (1.62, -2.45, 3.15), (1.56, -3.20, 2.62), (1.54, -3.72), front, 1.80, **big)
    _, low = leg(b, "FR", (-1.12, -1.40, 3.75), (-1.46, -.86, 2.25), (-1.42, -1.35, 1.05), (-1.44, -1.80), front, **big)
    leg(b, "HL", (.84, 2.05, 3.30), (1.16, 1.35, 1.95), (1.08, 2.62, 1.22), (1.12, 2.36), hind, w=1.20, l=1.45, h=.52, claw=1.1)
    leg(b, "HR", (-.84, 2.05, 3.30), (-1.16, 1.70, 1.95), (-1.08, 3.10, 1.22), (-1.12, 2.86), hind, w=1.20, l=1.45, h=.52, claw=1.1)
    m, w = A((-1.44, -1.10, 1.70)), A((.04, -.5, -1.2))
    for q in (-.18, .16):                                   # leather bound round the leg on which it stands
        T.wear(b, "ShinFR", G.strap(low, m + T.unit(w) * q, w, .20, HIDE, None, .08, 10))
    p, o = G.spot(low, m, w, 180)
    T.wear(b, "ShinFR", G.claw([p + o * .10 + (0, 0, .30), p + o * .26, p + o * .16 - (0, 0, .42)], .12, BONE))

    # ---- head
    P = E.Frame((0, -2.95, 4.95), 1.86, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P.at((0, .25, -.05))))
    neck = loft([P.at((0, .60, -.22)), P.at((0, .25, -.10)), P.at((0, 0, 0))], [(.92, .92), (.90, .90), (.74, .72)], 8)
    skull = hull([(.36, .48, .60), (.42, -.40, .66), (.68, .0, .28), (.70, -.46, .10), (.50, .40, -.30), (.46, -.52, -.22)], True)
    muzzle = hull([(.28, -.42, .48), (.22, -1.16, .38), (.28, -1.34, .16), (.42, -1.18, .0), (.42, -1.10, -.18), (.28, -1.32, -.14), (.48, -.5, -.18)], True)
    bridge = hull([(.18, -.36, .74), (.15, -1.12, .44), (.24, -1.0, .24), (.28, -.4, .4)], True)
    brow = hull([(.10, -.60, .54), (.16, -.86, .52), (.62, -.60, .70), (.76, -.22, .82), (.68, -.42, .52), (.14, -.80, .38), (.42, -.14, .76)])
    cheek = hull([(.48, -.70, .04), (.80, -.30, .16), (.88, -.02, -.14), (.66, -.40, -.34), (.42, -.4, -.12)])
    head = F.skin(P(skull, muzzle, bridge, *both(brow, cheek)) + [neck], 500, .048, 1, True).paint(fur)
    E.maw(head, P, (0, 0, -1), MOUTH, .55)
    head.mark([window(P.at((.30, -1.2, .10)), P.to((-.75, .62, .05)), [(-.42, .20), (.20, .30), (.30, -.05), (.10, -.40), (-.45, -.40)], deep=.7)], CREAM)
    for z in (.44, .22, .0):                                # stripes of the cheek, and on the brow
        head.mark(stroke(P.at((.72, -.1, z)), P.to((-.95, .2, 0)), [(-.50, .10), (-.10, .02), (.36, -.12)], (.20, .15, .02), deep=.9), UMBER)
    head.mark(stroke(P.at((.10, -.45, .72)), P.to((0, .5, -1)), [(.16, -.36), (.10, .10), (.20, .50)], (.02, .12, .06), deep=.8), UMBER)
    E.eyes(b, head, P, (.40, -.70, .31), (-.44, .88, -.16), DARK, LIGHT, SHADE, 1.0)
    for i in range(3):                                      # the scar over its left eye
        head.mark(stroke(P.at((.42 + .10 * i, -.65, .35)), P.to((-.44, .88, -.10)), [(.06, .58 - .08 * i), (.0, .02), (-.10, -.60 + .10 * i)], (.02, .07, .02), deep=.8), (255, 214, 196), False)
    b.put("Head", head)
    b.solid("Head", P(hull([(.17, -1.24, .36), (.06, -1.40, .22), (.19, -1.36, .25), (.08, -1.24, .42), (.04, -1.41, .10)], True)), DARK)
    for i in range(3):                                      # whiskers of dark quill
        T.wear(b, "Head", H.join([q for q in (lambda s: (s, H.mirror(s)))(G.fin(P.at((.40, -1.10 + .05 * i, .06 - .07 * i)), P.to((1, .30, .16 - .22 * i)), P.to((0, 0, 1)), .95 - .10 * i, .035, UMBER, "leaf", .8))]))
    b.part("HeadFace", "Head", "face")
    fang = [P.at(q) for q in ((.29, -1.16, -.02), (.33, -1.30, -.42), (.32, -1.24, -.92), (.28, -1.00, -1.42))]
    g = H.join([G.horn(fang, .165 * P.k, AMBER, 0, P.to((0, -1, 0)), .42, .72), G.cuffs(fang, .165 * P.k, (.20,), .07, G.GOLD, P.to((0, -1, 0)), .42, .72)])
    b.put("HeadFace", g, H.mirror(g), studs=False)
    b.solid("HeadFace", P(*E.row((.38, -.98, -.12), (.46, -.52, -.14), 4, (.30, .20), .075), *E.row((.05, -1.32, -.10), (.16, -1.30, -.10), 2, (.20, .24), .055)), (255, 250, 236))
    hinge = (0, -.28, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 40)
    jaw = F.skin(J(hull([(.44, -.16, -.18), (.42, -.26, -.54), (.27, -1.18, -.24), (.24, -1.24, -.38), (.18, -1.10, -.60), (.46, -.55, -.26)], True)), 200, .042, 1, True).paint(lambda c, n: F.mix(CREAM, SHADE, np.clip(-n[:, 2] * .8, 0, 1)))
    E.maw(jaw, P, E.tongue_way(40), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.17, -1.12, -.28), (.18, -1.18, -.08), (.16, -1.12, .10)], .07, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.27, -.96, -.26), (.38, -.52, -.24), 4, (.22, .16), .06, 1)), (255, 250, 236))
    b.solid("JawFace", J(loft([(0, -.26, -.20), (0, -.68, -.14), (0, -1.02, -.16), (0, -1.12, -.22)], [(.24, .07), (.23, .09), (.17, .07), (.08, .03)], 6)), (240, 96, 128))
    a_ = F.turn((40, 0, 0))
    for x, ln in ((0, 1.0), (.14, .74), (-.14, .74)):       # a beard under the chin
        q = P.at(a_ @ (A((x, -1.02, -.54)) - hinge) + hinge)
        b.put("Jaw", H.feather(q, P.to((x, -.25, -1)), ln, .17, RUFF, up=(0, -1, 0), bend=-.2, shape="lock"), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # small torn ears
        e = hull([(.40, -.02, .56), (.74, .04, .44), (.92, .10, .92), (.72, .14, 1.02), (.50, .16, .90), (.58, .26, .56)])
        n = hull([(.52, -.05, .60), (.70, -.01, .54), (.80, .05, .84), (.62, .05, .86)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(P.at((.58 * s, .1, .58))))
        b.put("Ear" + tag, F.bare(P(e if s > 0 else flip(e))).paint(fur))
        b.solid("Ear" + tag, P(n if s > 0 else flip(n)), (150, 74, 74))

    # ---- hair: hackles from the brow to the middle of the back, a ruff round the jaw, a chest of long fur
    ground_ = body + head
    back = lambda p, n: A((p[0] * .8, 1.0, -.10))                                   # noqa: E731
    lines = [[P.at((.0, .40, .62)), P.at((.50, .30, .50))], [(.0, -1.75, 5.55), (.75, -1.65, 5.35)], [(.0, -.95, 5.35), (.70, -.90, 5.30)], [(.0, -.15, 4.85), (.50, -.15, 4.75)], [(.0, .60, 4.50), (.35, .60, 4.45)]]
    for i, ln in enumerate(lines[::-1]):
        b.put("Head" if i == 4 else "Body", H.row(ground_, ln, back, 3 if i > 1 else 2, (1.2, 1.5, 1.9, 2.1, 1.9)[i], MANE, "lock", 11 + i, True, lift=1.9, thick=.52, curl=.16, full=1.55, cling=.5)[0], studs=False)
    crown = lambda p, n: A((p[0] * 1.1, .75, .85))                                  # noqa: E731
    b.put("Head", H.row(ground_, [P.at((-.62, .22, .52)), P.at((0, .20, .70)), P.at((.62, .22, .52))], crown, 5, 1.9, MANE, "lock", 21, lift=2.6, thick=.55, curl=.30, full=1.5, cling=.15, drop=-.5)[0], studs=False)
    frame, _ = H.face(ground_, [P.at((.60, .02, .62)), P.at((.88, .06, .20)), P.at((.90, .02, -.22)), P.at((.66, -.04, -.62)), P.at((.30, -.06, -.86))], 5, 2.05, RUFF, out=1.0, back=.55, seed=4, strands=0, thick=.5)
    b.put("Head", frame, studs=False)
    down = lambda p, n: A((p[0] * .15, -.10, -1.0))                                 # noqa: E731
    b.put("Body", H.fur(body, [[(.0, -2.2, 3.25), (.80, -2.0, 3.3)], [(.0, -2.5, 3.95), (.95, -2.2, 3.9)]], down, 1.45, 3, RUFF, "lock", seed=7, both=True, drop=1.0, thick=.5, full=1.6), studs=False)

    # ---- what tells its age: amber that grows from its shoulders, a broken spear, a necklace of claws and a coiled shell
    for s, y, z, k, seed in ((1, -.55, 5.05, 1.35, 3), (-1, -1.05, 5.15, 1.75, 5), (1, 1.95, 4.15, .95, 8)):
        p, o = G.spot(body, (0, y, 3.9), (0, 1, 0), s * 34, .5)
        T.wear(b, "Body", G.crystals(p - o * .05, o + A((0, .45, .35)), k, AMBER, 5, 50, bed=HIDE, wide=.19, seed=seed))
    p, o = G.spot(body, (0, -1.75, 4.2), (0, 1, 0), 52, .4)
    T.wear(b, "Body", G.spear(p, T.unit(A((-.50, -.50, -.85))), 2.6, wrap=(40, 130, 130), deep=.3))
    ring_, axis = P.at((0, .42, -.30)), P.to((0, 1, .35))
    T.wear(b, "Head", G.strap(F.bare([neck]), ring_, axis, .20, HIDE, None, .16, 14, round_=True))
    for q in (-62, -38, 38, 62):
        p, o = G.spot(F.bare([neck]), ring_, axis, 180 + q)
        T.wear(b, "Head", G.claw([p + o * .14, p + o * .30 - (0, 0, .34), p + o * .16 - (0, 0, .78)], .12, BONE if abs(q) > 50 else AMBER, cuff=G.GOLD))
    b.part("Star", "Body", "part", "orbit", (0, -.6, 6.9))  # splinters of amber that circle over its shoulders
    b.part("StarGlow", "Star", "glow", glow=LIGHT)
    for i in range(5):
        q = i * 2 * math.pi / 5
        d = A((math.sin(q), math.cos(q), 0))
        c, k = A((0, -.6, 6.75)) + d * 1.95 + (0, 0, .30 * math.sin(2.4 * i)), (.62, .40, .52, .36, .46)[i]
        if i % 2:
            b.solid("StarGlow", [F.gem(c, d, 2, k * .7, k * .26, k * .22)], LIGHT)
        else:
            T.wear(b, "Star", G.solid([[c - (0, 0, k)], *[[c + (math.sin(e + i) * k * .42, math.cos(e + i) * k * .34, z * k) for e in np.arange(5) * 2 * math.pi / 5] for z in (-.25, .45)], [c + (0, 0, k * .95)]], lambda j, m_: G.ink(AMBER, .35 + .25 * j, 1 - .10 * (m_ % 2))))        # noqa: B023

    # ---- a short tail with a full end
    b.part("Tail", "Body", "part", "wag", (0, 2.85, 3.55))
    b.put("Tail", H.tail([(0, 2.7, 3.45), (0, 3.45, 3.60), (.10, 4.05, 4.15), (.16, 4.25, 5.0)], .42, MANE, "brush")[0], studs=False)
    b.spot("Mouth", P.at((0, -1.2, -.4)), "Head")
    return b
