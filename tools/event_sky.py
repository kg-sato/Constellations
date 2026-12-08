"""Paint the Major Sky Event skyboxes (REF-022 Solar, REF-023 Zeus Storm, REF-024 Eclipse) as seamless cube faces.

  python tools/event_sky.py <out_dir> [Solar|Storm|Eclipse ...] [--size 1024]

Every pixel is coloured from its 3D view direction, so the six faces meet without seams. The hero (the sun, the
black sun, the brightest storm glow) sits up the flight path: azimuth -Z, 25 degrees above the horizon, on the Ft
face. Writes <Event>_<Bk|Dn|Ft|Lf|Rt|Up>.png plus <Event>_sheet.png (a cross layout to check by eye)."""
import sys, math, pathlib
import numpy as np
from PIL import Image

FACES = ("Bk", "Dn", "Ft", "Lf", "Rt", "Up")
HERO = np.array([0.0, math.tan(math.radians(25)), -1.0])
HERO /= np.linalg.norm(HERO)


def face_dirs(face, n):
    """Unit view directions for an n x n face, rows top to bottom. Measured in Studio 2026-12-07 with labelled debug
    faces: Ft is the -Z wall, Bk +Z, Rt the -X wall and Lf the +X wall (seen from inside, images upright and not
    mirrored); the Up image's top edge points to +X and its right edge to -Z. Dn was not measured, so every event
    keeps Dn content symmetric around the vertical."""
    c = (np.arange(n) + 0.5) / n * 2 - 1
    u, v = np.meshgrid(c, c)  # u right, v down
    one = np.ones_like(u)
    d = {
        "Ft": (u, -v, -one),
        "Bk": (-u, -v, one),
        "Rt": (-one, -v, -u),
        "Lf": (one, -v, u),
        "Up": (-v, one, -u),
        "Dn": (u, -one, -v),
    }[face]
    d = np.stack(d, axis=-1)
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def lattice(seed):
    return np.random.default_rng(seed).random((64, 64, 64))


