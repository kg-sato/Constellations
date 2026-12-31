"""SunScarab as a boss (docs/BOSS_REVEALS.md): a beetle as a walking fortress. A broad dome of black glass plates with fire in its seams, a shield over the shoulders, six legs like buttresses, a head
like a shovel; on it stands its horn, the half black sun with gold rays (sign_SunScarab.py), and over that two great horns hold the burning ball.
    python tools/art/beasts_boss/SunScarab.py [out=<folder>]        writes SunScarab.glb, .json to assets/models/BeastsBoss (no Blender); _shot.py draws it, _check.py checks it
Part names, hinges and effect places are those of the pet. New: LegM, ShinM, the middle pair of legs (PetGait walks on six). ArmL and ArmR, once its lifted front legs, are the two horns now.
Shards, Hours and Lotus are gone (a speck in the ball keeps their names). Its wings are drawn open. Closed they lie hidden under the cases with this row in src/client/Pets/WingFolds.luau (tools/wing_folds.py does not know the cases and lays them through the dome):
    SunScarab = { WingL = { 0.547, 0.699, -0.460, 2.226 }, WingR = { 0.547, -0.699, 0.460, 2.226 } }
Units are studs of the game: x = its left, -y = its front, z = up."""
import numpy as np

import sign_SunScarab as sign
from _stone import A, H, Kit, along, curve, turn, unit

STUDS = 24.0                                                # so high it stands in the game (the pet of today: 15)
TONES = dict(stone=(50, 40, 54), deep=(15, 11, 18), clear=(96, 74, 94), rim=(232, 160, 52), gold=(222, 138, 26), pale=(255, 222, 112), aura=(112, 34, 16), under=(18, 12, 18), face=(66, 50, 66), mouth=(120, 30, 14), claw=(214, 150, 58), crust=(34, 18, 22), ruby=(92, 24, 28))
RED, FIRE, AMBER, SUN = (255, 74, 22), (255, 112, 28), (255, 158, 48), (255, 214, 110)                        # its fire from the tail to the ball

SIDE = (1, -1)
TAG = {1: "L", -1: "R"}


# ------------------------------------------------------------------------------------------------ the dome

def shell(rows, low, fat=.72):
    """a vault: rows = (y, half its width, how high its back is); -> f(degrees from the top, y) = (place, way out)"""
    Q = A(rows)

    def at(a, y):
        w, t = (np.interp(y, Q[:, 0], Q[:, i]) for i in (1, 2))
        s, c = np.sin(np.radians(a)), np.cos(np.radians(a))
        return A(w * np.sign(s) * abs(s) ** fat, y, low + (t - low) * np.sign(c) * abs(c) ** fat)

    def both(a, y):
        d = np.cross(at(a + 2, y) - at(a - 2, y), at(a, y + .3) - at(a, y - .3))
        d = unit(d)
        return at(a, y), d if d @ (at(a, y) - A(0, y, low)) > 0 else -d
    return both


BACK = shell([(-1.4, 9.4, 13.6), (2.0, 10.6, 15.2), (6.0, 10.8, 15.4), (10.5, 9.4, 13.6), (14.4, 6.6, 10.4), (17.0, 3.4, 7.2)], 4.2)
CHEST = shell([(-9.2, 6.0, 9.6), (-6.4, 8.8, 12.4), (-3.4, 10.0, 14.0), (-1.9, 10.2, 14.4)], 4.0)


def patch(w, part, f, a, y, s=1, edge=("front",), **more):
    """a plate of the vault between two angles and two places of its length (y = back, front)"""
    c = [[f(s * q, v) for q in (a if s > 0 else a[::-1])] for v in y]
    edge = [{"out": "x1" if s > 0 else "x0"}.get(e, e) for e in edge]
    return w.armour(part, [[p for p, _ in r] for r in c], [[n for _, n in r] for r in c], edge=edge, **more)


