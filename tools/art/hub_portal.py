"""hub_portal: where the training begins, in front of every pet pen, in its five looks, and the pen's own sign. Owner, 2026-12-26: "The training portal models
dont really look that well, the dragon dosnt fit and the actual design isnt the best, remake the whole thing". The Wing Gate: two great wings stand on a bank of
cloud and close round the sky; their arms, curved like two horns, are the gate itself, their feathers stand out of it like the sun's rays, and inside it two rings
of cloud blocks run round the whirl, one before it and one behind it. It grows with the pen owner's levels (WorldConfig.Train.Stages) in size, feathers and colour:
Workshop = sky blue; WorkshopQuarter = white and gold with mint; WorkshopHalfway = gold with indigo; WorkshopThreeQuarter = violet and rose with gems;
WorkshopMaxed = gold with a rainbow. The stone ring (665798f7) and the dragon (45d9a0dd) before it are in git.
    blender -b --factory-startup -t 4 -P tools/art/hub_portal.py -- [Workshop|WorkshopQuarter|WorkshopHalfway|WorkshopThreeQuarter|WorkshopMaxed|WorkshopFlyers|PenSign]
        [views] [fast] | -- row
writes assets/models/HubSoft/<Look>.glb, <Look>Film.glb (.json, one picture <Look>.png for both), WorkshopFlyers and PenSign (the pictures of the whirl, <Look>Swirl.png, come from portal_pictures.py);
`python tools/soft_swap.py Props [Model ...]` installs them, `python tools/build_world.py Plots` puts them into the pens. "views" and "row" render to
qa/portal1227, "fast" bakes a rough picture.

In the game's axes, in studs: the origin is the middle of the ring's foot on the lawn, its front (-Z) looks at the plaza; who trains sees it from behind. <Look> =
the main mesh, Glow (a thin light round the opening), Swirl (the wind, a funnel PenStations turns), SpinA and SpinB (the rings of cloud before and behind it, which
turn about the ring's middle) and WingL, WingR (the feathers: they beat about Hinge). <Look>Film = the same in the pieces of the upgrade films (Cine/WorkshopFilm):
what stands still (the steps), Arms, SpinA, SpinB, and on each side (L = -x) Plinth (clouds) and Quill1.. (tufts of feathers from the top down, each turns about its
own root: RootX, RootY = where that is, from Hinge, Turn = degrees up as built). The model's attributes: Ring = the height of its middle and the radius it is open,
Outer = the ring's own, Hinge = the middle of the right wing's joint and how many degrees its axis leans in, Crown = the flat top of the keystone, where the films
let the player stand. WorkshopFlyers = the paper plane and the bird the whirl draws in (PenStations copies them), nose to -Z.
PenSign = the board at the pen's gate that sells Pen Income: origin = the middle between its posts on the floor, front -Z, Board = the size of its face."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import softkit as K  # noqa: E402
from softkit import Model, Solid, ball, blade, hoop, lathe, loft, plate, rbox, rounded, tube, turn, wing  # noqa: E402
from wind_set import heap, mix  # noqa: E402

OUT = os.path.join(K.ROOT, "assets", "models", "HubSoft")
QA = os.path.join(K.ROOT, "qa", "portal1227")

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

# c = the height of the ring's middle, inner = the radius it is open; glow = the light round the opening and of the string in the films (Neon comes out far
# brighter than its colour); n, long = how many tufts of feathers a wing has and how long the longest is; great = the paints of its long feathers, the others are paler; arm, band = of the
# wings' arms and of the rings on them; gems = one on every band but the outer ones; cubes = the tones of the clouds that run round; steps = (half as wide, top, front,
# back); heap = (x, y, z, size) of the clouds on the right, the left ones mirror them
WHITE = ((196, 206, 248), (244, 248, 255))
LOOKS = {
    "Workshop": dict(c=4.9, inner=2.9, n=6, long=4.5, great=("blue", "azure"), arm="blue", band="down", gem="lens", trim="down", scale=("azure", "baby"), glow=(80, 126, 142),
                     cubes=(WHITE, ((112, 186, 255), (170, 222, 255)), WHITE, ((70, 146, 250), (122, 190, 255))),
                     steps=((2.7, .42, -3.2, 1.3), (2.2, .95, -2.35, 1.0)),
                     heap=((3.2, .9, -1.25, 1.9), (4.35, .8, -.3, 2.0), (3.75, 2.05, .25, 1.6), (4.9, .6, 1.2, 1.4), (2.8, .75, 1.4, 1.7))),
    "WorkshopQuarter": dict(c=5.2, inner=3.12, n=7, long=5.2, great=("mint", "azure"), arm="azure", band="gold2", gem="lens", trim="gold2", scale=("mint", "azure"), glow=(92, 142, 128),
                            cubes=(WHITE, ((92, 222, 196), (164, 246, 222)), WHITE, ((66, 170, 250), (130, 208, 255))),
                            steps=((2.85, .46, -3.25, 1.38), (2.3, 1.02, -2.4, 1.1)),
                            heap=((3.35, .95, -1.3, 2.0), (4.6, .85, -.2, 2.1), (3.95, 2.25, .3, 1.75), (5.1, .6, 1.3, 1.4), (2.9, .8, 1.5, 1.8), (4.75, 2.1, 1.1, 1.2))),
    "WorkshopHalfway": dict(c=5.55, inner=3.35, n=8, long=5.9, great=("blue", "iris"), arm="gold", band="iris", gem="lens", trim="iris", scale=("iris", "azure"), glow=(142, 126, 84),
                            cubes=(WHITE, ((104, 118, 244), (166, 178, 255)), WHITE, ((255, 196, 50), (255, 230, 120))),
                            steps=((3.0, .5, -3.3, 1.45), (2.4, 1.1, -2.45, 1.2)),
                            heap=((3.5, 1.0, -1.35, 2.1), (4.8, .95, -.2, 2.25), (4.2, 2.5, .3, 1.9), (5.3, .65, 1.4, 1.5), (3.05, .9, 1.6, 1.9), (4.95, 2.35, 1.1, 1.35))),
    "WorkshopThreeQuarter": dict(c=5.95, inner=3.58, n=9, long=6.6, great=("royal", "rose"), arm="royal", band="gold2", gem="rose", gems=True, trim="gold2", scale=("rose", "iris"), glow=(142, 112, 100),
                                 cubes=(WHITE, ((176, 122, 255), (216, 180, 255)), ((255, 130, 200), (255, 190, 228)), ((132, 84, 240), (180, 140, 255))),
                                 steps=((3.2, .5, -3.32, 1.52), (2.65, 1.1, -2.5, 1.35)),
                                 heap=((3.7, 1.05, -1.4, 2.2), (5.0, 1.0, -.1, 2.4), (4.35, 2.7, .4, 2.0), (5.5, .7, 1.5, 1.5), (3.2, .95, 1.65, 2.0), (5.2, 2.5, 1.2, 1.45))),
    "WorkshopMaxed": dict(c=6.4, inner=3.8, n=10, long=7.3, great=("red", "flame2", "volt", "mint", "sky", "iris", "royal", "rose", "flame2", "volt"), arm="gold2", band="down",
                          gem="lens", gems=True, trim="down", scale=("red", "flame2", "mint", "sky", "royal"), glow=(142, 96, 134),
                          cubes=(WHITE, ((255, 120, 160), (255, 184, 206)), ((255, 196, 50), (255, 232, 130)), ((88, 222, 170), (160, 246, 206)), ((84, 176, 255), (150, 214, 255)), ((150, 110, 250), (200, 170, 255))),
                          steps=((3.4, .46, -3.32, 1.6), (2.9, .95, -2.8, 1.45), (2.4, 1.45, -2.15, 1.3)),
                          heap=((3.95, 1.1, -1.4, 2.35), (5.05, 1.05, -.1, 2.5), (4.6, 2.9, .4, 2.1), (5.6, .7, 1.6, 1.5), (3.35, 1.0, 1.7, 2.1), (5.4, 2.7, 1.3, 1.6))),
}
K.PAINT["flame2"] = {**K.PAINT["flame"], "foot": (255, 110, 30), "head": (255, 162, 62)}


def spot(L, a, r):
    """the point of the ring at `a` degrees from its top, clockwise, r from its middle"""
    a = math.radians(a)
    return np.array((r * math.sin(a), L["c"] + r * math.cos(a), 0))


def thick(L, a):
    """half as wide as an arm is at `a` degrees from its top: a horn, thin at its tip, stout where it stands"""
    return float(np.interp(a, (0, 20, 60, 100, 140, 180), (.3, .36, .66, .94, 1.04, .8))) * L["inner"] / 2.9


def middle(L, a):
    """how far an arm's middle line is from the ring's middle there: its inner edge is a circle, its back swells"""
    return L["inner"] + .36 * L["inner"] / 2.9 + thick(L, a)


DEEP = 2.5                                                          # how deep the arms are, about: they stand out before the feathers on both sides


def stretch(L, a0, a1, more=0.0, r=.3, n=5, part=1.0):
    """a block of an arm from a0 to a1 degrees, all of its edges round; more = how far it stands out over the arm on every side, part = its share of the
    arm's width"""
    R, rings = middle(L, (a0 + a1) / 2), []
    r = min(r, .45 * math.radians(a1 - a0) * R)
    ends = [(math.degrees(r * (1 - math.cos(t)) / R), r * (1 - math.sin(t))) for t in (0, math.pi / 4, math.pi / 2)]        # how far from its end, how much smaller there
    b0, b1 = a0 + ends[-1][0], a1 - ends[-1][0]
    stops = [(a0 + u, e) for u, e in ends] + [(b0 + (b1 - b0) * i / n, 0) for i in range(1, n)] + [(a1 - u, e) for u, e in ends[::-1]]
    for t, e in stops:
        w, R = thick(L, t), middle(L, t)
        u, v, q = (w + more) * part - e, DEEP * (.31 + .25 * w) + more - e, math.radians(t)
        rings.append([((R + x) * math.sin(q), L["c"] + (R + x) * math.cos(q), z) for x, z in rounded([(-u, -v), (u, -v), (u, v), (-u, v)], max(.42 * u + .1 - e, .05), 2)])
    s = loft(rings, 50)
    return s if K._volume(s) > 0 else Solid(s.v, [q[::-1] for q in s.f], 50)


