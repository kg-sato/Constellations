"""_bare_furry: rabbits, monkeys, koalas and their like without fur (see _bare.py). Every coat is painted, each animal has a pattern of its own from its own idea:
flames of the sun, petals, the night sky, a bolt of lightning ... crisp=1 in BARE: its tail is cut like the body"""
import inspect

import numpy as np

import _bare as B
import _crest
import _voxel as V
from _bare import A, mix, teeth, unit
from _crest import UP, facing, frame, turn

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
M = B.MAIN
PID = (getattr(M, "ARGS", None) or [""])[0]
GROUP = ("SunfurMonkey BlossomSloth SlumberKoala StaticHedgehog RunetailSquirrel TidepoolPlatypus MoonRabbit WindBunny StarHamster StarhopKangaroo DewdropCapybara EarthdiverBeaver FrostYeti RingletSeal PlanetOtter "
         "AngelCapybara").split()
NOW = {}                                                    # what the repairs of this creature hand on to its painter: the frame of its head


# ------------------------------------------------------------------------------------------------ what all of them need

def begin():
    """the eyes lie in mounds that grow out of the smooth skull (as on StormDragon), not in square boxes; what is left of locks and thorns stays one closed piece"""
    import _fix_scales as S
    if PID != "AngelCapybara":                              # its face of steps stays as he likes it
        S.orbit(M)
    S.plain(M)
    import _blocks as K
    was_ = K.lips

    def lips(f, tone, kind="snout", gum=None, wide=1.0, high=1.0, long=1.0, rows=None):          # its two halves meet: a red slit ran down from the nose
        return was_(f, tone, kind, gum, wide, high, long, [(y, (0.0 if a < .045 else a, c), *z) for y, (a, c), *z in rows or K.HEADS[kind]["lip"]])
    K.lips = lips
    if "claw" not in inspect.signature(B.paw).parameters:   # the kits of the hoofs and the hunters say paw(claw=...)
        was = B.paw
        B.paw = lambda self, part, x, y, xs, w, sole, claw_=None, web=None, *a, claw=None, **k: was(self, part, x, y, xs, w, sole, claw if claw_ is None else claw_, web, *a, **k)


if PID in GROUP and hasattr(M, "eye_blocks"):
    begin()


def fur():
    import _fix_furry as U
    return U


def add(a, part, *pieces, skin=True):
    """pieces of _voxel.py or _bare.py go into a part, as skin that the painter may paint"""
    out = []
    for q in pieces:
        P, C = A(q["V"]), A(q["C"])
        for f in q["F"]:
            for i in range(1, len(f) - 1):
                t = [f[0], f[i], f[i + 1]]
                if np.linalg.norm(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])) > 1e-7:
                    out.append(([tuple(v) for v in P[t]], C[t], [(0.0, 9.0 * skin)] * 3))
    a.into(part, out)


def shorn(name, a, *more):
    """the repairs of _fix_furry.py for this creature, only without all that they laid as hair"""
    U = fur()
    was = {n: getattr(U, n) for n in ("fur", "tuft", "sleeve", "fringe", "puff", *more)}
    for n in was:
        setattr(U, n, lambda *a, **k: None)
    was["newcuffs"] = rings = U.newcuffs
    U.newcuffs = lambda *a, **k: rings(*a, **{"out": .11, **k})                                              # the bare leg came through its cuffs
    try:
        getattr(U, name)(a)
    finally:
        for n, f in was.items():
            setattr(U, n, f)


def skull_of_skin(a, *args, **k):
    """smoothhead() of _fix_furry.py, but its faces are skin: the painter may paint them"""
    U = fur()
    was, U.add = U.add, lambda a, part, *q, glow=False: add(a, part, *q)
    try:
        U.smoothhead(a, *args, **k)
    finally:
        U.add = was


def beside(x, least=.35):
    """side= for mark(): only faces that look to this side of the animal, for drawings on a flank"""
    return lambda N: N[:, 0] * x > least


def empty(a, *names):
    for n in names:
        p = a.parts[n]
        p.verts, p.faces, p.cols, p.uvs = [], [], [], []
        a.kept[n] = 0


def like(col, tol=.17):
    """the faces that have this colour, however light or dark"""
    u = unit(A(col))
    return lambda c: np.linalg.norm(c / (np.linalg.norm(c, axis=1, keepdims=True) + 1) - u, axis=1) < tol


def ramp(t, *tones):
    """colours one after the other, t = 0 .. 1 for each place"""
    c = np.atleast_2d(A(tones))
    t = np.clip(t, 0, 1)
    return np.stack([np.interp(t, np.linspace(0, 1, len(c)), v) for v in c.T], 1)


def disc(o, R, r, thick, tones, inner, n=30, bumps=10, high=.10, hollow=.68, dent=.05):
    """a round ear in one closed piece: a rim in soft scallops, a hollow with a colour of its own. R = (across, back, up), r = its radius, tones = (front of the rim, edge, back)"""
    g = 2 * np.pi * np.arange(n) / n
    wave = 1 + high * (np.abs(np.sin(g * bumps / 2)) - .6)
    ring = lambda k, y, w=1.0: A([A(o) + A(R) @ A((np.cos(q) * r * k * v, y, np.sin(q) * r * k * v)) for q, v in zip(g, 1 + (wave - 1) * w)])      # noqa: E731
    a, b, c = (A(t) for t in tones)
    i = A(inner)
    rows = [(ring(.05, -thick * .30 + dent, 0), i * .92), (ring(hollow * .90, -thick * .45 + dent, .3), i), (ring(hollow, -thick, .4), i), (ring(hollow * 1.004, -thick, .4), a * .90), (ring(.84, -thick * .92, .8), a), (ring(1.0, -thick * .1), b), (ring(.86, thick * .8, .8), c),
            (ring(.05, thick, 0), c * .92)]
    return B.loft([p for p, _ in rows], [t for _, t in rows])


def to(a, name, at, tilt=(0, 0, 0), size=1.0, **k):
    """a thing that hovers goes to this place"""
    mine = [n for n, p in a.parts.items() if n == name or p.parent == name and p.kind != "part"]
    v = np.vstack([A([tuple(a.parts[n].verts[i]) for f in a.parts[n].faces for i in f]) for n in mine if a.parts[n].faces])
    a.lift(name, A(at) - (v.min(0) + v.max(0)) / 2, tilt, size, **k)


def scallops(y, step, high, phase=0.0):
    """a border in round bows, like the edge of a cloud: how far it hangs down (0 .. high)"""
    return high * np.sqrt(np.abs(np.sin(np.pi * (y / step + phase))))


def crescents(places, axes=(1, 2), side=None):
    """painted young moons: places = [(a, b, radius, degrees to which its back looks), ...]"""
    def f(q):
        u, w = q[:, axes[0]], q[:, axes[1]]
        best = np.full(len(q), -9.0)
        for a, b, r, g in places:
            c, z = np.cos(np.radians(g)), np.sin(np.radians(g))
            best = np.maximum(best, np.minimum(r - np.hypot(u - a, w - b), np.hypot(u - a + c * r * .52, w - b + z * r * .52) - r * .86))
        return best if side is None else np.minimum(best, side(q))
    return f


def stars(places, axes=(1, 2), n=4, thin=.30):
    """painted stars with n points, one of them on top: places = [(a, b, radius), ...], thin = how far the corners between them lie from the middle"""
    def f(q):
        u, w = q[:, axes[0]], q[:, axes[1]]
        best = np.full(len(q), -9.0)
        for a, b, r in places:
            g, d = np.arctan2(w - b, u - a) - np.pi / 2, np.hypot(u - a, w - b)
            s = np.abs((g / (2 * np.pi / n) + .5) % 1 - .5) * 2 * np.pi / n                                    # how far round from the nearest point
            e = A([r * thin * np.cos(np.pi / n) - r, r * thin * np.sin(np.pi / n)])
            best = np.maximum(best, (e[0] * d * np.sin(s) - e[1] * (d * np.cos(s) - r)) / np.hypot(*e))
        return best
    return f


def blooms(places, axes=(1, 2), petals=5, core=0.0):
    """painted blossoms: places = [(a, b, radius, degrees), ...]; core = only their middles, so large a share of them"""
    def f(q):
        u, w = q[:, axes[0]], q[:, axes[1]]
        best = np.full(len(q), -9.0)
        for a, b, r, turn in places:
            g, d = np.arctan2(w - b, u - a) + np.radians(turn), np.hypot(u - a, w - b)
            best = np.maximum(best, (r * core if core else r * (.52 + .48 * np.abs(np.cos(g * petals / 2)) ** .6)) - d)
        return best
    return f


# ------------------------------------------------------------------------------------------------ armour, moons and stars of plates (31 December), on top of _crest.py

dull = lambda c: c.min() < 150                              # noqa: E731      not the white coat
FLAT = facing(UP, (0, 1, 0))                                # a plate that lies: x = up, y = left, z = back


def circle(r, o=(0, 0), n=24, ry=None, spin=0.0):
    """the outline of a plate: a circle, or an egg with ry"""
    g = 2 * np.pi * (np.arange(n) + spin) / n
    return np.c_[np.cos(g) * r + o[0], np.sin(g) * (ry or r) + o[1]]


def star(r, k=.45, n=5, o=(0, 0)):
    """the outline of a star, one point on top"""
    g = np.pi / 2 + np.pi * np.arange(2 * n) / n
    q = np.where(np.arange(2 * n) % 2, r * k, r)
    return np.c_[np.cos(g) * q + o[0], np.sin(g) * q + o[1]]


def hole(b, x, corners):
    """cuts an outline out of a block"""
    b.ops.append(("outline", (sorted(x), A(corners)), 0, 2.0, "cut", True))
    return b


def moon(b, x, r, tone="light", turn_=35, o=(0, 0), fat=.80):
    """a young moon: a disc, less a smaller one"""
    g = np.radians(turn_)
    return hole(b.outline(x, circle(r, o), tone), (x[0] - 9, x[1] + 9), circle(r * fat, (o[0] + np.cos(g) * r * .48, o[1] + np.sin(g) * r * .48)))


def pauldron(c, part, x, centre, r, long, wide, angles=(18, 52, 84), tones=("blue", "gold"), h=None, thick=.20):
    """plates that overlap like roof tiles over a shoulder, x = its side"""
    h = h or c.h
    for i, g in enumerate(angles):
        T, l_, q = turn(y=x * g), long * (1 - .10 * i), r - .06 * i
        b = c.block(part, A(centre) + T @ A(0, 0, q), T, h)
        b.slab([(-l_, wide * .36, -thick, -h), (-l_ + 2 * h, wide * .5, -thick, 0), (l_ - 2 * h, wide * .5, -thick, 0), (l_, wide * .36, -thick, -h)], .01, tones[0])
        b.box((-wide * .26, wide * .26), (-l_ * .62, l_ * .62), (-h, 1.5 * h), 0, tones[0] + "*1.14")
        b.box(sorted((x * (wide * .5 - .9 * h), x * (wide * .5 + .6 * h))), (-l_ - .5 * h, l_ + .5 * h), (-thick * 1.15, 1.6 * h), 0, tones[1])


def ball(c, part, o, r, tone, R=None, h=None):
    """a ball of blocks: a cube with three clean steps at every edge"""
    return c.block(part, o, R, h).slab([(-r, r * .62, -r * .62, r * .62), (-r * .86, r * .86, -r * .86, r * .86), (-r * .60, r, -r, r), (r * .60, r, -r, r), (r * .86, r * .86, -r * .86, r * .86), (r, r * .62, -r * .62, r * .62)], r * .52, tone)


# ---------------------------------------------------------------- SunfurMonkey: gold, flames of the sun
BARE["SunfurMonkey"] = dict(crisp=1, cubes=dict(keep="Mane", fine=2))      # the corona of the sun
GOLD, AMBER, FLAME, LIGHT = A(255, 192, 52), A(250, 140, 28), A(214, 66, 20), A(255, 236, 140)


def sunfur_monkey(a):
    U = fur()
    f = NOW["head"] = a.b.head
    for q in a.pieces("Body"):                              # medal and chain hung before the breast without touching it
        if q[1][1] < -1.2 and q[1][2] > 2.2 or len(q[0]) in (48, 52, 20):
            a.out("Body", a.pick("Body", q[1] - .002, q[1] + .002))
    for n in ("EarL", "EarR"):
        if a.pieces(n):
            a.drop(n)
    if "BodyGlow" in a.parts and a.pick("BodyGlow", (-1, -4, 2.2), (1, -1.2, 4.6)):
        a.drop("BodyGlow", (-1, -4, 2.2), (1, -1.2, 4.6))
    to(a, "Crown", f.at((0, -.60, .60)), (22, 0, 0), 1.25)
    for n in ("ArmL", "ArmR"):                              # the lower plates of its shoulders had sunk into the arm, only their rims looked out
        a.drop(n, (-4, -4, 3), (4, 4, 4.5))


ALL["SunfurMonkey"] = sunfur_monkey


def monkey_coat(s):
    coat = lambda c: (c[:, 0] > c[:, 2] * 1.2) & (c[:, 0] > 60)                                                  # noqa: E731
    f = NOW["head"]
    s.ground("Body|Arm.|Leg.|Fore.|Shin.", lambda q, d: ramp((q[:, 2] - .9 + .22 * q[:, 1]) / 3.6, GOLD, GOLD, AMBER), only=coat)
    skin = lambda c: c[:, 2] > 1.4 * c[:, 0]                                                                     # noqa: E731
    local = lambda g: lambda q: g((q - f.o) @ f.R / f.k)                                                        # noqa: E731
    for x in (1, -1):                                       # stripes of the sun down both cheeks
        s.mark("Head", local(lambda p: np.where(p[:, 0] * x > .2, B.Skin.strokes([([(-.70 + .20 * i, .10), (-.62 + .20 * i, -.06), (-.62 + .20 * i, -.26)], .062) for i in range(3)])(p), -1)), GOLD, .17, only=skin)      # noqa: B023
    back = lambda y: np.interp(y, (-1.6, -1.0, -.4, .3, 1.1, 1.8, 2.4), (4.35, 4.25, 3.75, 3.15, 2.55, 2.15, 1.9))   # noqa: E731
    flame = lambda lift, step, high: lambda q: q[:, 2] - (back(q[:, 1]) + lift - teeth(q[:, 1] - .4 * q[:, 2], step, high, .72))      # noqa: E731
    s.mark("Body|Arm.", flame(.40, 1.40, .72), lambda q: ramp((q[:, 2] - 2.4) / 2.2, FLAME * 1.08, FLAME * .92), .34, only=coat)
    for tag, x, e, w in (("L", 1, (2.75, .05, 3.75), (3.65, -.95, 2.95)), ("R", -1, (-2.30, -1.10, 2.55), (-2.0, -2.15, 1.18))):      # flames lick up the arms from the bracers
        t = B.along([(1.42 * x, -.75, 4.10), e])
        s.mark("Arm" + tag, lambda q: (t(q)[0] - .74) * 1.6 + teeth(np.arctan2(q[:, 1] - e[1], q[:, 2] - e[2] + .4 * (q[:, 0] - e[0])) + 9, np.pi / 4, .62), FLAME, .30, only=coat)       # noqa: B023
    tail = B.along([(0, 1.7, 2.1), (.10, 2.9, 1.75), (.9, 3.7, 2.3), (1.45, 3.55, 3.8), (1.05, 3.05, 5.2), (1.15, 2.75, 6.3)])
    s.ground("Tail", lambda q, d: ramp(tail(q)[0], AMBER, GOLD, GOLD, GOLD), only=coat)
    s.mark("Tail", lambda q: .036 - np.abs((tail(q)[0] * 6.5 + .4) % 1 - .5) * .16, FLAME, .5, only=coat)


