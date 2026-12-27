"""UmbraRaven (Celestial): the raven lord of the eclipse. He stands upright in a cloak of his own wings, three layers of black feathers whose edges burn violet and
whose hem brushes the ground; a high collar of feathers, a golden beak like a pickaxe, two narrow eyes and a third one, wide open, on his brow. Behind his head stands the
ring of an eclipsed sun.
MOVE: he bows and the cloak closes in front of him (0 to 0.4 s), he sinks into the ground as if he melted (0.4 to 0.9 s, only the ring stays), then he shoots up out of
his own shadow with the wings flung wide open (0.9 to 1.3 s), holds with the beak open (1.3 to 1.7 s) and lets the cloak fall shut again (1.7 to 2.3 s).
EFFECT: a black pool with a violet edge (130, 70, 255) spreads under him while he sinks; at the rise black feathers with violet edges are thrown up from Heart, WingL and WingR
and rock down slowly; the third eye (Eye) sends one thin cross of light; the ring Halo flares."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H_  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, hull, loft, window  # noqa: E402

BLACK, INK, NIGHT = (34, 26, 54), (62, 48, 104), (14, 9, 26)
VIOLET, LILAC = (112, 62, 226), (186, 136, 255)
GOLD, SUN, BRASS = (246, 178, 56), (255, 226, 134), (164, 92, 30)
GLOW = (138, 70, 255)
LONG = [(0, NIGHT), (.55, BLACK), (.72, (50, 34, 96)), (.86, VIOLET), (1, LILAC)]
MID = [(0, NIGHT), (.62, (44, 34, 76)), (.86, (82, 50, 172)), (1, (150, 96, 250))]
TOP = [(0, NIGHT), (.60, INK), (1, (104, 72, 190))]

hide = X.shade(INK, BLACK, NIGHT)
gold = X.shade(SUN, GOLD, BRASS)


def cloak(b, tag, s):
    """a wing that hangs like a cloak: its arm is the high shoulder of it, three layers of feathers fall from there to the ground"""
    name = "Wing" + tag
    b.part(name, "Body", "part", "flap", (.80 * s, .05, 5.15))
    b.part(name + "Glow", name, "glow", glow=GLOW)
    m = (lambda q: q) if s > 0 else H_.mirror
    rnd = np.random.default_rng(4)
    bone = [(.55, .15, 5.05), (1.45, .55, 5.45), (2.30, .55, 5.95), (2.95, -.10, 6.75), (3.15, -.80, 6.55), (2.95, -1.35, 6.10)]
    arm = F.skin([loft(curve(bone, 9), [.46, .44, .40, .38, .36, .36, .36, .30, .24, .14], 7, (0, 1, .2))], 130, .055, 1).paint(hide)
    b.put(name, arm if s > 0 else H_.mirror(arm))
    roots = curve([(2.90, -1.32, 6.10), (3.12, -.85, 6.45), (3.00, -.15, 6.65), (2.40, .50, 5.98), (1.50, .58, 5.45), (.70, .40, 5.15)], 60)
    ends = curve([(1.62, -2.20, 1.05), (2.45, -2.15, .42), (3.55, -1.15, .10), (3.75, .45, .16), (2.95, 1.75, .45), (1.35, 2.25, .95)], 60)
    rows = []                                                           # the lining of the cloak, so that no light falls through it
    for k in range(2, 59, 7):
        a, e = roots[k], ends[k]
        o = X.unit(((a + e) / 2 - (.2, .1, 0)) * (1, 1, 0))
        q = a + (e - a) * .68
        rows.append([a - o * .10, a - o * .20, q - o * .30, q - o * .20])
    b.put(name, m(G.solid(rows, lambda i, k: (62, 34, 122) if k == 1 else BLACK)), studs=False)
    for layer, (count, share, cols, lift, shape, start) in enumerate(((13, 1.0, LONG, 0, "feather", 0), (12, .60, MID, .15, "feather", .03), (11, .36, MID, .27, "feather", .02), (10, .20, TOP, .36, "covert", 0))):
        t = np.linspace(start, 1 - start, count)
        at = (t * 60).round().astype(int)
        for i, k in enumerate(at):
            a, e = roots[k], ends[k]
            mid = a + (e - a) * share * .6
            out = X.unit((mid - (.2, .1, 0)) * (1, 1, 0))
            long = np.linalg.norm(e - a) * share * rnd.uniform(.94, 1.05) * (1 if i % 2 == 0 or layer else .93)
            a2, e2 = roots[at[min(i + 1, count - 1)]], ends[at[min(i + 1, count - 1)]]
            a0, e0 = roots[at[max(i - 1, 0)]], ends[at[max(i - 1, 0)]]
            gap = np.linalg.norm((a2 + (e2 - a2) * share * .75) - (a0 + (e0 - a0) * share * .75)) / (min(i + 1, count - 1) - max(i - 1, 0))
            half = np.clip(gap * .80, .17, .62)
            root = a + out * lift * .6 + np.array((0, 0, .10 + .12 * layer))
            way = X.unit(e - a) + out * (.05 if layer else 0)
            f = H_.feather(root, way, long, half, cols, out, -.05 + .02 * layer, 0, 11, rnd.uniform(.94, 1.06), .16, shape)
            b.put(name, m(f), studs=False)
            if layer == 0 and i % 2 == 0:                                # the hem burns
                d = X.unit(way)
                tip = root + d * long + out * (-.05 * long)
                side = np.cross(d, out)
                g = F.bare([hull([tip - d * .62 + side * half * .16, tip - d * .62 - side * half * .16, tip - d * .20 + side * half * .30, tip - d * .20 - side * half * .30, tip + d * .16,
                                  tip - d * .3 + out * half * .30, tip - d * .3 - out * half * .30])])
                b.put(name + "Glow", m(g), studs=False)
    b.put(name, m(G.claw([(3.02, -.35, 6.85), (3.10, -.75, 7.35), (2.95, -1.35, 7.55)], .20, [(0, BRASS), (.5, GOLD), (1, SUN)], cuff=G.GOLD)), studs=False)      # the thumb claw
    b.spot(name, (3.3 * s, -.2, 3.0), name)


def leg(b, tag, s, step):
    hip, knee, heel, foot = np.array((.76 * s, .45, 2.85)), np.array((.94 * s, -.25 + step, 1.85)), np.array((.96 * s, .62 + step, 1.02)), (1.00 * s, .10 + step)
    up = F.skin([loft([hip + (-.1 * s, .05, .4), hip, hip * .5 + knee * .5, knee, knee + (knee - hip) * .1], [(.42, .5), (.60, .74), (.54, .60), .34, .22], 8, (0, -1, 0))], 130, .05).paint(hide)
    toes, claws = F.talons(foot[0], foot[1], l=2.0, r=.24, h=.40)
    low = F.skin([blob(knee, (.31,) * 3), loft([knee, heel, heel * .3 + np.array((*foot, .45)) * .7, (*foot, .30)], [.28, .21, .20, .24], 7, (0, -1, 0)), *toes], 230, .045, 1).paint(gold)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, lambda c, n: F.ramp([(0, (255, 240, 196)), (1, (60, 40, 74))], c[:, 2] / .45))
    b.put("Leg" + tag, H_.fur(up, [[hip * (1 - q) + knee * q + (x, -.5, 0) for x in (-.5, 0, .5)] for q in (.95, .62, .30)], (0, -.1, -1), .85, 3, MID, "tuft"),
          H_.fur(up, [[hip * (1 - q) + knee * q + (x, .5, 0) for x in (-.5, 0, .5)] for q in (.95, .60)], (0, .2, -1), .8, 3, MID, "tuft"), studs=False)
    d = X.unit(heel - np.array((*foot, .3)))
    b.solid("Shin" + tag, [M.hoop(np.array((*foot, .3)) + d * .42, d, .27, .07, .09, 9)], (92, 58, 180))


def build():
    b = F.Beast("UmbraRaven", "Celestial", 8.6, 11.0)

    # ---- body, upright and a little bent forward
    b.part("Body", None, "part", "hover", (0, .1, 3.8))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    body = F.skin([loft([(0, 1.05, 2.35), (0, .55, 2.75), (0, .05, 3.6), (0, -.30, 4.55), (0, -.52, 5.30), (0, -.82, 6.05), (0, -1.05, 6.5)], [(.56, .50), (1.12, 1.00), (1.40, 1.16), (1.50, 1.10), (1.16, .88), (.76, .66), (.54, .5)], 8, (0, -1, 0)),
                   *both(blob((.92, -.05, 5.02), (.70, .70, .56)))], 330, .06, 2, True).paint(hide)
    b.put("Body", body)
    rows = [[(x, -1.4, z - .10 * x * x) for x in np.linspace(-1.35, 1.35, 7)] for z in (2.85, 3.70, 4.55)]
    b.put("Body", H_.fur(body, rows, (0, -.25, -1), 1.65, 6, MID, "feather", 3, thick=.26), studs=False)
    leg(b, "L", 1, -.20)
    leg(b, "R", -1, .15)

    # a collar of feathers round the back of the neck
    for ring, (count, long, half, z, tilt, cols) in enumerate(((13, 2.15, .36, 5.35, .62, LONG), (12, 1.35, .34, 5.30, .95, MID))):
        for a in np.radians(np.linspace(-128, 128, count)):
            o = np.array((np.sin(a), np.cos(a) * .85, 0))
            root = np.array((0, -.62, z)) + o * (.62 + .16 * ring) + (0, 0, .12 * np.cos(a))
            q = 1 - .30 * abs(a) / 2.23
            b.put("Body", H_.feather(root, o * tilt + (0, .08, 1), long * q, half * (.7 + .3 * q), cols, -o if ring == 0 else o, -.10 if ring else .10, 0, 8, .92 + .12 * (int(a * 10) % 2), .18), studs=False)
    # the clasp of the cloak: a golden sickle moon with a stone of light, feathers of gold beside it
    c = np.array((0, -1.54, 5.00))
    moon = [hull([p + (0, y, 0) for p in (c + (.62 * np.sin(t), 0, -.62 * np.cos(t)), c + (.62 * np.sin(u), 0, -.62 * np.cos(u)), c + (.36 * np.sin(t) * k0, 0, .10 - .42 * np.cos(t)), c + (.36 * np.sin(u) * k1, 0, .10 - .42 * np.cos(u))) for y in (-.10, .16)])
            for t, u, k0, k1 in [(np.radians(a), np.radians(a + 32), 1.25, 1.25) for a in range(-112, 112, 32)]]
    b.solid("Body", moon, gold)
    solid, shine = G.split(G.place(G.jewel(.24, GLOW, light=GLOW), c + (0, -.12, .06), (0, -1, 0)), GLOW)
    b.put("Body", solid, studs=False)
    b.put("BodyGlow", shine, studs=False)
    b.solid("Body", both(*[M.plate(c + (.66 + .30 * i, .10 + .20 * i, .26 + .14 * i), (.35 + .1 * i, -1, .15), (.3, 0, 1), [(-.17, .16), (.17, .20), (.15, -.18), (0, -.34), (-.15, -.18)], .10, .7, .10) for i in range(3)]), gold)

    # ---- head
    H = E.Frame((0, -1.45, 6.85), 1.36, (5, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .3, -.1))))
    skull = hull([(.40, .48, .60), (.30, -.36, 1.04), (.34, .10, 1.06), (.46, -.50, .50), (.62, 0, .12), (.50, .44, -.40), (.46, -.52, -.14), (.22, .66, .1)], True)
    face = hull([(.30, -.30, .54), (.34, -.78, .34), (.40, -.74, -.08), (.50, -.3, -.2)], True)
    brow = hull([(.10, -.66, .46), (.14, -.98, .44), (.62, -.60, .54), (.96, .10, .86), (.70, -.32, .36), (.16, -.86, .30), (.40, -.06, .66)])
    cheek = hull([(.40, -.62, .02), (.70, -.16, .10), (.76, .34, -.10), (.60, .0, -.48), (.38, -.5, -.24)])
    neck = [loft([(0, -.82, 6.05), (0, -1.05, 6.45), H.at((0, .1, 0))], [.58, .56, .60], 8, (0, -1, 0))]
    head = F.skin(H(skull, face, *both(brow, cheek)) + neck, 380, .045, 1, True).paint(hide)
    way = X.unit((-.62, .76, -.14))
    E.eyes(b, head, H, (.52, -.60, .20), way, NIGHT, GLOW, INK, 1.12, deep=.5)
    at = H_.Comb(head).out(H.at((0, -1.4, .80)), H.to((0, 1, -.05)))                                       # the third eye: upright, wide open
    lid = [(0, .40), (.17, .12), (.19, -.06), (0, -.34), (-.19, -.06), (-.17, .12)]
    head.mark([window(at, H.to((0, 1, -.05)), np.array(lid) * 1.34, deep=.5)], (92, 52, 190), False)
    third = head.inlay([window(at, H.to((0, 1, -.05)), np.array(lid) * .86, deep=.5)], GLOW, .05, sides=False)
    b.put("HeadGlow", third)
    b.solid("Head", [hull([at + H.to(p) for p in ((0, -.17, .20), (.05, -.09, 0), (-.05, -.09, 0), (0, -.16, -.17), (0, .05, .2), (0, .05, -.15))])], NIGHT)
    b.put("Head", head)
    b.spot("Eye", at, "Head")
    ridge = [(0, -.40, .24), (0, -.95, .33), (0, -1.50, .22), (0, -1.92, -.14), (0, -2.02, -.56)]
    beak = loft(curve([H.at(p) for p in ridge], 7), [(q * 1.36, u * 1.36, d * 1.36) for q, u, d in ((.40, .26, .30), (.38, .25, .28), (.33, .24, .25), (.27, .21, .22), (.20, .17, .17), (.13, .12, .12), (.07, .07, .07), (.015, .015, .015))], 6, (0, 0, 1), phase=0)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", [beak], X.tone([H.at(p) for p in ridge], [(0, BRASS), (.35, GOLD), (.75, SUN), (1, (255, 246, 210))]))
    b.solid("HeadFace", H(*both(M.plate((.29, -.92, .30), (.95, -.1, .35), (0, .2, 1), [(-.17, .06), (.13, .09), (.17, -.03), (-.13, -.07)], .03, .7, .05))), NIGHT)
    b.solid("Head", [M.hoop(H.at((0, -.62, .22)), H.to((0, 1, -.1)), .50, .07, .07, 6, a0=0)], (92, 58, 180))
    hinge = (0, -.28, -.12)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 21)
    low = [(0, -.36, -.14), (0, -.95, -.10), (0, -1.45, -.14), (0, -1.74, -.22)]
    b.solid("Jaw", J(loft(low, [(.33, .10, .22), (.29, .08, .20), (.18, .06, .13), (.02, .02, .02)], 6, (0, 0, 1))), X.tone([J((np.array([p]), []))[0][0][0] for p in low], [(0, BRASS), (.5, GOLD), (1, SUN)]))
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", J(loft([(0, -.40, -.03), (0, -.90, .02), (0, -1.38, -.03)], [(.17, .05), (.14, .05), (.03, .02)], 6)), GLOW)
    # crest: three long feathers over each brow like horns, a shaggy throat
    for m_ in (lambda q: q, H_.mirror):
        for p, d, long, half, cols in (((.38, .05, .80), (.62, .85, .75), 1.75, .20, LONG), ((.26, .20, .86), (.35, 1, .60), 1.45, .20, MID), ((.58, .12, .36), (.8, .8, .30), 1.35, .19, MID)):
            b.put("Head", m_(H_.feather(H.at(p), H.to(d), long, half, cols, H.to((.1, -.4, 1)), .18, 0, 0, 1, .26)), studs=False)
    beard, _ = H_.row(head, [H.at((x, -.50, -.30)) for x in (-.42, 0, .42)], H.to((0, .1, -1)), 5, 1.25, MID, seed=3, drop=.6, strands=0)
    b.put("Head", beard, studs=False)

    # ---- the ring of the eclipse behind his head
    c = np.array((0, .05, 7.35))
    b.part("Halo", "Head", "part", "float", tuple(c))
    b.part("HaloGlow", "Halo", "glow", glow=GLOW)
    b.solid("Halo", [M.hoop(c, (0, 1, -.08), 1.62, .13, .08, 22)], X.shade((96, 70, 160), (54, 40, 96), NIGHT))
    b.solid("HaloGlow", [M.hoop(c, (0, 1, -.08), 1.80, .055, .05, 22, bevel=.6)], GLOW)
    for i in range(7):                                                   # seven straight rays over the upper half
        a = np.radians(i * 30 - 90)
        d, q = np.array((np.sin(a), .08 * np.cos(a), np.cos(a))), (.80, .40, .56)[i % 3]
        side = np.array((np.cos(a), 0, -np.sin(a)))
        p = c + d * 1.84
        b.solid("Halo", [hull([p + side * w + (0, y, 0) for w in (-.12, .12) for y in (-.05, .05)] + [p + d * q * .35 + side * w for w in (-.15, .15)] + [p + d * q])], gold)

    # ---- tail
    b.part("Tail", "Body", "part", "fan", (0, .95, 2.65))
    b.put("Tail", H_.fan((0, .80, 2.70), (0, 1, -.52), 3.3, 7, LONG, 52, cover=MID), studs=False)

    cloak(b, "L", 1)
    cloak(b, "R", -1)
    b.part("Motes", "Body", "part", "float", (0, 0, 4))                   # feathers that rock down round him
    for p, d, n in (((2.35, -2.6, 4.4), (.5, .1, -1), (0, -1, -.3)), ((-2.0, -2.9, 2.9), (-.8, .2, -.6), (.2, -1, .4)), ((3.9, -1.5, 5.4), (.3, .5, -1), (-.5, -1, 0)), ((-4.0, -.9, 4.6), (-.2, .4, -1), (.5, -1, .2)), ((-3.3, -2.0, 7.7), (.6, .2, -.7), (0, -1, 0))):
        b.put("Motes", H_.feather(p, d, .72, .15, LONG, n, .16, .12, 0, 1.1, .2, "covert"), studs=False)
    b.spot("Heart", (0, -1.3, 4.2), "Body")
    b.spot("Halo", c, "Halo")
    return b
