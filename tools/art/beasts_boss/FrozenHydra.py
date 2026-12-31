"""FrozenHydra as a boss (docs/BOSS_REVEALS.md): a glacier on four legs. One mountain of a body with a ridge of three peaks, feet like pillars, three necks like towers and three heads, each with a character and
a crown of its own (sign_FrozenHydra.py): the one in the middle looks down at us under its wall of towers, the one on its left roars between two horns, the one on its right hangs low and watches.
Its body is midnight blue ice in few large plates, its heads, crowns and shoulders are glacier white; one crack of cold light runs down each neck and one over its breast.
    python tools/art/beasts_boss/FrozenHydra.py [out=<folder>]      writes FrozenHydra.glb, .json to assets/models/BeastsBoss (no Blender); _shot.py draws it, _check.py checks it
Part names, hinges and effect places are those of the pet. x = its left, -y = its front, z = up; one unit is about an 80th of its height."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sign_FrozenHydra as sign  # noqa: E402
from _armour import A, Boss, Line, far, hoop, save, stack, turn, unit  # noqa: E402

STUDS = 20.0                                                # so high it stands in the game (the pet of today: 8.5)
H = .7
TONES = dict(night=(18, 52, 108), dusk=(62, 126, 200), deep=(8, 14, 46), under=(8, 18, 60), plate=(232, 246, 255), snow=(248, 252, 255), rim=(252, 254, 255), side=(178, 212, 240), mouth=(18, 26, 104), rib=(44, 72, 176), fang=(255, 255, 255), claw=(240, 248, 255))
LIGHT = (176, 246, 255)                                     # its light: cold white
EYE = LIGHT
NECKS = {"": Line([(0, -4.0, 20.0, 8.0, 7.0), (0, -9.6, 27.0, 7.2, 6.3), (0, -9.8, 35.4, 6.1, 5.4), (0, -5.4, 43.4, 5.3, 4.8), (0, -4.2, 50.6, 4.9, 4.6), (0, -8.8, 55.8, 4.7, 4.4)], [(0, -1, -.6), (0, -1, -.3), (0, -1, 0), (0, -1, .1), (0, -1, -.2), (0, -.8, -.7)]),
         "L": Line([(8.4, -3.0, 19.6, 6.8, 6.0), (14.6, -7.4, 25.4, 6.1, 5.4), (20.2, -8.4, 32.0, 5.2, 4.7), (23.0, -6.0, 38.8, 4.6, 4.3), (24.0, -7.8, 44.2, 4.4, 4.2)], [(.2, -1, -.7), (.3, -1, -.4), (.3, -1, 0), (.3, -1, 0), (.3, -1, -.3)]),
         "R": Line([(-8.4, -4.0, 18.6, 6.8, 5.8), (-15.0, -10.0, 20.0, 6.1, 5.3), (-20.6, -16.4, 22.6, 5.2, 4.7), (-23.4, -22.4, 25.4, 4.7, 4.3), (-23.2, -27.4, 26.4, 4.4, 4.2)], [(-.2, -1, -.9), (-.2, -.9, -1), (-.2, -.8, -1), (-.2, -.6, -1), (.1, -.4, -1)])}
# each head: its hinge, looks down, turned to its left, tilted, its size, how far its mouth stands open, its crown and how large it is, how far that leans forward
HEADS = {"": (A(0, -9.8, 56.4), 27, 0, 0, 1.2, 16, "KING", 17.5, 5), "L": (A(24.2, -8.6, 44.8), -13, 15, 7, 1.08, 34, "ROAR", 14.0, 8), "R": (A(-23.2, -28.0, 26.8), 6, 9, 7, 1.08, 3, "WATCH", 16.5, 0)}
TAIL = Line([(34.0, 5.0, 8.6, 2.8, 2.6), (31.4, 13.0, 4.8, 3.7, 3.3), (23.0, 22.0, 4.8, 4.9, 4.3), (11.6, 25.0, 8.0, 6.4, 5.8), (3.0, 19.4, 13.4, 8.2, 7.4), (0, 12.0, 17.0, 9.6, 8.2)], [(0, -.2, -1), (0, 0, -1), (0, 0, -1), (0, 0, -1), (0, 0, -1), (0, 0, -1)])


def slab(w, part, o, R, size, tone="night", edge="dusk", rc=1.8, step=.9):
    """a plate of its body: one block, dark at its foot, with one light edge on top"""
    a, b, c = size
    q = w.block(part, o, R, step, w.run(tone, edge, o, A(R)[:, 2], -c, c * 1.3))
    q.box((-a, a), (-b, b), (-c, c), rc, tone).paint((-99, 99), (-99, 99), (c - step * 1.1, 99), edge)
    return q


def peak(w, part, o, R, rows, step=.9):
    """a peak of the glacier: few large steps, night at its foot, white at its top. rows = [(half as wide, half as deep, high)]"""
    high = sum(n for *_, n in rows)

    def tint(tone, V, N):
        u = np.clip((V - o) @ R[:, 2] / high, 0, 1)[:, None] ** .8
        return w.plain("night", V, N) * (1 - u) + w.plain("snow", V, N) * u
    q, z = w.block(part, o, R, step, tint), 0
    for i, (x, y, n) in enumerate(rows):
        a = step * ((0, 1, -1, 1, 0)[i])                    # no wedding cake: the steps lie a little to one side and to the other
        q.box((a - x, a + x), (-y, y), (z - (3 if not z else 0), z + n), 0, "night")
        z += n


def zigzag(s, points):
    return np.interp(s, *zip(*points))


CRACK = [(0, -.30), (.17, .34), (.33, -.30), (.52, .30), (.69, -.20), (.86, .14), (1, -.04)]       # how the crack in a neck runs: (share of the way up, share of the breadth)


def crack(s0, s1, side, H, thin=1.0):
    """the piece of the crack between two places (shares of the whole way) -> bars for hoop(); it grows thin on its way up, a spur leaves it at each bend"""
    def bars(n, l):
        rows, m = [], int(np.ceil(l))
        for y in range(-m, m, 2):
            s = s0 + (s1 - s0) * (y + 1 + l) / (2 * l)
            x, wide = zigzag(s, CRACK) * n, max(1.0, n * (.30 - .16 * s) * thin)
            rows.append((round(x - wide), max(round(x - wide) + 2, round(x + wide)), max(y, -l), min(y + 2, l)))
            for t, at in CRACK[1:-2]:                       # the spur goes on where the crack turns
                if 0 <= t + .012 - s < .05:
                    far = at + np.sign(at) * (.24 + 6 * (s - t + .03))
                    rows.append((*sorted((round(at * n), round(np.clip(far, -.9, .9) * n))), max(y, -l), min(y + 2, l)))
        return rows
    return bars


def mountain(w):
    slab(w, "Body", A(0, -5.0, 18.0), turn(x=-7), (14.4, 9.0, 10.8), rc=2.7)
    slab(w, "Body", A(.23, 5.0, 18.0), np.eye(3), (12.6, 7.2, 9.9), rc=2.7)
    slab(w, "Body", A(-.21, 13.6, 17.0), turn(x=9), (13.5, 8.1, 9.9), rc=2.7)
    # its breast: one shield with a crack of light
    o, R = A(0, -13.6, 19.4), turn(x=-13)
    b = w.block("Body", o, R, .9, w.run("night", "dusk", o, R[:, 2], -11, 9))
    for x, z0, z1 in ((10.8, 1.8, 8.1), (9.0, -3.6, 1.8), (6.3, -7.2, -3.6), (3.6, -9.9, -7.2)):
        b.box((-x, x), (-1.8, 4), (z0, z1), 0, "dusk").box((.9 - x, x - .9), (-2.7, 4), (z0 + (.9 if z0 < -9 else 0), z1 - (.9 if z1 > 8 else 0)), 0, "night")
    q = w.light("BodyGlow", LIGHT, o + R @ A(.05, -.45, .07), R, .9)
    for x0, x1, z0, z1 in ((-3.6, .9, 5.4, 7.2), (-1.8, 2.7, 2.7, 5.4), (.9, 4.5, 0, 2.7), (3.6, 7.2, .9, 1.8), (-1.8, 2.7, -1.8, 0), (-3.6, -.9, -3.6, -1.8), (-6.3, -2.7, -2.7, -1.8), (-1.8, .9, -5.4, -3.6), (0, 1.8, -8.1, -5.4)):
        b.paint((x0 - .9, x1 + .9), (-99, 0), (z0 - .9, z1 + .9), "under")
        q.box((x0, x1), (-2.7, -1.8), (z0, z1))
    # the ridge of its back: three peaks, each smaller than the one before it
    peak(w, "Body", A(.19, 3.4, 26.0), turn(x=-13), ((12.6, 6.3, 8.1), (9.9, 5.4, 7.2), (7.2, 4.5, 6.3), (4.5, 2.7, 6.3), (1.8, 1.8, 3.6)))
    peak(w, "Body", A(.13, 12.6, 25.0), turn(x=-24), ((9.0, 4.5, 6.3), (6.3, 3.6, 5.4), (3.6, 2.7, 4.5), (1.8, 1.8, 2.7)))
    peak(w, "Body", A(-.11, 19.4, 21.4), turn(x=-38), ((6.3, 3.6, 4.5), (3.6, 2.7, 4.5), (1.8, 1.8, 2.7)))
    w.pivot["Body"] = A(0, 1.2, 17.4)
    # the legs: a thigh, a shin, a foot with three claws; white plates on both shoulders
    for t, x, y, out in (("FL", 14.4, -8.4, 7), ("FR", -14.4, -8.4, -7), ("HL", 14.0, 13.2, 5), ("HR", -14.0, 13.2, -5)):
        s = np.sign(x)
        slab(w, "Leg" + t, A(x, y, 15.0), turn(z=s * 6) @ turn(y=-out * 1.4), (6.3, 7.2, 7.2))
        if t[0] == "F":
            o, R = A(x + s * 2.0, y - 1.6, 21.6), turn(z=-s * 10) @ turn(y=s * 20) @ turn(x=-8)
            q = w.block("Leg" + t, o, R, .9, w.run("plate", "snow", o, R[:, 2], -4, 5))
            q.box((-7.2, 7.2), (-8.1, 8.1), (-2.7, 0), .9, "plate").box((-6.3, 6.3), (-7.2, 7.2), (0, 2.7), .9, "plate").box((-3.6, 3.6), (-4.5, 4.5), (2.7, 4.5), 0, "snow")
        p = A(x + s * .9, y - .4, 7.4)
        slab(w, "Shin" + t, p, turn(z=s * 9) @ turn(y=-out * .5), (5.4, 5.4, 5.4))
        f = w.block("Shin" + t, A(x + s * 1.1, y - 1.6, 2.1), turn(z=s * 7), .7, w.run("night", "dusk", (0, 0, 0), (0, 0, 1), -2, 6))
        f.box((-6.3, 6.3), (-6.3, 6.3), (-2.1, 2.1), 1.4, "night")
        for k in (-4.2, 0, 4.2):
            stack(w, "Shin" + t, f.at((k, -5.6, -.2)), f.R @ turn(z=-k * 2) @ turn(x=100), ((2.4, 3.2), (1.7, 3.0), (1.0, 2.4)), .8, ("plate", "claw", "claw"), bend=9)
        w.pivot["Leg" + t], w.pivot["Shin" + t] = A(x - s * 1.0, y + .4, 17.4), A(x + s * .6, y - .2, 11.4)


def tail(w):
    """one row of plates, the last one carries a blade of white ice"""
    m = TAIL.mark
    for part, a, z, n in (("Tail2", 0, 2, 3), ("Tail", 2, 5, 4)):
        e = np.linspace(m[a], m[z], n + 1)
        for p, q in zip(e, e[1:]):
            hoop(w, part, TAIL, p, q, None, 0, shell="night", pale="dusk", h=.8)
        o, x, d, R = TAIL.at(m[z])
        w.block(part, o, R).slab([(-1.4, x - 1.6, 1.2 - d, d - 1.6), (1.4, x - 1.6, 1.2 - d, d - 1.6)], d * .4, "deep")
    o, x, d, R = TAIL.at(m[0])
    T = frame_of((.25, -.30, 1.0), (-1, -.3, 0)) @ turn(z=90)
    stack(w, "Tail2", o - T[:, 2] * 3.0, T, ((4.0, 4.6), (5.2, 4.0), (4.2, 4.6), (3.0, 4.6), (1.7, 4.0)), .9, ("night", "side", "plate", "snow", "snow"), bend=5, flat=.52)
    for e in (1, -1):
        w.light("Tail2Glow", LIGHT, o - T[:, 2] * 3.0 + T @ A(.07, -e * 2.05, 5.2), T, .6).box((-.6, .6), (-.6, .6), (0, 7.2)).box((-1.8, 1.8), (-.6, .6), (1.2, 3.6))
    w.pivot.update(Tail=TAIL.at(m[5])[0], Tail2=TAIL.at(m[2])[0])


def frame_of(z, y):
    z = unit(A(z))
    y = unit(A(y) - z * (A(y) @ z))
    return np.stack([np.cross(y, z), y, z], 1)


def necks(w):
    for t, line in NECKS.items():
        part, m = "Neck" + t, line.mark
        n = 6 if not t else 5
        e = np.linspace(0, m[-1], n + 1)
        for i, (p, q) in enumerate(zip(e, e[1:])):
            hoop(w, part, line, p, q, None if i == n - 1 else (part + "Glow", LIGHT), .82, shell="night", pale="dusk", edge="dusk", h=.6, spill=.18, bars=crack(p / m[-1], q / m[-1], 1, .6))
        w.pivot[part] = line.at(e[1])[0]
        o, x, d, R = line.at(0)
        w.block(part, o, R).slab([(-2.1, x - 1.4, 1.4 - d, d - 1.4), (1.4, x - 1.4, 1.4 - d, d - 1.4)], d * .4, "deep")


def skull(w, t):
    """a head like a wedge of the glacier: long, white, its two jaws parted by a dark line, brows like beams, few large fangs"""
    at, down, yaw, tilt, K, gape, kind, size, lean = HEADS[t]
    R, h, c = turn(z=yaw) @ turn(x=down) @ turn(y=tilt), .5 * K, .5 * K
    head, jaw = "Head" + t, "Jaw" + t

    def tint(tone, V, N):
        v = (V - at) @ R / K
        if tone == "plate":                                 # white above, bluer on its sides and below
            u = np.clip(N @ R[:, 2] * .9 + .35, 0, 1)[:, None]
            return (w.plain("side", V, N) * (1 - u) + w.plain("plate", V, N) * u) * (.94 + .02 * np.clip(v[:, 2:3], -4, 4))
        return w.plain(tone, V, N)
    b = w.block(head, at, R, h, tint, K)
    b.box((-5.0, 5.0), (-3.5, 5.0), (-2.0, 4.5), 1.0, "plate").box((-3.5, 3.5), (-8.0, -3.0), (-2.0, 2.0), .5, "plate").box((-3.0, 3.0), (-12.5, -7.5), (-2.0, 1.0), .5, "plate").box((-2.5, 2.5), (-16.5, -12.0), (-2.0, .5), .5, "plate")
    b.box((-1.5, 1.5), (-7.0, -3.0), (1.5, 3.0), 0, "plate")                                                    # the ridge between its eyes
    b.box((4.0, 6.0), (-1.5, 4.5), (-5.0, 1.0), .5, "plate", both=True)                                         # the hinges of its jaw
    b.box((-2.5, 2.5), (-12.0, 1.0), (-9, -1.5), 0, cut=True).box((-2.0, 2.0), (-15.5, -12.0), (-9, -1.5), 0, cut=True).box((-2.5, 2.5), (-12.0, 2.5), (-1.5, -1.0), 0, "mouth").box((-2.0, 2.0), (-15.5, -12.0), (-1.5, -1.0), 0, "mouth").box((-3.0, 3.0), (1.0, 4.0), (-4.5, -1.0), 0, "under")
    for y in (-10.0, -7.0, -4.0):
        b.box((-2.0, 2.0), (y, y + 1.0), (-2.0, -1.5), 0, "rib")
    for s in (1, -1):
        w.block(head, b.at((s * 1.3, -15.6, .1)), R @ turn(z=-s * 24), h / 2, tint, K).box((-.25, .25), (-1.0, .75), (-.25, .75), 0, "deep")               # two slits for nostrils
        for x, y, high, wide in ((2.0, -14.6, 11.0, 2.0), (2.9, -8.6, 7.4, 1.7)):                                 # two large fangs a side
            stack(w, head + "Face", b.at((s * x, y, -1.4)), R @ turn(x=180 - 10), ((wide, high * .40), (wide * .72, high * .34), (wide * .40, high * .26)), c, ("fang",), bend=-7)
        n, e = R @ turn(z=s * 30) @ turn(y=-s * 17), b.at((s * 4.1, -4.4, 2.1))
        x = lambda a, z: sorted((a * s, z * s))                                                                 # noqa: E731, B023
        eye = "LR"[s < 0] + dict(L="2", R="3").get(t, "")
        w.light("Eye" + eye + "Glow", EYE, e, n, .25 * K, K).box(x(-2.0, 2.5), (-1.0, 0), (-1.0, .5)).box(x(-.75, 2.5), (-1.0, 0), (-1.0, 1.0))
        w.block("Eye" + eye, e, n, .25 * K, None, K).box((-.5, .5), (-.5, -.25), (-.25, .25), 0, "rim")
        w.block("Lid" + eye, e, n, .25 * K, tint, K).box(x(-2.25, 2.75), (-1.25, .5), (-1.25, 1.25), 0, "side")
        k = w.block(head, e, n, h / 2, tint, K)
        k.box(x(-2.75, 3.25), (-.25, 2.0), (-2.0, 1.5), 0, "deep").box(x(-2.5, 4.5), (-2.25, 2.0), (1.0, 3.0), 0, "plate").box(x(-1.0, 5.5), (-1.25, 2.0), (3.0, 4.0), 0, "snow").box(x(-2.75, 3.5), (-.75, 2.0), (-2.75, -1.75), 0, "side")
    # the jaw
    J, hinge = R @ turn(x=gape), A(0, .5, -2.9)
    j = w.block(jaw, b.at(hinge + (.07, 0, 0)), J, h, tint, K)
    j.box((-4.0, 4.0), (-8.0, 1.5), (-3.0, 0), .5, "plate").box((-3.0, 3.0), (-12.5, -7.5), (-3.0, 0), .5, "plate").box((-2.5, 2.5), (-16.0, -12.0), (-3.5, 0), .5, "plate")
    j.box((2.5, 4.0), (-3.0, 2.0), (-1.5, 2.0), .5, "plate", both=True)                                         # it reaches up into its hinges
    j.box((-2.5, 2.5), (-12.0, 2.0), (-.5, 1), 0, cut=True).box((-1.5, 1.5), (-15.0, -12.0), (-.5, 1), 0, cut=True).box((-2.5, 2.5), (-12.0, 1.5), (-1.0, -.5), 0, "mouth").box((-1.5, 1.5), (-15.0, -12.0), (-1.0, -.5), 0, "mouth").box((-1.5, 1.5), (-10.0, 1.0), (-.5, 0), 0, "rib")
    for s in (1, -1):
        stack(w, jaw + "Face", j.at((s * 1.95, -13.2, -.3)), J @ turn(x=6), ((1.5, 3.4), (1.05, 2.8), (.6, 2.0)), c, ("fang",), bend=5)        # one fang a side
    w.light(jaw + "Glow", LIGHT, j.at((.06, .1, -.12)), J, h, K).box((-1.5, 1.5), (-3.0, 1.5), (0, .5)).box((-1.5, 1.5), (-.5, 1.5), (0, 1.5))
    w.pivot.update({head: at, jaw: b.at(hinge)})
    # its crown
    C, o = R @ turn(x=lean - down), b.at((0, .4, 4.9))
    for n, got in sign.one(kind, size).items():
        for p in got:
            p["V"] = p["V"] @ C.T + o
        w.parts.setdefault({"Ice": head, "Light": head + "Glow"}[n], []).extend(got)
    w.glow[head + "Glow"] = sign.LIGHT
    b.jaw = j
    return b


def build():
    w = Boss(TONES, H)
    mountain(w)
    tail(w)
    necks(w)
    w.heads = {t: skull(w, t) for t in HEADS}
    return w


if __name__ == "__main__":
    w = build()
    got = w.meshes()
    spots = {"Mouth" + t: b.jaw.at((0, -8, 1.2)) for t, b in w.heads.items()}
    spots.update(Back=A(0, 6, 33), TailTip=far(got, "Tail2", (1, -.4, 0)))
    new = {"Neck" + t + "Glow": ("Neck" + t, "glow", "glow") for t in ("", "L", "R")}
    on = {p + s + n + g: (p + s + n if g else "Head" + t) for p in ("Eye", "Lid") for s in "LR" for n, t in (("", ""), ("2", "L"), ("3", "R")) for g in (("", "Glow") if p == "Eye" else ("",))}
    save(w, "FrozenHydra", STUDS, A(0, 2, 16), new, spots, on)
