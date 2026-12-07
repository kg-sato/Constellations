"""Compose a 1920x1080 store thumbnail from an in-engine shot (REF-194..197 style): crop to 16:9, colour punch,
soft vignette, chunky outlined title (and optional sub line) in a gold or custom gradient.
    python tools/thumb_compose.py <in.png> <out.png> "<TITLE>" ["<SUB>"] [--top] [--colors=#FFE45C,#FF9A1F]"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1920, 1080
FONT = r"C:\Windows\Fonts\ariblk.ttf"


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fit(img):
    r = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def vignette(img):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((-W * 0.15, -H * 0.2, W * 1.15, H * 1.2), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    dark = ImageEnhance.Brightness(img).enhance(0.55)
    return Image.composite(img, dark, mask)


def gradient_text(base, text, size, cy, colors):
    font = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(base)
    while d.textlength(text, font=font) > W * 0.92 and size > 40:
        size -= 6
        font = ImageFont.truetype(FONT, size)
    tw = d.textlength(text, font=font)
    x = (W - tw) / 2
    box = d.textbbox((x, cy), text, font=font, anchor="lm")
    # drop shadow + thick dark outline
    sh = Image.new("RGBA", (W, H), 0)
    ImageDraw.Draw(sh).text((x + 8, cy + 12), text, font=font, anchor="lm", fill=(0, 0, 0, 170), stroke_width=size // 9, stroke_fill=(0, 0, 0, 170))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.text((x, cy), text, font=font, anchor="lm", fill=(25, 18, 40, 255), stroke_width=size // 9, stroke_fill=(25, 18, 40, 255))
    # vertical gradient fill through the glyph mask
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((x, cy), text, font=font, anchor="lm", fill=255)
    top, bot = hexrgb(colors[0]), hexrgb(colors[1])
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    y0, y1 = box[1], max(box[3], box[1] + 1)
    for y in range(H):
        t = min(1, max(0, (y - y0) / (y1 - y0)))
        gd.line([(0, y), (W, y)], fill=tuple(round(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    base.paste(grad, (0, 0), mask)
    # gloss: a white highlight on the upper third of the letters
    hl = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hl).rectangle((0, y0, W, y0 + (y1 - y0) * 0.35), fill=90)
    base.paste((255, 255, 255, 255), (0, 0), Image.composite(hl, Image.new("L", (W, H), 0), mask))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    src, out, title = args[0], args[1], args[2]
    sub = args[3] if len(args) > 3 else ""
    colors = ["#FFF27A", "#FF9A1F"]
    for f in flags:
        if f.startswith("--colors="):
            colors = f.split("=", 1)[1].split(",")
    img = fit(Image.open(src).convert("RGB"))
    img = ImageEnhance.Color(img).enhance(1.25)
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = vignette(img).convert("RGBA")
    top = "--top" in flags
    gradient_text(img, title, 170, 150 if top else H - 230, colors)
    if sub:
        gradient_text(img, sub, 96, 290 if top else H - 95, ["#FFFFFF", "#9FE8FF"])
    img.convert("RGB").save(out, quality=95)
    print("THUMB", out)


if __name__ == "__main__":
    main()
