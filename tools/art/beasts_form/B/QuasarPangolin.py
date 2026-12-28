"""QuasarPangolin, version B: it curled round a star and kept it. A beast bent forward under a coat of great blue scales, light shines out between them; claws like scythes, a long armoured
snout with a tongue of light, a crest of blades behind the skull, a broad saw of a tail that holds the quasar. Finely cut are its things: the quasar in its hoops, the gold round the
claws, the necklace of star stones.
    python tools/art/turn.py tools/art/beasts_form/B/QuasarPangolin.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "QuasarPangolin", "slit", 1.0, 1.0, 3.8, .12
FACE = 5.2
CLOSE = [("ForeR", 5.0, 10, 40), ("Body", 6.4, 2, 0), ("Body", 7.4, 24, 145), ("LegL", 4.6, 14, 60), ("Tail2", 5.4, 14, 130)]
POSE = {"LegL": (22, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-20, 0, 0), "ArmL": (-26, 0, 0), "ForeL": (-16, 0, 0), "ArmR": (20, 0, 0), "Head": (8, 0, 18), "Jaw": (-10, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 14)}
SHADE = .75
HIDE = K.fur((255, 244, 214), (242, 214, 164), (192, 148, 122), (138, 100, 96))
CREAM, SAND, CLAY = HIDE(.45), HIDE(.05), HIDE(-.45)
ARMOUR = K.fur((132, 166, 255), (70, 98, 228), (38, 48, 156), (22, 26, 96))
PLATE, DEEPER = ARMOUR(.15), ARMOUR(-.12)
EDGE = ((214, 236, 255), (164, 208, 255), (96, 138, 226))
DEEP = ((62, 70, 160), (38, 42, 118), (24, 26, 82))
PIT = ((30, 22, 62), (22, 16, 48), (14, 10, 34))
MAW = ((130, 50, 150), (94, 32, 114), (58, 18, 74))
BONE = ((255, 252, 240), (250, 242, 222), (206, 190, 186))
CLAWS = (DEEP, ((132, 154, 226), (96, 120, 200), (52, 66, 150)), ((214, 228, 255), (176, 200, 246), (110, 134, 206)), ((250, 253, 255), (232, 242, 255), (170, 190, 232)))
GLOW = (96, 220, 255)
SPINE = [(0, 2.05, 2.75), (0, 1.40, 3.25), (0, .55, 3.98), (0, -.40, 4.62), (0, -1.25, 5.02), (0, -1.95, 5.20), (0, -2.45, 5.28)]
WIDE, LOW = (.82, 1.12, 1.28, 1.40, 1.20, .78, .60), (.73, .97, 1.08, 1.13, .99, .72, .58)
TAIL = [(0, 1.75, 3.00), (.05, 2.75, 2.00), (.35, 3.75, 1.25), (1.05, 4.65, 1.02), (1.95, 5.05, 1.55), (2.45, 4.85, 2.75), (2.45, 4.45, 3.85)]


def prepare(b, clay):
    line = F.curve(TAIL, 18)
    star = line[18] + X.unit(line[18] - line[16]) * 1.12
    B.shed(b, ("Quasar", "BodyGlow", "TailGlow", "Tail2Glow", "JawGlow"), ("Body", "Tail2"))
    X.drop(b, "Body", lambda mid, col: col[0] < col[2])     # the old scales, not the plates of its belly
    X.drop(b, "Tail2", lambda mid, col: np.linalg.norm(mid - star) > 1.22)        # only the prongs that hold the star stay
    B.face(b, clay, (0, -2.62, 5.42), 1.42, 13, (0, -.28, -.20), 24, (.44, -.76, .23), (.50, -.86, .08), DEEP[1], .33, .19)


# ------------------------------------------------------------------------------------------------ the animal

def scale(clay, part, p, way, out, wide, long, tone=PLATE, **k):
    """one great scale: broad at the root, a blunt point, its end light and a little off the skin"""
    o = X.unit(out)
    d = X.unit(A(way, float) - o * (A(way, float) @ o))
    p = A(p, float)
    clay.tube(part, [p - d * long * .10, p + d * long * .22 + o * .05, p + d * long * .66 + o * .11, p + d * long + o * .10], [(wide * .66, .05), (wide, .12), (wide * .92, .11), (wide * .30, .04)], o, [tone, tone, EDGE], cut=.6, **k)


def coat(clay, part, c, way, rx, rz, n, reach, long, tone):
    """a row of great scales round a back, their edges one over the next"""
    way = X.unit(way)
    x = X.unit(np.cross(way, (0, 0, 1.0)))
    u, g = np.cross(x, way), np.radians(np.linspace(-reach, reach, n))
    for a in sorted(g, key=lambda q: -abs(q)):
        o = X.unit(x * np.sin(a) / rx + u * np.cos(a) / rz)
        wide = (g[1] - g[0]) * np.hypot(rx * np.cos(a), rz * np.sin(a)) / 2 * 1.14
        scale(clay, part, A(c, float) + x * np.sin(a) * rx + u * np.cos(a) * rz - o * .02, way, o, wide, long, tone)


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, SAND, long=1.12)
    K.cheeks(f, SAND, wide=1.10)
    K.lips(f, CREAM, long=1.12, gum=MAW)
    K.jaw(j, SAND, long=1.10)
    f.add((0, -1.04, -.150), (.20, .68, .02), tone=MAW, bev=0)
    j.add((0, -.94, -.226), (.19, .56, .02), tone=MAW, bev=0)
    clay.tube("Head", [A((0, -1.80, 5.16)), A((0, -2.24, 5.26)), f.at((0, .20, .10))], [(.58, .54), (.62, .58), (.66, .62)], (0, -.1, 1), SAND)
    # the helmet: great scales from the snout to the nape, one over the next, brows of the same armour
    for y, z, w, long in ((-1.02, .345, .17, .62), (-.66, .47, .25, .66), (-.24, .62, .36, .72), (.18, .64, .42, .80)):
        scale(clay, "Head", f.at((0, y - .16, z)), f.R @ A((0, 1, .12 if y > -.5 else .32)), f.R @ A((0, -.2, 1)), w * f.k, long * f.k, PLATE)
    B.tube(f, [(.10, -1.06, .30), (.26, -.90, .42), (.54, -.60, .54), (.84, -.14, .68), (1.00, .22, .80)], [(.06, .05), (.13, .09), (.14, .10), (.09, .07), (.02, .02)], (.1, -.45, 1), PLATE, twin=True)
    B.eyes(b, clay, SAND, CLAY, DEEP, PIT, GLOW, -18, -16, .90)
    f.add((0, -1.82, .055), (.165, .07, .085), tone=DEEP, bev=.04)
    f.add((.075, -1.892, .06), (.038, .02, .034), tone=PIT, twin=True, bev=0)
    # a crest of long blades behind the skull
    for x, y, z, d, q in ((0, .40, .54, (0, 1, .62), 1.35), (.34, .40, .44, (.42, 1, .48), 1.15), (.56, .32, .20, (.85, 1, .20), .95), (.60, .28, -.08, (.9, 1, -.25), .72)):
        p, w = f.at((x, y, z)), X.unit(f.R @ A(d, float))
        up = f.R @ A((-w[1] * (x > 0), w[0], .8))
        clay.tube("Head", [p - w * .2, p + w * .30 * q, p + w * .82 * q, p + w * 1.34 * q], [(.15 * q, .07), (.24 * q, .09), (.17 * q, .06), (.02, .02)], up, [PLATE, PLATE, EDGE], cut=.6, twin=x > 0)
    B.teeth(f, (.24, -1.50, -.12), (.36, -.72, -.17), 5, -.20, .050, "HeadFace", BONE, -7)
    B.fang(f, [(.17, -1.74, -.05), (.18, -1.78, -.24), (.17, -1.74, -.42)], .060, "HeadFace", BONE, slim=(1, .60))
    B.teeth(j, (.20, -1.36, -.21), (.27, -.72, -.22), 4, .18, .048, "JawFace", BONE, -7)
    B.fang(j, [(.13, -1.56, -.24), (.14, -1.60, -.06), (.13, -1.57, .10)], .055, "JawFace", BONE, slim=(1, .60))


def sculpt(b, clay):
    head(b, clay)
    B.trunk(clay, [(y, z, w * .97, q * .96, .40) for (_, y, z), w, q in zip(SPINE[:6], WIDE, LOW)], (CREAM, CREAM, SAND, SAND, DEEPER, DEEPER))
    s, n = F.curve(SPINE, 40), np.linspace(0, 1, 7)
    for i, t in enumerate((.02, .20, .38, .56, .74, .90)):  # six rows of scales over the back, the first one at the tail
        k = int(round(t * 40))
        way = X.unit(X.unit(s[max(k - 2, 0)] - s[k + 1]) + A((0, .1, -.12)))
        coat(clay, "Body", s[k], way, np.interp(t, n, WIDE) * 1.08, np.interp(t, n, LOW) * 1.06, 5 if i % 2 == 0 else 6, 100, (1.05, 1.28, 1.42, 1.42, 1.28, 1.05)[i], (PLATE, DEEPER)[i % 2])
    for tag, x, step in (("L", 1, -.35), ("R", -1, .25)):
        h, k, w = A((.86 * x, 1.0, 2.75)), A((1.24 * x, .12 + step, 1.90)), A((1.12 * x, 1.05 + step, 1.0))
        B.limb(clay, tag, h, k, w, (.66, .44, .32), (CREAM, SAND, CLAY), bare=False)
        clay.tube("Shin" + tag, [w + (0, .02, .16), w + (0, .02, -.14), (1.15 * x, .86 + step, .42), (1.16 * x, .72 + step, .18)], [(.30, .30), (.34, .34), (.32, .34), (.34, .28)], (0, -1, .3), SAND)
        B.foot(clay, "Shin" + tag, 1.16 * x, .48 + step, (-.36, 0, .36), .18, SAND, CLAWS[1:], wide=.54, long=1.22, high=1.05, hook=1.7)
        d, o = X.unit(k - h), A((x, -.10, .25))
        for t, r, long in ((.74, .50, .74), (.38, .60, .86), (-.02, .66, .92)):
            scale(clay, "Leg" + tag, h * (1 - t) + k * t + o * r * .92, d + (0, .2, 0), o, .50, long, DEEPER if t == .38 else PLATE)
        for t, long in ((.42, .62), (.02, .74)):
            scale(clay, "Shin" + tag, k * (1 - t) + w * t + A((.10 * x, -.36, .10)), w - k, (.1 * x, -1, .5), .34, long, PLATE if t < .1 else DEEPER)
    b.claws = []
    for tag, x, fwd in (("L", 1, -.35), ("R", -1, .10)):
        sh, el, wr = A((1.18 * x, -1.05, 4.62)), A((1.98 * x, -.78 + fwd * .4, 3.55)), A((1.78 * x, -2.10 + fwd, 3.02))
        B.arm(clay, tag, sh, el, wr, (.60, .42, .48, .35), (CREAM, SAND, CLAY), bare=False)
        d, palm = X.unit((-.10 * x, -.78, -.62)), X.unit((-.12 * x, .45, -.88))
        side = X.unit(np.cross(d, palm))
        side = side if side[0] * x > 0 else -side
        clay.tube("Fore" + tag, [wr - d * .20, wr + d * .10, wr + d * .44, wr + d * .70], [(.30, .24), (.42, .27), (.52, .27), (.44, .18)], -palm, SAND)
        for u, q in ((-.36, .84), (0, 1.0), (.36, .90)):    # three scythes
            o = wr + side * u + d * .52 - palm * .04
            path = [o - d * .05, o + d * .42 * q - palm * .10 + side * u * .12, o + d * 1.0 * q - palm * .04 * q + side * u * .28, o + d * 1.52 * q + palm * .30 * q + side * u * .34, o + d * 1.86 * q + palm * .84 * q + side * u * .34]
            clay.tube("Fore" + tag, path, [(.15, .20), (.16, .215), (.14, .19), (.095, .13), (.012, .02)], -palm, list(CLAWS), cut=.5)
            b.claws.append(("Fore" + tag, path[0] * .45 + path[1] * .55, X.unit(path[1] - path[0]), palm))
        a, e, o = X.unit(el - sh), X.unit(wr - el), X.unit((x, -.05, .42))
        for t, long in ((.62, .84), (.22, .96), (-.18, .98)):
            scale(clay, "Arm" + tag, sh * (1 - t) + el * t + o * (.52 - .10 * t), a, o, .52, long, DEEPER if t == .22 else PLATE)
        for t, long in ((.56, .66), (.18, .78), (-.16, .74)):
            scale(clay, "Fore" + tag, el * (1 - t) + wr * t + X.unit((x * .8, .1, .8)) * .42, e, (x * .8, .1, .8), .42, long, DEEPER if t == .18 else PLATE)
    # ---- the tail: broad and flat, one great scale after the other down its middle, a saw of blades on both edges
    line = F.curve(TAIL, 18)
    w = np.interp(np.arange(19), (0, 4, 11, 18), (.92, .90, .62, .20))
    t = np.gradient(line, axis=0)
    up = A([X.unit(np.cross(np.cross(q, (0, 0, 1) if i < 11 else (-.6, .3, .1)), q)) for i, q in enumerate(t)])
    for name, i0, i1 in (("Tail", 0, 9), ("Tail2", 9, 18)):
        clay.tube(name, [line[i0] - t[i0] * .4, *line[i0:i1 + 1:3]] if i0 else line[i0:i1 + 1:3], ([(w[i0] * .7, w[i0] * .4)] if i0 else []) + [(q * .94, q * .57) for q in w[i0:i1 + 1:3]], up[(i0 + i1) // 2], SAND)
        for i in range(i1 - 1, i0 - 1, -1):
            sd, d = X.unit(np.cross(t[i], up[i])), X.unit(t[i])
            if i % 2 == 0:
                scale(clay, name, line[i] + up[i] * w[i] * .62, d, up[i], w[i] * .80, w[i] * 1.30 + .50, (PLATE, DEEPER)[i // 2 % 2])
                q = (1, .72, .88)[i // 2 % 3]
                for e in (1, -1):
                    v, p = X.unit(sd * e + d * .95), line[i] + sd * e * w[i] * .66
                    clay.tube(name, [p, p + v * w[i] * .55 * q, p + v * (w[i] * 1.20 + .22) * q], [(w[i] * .36, .12), (w[i] * .30, .09), (.02, .02)], up[i], [PLATE, EDGE], cut=.5)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, b.eye, b.look, .038)
    d_, m, l = X.tones("gold")
    for part, p, d, palm in b.claws:                        # a ring of gold round the root of each scythe
        put(part, K.sleeve(p - d * .08, p + d * .08, -palm, .155, .21, [m, l, m, d_], ((0, -.05), (.1, .06), (.9, .06), (1, -.05)), cut=.5))
    for i, a in enumerate(np.radians(np.linspace(-150, 150, 13))):      # the necklace: set star stones between golden beads
        q = np.cos(a) * .5 + .5
        o = X.unit((np.sin(a), -np.cos(a) * .9 - .15, -.12))
        p = A((np.sin(a) * (.98 + .14 * q), -1.72 - .62 * q + .25 * (1 - q), 4.92 - .98 * q ** 1.6 + .38 * (1 - q)))
        r = .15 + .13 * q ** 2
        if i % 3 == 0:
            set_, stone = X.jewel(p, o, r, GLOW, "gold", 8)
            put("Pearls", set_)
            put("PearlsGlow", stone)
        else:
            put("Pearls", X.rings([X.ring_of(7, p + A((0, 0, 1)) * h * r, A((1.0, 0, 0)), A((0, 1.0, 0)), r * k) for h, k in ((-1, .45), (-.55, .98), (.55, .98), (1, .45))], [d_, m, l]))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