def both(m, solid, paint, part="", tone=None, up=(0, 1, 0)):
    """on the right and on the left"""
    m.add(solid, paint, part=part % "R" if "%" in part else part, tone=tone, up=up)
    m.add(solid.mirror(), paint, part=part % "L" if "%" in part else part, tone=tone, up=(-up[0], up[1], up[2]))


def feather(root, way, long, wide, thick_, z, tilt=9, bow=.09, r=.13):
    """a slab with round edges from its root out along `way` degrees from straight up"""
    d = np.array((math.sin(math.radians(way)), math.cos(math.radians(way))))
    tip = root[:2] + long * d
    c = np.append((root[:2] + tip) / 2, 0)
    return plate(blade(*root[:2], *tip, wide, bow, tip=.42, n=4), thick_, r, 1).at(-c).at(rot=(0, 0, way - 90)).at(rot=(tilt, 0, 0)).at(rot=(0, 0, 90 - way)).at(c + (0, 0, z))


def stick(p, q, w, h, z):
    """a low square bar from p to q (x, y), w wide, h high, its middle at the depth z: the barbs of the feathers"""
    p, q = np.array(p, float), np.array(q, float)
    n = np.array((-(q - p)[1], (q - p)[0])) / np.linalg.norm(q - p) * w / 2
    s = loft([[(*(e + n), z - h / 2), (*(e - n), z - h / 2), (*(e - n), z + h / 2), (*(e + n), z + h / 2)] for e in (p, q)], 20)
    return s if K._volume(s) > 0 else Solid(s.v, [f[::-1] for f in s.f], 20)