HAIR["SunfurMonkey"] = lambda done: _crest.bald(done, "Mane Staff StaffGlow Suns Crown CrownGlow EarL EarR")


def monkey_crest(s):
    """a mane of heavy rays in two layers, the disc of the sun over it, a thick staff"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="Mane Halo HaloGlow Staff StaffGlow Suns Crown CrownGlow EarL EarR", h=.105, gold=(255, 184, 48), amber=(250, 136, 26), flame=(216, 62, 20), wine=(140, 28, 18), sun=(255, 226, 110), navy=(24, 40, 120), blue=(40, 92, 220), sky=(80, 168, 250), red=(206, 44, 44))
    light = (255, 228, 120)
    o = A(0, -1.10, 5.10)
    c.block("Mane", (0, -.62, 5.20), turn(x=-8), .16).egg((0, 0, 0), (1.26, .84, 1.28), "flame", power=3)
    c.block("Mane", (0, .12, 5.24), facing((0, 1, .12)), .16).outline((-.3, .22), circle(.86, spin=.5), "amber").outline((-.3, .38), circle(.48, spin=.5), "gold")
    for n, r0, r1, w, y, tones in ((11, .80, 2.66, 1.06, .20, ("238,98,24", "amber", "gold")), (10, .75, 1.98, .92, -.22, ("amber", "gold", "sun"))):
        for i in range(n):
            g = np.radians(-68 + (316) * i / (n - 1))       # from below its left cheek over the crown to the right one
            d = A(np.cos(g), 0, np.sin(g))
            k = 1 + .06 * np.sin(g) - (.24 if np.sin(g) < -.3 else 0)
            b, l_ = c.block("Mane", o + A(0, y, 0) + d * r0, facing(A(0, -1, 0) + d * .22, d), .12), r1 * k - r0                         # a ray: three steps to its point, a rim, a heart, a bright middle
            for e, (a, m) in enumerate(((1, 1), (.62, .80), (.26, .58))):
                b.outline((-.12 * (e + 1), .12 * (e + 1)), [(-w / 2 * a, -.2), (w / 2 * a, -.2), (w / 2 * a, l_ * .34 * m), (w * .30 * a, l_ * .72 * m), (w * .10 * a, l_ * m), (-w * .10 * a, l_ * m), (-w * .30 * a, l_ * .72 * m), (-w / 2 * a, l_ * .34 * m)], tones[e])
    for x, n in ((1, "EarL"), (-1, "EarR")):
        F = turn(z=14 * x) @ facing((0, -1, 0))
        c.block(n, (1.16 * x, -1.90, 5.08), F, .10).outline((-.12, .10), circle(.40, spin=.5), "blue").outline((-.12, .18), circle(.24, spin=.5), "sky")
    F = facing((0, -1, .28))                                # the circlet
    for x in (1, -1):
        c.cuboid("Crown", (0, -2.84, 5.80), F @ turn(x=24 * x), (-.10, .2 * x, -.09), (.12, .74 * x, .10), "gold")
    c.block("Crown", (0, -2.92, 5.88), F, .08).outline((-.1, .20), [(-.34, -.22), (0, -.42), (.34, -.22), (.34, .22), (0, .52), (-.34, .22)], "gold").outline((-.1, .28), [(-.22, -.14), (0, -.28), (.22, -.14), (.22, .16), (0, .34), (-.22, .16)], "navy")
    c.cuboid("CrownGlow", (0, -2.92, 5.90), F, (.1, -.11, -.13), (.36, .11, .15), "fire", light)
    q = A(0, 1.07, 8.96)                                    # the sun: a ring, a disc of night, eight rays
    F = facing((0, -1, 0))
    b = hole(c.block("Halo", q, F, .13).outline((-.20, .20), circle(1.36, spin=.5), "gold"), (-9, 9), circle(1.10, spin=.5))
    b.outline((-.13, .13), circle(1.12, spin=.5), "navy")
    g_ = c.light("HaloGlow", light, q, F, .13).outline((-.26, .26), circle(.56, spin=.5), "light")
    for i in range(8):
        T = F @ turn(x=45 * i)
        l_ = 2.18 if i % 2 == 0 else 1.92
        for w, a, z in ((.30, 1.46, 1.66), (.19, 1.62, 1.86), (.09, 1.82, l_)):
            c.cuboid("HaloGlow", q, T, (-.13, -w, a), (.13, w, z), "fire", light)
    a, z = A(-2.55, 2.37, 8.86), A(3.46, 2.96, 5.12)
    R, long = V.along(a, z, (0, 1, 0)), np.linalg.norm(z - a)
    m = (a + z) / 2
    c.cuboid("Staff", m, R, (-.20, -long / 2 + .9, -.20), (.20, long / 2 - .9, .20), "red")
    for e in (1, -1):
        for y0, y1, r, tone in ((.96, 1.20, .30, "gold*.8"), (.34, .98, .38, "gold"), (-.16, .16, .46, "gold*1.06")):
            c.cuboid("Staff", m + R[:, 1] * e * long / 2, R, (-r, -e * y0, -r), (r, -e * y1, r), tone)
        c.cuboid("StaffGlow", m + R[:, 1] * e * long / 2, R, (-.34, -e * .14, -.34), (.34, -e * .36, .34), "fire", light)
    c.lay()


PAINT["SunfurMonkey"] = lambda s: (monkey_coat(s), monkey_crest(s))

# ---------------------------------------------------------------- SlumberKoala: a blanket of night with moons on it
BARE["SlumberKoala"] = dict(cubes=dict(calm=2.2, step=1.25))
NIGHT, VIOLET, LILAC, MILK = A(52, 38, 132), A(120, 98, 214), A(170, 152, 240), A(244, 238, 255)


def slumber_koala(a):
    U = fur()
    f, k = a.b.head, a.b.head.k
    NOW["head"] = f
    ring = next(q for q in a.pieces("Body") if len(q[0]) == 168)                                              # the belt follows the new body
    a.out("Body", ring[0])
    U.cuff(a, "Body", [(0, .50, 1.55), (0, .42, 2.15), (0, .34, 2.75)], .56, .84, (96, 48, 132), (246, 194, 66), .115, most=1.8, n=22)
    a.move("Body", by=(0, -.12, 0))
    look = unit(A(.36, -.92, .06))
    front = U.round_eye(A(.43, -.76, .12), look, .84, .60)
    coat, pale = (168, 150, 238), (240, 234, 254)
    skull_of_skin(a, f, [(*front, coat, 14, 8), ((0, .02, .08), (.88, .70, .68), coat, 14, 8), *[((.50 * s, -.24, -.20), (.42, .48, .36), (196, 182, 250), 10, 6) for s in (1, -1)]], coat, swell=1.55)
    flat = lambda q: {**q, "smooth": False}                                                                     # noqa: E731
    for s in (1, -1):
        add(a, "Head", V.ball(f.at((.22 * s, -.74, -.22)), A(.28, .27, .20) * k, pale, 10, 6, f.R))
    U.add(a, "Head", flat(V.ball(f.at((0, -.90, .035)), A(.195, .17, .31) * k, (44, 32, 96), 12, 9, f.R)))       # its nose, the foremost of it, says where its middle lies; koala_crest() makes it of blocks
    U.add(a, "Head", flat(V.ball(f.at((0, -.98, .16)), A(.10, .10, .10) * k, (86, 70, 160), 9, 6, f.R)))
    empty(a, "Jaw")
    U.add(a, "Jaw", flat(V.ball(f.at((0, -.66, -.42)), A(.32, .32, .15) * k, pale, 12, 7, f.R)))
    on = U.onskin(a, f)
    for s in (1, -1):
        U.add(a, "Head", V.tube([on(.02 * s, -.285), on(.12 * s, -.335), on(.24 * s, -.335), on(.36 * s, -.28), on(.43 * s, -.20)], [.030, .038, .038, .032, .012], (38, 26, 88), f.R @ A(0, -1, 0), 6, 9))


ALL["SlumberKoala"] = slumber_koala


def koala_coat(s):
    belly = lambda q: np.interp(q[:, 2], (1.4, 1.9, 2.42, 2.92, 3.4, 3.86, 4.2), (.50, .48, .40, .30, .14, -.06, -.24))                                                 # noqa: E731
    s.ground("Body|Arm.|Leg.|Fore.|Shin.", lambda q, d: ramp((q[:, 1] - belly(q) + 1.1) / 1.9, LILAC, LILAC, VIOLET), only=lambda c: c[:, 0] > 74)
    bib = lambda q: np.minimum(1.0 - np.hypot(q[:, 0] / 1.02, (q[:, 2] - 2.85) / 1.50) + .045 * np.abs(np.sin(6 * np.arctan2(q[:, 2] - 2.85, q[:, 0]))), belly(q) - .30 - q[:, 1])          # noqa: E731
    s.mark("Body", bib, lambda q: ramp((q[:, 2] - 1.4) / 2.4, MILK * .92, MILK))
    # the blanket: its hem hangs down in bows like a cloud
    hem = lambda lift: lambda q: np.minimum(q[:, 1] - belly(q) + .10 - lift, q[:, 2] - 1.95 - lift + scallops(np.arctan2(q[:, 0], q[:, 1] - belly(q) + .3), .56, .34, .5) - 1.2 * np.clip(.35 - q[:, 1] + belly(q), 0, 1))      # noqa: E731
    s.mark("Body|Arm.", hem(0), lambda q: ramp((q[:, 2] - 1.6) / 2.4, NIGHT * 1.35, NIGHT), .30)
    out = lambda q: q[:, 1] - belly(q) - .2                                                                      # noqa: E731
    s.mark("Body", crescents([(-.42, 3.0, .34, 200), (.50, 2.55, .26, 160), (.40, 3.55, .20, 220)], (0, 2), out), (255, 232, 130), .16)
    s.mark("Body", lambda q: np.minimum(stars([(.02, 2.35, .17), (.62, 3.18, .15), (-.62, 2.36, .14), (.0, 3.42, .13)], (0, 2))(q), out(q)), (255, 246, 214), .12)


HAIR["SlumberKoala"] = lambda done: _crest.bald(done, "Lantern LanternGlow Dreams DreamsGlow Horns EarL EarR BodyGlow", Body=lambda a, z, c: z[1] < -.8, ForeL=lambda a, z, c: dull(c) and c[0] < 70, ForeR=lambda a, z, c: c[0] < 70, Head=lambda a, z, c: z[1] - a[1] < .8 and a[1] < -3.05)


def koala_crest(s):
    """ears with depth, claws of plates, one moon over its head"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="Lantern LanternGlow Dreams DreamsGlow Horns EarL EarR BodyGlow", lilac=(176, 158, 244), violet=(122, 98, 218), night=(52, 38, 132), milk=(244, 238, 255), shade=(150, 128, 216), gold=(246, 184, 58), nose=(46, 34, 106), claw=(40, 30, 96), horn=(206, 190, 240))
    light = (255, 226, 120)
    h = .115
    R = turn(y=16) @ turn(z=14) @ facing((0, -1, 0))
    o = A(2.02, -.70, 5.86)
    b = c.block("EarL", o, R, h).outline((-3 * h, 0), circle(1.12, spin=.5), "violet").outline((-2 * h, 2 * h), circle(1.04, spin=.5), "lilac")
    hole(b, (0, 9), circle(.70, (.02, .02), spin=.5)).outline((-1 * h, 0), circle(.70, (.02, .02), spin=.5), "shade").outline((-1 * h, h), circle(.52, (0, -.06), spin=.5), "milk")
    for y, z, w in ((-.34, -.52, .26), (.06, -.62, .30), (.44, -.50, .24)):    # tufts at its lower edge
        c.cuboid("EarL", o, R, (0, y - w / 2, z - .22), (2.9 * h, y + w / 2, z + .22), "milk")
    for x in (1, -1):
        c.spike("Horns", (.74 * x, -.80, 5.92), frame((.30 * x, .1, 1), (0, 1, 0)), 1.05, .54, 22, ("shade", "shade*1.1", "horn", "horn*1.05", "milk"), None, .9)
    for part, x, places in (("ForeL", 1, ((1.80, -1.54, 1.74), (2.14, -1.74, 1.44), (2.52, -1.68, 1.39), (2.88, -1.50, 1.40))), ("ForeR", -1, ((-2.06, -2.32, 2.00), (-1.70, -2.38, 1.95), (-1.33, -2.30, 1.96), (-1.02, -1.86, 2.10)))):
        for q in places:
            c.fang(part, A(q) + (0, .02, .06), turn(z=8 * x), .62, (.25, .30), lean=24, bend=15, tones=("claw", "claw*1.25", "claw*1.6", "horn"))
    b = moon(c.light("DreamsGlow", light, (0, -1.0, 7.30), facing((-.25, -1, 0)), .115), (-.33, .33), .80)
    moon(c.block("Dreams", (0, -1.0, 7.30), facing((-.25, -1, 0)), .115), (-.13, .13), .92, "gold", fat=.72)
    b = c.block("Head", (0, -2.70, 4.56), turn(x=-4), .085)              # the nose: a tall oval in steps, a light on it
    b.slab([(-.40, .22, -.42, .46), (-.32, .32, -.56, .58), (-.16, .39, -.64, .66), (.30, .39, -.64, .66)], .27, "nose").paint((-.17, .17), (-.48, -.3), (.10, .40), "nose*1.9")
    for x in (1, -1):
        c.cuboid("Head", (0, -2.70, 4.56), turn(x=-4), (.20 * x - .07, -.38, -.50), (.20 * x + .07, -.2, -.30), "14,8,34")
    for n in ("Lantern", "LanternGlow"):                    # what is left of its lamp lies behind the belt
        c.crumb(n, (0, .3, 2.4))
    F = facing((0, -1, .02))                                # the buckle of its belt: a moon on a plate of night
    c.block("Body", (0, -.93, 2.34), F, .075).outline((-.12, .10), circle(.56, spin=.5), "gold").outline((-.12, .15), circle(.46, spin=.5), "night")
    moon(c.light("BodyGlow", light, (0, -.93, 2.34), F, .075), (0, .21), .34)
    c.lay()
    c.twins("EarL")


