"""White-on-alpha VFX sprites for particles and billboards (tinted by ParticleEmitter.Color / ImageColor3), replacing
the default blobs and neon blocks the Day 2 brief calls "flat white squares". Writes assets/ui/vfx_*.png (256 px) and
adds them to assets/ui/manifest.json; upload with `python tools/ui_upload.py vfx_star4 vfx_spark ...`.
    python tools/art/vfx_textures.py

Day 7 (`--day7`): higher quality reveal textures in assets/textures/vfx/ (own manifest.json there, so the UI manifest is
not touched): 1024 px 4x4 flipbooks (fireball burst, smoke puff, shock ring), Beam strips (electric bolt, soft light
shaft; U runs along the beam and both tile in U, so TextureSpeed scrolls them without a seam) and sprites (crystal
shard, lens flare, speedline, ember). RGB carries brightness (hot core 1, cooler rim lower) and alpha the coverage; the
emitter's Color tints it. Preview sheet + one GIF per flipbook in qa/vfx_day7/. Upload with `python tools/vfx_upload.py`.
    python tools/art/vfx_textures.py --day7

Day 8 (`--day8`): 18 more textures in assets/textures/vfx/ (twinkle / flame / lightning flipbooks, sprites, a Trail
strip and two U-tiling Beam strips, rainbow is the only coloured one), drawn supersampled and box-filtered. Appends to
the same manifest by name (re-runs never duplicate), writes qa/vfx_day8/ (sheet + flipbook GIFs) and checks that alpha
is 0 on every border (strips: top/bottom 0 and a seamless left/right wrap).
    python tools/art/vfx_textures.py --day8

Day 12 (`--day12`): toon hit star, confetti and voxel cube flipbooks, an HD ring and a shaded five-point star, plus
redraws of vfx_trail_soft (now 512x128) and vfx_flame_fb (firmer core). Confetti, cubes and star5 carry their own
shading (emit with LightEmission 0). Same manifest merge and border check as Day 8; sheet and GIFs in qa/vfx_day12/.
    python tools/art/vfx_textures.py --day12

Day 18 (`--day18`): seven textures for the per-section flight ambience (CorridorVFXClient): a petal that turns over, a
rocking feather (COLOURED) and sixteen constellation figures as 4x4 flipbooks, a clump of grains, and three Beam
strips that tile in U (square grid, planetary ring bands, water caustics). Writes only its own files, same manifest
merge and border check; sheet and GIFs in qa/vfx_day18/.
    python tools/art/vfx_textures.py --day18"""
import json, pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI = ROOT / "assets" / "ui"
N = 256
y, x = np.mgrid[0:N, 0:N]
u, v = (x - N / 2 + 0.5) / (N / 2), (y - N / 2 + 0.5) / (N / 2)  # -1..1
r = np.hypot(u, v)


def save(name, alpha, use):
    a = np.clip(alpha, 0, 1)
    rgba = np.dstack([np.full_like(a, 255), np.full_like(a, 255), np.full_like(a, 255), a * 255]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(UI / f"{name}.png")
    return {"file": f"{name}.png", "name": name, "use": use}


def edge(a):
    """fade to zero at the sprite border so no square edge ever shows"""
    return a * np.clip((1 - r) / 0.08, 0, 1)


def star4():
    # four sharp spikes (|u|^p + |v|^p astroid) over a soft core glow
    ast = np.abs(u) ** 0.62 + np.abs(v) ** 0.62
    spikes = np.clip(1 - ast, 0, 1) ** 0.8
    diag = np.abs(u + v) ** 0.5 / 1.19 + np.abs(u - v) ** 0.5 / 1.19
    small = 0.5 * np.clip(0.55 - diag, 0, 1) ** 0.9 / 0.55 ** 0.9
    core = np.exp(-(r / 0.12) ** 2) + 0.35 * np.exp(-(r / 0.35) ** 2)
    return edge(np.maximum(spikes, small) + core)


def spark():
    cross = np.exp(-(u / 0.035) ** 2) * np.exp(-(v / 0.6) ** 2) + np.exp(-(v / 0.035) ** 2) * np.exp(-(u / 0.6) ** 2)
    return edge(0.8 * cross + np.exp(-(r / 0.09) ** 2) + 0.4 * np.exp(-(r / 0.25) ** 2))


def streak():
    # long horizontal light streak: bright thin centre line, soft fall-off along the length
    return edge(np.exp(-(v / 0.05) ** 2) * (1 - np.abs(u)) ** 1.5 + 0.35 * np.exp(-(v / 0.16) ** 2) * (1 - np.abs(u)) ** 3)


def glow():
    return edge(np.exp(-(r / 0.45) ** 2))


def ring():
    return edge(np.exp(-((r - 0.78) / 0.06) ** 2) + 0.35 * np.exp(-((r - 0.74) / 0.16) ** 2))


def main():
    specs = [
        save("vfx_star4", star4(), "Four-point star with soft core; reveal star bursts, halos, Secret stars."),
        save("vfx_spark", spark(), "Small cross sparkle; rising sparkles, crackle, confetti glints."),
        save("vfx_streak", streak(), "Horizontal light streak; radial speed streaks and sky rays (oriented by the emitter)."),
        save("vfx_glow", glow(), "Soft round glow; motes, light blooms behind the pet."),
        save("vfx_ring", ring(), "Thin soft ring; shockwave particles and gate shatter."),
    ]
    man = json.loads((UI / "manifest.json").read_text(encoding="utf-8"))
    names = {e["name"] for e in man}
    man += [s for s in specs if s["name"] not in names]
    (UI / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    sheet = Image.new("RGBA", (N * len(specs), N), (14, 20, 36, 255))
    for i, s in enumerate(specs):
        im = Image.open(UI / s["file"])
        sheet.alpha_composite(im, (i * N, 0))
    sheet.save(ROOT / "qa" / "vfx_sprites.png")
    print([s["name"] for s in specs])


# Day 7 ----------------------------------------------------------------------------------------------------------------
VFX = ROOT / "assets" / "textures" / "vfx"
QA7 = ROOT / "qa" / "vfx_day7"


class Noise:
    """periodic value noise (wraps every `period` units) with fBm; deterministic per seed"""

    def __init__(self, seed, period=16, octaves=5):
        rs = np.random.default_rng(seed)
        self.grids = [rs.random((period * 2 ** o, period * 2 ** o)) for o in range(octaves)]

    @staticmethod
    def _sample(g, X, Y):
        n = g.shape[0]
        x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int)
        fx, fy = X - x0, Y - y0
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        x0, y0 = x0 % n, y0 % n
        x1, y1 = (x0 + 1) % n, (y0 + 1) % n
        a = g[y0, x0] * (1 - fx) + g[y0, x1] * fx
        b = g[y1, x0] * (1 - fx) + g[y1, x1] * fx
        return a * (1 - fy) + b * fy

    def fbm(self, X, Y, octaves=None, gain=0.5):
        """X, Y in base-grid units; returns roughly 0..1"""
        tot, amp, norm = 0.0, 1.0, 0.0
        for o, g in enumerate(self.grids[:octaves or len(self.grids)]):
            tot = tot + amp * self._sample(g, X * 2 ** o, Y * 2 ** o)
            norm += amp
            amp *= gain
        return tot / norm


def grid_uv(n):
    yy, xx = np.mgrid[0:n, 0:n]
    uu, vv = (xx - n / 2 + 0.5) / (n / 2), (yy - n / 2 + 0.5) / (n / 2)
    return uu, vv, np.hypot(uu, vv)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def rgba(lum, alpha):
    a = np.clip(alpha, 0, 1)
    l = np.clip(lum, 0, 1)
    return np.dstack([l * 255, l * 255, l * 255, a * 255]).astype(np.uint8)


def edge_n(a, rr):
    return a * np.clip((1 - rr) / 0.06, 0, 1)


CELL = 256
uu, vv, rr = grid_uv(CELL)
ang = np.arctan2(vv, uu)


def burst_frame(t, nz):
    # fireball: a noisy, lumpy disc that swells fast, burns out from the middle and breaks into licking wisps
    e = 1 - (1 - t) ** 2.4
    R = 0.2 + 0.68 * e
    ca, sa = np.cos(ang), np.sin(ang)
    lobes = nz.fbm(ca * 1.6 + 8, sa * 1.6 + 8, octaves=3)  # angular lumps (sampled round a circle: no seam)
    tongues = nz.fbm(ca * 5 + 3, sa * 5 + 3 + t * 0.5, octaves=3)  # fine flame tongues on the rim
    n1 = nz.fbm((uu * (1 - 0.3 * t) + 2) * 3, (vv * (1 - 0.3 * t) + 2 - 0.3 * t) * 3)
    n2 = nz.fbm((uu + 5) * 6, (vv + 1 + t) * 6, octaves=4)
    Rr = R * (0.8 + 0.45 * lobes + 0.25 * (tongues - 0.5) * (0.4 + t))
    d = rr / Rr + 0.45 * (n1 - 0.5)
    body = smooth(1.05, 0.5, d)
    burn = smooth(0.0, 0.85, d - 0.9 * max(0.0, t - 0.3)) if t > 0.3 else np.ones_like(d)  # the middle burns away
    alpha = body * (0.35 + 0.65 * burn) * (0.55 + 0.75 * n2) * (1 - t) ** 1.05
    core = np.exp(-(rr / (0.06 + 0.3 * e)) ** 2) * (1 - t) ** 2.2
    lum = 0.42 + 0.5 * smooth(1.0, 0.1, d) * (1 - 0.55 * t) * (0.7 + 0.5 * n2) + core
    return rgba(lum, edge_n(alpha + core * 0.9, rr))


def smoke_frame(t, nz, blobs):
    e = 1 - (1 - t) ** 2
    dens = np.zeros_like(rr)
    for bx, by, br, w in blobs:
        cx, cy = bx * (0.7 + 0.9 * e), by * (0.7 + 0.9 * e) - 0.1 * e  # puffs drift apart and a little up
        s = br * (0.6 + 0.8 * e)
        dens += w * np.exp(-(((uu - cx) ** 2 + (vv - cy) ** 2) / s ** 2))
    turb = nz.fbm((uu + 3 + 0.2 * t) * 2.2, (vv + 7 - 0.3 * t) * 2.2, octaves=4)
    d = dens * (0.6 + 0.8 * turb)
    alpha = smooth(0.02, 1.7, d) ** 0.8 * (1 - t) ** 1.5 * 0.95
    soft = np.asarray(Image.fromarray((np.clip(d, 0, 2) * 120).astype(np.uint8)).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(6)), np.float32) / 120
    gy, gx = np.gradient(soft)
    lit = np.clip(0.8 - 9 * (gy * 0.7 + gx * 0.5), 0.5, 1)  # light from the top left, gentle
    return rgba(lit, edge_n(alpha, rr))


def shock_frame(t, nz):
    e = 1 - (1 - t) ** 3
    R = 0.12 + 0.8 * e
    w = 0.025 + 0.11 * t
    nang = nz.fbm(np.cos(ang) * 2 + 4 + t, np.sin(ang) * 2 + 4)
    ringa = np.exp(-((rr - R) / w) ** 2) * (0.55 + 0.7 * nang)
    lead = np.exp(-((rr - R - w * 0.4) / (w * 0.35)) ** 2)  # bright leading edge
    haze = 0.22 * smooth(R, R * 0.3, rr) * (1 - t)
    alpha = (ringa + 0.6 * lead + haze) * (1 - t) ** 1.25
    lum = 0.6 + 0.4 * lead + 0.25 * (1 - t)
    return rgba(lum, edge_n(alpha, rr))


def flipbook(name, fn, frames=16, grid=4):
    sheet = np.zeros((CELL * grid, CELL * grid, 4), np.uint8)
    cells = []
    for i in range(frames):
        im = fn(i / (frames - 1) * 0.97)
        cells.append(im)
        r_, c_ = divmod(i, grid)
        sheet[r_ * CELL:(r_ + 1) * CELL, c_ * CELL:(c_ + 1) * CELL] = im
    Image.fromarray(sheet, "RGBA").save(VFX / f"{name}.png")
    return cells


def bolt_strip(W=1024, H=128, seed=7):
    # electric bolt, periodic in x: integer-frequency sines with random phases, so the strip wraps without a seam
    rs = np.random.default_rng(seed)
    xs = np.arange(W) / W
    def path(amp, fmin, fmax, k):
        y = np.zeros(W)
        for f in range(fmin, fmax):
            y += rs.normal() * amp / f ** k * np.sin(2 * np.pi * f * xs + rs.random() * 6.283)
        return y
    yy = np.arange(H)[:, None] - H / 2 + 0.5
    main = path(H * 0.11, 1, 60, 0.9)
    main = main / max(1e-6, np.abs(main).max()) * H * 0.3
    side = main + path(H * 0.08, 3, 40, 0.7)
    def line(y, core, glow):
        d = np.abs(yy - y[None, :])
        return np.exp(-(d / core) ** 2), np.exp(-(d / glow) ** 2)
    c1, g1 = line(main, 1.6, 9)
    c2, g2 = line(side, 1.0, 5)
    flick = 0.65 + 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * xs + 1.3))  # brighter and dimmer stretches along the bolt
    mask2 = (0.5 + 0.5 * np.sin(2 * np.pi * 4 * xs)) ** 3  # the side fork shows on part of the length
    alpha = (c1 + 0.55 * g1) * flick[None, :] + (0.7 * c2 + 0.3 * g2) * mask2[None, :]
    alpha *= smooth(H / 2, H / 2 - 10, np.abs(yy))
    lum = 0.55 + 0.45 * np.clip(c1 + c2, 0, 1)
    Image.fromarray(rgba(lum, alpha), "RGBA").save(VFX / "vfx_bolt.png")


def beam_soft(W=512, H=256, seed=11):
    nz = Noise(seed, period=8)
    yy, xx = np.mgrid[0:H, 0:W]
    x, y = xx / W, (yy - H / 2 + 0.5) / (H / 2)
    across = np.exp(-(y / 0.55) ** 2) * smooth(1.0, 0.85, np.abs(y))
    streak = nz.fbm(x * 8, y * 1.2 + 3, octaves=3)  # long bands along the shaft (periodic in x: 8 cells)
    dust = nz.fbm(x * 8 * 4, y * 6 + 1, octaves=3)
    alpha = across * (0.45 + 0.55 * streak) * (0.85 + 0.3 * dust)
    lum = 0.7 + 0.3 * np.exp(-(y / 0.18) ** 2)
    Image.fromarray(rgba(lum, alpha), "RGBA").save(VFX / "vfx_beam_soft.png")


