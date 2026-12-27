"""SunfurMonkey (Cosmic): the ape king of the sun. It has just landed: one fist in the ground, one knee low, the other hand thrown out; behind its blue
face a mane like a corona and a burning disc, and its long tail holds a golden war staff over its head.
MOVE: 2.2 s. 0 to .3 s it crouches; .3 to .9 s it leaps to 1.2 times its height, Tail whirls Staff once round (a full turn); .9 s it lands on ArmR, the fist
first, Body dips by a tenth, Mane blown back; it holds the pose until 1.5 s, throws Head up, Jaw open, roars until 2.2 s.
EFFECT: pale gold (255, 228, 120). At the leap Staff leaves a full bright circle in the air; at the landing a sun disc opens flat on the ground from FistR
(twelve long rays and twelve short ones, 2 times its height across, .6 s), cracks of light run outward, and Halo flares for .3 s with the roar."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, window
from beasts import _brute
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s14_tree as Y
from beasts import _s7_face as E

FUR, GOLDEN, RUST = (252, 168, 44), (255, 214, 96), (182, 78, 26)
BLUE, PALE, NAVY = (74, 140, 246), (160, 208, 255), (26, 44, 124)
LIGHT = (255, 228, 120)
COAT = [(0, (150, 58, 22)), (.40, (238, 140, 34)), (.80, (255, 200, 70)), (1, (255, 240, 160))]
RAYS = [[(0, (214, 96, 22)), (.35, (255, 176, 44)), (.75, (255, 222, 96)), (1, (255, 250, 200))], [(0, (150, 50, 22)), (.45, (240, 126, 30)), (1, (255, 206, 84))]]
ROYAL = [(0, (20, 28, 84)), (.5, (38, 66, 170)), (1, (92, 140, 240))]
hide = Y.shade(GOLDEN, FUR, RUST, .75, .9)
skin_ = Y.shade(PALE, BLUE, NAVY, .7, .8)


def fist(wrist, down, palm, s, size):
    """a closed hand -> (the block that melts into the arm, four knuckles and a thumb as pieces of their own)"""
    d, c = H.unit(down), H.unit(palm)
    c = H.unit(c - d * (c @ d))
    w, o = np.cross(d, c), np.array(wrist, float)
    w = w if w[0] * s > 0 else -w
    at = lambda x, y, z: o + (w * x + c * y + d * z) * size                                                    # noqa: E731
    out = [hull([at(x, y, z) for x, y, z in ((-.40, -.34, -.10), (.40, -.34, -.10), (-.40, .34, -.10), (.40, .34, -.10), (-.52, -.34, .42), (.52, -.34, .42), (-.50, .40, .40), (.50, .40, .40), (-.48, .34, .74), (.48, .34, .74))])]
    fingers = []
    for i in range(4):
        x = -.45 + .30 * i
        fingers.append(hull([at(x + e * .135, y, z) for e in (-1, 1) for y, z in ((-.52, .46), (-.46, .86), (-.10, .98), (.36, .92), (.40, .50), (-.20, .40))]))
    fingers.append(hull([at(x, y, z) for x, y, z in ((-.60, .10, .25), (-.60, .50, .30), (-.30, .66, .50), (-.64, .20, .62), (-.30, .52, .74), (-.62, .52, .56))]))
    return out, fingers


def arm(b, s, tag, shoulder, elbow, wrist, hand, seed):
    sh, el, wr = (np.array(p, float) for p in (shoulder, elbow, wrist))
    top, low = _brute.arm(sh, el, wr, (.80, .54, .64, .44), hand, (120, 330))
    d = H.unit(wr - el)
    top.paint(hide)
    low.paint(hide).mark([[(wr - d * .30, -d)]], BLUE, **F.ROUND)
    low.c = [skin_(None, F.normal(q)[None])[0] if (q.mean(0) - (wr - d * .30)) @ d > 0 else c for q, c in zip(low.q, low.c)]
    _brute.put(b, tag, sh, el, top, low)
    # the coat: long locks over the shoulder and off the back of the forearm
    for part, limb, a, z, long, shares, n in (("Arm", top, sh, el, 1.35, (.62, -.08), 6), ("Fore", low, el, wr, 1.10, (.05,), 5)):
        t = H.unit(z - a)
        x = H.unit(np.cross(t, (0, 1, .01)))
        y = np.cross(t, x)
        rings = [[a + (z - a) * q + (x * math.cos(v) + y * math.sin(v)) * .9 for v in np.linspace(0, 2 * math.pi, 9)] for q in shares]
        b.put(part + tag, H.fur(limb, rings, tuple(t + np.array((0, .30, -.1))), long, n, COAT, "lock", seed, thick=.42, full=1.45, lift=1.1), studs=False)
    # a bracer: gold rims, a royal blue field, a stone of the sun
    m, r = el * .30 + wr * .70, wr * .80 + el * .20
    band, gem = G.split(H.join([G.strap(low, m, d, .74, ROYAL, G.GOLD, .13, 12)]), LIGHT)
    b.put("Fore" + tag, band, studs=False)
    p, o = G.spot(low, m, d, 0)
    out = H.unit(np.cross(d, (1, 0, 0)) * -1)
    out = out if out[1] < 0 or out[2] > 0 else -out
    b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", None, tuple(el), LIGHT)
    face, gem = G.split(G.place(G.jewel(.26, LIGHT, G.GOLD, LIGHT), m + out * (np.linalg.norm(H.Comb(low).out(m, out) - m) + .14), out), LIGHT)
    b.put("Fore" + tag, face, studs=False)
    b.put("Fore" + tag + "Glow", gem, studs=False)


def build():
    b = F.Beast("SunfurMonkey", "Cosmic", 8.0, 11.0)
    b.part("Body", None, "part", "breathe", (0, .6, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    line = [(0, 1.95, 1.95), (0, 1.35, 2.20), (0, .55, 2.75), (0, -.25, 3.45), (0, -.90, 4.10), (0, -1.40, 4.65)]
    body = F.skin([loft(line, [(.80, .66, .66), (1.10, .86, .84), (1.12, .86, .86), (1.46, 1.02, 1.08), (1.36, .96, 1.02), (.80, .74, .74)], 8, square=.9),
                   *both(blob((1.10, -.65, 4.05), (.70, .76, .66), (0, 18, 0)), blob((.50, -1.10, 3.45), (.58, .46, .56), (-30, 0, 0)))], 340, .06, 2, True).paint(hide)
    chest = (0, .80, .62)
    body.mark([window((0, -1.1, 3.2), chest, [(-.86, .75), (.86, .75), (1.02, .20), (.66, -.70), (.34, -1.30), (-.34, -1.30), (-.66, -.70), (-1.02, .20)], deep=1.7)], BLUE, False, least=.05)     # a bare blue chest, cut in muscles
    for x, z, w, h in ((.46, .34, .80, .62), (.27, -.38, .46, .34), (.25, -.80, .40, .30)):
        body.mark([window((0, -1.1, 3.2), chest, [(x - w / 2, z + h / 2), (x + w / 2, z + h / 2 - .06), (x + w / 2 - .10, z - h / 2 + .05), (x - w / 2 + .02, z - h / 2)], deep=1.7)], PALE, True, least=.05)
    b.put("Body", body)
    ring = lambda y, z, r, lo, hi, m=5: [(math.sin(a) * r, y - .3 * math.cos(a), z + math.cos(a) * r) for a in np.radians(np.linspace(lo, hi, m))]      # noqa: E731
    b.put("Body", H.fur(body, [ring(.60, 2.8, 1.3, 14, 118), ring(-.35, 3.6, 1.3, 0, 100)], lambda p, n: np.array((p[0] * .1, 1.0, -.75)), 1.50, 4, COAT, "lock", 4, True, thick=.42, full=1.5), studs=False)
    # the rump and the middle of the back: locks right across, so that no parting opens over the tail
    b.put("Body", H.fur(body, [[(-1.1, 1.55, 2.1), (-.6, 1.55, 2.8), (0, 1.55, 3.0), (.6, 1.55, 2.8), (1.1, 1.55, 2.1)], [(-.8, .75, 3.3), (0, .75, 3.6), (.8, .75, 3.3)]], (0, .9, -.8), 1.45, 5, COAT, "lock", 9, thick=.42, full=1.6), studs=False)
    # a king's belt with a cloth in front
    mid, axis = (0, 1.20, 2.30), (0, -.90, .42)
    b.put("Body", G.strap(body, mid, axis, .36, ROYAL, G.GOLD, .12, 16), studs=False)
    p, o = G.spot(body, mid, axis, 180)
    p, o = np.array((0, .72, 1.62)), np.array((0, -.75, -.55))
    apron = [(-.46, .30), (.46, .30), (.56, -1.25), (0, -1.65), (-.56, -1.25)]
    b.put("Body", G.place(G.plaque(apron, G.GOLD, ROYAL, .09, .08, .04), (0, .10, 1.75), (0, -1, .10)), studs=False)
    b.solid("BodyGlow", [F.gem((0, .0, 1.42), (0, -1, .1), 8, .34, .17, .08)], LIGHT)

    # ---- legs: one foot flat, one knee low
    fur_ring = lambda k: [np.array(k) + (math.sin(a) * .8, math.cos(a) * .8, .02) for a in np.linspace(0, 2 * math.pi, 8)]                                 # noqa: E731
    for s, tag, hip, knee, hock, foot in ((1, "L", (.80, 1.25, 2.10), (2.05, .20, 2.25), (1.95, .95, .74), (2.05, .45)), (-1, "R", (-.80, 1.25, 2.10), (-1.85, .15, 1.40), (-1.65, 1.62, .78), (-1.70, 1.55))):
        up, low, claws = F.limb(hip, knee, hock, foot, ((.68, .74), .50, .34), (110, 260), w=1.12, l=1.75, h=.42, toes=4, claw=.9)
        up.paint(hide)
        low.paint(hide).mark(F.below(.92), BLUE, **F.ROUND)
        low.c = [skin_(None, F.normal(q)[None])[0] if q.mean(0)[2] < .92 else c for q, c in zip(low.q, low.c)]
        b.leg(tag, hip, knee, up, low)
        b.solid("Shin" + tag, claws, lambda c, n: mix(NAVY, GOLDEN, .5 + .5 * n[:, 2]))
        b.put("Leg" + tag, H.fur(up, [[np.array(hip) * .35 + np.array(knee) * .65 + (0, math.sin(a) * .8, math.cos(a) * .8) for a in np.linspace(0, 2 * math.pi, 8)]], tuple(H.unit(np.array(knee) - hip) + (0, .2, -.3)), 1.0, 6, COAT, "lock", 6, thick=.42), studs=False)
        k, w = np.array(knee), np.array(hock)
        b.put("Shin" + tag, G.strap(low, k * .50 + w * .50, k - w, .30, G.GOLD, None, .12, 10), studs=False)

    # ---- arms: the R fist stands in the ground, the L hand is flung out
    block, fingers = fist((-2.0, -2.15, 1.18), (.10, -.28, -1), (.15, .95, -.25), -1, 1.12)
    arm(b, -1, "R", (-1.42, -.75, 4.10), (-2.30, -1.10, 2.55), (-2.0, -2.15, 1.18), block, 11)
    b.solid("ForeR", fingers, skin_)
    flesh, claws = _brute.hand((3.65, -.95, 2.95), (.62, -.62, -.12), (.10, -.30, -1), 1, 1.02, 4, .50, 1.05)
    arm(b, 1, "L", (1.42, -.75, 4.10), (2.75, .05, 3.75), (3.65, -.95, 2.95), flesh, 12)
    b.solid("ForeL", claws, lambda c, n: mix(NAVY, GOLDEN, .5 + .5 * n[:, 2]))
    for s, tag in ((1, "L"), (-1, "R")):
        g, gem = G.split(G.place(G.pauldron(.92, G.GOLD, ROYAL, 3, gem=LIGHT, light=LIGHT), (1.80 * s, -.90, 4.62), (s * .85, -.32, .62)), LIGHT)
        b.put("Arm" + tag, g, studs=False)
        b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", None, (1.42 * s, -.75, 4.10), LIGHT)
        b.put("Arm" + tag + "Glow", gem, studs=False)

    # ---- head: a blue ape's face, heavy brow, gold circlet
    f = E.Frame((0, -1.68, 5.00), 1.42, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .25, -.1))))
    skull = hull([(.40, .50, .56), (.42, -.26, .66), (.62, .10, .20), (.60, -.38, .16), (.46, .5, -.30), (.52, -.42, -.26)], True)
    muzzle = hull([(.20, -.44, .22), (.20, -.92, .06), (.38, -.84, -.02), (.46, -.90, -.18), (.42, -.84, -.34), (.14, -1.04, -.02), (.18, -1.06, -.18), (.16, -1.0, -.32), (.54, -.40, -.30), (.46, -.44, .08)], True)
    nose = hull([(.07, -.46, .44), (.09, -.84, .16), (.24, -.92, .06), (.22, -.96, -.06), (.10, -1.02, -.02), (.16, -.50, .20)], True)
    brow = hull([(.04, -.60, .44), (.08, -.76, .34), (.46, -.70, .44), (.74, -.26, .54), (.68, -.36, .28), (.14, -.66, .24), (.34, -.10, .64)])
    cheek = hull([(.40, -.66, .06), (.66, -.30, .14), (.72, .05, -.12), (.62, -.38, -.40), (.42, -.58, -.26)])
    head = F.skin(f(skull, muzzle, nose, *both(brow, cheek)), 400, .038, 1, True).paint(skin_)
    E.maw(head, f, (0, 0, -1), (150, 34, 60), .6, -.42, -.15)
    for i in range(3):                                      # stripes of the sun down both cheeks
        head.mark(F.stroke(f.at((.5, -.6, -.02)), f.to((-.75, .62, 0)), [(-.26 + .17 * i, .12), (-.20 + .19 * i, -.10), (-.22 + .21 * i, -.34)], (.03, .085, .02), size=f.k, deep=.8), GOLDEN)
    E.eyes(b, head, f, (.38, -.66, .27), (-.34, .93, -.12), (16, 18, 54), LIGHT, BLUE, .92, deep=.6)
    b.put("Head", head)
    b.solid("Head", f(*both(hull([(.05, -1.0, .05), (.17, -.95, .06), (.07, -1.04, -.04), (.17, -.99, -.05), (.10, -.90, .02)]))), NAVY)
    crest_, gem = G.split(G.place(G.brow(.60 * f.k, G.GOLD, ROYAL, light=LIGHT), f.at((0, -.56, .62)), f.to((0, -.86, .50)), f.to((0, .50, .86))), LIGHT)
    b.put("Head", crest_, studs=False)
    b.put("HeadGlow", gem, studs=False)
    b.part("HeadFace", "Head", "face")
    IVORY = (255, 250, 232)
    b.solid("HeadFace", f(*both(horn([(.31, -.90, -.24), (.35, -1.0, -.50), (.31, -.94, -.80)], .095, 5, 3, up=(0, 1, 0), full=.45), hull([(x, y, z) for x, y in ((.02, -1.03), (.18, -1.0), (.02, -.92), (.18, -.90)) for z in (-.26, -.42)])), *E.row((.38, -.76, -.30), (.50, -.44, -.30), 3, (.17, .12), .065)), IVORY)
    hinge = (0, -.18, -.28)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(hinge)))
    J = f.open(hinge, 30)
    jaw = F.skin(J(hull([(.54, -.06, -.26), (.48, -.14, -.56), (.42, -.82, -.32), (.36, -.86, -.56), (.14, -.98, -.34), (.14, -.94, -.62), (.34, -.50, -.66)], True)), 120, .042, 1, True).paint(skin_)
    E.maw(jaw, f, E.tongue_way(30), (150, 34, 60), .7, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.27, -.86, -.36), (.29, -.92, -.12), (.27, -.86, .06)], .08, 5, 3, up=(0, 1, 0), full=.45), hull([(x, y, z) for x, y in ((.02, -.95), (.16, -.93), (.02, -.86), (.16, -.84)) for z in (-.36, -.20)])), *E.row((.36, -.70, -.32), (.46, -.36, -.30), 3, (.14, .10), .06, 1)), IVORY)
    b.solid("JawFace", J(loft([(0, -.20, -.28), (0, -.56, -.22), (0, -.80, -.30)], [(.24, .06), (.22, .07), (.10, .03)], 6)), (255, 120, 130))
    pt = lambda *q: tuple(J((np.array([q], float), []))[0][0][0])                                              # noqa: E731
    beard = H.row(jaw, [pt(.40, -.50, -.60), pt(.24, -.80, -.62), pt(.05, -.92, -.60)], (0, -.10, -1), 3, 1.15, RAYS[0], "lock", 9, True, drop=1.4, thick=.5, sizes=(.6, .8, 1.0))[0]
    b.put("Jaw", beard, studs=False)

    # ---- the mane: a corona of long locks round the face, blown back from the landing
    b.part("Mane", "Head", "part", "ruffle", tuple(f.at((0, .2, .1))))
    m = lambda y, z: tuple(f.at((0, y, z)))                                                                    # noqa: E731
    core = H.volume([m(-.16, .12), m(.10, .12), m(.60, .10), m(1.05, .0), m(1.35, -.1)], [(1.00, 1.04, .96), (1.30, 1.34, 1.24), (1.30, 1.34, 1.24), (.96, .98, .90), (.4, .4, .4)], (170, 70, 24))
    hair, _ = H.mane(core, [(m(.0, .12), 15, 2.1, RAYS[0]), (m(.45, .10), 13, 2.0, RAYS[1]), (m(1.0, .02), 6, 1.6, RAYS[1])], RAYS[0], "lock", fall=-.10, part=.25, seed=6, thick=.52, strands=0, curl=.16, cling=.45)
    ln = [f.at(q) for q in ((.08, -.36, .86), (.50, -.30, .80), (.80, -.20, .42), (.86, -.18, .0), (.70, -.20, -.42))]
    frame, _ = H.face(core + head, ln, 6, 1.35, RAYS[0], out=1.6, back=.30, seed=2, strands=0)
    b.put("Mane", hair, frame, studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # ears with gold rings stand out of the mane
        e = hull([(.62, -.10, .22), (.60, -.02, -.12), (1.04, -.10, .30), (1.14, -.06, .06), (.98, -.04, -.18), (.70, .14, .08)])
        i = hull([(.72, -.12, .14), (.72, -.10, -.04), (.98, -.16, .20), (1.04, -.13, .05), (.94, -.12, -.09), (.8, .0, .05)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.6 * s, 0, .05))))
        b.put("Ear" + tag, F.bare(f(e if s > 0 else F.flip(e))).paint(skin_), F.bare(f(i if s > 0 else F.flip(i))).paint(lambda c, n: np.tile(np.array(PALE, float), (len(c), 1))))
        b.put("Ear" + tag, G.place(G.earring(.42, G.GOLD, LIGHT), f.at((1.02 * s, -.10, -.12)), (0, -1, 0)), studs=False)
    # the disc of the sun behind it: gold rim, light, long and short rays
    b.part("Halo", "Body", "part", "float", tuple(f.at((0, 1.2, .3))))
    b.part("HaloGlow", "Halo", "glow", glow=LIGHT)
    c, look = f.at((0, 1.25, .45)), np.array((0, -1, .16))
    hoop, _ = G.split(G.place(G.halo(1.95, G.GOLD, 0, None, .10), c, look), LIGHT)
    b.put("Halo", hoop, studs=False)
    look = H.unit(look)
    zz = H.unit(np.array((0, 0, 1)) - look * look[2])
    rays = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        d = np.array((1.0, 0, 0)) * math.sin(a) + zz * math.cos(a)
        t = np.cross(look, d)
        long, w = ((1.35, .24) if i % 4 == 0 else (.62, .15) if i % 2 else (.95, .20))
        o = c + d * 2.28
        rays.append(hull([o + d * long, o + t * w + d * .16, o - t * w + d * .16, o - d * .02, o + d * .22 + look * .10, o + d * .22 - look * .10]))
    b.solid("HaloGlow", rays, LIGHT)
    b.solid("Halo", [F.loft([c - look * .05, c + look * .03], [1.84, 1.84], 8, (0, 0, 1))], lambda q, n: mix((20, 28, 84), (44, 74, 184), np.linalg.norm(q - c, axis=1) / 1.8))
    for i in range(16):                                     # a night-blue field with the rays of the day in it
        a = 2 * math.pi * (i + .5) / 16
        d = np.array((1.0, 0, 0)) * math.sin(a) + zz * math.cos(a)
        t, o, w = np.cross(look, d), c + look * .03, (.17 if i % 2 else .11)
        b.solid("HaloGlow", [hull([o + d * 1.0 + t * w, o + d * 1.0 - t * w, o + d * (1.72 if i % 2 else 1.48), o + d * 1.12 + look * .08])], LIGHT)

    # ---- the tail holds the staff high
    b.part("Tail", "Body", "part", "swish", (0, 1.75, 2.15))
    path = curve([(0, 1.7, 2.1), (.10, 2.9, 1.75), (.9, 3.7, 2.3), (1.45, 3.55, 3.8), (1.05, 3.05, 5.2), (1.15, 2.75, 6.3)], 14)
    tail = F.skin([loft(path, [(q, q) for q in np.linspace(.42, .24, 15)], 7, (1, 0, .1))], 200, .05).paint(hide)
    b.put("Tail", tail)
    way = H.unit((-1.0, -.10, .62))
    mid = np.array((1.05, 2.72, 6.62))
    side, up = H.unit(np.cross(way, (0, 1, 0))), None
    up = np.cross(side, way)
    coil = [mid + way * (-.55 + .11 * i) + (side * math.cos(a) + up * math.sin(a)) * .36 for i, a in enumerate(np.linspace(-1.2, 2 * math.pi * 1.6, 12))]
    b.put("Tail", F.skin([loft([path[-1], *coil], [.24, *np.linspace(.23, .12, 12)], 6, way)], 170, .045, 1).paint(hide))
    b.put("Tail", H.tail([coil[-1], coil[-1] + (.15, -.1, .5), coil[-1] + (.6, -.1, 1.0), coil[-1] + (1.0, .1, 1.7)], .34, COAT, "brush", rows=(), count=5)[0], studs=False)
    b.part("Staff", "Tail", "part", "sway", tuple(mid))
    b.part("StaffGlow", "Staff", "glow", glow=LIGHT)
    a, z = mid - way * 2.9, mid + way * 4.3
    ln_ = np.linalg.norm(z - a)
    pt = lambda t: a + way * ln_ * t                                                                           # noqa: E731
    b.put("Staff", F.bare([loft([pt(.18), pt(.82)], [.15, .15], 5, up)]).paint(lambda c, n: mix((150, 26, 40), (236, 70, 60), .5 + .5 * n[:, 2])), studs=False)
    gold = lambda c, n: mix((206, 124, 26), (255, 232, 130), .45 + .55 * n[:, 2])                              # noqa: E731
    for e, k in ((0, 1), (1, -1)):                          # heavy gold ends in steps, light in their grooves
        q = lambda t, e=e, k=k: pt(e + k * t)                                                                  # noqa: E731
        b.solid("Staff", [loft([q(-.03), q(.05)], [.33, .33], 6, up), loft([q(.08), q(.15)], [.29, .29], 6, up), loft([q(.18), q(.205)], [.27, .27], 6, up)], gold)
        b.solid("StaffGlow", [loft([q(.045), q(.085)], [.25, .25], 6, up), loft([q(.145), q(.185)], [.22, .22], 6, up)], LIGHT)
    b.part("Suns", "Body", "glow", "orbit", (0, .2, 4.2), LIGHT)      # three little suns that circle it
    b.solid("Suns", [F.gem((math.sin(a_) * r, .2 + math.cos(a_) * r, h), (math.sin(a_), math.cos(a_), .2), 8, q, q * .55, q * .4) for a_, r, h, q in ((.9, 3.9, 5.6, .30), (3.1, 4.0, 2.6, .24), (5.0, 3.9, 4.4, .20))], LIGHT)

    b.spot("Mouth", f.at((0, -1.0, -.45)), "Jaw")
    b.spot("FistR", (-1.95, -2.4, .05), "ForeR")
    b.spot("Staff", z, "Staff")
    b.spot("StaffLow", a, "Staff")
    b.spot("Halo", c, "Halo")
    return b
