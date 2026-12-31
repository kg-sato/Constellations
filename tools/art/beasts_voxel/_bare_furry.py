"""_bare_furry: rabbits, monkeys, koalas and their like without fur (see _bare.py). Every coat is painted, each animal has a pattern of its own from its own idea:
flames of the sun, petals, the night sky, a bolt of lightning ... crisp=1 in BARE: its tail is cut like the body"""
import inspect

import numpy as np

import _bare as B
import _voxel as V
from _bare import A, mix, teeth, unit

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


def about(line, n=61):
    """-> f(q): the share of the way along a line and the angle round it (0 = its upper side)"""
    L = V.curve(A(line), n)
    way = B.along(line)
    d = unit(np.gradient(L, axis=0))
    u = unit(np.cross(d, np.cross((0, .3, 1.0), d)))
    w = np.cross(d, u)

    def f(q):
        t = way(q)[0]
        i = np.clip((t * (n - 1)).round().astype(int), 0, n - 1)
        return t, np.arctan2(((q - L[i]) * w[i]).sum(1), ((q - L[i]) * u[i]).sum(1))
    return f


def flat_face(p, tone, out):
    """one flat face that looks to `out`"""
    p = [A(q) for i, q in enumerate(p) if not i or np.linalg.norm(A(q) - A(p[i - 1])) > 1e-6]
    n = unit(np.cross(p[1] - p[0], p[2] - p[0]))
    p = p if n @ out > 0 else p[::-1]
    n = n if n @ out > 0 else -n
    return dict(V=A(p), F=[tuple(range(len(p)))], C=np.tile(np.clip(A(tone) * B.light_of(n)[0], 0, 255), (len(p), 1)), smooth=False)


def scut(o, r, tones, d=(0, 1, .35), n=10):
    """the round tail of a hare: one clean cut ball, a little longer than thick, light on its end"""
    d = unit(A(d))
    x = unit(np.cross(d, (0, 0, 1.0)))
    y = np.cross(x, d)
    rows = []
    for t, k in ((-.85, .42), (-.45, .86), (.10, 1.0), (.62, .80), (1.0, .34)):
        g = 2 * np.pi * (np.arange(n) + .5 * (len(rows) % 2)) / n
        rows.append(A([A(o) + d * t * r * 1.1 + (x * np.cos(q) + y * np.sin(q)) * r * k for q in g]))
    return B.loft(rows, [ramp(A([t]), *tones)[0] for t in (0, .3, .6, .85, 1)])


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
    # the hood of the sun: a corona of broad rays in one closed piece round the face, a smooth cap behind it
    empty(a, "Mane")
    k, n = f.k, 15
    at = lambda g, r, y: f.at((np.cos(g) * r, y, .06 + np.sin(g) * r))                                         # noqa: E731
    rings, cols = [], []
    for i in range(2 * n + 1):
        g = -np.pi / 2 + 2 * np.pi * i / (2 * n)
        ray = i % 2
        low = .5 + .5 * np.sin(g)                           # shorter under the chin
        far = (1.16 + (.42 + .26 * low) * ray)
        rings.append(A([at(g, .66, .02), at(g, .92, -.10 - .05 * ray), at(g, far * .86, .10), at(g, far, .30 + .16 * ray), at(g, far * .80, .42), at(g, .70, .46)]))
        cols.append(A([AMBER * .9, GOLD, GOLD if ray else AMBER, LIGHT if ray else AMBER, AMBER if ray else FLAME, FLAME]))
    add(a, "Mane", B.loft(rings, cols, (False, False)))
    cap = [(.30, 1.04), (.62, 1.08), (.98, .94), (1.18, .68), (1.30, .34), (1.33, .0)]
    for i in range(n):                                      # seen from behind it is a sun too: golden rays on flame red
        g = -np.pi / 2 + 2 * np.pi * (i + .5) / n
        for lo, hi, tone in ((-.5, -.17, GOLD), (-.17, .17, FLAME), (.17, .5, GOLD)):
            t0, t1 = g + lo * 2 * np.pi / n, g + hi * 2 * np.pi / n
            rows = [[at(t, r, y - .10 * np.sin(t) * (y > .9)) for t in (t0, t1)] for y, r in cap]
            add(a, "Mane", *[flat_face([p[0], p[1], q[1], q[0]], tone, f.R @ A(0, 1, .2)) for p, q in zip(rows, rows[1:])])
    R = f.R
    for s, e in ((1, "EarL"), (-1, "EarR")):                # round ears before the corona
        empty(a, e)
        add(a, e, disc(f.at((.84 * s, -.16, .06)), R @ np.diag((s, 1.0, 1.0)) @ V.turn(0, 0, -16), .27 * k, .075 * k, ((70, 160, 246), (40, 120, 224), (24, 84, 190)), (150, 206, 255), n=16, bumps=0, high=0, dent=.02))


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


