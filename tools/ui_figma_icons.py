"""Day 16: HUD object icons in the Steal an Egg / Throw Food for Animals look, drawn new by Figma AI (generate_image,
gpt-image-2.5-flare; prompts describe those games' icon style, no art copied) into assets/ui/figma_raw/<name>.png.
This cuts each raw to the shared 256 x 256 icon layout (fit 0.86, soft drop shadow: tools/ui_ai_icons.cut) and writes
assets/ui/<name>.png. Raws are RGBA; a raw that came back on a flat green / magenta background is keyed out.
    python tools/ui_figma_icons.py [names...]        then: python tools/ui_upload.py <names>"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_ai_icons as A  # noqa: E402

RAW = os.path.join(A.UI, "figma_raw")


def load(name):
    im = np.asarray(Image.open(os.path.join(RAW, name + ".png")).convert("RGBA"), np.float32) / 255
    corners = im[[4, 4, -5, -5], [4, -5, 4, -5]]
    if corners[:, 3].max() < 0.05:  # already transparent
        return im
    rgb = (im[..., :3] * 255).astype(np.uint8)
    c = corners[:, :3].mean(0)
    key = A.GREEN if c[1] > c[0] else A.MAGENTA
    return A.key_out(rgb, key)


def cut(name):
    rgba = load(name)
    rgba[..., 3] = np.where(rgba[..., 3] < 0.04, 0, rgba[..., 3])  # drop faint haze so the crop is tight
    ys, xs = np.nonzero(rgba[..., 3] > 0.05)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = rgba.shape[:2]
    s = A.FIT * A.N / max(w, h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    art = A._resize(rgba, (nw, nh))
    canvas = np.zeros((A.N, A.N, 4), np.float32)
    x0, y0 = (A.N - nw) // 2, int(round((A.N - nh) / 2 + A.YSHIFT * A.N / 2))
    canvas[y0:y0 + nh, x0:x0 + nw] = art
    from PIL import ImageFilter
    a = Image.fromarray((canvas[..., 3] * 255).astype(np.uint8))
    sh = np.roll(np.asarray(a.filter(ImageFilter.GaussianBlur(A.SH_BLUR)), np.float32) / 255, A.SH_DY, 0) * A.SH_A
    ca = canvas[..., 3]
    alpha = ca + sh * (1 - ca)
    rgb = canvas[..., :3] * ca[..., None] + (np.array(A.SH_RGB, np.float32) / 255) * (sh * (1 - ca))[..., None]
    rgb = np.where(alpha[..., None] > 1e-4, rgb / np.maximum(alpha[..., None], 1e-4), 0)
    out = A._resize(np.dstack([rgb, alpha]), (256, 256))
    img = Image.fromarray((out * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA")
    al = np.asarray(img)[..., 3]
    assert al[:3].max() == 0 and al[:, :3].max() == 0 and al[:, -3:].max() == 0, name + " touches the edge"
    img.save(os.path.join(A.UI, name + ".png"))  # PIL writes no C2PA / metadata chunks


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(RAW) if f.endswith(".png"))
    for n in names:
        cut(n)
        print("cut", n)
    # contact sheet on dark, green and white
    ims = [Image.open(os.path.join(A.UI, n + ".png")) for n in names]
    cols = 7
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 140, rows * 140 * 3), (60, 60, 60))
    for bi, bg in enumerate([(26, 26, 46), (95, 211, 95), (235, 235, 235)]):
        sheet.paste(Image.new("RGB", (cols * 140, rows * 140), bg), (0, bi * rows * 140))
        for i, im in enumerate(ims):
            sheet.paste(im.resize((128, 128), Image.LANCZOS), (6 + (i % cols) * 140, bi * rows * 140 + 6 + (i // cols) * 140), im.resize((128, 128), Image.LANCZOS))
    os.makedirs(A.QA, exist_ok=True)
    sheet.save(os.path.join(A.QA, "figma_icons_sheet.png"))
    print("sheet", os.path.join(A.QA, "figma_icons_sheet.png"))
