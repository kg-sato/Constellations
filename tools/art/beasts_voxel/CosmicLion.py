"""CosmicLion as a layered block sculpture: a white star lion that prowls and roars, a mane of night in large pointed leaves, crown, cuffs, saddle cloth, a star on its tail.
    python tools/art/beasts_voxel/CosmicLion.py        writes assets/models/BeastsVoxel/CosmicLion.glb, .json; _studio.py draws it"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _finish import save  # noqa: E402
from _voxel import A, Block, along, ball, count, drop, eye, leaf, pieces, sheet, tube, turn, unit  # noqa: E402

COAT, PALE, UNDER = (222, 211, 228), (252, 248, 249), (178, 160, 208)
SOCK, SOCK2, NOSE, LIP = (74, 52, 158), (56, 38, 128), (62, 40, 104), (34, 22, 58)
MOUTH, THROAT, TONGUE, TOOTH = (150, 34, 64), (70, 14, 40), (232, 74, 100), (255, 251, 238)
ROOT = (52, 32, 130)                                        # the skin under the mane
GOLD, BRASS, SHINE = (246, 180, 52), (196, 122, 34), (255, 226, 130)
NIGHT, CLOTH, STAR = (44, 28, 104), (58, 42, 146), (120, 236, 255)
EAR = (214, 150, 196)
TONES = dict(coat=COAT, pale=PALE, under=UNDER, sock=SOCK, sock2=SOCK2, nose=NOSE, mouth=MOUTH, throat=THROAT, ear=EAR, lip=LIP, root=ROOT)
P = A(0, -2.86, 3.32)
LEGS = {"FL": ((.88, -1.35, 2.42), (1.12, -1.20, 1.46), (1.10, -1.98, .70), (1.12, -2.52)), "FR": ((-.88, -1.35, 2.42), (-1.12, -.66, 1.42), (-1.08, -.92, .70), (-1.10, -1.36)),
        "HL": ((.74, 1.55, 2.72), (.96, 1.12, 1.62), (.94, 2.12, .96), (.98, 1.84)), "HR": ((-.74, 1.55, 2.72), (-.96, .92, 1.62), (-.94, 1.72, .92), (-.98, 1.38))}


def paint(tone, V, N):
    """light on top, a little deeper and cooler below; the coat runs to lilac towards the ground"""
    c = np.tile(A(TONES[tone]), (len(V), 1))
    k = 1 + .05 * np.clip(N[:, 2], 0, 1) - .13 * np.clip(-N[:, 2], 0, 1) - .035 * np.abs(N[:, 0])
    if tone == "coat":
        low = np.clip((2.5 - V[:, 2]) / 1.7, 0, 1)[:, None]
        c = c * (1 - .55 * low) + A(UNDER) * .55 * low
    return np.clip(c * k[:, None], 0, 255)


# ------------------------------------------------------------------------------------------------ trunk and legs

def trunk():
    b = Block((0, 0, 0), h=.17, sym=True)
    b.slab([(-2.40, .72, 2.20, 3.28), (-2.05, .98, 1.98, 3.52), (-1.30, 1.06, 1.92, 3.64), (-.40, 1.06, 1.96, 3.62), (.25, .96, 2.10, 3.54), (.90, .92, 2.20, 3.56), (1.50, .99, 2.20, 3.64), (2.05, .96, 2.24, 3.60),
            (2.46, .80, 2.42, 3.36)], .46)
    b.egg((.62, -.10, 2.66), (.60, .92, .74), both=True, power=4)      # the ribs
    b.egg((.60, 1.62, 2.98), (.62, .78, .66), both=True, power=4)      # hip and croup
    b.box((-.33, .33), (-.70, 2.02), (3.3, 3.80), .16)                 # the ridge of the back
    b.paint((-.9, .9), (-2.6, .9), (0, 2.18), "pale")
    return [b.piece(paint)]


def limb(a, z, rows, plates=(), h=.15, before=0.0, tone="coat", rc=.17, sock=None):
    """a turned box from a to z; rows = (share of the way, inside, outside, front, back) half widths; plates = one step prouder: (from, to, out, front, back, how far)"""
    s = 1 if a[0] > 0 else -1
    a, z = A(a), A(z)
    d = unit(z - a)
    a = a - d * before
    L = np.linalg.norm(z - a)
    b = Block(a, along(a, z), h)
    side = lambda i, o: (-i, o) if s > 0 else (-o, i)                                                           # noqa: E731
    b.slab([(t * L, *side(i, o), -f, k) for t, i, o, f, k in rows], rc, tone)
    for t0, t1, o, f, k in plates:
        b.plate((.05 * s, o * s), (t0 * L, t1 * L), (-f, k), .45, tone)
    if sock is not None:
        b.paint((-2, 2), (sock * L, 9), (-2, 2), "sock")
    return b, L


def paw(x, y, size=1.0, yaw=0.0):
    """a clear box with four toes; the claws are smooth drops that hang over the front"""
    s = 1 if x > 0 else -1
    R = turn(z=yaw * s)
    b = Block((x, y, 0), R, .105)
    k = size
    b.slab([(-.34 * k, .53 * k, .02, .46 * k), (.0, .56 * k, .02, .54 * k), (.36 * k, .52 * k, .02, .56 * k), (.66 * k, .42 * k, .02, .48 * k)], .12, "sock")
    b.slab([(-.12 * k, .45 * k, .4 * k, .70 * k), (.52 * k, .40 * k, .4 * k, .76 * k)], .12, "sock")
    blocks, got = [b], []
    for i, (u, back) in enumerate(((-.405, .07), (-.137, 0), (.137, 0), (.405, .07))):
        t = Block(b.at((u * k, (-.44 + back) * k, 0)), R @ turn(z=u * 16), .085)
        t.box((-.13 * k, .13 * k), (-.36 * k, .34 * k), (.0, .34 * k), 0, "sock")
        t.box((-.13 * k, .13 * k), (-.27 * k, .34 * k), (.0, .43 * k), 0, "sock")
        t.box((-.13 * k, .13 * k), (-.10 * k, .34 * k), (.0, .51 * k), 0, "sock")
        blocks.append(t)
        q = lambda *v: t.at(A(v) * k)                                                                           # noqa: E731, B023
        got.append(drop(q(0, -.24, .33), q(0, -.50, .0), .112 * k, .130 * k, R @ A(0, -.8, 1), GOLD, .28, 5, 8, 1.12))
    return blocks, got


def legs():
    parts = {}
    for tag, (h, k, w, f) in LEGS.items():
        h, k, w = A(h), A(k), A(w)
        s, front = 1 if h[0] > 0 else -1, tag[0] == "F"
        f3 = A(f[0], f[1], 0)
        if front:
            up, _ = limb(h + (.03 * s, .02, .78), k + (0, 0, -.08), [(0, .34, .36, .52, .58), (.28, .38, .44, .70, .70), (.62, .38, .44, .68, .62), (.88, .35, .40, .54, .52), (1.14, .31, .34, .42, .43)],
                         [(-.06, .96, .60, .64, .66), (.06, .74, .74, .46, .50)], rc=.2)
            low, _ = limb(k, w, [(0, .38, .41, .46, .46), (.35, .38, .42, .48, .44), (.75, .34, .37, .40, .37), (1.14, .32, .34, .35, .35)], [(-.04, .72, .55, .40, .40)], h=.135, before=.28, sock=.82)
            blocks, claws = paw(*f, 1.0, 5)
            parts["Leg" + tag], parts["Shin" + tag] = [up.piece(paint)], pieces([low, *blocks], paint) + claws
        else:
            up, _ = limb(h + (0, .06, .62), k + (0, 0, -.06), [(0, .34, .36, .60, .66), (.22, .38, .44, .88, .90), (.55, .38, .44, .92, .80), (.82, .35, .40, .72, .58), (1.14, .31, .34, .46, .42)],
                         [(-.12, .98, .60, .84, .84), (-.02, .76, .74, .60, .70)], rc=.24)
            low, _ = limb(k, w, [(0, .34, .36, .40, .42), (.45, .33, .35, .40, .42), (.90, .28, .30, .29, .32), (1.10, .27, .29, .28, .30)], [(-.10, .70, .48, .32, .38)], h=.135, before=.24, sock=.86)
            foot, _ = limb(w + (0, .02, .10), f3 + (0, .16, .34), [(0, .28, .30, .28, .31), (.5, .29, .31, .29, .30), (1.1, .32, .33, .32, .31)], h=.135, before=.10, tone="sock")
            blocks, claws = paw(*f, .94, 4)
            parts["Leg" + tag], parts["Shin" + tag] = [up.piece(paint)], pieces([low, foot, *blocks], paint) + claws
    return parts


# ------------------------------------------------------------------------------------------------ the head

def head_parts():
    R = turn(x=4)
    b = Block(P, R, .092, sym=True)
    b.slab([(-.90, .72, -.34, .62), (-.74, .80, -.40, .80), (-.20, .88, -.46, .93), (.55, .86, -.42, .92)], .20)
    b.box((.5, .90), (-.52, .10), (-.56, .10), .10, both=True)                                                   # the cheek, one calm plate
    b.box((.36, .67), (-.60, .10), (-1.02, -.2), 0, both=True)                                                   # the flesh behind the corner of the mouth, down to the jaw
    for i, (x0, w, y) in enumerate(((.10, .42, -1.02), (.10, .64, -1.06), (-.01, .74, -1.02), (-.01, .66, -.98))):      # the brow: thin plates, low at the nose and high at the sides
        b.box((x0, w), (y, -.5), (.56 + .092 * i, .65 + .092 * i), 0, both=True)
    for i in range(4):                                                                                           # a stair of small plates from the eye down to the jaw
        b.box((.6, .83), (-.86 + .11 * i, -.62 + .11 * i), (.02 - .19 * i, .22 - .19 * i), 0, both=True)
    b.box((-.11, .11), (-1.0, -.5), (.50, .75), 0)                                                               # the skin between the brows
    b.paint((-2, 2), (-.44, 2), (-2, .84), "root")
    b.box((-.52, .52), (-.40, .10), (-1.1, -.2), .1, "throat")
    b.box((-.31, .31), (-1.0, -.40), (-1.2, -.18), 0, cut=True)
    # ---- the muzzle is a box of its own that looks down: bridge, nose, two lips
    m = Block(b.at((0, -.62, .24)), R @ turn(x=16), .092, sym=True)
    m.slab([(-.80, .37, -.30, .04), (-.62, .46, -.34, .08), (-.20, .50, -.34, .08), (.25, .56, -.30, .10)], .10)
    m.slab([(-.80, .23, 0, .18), (-.45, .22, 0, .24), (-.12, .20, 0, .42), (.35, .20, 0, .66)], .04)
    m.box((.045, .52), (-.92, -.30), (-.46, -.10), .13, "pale", both=True)
    m.box((.045, .42), (-1.01, -.50), (-.38, -.08), .09, "pale", both=True)
    m.box((-.27, .27), (-1.03, -.72), (.0, .20), .04, "nose")
    m.box((-.17, .17), (-1.03, -.8), (-.18, .10), 0, "nose")
    m.box((-.31, .31), (-.80, .6), (-1.0, -.34), 0, cut=True)
    m.paint((-.315, .315), (-.81, .6), (-.36, -.24), "mouth")
    plates, eyes = [], {}
    for s in (1, -1):                                       # each eye is drawn on a plate of its own that looks a little outwards
        n = R @ unit(A(.40 * s, -1, .02))
        c = b.at((.465 * s, -.94, .42))
        x = unit(np.cross((0, 0, 1.0), n))
        plates.append(Block(c, np.stack([x, -n, np.cross(x, -n)], 1), .060))
        plates[-1].box((-.29, .29), (-.05, .24), (-.18, .24), 0)
        for name, q in eye(c + n * .064 + (0, 0, .03), n, s, STAR, COAT).items():
            eyes[name] = eyes.get(name, []) + q
    head, face = pieces([b, m, *plates], paint) + eyes.pop("Head"), []
    for s in (1, -1):
        k = A(s, 1, 1)
        at = lambda *q: [m.at(A(p) * k) for p in q]                                                             # noqa: E731, B023
        head.append(tube(at((0, -.97, -.32), (.10, -.98, -.42), (.38, -.94, -.46), (.52, -.76, -.46), (.55, -.30, -.42), (.60, .06, -.44), (.60, .20, -.72), (.54, .14, -1.06)),
                         [.035, .045, .05, .05, .05, .055, .055, .04], LIP, n=6, m=14))
        front = m.R @ A(0, -1, .1)
        face.append(drop(*at((.35, -.80, -.38), (.36, -.92, -.98)), .10, .105, front, TOOTH, .10, light=1.0))
        for x, y in ((.21, -.86), (.075, -.88)):
            face.append(drop(*at((x, y, -.42), (x, y - .02, -.64)), .062, .05, front, TOOTH, .04, 4, 5, 1.0))
        for i in range(3):
            face.append(drop(*at((.42 + .03 * i, -.52 + .20 * i, -.40), (.43 + .03 * i, -.52 + .20 * i, -.64 + .03 * i)), .05, .08, m.R @ k * (1, 0, 0), TOOTH, .03, 4, 5, 1.0))
    # ---- the jaw hangs open, its own frame at the hinge
    j = Block(b.at((0, -.40, -.34)), R @ turn(x=40), .092, sym=True)
    j.slab([(-1.05, .36, -.42, -.05), (-.80, .43, -.48, -.05), (-.30, .52, -.50, -.05), (.12, .56, -.44, -.05)], .12)
    j.box((-.41, .41), (-1.14, -.60), (-.52, -.02), .12, "pale")
    j.box((-.31, .31), (-1.20, -.72), (-.42, -.10), .08, "pale")
    j.box((-.30, .30), (-.95, .3), (-.17, .4), 0, cut=True)
    j.paint((-.305, .305), (-.96, .3), (-.28, -.16), "mouth")
    jaw, jface = [j.piece(paint)], []
    jface.append(tube([j.at(p) for p in ((0, .10, -.10), (0, -.25, .04), (0, -.62, .02), (0, -.86, .06), (0, -1.02, .16))], [(.23, .09), (.25, .10), (.23, .08), (.19, .06), (.08, .03)],
                      [THROAT, (196, 48, 78), TONGUE, TONGUE, (246, 104, 124)], j.R @ A(0, 0, 1), 8, 9))
    for s in (1, -1):
        k = A(s, 1, 1)
        jt = lambda *q: [j.at(A(p) * k) for p in q]                                                             # noqa: E731, B023
        jaw.append(tube(jt((0, -1.17, -.01), (.28, -1.16, .0), (.42, -1.05, .0), (.45, -.65, .0), (.55, -.20, .02), (.60, .02, .12)), [.04, .048, .05, .05, .05, .05], LIP, n=6, m=11))
        jface.append(drop(*jt((.29, -.99, -.06), (.30, -1.06, .42)), .09, .095, j.R @ A(0, -1, 0), TOOTH, .10, light=1.0))
        for x in (.15, .05):
            jface.append(drop(*jt((x, -1.05, -.06), (x, -1.07, .11)), .048, .045, j.R @ A(0, -1, 0), TOOTH, .04, 4, 5, 1.0))
        for i in range(2):
            jface.append(drop(*jt((.37 + .04 * i, -.74 + .22 * i, -.06), (.37 + .04 * i, -.74 + .22 * i, .16)), .05, .075, j.R @ k * (1, 0, 0), TOOTH, .03, 4, 5, 1.0))
    # ---- the ears stand in the mane
    ears = {}
    for s, tag in ((1, "L"), (-1, "R")):
        e = Block(b.at((.86 * s, -.50, .84)), R @ turn(z=20 * s) @ turn(y=34 * s) @ turn(x=-4), .078, sym=True)
        e.slab([(-.14, .39, -.16, .62), (.05, .39, -.16, .62)], .39)                                             # a circle of steps, hollow, with a round back
        e.slab([(.05, .31, -.08, .54), (.16, .31, -.08, .54)], .31)
        e.slab([(-.3, .235, .0, .47), (.0, .235, .0, .47)], .235, "ear", cut=True)
        e.paint((-.24, .24), (-.0, .08), (-.0, .48), "ear")
        ears["Ear" + tag] = [e.piece(paint)]
    return b, dict(Head=head, HeadFace=face, Jaw=jaw, JawFace=jface, **ears, **eyes)


# ------------------------------------------------------------------------------------------------ the mane

EGG = A([(-3.42, 3.30, .84, .96, .90), (-3.26, 3.30, 1.16, 1.28, 1.20), (-3.00, 3.30, 1.42, 1.50, 1.42), (-2.55, 3.26, 1.58, 1.62, 1.46), (-2.05, 3.18, 1.58, 1.56, 1.36), (-1.50, 3.08, 1.44, 1.34, 1.16), (-1.00, 3.00, 1.24, 1.06, .96),
         (-.40, 2.98, 1.10, .82, .80), (.6, 2.98, 1.0, .72, .7)])


def egg(y, a, out=0.0):
    """a place on the mass of the mane: y = how far back, a = the angle from the top to its left side"""
    z, rx, up, down = (np.interp(y, EGG[:, 0], EGG[:, i]) for i in (1, 2, 3, 4))
    c, s = np.cos(a), np.sin(a)
    r = up if c > 0 else down
    return A(s * rx, y, z + c * r) + unit(A(s / rx, 0, c / r)) * out


def mane():
    r = np.random.default_rng(5)
    ys, a = (-3.36, -3.1, -2.5, -1.8, -.75), 2 * np.pi * np.arange(10) / 10
    got = [sheet([[egg(y, q, -.09) for q in a] for y in ys], [[A(44, 26, 112) for _ in a] for _ in ys])]                   # the dark mass under the leaves
    deep, mid, light = [(46, 28, 120), (78, 42, 172), (108, 54, 204)], [(58, 34, 146), (100, 50, 200), (148, 70, 226)], [(78, 42, 172), (134, 64, 220), (196, 104, 240)]
    # from the back to the front, every round over the roots of the one behind it: place, how many, half the round, length, width, how far it stands off, colours
    for y, n, half, long, wide, off, tones in ((-1.72, 11, 122, 1.35, .40, .02, deep), (-2.10, 14, 164, 1.50, .43, .02, deep), (-2.50, 16, 180, 1.55, .43, .03, mid), (-2.88, 17, 180, 1.50, .42, .03, mid),
                                               (-3.26, 18, 180, 1.25, .36, .04, light)):
        first = r.uniform(0, 1) if half == 180 else .5
        for i in range(n):
            a = np.radians(-half + 2 * half * (i + first) / n) + r.normal() * .05
            side, under = abs(np.sin(a)), max(0, -np.cos(a))
            L = long * r.uniform(.88, 1.14)
            fall = .62 * side + .15                         # those at the side sink as they run back
            back = np.sqrt(max(.12, 1 - fall ** 2)) * (1 - .62 * under)
            p = []
            for f in (-.12, .25, .65, 1):
                q = egg(y + f * L * back, a + np.sign(np.sin(a)) * f * L * fall / 1.5 * (1 - under), off + L * (.05 * max(f, 0) + .17 * f ** 2) - .12 * (f < 0))
                q[2] -= under * max(f, 0) * L * .26         # the beard hangs
                p.append(q)
            low = [1.70 - abs(q[0]) for q in p if q[1] > -2.1 and q[2] < 3.1 and abs(q[0]) > .7]
            for q, f in zip(p, (0, .4, .8, 1)):             # they pass over the shoulder, not through it
                q[0] += np.sign(q[0]) * f * np.clip(max(low, default=0), 0, .45)
            n_ = unit(egg(y + .4 * L * back, a, 1) - egg(y + .4 * L * back, a))
            got.append(leaf(p, wide * r.uniform(.88, 1.12), n_ + A(0, .15, 0), np.clip(A(tones) * r.uniform(.90, 1.12), 0, 255), .06, .32, 6 if y < -2.6 else 5 if y < -2 else 4))
    return got


# ------------------------------------------------------------------------------------------------ tail and things

def star(c, n, up, r, thick, colour, points=4, inner=.30):
    n, up = unit(n), unit(up)
    x = np.cross(up, n)
    ring = [A(c) + (x * np.sin(t) + up * np.cos(t)) * r * (1 if i % 2 == 0 else inner) for i, t in enumerate(np.pi * np.arange(2 * points) / points)]
    V = [*ring, A(c) + n * thick, A(c) - n * thick]
    m = 2 * points
    F = [(i, (i + 1) % m, m) for i in range(m)] + [((i + 1) % m, i, m + 1) for i in range(m)]
    f = F[0]
    if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), n) < 0:
        F = [q[::-1] for q in F]
    c_ = np.array([A(colour) * (.88 if i % 2 else 1.0) for i in range(m)] + [np.minimum(255, A(colour) * 1.18)] * 2)
    return dict(V=A(V), F=F, C=np.clip(c_, 0, 255), U=np.zeros((m + 2, 2)), smooth=False, shared=True)


def tail():
    line = [(0, 2.25, 3.22), (.10, 2.78, 2.86), (.45, 3.26, 2.62), (.86, 3.50, 2.86), (.95, 3.48, 3.30)]
    got = [tube(line, [.20, .15, .125, .12, .12], [COAT, COAT, COAT, UNDER, SOCK], n=8, m=11)]
    r = np.random.default_rng(2)
    o = A(line[-1])
    axis = lambda t: o + A(0, .20 * t * t, t)               # the tuft is a brush that leans back: rounds of leaves one above the other, as in the mane       # noqa: E731
    for at, n, long, out in ((-.12, 6, .84, .25), (.02, 5, 1.04, .20), (.26, 3, 1.04, .10)):
        for i in range(n):
            a = 2 * np.pi * i / n + at * 5
            d = A(np.cos(a), np.sin(a), 0)
            L = long * r.uniform(.88, 1.12)
            got.append(leaf([axis(at) + d * .05, axis(at + .30 * L) + d * out, axis(at + .66 * L) + d * out, axis(at + L) + d * out * .85], .24, d, [(58, 34, 146), (112, 56, 208), (196, 104, 240)], .05, .32, 5))
    return got, [star(axis(1.50), (.3, -1, 0), (0, 0, 1), .34, .10, STAR, 4, .26)]


def plate_ring(at, rows, colours, n=12, power=6.0):
    """a band round a limb or a head: at(u, v, t) = a place, rows = (t, how wide, how deep)"""
    a = 2 * np.pi * (np.arange(n) + .5) / n
    ca, sa = (np.sign(f) * np.abs(f) ** (2 / power) for f in (np.cos(a), np.sin(a)))
    R = [[at(u * c, v * s, t) for c, s in zip(ca, sa)] for t, u, v in rows]
    C = [[A(k) * (1 + .10 * s) for s in sa] for k in colours]
    return sheet(R, np.clip(C, 0, 255), False, True, (False, False))


def cuffs(parts):
    for tag, (h, k, w, f) in LEGS.items():
        front = tag[0] == "F"
        a, z = (A(k), A(w)) if front else (A(w) + (0, .02, .1), A(f[0], f[1] + .16, .34))
        R, L = along(a, z), np.linalg.norm(z - a)
        o = a + R[:, 1] * L * (.60 if front else .30)
        u, v, t = (.45, .47, .30) if front else (.38, .39, .17)
        at = lambda x, y, s: o + R[:, 0] * x + R[:, 2] * y + R[:, 1] * s                                       # noqa: E731, B023
        rows = [(0, u - .06, v - .06), (0, u + .05, v + .05), (.07, u + .05, v + .05), (.07, u, v), (t - .07, u, v), (t - .07, u + .05, v + .05), (t, u + .05, v + .05), (t, u - .06, v - .06)]
        mid = CLOTH if front else GOLD
        parts["Shin" + tag].append(plate_ring(at, rows, [BRASS, SHINE, GOLD, mid, mid, GOLD, SHINE, BRASS]))
        if front:
            c = at(0, -v - .03, t / 2)
            n = -R[:, 2]
            parts["Shin" + tag] += [ball(c, A(.155, .07, .155), GOLD, 8, 5, np.stack([R[:, 0], n, R[:, 1]], 1)), ball(c + n * .055, A(.105, .06, .105), STAR, 6, 5, np.stack([R[:, 0], n, R[:, 1]], 1))]


def crown(b):
    got = []
    at = lambda a, k, z: b.at((np.sin(a) * .68 * k, -.20 - np.cos(a) * .60 * k, 1.00 + z - .10 * np.cos(a)))      # noqa: E731
    n = 16
    prof = ((.93, .0), (1.03, -.02), (1.08, .04), (1.03, .09), (1.03, .19), (1.08, .23), (1.03, .28), (.93, .26))
    R = [[at(2 * np.pi * i / n, k, z) for k, z in prof] for i in range(n + 1)]
    C = [[BRASS, GOLD, SHINE, GOLD, GOLD, SHINE, GOLD, BRASS]] * (n + 1)
    got.append(sheet(R, C, True, True, (False, False)))
    for i, a in enumerate(np.radians((0, 38, -38, 76, -76))):
        long = (.60, .46, .46, .40, .40)[i]
        o, out = at(a, 1.02, .20), unit(at(a, 2, .2) - at(a, 1, .2))
        up = b.R @ A(0, 0, 1)
        w = .21 if i == 0 else .17                          # a point like a spearhead, straight to its tip
        x = unit(np.cross(up, out))
        ring = lambda t, k: [o + up * t * long + out * (.05 * t) + x * u * w * k + out * v * .06 for u, v in ((-1, 0), (0, 1), (1, 0), (0, -1))]     # noqa: E731, B023
        got.append(sheet([ring(-.12, .55), ring(.12, .62), ring(.40, 1.0), ring(1.0, .03)], np.clip([[A(c) * q for q in (.92, 1.1, .92, .8)] for c in (BRASS, BRASS, GOLD, SHINE)], 0, 255), False, True, (False, True)))
        if i:
            got.append(ball(at(a, 1.09, .135), A(.07, .07, .085), STAR if i > 2 else (196, 84, 232), 6, 4))
    n0 = b.R @ A(0, -1, .10)
    return got, [star(at(0, 1.22, .36), n0, b.R @ A(0, 0, 1), .34, .13, STAR, 4, .30)]


def cloth():
    """the saddle cloth: it lies on back and flanks, three points a side, a hem of gold"""
    got = []
    y0, y1, m = -.42, 1.06, 13
    ys = np.linspace(y0, y1, m)
    side = [(1.27, 3.02), (1.26, 3.36), (1.10, 3.62), (.72, 3.85), (0, 3.92)]
    line = lambda y: (2.62 - .36 * abs(np.sin(np.pi * 3 * (y - y0) / (y1 - y0))) ** .75)                         # noqa: E731
    rows, cols = [], []
    for y in ys:
        half = [(1.29, line(y)), (1.285, (line(y) + 3.02) / 2), *side]
        ring = half + [(-x, z) for x, z in half[-2::-1]]
        rows.append([(x, y, z) for x, z in ring])
        c = [A(NIGHT) * 1.0, A(CLOTH), A(CLOTH), A(CLOTH) * 1.05, A(CLOTH) * 1.10, A(CLOTH) * 1.15, A(CLOTH) * 1.18]
        cols.append(c + c[-2::-1])
    got.append(sheet(rows, np.clip(cols, 0, 255), True, False, (False, False)))         # one skin only: its edges are hidden in the hem
    for s in (1, -1):
        hem = [(s * 1.30, y, line(y)) for y in np.linspace(y0, y1, 19)]
        got.append(tube(hem, [.052] * 19, GOLD, (1, 0, 0), 5, 19))
        for i in range(3):
            y = y0 + (y1 - y0) * (i + .5) / 3
            got.append(drop((s * 1.31, y, 2.25), (s * 1.32, y, 1.92), .07, .07, (s, 0, 0), SHINE, .0, 4, 6))
        got.append(star((s * 1.30, (y0 + y1) / 2, 3.02), (s, 0, 0), (0, 0, 1), .30, .06, SHINE, 4, .30))
    for y in (y0, y1):
        hem = [(1.30, y, line(y)), (1.31, y, 3.0), *[(x + .02, y, z + .02) for x, z in side[1:]]]
        got.append(tube(hem + [(-x, a, z) for x, a, z in hem[-2::-1]], [.052] * (2 * len(hem) - 1), GOLD, (0, 1, 0), 5, 17))
    return got


def build():
    parts = {"Body": trunk() + cloth(), **legs()}
    b, head = head_parts()
    parts.update(head)
    parts["Mane"] = mane()
    parts["Tail"], parts["TailGlow"] = tail()
    gold, parts["HeadGlow"] = crown(b)
    parts["Head"] += gold
    cuffs(parts)
    for n in ("TailGlow", "HeadGlow"):
        for q in parts[n]:
            q["glow"] = True
    for s, tag in ((1, "HL"), (-1, "HR")):                  # a star of gold on each haunch
        h, k = A(LEGS[tag][0]), A(LEGS[tag][1])
        c = h * .62 + k * .38 + (0, .06, .30)
        c[0] = s * np.abs(parts["Leg" + tag][0]["V"][:, 0]).max()
        parts["Leg" + tag].append(star(c, (s, 0, .05), (0, 0, 1), .34, .10, GOLD, 4, .30))
    return parts


if __name__ == "__main__":
    parts = build()
    n = {k: sum(count(q) for q in v) for k, v in parts.items()}
    w = np.vstack([q["V"] for v in parts.values() for q in v])
    print("triangles", sum(n.values()), n)
    print("box", w.min(0).round(2), w.max(0).round(2))
    save("CosmicLion", parts, (0, -.2158, 0))
