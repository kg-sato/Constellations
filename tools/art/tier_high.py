"""The pictures of the two tiers above Secret (2026-12-25): Ascended (wings of pearl light in a well of clouds, feathers that
rise) and Primordial (black rock round a hot throat, fire that creeps along its cracks). Paints them, packs them into
assets/textures/vfx/tier_{ascend,rise,magma,veins,cinder}.png and adds their rows to TierArt.luau and the vfx manifest. Two more
are what the pets wear in the world (Pets/TierAura): aura_lightwing and aura_magma.
    python -P tools/art/tier_high.py [folder for the single pieces]
    python tools/vfx_upload.py tier_ascend tier_rise tier_magma tier_veins tier_cinder aura_lightwing aura_magma"""
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import jsonlock  # noqa: E402
import tier_pack  # noqa: E402
from tier_paint import TAU, Perlin, bleed, blur, down, grid, light, over, ramp, rgb, ss  # noqa: E402

VFX = tier_pack.VFX
PIECES = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None


def paint(shape, col, a):
    out = np.empty(shape + (4,), np.float32)
    out[..., :3] = col
    out[..., 3] = a
    return out


# ------------------------------------------------------------------------------------------------------------ Ascended
def sky_ascended(n=1024):
    """looking up a well of clouds: the far ones white in the light, the near ones a deep blue, so white words stand on them"""
    x, y = grid(n)
    cx, cy = .5, .40
    dx, dy = x - cx, (y - cy) * .94
    r = np.hypot(dx, dy)
    a = paint((n, n), rgb((255, 255, 255)), 1)
    near = [(220, 240, 255), (176, 212, 254), (132, 180, 246), (94, 146, 230), (64, 112, 206), (46, 86, 178)]
    rs = np.random.default_rng(14)
    for k, c in enumerate(near):
        R = .085 * 1.47 ** k
        puffs = 9 + k
        hgt, tone = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
        for i in range(puffs * 2):
            q = (i + rs.uniform(-.3, .3)) / (puffs * 2) * TAU + k
            far = i % 2
            pr = R * rs.uniform(.30, .46) * (1.25 if far else 1)
            pd = R * (1.24 + .34 * far + rs.uniform(-.08, .08))
            px, py = cx + pd * np.cos(q), cy + pd * np.sin(q) / .94
            d = np.hypot(x - px, (y - py) * .94) / pr
            z = np.sqrt(np.clip(1 - d * d, 0, 1))
            lit = z * .55 - ((x - px) * np.cos(q) + (y - py) * np.sin(q)) / pr * .45  # its light comes from the middle of the well
            up = z * pr / R + .02 * far > hgt
            tone = np.where(up & (d < 1), lit, tone)
            hgt = np.where(up, z * pr / R + .02 * far * (d < 1), hgt)
        body = np.clip(ss(R * 1.42, R * 1.50, r) + ss(.0, .06, hgt), 0, 1)
        tone = np.where(hgt > 0, tone, .28)
        tone = blur(tone, n * .0035 * (1 + k * .4))
        c, hi, lo = rgb(c), rgb((255, 255, 255)), rgb(near[min(k + 1, 5)]) * (.93, .95, 1)
        t = np.clip(tone, 0, 1)[..., None]
        col = np.where(t < .45, lo + (c - lo) * (t / .45), c + (hi - c) * (np.clip(t - .45, 0, 1) / .55) ** 1.4 * (.95 - .11 * k))
        a = over(a, paint((n, n), col, blur(body.astype(np.float32), n * .0012 * (1 + k))))
        a = light(a, (255, 255, 255), .34 * np.exp(-(r / (R * 1.5)) ** 2) * (1 - k / 7))
    a[..., :3] *= (1 - .16 * ss(.45, 1.0, y))[..., None]
    a[..., 3] = 1
    return down(a, 2)


