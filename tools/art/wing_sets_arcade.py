"""wing_sets_arcade (2026-12-23): the set of the Cyber Mecha film, "The level" (docs/SET_FILMS.md, Cine/SetsArcade.luau): the floating blocks of an
old jumping game, its prizes in hexagon frames (the wings' own sign, and scaled up the gate at the end), chips, a small foe, a spring, a press,
the neon town behind it in three towers and a skyline, and the six-sided table of the choose-your-hero screen.
The level is seen flat from +Z first and from all sides later. A platform's top is y = 0; a tower stands on y = 0, its windows are two sets of Glow
(the film switches the town on with them), its walls and ledges are Tint (every row of the town gets its own colour).
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_arcade.py -- [only=ArcadeBlip] [views]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setkit as T  # noqa: E402

S = T.S
NIGHT = ((.50, .42, .82), (.84, .80, .96))                              # the shade: violet
T.paint("abody", (84, 66, 172), (126, 104, 224), NIGHT)
T.paint("acap", (164, 146, 248), (222, 210, 255), NIGHT)
T.paint("adark", (46, 38, 108), (74, 62, 152), NIGHT)
T.paint("aink", (26, 22, 58), (44, 38, 88), NIGHT)
T.paint("acream", (238, 226, 252), (255, 251, 255), NIGHT)
T.paint("acoral", (232, 78, 116), (255, 142, 158), NIGHT)
T.paint("ateal", (32, 168, 172), (104, 232, 206), NIGHT)
T.paint("agold", (240, 152, 34), (255, 208, 84), S.WARM)
T.paint("agold2", (255, 206, 82), (255, 240, 162), S.WARM)
T.paint("apink", (206, 76, 186), (255, 146, 230), NIGHT)


def slab(w, h, d, r=.2):
    """a cheap box, its front and back edges round: 28 triangles"""
    return S.plate([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], d, r, 1)


def card(w, h, d, r=.5, e=.15):
    """a slab with round corners"""
    return S.plate(S.rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, 2), d, e, 1)


def hexa(r, turn=0):
    return [(r * math.sin(math.radians(60 * i + turn)), r * math.cos(math.radians(60 * i + turn))) for i in range(6)]


def post(w, h, d, c=1.2, e=.9):
    """a tower's block, its foot at 0: the long edges cut, the head and foot edges too: about 60 triangles"""
    def ring(y, k):
        a, b = w / 2 - k, d / 2 - k
        return [(a - c, y, b), (a, y, b - c), (a, y, -b + c), (a - c, y, -b), (-a + c, y, -b), (-a, y, -b + c), (-a, y, b - c), (-a + c, y, b)]
    return S.loft([ring(0, e), ring(e, 0), ring(h - e, 0), ring(h, e)], 35)


def drum(r, h, n=6, e=.8, spin=0.0):
    return S.lathe([(0, 0), (r - e, 0), (r, e), (r, h - e), (r - e, h), (0, h)], n, 35, spin)


def pad(w, h, d=.5, b=.35):
    """a lit window that stands out of its wall (+Z): 10 triangles"""
    a, c = w / 2, h / 2
    o = [(-a, -c, 0), (a, -c, 0), (a, c, 0), (-a, c, 0)]
    i = [(-a + b, -c + b, d), (a - b, -c + b, d), (a - b, c - b, d), (-a + b, c - b, d)]
    return S.Solid(o + i, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 30)


