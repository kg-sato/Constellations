"""HopliteBoar (Celestial): the Calydonian boar as a phalanx of its own. A mountain of black bristle in bronze: a Corinthian helmet with a tall blue crest, four bronze
tusks, a round shield on its shoulder, and six spears of light that hang over its back and point where it looks.
MOVE: 2.2 s. It lowers its head behind the shield (Head 16 degrees down, 0 to .4), scrapes the ground twice with LegFR (.4 to 1.0), the spears (SpearsL, SpearsR) sink
level and draw back by .5 (.7 to 1.1), then it throws the tusks up (Head 30 degrees, 1.1 to 1.3) and the spears shoot forward; they fade in again over its back at 1.8.
EFFECT: a round shield of blue light with a plain double rim stands before Shield while it scrapes; at 1.2 six spears of blue light (70, 170, 255) fly from SpearsL and SpearsR,
a wedge of bronze sparks from TuskL and TuskR; blue steam blocks from Nose with each breath; clods of dust from HoofR at each scrape."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, gem, hull, loft, mix, window
from beasts import _gear as G, _hair as H, _s11_greek as O, _s7_face as E, _s8_hoof

HIDE, TOP, DEEP = (66, 50, 60), (124, 98, 112), (30, 22, 32)
BLUE, NAVY, WHITE = (44, 128, 255), (22, 48, 150), (236, 244, 255)
SNOUT, MAW, LIGHT = (164, 96, 92), (96, 28, 48), (84, 190, 255)
TUSK = [(0, (120, 60, 38)), (.45, (226, 146, 78)), (1, (255, 236, 190))]
BRISTLE = [(0, DEEP), (.40, (58, 42, 54)), (.41, (92, 68, 82)), (.74, (110, 82, 96)), (.75, (222, 132, 78)), (1, (255, 190, 120))]
CREST = [(0, NAVY), (.30, (30, 84, 220)), (.72, BLUE), (.74, WHITE), (1, WHITE)]
LEATHER = [(0, (70, 34, 36)), (.5, (124, 58, 50)), (1, (170, 92, 70))]


def hide(c, n):
    return mix(mix(HIDE, TOP, np.clip(n[:, 2], 0, 1) * .75), DEEP, np.clip(-n[:, 2], 0, 1) * .8)


def leg(b, tag, hip, knee, hock, foot, r, front):
    up, low, hooves = _s8_hoof.limb(hip, knee, hock, foot, r, (150, 170), top=(.2, .5), w=.84, l=1.02, h=.46)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide))
    b.solid("Shin" + tag, hooves, O.BRONZE)
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    s = 1 if h[0] > 0 else -1
    root = [k + (s * .42, -.30, .32), k + (s * .46, .15, .36), k + (0, .5, .36)]
    b.put("Leg" + tag, H.fur(up, [root, [p * .6 + h * .4 + (s * .1, 0, 0) for p in root]], (0, .35, -1), .74, 4, [(0, DEEP), (.6, (92, 68, 82)), (1, (150, 116, 124))], seed=len(tag)), studs=False)
    if front:                                               # greaves
        way = np.cross((s, 0, 0), k - w) * s
        way = way if way[1] < 0 else -way
        mid = k * .52 + w * .48
        b.put("Shin" + tag, G.place(G.greave(.62, G.GOLD, O.BRASS, .9), mid + O.unit(way) * (r[2] + .13), way, k - w), studs=False)
    else:
        b.put("Shin" + tag, G.strap(low, k * .25 + w * .75, k - w, .26, O.BRASS, thick=.09, k=8), studs=False)


def build():
    b = F.Beast("HopliteBoar", "Celestial", 8.0, 11.0)

    # ---- body: everything lies on the shoulders, the back falls away behind them
    b.part("Body", None, "part", "breathe", (0, .3, 3.0))
    body = F.skin([
        loft([(0, -1.75, 3.05), (0, -1.15, 3.20), (0, -.35, 3.25), (0, .55, 3.05), (0, 1.40, 2.90), (0, 2.10, 2.80), (0, 2.55, 2.72)],
             [(1.22, 1.02, .98), (1.86, 1.50, 1.36), (1.84, 1.44, 1.32), (1.34, 1.08, 1.12), (1.10, .92, .92), (.98, .84, .80), (.60, .56, .54)], 8, square=.88),
        *both(blob((1.34, -.85, 3.45), (.74, .98, 1.08), (6, 0, 0)), blob((.72, 1.60, 2.85), (.54, .82, .80))), blob((0, -.70, 4.36), (1.02, 1.10, .56), (10, 0, 0))], 420, .06, 2, True).paint(hide)
    for y in (.45, .85, 1.25):
        body.mark(F.stroke((0, y, 2.7), (-1, 0, 0), [(.10, .45), (-.04, .05), (.08, -.36)], (.03, .10, .02)), DEEP)
    for i in range(3):                                      # old scars on its haunch
        body.mark(F.stroke((0, 1.75 + .24 * i, 3.0), (-1, 0, 0), [(-.16, .46 - .08 * i), (.02, .05), (.14, -.42 + .06 * i)], (.02, .09, .02)), (206, 160, 150))
    b.put("Body", body)
    # bristles over hump and back: long banded quills, copper at the tips
    rows = [[(-w, y, z - .5), (-w * .5, y, z), (0, y, z + .1), (w * .5, y, z), (w, y, z - .5)] for y, z, w in ((-.90, 4.8, 1.2), (-.15, 4.7, 1.1), (.65, 4.1, .9), (1.45, 3.7, .7))]
    b.put("Body", G.quills(body, rows, (0, 1, .10), [1.35, 1.35, 1.15, .95], [6, 7, 6, 5], BRISTLE, .15, (44, 22), seed=3), studs=False)
    # the war belt with its leather skirt, and the strap that carries the shield
    b.put("Body", G.strap(body, (0, .62, 3.0), (0, 1, 0), .34, O.BRASS, G.GOLD, .10, 14), studs=False)
    b.put("Body", G.strap(body, (0, -.22, 3.2), (0, 1, 0), .30, LEATHER, None, .08, 14), studs=False)
    for s in (1, -1):
        line = [G.spot(body, (0, y, 3.0), (0, 1, 0), 98 * s, .3)[0] + (.07 * s, 0, 0) for y in (-.05, .30, .62, .95, 1.30)]
        a, c = O.strips(line, (s, 0, .1), (.05 * s, .12, -1), .92, .30, 6, .09)
        b.solid("Body", a, lambda p, n: F.ramp([(0, LEATHER[0][1]), (1, LEATHER[2][1])], np.clip(p[:, 2] - 1.9, 0, 1)))
        b.solid("Body", c, O.GOLD)
        b.solid("Body", [O.rail(line, (s, 0, .1), .09)], O.BRONZE)

    fore, hind = ((.76, .98), .55, .38), ((.66, .92), .46, .29)
    leg(b, "FL", (1.44, -.95, 2.85), (1.66, -1.35, 1.62), (1.66, -1.25, .86), (1.68, -1.50), fore, True)
    leg(b, "FR", (-1.44, -.95, 2.85), (-1.66, -2.00, 2.05), (-1.66, -1.92, 1.30), (-1.68, -2.12, .62), fore, True)
    leg(b, "HL", (.80, 1.65, 2.65), (1.02, 1.12, 1.62), (1.00, 2.02, 1.04), (1.02, 1.80), hind, False)
    leg(b, "HR", (-.80, 1.65, 2.65), (-1.02, 1.42, 1.60), (-1.00, 2.40, 1.06), (-1.02, 2.24), hind, False)

    # ---- the shield on its left shoulder, a stack of shoulder plates on the right one
    look = O.unit((1, -.42, .10))
    at = np.array((2.10, -1.02, 3.45))
    bowl, rim, top = O.aspis(at, look, 1.12, 14, .30)
    b.part("Shield", "Body", "part", "follow", tuple(at))
    b.part("ShieldGlow", "Shield", "glow", glow=LIGHT)
    b.solid("Shield", [bowl], lambda c, n: np.where((np.linalg.norm(c - at - look * ((c - at) @ look)[:, None], axis=1) > .78)[:, None], O.BRONZE(c, n), mix(NAVY, BLUE, .5 + .5 * n[:, 2])))
    b.solid("Shield", [rim], O.GOLD)
    b.put("Shield", *[G.place(G.rivet(.075, O.BRASS), p + look * .10, look) for p in O.ring(at, look, 1.03, 18)[:-1]], studs=False)
    up = O.unit(np.array((0, 0, 1)) - look * look[2])
    side = np.cross(up, look)
    b.solid("Shield", [gem(top - look * .10, look, 8, .62, .30, .14)], O.GOLD)
    b.solid("ShieldGlow", [gem(top + look * .02, look, 4, .40, .15, .12)], LIGHT)
    b.put("Body", G.place(G.pauldron(1.05, G.GOLD, O.BRASS, 3, (60, 150, 255)), (-2.18, -1.02, 3.55), (-1, -.42, .18)), studs=False)

    # ---- head, lowered for the charge: a long wedge of a snout under a Corinthian helmet
    T = E.Frame((0, -1.75, 3.45), 1.42, (17, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(T.at((0, .25, 0))))
    skull = hull([(.44, .55, .55), (.50, -.30, .58), (.66, .05, .10), (.62, -.45, .0), (.50, .50, -.45), (.50, -.50, -.30)], True)
    snout = hull([(.36, -.40, .44), (.24, -1.58, .22), (.32, -1.66, .02), (.29, -1.60, -.20), (.46, -.50, -.26), (.16, -1.0, .40)], True)
    lips = hull([(.30, -1.35, -.02), (.46, -1.05, .06), (.42, -1.10, -.22), (.42, -.70, -.05), (.40, -.75, -.26)])
    head = F.skin(T(skull, snout, *both(lips)), 330, .045, 1, True).paint(hide)
    E.maw(head, T, (0, 0, -1), MAW, .55)
    eye, look_ = T.at((.44, -.58, .20)), T.to((-.56, .80, -.14))
    head.mark([window(eye, look_, [(-.40, -.20), (-.26, .20), (.40, .34), (.50, .02), (.08, -.32)], deep=1.0)], (14, 10, 18))
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    shine = head.inlay([window(eye, look_, [(-.26, -.10), (-.17, .06), (.25, .22), (.28, .04), (.03, -.16)], deep=1.0)], LIGHT, .04)
    b.put("HeadGlow", shine)
    for s in "LR":
        b.lid(s, shine, DEEP)
    for x in (-.26, .06):                                   # wrinkles over the snout
        head.mark(F.stroke(T.at((0, -1.15 + x, .3)), T.to((0, .35, -.93)), [(-.30, .10), (0, -.02), (.30, .10)], (.02, .07, .02), T.to((0, -.93, -.35)), deep=.6), DEEP, False)
    b.put("Head", head)
    disc = hull([(np.sin(a) * .36, y, np.cos(a) * .30 + z) for a in np.linspace(0, 2 * np.pi, 9)[:-1] for y, z in ((-1.60, .02), (-1.80, .04))] + [(np.sin(a) * .28, -1.86, np.cos(a) * .22 + .05) for a in np.linspace(0, 2 * np.pi, 9)[:-1]])
    b.solid("Head", T(disc), lambda c, n: mix(SNOUT, (212, 142, 130), n[:, 2]))
    b.solid("HeadGlow", T(*both(hull([(.06, -1.80, .14), (.23, -1.80, .15), (.20, -1.80, -.08), (.09, -1.80, -.08), (.15, -1.90, .04)]))), LIGHT)
    # the helmet: dome, brow rim, nose guard, cheek plates that leave the eyes free
    dome = hull([(.46, .62, .70), (.62, -.16, .78), (.40, -.52, .82), (.0, -.66, .92), (.0, .70, 1.0), (.0, -.1, 1.10), (.82, .30, .40), (.80, -.20, .44), (.52, -.60, .60), (.60, .70, .20)], True)
    b.solid("Head", T(dome), O.BRONZE)
    b.solid("Head", T(*both(hull([(.05, -.78, .50), (.05, -.64, .76), (.12, -.90, .56), (.50, -.74, .56), (.92, -.34, .80), (.90, -.26, .52), (.50, -.70, .74), (.84, -.08, .92), (.50, -.62, .50)]))), O.GOLD)
    b.solid("Head", T(hull([(.10, -.66, .84), (.16, -.72, .52), (.13, -1.36, .34), (.0, -1.50, .28), (.0, -1.38, .47), (.0, -.78, .82), (.17, -1.20, .26)], True)), O.BRONZE)
    b.solid("Head", T(*both(hull([(.72, -.22, .10), (.84, .40, .40), (.84, .52, -.50), (.70, -.42, -.72), (.58, -.98, -.30), (.62, -.72, -.02), (.92, .05, -.12), (.66, .3, -.4), (.52, -.5, -.3)]))), O.BRONZE)
    b.solid("Head", T(*both(hull([(.70, -.26, .14), (.60, -.76, .02), (.55, -1.03, -.30), (.62, -1.0, -.36), (.70, -.74, -.10), (.80, -.24, .02), (.80, -.16, .14)]), *[F.gem((.90, y, z), (1, -.1, 0), 6, .09, .07, .05) for y, z in ((.22, .12), (.30, -.32))])), O.GOLD)
    # its crest
    line = [T.at(p) for p in ((0, -.62, .94), (0, -.20, 1.12), (0, .35, 1.10), (0, .88, .80), (0, 1.22, .28))]
    mid = T.at((0, .25, .1))
    out = lambda p: (p - mid) * (0, 1, 1) + np.array((0, 0, .25))                          # noqa: E731
    b.part("Crest", "Head", "part", "follow", tuple(T.at((0, .1, 1.0))))
    b.solid("Crest", [O.rail(F.curve(line, 6), out, .15)], O.GOLD)
    b.put("Crest", O.plume(line, out, (1.05, 1.55, 1.50, 1.05), .26, CREST, 12, .28), studs=False)
    # tusks: a great pair that sweeps out and up from the jaw, a small pair above
    b.part("Jaw", "Head", "part", "snap", tuple(T.at((0, -.30, -.28))))
    b.part("JawFace", "Jaw", "face")
    J = T.open((0, -.30, -.28), 17)
    jaw = F.skin(J(hull([(.44, -.15, -.24), (.40, -.28, -.56), (.28, -1.30, -.26), (.25, -1.36, -.44), (.18, -1.15, -.60), (.46, -.60, -.30)], True)), 120, .045, 1, True).paint(hide)
    b.put("Jaw", E.maw(jaw, T, E.tongue_way(17), MAW, .8, 9, 9))
    b.solid("JawFace", J(*E.row((.27, -1.18, -.28), (.38, -.70, -.28), 3, (.18, .14), .07, 1)), WHITE)
    m = J(([np.array(p, float) for p in ((.30, -1.02, -.36), (.66, -1.30, -.36), (.98, -1.62, .06), (.92, -1.70, .78))], []))[0][0]
    great = G.tusk(m, .21, TUSK, G.GOLD, (.24, .36), up=(.6, 0, -1), socket=HIDE)
    b.put("Jaw", great, H.mirror(great), studs=False)
    small = G.tusk([T.at(p) for p in ((.32, -1.12, .0), (.62, -1.22, .06), (.72, -1.36, .42))], .13, TUSK, None, up=T.to((1, 0, -1)), socket=HIDE)
    b.put("Head", small, H.mirror(small), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # ears stand out behind the cheek plates
        e = hull([(.60, .42, .40), (.70, .72, .46), (.72, .60, .10), (1.42, .78, .72), (1.02, .82, .30), (.98, .50, .62)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(T.at((.62 * s, .55, .35))))
        b.solid("Ear" + tag, T(e if s > 0 else F.flip(e)), lambda c, n: mix(hide(c, n), SNOUT, np.clip(-n[:, 1], 0, 1) * .8))
        b.spot("Tusk" + tag, np.array(m[-1]) * (s, 1, 1), "Jaw")

    # ---- the tail stands up
    b.part("Tail", "Body", "part", "swish", (0, 2.45, 2.95))
    hair, _, _ = H.tail([(0, 2.35, 2.90), (.05, 2.80, 3.20), (.15, 3.05, 3.70), (.10, 2.95, 4.25)], .32, [(0, HIDE), (.5, TOP), (.62, NAVY), (.82, BLUE), (1, WHITE)], "tuft", seed=4)
    b.put("Tail", hair, studs=False)

    # ---- the phalanx: spears of light over its back
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Spears" + tag, "Body", "part", "float", (1.6 * s, .8, 5.2))
        b.part("Spears" + tag + "Glow", "Spears" + tag, "glow", glow=LIGHT)
        for x, y, z, k in ((1.45, 1.90, 5.45, 1.0), (2.30, 1.60, 5.05, .92), (2.95, 1.45, 4.40, .82)):
            p = np.array((x * s, y, z))
            d = O.unit((.10 * s, -1, .34))
            n = O.unit(np.cross(d, (1, 0, 0)))
            e, tip = np.cross(d, n), p + d * 3.0 * k
            root = tip - d * 1.25 * k                       # a long narrow blade like a leaf: a broad one looks like an arrow from behind
            b.solid("Spears" + tag + "Glow", [loft([p, root], [.045, .06], 5, n), hull([root - d * .05, root + d * .55 * k + e * .13 * k, root + d * .55 * k - e * .13 * k, root + d * .55 * k + n * .08, root + d * .55 * k - n * .08, tip])], LIGHT)
            b.solid("Spears" + tag, [loft([root - d * .40, root - d * .30, root - d * .02], [.08, .13, .10], 6, n), loft([p - d * .22, p, p + d * .16], [.02, .11, .08], 5, n)], O.GOLD)
        b.spot("Spears" + tag, (2.0 * s, -1.0, 6.0), "Spears" + tag)

    b.spot("Shield", at + look * .5, "Shield")
    b.spot("Nose", T.at((0, -2.0, .05)), "Head")
    b.spot("HoofR", (-1.68, -2.2, .1), "ShinFR")
    return b
