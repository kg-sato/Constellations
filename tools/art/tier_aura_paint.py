"""The prints, trails and flame wings the 13 pet tiers wear in the world (src/client/Pets/TierAura.luau), painted with the tools of tools/art/tier_paint.py. Each is one texture of the game.
    python tools/art/tier_aura_paint.py <out folder> [name ...]        default: all; the finished ones go to assets/textures/vfx
The ones that tumble (leaf, feather, splash) are rendered by tools/art/tier_props.py into <out folder>/../r first."""
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier_paint as T  # noqa: E402
from tier_paint import FIRE, TAU, Perlin, blur, disc, flat, grid, hsv, light, over, ramp, rgb, ss  # noqa: E402

save = T.save


SEVEN = [(255, 52, 78), (255, 140, 22), (255, 224, 36), (48, 216, 86), (24, 196, 255), (78, 92, 255), (204, 66, 255)]


def crack():
    """Secret: the ground is glass and it has cracked: the colour has drained out of it, teal light stands in the cracks"""
    n = 2048
    rs = np.random.default_rng(331)
    c = n / 2
    N = 15
    im, tint, body = Image.new("L", (n, n), 0), Image.new("L", (n, n), 128), Image.new("L", (n, n), 0)
    d, dt, db = ImageDraw.Draw(im), ImageDraw.Draw(tint), ImageDraw.Draw(body)
    angs = np.sort((np.arange(N) + rs.uniform(-.40, .40, N)) / N * TAU)
    rays = []
    for a0 in angs:
        pts, r, off = [(c, c)], 0, 0.0
        while r < c * .99:
            r = min(c * .99, r + rs.uniform(90, 260))
            off += rs.normal(0, 26)
            pts.append((c + r * math.cos(a0) - off * math.sin(a0), c + r * math.sin(a0) + off * math.cos(a0)))
        rays.append(pts)

    def at(ray, R):
        for p, q in zip(ray, ray[1:]):
            r0, r1 = math.hypot(p[0] - c, p[1] - c), math.hypot(q[0] - c, q[1] - c)
            if r0 <= R <= r1:
                t = (R - r0) / max(r1 - r0, 1e-6)
                return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        return ray[-1]
    gone = Image.new("L", (n, n), 0)
    for i in range(N):
        A, B = rays[i], rays[(i + 1) % N]
        end = rs.uniform(.70, .97) * c  # the glass ends in broken points, not in a circle
        cuts = [0] + sorted(rs.uniform(120, end * .92, rs.integers(2, 5))) + [end]
        k = 1.0
        for q in range(len(cuts) - 1):
            k1 = rs.uniform(.80, 1.22)
            poly = [at(A, cuts[q]), at(B, cuts[q] * k), at(B, min(cuts[q + 1] * k1, c * .985)), at(A, cuts[q + 1])]
            db.polygon(poly, fill=255)
            dt.polygon(poly, fill=int(np.clip(128 + rs.normal(0, 60), 10, 245)))
            d.line([poly[2], poly[3]], fill=int(rs.uniform(170, 250)), width=int(rs.choice([6, 8, 10])))
            if q >= 2 and rs.random() < .16:
                ImageDraw.Draw(gone).polygon(poly, fill=255)
            k = k1
    for ray in rays:
        for p, q in zip(ray, ray[1:]):
            R = math.hypot(p[0] - c, p[1] - c)
            d.line([p, q], fill=255, width=int(np.interp(R, [0, 300, c], [24, 14, 7])))
        if rs.random() < .7:
            R = rs.uniform(200, 640)
            p = at(ray, R)
            a0 = math.atan2(p[1] - c, p[0] - c) + rs.choice([-1, 1]) * rs.uniform(.4, .9)
            L = rs.uniform(120, 330)
            d.line([p, (p[0] + L * math.cos(a0), p[1] + L * math.sin(a0))], fill=210, width=7)
    f = lambda q: np.asarray(q, np.float32) / 255
    body, gone = blur(f(body), 1.4), blur(f(gone), 1.4)
    crk = blur(f(im), 1.2) * np.clip(blur(f(Image.fromarray((body * 255).astype(np.uint8))), 3) * 1.2, 0, 1)
    t = blur((np.asarray(tint, np.float32) - 128) / 128, 1.0)
    u, v, r, th = disc(n)
    P = Perlin(332)
    fade = ss(1.02, .55, r + .05 * P.fbm(u * 4 + 8, v * 4 + 8, 16, 16, 3))
    a = flat((n, n), (112, 122, 128), body * (.66 + .30 * fade))  # the drained ground
    a[..., :3] = np.clip(a[..., :3] * (1 + .55 * t)[..., None], 0, 1)
    glare = ss(.40, .46, np.abs(((u * .8 + v * .5) * 1.7) % 1 - .5)) * .28 + ss(.30, .33, np.abs(((u * .8 + v * .5) * 1.7 + .22) % 1 - .5) - .12) * .10
    a = light(a, (226, 246, 246), glare * body * (.6 + .8 * np.clip(t, 0, 1)))
    a = over(a, flat((n, n), (1, 10, 16), gone))
    a = light(a, (0, 214, 200), gone * np.clip(1.25 - 1.25 * blur(gone, 30), 0, 1))
    lip = np.clip(blur(gone, 5) * (1 - gone) * 2, 0, 1)
    sh = np.roll(np.roll(crk, 12, 0), 10, 1)
    a = over(a, flat((n, n), (0, 12, 18), np.clip(sh, 0, .9) * body))
    a = light(a, (30, 240, 220), np.clip(blur(crk, 13) * 1.6 + lip * .8, 0, .8))
    a = light(a, (224, 255, 250), np.clip(crk * 1.1, 0, 1))
    rim = np.clip(blur(body, 5) - .5, 0, .5) * 2 * (1 - np.clip(blur(body, 5) - .5, 0, .5) * 2)
    a = light(a, (170, 255, 246), rim * 1.6)
    save("aura_crack", a)


