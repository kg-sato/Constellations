"""film_smooth_birds (2026-12-28): the birds of the films in the smooth look of the creatures (docs/FORM_LOOK.md): few closed pieces with wide soft edges from the creatures'
kit (beasts_form/B/_blocks.py and _birds.py); only crowns, plates, cuffs and stones are finely cut. register() puts them into film_figures under the names of the cube ones, which
keep what the films know: size, origin, names of all parts, hinges, Glow parts white.
    python tools/art/turn.py tools/art/film_figures.py PhoenixBird [RavensThief ...]           four views each, qa/film_sets/figures/<Name>.jpg

A figure is drawn as in film_figures: front -Y, up +Z, +X = its left (the game's -x), in units of k studs. figure() begins one, its .clay is the kit's; done() ends it."""
import math
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "beasts_form", "B"))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
import petlight as G  # noqa: E402
from _blocks import A, X  # noqa: E402

FF = None                                                               # the film_figures that runs; register() sets it
SNOW = ((255, 255, 255), (232, 243, 255), (186, 210, 246))
ICE = ((226, 244, 255), (178, 216, 252), (124, 172, 236))
CYAN = ((196, 250, 255), (124, 226, 252), (70, 176, 234))
AZURE = ((132, 204, 255), (78, 156, 244), (46, 108, 214))
ROYAL = ((92, 136, 244), (52, 86, 208), (34, 52, 156))
NAVY = ((60, 74, 164), (36, 46, 122), (24, 28, 84))
LILAC = ((224, 214, 255), (184, 170, 250), (138, 120, 222))
GOLD = ((255, 230, 126), (255, 200, 70), (234, 150, 42))
EMBER = ((255, 188, 92), (248, 146, 56), (208, 100, 40))
PALE = ((255, 250, 214), (255, 232, 160), (240, 184, 96))
WINE, PINK = ((150, 44, 84), (112, 28, 66), (74, 16, 48)), ((255, 160, 176), (242, 110, 136), (196, 70, 104))
SILVER, SILVER2 = ((86, 140, 226), (164, 210, 252), (236, 248, 255)), ((104, 96, 208), (170, 164, 246), (232, 226, 255))
FLAME = (.42, .80, 1, .84, .10)                                         # a feather that ends in a point


def figure(name, k, grow=1.25):
    f = FF.Figure(name, k, .3, {}, together=False, grow=grow)
    f.clay = K.Clay(middle=0, rise=.10)
    return f


def done(f):
    """gives the clay to the figure, whose light becomes the soft one of the creatures"""
    f.clay.put(types.SimpleNamespace(put=lambda part, skin, studs=False: f.put(part, skin)))
    built = f.built

    def soft():
        was = G.forms
        K.light()
        ours = G.forms
        G.forms = lambda meshes, others, size, k: ours(meshes, others, size, .75)
        try:
            return built()
        finally:
            G.forms = was
    f.built = soft
    return f


def barrel(clay, part, rows, tones, k=1.0, n=12):
    """a body along y in one closed piece: rows = (y, z, half width, half height) from end to end, tones = from the top round to the belly, k = what the rows are multiplied with"""
    g = 2 * math.pi * (np.arange(n) - .5) / n
    rings = [[A((math.sin(a) * rx / math.cos(math.pi / n), y, z + math.cos(a) * rz / math.cos(math.pi / n))) * k for a in g] for y, z, rx, rz in rows]
    clay.form(part, rings, [[tones[min(min(i, n - i), len(tones) - 1)] for i in range(n)]] * (len(rows) - 1), k=len(clay.forms))


def window(e, coat, rim, dark, slant=-13, s=1.0):
    """the closed frame of an eye that is a ball of its own, as K.eye_blocks makes one, with a larger window: .78 * s wide and .44 * s high. e = K.eye_frame, rim = the tone of its edge"""
    def ring(y, hx, z0, z1, c, tilt=0.0, dx=0.0):
        m, h = (z0 + z1) / 2, (z1 - z0) / 2
        o = [(hx, -h + c), (hx, h - c), (hx - c, h), (c - hx, h), (-hx, h - c), (-hx, c - h), (c - hx, -h), (hx - c, -h)]
        return [e.at(A((x + dx, y, m + z - x * math.tan(math.radians(tilt)))) * s) for x, z in o]
    e.clay.form(e.part, [ring(1.04, .66, -.72, .64, .17, 0, -.17), ring(.23, .72, -.66, .60, .16, 0, -.03), ring(.0, .67, -.58, .54, .15), ring(-.13, .54, -.43, .40, .15, slant * .7), ring(-.17, .45, -.31, .26, .15, slant),
                         ring(-.15, .39, -.25, .19, .14, slant), ring(.08, .38, -.245, .185, .14, slant)], [coat, coat, coat, coat, rim, dark], twin=True, solid=False)
    e.add(A((0, .17, 0)) * s, A((.50, .04, .34)) * s, (0, 0, 0), dark, bev=0)


def armour(f, part, at, out, way, long, wide, metal, thick=.13):
    """a cut scale that lies flat on the skin of a part: its upper edge at `at`, from there along `way`"""
    a, z = (W.touch(f.clay, part, A(at, float) + A(way, float) * t * long, out) for t in (.08, .92))
    way = X.unit(z - a)
    o = X.unit(A(out, float) - way * (A(out, float) @ way))
    f.put(part, X.scale(a + o * thick * .55, o, way, long, wide, metal, thick))


# ------------------------------------------------------------------------------------------------ film 8: the phoenix of ice

PHX = 3.2                                                               # studs to a unit


