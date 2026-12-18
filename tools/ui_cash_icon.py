"""Draws the money icon (icon_cash) in code, in the HUD icons' look: a stack of green bills and a green coin with a
white dollar sign, thick dark outlines and a gloss. Day 20: the AI route (tools/ui_ai_icons.py) had no credit left.
Writes the raw on magenta to assets/ui/ai_raw/icon_cash.png; then `python tools/ui_ai_icons.py cut icon_cash` keys it
out, fits it and adds the shared shadow, and `python tools/ui_upload.py icon_cash` uploads it.
    python tools/ui_cash_icon.py"""
import glob
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "ui", "ai_raw", "icon_cash.png")
N = 1024
INK = (24, 30, 40)
FONT = sorted(glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions", "*", "content", "fonts", "FredokaOne-Regular.ttf")))


def layer():
    return Image.new("RGBA", (N, N), (0, 0, 0, 0))


def bill(y_off):
    """one bill as its own layer: outline, green face, lighter inner border, dark oval and $, then turned"""
    im = layer()
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 170, 390 + y_off, 820, 690 + y_off
    d.rounded_rectangle((x0 - 16, y0 - 16, x1 + 16, y1 + 16), 44, fill=INK)
    face = Image.new("RGBA", (N, N))
    fd = ImageDraw.Draw(face)
    for y in range(int(y0), int(y1) + 1):
        t = (y - y0) / (y1 - y0)
        fd.line((x0, y, x1, y), fill=(int(124 - 64 * t), int(214 - 66 * t), int(98 - 38 * t), 255))
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1, y1), 30, fill=255)
    im.paste(face, (0, 0), m)
    d.rounded_rectangle((x0 + 26, y0 + 24, x1 - 26, y1 - 24), 18, outline=(170, 232, 140), width=10)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.ellipse((cx - 92, cy - 92, cx + 92, cy + 92), fill=(52, 128, 52))
    for ex in (x0 + 80, x1 - 80):
        d.ellipse((ex - 30, cy - 30, ex + 30, cy + 30), fill=(60, 140, 58))
    return im.rotate(10, resample=Image.BICUBIC, center=(N / 2, N / 2))


def main():
    im = Image.new("RGBA", (N, N), (255, 0, 255, 255))
    for i, off in enumerate((60, 0, -60)):
        b = bill(off)
        if i == 2:  # a soft gloss streak along the top bill's upper edge
            g = layer()
            ImageDraw.Draw(g).rounded_rectangle((200, 262, 800, 300), 18, fill=(255, 255, 255, 110))
            b.alpha_composite(g.rotate(10, resample=Image.BICUBIC, center=(N / 2, N / 2)).filter(ImageFilter.GaussianBlur(5)))
        im.alpha_composite(b)
    # the paper band round the stack's middle, drawn straight and turned with it
    band = layer()
    d = ImageDraw.Draw(band)
    d.rectangle((420, 300, 520, 790), fill=INK)
    d.rectangle((436, 300, 504, 790), fill=(246, 232, 190))
    mask = layer()
    md = ImageDraw.Draw(mask)
    for off in (60, 0, -60):
        md.rounded_rectangle((154, 374 + off, 836, 706 + off), 44, fill=(255, 255, 255, 255))
    mask = mask.rotate(10, resample=Image.BICUBIC, center=(N / 2, N / 2))
    band = band.rotate(10, resample=Image.BICUBIC, center=(N / 2, N / 2))
    band.putalpha(Image.composite(band.getchannel("A"), Image.new("L", (N, N), 0), mask.getchannel("A")))
    im.alpha_composite(band)
    # the coin, leaning on the front of the stack
    coin = layer()
    d = ImageDraw.Draw(coin)
    cx, cy, r = 640, 640, 235
    d.ellipse((cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), fill=INK)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 160, 70))
    for k in range(40):  # inner face: lighter toward the top left
        t = k / 39
        rr = (r - 26) * (1 - 0.5 * t)
        ox, oy = -60 * t, -70 * t
        d.ellipse((cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr), fill=(int(62 + 60 * t), int(190 + 40 * t), int(84 + 50 * t)))
    font = ImageFont.truetype(FONT[-1], 330) if FONT else ImageFont.load_default()
    d.text((cx, cy + 10), "$", font=font, anchor="mm", fill=(255, 255, 255), stroke_width=16, stroke_fill=INK)
    # gloss: a soft white crescent on the coin's upper left
    gloss = layer()
    gd = ImageDraw.Draw(gloss)
    gd.ellipse((cx - r + 44, cy - r + 38, cx + r * 0.3, cy - r * 0.18), fill=(255, 255, 255, 170))
    gd.ellipse((cx + r * 0.42, cy + r * 0.38, cx + r * 0.58, cy + r * 0.54), fill=(255, 255, 255, 150))
    gloss = gloss.filter(ImageFilter.GaussianBlur(5))
    coin.alpha_composite(gloss)
    im.alpha_composite(coin)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.convert("RGB").save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