def body(w):
    # the inner body: dark, with bars of fire across its back, which show when its cases open
    b = w.block("Body", (0, 0, 0), None, .5)
    b.box((-6.5, 6.5), (-7, 11), (3.2, 8), .8, "under").box((-7, 7), (-4, 9), (5, 11.5), .8, "under").box((-4, 4), (9, 14.4), (3.8, 7.5), .8, "under")
    b.box((-2.6, 2.6), (12, 16.6), (4.2, 6.3), .5, "stone").box((-1.7, 1.7), (12, 17.4), (4.2, 5.4), .4, "stone").paint((-9, 9), (16.2, 99), (5.6, 9), "rim")                     # the end of its body
    for y, x in ((-4.6, 4), (-1.4, 5), (1.8, 5), (5.0, 5), (8.2, 4)):                                           # and across its belly
        w.light("BodyGlow", FIRE, (0, y, 3.2)).box((-x, x), (-.45, .45), (-.3, 0))
    for y, x, z in ((.4, 5.4, 11.5), (3.4, 5.8, 11.5), (6.4, 5.4, 11.5), (10.6, 3.2, 7.5)):
        w.light("BodyGlow", FIRE, (0, y, z)).box((-x, x), (-.6, .6), (0, .3)).box((-x + 1.2, x - 1.2), (-.9, .9), (0, .3))
    # its shoulder shield, five plates broad and two long
    how = dict(thick=.9, light=("BodyGlow", FIRE), near=(FIRE, .40), groove=.2, bits=3)
    patch(w, "Body", CHEST, (-27, 27), (-1.9, -5.4), **how)
    patch(w, "Body", CHEST, (-34, 34), (-5.4, -9.2), **how)
    for s in SIDE:
        for a, y in (((27, 60), (-1.9, -5.4)), ((60, 99), (-1.9, -5.4)), ((34, 68), (-5.4, -9.2)), ((68, 99), (-5.4, -9.2))):
            patch(w, "Body", CHEST, a, y, s, **how)
        # its two wing cases: long plates from front to back, their joints lie like those of a wall
        t, part = TAG[s], "Case" + TAG[s]
        for a, ys in (((1.6, 23), (-1.4, 5.4, 11.4, 17.0)), ((23, 47), (-1.4, 3.0, 9.4, 17.0)), ((47, 72), (-1.4, 6.0, 12.0, 17.0)), ((72, 98), (-1.4, 3.6, 10.0, 17.0))):
            for y1, y0 in zip(ys, ys[1:]):
                patch(w, part, BACK, a, (y0, y1), s, ("out", "front") if y1 < 0 else ("out",), thick=.6, light=(part + "Glow", RED), near=(RED, .30), groove=.19)
        w.pivot[part] = A(s * .6, -1.2, 13.2)
    w.pivot["Body"] = A(0, 1.0, 5.0)


# ------------------------------------------------------------------------------------------------ legs

LEGS = dict(F=((7.4, -5.0, 5.4), (13.0, -9.0, 8.6), (15.0, -12.6)), M=((9.4, 2.2, 5.2), (15.6, 1.8, 8.9), (18.2, 1.6)), H=((8.0, 9.4, 5.2), (13.4, 13.2, 8.5), (15.4, 16.8)))


def legs(w):
    for key, (hip, knee, foot) in LEGS.items():
        for s in SIDE:
            m, tag = A(s, 1, 1), key + TAG[s]
            hip_, knee_, foot_ = A(hip) * m, A(knee) * m, A(*foot, 0) * m
            d = unit(knee_ - hip_)
            b = w.limb("Leg" + tag, hip_ - d * 1.6, knee_ - d * .3, [(0, 1.2, 1.2, 1.2), (.24, 1.5, 1.5, 1.8), (.60, 1.5, 1.5, 1.8), (.66, 1.2, 1.2, 1.2), (.70, 1.5, 1.5, 1.8), (1, 1.2, 1.2, 1.5)], (0, -s, 0), rc=.4)
            for q in (.60, 1.0):                            # each plate of the thigh ends in a pale edge
                b.paint((-9, 9), (q * b.long - .3, q * b.long + .1), (.3, 9), "rim")
            out = unit((foot_ - knee_) * (1, 1, 0))
            R = np.stack([np.cross(out, (0, 0, 1)), out, (0, 0, 1)], 1)
            buttress(w, "Shin" + tag, A(*knee_[:2], 0), R, knee[2], np.linalg.norm((foot_ - knee_)[:2]))
            w.pivot["Leg" + tag], w.pivot["Shin" + tag] = hip_, knee_
            if key == "M":
                w.fresh["Leg" + tag] = dict(parent="Body", kind="part", motion="leg")
                w.fresh["Shin" + tag] = dict(parent="Leg" + tag, kind="part", motion="shin")


