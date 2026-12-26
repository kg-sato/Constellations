"""hub_portal (owner, 2026-12-26: "For the trianing sections model, upgrade that aswell, the teleporter doesnt look great and isnt creative enough"): where the
training begins, in front of every pet pen, in its five looks, and the pen's own sign. The flight coach: a dragon who lies round a whirl of wind he keeps
blowing, looks over its top, flying goggles on his forehead, and waits for his pupil. He grows up with the pen owner's levels
(WorldConfig.Train.Stages): Workshop = a hatchling with half his egg on his head; WorkshopQuarter = horns, a red scarf, windsocks; WorkshopHalfway =
golden horns and fins, a mane of cloud; WorkshopThreeQuarter = four wings, antlers, whiskers, a golden belly; WorkshopMaxed = golden
all over, violet horns and plates, a gem, a rainbow of feathers. The stone ring before him is in git (665798f7).
    blender -b --factory-startup -t 4 -P tools/art/hub_portal.py -- [Workshop|WorkshopQuarter|WorkshopHalfway|WorkshopThreeQuarter|WorkshopMaxed|WorkshopFlyers|PenSign]
        [views] [fast] | -- swirl | -- row
writes assets/models/HubSoft/<Look>.glb, <Look>Film.glb (.json, one picture <Look>.png for both), WorkshopFlyers, PenSign and WorkshopSwirl.png (swirl);
`python tools/soft_swap.py Props [Model ...]` installs them, `python tools/build_world.py Plots` puts them into the pens. "views" and "row" render to
qa/train_1226, "fast" bakes a rough picture.

In the game's axes, in studs: the origin is the middle of the ring's foot on the lawn, its front (-Z) looks at the plaza. <Look> = the main mesh, Glow (a thin
light round the opening), Swirl (the wind, a funnel PenStations turns), Head and Lids (his closed eyes: they turn about the attribute Neck) and WingL,
WingR (about Hinge). <Look>Film = the same in the pieces of the upgrade films (Cine/WorkshopFilm): what stands still (the steps, the poles), Stone1.. (his body,
by number from its top clockwise), Head, Lids, Shell (the first look's egg), and on each side (L = -x) Plinth (clouds), Cap (the wing's arm and short feathers), Quill1.. (its great feathers,
which open and close; RootX, RootY = where they turn, from the wing's joint, Turn = degrees up as built) and Low (the second wing). The model's attributes:
Ring = the height of its middle and the radius it is open, Outer = the ring's own, Hinge and LowHinge = the right wings' joints, Neck = the head's, Crown = the
top of his head, where the films let the player stand. WorkshopFlyers = the paper plane and the bird the whirl draws in (PenStations copies them), nose to -Z.
PenSign = the board at the pen's gate that sells Pen Income: origin = the middle between its posts on the floor, front -Z, Board = the size of its face."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import softkit as K  # noqa: E402
from softkit import GREAT, Model, Solid, ball, bezier, hoop, lathe, loft, plate, rbox, rounded, tube, turn, wing  # noqa: E402
from wind_set import heap  # noqa: E402

OUT = os.path.join(K.ROOT, "assets", "models", "HubSoft")
QA = os.path.join(K.ROOT, "qa", "train_1226")

# the hub's sun bleaches what is near white: marble and feathers a shade darker than in the valley, so that their edges show from both sides
K.PAINT["stone"] = {**K.PAINT["marble"], "foot": (180, 184, 209), "head": (208, 209, 222), "veins": .2}
K.PAINT["down"] = {**K.PAINT["cloud"], "foot": (188, 197, 232), "head": (220, 225, 238)}

K.PAINT["azure"] = {**K.PAINT["blue"], "foot": (34, 118, 238), "head": (92, 172, 255)}
K.PAINT["iris"] = {**K.PAINT["violet"], "foot": (82, 96, 238), "head": (142, 158, 255)}
K.PAINT["baby"] = {**K.PAINT["sky"], "foot": (52, 150, 248), "head": (118, 204, 255)}
K.PAINT["royal"] = {**K.PAINT["violet"], "foot": (104, 58, 226), "head": (158, 108, 255)}
K.PAINT["cream"] = {**K.PAINT["ivory"], "foot": (240, 214, 170), "head": (252, 236, 204), "shade": K.WARM}
K.PAINT["bone"] = {**K.PAINT["ivory"], "foot": (236, 212, 176), "head": (246, 238, 222)}
K.PAINT["mint"] = {**K.PAINT["leaf"], "foot": (26, 196, 140), "head": (104, 236, 170)}
K.PAINT["rose"] = {**K.PAINT["bloom"], "foot": (250, 84, 160), "head": (255, 142, 200)}
K.PAINT["lens"] = {**K.PAINT["water"], "foot": (60, 190, 255), "head": (190, 244, 255)}
K.PAINT["strap"] = {**K.PAINT["bark"], "foot": (104, 58, 40), "head": (146, 88, 58)}

# c = the height of the ring's middle, inner and outer = its radii, deep = its depth; wing = (where on the ring, degrees from its top; height; lean);
# glow = the light round the opening and of the string in the films (Neon comes out far brighter than its colour: sky blue, gold, pink); steps = (half as
# wide, top, front, back); heap = (x, y, z, size) of the clouds on the right, the left ones mirror them; skin, belly, fin, horn = his paints, great = his
# great feathers', size = his head's, spike = his fins' height
LOOKS = {
    "Workshop": dict(c=4.7, inner=2.9, outer=4.3, deep=2.1, wing=(60, 4.9, -8), great=("sky",), glow=(80, 126, 142), skin="baby", belly="cream", fin="azure", horn="bone", size=1.12, spike=.62,
                     steps=((2.7, .42, -3.2, 1.3), (2.2, .95, -2.35, 1.0)),
                     heap=((3.2, .9, -1.25, 1.9), (4.35, .8, -.3, 2.0), (3.75, 2.05, .25, 1.6), (4.9, .6, 1.2, 1.4), (2.8, .75, 1.4, 1.7))),
    "WorkshopQuarter": dict(c=5.05, inner=3.12, outer=4.62, deep=2.25, wing=(58.5, 5.9, -7), great=("azure",), glow=(92, 128, 142), skin="azure", belly="cream", fin="gold2", horn="bone", size=1.16, spike=.8,
                            steps=((2.85, .46, -3.25, 1.38), (2.3, 1.02, -2.4, 1.1)),
                            heap=((3.35, .95, -1.3, 2.0), (4.6, .85, -.2, 2.1), (3.95, 2.25, .3, 1.75), (5.1, .6, 1.3, 1.4), (2.9, .8, 1.5, 1.8), (4.75, 2.1, 1.1, 1.2))),
    "WorkshopHalfway": dict(c=5.4, inner=3.35, outer=4.95, deep=2.4, wing=(57, 6.9, -7), great=("sky", "azure"), glow=(142, 126, 84), skin="iris", belly="cream", fin="gold", horn="gold2", size=1.24, spike=1.0, mane=True,
                            steps=((3.0, .5, -3.3, 1.45), (2.4, 1.1, -2.45, 1.2)),
                            heap=((3.5, 1.0, -1.35, 2.1), (4.8, .95, -.2, 2.25), (4.2, 2.5, .3, 1.9), (5.3, .65, 1.4, 1.5), (3.05, .9, 1.6, 1.9), (4.95, 2.35, 1.1, 1.35))),
    "WorkshopThreeQuarter": dict(c=5.85, inner=3.58, outer=5.25, deep=2.5, wing=(55.5, 7.7, -7), great=("violet", "iris"), glow=(142, 112, 100), low=(104, 3.7, 16), skin="royal", belly="gold2", fin="gold", horn="gold2", size=1.32, spike=1.2, mane=True,
                                 steps=((3.2, .5, -3.32, 1.52), (2.65, 1.1, -2.5, 1.35)),
                                 heap=((3.7, 1.05, -1.4, 2.2), (5.0, 1.0, -.1, 2.4), (4.35, 2.7, .4, 2.0), (5.5, .7, 1.5, 1.5), (3.2, .95, 1.65, 2.0), (5.2, 2.5, 1.2, 1.45))),
    "WorkshopMaxed": dict(c=6.3, inner=3.8, outer=5.6, deep=2.65, wing=(54, 8.8, -8), great=("rose", "gold2", "mint", "sky", "iris", "violet"), glow=(142, 96, 134), low=(105, 4.3, 16), skin="gold2", belly="cream", fin="rose", horn="royal", size=1.42, spike=1.45, mane=True,
                          steps=((3.4, .46, -3.32, 1.6), (2.9, .95, -2.8, 1.45), (2.4, 1.45, -2.15, 1.3)),
                          heap=((3.95, 1.1, -1.4, 2.35), (5.05, 1.05, -.1, 2.5), (4.6, 2.9, .4, 2.1), (5.6, .7, 1.6, 1.5), (3.35, 1.0, 1.7, 2.1), (5.4, 2.7, 1.3, 1.6))),
}


def spot(L, a, r):
    """the point of the ring at `a` degrees from its top, clockwise, r from its middle"""
    a = math.radians(a)
    return np.array((r * math.sin(a), L["c"] + r * math.cos(a), 0))


def stone(R, w, d, a0, a1, r=.2, n=5):
    """a block of a ring from a0 to a1 degrees, R = the radius of its middle, w wide along it, d deep, all of its edges round"""
    rings = []
    end = [(r * (1 - math.cos(t)), r * (1 - math.sin(t))) for t in (0, math.pi / 4, math.pi / 2)]        # how far from its end, how much smaller there
    stops = [(a0 + math.degrees(s / R), e) for s, e in end]
    a, b = stops[-1][0], a1 - math.degrees(r / R)
    stops += [(a + (b - a) * i / n, 0) for i in range(1, n)] + [(a1 - math.degrees(s / R), e) for s, e in end[::-1]]
    for t, e in stops:
        u, v, t = w / 2 - e, d / 2 - e, math.radians(t)
        rings.append([((R + p) * math.sin(t), (R + p) * math.cos(t), z) for p, z in rounded([(-u, -v), (u, -v), (u, v), (-u, v)], max(r - e, .02), 1 if r < .2 else 2)])
    s = loft(rings, 50)
    return s if K._volume(s) > 0 else Solid(s.v, [q[::-1] for q in s.f], 50)


def fin(h, w, t):
    """a fin on his back: a fat leaning tooth, h high from its foot at 0"""
    return plate(rounded([(-.5 * w, -.35), (.5 * w, -.35), (.42 * w, .25 * h), (-.02 * w, h), (-.3 * w, .92 * h), (-.52 * w, .3 * h)], .16, 1), t, .14, 1)


def eggshell(r, h, n=16):
    """the upper half of an egg, hollow, with a jagged edge"""
    prof = [(0, h - .16), (.62 * r, .78 * h - .12), (.9 * r, .42 * h), (.93 * r, 0), (r, 0), (.99 * r, .45 * h), (.68 * r, .83 * h), (.34 * r, .96 * h), (0, h)]
    s = lathe(prof, n, 40)
    a = np.round(np.arctan2(s.v[:, 0], s.v[:, 2]) / math.tau * n).astype(int)
    s.v[:, 1] += np.where(s.v[:, 1] < .02, np.where(a % 2 == 0, .24, -.26), 0)
    return s if K._volume(s) > 0 else Solid(s.v, [q[::-1] for q in s.f], 40)


HEAD_TILT = 14                                                      # degrees he looks down at his pupil


def neck(L):
    """where his head turns, and the top of it as he looks ahead"""
    return np.array((0, L["c"] + L["outer"] - .62, -.42))


def head(m, name, L):
    """his head: skull, snout, an open laughing mouth, big eyes, ears, goggles on his forehead, and what he has grown so far"""
    k, skin, horn, belly, grown = L["size"], L["skin"], L["horn"], L["belly"], list(LOOKS).index(name)
    T, at = turn(-HEAD_TILT), neck(L)

    def put(s, paint, pos=(0, 0, 0), rot=(0, 0, 0), part="Head", tone=None):
        R, p = T @ turn(*rot), at + T @ (np.array(pos, float) * k) + AWAY.get(part, (0, 0, 0))
        m.items.append(dict(s=Solid(s.v * k @ R.T + p, s.f, s.soft), paint=paint, part=part, up=T @ np.array((0, 1.0, 0)), keep=False, tone=tone))
    put(rbox((2.7, 2.35, 2.1), .6, 2), skin, (0, 1.5, .1))
    put(rbox((1.0, .9, 1.0), .3), skin, (0, .15, .35))               # his neck
    put(rbox((2.15, .84, 1.3), .4, 2), skin, (0, 1.0, -1.1))         # the snout, short and low: his pupil looks up at him and must see his eyes
    put(rbox((1.75, .5, 1.12), .22, 1), "cream", (0, .1, -.92), (-13, 0, 0))                                              # the lower jaw
    put(rbox((1.5, .6, .9), .2), "red", (0, .48, -.86), (-6, 0, 0), tone=((120, 14, 40), (170, 30, 60)))
    put(rbox((.86, .22, .84), .1), "rose", (0, .4, -1.06), (-13, 0, 0))
    for s in (1, -1):
        put(rbox((.22, .3, .2), .09), "bone", (s * .7, .56, -1.58))                                                    # two teeth
        put(rbox((.24, .16, .14), .06), "ink", (s * .36, 1.2, -1.72))                                                  # nostrils
        look_ = (-4, s * -9, 0)
        put(rbox((1.02, 1.24, .5), .4, 2), "cloud", (s * .68, 1.98, -.98), look_, tone=((226, 234, 250), (255, 255, 255)))
        put(rbox((.7, .92, .2), .3, 1), "ink", (s * .58, 1.95, -1.2), look_)
        put(rbox((.5, .34, .1), .15, 1), "azure", (s * .57, 1.72, -1.28), look_)                                        # the light in his eye
        put(rbox((.28, .32, .1), .12, 1), "cloud", (s * .7, 2.17, -1.29), look_, tone=((255, 255, 255), (255, 255, 255)))
        put(rbox((1.12, 1.34, .62), .44, 2), skin, (s * .68, 1.98, -1.02), look_, part="Lids")                           # his closed eyes
        put(rbox((.8, .11, .1), .05), "ink", (s * .66, 1.66, -1.33), look_, part="Lids")
        put(rbox((.56, .34, .24), .11), "rose", (s * 1.14, 1.06, -.86), (0, s * -38, 0))                                 # cheeks
        for size, deep, paint in (((0, -.3, .85, -.14, 1.7, .62, .85, .68, .1, .42), .32, skin), ((.2, -.12, .82, 0, 1.4, .52, .8, .52, .2, .26), .46, belly if belly != "cream" else "rose")):
            ear = rounded([size[i:i + 2] for i in range(0, 10, 2)], .1, 1)
            put(plate([(x * s, y) for x, y in (ear if s > 0 else ear[::-1])], deep, .1, 1), paint, (s * 1.16, 1.75, .3), (0, s * 24, 0))
    # goggles on his forehead, or on the egg he still wears
    egg = name == "Workshop"
    if egg:
        back, foot = turn(3, 0, 5), np.array((0, 2.5, .1))
        put(eggshell(1.6, 1.6), "bone", foot, (3, 0, 5), part="Shell", tone=((226, 224, 236), (244, 242, 246)))
        for a, h, e in ((20, 1.25, .46), (75, .5, .42), (-60, .9, .5), (150, .75, .55), (-150, .45, .46), (-105, .3, .4), (0, 1.55, .3)):
            q = 1.6 * np.interp(h / 1.6, (0, .45, .83, .96, 1), (.99, .96, .66, .33, .1)) - .08
            put(ball((e, e, e), 10, 6), "sky", foot + back @ (q * math.sin(math.radians(a)), h, -q * math.cos(math.radians(a))), part="Shell")
        gy, gz, tip, r = 3.36, -1.36, 20, .56
        put(hoop([(1.46, -.17), (1.67, -.17), (1.64, .17), (1.46, .17)], 28, 40).at(rot=(90, 0, 0)), "strap", foot + back @ (0, .72, 0), (3, 0, 5))
    else:
        gy, gz, tip, r = 2.86, -.72, 50, .58
        band = rounded([(-1.4, -1.05), (1.4, -1.05), (1.4, 1.2), (-1.4, 1.2)], .62, 3)
        put(plate(band, .36, .1, 1).at(rot=(90, 0, 0)), "strap", (0, 2.45, .08), (10, 0, 0))
    metal = "gold2" if grown > 1 else "steel"
    for s in (1, -1):
        rim = lathe([(0, -.22), (.84 * r, -.22), (r, -.12), (r, .12), (.84 * r, .24), (.66 * r, .24), (.62 * r, .1), (0, .1)], 18, 40).at(rot=(-90, 0, 0))
        put(rim, metal, (s * (r + .02), gy, gz), (tip, 0, 0))
        put(ball((1.34 * r, 1.34 * r, .34), 14, 6), "lens", np.array((s * (r + .02), gy, gz)) + turn(tip) @ (0, 0, -.12), (tip, 0, 0))
        put(rbox((.26, .12, .1), .05), "cloud", np.array((s * (r + .02) + .12, gy, gz)) + turn(tip) @ (0, .14, -.3), (tip, 0, 25), tone=((255, 255, 255), (255, 255, 255)))
    put(rbox((.34, .22, .28), .08), metal, (0, gy, gz), (tip, 0, 0))
    # horns, and the crest between them
    if not egg:
        far = {"WorkshopQuarter": .85, "WorkshopHalfway": 1.45, "WorkshopThreeQuarter": 2.0, "WorkshopMaxed": 2.5}[name]
        for s in (1, -1):
            way = [bezier(((.86, 2.3, .55), (1.1, 2.4 + .7 * far, .75), (1.15 + .72 * far, 2.4 + .55 * far, .95), (1.05 + .62 * far, 2.45 + 1.1 * far, .8)), t) * (s, 1, 1) for t in np.linspace(0, 1, 9)]
            put(tube(way, [.36 * (1 - .82 * (i / 8) ** 1.4) + .02 for i in range(9)], 10, 1, 60, power=2.6), horn)
            for t in ((.3,) if far < 1 else (.22, .4)):
                p, q = way[int(t * 8)], way[int(t * 8) + 1]
                put(tube([p, p + (q - p) * .55], .39 * (1 - .82 * t ** 1.4) + .02, 10, 1, 40, power=2.6), "gold" if horn == "gold2" else "amber")
            if far >= 2:                                             # a second point on each
                a = way[4]
                put(tube([a, a + np.array((s * .42, .12, -.1)), a + np.array((s * .72, .5, -.1))], [.24, .17, .05], 8, 1, 60), horn)
                put(tube([(s * .8, 1.0, -1.5), (s * 1.5, .85, -1.95), (s * 2.1, 1.2, -1.9), (s * 2.6, 1.8, -1.6)], [.12, .11, .08, .03], 8, 1, 70), "gold2")   # whiskers
    if L.get("mane"):                                               # a mane of cloud
        r = np.random.default_rng(5)
        for i, (x, y, z, e) in enumerate(((1.45, 2.5, 1.0, 1.0), (1.72, 1.4, .95, 1.1), (1.45, .45, .85, 1.0), (0, 2.8, 1.05, 1.1), (.78, 2.85, .95, .85), (0, 1.6, 1.4, 1.4), (.85, .9, 1.3, 1.2))):
            for s in (1, -1) if x else (1,):
                put(rbox(np.array((e, e, e)) * r.uniform(.94, 1.08, 3), .27 * e), "cloud", (s * x, y, z), tuple(r.uniform(-12, 12, 3)), tone=((186, 198, 240), (222, 228, 246)))
    if name == "WorkshopMaxed":                                     # the gem on his forehead
        o = [(0, -.44), (.34, .05), (0, .6), (-.34, .05)]
        put(plate(rounded([(x * 1.35, y * 1.3) for x, y in o], .08, 1), .3, .1, 1), "gold", (0, 3.02, -1.06), (12, 0, 0))
        put(plate(rounded(o, .05, 1), .56, .14, 1), "lens", (0, 3.02, -1.08), (12, 0, 0))


def crown(L, name):
    """the top of his head over the floor, right behind his goggles"""
    return float(neck(L)[1] + L["size"] * (4.2 if name == "Workshop" else 2.68) * math.cos(math.radians(HEAD_TILT)))


SOCKS = ("red", "gold2", "mint")


def windsocks(m, h, n):
    """a mast with n striped socks that the whirl draws in"""
    x, z, s = -5.6, -2.45, -1
    m.add(tube([(x, -.1, z), (x, h, z)], .13, 10, 1, 40), "down")
    m.add(rbox((.62, .4, .62), .14), "gold", (x, .1, z))
    m.add(ball((.4, .4, .4), 10, 6), "gold2", (x, h + .12, z))
    for j in range(n):
        a, big = np.array((x, h - .5 - 1.45 * j, z)), 1.2 - .14 * j
        way = [bezier((a, a + (-s * 1.0, .24, -.1), a + (-s * 1.9, -.5, -.05), a + (-s * 2.9, -.3, .1)), t) for t in np.linspace(0, big / 1.2, 6)]
        for i in range(5):
            r0, r1 = big * (.52 - .065 * i), big * (.52 - .065 * (i + 1)) + .03
            m.add(tube([way[i], (way[i] + way[i + 1]) / 2, way[i + 1]], [r0, (r0 + r1) / 2 + .02, r1], 12, 1, 60, up=(0, 0, 1)), SOCKS[j] if i % 2 == 0 else "cloud", tone=None if i % 2 == 0 else ((222, 228, 246), (244, 246, 252)))


def look(name):
    L = LOOKS[name]
    m = Model(name, loose=True)
    c, R, w, d = L["c"], (L["inner"] + L["outer"]) / 2, L["outer"] - L["inner"], L["deep"]
    gold = name == "WorkshopMaxed"
    grown = list(LOOKS).index(name)
    # steps of cloud that lead into the wind
    r = np.random.default_rng(7 + grown)
    for half, top, front, back in L["steps"]:
        tall = top - (max([q[1] for q in L["steps"] if q[1] < top] or [-.3])) + .25                       # each stands a little in the one below it
        w0 = r.dirichlet((14, 14, 14)) * 2 * half
        x = -half
        for i, u in enumerate(w0):
            lift, less = r.uniform(-.14, .08), r.uniform(0, .4)
            m.add(rbox((u + .3, tall + lift, back - front - less), .3 * (tall + lift), 1), "cloud", (x + u / 2, top + (lift - tall) / 2, (front + less + back) / 2), (r.uniform(-3, 3), r.uniform(-6, 6), r.uniform(-4, 4)), tone=((172, 182, 246), (243, 246, 255)))
            x += u
        if gold:
            for s in (1, -1):
                m.add(rbox((.34, tall + .08, back - front + .12), .12, 2), "gold", (s * (half + .06), top - tall / 2 + .02, (front + back) / 2))
    windsocks(m, 4.3 + .5 * grown, (grown + 3) // 2)
    # his body, round the wind
    ends = [-20 + 40 * i for i in range(10)]
    for i, (a0, a1) in enumerate(zip(ends, ends[1:])):
        part, a = "Stone%d" % (i + 1), (a0 + a1) / 2
        q = 1 if i % 2 == 0 else .955
        m.add(stone(R, w * q, d * q, a0 + .15, a1 - .15, .42), L["skin"], (0, c, 0), part=part)
        m.add(stone(L["inner"] + .27, .5, d * q + .2, a0 + 1.4, a1 - 1.4, .14), L["belly"], (0, c, 0), part=part)
        if gold and i:                                              # plates on his back
            m.add(stone(L["outer"] - .12, .44, d * .62, a0 + 5, a1 - 5, .14), "royal", (0, c, 0), part=part)
        for u in (-10, 10):
            t = a + u
            if i and 28 < abs((t + 180) % 360 - 180) < 128:
                T = turn(0, 0, -t)
                s = 1 if (t % 360) < 180 else -1
                f = fin(L["spike"], .92 + .12 * grown, .55 + .05 * grown)
                m.add(f if s > 0 else Solid(f.v * (-1, 1, 1), [z[::-1] for z in f.f], f.soft), L["fin"], spot(L, t, L["outer"] - .06), T, part=part, up=T @ (0, 1, 0))
    # his paws hold the wind's rim
    for s in (1, -1):
        a = s * 31
        T = turn(0, 0, -a)
        p = "Stone2" if s > 0 else "Stone9"
        k = .82 + .07 * grown
        m.add(rbox((1.15 * k, w * .82, .8), .3, 1), L["skin"], spot(L, a, R + .14) + (0, 0, -d / 2 - .1), T, part=p, up=T @ (0, 1, 0))
        for x in (-.36, 0, .36):
            m.add(rbox((.36 * k, .62, .52), .16, 1), L["skin"], spot(L, a, L["inner"] + .22 + (.05 if x else 0)) + T @ (x * k, 0, 0) + (0, 0, -d / 2 - .26), T, part=p, up=T @ (0, 1, 0))
            m.add(rbox((.2 * k, .28, .26), .09), L["horn"] if grown > 1 else "bone", spot(L, a, L["inner"] - .1 + (.05 if x else 0)) + T @ (x * k, 0, 0) + (0, 0, -d / 2 - .34), T, part=p, up=T @ (0, 1, 0))
    # his tail comes round the clouds, a tuft at its end
    y = 1.15 + .05 * grown
    way = [bezier((spot(L, 150, R) + (0, -.1, -.3), (3.3, .5, -3.0), (5.9, .2, -3.1), (6.1, y + 1.6, -2.3), (5.1, y + 2.4, -2.2)), t) for t in np.linspace(0, 1, 12)]
    m.add(tube(way, [w * (.46 - .3 * (i / 11) ** 1.1) for i in range(12)], 10, 1, 60, power=3), L["skin"], part="Stone5")
    tip, go = way[-1], (way[-1] - way[-2]) / np.linalg.norm(way[-1] - way[-2])
    a = math.degrees(math.atan2(go[0], go[1]))
    for u, h in ((-42, .95), (42, .95), (0, 1.35)):
        T = turn(0, 0, -(a + u))
        m.add(plate(K.blade(0, -.15, 0, 1, .62, .03, n=4), .34, .12, 2).at(k=h * (1 + .1 * grown)), L["fin"], tip, T, part="Stone5", up=T @ (0, 1, 0))
    if grown:                                                       # the red scarf of a flyer
        y = c + L["outer"]
        m.add(rbox((2.35 * L["size"], .72, 2.0 * L["size"]), .34, 1), "red", (0, y - .12, -.22), (4, 0, 0), part="Stone1")
        for n, (dy, dz, far) in enumerate(((.05, -1.25, 2.5), (-.3, -1.05, 1.9))):
            way = [bezier(((-.8, y + dy, dz), (-1.9, y + dy + .75, dz - .5), (-2.3, y + dy - .35, dz - .3), (-1.2 - far, y + dy + .5, dz - .1)), t) for t in np.linspace(0, 1, 9)]
            m.add(tube(way, [.3 + .02 * i for i in range(9)], 8, .34, 50, up=(0, 0, 1), power=4), "red", part="Stone1", tone=None if n == 0 else ((178, 16, 30), (222, 44, 44)))
    head(m, name, L)
    # the light round the opening
    q = L["inner"]
    m.add(hoop([(q - .1, -.3), (q + .08, -.3), (q + .08, .3), (q - .1, .3)], 48, 40), "cloud", (0, c, 0), part="Glow", keep=True)
    # wings and clouds
    for s, side in ((1, "R"), (-1, "L")):
        a, H, lean = L["wing"]
        at = spot(L, a, R + .1 * w)
        for i, (solid, paint) in enumerate(wing(H, L["great"], "down", "down", deep=.12, wide=1.06, tilt=7, lean=lean)):
            m.group([(solid, paint)], (s * at[0], at[1], .25), part=side + ("Quill%d" % (i + 1) if i < len(GREAT) else "Cap"), mirror=s < 0)
        if "low" in L:
            a, H, lean = L["low"]
            at = spot(L, a, R + .1 * w)
            m.group(wing(H, L["great"], "down", "down", (5, 4), deep=.13, wide=1.06, tilt=7, lean=lean), (s * at[0], at[1], .25), (0, -14 * s, 0), part=side + "Low", mirror=s < 0)
        heap(m, 3 if s > 0 else 8, [(s * x, y, z, e) for x, y, z, e in ((min(x, 5.55 - .5 * e), y, z, e) for x, y, z, e in L["heap"])], .4, 2.6, part=side + "Plinth", foot=((172, 176, 240), (208, 213, 252)), head=((204, 210, 250), (243, 246, 255)), k=.27)
    return m


def quill(L, i):
    """a great feather: where it turns, seen from the wing's joint, and how many degrees up it points"""
    _, H, lean = L["wing"]
    rx, ry, tx, ty = GREAT[i][:4]
    p = turn(0, 0, -lean) @ np.array((rx * H, ry * H, 0))
    return {"RootX": round(float(p[0]), 3), "RootY": round(float(p[1]), 3), "Turn": round(math.degrees(math.atan2(ty - ry, tx - rx)) - lean, 1)}


