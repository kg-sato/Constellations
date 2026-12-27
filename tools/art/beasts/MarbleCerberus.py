"""MarbleCerberus (Supreme): the three-headed hound that guards the gate, hewn from white marble. Blue fire burns where it is chipped and cracked, stands as a mane on its three
necks and runs down its spine; heavy gold collars with a torn chain, a snake for a tail, and pieces of the temple that float round its shoulders.
MOVE: 2.4 s. The heads roar one after another: HeadL lifts and snaps at 0 to .5 (JawL), HeadR throws itself up and howls at .5 to 1.0 (JawR), all three go down
to the ground at 1.0 to 1.3 and the middle one roars with its Jaw wide open at 1.3 to 2.0, the front paws stamped apart, Mane, ManeL and ManeR doubled in height.
EFFECT: a breath of blue fire blocks (225, 250, 255 to 60, 150, 255) from MouthL, from MouthR, then a broad one from Mouth; at 1.3 blue cracks run over the ground
from PawL and PawR in a star and close again, white marble chips jump up from them, Ruins and Ruins2 are pushed outward and swing back."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, stroke, window
from beasts import _gear as G, _hair as H, _s11_greek as O, _s7_face as E

MARBLE, SHADE = (250, 247, 242), (176, 184, 212)
NAVY, DEEP = (46, 66, 140), (20, 28, 78)
LIGHT = (84, 190, 255)
# where the marble has chipped off and the fire shows: (across, up, size) in the rhythm large, middle, small. Broken-out pieces and not lines:
# upright strokes with arms and lone zigzags look like signs that have no place here (docs/CREATURE_BRIEF.md, Signs and runes)
CHIPS = {True: ((-.06, .30, .34), (.28, -.14, .19)), False: ((.12, .34, .36), (-.24, -.04, .16))}
GOLD = [(0, (168, 94, 22)), (.5, (248, 184, 46)), (1, (255, 232, 130))]
AUR = (250, 190, 52)
FIRE = [(0, (232, 252, 255)), (.26, (130, 220, 255)), (.58, (46, 138, 255)), (1, (30, 56, 204))]
MAW = (38, 58, 140)
DARK = [(0, (24, 34, 90)), (1, (70, 96, 180))]


def stone(c, n):
    return mix(MARBLE, SHADE, np.clip(.34 - .60 * n[:, 2], 0, 1) ** 1.2)


def crack(skin, at, look, lines, sides=True, **k):
    """cracks with a dark bed and fire in them -> (beds, fire); lines = [(points, widths), ...]"""
    got = [O.fissure(skin, at, look, pts, np.array(wide) * 1.5, LIGHT, NAVY, sides, step=.42, **k) for pts, wide in lines]
    return H.join([a for a, _ in got]), H.join([c for _, c in got])


def chips(skin, at, look, places, sides=True, seed=1):
    """broken-out pieces with a dark edge and fire in them, cut into the skin -> the fire"""
    rnd, w = np.random.default_rng(seed), []
    for x, y, q in places:
        a = np.radians(np.arange(5) * 72 + rnd.uniform(-16, 16, 5) + rnd.uniform(0, 72))
        rim = np.c_[np.cos(a), np.sin(a)] * (q * rnd.uniform(.82, 1.12, 5))[:, None] * (1.15, .95)
        w.append((rim, (x, y)))
    skin.mark([window(at, look, p * 1.30 + c) for p, c in w], NAVY, sides)
    return skin.inlay([window(at, look, p + c) for p, c in w], LIGHT, .03, sides)


def hound(gape, scar=False, torn=False):
    """one head, made round the hinge (0, 0, 0), front to -Y -> its pieces as Skins and shapes"""
    d = {}
    skull = hull([(.40, .50, .56), (.50, -.38, .62), (.74, .00, .24), (.74, -.46, .06), (.52, .44, -.34), (.48, -.55, -.22)], True)
    muzzle = hull([(.33, -.42, .42), (.26, -1.46, .30), (.33, -1.62, .16), (.36, -1.56, -.06), (.34, -1.50, -.20), (.26, -1.68, -.06), (.48, -.5, -.20)], True)
    ridge = hull([(.16, -.30, .74), (.13, -1.30, .42), (.22, -1.20, .26), (.28, -.36, .44)], True)
    brow = hull([(.10, -.66, .48), (.17, -.96, .48), (.66, -.60, .64), (.84, -.10, .86), (.70, -.42, .46), (.15, -.86, .32), (.40, -.12, .70)])
    cheek = hull([(.48, -.72, .02), (.82, -.28, .16), (.90, .06, -.14), (.70, -.40, -.36), (.42, -.42, -.12)])
    flews = hull([(.33, -1.50, .06), (.40, -1.30, .02), (.44, -.90, .0), (.42, -1.22, -.30), (.36, -1.46, -.26), (.42, -.80, -.24)])
    head = F.skin([skull, muzzle, ridge, *both(brow, cheek, flews)], 250, .042, 1, True).paint(stone)
    f = E.Frame((0, 0, 0))
    E.maw(head, f, (0, 0, -1), MAW, .55, below=-.08)
    look, eye = np.array((-.50, .84, -.18)), np.array((.42, -.70, .27))
    head.mark([window(eye, look, [(-.36, -.12), (-.22, .15), (.34, .28), (.42, .02), (.05, -.24)], deep=.9)], DEEP)
    light = head.inlay([window(eye, look, [(-.23, -.07), (-.14, .06), (.23, .18), (.25, .03), (.02, -.12)], deep=.9)], LIGHT, .04)
    d["eyes"] = light
    if scar:                                                # a crack through the brow and the eye
        beds, fire = crack(head, eye + (0, 0, .1), look, [([(-.30, .62), (-.10, .36), (-.16, .16)], (.01, .05, .03)), ([(.06, -.20), (.20, -.42), (.10, -.62)], (.03, .05, .01))], False, back=.35)
        light, d["beds"] = light + fire, beds
    head.mark(stroke((.5, -1.1, .2), (-1, .05, 0), [(-.46, .02), (-.1, .10), (.34, -.02)], (.02, .05, .02), deep=.6), AUR)
    d["head"], d["glow"] = head, light
    d.setdefault("beds", F.Skin([], []))
    d["nose"] = [hull([(.19, -1.66, .20), (.12, -1.50, .36), (.24, -1.52, .24), (.13, -1.76, .10), (.08, -1.72, -.02), (.10, -1.66, .32)], True)]
    d["teeth"] = [*both(F.horn([(.27, -1.50, -.10), (.30, -1.60, -.36), (.27, -1.52, -.62)], .10, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.36, -1.30, -.22), (.46, -.66, -.18), 3, (.27, .22), .08), *E.row((.10, -1.62, -.12), (.10, -1.62, -.12), 1, (.18, .18), .055)]
    hinge = (0, -.30, -.22)
    J = f.open(hinge, gape)
    jaw = F.skin(J(hull([(.46, -.18, -.18), (.42, -.28, -.52), (.28, -1.36, -.24), (.26, -1.42, -.44), (.18, -1.24, -.64), (.48, -.58, -.26)], True), hull([(.10, -1.20, -.56), (.24, -.60, -.52), (.08, -1.30, -.74), (.12, -.70, -.76)], True)), 115, .042, 1, True).paint(stone)
    E.maw(jaw, f, E.tongue_way(gape), MAW, .8, 9, 9)
    d["jaw"], d["hinge"] = jaw, hinge
    d["low"] = J(*both(F.horn([(.20, -1.32, -.28), (.22, -1.37, -.06), (.19, -1.30, .14)], .085, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.27, -1.10, -.26), (.38, -.60, -.24), 3, (.24, .16), .065, 1))
    d["tongue"] = J(loft([(0, -.26, -.14), (0, -.74, -.10), (0, -1.12, -.12), (0, -1.32, -.02)], [(.24, .07), (.24, .08), (.19, .07), (.06, .03)], 6))
    ears = []
    for s in (1, -1):
        cut = torn and s < 0
        e = hull([(.34, -.10, .60), (.66, -.06, .48), (.58, .22, .50), *([(.62, .34, .88), (.78, .28, .84), (.74, .16, .74)] if cut else [(.98, .62, 1.30), (.62, .20, 1.02), (.92, .34, .98)])])
        i = hull([(.44, -.115, .60), (.64, -.09, .54), (.66, .02, .72), (.62, .06, .80)] + ([] if cut else [(.84, .36, 1.08)]))
        ears.append((e, i) if s > 0 else (flip(e), flip(i)))
    d["ears"] = ears
    core = H.volume([(0, -.28, .06), (0, .08, .08), (0, .55, .06), (0, .95, -.05)], [(.62, .60, .50), (.80, .84, .70), (.80, .86, .74), (.45, .50)], NAVY)
    hair, hearts = H.mane(core, [((0, .02, .08), 9, 1.40, None, 132), ((0, .45, .06), 5, 1.85, None, 120)], FIRE, "flame", fall=-.62, part=.5, seed=5, light=("cores", 3), thick=.7, full=1.5)
    d["mane"], d["hearts"] = hair, hearts
    return d


def put_head(b, name, tag, n, d, P, K, rot):
    """sets the head of hound() in its place on the rig: Head<tag>, Jaw<tag>, Mane<tag>, Ear..., Lid..."""
    T = E.Frame(P, K, rot)
    at, sh = T.at, lambda q: T(*q)
    sk = lambda s: O.seat(T, s)                                                             # noqa: E731
    b.part(name, "Body", "part", "nod", tuple(at((0, .2, 0))))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    b.part(name + "Face", name, "face")
    b.put(name, sk(d["head"]))
    b.put(name, sk(d["beds"]), studs=False)
    b.put(name + "Glow", sk(d["glow"]), studs=False)
    b.solid(name, sh(d["nose"]), NAVY)
    b.solid(name + "Face", sh(d["teeth"]), O.GOLD if tag == "" else (255, 252, 242))
    jaw = "Jaw" + tag
    b.part(jaw, name, "part", "snap", tuple(at(d["hinge"])))
    b.part(jaw + "Face", jaw, "face")
    b.part(jaw + "Glow", jaw, "glow", glow=LIGHT)
    b.put(jaw, sk(d["jaw"]))
    b.solid(jaw + "Face", sh(d["low"]), O.GOLD if tag == "" else (255, 252, 242))
    b.solid(jaw + "Glow", sh(d["tongue"]), LIGHT)
    for s, (e, i) in zip("LR", d["ears"]):
        ear = "Ear" + tag + s
        b.part(ear, name, "part", "twitch", tuple(at((.5 if s == "L" else -.5, .06, .5))))
        b.solid(ear, sh([e]), stone)
        b.solid(ear, sh([i]), NAVY)
    b.part("Mane" + tag, name, "part", "wave", tuple(at((0, .35, 0))))
    b.part("Mane" + tag + "Glow", "Mane" + tag, "glow", glow=LIGHT)
    b.put("Mane" + tag, sk(d["mane"]), studs=False)
    b.put("Mane" + tag + "Glow", sk(d["hearts"]), studs=False)
    O.lids(b, name, ("L" + n, "R" + n), d["eyes"], T, SHADE)
    return at


def leg(b, tag, hip, knee, hock, foot, r, front):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (110, 165), top=(.2, .5), w=1.22, l=1.40, h=.52, toes=4, claw=1.15)
    s = 1 if hip[0] > 0 else -1
    up.paint(stone)
    low.paint(stone)
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    look, mid = (-s, 0, 0), h * .55 + k * .45
    fire = chips(up, mid, look, CHIPS[front], False, 3 + len(tag) + front)
    b.leg(tag, hip, knee, up, low)
    b.part("Leg" + tag + "Glow", "Leg" + tag, "glow", glow=LIGHT)
    b.put("Leg" + tag + "Glow", fire)
    b.solid("Shin" + tag, claws, O.GOLD)
    if front:
        b.put("Shin" + tag, G.strap(low, k * .30 + w * .70, k - w, .46, DARK, GOLD, .10, 8), studs=False)
    else:
        b.put("Shin" + tag, G.strap(low, w + (0, 0, -.12), (0, 0, 1), .30, GOLD, thick=.10, k=8), studs=False)


def build():
    b = F.Beast("MarbleCerberus", "Supreme", 8.0, 12.0)

    # ---- body: the chest of three hounds, a drawn-in waist, heavy haunches
    b.part("Body", None, "part", "breathe", (0, .3, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, -1.95, 3.35), (0, -1.50, 3.30), (0, -.70, 3.30), (0, .35, 3.25), (0, 1.25, 3.22), (0, 2.0, 3.22), (0, 2.6, 3.15)],
             [(1.05, .72, 1.0), (1.66, 1.02, 1.36), (1.62, 1.02, 1.32), (1.20, .86, .92), (1.0, .78, .66), (1.14, .84, .80), (.74, .62, .60)], 8, square=.86),
        *both(blob((.95, -1.15, 3.80), (.66, .95, .72), (4, 0, 0)), blob((.84, 1.85, 3.35), (.60, .95, .80))),
        loft([(0, -1.1, 3.7), (0, -1.95, 4.45), (0, -2.55, 5.05)], [.98, .84, .72], 8, (0, 1, 0)),
        *both(loft([(.75, -1.0, 3.5), (1.42, -1.75, 4.02), (1.86, -2.25, 4.42)], [.92, .78, .66], 8, (0, 1, 0)))], 340, .062, 2, True).paint(stone)
    side = (-1, 0, 0)
    got = [crack(body, (0, .55, 3.45), side, [([(1.25, .26), (.80, .14), (.46, .20), (.06, .02), (-.28, .06), (-.62, -.06)], (.01, .07, .08, .09, .07, .01)), ([(.08, .02), (.04, -.34), (-.14, -.62)], (.08, .06, .01)), ([(.62, .18), (.58, -.12), (.72, -.34)], (.06, .04, .01)),
                                              ([(.50, .22), (.42, .50), (.60, .72)], (.07, .05, .01))])]
    # the breast has burst open: one great wound with splinters round it, more on shoulder and haunch
    front, c = (0, 1, 0), np.array((0, -2.2, 3.05))
    fire = [chips(body, c, front, ((.0, -.05, .46), (.56, .26, .22), (-.50, -.36, .19)), False, 7),
            chips(body, (0, -1.15, 3.75), side, ((-.05, .16, .30),), True, 4), chips(body, (0, 1.95, 3.45), side, ((.06, .14, .30),), True, 9)]
    b.put("Body", body)
    b.put("Body", *[a for a, _ in got], studs=False)
    b.put("BodyGlow", *fire, *[a for _, a in got], studs=False)

    # fire down the spine, out of a crack
    spine = [(0, -.70, 4.45), (0, .30, 4.30), (0, 1.30, 4.15), (0, 2.30, 3.95)]
    f, hot = H.row(body, spine, (0, 1, .15), 5, 1.40, FIRE, "flame", seed=3, thick=.85, full=1.9, curl=.26, drop=-.75, cling=.3, light=("cores", 2), sizes=(1, .72, .88))
    b.part("Fire", "Body", "part", "wave", (0, .8, 4.0))
    b.part("FireGlow", "Fire", "glow", glow=LIGHT)
    b.put("Fire", f, studs=False)
    b.put("FireGlow", hot, studs=False)

    fore, hind = ((.66, .84), .50, .42), ((.62, .92), .48, .33)
    leg(b, "FL", (1.36, -1.30, 3.05), (1.62, -1.25, 1.78), (1.62, -1.55, .92), (1.66, -1.80), fore, True)
    leg(b, "FR", (-1.36, -1.30, 3.05), (-1.62, -.85, 1.74), (-1.60, -1.00, .92), (-1.64, -1.20), fore, True)
    leg(b, "HL", (.92, 1.90, 3.15), (1.22, 1.32, 1.88), (1.20, 2.46, 1.12), (1.22, 2.22), hind, False)
    leg(b, "HR", (-.92, 1.90, 3.15), (-1.22, 1.52, 1.86), (-1.20, 2.74, 1.14), (-1.22, 2.52), hind, False)

    # ---- the three heads: the middle one roars, the left one snarls low, the right one howls
    main = put_head(b, "Head", "", "", hound(33, True), (0, -2.62, 5.30), 1.26, (7, 0, 0))
    left = put_head(b, "HeadL", "L", "2", hound(16), (1.98, -2.42, 4.55), 1.10, (13, 0, 34))
    right = put_head(b, "HeadR", "R", "3", hound(29, False, True), (-1.98, -2.40, 4.62), 1.10, (-20, 0, -34))
    metal, gem = G.split(G.place(G.brow(.52, GOLD, DARK, light=LIGHT), main((0, -.66, .74)), (0, -1, .62), (0, .62, 1), 1.26), LIGHT)
    b.put("Head", metal, studs=False)
    b.put("HeadGlow", gem, studs=False)

    # ---- gold collars, and the torn chain that held it at the gate
    for mid, axis, wide in (((0, -2.06, 4.55), (0, -.62, .62), .40), ((1.46, -1.80, 4.05), (.48, -.52, .42), .36), ((-1.46, -1.80, 4.05), (-.48, -.52, .42), .36)):
        cut = F.skin([loft([np.array(mid) - np.array(axis) * .7, np.array(mid) + np.array(axis) * .7], [.92 if mid[0] == 0 else .84, .82 if mid[0] == 0 else .74], 10, (0, 1, 0))], 90, .06, 1)
        b.put("Body", G.strap(cut, mid, axis, wide, DARK, GOLD, .12, 11), studs=False)
    b.put("Body", G.chain([(-1.30, -2.55, 3.72), (-.75, -2.72, 3.30), (0, -2.90, 3.62), (.75, -2.72, 3.30), (1.30, -2.55, 3.72)], .62, GOLD), studs=False)
    b.part("Chain", "Body", "part", "sway", (2.05, -2.0, 3.55))
    b.put("Chain", G.chain([(2.02, -1.98, 3.62), (2.25, -2.10, 3.0), (2.22, -2.02, 2.3), (2.36, -2.1, 1.75)], .56, GOLD), studs=False)

    # ---- the tail is a snake of marble
    b.part("Tail", "Body", "part", "wag", (0, 2.55, 3.35))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, 2.35, 3.30), (.05, 3.20, 3.10), (.30, 4.00, 3.70), (.20, 4.05, 4.85), (-.15, 3.30, 5.45), (-.10, 2.75, 6.15), (0, 2.35, 6.55)], 8)
    r = np.interp(np.arange(9), [0, 3, 8], [.44, .36, .25])
    b.solid("TailGlow", [loft(line, r * .80, 6, (1, 0, 0))], LIGHT)
    for i in range(8):                                     # rings of marble with the fire between them
        p, q = line[i], line[i + 1]
        b.solid("Tail", [loft([p + (q - p) * .06, p + (q - p) * .24, p + (q - p) * .94], [r[i] * .92, r[i] * 1.14, r[i] * .98], 6, (1, 0, 0))], O.GOLD if i in (2, 5) else stone)
    S = E.Frame(line[-1], .62, (22, 0, 0))
    b.solid("Tail", S(hull([(.30, .45, .30), (.46, -.20, .34), (.62, .20, .05), (.40, -.95, .20), (.18, -1.45, .10), (.20, -1.40, -.10), (.46, -.60, -.12), (.40, .45, -.25)], True),
                      F.move(hull([(.42, .05, -.16), (.32, -.85, -.16), (.14, -1.25, -.16), (.30, 0, -.40), (.12, -1.0, -.34)], True), rot=(30, 0, 0), about=(0, .1, -.2)),
                      *both(hull([(.20, -.95, .24), (.52, -.28, .34), (.70, .12, .52), (.46, -.10, .46), (.44, -.36, .20)]))), stone)
    b.solid("TailGlow", S(*both(hull([(.42, -.62, .19), (.52, -.30, .27), (.60, -.30, .14), (.50, -.62, .10)]))), LIGHT)
    b.solid("Tail", S(*both(F.horn([(.18, -1.26, -.04), (.19, -1.36, -.28), (.17, -1.26, -.50)], .08, 4, 2, up=(0, 1, 0), full=.4))), O.GOLD)
    b.solid("Tail", S(*both(hull([(.40, .30, .10), (1.05, .62, .30), (1.15, .95, -.40), (.45, 1.2, -.75), (.30, .80, -.30), (.80, .60, -.10)]))), O.GOLD)      # its hood

    # ---- pieces of the temple in the pull of its fire
    for part, at, items in (("Ruins", (1.9, .6, 5.6), (((2.45, .35, 5.35), (.3, .2, 1), .44, .95, .45), ((1.75, 1.70, 6.05), (-.5, .4, 1), .30, .60, .3))), ("Ruins2", (-1.9, .6, 5.6), (((-2.50, .55, 5.60), (-.45, .1, 1), .42, .80, .5), ((-1.70, 1.85, 5.20), (.6, .5, .8), .32, .70, .35)))):
        b.part(part, "Body", "part", "float", at)
        b.part(part + "Glow", part, "glow", glow=LIGHT)
        for i, (p, axis, rad, high, split) in enumerate(items):
            p, a = np.array(p), O.unit(axis)
            b.solid(part, [O.drum(p, a, rad, high, 6, split, i + 2)], O.MARBLE)
            b.solid(part, [loft([p - a * high * .62, p - a * high * .46], [rad * 1.20, rad * 1.10], 8, (0, 1, 0))], O.GOLD)
            b.solid(part + "Glow", [hull([p - a * high * .60 + np.array(q) * rad * .6 for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))] + [p - a * high * (1.35 - .2 * i)])], LIGHT)

    b.spot("Mouth", main((0, -1.4, -.5)), "Jaw")
    b.spot("MouthL", left((0, -1.4, -.4)), "JawL")
    b.spot("MouthR", right((0, -1.4, -.4)), "JawR")
    b.spot("Heart", c - (0, .2, 0), "Body")
    b.spot("PawL", (1.66, -2.5, .1), "ShinFL")
    b.spot("PawR", (-1.64, -1.9, .1), "ShinFR")
    return b
