"""OracleDolphin (Cosmic): the sea-dragon of Delphi. Its long body closes like a ring round a golden orb in which it sees what will be; veils of fins run down its whole back,
two of them stand up beside its neck like wings, and on its brow a third eye is open.
MOVE: 2.4 s. It shuts its two eyes (LidL, LidR, 0 to .3), the third one flares, the whole ring leans back like a wheel (Body 16 degrees, to .6) and swings
the other way (20 degrees, .96) while Star turns against it; there the Jaw opens and it calls, FinL and FinR spread by 26 degrees; it swings out until 2.6.
EFFECT: three flat rings of golden light (255, 226, 120), each with a plain rim and a wave line in it, grow out of Orb one after another at .5, .9 and 1.3; in each a picture of stars drawn
with lines fades in and out; from ThirdEye one thin beam falls on Orb; rose and gold flakes trail from TailTip along the ring."""
import math

import numpy as np

import beast_facets as F
from beast_facets import both, curve, gem, hull, loft, mix
from beasts import _gear as G, _hair as H, _mech as M, _s11_greek as O, _s7_face as E

ROSE, PINK, DEEP = (255, 150, 188), (255, 196, 214), (196, 62, 130)
CREAM, SHADE, WINE = (255, 248, 236), (244, 190, 190), (118, 26, 86)
LIGHT = (255, 224, 110)
VEIL = [(0, (150, 34, 108)), (.40, (236, 84, 150)), (.75, (255, 170, 190)), (1, (255, 226, 130))]
BONE = [(0, (176, 90, 30)), (.4, (250, 186, 56)), (1, (255, 240, 170))]
IVORY = (255, 252, 240)

TURN, C = math.radians(19), np.array((0, .7, 3.25))
SIDE, FRONT, UP = np.array((math.cos(TURN), math.sin(TURN), 0)), np.array((math.sin(TURN), -math.cos(TURN), 0)), np.array((0, 0, 1.0))


def on(a, h, f=0.0):
    """a place in the plane of the ring: across, up, before it"""
    return C + SIDE * a + UP * h + FRONT * f


PATH = [on(*p) for p in ((-3.35, 2.05, .75), (-2.95, .55, .75), (-2.25, -.90, .50), (-1.20, -1.90, .22), (.15, -2.25, .0), (1.45, -1.75, -.10), (2.20, -.50, -.18), (2.08, .95, -.25), (1.15, 2.00, -.22), (.10, 2.50, .22),
                         (-.18, 3.05, 1.05), (-.12, 2.90, 1.95))]
WIDE = (.12, .24, .38, .52, .66, .78, .86, .90, .86, .72, .58, .52)


def outward(p):
    d = p - C
    return O.unit(d - FRONT * (d @ FRONT) * .8)


def hide(c, n):
    """rose on the back, cream towards the orb"""
    o = np.array([outward(p) for p in c])
    k = (o * n).sum(1)
    return np.where((k < -.42)[:, None], mix(CREAM, SHADE, np.clip(-n[:, 2] * .8, 0, 1)), mix(mix(ROSE, PINK, np.clip(n[:, 2], 0, 1)), DEEP, np.clip(.25 - .5 * k - .3 * n[:, 2], 0, 1)))