def PhoenixBird():
    """0 = the middle of its back; it flies towards its front. Neck1..3 and Tail1..4 have their joint at 0 of their own, the head too: the film puts one on the end of the other"""
    f = figure("PhoenixBird", PHX, 1.3)
    clay, k = f.clay, 1 / PHX
    back = (ROYAL, ROYAL, AZURE, AZURE, ICE, ICE, SNOW)
    barrel(clay, "Body", ((-14.8, .9, 2.8, 2.9), (-13.4, .8, 3.9, 4.0), (-10, .1, 5.0, 5.0), (-5, -.7, 6.1, 5.9), (0, -.6, 6.1, 5.7), (6, 0, 4.9, 4.5), (11, .7, 3.2, 2.8), (14.5, 1.0, 1.7, 1.4)), back, k)
    for y, z, rx, rz, n, step, long, tones in ((8.2, .3, 4.1, 3.6, 6, 34, 6.6, (AZURE, CYAN)), (3.8, -.3, 5.4, 5.0, 7, 32, 7.2, (ROYAL, AZURE)), (-.8, -.6, 6.0, 5.6, 6, 36, 7.4, (AZURE, CYAN)),
                                                (-5.2, -.6, 5.9, 5.8, 7, 34, 7.4, (ROYAL, AZURE)), (-9.6, .1, 5.0, 5.0, 6, 38, 7.0, (AZURE, CYAN))):
        W.row(clay, "Body", A((0, y, z)) * k, rx * k, rz * k, W.half(n, step), long * k, tones, (0, 1, 0), thick=.10)
    for s in (1, -1):                                                   # its feet hang ready to seize
        clay.tube("Body", [A((3.0 * s, 1.0, -3.0)) * k, A((3.3 * s, 2.4, -5.0)) * k, A((3.1 * s, 4.4, -6.6)) * k], [(.62, .62), (.66, .72), (.34, .36)], (s, 0, 0), ICE)
        clay.tube("Body", [A((3.1 * s, 4.0, -6.2)) * k, A((3.0 * s, 3.4, -8.0)) * k], [(.24, .24), (.20, .20)], (s, 0, 0), GOLD)
        W.foot(clay, "Body", A((3.0 * s, 2.6, -8.9)) * k, GOLD, NAVY, rot=(38, 0, 0), long=1.15, w=.17, high=.34)
    # the breastplate: broad scales of silver ice in rows
    for row, (y, n) in enumerate(((-1.4, 3), (-4.9, 4), (-8.4, 3))):
        for x in W.half(n, 34):
            a = math.radians(x)
            armour(f, "Body", A((math.sin(a) * 5.4, y - 1.6, -.4 - math.cos(a) * 5.4)) * k, (math.sin(a), 0, -math.cos(a)), (0, 1, 0), 1.75, .66 - .04 * row, SILVER2 if row % 2 else SILVER)
    # the neck in three pieces: hackles that run back over the joint, broad plates down the throat
    for i, (long, r0, r1) in enumerate(((6.6, 3.9, 3.4), (6.2, 3.4, 3.0), (5.8, 3.0, 2.8))):
        part = f"Neck{i + 1}"
        barrel(clay, part, ((2.4, 0, r0 * .66, r0 * .66), (1.2, 0, r0 * .93, r0 * .93), (-.6, 0, r0, r0), (-long * .55, 0, (r0 + r1) / 2, (r0 + r1) / 2), (-long, 0, r1, r1), (-long - 1.2, 0, r1 * .74, r1 * .74)), back, k)
        for y, turn_, tones in ((-1.6, 0, (AZURE, CYAN)), (-5.0, .5, (ROYAL, AZURE))):
            r = np.interp(-y, (0, long), (r0, r1))
            W.row(clay, part, A((0, y, 0)) * k, r * k, r * k, W.half(7 - int(turn_ * 2), 36), 6.4 * k, tones, (0, 1, 0), thick=.09)
        for j, y in enumerate((.2, -3.0, -6.0)):
            armour(f, part, A((0, y - 1.1, -r0)) * k, (0, 0, -1), (0, 1, 0), 1.35, .80 - .09 * i - .04 * j, SILVER2 if j % 2 else SILVER)
        if i == 0:
            f.put(part, *X.jewel(W.touch(clay, part, A((0, -4.4, -4)) * k, (0, 0, -1)) + (0, 0, -.24), (0, 0, -1), .34, (255, 176, 60), "gold", 8, up=(0, 1, 0), long=1.4))
    head(f)
    # the crest: a crown of flames, a stone of light in the five highest
    for x, long, up, wide in ((5.4, 8.6, 3.4, 1.15), (4.2, 11.0, 5.8, 1.30), (2.3, 13.0, 7.8, 1.45), (0, 14.4, 9.2, 1.60)):
        for s in (1, -1) if x else (1,):
            p, q = A((s * x * .30, -3.6 + .16 * x, 3.0 - .10 * x)) * k, A((s * x, -3.4 + long, 3.0 + up)) * k
            o = X.unit(np.cross((1.0, 0, 0), q - p))
            o = X.unit((o if o[2] > 0 else -o) + (s * x * .03, 0, 0))
            W.quill(clay, "Crest", p, q, o, wide * k, (ROYAL, AZURE, CYAN, SNOW), .11, shape=FLAME)
            W.quill(clay, "Crest", p, p + (q - p) * .52 + o * .16, o, wide * k * .86, (LILAC,), .09, .05, shape=FLAME)
            if x < 5:
                set_, stone = X.jewel(p + (q - p) * .74 + o * .10, o, .17 if x == 0 else .145, (255, 255, 255), "gold", 8, up=q - p, long=1.8)
                f.put("Crest", set_).put("GlowCrest", stone)
    # the tail: a fan, then three pieces of long plumes, which end in broad leaves with a stone of light
    fan = [(A((x * .24, -1.6, 0)) * k, A((x, y, -.09 * abs(x))) * k, A((-.02 * x, 0, 1.0))) for x, y in ((9.2, 10.8), (6.4, 14.2), (3.3, 16.6), (0, 17.8), (-3.3, 16.6), (-6.4, 14.2), (-9.2, 10.8))]
    W.plumage(clay, "Tail1", fan, 7, (ROYAL, AZURE, CYAN), thick=.10, twin=False)
    W.plumage(clay, "Tail1", fan, 6, (LILAC,), long=.56, lift=.15, thick=.08, twin=False)
    for n, (part, long, wide, w) in enumerate((("Tail2", 20, 5.6, 2.3), ("Tail3", 20, 4.8, 2.1), ("Tail4", 19, 4.3, 2.0))):
        tones = ((ROYAL, ROYAL, AZURE), (AZURE, AZURE, CYAN), (AZURE, CYAN, SNOW))[n]
        shape = (.72, .92, 1, .96, .40) if n < 2 else (.62, .74, .92, 1.16, .16)
        for x, z, more, slim, tone in ((-.55, -.30, -2.5, .80, (LILAC,)), (.55, -.30, -2.5, .80, (LILAC,)), (-1, 0, 0, 1, tones), (1, 0, 0, 1, tones), (0, .34, 2.5, 1.15, tones)):
            W.quill(clay, part, A((x * wide * .82, -5.5, z)) * k, A((x * wide, long + more, z)) * k, (-.12 * x, 0, 1.0), w * slim * k, tone, .10, shape=shape)
            if n and z >= 0:
                set_, stone = X.jewel(A((x * wide * .98, (long + more) * .80, z)) * k + (0, 0, .10), (-.12 * x, 0, 1.0), .19, (255, 255, 255), "gold", 8, up=(0, 1, 0), long=1.8)
                f.put(part, set_).put("Glow" + part, stone)
    return done(f)