def disc(name, L, n=48):
    """the whirl: a funnel that runs away from who comes, thin, the same picture on both of its sides"""
    R, prof = L["inner"] + .05, ((0, 1.25), (.12, 1.2), (.3, .95), (.5, .62), (.75, .28), (1, 0))         # how far out, how deep
    v, f, uv = [], [], []
    for s in (-1, 1):
        base = len(v)
        for q, z in prof:
            for i in range(n):
                a = math.tau * i / n
                v.append((q * R * math.sin(a), L["c"] + q * R * math.cos(a), z + s * .05))
                uv.append((.5 + .5 * q * math.sin(a), .5 + .5 * q * math.cos(a)))
        for k in range(len(prof) - 1):
            for i in range(n):
                j = (i + 1) % n
                t = [base + k * n + i, base + k * n + j, base + (k + 1) * n + j, base + (k + 1) * n + i]
                if k == 0:
                    t = [t[0], t[2], t[3]]
                f.append(t[::-1] if s < 0 else t)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(K.B @ np.array(p)) for p in v], [], f)
    lay = me.uv_layers.new(name="UV")
    for lp in me.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    want = {-1: K.B @ np.array((0, 0, -1.0)), 1: K.B @ np.array((0, 0, 1.0))}
    flip = [p for p in me.polygons if np.dot(p.normal, want[-1 if p.vertices[0] < len(prof) * n else 1]) < 0]
    assert len(flip) in (0, len(me.polygons)), "the disc's sides look both ways"
    if flip:
        me.flip_normals()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def swirl(png, size=512):
    """the wind's picture: arms of light that run into the middle, each with a sharp edge before it and a soft one behind it, on a blue that deepens outward"""
    n = size * 2
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
    r, t = np.hypot(x, y), np.arctan2(y, x)

    def ease(a, b, v):
        u = np.clip((v - a) / (b - a), 0, 1)
        return u * u * (3 - 2 * u)

    def mix(a, b, u):
        return a + (np.array(b, float) - a) * u[..., None]
    out = np.zeros((n, n, 3)) + (30, 112, 236)
    out = mix(out, (46, 148, 252), ease(1.0, .62, r))
    out = mix(out, (92, 190, 255), ease(.62, .1, r))
    turns = 2.5 * np.log(r + .10)                                   # how far an arm has turned at this radius

    def arms(count, off, sharp, soft, a, b, seed):
        """how much light: `count` arms, fading in at radius a and out at b, no two alike"""
        u = (t + turns + off) / math.tau * count
        i, s = np.floor(u).astype(int) % count, u - np.floor(u)
        g = np.random.default_rng(seed)
        long, wide = g.uniform(.82, 1.12, count)[i], g.uniform(.75, 1.2, count)[i]
        body = np.clip(1 - s / np.clip(soft * wide * (.55 + .6 * (1 - r)), .05, 1), 0, 1) ** 1.5
        return body * ease(0, sharp, s) * ease(b * long, b * long * .62, r) * ease(a * .3, a, r)
    out = mix(out, (18, 88, 214), .55 * arms(5, .42, .3, .8, .2, 1.02, 2))                               # the shade beside every arm
    out = mix(out, (150, 218, 255), .75 * arms(5, .0, .12, .95, .06, 1.02, 3))
    out = mix(out, (255, 255, 255), .96 * arms(5, .0, .10, .52, .06, .97, 4))
    out = mix(out, (196, 236, 255), .55 * arms(8, .5, .16, .34, .3, 1.0, 5))
    out = mix(out, (255, 255, 255), .6 * arms(3, 1.1, .10, .22, .22, .86, 6))
    out = mix(out, (236, 250, 255), .92 * ease(.15, .02, r))
    out = mix(out, (120, 214, 255), .8 * ease(.90, 1.0, r))
    out = out.reshape(size, 2, size, 2, 3).mean((1, 3)) / 255
    im = bpy.data.images.new("swirl", size, size, alpha=False)
    im.colorspace_settings.name = "sRGB"
    im.pixels = np.concatenate([out, np.ones((size, size, 1))], 2).astype(np.float32).ravel()
    im.filepath_raw, im.file_format = png, "PNG"
    im.save()
    print("PICTURE %s %d px, 100 %% of it used" % (os.path.basename(png), size))


