"""The models of the First Light Wings' film, "The last night" (docs/SET_FILMS.md section 6, src/client/Cine/SetsDawn.luau) in the look of section 16
(tools/art/film_kit.py): a plain of long pearl, rose and lilac slabs with gold lips in six bands, two skies for the night and the dawn, and the sun, a round
disc out of cubes with straight rays, that lies in a slot of the plain. The towers on both sides are the section's own wall (RadiantWall), which the film
clones, and the morning's sky is the section's own too. How to build it: setkit.py.

He walks toward -Z. Everything wears the section's daylight colours: the film lays the night over them and takes it off band after band, so that the
dawn can run over the plain."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
F.section(16)
for name, c in (("Sun0", (255, 222, 118)), ("Sun1", (255, 206, 88)), ("Sun2", (255, 186, 68)), ("Sun3", (250, 158, 62)), ("Ray0", (255, 178, 60)), ("Ray1", (250, 132, 132)), ("Ray2", (170, 130, 226))):      # from its middle to its rim
    F.tone(name, c)

# ------------------------------------------------------------------------------------------------ the place

BANDS = (("A", -250, -190, 5), ("B", -190, -130, 5), ("C", -130, -65, 2.5), ("D", -65, 0, 1.25), ("E", 0, 65, 1.25), ("F", 65, 150, 2.5))   # from the far edge toward the lens; the cube
SLOT = (36.25, -68.75, -41.25)                                           # half its width, its back and its front: the sun lies in it and comes up out of it


@T.model
def DawnPlain():
    """the plain in six bands, each a mesh of its own: level where he walks, terraces with gold lips up to the towers, the slot of the sun"""
    m = F.Set("DawnPlain", studs=2.5, grow=1.4)
    for n, (key, a, b, s) in enumerate(BANDS):
        half = 150 if n < 2 else 110
        g = m.cubes(s, (-half, -15, a), (half, 20, b), "Band" + key)
        x, z = np.meshgrid(np.arange(-half / s, half / s) * s + s / 2, np.arange(a / s, b / s) * s + s / 2, indexing="ij")
        k = 1 if n > 1 else 2
        dice, edge = F.slabs(x, z, (7.5 * k, 15 * k), (22 * k, 44 * k), 30 + n)
        way = np.abs(x) + 6 * (dice[..., 0] - .5)
        high = np.zeros(x.shape)
        for i, (out, h) in enumerate(((22, 0), (38, 2.5), (54, 5), (72, 10), (90, 15))):
            high[way > out] = h
        rough = np.abs(x) > 10
        high[rough] += s * np.round(1.7 * dice[..., 0] - .85)[rough] if s < 5 else 0
        tones = np.array(("Pearl", "PearlL", "Lilac", "Pearl", "Rose", "PearlL", "Cloud", "LilacD"), object)
        tone = tones[np.minimum((dice[..., 1] * 8).astype(int), 7)]
        calm = np.abs(x) < 26                                               # where he walks: no dark slabs
        tone[calm & (tone == "LilacD")], tone[calm & (tone == "Lilac")] = "Pearl", "Rose"
        F.land(g, high, "Lilac")
        col = np.repeat(tone[:, None, :], g.n[1], 1)
        for q in np.unique(tone):
            g.put(str(q), g.solid & (col == q) & (g.Y > high[:, None, :] - 1.5 * max(s, 2.5)))
        level = np.digitize(way, (38, 54, 72, 90))
        lip = np.zeros(x.shape, bool)
        lip[:-1] |= level[:-1] != level[1:]
        lip[1:] |= level[:-1] != level[1:]
        band = (np.abs((z - a) % 30 - 15) < s) & (dice[..., 0] > .72) & (np.abs(x) > 14) & (s < 5) & ~edge            # a gold band across some of the slabs, as on the towers
        path = (np.abs(np.abs(x) - 9.4) < s / 2) & (z > SLOT[2])                                      # a gold line on both sides of his way
        g.put("Gold", g.top() & (lip | band | path)[:, None, :])
        w, back, front = SLOT
        rim = (np.abs(x) < w + 2.5) & (z > back - 2.5) & (z < front + 2.5)
        slot = (np.abs(x) < w) & (z > back) & (z < front)
        g.cut(rim[:, None, :] & (g.Y > 0))
        g.put("Gold", rim[:, None, :] & (g.Y > -s) & (g.Y < 0))
        g.cut(slot[:, None, :] & (g.Y > -10))
    return m


def dome(name, R, rows):
    """a sky seen from inside; rows = [(degrees over the horizon, colour)] from its foot to its head"""
    m = T.Set(name, loose=True, grow=1.0, least=0)
    n = 28
    for (a, c), (b, d) in zip(rows, rows[1:]):
        ring = [[(R * math.cos(math.radians(e)) * math.sin(math.tau * i / n), R * math.sin(math.radians(e)), R * math.cos(math.radians(e)) * math.cos(math.tau * i / n)) for i in range(n)] for e in (a, min(b, 89.5))]
        s = S.loft(ring, 90, (False, False))
        out = np.cross(s.v[s.f[0][1]] - s.v[s.f[0][0]], s.v[s.f[0][2]] - s.v[s.f[0][0]]) @ s.v[s.f[0][0]] > 0
        m.add(S.Solid(s.v, [q[::-1] for q in s.f] if out else s.f, 90), "glow", part="GlowSky", keep=True, tone=(c, d))
    return m


@T.model
def DawnNight():
    return dome("DawnNight", 486, [(-50, (40, 32, 96)), (-8, (120, 62, 128)), (1, (196, 92, 132)), (5, (142, 76, 160)), (12, (84, 60, 158)), (22, (52, 42, 128)), (38, (34, 28, 98)), (62, (24, 20, 78)), (90, (18, 16, 64))])


@T.model
def DawnStars():
    """the stars of the last night on their own dome, in two parts that twinkle by turns: most before him, a dense band of them across the sky, the large ones with four points"""
    m = T.Set("DawnStars", loose=True, grow=1.0, least=0)
    r = np.random.default_rng(16)

    def block(c, a, b, n, w, h):                                         # a plain block that looks at the middle
        q = [[c + a * x * w + b * y * h + n * z for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (-.4, .4)]
        s = S.loft(q, 10)
        return s if S._volume(s) > 0 else S.Solid(s.v, [k[::-1] for k in s.f], 10)
    for i in range(210):
        if i < 90:                                                       # the band: from low at the left up over the sun to the right
            u = r.uniform(-1, 1)
            az, el = 62 * u + r.normal(0, 4), 34 + 20 * u + r.normal(0, 6)
        else:
            az, el = r.uniform(-85, 85), 9 + 60 * r.uniform() ** 1.2
        if el < 7:
            continue
        az, el = math.radians(az), math.radians(el)
        n = np.array((math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)))
        a = np.cross(n, (0, 1.0, 0))
        a /= np.linalg.norm(a)
        b, big = np.cross(a, n), r.uniform() ** 5
        w = .8 + 1.5 * big
        part = "GlowStar%s" % "AB"[i % 2]
        m.add(block(n * 468, a, b, n, w, w), "glow", part=part)
        if big > .35:
            for q in ((w * 3.4, w * .34), (w * .34, w * 3.4)):
                m.add(block(n * 467, a, b, n, *q), "glow", part=part)
    return m


@T.model
def DawnRose():
    return dome("DawnRose", 478, [(-50, (84, 36, 110)), (-8, (214, 84, 128)), (2, (255, 158, 124)), (9, (248, 116, 138)), (20, (204, 80, 160)), (38, (116, 60, 170)), (62, (58, 42, 134)), (90, (34, 30, 100))])


def veins(m, s):
    """cracks in the face of the sleeping sun with the last light in them, a hair over its stones, so that nothing of it shows once the film takes them off. GlowVein1 = near
    where he will set his flame, GlowVein2, GlowVein3 further out"""
    c = 1.5
    g = m.cubes(c, (-81, -30, 0), (81, 81, 45), at=(0, 0, .35))
    x, y = g.X[:, :, 0], g.Y[:, :, 0]
    bx, by = (np.floor(x / s) + .5) * s, (np.floor(y / s) + .5) * s      # the stone each place lies on, as DawnSun builds them
    r = np.hypot(bx, by)
    face = np.interp(r, (0, 24, 48, 66, 77, 81), (39, 37.5, 31, 22, 12, 4))
    tile = F.K.hash3(np.floor(bx / 9).astype(int), np.floor(by / 6).astype(int), 0, 7)
    face = s * np.ceil((face - s * ((tile * 7 % 1 > .8) & (r > 9)) - s / 2) / s)
    rng = np.random.default_rng(5)
    one, two, which = np.full(x.shape, 1e9), np.full(x.shape, 1e9), np.zeros(x.shape, int)
    for i in range(34):
        a, q = rng.uniform(0, math.tau), 78 * math.sqrt(rng.uniform())
        d = np.hypot(x - q * math.sin(a), y - q * math.cos(a))
        two = np.where(d < one, one, np.minimum(two, d))
        which = np.where(d < one, i, which)
        one = np.minimum(one, d)
    line = np.zeros(x.shape, bool)
    line[:-1] |= which[:-1] != which[1:]
    line[:, :-1] |= which[:, :-1] != which[:, 1:]
    line &= (r < 74) & (F.K.noise(x / 13, y / 13, .5, 9) > .34)          # some of them break off
    far = np.hypot(x - 2, y + 8)
    for i, (lo, hi) in enumerate(((0, 30), (30, 52), (52, 200))):
        on = (line & (far >= lo) & (far < hi))[:, :, None] & (g.Z < face[:, :, None]) & (g.Z > face[:, :, None] - c)
        g.put("GlowVein%d" % (i + 1), on)
        g.heat(on, np.clip(1 - r / 105, .3, 1)[:, :, None])


@T.model
def DawnSun():
    """(its cracks: veins) radius 80, its middle at 0, its face to +Z, out of cubes: it swells toward its middle in steps, palest there; round it straight rays, long and
    short by turns, each out of blocks that grow narrow. The film makes it 0.42 as large: a cube is as large as those of the plain"""
    s = 3
    m = F.Set("DawnSun", grow=1.2)
    g = m.cubes(s, (-81, -81, -18), (81, 81, 39), "Disc")
    r = np.hypot(g.X, g.Y)
    face = np.interp(r, (0, 24, 48, 66, 77, 81), (39, 37.5, 31, 22, 12, 4))
    tile = F.K.hash3(np.floor(g.X / 9).astype(int), np.floor(g.Y / 6).astype(int), 0, 7)
    face -= s * ((tile * 7 % 1 > .8) & (r > 9))                           # some tiles lie a cube deeper; not where he sets the flame
    on = (r < 81) & (g.Z < face) & (g.Z > -np.interp(r, (50, 76, 81), (18, 9, 3)))
    ring = r + 24 * (tile - .5)         # tiles in the tones of the painted sun of the section's sky
    for i, far in enumerate((26, 50, 68, 200)):
        g.put("Sun%d" % i, on & (ring < far) & ~g.has("Sun0", "Sun1", "Sun2", "Sun3"))
    veins(m, s)
    q = m.cubes(s, (-141, -141, -6), (141, 141, 6), "Rays")
    for i in range(18):
        a = math.tau * i / 18
        if math.cos(a) < -.4:                                            # those would stand in the plain
            continue
        far, wide = ((54, 17), (30, 13))[i % 2]
        u, v = q.X * math.sin(a) + q.Y * math.cos(a), q.X * math.cos(a) - q.Y * math.sin(a)
        step = np.floor((u - 86) / 9)
        on = (u > 86) & (u < 86 + far) & (np.abs(v) < wide / 2 * (1 - .15 * step)) & (np.abs(q.Z) < 6 - step)
        for n, lo in enumerate((0, .4, .75)):                             # gold, then rose, then violet, as the painted sun has them
            q.put("Ray%d" % n, on & (u > 86 + lo * far))
    return m


for name, c in (("Crust0", (84, 54, 98)), ("Crust1", (66, 44, 88)), ("Crust2", (50, 36, 76)), ("CrustL", (110, 74, 114)), ("CrustD", (32, 20, 48))):
    F.tone(name, c)
SPOT = (.9, 3.7)                                                         # where he sets the flame


@T.model
def DawnCrust():
    """the skin of the sleeping sun where he stands before it: small stepped stones with cracks between them. x = 0 is the sun's middle, y = 0 the ground, its front
    looks to +z and ends at 0; it lies on the face like a scab, thin at its rim. GlowCrack1 .. GlowCrack7 = the cracks, from his hand outward"""
    m = F.Set("DawnCrust", loose=True, grow=1.15, reach=4)
    s = .32
    g = m.cubes(s, (-12.5, -1.3, -5 * s), (8, 12.5, s))
    x, y = g.X[:, :, 0], g.Y[:, :, 0]
    r = np.random.default_rng(16)
    one, two, which = np.full(x.shape, 99.0), np.full(x.shape, 99.0), np.zeros(x.shape, int)
    n, w = 0, 1.7
    for j in range(-1, 11):                                              # stones of every size, none like the other
        for i in range(-8, 7):
            cx, cy = (i + .5 * (j % 2) + r.uniform(-.46, .46)) * w, (j + .5 + r.uniform(-.46, .46)) * w * .9
            d = np.hypot(x - cx, y - cy) - r.uniform(0, .35)
            n += 1
            nearer = d < one
            two = np.where(nearer, one, np.minimum(two, d))
            which = np.where(nearer, n, which)
            one = np.where(nearer, d, one)
    gap = two - one                                                      # 0 = right between two stones
    dice, tone = K.hash3(which, 1, 0, 3), K.hash3(which, 2, 0, 5)
    far = np.hypot(x - SPOT[0], y - SPOT[1])
    out = np.hypot((x + 2) / 11, (y - 4) / 9.5)                          # over 1 = past its rim
    calm = far < 1.6
    high = -np.floor(dice * 2) + (gap > .8) * (K.hash3(which, 3, 0, 4) > .6)      # in cubes: every stone lies a little higher or lower, some climb in a step
    high = np.minimum(np.where(calm, 0, high), 1) * s - s * np.floor(np.clip((out - .72) / .28, 0, 1) * 3)
    crack = np.zeros(x.shape, bool)                                      # one cube wide and without a break: where the stone beside it is another one
    crack[:-1] |= which[:-1] != which[1:]
    crack[:, :-1] |= which[:, :-1] != which[:, 1:]
    crack &= out < .97
    top = np.where(crack, high.min() - 9, high)
    body = out < 1
    for i, key in enumerate(("Crust0", "Crust1", "Crust2")):
        on = body & ~crack & (np.floor(tone * 3) == i)
        g.put(key, on[:, :, None] & (g.Z < top[:, :, None]))
        g.put("CrustL", (on & (gap > .9) & (K.hash3(which, 4, 0, 9) > .35))[:, :, None] & (g.Z < top[:, :, None]) & (g.Z > top[:, :, None] - s))
    bed = -2 * s
    g.put("CrustD", (body & crack)[:, :, None] & (g.Z < bed))
    ring = np.clip(np.floor((far + 1.6 * (K.noise(x / 2.2, y / 2.2, .5, 8) - .5)) / 1.75), 0, 6).astype(int)
    for i in range(7):
        on = (crack & body & (ring == i))[:, :, None] & (g.Z < bed + s) & (g.Z > bed)
        g.put("GlowCrack%d" % (i + 1), on)
        g.heat(on, np.where(K.hash3(np.floor(x / .9).astype(int), np.floor(y / .9).astype(int), 0, 2) > .4, 1, .75)[:, :, None])
    return m


if __name__ == "__main__":
    T.run("Dawn")
