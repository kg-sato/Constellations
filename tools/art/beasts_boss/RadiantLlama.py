"""RadiantLlama as a boss (docs/BOSS_REVEALS.md): a colossus of temple stone and gold. Four legs like pillars on two-toed feet, a trunk of great courses of stone, a neck like a tower of steps that
rises storey by storey, in every storey a stepped window full of the morning; behind it a mane of stepped rays like a rising sun, on its stern head the gate of the sunrise (sign_RadiantLlama.py).
    python tools/art/beasts_boss/RadiantLlama.py [out=<folder>]        writes RadiantLlama.glb, .json to assets/models/BeastsBoss (no Blender); _shot.py draws it, _check.py checks it
Part names, hinges and effect places are those of the pet. Silk, Stars and the whiskers are gone (a speck in its body keeps their names).
Units are studs of the game: x = its left, -y = its front, z = up."""
import numpy as np

import sign_RadiantLlama as sign
from _stone import A, H, Kit, along, curve, turn, unit  # noqa: F401
from SunScarab import patch, shell

STUDS = 28.0                                                # so high it stands in the game (the pet of today: 14)
TONES = dict(stone=(176, 78, 72), deep=(56, 18, 32), clear=(216, 128, 104), rim=(255, 200, 92), gold=(238, 150, 38), pale=(255, 226, 140), aura=(122, 30, 52), under=(70, 26, 40), face=(196, 94, 84), brow=(140, 46, 58), lip=(248, 190, 146), ear=(255, 212, 170), mouth=(120, 26, 60), nose=(74, 26, 48), tooth=(255, 246, 226))
DAWN = [(8, (255, 112, 136)), (15, (255, 122, 112)), (21, (255, 148, 94)), (27, (255, 184, 86)), (32, (255, 218, 120))]                   # (height, colour) of the morning in it: rose below, gold above
dawn = lambda z: tuple(int(np.interp(z, [h for h, _ in DAWN], [c[i] for _, c in DAWN])) for i in range(3))       # noqa: E731
EYE = (255, 240, 190)
SIDE = (1, -1)
TAG = {1: "L", -1: "R"}


def window(w, b, part, glow, colour, o, R, rows, deep, h=H, side=0, mid=0.0):
    """a stepped window in the front of a block (-y in its frame), or with side = 1, -1 in its left or right: cut in, a dark border round it, full of light. rows = (from, to in height, half width),
    b = the block it lies in, deep = how far that wall is from its middle, mid = where the middle of the window lies along it"""
    def put(q, x, a, z, how, *more):                        # x = across the window, a..z = how far out, how = what to do with the block
        out = sorted((side * a, side * z)) if side else (-z, -a)
        getattr(q, how)(*((out, (mid - x, mid + x)) if side else ((mid - x, mid + x), out)), *more)
    for a, z, x in rows:
        put(b, x + h, deep - h, deep + .1, "paint", (a - h, z + h), "aura")
        put(b, x, deep - h, 99, "box", (a, z), 0, "aura", True)
    q = w.light(glow, colour, A(o) + R @ (A(side * .12, .01, .02) if side else A(.01, -.12, .02)), R, h)
    for a, z, x in rows:
        put(q, x, deep - 2 * h, deep - h, "box", (a, z))


# ------------------------------------------------------------------------------------------------ the trunk

TRUNK = shell([(-8.4, 3.0, 16.0), (-6.6, 4.5, 17.6), (-2.6, 4.9, 18.0), (1.6, 4.2, 17.0), (5.4, 4.6, 17.6), (8.4, 4.2, 16.8), (9.6, 3.6, 15.8)], 10.8, .46)


def course(b, X, Y, t):
    """a joint between two courses of stone runs along the flank"""
    x = round(X * .5 / H) * H
    b.box((x, x + H), (H, Y - H), (t - H, 9), 0, cut=True)