AWAY = {"Lids": (0, 14, 0)}                                         # what moves is lit beside its place, so that it leaves no still shade on what is under it


def dollar(m, h, paint, at, part=""):
    """a raised $ of the height h, read from the front"""
    up = [(.24 * math.cos(t), .19 + .19 * math.sin(t)) for t in np.radians((25, 60, 90, 130, 180, 230))]
    line = up + [(0, 0)] + [(-x, -y) for x, y in up[::-1]]
    m.add(K.tube([(-x * h, y * h, 0) for x, y in line], .075 * h, 8), paint, at, part=part)
    m.add(rbox((.12 * h, h, .13 * h), .04 * h), paint, at, part=part)


BOARD = (6.3, 3.7)                                                  # the face the game writes on (Flight/PenStations), its middle BOARD_Y over the floor
BOARD_Y = 3.75


def PenSign():
    """the pen's sign: a fat board on two posts in the plot's colour, clouds at its feet, a coin on its top"""
    m = Model("PenSign")
    w, h = BOARD
    y = BOARD_Y
    for s in (1, -1):
        m.add(rbox((.82, y + h / 2 + .75, .82), .2, 2), "tint", (s * (w / 2 - .55), (y + h / 2 + .55) / 2, .1), part="Tint")
        m.add(rbox((1.06, .42, 1.06), .16, 2), "cloud", (s * (w / 2 - .55), y + h / 2 + .74, .1), tone=((214, 220, 242), (236, 240, 250)))
        heap(m, 6 + s, [(s * (w / 2 - .55), .3, -.25, 1.25), (s * (w / 2 + .35), .22, .15, .95), (s * (w / 2 - 1.5), .2, .0, .9)], foot=((172, 176, 240), (208, 213, 252)), head=((204, 210, 250), (243, 246, 255)))
    m.add(rbox((w + .85, h + .85, .8), .34, 2), "tint", (0, y, -.06), part="Tint")                      # the frame, and the face let into it
    m.add(rbox((w, h, .3), .13, 2), "navy", (0, y, -.42), tone=((22, 34, 92), (34, 58, 138)))
    m.add(rbox((w - 2.1, h, .3), .13, 2), "cloud", (0, y, .3), tone=((196, 204, 236), (222, 228, 246)))
    for s in (1, -1):                                               # wings beside the coin
        m.group(wing(1.75, ("down",), "down", "down", (5, 3), deep=.16, wide=1.1, tilt=6, lean=34), (s * .62, y + h / 2 + .75, .0), mirror=s < 0)
    at = np.array((0, y + h / 2 + 1.2, -.1))
    m.add(lathe([(0, -.2), (.84, -.2), (.95, -.1), (.95, .1), (.84, .2), (0, .2)], 28, 40), "gold2", at, (90, 0, 0), up=(0, 1, 0))
    for s in (-1, 1):
        m.add(hoop([(.66, -.05), (.78, -.05), (.78, .05), (.66, .05)], 28, 40), "amber", at + (0, 0, s * .2))
    dollar(m, 1.0, "amber", at + (0, 0, -.22))
    m.add(rbox((.12, 1.0, .13), .04), "amber", at + (0, 0, .22))
    return m