PAINT["SlumberKoala"] = lambda s: (koala_coat(s), koala_crest(s))

# ---------------------------------------------------------------- BlossomSloth: moss in leaves, cherry blossoms on it
BARE["BlossomSloth"] = {}
DEEP, MOSS, LIME, PETAL = A(18, 92, 52), A(58, 164, 64), A(164, 222, 88), A(255, 150, 200)


def blossom_sloth(a):
    f = NOW["head"] = a.b.head
    look = unit(f.R @ A(.40, -.91, .06))
    NOW["eye"] = [f.at((.38 * s, -.80, .17)) for s in (1, -1)], look


ALL["BlossomSloth"] = blossom_sloth


def sloth_coat(s):
    f = NOW["head"]
    green = lambda c: c[:, 1] > 1.15 * c[:, 0]                                                                   # noqa: E731
    s.ground("Body|Arm.|Leg.|Fore.|Shin.", lambda q, d: ramp((q[:, 2] - .8) / 4.6, LIME * .82, LIME, LIME * .92), only=green)
    s.ground("Body", lambda q, d: ramp((q[:, 2] - 1.4) / 3.6, (240, 204, 150), (255, 240, 206)), only=lambda c: c[:, 0] > 1.02 * c[:, 1])
    s.ground("Head|Jaw", lambda q, d: ramp((q[:, 2] - 5.2) / 1.6, (244, 214, 160), (255, 246, 222)), only=lambda c: (c.mean(1) > 120) & (c[:, 0] < 1.5 * c[:, 2]))
    way = lambda q: q[:, 1] + .30 * (q[:, 2] - 3.3)                                                              # noqa: E731      how far to the back
    leaf = lambda lift, step, high: lambda q: way(q) - .10 - lift + teeth(q[:, 2], step, high, .30)      # noqa: E731
    s.mark("Body", leaf(.30, .92, .80), MOSS, .34, only=green)
    s.mark("Body", leaf(.72, .92, .78), DEEP, .34, only=green)
    hood = lambda q: (lambda p: p[:, 1] + .22 + .34 * np.clip(p[:, 2], 0, 1) - teeth(np.arctan2(p[:, 2], np.abs(p[:, 0])) + 9, .42, .26))((q - f.o) @ f.R / f.k)                 # noqa: E731
    def mask(q):                                            # the dark stripe of a sloth: round the eye and down the cheek, painted
        p = (q - f.o) @ f.R / f.k
        p = np.c_[np.abs(p[:, 0]), p[:, 1:]]
        t, far, _ = B.along([(.30, -.86, .20), (.44, -.78, .15), (.58, -.60, .04), (.68, -.36, -.12), (.72, -.10, -.30)])(p)
        return np.interp(t, (0, .25, .55, 1), (.13, .25, .20, .03)) - far
    s.mark("Head", mask, (74, 46, 60), .22, only=lambda c: c.mean(1) > 90)
    s.mark("Head", hood, lambda q: ramp((q[:, 2] - 5.6) / 1.6, DEEP, MOSS), .40)
    for tag, x, e, w in (("L", 1, (3.05, -.60, 5.15), (4.45, -.95, 5.95)), ("R", -1, (-2.75, -.20, 3.95), (-2.75, -1.10, 2.62))):
        t = B.along([(1.5 * x, -.32, 5.05), e])
        g = lambda q: np.arctan2(q[:, 1] + .4, (q[:, 2] - 4.6) if x < 0 else (q[:, 2] - 5.1)) + 9                  # noqa: E731, B023
        s.mark("Arm" + tag, lambda q: .52 - t(q)[0] * 1.0 + teeth(g(q), np.pi / 3, .40), MOSS, .32, only=green)        # noqa: B023
        s.mark("Arm" + tag, lambda q: .12 - t(q)[0] * 1.0 + teeth(g(q), np.pi / 3, .40), DEEP, .32, only=green)        # noqa: B023
    for x in (1, -1):                                       # a few large blossoms on the flanks, painted
        spots = [(.18, 4.35, .40, 10), (.98, 3.35, .34, 40), (.30, 2.95, .26, 70)]
        s.mark("Body", blooms(spots), PETAL, .18, side=beside(x))
        s.mark("Body", blooms(spots, core=.26), (255, 240, 170), .14, side=beside(x))


PAINT["BlossomSloth"] = sloth_coat

# ---------------------------------------------------------------- StaticHedgehog: a closed dome of needles, a bolt of lightning runs through it
BARE["StaticHedgehog"] = dict(cubes=dict(keep="Mane"))        # the bed of its needles
YS, ZS, WIDE, HIGH = (-1.9, -1.2, -.3, .8, 1.8, 2.5), (1.95, 2.2, 2.32, 2.15, 1.85, 1.6), (.84, 1.24, 1.45, 1.38, 1.08, .55), (.72, 1.04, 1.2, 1.08, .85, .45)


def static_hedgehog(a):
    U = fur()
    r = np.random.default_rng(6)
    f = NOW["head"] = a.b.head
    empty(a, "Mane", "ManeGlow")
    size = lambda y: [float(np.interp(y, YS, q)) for q in (WIDE, HIGH, ZS)]                                     # noqa: E731
    place = lambda y, g, k=1.0: A([size(y)[0] * k * 1.05 * np.sin(g), y, size(y)[2] + size(y)[1] * k * 1.05 * np.cos(g)])      # noqa: E731
    reach = np.radians(112)
    g = np.linspace(-reach, reach, 13)                      # the night-coloured hide under the needles: no gap shows skin
    add(a, "Mane", B.loft([A([*[place(y, q, k) for q in g], A([0, y, size(y)[2] - .1])]) for y, k in ((-1.98, .80), (-1.7, 1.0), (-1.0, 1.02), (0, 1.02), (1.0, 1.02), (1.9, 1.02), (2.5, 1.04), (2.78, .72))], [(38, 28, 92)] * 8))
    every, rows = [], np.arange(-1.92, 2.75, .285)
    for i, y in enumerate(rows):
        w, h, _ = size(y)
        n = int(round(reach * (w + h) / .315))
        for j in range(n):
            t = -1 + 2 * (j + .5 * (i % 2) + .25) / n
            q = reach * t
            if abs(t) > .62 and -2.0 < y < -.80 or abs(t) > .74 and 1.0 < y < 1.75:          # there the legs grow out
                continue
            o = unit(A([np.sin(q) / w, -.10 * (y < -1.5), np.cos(q) / h]))
            stand = np.radians(np.interp(y, (-1.9, -.6, 1.2, 2.7), (60, 52, 40, 22)) * (1 - .34 * t * t))
            d = unit(o * np.sin(stand) + A([0, 1, -.10 * t * t]) * np.cos(stand) + r.normal(size=3) * .025)
            long = np.interp(y, (-1.9, -1.2, -.2, 1.2, 2.7), (.78, 1.25, 1.62, 1.55, 1.05)) * (1 - .20 * t * t) * (1.0 + .10 * (-1) ** (i + j))
            bolt = False
            every.append([place(y, q) - o * .10, d, long, .175, bolt])
    for name in ("QuillFront", "QuillTop", "QuillBack", "QuillL", "QuillR"):               # sparks leave these points: the nearest needle that shines points there
        aim = A(tuple(a.b.emit[name]))
        q = min((q for q in every if len(q) == 5), key=lambda q: np.linalg.norm(q[0] + q[1] * q[2] - aim))
        q[4] = True
        q.append(True)
        a.b.emit[name] = type(a.b.emit[name])(q[0] + q[1] * q[2])

    def needle(p, d, long, w, bolt):
        k = r.uniform(.92, 1.08)
        up = (0, 0, 1) if abs(d[2]) < .95 else (0, 1, .1)
        x = unit(np.cross(d, up))
        y = np.cross(x, d)
        ring = lambda t, m: A([p + d * long * t + (x * np.cos(e) + y * np.sin(e)) * w * m for e in 2 * np.pi * np.arange(4) / 4])          # noqa: E731, B023
        tones = ((64, 46, 150), (118, 92, 232), (186, 168, 255)) if not bolt else ((120, 70, 60), (255, 176, 24), (255, 226, 60))
        q = B.loft([ring(0, .94), ring(.42, 1.0 if not bolt else 1.06), ring(1, .03)], [A(c) * k for c in tones], (False, False))
        add(a, "Mane", q, skin=False)                       # needles stay as clean as they are
        if bolt:                                            # its point shines
            s = B.loft([ring(.70, .62), ring(1.04, .02)], [(255, 232, 60)] * 2, (True, False))
            add(a, "ManeGlow", s, skin=False)
    add(a, "ManeGlow", B.loft([A([(0, .5, z), (.02, .5, z), (0, .52, z)]) for z in (2.0, 2.02)], [(255, 232, 60)] * 2), skin=False)       # its quills are laid on the finished body: hedgehog_quills()
    a.move("HeadGlow", by=f.R @ A(0, .6, -.1), size=.3)     # the line of light under the carved eye lies in the skull now
    n = "Head"
    for s in (1, -1):                                       # small round ears before the needles
        R = f.R @ np.diag((s, 1.0, 1.0)) @ V.turn(4, 18, -16)
        add(a, n, disc(f.at((.60 * s, -.16, .60)), R, .25 * f.k, .06 * f.k, ((104, 84, 206), (78, 60, 170), (52, 40, 120)), (255, 176, 168), n=24, bumps=0, high=0))


ALL["StaticHedgehog"] = static_hedgehog


def hedgehog_coat(s):
    dark = lambda c: (c[:, 2] > 1.12 * c[:, 0]) & (c.mean(1) > 66)                                               # noqa: E731      not its nose
    s.ground("Body|Leg..|Shin..|Head", lambda q, d: ramp((q[:, 2] - .6) / 2.2, (92, 74, 190), (62, 48, 146)), only=dark)
    f = NOW["head"]

    def hood(q):                                            # the dark of the needles comes down the brow in one jagged point
        p = (q - f.o) @ f.R / f.k
        return p[:, 1] + .62 + .5 * np.clip(p[:, 2] - .3, -.5, .5) - .30 * np.abs(p[:, 0]) - .55 * teeth(np.abs(p[:, 0]) + .10, .30, .55, .33)
    patch = lambda q: (lambda p: .37 - np.sqrt((np.abs(p[:, 0]) - .47) ** 2 + (1.15 * (p[:, 2] - .20)) ** 2 + (.5 * (p[:, 1] + .62)) ** 2))((q - f.o) @ f.R / f.k)          # noqa: E731
    s.mark("Head", patch, (66, 50, 152), .16, only=lambda c: (c[:, 0] > 1.05 * c[:, 2]) & (c.mean(1) > 120) & (c[:, 1] > .72 * c[:, 0]))      # the dark round the eyes in one clean field
    s.mark("Head", hood, (66, 50, 152), .16, only=lambda c: (c[:, 0] > 1.05 * c[:, 2]) & (c.mean(1) > 120) & (c[:, 1] > .80 * c[:, 0]))
    s.ground("Body|Leg..|Shin..|Head|Jaw", lambda q, d: ramp((q[:, 2] - .2) / 2.4, (246, 204, 158), (255, 238, 204)), only=lambda c: (c[:, 0] > 1.05 * c[:, 2]) & (c[:, 0] < 1.55 * c[:, 2]) & (c[:, 1] > .80 * c[:, 0]))


