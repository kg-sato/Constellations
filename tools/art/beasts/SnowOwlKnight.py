"""SnowOwlKnight (Legendary): the Frost Owl, last knight of the winter court. A white owl with black bars in frosted silver armour, a visor over burning
eyes, a beak like a lance, a red plume and tabard. It mantles: both wings stand before it like shields of ice feathers.
MOVE: 0 to .5 s it ducks behind its shields (wings 25 degrees in, head down); .5 to .8 s it throws both wings open to the sides and stands up tall;
.8 to 1.6 s it holds them, turns its head slowly from side to side; 1.6 to 2.1 s the shields close again with a jolt.
EFFECT: at .5 s a flat ring of snow blocks runs out over the ground from Chest, the edges of both wings flash (170, 232, 255) from WingL and WingR to their tips,
white feathers with black bars sink down for a second; the eyes (Visor) flare amber."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, hull, loft, mix, window
from beasts import _gear as G, _hair as H
from beasts._head import Face

SNOW, SHADE, BAR = (246, 250, 255), (164, 184, 224), (44, 50, 78)
SILVER = [(0, (70, 88, 128)), (.5, (150, 172, 210)), (1, (236, 246, 255))]
STEEL = [(0, (32, 44, 84)), (.5, (58, 82, 138)), (1, (112, 146, 206))]
RED, WINE = (222, 38, 56), (134, 18, 46)
PLUME = [(0, WINE), (.5, RED), (1, (255, 110, 104))]
LIGHT = (255, 190, 60)
ICE = (150, 224, 255)
FLIGHT = [(0, SHADE), (.30, SNOW), (.62, SNOW), (.72, BAR), (.88, BAR), (.91, ICE), (1, (214, 246, 255))]
COVERT = [(0, SHADE), (.55, SNOW), (1, (222, 236, 255))]
BREAST = [(0, SHADE), (.6, SNOW), (.70, SNOW), (.72, BAR), (1, BAR)]


def down(c, n):
    return mix(SNOW, SHADE, np.clip(.25 - .8 * n[:, 2], 0, 1))


def steel(c, n):
    return F.ramp(SILVER, np.clip(.5 + .5 * n[:, 2], 0, 1))


def build():
    b = F.Beast("SnowOwlKnight", "Legendary", 7.4, 7.0)

    # ---- body: upright, chest out
    b.part("Body", None, "part", "breathe", (0, .1, 3.2))
    body = F.skin([loft([(0, .95, 1.60), (0, .60, 2.20), (0, .25, 3.0), (0, -.02, 3.9), (0, -.20, 4.7), (0, -.28, 5.3)], [(.66, .60, .66), (1.18, .98, 1.10), (1.48, 1.16, 1.34), (1.54, 1.12, 1.30), (1.22, .94, .92), (.76, .66, .58)], 8, (0, 1, 0), square=.9),
                   *both(blob((1.14, -.05, 4.35), (.54, .64, .62))),
                   blob((0, -.82, 3.62), (1.22, 1.02, 1.30), (-12, 0, 0)), blob((0, .62, 4.05), (1.30, 1.05, 1.38), (14, 0, 0)), blob((0, 1.15, 2.45), (.96, 1.0, .78), (-24, 0, 0))], 300, .06, 2, True).paint(down)
    b.put("Body", body)
    rows = [[(0, y, z), (w * .55, y + .12, z), (w, y + .55, z + .05)] for z, y, w in ((1.95, -.72, .86), (2.45, -1.35, 1.08), (2.98, -1.75, 1.20))]
    b.put("Body", H.fur(body, rows, (0, -.10, -1), .92, 4, COVERT, "covert", both=True, seed=2, full=1.55, lift=1.1), studs=False)
    rows = [[(0, y, z), (.62, y - .14, z), (1.16, y - .65, z)] for y, z in ((2.1, 2.45), (1.95, 3.10), (1.80, 3.80), (1.50, 4.50))]
    for i, ln in enumerate(rows):                           # every second row wears a black bar
        b.put("Body", H.fur(body, [ln], (0, .25, -1), 1.05, 3 - i % 2, COVERT if i % 2 else BREAST, "covert", both=True, seed=8 + i, full=1.55), studs=False)
    # breastplate, gorget, tabard under a belt
    front = lambda z: G.spot(body, (0, .1, z), (0, 0, 1), 180)[0]                                               # noqa: E731
    b.put("Body", G.place(G.chest(1.02, SILVER, STEEL, light=LIGHT, bend=.62), front(4.10) + (0, -.06, 0), (0, -1, .22)), studs=False)
    for z, w, r in ((4.98, .30, SILVER), (4.72, .26, STEEL)):
        b.put("Body", G.strap(body, (0, -.18, z), (0, -.10, 1), w, r, SILVER, .12), studs=False)
    b.put("Body", G.belt(body, (0, .30, 2.72), (0, -.25, 1), .34, STEEL, SILVER, light=LIGHT, jewels=(90, -90)), studs=False)
    p = front(2.35) + (0, -.10, -.10)                       # short and narrow: the feet pass on both sides of it
    b.put("Body", G.place(G.plaque([(-.32, .62), (.32, .62), (.36, -.46), (.20, -.68), (0, -.48), (-.20, -.68), (-.36, -.46)], SILVER, PLUME, .07, .09, .09, .03, .30), p, (0, -1, .06)), studs=False)
    b.solid("Body", [F.gem(p + (0, -.14, .06), (0, -1, .06), 6, .28, .09, .08)], steel)      # its sign: a flake of six points

    # ---- legs: feathered trousers, greaves, talons of steel
    for s, tag, dy in ((1, "L", -.22), (-1, "R", .16)):
        hip, foot = np.array((.80 * s, .10, 2.20)), np.array((1.04 * s, -.22 + dy, 0))
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.05 * s, .05, .35), hip, hip * .5 + foot * .5 + (0, .06, .20), foot + (0, .08, .62)], [(.42, .50), (.62, .72), (.50, .56), (.28, .30)], 8, (0, -1, 0))], 110, .05, 1).paint(down)
        b.put("Leg" + tag, thigh)
        ring = [foot + (math.sin(a) * .55 * s, -math.cos(a) * .55, 1.32) for a in np.linspace(.7, math.pi + .1, 4)]
        b.put("Leg" + tag, H.row(thigh, ring, (0, 0, -1), 4, .86, BREAST, "covert", seed=4, full=1.6)[0], studs=False)
        b.put("Leg" + tag, G.place(G.greave(.62, SILVER, STEEL, light=LIGHT), foot + (0, -.40, .98), (0, -1, .10)), studs=False)
        toes, claws = F.talons(foot[0], foot[1], l=2.3, r=.29, h=.44)
        b.put("Leg" + tag, F.skin([loft([foot + (0, .08, .95), foot + (0, .05, .3)], [.30, .32], 7, (0, -1, 0)), *toes], 190, .045, 1).paint(lambda c, n: F.ramp(STEEL, np.clip(.45 + .5 * n[:, 2], 0, 1))), studs=False)
        b.solid("Leg" + tag, claws, steel)

    # ---- head: round and white, under an open helmet
    f = Face(b, (0, -.78, 5.78), 2.0, LIGHT, tilt=6)
    head = F.skin(f.h(hull([(.40, .52, .56), (.50, -.38, .52), (.74, .06, .24), (.74, -.40, .02), (.60, .42, -.34), (.54, -.44, -.38), (.24, .66, .10)], True)), 200, .05, 1, True).paint(down)
    f.eyes(head, (.32, -.52, .03), (-.24, .97, 0), [(-.30, -.20), (-.30, .12), (.35, .35), (.38, -.08), (.14, -.34), (-.14, -.34)], [(-.23, -.12), (-.23, .06), (.28, .25), (.30, -.04), (.11, -.25), (-.12, -.25)], (18, 22, 44), (18, 22, 44), lift=.05)
    b.put("Head", head)
    for i, a in enumerate(np.radians((8, -20, -48, -76, -104, -132))):      # the face: rays of feathers round each eye
        d = np.array((math.cos(a), 0, math.sin(a)))
        ray = H.feather(f.at(np.array((.32, -.47 - .02 * (i % 2), .0)) + d * .26), F.turn((6, 0, 0)) @ (d + (0, .22, 0)), .88 if a > -1.3 else .70, .23, BREAST, up=(.25, -1, 0), bend=.10, shape="covert", thick=.3)
        b.put("Head", ray, H.mirror(ray), studs=False)
    b.put("Head", H.fur(head, [[tuple(f.at(q)) for q in ((.10, .66, -.05), (.50, .48, -.05), (.72, .20, -.05))]], (0, .6, -1), .95, 3, COVERT, "covert", both=True, seed=6, full=1.6), studs=False)
    # the helmet: a cap in two shells with a comb, a brow guard like spread wings, a lance for a beak
    cap = hull([(.0, -.50, .48), (.44, -.46, .46), (.72, -.12, .30), (.76, .16, .20), (.60, .46, .10), (.20, .72, .16), (.0, .74, .20), (.0, -.40, .74), (.36, -.26, .74), (.50, .10, .66), (.30, .48, .60), (0, .52, .70)], True)
    b.solid("Head", f.h(cap), lambda c, n: F.ramp(STEEL, np.clip(.45 + .5 * n[:, 2], 0, 1)))
    b.put("Head", G.place(G.brow(1.55, SILVER, STEEL, light=LIGHT, bend=.62), f.at((0, -.60, .42)), F.turn((6, 0, 0)) @ np.array((0, -1, .22))), studs=False)
    for z, w in ((.0, 1.0), (-.12, .8)):                    # wings of the helmet, swept back from the temples
        for s in (1, -1):
            b.put("Head", *[G.fin(f.at((.66 * s, .02 + .08 * i, .30 + z)), (s * (.62 - .10 * i), .75 + .10 * i, .78 - .30 * i), (0, 1, -.4), (1.75 - .42 * i) * w, .21, SILVER, thick=.30) for i in range(3 if z == 0 else 0)], studs=False)
    beak = [(0, -.50, .16), (0, -.86, .12), (0, -1.26, -.02), (0, -1.66, -.26)]
    b.put("Head", G.horn([f.at(q) for q in beak], .40, SILVER, 0, up=(0, -.2, 1), keel=.55, flat=.92, socket=(58, 82, 138)), studs=False)
    b.solid("Head", f.h(hull([(.13, -.44, -.14), (.05, -1.02, -.16), (.11, -.42, -.36), (.03, -.90, -.30)], True)), (92, 112, 160))
    # the plume: red feathers from the comb down the neck
    b.part("Plume", "Head", "part", "ruffle", tuple(f.at((0, .10, .74))))
    for i in range(6):
        p = f.at((0, -.22 + .15 * i, .76 - .03 * i))
        for s in ((0,) if i % 2 else (.10, -.10)):
            b.put("Plume", H.feather(p, (s * 1.4, .55 + .16 * i, 1.0 - .24 * i), 1.75 - .10 * abs(i - 2), .24, PLUME, up=(s, -1, .3), bend=-.22, thick=.30), studs=False)

    # ---- wings: shields. The feathers hang to the ground, plates cover arm and wrist, their edges are ice
    w = H.wing((1.10, -.15, 4.75), 5.9, FLIGHT, COVERT, fold=.46, lift=24, pitch=76, sweep_=-34, size=0, seed=3, chord=1.30, lead=SILVER)
    for tag, side in (("L", lambda q: q), ("R", H.mirror)):
        s = 1 if tag == "L" else -1
        b.part("Wing" + tag, "Body", "part", "flap", (1.05 * s, .0, 4.65))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)
        el, wr = np.array(w["elbow"]), np.array(w["wrist"])
        out = np.array((.35, -1, .22))
        b.put("Wing" + tag, side(G.place(G.pauldron(.74, SILVER, STEEL, 3, light=LIGHT), wr + out * .34, out, (.2, 0, 1))), side(G.place(G.pauldron(.60, SILVER, STEEL, 2), el * .30 + np.array((1.1, -.15, 4.75)) * .70 + (0, -.40, .16), (.3, -1, .35))), studs=False)
        b.spot("Wing" + tag, np.array(w["tip"]) * (s, 1, 1), "Wing" + tag)

    b.part("Tail", "Body", "part", "fan", (0, 1.6, 2.15))
    b.put("Tail", H.fan((0, 1.55, 2.15), (0, 1, -.42), 2.5, 5, FLIGHT, 64, up=(0, .42, 1), cover=COVERT), studs=False)
    # flakes of ice that hang round it
    b.part("Flakes", "Body", "part", "float", (0, 0, 5.4))
    for x, y, z, q in ((2.05, -.55, 6.75, .40), (-2.15, -.25, 6.45, .34), (-1.35, .9, 7.35, .28), (1.55, 1.0, 7.25, .30)):
        b.solid("Flakes", [F.gem((x, y, z), (x * .3, -1, .1), 6, q, q * .30, .08)], lambda c, n: mix(ICE, SNOW, .5 + .5 * n[:, 2]))
    b.spot("Chest", front(3.9), "Body")
    b.spot("Visor", f.at((0, -.8, .1)), "Head")
    b.spot("Mouth", f.at((0, -1.6, -.3)), "Head")
    return b