def ring():
    """Cosmic: a planet's ring seen from above: bands of ice with gaps between them, grains that catch the light"""
    n = 2048
    u, v, r, th = disc(n)
    P = Perlin(341)
    prof = np.clip(.60 + .34 * np.sin(r * 88 + 1) + .26 * np.sin(r * 211) + .16 * np.sin(r * 37), 0, 1)
    prof *= ss(.600, .612, r) * ss(.985, .970, r)
    for g, w in ((.715, .010), (.842, .018), (.925, .006)):
        prof *= 1 - .93 * np.exp(-((r - g) / w) ** 2)
    grain = P.fbm(th / TAU * 90 % 90, r * 60, 90, 64, 3)
    a = ramp(np.clip((r - .6) / .38 + .08 * grain, 0, 1), [(0, (86, 214, 255)), (.28, (226, 236, 255)), (.52, (255, 176, 240)), (.78, (196, 96, 255)), (1, (110, 110, 255))])
    a[..., 3] = np.clip(prof * (1.5 + .6 * grain), 0, 1) ** .7
    a[..., :3] = np.clip(a[..., :3] * (.86 + .30 * grain + .30 * (prof > .8))[..., None], 0, 1)
    rs = np.random.default_rng(342)
    m, big = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for i in range(2600):
        q, t = rs.uniform(.61, .975), rs.uniform(0, TAU)
        (big if i < 90 else m)[int((q * math.sin(t) + 1) / 2 * n), int((q * math.cos(t) + 1) / 2 * n)] = rs.uniform(.3, 1)
    a = light(a, (255, 255, 255), np.clip(blur(m, 1.8) * 18, 0, 1) * (prof > .15))
    a = light(a, (255, 255, 255), np.clip(blur(big, 4) * 95, 0, 1))
    save("aura_ring", a)


def paw():
    """Legendary: a paw pressed into the ground in gold leaf, with a bright bevel and a soft light round it"""
    n = 1024
    u, v, r, th = disc(n)
    m = np.zeros((n, n), np.float32)
    f = lambda cx, cy, rx, ry, rot: 1 - np.hypot(((u - cx) * math.cos(rot) + (v - cy) * math.sin(rot)) / rx, (-(u - cx) * math.sin(rot) + (v - cy) * math.cos(rot)) / ry)
    toes = [f(-.44, -.10, .135, .20, -.42), f(-.165, -.40, .145, .215, -.12), f(.165, -.40, .145, .215, .12), f(.44, -.10, .135, .20, .42)]
    pad = np.maximum(f(0, .20, .33, .25, 0), np.maximum(f(-.17, .36, .20, .18, .3), f(.17, .36, .20, .18, -.3)))
    h = np.maximum.reduce(toes + [pad])
    m = ss(-.02, .03, h)
    hgt = np.clip(h, 0, .34) ** .6
    gy, gx = np.gradient(blur(hgt, 5))
    li = np.clip(.5 + (-(gx * .6 + gy * .8)) * 46, 0, 1)
    a = ramp(li, [(0, (166, 74, 6)), (.35, (240, 150, 22)), (.6, (255, 206, 62)), (1, (255, 252, 214))])
    a[..., 3] = m
    glow = blur(m, 46)
    a = over(flat((n, n), (255, 204, 70), np.clip(glow * 1.25, 0, .85) * ss(1, .8, r)), a)
    save("aura_paw", a)


