"""The painted backgrounds of the windows (owner, 2026-12-22: "make sure no backgrounds are stale solids, always have some
creative direction"). src/client/UI/WindowScene.luau moves them. Sources: Figma AI raws of our own prompts in
assets/ui/figma_raw/scenes6.

    python tools/art/ui_scenes.py        writes assets/ui/scene_*.png, their manifest rows and src/client/UI/SceneArt.luau
                                         then: python tools/ui_upload.py scene_pets scene_index ...

    scene_pets    a pasture in the sky (Pets)          scene_index   the library above the clouds (Index)
    scene_forge   the wing maker's forge (Workshop)    scene_road    flying at speed over the clouds (Wings)
    scene_eye     the eye of a whirlwind (Auto Delete): turns about its middle
    scene_bits    everything that moves by itself in them, cut out: islands, a cloud, the pasture's two trees (so islands pass
                  behind them), a book in two wing beats, pages, a scroll, two gears, a hot feather, a petal
                  that turns over"""
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI, SRC = ROOT / "assets/ui", ROOT / "assets/ui/figma_raw/scenes6"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/art")]
import jsonlock  # noqa: E402

PAINT = {"pets": "Pets", "index": "Index", "forge": "Workshop", "road": "Wings"}
SHEET, PAD = 1024, 5
cells = {}  # name -> (picture, frames across)
uses = {}


def raw(name):
    return Image.open(SRC / (name + "_gen1.png"))


def tight(im, pad=2):
    a = np.asarray(im)[..., 3] > 6
    lab, n = ndimage.label(a)
    keep = np.isin(lab, 1 + np.flatnonzero(ndimage.sum(a, lab, range(1, n + 1)) > 60)) if n else a
    y, x = np.nonzero(keep)
    return im.crop((x.min() - pad, y.min() - pad, x.max() + 1 + pad, y.max() + 1 + pad))


def fit(im, w):
    """scaled with the colour weighted by its alpha, so no dark fringe comes in from the empty pixels"""
    a = np.asarray(im.convert("RGBA"), np.float32) / 255
    a[..., :3] *= a[..., 3:]
    h = round(im.height * w / im.width)
    ch = [np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)]
    o = np.stack(ch, -1)
    o[..., :3] /= np.maximum(o[..., 3:], 1e-4)
    return Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


def put(name, im, w):
    cells[name] = (fit(im, w), 1)


def paintings():
    for k, what in PAINT.items():
        raw(k).convert("RGB").resize((1024, 683), Image.LANCZOS).save(UI / f"scene_{k}.png")
        uses[f"scene_{k}"] = f"{what} window: the painting behind it"
    raw("eye").convert("RGB").save(UI / "scene_eye.png")
    uses["scene_eye"] = "Auto Delete window: the whirlwind that turns behind it"


def trees():
    """the pasture's two trees: leaves are far more green than blue, the sky is not; the trunks lie under the crowns"""
    im = np.asarray(raw("pets").convert("RGB"), np.float32)
    H, W = im.shape[:2]
    leaf = (im[..., 1] - im[..., 2] > 52) & (im.min(-1) < 105)  # not the clouds the crowns shine on
    trunk = (im[..., 0] - im[..., 2] > 40) & (im[..., 0] > im[..., 1] * .95)
    for name, x0, x1, y0, y1, tx in (("tree_l", 0, .152, .25, .86, .06), ("tree_r", .876, 1, .37, .86, .94)):
        x0, x1, y0, y1 = int(x0 * W), int(x1 * W), int(y0 * H), int(y1 * H)
        m = (leaf | trunk)[y0:y1, x0:x1]
        m = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(m, 12, "edge"), iterations=5))[12:-12, 12:-12]
        lab, n = ndimage.label(m)
        size = ndimage.sum(m, lab, range(1, n + 1))
        m = lab == 1 + int(np.argmax(size))
        a = ndimage.gaussian_filter(ndimage.binary_erosion(m, iterations=1, border_value=1).astype(np.float32), 1.0)
        # it fades out where the bushes and the meadow begin: the painting shows the rest
        v = np.linspace(0, 1, y1 - y0)[:, None]
        a *= np.clip((.9 - v) / .12, 0, 1)
        part = np.dstack([im[y0:y1, x0:x1], a * 255]).clip(0, 255).astype(np.uint8)
        part = Image.fromarray(part, "RGBA")
        cut = tight(part, 0)
        ox, oy = [int(v) for v in (np.nonzero((np.asarray(part)[..., 3] > 6).any(0))[0].min(), np.nonzero((np.asarray(part)[..., 3] > 6).any(1))[0].min())]
        cells[name] = (fit(cut, round(cut.width * 1024 / W)), 1)
        print(f"{name}: middle at {(x0 + ox + cut.width / 2) / W:.4f}, {(y0 + oy + cut.height / 2) / H:.4f} of the painting, {cut.width / W:.4f} of its width")


def round_cut(im):
    """a square about the middle of a wheel, so it turns true"""
    im = tight(im)
    r = max(im.size) // 2 + 2
    o = Image.new("RGBA", (2 * r, 2 * r))
    a = np.asarray(im)[..., 3] > 128
    y, x = np.nonzero(a)
    o.alpha_composite(im, (round(r - (x.min() + x.max() + 1) / 2), round(r - (y.min() + y.max() + 1) / 2)))
    return o


