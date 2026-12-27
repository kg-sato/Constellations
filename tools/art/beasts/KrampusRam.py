"""KrampusRam (Mythic): the winter demon that comes when the bells stop. A black ram on two hooves in a torn red coat, horns that coil twice, a beard of
frost, a golden bell on its belt, a chain of ice in its fist with a lantern of blue fire at the end. Grim, never gory.
MOVE: 0 to .5 s it leans back and raises the chain arm (ArmR 60 degrees up); .5 to 1.3 s it swings the chain twice round over its head (Chain spins about
the fist); 1.3 to 1.6 s it brings it down before its hooves with a stamp of LegL; 1.6 to 2.2 s it straightens, the bell on its belt still swings.
EFFECT: the lantern draws a ring of blue fire blocks (62, 132, 255, white in the middle) through the air; at the blow a wave of low blue flames runs out in a
ring from Lantern; three golden rings of sound from Bell; red sparks from the eyes while it swings."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, hull, loft, mix, window
from beasts import _brute, _gear as G, _hair as H, _head

PELT, TOP, DEEP = (54, 44, 62), (112, 94, 122), (24, 18, 32)
HIDE, PALE = (120, 100, 116), (178, 156, 160)
RED, WINE, FROST = (206, 32, 44), (112, 14, 34), (232, 244, 255)
LIGHT = (62, 132, 255)
HORN = [(0, (92, 70, 66)), (.40, (160, 128, 106)), (.80, (206, 180, 148)), (1, (252, 240, 214))]
LOCK = [(0, (24, 18, 32)), (.45, (58, 48, 70)), (.80, (112, 98, 130)), (1, (196, 206, 236))]
BEARD = [(0, (96, 90, 120)), (.35, (176, 192, 226)), (1, (255, 255, 255))]
CLOTH = [(0, WINE), (.5, RED), (1, (244, 76, 70))]
FUR = [(0, (176, 192, 226)), (.5, FROST), (1, (255, 255, 255))]
ICE = [(0, (36, 96, 200)), (.5, (112, 190, 250)), (1, (236, 250, 255))]
IRON = [(0, (46, 50, 74)), (.5, (104, 114, 146)), (1, (190, 204, 230))]


def pelt(c, n):
    return mix(mix(PELT, TOP, np.clip(n[:, 2], 0, 1) * .9), DEEP, np.clip(-n[:, 2] + .05, 0, 1) * .85)


def face(c, n):
    return mix(HIDE, PALE, np.clip(.2 + .8 * n[:, 2], 0, 1))


def coat(c, n):
    return mix(RED, WINE, np.clip(.35 - .8 * n[:, 2], 0, 1))


def hooves(foot, s):
    """a cloven hoof: two broad toes that part in the middle, dew claws behind"""
    x, y = foot[:2]
    toe = [hull([(x + s * (.05 + q * .02), y - .92, 0), (x + s * .58, y - .70, 0), (x + s * .62, y + .20, 0), (x + s * .05, y + .28, 0), (x + s * .07, y - .62, .34), (x + s * .46, y - .46, .38), (x + s * .46, y + .14, .56), (x + s * .05, y + .18, .58)]) for q in (0, )]
    return toe


def build():
    b = F.Beast("KrampusRam", "Mythic", 7.8, 7.5)
    b.part("Body", None, "part", "breathe", (0, .1, 3.0))
    # ---- a hunched trunk: small hips, huge shoulders
    body = F.skin([loft([(0, .46, 2.10), (0, .38, 2.70), (0, .22, 3.40), (0, .02, 4.15), (0, -.22, 4.85), (0, -.50, 5.35)], [(.78, .66, .70), (.90, .74, .84), (1.06, .84, .98), (1.38, .98, 1.10), (1.46, 1.02, .96), (.90, .74, .62)], 8, (0, 1, 0), square=.88),
                   *both(blob((1.18, -.08, 4.80), (.66, .74, .66)), blob((.56, -.62, 4.25), (.60, .42, .56)))], 190, .055, 2, True).paint(pelt)
    b.put("Body", body)

    # ---- legs of a goat: shaggy thighs, thin shanks, hooves
    for s, tag, y in ((1, "L", -.36), (-1, "R", .30)):
        hip, knee, hock, foot = (np.array(q, float) for q in ((.62 * s, .34, 2.35), (.92 * s, -.42 + y * .7, 1.72), (.90 * s, .42 + y, .98), (.96 * s, .02 + y, 0)))
        up = F.skin([loft([hip + (-.10 * s, .06, .36), hip, hip * .5 + knee * .5, knee, knee + (knee - hip) * .10], [(.48, .54), (.66, .80), (.58, .66), (.40, .42), .24], 8, (0, -1, 0))], 150, .05, 1).paint(pelt)
        low = F.skin([blob(knee, (.38,) * 3), loft([knee, knee * .4 + hock * .6, hock, foot + (0, -.06, .52)], [.38, (.28, .30), (.24, .27), (.25, .28)], 8, (0, -1, 0))], 130, .045, 1).paint(pelt)
        b.leg(tag, hip, knee, up, low)
        out = lambda a, r, z: hip * .45 + knee * .55 + (math.sin(a) * r * s, -math.cos(a) * r, z)                # noqa: E731
        for z, long, seed in ((.10, 1.35, 1),):      # shag that hangs over the knee
            b.put("Leg" + tag, H.row(up, [out(a, .75, z) for a in np.linspace(-.3, math.pi + .5, 7)], (0, .12, -1), 6, long, LOCK, "lock", seed=seed, drop=.7, thick=.36, full=1.6, curl=.06)[0], studs=False)
        b.put("Shin" + tag, H.row(low, [foot + (math.sin(a) * .4 * s, -math.cos(a) * .4, .92) for a in np.linspace(.2, 2 * math.pi - .5, 6)], (0, 0, -1), 5, .62, FUR, "tuft", seed=3, full=1.6, thick=.5)[0], studs=False)
        b.solid("Shin" + tag, [*hooves(foot, s), *hooves(foot, -s)], lambda c, n: mix((26, 22, 34), (104, 98, 124), np.clip(.3 + .7 * n[:, 2], 0, 1)))

    # ---- the coat: a torn red skirt under a broad belt, a cape over the shoulders with a rim of white fur
    for i in range(5):
        a = math.radians(-96 + 48 * i)
        d = np.array((math.sin(a), -math.cos(a), 0))
        long = (1.30, .95, 1.15)[i % 3] * (1.0 if abs(a) > .5 else .82)
        root = np.array((0, .42, 2.62)) + d * (.86, .74, 0)
        b.put("Body", G.place(G.plaque([(-.50, .16), (.50, .16), (.58, -long * .66), (.26, -long * .84), (.10, -long), (-.12, -long * .74), (-.34, -long * .94), (-.58, -long * .62)], CLOTH, CLOTH, .05, .10, .07, .02, .30), root, d + (0, 0, .30)), studs=False)
    b.put("Body", G.belt(body, (0, .40, 2.66), (0, -.10, 1), .42, G.LEATHER, G.GOLD, light=LIGHT, jewels=()), studs=False)
    cape = F.skin([loft([(0, -.30, 5.42), (0, -.08, 5.12), (0, .12, 4.50), (0, .46, 3.60), (0, .78, 2.55), (0, 1.02, 1.75)], [(.86, .66, .70), (1.62, 1.00, 1.0), (1.80, 1.08, .80), (1.52, .92, .42), (1.40, .80, .24), (1.46, .74, .20)], 9, (0, 1, 0))], 150, .06, 1, True).paint(coat)
    cape = cape.inlay([[(np.array((0, 0, 1.8)), np.array((0, 0, -1.0))), (np.array((0, -.45, 4.4)), np.array((0, -1.0, -.25)) / 1.031)]], RED, .16, False, facing=(0, 0, 0), least=-1)
    cape.paint(coat)
    b.put("Body", cape)
    trim = dict(seed=3, full=1.7, thick=.62, lift=1.5)
    edge = [(1.42, -.62, 4.95), (1.60, -.42, 4.2), (1.44, -.12, 3.3), (1.36, .28, 2.4)]
    b.put("Body", H.fur(cape, [edge], (.3, .1, -1), .78, 5, FUR, "tuft", both=True, **trim),
          H.fur(cape, [[(0, 1.75, 1.90), (.75, 1.70, 1.92), (1.40, 1.05, 1.95)]], (0, .2, -1), .66, 4, FUR, "tuft", both=True, **trim),
          H.fur(cape + body, [[(0, 1.60, 5.10), (.80, 1.45, 5.12), (1.62, .70, 5.05), (1.75, -.10, 4.95), (1.10, -1.2, 4.85), (.45, -1.5, 4.60)]], lambda q, n: np.array((q[0] * .5, q[1] * .5, -1.0)), .98, 7, FUR, "tuft", both=True, **trim), studs=False)

    # ---- the golden bell on its belt
    b.part("Bell", "Body", "part", "swish", (.42, -.62, 2.52))
    b.put("Bell", G.place(G.bell(.62), (.42, -.86, 2.46), (.1, -1, 0)), studs=False)
    b.put("Bell", G.chain([(.42, -.62, 2.74), (.42, -.84, 2.62), (.42, -.88, 2.44)], .34, G.GOLD), studs=False)

    # ---- arms: heavy, shaggy to the elbow; one hangs with open claws, one lifts the chain
    for s, tag, elbow, wrist, down, palm, curl in ((1, "L", (2.28, .10, 3.60), (2.42, -.62, 2.62), (.10, -.42, -1), (-.55, -.8, .1), .55), (-1, "R", (-2.42, -.10, 4.30), (-2.62, -1.02, 5.25), (-.10, -.25, 1), (.35, -1, -.1), 1.15)):
        sh = np.array((1.50 * s, -.05, 4.85))
        flesh, claws = _brute.hand(wrist, down, palm, s, 1.02, 4, curl)
        top, low = _brute.arm(sh, elbow, wrist, (.66, .42, .50, .32), flesh, (80, 180))
        _brute.put(b, tag, sh, elbow, top.paint(pelt), low.paint(pelt))
        b.solid("Fore" + tag, claws, lambda c, n: mix((60, 50, 66), (214, 200, 196), .5 + .5 * n[:, 2]))
        el, wr = np.array(elbow, float), np.array(wrist, float)
        d = (wr - el) / np.linalg.norm(wr - el)
        b.put("Fore" + tag, G.strap(low, wr * .84 + el * .16, d, .44, G.LEATHER, G.GOLD, .10), studs=False)      # a cuff
        t = np.cross(d, (1, 0, 0))
        for k in (.12, ):
            ring = [el * (1 - k) + wr * k + (np.array((1, 0, 0)) * math.sin(a) + t * math.cos(a)) * .7 for a in np.linspace(0, 2 * math.pi, 10)]
            b.put("Fore" + tag, H.row(low, ring, (0, .2, -1) if s > 0 else (0, .8, -.6), 7, 1.10, LOCK, "lock", seed=7 + s, thick=.34, full=1.5, drop=.7, curl=.08)[0], studs=False)
        mid = sh * .45 + el * .55
        d = (el - sh) / np.linalg.norm(el - sh)
        t = np.cross(d, (0, 1, 0))
        ring = [mid + (np.array((0, 1, 0)) * math.sin(a) + t * math.cos(a)) * .8 for a in np.linspace(0, 2 * math.pi, 10)]
        b.put("Arm" + tag, H.row(top, ring, (0, .2, -1), 7, 1.25, LOCK, "lock", seed=12 + s, thick=.34, full=1.5, drop=.7, curl=.08)[0], studs=False)

    # ---- the chain of ice and the lantern of blue fire
    fist = np.array((-2.62, -1.50, 5.88))
    b.part("Chain", "ForeR", "part", "swish", tuple(fist))
    b.part("ChainGlow", "Chain", "glow", glow=LIGHT)
    path = [fist + (.62, .10, -.05), fist + (.20, -.18, .12), fist + (-.40, -.20, .02), fist + (-.78, -.30, -.70), fist + (-.86, -.45, -1.65), fist + (-.70, -.60, -2.60)]
    b.put("Chain", G.chain(path, .72, ICE, thick=.18), studs=False)
    box, fire = G.split(G.place(G.lantern(1.05, IRON, LIGHT), np.array(path[-1]) + (0, 0, .05), (-.3, -1, 0)), LIGHT)
    b.put("Chain", box, studs=False)
    b.put("ChainGlow", fire, studs=False)
    foot = np.array(path[-1])

    # ---- head: a ram's long skull thrust forward, the jaw of a beast
    f = _head.Face(b, (0, -1.42, 5.62), 1.44, LIGHT, 12, gape=20)
    skull = [hull([(.40, .46, .56), (.46, -.40, .60), (.62, .0, .24), (.58, -.48, .06), (.44, .42, -.30), (.42, -.55, -.22)], True),
             hull([(.24, -.40, .62), (.20, -.95, .52), (.16, -1.36, .28), (.25, -1.50, .08), (.26, -1.42, -.14), (.38, -.5, -.18)], True),
             *both(hull([(.08, -.56, .52), (.14, -.86, .48), (.58, -.56, .60), (.72, -.10, .60), (.62, -.44, .40), (.12, -.80, .32)]), hull([(.40, -.76, .0), (.66, -.36, .10), (.70, .0, -.14), (.54, -.40, -.34), (.34, -.5, -.14)]))]
    head = f.skull(skull, 280, face, (112, 26, 54), .042)
    head.mark([window(f.at((0, -.75, .6)), (0, .5, -.86), [(-.16, .52), (.16, .52), (.10, -.60), (-.10, -.60)], deep=.8)], PALE, False)
    f.eyes(head, (.42, -.60, .25), (-.24, .96, -.12), [(-.24, -.16), (-.20, .12), (.26, .28), (.34, .0), (.05, -.24)], [(-.17, -.09), (-.13, .06), (.20, .18), (.24, .03), (.02, -.14)], DEEP, DEEP)
    b.put("Head", head)
    b.solid("Head", f.h(*both(hull([(.05, -1.42, .24), (.20, -1.40, .22), (.22, -1.54, .06), (.05, -1.56, .04), (.12, -1.36, .02)]))), DEEP)
    f.jaw([hull([(.38, -.20, -.20), (.36, -.30, -.46), (.24, -1.26, -.20), (.22, -1.36, -.34), (.16, -1.16, -.50), (.42, -.55, -.24)], True)], 150, face, (112, 26, 54))
    b.solid("HeadFace", f.h(*_head.row((.24, -1.32, -.12), (.36, -.66, -.16), 6, .062, .20), *both(F.horn([(.24, -1.40, -.08), (.27, -1.46, -.30), (.25, -1.42, -.48)], .08, 5, 3, up=(0, 1, 0), full=.5))), (250, 242, 226))
    b.solid("JawFace", f.j(*_head.row((.20, -1.14, -.22), (.34, -.62, -.24), 5, .056, -.17), *both(F.horn([(.17, -1.26, -.24), (.20, -1.33, -.02), (.19, -1.28, .22)], .085, 5, 3, up=(0, 1, 0), full=.5))), (250, 242, 226))
    b.solid("JawFace", f.j(loft([(0, -.35, -.20), (0, -.80, -.15), (0, -1.10, -.16), (0, -1.24, -.22)], [(.18, .05), (.17, .07), (.12, .06), (.05, .03)], 6)), (228, 70, 98))
    # the beard of frost, one body of long locks
    chin = f.at((0, -1.05, -.62))
    b.put("Jaw", H.tail([chin + (0, .06, .34), chin + (0, -.06, -.05), chin + (0, -.10, -.75), chin + (0, .12, -1.55)], .42, BEARD, "brush", rows=(), count=5, seed=2)[0], studs=False)
    # horns: they coil twice round the ears; rings, ridge, frost in the tips
    u = np.linspace(0, 1, 13)                               # up from the brow, back, down, forward under the ear and out
    phi, q = np.radians(-38 + 440 * u), 1.02 - .62 * u
    path = np.array(f.at((.34, -.16, .50))) + np.c_[.10 + 1.42 * u ** 1.15, .62 + np.sin(phi) * q, -.78 + np.cos(phi) * q] - (.10, 0, .02)
    horn = G.horn(path, .42, HORN, 10, up=(0, -.6, 1), upto=.86, keel=.34)
    b.put("Head", horn, H.mirror(horn), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # ears hang under the coils
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.52 * s, .05, .20))))
        b.put("Ear" + tag, G.fin(f.at((.50 * s, .04, .20)), (s, .10, -.42), (0, 1, .2), .92, .22, [(0, DEEP), (.6, HIDE), (1, PALE)], thick=.5), studs=False)
    # the mane: shaggy hair from the brow down the nape
    b.part("Mane", "Head", "part", "ruffle", tuple(f.at((0, .3, .1))))
    comb = head + body
    b.put("Mane", H.row(comb, [f.at((x, -.18, .60)) for x in (-.32, 0, .32)], lambda p, n: np.array((p[0] * .6, -.8, -.1)), 3, .72, LOCK, "lock", seed=5, lift=1.3, thick=.5)[0],
          H.fur(comb, [[f.at((0, y, .62)), f.at((.50, y, .50))] for y in (.80, .20)], (.1, 1, -.25), 1.35, 3, LOCK, "lock", 6, True, thick=.5, lift=1.5, curl=.12), studs=False)

    b.part("Tail", "Body", "part", "wag", (0, 1.05, 2.5))
    b.put("Tail", H.tail([(0, .90, 2.55), (0, 1.40, 2.50), (0, 1.85, 2.15), (0, 2.05, 1.55)], .34, LOCK, "brush", rows=(), count=6)[0], studs=False)
    b.spot("Lantern", foot + (0, 0, -.5), "Chain")
    b.spot("Bell", (.42, -.90, 2.0), "Bell")
    b.spot("Fist", fist, "ForeR")
    b.spot("Mouth", f.at((0, -1.4, -.35)), "Jaw")
    return b