PAINT["SunfurMonkey"] = monkey_coat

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
    for n in ("Body", "BodyGlow", "Lantern", "LanternGlow"):                      # moon and lantern before the belt
        a.move(n, by=(0, -.12, 0))
    look = unit(A(.36, -.92, .06))
    front = U.round_eye(A(.43, -.76, .12), look, .84, .60)
    coat, pale = (168, 150, 238), (240, 234, 254)
    skull_of_skin(a, f, [(*front, coat, 14, 8), ((0, .02, .08), (.88, .70, .68), coat, 14, 8), *[((.50 * s, -.24, -.20), (.42, .48, .36), (196, 182, 250), 10, 6) for s in (1, -1)]], coat, swell=1.55)
    flat = lambda q: {**q, "smooth": False}                                                                     # noqa: E731
    for s in (1, -1):
        add(a, "Head", V.ball(f.at((.22 * s, -.74, -.22)), A(.28, .27, .20) * k, pale, 10, 6, f.R))
    U.add(a, "Head", flat(V.ball(f.at((0, -.90, .035)), A(.195, .17, .31) * k, (44, 32, 96), 12, 9, f.R)))       # the nose of a koala: a great dark oval
    U.add(a, "Head", flat(V.ball(f.at((0, -.98, .16)), A(.10, .10, .10) * k, (86, 70, 160), 9, 6, f.R)))
    for s in (1, -1):
        U.add(a, "Head", V.ball(f.at((.085 * s, -1.035, -.10)), A(.036, .030, .042) * k, (16, 10, 40), 8, 5, f.R))
    empty(a, "Jaw")
    U.add(a, "Jaw", flat(V.ball(f.at((0, -.66, -.42)), A(.32, .32, .15) * k, pale, 12, 7, f.R)))
    on = U.onskin(a, f)
    for s in (1, -1):
        U.add(a, "Head", V.tube([on(.02 * s, -.285), on(.12 * s, -.335), on(.24 * s, -.335), on(.36 * s, -.28), on(.43 * s, -.20)], [.030, .038, .038, .032, .012], (38, 26, 88), f.R @ A(0, -1, 0), 6, 9))
    for s, n in ((1, "EarL"), (-1, "EarR")):                # round ears with a soft edge, white inside
        empty(a, n)
        R = f.R @ np.diag((s, 1.0, 1.0)) @ V.turn(6, 0, -14)
        add(a, n, disc(f.at((.93 * s, .02, .56)), R, .475 * k, .115 * k, (LILAC, VIOLET, VIOLET * .8), MILK, n=44, bumps=11, high=.12))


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


PAINT["SlumberKoala"] = koala_coat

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
            bolt = abs(abs(t) - (.46 + .22 * (abs(((y + .3) / 1.9) % 1 - .5) * 4 - 1))) < 1.5 / n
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
    for p, d, long, w, bolt, *_ in every:
        needle(p, d, long, w, bolt)
    a.move("HeadGlow", by=f.R @ A(0, .6, -.1), size=.3)     # the line of light under the carved eye lies in the skull now
    n, T = "Head", U.T.tree(a, ["Head"])
    for i, (y, m, half, stand, long) in enumerate(((-.42, 5, .30, 52, .55), (-.20, 6, .42, 48, .68), (.02, 7, .52, 44, .80), (.24, 7, .56, 40, .90))):         # the needles begin over the brow
        for v in np.linspace(-half, half, m):
            c = T.ray_cast(U.Vector(f.at((v, y, 2.0))), U.Vector(f.R @ A(0, 0, -1)))[0]
            if c is not None:
                needle(A(tuple(c)) - f.R @ A(0, 0, .10), f.R @ unit(unit(A(v * 1.1, 0, 1)) * np.sin(np.radians(stand)) + A(0, 1, 0) * np.cos(np.radians(stand))), long * f.k * .9, .15, False)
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