def trunk(w):
    b = w.block("Body", (0, 0, 0), None, .5)
    b.box((-2.4, 2.4), (-7.4, 9.0), (10.4, 14.2), .5, "under").box((-3.4, 3.4), (-6.5, 8.5), (10.4, 16), .8, "under").box((-3.4, 3.4), (-6, 8), (10.0, 10.7), .5, "stone")
    for a, ys in (((-24, 24), (-8.4, -3.4, 1.0, 5.6, 9.6)), ((24, 58), (-8.4, -5.0, -.6, 3.6, 7.2, 9.6)), ((58, 101), (-8.4, -2.8, 2.2, 6.8, 9.6))):
        for s in SIDE if a[0] > 0 else (1,):
            for y1, y0 in zip(ys, ys[1:]):
                patch(w, "Body", TRUNK, a, (y0, y1), s, ("front",), thick=.6, groove=.15, shape=course if a[0] > 50 else None)
    # its breast: a block like a gatehouse, with the largest window
    R = turn(x=-6)
    o = A(0, -7.0, 10.6)
    b = w.block("Body", o, R, H)
    b.box((-3.6, 3.6), (-1.8, 1.5), (0, 5.4), 0, "stone").box((-3.0, 3.0), (-2.1, 1.5), (-.6, 6.0), 0, "stone").box((-3.9, 3.9), (-2.1, 1.5), (4.5, 5.1), 0, "stone")
    b.paint((-9, 9), (-9, 9), (4.8, 5.1), "rim")
    for z, x in ((-.3, 2.1), (2.7, 1.8), (3.3, 1.5), (3.9, .9)):                                                # a door with a frame of gold, joints between the stones beside it
        b.box((-x, x), (-2.4, -1.8), (z, z + (3.0 if z < 0 else .6)), 0, "gold")
    for z in (1.2, 3.0):
        b.box((2.4, 9), (-9, -1.8), (z, z + .3), 0, cut=True, both=True)
    window(w, b, "Body", "BodyGlow", dawn(11), o, R, [(0, 2.7, 1.5), (2.7, 3.3, 1.2), (3.3, 3.9, .6)], 2.1)
    # its rump: two courses
    b = w.block("Body", A(0, 8.7, 10.8), turn(x=6), H)
    b.box((-3.3, 3.3), (0, 1.5), (0, 2.7), 0, "stone").box((-3.0, 3.0), (0, 1.5), (3.0, 5.1), 0, "stone").box((-3.0, 3.0), (0, 1.2), (0, 5.1), 0, "deep")
    b.box((-3.0, 3.0), (1.5, 1.8), (.3, 2.4), 0, "stone").box((-2.7, 2.7), (1.5, 1.8), (3.3, 4.8), 0, "stone")
    for z in (2.7, 5.1):
        b.paint((-9, 9), (-9, 9), (z - .3, z), "rim")
    w.pivot["Body"] = A(0, 0, 12.2)
    # the tail: short, it stands up in steps
    R, o = turn(x=-24), A(0, 9.0, 15.6)
    b = w.block("Tail", o, R, H)
    for z, hi, x, y in ((-1.2, 1.5, 1.2, .9), (1.5, 3.9, 1.5, 1.2), (3.9, 5.4, 1.2, .9), (5.4, 6.6, .6, .6)):
        b.box((-x, x), (-y, y), (z, hi), 0, "stone" if z < 3 else "gold")
        b.paint((-9, 9), (-9, 9), (hi - .3, hi), "rim")
    w.pivot["Tail"] = o


# ------------------------------------------------------------------------------------------------ the legs

LEGS = dict(FL=((3.9, -4.6, 13.2), (4.2, -5.8, 8.1), (4.2, -6.3)), FR=((-3.9, -4.6, 13.2), (-4.2, -4.4, 8.1), (-4.2, -4.2)), HL=((3.7, 6.2, 13.2), (4.1, 5.2, 8.4), (4.1, 6.6)), HR=((-3.7, 6.2, 13.2), (-4.1, 5.8, 8.4), (-4.1, 7.6)))