def buttress(w, part, o, R, k, r):
    """a shin like the buttress of a wall: a dark core, three plates over each other, each with a tooth outside, fire between them, a foot like a plinth with three claws. y = outwards, z = up"""
    def tint(tone, V, N):
        c = w.plain(tone, V, N)
        z = np.clip(V[:, 2:] / k, 0, 1)
        return c * (.62 + .55 * z) if tone == "stone" else c
    inner, outer = (lambda z: np.interp(z, (0, k), (r - 1.7, -1.3))), (lambda z: np.interp(z, (0, k), (r + 1.1, 1.0)))
    b = w.block(part, o, R, H, tint)
    b.outline((-.9, .9), [(inner(k) + .3, k + .6), (outer(k) - .3, k + .6), (outer(.6) - .3, .6), (inner(.6) + .3, .6)], "deep")
    for z1, z0, x in ((k + 1.2, k * .62, 1.5), (k * .57, k * .33, 1.5), (k * .28, .9, 1.8)):
        b.outline((-x, x), [(inner(z1), z1), (outer(z1), z1), (outer(z0) + .5, z0 + .6), (outer(z0) + .5, z0), (inner(z0), z0)], "stone")
        b.ops.append(("outline", ([-9, 9], A([(inner(z0) - 1, z0 + .3), (outer(z0) + 2, z0 + .3), (outer(z0) + 2, z0 - .1), (inner(z0) - 1, z0 - .1)])), 0, 2.0, "rim", None))
    q = w.light(part + "Glow", FIRE, A(o) + R @ A(.013, .02, .03), R, H)
    z0, z1, y = round(k * .74 / H) * H, round((k + .2) / H) * H, round(r * .24 / H) * H                    # loopholes as in the wall of a fortress, in both sides and in front
    for e in (1, -1):
        b.box((e * 1.35 - .3, e * 1.35 + .3), (y - .3, y + .6), (z0, z1), 0, cut=True)
        w.light(part + "Glow", FIRE, A(o) + R @ A(e * .1, .02, 0), R, H).box((e * 1.05 - .15, e * 1.05 + .15), (y - .3, y + .6), (z0 + .3, z1 - .3))
    q2 = w.light(part + "Glow", FIRE, A(o) + R @ A(.01, .2, .02), R, H)
    for z in np.arange(z0, z1 - .1, H):
        y = round(outer(z + H / 2) / H) * H
        b.box((-.3, .3), (y - .3, 99), (z, z + H), 0, cut=True)
        q2.box((-.3, .3), (y - .6, y - .3), (z, z + H))
    for z in (k * .595, k * .305):
        z = round(z / H) * H
        q.box((-1.3, 1.3), (inner(z) + .2, outer(z) - .1), (z - .16, z + .16))
    b.box((-1.8, 1.8), (r - 2.1, r + 1.5), (0, .9), 0, "stone")
    for x in (-1.2, 0, 1.2):
        b.box((x - .45, x + .45), (r + 1.5, r + 2.4), (0, .9), 0, "claw").box((x - .45, x + .45), (r + 2.4, r + 3.0), (0, .6), 0, "claw").box((x - .3, x + .3), (r + 3.0, r + 3.6), (0, .3), 0, "pale")


# ------------------------------------------------------------------------------------------------ head, horn, jaw

HEAD, NOD, SIZE = A(0, -8.4, 7.9), 8, 8.0