def blade(out, p0, p1, p2, wide, tone, soft=.0):
    """one feather of light along a curve: a bright quill, pearl vanes, a blue shade at the edge that lies under the next one"""
    n = out.shape[0]
    s = np.linspace(0, 1, 72)[:, None]
    c = ((1 - s) ** 2 * np.array(p0) + 2 * s * (1 - s) * np.array(p1) + s * s * np.array(p2)) * n
    pad = wide * n * 1.3
    x0, y0 = np.maximum(np.floor(c.min(0) - pad), 0).astype(int)
    x1, y1 = np.minimum(np.ceil(c.max(0) + pad), n).astype(int)
    if x1 <= x0 or y1 <= y0:
        return out
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + .5
    d, i = cKDTree(c).query(np.stack([gx.ravel(), gy.ravel()], -1))
    d, i = d.reshape(gx.shape), i.reshape(gx.shape)
    tan = np.gradient(c, axis=0)
    step = np.linalg.norm(tan, axis=1)
    tan /= step[:, None] + 1e-6
    side = (gx - c[i, 0]) * -tan[i, 1] + (gy - c[i, 1]) * tan[i, 0]
    u = np.clip((i + ((gx - c[i, 0]) * tan[i, 0] + (gy - c[i, 1]) * tan[i, 1]) / (step[i] + 1e-6)) / 71, 0, 1.02)
    w = wide * n * (np.clip(u / .16, 0, 1) ** .6 * .45 + .55 * ss(0, .5, u)) * np.sqrt(np.clip(1 - np.clip((u - .72) / .28, 0, 1) ** 2.2, 0, 1))
    v = side / np.maximum(w, 1e-3)
    m = np.clip((w - np.abs(side)) / 1.6 + .5, 0, 1) * (w > .8)
    hue = np.stack([.5 + .5 * np.cos(TAU * (u * .9 + tone + p)) for p in (0, .33, .67)], -1)  # mother of pearl, very pale
    white = np.array([1, 1, 1], np.float32)
    col = white * .95 + hue * .05
    shade = np.clip(ss(.1, 1, v) * .62 + ss(.72, 1, np.abs(v)) * .22, 0, 1)[..., None]
    col = col * (1 - shade) + rgb((112, 160, 236)) * shade
    barb = .5 + .5 * np.sin((u * 46 - np.abs(v) * 3.2) * TAU / 2)
    col = col * (1 - .05 * barb[..., None])
    quill = np.exp(-(v / .10) ** 2) * (1 - ss(.8, 1, u))
    col = col + (1 - col) * quill[..., None]
    al = m * (1 - soft * ss(.35, 1, u))
    part = out[y0:y1, x0:x1]
    out[y0:y1, x0:x1] = over(part, paint(gx.shape, col, al))
    return out


def lightwing(upper, n=1024):
    """a wing with its root at the lower left (upper) or upper left (lower): three rows of blades, the longest behind"""
    out = np.zeros((n, n, 4), np.float32)
    root = np.array([.10, .80]) if upper else np.array([.10, .20])
    rows = [(9, .86, .052, -80, 8, .10), (8, .60, .050, -72, 10, .05), (6, .38, .046, -64, 6, 0)] if upper else [(7, .84, .056, 76, 8, .22), (6, .56, .054, 66, 4, .12), (4, .34, .050, 56, 4, 0)]
    for k, (cnt, length, wide, a0, a1, soft) in enumerate(rows):
        for i in range(cnt):
            q = i / (cnt - 1)
            ang = np.radians(a1 + (a0 - a1) * q)  # the lowest blade first, the leading edge lies on top
            L = length * (.62 + .38 * np.sin(np.pi * (.16 + .62 * q)))
            dirn = np.array([np.cos(ang), np.sin(ang)])
            nor = np.array([-dirn[1], dirn[0]]) * (-1 if upper else 1)
            base = root + dirn * .05 * k + np.array([.035, -.02 if upper else .02]) * (1 - q)
            blade(out, base, base + dirn * L * .55 + nor * L * .13, base + dirn * L - nor * L * .06, wide * (1 - .12 * q), .11 * i + .3 * k, soft)
    halo = blur(out[..., 3], n * .014)
    out = over(paint((n, n), rgb((214, 236, 255)), halo * .55), out)  # it shines
    edge = np.minimum.reduce([*(np.indices((n, n)) + .5), n - .5 - np.indices((n, n))[0], n - .5 - np.indices((n, n))[1]])
    out[..., 3] *= ss(0, n * .03, edge)
    return down(out, 2)


def stampw(a, im, cx, cy):
    """pastes a picture on a tile that repeats both ways"""
    n, (h, w) = a.shape[0], im.shape[:2]
    ys, xs = (np.arange(h) + int(cy - h / 2)) % n, (np.arange(w) + int(cx - w / 2)) % n
    a[np.ix_(ys, xs)] = over(a[np.ix_(ys, xs)], im)


