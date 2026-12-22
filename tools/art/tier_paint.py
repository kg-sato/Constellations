"""The light, fire, water and sky of the 13 pet-tier worlds (docs/FILM_PLAN.md, the tier table), painted with numpy at
twice their size and scaled down. Loops are seamless: a strip repeats every half picture, a flipbook ends where it began.
    python tools/art/tier_paint.py <out folder> [name ...]
tools/art/tier_props.py renders the solid things and tools/art/tier_pack.py packs both into the textures the game loads."""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

TAU = 2 * math.pi
OUT = None


# ---------------------------------------------------------------------------------------------------------------- tools
class Perlin:
    """gradient noise that repeats every `per` cells in x and y; fbm adds octaves that repeat with it"""

    def __init__(self, seed):
        self.rs = np.random.default_rng(seed)
        self.tab = {}

    def grad(self, px, py, o):
        k = (px, py, o)
        if k not in self.tab:
            a = np.random.default_rng([px, py, o, int(self.seed0())]).random((py, px)) * TAU
            self.tab[k] = (np.cos(a).astype(np.float32), np.sin(a).astype(np.float32))
        return self.tab[k]

    def seed0(self):
        if not hasattr(self, "_s"):
            self._s = self.rs.integers(1 << 30)
        return self._s

    def at(self, X, Y, px, py, o=0):
        gx, gy = self.grad(px, py, o)
        x0, y0 = np.floor(X), np.floor(Y)
        fx, fy = (X - x0).astype(np.float32), (Y - y0).astype(np.float32)
        x0, y0 = x0.astype(np.int64) % px, y0.astype(np.int64) % py
        x1, y1 = (x0 + 1) % px, (y0 + 1) % py
        u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
        d = lambda ix, iy, dx, dy: gx[iy, ix] * dx + gy[iy, ix] * dy
        a = d(x0, y0, fx, fy) * (1 - u) + d(x1, y0, fx - 1, fy) * u
        b = d(x0, y1, fx, fy - 1) * (1 - u) + d(x1, y1, fx - 1, fy - 1) * u
        return (a * (1 - v) + b * v) * 1.5

    def fbm(self, X, Y, px, py, octaves=5, gain=.5, ridge=False):
        """X in 0..px, Y in 0..py; about -1..1 (ridge: 0..1, bright creases)"""
        tot, amp, norm = 0, 1.0, 0
        for o in range(octaves):
            n = self.at(X * 2 ** o, Y * 2 ** o, px * 2 ** o, py * 2 ** o, o)
            tot = tot + amp * ((1 - np.abs(n)) ** 2 if ridge else n)
            norm += amp
            amp *= gain
        return tot / norm


def grid(w, h=None):
    h = h or w
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return (x + .5) / w, (y + .5) / h


def disc(n):
    u, v = grid(n)
    u, v = u * 2 - 1, v * 2 - 1
    return u, v, np.hypot(u, v), np.arctan2(v, u)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(t, stops):
    """colour stops ((t, (r, g, b[, a])) ...) -> float rgba 0..1"""
    ts = [s[0] for s in stops]
    cs = np.array([list(s[1]) + ([255] if len(s[1]) == 3 else []) for s in stops], np.float32) / 255
    return np.stack([np.interp(t, ts, cs[:, i]) for i in range(4)], -1).astype(np.float32)


def rgb(c):
    return np.array(c, np.float32) / 255


def flat(shape, c, a):
    out = np.empty(shape + (4,), np.float32)
    out[..., :3] = rgb(c)
    out[..., 3] = a
    return out


def over(dst, src):
    """src over dst, both straight alpha"""
    sa, da = src[..., 3:], dst[..., 3:]
    a = sa + da * (1 - sa)
    c = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(a, 1e-5)
    return np.concatenate([c, a], -1)


def light(dst, col, amt):
    """adds light: pushes the colour toward col and raises the coverage (a normal-blended picture cannot add)"""
    amt = np.clip(amt, 0, 1)[..., None]
    return over(dst, np.concatenate([np.broadcast_to(rgb(col), dst.shape[:-1] + (3,)), amt], -1).astype(np.float32))


def bleed(a):
    """gives the empty pixels the colour of the nearest painted one, so small sizes get no dark fringe"""
    m = a[..., 3] > .02
    if m.all() or not m.any():
        return a
    idx = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True)
    a = a.copy()
    a[..., :3] = a[idx[0], idx[1], :3]
    return a


def down(a, k=2):
    """box filter in premultiplied alpha"""
    h, w = a.shape[0] // k, a.shape[1] // k
    p = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1).reshape(h, k, w, k, 4).mean((1, 3))
    return np.concatenate([p[..., :3] / np.maximum(p[..., 3:], 1e-5), p[..., 3:]], -1)


def save(name, a, k=2):
    if k > 1:
        a = down(a, k)
    a = bleed(np.clip(a, 0, 1))
    Image.fromarray((a * 255 + .5).astype(np.uint8), "RGBA").save(OUT / f"{name}.png")
    print("wrote", name, a.shape[1], a.shape[0], flush=True)


def blur(a, r):
    return ndi.gaussian_filter(a, r)


def lines_mask(size, segs, k=1):
    """anti-aliased polylines [(points, width, alpha)] on a black picture, 0..1"""
    im = Image.new("L", size, 0)
    d = ImageDraw.Draw(im)
    for pts, w, al in segs:
        d.line([tuple(p) for p in pts], fill=int(255 * al), width=max(1, int(round(w * k))), joint="curve")
    return np.asarray(im, np.float32) / 255


# ---------------------------------------------------------------------------------------------------------------- skies
def sky_cell(top, mid, low, seed, cloud=None, amt=.5, scale=(3, 5), glow=None, dark=0, stars=0):
    """a small soft painted sky, 256 px: three colours, lit cloud banks, one light"""
    n = 512
    x, y = grid(n)
    a = ramp(y, [(0, top), (.55, mid), (1, low)])
    P = Perlin(seed)
    if cloud:
        w = P.fbm(x * 3, y * 3, 3, 3, 4) * .22
        d = P.fbm((x + w) * scale[0], (y + w * .6) * scale[1], scale[0], scale[1], 5)
        lit = P.fbm((x + w) * scale[0], (y + w * .6 + .035) * scale[1], scale[0], scale[1], 5)
        body = ss(-.12, .42, d)
        edge = np.clip((d - lit) * 5 + .45, 0, 1)
        col = rgb(cloud[1]) * (1 - edge[..., None]) + rgb(cloud[0]) * edge[..., None]
        a = over(a, np.concatenate([col, (body * amt)[..., None]], -1).astype(np.float32))
    if glow:
        (gx, gy, gr, gc, ga) = glow
        r = np.hypot(x - gx, y - gy) / gr
        a = light(a, gc, ga * np.exp(-(r ** 2) * 1.6))
    if stars:
        rs = np.random.default_rng(seed)
        m = np.zeros((n, n), np.float32)
        for _ in range(stars):
            m[rs.integers(n), rs.integers(n)] = rs.uniform(.4, 1)
        a = light(a, (255, 255, 255), np.clip(blur(m, .9) * 9, 0, 1) * (1 - y * .6))
    if dark:
        r = np.hypot(x - .5, y - .5)
        a[..., :3] *= (1 - dark * ss(.30, .78, r))[..., None]
    a[..., 3] = 1
    return a


