"""The painted backgrounds of the windows (owner, 2026-12-22: "make sure no backgrounds are stale solids, always have some
creative direction"). src/client/UI/WindowScene.luau moves them. Sources: Figma AI raws of our own prompts in
assets/ui/figma_raw/scenes6.

    python tools/art/ui_scenes.py        writes assets/ui/scene_*.png, their manifest rows and src/client/UI/SceneArt.luau
                                         then: python tools/ui_upload.py scene_eye scene_bits
    python tools/art/ui_scenes.py zones [1 2 ...]    the sections' pictures (owner, 2026-12-23: "I really liked that look of the
                                         clouds, for other parts pf the game"): assets/ui/zone_sky_NN.png from what
                                         tools/art/zone_scenes.py photographed; then: python tools/ui_upload.py zone_sky_01 ...
    python tools/art/ui_scenes.py pets | index | road | forge | gifts    these windows in the same look (road: Wings, forge: Workshop): scene_<name>.png and <name>_bits.png

    scene_pets    a pasture in the sky (Pets)          scene_index   the library above the clouds (Index)
    scene_forge   the wing maker's forge (Workshop)    scene_road    flying at speed over the clouds (Wings): these four of blocks
    scene_eye     the eye of a whirlwind (Auto Delete): turns about its middle
    scene_bits    what moves by itself in the painted ones, cut out: an island, a cloud, a hot feather, a petal that turns over"""
import pathlib
import re
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI, SRC = ROOT / "assets/ui", ROOT / "assets/ui/figma_raw/scenes6"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/art")]
import jsonlock  # noqa: E402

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
    raw("eye").convert("RGB").save(UI / "scene_eye.png")
    uses["scene_eye"] = "Auto Delete window: the whirlwind that turns behind it"


