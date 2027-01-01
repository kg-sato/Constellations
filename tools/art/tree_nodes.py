"""The Sky Tree's star fruits (2027-01-01): a fat glossy star that is his, and the same star in the dark for a level still to come. The clover on it
and its number are children in the game (src/client/UI/SkyTreeScreen.luau, whose STAR holds the same cells). Relief and gloss are the title
letters' (wing_tree.sculpt).

    python tools/art/tree_nodes.py [nodes] [sky]        (default: both)

Writes to assets/ui:
    tree_nodes   the two stars side by side, CELL px each
    tree_sky     the sky behind the tree: a glow in its middle, shafts of light, and the films' block clouds (ui_cloud_a, _b and
                 _bank of tools/art/ui_block_clouds.py) standing round it
then python tools/ui_upload.py tree_nodes tree_sky
The tree itself, its wood and its leaves: tools/art/tree_wood.py"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from wing_tree import INK, K, U, UI, over, ramp, sculpt, shrink, smooth

PX = U * K
CLOUDS = UI  # where the block clouds lie
CELL = 320
# a colour's ramp from the foot of a face to its light top, then the side under it
TONE = {
    "his": ([(150, 40, 232), (186, 84, 255), (222, 138, 255), (255, 214, 255)], (78, 14, 150)),
    "later": ([(44, 38, 104), (58, 52, 130), (74, 70, 156), (104, 104, 192)], (22, 18, 64)),
}


def solid(masks, tone, bevel, drop, line, gloss=1.0, relief=1.0, soft=.5, crease=.026):
    """a chunky glossy piece: its face in the tone's ramp, a side that drops, one outline, a soft shadow. masks: its blocks from the
    back to the front, each with its own soft edge and a crease round it"""
    masks = masks if isinstance(masks, list) else [masks]
    whole = np.any(masks, 0)
    s = sculpt(whole, PX, bevel, drop, line)
    H = whole.shape[0]
    rows = np.where(whole.any(1))[0]
    v = np.clip((np.arange(H) - rows[0]) / max(rows[-1] - rows[0], 1), 0, 1)[:, None] * np.ones((1, H))
    stops, side = TONE[tone]
    side = np.array(side) / 255
    face = np.broadcast_to(side, (H, H, 3)).copy()
    for i, m in enumerate(masks):
        q = s if len(masks) == 1 else sculpt(m, PX, bevel, 0, 0)
        if i:
            near = np.clip(crease * PX - ndimage.distance_transform_edt(~m) + .5, 0, 1)[..., None]
            face = face * (1 - near) + side * near
        f = ramp(stops, 1 - v)
        f = f * (1 - relief * (.46 * smooth(q["dark"], 0, .95))[..., None])
        f = f + (1 - f) * (relief * .42 * smooth(q["lift"], 0, .4))[..., None]
        f = f + (1 - f) * (gloss * .8 * q["shine"])[..., None]
        face = face * (1 - q["front"][..., None]) + f * q["front"][..., None]
    base = np.broadcast_to(np.array(INK) / 255, face.shape)
    rgb, a = over(base, np.maximum(s["ink"], s["shadow"] * soft * 2), side * s["deep"][..., None], s["side"])
    rgb, a = over(rgb, a, np.clip(face, 0, 1), s["front"])
    edge = np.abs(np.mgrid[0:H, 0:H] + .5 - H / 2).max(0) / PX  # the shadow ends inside the cell
    a = a * np.clip((H / PX / 2 - edge) / .06, 0, 1)
    return shrink(rgb, a)


def star(out, into, soft):
    """a five-pointed star's mask: its points out from the middle, its dents in (units), every corner rounded"""
    n = CELL * K
    a = np.radians(np.arange(10) * 36 - 90)
    r = np.where(np.arange(10) % 2 == 0, out, into)
    im = Image.new("L", (n, n))
    ImageDraw.Draw(im).polygon([(float(n / 2 + q * np.cos(t) * PX), float(n / 2 + (q * np.sin(t) + .02) * PX)) for q, t in zip(r, a)], fill=255)
    return ndimage.gaussian_filter(np.asarray(im, np.float32) / 255, soft * PX) > .5


def fruit(tone):
    mask = star(1.56, .86, .13)
    c = solid(mask, tone, .2, .2, .085, gloss=.5 if tone == "his" else .2, relief=.6)
    sd = (ndimage.distance_transform_edt(mask) / PX).reshape(CELL, K, CELL, K).mean((1, 3))
    c[..., :3] += (1 - c[..., :3]) * (np.clip(1 - np.abs(sd - .15) / .03, 0, 1) * (.6 if tone == "his" else .18))[..., None]  # an inner line of light
    if tone == "his":  # a light behind the clover
        ys, xs = (np.mgrid[:CELL, :CELL] + .5) / U - CELL / U / 2
        c[..., :3] += (1 - c[..., :3]) * (np.exp(-((xs / .5) ** 2 + ((ys + .12) / .46) ** 2)) * .5 * np.clip((sd - .17) / .05, 0, 1))[..., None]
    return c


