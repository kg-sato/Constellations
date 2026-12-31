"""_bare_sea: the creatures of the sea and the insects after the owner's grades of 30 December (qa/detail/grades1230/BRIEF.md). Most of them never had fur: they keep their forms, their notes are
mended here and in their recipes; the few that wore hair or feathers of wedges get clean pieces and paint (see _bare.py)"""
import importlib
import re
import sys

import numpy as np

import _bare as B
import _fit
import _fix_sea as S
import _hover
import _voxel as V
from _bare import A, mix, teeth, unit

BARE, PAINT, HAIR, ALL, KEEP = {}, {}, {}, {}, {}
M = sys.modules["__main__"]
clear = lambda a, part: a.out(part, range(len(a.parts[part].faces)))                                           # noqa: E731    all of a part goes, its new form follows


# ------------------------------------------------------------------------------------------------ tools

def lens(a, part, path, ups, wide, high, tones, n=16, low=.6, twin=True):
    """one long clean piece with six sides, flat like a lens: a great lock, a wave, a petal. ups = where its back looks (one, or one for each place), wide, high = half widths and heights along it"""
    x = np.linspace(0, 1, n)
    p = V.curve([A(q) for q in path], n)
    ups = A(ups) if np.ndim(ups) > 1 else np.tile(A(ups), (2, 1))
    at = lambda t: np.interp(x, np.linspace(0, 1, len(t)), t)                                                  # noqa: E731
    up = np.stack([at(c) for c in ups.T], 1)
    d = unit(np.gradient(p, axis=0))
    k = unit(up - d * (up * d).sum(1, keepdims=True))
    s = np.cross(d, k)
    w, h = at(wide)[:, None], at(high)[:, None]
    C = np.stack([at(c) for c in A(tones).T], 1)
    rings = np.stack([p + s * w * e + k * h * z for e, z in ((-1, 0), (-.5, 1), (.5, 1), (1, 0), (.5, -low), (-.5, -low))], 1)
    for m in ((1, 1, 1), (-1, 1, 1))[:1 + twin]:
        S.loft(a, part, rings * A(m), C, soft=True)


