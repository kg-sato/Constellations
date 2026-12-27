"""AuroraWyrm (Secret): the northern lights, asleep for an age in a dragon of clear ice. Its shell is open between the ribs, and there the aurora burns:
green at the throat, turquoise, blue, violet, rose at the tip of its tail. Antlers like frozen lightning, curtains of light for wings and mane.
MOVE: 0 to .5 s it draws its coils together and lowers its head; .5 to 1.9 s it climbs in one full turn of a spiral to one and a half times its height (Body,
Chest and Neck turn after each other, the veils WingL and WingR stream out flat); 1.9 to 2.5 s it glides back into its coil, head last.
EFFECT: from .5 s the aurora fills the sky over it: three tall curtains of light (110, 255, 160 to 90, 220, 255 to 255, 96, 214) unroll from Crown, WingTipL and
WingTipR, wave slowly and fade upward after 4 s; the light in its body runs in one wave from TailTip to the head; square stars in the same colours rise."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, window
from beasts import _gear as G, _hair as H, _head, _ice as I, _insect

GLASS, PALE, WHITE = (150, 214, 238), (212, 242, 252), (252, 255, 255)
SEA, DEEP, NIGHT = (54, 134, 178), (26, 70, 122), (16, 30, 70)
GREEN, TEAL, SKY, VIOLET, ROSE = (110, 255, 150), (60, 244, 226), (76, 164, 255), (156, 96, 255), (255, 92, 212)
LIGHT = GREEN
SHELL = [(0, NIGHT), (.22, DEEP), (.44, SEA), (.64, GLASS), (.82, PALE), (1, WHITE)]
ICE = [(0, DEEP), (.30, SEA), (.58, GLASS), (.80, PALE), (1, WHITE)]
AURORA = [(0, GREEN), (.28, TEAL), (.52, SKY), (.76, VIOLET), (1, ROSE)]
SILVER = [(0, (84, 112, 150)), (.5, (166, 196, 220)), (1, (244, 252, 255))]


def ice(c, n):
    """clear ice: every facet its own step, frost on top, deep water below"""
    return F.ramp(SHELL, np.clip(.50 + .46 * n[:, 2] + .44 * (I.chance(n) - .5), 0, 1))


def veil(base, rise, folds, deep, tone, rows=4, thick=.06):
    """a curtain of light: base = its upper or lower edge (places), rise = where each column runs to; its folds stand out by `deep`.
    tone = fn(share along, share across) -> 0 green ... 1 rose"""
    b, r = np.array(base, float), np.array(rise, float)
    side = np.cross(np.gradient(b, axis=0), r)
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    m = len(b)
    wave = np.sin(np.arange(m) * folds)[:, None] * deep
    grid = np.array([b + r * v + side * wave * (.25 + .9 * v) for v in np.linspace(0, 1, rows + 1)])
    shape = _insect.sheet(grid, thick)
    flat = grid.reshape(-1, 3)
    s = F.bare([shape])

    def colour(c, n):
        k = [int(np.argmin(np.linalg.norm(flat - q, axis=1))) for q in c]
        return F.ramp(AURORA, np.clip([tone((i % m) / (m - 1), (i // m) / rows) for i in k], 0, 1))
    return s.paint(colour)


def ribs(b, part, line, w, a, z):
    """the shell: one ring of cut ice after the other, each a little open towards the next; blades on every second one"""
    for i in range(a, z):
        p, d, side = F.along(line, i)
        q = np.linalg.norm(line[min(i + 1, len(line) - 1)] - line[i])
        up = np.cross(side, d)
        ring = F.bare([loft([p - d * q * .34, p - d * q * .02, p + d * q * .36], [(w[i] * .90, w[i] * .88), (w[i] * 1.10, w[i] * 1.08), (w[i] * .76, w[i] * .74)], 8, up)])
        b.put(part, ring.paint(ice))
        if i % 2 == 0:
            k = (1.0, .66)[i // 2 % 2] * (.40 + .75 * w[i])
            b.put(part, G.fin(p + up * w[i] * .95, up + d * -.50, d, k * 1.5, k * .46, ICE, "plate", thick=.34), studs=False)


def build():
    b = F.Beast("AuroraWyrm", "Secret", 8.0, 13.0)
    line = curve([(4.05, -1.75, 2.05), (4.25, -.55, .95), (3.55, 1.25, .60), (1.75, 2.75, .66), (-.65, 3.05, .74), (-2.75, 1.80, .82), (-3.15, -.45, 1.02), (-1.95, -2.35, 1.55), (.35, -2.55, 2.35), (1.95, -1.20, 3.35),
                  (1.70, .70, 4.40), (.10, 1.45, 5.40), (-1.05, .75, 6.45), (-.85, -.35, 7.55), (-.15, -.95, 8.60), (.0, -1.55, 9.35)], 60)
    w = np.interp(np.arange(61), [0, 8, 20, 30, 40, 50, 60], [.12, .36, .68, .90, .90, .74, .62])
    # name, parent, motion, first and last ring, the light inside
    pieces = (("Tail2", "Tail", "swish", 0, 9, ROSE), ("Tail", "Body", "swish", 9, 19, VIOLET), ("Body", None, "breathe", 19, 32, SKY), ("Chest", "Body", "swim", 32, 44, TEAL), ("Neck", "Chest", "nod", 44, 60, GREEN))
    b.part("Body", None, "part", "breathe", tuple(line[25]))
    for name, parent, motion, a, z, light in (pieces[1], pieces[0], pieces[2], pieces[3], pieces[4]):
        if parent:
            b.part(name, parent, "part", motion, tuple(line[z if name.startswith("Tail") else a]))
        b.part(name + "Glow", name, "glow", glow=light)
        b.solid(name + "Glow", [loft(line[a:z + 1:2] if (z - a) % 2 == 0 else np.vstack([line[a:z:2], line[z:z + 1]]), [q * .80 for q in (w[a:z + 1:2] if (z - a) % 2 == 0 else np.r_[w[a:z:2], w[z]])], 7, (0, 0, 1) if name != "Neck" else (0, 1, .2))], light)
        ribs(b, name, line, w, max(a, 1), z)
    b.put("Tail2", *[G.fin(line[1], np.array((.35 * math.cos(a), -.55, 1.0 + .35 * math.sin(a))), (math.sin(a), .2, -math.cos(a)), 1.25, .26, ICE, "plate", thick=.4) for a in (0, 2.1, 4.2)], studs=False)

    # ---- the mane: a curtain of light from the crown down the neck and chest
    for name, a, z, high, lo, hi in (("Mane", 46, 60, 1.65, .0, .62), ("Mane2", 33, 45, 1.35, .22, .85)):
        b.part(name, "Neck" if name == "Mane" else "Chest", "face", "sway", tuple(line[a]))
        base, rise = [], []
        for i in range(a, z):
            p, d, side = F.along(line, i)
            up = np.cross(side, d)
            base.append(p + up * w[i] * .70)
            u = (i - a) / (z - 1 - a)
            rise.append((up * 1.0 - d * .75 + (0, 0, .25)) * high * (.55 + .9 * math.sin(math.pi * min(1, .12 + .9 * u))) * (1.0 if i % 2 else .74))
        b.put(name, veil(base, rise, 1.55, .20, lambda u, v, lo=lo, hi=hi: lo + (hi - lo) * v + .12 * (1 - u)), studs=False)

    # ---- head: long, noble, carved
    f = _head.Face(b, (0, -2.05, 9.78), 1.90, LIGHT, 14, parent="Neck", gape=20)
    brow = hull([(.07, -.66, .46), (.14, -1.02, .42), (.60, -.60, .62), (.84, .06, .84), (.66, -.38, .42), (.12, -.88, .28), (.38, -.06, .66)])
    cheek = hull([(.40, -.80, .0), (.70, -.30, .12), (.96, .34, .02), (.62, -.24, -.38), (.36, -.45, -.12)])
    snout = hull([(.08, -1.56, .30), (.25, -1.56, .24), (.10, -1.86, .30), (.26, -1.78, .20), (.12, -1.94, .08), (.27, -1.84, .02)])
    head = f.skull([hull([(.36, .50, .48), (.42, -.36, .56), (.60, .02, .22), (.58, -.46, .04), (.42, .42, -.28), (.42, -.55, -.20)], True),
                    hull([(.24, -.40, .48), (.15, -1.52, .28), (.24, -1.80, .16), (.28, -1.72, -.04), (.25, -1.68, -.15), (.16, -1.88, -.06), (.42, -.5, -.18)], True), *both(brow, cheek, snout)], 520, ice, (60, 24, 96), .042)
    f.eyes(head, (.40, -.74, .24), (-.48, .85, -.18), [(-.34, -.12), (-.21, .14), (.34, .30), (.42, .02), (.05, -.22)], [(-.25, -.08), (-.14, .05), (.27, .19), (.30, .04), (.02, -.13)], NIGHT, DEEP)
    for pts, wide in (([(-.42, .08), (-.10, -.04), (.14, .06), (.44, -.02)], (.02, .09, .08, .02)), ([(-.20, -.12), (.06, -.20), (.36, -.18)], (.02, .07, .02))):      # light runs through its cheeks
        b.put("HeadGlow", head.inlay(F.stroke(f.at((.62, -.2, .0)), (-.95, .3, 0), pts, wide, deep=.7), LIGHT, .03), studs=False)
    b.put("Head", head)
    # slates of ice over the back of the skull, and a crest of three blades that leads into the mane
    b.put("Head", G.scales(head, [[f.at((-.34, .52, z)), f.at((.34, .52, z))] for z in (-.12, .10, .32)], (0, .45, -1), .56, 3, ICE, wide=.66, lift=16),
          *[G.fin(f.at((0, y, z)), F.turn((14, 0, 0)) @ np.array((0, .85, up)), (0, 0, -1), long, .30, ICE, "plate", thick=.34) for y, z, up, long in ((.02, .56, .95, 1.05), (.30, .50, .62, 1.30), (.50, .30, .22, 1.0))], studs=False)
    b.solid("HeadFace", f.h(*both(horn([(.22, -1.66, -.08), (.24, -1.74, -.36), (.22, -1.66, -.60)], .085, 5, 4, up=(0, 1, 0), full=.5)), *_head.row((.27, -1.42, -.12), (.42, -.64, -.14), 6, .058, .21), *_head.row((.07, -1.82, -.06), (.14, -1.80, -.06), 2, .045, .15)), WHITE)
    f.jaw([hull([(.38, -.16, -.17), (.34, -.28, -.48), (.19, -1.60, -.22), (.17, -1.68, -.34), (.12, -1.46, -.52), (.42, -.55, -.24)], True)], 170, ice, (60, 24, 96))
    b.solid("JawFace", f.j(*both(horn([(.13, -1.56, -.24), (.14, -1.61, -.04), (.13, -1.55, .16)], .07, 5, 4, up=(0, 1, 0), full=.5)), *_head.row((.18, -1.34, -.22), (.34, -.62, -.22), 5, .052, -.17)), WHITE)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", f.j(loft([(0, -.22, -.12), (0, -.76, -.11), (0, -1.22, -.16), (0, -1.44, -.21)], [(.22, .09), (.19, .08), (.11, .05), (.04, .02)], 6)), LIGHT)
    # antlers like frozen lightning, their tips alight; a brow plate; ribs of a frill at the cheeks
    ant = [f.at(q) for q in ((.34, .06, .52), (.80, .42, 1.02), (1.02, .36, 1.62), (1.50, .74, 2.12), (1.62, .52, 2.86))]
    antler = G.antler(ant, .25, ICE, tines=((.22, 58, .42), (.40, -52, .50), (.60, 54, .40), (.78, -46, .28)), burr=SEA)
    b.put("Head", antler, H.mirror(antler), G.place(G.brow(.98, SILVER, ICE, light=LIGHT, bend=.5), f.at((0, -.66, .58)), F.turn((14, 0, 0)) @ np.array((0, -1, .55))), studs=False)
    b.solid("HeadGlow", [F.gem(np.array(ant[-1]) * (s, 1, 1) + (0, 0, .10), (0, -1, 0), 4, .34, .10, .10) for s in (1, -1)], LIGHT)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((.18, .10, 1.10), (.12, -.14, .90), (.0, -.34, .66))):
            b.put("Head", G.fin(f.at((.60 * s, y, z)), (s * (.80 - .10 * i), .85, .20 - .42 * i), (0, .3, -1), long * 1.3, .22, ICE, "plate", thick=.3), studs=False)
    beard, _, _ = H.tail([f.j((np.array([q], float), []))[0][0][0] for q in ((0, -1.10, -.34), (0, -1.16, -.62), (0, -1.02, -1.10), (0, -.66, -1.62))], .34, ICE, "brush", rows=(), count=6, seed=3)
    b.put("Jaw", beard, studs=False)
    # whiskers: two long ribbons of light
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Whisker" + tag, "Head", "face", "wave", tuple(f.at((.24 * s, -1.66, .12))))
        path = [f.at((x * s, y, z)) for x, y, z in ((.24, -1.66, .12), (.78, -2.05, .22), (1.25, -1.70, -.25), (1.50, -.85, -.60), (2.05, -.10, -.35))]
        b.put("Whisker" + tag, H.streamer(path, .13, AURORA), studs=False)

    # ---- wings: a bow of ice, and from it the aurora hangs in folds
    for s, tag in ((1, "L"), (-1, "R")):
        for name, i, bow, long, lo, hi, amount in (("Wing", 43, ((.0, .0, .0), (1.15, .50, 1.75), (3.00, .95, 2.90), (5.05, .80, 2.75), (6.70, .10, 1.55)), 4.3, .05, 1.0, 15), ("Fin", 34, ((.0, .0, .0), (1.05, .45, .80), (2.30, .70, 1.05), (3.45, .40, .40)), 2.3, .30, 1.0, 9)):
            p = line[i]
            root = np.array((p[0] + s * w[i] * .55, p[1], p[2] + .25))
            c = curve([root + np.array(q) * (s, 1, 1) for q in bow], 2 * (amount - 1))
            b.part(name + tag, "Chest", "part", "flap", tuple(root))
            b.part(name + tag + "Veil", name + tag, "face")
            b.part(name + tag + "Glow", name + tag, "glow", glow=ROSE if name == "Wing" else VIOLET)
            r0 = .30 if name == "Wing" else .22
            bone = F.bare([loft(c[::2], np.linspace(r0, .07, amount), 6, (0, 1, 0))]).paint(ice)
            b.put(name + tag, bone, studs=False)
            for k in (.30, .56, .80):                       # thorns of ice where the bow has its joints
                j = int(k * 2 * (amount - 1))
                b.put(name + tag, G.fin(c[j], (s * .35, .15, 1), (s, 0, -.3), (1.05 - .5 * k) * (1 if name == "Wing" else .7), .17, ICE, "blade", thick=.7), studs=False)
            u = np.linspace(0, 1, amount)
            fall = np.c_[s * .50 * u, .35 + .75 * u, -long * (.50 + .55 * np.sin(math.pi * (.22 + .70 * u))) * np.where(np.arange(amount) % 2, 1.0, .80)]
            b.put(name + tag + "Veil", veil(c[::2] - (0, 0, .05), fall, 1.7, .22, lambda a, v, lo=lo, hi=hi: lo + (hi - lo) * (1 - v) * .85 + .18 * a, 5), studs=False)
            for j in range(1, amount, 4):                   # stars at the hem
                b.solid(name + tag + "Glow", [F.gem(c[2 * j] + fall[j] * 1.03, (0, -1, 0), 4, .24, .07, .06)], (255, 255, 255))
            b.spot(name + "Tip" + tag, c[-1], name + tag)

    # ---- splinters and stars that follow it round
    b.part("Stars", "Body", "part", "orbit", (0, 0, 5.2))
    b.part("StarsGlow", "Stars", "glow", glow=TEAL)
    for i in range(9):
        a, r, z = 2 * math.pi * i / 9, 3.4 + .5 * math.sin(3.1 * i), 5.4 + 2.2 * math.sin(2.3 * i)
        p = np.array((math.sin(a) * r, -math.cos(a) * r, z))
        if i % 3 == 0:
            b.put("Stars", F.bare([I.shard(p - (0, 0, .42), p + (.10, .06, .46), .17)]).paint(ice), studs=False)
        else:
            b.solid("StarsGlow", [F.gem(p, (math.sin(a), -math.cos(a), 0), 4, .30 if i % 2 else .20, .08, .07)], TEAL)
    b.spot("Mouth", f.at((0, -1.7, -.4)), "Jaw")
    b.spot("Crown", f.at((0, .5, 2.2)), "Head")
    b.spot("Body", line[26], "Body")
    b.spot("TailTip", line[0], "Tail2")
    return b