def slab(root, way, long, wide, deep, z=0.0):
    """feather()'s outline as a flat board without round edges: what only looks out a little from behind another"""
    d = np.array((math.sin(math.radians(way)), math.cos(math.radians(way))))
    out = blade(*(root[:2] - .14 * d), *(root[:2] + long * d), wide, 0, tip=.42, n=4)      # its foot ends deeper in the arm than the feather's, not in one plane with it
    s = loft([[(x, y, z + q * deep / 2) for x, y in out] for q in (-1, 1)], 50)
    return s if K._volume(s) > 0 else Solid(s.v, [f[::-1] for f in s.f], 50)


def shaft(root, way, a, b, wide, high, z=0.0, tilt=0.0):
    """the quill of a feather, a to b along it, that stands out of both of its faces"""
    d = np.array((math.sin(math.radians(way)), math.cos(math.radians(way))))
    p, q = root[:2] + a * d, root[:2] + b * d
    c = np.append((p + q) / 2, 0)
    s = stick(p, q, wide, high, 0)
    return s.at(-c).at(rot=(0, 0, way - 90)).at(rot=(tilt, 0, 0)).at(rot=(0, 0, 90 - way)).at(c + (0, 0, z)) if tilt else s.at((0, 0, z))


def block(size, r):
    """a box with one cut along every edge, 44 triangles; its shared light makes the edges round. For what is small or stands behind"""
    h = np.array(size, float) / 2
    v, f = [], []
    for s in ((x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)):
        for ax in range(3):                                             # on the face that looks along ax
            v.append([s[k] * (h[k] - (0 if k == ax else r)) for k in range(3)])
    at = lambda s, ax: 3 * (4 * (s[0] > 0) + 2 * (s[1] > 0) + (s[2] > 0)) + ax
    for ax in range(3):
        a, b = (ax + 1) % 3, (ax + 2) % 3
        for s in (-1, 1):
            q = []
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]
                c[ax], c[a], c[b] = s, i, j
                q.append(at(c, ax))
            f.append(q)
            for t in (-1, 1):                                           # the cut between this face and the next one round
                c0, c1 = [0, 0, 0], [0, 0, 0]
                c0[ax], c0[a], c0[b] = s, t, -1
                c1[ax], c1[a], c1[b] = s, t, 1
                f.append([at(c0, ax), at(c1, ax), at(c1, a), at(c0, a)])
    f += [[at(s, 0), at(s, 1), at(s, 2)] for s in ((x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1))]
    v = np.array(v)
    for q in f:                                                         # all of them look outward
        if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ v[q].mean(0) < 0:
            q.reverse()
    return Solid(v, f, 80)


