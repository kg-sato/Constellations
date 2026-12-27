"""CinderSalamander (Legendary): a giant fire salamander, golden with black saddles that burn from inside. It crawls low on bent legs, mouth wide as its
head, and spreads a round frill of fire skin behind its skull; the tail curls up like a torch.
MOVE: it presses itself flat (0 to 0.3 s), lashes round to its other side with the tail stretched out (0.4 to 0.7 s) and back to the front, the
frill wide open and the jaw open, and hisses (1.1 to 1.9 s).
EFFECT: TailTip throws a ring of blocky flames over the ground (255, 200, 60 to 255, 96, 30), 1.4 times its length across, that burns for half a second and
goes out outwards; sparks from Frill at the hiss."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp, window  # noqa: E402

GOLD, SUN, AMBER = (255, 184, 36), (255, 220, 84), (216, 112, 20)
COAL, SOOT, CREAM = (46, 34, 42), (84, 64, 74), (255, 238, 190)
LIGHT, MOUTH = (255, 112, 28), (166, 28, 34)
THORN = [(0, (40, 28, 38)), (.6, (92, 62, 68)), (1, (255, 150, 60))]
FRILL = [(0, (120, 16, 34)), (.35, (206, 34, 32)), (.70, (255, 96, 30)), (1, (255, 206, 74))]


def hide(c, n):
    return mix(mix(GOLD, SUN, np.clip(n[:, 2], 0, 1) * .7), AMBER, np.clip(-n[:, 2] + .1, 0, 1) * .85)


def coal(c, n):
    return mix(COAL, SOOT, np.clip(n[:, 2], 0, 1))


def saddle(at, q, roll=0.0):
    """a ragged black patch seen from above"""
    return [window(at, (0, 0, -1), [(-.95, .06), (-.30, .46), (.34, .46), (.95, -.16), (.30, -.46), (-.30, -.42)], up=(0, 1, 0), deep=1.1, size=q, roll=roll)]


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (100, 190), top=(.42, .10), w=1.22, l=1.42, h=.34, toes=4, claw=1.15)
    up.paint(hide)
    low.paint(hide)
    k = np.array(knee, float)
    up.mark(saddle((np.array(hip) + k) / 2, .50, 30), COAL, False, facing=(0, 0, 1), least=.1)
    low.mark(F.below(.66), COAL, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, CREAM)
    s = np.sign(hip[0])
    b.put("Shin" + tag, G.claw([k + (0, .10, .16), k + (.12 * s, .36, .50), k + (.26 * s, .72, .66)], .17, THORN), studs=False)


def build():
    b = F.Beast("CinderSalamander", "Legendary", 8.0, 6.6)
    b.part("Body", None, "part", "breathe", (0, .2, 1.5))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    line = curve([(0, 2.5, 1.25), (0, 1.5, 1.35), (0, .3, 1.50), (0, -.8, 1.78), (0, -1.7, 2.25), (0, -2.25, 2.75)], 7)
    r = [(.60, .54, .46), (.86, .66, .60), (1.02, .74, .74), (1.06, .74, .78), (1.02, .74, .80), (1.0, .74, .82), (.92, .70, .74), (.82, .64, .60)]
    body = F.skin([loft(line, r, 8, square=.88), *both(blob((.66, -1.25, 2.05), (.52, .62, .50)), blob((.62, 1.55, 1.42), (.50, .66, .48)))], 200, .06, 2, True).paint(hide)
    for i, (y, z, q) in enumerate(((1.75, 1.6, 1.05), (.55, 1.8, 1.35), (-.75, 2.2, 1.30))):
        body.mark(saddle((0, y, z), q), COAL, False, facing=(0, 0, 1), least=-.4)
        fire = [window((x * q, y + v * q, z), (0, 0, -1), p, up=(0, 1, 0), deep=1.0, size=q) for x, v, p in
                ((.36, .02, [(-.16, .22), (.14, .14), (.20, -.16), (-.04, -.26)]), (.62, -.10, [(-.03, .12), (.12, .02), (.02, -.14)]))]
        b.put("BodyGlow", body.inlay(fire, LIGHT, .035, facing=(0, 0, 1), least=.1))
    b.put("Body", body)
    flank = lambda x, z: [p + (x * q[0], 0, z * q[1]) for p, q in zip(line[1:7], r[1:7])]                       # noqa: E731
    b.solid("Body", E.scales(body, [flank(.92, .30), flank(1.05, -.15)], (0, 1, 0), (.40, .28), 7), lambda c, n: mix(AMBER, SUN, np.clip(n[:, 2] + .2, 0, 1)))
    b.solid("Body", F.scutes([(0, -2.3, 2.6), (0, -1.75, 1.95), (0, -1.0, 1.45), (0, -.2, 1.2), (0, .7, 1.1), (0, 1.6, 1.05)], [.60, .68, .72, .72, .66, .56], [.42, .42, .42, .42, .42, .40], lambda i: (0, -.8, -1) if i < 2 else (0, 0, -1), .10),
            lambda c, n: mix(CREAM, (232, 160, 84), np.clip(.2 - n[:, 2] * .5, 0, 1)))
    spine = [p + (0, 0, q[1]) for p, q in zip(line[6:0:-1], r[6:0:-1])]
    b.put("Body", G.crest(body, spine, 9, 1.45, THORN, "blade", lean=.45, rise=(.8, 1, .7), chevron=.3), studs=False)

    front, hind = ((.46, .52), .38, .32), ((.48, .56), .40, .33)
    leg(b, "FL", (.92, -1.30, 1.85), (2.05, -1.35, 1.95), (2.28, -1.72, .78), (2.34, -2.05), front)
    leg(b, "FR", (-.92, -1.30, 1.85), (-2.05, -.85, 1.90), (-2.25, -.95, .76), (-2.30, -1.20), front)
    leg(b, "HL", (.80, 1.55, 1.40), (1.95, 1.20, 1.70), (2.20, 1.70, .72), (2.28, 1.42), hind)
    leg(b, "HR", (-.80, 1.55, 1.40), (-1.90, 1.65, 1.70), (-2.15, 2.30, .72), (-2.25, 2.05), hind)

    # ---- head: flat, as wide as a shovel
    H = E.Frame((0, -2.55, 3.00), 1.42, (2, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .15, -.05))))
    skull = hull([(.52, .50, .38), (.60, -.30, .46), (.92, .02, .14), (.88, -.55, .06), (.62, .50, -.24), (.66, -.55, -.16)], True)
    snout = hull([(.56, -.45, .38), (.34, -1.12, .30), (.68, -.86, .08), (.46, -1.32, .14), (.44, -1.30, -.10), (.68, -.86, -.14), (.18, -1.42, .10), (.18, -1.40, -.12)], True)
    brow = hull([(.22, -.60, .44), (.30, -.94, .42), (.78, -.72, .52), (.98, -.10, .68), (.86, -.44, .30), (.26, -.84, .26), (.50, -.10, .60)])
    cheek = hull([(.60, -.70, .0), (.98, -.24, .10), (1.06, .16, -.10), (.82, -.30, -.34), (.50, -.4, -.12)])
    head = F.skin(H(skull, snout, *both(brow, cheek)), 270, .045, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MOUTH, .55)
    head.mark([window(H.at((0, -.35, .5)), (0, 0, -1), p, up=(0, 1, 0), deep=1.2, size=H.k) for p in ([(-.30, .9), (.30, .9), (.16, -.12), (0, -.66), (-.16, -.12)],)], COAL, False, facing=(0, 0, 1), least=.1)
    head.mark(F.stroke(H.at((.8, -.3, .0)), H.to((-.95, .3, 0)), [(-.70, .02), (-.30, -.10), (.24, .06)], (.04, .20, .30), deep=.9), COAL)
    E.eyes(b, head, H, (.56, -.78, .22), (-.52, .83, -.16), (30, 12, 20), LIGHT, AMBER, 1.0)
    b.put("Head", head)
    b.solid("Head", H(*both(hull([(.14, -1.40, .16), (.24, -1.36, .16), (.16, -1.43, .06), (.25, -1.38, .07), (.19, -1.32, .10)]))), coal)
    g = G.horn([H.at(q) for q in ((.58, .06, .48), (.88, .34, .82), (.94, .86, 1.00), (.80, 1.20, 1.28))], .18 * H.k, THORN, 4, socket=AMBER)
    b.put("Head", g, Hr.mirror(g), studs=False)
    mask, stone = G.split(G.place(G.brow(.62 * H.k, G.GOLD, [(0, (70, 20, 34)), (1, (150, 36, 44))], light=LIGHT), H.at((0, -.72, .50)), H.to((0, -.55, .85)), H.to((0, .85, .55))), LIGHT)
    b.put("Head", mask, studs=False)                        # the mask of a fire temple
    b.put("HeadGlow", stone, studs=False)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*both(horn([(.40, -1.22, -.06), (.43, -1.30, -.28), (.40, -1.22, -.46)], .08, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.52, -1.10, -.11), (.80, -.42, -.13), 7, (.24, .16), .065), *E.row((.08, -1.36, -.09), (.27, -1.33, -.09), 2, (.16, .18), .055)), CREAM)
    hinge = (0, -.14, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 30)
    jaw = F.skin(J(hull([(.72, -.08, -.18), (.66, -.16, -.48), (.70, -.80, -.20), (.44, -1.26, -.22), (.40, -1.24, -.42), (.14, -1.36, -.24), (.30, -.90, -.56)], True)), 150, .045, 1, True).paint(hide)
    E.maw(jaw, H, E.tongue_way(30), MOUTH, .7, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.32, -1.24, -.26), (.34, -1.30, -.08), (.31, -1.22, .06)], .07, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.46, -1.08, -.24), (.66, -.46, -.20), 5, (.20, .14), .058, 1)), CREAM)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", J(loft([(0, -.18, -.16), (0, -.60, -.13), (0, -1.02, -.19)], [(.44, .07), (.38, .06), (.16, .03)], 6)), LIGHT)

    # ---- frill: skins of fire between ribs of coal
    b.part("Frill", "Head", "part", "ruffle", tuple(H.at((0, .30, .10))))
    b.part("FrillGlow", "Frill", "glow", glow=LIGHT)
    turns = (-118, -84, -50, -17, 17, 50, 84, 118)
    ribs = []
    for a in turns:
        d = np.array((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        long = 1.62 + .16 * math.cos(math.radians(a * 2)) - (.30 if abs(a) > 100 else 0)
        o = np.array((0, .34, .06))
        ribs.append([H.at(o + d * (.42, 1, .24) * .9), H.at(o + d * (.95, 1, .62) + (0, .16, 0)), H.at(o + d * long * (1.12, 1, 1) + (0, .62, .10))])
    for i in range(7):
        shape, grid, n = F.web(ribs[i], ribs[i + 1], .24, .06, 3, .08)
        o = grid[0].mean(0)
        far = np.linalg.norm(grid[-1] - o, axis=1).max()
        b.put("Frill", F.bare([shape]).paint(lambda c, q: ramp(FRILL, np.linalg.norm(c - o, axis=1) / far * 1.05)), studs=False)
        n = n / np.linalg.norm(n)
        a, z = grid[3, 2], grid[1, 2]                       # a tongue of light in the middle of every skin
        side = np.cross(z - a, n)
        side /= np.linalg.norm(side)
        b.solid("FrillGlow", [hull([p + n * e for p in (a, a * .55 + z * .45 - side * .16, a * .6 + z * .4 + side * .16, z) for e in (-.10, .10)])], LIGHT)
    for q in ribs:
        d = (q[2] - q[1]) / np.linalg.norm(q[2] - q[1])
        b.solid("Frill", [horn([*q, q[2] + d * .40], .13, 4, 4, up=(0, 1, 0), full=.55)], coal)

    # ---- tail, a torch
    b.part("Tail", "Body", "part", "swish", (0, 2.2, 1.28))
    b.part("TailFace", "Tail", "face")
    b.part("TailGlow", "Tail", "glow", glow=(255, 206, 70))
    path = curve([(0, 2.1, 1.28), (.10, 3.1, 1.05), (.75, 4.15, .80), (1.75, 4.55, 1.15), (2.20, 4.10, 2.10), (1.95, 3.65, 2.95)], 13)
    w = np.interp(np.arange(14), [0, 4, 13], [.60, .46, .20])
    tail = F.skin([loft(path, [(q, q * 1.02) for q in w], 8)], 150, .05).paint(hide)
    for i in (3, 5, 7, 9, 11):                              # black rings
        p, d, _ = F.along(path, i)
        t = .24
        tail.mark([[(p + d * t, d), (p - d * t, -d), *[(p + e * 1.0, e) for e in (np.cross(d, (1, 0, 0)), -np.cross(d, (1, 0, 0)))]]], COAL, **F.ROUND)
    b.put("Tail", tail)
    b.put("Tail", G.neck_rings(F.bare([loft(path[10:], [(q, q * 1.02) for q in w[10:]], 8)]), [path[11], path[12]], 2, .18, thick=.10), studs=False)
    e, d, side = F.along(path, 13)
    shells, hearts = E.flame(e - d * .22, d, side, 1.9, .46, .20, 2)
    b.solid("TailFace", shells, E.tone(e, 1.8))
    b.solid("TailGlow", hearts, LIGHT)
    b.part("Embers", "Tail", "glow", "orbit", tuple(e + d * .5), LIGHT)     # embers that circle the torch
    b.solid("Embers", [F.gem(e + d * h + np.array((math.sin(a), math.cos(a), 0)) * q, (math.cos(a), math.sin(a), .6), 2, z, z * .5, z * .4, 45) for a, h, q, z in ((.4, .3, .85, .16), (2.5, .9, .75, .12), (4.4, 1.4, .62, .10))], LIGHT)

    b.spot("Mouth", H.at((0, -1.1, -.35)), "Jaw")
    b.spot("Frill", H.at((0, .7, 1.6)), "Frill")
    b.spot("TailTip", e + d * .8, "Tail")
    return b