def hedgehog_quills(s):
    """four rows of broad stepped blades that overlap like roof tiles from the brow to the tail; the third row is gold with a core of light, one band from side to side"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="ManeGlow", night=(58, 42, 142), violet=(122, 98, 238), pale=(146, 124, 252), gilt=(240, 152, 18), gold=(255, 190, 34))
    size = lambda y: [float(np.interp(y, YS, q)) for q in (WIDE, HIGH, ZS)]                                     # noqa: E731
    for row, (y, n, half, long, wide, lift) in enumerate(((-1.55, 7, 74, 1.90, .80, .66), (-.70, 8, 96, 2.25, .94, .56), (.25, 9, 104, 2.25, .96, .46), (1.15, 8, 96, 1.95, .94, .38), (1.95, 7, 88, 1.45, .80, .30))):
        w, h, z = size(y)
        for j, g in enumerate(np.radians(np.linspace(-half, half, n) + 0)):
            out = unit(A([np.sin(g) / w, 0, np.cos(g) / h]))
            p = A([w * 1.02 * np.sin(g), y, z + h * 1.02 * np.cos(g)])
            side = abs(j - (n - 1) / 2)
            bolt = row == 2                                 # one clear band of gold from side to side
            L = long * (1 - .10 * side / (n / 2))
            c.tiles("Mane", [[(p, out, (.10 * np.sin(g), 1, 0))]], L, wide, lift, tones=("gilt", "gold") if bolt else ("night", "violet"), glow="ManeGlow" if bolt else None, bands=() if bolt else ((.74, 1.1, "pale"),), sink=.16, h=c.h * 1.35, thick=(1, 2, 2))
    f = NOW["head"]                                         # they begin over the brow
    for y, xs, long, lift in ((-.28, (-.26, .26), .95, .62), (.10, (-.46, 0, .46), 1.15, .52)):
        rows = [[(c.hit(f.at((x, y, 0)), f.R @ A([0, 0, 1.0]), "Head"), f.R @ unit(A([x * .9, 0, 1])), f.R @ A([x * .2, 1, 0])) for x in xs]]
        c.tiles("Head", rows, long * f.k, .46 * f.k, lift, tones=("night", "violet"), bands=((.80, 1.1, "pale"),))
    for t, o in (("FL", 1), ("HR", -1)):                    # its broken chains: three square links of iron
        q = A(CHAIN[t]) + A(s.o.LEGS[t][1]) * .28 + A(s.o.LEGS[t][2]) * .72
        c.chain("Shin" + t, q, .42, .32, .10, ("132,144,178", "206,216,240"))
    c.lay()


CHAIN = dict(FL=((.58, .02, -.04), (.84, .02, -.34), (.92, -.22, -.62), (.86, -.66, -.66), (.70, -1.08, -.66)), HR=((-.52, 0, -.02), (-.72, .02, -.32), (-.76, .10, -.62)))


def hedgehog_paint(s):
    hedgehog_coat(s)
    hedgehog_quills(s)


PAINT["StaticHedgehog"] = hedgehog_paint

# ---------------------------------------------------------------- RunetailSquirrel: flames of autumn, a white belly, a tail in one clean piece
BARE["RunetailSquirrel"] = dict(crisp=1)
WINE, RUSTY, AUTUMN, HONEY, CREAM = A(126, 30, 18), A(206, 66, 20), A(242, 112, 30), A(255, 186, 84), A(255, 242, 214)
red = lambda c: (c[:, 0] > 1.5 * c[:, 2]) & (c[:, 0] > 90)                                                       # noqa: E731


def runetail_squirrel(a):
    NOW["head"] = a.b.head
    for n in ("HeadGlow", "LegFLGlow", "LegFRGlow", "LegHLGlow", "LegHRGlow", "LegFL", "LegFR", "LegHL", "LegHR"):          # its leaves of light stand on the plates of the coat, not in them
        p = a.parts[n]
        light = range(len(p.verts)) if n.endswith("Glow") else {i for j, f in enumerate(p.faces) if (lambda c: c[0] > 200 and c[1] > 130 and c[2] < 130 and c[1] > .66 * c[0])(np.reshape(p.cols[j], (-1, 3)).mean(0)) for i in f}
        for i in light:
            v = p.verts[i]
            v[0] += (.045 if n == "HeadGlow" else .06) * np.sign(v[0])


ALL["RunetailSquirrel"] = runetail_squirrel


def squirrel_coat(s):
    s.ground("Body|Neck|Leg..", lambda q, _: ramp((q[:, 2] - 1.3) / 2.2, HONEY, AUTUMN, RUSTY), only=red)
    top = lambda y: np.interp(y, (-3.0, -2.2, -1.4, -.6, .5, 1.5, 2.2), (4.0, 3.7, 3.36, 3.44, 3.62, 3.88, 3.6))        # noqa: E731
    s.mark("Body|Neck|Leg..", lambda q: q[:, 2] - top(q[:, 1]) + .30 + .20 * np.abs(q[:, 0]) + teeth(q[:, 1], .62, .42, .75), WINE, .26, only=red)
    low = lambda y: np.interp(y, (-3.0, -2.2, -1.4, -.6, .5, 1.5, 2.2), (3.4, 2.95, 2.35, 2.18, 2.62, 2.78, 2.9))       # noqa: E731
    s.mark("Body|Neck", lambda q: low(q[:, 1]) - q[:, 2] - teeth(q[:, 1] + .2, .55, .12), CREAM, .26, only=red)


MINTY = (120, 255, 170)
LEAF = ((0, .07), (.12, .20), (.30, .44), (.50, .50), (.68, .38), (.84, .20), (1, .07))
HAIR["RunetailSquirrel"] = lambda done: _crest.bald(done, "Tail Tail2 Tail3 TailGlow Tail2Glow Tail3Glow Stones StonesGlow", Head=lambda a, z, c: z[2] > 5, HeadGlow=lambda a, z, c: z[2] > 5)


def squirrel_crest(s):
    """a brush of round rings with a white tip, light in every third groove, one rune on each side; antlers of blocks with two leaves each"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="Tail Tail2 Tail3 TailGlow Tail2Glow Tail3Glow Stones StonesGlow", cream=(255, 244, 220), wood=(140, 78, 50), leaf=(38, 180, 96), deepleaf=(14, 104, 62), stone=(116, 126, 164), bed=(70, 16, 22))
    # a brush: 14 round rings along an S that rises over the back and curls out at its top. (place, half width); the hinges of Tail2 and Tail3 lie on two ends of rings
    P_ = [((0, 2.05, 3.05), .46), ((.06, 2.95, 2.95), .78), ((.36, 3.82, 3.85), 1.08), ((.58, 4.05, 5.45), 1.32), ((.02, 3.38, 7.10), 1.44), ((-.56, 2.93, 8.78), 1.20),
          ((-.26, 3.14, 9.46), 1.09), ((.38, 3.86, 9.80), 1.04), ((1.26, 4.66, 9.62), 1.02), ((2.14, 4.86, 9.02), .88), ((2.76, 4.36, 8.24), .48)]
    L = _crest.Line([(*p, w, w * .94) for p, w in P_], lambda u: A(0, min(1, u * 5), -max(0, 1 - u * 5)))
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L.p[:, :3], axis=0), axis=1))]                              # equal steps along it: rings of one length in each part
    of = lambda s: np.interp(s, np.linspace(0, 1, 400), far)                                                    # noqa: E731
    ends = [0, L.mark[3], L.mark[5], 1]
    at = np.interp(np.concatenate([np.linspace(of(a), of(z), n + 1)[k > 0:] for k, (a, z, n) in enumerate(zip(ends, ends[1:], (4, 4, 6)))]), far, np.linspace(0, 1, 400))
    hue = lambda i: "cream" if i > 8 else ",".join("%d" % np.interp(i, (0, 2, 5, 7, 8), q) for q in ((132, 176, 226, 244, 250), (30, 46, 88, 118, 146), (18, 18, 24, 30, 46)))      # noqa: E731
    for i, (a, z) in enumerate(zip(at, at[1:])):
        n = "Tail" + ("" if i < 4 else "2" if i < 8 else "3")
        (o, R, w, t), (o1, R1, w1, t1) = L.at(a), L.at(z)
        c.ring(n, (o, R, w * .97, t * .97), (o1, R1, w1 * 1.04, t1 * 1.04), hue(i), core=(n + "Glow", MINTY) if i % 3 == 0 and i else hue(i) + "*.62", edge=None, rc=.95, h=max(.12, w / 7.5), dull=.84, shine=.12)
        if i in (3, 7):                                     # in the joint a ball of the same colour: it looks the same however the next part turns
            c.block(n, o1, R1, w1 / 7.5).egg((0, 0, 0), (w1 * .89, w1 * .89, t1 * .89), hue(i + 1), power=2.2)
    c.block("Tail3", o1, R1, .12).egg((0, 0, 0), (w1 * 1.04, w1, t1 * 1.04), "cream", power=2.4)
    o, R, w, _ = L.at((at[5] + at[6]) / 2)
    for e in (1, -1):                                       # one rune on each side: a leaf of light in a dark bed
        F = facing(R[:, 0] * e, R[:, 1])
        leaf = A([(y * k, u) for k, U in ((1, LEAF), (-1, LEAF[::-1])) for u, y in U]) - (0, .5)
        c.block("Tail2", o + F[:, 0] * w, F, .10).outline((-.5, .12), leaf * (1.05, 1.62), "bed")
        c.light("Tail2Glow", MINTY, o + F[:, 0] * w, F, .10).outline((-.5, .22), leaf * (.62, 1.22), "light")
    for x in (1, -1):                                       # antlers: a stem in four steps, a twig, two broad leaves
        c.horn("Head", _crest.Line([(.62 * x, -2.42, 4.20, .19), (.80 * x, -2.30, 5.2, .17), (1.12 * x, -2.05, 6.2, .15), (1.62 * x, -2.05, 7.2, .12)], (0, 1, 0)), 5, ("wood*.8", "wood*1.15"), .3)
        c.horn("Head", _crest.Line([(1.00 * x, -2.12, 5.85, .12), (1.45 * x, -2.00, 6.15, .11), (1.80 * x, -1.95, 6.35, .10)], (0, 1, 0)), 2, ("wood", "wood*1.1"), .2)
        for q, d, l_, w in (((1.62, -2.05, 7.25), (.35, .0, 1), 1.45, 1.0), ((1.85, -1.95, 6.35), (.9, .1, .35), 1.15, .84)):
            q, d = A(q) * (x, 1, 1), unit(A(d) * (x, 1, 1))
            leaf = lambda k, a=0.0, z=1.0: [(a + (z - a) * u, y * w * k * e) for e, U in ((1, LEAF), (-1, LEAF[::-1])) for u, y in U]      # noqa: E731, B023
            c.drape("Head", [q - d * .12, q + d * l_ * .5 + (0, -.05, 0), q + d * l_], (0, -1, .12), [(1.1, leaf(1), "deepleaf"), (1.9, leaf(.66, .06, .90), "leaf"), (2.6, leaf(.20, .12, .72), "HeadGlow")])
    for q, k in (((2.75, 2.3, 6.3), 1.0), ((-2.6, 3.7, 5.2), .9)):          # two rune stones are left
        c.cuboid("Stones", q, turn(z=20), A(-.26, -.22, -.55) * k, A(.26, .22, .40) * k, "stone")
        c.cuboid("Stones", q, turn(z=20), A(-.17, -.14, -.78) * k, A(.17, .14, .66) * k, "stone*1.15")
        c.cuboid("StonesGlow", q, turn(z=20), A(-.31, -.27, -.13) * k, A(.31, .27, .05) * k, "fire", MINTY)
    c.lay()


PAINT["RunetailSquirrel"] = lambda s: (squirrel_coat(s), squirrel_crest(s))

# ---------------------------------------------------------------- TidepoolPlatypus: waves
BARE["TidepoolPlatypus"] = dict(crisp=1)
ABYSS, TIDE, SURF, SAND = A(10, 66, 156), A(26, 138, 226), A(126, 216, 252), A(255, 240, 206)
blue = lambda c: c[:, 2] > 1.25 * c[:, 0]                                                                        # noqa: E731


SHANKS = dict(FL=((1.55, -1.15, 1.62), (1.55, -1.85, .82)), FR=((-1.55, -.70, 1.62), (-1.52, -1.05, .82)), HL=((1.50, .95, 1.55), (1.45, 1.90, .88)), HR=((-1.50, 1.10, 1.55), (-1.45, 2.10, .88)))


def tidepool_platypus(a):
    U = fur()
    NOW["head"] = a.b.head
    for tag, (k, w) in SHANKS.items():                      # cuffs that follow the leg: the old ones had been square trays
        k, w = A(k), A(w)
        U.newcuffs(a, "Shin" + tag, [k, w, w * 1.3 - k * .3], .34, .66, (26, 62, 158), (246, 194, 66), keep=(80, 44, 20) if tag[0] == "F" else (), on=["Shin" + tag, "Leg" + tag], most=.9, up=(0, -.6, 1), out=.11)
    for tag, x, y in (("L", 1, 1.90), ("R", -1, 2.10)):     # the spur on the heel: one clean horn out of its bed, its end shines
        q = [A(1.45 * x, y, .88) + v for v in A([(.02 * x, .10, .04), (.44 * x, .56, .14), (.66 * x, 1.06, .50), (.60 * x, 1.40, .98)])]
        add(a, "ShinH" + tag, *B.claw(q, .20, (255, 226, 160), (200, 96, 24), (0, 0, 1), m=9), skin=False)
        c = V.curve(q, 41)
        empty(a, "ShinH" + tag + "Glow")
        d, e = unit(c[40] - c[30]), A(x, 0, 0)
        ring = lambda i, r: A([c[i] + (e * np.cos(g_) + np.cross(d, e) * np.sin(g_)) * r for g_ in 2 * np.pi * np.arange(6) / 6])          # noqa: E731, B023
        add(a, "ShinH" + tag + "Glow", B.loft([ring(27, .115), ring(31, .125), ring(36, .082), c[40] + d * .06 + (ring(40, .01) - c[40])], [(255, 236, 130)] * 4), skin=False)


ALL["TidepoolPlatypus"] = tidepool_platypus


def platypus_coat(s):
    f = NOW["head"]
    s.ground("Body|Leg..|Shin..|Tail|Head", lambda q, _: ramp((q[:, 2] - 1.5) / 2.6, SURF * .9, TIDE, TIDE), only=blue)
    wave = lambda q, step, high, ph=0.0: high * (lambda u: np.where(u < .78, (u / .78) ** 2, 1 - ((u - .78) / .22)))(((q[:, 1] / step + ph) % 1))                     # noqa: E731      each crest leans over to the back
    spine = lambda y: np.interp(y, (-2.2, -1.2, 0, 1.2, 2.1, 3.0, 3.6), (3.6, 3.8, 4.1, 3.85, 3.4, 3.1, 3.2))      # noqa: E731
    s.mark("Body|Leg..|Tail", lambda q: q[:, 2] - spine(q[:, 1]) + .88 + wave(q, .98, .50), SURF * 1.04, .24, only=blue)      # a line of foam, then the deep water
    s.mark("Body|Leg..|Tail", lambda q: q[:, 2] - spine(q[:, 1]) + .74 + wave(q, .98, .50), ABYSS, .24, only=blue)
    s.mark("Body", lambda q: 2.12 + .10 * np.abs(q[:, 1]) - q[:, 2] - .16 * np.abs(np.sin(q[:, 1] * 3.2)), SAND, .28, only=blue)


HAIR["TidepoolPlatypus"] = lambda done: _crest.bald(done, "BodyGlow PoolGlow Tail2 Tail2Glow", Head=lambda a, z, c: c[0] > 200 and a[1] < -3.8 or z[1] < -3.4 and c[0] < 60 or a[1] < -4.8, Body=lambda a, z, c: a[2] > 3.3 or c[0] > 200)


