"""SirenManatee as a boss (docs/BOSS_REVEALS.md): the mother of the tides. A manatee as large as a cliff rears up out of the sea: a barrel of a body on a tail that lies round behind it, shoulders like
cliffs of old reef with pillars of coral on them, two flippers like gates, a round paddle of a tail, a head whose short muzzle hangs down in two lobes with the mouth between them, and the conch of its sign as its crown
(sign_SirenManatee.py). Wine red reef is its armour, the light runs from pearl at the throat to turquoise at the belly in bands that stand up like the lines of a shell.
    python tools/art/beasts_boss/SirenManatee.py [out=<folder>]     writes SirenManatee.glb, .json to assets/models/BeastsBoss (no Blender); _shot.py draws it, _check.py checks it
Part names, hinges and effect places are those of the pet. Wings, arms, pearl, hair and rings are gone (a speck keeps their names); Collar is the reef on its shoulders now, Fin the gates.
x = its left, -y = its front, z = up; one unit is about a 62nd of its height."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sign_SirenManatee as sign  # noqa: E402
from _armour import A, Boss, Line, far, frame, hoop, save, sheet, stack, turn, unit  # noqa: E402

STUDS = 27.0                                                # so high it stands in the game (the pet of today: 14)
H = .6
TONES = dict(skin=(22, 70, 76), clear=(70, 136, 136), deep=(10, 18, 34), pit=(2, 4, 8), plate=(104, 28, 58), coral=(204, 84, 96), rim=(255, 204, 182), under=(9, 24, 40), mouth=(62, 14, 40), rib=(104, 28, 62), fang=(255, 244, 226), face=(44, 116, 118), brow=(54, 132, 132), pad=(172, 216, 198))
TIDE = [(4, (12, 140, 168)), (12, (20, 178, 190)), (20, (44, 226, 208)), (30, (172, 246, 216)), (36, (255, 240, 206))]           # (height, colour) of its light
tide = lambda z: A([np.interp(z, [h for h, _ in TIDE], [c[i] for _, c in TIDE]) for i in range(3)])             # noqa: E731
LINE = Line([(30.0, 3.6, 7.6, 2.4, 1.9), (26.6, 9.2, 3.0, 3.4, 2.6), (18.0, 14.4, 4.2, 4.8, 3.9), (9.4, 15.6, 5.6, 6.6, 5.2), (2.4, 9.8, 7.4, 8.6, 7.0), (0, 1.8, 14.8, 10.2, 8.4), (0, -.4, 22.0, 11.6, 8.8), (0, -.2, 29.4, 13.0, 8.8), (0, .4, 35.6, 12.0, 7.8),
             (0, -2.2, 40.4, 9.0, 7.0), (0, -6.8, 43.6, 7.4, 6.0)],
            [(0, -1, .1), (0, -.7, -.7), (0, -.3, -1), (0, -.1, -1), (0, -.66, -.76), (0, -1, -.25), (0, -1, 0), (0, -1, .06), (0, -1, -.05), (0, -.95, -.4), (0, -.8, -.6)])
HEAD, NOD, GAPE, K = A(0, -9.2, 44.2), 27, 17, 1.32         # the head's hinge, how far it looks down, how far its mouth stands open, how large it is
JAW = A(0, -.5, -3.6)
SIZE = 18.5                                                 # its crown


def body(w):
    m = LINE.mark
    rng = np.random.default_rng(3)
    for part, a, z, n, wide in (("Tail2", 0, 2, 4, .62), ("Tail", 2, 3, 2, .66), ("Body", 3, 9, 8, .74), ("Body", 9, 10, 2, .74)):
        e = np.linspace(m[a], m[z], n + 1)
        for i, (p, q) in enumerate(zip(e, e[1:])):
            o = LINE.at((p + q) / 2)[0]
            name = part + "Glow" if part != "Body" else "BodyGlow" if o[2] < 14 else "BodyMidGlow" if o[2] < 25 else "BodyHighGlow" if o[2] < 35 else "BodyTopGlow"
            hoop(w, part, LINE, p, q, None if a == 9 and i else (name, tide(dict(BodyGlow=9, BodyMidGlow=20, BodyHighGlow=31, BodyTopGlow=40).get(name, 5))), wide, 1 if part == "Body" else 0, .5, patches=1, rng=rng)
        if part != "Body":                                  # a dark ball in its joint
            o, x, d, R = LINE.at(m[z])
            w.block(part, o, R).slab([(-1.8, x - 1.6, 1.2 - d, d - 1.6), (1.8, x - 1.6, 1.2 - d, d - 1.6)], d * .4, "deep")
    w.pivot.update(Body=LINE.at(m[5])[0], Tail=LINE.at(m[3])[0], Tail2=LINE.at(m[2])[0])


def paddle(w):
    """the round paddle of its tail, stood up beside it"""
    o = LINE.at(LINE.mark[0])[0]
    v = unit(A(.30, -.06, 1.0))
    u = unit(np.cross(v, A(.10, -1, 0)))                    # across the paddle
    R = np.stack([np.cross(u, v), u, v], 1)
    P = A([(-2.0, -2.8), (-3.6, 1.6), (-7.0, 4.4), (-9.6, 8.6), (-10.4, 13.2), (-9.0, 18.0), (-5.6, 21.4), (-2.0, 22.8), (2.0, 22.8), (5.6, 21.4), (9.0, 18.0), (10.4, 13.2), (9.6, 8.6), (7.0, 4.4), (3.6, 1.6), (2.0, -2.8)])
    inner = np.c_[P[:, 0] * .86, (P[:, 1] - 10.6) * .86 + 10.6]
    rays = [((a * .22, 4.6 - abs(a) * .1), (a * .94, b), .45, 1.05) for a, b in ((-8.0, 11.4), (-5.0, 17.0), (0, 19.4), (5.0, 17.0), (8.0, 11.4))]
    sheet(w, "Fluke", o, R, P, [(1.0, 1, "rim"), (inner, 2, "skin")], [("FlukeGlow", tide(14), rays)], h=.8, tint=w.run("skin", "clear", o, v, 0, 24))
    w.pivot["Fluke"] = o


def gates(w):
    """the flippers: an upper arm of blocks, then a slab of a paddle with four rays of light, as many as its fingers, nails set into its lower edge"""
    for s, t in ((1, "L"), (-1, "R")):
        part, o = "Fin" + t, A(s * 14.6, -3.4, 31.4)
        v = unit(A(s * .36, -.24, -.90))
        n = unit(A(s * .30, -1.0, .10))
        n = unit(n - v * (n @ v))
        R = np.stack([n, v, np.cross(n, v)], 1)             # through it (forward), along it, across it
        c = np.sign(R[0, 2] * s)                            # + = across towards the outside
        b = w.block(part, o, R, .8, w.run("skin", "clear", o, v, 0, 12))
        b.slab([(-3.2, 3.6, -4.0, 4.0), (4.0, 3.6, -4.8, 4.8), (8.8, 2.8, -5.6, 5.6)], 1.6, "skin")
        P = A([(3.4, -4.4), (3.4, 4.4), (8, 7.2), (14, 9.0), (20, 9.2), (24.6, 7.6), (27.2, 4.4), (28, 0), (27.2, -4.4), (24.6, -7.6), (20, -9.0), (14, -8.4), (8, -6.4)])
        inner = np.c_[(P[:, 0] - 15.4) * .87 + 15.4, P[:, 1] * .84]
        fan = [((8.4, a * .56), (22.6 - abs(a) * .35, a), .5, 1.15) for a in (-5.5, -1.85, 1.85, 5.5)]
        sheet(w, part, o + v * 1.2 + n * .23 + R[:, 2] * .13, R, P, [(1.0, 1, "rim"), (inner, 2, "skin")], [(part + "Glow", tide(24), fan[1:3]), (part + "LowGlow", tide(14), fan[::3])], h=.8, tint=w.run("skin", "clear", o, v, 6, 28))
        # half a scallop of reef over its shoulder: five ribs of blocks run out from the hinge, the middle one on top
        T, x0 = R @ turn(x=c * 8) @ turn(z=-8), o + n * 4.2 - v * 2.6
        paint = w.run("plate", "coral", x0, v, 0, 13)
        for i, (g, r) in enumerate(((-56, 9.6), (56, 9.6), (-29, 11.6), (29, 11.6), (0, 12.4))):
            q = w.block(part, x0 + n * (.31 + .23 * i), T @ turn(x=g), .8, paint)
            for y0, y1, k in ((1.6, .42 * r, 1.6), (.42 * r, .74 * r, 2.4), (.74 * r, r, 3.2)):
                q.box((-1.6, 1.6), (y0, y1), (-k, k), 0, "plate").box((-1.6, 1.6), (y1 - .8, y1), (-k, k), 0, "coral")
        w.block(part, x0 + n * .7 + v * .4, T, .8, paint).box((-2.4, 2.4), (-2.4, 3.2), (-3.2, 3.2), .8, "coral")
        for a, x in ((25.4, 5.0), (27.2, 0), (25.4, -5.0)):  # nails, broad and blunt
            y = unit(R @ A(0, 1.0, x * .07))
            stack(w, part, o + v * (1.2 + a - 2.2) + R[:, 2] * x, np.stack([R[:, 0], np.cross(y, R[:, 0]), y], 1), ((2.9, 2.6), (2.1, 2.0)), .8, ("coral", "rim"), flat=1.15)
        w.pivot[part] = o


def cliffs(w):
    """the reef on its shoulders: three terraces a side, each turned another way, light in the cracks between them, three pillars of coral"""
    for s in (1, -1):
        def rock(o, size, y=0, z=0, rc=1.6, step=.8):
            R, o = turn(z=s * z) @ turn(y=s * y), A(s * o[0], o[1], o[2])
            a, b, c = size
            q = w.block("Collar", o, R, step, w.run("plate", "coral", o, R[:, 2], -c, c * 1.1))
            q.box((-a, a), (-b, b), (-c, c), rc, "plate")
            q.box((-a - step, a + step), (-b - step, b + step), (c - 2 * step, c - step), rc, "coral")           # its upper edge overhangs
            q.paint((-99, 99), (-99, -b - .1), (c - 2.1 * step, c), "rim")
            q.paint(sorted((s * (a + .1), s * 99)), (-99, 99), (c - 2.1 * step, c), "rim")
            for x in (-a * .42, a * .30):                  # deep flutes run down its walls
                q.box((x, x + step), (-99, step - b), (-c - 1, c - 2.1 * step), 0, cut=True)
            q.box(sorted((s * (a - step), s * 99)), (-b * .3, step - b * .3), (-c - 1, c - 2.1 * step), 0, cut=True)
            return R, o
        for o, size, y, z in (((19.4, 1.6, 32.4), (6.4, 8.0, 4.0), 17, 8), ((16.6, 2.4, 38.4), (7.2, 8.0, 3.2), 9, -5), ((13.8, 3.2, 43.2), (5.6, 7.2, 2.8), 2, 7)):
            R, o = rock(o, size, y, z)
            if size[0] != 5.6:
                x, d, c = size                              # a crack of light on top of it, under the next one
                w.light("CollarGlow", tide(24), o + R @ A(-s * 1.4, 0, c + .25), R, .5).box((-x + 1, x - 1), (-d + .5, d - .5), (-.5, .5))
        for (x, y, z), high, wide, lean, yaw in (((12.6, 4.0, 45.4), 13.0, 2.3, 7, 0), ((19.6, 2.6, 40.6), 10.6, 2.1, 17, 10), ((24.4, 1.4, 34.6), 8.0, 1.8, 30, 18)):
            rows = [(wide / .5, high * .36 / .5), (wide * .80 / .5, high * .30 / .5), (wide * .56 / .5, high * .22 / .5), (wide * .32 / .5, high * .12 / .5)]
            stack(w, "Collar", A(s * x, y, z - 1.0), turn(z=s * yaw) @ turn(y=s * lean), rows, .5, ("plate", "coral", "rim", "rim"), twist=s * 14)
    w.pivot["Collar"] = LINE.at(LINE.mark[8])[0]


def shields(w):
    """plates of old reef down its back and along its flanks, few and large, each lies over the next one"""
    m = LINE.mark
    big = A([(-2.4, -4.6), (-4.2, -1.6), (-4.0, 2.6), (-1.6, 5.4), (1.6, 5.4), (4.0, 2.6), (4.2, -1.6), (2.4, -4.6)])
    for part, i, k in (("Body", 8.3, 1.15), ("Body", 7.2, 1.3), ("Body", 6.1, 1.25), ("Body", 5.0, 1.15), ("Body", 4.0, 1.0), ("Tail", 2.7, .82), ("Tail2", 1.7, .62), ("Tail2", .9, .46)):
        o, x, d, R = LINE.at(np.interp(i, range(len(m)), m))
        v = unit(-R[:, 1] * 1.0 + R[:, 2] * .26)            # its free edge stands off and looks down the body
        T = np.stack([unit(np.cross(R[:, 0], v)), R[:, 0], v], 1)
        sheet(w, part, o + R[:, 2] * (d + .2 * k) + R[:, 0] * (.17 if int(i * 10) % 2 else -.1), T, big * k, [(1.0, 1, "coral"), (.82, 2, "plate"), (.36, 3, "coral")], tint=w.run("plate", "coral", o, v, -5 * k, 6 * k), h=.8 if k > .9 else .6)
    side = A([(-4.2, -4.6), (-4.4, 2.4), (-2.6, 6.0), (.8, 7.4), (3.8, 5.0), (4.6, -.6), (3.6, -4.6)])
    for i, k in ((7.0, 1.12), (6.0, 1.12), (5.0, 1.0)):
        o, x, d, R = LINE.at(np.interp(i, range(len(m)), m))
        for s in (1, -1):
            v = unit(-R[:, 1] + s * R[:, 0] * .30)
            n = unit(s * R[:, 0] - R[:, 2] * .55)           # it looks outwards and a little to the front
            n = unit(n - v * (n @ v))
            u = np.cross(v, n)                              # across it
            sheet(w, "Body", o + s * R[:, 0] * (x - .2) - R[:, 2] * d * .30, np.stack([n, u, v], 1), side * (s, 1) * k, [(1.0, 1, "coral"), (.80, 2, "plate"), (.36, 3, "coral")], h=.8, tint=w.run("plate", "coral", o, v, -5 * k, 7 * k))


def head(w):
    """a manatee's head: a broad skull, a short flat muzzle with two slits on top of it, two lobes that hang from it with the mouth between them, blunt teeth, small ears far back. The muzzle lies so low
    that both eyes burn free over it, from the front and from her feet"""
    R, h, c = turn(x=NOD), .5 * K, .5 * K
    pearl = tide(38)

    def tint(tone, V, N):
        if tone == "aura":
            return w.plain(pearl * .6, V, N)
        v = (V - HEAD) @ R / K
        return w.plain(tone, V, N) * (.86 + .04 * np.clip(v[:, 2:3], -4, 5) + .010 * np.clip(-v[:, 1:2], 0, 14))
    b = w.block("Head", HEAD, R, h, tint, K)
    b.slab([(-4.5, 5.5, -3.0, 4.5), (-2.5, 6.0, -3.5, 5.0), (3.0, 5.5, -3.5, 5.0), (5.0, 4.5, -3.0, 4.0)], 1.5, "face")
    b.box((-3.5, 3.5), (-7.5, -3.0), (-3.0, 1.0), .5, "face").box((-1.5, 1.5), (-6.0, -3.5), (.5, 3.0), .5, "face")                         # the low bridge, a ridge up to the brow
    b.box((4.5, 7.0), (-3.0, 3.5), (-6.0, -.5), 1.0, "face", both=True)                                         # the hinges of its jaw
    b.box((-3.5, 3.5), (-8.5, 1.0), (-9, -2.5), 0, cut=True).box((-3.5, 3.5), (-7.5, 1.5), (-2.5, -2.0), 0, "mouth").box((-4.0, 4.0), (1.0, 3.5), (-6.0, -2.0), 0, "under")
    M, o = R @ turn(x=10), b.at((0, -8.0, -1.4))
    q = w.block("Head", o, M, h, tint, K)
    q.box((-5.0, 5.0), (-3.0, 2.0), (-2.0, 1.0), .5, "face").box((-4.0, 4.0), (-3.5, 1.0), (-1.5, 1.5), .5, "face").box((-3.0, 3.0), (-2.0, 9), (-9, -1.5), 0, cut=True)
    q.paint((-.5, .5), (-9, -2.4), (-9, .5), "under")                                                           # the cleft over its mouth
    for x in (-2.4, -.8, .8, 2.4):                          # the upper row of its teeth, blunt, behind the lobes
        stack(w, "HeadFace", q.at((x, -1.2, -1.2)), M @ turn(x=180), ((1.4, 1.9), (1.1, 1.0)), c, ("fang",))
    for s in (1, -1):
        l = w.block("Head", q.at((s * 2.95, -1.6, -.6)), M @ turn(z=s * 7) @ turn(y=-s * 12), h, tint, K)      # a lobe: skin above, a paler pad below, its lip light
        l.box((-2.5, 2.5), (-3.0, 2.0), (-3.0, 1.0), .5, "face").box((-2.0, 2.0), (-2.5, 1.5), (-5.0, -2.5), .5, "face")
        l.paint((-9, 9), (-9, 9), (-9, -3.0), "pad").paint((-9, 9), (-9, 9), (-9, -4.5), "rim")
        w.block("Head", q.at((s * 1.1, -2.3, .56)), M @ turn(z=-s * 30), h / 2, tint, K).box((-.25, .25), (-1.25, .75), (0, 1.0), 0, "pit")        # its nostrils: two short slits side by side
        # the eye: a broad slit of light on the front of the skull, between a brow like a beam and the cheek
        n, e = R @ turn(z=s * 26) @ turn(y=-s * 17), b.at((s * 4.35, -5.3, 2.3))
        x = lambda a, z: sorted((a * s, z * s))                                                                 # noqa: E731, B023    from the nose to the temple
        t = "L" if s > 0 else "R"
        w.light("Eye" + t + "Glow", (255, 244, 214), e, n, .3 * K, K).box(x(-2.4, 2.7), (-1.2, 0), (-1.2, .6)).box(x(-.6, 2.7), (-1.2, 0), (-1.2, 1.2))
        w.block("Eye" + t, e, n, .3 * K, None, K).box((-.6, .6), (-.6, -.3), (-.3, .3), 0, "rim")
        w.block("Lid" + t, e, n, .3 * K, tint, K).box(x(-2.7, 3.0), (-1.5, .6), (-1.5, 1.5), 0, "face")
        k = w.block("Head", e, n, h / 2, tint, K)
        k.box(x(-2.75, 3.25), (-.25, 2.0), (-1.75, 1.75), 0, "deep").box(x(-2.75, 4.0), (-2.25, 2.0), (1.25, 2.75), 0, "brow").box(x(-1.75, 4.75), (-1.5, 2.0), (2.75, 3.75), 0, "clear").box(x(-3.0, 3.5), (-.75, 2.0), (-2.5, -1.25), 0, "face")
        stack(w, "Head", b.at((s * 5.6, 2.2, 2.4)), R @ turn(y=s * 66), ((2.0, 2.8), (1.4, 2.1)), c, ("face", "clear"), tint=tint, flat=1.2)        # a small ear
    # the jaw: a scoop with a row of blunt teeth
    J = R @ turn(x=GAPE)
    j = w.block("Jaw", b.at(JAW), J, h, tint, K)
    j.box((-4.5, 4.5), (-7.5, 1.0), (-3.0, -.5), 1.0, "face").box((-3.5, 3.5), (-9.5, -6.5), (-3.5, -.5), 1.0, "face")
    j.box((-3.0, 3.0), (-7.5, 1.5), (-1.5, 1), 0, cut=True).box((-3.0, 3.0), (-7.5, 1.0), (-2.0, -1.5), 0, "mouth").box((-1.5, 1.5), (-6.5, 1.0), (-1.5, -1.0), 0, "rib")
    j.paint((-9, 9), (-99, -7.4), (-1.5, 9), "pad").paint((-9, 9), (-99, -7.4), (-1.0, 9), "rim")
    for x in (-2.4, -.8, .8, 2.4):
        stack(w, "JawFace", j.at((x, -8.4, -.7)), J, ((1.4, 1.9), (1.1, 1.0)), c, ("fang",))
    for s in (1, -1):
        for y in (-6.2, -4.2):
            stack(w, "JawFace", j.at((s * 3.75, y, -.7)), J, ((1.4, 1.6), (1.1, .9)), c, ("fang",))
    w.light("JawGlow", tide(40), j.at((.07, .1, -1.1)), J, h, K).box((-1.5, 1.5), (.5, 2.0), (0, 1.0))
    for y in (-5.0, -2.0):
        j.paint((-2.6, 2.6), (y - .5, y + .6), (-9, -2.4), "aura")
    w.pivot.update(Head=HEAD, Jaw=b.at(JAW))
    # the crown
    C, o = R @ turn(x=6 - NOD), b.at((0, -.6, 4.9))
    for n, got in sign.crown(SIZE).items():
        for p in got:
            p["V"] = p["V"] @ C.T + o
        w.parts.setdefault({"Shell": "Crown", "Light": "CrownGlow"}[n], []).extend(got)
    w.glow["CrownGlow"] = sign.LIGHT
    w.pivot["Crown"] = o
    b.jaw, b.crown = j, o + C @ A(0, .4, SIZE)
    return b


def build():
    w = Boss(TONES, H)
    body(w)
    shields(w)
    paddle(w)
    gates(w)
    cliffs(w)
    w.face = head(w)
    return w


if __name__ == "__main__":
    w = build()
    got = w.meshes()
    m = LINE.mark
    up = {"WingL": A(19.4, 1.0, 40), "WingR": A(-19.4, 1.0, 40), "Pearl": A(0, -9.6, 33)}
    w.pivot.update({n: A(p) * (.4, 1, .8) for n, p in up.items()})
    spots = {**up, "FinL": far(got, "FinL", (.6, 0, -1)), "FinR": far(got, "FinR", (-.6, 0, -1)), "Mouth": w.face.jaw.at((0, -6, 1.0)), "Tail": A(8, 14, 1), "Crown": w.face.crown}
    light = lambda t, *n: {t + k + "Glow": (t, "glow", "glow") for k in n}                                      # noqa: E731
    new = {**light("Body", "Mid", "High", "Top"), **light("Tail", ""), **light("Tail2", ""), **light("Fluke", ""), **light("FinL", "", "Low"), **light("FinR", "", "Low")}
    save(w, "SirenManatee", STUDS, LINE.at(m[6])[0], new, spots)