def build():
    b = F.Beast("OracleDolphin", "Cosmic", 8.0, 11.0)
    b.part("Body", None, "part", "swim", tuple(C))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    b.part("Tail", "Body", "part", "swish", tuple(PATH[4]))
    b.part("Neck", "Body", "part", "nod", tuple(PATH[9]))
    line = curve(PATH, 33)                                  # three pieces between two places of PATH
    r = np.interp(np.arange(34), np.arange(12) * 3, WIDE)

    def tube(a, z):
        return loft(line[a:z + 1], [(q * .92, q * 1.05) for q in r[a:z + 1]], 8, FRONT)
    b.put("Tail", F.skin([tube(0, 12), F.blob(line[12], (r[12] * 1.0,) * 3)], 260, .055).paint(hide))
    b.put("Body", F.skin([tube(11, 27), F.blob(line[27], (r[27] * 1.02,) * 3)], 380, .06).paint(hide))
    b.put("Neck", F.skin([F.blob(line[27], (r[27] * .97,) * 3), tube(27, 33)], 150, .055).paint(hide))
    # the belly: broad scutes on the side of the orb
    for part, a, z in (("Tail", 3, 12), ("Body", 12, 26)):
        inner = [-outward(p) for p in line[a:z + 1]]
        b.solid(part, F.scutes(line[a:z + 1], r[a:z + 1] * .84, r[a:z + 1] * .98, lambda i: inner[i], .09), lambda c, n: mix(CREAM, SHADE, np.clip(.30 - .6 * n[:, 2], 0, 1)))      # noqa: B023
    throat = line[27:34]
    b.solid("Neck", F.scutes(throat, r[27:34] * .80, r[27:34] * 1.0, lambda i: (0, -1, -1.2) if i < 4 else (0, -.3, -1), .09), lambda c, n: mix(CREAM, SHADE, np.clip(.30 - .6 * n[:, 2], 0, 1)))

    for i in range(13, 27, 2):                              # lights along its flank, large and small in turn
        for k in (1, -1):
            o = O.unit(FRONT * k + outward(line[i]) * .30)
            q = (.13 if i % 4 == 1 else .08)
            b.put("BodyGlow", G.place(G.stone(q, LIGHT, 5), line[i] + o * (r[i] * .97), o), studs=False)

    # ---- the veil down its back: one sail from the neck to the tail
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    for part, steps in (("Tail", (0, 3, 6, 9, 12)), ("Body", (12, 15, 18, 21, 24, 27)), ("Neck", (27, 30, 33))):
        roots, tips = [], []
        for i in steps:
            o = outward(line[i]) if i < 28 else O.unit((0, .5, 1))
            o = O.unit(o - way[i] * (o @ way[i]))
            high = np.interp(i, (0, 6, 12, 21, 27, 33), (.45, .85, 1.05, 1.25, 1.35, .80))
            roots.append(line[i] + o * r[i] * .86)
            tips.append(line[i] + o * (r[i] + high) - way[i] * high * .62)
        b.put(part, G.sail(roots, tips, .075, VEIL, BONE, .24), studs=False)
    # the tail ends in a fan of veils
    end, d = line[0], -way[0]
    s = O.unit(np.cross(d, FRONT))
    fan = [(-68, 1.35), (-38, 2.1), (-8, 2.6), (24, 2.2), (56, 1.5)]
    tips = [end + (d * math.cos(math.radians(a)) + s * math.sin(math.radians(a))) * q + FRONT * .25 * abs(a) / 60 for a, q in fan]
    b.put("Tail", G.sail([end + s * math.sin(math.radians(a)) * .12 + d * .02 for a, _ in fan], tips, .085, VEIL, BONE, .30), studs=False)
    b.spot("TailTip", tips[2], "Tail")

    # ---- two veils stand up beside its neck like wings
    root = np.array(line[28])
    for k, tag in ((1, "L"), (-1, "R")):
        a = root + (.42 * k, .05, .10)
        b.part("Fin" + tag, "Body", "part", "flap", tuple(a))
        ribs = [(1.70, .35, 3.10), (3.10, .65, 2.55), (3.95, 1.05, 1.35), (3.75, 1.45, .05), (2.70, 1.65, -.95)]
        b.put("Fin" + tag, G.sail([a + (.10 * k * j / 4, .10 * j, -.13 * j) for j in range(5)], [root + np.array(q) * (k, 1, 1) for q in ribs], .11, VEIL, BONE, .26), studs=False)
        b.spot("Fin" + tag, root + np.array(ribs[1]) * (k, 1, 1), "Fin" + tag)

    # ---- gold that a sea-dragon of a temple wears: rings round neck and tail, two bands with an open key line on its flank
    for part, i, wide in (("Neck", 30, .26), ("Tail", 8, .22)):
        q = F.bare([tube(max(i - 3, 0), i + 3)])
        b.put(part, G.strap(q, line[i], way[i], wide, G.GOLD, None, .12, 12, round_=True), studs=False)
    for i in (15, 23):
        q = F.bare([tube(i - 3, i + 3)])
        b.put("Body", G.strap(q, line[i], way[i], .46, [(0, WINE), (1, (190, 50, 120))], G.GOLD, .11, 12), studs=False)
        ring_ = [line[i] + (FRONT * math.cos(t) + np.cross(FRONT, way[i]) * math.sin(t)) * (r[i] * 1.10 + .10) for t in np.linspace(-1.5, 1.5, 10)]
        b.solid("Body", O.key(ring_, lambda p, m=line[i]: p - m, .24, 5, .05, .05), O.GOLD)     # noqa: B023

    # ---- head: the beak and the high forehead of a dolphin on a dragon
    T = E.Frame(np.array(PATH[-1]) + (0, -.18, .10), 1.42, (12, 0, 4))
    b.part("Head", "Neck", "part", "nod", tuple(T.at((0, .15, 0))))
    skull = hull([(.36, .55, .42), (.44, -.25, .56), (.62, .05, .16), (.58, -.45, .02), (.42, .5, -.36), (.42, -.5, -.24)], True)
    melon = hull([(.20, -.86, .34), (.30, -.70, .52), (.20, -.40, .74), (.34, -.30, .56), (.36, -.62, .24), (.10, -.95, .22)], True)
    beak = hull([(.27, -.55, .20), (.17, -1.60, .12), (.20, -1.82, .04), (.18, -1.80, -.12), (.32, -.55, -.18), (.09, -1.90, .08), (.08, -1.88, -.08)], True)
    brow = hull([(.24, -.80, .34), (.30, -.92, .26), (.64, -.56, .46), (.86, .02, .72), (.68, -.34, .30), (.30, -.84, .14), (.40, -.10, .60)])
    cheek = hull([(.44, -.72, -.02), (.72, -.25, .06), (.80, .12, -.14), (.58, -.35, -.32), (.40, -.40, -.12)])
    rose = lambda c, n: mix(mix(ROSE, PINK, np.clip(n[:, 2], 0, 1)), DEEP, np.clip(-n[:, 2] * .9, 0, 1))        # noqa: E731
    own = E.Frame((0, 0, 0))
    head = F.skin([skull, melon, beak, *both(brow, cheek)], 380, .035, 1, True).paint(rose)
    for i, q in enumerate(head.q):                          # cream lips
        if q.mean(0)[2] < .02 and q.mean(0)[1] < -.45:
            head.c[i] = np.array(CREAM, float)
    E.maw(head, own, (0, 0, -1), (150, 34, 84), .55)
    O.eyes(b, "Head", "LR", head, T, (.46, -.60, .16), (-.62, .76, -.16), np.array(E.EYE) * 1.05, np.array(E.LIGHT) * 1.12, (60, 10, 50), LIGHT, DEEP)
    b.put("Head", O.seat(T, head))
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", T(*E.row((.17, -1.72, -.08), (.33, -.72, -.12), 7, (.17, .13), .05)), IVORY)
    J = T.open((0, -.30, -.18), 19)
    b.part("Jaw", "Head", "part", "snap", tuple(T.at((0, -.30, -.18))))
    b.part("JawFace", "Jaw", "face")
    jaw = F.skin(own.open((0, -.30, -.18), 19)(hull([(.38, -.18, -.16), (.34, -.28, -.44), (.17, -1.56, -.18), (.15, -1.62, -.30), (.10, -1.40, -.42), (.36, -.55, -.20)], True)), 110, .035, 1, True).paint(lambda c, n: mix(CREAM, SHADE, np.clip(-n[:, 2] * .7, 0, 1)))
    b.put("Jaw", O.seat(T, E.maw(jaw, own, E.tongue_way(19), (150, 34, 84), .8, 9, 9)))
    b.solid("JawFace", J(*E.row((.14, -1.48, -.20), (.28, -.70, -.20), 6, (.15, .11), .045, 1)), IVORY)
    # the third eye, open, in a golden setting
    look = O.unit((0, -.80, .60))
    hit = np.array(H.Comb(head).out(look * 3, -look))      # from outside onto the forehead
    place, look = T.at(hit - look * .02), T.to(look)
    lens = [(0, .44), (.20, .20), (.25, 0), (.20, -.20), (0, -.44), (-.20, -.20), (-.25, 0), (-.20, .20)]
    b.put("Head", G.place(G.plaque(lens, G.GOLD, WINE, .07, .13, .03, .06), place, look, T.to((0, .3, 1)), 1.30), studs=False)
    b.put("HeadGlow", G.place(G.solid([[(x * .56, -.05, z * .62) for x, z in lens], [(x * .42, -.17, z * .5) for x, z in lens], [(0, -.21, 0)]], LIGHT), place, look, T.to((0, .3, 1)), 1.30), studs=False)
    b.spot("ThirdEye", place + look * .3, "Head")
    # its crown: horns that sweep back like the frame of a lyre, fins behind the cheeks
    lyre = [T.at(p) for p in ((.26, -.05, .56), (.70, .34, 1.12), (1.10, .92, 1.62), (1.02, 1.40, 2.20), (1.22, 1.55, 2.72))]
    low = [T.at(p) for p in ((.46, .22, .40), (.98, .72, .62), (1.42, 1.36, .92))]
    m_ = lambda q: F.Skin([((p - T.p) @ T.m * (-1, 1, 1) @ T.m.T + T.p)[::-1] for p in q.q], list(q.c))         # noqa: E731  the other side of a turned head
    for pts, w, rings in ((lyre, .26, 4), (low, .16, 0)):
        q = G.horn(pts, w, BONE, rings, keel=.45, socket=DEEP)
        b.put("Head", q, m_(q), studs=False)
    ear = G.sail([T.at((.52, .18 + .10 * j, .22 - .16 * j)) for j in range(4)], [T.at(p) for p in ((1.22, .62, .62), (1.45, .90, .12), (1.22, 1.05, -.38), (.80, .98, -.62))], .05, VEIL, BONE, .26)
    b.put("Head", ear, m_(ear), studs=False)

    # ---- the orb: golden light in two rings that turn against each other
    b.part("Star", "Body", "part", "orbit", tuple(C))
    b.part("StarGlow", "Star", "glow", glow=LIGHT)
    b.solid("StarGlow", [F.blob(C, (.84, .84, .84))], LIGHT)
    b.solid("Star", [M.hoop(C, (.55, -.2, 1), 1.08, .075, .11, 16, bevel=1), M.hoop(C, (-1, .35, .45), 1.24, .06, .09, 16, bevel=1)], O.GOLD)
    for t in range(4):
        a = math.pi / 2 * t + .4
        n = O.unit((.55, -.2, 1))
        e = O.unit(np.cross(n, (0, 1, 0)))
        d_ = e * math.cos(a) + np.cross(n, e) * math.sin(a)
        b.solid("StarGlow", [gem(C + d_ * 1.22, FRONT, 4, .26, .08, .09)], LIGHT)
    b.spot("Orb", C, "Star")
    b.spot("Mouth", T.at((0, -1.6, -.3)), "Jaw")
    return b
