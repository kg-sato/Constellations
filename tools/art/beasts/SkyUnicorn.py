"""SkyUnicorn (Rare): a war unicorn at the charge. Head down, a long spiral lance before it, a brow of gold, a mane and tail that burn like a flame.
MOVE: 2.2 s. 0 to 0.5 s it gathers itself, Body back and down; 0.5 to 1.3 s it rears up 45 degrees over its hind hooves, LegFL and LegFR strike
twice in turn; 1.3 to 1.5 s it drops, Neck down, the horn stabs forward; 1.5 to 2.2 s it settles and tosses the Neck once.
EFFECT: while it rears the tip of the horn (HornTip) draws a bow of light behind it, three flat bands (pink, white, gold) that stay 0.8 s; at the
landing two rings of pink blocks run out from HoofL and HoofR."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, hull, loft, mix, ramp, star, window
from beasts import _cloudlands as E
from beasts import _gear as G
from beasts import _hair as H_
from beasts import _horse as Q

WHITE, SHADE, BLUSH = (255, 252, 255), (214, 184, 238), (255, 214, 240)
WINE, PINK, ROSE, PALE = (150, 18, 112), (240, 50, 158), (255, 122, 206), (255, 220, 244)
GOLD, BRONZE, SUN = (255, 202, 56), (196, 118, 30), (255, 240, 170)
LIGHT = (255, 150, 226)
ARMOUR = [(0, (84, 10, 76)), (.5, (150, 22, 118)), (1, (214, 60, 160))]
FLAME = [(0, WINE), (.35, PINK), (.72, ROSE), (1, PALE)]


def coat(c, n):
    """white above, the legs turn rose and then wine red"""
    t = np.clip((c[:, 2] - .7) / 1.9, 0, 1)
    base = ramp([(0, (176, 34, 128)), (.30, (244, 96, 182)), (.62, (255, 188, 228)), (1, WHITE)], t)
    return mix(base, mix((120, 20, 104), SHADE, t), np.clip(.32 - .62 * n[:, 2], 0, 1) ** 1.1 * .9)


def gold(c, n):
    return mix(mix(GOLD, SUN, np.clip(n[:, 2], 0, 1) * .8), BRONZE, np.clip(-n[:, 2], 0, 1) * .8)


def leg(b, tag, hip, mid, joint, foot, r):
    up, low, hoof = Q.leg(hip, mid, joint, foot, r, (90, 110), (.42, .52, .48))
    s = 1 if hip[0] > 0 else -1
    up.paint(coat)
    if tag[0] == "H":                                       # its sign on the haunch: a large star and two small ones
        for y, z, q in ((.04, -.06, .36), (-.34, .22, .15), (.36, -.44, .13)):
            up.mark(F.at(np.array(hip) + (0, y, z), star((0, 0, 0), (-s, 0, 0), 4, q, q * .30)), PINK, False)
    b.leg(tag, hip, joint, up, low.paint(coat))
    b.solid("Shin" + tag, hoof, gold)
    # feathered hooves: long hair that falls from the fetlock over the hoof
    x, y = foot
    ring = [(x + .30 * np.cos(a), y + .16 + .32 * np.sin(a), 1.06) for a in np.linspace(-.25, 1.25, 7) * np.pi]
    b.put("Shin" + tag, H_.fur(low, [ring], (0, .25, -1), .80, 5, [(0, PINK), (.4, ROSE), (1, WHITE)], thick=.5, lift=1.5), studs=False)
    if tag[0] == "F":                                       # a gold plate on the shoulder
        h = np.array(hip, float)
        b.put("Leg" + tag, G.place(G.pauldron(.58, G.GOLD, ARMOUR, lames=2), h + (r[0][0] * .80 * s, -.02, .16), (s, -.15, .22)), studs=False)


def build():
    b = F.Beast("SkyUnicorn", "Rare", 7.6, 6.4)

    b.part("Body", None, "part", "breathe", (0, .2, 3.0))
    body = F.skin([
        loft([(0, -1.95, 3.00), (0, -1.45, 2.95), (0, -.65, 2.92), (0, .30, 3.02), (0, 1.10, 3.18), (0, 1.70, 3.20), (0, 2.15, 3.10)],
             [(.62, .56, .60), (.98, .78, 1.00), (1.02, .74, 1.02), (.88, .66, .82), (.90, .68, .74), (.96, .70, .72), (.56, .50, .50)], 8, square=.9),
        *both(blob((.52, -1.60, 2.95), (.48, .54, .70)), blob((.56, 1.45, 3.18), (.46, .72, .64)))], 270, .055, 2, True).paint(coat)
    b.put("Body", body)
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    for part, s in zip(("Body", "BodyGlow"), G.split(G.place(G.chest(.74, G.GOLD, ARMOUR, light=LIGHT), (0, -2.20, 3.00), (0, -1, -.05)), LIGHT)):
        b.put(part, s, studs=False)
    b.put("Body", G.strap(body, (0, 1.05, 3.18), (0, 1, 0), .34, ARMOUR, G.GOLD, .08), studs=False)
    b.part("Banner", "Body", "part", "sway", (0, 1.12, 3.78))                        # the banner it carries into the charge
    b.put("Banner", G.place(G.banner(3.0, 1.35, 1.55, ARMOUR, G.GOLD, sign=PALE), (0, 1.12, 3.70), (.66, -.75, 0), (0, .36, 1)), studs=False)

    front, hind = ((.48, .64), .32, .235), ((.54, .84), .32, .235)
    leg(b, "FL", (.80, -1.35, 2.85), (.88, -1.42, 2.20), (.90, -1.92, 1.52), (.92, -2.22), front)
    leg(b, "FR", (-.80, -1.35, 2.85), (-.88, -1.10, 2.20), (-.90, -1.12, 1.50), (-.92, -.98), front)
    leg(b, "HL", (.76, 1.45, 3.02), (.90, 1.10, 2.26), (.90, 1.98, 1.58), (.92, 1.62), hind)
    leg(b, "HR", (-.76, 1.45, 3.02), (-.90, 1.36, 2.26), (-.90, 2.44, 1.62), (-.92, 2.28), hind)

    # ---- neck: bowed for the charge
    b.part("Neck", "Body", "part", "nod", (0, -1.35, 3.35))
    line = curve([(0, -.95, 3.25), (0, -1.75, 4.00), (0, -2.55, 4.42), (0, -3.25, 4.30)], 6)
    neck = F.skin([loft(line, [(q * .80, q) for q in (1.02, .98, .88, .76, .66, .58, .52)], 8)], 130, .055, 2, True).paint(coat)
    b.put("Neck", neck)

    # ---- head
    H = E.Frame((0, -3.25, 4.26), 1.42, (36, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .20, .0))))
    head = F.skin(H(*Q.skull()), 270, .042, 1, True).paint(coat)
    E.maw(head, H, (0, 0, -1), (150, 26, 84), .6, -.42, 0)
    head.mark([window(H.at((0, -1.66, 0)), H.to((0, 1, 0)), [(-.4, .2), (.4, .2), (.4, -.3), (-.4, -.3)], size=H.k, deep=.24)], BLUSH, False)
    E.eyes(b, head, H, (.37, -.64, .18), (-.74, .67, -.04), (74, 12, 66), LIGHT, SHADE, .80, deep=.45)
    b.put("Head", head)
    plate = hull([(.10, -.02, .66), (.30, -.20, .60), (.34, -.52, .47), (.17, -.66, .46), (.14, -1.24, .33), (0, -1.46, .22), (.22, -1.05, .20), (.10, -.1, .40)], True)
    b.solid("Head", H(plate, *both(hull([(.26, -.22, .62), (.24, -.78, .44), (.56, -.42, .52), (.80, .16, .86), (.44, .06, .60), (.50, -.38, .42), (.24, -.70, .37)]))), gold)
    b.solid("Head", H(hull([(.13, -.66, .505), (.10, -1.14, .40), (0, -1.32, .32), (.10, -.68, .30), (0, -.60, .56), (0, -1.0, .49)], True)), lambda c, n: ramp(ARMOUR, .45 + .5 * n[:, 2]))      # a field of enamel in the gold
    lance, thread = Q.horn(H.at((0, -.36, .52)), (0, -.90, .44), 3.0, .29)
    b.solid("Head", [lance], lambda c, n: ramp([(0, BRONZE), (.25, GOLD), (1, WHITE)], np.linalg.norm(c - H.at((0, -.36, .52)), axis=1) / 2.6) * (1 + .10 * n[:, 2:]))
    b.solid("HeadGlow", [thread], LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(H.at((.27 * s, .14, .42))))
        b.put("Ear" + tag, F.bare(H(Q.ear() if s > 0 else flip(Q.ear()))).paint(coat), studs=False)
    a, hinge = 4, np.array((0, -.22, -.28))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    shut = H.open(hinge, a)
    jaw = F.skin(shut(Q.jaw()), 70, .035, 1, True).paint(coat)
    E.maw(jaw, H, E.floor(a), (120, 24, 84), .8, 9, 9)
    b.put("Jaw", jaw)

    # ---- mane and tail: one flame each
    b.part("Mane", "Neck", "part", "sway", (0, -2.2, 4.6))
    core = H_.volume([(0, -3.10, 4.68), (0, -2.50, 4.92), (0, -1.80, 4.72), (0, -1.05, 4.15), (0, -.55, 3.75)], [(.26, .40), (.46, .74), (.52, .84), (.46, .70), (.16, .22)], WINE)
    hair, _ = H_.mane(core, [((0, -2.95, 4.74), 7, 2.3), ((0, -2.25, 4.92), 8, 2.1), ((0, -1.50, 4.56), 5, 1.55)], FLAME, "lock", fall=-.55, end=128, seed=5, curl=.26, sway=.12, cling=.45, lift=1.3)
    b.put("Mane", hair, studs=False)
    b.part("Tail", "Body", "part", "swish", (0, 2.10, 3.30))
    hair, _, end = H_.tail([(0, 2.00, 3.35), (0, 2.65, 3.85), (0, 3.45, 3.60), (0, 4.15, 2.95), (0, 5.00, 2.95), (0, 5.55, 3.40)], .62, FLAME, "horse", seed=3)
    b.put("Tail", hair, studs=False)

    b.spot("HornTip", H.at((0, -.36, .52)) + np.array((0, -.90, .44)) * 3.0, "Head")
    b.spot("HoofL", (.78, -2.3, .1), "ShinFL")
    b.spot("HoofR", (-.78, -1.0, .1), "ShinFR")
    b.spot("Mane", (0, -1.7, 5.4), "Mane")
    b.spot("TailTip", tuple(end), "Tail")
    return b