PAINT["StaticHedgehog"] = hedgehog_coat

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
    o = s.o
    parts = dict(Tail=(0, 15), Tail2=(9, 25), Tail3=(20, 36))                                                # each part looks only along its own stretch: the tail bends back to itself
    at = {n: about(o.LINE[a:z + 1]) for n, (a, z) in parts.items()}
    for n, (a, z) in parts.items():
        s.ground(n, lambda q, _: ramp((a + at[n](q)[0] * (z - a)) / 36, WINE, WINE * 1.1, RUSTY, AUTUMN, AUTUMN, AUTUMN, HONEY, HONEY), only=red)       # noqa: B023

    def tip(q):                                             # a cream end with one ring of long points
        t, g = at["Tail3"](q)
        return (t - .62) * 3.2 + teeth(g + 9, np.pi / 3, .75)
    s.mark("Tail3", tip, CREAM, .24, only=red)
    s.ground("Body|Neck|Leg..", lambda q, _: ramp((q[:, 2] - 1.3) / 2.2, HONEY, AUTUMN, RUSTY), only=red)
    top = lambda y: np.interp(y, (-3.0, -2.2, -1.4, -.6, .5, 1.5, 2.2), (4.0, 3.7, 3.36, 3.44, 3.62, 3.88, 3.6))        # noqa: E731
    s.mark("Body|Neck|Leg..", lambda q: q[:, 2] - top(q[:, 1]) + .30 + .20 * np.abs(q[:, 0]) + teeth(q[:, 1], .62, .42, .75), WINE, .26, only=red)
    low = lambda y: np.interp(y, (-3.0, -2.2, -1.4, -.6, .5, 1.5, 2.2), (3.4, 2.95, 2.35, 2.18, 2.62, 2.78, 2.9))       # noqa: E731
    s.mark("Body|Neck", lambda q: low(q[:, 1]) - q[:, 2] - teeth(q[:, 1] + .2, .55, .12), CREAM, .26, only=red)


PAINT["RunetailSquirrel"] = squirrel_coat

# ---------------------------------------------------------------- TidepoolPlatypus: waves
BARE["TidepoolPlatypus"] = dict(crisp=1, cubes=dict(keep="Jaw", stay={"Head": lambda lo, hi: lo[1] < -3.75}))         # its bill is horn
ABYSS, TIDE, SURF, SAND = A(10, 66, 156), A(26, 138, 226), A(126, 216, 252), A(255, 240, 206)
blue = lambda c: c[:, 2] > 1.25 * c[:, 0]                                                                        # noqa: E731


SHANKS = dict(FL=((1.55, -1.15, 1.62), (1.55, -1.85, .82)), FR=((-1.55, -.70, 1.62), (-1.52, -1.05, .82)), HL=((1.50, .95, 1.55), (1.45, 1.90, .88)), HR=((-1.50, 1.10, 1.55), (-1.45, 2.10, .88)))


def tidepool_platypus(a):
    U = fur()
    NOW["head"] = a.b.head
    n = 14                                                  # the water of the tide pool shines
    g = 2 * np.pi * np.arange(n) / n
    top, low = [(.86 * np.sin(q), .30 + 1.02 * np.cos(q), 4.10) for q in g], [(.80 * np.sin(q), .30 + .96 * np.cos(q), 3.92) for q in g]
    U.add(a, "BodyGlow", V.sheet([low, top], np.tile(A(255, 236, 130), (2, n, 1)), False))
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


PAINT["TidepoolPlatypus"] = platypus_coat

# ---------------------------------------------------------------- MoonRabbit: the moon as it grows
BARE["MoonRabbit"] = {}
SNOW, PEARL, DUSK, INK = A(250, 252, 255), A(214, 224, 252), A(140, 160, 236), A(40, 66, 190)