SKIES = {  # one 256 px cell per tier, soft on purpose: everything sharp is a layer on top of it
    "sky_common": dict(top=(104, 138, 192), mid=(162, 194, 230), low=(255, 240, 220), seed=1, cloud=((255, 250, 240), (120, 146, 192)), amt=.5, scale=(2, 6), glow=(.74, .66, .42, (255, 236, 206), .55)),
    "sky_uncommon": dict(top=(14, 96, 62), mid=(58, 172, 74), low=(190, 240, 112), seed=2, cloud=((150, 226, 112), (18, 104, 60)), amt=.55, scale=(4, 5), glow=(.62, .30, .5, (240, 255, 160), .8)),
    "sky_rare": dict(top=(20, 58, 140), mid=(44, 118, 214), low=(120, 198, 250), seed=3, cloud=((120, 178, 240), (22, 56, 132)), amt=.75, scale=(2, 5), glow=(.5, .62, .5, (190, 236, 255), .55)),
    "sky_epic": dict(top=(16, 4, 40), mid=(48, 16, 100), low=(104, 46, 176), seed=4, cloud=((124, 66, 196), (14, 4, 36)), amt=.85, scale=(2, 6), dark=.35),
    "sky_legendary": dict(top=(204, 96, 2), mid=(250, 164, 18), low=(255, 218, 104), seed=5, cloud=((255, 236, 150), (212, 104, 8)), amt=.6, scale=(2, 5), glow=(.5, .42, .42, (255, 240, 150), .62)),
    "sky_mythic": dict(top=(32, 2, 22), mid=(112, 10, 52), low=(214, 40, 60), seed=6, cloud=((226, 52, 84), (30, 2, 22)), amt=.8, scale=(2, 6), dark=.25),
    "sky_sacred": dict(top=(196, 158, 96), mid=(244, 222, 168), low=(255, 250, 230), seed=7, cloud=((255, 255, 250), (206, 168, 108)), amt=.6, scale=(2, 4), glow=(.5, .36, .5, (255, 255, 244), .95)),
    "sky_divine": dict(top=(70, 8, 8), mid=(168, 42, 8), low=(250, 150, 36), seed=8, cloud=((232, 110, 30), (84, 12, 6)), amt=.8, scale=(2, 7), glow=(.5, .9, .7, (255, 236, 140), .8)),
    "sky_celestial": dict(top=(3, 3, 24), mid=(14, 14, 74), low=(58, 48, 164), seed=9, cloud=((52, 46, 150), (4, 4, 34)), amt=.45, scale=(2, 6), stars=150),
    "sky_eternal": dict(top=(34, 0, 10), mid=(120, 8, 30), low=(196, 40, 48), seed=10, cloud=((214, 62, 62), (30, 0, 8)), amt=.5, scale=(2, 3), glow=(.5, .5, .55, (255, 150, 96), .55), dark=.4),
    "sky_cosmic": dict(top=(10, 4, 34), mid=(70, 14, 116), low=(22, 40, 130), seed=11, cloud=((226, 60, 224), (14, 6, 48)), amt=.7, scale=(3, 3), stars=240, dark=.3),
    "sky_supreme": dict(top=(236, 226, 255), mid=(255, 246, 255), low=(214, 236, 255), seed=12, cloud=((255, 255, 255), (206, 198, 244)), amt=.55, scale=(3, 3)),
    "sky_secret": dict(top=(2, 5, 10), mid=(3, 22, 28), low=(0, 58, 60), seed=13, cloud=((10, 92, 92), (1, 6, 12)), amt=.75, scale=(2, 4), dark=.45),
}
MORE = {  # Common's own, in a sheet it loads anyway: UI/PopScene multiplies sky_common with a reward's colour, so that one stays pale
    "sky_breeze": dict(top=(58, 132, 226), mid=(118, 190, 248), low=(226, 244, 255), seed=1, cloud=((255, 255, 255), (108, 166, 232)), amt=.55, scale=(2, 6), glow=(.74, .66, .42, (255, 246, 216), .5)),
}


def skies():
    for name, kw in {**SKIES, **MORE}.items():
        a = sky_cell(**kw)
        if name == "sky_supreme":  # mother of pearl: soft bands of every colour over white
            x, y = grid(512)
            P = Perlin(77)
            h = (x * .7 + y * .9 + .35 * P.fbm(x * 2, y * 2, 2, 2, 3)) % 1
            hue = np.stack([.5 + .5 * np.cos(TAU * (h + p)) for p in (0, .33, .67)], -1)
            a[..., :3] = a[..., :3] * (.62 + .38 * (hue * .55 + .45))
        if name == "sky_uncommon":  # sunlight through a roof of leaves: round spots of it, out of focus
            x, y = grid(512)
            rs = np.random.default_rng(9)
            for _ in range(46):
                cx, cy, k = rs.random(), rs.random() ** 1.3 * .8, rs.uniform(.022, .075)
                d = np.hypot(x - cx, y - cy) / k
                spot = ss(1.05, .86, d) * (.45 + .55 * ss(.4, 1, d)) * rs.uniform(.16, .50)
                a[..., :3] += (np.array([.96, 1, .62]) - a[..., :3]) * spot[..., None]
        save(name, a)


# ---------------------------------------------------------------------------------------------------------------- fire
FIRE = {"mythic": [(0, (96, 0, 40, 0)), (.10, (150, 6, 60, 150)), (.26, (232, 24, 96, 245)), (.46, (255, 86, 60, 255)), (.68, (255, 186, 74, 255)), (.88, (255, 246, 196, 255)), (1, (255, 255, 246, 255))],
        "divine": [(0, (150, 20, 0, 0)), (.10, (206, 40, 0, 150)), (.26, (255, 92, 6, 245)), (.46, (255, 154, 22, 255)), (.68, (255, 214, 72, 255)), (.88, (255, 250, 190, 255)), (1, (255, 255, 246, 255))]}


