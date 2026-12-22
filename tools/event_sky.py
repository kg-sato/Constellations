"""Paint the Major Sky Event skyboxes (REF-022 Solar, REF-023 Zeus Storm, REF-024 Eclipse) as seamless cube faces.

  python tools/event_sky.py <out_dir> [Solar|Storm|Eclipse|Crimson ...] [--size 1024]      (the game's: assets/sky_events)

Every pixel is coloured from its 3D view direction, so the six faces meet without seams. The hero (the sun, the
black sun, the brightest storm glow) sits up the flight path: azimuth -Z, 25 degrees above the horizon, on the Ft
face. Writes <Event>_<Bk|Dn|Ft|Lf|Rt|Up>.png plus <Event>_sheet.png (a cross layout to check by eye)."""
import sys, math, pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates

FACES = ("Bk", "Dn", "Ft", "Lf", "Rt", "Up")
HERO = np.array([0.0, math.tan(math.radians(25)), -1.0])
HERO /= np.linalg.norm(HERO)
RAW = pathlib.Path(__file__).resolve().parents[1] / "assets" / "sky_events" / "raw"
HORIZON = {"Solar": 595, "Storm": 568, "Eclipse": 567}  # the row of the horizon in each painting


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


def painted(event, d, elev, ang):
    """A painting (assets/sky_events/raw, 2026-12-22) wrapped round the horizon: across = azimuth, -Z in its middle and 90
    degrees to either side; up = Mercator, so the clouds keep their shape. Behind the player it goes on mirrored, larger and
    darker. The light it was painted for (the sun, the black sun with its corona) is drawn over it at HERO, where
    Flight/EventArrival has it."""
    src = Image.open(RAW / f"{event}.png").convert("RGB")
    w, h = src.size
    px = np.asarray(src.resize((w * 2, h * 2), Image.LANCZOS), dtype=float)
    per = w / 180  # pixels per degree
    top = np.stack([gaussian_filter1d(px[:100, :, k].mean(0), 120, mode="nearest") for k in range(3)], -1)
    low = np.stack([gaussian_filter1d(px[int(h * 2 * 0.93):, :, k].mean(0), 160, mode="nearest") for k in range(3)], -1)

    az = np.degrees(np.arctan2(d[..., 0], -d[..., 2]))
    a = np.abs(az)
    t = np.linspace(0, 90, 361)
    merc = np.log(np.tan(np.pi / 4 + np.radians(np.clip(elev, -88, 88)) / 2))

    def look(side):
        s = 1 - (0.36 if side < 0 else 0.62) * smooth(0, 35, t)  # not the same on both sides: no mirror picture behind him
        turn = 89 - np.concatenate([[0], np.cumsum((s[1:] + s[:-1]) / 2 * np.diff(t))])
        off = np.where(a <= 90, a * 89 / 90, np.interp(a - 90, t, turn))
        y = HORIZON[event] - per * 57.2958 * merc * np.where(a <= 90, 1.0, np.interp(a - 90, t, s))
        x = w / 2 + side * off * per
        at = [np.clip(y * 2 + 0.5, 0, h * 2 - 1), np.clip(x * 2 + 0.5, 0, w * 2 - 1)]
        c = np.stack([map_coordinates(px[..., k], at, order=1) for k in range(3)], -1)
        row = lambda strip: np.stack([np.interp(at[1], np.arange(w * 2), strip[:, k]) for k in range(3)], -1)
        c = mix(c, mix(row(top), top.mean(0), smooth(52, 86, elev)), smooth(90, 8, y))
        return mix(c, mix(row(low), low.mean(0), smooth(-6, -28, elev)), smooth(-3.5, -9, elev))

    side = np.where(az < 0, -1.0, 1.0)
    one, two = look(-1), look(1)
    col = mix(one, two, smooth(-9, 9, np.where(a > 90, side * (180 - a), side * 9)))
    col = col * (1 - 0.24 * smooth(65, 150, a))[..., None]
    col = col * (1 - 0.3 * smooth(-10, -80, elev))[..., None]

    ax = np.cross(HERO, np.array([0.0, 1.0, 0.0]))
    ax /= np.linalg.norm(ax)
    phi = np.arctan2(d @ np.cross(ax, HERO), d @ ax)
    if event == "Solar":
        spike = (0.5 + 0.5 * np.cos(phi * 6 + 0.5)) ** 30 * np.exp(-ang / 15) + 0.6 * (0.5 + 0.5 * np.cos(phi * 6 + 3.6)) ** 50 * np.exp(-ang / 9)
        col = screen(col, (255, 170, 70), np.exp(-ang / 24) * 0.6)
        col = screen(col, (255, 222, 140), np.exp(-ang / 7.5) + spike * 0.8)
        col = mix(col, np.array([255.0, 251, 234]), smooth(5.2, 3.4, ang))
    elif event == "Eclipse":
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
    elif event in HORIZON:
        col = painted(event, d, elev, ang)
    else:
        raise SystemExit("unknown event " + event)
    return np.clip(col, 0, 255).astype(np.uint8)


def storm_clouds():
    """raw/StormClouds.png (cut-out thunderheads, lit from their right) -> the two sheets Flight/EventArrival closes the sky with."""
    raw = Image.open(RAW / "StormClouds.png")
    vfx = RAW.parents[1] / "textures" / "vfx"
    for name, size, clouds in (
        ("sky_storm_a", (1024, 1024), (((687, 105, 1507, 521), (8, 8), 0.14), ((78, 51, 611, 535), (8, 440), 0.12))),
        ("sky_storm_b", (1024, 512), (((795, 649, 1513, 924), (8, 8), 0), ((18, 690, 767, 868), (8, 300), 0))),
    ):
        sheet = Image.new("RGBA", size)
        for box, at, fade in clouds:
            a = np.asarray(raw.crop(box)).astype(float)
            a[..., 3] = np.clip((a[..., 3] - 12) * 255 / 230, 0, 255)  # drops the faint specks round the cut-outs
            if fade:  # the flat undersides melt away
                y = np.linspace(1, 0, a.shape[0])[:, None]
                a[..., 3] *= np.clip(y / fade, 0, 1) ** 0.8
            sheet.paste(Image.fromarray(a.astype(np.uint8)), at)
        sheet.save(vfx / f"{name}.png", optimize=True)
        print(name, "done")


def morning(face):
    """The hub's day sky (tools/section_sky.py) for the Common pet's reveal: its cyan burns to one flat colour under a film's
    grade, azure does not."""
    src = pathlib.Path(__file__).resolve().parents[1] / "assets" / "sky_sections" / f"BreezeValley_{face}.png"
    a = np.asarray(Image.open(src).convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    t = smooth(50, 110, g - r) * np.clip((g - 140) / 90, 0, 1) * np.clip(1 - r / np.maximum(b, 1), 0, 1) ** 0.8
    return np.stack([r + 40 * t, g - 36 * t, b], -1).clip(0, 255).astype(np.uint8)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args == ["clouds"]:
        return storm_clouds()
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
            imgs[f] = Image.fromarray(morning(f) if ev == "Morning" else paint(ev, face_dirs(f, size)))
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