def head(f):
    """its eyes are pieces of the film's own at 2.18, 1.75, -4.5, round, 1.18 wide, looking 52 degrees outwards: each one looks out of a closed frame under a heavy brow"""
    clay, k = f.clay, 1 / PHX
    h, j = K.Frame(clay, "Head", (0, -.68, .48), k=1.62), K.Frame(clay, "Jaw", (0, -.68, .48), k=1.62)
    K.skull(h, SNOW, rows=[(.56, -.28, .40, .42, .32, .13), (.24, -.42, .58, .68, .48, .20), (-.16, -.42, .60, .72, .46, .20), (-.50, -.32, .47, .46, .32, .14), (-.72, -.20, .36, .28, .20, .09)])
    K.cheeks(h, SNOW, rows=[(-.74, (.08, .36), -.32, .0, .06), (-.34, (.10, .66), -.46, .04, .12), (.10, (.10, .74), -.46, .06, .13), (.40, (.10, .56), -.34, .04, .11)])
    turn_ = math.radians(47)
    look = A((math.sin(turn_), -math.cos(turn_), 0))
    ball = A((2.18, -4.5, 1.75)) * k
    window(K.eye_frame(clay, "Head", ball + look * .28, look, ROYAL), ROYAL, SNOW, ((30, 40, 110), (22, 30, 88), (14, 20, 64)), -13)
    # its brows: short gold feathers that lie over each other from the root of the beak to the temple, close to the head, each a little further round
    for p, way, long, wide in (((.78, -.26, .46), (.02, 1, .10), 1.10, .22), ((.62, -.50, .45), (.36, .92, .12), 1.20, .25), ((.36, -.74, .41), (.72, .62, .15), 1.20, .26), ((.10, -.88, .36), (.90, .22, .17), 1.05, .24)):
        W.plume(h, p, way, long, wide, (GOLD, GOLD, PALE), up=(.30, -.62, 1), thick=.13, bend=.10)
    W.bill(h, ((-.52, .02, .36, .30), (-.94, .05, .35, .285), (-1.36, .01, .29, .235), (-1.72, -.14, .21, .170), (-1.95, -.40, .135, .110), (-1.93, -.76, .035, .035)), (EMBER, GOLD, GOLD, PALE, PALE), hole=(A((.30, -.86, .16)), WINE))
    W.mouth(j, [(-.30, -.56, -.30, .30, .30, .08), (-.80, -.53, -.30, .26, .27, .07), (-1.24, -.48, -.30, .18, .19, .05), (-1.58, -.43, -.33, .08, .09, .02)], EMBER, WINE, PINK, long=(.46, .34))
    for p, way, long, wide, tones in (((.34, .10, -.40), (.10, 1, -.26), 1.8, .34, (SNOW, ICE)), ((.60, .04, -.22), (.16, 1, -.12), 2.1, .36, (ICE, CYAN)), ((.68, .06, .04), (.22, 1, .06), 2.5, .36, (AZURE, CYAN)),
                                      ((.62, .10, .30), (.20, 1, .20), 2.4, .36, (ROYAL, AZURE))):
        W.plume(h, p, way, long, wide, tones, up=(1, -.12, .1), thick=.09)      # a mane behind each cheek
    W.row(clay, "Head", h.at((0, .02, .05)), .62 * 1.62, .54 * 1.62, W.half(5, 34), 1.55, (ROYAL, AZURE), (0, 1, -.10), thick=.09)
    # the diadem
    p = W.touch(clay, "Head", h.at((0, -.42, .5)), (0, -.35, 1))
    f.put("Head", X.plate(p + (0, .30, .10), (0, -.40, 1), (0, -1, -.40), .40, .92, SILVER, .10, .5, ridge=False), *X.jewel(p + (0, -.16, .10), (0, -.45, 1), .20, (255, 176, 60), "gold", 8, long=1.5))


WRIST, WK = (19, 11), 6.4                                               # from the shoulder, in studs; the film knows it too