def value_noise(p, table):
    """Trilinear value noise, tiled every 64 lattice cells; p is (..., 3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * table[(i[..., 0] + dx) % 64, (i[..., 1] + dy) % 64, (i[..., 2] + dz) % 64]
    return out


def fbm(p, table, octaves=5):
    total, amp, norm = 0, 0.5, 0
    for _ in range(octaves):
        total = total + amp * value_noise(p, table)
        norm += amp
        p = p * 2.03 + 17.1
        amp *= 0.5
    return total / norm


def ramp(x, stops):
    """Piecewise-linear colour ramp: stops = [(x, (r, g, b)), ...] with x ascending."""
    xs = np.array([s[0] for s in stops], dtype=float)
    cols = np.array([s[1] for s in stops], dtype=float)
    return np.stack([np.interp(x, xs, cols[:, k]) for k in range(3)], axis=-1)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def stars(d, seed, density):
    """Sparse white dots from a hashed direction grid (stable across faces)."""
    q = np.floor(d * 340).astype(np.int64)
    h = (q[..., 0] * 73856093) ^ (q[..., 1] * 19349663) ^ (q[..., 2] * 83492791) ^ seed
    h = (h & 0xFFFFFF) / float(0xFFFFFF)
    return (h < density).astype(float) * (0.55 + 0.45 * ((h * 7919) % 1.0))


def clouds(d, table, scale, lo, hi):
    n = fbm(d * scale + 3.0, table)
    return smooth(lo, hi, n)


def tangent_shift(d, v, amount):
    """Directions nudged `amount` radians toward world vector v (along the sphere)."""
    t = v - (d @ v)[..., None] * d
    t /= np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-6)
    out = d + t * amount
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


def bank_field(d, banks, seed, k=18.0):
    """Smooth union (log-sum-exp) of round puffs clustered into banks: (azimuth from -Z toward +X, elevation, puffs,
    spread, puff radius) in degrees. > 0 inside a cloud."""
    rng = np.random.default_rng(seed)
    acc = np.zeros(d.shape[:-1])
    for az, el, n, spread, rad in banks:
        for _ in range(n + 5):
            a_ = math.radians(az + rng.uniform(-spread, spread) * 1.3)
            e_ = math.radians(el + rng.uniform(-spread, spread) * 0.45)
            g = np.array([math.sin(a_) * math.cos(e_), math.sin(e_), -math.cos(a_) * math.cos(e_)])
            r = math.radians(rad * rng.uniform(0.45, 1.2))
            c = math.cos(r)
            acc += np.exp(np.maximum((d @ g - c) / (1 - c), -6.0) * k)
    return np.log(acc + 1e-12) / k


def cloud_shade(d, banks, seed, detail=0.0, with_field=False):
    """Soft coverage and top light for a cloud layer: lit = how clear the sky is a little above each point (the field
    3 degrees up), so tops and bumps catch the light and bases fall into shade, with no hard bands."""
    f = bank_field(d, banks, seed) + detail
    fu = bank_field(tangent_shift(d, np.array([0.0, 1.0, 0.0]), 0.055), banks, seed) + detail
    alpha = smooth(-0.01, 0.04, f)
    lit = 1 - smooth(-0.04, 0.32, fu)
    return (alpha, lit, f) if with_field else (alpha, lit)


def puff_clouds(d, banks, seed, glow, cyan, noise, haze, sky):
    """Toon cumulus banks drawn puff by puff (painter's order: high puffs first, low ones in front), each shaded as a
    sphere lit from above: bright top, violet body, dark base, a cyan-violet rim where it faces a glow. Overlapping
    puffs separate by their own light and shade, so a bank reads as stacked volumes, not one flat sticker."""
    rng = np.random.default_rng(seed)
    puffs = []
    for az, el, n, spread, rad in banks:
        for _ in range(n + 5):
            a_ = math.radians(az + rng.uniform(-spread, spread) * 1.3)
            e_ = math.radians(el + rng.uniform(-spread, spread) * 0.45)
            puffs.append((e_, a_, math.radians(rad * rng.uniform(0.45, 1.2))))
    puffs.sort(key=lambda t: -t[0])
    col = sky.copy()
    up = np.array([0.0, 1.0, 0.0])
    dark, mid, top = np.array([26.0, 14, 64]), np.array([72.0, 54, 162]), np.array([166.0, 150, 240])
    for e_, a_, r in puffs:
        g = np.array([math.sin(a_) * math.cos(e_), math.sin(e_), -math.cos(a_) * math.cos(e_)])
        cosd = d @ g
        m = cosd > math.cos(r * 1.15)
        if not m.any():
            continue
        dm = d[m]
        e2 = up - g * (g @ up)
        e2 /= np.linalg.norm(e2)
        e1 = np.cross(e2, g)
        sr = math.sin(r)
        px, py = (dm @ e1) / sr, (dm @ e2) / sr
        rr = np.sqrt(px * px + py * py) * (1 + 0.18 * (noise[m] - 0.5))
        z = np.sqrt(np.clip(1 - rr * rr, 0, 1))
        a = smooth(1.0, 0.9, rr)
        lit = np.clip(0.34 + 0.52 * py + 0.22 * z, 0, 1)
        c = np.where(lit[..., None] < 0.5, mid * 0 + dark + (mid - dark) * (lit[..., None] / 0.5),
                     mid + (top - mid) * ((lit[..., None] - 0.5) / 0.5))
        rim = smooth(0.72, 0.98, rr) * (0.25 + 1.6 * glow[m]) * (0.35 + 0.65 * np.clip(py + 0.6, 0, 1))
        rim_col = np.array([200.0, 146, 255]) + (np.array([130.0, 236, 255]) - np.array([200.0, 146, 255])) * cyan[m][..., None]
        c = c + (rim_col - c) * np.clip(rim, 0, 1)[..., None]
        c = c + (sky[m] - c) * haze
        col[m] = col[m] + (c - col[m]) * a[..., None]
    return col


def paint(event, d):
    elev = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    ang = np.degrees(np.arccos(np.clip(d @ HERO, -1, 1)))  # angle from the hero direction
    zero = np.zeros(elev.shape + (3,))
    if event == "Eclipse":
        # Day 2 P6: the black sun sits lower and off to the right (it was dead ahead at 25 deg: out of frame from the
        # hub floor, then hidden behind the hub gate) and a glowing
        # nebula ring wraps the whole horizon, so the eclipse reads from the hub spawn as well as in flight
        az, el = math.radians(32), math.radians(18)  # right of the hub gate as seen from spawn, still in the flight view
        hero = np.array([math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)])
        ang = np.degrees(np.arccos(np.clip(d @ hero, -1, 1)))
        col = ramp(elev, [(-90, (60, 18, 84)), (-5, (130, 50, 160)), (0, (205, 90, 200)), (12, (130, 44, 176)),
                          (35, (64, 18, 112)), (90, (20, 6, 44))])
        s = stars(d, 11, 0.0016) * smooth(5, 30, elev)
        col = col + s[..., None] * 255
        wisp = fbm(d * np.array([2.2, 9.0, 2.2]) + 4.0, lattice(5))
        band = np.exp(-((elev - 3.0) / 5.5) ** 2) * (0.55 + 0.9 * smooth(0.42, 0.72, wisp))
        az = np.arctan2(d[..., 0], -d[..., 2])
        hue = 0.5 + 0.5 * np.sin(az * 2.0 + 1.3)
        ring_col = mix(zero + np.array([255.0, 96, 220]), zero + np.array([120.0, 170, 255]), hue * 0.6)
        col = mix(col, ring_col, np.clip(band, 0, 1) * 0.85)
        col = col + (np.exp(-((elev - 2.0) / 1.6) ** 2) * 0.35)[..., None] * np.array([255.0, 200, 255])
        r0 = 10.0  # angular radius of the black sun
        halo = np.exp(-np.maximum(ang - r0, 0) / 5.0) * (ang > r0)
        col = col + halo[..., None] * np.array([255.0, 90, 235]) * 1.0
        rim = np.exp(-((ang - r0 - 0.15) / 0.5) ** 2)
        col = mix(col, np.array([255.0, 235, 255]), rim)
        col = mix(col, np.array([10.0, 2, 18]), smooth(r0 + 0.05, r0 - 0.2, ang))
    elif event == "Solar":
        # Day 2 P6: a soft golden-hour sky (no orange wall below the horizon): pale gold haze low down, warm gold at
        # the horizon, cooling to a soft lavender-blue overhead, with distant sunlit cloud banks along the horizon
        col = ramp(elev, [(-90, (226, 200, 168)), (-6, (246, 222, 182)), (0, (255, 236, 198)), (8, (255, 222, 166)),
                          (30, (236, 206, 182)), (60, (178, 186, 222)), (90, (150, 166, 214))])
        banks = ((-40, 4, 10, 14, 5.5), (35, 5, 10, 14, 5.5), (100, 3, 9, 16, 5.0), (180, 4, 10, 18, 5.5),
                 (-100, 3, 9, 16, 5.0), (0, 1, 8, 10, 4.5))
        a_, lit = cloud_shade(d, banks, 31, 0.0)
        a_ = a_ * smooth(-14, -2, elev)
        sunward = np.exp(-ang / 40)
        ccol = mix(zero + np.array([242.0, 198, 150]), zero + np.array([255.0, 242, 214]), np.clip(lit + 0.35 * sunward, 0, 1))
        col = mix(col, mix(ccol, col, np.full(elev.shape, 0.25)), a_)
        up_v = np.array([0.0, 1.0, 0.0])
        ax = np.cross(HERO, up_v)
        ax /= np.linalg.norm(ax)
        ay = np.cross(ax, HERO)
        phi = np.arctan2(d @ ay, d @ ax)
        rays = (0.5 + 0.5 * np.cos(phi * 14)) ** 10 * np.exp(-ang / 26) * smooth(2, 6, ang) * smooth(-10, 5, elev)
        col = col + rays[..., None] * np.array([255.0, 232, 180]) * 0.35
        col = col + (np.exp(-ang / 30) * 0.35 + np.exp(-ang / 8) * 0.6)[..., None] * np.array([255.0, 222, 160])
        col = mix(col, np.array([255.0, 252, 238]), smooth(3.6, 2.6, ang))
    elif event == "Storm":
        # v4 (Day 2 P6): layered cumulus banks with depth: a hazy far layer low on the horizon and a near layer above,
        # each softly shaded (dark base, violet body, top light) with a cyan-violet rim on the side facing the glows;
        # soft edges, no outline bands
        col = ramp(elev, [(-90, (20, 8, 45)), (-5, (45, 20, 95)), (0, (70, 36, 140)), (20, (48, 22, 105)),
                          (90, (18, 8, 45))])
        glow = np.zeros(elev.shape)
        for gdir, r in ((HERO, 14.0), ((-0.55, 0.35, -0.75), 9.0), ((0.6, 0.3, -0.75), 9.0), ((-0.9, 0.25, 0.3), 8.0),
                        ((0.85, 0.3, 0.45), 8.0), ((0.1, 0.35, 0.95), 9.0)):
            g = np.array(gdir, dtype=float)
            g /= np.linalg.norm(g)
            a = np.degrees(np.arccos(np.clip(d @ g, -1, 1)))
            glow = np.maximum(glow, np.exp(-a / r))
        cyan = smooth(0.12, 0.55, glow)
        noise = fbm(d * 14.0 + 2.0, lattice(9), 3)
        low = col.copy()
        col = puff_clouds(d, ((95, 4, 10, 16, 5.0), (180, 5, 11, 18, 5.5), (-95, 3, 10, 16, 5.0), (2, 1, 12, 14, 4.8),
                              (-50, 5, 9, 12, 4.6), (50, 5, 9, 12, 4.6)), 41, glow, cyan, noise, 0.45, col)
        col = puff_clouds(d, ((-38, 15, 18, 13, 8.5), (34, 18, 18, 13, 8.5), (140, 26, 12, 13, 7.5),
                              (-150, 24, 12, 13, 7.5), (-5, 38, 9, 10, 6.5), (90, 13, 12, 14, 7.5),
                              (-90, 11, 12, 14, 7.5), (180, 10, 12, 16, 7.5)), 23, glow, cyan, noise, 0.0, col)
        col = mix(low, col, smooth(-15, -3, elev))  # nothing below the horizon haze
        col = col + (glow ** 2 * 0.12)[..., None] * np.array([90.0, 228, 255])
    else:
        raise SystemExit("unknown event " + event)
    return np.clip(col, 0, 255).astype(np.uint8)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    size = 1024
    if "--size" in sys.argv:
        size = int(sys.argv[sys.argv.index("--size") + 1])
        args = [a for a in args if a != str(size)]
    out = pathlib.Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    events = args[1:] or ["Solar", "Storm", "Eclipse"]
    for ev in events:
        imgs = {}
        for f in FACES:
            imgs[f] = Image.fromarray(paint(ev, face_dirs(f, size)))
            imgs[f].save(out / f"{ev}_{f}.png", optimize=True)
        # cross sheet as seen from inside: Up above Ft (turned so its -Z edge meets Ft); Rt Ft Lf Bk; Dn below Ft
        s = 256
        sheet = Image.new("RGB", (s * 4, s * 3), (0, 0, 0))
        for f, (x, y) in {"Up": (1, 0), "Rt": (0, 1), "Ft": (1, 1), "Lf": (2, 1), "Bk": (3, 1), "Dn": (1, 2)}.items():
            im = imgs[f].rotate(-90) if f == "Up" else imgs[f]
            sheet.paste(im.resize((s, s)), (x * s, y * s))
        sheet.save(out / f"{ev}_sheet.png")
        print(ev, "done")


if __name__ == "__main__":
    main()