def track():
    """Divine: a wheel's burning rut, for a Trail lying on the ground: hot in the middle, licking out at both sides; it
    repeats along its length. A Trail or Beam runs down its picture, so this and the other strips are turned upright"""
    w, h = 1024, 512
    x, y = grid(w, h)
    P = Perlin(351)
    V = np.abs(y - .5) * 2
    n1, n2, n3 = (P.at(x * k + s * (y > .5), V * q, k, 8, o) for k, q, o, s in ((5, .8, 1, 2.3), (10, 1.7, 2, 1.1), (20, 3.0, 3, .4)))
    U = (x * 5 + V * 1.4)
    n1 = P.at(U % 5 + 0, V * .8 + 2 * (y > .5), 5, 8, 1)
    q = 1.16 - V * (1.75 - 1.0 * n1 - .55 * n2) + .20 * n3
    a = ramp(np.clip(q * .86, 0, 1), FIRE["divine"])
    a[..., 3] *= ss(1, .92, V)
    rim = np.exp(-((V - .30 - .05 * n2) / .055) ** 2) * (.62 + .5 * n3)  # the two edges of the wheel, pressed in and charred
    a = over(a, flat(V.shape, (128, 26, 2), np.clip(rim, 0, 1) * .8))
    save("aura_track", a.transpose(1, 0, 2))