def barbs(root, way, long, wide, lo, hi, n):
    """the lines of a feather that feather() makes too: from its shaft slanting out to both of its edges, lying a little proud of both faces"""
    t = math.radians(way)
    d, e = np.array((math.sin(t), math.cos(t))), np.array((math.cos(t), -math.sin(t)))
    out = []
    for i in range(n):
        u = lo + (hi - lo) * i / max(n - 1, 1)
        w = .345 * wide * (1 if u < .6 else 1 - .6 * ((u - .6) / .4) ** 2)
        for s in (1, -1):
            a, b = root[:2] + d * u * long + e * s * .1, root[:2] + d * min(u * long + .62 * w, .9 * long) + e * s * w
            out.append((a, b))
    return out


def points(a):
    """how a feather leans that stands `a` degrees from the ring's top: a raised wing, its tips swept up"""
    return float(np.interp(a, (14, 40, 65, 100, 134), (11, 25, 42, 64, 80)))


def tufts(L):
    """[(where it stands on the ring, degrees from straight up)] from the top down"""
    return [(a, points(a)) for a in np.linspace(14, 132, L["n"])]


def look(name):
    L = LOOKS[name]
    m = Model(name, loose=True)
    c, grown = L["c"], list(LOOKS).index(name)
    R, k = middle(L, 0), L["inner"] / 2.9
    # steps of cloud that lead into the wind
    r = np.random.default_rng(7 + grown)
    for half, top, front, back in L["steps"]:
        tall = top - (max([q[1] for q in L["steps"] if q[1] < top] or [-.3])) + .25                       # each stands a little in the one below it
        w0 = r.dirichlet((14, 14, 14)) * 2 * half
        x = -half
        for u in w0:
            lift, less = r.uniform(-.14, .08), r.uniform(0, .4)
            m.add(rbox((u + .3, tall + lift, back - front - less), .3 * (tall + lift), 1), "cloud", (x + u / 2, top + (lift - tall) / 2, (front + less + back) / 2), (r.uniform(-3, 3), r.uniform(-6, 6), r.uniform(-4, 4)), tone=((176, 182, 238), (226, 231, 250)))
            x += u
        if grown == 4:
            for s in (1, -1):
                m.add(rbox((.34, tall + .08, back - front + .12), .12, 1), "gold", (s * (half + .06), top - tall / 2 + .02, (front + back) / 2))
    # the wings' arms: blocks that grow stouter toward the foot, a ring over some of the joints
    ends = [8, 57, 118, 168]
    for i, (a0, a1) in enumerate(zip(ends, ends[1:])):
        both(m, stretch(L, a0 + .2, a1 - .2, n=6), L["arm"], "Arms")
        at = min(a0 + (9 if i else 12), a1), a1 - (9 if i < 2 else 7)               # a panel let into the block, a shade deeper, on both of its faces
        tone = tuple(tuple(q * w for q, w in zip(K.PAINT[L["arm"]][t], (.86, .74, .84))) for t in ("foot", "head"))
        both(m, stretch(L, *at, .1, r=.2, n=6, part=.5), L["arm"], "Arms", tone=tone)
        a = np.linspace(at[0] - 1.5, at[1] + 1.5, 7)                               # a rail of the bands' paint along the back and the inner edge, on both faces
        for side, wide in ((1, .15), (-1, .1)):
            for z in (-1, 1):
                line = [spot(L, t, middle(L, t) + side * .74 * thick(L, t)) + (0, 0, z * (DEEP * (.31 + .25 * thick(L, t)) + .02)) for t in a]
                both(m, tube(line, wide * k, 5, .8), L["trim"], "Arms")
        n = max(2, round((at[1] - at[0]) * math.radians(1) * middle(L, a0) / (.68 * k)))   # little feathers that lie over one another in the panel
        for j in range(n):
            t = at[0] + 3 + (at[1] - at[0] - 6) * (j + .5) / n
            w, q, d = thick(L, t), spot(L, t, middle(L, t)), DEEP * (.31 + .25 * thick(L, t)) + .13
            leaf = plate(rounded([(0, -.7 * k), (.58 * w, -.22 * k), (.5 * w, .5 * k), (-.5 * w, .5 * k), (-.58 * w, -.22 * k)], .24 * k, 1), .2, .08, 1)
            for z in (-1, 1):                                                       # their tips point down the arm, each over the root of the next
                both(m, leaf.at(rot=(z * 13, 0, 0)).at(rot=(0, 0, 90 - t)).at(q + (0, 0, z * d)), L["scale"][j % len(L["scale"])], "Arms")
        if i:
            both(m, stretch(L, a0 - 4.4, a0 + 4.4, .13, .16, 1), L["band"], "Arms")
            if L.get("gems"):
                q, d = spot(L, a0, middle(L, a0)), DEEP * (.31 + .25 * thick(L, a0)) + .16
                gem = rbox((.72 * k, .72 * k, .44), .18, 1)
                for z in (-d, d):
                    both(m, gem.at(rot=(0, 0, 45 - a0)).at(q + (0, 0, z)), L["gem"], "Arms")
    m.add(rbox((1.75 * k, 1.5 * k, 2.3 * k), .3, 1), L["band"], (0, c - L["inner"] - 1.12 * k, 0), part="Arms")
    # the keystone that holds them together, a gem on both of its sides
    h0 = c + L["inner"] + .22 * k
    h1 = h0 + 1.75 * k
    m.add(plate(rounded([(-.72 * k, h0), (.72 * k, h0), (1.12 * k, h1), (-1.12 * k, h1)], .2, 1), 2.7, .2, 1), L["band"], part="Arms")
    for s in (-1, 1):
        for size, z, paint in ((1.15, 1.36, "gold" if L["band"] != "gold2" else "amber"), (.85, 1.52, L["gem"])):
            o = [(0, -.92), (.6, 0), (0, .78), (-.6, 0)]
            m.add(plate(rounded([(x * size * k, y * size * k) for x, y in o], .07, 1), .36, .12, 1), paint, (0, h0 + .98 * k, s * z), part="Arms")
    # the feathers: in every tuft a long one, on each of its sides a shorter one, and a down feather over that
    far = L["long"]
    for i, (a, way) in enumerate(tufts(L)):
        part, root = "%sQuill" + str(i + 1), spot(L, a, middle(L, a))
        step = 118 / (L["n"] - 1)
        ln = far * float(np.interp(a, (14, 28, 48, 75, 105, 132), (.96, 1, .88, .66, .44, .25)))
        wide = min(2.0, 1.2 * math.radians(step) * (R + .4 * ln))
        up = (math.sin(math.radians(way)), math.cos(math.radians(way)), 0)
        great = L["great"][i % len(L["great"])]
        soft = tuple(mix(K.PAINT[great][q], K.PAINT["down"][q], .8) for q in ("foot", "head"))
        pale = tuple(mix(K.PAINT[great][q], K.PAINT["down"][q], .36) for q in ("foot", "head"))
        dz = .05 * (i % 3 - 1)                                       # neighbours lie a little apart in depth, never in one plane
        dark = tuple(tuple(q * .72 for q in K.PAINT[great][t]) for t in ("foot", "head"))
        both(m, slab(root, way, ln + .5, wide, .26, dz), great, part, up=up, tone=dark)               # its dark edge, and the vane on both faces of it
        both(m, feather(root, way, ln + .5 - .16 * k, wide - .3 * k, .46, dz, tilt=0, bow=0), great, part, up=up)
        both(m, shaft(root, way, 0, .86 * ln + .4, .15, .62, dz), "cloud", part, tone=((226, 234, 255), (250, 252, 255)))
        for p, q in barbs(root, way, ln + .5, wide - .3 * k, .36, .78, max(2, round(ln / 1.4))):
            both(m, stick(p, q, .11, .54, dz), great, part, up=up, tone=dark)
            for it in m.items[-2:]:
                it["thin"] = True
        b = min(a + step / 2, 138)
        way2, near = points(b), spot(L, b, middle(L, b))
        deep = .04 * (i % 2)                                         # one board each, that shows on both sides: the shorter it is the deeper
        both(m, feather(near, way2, .56 * ln + .6, .88 * wide, 1.12 + deep, 0, bow=.13), "cloud", part, tone=pale, up=up)
        both(m, shaft(near, way2, 0, .46 * ln + .5, .12, 1.24 + deep, tilt=9), "cloud", part, tone=((236, 240, 255), (252, 253, 255)))
        if grown > 1:
            both(m, feather(root, way, .2 * ln + 1.15 * k, .78 * wide, 1.78 + deep, 0, bow=.1), "cloud", part, tone=soft, up=up)
    # the clouds that run round the whirl
    r = np.random.default_rng(21 + grown)
    rs = L["inner"] + .5
    n = 2 * round(math.pi * rs / 1.0)
    n -= n % len(L["cubes"]) if len(L["cubes"]) % 2 == 0 else 0
    for part, z in (("SpinA", -.66), ("SpinB", .66)):
        for i in range(n):
            a, e = 360 * i / n + (4 if z > 0 else 0), 1.04 * r.uniform(.88, 1.14)
            p = spot({"c": 0}, a, rs + r.uniform(-.06, .06))
            T, t = LAID[part]
            solid = block((1.12 * e, e * r.uniform(.86, 1.04), .92 * e), .2 * e).at(rot=(r.uniform(-12, 12), r.uniform(-12, 12), r.uniform(-9, 9) - a)).at(p + (0, 0, z + r.uniform(-.06, .06)))
            m.items.append(dict(s=Solid(solid.v @ T.T + t, solid.f, solid.soft), paint="cloud", part=part, up=np.array((0, 1.0, 0)), keep=False, tone=L["cubes"][i % len(L["cubes"])]))
    # the light round the opening
    q = L["inner"]
    m.add(hoop([(q - .1, -.3), (q + .08, -.3), (q + .08, .3), (q - .1, .3)], 40, 40), "cloud", (0, c, 0), part="Glow", keep=True)
    for s, side in ((1, "R"), (-1, "L")):
        heap(m, 3 if s > 0 else 8, [(s * x, y, z, e) for x, y, z, e in ((min(x, 5.55 - .5 * e), y, z, e) for x, y, z, e in L["heap"][1:])], .4, 2.6, part=side + "Plinth", foot=((172, 176, 240), (208, 213, 252)), head=((204, 210, 250), (240, 243, 255)))
        pier(m, L, grown, s, side + "Plinth")
        r = np.random.default_rng(40 + grown)
        for x, z, e in ((5.25, -1.35, .8), (5.4, .2, .62), (5.1, 1.75, .85), (3.2, 2.05, .7)):                                  # the hub's bushes and grass at its foot
            m.add(block((e, .8 * e, .95 * e), .2 * e), "leaf", (s * x, .3 * e, z), (r.uniform(-8, 8), r.uniform(-30, 30), 0), part=side + "Plinth", tone=((70, 150, 44), (138, 206, 66)))
        for x, z, h in ((5.5, -1.75, .8), (5.6, -.55, .95), (5.55, 1.0, .75), (4.3, 2.15, .85), (2.4, 2.1, .7)):
            for a in (-26, 0, 24):
                m.add(plate([(-.12, -.2), (.12, -.2), (.1, .5 * h), (0, h * (1 if a else 1.25))], .1, .03, 1).at(rot=(0, 0, a)), "leaf", (s * x, 0, z), (0, r.uniform(-40, 40), 0), part=side + "Plinth", tone=((78, 160, 40), (160, 222, 74)))
    return m


