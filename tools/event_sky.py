"""The shared hand of the painted skies (directions, noise, ramps, the black sun) and the Mythic reveal's sky, Crimson. All other
skies are painted by tools/section_sky.py, the events' too since 2026-12-22 (their clouds are blocks now).

  python tools/event_sky.py [--size 1024]      -> assets/sky_reveal/Crimson_<Bk|Dn|Ft|Lf|Rt|Up>.png and _sheet.png

Every pixel is coloured from its 3D view direction, so the six faces meet without seams. A hero sun sits up the flight path at HERO:
azimuth -Z, 25 degrees above the horizon, on the Ft face."""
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


def tangent_shift(d, v, amount):
    """Directions nudged `amount` radians toward world vector v (along the sphere)."""
    t = v - (d @ v)[..., None] * d
    t /= np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-6)
    out = d + t * amount
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


def screen(col, light, amount):
    """Lay light over a colour without burning it out."""
    return 255 - (255 - col) * (1 - np.clip(amount, 0, 1)[..., None] * np.array(light, dtype=float) / 255)


def black_sun(col, d, elev, ang):
    """the Eclipse event's hero over its sky: stars, a corona of petals, the black disc at HERO where Flight/EventArrival has it"""
    ax = np.cross(HERO, np.array([0.0, 1.0, 0.0]))
    ax /= np.linalg.norm(ax)
    phi = np.arctan2(d @ np.cross(ax, HERO), d @ ax)
    col = col + (stars(d, 11, 0.0016) * smooth(46, 62, elev))[..., None] * 230
    r0 = 10.0  # its angular radius: EventArrival's MOON_DEG is a little wider than twice this
    out = np.maximum(ang - r0, 0)
    ring = np.stack([np.cos(phi), np.sin(phi), np.zeros_like(phi)], -1)
    petal = smooth(0.35, 0.75, fbm(ring * 1.7 + 5.0, lattice(21), 3))
    hair = 0.72 + 0.56 * (fbm(ring * 14 + 9.0, lattice(22), 2) - 0.5)
    col = screen(col, (214, 92, 255), np.exp(-out / 17) * 0.75)
    col = screen(col, (255, 150, 246), np.exp(-out / (2.4 + 11 * petal)) * hair)
    col = screen(col, (255, 238, 255), np.exp(-out / 1.5))
    col = mix(col, np.array([9.0, 3, 18]), smooth(r0 + 0.12, r0 - 0.14, ang))
    return col


def paint(event, d):
    elev = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    ang = np.degrees(np.arccos(np.clip(d @ HERO, -1, 1)))  # angle from the hero direction
    zero = np.zeros(elev.shape + (3,))
    if event == "Crimson":
        # the Mythic reveal (docs/FILM_PLAN.md, RevealWorlds/Mythic): day gone black-red. No sun is painted: the black moon and
        # its corona are models that stand at HERO, so only their glow is here
        col = ramp(elev, [(-90, (16, 3, 8)), (-6, (58, 9, 16)), (0, (214, 62, 26)), (5, (158, 28, 26)), (18, (78, 9, 22)),
                          (45, (30, 3, 14)), (90, (8, 1, 7))])
        s = stars(d, 17, 0.0014) * smooth(10, 34, elev)
        col = col + s[..., None] * np.array([255.0, 214, 196])
        smoke = fbm(d * np.array([2.6, 8.5, 2.6]) + 7.0, lattice(13))
        bank = smooth(0.46, 0.64, smoke) * np.exp(-((elev - 9.0) / 13.0) ** 2)
        lit = np.clip(np.exp(-((elev - 1.0) / 7.0) ** 2) + 0.7 * np.exp(-ang / 16), 0, 1)
        col = mix(col, mix(zero + np.array([26.0, 4, 12]), zero + np.array([255.0, 112, 38]), lit * 0.75), bank * 0.85)
        col = col + (np.exp(-((elev - 0.5) / 1.8) ** 2) * 0.55)[..., None] * np.array([255.0, 150, 60])
        col = col + (np.exp(-ang / 13) * 0.75 + np.exp(-ang / 34) * 0.3)[..., None] * np.array([255.0, 66, 22])
    else:
        raise SystemExit("unknown event " + event)
    return np.clip(col, 0, 255).astype(np.uint8)


def main():
    size = 1024
    if "--size" in sys.argv:
        size = int(sys.argv[sys.argv.index("--size") + 1])
    out = pathlib.Path(__file__).resolve().parents[1] / "assets" / "sky_reveal"
    for ev in ("Crimson",):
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
