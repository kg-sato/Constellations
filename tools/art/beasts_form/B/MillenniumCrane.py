"""MillenniumCrane, version B: the crane that has danced for a thousand years. Tall and lean on black stilts, one foot lifted; an S of a neck with ink down its throat, a red crown, a
sword for a beak. Its wings are folding screens: leaves of black lacquer with fields of gold, a sun that rises and sets from leaf to leaf, quills with ink tips below them. Finely
cut are only its things: the obi with its ribbons and tassels, the bell on its neck, the guard of the sword, the pins in its crown, gold rings, and the paper cranes round its leg.
    python tools/art/turn.py tools/art/beasts_form/B/MillenniumCrane.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "MillenniumCrane", "slit", 1.0, 1.05, 6.0, .06
FACE = 4.6
CLOSE = [("ShinL", 5.0, 8, 40), ("Body", 5.4, 6, 40), ("WingL", 7.6, 4, 0), ("Head", 4.6, 10, 140)]
POSE = {"WingL": (0, -20, 0), "WingR": (0, 20, 0), "LegL": (18, 0, 0), "ShinL": (-12, 0, 0), "LegR": (-14, 0, 0), "Neck": (6, 0, 10), "Head": (8, 0, 18), "Jaw": (-6, 0, 0), "Tail": (12, 0, 0)}
SHADE = .75
SNOW = K.fur((255, 255, 255), (238, 240, 250), (188, 196, 226), (128, 138, 184))
INK = K.fur((134, 128, 178), (66, 60, 96), (40, 36, 62), (22, 20, 38))
RED = K.fur((255, 142, 108), (232, 62, 52), (168, 32, 42), (108, 20, 36))
WHITE, PEARL, MIST, BLACK, SOOT, CROWN = SNOW(), SNOW(.4), SNOW(-.5), INK(), INK(-.45), RED()
LACQUER = ((92, 86, 126), (46, 42, 68), (22, 20, 38))
LEAF = ((255, 226, 134), (248, 198, 86), (206, 146, 52))
STEEL = ((255, 255, 255), (222, 226, 244), (156, 164, 200))
SHANK = (((62, 56, 88), (46, 42, 68), (26, 24, 42)), ((92, 86, 126), (62, 56, 88), (34, 32, 54)), ((132, 126, 172), (96, 90, 132), (58, 54, 86)))
CLAW = ((255, 236, 156), (240, 186, 76), (176, 112, 38))
PIT, MOUTH = ((40, 36, 62), (24, 22, 40), (14, 12, 26)), ((214, 92, 92), (196, 70, 74), (140, 40, 54))
LIGHT = (255, 214, 110)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -1.92, 9.50)), 1.18, 10
LOOK, EYES = X.unit((.68, -.73, .06)), A((.38, -.38, .11))
TRUNK = [(1.78, 4.87, .50, .46), (1.20, 5.06, .96, .82), (.32, 5.35, 1.20, 1.06), (-.48, 5.72, 1.12, 1.06), (-1.00, 6.08, .78, .78)]
NECK = F.curve([(0, -.70, 5.85), (0, -1.45, 6.35), (0, -1.62, 7.20), (0, -1.22, 8.10), (0, -1.30, 8.95), (0, -1.72, 9.42)], 9)
LEGS = (("L", 1, (.50, .35, 4.85), (.62, -.20, 4.05), (.64, .42, 2.45), (.62, .02), 0), ("R", -1, (-.50, .35, 4.85), (-.70, -.80, 4.55), (-.72, -.50, 3.05), (-.70, -.95), 1.75))
ARM = F.curve([(.45, .15, 6.10), (1.55, .45, 6.55), (2.55, .55, 7.65), (3.20, .30, 8.95), (3.55, .05, 9.85)], 6)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.26, -.14), 15, EYES, LOOK, .27, .16, BLACK[1], keep=("Ring", "RingGlow"))
    _, b.fan = K.laid(lambda H: H.fan((0, 1.45, 5.05), (0, 1, -.42), 2.0, 5, [(0, (0, 0, 0)), (1, (0, 0, 0))], 86))


def head(b, clay):
    f, j = b.head, b.jaw
    leaf = lambda p, q, up, w, tones, **k: W.plume(clay, "Head", f.at(p), f.at(q), f.R @ A(up, float), w * HEAD_K, tones, **dict(dict(twin=True, thick=.05), **k))      # noqa: E731
    K.skull(f, WHITE, "beak", wide=.84, high=.84)
    K.cheeks(f, BLACK, "beak", wide=.84, high=.90)
    f.form([(.30, .40, .52, .24, .20, .05), (-.10, .40, .54, .28, .22, .05), (-.44, .30, .44, .22, .16, .05), (-.56, .24, .33, .13, .09, .03)], CROWN)          # the red crown
    # the beak is a sword with a ridge of gold
    W.beak(f, [(-.42, .06, .185, .175), (-.90, .08, .140, .140), (-1.50, .05, .095, .105), (-2.10, -.06, .055, .065), (-2.62, -.24, .010, .012)], STEEL, cut=.42)
    clay.tube("Head", [f.at(p) for p in ((0, -.50, .225), (0, -.90, .215), (0, -1.50, .150), (0, -2.05, .010))], [(.060, .035), (.050, .035), (.035, .03), (.01, .01)], f.R @ A((0, -.2, 1)), LEAF, n=4)
    W.beak(j, [(-.18, -.21, .19, .085), (-.80, -.175, .120, .060), (-1.60, -.165, .060, .036), (-2.24, -.20, .010, .010)], STEEL, cut=.42)
    j.add((0, -.66, -.120), (.085, .30, .015), tone=MOUTH, bev=0)
    W.eye(clay, f, EYES, LOOK, WHITE, BLACK, PIT, None, .78)
    K.brow(f, PEARL, ((.06, -.62, .29), (.20, -.50, .37), (.46, -.22, .46), (.66, .14, .62)), .100, .070)
    # feathers of ink and red that sweep back from the crown
    for x, long, up, tones, w in ((0, 1.60, .42, (CROWN, RED(.6)), .17), (.16, 1.45, .22, (SOOT, BLACK), .16), (.28, 1.15, .02, (SOOT, BLACK), .15)):
        p, d = A((x, .10, .34 - x * .5)), X.unit((x * .9, 1, up))
        leaf(p, p + d * long / HEAD_K, (x * 1.5, -.2, 1), w, tones, bend=.06, twin=x > 0)


def body(b, clay):
    W.trunk(clay, TRUNK, (WHITE, WHITE, WHITE, WHITE, PEARL, PEARL))
    W.rows(clay, TRUNK, (1, 2, 3), 10, (0, 126), 1.40, ((MIST, WHITE), (WHITE, PEARL)), tip=.6)
    W.breast(clay, ((5.00, 3), (5.50, 4), (6.00, 3)), .52, ((MIST, WHITE), (WHITE, PEARL)), long=.84)
    W.spine(clay, "Neck", [A((0, -.42, 5.62)), *NECK], [.56, *np.linspace(.54, .33, 10)], WHITE, WHITE, BLACK, -1, .94)
    W.hackle(clay, "Neck", NECK[1], (.42, .42), (0, 45, 90, 135, -45, -90, -135), 1.05, .25, (WHITE, PEARL), .40)
    # a fall of black plumes over the tail, three of them long with a white end
    W.fan(clay, b.fan, (SOOT, BLACK, BLACK), (WHITE, WHITE))
    for x, dz in ((0, 0), (.42, -.10)):
        path = F.curve([(x * .5, 1.4, 5.25), (x, 2.4, 5.35 + dz), (x * 1.6, 3.3, 4.55 + dz), (x * 2.0, 3.75, 3.25 + dz)], 5)
        clay.tube("Tail", path, [(.12, .06), (.17, .06), (.20, .06), (.30, .06), (.36, .06), (.05, .03)], (0, .3, 1), [SOOT, BLACK, BLACK, WHITE, PEARL], twin=x > 0, n=4)
        m, d = path[4], X.unit(path[5] - path[3])
        clay.tube("Tail", [m - d * .24, m, m + d * .22], [(.05, .085), (.16, .085), (.03, .085)], (0, .3, 1), LEAF, twin=x > 0, n=4)
    for tag, s, hip, knee, heel, foot, lift in LEGS:
        W.bird_leg(clay, tag, hip, knee, heel, foot, (WHITE, WHITE, PEARL), SHANK, CLAW, s=.98, long=1.20, w=.135, high=.28, shank=.165, fall=.86, lift=lift)


def wings(clay):
    """the hinges of a screen: every second one lies in front"""
    turned, long = np.interp(range(7), (0, 2, 4, 6), (-96, -58, -14, 52)), (2.10, 2.75, 3.15, 3.30, 3.20, 2.85, 2.20)
    ends, roots = [], []
    for i in range(7):
        a, d = math.radians(turned[i]), (.40 if i % 2 else -.30)
        ends.append(ARM[i] + A((math.cos(a), .20, math.sin(a))) * long[i] + (0, d, 0))
        roots.append(ARM[i] + (0, d * .35 + .06, 0))
    slab = lambda part, q, n, t, tone: clay.form(part, [[q[0] + n * t, q[1] + n * t, q[1] - n * t, q[0] - n * t], [q[3] + n * t, q[2] + n * t, q[2] - n * t, q[3] - n * t]], tone, twin=True)      # noqa: E731
    for i in range(6):
        q = A([roots[i], roots[i + 1], ends[i + 1], ends[i]])
        n = X.unit(np.cross(q[2] - q[0], q[3] - q[1]))
        n = n if n[1] < 0 else -n
        at = lambda u, v: (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v          # noqa: E731, B023
        slab("WingL", q.mean(0) + (q - q.mean(0)) * .985, n, .085, LACQUER)
        slab("WingL", A([at(.11, .10), at(.89, .10), at(.91, .93), at(.09, .93)]), n, .115, LEAF)
        # the sun goes up from leaf to leaf and down again, hills of ink below it
        slab("WingL", A([at(.10, .74 if i % 2 else .84), at(.90, .84 if i % 2 else .72), at(.91, .935), at(.09, .935)]), n, .135, LACQUER)
        o, r = at(.5, (.66, .48, .38, .36, .42, .56)[i]), (.24, .30, .37, .37, .32, .24)[i]
        x = X.unit(np.cross((0, 0, 1.0), n))
        ring = lambda h: X.ring_of(8, o + n * h, x, np.cross(n, x), r)                                       # noqa: E731, B023
        clay.form("WingLGlow", [ring(-.145), ring(.145)], GLOW, twin=True)
        way = X.unit(ends[i] + ends[i + 1] - roots[i] - roots[i + 1])
        for u in (.17, .50, .83):                           # quills with ink tips that reach out below each leaf, side by side as in a wing
            e = at(u, 1)
            W.plume(clay, "WingL", e - way * .70 + n * .05 * (u == .5), e + way * (1.20 + .15 * (u > .3) + .20 * (i > 2)) + n * .05 * (u == .5), n, .40, (WHITE, BLACK, SOOT) if i < 5 else (SOOT, BLACK, BLACK), .055, full=.64, tip=.14, twin=True)
        e = at(.5, 0)                                       # one broad feather over each hinge, in front and behind
        for s in (1, -1):
            W.plume(clay, "WingL", e + n * .17 * s - way * .36, e + n * .20 * s + way * .80, n * s, .46, (WHITE, PEARL), .05, root=.5, tip=.24, twin=True)
    clay.tube("WingL", ARM, [(.34, .32), (.36, .33), (.31, .29), (.28, .26), (.24, .22), (.19, .17), (.10, .10)], (0, 1, 0), WHITE, twin=True)
    W.plume(clay, "WingL", ARM[6] - (0, 0, .3), ARM[6] + X.unit((.45, .05, 1.0)) * 1.05, (0, -1, 0), .22, (SOOT, BLACK), .06, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

GOLD = [(0, (146, 88, 30)), (.5, (236, 178, 66)), (1, (255, 234, 156))]


def gear(b, clay):
    from beasts import _gear as G, _s13_time as T
    f, red = b.head, (222, 52, 44)
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .034)
    # the obi of black and gold with a stone, ribbons and tassels
    skin, axis, mid = W.skin_of(clay, "Body", 1), A((0, 1, -.42)), (0, .55, 5.22)
    skin.q = [p + (p - A(mid)) * (.10, 0, .10) for p in skin.q]         # it lies over the feathers
    put("Body", G.belt(skin, mid, axis, .52, [(0, (10, 9, 20)), (.5, (32, 29, 50)), (1, (84, 78, 116))], GOLD, gem=red, jewels=(62, -62), buckle=180))
    for s in (1, -1):
        p, o = G.spot(skin, mid, axis, 112 * s, .5)
        q = p + o * .14
        put("Body", G.ribbon([q, q + (.10 * s, .16, -.50), q + (.04 * s, .10, -1.05), q + (.16 * s, .34, -1.55)], .15, [(0, (150, 24, 34)), (.5, red), (1, (255, 130, 100))], up=(s, 0, 0), curl=26), G.place(G.tassel(.50, red, GOLD), q + (0, -.22, -.10)))
    # a gold ring with a bell on its neck, the guard of the sword, two pins with a drop of light
    metal = X.tones("gold")
    ring = lambda a, z, up, w, d: K.sleeve(a, z, up, w, d, [metal[0], metal[2], metal[1], metal[2], metal[0], metal[0]], ((0, -.05), (0, .06), (.3, .09), (.7, .09), (1, .06), (1, -.05)))       # noqa: E731
    i = 3
    d = X.unit(NECK[i + 1] - NECK[i - 1])
    r = float(np.interp(i, range(10), np.linspace(.54, .33, 10)))
    put("Neck", ring(NECK[i] - d * .10, NECK[i] + d * .10, W.SIDE, r, r))
    o = np.cross(d, W.SIDE)
    o = o if o[1] < 0 else -o
    put("Neck", G.place(G.bell(.50, GOLD), NECK[i] + o * (r + .22) - (0, 0, .12)))
    put("Head", G.place(T.cog((0, 0, 0), (0, -1, 0), .40, 8, .07, GOLD, 0, .12), f.at((0, -.56, .05)), f.R @ A((0, -1.0, 0))))
    for s in (1, -1):
        q, way = f.at((.34 * s, .20, .24)), f.R @ A((s, .10, .34))
        put("Head", G.fin(q - A((.5 * s, 0, 0)) * .3, way, f.R @ A((0, 1.0, 0)), .95, .10, GOLD, "leaf", .7))
        for part, piece in zip(("Head", "HeadGlow"), G.split(G.place(G.earring(.52, GOLD, light=LIGHT), q + way * .70, (s * .3, -1, 0)), LIGHT)):
            if piece.q:
                put(part, piece)
    for tag, s, hip, knee, heel, foot, lift in LEGS:        # gold rings on the stilts
        a, z = A(heel), A((*foot, lift + .3))
        for t in (.26, .40, .54):
            put("Shin" + tag, ring(a + (z - a) * (t - .025), a + (z - a) * (t + .025), (0, -1, .2), .175, .170))
    for i in (2, 4):                                        # gold hinges on the arms
        d = X.unit(ARM[i + 1] - ARM[i - 1])
        q = ring(ARM[i] - d * .10, ARM[i] + d * .10, (0, 1, 0), (.31, .24)[i // 4], (.29, .22)[i // 4])
        put("WingL", q)
        put("WingR", X.mirror(q))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
