"""landing_set (2026-12-29, qa/detail/FIX_BRIEF.md): the small things of the fall, the landing and the way home that were single cubes, flat strips and planks.
A pack of setkit, "Landing":
  LandBlast   the burst of a blow, 10 studs: jets of blocks out of a white-hot heart, white over yellow to orange (Pets/BlockFx, B.Star). Two Neon parts, so
              that the heart goes out before the flames do
  LandCrack   the burst ground round the crater (Pets/Meteors): a dark edge, a vein of light in it that runs out to nothing, broken plates along it (Tint = the
              ground's colour)
  LandClod1..3  turf thrown up, 1 stud: grass and half a stud on top, earth and roots below (Cine/HomeWays)
  LandSod1..2   a piece of the lawn that breaks up, 2.3 studs (Cine/HomecomingFilm); its top is at y 0
  LandTrack   3 studs of a furrow that a heel has drawn, along x, turned-up turf on both sides
  LandSlab1..3  a broken plate of the ground, 9 x 3 x 6.5: studs on top (TintTop), torn rock in layers under it (TintRock) (Pets/WakeSets)
  LandGold, LandGoldB  the gold stones of the two gates in the cloud canyon (Pets/FallStage; film_props' arch): Neon with their light painted in, for in the
              canyon's violet light a yellow stone looks like olive wood
  LandGrass1..2  bent blades with a fold and a light tip, 5 studs wide, on y 0 (Pets/FallEndingsStar); the film sets the colour
    python tools/art/turn.py tools/art/landing_set.py [only=...] [views]
Game axes and studs: +X right, +Y up, -Z front."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402
from film_props import glow, ramp  # noqa: E402

S = T.S
T.paint("turf", (76, 142, 50), (116, 198, 80), S.LEAF)  # Hub.luau's Floor (88, 156, 62) with its stud picture: lighter than the part's own colour
T.paint("soil", (92, 58, 40), (146, 100, 66), S.EARTH)
T.paint("soil2", (72, 44, 34), (112, 74, 50), S.EARTH)
T.paint("root", (178, 140, 96), (206, 170, 120), S.EARTH)


class Set(T.Set):
    """a Set that also takes finished meshes: their colours are theirs, no light is laid over them"""
    def __init__(self, name, **o):
        super().__init__(name, **o)
        self.raws = []

    def raw(self, part, rows):
        """rows = [(corners, triangles, colours 0..255, normals)]"""
        at, out = 0, [[], [], [], []]
        for v, f, c, n in rows:
            for k, a in enumerate((np.asarray(v, float), np.asarray(f, int) + at, np.asarray(c, float) / 255, np.asarray(n, float))):
                out[k].append(a)
            at += len(v)
        self.raws.append([part, *(np.concatenate(a) for a in out)])
        return self

    def built(self):
        out = super().built() if self.items or self.grids else []
        for part, v, f, c, n in self.raws:
            assert len(f) < 20000, (self.name, part, len(f))
            out.append([f"{self.name}_{part}", v, f, np.clip(c, 0, 1), n])
        return out


def block(size, at, R, color, bevel=.14):
    """one block with chamfered edges; color(points, normals) -> 0..255"""
    v, n, f = B._box(size, bevel * min(size), (1, 1))
    v, n = v @ R.T + np.asarray(at, float), n @ R.T
    return v, [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)], color(v, n), n


def around(d):
    """a turn that lays x along d"""
    d = np.asarray(d, float) / np.linalg.norm(d)
    s = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))
    s /= np.linalg.norm(s)
    return np.array([d, s, np.cross(d, s)]).T


FIRE = ((255, 255, 250), (255, 250, 214), (255, 232, 132), (255, 196, 58), (252, 138, 34), (224, 76, 30))


@T.model
def LandBlast():
    m = Set("LandBlast")
    r = np.random.default_rng(12)
    lamp = np.array((-.35, .8, -.5)) / np.linalg.norm((-.35, .8, -.5))

    def fire(more):
        def of(v, n):  # hotter inside; the side of a block that looks away from the light is a step cooler
            u = np.linalg.norm(v, axis=1) / 5.2 + more + .2 * (.5 - .5 * (n @ lamp))
            return np.array([glow(ramp(FIRE, x)) for x in u])
        return of
    heart, flames = [], []
    for i in range(15):
        y, a = 1 - 2 * (i + .5) / 15, i * 2.39996
        d = np.array((math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)))
        heart.append(block((1.35,) * 3, d * 1.05, S.turn(*r.uniform(-40, 40, 3)), fire(-.16)))
    for i in range(15):                                      # the jets: seen from the front a wreath, a few of them come toward the lens
        a = math.tau * (i + r.uniform(-.24, .24)) / 15
        d = np.array((math.cos(a), math.sin(a), r.uniform(-.55, .2)))
        d /= np.linalg.norm(d)
        long, t, s = (5.1 if i % 2 else 3.7) * r.uniform(.86, 1.06), 1.5, r.uniform(1.25, 1.5)
        side = np.cross(d, (0, 0, 1))
        while t < long:
            k = max(1 - (t - 1.5) / (long - 1.2), .16)
            at = d * t + side * r.uniform(-.24, .24) * s * k
            flames.append(block((1.35 * s * k, s * k, s * k), at, around(d) @ S.turn(*r.uniform(-24, 24, 3)), fire(.04 * r.uniform(-1, 1))))
            if r.random() < .62:                             # smaller ones beside it, so that a jet is no string of beads
                q = r.uniform(.4, .62) * s * k
                flames.append(block((q,) * 3, at + side * r.choice((-1, 1)) * .72 * s * k + d * r.uniform(-.2, .3), S.turn(*r.uniform(-45, 45, 3)), fire(.09)))
            t += 1.02 * s * k
        flames.append(block((.2,) * 3, d * (long + .5), S.turn(*r.uniform(-45, 45, 3)), fire(0)))
    return m.raw("GlowHeart", heart).raw("GlowFire", flames)


def ribbon(p, wide, y, colors):
    """a flat strip along the points p, `wide` studs at each of them, looking up; colors = across it: left edge, middle, right edge at each point"""
    p, n = np.asarray(p, float), len(p)
    v, f, c = [], [], []
    for i in range(n):
        a = p[i] - p[i - 1] if i else p[1] - p[0]
        b = p[i + 1] - p[i] if i < n - 1 else a
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        s = np.array((-(a + b)[1], (a + b)[0]))
        s /= np.linalg.norm(s)
        s /= max(s @ (-b[1], b[0]), .6)                       # as wide in a bend as before it
        for k in (-.5, 0, .5):
            q = p[i] + s * k * wide[i]
            v.append((q[0], y, q[1]))
        c += list(colors[i])
        if i:
            j = 3 * i
            for k in (0, 1):
                f += [(j - 3 + k, j - 2 + k, j + k), (j - 2 + k, j + 1 + k, j + k)]
    v = np.array(v)
    f = np.array(f)
    down = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])[:, 1] < 0
    f[down] = f[down][:, ::-1]
    return v, f, np.array(c, float), np.tile((0, 1.0, 0), (len(v), 1))


@T.model
def LandCrack():
    m = Set("LandCrack")
    r = np.random.default_rng(8)
    edge, vein, chips, light = [], [], [], []

    def run(p, a, w, n, L, heat):
        pts, a0 = [np.array(p, float)], a
        for i in range(n):
            a = a0 + (1 if i % 2 else -1) * r.uniform(.2, .62)
            pts.append(pts[-1] + L * r.uniform(.6, 1.15) * np.array((math.cos(a), math.sin(a))))
        far = np.linspace(0, 1, n + 1)
        wide = w * (1 - far) ** .75 * r.uniform(.8, 1.15, n + 1)
        wide[-1] = .02
        dark = [((40, 30, 42), (26, 18, 28), (40, 30, 42))] * (n + 1)
        edge.append(ribbon(pts, wide + .5 * (1 - far) ** .6 + .05, 0, dark))
        hot = []
        for u in far:
            x = 1 - heat * (1 - u)
            hot.append((glow(ramp(FIRE, .72 + .27 * x)), glow(ramp(FIRE, .1 + .7 * x)), glow(ramp(FIRE, .72 + .27 * x))))
        vein.append(ribbon(pts, wide * .66, .05, hot))
        for i in range(1, n):
            if wide[i] > .5 and r.random() < .8:              # a plate of the ground beside it, tipped up at the crack
                d = pts[i + 1] - pts[i]
                d /= np.linalg.norm(d)
                s, q = np.array((-d[1], d[0])) * r.choice((-1, 1)), r.uniform(1.1, 2.1)
                at = (pts[i] + pts[i + 1]) / 2 + s * (.5 * wide[i] + .62 * q)
                turned = S.turn(0, math.degrees(-math.atan2(s[1], s[0])), 0) @ S.turn(0, 0, -r.uniform(7, 15))
                chips.append(block((q, .5, q * r.uniform(1, 1.5)), (at[0], .02, at[1]), turned, lambda v, n: np.clip(120 + 118 * n[:, 1:2], 74, 238) * np.ones(3), .2))
        return pts, wide
    for i in range(13):
        a = math.tau * (i + r.uniform(-.2, .2)) / 13
        if i == 3:
            continue                                          # there the lens of the third ending lies (FallEndingsStar, LIE)
        w, n = r.uniform(1.5, 2.5), 7 if i % 2 else 9
        pts, wide = run((27 * math.cos(a), 25 * math.sin(a)), a, w, n, r.uniform(2.7, 3.7), 1)
        p, q = np.array(pts[0]), np.array(pts[-3])
        light.append("{ %.1f, %.1f, %.1f, %.2f }" % (*((p + q) / 2), np.linalg.norm(q - p), math.atan2(*(q - p)[::-1])))
        for k in (2, 4, 5):                                   # it forks, thinner each time
            if r.random() < .75:
                run(pts[k], a + r.choice((-1, 1)) * r.uniform(.6, 1.05), .5 * wide[k], 4, r.uniform(1.3, 2.2), .8 - .1 * k)
    v = np.concatenate([e[0] for e in edge])
    assert not ((v[:, 0] > -3.5) & (v[:, 0] < 6) & (v[:, 2] > 16)).any(), "a crack before the lens of the third ending"
    print("CRACKS of Meteors.luau (middle x, z, length, angle):", ", ".join(light))
    return m.raw("Edge", edge).raw("GlowVein", vein).raw("TintChips", chips)


def box(size, r):
    """softkit's rbox with one plain edge: 44 triangles, there are dozens of these in a picture"""
    v, _, f = B._box(size, r, (1, 1))
    return S.Solid(v, f, 80)


