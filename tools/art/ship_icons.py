"""The pictures of the airship's second part (2026-12-26): the 14 treasures it finds, one from each kind of sky, the golden and the
rainbow crate, and the three upgrades of the ship. Built, lit and cut the way of tools/art/tree_icons.py, with its pieces.

    python -P tools/art/ship_icons.py [names...] [--draft]
Blender renders them into qa/tree/raw_ship, the cut goes to assets/ui (--draft: small and quick, into qa/tree/cut), and
qa/tree/ship_icons_sheet.png shows all of them big and at 48 pixels, as a phone has them.
then python tools/ui_upload.py <names>"""
import glob
import math
import os
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import tree_icons as T
from tree_icons import WHITE, bpy, block, disc, mix, pillow, plate, rounded
if bpy:
    from tree_icons import Matrix

T.RAW = os.path.join(T.ROOT, "qa", "tree", "raw_ship")          # its own folder: icon_crate_*.png would count as parts of icon_crate
BRASS = ((190, 96, 6), (255, 190, 50), (255, 240, 160))
GOLD = ((255, 146, 0), (255, 214, 50))
WOOD = ((150, 78, 30), (226, 142, 70))
DARK = ((30, 14, 34), (60, 34, 56))


# ---------------------------------------------------------------- pieces
def ring(r, wide=1.0, n=48):
    """a round outline"""
    return [(math.cos(2 * math.pi * k / n) * r * wide, math.sin(2 * math.pi * k / n) * r) for k in range(n)]


def points(n, r, inner, blunt=11, turns=2):
    """a star's outline"""
    pts = []
    for k in range(n):
        a = 90 + 360 / n * k
        for d, q in ((-blunt, r), (blunt, r), (180 / n, inner)):
            pts.append((q * math.cos(math.radians(a + d)), q * math.sin(math.radians(a + d))))
    return rounded(pts, turns)


def lens(long, wide):
    """a leaf's outline round its middle"""
    half = ((-.5, .06), (-.3, .36), (0, .5), (.28, .38), (.5, .05))
    return rounded([(u * long, -v * wide) for u, v in half] + [(u * long, v * wide) for u, v in reversed(half)], 2)


def named(o, part):
    o["part"] = part
    return o