def moon_rabbit(a):
    U = fur()
    NOW["head"] = a.b.head
    for tag, x in (("L", 1), ("R", -1)):
        a.drop("Arm" + tag)                                 # new shoulders in one piece of work
        U.pauldron(a, "Arm" + tag, (1.52 * x, -.10, 4.72), (x, 0, -.10), (.98, 1.14, 1.02), U.STEEL, U.GILT, studs=3)
    a.drop("Body", (-1.2, -1.2, 5.0), (1.2, -.2, 5.3))
    legs = ["Body", "LegL", "LegR"]
    for lo, hi in (((.6, -1.6, 2), (1.5, -.7, 3.2)), ((-1.5, -1.6, 2), (-.6, -.7, 3.2)), ((1.5, -.4, 2), (2, .6, 3.2)), ((-2, -.4, 2), (-1.5, .6, 3.2)), ((.4, .7, 2), (1.2, 1.4, 3.2)), ((-1.4, .7, 2), (-.5, 1.6, 3.2))):
        U.T.wrap(a, "Body", lo, hi, on=legs, gap=.04)
    for tag in "LR":                                        # the greaves follow the shin
        U.T.wrap(a, "Shin" + tag, (-3, -3, .72), (3, 3, 3), out=(0, -.86, -.50), down=(0, .50, -.86), on=["Shin" + tag], gap=.03)
    empty(a, "Tail")
    add(a, "Tail", scut((0, 1.22, 3.30), .52, (DUSK, PEARL, SNOW, (255, 255, 255)), (0, 1, .55)))


ALL["MoonRabbit"] = moon_rabbit


def moon_coat(s):
    pale = lambda c: (c.min(1) > 90) & (c[:, 2] < 1.6 * c[:, 0])                                                 # noqa: E731
    s.ground("Body|Arm.|Leg.|Fore.|Shin.", lambda q, _: ramp((-q[:, 1] * .55 + .30 * (q[:, 2] - 3) + 1.0) / 2.0, PEARL, SNOW, SNOW), only=pale)
    s.ground("Head|Jaw", lambda q, _: ramp((q[:, 2] - 5.0) / 1.6, SNOW, SNOW, PEARL), only=pale)
    s.mark("Body", lambda q: q[:, 1] - .10 - .5 * np.abs(q[:, 0]) - scallops(q[:, 2], .50, .22), lambda q: ramp((q[:, 2] - 2.4) / 2.6, DUSK, INK), .26, only=pale)      # the night down its back
    s.mark("Leg.", lambda q: q[:, 1] + .55 * (q[:, 2] - 2.4) - .34 - scallops(q[:, 2] - .4 * q[:, 1], .50, .16), DUSK, .24, only=pale)
    s.mark("Fore.", lambda q: q[:, 1] + .10 - scallops(q[:, 2], .4, .12), DUSK, .24, only=pale)


PAINT["MoonRabbit"] = moon_coat

# ---------------------------------------------------------------- WindBunny: gusts of wind
BARE["WindBunny"] = {}
STORMY, MINT, FOAM, FROST = A(14, 78, 122), A(56, 210, 180), A(166, 250, 224), A(236, 252, 250)


def wind_bunny(a):
    NOW["head"] = a.b.head
    for tag, e, w in (("FL", (1.44, -.62, 2.72), (1.34, -1.62, 2.72)), ("FR", (-1.46, -.42, 2.62), (-1.22, -1.36, 2.18))):      # the wraps of a boxer follow the arm: they had been square frames
        e, w = A(e), A(w)
        for u0, u1 in ((.14, .38), (.42, .66)):
            fur().newcuffs(a, "Shin" + tag, [e, w, w * 1.3 - e * .3], u0, u1, (236, 246, 252), (255, 132, 186), keep=(), on=["Shin" + tag, "Leg" + tag], most=.7, up=(0, 0, 1), out=.10)
    empty(a, "Tail")
    add(a, "Tail", scut((0, 1.98, 2.36), .56, ((150, 214, 216), (214, 246, 244), FROST, (255, 255, 255)), (0, 1, .62)))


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


PAINT["WindBunny"] = wind_coat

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


PAINT["StarhopKangaroo"] = roo_coat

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


PAINT["EarthdiverBeaver"] = beaver_coat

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