def PhoenixWings():
    """raised like a fan in the plane of x and z, their front to the viewer; 0 is the middle between the shoulders. In turns about (3, 0), Out about (22, 11)"""
    f = figure("PhoenixWings", WK, 1.3)
    clay, k, front = f.clay, 1 / WK, A((0, -1.0, 0))
    q = lambda x, z, deg, long: (A((3 + x, 1.2, z)) * k, A((3 + x + math.cos(math.radians(deg)) * long, 1.2, z + math.sin(math.radians(deg)) * long)) * k, front)      # noqa: E731
    hand = [q(*WRIST, deg, long) for deg, long in ((60, 29), (48, 36), (36, 40), (24, 41.5), (12, 40), (0, 36), (-12, 31))]
    arm = [q(WRIST[0] * u, WRIST[1] * u, deg, long) for u, deg, long in ((.98, -18, 28), (.78, -28, 26), (.58, -39, 23.5), (.38, -51, 20.5), (.18, -63, 17), (.02, -74, 13.5))]
    for part, long_, n in (("OutL", hand, (7, 7, 6, 6)), ("InL", arm, (6, 6, 5, 5))):
        turned = [(a, b, -o) for a, b, o in long_]
        W.plumage(clay, part, long_, n[0], (ROYAL, AZURE, CYAN, SNOW), shape=(.50, .86, 1, .90, .22), thick=.10)
        for row, m, tones, long, lift in ((long_, n[1], (ICE,), .60, .14), (long_, n[2], (LILAC,), .34, .27), (turned, n[3], (AZURE,), .58, .14)):
            W.plumage(clay, part, row, m, tones, long=long, lift=lift, thick=.07)
    # the arm: plates of silver ice over it, gold cuffs, a stone on the wrist, a horn at the end of the hand
    a, z = A((1.6, 0, -.8)) * k, A((3 + WRIST[0], 0, WRIST[1])) * k
    up = X.unit(np.cross(z - a, front))
    up = up if up[2] > 0 else -up
    clay.tube("InL", [a, a * .7 + z * .3, a * .25 + z * .75, z + (z - a) * .06], [(.46, .50), (.50, .54), (.44, .48), (.34, .38)], front, ROYAL, twin=True)
    end = z + A((6.8, 0, 11.4)) * k
    clay.tube("OutL", [z - (end - z) * .20, z, z * .45 + end * .55, end], [(.36, .40), (.46, .48), (.32, .34), (.12, .14)], front, ROYAL, twin=True)
    clay.lock("OutL", [end - (0, 0, .2), end + A((.10, -.14, .42)), end + A((.02, -.40, .96))], front, .20, .16, (SNOW,), slim=(1, .8, .2), twin=True)
    for s, side in ((1, "L"), (-1, "R")):
        m = (lambda skin: skin) if s > 0 else FF.mirrored
        for i in range(4):
            p = z + (a - z) * (.13 + .215 * i)
            f.put("In" + side, m(X.scale(p + front * .52 + (z - a) * .10, front + up * .15, a - z, 1.05, .46, SILVER2 if i % 2 else SILVER, .13)))
        for t, r in ((.05, .50), (.93, .56)):
            p = z + (a - z) * t
            f.put("In" + side, m(K.sleeve(p + X.unit(z - a) * .15, p - X.unit(z - a) * .15, front, r * .92, r, [(214, 134, 40), (255, 196, 72), (255, 232, 140), (255, 196, 72), (214, 134, 40)])))
        f.put("Out" + side, *(m(g) for g in X.jewel(z + front * .56, front, .30, (255, 176, 60), "gold", 8)))
        for p, t, _ in hand:                                            # a drop of light near the end of every long feather
            set_, stone = X.jewel(p + (t - p) * .80 + front * .10, front, .20, (255, 255, 255), "gold", 8, up=t - p, long=1.8)
            f.put("Out" + side, m(set_)).put("GlowOut" + side, m(stone))
    return done(f)


def PhoenixEye():
    """an eye of radius 1 that looks to its front; its lid turns about x: 0 = shut, 158 = open and out of sight in the head"""
    f = FF.Figure("PhoenixEye", 1, .1, {}, together=False, grow=1.0)
    FF.eyeball(f, "", None, (0, 0, 0), None, 1, (24, 40, 116), (156, 244, 255), (8, 10, 34))
    FF.sparks(f, "GlowSpark", (0, 0, 0), None, 1, ((-.32, .13, .13), (.27, -.30, .08)))      # below the lid that hangs low
    lid(f, "Lid", ((70, 128, 222), (150, 206, 252)))
    return f


def lid(f, part, colours, end=168, n=9, m=14):
    """an eyelid in one smooth closed shell round a ball of radius 1, from above it (0) to `end` degrees; colours = at its hinge and at its edge, which has a dark lash"""
    at = lambda a, b, r: A((r * math.cos(b), -r * math.sin(b) * math.sin(a), r * math.sin(b) * math.cos(a)))          # noqa: E731
    bs, angles = np.radians(np.linspace(2, 178, m)), np.radians(np.linspace(0, end, n))
    rows = [[at(a, b, r) for b in bs] for a, r in [(a, 1.12) for a in angles[:-1]] + [(angles[-1] - .06, 1.13), (angles[-1], 1.10), (angles[-1], 1.05)] + [(a, 1.05) for a in angles[-2::-1]]]
    c0, c1 = A(colours[0], float), A(colours[1], float)
    q, c = [], []
    for i in range(len(rows)):
        two, t = rows[(i + 1) % len(rows)], min(i / (n - 1), 1)
        for e in range(m - 1):
            q.append(A([rows[i][e], rows[i][e + 1], two[e + 1], two[e]]))
            c.append(c0 + (c1 - c0) * t if i < n - 1 else A((30, 44, 116), float))
    if sum(np.dot(p[0], np.cross(p[e], p[e + 1])) for p in q for e in (1, 2)) < 0:
        q = [p[::-1] for p in q]
    f.put(part, X.F.Skin(q, c))


# ------------------------------------------------------------------------------------------------ film 10: the ravens; the white birds of CALL THEM BACK

RVK = .5
INK = ((88, 74, 138), (54, 44, 90), (28, 22, 48))
SHEEN = ((116, 98, 178), (76, 62, 126), (42, 33, 74))
VIOLET = ((182, 136, 240), (134, 92, 202), (82, 56, 144))
HORN = ((196, 188, 226), (136, 124, 172), (82, 72, 114))
CLAW = ((70, 60, 100), (44, 36, 66), (24, 19, 38))


def flat_wing(clay, part, s, joint, bone, rows, n, tones, arm, thick=.06):
    """a wing that lies flat, its front edge to the front: s = its side, bone = from the shoulder to the wrist, rows = the long feathers from the tip to the body (root on the arm
    0..1, degrees back from straight out, length), n and tones = how many the long row and the shorter ones over it have, and their tones, arm = how thick the bone is"""
    j = A(joint) * (s, 1, 1)
    e = j + A(bone) * (s, 1, 1)
    quills = []
    for u, deg, long in rows:
        c = A((s * math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0))
        p = j + (e - j) * u
        quills.append((p, p + c * long - (0, 0, .10 * long * abs(c[0])), A((0, 0, 1.0))))
    for m, tone, (long, lift) in zip(n, tones, ((1, 0), (.58, .10), (.34, .19))):
        W.plumage(clay, part, quills, m, tone, long=long, lift=lift, thick=thick * (.8 if lift else 1), twin=False, **({} if lift else dict(shape=(.50, .86, 1, .86, .26))))
    clay.tube(part, [j - (e - j) * .06, j * .45 + e * .55, e + (e - j) * .10], [(arm * 1.2, arm * 1.1), (arm * 1.1, arm), (arm * .5, arm * .5)], (0, 0, 1), tones[-1][0], n=8)


