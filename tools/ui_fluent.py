"""Superseded on Day 16 by tools/ui_figma_icons.py (Steal an Egg / Throw Food for Animals look): rerunning this
overwrites those icons. Build the game's HUD icons from Microsoft Fluent Emoji 3D PNGs (MIT, assets/ui/fluent/LICENSE.txt, downloaded
2026-12-07 from github.com/microsoft/fluentui-emoji). Each source gets an optional recolour, a thick dark outline and a
small drop shadow so it matches the outlined simulator UI, then is written over assets/ui/icon_<name>.png.
Day 16 (owner: "generated ones aren't the best"): every object icon now comes from Fluent 3D, the emoji-style 3D look
Snipe for Baddies uses; only the plain button glyphs (check, chevron, close, plus) stay hand-drawn. The old icons are in git.
    python tools/ui_fluent.py            then   python tools/ui_upload.py <names>"""
import colorsys, pathlib
from PIL import Image, ImageFilter

UI = pathlib.Path(__file__).resolve().parents[1] / "assets" / "ui"
SRC = UI / "fluent"
OUTLINE = (22, 24, 46, 255)
# name: (source, recolour (hue degrees, lightness lo, lightness hi) or None to keep colours, crop box or None)
RECIPE = {
    "bag": ("backpack", None, None),  # the gold Pets plate, as Snipe's backpack
    "chest": ("package", None, None),
    "crown": ("crown", None, None),
    "daily": ("calendar", None, None),
    "gift": ("wrapped_gift", None, None),
    "egg": ("egg", None, None),
    "index": ("blue_book", None, None),
    "info": ("information", None, None),
    "music": ("musical_note", (275, 0.30, 0.80), None),  # the black note vanished on dark panels
    "paw": ("paw_prints", (125, 0.34, 0.78), (120, 100, 256, 256)),  # green equipped badge
    "pedestal": ("classical_building", None, None),
    "potion": ("test_tube", None, None),
    "settings": ("gear", None, None),
    "skip": ("fast-forward_button", None, None),
    "sound": ("speaker_high_volume", None, None),
    "speed": ("dashing_away", None, None),
    "stamina": ("battery", None, None),
    "star": ("star", None, None),
    "lock": ("locked", None, None),
    "luck": ("four_leaf_clover", None, None),
    "overdrive": ("high_voltage", None, None),
    "pets": ("paw_prints", (28, 0.42, 0.80), (120, 100, 256, 256)),  # the big paw only, orange
    "shop": ("basket", (356, 0.30, 0.74), None),  # wicker basket made red, as Snipe's
    "stardust": ("sparkles", None, None),
    "timer": ("stopwatch", None, None),
    "trash": ("wastebasket", None, None),  # stays grey: a red one read as the red shop basket
    "wings": ("wing", (200, 0.48, 0.95), None),  # sky-blue, mirrored into a pair below
    "wingpower": ("wing", (44, 0.45, 0.86), None),  # gold wing plus a blue up arrow below
}


def tint(im, rec, sat=0.8):
    """Recolour by hue and squeeze the source's lightness into [lo, hi] so its 3D shading survives but the colour reads."""
    hue, lo, hi = rec
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hls_to_rgb(hue / 360, lo + (hi - lo) * l, max(s, sat))
            px[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    return im


def fit(im, size):
    """Trim to content and fit inside a size x size box, centred."""
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())  # ignore faint edge pixels
    k = size / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size))
    out.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return out


def outlined(im, px=12):
    """Dark outline (dilated alpha) plus a soft shadow under it; drawn at 2x and scaled down so the edge is clean."""
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    a = im.getchannel("A").point(lambda v: 255 if v > 60 else 0)
    ring = a.filter(ImageFilter.MaxFilter(px * 4 + 1)).filter(ImageFilter.GaussianBlur(1))
    shadow = Image.new("L", ring.size)
    shadow.paste(ring, (0, 12))  # paste, not ImageChops.offset: offset wraps the bottom rows to the top
    shadow = shadow.filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 45 // 100)
    out = Image.new("RGBA", im.size)
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", im.size, 0)] * 3, shadow)))
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", im.size, c) for c in OUTLINE[:3]], ring)))
    out.alpha_composite(im)
    return out.resize((out.width // 2, out.height // 2), Image.LANCZOS)


def build(name):
    src, hue, box = RECIPE[name]
    im = Image.open(SRC / f"{src}_3d.png").convert("RGBA")
    if box:
        im = im.crop(box)
    if hue is not None:
        im = tint(im, hue)
    if name == "wings":  # pair: left wing mirrored, overlapping in the middle
        # Day 16: raised higher and closer, so the pair reads as a tall shape in a 30 px top bar disc (it was a thin bar)
        w = fit(im, 150).rotate(15, Image.BICUBIC, expand=True)
        pair = Image.new("RGBA", (270, 256))
        pair.alpha_composite(w.transpose(Image.FLIP_LEFT_RIGHT), (0, 20))
        pair.alpha_composite(w, (270 - w.width, 20))
        im = pair
    elif name == "wingpower":
        base = fit(im, 200)
        arrow = fit(Image.open(SRC / "up_arrow_3d.png").convert("RGBA"), 112)
        im = Image.new("RGBA", (256, 256))
        im.alpha_composite(base, (0, 28))
        im.alpha_composite(arrow, (140, 128))
    return outlined(fit(im, 226).crop((-15, -15, 241, 241)))  # 15 px margin so the outline fits


def main():
    for name in RECIPE:
        build(name).save(UI / f"icon_{name}.png")
        print("wrote icon_" + name)


if __name__ == "__main__":
    main()