def head(w):
    R = turn(x=NOD)

    def tint(tone, V, N):                                   # its face stands out from its body: smoked glass, lit from below by its mouth
        return w.plain({"stone": "face"}.get(tone, tone), V, N)
    b = w.block("Head", HEAD, R, H, tint)
    b.box((-3.3, 3.3), (-3.9, 1.2), (-1.5, 1.8), .5, "stone").box((-3.9, 3.9), (-3.3, .3), (.9, 2.4), .4, "stone")
    flat = np.stack([R @ A(0, 0, 1), R @ A(-1, 0, 0), R @ A(0, -1, 0)], 1)                                      # the shovel: the other half of the black sun, it lies on its face; five teeth
    disc = lambda r: A([(r, -1), *[(r * np.cos(t), r * np.sin(t)) for t in np.linspace(0, np.pi, 40)], (-r, -1)])      # noqa: E731
    q = w.block("Head", b.at((0, -2.4, -1.17)), flat, H, tint).outline((-.6, .6), disc(4.5), "stone")
    for a in (0, 34, -34, 68, -68):
        q = w.block("Head", b.at((0, -2.4, -1.23)), R @ turn(z=-a), H * 1.03, tint)
        q.box((-2.5 * H, 2.5 * H), (-18 * H, -11 * H), (-1.5 * H, 1.5 * H), 0, "gold").box((-1.5 * H, 1.5 * H), (-20 * H, -11 * H), (-1.5 * H, .5 * H), 0, "gold").box((-.5 * H, .5 * H), (-22 * H, -11 * H), (-1.5 * H, -.5 * H), 0, "pale")
    b.box((-2.1, 2.1), (-4.8, -.6), (-1.8, -1.5), 0, "mouth")                                                    # the roof of its mouth and the fire in its throat: both show when the jaw drops
    w.light("HeadMawGlow", AMBER, b.at((0, -1.5, -2.4)), R).box((-1.5, 1.5), (-.3, 0), (-.9, .6)).box((-.9, .9), (-.6, 0), (-1.2, .3))
    b.box((-.9, .9), (-6.6, -4.2), (-.6, -.3), 0, "clear").box((-1.2, 1.2), (-5.1, -3.6), (-.3, .6), .2, "stone").box((-.6, .6), (-5.4, -3.6), (0, 1.2), 0, "clear")               # a ridge down its middle
    for s in SIDE:
        o, n = b.at((s * 2.55, -3.95, .72)), R @ turn(z=s * 36) @ turn(y=-s * 20)
        x = lambda a, z: sorted((a * s, z * s))             # noqa: E731, B023    from the nose to the temple
        w.light("Eye" + TAG[s] + "Glow", SUN, o, n, .2).box(x(-1.2, 1.4), (-.4, .4), (-.4, .2)).box(x(-.4, 1.4), (-.4, .4), (-.4, .4))
        w.block("Eye" + TAG[s], o, n, .2).box((-.4, .4), (0, .2), (-.2, 0), 0, "rim")
        w.block("Lid" + TAG[s], o, n, .2, tint).box((-1.4, 1.4), (-.6, .4), (-.6, .6), 0, "stone")
        q = w.block("Head", o, n, H * .9, tint)             # a brow like a beam, a cheek under the eye
        q.box(x(-1.89, 2.16), (-1.08, 1.08), (.54, 1.35), 0, "stone").box(x(-.81, 2.7), (-.81, 1.08), (1.35, 1.89), 0, "clear").box(x(-1.62, 1.89), (-.54, 1.08), (-1.08, -.54), 0, "stone")
        q.paint((-9, 9), (-1.2, -.8), (.5, .8), "rim")
        e = "Ear" + TAG[s]                                  # its feelers: short and thick, with a fan of three blades
        w.pivot[e] = b.at((s * 3.0, -2.1, -.1))
        w.limb(e, w.pivot[e], b.at((s * 5.6, -3.0, .9)), [(0, .6, .6, .6), (1, .6, .6, .6)], tint=tint)
        w.block(e, b.at((s * 5.2, -3.0, .7)), R @ turn(z=s * 14), H, tint).box((-.6, .6), (-.9, .9), (-.6, .6), 0, "stone")
        for i, (a, long) in enumerate(((22, 5.0), (54, 6.0), (86, 5.0))):
            r = R @ turn(z=s * 14) @ turn(y=s * a)
            q = w.limb(e, b.at((s * 5.2, -2.9 - .1 * i, .7)), b.at((s * 5.2, -2.9 - .1 * i, .7)) + r @ A(0, 0, long), [(0, .45, .45, .45), (.3, .75, .6, .6), (.8, .6, .45, .45), (1, .3, .3, .3)], (np.cos(np.radians(a)), 0, -s * np.sin(np.radians(a))), tint=tint)
            q.paint((-9, 9), (long * .8 - .1, 99), (-9, 9), "gold")
    # the jaw: two great hooks
    G = R @ turn(x=2)
    j = w.block("Jaw", b.at((0, -1.2, -1.9)), G, H, tint)
    j.box((-2.4, 2.4), (-3.6, .3), (-1.5, -.3), .3, "stone").box((-1.5, 1.5), (-3.3, .3), (-.6, 0), 0, cut=True).box((-1.5, 1.5), (-3.3, .3), (-.9, -.6), 0, "mouth")
    w.light("JawGlow", AMBER, j.at((.03, -.5, -.5)), G).box((-1.2, 1.2), (-1.5, .6), (-.3, 0)).box((-.6, .6), (-2.4, .6), (-.3, 0))
    for s in SIDE:
        p = curve([j.at((s * x, y, z)) for x, y, z in ((1.9, -1.8, -.8), (4.4, -4.4, -1.0), (5.0, -7.6, -.5), (3.4, -10.6, .2), (.9, -12.0, .8))], 6)
        for i, r in enumerate((1.25, 1.15, .95, .72, .46)):
            d = unit(p[i + 1] - p[i])
            q = w.limb("Jaw", p[i] - d * .35 * r, p[i + 1] + d * .25 * r, [(0, r, r, r), (.55, r * .86, r * .86, r * .86), (1, r * .7, r * .7, r * .7)], (0, 0, 1), rc=.2, tint=tint, tone=("stone", "stone", "stone", "gold", "pale")[i])
            if i < 3:
                q.paint((-9, 9), (q.long * .55 - .3, q.long * .55 + .05), (-9, 9), "rim")
        w.limb("Jaw", p[2] + (0, .4, 0), p[2] + (-s * 2.1, -.5, 0), [(0, .6, .6, .6), (.6, .35, .35, .35)], (0, 0, 1), tint=tint, tone="gold")
    w.pivot.update(Head=HEAD, Jaw=b.at((0, -1.2, -1.9)))
    C = R @ turn(x=-4)
    for name, got in sign.crown(SIZE).items():
        for p in got:
            p["V"] = p["V"] @ C.T + b.at((0, -1.8, 2.6))
        w.add({"Light": "HeadGlow"}.get(name, "Head"), got, sign.LIGHT if name == "Light" else None)
    b.jaw = j
    return b


