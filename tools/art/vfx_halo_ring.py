"""vfx_halo_ring (owner, 2026-12-29: "make small details ... higher quality"): the soft light round a gold ring of the sky. Until then two see-through copies of the
ring stood in for it, and near the lens one saw yellow glass boxes. White, tinted by its user; the ring's middle line lies at 0.62 of the picture's half.
    python tools/art/vfx_halo_ring.py      then: python tools/vfx_upload.py vfx_halo_ring"""
import pathlib
import numpy as np
from PIL import Image
N = 256
g = (np.arange(N) + 0.5) / N * 2 - 1
r = np.hypot(*np.meshgrid(g, g))
d = r - 0.62
a = np.where(d > 0, 0.62 * np.exp(-(d / 0.17) ** 2) + 0.3 * np.exp(-(d / 0.08) ** 2), 0.62 * np.exp(-(d / 0.13) ** 2) + 0.3 * np.exp(-(d / 0.07) ** 2))
a *= np.clip((0.98 - r) / 0.12, 0, 1)
im = np.dstack([np.full((N, N, 3), 255.0), a * 255]).round().astype(np.uint8)
Image.fromarray(im, "RGBA").save(pathlib.Path(__file__).resolve().parents[2] / "assets/textures/vfx/vfx_halo_ring.png", optimize=True)
