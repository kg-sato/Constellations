"""film_smooth_men (2026-12-28): the men of the films in the smooth look of the creatures (docs/FORM_LOOK.md): heads, trunks and limbs of few closed pieces with wide cut edges, hair in
long broad locks, colour by place; finely cut are only their things. Sizes, origins, names of the parts and hinges are those of film_figures.py, which calls register() by itself.
    python tools/art/turn.py tools/art/film_figures.py ForgeSmith [Boreas ...]                 -> qa/film_sets/figures/<Name>.jpg
    film 7: ForgeSmith, ForgeArm (its hammer stays as it is); film 6: StarsGuide, StarsStar, StarsStarDim; film 11: OlympusKingTorso, -Head, -Upper, -Fore (wing_sets_olympus.py takes
    them); Frostfall: Boreas, FrostMan, FrostScarf, FrostMerchant"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "beasts_form", "B")]
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
import _fine as X  # noqa: E402
import film_figures as FF  # noqa: E402
import petlight as G  # noqa: E402
from _blocks import A, F, Frame  # noqa: E402

MEN = {}
WHITE = (255, 255, 255)
E3 = np.eye(3)


def soft():
    """the kit's own way to look for shade (K.light), kept to these figures: whatever else a pack builds is lit as before"""
    if not hasattr(soft, "forms"):
        was = G.forms
        K.light()
        soft.forms, G.forms = G.forms, was
    return soft.forms


class Man(FF.Figure):
    """a figure whose body is made in the clay of the creatures' kit"""
    def __init__(self, name, k, middle, rise=.09, together=True, grow=1.15, shade=.75):
        super().__init__(name, k, .25, {}, together, grow)
        self.middle, self.rise, self.shade = middle, rise, shade
        self.clay = K.Clay(middle, rise)

    def cast(self, names, **k):
        """the clay goes to the parts of the figure, names = {part of the clay: part of the figure}; then there is new clay"""
        me = self

        class Taker:
            def put(_, part, skin, studs=False):            # noqa: N805
                me.put(names.get(part, part), skin, **k)
        kit = sys.modules["_voxel"]                         # its faces lap .004 of a unit over their edges; on a giant of 12 studs a unit that stood out at every edge like
        was, kit.LAP = kit.LAP, kit.LAP / self.k            # the teeth of a postage stamp: here it is .004 of a stud
        try:
            self.clay.put(Taker())
        finally:
            kit.LAP = was
        self.clay = K.Clay(self.middle, self.rise)
        return self

    def built(self):
        was, new = G.forms, soft()
        G.forms = lambda meshes, others, size, k: new(meshes, others, size, k * self.shade)
        try:
            return super().built()
        finally:
            G.forms = was


def man(fn):
    MEN[fn.__name__] = fn
    return fn


def register(ff):
    """film_figures.smooth() calls this: these take the place of the cube figures"""
    ff.FIGURES.update(MEN)


def tri(c, up=.20, down=-.30):
    """a colour as the three tones top, side, below"""
    return tuple(tuple(np.clip(X.lighter(A(c, float), t), 0, 255)) for t in (up, 0, down))


def hoop(hx, hy, cut, prof, cols, loop=True):
    """a piece round the z axis with eight sides: prof = [(height, how far it stands off hx, hy), ...]"""
    return X.rings([X.square(A((0, 0, float(z))), E3[0], E3[1], hx + o, hy + o, cut) for z, o in prof], cols, loop=loop)


def ember(e, s=1.0, pupil=.095):
    """an eye that burns, for the window of K.eye_blocks: the ball is for a Glow part (the film gives it its colour), a dark round pupil and a point of light before it.
    e = K.eye_frame of the eye -> (ball, pupil, point) for both sides"""
    oval = lambda y, w, h, n=12, dx=0.0, dz=0.0: [e.at(A((dx + w * math.cos(t), y, dz + h * math.sin(t))) * s) for t in 2 * math.pi * (np.arange(n) + .5) / n]      # noqa: E731
    ball = X.rings([oval(.085, .36, .22), oval(.02, .30, .185), oval(-.02, .18, .12)], [WHITE])
    dark = X.rings([oval(.0, pupil, pupil * 1.12, 10), oval(-.045, pupil, pupil * 1.12, 10), oval(-.060, pupil * .72, pupil * .8, 10)], [(44, 14, 24)])
    point = X.rings([oval(-.05, .030, .030, 6, -.035, .045), oval(-.075, .026, .026, 6, -.035, .045)], [(255, 236, 200)])
    return [X.join(q, X.mirror(q)) for q in (ball, dark, point)]


# ------------------------------------------------------------------------------------------------ film 7: the smith

STONE = K.fur((160, 184, 190), (108, 130, 138), (68, 86, 100), (42, 52, 68))
LIT, ROCK, DEEP, SOOT = STONE(.40), STONE(), STONE(-.45), STONE(-.85)
HAIR = (((190, 220, 222), (150, 184, 190), (98, 128, 138)), ((224, 246, 246), (186, 216, 220), (124, 154, 164)), ((244, 255, 255), (218, 240, 242), (154, 184, 194)))      # greener than it
LEATHER, HOT, IRON = FF.LEATHER, FF.HOT, FF.IRON                        # should look: the light of the film is violet
HIDE_, NIGHT = tri((122, 54, 42)), ((58, 40, 56), (40, 28, 44), (26, 18, 30))
GOLD = X.tones("gold")


def bracer(f, part, z, half, high=.30, **k):
    """iron round a forearm with a rim of gold above and below, a burning stone in front and on both sides"""
    f.put(part, hoop(half, half, half * .36, [(z - high, -.06), (z - high, .05), (z - high * .5, .10), (z + high * .5, .10), (z + high, .05), (z + high, -.06)], [X.tones(IRON)[i] for i in (0, 1, 1, 1, 1, 0)]), **k)
    for s in (1, -1):
        f.put(part, hoop(half, half, half * .36, [(z + s * high - .06, .02), (z + s * high - .05, .13), (z + s * high + .05, .13), (z + s * high + .06, .02)], [GOLD[1], GOLD[2], GOLD[1], GOLD[0]]), **k)
    for way, r in (((0, -1, 0), .16), ((1, 0, 0), .12), ((-1, 0, 0), .12)):
        f.put(part, *X.jewel(A(way) * (half + .09) + (0, 0, z), way, r, HOT, "gold", 8, long=1.2), **k)


def pauldron(s, metal=None, trim=None, boss=None):
    """a shoulder of metal in two steps, each with one rim of gold, a boss on top; its place is the middle of its lower edge"""
    (d, m, l), GOLD, boss = X.tones(metal or IRON), trim or X.tones("gold"), boss or HOT
    got = [hoop(.94, .92, .34, [(-.16, -.04), (-.16, .02), (.06, .06), (.24, -.06), (.24, -.30)], [m, m, X.lighter(m, .08), X.lighter(m, .22)], loop=False),
           hoop(.94, .92, .34, [(-.22, -.05), (-.22, .07), (-.12, .12), (-.02, .09), (-.02, -.05)], [GOLD[0], GOLD[1], GOLD[2], GOLD[1], GOLD[0]]),
           hoop(.72, .70, .28, [(.18, -.04), (.18, .02), (.36, .02), (.54, -.12), (.62, -.36)], [m, X.lighter(m, .08), X.lighter(m, .20), X.lighter(m, .32)], loop=False),
           hoop(.72, .70, .28, [(.16, -.05), (.16, .05), (.23, .09), (.30, .06), (.30, -.05)], [GOLD[0], GOLD[1], GOLD[2], GOLD[1], GOLD[0]]),
           *X.jewel((0, 0, .60), (0, 0, 1), .24, boss, GOLD, 8, up=(0, 1, 0))]
    for i in range(3):
        got.append(X.stud(((i - 1) * .46, -.99, .02), (0, -1, 0), .07, "gold"))
        got.append(X.stud((s * 1.01, (i - 1) * .46, .02), (s, 0, 0), .07, "gold"))
    return got


def smith_head(f):
    """a broad face of stone: brow, nose and cheek bones are sculpted, the beard falls in long broad locks over the furnace"""
    clay = f.clay
    h = Frame(clay, "Head", (0, .04, 3.98), k=1.34)
    K.skull(h, ROCK, rows=B.APE["skull"])
    K.cheeks(h, ROCK, rows=B.APE["cheek"])
    mid, look = h.at((.33, -.76, .16)), X.unit((.26, -.96, -.04))
    e = K.eye_frame(clay, "Head", mid, look, ROCK)
    K.eye_blocks(e, ROCK, DEEP, SOOT, NIGHT, fall=-12, slant=-10, s=1.0)
    ball, dark, point = ember(e, 1.0, .075)
    f.put("GlowEye", ball).put("", dark, point)
    B.tube(h, [(.24, -.84, -.17), (.48, -.80, -.13), (.71, -.46, -.05), (.75, -.10, -.02)], [(.07, .05), (.14, .12), (.14, .11), (.05, .04)], (.5, -1, .5), LIT, twin=True)            # cheek bones
    B.tube(h, [(0, -.78, .36), (0, -.94, .18), (0, -1.14, -.03), (0, -1.05, -.17)], [(.12, .08), (.13, .11), (.20, .16), (.15, .08)], (0, -1, .2), LIT)                             # the nose
    B.tube(h, [(.09, -.98, .02), (.22, -.95, -.05), (.21, -.88, -.15)], [(.06, .06), (.11, .10), (.07, .06)], (.6, -1, .3), LIT, twin=True)
    # brows, moustache, the beard: below it one closed piece in nearly the same colour, so that no root is dark
    B.tube(h, [(.07, -.96, .35), (.28, -.96, .47), (.60, -.82, .56), (.88, -.44, .64)], [(.08, .07), (.16, .12), (.14, .11), (.03, .03)], (.1, -.6, 1), [HAIR[1], HAIR[1], HAIR[2]], twin=True)
    clay.tube("Beard", [(0, -.50, 3.62), (0, -.80, 3.36), (0, -.96, 2.90), (0, -1.06, 2.50)], [(.92, .36), (1.04, .44), (.78, .32), (.30, .14)], (0, -1, .2), HAIR[0])
    for x, y, z0, long, w in ((.79, -.20, .10, 1.62, .30), (.72, -.46, -.22, 1.55, .30)):                       # from the temples down, over his jaw
        p = h.at((x, y, z0))
        clay.lock("Beard", [p, p + (.12, -.20, -.40 * long), p + (.04, -.38, -.74 * long), p + (-.16, -.40, -1.04 * long)], (1, -.7, .1), w, .16, HAIR, slim=(1, .95, .62), twin=True)
    for x, y, z0, long, w, tone in ((.50, -.70, -.40, 1.40, .30, 0), (.17, -.80, -.42, 1.72, .30, 0), (.36, -.88, -.30, 1.32, .27, 1), (0, -.94, -.30, 1.62, .31, 1)):
        for s in ((1, -1) if x else (1,)):
            p = h.at((x * s, y, z0)) + (0, .022 * (s < 0), 0)
            q = [p, p + (x * s * .30, -.22, -.40 * long), p + (x * s * .22, -.20, -.74 * long), p + (-x * s * .10, -.10, -long)]
            clay.lock("Beard", q, (.5 * x * s, -1, .15), w, .16, (HAIR[tone], HAIR[1], HAIR[2]), slim=(1, .94, .60))
    for s in (1, -1):
        up = s < 0
        B.tube(h, [(.02 * s, -1.03 - .02 * up, -.18), (.30 * s, -1.06, -.22), (.62 * s, -.94, -.42), (.84 * s, -.80, -.72), (.98 * s, -.80, -.80)], [(.10, .08), (.19, .14), (.17, .13), (.10, .08), (.03, .03)],
               (.2 * s, -1, .4), [HAIR[1], HAIR[1], HAIR[2], HAIR[2]], part="Beard")
    f.put("", X.rings(*X.turned((0, -1.36, 2.12), (0, .12, 1), [(-.09, .15), (-.09, .25), (0, .28), (.09, .25), (.09, .15)], [GOLD[i] for i in (1, 2, 2, 1, 0)], 8), loop=True))
    return h


