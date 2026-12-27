"""PiscesTwins (Divine): two dragon fish that swim round each other for ever, one of sea and one of dawn, bound at the neck by a cord of light with the star of
Pisces in its knot. The green one wears swept horns, the rose one branches of coral.

MOVE: both dive in towards the knot (0.0 to 0.4 s), then change places in one half turn round it, the green one over, the rose one under (0.4 to 1.2 s), snap at
each other in passing (0.8 s) and fan their fins wide (1.2 to 2.0 s).
EFFECT: the turn draws a ring of water, half teal (120, 230, 220), half rose (255, 170, 190), 9 studs wide, with stars of warm light (255, 226, 130) thrown out of it
from Knot; at 0.8 s Knot flashes; TailA and TailB leave ribbons of bubbles, blocky, of three sizes."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _face as H  # noqa: E402
import _fins as N  # noqa: E402
import _gear as G  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import both, curve, gem, hull, loft, mix, move, window  # noqa: E402

LIGHT = (255, 222, 104)
SEA = dict(top=(16, 132, 158), main=(48, 204, 192), pale=(206, 255, 238), deep=(8, 62, 104), belly=(236, 255, 246), belly2=(150, 214, 220), lid=(16, 110, 140))
DAWN = dict(top=(206, 44, 104), main=(255, 122, 150), pale=(255, 222, 214), deep=(116, 18, 78), belly=(255, 246, 236), belly2=(244, 180, 188), lid=(180, 40, 96))
GOLD = [(0, (176, 96, 34)), (.5, (252, 184, 62)), (1, (255, 238, 164))]
METAL = Z.tone((176, 96, 34), (255, 238, 164), .42, .60)
MAW = (140, 34, 70)


def frame(rot, at):
    """turns and sets things that were made round (0, 0, 0), looking to -Y"""
    m, at = F.turn(rot), np.array(at, float)
    f = lambda s: F.Skin([q @ m.T + at for q in s.q], list(s.c)) if isinstance(s, F.Skin) else (s[0] @ m.T + at, s[1])      # noqa: E731
    f.at = lambda *p: m @ np.array(p, float) + at
    f.to = lambda *p: m @ np.array(p, float)
    return f


def fish(b, me, path, rot, c, coral):
    """one of the two. me = the names of its parts"""
    line = curve(path, 14)
    w = np.interp(np.linspace(0, 1, 15), (0, .16, .38, .64, .86, 1), (.60, .78, .80, .56, .30, .20))
    h = np.interp(np.linspace(0, 1, 15), (0, .16, .38, .64, .86, 1), (.72, 1.02, 1.04, .72, .40, .26))
    ups, sides, ways = [], [], []
    for i in range(15):
        _, d, s = F.along(line, i)
        s = s if s @ np.array((1, .3, 0)) > 0 else -s
        if i and s @ sides[-1] < 0:
            s = -s
        u = np.cross(s, d)
        ups.append(u if u[2] > 0 else -u)
        sides.append(s)
        ways.append(d)
    hide = lambda p, n: F.ramp([(0, c["belly2"]), (.22, c["belly"]), (.40, c["main"]), (.72, c["main"]), (1, c["top"])], np.clip(.50 + .52 * n[:, 2], 0, 1))           # noqa: E731
    cut = 8
    b.part(me["Glow"], me["Body"], "glow", glow=LIGHT)
    b.part(me["Tail"], me["Body"], "part", "swish", tuple(line[cut]))
    front = F.skin([loft(line[:cut + 1], [(a, q, q * .92) for a, q in zip(w[:cut + 1], h[:cut + 1])], 9, (0, 0, 1))], 215, .055).paint(hide)
    back = F.skin([F.blob(line[cut], (w[cut] * .98, w[cut] * .98, h[cut] * .97)), loft(line[cut:], [(a, q, q * .92) for a, q in zip(w[cut:], h[cut:])], 9, (0, 0, 1))], 130, .05).paint(hide)
    b.put(me["Body"], front)
    b.put(me["Tail"], back)
    # scales: large ones on the shoulders, small ones to the tail, each with a light edge
    ramp = [(0, c["deep"]), (.45, c["main"]), (1, c["pale"])]
    on_ = lambda i, a, k: line[i] + (sides[i] * math.sin(math.radians(a)) * k * w[i] + ups[i] * math.cos(math.radians(a)) * h[i]) * 1.02          # noqa: E731
    for i in range(1, 13):                                  # one at a time, so that each one follows the bend of the body
        part, skin_ = (me["Body"], front) if i < cut else (me["Tail"], back)
        for k in (1, -1):
            for a in (70, 30) if i % 2 else (52, 12):
                b.put(part, G.scales(skin_, [[on_(i, a, k), on_(i + 1, a, k)]], ways[i], .42 + w[i] * .66, 1, ramp, .60, 15), studs=False)
    # plates under the belly
    b.solid(me["Body"], F.scutes(line[1:cut + 1], [q * .62 for q in w[1:cut + 1]], [q * .90 for q in h[1:cut + 1]], lambda i: -ups[i + 1], .10), Z.tone(c["belly2"], c["belly"], .9, .5))
    # the stars of Pisces along its side
    pts = [line[i] + sides[i] * k * w[i] * 1.06 - ups[i] * h[i] * (.30 if i in (2, 6) else .44) for k in (1, -1) for i in (3, 5, 7, 9)]
    for j, k in ((0, 1), (4, -1)):
        q = pts[j:j + 4]
        b.solid(me["Glow"], [loft([p + sides[5] * k * .06 for p in q], [(.032, .032)] * 4, 4, (0, 0, 1), 0)] + [gem(p + sides[3 + 2 * i] * k * .08, sides[3 + 2 * i] * k, 4, (.32, .20, .26, .18)[i], .09, .10) for i, p in enumerate(q)], LIGHT)
    # sails: a high one on the back, a low one under it, fans at the breast and at the tail
    skin = [(0, c["deep"]), (.40, c["main"]), (.78, c["pale"]), (1, (255, 252, 240))]
    bone = [(0, c["deep"]), (.6, c["top"]), (1, c["pale"])]
    idx = (1, 3.0, 5.0, 7.2)
    on = lambda arr, q: np.array([np.interp(q, range(15), np.array(arr)[:, k]) for k in range(3)])                 # noqa: E731
    roots = [on(line, q) + on(ups, q) * np.interp(q, range(15), h) * .85 for q in idx]
    tips = [r + on(ups, q) * l + on(ways, q) * l * .72 for r, q, l in zip(roots, idx, (.80, 1.75, 1.60, .65))]
    b.put(me["Body"], G.sail(roots, tips, .075, skin, bone, sag=.24, dots=c["top"]), studs=False)
    idx = (9.4, 10.8, 12.2)
    roots = [on(line, q) - on(ups, q) * np.interp(q, range(15), h) * .8 for q in idx]
    b.put(me["Tail"], G.sail(roots, [r - on(ups, q) * l + on(ways, q) * l * .9 for r, q, l in zip(roots, idx, (.70, .92, .45))], .055, skin, bone, sag=.24), studs=False)
    e, d, s, u = line[14], ways[14], sides[14], ups[14]
    for k in (1, -1):                                       # the tail: two veils that open like a bird's
        fan = [e - d * .12 + (u * k * .16 * q + s * .04 * k) for q in (.2, .7, 1.2)]
        ends = [e + (d * a + u * k * q + s * k * z_) * 2.1 for a, q, z_ in ((1.0, .12, .05), (1.24, .74, .26), (.62, 1.16, .32))]
        b.put(me["Tail"], G.sail(fan, ends, .075, skin, bone, sag=.26, dots=c["top"]), studs=False)
        b.solid(me["TailGlow"], [gem(p + Z.unit(p - e) * .16, s, 4, .22, .07, .07) for p in ends[1:]], LIGHT) if me["TailGlow"] in b.pet.parts else None
    b.spot(me["spot"], e + d * 1.6, me["Tail"])
    for k, name in ((1, me["FinL"]), (-1, me["FinR"])):
        i = 2
        root = line[i] + sides[i] * k * w[i] * .80 - ups[i] * h[i] * .32
        b.part(name, me["Body"], "part", "flap", tuple(root))
        o = sides[i] * k
        r_ = [root + ways[i] * .17 * q for q in range(4)]
        t_ = [root + o * a + ways[i] * q - ups[i] * z_ for a, q, z_ in ((1.55, -.10, -.35), (2.10, .85, -.05), (1.80, 1.75, .35), (.85, 1.85, .70))]
        b.put(name, G.sail(r_, t_, .085, skin, bone, sag=.22, dots=c["top"]), studs=False)

    # ---- head: made in the middle, then set on the neck
    K = 1.30
    f = frame(rot, line[0] - ways[0] * .22 + np.array((0, 0, .10)))
    mk = lambda *shapes: [(q[0] * K, q[1]) for q in shapes]                                                       # noqa: E731
    head_ = me["Head"]
    b.part(head_, me["Body"], "part", "nod", tuple(f.at(0, .30, 0)))
    for n, kind in ((me["HeadFace"], "face"), (me["HeadGlow"], "glow")):
        b.part(n, head_, kind, glow=LIGHT if kind == "glow" else None)
    skull = hull([(.40, .46, .54), (.42, -.28, .52), (.54, .04, .10), (.48, -.46, .04), (.40, .42, -.46), (.38, -.50, -.26)], True)
    muzzle = hull([(.28, -.38, .42), (.17, -1.12, .30), (.26, -1.34, .24), (.31, -1.26, .02), (.28, -1.20, -.12), (.18, -1.40, .0), (.40, -.50, -.22)], True)
    nose = hull([(.07, -1.10, .32), (.25, -1.14, .30), (.09, -1.36, .42), (.24, -1.30, .34), (.10, -1.46, .16), (.27, -1.38, .12)])
    brow = hull([(.08, -.54, .50), (.14, -.84, .46), (.56, -.58, .58), (.74, -.14, .72), (.60, -.40, .36), (.14, -.76, .32), (.36, -.10, .64)])
    cheek = hull([(.40, -.68, .0), (.66, -.26, .08), (.74, .14, -.12), (.56, -.34, -.38), (.36, -.38, -.14)])
    head = F.skin(mk(skull, muzzle, *both(nose, brow, cheek)), 310, .04, 1, True).paint(hide)
    H.roof(head, MAW, lambda p, n: n[2] < -.5 and p[1] < -.45 * K and p[2] < .05)
    look, eye = np.array((-.50, .84, -.10)), np.array((.40, -.66, .23)) * K
    head.mark([window(eye, look, H.SOCKET, deep=.9, size=1.12)], c["deep"])
    burn = head.inlay([window(eye, look, H.GLEAM, deep=.9, size=1.12)], LIGHT, .04)
    head.mark(F.stroke(np.array((.6, -.3, .0)) * K, (-.95, .3, 0), [(-.50, .02), (-.1, -.06), (.36, -.22)], (.03, .12, .03), deep=.7), c["top"])
    b.put(head_, f(head))
    b.put(me["HeadGlow"], f(burn))
    b.solid(me["HeadGlow"], [f((q[0] * K, q[1])) for q in [gem((0, -.46, .66), (0, -.62, .78), 4, .30, .10, .12)]], LIGHT)
    b.solid(head_, [f((q[0] * K, q[1])) for q in [gem((0, -.43, .63), (0, -.62, .78), 4, .44, .19, .10)]], METAL)
    for side, name in ((1, me["LidL"]), (-1, me["LidR"])):  # as Beast.lid, but for a head that does not stand in the middle
        x = [q for q in burn.q if (q.mean(0)[0] > 0) == (side > 0)]
        p, mid = b.part(name, head_, "lid", "follow"), np.vstack(x).mean(0)
        b.put(name, f(F.Skin([mid + (q - mid) * 1.12 for q in x], [np.array(c["lid"], float)] * len(x))))
        out = F.normal(max((f(F.Skin([q], [0])).q[0] for q in x), key=lambda q: abs(F.normal(q)[1])))
        p.offs = [tuple(out) for _ in p.verts]
    white = (255, 252, 240)
    fang = both(F.horn([(.24, -1.18, -.04), (.26, -1.26, -.26), (.24, -1.18, -.46)], .08, 5, 3, up=(0, 1, 0), full=.45))
    b.solid(me["HeadFace"], [f(q) for q in mk(*fang, *H.teeth((.31, -1.02, -.10), (.41, -.56, -.15), 4, .17, .055))], white)
    barb = curve([(.24, -1.30, .16), (.60, -1.62, .06), (.98, -1.38, -.32), (1.20, -.85, -.30), (1.62, -.40, -.62)], 6)
    b.solid(me["HeadFace"], [f(q) for q in mk(*both(loft(barb, np.linspace(.07, .015, 7), 4, (0, 0, 1))))], Z.tone(c["main"], c["pale"], .7))
    # gills: three blades that stand out behind the cheek
    for q, (z_, l) in enumerate(((.30, .80), (-.02, .98), (-.32, .70))):
        g = G.fin(np.array((.46, .10 + .05 * q, z_)) * K, (.85, .95, z_ * .9), (0, .3, -1), l, l * .34, [(0, c["deep"]), (.5, c["main"]), (1, c["pale"])], edge=(255, 214, 110))
        b.put(head_, f(g), f(G.mirror(g)), studs=False)
    if coral:
        for p_, tn in (([(.24, .10, .54), (.62, .34, 1.10), (.78, .30, 1.68), (.70, .02, 2.15)], ((.22, -58, .42), (.42, 54, .46), (.64, -46, .40))),):
            g = G.antler(np.array(p_) * K, .15, [(0, c["deep"]), (.4, (240, 84, 120)), (1, (255, 236, 214))], tn, up=(0, -.3, 1), burr=GOLD)
            b.put(head_, f(g), f(G.mirror(g)), studs=False)
    else:
        for p_, r_ in (([(.26, .08, .54), (.52, .60, .98), (.80, 1.25, 1.12), (.92, 1.90, .86)], .21),):
            g = G.horn(np.array(p_) * K, r_, [(0, c["deep"]), (.5, (34, 150, 170)), (.86, (214, 255, 236)), (1, (255, 255, 255))], 5 if r_ > .15 else 0, up=(0, -.4, 1), keel=.6, upto=.5, socket=GOLD)
            b.put(head_, f(g), f(G.mirror(g)), studs=False)
    hinge = np.array((0, -.26, -.20))
    jaw_ = me["Jaw"]
    b.part(jaw_, head_, "part", "snap", tuple(f.at(*(hinge * K))))
    open_ = lambda *q: mk(*[move(z_, rot=(24, 0, 0), about=hinge) for z_ in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.38, -.12, -.18), (.36, -.22, -.56), (.27, -1.28, -.16), (.23, -1.40, -.26), (.18, -1.18, -.54), (.42, -.55, -.24)], True)), 140, .04, 1, True).paint(hide)
    a = math.radians(24)
    b.put(jaw_, f(H.roof(jaw, MAW, lambda p, n: n @ np.array((0, -math.sin(a), math.cos(a))) > .8)))
    b.part(me["JawFace"], jaw_, "face")
    b.solid(me["JawFace"], [f(q) for q in open_(*both(F.horn([(.18, -1.28, -.20), (.20, -1.36, .02), (.17, -1.28, .22)], .08, 5, 3, up=(0, 1, 0), full=.45)), *H.teeth((.27, -1.06, -.18), (.36, -.56, -.22), 4, -.16, .05))], white)
    b.solid(me["JawFace"], [f(q) for q in open_(loft([(0, -.30, -.18), (0, -.70, -.11), (0, -1.0, -.12), (0, -1.14, -.18)], [(.20, .06), (.20, .08), (.15, .07), (.07, .03)], 6))], (255, 120, 140))
    b.spot(me["mouth"], f.at(0, -1.7, -.4), head_)

    # ---- a collar of gold where the cord is tied
    ground = Z.Ground(front)
    m = line[1] * .4 + line[2] * .6
    b.solid(me["Body"], [Z.girdle(ground, m, ways[1], .30, .13, 16)], METAL)
    b.solid(me["Body"], [Z.girdle(ground, m, ways[1], .12, .18, 16)], Z.tone(c["deep"], c["top"], .5))
    return line, w, h, ups, sides, m


def build():
    b = F.Beast("PiscesTwins", "Divine", 8.0, 8.5)
    b.part("Body", None, "part", "swim", (.9, -.4, 4.6))
    names = lambda pre, no: {"Glow": pre + "Glow", "HeadFace": pre + "HeadFace", "HeadGlow": pre + "HeadGlow", "JawFace": pre + "JawFace", "FinL": pre + "FinL", "FinR": pre + "FinR", "LidL": "LidL" + no, "LidR": "LidR" + no}      # noqa: E731
    one = {**names("", ""), "Body": "Body", "Glow": "BodyGlow", "Head": "Head", "Tail": "Tail", "Jaw": "Jaw", "TailGlow": "TailGlow", "spot": "TailA", "mouth": "MouthA"}
    two = {**names("Twin", "2"), "Body": "Twin", "Head": "TwinHead", "Tail": "TwinTail", "Jaw": "TwinJaw", "TailGlow": "TwinTailGlow", "spot": "TailB", "mouth": "MouthB"}
    high = [(1.05, -2.55, 5.55), (1.55, -1.35, 5.45), (1.35, .05, 5.00), (.20, 1.25, 4.30), (-1.15, 2.15, 3.45), (-1.75, 3.35, 3.10)]
    low = [(-1.05, -2.95, 2.55), (-1.60, -1.75, 2.20), (-1.40, -.35, 1.95), (-.20, .90, 2.05), (1.20, 1.75, 2.85), (1.85, 2.95, 3.75)]
    A = fish(b, one, high, (6, 0, -9), SEA, False)
    b.part("Twin", "Body", "part", "swim", tuple(np.array(low[1]) * .5 + np.array(low[0]) * .5))
    B = fish(b, two, low, (-6, 0, 9), DAWN, True)

    # ---- the cord of light, a star in its middle, a second one between the roots of the tails
    knot = np.array((.0, -1.75, 3.95))
    b.part("Cord", "Body", "part", "follow", tuple(knot))
    b.part("CordGlow", "Cord", "glow", glow=LIGHT)
    b.part("Star", "Cord", "part", "spin", tuple(knot))
    b.part("StarGlow", "Star", "glow", glow=LIGHT)
    # it lies in a great ring that runs through both collars, two strands wound round each other
    n, big, y0 = 30, 2.30, -1.55
    q = np.linspace(0, 2 * math.pi, n + 1)
    o = np.stack([np.sin(q), np.zeros(n + 1), np.cos(q)], 1)
    for ph in (0, math.pi):
        turn_ = q * 10 + ph
        b.solid("CordGlow", [loft(np.array((0, y0, knot[2])) + o * (big + .10 * np.cos(turn_))[:, None] + np.array((0, 1, 0)) * (.10 * np.sin(turn_))[:, None], [.075] * (n + 1), 4, (0, 1, 0))], LIGHT)
    for a in (106, 148, 286, 328):
        d = np.array((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        b.solid("Cord", [Z.ring(np.array((0, y0, knot[2])) + d * big, np.cross(d, (0, 1, 0)), .17, .18, .09, 8)], METAL)
        b.solid("CordGlow", [gem(np.array((0, y0, knot[2])) + d * (big + .42), (0, -1, 0), 4, .30, .09, .09)], LIGHT)
    ta, tb = A[0][11] - A[3][11] * A[2][11] * .8, B[0][11] + B[3][11] * B[2][11] * .8
    c = curve([ta, (ta + tb) / 2 + np.array((0, .45, -.55)), tb], 10)
    b.solid("CordGlow", [loft(c, [.055] * 11, 5, (0, 0, 1))] + [gem(c[i], (0, -1, .2), 4, .26 if i == 5 else .17, .07, .08) for i in (2, 5, 8)], LIGHT)
    b.solid("StarGlow", [gem(knot, (0, -1, 0), 8, .70, .26, .22), gem(knot, (1, 0, 0), 4, .52, .18, .16)], LIGHT)
    b.solid("Star", [Z.ring(knot, (0, 1, 0), .74, .15, .13, 12)] + [gem(knot + np.array((math.sin(q), 0, math.cos(q))) * .92, (0, -1, 0), 4, .20, .08, .09) for q in np.arange(4) * math.pi / 2 + math.pi / 4], METAL)
    b.spot("Knot", knot, "Star")
    return N.by_length(b, 14.5)