def objects():
    q = lambda im, c, r, cols, rows: im.crop((round(c * im.width / cols), round(r * im.height / rows), round((c + 1) * im.width / cols), round((r + 1) * im.height / rows)))
    isles, books, gears = np.asarray(raw("isles")), raw("books"), raw("gears")
    lab, n = ndimage.label(isles[..., 3] > 6)  # the waterfall and the cloud reach into the next quarter of the sheet
    big = sorted(np.argsort(ndimage.sum(lab > 0, lab, range(1, n + 1)))[-4:] + 1, key=lambda i: ndimage.center_of_mass(lab == i)[0] // 400 * 9999 + ndimage.center_of_mass(lab == i)[1])
    for i, (name, w) in zip(big, (("isle_tree", 200), ("isle_temple", 216), ("isle_shroom", 200), ("isle_cloud", 420))):
        put(name, tight(Image.fromarray(np.where((lab == i)[..., None], isles, 0), "RGBA")), w)
    # the blue book's two beats share a cell: its spine stays where it is while the covers go up and down
    up, down = tight(q(books, 0, 0, 3, 2)), tight(q(books, 1, 0, 3, 2))
    w = 230
    up, down = fit(up, w), fit(down, w)
    lift = round(.12 * up.height)
    half = max(up.height, down.height) - lift + 2
    beat = Image.new("RGBA", (2 * (w + 8), 2 * half))
    beat.alpha_composite(up, (4, half + lift - up.height))
    beat.alpha_composite(down, (w + 12, half - lift))
    cells["book"] = (beat, 2)
    put("book_side", tight(q(books, 2, 0, 3, 2)), 180)
    put("page0", tight(q(books, 0, 1, 3, 2)), 150)
    put("scroll", tight(q(books, 1, 1, 3, 2)), 170)
    put("page1", tight(q(books, 2, 1, 3, 2)), 140)
    put("gear0", round_cut(q(gears, 0, 0, 2, 2)), 290)
    put("gear1", round_cut(q(gears, 1, 0, 2, 2)), 250)
    put("hot_feather", tight(q(gears, 0, 1, 2, 2)), 84)


def petals():
    """a blossom petal in eight steps of one turn about its length, light from above"""
    n, big = 40, 160
    y, x = (np.mgrid[0:big, 0:big] + .5) / big * 2 - 1
    strip = Image.new("RGBA", (8 * n, n))
    for i in range(8):
        turn = np.cos(i / 8 * 2 * np.pi)
        lean = np.sin(i / 8 * 2 * np.pi)
        u = (x - .22 * lean * (1 - y * y)) / max(.16, abs(turn))  # narrow from the side, and curled
        v = (y + .92) / 1.84  # 0 at the tip .. 1 at the stalk
        half = .66 * np.clip(np.sin(np.pi * np.clip(v, 0, 1) ** .72), 0, 1) ** .8
        notch = np.clip(v - .17 + .9 * np.abs(u), 0, 1) > 0
        a = ((np.abs(u) < half) & notch).astype(np.float32)
        k = np.clip(v, 0, 1)[..., None]
        c = np.array([255, 226, 238]) * (1 - k) + np.array([255, 128, 176]) * k
        c = c * (1 - .16 * np.exp(-(u / .07) ** 2) * (v > .3))[..., None] * (.86 + .14 * abs(turn) + (.06 if turn > 0 else -.08))
        im = Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).astype(np.uint8), "RGBA")
        strip.alpha_composite(fit(im, n), (i * n, 0))
    cells["petal"] = (strip, 8)


def pack():
    sheet, done = Image.new("RGBA", (SHEET, SHEET)), []
    art = {f"scene_{k}": (f"scene_{k}", 0, 0, 1024, 683, 1, 1) for k in PAINT}
    art["scene_eye"] = ("scene_eye", 0, 0, 1024, 1024, 1, 1)
    for name, (im, across) in sorted(cells.items(), key=lambda c: -c[1][0].width * c[1][0].height):
        w, h = im.width + PAD, im.height + PAD
        xs, ys = [PAD] + [r[2] for r in done], [PAD] + [r[3] for r in done]
        free = [(y, x) for y in ys for x in xs if x + w <= SHEET and y + h <= SHEET and not any(x < r[2] and r[0] < x + w and y < r[3] and r[1] < y + h for r in done)]
        assert free, f"{name} does not fit"
        y, x = min(free)
        done.append((x, y, x + w, y + h))
        sheet.alpha_composite(im, (x, y))
        art[name] = ("scene_bits", x, y, im.width // across, im.height, across, 1)
    print("sheet used to", max(r[3] for r in done), "of", SHEET)
    a = np.asarray(sheet).copy()  # the empty pixels take their nearest neighbour's colour: scaled down, an edge mixes with them
    far = ndimage.distance_transform_edt(a[..., 3] == 0, return_distances=False, return_indices=True)
    a[..., :3] = a[..., :3][far[0], far[1]]
    Image.fromarray(a, "RGBA").save(UI / "scene_bits.png")
    uses["scene_bits"] = "Windows: what moves by itself in their paintings, cut out (SceneArt.luau says where)"
    rows = "".join(f'\t{n} = {{ "{v[0]}", {", ".join(map(str, v[1:]))} }},\n' for n, v in sorted(art.items()))
    head = "--!strict\n-- SceneArt (generated by tools/art/ui_scenes.py): the pieces of the windows' paintings, in TierArt's form:\n-- name = { texture (UITheme.image), x, y, width, height of one frame, frames across, frames down }\n"
    (ROOT / "src/client/UI/SceneArt.luau").write_text(head + "local SceneArt: { [string]: { any } } = {\n" + rows + "}\n\nreturn SceneArt\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    paintings()
    trees()
    objects()
    petals()
    pack()

    def rows(m):
        for name, use in uses.items():
            row = next((r for r in m if r["name"] == name), None)
            if not row:
                row = {"file": name + ".png", "name": name}
                m.append(row)
            row["use"] = use
        return m
    jsonlock.update(str(UI / "manifest.json"), rows, [])
