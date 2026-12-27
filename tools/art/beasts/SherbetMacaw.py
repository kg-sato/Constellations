"""SherbetMacaw (Epic): a thunder macaw that stoops on its prey. A beak like an axe, banded wings held high like flags, talons first,
four long streamers behind.
MOVE: 2.1 s. 0 to 0.5 s the wings go back and up, Head drawn in; 0.5 to 0.75 s they swing forward and down through 110 degrees and clap in front of
the chest, Jaw open 25 degrees (a clap of thunder); 0.75 to 2.1 s it rocks back 0.6 studs, beats twice and hangs still.
EFFECT: at the clap a gust of three flat bent bands (red, yellow, blue) runs forward from Beak and grows from 2 to 7 studs; three short blue
zigzag bolts jump between ClawL, ClawR and Beak; feathers in the three colours fall from WingL and WingR."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, horn, hull, loft, mix, ramp, stroke, window
from beasts import _cloudlands as E
from beasts import _gear as G
from beasts import _hair as H_

RED, FLAME, WINE = (246, 62, 56), (255, 116, 78), (140, 16, 48)
SUN, AMBER, CREAM = (255, 214, 60), (246, 156, 30), (255, 246, 222)
BLUE, NAVY, SLATE, HORN = (36, 132, 246), (22, 40, 120), (40, 42, 74), (92, 96, 140)
LIGHT = (110, 214, 255)
WING = [(0, SUN), (.40, SUN), (.66, SUN), (.68, BLUE), (.90, BLUE), (.92, NAVY), (1, NAVY)]
COVER = [(0, WINE), (.30, RED), (.60, FLAME), (1, (255, 140, 60))]


def plume(c, n):
    return mix(mix(RED, FLAME, np.clip(n[:, 2], 0, 1) * .7), WINE, np.clip(-n[:, 2], 0, 1) * .8)


def build():
    b = F.Beast("SherbetMacaw", "Epic", 7.6, 8.6)

    b.part("Body", None, "part", "hover", (0, .1, 3.4))
    body = F.skin([
        loft([(0, 1.75, 2.30), (0, 1.25, 2.55), (0, .55, 2.95), (0, -.10, 3.45), (0, -.55, 4.05), (0, -.85, 4.70), (0, -1.05, 5.25)],
             [(.34, .28, .30), (.66, .50, .56), (.96, .76, .88), (1.10, .86, 1.02), (1.04, .82, .96), (.82, .72, .74), (.70, .64, .62)], 8, square=.9),
        *both(blob((.56, -.62, 3.75), (.52, .56, .72), (-28, 0, 0)))], 330, .055, 2, True).paint(plume)
    look = (0, .86, .50)                                    # the breast: rows of feather tips from red over yellow to blue
    for z, w, col in ((4.15, 1.10, FLAME), (3.70, 1.20, AMBER), (3.25, 1.15, SUN), (2.80, 1.0, SUN), (2.38, .8, BLUE), (2.02, .6, NAVY)):
        k = 4 if w > 1 else 3
        for i in range(k):
            x = (i - (k - 1) / 2) * w * 1.7 / k
            body.mark([window((x, -.6, z), look, [(-w * .92 / k, .52), (w * .92 / k, .52), (w * .80 / k, .0), (0, -.22), (-w * .80 / k, .0)], deep=2.4)], col, False, least=.05)
    b.put("Body", body)
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)          # the medal of the storm
    band = G.collar(body, (0, -.86, 4.62), (0, -.26, 1), .28, [(0, NAVY), (1, (52, 74, 170))], G.GOLD, hang="tag", size=.62, studs=4, light=LIGHT)
    for part, s in zip(("Body", "BodyGlow"), G.split(band, LIGHT)):
        b.put(part, s, studs=False)

    # ---- legs thrown forward, talons open
    for s, tag, dy, dz in ((1, "L", 0, 0), (-1, "R", .22, -.28)):
        hip = np.array((.52 * s, .15, 2.75))
        knee, foot = hip + (.18 * s, -.80 + dy, -.42 + dz * .5), hip + (.24 * s, -1.15 + dy, -1.45 + dz)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        b.put("Leg" + tag, F.skin([loft([hip + (-.1 * s, .15, .25), hip, hip * .4 + knee * .6, knee + (0, -.05, -.10)], [(.34, .40), (.50, .56), (.44, .46), (.30, .30)], 8, (0, -1, 0))], 110, .05, 1).paint(plume))
        toes, claws = F.talons(0, 0, l=1.9, r=.22, h=.36)
        set_ = lambda q, foot=foot: F.move(q, foot, (-34, 0, 0))                                                # noqa: E731
        b.put("Leg" + tag, F.skin([loft([knee + (0, .02, .10), knee * .5 + foot * .5, foot + (0, .10, .32)], [.27, .22, .27], 7, (0, -1, 0)), *[set_(q) for q in toes]], 250, .04, 1).paint(lambda c, n: mix(HORN, SLATE, np.clip(.5 - .6 * n[:, 2], 0, 1))), studs=False)
        b.solid("Leg" + tag, [set_(q) for q in claws], lambda c, n: mix(CREAM, SUN, .5 - .5 * n[:, 2]))
        cuff = F.skin([loft([knee + (0, 0, .16), knee + (0, -.02, -.16)], [.36, .32], 7, (0, -1, 0))], 40, .05, 0)
        ring = [knee + (.34 * np.cos(a), .34 * np.sin(a), .10) for a in np.linspace(0, 1.72, 7) * np.pi]
        b.put("Leg" + tag, H_.fur(cuff, [ring], (0, -.1, -1), .62, 6, [(0, WINE), (.5, SUN), (1, CREAM)], thick=.45, lift=1.2), studs=False)       # feather trousers

    # ---- head: beak first
    H = E.Frame((0, -1.25, 5.62), 1.62, (10, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .15, -.15))))
    skull = hull([(.32, .50, .30), (.40, -.10, .50), (.54, .10, .08), (.52, -.36, .04), (.38, .44, -.32), (.40, -.40, -.34), (.30, -.44, .34)], True)
    brow = hull([(.10, -.56, .36), (.14, -.74, .28), (.48, -.50, .42), (.74, .16, .62), (.60, -.16, .26), (.14, -.66, .20), (.30, -.05, .54)])
    head = F.skin(H(skull, *both(brow)), 330, .045, 1, True).paint(plume)
    head.mark([window(H.at((.5, -.22, -.08)), H.to((-.86, .50, .0)), [(-.36, .22), (.10, .24), (.44, .10), (.40, -.16), (.06, -.32), (-.36, -.26)], size=H.k, deep=.8)], CREAM)
    for z in (-.12, -.22):                                  # the lines on a macaw's bare cheek
        head.mark(stroke(H.at((.5, -.22, 0)), H.to((-.86, .50, .0)), [(-.32, z), (.04, z - .02), (.36, z + .06)], (.02, .045, .015), size=H.k, deep=.8), WINE)
    E.eyes(b, head, H, (.44, -.34, .13), (-.62, .77, -.10), (30, 14, 44), LIGHT, RED, .74, deep=.6)
    b.put("Head", head)
    beak = hull([(.27, -.36, .30), (.12, -.62, .40), (.31, -.40, -.14), (.17, -1.02, .30), (.25, -.96, -.10), (.09, -1.30, .12), (.12, -1.28, -.16)], True)
    hook = horn([(0, -1.10, .12), (0, -1.42, .0), (0, -1.50, -.38), (0, -1.36, -.78)], .20, 6, 5, up=(1, 0, 0), full=.5)
    ridge = hull([(.05, -.50, .44), (.05, -.95, .40), (.04, -1.32, .20), (.09, -.60, .32), (.09, -1.0, .24)], True)
    b.solid("Head", H(beak, hook), lambda c, n: mix(ramp([(0, CREAM), (.55, (255, 226, 170)), (.80, HORN), (1, SLATE)], (H.at((0, -.4, 0))[1] - c[:, 1]) / 1.75), (150, 110, 120), np.clip(-n[:, 2], 0, 1) * .4))
    b.solid("Head", H(ridge), lambda c, n: mix(SLATE, HORN, n[:, 2]))
    b.solid("Head", H(*both(hull([(.19, -.66, .28), (.26, -.62, .20), (.22, -.80, .18), (.25, -.78, .10), (.14, -.70, .18)]))), SLATE)
    a, hinge = 26, np.array((0, -.28, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    shut = H.open(hinge, a)
    b.solid("Jaw", shut(hull([(.32, -.26, -.16), (.29, -.34, -.46), (.24, -.88, -.18), (.12, -1.06, -.16), (.14, -.86, -.44)], True)), lambda c, n: np.where((n[:, 2] > .55)[:, None], np.array((168, 30, 60), float), mix(HORN, SLATE, np.clip(.6 - .6 * n[:, 2], 0, 1))))
    b.solid("Jaw", shut(hull([(.13, -.36, -.14), (.13, -.74, -.14), (0, -.92, -.14), (0, -.6, -.06), (.08, -.40, -.08)], True)), (92, 60, 96))
    crest = [(0, 1.15, .75), (.16, 1.0, .58), (-.16, 1.0, .58), (.30, .82, .36), (-.30, .82, .36)]
    for x, long, lift in crest:
        b.put("Head", H_.feather(H.at((x, .10 + abs(x) * .4, .46 - abs(x) * .3)), (x * 1.1, 1, lift), long * H.k, .16 * H.k, [(0, RED), (.45, RED), (.46, SUN), (.74, SUN), (.75, BLUE), (1, BLUE)], up=(x * 1.6, -.4, 1), bend=.14), studs=False)

    # ---- wings: up and wide, three bands like a flag
    w = H_.wing((.72, -.15, 4.15), 6.0, WING, COVER, fold=.10, lift=50, pitch=34, sweep_=12, size=1, chord=1.2, lead=[(0, WINE), (1, RED)], seed=3)
    for tag, side, s in (("L", lambda q: q, 1), ("R", H_.mirror, -1)):
        b.part("Wing" + tag, "Body", "part", "flap", (.80 * s, -.10, 4.10))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)

    # ---- tail: a short fan and four streamers
    b.part("Tail", "Body", "part", "swish", (0, 1.55, 2.45))
    b.put("Tail", H_.fan((0, 1.55, 2.45), (0, 1, -.42), 1.9, 5, [(0, RED), (.5, RED), (.51, SUN), (.80, SUN), (.81, BLUE), (1, BLUE)], 62, cover=COVER), studs=False)
    b.part("Streamers", "Tail", "part", "stream", (0, 2.0, 2.25))
    for x, long, lift in ((.24, 1.0, .0), (.52, .80, .25)):
        path = [(x * .5, 1.70, 2.36), (x, 2.90, 1.70), (x * 1.9, 4.10 * long + .3, .95 + lift), (x * 3.0, 5.30 * long + .5, .95 + lift), (x * 3.6, 6.30 * long + .6, 1.65 + lift)]
        s = H_.streamer(path, .36, [(0, RED), (.45, RED), (.46, SUN), (.70, SUN), (.71, BLUE), (1, NAVY)], eye=LIGHT, up=(.45, 0, 1))
        b.put("Streamers", s, H_.mirror(s), studs=False)

    b.spot("Beak", H.at((0, -1.4, -.2)), "Head")
    b.spot("ClawL", (.8, -1.7, 1.2), "LegL")
    b.spot("ClawR", (-.8, -1.5, .9), "LegR")
    b.spot("WingL", w["tip"], "WingL")
    b.spot("WingR", w["tip"] * (-1, 1, 1), "WingR")
    return b