def turf(m, w, deep, seed, stud, top=0.0):
    """a piece of the lawn: grass w studs wide with its stud, earth under it that gets narrower and ends in crumbs"""
    r = np.random.default_rng(seed)
    g = .17 * w
    m.add(box((w, g, w * r.uniform(.86, 1)), .28 * g), "turf", at=(0, top - g / 2, 0))
    if stud:
        m.add(S.lathe([(0, 0), (stud, 0), (stud, .05 * w), (stud - .03 * w, .075 * w), (0, .075 * w)], n=10, soft=40), "turf", at=(0, top - .01 * w, 0), tone=((116, 198, 80), (138, 216, 100)))
    for i in range(4):                                        # blades that hang over the edge
        a = math.radians(90 * i + r.uniform(-20, 20))
        m.add(box((.2 * w, .2 * w, .12 * w), .03 * w), "turf", at=(.44 * w * math.cos(a), top - g - .02 * w, .42 * w * math.sin(a)), rot=(0, -math.degrees(a) + 90, 0))
    y, k = top - g, .94
    for i in range(3):
        h = deep * (.42, .34, .3)[i]
        m.add(box((w * k * r.uniform(.88, 1), h, w * k * r.uniform(.84, 1)), .16 * h), ("soil", "soil2", "soil")[i], at=(r.uniform(-.05, .05) * w, y - h / 2 + .02 * w, r.uniform(-.05, .05) * w), rot=(0, r.uniform(-14, 14), r.uniform(-5, 5)))
        y, k = y - h * .9, k * r.uniform(.68, .8)
    for i in range(3):
        a, q = r.uniform(0, math.tau), r.uniform(.12, .22) * w
        m.add(box((q, q, q), .2 * q), str(r.choice(("soil", "soil2", "root"))), at=(.42 * w * math.cos(a), top - g - r.uniform(.3, .75) * deep, .42 * w * math.sin(a)), rot=tuple(r.uniform(-40, 40, 3)))
    return m