def tail(clay, part, root, long, spread, n, tones, cover=None, wide=.62, thick=.06):
    """a flat fan of a tail behind `root`"""
    q = []
    for a in np.linspace(spread, -spread, 5):
        t = math.radians(a)
        p = A(root, float) + (.35 * math.sin(t), 0, 0)
        q.append((p, p + A((math.sin(t), math.cos(t), -.05)) * long * (1 - .12 * abs(a) / spread), A((-.2 * math.sin(t), 0, 1.0))))
    W.plumage(clay, part, q, n, tones, wide=wide, thick=thick, twin=False)
    if cover:
        W.plumage(clay, part, q, n - 1, cover, long=.52, lift=.09, thick=thick * .8, twin=False)


def leg(clay, part, s, x, y, z0, z1, skin, claw, r=.10, long=.44):
    """a thin leg with four toes on the ground"""
    c = A((s * x, y, z1))
    clay.tube(part, [(s * x, y + .06, z0), (s * x, y + .02, z1 + .10)], [(r * 1.25, r * 1.25), (r, r)], (s, 0, 0), skin)
    for a, q in ((-30, .92), (0, 1), (30, .92), (180, .72)):
        d = A((math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), 0))
        to = lambda t, h: c + d * long * q * t + (0, 0, h)                                                     # noqa: E731, B023
        clay.tube(part, [to(-.1, .07), to(.5, .09), to(1, .03)], [(r * .9, r * .8), (r, r * .8), (r * .7, r * .6)], (0, 0, 1), skin, n=4)
        clay.lock(part, [to(.95, .04), to(1.25, .06), to(1.5, -.05)], (0, 0, 1), r * .6, r * .55, (claw,), slim=(1, .5))


RAVEN_BODY = ((-2.35, .34, .34, .34), (-1.9, .24, .56, .56), (-1.2, .12, .78, .76), (0, -.06, .92, .84), (1.05, .0, .74, .64), (1.9, .12, .42, .34), (2.3, .15, .22, .18))


def RavensRaven():
    """one of the flock: 3.6 long, 6.4 from tip to tip; the shoulders of its wings at .28, .16, -.05"""
    f = figure("RavensRaven", RVK, 1.3)
    clay = f.clay
    barrel(clay, "", [r for i, r in enumerate(RAVEN_BODY) if i not in (1, 6)], (SHEEN, INK, INK, INK, INK), n=8)
    K.Frame(clay, "", (0, -2.02, .40)).form([(.50, -.26, .32, .34, .28, .10), (.10, -.36, .42, .46, .36, .14), (-.40, -.28, .32, .36, .24, .10), (-.62, -.18, .20, .24, .16, .06)], INK)
    clay.tube("", [(0, -2.50, .40), (0, -3.05, .42), (0, -3.70, .30), (0, -4.15, .06)], [(.23, .23), (.21, .18), (.14, .11), (.03, .03)], (1, 0, 0), HORN, n=4)
    clay.tube("", [(0, -2.45, .14), (0, -3.70, .10)], [(.10, .17), (.04, .05)], (1, 0, 0), HORN, n=4)
    for x in (-.62, 0, .62):
        clay.lock("", [(x * .3, 1.6, .16), (x * .7, 2.9, .12), (x, 4.1 - .5 * abs(x), .04)], (-.2 * x, 0, 1), .34, .10, (SHEEN if x == 0 else INK,), slim=(.8, 1))
    for s in (1, -1):
        clay.lock("", [(s * .14, -2.66, .62), (s * .36, -2.44, .72), (s * .46, -1.9, .74)], (s * .6, -.3, 1), .11, .07, (SHEEN,), slim=(1, .8))
        f.put("GlowEye", X.rings([X.ring_of(6, A((s * q, -2.40, .52)), A((0, 1.0, 0)), A((0, 0, 1.0)), r * 1.25, r) for q, r in ((.34, .17), (.49, .17), (.53, .11))], [(255, 255, 255)]))
        part, j = "WingL" if s > 0 else "WingR", A((s * .50, -.10, .32))
        e = j + A((s * 2.3, -.75, .06))
        for i, (u, deg, long, w) in enumerate(((1.0, 4, 3.1, .36), (.97, 20, 3.1, .38), (.90, 37, 2.8, .42), (.72, 54, 2.5, .48), (.46, 70, 2.2, .52), (.18, 84, 1.9, .52))):
            c, p = A((s * math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)), j + (e - j) * u + (0, 0, .025 * i)
            clay.lock(part, [p, p + c * long * .55 + (0, 0, .03 * long), p + c * long - (0, 0, .10 * long * abs(c[0]))], (0, 0, 1), w, .09, (SHEEN if i % 2 else INK, VIOLET), slim=(1, .78))
        W.quill(clay, part, j - (s * .2, -.28, 0), e + (s * 1.0, .12, .02), (0, 0, 1), .60, (INK,), .16, .12)
    return done(f)


