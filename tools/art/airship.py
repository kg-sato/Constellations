"""airship (owner, 2026-12-25: "Something similar to pet trips" / "Build all three"): the pet airship of section 10, its crate and its pier in the hub.

  blender -b --factory-startup -t 4 -P tools/art/airship.py -- [Model ...] [check | fast] [views]
  blender -b --factory-startup -t 4 -P tools/art/airship.py -- hub [look]

The first makes assets/models/HubSoft/<Model>.glb, .json and .png (softkit: one picture a model, with its light) and says CHECK ... ok or FAULT;
`check` stops there, `fast` bakes a small picture, `views` takes pictures from all sides. The second stands pier, ship and crates in the hub where
src/server/WorldBuilder/Hub.luau puts them. Pictures: qa/airship. Into the place: tools/soft_swap.py Props <Model ...>, then tools/build_world.py Hub.

Airship1 to 3 (AirshipConfig.Levels[].Look): origin = the middle of the deck at its top, the bow at -Z, the same hull, hinges and deck spots in all
three. Parts Hull, WingL, WingR (each with an attachment Hinge: the wing beats round its Z), Glow (2 and 3); attachments of Hull: Crew1 to Crew5, a pet's
feet on the deck, looking ahead, and Crates. AirshipCrate: origin = its foot, parts Crate and Lid (attachment Hinge: it opens round its X).
HubAirshipDock: origin = the station point on the floor, its front at -Z (WorldConfig.StationCFrame)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import hub_pens as P  # noqa: E402  (its checks, and the hub in the game's light)
import softkit as K  # noqa: E402
from hub_pens import cbox, slab  # noqa: E402
from softkit import Model, bezier, lathe, plate, rbox, rounded, tube, turn, wing  # noqa: E402

OUT, QA = P.OUT, os.path.join(K.ROOT, "qa", "airship")

WOOD = ("bark", ((158, 98, 58), (206, 138, 82)))
DARK = ("bark", ((108, 66, 50), (150, 96, 64)))
PLANK = [("bark", q) for q in (((204, 144, 88), (238, 184, 120)), ((192, 132, 78), (228, 172, 108)), ((212, 154, 98), (244, 194, 132)))]
ROPE = ("ivory", ((214, 190, 146), (246, 226, 184)))
IVORY, GOLD, GOLD2, BLUE, SKY, VIOLET, CLOUD, NAVY = [(n, None) for n in ("ivory", "gold", "gold2", "blue", "sky", "violet", "cloud", "navy")]


def put(m, s, col, at=(0, 0, 0), rot=(0, 0, 0), part="Hull", keep=False):
    m.add(s, col[0], at, rot, part=part, tone=col[1], keep=keep)


def puff(m, r, box, at, u, foot, head):
    """one cushion of cloud, u = 0 at the foot of its heap and 1 at the top; kept whole: softkit throws a triangle away when its corners and its middle
    lie in other solids, which left holes between big cushions"""
    put(m, rbox(box, .27 * float(min(box)), 1), ("cloud", (P.mix(foot[0], head[0], u), P.mix(foot[1], head[1], u))), at, tuple(r.uniform(-7, 7, 3)), keep=True)


# ------------------------------------------------------------------------------------------------ the ship

SIDE = ((-12.0, .9), (-9.2, 3.0), (-5.2, 4.3), (0, 4.7), (6.0, 4.5), (11.0, 3.8))         # (z, half the width) of the deck, bow to stern
HINGE = (4.7, .5, -1.2)
CREW = ((0, 1.2, -8.6), (2.0, 0, -3.2), (-2.0, 0, -.8), (2.0, 0, 2.8), (0, 2.6, 8.9))
CRATES = (-1.9, 0, 4.0)


def half(z):
    return float(np.interp(z, [q[0] for q in SIDE], [q[1] for q in SIDE]))


def boat(k=1.0, z0=-12.0, z1=11.0, r=.8):
    """the outline (x, z) of the hull, k times as wide, squeezed between z0 and z1"""
    q = [(x * k, z0 + (z + 12) / 23 * (z1 - z0)) for z, x in SIDE]
    return rounded(q + [(-x, z) for x, z in q[::-1]], r, 2)


def cut(k, z0, z1, r=.35):
    """the same between two places of the hull"""
    zs = [z0, *[z for z, _ in SIDE if z0 + .3 < z < z1 - .3], z1]
    q = [(half(z) * k, z) for z in zs]
    return rounded(q + [(-x, z) for x, z in q[::-1]], r, 2)


def around(k, y, r, tall=1.0, inset=1.2):
    """a squared bar that runs round the hull"""
    return tube([(x, y, z) for x, z in boat(k, -12 * k ** .5, 11 * k ** .5, inset)], r, 12, tall, 60, (0, 1, 0), True, 4)


def balloon(m, seed, mid, size, e, foot, head):
    """cushions of cloud on an egg round one solid heart"""
    r = np.random.default_rng(seed)
    hx, hy, hz = size
    spots = [(0, 0, z, (hx * 1.75, hy * 1.75, hz * .62)) for z in (-hz * .5, 0, hz * .5)]
    for i, z in enumerate(np.linspace(-hz, hz, 6)):
        w = math.sqrt(max(1 - (z / hz) ** 2, 0) * .8 + .2) if abs(z) < hz * .99 else .3
        n = 7 if w > .5 else 3
        for j in range(n):
            a = math.tau * (j + .5 * (i % 2)) / n
            spots.append((hx * w * math.cos(a), hy * w * math.sin(a), z * .96, e * (.78 + .3 * w) * r.uniform(.82, 1.16)))
    low, high = mid[1] - hy, mid[1] + hy
    for x, y, z, q in spots:
        box = np.array(q if isinstance(q, tuple) else (q, q * .92, q * 1.06), float)
        u = min(max((y + mid[1] - low) / (high - low), 0), 1) ** .8
        puff(m, r, box, (mid[0] + x, mid[1] + y, mid[2] + z), u, foot, head)


def feathers(H, great, mid, arm, rim, n=(5, 4), deep=.10, wide=1.1, lean=0.0, rimw=.04):
    """softkit's wing with an arm of its own (as hub_pens.feathers): that one's outline crosses itself where it runs out"""
    p = [bezier(((.045, -.10), (-.03, .22), (.02, .56), (.20, .585), (.50, .66)), t) for t in np.linspace(0, 1, 6)]
    side = [np.array((-(b - a)[1], (b - a)[0])) / np.linalg.norm(b - a) for a, b in zip([p[0]] + p[:-1], p[1:] + [p[-1]])]

    def bone(more, thick, paint):
        d = [q * (w * .55 + more) for q, w in zip(side, (.09, .18, .21, .20, .15, .07))]
        o = [tuple((a - b) * H) for a, b in zip(p, d)] + [tuple((a + b) * H) for a, b in zip(p[::-1], d[::-1])]
        return plate(o, thick * H, .035 * H, 1).at(rot=(0, 0, -lean)), paint
    return wing(H, great, mid, None, n, deep, wide, 8, lean, rim=rim, rimw=rimw, thick=(deep, deep * 1.9, 0), fine=4) + [bone(0, deep * 2.9, arm)] + ([bone(rimw, deep * .38, rim)] if rim else [])


def wings(m, H, arm, **how):
    """a pair on the hinges, half raised as in a glide: the arm leads, the feathers trail"""
    for s, part in ((1, "WingR"), (-1, "WingL")):
        R = turn(z=s * 32) @ turn(x=-90)
        for q, paint in feathers(H, arm=arm, lean=52, **how):
            m.add(q.mirror() if s < 0 else q, paint, (s * HINGE[0], HINGE[1], HINGE[2]), R, part=part)
        put(m, rbox((2.1, 1.5, 3.2), .4), (arm, None), (s * (HINGE[0] + .15), HINGE[1], HINGE[2]), (0, 0, s * 32), part)


def on_side(z, y, k, out=0.0):
    """a place on the hull's side and the turn that makes +Z look out of it (right side)"""
    a = math.atan2(half(z + .5) - half(z - .5), 1)
    return (half(z) * k + out * math.cos(a), y, z - out * math.sin(a)), 90 + math.degrees(a)