def platypus_crest(s):
    """a pool of blocks with water of light and one coral, a bill of plates, a tail of golden bands"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="BodyGlow PoolGlow Tail2 Tail2Glow", gold=(255, 172, 44), amber=(232, 118, 26), bill=(255, 164, 50), ridge=(240, 104, 28), stone=(132, 146, 186), slate=(100, 112, 156), coral=(250, 92, 92), bed=(16, 34, 92), pale=(255, 238, 206), sand=(255, 226, 170))
    water = (255, 236, 130)
    b = c.light("BodyGlow", water, (0, .30, 0), FLAT, .16)
    b.outline((3.7, 4.22), circle(1.12, ry=1.28, spin=.5), "light")
    for i, (g, r, hi) in enumerate(((-90, .50, 4.50), (-50, .36, 4.42), (-12, .50, 4.92), (30, .40, 4.52), (70, .50, 4.80), (112, .40, 4.50), (150, .50, 5.10), (194, .40, 4.56), (232, .44, 4.66))):
        q, T = A(np.cos(np.radians(g)) * 1.14, .30 + np.sin(np.radians(g)) * 1.30, 0), turn(z=g + 90 + (7 if i % 2 else -7))
        c.cuboid("Body", q, T, (-r * 1.15, -.34, 3.6), (r * 1.15, .30, hi - .40), "slate" if i % 2 else "stone*.92")
        c.cuboid("Body", q, T, (-r * .8, -.24, 3.7), (r * .8, .22, hi - .2), "stone" if i % 2 else "stone*1.12")
    # one coral
    c.horn("Body", _crest.Line([(.66, .86, 4.1, .17), (.74, .90, 4.85, .15), (.94, .94, 5.55, .12)], (0, 1, 0)), 4, ("coral*.8", "coral*1.15"), .18)
    c.horn("Body", _crest.Line([(.74, .90, 4.80, .11), (.36, .90, 5.10, .10), (.26, .88, 5.45, .09)], (0, 1, 0)), 3, ("coral", "coral*1.15"), .14)
    c.light("PoolGlow", water, (-.30, -.05, 5.36), facing((.35, -1, 0)), .10).outline((-.15, .15), star(.58, .50, 5), "light")            # one star hovers over it
    # the bill: a broad flat mass in few steps, a ridge down its middle
    T = turn(x=3)
    b = c.block("Head", (0, -3.05, 3.06), T, .12)
    b.slab([(-2.62, .84, -.44, -.22), (-2.36, 1.14, -.44, -.12), (-1.95, 1.34, -.44, -.04), (-1.2, 1.28, -.44, .02), (-.72, 1.02, -.42, .08), (-.55, .40, -.40, .20), (.1, .34, -.40, .42)], .24, "bill")
    b.slab([(-2.68, .92, -.58, -.36), (-2.0, 1.46, -.58, -.36), (-1.2, 1.40, -.58, -.36), (-.6, 1.06, -.56, -.34)], .24, "pale")
    b.slab([(-1.80, .20, -.1, .14), (-.9, .22, -.1, .24), (-.4, .24, 0, .40), (.35, .24, .2, .66)], .01, "ridge")
    for x in (1, -1):
        c.cuboid("Head", (0, -3.05, 3.06), T, (.46 * x - .15, -1.74, -.1), (.46 * x + .15, -1.42, .10), "45,22,30")
    # the tail: a sheet that bends forward, golden bands across it, light between them
    L = [(0, 4.55, 4.05), (0, 4.75, 5.1), (0, 4.35, 6.25), (0, 3.55, 7.32), (0, 3.1, 7.73)]
    half = lambda u: np.interp(u, (0, .16, .42, .68, .86, .95, 1), (.46, .86, 1.42, 1.50, 1.18, .80, .40))                # noqa: E731
    u = np.linspace(0, 1, 25)
    edge = [(a, half(a) + (.26 if int(a * 9.99) % 2 and a > .15 else 0)) for a in u]
    out = lambda e, k=1.0, less=0.0: [(a, (w - less) * k) for a, w in e] + [(a, -(w - less) * k) for a, w in e[::-1]]        # noqa: E731
    base = [(a, half(a)) for a in np.linspace(.02, .97, 25)]
    bands = []
    for i, (a, z) in enumerate(((.05, .19), (.225, .385), (.42, .58), (.615, .765), (.80, .93))):
        w0, w1 = half(a) - .16, half(z) - .16
        for y0, y1 in ((.05, 1.0), (-1.0, -.05)):
            bands.append((4.0, [(a, w0 * y0), (a + .03, w0 * y1), (z, w1 * y1), (z - .03, w1 * y0)] if y0 > 0 else [(a + .03, w0 * y0), (a, w0 * y1), (z - .03, w1 * y1), (z, w1 * y0)], "gold" if i % 2 else "amber*1.12"))
    c.drape("Tail2", L, (0, 1, .2), [(1.6, out(edge), "amber"), (2.0, out(base), "bed"), *bands, (2.8, out(base, 1, .12), "Tail2Glow")], h=.115)
    c.lay()


PAINT["TidepoolPlatypus"] = lambda s: (platypus_coat(s), platypus_crest(s))

# ---------------------------------------------------------------- MoonRabbit: the moon as it grows
BARE["MoonRabbit"] = {}
SNOW, PEARL, DUSK, INK = A(250, 252, 255), A(214, 224, 252), A(140, 160, 236), A(40, 66, 190)


def moon_rabbit(a):
    NOW["head"] = a.b.head


ALL["MoonRabbit"] = moon_rabbit


def moon_coat(s):
    pale = lambda c: (c.min(1) > 90) & (c[:, 2] < 1.6 * c[:, 0])                                                 # noqa: E731
    s.ground("Body|Arm.|Leg.|Fore.|Shin.", lambda q, _: ramp((-q[:, 1] * .55 + .30 * (q[:, 2] - 3) + 1.0) / 2.0, PEARL, SNOW, SNOW), only=pale)
    s.ground("Head|Jaw", lambda q, _: ramp((q[:, 2] - 5.0) / 1.6, SNOW, SNOW, PEARL), only=pale)
    s.mark("Body", lambda q: q[:, 1] - .10 - .5 * np.abs(q[:, 0]) - scallops(q[:, 2], .50, .22), lambda q: ramp((q[:, 2] - 2.4) / 2.6, DUSK, INK), .26, only=pale)      # the night down its back
    s.mark("Leg.", lambda q: q[:, 1] + .55 * (q[:, 2] - 2.4) - .34 - scallops(q[:, 2] - .4 * q[:, 1], .50, .16), DUSK, .24, only=pale)
    s.mark("Fore.", lambda q: q[:, 1] + .10 - scallops(q[:, 2], .4, .12), DUSK, .24, only=pale)


HAIR["MoonRabbit"] = lambda done: _crest.bald(done, "BodyGlow ForeRGlow EarL EarR EarLGlow Scarf Tail", Body=lambda a, z, c: dull(c), ShinL=lambda a, z, c: c[2] < c[0], ShinR=lambda a, z, c: c[2] < c[0], ArmL=lambda a, z, c: dull(c),
                                       ArmR=lambda a, z, c: dull(c), ForeL=lambda a, z, c: c[2] < c[0] or c[2] > 150 and c[0] < 100, ForeR=lambda a, z, c: dull(c), Head=lambda a, z, c: z[2] > 7)


def rabbit_crest(s):
    """ears straight and thick, armour of plates with golden edges, a hammer of plates with a moon of light"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="BodyGlow ForeRGlow EarL EarR EarLGlow Scarf Tail", h=.10, blue=(44, 88, 220), deepblue=(26, 48, 150), sky=(96, 160, 250), gold=(255, 190, 62), snow=(250, 252, 255), pearl=(206, 218, 250), bed=(18, 26, 84), steel=(150, 176, 232))
    light = (255, 224, 100)
    P = lambda k, w=1.0: [(0, y * w) for y in ()] or [(y * w, z) for y, z in ((-.30, 0), (.30, 0), (.46, .9), (.52, 1.9), (.42, 2.8), (.22, 3.45), (.10, 3.78 * k), (-.10, 3.78 * k), (-.22, 3.45), (-.42, 2.8), (-.52, 1.9), (-.46, .9))]      # noqa: E731
    for x, n, k, d in ((1, "EarL", 1.0, (.20, .06, 1)), (-1, "EarR", .93, (-.20, .34, 1))):
        R = turn(z=-10 * x) @ facing((0, -1, 0))
        z = unit(A(d))
        R = np.stack([unit(R[:, 0] - z * (R[:, 0] @ z)), np.cross(z, unit(R[:, 0] - z * (R[:, 0] @ z))), z], 1)
        b = c.block(n, (.46 * x, -.52, 6.42), R, .11)
        b.outline((-.26, .02), P(k), "snow").outline((-.12, .14), P(k, 1.12), "gold").outline((-.26, .02), P(k, .9), "snow")
        b.outline((0, .24), [(y * .72, .30 + q * .86) for y, q in P(k)], "blue").outline((0, .34), [(y * .30, .75 + q * .62) for y, q in P(k)], "sky")
    T = turn(x=20)                                          # the helmet: three plates and a golden ridge
    o = A(0, -1.20, 6.52)
    c.cuboid("Head", o, T, (-.86, -.62, -.12), (.86, .66, .20), "blue")
    c.cuboid("Head", o, T, (-.62, -.50, .10), (.62, .56, .36), "blue*1.16")
    c.cuboid("Head", o, T, (-.90, -.70, -.06), (.90, -.56, .12), "gold")
    c.cuboid("Head", o, T, (-.12, -.86, -.06), (.12, .60, .54), "gold")
    c.cuboid("Head", o, T, (-.13, -.10, .5), (.13, .76, .76), "gold*1.1")
    # the breast, two plates below it, the belt, four hanging plates
    F = facing((0, -1, .10))
    b = c.block("Body", (0, -1.02, 4.32), F, .10)
    b.outline((-.2, .16), [(-.62, .78), (.62, .78), (.98, .44), (.98, -.12), (.56, -.62), (-.56, -.62), (-.98, -.12), (-.98, .44)], "gold").outline((-.2, .28), [(-.54, .66), (.54, .66), (.84, .38), (.84, -.08), (.48, -.50), (-.48, -.50), (-.84, -.08), (-.84, .38)], "blue")
    moon(c.light("BodyGlow", light, (0, -1.02, 4.34), F, .075), (0, .37), .42)
    for z, w in ((3.56, .82), (3.30, .90)):
        c.cuboid("Body", (0, -.90, z), F, (-.2, -w, -.13), (.16, w, .12), "deepblue" if z > 3.4 else "blue")
    c.cuboid("Body", (0, .08, 3.06), np.eye(3), (-1.12, -1.10, -.13), (1.12, .98, .13), "gold")
    c.cuboid("Body", (0, -1.10, 3.06), F, (-.1, -.24, -.24), (.16, .24, .24), "gold*1.1")
    for o_, out, w, l_ in (((.86, -1.34, 2.50), (.30, -1, .30), .78, 1.10), ((-.80, -1.02, 2.50), (-.25, -1, .12), .78, 1.10), ((1.78, .10, 2.55), (1, 0, .16), .84, 1.10), ((-1.72, .10, 2.55), (-1, 0, .16), .84, 1.10), ((.62, 1.06, 2.55), (.1, 1, .1), .72, 1.0), ((-.66, 1.10, 2.55), (-.1, 1, .1), .72, 1.0)):
        c.shield("Body", o_, out, w, l_)
    for x, n, y in ((1, "ShinL", -1.50), (-1, "ShinR", -.84)):
        c.shield(n, (1.10 * x, y, 1.42), (0, -1, -.42), .74, 1.20)
    for x, n in ((1, "ArmL"), (-1, "ArmR")):
        pauldron(c, n, x, (1.46 * x, -.10, 4.62), 1.14, .92, .78, h=.10)
    a, z = A(2.42, .16, 3.92), A(2.04, -1.02, 3.84)
    L = _crest.Line([(*a, .74), (*(a * .5 + z * .5), .72), (*z, .64)])
    c.rings("ForeL", L, (0, .16, .84, 1), lambda i: "gold" if i != 1 else "blue", core=None, gap=0, edge=None, dull=.86, shine=.1)
    a, z = A(-2.56, .10, 4.05), A(-3.00, -.55, 2.9)
    L = _crest.Line([(*a, .80), (*z, .70)])
    c.rings("ForeR", L, (0, .16, .78, 1), lambda i: "gold" if i != 1 else "blue", core=None, gap=0, edge=None, dull=.86, shine=.1)
    # the hammer: a drum of plates
    d, o = unit(A(1.10, -3.22, .53)), A(-3.32, -1.12, 1.88)
    R = np.stack([*(lambda x: (x, d, np.cross(x, d)))(unit(np.cross(d, UP)))], 1)
    st = [(o + d * t, R, r, r) for t, r in ((-1.62, 1.16), (-1.30, 1.34), (-.80, 1.34), (.80, 1.24), (1.30, 1.34), (1.62, 1.34))]
    st = [(o + d * t, R, r, r) for t, r in ((-1.60, 1.22), (-.98, 1.36), (.98, 1.20), (1.60, 1.40))]
    c.ring("ForeR", st[0], st[1], "gold", core=None, gap=0, edge=None, rc=.9)
    c.ring("ForeR", st[1][:2] + (1.18, 1.18), st[2][:2] + (1.18, 1.18), "blue", core=None, gap=0, edge=None, rc=.9, dull=.9, shine=.05)
    c.ring("ForeR", st[2][:2] + (1.32, 1.32), st[3], "gold", core=None, gap=0, edge=None, rc=.9)
    for t in (-.52, .52):
        c.ring("ForeR", (o + d * (t - .13), R, 1.27, 1.27), (o + d * (t + .13), R, 1.27, 1.27), "sky", core=None, gap=0, edge=None, rc=.9, dull=1)
    for e, t in ((1, 1.60), (-1, -1.60)):
        F = facing(d * e)
        c.block("ForeR", o + d * t, F, .12).outline((-.1, .12), circle(1.02, n=8, spin=.5), "deepblue")
        moon(c.light("ForeRGlow", light, o + d * t, F, .12), (0, .24), .84, turn_=70)
    # a scarf in one band, the scut
    up = [(.2, 0, 1), (.4, -.2, .8), (.5, 0, .8), (.3, .1, .9)]
    band = [(0, -.36), (0, .36), (.86, .42), (.93, .24), (.86, 0), (1, -.2), (.98, -.46)]
    c.drape("Scarf", [(-.05, .70, 5.30), (.25, 1.5, 5.45), (.85, 2.35, 5.0), (1.50, 3.15, 5.25)], up, [(1, band, "blue")], [([(-1, .26), (2, .26), (2, 1), (-1, 1)], "gold"), ([(-1, -1), (2, -1), (2, -.28), (-1, -.28)], "gold")], h=.12)
    c.cuboid("Scarf", (-.05, .74, 5.28), turn(x=20), (-.28, -.18, -.3), (.28, .2, .3), "gold")
    ball(c, "Tail", (0, 1.20, 3.32), .54, "snow", h=.12)
    c.lay()


