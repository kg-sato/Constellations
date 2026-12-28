"""wing_looks: SkyTreeWings, the pair of wings that grows out of the hub's Sky Tree (Cine/TreeFilm; owner, 2026-12-27: "Much finer details for the wings.
specific high quality accessories or fine tuned details."). Grown like a branch and built like a wing: an arm of twisted wood with bark rings, moss and
three joints bound in riveted gold, each with a cut gem in the colour of a branch of upgrades (green money, blue training, violet luck, pink bag); on it three
layers of leaf feathers, each of overlapping slats round a rib, with a notched edge, a turn of its own and veins of light; lanterns and leaf chains hang from
it, blossoms open at its tips, butterflies fly up. Closed from every side, in soft light (softkit). The pair of panes before it is in git (09b3dcf6).
    python tools/art/turn.py tools/art/wing_looks.py [bake] [fast] [near] [film]
bake = assets/models/HubSoft/SkyTreeWings.glb, .json, .png; `python tools/soft_swap.py Props SkyTreeWings` installs it. near, film = pictures of what is
baked, close by and through the film's own lenses: qa/tmp/treewings.

The model is a box of parts, each once, on its own origin; the film puts as many copies together as LAYOUT says (the attribute Layout, JSON). In studs, the
front looks at -Z. A bone (UpperR, ForeR, HandR; L = its mirror) runs along +X from its joint. LeafA, B, C, D run along +X from their root, both faces alike, their
light in LeafAGlow1 .. 3 from the root out. Lantern, Link hang down from 0. Blossom looks at -Z. Flit = one wing of a butterfly from its hinge along +X, FlitBody.
pose() is the film's pose in Python, for the pictures: keep it like Cine/TreeFilm giants()."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import softkit as K  # noqa: E402
from softkit import Model, Solid, ball, hoop, lathe, loft, plate, rbox, rounded, tube  # noqa: E402

OUT = os.path.join(K.ROOT, "assets", "models", "HubSoft")
QA = os.path.join(K.ROOT, "qa", "tmp", "treewings")
NAME = "SkyTreeWings"
WOOD, PALE, DARK = ((108, 66, 48), (170, 114, 76)), ((158, 108, 72), (224, 170, 118)), ((62, 38, 40), (96, 60, 52))
GEMS = {"Money": ((22, 170, 84), (150, 255, 150)), "Training": ((24, 104, 240), (140, 226, 255)), "Luck": ((116, 48, 226), (214, 160, 255)), "Bag": ((236, 58, 146), (255, 178, 220))}
BONES = {"Upper": (8.2, 1.15, .95, "Money"), "Fore": (6.6, .95, .74, "Training"), "Hand": (4.6, .74, .36, "Luck")}      # how long, how thick at either end, the gem of its first joint
# long, wide, slats a side, tones at the root and at the tip, tone of the edge that looks out from under them
LEAVES = {
    "LeafA": (10.4, 3.7, 6, ((10, 138, 116), (46, 200, 122)), ((132, 224, 66), (232, 255, 130)), ((6, 92, 84), (62, 160, 62))),
    "LeafB": (7.8, 3.3, 5, ((30, 74, 206), (44, 130, 246)), ((52, 196, 240), (160, 246, 232)), ((22, 48, 150), (30, 128, 190))),
    "LeafC": (4.6, 2.7, 4, ((98, 48, 206), (134, 84, 246)), ((196, 122, 250), (255, 196, 240)), ((66, 32, 150), (150, 74, 196))),
    "LeafD": (2.8, 1.9, 3, ((18, 128, 84), (52, 178, 90)), ((156, 222, 80), (232, 255, 150)), ((10, 86, 66), (60, 140, 60))),
}
VEIN = {"LeafA": (212, 255, 150), "LeafB": (170, 250, 255), "LeafC": (255, 206, 255), "LeafD": (226, 255, 170)}
PARTS = ["UpperR", "ForeR", "HandR", "LeafA", "LeafB", "LeafC", "LeafD", "Lantern", "Link", "Blossom", "Flit", "FlitBody"]
AWAY = {p: np.array((30.0 * (i % 4), 24.0 * (i // 4), 0)) for i, p in enumerate(PARTS)}


def board(pts, deep):
    """an outline (x, y) as a flat board with sharp edges: what lies under other things"""
    if K._area(pts) < 0:
        pts = pts[::-1]
    return out(loft([[(x, y, z) for x, y in pts] for z in (-deep / 2, deep / 2)], 30))


def lerp(a, b, t):
    return tuple(np.array(a, float) + (np.array(b, float) - np.array(a, float)) * t)


def out(s):
    return s if K._volume(s) > 0 else Solid(s.v, [q[::-1] for q in s.f], s.soft)


def bar(p, q, w, h, z=0.0, w1=None):
    """a low bar from p to q (x, y), that gets narrower toward q"""
    p, q = np.array(p, float), np.array(q, float)
    n = np.array((-(q - p)[1], (q - p)[0])) / np.linalg.norm(q - p) / 2
    return out(loft([[(*(e + n * k), z - h / 2), (*(e - n * k), z - h / 2), (*(e - n * k), z + h / 2), (*(e + n * k), z + h / 2)] for e, k in ((p, w), (q, w if w1 is None else w1))], 20))


# ------------------------------------------------------------------------------------------------ leaf feathers

def leaf(m, part):
    """a feather of slats: they lie over one another from the root out, each with a point that stands out of the edge; under them a dark leaf, on them the
    rib, in every slat a vein"""
    L, W, n, (a0, a1), (b0, b1), edge = LEAVES[part]
    o = AWAY[part]
    bow = .035 * L
    rib = lambda t: np.array((L * t, bow * math.sin(math.pi * t)))
    half = lambda t: .5 * W * (.46 + .54 * math.sin(math.pi * min(t / .92, 1) ** .8)) * (1 if t < .8 else 1 - .42 * ((t - .8) / .2) ** 1.6)
    steps = np.linspace(.04, .93, 7)
    m.add(board([tuple(rib(t) + (0, .86 * half(t))) for t in steps] + [tuple(rib(.97))] + [tuple(rib(t) - (0, .86 * half(t))) for t in steps[::-1]], .17), "leaf", o, part=part, tone=edge, up=(1, 0, 0))
    third = 3 if part == "LeafA" else 2 if part == "LeafB" else 1
    for i in range(n):
        t0, dt = .07 + .80 * i / n, .80 / n
        u = i / (n - 1)
        foot, head = lerp(a0, b0, u), lerp(a1, b1, u)
        if i % 2:                                                       # every second one a little darker: they stay apart in any light
            foot, head = [q * .88 for q in foot], [q * .93 for q in head]
        for s in (1, -1):
            w = half(t0 + .7 * dt)
            r0, r1 = rib(t0), rib(t0 + 1.32 * dt)
            tip = rib(t0 + 1.5 * dt) + (0, s * .93 * w)                      # its outer corner reaches over the next slat's: the notch in the edge
            back = rib(t0 + .52 * dt) + (0, s * .97 * w)
            pts = [tuple(r0), tuple(back), tuple(rib(t0 + 1.12 * dt) + (0, s * 1.05 * w)), tuple(tip), tuple(r1)]
            z = .024 * (i % 2) - .012
            q = plate(pts, .23 - .05 * u, .075, 1).at((0, 0, z))
            q = q.at(-np.array((0, r0[1], 0))).at(rot=(s * 3.5, 0, 0)).at((0, r0[1], 0))          # the two halves of the vane stand in a shallow V
            m.add(q, "sky" if part == "LeafB" else "violet" if part == "LeafC" else "leaf", o, part=part, tone=(foot, head), up=(.35, s, 0))
            a, b = r0 * .6 + r1 * .4, (tip * .66 + (r0 * .6 + r1 * .4) * .34)
            g = bar(a, b, .06 * W / 2.9 + .015, .30, z, .02).at(-np.array((0, r0[1], 0))).at(rot=(s * 3.5, 0, 0)).at((0, r0[1], 0))
            m.add(g, "cloud", o, part=f"{part}Glow{min(int(third * (i + .5) / n), third - 1) + 1}", keep=True)
    k = W / 3.4
    m.add(plate([tuple(rib(.80) + (0, -.2 * W)), tuple(rib(.90) + (0, -.27 * W)), tuple(rib(.985) + (0, -.12 * W)), tuple(rib(1.02)), tuple(rib(.985) + (0, .12 * W)), tuple(rib(.90) + (0, .27 * W)), tuple(rib(.80) + (0, .2 * W))], .25, .08, 1), "leaf", o, part=part, tone=(lerp(b0, b1, .3), lerp(b1, (255, 255, 255), .25)), up=(1, 0, 0))
    ts = np.linspace(0, .96, 7)
    m.add(tube([(*rib(t), 0) for t in ts], np.interp(ts, (0, .1, 1), (.15 * k + .05, .2 * k, .06)), 5, 1.0), "bark", o, part=part, tone=(PALE[0], lerp(PALE[1], (255, 244, 200), .5)), up=(1, 0, 0))
    m.add(lathe([(0, -.2), (.21 * k + .07, -.2), (.21 * k + .07, .2), (0, .2)], 8, 40).at(rot=(0, 0, 90)), "gold2", o + (*rib(.055), 0), part=part)      # a ring of gold at its quill


# ------------------------------------------------------------------------------------------------ the arm

HOOKS = [(2, 1.6, 1.85), (1, 3.3, 1.9), (1, 5.6, 1.75), (0, 5.6, 1.95), (0, 2.9, 2.15)]        # what hangs: on which bone, how far along it, how far before its middle


def gem(m, part, at, e, tone):
    """a cut stone in a gold setting that looks at -Z: a girdle, a table, eight facets; four claws"""
    face = lambda s: s.at(rot=(-90, 0, 0))
    m.add(face(lathe([(0, -.34 * e), (.74 * e, -.34 * e), (.82 * e, -.2 * e), (.82 * e, .04 * e), (.7 * e, .12 * e), (0, .12 * e)], 16, 40)), "gold", at, part=part)
    m.add(face(lathe([(0, -.1 * e), (.62 * e, -.02 * e), (.64 * e, .12 * e), (.40 * e, .40 * e), (0, .42 * e)], 8, 12, 22.5)), "violet", at, part=part, tone=tone, up=(-.3, .9, 0))
    m.add(face(lathe([(0, .38 * e), (.3 * e, .38 * e), (.26 * e, .47 * e), (0, .47 * e)], 8, 12, 22.5)), "cloud", at, part=part, tone=(lerp(tone[1], (255, 255, 255), .25), lerp(tone[1], (255, 255, 255), .75)))
    for k in range(4):
        t = math.radians(45 + 90 * k)
        m.add(rbox((.2 * e, .3 * e, .34 * e), .06 * e, 1).at(rot=(0, 0, math.degrees(t) - 90)), "gold2", at + (.68 * e * math.cos(t), .68 * e * math.sin(t), -.2 * e), part=part)


def bone(m, name):
    long, r0, r1, stone = BONES[name]
    part, o = name + "R", AWAY[name + "R"]
    r = np.random.default_rng({"Upper": 3, "Fore": 5, "Hand": 8}[name])
    bow = {"Upper": -.45, "Fore": .4, "Hand": .55}[name]
    mid = lambda t: np.array((long * t, bow * math.sin(math.pi * t), 0))
    rad = lambda t: r0 + (r1 - r0) * t
    ts = np.linspace(-.02, 1.0, 10)
    m.add(tube([mid(t) for t in ts], [rad(t) * .74 for t in ts], 8, power=2.4), "bark", o, part=part, tone=DARK)
    for k in range(4):                                                  # four strands of living wood wind round it
        tt = np.linspace(0, 1, 12)
        path = []
        for t in tt:
            a = math.radians(90 * k + 200 * t * long / 8 + 20)
            path.append(mid(t) + rad(t) * .62 * np.array((0, math.sin(a), math.cos(a))))
        m.add(tube(path, [rad(t) * (.44 + .07 * math.sin(9 * t + 2 * k)) for t in tt], 5), "bark", o, part=part, tone=(WOOD if k % 2 else PALE), up=(0, 1, -.4))
    for i, t in enumerate(np.linspace(.3, .86, 4 if name != "Hand" else 2)):       # bark rings
        w = rad(t) * 1.12
        m.add(hoop([(w * .8, -.13), (w, -.1), (w + .05, 0), (w, .1), (w * .8, .13)], 12, 40).at(rot=(0, 90, 0)), "bark", o + mid(t), (0, 0, r.uniform(-9, 9)), part=part, tone=(lerp(WOOD[0], DARK[0], .4), PALE[1]))
    for i in range({"Upper": 7, "Fore": 5, "Hand": 2}[name]):              # plates of bark and pads of moss on the side one sees
        t, a = r.uniform(.2, .94), math.radians(r.uniform(-60, 75))
        q = mid(t) + rad(t) * 1.0 * np.array((0, math.sin(a), -math.cos(a)))
        moss = i % 3 == 2
        size = (r.uniform(.5, .85), r.uniform(.34, .52), .24)
        m.add(rbox(size, .09, 1).at(rot=(math.degrees(a), 0, r.uniform(-14, 14))), "leaf" if moss else "bark", o + q, part=part, tone=((64, 132, 44), (158, 214, 78)) if moss else (WOOD[0], PALE[1]))
        if moss:
            for d in (-34, 6, 40):
                m.add(plate([(-.1, 0), (.1, 0), (.13, .3), (0, .62), (-.13, .3)], .08, .03, 1).at(rot=(-18, 0, d)), "leaf", o + q + (0, .05, -.12), part=part, tone=((70, 160, 50), (206, 246, 110)))
    for b, u, z in HOOKS:                                               # hooks of gold for what hangs, with a ring round the wood
        if b == list(BONES).index(name):
            c, w = mid(u / long), rad(u / long)
            m.add(hoop([(w * .8, -.09), (w * 1.1, -.09), (w * 1.1, .09), (w * .8, .09)], 12, 40).at(rot=(0, 90, 0)), "gold2", o + c, part=part)
            y = bow * math.sin(math.pi * u / long)
            m.add(tube([(u, y * .4, -w * .9), (u, y * .2 + .12, -w * .9 - .4 * (z - w)), (u, .16, -z + .12), (u, -.02, -z - .1), (u, -.12, -z + .06)], [.1, .09, .08, .075, .05], 6), "gold2", o, part=part)
    # the joint: a cuff of gold, two rims, a row of rivets on each, the stone, two little gold leaves beside it
    w, wide = r0 * 1.2, .6 * r0 + .3
    m.add(ball((1.86 * w, 1.86 * w, 1.86 * w), 12, 7), "bark", o, part=part, tone=(WOOD[0], PALE[1]))
    m.add(lathe([(0, -wide), (w * .98, -wide), (w * 1.02, -wide + .08), (w * 1.02, wide - .08), (w * .98, wide), (0, wide)], 18, 40).at(rot=(0, 0, 90)), "gold", o + (.9 * wide, 0, 0), part=part)
    for s in (-1, 1):
        m.add(hoop([(w * .9, -.11), (w * 1.13, -.11), (w * 1.17, 0), (w * 1.13, .11), (w * .9, .11)], 18, 40).at(rot=(0, 90, 0)), "gold2", o + (.9 * wide + s * (wide - .06), 0, 0), part=part)
        for k in range(9):
            a = math.radians(-100 + 25 * k)
            if abs(k - 4) > 1:                                          # the stone sits there
                m.add(ball((.27, .27, .27), 5, 4), "gold2", o + (.9 * wide + s * (wide - .34), w * 1.05 * math.sin(a), -w * 1.05 * math.cos(a)), part=part, tone=((230, 160, 40), (255, 244, 170)))
        m.add(plate(rounded([(0, 0), (.42, .2), (1.0, 0), (.42, -.2)], .05, 1), .16, .05, 1).at(rot=(0, 0, 90 * s)).at(rot=(-16 * s, 0, 0)), "gold2", o + (.9 * wide, s * .56 * w, -w * 1.02), part=part)
    gem(m, part, o + (.9 * wide, 0, -w * 1.06), .92 * r0 + .12, GEMS[stone])
    if name == "Hand":                                                  # it ends in a fern's curl that holds the fourth stone
        path = [mid(.94)]
        for k in range(15):
            a = math.radians(20 + 31 * k)
            q = 1.15 * .885 ** k
            path.append(mid(1.0) + (.55, .7, 0) + q * np.array((math.sin(a) * .9 - .1, -math.cos(a), 0)))
        m.add(tube(path, np.linspace(.36, .13, 16), 8), "bark", o, part=part, tone=PALE)
        gem(m, part, o + mid(1.0) + (.5, .72, -.2), .5, GEMS["Bag"])
        for t, d in ((.5, 64), (.72, 52)):
            m.add(plate([(0, -.05), (.34, .2), (.95, 0), (.34, -.2)], .1, .04, 1).at(rot=(0, 0, d)), "leaf", o + mid(t) + (0, .3 * rad(t), -.3), part=part, tone=((70, 168, 52), (206, 250, 112)))


# ------------------------------------------------------------------------------------------------ what hangs, blooms and flies

def lantern(m):
    p, o = "Lantern", AWAY["Lantern"]
    m.add(hoop([(.15, -.05), (.25, -.05), (.25, .05), (.15, .05)], 12, 40), "gold2", o + (0, -.2, 0), part=p)
    m.add(lathe([(0, -1.02), (.80, -1.02), (.86, -.94), (.50, -.62), (.22, -.44), (0, -.42)], 6, 20, 30), "gold", o, part=p)
    for k in range(6):                                                  # a roof of leaves, a post under every edge
        t = 60 * k
        m.add(plate([(-.16, 0), (.16, 0), (.27, -.42), (0, -.98), (-.27, -.42)], .1, .04, 1).at((0, 0, -.18)).at(rot=(-38, 0, 0)).at(rot=(0, t, 0)), "leaf", o + (0, -.46, 0), part=p, tone=((222, 255, 128), (48, 150, 74)) if k % 2 else ((190, 240, 110), (30, 122, 70)))
        a = math.radians(t + 30)
        m.add(rbox((.11, 1.3, .11), .04, 1), "gold2", o + (.6 * math.sin(a), -1.68, .6 * math.cos(a)), (0, t + 30, 0), part=p)
    m.add(lathe([(0, -2.52), (.3, -2.52), (.74, -2.34), (.74, -2.24), (0, -2.2)], 6, 20, 30), "gold", o, part=p)
    m.add(ball((.3, .36, .3), 8, 5), "gold2", o + (0, -2.66, 0), part=p)
    for k in range(5):
        a = math.radians(72 * k)
        m.add(tube([(.05 * math.sin(a), -2.78, .05 * math.cos(a)), (.13 * math.sin(a), -3.1, .13 * math.cos(a)), (.1 * math.sin(a), -3.45, .1 * math.cos(a))], [.06, .075, .03], 5), "bloom", o, part=p, tone=((226, 66, 146), (255, 170, 214)))
    m.add(lathe([(0, -2.26), (.44, -2.26), (.53, -2.06), (.53, -1.3), (.42, -1.0), (0, -1.0)], 8, 40), "cloud", o, part=p + "Glow", keep=True)


def link(m):
    """one link of a chain, .86 long: a ring of gold and the pair of leaves that hangs in it"""
    p, o = "Link", AWAY["Link"]
    m.add(hoop([(.13, -.045), (.21, -.045), (.21, .045), (.13, .045)], 8, 40), "gold2", o + (0, -.17, 0), part=p)
    for s in (1, -1):
        m.add(plate([(0, .02), (.24, -.16), (.2, -.46), (0, -.66), (-.06, -.3)], .11, .04, 1).at(rot=(0, 0, s * 16) if s > 0 else (0, 180, -16)).at((s * .03, -.28, s * .03)), "leaf", o, part=p, tone=((206, 252, 118), (48, 160, 84)))
    m.add(ball((.15, .15, .15), 5, 3), "gold2", o + (0, -.8, 0), part=p)


def blossom(m):
    p, o = "Blossom", AWAY["Blossom"]
    petal = [(-.12, 0), (.12, 0), (.42, .36), (.46, .72), (.27, .98), (0, .87), (-.27, .98), (-.46, .72), (-.42, .36)]
    for ring, (n, k, tilt, z, tone) in enumerate(((5, 1.0, 22, .0, ((255, 120, 184), (255, 214, 234))), (5, .62, 44, -.12, ((255, 176, 214), (255, 246, 252))))):
        for i in range(n):
            m.add(plate(petal, .16, .05, 1).at(k=(k, k, 1)).at(rot=(-tilt, 0, 0)).at((0, .1, z)).at(rot=(0, 0, 72 * i + 36 * ring)), "bloom", o, part=p, tone=tone)
    for i in range(5):
        m.add(board([(-.1, 0), (.1, 0), (.17, .5), (0, .92), (-.17, .5)], .09).at(rot=(-8, 0, 0)).at((0, .1, .14)).at(rot=(0, 0, 72 * i + 36)), "leaf", o, part=p, tone=((52, 150, 60), (170, 236, 96)))
        a = math.radians(72 * i)
        m.add(ball((.14, .14, .14), 4, 3), "gold2", o + (.2 * math.sin(a), .2 * math.cos(a), -.5), part=p)
    m.add(ball((.34, .34, .4), 8, 5), "gold2", o + (0, 0, -.34), part=p)


def flit(m):
    o = AWAY["Flit"]
    up = [(.03, .05), (.3, .74), (.62, .95), (.92, .95), (1.12, .74), (.98, .36), (.4, .02)]
    low = [(.03, .02), (.42, -.06), (.8, -.28), (.72, -.66), (.42, -.78), (.14, -.4)]
    for pts, z, tone, spot in ((up, 0, ((255, 176, 52), (255, 238, 130)), (.76, .68, .15)), (low, .05, ((255, 112, 176), (255, 196, 224)), (.52, -.46, .11))):
        c = np.mean(np.array(pts), 0)
        m.add(board(pts, .09), "ink", o + (0, 0, z), part="Flit", tone=((74, 34, 92), (104, 52, 120)))
        m.add(plate([tuple(c + (np.array(q) - c) * .76) for q in pts], .15, .04, 1), "bloom", o + (0, 0, z), part="Flit", tone=tone, up=(1, .3, 0))
        m.add(lathe([(0, -.1), (spot[2], -.1), (spot[2], .1), (0, .1)], 6, 40).at(rot=(90, 0, 0)), "cloud", o + (spot[0], spot[1], z), part="Flit")
    o = AWAY["FlitBody"]
    m.add(tube([(0, -.55, 0), (0, -.2, 0), (0, .16, 0), (0, .42, 0)], [.05, .12, .11, .13], 6), "ink", o, part="FlitBody", tone=((74, 34, 92), (124, 66, 138)))
    for s in (1, -1):
        m.add(tube([(s * .04, .46, 0), (s * .16, .78, -.04), (s * .3, .9, -.06)], [.03, .025, .045], 5), "ink", o, part="FlitBody", tone=((74, 34, 92), (124, 66, 138)))


# ------------------------------------------------------------------------------------------------ how it is put together

def layout():
    """the right wing. Bones: how long, degrees from straight out when shut and when open, the seconds in which each opens. Leaves: mesh, bone, how far along it, across it
    (+ = up), depth, degrees from its bone when shut and when open, own turn about its rib, size, when it sprouts (seconds). Hang: bone, how far along, depth, links,
    what is at the end, when. Bloom: number of the leaf at whose tip it opens, size. Fly: bone, how far along, when, how far out it goes, colour does not matter"""
    B = [[*BONES[n][:1], *w] for n, w in (("Upper", (92, 58, 0, .5)), ("Fore", (96, 30, .1, .62)), ("Hand", (100, 24, .22, .78)))]
    leaves = []

    def row(mesh, spots, depth, step, turned, size, late):
        n = len(spots)
        for i, (b, u, v, way) in enumerate(spots):                      # from the tip of the wing in to the body
            far = 1 - i / (n - 1)
            leaves.append([mesh, b, u, v, round(depth + step * i, 3), round(62 - B[b][1] + 5 * far, 1), round(way - B[b][2], 1), turned, round(size[0] + (size[1] - size[0]) * (1 - far), 3), round(late + .34 * far, 3)])

    row("LeafA", [(2, u, .1, w) for u, w in ((4.5, 66), (4.1, 52), (3.5, 39), (2.8, 26), (2.0, 13), (1.2, 1), (.3, -10))], .4, .31, 16, (1.0, .9), .24)
    row("LeafB", [(1, u, -.1, w) for u, w in ((6.0, -20), (5.0, -29), (4.0, -38), (2.9, -47), (1.8, -56), (.7, -65))] + [(0, u, -.1, w) for u, w in ((6.9, -73), (5.2, -80), (3.5, -86))], 2.6, .17, 15, (1.06, .74), .2)
    row("LeafC", [(2, u, 0, w) for u, w in ((3.9, 56), (2.8, 34), (1.7, 12), (.6, -8))] + [(1, u, 0, w) for u, w in ((5.2, -24), (3.9, -36), (2.6, -48), (1.3, -60))] + [(0, u, 0, w) for u, w in ((6.4, -72), (4.8, -79), (3.2, -86))], -1.0, .14, 20, (.92, 1.04), .3)
    row("LeafD", [(1, u, -.1, w) for u, w in ((6.2, -18), (5.0, -28), (3.8, -40), (2.6, -50))] + [(0, u, -.1, w) for u, w in ((7.4, -60), (6.1, -68), (4.8, -76), (3.5, -84))], -1.72, .06, 18, (.86, 1.1), .38)
    hang = [[b, u, -1.05 - z, n, end, due] for (b, u, z), n, end, due in zip(HOOKS, (3, 5, 4, 4, 3), ("Lantern", "Lantern", "", "", "Lantern"), (.5, .42, .46, .36, .32))]
    bloom = [[1, .85], [3, .95], [5, .85], [7, .85], [9, .95], [11, .82], [13, .88]]
    fly = [[2, 3.6, .55, 5.0], [2, 1.0, .72, 1.8], [1, 4.4, .6, 3.2], [1, 1.6, .8, -1.2], [0, 5.4, .68, 1.4]]
    return {"Root": [1.3, -1.6], "Bones": B, "Leaves": leaves, "Hang": hang, "Bloom": bloom, "Fly": fly, "Long": {k: v[0] for k, v in LEAVES.items()}}


def E(t, a, b):
    u = min(max((t - a) / (b - a), 0), 1)
    return u * u * (3 - 2 * u)


def O(t, a, b):
    return 1 - (1 - min(max((t - a) / (b - a), 0), 1)) ** 3


def thrown(t, a, b):
    x = min(max((t - a) / (b - a), 0), 1) - 1
    return 1 + 3.0 * x ** 3 + 2.0 * x ** 2


def pose(D, t):
    """[(part, 4 x 4 in the game's axes, size)] of both wings t seconds after they begin to open; the same sums as in Cine/TreeFilm"""
    rows = []

    def M(p, *turns):
        m = np.eye(4)
        r = np.eye(3)
        for q in turns:
            r = r @ K.turn(*q)
        m[:3, :3], m[:3, 3] = r, p
        return m
    for side in (1, -1):
        flip = lambda p: np.array((side * p[0], p[1], p[2]))
        at, base = np.array((*D["Root"], 0.0)), []
        for i, (long, shut, open_, a, b) in enumerate(D["Bones"]):
            way = shut + (open_ - shut) * thrown(t, a, b) + 2.0 * math.sin(3.2 * t - 1.1 * i) * E(t, .5, 1)
            k = .3 + .7 * O(t, .05 * i, .3 + .07 * i)
            d = np.array((math.cos(math.radians(way)), math.sin(math.radians(way)), 0))
            base.append((at, d, way, k))
            z = np.array((0, 0, -1.05))
            rows.append((("Upper", "Fore", "Hand")[i] + ("R" if side > 0 else "L"), M(flip(at + z), (0, 0, way if side > 0 else 180 - way)), k))
            at = at + d * long * k
        tips = []
        for i, (mesh, b, u, v, z, shut, open_, roll, size, due) in enumerate(D["Leaves"]):
            p, d, way, k = base[b]
            n = np.array((-d[1], d[0], 0))
            o, g = thrown(t, due, due + .5), O(t, due, due + .34)
            th = way + shut + (open_ - shut) * o + 1.6 * math.sin(4.6 * t - .5 * i) * E(t, .7, 1.2)
            q = p + (d * u + n * v) * k + (0, 0, z)
            tr = roll + 46 * (1 - E(t, due, due + .45)) + 3 * math.sin(4 * t + i)
            rows.append((mesh, M(flip(q), (0, 0, th if side > 0 else 180 - th), (tr if side > 0 else 180 - tr, 0, 0)), size * g))
            tips.append((q + np.array((math.cos(math.radians(th)), math.sin(math.radians(th)), 0)) * D["Long"][mesh] * size * g * .94, g, due))
        for b, u, z, n, end, due in D["Hang"]:
            p, d, way, k = base[b]
            q, g = p + d * u * k + (0, 0, z), O(t, due - .1, due + .2)
            for j in range(n + (1 if end else 0)):
                x = t - due - .05 * j
                a = 0 if x < 0 else 34 * math.exp(-2.1 * x) * math.sin(6.4 * x) * (1 - .1 * j) + 2.5 * math.sin(1.8 * t + b + .3 * j)
                last = end and j == n
                rows.append((end if last else "Link", M(flip(q), (0, 0, side * a), (0, 90 * (j % 2) if not last else 0, 0)), g * (.8 if last else 1)))
                q = q + .8 * g * np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        for i, s in D["Bloom"]:
            q, g, due = tips[i]
            rows.append(("Blossom", M(flip(q + (0, 0, -.3)), (0, 0, side * (30 * i + 60 * t))), max(s * 1.25 * thrown(t, due + .3, due + .62) if t > due + .3 else 0, .001)))
        for i, (b, u, due, far) in enumerate(D["Fly"]):
            p, d, way, k = base[b]
            x = t - due
            if x > 0:
                q = p + d * u * k + np.array((far * x + .7 * math.sin(4.2 * x + i), 5.4 * x + .5 * math.sin(6 * x + 2 * i), -2.6 - 1.4 * x))
                f, lean = 62 * math.sin(19 * x + i), side * (-14 - 12 * math.sin(4.2 * x + i))
                g = O(x, 0, .2) * .9
                rows.append(("FlitBody", M(flip(q), (-24, 0, 0), (0, 0, lean)), g))
                rows.append(("Flit", M(flip(q), (-24, 0, 0), (0, 0, lean), (0, f, 0)), g))
                rows.append(("Flit", M(flip(q), (-24, 0, 0), (0, 0, lean), (0, 180 - f, 0)), g))
    return rows


# ------------------------------------------------------------------------------------------------ baking, pictures

GLOW = {"LanternGlow": (255, 226, 150), **{f"{p}Glow{k}": c for p, c in VEIN.items() for k in (1, 2, 3)}}


def bake(fast):
    K.scene()
    m = Model(NAME, loose=True)
    for n in BONES:
        bone(m, n)
    for n in LEAVES:
        leaf(m, n)
    lantern(m), link(m), blossom(m), flit(m)
    for it in m.items:                                                  # nothing inside out
        if K._volume(it["s"]) < 0:
            it["s"] = Solid(it["s"].v, [f[::-1] for f in it["s"].f], it["s"].soft)
    m.objects(margin=.0016)
    K.bake(m, os.path.join(OUT, NAME + ".png"), faint=.85, way=[(.35, -1, .7), (.3, -1, -.6)], soft=34.0, below=.74, full=.76, size=1024, samples=40 if fast else 512)
    rows = []
    for p, o in K.split(m, NAME):
        o.data.transform(K.Matrix.Translation(K.B @ -AWAY[p.split("Glow")[0]]))
        info = {"kind": "glow", "color": list(GLOW[p])} if p in GLOW else {"kind": "paint"}
        rows.append((NAME + p, o, {**info, "shadow": False}))
        if p in ("UpperR", "ForeR", "HandR"):                           # its mirror shows the same places of the picture
            c = o.copy()
            c.data = o.data.copy()
            c.data.transform(K.Matrix.Diagonal((1, 1, -1, 1)))
            c.data.flip_normals()
            bpy.context.scene.collection.objects.link(c)
            rows.append((NAME + p[:-1] + "L", c, {**info, "shadow": False}))
    K.export(os.path.join(OUT, NAME), rows, attributes={"Layout": json.dumps(layout(), separators=(",", ":"))}, apart=True)
    D = layout()
    tri = {n[len(NAME):]: len(o.data.polygons) for n, o, _ in rows}
    print("MADE", tri, "ONE PAIR", sum(tri[p] for p, _, _ in pose(D, 2)) + sum(tri.get(p + "Glow%d" % k, 0) for p, _, _ in pose(D, 2) for k in (1, 2, 3)), "tris,", len(pose(D, 2)), "parts without light")


def stage(t, at=(0, 0, 0), night=False, tree=True):
    """what is baked, put together t seconds after it begins to open; at = the film's place between the shoulders"""
    K.scene()
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, NAME + ".glb"))
    src = {o.name[len(NAME):]: o for o in bpy.context.selected_objects if o.type == "MESH"}
    mats = {}
    for n, o in src.items():
        mat = mats.setdefault("paint", None) if n not in GLOW else None
        if n in GLOW:
            mat = bpy.data.materials.new(n)
            mat.use_nodes = True
            b = mat.node_tree.nodes["Principled BSDF"]
            c = (*[(q / 255) ** 2.2 for q in GLOW[n]], 1)
            b.inputs["Base Color"].default_value, b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, c, 1.5
            o.data.materials.clear()
            o.data.materials.append(mat)
        elif mat is None:
            mats["paint"] = K.shown(o, os.path.join(OUT, NAME + ".png"))
        else:
            o.data.materials.clear()
            o.data.materials.append(mat)
    B4 = np.eye(4)
    B4[:3, :3] = K.B
    for p, M, s in pose(json.loads(json.load(open(os.path.join(OUT, NAME + ".json"), encoding="utf-8"))["attributes"]["Layout"]), t):
        for n in [p] + [q for q in src if q.startswith(p + "Glow")]:
            c = src[n].copy()
            bpy.context.scene.collection.objects.link(c)
            T = np.eye(4)
            T[:3, 3] = at
            S = np.diag((s, s, s, 1.0))
            c.matrix_world = K.Matrix((B4 @ T @ M @ S @ np.linalg.inv(B4)).tolist()) @ src[n].matrix_world
    for o in src.values():
        o.hide_render = True
    if tree:
        bpy.ops.import_scene.gltf(filepath=os.path.join(K.ROOT, "assets", "models", "HubProps", "HubSkyTree.glb"))
        for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
            mat = bpy.data.materials.new("tree")
            mat.use_nodes = True
            a = mat.node_tree.nodes.new("ShaderNodeVertexColor")
            a.layer_name = o.data.color_attributes[0].name
            mat.node_tree.links.new(a.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
            o.data.materials.clear()
            o.data.materials.append(mat)
    K.studio(front=-1, sky=(.16, .2, .42) if night else (.55, .74, .98), sun=.7 if night else 1.3)


def cuts(t):
    """what hangs, blooms or carries a gem and yet lies in a leaf"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    trees = []
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not o.hide_render and o.name.startswith(NAME) and "Glow" not in o.name:
            M = o.matrix_world
            trees.append((o.name[len(NAME):].split(".")[0], M.copy(), BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])))
    bad = {}
    far = {}
    for i, (a, Ma, x) in enumerate(trees):
        for b, _, y in trees[i + 1:]:
            if ({a, b} & {"Lantern", "Link"} and any(q.startswith(("Leaf", "Blossom", "Lantern")) for q in ((a, b) if a != b else ()))) or a.startswith("Leaf") and b.startswith("Leaf"):
                hit = x.overlap(y)
                n = len(hit)
                if n:
                    k = " x ".join(sorted((a, b)))
                    if a in LEAVES:                                     # how far out along the leaf: near its root it is hidden
                        me = bpy.data.objects[NAME + a].data
                        far[k] = max(far.get(k, 0), max((me.polygons[p].center + bpy.data.objects[NAME + a].matrix_world.translation).x * -1 / LEAVES[a][0] for p, _ in hit))
                    bad[k] = (bad.get(k, (0, 0))[0] + 1, bad.get(k, (0, 0))[1] + n)
    print("CUTS at %.2f s" % t, bad, {k: round(v, 2) for k, v in far.items()})


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(QA, exist_ok=True)
    if "bake" in args:
        bake("fast" in args)
    if "near" in args:
        for t in (.7, 1.0, 3.0):
            stage(t, tree=False)
            cuts(t)
        K.shoot(os.path.join(QA, "near_whole.jpg"), (0, 7, -50), (0, 7, 0), 42, (1500, 1000))
        K.shoot(os.path.join(QA, "near_wrist.jpg"), (12, 7, -14), (10.5, 7.2, 0), 46, (1500, 1000))
        K.shoot(os.path.join(QA, "near_arm.jpg"), (3, 1, -12), (4.6, 3.2, 0), 46, (1500, 1000))
        K.shoot(os.path.join(QA, "near_back.jpg"), (9, 9, 26), (9, 8, 0), 46, (1500, 1000))
    if "film" in args:
        from math import atan, degrees
        fov = lambda mm: 2 * degrees(atan(12 / mm))
        H = (0, 7.4, 9.8)
        for i, (t, eye, look, mm) in enumerate(((.35, (-8.8, 10.6, -5.2), (-8.4, 13.8, 8.7), 20), (.65, (-9.2, 11.6, -3.8), (-9.4, 14.2, 8.4), 20), (.98, (-9.6, 12.4, -3), (-10, 14, 8.4), 20), (1.45, (-2.8, 5.7, -25), (0, 11.5, 5.2), 21))):
            stage(t, H, True)
            K.shoot(os.path.join(QA, f"film_{i}.jpg"), eye, look, fov(mm), (1280, 720))


if __name__ == "__main__":
    main()