def bird(m, col, at, k=1.0):
    """the head at the prow: a blocky eagle that looks ahead"""
    x, y, z = at
    put(m, rbox((2.1 * k, 2.0 * k, 2.5 * k), .5 * k), col, (x, y, z), (8, 0, 0))
    put(m, rbox((1.15 * k, .95 * k, 1.7 * k), .3 * k, taper=(.8, .8)), ("amber", None), (x, y - .15 * k, z - 1.75 * k), (-14, 0, 0))
    put(m, rbox((.8 * k, .8 * k, .7 * k), .22 * k), ("amber", None), (x, y - .75 * k, z - 2.35 * k), (12, 0, 0))
    for s in (1, -1):
        put(m, rbox((.3 * k, .62 * k, .55 * k), .12 * k), NAVY, (x + s * 1.02 * k, y + .3 * k, z - .55 * k))
    for i, (h, a) in enumerate(((1.7, 30), (1.9, 52), (1.5, 76))):                            # its crest
        put(m, rbox((.55 * k, h * k, .8 * k), .22 * k, taper=(.8, .6)), col, (x, y + (1.15 - .3 * i) * k, z + (.35 + .55 * i) * k), (a, 0, 0))


def hull(m, c):
    """what all three looks share: a boat of thick layers, a deck of boards, a wall with a rail, a raised bow and stern"""
    put(m, slab(boat(.54, -8.4, 8.8), -6.1, -4.7, .4, 2), c["keel"])
    put(m, slab(boat(.80, -10.2, 10.0), -5.0, -3.1, .4, 2), c["low"])
    put(m, slab(boat(1.0), -3.4, -.3, .4, 2), c["main"])
    put(m, around(1.02, -1.0, .34, 1.2), c["band"])
    put(m, slab(boat(.94, -11.4, 10.4), -.7, -.12, .1), DARK)                                 # what shows between the boards
    for i in range(7):
        x = 1.12 * (i - 3)
        z = [q for q in np.linspace(-11, 10, 85) if half(q) * .93 > abs(x) + .56]
        put(m, cbox((1.04, .4, z[-1] - z[0]), .07), c["deck"][i % 3], (x, -.2, (z[0] + z[-1]) / 2))
    put(m, around(.955, .5, .36, 2.75), c["wall"])
    put(m, around(.955, 1.62, .44, .62), c["rail"])
    put(m, slab(cut(.9, -11.2, -6.6), -.4, 1.2, .2), c["deck"][0])
    put(m, slab(cut(.9, 6.9, 10.7), -.4, 2.6, .25), c["main"])
    put(m, slab(cut(.95, 6.6, 11.0), 2.3, 2.75, .15), c["rail"])
    put(m, slab(cut(.84, 7.1, 10.5), 2.4, 2.62 + .2, .1), c["deck"][1])
    put(m, rbox((2.4, 1.3, .9), .15), c["deck"][2], (0, .6, 6.6))                              # a step up to it
    for i in range(3):                                                                         # the rail of the stern
        a = [(-3.3, 10.4), (0, 10.6), (3.3, 10.4)][i]
        put(m, rbox((.5, 1.6, .5), .12), c["rail"], (a[0], 3.4, a[1]))
    put(m, rbox((7.6, .5, .6), .16), c["rail"], (0, 4.25, 10.5))
    put(m, tube([bezier(((0, -5.9, -5.5), (0, -5.4, -10.6), (0, -2.4, -12.6), (0, 3.6, -13.6)), t) for t in np.linspace(0, 1, 7)], (.55, .62, .66, .68, .66, .62, .58), 12, 1.0, 60, (1, 0, 0), power=4), c["stem"])
    put(m, plate(rounded([(10.2, -.9), (11.9, -.7), (13.0, -2.0), (13.2, -4.4), (12.0, -5.8), (9.0, -5.6)], .5, 2), .8, .25, 2), c["stem"], (0, 0, 0), (0, -90, 0))        # the rudder
    for z in (-5.6, 5.4):                                                                      # the masts that carry the cloud
        put(m, rbox((.8, 9.4, .8), .2), c["mast"], (0, 4.6, z))
        put(m, rbox((1.3, .7, 1.3), .2), c["rail"], (0, .3, z))
    for s in (1, -1):
        for z, z2 in ((-8.0, -6.2), (-4.6, -3.6), (4.2, 3.4), (7.4, 6.0)):
            x = half(z) * .955
            put(m, tube([(s * x, 1.7, z), (s * (x * .42 + 1.5), 6.0, (z + z2) / 2), (s * 2.6, 9.6, z2)], .15, 6, 1.0, 70, (0, 0, 1)), c["rope"])