PAINT["MoonRabbit"] = lambda s: (moon_coat(s), rabbit_crest(s))

# ---------------------------------------------------------------- WindBunny: gusts of wind
BARE["WindBunny"] = {}
STORMY, MINT, FOAM, FROST = A(14, 78, 122), A(56, 210, 180), A(166, 250, 224), A(236, 252, 250)


def wind_bunny(a):
    NOW["head"] = a.b.head
    for tag, e, w in (("FL", (1.44, -.62, 2.72), (1.34, -1.62, 2.72)), ("FR", (-1.46, -.42, 2.62), (-1.22, -1.36, 2.18))):      # the wraps of a boxer follow the arm: they had been square frames
        e, w = A(e), A(w)
        for u0, u1 in ((.14, .38), (.42, .66)):
            fur().newcuffs(a, "Shin" + tag, [e, w, w * 1.3 - e * .3], u0, u1, (236, 246, 252), (255, 132, 186), keep=(), on=["Shin" + tag, "Leg" + tag], most=.7, up=(0, 0, 1), out=.10)


ALL["WindBunny"] = wind_bunny


def wind_coat(s):
    mint = lambda c: (c[:, 1] > 1.35 * c[:, 0]) & (c[:, 1] > 1.02 * c[:, 2])                                     # noqa: E731
    s.ground("Body|Leg..|Shin..|Head|Jaw", lambda q, _: ramp((q[:, 2] - .6) / 3.4, FOAM, MINT, MINT), only=mint)
    spine = lambda y: np.interp(y, (-1.3, -.9, -.45, .1, .65, 1.2, 1.7), (4.95, 4.6, 4.32, 3.86, 3.52, 3.0, 2.5))      # noqa: E731
    s.mark("Body|Leg..", lambda q: q[:, 2] - spine(q[:, 1]) + .52 + .14 * np.sin(q[:, 1] * 3.4) - .55 * np.clip(.45 - q[:, 1], 0, 1) * np.abs(q[:, 0]), lambda q: ramp((q[:, 2] - 2.2) / 2.2, STORMY * 1.25, STORMY), .26, only=mint)
    for x in (1, -1):                                       # gusts that roll in on the haunches
        lines = [([(-.40, 2.20), (-.02, 2.44), (.55, 2.52), (1.00, 2.22), (1.04, 1.82)], .12)]
        s.mark("LegH.", B.Skin.strokes(lines), FROST, .12, side=beside(x, .05))


    snow = lambda c: (c.min(1) > 110) & (c[:, 1] < 1.3 * c[:, 0])                                                # noqa: E731
    s.ground("Body", lambda q, _: ramp((q[:, 2] - 2.0) / 1.6, FOAM * .97, FROST, FROST), only=snow)
    s.mark("Body", lambda q: np.abs(q[:, 0]) - np.interp(q[:, 2], (1.9, 2.6, 3.4, 4.1), (.10, .52, .74, .60)) + teeth(q[:, 2] + .3 * np.abs(q[:, 0]), .46, .20, .3), MINT, .20, only=snow)       # a pointed bib, not a white door


HAIR["WindBunny"] = lambda done: _crest.bald(done, "HeadGlow EarL EarR Scarf Tail", Head=lambda a, z, c: z[2] > 5.5, Body=lambda a, z, c: c[1] < 160 and a[2] > 3.5)


def bunny_crest(s):
    """one clear pair of horns with tips of light, ears of plates, one thick scarf that blows back"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="HeadGlow EarL EarR Scarf Tail", h=.10, storm=(16, 84, 132), deepstorm=(12, 54, 96), mint=(56, 214, 184), foam=(166, 250, 224), pink=(236, 40, 116), rose=(255, 132, 180), snow=(240, 252, 252), gold=(255, 190, 62), blush=(255, 150, 196))
    glow = ("HeadGlow", (255, 128, 190))
    for x in (1, -1):
        L = _crest.Line([(.42 * x, -1.75, 5.05, .33), (.82 * x, -1.70, 5.70, .30), (1.42 * x, -1.62, 6.28, .26), (1.98 * x, -1.72, 6.75, .20)], (0, -1, .3))
        c.horn("Head", L, 6, lambda i: "deepstorm" if i < 2 else "storm" if i < 5 else "storm*1.3", .05, core=None)
        o, R, w, t = L.at(1)
        F = np.stack([R[:, 0], R[:, 2], -R[:, 1]], 1)
        F = frame(F[:, 2] * -1 if F[2, 2] < 0 else F[:, 2], (0, 1, 0))
        c.tine("Head", glow, o - F[:, 2] * .1, F, 1.33, .44, ("storm*1.2", "storm*1.3", "storm*1.4"), 24, .20)
        c.tine("Head", glow, (.86 * x, -1.85, 5.75), frame((.30 * x, -.62, 1), (0, 1, 0)), 1.10, .36, ("storm", "storm*1.15", "storm*1.3"), -10, .36)
    E = _crest.Line([(.42, -1.35, 5.10, .34, .17), (1.02, -.62, 5.62, .60, .20), (1.72, .35, 5.98, .68, .19), (2.42, 1.35, 6.08, .54, .17), (2.9, 2.0, 6.0, .30, .14)], (.55, -.35, .75))
    c.rings("EarL", E, (0, .27, .56, .82, 1), lambda i: ("mint*.88", "mint", "mint*1.04", "storm")[i], core="deepstorm", edge=None, h=.09, rc=.3, dull=.80, shine=.14, band=lambda i: dict(on="above", wide=.46, tone="foam", border="foam*.86", long=1.4) if i < 3 else ())
    # the scarf: a ring of plates round its neck, a knot, one band
    o, n = A(0, -1.06, 4.22), unit(A(0, -.50, .866))
    R = V.along(o, o + n)
    c.ring("Body", (o - n * .26, R, 1.10, 1.08), (o + n * .26, R, 1.06, 1.04), "pink", core=None, gap=0, edge="rose", rc=.42, dull=.86, shine=.05)
    c.cuboid("Body", (0, -2.10, 3.72), turn(x=30), (-.26, -.16, -.26), (.26, .1, .26), "gold")
    c.cuboid("Scarf", (.52, -.02, 4.72), turn(x=30, z=-20), (-.30, -.22, -.26), (.30, .22, .26), "pink*1.1")
    band = [(0, -.34), (0, .34), (.2, .44), (.88, .52), (.95, .30), (.88, .04), (1, -.16), (.97, -.52), (.2, -.44)]
    c.drape("Scarf", [(.55, .10, 4.75), (.95, 1.0, 5.05), (1.50, 1.95, 4.72), (2.00, 2.85, 5.05)], [(.8, -.2, .6), (.7, -.3, .7), (.8, 0, .6), (.7, -.2, .7)], [(1.2, band, "pink")], [([(.80, -2), (2, -2), (2, 2), (.80, 2)], "rose"), ([(.70, -2), (.75, -2), (.75, 2), (.70, 2)], "rose")], h=.13)
    ball(c, "Tail", (0, 1.98, 2.36), .58, "snow", h=.13)
    c.lay()
    c.twins("EarL")


PAINT["WindBunny"] = lambda s: (wind_coat(s), bunny_crest(s))

# ---------------------------------------------------------------- StarHamster: an orange coat with stars of cream
BARE["StarHamster"] = {}
EMBER, TANGER, APRICOT = A(206, 74, 14), A(246, 128, 32), A(255, 190, 98)
fox = lambda c: (c[:, 0] > 1.5 * c[:, 2]) & (c[:, 0] > 1.25 * c[:, 1]) & (c[:, 0] > 90)                           # noqa: E731


def star_hamster(a):
    f = NOW["head"] = a.b.head
    U = fur()
    was = U.smoothhead
    U.smoothhead = lambda a_, f_, forms, lid, **k: (setattr(U, "smoothhead", was), skull_of_skin(a_, f_, [(c, r, (240, 118, 34) if callable(t) else t, min(n, 16), min(m, 10)) for c, r, t, n, m in forms], lid, **k))      # fewer, larger faces; the blaze is painted
    shorn("StarHamster", a)
    for n in ("ArmL", "ArmR"):                              # the shoulder plates stand over the plates of the coat
        a.move(n, size=1.07)
    for v in a.parts["HeadFace"].verts:                     # its two teeth hung over the collar
        p = (A(tuple(v)) - f.o) @ f.R / f.k
        if p[2] < -.18:
            v[:] = f.at((p[0], p[1], -.18 + (p[2] + .18) * .52))


ALL["StarHamster"] = star_hamster


def hamster_coat(s):
    f = NOW["head"]
    skull = lambda c: like((240, 118, 34), .12)(c)                                                               # noqa: E731

    def blaze(q):                                           # pale between the eyes, from the nose over the crown
        p = (q - f.o) @ f.R / f.k
        return np.minimum(.135 - .06 * (p[:, 2] - .1) + .05 * np.clip(.1 - p[:, 2], 0, 1) - np.abs(p[:, 0]), .30 - p[:, 1])
    s.mark("Head", blaze, (255, 236, 204), .16, only=skull)
    s.mark("Head", lambda q: (lambda p: np.minimum(-.17 - p[:, 2], .25 - p[:, 1]))((q - f.o) @ f.R / f.k), (255, 236, 204), .16, only=skull)
    s.ground("Body|Arm.|Fore.|Leg.|Tail", lambda q, _: ramp((q[:, 1] + 1.0) / 1.9, APRICOT, TANGER, EMBER), only=fox)
    for x in (1, -1):
        s.mark("Arm.", stars([(.10, 3.96, .38)], n=5, thin=.45), CREAM, .12, only=fox, side=beside(x))
    s.mark("Leg.", lambda q: 1.62 + teeth(np.arctan2(q[:, 1], np.abs(q[:, 0]) - .8) + 9, .70, .30) - q[:, 2], CREAM, .24, only=fox)


PAINT["StarHamster"] = hamster_coat

# ---------------------------------------------------------------- StarhopKangaroo: the rays of a star
BARE["StarhopKangaroo"] = dict(crisp=1)
LAGOON, TEAL, AQUA = A(12, 92, 138), A(40, 200, 200), A(150, 246, 230)
teal = lambda c: (c[:, 1] > 1.4 * c[:, 0]) & (c[:, 2] > 1.2 * c[:, 0])                                           # noqa: E731


def starhop_kangaroo(a):
    NOW["head"] = a.b.head
    shorn("StarhopKangaroo", a)


ALL["StarhopKangaroo"] = starhop_kangaroo


def roo_coat(s):
    mid = lambda z: np.interp(z, (3.05, 3.55, 4.35, 5.35, 6.3, 7.05, 7.75, 8.25), (1.55, 1.0, .55, .15, -.15, -.35, -.75, -1.05))                                       # noqa: E731
    s.ground("Body|Arm.|Fore.|Leg.|Shin.|Head", lambda q, _: ramp((q[:, 1] - mid(q[:, 2]) + 1.4) / 2.6, AQUA, TEAL, TEAL * .92), only=teal)
    s.ground("Tail.?", lambda q, _: ramp((q[:, 2] - .4) / 1.6, AQUA, TEAL), only=teal)
    ray = lambda z: np.maximum(teeth(z, 1.10, .92, .5), teeth(z, 1.10, .46, .5, .5))                              # noqa: E731      one long, one short: the rays of a star
    s.mark("Body|Arm.", lambda q: q[:, 1] - mid(q[:, 2]) - .82 + ray(q[:, 2]) - .30 * np.clip(np.abs(q[:, 0]) - 1.0, 0, 2), lambda q: ramp((q[:, 2] - 3) / 5, LAGOON * 1.15, LAGOON), .28, only=teal)
    s.mark("Leg.", lambda q: q[:, 1] + .45 * (q[:, 2] - 3.6) - 1.02 + ray(q[:, 2] * 1.1 - .4 * q[:, 1]), LAGOON * 1.1, .28, only=teal)
    s.mark("Body|Neck", lambda q: .60 - np.abs(q[:, 0]) + teeth(q[:, 2], .52, .20, .3) - np.where(q[:, 1] < mid(q[:, 2]) - .35, 0, 9), CREAM, .26, only=teal)


glove = lambda a, z, c: c[2] < .65 * c[0] or c[1] < .7 * c[0]  # noqa: E731
armour = lambda a, z, c: c[2] < .75 * c[0] or c[1] < .8 * c[0]  # noqa: E731
HAIR["StarhopKangaroo"] = lambda done: _crest.bald(done, "ForeLGlow ForeRGlow Tail Tail2 Tail2Glow Stars StarsGlow EarL EarR LegLGlow LegRGlow HeadGlow BodyGlow",
                                                               Head=lambda a, z, c: z[1] - a[1] < 2 and (a[2] > 8.9 or abs(a[0] + z[0]) > 2.6) and c[1] < .8 * c[0] or c[2] > 1.7 * c[0] and a[2] > 8.9, Body=lambda a, z, c: z[1] < -.3 and c[1] < .85 * c[0] and c[2] < 80,
                                                               ForeL=glove, ForeR=glove, LegL=lambda a, z, c: c[0] > 150, LegR=lambda a, z, c: c[0] > 150, ArmL=armour, ArmR=armour)


def kangaroo_crest(s):
    """gloves of blocks with one star, flames that stream back from them; a tail of plates with one calm ball"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="ForeLGlow ForeRGlow Tail Tail2 Tail2Glow Stars StarsGlow EarL EarR LegLGlow LegRGlow HeadGlow BodyGlow", h=.12, purple=(122, 80, 214), deep=(62, 38, 132), gold=(255, 186, 60), cream=(255, 226, 160), teal=(60, 210, 206), deepteal=(24, 130, 160), rose=(255, 120, 160), edge=(240, 96, 30), fire=(255, 160, 40), root=(255, 226, 110), armour=(62, 38, 132))
    light = (255, 222, 104)
    for part, x, elbow, o in (("ForeL", 1, (2.75, -1.15, 5.55), (3.27, -3.72, 6.06)), ("ForeR", -1, (-3.05, -.25, 5.80), (-3.50, -2.95, 6.10))):
        d, o = unit(A(o) - elbow), A(o)
        F = facing(d)
        y, z = F[:, 1], F[:, 2]
        R = np.stack([-y, d, z], 1)
        b = c.block(part, o, R, .15)
        b.slab([(-.90, .70, -.66, .68), (-.72, .90, -.84, .86), (-.45, 1.02, -.96, .98), (.45, 1.02, -.96, .98), (.75, .88, -.82, .84), (.95, .70, -.64, .66)], .46, "purple")
        b.box((-.80, .80), (.30, 1.05), (.16, .86), 0, "purple*1.16")           # the knuckles
        b.box((-.42 * x - .30, -.42 * x + .30), (-.2, 1.10), (-1.05, -.55), 0, "purple*1.1")
        c.cuboid(part, o, R, (-.80, -1.22, -.78), (.80, -.88, .80), "gold")
        q = o + d * .92
        c.block(part, q, F, .10).outline((-.1, .22), star(.80), "deep")
        c.light(part + "Glow", light, q, F, .10).outline((0, .32), star(.62), "light")
        for e, u, l_, w in ((.10, 1, 2.5, 1.25), (.78, .62, 2.1, 1.10), (-.78, .62, 2.1, 1.10)):       # tongues round the glove, blown back
            out = unit(y * e + z * u)
            up = unit(out * .55 - d * .16 + A(0, 0, .85))
            back = unit(-d - up * (-d @ up))
            c.tongue(part, part + "Glow", o + out * .74 - d * .35, np.stack([np.cross(back, up), back, up], 1), l_, w, .42, lick=0)
    for x, n in ((1, "ArmL"), (-1, "ArmR")):
        pauldron(c, n, x, (1.80 * x, -.18, 6.72), 1.12, .98, .84, tones=("purple", "gold"), h=.12)
        q, out = A(1.66 * x, -1.58 if x > 0 else -1.28, 2.62), A(.12 * x, -1, .42)          # one plate on each knee, a light in it
        c.shield(n.replace("Arm", "Leg"), q, out, 1.50, .98, tones=("gold", "purple"), h=.11, low=.30)
        c.cuboid(n.replace("Arm", "Leg") + "Glow", q, facing(out), (.1, -.19, -.15), (.40, .19, .19), "fire", light)
    L = _crest.Line(np.c_[s.o.TAIL, s.o.THICK * .98])
    at = (0, 1.3, 2.7, 4.1, 5.6, 7.2, 8.8, 10.4, 12)
    for i, (a, z) in enumerate(zip(at, at[1:])):
        c.rings("Tail" if z < 5.7 else "Tail2", L, (a / 12, z / 12), "cream" if i % 2 else "purple", core="deep", edge=None, dull=.84, shine=.10)
    o = A(0, 7.55, 2.45)
    d = unit(A(0, .62, .78))
    ball(c, "Tail2", o, .66, "purple", frame(d, (0, 1, 0)), .13)
    T = frame(d, (0, 1, 0))
    c.block("Tail2", o, T, .13).slab([(-.76, .60, -.16, .16), (-.60, .76, -.16, .16), (.60, .76, -.16, .16), (.76, .60, -.16, .16)], .01, "gold")
    c.cuboid("Tail2", o, T, (-.30, -.30, .5), (.30, .30, .86), "gold")
    c.cuboid("Tail2Glow", o, T, (-.19, -.19, .8), (.19, .19, 1.06), "fire", light)
    T, o = turn(x=-24), A(0, -1.62, 9.30)                    # a band over its brow, a plate on each cheek, one star
    c.cuboid("Head", o, T, (-1.21, -.20, -.27), (1.21, .34, .31), "gold")
    c.cuboid("Head", o, T, (-1.27, -.28, -.17), (1.27, .26, .20), "purple")
    for x in (1, -1):
        c.shield("Head", (1.30 * x, -1.20, 8.62), (x, -.1, 0), .92, 1.26, tones=("gold", "purple"), h=.10)
    for part, q, out, r in (("Head", (0, -2.30, 9.74), (0, -1, .42), .56), ("Body", (0, -.92, 3.50), (0, -1, -.1), .52)):
        F = facing(out)
        c.block(part, q, F, .09).outline((-.2, .12), star(r * 1.3), "gold")
        c.light(part + "Glow", light, q, F, .09).outline((0, .22), star(r * .72), "light")
    R = turn(y=14) @ turn(z=8) @ facing((0, -1, 0))
    P = [(-.24, 0), (.24, 0), (.40, .8), (.44, 1.5), (.30, 2.2), (.12, 2.72), (-.12, 2.72), (-.30, 2.2), (-.44, 1.5), (-.40, .8)]
    b = c.block("EarL", (.56, -1.05, 9.32), R, .115).outline((-.22, .08), P, "teal").outline((-.12, .16), P, "teal*.84")
    b.outline((0, .24), [(y * .66, .34 + z * .78) for y, z in P], "rose")
    c.lay()
    c.twins("EarL")