def nodes():
    sheet = np.concatenate([fruit("his"), np.zeros((CELL, 4, 4)), fruit("later")], 1)
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + .5).astype("uint8"), "RGBA").save(UI / "tree_nodes.png", optimize=True)
    print("wrote tree_nodes", sheet.shape)


def sky():
    W, H = 1024, 680
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = xs + .5, ys + .5
    c = lambda *v: np.array(v, np.float32) / 255
    stops = [(0, (34, 92, 232)), (.24, (52, 134, 250)), (.46, (104, 190, 255)), (.62, (160, 222, 255)), (.76, (206, 240, 255)), (1, (190, 230, 255))]
    rgb = np.stack([np.interp(y / H, [k for k, _ in stops], [v[i] / 255 for _, v in stops]) for i in range(3)], -1).astype(np.float32)
    # the light: a broad glow behind the heart and shafts that fall from the upper right
    glow = np.exp(-(((x - W * .5) / (W * .36)) ** 2 + ((y - H * .47) / (H * .34)) ** 2))[..., None]
    rgb = rgb + (np.array([1.0, .985, .90]) - rgb) * glow * .50
    an = np.arctan2(y + H * .30, W * .86 - x)
    beams = sum(np.exp(-((an - q) / w) ** 2) * k for q, w, k in ((.62, .030, .5), (.74, .050, .9), (.90, .035, .6), (1.04, .060, .8), (1.22, .040, .5)))
    beams = beams * np.clip(1 - np.hypot(x - W * .86, y + H * .30) / (H * 1.35), 0, 1)
    rgb = rgb + (np.array([1.0, .97, .84]) - rgb) * np.clip(beams * .55, 0, 1)[..., None]
    pic = Image.fromarray((np.clip(rgb, 0, 1) * 255 + .5).astype("uint8"), "RGB").convert("RGBA")

    def cloud(name, cx, foot, wide, top, base, flip=False, melt=.6):
        """a block cloud from its lit tops to its shade; its foot melts into what is behind it"""
        im = Image.open(CLOUDS / (name + ".png")).convert("RGBA")
        im = im.resize((round(wide), round(wide * im.height / im.width)), Image.LANCZOS)
        im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
        a = np.asarray(im, np.float32) / 255
        t = np.clip((a[..., :3].mean(-1, keepdims=True) - .76) / .24, 0, 1) ** 2.4  # white on the lit edges, a light blue face
        fade = 1 - smooth(np.linspace(0, 1, im.height), melt, 1)[:, None, None]
        out = np.concatenate([base + (top - base) * t, a[..., 3:] * fade], -1)
        lay = Image.new("RGBA", pic.size)
        lay.paste(Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype("uint8"), "RGBA"), (round(cx - im.width / 2), round(foot - im.height)))
        pic.alpha_composite(lay)
    far, mid, near, front = (c(178, 222, 255), c(104, 176, 249)), (c(214, 238, 255), c(118, 188, 251)), (c(240, 249, 255), c(134, 198, 252)), (c(255, 255, 255), c(150, 207, 253))
    # a bowl: high at the sides, low in the middle, where the light is
    for q in (("ui_cloud_b", 140, 196, 176, *far), ("ui_cloud_a", 905, 176, 170, *far, True), ("ui_cloud_a", 306, 112, 104, *far), ("ui_cloud_b", 776, 262, 104, *far, True),
              ("ui_cloud_a", 330, 520, 250, *far), ("ui_cloud_b", 690, 516, 250, *far, True), ("ui_cloud_b", 512, 548, 230, *far),
              ("ui_cloud_a", 40, 470, 330, *mid), ("ui_cloud_b", 990, 462, 340, *mid, True), ("ui_cloud_b", 236, 560, 290, *mid, True), ("ui_cloud_a", 800, 560, 300, *mid),
              ("ui_cloud_b", 60, 612, 400, *near), ("ui_cloud_a", 968, 610, 410, *near, True), ("ui_cloud_a", 420, 640, 330, *near), ("ui_cloud_b", 650, 646, 320, *near, True),
              ("ui_cloud_bank", 512, 742, 1024, *front, False, .9)):
        cloud(*q)
    a = np.asarray(pic.convert("RGB"), np.float32)
    edge = np.clip(np.abs(2 * x / W - 1) ** 3.2 * .55 + np.clip(.22 - y / H, 0, 1) * 1.1, 0, .72)[..., None]  # deep blue corners hold the picture
    a = a * (1 - edge) + a * c(66, 126, 236) * edge + np.random.default_rng(1).uniform(-.5, .5, (H, W, 3))  # (no bands in the run of colour)
    Image.fromarray(np.clip(a + .5, 0, 255).astype("uint8"), "RGB").save(UI / "tree_sky.png", optimize=True)
    print("wrote tree_sky")


if __name__ == "__main__":
    for want in sys.argv[1:] or ["nodes", "sky"]:
        globals()[want]()
