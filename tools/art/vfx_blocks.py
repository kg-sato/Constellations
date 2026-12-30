"""vfx_cubes_fb and vfx_cubeglow_fb again (owner, 2026-12-29: "make small details ... higher quality"): the block that flies out of every gate, gift, merge
and coin was a grey cube with a pencil line round it. Now it is a piece of the game's own world: soft edges, a stud on every face, light from above.
Same places in the sheet, same angles, same size, so nothing that uses it changes; twice as sharp (1024).
    python tools/art/vfx_blocks.py      then: python tools/vfx_upload.py vfx_cubes_fb vfx_cubeglow_fb"""
import pathlib
import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
VFX = ROOT / "assets/textures/vfx"
CELL = 512
ANGLES = [(24, 27, 0), (45, 33, 0), (-28, 30, 0), (52, 30, 24)]     # turn, tilt, roll of the four
R, STUD, DEEP = 0.085, 0.27, 0.05                                   # of a cube of side 1: its soft edge, its stud's radius and height


def rot(yaw, pitch, roll):
    y, p, r = np.radians([yaw, pitch, roll])
    a = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    b = np.array([[1, 0, 0], [0, np.cos(p), -np.sin(p)], [0, np.sin(p), np.cos(p)]])
    c = np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]])
    return c @ b @ a


def sdf(q):
    d = np.abs(q) - (0.5 - R)
    box = np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - R
    best = box
    for k in range(3):                                             # a flat round stud on each face, its rim soft too
        u, v = [i for i in range(3) if i != k]
        rad = np.hypot(q[..., u], q[..., v]) - (STUD - 0.03)
        h = np.abs(np.abs(q[..., k]) - 0.5) - (DEEP - 0.03)
        s = np.hypot(np.maximum(rad, 0), np.maximum(h, 0)) + np.minimum(np.maximum(rad, h), 0) - 0.03
        t = np.clip(0.5 + 0.5 * (s - best) / 0.025, 0, 1)          # joined softly
        best = s * (1 - t) + best * t - 0.025 * t * (1 - t)
    return best


def cube(angles, px, span):
    m = rot(*angles).astype(np.float32)
    g = ((np.arange(px) + 0.5) / px * 2 - 1).astype(np.float32)
    x, y = np.meshgrid(g * span, -g * span)
    flat = np.stack([x.ravel(), y.ravel()], -1)
    on = np.flatnonzero((np.abs(flat) < 1.0).all(-1))              # nothing of a cube lies further out
    o = np.concatenate([flat[on], np.full((len(on), 1), 1.05, np.float32)], -1) @ m
    d = np.array([0, 0, -1], np.float32) @ m
    t = np.zeros(len(on), np.float32)
    live = np.arange(len(on))
    for _ in range(48):                                            # only the rays still on their way
        s_ = sdf(o[live] + t[live, None] * d)
        t[live] += np.maximum(s_, 0.0004) * 0.95
        live = live[(s_ > 0.0015) & (t[live] < 2.2)]
        if not len(live):
            break
    p = o + t[:, None] * d
    ok = np.flatnonzero((t < 2.2) & (sdf(p) < 0.01))
    p = p[ok]
    e = 0.006
    eye = np.eye(3, dtype=np.float32) * e
    n = np.stack([sdf(p + eye[i]) - sdf(p - eye[i]) for i in range(3)], -1)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    w = n @ m.T                                                    # as the camera sees it
    key = np.array([-0.42, 0.78, 0.46]); key /= np.linalg.norm(key)
    lam = np.clip(w @ key, 0, 1)
    half = key + np.array([0, 0, 1.0]); half /= np.linalg.norm(half)
    gloss = np.clip(w @ half, 0, 1) ** 26
    ao = np.clip(sdf(p + 0.07 * n) / 0.07, 0, 1)                   # the foot of a stud is a little darker
    v = (0.62 + 0.18 * (0.5 + 0.5 * w[..., 1]) + 0.3 * lam) * (0.82 + 0.18 * ao) + 0.16 * gloss
    v *= 0.88 + 0.12 * np.clip((p @ m.T)[..., 1] + 0.9, 0, 1.6) / 1.6   # and all of it towards its foot
    out, hit = np.zeros(px * px), np.zeros(px * px, bool)
    out[on[ok]], hit[on[ok]] = np.clip(v, 0, 1), True
    return out.reshape(px, px), hit.reshape(px, px)


def sheet(size, name, glow):
    out = Image.new("RGBA", (2 * CELL, 2 * CELL))
    for i, a in enumerate(ANGLES):
        px = CELL * 2 if not glow else CELL
        v, hit = cube(a, px, size)
        rgba = np.zeros((px, px, 4))
        rgba[..., :3] = (v[..., None] * 255)
        rgba[..., 3] = hit * 255
        fill = np.where(hit[..., None], rgba[..., :3], 235)        # no dark rim where a pixel is half empty
        im = Image.fromarray(np.concatenate([fill, rgba[..., 3:]], -1).astype(np.uint8), "RGBA").resize((CELL, CELL), Image.LANCZOS)
        if glow:
            al = im.getchannel("A")
            soft = np.asarray(al.filter(ImageFilter.GaussianBlur(CELL * 0.085)), float) * 0.95 + np.asarray(al.filter(ImageFilter.GaussianBlur(CELL * 0.03)), float) * 0.4
            g = np.linspace(-1, 1, CELL); r = np.hypot(*np.meshgrid(g, g))
            soft = np.clip(soft * np.clip((1 - r) / 0.3, 0, 1), 0, 190)
            halo = np.full((CELL, CELL, 4), 255.0); halo[..., 3] = soft
            base = Image.fromarray(halo.astype(np.uint8), "RGBA"); base.alpha_composite(im); im = base
        out.paste(im, (i % 2 * CELL, i // 2 * CELL))
    out.save(VFX / f"{name}.png")


sheet(1.08, "vfx_cubes_fb", False)
sheet(2.5, "vfx_cubeglow_fb", True)
s = Image.new("RGB", (1640, 820), (34, 51, 85))
for i, (n, c) in enumerate((("vfx_cubes_fb", (255, 200, 60)), ("vfx_cubeglow_fb", (120, 220, 255)))):
    w = Image.open(VFX / f"{n}.png")
    a = np.asarray(w, float); a = np.concatenate([a[..., :3] * np.array(c) / 255, a[..., 3:]], -1)
    w = Image.fromarray(a.astype(np.uint8), "RGBA").resize((810, 810)); s.paste(w, (i * 820, 5), w)
s.save(ROOT / "qa/tmp/c6/rank/blocks.png")