def porthole(m, z, k, y, ring, glass, part="Hull"):
    for s in (1, -1):
        (x, yy, zz), a = on_side(z, y, k)
        R = turn(y=s * a) @ turn(x=90)
        m.add(lathe([(0, -.3), (.95, -.3), (.95, .16), (.78, .3), (0, .3)], 14), ring[0], (s * x, yy, zz), R, part="Hull", tone=ring[1])
        m.add(lathe([(0, .1), (.58, .1), (.58, .38), (.42, .48), (0, .48)], 12), glass[0], (s * x, yy, zz), R, part=part, tone=glass[1])


def lantern(m, at, k=1.0):
    x, y, z = at
    put(m, rbox((1.1 * k, .35 * k, 1.1 * k), .1 * k), GOLD, (x, y, z))
    put(m, rbox((.8 * k, 1.0 * k, .8 * k), .2 * k), GOLD2, (x, y + .6 * k, z), part="Glow")
    put(m, rbox((1.15 * k, .4 * k, 1.15 * k), .12 * k, taper=(.6, .6)), GOLD, (x, y + 1.2 * k, z))


def pennant(m, col, y=17.0, z=6.5, L=4.2):
    """a little flag that streams back from the top"""
    put(m, rbox((.4, 3.4, .4), .1), GOLD, (0, y + .2, z))
    pts = [(z, y + 1.7), (z + L, y + 1.15), (z + L * .72, y + .75), (z + L, y + .2), (z, y - .1)]
    put(m, plate(rounded(pts, .2, 1), .34, .12, 1), col, (0, 0, 0), (0, -90, 0))