def rise(n=1024):
    """feathers on their way up, and the sparks they shed: one picture that repeats both ways, however many are in the air"""
    src = Image.open(VFX / "tier_breeze.png").convert("RGBA").crop((0, 0, 1024, 384))
    a = np.zeros((n, n, 4), np.float32)
    rs = np.random.default_rng(5)
    spots = [(.13, .10, 1.0, 62), (.62, .06, .66, 118), (.86, .27, 1.05, 40), (.37, .31, .72, 100), (.09, .47, .62, 28), (.66, .50, .86, 74), (.92, .64, .58, 130), (.30, .66, 1.08, 52), (.55, .83, .64, 20), (.80, .90, .74, 96), (.10, .84, .52, 110)]
    for i, (px, py, k, turn) in enumerate(spots):
        f = (i * 3 + 1) % 8
        im = src.crop((f % 4 * 256, f // 4 * 192, f % 4 * 256 + 256, f // 4 * 192 + 192)).rotate(turn, Image.BICUBIC, True)
        s = 1.12 * k * n / 1024
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        p = np.pad(np.asarray(im, np.float32) / 255, ((24, 24), (24, 24), (0, 0)))
        g = p[..., :3].mean(-1)
        p[..., :3] = ramp(np.clip((g - .35) / .6, 0, 1), [(0, (120, 164, 236)), (.5, (206, 228, 255)), (1, (255, 255, 255))])[..., :3]
        glow = blur(p[..., 3], 9) * .5
        stampw(a, over(paint(p.shape[:2], rgb((255, 255, 255)), glow), p), px * n, py * n)
    u, v = np.meshgrid(np.linspace(-1, 1, 72), np.linspace(-1, 1, 72))
    star = np.clip(np.exp(-(np.abs(u) * 14 + np.abs(v) * 2.6)) + np.exp(-(np.abs(v) * 14 + np.abs(u) * 2.6)) + np.exp(-(u * u + v * v) * 60), 0, 1) * ss(1, .6, np.hypot(u, v))
    for _ in range(26):
        k = rs.uniform(.35, 1)
        m = np.asarray(Image.fromarray(star.astype(np.float32)).resize((round(72 * k),) * 2, Image.BILINEAR))
        stampw(a, paint(m.shape, rgb((255, 255, 255)), m * rs.uniform(.6, 1)), rs.random() * n, rs.random() * n)
    return down(a, 2)


# ---------------------------------------------------------------------------------------------------------- Primordial
def throat(n):
    """plates of rock round a throat, larger the nearer they are: which plate, how far to its edge, which edge, how hot"""
    x, y = grid(n)
    x, y = x * 2 - 1, y * 2 - 1
    P = Perlin(31)
    wx, wy = P.fbm(x * 2 + 4, y * 2 + 4, 8, 8, 3) * .045, P.fbm(x * 2 + 9, y * 2 + 2, 8, 8, 3) * .045
    r = np.hypot(x, y)
    rr, th = np.hypot(x + wx * r, y + wy * r) + 1e-4, np.arctan2(y + wy * r, x + wx * r)
    rs = np.random.default_rng(23)
    seeds = []
    G, N = .47, 9  # a ring of plates is e^G as wide as the one inside it, N plates each
    for k in range(-1, 11):
        for i in range(N):
            seeds.append((np.log(.05) + k * G + rs.uniform(-.15, .15), (i + .5 * (k % 2) + rs.uniform(-.27, .27)) / N * TAU))
    S = np.array(seeds)
    asp = G / (TAU / N)  # one plate is as long as it is wide
    lo = np.stack([np.log(rr), th * asp], -1).reshape(-1, 2)
    big = np.concatenate([np.stack([S[:, 0], (S[:, 1] + w) * asp], -1) for w in (-2 * TAU, -TAU, 0, TAU)])
    ids = np.tile(np.arange(len(S)), 4)
    d, i = cKDTree(big).query(lo, k=2)
    a, b = big[i[:, 0]], big[i[:, 1]]
    edge = ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(b - a, axis=1) + 1e-6)).reshape(n, n)  # in shares of a plate's log size
    one, two = ids[i[:, 0]].reshape(n, n), ids[i[:, 1]].reshape(n, n)
    pair = np.minimum(one, two) * 1000 + np.maximum(one, two)
    h = np.modf(np.abs(np.sin(pair * 12.9898) * 43758.5453))[0].astype(np.float32)
    return x, y, r, edge / G, one, h


