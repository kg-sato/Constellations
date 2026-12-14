"""Paint the two floor stud textures (Day 9 art pass): assets/textures/CheckerStud.png (1024 px, 8 x 8 studs of two tones
over 16 studs of floor) and StudTile.png (256 px, 2 x 2 studs over 4 studs). Plain Python, numpy and Pillow.

  python tools/art/stud_floor.py

Same 8-stud checker as the Day 2 files (256 and 64 px), four times the pixels and studs of 2 instead of 4: a raised disc with a lit upper-left rim, a
shaded lower-right rim and a soft contact shadow, plus a thin seam between tiles. The images are black and white with
alpha, so they shade whatever colour the part has; the edges tile."""
import pathlib
import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets" / "textures"
SS = 2  # supersampling


def stud(n, studs, checker):
    m = n * SS
    v, u = np.mgrid[0:m, 0:m]
    u, v = (u + 0.5) / m * studs, (v + 0.5) / m * studs  # in studs
    fu, fv = u % 1 - 0.5, v % 1 - 0.5
    d = np.hypot(fu, fv)
    lit = -(fu + fv) / (np.maximum(d, 1e-6) * 1.4142)  # +1 upper left, -1 lower right
    px = studs / n  # one output pixel in studs

    def smooth(a, b, x):
        t = np.clip((x - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)
    R = 0.30
    tone = np.zeros_like(d)  # -1 black .. +1 white, as a signed alpha
    if checker:
        dark = (np.floor(u / checker) + np.floor(v / checker)) % 2
        tone += np.where(dark == 1, -0.085, 0.13)
    seam = np.minimum(0.5 - np.abs(fu), 0.5 - np.abs(fv))
    if checker:  # seams only between checker tiles
        e = np.minimum(np.abs((u / checker + 0.5) % 1 - 0.5), np.abs((v / checker + 0.5) % 1 - 0.5)) * checker
        tone -= 0.07 * (1 - smooth(0.0, 0.035, e))
    else:
        tone -= 0.04 * (1 - smooth(0.0, 0.03, seam))
    sh = np.hypot(fu - 0.035, fv - 0.045)  # contact shadow, thrown to the lower right
    tone -= 0.17 * (1 - smooth(R - 0.02, R + 0.09, sh)) * smooth(R - px, R + px, d)
    rim = smooth(R - 0.055, R - 0.03, d) * (1 - smooth(R - px, R + px, d))
    top = 1 - smooth(R - 0.055, R - 0.03, d)
    tone += rim * np.where(lit > 0, 0.34 * lit, 0.22 * lit)
    tone += top * (0.05 + 0.035 * lit * d / R)
    a = np.abs(tone).reshape(n, SS, n, SS)
    s = tone.reshape(n, SS, n, SS).mean((1, 3))
    img = np.zeros((n, n, 4), np.uint8)
    img[..., :3] = np.where(s[..., None] > 0, 255, 0)
    img[..., 3] = np.clip(np.abs(s) * 255, 0, 255).round()
    return Image.fromarray(img, "RGBA")


if __name__ == "__main__":
    for name, n, studs, checker in (("CheckerStud", 1024, 8, 4), ("StudTile", 256, 2, 0)):
        im = stud(n, studs, checker)
        im.save(OUT / (name + ".png"))
        print("wrote", name, im.size)
