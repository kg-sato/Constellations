"""The Sky Magnet's icon (Shop, 2026-12-23): python -P tools/art/shop_magnet_icon.py -> assets/ui/icon_magnet.png, 256 px.
A horseshoe magnet that pulls a gold ring of the sky to it, in the look of the other icons: round glossy shapes, a thick black
line, light from the upper left, the soft shadow of tools/ui_ai_icons.py (alpha blurred 10 px at 1024, 17 px down, 42 %)."""
import pathlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

N = 1024
OUT = pathlib.Path(__file__).resolve().parents[2] / "assets" / "ui" / "icon_magnet.png"
Y, X = np.mgrid[0:N, 0:N].astype(float)
LIGHT = np.array([-0.55, -0.83])  # where the light comes from, on the picture


def tube(dist, nx, ny, half, dark, mid, light):
    """a round bar seen from the front: dist = signed place across it, (nx, ny) = the way across"""
    u = np.clip(dist / half, -1, 1)
    side = u * (nx * LIGHT[0] + ny * LIGHT[1])  # 1 = the edge that faces the light
    k = np.clip(0.52 + 0.62 * side - 0.18 * u ** 2, 0, 1)[..., None]
    rgb = np.where(k < 0.5, dark + (mid - dark) * k * 2, mid + (light - mid) * (k * 2 - 1))
    gloss = np.exp(-((side - 0.52) / 0.13) ** 2)[..., None] * 0.62
    return rgb + (255 - rgb) * gloss


def over(img, rgb, mask):
    m = np.clip(mask, 0, 1)[..., None]
    a = img[..., 3:] / 255
    out = m + a * (1 - m)
    img[..., :3] = np.where(out > 0, (rgb * m + img[..., :3] * a * (1 - m)) / np.maximum(out, 1e-6), 0)
    img[..., 3:] = out * 255


def line(mask, px):
    return np.clip(px - ndimage.distance_transform_edt(mask < 0.5) + 0.5, 0, 1)


def C(*v):
    return np.array(v, float)


img = np.zeros((N, N, 4))
# the magnet: a half circle and two legs, turned so its feet look up and to the right
a = np.radians(40)
cx, cy, R, half, leg, tip = 430, 600, 196, 92, 236, 118
x = (X - cx) * np.cos(a) + (Y - cy) * np.sin(a)
y = -(X - cx) * np.sin(a) + (Y - cy) * np.cos(a)
r = np.hypot(x, y)
bow = y > 0
side = np.sign(x)
dist = np.where(bow, r - R, np.abs(x) - R)
nxl = np.where(bow, x / np.maximum(r, 1), side)
nyl = np.where(bow, y / np.maximum(r, 1), 0)
nx = nxl * np.cos(a) - nyl * np.sin(a)
ny = nxl * np.sin(a) + nyl * np.cos(a)
end = 26  # the feet's corners are a little round
q = np.stack([np.abs(dist) - (half - end), np.where(bow, -1e3, -y - (leg - end))])
d = np.hypot(*np.maximum(q, 0)) + np.minimum(q.max(0), 0) - end
body = np.clip(0.5 - d, 0, 1)
feet = body * np.clip(-y - (leg - tip) + 0.5, 0, 1)
seam = body * np.clip(9 - np.abs(-y - (leg - tip)) + 0.5, 0, 1)
black = C(18, 14, 24)
over(img, black, line(body, 30))
over(img, tube(dist, nx, ny, half, C(150, 12, 40), C(238, 38, 62), C(255, 132, 120)), body)
over(img, tube(dist, nx, ny, half, C(150, 164, 190), C(228, 236, 248), C(255, 255, 255)), feet)
over(img, black, seam)

# the ring it pulls: a gold hoop a little turned away
gx, gy, ga, gb, gh, t = 772, 268, 158, 176, 44, np.radians(-28)
u = ((X - gx) * np.cos(t) + (Y - gy) * np.sin(t)) / ga
v = (-(X - gx) * np.sin(t) + (Y - gy) * np.cos(t)) / gb
e = np.hypot(u, v)
ux, uy = u / np.maximum(e, 1e-6), v / np.maximum(e, 1e-6)
gd = (e - 1) * (ga * gb) / np.hypot(gb * ux, ga * uy)
hoop = np.clip(gh - np.abs(gd) + 0.5, 0, 1)
hx, hy = ux * np.cos(t) - uy * np.sin(t), ux * np.sin(t) + uy * np.cos(t)
over(img, black, line(hoop, 26))
over(img, tube(gd, hx, hy, gh, C(196, 98, 8), C(255, 190, 36), C(255, 244, 150)), hoop)

# fit and shadow like the rest of the set
art = Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGBA")
art = art.crop(art.getbbox())
k = 0.86 * N / max(art.size)
art = art.resize((round(art.width * k), round(art.height * k)), Image.LANCZOS)
full = Image.new("RGBA", (N, N))
at = ((N - art.width) // 2, (N - art.height) // 2 - 20)
full.paste(art, at)
al = full.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda p: int(p * 0.42))
sh = Image.new("RGBA", (N, N), (0, 0, 0, 0))
sh.putalpha(al)
out = Image.new("RGBA", (N, N))
out.paste(sh, (0, 17))
out = Image.alpha_composite(out, full).resize((256, 256), Image.LANCZOS)
out.save(OUT)
print(OUT, out.size)