def flame_field(U, V, t, P, px, reach, py=4, seed=0):
    """how hot a point is: U along the fire's foot (0..px, repeats), V away from it (0 foot, 1 tip), t 0..1 one loop"""
    rise = t * py
    warp = P.fbm(U * 1.0, V * 1.6 - rise * .5, px, py // 2, 3) * .55
    big = P.at(U + warp * .7, V * 1.5 - rise, px, py, 1)
    mid = P.at(U * 2 + warp, V * 3.0 - rise * 2, px * 2, py * 2, 2)
    fine = P.at(U * 4 + warp * 2, V * 6.0 - rise * 2, px * 4, py * 4 // 2 * 2, 3)
    lick = .60 * big + .42 * mid + .18 * fine
    return 1.0 - V / reach * (1.18 - .95 * lick) + .34 * lick * ss(0, .5, V)


def flamering():
    """a quarter of a ring of fire, sixteen frames: four of them, turned, close the ring (Mythic's eclipse)"""
    n, F = 512, 16
    sheet = np.zeros((n * 2, n * 2, 4), np.float32)
    P = Perlin(21)
    x, y = grid(n)
    r, th = np.hypot(x, y), np.arctan2(y, x)  # the ring's centre is the cell's top left corner
    R0 = .60
    for f in range(F):
        U = th / (math.pi / 2) * 4
        V = (r - R0) / (1 - R0)
        swirl = V * .55
        q = flame_field((U + swirl) % 4, np.clip(V, 0, 2), f / F, P, 4, .86)
        q = np.where(V < 0, 1.0, q - .9 * ss(.58, 1.0, V))  # a tongue thins out before the picture's edge: cut off, its tip hung in the air
        a = ramp(np.clip(q, 0, 1), FIRE["mythic"])
        a[..., 3] *= ss(-.10, .02, V) * ss(1.0, .90, V)
        c = down(a, 2)
        i, j = f % 4, f // 4
        sheet[j * n // 2:(j + 1) * n // 2, i * n // 2:(i + 1) * n // 2] = c
    save("flamering", sheet, 1)


def corona():
    """the eclipse: a black disc, the hot thread of light on its edge, long uneven streamers behind the fire"""
    n = 1024
    u, v, r, th = disc(n)
    P = Perlin(22)
    ray = P.fbm((th / TAU % 1) * 12, r * 1.5, 12, 4, 4)
    ray2 = P.fbm((th / TAU % 1) * 40, r * .8, 40, 4, 3)
    R = .56
    d = r - R
    glow = np.exp(-np.clip(d, 0, 1) / (.12 + .10 * ray)) * (.80 + .35 * ray2)
    a = ramp(np.clip(glow, 0, 1), [(0, (170, 6, 70, 0)), (.25, (226, 24, 92, 120)), (.6, (255, 96, 110, 230)), (1, (255, 220, 190, 255))])
    a[..., 3] *= ss(1, .80, r)
    skin = P.fbm(u * 3 + 4, v * 3 + 4, 8, 8, 5)
    disk = ramp(np.clip(.5 + .5 * skin - .2, 0, 1), [(0, (4, 0, 6)), (1, (36, 4, 26))])
    disk[..., :3] += (ss(.80, 1.0, r / R) * .20)[..., None] * rgb((255, 60, 110))
    disk[..., 3] = ss(R + .004, R - .004, r)
    a = over(a, disk)
    rim = np.exp(-((r - R) / .011) ** 2) * (.62 + .38 * np.clip(P.fbm((th / TAU % 1) * 6, r * 0, 6, 1, 3) * 1.6 + .5, 0, 1))
    a = light(a, (255, 246, 226), rim)
    ring = np.exp(-((r - R) / .034) ** 2)
    a = light(a, (255, 120, 120), ring * .55 * (r > R))
    save("corona", a)


def firewheel():
    """flames thrown back off a turning wheel: a hollow ring the game spins with it"""
    n = 1024
    u, v, r, th = disc(n)
    P = Perlin(23)
    R0 = .70
    V = (r - R0) / (1 - R0)
    U = (th / TAU % 1) * 14
    swept = (U - np.clip(V, 0, 1) ** .8 * 2.1) % 14  # the wheel turns clockwise, so the tongues lean against it
    n1 = P.at(swept, V * .6, 14, 4, 1)
    n2 = P.at(swept * 2 + 3, V * 1.1, 28, 4, 2)
    n3 = P.at(swept * 4, V * 1.6, 56, 8, 3)
    q = 1.05 - V * (1.45 - 1.25 * n1 - .7 * n2) + .22 * n3 * ss(0, .4, V)
    a = ramp(np.clip(q, 0, 1), FIRE["divine"])
    a[..., 3] *= ss(1, .90, r) * ss(-.16, .06, V)
    save("firewheel", a)


def fireroad():
    """the burning road under the chariot: a strip of flames blown back, repeating every half picture"""
    w, h = 2048, 512
    x, y = grid(w, h)
    P = Perlin(24)
    V = np.clip((.96 - y) / .96, 0, 1)
    U = ((x * 2 % 1) * 5 + V ** 1.2 * 1.9) % 5
    n1, n2, n3 = P.at(U, V * .7, 5, 4, 1), P.at(U * 2 + 1, V * 1.4, 10, 4, 2), P.at(U * 4, V * 2.4, 20, 8, 3)
    q = .86 - V * (1.62 - 1.05 * n1 - .62 * n2) + .20 * n3
    a = ramp(np.clip(q, 0, 1), FIRE["divine"])
    a[..., 3] *= ss(0, .10, y)
    save("fireroad", a)


def comet():
    """a leaping flare: a hot head with a ragged tail behind it (it flies to the right)"""
    w, h = 1024, 384
    x, y = grid(w, h)
    P = Perlin(25)
    hx, hy = .86, .5
    dx, dy = (hx - x) * w / h, y - hy
    along = np.clip(dx / (hx * w / h), 0, 1)
    wav = P.at(along * 5, y * 0 + .5, 8, 4, 1) * .10 * along
    wide = .20 * (1 - along) ** .75 * ss(-.12, .12, dx) + .004
    n1 = P.fbm(along * 7, (dy - wav) * 9 + 8, 16, 16, 4)
    q = 1 - np.abs(dy - wav) / wide * (.62 - .40 * n1) - along * .55 + .25 * n1
    q = np.where(dx > 0, q, 0)
    head = np.hypot(dx, dy * 1.05)
    q = np.maximum(q, 1.35 - head / .15)
    a = ramp(np.clip(q, 0, 1), FIRE["divine"])
    glow = np.exp(-(head / .22) ** 2) * .55
    g = flat(a.shape[:2], (255, 150, 30), glow)
    a = over(g, a)
    a[..., 3] *= ss(0, .06, x) * ss(1, .97, x) * ss(0, .08, y) * ss(1, .92, y)
    save("comet", a)


def sunface():
    """the sun: a boiling disc with a soft flare round it (Divine's small sun and its dawn)"""
    n = 768
    u, v, r, th = disc(n)
    P = Perlin(26)
    R = .50
    z = np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1))
    su, sv = np.arcsin(np.clip(u / R / np.maximum(np.sqrt(1 - np.clip(v / R, -1, 1) ** 2), 1e-3), -1, 1)), np.arcsin(np.clip(v / R, -1, 1))
    cell = P.fbm(su * 3 + 8, sv * 3 + 8, 16, 16, 5, ridge=True)
    body = ramp(np.clip(.30 + .75 * cell * (.55 + .45 * z), 0, 1), [(0, (236, 74, 4)), (.45, (255, 140, 16)), (.75, (255, 212, 74)), (1, (255, 252, 206))])
    body[..., 3] = ss(R + .006, R - .006, r)
    fl = P.fbm((th / TAU % 1) * 16, r * 2.4, 16, 8, 4)
    g = np.exp(-np.clip(r - R, 0, 1) / (.10 + .09 * fl)) * ss(1, .78, r)
    a = ramp(np.clip(g, 0, 1), [(0, (255, 90, 0, 0)), (.3, (255, 124, 10, 110)), (.7, (255, 190, 60, 215)), (1, (255, 244, 180, 255))])
    a = over(a, body)
    a = light(a, (255, 250, 214), np.exp(-((r - R) / .02) ** 2) * .8)
    save("sun", a)


# ---------------------------------------------------------------------------------------------------------------- storm
def funnel():
    """a cyclone, eight frames of a third of a turn; its swirl repeats three times round, so the loop never jumps"""
    W, H, F = 512, 1024, 8
    x, y = grid(W, H)
    P = Perlin(31)
    sheet = np.zeros((H, W * 2, 4), np.float32)
    yy = np.clip((y - .03) / .95, 0, 1)
    R = .050 + .42 * (1 - yy) ** 1.9 + .012 * np.sin(yy * 15)
    s = (x - .5 - .05 * np.sin(yy * 5.2) * yy) / R
    for f in range(F):
        ph = f / F
        a = np.zeros(x.shape + (4,), np.float32)
        for back in (True, False):
            ang = np.arcsin(np.clip(s, -1, 1))
            if back:
                ang = math.pi - ang
            a3 = (ang / TAU * 3 - ph) % 1  # one third of a turn, 0..1
            wind = yy ** .8 * 6 - a3 + 8  # counts up across the streaks, which wind down the funnel
            wob = .18 * P.at(a3 * 2, yy * 7, 2, 16, 5)
            big = P.at(a3 * 2, (wind + wob) * 3, 2, 3, 1)
            mid = P.at(a3 * 2, (wind + wob) * 8, 2, 8, 2)
            fine = P.at(a3 * 4, (wind + wob) * 21, 4, 21, 3)
            lump = P.fbm(a3 * 3, yy * 10, 3, 16, 3)
            d = .55 * big + .42 * mid + .30 * fine + .45 * lump
            edge = np.sqrt(np.clip(1 - s ** 2, 0, 1))
            lit = np.clip(.40 + .52 * d + .26 * (.35 - s) * edge - .10 * (1 - edge), 0, 1)
            if back:
                col = ramp(lit, [(0, (12, 2, 32)), (.5, (52, 18, 104)), (1, (120, 66, 196))])
                al = ss(-.55, .25, d) * .85
            else:
                col = ramp(np.clip(lit * 1.12 + .06, 0, 1), [(0, (40, 12, 88)), (.26, (104, 54, 184)), (.50, (170, 118, 240)), (.74, (222, 190, 255)), (1, (255, 250, 255))])
                al = ss(-.62, -.05, d) * .97
            frag = P.fbm(a3 * 4, yy * 14, 4, 16, 4)
            col[..., 3] = al * ss(1.02, .86 + .10 * frag, np.abs(s))
            a = over(a, col)
        n3 = P.fbm((x * 2 - ph * 1) * 2 % 2, yy * 9, 2, 16, 4)  # cloud torn off its edge
        rim = np.exp(-((np.abs(s) - 1.02) / .13) ** 2) * ss(.0, .5, n3 + .12) * (1 - yy) ** .6
        a = over(flat(x.shape, (122, 74, 196), np.clip(rim * .8, 0, 1)), a)
        dust = np.exp(-(((x - .5 - .05 * np.sin(5.2)) / .16) ** 2 + ((y - .955) / .035) ** 2)) * (.55 + .8 * P.fbm((x * 4 - ph * 2) % 4, y * 12, 4, 16, 4))
        a = over(a, flat(x.shape, (196, 156, 246), np.clip(dust, 0, .9)))
        a[..., 3] *= ss(0, .05, y) * ss(1, .985, y) * ss(0, .03, x) * ss(1, .97, x)
        i, j = f % 4, f // 4
        c = down(a, 2)
        sheet[j * H // 2:(j + 1) * H // 2, i * W // 2:(i + 1) * W // 2] = c
    save("funnel", sheet, 1)


def bolt_paths(rs, x0, y0, x1, y1, rough, w, al=1.0, depth=0):
    """a forked bolt: midpoint shifts, thinner branches that leave downward"""
    pts = [(x0, y0), (x1, y1)]
    d = math.hypot(x1 - x0, y1 - y0) * rough
    while d > 2.5:
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            nx, ny = -(b[1] - a[1]), b[0] - a[0]
            L = math.hypot(nx, ny) or 1
            k = rs.normal(0, .5) * d
            out += [(mx + nx / L * k, my + ny / L * k), b]
        pts, d = out, d * .52
    segs = [(pts, w, al)]
    if depth < 2:
        for _ in range(3 - depth):
            i = int(len(pts) * rs.uniform(.15, .75))
            px, py = pts[i]
            ln = math.hypot(x1 - x0, y1 - y0) * rs.uniform(.22, .42)
            a = math.atan2(y1 - y0, x1 - x0) + rs.choice([-1, 1]) * rs.uniform(.35, .85)
            segs += bolt_paths(rs, px, py, px + ln * math.cos(a), py + ln * math.sin(a), rough * 1.1, w * .5, al * .8, depth + 1)
    return segs


def bolts():
    W, H = 512, 1024
    for k in range(4):
        rs = np.random.default_rng(60 + k)
        segs = bolt_paths(rs, W * rs.uniform(.35, .65), 24, W * rs.uniform(.3, .7), H - 30, .20, 9)
        core = lines_mask((W, H), segs)
        core = np.clip(blur(core, 1.0) * 1.35, 0, 1)
        g1, g2 = blur(core, 9), blur(core, 34)
        a = flat((H, W), (150, 80, 255), np.clip(g2 * 3.0, 0, .55))
        a = over(a, flat((H, W), (206, 150, 255), np.clip(g1 * 2.4, 0, .95)))
        a = over(a, flat((H, W), (255, 250, 255), core))
        x, y = grid(W, H)
        a[..., 3] *= ss(0, .06, x) * ss(1, .94, x) * ss(0, .015, y) * ss(1, .985, y)
        save(f"bolt{k}", a)


# ---------------------------------------------------------------------------------------------------------------- water, light, dust
def rain():
    """slanting rain that repeats in both directions"""
    n = 1024
    m = np.zeros((n, n), np.float32)
    rs = np.random.default_rng(41)
    im = Image.new("L", (n * 3, n * 3), 0)
    d = ImageDraw.Draw(im)
    for _ in range(120):
        x, y, L, w, al = rs.uniform(0, n), rs.uniform(0, n), rs.uniform(70, 190), rs.choice([3, 4, 6]), rs.uniform(.35, 1)
        for ox in (0, n, 2 * n):
            for oy in (0, n, 2 * n):
                for q in range(6):  # a drop is thin at its tail and bright at its head
                    a, b = q / 6, (q + 1) / 6
                    d.line([(x + ox - .34 * L * a, y + oy + L * a), (x + ox - .34 * L * b, y + oy + L * b)], fill=int(255 * al * ((q + 1) / 6) ** 1.4), width=int(w))
    m = np.asarray(im, np.float32)[n:2 * n, n:2 * n] / 255
    m = blur(m, .8)
    save("rain", flat((n, n), (226, 244, 255), np.clip(m * 1.05, 0, 1)))


def ripple():
    """one ring on the water, seen at a slant"""
    w, h = 1024, 384
    x, y = grid(w, h)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    a = np.exp(-((r - .82) / .055) ** 2) * (.55 + .45 * ss(-.2, .9, (y * 2 - 1))) + .45 * np.exp(-((r - .55) / .05) ** 2) + .18 * np.exp(-((r - .32) / .05) ** 2)
    save("ripple", flat((h, w), (232, 248, 255), np.clip(a, 0, 1) * ss(1, .96, r)))


def rays():
    """sunlight: uneven soft rays with a hot heart"""
    n = 1536
    u, v, r, th = disc(n)
    rs = np.random.default_rng(51)
    k = np.zeros_like(r)
    edges = np.sort((np.arange(18) + rs.uniform(-.28, .28, 18)) / 18 * TAU - math.pi)
    for i, a in enumerate(edges):
        d = np.angle(np.exp(1j * (th - a)))
        w = rs.uniform(.045, .115)
        k += np.exp(-(np.abs(d) / w) ** 3) * rs.uniform(.55, 1)
    P = Perlin(52)
    k *= .82 + .3 * P.fbm((th / TAU % 1) * 24, r * 2, 24, 4, 3)
    al = np.clip(k, 0, 1) * ss(.0, .22, r) * (1 - ss(.28, 1.0, r)) ** 1.1 * .95
    al = np.maximum(al, np.exp(-(r / .20) ** 2) * .85)
    save("rays", flat((n, n), (255, 246, 206), np.clip(al, 0, 1)), 2)


def specks():
    """small lights: a four-point glint, a round mote with a rim, an ember, a soft glow"""
    n = 256
    u, v, r, th = disc(n)
    ast = np.abs(u) ** .56 + np.abs(v) ** .56
    g = np.clip(1 - ast, 0, 1) ** .9 * 1.6 + np.exp(-(r / .13) ** 2) + .35 * np.exp(-(r / .32) ** 2)
    save("glint", flat((n, n), (255, 255, 255), np.clip(g, 0, 1) * ss(1, .9, r)))
    m = ss(.62, .56, r) * (.38 + .5 * ss(.2, .58, r)) + .35 * np.exp(-((r - .58) / .10) ** 2) * (r > .56)
    save("mote", flat((n, n), (255, 255, 255), np.clip(m, 0, 1)))
    chip = np.max([u * math.cos(a) + v * math.sin(a) - d for a, d in ((.4, .34), (1.5, .27), (2.7, .40), (4.0, .28), (5.2, .42))], 0)  # a burning chip with five edges in its own glow
    e = ramp(np.clip(1 - r / .62, 0, 1), [(0, (255, 96, 10)), (.45, (255, 186, 56)), (1, (255, 255, 226))])
    e[..., 3] = ss(.02, -.05, chip)
    save("ember", over(flat((n, n), (255, 128, 30), .62 * np.exp(-(r / .46) ** 2) * ss(1, .8, r)), e))
    save("glow", flat((n, n), (255, 255, 255), np.clip(np.exp(-(r / .42) ** 2) - .004, 0, 1) * ss(1, .85, r)))


def gust():
    """a gust of wind drawn as two curling strokes"""
    w, h = 1024, 384
    def stroke(y0, x0, x1, curl, r, w0):
        pts = [(x0 + (x1 - x0) * t, y0 + 16 * math.sin(t * 3.0)) for t in np.linspace(0, 1, 60)]
        ex, ey = pts[-1]
        for t in np.linspace(0, 1, 60)[1:]:
            a = -math.pi / 2 * (-curl) + curl * 0
            ang = (math.pi / 2 if curl < 0 else -math.pi / 2) + (1 if curl > 0 else -1) * t * 5.0
            rr = r * (1 - .62 * t)
            pts.append((ex + rr * math.cos(ang), ey + (r if curl > 0 else -r) + rr * math.sin(ang)))
        out = []
        for i in range(len(pts) - 1):
            t = i / (len(pts) - 2)
            out.append((pts[i:i + 2], w0 * (math.sin(math.pi * min(1, t * 1.02 + .02)) ** .55) + 1, 1))
        return out
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for segs in (stroke(196, 60, 760, -1, 74, 17), stroke(250, 200, 900, 1, 46, 13), stroke(292, 90, 560, 1, 26, 9)):
        for pts, wd, al in segs:
            d.line([tuple(p) for p in pts], fill=255, width=int(wd))
            for px, py in pts:
                d.ellipse([px - wd / 2, py - wd / 2, px + wd / 2, py + wd / 2], fill=255)
    m = blur(np.asarray(im, np.float32) / 255, 1.2)
    x, y = grid(w, h)
    save("gust", flat((h, w), (255, 255, 255), m * (.25 + .75 * ss(.0, .55, x))))


def sand():
    """a column of sand grains; the game runs it upward. It repeats every half picture"""
    W, H = 384, 2048
    rs = np.random.default_rng(71)
    im = np.zeros((H, W, 4), np.float32)
    x, y = grid(W, H)
    c = (x - .5) * 2
    P = Perlin(72)
    Y = (y * 2 % 1)
    body = np.exp(-(c / (.30 + .10 * P.at(Y * 4, x * 0, 4, 1, 1))) ** 2) * (.55 + .35 * P.fbm(x * 6, Y * 8, 6, 8, 4))
    im = flat((H, W), (255, 176, 92), np.clip(body, 0, 1) * .75)
    g = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(g)
    for _ in range(900):
        gx = np.clip(rs.normal(.5, .17), .04, .96) * W
        gy, s = rs.uniform(0, H / 2), rs.choice([2, 3, 4, 5, 7], p=[.3, .3, .2, .13, .07])
        L = s * rs.uniform(1.4, 3.2)
        for oy in (-H // 2, 0, H // 2, H):
            d.ellipse([gx - s, gy + oy - L, gx + s, gy + oy + L], fill=int(rs.uniform(150, 255)))
    m = blur(np.asarray(g, np.float32) / 255, .7)
    im = over(im, flat((H, W), (255, 232, 170), np.clip(m, 0, 1)))
    im[..., 3] *= ss(0, .12, x) * ss(1, .88, x)
    save("sand", im)


# ---------------------------------------------------------------------------------------------------------------- night
def sphere(n, R=.96, tilt=.0):
    u, v, r, th = disc(n)
    x, y = u / R, v / R
    rr = np.hypot(x, y)
    z = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
    c, s = math.cos(tilt), math.sin(tilt)
    X, Y = x * c + y * s, -x * s + y * c
    lon, lat = np.arctan2(X, np.maximum(z, 1e-4)), np.arcsin(np.clip(Y, -1, 1))
    return x, y, z, rr, lon, lat


def shade(x, y, z, hgt, L=(-.55, -.62, .56), bump=1.0, ambient=.16, n=None):
    """lambert light on a ball whose surface is raised by a height picture"""
    gy, gx = np.gradient(hgt)
    k = bump * hgt.shape[0] / 2
    nx, ny, nz = x - gx * k, y - gy * k, z + .02
    q = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    L = np.array(L) / np.linalg.norm(L)
    return ambient + (1 - ambient) * np.clip((nx * L[0] + ny * L[1] + nz * L[2]) / q, 0, 1)


def moon():
    n = 1280
    x, y, z, rr, lon, lat = sphere(n, .80)
    p, q = x / (1 + z) * 2 + 8, y / (1 + z) * 2 + 8  # no pole on the side we see
    rs = np.random.default_rng(86)
    P = Perlin(82)
    base = P.fbm(p * 2, q * 2, 32, 32, 6)
    sea = ss(-.10, .34, P.fbm(p * .9 + 3, q * .9 + 1, 16, 16, 4))
    hgt = base * .016
    tone = .74 - .40 * sea + .16 * base
    for i in range(74):  # craters: a bowl, a raised rim, a pale splash; a few big, many small
        R = rs.uniform(.13, .20) if i < 4 else rs.uniform(.05, .10) if i < 18 else rs.uniform(.014, .04)
        a, b = rs.uniform(-1.3, 1.3), rs.uniform(-1.15, 1.15)
        d = np.arccos(np.clip(x * math.sin(a) * math.cos(b) + y * math.sin(b) + z * math.cos(a) * math.cos(b), -1, 1)) / R
        d = d * (1 + .10 * base)
        hgt += R * (.20 * (ss(0, 1, d) - 1) * (d < 1) + .075 * np.exp(-((d - 1.02) / .22) ** 2))
        tone += .13 * np.exp(-((d - 1.05) / .6) ** 2) * (d > .7) - .12 * ss(1, .7, d)
        if i in (1, 7, 12):  # rays thrown out of a young crater
            t = np.arctan2(y - math.sin(b), x - math.sin(a) * math.cos(b))
            tone += .16 * np.clip(P.at((t / TAU % 1) * 14, d * 0 + i, 14, 16, 2) + .1, 0, 1) * np.exp(-d / 3.2) * (d > 1)
    hgt = np.where(rr < 1, hgt, 0)
    li = shade(x, y, z, blur(hgt, 1.6), bump=1.0, ambient=.28)
    a = ramp(np.clip(tone, 0, 1), [(0, (112, 104, 206)), (.35, (164, 164, 240)), (.62, (212, 218, 255)), (1, (255, 255, 255))])
    a[..., :3] *= (.24 + .80 * li)[..., None]
    a[..., :3] += (ss(.72, 1, rr) * np.clip(-(x * .55 + y * .62), 0, 1) * .16)[..., None] * rgb((214, 226, 255))
    a[..., 3] = ss(1.004, .996, rr)
    g = np.exp(-np.clip(rr - 1, 0, 1) / .075) * ss(1.25, 1.12, rr)
    save("moon", over(flat(a.shape[:2], (184, 196, 255), np.clip(g * .75, 0, 1)), a))


def aurora():
    """two curtains of northern light, each repeating every half picture: folds seen edge-on burn brighter, rays run up them"""
    sets = ([(0, (120, 255, 200, 0)), (.03, (190, 255, 224, 240)), (.12, (60, 250, 180, 235)), (.34, (40, 206, 214, 180)), (.62, (90, 120, 255, 100)), (.86, (168, 84, 255, 40)), (1, (190, 90, 255, 0))],
            [(0, (150, 220, 255, 0)), (.03, (222, 246, 255, 225)), (.14, (120, 196, 255, 215)), (.40, (140, 120, 255, 160)), (.70, (216, 90, 246, 90)), (1, (255, 90, 210, 0))])
    for k, stops in enumerate(sets):
        w, h = 2048, 1024
        x, y = grid(w, h)
        P = Perlin(91 + k)
        U = x * 2 % 1
        a = np.zeros(x.shape + (4,), np.float32)
        for j in (1, 0):  # the far fold, then the near one
            fold = .11 * np.sin(TAU * (U + .37 * j + .2 * k)) + .055 * np.sin(TAU * (U * 2 + .3 + .45 * j)) + .022 * np.sin(TAU * (U * 5 + .1 + .3 * k))
            slope = np.abs(TAU * (.11 * np.cos(TAU * (U + .37 * j + .2 * k)) + .11 * np.cos(TAU * (U * 2 + .3 + .45 * j)) + .11 * np.cos(TAU * (U * 5 + .1 + .3 * k))))
            t = (.86 - .16 * j + fold - y) / (.80 + .10 * np.sin(TAU * (U * 2 + .2 + .4 * j)))
            lean = U + fold * .10 + t * .012 * np.sin(TAU * U)
            ray = P.fbm((lean % 1) * 34, y * 0 + j + .5, 34, 2, 3)
            band = P.fbm((lean % 1) * 9, y * 0 + j + .5, 9, 2, 2)
            b = np.clip(.66 + .55 * ray + .45 * band + .16 * slope, .12, 1.3) * (.72 if j else 1)
            c = ramp(np.clip(t, 0, 1), stops)
            c[..., 3] = np.clip(c[..., 3] * b, 0, 1) * (t > -.0) * (t < 1)
            c[..., :3] = c[..., :3] * (1 - .18 * j)
            a = over(a, c)
        a[..., 3] *= ss(0, .05, y)
        save(f"aurora{k}", a)


def starfield():
    n = 1024
    rs = np.random.default_rng(101)
    m = np.zeros((n, n), np.float32)
    big = []
    for _ in range(190):
        x, y, s = rs.integers(n), rs.integers(n), rs.uniform(.35, 1) ** 2
        m[y, x] = max(m[y, x], s)
    a = np.clip(ndi.gaussian_filter(m, 1.5, mode="wrap") * 15, 0, 1)
    u, v, r, th = disc(128)
    st = np.clip(np.clip(1 - (np.abs(u) ** .5 + np.abs(v) ** .5), 0, 1) * 1.8 + np.exp(-(r / .10) ** 2) + .25 * np.exp(-(r / .3) ** 2), 0, 1)
    for _ in range(13):
        x, y, k = rs.integers(n), rs.integers(n), rs.uniform(.45, 1)
        s = Image.fromarray((st * 255).astype(np.uint8)).resize((int(128 * k),) * 2, Image.LANCZOS)
        s = np.asarray(s, np.float32) / 255
        ys, xs = (np.arange(s.shape[0]) + y) % n, (np.arange(s.shape[1]) + x) % n
        a[np.ix_(ys, xs)] = np.maximum(a[np.ix_(ys, xs)], s)
    save("stars", flat((n, n), (255, 255, 255), a))


def shoot():
    """a shooting star flying to the right"""
    w, h = 1024, 128
    x, y = grid(w, h)
    c = (y - .5) * 2
    t = np.clip(x / .93, 0, 1)
    wide = .05 + .30 * t ** 3
    tail = np.exp(-(c / wide) ** 2) * t ** 2.2 * (x < .93)
    head = np.exp(-(((x - .93) * w / h * 2) ** 2 + c ** 2) / .09)
    a = flat((h, w), (150, 196, 255), np.clip(tail * .75 + head * .8, 0, 1))
    a = over(a, flat((h, w), (255, 255, 255), np.clip(np.exp(-(c / (wide * .4)) ** 2) * t ** 4 * (x < .93) + head ** 2.4 * 1.3, 0, 1)))
    a[..., 3] *= ss(1, .985, x)
    save("shoot", a)


def galaxy():
    """a spiral seen from above: two great arms and two lesser ones, dust lanes on their inner edge, pink nurseries, a gold
    heart, many stars"""
    n = 2048
    u, v, r, th = disc(n)
    P = Perlin(111)
    pitch = 2.7
    ph = th - pitch * np.log(np.maximum(r, .02) + .05)
    w1 = P.fbm(u * 3 + 4, v * 3 + 4, 8, 8, 5)
    fine = P.fbm(u * 10 + 16, v * 10 + 16, 32, 32, 5)
    arm = (.5 + .5 * np.cos(2 * ph + w1 * 1.3)) ** 1.8
    arm2 = (.5 + .5 * np.cos(2 * ph + math.pi * .9 + w1 * 1.8)) ** 4
    fall = np.exp(-(r / .74) ** 3.2) * ss(1, .86, r)
    gas = (arm + .42 * arm2 + .14) * (.80 + .70 * fine)
    q = np.clip(gas * fall * ss(.0, .14, r) * 1.15, 0, 1)
    lane = np.clip(np.cos(2 * ph + w1 * 1.3 + 1.0), 0, 1) ** 8 * (.60 + .9 * fine)
    hue = np.clip(r * 1.12 + .18 * w1, 0, 1)
    col = ramp(hue, [(0, (255, 226, 170)), (.17, (255, 176, 214)), (.38, (246, 104, 252)), (.62, (140, 118, 255)), (1, (84, 214, 255))])
    a = col
    a[..., :3] = np.clip(col[..., :3] * (.70 + .50 * q)[..., None] + (q ** 3 * .35)[..., None], 0, 1)
    a[..., 3] = np.clip(q * 1.55, 0, 1) ** .8 * .96
    a = over(a, flat(r.shape, (34, 6, 60), np.clip(lane * fall * 1.0, 0, .75) * ss(.10, .24, r)))
    rs = np.random.default_rng(112)
    m, nurs = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    N = 7600
    rad = np.abs(rs.normal(0, .46, N))
    ang = pitch * np.log(rad + .05) + rs.integers(0, 2, N) * math.pi + rs.normal(0, .42, N)
    sx, sy = ((rad * np.cos(ang) + 1) / 2 * n).astype(int), ((rad * np.sin(ang) + 1) / 2 * n).astype(int)
    ok = (sx > 4) & (sx < n - 4) & (sy > 4) & (sy < n - 4) & (rad < .95)
    m[sy[ok], sx[ok]] = rs.uniform(.2, 1, ok.sum()) ** 2
    for _ in range(60):
        rd = rs.uniform(.2, .84)
        an = pitch * math.log(rd + .05) + rs.integers(0, 2) * math.pi + rs.normal(.05, .12)
        nurs[int((rd * math.sin(an) + 1) / 2 * n), int((rd * math.cos(an) + 1) / 2 * n)] = rs.uniform(.4, 1)
    a = light(a, (255, 120, 190), np.clip(blur(nurs, 13) * 900, 0, .9))
    a = light(a, (255, 250, 255), np.clip(blur(nurs, 4) * 90, 0, .9))
    a = light(a, (255, 255, 255), np.clip(blur(m, 1.8) * 17, 0, 1))
    a = light(a, (255, 206, 140), np.clip(np.exp(-(r / .17) ** 1.6) * 1.2, 0, 1))
    a = light(a, (255, 252, 236), np.clip(np.exp(-(r / .08) ** 2) * 1.3, 0, 1))
    save("galaxy", a)


def planets():
    P = Perlin(121)
    # a ringed giant: turbulent bands, a storm, the ring in front of it and behind it with its shadow on the ball
    W, H = 1280, 1024
    n = 1024
    x, y, z, rr, lon, lat = sphere(n, .50, tilt=-.38)
    w = P.fbm(lon * 2 + 8, lat * 5 + 8, 16, 32, 5)
    b = np.sin(lat * 13 + w * 2.0) * .5 + np.sin(lat * 29 + w * 3) * .22
    storm = np.hypot((lon - .25) / .30, (lat - .32) / .14)
    b = b * ss(.5, 1.2, storm) + np.sin(storm * 9) * .4 * ss(1.1, .4, storm)
    a = ramp(np.clip(.5 + .5 * b, 0, 1), [(0, (120, 30, 150)), (.3, (206, 66, 200)), (.55, (255, 150, 206)), (.8, (255, 214, 190)), (1, (255, 246, 226))])
    li = shade(x, y, z, w * .004, bump=.5, ambient=.12)
    a[..., :3] *= (.18 + .98 * li)[..., None]
    a[..., :3] += (ss(.70, 1, rr) * np.clip(-(x * .55 + y * .62), 0, 1) * .45)[..., None] * rgb((170, 220, 255))
    u, v, _, _ = disc(n)
    c, s = math.cos(-.38), math.sin(-.38)
    X, Y = u * c + v * s, (-u * s + v * c) / .27
    q = np.hypot(X, Y)
    prof = np.clip(.62 + .38 * np.sin(q * 70 + 1) + .25 * np.sin(q * 173), 0, 1) * ss(.60, .63, q) * ss(.97, .94, q) * (1 - .85 * np.exp(-((q - .80) / .013) ** 2))
    ring = ramp(np.clip((q - .6) / .37, 0, 1), [(0, (120, 220, 255)), (.4, (226, 200, 255)), (.75, (255, 200, 236)), (1, (150, 170, 255))])
    ring[..., 3] = prof * .92
    ring[..., :3] *= (1 - .75 * (np.hypot(u - .30, v - .34) < .50) * (Y < 0) * ss(.0, .1, -Y))[..., None]
    shadow = np.clip(np.interp(np.hypot(X, (Y * .27 + .10) / .27), [.58, .66, .92, .98], [0, 1, 1, 0]), 0, 1)
    a[..., :3] *= (1 - .55 * shadow * (Y > -.6))[..., None]
    a[..., 3] = ss(1.006, .994, rr)
    back, front = ring.copy(), ring.copy()
    back[..., 3] *= Y < 0
    front[..., 3] *= Y >= 0
    save("planet_ring", over(over(back, a), front))
    # a world of seas: land, ice, swirling cloud, an atmosphere
    n = 768
    x, y, z, rr, lon, lat = sphere(n, .88, tilt=.3)
    h = P.fbm(lon * 1.6 + 8, lat * 1.8 + 8, 16, 16, 6)
    a = ramp(np.clip(.5 + h * .9, 0, 1), [(0, (10, 40, 150)), (.46, (24, 120, 230)), (.53, (90, 226, 240)), (.56, (120, 240, 150)), (.75, (60, 180, 120)), (1, (240, 255, 230))])
    cl = P.fbm(lon * 2.2 + 3 + .4 * h, lat * 4 + 9, 16, 32, 5)
    a = light(a, (255, 255, 255), ss(.10, .42, cl) * .92)
    a = light(a, (255, 255, 255), ss(1.05, 1.3, np.abs(lat)) * .9)
    li = shade(x, y, z, np.maximum(h, 0) * .010 + np.clip(cl, 0, 1) * .006, bump=.7, ambient=.10)
    a[..., :3] *= (.16 + 1.0 * li)[..., None]
    a[..., :3] += (ss(.62, 1, rr) * np.clip(-(x * .55 + y * .62) + .15, 0, 1) * .75)[..., None] * rgb((120, 210, 255))
    a[..., 3] = ss(1.006, .994, rr)
    g = np.exp(-np.clip(rr - 1, 0, 1) / .035) * np.clip(-(x * .55 + y * .62) * .8 + .5, .1, 1)
    save("planet_sea", over(flat(a.shape[:2], (120, 206, 255), np.clip(g, 0, 1) * ss(1.13, 1.06, rr)), a))
    # a dead cratered rock, for close passes
    x, y, z, rr, lon, lat = sphere(n, .92)
    rs = np.random.default_rng(123)
    base = P.fbm(lon * 3 + 8, lat * 3 + 8, 32, 32, 6)
    hgt = base * .04
    for _ in range(46):
        R, a0, b0 = rs.uniform(.05, .24), rs.uniform(-1.3, 1.3), rs.uniform(-1.2, 1.2)
        d = np.arccos(np.clip(x * math.sin(a0) * math.cos(b0) + y * math.sin(b0) + z * math.cos(a0) * math.cos(b0), -1, 1)) / R
        hgt += R * (.34 * (np.clip(d, 0, 1) ** 2 - 1) * (d < 1) + .15 * np.exp(-((d - 1) / .16) ** 2))
    li = shade(x, y, z, blur(np.where(rr < 1, hgt, 0), .8), bump=.9, ambient=.10)
    a = ramp(np.clip(.5 + base * .7, 0, 1), [(0, (92, 60, 150)), (.5, (150, 104, 206)), (1, (226, 176, 246))])
    a[..., :3] *= (.12 + 1.06 * li)[..., None]
    a[..., :3] += (ss(.75, 1, rr) * np.clip((x * .55 + y * .62), 0, 1) * .55)[..., None] * rgb((60, 190, 255))
    a[..., 3] = ss(1.006, .994, rr)
    save("planet_rock", a)


# ---------------------------------------------------------------------------------------------------------------- prism
def hsv(h, s, v):
    h = np.asarray(h, np.float32) % 1
    k = lambda n: (n + h * 6) % 6
    f = lambda n: v - v * s * np.clip(np.minimum(k(n), 4 - k(n)), 0, 1)
    return np.stack([f(5), f(3), f(1)], -1)


def facets():
    """two layers of cut crystal, six-fold: turned against each other they fold like a kaleidoscope"""
    n = 1536
    u, v, r, th = disc(n)
    for k in range(2):
        rs = np.random.default_rng(131 + k)
        # one wedge of a sixth, mirrored: points joined into triangles, each with its own light
        a = np.abs(((th / (TAU / 6)) % 1) - .5) * 2 * (math.pi / 6)
        X, Y = r * np.cos(a), r * np.sin(a)
        lim = math.tan(math.pi / 6)
        rad = [0, .20, .34, .47, .62, .76, .97] if k == 0 else [0, .27, .42, .58, .70, .97]
        pts = [(0, 0)]
        for i, R in enumerate(rad[1:]):
            for q in range(1 + (i + k) % 3 + (i > 2)):
                f = (q + .5 * ((i + k) % 2)) / max(1, (i + k) % 3 + (i > 2))
                f = min(1, f)
                pts.append((R * (1 - .06 * ((q + i) % 2)), R * lim * f))
        from scipy.spatial import Delaunay
        tri = Delaunay(np.array(pts) + rs.normal(0, 1e-4, (len(pts), 2)))
        idx = tri.find_simplex(np.stack([X, Y], -1).reshape(-1, 2)).reshape(X.shape)
        out = np.zeros(X.shape + (4,), np.float32)
        P = np.array(pts)
        for t, sx in enumerate(tri.simplices):
            m = idx == t
            c = P[sx].mean(0)
            g = rs.uniform(0, TAU)
            sh = np.clip(.5 + ((X[m] - c[0]) * math.cos(g) + (Y[m] - c[1]) * math.sin(g)) * 3.4, 0, 1)
            hue = (.13 * t + k * .37 + c[0] * .8) % 1
            val, sat = 1.0, rs.uniform(.42, .85)
            col = hsv(np.full(sh.shape, hue) + .07 * sh, sat * (1 - .65 * sh), np.full(sh.shape, val))
            out[m, :3] = col
            out[m, 3] = rs.choice([.45, .70, .90, 1.0])
        edge = np.zeros_like(X)  # bright cut edges between the faces
        gy, gx = np.gradient(idx.astype(np.float32))
        edge = np.clip(blur(((np.abs(gx) + np.abs(gy)) > 0).astype(np.float32), 1.3) * 2.0, 0, 1)
        out = light(out, (255, 255, 255), edge * .95 * ss(.02, .1, r))
        out[..., 3] *= ss(.95, .72, r) if k == 0 else ss(.97, .80, r)
        save(f"facets{k}", out, 3 if n % 3 == 0 else 2)


def prismbeam():
    """a beam of split light: it starts in the middle of the picture and opens to the right, so the game can swing it"""
    w, h = 2048, 512
    x, y = grid(w, h)
    t = np.clip((x - .5) * 2, 0, 1)
    c = (y - .5) * 2 / (.07 + .92 * t ** .85)
    P = Perlin(141)
    streak = .80 + .45 * P.fbm(c * 6 + 8, t * 0 + 1, 16, 4, 3)
    col = hsv(.83 * np.clip((c + 1) / 2, 0, 1), .80, 1.0)
    al = ss(1, .78, np.abs(c)) * (1 - t ** 2.2) ** 1.2 * ss(0, .03, t) * np.clip(streak, 0, 1.1) * .95 * (x > .5)
    a = np.concatenate([col, np.clip(al, 0, 1)[..., None]], -1).astype(np.float32)
    a = light(a, (255, 255, 255), np.exp(-(c * 1.6) ** 2) * (1 - t) ** 3 * .9 * (x > .5) * ss(0, .02, t))
    save("prismbeam", a)


# ---------------------------------------------------------------------------------------------------------------- behind the world
def pane():
    """a cracked pane: long forking cracks from one blow, a few short ones round it, pieces that have shifted and catch
    the light, two pieces gone, and the glare of the glass over all of it"""
    n = 2048
    rs = np.random.default_rng(158)
    cx, cy = n * .66, n * .27
    N = 11
    im, soft = Image.new("L", (n, n), 0), Image.new("L", (n, n), 0)
    tint = Image.new("L", (n, n), 128)
    d, dt, ds = ImageDraw.Draw(im), ImageDraw.Draw(tint), ImageDraw.Draw(soft)
    angs = np.sort((np.arange(N) + rs.uniform(-.42, .42, N)) / N * TAU)
    main_ = []
    for a in angs:  # glass breaks in long straight runs with a few small kinks
        pts, r, off = [(cx, cy)], 0, 0.0
        while r < n * 1.3:
            r += rs.uniform(110, 420)
            off += rs.normal(0, 20)
            pts.append((cx + r * math.cos(a) - off * math.sin(a), cy + r * math.sin(a) + off * math.cos(a)))
        main_.append(pts)

    def at(ray, R):
        for p, q in zip(ray, ray[1:]):
            a0, b0 = math.hypot(p[0] - cx, p[1] - cy), math.hypot(q[0] - cx, q[1] - cy)
            if a0 <= R <= b0:
                t = (R - a0) / max(b0 - a0, 1e-6)
                return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        return ray[-1]
    gone = []
    for i in range(N):
        A, B = main_[i], main_[(i + 1) % N]
        cuts = [0] + sorted(rs.uniform(90, 1900, rs.integers(2, 5)))
        for q in range(len(cuts)):  # the pieces between two long cracks: each has shifted a little and shows its own light
            R0, R1 = cuts[q], cuts[q + 1] if q + 1 < len(cuts) else n * 1.5
            k = rs.uniform(.70, 1.35)
            poly = [at(A, R0), at(B, R0 * k if R0 else 0), at(B, R1 * k), at(A, R1)]
            dt.polygon(poly, fill=int(np.clip(128 + rs.normal(0, 52), 0, 255)))
            if q:
                d.line([poly[0], poly[1]], fill=int(rs.uniform(150, 235)), width=int(rs.choice([4, 5, 6])))
            if len(gone) < 2 and 160 < R0 < 520 and R1 < 1100 and rs.random() < .5:
                gone.append(poly)
        if rs.random() < .75:  # a fork that leaves the long crack and dies in the pane
            R = rs.uniform(240, 900)
            p = at(A, R)
            a = angs[i] + rs.choice([-1, 1]) * rs.uniform(.30, .75)
            L = rs.uniform(180, 520)
            m = (p[0] + L * .5 * math.cos(a) + rs.normal(0, 14), p[1] + L * .5 * math.sin(a) + rs.normal(0, 14))
            d.line([p, m, (m[0] + L * .5 * math.cos(a + .12), m[1] + L * .5 * math.sin(a + .12))], fill=190, width=4, joint="curve")
    for ray in main_:
        for p, q in zip(ray, ray[1:]):
            R = math.hypot(p[0] - cx, p[1] - cy)
            d.line([p, q], fill=int(np.interp(R, [0, 500, 2000], [255, 240, 185])), width=int(np.interp(R, [0, 300, 1800], [15, 9, 5])))
    hole = Image.new("L", (n, n), 0)
    for poly in gone:
        ImageDraw.Draw(hole).polygon(poly, fill=255)
    hole = blur(np.asarray(hole, np.float32) / 255, 1.2)
    crack = blur(np.asarray(im, np.float32) / 255, 1.0)
    t = blur((np.asarray(tint, np.float32) - 128) / 128, 1.0)
    u, v = grid(n)
    glare = (ss(.0, .05, np.abs(((u + v * .55) * 1.55) % 1 - .5) - .30) * .5 + ss(.0, .02, np.abs(((u + v * .55) * 1.55 + .16) % 1 - .5) - .465)) * (1 - v * .7)
    a = flat((n, n), (190, 255, 246), np.clip(np.clip(t, 0, 1) * .26 + glare * .16 * (1 + t), 0, 1))
    a = over(a, flat((n, n), (0, 8, 14), np.clip(-t, 0, 1) * .50))
    a[..., 3] *= 1 - hole
    rim = np.clip(blur(hole, 6) * (1 - hole) * 2.2, 0, 1)
    sh = np.roll(np.roll(crack, 9, 0), 8, 1)
    a = over(a, flat((n, n), (0, 6, 12), np.clip(sh * .9, 0, .85)))
    a = light(a, (60, 236, 220), np.clip(blur(crack, 10) * 1.3 + rim * .9, 0, .6))
    a = light(a, (236, 255, 252), np.clip(crack * 1.05, 0, 1))
    r = np.hypot(u * n - cx, v * n - cy) / n
    star = np.clip(blur(crack, 3) * 1.8, 0, 1) * np.exp(-(r / .07) ** 2)
    a = light(a, (255, 255, 255), np.clip(star + np.exp(-(r / .018) ** 2) * .9, 0, 1))
    save("pane", a)


def eye():
    """the eye behind the world, nine frames: closed, opening, wide open, then looking left and right"""
    W, H = 1024, 768
    cw, ch = 340, 255
    sheet = np.zeros((ch * 3, cw * 3, 4), np.float32)
    x, y = grid(W, H)
    X, Y = (x - .5) * 2 * W / H, (y - .5) * 2
    P = Perlin(161)
    opens = [.0, .10, .28, .52, .78, 1.0, 1.0, 1.0, .62]
    looks = [0, 0, 0, 0, .0, 0, -.34, .34, 0]
    for f in range(9):
        o, lx = opens[f], looks[f]
        half = 1.14
        t = np.clip(np.abs(X) / half, 0, 1)
        up = -.62 * o * (1 - t ** 1.9) ** .95 - .03 * (1 - t) + .05 * X
        lo = .46 * o * (1 - t ** 2.2) + .03 * (1 - t) * (o > 0) + .05 * X
        inside = ss(-.012, .012, np.minimum(Y - up, lo - Y)) * (np.abs(X) < half)
        ix, iy = X - lx, Y - .02
        R = .50
        q = np.hypot(ix, iy) / R
        ang = np.arctan2(iy, ix)
        ball = ramp(np.clip(np.hypot(X / 1.2, Y / .8), 0, 1), [(0, (30, 96, 98)), (.7, (6, 40, 48)), (1, (1, 12, 18))])
        fib = P.fbm((ang / TAU % 1) * 40, q * 2.2, 40, 4, 4)
        iris = ramp(np.clip(q + .16 * fib, 0, 1), [(0, (214, 255, 236)), (.32, (90, 255, 226)), (.62, (14, 200, 190)), (.86, (0, 96, 108)), (1, (0, 22, 32))])
        iris[..., 3] = ss(1.02, .96, q)
        e = over(ball, iris)
        slit = np.hypot(ix / (.082 + .03 * (1 - o)), iy / .43)
        e = over(e, flat(X.shape, (0, 4, 8), ss(1.08, .92, slit)))
        e = light(e, (120, 255, 236), np.exp(-((slit - 1.12) / .10) ** 2) * .55 * (q < .9))
        e[..., :3] *= (.40 + .60 * ss(.0, .34, Y - up))[..., None]  # the lid's shadow
        for hx, hy, hr, ha in ((-.20, -.24, .105, 1), (.20, .22, .05, .7)):
            e = light(e, (255, 255, 255), ss(1.1, .75, np.hypot(X - lx * .7 - hx, (Y - hy) * 1.1) / hr) * ha)
        e[..., 3] = inside
        lidline = np.exp(-(np.minimum(np.abs(Y - up), np.abs(lo - Y)) / (.022 + .010 * o)) ** 2) * (np.abs(X) < half * 1.04) * ss(1.04, .90, np.abs(X) / half)
        g = np.exp(-(np.maximum(0, np.maximum(up - Y, Y - lo)) / (.16 + .1 * o)) ** 1.3) * ss(1.26, .5, np.abs(X) / half) * (.35 + .5 * o)
        a = flat(X.shape, (0, 150, 146), np.clip(g * .72, 0, 1))
        for i, (off, th_) in enumerate(((.13, .024), (.25, .018))):  # folds of skin over it
            a = light(a, (24, 190, 180), np.exp(-((Y - (up * 1.0 - off * (.55 + .6 * o) * (1 - t ** 2))) / th_) ** 2) * ss(1, .4, t) * (.55 - .2 * i))
        a = over(a, e)
        a = light(a, (150, 255, 240), np.clip(lidline, 0, 1) * .95)
        im = Image.fromarray((np.clip(bleed(np.clip(a, 0, 1)), 0, 1) * 255).astype(np.uint8), "RGBA").resize((cw, ch), Image.LANCZOS)
        i, j = f % 3, f // 3
        sheet[j * ch:(j + 1) * ch, i * cw:(i + 1) * cw] = np.asarray(im, np.float32) / 255
    save("eye", sheet, 1)


def lurker():
    """what moves behind the pane: a long finned body with rows of lights, half lost in the dark"""
    w, h = 2048, 768
    x, y = grid(w, h)
    P = Perlin(171)
    X = x * w / h
    L = w / h
    s = np.clip(X / L, 0, 1)
    mid = .52 + .13 * np.sin(s * 7.2) * (1 - .35 * s)
    thick = .19 * np.clip(np.sin(np.clip(s * 1.02, 0, 1) * math.pi), 0, 1) ** .62 * (.35 + .75 * s) + .001
    d = (y - mid) / thick
    body = ss(1.06, .92, np.abs(d)) * ss(.0, .04, s) * ss(1, .985, s)
    lit = np.clip(.45 - d * .55 + .25 * P.fbm(s * 20, d * 2 + 4, 32, 8, 4), 0, 1)
    a = ramp(lit, [(0, (0, 26, 32)), (.5, (0, 92, 96)), (1, (60, 226, 206))])
    a[..., 3] = body * .95
    fins = np.zeros_like(x)
    for i in range(15):  # a comb of long fins, swept back from the head
        s0 = .16 + .052 * i
        for sg in (-1, 1):
            k = (y - (.52 + .13 * math.sin(s0 * 7.2) * (1 - .35 * s0))) * sg
            ln = .06 + .26 * math.sin(math.pi * (i + 1) / 17) ** .5
            px = s - s0 + k * .34
            fins = np.maximum(fins, ss(1, .55, np.abs(px) / (.013 * np.clip(1 - k / ln, 0, 1) + 1e-4)) * (k > 0) * (k < ln) * np.clip(1 - k / ln, 0, 1) ** .4)
    a = over(flat(x.shape, (0, 150, 146), fins * .62), a)
    for i in range(26):  # rows of lights along the flank
        s0 = .10 + .032 * i
        my, tk = .52 + .13 * math.sin(s0 * 7.2) * (1 - .35 * s0), .19 * math.sin(min(1, s0) * math.pi) ** .62 * (.35 + .75 * s0)
        q = np.hypot((s - s0) * L, (y - (my + .30 * tk))) / (.006 + .008 * math.sin(s0 * math.pi))
        a = light(a, (170, 255, 240), np.clip(np.exp(-(q ** 2)) + .45 * np.exp(-(q / 3.2) ** 2), 0, 1))
    ex, ey = .925, .52 + .13 * math.sin(.925 * 7.2) * (1 - .35 * .925)
    q = np.hypot((s - ex) * L, y - ey + .02) / .016
    a = light(a, (230, 255, 250), np.clip(np.exp(-q ** 2) * 1.2 + .5 * np.exp(-(q / 3) ** 2), 0, 1))
    a[..., 3] *= ss(0, .06, y) * ss(1, .94, y)
    save("lurker", a)


ALL = dict(skies=skies, flamering=flamering, corona=corona, firewheel=firewheel, fireroad=fireroad, comet=comet, sun=sunface, funnel=funnel, bolts=bolts, rain=rain, ripple=ripple, rays=rays,
           specks=specks, gust=gust, sand=sand, moon=moon, aurora=aurora, stars=starfield, shoot=shoot, galaxy=galaxy, planets=planets, facets=facets, prismbeam=prismbeam, pane=pane, eye=eye, lurker=lurker)
if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    for nm in (sys.argv[2:] or ALL):
        ALL[nm]()