def tube(line, r, colours, closed=False, part="", root=None, paint=None):
    """a round bar along a line; r: its half width, or a function of the way along it (0 to 1)"""
    c = bpy.data.curves.new("tube", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", 1, 5, True
    sp = c.splines.new("POLY")
    sp.points.add(len(line) - 1)
    for k, (p, q) in enumerate(zip(sp.points, line)):
        p.co, p.radius = (*q, 1), r(k / (len(line) - 1)) if callable(r) else r
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new("tube", c)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return T.finish(me, (0, 0, 0), (0, 0, 0), colours, 0, part, root, paint, smooth=True)


def bend(pts, turns=3):
    """an open line with its corners rounded"""
    for _ in range(turns):
        pts = [pts[0]] + [tuple(p[i] * a + q[i] * (1 - a) for i in range(3)) for p, q in zip(pts, pts[1:]) for a in (.75, .25)] + [pts[-1]]
    return pts


def ball(at, r, colours, wide=1.0, part="", root=None):
    return named(pillow(at, ring(r, wide), 2 * r, colours, soft=2, root=root), part)


def glint(x, y, z, r=.8, turn=35, colour=WHITE):
    """the light on a round thing"""
    pillow((x, y, z), ring(r, 1.6), .7, (colour, colour), turn)


def feathers(x, y, z, rows, s=1, foot=(196, 216, 255), tip=WHITE, deep=1.1, part="", root=None):
    """a wing's feathers (angle, length, width) from one root, the first in front; s: -1 for the left side"""
    half = ((0, .34), (.3, .47), (.62, .5), (.84, .42), (1, .16))
    for i, (ang, long, w) in enumerate(rows):
        pts = rounded([(u * long, -v * w) for u, v in half] + [(u * long, v * w) for u, v in reversed(half)], 2)
        plate((x, y + .55 * i, z), [(s * a, b) for a, b in pts][::s], deep, None, s * ang, .3, part, root, paint=lambda u, v: mix(foot, tip, abs(u) ** 1.4))


# ---------------------------------------------------------------- the treasures
def compass():
    tube([(1.35 * math.cos(a), 0, 6.6 + 1.35 * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(40))], .55, BRASS, True)
    block((0, 0, 5.2), (2.4, 2.4, 1.5), BRASS, bevel=.45)
    disc((0, 0, 0), 5.2, 2.6, BRASS, bevel=.9)
    disc((0, -1.25, 0), 4.0, .6, ((44, 12, 122), (112, 52, 214)), bevel=.15, part="dial")
    for k in range(4):
        a = math.pi / 2 * k
        disc((3.2 * math.cos(a), -1.7, 3.2 * math.sin(a)), .45, .4, ((178, 140, 255), (214, 190, 255)), bevel=.12, part="dial")
    root = Matrix.Rotation(math.radians(24), 4, "Y")
    star = [(0, 4.3), (-1.15, 1.15), (-3.0, 0), (-1.15, -1.15), (0, -4.3), (1.15, -1.15), (3.0, 0), (1.15, 1.15)]
    plate((0, -2.1, 0), star, 1.0, ((214, 226, 255), WHITE), 0, .2, "needle", root)
    plate((0, -2.4, 0), [(0, 4.3), (-1.15, 1.15), (-1.6, .1), (1.6, .1), (1.15, 1.15)], 1.0, ((255, 30, 70), (255, 96, 104)), 0, .2, "needle", root)
    disc((0, -3.0, 0), .75, .6, GOLD, bevel=.2, part="needle")


def pearl():
    ball((0, 0, 0), 4.4, ((26, 4, 74), (34, 12, 84), (108, 62, 196)))
    glint(-1.9, -3.7, 2.3, .75, 38, (232, 216, 255))
    tilt = Matrix.Rotation(math.radians(-24), 4, "Y") @ Matrix.Rotation(math.radians(32), 4, "X")
    for s in (0, 1):                                             # two arms that run out of it like a galaxy's
        arm = [((4.6 + 3.0 * t) * math.cos(a), (4.6 + 3.0 * t) * math.sin(a), 0) for t in (k / 48 for k in range(49)) for a in (math.pi * (s - .62 + 1.12 * t),)]
        tube(arm, lambda t: .35 + .95 * math.sin(math.pi * t ** .8) ** .8, ((255, 60, 130), (255, 150, 60), (255, 240, 150)), root=tilt)


def sandal():
    root = Matrix.Rotation(math.radians(24), 4, "Z")
    flat, across = root @ Matrix.Rotation(math.radians(-90), 4, "X"), root @ Matrix.Rotation(math.radians(90), 4, "Z")
    foot = rounded([(-5.2, -1.3), (-4.0, -2.8), (-1.4, -2.6), (1.2, -2.1), (3.6, -2.5), (4.6, -1.3), (4.6, 1.3), (3.6, 2.5), (1.2, 2.1), (-1.4, 2.6), (-4.0, 2.8), (-5.2, 1.3)])
    plate((0, 5.0, 0), foot, 1.9, ((178, 84, 6), (236, 146, 20)), 0, .5, root=flat)
    plate((0, 3.8, 0), [(x * .95, z * .93) for x, z in foot], 1.0, ((255, 180, 40), (255, 226, 120)), 0, .3, root=flat)

    def arch(x, wide, w, h):
        out = lambda a, b: [(a * math.cos(math.pi * k / 20), b * math.sin(math.pi * k / 20) - 4.0) for k in range(21)]
        plate((0, -x, 0), [(w, -4.9)] + out(w, h) + [(-w, -4.9), (1.1 - w, -4.9)] + out(w - 1.1, h - 1.1)[::-1] + [(w - 1.1, -4.9)], wide, GOLD, 0, .35, root=across)
    arch(-3.0, 2.3, 2.95, 3.4)
    block((4.0, 0, -1.7), (1.5, 3.2, 5.0), GOLD, bevel=.5, root=root)
    tube([(-3.0, 0, -1.3), (-1.4, 0, -.2), (-.3, 0, 1.0)], 1.0, GOLD, root=root)
    tube([(2.1 + 2.5 * math.cos(a), 2.4 * math.sin(a), .9 - .2 * math.cos(a)) for a in (2 * math.pi * k / 48 for k in range(48))], 1.1, GOLD, True, root=root)
    feathers(4.6, -2.6, -1.0, ((82, 7.6, 2.8), (56, 7.8, 2.8), (30, 6.8, 2.7), (4, 5.0, 2.4)), part="wing")
    block((4.6, -3.3, -1.0), (2.4, 1.5, 2.4), ((206, 222, 255), WHITE), (0, -40, 0), .7, "wing")


def laurel():
    leaf = ((106, 136, 0), (196, 206, 26), (255, 246, 130))
    for s in (-1, 1):
        at = lambda a, r=4.3: (s * r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
        tube([(x, .4, z) for x, z in (at(-90 + 128 * k / 24) for k in range(25))], .5, ((150, 92, 10), (222, 160, 40)))
        for k, a in enumerate((-68, -36, -4, 28)):               # a pair of leaves a step, and one on the tip
            for out, long in ((38, 3.5), (-42, 2.7)):
                x, z = at(a)
                t = math.radians(a + 90 - out)
                pillow((x + s * math.cos(t) * long * .46, -.5 if out > 0 else 0, z + math.sin(t) * long * .46), lens(long, 2.5), 1.9, leaf, math.degrees(math.atan2(math.sin(t), s * math.cos(t))))
        x, z = at(48)
        pillow((x, -.3, z), lens(3.4, 2.4), 1.9, leaf, 90 + s * 48)
    block((0, -.9, -4.4), (2.3, 1.9, 2.0), GOLD, bevel=.6, part="knot")


def crown():
    silver, star = ((74, 106, 214), (164, 194, 255), (246, 251, 255)), ((255, 176, 0), (255, 216, 30), (255, 252, 160))
    disc((0, 0, -4.2), 3.0, 2.6, silver, (90, 0, 0), .6, wide=1.8)
    plate((0, 1.6, 0), rounded([(-4.4, -3.4), (4.4, -3.4), (4.2, 2.6), (2.0, .8), (-2.0, .8), (-4.2, 2.6)], 1), 1.2, ((50, 70, 170), (84, 112, 214)), 0, .3)
    plate((0, -1.6, 0), rounded([(-4.9, -3.6), (4.9, -3.6), (6.5, 3.2), (5.3, 3.4), (2.6, .2), (.9, 5.2), (-.9, 5.2), (-2.6, .2), (-5.3, 3.4), (-6.5, 3.2)], 1), 1.8, silver, 0, .5)
    for x, z, r in ((-6.0, 4.0, 2.4), (6.0, 4.0, 2.4), (0, 6.2, 2.9)):
        named(pillow((x, -2.6, z), points(5, r, r * .58), 1.8, star, -x), "star")
    for x, r in ((0, 1.3), (3.3, .95), (-3.3, .95)):
        ball((x, -3.1 + .06 * x * x, -4.1), r, ((130, 30, 220), (196, 100, 255), (236, 190, 255)))


def harp():
    root, gold = Matrix.Rotation(math.radians(-14), 4, "Y"), ((255, 170, 10), (255, 206, 40), (255, 244, 150))
    bow = lambda a: (4.7 * math.cos(math.radians(a)), 0, 4.7 * math.sin(math.radians(a)))
    tube([bow(52 + 256 * k / 60) for k in range(61)], lambda t: .5 + 1.75 * math.sin(math.pi * t) ** .9, ((116, 78, 226), (190, 162, 255), (244, 236, 255)), root=root)
    for q in (-1.0, .75, 2.5):
        h = math.sqrt(4.7 ** 2 - q * q)
        tube([(q, 0, -h), (q, 0, h)], .4, gold, root=root)
    for a in (52, 308):
        ball(bow(a), 1.15, gold, root=root)


def hourglass():
    stone = ((184, 110, 52), (240, 192, 120), (255, 236, 186))
    for s in (-1, 1):
        block((0, 0, s * 5.4), (8.6, 5.6, 1.9), stone, bevel=.55)
        block((0, 0, s * 4.2), (6.8, 4.4, 1.0), stone, bevel=.3)
        disc((s * 3.45, 0, 0), .6, 8.0, stone, (90, 0, 0), .1)
        bulb = rounded([(-.7, 2.4), (-2.3, .9), (-2.7, -.6), (-2.2, -1.9), (2.2, -1.9), (2.7, -.6), (2.3, .9), (.7, 2.4)], 2)
        pillow((0, 0, s * 1.95), [(-s * -q, -s * z) for q, z in bulb][::-s], 4.4, ((44, 132, 246), (120, 200, 255), (214, 242, 255)))
    sand = ((255, 120, 0), (255, 206, 30), (255, 252, 170))
    pillow((0, -1.1, 1.55), rounded([(-.5, -1.4), (.5, -1.4), (1.9, .3), (1.9, 1.0), (-1.9, 1.0), (-1.9, .3)], 2), 3.0, sand)
    pillow((0, -1.1, -2.6), rounded([(-2.2, -1.3), (2.2, -1.3), (1.9, -.1), (.5, 1.5), (-.5, 1.5), (-1.9, -.1)], 2), 3.0, sand)
    block((0, -1.6, -.4), (.7, .7, 2.2), sand[1:], bevel=.2)


def scarab():
    shell, deep = ((0, 120, 140), (22, 206, 200), (170, 255, 236)), ((0, 74, 120), (0, 140, 170))
    for s in (-1, 1):
        feathers(s * 1.7, 1.2, -.6, ((30, 6.2, 3.0), (0, 6.2, 3.0), (-30, 5.2, 2.8)), s, (0, 96, 190), (130, 220, 255))
        tube(bend([(s * 1.8, -.3, 1.9), (s * 3.7, -.3, 2.8), (s * 3.6, -.3, 4.8), (s * 2.0, -.6, 5.2)]), .55, deep)
        pillow((s * 1.45, -.4, -2.5), ring(3.6, .5), 4.0, shell, s * 7)
    pillow((0, .3, -2.4), ring(3.7, .8), 3.4, deep)
    pillow((0, -.5, 1.1), ring(1.6, 1.75), 3.8, shell, soft=2.4)
    pillow((0, -.4, 2.8), ring(1.15, 1.35), 2.6, deep)
    named(pillow((0, -.8, 6.0), points(8, 3.3, 2.5, 9), 1.6, ((255, 96, 0), (255, 150, 0), (255, 190, 30))), "sun")
    named(pillow((0, -1.4, 6.0), ring(2.15), 2.6, ((255, 160, 0), (255, 216, 30), (255, 252, 170))), "sun")


def apple():
    pillow((0, 0, 0), rounded([(4.9, 1.0), (4.2, 3.2), (2.2, 4.1), (.5, 3.1), (-.5, 3.1), (-2.2, 4.1), (-4.2, 3.2), (-4.9, 1.0), (-4.5, -1.6), (-3.1, -4.0), (-1.4, -4.7), (0, -4.2), (1.4, -4.7), (3.1, -4.0), (4.5, -1.6)]),
           7.4, ((236, 112, 0), (255, 196, 10), (255, 248, 150)), soft=2.2)
    glint(-2.5, -3.0, 1.7, .85, 50)
    tube(bend([(0, -.4, 2.4), (-.1, -.6, 4.4), (-.9, -.6, 6.0)]), .62, ((96, 48, 16), (170, 100, 44)))
    named(pillow((3.0, -1.6, 5.2), lens(6.6, 3.7), 1.7, ((0, 136, 30), (54, 206, 40), (190, 255, 110)), 22), "leaf")


def acorn():
    pillow((0, 0, -1.2), rounded([(4.0, 1.6), (3.6, 3.2), (-3.6, 3.2), (-4.0, 1.6), (-3.5, -1.4), (-1.9, -3.6), (-.5, -5.0), (.5, -5.0), (1.9, -3.6), (3.5, -1.4)]), 7.4, ((150, 62, 14), (232, 134, 46), (255, 206, 120)), soft=2.2)
    cap = ((78, 38, 14), (140, 82, 38), (206, 144, 84))
    pillow((0, -.1, 3.0), rounded([(5.0, -.9), (4.9, .5), (3.2, 2.3), (0, 2.9), (-3.2, 2.3), (-4.9, .5), (-5.0, -.9), (-3.0, -1.4), (3.0, -1.4)]), 9.4, cap, soft=2.6)
    tube(bend([(0, 0, 5.2), (.1, 0, 6.6), (1.2, 0, 7.6)]), .8, cap)
    curl = [((.3 + 2.5 * t) * math.cos(a), -3.75, -1.7 + (.3 + 2.5 * t) * math.sin(a)) for t in (k / 60 for k in range(61)) for a in (math.radians(60 + 560 * t),)]
    tube(curl, lambda t: .58 - .16 * t ** 4, ((20, 214, 70), (130, 255, 90), (236, 255, 180)), part="curl")


def trident():
    root = Matrix.Rotation(math.radians(38), 4, "Y")
    coral, teal = ((214, 34, 66), (255, 96, 92), (255, 186, 160)), ((0, 92, 134), (0, 178, 184), (130, 246, 224))
    disc((0, 0, -4.6), 1.0, 9.4, teal, (90, 0, 0), .3, root=root)
    ball((0, 0, -9.4), 1.45, coral, root=root)
    tube(bend([(-3.3, 0, 4.4), (-3.3, 0, 1.4), (-2.4, 0, .3), (0, 0, 0), (2.4, 0, .3), (3.3, 0, 1.4), (3.3, 0, 4.4)]), .95, coral, root=root)
    tube([(0, 0, 0), (0, 0, 5.4)], .95, coral, root=root)
    for x, z, k in ((-3.3, 4.7, 1), (0, 5.9, 1.15), (3.3, 4.7, 1)):
        plate((x, 0, z), [(q * k, w * k) for q, w in rounded([(-1.65, -.9), (0, -.4), (1.65, -.9), (.5, 2.4), (-.5, 2.4)], 1)], 2.0, coral, 0, .4, root=root)
    block((0, 0, -1.1), (2.9, 2.9, 1.3), teal, bevel=.4, root=root)
    ball((0, -1.1, .3), 1.2, ((190, 214, 255), (240, 248, 255), WHITE), root=root)


def shell():
    inner, outer = ((255, 84, 150), (255, 164, 204), (255, 232, 242)), ((190, 14, 92), (255, 78, 148), (255, 160, 200))
    rib = lambda long, w: rounded([(u * long, -v * w) for u, v in ((-.5, .2), (0, .37), (.3, .5), (.5, .34))] + [(u * long, v * w) for u, v in ((.5, .34), (.3, .5), (0, .37), (-.5, .2))], 2)
    for a, long in [(90 + s * q, long) for q, long in ((60, 6.7), (40, 7.9), (20, 8.7)) for s in (-1, 1)] + [(90, 9.0)]:      # the upper half, wide open
        t = math.radians(a)
        pillow((math.cos(t) * long / 2, 2 + abs(math.cos(t)) * .9, -2 + math.sin(t) * long / 2), rib(long, 3.2), 2.2, inner if a in (90, 50, 130) else ((255, 52, 130), (255, 126, 180), (255, 196, 220)), a)
    pillow((0, -.6, -2.2), ring(1.8, 3.8), 4.4, ((255, 150, 192), (255, 214, 230)), soft=2.6)                                  # the lower half: its lip and its ribs
    for q in (72, 50, 26, 0):
        for s in (-1, 1) if q else (1,):
            t = math.radians(270 + s * q)
            long = 1 / math.hypot(math.cos(t) / 7.4, math.sin(t) / 3.3)
            pillow((math.cos(t) * long * .55, -2.2 + .1 * abs(q) / 7, -2.7 + math.sin(t) * long * .55), rib(long * .95, 2.9), 3.0, outer, 270 + s * q)
    ball((0, -3.4, -1.3), 1.9, ((120, 150, 240), (206, 220, 255), WHITE), part="pearl")


def flame(x, y, z, high, w, lean, colours, part=""):
    plate((x, y, z), rounded([(-.5 * w, .1 * high), (-.2 * w, 0), (.2 * w, 0), (.5 * w, .1 * high), (.52 * w, .36 * high), (.24 * w + .5 * lean, .68 * high), (lean + .08, high), (lean - .08, high), (-.18 * w + .3 * lean, .72 * high), (-.52 * w, .4 * high)], 2), 1.5, colours, 0, .45, part)


def egg():
    pillow((0, 0, .8), [(3.9 * math.cos(t) * (1 - .17 * math.sin(t)), 5.3 * math.sin(t)) for t in (2 * math.pi * k / 56 for k in range(56))], 7.4, ((190, 10, 10), (250, 74, 14), (255, 176, 70)), soft=2.1)
    for x, z, r in ((-1.2, 3.1, .85), (1.5, 2.2, .7), (.1, 1.0, .6), (-2.3, 1.1, .6)):
        pillow((x, -3.0 + .16 * abs(x) + .1 * abs(z), z), ring(r, .8), 1.4, ((255, 180, 60), (255, 224, 120)))
    red, gold = ((226, 26, 0), (255, 92, 0), (255, 150, 30)), ((255, 128, 0), (255, 196, 10), (255, 248, 140))
    for x, high, lean in ((-4.6, 6.2, -.7), (4.6, 6.2, .7), (-3.0, 4.4, -.3), (3.0, 4.4, .3)):
        flame(x, 1.5, -5.4, high, 3.7, lean, red)
    pillow((0, -1.2, -4.0), ring(2.1, 2.5), 5.0, red)
    for x, y, high, lean in ((-4.0, -3.2, 3.7, -.7), (4.0, -3.2, 3.7, .7), (-2.0, -3.8, 4.6, -.4), (2.0, -3.8, 4.6, .4), (0, -4.4, 3.7, .3)):
        flame(x, y, -5.7, high, 2.6, lean, gold, "flame")


def feather():
    root = Matrix.Rotation(math.radians(-52), 4, "Y")
    curve = lambda x: .055 * (x - 5) ** 2 * (1 if x > 5 else .6)
    vane = [(0, -.3), (.4, -2.0), (1.9, -3.0), (2.7, -2.0), (3.4, -3.4), (5.4, -3.5), (6.3, -2.1), (7.1, -3.2), (9.0, -2.5), (10.8, -1.2), (12.2, .2),
            (10.4, 2.0), (8.2, 3.0), (6.0, 3.3), (5.3, 2.0), (4.6, 3.3), (2.6, 3.0), (.8, 2.0), (0, .3)]
    plate((0, 0, 0), [(x, z + curve(x)) for x, z in rounded(vane, 2)], 1.7, None, 0, .5, root=root, paint=lambda u, v: mix((255, 70, 156), (255, 226, 90), u ** 1.25))
    tube([(x, -.95, curve(x)) for x in (-3.2 + 12.2 * k / 30 for k in range(31))], lambda t: .55 - .22 * t, ((255, 214, 226), WHITE), root=root)


# ---------------------------------------------------------------- the better crates
def crate_gold():
    T.crate(((240, 124, 0), (255, 204, 36)), ((200, 84, 0), (246, 150, 10)), ((255, 190, 30), (255, 250, 170)), ((206, 222, 255), WHITE))
    named(pillow((6.0, -7.5, 7.6), points(4, 2.4, .9, 7, 1), 1.0, (WHITE, WHITE)), "light")          # the light on its corner


def crate_rainbow():
    rows = ((255, 60, 84), (255, 146, 20), (255, 218, 30), (60, 206, 70), (40, 150, 255), (150, 84, 255))
    tone = lambda c: (mix(c, (0, 0, 40), .16), mix(c, WHITE, .22))
    T.crate(tone(rows[0]), ((96, 40, 190), (150, 96, 246)), ((206, 222, 255), WHITE), ((206, 222, 255), WHITE), [tone(rows[k]) for k in (4, 3, 2)])
    root = Matrix.Rotation(math.radians(-24), 4, "Z")
    for k, c in enumerate(rows):                                 # the boards of its lid, over the straps
        block((-4.25 + 1.7 * k, 0, 3.5), (1.75, 10.7, 2.2), tone(c), bevel=.35, part="lid", root=root)
    for part, r in (("lid", 2.9), ("star", 3.0)):                # it stands before the lid's edge too, so that one is not drawn across it
        named(pillow((0, -1.0, 7.4), points(5, r, r * .58), 2.2, ((255, 170, 0), (255, 216, 30), (255, 252, 160))), part)


# ---------------------------------------------------------------- the ship's upgrades
def sails():
    disc((0, .4, -.6), .95, 12.0, WOOD, (90, 0, 0), .3)
    ball((0, .4, 5.8), 1.35, ((255, 146, 0), (255, 206, 40), (255, 246, 150)))
    plate((0, .2, 0), rounded([(-5.4, -4.6), (-3.9, -7.9), (3.9, -7.9), (5.4, -4.6)], 1), 3.4, WOOD, 0, .5)              # a bit of the boat under it
    block((0, 0, -4.7), (11.6, 3.8, 1.2), GOLD, bevel=.4)
    for s in (-1, 1):
        for i, (ang, long, w) in enumerate(((66, 7.8, 3.3), (42, 9.0, 3.5), (17, 8.8, 3.4), (-8, 7.0, 3.0))):
            half = ((0, .34), (.3, .47), (.62, .5), (.84, .42), (1, .16))
            pts = rounded([(u * long, -v * w) for u, v in half] + [(u * long, v * w) for u, v in reversed(half)], 2)
            plate((s * .9, -1.6 + .55 * i, -.9), [(s * a, b) for a, b in pts][::s], 1.1, None, s * ang, .3, paint=lambda u, v: mix(WHITE, (40, 160, 255), (abs(u) - .6) * 2.5))
    block((0, -3.0, -1.0), (2.8, 1.6, 3.2), GOLD, bevel=.6, part="clasp")


def cargo():
    blue = ((0, 110, 236), (74, 186, 255))
    for x, y, z, size, high, turn in ((-1.6, 1.0, -2.6, 7.4, 5.0, -24), (-2.0, 1.2, 3.0, 5.8, 4.2, -14)):
        root = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        for k in (-1, 1):
            block((0, 0, k * high * .24 - .3), (size, size, high * .47), ((176, 94, 34), (240, 160, 84)), bevel=.35, root=root)
        block((0, 0, high / 2 - .1), (size + .9, size + .9, 1.3), ((196, 112, 44), (250, 180, 100)), bevel=.4, root=root)
        block((0, 0, .15), (size * .24, size + 1.3, high + 1.0), blue, bevel=.35, root=root)
    cloth = ((168, 92, 40), (232, 176, 100), (255, 236, 186))
    x, y, z = 4.3, -6.0, -2.0
    for dx, dz, turn in ((-1.2, 3.5, 24), (1.2, 3.4, -20), (0, 4.0, 4)):
        for r, d, tone in ((1.6, .8, ((226, 120, 0), (255, 190, 30))), (1.1, 1.0, ((255, 190, 20), (255, 240, 120)))):
            disc((x + dx, y - .9 * (dx == 0), z + dz), r, d, tone, (0, turn, 0), .15, part="sack")
    named(pillow((x, y, z), rounded([(3.3, -1.9), (3.4, .3), (2.2, 2.3), (-2.2, 2.3), (-3.4, .3), (-3.3, -1.9), (-2.0, -3.1), (2.0, -3.1)]), 5.6, cloth), "sack")
    tube([(x + 2.3 * math.cos(a), y + 2.0 * math.sin(a), z + 2.4) for a in (2 * math.pi * k / 40 for k in range(40))], .65, cloth, True, "sack")
    disc((x, y - 2.8, z - .5), 1.5, .7, GOLD, bevel=.2, part="sack")


def cabin():
    disc((0, 1.0, 0), 4.6, .8, ((14, 40, 130), (50, 110, 220)), bevel=.1)
    frame = ((0, 92, 220), (40, 156, 255), (150, 218, 255))
    tube([(5.0 * math.cos(a), 0, 5.0 * math.sin(a)) for a in (2 * math.pi * k / 72 for k in range(72))], 1.35, frame, True)
    for k in range(6):
        a = math.radians(60 * k + 30)
        disc((5.0 * math.cos(a), -1.3, 5.0 * math.sin(a)), .72, .7, GOLD, bevel=.2)
    fur, cream = ((236, 84, 0), (255, 146, 24), (255, 206, 100)), ((255, 226, 190), (255, 250, 236))
    for s in (-1, 1):
        named(plate((s * 2.05, -1.0, 2.35), rounded([(-1.25, -1.2), (1.25, -1.2), (s * .55 + .3, 1.9), (s * .55 - .3, 1.9)], 1), 1.5, fur, 0, .4), "face")
        named(plate((s * 2.1, -1.7, 2.1), rounded([(-.6, -.8), (.6, -.8), (s * .3 + .1, 1.1), (s * .3 - .1, 1.1)], 1), .6, ((255, 120, 130), (255, 170, 170)), 0, .15), "face")
    named(pillow((0, -.6, -.4), ring(3.0, 1.2), 4.4, fur, soft=2.4), "face")
    for s in (-1, 1):
        named(pillow((s * .85, -2.5, -1.45), ring(1.0, 1.15), 1.6, cream), "face")
        disc((s * 1.55, -2.75, .35), .78, .4, DARK, bevel=.12, wide=.78, part="face")
        disc((s * 1.55 - .18, -3.0, .68), .28, .2, (WHITE, WHITE), bevel=.04, part="face")
        named(pillow((s * 1.95, -2.2, -4.1), ring(1.05, 1.15), 2.2, fur, soft=2.4), "paw")
    named(pillow((0, -3.3, -.85), ring(.42, 1.4), .6, DARK), "face")


T.BUILD.clear()
T.BUILD.update({"icon_tre_" + f.__name__: f for f in (compass, pearl, sandal, laurel, crown, harp, hourglass, scarab, apple, acorn, trident, shell, egg, feather)})
T.BUILD.update({"icon_crate_gold": crate_gold, "icon_crate_rainbow": crate_rainbow, "icon_ship_sails": sails, "icon_ship_cargo": cargo, "icon_ship_cabin": cabin})
T.VIEW.update({"icon_crate_gold": 26, "icon_crate_rainbow": 26, "icon_tre_sandal": 20, "icon_tre_crown": 14, "icon_tre_hourglass": 10, "icon_ship_cargo": 22})
T.AIR.update({"icon_ship_sails": (2.6, (.8, .9, 1, 1), .8)})


def sheet(folder, names):
    """all of them on the blue of a panel, big and at 48 pixels"""
    from PIL import Image
    pic = Image.new("RGB", (5 * 264, 4 * 264 + 2 * 64), (70, 130, 210))
    for i, n in enumerate(names):
        im = Image.open(os.path.join(folder, n + ".png"))
        pic.paste(im, (i % 5 * 264 + 4, i // 5 * 264 + 4), im)
        im = im.resize((48, 48), Image.LANCZOS)
        pic.paste(im, (i % 10 * 64 + 8, 4 * 264 + i // 10 * 64 + 8), im)
    pic.save(os.path.join(T.ROOT, "qa", "tree", "ship_icons_sheet.png"))


if __name__ == "__main__":
    names = [n for n in sys.argv if n in T.BUILD] or list(T.BUILD)
    if bpy:
        T.render(names)
    else:
        draft = ["--draft"] * ("--draft" in sys.argv)
        for n in names:                                          # a part that has gone would still draw its edge
            for f in glob.glob(os.path.join(T.RAW, n + "*.png")):
                os.remove(f)
        r = subprocess.run([T.BLENDER, "-b", "--factory-startup", "-t", "4", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--", *names, *draft], capture_output=True, text=True)
        if r.returncode:
            sys.exit((r.stdout + r.stderr)[-3000:])
        out = os.path.join(T.ROOT, "qa", "tree", "cut") if draft else os.path.join(T.ROOT, "assets", "ui")
        os.makedirs(out, exist_ok=True)
        for n in names:
            T.cut(n).save(os.path.join(out, n + ".png"))
            print("wrote", os.path.join(out, n + ".png"))
        if all(os.path.exists(os.path.join(out, n + ".png")) for n in T.BUILD):
            sheet(out, list(T.BUILD))