PAINT["StarhopKangaroo"] = lambda s: (roo_coat(s), kangaroo_crest(s))

# ---------------------------------------------------------------- DewdropCapybara: the dew runs down its back
BARE["DewdropCapybara"] = {}
COCOA, CARAMEL, TOFFEE, OAT = A(122, 62, 26), A(222, 146, 74), A(186, 104, 48), A(255, 214, 150)
brown = lambda c: (c[:, 0] > 1.18 * c[:, 1]) & (c[:, 1] > 1.18 * c[:, 2]) & (c[:, 0] > 70)                       # noqa: E731


def dewdrop_capybara(a):
    NOW["head"] = a.b.head
    shorn("DewdropCapybara", a)


ALL["DewdropCapybara"] = dewdrop_capybara


def drips(y, step, high, phase=0.0):
    """a border that runs down in drops: long rounded fingers, no two neighbours of one length"""
    u = (y / step + phase)
    i, v = np.floor(u), (u % 1) - .5
    k = .55 + .45 * np.abs(np.sin(i * 2.4 + 1))
    return high * k * np.sqrt(np.clip(1 - (v / .40) ** 2, 0, 1))


def dew_coat(s):
    s.ground("Body|Leg..|Shin..|Tail", lambda q, _: ramp((q[:, 2] - 1.2) / 3.0, OAT, CARAMEL, CARAMEL, TOFFEE), only=brown)
    top = lambda y: np.interp(y, (-2.9, -2.4, -1.9, -1.1, 0, 1.25, 2.3, 2.9), (4.75, 4.58, 4.58, 4.65, 4.65, 4.54, 4.14, 3.7))      # noqa: E731
    s.mark("Body|Leg..", lambda q: q[:, 2] - top(q[:, 1]) + .92 + .10 * np.abs(q[:, 0]) - .30 + drips(q[:, 1], .66, .82), lambda q: ramp((q[:, 2] - 2.8) / 1.6, COCOA * 1.12, COCOA), .22, only=brown)
    s.mark("Shin..|Leg..", lambda q: 1.00 - q[:, 2] + scallops(np.arctan2(q[:, 1], np.abs(q[:, 0]) - 1.4) + 9, .8, .16), COCOA * .8, .26, only=brown)


PAINT["DewdropCapybara"] = dew_coat

# ---------------------------------------------------------------- EarthdiverBeaver: the layers of the earth
BARE["EarthdiverBeaver"] = {}
CLAY, OCHRE, LOAM = A(226, 104, 32), A(255, 172, 72), A(132, 46, 22)


def earthdiver_beaver(a):
    f = NOW["head"] = a.b.head
    shorn("EarthdiverBeaver", a)
    a.move("HeadGlow", by=f.R @ A(0, .7, -.1))              # the line of light of the carved eye lies in the skull now


ALL["EarthdiverBeaver"] = earthdiver_beaver


def beaver_coat(s):
    f = NOW["head"]
    for x in (-.15, 0, .15):                                # three strokes of white clay on its brow, painted
        s.mark("Head", lambda q: (lambda p: np.where(p[:, 2] > .16, B.Skin.strokes([([(x, -.72), (x, -.40), (x, .06 if not x else -.08)], .10)], (0, 1))(p), -1))((q - f.o) @ f.R / f.k), (255, 244, 214), .11)       # noqa: B023
    fur_ = lambda c: (c[:, 0] > 1.6 * c[:, 2]) & (c[:, 0] > 90)                                                 # noqa: E731
    s.ground("Body|Leg..|Tail", lambda q, _: ramp((q[:, 2] - 1.3) / 3.0, OCHRE, CLAY, CLAY), 1.4, only=fur_)
    wavy = lambda q, ph: .16 * np.sin(q[:, 1] * 1.7 + ph)                                                       # noqa: E731
    for z, h, tone, ph in ((3.46, 9, LOAM, 0.0), (2.80, .38, OCHRE * (1, 1.04, 1.1), .5), (2.18, .36, LOAM * 1.45, 1.0)):
        s.mark("Body|LegH.|Tail" if h < 5 and z > 2.5 else "Body|Leg..", lambda q: np.minimum(q[:, 2] - z - wavy(q, ph), z + h + wavy(q, ph + .8) - q[:, 2]) if h < 5 else q[:, 2] - z - wavy(q, ph), tone, .34 if h < 5 else .8, only=fur_)                # noqa: B023


    warm = lambda c: c[:, 0] > 1.05 * c[:, 2]                                                                    # noqa: E731
    s.mark("Body", lambda q: np.minimum(-1.42 - q[:, 1], 1.0 - np.hypot(q[:, 0] / 1.02, (q[:, 2] - 2.55) / 1.25) + .05 * np.cos(9 * np.arctan2(q[:, 2] - 2.55, q[:, 0]))), lambda q: ramp((q[:, 2] - 1.4) / 1.8, (246, 206, 150), (255, 238, 206)), .42, only=warm)
    s.mark("Body", lambda q: np.minimum(np.hypot(q[:, 0] / 1.02, (q[:, 2] - 2.55) / 1.25) - 1.06, np.minimum(-q[:, 1], q[:, 2] - 1.75)), CLAY, .50, only=lambda c: (c[:, 2] > .5 * c[:, 0]) & (c[:, 0] > 1.05 * c[:, 2]) & (c.mean(1) > 120))        # crumbs of the older bib


HAIR["EarthdiverBeaver"] = lambda done: _crest.bald(done, "Tree Rocks Tail2 Tail2Glow", Body=lambda a, z, c: c[2] > .75 * c[0] or c[1] > 1.2 * c[0], BodyGlow=lambda a, z, c: z[2] > 5)


def paddle(c, part, glow, o, R, P, rows, tones, h):
    """a tail like a paddle: a dark sheet, a net of light on it, thick plates on both sides. P = its outline, rows = ((z from, to, (y from, to), ...), ...)"""
    P = A(P)
    m = A((0, (P[:, 1].min() + P[:, 1].max()) / 2))
    b = c.block(part, o, R, h).outline((-1.5 * h, 1.5 * h), P, tones[0])
    c.light(*c.lit(glow), o, R, h).outline((-2.4 * h, 2.4 * h), m + (P - m) * .90, "light")
    for i, (a, z, *cols) in enumerate(rows):
        for j, (y0, y1) in enumerate(cols):
            e = min(.24 * (y1 - y0), .24)
            b.outline((-3.6 * h, 3.6 * h), [(y0, a + e), (y0 + e, a), (y1 - e, a), (y1, a + e), (y1, z - e), (y1 - e, z), (y0 + e, z), (y0, z - e)], tones[1 + (i + j) % (len(tones) - 1)])
            b.outline((-4.6 * h, 4.6 * h), [(y0 + e, a + e), (y1 - e, a + e), (y1 - e, z - e), (y0 + e, z - e)], tones[1 + (i + j) % (len(tones) - 1)] + "*1.12")
    return b