def wing_fb():
    """Mythic: one wing made of fire, eight frames and their mirror image; it grows from its shoulder at the left edge and sweeps up to the right"""
    n = 512
    P = Perlin(361)
    x, y = grid(n)
    # each feather is a tongue of flame along a curve from a point on the wing's arm to its tip
    arm = lambda s: (.05 + .50 * s, .80 - .56 * s ** .8 + .10 * s * s)
    feathers = []
    for i in range(8):
        s = i / 7
        rx, ry = arm(.12 + .88 * s)
        ang = math.radians(-6 + 78 * s ** 1.15)
        L = .34 + .20 * math.sin(math.pi * (.25 + .62 * s))
        tx, ty = min(rx + L * math.cos(ang) + .02, .975), max(ry - L * math.sin(ang), .03)
        cx, cy = rx + .55 * (tx - rx) + .05 * math.sin(ang), ry + .55 * (ty - ry) + .08 * math.cos(ang) + .03
        feathers.append(((rx, ry), (cx, cy), (tx, ty), .085 + .030 * math.sin(math.pi * s)))
    S = np.linspace(0, 1, 28)
    near = []
    for (p0, p1, p2, wd) in feathers:  # for every pixel: how far along the curve and how far beside it
        B = [((1 - s) ** 2 * p0[0] + 2 * s * (1 - s) * p1[0] + s * s * p2[0], (1 - s) ** 2 * p0[1] + 2 * s * (1 - s) * p1[1] + s * s * p2[1]) for s in S]
        best, along, side = np.full(x.shape, 9.0), np.zeros_like(x), np.zeros_like(x)
        for i, (a0, b0) in enumerate(zip(B, B[1:])):
            dx, dy = b0[0] - a0[0], b0[1] - a0[1]
            q = np.clip(((x - a0[0]) * dx + (y - a0[1]) * dy) / (dx * dx + dy * dy), 0, 1)
            ex, ey = x - a0[0] - q * dx, y - a0[1] - q * dy
            D = np.hypot(ex, ey)
            k = D < best
            best = np.where(k, D, best)
            along = np.where(k, (i + q) / (len(B) - 1), along)
            side = np.where(k, np.sign(ex * dy - ey * dx), side)
        near.append((best, along, side, wd))
    sheet = np.zeros((n * 2, n * 2, 4), np.float32)
    for f in range(8):  # the second half of the sheet is the same wing in a mirror, for the far face of the same board
        t = f / 8
        heat = np.zeros_like(x)
        for j, (D, s, side, wd) in enumerate(near):
            wob = .018 * np.sin(TAU * (t + s * 1.1 + j * .21)) * s
            d = np.abs(D * side + wob) / (wd * (1 - s) ** .62 * (1 + .25 * np.sin(math.pi * np.clip(s * 1.4, 0, 1))) + .006)
            n1 = P.at(s * 3.0 - t * 4, d * .9 + j * 2 + 1, 4, 32, 1)
            n2 = P.at(s * 6.0 - t * 8, d * 1.6 + j * 3 + 1, 8, 32, 2)
            q = .90 - d * (.86 - .5 * n1 - .3 * n2) - s ** 2 * (.40 - .5 * n1) + .20 * n2
            heat = np.maximum(heat, q * ss(1.0, .93, s) * ss(.0, .03, s))
        ax, ay = arm(np.linspace(0, 1, 24))
        D = np.full(x.shape, 9.0)
        for a0, b0, a1, b1 in zip(ax, ay, ax[1:], ay[1:]):
            dx, dy = a1 - a0, b1 - b0
            q = np.clip(((x - a0) * dx + (y - b0) * dy) / (dx * dx + dy * dy), 0, 1)
            D = np.minimum(D, np.hypot(x - a0 - q * dx, y - b0 - q * dy))
        heat = np.maximum(heat, 1.10 - D / .055 * (.8 + .3 * P.at(x * 8 - t * 8, y * 8, 8, 16, 4)))
        a = ramp(np.clip(heat, 0, 1), FIRE["mythic"])
        a = over(flat(x.shape, (226, 30, 96), np.clip(blur(np.clip(heat, 0, 1), 15) * .55, 0, .5)), a)
        a[..., 3] *= ss(0, .02, x) * ss(1, .96, x) * ss(0, .03, y) * ss(1, .96, y)
        c, r = f % 4, f // 4
        small = T.down(a, 2)
        sheet[r * n // 2:(r + 1) * n // 2, c * n // 2:(c + 1) * n // 2] = small
        sheet[(r + 2) * n // 2:(r + 3) * n // 2, c * n // 2:(c + 1) * n // 2] = small[:, ::-1]
    save("aura_wing_fb", sheet, 1)


def sun():
    """Divine: the light round the small sun: curled flares, no disc in the middle (the ball is a model)"""
    n = 1024
    u, v, r, th = disc(n)
    P = Perlin(371)
    R0 = .34
    V = np.clip((r - R0) / (1 - R0), 0, 1)
    U = (th / TAU % 1) * 11 + V * 1.3
    n1, n2, n3 = P.at(U % 11, V * .8, 11, 4, 1), P.at((U * 2) % 22, V * 1.5, 22, 4, 2), P.at((U * 4) % 44, V * 2.5, 44, 8, 3)
    q = .98 - V * (1.60 - .75 * n1 - .95 * n2) + .20 * n3
    a = ramp(np.clip(q * .74, 0, .74), FIRE["divine"])  # its white end stays unused: the game's bloom would eat the picture
    a[..., 3] *= ss(1, .88, r)
    g = flat(r.shape, (255, 170, 50), np.clip(np.exp(-(np.clip(r - R0, 0, 1) / .26) ** 1.3) * .62, 0, 1) * ss(1, .85, r))
    save("aura_sun", over(g, a))


def galaxy():
    """Cosmic's pen floor: the spiral of the cards, over a dark disc so that it reads on grass"""
    src = OUT0 / "galaxy.png"
    if not src.exists():
        T.OUT = OUT0
        T.galaxy()
        T.OUT = OUT
    g = np.asarray(Image.open(src).convert("RGBA").resize((1024, 1024), Image.LANCZOS), np.float32) / 255
    u, v, r, th = disc(1024)
    P = Perlin(381)
    a = ramp(np.clip(.5 + .6 * P.fbm(u * 3 + 4, v * 3 + 4, 8, 8, 4), 0, 1), [(0, (8, 2, 30)), (1, (46, 10, 92))])
    a[..., 3] = ss(1.0, .78, r + .07 * P.fbm(u * 5 + 8, v * 5 + 8, 16, 16, 3)) * .94
    save("aura_galaxy", over(a, g), 1)


def aurora():
    """Celestial in flight and round its pool: one curtain of northern light that repeats along its length (down the
    picture); its foot is at the right. Emerald below and magenta above: the corridor is cyan and blue, the lawn is green"""
    w, h = 1024, 512
    x, y = grid(w, h)
    P = Perlin(391)
    ray = P.fbm(x * 26, y * 0 + .5, 26, 2, 3)
    band = P.fbm(x * 6, y * .6 + .5, 6, 2, 3)
    tall = P.fbm(x * 9, y * 0 + 3.5, 9, 2, 2)
    t = (1 - y) / np.clip(.84 + .55 * tall + .30 * ray, .5, 1)  # every ray has its own height, else the colours lie in stripes
    b = np.clip(.92 + .75 * ray + .6 * band, .22, 1.3)
    a = ramp(np.clip(t, 0, 1), [(0, (60, 236, 170, 0)), (.04, (206, 255, 220, 255)), (.11, (24, 236, 132, 255)), (.30, (10, 206, 152, 240)), (.42, (60, 130, 236, 225)), (.56, (142, 62, 255, 220)), (.76, (240, 44, 226, 165)), (.90, (255, 60, 190, 60)), (1, (255, 60, 190, 0))])
    a[..., 3] = np.clip(a[..., 3] * b, 0, 1)
    save("aura_aurora", a.transpose(1, 0, 2))


def shaft():
    """Legendary: sunlight through clouds, bars of light side by side, each with one hard and one soft edge and a golden rim,
    so that they show on the bright lawn too; they run down the picture, which repeats"""
    w, h = 512, 1024
    x, y = grid(w, h)
    P = Perlin(417)
    a = flat(x.shape, (255, 176, 30), .16 * ss(0, .3, x) * ss(1, .7, x))
    for i, (c, wd, s) in enumerate([(.09, .016, .5), (.19, .042, .75), (.345, .082, 1.0), (.545, .055, .85), (.68, .022, .6), (.79, .050, .75), (.91, .016, .5)]):
        q = (x - c + .006 * P.fbm(x * 0 + .5, y * 2, 2, 2, 2)) / wd  # -1 its hard edge .. 1 its soft one
        long = .80 + .75 * P.fbm(x * 0 + i * 3 + .5, y * 3, 32, 3, 2)
        a = over(a, flat(x.shape, (255, 140, 0), np.clip(ss(-1.35, -1, q) * ss(1.5, .7, q) * .5 * s * long, 0, 1)))
        bar = ramp(np.clip((q + 1) / 2, 0, 1), [(0, (255, 238, 150)), (.35, (255, 208, 70)), (1, (255, 168, 20))])
        bar[..., 3] = np.clip(ss(-1.04, -.90, q) * ss(1.25, -.1, q) * s * long, 0, 1)
        a = over(a, bar)
    save("aura_shaft", a)


def strips():
    """white and coloured strips for Beams and Trails, which run down their picture: a shaft of light (ray), wind (ribbon),
    lightning with a dark edge so that it shows on a bright sky (bolt), a rainbow's road (bow)"""
    w, h = 256, 512
    x, y = grid(w, h)
    P = Perlin(401)
    d = np.abs(x - .5) * 2
    fine = P.fbm(x * 9, y * 2, 9, 2, 3)
    save("aura_ray", flat(x.shape, (255, 255, 255), np.clip((np.exp(-(d / .42) ** 2) * .75 + np.exp(-(d / .13) ** 2) * .35) * (1 + .55 * fine), 0, 1) * ss(1, .72, d)))
    rs = np.random.default_rng(402)
    m = np.zeros_like(x)
    for i in range(7):
        c, wd = rs.uniform(.16, .84), rs.uniform(.012, .05)
        c = c + .05 * np.sin(TAU * (y + rs.random())) + .02 * np.sin(TAU * (2 * y + rs.random()))
        m = np.maximum(m, np.exp(-((x - c) / wd) ** 2) * (.55 + .45 * np.sin(TAU * (y * rs.integers(1, 3) + rs.random()))))
    save("aura_ribbon", flat(x.shape, (255, 255, 255), np.clip(m + .22 * np.exp(-(d / .6) ** 2), 0, 1) * ss(1, .8, d)))
    S = 4
    im, br = Image.new("L", (w * S, h * S), 0), Image.new("L", (w * S, h * S), 0)
    pts, k = [(.5, -.04)], 0
    for q in np.linspace(.07, .93, 9):
        k = 1 - 2 * (len(pts) % 2)
        pts.append((.5 + k * rs.uniform(.07, .19), q))
    pts.append((.5, 1.04))
    P2 = [(px * w * S, py * h * S) for px, py in pts]
    ImageDraw.Draw(im).line(P2, fill=255, width=24 * S, joint="curve")
    for i in (2, 5, 7):
        p = P2[i]
        s = 1 if pts[i][0] > .5 else -1
        ImageDraw.Draw(br).line([p, (p[0] + s * 26 * S, p[1] + 26 * S), (p[0] + s * 38 * S, p[1] + 58 * S)], fill=255, width=13 * S, joint="curve")
    core = np.maximum(np.asarray(im.resize((w, h), Image.LANCZOS), np.float32), np.asarray(br.resize((w, h), Image.LANCZOS), np.float32)) / 255
    wide = np.clip(blur(core, 5.0) * 3.0, 0, 1)
    a = flat(x.shape, (84, 18, 190), np.clip(blur(core, 10) * 3.0, 0, .95))
    a = over(a, flat(x.shape, (170, 84, 255), wide))
    save("aura_bolt", over(a, flat(x.shape, (252, 244, 255), np.clip(blur(core, 1.2) * 1.15, 0, 1))))
    t = np.clip((x - .06) / .88, 0, .9999) * 7
    b, f = np.floor(t).astype(int), t % 1
    col = np.array(SEVEN, np.float32)[b] / 255
    col = col + (.30 * ss(.45, 0, f) - .10 * ss(.6, 1, f))[..., None]
    col = np.clip(col + (.20 * np.clip(P.fbm(x * 4, y * 3, 4, 3, 3), 0, 1))[..., None], 0, 1)
    a = np.concatenate([col, (ss(.03, .07, x) * ss(.97, .93, x))[..., None]], -1).astype(np.float32)
    m = np.zeros((h, w), np.float32)
    for i in range(26):
        m[rs.integers(0, h), rs.integers(20, w - 20)] = rs.uniform(.5, 1)
    from scipy.ndimage import gaussian_filter as g
    a = light(a, (255, 255, 255), np.clip(g(m, 1.5, mode="wrap") * 16 + g(m, (6, .8), mode="wrap") * 26 + g(m, (.8, 6), mode="wrap") * 26, 0, 1))
    save("aura_bow", a)


def flame_fb():
    """one tongue of Mythic's fire, sixteen frames that loop: a dark crimson edge, so it stands out on a bright lawn too"""
    n = 512
    sheet = np.zeros((n * 2, n * 2, 4), np.float32)
    P = Perlin(61)
    x, y = grid(n)
    v = 1 - y
    for f in range(16):
        t = f / 16
        X, Y = x * 3 + .4 * np.sin(TAU * (v - t)), (v * 2.6 - t * 4) % 4
        mid = .5 + .13 * v * np.sin(TAU * (v * .9 - t)) + .05 * v * P.at(X * 0 + 1.5, Y, 4, 4)
        low, high = np.sqrt(np.clip(1 - ((v - .30) / .27) ** 2, 0, 1)), np.clip(1 - (v - .30) / .68, 0, 1) ** 1.15
        half = .30 * np.where(v < .30, low, high) + 1e-4
        d = np.abs(x - mid) / half
        q = 1.02 - d ** 1.35 + (.55 * P.fbm(X, Y, 4, 4, 3) - .10) * ss(.12, .7, v) - .25 * ss(.45, 1, v)
        a = ramp(np.clip(q, 0, 1), FIRE["mythic"])
        a[..., 3] *= ss(.02, .07, v) * ss(.99, .93, v) * (half > 2e-4)
        sheet[f // 4 * n // 2:(f // 4 + 1) * n // 2, f % 4 * n // 2:(f % 4 + 1) * n // 2] = T.down(a, 2)
    save("aura_flame_fb", sheet, 1)


def books():
    """flipbooks of 4 x 4 from the rendered poses: a leaf turning over (green, gold), a feather rocking, a crown of water, dust"""
    for name, files in (("aura_leaf_fb", [f"leaf0_{i % 8}" for i in range(16)]), ("aura_leafgold_fb", [f"leaf1_{i % 8}" for i in range(16)]),
                        ("aura_feather_fb", [f"feather_{i if i < 8 else 15 - i}" for i in range(16)]), ("aura_splash_fb", [f"splash_{i}" for i in range(16)]), ("aura_puff_fb", [f"puff_{i}" for i in range(16)])):
        sheet = Image.new("RGBA", (1024, 1024))
        for i, f in enumerate(files):
            im = Image.open(OUT0 / f"{f}.png").convert("RGBA").resize((248, 248), Image.LANCZOS)  # a free edge, so no frame shows its neighbour
            sheet.paste(im, (i % 4 * 256 + 4, i // 4 * 256 + 4))
        save(name, np.asarray(sheet, np.float32) / 255, 1)


def funnel():
    """Epic: a whirlwind on the grass, seen a little from above, so one looks into its mouth: the wall behind first, then the
    wall in front, each with the same strands wound round it. The strands repeat after half a turn, and sixteen frames are
    half a turn. Its foot stands four pixels over the frame's edge (TierAura puts it on the ground by that)"""
    n, tilt = 512, .36
    P, Q = Perlin(391), Perlin(392)
    x, y = grid(n)
    sheet = np.zeros((n * 2, n * 2, 4), np.float32)
    foot, top = 1 - 8 / n, .165  # the middle of the foot and of the mouth, from the frame's upper edge
    X, V = (x - .5), (foot - y) / (foot - top)  # V: 0 foot .. 1 mouth
    for f in range(16):
        w = f / 16 * TAU
        cx = lambda t: .030 * np.sin(t * 5.2 + w) * (1 - .55 * t) * ss(0, .25, t)
        rad = lambda t: .018 + .050 * np.clip(t, 0, 1.2) + .262 * np.clip(t, 0, 1.2) ** 2.3 + .008 * np.sin(t * 19 - 2 * w)
        out = np.zeros((n, n, 4), np.float32)
        # the dust it lifts at its foot
        d = Q.fbm((x * 4 + f / 16 * 4) % 4, y * 4, 4, 8, 4)
        sk = np.exp(-((X / .15) ** 2 + ((y - foot + .022) / .030) ** 2)) * ss(-.25, .35, d + .25)
        out = over(out, flat((n, n), (120, 86, 190), sk * .75 * ss(1.0, .985, y)))
        for side in (1, -1):  # the wall behind (seen through the mouth), the wall in front
            t = np.clip(V, 0, 1)
            for _ in range(14):
                r = rad(t)
                q = np.sqrt(np.clip(1 - ((X - cx(t)) / r) ** 2, 0, 1))
                t = np.clip(V - side * r * tilt * q / (foot - top), -.05, 1.1)
            r = rad(t)
            a = (X - cx(t)) / r
            on = ss(1.0, .93, np.abs(a)) * ss(-.012, .012, t)
            phi = np.arcsin(np.clip(a, -1, 1)) if side < 0 else math.pi - np.arcsin(np.clip(a, -1, 1))
            U = (phi / TAU * 2 + 5.2 * np.clip(1 - t, 0, 1) ** 1.5 + 1.2 * t - f / 16) % 1  # two halves alike, wound tighter toward the foot
            band = P.fbm(U * 3, t * 5, 3, 8, 3) * .5 + P.at(U * 6 % 6, t * 9, 6, 16, 1) * .42
            fine = P.at(U * 14 % 14, t * 13, 14, 16, 2)
            q = np.clip(.5 + .75 * band + .22 * fine, 0, 1)
            # its rim is torn: long rags stand up from it and are carried round with it
            rag = P.fbm(U * 4, t * 2 + 3, 4, 8, 3)
            on *= ss(1.03, .97, t + .16 * np.clip(rag + .12, 0, 1))
            hole = ss(.10, .30, q + .55 * (1 - ss(.55, 1.0, t)))  # the wall opens in slits toward the mouth
            if side > 0:
                c = ramp(q * (.35 + .65 * ss(.45, 1.0, t)), [(0, (22, 4, 52)), (.4, (52, 16, 108)), (.7, (98, 48, 178)), (1, (160, 112, 238))])  # darker down in its throat
                c[..., 3] = on * .94
            else:
                edge = np.abs(a) ** 3
                c = ramp(np.clip(q * (1 - .42 * edge) + .10 * (-a), 0, 1), [(0, (58, 16, 120)), (.34, (108, 48, 200)), (.6, (164, 104, 246)), (.82, (214, 176, 255)), (1, (250, 240, 255))])
                c[..., 3] = on * (.30 + .70 * hole)
                c = over(c, flat((n, n), (44, 10, 96), ss(.80, .99, np.abs(a)) * on * .8))  # a dark outline: the lawn is nearly white
            out = over(out, c)
        # scraps it has torn loose circle with it, before it and behind it
        for i in range(12):
            t = .30 + .72 * ((i * .618) % 1)
            g = i * 2.399 + w * (1 if i % 2 else 2)
            r = float(rad(np.float32(t))) + .035 + .03 * (i % 3)
            px, py = .5 + float(cx(np.float32(t))) + math.sin(g) * r, foot - t * (foot - top) + math.cos(g) * r * tilt
            s = .0075 + .0045 * (i % 3)
            dd = np.abs((x - px) * .8 + (y - py) * .6) / s + np.abs((y - py) * .8 - (x - px) * .6) / (s * .62)
            col = (196, 150, 255) if math.cos(g) > 0 else (84, 40, 150)
            if math.cos(g) > 0 or abs(px - .5 - float(cx(np.float32(t)))) > float(rad(np.float32(t))):
                out = over(out, flat((n, n), (50, 14, 104), ss(1.7, 1.2, dd)))
                out = over(out, flat((n, n), col, ss(1.1, .8, dd)))
        out[..., 3] *= ss(0, .012, y) * ss(0, .015, x) * ss(1, .985, x)
        sheet[f // 4 * n // 2:(f // 4 + 1) * n // 2, f % 4 * n // 2:(f % 4 + 1) * n // 2] = T.down(out, 2)
    save("aura_funnel_fb", sheet, 1)


def rift():
    """Secret: the world breaks along the pet's walk: one jagged crack, sixteen frames once. It runs out from its middle,
    stands open on the dark behind the world, and closes. It lies along the picture's height, the way the pet walks"""
    n = 512
    rs = np.random.default_rng(371)
    main = [(0.03, -.93), (-.09, -.66), (.08, -.44), (-.05, -.20), (.10, .02), (-.08, .24), (.05, .47), (-.06, .70), (.02, .93)]
    lines = [(main, 1.0)]
    for i, side in ((1, -1), (2, 1), (3, -1), (5, -1), (6, 1), (7, -1)):  # short arms, none further out than a third of its length
        x, y = main[i]
        up = 1 if y > 0 else -1  # away from its middle, as glass breaks
        a = (x + side * rs.uniform(.12, .17), y + up * rs.uniform(.05, .12))
        lines.append(([(x, y), a, (a[0] + side * rs.uniform(.05, .13), a[1] + up * rs.uniform(.08, .16))], .55))
    u, v, r, _ = disc(n)
    sheet = np.zeros((n * 2, n * 2, 4), np.float32)
    for f in range(16):
        far = (.30, .62, .86, 1.0)[f] if f < 4 else 1.0
        open_ = (.35, .7, .95, 1.1)[f] if f < 4 else 1.0 + .06 * math.sin(f * 1.9) if f < 12 else (.72, .42, .18, .06)[f - 12]
        sd = np.full((n, n), 9.0, np.float32)
        for pts, k in lines:
            for p, q in zip(pts, pts[1:]):
                p, q = np.array(p), np.array(q)
                d = q - p
                t = np.clip(((u - p[0]) * d[0] + (v - p[1]) * d[1]) / (d @ d), 0, 1)
                x, y = p[0] + d[0] * t, p[1] + d[1] * t
                w = .088 * k * open_ * np.clip(1 - (np.abs(y) / (.97 * far)) ** 2.2, 0, 1) * (1 - .75 * (k < 1) * np.clip(np.abs(x) / .36, 0, 1))
                sd = np.minimum(sd, np.where(w > 0, np.hypot(u - x, v - y) - w, 9))
        g = np.clip(open_, 0, 1)
        a = flat((n, n), (0, 150, 150), np.exp(-np.clip(sd, 0, 9) / .055) * .55 * (sd < 5))
        a = over(a, flat((n, n), (0, 40, 52), ss(.036, .022, sd)))  # a dark edge: the lawn is nearly white
        a = over(a, flat((n, n), (56, 255, 228), ss(.020, .008, sd)))
        a = over(a, flat((n, n), (2, 14, 26), ss(-.004, -.016, sd)))
        run = np.exp(-(((v * .5 + .5 - f / 16 * 1.6) % 1 - .5) / .10) ** 2)  # light runs through the depth
        a = over(a, flat((n, n), (20, 170, 176), ss(-.014, -.05, sd) * run * .8))
        a[..., 3] *= ss(1.0, .96, np.maximum(np.abs(u), np.abs(v))) * (.35 + .65 * g)
        sheet[f // 4 * n // 2:(f // 4 + 1) * n // 2, f % 4 * n // 2:(f % 4 + 1) * n // 2] = T.down(a, 2)
    save("aura_rift", sheet, 1)


def puddle():
    """Rare: what a splash leaves on the grass, four of them: water with fingers and stray drops, never round"""
    n = 1024
    sheet = np.zeros((n, n, 4), np.float32)
    for f in range(4):
        rs, P = np.random.default_rng(380 + f), Perlin(380 + f)
        u, v, r, th = disc(n)
        turn = rs.uniform(0, TAU)
        x, y = u * math.cos(turn) + v * math.sin(turn), (v * math.cos(turn) - u * math.sin(turn)) * 1.45
        h = .44 - np.hypot(x, y) + .34 * P.fbm(u * 1.6 + 4, v * 1.6 + 4, 8, 8, 3)
        for i in range(20):  # short tongues and stray drops thrown outward
            a0, w = rs.uniform(0, TAU), rs.uniform(.022, .062)
            c, d = math.cos(a0), math.sin(a0)
            q = rs.uniform(.40, .60) if i < 7 else rs.uniform(.52, .88)
            t = np.clip(u * c + v * d, q - .30 if i < 7 else q - w * .8, q)
            h = np.maximum(h, w * (1 - .5 * (i < 7) * (q - t) / .30) - np.hypot(u - t * c, v - t * d))
        m = ss(-.006, .008, h)
        a = ramp(np.clip(h / .30, 0, 1), [(0, (8, 66, 196)), (.16, (30, 116, 240)), (.5, (70, 164, 255)), (1, (120, 200, 255))])
        a[..., 3] = m * .92
        gy, gx = np.gradient(blur(np.clip(h, -.02, .16), 7))
        a = light(a, (240, 250, 255), np.clip((-(gx * .6 + gy * .8)) * 260 - .35, 0, 1) * m * .95)
        a[..., 3] *= ss(1.0, .95, np.maximum(np.abs(u), np.abs(v)))
        sheet[f // 2 * n // 2:(f // 2 + 1) * n // 2, f % 2 * n // 2:(f % 2 + 1) * n // 2] = T.down(a, 2)
    save("aura_puddle", sheet, 1)


USE = dict(crack="Secret: the sky over a pen breaks", rift="Secret: a crack along its walk, 4x4 once", puddle="Rare: water on the grass, 2x2 to pick from", ring="Cosmic: a planet's ring from above", paw="Legendary: a gold paw print", track="Divine: a wheel's burning rut (Trail)",
           wing_fb="Mythic: a wing of fire, 4x4 frames", sun="Divine: the small sun's flares", galaxy="Cosmic: what opens in the sky over a pen", aurora="Celestial: a curtain of northern light (Beam, Trail)", ray="a shaft of light (Beam)", shaft="Legendary: bars of sunlight (Beam)", ribbon="a ribbon of wind (Trail)", bolt="Epic: lightning with a dark edge (Beam)", bow="Supreme: a rainbow's road (Trail)", leaf_fb="Uncommon: a leaf turning over, 4x4",
           leafgold_fb="Uncommon: a gold leaf turning over, 4x4", feather_fb="Sacred, Common: a feather rocking, 4x4", splash_fb="Rare: a crown of water, 4x4 once", funnel_fb="Epic: a whirlwind, 4x4", puff_fb="Common: a cloud of dust, 4x4 once", flame_fb="Mythic: a tongue of fire, 4x4")



def install():
    """puts the finished pictures where the game's uploader looks for them (tools/vfx_upload.py), and lists them there"""
    vfx = pathlib.Path(__file__).resolve().parents[2] / "assets" / "textures" / "vfx"
    man = json.loads((vfx / "manifest.json").read_text(encoding="utf-8"))
    known, new = {e["name"] for e in man}, []
    for k, use in {f"aura_{k}": t for k, t in USE.items()}.items():
        src, dst = OUT / f"{k}.png", vfx / f"{k}.png"
        if src.exists() and not (dst.exists() and dst.read_bytes() == src.read_bytes()):
            dst.write_bytes(src.read_bytes())
            new.append(k)
        if src.exists() and k not in known:
            man.append({"file": f"{k}.png", "name": k, "use": f"Pet tiers in the world. {use}."})
    (vfx / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print("python tools/vfx_upload.py", *new)


ALL = dict(books=books, funnel=funnel, crack=crack, rift=rift, puddle=puddle, ring=ring, paw=paw, track=track, wing_fb=wing_fb, flame_fb=flame_fb, sun=sun, galaxy=galaxy, aurora=aurora, shaft=shaft, strips=strips)
if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    OUT0 = OUT.parent / "r"
    T.OUT = OUT
    for nm in (sys.argv[2:] or ALL):
        ALL[nm]()
    install()
