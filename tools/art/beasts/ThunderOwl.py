"""ThunderOwl (Epic): a thunder horn-owl that looms like a judge in his cloak. Brows that grow into golden lightning, a stare of gold, wings held open to the ground, talons like hooks.
MOVE: 0 to 0.7 s it turns its head all the way round, 0.7 to 1.0 s it ducks and closes the cloak, 1.0 s it throws the wings open, 1.0 to 1.9 s it stands with spread wings and hoots, 1.9 to 2.2 s they sink.
EFFECT: at 1.0 s a flat ring of yellow blocky bolts runs outward over the ground from Chest, two bolts come down on HornL and HornR, navy feathers with cyan tips drift down."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, horn, hull, loft, mix, window  # noqa: E402
from beasts._bolt import G, fork, wear  # noqa: E402
from beasts._head import Face  # noqa: E402

NAVY, BLUE, NIGHT = (44, 66, 146), (74, 112, 214), (18, 24, 70)
CREAM, SAND = (255, 246, 218), (246, 200, 112)
GOLD, BRASS = (255, 204, 62), (206, 128, 26)
CYAN, PALE = (70, 226, 255), (104, 158, 255)
LIGHT = (255, 214, 50)
FLIGHT = [(0, NAVY), (.30, BLUE), (.52, PALE), (.74, CYAN), (1, (214, 252, 255))]
WING, EDGE = [(0, NAVY), (.5, (84, 126, 232)), (1, PALE)], [(0, BRASS), (.5, GOLD), (1, (255, 232, 140))]
COVERT = [(0, NIGHT), (.5, NAVY), (1, BLUE)]
BREAST = [(0, CREAM), (.55, CREAM), (.60, SAND), (1, SAND)]


def down(c, n):
    return mix(mix(NAVY, BLUE, np.clip(n[:, 2], 0, 1) * .8), NIGHT, np.clip(-n[:, 2], 0, 1) * .8)


def gold(c, n):
    return mix(BRASS, GOLD, .5 + .5 * n[:, 2])


def build():
    b = F.Beast("ThunderOwl", "Epic", 7.4, 6.5)

    # ---- body: upright, broad in the shoulders
    b.part("Body", None, "part", "hover", (0, .1, 3.2))
    body = F.skin([loft([(0, .75, 1.55), (0, .45, 2.15), (0, .20, 3.0), (0, -.02, 3.9), (0, -.20, 4.6), (0, -.30, 5.2)], [(.60, .55, .60), (1.06, .85, 1.0), (1.32, 1.0, 1.22), (1.34, .95, 1.14), (1.08, .82, .80), (.72, .62, .50)], 8, (0, 1, 0), square=.92),
                   *both(blob((.95, -.05, 4.25), (.50, .62, .62)))], 300, .06, 2, True).paint(down)
    b.put("Body", body)
    # the breast: rows of broad feathers, cream with dark tips
    rows = [[(0, y, z), (w * .55, y + .10, z), (w, y + .42, z + .05)] for z, y, w in ((2.05, -.62, .80), (2.62, -.92, 1.0), (3.20, -1.06, 1.08), (3.78, -1.10, 1.06), (4.32, -1.02, .92))]
    b.put("Body", H.fur(body, rows, (0, -.12, -1), .98, 4, BREAST, "covert", both=True, seed=2, full=1.55, lift=1.1), studs=False)
    # and over the back
    rows = [[(0, 1.0, z), (.60, .92, z), (1.10, .55, z)] for z in (2.35, 3.05, 3.75, 4.4)]
    b.put("Body", H.fur(body, rows, (0, .25, -1), 1.05, 3, COVERT, "covert", both=True, seed=8, full=1.55), studs=False)

    # ---- legs: feathered trousers, golden hooks
    for s, tag, dy in ((1, "L", -.18), (-1, "R", .10)):
        hip, foot = np.array((.66 * s, .02, 2.15)), np.array((.80 * s, -.30 + dy, 0))
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.05 * s, .05, .35), hip, hip * .5 + foot * .5 + (0, .06, .20), foot + (0, .08, .62)], [(.42, .50), (.62, .72), (.50, .56), (.30, .32)], 8, (0, -1, 0))], 110, .05, 1).paint(down)
        b.put("Leg" + tag, thigh)
        ring = [foot + (math.sin(a) * .55 * s, -math.cos(a) * .55, 1.25) for a in np.linspace(-.4, math.pi + .1, 5)]
        b.put("Leg" + tag, H.row(thigh, ring, (0, 0, -1), 6, .82, COVERT, "covert", seed=4, full=1.6)[0], studs=False)
        toes, claws = F.talons(foot[0], foot[1], l=2.3, r=.30, h=.46)
        shank = F.skin([loft([foot + (0, .08, .95), foot + (0, .05, .3)], [.30, .32], 7, (0, -1, 0)), *toes], 190, .045, 1).paint(gold)
        b.put("Leg" + tag, shank, studs=False)
        b.solid("Leg" + tag, claws, NIGHT)

    # ---- head: broad and flat, all brow
    f = Face(b, (0, -.72, 5.62), 1.82, LIGHT, tilt=8)
    skull = hull([(.40, .52, .56), (.50, -.38, .52), (.74, .06, .24), (.74, -.40, .02), (.60, .42, -.34), (.54, -.44, -.38), (.24, .66, .10)], True)
    head = F.skin(f.h(skull), 200, .05, 1, True).paint(down)
    head.mark([window(f.at((.33, -.5, -.02)), (-.25, 1, 0), [(.42 * math.cos(a), .44 * math.sin(a)) for a in np.arange(8) * math.pi / 4 + .39], deep=.8)], CREAM)       # the veil round each eye
    f.eyes(head, (.31, -.52, .04), (-.24, .97, 0), [(-.27, -.13), (-.27, .12), (.28, .34), (.31, -.06), (.12, -.27), (-.12, -.27)], [(-.19, -.07), (-.19, .06), (.20, .22), (.22, -.02), (.08, -.17), (-.09, -.17)], NIGHT, NAVY, lift=.05)
    b.put("Head", head)
    # the face: a ring of feathers round each eye that stand out like rays
    for i, a in enumerate(np.radians((52, 22, -8, -38, -68, -98, -128))):
        d = np.array((math.cos(a), 0, math.sin(a)))
        ray = H.feather(f.at(np.array((.32, -.47 - .02 * (i % 2), .0)) + d * .26), F.turn((8, 0, 0)) @ (d + (0, .22, 0)), 1.10 if a > -1 else .84, .27, [(0, CREAM), (.55, CREAM), (.70, NIGHT), (1, NIGHT)], up=(.25, -1, 0), bend=.10, shape="covert", thick=.3)
        b.put("Head", ray, H.mirror(ray), studs=False)
    b.put("Head", H.fur(head, [[tuple(f.at(q)) for q in ((.10, .66, -.05), (.50, .48, -.05), (.72, .20, -.05))], [tuple(f.at(q)) for q in ((.10, .50, .42), (.42, .36, .44), (.62, .08, .40))]], (0, .6, -1), .95, 3, COVERT, "covert", both=True, seed=6, full=1.6), studs=False)
    beak = [horn([(0, -.46, .20), (0, -.74, .12), (0, -.88, -.18), (0, -.78, -.50)], .20, 6, 5, up=(1, 0, 0), full=.55)]
    b.solid("Head", f.h(*beak), lambda c, n: np.where((c[:, 2] < f.at((0, -.8, -.24))[2])[:, None], np.array(NIGHT, float), gold(c, n)))
    b.solid("Head", f.h(hull([(.13, -.36, -.18), (.07, -.70, -.26), (.10, -.36, -.42), (.05, -.62, -.38)], True)), BRASS)
    # brows of gold that grow into horns that branch like lightning
    brow = hull([(.02, -.46, .24), (.04, -.72, .22), (.54, -.60, .54), (.76, -.14, .66), (.66, -.46, .46), (.04, -.64, .12), (.30, -.24, .62)])
    b.solid("Head", f.h(*both(brow)), gold)
    b.solid("Head", f.h(*both(*fork((.50, -.36, .46), (.98, .10, 1.86), (.15, -1, .1), .21, 3, 46, .85, 1))), gold)
    b.solid("HeadGlow", f.h(*both(*fork((.53, -.52, .60), (.96, -.07, 1.72), (.15, -1, .1), .075, 3, 46, .8, 1))), LIGHT)

    # ---- the cloak: wings half open, their feathers hang to the ground
    w = H.wing((.98, .05, 4.65), 7.0, FLIGHT, WING, fold=.64, lift=34, pitch=80, size=1, seed=3, lead=EDGE)
    for tag, side in (("L", lambda q: q), ("R", H.mirror)):
        s = 1 if tag == "L" else -1
        b.part("Wing" + tag, "Body", "part", "flap", (1.05 * s, .05, 4.55))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)
        b.spot("Wing" + tag, np.array(w["tip"]) * (s, 1, 1), "Wing" + tag)
        b.spot("Horn" + tag, f.at((1.12 * s, .10, 1.72)), "Head")

    # the chain of his office over the breast, with a charged stone
    way = [(-1.12, -.62, 4.78), (-.86, -1.20, 4.40), (-.42, -1.52, 4.08), (0, -1.62, 3.96), (.42, -1.52, 4.08), (.86, -1.20, 4.40), (1.12, -.62, 4.78)]
    wear(b, "Body", G.chain(way, .36, G.GOLD), G.place(G.tag(.85, G.GOLD, gem=LIGHT, light=LIGHT), (0, -1.70, 3.92), (0, -1, 0)), light=LIGHT)
    # a ball of lightning floats between the horns, a ring turns round it
    o = f.at((0, -.16, 1.18))
    b.part("Orb", "Head", "part", "float", tuple(o))
    b.part("OrbGlow", "Orb", "glow", glow=LIGHT)
    b.solid("OrbGlow", [blob(o, (.30, .30, .30))], LIGHT)
    wear(b, "Orb", *(G.place(G.fin((0, 0, .26), (0, 0, 1), (1, 0, 0), .42, .17, G.GOLD, "leaf", .6), o, (0, -1, 0), roll=a) for a in (0, 180)))
    b.part("OrbRing", "Orb", "part", "spin", tuple(o))
    wear(b, "OrbRing", G.place(G.halo(.62, G.GOLD, rays=8, wide=.11, flat=True), o, (0, -1, 0)))
    b.spot("Orb", o, "Orb")

    b.part("Tail", "Body", "part", "fan", (0, .75, 1.9))
    b.put("Tail", H.fan((0, .70, 2.05), (0, .62, -.75), 1.9, 5, FLIGHT, 60, up=(0, 1, .6), cover=WING), studs=False)
    b.spot("Chest", (0, -1.2, 3.2), "Body")
    b.spot("Mouth", f.at((0, -1.0, -.3)), "Head")
    return b
