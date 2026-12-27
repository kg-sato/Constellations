"""SparkWolf (Epic): a lean storm wolf on the hunt. Head below its shoulders, one paw far ahead, a mane like a thundercloud, a scar over its muzzle, a tail that branches like lightning.
MOVE: 0 to 0.5 s it sinks lower, 0.5 to 0.8 s it throws its head up, 0.8 to 1.8 s it howls with an open jaw while mane and tail ruffle, 1.8 to 2.2 s it goes back to the hunt.
EFFECT: at 0.8 s a yellow bolt runs down its back from Mane over Back to TailTip and from there into the ground, small bolts under its four paws (PawL, PawR), blue blocky mist from its mouth."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, horn, hull, loft, mix, stroke, window  # noqa: E402
from beasts._bolt import G, wear  # noqa: E402
from beasts._head import Face, row  # noqa: E402

BLUE, SKY, DEEP = (52, 132, 240), (120, 186, 255), (24, 40, 112)
FROST, SHADE = (222, 240, 255), (142, 172, 226)
NIGHT, BONE = (16, 22, 66), (252, 252, 244)
LIGHT, MOUTH = (255, 230, 40), (128, 34, 66)
NAVY = (24, 34, 98)
STORM = [(0, NIGHT), (.45, NAVY), (.80, (38, 72, 176)), (1, BLUE)]
SILVER = [(0, (96, 108, 156)), (.5, (182, 198, 236)), (1, (248, 252, 255))]
ARMOUR = [(0, NIGHT), (.5, (30, 44, 116)), (1, (60, 84, 180))]
FACE = [(0, SHADE), (.40, FROST), (1, (250, 254, 255))]


def fur(c, n):
    """the flanks; back, belly and face have colours of their own"""
    return mix(BLUE, SKY, np.clip(n[:, 2], 0, 1) * .6)


def ice(c, n):
    return mix(FROST, SHADE, np.clip(-n[:, 2] * .9, 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (110, 150), w=.96, l=1.22, h=.44, toes=4, claw=1.15)
    s = 1 if hip[0] > 0 else -1
    for q in (up, low):                                     # blue outside, pale inside
        q.paint(lambda c, n: np.where((n[:, 0] * s < -.25)[:, None], ice(c, n), fur(c, n)))
    low.mark(F.below(knee[2] * .74), NAVY, **F.ROUND)       # dark stockings with a jagged rim
    for a in range(3):
        w = np.array((np.cos(a * 2.094 + .52), np.sin(a * 2.094 + .52), 0))
        m = np.array(knee) * .6 + np.array(hock) * .4
        low.mark([window((m[0], m[1], knee[2] * .74), -w, [(-.17, -.05), (.17, -.05), (0, .30)], deep=.7)], NAVY, False)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, BONE)
    # fur that hangs over the elbow or the hock
    k = np.array(knee)
    tuft, _ = H.row(up, [k + (s * r[1] * .9, .05, .42), k + (0, r[1] * 1.2, .46), k + (-s * r[1] * .6, .15, .42)], (0, .55, -1), 3, .78, STORM, seed=len(tag), drop=.5, full=1.5)
    b.put("Leg" + tag, tuft, studs=False)
    if tag[0] == "F":                                       # shin guards of a war wolf
        w = np.array(hock)
        d = (w - k) / np.linalg.norm(w - k)
        out = np.array((0, -1, 0)) + d * d[1]
        out /= np.linalg.norm(out)
        wear(b, "Shin" + tag, G.place(G.greave(.50, SILVER, ARMOUR, gem=SKY), k * .46 + w * .54 + out * r[1] * .86, out, -d))


def build():
    b = F.Beast("SparkWolf", "Epic", 7.6, 6.5)

    # ---- body: deep chest, drawn-in belly, shoulder blades higher than the head
    b.part("Body", None, "part", "breathe", (0, .2, 2.8))
    body = F.skin([
        loft([(0, -1.9, 2.70), (0, -1.4, 2.78), (0, -.6, 2.82), (0, .3, 2.98), (0, 1.1, 3.05), (0, 1.75, 2.95), (0, 2.2, 2.85)], [(.58, .55, .70), (.86, .72, 1.05), (.86, .68, 1.0), (.64, .54, .62), (.56, .50, .46), (.68, .60, .58), (.40, .40, .40)], 8, square=.88),
        *both(blob((.46, -1.15, 3.45), (.34, .66, .42), (12, 0, 0)), blob((.48, 1.55, 3.0), (.42, .74, .58))),
        loft([(0, -1.2, 3.1), (0, -2.0, 3.15), (0, -2.7, 3.05)], [.78, .74, .64], 8)], 280, .055, 2, True).paint(fur)
    look = (-1, 0, 0)
    # a dark saddle with a jagged rim, a pale belly that rises towards the loins
    body.mark([window((0, .3, 3.30), look, [(-4, 2), (4, 2), (4, -.02), (-4, -.02)])], NAVY, **F.ROUND)
    for i, y in enumerate((-.30, .45, 1.20)):
        body.mark([window((0, y, 3.30), look, [(-.30, .04), (.30, .04), (.12, -.26 - .14 * (i % 2))])], NAVY, **F.ROUND)
    body.mark([window((0, 0, 2.42), look, [(-4, -4), (4, -4), (4, .72), (-4, -.42)])], FROST, **F.ROUND)
    b.put("Body", body)
    belly = H.fur(body, [[(.42, -.9, 1.90), (.30, .1, 2.35), (.2, .9, 2.6)], [(.72, -1.2, 2.25), (.60, -.2, 2.45), (.45, .8, 2.75)]][:1], (.1, 1, -.55), .95, 4, FACE, both=True, seed=3, drop=.3)
    back = H.fur(body, [[(0, 2.05, 3.30), (.30, 1.9, 3.25)], [(0, 1.45, 3.55), (.34, 1.35, 3.45)], [(0, .85, 3.55), (.32, .75, 3.45)], [(0, .2, 3.55), (.34, .1, 3.45)]], (0, 1, .25), 1.05, 1, STORM, both=True, seed=5, lift=1.3)
    b.put("Body", belly, back, studs=False)

    front, hind = ((.42, .60), .34, .26), ((.46, .78), .38, .23)
    leg(b, "FL", (.74, -1.35, 2.70), (.90, -1.45, 1.66), (.92, -2.30, .84), (.94, -2.70), front)
    leg(b, "FR", (-.74, -1.35, 2.70), (-.90, -.75, 1.64), (-.92, -.82, .74), (-.94, -1.06), front)
    leg(b, "HL", (.60, 1.50, 2.80), (.82, 1.00, 1.76), (.80, 2.10, 1.08), (.82, 1.92), hind)
    leg(b, "HR", (-.60, 1.50, 2.80), (-.82, 1.30, 1.72), (-.80, 2.62, 1.12), (-.82, 2.50), hind)

    # ---- head: long and narrow, held low
    f = Face(b, (0, -2.85, 3.0), 1.36, LIGHT, tilt=9, gape=26)
    skull = hull([(.36, .45, .50), (.40, -.38, .54), (.56, .0, .22), (.56, -.46, .06), (.42, .40, -.30), (.38, -.55, -.20)], True)
    muzzle = hull([(.22, -.42, .38), (.13, -1.34, .20), (.17, -1.58, .12), (.25, -1.50, -.02), (.24, -1.44, -.14), (.15, -1.62, -.08), (.40, -.5, -.18)], True)
    ridge = hull([(.12, -.36, .60), (.09, -1.28, .28), (.16, -1.2, .14), (.20, -.36, .36)], True)
    brow = hull([(.08, -.58, .42), (.13, -.88, .36), (.54, -.54, .58), (.66, -.12, .70), (.60, -.38, .40), (.12, -.80, .24), (.34, -.12, .60)])
    cheek = hull([(.38, -.72, .0), (.66, -.28, .10), (.74, .06, -.12), (.58, -.32, -.30), (.34, -.4, -.12)])

    def face_(c, n):
        """a mask of ice; crown and brows are dark"""
        return np.where(((n[:, 2] > .30) & (c[:, 1] > f.at((0, -.86, 0))[1]) | (c[:, 1] > f.at((0, -.05, 0))[1]))[:, None], mix(NAVY, BLUE, np.clip(n[:, 2] - .3, 0, 1) * .5), ice(c, n))

    head = f.skull([skull, muzzle, ridge, *both(brow, cheek)], 340, face_, MOUTH)
    f.eyes(head, (.38, -.70, .23), (-.46, .86, -.18), [(-.34, -.12), (-.21, .15), (.34, .30), (.42, .04), (.05, -.23)], [(-.23, -.07), (-.14, .05), (.24, .18), (.26, .05), (.02, -.10)], NIGHT, SHADE)
    head.mark([window(f.at((0, -1.1, .3)), (0, .25, -1), [(-.10, -.55), (.10, -.55), (.16, .1), (.22, .9), (-.22, .9), (-.16, .1)], up=(0, 1, 0), deep=.7)], NAVY, False)          # a dark line down the nose
    head.mark(stroke(f.at((.45, -.70, .30)), (-.55, .82, -.15), [(-.30, .62), (-.08, .22), (.06, -.22), (.26, -.62)], (.03, .12, .12, .02), deep=.75), (104, 72, 132), False)       # the scar: over its left eye only
    head.mark(stroke(f.at((-.2, -1.15, .1)), (.75, .60, -.25), [(-.26, .16), (.0, .02), (.28, -.16)], (.02, .10, .02), deep=.5), (104, 72, 132), False)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.12, -1.54, .22), (.17, -1.58, .06), (.08, -1.72, .16), (.09, -1.72, .05), (.08, -1.42, .25)], True)), NIGHT)
    b.solid("HeadFace", f.h(*both(horn([(.19, -1.46, -.09), (.21, -1.54, -.34), (.19, -1.47, -.55)], .075, 5, 3, up=(0, 1, 0), full=.45)), *row((.25, -1.24, -.12), (.36, -.66, -.16), 5, .056, .18), *row((.05, -1.58, -.08), (.13, -1.56, -.08), 2, .04, .13)), BONE)
    f.jaw([hull([(.36, -.18, -.18), (.34, -.28, -.46), (.18, -1.38, -.20), (.16, -1.46, -.32), (.13, -1.26, -.50), (.38, -.55, -.24)], True)], 120, ice, MOUTH)
    b.solid("JawFace", f.j(*both(horn([(.13, -1.34, -.22), (.14, -1.40, -.02), (.12, -1.33, .13)], .062, 5, 3, up=(0, 1, 0), full=.45)), *row((.18, -1.16, -.22), (.30, -.64, -.22), 4, .05, -.15)), BONE)
    b.solid("JawFace", f.j(loft([(0, -.32, -.18), (0, -.80, -.12), (0, -1.16, -.14), (0, -1.28, -.2)], [(.18, .06), (.17, .07), (.12, .06), (.05, .02)], 6)), (236, 92, 120))
    for s, tag in ((1, "L"), (-1, "R")):                    # ears laid back, one torn
        e = hull([(.20, -.02, .52), (.54, .02, .34), (.44, .22, .36), (.62, .46, 1.10), (.42, .52, 1.16 if s > 0 else 1.02), (.34, .06, .74)])
        i = hull([(.27, -.04, .54), (.50, .0, .42), (.56, .36, .98), (.42, .38, .98), (.36, -.02, .70)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.38 * s, .12, .45))))
        b.solid("Ear" + tag, f.h(e if s > 0 else flip(e)), fur)
        b.solid("Ear" + tag, f.h(i if s > 0 else flip(i)), NIGHT)

    # ---- mane: one dark cloud from the cheeks over the shoulders, its tips carry the charge
    b.part("Mane", "Head", "part", "ruffle", tuple(f.at((0, .3, .1))))
    b.part("ManeGlow", "Mane", "glow", glow=LIGHT)
    core = H.volume([(0, -2.95, 3.12), (0, -2.45, 3.18), (0, -1.85, 3.28), (0, -1.15, 3.30), (0, -.45, 3.22), (0, .0, 3.15)], [(.30, .30, .30), (.98, .98, 1.10), (1.10, 1.04, 1.24), (1.10, .92, 1.10), (.86, .62, .7), (.4, .3, .3)], NIGHT)
    rings = [((0, -2.72, 3.14), 9, 1.25, None, 120), ((0, -2.30, 3.20), 11, 1.80), ((0, -1.55, 3.28), 11, 1.95, None, 140)]
    hair, glow = H.mane(core, rings, STORM, "lock", fall=.30, seed=6, light=("tips", .13), strands=0)
    cheeks, _ = H.face(core + head, [tuple(f.at(q)) for q in ((.10, -.20, .74), (.52, -.12, .62), (.76, -.05, .15), (.74, .0, -.30), (.48, .0, -.60), (.16, .0, -.72))], 5, 1.15, FACE, seed=2)
    fore = [H.row(core + head, [tuple(f.at(q)) for q in line_], (.30, 1, .30), 3, long, STORM, seed=9, both=True, lift=1.4, full=1.6, thick=.5)[0]
            for line_, long in (((( .0, .22, .62), (.40, .20, .56)), 1.45), (((.0, -.16, .62), (.30, -.14, .60)), 1.15))]          # a crest between the ears
    b.put("Head", cheeks, studs=False)                      # on the head: on the mane they would slide over its eyes when it ruffles
    b.put("Mane", hair, *fore, studs=False)
    b.put("ManeGlow", glow, studs=False)

    # ---- tail: it branches like lightning; one thick trunk of locks, four strands of different length leave it in turns
    b.part("Tail", "Body", "part", "wag", (0, 2.1, 3.05))
    trunk = F.curve([(0, 1.85, 2.95), (0, 3.00, 3.22), (0, 3.80, 3.95), (0, 4.20, 5.00), (0, 4.55, 6.10)], 12)
    way = np.gradient(trunk, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    up = np.cross((1, 0, 0), way)
    fat = np.interp(np.linspace(0, 1, 13), (0, .25, .60, 1), (.17, .27, .20, .06))
    long_ = [(0, NIGHT), (.35, NAVY), (.60, (38, 72, 176)), (.80, BLUE), (.92, SKY), (1, FROST)]
    short = [(0, NAVY), (.22, (38, 72, 176)), (.42, BLUE), (.66, SKY), (1, FROST)]
    got = [H.volume(trunk[:11:2], [f * .9 for f in fat[:11:2]], NAVY, 6)]
    for k, a in enumerate(np.radians((90, 18, 162, 234, 306))):
        out, n = np.array((math.cos(a), 0, 0)) + up * math.sin(a), (13, 11, 12, 10, 11)[k]
        got.append(H.sweep((trunk + out * fat[:, None])[:n], out[:n], .25, .20, "lock", long_, (1.10, .88, 1.0, .84, .94)[k], ridge=(.0, .3, -.3, .25, -.25)[k]))
    for i, tip, wide in ((3, (.55, 5.00, 3.30), .23), (5, (-.60, 5.35, 4.55), .21), (7, (.35, 3.10, 5.35), .17), (9, (-.25, 5.05, 5.60), .13)):
        p, q = trunk[i], np.array(tip)
        d, l = (q - p) / np.linalg.norm(q - p), np.linalg.norm(q - p)
        s = np.cross(d, (0, 0, 1.0))
        s /= np.linalg.norm(s)
        over = np.cross(s, d)
        for k, (x, z, far) in enumerate(((0, .10, 1.0), (.11, -.05, .78), (-.11, -.05, .62))):         # three locks a strand
            o = s * x * 6 + over * (z * 6 if k else 1)
            path = [p - d * .10, p + d * l * .45 + s * x + over * (z + .05), p + d * l * far + s * x * 1.6 + over * z * .6]
            got.append(H.sweep(F.curve(path, 8), np.tile(o / np.linalg.norm(o), (9, 1)), wide * (1, .8, .7)[k], wide * .75, "lock", short, (1.08, .92, .98)[k]))
    b.put("Tail", *got, studs=False)
    end = trunk[-1]

    # ---- three stones with star signs that circle over its back
    b.part("Runes", "Body", "part", "orbit", (0, .45, 4.80))
    wear(b, "Runes", G.runes((0, .45, 4.80), 1.15, 3, .46, ARMOUR, LIGHT, seed=2), light=LIGHT)
    b.spot("Runes", (0, .45, 4.80), "Runes")
    b.spot("Mouth", f.at((0, -1.4, -.4)), "Head")
    b.spot("Mane", (0, -1.9, 4.5), "Mane")
    b.spot("Back", (0, .4, 3.75), "Body")
    b.spot("TailTip", end, "Tail")
    b.spot("PawL", (.94, -2.7, .1), "ShinFL")
    b.spot("PawR", (-.94, -1.1, .1), "ShinFR")
    return b
