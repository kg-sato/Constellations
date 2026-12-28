"""ParadoxPtero, version B: a pterosaur that is here three times at once. A lance of a beak full of teeth, a crest like a sickle on its long skull, plum scales over amber hide, its
talons in front; behind every wing hang the two beats before it as wings of light. Finely cut are only its things: the breastplate with a light in it, brass pauldrons and cogs on the
wings, rings on its legs, the hand of a clock at the end of its tail, and the burst dial that turns under its feet.
    python tools/art/turn.py tools/art/beasts_form/B/ParadoxPtero.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "ParadoxPtero", "slit", 1.0, 1.05, 5.4, .07
FACE = 7.4
CLOSE = [("ShinL", 4.6, 12, 30), ("Body", 6.4, 6, 20), ("WingL", 8.0, 4, 0), ("Tail", 5.0, 14, 120)]
POSE = {"WingL": (0, -24, 0), "WingR": (0, 24, 0), "EchoL": (0, -12, 0), "EchoR": (0, 12, 0), "LegL": (18, 0, 0), "LegR": (-14, 0, 0), "Neck": (6, 0, 10), "Head": (6, 0, 14), "Jaw": (-10, 0, 0), "Tail": (0, 0, 14)}
SHADE = .75
HIDE = K.fur((255, 206, 128), (244, 134, 56), (190, 78, 48), (118, 40, 50))
PLUM = K.fur((206, 98, 112), (138, 48, 82), (90, 28, 66), (54, 16, 46))
SHELL = K.fur((255, 252, 238), (250, 232, 200), (218, 178, 138), (160, 116, 96))
AMBER, SUN, RUST, SCALE, DARK, CREAM = HIDE(), HIDE(.6), HIDE(-.8), PLUM(), PLUM(-.6), SHELL()
SICKLE = [((168, 58, 62), (132, 40, 54), (88, 24, 42)), ((250, 134, 66), (230, 98, 44), (172, 60, 40)), ((255, 208, 122), (255, 180, 90), (220, 124, 58)), ((255, 252, 236), (252, 240, 212), (214, 186, 150))]
SKIN = [((160, 54, 56), (134, 38, 52), (94, 24, 40)), ((222, 88, 48), (202, 68, 40), (146, 42, 38)), ((255, 142, 62), (242, 116, 48), (186, 72, 40)), ((255, 192, 106), (255, 166, 78), (214, 112, 54))]
ECHO = ([((96, 186, 92), (74, 158, 78), (52, 118, 62)), ((136, 226, 100), (110, 204, 84), (76, 154, 64)), ((206, 255, 146), (176, 240, 118), (124, 190, 84))],
        [((152, 214, 134), (128, 192, 116), (94, 150, 90)), ((190, 242, 152), (166, 226, 132), (122, 178, 100)), ((232, 255, 200), (212, 250, 176), (158, 206, 128))])
BONE = ((255, 254, 240), (250, 238, 212), (206, 176, 142))
SHANK = (((230, 128, 64), (206, 98, 48), (150, 60, 42)), ((255, 178, 98), (242, 146, 70), (188, 92, 48)), ((255, 220, 150), (255, 194, 112), (214, 134, 70)))
PIT, GUM = ((60, 28, 52), (42, 18, 38), (26, 10, 24)), ((166, 48, 94), (138, 34, 76), (98, 20, 54))
LIGHT = (150, 255, 96)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -2.70, 7.56)), 1.62, 15
LOOK, EYES = X.unit((.62, -.77, .10)), A((.40, -.55, .17))
TRUNK = [(-1.20, 5.52, .86, .84), (-.90, 5.14, 1.16, 1.08), (-.34, 4.76, 1.34, 1.20), (.50, 4.40, 1.10, .92), (1.35, 4.10, .82, .66), (1.95, 3.88, .48, .42)]
NECK = F.curve([(0, -.95, 5.30), (0, -1.75, 5.90), (0, -2.02, 6.75), (0, -2.45, 7.40)], 6)
TAIL = F.curve([(0, 1.6, 4.02), (0, 2.6, 3.60), (.25, 3.6, 3.55), (.65, 4.5, 4.05)], 7)
CREST = [(0, -.36, .34), (0, .26, .66), (0, .92, 1.02), (0, 1.44, 1.48), (0, 1.66, 2.04)]
ROOT, ELBOW, WRIST = A((.45, -.55, 5.05)), A((2.05, .20, 5.60)), A((3.00, -.75, 7.05))
RAYS = [[WRIST, (4.75, -.35, 8.35), (6.90, 1.05, 8.55)], [WRIST, (4.65, .45, 7.30), (6.10, 2.15, 6.65)], [WRIST, (3.95, .90, 6.10), (4.85, 2.75, 4.95)]]
INNER, EDGE = [ELBOW, (2.00, 1.20, 4.75), (2.45, 2.65, 3.75)], [ROOT, (.62, .60, 4.55), (.70, 1.75, 3.95)]
LEGS = (("L", 1, 0), ("R", -1, -.35))


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.30, -.18), 22, EYES, LOOK, .37, .21, DARK[1], keep=("Planet", "PlanetGlow"))


def head(b, clay):
    f, j = b.head, b.jaw
    blade = lambda pts, sizes, tones, part="Head", twin=False: clay.tube(part, [f.at(p) for p in pts], [(w * HEAD_K, t * HEAD_K) for w, t in sizes], W.SIDE, tones, cut=.45, twin=twin)          # noqa: E731
    # skull and lance in one piece, a lighter lip along it
    K.skull(f, AMBER, rows=[(.46, -.20, .40, .40, .32, .11), (.08, -.27, .52, .49, .36, .14), (-.32, -.24, .50, .47, .30, .12), (-.70, -.18, .39, .33, .18, .08), (-1.30, -.13, .30, .225, .10, .05), (-2.10, -.12, .15, .135, .06, .035), (-2.86, -.09, -.01, .022, .016, .006)])
    K.cheeks(f, AMBER, rows=[(-.70, (.12, .36), -.19, .06, .06), (-.26, (.12, .55), -.31, .13, .09), (.12, (.12, .58), -.35, .13, .09), (.36, (.12, .46), -.27, .08, .07)])
    K.lips(f, SUN, rows=[(-2.40, (.02, .10), -.155, -.06, .02), (-1.60, (.05, .205), -.175, -.02, .035), (-1.00, (.08, .30), -.195, .0, .045), (-.60, (.10, .41), -.235, -.05, .05), (-.36, (.10, .47), -.26, -.11, .04)], gum=GUM)
    f.add((0, -1.10, -.160), (.15, .66, .02), tone=GUM, bev=0)
    f.bar((.153, -1.05, .195), (.128, -1.31, .175), (.96, 0, .27), .030, .050, PIT, twin=True)           # on the slanting side of the lance
    W.teeth(clay, f, "HeadFace", [(.09, -2.34, -.12), (.17, -1.60, -.15), (.26, -1.00, -.17), (.35, -.62, -.21)], 7, BONE, .088, 0, start_=.03)
    W.eye(clay, f, EYES, LOOK, AMBER, DARK, PIT, None, 1.04)
    K.brow(f, SUN, ((.06, -.84, .34), (.22, -.70, .43), (.50, -.38, .54), (.76, .06, .72)), .125, .085)
    # the sickle on its skull, light along its middle; two blades below it on each side, one on the nose
    blade(CREST, ((.34, .10), (.46, .11), (.42, .10), (.27, .08), (.03, .02)), [SICKLE[0], SICKLE[1], SICKLE[2], SICKLE[3]])
    blade([(0, .08, .58), (0, .62, .86), (0, 1.12, 1.20), (0, 1.46, 1.58)], ((.03, .125), (.13, .130), (.10, .120), (.01, .05)), GLOW, "HeadGlow")
    for p, d, long, r in (((.34, .10, .20), (.55, 1, .30), .92, .16), ((.40, .16, -.10), (.60, 1, -.12), .66, .13)):
        p, d = A(p), X.unit(d)
        W.spike(clay, "Head", [f.at(p), f.at(p + d * long * .55 - (0, 0, .03)), f.at(p + d * long + (0, 0, .06))], r * HEAD_K, SICKLE[1:3], f.R @ A((0, .3, 1)), (1, .74, .10), True)
    blade([(0, -.98, .30), (0, -.84, .56), (0, -.62, .84)], ((.17, .07), (.13, .06), (.015, .015)), [SICKLE[1], SICKLE[2]])
    # the lower lance with a keel of bone
    K.jaw(j, AMBER, rows=[(-.04, -.47, -.19, .36, .33, .08), (-.50, -.43, -.205, .30, .27, .06), (-1.20, -.35, -.205, .180, .165, .04), (-2.00, -.25, -.155, .085, .080, .02), (-2.62, -.14, -.095, .016, .016, .005)])
    clay.tube("Jaw", [j.at(p) for p in ((0, -1.02, -.36), (0, -1.60, -.46), (0, -2.10, -.22))], [(.05 * HEAD_K, .035 * HEAD_K), (.14 * HEAD_K, .035 * HEAD_K), (.02, .02)], W.SIDE, CREAM, n=4)
    j.add((0, -.98, -.198), (.145, .54, .02), tone=GUM, bev=0)
    j.add((0, -.72, -.165), (.12, .40, .03), (-2, 0, 0), GLOW, part="JawGlow", bev=0)
    W.teeth(clay, j, "JawFace", [(.045, -2.20, -.17), (.115, -1.40, -.22), (.195, -.70, -.225)], 6, BONE, .085, 0, 1, start_=.03)


def body(b, clay):
    W.trunk(clay, TRUNK, (DARK, RUST, AMBER, AMBER, CREAM, CREAM))
    clay.tube("Body", [(.36, -1.40, 5.20), (.66, -1.36, 4.72), (.62, -.86, 4.10)], [(.24, .16), (.54, .36), (.26, .16)], (0, -1, -.2), SUN, twin=True)      # the keel of flight muscle
    clay.tube("Body", [(.34, -.62, 5.42), (.86, -.52, 5.30), (1.22, -.42, 5.26)], [(.40, .36), (.46, .40), (.32, .30)], (0, 0, 1), AMBER, twin=True)
    W.rows(clay, TRUNK, (4, 3, 2, 1), 10, (0, 100), 1.36, ((DARK, SCALE, SICKLE[2]),), 1, tip=.5, thick=.06)
    for i, p in enumerate(F.curve([(0, -.72, 5.95), (0, .3, 5.30), (0, 1.7, 4.50)], 5)):
        q = (1, .8, .95, .75, .85, .6)[i]
        W.spike(clay, "Body", [p - (0, 0, .24), p + (0, .22 * q, .36 * q), p + (0, .70 * q, .66 * q)], .22 * q, SICKLE[1:3], (1, 0, 0), (1, .70, .10))
    W.spine(clay, "Neck", [A((0, -.62, 5.12)), *NECK], [.90, *np.linspace(.86, .60, 7)], AMBER, RUST, CREAM, -1, .92, (.62, .17, SICKLE[1:3]), 1)
    # the tail, a whip with a rudder
    W.spine(clay, "Tail", TAIL, np.linspace(.38, .11, 8), AMBER, RUST, CREAM, 1, .94, (.46, .12, SICKLE[1:3]), 1)
    e, t = TAIL[-1], X.unit(TAIL[-1] - TAIL[-2])
    u = X.unit(A((0, 0, 1.0)) - t * t[2])
    for q in (1, -1):
        d = X.unit(t + u * q * .62)
        clay.tube("Tail", [e - t * .28, e + d * .60 + u * q * .10, e + d * 1.30], [(.12, .06), (.27, .07), (.02, .02)], np.cross(u, t), [SICKLE[1], SICKLE[2]], n=4)
    for tag, s, dy in LEGS:
        hip = A((.48 * s, 1.25, 4.00))
        W.bird_leg(clay, tag, hip, hip + (.30 * s, -.95 + dy, -.45), hip + (.34 * s, -.55 + dy, -1.50), (.86 * s, -.25 + dy), (AMBER, AMBER, SUN), SHANK, BONE, s=.92, long=1.18, w=.16, high=.33, shank=.19, lift=.92, bare=True)


def wings(clay):
    edge = ((0, 1), (.5, .76), (1, 1))
    webs, out = W.skin_wing(clay, ROOT, ELBOW, WRIST, RAYS, INNER, EDGE, SKIN, (SUN, AMBER, RUST), (BONE, BONE), 1.0, edge, nail=.12)
    for i, (a, c) in enumerate(webs[:3]):                   # the edge of the skin, repeated further in as lines of light
        for t, w in ((.86, .060), (.62, .040)):
            clay.tube("WingLGlow", [W.on_skin(a, c, t * k, u, out)[0] for u, k in ((.05, .97), (.28, .86), (.5, .76), (.72, .86), (.95, .97))], [(w, .075)] * 5, out, GLOW, twin=True, n=4)
    for x, y, z in ((-.20, -.15, .35), (.02, -.30, .22), (.20, -.35, .02)):         # the three free fingers
        p = WRIST + (x * .5, -.05, z * .4)
        W.spike(clay, "WingL", [p, p + A((x, y - .30, z + .22)) * .9, p + A((x * 1.5, y - .78, z - .10)) * .95], .15, (BONE,), (1, 0, 0), None, True)
    # the two beats before this one: whole wings of pale light, each a step further back and up
    for k in range(2):
        name, R = "Echo%s" % ("2L" if k else "L"), F.turn((0, -25 - 21 * k, 0)).T
        turned = lambda q: A([(A(p, float) - ROOT) * (.96 - .08 * k) @ R + ROOT + (0, .55 + .55 * k, .10) for p in q])       # noqa: E731, B023
        up = out @ R
        for s in (1, -1):                                   # both sides one by one: the kit knows no other side for a name like Echo2L
            part, m = name if s > 0 else name[:-1] + "R", A((s, 1, 1))
            for i, (a, c) in enumerate(webs):
                W.skin(clay, part, turned(a) * m, turned(c) * m, up * m, ECHO[k] if i < 3 else ECHO[k][:2], edge, .035, twin=False)
            front = turned(F.curve([ROOT, ELBOW, WRIST, RAYS[0][1], RAYS[0][2]], 7)) * m
            clay.tube(part + "Glow", front, [(q * (1 - .22 * k),) * 2 for q in (.06, .11, .14, .15, .14, .12, .09, .03)], (0, 1, 0), GLOW, n=4)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _hair as H, _s13_time as T
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)

    def lit(part, piece):
        still, glow = G.split(piece, LIGHT)
        put(part, still)
        if glow.q:
            put(part + "Glow", glow)
    plum = [(0, (58, 18, 52)), (.5, (112, 34, 74)), (1, (196, 84, 104))]
    y = min(clay.hit("Body", (x, 0, z), (0, -1, 0))[1] for x in (-.4, 0, .4) for z in (4.5, 4.9, 5.3))
    lit("Body", G.place(G.chest(.86, T.BRASS, plum, light=LIGHT), (0, y - .12, 5.02), (0, -1, -.12)))
    for s, tag in ((1, "L"), (-1, "R")):
        side = (lambda q: q) if s > 0 else H.mirror
        lit("Wing" + tag, side(G.place(G.pauldron(.66, T.BRASS, [(0, (90, 28, 46)), (.5, (176, 58, 44)), (1, (255, 150, 90))], 3, light=LIGHT), ROOT + (.48, -.24, .40), (.55, -.62, .60))))
        put("Wing" + tag, side(T.cog(ELBOW + (0, -.36, .02), (0, -1, .1), .36, 8, .09, T.BRASS, 0)))
    gold = X.tones("gold")
    for tag, s, dy in LEGS:                                 # a ring on each leg
        hip = A((.48 * s, 1.25, 4.00))
        k, w = hip + (.30 * s, -.95 + dy, -.45), hip + (.34 * s, -.55 + dy, -1.50)
        put("Shin" + tag, K.sleeve(k + (w - k) * .56, k + (w - k) * .76, (0, -1, .2), .26, .24, [gold[0], gold[2], gold[1], gold[2], gold[0], gold[0]], ((0, -.05), (0, .06), (.3, .10), (.7, .10), (1, .06), (1, -.05))))
    e, t = TAIL[-1], X.unit(TAIL[-1] - TAIL[-2])            # the hand of a clock
    put("Tail", T.hand(e - t * .2, t, X.unit(A((0, 0, 1.0)) - t * t[2]), 1.40, .24, T.BRASS, "spade", .5))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