def smith_helm(f):
    """a cap of iron: a band with rivets and a stone, a comb of gold, plates over his ears"""
    m, at = X.tones(IRON)[1], (0, -.03, 4.62)
    f.put("", hoop(.90, .86, .30, [(-.06, -.08), (.10, .0), (.40, -.02), (.66, -.18), (.82, -.44)], [X.lighter(m, -.1), X.lighter(m, .05), X.lighter(m, .16), X.lighter(m, .28)], loop=False), to=at)
    f.put("", hoop(.90, .86, .30, [(-.04, -.04), (-.04, .08), (.05, .12), (.18, .12), (.26, .08), (.26, -.04)], [GOLD[i] for i in (0, 1, 2, 2, 1, 0)]), to=at)
    for s in (1, -1):
        for y in (-.50, 0, .50):
            f.put("", X.stud((s * 1.02, y, .11), (s, 0, 0), .075, "silver"), to=at)
        f.put("", X.stud((s * .52, -.98, .11), (0, -1, 0), .075, "silver"), to=at)
        f.put("", X.plate((s * 1.02, .06, .02), (s, -.12, 0), (0, -.10, -1), .36, 1.02, IRON, .10, .16), to=at)
    comb = [(-.96, 4.84), (-1.00, 5.16), (-.72, 5.52), (-.20, 5.74), (.34, 5.68), (.74, 5.34), (.82, 4.86)]
    f.put("", X.rings([[(x * w, y, z) for y, z in A(comb) * (g, 1) + (0, d)] for x, w, g, d in ((-1, .15, 1, 0), (-1, .06, 1.03, .06), (1, .06, 1.03, .06), (1, .15, 1, 0))], [GOLD[1], GOLD[2], GOLD[1]]))
    f.put("", *X.jewel((0, -1.02, 4.80), (0, -1, .1), .19, HOT, "gold", 8, long=1.3))


def furnace(f):
    """a round mouth in his chest with a deep rim, bars, and a fire behind them: a bed of embers (GlowBed), stepped flames (GlowFire) and their hotter hearts (GlowCore)"""
    at, out = A((0, -1.10, 1.72)), (0, -1, 0)
    iron = X.tones(IRON)
    rows, cols = X.turned(at, out, [(-.30, .64), (-.30, .94), (.10, .97), (.23, .88), (.23, .80), (.34, .75), (.34, .66), (.02, .64)], [iron[0], iron[1], GOLD[2], GOLD[1], iron[1], GOLD[2], GOLD[1], GOLD[0]], 16)
    f.put("", X.rings(rows, cols, loop=True))
    for i in range(8):
        t = math.pi / 4 * i + math.pi / 8
        f.put("", X.stud(at + (.84 * math.cos(t), -.22, .84 * math.sin(t)), out, .07, "gold", 6))
    for x in (-.32, 0, .32):
        z = math.sqrt(.64 ** 2 - x * x)
        f.put("", X.beam((x, -1.37, 1.72 - z), (x, -1.37, 1.72 + z), (0, -1, 0), (1, 0, 0), .08, .10, iron[1]))
    f.put("GlowBed", X.rings(*X.turned(at, out, [(.02, .65), (.09, .65)], [WHITE], 16)))                   # just before the stone of his chest, which would hide it

    def step(part, x, z0, z1, w, front):
        ring = lambda y: [(x - w, y, z0), (x + w, y, z0), (x + w, y, z1), (x - w, y, z1)]                   # noqa: E731
        f.put(part, X.rings([ring(-1.17), ring(front)], [WHITE]))
    for x, high, w in ((-.48, .44, .10), (-.27, .86, .12), (-.02, .66, .13), (.21, 1.02, .12), (.45, .56, .11)):   # each flame in three steps, the hearts lower and before them
        foot = 1.72 - math.sqrt(.66 ** 2 - x * x)                                                            # its corners go in behind the rim
        for part, k, q, front in (("GlowFire", 1, 1, -1.23), ("GlowCore", .56, .55, -1.27)):
            for lo, hi, wide, dx in ((0, .46, 1, 0), (.46, .76, .66, .10), (.76, 1, .34, -.10)):
                step(part, x + dx * w * q, foot + lo * high * k, foot + hi * high * k, w * wide * q, front)


def crack(clay, veins, path, w=.09):
    """fire deep in the stone along a broken line on his front: a dark edge, a glow in it and a thin white-hot core; it runs out thin at both ends. veins = the clay it is made in: in the
    body's own clay it would cut his layers into thousands of pieces"""
    way, p = A((0, -1, 0), float), [A(q, float) for q in path]
    p = [a + (z - a) * i / 2 for a, z in zip(p, p[1:]) for i in range(2)] + [p[-1]]
    q = A([clay.hit("Body", a, way) for a in p])
    n = len(q) - 1
    for i, (a, z) in enumerate(zip(q, q[1:])):
        a, z = A((a[0], min(a[1], z[1]), a[2])), A((z[0], min(a[1], z[1]), z[2]))                            # over a step of the stone it goes straight on
        k = w * (1 - .62 * abs(2 * (i + .5) / n - 1))
        for part, wide, thick, tone in (("GlowFire", 1, .045, (WHITE,) * 3), ("GlowCore", .40, .055, (WHITE,) * 3)):
            veins.bar(part, a, z, way, k * wide, thick, tone, cut=(-.08, 1.08), twin=True)
        side = X.unit(np.cross(z - a, way)) * k * 1.16
        for s in (1, -1):
            veins.bar("Soot", a + side * s, z + side * s, way, k * .24, .075, NIGHT, cut=(.02, .98), twin=True)


@man
def ForgeSmith():
    """from the hips up, 60 studs high over the anvil's face, 60 from shoulder to shoulder; a furnace burns in his chest, its fire runs through the stone. The right arm is ForgeArm"""
    f = Man("ForgeSmith", FF.SMITH, 2.2)
    clay = f.clay
    up = (0, -1, 0)
    clay.tube("Body", [(0, .04, z) for z in (-.20, .30, 1.0, 1.70, 2.35, 2.86, 3.20, 3.62)], [(1.18, .82), (1.20, .86), (1.34, .94), (1.58, 1.0), (1.72, .98), (1.34, .80), (.80, .64), (.62, .56)], up,
              [ROCK, ROCK, ROCK, ROCK, LIT, LIT, DEEP])
    clay.tube("Body", [(.62, -.72, 2.98), (1.04, -.96, 2.72), (1.24, -1.02, 2.22), (1.10, -.90, 1.72)], [(.28, .10), (.48, .24), (.48, .26), (.26, .10)], (.25, -1, 0), LIT, twin=True)              # breast
    clay.tube("Body", [(0, -.84, .86), (0, -.94, .62), (0, -.94, .22), (0, -.84, -.10)], [(.46, .10), (.70, .20), (.66, .20), (.44, .10)], up, LIT)                                                     # belly
    clay.tube("Body", [(1.02, .02, 2.46), (1.56, .02, 2.50), (2.06, 0, 2.42), (2.44, 0, 2.26)], [(.48, .52), (.68, .74), (.68, .74), (.40, .46)], up, ROCK, twin=True)                                # shoulders
    clay.tube("Body", [(.62, .66, 2.96), (.86, .92, 2.40), (.80, .94, 1.70), (.60, .78, .90)], [(.34, .10), (.56, .20), (.48, .18), (.26, .08)], (.2, 1, 0), DEEP, twin=True)                          # back
    # his left arm lies on the anvil
    B.arm(clay, "L", (1.95, 0, 2.12), (2.50, -.74, .92), (1.52, -1.98, .56), (.70, .52, .64, .46), (LIT, ROCK, DEEP), names=("Body", "Body"))
    B.fist(clay, "BodyL", (1.42, -2.10, .54), (-.62, -.78, 0), (0, 0, -1), 1, .98, (LIT, ROCK, DEEP))
    veins = K.Clay(f.middle, f.rise)
    for path in ([(.90, 0, 1.92), (1.14, 0, 2.12), (1.06, 0, 2.34), (1.36, 0, 2.52), (1.32, 0, 2.70)], [(1.14, 0, 2.12), (1.34, 0, 2.10), (1.42, 0, 1.96)],
                 [(.56, 0, .98), (.80, 0, .74), (.70, 0, .50), (.94, 0, .24)], [(.80, 0, .74), (1.02, 0, .72), (1.08, 0, .56)]):
        crack(clay, veins, path)                                                                                                                                                                   # fire in the stone
    strap = [clay.hit("Body", (.52, 0, z), (0, 1, 0)) + (0, .055, 0) for z in (3.10, 2.6, 2.0, 1.4, .8, .1)]
    clay.tube("Strap", strap, [(.17, .06)] * len(strap), (0, 1, 0), HIDE_, twin=True)
    clay.tube("Skirt", [(0, .02, z) for z in (.0, -.30, -1.3, -2.0, -2.07)], [(1.18, .84), (1.26, .90), (1.38, .98), (1.42, 1.0), (1.34, .94)], up, tri((104, 46, 40)))
    smith_head(f)
    f.cast({n: "" for n in ("Body", "BodyL", "BodyR", "Head", "Beard", "Strap", "Skirt")})
    f.clay = veins
    f.cast({"Soot": ""})
    bones = FF.limb(A((2.50, -.74, .92)), A((1.52, -1.98, .56)))
    bracer(f, "", -.98, .52, rot=bones, to=A((2.50, -.74, .92)))
    # apron, belt, furnace, shoulders, helm
    f.put("", X.plate((0, -1.04, -.12), (0, -1, 0), (0, 0, -1), .84, 1.94, LEATHER, .11, 0, ridge=False))
    for s in (1, -1):
        f.put("", X.plate((s * 1.42, -.12, -.12), (s, 0, .04), (0, 0, -1), .60, 1.7, LEATHER, .10, 0, ridge=False))
        for x in (.62, .90):
            f.put("", X.stud((s * x, -1.10, -.12), (0, -1, 0), .11, "gold", 8))
        f.put("", *pauldron(s), rot=FF.turn(0, s * 14, 0), to=(s * 1.88, 0, 2.86))
    f.put("", X.cuff((-1.34, -.94, -.36), (1.34, .94, .12), LEATHER, "gold", .14, .07, stitches=False, buckle=True))
    furnace(f)
    smith_helm(f)
    return f