def pane(w, h):
    """a far window: 2 triangles"""
    return S.Solid([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [[0, 1, 2, 3]], 30)


def windows(m, rng, w, d, y0, cols, rows, size, step, lit=.62, sides=(0, 1, 2, 3)):
    """windows on the walls of a block w x d; some stay dark, a few are pink"""
    for k in sides:
        wide, off = (w, d / 2) if k % 2 == 0 else (d, w / 2)
        for r in range(rows):
            for c in range(cols):
                if rng.random() < lit:
                    u = (c - (cols - 1) / 2) * step[0]
                    t = math.radians(90 * k)
                    at = (u * math.cos(t) + off * math.sin(t), y0 + r * step[1], -u * math.sin(t) + off * math.cos(t))
                    if abs(u) + size[0] / 2 < wide / 2:
                        m.add(pad(*size), "glow", at=at, rot=(0, 90 * k, 0), part="GlowWinB" if rng.random() < .3 else "GlowWinA")


# ------------------------------------------------------------------------------------------------ the level

@T.model
def ArcadeGround():
    """a piece of the way, 12 wide; pieces stand side by side"""
    m = T.Set("ArcadeGround", grow=1.25, least=0, reach=12)
    m.add(S.rbox((11.7, 8.4, 9.2), .9), "abody", at=(0, -5.4, 0))
    m.add(S.rbox((12, 2.3, 10.6), .75), "acap", at=(0, -1.15, 0))
    for s in (1, -1):
        m.add(slab(10.6, .42, .4, .1), "glow", at=(0, -1.6, s * 5.3), part="GlowLine")
        m.add(card(4.5, 3.9, .7, .6), "adark", at=(-2.75, -5.5, s * 4.6))
        m.add(card(4.5, 3.9, .7, .6), "adark", at=(2.75, -5.5, s * 4.6))
        m.add(S.plate(hexa(1.15), .5, .12, 1), "acap", at=(s * 2.75, -5.5, s * 5.0))
    m.add(S.rbox((5.4, 3, 6), .6), "adark", at=(-2.3, -10.4, 0))
    m.add(S.rbox((3.2, 2.4, 4), .5), "abody", at=(3.2, -10.2, .4))
    m.add(S.rbox((2.4, 2, 2.8), .4), "abody", at=(-2.0, -12.5, 0))
    return m


@T.model
def ArcadeStep():
    """a moving step, 7 wide"""
    m = T.Set("ArcadeStep", grow=1.25, least=0, reach=8)
    m.add(S.rbox((7, 1.6, 7), .6), "acap", at=(0, -.8, 0))
    m.add(S.rbox((5.4, 1.5, 5.4), .5), "adark", at=(0, -2.1, 0))
    m.add(drum(1.9, .9, 6, .25), "glow", at=(0, -3.5, 0), part="GlowJet")
    for s in (1, -1):
        m.add(slab(5.6, .36, .4, .1), "glow", at=(0, -.85, s * 3.45), part="GlowLine")
    return m


@T.model
def ArcadeBlock():
    """a loose block, 4.2 wide, foot at 0"""
    m = T.Set("ArcadeBlock", grow=1.2, least=0, reach=8)
    m.add(S.rbox((4.2, 4.2, 4.2), .7), "abody", at=(0, 2.1, 0))
    for k in range(4):
        t = math.radians(90 * k)
        at = (2.05 * math.sin(t), 2.1, 2.05 * math.cos(t))
        m.add(card(2.7, 2.7, .5, .5), "acap", at=at, rot=(0, 90 * k, 0))
        m.add(S.plate(hexa(.62), .4, .1, 1), "glow", at=(2.25 * math.sin(t), 2.1, 2.25 * math.cos(t)), rot=(0, 90 * k, 0), part="GlowEye")
    return m


@T.model
def ArcadeHex():
    """a prize's frame (and, much bigger, the gate); its middle at 0, it faces +Z and -Z"""
    m = T.Set("ArcadeHex", loose=True, grow=1.3, least=0, reach=8)
    m.add(S.hoop([(3.0, -.5), (3.7, -.62), (3.95, -.35), (3.95, .35), (3.7, .62), (3.0, .5)], 6, 30), "acap")
    for i in range(6):
        t = math.radians(60 * i)
        m.add(S.rbox((1.5, 1.15, 1.7), .3), "adark", at=(3.62 * math.sin(t), 3.62 * math.cos(t), 0), rot=(0, 0, -60 * i))
        m.add(slab(.5, .5, 1.95, .1), "glow", at=(3.62 * math.sin(t), 3.62 * math.cos(t), 0), rot=(0, 0, -60 * i + 45), part="GlowRing")
    m.add(S.hoop([(2.72, -.22), (3.04, -.22), (3.04, .22), (2.72, .22)], 6, 30), "glow", part="GlowRing")
    m.add(S.plate(hexa(2.8), .14, .03, 1), "tint", part="TintPane")
    return m


@T.model
def ArcadeChip():
    m = T.Set("ArcadeChip", grow=1.2, least=0, reach=4)
    m.add(S.plate(S.rounded(hexa(1.12), .2, 1), .52, .14, 1), "agold")
    m.add(S.plate(hexa(.66), .72, .1, 1), "agold2")
    return m


@T.model
def ArcadeBlip():
    """a small foe who is nobody's enemy; feet at 0, looks along -Z, about 4.6 high"""
    m = T.Set("ArcadeBlip", loose=True, grow=1.15, least=0, reach=6)
    m.add(S.rbox((3.3, 2.8, 2.9), .85, 2), "acoral", at=(0, 1.95, 0))
    m.add(card(2.7, 1.75, .5, .55), "acream", at=(0, 2.15, -1.36))
    for s in (-1, 1):
        m.add(S.rbox((1.15, .72, 1.5), .28), "apink", at=(s * .8, .36, -.12))
        m.add(S.rbox((.62, .95, .9), .26), "acoral", at=(s * 1.82, 1.7, -.1), rot=(0, 0, s * 16))
        m.add(S.ball((.92, 1.12, .3), 10, 5), "glow", at=(s * .6, 2.3, -1.62), part="Eyes")
        m.add(S.ball((.52, .72, .3), 8, 5), "aink", at=(s * .54, 2.26, -1.76), part="Pupils")
        m.add(S.ball((.2, .24, .14), 6, 4), "acream", at=(s * .54 + .1, 2.44, -1.9), part="Pupils")
        m.add(S.ball((.5, .3, .2), 8, 4), "acoral", at=(s * 1.05, 1.66, -1.62))
    m.add(S.tube([(-.3, 1.72, -1.66), (-.15, 1.6, -1.69), (0, 1.56, -1.7), (.15, 1.6, -1.69), (.3, 1.72, -1.66)], .075, 5), "aink")
    m.add(S.tube([(0, 3.2, 0), (.08, 3.7, 0), (-.08, 4.2, 0)], .13, 6), "adark")
    m.add(S.ball((.85, .85, .85), 8, 6, 2.6), "glow", at=(-.08, 4.5, 0), part="GlowTip")
    return m


@T.model
def ArcadeSpring():
    """in rest its pad is 3 high; the film moves Pad and the three discs up and down: each lies at y = 0 here"""
    m = T.Set("ArcadeSpring", loose=True, grow=1.2, least=0, reach=5)
    m.add(drum(2.5, .8, 6, .2, 30), "adark")
    m.add(S.lathe([(2.0, .7), (2.3, .7), (2.3, .95), (2.0, .95)], 6, 30, 30), "glow", part="GlowFoot")
    for name, r, c in (("DiscA", 1.55, "ateal"), ("DiscB", 1.8, "acream"), ("DiscC", 1.55, "ateal")):
        m.add(S.lathe([(0, -.36), (r - .3, -.36), (r, -.1), (r, .1), (r - .3, .36), (0, .36)], 12, 50), c, part=name)
    m.add(drum(2.7, .8, 6, .22, 30), "acoral", at=(0, -.8, 0), part="Pad")
    m.add(S.lathe([(0, 0), (1.7, 0), (1.5, .12), (0, .12)], 6, 30, 30), "acream", part="Pad")
    return m


@T.model
def ArcadePress():
    """the rails stand behind the way; Ram: its underside at y = 0"""
    m = T.Set("ArcadePress", loose=True, grow=1.3, least=0, reach=10)
    for s in (-1, 1):
        m.add(post(2, 46, 2, .4, .3), "adark", at=(s * 3.4, -12, -6.6))
        for i in range(9):
            m.add(slab(2.4, .7, 2.4, .15), "acap", at=(s * 3.4, -8 + 5 * i, -6.6))
    m.add(S.rbox((8.8, 5.6, 8.8), 1.1, 2), "apink", at=(0, 4.2, 0), part="Ram")
    m.add(S.rbox((9.4, 1.9, 9.4), .6), "adark", at=(0, .95, 0), part="Ram")
    m.add(S.rbox((6, 1.8, 6), .5), "adark", at=(0, 7.6, 0), part="Ram")
    m.add(post(3.4, 34, 3.4, .7, .3), "acap", at=(0, 8, 0), part="Ram")
    for k in range(4):
        t = math.radians(90 * k)
        for x in (-2.5, 0, 2.5):
            m.add(S.plate(hexa(.95), .5, .12, 1), "glow", at=(4.35 * math.sin(t) + x * math.cos(t), 4.4, 4.35 * math.cos(t) - x * math.sin(t)),
                  rot=(0, 90 * k, 0), part="GlowLamp")
    return m


@T.model
def ArcadeSign():
    """an arrow on a post, for the way and for the walls of the town; points to +X; no words anywhere"""
    m = T.Set("ArcadeSign", grow=1.2, least=0, reach=6)
    m.add(post(.8, 4, .8, .15, .1), "adark")
    m.add(card(7.2, 4.4, 1, .8), "aink", at=(0, 5.6, 0))
    for s in (1, -1):
        for i in range(3):
            x = -1.9 + 1.7 * i
            p = [(x - .9, -1.3), (x - .1, -1.3), (x + .8, 0), (x - .1, 1.3), (x - .9, 1.3), (x, 0)]
            m.add(S.plate(p, .3, .08, 1), "glow", at=(0, 5.6, s * .55), part="GlowArrow")
    return m


@T.model
def ArcadeIcon():
    """what a hexagon at the table holds: one of the three is shown"""
    m = T.Set("ArcadeIcon", loose=True, grow=1.1, least=0, reach=4)
    for x in (-1.0, .25):
        p = [(x - .7, -1.25), (x + .15, -1.25), (x + 1.1, 0), (x + .15, 1.25), (x - .7, 1.25), (x + .2, 0)]
        m.add(S.plate(p, .6, .14, 1), "agold2", part="Fast")
    m.add(S.hoop([(1.05, -.3), (1.45, -.3), (1.45, .3), (1.05, .3)], 12, 40), "agold2", part="Long")
    m.add(slab(.3, 1.0, .5, .08), "agold2", at=(0, .36, 0), part="Long")
    m.add(slab(.3, .8, .5, .08), "agold2", at=(.3, 0, 0), rot=(0, 0, 90), part="Long")
    p = [(-.55, -1.4), (.55, -1.4), (.55, .1), (1.35, .1), (0, 1.5), (-1.35, .1), (-.55, .1)]
    m.add(S.plate(p, .6, .14, 1), "agold2", part="Power")
    return m


# ------------------------------------------------------------------------------------------------ the town

@T.model
def ArcadeTowerA():
    """three blocks on one another, 84 high"""
    m, rng = T.Set("ArcadeTowerA", grow=1.5, least=0, reach=40), random.Random(3)
    m.add(post(28, 46, 28), "tint", part="TintWall")
    m.add(post(20.5, 27, 20.5), "tint", at=(0, 46, 0), part="TintWall")
    m.add(post(13, 11, 13), "tint", at=(0, 73, 0), part="TintWall")
    for w, y in ((30.4, 45), (22.6, 72), (15, 83)):
        m.add(post(w, 2.4, w, 1.4, .5), "tint", at=(0, y - .4, 0), part="TintLedge")
    m.add(post(30, 4, 30, 1.4, .5), "tint", at=(0, 22, 0), part="TintLedge")
    windows(m, rng, 28, 28, 6, 4, 3, (3.9, 3.6), (6.3, 5.4))
    windows(m, rng, 28, 28, 30.5, 4, 3, (3.9, 3.6), (6.3, 5.2))
    windows(m, rng, 20.5, 20.5, 52.5, 3, 3, (3.8, 4.2), (5.9, 6.4))
    windows(m, rng, 13, 13, 78.6, 2, 1, (3.4, 4), (5, 5), 1)
    return m


@T.model
def ArcadeTowerB():
    """a broad house with a six-sided head, 68 high"""
    m, rng = T.Set("ArcadeTowerB", grow=1.5, least=0, reach=40), random.Random(8)
    m.add(post(36, 36, 30), "tint", part="TintWall")
    m.add(drum(12.5, 24, 6, .8), "tint", at=(0, 36, 0), part="TintWall")
    m.add(post(38.4, 2.6, 32.4, 1.4, .5), "tint", at=(0, 34.6, 0), part="TintLedge")
    m.add(drum(14.2, 2.6, 6, .5), "tint", at=(0, 59, 0), part="TintLedge")
    m.add(drum(8, 5.6, 6, .8), "tint", at=(0, 61.4, 0), part="TintLedge")
    windows(m, rng, 36, 30, 7, 5, 4, (4.2, 4), (6.6, 6.9))
    for i in range(6):                                                   # tall ones round the head
        t = math.radians(60 * i + 30)
        a = 12.5 * math.cos(math.radians(30))
        for u in (-2.9, 2.9):
            m.add(pad(3.6, 14), "glow", at=(a * math.sin(t) + u * math.cos(t), 47.6, a * math.cos(t) - u * math.sin(t)), rot=(0, 60 * i + 30, 0),
                  part="GlowWinB" if i % 2 else "GlowWinA")
    return m


@T.model
def ArcadeTowerC():
    """a slim one with collars and a mast, 126 high"""
    m, rng = T.Set("ArcadeTowerC", grow=1.5, least=0, reach=40), random.Random(5)
    m.add(post(18, 100, 18), "tint", part="TintWall")
    m.add(post(11, 9, 11), "tint", at=(0, 100, 0), part="TintWall")
    for y in (28, 60, 92):
        m.add(post(21.4, 4, 21.4, 2, .7), "tint", at=(0, y, 0), part="TintLedge")
    m.add(post(2, 17, 2, .4, .3), "tint", at=(0, 109, 0), part="TintLedge")
    m.add(S.ball((3.4, 3.4, 3.4), 8, 5, 2.8), "glow", at=(0, 127, 0), part="GlowWinB")
    windows(m, rng, 18, 18, 7, 2, 3, (5, 4.4), (7.2, 7.4), .75)
    windows(m, rng, 18, 18, 37.5, 2, 3, (5, 4.4), (7.2, 7.4), .75)
    windows(m, rng, 18, 18, 69.5, 2, 3, (5, 4.4), (7.2, 7.4), .75)
    windows(m, rng, 11, 11, 104.4, 1, 1, (5, 4.4), (5, 5), 1)
    return m


@T.model
def ArcadeSkyline():
    """the last row of the town, 150 wide, seen from +Z and -Z"""
    m, rng = T.Set("ArcadeSkyline", grow=1.5, least=0, reach=40), random.Random(12)
    x = -75.0
    for w, h, z in ((16, 70, 0), (12, 98, -6), (18, 84, 2), (11, 118, -4), (17, 92, 3), (13, 74, -5), (15, 108, 0), (12, 88, 4), (18, 72, -3), (18, 96, 1)):
        c = x + w / 2
        m.add(post(w + .6, h, 14, 1, .8), "tint", at=(c, 0, z), part="TintWall")
        m.add(post(w * .6, 7, 8, .8, .6), "tint", at=(c, h - .5, z), part="TintLedge")
        for s in (1, -1):
            for r in range(int(h * .55 / 8)):
                for k in range(2):
                    if rng.random() < .6:
                        m.add(pane(3.4, 3.8), "glow", at=(c + (k - .5) * w * .46, h - 7 - 8 * r, z + s * 7.08), rot=(0, 0 if s > 0 else 180, 0),
                              part="GlowWinB" if rng.random() < .3 else "GlowWinA")
        x += w
    return m


@T.model
def ArcadeCar():
    """a hover car, 6.4 long, looks along -Z; the film colours it"""
    m = T.Set("ArcadeCar", grow=1.15, least=0, reach=5)
    m.add(S.rbox((3.3, 1.5, 6.4), .5), "tint", part="TintBody")
    m.add(S.rbox((2.6, 1.2, 3.1), .42), "aink", at=(0, 1.05, .35))
    m.add(slab(2.6, .5, .5, .1), "glow", at=(0, -.05, -3.1), part="GlowFront")
    m.add(slab(2.7, .5, .5, .1), "glow", at=(0, .1, 3.1), part="GlowBack")
    m.add(S.rbox((2.5, .4, 4.6), .18), "glow", at=(0, -.85, 0), part="GlowFront")
    return m


# ------------------------------------------------------------------------------------------------ the hero's table

@T.model
def ArcadePlaza():
    """the deck round the table, six-sided, 34 from the middle to a corner; its top is y = -1.6, the table's hole 9 wide"""
    m = T.Set("ArcadePlaza", grow=1.5, least=0, reach=24)
    m.add(drum(33, 5, 6, .9), "abody", at=(0, -7.2, 0))
    m.add(drum(24, 5, 6, 1), "adark", at=(0, -11.4, 0))
    m.add(drum(13, 5, 6, 1), "abody", at=(0, -15.6, 0))
    m.add(S.hoop([(28.6, -.9), (33.6, -.9), (34.2, -.4), (34.2, .5), (33.6, .9), (28.9, .9)], 6, 30).at(rot=(-90, 0, 0)), "acap", at=(0, -2.3, 0))
    for i in range(6):                                                   # six plates, a joint of light between them
        t = math.radians(60 * i)
        inner, outer, gap = 10.6, 27.8, 1.1
        a = [(gap / 2, inner), (inner * .866 - gap * .43, inner / 2 + gap * .25)]
        b = [(outer * .866 - gap * .43, outer / 2 + gap * .25), (gap / 2, outer)]
        m.add(S.plate(a + b, .8, .2, 1).at(rot=(-90, 0, 0)), "acap" if i % 2 else "abody", at=(0, -2.0, 0), rot=(0, -60 * i, 0))
        m.add(slab(.5, 16.4, .5, .1).at(rot=(-90, 0, 0)), "glow", at=(19.2 * math.sin(t), -2.0, -19.2 * math.cos(t)), rot=(0, -60 * i, 0), part="GlowJoint")
        m.add(S.rbox((3.2, 3.4, 3.2), .7), "adark", at=(31.4 * math.sin(t), -.4, -31.4 * math.cos(t)), rot=(0, -60 * i, 0))
        m.add(drum(1.15, 1.5, 6, .3), "glow", at=(31.4 * math.sin(t), 1.1, -31.4 * math.cos(t)), rot=(0, -60 * i, 0), part="GlowPost")
    m.add(S.hoop([(9.5, -.3), (10.2, -.3), (10.2, .3), (9.5, .3)], 6, 30).at(rot=(-90, 0, 0)), "glow", at=(0, -1.95, 0), part="GlowJoint")
    return m


@T.model
def ArcadeTable():
    """turns in sixths; its top is y = 0"""
    m = T.Set("ArcadeTable", grow=1.6, least=0, reach=10)
    m.add(drum(9, 1.7, 6, .35), "adark", at=(0, -2.2, 0))
    m.add(drum(8, .75, 6, .3), "acap", at=(0, -.75, 0))
    m.add(S.hoop([(5.2, -.2), (5.8, -.2), (5.8, .2), (5.2, .2)], 6, 30).at(rot=(-90, 0, 0)), "glow", at=(0, -.12, 0), part="GlowInlay")
    for i in range(6):
        t = math.radians(60 * i + 30)
        a = 9 * math.cos(math.radians(30))
        m.add(slab(6.4, .62, .5, .15), "glow", at=(a * math.sin(t), -1.32, a * math.cos(t)), rot=(0, 60 * i + 30, 0), part="GlowRimA" if i % 2 else "GlowRimB")
        t = math.radians(60 * i)
        m.add(S.rbox((1.5, 1.5, 1.5), .35), "acap", at=(8.35 * math.sin(t), -.75, 8.35 * math.cos(t)), rot=(0, 60 * i, 0))
    return m


if __name__ == "__main__":
    T.run("Arcade")