def pier(m, L, grown, s, part):
    """a short stone pier beside the steps, built like the posts of the pens' walls: foot, shaft with a panel let into it, gold cap; the higher looks carry a gem"""
    h, w = 1.75 + .22 * grown, 1.5
    x, z = min(L["steps"][0][0] + .5 * w + .2, 5.2), -2.35
    at = lambda y: (s * x, y, z)
    m.add(rbox((w + .34, .56, w + .34), .14, 1), "stone", at(.2), part=part)
    m.add(rbox((w, h, w), .16, 1), "stone", at(.4 + h / 2), part=part)
    for turned in (0, 90):
        for q in (-1, 1):
            d = turn(0, turned) @ np.array((0, 0, q * .5 * w))
            m.add(rbox((.62 * w, .62 * h, .16), .07, 1), L["arm"], np.array(at(.46 + h / 2)) + d, (0, turned, 0), part=part)
    m.add(rbox((w + .3, .34, w + .3), .1, 1), "gold2", at(.46 + h), part=part)
    m.add(rbox((w - .1, .3, w - .1), .1, 1), "stone", at(.74 + h), part=part)
    if grown > 1:
        m.add(lathe([(0, -.5), (.24, -.5), (.56, .12), (.36, .46), (0, .46)], 8, 12, 22.5), L["gem"], at(1.28 + h), part=part)
    else:
        m.add(rbox((.72, .56, .72), .22, 1), "gold2", at(1.05 + h), part=part)


