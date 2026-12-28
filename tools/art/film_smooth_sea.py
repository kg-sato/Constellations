"""film_smooth_sea (2026-12-28): the sleeper of film 15 and the small fish in the smooth look of the creatures (docs/FORM_LOOK.md): few closed pieces with wide soft edges, colour
by place. register(FF) puts them into film_figures under their old names; size, origin, parts, hinges and the lids that turn about the eyes are those the film knows
(src/client/Cine/SetsLagoon.luau).
    python tools/art/turn.py tools/art/film_figures.py LagoonGiant LagoonFry        -> qa/film_sets/figures/<Name>.jpg"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "beasts_form", "B"))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

FF = None                                                   # film_figures, given by register()
tone = lambda c, up=.30, low=.72: (tuple(q + (255 - q) * up for q in c), c, tuple(q * low for q in c))         # noqa: E731
WHITE = (255, 255, 255)
SHINE = (WHITE,) * 3


class Bridge:
    """takes the pieces of a Clay as a creature would and hands them to a Figure; names = {part of the clay: part of the figure}"""
    def __init__(self, f, names):
        self.f, self.names = f, names

    def put(self, part, skin, studs=False):
        self.f.put(self.names.get(part, part), skin)


def soft(name, k, grow):
    """a Figure that is lit like the creatures: the light of a corner is the best on its way to the middle of its face"""
    f = FF.Figure(name, k, .25, {}, together=False, grow=grow)
    build = f.built

    def built():
        was = FF.G.forms
        K.light()
        try:
            return build()
        finally:
            FF.G.forms = was
    f.built = built
    return f


# ------------------------------------------------------------------------------------------------ the giant of the reef

GIANT = 12.0                                                # studs to a unit here
SKIN = K.fur((158, 214, 255), (74, 134, 228), (38, 82, 184), (18, 42, 116))
LIGHT, HIDE, DUSK, DEEP = SKIN(.60), SKIN(.05), SKIN(-.45), SKIN(-.95)
MILK = K.fur((248, 253, 255), (202, 230, 246), (136, 178, 226), (76, 116, 186))
BELLY, FOLD = MILK(.20), MILK(-.55)
SHELL = K.fur((255, 255, 255), (232, 240, 252), (170, 192, 232), (118, 146, 204))
PEARL, PEARL2 = SHELL(.25), SHELL(-.20)
DARK = ((30, 52, 130), (20, 36, 102), (12, 24, 74))
EYE = A((17, -25, 2.6)) / GIANT                             # the film turns the lids about this place, they look 42 degrees out
R_EYE = .567
SKULL = [(-.50, -.88, 1.44, 1.90, 1.30, .50), (-1.25, -.90, 1.42, 1.80, 1.20, .50), (-1.75, -.86, 1.30, 1.52, .98, .42), (-2.20, -.76, 1.08, 1.34, .80, .36), (-2.65, -.62, .84, 1.18, .64, .30),
         (-2.96, -.50, .62, .98, .50, .24), (-3.13, -.38, .50, .72, .38, .15)]                      # the last two have their middle at one height: so the kit knows how far the nose reaches
CHIN = [(-.50, -1.56, -.80, 1.28, 1.84, .42), (-1.25, -1.56, -.90, 1.24, 1.78, .42), (-1.80, -1.50, -.88, 1.10, 1.58, .38), (-2.30, -1.38, -.78, .92, 1.38, .33), (-2.74, -1.22, -.65, .70, 1.14, .27),
        (-3.02, -1.06, -.56, .50, .90, .21), (-3.15, -.92, -.54, .36, .64, .12)]
MOUTH = [(0, -3.20, -.44), (.60, -3.13, -.46), (1.02, -2.86, -.55), (1.36, -2.36, -.73), (1.62, -1.84, -.86), (1.84, -1.32, -.84), (1.94, -.98, -.66)]
TRUNK = W.Hull([(0, y, 0) for y in (-1.2, -.2, .8, 1.8, 2.8, 3.7, 4.5, 4.9)],
               [(1.90, 1.45, 1.55), (1.90, 1.48, 1.56), (1.72, 1.44, 1.50), (1.40, 1.20, 1.28), (1.02, .94, .96), (.68, .64, .64), (.42, .42, .40), (.30, .34, .34)], .86)


def LagoonGiant():
    """a sleeper as large as a house, its nose at 37 studs before its middle: ancient, mighty and kind. Its fins stand like wings in the plane of x and z: In turns about (19, 0, 2),
    Out about the end of In. The lids are domes over the eyes, open as they are here"""
    f = soft("LagoonGiant", GIANT, 1.12)
    clay = K.Clay(0.0, .10)
    giant_head(clay)
    giant_body(clay)
    for s, side in ((1, "L"), (-1, "R")):
        giant_fins(clay, s, side)
    clay.put(Bridge(f, {"Head": "Body"}))
    for s, side in ((1, "L"), (-1, "R")):
        giant_eye(f, s, side)
    giant_things(f, clay)
    return f


def skin(clay, p, way):
    """where a line from outside meets its skin, head or trunk"""
    w = X.unit(way)
    return max((W.touch(clay, n, p, w) for n in ("Head", "Body")), key=lambda q: q @ w)


def giant_head(clay):
    f = K.Frame(clay, "Head", (0, 0, 0))
    f.form(SKULL, W.jawed(HIDE, DUSK, rows=6, tip=0, top=LIGHT))
    f.form(CHIN, W.jawed(BELLY, DARK, BELLY, BELLY, 6, BELLY))
    # the mouth: two calm lips that end in a smile behind the eye, a dark line between them
    n = len(MOUTH)
    fat = np.interp(np.linspace(0, 1, n), (0, .5, .85, 1), (1, 1, .8, .25))
    line = A(MOUTH)
    out = lambda p: X.unit((p[0] + .02, -.9 if p[1] < -2.7 else -.35, 0))                                       # noqa: E731
    for dz, wide, thick, back, col in ((.075, .105, .10, .0, LIGHT), (-.055, .05, .06, -.05, DARK), (-.185, .10, .11, .015, MILK(.45))):
        rows = []
        for s in (-1, 1):
            side = range(n - 1, 0, -1) if s < 0 else range(n)
            for i in side:
                p, o = line[i] * (s, 1, 1), out(line[i]) * (s, 1, 1)
                rows.append((p + o * back + A((0, 0, dz)) * (.4 + .6 * fat[i]), (wide * fat[i], thick * fat[i]), o))
        ring = []
        for i, (p, (w, t), o) in enumerate(rows):
            u = A((0, 0, 1.0))
            c = .34 * min(w, t)
            ring.append([p + u * a + o * b for a, b in ((-w + c, -t), (-w, -t + c), (-w, t - c), (-w + c, t), (w - c, t), (w, t - c), (w, -t + c), (w - c, -t))])
        clay.form("Head", ring, col, k=len(clay.forms))
    for s in (1, -1):                                       # nostrils on the blunt nose
        o = X.unit((.12 * s, -1, .10))
        p, x = W.touch(clay, "Head", (.27 * s, -3.05, .16), o), X.unit(np.cross((0, 0, 1.0), o))
        u, a = np.cross(o, x), 2 * np.pi * (np.arange(8) + .5) / 8
        clay.form("Head", [[p + o * h + (x * math.cos(t) + u * (math.sin(t) * .72 - s * .22 * math.cos(t))) * r for t in a] for r, h in ((.215, -.04), (.205, .035), (.165, .062), (.130, .045), (.118, .014), (.01, .014))],
                  [HIDE, LIGHT, DUSK, DARK, DARK], solid=False)                  # no solid: the game shows only the side of a face that looks out
    # a ridge from the forehead over each eye; it carries the brow
    clay.tube("Head", [(.30, -2.30, .84), (.86, -2.42, .92), (1.46, -2.20, .96), (1.94, -1.72, .78), (2.02, -1.20, .50)], [(.20, .20), (.30, .27), (.32, .27), (.27, .24), (.12, .14)], (.35, -.45, 1), HIDE, twin=True)
    # the old one's brows, white and heavy, that fall to the outside: so it looks kind
    f.clay.tube("Head", F.curve([(.42, -2.52, 1.02), (.98, -2.62, 1.20), (1.62, -2.36, 1.17), (2.08, -1.84, .92), (2.24, -1.34, .56)], 7),
                [(.12, .08), (.22, .13), (.30, .17), (.33, .19), (.32, .18), (.27, .15), (.18, .10), (.07, .05)], (.35, -.45, 1), PEARL, twin=True)
    # the rim that holds an eye: one closed frame, it runs out into brow and cheek
    turn_ = FF.turn(0, 0, 42)
    rings = []
    for r, y, low in ((1.16, .62, .92), (1.10, .20, .90), (1.00, -.02, .90), (.90, -.13, .93), (.80, -.10, .97), (.735, .02, 1), (.735, .34, 1), (.36, .40, 1)):       # the last one: the floor behind the ball
        t = 2 * np.pi * (np.arange(12) + .5) / 12
        rings.append([EYE + turn_ @ A((r * math.cos(a), y + .26 * max(0, -math.cos(a)) * (.7 < r < 1.05), r * math.sin(a) * (low if math.sin(a) < 0 else 1))) for a in t])      # toward the nose it sinks into the snout
    clay.form("Head", rings, [HIDE, HIDE, HIDE, LIGHT, LIGHT, DUSK, DUSK], twin=True, solid=False)
    # two lobes before its mouth as a manta has them, feelers at the chin like a beard
    clay.tube("Head", [(1.18, -2.30, -.52), (1.34, -2.78, -.30), (1.38, -3.20, -.36), (1.20, -3.56, -.52), (.92, -3.74, -.62)], [(.20, .15), (.26, .19), (.23, .16), (.17, .12), (.06, .05)], (0, 0, 1), [HIDE, LIGHT, PEARL2, PEARL], twin=True)
    for x, y, long, r in ((.24, -2.94, .78, .085), (.60, -2.76, .98, .095), (.94, -2.44, .70, .08)):
        z = skin(clay, (x, y, 0), (0, 0, -1))[2]
        clay.tube("Head", [(x, y, z + .08), (x * 1.05, y - .16, z - long * .34), (x * 1.0, y - .08, z - long * .70), (x * .90, y + .12, z - long)], [(r, r), (r * 1.05, r * 1.05), (r * .8, r * .8), (r * .22, r * .22)], (0, -1, 0),
                  [HIDE, LIGHT, tone((130, 240, 236))], twin=True)


def giant_body(clay):
    W.trunk(clay, "Body", TRUNK, (.0, .14, .30, .46, .62, .78, .90, 1.0), lambda t, a: BELLY if a > 105 else DUSK if a < 45 else HIDE, n=12, ends=(.86, .7))
    # pleats from the chin far down the belly, soft and wide
    for x in (0, .38, .76, 1.12):
        ys, half = np.linspace(-2.86 + .34 * x, 2.3 - .5 * x, 8), (.05, .13, .16, .165, .165, .15, .10, .03)
        path = []
        for y in ys:
            q = x * float(np.interp(y, (-2.9, -2.2, -1.2, .8, 2.4), (.42, .72, 1, .92, .55)))
            path.append(skin(clay, (q, y, 0), (q * .35, 0, -1)) + A((0, 0, -.005)))
        clay.tube("Body", path, [(w, .07) for w in half], (x * .4, 0, -1), MILK(.55), twin=x > 0, n=8)
    # shields of pearl down the middle of its back, the front one over the next, a row of broad blue ones on each side
    for i in range(8):
        t = .905 - .118 * i
        w = float(np.interp(t, (0, .4, 1), (.52, .50, .20)))
        W.lay(clay, "Body", TRUNK, [(t + .085, 0), (t + .02, 0), (t - .05, 0), (t - .09, 0)], [(w * .45, .05), (w, .12), (w * .92, .11), (w * .6, .04)], PEARL if i % 2 else PEARL2, lift=.06, both=False)
    for i in range(6):
        t = .72 - .118 * i
        w = float(np.interp(t, (0, .4, 1), (.50, .48, .22)))
        W.lay(clay, "Body", TRUNK, [(t + .085, 41), (t + .02, 41), (t - .05, 41), (t - .09, 41)], [(w * .45, .05), (w, .10), (w * .92, .09), (w * .6, .04)], LIGHT if i % 2 else HIDE, lift=.04)
    # the tail: broad blades like a flower
    for a, far, w in ((90, 1.0, .46), (62, 1.06, .42), (118, 1.06, .42), (-90, .8, .40), (-60, .84, .38), (-120, .84, .38)):
        t = math.radians(a)
        p0, p1 = A((0, 4.25, 0)), A((2.17 * math.cos(t) * far, 6.2, 2.0 * math.sin(t) * far))
        c = F.curve([p0, (p0 + p1) / 2 + A((math.cos(t), 0, math.sin(t))) * -.12, p1], 5)
        clay.tube("Body", c, [(w * q, .16 * (1 - .5 * i / 5)) for i, q in enumerate((.45, .80, 1.0, .92, .62, .16))], (-math.sin(t), 0, math.cos(t)), [DUSK, HIDE, LIGHT, tone((120, 220, 236)), tone((176, 250, 240))])


def giant_fins(clay, s, side):
    """five broad fingers a side, each in two pieces with the knee between them, a strong bone before them"""
    for i, (deg, far) in enumerate(((32, 46), (18, 44), (4, 38), (-10, 32), (-25, 24))):
        a, b = math.radians(deg), math.radians(deg + (8 if i == 0 else 3))
        p0 = A((s * 17, 1.1 * i, 7 - 3.6 * i)) / GIANT
        p1 = p0 + 30 / GIANT * A((s * math.cos(a), 0, math.sin(a)))
        p2 = p1 + far / GIANT * A((s * math.cos(b), 0, math.sin(b)))
        d1, d2 = X.unit(p1 - p0), X.unit(p2 - p1)
        blue = i % 2 == 0
        near = [tone((30, 60, 154)), tone((38, 92, 186)), tone((46, 122, 210))] if blue else [tone((52, 52, 164)), tone((66, 70, 192)), tone((82, 90, 220))]
        away = [tone((50, 134, 214)), tone((64, 168, 222)), tone((90, 208, 230)), tone((168, 250, 238))] if blue else [tone((88, 98, 226)), tone((112, 118, 238)), tone((140, 140, 248)), tone((208, 204, 255))]
        w0, w1 = (.44, .54) if i else (.38, .42)
        c = [p0 - d1 * .16, p0 + (p1 - p0) * .35 + A((0, -.05, 0)), p0 + (p1 - p0) * .72 + A((0, -.05, 0)), p1 + d1 * .18]
        clay.tube("In" + side, c, [(w0 * .86, .19), (w0 * .96, .21), (w1, .21), (w1 * .96, .17)], (0, -1, 0), near)
        c = [p1 - d2 * .16, p1 + (p2 - p1) * .28 + A((0, -.05, 0)), p1 + (p2 - p1) * .56 + A((0, -.05, 0)), p1 + (p2 - p1) * .82, p2 + d2 * .08]
        clay.tube("Out" + side, c, [(w1 * .92, .16), (w1 * 1.06, .185), (w1 * 1.02, .17), (w1 * .78, .13), (w1 * .22, .05)], (0, -1, 0), away)
    knee = A((43.4 * s, -1.6, 28.2)) / GIANT
    root, end = A((15 * s, -1.6, 10)) / GIANT, A((76 * s, -1.6, 56.6)) / GIANT
    d = X.unit(knee - root)
    clay.tube("In" + side, [root, root + (knee - root) * .3, root + (knee - root) * .75, knee + d * .10], [(.24, .24), (.29, .28), (.26, .25), (.22, .22)], (0, -1, 0), [DUSK, HIDE, HIDE])
    d = X.unit(end - knee)
    clay.tube("Out" + side, [knee - d * .12, knee + (end - knee) * .3, knee + (end - knee) * .7, end + d * .06], [(.25, .25), (.23, .22), (.16, .16), (.05, .05)], (0, -1, 0), [HIDE, LIGHT, PEARL2])
    for part, a, z, ts, w in (("In", root, knee, (.28, .54, .80), .24), ("Out", knee, end, (.24, .46, .66), .20)):      # shields of pearl on the bone
        v = z - a
        for j, t in enumerate(ts):
            p, q = a + v * t + A((0, -.24 * (1 - .45 * t * (part == "Out")), 0)), w * (1 - .18 * j * (part == "Out"))
            u = X.unit(v)
            clay.tube(part + side, [p - u * .34, p - u * .12, p + u * .16, p + u * .32], [(q * .4, .04), (q, .09), (q * .94, .085), (q * .5, .04)], (0, -1, 0), PEARL if j % 2 else PEARL2)


def giant_eye(f, s, side):
    turn_, at = FF.turn(0, 0, 42 * s), EYE * (s, 1, 1)
    FF.eyeball(f, "Body", "GlowEye" + side, at, turn_, R_EYE, (16, 22, 66), (255, 190, 70), (10, 10, 34), slim=.42, tall=.74)
    FF.sparks(f, "Body", at, turn_, R_EYE)
    # the lid: one dome that turns about the eye's x; the film knows it open as it stands here
    hinge = lambda a, b, q: A((q * math.cos(b), -q * math.sin(b) * math.sin(a), q * math.sin(b) * math.cos(a)))          # noqa: E731
    bs, r0, r1 = np.radians(np.linspace(3, 177, 11)), 1.11, 1.22
    steps = [(-90, r0), (-90, r1 - .02), (-82, r1), (-45, r1), (-10, r1), (25, r1), (58, r1), (80, r1), (90, r1 - .03), (90, r0), (45, r0), (0, r0), (-45, r0)]
    cols = [(60, 112, 208)] * 3 + [(76, 132, 224), (92, 152, 234), (110, 172, 242), (130, 190, 248), (150, 206, 252)] + [(34, 60, 140)] * 5
    rows = [[hinge(math.radians(a), b, q) for b in bs] for a, q in steps]
    m = len(rows)
    q = [A([rows[j][i], rows[j][i + 1], rows[(j + 1) % m][i + 1], rows[(j + 1) % m][i]]) for j in range(m) for i in range(10)] + [A([w[0] for w in rows]), A([w[-1] for w in rows][::-1])]
    if sum(np.dot(p[0], np.cross(p[e], p[e + 1])) for p in q for e in range(1, len(p) - 1)) < 0:
        q = [p[::-1] for p in q]
    f.put("Lid" + side, F.Skin(q, [cols[j] for j in range(m) for _ in range(10)] + [cols[0]] * 2), rot=turn_, to=at, size=R_EYE)


def giant_things(f, clay):
    """what has settled on it while it slept, windows of light in its fins, stars on its skin"""
    on = lambda t, a: (TRUNK.at(t, a), TRUNK.out(t, a))                                                         # noqa: E731

    def top(p, way):
        w = X.unit(way)
        return skin(clay, p, w), w
    for i, (p, way, r) in enumerate((((1.30, -1.62, .9), (.6, .2, 1), .13), ((1.52, -1.44, .8), (.7, .2, 1), .09), ((1.20, -1.36, .9), (.5, .3, 1), .08), ((-1.60, -1.05, .8), (-.8, .1, 1), .13), ((-1.44, -.86, .9), (-.7, .1, 1), .08),
                                     ((-.34, -1.52, .9), (-.1, .1, 1), .11), ((-.52, -1.34, .9), (-.2, .1, 1), .07), ((1.7, .7, .6), (1, 0, .6), .12), ((1.62, .92, .7), (1, 0, .7), .08), ((-1.35, 1.9, .5), (-1, .1, .7), .11), ((-1.2, 2.1, .6), (-1, .1, .8), .07))):
        at, out = top(p, way)
        FF.barnacle(f, "Body", at, out, r, i)
    pink, orange, violet = [(0, (196, 50, 104)), (1, (255, 160, 170))], (255, 158, 74), [(0, (104, 62, 200)), (1, (214, 170, 255))]
    for t, a, kind, high in ((.10, 33, "pink", .66), (.24, -36, "pipes", .58), (.30, 34, "violet", .50), (.06, -40, "violet", .54), (.44, -34, "pink", .46), (.56, 36, "pipes", .36)):
        at, out = on(t, a)
        at, out = skin(clay, at, out) - out * .02, X.unit(out + A((0, 0, .7)))
        if kind == "pipes":
            FF.pipes(f, "Body", at, out, high, orange, int(t * 100))
        else:
            FF.branch(f, "Body", at, out, high, pink if kind == "pink" else violet, int(t * 100) + 3)
    d = np.random.default_rng(15)
    for i in range(12):                                     # stars on its skin
        p, out = on(d.uniform(.02, .52), d.uniform(58, 98))
        r = d.choice([.055, .08, .11])
        for s in (1, -1):
            w = out * (s, 1, 1)
            f.solid("GlowSkin", [F.gem(skin(clay, p * (s, 1, 1), w) + w * .03, w, 4, r, r * .5, .05)], WHITE)
    for x, y, r in ((.20, -2.72, .06), (.32, -2.36, .09), (.20, -1.98, .06)):                                    # and between its brows
        for s in (1, -1):
            at, out = top((x * s, y, .6), (.25 * s, -.25, 1))
            f.solid("GlowSkin", [F.gem(at + out * .03, out, 4, r, r * .5, .05)], WHITE)
    for s, side in ((1, "L"), (-1, "R")):
        for i, (deg, far) in enumerate(((32, 46), (18, 44), (4, 38), (-10, 32), (-25, 24))):
            a, b = math.radians(deg), math.radians(deg + (8 if i == 0 else 3))
            p0 = A((s * 17, 1.1 * i, 7 - 3.6 * i)) / GIANT
            p1 = p0 + 30 / GIANT * A((s * math.cos(a), 0, math.sin(a)))
            p2 = p1 + far / GIANT * A((s * math.cos(b), 0, math.sin(b)))
            for part, p, q in (("In", p0 + (p1 - p0) * .68, .20), ("Out", p1 + (p2 - p1) * .32, .21), ("Out", p1 + (p2 - p1) * .64, .16)):
                y = W.touch(clay, part + side, p, (0, -1, 0))[1]
                frame, glow = X.panel((p[0], y, p[2]), (0, -1, 0), q, WHITE, "night", ((40, 100, 170), (110, 220, 230), (210, 255, 250)), i + 3, up=X.unit(p2 - p1), long=1.5)
                f.put(part + side, frame).put("Glow" + part + side, glow)
        knee = A((43.4 * s, 0, 28.2)) / GIANT
        f.put("In" + side, *X.jewel(W.touch(clay, "In" + side, knee, (0, -1, 0)) + (0, -.03, 0), (0, -1, 0), .16, (120, 250, 240), "gold", 8))


# ------------------------------------------------------------------------------------------------ the small fish

def LagoonFry():
    """a small fish, 4 long: orange with two white bands, fins like petals, a smile"""
    f = soft("LagoonFry", .55, 1.0)
    clay = K.Clay(0.0, .08)
    coat = K.fur((255, 206, 120), (255, 152, 66), (226, 100, 46), (150, 52, 40))
    warm, deep, light = coat(.10), coat(-.40), coat(.85)
    band, line = tone((244, 247, 255), .5, .84), tone((84, 46, 84))
    ys = (-2.62, -2.1, -1.0, .4, 1.6, 2.4, 2.9)
    hull = W.Hull([(0, y, z) for y, z in zip(ys, (-.08, .04, 0, 0, 0, 0, 0))], [(.28, .24), (.92, 1.10), (1.32, 1.72), (1.24, 1.66), (.78, 1.06), (.42, .64), (.26, .50)], .90)
    at_y = lambda y: float(np.interp(y, ys, np.linspace(0, 1, 7)))                                              # noqa: E731
    stripes = [(-1.10, -.98, line), (-.98, -.52, band), (-.52, -.40, line), (.86, .97, line), (.97, 1.35, band), (1.35, 1.46, line)]
    cuts = [0, at_y(-2.1), at_y(-1.6), *sorted({at_y(y) for a, z, _ in stripes for y in (a, z)} | {at_y(.2)}), 1]

    def paint(t, a):
        for y0, y1, c in stripes:
            if at_y(y0) < t < at_y(y1):
                return c
        return light if a > 125 else deep if a < 30 else warm
    W.trunk(clay, "Body", hull, cuts, paint, n=12, ends=(.80, .7))
    # a smile of two lips, a dark line between them
    for z, w, y, c in ((.0, .13, 0, light), (-.15, .10, .07, line), (-.30, .13, .02, light)):
        clay.tube("Body", [(-.66, -2.16 + y, z + .16), (-.36, -2.62 + y, z + .02), (0, -2.78 + y, z - .02), (.36, -2.62 + y, z + .02), (.66, -2.16 + y, z + .16)], [(.05, .05), (.14, w), (.16, w * 1.1), (.14, w), (.05, .05)], (0, 0, 1), c)
    # fins like petals: thin closed skins on soft bones
    fin, bone = [tone((222, 66, 62)), tone((240, 92, 74)), tone((250, 128, 92)), tone((255, 190, 132))], tone((255, 164, 108))
    d = lambda a: A((0, math.cos(math.radians(a)), math.sin(math.radians(a))))                                  # noqa: E731
    W.fan(clay, "Body", [((0, 2.5, .34 * math.sin(math.radians(a))), A((0, 2.3, 0)) + d(a) * q) for a, q in ((64, 1.75), (36, 2.0), (0, 1.5), (-36, 2.0), (-64, 1.75))], (1, 0, 0), fin, .13, bone, .12, .10, .03)
    W.fan(clay, "Body", [((0, y, z), A((0, y, z)) + d(a) * q) for y, z, a, q in ((-.75, 1.45, 72, 1.25), (-.15, 1.52, 56, 1.45), (.45, 1.44, 42, 1.35), (.95, 1.18, 28, 1.1))], (1, 0, 0), fin, .11, bone, .11, .10, .03)
    W.fan(clay, "Body", [((1.14, -.30, -.40), (1.86, .32, -.10)), ((1.12, -.24, -.58), (1.98, .42, -.62)), ((1.04, -.18, -.76), (1.80, .38, -1.10))], (.5, -.7, .3), fin, .06, bone, .10, .09, .03, twin=True)
    W.fin(clay, "Body", [(.30, .10, -1.45), (.42, .52, -1.95), (.50, .98, -2.30)], [.62, .60, .10], (1, 0, .1), fin, m=3, thick=.30, twin=True)
    clay.put(Bridge(f, {"Body": ""}))
    f.eye("", None, (1.24, -1.50, .42), (1, -.36, .06), .40, .40, (255, 170, 84), (74, 196, 232), "round", .15)
    return f


def register(figures):
    global FF
    FF = figures
    FF.FIGURES.update(LagoonGiant=LagoonGiant, LagoonFry=LagoonFry)