for _k, (_seed, _stud) in enumerate(((3, .27), (9, 0), (14, .2)), 1):
    T.MODELS[f"LandClod{_k}"] = lambda n=f"LandClod{_k}", seed=_seed, stud=_stud: turf(Set(n, reach=1, grow=1.2, least=0), 1, .62, seed, stud, .42)
for _k, _seed in ((1, 5), (2, 21)):
    T.MODELS[f"LandSod{_k}"] = lambda n=f"LandSod{_k}", seed=_seed: turf(Set(n, reach=2, grow=1.2, least=0), 2.3, 1.5, seed, .72)


@T.model
def LandTrack():
    m = Set("LandTrack", reach=1.2, grow=1.2, least=0)
    r = np.random.default_rng(6)
    for i in range(4):                                        # the trough, its bottom uneven
        m.add(box((.95, .16, .84 * r.uniform(.86, 1.1)), .05), "soil2", at=(-1.2 + .8 * i, -.03 + .02 * (i % 2), r.uniform(-.05, .05)), rot=(0, r.uniform(-7, 7), 0))
    for s in (-1, 1):
        for i in range(5):
            q = r.uniform(.26, .5)
            x, z = -1.4 + .7 * i + r.uniform(-.1, .1), s * (.5 + r.uniform(0, .14))
            m.add(box((q * 1.25, q * .7, q), .16 * q), "soil", at=(x, .08, z), rot=tuple(r.uniform(-26, 26, 3)))
            if i % 2 == (s > 0):                              # the sward, folded over outward
                m.add(box((q * 1.5, .16, q * 1.2), .05), "turf", at=(x + .1, .2, z + s * .2), rot=(s * r.uniform(16, 34), r.uniform(-20, 20), 0))
    return m