def legs(w):
    for tag, (hip, knee, foot) in LEGS.items():
        s, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        hip, knee, foot = A(hip), A(knee), A(*foot, 0)
        # the shoulder: a great plate with a stepped band of light
        R = np.stack([A(1, 0, 0), unit(np.cross(unit(hip - knee), A(1, 0, 0))), unit(hip - knee)], 1)                    # x to the left, y to the back, z up along the thigh
        b = w.block("Leg" + tag, knee, R, H)
        L = np.linalg.norm(hip - knee)
        wide = 2.4 if front else 2.7
        b.box((-1.5, 1.5), (-1.5, 1.5), (-1.2, L + 1), 0, "deep")
        for z0, z1, x, y in ((.3, 1.8, 1.5, 1.5), (2.1, L - .6, 1.8, wide - .3), (L - .3, L + 3.0, 1.8, wide)):
            b.box((-x, x), (-y, y), (z0, z1), 0, "stone")
            b.box((-x + .3, x - .3), (-y - .3, y + .3), (z0 + .3, z1 - .3), 0, "stone")
            b.box((-x - .3, x + .3), (-y + .3, y - .3), (z0 + .3, z1 - .3), 0, "stone")
            b.paint((-9, 9), (-9, 9), (z1 - .3, z1), "rim")
        t, z0 = "Leg" + tag + "Glow", round((L - .3) / H) * H                                                    # a stepped band of light in the upper plate
        for y, a, z in ((.9, .6, .9), (1.5, .9, 1.8)):
            b.paint((s * 1.7, s * 9), (-y - .3, y + .3), (z0 + a - .3, z0 + z + .3), "aura")
            b.box(sorted((s * 1.8, s * 9)), (-y, y), (z0 + a, z0 + z), 0, cut=True)
            w.light(t, dawn(12), knee + R @ A(s * .12, .01, .02), R, H).box(sorted((s * 1.5, s * 1.8)), (-y, y), (z0 + a, z0 + z))
        # the pillar
        z = knee[2]
        at = lambda h: A(*(knee + (foot - knee) * (1 - h / knee[2]))[:2], h)                                        # noqa: E731, B023
        lean = np.stack([A(1, 0, 0), unit(np.cross(unit(knee - foot), A(1, 0, 0))), unit(knee - foot)], 1)
        b = w.block("Shin" + tag, at(0) + (0, 0, 2.1), lean, H)
        top = z - 2.1
        b.box((-1.5, 1.5), (-1.5, 1.5), (-.3, top - .6), 0, "deep")
        for x in (-1.2, 0, 1.2):                            # flutes
            b.box((x - .3, x + .3), (-1.8, 1.8), (0, top - 1.5), 0, "stone").box((-1.8, 1.8), (x - .3, x + .3), (0, top - 1.5), 0, "stone")
        b.box((-2.1, 2.1), (-2.1, 2.1), (top - 1.2, top - .6), 0, "stone").box((-2.4, 2.4), (-2.4, 2.4), (top - .6, top), 0, "stone").box((-1.5, 1.5), (-1.5, 1.5), (top, top + .9), 0, "deep")
        b.paint((-9, 9), (-9, 9), (top - .3, top), "rim")
        q = w.light("Shin" + tag + "Glow", dawn(8), at(0) + lean @ A(.01, .01, 2.12), lean, H)
        q.box((-1.8, 1.8), (-1.8, 1.8), (top - 1.5, top - 1.2))
        # the foot: a plinth, two toes with a nail of gold
        o = at(0)
        f = w.block("Shin" + tag, o, None, H)
        f.box((-2.1, 2.1), (-2.1, 2.1), (1.5, 2.1), 0, "stone").box((-2.4, 2.4), (-2.1, 2.4), (0, 1.5), 0, "stone").paint((-9, 9), (-9, 9), (1.8, 2.1), "rim")
        for e in SIDE:
            f.box(sorted((e * .3, e * 2.1)), (-3.9, 0), (0, 1.5), 0, "stone").box(sorted((e * .6, e * 1.8)), (-4.5, -3.9), (0, 1.2), 0, "gold").box(sorted((e * .6, e * 1.8)), (-5.1, -4.5), (0, .6), 0, "pale")
        f.box((-.3, .3), (-9, -2.1), (0, 9), 0, cut=True)
        w.pivot["Leg" + tag], w.pivot["Shin" + tag] = hip, knee


# ------------------------------------------------------------------------------------------------ the neck: a tower