# ------------------------------------------------------------------------------------------------ the horns and the ball

BALL, ROUND = A(0, -9.4, 23.4), 3.7


def horns(w):
    def lit(tone, V, N):                                    # the ball shines on them
        d = BALL - V
        k = np.clip((unit(d) * N).sum(1, keepdims=True), 0, 1) * np.clip(1.5 - np.linalg.norm(d, axis=1, keepdims=True) / 9, 0, 1) * .5
        return w.plain(tone, V, N) * (1 - k) + A(FIRE) * k
    for s in SIDE:
        t = TAG[s]
        p = curve([A(s * x, y, z) for x, y, z in ((6.2, -4.8, 12.0), (8.7, -5.4, 16.0), (9.2, -7.0, 20.6), (7.2, -9.0, 25.0), (3.3, -10.4, 27.8))], 6)
        for i, r in enumerate((2.3, 2.0, 1.65, 1.3, .9)):
            d = unit(p[i + 1] - p[i])
            tone = "stone" if i < 4 else "gold"
            q = w.limb("Arm" + t, p[i] + d * .12, p[i + 1] + d * .12, [(0, r * .8, r * .8, r * .8), (.10, r, r, r), (.52, r * .92, r * .92, r * .92), (.86, r * .84, r * .84, r * .84), (1, r * .7, r * .7, r * .7)], (0, s, 0), rc=.4, tone=tone, tint=lit)
            q.paint((-9, 9), (q.long * .86 - .3, q.long * .86 + .05), (-9, 9), "rim" if i < 4 else "pale")
            if i:                                           # fire in its joints
                w.limb("Arm" + t, p[i] - d * .5, p[i] + d * .5, [(0, r * .5, r * .5, r * .5), (1, r * .5, r * .5, r * .5)], (0, s, 0), tone="deep")
                e = w.light("Arm" + t + "Glow", AMBER, p[i], along(p[i] - d, p[i] + d, (0, s, 0)), H * .8)
                k = round(r * .84 / (H * .8)) * H * .8
                e.box((-k, k), (-H * .8, H * .8), (-k, k))
        w.pivot["Arm" + t] = p[0]
    # the ball: fire that breaks its crust of black glass; in front and on top the crust is gone
    R, h = turn(x=12, y=20, z=30), .5
    w.light("SunGlow", SUN, BALL + (.05, .06, .04), R, h).egg((0, 0, 0), ROUND, power=2.0)
    k = np.arange(15) + .5                                  # the plates: what lies nearest to one of fifteen places on it
    way = np.stack([np.sin(np.arccos(1 - k / 7.5)) * np.cos(k * 2.4), np.sin(np.arccos(1 - k / 7.5)) * np.sin(k * 2.4), 1 - k / 7.5], 1)
    free = np.argsort(-(way @ R.T) @ unit(A(.2, -1, .55)))[[0, 2, 5]]

    def carve(full, X, Y, Z):
        P = unit(np.stack([X, Y, Z], -1))
        d = np.arccos(np.clip(P @ way.T, -1, 1))
        order = np.sort(d, -1)
        full[(order[..., 1] - order[..., 0] < .27) | np.isin(d.argmin(-1), free) | (X * X + Y * Y + Z * Z < (ROUND - .1) ** 2)] = 0

    def tint(tone, V, N):
        d = np.sort(np.arccos(np.clip(unit((V - BALL) @ R) @ way.T, -1, 1)), 1)
        e = np.clip(1.25 - (d[:, 1:2] - d[:, :1]) / .75, 0, 1)                                                    # its edges glow
        return w.plain(tone, V, N) * (1 - e) + A(RED) * e
    b = w.block("Sun", BALL, R, h, tint).egg((0, 0, 0), ROUND + .55, "crust", power=2.0)
    b.carve, b.ledge = carve, False
    w.pivot["Sun"] = BALL
    for n in ("Shards", "Hours", "Lotus"):
        w.pivot[n] = BALL