def Airship1():
    m = Model("Airship1", True)
    hull(m, dict(keel=DARK, low=DARK, main=WOOD, band=SKY, deck=PLANK, wall=WOOD, rail=IVORY, stem=DARK, mast=DARK, rope=ROPE))
    put(m, rbox((1.7, 1.7, 1.7), .5), IVORY, (0, 4.2, -13.7), (12, 0, 0))
    balloon(m, 4, (0, 12.0, 0), (3.0, 1.9, 7.4), 4.2, ((176, 182, 242), (212, 218, 255)), ((224, 228, 254), (255, 255, 255)))
    pennant(m, SKY, 15.6, 5.0)
    wings(m, 8.6, "ivory", great=("cloud",), mid="cloud", rim="sky")
    return m


def Airship2():
    m = Model("Airship2", True)
    hull(m, dict(keel=GOLD, low=BLUE, main=IVORY, band=GOLD, deck=PLANK, wall=BLUE, rail=GOLD, stem=GOLD, mast=IVORY, rope=GOLD2))
    bird(m, IVORY, (0, 4.6, -13.6), 1.0)
    for z in (-5.4, 4.4, 7.6):
        porthole(m, z, 1.0, -2.1, GOLD, SKY)
    balloon(m, 7, (0, 12.4, 0), (3.4, 2.2, 7.8), 4.5, ((156, 190, 252), (200, 224, 255)), ((224, 234, 255), (255, 255, 255)))
    for s in (1, -1):
        lantern(m, (s * 3.3, 4.6, 10.4))
    pennant(m, BLUE, 16.6, 5.4, 4.8)
    wings(m, 9.0, "gold", great=("sky",), mid="cloud", rim="blue", n=(6, 4), wide=1.06)
    return m