NECK = A([(0, -4.8, 15.4), (0, -5.9, 19.0), (0, -6.4, 23.0), (0, -6.5, 27.0), (0, -6.9, 31.4)])
STOREYS = ((3.3, 3.0, 2.6), (3.0, 2.7, 2.5), (2.7, 2.7, 2.4), (2.7, 2.4, 2.3), (2.4, 2.4, 2.2), (2.1, 2.1, 2.1), (2.1, 2.1, 2.0), (1.8, 1.8, 1.9))                    # half width, half depth, height


def neck(w):
    p = curve(NECK, 60)
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = 0
    k = long[-1] / sum(q[2] for q in STOREYS)
    for i, (x, y, high) in enumerate(STOREYS):
        a, z = (A([np.interp(v, long, c) for c in p.T]) for v in (s, s + high * k))
        s += high * k
        up = unit(z - a)
        R = np.stack([A(1, 0, 0), np.cross(up, A(1, 0, 0)), up], 1)
        L = np.linalg.norm(z - a)
        n = round(L / H) * H
        b = w.block("Neck", a, R, H * 1.004, lambda t, V, N, a=a, up=up, L=L: w.plain(t, V, N) * (.72 + .40 * np.clip((V - a) @ up / L, 0, 1))[:, None] if t == "stone" else w.plain(t, V, N), 1.004)
        b.box((-x + .6, x - .6), (-y + .6, y - .6), (-.6, .3), 0, "deep")
        b.box((-x, x), (-y + .3, y - .3), (.3, n), 0, "stone").box((-x + .3, x - .3), (-y, y), (.3, n), 0, "stone")
        b.box((-x - .3, x + .3), (-y, y), (n - .6, n), 0, "stone").box((-x, x), (-y - .3, y + .3), (n - .6, n), 0, "stone")
        b.paint((-9, 9), (-9, 9), (n - .3, n), "rim")
        t = round((x - .9) / H) * H
        name = "Neck" + ("", "", "", "Mid", "Mid", "Mid", "High", "High")[i] + "Glow"
        window(w, b, "Neck", name, dawn((18, 18, 18, 24, 24, 24, 30, 30)[i]), a, R, [(.6, .9, t - .3), (.9, n - .9, t)], y)
        for e in SIDE:
            window(w, b, "Neck", name, w.glow[name], a, R, [(.6, .9, y - 1.5), (.9, n - .9, y - 1.2)], x, side=e, mid=-.6)
        if i == 0:
            b.box((-x + .6, x - .6), (-y + .6, y - .6), (-2.4, 0), 0, "deep")
    w.pivot["Neck"] = NECK[0]


# ------------------------------------------------------------------------------------------------ the mane: a rising sun

RISE = A(0, -4.4, 24.2)


def mane(w):
    """ten rays on both sides of the tower, swept back; rose at their root, gold at the tip"""
    for s in SIDE:
        for i, (a, long, k) in enumerate(((36, 12.6, 1.0), (57, 14.0, 1.05), (78, 14.4, 1.08), (99, 13.2, 1.0), (120, 11.0, .92))):
            f = np.radians(a)
            u = unit(A(s * np.sin(f), .36 * np.sin(f) + .06 * i, np.cos(f)))
            n = unit(A(-s * .3, 1, 0) - u * (A(-s * .3, 1, 0) @ u))
            R = np.stack([np.cross(n, u), n, u], 1)
            o = RISE + n * (.35 * (i % 2)) + u * 1.0
            h = .34 * k
            rows = [(5, 9), (6, 6), (5, 7), (4, 6), (3, 5), (2, 4), (1, 3)]
            z = sum(q[1] for q in rows) * h
            b = w.ray("Mane", o, R, rows, h * long / z, ("rim", "ray"), 2, ("ManeGlow", dawn(17)), (8, 21, 1.6))
            w.box("ManeHighGlow", o, R, A(-1.1, -2.4, 21.4) * h * long / z, A(1.1, 2.4, 31) * h * long / z, None, dawn(27))
            b.tint = lambda t, V, N, o=o, u=u, long=long: tint(w, t, V, N, np.clip((V - o) @ u / long, 0, 1)[:, None])
    w.pivot["Mane"] = A(0, -5.4, 24.2)