@man
def ForgeArm():
    """his right arm in two pieces, each from its joint down: Upper 18 long, Fore 19 to the middle of the fist"""
    f = Man("ForgeArm", FF.SMITH, -.8, together=False, grow=1.25)
    clay = f.clay
    elbow, wrist = A((0, 0, -1.5)), A((0, 0, -2.52))
    B.arm(clay, "R", (0, 0, 0), elbow, wrist, (.66, .52, .62, .46), (LIT, ROCK, DEEP), out=(1, -.4, 0))
    B.fist(clay, "ForeR", wrist, (0, 0, -1), (1, 0, 0), -1, .98, (LIT, ROCK, DEEP))
    f.cast({"ArmR": "Upper", "ForeR": "Low"})
    for v, t, c, n in f.parts.pop("Low"):                   # the forearm is built where it hangs, its own 0 is the elbow
        f.add("Fore", (v - elbow, t, c, n))
    f.put("Upper", hoop(.55, .55, .20, [(-1.02, .0), (-1.02, .09), (-.94, .13), (-.70, .13), (-.62, .09), (-.62, .0)], [X.tones(IRON)[i] for i in (0, 1, 1, 1, 1, 0)]),
          hoop(.55, .55, .20, [(-.64, .04), (-.63, .16), (-.55, .16), (-.54, .04)], [GOLD[1], GOLD[2], GOLD[1], GOLD[0]]))
    bracer(f, "Fore", -.74, .52)
    return f


# ------------------------------------------------------------------------------------------------ Frostfall: Boreas, and what a player gets of him

SKY = K.fur((200, 232, 255), (120, 188, 250), (66, 134, 230), (36, 84, 186))
SKIN, FAIR, SHADE = SKY(), SKY(.45), SKY(-.5)
CLOUD = (((238, 247, 255), (212, 231, 254), (146, 186, 244)), ((222, 239, 255), (188, 216, 252), (124, 170, 238)), ((190, 224, 255), (134, 192, 252), (82, 142, 232)))      # three whites
ROSE, NOSE = tri((255, 150, 164)), ((255, 190, 176), (255, 146, 142), (226, 100, 116))
RED, WINE, SNOWY = tri((226, 40, 58)), tri((196, 26, 48)), ((250, 252, 255), (236, 242, 255), (186, 200, 238))
INKY = FF.INKY
TIPPED = (CLOUD[0], CLOUD[0], CLOUD[1], ((132, 200, 255), (74, 156, 248), (40, 108, 214)))


def cloth(at, rx, ry, thick, high, tones, tilt=0.0, wave=.05, n=16, square=.80, seed=0.0):
    """a ring of thick cloth round a neck, one closed piece with soft edges that rises and falls a little: rx, ry = its inside, tones = (top, side, below)"""
    at, rows, e = A(at, float), [], A(tones, float)
    for x, z in ((0, -.62), (.45, -1), (.92, -.55), (1, .25), (.62, .92), (.10, 1), (-.05, .55)):
        ring = []
        for t in 2 * math.pi * (np.arange(n) + .5) / n:
            c, s = (np.sign(q) * abs(q) ** square for q in (math.cos(t), math.sin(t)))
            swell = 1 + .10 * math.sin(3 * t + seed)
            ring.append(at + ((rx + thick * x * swell) * c, (ry + thick * x * swell) * s, high * z + tilt * math.sin(t) + wave * math.sin(2 * t + seed)))
        rows.append(ring)
    return X.rings(rows, [e[2], e[2], e[1], e[1], e[0], e[0], e[2]], loop=True)


def ribbon(clay, part, path, out, wide, thick, tones, fringe=None):
    """the end of a scarf in one closed piece along a path: tones = one for each stretch of it, fringe = the tones of five threads at its end"""
    path, o = [A(p, float) for p in path], X.unit(out)
    clay.tube(part, path, [(wide * (.94 if i in (0, len(path) - 1) else 1), thick) for i in range(len(path))], o, tones, cut=.45)
    if fringe:
        d = X.unit(path[-1] - path[-2])
        x = np.cross(d, X.unit(o - d * (o @ d)))
        for i in range(5):
            p = path[-1] + x * wide * (-.74 + .37 * i) - d * .04
            clay.tube(part, [p, p + d * (.24 + .03 * (i % 2)), p + d * (.36 + .03 * (i % 2))], [(wide * .15, thick * .62), (wide * .15, thick * .62), (wide * .08, thick * .3)], o, list(fringe), n=4)


def whirl(f, part, at, rings, way=1):
    """a small whirlwind out of thick rings that lean to and fro, each one closed piece, with wisps that fly off them. rings = [(z, radius, how thick, half height, tone), ...] from above"""
    at, clay = A(at, float), f.clay
    for i, (z, r, thick, high, tone) in enumerate(rings):
        lean = .16 * high * (-1) ** i * 2
        f.put(part, cloth(at + (0, 0, z), max(.02, r - thick), max(.02, (r - thick) * .90), thick, high, CLOUD[tone], lean, .03, 14, 1.0, 1.3 * i))
        for k in range(2 if r > .5 else 1):
            a = way * np.radians((0, 28, 56, 80)) + 2.4 * i + math.pi * k + .6
            path = [at + (math.sin(q) * r * g, -math.cos(q) * r * .92 * g, z + lean * -math.cos(q) + high * e) for q, g, e in zip(a, (.86, 1.02, 1.16, 1.34), (.0, .2, .5, 1.0))]
            clay.lock(part, path, (math.sin(a[1]), -math.cos(a[1]), .5), high * .92, thick * .42, (CLOUD[max(0, tone - 1)],) * 3, slim=(1, .92, .55))


def ball(clay, part, at, rx, ry, rz, tones, n=12, square=.82, levels=((-1, .56), (-.80, .83), (-.34, .98), (.24, 1.0), (.70, .86), (1.0, .56)), **k):
    """a heap of snow in one closed piece: a round body whose plan is a soft square"""
    at, rows = A(at, float), []
    for z, q in levels:
        rows.append([at + (rx * q * np.sign(math.cos(t)) * abs(math.cos(t)) ** square, ry * q * np.sign(math.sin(t)) * abs(math.sin(t)) ** square, rz * z) for t in 2 * math.pi * (np.arange(n) + .5) / n])
    clay.form(part, rows, tones, k=len(clay.all) + len(clay.forms), **k)


def socket(clay, part, mid, w, h, y0, y1, skin, lid, low=.74, n=12):
    """a round friendly eye socket in one closed frame that grows out of the face: mid = the middle of the L eye on the face, w, h = half its window, y0 = in the skull, y1 = its front;
    low = how far the lower lid is open: it is pushed up as in a smile. Behind the window lies the shut lid"""
    def ring(y, g):
        t = 2 * math.pi * (np.arange(n) + .5) / n
        return [A(mid) * (1, 0, 1) + ((w + g) * math.cos(a), y, (h + g) * math.sin(a) * (1 if math.sin(a) > 0 else low + (1 - low) * min(1, g * 3))) for a in t]
    clay.form(part, [ring(y0, .25), ring(y1 + .10, .18), ring(y1, .09), ring(y1 + .01, .02), ring(y0, 0)], [skin, skin, lid, SHADE], twin=True, solid=False)
    clay.form(part, [ring(y1 + .27, .05), ring(y1 + .23, .05), ring(y1 + .20, -.06)], [lid, lid], twin=True)


def happy_eye(f, part, x, z, y, w, h, iris, look=0.0, n=14):
    """a large friendly eye that lies flat on a face: white, a blue iris with rays, a dark pupil, two points of light"""
    deep, (cx, cz) = X.lighter(A(iris, float), -.42), (x - look, z - .02)
    f_ = lambda *a: FF.slab_(f, part, *a)                                                                      # noqa: E731
    f_(FF.oval(x, z, w, h, n), y + .03, y - .02, (244, 249, 255), .02, .1)
    f_(FF.oval(cx, cz, w * .78, h * .80, n), y, y - .055, INKY, .02)
    f_(FF.oval(cx, cz, w * .68, h * .70, n), y - .04, y - .085, iris, .02, .3)
    ray = lambda q, big, small: [(cx + w * (big if i % 2 else small) * math.cos(a), q, cz + h * (big if i % 2 else small) * math.sin(a)) for i, a in enumerate(math.pi * np.arange(16) / 8)]      # noqa: E731
    f.put(part, X.rings([ray(y - .07, .40, .40), ray(y - .075, .65, .43), ray(y - .10, .65, .43), ray(y - .103, .38, .38)], [deep]))        # its ends are round: a star cannot be closed flat
    f_(FF.oval(cx, cz, w * .32, h * .36, 10), y - .09, y - .12, INKY, .01)
    for dx, dz, r in ((-.24, .32, .21), (.26, -.32, .11)):
        f_(FF.oval(cx + dx * w, cz + dz * h, r * w, r * w, 8), y - .092, y - .145, (255, 255, 255), .01)