def primordial(n=2048):
    x, y, r, e, plate, h = throat(n)
    P = Perlin(8)
    tone = np.modf(np.abs(np.sin(plate * 7.77 + 1) * 1731.7))[0]
    hot = (h > .34).astype(np.float32)  # a third of the cracks stay cold
    hot = blur(hot, n * .004)
    rough = P.fbm(x * 6 + 7, y * 6 + 7, 64, 64, 4)
    wide = (.030 + .030 * ss(.4, 1, h)) * (1 + .5 * rough)
    # the plates: black, each with its own tilt, a bevel that looks at the throat glows red
    gy, gx = np.gradient(blur(np.minimum(e, .30), n * .0016))
    k = n * r / 2 * .47
    gx, gy = gx * k, gy * k
    inward = -(gx * x + gy * y) / np.maximum(r, .02)
    bevel = ss(.30, .10, e)
    base = ramp(np.clip(.25 + .5 * tone + .28 * rough + .10 * (-gy) * bevel, 0, 1), [(0, (9, 7, 9)), (.5, (24, 19, 22)), (1, (50, 41, 45))])
    base[..., :3] += (np.clip(-gy, 0, 1) * bevel * .11)[..., None] * rgb((190, 170, 196))  # a little cold light from above keeps their shape
    near = np.exp(-r / .55)
    base[..., :3] += (np.clip(-inward, 0, 1) * bevel * (.10 + .60 * near))[..., None] * rgb((255, 86, 18))
    base[..., :3] += (np.exp(-e / .13) * hot * (.10 + .22 * near))[..., None] * rgb((255, 70, 10))  # the fire below lights the plate's edge
    core = np.clip((wide - e) / (wide * .5 + .004) , 0, 1)
    line = core * hot
    cold = np.clip((.030 - e) / .012, 0, 1) * (1 - hot)
    base[..., :3] *= (1 - .9 * cold)[..., None]
    ember = ramp(np.clip(line * (.62 + .30 * h + .3 * rough), 0, 1), [(0, (70, 8, 2)), (.4, (190, 40, 4)), (.75, (255, 112, 18)), (1, (255, 190, 80))])
    base[..., :3] = base[..., :3] * (1 - ss(0, .35, line))[..., None] + ember[..., :3] * ss(0, .35, line)[..., None]
    deep = np.exp(-(r / .20) ** 2)
    base = light(base, (255, 96, 20), deep * .55)
    base[..., :3] *= (1 - .42 * ss(.55, 1.35, r))[..., None]
    base[..., 3] = 1
    rock = down(base, 2)

    # the same cracks white hot, for the beat of its heart
    glow = blur(line, n * .004) * 1.1 + blur(line, n * .014) * 1.3
    heat = [(0, (255, 60, 0, 0)), (.18, (255, 84, 6, 90)), (.45, (255, 146, 34, 210)), (.75, (255, 220, 120, 255)), (1, (255, 252, 222, 255))]
    lit = line * .75 + glow * .5
    flare = down(ramp(np.clip(lit * ss(1.0, .8, np.maximum(np.abs(x), np.abs(y))), 0, 1), heat), 4)
    lone = down(ramp(np.clip(lit * ss(.98, .45, r), 0, 1), heat), 4)  # in the open sky it has no card round it: the cracks run out

    # the light that creeps: every crack is lit from its inner end outward, each in its own time
    m = 512
    q = n // m
    small = lambda a: a.reshape(m, q, m, q).mean((1, 3))  # noqa: E731
    way = np.log(np.maximum(r, .03) / .03) / np.log(1.42 / .03)
    ph = np.modf(1.35 * way + h * .9)[0]
    frames = []
    for i in range(8):
        u = np.modf(i / 8 - ph + 2)[0]  # how long ago the front went by, 0 .. 1
        b = ss(0, .10, u) * np.exp(-u * 4.6) * ss(1, .8, u)
        s = small((line * b).astype(np.float32))
        g = np.clip(s * 1.5 + blur(s, 3) * 2.4 + blur(s, 9) * 2.6, 0, 1)
        c = ramp(g, [(0, (255, 54, 0, 0)), (.12, (255, 70, 4, 74)), (.40, (255, 134, 24, 215)), (.75, (255, 214, 108, 255)), (1, (255, 250, 214, 255))])
        c[..., 3] *= small(ss(1.0, .9, np.maximum(np.abs(x), np.abs(y))))
        frames.append(down(c, 2))
    creep = np.concatenate([np.concatenate(frames[:4], 1), np.concatenate(frames[4:], 1)], 0)
    c = round(n / 2 / 2.3)  # what a tile shows of it, for the places that draw only a tier's sky
    sky = Image.fromarray((base[n // 2 - c:n // 2 + c, n // 2 - c:n // 2 + c] * 255).astype(np.uint8), "RGBA").resize((512, 512), Image.LANCZOS)
    return rock, flare, lone, creep, np.asarray(sky, np.float32) / 255


def cinder(n=1024):
    """embers: square chips of glowing rock with a tail of light below them, one picture that repeats both ways"""
    a = np.zeros((n, n, 4), np.float32)
    rs, spots = np.random.default_rng(3), []
    for i in range(30):
        s = (22, 15, 10)[i % 3] * rs.uniform(.8, 1.25)
        w = int(s * 5)
        v, u = np.mgrid[-w:w + 1, -w:w + 1].astype(np.float32)
        q = rs.uniform(0, TAU)
        p, o = u * np.cos(q) + v * np.sin(q), -u * np.sin(q) + v * np.cos(q)
        chip = np.clip(s * .5 - np.maximum(np.abs(p), np.abs(o) * 1.35), 0, 1)
        glow = np.exp(-(u * u + v * v) / (s * s * 1.5)) * .60 + np.exp(-(u * u) / (s * s * .10)) * np.exp(-np.clip(v, 0, None) / (s * 1.7)) * (v > 0) * .5
        glow *= ss(w, w * .7, np.hypot(u, v))
        im = paint(u.shape, rgb((255, 84, 10)), np.clip(glow, 0, 1))
        im = over(im, paint(u.shape, ramp(np.clip(.55 + (p + o) / s * .5, 0, 1), [(0, (255, 104, 16)), (.5, (255, 176, 56)), (1, (255, 240, 176))])[..., :3], chip))
        tries = rs.random((24, 2))  # the free place that lies farthest from the others
        gap = [min([np.hypot(*((t - o + .5) % 1 - .5)) for o in spots] or [1]) for t in tries]
        spots.append(tries[int(np.argmax(gap))])
        stampw(a, im, *(spots[-1] * n))
    return down(a, 2)


def magma(n=512):
    """what a Primordial pet's step does to the grass: black plates break up with fire between them, burn, cool and sink away.
    Sixteen frames once, longer along the walk (the picture's height), its edge as uneven as its plates"""
    u, v = np.meshgrid(*[((np.arange(n) + .5) / n * 2 - 1) * 1.16] * 2)
    u, v = u.astype(np.float32), v.astype(np.float32)
    rs, P = np.random.default_rng(12), Perlin(12)
    g = .36
    S = np.array([((i + .5 * (j % 2)) * g + rs.uniform(-.11, .11), j * g + rs.uniform(-.11, .11)) for i in range(-4, 5) for j in range(-4, 5)])
    wob = P.fbm(u * 2 + 4, v * 2 + 4, 16, 16, 3) * .05
    d, i = cKDTree(S).query(np.stack([(u + wob).ravel(), (v + wob).ravel()], -1), k=2)
    a, b = S[i[:, 0]], S[i[:, 1]]
    e = ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(b - a, axis=1))).reshape(n, n)
    one, two = i[:, 0].reshape(n, n), i[:, 1].reshape(n, n)
    off = np.hypot(S[:, 0] / .66, S[:, 1] / .88) + rs.uniform(-.10, .10, len(S))  # how far out a plate lies: 1 = the last ones
    tone = rs.random(len(S))[one]
    gy, gx = np.gradient(blur(np.minimum(e, .07), 1.5))
    face = ramp(np.clip(.35 + .4 * tone - gy * n * .22 - gx * n * .10, 0, 1), [(0, (12, 8, 10)), (.5, (34, 26, 30)), (1, (92, 78, 84))])
    sheet = np.zeros((n * 2, n * 2, 4), np.float32)
    for f in range(16):
        far = (.34, .62, .86, 1.0)[f] if f < 4 else 1.0 if f < 13 else (.80, .55, .30)[f - 13]
        heat = (1, 1, 1, .95)[f] if f < 4 else np.interp(f, [4, 6, 8, 12, 15], [.86, 1.0, .74, .34, .12])
        here = (off < far)
        mine, next_ = here[one], here[two]
        body = np.where(mine, 1.0, np.where(next_, np.clip((.030 - e) / .012, 0, 1), 0)).astype(np.float32)
        wide = .034 * (.55 + .45 * heat) * (1.25 if f < 3 else 1)
        line = np.clip((wide - e) / (wide * .55), 0, 1) * np.maximum(mine, next_)
        flick = .86 + .14 * np.sin(f * 2.1 + off[one] * 9)
        t = np.clip(line * heat * flick * 1.05, 0, 1)
        out = np.concatenate([face[..., :3], body[..., None]], -1).astype(np.float32)
        out = light(out, (255, 66, 8), np.exp(-e / .040) * .55 * heat * mine)
        fire = ramp(t, [(0, (120, 14, 2, 0)), (.18, (176, 28, 4, 200)), (.45, (250, 92, 10, 255)), (.75, (255, 186, 62, 255)), (1, (255, 248, 206, 255))])
        out = over(out, fire)
        halo = blur(np.clip(out[..., 3], 0, 1), 11)
        out = over(paint((n, n), rgb((255, 92, 18)), halo * .62 * heat), out)  # its light on the grass round it
        out[..., 3] *= ss(1.16, 1.08, np.maximum(np.abs(u), np.abs(v))) * (1 if f < 14 else (.7, .4)[f - 14])
        c, w = f % 4, f // 4
        sheet[w * n // 2:(w + 1) * n // 2, c * n // 2:(c + 1) * n // 2] = down(out, 2)
    return sheet


def main():
    rock, flare, lone, creep, sky = primordial()
    one = {"sky_ascended": sky_ascended(), "lightwing": lightwing(True), "lightwing_low": lightwing(False), "rise": rise(),
           "sky_primordial": sky, "basalt": rock, "veins": flare, "veins_sky": lone, "creep": creep, "cinder": cinder()}
    one.update(wing=one["lightwing"], wing_far=one["lightwing"][:, ::-1], magma=magma())  # the far face of a board shows the mirror image
    sheets = {"aura_lightwing": [("wing", 0, 0), ("wing_far", 512, 0)], "aura_magma": [("magma", 0, 0)], "tier_ascend": [("sky_ascended", 0, 0), ("lightwing", 512, 0), ("sky_primordial", 0, 512), ("lightwing_low", 512, 512)],
              "tier_rise": [("rise", 0, 0)], "tier_magma": [("basalt", 0, 0)], "tier_veins": [("creep", 0, 0), ("veins", 0, 512), ("veins_sky", 512, 512)], "tier_cinder": [("cinder", 0, 0)]}
    rects, rows = {}, {}
    for tex, items in sheets.items():
        W, H = (max(o + one[p].shape[k] for p, *at in items for o in [at[1 - k]]) for k in (1, 0))
        a = np.zeros((H, W, 4), np.float32)
        for p, px, py in items:
            h, w = one[p].shape[:2]
            a[py:py + h, px:px + w] = one[p]
            cut = 3 if p.startswith("sky_") else 0
            if tex.startswith("tier_"):
                rects[p] = (tex, px + cut, py + cut, w - 2 * cut, h - 2 * cut, *((4, 2) if p == "creep" else (1, 1)))
            if PIECES:
                Image.fromarray((np.clip(one[p], 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(PIECES / f"{p}.png")
        im, f = Image.fromarray((np.clip(bleed(a), 0, 1) * 255 + .5).astype(np.uint8), "RGBA"), VFX / f"{tex}.png"
        if not f.exists() or Image.open(f).tobytes() != im.tobytes():
            im.save(f, optimize=True)
        print(tex, (W, H), f.stat().st_size // 1024, "KB")
        rows[tex] = {"file": f"{tex}.png", "name": tex, "use": "Pet tiers above Secret (tier_high.py): " + ", ".join(i[0] for i in items) + "."}
    jsonlock.update(str(VFX / "manifest.json"), lambda man: [e for e in man if e["name"] not in rows] + list(rows.values()), [])
    tier_pack.table(rects)


if __name__ == "__main__":
    main()