def lend(m):
    """the barbs are too thin for a place of their own in the picture (they took their neighbour's colour): each shows one point of its feather's dark edge"""
    uv, best = m.ob.data.uv_layers.active.data, {}
    for i, it in enumerate(m.item_of):
        if it["tone"] and not it.get("thin"):
            a, b, c = (np.array(uv[3 * i + k].uv) for k in range(3))
            size, key = abs(np.cross(b - a, c - a)), (it["part"], it["paint"], it["tone"])
            if size > best.get(key, (0,))[0]:
                best[key] = size, (a + b + c) / 3
    for i, it in enumerate(m.item_of):
        if it.get("thin"):
            for k in range(3):
                uv[3 * i + k].uv = best[it["part"], it["paint"], it["tone"]][1]


HINGE = (75, 15)                                                    # where on the ring the middle of a wing's joint is; how its axis leans, degrees


def joint(L):
    return spot(L, HINGE[0], L["inner"] + .7)


def quill(L, i):
    """a tuft of feathers: where it turns, seen from the wing's joint, and how many degrees up it points"""
    a, way = tufts(L)[i]
    p = spot(L, a, middle(L, a)) - joint(L)
    return {"RootX": round(float(p[0]), 3), "RootY": round(float(p[1]), 3), "Turn": round(90 - way, 1)}