def slab(name, seed):
    """its outline is broken, no two sides alike; the studs that the break went through are gone"""
    m, r = Set(name, reach=3, grow=1.2, least=0), np.random.default_rng(seed)
    n, W, D = 9, 4.5, 3.25
    ring = []
    for i in range(n):
        a = math.tau * (i + r.uniform(-.24, .24)) / n
        k = 1 / max(abs(math.cos(a)), abs(math.sin(a))) * r.uniform(.84, 1)
        ring.append(np.array((W * k * math.cos(a), D * k * math.sin(a))))
    flat = S.turn(90, 0, 0)

    def layer(k, y, thick, paint, part, shift=(0, 0)):
        pts = [tuple(q * k * r.uniform(.94, 1.04) + shift) for q in ring] if part == "TintRock" else [tuple(q) for q in ring]
        m.add(S.plate(pts, thick, .1, 1), "tint", at=(0, y - thick / 2, 0), rot=flat, part=part, up=(0, 0, -1), tone=paint)
    layer(1, 1.3, .75, ((206, 206, 210), (255, 255, 255)), "TintTop")
    layer(.93, .5, .9, ((150, 150, 158), (226, 226, 230)), "TintRock", (.12, -.1))
    layer(.76, -.35, .7, ((120, 120, 130), (196, 196, 204)), "TintRock", (-.25, .15))
    layer(.5, -1, .5, ((104, 104, 116), (176, 176, 186)), "TintRock", (.2, 0))
    inside = lambda x, z: all((b[0] - a[0]) * (-z - a[1]) - (b[1] - a[1]) * (x - a[0]) > 1.1 * np.linalg.norm(b - a) for a, b in zip(ring, ring[1:] + ring[:1]))  # noqa: E731
    for x in (-3, 0, 3):
        for z in (-1.55, 1.55):
            if inside(x, z):
                m.add(S.lathe([(0, 0), (1.05, 0), (1.05, .16), (.92, .26), (0, .26)], n=12, soft=40), "tint", at=(x, 1.28, z), part="TintTop")
    for i in range(5):                                        # chips that hang at the break
        a, q = r.uniform(0, math.tau), r.uniform(.4, .8)
        m.add(box((q * 1.3, q, q), .12 * q), "tint", at=(.86 * W * math.cos(a), r.uniform(-.9, .2), .86 * D * math.sin(a)), rot=tuple(r.uniform(-40, 40, 3)), part="TintRock", tone=((130, 130, 140), (206, 206, 214)))
    return m


for _k in (1, 2, 3):
    T.MODELS[f"LandSlab{_k}"] = lambda n=f"LandSlab{_k}", seed=30 + _k: slab(n, seed)


METAL = ((132, 62, 12), (206, 122, 22), (246, 178, 44), (255, 214, 88), (255, 244, 184))