def beaver_crest(s):
    """one island with one tree on its back, its tail a paddle of slate with a net of light"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="Tree Rocks Tail2 Tail2Glow", grass=(126, 214, 58), turf=(62, 156, 50), stone=(140, 130, 178), slate=(112, 102, 152), bed=(58, 50, 92), wood=(146, 86, 56), pink=(255, 160, 206), rose=(224, 84, 154), moss=(70, 164, 66))
    o, h = A(0, .42, 0), .20
    b = c.block("Body", o, FLAT, h, c.run(o + A(0, 0, 4.6), FLAT))
    b.outline((4.10, 4.62), circle(1.80, n=12, ry=2.10, spin=.5), "slate").outline((4.60, 5.10), circle(2.14, n=12, ry=2.42, spin=.5), "stone")
    b.outline((5.08, 5.40), circle(2.42, n=12, ry=2.72, spin=.5), "turf").outline((5.38, 5.60), circle(2.24, n=12, ry=2.54, spin=.5), "grass")
    for g, w, l_ in ((-100, .62, .50), (-62, .5, .30), (-22, .66, .56), (18, .5, .34), (60, .6, .5), (104, .52, .34), (150, .66, .52), (196, .5, .36), (232, .6, .46)):       # the turf hangs over the stone in blocks
        T = turn(z=g + 90)
        q = o + A(np.cos(np.radians(g)) * 2.34, np.sin(np.radians(g)) * 2.64, 5.12)
        c.cuboid("Body", q, T, (-w / 2, -.12, -l_), (w / 2, .14, .1), "turf*.9")
    c.limb("Tree", (.35, 1.05, 5.4), (.28, .95, 7.9), .40, .30, "wood", 3, ball=False, edge=None)
    for g in (20, 140, 265):
        T = turn(z=g)
        c.cuboid("Tree", (.35, 1.05, 5.55), T, (-.16, .1, -.12), (.16, .86, .16), "wood*.86")
    c.limb("Tree", (.3, 1.0, 6.7), (-.75, .75, 7.6), .18, .15, "wood*1.1", 2, ball=False, edge=None)
    c.fade["pink"] = "rose", (0, 0, 9.0), (0, 0, 7.1)
    for q, r, g in (((.25, .95, 8.35), (1.62, 1.50, .66), 6), ((.35, 1.10, 9.05), (1.05, 1.0, .56), -14), ((1.45, .30, 7.95), (.86, .82, .50), 20), ((-1.10, .55, 7.95), (.90, .84, .52), -22), ((.30, 2.00, 7.95), (.84, .76, .48), 9)):
        c.block("Tree", q, turn(z=g), .17).egg((0, 0, 0), r, "pink", power=3.4)
    for q, g in (((-.62, -.42, 8.62), 10), ((1.02, -.38, 8.42), 30), ((.10, .70, 9.49), -10), ((-1.50, .10, 8.22), 20), ((1.30, 1.55, 8.84), 0), ((.62, 2.45, 8.36), 15), ((-.70, 1.80, 8.88), -20)):      # a few pale blossoms
        c.cuboid("Tree", q, turn(z=g), (-.22, -.22, -.12), (.22, .22, .13), "255,206,230")
    for q, k in (((3.05, 1.6, 5.15), 1.0), ((-1.95, 3.35, 6.2), .8)):
        for r, a, z, tone in ((.50, 0, .20, "grass"), (.42, -.22, .02, "stone"), (.24, -.44, -.18, "slate")):
            c.cuboid("Rocks", q, turn(z=24), A(-r, -r, a) * k, A(r, r, z) * k, tone)
    P = [(-.42, 0), (.42, 0), (.95, .75), (1.55, 1.75), (1.72, 2.7), (1.60, 3.5), (1.15, 4.2), (.55, 4.62), (-.55, 4.62), (-1.15, 4.2), (-1.60, 3.5), (-1.72, 2.7), (-1.55, 1.75), (-.95, .75)]
    paddle(c, "Tail2", "Tail2Glow", (0, 4.05, 3.28), facing((0, -.97, .24)), P, ((.14, .98, (-.52, .52)), (1.10, 2.00, (-1.20, -.06), (.06, 1.20)), (2.12, 3.04, (-1.58, -.62), (-.50, .50), (.62, 1.58)), (3.16, 3.92, (-1.36, -.06), (.06, 1.36)), (4.04, 4.50, (-.72, .72))),
           ("bed", "stone", "slate"), .115)
    c.lay()


PAINT["EarthdiverBeaver"] = lambda s: (beaver_coat(s), beaver_crest(s))

# ---------------------------------------------------------------- FrostYeti: icicles
BARE["FrostYeti"] = {}
DEEPICE, ICE, GLACE, RIME = A(36, 92, 214), A(110, 176, 250), A(196, 224, 255), A(250, 254, 255)


def frost_yeti(a):
    NOW["head"] = a.b.head
    shorn("FrostYeti", a)


ALL["FrostYeti"] = frost_yeti


def yeti_coat(s):
    white = lambda c: (c.min(1) > 95) & (c[:, 2] < 1.5 * c[:, 0])                                                # noqa: E731
    s.ground("Body|Arm.|Fore.|Leg.|Tail", lambda q, _: ramp((q[:, 2] - .8) / 4.6, GLACE, RIME, RIME, GLACE), only=white)
    for x in (1, -1):                                       # cracks of blue ice on arm, flank and thigh
        s.mark("Body|Leg.", B.Skin.strokes([([(1.55, 2.95), (1.05, 2.88), (.62, 2.62)], .15), ([(1.60, 2.40), (1.15, 2.30), (.70, 2.02)], .15), ([(1.30, 1.45), (.90, 1.42), (.45, 1.22)], .12)]), ICE, .14, only=white, side=beside(x))
        s.mark("Arm.|Fore.", B.Skin.strokes([([(.80, 3.62), (.36, 3.52), (-.12, 3.22)], .13), ([(.78, 3.12), (.36, 3.02), (-.10, 2.74)], .13)]), ICE, .14, only=white, side=beside(x))
    s.mark("Leg.", lambda q: 1.02 + teeth(np.arctan2(q[:, 1] - .3, np.abs(q[:, 0]) - 1.0) + 9, np.pi / 4, .36) - q[:, 2], ICE, .24, only=white)
    icicle = lambda u, step, high: high * np.maximum(1 - np.abs(((u / step) % 1) - .5) * 2 / .92, 0) ** 1.35 * (.62 + .38 * np.abs(np.sin(np.floor(u / step) * 1.9 + .8)))         # noqa: E731
    g = lambda q: np.arctan2(q[:, 0], q[:, 1] + .3) * 1.7                                                        # noqa: E731
    low = lambda lift: lambda q: q[:, 2] - 4.50 + lift + icicle(g(q) + 9, .92, 2.05) + .25 * np.clip(-q[:, 1], 0, 2)      # noqa: E731
    s.mark("Body|Arm.", low(-.10), ICE, .26, only=white)
    s.mark("Body|Arm.", low(-.42), lambda q: ramp((q[:, 2] - 3.0) / 2.2, ICE * .8, DEEPICE), .26, only=lambda c: white(c) | like(ICE, .10)(c))


PAINT["FrostYeti"] = yeti_coat

# ---------------------------------------------------------------- RingletSeal: its rings, a dark hood, a kind face
BARE["RingletSeal"] = {}
RINGS = ((-.04, 2.74, .32), (.84, 2.20, .27), (.52, 1.36, .33), (1.50, 1.54, .25), (2.12, 1.16, .17), (-.66, 3.46, .23))
CHEST, HAZEL, UMBRA = A(246, 222, 178), A(168, 86, 46), A(116, 50, 28)


def ringlet_seal(a):
    """a face that is one: eyes nearer to each other, a small muzzle with whiskers that grow out of it, a hood in the colour of the back"""
    U = fur()
    a.drop("Body", (1.1, -.3, 1), (1.7, 2.6, 2.4))
    a.drop("Body", (-1.7, -.3, 1), (-1.0, 2.6, 2.4))
    f = NOW["head"] = a.b.head
    k, cream, dark = f.k, (244, 222, 180), (70, 36, 40)
    flat = lambda q: {**q, "smooth": False}                                                                     # noqa: E731

    front = U.round_eye(A(.44, -.68, .24), unit(A(.44, -.89, .08)), .84, .60)
    skull_of_skin(a, f, [(*front, cream, 18, 11), ((0, .04, .04), (.78, .66, .56), cream, 18, 11), *[((.40 * s, -.34, -.20), (.36, .44, .30), cream, 14, 9) for s in (1, -1)]], cream, swell=1.45)
    for s in (1, -1):
        U.add(a, "Head", flat(V.ball(f.at((.235 * s, -1.02, -.14)), A(.30, .32, .245) * k, (255, 238, 204), 12, 8, f.R)))
    U.add(a, "Head", flat(V.ball(f.at((0, -.88, .02)), A(.30, .40, .20) * k, cream, 12, 7, f.R)))
    empty(a, "Jaw")
    U.add(a, "Jaw", flat(V.ball(f.at((0, -.90, -.34)), A(.24, .30, .14) * k, (255, 238, 204), 10, 6, f.R)))
    U.add(a, "Head", flat(V.ball(f.at((0, -1.29, .055)), A(.150, .115, .100) * k, dark, 10, 7, f.R)))
    for s in (1, -1):
        U.add(a, "Head", V.ball(f.at((.060 * s, -1.392, .045)), A(.030, .022, .028) * k, (18, 8, 14), 8, 5, f.R))
    on = U.onskin(a, f)
    for s in (1, -1):
        U.add(a, "Head", V.tube([on(.0, -.165), on(.09 * s, -.215), on(.20 * s, -.235), on(.32 * s, -.205), on(.41 * s, -.13)], [.022, .032, .034, .030, .010], dark, f.R @ A(0, -1, 0), 6, 9))
    U.add(a, "Head", V.tube([on(0, -.04), on(0, -.10), on(0, -.17)], [.022] * 3, dark, f.R @ A(0, -1, 0), 6, 4))
    p = a.parts["HeadFace"]                                 # the old whiskers were flat white blades
    a.out("HeadFace", [j for j in range(len(p.faces)) if np.mean(p.cols[j]) > 120])
    for s in (1, -1):                                       # whiskers: three fine lines on each side that spring from dark dots and bend down
        for x, z, rise, fall in ((.30, -.055, .10, .03), (.345, -.125, .02, -.10), (.31, -.195, -.05, -.22)):
            q = on(x * s, z)
            U.add(a, "Head", V.ball(q, A(.026, .020, .026) * k, dark, 7, 5, f.R))
            path = [q, q + f.R @ A(.24 * s, -.10, rise * .8) * k, q + f.R @ A(.50 * s, -.10, rise + fall * .2) * k, q + f.R @ A(.76 * s, -.04, rise + fall * .7) * k]
            U.add(a, "HeadFace", V.tube(path, [.030, .026, .019, .005], (255, 252, 244), f.R @ A(0, 0, 1), 5, 9))


ALL["RingletSeal"] = ringlet_seal


def seal_coat(s):
    hide = lambda c: (c[:, 0] > 1.75 * c[:, 2]) & (c[:, 0] > 1.4 * c[:, 1])                                      # noqa: E731
    s.ground("Body|Tail", lambda q, d: ramp(.5 - .5 * d[:, 2] + .15 * (2.4 - q[:, 2]), UMBRA, HAZEL, HAZEL), only=hide)
    s.ground("LegF.|LegH.", lambda q, _: ramp((q[:, 2] - .1) / 2.2, (214, 150, 96), CHEST, CHEST))
    f = NOW["head"]

    def rings(q):                                           # the rings that give it its name
        d = np.stack([np.hypot(q[:, 1] - y, (q[:, 2] - z) * 1.02) - r for y, z, r in RINGS], 1)
        return .075 - np.abs(d).min(1)
    for x in (1, -1):
        s.mark("Body", rings, (255, 226, 178), .14, only=hide, side=beside(x, .2))

    def hood(q):                                            # the dark of its back comes over the head in one soft point between the eyes
        p = (q - f.o) @ f.R / f.k
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        return np.maximum(y + .02 + .55 * (z - .1) - .10 * np.cos(np.arctan2(z, x) * 7), np.minimum(.30 - 1.05 * x - .30 * np.clip(-y - .30, 0, 2) - .10 * np.clip(.50 - z, 0, 2) * 4, z - .28))
    s.ground("Head", lambda q, _: ramp((q[:, 2] - 4.2) / 1.4, CHEST, (255, 240, 208)), only=lambda c: c.mean(1) > 130)
    s.mark("Head", hood, HAZEL, .10, only=lambda c: c.mean(1) > 110)


PAINT["RingletSeal"] = seal_coat

# ---------------------------------------------------------------- PlanetOtter: the orbits of planets
BARE["PlanetOtter"] = dict(crisp=1)
OCEAN, WAVE, SKYISH = A(14, 62, 158), A(34, 136, 232), A(140, 214, 255)


def planet_otter(a):
    NOW["head"] = a.b.head
    shorn("PlanetOtter", a, "cuff", "seat")
    for part in ("LegL", "LegR"):                           # the bronze rings had cut through the ankles
        if a.pick(part, (-3, -3, .2), (3, 3, .95)):
            a.drop(part, (-3, -3, .2), (3, 3, .95))
    a.drop("Body", (-1, -3, 3.2), (1, -.6, 5.04))           # the chain and its stone hung before the breast without touching it
    a.move("BodyGlow", (-2, -2, 1), (2, 2, 5), size=.25)


ALL["PlanetOtter"] = planet_otter


def otter_coat(s):
    sea = lambda c: (c[:, 2] > 1.3 * c[:, 0]) & (c.mean(1) > 78)                                                 # noqa: E731      not its nose
    f = NOW["head"]
    mid = lambda z: np.interp(z, (1.36, 1.6, 2.16, 3.02, 3.9, 4.62, 5.22, 5.72), (1.72, 1.16, .56, .08, -.28, -.5, -.7, -.98))      # noqa: E731
    s.ground("Body|Arm.|Leg.", lambda q, _: ramp((q[:, 1] - mid(q[:, 2]) + .9) / 1.7, SKYISH * .92, WAVE, WAVE), only=sea)
    s.ground("Head", lambda q, _: ramp((q[:, 2] - 5.4) / 1.3, SKYISH, WAVE * 1.12, WAVE), only=sea)

    def cap(q):                                             # a deep blue cap that comes to a point between the brows
        p = (q - f.o) @ f.R / f.k
        return np.minimum(p[:, 1] + .62 - .75 * np.abs(p[:, 0]) + scallops(np.abs(p[:, 0]) + .1, .34, .14), p[:, 2] - .10 + .35 * np.clip(p[:, 1], 0, 1))
    s.mark("Head", cap, OCEAN, .12, only=sea)
    s.mark("Body", lambda q: np.minimum(mid(q[:, 2]) - .34 - q[:, 1] - .9 * np.clip(np.abs(q[:, 0]) - .30, 0, 9), 5.4 - q[:, 2]) - scallops(q[:, 2], .5, .10), (255, 244, 220), .22, only=sea)
    s.mark("Body", lambda q: q[:, 1] - mid(q[:, 2]) - .34 - scallops(q[:, 2], .62, .26) + .12, OCEAN, .24, only=sea)


PAINT["PlanetOtter"] = otter_coat

# ---------------------------------------------------------------- AngelCapybara: the face, the halo, the wings and the cloth stay; the coat is painted, a mantle that ends like feathers
BARE["AngelCapybara"] = dict(smooth="Body|Leg|Shin|Tail|Wing", wide=.96, cubes=dict(narrow={"Body": .90}))
CHESTNUT, FAWN = A(150, 82, 38), A(214, 136, 74)


def angel_capybara(a):
    shorn("AngelCapybara", a)
    for x in (1, -1):                                       # its bags lie closer and lower: they looked through the folded wings
        box = [sorted(v) for v in ((.9 * x, 2.3 * x), (1.1, 2.8), (2.2, 4.0))]
        lo, hi = zip(*box)
        if a.pick("Body", lo, hi):
            a.move("Body", lo, hi, by=(-.36 * x, .05, -.24), size=.88)


ALL["AngelCapybara"] = angel_capybara


def angel_coat(s):
    s.ground("Body|Leg..|Shin..|Tail", lambda q, _: ramp((q[:, 2] - 1.0) / 3.0, OAT, FAWN, FAWN, FAWN * .92), only=brown)
    top = lambda y: np.interp(y, (-2.4, -1.9, -1.2, -.5, 1.1, 1.8, 2.5), (4.55, 4.35, 4.08, 4.19, 4.15, 3.99, 3.48))    # noqa: E731
    s.mark("Body|Leg..", lambda q: q[:, 2] - top(q[:, 1]) + .52 + scallops(q[:, 1], .50, .42), lambda q: ramp((q[:, 2] - 2.8) / 1.4, CHESTNUT * 1.12, CHESTNUT), .24, only=brown)


PAINT["AngelCapybara"] = angel_coat
