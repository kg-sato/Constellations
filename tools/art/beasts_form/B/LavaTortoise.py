"""LavaTortoise, version B "all blocks": a walking volcano. The shell is a mountain of lava under four rows of scutes, every scute three terraces of basalt with a slit of light to
its neighbour; a broken crater, rivers that run over the steps, wedges of rock round the rim. Under it a snapping turtle: legs like tree trunks with folds, a hooked beak of
rock, tusks, horns of which one broke off long ago. Finely cut are only its things: crystals, spears, the lamp, the irons, the rings on its tusks.
    python tools/art/turn.py tools/art/beasts_form/B/LavaTortoise.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _soft as S  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LavaTortoise", "slit", .95, 1.0, 3.2, .10
FACE, AIM = 3.7, (0, .25, .0)
CLOSE = [("ShinFL", 4.6, 12, 50), ("Body", 7.4, 14, 140), ("Neck", 5.6, 8, 70), ("Tail", 4.4, 16, 150), ("Body", 6.4, 30, 30, (0, 0, 1.2))]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-20, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (14, 0, 0), "LegHR": (20, 0, 0), "Neck": (6, 0, 14), "Head": (8, 0, 16), "Jaw": (-10, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
HIDE = K.fur((250, 204, 140), (198, 126, 74), (134, 74, 52), (84, 42, 38))
STONE = K.fur((186, 148, 138), (100, 70, 74), (58, 38, 48), (34, 22, 30))
WARM = K.fur((206, 122, 84), (124, 62, 54), (76, 36, 40), (40, 20, 28))         # the rock near the crater
TOP, SKIN, LOW = HIDE(.40), HIDE(), HIDE(-.42)
SHIELD = ((255, 222, 168), (242, 194, 132), (190, 132, 86))
IVORY = ((255, 250, 232), (252, 238, 208), (212, 184, 146))
TUSK = (((214, 156, 106), (190, 128, 84), (140, 88, 62)), ((250, 226, 188), (240, 208, 164), (194, 154, 116)), IVORY)
GUM = ((178, 58, 44), (148, 40, 34), (102, 24, 28))
PIT = ((40, 22, 26), (30, 16, 20), (20, 10, 14))
LAVA, HOT = (255, 112, 24), (255, 214, 80)
FIRE, SUN = (LAVA,) * 3, (HOT,) * 3
METAL = ((168, 98, 26), (246, 178, 48), (255, 226, 126))
IRON = [(54, 60, 84), (206, 218, 240), (124, 136, 168), (206, 218, 240), (54, 60, 84), (54, 60, 84)]
WALL = [(2.0, 2.05, 2.25), (2.45, 2.42, 2.62), (3.1, 2.30, 2.50), (4.0, 1.86, 2.02), (5.0, 1.30, 1.40), (6.0, .84, .92)]       # height, half width, half length
P, HEAD_K, TILT, HINGE, GAPE = A((0, -4.30, 4.45)), 1.45, 4, A((0, -.28, -.22)), 24
LOOK, EYES = X.unit((.52, -.84, .12)), A((.50, -.80, .21))
LEGS = {"FL": ((1.62, -1.45, 2.15), (2.02, -1.72, 1.30), (2.04, -1.58, .80), (2.08, -1.85)), "FR": ((-1.62, -1.45, 2.15), (-2.02, -1.42, 1.30), (-2.04, -1.22, .80), (-2.08, -1.42)),
        "HL": ((1.55, 1.65, 2.15), (1.95, 1.45, 1.30), (1.97, 1.85, .80), (2.0, 1.65)), "HR": ((-1.55, 1.65, 2.15), (-1.95, 1.75, 1.30), (-1.97, 2.18, .80), (-2.0, 2.0))}
NECK = F.curve([(0, -1.75, 2.55), (0, -2.75, 2.75), (0, -3.45, 3.35), (0, -3.95, 4.15)], 6)
TAIL = F.curve([(0, 2.1, 2.2), (0, 2.85, 2.05), (0, 3.45, 1.85)], 4)
CLUB = A((0, 3.72, 1.86))


def wall(a, z, out=0.0):
    """a place on the mountain: a = degrees from the front to its left side"""
    x, y = (np.interp(z, [w[0] for w in WALL], [w[i] for w in WALL]) + out for i in (1, 2))
    return A((math.sin(math.radians(a)) * x, -math.cos(math.radians(a)) * y + .15, z))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .42, .24, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def mountain(clay):
    for z0, z1 in ((2.15, 3.05), (2.95, 3.85), (3.75, 4.65), (4.55, 5.35), (5.25, 5.95)):     # the lava inside, one sees it in the slits
        x, y = (np.interp((z0 + z1) / 2, [w[0] for w in WALL], [w[i] for w in WALL]) - .05 for i in (1, 2))
        clay.ring("BodyGlow", (0, .15, (z0 + z1) / 2), x, y, (z1 - z0) / 2, (FIRE,), 90, thick=.16, bev=0)
    for z, n, turn, wide, high, coat in ((2.62, 10, 0, .765, .455, STONE), (3.58, 8, 22.5, .815, .535, STONE), (4.60, 7, 0, .660, .545, STONE), (5.47, 5, 36, .600, .390, WARM)):
        for i in range(n):
            a = i * 360 / n + turn
            p, up = wall(a, z), wall(a, z + .3) - wall(a, z - .3)
            side = A((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
            out = X.unit(np.cross(up, side)) * -1
            out = out if out @ (p - (0, .15, z)) > 0 else -out
            g = .10 * math.sin(i * 2.4 + z)
            S.scute(clay, "Body", p + out * .06, out, up, wide * (1 + g * .3), high, (coat(-.62), coat(-.05 + g * .5), coat(.36 + g * .5)))
    # the broken rim of the crater, lava stands in it
    for i, q in enumerate((1.0, .62, .86, 1.18, .70, .94, .58, 1.10, .76)):
        a = math.radians(i * 40 + 12)
        d = A((math.sin(a), -math.cos(a), 0))
        c = A((0, .15, 5.86)) + d * .74
        clay.lock("Body", [c - (0, 0, .30), c + (0, 0, .22 * q) + d * .03, c + (0, 0, .74 * q) - d * .08], d, .31, .17, (WARM(-.3), WARM(.5)), slim=(1, .60))
    for z, r, tone, part in ((5.98, .60, FIRE, "BodyGlow"), (6.26, .42, FIRE, "BodyGlow"), (6.50, .27, SUN, "BodyGlow2"), (6.72, .13, SUN, "BodyGlow2")):
        clay.add(part, (0, .15, z), (r, r, .17), (0, 0, 25 + 40 * r), tone, bev=0)
    # rivers that run over the steps, the hottest lava in their middle, a thick drop at the end
    for a0, turn, low, w in ((-26, 24, 2.75, .30), (58, 28, 2.8, .28), (150, 24, 2.9, .28), (-104, 28, 2.9, .30)):
        z = A((6.36, *np.linspace(6.02, low, 6)))
        a = a0 + turn * np.sin(np.linspace(0, 2.6, 7))
        p = [wall(q, h, .30 if j else -.24) for j, (q, h) in enumerate(zip(a, z))]
        p.append(p[-1] - (0, 0, .30))
        o = A((math.sin(math.radians(a[3])), -math.cos(math.radians(a[3])), .55))
        r = [w * k for k in (.62, .74, .86, .72, .60, .74, .86, .40)]
        clay.tube("BodyGlow", p, [(q, .15) for q in r], o, FIRE)
        clay.tube("BodyGlow2", [q + o * .10 for q in p[:5]], [(q * k, .10) for q, k in zip(r, (.62, .58, .50, .40, .16))], o, SUN)
    # wedges of rock round the lower rim, the largest over the legs
    for i in range(12):
        a, q = i * 30 + 15, 1.15 if i % 3 else .8
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        c = wall(a, 2.32)
        clay.lock("Body", [c - d * .25, c + d * .42 * q + (0, 0, .03), c + d * .96 * q + (0, 0, .30)], (0, 0, 1), .52, .22, (STONE(-.25), STONE(.35)), slim=(1, .54))
    for i, (x, y, z, q) in enumerate(((-.50, .0, 7.45, .36), (.48, .40, 7.75, .28), (.10, -.35, 8.25, .21), (-.22, .45, 8.55, .14))):      # what it has just thrown up
        R = K.turn((24, 16 + 20 * i, 50 * i))
        for s in (1, -1):
            clay.add("Rocks", A((x, y, z)) + R @ A((0, 0, .43 * q * s)), A((.84, .78, .29)) * q, tone=STONE(.1), R=R, bev=.10 * q)
            clay.add("Rocks", A((x, y, z)) + R @ A((.10 * q, 0, .66 * q * s)), A((.52, .56, .22)) * q, tone=STONE(.35), R=R, bev=0)
        clay.add("RocksGlow", (x, y, z), A((.74, .68, .22)) * q, tone=FIRE, R=R, bev=0)


def pillar(clay, tag, h, k, w, foot):
    """a leg like a tree trunk: a heavy upper part, folds that hang over the knee, a column on a broad foot, slabs of rock on its outside"""
    L, Z, s = "Leg" + tag, "Shin" + tag, 1 if tag[1] == "L" else -1
    h, k, w, out = A(h), A(k), A(w), A((s, 0, 0))
    clay.tube(L, [h + (-.06 * s, 0, .52), h + (.06 * s, 0, .10), h * .4 + k * .6, k + (0, 0, .10), k - (0, 0, .06)], [(.60, .46), (.80, .62), (.78, .64), (.80, .66), (.66, .54)], out, [LOW, SKIN, SKIN, TOP], cut=.42)
    clay.tube(Z, [k + (0, 0, .22), (k + w) / 2, w - (0, 0, .10), A((foot[0], (foot[1] + w[1]) / 2, .26))], [(.60, .50), (.63, .53), (.60, .52), (.66, .58)], out, [LOW, SKIN, LOW], cut=.42)
    clay.paw(Z, *foot, (-.54, -.18, .18, .54), .165, SKIN, IVORY, wide=.70, long=1.15, high=1.12, hook=1.7)
    for i, (z, q) in enumerate(((.42, .82), (-.22, .66))):
        p = A((k[0] + s * (.72 - .03 * i), k[1] - .10 if i == 0 else (k[1] + w[1]) / 2, k[2] + z))
        S.scute(clay, L if i == 0 else Z, p, (s, 0, .16), (0, 0, 1), q * .78, q * .46, (STONE(-.45), STONE(.0), STONE(.38)), ((1, -.12), (1, .06), (.70, .17), (.40, .22)))


def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=SKIN, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=SKIN, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    horn = lambda q, pts, up, r, tones, slim, twin=True, part=None: clay.spike(part or q.part, [q.at(p) for p in pts], q.R @ A(up, float), r * HEAD_K, tones, slim, twin)       # noqa: E731
    # a broad skull, its cheeks, the lower jaw; the beak of rock is a piece of its own with a hook
    K.skull(f, SKIN, rows=[(.50, -.26, .46, .50, .42, .12), (.18, -.34, .60, .62, .50, .15), (-.32, -.34, .60, .60, .46, .15), (-.66, -.24, .49, .47, .34, .11), (-1.00, -.17, .43, .36, .27, .09)])
    K.cheeks(f, SKIN, "heavy", wide=1.08, high=.92)
    K.jaw(j, HIDE(.22), rows=[(-.06, -.56, -.26, .50, .52, .10), (-.50, -.54, -.27, .43, .45, .09), (-.88, -.50, -.27, .32, .34, .07), (-1.10, -.45, -.27, .21, .23, .05)])
    clay.tube("Head", [f.at(q) for q in ((0, -.84, .15), (0, -1.12, .12), (0, -1.36, .00), (0, -1.45, -.20), (0, -1.39, -.44))],
              [(h * HEAD_K, w * HEAD_K) for h, w in ((.34, .37), (.30, .30), (.22, .21), (.14, .13), (.04, .04))], (1, 0, 0), [STONE(-.15), STONE(.05), STONE(.20), STONE(.45)])
    one((0, -.58, -.20), (.25, .38, .02), (0, 0, 0), GUM, bev=0)
    two((.16, -1.12, .36), (.045, .06, .03), (16, 0, 0), PIT, bev=0)
    # the eye in its closed frame under one heavy brow
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, SKIN), SKIN, LOW, LOW, PIT, fall=-14, slant=-10, s=1.16)
    K.brow(f, TOP, ((.06, -1.06, .46), (.32, -.94, .58), (.68, -.58, .69), (1.00, -.04, .80)), .140, .115)
    # horns of basalt; the right one broke off long ago
    great, rock = F.curve([(.44, -.02, .48), (.72, .30, .92), (.76, .86, 1.20), (.62, 1.20, 1.60)], 6), (STONE(-.5), STONE(-.2), STONE(.0), STONE(.25), STONE(.6), STONE(.9))
    left, right = [f.at(q) for q in great], [f.at(A(q) * (-1, 1, 1)) for q in great]
    clay.spike("Head", left, (0, -1, .4), .200 * HEAD_K, rock, (1, .94, .78, .50, .12))
    clay.spike("Head", right[:4], (0, -1, .4), .200 * HEAD_K, rock, (1, .96, .86))
    d = X.unit(right[3] - right[2])
    clay.bar("Head", right[3] - d * .05, right[3] + d * .07, (0, -1, .4), .15, .15, IVORY)
    horn(f, ((.68, .10, .16), (.96, .28, .23), (1.16, .56, .34), (1.24, .90, .50)), (0, 0, 1), .150, (STONE(-.3), STONE(.1), STONE(.6)), (1, .72, .14))
    clay.lock("Head", [f.at(q) for q in ((0, -.62, .50), (0, -.44, .72), (0, -.18, .94))], f.R @ A((1.0, 0, 0)), .20 * HEAD_K, .11 * HEAD_K, (STONE(-.1), STONE(.4)), slim=(1, .52))
    # the tusks of a mammoth in thick sockets
    two((.54, -.66, -.14), (.17, .18, .17), (0, 0, 0), LOW, bev=.06)
    horn(f, F.curve([(.52, -.66, -.12), (.90, -.98, -.44), (1.02, -1.52, -.46), (.90, -2.02, -.10), (.74, -2.22, .40)], 7), (0, 0, 1), .170, (*TUSK[:2], TUSK[1], *(TUSK[2],) * 4), (1, .92, .76, .50, .12))
    # in the open jaw a tongue of fire; a hook that stands up at its end, thorns below
    j.add((0, -.58, -.262), (.25, .40, .02), tone=GUM, bev=0)
    clay.lock("Jaw", [j.at(q) for q in ((0, -.90, -.36), (0, -1.17, -.26), (0, -1.25, .0))], j.R @ A((0, -.6, -1)), .24, .15, (STONE(-.05), STONE(.4)), slim=(1, .60), bev=.03)
    clay.tube("JawGlow", [j.at(q) for q in ((0, -.20, -.215), (0, -.55, -.195), (0, -.92, -.235))], [(.16, .04), (.22, .05), (.07, .03)], j.R @ A((0, 0, 1.0)), SUN)
    horn(j, ((.29, -.60, -.50), (.36, -.50, -.68), (.42, -.50, -.88)), (0, 1, 0), .105, (STONE(-.1), STONE(.5)), (1, .6, .18))


def sculpt(b, clay):
    mountain(clay)
    # the body under the shell: a broad belly with a shield of plates
    for y, z, rx, rz in ((-1.42, 2.11, 1.50, .60), (.0, 2.04, 1.82, .70), (1.42, 2.11, 1.50, .60)):
        clay.ring("Body", (0, y, z), rx, rz, .76, (LOW, LOW, SKIN, LOW, SHIELD), 0, thick=.20, n=8, bev=0)
    for tag, q in LEGS.items():
        pillar(clay, tag, *q)
    # ---- the neck in one piece with its pale throat, thorns of rock on its ridge
    r = [.985, .955, .90, .845, .78, .68, .50]
    S.trunk(clay, "Neck", NECK, r, HIDE, SHIELD, (0, .5, 1))
    for i, (a, z, d, up, x) in enumerate(S.stretches(NECK, (0, .5, 1))):
        if i:
            q, p = .74 - .05 * i, (a + z) / 2 + up * r[i] * .92
            clay.spike("Neck", [p - up * .10, p + up * .26 * q - d * .06, p + up * .66 * q - d * .34 * q], d, .30 * q + .04, (STONE(-.2), STONE(.4)), (1, .62, .18))
    head(b, clay)
    # ---- a short tail with a club of rock
    S.trunk(clay, "Tail", TAIL, (.66, .58, .50, .44, .39), HIDE, SHIELD)
    clay.tube("Tail", [CLUB - (0, .52, 0), CLUB - (0, .26, 0), CLUB + (0, .22, 0), CLUB + (0, .50, 0)], [(.30, .28), (.50, .44), (.50, .44), (.26, .24)], (0, 0, 1), [STONE(-.2), STONE(.05), STONE(.2)], cut=.5)
    for d in ((1, .1, .1), (-1, .1, .1), (.62, .1, .8), (-.62, .1, .8), (0, .95, .4)):
        d = A(d)
        clay.spike("Tail", [CLUB + d * .30, CLUB + d * .78 + (0, .06, .06), CLUB + d * 1.15 + (0, .22, .14)], (0, .3, 1), .19, (STONE(-.1), STONE(.6)), (1, .62, .18))


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    put("HeadGlow", K.stone(f.at((0, -.50, .70)), f.R @ A((0, -.9, .5)), .10, HOT, (STONE(-.5)[1], STONE()[1], STONE()[0])))
    # ---- what a thousand years left on the mountain: fire crystals, the spears of heroes
    for a, z, big, n, seed in ((72, 3.05, 1.55, 6, 2), (-118, 3.6, 1.25, 5, 5), (28, 4.55, .85, 4, 7)):
        o = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), .55))
        rock, fire = G.split(G.crystals(wall(a, z, .30), o, big, [(0, (120, 24, 34)), (.5, (232, 74, 36)), (1, (255, 190, 90))], n, bed=STONE()[1], light=HOT, seed=seed), HOT)
        put("Body", rock)
        put("BodyGlow2", fire)
    put("Body", G.spear(wall(-52, 4.2, .42), (.62, .42, -.66), 2.7, wrap=(196, 44, 40)), G.spear(wall(146, 4.4, .42), (-.40, -.62, -.70), 1.9, wrap=(196, 44, 40)))
    # ---- two golden rings on each tusk
    t = F.curve([f.at(q) for q in ((.52, -.66, -.12), (.90, -.98, -.44), (1.02, -1.52, -.46), (.90, -2.02, -.10), (.74, -2.22, .40))], 20)
    for i in (6, 9):
        d = X.unit(t[i + 1] - t[i])
        ring = K.sleeve(t[i] - d * .07, t[i] + d * .07, (0, 0, 1), .215, .215, [METAL[0], METAL[1], METAL[2], METAL[0]], ((0, -.04), (0, .06), (1, .06), (1, -.04)))
        put("Head", ring, X.mirror(ring))
    # ---- a pilgrim's lamp swings from the small right horn
    at = f.at((-1.24, .88, .34))
    lamp, fire = G.split(G.place(G.lantern(.95, light=HOT), at - (0, 0, .30), (0, -1, 0)), HOT)
    put("Lamp", lamp, G.chain([at + (0, 0, .22), at - (0, 0, .32)], .26))
    put("LampGlow", fire)
    # ---- irons with torn chains on the forelegs, from those who tried to hold a mountain; a strap before the club
    for tag, s in (("FL", 1), ("FR", -1)):
        k, w = A(LEGS[tag][1]), A(LEGS[tag][2])
        c = A((w[0], (k[1] + w[1]) / 2, .86))
        put("Shin" + tag, K.sleeve(c - (0, 0, .20), c + (0, 0, .20), (0, -1, 0), .66, .70, IRON, ((0, -.05), (0, .09), (.24, .05), (.76, .05), (1, .09), (1, -.05))))
        put("Shin" + tag, X.plate(c + (0, -.76, .20), (0, -1, 0), (0, 0, -1), .20, .42, "iron", .10, .0, False, False), X.stud(c + (0, -.88, -.02), (0, -1, 0), .07, ((10, 8, 14), (24, 18, 28), (40, 30, 44))))
        p = c + (.82 * s, 0, 0)
        put("Shin" + tag, X.chain([p, p + (.16 * s, .04, -.30), p + (.22 * s, .22, -.60), p + (.28 * s, .66, -.74)][:4 if s > 0 else 3], .36, .24, .055, "iron", (1, 0, 0)))
    d = X.unit(A(TAIL[3]) - TAIL[1])
    put("Tail", K.sleeve(A(TAIL[2]) - d * .15, A(TAIL[2]) + d * .15, (0, 0, 1), .47, .47, [METAL[0], METAL[2], IRON[2], METAL[2], METAL[0], METAL[0]], ((0, -.05), (0, .08), (.25, .06), (.75, .06), (1, .08), (1, -.05))))


if __name__ == "__main__":
    S.main(sys.modules[__name__])