def disc(name, L, n=36):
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


AWAY = {}                                                           # what moves is lit beside its place, so that it leaves no still shade on what is under it
LAID = {"SpinA": (turn(90), np.array((0, 24.0, -20))), "SpinB": (turn(-90), np.array((0, 24.0, 20)))}      # the rings that turn are lit lying on their backs: the same light on every block, wherever it is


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
    v = v[np.unique(F[np.array([p not in AWAY and p not in LAID for p in parts])[part_of]])]
    low = v[v[:, 1] < 2]
    x, z = np.abs(low[:, 0]).max(), low[:, 2].min()
    print("CHECK %-20s on the lawn x to %.2f, z %.2f .. %.2f; x %.2f .. %.2f, y %.2f .. %.2f%s" % (
        name, x, z, low[:, 2].max(), v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), "" if x < 6.05 and z > -3.45 else "  FAULT"))


def stand(name, x=0.0, z=0.0):
    """the exported look on a lawn, for the previews"""
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
        k = o.name.split(".")[0][len(name):]
        m = K.shown(o, os.path.join(OUT, name.replace("Film", "") + ("Swirl" if k == "Swirl" else "") + ".png"))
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
    if "row" in args:
        row()
        return
    MADE = {**{n: None for n in LOOKS}, "WorkshopFlyers": WorkshopFlyers, "PenSign": PenSign}
    for n in [a for a in args if a in MADE] or MADE:
        K.scene()
        m = MADE[n]() if MADE[n] else look(n)
        ob = m.objects(margin=.003)
        if n in LOOKS:
            lend(m)
        png = os.path.join(OUT, n + ".png")
        ground = Model("ground").add(rbox((60, 1, 60), .1), "grass", (0, -.5, 0)).objects(uv=False)
        size = 1024 if n in LOOKS or n == "PenSign" else 256
        K.bake(m, png, beside=[] if n == "WorkshopFlyers" else [ground], **{**BAKE, **({"samples": 40, "size": min(size, 768)} if "fast" in args else {"size": size})})
        v = K.rbx([tuple(q.co) for q in ob.data.vertices])
        print("MADE %-16s %5d tris  %s .. %s" % (n, len(ob.data.polygons), np.round(v.min(0), 2), np.round(v.max(0), 2)))

        def parts(name, join=lambda p: p):
            rows = K.split(m, name, join)
            for p, o in rows:
                if p in LAID:
                    T, t = LAID[p]
                    M = np.eye(4)
                    M[:3, :3], M[:3, 3] = K.B @ T.T @ K.B, K.B @ ((0, LOOKS[n]["c"], 0) - T.T @ t)
                    o.data.transform(K.Matrix(M.tolist()))
                else:
                    o.data.transform(K.Matrix.Translation(K.B @ -np.array(AWAY.get(p, (0, 0, 0)), float)))
            return rows
        if n not in LOOKS:
            K.export(os.path.join(OUT, n), [(n + p, o, {"kind": "tint" if p == "Tint" else "paint", "shadow": n == "PenSign"}) for p, o in parts(n)],
                     **({"attributes": {"Board": [*BOARD, BOARD_Y]}} if n == "PenSign" else {}))
        else:
            L = LOOKS[n]
            check(n, ob, m.part_of, m.parts)
            more = {"attributes": {"Ring": [L["c"], L["inner"]], "Outer": round(1.67 * L["inner"], 3), "Crown": round(L["c"] + L["inner"] + 1.97 * L["inner"] / 2.9, 3),
                                   "Hinge": [*[round(float(q), 3) for q in joint(L)[:2]], HINGE[1]]}}
            kind = {"Glow": {"kind": "glow", "color": list(L["glow"])}, "Swirl": {"kind": "paint", "picture": n + "Swirl"}}
            rows = [(n + p, o, kind.get(p, {"kind": "paint", "shadow": True})) for p, o in parts(n, lambda p: p if p in ("Glow", "SpinA", "SpinB") else "Wing" + p[0] if p[1:4] == "Qui" else "")]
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
            for i, (eye, at, fov) in enumerate((((0, h, -36), (0, h, 0), 36), ((-15, 9, -19), (0, h * .95, 0), 46), ((4.5, 6.2, -12), (0, LOOKS[n]["c"], 0), 40), ((7, 7, 26), (0, h, 0), 42))):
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