def shard():
    # elongated crystal: a diamond with a lit and a shaded facet, bright ridge and edge rim, tip glint
    x, y = uu, vv
    d = np.abs(x) / 0.28 + np.abs(y) / 0.92
    inside = smooth(1.0, 0.96, d)
    facet = np.where(x < 0, 1.0, 0.62) - 0.25 * (y + 1) / 2
    ridge = np.exp(-(x / 0.02) ** 2) * inside
    rim = np.exp(-((d - 0.97) / 0.035) ** 2)
    glint = np.exp(-(((x) / 0.05) ** 2 + ((y + 0.72) / 0.05) ** 2)) + 0.6 * np.exp(-(x / 0.012) ** 2) * np.exp(-((y + 0.72) / 0.25) ** 2) \
        + 0.6 * np.exp(-((y + 0.72) / 0.012) ** 2) * np.exp(-(x / 0.25) ** 2)
    alpha = inside * 0.85 + rim * 0.8 + glint
    lum = np.clip(facet * inside + ridge + rim + glint, 0, 1)
    Image.fromarray(rgba(lum, edge_n(alpha, rr)), "RGBA").save(VFX / "vfx_shard.png")


def flare(n=512):
    u2, v2, r2 = grid_uv(n)
    core = np.exp(-(r2 / 0.05) ** 2) + 0.5 * np.exp(-(r2 / 0.16) ** 2) + 0.18 * np.exp(-(r2 / 0.45) ** 2)
    ana = np.exp(-(v2 / 0.012) ** 2) * np.exp(-(np.abs(u2) / 0.55) ** 1.2) * 0.9  # anamorphic streak
    vert = np.exp(-(u2 / 0.01) ** 2) * np.exp(-(np.abs(v2) / 0.22) ** 1.3) * 0.45
    ring_ = 0.16 * np.exp(-((r2 - 0.62) / 0.025) ** 2) + 0.07 * np.exp(-((r2 - 0.58) / 0.08) ** 2)
    a2 = np.arctan2(v2, u2)
    spokes = 0.18 * (0.5 + 0.5 * np.cos(a2 * 12)) ** 16 * np.exp(-(r2 / 0.35) ** 2)
    alpha = core + ana + vert + ring_ + spokes
    lum = 0.75 + 0.25 * np.clip(core, 0, 1)
    Image.fromarray(rgba(lum, alpha * np.clip((1 - r2) / 0.05, 0, 1)), "RGBA").save(VFX / "vfx_flare.png")


def speedline():
    # vertical streak: head at the top (lines rush upward past the falling player), long tapering tail below
    y01 = (vv + 1) / 2  # 0 top .. 1 bottom
    along = smooth(0.0, 0.08, y01) * (1 - y01) ** 1.3
    width = 0.012 + 0.01 * (1 - y01)
    core = np.exp(-(uu / width) ** 2)
    glow = np.exp(-(uu / (width * 5)) ** 2) * 0.35
    alpha = (core + glow) * along
    lum = 0.7 + 0.3 * core
    Image.fromarray(rgba(lum, alpha * smooth(1.0, 0.94, np.abs(vv))), "RGBA").save(VFX / "vfx_speedline.png")


def ember(n=128):
    u2, v2, r2 = grid_uv(n)
    a = np.exp(-(r2 / 0.13) ** 2) + 0.35 * np.exp(-(r2 / 0.42) ** 2)
    lum = 0.6 + 0.4 * np.exp(-(r2 / 0.1) ** 2)
    Image.fromarray(rgba(lum, a * np.clip((1 - r2) / 0.08, 0, 1)), "RGBA").save(VFX / "vfx_ember.png")


DAY7 = [
    ("vfx_burst_fb", "Flipbook 4x4 (1024 px, 16 frames, OneShot): fireball burst that swells, burns out and breaks into wisps. Nova core."),
    ("vfx_smoke_fb", "Flipbook 4x4 (1024 px, 16 frames, OneShot): soft billowing smoke puff lit from the top left. Nova and catch smoke."),
    ("vfx_shock_fb", "Flipbook 4x4 (1024 px, 16 frames, OneShot): expanding shock ring with a bright leading edge. Shockwaves, floor rings."),
    ("vfx_bolt", "Beam strip 1024x128, tiles in U: electric bolt with a side fork. Mythic lightning, Secret fissures, orb cracks."),
    ("vfx_beam_soft", "Beam strip 512x256, tiles in U: soft light shaft with flowing bands. Gold pillar, sun rays, rainbow beams."),
    ("vfx_shard", "Sprite 256: crystal shard with lit / shaded facets and a tip glint. Orb shatter, Secret shards."),
    ("vfx_flare", "Sprite 512: lens flare (core, anamorphic streak, ring, spokes). Nova core flash."),
    ("vfx_speedline", "Sprite 256: vertical speedline, head on top, tapering tail. Fall speedlines (FacingCameraWorldUp)."),
    ("vfx_ember", "Sprite 128: hot ember dot with a soft glow. Embers and sparks after bursts."),
]


def preview_tint(im, color):
    a = np.asarray(im).astype(np.float32) / 255
    rgb = a[..., :3] * np.array(color, np.float32)[None, None, :] / 255
    return rgb, a[..., 3:4]


def over_dark(im, color, bg=(14, 20, 36)):
    """additive preview, as a LightEmission 1 particle reads on a dark sky"""
    rgb, al = preview_tint(im, color)
    out = np.array(bg, np.float32)[None, None, :] / 255 + rgb * al
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGB")


def day7():
    VFX.mkdir(parents=True, exist_ok=True)
    QA7.mkdir(parents=True, exist_ok=True)
    nb, ns, nsh = Noise(3), Noise(5), Noise(9)
    rs = np.random.default_rng(21)
    blobs = [(rs.uniform(-0.32, 0.32), rs.uniform(-0.28, 0.28), rs.uniform(0.14, 0.26), rs.uniform(0.5, 0.9)) for _ in range(12)]
    blobs = [(bx - np.mean([q[0] for q in blobs]), by - np.mean([q[1] for q in blobs]), br, w) for bx, by, br, w in blobs]  # centre the puff
    books = {
        "vfx_burst_fb": (flipbook("vfx_burst_fb", lambda t: burst_frame(t, nb)), (255, 200, 110)),
        "vfx_smoke_fb": (flipbook("vfx_smoke_fb", lambda t: smoke_frame(t, ns, blobs)), (190, 170, 230)),
        "vfx_shock_fb": (flipbook("vfx_shock_fb", lambda t: shock_frame(t, nsh)), (120, 240, 255)),
    }
    bolt_strip(); beam_soft(); shard(); flare(); speedline(); ember()
    later = [e for e in (json.loads((VFX / "manifest.json").read_text(encoding="utf-8")) if (VFX / "manifest.json").exists() else [])
             if e["name"] not in {n for n, _ in DAY7}]  # keep Day 8+ entries when this is re-run
    (VFX / "manifest.json").write_text(json.dumps([{"file": f"{n}.png", "name": n, "use": u} for n, u in DAY7] + later, indent=1), encoding="utf-8")
    # GIF per flipbook (additive on the night sky, 16 frames at ~60 ms, about a 1 s particle life)
    for name, (cells, col) in books.items():
        frames = [over_dark(Image.fromarray(c, "RGBA"), col) for c in cells]
        frames[0].save(QA7 / f"{name}.gif", save_all=True, append_images=frames[1:], duration=62, loop=0)
    # contact sheet: flipbooks as their 4x4 grids, strips and sprites below, each tinted as in game
    tints = {"vfx_bolt": (110, 230, 255), "vfx_beam_soft": (255, 210, 120), "vfx_shard": (170, 235, 255), "vfx_flare": (255, 236, 200),
             "vfx_speedline": (220, 235, 255), "vfx_ember": (255, 170, 80)}
    W = 1024 * 3 + 40
    sheet = Image.new("RGB", (W, 1024 + 20 + 560), (14, 20, 36))
    for i, (name, (cells, col)) in enumerate(books.items()):
        sheet.paste(over_dark(Image.open(VFX / f"{name}.png"), col), (i * (1024 + 20), 0))
    x, y0 = 0, 1044
    for name in ["vfx_bolt", "vfx_beam_soft", "vfx_shard", "vfx_flare", "vfx_speedline", "vfx_ember"]:
        im = Image.open(VFX / f"{name}.png")
        if name == "vfx_bolt":  # two repeats side by side show the seamless wrap
            two = Image.new("RGBA", (im.width * 2, im.height)); two.paste(im, (0, 0)); two.paste(im, (im.width, 0)); im = two.resize((1024, 64))
        elif name == "vfx_beam_soft":
            two = Image.new("RGBA", (im.width * 2, im.height)); two.paste(im, (0, 0)); two.paste(im, (im.width, 0)); im = two.resize((1024, 256))
        else:
            im = im.resize((256, 256)) if im.width != 256 else im
        if x + im.width > W:
            x, y0 = 0, y0 + 280
        sheet.paste(over_dark(im, tints[name]), (x, y0))
        x += im.width + 20
    sheet.save(QA7 / "vfx_day7_sheet.png")
    print("day7:", [n for n, _ in DAY7])


# Day 8 ----------------------------------------------------------------------------------------------------------------
QA8 = ROOT / "qa" / "vfx_day8"