def WorkshopFlyers():
    """what the wind draws in: a folded paper plane and a fat little bird, noses to -z"""
    m = Model("WorkshopFlyers", loose=True)
    a = np.array(AWAY.setdefault("Bird", (4, 0, 0)), float)
    for s in (1, -1):                                               # a wing and half the keel, each a thin closed wedge
        for tri, paint, tone in ((((0, .16, -1.15), (s * .95, .24, .85), (s * .1, .10, .85)), "cloud", ((214, 226, 252), (255, 255, 255))),
                                 (((0, .14, -1.12), (s * .1, .12, .85), (0, -.36, .85)), "sky", None)):
            p = np.array(tri, float)
            n = np.cross(p[1] - p[0], p[2] - p[0])
            n = n / np.linalg.norm(n) * .035
            q = [p - n, p + n]
            f = loft([[tuple(v) for v in q[0]], [tuple(v) for v in q[1]]], 20)
            m.add(f if K._volume(f) > 0 else Solid(f.v, [z[::-1] for z in f.f], 20), paint, part="Plane", tone=tone)
    m.add(rbox((.95, .85, 1.15), .3, 2), "volt", a, part="Bird")
    m.add(rbox((.66, .4, .7), .16), "cream", a + (0, -.26, -.22), part="Bird")
    m.add(rbox((.3, .22, .34), .08, 1), "flame", a + (0, .02, -.68), part="Bird", tone=((255, 110, 20), (255, 140, 40)))
    m.add(rbox((.5, .16, .6), .07, 1), "amber", a + (0, .12, .72), (-14, 0, 0), part="Bird")
    for s in (1, -1):
        m.add(rbox((.12, .26, .22), .06), "ink", a + (s * .46, .14, -.32), part="Bird")
        m.add(rbox((.8, .14, .6), .06, 1), "amber", a + (s * .78, .2, .06), (0, 0, s * 24), part="Bird")
        m.add(rbox((.55, .12, .4), .05, 1), "volt", a + (s * 1.3, .44, .14), (0, 0, s * 24), part="Bird")
    m.add(rbox((.18, .3, .22), .07), "flame", a + (0, .5, -.1), (18, 0, 0), part="Bird")
    return m


