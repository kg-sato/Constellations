"""White-on-alpha VFX sprites for particles and billboards (tinted by ParticleEmitter.Color / ImageColor3), replacing
the default blobs and neon blocks the Day 2 brief calls "flat white squares". Writes assets/ui/vfx_*.png (256 px) and
adds them to assets/ui/manifest.json; upload with `python tools/ui_upload.py vfx_star4 vfx_spark ...`.
    python tools/art/vfx_textures.py

Day 7 (`--day7`): higher quality reveal textures in assets/textures/vfx/ (own manifest.json there, so the UI manifest is
not touched): 1024 px 4x4 flipbooks (fireball burst, smoke puff, shock ring), Beam strips (electric bolt, soft light
shaft; U runs along the beam and both tile in U, so TextureSpeed scrolls them without a seam) and sprites (crystal
shard, lens flare, speedline, ember). RGB carries brightness (hot core 1, cooler rim lower) and alpha the coverage; the
emitter's Color tints it. Preview sheet + one GIF per flipbook in qa/vfx_day7/. Upload with `python tools/vfx_upload.py`.
    python tools/art/vfx_textures.py --day7"""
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
    (VFX / "manifest.json").write_text(json.dumps([{"file": f"{n}.png", "name": n, "use": u} for n, u in DAY7], indent=1), encoding="utf-8")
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


if __name__ == "__main__":
    import sys
    if "--day7" in sys.argv:
        day7()
    else:
        main()