class Ctx:
    """supersampled canvas for one texture: X, Y in units of half the WIDTH (x -1..1, y -h/w..h/w, y down), px = one
    output pixel in those units. Shapes are drawn as soft fields here and box-filtered down (premultiplied) in render8."""

    def __init__(self, w, h, ss):
        self.w, self.h, self.ss = w, h, ss
        self.k = w / 2 * ss  # supersampled pixels per unit
        yy, xx = np.mgrid[0:h * ss, 0:w * ss].astype(np.float32)
        self.X = (xx + 0.5) / self.k - 1
        self.Y = (yy + 0.5) / self.k - h / w
        self.px = 2.0 / w
        self.R = np.hypot(self.X, self.Y)
        self.A = np.arctan2(self.Y, self.X)

    def border(self, xs=True, ys=True, fade_px=4.0):
        """0 on the outer output pixel of each faded side, ramping to 1 over fade_px pixels"""
        m = np.full(self.X.shape, 1e9, np.float32)
        if xs:
            m = np.minimum(m, (1 - np.abs(self.X)) / self.px)
        if ys:
            m = np.minimum(m, (self.h / self.w - np.abs(self.Y)) / self.px)
        return smooth(1.0, 1.0 + fade_px, m)

    def seg_dist(self, segs, reach):
        """distance to the nearest of many line segments (round caps); only evaluated within `reach` of each one"""
        D = np.full(self.X.shape, 1e3, np.float32)
        H, W = D.shape
        oy = self.h / self.w
        for ax, ay, bx, by in segs:
            c0 = max(0, int((min(ax, bx) - reach + 1) * self.k) - 1)
            c1 = min(W, int((max(ax, bx) + reach + 1) * self.k) + 2)
            r0 = max(0, int((min(ay, by) - reach + oy) * self.k) - 1)
            r1 = min(H, int((max(ay, by) + reach + oy) * self.k) + 2)
            if c0 >= c1 or r0 >= r1:
                continue
            Xs, Ys = self.X[r0:r1, c0:c1], self.Y[r0:r1, c0:c1]
            dx, dy = bx - ax, by - ay
            t = np.clip(((Xs - ax) * dx + (Ys - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
            d = np.hypot(Xs - ax - t * dx, Ys - ay - t * dy)
            np.minimum(D[r0:r1, c0:c1], d, out=D[r0:r1, c0:c1])
        return D


def down(a, ss):
    H, W = a.shape[:2]
    return a.reshape(H // ss, ss, W // ss, ss, *a.shape[2:]).mean(axis=(1, 3))


def render8(fn, w, h, ss=3, xs=True, ys=True):
    """fn(ctx) -> (lum, alpha) on the supersampled grid; returns the box-filtered RGBA uint8 (lum is averaged with alpha
    weights so faint edges keep the colour of the shape instead of darkening)"""
    c = Ctx(w, h, ss)
    lum, alpha = fn(c)
    alpha = np.clip(alpha, 0, 1) * c.border(xs, ys)
    lum = np.clip(np.broadcast_to(lum, alpha.shape), 0, 1)
    A, P, L0 = down(alpha, ss), down(lum * alpha, ss), down(lum, ss)
    L = np.where(A > 1e-4, P / np.maximum(A, 1e-6), L0)
    l8 = np.round(np.clip(L, 0, 1) * 255)  # rounded, not truncated: a flat lum stays one flat value (smaller PNGs)
    return np.dstack([l8, l8, l8, np.round(A * 255)]).astype(np.uint8)


def blur(a, sigma):
    """gaussian blur through the FFT (wraps; only used on fields that are zero at the border)"""
    H, W = a.shape
    fy, fx = np.fft.fftfreq(H)[:, None], np.fft.fftfreq(W)[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g)).astype(np.float32)


def save8(name, arr):
    Image.fromarray(arr, "RGBA").save(VFX / f"{name}.png", optimize=True)


def flipbook8(name, frame_fn, ss=3, frames=16, grid=4):
    sheet = np.zeros((CELL * grid, CELL * grid, 4), np.uint8)
    cells = []
    for i in range(frames):
        im = render8(lambda c: frame_fn(c, i), CELL, CELL, ss)
        cells.append(im)
        r_, c_ = divmod(i, grid)
        sheet[r_ * CELL:(r_ + 1) * CELL, c_ * CELL:(c_ + 1) * CELL] = im
    save8(name, sheet)
    return cells


def rot(X, Y, a):
    ca, sa = np.cos(a), np.sin(a)
    return X * ca + Y * sa, -X * sa + Y * ca


# flipbooks ----------------------------------------------------------------------------------------------------------
def spike(a, b, L, w, px):
    """one thin tapered spike along a (both directions), width w at the root, tapering to a point at |a| = L"""
    f = np.clip(1 - np.abs(a) / L, 0, 1)
    return np.exp(-(b / (w * f + px * 0.7)) ** 2) * f ** 1.6


def twinkle_frame(c, i):
    p = (i + 0.5) / 16  # frames 1 and 16 sit symmetric round the dim end of the cycle, so Loop runs without a pop
    env = np.sin(np.pi * p) ** 2
    pk = env ** 3
    a, b = rot(c.X, c.Y, 0.22 * np.sin(2 * np.pi * p))
    L = 0.16 + 0.72 * env
    w = 0.03 + 0.03 * env
    main = spike(a, b, L, w, c.px) + spike(b, a, L, w, c.px)
    da, db = rot(a, b, np.pi / 4)
    Ld = 0.08 + 0.36 * env ** 1.5
    diag = 0.65 * (spike(da, db, Ld, w * 0.6, c.px) + spike(db, da, Ld, w * 0.6, c.px))
    r = c.R
    core = np.exp(-(r / (0.045 + 0.07 * env)) ** 2)
    halo = (0.12 + 0.3 * env) * np.exp(-(r / (0.16 + 0.2 * env)) ** 2)
    ring = 0.22 * pk * np.exp(-((r - (0.2 + 0.32 * env)) / 0.025) ** 2)
    I = 0.3 + 0.7 * env
    alpha = (main + diag + core) * I + halo + ring
    lum = 0.82 + 0.18 * np.clip(core + 0.5 * main, 0, 1)
    return lum, alpha


NZ_FLAME = Noise(31, period=2, octaves=5)


def flame_frame(c, i):
    p = i / 16  # every field below is periodic in p, so frame 16 runs back into frame 1
    nz = NZ_FLAME
    cp, sp = np.cos(2 * np.pi * p), np.sin(2 * np.pi * p)
    g1 = nz.fbm(0.3 + 0.35 * cp, 1.1 + 0.35 * sp, octaves=2)  # slow height / sway wobble, sampled round a circle
    g2 = nz.fbm(1.2 + 0.35 * cp, 0.4 + 0.35 * sp, octaves=2)
    X, Y = c.X, c.Y
    base, top = 0.66, -0.86 + 0.16 * (g1 - 0.5)
    h = (base - Y) / (base - top)  # 0 at the bottom of the flame .. 1 at its tip
    hb = 0.28  # round bowl below hb, tapering body above
    w = 0.42 * np.where(h < hb, np.sqrt(np.clip(1 - ((hb - h) / hb) ** 2, 0, 1)),
                        np.clip(1 - (h - hb) / (1 - hb), 0, 1) ** 0.6) + 1e-4
    hc = np.clip(h, 0, 1)
    n1 = nz.fbm(X * 1.0 + 0.5, Y * 0.8 + 2 * p, octaves=3)
    sway = 0.28 * (g2 - 0.5)
    xn = (X - sway * hc ** 1.6 - 0.4 * (n1 - 0.5) * (0.1 + hc) ** 1.3) / w
    n = nz.fbm(X * 4.0 + 1.3, Y * 1.6 + 2 * p + 0.7, octaves=5)  # rising turbulence: scrolls one noise period (2) per loop
    field = (1 - xn ** 2) * (1 - 0.35 * hc) - 3.2 * (n - 0.4) * hc ** 1.2 - 0.2 * hc - 0.7 * hc ** 3  # tongues tear off up top
    field = np.where((h > 0) & (h < 1), field, -1)
    alpha = smooth(0.0, 0.22, field) * 0.95
    core = smooth(0.42, 0.58, field - 0.45 * hc)  # Day 12: firmer than Day 8's 0.25..0.75, which went soft at small sizes
    alpha += 0.16 * np.exp(-((X - 0.2 * sway) ** 2 / 0.14 + (Y - 0.3) ** 2 / 0.16)) * (0.8 + 0.4 * g1)  # glow round the base
    lum = 0.42 + 0.2 * smooth(0.0, 0.5, field) + 0.5 * core
    return lum, alpha


def jag(rs, p0, p1, depth, rough):
    pts = [p0, p1]
    for _ in range(depth):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            L = np.hypot(b[0] - a[0], b[1] - a[1]) + 1e-9
            nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            off = rs.normal() * rough * L
            new += [(mx + nx * off, my + ny * off), b]
        pts = new
    return pts


def segs_of(pts):
    return [(a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:])]


def lightning_frame(c, i):
    rs = np.random.default_rng(800 + i * 7)
    nb = int(rs.integers(2, 4))
    base = rs.uniform(0, 2 * np.pi)
    mains, branches = [], []
    for k in range(nb):
        a = base + k * 2 * np.pi / nb + rs.uniform(-0.5, 0.5)
        R = rs.uniform(0.5, 0.8)
        p0 = (rs.normal() * 0.03, rs.normal() * 0.03)
        pts = jag(rs, p0, (R * np.cos(a), R * np.sin(a)), 5, 0.2)
        mains += segs_of(pts)
        for _ in range(int(rs.integers(1, 3))):
            j = int(rs.integers(6, 24))
            q0, q1 = pts[j], pts[j + 2]
            da = np.arctan2(q1[1] - q0[1], q1[0] - q0[0]) + rs.choice([-1, 1]) * rs.uniform(0.45, 0.9)
            Lb = rs.uniform(0.14, 0.28)
            end = (q0[0] + Lb * np.cos(da), q0[1] + Lb * np.sin(da))
            if np.hypot(*end) > 0.86:
                end = (end[0] * 0.86 / np.hypot(*end), end[1] * 0.86 / np.hypot(*end))
            branches += segs_of(jag(rs, q0, end, 4, 0.22))
    flash = rs.uniform(0.65, 1.0) if i % 5 else 1.0
    dm = c.seg_dist(mains, 0.2)
    db = c.seg_dist(branches, 0.2)
    cm = smooth(0.011 + c.px * 0.6, 0.011 - c.px * 0.6, dm)
    cb = smooth(0.007 + c.px * 0.6, 0.007 - c.px * 0.6, db)
    d = np.minimum(dm, db)
    glow = 0.5 * np.exp(-(d / 0.035) ** 2) + 0.18 * np.exp(-(d / 0.1) ** 2)
    centre = np.exp(-(c.R / 0.07) ** 2) + 0.3 * np.exp(-(c.R / 0.2) ** 2)
    alpha = (np.maximum(cm, 0.85 * cb) + glow * (0.7 + 0.3 * flash) + centre) * flash
    lum = 0.6 + 0.4 * np.clip(np.maximum(cm, cb) + centre, 0, 1)
    return lum, alpha


# sprites ------------------------------------------------------------------------------------------------------------
def wisp(c):
    X, Y = c.X, c.Y  # 256x512: Y runs -2..2
    q = (Y + 2) / 4
    along = np.clip(np.sin(np.pi * q), 0, 1) ** 1.4
    xc = 0.3 * np.sin(2 * np.pi * (q * 0.9 + 0.05)) * along ** 0.3
    dx = np.abs(X - xc) / np.sqrt(1 + (0.3 * 2 * np.pi * 0.9 / 4) ** 2 * np.cos(2 * np.pi * (q * 0.9 + 0.05)) ** 2)
    nz = Noise(41)
    wobble = nz.fbm(X * 1.5 + 3, Y * 0.8 + 1, octaves=3)
    wc = 0.02 + 0.03 * along
    wg = 0.08 + 0.2 * along
    core = np.exp(-(dx / wc) ** 2)
    glow = np.exp(-(dx / wg) ** 2) * (0.35 + 0.25 * wobble)
    strand = 0.25 * np.exp(-((dx - wg * 0.55) / (wc * 0.8)) ** 2) * smooth(0.3, 0.7, wobble)
    alpha = (core * 0.95 + glow + strand) * along
    lum = 0.72 + 0.28 * core
    return lum, alpha


def dust(c):
    nz = Noise(43)
    X, Y, r, a = c.X, c.Y, c.R, c.A
    lobes = nz.fbm(np.cos(a) * 1.4 + 6, np.sin(a) * 1.4 + 6, octaves=3)
    rad = 0.56 * (0.78 + 0.45 * lobes)
    wx = nz.fbm(X * 2 + 1, Y * 2 + 4, octaves=4)
    d = r / rad + 0.4 * (wx - 0.5)
    dens = smooth(1.05, 0.3, d)
    rs = np.random.default_rng(44)
    for _ in range(5):
        aa, rr_ = rs.uniform(0, 2 * np.pi), rs.uniform(0.45, 0.58)
        s = rs.uniform(0.09, 0.15)
        dens = dens + 0.5 * np.exp(-((X - rr_ * np.cos(aa)) ** 2 + (Y - rr_ * np.sin(aa)) ** 2) / s ** 2) * (0.5 + wx)
    inner = nz.fbm(X * 4 + 9, Y * 4 + 2, octaves=5)
    alpha = smooth(0.0, 1.0, dens * (0.55 + 0.7 * inner)) * 0.9
    lit = 0.82 + 0.14 * np.clip(-(X + Y) / 1.2, -1, 1) + 0.08 * (inner - 0.5)
    return lit, alpha * smooth(0.98, 0.82, r)


def bubble(c):
    r, a = c.R, c.A
    R = 0.78
    inside = smooth(R + c.px, R - c.px, r)
    fill = 0.08 + 0.42 * smooth(0.45 * R, R, r) ** 2.5
    rim = 0.95 * np.exp(-((r - R + 0.018) / 0.02) ** 2)
    outer = 0.22 * np.exp(-((r - R) / 0.05) ** 2)
    def arc(r0, a0, span, w, k=1.0):
        da = np.angle(np.exp(1j * (a - a0)))
        taper = np.clip(1 - (da / span) ** 2, 0, 1)
        return k * np.exp(-((r - r0) / (w * taper + 1e-3)) ** 2) * taper ** 0.7
    spec = arc(0.6, -2.25, 0.62, 0.05)  # upper-left highlight arc
    spec2 = arc(0.64, 0.75, 0.4, 0.025, 0.4)  # faint lower-right bounce
    dpx, dpy = 0.6 * np.cos(-3.25), 0.6 * np.sin(-3.25)
    dot = np.exp(-(((c.X - dpx) ** 2 + (c.Y - dpy) ** 2) / 0.04 ** 2) ** 1.5)
    alpha = inside * fill + rim + outer + spec + spec2 + dot
    lum = 0.72 + 0.28 * np.clip(rim + spec + dot, 0, 1)
    return lum, alpha


def feather(c):
    s, t = (c.X - c.Y) / np.sqrt(2), (c.X + c.Y) / np.sqrt(2)  # s along the shaft (bottom-left -> top-right)
    t = t + 0.07 * s ** 2 - 0.03  # gentle bend
    px = c.px
    s0, s1 = -0.92, 0.86
    f = np.clip((s - s0) / (s1 - s0), 0, 1)
    ws = 0.022 - 0.017 * f
    shaft = smooth(ws + px * 0.7, ws - px * 0.7, np.abs(t)) * smooth(s0 - 0.01, s0 + 0.03, s) * smooth(s1 + 0.02, s1 - 0.04, s)
    v0, v1 = -0.52, 0.86
    q = np.clip((s - v0) / (v1 - v0), 0, 1)
    side = t > 0
    W = np.where(side, 0.21, 0.26)
    w = W * np.sin(np.pi * np.clip(q, 1e-4, 1) ** 0.72) ** 0.65 * (s > v0)
    b = s - 0.7 * np.abs(t)  # barb coordinate: barbs sweep toward the tip
    nz = Noise(47)
    frac = np.abs(t) / np.maximum(w, 1e-4) + 0.08 * (nz.fbm(b * 8 + side * 3.0, 1.5, octaves=3) - 0.5)
    vane = smooth(1.0, 0.86, frac) * (w > 1e-3)
    gaps = np.zeros_like(s)
    for bi in ([0.06, 0.4] if True else []):
        gaps = np.maximum(gaps, side * np.exp(-((b - bi) / 0.016) ** 2) * smooth(0.2, 0.55, frac))
    for bi in [-0.14, 0.28, 0.55]:
        gaps = np.maximum(gaps, (~side) * np.exp(-((b - bi) / 0.016) ** 2) * smooth(0.2, 0.55, frac))
    vane = vane * (1 - gaps)
    fluff = smooth(0.0, 0.2, q)  # downy base: thinner, broken up
    down_ = nz.fbm(b * 20 + 2, t * 20, octaves=3)
    vane = vane * (fluff + (1 - fluff) * smooth(0.35, 0.75, down_) * 0.8)
    barbs = 0.94 + 0.06 * np.cos(b * 2 * np.pi / 0.04)
    alpha = np.maximum(vane * 0.9, shaft)
    lum = np.where(shaft > vane * 0.9, 1.0, (0.76 + 0.2 * np.clip(1 - frac, 0, 1)) * barbs)
    return lum, alpha


def petal(c):
    X, Y = rot(c.X, c.Y, np.radians(-22))
    yu = -Y + 0.02
    q = (yu + 0.78) / 1.5
    notch = 0.13 * np.clip(1 - np.abs(X) / 0.13, 0, 1) ** 1.4
    qn = q + notch
    w = 0.54 * np.sin(np.pi * np.clip(qn, 0, 1) ** 0.75) ** 0.7 * (qn > 0) * (qn < 1)
    frac = np.abs(X) / np.maximum(w, 1e-4)
    body = smooth(1.0, 0.95, frac) * (w > 1e-3)
    phi = np.arctan2(X, yu + 0.85)
    veins = 1 - 0.04 * np.cos(phi * 16) ** 8 * smooth(0.15, 0.5, q) * smooth(0.95, 0.75, q) * smooth(0.9, 0.5, frac)
    lum = (0.8 + 0.2 * smooth(0.0, 0.9, q) - 0.08 * frac ** 3) * veins
    alpha = body * (0.75 + 0.2 * smooth(0.0, 0.35, q))
    return lum, alpha


def snowflake(c):
    r = c.R
    phi = np.mod(c.A + np.pi / 2 + np.pi / 6, np.pi / 3) - np.pi / 6
    phi = np.abs(phi)
    a, b = r * np.cos(phi), r * np.sin(phi)
    def seg(ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        t = np.clip(((a - ax) * dx + (b - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(a - ax - t * dx, b - ay - t * dy)
    arm = seg(0, 0, 0.8, 0)
    c60, s60 = np.cos(np.pi / 3), np.sin(np.pi / 3)
    br = np.minimum.reduce([seg(a0, 0, a0 + L * c60, L * s60) for a0, L in [(0.3, 0.2), (0.5, 0.17), (0.66, 0.1)]])
    hexd = np.abs(r * np.cos(phi - np.pi / 6) - 0.13)
    tipd = np.abs(a - 0.8) / 0.05 + b / 0.03  # small diamond tip
    px = c.px
    w_arm = 0.022 - 0.01 * np.clip(a / 0.8, 0, 1)
    core = np.maximum.reduce([smooth(w_arm + px, w_arm - px, arm), smooth(0.013 + px, 0.013 - px, br),
                              smooth(0.009 + px, 0.009 - px, hexd), smooth(1.0 + 0.4, 1.0 - 0.4, tipd)])
    d = np.minimum.reduce([arm, br, hexd])
    glow = 0.32 * np.exp(-(d / 0.045) ** 2) + 0.1 * np.exp(-(d / 0.12) ** 2)
    centre = np.exp(-(r / 0.08) ** 2) + 0.35 * np.exp(-(r / 0.22) ** 2)
    alpha = core + glow + centre
    lum = 0.8 + 0.2 * np.clip(centre + 0.4 * core, 0, 1)
    return lum, alpha


def sd_heart(px_, py_):
    px_ = np.abs(px_)
    d1 = np.hypot(px_ - 0.25, py_ - 0.75) - np.sqrt(2) / 4
    m = np.maximum(px_ + py_, 0) * 0.5
    d2 = np.sqrt(np.minimum((px_) ** 2 + (py_ - 1) ** 2, (px_ - m) ** 2 + (py_ - m) ** 2)) * np.sign(px_ - py_)
    return np.where(px_ + py_ > 1, d1, d2)


def heart(c):
    s = 1.2
    sd = sd_heart(c.X / s, -c.Y / s + 0.56) * s - 0.07
    px = c.px
    body = smooth(px, -px, sd)
    glow = 0.18 * np.exp(-(np.maximum(sd, 0) / 0.05) ** 2)
    shade = 0.9 - 0.22 * smooth(-0.6, 0.7, c.Y) - 0.1 * smooth(-0.12, 0.0, sd)
    hx, hy = rot(c.X + 0.36, c.Y + 0.3, np.radians(-35))
    hl = smooth(1.0, 0.6, (hx / 0.13) ** 2 + (hy / 0.065) ** 2)
    hl2 = smooth(1.0, 0.5, ((c.X + 0.17) / 0.035) ** 2 + ((c.Y + 0.42) / 0.035) ** 2)
    lum = np.maximum(shade, np.maximum(hl, hl2))
    alpha = body + glow
    return lum, alpha


def gear(c):
    r, a = c.R, c.A
    N = 9
    f = np.mod(a * N / (2 * np.pi), 1.0)
    g = np.abs(f - 0.5) * 2  # 0 at a tooth centre .. 1 mid-gap
    T = smooth(0.62, 0.38, g)
    Rg = 0.6 + 0.17 * T
    px = c.px
    body = smooth(Rg + px, Rg - px, r) * smooth(0.17 - px, 0.17 + px, r)
    groove = np.exp(-((r - 0.42) / 0.018) ** 2)
    height = blur(body, 0.025 * c.k)
    gy, gx = np.gradient(height)
    shade = np.clip((gx + gy) * c.k * 0.06, -0.35, 0.35)
    lum = np.clip(0.72 + shade - 0.25 * groove + 0.08 * smooth(0.6, 0.2, r), 0.3, 1)
    glow = 0.12 * np.exp(-(np.maximum(r - Rg, 0) / 0.04) ** 2) * (r > 0.17)
    return lum, body + glow


def rune_ring(c):
    rs = np.random.default_rng(61)
    r, px = c.R, c.px
    def line(d, w, k=1.0):
        return k * smooth(w + px * 0.7, w - px * 0.7, d)
    # rings
    rings = (line(np.abs(r - 0.93), 0.006) + line(np.abs(r - 0.885), 0.0035) + line(np.abs(r - 0.73), 0.005)
             + line(np.abs(r - 0.70), 0.0025, 0.8) + line(np.abs(r - 0.3), 0.003, 0.85) + line(np.abs(r - 0.26), 0.0018, 0.6))
    ringd = np.minimum.reduce([np.abs(r - 0.93), np.abs(r - 0.885), np.abs(r - 0.73), np.abs(r - 0.3)])
    # glyph band: invented marks built from a few strokes each, upright = pointing outward
    strokes = [(-1, -1, -1, 1), (1, -1, 1, 1), (0, -1, 0, 1), (-1, -1, 1, -1), (-1, 1, 1, 1), (-1, 0, 1, 0),
               (-1, -1, 1, 1), (-1, 1, 1, -1), (-1, 1, 0, -1), (0, -1, 1, 1), (-1, 0, 0, -1), (0, 1, 1, 0)]
    stems = [0, 1, 2, 6, 7]
    G = 30
    gsegs, dots, rings_g = [], [], []
    for k in range(G):
        th = k * 2 * np.pi / G - np.pi / 2
        P = np.array([0.808 * np.cos(th), 0.808 * np.sin(th)])
        T = np.array([-np.sin(th), np.cos(th)])
        Nn = np.array([np.cos(th), np.sin(th)])
        pick = {int(rs.choice(stems))} | set(int(v) for v in rs.choice(len(strokes), int(rs.integers(2, 4)), replace=False))
        for si in pick:
            x0, y0, x1, y1 = strokes[si]
            A = P + 0.028 * x0 * T + 0.042 * y0 * Nn
            B = P + 0.028 * x1 * T + 0.042 * y1 * Nn
            gsegs.append((A[0], A[1], B[0], B[1]))
        kind = rs.random()
        if kind < 0.3:  # a small ring sitting on the mark
            Q = P + 0.028 * rs.choice([-1, 1]) * T + 0.042 * rs.choice([-1, 0, 1]) * Nn
            rings_g.append((Q, 0.013))
        elif kind < 0.6:
            dots.append((P + 0.028 * rs.choice([-1, 0, 1]) * T + 0.06 * rs.choice([-1, 1]) * Nn, 0.007))
        ths = th + np.pi / G  # separator diamond between glyphs
        dots.append((np.array([0.808 * np.cos(ths), 0.808 * np.sin(ths)]), 0.006))
    dg = c.seg_dist(gsegs, 0.06)
    # inner star: octagram {8/3} with bright star dots on the points, octagon and a small centre star
    V = [(0.66 * np.cos(k * np.pi / 4 - np.pi / 2), 0.66 * np.sin(k * np.pi / 4 - np.pi / 2)) for k in range(8)]
    star = [(V[k][0], V[k][1], V[(k + 3) % 8][0], V[(k + 3) % 8][1]) for k in range(8)]
    octa = [(V[k][0], V[k][1], V[(k + 1) % 8][0], V[(k + 1) % 8][1]) for k in range(8)]
    ds = c.seg_dist(star, 0.06)
    do = c.seg_dist(octa, 0.06)
    cross = c.seg_dist([(-0.13, 0, 0.13, 0), (0, -0.13, 0, 0.13), (-0.06, -0.06, 0.06, 0.06), (-0.06, 0.06, 0.06, -0.06)], 0.05)
    spark = np.exp(-(c.R / 0.035) ** 2)
    marks = line(dg, 0.0055) + line(ds, 0.0042) + line(do, 0.0022, 0.6) + line(cross, 0.003, 0.9)
    stars_ = np.zeros_like(r)
    for vx, vy in V:
        dd = np.hypot(c.X - vx, c.Y - vy)
        stars_ += line(dd, 0.016) + 0.35 * np.exp(-(dd / 0.04) ** 2)
    for P, rad in dots:
        stars_ += line(np.hypot(c.X - P[0], c.Y - P[1]), rad)
    for P, rad in rings_g:
        stars_ += line(np.abs(np.hypot(c.X - P[0], c.Y - P[1]) - rad), 0.0045)
    d = np.minimum.reduce([dg, ds, ringd])
    glow = 0.28 * np.exp(-(d / 0.014) ** 2) + 0.08 * np.exp(-(d / 0.05) ** 2)
    band = 0.06 * smooth(0.72, 0.75, r) * smooth(0.9, 0.87, r)  # faint fill behind the glyphs
    alpha = rings + marks + stars_ + glow + band + spark
    return 1.0, alpha  # flat white: the line / glow contrast is all in alpha, which also keeps the 1024 PNG small


def vortex(c):
    nz = Noise(67)
    r, a = c.R, c.A
    warp = nz.fbm(c.X * 2 + 3, c.Y * 2 + 5, octaves=4)
    ph = 4 * a + 7.5 * np.log(r + 0.03) + 2.2 * (warp - 0.5)
    sharp = 1.5 + 3 * r
    arms = (0.5 + 0.5 * np.cos(ph)) ** sharp
    arms = 1 + (arms - 1) * smooth(0.04, 0.3, r)  # the log spiral winds without end at the centre: blend it into the core
    body = (0.2 + 0.8 * smooth(0.95, 0.05, r)) * smooth(0.92, 0.55, r)
    core = np.exp(-(r / 0.12) ** 2) + 0.4 * np.exp(-(r / 0.3) ** 2)
    alpha = arms * body * 0.9 + core * 0.9
    lum = 0.65 + 0.35 * np.clip(core + 0.5 * smooth(0.6, 0.0, r), 0, 1)
    return lum, alpha


def nebula(c):
    nz = Noise(71)
    X, Y, r, a = c.X, c.Y, c.R, c.A
    qx = nz.fbm(X * 1.4 + 1, Y * 1.4 + 2, octaves=4)
    qy = nz.fbm(X * 1.4 + 5, Y * 1.4 + 7, octaves=4)
    n = nz.fbm(X * 2.2 + 2.5 * qx, Y * 2.2 + 2.5 * qy, octaves=6)
    lobes = nz.fbm(np.cos(a) * 1.2 + 3, np.sin(a) * 1.2 + 3, octaves=3)
    rad = 0.74 * (0.78 + 0.4 * lobes)
    fall = smooth(1.05, 0.15, r / rad + 0.35 * (qx - 0.5))
    dens = fall * (0.25 + 1.3 * n)
    alpha = smooth(0.12, 0.95, dens) * 0.92
    br = nz.fbm(X * 3 + 8 + qy, Y * 3 + 1 + qx, octaves=5)
    lum = 0.42 + 0.58 * smooth(0.3, 0.75, br * 0.6 + n * 0.4 + 0.15 * fall)
    rs = np.random.default_rng(72)
    specks = np.zeros_like(r)
    for _ in range(9):
        sx, sy = rs.uniform(-0.55, 0.55, 2)
        specks += rs.uniform(0.5, 1) * np.exp(-((X - sx) ** 2 + (Y - sy) ** 2) / 0.012 ** 2)
    specks *= smooth(0.05, 0.4, fall)
    return np.maximum(lum, np.clip(specks * 1.5, 0, 1)), alpha + specks * 0.6


def raindrop(c):
    X, Y = c.X, c.Y  # 64x256: Y runs -4..4
    hy = 3.0
    q = np.clip((Y + 3.8) / (hy + 3.8), 0, 1)  # 0 at the tail top .. 1 at the head
    w = 0.05 + 0.08 * q
    core = np.exp(-(X / w) ** 2) * q ** 1.8 * smooth(hy + 0.4, hy, Y)
    glow = 0.3 * np.exp(-(X / (w * 3.5)) ** 2) * q ** 2.5 * smooth(hy + 0.5, hy, Y)
    head = smooth(1.0, 0.45, np.hypot(X / 0.17, (Y - hy) / 0.34))
    hglow = 0.35 * np.exp(-((X / 0.35) ** 2 + ((Y - hy) / 0.6) ** 2))
    alpha = core + glow + head + hglow
    lum = 0.75 + 0.25 * np.clip(head + 0.5 * core, 0, 1)
    return lum, alpha


def trail_soft(c):
    X, Y = c.X, c.Y  # 512x128 since Day 12: Y runs -0.25..0.25
    u01 = (X + 1) / 2
    along = (1 - u01) ** 1.7 * smooth(0.0, 0.03, u01)
    across = np.exp(-(Y / 0.11) ** 2) * smooth(0.25, 0.17, np.abs(Y))
    line_ = np.exp(-(Y / 0.008) ** 2) * (1 - u01) ** 1.2 * smooth(0.0, 0.03, u01)
    rs = np.random.default_rng(85)
    specks = np.zeros_like(X)
    for _ in range(5):  # small firm dots that fade along U
        cx, cy, rad = rs.uniform(0.06, 0.62), rs.uniform(-0.1, 0.1), rs.uniform(1.6, 2.6) * c.px
        d = np.hypot(X - (2 * cx - 1), Y - cy)
        specks = np.maximum(specks, smooth(rad + 0.7 * c.px, rad - 0.7 * c.px, d) * (1 - cx) ** 1.3)
    alpha = along * across * 0.85 + 0.5 * line_ + 0.9 * specks
    lum = 0.78 + 0.22 * np.clip(line_ * 1.5 + specks, 0, 1)
    return lum, alpha


def godray(c):
    X, Y = c.X, c.Y  # 512x256: Y runs -0.5..0.5; periodic in u01 (period 1)
    u01 = (X + 1) / 2
    rs = np.random.default_rng(81)
    nz = Noise(82, period=8)
    alpha = np.zeros_like(X)
    rays = np.zeros_like(X)
    for _ in range(11):
        cx, w, b = rs.random(), rs.uniform(0.008, 0.06), rs.uniform(0.3, 1.0)
        sy, oy = rs.uniform(0.26, 0.42), rs.uniform(-0.05, 0.05)
        dx = np.mod(u01 - cx + 0.5, 1.0) - 0.5
        ray = b * np.exp(-(dx / w) ** 2) * np.exp(-np.abs((Y - oy) / sy) ** 2.5)
        rays = rays + ray
    haze = (0.12 + 0.18 * nz.fbm(u01 * 8, Y * 1.5 + 4, octaves=3)) * np.exp(-(Y / 0.26) ** 2)
    alpha = (rays * 0.8 + haze) * smooth(0.5, 0.3, np.abs(Y))
    lum = 0.8 + 0.2 * np.clip(rays, 0, 1)
    return lum, alpha


RAINBOW = [(255, 70, 80), (255, 150, 50), (255, 228, 70), (90, 222, 110), (70, 170, 255), (100, 105, 245), (175, 90, 245)]


def rainbow(w=512, h=128, ss=3):
    """coloured: RGB is the band colour (kept under the soft edges too so filtering never pulls in black)"""
    c = Ctx(w, h, ss)
    X, Y = c.X, c.Y  # Y runs -0.25..0.25
    u01 = (X + 1) / 2
    v01 = (Y + 0.25) / 0.5
    s = (v01 - 0.16) / 0.68
    stops = np.array(RAINBOW, np.float32) / 255
    pos = np.clip(s, 0, 1) * (len(stops) - 1)
    i0 = np.clip(np.floor(pos).astype(int), 0, len(stops) - 2)
    f = smooth(0, 1, pos - i0)[..., None]
    col = stops[i0] * (1 - f) + stops[i0 + 1] * f
    col = col * 0.88 + 0.12  # a touch pastel for the bright sky
    nz = Noise(91, period=8)
    shimmer = nz.fbm(u01 * 8, v01 * 3, octaves=4)
    alpha = smooth(-0.12, 0.1, s) * smooth(1.12, 0.9, s) * (0.78 + 0.22 * shimmer)
    rs = np.random.default_rng(92)
    spark = np.zeros_like(X)
    for _ in range(12):
        cx, cy = rs.random(), rs.uniform(0.22, 0.78)
        dx = (np.mod(u01 - cx + 0.5, 1.0) - 0.5) * w  # wrapped, in output pixels
        dy = (v01 - cy) * h
        L = rs.uniform(4, 7)
        cross = np.exp(-(dx / 0.8) ** 2 - (dy / L) ** 2) + np.exp(-(dy / 0.8) ** 2 - (dx / L) ** 2)
        spark += rs.uniform(0.5, 0.9) * (cross * 0.7 + np.exp(-(dx ** 2 + dy ** 2) / 2.0 ** 2))
    spark = np.clip(spark, 0, 1)
    col = col * (1 - spark[..., None] * 0.7) + spark[..., None] * 0.7
    alpha = np.clip(alpha + spark * 0.3 * alpha, 0, 1) * c.border(False, True)
    A = down(alpha, ss)
    P = down(col * alpha[..., None], ss)
    C0 = down(col, ss)
    C = np.where(A[..., None] > 1e-4, P / np.maximum(A, 1e-6)[..., None], C0)
    out = np.dstack([np.clip(C, 0, 1) * 255, A * 255])
    return np.round(out).astype(np.uint8)


DAY8 = [
    ("vfx_twinkle_fb", "Flipbook 4x4 (1024 px, 16 frames, Loop): four-point star sparkle that blooms on, flares with diagonal glints and fades. Pickups, idle sparkles."),
    ("vfx_flame_fb", "Flipbook 4x4 (1024 px, 16 frames, Loop): teardrop flame lick with a bright inner core and flickering tongues, loops seamlessly. Fire and blue-flame pets."),
    ("vfx_lightning_fb", "Flipbook 4x4 (1024 px, 16 frames, Loop or Random): branching electric spark, a new jagged bolt every frame with a hot core and glow. Storm / thunder pets."),
    ("vfx_wisp", "Sprite 256x512: soft vertical wisp with a bright S-curved core line fading to both ends. Ribbons, ghost trails."),
    ("vfx_dust", "Sprite 256: soft cloudy puff with uneven noisy edges, lit from the top left. Dust, mist, landing puffs."),
    ("vfx_bubble", "Sprite 256: clear bubble with a faint fill, bright rim, highlight arc and glint dot. Jelly, shark, slime pets."),
    ("vfx_feather", "Sprite 256: single diagonal feather with quill, split vanes and downy base. Birds, wings, pegasus, griffin."),
    ("vfx_petal", "Sprite 256: soft cherry-blossom petal with a notched tip and faint veins. Zone 1 petals, bunny."),
    ("vfx_snowflake", "Sprite 256: six-arm ice crystal with side branches, hexagon heart and bright centre. Ice dust, moon rabbit, lunar."),
    ("vfx_heart", "Sprite 256: chunky rounded heart with top-left highlight and soft glow. Cute pets, affection pops."),
    ("vfx_gear", "Sprite 256: nine-tooth cog with a centre hole, hub groove and bevel shading. MechaDog, OrbitDrone."),
    ("vfx_rune_ring", "Sprite 1024: summoning circle (double rings, band of invented glyphs, octagram with star points), lies flat. Mythic / Secret reveals."),
    ("vfx_vortex", "Sprite 512: four-arm spiral swirl brightening to the centre, spun with Rotation. Implosions, portals."),
    ("vfx_nebula", "Sprite 512: cloudy cosmic puff with fractal inner brightness, irregular outline and a few star specks. Cosmic motes, Secret reveal."),
    ("vfx_raindrop", "Sprite 64x256: thin vertical rain streak, bright head at the bottom, tail fading upward. Rain, storm pets."),
    ("vfx_trail_soft", "Trail strip 512x128: bright at the left (U 0) fading to nothing at the right, soft in V with a sharp inner bright line and five specks fading along U. Pet and wing trails."),
    ("vfx_godray", "Beam strip 512x256, tiles in U: soft light rays of varied width and brightness, soft top and bottom. Legendary god rays."),
    ("vfx_rainbow", "Beam strip 512x128, tiles in U, COLOURED (use white Color): red-to-violet band across V with soft edges and faint sparkle. Pegasus rainbow trails."),
]

SPRITES8 = {  # name: (fn, w, h, ss, fade x, fade y)
    "vfx_wisp": (wisp, 256, 512, 3, True, True),
    "vfx_dust": (dust, 256, 256, 3, True, True),
    "vfx_bubble": (bubble, 256, 256, 3, True, True),
    "vfx_feather": (feather, 256, 256, 4, True, True),
    "vfx_petal": (petal, 256, 256, 4, True, True),
    "vfx_snowflake": (snowflake, 256, 256, 4, True, True),
    "vfx_heart": (heart, 256, 256, 3, True, True),
    "vfx_gear": (gear, 256, 256, 4, True, True),
    "vfx_rune_ring": (rune_ring, 1024, 1024, 2, True, True),
    "vfx_vortex": (vortex, 512, 512, 3, True, True),
    "vfx_nebula": (nebula, 512, 512, 2, True, True),
    "vfx_raindrop": (raindrop, 64, 256, 4, True, True),
    "vfx_trail_soft": (trail_soft, 512, 128, 4, True, True),
    "vfx_godray": (godray, 512, 256, 2, False, True),
}
STRIPS8 = {"vfx_godray", "vfx_rainbow"}

TINTS8 = {  # (tint on the night sky, tint on the day sky)
    "vfx_twinkle_fb": ((255, 236, 150), (255, 150, 40)), "vfx_flame_fb": ((255, 150, 50), (60, 120, 255)),
    "vfx_lightning_fb": ((130, 220, 255), (150, 90, 255)), "vfx_wisp": ((170, 255, 230), (120, 80, 220)),
    "vfx_dust": ((235, 220, 200), (150, 130, 110)), "vfx_bubble": ((150, 230, 255), (40, 140, 220)),
    "vfx_feather": ((255, 255, 255), (230, 170, 80)), "vfx_petal": ((255, 190, 215), (255, 120, 170)),
    "vfx_snowflake": ((190, 235, 255), (60, 150, 230)), "vfx_heart": ((255, 120, 160), (255, 70, 120)),
    "vfx_gear": ((210, 220, 235), (240, 170, 60)), "vfx_rune_ring": ((180, 140, 255), (255, 200, 80)),
    "vfx_vortex": ((160, 120, 255), (40, 200, 200)), "vfx_nebula": ((200, 140, 255), (90, 110, 230)),
    "vfx_raindrop": ((170, 210, 255), (60, 110, 200)), "vfx_trail_soft": ((120, 230, 255), (255, 120, 60)),
    "vfx_godray": ((255, 225, 140), (255, 190, 60)), "vfx_rainbow": ((255, 255, 255), (255, 255, 255)),
}
NAVY, SKY = (14, 20, 36), (150, 205, 245)


def over(im, color, bg):
    """normal alpha blend of the tinted texture over a flat background"""
    a = np.asarray(im.convert("RGBA")).astype(np.float32) / 255
    rgb = a[..., :3] * np.array(color, np.float32) / 255
    out = np.array(bg, np.float32) / 255 * (1 - a[..., 3:4]) + rgb * a[..., 3:4]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGB")


def check8(names):
    """alpha is 0 along every border of every sprite and flipbook cell; beam strips: 0 top/bottom and left col ~ right col"""
    bad = []
    for n in names:
        a = np.asarray(Image.open(VFX / f"{n}.png").convert("RGBA")).astype(np.int16)
        al = a[..., 3]
        if n.endswith("_fb"):
            g = al.shape[0] // CELL  # grid per sheet: 4 for the 1024 books, 2 for the 512 cube sheet
            cells = [al[r * CELL:(r + 1) * CELL, k * CELL:(k + 1) * CELL] for r in range(g) for k in range(g)]
            m = max(max(c[0].max(), c[-1].max(), c[:, 0].max(), c[:, -1].max()) for c in cells)
            ok = m == 0
            msg = f"cell border max alpha {m}"
        elif n in STRIPS8:
            tb = max(al[0].max(), al[-1].max())
            wrap = np.abs(a[:, 0] - a[:, -1]).max()
            inner = np.abs(np.diff(a, axis=1)).max()
            ok = tb == 0 and wrap <= max(inner, 2)
            msg = f"top/bottom max alpha {tb}, wrap step {wrap} (largest inner step {inner})"
        else:
            m = max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max())
            ok = m == 0
            msg = f"border max alpha {m}"
        kb = (VFX / f"{n}.png").stat().st_size // 1024
        print(f"  {'ok ' if ok else 'BAD'} {n:18s} {a.shape[1]}x{a.shape[0]} {kb:4d} KB  {msg}")
        if not ok:
            bad.append(n)
    return bad


def day8():
    VFX.mkdir(parents=True, exist_ok=True)
    QA8.mkdir(parents=True, exist_ok=True)
    books = {
        "vfx_twinkle_fb": flipbook8("vfx_twinkle_fb", twinkle_frame, ss=3),
        "vfx_flame_fb": flipbook8("vfx_flame_fb", flame_frame, ss=3),
        "vfx_lightning_fb": flipbook8("vfx_lightning_fb", lightning_frame, ss=3),
    }
    for name, (fn, w, h, ss, fx, fy) in SPRITES8.items():
        save8(name, render8(fn, w, h, ss, fx, fy))
    save8("vfx_rainbow", rainbow())
    # manifest: keep every other entry as it is, replace / append the Day 8 ones by name (re-running never duplicates)
    mf = VFX / "manifest.json"
    man = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else []
    new = {n: {"file": f"{n}.png", "name": n, "use": u} for n, u in DAY8}
    man = [new.pop(e["name"]) if e["name"] in new else e for e in man] + [new[n] for n, _ in DAY8 if n in new]
    mf.write_text(json.dumps(man, indent=1), encoding="utf-8")
    # GIFs: each flipbook played twice, tinted, on the night sky (16 frames at ~50 ms)
    for name, cells in books.items():
        col = TINTS8[name][0]
        frames = [over(Image.fromarray(cl, "RGBA"), col, NAVY) for cl in cells] * 2
        frames[0].save(QA8 / f"{name}.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
    sheet8()
    bad = check8([n for n, _ in DAY8])
    print("day8:", len(DAY8), "textures", "BORDER PROBLEMS: " + ", ".join(bad) if bad else "all borders clean")


def sheet8(names=tuple(n for n, _ in DAY8), tints=TINTS8, out=QA8 / "vfx_day8_sheet.png", add=()):
    """every texture: white on the night sky | tinted on the night sky | second tint on the day sky, labelled; names in
    `add` are blended additively (LightEmission 1), the rest normally"""
    from PIL import ImageDraw, ImageFont
    font = ImageFont.load_default(size=22)
    items = []
    for name in names:
        im = Image.open(VFX / f"{name}.png").convert("RGBA")
        if name.endswith("_fb"):
            im = im.resize((512, 512), Image.LANCZOS)
        elif name in STRIPS8:  # two repeats side by side show the seamless wrap
            two = Image.new("RGBA", (im.width * 2, im.height)); two.paste(im, (0, 0)); two.paste(im, (im.width, 0))
            im = two.resize((512, 512 * im.height // (im.width * 2)), Image.LANCZOS)
        elif max(im.size) > 256:
            k = 256 / max(im.size) if name not in ("vfx_wisp", "vfx_trail_soft") else 1
            im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS) if k != 1 else im
        items.append((name, im))
    pad, lab, W = 16, 30, 3300
    x = y = pad
    rowh = 0
    placed = []
    for name, im in items:
        bw = max(im.width, 128) + 8
        bh = im.height + 8
        tw = bw * 3 + 8 * 2
        if x + tw > W - pad:
            x, y, rowh = pad, y + rowh + pad, 0
        placed.append((name, im, x, y, bw, bh))
        x += tw + pad * 2
        rowh = max(rowh, bh + lab)
    sheet = Image.new("RGB", (W, y + rowh + pad), (40, 44, 56))
    dr = ImageDraw.Draw(sheet)
    for name, im, x, y, bw, bh in placed:
        dr.text((x, y + 2), name + ("  (additive)" if name in add else ""), fill=(235, 238, 245), font=font)
        t1, t2 = tints[name]
        blend = over_dark if name in add else over
        for j, (col, bg) in enumerate([((255, 255, 255), NAVY), (t1, NAVY), (t2, SKY)]):
            panel = Image.new("RGB", (bw, bh), bg)
            ox, oy = (bw - im.width) // 2, (bh - im.height) // 2
            panel.paste(blend(im, col, bg), (ox, oy))
            sheet.paste(panel, (x + j * (bw + 8), y + lab))
    sheet.save(out, optimize=True)


# Day 12 ---------------------------------------------------------------------------------------------------------------
QA12 = ROOT / "qa" / "vfx_day12"


def poly_sd(c, pts):
    """signed distance to a closed polygon of (x, y) points, negative inside (even-odd fill)"""
    X, Y = c.X, c.Y
    D = np.full(X.shape, 1e3, np.float32)
    inside = np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
        np.minimum(D, np.hypot(X - ax - t * dx, Y - ay - t * dy), out=D)
        inside ^= ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * dx / (dy if dy else 1e-12))
    return np.where(inside, -D, D)


IMPACT_K = np.random.default_rng(121).uniform(0.7, 1.0, 9)


def impact_frame(c, i):
    t = i / 16  # never 1, so the last frame still shows the tips
    R = 0.25 + 0.67 * (1 - (1 - t) ** 3)
    k = IMPACT_K / IMPACT_K.max()
    pts = []
    for j in range(9):
        a0, a1 = -np.pi / 2 + 2 * np.pi * j / 9, -np.pi / 2 + 2 * np.pi * (j + 0.5) / 9
        pts += [(R * k[j] * np.cos(a0), R * k[j] * np.sin(a0)), (0.45 * R * np.cos(a1), 0.45 * R * np.sin(a1))]
    px = c.px
    alpha = smooth(0.75 * px, -0.75 * px, poly_sd(c, pts))
    if t > 0.35:  # a hole opens from the middle: the last frames are tips flying out
        H = 0.9 * R * ((t - 0.35) / 0.65) ** 0.8
        alpha = alpha * smooth(H - 0.75 * px, H + 0.75 * px, c.R)
    lum = 1 - 0.3 * np.clip(c.R / R, 0, 1) ** 1.5
    return lum, alpha * (1 - t) ** 0.6


def confetti_frame(c, i):
    cs = np.cos(np.pi * i / 8)
    hl, hh = 0.62, 0.26 * max(abs(cs), 0.08)  # half sizes: the strip is 0.62 x 0.26 of the 2-unit cell
    a, b = rot(c.X, c.Y, np.radians(12 * np.sin(2 * np.pi * i / 16)))
    rc = min(0.07, hh)
    qx, qy = np.abs(a) - hl + rc, np.abs(b) - hh + rc
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rc
    px = c.px
    alpha = smooth(0.6 * px, -0.6 * px, sd)
    side = 1.0 if cs >= 0 else -1.0  # the lit edge is one physical edge, so it swaps screen side when the back shows
    line_ = np.exp(-((b * side - (hh - 1.8 * px)) / (0.9 * px)) ** 2)
    body = 0.92 if cs >= 0 else 0.62  # front a touch under 1 so the light edge line still shows on it
    return body + (1 - body) * line_, alpha


CUBES = [(15, 0), (40, 0), (65, 0), (30, 20)]  # (yaw, roll) in degrees, one per cell


def cube_frame(c, i):
    yaw, roll = np.radians(CUBES[i])
    el = np.radians(30)  # camera looks down 30 degrees, so the top face shows

    def tf(p):
        x, y, z = p
        x, z = x * np.cos(yaw) + z * np.sin(yaw), -x * np.sin(yaw) + z * np.cos(yaw)
        x, y = x * np.cos(roll) - y * np.sin(roll), x * np.sin(roll) + y * np.cos(roll)
        return x, y * np.cos(el) - z * np.sin(el), y * np.sin(el) + z * np.cos(el)

    corners = np.array([tf((x, y, z)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
    w, h = np.ptp(corners[:, 0]), np.ptp(corners[:, 1])
    sc = 1.4 / max(w, h)  # the cube fills 70 % of its cell
    mx, my = (corners[:, 0].max() + corners[:, 0].min()) / 2, (corners[:, 1].max() + corners[:, 1].min()) / 2
    faces = []
    for ax in range(3):
        for sg in (-1, 1):
            n = [0, 0, 0]; n[ax] = sg
            nx, ny, nz = tf(n)
            if nz <= 1e-6:
                continue
            b_, c_ = [k for k in range(3) if k != ax]
            poly = []
            for p, q in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                v = [0, 0, 0]; v[ax], v[b_], v[c_] = sg, p, q
                x, y, _ = tf(v)
                poly.append(((x - mx) * sc, -(y - my) * sc))  # screen y runs down
            faces.append((ny, np.mean([p[0] for p in poly]), poly))
    faces.sort(key=lambda f: -f[0])
    lums = [1.0] + [0.78, 0.56][:len(faces) - 1]  # top, then left / right by screen position
    order = [faces[0]] + sorted(faces[1:], key=lambda f: f[1])
    lumf = np.full(c.X.shape, 0.4, np.float32)
    sdu = np.full(c.X.shape, 1e3, np.float32)
    D = np.full(c.X.shape, 1e3, np.float32)
    for (_, _, poly), L in zip(order, lums):
        sd = poly_sd(c, poly)
        lumf = np.where(sd < 0, L, lumf)
        sdu, D = np.minimum(sdu, sd), np.minimum(D, np.abs(sd))
    px = c.px
    alpha = smooth(1.35 * px, 0.15 * px, sdu)  # grown by half the outline so the dark edge is not cut in half
    e = smooth(1.25 * px, 0.25 * px, D)  # 1.5 px dark edges, outline and creases
    return lumf * (1 - e) + 0.4 * e, alpha


def ring_hd(c):
    r, px = c.R, c.px
    nz = Noise(131, period=24, octaves=3)
    n = nz.fbm(np.mod(c.A / (2 * np.pi), 1.0) * 24, 3.5)  # 24 lumps round the circle, wraps without a seam
    m = 1 + 0.18 * (2 * (n - n.min()) / (n.max() - n.min()) - 1)
    lead = smooth(0.009 + 0.6 * px, 0.009 - 0.6 * px, np.abs(r - 0.86))
    r0 = 0.851 - 0.06 * m
    body = 0.6 * m * smooth(r0, 0.851, r) ** 1.5 * smooth(0.87, 0.86, r)
    haze = 0.1 * smooth(0.55, 0.85, r) ** 1.5 * smooth(0.87, 0.85, r)
    alpha = np.maximum(lead, body) + haze
    return 0.82 + 0.18 * lead, alpha


def star5(c):
    Ro, rc, oy = 0.78, 0.09, 0.05
    pts = []
    for j in range(5):
        a0, a1 = -np.pi / 2 + 2 * np.pi * j / 5, -np.pi / 2 + 2 * np.pi * (j + 0.5) / 5
        pts += [(Ro * np.cos(a0), Ro * np.sin(a0) + oy), (0.5 * Ro * np.cos(a1), 0.5 * Ro * np.sin(a1) + oy)]
    sd = poly_sd(c, pts) - rc  # grown by rc: round tips
    px = c.px
    alpha = smooth(0.6 * px, -0.6 * px, sd)
    shade = 0.97 - 0.17 * smooth(-0.7, 0.8, c.Y)
    ar, aa = np.hypot(c.X, c.Y - oy), np.arctan2(c.Y - oy, c.X)
    da = np.angle(np.exp(1j * (aa + 3 * np.pi / 4)))  # 0 toward the top left
    taper = np.clip(1 - (da / 0.6) ** 2, 0, 1)
    hw = 0.035 * taper
    hl = smooth(hw + px, hw - px, np.abs(ar - 0.3)) * (taper > 0)
    e = smooth(-2.6 * px, -1.4 * px, sd)  # 2 px dark edge
    lum = (shade + (1 - shade) * hl) * (1 - e) + 0.45 * e
    return lum, alpha


DAY12 = [
    ("vfx_impact_fb", "Flipbook 4x4 (1024 px, 16 frames, OneShot): toon hit star, nine uneven points that burst out, then a hole opens from the middle and the tips fly apart. Every impact."),
    ("vfx_confetti_fb", "Flipbook 4x4 (1024 px, 16 frames, Loop, random start): one rounded paper strip that turns over and tilts, light front, darker back, a light line on one long edge. Shaded: LightEmission 0. Celebrations, 3D and UI."),
    ("vfx_cubes_fb", "Flipbook 2x2 (512 px, 4 frames, one random frame per particle): a voxel cube from four angles, flat faces (top 1.0, left 0.78, right 0.56) with dark edges. Shaded: LightEmission 0. Gift box, gate, merge, Rare and Epic bursts."),
    ("vfx_ring_hd", "Sprite 512: sharp bright lead ring at radius 0.86, a lumpy softer body just inside it and a faint inner haze. Rings grown by Size, UI rings."),
    ("vfx_star5", "Sprite 256: chunky five-point star with rounded tips, a dark 2 px edge and a top-left highlight arc. Shaded: LightEmission 0. Gold stars on the bright sky."),
]
REDRAW12 = ["vfx_trail_soft", "vfx_flame_fb"]
TINTS12 = {
    "vfx_impact_fb": ((255, 230, 140), (255, 140, 40)), "vfx_confetti_fb": ((255, 90, 150), (255, 200, 40)),
    "vfx_cubes_fb": ((110, 220, 255), (235, 70, 90)), "vfx_ring_hd": ((140, 230, 255), (255, 210, 90)),
    "vfx_star5": ((255, 215, 70), (255, 200, 40)),
    "vfx_trail_soft": TINTS8["vfx_trail_soft"], "vfx_flame_fb": TINTS8["vfx_flame_fb"],
}
ADD12 = {"vfx_impact_fb", "vfx_ring_hd", "vfx_trail_soft", "vfx_flame_fb"}  # LightEmission 1; the rest are shaded


def day12():
    VFX.mkdir(parents=True, exist_ok=True)
    QA12.mkdir(parents=True, exist_ok=True)
    books = {
        "vfx_impact_fb": flipbook8("vfx_impact_fb", impact_frame, ss=3),
        "vfx_confetti_fb": flipbook8("vfx_confetti_fb", confetti_frame, ss=3),
        "vfx_flame_fb": flipbook8("vfx_flame_fb", flame_frame, ss=3),
    }
    flipbook8("vfx_cubes_fb", cube_frame, ss=4, frames=4, grid=2)
    save8("vfx_ring_hd", render8(ring_hd, 512, 512, 3))
    save8("vfx_star5", render8(star5, 256, 256, 4))
    save8("vfx_trail_soft", render8(*SPRITES8["vfx_trail_soft"]))
    # manifest: same merge as Day 8 (new names appended, redraws replaced in place)
    uses = dict(DAY8) | dict(DAY12)
    names = [n for n, _ in DAY12] + REDRAW12
    mf = VFX / "manifest.json"
    man = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else []
    new = {n: {"file": f"{n}.png", "name": n, "use": uses[n]} for n in names}
    man = [new.pop(e["name"]) if e["name"] in new else e for e in man] + [new[n] for n in names if n in new]
    mf.write_text(json.dumps(man, indent=1), encoding="utf-8")
    for name, cells in books.items():
        col = TINTS12[name][0]
        frames = [over_dark(Image.fromarray(cl, "RGBA"), col, NAVY) if name in ADD12 else over(Image.fromarray(cl, "RGBA"), col, NAVY)
                  for cl in cells] * 2
        frames[0].save(QA12 / f"{name}.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
    sheet8(names, TINTS12, QA12 / "sheet.png", ADD12)
    bad = check8(names)
    print("day12:", len(names), "textures", "BORDER PROBLEMS: " + ", ".join(bad) if bad else "all borders clean")


# Day 18 ---------------------------------------------------------------------------------------------------------------
QA18 = ROOT / "qa" / "vfx_day18"
STRIPS8.update({"vfx_grid", "vfx_ring_bands", "vfx_caustic"})  # tile in U like the Day 8 strips (sheet8 / check8)


def render_rgb(fn, w, h, ss=3):
    """render8 for a COLOURED texture: fn(ctx) -> (rgb H x W x 3 in 0..1, alpha). The colour is averaged with alpha
    weights, so soft edges keep the colour of the shape."""
    c = Ctx(w, h, ss)
    col, alpha = fn(c)
    alpha = np.clip(alpha, 0, 1) * c.border()
    A, P, C0 = down(alpha, ss), down(col * alpha[..., None], ss), down(col, ss)
    C = np.where(A[..., None] > 1e-4, P / np.maximum(A, 1e-6)[..., None], C0)
    return np.round(np.dstack([np.clip(C, 0, 1) * 255, A * 255])).astype(np.uint8)


def petal_frame(c, i):
    """the Day 8 petal turning over about its long axis once a loop (full width, edge-on, back, edge-on) while it sways"""
    th = 2 * np.pi * i / 16
    k = np.cos(th)
    ak = max(abs(k), 0.1)  # never thinner than a tenth: edge-on is a sliver, not nothing
    X, Y = rot(c.X, c.Y, np.radians(-22 + 16 * np.sin(th + 0.7)))
    X = X / ak
    yu = -Y + 0.02
    q = (yu + 0.78) / 1.5
    notch = 0.13 * np.clip(1 - np.abs(X) / 0.13, 0, 1) ** 1.4
    qn = q + notch
    w = 0.54 * np.sin(np.pi * np.clip(qn, 0, 1) ** 0.75) ** 0.7 * (qn > 0) * (qn < 1)
    frac = np.abs(X) / np.maximum(w, 1e-4)
    body = smooth(1.0, 0.95, frac) * (w > 1e-3)
    phi = np.arctan2(X, yu + 0.85)
    veins = 1 - 0.05 * np.cos(phi * 16) ** 8 * smooth(0.15, 0.5, q) * smooth(0.95, 0.75, q) * smooth(0.9, 0.5, frac)
    cup = 0.1 * np.sin(th) * np.clip(X / np.maximum(w, 1e-4), -1, 1)  # the cupped petal lights one half as it turns
    face = 1.0 if k >= 0 else 0.8  # the back is in its own shade
    lum = (0.8 + 0.2 * smooth(0.0, 0.9, q) - 0.08 * frac ** 3 + cup) * veins * face
    return lum, body * (0.78 + 0.2 * smooth(0.0, 0.35, q))


def feather_frame(c, i):
    """COLOURED: a white feather with a gold tip lying flat and rocking like a boat as it falls: it slides to one side,
    that end tips up, and it swings back (one swing each way per loop)"""
    th = 2 * np.pi * i / 16
    sw = np.sin(th)
    X, Y = c.X - 0.17 * sw, c.Y - 0.04 + 0.09 * sw * sw
    s, t = rot(X, Y, -np.radians(27) * sw)  # s along the quill (root left, tip right), t across (down)
    tt = (t + 0.14 * s * s - 0.03) / (0.86 + 0.14 * np.cos(th))  # the quill bows up at both ends; the vane tilts a little
    px = c.px
    s0, s1, v0, v1 = -0.74, 0.7, -0.46, 0.7
    f = np.clip((s - s0) / (s1 - s0), 0, 1)
    ws = 0.016 - 0.011 * f
    shaft = smooth(ws + px * 0.7, ws - px * 0.7, np.abs(tt)) * smooth(s0 - 0.01, s0 + 0.03, s) * smooth(s1 + 0.02, s1 - 0.04, s)
    q = np.clip((s - v0) / (v1 - v0), 0, 1)
    under = tt > 0
    w = np.where(under, 0.25, 0.17) * np.sin(np.pi * np.clip(q, 1e-4, 1) ** 0.72) ** 0.65 * (s > v0)
    b = s - 0.6 * np.abs(tt)  # barbs sweep toward the tip
    nz = Noise(187)
    frac = np.abs(tt) / np.maximum(w, 1e-4) + 0.07 * (nz.fbm(b * 8 + under * 3.0, 1.5, octaves=3) - 0.5)
    vane = smooth(1.0, 0.88, frac) * (w > 1e-3)
    gaps = np.zeros_like(s)
    for bi in (-0.1, 0.27):
        gaps = np.maximum(gaps, (~under) * np.exp(-((b - bi) / 0.014) ** 2) * smooth(0.25, 0.6, frac))
    for bi in (0.06, 0.42):
        gaps = np.maximum(gaps, under * np.exp(-((b - bi) / 0.014) ** 2) * smooth(0.25, 0.6, frac))
    vane = vane * (1 - gaps)
    alpha = np.maximum(vane * 0.95, shaft)

    def mix(a, bcol, k):
        return a * (1 - k[..., None]) + np.array(bcol, np.float32) * k[..., None]

    col = np.broadcast_to(np.array((1.0, 0.985, 0.95), np.float32), s.shape + (3,))
    col = mix(col, (0.93, 0.86, 0.72), 0.5 * smooth(0.3, 1.0, frac) * under)  # shade under the quill
    col = mix(col, (1.0, 0.76, 0.26), smooth(0.5, 0.84, q))  # gold tip
    col = mix(col, (0.93, 0.6, 0.16), smooth(0.84, 1.0, q))
    col = col * (1 - 0.16 * smooth(0.78, 1.0, frac))[..., None] * (0.95 + 0.05 * np.cos(b * 2 * np.pi / 0.035))[..., None]
    col = mix(col, (0.86, 0.7, 0.44), (shaft > vane * 0.95).astype(np.float32))
    return col, alpha


# sixteen line figures (x right, y down, about -0.75..0.75): the twelve signs, then the Plough, Orion, Cassiopeia and the
# Swan. Rough shapes from memory, drawn to read as constellations, not to chart the sky. (points, edges, bright stars)
CONSTELLATIONS = [
    ([(-0.62, 0.22), (-0.05, -0.12), (0.42, -0.2), (0.6, -0.02)], [(0, 1), (1, 2), (2, 3)], [1]),  # Ram
    ([(0.25, 0.12), (0.02, -0.1), (-0.02, 0.2), (-0.66, -0.6), (-0.74, -0.2), (0.55, 0.3), (0.72, 0.56)],
     [(0, 1), (0, 2), (1, 3), (2, 4), (0, 5), (5, 6)], [2, 3]),  # Bull
    ([(-0.38, -0.62), (0.02, -0.66), (-0.42, -0.2), (0.08, -0.22), (-0.48, 0.28), (0.2, 0.2), (-0.56, 0.66), (0.3, 0.62)],
     [(0, 2), (2, 4), (4, 6), (1, 3), (3, 5), (5, 7), (2, 3), (0, 1)], [0, 1]),  # Twins
    ([(0.0, 0.02), (0.04, -0.6), (-0.5, 0.5), (0.46, 0.54), (0.02, -0.28)], [(0, 4), (4, 1), (0, 2), (0, 3)], [0]),  # Crab
    ([(0.42, 0.34), (0.36, 0.02), (0.2, -0.18), (0.3, -0.45), (0.52, -0.62), (0.66, -0.48), (-0.42, -0.1), (-0.72, 0.2), (-0.4, 0.28)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7), (7, 8), (8, 0), (6, 8)], [0, 7]),  # Lion
    ([(-0.1, 0.6), (-0.02, 0.2), (0.1, -0.1), (0.42, -0.22), (-0.05, -0.58), (-0.38, 0.0), (-0.64, 0.24), (0.68, -0.44), (0.3, 0.42)],
     [(0, 1), (1, 2), (2, 3), (3, 7), (2, 4), (1, 5), (5, 6), (1, 8)], [0]),  # Maiden
    ([(-0.05, 0.12), (0.1, -0.55), (0.52, -0.05), (-0.5, 0.6), (0.56, 0.56)], [(0, 1), (1, 2), (2, 0), (0, 3), (2, 4)], [1]),  # Scales
    ([(-0.66, -0.58), (-0.7, -0.34), (-0.68, -0.1), (-0.4, -0.24), (-0.24, -0.04), (-0.1, 0.2), (-0.02, 0.44), (0.14, 0.62), (0.38, 0.66),
      (0.57, 0.52), (0.62, 0.3), (0.5, 0.2)],
     [(0, 1), (1, 2), (1, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11)], [3]),  # Scorpion
    ([(-0.3, 0.32), (0.25, 0.36), (0.45, 0.05), (0.12, -0.3), (-0.2, -0.04), (-0.5, -0.12), (-0.62, 0.2), (0.72, -0.08)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (4, 5), (5, 6), (6, 0), (2, 7), (1, 7), (4, 2)], [1]),  # Archer (the teapot)
    ([(-0.72, -0.36), (-0.56, -0.1), (-0.1, 0.46), (0.3, 0.42), (0.72, -0.06), (0.5, -0.22), (0.0, -0.2)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0)], [4]),  # Sea-goat
    ([(-0.7, -0.3), (-0.36, -0.44), (-0.06, -0.3), (0.1, -0.54), (0.28, -0.32), (0.52, -0.46), (-0.12, 0.06), (0.14, 0.3), (-0.06, 0.54), (0.3, 0.7)],
     [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (2, 6), (6, 7), (7, 8), (8, 9)], [1]),  # Water-bearer
    ([(0.5, -0.62), (0.64, -0.5), (0.6, -0.33), (0.42, -0.3), (0.36, -0.48), (0.1, -0.05), (-0.28, 0.34), (-0.58, 0.62), (-0.54, 0.16),
      (-0.5, -0.26), (-0.42, -0.56), (-0.62, -0.52)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (3, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 9)], [7]),  # Fishes
    ([(-0.72, -0.2), (-0.42, -0.32), (-0.16, -0.22), (0.1, -0.08), (0.18, 0.26), (0.6, 0.3), (0.62, -0.06)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)], [0, 5, 6]),  # the Plough
    ([(-0.36, -0.52), (0.3, -0.48), (-0.17, 0.0), (0.0, 0.03), (0.17, 0.06), (-0.3, 0.62), (0.36, 0.58), (-0.02, -0.72)],
     [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 7), (1, 7), (0, 1)], [0, 6]),  # Orion
    ([(-0.7, -0.2), (-0.36, 0.22), (-0.02, -0.1), (0.34, 0.28), (0.7, -0.24)], [(0, 1), (1, 2), (2, 3), (3, 4)], [1, 3]),  # Cassiopeia
    ([(0.0, -0.64), (0.0, -0.18), (0.04, 0.66), (-0.64, -0.32), (-0.32, -0.27), (0.34, -0.08), (0.66, 0.1), (0.02, 0.24)],
     [(0, 1), (1, 7), (7, 2), (3, 4), (4, 1), (1, 5), (5, 6)], [0, 2]),  # the Swan
]


def constellation_frame(c, i):
    pts, edges, bright = CONSTELLATIONS[i]
    gap = 0.07  # a line stops short of its stars
    segs = []
    for a, b in edges:
        (ax, ay), (bx, by) = pts[a], pts[b]
        L = np.hypot(bx - ax, by - ay)
        if L > 2.4 * gap:
            ux, uy = (bx - ax) / L, (by - ay) / L
            segs.append((ax + ux * gap, ay + uy * gap, bx - ux * gap, by - uy * gap))
    d = c.seg_dist(segs, 0.1)
    lines = 0.62 * smooth(0.012 + c.px * 0.7, 0.012 - c.px * 0.7, d) + 0.16 * np.exp(-(d / 0.035) ** 2)
    stars = np.zeros_like(c.X)
    for j, (sx, sy) in enumerate(pts):
        dx, dy = c.X - sx, c.Y - sy
        r = np.hypot(dx, dy)
        big = j in bright
        rc = 0.05 if big else 0.032
        stars = stars + smooth(rc + c.px, rc - c.px, r) + (0.5 if big else 0.3) * np.exp(-(r / (rc * 2.6)) ** 2)
        if big:  # a four-point glint on the brightest stars
            stars = stars + 0.9 * (spike(dx, dy, 0.2, 0.014, c.px) + spike(dy, dx, 0.2, 0.014, c.px))
    return 0.72 + 0.28 * np.clip(stars, 0, 1), lines + stars


def grains(c):
    """a loose clump of fine grains, denser toward the middle: sand, ice dust (firm dots big enough to survive being
    drawn 40-60 px wide)"""
    rs = np.random.default_rng(183)
    X, Y, px = c.X, c.Y, c.px
    a, glow = np.zeros_like(X), np.zeros_like(X)
    for _ in range(30):
        ang, rad = rs.uniform(0, 2 * np.pi), 0.7 * rs.uniform(0, 1) ** 0.8
        r, b = rs.uniform(4.0, 7.5) * px, rs.uniform(0.5, 1.0)
        d = np.hypot(X - rad * np.cos(ang), Y - rad * np.sin(ang) * 0.9)
        a = np.maximum(a, b * smooth(r + 0.7 * px, r - 0.7 * px, d))
        glow = glow + 0.22 * b * np.exp(-(d / (2.4 * r)) ** 2)
    return 0.8 + 0.2 * np.clip(a, 0, 1), a + glow + 0.04 * np.exp(-(c.R / 0.5) ** 2)


def grid(c):
    """Beam strip 256x256, tiles in U: a glowing square grid, four cells across V (rails at 1/8, 3/8, 5/8, 7/8) and four
    cells per tile along U, brighter nodes where the lines cross"""
    u, v = (c.X + 1) / 2, (c.Y + 1) / 2
    n = 256.0  # distances below are in output pixels
    dv = np.abs(np.mod(v - 0.125 + 0.125, 0.25) - 0.125) * n
    du = np.abs(np.mod(u - 0.125 + 0.125, 0.25) - 0.125) * n
    inside = smooth(0.125 - 0.012, 0.125 + 0.004, v) * smooth(0.875 + 0.012, 0.875 - 0.004, v)  # cross lines end on the outer rails
    rails = smooth(0.06, 0.1, v) * smooth(0.94, 0.9, v)

    def line(d):
        return smooth(2.3, 1.2, d), 0.42 * np.exp(-(d / 7.0) ** 2)

    c1, g1 = line(dv)
    c2, g2 = line(du)
    node = 0.7 * np.exp(-(du * du + dv * dv) / 5.5 ** 2)
    core = np.maximum(c1 * rails, c2 * inside)
    alpha = core + g1 * rails + g2 * inside + node * inside
    return 0.72 + 0.28 * np.clip(core + node, 0, 1), alpha


def ring_bands(c):
    """Beam strip 512x128, tiles in U: a planet's rings seen along their length: broad bands of fine lanes across V
    with dark gaps between them, a little clumpy along U, a few ice glints"""
    u, v = (c.X + 1) / 2, (c.Y + 0.25) / 0.5

    def band(a, b, k, soft=0.012):
        return k * smooth(a - soft, a + soft, v) * smooth(b + soft, b - soft, v)

    prof = band(0.1, 0.24, 0.32) + band(0.265, 0.52, 1.0) + band(0.57, 0.725, 0.72) + band(0.75, 0.82, 0.6) + band(0.885, 0.9, 0.5, 0.006)
    rs = np.random.default_rng(181)
    lanes = np.interp(v, np.linspace(0, 1, 81), rs.uniform(0.5, 1.0, 81))  # the same lanes all along the strip
    nz = Noise(182, period=8)
    clump = nz.fbm(u * 8, v * 3 + 2, octaves=3)
    alpha = prof * lanes * (0.78 + 0.34 * clump)
    glint = np.zeros_like(u)
    for _ in range(14):
        cx, cy = rs.random(), rs.uniform(0.14, 0.8)
        dx = (np.mod(u - cx + 0.5, 1.0) - 0.5) * 512  # wrapped, in output pixels
        dy = (v - cy) * 128
        glint = glint + rs.uniform(0.4, 0.9) * (np.exp(-(dx / 0.9) ** 2 - (dy / 5.0) ** 2) + np.exp(-(dy / 0.9) ** 2 - (dx / 5.0) ** 2)
                                               + np.exp(-(dx * dx + dy * dy) / 2.2 ** 2))
    glint = np.clip(glint, 0, 1) * (prof > 0.05)
    return 0.7 + 0.3 * np.clip(lanes * 0.6 + glint, 0, 1), alpha * 0.9 + 0.6 * glint


def caustic(c):
    """Beam strip 512x512, tiles in U: the net of light under a rippled water surface. Bright ridges where two cells of
    jittered points meet (second-nearest minus nearest distance), a coarse net with a fine one inside it, both bent by a
    periodic noise so no ridge runs straight"""
    u, v = (c.X + 1) / 2, (c.Y + 1) / 2
    nz = Noise(188, period=8)
    u = u + 0.03 * (nz.fbm(u * 8, v * 8 + 3, octaves=3) - 0.5)
    v = v + 0.03 * (nz.fbm(u * 8 + 4, v * 8, octaves=3) - 0.5)

    def net(n, seed, wd):
        rs = np.random.default_rng(seed)
        gy, gx = np.mgrid[0:n, 0:n]
        xs = ((gx + 0.5 + rs.uniform(-0.4, 0.4, gx.shape)) / n).ravel()
        ys = ((gy + 0.5 + rs.uniform(-0.4, 0.4, gy.shape)) / n).ravel()
        f1 = np.full(u.shape, 9.0, np.float32)
        f2 = f1.copy()
        for x0, y0 in zip(xs, ys):
            dx = np.abs(np.mod(u - x0 + 0.5, 1.0) - 0.5)  # wraps in U
            d = np.hypot(dx, v - y0).astype(np.float32)
            f2 = np.where(d < f1, f1, np.minimum(f2, d))
            f1 = np.minimum(f1, d)
        e = (f2 - f1) * n  # distance to the nearest ridge, in cells
        return np.exp(-(e / wd) ** 2) + 0.28 * np.exp(-(e / (wd * 3.5)) ** 2)

    coarse, fine = net(6, 189, 0.07), net(13, 190, 0.09)
    alpha = (coarse + 0.42 * fine * (0.5 + 0.5 * coarse)) * smooth(0.02, 0.2, v) * smooth(0.98, 0.8, v)
    return 0.78 + 0.22 * np.clip(coarse, 0, 1), alpha * 0.9


DAY18 = [
    ("vfx_petal_fb", "Flipbook 4x4 (1024 px, 16 frames, Loop, random start): the Day 8 blossom petal turning over about its long axis while it sways, the back a shade darker. Section 1 petals, leaves."),
    ("vfx_feather_fb", "Flipbook 4x4 (1024 px, 16 frames, Loop, random start), COLOURED (use white Color): a white feather with a gold tip lying flat and rocking like a boat as it falls. Section 11."),
    ("vfx_constellation_fb", "Flipbook 4x4 (1024 px, one random frame per particle): sixteen constellation line figures, thin lines that stop short of round stars, a four-point glint on the brightest. Section 12."),
    ("vfx_grains", "Sprite 256: a loose clump of 30 firm grains, denser toward the middle, with a faint glow. Rising sand, ice dust."),
    ("vfx_grid", "Beam strip 256x256, tiles in U: glowing square grid, four cells across V and four along one tile, bright nodes on the crossings, soft outer edges. Section 9 floor."),
    ("vfx_ring_bands", "Beam strip 512x128, tiles in U: planetary ring bands across V (fine lanes, dark gaps, a thin outer ringlet) with ice glints. Section 8 ring arc."),
    ("vfx_caustic", "Beam strip 512x512, tiles in U: water caustic light net, a coarse net with a finer one inside it, soft top and bottom. Section 15 ceiling."),
]
TINTS18 = {
    "vfx_petal_fb": ((255, 190, 215), (255, 120, 170)), "vfx_feather_fb": ((255, 255, 255), (255, 255, 255)),
    "vfx_constellation_fb": ((230, 248, 255), (40, 70, 140)), "vfx_grains": ((255, 226, 150), (190, 120, 40)),
    "vfx_grid": ((90, 255, 150), (60, 40, 160)), "vfx_ring_bands": ((200, 232, 255), (90, 120, 170)),
    "vfx_caustic": ((200, 255, 245), (255, 255, 255)),
}
ADD18 = {"vfx_constellation_fb", "vfx_grid", "vfx_ring_bands", "vfx_caustic"}  # LightEmission 1; the rest blend normally


def day18():
    VFX.mkdir(parents=True, exist_ok=True)
    QA18.mkdir(parents=True, exist_ok=True)
    books = {"vfx_petal_fb": flipbook8("vfx_petal_fb", petal_frame, ss=3)}
    flipbook8("vfx_constellation_fb", constellation_frame, ss=3)
    sheet = np.zeros((CELL * 4, CELL * 4, 4), np.uint8)
    cells = []
    for i in range(16):
        im = render_rgb(lambda c: feather_frame(c, i), CELL, CELL, 3)
        cells.append(im)
        r_, c_ = divmod(i, 4)
        sheet[r_ * CELL:(r_ + 1) * CELL, c_ * CELL:(c_ + 1) * CELL] = im
    save8("vfx_feather_fb", sheet)
    books["vfx_feather_fb"] = cells
    save8("vfx_grains", render8(grains, 256, 256, 4))
    save8("vfx_grid", render8(grid, 256, 256, 3, False, True))
    save8("vfx_ring_bands", render8(ring_bands, 512, 128, 3, False, True))
    save8("vfx_caustic", render8(caustic, 512, 512, 2, False, True))
    # manifest: same merge as Day 8 and Day 12 (new names appended, a re-run replaces them in place)
    names = [n for n, _ in DAY18]
    mf = VFX / "manifest.json"
    man = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else []
    new = {n: {"file": f"{n}.png", "name": n, "use": u} for n, u in DAY18}
    man = [new.pop(e["name"]) if e["name"] in new else e for e in man] + [new[n] for n in names if n in new]
    mf.write_text(json.dumps(man, indent=1), encoding="utf-8")
    for name, cl in books.items():  # the two looping books, played twice on the day sky (they are drawn for bright skies)
        frames = [over(Image.fromarray(x, "RGBA"), TINTS18[name][1], SKY) for x in cl] * 2
        frames[0].save(QA18 / f"{name}.gif", save_all=True, append_images=frames[1:], duration=62, loop=0)
    sheet8(names, TINTS18, QA18 / "sheet.png", ADD18)
    bad = check8(names)
    print("day18:", len(names), "textures", "BORDER PROBLEMS: " + ", ".join(bad) if bad else "all borders clean")


# The hub films (2026-12-21, docs/FILM_PLAN.md rows 3 to 6) ------------------------------------------------------------
def fire_strip(c):
    """Beam / Trail strip 512x256, tiles in U: a stream of fire seen from the side, long ragged tongues along U round a
    bright body, torn edges, small holes in it, a few loose licks beside it"""
    u, v = (c.X + 1) / 2, c.Y * 2  # v -1..1 across
    a, b = Noise(211, period=4), Noise(212, period=4)
    warp = 0.32 * (a.fbm(u * 4, v * 1.2 + 2, octaves=3) - 0.5)
    w = v + warp * (0.4 + np.abs(v))
    long_ = a.fbm(u * 4 + 1.5 * warp, w * 5 + 1, octaves=5)  # tongues four times as long as they are thick
    fine = b.fbm(u * 8 + 2 * warp, w * 11, octaves=4)
    edge = 0.46 + 0.5 * (a.fbm(u * 8, np.sign(v) * 1.7 + 5, octaves=3) - 0.3)
    body = smooth(edge + 0.2, edge - 0.28, np.abs(w))
    heat = body * (0.1 + 1.75 * smooth(0.28, 0.74, long_)) - 0.55 * smooth(0.46, 0.72, fine) * smooth(0.1, 0.5, np.abs(w))
    licks = smooth(0.58, 0.72, fine) * smooth(0.98, 0.5, np.abs(v)) * 0.55
    heat = np.clip(np.maximum(heat, licks), 0, 1.6)
    alpha = smooth(0.1, 0.85, heat) * smooth(1.0, 0.82, np.abs(v))
    return 0.42 + 0.58 * smooth(0.5, 1.5, heat), alpha


def shock_strip(c):
    """Beam strip 512x256, tiles in U: the wall of a shock wave. A thin white line along the middle of V and streaks of
    torn air that rise from it to both sides, uneven in height; a ring of beams stands it on the ground, half of it under"""
    u, v = (c.X + 1) / 2, np.abs(c.Y * 2)
    a, b = Noise(221, period=8), Noise(222, period=8)
    tall = 0.5 + 0.75 * a.fbm(u * 8, 0 * v + 3, octaves=3)  # how high the air is thrown here
    streak = b.fbm(u * 32 + 2.2 * v, v * 1.6 + 1, octaves=3)
    wall = smooth(tall, 0.0, v) ** 1.25 * (0.12 + 1.2 * smooth(0.36, 0.72, streak))
    line_ = np.exp(-(v / 0.022) ** 2) * (0.75 + 0.25 * streak) + 0.5 * np.exp(-(v / 0.08) ** 2)
    alpha = np.clip(wall * 0.85 + line_, 0, 1) * smooth(1.0, 0.86, v)
    return 0.7 + 0.3 * np.clip(line_, 0, 1), alpha


def cloud_strip(c):
    """Beam strip 1024x256, tiles in U: torn ribbons of cloud as the painted skies draw them, stepped pixels in three tones,
    lit from above, with thin see-through wisps round them"""
    u = (np.floor((c.X + 1) / 2 * 256) + 0.5) / 256
    v = (np.floor((c.Y * 4 + 1) / 2 * 64) + 0.5) / 32 - 1
    a, b = Noise(231, period=4), Noise(232, period=8)

    def dense(vv):
        w = vv + 0.5 * (a.fbm(u * 4, vv * 0.8 + 1, octaves=3) - 0.5)
        n = 0.62 * a.fbm(u * 4 + 0.6 * w, w * 3.2 + 2, octaves=4) + 0.38 * b.fbm(u * 8, w * 9, octaves=3)
        return n - 0.3 * np.abs(vv) ** 2.2

    d, above = dense(v), dense(v - 0.14)
    body, wisp = d > 0.475, d > 0.425
    lum = np.where(above < 0.455, 1.0, np.where(above < 0.54, 0.84, 0.68))
    return np.where(body, lum, 0.9), np.where(body, 1.0, np.where(wisp, 0.34, 0.0)) * smooth(1.0, 0.9, np.abs(v))


def curtain_strip(c):
    """Beam strip 1024x512, tiles in U: a curtain of northern light in two folds, one behind the other. A bright waving hem
    low in the picture, fine rays of uneven height that rise from it and thin out"""
    u, v = (c.X + 1) / 2, 0.5 - c.Y  # v 0 at the bottom, 1 at the top

    def fold(seed, low, strength):
        a, b = Noise(seed, period=8), Noise(seed + 1, period=64, octaves=2)
        hem = low + 0.5 * a.fbm(u * 8, 0 * u + 1, octaves=2) ** 2
        up = v - hem
        broad, tall = a.fbm(u * 8, 0 * u + 3, octaves=3), 0.2 + 0.7 * a.fbm(u * 8, 0 * u + 5, octaves=3)
        fine = 0.4 + 0.9 * smooth(0.2, 0.85, b.fbm(u * 64, 0 * u + 2, octaves=2))
        fall = np.exp(-np.clip(up, 0, None) / (0.5 * tall)) * smooth(-0.02, 0.01, up)
        return strength * (fall * fine * (0.35 + 1.0 * broad) + 0.3 * np.exp(-(up / 0.012) ** 2)), up

    (near, up), (far, _) = fold(241, 0.06, 1.0), fold(251, 0.2, 0.55)
    alpha = 1 - (1 - np.clip(near, 0, 1)) * (1 - np.clip(far, 0, 1))
    return 0.8 + 0.2 * np.exp(-np.abs(up) / 0.05), alpha * smooth(0.0, 0.04, v) * smooth(1.0, 0.72, v)


def ribbon_strip(c):
    """Beam strip 512x128, solid, tiles in U: satin seen from the front, for a ribbon of any colour. Slanted folds with a sharp
    crease and a sheen on their crest, a bright hem on both edges with a line of stitches inside it, all in steps of 1/128"""
    u = (np.floor((c.X + 1) / 2 * 128) + 0.5) / 128
    v = (np.floor((c.Y * 4 + 1) / 2 * 32) + 0.5) / 16 - 1  # -1..1 across
    # each fold: a thin crease, the bright crest right beside it, then a slow fall into the shade of the next
    fold = np.mod(3 * u + 0.24 * v + 0.16 * np.sin(2 * np.pi * u + 0.5) + 0.07 * np.sin(2.6 * v + 2 * np.pi * u), 1)
    lum = np.interp(fold, (0, 0.05, 0.09, 0.2, 0.32, 0.7, 0.95, 1), (0.56, 0.6, 0.94, 1.0, 0.88, 0.78, 0.66, 0.56))
    stitch = (np.abs(np.abs(v) - 0.72) < 0.05) & (np.mod(u * 32, 1) < 0.6)
    lum = np.where(stitch, lum + 0.2, lum)
    edge = np.abs(v)
    lum = np.where(edge > 0.88, 0.96, np.where(edge > 0.8, 0.5, lum))
    return np.round(np.clip(lum, 0, 1) * 14) / 14, np.ones_like(u)


def stone(c):
    """256x256, solid: near-white stone. As the ColorMap of a SurfaceAppearance it takes a mesh's painted colours away"""
    n = Noise(261, period=4).fbm(c.X * 2 + 2, c.Y * 2 + 2, octaves=4)
    return 0.88 + 0.12 * np.floor(n * 6) / 5, np.ones_like(c.X)


FILM = [
    ("vfx_ribbon_strip", "Beam strip 128x512, solid, tiles in V (along the beam): satin with slanted folds, bright hems and stitches. The ribbons of the gift film."),
    ("vfx_stone", "SurfaceAppearance ColorMap 256x256: plain near-white stone (Assets.FilmSets.Stone, made by tools/film_sets_swap.py). The sleeping and gilded statues of the Hall of Wings."),
    ("vfx_fire_strip", "Beam / Trail strip 256x512, tiles in V (along the beam): a stream of fire with ragged tongues, torn edges and holes. Comets, falling gifts, burning channels of the hub films."),
    ("vfx_shock_strip", "Beam strip 256x512, tiles in V (along the beam): the wall of a shock wave, a white line along its middle with torn air to both sides. Rings of curved beams standing on the ground."),
    ("vfx_cloud_strip", "Beam strip 256x1024, tiles in V (along the beam): torn ribbons of cloud in stepped pixels and three tones, like the painted skies. Streams of cloud that move behind the hub films."),
    ("vfx_curtain_strip", "Beam strip 512x1024, tiles in V (along the beam), up = right: a curtain of northern light, bright folded hem, rays that rise from it. The moving sky of the hub films."),
]
STRIPS8.update(n for n, _ in FILM if n.endswith("_strip"))


def film():
    QA = ROOT / "qa" / "vfx_film"
    QA.mkdir(parents=True, exist_ok=True)
    save8("vfx_stone", render8(stone, 256, 256, 2, False, False))
    save8("vfx_ribbon_strip", render8(ribbon_strip, 512, 128, 2, False, False))
    save8("vfx_fire_strip", render8(fire_strip, 512, 256, 2, False, True))
    save8("vfx_shock_strip", render8(shock_strip, 512, 256, 2, False, True))
    save8("vfx_cloud_strip", render8(cloud_strip, 1024, 256, 2, False, True))
    save8("vfx_curtain_strip", render8(curtain_strip, 1024, 512, 2, False, True))
    mf = VFX / "manifest.json"
    man = json.loads(mf.read_text(encoding="utf-8"))
    new = {n: {"file": f"{n}.png", "name": n, "use": u} for n, u in FILM}
    man = [new.pop(e["name"]) if e["name"] in new else e for e in man] + list(new.values())
    mf.write_text(json.dumps(man, indent=1), encoding="utf-8")
    tints = {"vfx_fire_strip": ((255, 150, 40), (90, 180, 255)), "vfx_shock_strip": ((255, 255, 255), (255, 220, 120)),
             "vfx_cloud_strip": ((150, 140, 215), (255, 225, 240)), "vfx_curtain_strip": ((90, 230, 220), (200, 130, 255))}
    strips = [n for n, _ in FILM if n in STRIPS8 and n != "vfx_ribbon_strip"]  # it and vfx_stone fill their picture on purpose
    sheet8(strips, tints, QA / "sheet.png", set(strips))
    bad = check8(strips)
    print("film:", "BORDER PROBLEMS: " + ", ".join(bad) if bad else "all borders clean")
    # Roblox lays the picture of a Beam or a Trail with its HEIGHT along the stream (the top row at Attachment0), its width across.
    # These are drawn lying, so they are saved turned a quarter to the right: their top is then the right side, which is up in a
    # ring of beams seen from inside
    for n in (*strips, "vfx_ribbon_strip"):
        Image.open(VFX / f"{n}.png").transpose(Image.ROTATE_270).save(VFX / f"{n}.png", optimize=True)


if __name__ == "__main__":
    import sys
    if "--film" in sys.argv:
        film()
    elif "--day18" in sys.argv:
        day18()
    elif "--day12" in sys.argv:
        day12()
    elif "--day7" in sys.argv:
        day7()
    elif "--day8" in sys.argv:
        day8()
    else:
        main()
