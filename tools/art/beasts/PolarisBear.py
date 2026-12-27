"""PolarisBear (Eternal): the bear that holds up the sky. It has risen to its full height in armour of polar ice, one paw at the stars, one ready to strike;
over it turns the Little Bear round the star that never moves.

MOVE: it sinks to a crouch, both paws near the ground (0.0 to 0.5 s), rises to its full height under its star (0.5 to 1.1 s), throws both arms wide and roars
(1.1 to 1.7 s), drops its arms, the ground shakes (to 2.3 s).
EFFECT: while it rises Star grows and the seven stars of Halo draw long arcs round it, as on a night photograph (255, 240, 170, thin rings, 9 studs wide, one turn in
1.2 s); at the roar a wave of ice splinters (150, 210, 255) runs out from its feet; cold breath from Mouth."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _brute as B  # noqa: E402
import _face as H  # noqa: E402
import _gear as G  # noqa: E402
import _hair as W  # noqa: E402
import _ice as I  # noqa: E402
import _insect as K  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, gem, horn, hull, loft, mix, move, star, stroke, window  # noqa: E402

NIGHT, BLUE, SKY, INK = (24, 34, 98), (46, 74, 178), (128, 178, 255), (12, 14, 50)
PALE, MUZZLE = (226, 240, 255), (150, 178, 236)
LIGHT = (255, 232, 130)
COAT = [(0, INK), (.42, NIGHT), (.78, BLUE), (1, SKY)]
RUFF = [(0, NIGHT), (.40, BLUE), (.76, SKY), (1, PALE)]
ICE = [(0, (20, 78, 178)), (.5, (72, 168, 244)), (1, (206, 242, 255))]
RIM = [(0, (120, 176, 232)), (.5, (206, 236, 255)), (1, (255, 255, 255))]
CLAW = [(0, (96, 150, 230)), (.6, (206, 236, 255)), (1, (255, 255, 255))]


def fur(c, n):
    return mix(mix(NIGHT, BLUE, np.clip(n[:, 2] * .8 + .2, 0, 1)), INK, np.clip(-n[:, 2] * .9, 0, 1))


def put(b, part, skin, both_=False):
    """gear with its lights: the light goes on the glow part of the same name"""
    solid, glow = G.split(skin, LIGHT)
    for q in (solid, G.mirror(solid))[:1 + both_]:
        b.put(part, q, studs=False)
    for q in (glow, G.mirror(glow))[:1 + both_]:
        if q.q:
            b.put(part + "Glow", q, studs=False)


def frozen(b, part, m, *paths):
    """clusters of ice that have grown out of the armour"""
    for at, tip, r in paths:
        I.grow(b, part, np.array(at) * (m, 1, 1), np.array(tip) * (m, 1, 1), r, waist=.66)


def leg(b, tag, s):
    hip, knee, hock, foot = (.95 * s, .25, 2.35), (1.35 * s, -.42, 1.45), (1.32 * s, .12, .72), (1.40 * s, -.25)
    up, low, claws = F.limb(hip, knee, hock, foot, ((.80, .92), .58, .50), (190, 280), (.1, .5), w=1.45, l=1.75, h=.60, toes=5, claw=1.25)
    b.leg(tag, hip, knee, up.paint(fur), low.paint(fur))
    b.solid("Shin" + tag, claws, Z.tone((96, 150, 230), (255, 255, 255), .5))
    b.part("Shin" + tag + "Glow", "Shin" + tag, "glow", glow=LIGHT)
    put(b, "Shin" + tag, G.place(G.greave(.72, RIM, ICE, .8, light=LIGHT), np.array(knee) + (.03 * s, -.52, -.14), (.18 * s, -1, .15), (0, .35, 1), 1.18))
    k = np.array(knee) + (0, .35, .25)
    b.put("Leg" + tag, W.fur(up, [[k + (-.5, 0, -.1), k + (.5, 0, -.1)], [k + (-.5, .1, .45), k + (.5, .1, .45)]], (0, .35, -1), .85, 4, COAT, "lock", seed=4, lift=1.2), studs=False)


def arm(b, tag, s, shoulder, elbow, wrist, down, palm):
    flesh, claws = B.hand(wrist, down, palm, s, 1.55, 5, .75, .82, False)       # a paw, no thumb
    top, low = B.arm(shoulder, elbow, wrist, (.92, .64, .72, .58), flesh, (210, 400))
    B.put(b, tag, shoulder, elbow, top.paint(fur), low.paint(fur))
    b.solid("Fore" + tag, claws, Z.tone((96, 150, 230), (255, 255, 255), .5))
    b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
    sh, e, w = (np.array(p, float) for p in (shoulder, elbow, wrist))
    # a bracer of ice round the forearm, fur that falls out behind it
    d = Z.unit(w - e)
    mid = e * .42 + w * .58
    b.put("Fore" + tag, G.strap(low, mid, d, .62, ICE, RIM, .10, 10), studs=False)
    flow = Z.unit((0, .55, -1) if d[2] < .3 else (.55 * s, .30, -1))
    side = Z.unit(np.cross(d, flow))
    rows = [[e + d * t + side * x + flow * .4 for x in (-.42, 0, .42)] for t in (.02, .42)]
    b.put("Fore" + tag, W.fur(low, rows, flow, .95, 4, COAT, "lock", seed=7, lift=1.4, drop=.5), studs=False)
    # the shoulder: plates of ice with a drift of crystals on them
    out = Z.unit((.62 * s, -.72, .42))
    put(b, "Arm" + tag, G.place(G.pauldron(1.12, RIM, ICE, 3, light=LIGHT), sh + out * .62 + (.12 * s, 0, .18), out, (-.35 * s, 0, 1)))


def build():
    b = F.Beast("PolarisBear", "Eternal", 8.0, 10.5)
    b.part("Body", None, "part", "breathe", (0, .3, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- body: a tower of muscle that leans forward, the neck like a wall
    body = F.skin([loft([(0, .30, 1.90), (0, .22, 2.6), (0, .15, 3.4), (0, .05, 4.3), (0, -.10, 5.0), (0, -.35, 5.65)],
                        [(1.05, .86, .90), (1.40, 1.05, 1.12), (1.42, 1.06, 1.12), (1.62, 1.10, 1.12), (1.52, .98, 1.02), (.92, .74, .78)], 10, (0, 1, 0), square=.9),
                   *both(blob((.98, .10, 4.85), (.78, .82, .72)), blob((.58, -.72, 4.35), (.72, .46, .62), (0, 0, 8)), blob((.95, .25, 2.45), (.72, .84, .72)), blob((.62, .85, 4.55), (.70, .46, .90))),
                   blob((0, -.55, 2.90), (1.05, .74, .95)), blob((0, .55, 5.45), (.95, .62, .62))], 560, .06, 1, True).paint(fur)
    body.mark([window((0, -1, 2.95), (0, 1, 0), [(-.86, .75), (-.55, 1.05), (.55, 1.05), (.86, .75), (.92, -.2), (.50, -.95), (-.50, -.95), (-.92, -.2)], deep=1.2)], BLUE, False, least=.05)
    b.put("Body", body)
    ground = Z.Ground(body)

    # ---- the Little Bear on its belly, wheeling down from the breastplate
    lines, stars, _ = Z.sky(ground, (.02, -1, 2.72), (0, 1, 0), [(-.70, .70, 1.6), (-.52, .36, .9), (-.28, .06, .9), (.02, -.12, 1.0), (.06, -.52, 1.0), (.56, -.46, 1.3), (.52, .0, 1.2)],
                            [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)], 1.12, .065, .21, both=False)
    b.solid("BodyGlow", lines + stars, LIGHT)

    # ---- armour: a breastplate of ice with the star, a belt, plates on the hips, a comb of ice on the back
    p = ground.hit((0, 0, 4.25), (0, -1, 0))[0]
    put(b, "Body", G.place(G.chest(1.02, RIM, ICE, light=LIGHT, bend=.34), p + (0, .02, .10), (0, -1, .10)))
    b.put("Body", G.strap(body, (0, .22, 2.12), (0, .05, 1), .34, [(0, (40, 44, 92)), (.5, (76, 84, 150)), (1, (120, 134, 204))], RIM, .11, 16), studs=False)
    for a in (180, 118, 242):
        at, out = G.spot(body, (0, .22, 2.12), (0, .05, 1), a, .34)
        b.put("Body", G.place(G.plaque([(-.36, .30), (.36, .30), (.44, -.10), (.0, -1.05), (-.44, -.10)], RIM, ICE, .08, .13, .12, .05, .5), at + out * .10 + (0, 0, -.06), out + (0, 0, -.08), size=1.0 if a == 180 else .86), studs=False)
    # ---- fur: a collar round the neck, long hair on flanks and hips
    down = lambda q, n: np.array((q[0] * .25, .10, -1))                                                            # noqa: E731
    lines_ = [[(0, 1.2, 2.10), (.95, .95, 2.05), (1.45, .35, 2.15), (1.35, -.35, 2.05)], [(.25, 1.25, 2.85), (1.10, .90, 2.90), (1.48, .20, 3.00), (1.28, -.50, 2.95)]]
    b.put("Body", W.fur(body, lines_, down, 1.15, 7, COAT, "lock", seed=3, both=True, drop=.6, lift=1.1), studs=False)

    # ---- the mantle: polar light woven into cloth, white at the hem, with the Great Bear in gold on it; it hangs from both shoulders in folds
    b.part("Cloak", "Body", "part", "breathe", (0, .85, 5.35))
    b.part("CloakGlow", "Cloak", "glow", glow=LIGHT)
    grid, high = [], (5.50, 5.05, 4.40, 3.70, 3.05, 2.50)
    for i, z_ in enumerate(high):
        line_ = []
        for j, a in enumerate(np.linspace(-84, 84, 13)):
            q = math.radians(a)
            d = np.array((math.sin(q), math.cos(q), 0))
            far = np.linalg.norm((ground.hit((0, .1, max(z_, 2.7)), d) or (np.array((1.2, .1, z_)), 0))[0] - (0, .1, max(z_, 2.7)))
            fold = .11 * i / 5 * math.cos(j * math.pi)
            line_.append(np.array((0, .1, z_ - (.34 if j % 4 == 2 else 0) * (i == 5) - .14 * abs(a) / 84 * (i > 3))) + d * (far + .14 + .10 * i / 5 + fold))
        grid.append(line_)
    grid = np.array(grid)
    b.solid("Cloak", [K.sheet(grid, .10)], lambda c, n: F.ramp([(0, (255, 255, 255)), (.16, (226, 244, 255)), (.42, (132, 206, 255)), (.80, (64, 150, 236)), (1, (40, 104, 206))], (c[:, 2] - 2.2) / 3.3) * (1 + .10 * n[:, 2:]))
    for edge in (grid[-1], grid[:, 0], grid[:, -1]):        # a border of white fur
        b.solid("Cloak", [loft(edge, [(.13, .11)] * len(edge), 5, (0, 0, 1) if edge is grid[-1] else (0, 1, 0))], Z.tone((176, 204, 240), (255, 255, 255), .7))
    dipper = [(-.98, .78, 1.3), (-.56, .62, 1.1), (-.24, .34, 1.2), (.06, .04, 1.1), (.62, .06, 1.3), (.70, -.52, 1.2), (.12, -.60, 1.1)]
    lines, stars, _ = Z.sky(Z.Ground(F.bare([K.sheet(grid, .10)])), (0, 2, 4.05), (0, -1, 0), dipper, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)], 1.12, .085, .27, both=False)
    b.solid("CloakGlow", lines + stars, LIGHT)
    b.spot("Cloak", (0, 1.9, 4.0), "Cloak")

    leg(b, "L", 1)
    leg(b, "R", -1)
    arm(b, "L", 1, (1.58, .0, 4.95), (2.90, .20, 5.55), (3.35, -.45, 7.05), (.02, -.70, .72), (0, -.72, -.70))
    arm(b, "R", -1, (-1.58, .0, 4.95), (-2.75, -.45, 4.10), (-2.75, -1.75, 3.95), (-.05, -1, .10), (.25, -.10, -1))
    frozen(b, "ArmL", 1, ((1.65, .10, 5.50), (1.95, .55, 6.65), .30), ((2.05, .05, 5.45), (2.62, .45, 6.20), .20))
    frozen(b, "ArmR", -1, ((1.65, .10, 5.50), (2.00, .55, 6.55), .30), ((2.10, .0, 5.35), (2.75, .35, 5.95), .20))

    # ---- head: a broad skull, a long heavy muzzle, roaring
    P, KK = np.array((0, -.80, 6.05)), 1.46
    h = H.placed(P, KK, (4, 0, 0))
    at = lambda *q: h((np.array([q], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, -.05)))
    b.part("HeadFace", "Head", "face")
    skull = hull([(.48, .48, .52), (.52, -.34, .60), (.74, .02, .22), (.70, -.42, .04), (.52, .42, -.36), (.48, -.50, -.26)], True)
    muzzle = hull([(.27, -.42, .40), (.21, -1.22, .22), (.28, -1.42, .14), (.34, -1.34, -.02), (.34, -1.24, -.18), (.24, -1.44, -.12), (.44, -.5, -.20)], True)
    bridge = hull([(.17, -.38, .62), (.14, -1.18, .30), (.22, -1.1, .16), (.27, -.4, .34)], True)
    brow = hull([(.08, -.56, .52), (.14, -.80, .46), (.60, -.58, .60), (.76, -.26, .62), (.70, -.40, .42), (.14, -.74, .32), (.42, -.16, .70)])
    cheek = hull([(.48, -.66, .02), (.80, -.26, .10), (.86, .02, -.24), (.62, -.48, -.32), (.42, -.36, -.12)])
    head = F.skin(h(skull, muzzle, bridge, *both(brow, cheek)), 520, .042, 1, True).paint(fur)
    H.roof(head, (150, 40, 76), lambda c, n: n[2] < -.55 and c[1] < at(0, -.45, 0)[1] and c[2] < at(0, 0, .05)[2])
    head.mark([window(at(0, -1.0, .1), (-1, 0, 0), [(-.60, .34), (.18, .22), (.42, -.10), (.30, -.42), (-.60, -.42)], size=KK)], MUZZLE, least=.0)
    head.mark([window(at(0, -1.38, .14), (0, .96, -.2), [(-.20, .12), (.20, .12), (.12, -.13), (-.12, -.13)], size=KK, deep=.34)], INK, False)
    H.eyes(b, head, at(.40, -.66, .24), (-.44, .88, -.14), LIGHT, NIGHT, INK, size=1.12, deep=.85)
    for i, z in enumerate((.04, -.14)):                     # old scars across the cheek
        head.mark(stroke(at(.7, -.25, .0), (-.95, .3, 0), [(-.30, z), (.0, z + .05), (.30, z + .15)], (.02, .10, .04), size=KK, deep=.7), SKY)
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.40, .02, .52), (.72, .06, .34), (.80, .10, .78), (.62, .06, .92), (.44, .06, .80), (.60, .26, .50)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.56 * s, .1, .45)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(fur))
    fang = both(horn([(.24, -1.27, -.09), (.26, -1.34, -.32), (.24, -1.27, -.56)], .09, 5, 3, up=(0, 1, 0), full=.45))
    b.solid("HeadFace", h(*fang, *H.teeth((.31, -1.08, -.13), (.42, -.60, -.15), 4, .17, .055), *H.teeth((.05, -1.36, -.10), (.14, -1.35, -.10), 2, .14, .045)), (252, 252, 255))
    hinge = np.array((0, -.32, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(30, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.44, -.20, -.18), (.42, -.28, -.52), (.27, -1.20, -.22), (.25, -1.26, -.36), (.18, -1.12, -.58), (.46, -.55, -.24)], True)), 150, .04, 1, True).paint(fur)
    a = math.radians(30)
    b.put("Jaw", H.roof(jaw, (150, 40, 76), lambda c, n: n @ np.array((0, -math.sin(a), math.cos(a))) > .8))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(horn([(.17, -1.16, -.26), (.17, -1.20, -.06), (.16, -1.14, .12)], .08, 5, 3, up=(0, 1, 0), full=.45)), *H.teeth((.27, -.98, -.24), (.37, -.56, -.24), 4, -.15, .05)), (252, 252, 255))
    b.solid("JawFace", open_(loft([(0, -.35, -.20), (0, -.75, -.13), (0, -1.06, -.14), (0, -1.18, -.2)], [(.22, .06), (.22, .08), (.17, .07), (.08, .03)], 6)), (236, 96, 140))
    b.solid("HeadGlow", [gem(at(0, -.55, .66), (0, -.70, .72), 4, .40, .13, .15)], LIGHT)                             # the star on its brow
    b.solid("Head", [gem(at(0, -.53, .64), (0, -.70, .72), 4, .56, .24, .11)], Z.tone((120, 176, 232), (255, 255, 255), .6))

    core = W.volume([at(0, -.05, -.05), at(0, .35, -.15), at(0, .80, -.40)], [(1.20, 1.02, 1.16), (1.44, 1.16, 1.40), (1.30, .92, 1.10)], INK)
    hair, _ = W.mane(core, [(at(0, .12, -.05), 11, 1.35, RUFF), (at(0, .60, -.25), 11, 1.5, COAT)], RUFF, "lock", fall=.7, part=.15, seed=2)
    line = [at(.50, -.10, .62), at(.84, -.10, .28), at(.90, -.10, -.14), at(.68, -.12, -.52), at(.36, -.12, -.72)]
    frame, _ = W.face(core + head, line, 5, 1.05, RUFF, seed=3, strands=0)
    b.part("Mane", "Head", "part", "ruffle", tuple(at(0, .3, 0)))
    b.put("Mane", hair, frame, studs=False)

    # ---- the tail, and the sky over it: the pole star with the Little Bear's stars on two hoops
    b.part("Tail", "Body", "part", "wag", (0, 1.15, 2.2))
    tail, _, _ = W.tail([(0, 1.0, 2.25), (0, 1.55, 2.25), (0, 1.95, 1.95)], .42, COAT, "brush", count=5, rows=())
    b.put("Tail", tail, studs=False)
    top = np.array((0, -.35, 8.55))
    b.part("Star", "Body", "part", "float", tuple(top))
    b.part("StarGlow", "Star", "glow", glow=LIGHT)
    b.solid("StarGlow", [gem(top, (0, -1, .1), 4, .92, .22, .26), gem(top, (0, -1, .1), 4, .46, .16, .22, 45)], LIGHT)
    b.solid("Star", [Z.ring(top, (0, 1, 0), .50, .10, .09, 16)], Z.tone((72, 168, 244), (255, 255, 255), .6))
    b.part("Halo", "Star", "part", "orbit", tuple(top))
    b.part("HaloGlow", "Halo", "glow", glow=LIGHT)
    tilt = Z.unit((.10, -.30, 1))
    x, y = Z.plane(tilt, (0, 1, 0))
    b.solid("Halo", [Z.ring(top, tilt, 1.55, .07, .08, 24, (0, 1, 0))], Z.tone((72, 168, 244), (255, 255, 255), .6))
    for i, (q, k) in enumerate(((10, 1.0), (52, .7), (95, .8), (150, .7), (205, 1.0), (255, .8), (312, .7))):
        o = x * math.sin(math.radians(q)) + y * math.cos(math.radians(q))
        b.solid("HaloGlow", [gem(top + o * 1.60, o, 4, .30 * k, .10 * k, .10)], LIGHT)
    b.spot("Star", top, "Star")
    b.spot("Mouth", at(0, -1.3, -.4), "Jaw")
    b.spot("PawL", (3.35, -1.2, 7.8), "ForeL")
    b.spot("PawR", (-2.8, -2.9, 3.8), "ForeR")
    return b