def RavensThief():
    """the one with the tuft, for close by: its head turns by itself about (0, .1, -.62), its wings have three rows of feathers"""
    f = figure("RavensThief", RVK, 1.1)
    clay = f.clay
    barrel(clay, "", RAVEN_BODY, (SHEEN, INK, INK, INK, INK, INK, INK))
    for y, z, rx, rz, n, step, tones in ((.95, .0, .74, .66, 5, 40, (SHEEN,)), (.25, -.04, .90, .82, 6, 38, (INK, SHEEN)), (-.50, .02, .88, .82, 5, 40, (SHEEN,)), (-1.20, .12, .78, .76, 6, 38, (INK, SHEEN))):
        W.row(clay, "", (0, y, z), rx, rz, W.half(n, step), 1.15, tones, (0, 1, -.10), thick=.07)
    for y, z, n in ((.10, -.62, 2), (-.55, -.56, 3), (-1.15, -.42, 2)):    # the ruffled breast
        for x in W.half(n, .56):
            p, q = W.lay(clay, "", (x, y, z), (x * .9, y + .95, z), (x * 1.3, -.15, -1))
            W.quill(clay, "", p, q, (x * 1.3, -.15, -1), .25, (INK, SHEEN), .06)
    tail(clay, "", (0, 1.55, .16), 2.6, 26, 6, (INK, SHEEN, VIOLET), (SHEEN,))
    h = K.Frame(clay, "Head", (0, -1.92, .50))
    K.skull(h, INK, rows=[(.58, -.30, .30, .36, .28, .11), (.22, -.42, .46, .52, .38, .16), (-.22, -.40, .46, .50, .36, .15), (-.56, -.27, .34, .36, .24, .11), (-.74, -.17, .23, .25, .17, .07)])
    K.cheeks(h, INK, rows=[(-.62, (.06, .27), -.27, .0, .05), (-.24, (.08, .50), -.42, .04, .10), (.14, (.08, .56), -.42, .06, .11), (.42, (.08, .44), -.30, .04, .09)])
    look, mid = X.unit((.84, -.54, .03)), h.at((.46, -.36, .10))
    K.eye_blocks(K.eye_frame(clay, "Head", mid, look, INK), INK, INK, VIOLET, CLAW, slant=-12, s=.86)
    del clay.all[-2:]                                                   # its brow is a piece of its own
    f.eye("Head", "GlowEye", mid, look, .28, .205, INK[1], (240, 96, 255), "round", .6)
    K.brow(h, SHEEN, ((.04, -.80, .24), (.26, -.78, .32), (.56, -.42, .43), (.74, .04, .56)), .125, .08)
    W.bill(h, ((-.48, .00, .27, .235), (-.98, .02, .26, .205), (-1.54, -.03, .205, .150), (-2.08, -.15, .130, .090), (-2.50, -.35, .040, .030)), (HORN,) * 4, hole=(A((.20, -.92, .10)), CLAW))
    W.bill(h, ((-.36, -.32, .13, .20), (-1.0, -.32, .10, .165), (-1.60, -.33, .075, .11), (-2.16, -.33, .025, .035)), (HORN,) * 3)
    W.plume(h, (.09, -.56, .24), (.10, -1, -.16), .78, .13, (SHEEN,), up=(.5, 0, 1), thick=.06)    # bristles over the root of the beak
    for p, way, long, wide in (((.34, .02, .20), (.10, 1, .02), 1.05, .26), ((.48, .02, -.10), (.12, 1, -.22), 1.10, .27), ((.36, -.02, -.32), (.06, 1, -.50), 1.10, .26), ((.13, -.10, -.38), (.02, .8, -.75), 1.05, .22)):
        W.plume(h, p, way, long, wide, (INK, SHEEN), up=(p[0] * 2, -.1, p[2] * 2), thick=.07)      # the shaggy throat and nape
    for x, long, up in ((.30, 1.10, .70), (.17, 1.42, 1.12), (0, 1.75, 1.50)):      # the tuft
        for s in (1, -1) if x else (1,):
            p, q = h.at((s * x * .8, -.12, .38)), h.at((s * x * 2.2, -.12 + long * .72, .44 + up))
            o = np.cross((1.0, 0, 0), q - p)
            W.quill(clay, "Head", p, q, (o if o[2] > 0 else -o) + (s * x, 0, 0), .20, (INK, SHEEN, VIOLET), .07, shape=FLAME)
    f.put("Head", *X.jewel(W.touch(clay, "Head", h.at((0, -.36, .5)), (0, -.4, 1)) + (0, -.02, .05), (0, -.5, 1), .12, (214, 80, 240), "silver", 8, up=(0, 1, 0)))
    far = ((1.0, 2, 3.45), (.98, 14, 3.5), (.95, 27, 3.25), (.86, 42, 2.85), (.68, 57, 2.5), (.44, 72, 2.25), (.20, 85, 2.05), (.04, 94, 1.9))
    for s in (1, -1):
        flat_wing(clay, "WingL" if s > 0 else "WingR", s, (.60, -.10, .40), (2.5, -.80, .06), far, (8, 5, 4), ((INK, SHEEN, VIOLET), (SHEEN,), (INK,)), .17)
        leg(clay, "Legs", s, .43, .16, -.70, -1.72, HORN, CLAW)
    return done(f)


def HomeBird():
    """a white bird, 5 across: its wings are parts of their own, L on its left and R on its right, and turn about its middle"""
    f = figure("HomeBird", .5, 1.0)
    clay = f.clay
    white, grey, ash = ((255, 255, 255), (246, 249, 255), (212, 224, 244)), ((226, 236, 252), (194, 210, 238), (150, 172, 212)), ((130, 142, 176), (92, 102, 138), (62, 70, 102))
    barrel(clay, "", ((-1.95, .62, .34, .36), (-1.55, .38, .56, .60), (-.9, .08, .84, .80), (.4, -.05, .90, .80), (1.5, .10, .62, .52), (2.2, .17, .34, .26)), (grey, grey, white, white, white, white, white))
    for y, z, rx, rz, n in ((.75, .02, .84, .72, 5), (-.10, .0, .90, .82, 4)):
        W.row(clay, "", (0, y, z), rx, rz, W.half(n, 36), 1.2, (grey,), (0, 1, -.05), thick=.06)
    tail(clay, "", (0, 1.75, .20), 1.75, 24, 5, (white, grey, ash), (white,))
    h = K.Frame(clay, "", (0, -1.98, .96), k=1.12)
    K.skull(h, white, rows=[(.54, -.32, .32, .38, .30, .13), (.20, -.46, .50, .60, .52, .20), (-.22, -.46, .50, .60, .54, .20), (-.52, -.34, .38, .44, .34, .14), (-.70, -.22, .26, .28, .18, .08)])
    look = X.unit((.86, -.50, .06))
    mid = W.touch(clay, "", h.at((.42, -.34, .08)), look) - look * .03      # so small a bird needs no frame round its eye
    X.LEAN[0] = 2                                                       # six of them, far away
    f.eye("", None, mid, look, .23, .21, (214, 224, 242), (84, 150, 240), "round", .1)
    X.LEAN[0] = 0
    W.bill(h, ((-.50, -.02, .20, .20), (-.86, .0, .185, .175), (-1.18, -.05, .135, .120), (-1.42, -.18, .050, .045)), (EMBER, GOLD, GOLD), hole=None)
    W.bill(h, ((-.42, -.24, .09, .17), (-.86, -.23, .075, .135), (-1.22, -.24, .025, .04)), (EMBER, EMBER))
    for s in (1, -1):                                                   # its feet, drawn in
        clay.tube("", [(s * .36, .35, -.72), (s * .36, 1.05, -.86)], [(.11, .11), (.09, .09)], (0, 0, 1), GOLD, n=4)
        W.quill(clay, "", (s * .36, .95, -.86), (s * .40, 1.60, -.88), (0, 0, -1), .20, (GOLD, EMBER), .05)
        far = ((1.0, 6, 1.95), (.97, 21, 1.95), (.86, 38, 1.8), (.64, 56, 1.65), (.38, 73, 1.5), (.10, 88, 1.4))
        flat_wing(clay, "R" if s > 0 else "L", s, (.72, -.30, .22), (2.2, -.35, .05), far, (6, 4, 3), ((white, grey, ash), (white,), (white,)), .17)      # L is the one at the game's +x
    return done(f)


