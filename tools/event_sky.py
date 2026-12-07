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


def paint(event, d):
    elev = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    ang = np.degrees(np.arccos(np.clip(d @ HERO, -1, 1)))  # angle from the hero direction
    if event == "Eclipse":
        col = ramp(elev, [(-90, (70, 20, 90)), (-5, (160, 60, 170)), (0, (225, 95, 210)), (12, (150, 50, 190)),
                          (35, (70, 20, 120)), (90, (22, 6, 48))])
        s = stars(d, 11, 0.0016) * smooth(5, 30, elev)
        col = col + s[..., None] * 255
        cl = clouds(d, lattice(5), 3.2, 0.52, 0.68) * smooth(-12, -2, elev) * (1 - smooth(10, 22, elev))
        lit = smooth(0.45, 0.8, fbm(d * 3.2 + 9.0, lattice(6)))
        cloud_col = mix(np.array([150.0, 70, 190]), np.array([235.0, 160, 245]), lit)
        col = mix(col, cloud_col, cl * 0.9)
        r0 = 10.0  # angular radius of the black sun
        halo = np.exp(-np.maximum(ang - r0, 0) / 4.0) * (ang > r0)
        col = col + halo[..., None] * np.array([255.0, 90, 235]) * 0.95
        rim = np.exp(-((ang - r0 - 0.15) / 0.45) ** 2)
        col = mix(col, np.array([255.0, 235, 255]), rim)
        col = mix(col, np.array([10.0, 2, 18]), smooth(r0 + 0.05, r0 - 0.2, ang))
    elif event == "Solar":
        col = ramp(elev, [(-90, (200, 110, 50)), (-5, (235, 150, 70)), (0, (255, 214, 140)), (15, (255, 180, 90)),
                          (45, (240, 140, 60)), (90, (215, 105, 45))])
        cl = clouds(d, lattice(7), 3.0, 0.55, 0.7) * smooth(-10, 0, elev) * (1 - smooth(25, 45, elev))
        lit = smooth(0.4, 0.8, fbm(d * 3.0 + 5.0, lattice(8)))
        cloud_col = mix(np.array([225.0, 130, 70]), np.array([255.0, 228, 175]), lit)
        col = mix(col, cloud_col, cl * 0.85)
        # rays: brightness by angle around the hero axis
        up = np.array([0.0, 1.0, 0.0])
        ax = np.cross(HERO, up)
        ax /= np.linalg.norm(ax)
        ay = np.cross(ax, HERO)
        phi = np.arctan2(d @ ay, d @ ax)
        rays = (0.5 + 0.5 * np.cos(phi * 14)) ** 10 * np.exp(-ang / 28) * smooth(2, 6, ang) * smooth(-30, -5, elev)
        col = col + rays[..., None] * np.array([255.0, 225, 160]) * 0.55
        col = col + (np.exp(-ang / 26) * 0.5 + np.exp(-ang / 8) * 0.7)[..., None] * np.array([255.0, 215, 140])
        col = mix(col, np.array([255.0, 252, 238]), smooth(3.6, 2.6, ang))
    elif event == "Storm":
        # v3, toon like REF-023: a dark violet sky with cumulus banks built from clustered round puffs (lumpy
        # silhouettes) shaded in flat bands (dark rim, violet body, light top, lit core); cores glow cyan near the
        # hero and a few other spots
        col = ramp(elev, [(-90, (20, 8, 45)), (-5, (45, 20, 95)), (0, (70, 36, 140)), (20, (48, 22, 105)),
                          (90, (18, 8, 45))])
        rng = np.random.default_rng(23)
        acc = np.zeros(elev.shape)  # smooth union of the puffs (log-sum-exp), so a bank reads as one cloud
        # banks: (azimuth from -Z toward +X, elevation, puffs, spread, puff radius) in degrees
        for az, el, n, spread, rad in ((-38, 16, 14, 11, 7.5), (34, 20, 14, 11, 7.5), (2, 3, 14, 12, 6.5),
                                       (95, 10, 12, 16, 7.0), (180, 12, 13, 18, 7.5), (-95, 8, 12, 16, 7.0),
                                       (140, 30, 8, 10, 6.0), (-150, 28, 8, 10, 6.0), (-5, 42, 7, 9, 5.5)):
            for _ in range(n + 5):
                a_ = math.radians(az + rng.uniform(-spread, spread) * 1.3)
                e_ = math.radians(el + rng.uniform(-spread, spread) * 0.45)
                g = np.array([math.sin(a_) * math.cos(e_), math.sin(e_), -math.cos(a_) * math.cos(e_)])
                r = math.radians(rad * rng.uniform(0.45, 1.2))
                c = math.cos(r)
                acc += np.exp(np.maximum((d @ g - c) / (1 - c), -6.0) * 18.0)
        field = np.log(acc + 1e-12) / 18.0 + 0.06 * (fbm(d * 9.0 + 5.0, lattice(9), 3) - 0.5)
        glow = np.zeros(elev.shape)
        for gdir, r in ((HERO, 14.0), ((-0.55, 0.35, -0.75), 9.0), ((0.6, 0.3, -0.75), 9.0), ((-0.9, 0.25, 0.3), 8.0),
                        ((0.85, 0.3, 0.45), 8.0), ((0.1, 0.35, 0.95), 9.0)):
            g = np.array(gdir, dtype=float)
            g /= np.linalg.norm(g)
            a = np.degrees(np.arccos(np.clip(d @ g, -1, 1)))
            glow = np.maximum(glow, np.exp(-a / r))
        cyan = smooth(0.12, 0.55, glow)
        edge = smooth(0.0, 0.02, field)
        zero = np.zeros(elev.shape + (3,))
        body = mix(zero + np.array([74.0, 58, 178]), zero + np.array([112.0, 106, 226]), smooth(0.36, 0.39, field))
        body = mix(body, mix(zero + np.array([160.0, 146, 240]), zero + np.array([110.0, 232, 255]), cyan),
                   smooth(0.62, 0.65, field))
        body = mix(body, zero + np.array([30.0, 12, 70]), edge * (1 - smooth(0.02, 0.07, field)))
        col = mix(col, body, edge * smooth(-15, -3, elev))
        col = col + (glow ** 2 * (0.05 + 0.3 * smooth(0.62, 0.65, field)))[..., None] * np.array([90.0, 228, 255])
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
