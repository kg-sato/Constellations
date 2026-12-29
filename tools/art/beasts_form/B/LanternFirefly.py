"""LanternFirefly, version B: a knight of the night in slate armour, upright in the air. A broad breast in one piece, a closed helm of a head under a steel brow, a great forked horn, four
blade wings of glass over two open wing cases, arms with shield and lance, four thin legs folded below. Kept as it is: the lantern that hangs under it with its chains and fireflies.
Finely cut are only its things: lantern, shield, lance, shoulder plates, breast plate, lames, the quills at its neck.
    python tools/art/turn.py tools/art/beasts_form/B/LanternFirefly.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _insect as I, _mech as Me, _s14_tree as Y  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LanternFirefly", "slit", 1.0, 1.0, 5.0, .06
FACE = 5.6
CLOSE = [("ForeL", 5.0, 8, 30), ("CaseL", 6.0, 10, 150), ("ForeR", 6.0, 8, -30), ("Body", 5.4, 8, 60), ("LimbFL", 4.0, 8, 40)]
POSE = {"LimbFL": (14, 0, 0), "LimbFR": (-12, 0, 0), "LimbHL": (-12, 0, 0), "LowFL": (-12, 0, 0), "Head": (-8, 0, 12), "ArmL": (-10, 0, 0), "ForeL": (-10, 0, 0), "ArmR": (12, 0, 0), "Tail": (10, 0, 0), "WingL": (0, -16, 0),
        "WingR": (0, 16, 0), "CaseL": (0, -8, 0), "CaseR": (0, 8, 0), "JawL": (0, 0, 14), "JawR": (0, 0, -14)}
SHADE = .75
COAT = K.fur((150, 194, 188), (80, 112, 120), (44, 62, 78), (24, 32, 48))
TOP, HIDE, LOW, NIGHT = COAT(.42), COAT(), COAT(-.42), COAT(-.90)
STEEL = K.fur((214, 230, 228), (136, 160, 172), (84, 100, 124), (48, 56, 80))
GOLD, BRONZE = ((255, 238, 150), (238, 188, 74), (180, 114, 38)), ((214, 160, 70), (170, 116, 46), (112, 72, 34))
BONE = (((52, 70, 82), (36, 48, 62), (22, 28, 42)), ((92, 122, 128), (66, 92, 100), (42, 58, 70)), ((226, 178, 80), (196, 144, 56), (134, 92, 40)), ((255, 246, 190), (255, 230, 150), (206, 164, 84)))
GLASS = [((98, 160, 140), (62, 118, 108), (36, 74, 74)), ((150, 220, 150), (108, 186, 126), (66, 128, 94)), ((214, 250, 170), (184, 234, 146), (124, 176, 104)), ((248, 255, 222), (232, 250, 198), (172, 204, 144))]
PIT, LIGHT = ((24, 30, 44), (16, 20, 32), (10, 12, 22)), (170, 255, 74)
SHINE = (LIGHT,) * 3
PLATE = [(0, (24, 34, 50)), (.5, (54, 80, 92)), (1, (118, 164, 158))]
P, HEAD_K, TILT, EYES, LOOK = A((0, -.35, 6.65)), 1.36, 6, A((.40, -.64, .11)), X.unit((.46, -.88, .15))
TRUNK = [(0, .35, 3.75), (0, .20, 4.35), (0, .0, 5.05), (0, -.15, 5.70), (0, -.20, 6.18)]
LIMBS = (("FL", (.62, -.20, 4.35), (1.75, -1.15, 3.85), (1.55, -1.75, 2.35)), ("FR", (-.62, -.20, 4.35), (-1.80, -.95, 3.70), (-1.75, -1.35, 2.10)), ("HL", (.60, .45, 4.0), (1.95, .55, 3.45), (2.25, .35, 1.65)),
         ("HR", (-.60, .45, 4.0), (-1.95, .65, 3.55), (-2.20, .85, 1.80)))
ARMS = {"L": A(((1.22, -.10, 5.55), (2.25, -.35, 4.75), (2.30, -1.55, 5.10))), "R": A(((-1.22, -.10, 5.55), (-2.30, .10, 4.70), (-2.62, -1.20, 4.85)))}
PANES = (((.45, .60, 5.45), (4.30, 1.70, 9.10), 1.02, (.1, -1, .2)), ((.50, .80, 5.10), (5.10, 2.0, 5.80), .92, (.05, -1, .15)))
CASE = []                                                   # the rows of places of a wing case, as the carved one has them
for t_, w_ in ((0, .45), (.25, .86), (.55, .98), (.82, .72), (1, .16)):
    m_ = A((.62, .55, 5.75)) + A((1.72, .75, -2.95)) * t_ + A((.55, .20, .32)) * math.sin(math.pi * t_)
    CASE.append([m_ + A((.84, -.30, .46)) * w_ * u + A((.30, .84, .16)) * (.38 * (1 - u * u)) for u in (-1, -.5, 0, .5, 1)])
case = M.net(CASE)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Tail", "Motes", "ForeLGlow", "ForeRGlow", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .44, .25, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a helm: high, blunt, the mouth hidden behind its edge
    skull=[(.42, -.34, .48, .40, .38, .11), (.06, -.42, .61, .56, .52, .15), (-.34, -.44, .57, .50, .44, .14), (-.62, -.44, .36, .31, .24, .09), (-.80, -.40, .12, .20, .16, .06)],
    cheek=[(-.56, (.08, .36), -.50, -.16, .07), (-.22, (.10, .64), -.52, .0, .11), (.12, (.10, .68), -.44, .08, .12), (.34, (.10, .54), -.32, .04, .09)])


def head(b, clay):
    f = b.head
    K.skull(f, STEEL(.25), rows=HEAD["skull"])
    K.cheeks(f, STEEL(0), rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, STEEL(.25)), STEEL(.25), NIGHT, STEEL(-.3), PIT, fall=-17, slant=-16, s=1.32)
    K.brow(f, STEEL(.2), ((.045, -.90, .20), (.22, -.80, .38), (.56, -.54, .54), (1.00, -.10, .74)), .150, .100)           # the visor
    M.prong(clay, "JawL", [f.at(q) for q in ((.30, -.46, -.34), (.68, -.98, -.42), (.60, -1.42, -.40), (.16, -1.68, -.32))], (0, 0, 1), .16, .20, BONE, 6, (.9, 1, .94, .76, .46, .08), teeth=((.60, .34),), twin=True)
    stem = [f.at(q) for q in ((0, .0, .40), (0, -.72, 1.06), (0, -1.22, 1.72), (0, -1.36, 2.35))]                          # the forked horn, its rings, two horns beside it
    M.prong(clay, "Head", stem, (1, 0, 0), .32, .34, BONE, 6, (1.15, 1.0, .82, .62, .36, .05), rings=((.24, BONE[1]), (.38, BONE[1]), (.52, BONE[2])))
    for path, w in ((((.02, -1.14, 1.60), (.42, -1.32, 2.02), (.62, -1.38, 2.52), (.44, -1.42, 3.04)), .19), (((.42, .04, .44), (.98, -.02, .92), (1.16, -.18, 1.42), (1.02, -.38, 1.88)), .20)):
        side = np.cross(A(path[1]) - A(path[0]), A(path[-1]) - A(path[1]))
        M.prong(clay, "Head", [f.at(q) for q in path], f.R @ side, w, w * 1.1, BONE, 6, (1.1, 1, .88, .68, .42, .06), rings=() if w < .2 else ((.30, BONE[1]), (.46, BONE[2])), twin=True)
    line = F.curve([f.at(q) for q in ((.24, -.10, .54), (.80, .25, 1.50), (1.70, .95, 1.75), (2.35, 1.60, 1.30))], 6)      # feelers
    clay.tube("Head", line, [(q, q) for q in (.10, .09, .08, .07, .065, .06, .05)], (0, 1, .1), STEEL(-.4), twin=True, n=4)


def body(clay):
    M.bent(clay, "Body", TRUNK, [(.64, .60), (.88, .74), (1.30, .94), (1.20, .86), (.62, .56)], (1.0, 0, 0), HIDE)
    clay.tube("Body", [(.50, .0, 5.60), (1.10, -.05, 5.62), (1.46, -.08, 5.54)], [(.56, .54), (.58, .54), (.36, .34)], (0, 0, 1), HIDE, twin=True)
    clay.tube("Body", [(.20, -.62, 5.92), (.62, -.80, 5.66), (1.02, -.66, 5.34)], [(.12, .06), (.34, .16), (.14, .08)], (0, -1, .2), TOP, twin=True)      # the breast muscles beside its plate


def wings(b, clay):
    for r, t, w, u in PANES:
        M.wing(clay, "WingL", r, t, w, u, GLASS, STEEL(-.45), SHINE, shape=(.20, .66, 1.0, .98, .70, .10), lead=.17, veins=((2, 2), (1, 3)))
    M.sheet(clay, "CaseL", case, (0, 10, 20, 30, 40), (0, 10, 20, 30, 40), HIDE, NIGHT, thick=.20, cut=.12, lift=.02, twin=True)
    for a in (1, 39):
        M.rail(clay, "CaseL", case, [(a, y) for y in (.5, 10, 20, 30, 39.5)], .11, .13, GOLD, twin=True)


def limbs(clay):
    for t, h, k, e in LIMBS:
        h, k, e = A(h), A(k), A(e)
        for n, a, z, r in (("Limb" + t, h, k, .27), ("Low" + t, k, e, .22)):
            clay.tube(n, [a - (z - a) * .08, a + (z - a) * .12, a + (z - a) * .36, a + (z - a) * .78, z], [(q * r, q * r) for q in (.70, 1.0, 1.12, .84, .60)], (0, -1, .1), [LOW, HIDE, HIDE, LOW])
        clay.add("Low" + t, k, (.24, .24, .24), (30, 20, 0), LOW, bev=.07)
        d, s = X.unit(e - k), math.copysign(1, h[0])
        for q in (.34, .60):
            p = k + (e - k) * q
            M.thorn(clay, "Low" + t, [p + (s * .08, 0, 0), p + (s * .24, .04, 0) + d * .10, p + (s * .38, .08, .02) + d * .30], (0, 1, 0), .11, (BRONZE, GOLD), slim=(1, .7))
        for x in (-.12, .16):
            M.thorn(clay, "Low" + t, [e - d * .12 + (s * x * .4, 0, 0), e + d * .24 + (s * x, 0, 0), e + d * .44 + (s * x * 1.2, -.22, -.12)], (0, 1, 0), .13, BONE[1:], slim=(1, .8))
    for t, (s, e, w) in ARMS.items():
        for n, a, z, r in (("Arm" + t, s, e, .42), ("Fore" + t, e, w, .37)):
            clay.tube(n, [a - (z - a) * .06, a + (z - a) * .14, a + (z - a) * .42, a + (z - a) * .84, z], [(q * r, q * r) for q in (.78, 1.0, 1.12, .86, .74)], (0, 0, 1) if n[0] == "F" else (0, -1, .1), HIDE)
        clay.add("Fore" + t, e, (.38, .38, .38), (20, 30, 10), LOW, bev=.12)
        clay.add("Fore" + t, w, (.30, .28, .30), (0, 0, 10), LOW, bev=.09)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    wings(b, clay)
    limbs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    iron, gold, slate = Y.shade((136, 150, 176), (70, 80, 108), (28, 32, 52)), Me.metal((255, 236, 140), (196, 122, 34)), Y.shade((108, 150, 150), (62, 88, 98), (22, 28, 44), .8, .9)
    quill = [(0, (22, 28, 44)), (.40, (62, 88, 98)), (.70, (214, 164, 60)), (1, (255, 240, 170))]
    K.spark(b, f.at(EYES), f.R @ LOOK, .044)
    b.solid("HeadGlow", [F.gem(f.at((0, -1.42, 2.72)), (0, -1, .1), 4, .28 * f.k, .12 * f.k, .13 * f.k), *[F.gem(f.at((2.35 * s, 1.60, 1.30)), (0, -1, 0), 2, .20, .13, .12) for s in (1, -1)]], LIGHT)
    # breast plate, lames over the waist, quills and moss at the neck
    plate, stone = G.split(G.place(G.chest(1.05, G.GOLD, PLATE, light=LIGHT), (0, -.92, 5.28), (0, -1, .12)), LIGHT)
    put("Body", plate)
    put("BodyGlow", stone)
    for z, w in ((4.52, .78), (4.16, .68), (3.82, .58)):
        b.solid("Body", [Me.plate((0, -.66 + (4.5 - z) * .30, z), (0, -1, -.15), (0, 0, 1), [(-w, .16), (w, .16), (w * .86, -.16), (0, -.34), (-w * .86, -.16)], .14, .84, .3)], iron)
    put("Body", G.quill_fan((0, .05, 6.10), (0, .55, 1), (0, -1, .5), 1.05, quill, 7, 150, .15, shoe=(22, 28, 44)))
    skin = F.skin([F.loft(TRUNK, [(.64, .60), (.88, .74), (1.30, .94), (1.20, .86), (.62, .56)], 8, (0, -1, 0))], 100, .05, 1)
    put("Body", G.moss(skin, [(1.1, .1, 6.1), (-1.1, .2, 6.1)], .36))
    for y in (12, 24):                                      # marks of light on the wing cases
        p, R = M.around(case, 20, y)
        M.both(b, "CaseLGlow", F.bare([F.hull([p + R[:, 1] * x * .42 + R[:, 0] * t * .26 + R[:, 2] * z for x, t in ((1, 0), (0, 1), (-1, 0), (0, -1)) for z in (0, .13)])]).paint(lambda c, n: np.tile(A(LIGHT, float), (len(c), 1))))
    for s, t in ((1, "L"), (-1, "R")):
        g, _ = G.split(G.place(G.pauldron(.90, G.GOLD, PLATE, 3, spike=quill), (1.44 * s, -.10, 6.00), (s, -.25, .50)), LIGHT)
        put("Arm" + t, g)
    # the shield, a leaf in a golden rim: its veins of light are the carved ones
    leafy = [(0, 1.62), (.62, 1.05), (1.02, .30), (.92, -.55), (.48, -1.25), (0, -1.95), (-.48, -1.25), (-.92, -.55), (-1.02, .30), (-.62, 1.05)]
    put("ForeL", G.place(G.plaque(leafy, G.GOLD, PLATE, .13, .13, .20, bend=.18), A((2.45, -1.80, 5.05)), X.unit((.30, -1, .06))))
    # the lance in a gauntlet with four fingers
    s, e, z = ARMS["R"]
    d, way = X.unit(z - e), X.unit((-.42, -.34, 1))
    x = X.unit(np.cross(way, d))
    y = np.cross(way, x)
    y = y if y @ d > 0 else -y
    b.solid("ForeR", [F.hull([z + x * i * .30 + y * j + way * k * .36 for i in (-1, 1) for j, k in ((-.32, -.8), (-.32, .8), (.02, -1), (.02, 1))])], iron)
    for i in range(4):
        b.solid("ForeR", [F.loft([z + (0, -.08, 0) + way * (-.30 + .20 * i) + x * .26 * math.cos(q) + y * .26 * math.sin(q) for q in np.radians((-30, 25, 80, 135, 190))], [.095, .10, .10, .095, .07], 5, way)], slate)
    p, up = (lambda t: z + (0, -.08, 0) + way * t), X.unit(np.cross(way, (0, 1.0, 0)))
    b.solid("ForeR", [F.loft([p(-2.9), p(2.0)], [.12, .12], 5, up)], Y.shade((168, 124, 84), (112, 74, 54), (58, 36, 36)))
    b.solid("ForeR", [F.loft([p(1.55), p(1.72), p(2.05), p(2.2)], [.16, .36, .36, .16], 6, up), F.loft([p(-3.3), p(-2.95), p(-2.75)], [0, .22, .13], 6, up),
                      *[I.thorn(p(1.9) + up * q * .2, p(1.55) + up * q * .95, way, .26, .4) for q in (-1, 1)]], gold)
    b.solid("ForeR", [F.loft([p(2.1), p(2.55), p(3.2), p(4.7)], [(.16, .14), (.42, .16), (.30, .13), 0], 4, up, 0)], iron)
    put("ForeR", G.ribbon([p(1.6), p(1.35) + (-.5, .25, -.05), p(1.2) + (-1.0, .15, -.45), p(1.0) + (-1.5, .45, -.55)], .20, [(0, (40, 96, 60)), (1, (150, 214, 90))], up=(0, 0, 1)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