def tint(w, t, V, N, k):
    if t != "ray":
        return w.plain(t, V, N)
    return w.plain("stone", V, N) * (1 - k) + w.plain("gold", V, N) * k


# ------------------------------------------------------------------------------------------------ the head

HEAD, NOD, SIZE, K = A(0, -7.0, 31.6), 29, 10.0, 1.24         # its hinge; how far it looks down; how high the gate is; how large the head is


def head(w):
    R = turn(x=NOD)
    b = w.block("Head", HEAD, R, H * K, None, K)
    b.box((-2.1, 2.1), (-2.7, 2.1), (-1.5, 3.3), 0, "face").box((-2.4, 2.4), (-2.4, 1.8), (-1.2, 3.0), 0, "face")
    b.box((-1.8, 1.8), (-4.8, -2.4), (-1.2, 1.5), 0, "face").box((-1.5, 1.5), (-6.6, -4.5), (-1.2, .9), 0, "face").box((-1.2, 1.2), (-8.1, -6.6), (-1.2, .9), 0, "lip").box((-.9, .9), (-8.4, -8.1), (-.9, .9), 0, "lip")      # the long muzzle
    b.box((-.9, .9), (-3.9, -2.1), (1.5, 2.4), 0, "brow").box((-.9, .9), (-5.4, -3.6), (.9, 1.8), 0, "brow").box((-.9, .9), (-7.2, -5.1), (.9, 1.2), 0, "brow")                  # steps up its bridge
    for y in (-3.9, -5.4, -7.2):
        b.paint((-.9, .9), (y - .1, y + .3), (.9, 9), "rim")
    b.box((-.9, .9), (-6.3, -.6), (-1.5, -1.2), 0, "mouth")                                                    # the roof of its mouth; the morning burns in its throat
    w.light("HeadMawGlow", dawn(24), b.at((.01, -1.8, -2.1)), R, H * K, K).box((-.9, .9), (-.3, .3), (-.9, .9))
    for s in SIDE:
        x = lambda a, z: sorted((a * s, z * s))             # noqa: E731, B023
        b.box(x(.3, 1.5), (-8.7, -6.9), (-2.1, -.6), 0, "lip").box(x(.3, 1.2), (-9.0, -8.4), (-1.8, -.9), 0, "lip")                    # its split lip
        b.box(x(.9, 9), (-8.1, -7.5), (-.3, .3), 0, cut=True).box(x(.9, 9), (-7.8, -6.9), (.3, .6), 0, cut=True).box(x(.6, .9), (-8.1, -6.9), (-.3, .6), 0, "nose")                         # its nostrils are cut into the sides
        b.box(x(.9, 1.5), (-7.8, -7.2), (-2.7, -2.1), 0, "tooth").box(x(1.2, 1.5), (-7.8, -7.5), (-3.3, -2.7), 0, "tooth")             # the fighting teeth of a stallion
        b.box(x(1.8, 2.4), (-4.5, -2.4), (-.9, 0), 0, "brow").box(x(2.4, 2.7), (-1.8, 1.2), (-.9, .9), 0, "brow")                      # plates on its cheeks
        n, o = R @ turn(z=s * 50) @ turn(y=-s * 16), b.at((s * 2.2, -2.75, 1.05))
        w.light("Eye" + TAG[s] + "Glow", EYE, o, n, .2 * K, K).box(x(-1.2, 1.2), (-.6, .4), (-.4, 0)).box(x(-.4, 1.2), (-.6, .4), (-.4, .4))
        w.block("Eye" + TAG[s], o, n, .202 * K, None, K * 1.01).box((-.4, .4), (.2, .4), (-.2, 0), 0, "rim")
        w.block("Lid" + TAG[s], o, n, .2 * K, None, K).box((-1.4, 1.4), (-.8, .4), (-.6, .6), 0, "face")
        q = w.block("Head", o, n, H * .9 * K, None, K)
        q.box(x(-1.62, 1.89), (0, .8), (-1.08, .81), 0, "nose")                                                 # the dark in which it burns
        q.box(x(-1.89, 2.16), (-1.08, .8), (.54, 1.35), 0, "brow").box(x(-.81, 2.7), (-.81, .8), (1.35, 1.89), 0, "brow").paint((-9, 9), (-1.2, -.8), (.5, .8), "rim")
        q.box(x(-1.35, 1.62), (-.54, .8), (-1.08, -.54), 0, "face")
        e = "Ear" + TAG[s]                                  # ears like bananas: long, out and in again; light runs up their hollow
        U = R @ turn(x=-NOD + 8)
        p = curve([b.at((s * 2.0, .4, 2.4)) + U @ A(s * x_, y, z) * K for x_, y, z in ((0, 0, 0), (2.2, .4, 1.9), (3.5, .4, 4.3), (3.6, .1, 6.9), (2.7, -.3, 9.2))], 6)
        w.pivot[e] = p[0]
        for i, r in enumerate((.9, 1.25, 1.35, 1.2, .95)):
            d, r = unit(p[i + 1] - p[i]), r * K
            rows = [(0, r, .5, .5), (1, r, .5, .5)] if i < 4 else [(0, r, .5, .5), (.3, r * .8, .5, .5), (.6, r * .55, .5, .5), (1, r * .3, .5, .5)]
            w.limb(e, p[i] - d * .2, p[i + 1] + d * .2 * (i < 4), rows, (1, 0, 0), rc=0, tone="ear")
            if i < 4:
                w.box(e + "Glow", p[i], along(p[i], p[i + 1], (1, 0, 0)), (-r * .5, -.05, .3), (r * .5, np.linalg.norm(p[i + 1] - p[i]) - .12, .76 + .01 * i), None, dawn(20))
    J = b.at((0, -2.0, -1.5))
    j = w.block("Jaw", J, R @ turn(x=3), H * K * .99, None, K * .99)
    j.box((-1.5, 1.5), (-5.1, 1.2), (-1.2, 0), 0, "face").box((-1.2, 1.2), (-6.3, -5.1), (-1.2, -.3), 0, "lip").box((-.9, .9), (-5.1, 1.2), (-.3, .3), 0, cut=True).box((-.9, .9), (-5.1, 1.2), (-.6, -.3), 0, "mouth")
    w.light("JawGlow", dawn(24), j.at((.01, .02, .04)), R @ turn(x=3), H * K, K).box((-.6, .6), (-4.2, .6), (-.6, -.3))
    for x0 in (-1.17, -.57, .03, .63):                      # broad teeth
        w.box("Jaw", J, R @ turn(x=3), A(x0, -6.0, -.4) * K, A(x0 + .54, -5.5, .12) * K, "tooth")
    w.pivot.update(Head=HEAD, Jaw=J)
    C = turn(x=3)
    for name, got in sign.crown(SIZE).items():
        for p in got:
            p["V"] = p["V"] @ C.T + b.at((0, -.6, 2.7))
        w.add({"Light": "HeadGlow", "Gold": "Head"}[name], got, sign.LIGHT if name == "Light" else None)
    b.jaw = j
    b.gate = b.at((0, -.6, 2.7)) + C @ A(0, 0, SIZE)
    return b


def make():
    w = Kit("RadiantLlama", TONES)
    trunk(w)
    legs(w)
    neck(w)
    mane(w)
    return w, head(w)


if __name__ == "__main__":
    w, h = make()
    toe = lambda t: A(LEGS[t][2][0], LEGS[t][2][1] - 2, .8)                                                      # noqa: E731
    spots = dict(HoofL=toe("FL"), HoofR=toe("FR"), HoofHL=toe("HL"), HoofHR=toe("HR"), Heart=A(0, -9.4, 12.6), AntlerL=h.gate + (.4 * SIZE, 0, -.18 * SIZE), AntlerR=h.gate - (.4 * SIZE, 0, .18 * SIZE), Mouth=h.jaw.at((0, -4.6, .2)), TailTip=A(0, 11.8, 21.8), Silk=A(0, -1, 28))
    w.save(STUDS, spots, A(0, 1, 13), .8)