def Airship3():
    m = Model("Airship3", True)
    violet = ("violet", ((92, 62, 214), (146, 112, 250)))
    hull(m, dict(keel=GOLD, low=violet, main=("marble", None), band=GOLD, deck=[("marble", q) for q in (((228, 222, 246), (250, 246, 255)), ((214, 208, 240), (240, 234, 252)), ((234, 230, 250), (255, 250, 255)))],
                 wall=("marble", None), rail=GOLD, stem=GOLD, mast=GOLD, rope=GOLD2))
    bird(m, GOLD, (0, 4.9, -13.7), 1.15)
    put(m, around(.83, -3.3, .34, 1.2), GOLD)
    for z in (-5.4, 4.4, 7.6):
        porthole(m, z, 1.0, -2.1, GOLD, GOLD2, "Glow")
    balloon(m, 11, (0, 12.6, 0), (3.6, 2.4, 8.0), 4.7, ((196, 158, 246), (230, 206, 255)), ((250, 226, 250), (255, 255, 255)))
    for s in (1, -1):
        lantern(m, (s * 3.3, 4.6, 10.4), 1.15)
    for i, a in enumerate((-46, -23, 0, 23, 46)):                                              # the tail: a fan of feathers behind the stern
        L = 5.2 - abs(i - 2) * .5
        q = plate(rounded([(-.5, 0), (.5, 0), (1.05, L * .6), (.7, L * .93), (0, L), (-.7, L * .93), (-1.05, L * .6)], .3, 2), .5, .16, 2)
        put(m, q, (GOLD, violet)[i % 2], (.0, 1.6 + .05 * i, 10.7 + .12 * i), turn(y=a) @ turn(x=62) @ turn(y=4))
    pennant(m, violet, 17.2, 5.6, 5.2)
    wings(m, 9.4, "gold", great=("violet",), mid="cloud", rim="gold", n=(6, 4))
    return m


# ------------------------------------------------------------------------------------------------ the crate

def AirshipCrate():
    """an open box of boards with gold corners and its lid"""
    m = Model("AirshipCrate", True)
    put(m, rbox((2.5, .4, 2.5), .08), DARK, (0, .3, 0), part="Crate")
    for a in range(4):
        R = turn(y=90 * a)
        for i in range(3):
            put(m, rbox((2.3, .69, .3), .07), PLANK[(i + a) % 3], tuple(R @ (0, .57 + .74 * i, 1.24)), R, "Crate")
        put(m, rbox((2.45, 2.1, .16), .05), DARK, tuple(R @ (0, 1.32, 1.1)), R, "Crate")
        put(m, rbox((.62, 2.42, .62), .14), WOOD, tuple(R @ (1.2, 1.25, 1.2)), R, "Crate")
        put(m, rbox((.8, .52, .8), .14), GOLD, tuple(R @ (1.2, .28, 1.2)), R, "Crate")
    for s in (1, -1):                                                                          # wings on its front
        m.group(feathers(1.0, ("cloud",), "cloud", "gold2", None, (4, 0), .24, 1.2), (s * .1, 1.12, -1.46), mirror=s < 0, part="Crate")
    put(m, rbox((.5, .6, .4), .12), GOLD, (0, 1.2, -1.5), part="Crate")
    for i in range(4):
        put(m, rbox((2.9, .36, .7), .08), PLANK[i % 3], (0, 2.66, .74 * (i - 1.5)), part="Lid")
    for s in (1, -1):
        put(m, rbox((.6, .5, 3.16), .12), SKY, (s * .85, 2.7, 0), part="Lid")
    put(m, rbox((.7, .8, .3), .1), GOLD, (0, 2.5, -1.62), part="Lid")
    return m


# ------------------------------------------------------------------------------------------------ the pier

RAMP, RISE, RUN = (3.6, 4.7, 4.9), 3.5, 11.9                         # its foot on the last step, how far it climbs and reaches
BERTH = ((-2.42, 6.5, 23.7), 105)                                    # Hub.luau's AirshipBerth and
PILE = (-3.4, .7, 2.0)                                               # AirshipCrates: in the station's frame


def back(x):
    """how far the floor reaches behind the station before the balustrade: the station is turned ten degrees against it"""
    return 6.1 - .176 * x


