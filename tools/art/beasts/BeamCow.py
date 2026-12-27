"""BeamCow (Eternal): the bull of the saucers, half beast, half machine. White hide with night-blue patches in front, steel and discs of light behind, a ring
of beams round its neck with a golden bell, horns wider than it is long. Two small saucers fly round it.
MOVE: 2.5 s. It scrapes the ground twice with LegFR (.0 to .5) and lowers its head, the ring (Ring) runs down to its chest and up again and pulls the
whole bull half its height off the ground (.6 to 1.0); it hangs with legs loose, the two saucers (Crown, Star) circle four times as fast (1.0 to 1.7),
then it falls, lands on all four, throws its head up (1.75 to 2.1) and snorts from both nostrils.
EFFECT: green (90, 255, 150): a cone of light from Ring to the ground, 5 studs wide, with flat rings that rise in it one after the other; blocks of the
ground float up in it and drop at the landing; a square shock wave from Ground; two short jets of light from NoseL and NoseR."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, hull, loft, mix, window
from beasts import _gear as G
from beasts import _hair as H
from beasts import _mech as M
from beasts import _s8_hoof as O
from beasts import _s9_cyber as C
from beasts._eye import eyes
from beasts._face import Face, row

LIGHT = (90, 255, 150)
A = np.array
NAVY, DEEP = (44, 42, 88), (22, 20, 50)
hide = C.tone((255, 255, 255), (238, 238, 250), (150, 150, 196), .03)
dusk = C.tone((92, 88, 164), (54, 50, 106), DEEP)
WHITE, STEEL, DARK, BLUE = M.metal((250, 252, 255), (150, 156, 200)), M.metal((206, 214, 238), (104, 112, 156)), M.metal((66, 64, 108), (20, 18, 42)), M.metal((74, 72, 150), (26, 24, 66))
GOLD = M.metal((255, 226, 122), (186, 112, 34))
HAIR = [(0, DEEP), (.5, (58, 54, 122)), (1, (112, 108, 206))]
FIELD = [(0, (24, 22, 56)), (.5, (50, 48, 110)), (1, (92, 90, 180))]
HORN = [(0, (40, 34, 66)), (.40, (150, 132, 150)), (.75, (236, 224, 214)), (1, (255, 252, 244))]
METAL = [(0, (60, 64, 104)), (.5, (150, 160, 200)), (1, (246, 250, 255))]


def dirt(c, n):
    """white hide that turns night blue towards the hooves"""
    return mix(NAVY, hide(c, n), np.clip((c[:, 2] - 1.15) / .16, 0, 1))


def front(b, tag, hip, knee, hock, foot):
    up, low, hooves = O.limb(hip, knee, hock, foot, ((.64, .88), .46, .35), (200, 200), w=.86, l=1.14, h=.52)
    s = 1 if hip[0] > 0 else -1
    up.paint(hide).mark([window((0, 0, 0), (-s, 0, 0), [(q * (1 if s > 0 else -1), z) for q, z in pts]) for pts in ([(hip[1] - .1, 2.75), (hip[1] + .7, 2.95), (hip[1] + .75, 2.1), (hip[1] + .15, 2.0)],)], NAVY, False)
    b.leg(tag, hip, knee, up, low.paint(dirt))
    b.part("Glow" + tag, "Shin" + tag, "glow", glow=LIGHT)
    b.solid("Shin" + tag, hooves, DARK)
    h, k, c, f = (A((*p, 0)[:3], float) for p in (hip, knee, hock, foot))
    ankle = f + (0, .12, .74)
    e = (c - ankle) / np.linalg.norm(c - ankle)
    b.solid("Shin" + tag, [M.hoop(ankle - e * .02, e, .43, .08, .10, 8, 22.5, bevel=1)], GOLD)
    b.solid("Glow" + tag, [M.hoop(ankle + e * .15, e, .42, .05, .05, 8, 22.5, bevel=1)], LIGHT)
    look = A((s, -.42, .10))
    C.wear(b, "Leg" + tag, G.place(G.pauldron(.84, G.GOLD, FIELD, 2, light=LIGHT, gem=LIGHT), h + (s * .44, -.10, .34), look, (0, .1, 1)), LIGHT)
    d = (k - c) / np.linalg.norm(k - c)
    n = A((0, -1.0, 0)) + d * d[1]
    C.wear(b, "Shin" + tag, G.place(G.greave(.62, G.GOLD, FIELD), k * .42 + c * .58 + n / np.linalg.norm(n) * .34, n, d), LIGHT)


def hind(b, tag, hip, knee, hock, foot):
    """a machine's leg: a disc of light for a hip, pistons behind the bones, shells of white steel"""
    h, k, c = (A(p, float) for p in (hip, knee, hock))
    s = 1 if h[0] > 0 else -1
    f, up, x = A((*foot, 0.0)), (0, -1, 0), A((s, 0, 0))
    ankle = f + (0, .16, .66)
    b.part("Leg" + tag, "Body", "part", "leg", hip)
    b.part("Shin" + tag, "Leg" + tag, "part", "shin", knee)
    b.part("Leg" + tag + "Lamp", "Leg" + tag, "glow", glow=LIGHT)
    b.part("Glow" + tag, "Shin" + tag, "glow", glow=LIGHT)
    b.solid("Leg" + tag, [M.drum(h + x * .10, x, .90, .36, 12), loft([h, k], [.34, .30], 6, up), M.drum(k, x, .38, .46), C.rod(h + (0, .66, -.30), k + (0, .30, .16), .11), C.rod(h + (0, .66, -.30) + (k - h) * .45 + (0, -.16, .2), k + (0, .30, .16), .17)], DARK)
    b.put("Leg" + tag, F.bare([loft([h * .84 + k * .16 + x * .04, h * .60 + k * .40 + x * .05, h * .30 + k * .70, h * .14 + k * .86], [(.46, .92), (.58, .94), (.50, .64), (.36, .42)], 8, up, square=.85)]).paint(WHITE), studs=False)
    b.solid("Leg" + tag, [M.hoop(h + x * .48, x, .74, .10, .10, 12, bevel=1), C.lamp(h + x * .56, x, .33, .10, 8)], GOLD)
    b.solid("Leg" + tag, [M.plate(h + x * .50 + A((0, np.cos(a), np.sin(a))) * .52, x, (0, np.cos(a), np.sin(a)), [(-.10, .11), (.10, .11), (.06, -.11), (-.06, -.11)], .06, .8) for a in np.radians(np.arange(4) * 90 + 45)], STEEL)
    b.solid("Leg" + tag + "Lamp", [M.hoop(h + x * .46, x, .54, .10, .05, 12, bevel=1), M.bolt(h + x * .66, x, .15)], LIGHT)
    m = h * .42 + k * .58
    b.solid("Leg" + tag + "Lamp", [M.plate(m + x * .49 + (0, .02, 0), x, h - k, [(-.06, .34), (.06, .34), (.06, -.30), (-.06, -.30)], .06, .8)], LIGHT)
    b.solid("Shin" + tag, [M.drum(k, x, .33, .50), loft([k, c], [.27, .23], 6, up), M.drum(c, x, .30, .36), loft([c, ankle, f + (0, .08, .40)], [.24, .22, .30], 6, up), C.rod(k + (0, .34, -.10), c + (0, .26, .12), .09)], DARK)
    b.put("Shin" + tag, F.bare([loft([k * .80 + c * .20, k * .58 + c * .42, k * .16 + c * .84], [(.36, .42), (.46, .54), (.32, .34)], 8, up, square=.85), loft([c * .74 + ankle * .26, c * .5 + ankle * .5, c * .08 + ankle * .92], [(.28, .28), (.36, .36), (.32, .32)], 8, up, square=.85)]).paint(WHITE), studs=False)
    b.solid("Shin" + tag, O.hoof(f[0], f[1], .84, 1.10, .50), BLUE)
    b.solid("Shin" + tag, [M.hoop(ankle - (0, 0, .06), (0, 0, 1), .41, .08, .09, 8, 22.5, bevel=1), C.lamp(k + x * .52, x, .23, .06, 8), C.lamp(c + x * .38, x, .19, .06, 8)], GOLD)
    b.solid("Glow" + tag, [M.hoop(ankle + (0, 0, .10), (0, 0, 1), .40, .05, .05, 8, 22.5, bevel=1)], LIGHT)


