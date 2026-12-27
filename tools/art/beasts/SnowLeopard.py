"""SnowLeopard (Sacred): the ghost of the high ridges. It stalks with its belly low and its shoulders high, frost plates on neck and shoulders, wings of long ice blades, a tail as long as itself.

MOVE: creeps two steps with its head down (0.0 to 0.9 s), crouches (to 1.1 s), leaps a body's length and lands without a sound, wings open (1.1 to 1.6 s), looks round (to 2.2 s).
EFFECT: each paw (PawFL, PawFR, PawHL, PawHR) leaves a violet-white print of frost that grows small crystals and fades after 1.5 s; the leap draws two trails of white powder from the wing tips."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, move, window
from beasts import _face as H
from beasts import _hair as W
from beasts import _gear as G
from beasts import _ice as I

SNOW, SHADE, INK, SLATE = (242, 242, 252), (170, 168, 216), (58, 54, 104), (128, 128, 178)
LIGHT = (140, 104, 255)
COAT = [(0, (120, 118, 178)), (.40, (206, 206, 238)), (1, (255, 255, 255))]
TAIL = [(0, SNOW), (.20, SNOW), (.21, SLATE), (.28, SLATE), (.29, SNOW), (.42, SNOW), (.43, INK), (.51, INK), (.52, SNOW), (.63, SNOW), (.64, INK), (.73, INK), (.74, SNOW), (.84, SNOW), (.85, INK), (1, INK)]


def fur(c, n):
    return mix(SNOW, SHADE, np.clip(.28 - .62 * n[:, 2], 0, 1) ** 1.1)


def rosette(skin, at, look, r, turn_=0.0, sides=True):
    """a broken dark ring with a grey heart"""
    p = [(math.sin(a) * r * w, math.cos(a) * r) for a, w in zip(np.radians([15, 70, 130, 190, 250, 310]), (1, 1.12, 1, 1.05, 1.15, .95))]
    skin.mark([window(at, look, p, roll=turn_, deep=1.0)], INK, sides)
    skin.mark([window(np.array(at) + (0, .02, -.02), look, [(x * .52, y * .52) for x, y in p], roll=turn_ + 20, deep=1.0)], SLATE, sides)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 220), w=1.02, l=1.22, h=.48)
    s = 1 if hip[0] > 0 else -1
    up.paint(fur)
    low.paint(fur)
    h_, k, w = (np.array(q, float) for q in (hip, knee, hock))
    look = (-s, 0, 0)
    for t, d, q in ((.18, -.22, .23), (.46, .16, .21), (.78, -.10, .16)):
        rosette(up, h_ * (1 - t) + k * t + (0, d, 0), look, q, 30 * t, False)
    for z in ((k * .45 + w * .55)[2],):     # dark bands on the shin
        low.mark([window((0, k[1] * .3 + w[1] * .7, z), look, [(-.7, .05), (0, .09), (.7, .04), (.7, -.05), (0, -.03), (-.7, -.06)])], INK, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, lambda c, n: I.step(.50 + .4 * n[:, 2] + .3 * (I.chance(n) - .5)))
    b.spot("Paw" + tag, (foot[0], foot[1] - .3, .1), "Shin" + tag)


def build():
    b = F.Beast("SnowLeopard", "Sacred", 8.0, 9.6)

    # ---- body: long, the shoulder blades stand above the back
    b.part("Body", None, "part", "breathe", (0, .3, 2.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, -2.15, 2.45), (0, -1.55, 2.42), (0, -.7, 2.30), (0, .4, 2.22), (0, 1.3, 2.40), (0, 2.0, 2.62), (0, 2.55, 2.62)],
                        [(.62, .60, .66), (.94, .74, .94), (.96, .68, .92), (.84, .60, .72), (.78, .62, .62), (.88, .72, .70), (.56, .54, .5)], 8, square=.86),
                   *both(blob((.52, -1.35, 2.92), (.34, .78, .44), (12, 0, 0)), blob((.60, 1.85, 2.70), (.46, .82, .66)))], 420, .055, 2, True).paint(fur)
    for y, z, r, t in ((-.62, 2.45, .27, 10), (-.02, 2.62, .24, 40), (.55, 2.35, .26, 80), (1.10, 2.68, .23, 20), (.02, 2.05, .20, 60), (1.02, 2.12, .19, 0), (-.55, 1.92, .18, 30)):
        rosette(body, (0, y, z), (-1, 0, 0), r, t)
    b.put("Body", body)

    front, hind = ((.46, .64), .37, .29), ((.52, .80), .40, .26)
    leg(b, "FL", (.80, -1.40, 2.45), (.98, -1.62, 1.35), (1.0, -2.10, .70), (1.02, -2.45), front)                   # the left paw reaches far out
    leg(b, "FR", (-.80, -1.40, 2.45), (-1.02, -.62, 1.42), (-1.02, -.98, .66), (-1.04, -1.20), front)
    leg(b, "HL", (.72, 1.75, 2.55), (.94, 1.15, 1.45), (.92, 2.10, .88), (.94, 1.85), hind)
    leg(b, "HR", (-.72, 1.75, 2.55), (-.96, 1.52, 1.42), (-.94, 2.62, .92), (-.96, 2.42), hind)

    # ---- the armour: panes of frost over neck and shoulders, a violet stone in the breastplate
    shell = F.skin([loft([(0, -2.05, 2.62), (0, -1.45, 2.60), (0, -.85, 2.50)], [(.80, .78, .60), (1.06, .92, .70), (1.02, .80, .70)], 9, square=.86), *both(blob((.56, -1.35, 3.02), (.40, .78, .44), (12, 0, 0)))], 130, .06, 2, True)
    seeds = [(0, -1.95, 3.35), (0, -1.35, 3.5), (0, -.85, 3.25)] + [(k * x, y, z) for k in (1, -1) for x, y, z in ((.62, -1.95, 3.10), (.72, -1.30, 3.35), (.70, -.72, 3.05), (1.05, -1.62, 2.60), (1.05, -.95, 2.55))]
    void = [(k * 1.1, y, 1.85) for k in (1, -1) for y in (-1.9, -1.25, -.6)] + [(0, -1.4, 1.6), (0, -.05, 3.0), (.8, .0, 2.6), (-.8, .0, 2.6)]
    every = np.array(seeds + void, float)
    b.put("Body", I.panes(shell, every, .06, .10, .0, .95, .8, keep=lambda c, n: np.argmin(np.linalg.norm(every - c, axis=1)) < len(seeds), base=lambda p: .14 if p[2] > 3 else .45), studs=False)
    I.bed(b, "Body", (0, -.92, 3.28), (0, .75, .8), 1.05, 6, LIGHT, spread=48, seed=3)
    chest = [[(0, -2.45, 2.05), (.45, -2.25, 2.15), (.78, -1.80, 2.25)], [(0, -2.55, 2.55), (.50, -2.35, 2.60), (.80, -1.90, 2.65)]]
    b.put("Body", W.fur(body, chest, lambda p, n: np.array((p[0] * .1, .25, -1)), .95, 3, COAT, "lock", seed=8, both=True, drop=1.0, thick=.42), studs=False)
    b.put("Body", W.fur(body, [[(.70, -.75, 1.72), (.70, .1, 1.65), (.62, .95, 1.80)]], (0, .55, -1), .62, 5, COAT, "tuft", seed=9, both=True, drop=1.0), studs=False)
    b.solid("BodyGlow", [gem((0, -2.62, 2.62), (0, -1, 0), 4, .30, .12, .14)], LIGHT)

    # ---- head: low and stretched out, ears back, teeth bared
    P, K = np.array((0, -2.80, 3.08)), 1.28
    h = H.placed(P, K, (4, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .3, 0)))
    skull = hull([(.40, .45, .54), (.44, -.40, .60), (.68, -.02, .22), (.68, -.48, .06), (.50, .40, -.30), (.46, -.55, -.22)], True)
    muzzle = hull([(.25, -.45, .40), (.18, -1.12, .24), (.25, -1.26, .08), (.36, -1.16, -.02), (.36, -1.08, -.17), (.26, -1.24, -.15), (.46, -.5, -.18)], True)
    bridge = hull([(.16, -.40, .62), (.14, -1.06, .30), (.21, -1.0, .15), (.25, -.4, .36)], True)
    brow = hull([(.10, -.62, .44), (.15, -.86, .42), (.60, -.60, .62), (.72, -.26, .66), (.66, -.44, .46), (.14, -.80, .30), (.40, -.2, .62)])
    cheek = hull([(.48, -.72, .04), (.80, -.32, .14), (.86, -.08, -.18), (.64, -.55, -.30), (.42, -.4, -.12)])
    head = F.skin(h(skull, muzzle, bridge, *both(brow, cheek)), 460, .038, 1, True).paint(fur)
    H.roof(head, (112, 34, 82), lambda c, n: n[2] < -.55 and c[1] < P[1] - .42 * K and c[2] < P[2])
    head.mark([window(at(0, -1.22, .17), (0, 1, 0), [(-.17, .12), (.17, .12), (.08, -.10), (-.08, -.10)], deep=.3, size=K)], INK, False)
    for x, y, z, r in ((.0, -.10, .60, .11), (.24, -.02, .58, .10), (.12, -.38, .62, .08), (.36, -.30, .60, .08)):
        head.mark([window(at(x, y, z), (0, .1, -1), [(-r, 0), (0, r), (r, 0), (0, -r)], up=(0, 1, 0), deep=.6, size=K)], INK, x > 0)
    head.mark(F.stroke(at(.55, -.5, .02), (-.8, .6, 0), [(-.10, .14), (.06, -.10), (.02, -.34)], (.02, .10, .02), deep=.7, size=K), INK)
    H.eyes(b, head, at(.38, -.70, .27), (-.42, .88, -.16), LIGHT, SLATE, dark=(24, 18, 60), size=1.0)
    b.solid("HeadGlow", h(gem((0, -.60, .60), (0, -.55, .82), 4, .20, .08, .09)), LIGHT)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", h(*both(horn([(.24, -1.12, -.08), (.26, -1.20, -.34), (.24, -1.14, -.60)], .085, 5, 3, up=(0, 1, 0), full=.45)), *H.teeth((.32, -.98, -.12), (.42, -.58, -.14), 4, .18, .055), *H.teeth((.045, -1.22, -.12), (.13, -1.22, -.12), 2, .14, .045)), (252, 252, 255))
    hinge = np.array((0, -.34, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(22, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.42, -.22, -.18), (.38, -.30, -.50), (.26, -1.08, -.22), (.24, -1.12, -.36), (.16, -1.0, -.54), (.44, -.55, -.24)], True)), 130, .035, 1, True).paint(fur)
    a = math.radians(26)
    b.put("Jaw", H.roof(jaw, (206, 72, 128), lambda c, n: n @ np.array((0, -math.sin(a), math.cos(a))) > .8))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(horn([(.15, -1.04, -.26), (.15, -1.08, -.06), (.14, -1.02, .10)], .065, 5, 3, up=(0, 1, 0), full=.45)), *H.teeth((.27, -.90, -.24), (.36, -.55, -.24), 3, -.16, .05)), (252, 252, 255))
    b.put("Head", W.face(head, [at(.42, .10, .56), at(.72, .06, .20), at(.72, .10, -.16), at(.48, .10, -.42)], 4, 1.05, COAT, out=.85, back=.75, seed=5, lift=1.1)[0], studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.34, -.10, .52), (.66, .02, .44), (.44, .26, .50), (.60, .46, .92), (.74, .42, .82), (.58, .16, .74)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.50 * s, .05, .5)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(lambda c, n: np.where((n[:, 1] > .2)[:, None], np.array(INK, float), fur(c, n))))

    # ---- wings: five long blades of ice on a short strong arm, laid back like scythes
    for s, tag in ((1, "L"), (-1, "R")):
        k = np.array((s, 1, 1))
        root, wrist = np.array((.62, -.85, 3.15)), np.array((1.55, -.70, 4.35))
        b.part("Wing" + tag, "Body", "part", "flap", tuple(root * k))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        arm = loft([root - (.15, 0, .2), root * .5 + wrist * .5 + (.12, .1, 0), wrist, wrist + (.18, -.10, .22)], [.30, .27, .25, .12], 6, (0, 1, 0))
        b.solid("Wing" + tag, [arm if s > 0 else flip(arm)], I.tone(root * k, wrist * k, .5, .0, .5))
        for i, (end, w) in enumerate((((3.15, .55, 6.55), .34), ((3.85, 1.50, 5.65), .36), ((3.80, 2.35, 4.75), .34), ((3.25, 2.75, 3.95), .30), ((2.40, 2.75, 3.35), .26))):
            o = wrist * (1 - .19 * i) + root * .19 * i + (0, .05, -.03)
            e = np.array(end)
            m_ = o * .5 + e * .5 + (.30, -.20, .32 - .05 * i)
            p = [q * k for q in (o - (e - o) * .05, m_, e)]
            b.solid("Wing" + tag, [I.blade(p, w, (.45 * s, -.62, .55), .20, 5)], I.tone(p[0], p[-1], .42, .0, 1.0))
            if i in (0, 2):
                q = (o * .45 + e * .55 + (.30, -.20, .30)) * k
                b.solid("Wing" + tag + "Glow", [gem(q + np.array((.0, -.12, .06)), (.45 * s, -.62, .55), 4, .24, .07, .10)], LIGHT)
        I.grow(b, "Wing" + tag, (wrist - (0, 0, .1)) * k, (wrist + (.05, -.62, .72)) * k, .22, low=.1, kids=2)
        b.spot("Wing" + tag, np.array((3.4, 1.2, 5.6)) * k, "Wing" + tag)

    # ---- the tail: thick, banded, as long as the body, its end curls up
    b.part("Tail", "Body", "part", "swish", (0, 2.45, 2.75))
    hair, _, end = W.tail([(0, 2.35, 2.75), (.10, 3.25, 2.35), (.45, 4.20, 2.05), (.95, 5.00, 2.55), (1.12, 5.20, 3.75), (.85, 4.75, 4.85), (.45, 4.20, 5.45)], .46, TAIL, "brush", rows=(.30, .58), flick=.22)
    b.put("Tail", hair, studs=False)
    b.spot("TailTip", end, "Tail")
    b.spot("Mouth", at(0, -1.1, -.3), "Jaw")
    # ---- silver and violet: a collar with a stone, a band on the tail, shin guards of ice, splinters that float over its back
    silver = [(0, (92, 94, 150)), (.5, (190, 194, 228)), (1, (255, 255, 255))]
    violet = [(0, (44, 34, 104)), (.5, (92, 72, 190)), (1, (170, 150, 250))]
    b.put("Tail", G.strap(hair, (.45, 4.20, 2.05), (.5, .95, .1), .20, silver, None, .08), studs=False)
    still, glow = G.split(G.place(G.tag(.95, silver, light=LIGHT), (0, -2.72, 2.42), (0, -1, 0)), LIGHT)
    b.put("Body", still, studs=False)
    b.put("BodyGlow", glow)
    for s, tag, y, z in ((1, "FL", -2.02, 1.12), (-1, "FR", -1.05, 1.12)):
        b.put("Shin" + tag, G.place(G.greave(.42, silver, violet), (1.0 * s, y - .32, z), (0, -1, .22), (0, .22, 1)), studs=False)
    I.floes(b, [((.35, .55, 3.75), .46, .11), ((.0, 1.35, 4.05), .56, .13), ((.55, 2.05, 3.85), .40, .10)], LIGHT)
    return b
