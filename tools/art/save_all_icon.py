"""icon_save3: Save All 3 as a picture that needs no words (owner, 2026-12-30: "the daily rewards such as the day 6 one which gives you like 3 of those pick all three are hard to understand
from just text"): the three pets of a rescue as three cards, each with a green tick; three paws only said "a pet" three times over. From the windows' own pet pictures
(tools/art/pet_pics.py) and icon_check.
    python tools/art/save_all_icon.py  ->  assets/ui/icon_save3.png; then python tools/ui_upload.py icon_save3"""
import pathlib

from PIL import Image, ImageDraw, ImageFilter

UI = pathlib.Path(__file__).resolve().parents[2] / "assets/ui"
SIZE, W, H, INK, RIM = 1200, 440, 560, (16, 26, 92, 255), (255, 255, 255, 255)
tick = Image.open(UI / "icon_check.png").convert("RGBA")
tick = tick.crop(tick.getbbox())


def rounded(w, h, r):
    m = Image.new("L", (w * 2, h * 2))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), 2 * r, 255)
    return m.resize((w, h), Image.LANCZOS)


def card(pet, face, top, low):
    """a card with the pet's face large on it; face = middle x and y, height, in shares of the pet's picture"""
    c = Image.new("RGBA", (W + 44, H + 44))
    c.paste(INK, (0, 0), rounded(W + 44, H + 44, 92))
    c.paste(RIM, (16, 16), rounded(W + 12, H + 12, 78))
    ground = Image.linear_gradient("L").resize((W, H))
    inner = Image.composite(Image.new("RGBA", (W, H), low), Image.new("RGBA", (W, H), top), ground)
    im = Image.open(UI / "pets" / f"pet_{pet}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    k = H / (face[2] * im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    full = Image.new("RGBA", (W, H))
    full.paste(im, (round(W / 2 - face[0] * im.width), round(H * .46 - face[1] * im.height)), im)
    inner.alpha_composite(full)
    c.paste(inner, (22, 22), rounded(W, H, 72))
    return c


page = Image.new("RGBA", (SIZE, SIZE))
# left and right behind, the third in front; where each card stands, how it leans, where its tick lies
for pet, face, top, low, x, y, lean, tx, ty in (
        ("CloudPuppy", (.70, .43, .62), (150, 226, 255, 255), (52, 128, 240, 255), 290, 560, 11, 170, 850),
        ("WindBunny", (.55, .40, .74), (255, 190, 226, 255), (232, 78, 168, 255), 910, 560, -11, 1030, 850),
        ("SkyChick", (.62, .24, .50), (255, 240, 130, 255), (255, 158, 40, 255), 600, 620, 0, 600, 990)):
    c = card(pet, face, top, low).rotate(lean, Image.BICUBIC, expand=True)
    at = (round(x - c.width / 2), round(y - c.height / 2))
    shade = Image.new("RGBA", page.size)
    shade.paste((16, 26, 92, 130), (at[0], at[1] + 14), c.getchannel("A"))
    page.alpha_composite(shade.filter(ImageFilter.GaussianBlur(16)))
    layer = Image.new("RGBA", page.size)
    layer.paste(c, at)
    page.alpha_composite(layer)
for tx, ty in ((180, 850), (1020, 850), (600, 1000)):
    k = 330
    t = tick.resize((k, round(tick.height * k / tick.width)), Image.LANCZOS)
    page.alpha_composite(t, (round(max(0, min(SIZE - t.width, tx - t.width / 2))), round(min(SIZE - t.height, ty - t.height / 2))))
box = page.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
side = max(box[2] - box[0], box[3] - box[1])
out = Image.new("RGBA", (side, side))
out.paste(page.crop(box), ((side - box[2] + box[0]) // 2, (side - box[3] + box[1]) // 2))
out.resize((512, 512), Image.LANCZOS).save(UI / "icon_save3.png")
