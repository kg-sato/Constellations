"""FrostYeti (Divine): the avalanche with fists. Shoulders wider than a gate, a blue horned face in white fur, one hand on the ground, the other reaching out, crystals burst from its shoulders.

MOVE: rises (0.0 to 0.4 s), beats its chest four times, left and right (0.4 to 1.4 s), throws both fists on the ground (1.4 to 1.6 s), shakes itself (to 2.3 s).
EFFECT: each blow knocks white frost dust from Chest; at 1.6 s an avalanche of white and blue blocks rolls out from HandL and HandR in a half circle and melts to powder; its breath steams from Mouth."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, horn, hull, loft, mix, move, stroke, window
from beasts import _brute as B
from beasts import _face as H
from beasts import _hair as W
from beasts import _gear as G
from beasts import _ice as I

FUR, SHADE, SKIN, DEEP, PALE = (240, 247, 255), (158, 182, 232), (84, 112, 196), (44, 58, 128), (128, 162, 232)
LIGHT = (130, 240, 255)
COAT = [(0, (74, 100, 186)), (.35, (150, 182, 238)), (.68, (222, 236, 255)), (1, (255, 255, 255))]


def fur(c, n):
    return mix(FUR, SHADE, np.clip(.30 - .65 * n[:, 2], 0, 1))


def bare_skin(c, n):
    return mix(mix(SKIN, PALE, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .85)


def ring(at, way, r, n=9):
    """places round a limb, for a row of fur"""
    d = np.array(way, float) / np.linalg.norm(way)
    x = np.cross(d, (0, 1, 0) if abs(d[1]) < .8 else (1, 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    return [np.array(at, float) + (x * math.cos(a) + y * math.sin(a)) * r for a in np.linspace(0, 2 * math.pi * .93, n)]


def cuff(b, part, skin, rows, count, long, seed):
    """rows of fur round a limb: [(place, way, radius), ...], the lowest first"""
    for i, (p, d, r) in enumerate(rows):
        b.put(part, W.row(skin, ring(p, d, r), lambda c, n: np.array(d, float), count, long, COAT, "lock", seed + i, full=1.5, thick=.40)[0], studs=False)       # noqa: B023


def build():
    b = F.Beast("FrostYeti", "Divine", 7.6, 9.0)

    # ---- body: a wedge that leans forward, bare blue breast, white fur on back and shoulders
    b.part("Body", None, "part", "breathe", (0, .3, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, .95, 1.75), (0, .80, 2.35), (0, .35, 3.15), (0, -.15, 4.0), (0, -.55, 4.75), (0, -.85, 5.35)],
                        [(1.0, .80, .80), (1.22, .92, .92), (1.45, 1.05, 1.05), (1.90, 1.25, 1.28), (1.95, 1.10, 1.25), (1.05, .80, .95)], 9, (0, -1, 0), square=.88),
                   *both(blob((.78, -1.05, 4.15), (.80, .52, .62), (-14, 0, 0)), blob((1.55, -.40, 4.85), (.85, .90, .72)))], 320, .06, 2, True).paint(fur)
    front = (0, 1, .10)
    body.mark([window((0, -1, 3.4), front, [(-.95, 1.55), (.95, 1.55), (1.50, .90), (1.35, -.10), (.85, -1.45), (-.85, -1.45), (-1.35, -.10), (-1.50, .90)])], SKIN, False, least=.05)
    for x0, z0, x1, z1, x2, z2 in ((0, 4.55, .02, 3.7, 0, 2.2), (.05, 3.62, .70, 3.45, 1.30, 3.85), (.05, 3.05, .45, 2.98, .85, 3.10), (.05, 2.55, .38, 2.50, .70, 2.62)):          # breast and belly muscles
        body.mark(stroke((0, -1, 0), (0, 1, 0), [(x0, z0), (x1, z1), (x2, z2)], (.04, .10, .02)), DEEP, x1 > .1, least=.05)
    vein = [stroke((0, -1, 0), (0, 1, 0), [(.30, 4.60), (.52, 4.25), (.42, 4.0), (.72, 3.72)], (.02, .10, .09, .02)), stroke((0, -1, 0), (0, 1, 0), [(.52, 4.25), (.85, 4.35), (1.12, 4.18)], (.09, .08, .02))]
    glow = [body.inlay(v, LIGHT, .03, least=.05) for v in vein]
    b.put("Body", body)
    b.put("BodyGlow", *glow)
    lines = [[(1.05, -.25, 2.35), (1.20, .55, 2.25), (.95, 1.35, 2.35), (0, 1.75, 2.40)],
             [(1.35, -.65, 3.05), (1.50, .15, 3.00), (1.10, 1.10, 3.10), (0, 1.40, 3.15)],
             [(1.55, -.95, 3.95), (1.85, -.10, 3.80), (1.35, .85, 3.90), (0, 1.12, 3.95)],
             [(1.05, -1.45, 4.95), (1.75, -.90, 4.95), (1.90, .0, 4.75), (1.20, .55, 4.75), (0, .72, 4.75)],
             [(.55, -1.40, 5.45), (1.10, -.90, 5.35), (1.10, -.25, 5.25), (.55, .15, 5.30), (0, .20, 5.35)]]
    b.put("Body", W.fur(body, lines, lambda p, n: np.array((p[0] * .12, .06, -1)), 1.30, 4, COAT, "lock", seed=11, both=True, thick=.42, drop=.5), studs=False)
    arms = {}

    # ---- legs: short pillars, feet that leave holes in the ice
    for s, tag, dy in ((1, "L", -.30), (-1, "R", .25)):
        hip = (.80 * s, .70, 2.05)
        b.part("Leg" + tag, "Body", "part", "leg", hip)
        foot, claws = F.paw(1.06 * s, .15 + dy, 1.42, 1.75, .62, 4, 1.2)
        leg = F.skin([loft([(.68 * s, .75, 2.35), hip, (1.04 * s, .10 + dy * .6, 1.30), (1.04 * s, .50 + dy, .65), (1.05 * s, .45 + dy, .35)], [(.62, .66), (.80, .88), (.68, .70), (.56, .58), (.58, .62)], 8, (0, -1, 0)), *foot], 240, .05, 1).paint(fur)
        leg.mark(F.below(.72), SKIN, **F.ROUND)
        b.put("Leg" + tag, leg)
        b.solid("Leg" + tag, claws, lambda c, n: I.step(.40 + .4 * n[:, 2] + .4 * (I.chance(n) - .5)))
        cuff(b, "Leg" + tag, leg, [((1.04 * s, .42 + dy * .9, .98), (0, .02, -1), .62), ((1.0 * s, .22 + dy * .6, 1.52), (0, .02, -1), .72)], 6, .86, 21)

    # ---- arms: the left one carries, the right one reaches for you
    for s, tag, elbow, wrist, down, palm, curl in ((1, "L", (2.85, .10, 3.45), (2.72, -.85, 1.95), (.05, -.25, -1), (0, 1, -.2), .95), (-1, "R", (-3.05, -.35, 3.75), (-3.10, -2.05, 4.55), (.10, -.80, .62), (.12, -.55, -.80), .45)):
        shoulder = (1.85 * s, -.40, 4.75)
        flesh, claws = B.hand(wrist, down, palm, s, 1.42, 4, curl, .72 if s > 0 else .95)
        up, low = B.arm(shoulder, elbow, wrist, (.86, .62, .82, .56), flesh, (130, 270))
        B.put(b, tag, shoulder, elbow, up.paint(fur), low.paint(bare_skin))
        b.solid("Fore" + tag, claws, lambda c, n: I.step(.45 + .4 * n[:, 2] + .4 * (I.chance(n) - .5)))
        e, w, h_ = (np.array(q, float) for q in (elbow, wrist, shoulder))
        d = (w - e) / np.linalg.norm(w - e)
        cuff(b, "Fore" + tag, low, [(e * .42 + w * .58, d, .74), (e * .82 + w * .18, d, .76)], 7, 1.08, 31)
        arms[tag] = (low, e, w, d)
        u = (e - h_) / np.linalg.norm(e - h_)
        cuff(b, "Arm" + tag, up, [(h_ * .30 + e * .70, u, .68), (h_ * .66 + e * .34, u, .80)], 6, 1.12, 41)
        # the ice on its shoulder
        still, glow = G.split(G.crystals((2.0, -.30, 5.22), (.46, .06, 1), 2.05, I.ICE, 8, 54, [(0, I.BLUE), (1, I.WHITE)], LIGHT, .22, 3), LIGHT)
        b.put("Arm" + tag, still if s > 0 else G.mirror(still), studs=False)
        b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
        b.put("Arm" + tag + "Glow", glow if s > 0 else G.mirror(glow))
        b.spot("Hand" + tag, w + np.array(down, float) * 1.2, "Fore" + tag)

    # ---- head: low between the shoulders, all brow, jaw and tusks
    P, K = np.array((0, -1.42, 5.30)), 1.55
    h = H.placed(P, K, (6, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .3, -.1)))
    skull = hull([(.42, .50, .58), (.46, -.36, .64), (.68, .05, .22), (.64, -.46, .10), (.50, .40, -.45), (.50, -.52, -.32)], True)
    muzzle = hull([(.30, -.42, .20), (.24, -.86, .10), (.46, -.88, -.04), (.46, -.86, -.20), (.56, -.45, -.22)], True)
    nose = hull([(.07, -.74, .24), (.10, -1.02, .10), (.26, -.92, .02), (.12, -1.00, -.03), (.20, -.72, .16)], True)
    brow = hull([(.0, -.74, .38), (.0, -.64, .60), (.60, -.52, .64), (.80, -.08, .66), (.74, -.42, .36), (.14, -.86, .30), (.40, -.10, .74), (.14, -.84, .46)])
    cheek = hull([(.40, -.72, .02), (.74, -.40, .10), (.76, -.10, -.16), (.60, -.60, -.30), (.42, -.70, -.2)])
    head = F.skin(h(skull, muzzle, nose, *both(brow, cheek)), 400, .042, 1, True).paint(bare_skin)
    H.roof(head, (92, 28, 70), lambda c, n: n[2] < -.6 and c[1] < P[1] - .3 * K and c[2] < P[2])
    for z, w in ((.02, .11), (-.16, .09)):                  # war paint of frost on the cheeks
        head.mark(stroke(at(.6, -.6, z), (-.75, .65, 0), [(-.24, .03), (.05, .0), (.30, -.10)], (.02, w, .02), deep=.7, size=K), FUR)
    H.eyes(b, head, at(.36, -.78, .20), (-.40, .90, -.10), LIGHT, DEEP, dark=(12, 14, 48), size=1.15, deep=.8)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", h(*both(horn([(.40, -.84, -.12), (.44, -.92, -.38), (.42, -.86, -.62)], .10, 5, 3, up=(0, 1, 0), full=.45)), *H.teeth((.10, -.88, -.14), (.28, -.88, -.14), 2, .22, .075), *H.teeth((.50, -.68, -.16), (.54, -.42, -.18), 2, .20, .07)), (250, 252, 255))
    hinge = np.array((0, -.12, -.24))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(30, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.60, -.02, -.22), (.56, -.06, -.72), (.54, -.92, -.24), (.48, -1.02, -.46), (.30, -.86, -.82), (.62, -.5, -.3)], True)), 150, .04, 1, True).paint(bare_skin)
    a = math.radians(36)
    b.put("Jaw", H.roof(jaw, (170, 48, 92), lambda c, n: n @ np.array((0, -math.sin(a), math.cos(a))) > .8))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(horn([(.38, -.90, -.30), (.46, -1.06, -.02), (.44, -1.02, .32)], .125, 5, 4, up=(0, 1, 0), full=.5)), *H.teeth((.08, -.96, -.28), (.22, -.96, -.28), 2, -.18, .07), *H.teeth((.48, -.72, -.26), (.52, -.40, -.26), 2, -.20, .07)), (250, 252, 255))
    b.solid("Jaw", open_(loft([(0, -.2, -.20), (0, -.55, -.14), (0, -.82, -.20)], [(.26, .08), (.26, .09), (.12, .04)], 6)), (232, 96, 140))
    # horns of ice, thick at the root, ringed
    for s in (1, -1):
        path = [np.array(p) * (s, 1, 1) for p in ((.46, .05, .42), (.98, .12, .52), (1.36, -.08, .92), (1.34, -.36, 1.50), (1.08, -.52, 1.92))]
        c, r = F.curve(path, 6), (.30, .29, .26, .22, .17, .11)
        for i in range(6):
            d = (c[i + 1] - c[i]) / np.linalg.norm(c[i + 1] - c[i])
            q = loft([c[i] - d * .06, c[i] * .55 + c[i + 1] * .45, c[i + 1] + d * (.18 if i == 5 else .04)], [r[i] * 1.02, r[i] * 1.06, 0 if i == 5 else r[i + 1] * .86], 6, (0, 1, 0), .5 * (i % 2))
            b.solid("Head", h(q), lambda c_, n: I.step(.06 + .16 * i + .25 * n[:, 2] + .4 * (I.chance(n) - .5)))    # noqa: B023
    b.put("Head", W.face(head, [at(.10, -.42, .72), at(.62, -.12, .58), at(.74, -.02, -.02), at(.58, -.02, -.50)], 5, 1.15, COAT, out=.7, back=.45, seed=5)[0], studs=False)
    b.put("Head", W.fur(head, [[at(0, .52, .30), at(.45, .42, .22)], [at(0, .22, .62), at(.42, .18, .56)], [at(.0, -.18, .68), at(.30, -.18, .66)]], lambda p, n: np.array((p[0] * .3, 1, -.55)), .95, 2, COAT, "lock", seed=8, both=True, thick=.45), studs=False)
    b.put("Jaw", W.row(jaw, [at(.0, -.55, -1.18), at(.34, -.35, -1.10), at(.56, .05, -.86)], (0, .10, -1), 3, .95, COAT, seed=9, both=True, drop=1.2, full=1.5)[0], studs=False)
    b.spot("Mouth", at(0, -.9, -.4), "Jaw")
    b.spot("Chest", (0, -1.6, 4.0), "Body")
    b.part("Tail", "Body", "part", "wag", (0, 1.55, 2.2))
    b.put("Tail", W.tail([(0, 1.45, 2.25), (0, 1.95, 2.25), (0, 2.30, 1.95), (0, 2.45, 1.45)], .36, COAT, "brush", rows=(), count=4)[0], studs=False)
    # ---- it broke out of its chains: shackles, and torn links that still swing from them
    for tag, ends in (("L", ((.55, -.35, -.05), (.75, -.55, -.75))), ("R", ((-.15, .10, -.75), (.05, .25, -1.55)))):
        low, e, w, d = arms[tag]
        c = w + d * .16
        b.put("Fore" + tag, G.strap(low, c, d, .44, G.IRON, G.GOLD, .17), studs=False)
        o = c + (np.array((.62, -.30, -.05)) if tag == "L" else np.array((0, .10, -.80)))
        b.part("Chain" + tag, "Fore" + tag, "part", "wave", tuple(o))
        b.put("Chain" + tag, G.chain([o, o + np.array(ends[0]) * .8, o + np.array(ends[1])], .36, G.IRON), studs=False)
    return b