BAKE = dict(faint=.9, way=[(.4, -1, .72), (.4, -1, -.62)], soft=34.0, below=.62, full=.74)


def check(name, ob, part_of, parts):
    """how much of the lawn it takes (gate0 holds that free) and how high it is"""
    F = np.array([tuple(p.vertices) for p in ob.data.polygons])
    v = K.rbx([tuple(q.co) for q in ob.data.vertices])
    v = v[np.unique(F[np.array([p not in AWAY for p in parts])[part_of]])]
    low = v[v[:, 1] < 2]
    x, z = np.abs(low[:, 0]).max(), low[:, 2].min()
    print("CHECK %-20s on the lawn x to %.2f, z %.2f .. %.2f; x %.2f .. %.2f, y %.2f .. %.2f%s" % (
        name, x, z, low[:, 2].max(), v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), "" if x < 6.05 and z > -3.45 else "  FAULT"))


def stand(name, x=0.0, z=0.0, shut=False):
    """the exported look on a lawn, for the previews"""
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
        k = o.name.split(".")[0][len(name):]
        if k == "Lids" and not shut:
            bpy.data.objects.remove(o)
            continue
        m = K.shown(o, os.path.join(OUT, ("WorkshopSwirl" if k == "Swirl" else name) + ".png"))
        if k in ("Glow", "Swirl"):
            b = m.node_tree.nodes["Principled BSDF"]
            t = [q for q in m.node_tree.nodes if q.type == "TEX_IMAGE"][0]
            if k == "Swirl":
                m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"])
                b.inputs["Emission Strength"].default_value = .55
            else:
                g = [min(1, q / 142 * 1.0) for q in LOOKS[name]["glow"]]
                b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*[q ** 2.2 for q in g], 1), 1.6
        o.matrix_world.translation = o.matrix_world.translation + K.Vector(K.B @ np.array((x, 0, z)))