def gate(name, key):
    m, rows = Set(name), []
    lamp = np.array((-.3, .85, .55)) / np.linalg.norm((-.3, .85, .55))          # the lens comes from +Z and from above

    def stone(size, at, more=0.0, rot=(0, 0, 0), bevel=.06):
        def of(v, n):                                         # polished: a bright upper edge, a deep foot, the sky in what looks up
            u = (v[:, 1] - at[1]) / size[1] + .5
            k = .34 + .42 * (n @ lamp) + .2 * u + more
            return np.array([glow(ramp(METAL, x)) for x in k])
        rows.append(block(size, at, S.turn(*rot), of, bevel))
    for sx in (-1, 1):                                        # the bands on the pillars: three steps and a row of studs
        stone((43, 5.4, 42), (69 * sx, 55.4, 0), -.05)
        stone((45.5, 3, 44.5), (69 * sx, 59.4, 0), .1)
        stone((41, 1.6, 40), (69 * sx, 61.6, 0), .02)
        for i in range(5):
            for sz in (-1, 1):
                stone((4.6, 2.8, 1.8), (69 * sx - 17 + 8.5 * i, 55.6, 21.4 * sz), .16)
    if key:
        stone((34.4, 25.4, 39.4), (0, 126, 0), -.08)          # the keystone: a step at its head and foot, a frame, a sunk field, a star on it
        stone((39, 5, 43.5), (0, 138, 0), .1)
        stone((30, 4.4, 41.4), (0, 114.2, 0), .02)
        for sz in (-1, 1):
            z = 20.4 * sz
            for sx in (-1, 1):
                stone((3.4, 19.5, 2.6), (14.6 * sx, 125.6, z), .12)
            stone((32.6, 2.8, 2.6), (0, 134, z), .16)
            stone((32.6, 2.8, 2.6), (0, 117.6, z), .02)
            for turned in (0, 45):
                stone((8.4, 8.4, 3), (0, 125.8, z), .2 if turned else .1, (0, 0, turned), .12)
            stone((4, 4, 4.6), (0, 125.8, z), .34, (0, 0, 45), .16)
        for sx in (-1, 1):                                    # and studs on its head
            for z in (-12, 0, 12):
                stone((8, 1.8, 8), (10 * sx, 141.2, z), .22, bevel=.2)
    return m.raw("GlowGold", rows)


T.MODELS["LandGold"] = lambda: gate("LandGold", True)
T.MODELS["LandGoldB"] = lambda: gate("LandGoldB", False)


def grass(name, seed, clumps):
    m, r, rows = Set(name), np.random.default_rng(seed), []
    for i in range(clumps):
        a, q = i * 2.4 + seed, 1.9 * math.sqrt((i + .2) / clumps)
        root = np.array((q * math.cos(a), -.1, q * math.sin(a)))
        for j in range(6):
            way = j * math.tau / 6 + r.uniform(-.4, .4)
            out, side = np.array((math.cos(way), 0, math.sin(way))), np.array((-math.sin(way), 0, math.cos(way)))
            tall, bow, w, n = r.uniform(1.3, 2.3), r.uniform(.35, 1.15), r.uniform(.085, .125), 6
            u = np.linspace(0, 1, n + 1)
            mid = root + out * (.1 + bow * u[:, None] ** 2.2) + np.array((0, 1, 0)) * (tall * (u - .2 * bow * u ** 3))[:, None]
            half = w * (1 - u ** 2.4) * (.75 + .5 * np.sin(math.pi * np.minimum(u * 1.4, 1)))
            half[-1] = 0
            v = np.concatenate([mid - side * half[:, None] + out * .05, mid, mid + side * half[:, None] + out * .05])  # folded along its rib
            tone = 118 + 122 * u ** 1.3
            c = np.concatenate([tone * .84, np.minimum(tone * 1.12, 255), tone * .94])[:, None] * np.ones(3)
            f = []
            for k in range(n):
                for b in (0, n + 1):
                    p0, p1, p2, p3 = b + k, b + k + 1, b + k + n + 2, b + k + n + 1
                    f += [(p0, p1, p2), (p0, p2, p3)]
            f = np.array(f)
            for turn in (1, -1):                              # both sides of a leaf
                g = f[:, ::turn]
                nor = np.zeros_like(v)
                for t in g:
                    nor[t] += np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])
                nor /= np.maximum(np.linalg.norm(nor, axis=1), 1e-9)[:, None]
                rows.append((v, g, c, nor))
    return m.raw("Tint", rows)


T.MODELS["LandGrass1"] = lambda: grass("LandGrass1", 1, 6)
T.MODELS["LandGrass2"] = lambda: grass("LandGrass2", 6, 5)

if __name__ == "__main__":
    T.run("Landing")