# ------------------------------------------------------------------------------------------------ film 13: the falcons of the tomb

SAND = ((255, 216, 148), (244, 190, 124), (206, 136, 88))
STONE = ((246, 184, 122), (224, 152, 98), (178, 106, 72))
BRASS = ((255, 210, 112), (238, 174, 82), (182, 104, 58))
VERD = ((92, 224, 210), (40, 188, 178), (24, 136, 138))
RUST = ((188, 106, 68), (152, 82, 60), (106, 54, 58))
PLUM = ((124, 66, 92), (98, 48, 74), (66, 30, 56))


def pillar(clay, part, rows, tones, k=1.0, n=12):
    """an upright body in one closed piece: rows = (z, y, half width, half depth) from the foot to the head, tones = from the front round to the back"""
    g = 2 * math.pi * (np.arange(n) - .5) / n
    c = math.cos(math.pi / n)
    rings = [[A((math.sin(a) * rx / c, y - math.cos(a) * ry / c, z)) * k for a in g] for z, y, rx, ry in rows]
    clay.form(part, rings, [[tones[min(min(i, n - i), len(tones) - 1)] for i in range(n)]] * (len(rows) - 1), k=len(clay.forms))


def TombFalcon():
    """a falcon as high as a house, carved out of sandstone, on its plinth; 38 high, it looks to its front. All sizes here in studs, k makes units of them"""
    f = figure("TombFalcon", 4.0, 1.0)
    clay, k = f.clay, 1 / 4
    at = lambda *p: A(p, float) * k                                                                             # noqa: E731
    for z0, z1, x, y, tone in ((0, 3.9, 7.5, 9, RUST), (3.9, 5.8, 6.5, 8, SAND)):
        pillar(clay, "", ((z0, 1, x, y), (z1 - .5, 1, x, y), (z1, 1, x - .5, y - .5)), (tone,), k, n=4)
    pillar(clay, "", ((7.0, 1.2, 3.4, 3.8), (9.5, 1.0, 5.0, 5.8), (14, .5, 6.0, 6.6), (19, -.2, 6.4, 6.6), (23.5, -.5, 5.9, 5.6), (26.5, -.5, 4.9, 4.6), (29, -.5, 4.3, 4.0)), (SAND, SAND, STONE, STONE, STONE, STONE, STONE), k)
    # the breast: rows of broad shields, the lowest first
    for i, (z, n, long) in enumerate(((17.8, 4, 4.0), (21.0, 3, 4.2)), 1):
        for g in W.half(n, 30):
            a = math.radians(g)
            o = A((math.sin(a), -math.cos(a), 0))
            p, q = W.lay(clay, "", at(math.sin(a) * 6.2, -math.cos(a) * 6.2, z), at(math.sin(a) * 6.2, -math.cos(a) * 6.2, z - long), o)
            W.quill(clay, "", p, q, o, 1.72 * k, (BRASS, SAND) if i % 2 else (SAND, BRASS), .16, shape=(.80, 1, 1, .80, .16))
    for i, (z, n) in enumerate(((19.4, 3), (23.6, 2))):       # its back
        for g in W.half(n, 34):
            a = math.radians(g)
            o = A((math.sin(a), math.cos(a), 0))
            p, q = W.lay(clay, "", at(math.sin(a) * 6.0, .3 + math.cos(a) * 6.0, z), at(math.sin(a) * 6.0, .3 + math.cos(a) * 6.0, z - 5.2), o)
            W.quill(clay, "", p, q, o, 1.95 * k, (STONE, BRASS) if i % 2 else (STONE, SAND), .14, shape=(.80, 1, 1, .80, .16))
    for a, long in ((-26, 9.2), (26, 9.2), (0, 10.4)):                  # its tail stands on the plinth
        t = math.radians(a)
        p, q = at(1.6 * math.sin(t), 5.2, 14.5), at(long * .62 * math.sin(t), 5.6 + long * .46, 5.9)
        W.quill(clay, "", p, q, (math.sin(t) * .8, 1, .45), 2.1 * k, (STONE, BRASS), .20, shape=(.70, .95, 1, .95, .60))
    for s in (1, -1):
        # the folded wing: a shoulder, then three rows of long feathers, each a step over the one below
        for x, y0, step, z0, z1, wide, tones in ((6.3, -2.9, 2.75, 19.5, 6.6, 1.55, (BRASS, STONE)), (7.2, -3.3, 2.75, 22.5, 11.2, 1.55, (SAND, BRASS)), (8.1, -3.5, 2.75, 25.0, 16.2, 1.55, (VERD,))):
            for i in range(4):
                y = y0 + step * i
                W.quill(clay, "", at(s * (x - .5 - .12 * i * i * .5), y, z0 - .35 * i), at(s * (x - .10 * i * i), y + 1.0, z1 - .5 * i), (s, 0, 0), wide * k, tones, .17, roll=-6 * s, shape=(.90, 1, 1, .92, .30))
        clay.tube("", [at(s * 5.6, -4.4, 21.4), at(s * 6.7, -3.0, 24.4), at(s * 6.7, .6, 26.2), at(s * 6.0, 4.6, 25.2), at(s * 5.0, 6.6, 22.6)], [(.30, .22), (.50, .36), (.56, .40), (.46, .34), (.24, .18)], (s, 0, .3), STONE)
        clay.tube("", [at(s * 2.7, -2.6, 12.6), at(s * 2.9, -4.4, 9.6), at(s * 2.9, -5.2, 7.6)], [(.62, .66), (.60, .62), (.44, .46)], (0, -1, 0), SAND)
        c = at(s * 2.9, -5.6, 5.8)
        for a, q in ((-24, .95), (0, 1.05), (24, .95)):
            d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
            clay.tube("", [c + d * .02 + (0, 0, .40), c + d * .42 * q + (0, 0, .30), c + d * .78 * q + (0, 0, .20)], [(.24, .22), (.24, .22), (.19, .17)], (0, 0, 1), BRASS)
            clay.lock("", [c + d * .70 * q + (0, 0, .22), c + d * .94 * q + (0, 0, .22), c + d * 1.08 * q + (0, 0, .03)], (0, 0, 1), .15, .13, (PLUM,), slim=(1, .6))
    # the collar: a ring and a round of plates under it
    pillar(clay, "", ((25.2, -.5, 6.0, 5.8), (25.7, -.5, 6.3, 6.1), (27.4, -.5, 5.2, 5.0), (27.9, -.5, 4.6, 4.4)), (BRASS,), k)
    for i, g in enumerate(W.half(7, 31)):
        a = math.radians(g)
        o = A((math.sin(a), -math.cos(a), .45))
        W.quill(clay, "", at(math.sin(a) * 5.2, -.5 - math.cos(a) * 5.2, 25.5), at(math.sin(a) * 7.1, -.5 - math.cos(a) * 7.1, 22.4), o, 1.84 * k, ((VERD, SAND)[i % 2],), .15, .02 * (i % 2), shape=(.72, .84, .94, 1, .86))
    # the head: broad, a heavy brow, a deep hooked beak, eyes that the film lights
    h = K.Frame(clay, "", at(0, -.6, 31.4), k=1.96)
    K.skull(h, SAND, rows=[(.66, -.36, .44, .52, .50, .14), (.28, -.44, .52, .68, .62, .18), (-.16, -.44, .52, .70, .60, .18), (-.50, -.36, .44, .50, .44, .15), (-.70, -.24, .34, .32, .28, .10)])
    K.cheeks(h, SAND, rows=[(-.66, (.08, .36), -.36, .0, .06), (-.28, (.10, .62), -.50, .02, .11), (.14, (.10, .70), -.50, .04, .12), (.44, (.10, .56), -.38, .02, .10)])
    e = K.eye_frame(clay, "", h.at((.44, -.62, .02)), X.unit((.50, -.86, 0)), SAND)
    K.eye_blocks(e, SAND, SAND, PLUM, PLUM, slant=-13, s=1.75)
    del clay.all[-4:]                                                   # brow and floor: the film's light lies behind the window
    e.add(A((0, .02, 0)) * 1.75, A((.33, .05, .17)) * 1.75, (0, 0, 0), SAND, part="GlowEye", bev=0)
    e.add(A((0, -.055, -.02)) * 1.75, A((.032, .04, .14)) * 1.75, (0, 0, 0), PLUM, bev=0)
    K.brow(h, BRASS, ((.04, -.90, .30), (.32, -.94, .34), (.68, -.62, .44), (.92, -.12, .56)), .17, .11)
    W.bill(h, ((-.52, .00, .36, .31), (-.86, .02, .345, .28), (-1.16, -.04, .27, .21), (-1.36, -.22, .165, .135), (-1.38, -.52, .040, .040)), (BRASS, BRASS, BRASS, RUST), hole=(A((.29, -.82, .14)), PLUM))
    W.bill(h, ((-.40, -.38, .12, .26), (-.84, -.38, .10, .21), (-1.12, -.37, .035, .06)), (RUST, RUST))
    W.path(h, ((.44, -.66, -.30), (.50, -.60, -.46), (.60, -.44, -.70)), (.5, -.85, -.2), .10, .05, (PLUM, PLUM), slim=(1, .7))      # the dark mark of a falcon under its eye
    # its headdress: a cap, cloth in bands that falls over the shoulders and the back, a band with a stone
    K.skull(h, None, rows=[(.80, -.30, .62, .62, .46, .16), (.52, -.10, .74, .74, .56, .18), (.16, .10, .81, .80, .58, .18), (-.20, .30, .80, .76, .54, .16), (-.52, .36, .66, .60, .42, .12)])
    clay.forms[-1]["tones"] = [BRASS, VERD, BRASS, VERD]
    clay.tube("", [h.at((0, y, z)) for y, z in ((.62, .40), (.76, .10), (.82, -.20), (.80, -.52), (.74, -.84))], [(1.0, .16), (1.06, .20), (1.02, .20), (.92, .18), (.80, .14)], (0, 1, 0), [VERD, BRASS, VERD, BRASS])
    for s in (1, -1):
        line = [h.at((s * x, y, z)) for x, y, z in ((.60, .16, .44), (.74, .20, .16), (.80, .20, -.12), (.84, .16, -.40), (.86, .10, -.68), (.86, .04, -.94))]
        clay.tube("", line, [(1.02, .20), (1.08, .25), (1.06, .27), (1.0, .27), (.94, .25), (.86, .20)], (s, 0, 0), [BRASS, VERD, BRASS, VERD, BRASS])
    f.put("", *X.jewel(h.at((0, -.60, .56)), (0, -1, .35), .34, (52, 206, 194), "gold", 8, long=1.1))
    return done(f)


def register(ff):
    global FF
    FF = ff
    for fn in (PhoenixBird, PhoenixWings, PhoenixEye, RavensRaven, RavensThief, HomeBird, TombFalcon):
        FF.FIGURES[fn.__name__] = fn