def objects():
    q = lambda im, c, r, cols, rows: im.crop((round(c * im.width / cols), round(r * im.height / rows), round((c + 1) * im.width / cols), round((r + 1) * im.height / rows)))
    isles, gears = np.asarray(raw("isles")), raw("gears")
    lab, n = ndimage.label(isles[..., 3] > 6)  # the waterfall and the cloud reach into the next quarter of the sheet
    big = sorted(np.argsort(ndimage.sum(lab > 0, lab, range(1, n + 1)))[-4:] + 1, key=lambda i: ndimage.center_of_mass(lab == i)[0] // 400 * 9999 + ndimage.center_of_mass(lab == i)[1])
    for i, name, w in ((big[1], "isle_temple", 216), (big[3], "isle_cloud", 420)):
        put(name, tight(Image.fromarray(np.where((lab == i)[..., None], isles, 0), "RGBA")), w)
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
    sheet, done = Image.new("RGBA", (SHEET, SHEET // 2)), []
    art = {"scene_eye": ("scene_eye", 0, 0, 1024, 1024, 1, 1)}
    for name, (im, across) in sorted(cells.items(), key=lambda c: -c[1][0].width * c[1][0].height):
        w, h = im.width + PAD, im.height + PAD
        xs, ys = [PAD] + [r[2] for r in done], [PAD] + [r[3] for r in done]
        free = [(y, x) for y in ys for x in xs if x + w <= SHEET and y + h <= SHEET // 2 and not any(x < r[2] and r[0] < x + w and y < r[3] and r[1] < y + h for r in done)]
        assert free, f"{name} does not fit"
        y, x = min(free)
        done.append((x, y, x + w, y + h))
        sheet.alpha_composite(im, (x, y))
        art[name] = ("scene_bits", x, y, im.width // across, im.height, across, 1)
    print("sheet used to", max(r[3] for r in done), "of", SHEET // 2)
    Image.fromarray(bled(sheet), "RGBA").save(UI / "scene_bits.png")
    uses["scene_bits"] = "Windows: what moves by itself in their paintings, cut out (SceneArt.luau says where)"
    write_art(art, lambda name: name.startswith(("zone_", "block", "pets_", "scene_pets", "index_", "scene_index", "road_", "scene_road", "forge_", "scene_forge")))


def write_art(art, others):
    """SceneArt.luau with these rows, and with those of the `others`, which the other half of this tool makes"""
    path = ROOT / "src/client/UI/SceneArt.luau"
    old = {m[0]: m[1] for m in re.findall(r"^\t(\w+) = (\{.*\}),$", path.read_text(encoding="utf-8"), re.M) if others(m[0])}
    rows = old | {n: f'{{ "{v[0]}", {", ".join(map(str, v[1:]))} }}' for n, v in art.items()}
    head = ("--!strict\n-- SceneArt (generated by tools/art/ui_scenes.py): the pieces of the windows' paintings, in TierArt's form:\n"
            "-- name = { texture (UITheme.image), x, y, width, height of one frame, frames across, frames down }; a piece of a section also has\n"
            "-- its middle (across, down) and its width there, in the widths of the section's painting\n")
    path.write_text(head + "local SceneArt: { [string]: { any } } = {\n" + "".join(f"\t{n} = {v},\n" for n, v in sorted(rows.items())) + "}\n\nreturn SceneArt\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------------------------------- the sections
ZONES = ("Breeze", "Rainbow", "Thunder", "Orbit", "Lunar", "Zodiac", "Mars", "Saturn", "Cyber", "Horizon", "Olympus", "Pantheon", "Chrono", "Tree", "Lagoon", "First")
SHOTS = ROOT / "qa/scenes/zones"
WIDE, HIGH, LOOK = 1024, 440, (62, 24)  # the painting, and the lens of tools/art/zone_scenes.py
SHEET_H = 832  # the painting on top, under it what moves in front of it
SOFT = {"drive": .7}  # what passes right before the lens is a little out of focus
REACH = 0.09  # a bank comes this far into the picture from its place, in paintings: more of its outer end is never seen


def bled(im):
    """the empty pixels take their nearest neighbour's colour: scaled down, an edge mixes with them"""
    a = np.asarray(im).copy()
    far = ndimage.distance_transform_edt(a[..., 3] == 0, return_distances=False, return_indices=True)
    a[..., :3] = a[..., :3][far[0], far[1]]
    return a


def sky_behind(name, sky, w, h):
    """the section's painted sky, seen as the blocks were, with those of them over it that stand still"""
    import section_sky as S
    layer = np.asarray(Image.open(SHOTS / f"{name}_sky.png").convert("RGBA").resize((w, h), Image.LANCZOS), np.float32)
    up, th = np.radians(LOOK[1]), np.tan(np.radians(LOOK[0] / 2))
    X, Y = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * th * w / h, -((np.arange(h) + .5) / h * 2 - 1) * th)
    d = np.stack([X, np.sin(up) + Y * np.cos(up), -np.cos(up) + Y * np.sin(up)], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    real = S.photo

    def photo(col, d, shot, *a, **k):
        return real(col, d, shot, *a, **k) if shot == "ThunderEye" else col * (1 - layer[..., 3:] / 255) + layer[..., :3] * layer[..., 3:] / 255
    S.photo = photo
    try:
        col = S.PAINT[sky](d, np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))), np.degrees(np.arctan2(d[..., 0], -d[..., 2])))
    finally:
        S.photo = real
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))


def pieces(name):
    """what floats and the two banks -> name: (picture, its middle and width in the painting's widths)"""
    out = {}
    for f in sorted(SHOTS.glob(f"{name}_*.png")):
        k = f.stem.split("_")[1]
        if k == "sky":
            continue
        im = Image.open(f).convert("RGBA")
        W = im.width / (1.32 if k == "near" else 1)  # px in a painting's width (zone_scenes.MORE)
        a = np.asarray(im)[..., 3] > 6
        ox, oy = im.width / 2 - W / 2, im.height / 2 - W * HIGH / WIDE / 2  # the painting's corner in this picture
        for part, x0, x1 in ((("l", ox - REACH * W, im.width // 2), ("r", im.width // 2, ox + (1 + REACH) * W)) if k == "near" else ((k, 0, im.width),)):
            x0, x1, y0, y1 = max(0, int(x0)), min(im.width, int(x1)), max(0, int(oy - .02 * W)), min(im.height, int(oy + (HIGH / WIDE + .035) * W))
            y, x = np.nonzero(a[y0:y1, x0:x1])
            if len(x):
                box = (x0 + x.min(), y0 + y.min(), x0 + x.max() + 1, y0 + y.max() + 1)
                out[part] = (im.crop(box), ((box[0] + box[2]) / 2 - ox) / W, ((box[1] + box[3]) / 2 - oy) / W, (box[2] - box[0]) / W)
    return out


def shelve(sizes, w, h):
    """places for boxes in a w x h strip, or None"""
    done = {}
    for k in sorted(sizes, key=lambda k: -sizes[k][1]):
        bw, bh = sizes[k][0] + PAD, sizes[k][1] + PAD
        taken = list(done.values())
        free = [(x, y) for x in [0] + [r[2] for r in taken] for y in [0] + [r[3] for r in taken]
                if x + bw <= w and y + bh <= h and not any(x < r[2] and r[0] < x + bw and y < r[3] and r[1] < y + bh for r in taken)]
        if not free:
            return None
        x, y = min(free)
        done[k] = (x, y, x + bw, y + bh)
    return {k: r[:2] for k, r in done.items()}


def zones(which):
    import section_sky as S
    # the covers' tumbling block without its own colour, so that ImageColor3 gives it each section's
    one = np.asarray(fit(Image.open(UI / "cover_bits.png").convert("RGBA").crop((0, 0, 512, 512)), 256), np.float32)
    light = one[..., :3].max(-1)
    lo, hi = np.percentile(light[one[..., 3] > 200], (2, 98))
    k = np.clip((light - lo) / (hi - lo), 0, 1)[..., None]
    one = np.dstack([k * 255 + (1 - k) * (178, 181, 230), one[..., 3]])  # white in the light, blue in the shade
    Image.fromarray(bled(Image.fromarray(one.astype(np.uint8), "RGBA")), "RGBA").save(UI / "zone_block.png")
    uses["zone_block"] = "Sections' scenes: one block tumbling, 4 x 4 pictures of a quarter turn, tinted by the section"
    art = {"block": ("zone_block", 0, 0, 64, 64, 4, 4)}
    for n in which:
        name, tex = ZONES[n - 1], f"zone_sky_{n:02d}"
        sheet = Image.new("RGBA", (WIDE, SHEET_H))
        cut = pieces(name)
        for k in np.arange(1, .3, -.02):  # the largest at which they all fit
            sizes = {p: (round(v[3] * WIDE * k * SOFT.get(p, 1)), round(v[3] * WIDE * k * SOFT.get(p, 1) * v[0].height / v[0].width)) for p, v in cut.items()}
            at = shelve(sizes, WIDE, SHEET_H - HIGH - PAD)
            if at:
                break
        for p, (x, y) in at.items():
            im = fit(cut[p][0], sizes[p][0])
            sheet.alpha_composite(im, (x, HIGH + PAD + y))
            art[f"zone_{n:02d}_{p}"] = (tex, x, HIGH + PAD + y, im.width, im.height, 1, 1, *(round(float(v), 4) for v in cut[p][1:]))
        a = bled(sheet)
        a[:HIGH, :, :3], a[:HIGH, :, 3] = np.asarray(sky_behind(name, S.SKIES[n - 1], 2 * WIDE, 2 * HIGH).resize((WIDE, HIGH), Image.LANCZOS)), 255
        a[HIGH:HIGH + PAD - 1, :, :3] = a[HIGH - 1, :, :3]
        Image.fromarray(a, "RGBA").save(UI / f"{tex}.png")
        art[tex] = (tex, 0, 0, WIDE, HIGH, 1, 1)
        uses[tex] = f"Section {n}: its sky (the top 1024 x 440), and under it what moves in front of it (SceneArt.luau says where)"
        print(tex, f"pieces at {k:.2f}", {p: sizes[p] for p in at})
    mine = tuple(f"zone_{n:02d}_" for n in which)
    write_art(art, lambda name: name not in art and not name.startswith((*mine, "heap")))


# ---------------------------------------------------------------------------------------------------- the windows built of blocks
WINDOWS = {  # zone_scenes.py's name for it, its sky from top to bottom, the sheet of what moves in it, those pieces (a tuple: name, its frames)
    "pets": ("Pets", ((0, (46, 176, 240)), (.3, (92, 214, 240)), (.62, (166, 242, 226)), (1, (206, 250, 226))), (1024, 512), ("treel", "treer", "home", "wild", "puff")),
    "index": ("Index", ((0, (22, 20, 98)), (.3, (44, 38, 152)), (.55, (92, 72, 208)), (1, (120, 96, 226))), (512, 512), (("book", "book0", "book1"), "side", "page", "scroll", "puff")),
    "road": ("Road", ((0, (22, 100, 224)), (.2, (48, 146, 246)), (.35, (160, 212, 252)), (.43, (255, 236, 214)), (1, (206, 228, 255))), (256, 256), ("puff",)),
    "forge": ("Forge", ((0, (40, 16, 36)), (1, (40, 16, 36))), (512, 280), ("gear0", "gear1")),
}


def blocks(which):
    """a window in the look of the sections (owner, 2026-12-23: "is there a way to implement a similar look?"), photographed by zone_scenes.py:
    the painting, and a sheet of what moves in front of it"""
    shot, stops, size, pieces = WINDOWS[which]
    W, H = 1024, 683
    y = np.linspace(0, 1, 2 * H)
    sky = np.stack([np.interp(y, [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)[:, None].repeat(2 * W, 1)
    if which == "index":  # stars
        g = np.random.default_rng(7)
        for _ in range(150):
            x, z, r, a = g.integers(8, 2 * W - 8), int(g.uniform(0, .5) * 2 * H) + 4, g.choice((1, 1, 1, 2)), g.uniform(.25, .9)
            sky[z - r:z + r + 1, x - r:x + r + 1] += (np.array((236, 232, 255)) - sky[z - r:z + r + 1, x - r:x + r + 1]) * a
    if which == "road":  # the sun on the horizon
        far = np.hypot(np.linspace(-.5, .5, 2 * W)[None], y[:, None] * H / W - .283)
        a = np.exp(-(far / .11) ** 1.4)[..., None]
        sky = sky * (1 - a) + np.array((255, 246, 200)) * a
    im = Image.fromarray(sky.astype(np.uint8)).convert("RGBA")
    im.alpha_composite(Image.open(SHOTS / f"{shot}_sky.png").convert("RGBA").resize((2 * W, 2 * H), Image.LANCZOS))
    a = np.asarray(im.convert("RGB").resize((W, H), Image.LANCZOS)) * (np.array((.84, .84, .92)) if which == "index" else 1)  # the hall is dim: the tiles stand on it
    Image.fromarray(a.astype(np.uint8)).save(UI / f"scene_{which}.png")
    cut = {}
    for k in pieces:
        k, *names = (k, k) if isinstance(k, str) else k
        ims = [Image.open(SHOTS / f"{shot}_{n}.png").convert("RGBA") for n in names]
        y, x = np.nonzero(np.max([np.asarray(im)[..., 3] for im in ims], 0) > 6)
        box = (x.min(), y.min(), x.max() + 1, y.max() + 1)
        w = ims[0].width
        cut[k] = ([im.crop(box) for im in ims], (box[0] + box[2]) / 2 / w, (box[1] + box[3]) / 2 / w, (box[2] - box[0]) / w)
    for q in np.arange(1, .3, -.02):
        one = {k: (round(v[3] * W * q), round(v[3] * W * q * v[0][0].height / v[0][0].width)) for k, v in cut.items()}
        at = shelve({k: (len(cut[k][0]) * (w + 2) - 2, h) for k, (w, h) in one.items()}, *size)
        if at:
            break
    sheet, art = Image.new("RGBA", size), {f"scene_{which}": (f"scene_{which}", 0, 0, W, H, 1, 1)}
    for k, (x, y) in at.items():
        n = len(cut[k][0])
        for i, im in enumerate(cut[k][0]):
            sheet.alpha_composite(fit(im, one[k][0]), (x + i * (one[k][0] + 2), y))
        art[f"{which}_{k}"] = (f"{which}_bits", x, y, one[k][0] + (2 if n > 1 else 0), one[k][1], n, 1, *(round(float(v), 4) for v in cut[k][1:]))
    Image.fromarray(bled(sheet), "RGBA").save(UI / f"{which}_bits.png")
    uses[f"{which}_bits"] = f"{shot} window: what moves in front of its painting, cut out (SceneArt.luau says where)"
    print(f"{which}_bits at {q:.2f}", one)
    write_art(art, lambda name: name not in art)


def gifts():
    """the Gifts window's sunset in the same look: the two halves PlaytimeScreen lays side by side (rew_dusk_l / _r, 16 columns in common)"""
    im = Image.open(SHOTS / "Gifts_sky.png").convert("RGBA")
    W, H = im.size
    y, x = (np.mgrid[0:H, 0:W] + .5) / W
    far = np.hypot((x - .25) * np.where(x > .25, 1, 1.25), (y - .12) * 1.25) + .1 * np.clip(.12 - y, 0, 1)  # from the sun
    stops = ((0, (255, 240, 170)), (.06, (255, 222, 120)), (.16, (255, 164, 96)), (.28, (250, 92, 130)), (.42, (214, 66, 176)), (.56, (146, 74, 206)), (.8, (92, 70, 198)), (1.2, (76, 60, 180)))
    sky = np.stack([np.interp(far, [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
    g = np.random.default_rng(3)
    for _ in range(60):  # stars where it is violet
        u, v, r, a = int(g.uniform(.6, .99) * W), int(g.uniform(.01, .3) * H), g.choice((1, 1, 2)), g.uniform(.25, .85)
        sky[v:v + r, u:u + r] += (255 - sky[v:v + r, u:u + r]) * a
    back = Image.fromarray(sky.astype(np.uint8)).convert("RGBA")
    back.alpha_composite(im)
    a = np.asarray(back.convert("RGB").resize((1584, 862), Image.LANCZOS), np.float32)
    k = np.clip((np.arange(862)[:, None, None] / 862 - .36) / .5, 0, 1)
    a += (np.array((50, 28, 126), np.float32) - a) * k * k * (3 - 2 * k) * .72  # quiet at the foot, where the tiles lie
    a = Image.fromarray(a.astype(np.uint8))
    a.crop((0, 0, 800, 862)).save(UI / "rew_dusk_l.png")
    a.crop((784, 0, 1584, 862)).save(UI / "rew_dusk_r.png")


if __name__ == "__main__":
    if sys.argv[1:2] and sys.argv[1] in WINDOWS:
        blocks(sys.argv[1])
    elif sys.argv[1:2] == ["gifts"]:
        gifts()
    elif sys.argv[1:2] == ["zones"]:
        zones([int(a) for a in sys.argv[2:]] or range(1, len(ZONES) + 1))
    else:
        paintings()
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