def HubAirshipDock():
    m = Model("HubAirshipDock")
    for i in range(8):                                                                         # the deck: boards from the front to the balustrade
        z = -.95 + 1.0 * i
        x1 = min(6.8, (6.1 - z - .5) / .176)
        if x1 > -5:
            put(m, cbox((x1 + 6.8, .5, .94), .08), PLANK[i % 3], ((x1 - 6.8) / 2, .45, z))
    put(m, slab([(-6.6, -1.25), (6.6, -1.25), (6.6, back(6.6) - .4), (-6.6, back(-6.6) - .4)], -.1, .5, .05), DARK)
    put(m, rbox((13.9, .52, .5), .14), IVORY, (0, .38, -1.42))
    for i in range(4):                                                                         # steps up over the balustrade
        put(m, rbox((4.0 - .1 * i, 1.4 + i, 4.95 - .06 * i - (1.45 + .85 * i)), .12), (PLANK[i % 3]), (3.6, (.35 + 1.75 + i) / 2 - .05 * i, (4.95 - .06 * i + 1.45 + .85 * i) / 2))
    a = math.degrees(math.atan2(RISE, RUN))
    R, L = turn(x=-a), math.hypot(RISE, RUN)

    def on(x, y, s):                                                                           # a place on the ramp: across, over its boards, along it
        return tuple(np.array(RAMP) + R @ np.array((x, y, s)))
    for i in range(12):
        put(m, cbox((4.1, .34, L / 12 - .07), .07), PLANK[(i + 1) % 3], on(0, -.17, L / 12 * (i + .5)), R)
    for s in (1, -1):
        put(m, rbox((.5, .6, L - .3), .12), DARK, on(s * 1.45, -.5, L / 2 + .1), R)
        tops = []
        for j, q in enumerate((.35, 4.3, 8.3, L - .35)):
            x, y, z = on(s * 2.2, 0, q)
            put(m, rbox((.6, 2.6, .6), .14), WOOD, (x, y + .7, z))
            put(m, rbox((.8, .6, .8), .2), GOLD, (x, y + 2.1, z))
            tops.append((x, y + 1.6, z))
        for p, q in zip(tops, tops[1:]):                                                       # ropes that sag from post to post
            put(m, tube([bezier((p, tuple((np.array(p) + q) / 2 - (0, 1.1, 0)), q), t) for t in np.linspace(0, 1, 6)], .16, 6, 1.0, 70, (1, 0, 0)), ROPE)
        for z in (10.6, 15.2):                                                                 # legs that stand on a cloud in the open air
            y = RAMP[1] + (z - RAMP[2]) * RISE / RUN - .75
            put(m, rbox((.9, y + 4.6, .9), .18), WOOD, (3.6 + s * 1.45, (y - 4.6) / 2, z))
    r = np.random.default_rng(3)
    for x, y, z, e in ((3.6, -4.8, 13, (6.4, 3.6, 7.0)), (.9, -4.4, 11.8, 3.2), (6.4, -4.5, 11.9, 3.3), (.6, -4.8, 15.0, 3.6), (6.8, -4.6, 14.9, 3.5), (3.4, -3.9, 17.0, 3.2), (3.8, -4.0, 11.4, 2.8),
                       (2.2, -6.6, 13.6, 3.8), (5.2, -6.8, 12.8, 3.6), (3.8, -8.1, 13.4, 2.8), (-1.0, -5.2, 13.2, 2.2), (8.6, -5.3, 13.4, 2.3)):
        puff(m, r, e if isinstance(e, tuple) else (e, e, e), (x, y, z), min(max((y + 8) / 4.6, 0), 1), ((164, 170, 236), (204, 210, 252)), ((214, 220, 252), (255, 255, 255)))
    x, z = PILE[0], 6.1                                                                        # the winged anchor, the sign of the harbour
    put(m, rbox((3.0, 1.0, 1.3), .2), IVORY, (x, 1.1, z))
    put(m, rbox((1.0, 6.4, .8), .22), GOLD, (x, 4.7, z))
    arc = [(x + 2.6 * math.sin(t), 4.5 - 2.6 * math.cos(t), z) for t in np.linspace(-1.35, 1.35, 11)]
    put(m, tube(arc, [.34, .42, .48, .52, .55, .56, .55, .52, .48, .42, .34], 10, .8, 60, (0, 0, 1), power=3.5), GOLD)
    for s in (1, -1):
        put(m, plate(rounded([(-.75, -.4), (.75, -.4), (0, 1.35)], .16, 2), .8, .2, 1), GOLD, (x + s * 2.62, 4.2, z), (0, 0, s * 6))
    put(m, rbox((3.7, .62, .62), .2), GOLD2, (x, 6.9, z))
    ring = [(x + .85 * math.sin(t), 8.75 + .85 * math.cos(t), z) for t in np.linspace(0, math.tau, 17)[:-1]]
    put(m, tube(ring, .27, 8, 1.0, 70, (0, 0, 1), True), GOLD2)
    for s in (1, -1):
        m.group(feathers(2.9, ("cloud",), "cloud", "cloud", "sky", deep=.14), (x + s * .3, 7.0, z - .1), part="Hull", mirror=s < 0)
    return m


# ------------------------------------------------------------------------------------------------ files