def lawn(xs, z=-4.4):
    g = Model("lawn")
    g.add(rbox((160, 1, 160), .1), "grass", (0, -.5, 0), tone=((132, 196, 84), (132, 196, 84)))
    for x in xs:                                                    # a player's size
        for c, size in (((0, 1.0, 0), (1.9, 2, .95)), ((0, 3, 0), (1.95, 2, 1)), ((-1.45, 3, 0), (.9, 2, .95)), ((1.45, 3, 0), (.9, 2, .95)), ((0, 4.55, 0), (1.15, 1.15, 1.15))):
            g.add(rbox(size, .15), "steel", (x + c[0], c[1], c[2] + z), tone=((120, 126, 150), (176, 182, 200)))
    ob = g.objects(uv=False)
    mat = bpy.data.materials.new("lawn")
    mat.use_nodes = True
    a = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Col"
    mat.node_tree.links.new(a.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)


def row():
    """the five looks side by side"""
    K.scene()
    for i, n in enumerate(LOOKS):
        stand(n, -48 + 24 * i)
    lawn([-48 + 24 * i + 8.5 for i in range(5)])
    K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
    K.shoot(os.path.join(QA, "row.jpg"), (0, 9, -130), (0, 8.5, 0), 13, (2400, 560))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    if "swirl" in args:
        K.scene()
        swirl(os.path.join(OUT, "WorkshopSwirl.png"))
        return
    if "row" in args:
        row()
        return
    MADE = {**{n: None for n in LOOKS}, "WorkshopFlyers": WorkshopFlyers, "PenSign": PenSign}
    for n in [a for a in args if a in MADE] or MADE:
        K.scene()
        m = MADE[n]() if MADE[n] else look(n)
        ob = m.objects(margin=.003)
        png = os.path.join(OUT, n + ".png")
        ground = Model("ground").add(rbox((60, 1, 60), .1), "grass", (0, -.5, 0)).objects(uv=False)
        size = 1024 if n in LOOKS or n == "PenSign" else 256
        K.bake(m, png, beside=[] if n == "WorkshopFlyers" else [ground], **{**BAKE, **({"samples": 40, "size": min(size, 768)} if "fast" in args else {"size": size})})
        v = K.rbx([tuple(q.co) for q in ob.data.vertices])
        print("MADE %-16s %5d tris  %s .. %s" % (n, len(ob.data.polygons), np.round(v.min(0), 2), np.round(v.max(0), 2)))

        def parts(name, join=lambda p: p):
            rows = K.split(m, name, join)
            for p, o in rows:
                o.data.transform(K.Matrix.Translation(K.B @ -np.array(AWAY.get(p, (0, 0, 0)), float)))
            return rows
        if n not in LOOKS:
            K.export(os.path.join(OUT, n), [(n + p, o, {"kind": "tint" if p == "Tint" else "paint", "shadow": n == "PenSign"}) for p, o in parts(n)],
                     **({"attributes": {"Board": [*BOARD, BOARD_Y]}} if n == "PenSign" else {}))
        else:
            L = LOOKS[n]
            check(n, ob, m.part_of, m.parts)
            a = L["wing"][0]
            R = (L["inner"] + L["outer"]) / 2 + .1 * (L["outer"] - L["inner"])
            more = {"attributes": {"Ring": [L["c"], L["inner"]], "Outer": L["outer"], "Crown": round(crown(L, n), 3), "Neck": [round(float(q), 3) for q in neck(L)],
                                   "Hinge": [round(float(q), 3) for q in spot(L, a, R)[:2]], **({"LowHinge": [round(float(q), 3) for q in spot(L, L["low"][0], R)[:2]]} if "low" in L else {})}}
            kind = {"Glow": {"kind": "glow", "color": list(L["glow"])}, "Swirl": {"kind": "paint", "picture": "WorkshopSwirl"}}
            rows = [(n + p, o, kind.get(p, {"kind": "paint", "shadow": True})) for p, o in parts(n, lambda p: p if p in ("Glow", "Head", "Lids") else "Head" if p == "Shell" else "Wing" + p[0] if p[1:4] in ("Qui", "Cap") else "")]
            K.export(os.path.join(OUT, n), rows + [(n + "Swirl", disc(n + "Swirl", L), kind["Swirl"])], **more)
            for _, o, _ in rows:
                bpy.data.objects.remove(o)
            bpy.data.objects[n + "Swirl"].name = "done"
            f = n + "Film"
            rows = [(f + p, o, {**kind.get(p, {"kind": "paint"}), "picture": n, **({"attributes": quill(L, int(p[6:]) - 1)} if p[1:6] == "Quill" else {})}) for p, o in parts(f)]
            K.export(os.path.join(OUT, f), rows + [(f + "Swirl", disc(f + "Swirl", L), kind["Swirl"])], **more)
        if "views" in args and n in LOOKS:
            K.scene()
            stand(n)
            lawn([8.6])
            K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
            h = LOOKS[n]["c"] * 1.55
            for i, (eye, at, fov) in enumerate((((0, h, -36), (0, h, 0), 36), ((-15, 9, -19), (0, h * .95, 0), 46), ((2.5, 5.2, -13), (0, LOOKS[n]["c"] + LOOKS[n]["outer"] + 1.2, 0), 34), ((7, 7, 26), (0, h, 0), 42))):
                K.shoot(os.path.join(QA, f"{n}_{i}.jpg"), eye, at, fov, (820, 800))
        elif "views" in args:
            K.scene()
            stand(n)
            for o in bpy.context.scene.objects:                     # a plot's colour under the shade its picture lays over it
                if o.name.endswith("Tint"):
                    nt = o.data.materials[0].node_tree
                    t = [q for q in nt.nodes if q.type == "TEX_IMAGE"][0]
                    x = nt.nodes.new("ShaderNodeMix")
                    x.data_type = "RGBA"
                    x.inputs[6].default_value = (1, .38, .05, 1)
                    nt.links.new(t.outputs[1], x.inputs[0])
                    nt.links.new(t.outputs[0], x.inputs[7])
                    nt.links.new(x.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
            lawn([5.6] if n == "PenSign" else [], -1)
            K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
            far, y = (17, 3.4) if n == "PenSign" else (7, 0)
            for i, d in enumerate(((0, .12, -1), (-.6, .25, -.8), (.5, .2, .85))):
                K.shoot(os.path.join(QA, f"{n}_{i}.jpg"), (d[0] * far, y + d[1] * far, d[2] * far), (0, y, 0), 38, (820, 760))


if __name__ == "__main__":
    main()