def saucer(b, name, at, k):
    """a small saucer on patrol"""
    b.part(name, "Body", "part", "orbit", (0, 1.4, at[2]))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    p = A(at, float)
    b.solid(name, [loft([p + (0, 0, z * k) for z in (-.16, -.08, .02, .12, .20)], [r * k for r in (.26, .52, .66, .54, .34)], 10, (0, 1, 0))], STEEL)
    b.solid(name, [M.hoop(p, (0, 0, 1), .64 * k, .06 * k, .05 * k, 10, bevel=1)], BLUE)
    b.solid(name + "Glow", [loft([p + (0, 0, z * k) for z in (.16, .30, .44, .52)], [r * k for r in (.32, .30, .20, .06)], 8, (0, 1, 0)), loft([p + (0, 0, z * k) for z in (-.12, -.22, -.26)], [r * k for r in (.24, .20, .08)], 8, (0, 1, 0))]
            + [C.lamp(p + A((np.cos(a), np.sin(a), 0)) * .70 * k, (np.cos(a), np.sin(a), 0), .08 * k) for a in np.radians(np.arange(6) * 60)], LIGHT)


def build():
    b = F.Beast("BeamCow", "Eternal", 8.0, 10.5)
    b.part("Body", None, "part", "breathe", (0, .2, 3.3))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- the beast in front: a hump like a hill, a deep chest, patches
    body = F.skin([
        loft([(0, -2.35, 3.55), (0, -1.75, 3.58), (0, -1.05, 3.62), (0, -.3, 3.42), (0, .45, 3.26), (0, .95, 3.18)],
             [(.86, .84, .92), (1.22, 1.16, 1.24), (1.36, 1.24, 1.26), (1.20, 1.02, 1.08), (1.02, .88, .94), (.84, .72, .78)], 8, square=.9),
        *both(blob((.62, -1.30, 4.36), (.52, .86, .48), (12, 0, 0)), blob((.52, -2.05, 3.10), (.52, .52, .62))),
        loft([(0, -1.6, 3.9), (0, -2.4, 4.06), (0, -3.1, 3.98)], [1.02, .92, .80], 8)], 280, .055, 1, True).paint(hide)
    side = (-1, 0, 0)
    for pts, two in (([(-1.75, 4.9), (-.75, 5.2), (-.30, 4.55), (-.55, 3.95), (-1.25, 3.80), (-1.80, 4.25)], True), ([(-.35, 3.5), (.10, 3.75), (.62, 3.3), (.40, 2.6), (-.25, 2.55)], True), ([(-2.75, 3.75), (-2.15, 3.6), (-2.05, 2.95), (-2.5, 2.7)], False)):
        body.mark([window((0, 0, 0), side, pts)], NAVY, two, facing=(1, 0, 0) if False else None, least=-.05)
    b.put("Body", body)
    # ---- the machine behind: a frame, glowing core, shells that overlap down to the rump
    b.solid("Body", [loft([(0, .55, 3.30), (0, 1.3, 3.32), (0, 2.1, 3.30), (0, 2.80, 3.16)], [(1.00, .92), (1.02, .94), (.94, .86), (.56, .54)], 8)], DARK)
    b.solid("BodyGlow", [loft([(0, .95, 3.32), (0, 1.7, 3.32), (0, 2.3, 3.28)], [(1.08, 1.00), (1.08, 1.00), (.92, .84)], 8)], LIGHT)
    for y, w, z in ((.52, 1.20, 3.32), (.98, 1.27, 3.34), (1.42, 1.29, 3.34), (1.86, 1.22, 3.32), (2.30, 1.04, 3.26)):
        b.put("Body", F.bare([loft([(0, y - .18, z), (0, y - .10, z), (0, y + .14, z), (0, y + .20, z)], [(w * .90, w * .82), (w, w * .92), (w * .94, w * .86), (w * .84, w * .78)], 10)]).paint(WHITE if y != .98 else BLUE), studs=False)
    b.solid("Body", [M.hoop((0, .52, 3.32), (0, 1, 0), 1.17, .10, .09, 12)], GOLD)
    for y, k in ((.98, .80), (1.42, 1.0), (1.86, .74), (2.28, .52)):                # cooling plates along the spine
        b.solid("Body", [C.fin((x, y, 4.28), (x * 1.5, y + .34 * k, 4.28 + .92 * k), (0, 1, 0), .52 * k, .07, .6) for x in (-.22, .22)], BLUE)
        b.solid("BodyGlow", [C.fin((0, y, 4.28), (0, y + .30 * k, 4.28 + .70 * k), (0, 1, 0), .40 * k, .06, .6)], LIGHT)
    b.solid("Body", M.vent((0, 2.78, 3.42), (0, 1, .1), (0, 0, 1), .84, .70, 3), STEEL)

    front(b, "FL", (1.02, -1.52, 3.10), (1.26, -1.22, 2.02), (1.22, -1.56, 1.10), (1.24, -1.72))
    front(b, "FR", (-1.02, -1.52, 3.10), (-1.26, -2.02, 2.16), (-1.20, -2.72, 1.52), (-1.22, -2.70, .46))
    hind(b, "HL", (1.20, 1.72, 3.12), (1.36, 1.26, 1.90), (1.30, 2.16, 1.14), (1.32, 1.92))
    hind(b, "HR", (-1.20, 1.72, 3.12), (-1.36, 1.60, 1.88), (-1.30, 2.56, 1.16), (-1.32, 2.36))

    # ---- a war cloth with a golden seam where the beast ends and the machine begins
    C.wear(b, "Body", G.saddle(body, (0, -.22, 3.40), 1.10, .84, 84, FIELD[1][1], G.GOLD, HAIR, LIGHT, LIGHT, (120, 116, 220), tassels=False), LIGHT)
    b.put("Body", H.fur(body, [[(.95, -2.0, 4.1), (.55, -1.9, 4.6), (0, -1.9, 4.75), (-.55, -1.9, 4.6), (-.95, -2.0, 4.1)], [(.95, -2.4, 3.9), (.5, -2.3, 4.6), (0, -2.35, 4.8), (-.5, -2.3, 4.6), (-.95, -2.4, 3.9)]], (0, 1, -.1), 1.14, 4, HAIR), studs=False)

    # ---- the ring of beams round its neck, a bell under it
    c, ax = A((0, -2.36, 3.94)), A((0, -.94, .34))
    ax /= np.linalg.norm(ax)
    down, x = np.cross(ax, (1.0, 0, 0)), A((1.0, 0, 0))
    down = down if down[2] < 0 else -down
    b.part("Ring", "Body", "part", "float", tuple(c))
    b.part("RingGlow", "Ring", "glow", glow=LIGHT)
    r = 2.48                                                # wide enough for the chin when the head goes down
    b.put("Ring", F.bare([M.hoop(c, ax, r, .20, .20, 16)]).paint(WHITE), studs=False)
    b.solid("Ring", [M.hoop(c + ax * e, ax, r + .02, .13, .06, 16, bevel=1) for e in (-.22, .22)], GOLD)
    b.solid("RingGlow", [M.hoop(c, ax, r - .19, .07, .11, 16, bevel=1), M.hoop(c, ax, r + .19, .05, .06, 16, bevel=1)], LIGHT)
    for i in range(8):
        a = np.radians(45 * i + 22.5)
        d, t = x * np.sin(a) + down * np.cos(a), x * np.cos(a) - down * np.sin(a)
        b.solid("Ring", [hull([c + d * q + t * w + ax * e for q, w, e in ((r - .30, .10, .26), (r - .30, -.10, .26), (r - .30, .10, -.26), (r - .30, -.10, -.26), (r + .26, .26, .30), (r + .26, -.26, .30), (r + .26, .26, -.30), (r + .26, -.26, -.30), (r + .50, .10, .10), (r + .50, -.10, .10), (r + .50, 0, -.14))])], BLUE)
        b.solid("RingGlow", [C.lamp(c + d * (r + .06) + ax * .32, ax, .13)], LIGHT)
    p = c + down * (r + .20)
    b.put("Ring", G.place(G.bell(.72), p + (0, 0, .02), (0, -1, 0)), studs=False)
    b.solid("Ring", [M.hoop(p + (0, 0, -.02), (0, 1, 0), .17, .05, .06, 8, 22.5)], GOLD)

    # ---- the head: low, broad, a mask of steel over its left side
    f = Face(b, (0, -3.02, 3.96), 1.56, LIGHT, 15, gape=20)
    skull = hull([(.48, .45, .48), (.60, -.25, .58), (.72, .05, .18), (.68, -.46, .10), (.48, .40, -.42), (.52, -.42, -.40)], True)
    muzzle = hull([(.44, -.42, .38), (.30, -.94, .20), (.48, -1.06, .06), (.56, -.98, -.22), (.44, -1.18, -.16), (.32, -1.18, .10), (.52, -.5, -.30)], True)
    brow = hull([(.10, -.66, .46), (.14, -.98, .40), (.66, -.66, .56), (.90, -.10, .70), (.80, -.40, .36), (.14, -.90, .24), (.42, -.10, .68)])
    cheek = hull([(.48, -.72, .02), (.76, -.24, .10), (.74, .10, -.16), (.58, -.44, -.36), (.42, -.40, -.12)])
    head = f.skull([skull, muzzle, *both(brow, cheek)], 300, dusk, (150, 40, 90), .05)
    head.mark([window(f.at((0, -.7, .3)), (0, .80, -.60), [(-.10, .62), (.10, .62), (.26, -.10), (.12, -.62), (-.12, -.62), (-.26, -.10)], deep=.7)], (244, 244, 252), False)
    head.c = [A((112, 104, 160), float) if q.mean(0)[1] < f.at((0, -1.10, 0))[1] and F.normal(q)[1] < -.2 else k for q, k in zip(head.q, head.c)]
    eyes(f, head, (.44, -.72, .24), (-.46, .87, -.14), [(-.32, -.12), (-.22, .14), (.32, .28), (.40, .04), (.06, -.22)], [(-.21, -.08), (-.15, .04), (.23, .18), (.28, .05), (.03, -.11)], DEEP, NAVY)
    b.put("Head", head)
    for s, tag in ((1, "L"), (-1, "R")):
        b.solid("HeadGlow", f.h(C.side(s)(hull([(.14, -1.20, .06), (.32, -1.14, .10), (.38, -1.14, -.04), (.20, -1.23, -.10), (.2, -1.0, .0)]))), LIGHT)
        b.spot("Nose" + tag, f.at((.24 * s, -1.36, 0)), "Head")
    # the mask: a plate over the brow, one round the cheek, a round lens
    b.solid("Head", f.h(hull([(.08, -1.02, .46), (.12, -.62, .66), (.34, -.14, .80), (.88, .0, .82), (1.0, -.10, .70), (.78, -.62, .62), (.36, -1.00, .46), (.40, -.3, .5)]),
                        hull([(.56, -.90, .06), (.62, -.92, -.18), (.90, -.34, .18), (.94, .10, .06), (.84, .04, -.32), (.66, -.50, -.40), (.5, -.5, .1)])), WHITE)
    top = f.h(hull([(.08, -1.02, .46), (.12, -.62, .66), (.34, -.14, .80), (.88, .0, .82), (1.0, -.10, .70), (.78, -.62, .62), (.36, -1.00, .46), (.40, -.3, .5)]))[0]
    b.solid("Head", [((top[0] - top[0].mean(0)) * .70 + top[0].mean(0) + A((.10, -.12, .20)), top[1])], BLUE)
    e = f.at((.56, -.80, .25))
    out = A((.46, -.88, .05))
    out /= np.linalg.norm(out)
    b.solid("Head", [M.drum(e, out, .37, .18, 10), M.hoop(e + out * .15, out, .30, .07, .09, 10, bevel=1)], GOLD)
    b.solid("HeadGlow", [loft([e + out * .14, e + out * .24, e + out * .32], [.25, .21, .09], 10, (0, 0, 1))], LIGHT)
    b.solid("Head", [M.bolt(f.at(q), (.5, -.3, 1), .09) for q in ((.17, -.90, .55), (.90, -.14, .80))], GOLD)
    b.solid("Head", [M.hoop(f.at((0, -1.24, -.22)), (0, 1, .25), .25, .055, .055, 10)], GOLD)
    b.solid("HeadFace", f.h(*row((.10, -1.10, -.18), (.34, -1.06, -.20), 2, .08, .15), *row((.48, -.90, -.24), (.54, -.52, -.28), 3, .08, .20)), (252, 250, 240))
    f.jaw([hull([(.48, -.18, -.30), (.46, -.30, -.64), (.38, -1.00, -.30), (.36, -1.08, -.46), (.26, -.96, -.68), (.52, -.55, -.34)], True)], 130, dusk, (150, 40, 90))
    b.solid("JawFace", f.j(*row((.08, -1.02, -.32), (.24, -1.00, -.32), 2, .07, -.15), *row((.42, -.74, -.34), (.46, -.50, -.34), 2, .07, -.17)), (252, 250, 240))
    b.solid("Jaw", f.j(hull([(.02, -1.12, -.44), (.36, -1.02, -.42), (.56, -.60, -.44), (.52, -.36, -.66), (.28, -.92, -.76), (.02, -.98, -.76)])), WHITE)
    tusk = G.horn([tuple(f.j((A([q], float), []))[0][0][0]) for q in ((.38, -.92, -.38), (.62, -1.16, -.18), (.66, -1.12, .22))], .16, HORN, 0, keel=.5)
    b.put("JawFace", tusk, G.mirror(tusk), studs=False)
    # horns: bone on its right, steel with burning grooves on its left
    pts = [(.42, .02, .44), (1.10, .02, .66), (1.78, -.26, .84), (2.12, -.78, 1.36), (1.96, -1.16, 2.20)]
    path = [tuple(f.at(q)) for q in pts]
    C.wear(b, "Head", G.join([G.horn(path, .48, METAL, 5, keel=.35, socket=FIELD[1][1], light=LIGHT, upto=.62), G.cuffs(path, .48, (.70, .78), .05, light=LIGHT)]), LIGHT)
    b.put("Head", G.mirror(G.join([G.horn(path, .48, HORN, 5, keel=.35, socket=NAVY, upto=.62), G.cuffs(path, .48, (.70, .78), .05)])), studs=False)
    lock, _ = H.row(head, [f.at((x_, .06, .60)) for x_ in (-.34, 0, .34)], (0, -1, -.25), 4, 1.15, HAIR)
    b.put("Head", lock, studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.60 * s, .16, .22))))
        m = C.side(s)
        b.put("Ear" + tag, F.bare(f.h(m(hull([(.52, -.12, .26), (.52, .12, .20), (.52, .0, .06), (1.02, -.08, .20), (1.00, .10, .06), (1.38, .02, -.14), (.96, .04, -.06)])))).paint(C.tone(tuple(A(NAVY) * 1.4), NAVY, DEEP) if s < 0 else STEEL), studs=False)

    # ---- the tail: a cable of steel rings, a burning tuft
    b.part("Tail", "Body", "part", "swish", (0, 2.76, 3.10))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, 2.55, 3.10), (0, 3.00, 3.34), (.10, 3.42, 3.10), (.22, 3.66, 2.40), (.30, 3.90, 1.80)], 9)
    b.solid("TailGlow", [loft(line, np.linspace(.16, .09, 10), 6, (1, 0, 0))], LIGHT)
    for i in range(9):
        q, d = line[i], line[i + 1] - line[i]
        w = .25 - .012 * i
        b.solid("Tail", [loft([q + d * .08, q + d * .32, q + d * .84], [w * .8, w, w * .72], 6, (1, 0, 0))], BLUE if i % 3 == 2 else STEEL)
    C.wear(b, "Tail", G.tail_blade(line[-1], line[-1] - line[-2], (0, 1, .3), .62, METAL, G.GOLD, LIGHT), LIGHT)

    saucer(b, "Crown", (1.65, 1.4, 6.60), 1.0)
    saucer(b, "Star", (-1.65, 1.4, 7.05), .78)
    b.spot("Ring", tuple(c), "Ring")
    b.spot("Ground", (0, -.3, .05), "Body")
    b.spot("Lens", e + out * .4, "Head")
    b.spot("Mouth", f.at((0, -1.3, -.4)), "Jaw")
    return b