def blush(at, out, w, h):
    """a round rosy patch on a cheek"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0), o))
    return X.rings([X.ring_of(12, A(at, float) + o * d, x, np.cross(o, x), w * k, h * k) for d, k in ((-.10, 1), (.045, 1), (.075, .84))], [ROSE[1], ROSE[0]])


def mitten(clay, part, c, R, side, k, tones, thumb):
    """a thick mitten in two closed pieces, its opening looks up: c = its middle, R = how it is turned, side = 1 for his left hand, k = 1 for one 1.3 wide"""
    g = Frame(clay, part, c, R=R, k=k)
    B.tube(g, [(0, .02, .56), (0, 0, .30), (0, 0, -.28), (0, -.04, -.58)], [(.46, .46), (.67, .66), (.66, .64), (.44, .42)], (0, -1, 0), tones, cut=.42)
    B.tube(g, [(-.40 * side, -.28, .30), (-.74 * side, -.40, .18), (-.84 * side, -.42, -.12), (-.80 * side, -.40, -.30)], [(.18, .18), (.25, .26), (.24, .25), (.13, .14)], (0, -1, 0), thumb)


def laurel(f, part, rx, ry, at, tip, n=7, step=23, first=10, size=1.0, square=.75, berries=True):
    """a wreath of gold: a round stem, leaves in pairs that meet over the brow, berries between them"""
    p = lambda t, k=0.0: A(((rx + k) * np.sign(math.cos(t)) * abs(math.cos(t)) ** square, (ry + k) * np.sign(math.sin(t)) * abs(math.sin(t)) ** square, 0))                                    # noqa: E731
    ring = [p(2 * math.pi * (i + .5) / 16) for i in range(16)]
    f.put(part, X.rings([[q * (1 + k / rx) + (0, 0, z) for q in ring] for k, z in ((-.05, -.09), (.06, -.07), (.09, 0), (.06, .07), (-.05, .09))], [GOLD[0], GOLD[1], GOLD[2], GOLD[1], GOLD[0]], loop=True), rot=tip, to=at)
    for s in (1, -1):
        for i in range(n):
            t = math.radians(-90 + s * (first + step * i))
            c, out = p(t), X.unit((math.cos(t), math.sin(t), 0))
            side = A((-out[1], out[0], 0)) * -s
            for up, k in ((.9, 1.0), (-.32, .8)):
                f.put(part, K.leaf(c + out * .08, out + A((0, 0, .15 * up)), A((0, 0, 1.0)) * up + side * .55, .80 * k * size, .22 * k * size, .07, GOLD), rot=tip, to=at)
            if berries and i % 2:
                f.put(part, X.stud(c + out * .12 + (0, 0, .02), out, .09, ((190, 24, 48), (236, 60, 76), (255, 150, 150)), 7), rot=tip, to=at)


def cloud_beard(clay, part, rows, tones, y=.50, curl=.16, thick=.17):
    """a broad beard of long locks: rows = [(x, y, z, long, wide, tone), ...] of the L side and the middle, those that lie below first; each swells forward and ends in a curl"""
    for x, y0, z0, long, w, tone in rows:
        for s in ((1, -1) if x else (1,)):
            p, g = A((x * s, y0 - .022 * (s < 0), z0)), 1 if s > 0 else -1
            q = [p, p + (x * s * .10, -y * .84, -.36 * long), p + (x * s * .06, -y, -.72 * long), p + (x * s * .04 + g * curl * (1 if x else .6), -y * .82, -.99 * long)]
            clay.lock(part, q, (.35 * x * s, -1, .18), w, thick, (tones[tone], tones[max(0, tone - 1)], tones[0]), slim=(1, .95, .58))


@man
def Boreas():
    """the mighty and jolly north wind, 24 high, 0 = his middle: a round face with full cheeks and laughing eyes, a broad beard and a crest of long white locks, a barrel of a chest over a
    whirlwind, great wings, the gold laurel, red mittens, the red scarf. Flight/EventArrival has the joints and swaps Eyes with Happy and Smile with Laugh and Oh"""
    f = Man("Boreas", FF.BK, 0, together=False)
    clay, FACE = f.clay, -1.66
    two = dict(twin=True)
    # ---- the head: one round piece, cheeks, muzzle, nose; hair grows over it from the brow to the neck
    clay.form("Head", [[(a * (w1 if z > .5 else w0) - np.sign(a) * (c if abs(z - .5) == .5 and k else 0), y, z0 + (z1 - z0) * z + (c if z == 0 else -c) * (not k)) for a, z, k in
                        ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, 0, 0), (-1, 0, 1))]
                       for y, z0, z1, w0, w1, c in ((1.35, .80, 2.55, 1.05, .95, .35), (.80, .38, 3.02, 1.48, 1.30, .46), (-.30, .25, 3.12, 1.64, 1.44, .50), (-1.10, .32, 3.0, 1.58, 1.34, .46), (-1.64, .62, 2.55, 1.22, 1.0, .36))], SKIN)
    clay.tube("Head", [(0, -1.02, .16), (0, -1.24, .40), (0, -1.28, 1.0), (0, -1.16, 1.36)], [(.70, .20), (.98, .40), (.98, .41), (.70, .30)], (0, -1, 0), FAIR)
    clay.tube("Head", [(.78, -1.42, .64), (.96, -1.54, .78), (1.10, -1.60, 1.00), (1.15, -1.58, 1.24), (1.12, -1.48, 1.44), (1.06, -1.38, 1.54)], [(.16, .10), (.32, .22), (.40, .29), (.39, .28), (.28, .20), (.14, .10)], (.40, -1, .1), FAIR, cut=.46, **two)
    clay.tube("Head", [(0, -1.58, 2.02), (0, -1.74, 1.74), (0, -1.98, 1.48), (0, -1.88, 1.24)], [(.15, .08), (.20, .14), (.34, .27), (.22, .12)], (0, -1, .2), [SKIN, NOSE, NOSE])
    clay.tube("Head", [(1.48, -.10, 1.30), (1.72, .02, 1.42), (1.80, .06, 1.78), (1.62, 0, 2.02)], [(.16, .08), (.28, .14), (.28, .14), (.14, .08)], (.4, -1, 0), SKIN, **two)
    socket(clay, "Head", (.73, 0, 1.86), .39, .41, -1.45, FACE - .21, SKIN, FAIR, .52)
    clay.tube("Hair", [(0, -1.00, 2.86), (0, -.30, 3.06), (0, .70, 2.86), (0, 1.34, 2.05), (0, 1.40, 1.10), (0, 1.10, .42)], [(1.02, .20), (1.44, .36), (1.52, .46), (1.50, .40), (1.40, .32), (1.0, .16)], (0, .7, 1), CLOUD[1])
    B.tube(Frame(clay, "Hair", (0, 0, 0)), [(.20, -1.74, 2.56), (.62, -1.84, 2.76), (1.14, -1.62, 2.74), (1.56, -1.16, 2.48)], [(.09, .08), (.17, .15), (.15, .13), (.03, .03)], (.2, -1, .8), [CLOUD[0]] * 3, **two)
    B.tube(Frame(clay, "Hair", (0, 0, 0)), [(.04, -1.88, 1.20), (.34, -1.96, 1.20), (.70, -1.88, 1.24), (1.00, -1.84, 1.46)], [(.09, .08), (.15, .13), (.12, .10), (.03, .03)], (.1, -1, .4), [CLOUD[0]] * 3, **two)
    for a, b, w, c, up in (((1.36, .50, .95), (1.44, 1.90, -.10), .36, 1, .2), ((1.54, .24, 1.42), (1.74, 2.00, .66), .38, 0, .2), ((1.56, .10, 1.98), (1.92, 1.98, 1.52), .38, 1, .3),
                           ((1.44, -1.02, 2.52), (1.88, 1.76, 2.34), .37, 0, .6), ((1.10, -1.02, 2.80), (1.62, 1.75, 3.40), .38, 1, 1.4), ((.58, -1.22, 2.94), (.96, 1.60, 4.36), .42, 0, 2.0)):
        a, b = A(a), A(b)
        clay.lock("Hair", [a, a * .62 + b * .38 + (.10, -.02, .22 * min(up, 1.2)), a * .26 + b * .74 + (.04, .04, .20 * min(up, 1.2)), b], (.6, -.1, up), w, .18, (CLOUD[c], CLOUD[c], CLOUD[0]), slim=(.86, 1, .62), **two)
    for a, b, w, c in (((0, -1.30, 3.00), (0, 1.35, 4.82), .42, 0), ((0, -.10, 3.24), (0, 2.45, 3.86), .46, 2), ((0, .90, 2.90), (0, 2.66, 2.70), .46, 1), ((0, 1.30, 1.9), (0, 2.40, 1.2), .46, 0)):
        a, b = A(a), A(b)
        clay.lock("Hair", [a, a * .62 + b * .38 + (0, -.02, .24), a * .26 + b * .74 + (0, .04, .20), b], (0, -.2, 1), w, .20, (CLOUD[c], CLOUD[c], CLOUD[0]), slim=(.86, 1, .62))
    # the beard: a bed from ear to ear, broad locks over it
    clay.tube("Beard", [(-1.62, -.50, 1.40), (-1.44, -1.10, .62), (-.72, -1.42, .22), (.72, -1.42, .22), (1.44, -1.10, .62), (1.62, -.50, 1.40)], [(.14, .16), (.36, .30), (.46, .34), (.46, .34), (.36, .30), (.14, .16)], (0, -1, .2), CLOUD[1])
    clay.tube("Beard", [(0, -1.24, .20), (0, -1.56, -.14), (0, -1.72, -.80), (0, -1.78, -1.40)], [(1.20, .30), (1.30, .32), (.96, .26), (.44, .12)], (0, -1, .2), CLOUD[1])
    cloud_beard(clay, "Beard", ((1.56, -.72, 1.66, 2.20, .40, 1), (1.02, -1.50, .30, 1.90, .44, 1), (.38, -1.66, .14, 2.20, .44, 1), (1.34, -1.22, .74, 1.62, .42, 0), (.74, -1.60, .46, 1.82, .45, 0), (0, -1.62, .42, 2.14, .47, 0)), CLOUD)
    cheek = [clay.hit("Head", (1.12, -1.6, 1.04), (.42, -1, .12))]
    f.cast({"Hair": "Head", "Beard": "Head"})
    clay = f.clay
    laurel(f, "Head", 1.60, 1.56, (.04, -.08, 2.92), FF.turn(5, 5, 0))
    # ---- what takes turns in his face
    for s in (1, -1):
        x, z = s * .73, 1.86
        happy_eye(f, "Eyes", x, z + .02, FACE - .02, .42, .45, (58, 142, 248), s * .03)
        arch = [(x + .35 * q, FACE - .10, z - .10 + .26 * (1 - q * q)) for q in np.linspace(-1, 1, 7)]
        clay.tube("Happy", arch, [(.05 if abs(i - 3) == 3 else .07, .05) for i in range(7)], (0, -1, 0), (INKY,) * 3, n=4)
        f.put("Cheeks", blush(cheek[0] * (s, 1, 1), (.42 * s, -1, .12), .21, .16))
    clay.tube("Smile", [(.66 * q, FACE - .03, .72 + .22 * q * q) for q in np.linspace(-1, 1, 9)], [(.03 if abs(i - 4) == 4 else .058, .06) for i in range(9)], (0, -1, 0), (INKY,) * 3, n=4)
    f.cast({})
    clay = f.clay
    laugh = [(-.62, 1.16), (-.50, 1.22), (.50, 1.22), (.62, 1.16), (.60, .92), (.42, .62), (.20, .52), (-.20, .52), (-.42, .62), (-.60, .92)]
    FF.slab_(f, "Laugh", laugh, FACE + .04, FACE - .08, INKY, .03)
    FF.slab_(f, "Laugh", [(x * .88, .87 + (z - .87) * .84) for x, z in laugh], FACE - .06, FACE - .10, (112, 24, 66), .01)
    FF.slab_(f, "Laugh", [(-.52, 1.07), (.52, 1.07), (.48, .90), (-.48, .90)], FACE - .09, FACE - .14, (252, 253, 255), .02)
    FF.slab_(f, "Laugh", FF.oval(0, .66, .26, .10, 8), FACE - .09, FACE - .13, (255, 116, 136), .02)
    FF.slab_(f, "Oh", FF.oval(0, .85, .36, .29), FACE + .04, FACE - .08, INKY, .03)
    FF.slab_(f, "Oh", FF.oval(0, .85, .29, .22), FACE - .06, FACE - .10, (112, 24, 66), .01)
    FF.slab_(f, "Oh", FF.oval(0, .74, .18, .08, 8), FACE - .09, FACE - .12, (255, 116, 136), .02)
    # his cheeks full of air; small they are inside his head
    clay.form("Puff", [X.ring_of(10, A((1.02, y, .87)), E3[0], E3[2], .78 * q, .64 * q) for y, q in ((-.70, .45), (-.98, .84), (-1.36, 1.0), (-1.74, .90), (-2.0, .62), (-2.10, .32))], FAIR, **two)
    for s in (1, -1):
        f.put("Puff", blush(A((1.10 * s, -2.02, .92)), (.18 * s, -1, .04), .24, .18))
    # ---- his chest over the whirlwind
    clay.tube("Body", [(0, .02, z) for z in (.34, .0, -.60, -1.30, -1.95, -2.44)], [(.95, .80), (1.62, 1.24), (1.86, 1.36), (1.62, 1.32), (1.40, 1.20), (1.26, 1.06)], (0, -1, 0), SKIN)
    clay.tube("Body", [(.52, -.96, .12), (.84, -1.20, -.18), (.92, -1.26, -.62), (.80, -1.12, -.98)], [(.30, .12), (.58, .26), (.60, .27), (.34, .12)], (.2, -1, 0), SKIN, **two)
    clay.tube("Body", [(0, -1.02, -.90), (0, -1.18, -1.20), (0, -1.18, -1.72), (0, -1.04, -2.10)], [(.56, .12), (.90, .26), (.88, .26), (.56, .12)], (0, -1, 0), FAIR)
    clay.tube("Body", [(0, 0, z) for z in (-2.30, -2.60, -3.20, -3.62)], [(1.20, 1.04), (1.30, 1.12), (.70, .62), (.26, .24)], (0, -1, 0), CLOUD[2])
    whirl(f, "Body", (0, 0, 0), ((-2.62, 1.62, .55, .27, 0), (-3.00, 1.26, .48, .24, 1), (-3.32, .88, .42, .21, 0), (-3.58, .50, .34, .17, 2)))
    f.cast({})
    clay = f.clay
    f.put("Body", X.cuff((-1.36, -1.16, -2.36), (1.36, 1.22, -2.10), ((176, 108, 24), (246, 184, 56), (255, 230, 140)), "gold", .14, .07, stitches=False, buckle=False))
    f.put("Body", *X.jewel((0, -1.42, -2.22), (0, -1, 0), .22, (90, 214, 255), "gold", 8, long=1.1))
    # ---- the scarf: two soft rings, a knot, an end over his chest; the other end flies in three pieces, like a flag
    f.put("Scarf", cloth((0, .14, .20), 1.80, 1.34, .50, .26, RED, .06, seed=.4), cloth((0, .14, -.28), 1.94, 1.42, .48, .26, WINE, -.08, seed=2.0))
    flag = [RED, RED, SNOWY, RED, SNOWY, RED]
    ribbon(clay, "Scarf", [(-1.42, -1.98, -.10), (-1.42, -2.10, -.62), (-1.41, -2.16, -1.12), (-1.40, -2.14, -1.32), (-1.40, -2.13, -1.52), (-1.39, -2.12, -1.72), (-1.38, -2.12, -1.90)], (0, -1, 0), .46, .15, flag, (WINE, WINE))
    clay.tube("Scarf", [(-1.42, -1.72, -.02), (-1.42, -1.92, -.02), (-1.42, -2.22, -.02), (-1.42, -2.36, -.02)], [(.32, .30), (.46, .44), (.46, .44), (.30, .28)], (0, 0, 1), RED)
    for i in range(3):
        x0, long = -(5.2 + 3.1 * i) / FF.BK + .10, 3.1 / FF.BK + .16
        p, w = A((x0, 2.2 / FF.BK, .7 / FF.BK)), .55 + .06 * i
        cuts = (0, .5, 1) if i < 2 else (0, .30, .48, .66, .84, 1)
        ribbon(clay, "Tail%d" % (i + 1), [p - (long * t, .05 * math.sin(math.pi * t), 0) for t in cuts], (0, -1, 0), w, .19 - .015 * i, [RED, RED] if i < 2 else [RED, SNOWY, RED, SNOWY, RED], (WINE, WINE) if i == 2 else None)
    # ---- arms, small whirls, wings
    SH, HIP_, WI = A((5.2, -.3, -.4)) / FF.BK, A((2.5, -.4, -8.4)) / FF.BK, A((3, 3.6, .4)) / FF.BK          # his joints: outward, back, up
    for s, n in ((1, "L"), (-1, "R")):                      # +x here is his left, the game's -x
        m = A((s, 1, 1))
        at = lambda x, y, z, o=SH, m=m: (o + (x, y, z)) * m                                                    # noqa: E731
        a, w = at(.20, 0, .02), at(1.42, -.26, -.86)
        clay.tube("Arm" + n, [at(-.02, 0, .06), at(.24, 0, .04), at(.78, -.12, -.36), at(1.42, -.27, -.92)], [(.40, .40), (.60, .60), (.60, .60), (.46, .46)], (0, -1, .3), SKIN)
        d = X.unit(w - a)                                   # a cloud on each shoulder, a ring of fur round his wrist, a red mitten
        for j, (x, y, z, tx, ty, tz, wd, c) in enumerate(((-.05, -.42, .28, .95, -.84, .16, .36, 1), (-.05, .52, .28, 1.08, .92, .28, .36, 1), (-.10, .06, .44, 1.22, .10, .72, .44, 0))):
            p, q = at(x, y, z), at(tx, ty, tz)
            clay.lock("Arm" + n, [p, (p * .6 + q * .4) + (0, 0, .20), (p * .2 + q * .8) + (0, 0, .12), q], (.2 * s, (y - .06) * 1.2, 1), wd, .20, (CLOUD[c], CLOUD[0], CLOUD[0]), slim=(.9, 1, .6))
        clay.tube("Arm" + n, [w - d * .20, w - d * .08, w + d * .20, w + d * .32], [(.50, .50), (.70, .70), (.70, .70), (.50, .50)], (0, -1, .3), CLOUD[0], cut=.5)
        c = at(1.56, -.36, -1.55)
        mitten(clay, "Arm" + n, c, E3, s, 1.0, RED, WINE)
        clay.tube("Foot" + n, [at(.92, -.06, z, HIP_) for z in (.06, -.10, -.50, -.86)], [(.34, .32), (.46, .42), (.28, .26), (.10, .10)], (0, -1, 0), CLOUD[1])
        whirl(f, "Foot" + n, at(.92, -.06, 0, HIP_), ((-.10, .74, .34, .21, 0), (-.42, .52, .30, .18, 1), (-.70, .30, .22, .15, 0)), s)
        # the wing: three rows of long feathers, each one closed piece, a turned bone
        j = WI * m

        def feather(deg, a0, a1, wide, back, tones, roll, s=s, n=n, j=j):
            d = A((s * math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))))
            clay.vane("Wing" + n, j + d * a0 / FF.BK + (0, back / FF.BK, 0), j + d * a1 / FF.BK + (0, back / FF.BK, 0), (0, -1, 0), wide / FF.BK / 2, .11, tones, roll=roll * s)
        for i, (deg, far, wide) in enumerate(((80, 13.6, 3.3), (62, 15.0, 3.7), (44, 14.8, 3.8), (26, 13.2, 3.7), (8, 10.8, 3.5), (-10, 8.2, 3.1))):
            feather(deg, 1.0, far, wide, 1.0 - .22 * i, TIPPED, 6)
        for i, (deg, far) in enumerate(((71, 9.4), (53, 9.8), (35, 9.4), (17, 8.2), (-1, 6.6))):
            feather(deg, .8, far, 3.2, -.35 - .16 * i, (CLOUD[2], CLOUD[1]), 6)
        for i, (deg, far) in enumerate(((66, 5.8), (44, 6.0), (22, 5.6), (0, 4.6))):
            feather(deg, .4, far, 3.0, -1.35 - .14 * i, (CLOUD[0], CLOUD[0]), 6)
        clay.tube("Wing" + n, [j + A((.13, .06, .13)) * m, j + A((.13, -.24, .13)) * m, j + A((.13, -.52, .13)) * m, j + A((.13, -.66, .13)) * m], [(.40, .40), (.46, .46), (.44, .44), (.30, .30)], (0, 0, 1), CLOUD[1])
    f.cast({})
    for s, n in ((1, "L"), (-1, "R")):
        m = A((s, 1, 1))
        f.put("Wing" + n, *X.jewel((WI + (.13, -.70, .13)) * m, (0, -1, 0), .24, (90, 214, 255), "gold", 8))
        f.put("Arm" + n, X.stud((SH + (1.56, -1.03, -1.27)) * m, (0, -1, 0), .12, "gold", 8))
    return f


FALLEN = K.fur((236, 244, 255), (210, 226, 250), (160, 188, 240), (112, 142, 214))       # not white: the light of the films burns it out
SNOWMAN = K.fur((248, 252, 255), (226, 238, 254), (172, 200, 246), (124, 156, 226))
COAL = ((22, 24, 44), (52, 56, 88), (120, 126, 170))
ICICLE = [((232, 248, 255), (196, 232, 255), (140, 204, 252)), ((206, 236, 255), (160, 214, 255), (110, 184, 246))]


@man
def FrostMan():
    """what sticks to a player when he breaks out of the heap: a belly round his hips, a chest with three coals, a cap that leaves the face free, two mittens. Each is
    built round its own 0 for a player 5 studs high"""
    f = Man("FrostMan", .6, 0, together=False, grow=1.5)
    clay = f.clay
    ball(clay, "Belly", (0, 0, 0), 3.95, 3.55, 2.60, FALLEN(), 14)
    clay.tube("Belly", [(-3.0, -1.9, -1.5), (-1.7, -3.0, -1.9), (.6, -3.35, -1.95), (2.2, -2.8, -1.7)], [(.35, .30), (.72, .55), (.76, .58), (.35, .30)], (0, -1, .3), FALLEN(.4))      # snow that has slipped
    ball(clay, "Chest", (0, 0, 0), 3.05, 2.65, 2.05, FALLEN(), 14)
    clay.tube("Chest", [(1.1, -1.9, 1.35), (2.1, -1.3, 1.50), (2.55, .1, 1.45), (2.0, 1.3, 1.30)], [(.25, .22), (.55, .42), (.60, .45), (.28, .24)], (.6, 0, 1), FALLEN(.4))
    for i, z in enumerate((1.22, .02, -1.18)):
        x, r = (-.05, .06, -.03)[i], (lambda q, y, x=(-.05, .06, -.03)[i], z=z: X.ring_of(9, A((x, y, z)), E3[0], E3[2], .44 * q))
        f.put("Chest", X.rings([r(1, -2.30), r(1.06, -2.72), r(.78, -2.96), r(.32, -3.02)], COAL))
    # the cap: snow that has slipped to one side, a thick edge over the brow, icicles
    ball(clay, "Cap", (0, .30, 1.62), 1.92, 1.66, 1.0, FALLEN())
    ball(clay, "Cap", (-.22, .30, 2.55), 1.20, 1.06, .62, FALLEN(.3), 10)
    ball(clay, "Cap", (0, 1.35, .55), 1.62, .68, 1.20, FALLEN(-.1), 10)
    clay.tube("Cap", [(1.50, -.10, 1.45), (1.66, .35, .95), (1.66, .80, .20), (1.50, 1.05, -.45)], [(.30, .26), (.50, .32), (.52, .32), (.26, .20)], (1, 0, 0), FALLEN(-.1), twin=True)
    clay.tube("Cap", [(-1.72, -.55, 1.30), (-1.20, -1.10, 1.42), (-.30, -1.34, 1.24), (.62, -1.26, 1.44), (1.30, -1.02, 1.26), (1.74, -.50, 1.34)], [(.20, .20), (.36, .28), (.42, .30), (.36, .28), (.38, .28), (.20, .20)], (0, -1, .4), FALLEN(.4))
    for x, long, r in ((-1.30, .60, .17), (-.85, .95, .21), (-.35, .62, .17), (.45, .66, .18), (.88, 1.0, .22), (1.32, .58, .16)):
        y = -1.36 + .20 * x * x
        clay.spike("Cap", [(x, y, 1.30), (x, y - .02, 1.12 - long * .4), (x, y, 1.12 - long)], (0, -1, 0), r, ICICLE, slim=(1, .74, .10))
    for s, n in ((1, "HandL"), (-1, "HandR")):
        mitten(clay, n, (0, 0, -.05), E3, s, 1.62, FALLEN(), FALLEN(-.2))
        clay.tube(n, [(0, 0, .66), (0, 0, .78), (0, 0, 1.06), (0, 0, 1.18)], [(.86, .86), (1.08, 1.08), (1.08, 1.08), (.86, .86)], (0, -1, 0), ICICLE[1], cut=.42)
    f.cast({})
    return f


@man
def FrostScarf():
    """a scarf like his for a player 5 studs high, 0 = the top of the chest"""
    f = Man("FrostScarf", .3, 0)
    clay, flag = f.clay, lambda a: [a, a, SNOWY, a, SNOWY, a]                                                 # noqa: E731
    f.put("Scarf", cloth((0, 0, .62), 2.42, 2.22, .92, .52, RED, .10, .08, seed=.4), cloth((0, 0, -.30), 2.55, 2.35, .92, .52, WINE, -.14, .08, seed=2.0))
    clay.tube("Scarf", [(-1.15, -2.45, .05), (-1.15, -2.80, .05), (-1.15, -3.18, .05), (-1.15, -3.36, .05)], [(.50, .48), (.74, .70), (.74, .70), (.48, .46)], (0, 0, 1), RED)
    for a, way, long, w, th, c in (((-1.35, -2.86, -.30), (-.14, -.10, -1), 2.75, .68, .24, RED), ((-.75, -2.66, -.30), (.26, -.05, -1), 2.3, .62, .22, WINE)):
        d = X.unit(way) * long
        ribbon(clay, "Scarf", [A(a) + d * t - (0, .22 * math.sin(math.pi * t), 0) for t in (0, .28, .52, .64, .76, .88, 1)], (0, -1, 0), w, th, flag(c), (WINE, WINE))
    f.cast({})
    return f


@man
def FrostMerchant():
    """the snowman on the coach box of Boreas' sleigh (frost_props.py takes him, FrostIntro shows him): 0 = the middle of his foot, 3.4 high. Arm is the waving one, it
    turns about (.92, -.2, 1.25) of this space"""
    f = Man("FrostMerchant", .5, 3.4, together=False)
    clay, two, wood = f.clay, dict(twin=True), tri((158, 106, 72))
    rosy, deep = tri((240, 78, 112)), tri((206, 48, 88))
    ball(clay, "Body", (0, 0, 1.74), 2.14, 2.0, 1.74, SNOWMAN(), 14)
    # the head: one round piece, rosy cheeks, a carrot, kind eyes, a smile of coals
    ball(clay, "Head", (0, -.02, 4.66), 1.74, 1.60, 1.42, SNOWMAN(), 14)
    socket(clay, "Head", (.62, 0, 4.94), .30, .35, -1.20, -1.80, SNOWMAN(), SNOWMAN(-.35), .62)
    cheek = clay.hit("Head", (1.00, -1.3, 4.26), (.30, -1, -.08))
    clay.tube("Head", [(0, -1.45, 4.52), (0, -1.75, 4.52), (.03, -2.30, 4.46), (.07, -2.80, 4.35), (.10, -3.02, 4.28)], [(.27, .27), (.29, .29), (.21, .21), (.11, .11), (.03, .03)], (0, 0, 1), [tri((236, 118, 36)), tri((250, 138, 46)), tri((255, 156, 62)), tri((255, 176, 84))])
    B.tube(Frame(clay, "Brow", (0, 0, 0)), [(.24, -1.74, 5.58), (.56, -1.78, 5.70), (.92, -1.64, 5.64), (1.20, -1.42, 5.40)], [(.06, .06), (.11, .10), (.10, .09), (.03, .03)], (.2, -1, .8), CLOUD[2], **two)
    for i, (deg, long) in enumerate(((60, 1.9), (32, 2.2), (4, 1.8))):                                          # his own small wings, behind him
        for s in (1, -1):
            c, p = A((s * math.cos(math.radians(deg)), 0, math.sin(math.radians(deg)))), A((s * 1.50, 1.72 - .16 * i, 2.7))
            clay.vane("Wing", p, p + c * long, (0, -1, 0), .52, .11, (CLOUD[0], CLOUD[i % 2 + 1]), roll=6 * s)
    ribbon(clay, "Scarf", [(1.08 + .06 * t, -1.98 - .16 * math.sin(math.pi * t), 3.14 - 1.72 * t) for t in (0, .30, .56, .70, .84, 1)], (0, -1, 0), .38, .15, [rosy, rosy, rosy, SNOWY, rosy], (deep, deep))
    clay.tube("Scarf", [(1.0, -1.62, 3.36), (1.0, -1.86, 3.36), (1.0, -2.10, 3.36), (1.0, -2.22, 3.36)], [(.26, .25), (.40, .38), (.40, .38), (.26, .25)], (0, 0, 1), rosy)
    # arms of wood, red mittens with a ring of fur; the second one waves
    for part, a, z, c, R, s in (("Twig", (-1.80, -.80, 2.3), (-3.05, -.92, 2.16), (-3.44, -.96, 2.40), FF.turn(0, -70, 0), -1), ("Arm", (1.84, -.4, 2.5), (2.90, -.4, 4.66), (3.12, -.4, 5.16), FF.turn(0, 18, 0), 1)):
        a, z, c = A(a), A(z), A(c)
        clay.tube(part, [a, a * .5 + z * .5 + (0, 0, .05), z], [(.20, .20), (.17, .17), (.14, .14)], (0, -1, 0), wood)
        flip = R @ np.diag((1.0, 1, -1))                    # its opening looks down to the wrist
        mitten(clay, part, c + R @ A((0, 0, .06)), flip, 1, .80, rosy, deep)
        clay.tube(part, [c + R @ A((0, 0, q)) for q in (-.62, -.55, -.32, -.24)], [(.30, .28), (.46, .43), (.46, .43), (.32, .30)], R @ A((0, -1.0, 0)), CLOUD[0], cut=.45)
    f.cast({n: "" for n in ("Body", "Head", "Brow", "Wing", "Scarf", "Twig")})
    for s in (1, -1):
        happy_eye(f, "", s * .62, 4.96, -1.64, .32, .37, (70, 150, 250), s * .02)
        f.put("", blush(cheek * (s, 1, 1), (.30 * s, -1, -.08), .24, .18))
        for x, z in ((.30, 3.92), (.56, 4.06)):
            y = -1.52 + .10 * x
            f.put("", X.stud((s * x, y, z), (.2 * s, -1, 0), .13, COAL, 7))
    f.put("", X.stud((0, -1.51, 3.86), (0, -1, 0), .13, COAL, 7), cloth((0, -.04, 3.38), 1.42, 1.34, .52, .27, rosy, .04, .03, 14))
    laurel(f, "", 1.43, 1.395, (0, -.04, 5.76), E3, n=6, step=25, first=16, size=.86, berries=False)
    for i in range(3):
        z = 2.62 - .74 * i
        f.put("", *X.jewel((0, (-1.96, -2.06, -1.98)[i], z), (0, -1, (.12, 0, -.12)[i]), .18, (90, 206, 255), "gold", 8))
    return f


# ------------------------------------------------------------------------------------------------ film 6: the small star and the stars of the drawing

GOLDS = K.fur((255, 244, 176), (255, 208, 76), (246, 164, 42), (206, 114, 30))
DUSKS = K.fur((120, 112, 214), (78, 72, 164), (48, 44, 114), (30, 28, 78))


def star(clay, part, tone, rich=True):
    """a plump star in one closed piece, 8 wide, front and back alike: five blunt arms that swell to a round heart"""
    def ring(y, r, arm):
        pts = []
        for i in range(5):
            for g, q in ((-7, 1), (7, 1), (24, .74), (36, .60), (48, .74)) if rich else ((-8, 1), (8, 1), (36, .60)):
                a = 2 * math.pi * i / 5 + math.radians(g)
                k = r * (1 - arm + arm * q)
                pts.append((math.sin(a) * k, y, math.cos(a) * k))
        return A(pts)
    half = ((1.86, 1.62, .35), (1.62, 2.40, .62), (1.05, 3.40, .92), (.42, 4.0, 1.0)) if rich else ((1.90, .8, .2), (1.66, 2.0, .55), (1.0, 3.3, .90), (.40, 4.0, 1.0))
    clay.form(part, [ring(-y, r, q) for y, r, q in half] + [ring(y, r, q) for y, r, q in half[::-1]], tone)


@man
def StarsStar():
    """a star he has touched"""
    f = Man("StarsStar", .25, 0, grow=1.0)
    star(f.clay, "Star", GOLDS(), False)
    return f.cast({"Star": ""})


@man
def StarsStarDim():
    """a star he has not touched yet"""
    f = Man("StarsStarDim", .25, 0, grow=1.0)
    star(f.clay, "Star", DUSKS(), False)
    return f.cast({"Star": ""})


@man
def StarsGuide():
    """the small star he runs after, 2 studs wide; its face looks to its front. The film shows Eyes, or Shut when it laughs"""
    f = Man("StarsGuide", .25, 0, together=False, grow=1.2)
    clay, y = f.clay, -1.86
    star(clay, "Star", GOLDS())
    socket(clay, "Star", (.86, 0, .42), .50, .66, -1.1, y - .20, GOLDS(), GOLDS(.5), .70)
    clay.tube("Star", [(1.10, -1.40, -.62), (1.46, -1.66, -.52), (1.72, -1.62, -.30), (1.72, -1.40, -.04)], [(.14, .10), (.36, .26), (.36, .26), (.14, .10)], (.45, -1, 0), GOLDS(.4), cut=.45, twin=True)
    cheek = clay.hit("Star", (1.56, -1.6, -.42), (.42, -1, 0))
    for s in (1, -1):
        arch = [(s * .86 + .44 * q, y - .06, .22 + .34 * (1 - q * q)) for q in np.linspace(-1, 1, 7)]
        clay.tube("Shut", arch, [(.07 if abs(i - 3) == 3 else .10, .08) for i in range(7)], (0, -1, 0), (INKY,) * 3, n=4)
        happy_eye(f, "Eyes", s * .86, .46, y - .02, .54, .70, (74, 130, 246), s * .03)
        f.put("", blush(cheek * (s, 1, 1), (.42 * s, -1, 0), .24, .18))
    mouth = [(-.56, -.52), (-.44, -.46), (.44, -.46), (.56, -.52), (.50, -.80), (.28, -1.04), (-.28, -1.04), (-.50, -.80)]
    FF.slab_(f, "", mouth, y + .20, y - .10, INKY, .04)
    FF.slab_(f, "", [(x * .84, -.74 + (z + .74) * .78) for x, z in mouth], y, y - .125, (150, 34, 74), .01)
    FF.slab_(f, "", FF.oval(0, -.90, .24, .12, 8), y, y - .16, (255, 116, 136), .02)
    return f.cast({"Star": ""})


# ------------------------------------------------------------------------------------------------ film 11: the marble king

KINGK = 6.0                                                             # studs to a unit
MARBLE = K.fur((236, 232, 226), (204, 197, 194), (158, 149, 162), (108, 99, 138))
STATUE = (((242, 239, 232), (222, 217, 211), (160, 152, 168)), ((226, 222, 216), (202, 196, 194), (142, 134, 156)))
FOLDS = (((232, 228, 224), (208, 202, 202), (146, 138, 164)), ((214, 208, 206), (184, 177, 184), (124, 116, 150)))
ROYAL = ((150, 96, 34), (208, 146, 44), (250, 204, 100))
NOBLE = dict(                                               # a long face with a high brow; sections as in K.HEADS
    skull=[(.48, -.30, .50, .46, .40, .14), (.16, -.42, .72, .58, .48, .18), (-.22, -.42, .76, .58, .46, .17), (-.54, -.36, .64, .52, .42, .14), (-.74, -.26, .42, .40, .32, .10), (-.84, -.18, .30, .30, .24, .08)],
    cheek=[(-.77, (.10, .36), -.32, -.05, .07), (-.46, (.10, .59), -.42, .02, .11), (.0, (.10, .67), -.46, .05, .13), (.30, (.10, .58), -.36, .03, .10)])


def lids(f, clay, part, colour):
    """what shuts the windows that K.eye_blocks left open, in a part of its own: the film takes it away when he wakes"""
    for rows, _ in clay.windows:
        q = X.rings(rows, [A(colour, float), X.lighter(colour, .10), X.lighter(colour, .16)])
        f.put(part, q, X.mirror(q))


@man
def OlympusKingTorso():
    """0, 0, 0 is his waist; the shoulders lie at (18, 34), the neck at 39: a broad chest of marble, a robe that crosses before it and falls in folds, a cloak, belt, collar and sun of gold"""
    f = Man("OlympusKingTorso", KINGK, 2.4, .05)
    clay, up, two = f.clay, (0, -1, 0), dict(twin=True)
    clay.tube("Body", [(0, .02, z) for z in (-.20, .60, 1.8, 3.2, 4.8, 5.8, 6.3, 7.3)], [(2.20, 1.24), (2.20, 1.26), (2.36, 1.36), (2.74, 1.48), (2.96, 1.46), (2.30, 1.16), (.92, .84), (.80, .76)], up, MARBLE())
    clay.tube("Body", [(1.10, -.95, 5.70), (1.36, -1.30, 5.10), (1.46, -1.36, 4.30), (1.20, -1.18, 3.55)], [(.50, .14), (.92, .32), (.94, .34), (.50, .14)], (.2, -1, 0), MARBLE(.3), **two)
    clay.tube("Body", [(1.80, .04, 5.36), (2.60, .04, 5.52), (3.24, .02, 5.42), (3.74, 0, 5.20)], [(.66, .70), (.90, .96), (.90, .96), (.56, .60)], up, MARBLE(.2), **two)
    for i, (x0, x1, w) in enumerate(((2.42, 1.42, .46), (1.78, .78, .48), (1.14, .12, .50))):                       # the robe crosses before his chest
        clay.tube("Robe", [(x0, -.62, 5.96), (x0 * .92 + x1 * .08, -1.44 - .06 * i, 5.30), (x0 * .5 + x1 * .5, -1.60 - .07 * i, 3.0), (x1, -1.46 - .08 * i, .20)], [(w * .8, .16), (w, .24), (w, .24), (w * .85, .16)], (0, -1, .12),
                  FOLDS[i % 2], **two)
    clay.tube("Cloak", [(0, 1.02, 6.10), (0, 1.46, 5.0), (0, 1.60, 2.4), (0, 1.66, -1.6), (0, 1.76, -4.40)], [(1.90, .20), (2.60, .32), (2.36, .30), (2.50, .30), (2.70, .24)], (0, 1, 0), FOLDS[1])
    clay.tube("Robe", [(0, .06, z) for z in (.10, -.60, -2.6, -4.40)], [(2.10, 1.18), (2.24, 1.28), (2.36, 1.38), (2.44, 1.42)], up, FOLDS[1])
    for i in range(4):                                      # below the belt it hangs in long folds
        x = .0 + .70 * i
        w, y = (.44, .40, .44, .40)[i], -1.44 + .05 * i * i
        clay.tube("Robe", [(x, y + .10, .10), (x * 1.01, y - .06, -.60), (x * 1.05, y - .16, -2.6), (x * 1.09, y - .22, -4.45)], [(w * .8, .16), (w, .24), (w, .27), (w, .27)], (.12 * i, -1, 0), FOLDS[i % 2], twin=i > 0)
    f.cast({n: "" for n in ("Body", "Robe", "Cloak")})
    g = X.tones(ROYAL)
    f.put("", hoop(2.32, 1.46, .55, [(-.36, -.10), (-.36, .14), (-.26, .24), (.24, .24), (.34, .14), (.34, -.10)], [g[0], g[2], g[1], g[2], g[1], g[0]]), to=(0, 0, .10))
    f.put("", hoop(1.10, .98, .40, [(-.10, -.20), (-.30, .52), (-.12, .66), (.06, .56), (.20, .04), (.20, -.20)], [g[0], g[2], g[1], X.lighter(g[1], .1), g[2], g[0]]), to=(0, -.02, 6.22))
    for s in (1, -1):
        f.put("", *pauldron(s, (MARBLE()[2], MARBLE()[1], MARBLE()[0]), g, ROYAL[2]), rot=FF.turn(0, s * 14, 0), to=(s * 3.10, 0, 6.02), size=1.22)
    at = A((0, -1.92, 4.0))                                 # the sun on his chest
    for i in range(12):
        t = math.pi / 6 * i
        way = A((math.sin(t), 0, math.cos(t)))
        f.put("", K.leaf(at + way * .62 + (0, .02, 0), up, way, .62 if i % 2 == 0 else .44, .17, .09, ROYAL))
    f.put("", X.rings(*X.turned(at, up, [(-.30, .70), (-.02, .76), (.10, .70), (.12, .58), (.22, .50), (.28, .30)], [g[0], g[2], g[1], g[2], X.lighter(g[2], .15)], 16)))
    return f


@man
def OlympusKingHead():
    """0, 0, 0 is where the neck begins; the eyes lie at 11, the crown ends at 27. The noble face of an old statue: a high brow, a straight nose, hair and beard in long waves. The film
    shows Lids while he sleeps and Eyes, which it lets glow, when he wakes"""
    f = Man("OlympusKingHead", KINGK, 1.6, .06)
    clay, two = f.clay, dict(twin=True)
    clay.tube("Neck", [(0, .10, z) for z in (-.40, .0, 1.0, 1.5)], [(.62, .60), (.72, .68), (.72, .70), (.60, .60)], (0, -1, 0), MARBLE(-.2))
    h = Frame(clay, "Head", (0, .22, 1.51), k=2.0)
    K.skull(h, MARBLE(.2), rows=NOBLE["skull"])
    K.cheeks(h, MARBLE(.2), rows=NOBLE["cheek"])
    e = K.eye_frame(clay, "Head", h.at((.325, -.74, .15)), X.unit((.20, -.98, -.02)), MARBLE(.2))
    K.eye_blocks(e, MARBLE(.2), MARBLE(-.1), MARBLE(-.5), ((92, 84, 124), (74, 66, 108), (54, 48, 88)), fall=1, slant=-3, s=1.30)
    ball, dark, _ = ember(e, 1.30, .085)
    f.put("Eyes", ball, dark)
    lids(f, clay, "Lids", MARBLE()[1])
    B.tube(h, [(0, -.72, .50), (0, -.84, .24), (0, -1.06, -.06), (0, -.98, -.17)], [(.12, .08), (.105, .11), (.155, .14), (.12, .07)], (0, -1, .2), MARBLE(.4))
    B.tube(h, [(.07, -.95, .0), (.17, -.90, -.06), (.17, -.84, -.15)], [(.05, .05), (.085, .08), (.06, .05)], (.6, -1, .3), MARBLE(.3), **two)
    B.tube(h, [(.24, -.80, -.17), (.42, -.76, -.13), (.60, -.44, -.06), (.64, -.12, -.04)], [(.07, .05), (.125, .10), (.12, .09), (.05, .04)], (.5, -1, .5), MARBLE(.3), **two)
    B.tube(h, [(.06, -.88, .34), (.28, -.89, .43), (.54, -.74, .43), (.74, -.40, .32)], [(.07, .06), (.12, .10), (.11, .09), (.03, .03)], (.1, -.6, 1), [STATUE[0]] * 3, **two)
    # the beard in waves that end in curls; the moustache lies over it
    clay.tube("Beard", [(0, -.80, 1.02), (0, -1.12, .62), (0, -1.26, -.20), (0, -1.24, -.95)], [(1.02, .40), (1.10, .40), (.80, .30), (.34, .14)], (0, -1, .2), STATUE[1])
    cloud_beard(clay, "Beard", ((1.08, -.36, 1.66, 2.10, .33, 1), (.66, -1.04, .82, 2.05, .35, 1), (.24, -1.14, .62, 2.35, .35, 1), (.98, -.84, 1.10, 1.80, .38, 0), (.50, -1.18, .86, 1.95, .39, 0), (0, -1.26, .82, 2.18, .40, 0)), STATUE, .40, .14, .14)
    for s in (1, -1):
        B.tube(h, [(.02 * s, -.96 - .016 * (s < 0), -.19), (.20 * s, -.99, -.21), (.40 * s, -.92, -.29), (.55 * s, -.82, -.40), (.68 * s, -.74, -.38)], [(.07, .06), (.12, .10), (.11, .09), (.07, .06), (.02, .02)],
               (.2 * s, -1, .4), [STATUE[0]] * 4, part="Beard")
    # his hair: a cap, waves from the brow over the temples and down behind the ears
    clay.tube("Hair", [(0, -1.02, 2.72), (0, -.56, 2.94), (0, .46, 2.96), (0, 1.16, 2.30), (0, 1.30, 1.20), (0, 1.14, .20), (0, .96, -.30)], [(.78, .14), (1.12, .26), (1.22, .34), (1.22, .32), (1.18, .30), (1.0, .26), (.60, .12)], (0, .7, 1), STATUE[1])
    for a, long, w, tone in (((.98, -.62, 2.62), 2.35, .32, 0), ((1.12, -.10, 2.60), 2.75, .36, 1), ((1.08, .50, 2.50), 2.90, .38, 0)):
        p = A(a)
        q = [p, p + (.26, .16, -.28 * long), p + (.16, .20, -.62 * long), p + (.34, .10, -.98 * long)]
        clay.lock("Hair", q, (1, -.2, .2), w, .17, (STATUE[tone], STATUE[tone], STATUE[0]), slim=(.95, 1, .62), **two)
    for x in (0, .74, -.74):
        q = [(x, 1.36, 2.30), (x * 1.04 + .06, 1.62, 1.55), (x * 1.02 - .06, 1.60, .60), (x * .96 + .04, 1.52, -.35)]
        clay.lock("Hair", q, (x * .4, 1, .1), .42, .16, (STATUE[1], STATUE[1], STATUE[0]), slim=(.92, 1, .62))
    f.cast({n: "" for n in ("Head", "Neck", "Beard", "Hair")})
    # the crown
    g, at = X.tones(ROYAL), (0, .06, 2.86)
    f.put("", hoop(1.30, 1.34, .44, [(-.08, -.08), (-.08, .10), (.02, .18), (.12, .10), (.34, .12), (.44, .20), (.52, .12), (.52, -.08)], [g[0], g[2], g[2], g[1], g[2], g[2], g[1], g[0]]), to=at)
    for i in range(12):
        t = math.pi / 6 * i
        out = A((math.sin(t), -math.cos(t), 0))
        p = A((1.36 * np.sign(out[0]) * abs(out[0]) ** .8, 1.40 * np.sign(out[1]) * abs(out[1]) ** .8, .44)) + at
        f.put("", K.leaf(p, out, (0, 0, 1), 1.16 if i == 0 else .80 if i % 2 == 0 else .56, .30 if i % 2 == 0 else .24, .11, ROYAL, ((0, .80), (.38, 1.0), (1, .06))))
    f.put("", X.rings(*X.turned(A(at) + (0, -1.42, .23), (0, -1, 0), [(-.10, .26), (.10, .28), (.18, .22), (.24, .10)], [g[2], g[1], X.lighter(g[2], .2)], 8)))
    return f


def king_arm(name, part, keep):
    """one half of his right arm (both arms are the same model), its joint at 0; -> (figure, metal of the gold)"""
    f = Man(name, KINGK, -1.5, .06, grow=1.4)
    shift = A((0, 0, 0)) if part == "ArmR" else A((0, 0, 3.0))
    B.arm(f.clay, "R", shift, (0, 0, -3.0) + shift, (0, 0, -5.19) + shift, (.88, .68, .80, .60), (MARBLE(.35), MARBLE(), MARBLE(-.4)), out=(1, -.4, 0))
    f.clay.forms = [m for m in f.clay.forms if m["part"] == part]
    keep(f)
    return f.cast({"ArmR": "", "ForeR": ""}), X.tones(ROYAL)


@man
def OlympusKingUpper():
    """the elbow lies at 0, -18, 0"""
    f, g = king_arm("OlympusKingUpper", "ArmR", lambda f: None)
    f.put("", hoop(.74, .74, .28, [(-2.20, -.06), (-2.20, .10), (-2.10, .17), (-1.74, .17), (-1.64, .10), (-1.64, -.06)], [g[0], g[2], g[1], g[2], g[1], g[0]]))
    return f


@man
def OlympusKingFore():
    """the middle of the fist lies at 0, -18, 0: an arm, a broad gold cuff, a fist round a grip that runs along x"""
    f, g = king_arm("OlympusKingFore", "ForeR", lambda f: B.fist(f.clay, "ForeR", (0, 0, -2.19), (0, 0, -1), (0, 1, 0), 1, 1.36, (MARBLE(.35), MARBLE(), MARBLE(-.4))))
    f.put("", hoop(.80, .80, .30, [(-2.14, -.14), (-2.14, .08), (-2.04, .16), (-1.92, .08), (-.98, .12), (-.86, .22), (-.74, .14), (-.74, -.10)], [g[0], g[2], g[2], g[1], g[2], g[2], g[1], g[0]]))
    for y in (-1, 1):
        f.put("", X.rings(*X.turned((0, .92 * y, -1.44), (0, y, 0), [(-.10, .24), (.06, .26), (.13, .20), (.17, .09)], [g[2], g[1], X.lighter(g[2], .2)], 8)))
    return f
