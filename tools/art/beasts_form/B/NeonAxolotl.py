"""NeonAxolotl, version B: a water monster that broke out of its tank. Low and long, its head broad as a shovel, six gill horns that branch like antlers with burning tips; closed strips of
neon run round body, legs and tail; webs between flat toes; a high sail on its tail. The dark back lies in the colour of the closed forms. Finely cut are only its things: the iron
collar with its tag and the torn chain, the shackles with a lamp.
    python tools/art/turn.py tools/art/beasts_form/B/NeonAxolotl.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "NeonAxolotl", "round", 1.0, 1.05, 2.4, .12
FACE = 6.0
CLOSE = [("ShinFL", 4.2, 14, 50), ("Body", 6.4, 26, 150), ("Tail2", 5.6, 12, 90), ("Neck", 4.6, 4, 60), ("EarL", 5.6, 6, 0)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Neck": (4, 0, 12), "Head": (0, 0, 10), "Jaw": (-16, 0, 0), "Tail": (0, 0, 14), "Tail2": (0, 0, 16),
        "EarL": (24, 0, 0), "EarR": (24, 0, 0)}
SHADE = .75
SKIN = K.fur((255, 160, 214), (250, 98, 178), (190, 46, 142), (120, 24, 108))
TOP, HIDE, LOW = SKIN(.40), SKIN(), SKIN(-.40)
DARK = K.fur((140, 58, 168), (92, 32, 130), (62, 20, 98), (40, 12, 70))
NIGHT, PLUM = DARK(), DARK(.45)
PALE = ((255, 226, 238), (255, 200, 224), (228, 150, 190))
MINT = ((176, 246, 208), (128, 220, 178), (76, 166, 134))
BONE = ((255, 255, 255), (244, 238, 250), (196, 182, 212))
GUM, MAW = ((216, 58, 140), (184, 36, 116), (124, 20, 82)), ((150, 22, 98), (112, 14, 74), (74, 10, 52))
PIT = ((42, 12, 58), (30, 8, 44), (20, 6, 30))
LIGHT = (120, 255, 170)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -2.72, 3.40), 1.42, 6, (0, -.10, -.14), 30
EYES, LOOK, EYE_S = A((.62, -.72, .20)), X.unit((.54, -.83, .08)), 1.2
LEGS = {"FL": ((.96, -1.40, 2.34), (1.86, -1.24, 1.62), (1.98, -1.86, .72), (2.10, -2.24)), "FR": ((-.96, -1.40, 2.34), (-1.86, -.80, 1.54), (-1.98, -.98, .68), (-2.10, -1.20)),
        "HL": ((.80, 1.70, 1.84), (1.74, 1.16, 1.52), (1.80, 1.98, .74), (1.94, 1.62)), "HR": ((-.80, 1.70, 1.84), (-1.74, 1.66, 1.50), (-1.80, 2.62, .74), (-1.94, 2.34))}
LINE = [(0, -1.95, 2.72), (0, -1.45, 2.50), (0, -.7, 2.20), (0, .2, 1.98), (0, 1.1, 1.86), (0, 1.9, 1.82), (0, 2.6, 1.78)]
SIZE = [(.72, .56, .60), (1.02, .74, .82), (1.10, .72, .86), (.98, .64, .74), (.88, .60, .66), (.86, .62, .64), (.56, .50, .48)]
TAIL = F.curve([(0, 2.35, 1.82), (.05, 3.30, 1.78), (.30, 4.25, 1.92), (.78, 5.15, 2.42), (1.05, 5.75, 3.20), (.90, 6.00, 4.05)], 12)
R = np.linspace(.56, .14, 13)
NECK = [(0, -1.35, 2.54), (0, -1.75, 2.74), (0, -2.20, 3.00), (0, -2.70, 3.26)]
GILLS = [([(.62, .34, .40), (1.10, .66, 1.30), (1.20, .60, 2.30), (1.62, .30, 3.05)], .25, .95), ([(1.10, .30, .16), (2.05, .70, .84), (2.72, .66, 1.66), (3.40, .34, 2.10)], .26, 1.0), ([(1.08, .34, -.10), (1.96, .74, -.06), (2.72, .74, .34), (3.30, .42, .42)], .21, .78)]


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (164, 30, 130))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "lizard", HIDE, TOP, GUM, MAW, PALE, wide=1.06, high=.94, long=.90)
    S.eye(b, clay, EYES, LOOK, EYE_S, HIDE, HIDE, NIGHT, PIT, ((.16, -1.0, .30), (.36, -.86, .42), (.72, -.56, .54), (1.04, -.10, .56)), PLUM, fall=-15, slant=-14, wide=.15, thick=.11)
    S.nostril(f, (.13, -1.265, .10), (.040, .026), PIT)
    S.pod(clay, "HeadGlow", [S.lay(clay, "Head", f.at((x, y, 1.2)), f.R @ A((0, 0, 1.0)))[0] for x, y in ((-.26, -.14), (-.12, -.36), (0, -.56), (.12, -.36), (.26, -.14))], [(.055, .06)] * 5, f.R @ A((0, -.2, 1.0)), SHINE, "trap")      # a sign of light on its forehead
    S.tongue(j, SHINE, -.12, -1.0, .40, -.16, "JawGlow")
    S.teeth(f, "HeadFace", [(.09, -1.24, -.15, .20, .048), (.24, -1.20, -.16, .20, .048), (.40, -1.10, -.17, .22, .050), (.56, -1.02, -.17, .60, .096), (.68, -.78, -.20, .22, .050), (.76, -.56, -.21, .20, .048), (.84, -.34, -.23, .16, .044)], BONE, -1)
    S.teeth(j, "JawFace", [(.09, -1.16, -.26, .18, .046), (.27, -1.08, -.24, .20, .048), (.44, -.92, -.24, .22, .050), (.56, -.70, -.24, .20, .048), (.65, -.46, -.24, .16, .044)], BONE, 1)
    # six gill horns, each a closed trunk with four tines whose tips burn
    o = f.at((0, 0, 0))
    for path, r, size in GILLS:
        pts = [o + A(p) for p in path]
        c = F.curve(pts, 10)
        S.horn(clay, "EarL", pts, (0, 1, 0), r * 1.05, (NIGHT, PLUM, HIDE, TOP), tip=.30, m=6, twin=True, cut=.34)
        d = np.gradient(c, axis=0)
        out = X.unit(np.cross(d[5], (0, -1.0, 0)))
        for at, s, q in ((3, 1, .66), (4, -1, .78), (6, 1, .72), (8, -1, .50)):
            way, p, ln = X.unit(X.unit(d[at]) * .72 + out * s * .85 + (0, -.12, 0)), c[at], size * q
            S.pod(clay, "EarL", [p, p + way * ln * .40, p + way * ln * .74], [(.13 * size, .12 * size), (.115 * size, .10 * size), (.065 * size, .06 * size)], (0, 1, 0), [HIDE, TOP], twin=True)
            S.pod(clay, "EarLGlow", [p + way * ln * .62, p + way * ln * .86, p + way * ln * 1.24], [(.085 * size, .085 * size), (.11 * size, .11 * size), (.015, .015)], (0, 1, 0), SHINE, "dia", twin=True)
        e, t = c[-1], X.unit(d[-1])
        S.pod(clay, "EarLGlow", [e - t * .46 * size, e - t * .10 * size, e + t * .26 * size], [(.10 * size, .10 * size), (.15 * size, .15 * size), (.015, .015)], (0, 1, 0), SHINE, "dia", twin=True)


def body(clay):
    S.trunk(clay, "Body", LINE, SIZE, (NIGHT, NIGHT, HIDE, HIDE, PALE, PALE))
    S.pod(clay, "Body", [(.62, -1.92, 2.62), (.90, -1.48, 2.52), (.88, -1.0, 2.34), (.66, -.52, 2.14)], [(.14, .14), (.36, .42), (.36, .40), (.12, .12)], (0, 0, 1), HIDE, twin=True)
    S.pod(clay, "Body", [(.60, 1.04, 1.90), (.72, 1.50, 1.90), (.66, 2.0, 1.86), (.44, 2.40, 1.80)], [(.12, .12), (.36, .40), (.34, .38), (.12, .12)], (0, 0, 1), HIDE, twin=True)
    for y, w in ((-1.18, .085), (-.52, .10), (.18, .095), (.90, .085), (1.60, .075)):         # five strips of neon round its back and flanks
        S.band(clay, "BodyGlow", "Body", (0, y, 2.44 - .20 * (y + 1.2)), (0, 1, .20), w, SHINE, (-128, 128), 10)
    S.spine(clay, "Neck", NECK, (.84, .80, .74, .72), (.70, .66, .60, .56), (NIGHT, HIDE, PALE), up=(0, .4, 1))


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        S.sprawl(clay, tag, h, k, w, (fx, fy), (TOP, HIDE, LOW, LOW), s=.82)
        S.hand(clay, "Shin" + tag, fx, fy, 6, .86, (LOW, HIDE), BONE, (-45, -15, 15, 45), MINT)
        h, k = A(h, float), A(k, float)
        S.band(clay, "Neon" + tag, "Leg" + tag, h + (k - h) * .58, k - h, .085, SHINE, n=10)


def tail(clay):
    got = S.spine(clay, [("Tail", 0, 6), ("Tail2", 6, 12)], TAIL, R * .90, R * 1.12, (NIGHT, HIDE, PALE), bands=2, step=.05)
    for i in (2, 4, 7, 9):
        q = got[i]
        S.band(clay, q.part + "Glow", q.part, q.mid, q.way, .075, SHINE, n=8, up=q.up)
    high = np.interp(range(13), [0, 2, 5, 9, 12], [.20, .85, 1.20, 1.30, .75])
    ups = [got[min(i, 11)].up for i in range(13)]
    for name, i0, i1 in (("Tail", 0, 6), ("Tail2", 6, 12)):
        for sign, share in ((1, 1.0), (-1, .52)):           # a sail above, a small one below: closed skins, their edge drawn out into points
            if sign < 0 and name == "Tail":
                continue
            grid = []
            for i in np.arange(i0, i1 + .1, .5):
                k, t = min(int(i), 11), i - min(int(i), 11)
                p, u, r, z = (a[k] * (1 - t) + a[k + 1] * t for a in (TAIL, A(ups), R, high))
                way = TAIL[min(k + 1, 12)] - TAIL[max(k - 1, 0)]
                e = z * share * (1 if float(i).is_integer() else .72)
                grid.append([p + u * sign * r * .8, p + u * sign * (r + e * .5) + way * .24, p + u * sign * (r + e) + way * .50])
            S.sheet(clay, name, grid, got[i0].side, lambda i, j: (LOW, TOP)[j], lambda i, j: (LOW, TOP)[j], thick=.10, step=0)
            for i in range(0, len(grid), 2):                # a dark ray to every point
                a, m, z = grid[i]
                S.pod(clay, name, [a, m, z + X.unit(z - m) * .16], [(.060, .115), (.05, .10), (.012, .03)], got[i0].side, NIGHT, "dia")


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    legs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    IRON = ((60, 66, 96), (142, 152, 186), (226, 234, 250))
    d, m, l = X.tones(IRON)
    rim = ((0, -.05), (.04, .13), (.22, .13), (.28, .07), (.72, .07), (.78, .13), (.96, .13), (1, -.05))
    for tag in ("FL", "FR"):                                # the shackles of the laboratory, their lamps still on
        _, k, w, _ = (A(q, float) for q in LEGS[tag])
        a, z, s = k + (w - k) * .50, k + (w - k) * .86, 1 if tag[1] == "L" else -1
        put("Shin" + tag, K.sleeve(a, z, (s, 0, 0), .265, .255, [m, l, m, d, m, l, m, d], rim))
        u = X.unit(z - a)
        n = X.unit(A((0, -1.0, 0)) + u * u[1])
        set_, stone = X.jewel((a + z) / 2 + n * .335, n, .14, LIGHT, IRON, 8)
        put("Shin" + tag, set_, stone)
    a, z = A((0, -1.90, 2.80)), A((0, -2.20, 3.00))         # the collar with its tag and lamp, the chain is torn
    put("Neck", K.sleeve(a, z, (0, .5, 1), .80, .66, [m, l, m, d, m, l, m, d], rim, .5))
    low = S.lay(clay, "Neck", (0, -2.05, 2.9), (0, -.55, -.83))[0] + A((0, -.55, -.83)) * .12
    frame_, lamp = X.panel(low + (0, -.10, -.26), (0, -1, -.25), .22, LIGHT, IRON, "silver", 4)
    put("Neck", X.link(low + (0, -.03, -.01), (0, 0, 1), (0, -1, 0), .30, .24, .045, "iron"), frame_)
    put("NeckGlow", lamp)
    put("Neck", X.chain([(.86, -2.0, 2.72), (1.04, -2.06, 2.30), (.98, -2.10, 1.76), (1.16, -2.06, 1.30)], .34, .22, .05, "iron", (1, 0, 0)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
