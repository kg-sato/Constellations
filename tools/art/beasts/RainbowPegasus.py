"""RainbowPegasus (Legendary): a sky stallion in gold bridle armour. Neck high, chest out, and wings in six bands of colour, wider than it is long.
MOVE: 2.4 s, standing. 0 to 0.4 s both wings rise 40 degrees and the Neck draws back; three heavy beats (0.4 s down, 0.25 s up) lift the Body by
0.4 studs each time, the hooves stay under it; at the last beat it stamps LegFR; the tail and mane follow 0.2 s late.
EFFECT: with every beat a flat rainbow of six bands slides out under its hooves from HoofL and HoofR (3, 5 and 7 studs wide) and fades from the
inside; small feathers in the six colours drift off WingL and WingR; the stone on its chest (Star) and the Halo flare once at the stamp."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, window
from beasts import _cloudlands as E
from beasts import _gear as G
from beasts import _hair as H_
from beasts import _horse as Q

WHITE, MIST, SKY, DEEP = (252, 253, 255), (190, 224, 255), (98, 172, 255), (44, 92, 206)
GOLD, BRONZE, SUN = (255, 200, 52), (194, 114, 28), (255, 240, 168)
LIGHT = (255, 130, 208)
RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET = (255, 78, 96), (255, 152, 52), (255, 222, 74), (86, 214, 122), (70, 168, 255), (164, 98, 250)
ROYAL = [(0, (26, 40, 130)), (.5, (44, 82, 206)), (1, (96, 150, 250))]
MANE = [(0, (120, 40, 190)), (.30, VIOLET), (.55, (255, 104, 196)), (.80, (255, 160, 210)), (1, (255, 226, 150))]


def steps(*cols):
    """a ramp with hard borders: [(up to this share, colour), ...]"""
    out, last = [], 0
    for end, c in cols:
        out += [(last, c), (end - 1e-4, c)]
        last = end
    return out


def coat(c, n):
    """white above, sky blue down the legs"""
    t = np.clip((c[:, 2] - .6) / 2.2, 0, 1)
    base = mix(mix(SKY, MIST, t * 1.6), WHITE, np.clip(t * 1.7 - .6, 0, 1))
    return mix(base, mix(DEEP, (150, 184, 244), t), np.clip(-n[:, 2], 0, 1) * .7)


def gold(c, n):
    return mix(mix(GOLD, SUN, np.clip(n[:, 2], 0, 1) * .8), BRONZE, np.clip(-n[:, 2], 0, 1) * .8)


def leg(b, tag, hip, mid, joint, foot, r):
    up, low, hoof = Q.leg(hip, mid, joint, foot, r, (110, 130), (.42, .52, .48))
    s = 1 if hip[0] > 0 else -1
    up.paint(coat)
    b.leg(tag, hip, joint, up, low.paint(coat))
    b.solid("Shin" + tag, hoof, gold)
    h, k, f = np.array(hip, float), np.array(joint, float), np.array((*foot, .9), float)
    if tag[0] == "F":
        b.put("Shin" + tag, G.place(G.greave(.50, G.GOLD, ROYAL), k * .62 + f * .38 + (0, -r[2] * .80, 0), (0, -1, .05)), studs=False)
    else:
        b.put("Shin" + tag, G.strap(low, k * .35 + f * .65, k - f, .20, G.GOLD, None, .07, 10), studs=False)


def build():
    b = F.Beast("RainbowPegasus", "Legendary", 7.8, 8.4)

    b.part("Body", None, "part", "hover", (0, .2, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, -1.95, 3.45), (0, -1.45, 3.30), (0, -.65, 3.18), (0, .30, 3.18), (0, 1.10, 3.28), (0, 1.70, 3.28), (0, 2.15, 3.15)],
             [(.66, .62, .72), (1.02, .84, 1.12), (1.04, .76, 1.08), (.88, .66, .84), (.90, .68, .76), (.96, .70, .74), (.56, .50, .52)], 8, square=.9),
        *both(blob((.52, -1.62, 3.10), (.50, .56, .78)), blob((.56, 1.45, 3.26), (.46, .72, .64)))], 330, .055, 2, True).paint(coat)
    b.put("Body", body)

    front, hind = ((.48, .64), .32, .235), ((.54, .84), .32, .235)
    leg(b, "FL", (.80, -1.35, 3.00), (.88, -1.40, 2.30), (.90, -1.62, 1.60), (.92, -1.66), front)
    leg(b, "FR", (-.80, -1.35, 3.00), (-.88, -1.20, 2.30), (-.90, -1.36, 1.60), (-.92, -1.30), front)
    leg(b, "HL", (.76, 1.45, 3.10), (.90, 1.14, 2.34), (.90, 2.04, 1.66), (.92, 1.72), hind)
    leg(b, "HR", (-.76, 1.45, 3.10), (-.90, 1.30, 2.34), (-.90, 2.34, 1.68), (-.92, 2.10), hind)

    # ---- a jewelled belt over the chest with the star in its middle, a saddle cloth on the back
    band = G.belt(body, (0, -1.62, 3.42), (0, -.60, .80), .36, ROYAL, G.GOLD, light=LIGHT, jewels=(128, -128), buckle=0)
    p, _ = G.spot(body, (0, -1.62, 3.42), (0, -.60, .80), 180)
    star_ = G.place(G.jewel(.42, LIGHT, G.GOLD, light=LIGHT), p + (0, -.12, .02), (0, -1, .05))
    for part, s in zip(("Body", "BodyGlow"), G.split(F.Skin(band.q + star_.q, band.c + star_.c), LIGHT)):
        b.put(part, s, studs=False)
    b.put("Body", G.saddle(body, (0, .55, 3.25), 1.5, .6, 78, ROYAL, G.GOLD, gem=LIGHT, stripe=(120, 190, 255), seat_=False), studs=False)

    # ---- neck: an arch
    b.part("Neck", "Body", "part", "nod", (0, -1.55, 3.85))
    line = curve([(0, -1.10, 3.55), (0, -1.90, 4.35), (0, -2.30, 5.25), (0, -2.45, 6.05), (0, -2.85, 6.55)], 7)
    neck = F.skin([loft(line, [(q * .74, q) for q in (1.12, 1.08, .96, .84, .74, .66, .58, .52)], 8, (0, 1, 0))], 160, .055, 2, True).paint(coat)
    b.put("Neck", neck)

    # ---- head, drawn in
    H = E.Frame((0, -2.85, 6.52), 1.40, (44, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .20, .0))))
    head = F.skin(H(*Q.skull()), 330, .042, 1, True).paint(lambda c, n: mix(WHITE, MIST, np.clip(.3 - .7 * n[:, 2], 0, 1)))
    head.mark([window(H.at((0, -1.66, 0)), H.to((0, 1, 0)), [(-.4, .2), (.4, .2), (.4, -.3), (-.4, -.3)], size=H.k, deep=.26)], SKY, False)
    E.eyes(b, head, H, (.37, -.64, .18), (-.74, .67, -.04), (24, 28, 96), LIGHT, MIST, .80, deep=.45)
    for y in (-1.02, .10):                                  # the straps of the bridle
        b.put("Head", G.strap(head, H.at((0, y, -.02)), H.to((0, 1, 0)), .16, G.GOLD, None, .06, 10), studs=False)
    b.put("Head", head)
    mask = hull([(.10, -.02, .64), (.28, -.20, .59), (.32, -.50, .47), (.16, -.66, .46), (.13, -1.20, .34), (0, -1.42, .24), (.20, -1.02, .22), (.10, -.1, .40)], True)
    b.solid("Head", H(mask, *both(hull([(.26, -.22, .62), (.24, -.78, .44), (.56, -.42, .52), (.86, .24, .98), (.44, .06, .60), (.50, -.38, .42), (.24, -.70, .37)]))), gold)
    b.solid("HeadGlow", H(gem((0, -.40, .60), (0, -.35, .9), 4, .26, .10, .10)), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(H.at((.27 * s, .14, .42))))
        b.put("Ear" + tag, F.bare(H(Q.ear() if s > 0 else flip(Q.ear()))).paint(lambda c, n: mix(WHITE, MIST, .5 - .5 * n[:, 2])), studs=False)
    hinge = np.array((0, -.22, -.28))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    b.put("Jaw", F.skin(H.open(hinge, 6)(Q.jaw()), 80, .035, 1, True).paint(lambda c, n: mix(WHITE, MIST, np.clip(.4 - .7 * n[:, 2], 0, 1))))

    # ---- a halo that turns over its head
    over = (0, -2.86, 8.42)
    b.part("Halo", "Head", "part", "spin", over)
    b.part("HaloGlow", "Halo", "glow", glow=LIGHT)
    for part, s in zip(("Halo", "HaloGlow"), G.split(G.place(G.halo(.70, G.GOLD, 6, light=LIGHT, flat=True), over), LIGHT)):
        b.put(part, s, studs=False)

    # ---- wings: six bands from the red shoulder to the violet edge
    w = H_.wing((.70, -.75, 3.85), 6.0, steps((.40, YELLOW), (.70, GREEN), (.90, BLUE), (1.01, VIOLET)), steps((.55, ORANGE), (1.01, YELLOW)), fold=.10, lift=26, pitch=42, sweep_=10, size=1, chord=1.25,
                under=steps((.55, ORANGE), (1.01, YELLOW)), lead=steps((1.01, RED)), seed=2)
    for tag, side, s in (("L", lambda q: q, 1), ("R", H_.mirror, -1)):
        b.part("Wing" + tag, "Body", "part", "flap", (.80 * s, -.60, 3.80))
        b.put("Wing" + tag, side(w["arm"]), side(w["hand"]), studs=False)

    # ---- mane and tail
    b.part("Mane", "Neck", "part", "sway", (0, -2.0, 5.4))
    hair, _ = H_.crest(neck, [(0, -2.55, 6.92), (0, -1.90, 6.40), (0, -1.50, 5.60), (0, -1.05, 4.80), (0, -.60, 4.25)], MANE, side=1, long=2.0, count=8, seed=2)
    b.put("Mane", hair, studs=False)
    b.part("Tail", "Body", "part", "swish", (0, 2.10, 3.45))
    hair, _, end = H_.tail([(0, 2.00, 3.40), (0, 2.65, 3.85), (0, 3.35, 3.45), (0, 3.75, 2.45), (0, 4.15, 1.45), (0, 4.75, 1.05)], .62, MANE, "horse", seed=4)
    b.put("Tail", hair, studs=False)

    b.spot("HoofL", (.92, -1.7, .1), "ShinFL")
    b.spot("HoofR", (-.92, -1.3, .1), "ShinFR")
    b.spot("WingL", w["tip"], "WingL")
    b.spot("WingR", w["tip"] * (-1, 1, 1), "WingR")
    b.spot("Star", (0, -2.8, 3.5), "Body")
    return b
