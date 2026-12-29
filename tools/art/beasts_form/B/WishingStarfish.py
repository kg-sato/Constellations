"""WishingStarfish, version B: a star that has stood up. One great eye in its breast in a closed frame under a golden brow; five arms of smooth dark flesh, each under curved golden plates
with cream hems that slide over each other, a groove of light down the back of each, two of them its legs in clawed boots. Kept as they are: the wish over its hand and the ring of stars.
Finely cut are only its things: shells, pearls, coral, barnacles, the chain with the wishes, jewels, the rays round the eye.
    python tools/art/turn.py tools/art/beasts_form/B/WishingStarfish.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _mech as Me, _s15_sea as Y  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "WishingStarfish", "slit", .2, 1.0, 4.0, .05
FACE = 7.6
CLOSE = [("ShinL", 4.6, 12, 40), ("Body", 5.4, 6, 0), ("ArmL", 5.6, 8, 40), ("Body", 8.0, 10, 180), ("ArmR", 5.6, 8, -40)]
POSE = {"LegL": (20, 0, 0), "ShinL": (-18, 0, 0), "LegR": (-20, 0, 0), "ShinR": (12, 0, 0), "Head": (10, 0, 0), "ArmL": (0, 14, 0), "ForeL": (0, 14, 0), "ArmR": (0, 14, 0), "ForeR": (0, -14, 0)}
SHADE = .75
SKIN = K.fur((96, 140, 226), (50, 70, 160), (28, 36, 100), (16, 20, 62))
TOP, HIDE, LOW, NIGHT = SKIN(.40), SKIN(), SKIN(-.42), SKIN(-.90)
GOLD = K.fur((255, 244, 172), (250, 208, 102), (206, 142, 60), (138, 84, 38))
CREAM, HORN = ((255, 255, 248), (252, 246, 234), (204, 198, 214)), ((255, 238, 170), (246, 204, 98), (196, 132, 52))
LILAC, PIT, GLOW = ((240, 232, 255), (222, 208, 250), (164, 150, 210)), ((22, 26, 66), (16, 18, 50), (8, 10, 32)), (60, 224, 255)
SHINE = (GLOW,) * 3
C, SEE, BIG = A((0, 0, 4.35)), A((0, -1.26, 4.74)), 3.05   # the middle of the star, the middle of its eye, how large that is
SHELL = [(0, (200, 110, 120)), (.45, (255, 196, 170)), (.8, (255, 255, 245)), (1, (255, 255, 245))]


class Arm:
    """one arm of the star: its line, how thick it is, the way its armour looks. t counts along it from 0 to 12"""
    def __init__(self, names, path, r0, r1, plates, front=(0, -1, 0), jewels=(1,), tip=True):
        self.names, self.plates, self.front, self.jewels, self.tip = names, plates, A(front, float), jewels, tip
        self.c, self.w = F.curve(path, 12), r1 + (r0 - r1) * (1 - np.linspace(0, 1, 13)) ** .85

    def at(self, t):
        return A([np.interp(t, range(13), self.c[:, j]) for j in range(3)])

    def frame(self, t):
        d = X.unit(self.at(min(t + 1, 12)) - self.at(max(t - 1, 0)))
        o = X.unit(self.front - d * (self.front @ d))
        return d, o, np.cross(d, o)

    def thick(self, t):
        return float(np.interp(t, range(13), self.w))

    def part(self, t):
        return self.names[0] if self.names[1] is None or t < 6 else self.names[1]

    def skin(self, a, t, up=0.0):
        """a place on it: a = degrees from its front to its side"""
        _, o, s = self.frame(t)
        g = math.radians(a)
        return self.at(t) + (s * math.sin(g) + o * math.cos(g)) * (self.thick(t) + up)


ARMS = [Arm(("Head", None), [(0, .05, 5.15), (0, .02, 6.1), (0, -.22, 7.1), (0, -.85, 8.0), (0, -1.45, 8.35)], 1.10, .24, 4, jewels=(0, 2)),
        Arm(("ArmL", "ForeL"), [(.95, 0, 4.70), (1.95, -.10, 5.02), (2.95, -.45, 4.85), (3.55, -1.15, 4.20), (3.62, -1.95, 3.55)], 1.02, .27, 5, (.25, -1, .5), (3,)),
        Arm(("ArmR", "ForeR"), [(-.95, 0, 4.75), (-1.95, -.05, 5.12), (-2.85, -.18, 5.85), (-3.25, -.45, 6.85), (-3.15, -.75, 7.75)], 1.02, .27, 5, jewels=(3,)),
        *[Arm(("Leg" + t, "Shin" + t), [(.62 * s, 0, 3.75), (1.10 * s, -.18 + y * .2, 2.85), (1.46 * s, -.28 + y * .5, 2.0), (1.68 * s, -.10 + y * .8, 1.15), (1.86 * s, -.12 + y, .40)], 1.05, .50, 4, tip=False)
          for s, t, y in ((1, "L", -.35), (-1, "R", .35))]]


def prepare(b, clay):
    parts = b.pet.parts
    for n, p in parts.items():
        if not n.startswith(("Wish", "Ring", "Lid")):
            empty(p)
    p, n = parts["LidL"], A((0, -1.0, 0))                   # one eye has one lid: the R half comes back in sculpt()
    empty(p)
    b.put("LidL", F.Skin([A([SEE + (math.cos(t) * 1.14, 0, math.sin(t) * .70) for t in np.arange(10) * math.pi / 5])], [A(GOLD(-.2)[1], float)]), studs=False)
    p.offs, p.way, p.pivot = [tuple(n)] * len(p.verts), (n, SEE), None
    parts["LidR"].kind = "later"


# ------------------------------------------------------------------------------------------------ the animal

def eye(clay):
    e = Frame(clay, "Body", SEE, R=np.eye(3), twin=False)
    K.eye_blocks(e, HIDE, GOLD(.2), GOLD(.1), PIT, fall=0, slant=0, s=BIG)
    clay.forms.pop()                                        # the kit always makes two eyes; this one stands in the middle
    clay.all.pop()                                          # and one straight brow, that is two here
    e.add(A((0, .085, -.150)) * BIG, A((.20, .012, .014)) * BIG, (0, 0, 0), SHINE, part="BodyGlow", bev=0)
    f = Frame(clay, "Body", (0, 0, 0), R=np.eye(3))
    K.brow(f, GOLD(.3), ((.06, -1.74, 5.42), (.44, -1.70, 5.60), (.98, -1.48, 5.90), (1.52, -.95, 6.20)), .28, .20)
    # a mouth below the eye: without it the breast was a machine with a lens, now it is a face
    clay.tube("Body", [(-1.16, -1.12, 3.72), (-.62, -1.44, 3.46), (0, -1.54, 3.38), (.62, -1.44, 3.46), (1.16, -1.12, 3.72)], [(.12, .10), (.32, .16), (.36, .18), (.32, .16), (.12, .10)], (0, -1, 0), PIT)
    for x, y, z, q in ((.17, -1.68, 3.38, 1.0), (.50, -1.62, 3.42, 1.25), (.84, -1.42, 3.54, .85)):
        M.thorn(clay, "Body", [(x, y, z + .34), (x, y - .03, z + .12), (x * .98, y, z + .34 - .46 * q)], (0, -1, 0), .15, (CREAM,), slim=(1, .72), twin=True)
        M.thorn(clay, "Body", [(x - .15, y + .02, z - .36), (x - .15, y - .01, z - .16), (x - .15, y + .02, z - .34 + .34 * q)], (0, -1, 0), .12, (CREAM,), slim=(1, .72), twin=True)
    clay.tube("Body", [(.02, -1.56, 2.98), (.58, -1.52, 3.05), (1.18, -1.22, 3.34), (1.52, -.78, 3.80)], [(.16, .12), (.22, .17), (.20, .16), (.08, .06)], (0, -1, -.3), GOLD(-.1), twin=True)


def star(clay):
    ring = lambda q, y: [C + A((math.sin(t) * q, y, math.cos(t) * q)) for t in np.arange(10) * math.pi / 5]       # noqa: E731
    clay.form("Body", [ring(.70, -1.02), ring(1.30, -.72), ring(1.66, -.20), ring(1.66, .22), ring(1.34, .62), ring(.70, .86)], [HIDE, HIDE, HIDE, LOW, LOW])
    for arm in ARMS:
        two = arm.names[1] is not None
        for name, a, z in ((arm.names[0], 0, 6 if two else 12), (arm.names[1], 6, 12)):
            if name:
                ts = np.linspace(a, z, 5 if two else 8)
                line, size = [arm.at(t) for t in ts], [(arm.thick(t) * .92, arm.thick(t) * .84) for t in ts]
                d = arm.frame(a)[0]                         # it begins inside the part before it, so that no joint opens
                line, size = [line[0] - d * arm.thick(a) * .55, *line], [(size[0][0] * .72, size[0][1] * .72), *size]
                clay.tube(name, line, size, arm.frame((a + z) / 2)[1], HIDE, cut=.5)
                back = [arm.skin(180, t, -.18 * arm.thick(t)) for t in np.linspace(a + .2, z - (.5 if z == 12 else 0), 5)]
                clay.tube(name + "Glow", back, [(arm.thick(t) * .17, .07) for t in np.linspace(a, z, 5)], -arm.frame((a + z) / 2)[1], SHINE, n=4)
        for t in (2.2, 4.4, 7.4, 9.4):                      # sucker feet beside the groove
            for s in (1, -1):
                M.patch(clay, arm.part(t), arm.skin, 180 - 42 * s, t, .15 * arm.thick(t) + .02, LILAC, .04, n=6)
        # the armour: each plate stands with its cream hem over the next one
        edges = np.linspace(.05, .97, arm.plates + 1) ** .92 * 12
        for k in range(arm.plates):
            y0, y1 = edges[k], min(edges[k + 1] + .35, 11.9)
            mid = arm.part((y0 + y1) / 2)
            w = arm.thick((y0 + y1) / 2)
            surf = lambda a, t, y0=y0, y1=y1, w=w, arm=arm: arm.skin(a, t, w * (.10 + .16 * (t - y0) / (y1 - y0)))                  # noqa: E731
            M.sheet(clay, mid, surf, (-104, -70, -35, 0, 35, 70, 104), (y0, y0 + (y1 - y0) * .40, y0 + (y1 - y0) * .78, y1), lambda i, j, k=k: CREAM if i == 2 else GOLD((.15, -.25)[k % 2] - .15 * i), LOW, thick=.20 * w + .06, cut=.10 * w + .02)
            if k % 2 == 0:                                  # horns at its sides
                for s in (1, -1):
                    d, o, x = arm.frame(y1 - .5)
                    p, q = surf(86 * s, y1 - .55), .35 + w * .75
                    M.thorn(clay, mid, [p - x * s * .05, p + (x * s + d * .20) * q * .45, p + (x * s * .82 + d * .72) * q * .86], o, .30 * w + .03, (HORN,), slim=(1, .72))
        if arm.tip:                                         # the point of an arm: a cream cap, a crystal of light
            d, o, x = arm.frame(12)
            r, e = arm.w[-1], arm.at(12)
            clay.tube(arm.part(11.9), [e - d * r * 1.1, e - d * r * .5, e + d * r * .3, e + d * r * .5], [(r * q, r * q) for q in (1.10, 1.36, 1.32, .96)], o, CREAM)
            clay.tube(arm.part(11.9) + "Glow", [e, e + d * r * 1.0, e + d * r * 2.0, e + d * r * 2.95], [(r * q, r * q) for q in (.80, .94, .56, .04)], o, SHINE)
    for s, t, dy in ((1, "L", -.35), (-1, "R", .35)):       # boots with three claws
        x, y, n = 1.92 * s, -.25 + dy, "Shin" + t
        clay.tube(n, [(x, y + .68, .26), (x, y + .40, .36), (x, y - .20, .36), (x, y - .62, .26)], [(.46, .22), (.66, .34), (.76, .34), (.60, .22)], (0, 0, 1), [GOLD(-.3), GOLD(-.1), GOLD(.1)])
        for k, q in ((-.48, .8), (0, 1.0), (.48, .8)):
            clay.lock(n, [(x + k, y - .36, .24), (x + k * 1.12, y - .78 * q, .36), (x + k * 1.2, y - 1.10 * q, .24), (x + k * 1.2, y - 1.34 * q, .03)], (0, 0, 1), .22 * q, .20 * q, (HORN, CREAM, CREAM), slim=(1, .84, .46))


def sculpt(b, clay):
    b.pet.parts["LidR"].kind = "lid"
    for n in ("Body", "BodyGlow"):                          # the round rim that the fine eye brings along
        empty(b.pet.parts[n])
    star(clay)
    eye(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    white, amber = (255, 255, 245), [(0, (214, 140, 44)), (.5, (255, 214, 100)), (1, (255, 240, 176))]
    for a, c, k in ((.95, 1.15, 1), (-.95, .10, .68)):      # two clear points of light in the eye
        r = .036 * BIG
        put("EyeL", X.rings([X.ring_of(6, SEE + A((r * a, -d, r * c)), A((1.0, 0, 0)), A((0, 0, 1.0)), r * k) for d in (.20, .385)], [white]))
    put("Body", Y.rays(SEE + (0, .34, 0), (0, -1, 0), 1.52, .46, 10, .32, amber, start=36, sizes=(1, .55), shape="scale"))
    # jewels on the armour
    for arm in ARMS:
        edges = np.linspace(.05, .97, arm.plates + 1) ** .92 * 12
        for k in arm.jewels:
            t = edges[k] * .45 + edges[k + 1] * .55
            d, o, _ = arm.frame(t)
            for n, s in zip((arm.part(t), arm.part(t) + "Glow"), M.gem(arm.skin(0, t, arm.thick(t) * .24), o, max(arm.thick(t) * .22, .10), GLOW, (HORN[2], HORN[1], CREAM[0]))):
                put(n, s)
    # shells: a round shield on its back, one on each shoulder with a pearl; coral and spires behind
    put("Body", Y.shell((0, .96, C[2] - 1.15), (0, 1, .10), (0, 0, 1), 2.35, SHELL, 7, 150, .20, .10, rows=3))
    for s, p, look in ((1, (1.45, -.25, 6.02), (.10, -.55, 1)), (-1, (-1.50, -.30, 6.12), (-.55, -.55, 1))):
        n = "ArmL" if s > 0 else "ArmR"
        put(n, Y.shell(A(p) + (-.35 * s, 0, .10), look, (s, 0, .10), 1.75, SHELL, 7, 165, .34, -.22, .08, rows=3), Y.pearl(A(p) + (-.30 * s, -.20, .27), .24))
    put("Body", Y.tree((.95, .75, 5.25), (.35, .45, 1), (1, .2, 0), .72, .16, 2, [(0, (180, 50, 90)), (1, (255, 128, 130))], [(0, (255, 210, 190)), (1, white)], 40, seed=5, ends=[]))
    put("Body", Y.spire((-1.05, .62, 5.35), (-.45, .35, 1), 1.15, .34, SHELL, 4, 6), Y.spire((-1.42, .55, 5.12), (-1, .30, .55), .72, .24, SHELL, 3, 5))
    crust, night = [(0, (150, 150, 190)), (1, white)], (22, 26, 78)
    put("LegL", G.barnacles(F.bare([F.loft([(.70, 0, 3.6), (1.46, -.28, 2.0)], [1.0, .80], 10)]), [(1.95, .25, 2.9), (1.6, .75, 2.6)], .19, crust, night))
    put("Head", G.barnacles(F.bare([F.loft([(0, .05, 5.15), (0, .02, 6.1), (0, -.22, 7.1)], [1.05, .86, .62], 10)]), [(-.8, .45, 6.0), (.6, .4, 6.8)], .17, crust, night))
    put("LegR", Y.seastar((-1.62, .42, 2.75), (-.8, .5, .2), .48, [(0, (170, 50, 90)), (1, (255, 140, 140))], dots=white))
    skirt = G.plaque([(-.62, .30), (.62, .30), (.50, -.45), (0, -1.15), (-.50, -.45)], amber, [(0, night), (1, (42, 56, 138))], .10, .14, .16, bend=.2)
    put("Body", G.place(skirt, (0, -.92, 2.62), (0, -1, .10)), Y.pearl((0, -1.26, 2.52), .20, n=7))
    for s, t, dy in ((1, "L", -.35), (-1, "R", .35)):
        b.solid("Shin" + t, [Me.hoop((1.88 * s, -.13 + dy, .66), (0, .08, 1), .60, .09, .10, 10, bevel=1)], (250, 244, 232))
    # the chain with the wishes that people have hung on it
    line = F.curve([(-1.42, -1.10, 6.62), (-.78, -1.66, 6.12), (0, -1.96, 5.92), (.78, -1.66, 6.12), (1.42, -1.10, 6.62)], 12)
    put("Body", X.chain(line, .34, .22, .045, "gold"))
    for i, r in ((2, .24), (4, .28), (8, .28), (10, .24)):
        put("Body", F.bare([F.gem(line[i] + (0, -.10, -.10 - r), (0, -1, .05), 5, r, r * .48, .10)]).paint(lambda c, n: F.mix((255, 206, 92), (255, 250, 214), np.clip(.4 + n[:, 2], 0, 1))))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
