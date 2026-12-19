"""Day 23: the Daily Rewards sky's painted clouds (owner, 2026-12-18: the rewards art looked "weird and unpolished";
the old clouds were flat three-disc puffs, and round bubble puffs were disliked before). Soft painted cumulus in the
look of TSR-04's sky (measured there: soft edges, white tops, a light blue underside that melts into the sky, lobes
only hinted by brighter cores, no outline). One silhouette per cloud (puffs on a long flat base), blurred at the edge,
shaded top to bottom, each puff's core lifted. Writes to assets/ui/:
    ui_cloud_a.png, ui_cloud_b.png   single clouds, 512 x 256
    ui_cloud_bank.png                the cloud sea along the sky's foot, 1024 x 256; wraps left to right so it tiles
    python tools/ui_daily_clouds.py           then upload the three (DailyScreen uses them)"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

UI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "ui")
SS = 2  # supersampling
HI, LO = np.array((255, 255, 255), np.float32) / 255, np.array((172, 208, 246), np.float32) / 255


def render(W, H, puffs, base=None, body=None, soft=4.0, wrap=False):
    """puffs = [(cx, cy, r)] in output px; base = (cx, cy, rx, ry), the long flat ellipse under them; body = y below
    which the cloud is solid (the bank's sea); soft = edge blur in px."""
    ys, xs = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32)
    xs, ys = (xs + 0.5) / SS, (ys + 0.5) / SS
    m = np.zeros(xs.shape, np.float32)
    core = np.zeros(xs.shape, np.float32)
    for cx, cy, r in puffs:
        dx = xs - cx
        if wrap:
            dx = (dx + W / 2) % W - W / 2
        dy = ys - cy
        m = np.maximum(m, (dx * dx + dy * dy <= r * r).astype(np.float32))
        # a soft bright core high on the puff's lit side: the only hint of the lobes
        core = np.maximum(core, np.exp(-((dx + 0.22 * r) ** 2 + (dy + 0.28 * r) ** 2) / (2 * (0.5 * r) ** 2)))
    if base:
        bx, by, rx, ry = base
        m = np.maximum(m, (((xs - bx) / rx) ** 2 + ((ys - by) / ry) ** 2 <= 1).astype(np.float32))
    if body is not None:
        m = np.maximum(m, (ys >= body).astype(np.float32))
    a = ndimage.gaussian_filter(m, soft * SS, mode=["nearest", "wrap"] if wrap else "constant")  # wraps along x only
    a = np.clip((a - 0.12) / 0.76, 0, 1)  # keeps the blur soft but the edge where the shape is
    a = a * a * (3 - 2 * a)
    top = min(cy - r for _, cy, r in puffs)
    bottom = base[1] + base[3] if base else H
    t = np.clip((ys - top) / max(bottom - top, 1), 0, 1) ** 1.4
    shade = np.clip(t * 0.95 - core * 0.55, 0, 1)[..., None]
    rgb = HI * (1 - shade) + LO * shade
    if body is None:
        a *= 1 - 0.12 * t  # the underside melts a little into the sky
    im = Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA").convert("RGBa")
    return im.resize((W, H), Image.LANCZOS).convert("RGBA")


def main():
    a = render(512, 256, [(178, 150, 60), (268, 116, 86), (360, 148, 58), (108, 180, 38), (424, 178, 38)], (256, 194, 204, 32))
    b = render(512, 256, [(150, 164, 50), (236, 132, 72), (324, 150, 58), (398, 174, 40), (82, 190, 30), (446, 190, 26)],
               (258, 200, 214, 28))
    rng = np.random.default_rng(23)

    def layer(body, r0, r1):
        puffs, x = [], 0.0
        while x < 1024 - r0:  # uneven bumps along the top; the last stops short of the seam
            r = rng.uniform(r0, r1)
            puffs.append((x, body - r * 0.42 + rng.uniform(-5, 5), r))
            x += r * rng.uniform(0.9, 1.5)
        return np.asarray(render(1024, 256, puffs, body=body, soft=4.0, wrap=True), np.float32) / 255

    back, front = layer(136, 40, 76), layer(172, 30, 58)
    back[..., :3] = back[..., :3] * 0.7 + LO * 0.3  # the far row is bluer and a little see-through
    back[..., 3] *= 0.9
    fa, ba = front[..., 3:], back[..., 3:]
    oa = fa + ba * (1 - fa)
    rgb = (front[..., :3] * fa + back[..., :3] * ba * (1 - fa)) / np.maximum(oa, 1e-4)
    bank_im = Image.fromarray((np.dstack([rgb, oa]) * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA")
    for name, im in (("ui_cloud_a", a), ("ui_cloud_b", b), ("ui_cloud_bank", bank_im)):
        al = np.asarray(im)[..., 3]
        if name == "ui_cloud_bank":
            assert al[-1].min() == 255 and al[:8].max() == 0, name + ": the sea must fill the foot and leave the top clear"
            assert abs(int(al[:, 0].astype(int).sum()) - int(al[:, -1].astype(int).sum())) < 2500, name + " does not wrap"
        else:
            assert al[:2].max() == 0 and al[:, :2].max() == 0 and al[:, -2:].max() == 0 and al[-2:].max() == 0, name + " touches the edge"
        im.save(os.path.join(UI, name + ".png"))  # PIL writes no metadata chunks
        print("wrote", name, im.size)


if __name__ == "__main__":
    main()
