"""CloudPuppy (Rare): a cloud mastiff. A storm-blue war dog as broad as it is long, one paw forward, with a mane and a tail of real block clouds
in which small bolts of lightning burn.
MOVE: 2.5 s. 0 to .5 it lifts the front paw (LegFL) with its head low; .64 the paw slams down; .82 to 1.8 it throws the head up and howls, jaw wide,
the mane (Mane) shaking; 2.5 rest.
EFFECT: the slam sends a small ring from Paw; the howl rolls dark blue clouds with short bolts out of ManeL, ManeR and ManeTop, and one ring of sound from
Mouth. The mane floats and the bell (Bell) swings by itself; the slam makes it ring."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, gem, horn, hull, mix, loft, window
from beasts import _face
from beasts._blocks import block, tone
from beasts._bolt import fork
from beasts._hair import Comb
from beasts._trim import band, bell, thorn

BLUE, TOP, DEEP = (104, 152, 232), (150, 196, 255), (44, 70, 146)
MASK, WHITE, SKY = (58, 42, 58), (255, 255, 255), (150, 192, 244)
DROP = [(0, .50), (.17, .02), (.14, -.18), (0, -.30), (-.14, -.18), (-.17, .02)]
LIGHT, BONE, MOUTH, GOLD = (110, 226, 255), (255, 248, 232), (168, 44, 78), (255, 190, 54)


def coat(c, n):
    return mix(mix(BLUE, TOP, np.clip(n[:, 2] * 1.1 - .1, 0, 1)), DEEP, np.clip(-n[:, 2] + .05, 0, 1) * .75)


def drop(skin, at, q):
    """a drop of rain that lies on the skin next to `at` (20 triangles)"""
    p, n = Comb(skin).near(at)
    y = np.cross((0, 0, 1.0), n)
    y /= np.linalg.norm(y)
    z = np.cross(n, y)
    return hull([p + (y * a + z * c) * q * k + n * h for a, c in DROP for k, h in ((1, -.06), (.8, .035))])


def leg(b, tag, hip, knee, hock, foot, r):
    drops = []
    up, low, claws = F.limb(hip, knee, hock, foot, r, (90, 130), w=1.24, l=1.30, h=.56, toes=3, claw=1.05)
    up.paint(coat)
    if tag[0] == "H":                                       # drops of rain
        for y, z, q in ((-.10, .16, .92), (.30, -.10, .66), (-.02, -.44, .48)):
            drops.append((up, np.array(hip) * .6 + np.array(knee) * .4 + (np.sign(hip[0]), y, z), q))
    low.paint(coat).mark(F.below(.62), MASK, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Leg" + tag, [drop(*d) for d in drops], WHITE)
    b.solid("Shin" + tag, claws, BONE)
    if tag[0] == "F":                                       # cuffs of an old chain
        k, w = np.array(knee), np.array(hock)
        b.solid("Shin" + tag, [band(k * .30 + w * .70, w - k, r[2] * 1.10, .30, .07, 7)], MASK)
        b.solid("Shin" + tag, [band(k * .30 + w * .70 + (w - k) * e, w - k, r[2] * 1.16, .07, .05, 7) for e in (-.12, .12)], GOLD)


def build():
    b = F.Beast("CloudPuppy", "Rare", 7.2, 6.0)

    # ---- body: a barrel of a chest, a narrow waist
    b.part("Body", None, "part", "breathe", (0, .1, 2.75))
    body = F.skin([
        loft([(0, -2.0, 3.0), (0, -1.5, 2.90), (0, -.7, 2.82), (0, .3, 2.85), (0, 1.1, 2.86), (0, 1.7, 2.80), (0, 2.1, 2.76)],
             [(.90, .80, .90), (1.24, .96, 1.20), (1.28, .92, 1.20), (.98, .74, .84), (.84, .66, .62), (.96, .74, .74), (.64, .56, .54)], 8, square=.84),
        *both(blob((.62, 1.5, 2.88), (.46, .74, .62)))], 220, .06, 2, True).paint(coat)
    for y, z, q in ((.42, 2.86, .80), (.84, 3.10, .56), (1.22, 2.90, .66)):                 # rain on its flank
        b.solid("Body", both(drop(body, (1.4, y, z), q)), WHITE)
    b.put("Body", body)

    front, hind = ((.64, .78), .52, .43), ((.58, .84), .48, .33)
    leg(b, "FL", (1.02, -1.35, 2.65), (1.18, -1.30, 1.60), (1.20, -1.98, .80), (1.22, -2.40), front)
    leg(b, "FR", (-1.02, -1.35, 2.65), (-1.18, -.92, 1.56), (-1.20, -1.06, .76), (-1.22, -1.30), front)
    leg(b, "HL", (.78, 1.45, 2.6), (1.02, 1.02, 1.60), (1.0, 1.96, .94), (1.02, 1.76), hind)
    leg(b, "HR", (-.78, 1.45, 2.6), (-1.02, .84, 1.60), (-1.0, 1.60, .92), (-1.02, 1.36), hind)

    # ---- head: a block, short and wide, the lower jaw pushed forward
    f = _face.Face(b, (0, -2.62, 3.62), 1.38, LIGHT, 8, "Body", (0, -.34, -.24), 19)
    h = f.h
    skull = hull([(.48, .45, .56), (.50, -.36, .62), (.76, .0, .22), (.72, -.50, .04), (.58, .40, -.36), (.54, -.55, -.24)], True)
    muzzle = hull([(.36, -.40, .40), (.30, -1.02, .30), (.40, -1.12, .10), (.46, -1.02, -.08), (.42, -1.04, -.22), (.30, -1.14, -.18), (.56, -.5, -.20)], True)
    ridge = hull([(.18, -.32, .72), (.14, -.96, .38), (.24, -.92, .22), (.32, -.36, .44)], True)
    brow = hull([(.10, -.64, .46), (.18, -.90, .42), (.70, -.62, .56), (.88, -.18, .74), (.78, -.46, .38), (.16, -.82, .28), (.44, -.14, .68)])
    lip = hull([(.44, -.52, .02), (.56, -.70, -.02), (.50, -1.06, -.02), (.40, -1.12, -.20), (.50, -.98, -.44), (.60, -.66, -.42), (.52, -.44, -.24), (.38, -.8, -.2)])
    cheek = hull([(.52, -.74, .04), (.88, -.30, .12), (.92, .02, -.18), (.74, -.42, -.40), (.44, -.4, -.12)])
    head = f.skull([skull, muzzle, ridge, *both(brow, cheek, lip)], 280, coat, MOUTH)
    way = F.turn((8, 0, 0)) @ np.array((0, 1.0, 0))
    head.mark([[(f.at((0, -.70, 0)), way), (f.at((0, 0, .52)), np.array((0, 0, 1.0)))]], MASK, **F.ROUND)
    head.mark([window(f.at((0, -.78, -.2)), F.turn((8, 0, 0)) @ np.array((0, 0, 1.0)), [(-.38, .44), (.38, .44), (.40, -.40), (-.40, -.40)], (0, 1, 0), .32)], MOUTH, False, least=.75)
    f.eyes(head, (.46, -.74, .22), (-.46, .86, -.16), [(-.38, -.12), (-.24, .13), (.34, .26), (.42, .02), (.05, -.24)], [(-.26, -.08), (-.16, .06), (.26, .17), (.29, .03), (.02, -.12)], (14, 14, 40), DEEP)
    b.put("Head", head)
    b.solid("Head", h(hull([(x * .19, -1.10, .30) for x in (-1, 1)] + [(x * .20, -1.22, .20) for x in (-1, 1)] + [(x * .09, -1.20, .02) for x in (-1, 1)] + [(0, -1.0, .1)])), (24, 18, 34))
    b.solid("HeadFace", h(*both(horn([(.34, -1.02, -.14), (.36, -1.10, -.34), (.34, -1.04, -.54)], .085, 5, 3, up=(0, 1, 0), full=.45)), *_face.row((.08, -1.12, -.16), (.22, -1.10, -.16), 2, .05, .14)), BONE)
    f.jaw([hull([(.54, -.18, -.22), (.52, -.28, -.62), (.40, -1.20, -.26), (.36, -1.28, -.42), (.28, -1.14, -.70), (.60, -.55, -.30)], True)], 90, coat, MOUTH)
    b.solid("JawFace", f.j(*both(horn([(.31, -1.20, -.28), (.36, -1.28, .0), (.33, -1.20, .30)], .11, 5, 4, up=(0, 1, 0), full=.5)), *_face.row((.08, -1.22, -.28), (.20, -1.21, -.28), 2, .055, -.15), *_face.row((.46, -.62, -.28), (.40, -.98, -.28), 3, .06, -.16)), BONE)
    b.solid("Head", h(hull([(x * .40, y, z) for x in (-1, 1) for y, z in ((-.46, -.16), (-.98, -.12), (-.46, .0), (-.98, .0))])), MOUTH)       # the roof of the mouth
    b.solid("JawFace", f.j(loft([(0, -.30, -.24), (0, -.70, -.16), (0, -1.02, -.16), (0, -1.16, -.22)], [(.40, .08), (.38, .09), (.28, .08), (.12, .04)], 6)), (232, 92, 122))
    for s, tag in ((1, "L"), (-1, "R")):                    # cropped ears, laid back
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "flop", tuple(f.at((.52 * s, .04, .52))))
        b.solid("Ear" + tag, h(m(hull([(.34, .02, .50), (.70, -.06, .36), (.46, .34, .44), (.72, .30, .40), (.52, .06, .92), (.92, .12, .80), (.86, .48, 1.10), (1.02, .46, .98), (.70, .44, .86)]))), MASK)
        b.solid("Ear" + tag, h(m(hull([(.44, -.06, .54), (.64, -.10, .46), (.60, .0, .86), (.82, .04, .78), (.84, .34, 1.00), (.62, .10, .66)]))), (196, 120, 140))

    # ---- the mane: a thundercloud of blocks round neck and shoulders
    cloud = tone(WHITE, SKY, 2.0, 4.6)
    b.part("Mane", "Body", "part", "float", (0, -1.4, 3.6))
    b.part("ManeGlow", "Mane", "glow", glow=LIGHT)
    mane = [((0, -1.52, 4.68), (.66, .56, .52)), ((0, -.62, 4.44), (.80, .70, .56)), ((0, .22, 3.98), (.54, .52, .40)), ((.16, -1.10, 5.10), (.40, .38, .34))]
    side = [((.78, -1.72, 4.42), (.54, .50, .50)), ((1.10, -.96, 4.08), (.62, .68, .60)), ((1.22, -1.86, 3.68), (.54, .54, .60)), ((1.46, -1.02, 3.30), (.48, .62, .58)), ((.78, -.06, 3.98), (.54, .56, .46)),
            ((1.14, -1.96, 2.88), (.52, .46, .54)), ((.62, -2.18, 2.40), (.54, .46, .50)), ((1.62, -1.62, 3.98), (.30, .32, .30)), ((1.52, -.36, 3.86), (.30, .34, .28))]
    for i, (at, size) in enumerate(mane + side + [((0, -2.24, 2.12), (.48, .40, .46))]):
        turn_ = (0, 0, 0) if at[0] == 0 else (6 * (i % 3 - 1), -9 * (i % 2), 14 * (i % 3 - 1))
        q = block(at, size, turn_, .52)
        b.put("Mane", F.bare([q] if at[0] < .5 else both(q)).paint(cloud), studs=False)
    forks = [*fork((1.56, -.92, 3.30), (1.72, -.66, 1.66), (1, 0, 0), .15, 4, 46, seed=1), *fork((1.36, -2.16, 3.06), (1.32, -2.36, 1.72), (.5, -1, 0), .11, 3, 40, seed=4), *fork((1.14, .10, 3.62), (1.10, .60, 2.30), (1, 0, 0), .11, 3, 44, seed=6)]
    b.solid("ManeGlow", both(*forks), LIGHT)

    # a thunder bell under its chin
    b.part("Bell", "Mane", "part", "wave", (0, -2.58, 2.44))
    b.part("BellGlow", "Bell", "glow", glow=LIGHT)
    cup, clapper = bell((0, -2.60, 2.40), .48, (-6, 0, 0))
    b.solid("Bell", cup, lambda c, n: mix((206, 112, 20), GOLD, .62 + .5 * n[:, 2] - .25 * n[:, 1]))
    b.solid("BellGlow", [*clapper, gem((0, -3.00, 2.06), (0, -1, .22), 4, .19, .055, .06)], LIGHT)

    # ---- tail: a cloud that towers up
    b.part("Tail", "Body", "part", "wag", (0, 1.95, 2.95))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    for at, size, turn_ in (((0, 2.12, 3.10), (.46, .44, .40), (12, 0, 0)), ((.06, 2.62, 3.50), (.58, .52, .48), (8, 0, 14)), ((-.08, 3.06, 4.06), (.64, .56, .54), (4, 0, -12)), ((.10, 3.16, 4.74), (.56, .52, .50), (0, 0, 16)),
                             ((-.02, 2.96, 5.34), (.42, .40, .40), (-8, 0, -14)), ((.56, 3.10, 4.44), (.30, .30, .28), (0, 8, 20)), ((-.52, 3.02, 4.70), (.30, .30, .28), (0, 0, 24))):
        b.put("Tail", F.bare([block(at, size, turn_, .52)]).paint(tone(WHITE, SKY, 3.0, 5.6)), studs=False)
    b.solid("TailGlow", [*fork((.44, 3.24, 3.86), (.62, 3.44, 2.60), (.6, 1, 0), .12, 3, 44, seed=3), *fork((-.52, 3.34, 4.36), (-.80, 3.50, 3.30), (-.6, 1, 0), .10, 3, 42, seed=8)], LIGHT)

    b.spot("Mouth", f.at((0, -1.2, -.35)), "Jaw")
    b.spot("ManeL", (1.4, -1.2, 3.9), "Mane")
    b.spot("ManeR", (-1.4, -1.2, 3.9), "Mane")
    b.spot("ManeTop", (0, -1.0, 4.9), "Mane")
    b.spot("Paw", (1.22, -2.9, .1), "ShinFL")
    return b