MADE = {f.__name__: f for f in (Airship1, Airship2, Airship3, AirshipCrate, HubAirshipDock)}
BAKE = dict(faint=.6, way=[(.4, -1, .6), (-.4, -1, .6), (.4, -1, -.6), (-.4, -1, -.6)], soft=34.0, below=.7, full=.74)
GLOW = (255, 206, 96)


def attachments(name):
    """[{ name, part, at }], in the model's own space"""
    def row(n, part, at):
        return {"name": n, "part": part, "at": list(at)}
    if name == "AirshipCrate":
        return [row("Hinge", "Lid", (0, 2.5, 1.4))]
    if not name.startswith("Airship"):
        return []
    return [row("Crew%d" % (i + 1), "Hull", q) for i, q in enumerate(CREW)] + [row("Crates", "Hull", CRATES), row("Hinge", "WingR", HINGE), row("Hinge", "WingL", (-HINGE[0], *HINGE[1:]))]


SIDES = {"front": (0, .12, -1), "side": (1, .12, 0), "behind": (0, .12, 1), "above": (.25, 1, .3), "three": (.75, .42, -.8), "under": (.6, -.5, .8)}


def views(m, png):
    K.views(m, png, QA, tuple(SIDES.values()), -1 if m.name == "HubAirshipDock" else 1, .92, (640, 560))
    for i, n in enumerate(SIDES):
        os.replace(os.path.join(QA, "%s_%d.jpg" % (m.name, i)), os.path.join(QA, "%s_%s.jpg" % (m.name, n)))


def in_hub(look):
    """pier, ship and crates where Hub.luau and AirshipDock put them"""
    P.hub(["PlotFence"] * 8, ["Workshop"] * 8, True, QA)
    h = P.Hub()
    a = 10.0
    s = np.array((101.5, 1.95, -101.46))
    Y = 180 - a                                                      # StationCFrame east of the pad: its front looks south and ten degrees west
    f = turn(y=Y)

    def place(name, at, yaw, png=True):
        p = os.path.join(OUT, name + ".glb")
        h.put(p, tuple(s + f @ np.array(at)), Y + yaw, png=os.path.join(OUT, name + ".png") if png else None)
    place("HubAirshipDock", (0, 0, 0), 0)
    place("Airship%d" % look, *BERTH)
    for i, q in enumerate(((-1.72, 0, -1.72), (1.72, 0, -1.72), (-1.72, 0, 1.72), (1.72, 0, 1.72), (-1.7, 2.95, .2), (1.7, 2.95, 1.2))):
        place("AirshipCrate", tuple(np.array(PILE) + q), (2, -3, -2, 3, -9, 7)[i])
    bp = os.path.join(K.ROOT, "assets", "models", "HubProps")
    for x in (62, 103):
        h.put(os.path.join(bp, "HubGroundRail.glb"), (x, 1.95, -109.3))
    h.put(os.path.join(bp, "HubSkyTree.glb"), (62.68, 1.95, -87.67), 170)
    h.put(os.path.join(K.ROOT, "assets", "models", "Vox", "RomanColumn.glb"), (74, 2, -101), 45)
    for n, eye, at in (("walk", (84, 11, -82), (103, 7, -114)), ("front", (98, 9, -84), (103, 8, -118)), ("out", (140, 22, -160), (104, 4, -114)), ("spawn", (0, 10, -33), (90, 8, -112))):
        K.shoot(os.path.join(QA, "hub_%s.jpg" % n), eye, at, 50, (1280, 640))


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    fast = "fast" in args
    if "hub" in args:
        in_hub(int(next((a for a in args if a.isdigit()), 1)))
        return
    for n in [a for a in args if a in MADE] or MADE:
        K.scene()
        m = MADE[n]()
        m.objects()
        P.report(m)
        P.check(m)
        if "check" in args:
            continue
        png = os.path.join(OUT, n + ".png")
        K.bake(m, png, **BAKE, **(dict(size=512, samples=64) if fast else {}))
        if "views" in args:
            views(m, png)
        rows = [(part or n, o, {"kind": "glow", "color": GLOW} if part == "Glow" else {"kind": "paint"}) for part, o in K.split(m, "")]
        K.export(os.path.join(OUT, n), rows, attachments=attachments(n))


if __name__ == "__main__":
    main()
