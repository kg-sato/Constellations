"""White-on-alpha VFX sprites for particles and billboards (tinted by ParticleEmitter.Color / ImageColor3), replacing
the default blobs and neon blocks the Day 2 brief calls "flat white squares". Writes assets/ui/vfx_*.png (256 px) and
adds them to assets/ui/manifest.json; upload with `python tools/ui_upload.py vfx_star4 vfx_spark ...`.
    python tools/art/vfx_textures.py"""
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


if __name__ == "__main__":
    main()