def axis(line, ups, n=120):
    """the way along a body that winds -> f(q): (share of the way, way in units, how far above the line towards ups, how far beside it)"""
    p = V.curve([A(q) for q in line], n)
    x = np.linspace(0, 1, n)
    ups = A(ups) if np.ndim(ups) > 1 else np.tile(A(ups), (2, 1))
    up = np.stack([np.interp(x, np.linspace(0, 1, len(ups)), c) for c in ups.T], 1)
    d = unit(np.gradient(p, axis=0))
    up = unit(up - d * (up * d).sum(1, keepdims=True))
    s, far = np.cross(d, up), np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]

    def f(q):
        i = np.concatenate([((c[:, None] - p[None]) ** 2).sum(2).argmin(1) for c in np.array_split(q, max(1, len(q) // 4000))])
        e = q - p[i]
        go = (e * d[i]).sum(1)
        return (far[i] + go) / far[-1], far[i] + go, (e * up[i]).sum(1), (e * s[i]).sum(1)
    return f


def lay(a, part, pieces):
    """finished pieces of _bare.py (crest, tail ...) go to a part of the creature, as skin"""
    for q in pieces if isinstance(pieces, list) else [pieces]:
        V_, C_ = A(q["V"]), A(q["C"])
        M.write(a.b, part, [(V_[list(f)], C_[list(f)], 0) for f in q["F"]])


def cups(a, part, c, w, down, flat, a0=.12, a1=.97, size=.30, side=.38, rim=(255, 206, 240), hole=(120, 16, 112), rows=2, n=8, least=.045):
    """the cups of an arm: round, a raised rim and a dark hollow, in even rows that get smaller to the tip, each next to the one before. c, w = places and half widths of the arm, down(k) = where its belly
    looks at the place k, flat = its height against its width"""
    k_, x = np.arange(len(c)), np.linspace(0, len(c) - 1, 161)
    p = np.stack([np.interp(x, k_, q) for q in A(c).T], 1)
    r = np.interp(x, k_, w)
    look = [unit(A(down(k))) for k in range(len(c) - 1)]
    look = A([look[0], *(unit(i + j) for i, j in zip(look, look[1:])), look[-1]])
    look = np.stack([np.interp(x, k_, q) for q in look.T], 1)
    t = unit(np.gradient(p, axis=0))
    look = unit(look - t * (look * t).sum(1, keepdims=True))
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s, end, polys = far[-1] * a0, far[-1] * a1, []
    rim, hole = A(rim), A(hole)
    g = 2 * np.pi * (np.arange(n) + .5) / n
    at = lambda v, s: np.array([np.interp(s, far, q) for q in v.T])                                            # noqa: E731
    while s < end:
        R = float(np.interp(s, far, r))
        q = max(R * size, least)
        o, d, e = at(p, s), unit(at(look, s)), unit(at(t, s))
        b = np.cross(e, d)
        for m in ((1, -1) if rows == 2 else (0,)):
            u = unit(d + b * m * .22)
            y = unit(np.cross(e, u))
            z = o + d * R * flat * 1.0 + b * m * R * side
            ring = lambda k, h: z + (np.cos(g) * q * k)[:, None] * e + (np.sin(g) * q * k)[:, None] * y + u * h * q    # noqa: E731, B023
            rings = [ring(1.02, -.55), ring(.96, .42), ring(.60, .46), ring(.46, .15)]
            for i, tone, way in ((0, rim * (.80, .70, .84), 1), (1, rim, 0), (2, mix(rim, hole, .55), -1)):
                for j in range(n):
                    h = (j + 1) % n
                    f = np.stack([rings[i][j], rings[i][h], rings[i + 1][h], rings[i + 1][j]])
                    v = np.cross(f[2] - f[0], f[3] - f[1])
                    want = u if not way else (f.mean(0) - z) * way
                    f, v = (f, v) if v @ want > 0 else (f[::-1], -v)
                    polys.append((f, np.clip(tone * (.90 + .13 * unit(v)[2]), 0, 255), 0))
            f = rings[3] if np.cross(rings[3][1] - rings[3][0], rings[3][2] - rings[3][0]) @ u > 0 else rings[3][::-1]
            polys.append((f, hole, 0))
        s += q * 2.45
    M.write(a.b, part, polys)


def gone(a, part, which):
    """as drop_if(), and what is left stays known as hard: kept[] counts from the front, so the skin after it was taken for a thing that the creature wears"""
    n = len(a.parts[part].faces)
    S.drop_if(a, part, which)
    a.kept[part] = max(0, a.kept.get(part, 0) - (n - len(a.parts[part].faces)))


def own():
    """the creature's own file while it is built"""
    return sys.modules["__main__"]


# ------------------------------------------------------------------------------------------------ the claws of insects and crabs

GROUP = ("MeteorManta HarlequinShrimp CoilSnail NovaCaterpillar AmbrosiaBee HerculesBeetle CloverLadybug CloudSlime LunaMoth CyberAlien PhotonMantis LanternFirefly LeafsailAnt LoomSpider StarclawCrab "
         "ScorpioScorpion SunScarab WishingStarfish").split()


def shin(clay, part, h, k, f, r, tones, claw, twin=False, spikes=((.58, 1.0), (.84, .9)), reach=.7, claws=((-36, 1), (36, 1), (180, .62)), keel=False, was=S.R.shin):
    """stands for the shin of the kit: its claws were tufts of hair, each split into three leaves. Real ones now, as every other animal has them: a bed, a ridge, one curve to a point"""
    was(clay, part, h, k, f, r, tones, claw, twin, spikes, reach, (), keel)
    h, k, f = A(h), A(k), A(f)
    away = unit((k - h) * (1, 1, 0))
    g = k + (f - k) * .93
    g[2] = max(g[2], .50 * r)
    for a, q in claws:
        c, e = np.cos(np.radians(a)), np.sin(np.radians(a))
        w = A(away[0] * c - away[1] * e, away[0] * e + away[1] * c, 0) * r * q * reach
        at = lambda t, z: g * (1, 1, 0) + w * t + (0, 0, z * r)                                                 # noqa: E731, B023
        B.put(getattr(clay, "clay", clay), part, B.claw([at(.62, .46), at(1.35, .74), at(2.1, .52), at(2.65, .03)], .42 * r * q ** .5, B.tone_of(claw[len(claw) // 2]), B.tone_of(tones[3]), tip=.5), twin)


def boot_claw(self, part, path, up, wide, thick, tones, *a, was=S.K.Clay.lock, **k):
    """the three claws on each boot of the starfish were tufts of hair too"""
    if not part.startswith("Shin"):
        return was(self, part, path, up, wide, thick, tones, *a, **k)
    B.put(getattr(self, "clay", self), part, B.claw(path, wide * .92, B.tone_of(tones[-1]), B.tone_of(tones[0]), tip=.4), k.get("twin", False))


if S.PID in GROUP:
    S.R.shin = shin
if S.PID == "WishingStarfish":
    S.K.Clay.lock = boot_claw


# ------------------------------------------------------------------------------------------------ SirenManatee: "face looks wierd"

def siren_manatee(a):
    """the face stands in the recipe. Her hair was a curtain of strips: two great locks of water on each side now that break in a wave at their ends, one blue, one rose behind it"""
    clear(a, "Hair")
    lens(a, "Hair", [(.30, -1.02, 9.02), (1.22, -.92, 8.66), (1.86, -.86, 7.60), (2.02, -.98, 6.45), (2.20, -1.18, 5.40), (2.62, -1.40, 4.50), (3.30, -1.56, 4.02)], [(0, -.3, 1), (.8, -.5, .7), (.8, -.75, 0), (.6, -.9, 0), (.3, -1, .1), (0, -1, 0)],
         (.30, .46, .52, .54, .54, .40, .02), (.12, .20, .22, .22, .20, .15, .02), [(150, 20, 96), (222, 44, 128), (246, 104, 172), (255, 178, 212), (255, 238, 246)])
    lens(a, "Hair", [(.36, -1.46, 9.00), (1.10, -1.40, 8.66), (1.56, -1.36, 7.70), (1.60, -1.52, 6.70), (1.66, -1.80, 5.85), (1.98, -2.10, 5.10), (2.55, -2.34, 4.72)], [(0, -.3, 1), (.8, -.5, .7), (.8, -.75, 0), (.6, -.9, 0), (.3, -1, .1), (0, -1, 0)],
         (.24, .36, .40, .42, .42, .30, .02), (.12, .20, .20, .20, .18, .13, .02), [(18, 44, 170), (24, 96, 222), (44, 170, 244), (150, 226, 255), (240, 252, 255)])
    for part in ("ArmL", "ArmR"):                           # the bracelets lay inside the arms
        for q in a.pieces(part):
            if len(q[0]) == 96:
                a.move(part, q[1] - .05, q[1] + .05, size=1.13)
        a.move(part, (-2, -2.7, 4.2), (2, -2.2, 4.5), by=(0, 0, .05))


ALL["SirenManatee"] = siren_manatee


def siren_skin(s):
    """from the deep blue of her back to the pale blue of her belly; the dark of the back ends in a row of breaking waves"""
    o = s.o
    sky, sea, deep, night = A(196, 240, 255), A(84, 196, 246), A(28, 112, 226), A(34, 50, 170)
    blue = lambda c: c[:, 2] > c[:, 0] + 14                                                                    # noqa: E731
    line = np.vstack([o.LINE[:-1], o.TAIL[1:]])
    ax = axis(line[::2], [(0, 1, .2), (0, 1, .3), (0, .8, .8), (0, 0, 1), (0, -.5, 1), (0, -.75, .3)])
    size = lambda t: np.interp(t, (0, .22, .36, .55, .75, 1), (.70, 1.1, 1.3, 1.0, .72, .34))                 # noqa: E731

    def coat(q, d):
        t, _, v, _ = ax(q)
        return mix(mix(sky, sea, np.clip((v / size(t) + .9) / .8, 0, 1)[:, None]), sea * .96, np.clip(t * 1.2 - .6, 0, 1)[:, None])
    s.ground("Body|Tail|Tail2", coat, only=blue)
    s.ground("Arm.", lambda q, d: mix(sea, sky, np.clip((-q[:, 1] - 1.4) / 1.4, 0, 1)[:, None]), only=blue)

    def back(q):
        t, g, v, _ = ax(q)
        return v / size(t) - .42 + teeth(g, .92, .62, .80)
    P, R, k = o.P, o.K.turn((o.TILT, 0, 0)), o.HEAD_K
    own = lambda q: (q - P) @ R / k                                                                             # noqa: E731    a place in the measures of the head
    muzzle = lambda q: (lambda h: np.minimum(-h[:, 1] - .96 + .2 * np.clip(-.1 - h[:, 2], 0, 1), .30 - h[:, 2] + .3 * np.clip(-h[:, 1] - 1.2, 0, 1) - .35 * np.abs(h[:, 0])))(own(q))      # noqa: E731
    s.mark("Head", muzzle, lambda q: mix((206, 236, 250), (250, 252, 255), np.clip(-own(q)[:, 1] - .8, 0, 1)[:, None]), only=lambda c: blue(c) & (c[:, 1] > 110))
    s.mark("Body|Tail|Tail2", back, lambda q: mix(deep, night, np.clip(ax(q)[2] / size(ax(q)[0]) - .2, 0, 1)[:, None]), only=blue)


PAINT["SirenManatee"] = siren_skin


# ------------------------------------------------------------------------------------------------ DaybreakSunfish: "face looks wierd"

_hover.ALL.pop("DaybreakSunfish", None)                     # its spear is gone from the recipe


def daybreak_sunfish(a):
    """a fish's face now, rays that lie on the body, one broad fin on each side: all in the recipe"""


ALL["DaybreakSunfish"] = daybreak_sunfish


def sunfish_skin(s):
    """its face runs from the yellow of its crown over orange to the red of the first light under its chin; a dark band goes through the eye as on the fish of a reef, light spots under it"""
    o = s.o
    own = lambda q: (q - o.P) / o.HEAD_K                                                                       # noqa: E731
    gold = lambda c: (c[:, 0] > c[:, 2] + 40) & (c[:, 1] > c[:, 2] + 18) & (c[:, 0] > 90)                       # noqa: E731
    sun, amber, dawn = A(255, 200, 52), A(255, 146, 24), A(240, 84, 60)

    def coat(q, d):
        z = own(q)[:, 2]
        return mix(mix(dawn, amber, np.clip((z + .95) / .75, 0, 1)[:, None]), sun, np.clip((z + .1) / .7, 0, 1)[:, None])
    s.ground("Head|Jaw", coat, only=gold)
    s.ground("Rays", lambda q, d: mix(amber, sun, np.clip((q[:, 1] + 2.1) / 1.2, 0, 1)[:, None]), only=gold)


PAINT["DaybreakSunfish"] = sunfish_skin


# ------------------------------------------------------------------------------------------------ MeteorManta: "Back looks a little too messy, tail is fine"

def meteor_manta(a):
    """the stones that hung over its back circle the meteor with the others"""
    for lo, hi, to in (((0, 0, 4), (2, 2, 6), (1.42, 4.10, 6.62)), ((-2, 0, 4), (0, 2, 6), (-1.12, 4.75, 6.45))):
        q = next(q for q in a.pieces("Runes") if (q[1] > A(lo)).all() and (q[1] < A(hi)).all())
        for n in ("Runes", "RunesGlow"):
            a.move(n, lo, hi, by=A(to) - q[1], size=.8, about=q[1])
    a.lift("Runes", parent="Tail2", motion="orbit")


ALL["MeteorManta"] = meteor_manta


def manta_skin(s):
    """a crust that cools on its back: dark stone in long teeth, a glowing seam round it, the skin runs from bright mint to a deep blue at the tips of the wings; light spots behind on the wings"""
    mint, teal, deep = A(70, 240, 196), A(20, 176, 172), A(14, 82, 138)
    skin = lambda c: (c[:, 1] > c[:, 0] + 25) & (c[:, 1] > 70)                                                 # noqa: E731
    top = lambda n: n[:, 2] > .05                                                                               # noqa: E731
    run = lambda x: np.clip(x, 0, 1)[:, None]                                                                   # noqa: E731
    s.ground("Body|Fin[LR]", lambda q, d: mix(mix(mint, teal, run(np.abs(q[:, 0]) / 2.6)), deep, run((np.abs(q[:, 0]) - 2.4) / 2.6)), only=skin)
    s.ground("Tail2?", lambda q, d: mix(mint, deep, run((q[:, 1] - 2.0) / 2.6 + (q[:, 2] - 3) * .15)), only=skin)
    s.ground("Head", lambda q, d: mix(teal, mint, run((q[:, 2] - 2.4) / 1.1)), only=skin)
    crust = lambda k: lambda q: np.interp(q[:, 1], (-2.4, -1.7, -.4, 1.0, 2.0, 2.5), (.2, .55, .80, .72, .30, .10)) + teeth(q[:, 1], .74, .62, .7) + k - np.abs(q[:, 0])         # noqa: E731
    s.mark("Body|Fin[LR]", crust(.10), (255, 128, 70), only=skin, side=top)
    s.mark("Body|Fin[LR]", crust(0), lambda q: mix((92, 66, 140), (40, 28, 78), run((q[:, 1] + 1.6) / 3.4)), side=top, only=lambda c: skin(c) | (c[:, 0] > 180) & (c[:, 2] < 110))
    dots = [(x, y, r) for x, y, r in ((2.05, 1.05, .20), (2.70, 1.22, .17), (3.30, 1.50, .14), (3.84, 1.86, .11), (2.35, .55, .13), (3.02, .78, .11), (3.62, 1.16, .09))]
    s.mark("Fin[LR]", lambda q: s.spots(dots, (0, 1), .08, 6)(np.abs(q)), (196, 255, 236), side=top, only=skin)


PAINT["MeteorManta"] = manta_skin


# ------------------------------------------------------------------------------------------------ VortexOctopus: "Some of the tails are overlapping, make the suction cups look better"

def vortex_octopus(a):
    """its arms stand apart now (recipe). The cups are round, with a rim and a dark hollow, in two even rows; the tufts on its ridge have become one fin"""
    S.VortexOctopus(a)
    o = own()
    for i in o.ARMS:
        c, w, m, down, k0 = o.line_of(i)
        cups(a, "Tentacle%d" % i, c, w, down, .82, (k0 + 1.4) / m if i in (1, 8) else .52, .97 if i != 8 else .80, n=7)
    r = A([[*p, q[1]] for p, q in zip(o.HOOD, o.WIDE)])
    r = V.curve(r, 41)[17:]
    d = unit(np.gradient(r[:, :3], axis=0))
    up = np.cross(d, (1.0, 0, 0))
    up = up * np.where(up[:, 2:] > 0, 1, -1)
    n = np.linspace(0, len(r) - 1, 7).round().astype(int)
    lay(a, "Head", B.crest((r[:, :3] + up * r[:, 3:] * .93)[n], up[n], (.40, .95, 1.10, .95, .75, .55, .25), ((74, 24, 190), (150, 50, 230), (240, 84, 214), (255, 176, 236)), .15, .78, .42))


ALL["VortexOctopus"] = vortex_octopus


def octopus_skin(s):
    """rings of rose on its hood that get smaller to the point, a run from night at the brow to lilac at the top"""
    violet = lambda c: (c[:, 2] > c[:, 1] + 60) & (c[:, 2] > c[:, 0] + 20)                                       # noqa: E731
    s.mark("Head", lambda q: np.where(np.abs(q[:, 0]) > .3, s.spots([(.62, 5.02, .33), (1.10, 5.80, .29), (1.55, 6.52, .24), (2.02, 7.18, .19), (2.44, 7.74, .14), (1.62, 5.42, .20), (2.10, 6.20, .17), (2.52, 6.95, .13)], (1, 2), .05, 7)(q), -9),
           lambda q: mix((255, 120, 220), (255, 190, 244), np.clip((q[:, 2] - 5) / 2.6, 0, 1)[:, None]), only=violet)


PAINT["VortexOctopus"] = octopus_skin


# ------------------------------------------------------------------------------------------------ SpiralNautilus

def spiral_nautilus(a):
    """the light in its beak looked like the yolk of an egg, the cups like teeth that somebody had thrown on the arms, coral and barnacles like dirt on the clean shell"""
    for n in sorted({q[0] for q in own().LINES}):
        gone(a, n, lambda k, m: k == 16)
    S.SpiralNautilus(a)
    a.move("HeadGlow2", size=.2, by=(0, .55, .10))
    gone(a, "Body", lambda k, m: k in (46, 44))
    for n, c, w, down, m in own().LINES:
        cups(a, n, c, w, lambda k, down=down: down, .92, .16, .93 if m == 8 else .70, rim=(255, 236, 200), hole=(150, 40, 30), rows=1 if m == 8 else 2, size=.34 if m == 8 else .30)


ALL["SpiralNautilus"] = spiral_nautilus


# ------------------------------------------------------------------------------------------------ HarlequinShrimp

def star(a, part, c, r, tone=(255, 255, 255)):
    """a small star with six long points that reads from every side"""
    c, k = A(c), .15 * r
    polys = []
    for i in range(3):
        for e in (1, -1):
            d = np.eye(3)[i] * e
            u, w = np.eye(3)[(i + 1) % 3], np.eye(3)[(i + 2) % 3]
            q = [c + d * k + (u * x + w * y) * k for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            tip = c + d * r * (1 if i == 2 else .72)
            for j in range(4):
                f = A([q[j], q[(j + 1) % 4], tip])
                polys.append((f if np.cross(f[1] - f[0], f[2] - f[0]) @ (f.mean(0) - c) > 0 else f[::-1], A(tone), 0))
    M.write(a.b, part, polys)


def harlequin_shrimp(a):
    """the lights round it were flat rings that read as zeros, one of them before its mouth: stars now, like those on its gloves"""
    for n in ("Body", "BodyGlow"):                          # the medal lies on the belt
        a.move(n, (-.9, -1.1, 1.3), (.9, -.5, 2.0), by=(0, .10, .07))
    clear(a, "Planet")
    for c, r in (((2.75, -2.10, 7.70), .30), ((3.32, 1.50, 4.90), .40), ((-.75, 3.55, 6.90), .34), ((-3.55, .10, 5.90), .42)):
        star(a, "Planet", c, r)


ALL["HarlequinShrimp"] = harlequin_shrimp
BARE["DaybreakSunfish"], BARE["VortexOctopus"] = dict(blocks=0), dict(blocks=0)       # shorter than their carved twins now: else one corner of them is drawn out to where that ended. No blocks: he loves the sea creatures as they are
BARE["SpiralNautilus"], BARE["CometTadpole"] = dict(blocks=0), dict(blocks=0)            # they had only a spear in the air: since it is gone, _finish.py forgets that height and effect places are their own, unless they stand here


def shrimp_skin(s):
    """a run from the green of its head over the plates to the deep blue before the fan; dark spots with a light heart on the flanks, as the real one has them"""
    o = s.o
    leaf, sea, deep = A(150, 236, 44), A(16, 168, 160), A(20, 84, 168)
    green = lambda c: (c[:, 1] > c[:, 0] + 30) & (c[:, 1] > c[:, 2] + 40)                                        # noqa: E731
    ax = B.along(o.LINE)
    s.ground("Body", lambda q, d: (lambda t: mix(mix(leaf, sea, np.clip(t / .55, 0, 1)[:, None]), deep, np.clip((t - .45) / .5, 0, 1)[:, None]))(ax(q)[0]), only=green)
    at = [(o.spine(i)[0] + o.spine(i)[2] * k)[1:].tolist() + [r] for i, k, r in ((1.0, .42, .27), (3.0, .60, .30), (3.1, -.05, .22), (5.0, .45, .30), (7.0, .55, .27), (7.1, -.05, .20), (9.0, .45, .24), (11.0, .35, .19))]
    ink = lambda c: green(c) | (c[:, 2] > c[:, 0] + 30) & (c[:, 1] > c[:, 0] + 20)                                # noqa: E731
    s.mark("Body", s.spots(at, (1, 2), .06, 7), (16, 30, 84), only=ink, side=lambda n: np.abs(n[:, 0]) > .25)
    s.mark("Body", s.spots([(a, b, r * .48) for a, b, r in at], (1, 2), .06, 6), (255, 214, 130), only=lambda c: (c[:, 2] > c[:, 0]) & (c.sum(1) < 260), side=lambda n: np.abs(n[:, 0]) > .25)


PAINT["HarlequinShrimp"] = shrimp_skin


# ------------------------------------------------------------------------------------------------ CoilSnail

_hover.ALL.pop("CoilSnail", None)


def coil_snail(a):
    """the banner that hung in the air behind it had nothing to do with it"""
    a.drop("Body", (-.6, 2.35, 1), (.6, 2.95, 6.5))


ALL["CoilSnail"] = coil_snail


def snail_skin(s):
    """body and shell had one colour: the body is cream below and sand on its sides now, along its back lies a dark mantle that ends in the zigzag of a spark"""
    cream, sand, rust, dark = A(255, 236, 188), A(252, 190, 104), A(190, 78, 30), A(104, 38, 40)
    skin = lambda c: (c[:, 0] > c[:, 2] + 36) & (c[:, 0] > 90)                                                   # noqa: E731
    line = [(0, 4.15, .52), (0, 3.4, .40), (0, 2.5, .55), (0, .8, .83), (0, -.5, 1.10), (0, -1.35, 1.65), (0, -1.95, 2.45), (0, -2.35, 3.15), (0, -2.75, 3.7)]
    ax = axis(line, [(0, 0, 1), (0, 0, 1), (0, 0, 1), (0, .1, 1), (0, .5, 1), (0, .8, .8), (0, 1, .55), (0, 1, .4), (0, 1, .4)])
    size = lambda t: np.interp(t, (0, .1, .25, .45, .62, .8, 1), (.10, .25, .5, .78, .95, .8, .62))             # noqa: E731
    up = lambda q: (lambda w: w[2] / size(w[0]))(ax(q))                                                          # noqa: E731
    s.ground("Body|Tail", lambda q, d: mix(cream, sand, np.clip((up(q) + .75) / .7, 0, 1)[:, None]), only=skin)
    s.ground("Head|Jaw", lambda q, d: mix(sand, cream, np.clip((3.45 - q[:, 2]) / .9, 0, 1)[:, None]), only=lambda c: skin(c) & (c[:, 1] > 70) & (c[:, 1] < c[:, 0] * .80))
    spark = lambda q: np.abs(((ax(q)[1] / .62) % 1) - .5) * 2                                                    # noqa: E731
    s.mark("Body", lambda q: np.where((ax(q)[0] > .52) & (up(q) < .1), np.minimum(.17 - np.abs((ax(q)[1] / .50) % 1 - .5), -.42 - up(q)), -1), A(240, 178, 96), only=skin)
    s.mark("Body|Tail", lambda q: up(q) - .02 - .62 * spark(q), lambda q: mix(rust, dark, np.clip(up(q) - .15, 0, 1)[:, None]), only=skin)


PAINT["CoilSnail"] = snail_skin


# ------------------------------------------------------------------------------------------------ NovaCaterpillar

def nova_skin(s):
    """flames of magenta climb from its flesh over the shields, one long and one short on every ring; the shields run from gold at the head to a deep red at the end of the tail"""
    o = s.o
    gold, flame, ember = A(255, 176, 44), A(248, 108, 26), A(196, 40, 40)
    shell = lambda c: (c[:, 0] > c[:, 2] + 60) & (c[:, 1] > c[:, 2] - 6) & (c[:, 1] < c[:, 0] * .72) & (c[:, 0] > 90)      # noqa: E731
    ax = axis(o.LINE, [g.up for g in o.RINGS])
    size = lambda t: np.interp(t, np.linspace(0, 1, 8), o.THICK)                                               # noqa: E731
    parts = "Body|Coil.?|Neck.?"
    s.ground(parts, lambda q, d: (lambda t: mix(mix(ember, flame, np.clip(t / .5, 0, 1)[:, None]), gold, np.clip((t - .4) / .6, 0, 1)[:, None]))(ax(q)[0]), only=shell)

    def flames(k):
        def f(q):
            t, g, v, _ = ax(q)
            return teeth(g, .46, .62, .62) * np.where((g / .46).astype(int) % 2 == 0, 1, .62) - (v / size(t) + .16) + k
        return f
    s.mark(parts, flames(.06), (255, 214, 96), only=shell)
    s.mark(parts, flames(0), lambda q: mix((226, 30, 140), (150, 14, 110), np.clip(-ax(q)[2] / size(ax(q)[0]) + .4, 0, 1)[:, None]), only=lambda c: shell(c) | (c[:, 0] > 180) & (c[:, 1] > 150) & (c[:, 2] < 130))


PAINT["NovaCaterpillar"] = nova_skin


def nova_caterpillar(a):
    """the golden mark on its brow stood off the nose like a visor"""
    _fit.wrap(a, "Head", (-.3, -2.4, 5.4), (.3, -1.9, 6.2), out=(0, -.80, .60), on=["Head"], gap=.03, bend=1.0)


ALL["NovaCaterpillar"] = nova_caterpillar


# ------------------------------------------------------------------------------------------------ AmbrosiaBee: "Fur"

def ambrosia_bee(a):
    """the ruff of ragged locks is one smooth collar now (recipe); the plates lie on it, the shield is held clear of the breast"""
    for n, s in (("ArmL", 1), ("ArmR", -1)):
        a.move(n, (.8 if s > 0 else -2, -1, 4.95), (2 if s > 0 else -.8, .8, 6.2), by=(.26 * s, -.02, .08))
    for n in ("ArmL", "ArmLGlow"):
        a.move(n, (.9, -2.6, 3.2), (3.2, -1.62, 5.9), by=(.62, .10, -.25), size=.74, about=(1.82, -1.86, 4.55))


ALL["AmbrosiaBee"] = ambrosia_bee


def bee_skin(s):
    """the ruff runs from cream at the neck to amber and ends in long teeth over the dark breast, a thin line of cream along them; a second row of teeth where it lies double"""
    pale, honey, amber, dark = A(255, 246, 216), A(255, 206, 108), A(228, 132, 36), A(66, 40, 44)
    ruff = lambda c: (c[:, 0] > 120) & (c[:, 1] > .60 * c[:, 0]) & (c[:, 2] > .38 * c[:, 0])                       # noqa: E731
    round_ = lambda q: np.arctan2(q[:, 0], -q[:, 1] - .07) + 9                                                    # noqa: E731
    s.ground("Body", lambda q, d: mix(honey, pale, np.clip((q[:, 2] - 4.7) / .8, 0, 1)[:, None]), only=ruff)
    edge = lambda q, z, high, turn: q[:, 2] - z - teeth(round_(q), 2 * np.pi / 12, high, .5, turn)                 # noqa: E731
    warm = lambda c: ruff(c) | (c[:, 0] > 150) & (c[:, 2] < c[:, 0] * .6)                                         # noqa: E731
    s.mark("Body", lambda q: np.where(q[:, 2] < 6.2, -edge(q, 4.98, .52, .5), -1), amber, only=ruff)
    s.mark("Body", lambda q: -edge(q, 4.42, .44, 0), dark, only=warm)


PAINT["AmbrosiaBee"] = bee_skin


# ------------------------------------------------------------------------------------------------ HerculesBeetle

def hercules_beetle(a):
    """the skin of the lion was a heap of leaves: a mane of two clean frills round its head, a smooth pelt behind it that is painted"""
    o = own()
    f = a.b.lion
    rust, orange, gold, light = (120, 40, 22), (226, 104, 24), (255, 178, 44), (255, 224, 120)
    g = np.radians(np.linspace(-128, 128, 13))
    for y, rx, rz, z, high, step, tones, lean in ((.62, .92, .84, -.02, 1.14, .66, (rust, (190, 66, 20), orange), .80), (.24, .70, .66, .02, .92, .56, (orange, gold, light), .42)):
        line = [f.at((np.sin(q) * rx, y + .06 * abs(q), z + np.cos(q) * rz)) for q in g]
        ups = [f.R @ A(np.sin(q), lean, np.cos(q)) for q in g]
        lay(a, "Mane", B.crest(line, ups, [high * k for k in (.55, .85, 1.0, 1.0, 1.0, .85, .55)], tones, .20, step, .34, lean=.5, mid=.5))

ALL["HerculesBeetle"] = hercules_beetle


def beetle_skin(s):
    """the pelt: gold over the shoulders, rust behind, a clean toothed end over the armour"""
    rust, orange, gold = A(150, 52, 20), A(232, 116, 28), A(255, 180, 48)
    fur = lambda c: (c[:, 0] > c[:, 2] + 50) & (c[:, 1] < c[:, 0] * .8)                                           # noqa: E731
    o = s.o
    flat = lambda q: (q - o.ABOUT) @ o.LEAN + o.ABOUT                                                            # noqa: E731    a place of the level body
    round_ = lambda q: np.arctan2(flat(q)[:, 0], flat(q)[:, 2] - 2.0)                                             # noqa: E731
    s.mark("Mane", lambda q: flat(q)[:, 1] * 0 + 1, lambda q: mix(gold, orange, np.clip((flat(q)[:, 1] + 1.3) / .8, 0, 1)[:, None]), only=lambda c: fur(c) & (np.abs(c[:, 0] / np.maximum(c[:, 1], 1) - 1.66) < .5), side=lambda n: n[:, 0] == n[:, 0])
    s.mark("Mane", lambda q: np.where(flat(q)[:, 1] < -.2, flat(q)[:, 1] + .72 - teeth(round_(q), .30, .40, .5), -1), rust, only=fur)
    s.mark("Mane", lambda q: 1.62 + teeth(flat(q)[:, 1], .44, .60, .5) - flat(q)[:, 2], (80, 70, 98), only=lambda c: c[:, 0] > c[:, 2] + 30)


PAINT["HerculesBeetle"] = beetle_skin


# ------------------------------------------------------------------------------------------------ OracleDolphin: "Too basic for a cosmic"

def oracle_dolphin(a):
    """the third eye and the ring round its neck as before; the constellation, the diadem and the veils stand in the recipe"""
    out = S.K.turn((10, 0, 0)) @ unit((0, -.80, .60))
    for n in ("Head", "HeadGlow"):
        a.move(n, (-.3, -4, 4.8), (.3, -3.3, 6), size=.84, about=(0, -3.70, 5.42), by=(0, .10, .04))
    _fit.wrap(a, "Head", (-.3, -4, 4.8), (.3, -3.2, 6), out=out, on=["Head"], gap=.02, down=(0, -.6, -.8))
    a.move("Neck", size=1.09)


ALL["OracleDolphin"] = oracle_dolphin


def dolphin_skin(s):
    """the night sky lies on its back like a mantle: indigo above, violet and magenta to its border, which rolls in waves with a seam of gold; the flanks run from rose to a warm white below"""
    o = s.o
    night, violet, magenta = A(34, 26, 116), A(88, 40, 176), A(196, 44, 170)
    rose, light, milk = A(250, 104, 172), A(255, 176, 208), A(255, 240, 236)
    pink = lambda c: (c[:, 0] > c[:, 1] + 24) & (c[:, 2] > c[:, 1] + 4) & (c[:, 1] > 100)                         # noqa: E731
    bare = lambda c: (c[:, 1] > c[:, 0] + 40) & (c[:, 1] > c[:, 2] + 40)                                       # noqa: E731    the colour that the recipe gives to its coat
    ax = axis(o.LINE[::3], o.BACK[::3])
    size = lambda t: np.interp(t, np.linspace(0, 1, 34), o.WIDE)                                                # noqa: E731
    up = lambda q: (lambda w: w[2] / size(w[0]))(ax(q))                                                          # noqa: E731
    body = "Body|Tail|Neck"

    def wave(k):
        def f(q):
            t, g, v, _ = ax(q)
            return v / size(t) - .30 + .30 * np.sin(np.pi * ((g / 1.25) % 1) ** 1.6) + k
        return f
    s.mark(body, wave(0), lambda q: mix(mix(magenta, violet, np.clip((up(q) - .15) / .35, 0, 1)[:, None]), night, np.clip((up(q) - .45) / .4, 0, 1)[:, None]), only=bare)
    s.mark(body, wave(.07), (255, 206, 92), only=bare)
    s.mark(body, lambda q: q[:, 0] * 0 + 1, lambda q: mix(mix(milk, light, np.clip((up(q) + .75) / .5, 0, 1)[:, None]), rose, np.clip((up(q) + .25) / .6, 0, 1)[:, None]), only=bare)
    own_ = lambda q: (q - o.P) @ o.TURN / o.HEAD_K                                                               # noqa: E731
    cap = lambda k: lambda q: (lambda h: h[:, 2] - .47 + .42 * np.clip(h[:, 1] + .1, 0, .6) - .55 * np.clip(-h[:, 1] - .55, 0, 1) + .10 * np.cos(h[:, 0] * 9) * (np.abs(h[:, 0]) < .7) - 1.6 * np.clip(np.abs(h[:, 0]) - .46, 0, 1) * (h[:, 1] < -.2) + k)(own_(q))      # noqa: E731
    s.mark("Head", cap(.05), (255, 206, 92), only=pink)
    s.mark("Head", cap(0), lambda q: mix(violet, night, np.clip((own_(q)[:, 2] - .5) / .25, 0, 1)[:, None]), only=lambda c: pink(c) | (c[:, 0] > 180) & (c[:, 1] > 130) & (c[:, 2] < 130))


PAINT["OracleDolphin"] = dolphin_skin


# ------------------------------------------------------------------------------------------------ TwinkleSeahorse: "horn points too forward"

def twinkle_seahorse(a):
    """the lance lay flat over its snout: it rises from the brow like the horn of a unicorn; the ribbons begin at its new place and fly past the horns on the outside"""
    root, up = A(0, -1.42, 7.42), (-42, 0, 0)
    a.move("Head", (-.4, -4, 7.45), (.4, -1.45, 8.3), tilt=up, about=root)
    turn = S.K.turn(up)
    a.b.emit["Lance"] = S.Vector(root + turn @ (A(tuple(a.b.emit["Lance"])) - root))
    S.TwinkleSeahorse(a)
    clear(a, "Ribbon")
    tones = [(84, 34, 178), (134, 70, 226), (206, 128, 250)]
    for s, z in ((1, 0), (-1, .22)):
        S.ribbon(a, "Ribbon", [(.06 * s, -1.62, 8.22), (.72 * s, -1.42, 8.44 + z), (1.36 * s, -.78, 8.28 + z), (1.86 * s, -.05, 8.06 + z), (2.44 * s, .52, 8.44 + z)], .25, tones)


ALL["TwinkleSeahorse"] = twinkle_seahorse


# ------------------------------------------------------------------------------------------------ LunaMoth

ALL["LunaMoth"] = lambda a: None                            # the locks of her ruff are gone: one smooth collar (recipe)


def moth_skin(s):
    """her ruff is moonlight: white at the neck, a cool mint below, a ring of violet moons on it, a clean scalloped hem"""
    white, mint, violet = A(250, 252, 240), A(150, 236, 190), A(116, 30, 150)
    ruff = lambda c: (c[:, 1] > c[:, 0] + 40) & (c[:, 1] > c[:, 2] + 40)                                       # noqa: E731
    s.ground("Body", lambda q, d: mix(mint, white, np.clip((q[:, 2] - 4.5) / .9, 0, 1)[:, None]), only=ruff)
    n, r = 14, 1.0
    g = lambda q: (np.arctan2(q[:, 0] / 1.04, -(q[:, 1] - .02) / .94) / (2 * np.pi) * n + .5) % 1 - .5           # noqa: E731    -.5 .. .5 in each of the fields round her
    x = lambda q: g(q) * 2 * np.pi * r / n                                                                       # noqa: E731
    pale = lambda c: (c[:, 1] > c[:, 2] + 2) & (c[:, 1] >= c[:, 0]) & (c[:, 1] > 110)                            # noqa: E731
    s.mark("Body", lambda q: np.where(np.abs(q[:, 2] - 4.98) < .5, np.minimum(.18 - np.hypot(x(q), q[:, 2] - 4.98), np.hypot(x(q) - .085, q[:, 2] - 4.98) - .145), -1), violet, only=pale, near=.06)
    s.mark("Body", lambda q: 4.46 + .16 * np.abs(np.cos(g(q) * np.pi)) - q[:, 2], violet, only=pale, near=.12)


PAINT["LunaMoth"] = moth_skin


# ------------------------------------------------------------------------------------------------ LoomSpider

ALL["LoomSpider"] = importlib.import_module("_fix_made").LoomSpider


def spider_skin(s):
    """its belly was a heap of leaves: a smooth spindle that wears what it weaves, two bands of zigzag in rose and lilac between lines of gold"""
    o = s.o
    night, violet, lilac, rose, gold = A(46, 34, 120), A(104, 84, 226), A(196, 170, 255), A(244, 70, 142), A(250, 190, 60)
    skin = lambda c: (c[:, 2] > c[:, 0] + 14) & (c[:, 2] > c[:, 1] + 14)                                          # noqa: E731
    ax = axis([o.spine(t)[0] for t in np.linspace(0, 1, 15)], (0, -.4, 1))
    s.ground("Belly", lambda q, d: mix(night, violet, np.clip((ax(q)[2] + .5) / 1.6, 0, 1)[:, None]), only=skin)
    zig = lambda q, k: np.abs(((np.arctan2(ax(q)[3], ax(q)[2]) / (2 * np.pi) * k + .25) % 1) - .5) * 2            # noqa: E731    0 .. 1 .. 0, k times round it
    band = lambda at, half, high, k: lambda q: half - np.abs(ax(q)[0] - at - (zig(q, k) - .5) * high)            # noqa: E731
    for at, half, tone in ((.655, .066, rose), (.30, .062, lilac)):
        s.mark("Belly", band(at, half + .020, .09, 12), gold, only=skin)
        s.mark("Belly", band(at, half, .09, 12), tone, only=lambda c: c[:, 0] > c[:, 2] + 40)


PAINT["LoomSpider"] = spider_skin


# ------------------------------------------------------------------------------------------------ CloverLadybug, LeafsailAnt, PhotonMantis, CyberAlien, CloudSlime: no notes; a run of colour and one clean pattern each

def ladybug_skin(s):
    """the lacquer of its shell runs from a bright red on top to a deep one at the hem"""
    red = lambda c: (c[:, 0] > c[:, 1] + 90) & (c[:, 0] > c[:, 2] + 90)                                          # noqa: E731
    s.ground("Wing[LR]", lambda q, d: mix(A(150, 10, 28), A(255, 62, 34), np.clip((q[:, 2] - 1.5) / 2.2, 0, 1)[:, None]), only=red)


PAINT["CloverLadybug"] = ladybug_skin


def ant_skin(s):
    """crimson above, wine below; the hind body wears dark flames that rise from its underside"""
    red = lambda c: (c[:, 0] > c[:, 1] + 60) & (c[:, 0] > c[:, 2] + 50)                                          # noqa: E731
    lo, hi = s.box("Tail")
    s.ground("Body|Tail", lambda q, d: mix(A(124, 12, 30), A(250, 62, 34), np.clip((q[:, 2] - lo[2]) / (hi[2] - lo[2]) * 1.25 - .15, 0, 1)[:, None]), only=red)
    s.mark("Tail", lambda q: lo[2] + .22 * (hi[2] - lo[2]) + teeth(q[:, 1], .52, .30 * (hi[2] - lo[2]), .7) - q[:, 2], A(92, 8, 30), only=red)


PAINT["LeafsailAnt"] = ant_skin


def mantis_skin(s):
    """from lime on its back to a deep emerald below, light bars across the hind body"""
    leaf = lambda c: (c[:, 1] > c[:, 0] + 25) & (c[:, 1] > c[:, 2] + 40)                                         # noqa: E731
    lime, green, deep = A(168, 236, 62), A(66, 176, 58), A(8, 92, 74)
    lo, hi = s.box("Body")
    s.ground("Body|Tail|Neck|Head|Arm.|Leg..", lambda q, d: mix(mix(deep, green, np.clip((q[:, 2] - lo[2]) / 1.5, 0, 1)[:, None]), lime, np.clip((q[:, 2] - lo[2] - 1.4) / 3.0, 0, 1)[:, None]), only=leaf)


PAINT["PhotonMantis"] = mantis_skin


def alien_skin(s):
    """dark bands on its arms and legs, a light belly, deep green towards hands and feet"""
    leaf = lambda c: (c[:, 1] > c[:, 0] + 25) & (c[:, 1] > c[:, 2] + 25)                                         # noqa: E731
    o, light, green, deep = s.o, A(176, 246, 128), A(84, 200, 84), A(10, 104, 84)
    s.ground("Body|Neck", lambda q, d: mix(green, light, np.clip(-d[:, 1] * .9 + .1, 0, 1)[:, None]), only=leaf)
    for n in s.names("Arm.|Low.|Leg.|Shin."):
        lo, hi = s.box(n)
        i = int(np.argmax(hi - lo))
        s.mark(n, lambda q, i=i, lo=lo: .20 - np.abs(((q[:, i] - lo[i]) / .80 + .20 * np.abs(np.sin(q[:, (i + 1) % 3] * 3))) % 1 - .5), deep, only=leaf, near=.34)


PAINT["CyberAlien"] = alien_skin


def cyber_alien(a):
    """the plates on its shins had sunk into them, only their corners looked out"""
    for n in ("ShinL", "ShinR", "ShinLGlow", "ShinRGlow"):
        s = 1 if n[4] == "L" else -1
        a.move(n, (-3, -3, .8), (3, 3, 2.1), by=(.05 * s, -.17, .06), size=1.06)


ALL["CyberAlien"] = cyber_alien


def slime_skin(s):
    """jelly: light on top, deep magenta below, and the cloud on its shoulders melts down over it in pale drops"""
    jelly = lambda c: (c[:, 0] > c[:, 1] + 50) & (c[:, 0] > c[:, 2] + 14) & (c[:, 2] > c[:, 1] + 10)              # noqa: E731
    top, mid, low, cream = A(255, 142, 204), A(240, 88, 166), A(186, 42, 128), A(255, 226, 244)
    s.ground("Body|Arm.|Head|Jaw", lambda q, d: mix(mix(low, mid, np.clip(q[:, 2] / 2.0, 0, 1)[:, None]), top, np.clip((q[:, 2] - 2.2) / 2.2, 0, 1)[:, None]), only=jelly)
    for r, tone in ((1.0, (255, 128, 206)), (.76, (166, 62, 196))):                                              # the rings round the light in its chest
        s.mark("Body", lambda q, r=r: np.where(q[:, 1] < -1.02, r - np.hypot(q[:, 0], (q[:, 2] - 1.95) / 1.05), -1), tone, only=lambda c: jelly(c) | (c[:, 0] > 150) & (c[:, 2] > 150))
    round_ = lambda q: np.arctan2(q[:, 1], np.abs(q[:, 0]) - 2.0) / (2 * np.pi) * 9                                # noqa: E731
    drop = lambda q: np.abs(np.sin(np.pi * round_(q))) ** .7 * (.30 + .34 * (np.floor(round_(q)).astype(int) % 2 == 0) + .16 * (np.floor(round_(q)).astype(int) % 3 == 0))       # noqa: E731
    s.mark("Arm.|Body", lambda q: np.where(np.abs(q[:, 0]) > 1.2, q[:, 2] - 3.36 + drop(q), -1), cream, only=lambda c: (c[:, 0] > c[:, 1] + 20) & (c[:, 0] > c[:, 2]))


PAINT["CloudSlime"] = slime_skin