def wings(w):
    """a pair of long wings of ruby glass, veins of fire in them, a beam of black glass along the front edge; closed they lie on its back"""
    outline = A([(0, 1.5), (6, 3.9), (12, 5.7), (16.2, 5.9), (18.4, 4.4), (18.7, 2.0), (16.6, -1.3), (12.6, -4.0), (8.2, -5.3), (4.2, -4.4), (1.6, -2.4), (0, -1.5)])
    heart = outline * (.955, .88) + (.1, -.02)
    lines = [((3.0, 1.5), (15.8, 3.9), .22, .62), ((3.2, .5), (16.0, 1.2), .24, .72), ((3.2, -.7), (12.6, -2.0), .24, .66), ((2.8, -1.7), (8.2, -3.7), .2, .52)]
    w.tips = {}
    for s in SIDE:
        t = TAG[s]
        u = unit(A(s, .36, .44))
        v = A(-s * .3, -.16, 1.0)
        v = unit(v - u * (v @ u))
        o = A(s * 6.6, -1.65, 12.2)
        w.sheet("Wing" + t, o, np.stack([np.cross(u, v), u, v], 1), outline, heart, [("Wing" + t + "Glow", FIRE, lines)], [((-.4, .5), (8, 3.6), .95, .7, "stone", 1), ((7.6, 3.5), (17.4, 5.0), .7, .35, "stone", 1)], tones=("rim", "ruby", "aura"), shade=(.55, 1.35))
        w.pivot["Wing" + t] = o
        w.tips[t] = o + u * 18 + v * 3.6


def make():
    w = Kit("SunScarab", TONES)
    body(w)
    legs(w)
    h = head(w)
    horns(w)
    wings(w)
    return w, h


if __name__ == "__main__":
    w, h = make()
    spots = dict(Mouth=h.jaw.at((0, -4.2, .3)), Heart=A(0, -2, 8), Sun=BALL, Lotus=BALL - (0, 0, ROUND), HandL=A(3.3, -10.4, 27.8), HandR=A(-3.3, -10.4, 27.8), WingL=w.tips["L"], WingR=w.tips["R"])
    w.save(STUDS, spots, A(0, 2, 6), 1.6)
