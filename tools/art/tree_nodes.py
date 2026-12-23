"""The Sky Tree's nodes and boughs (owner, 2026-12-22, on the round badges with a number before them: "the icons / look for the skill
tree still isnt the best and needs some work"). Every upgrade has a colour and a shape of its own, so a bough says which one it is
without a word: a small level is the upgrade's own token, a medallion and every fifth level a chunky tile that carries its picture
(the picture and the level's number are children in the game). Out of reach they are the same shapes in ice. Relief and gloss are the
title letters' (wing_tree.sculpt).

    python tools/art/tree_nodes.py [nodes] [bough] [parts] [sky]        (default: all)

Writes to assets/ui (drawn by src/client/UI/SkyTreeScreen.luau, whose PARTS and ROW hold the same cells and rows):
    tree_nodes   the tiles (one a colour, gold, locked), the tokens (in colour, locked, and the edge of one that can be bought) and the
                 tail of a price's bubble
    tree_bough   a strip of blocks a colour, the locked one and gold, cut by the game into short pieces along a curve
    tree_parts   the heart (tools/art/tree_icons.py, in Blender: half a minute) and the soft light
    tree_sky     the sky behind the tree: a glow behind the heart, shafts of light, and the films' block clouds (ui_cloud_a, _b and
                 _bank of tools/art/ui_block_clouds.py) standing round it
then python tools/ui_upload.py tree_nodes tree_bough tree_parts tree_sky"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import tree_icons
from wing_tree import INK, K, SHEET, U, UI, lit, over, ramp, save, sculpt, shrink, smooth, stage

PX = U * K
CLOUDS = UI  # where the block clouds lie
# a colour's ramp from the foot of a face to its light top, then the side under it
TONE = {
    "green": ([(16, 158, 62), (42, 204, 78), (112, 240, 96), (190, 255, 140)], (6, 92, 44)),       # Income
    "teal": ([(4, 142, 140), (16, 190, 178), (64, 230, 206), (168, 255, 232)], (2, 84, 92)),       # Space
    "blue": ([(10, 96, 224), (22, 142, 255), (70, 190, 255), (160, 232, 255)], (6, 52, 150)),      # Tailwind
    "violet": ([(118, 44, 224), (154, 80, 255), (192, 130, 255), (232, 192, 255)], (66, 16, 142)),  # Luck
    "pink": ([(222, 32, 132), (255, 82, 168), (255, 138, 198), (255, 204, 228)], (138, 8, 88)),    # Bag
    "gold": ([(240, 138, 8), (255, 178, 22), (255, 214, 60), (255, 244, 150)], (158, 72, 0)),      # maxed
    "locked": ([(178, 204, 245), (200, 221, 252), (232, 243, 255), (255, 255, 255)], (116, 148, 214)),  # ice
}
FROST = ([(140, 174, 238), (164, 196, 248), (196, 219, 254), (228, 240, 255)], (96, 134, 206))  # a locked bough: a shade under the levels on it
CELL, EDGE = 160, 180  # a token's cell; that of its edge
CELLS = {  # left, top, width, height (px)
    "tile_green": (0, 0, 280, 280), "tile_teal": (284, 0, 280, 280), "tile_blue": (568, 0, 280, 280),
    "tile_violet": (0, 284, 280, 280), "tile_pink": (284, 284, 280, 280), "tile_gold": (568, 284, 280, 280),
    "tile_locked": (0, 568, 280, 280), "tail": (284, 568, 96, 96), "tail_ink": (384, 568, 96, 96), "lean": (484, 568, 96, 96), "lean_ink": (584, 568, 96, 96),
    "bill": (852, 0, CELL, CELL), "up": (852, 164, CELL, CELL), "clover": (852, 328, CELL, CELL), "paw": (852, 492, CELL, CELL),
    "bill_locked": (0, 852, CELL, CELL), "up_locked": (164, 852, CELL, CELL), "clover_locked": (328, 852, CELL, CELL), "paw_locked": (492, 852, CELL, CELL),
    "bill_edge": (284, 668, EDGE, EDGE), "up_edge": (472, 668, EDGE, EDGE), "clover_edge": (660, 668, EDGE, EDGE), "paw_edge": (844, 656, EDGE, EDGE),
}


def bars(w, *rects):
    """a mask of rounded blocks { x, y, wide, high, corner, turn } (units, the cell's middle at 0, 0; y down)"""
    n = int(w * U) * K
    out = np.zeros((n, n), bool)
    for x, y, bw, bh, r, turn in rects:
        im = Image.new("L", (n, n))
        ImageDraw.Draw(im).rounded_rectangle([n / 2 - bw / 2 * PX, n / 2 - bh / 2 * PX, n / 2 + bw / 2 * PX, n / 2 + bh / 2 * PX], r * PX, fill=255)
        im = im.rotate(-turn, Image.BICUBIC, translate=None)
        im = im.transform((n, n), Image.AFFINE, (1, 0, -x * PX, 0, 1, -y * PX))
        out |= np.asarray(im) > 127
    return out


def leaf(w, cx, cy, size, turn):
    """a clover's leaf: a heart, its point at the clover's middle"""
    n = int(w * U) * K
    t = np.linspace(0, 2 * np.pi, 400)
    hx, hy = np.sin(t) ** 3 * size * .45, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 17 * size / 2
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    im = Image.new("L", (n, n))
    ImageDraw.Draw(im).polygon([(float(p), float(q)) for p, q in zip((hx * c - hy * s + cx) * PX + n / 2, (hx * s + hy * c + cy) * PX + n / 2)], fill=255)
    return ndimage.gaussian_filter(np.asarray(im, np.float32) / 255, .03 * PX) > .5


def stalk(w, a, b, c, wide):
    """a clover's stalk: a fat line that bends from a over b to c"""
    n = int(w * U) * K
    im = Image.new("L", (n, n))
    for t in np.linspace(0, 1, 60):
        x, y = (((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r) * PX + n / 2 for p, q, r in zip(a, b, c))
        ImageDraw.Draw(im).ellipse([x - wide / 2 * PX, y - wide / 2 * PX, x + wide / 2 * PX, y + wide / 2 * PX], fill=255)
    return np.asarray(im) > 127


def arrow(w, y):
    """a fat arrow up"""
    n = int(w * U) * K
    im = Image.new("L", (n, n))
    pts = [(0, -.53), (.57, .03), (.31, .03), (.31, .47), (-.31, .47), (-.31, .03), (-.57, .03)]
    ImageDraw.Draw(im).polygon([(px * PX + n / 2, (py + y) * PX + n / 2) for px, py in pts], fill=255)
    return ndimage.gaussian_filter(np.asarray(im, np.float32) / 255, .055 * PX) > .5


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


def edge(masks, drop, line):
    """the clean edge round a token that can be bought: white, for the game gives it the upgrade's colour, in a thin dark line. Owner,
    2026-12-23, on the yellow light such a level stood in: "I still dont like the ... golden outlines for the skill tree icons\""""
    far = ndimage.distance_transform_edt(sculpt(np.pad(np.any(masks, 0), (EDGE - CELL) * K // 2), PX, .15, drop, line)["ink"] < .5) / PX
    white = np.clip((.10 - far) * PX + .5, 0, 1)[..., None]
    return shrink(np.array(INK) / 255 * (1 - white) + white, np.clip((.125 - far) * PX + .5, 0, 1))


def shapes():
    """a token's blocks from the back to the front and its colour. Every one has room for its level's number in the middle"""
    w = CELL / U
    y = -.05  # the side under a piece takes a little room at its foot
    B = lambda *rects: bars(w, *rects)
    bill = [B((0, y, 1.14, .86, .18, 0)), B((-.445, y, .10, .30, .05, 0)), B((.445, y, .10, .30, .05, 0)), B((0, y, .62, .62, .24, 0))]
    clover = [stalk(w, (0, -.05), (.02, .34), (.20, .45), .15)]  # behind the leaves, which are one block with deep cuts between them
    clover.append(np.any([leaf(w, sx * .215, sy * .215 - .105, .55, turn) for sx, sy, turn in ((-1, 1, -135), (1, 1, 135), (-1, -1, -45), (1, -1, 45))], 0))
    paw = [B((-.40, y - .07, .25, .31, .12, -18)), B((.40, y - .07, .25, .31, .12, 18)), B((-.155, y - .34, .27, .33, .13, -6)), B((.155, y - .34, .27, .33, .13, 6)),
           B((0, y + .20, .76, .54, .25, 0), (0, y + .05, .48, .40, .18, 0))]
    return {"bill": (bill, "green"), "up": ([arrow(w, y)], "blue"), "clover": (clover, "violet"), "paw": (paw, "pink")}


def tile(tone):
    """a TSR tile that stands out as a block: its face, an inner line of light, a thick side"""
    w = 2.8
    locked = tone == "locked"
    y = -.10
    mask = bars(w, (0, y, 2.16, 2.06, .46, 0))
    c = solid(mask, tone, .16, .22 if not locked else .16, .085 if not locked else .07, gloss=.35, relief=.55 if not locked else .3, soft=.5 if not locked else .35)
    sd = (ndimage.distance_transform_edt(mask) / PX).reshape(280, K, 280, K).mean((1, 3))
    line = np.clip(1 - np.abs(sd - .17) / .035, 0, 1) * (0 if tone == "gold" else .4 if locked else .65)  # (no pale gold frame, owner 2026-12-23)
    c[..., :3] = c[..., :3] + (1 - c[..., :3]) * line[..., None]
    if not locked:  # a light behind the picture, so green notes stand out on a green tile and a gold star on gold
        ys, xs = (np.mgrid[0:280, 0:280] + .5) / U - 1.4
        glow = np.exp(-((xs / .62) ** 2 + ((ys + .30) / .54) ** 2)) * .62 * np.clip((sd - .19) / .05, 0, 1)
        c[..., :3] = c[..., :3] + (1 - c[..., :3]) * glow[..., None]
    return c


def tail(tip=0):
    """the pointer of a price's bubble: its face, white to tint, which melts into the bubble at its top, and the ink on its two long sides.
    tip: how far its tip leans over to the right (units)"""
    n = 96 * K
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xs + .5) / PX - .48, (ys + .5) / PX
    # the edge a rounded triangle: .62 wide at the top, its tip .56 down
    half = .31 * (1 - np.clip(y / .60, 0, 1.2))
    m = ndimage.gaussian_filter(((np.abs(x - tip * y / .60) < half) & (y < .60)).astype(np.float32), .035 * PX) > .5
    m[: int(.06 * PX)] = np.abs(x[: int(.06 * PX)]) < .30
    ink = np.clip(.075 * PX - ndimage.distance_transform_edt(~m) + .5, 0, 1) * ~ndimage.binary_erosion(m, iterations=K)
    ink[: int(.085 * PX)] = 0  # as far as it lies in the bubble (SkyTreeScreen's pointTail)
    return shrink(np.ones(m.shape + (3,)), m * np.clip(y / .07, 0, 1)), shrink(np.broadcast_to(np.array(INK) / 255, m.shape + (3,)), ink)


def nodes():
    sheet = np.zeros((SHEET, SHEET, 4), np.float32)

    def put(name, c):
        x, y, w, h = CELLS[name]
        sheet[y:y + h, x:x + w] = c[:h, :w]
    for tone in TONE:
        put("tile_" + tone, tile(tone))
    for name, (blocks, tone) in shapes().items():
        put(name, solid(blocks, tone, .15, .13, .075))
        put(name + "_locked", solid(blocks, "locked", .15, .10, .06, gloss=.4, relief=.45, soft=.35))
        put(name + "_edge", edge(blocks, .13, .075))
    for name, c in zip(("tail", "tail_ink", "lean", "lean_ink"), tail() + tail(.36)):
        put(name, c)
    save("tree_nodes", sheet)


ROWS = ["green", "teal", "blue", "violet", "pink", "locked", "gold"]  # 128 px high each, 512 long; gold: the way to the level under the cursor
TURN = 256  # px along a strip after which its picture repeats: the game cuts pieces out of it anywhere
BLOCK = 128  # px of one block


def bough():
    """the tree's limbs as a run of blocks, each with its own soft edges: two tones in turn, like the candy rope of TSR-04"""
    k = 3
    H, L = 128 * k, 512 * k
    ys, xs = np.mgrid[0:H, 0:L].astype(np.float32)
    x, y = (xs + .5) / k, (ys + .5) / k - 62
    u = np.abs((x % BLOCK) - BLOCK / 2)  # from the middle of its block
    odd = (x // BLOCK) % 2
    hw, hh, r = BLOCK / 2 + 1, 44, 17
    qx, qy = u - (hw - r), np.abs(y) - (hh - r)
    sd = r - np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) - np.clip(np.minimum(np.maximum(qx, qy), 0) * -1, 0, None) * -1  # inside > 0
    m = sd > 0
    out = np.zeros((128 * len(ROWS), 512, 4), np.float32)
    bevel = 15
    t = np.clip(sd / bevel, 0, 1)
    height = bevel * np.sqrt(1 - (1 - t) ** 2) * .8
    wrap = lambda q: np.concatenate([q, q, q], 1)
    _, diff, shine = lit(wrap(height) / U, U * k)
    diff, shine = diff[:, L:2 * L], shine[:, L:2 * L]
    flat = .60 / np.linalg.norm([-.30, .74, .60])
    v = np.clip((y + hh) / (2 * hh), 0, 1)
    for i, tone in enumerate(ROWS):
        locked = tone == "locked"
        stops, side = FROST if locked else TONE[tone]
        face = ramp(stops, np.clip(.86 - .62 * v - (.16 if not locked else .10) * odd, 0, 1))
        lo, hi = np.clip(flat - diff, 0, 1), np.clip(diff - flat, 0, 1)
        g = .5 if locked else 1
        face = face * (1 - g * .75 * lo)[..., None]
        face = face + (1 - face) * (g * .8 * hi)[..., None]
        gloss = np.exp(-((y + 25) / 6) ** 2) * np.clip((hw - 16 - u) / 6, 0, 1)
        face = face + (1 - face) * np.clip(np.maximum(shine * .4, gloss * .7) * (g if not locked else .45), 0, 1)[..., None]
        groove = np.exp(-((BLOCK / 2 - u) / 3.2) ** 2)
        face = face * (1 - .45 * g * groove)[..., None]
        edge = np.array((66, 104, 186) if locked else INK) / 255
        d = ndimage.distance_transform_edt(~wrap(m))[:, L:2 * L] / k
        # a side under each block, then the ink
        low = np.zeros_like(m)
        deep = 9 * k
        for s in range(1, deep + 1):
            low[s:] |= m[:-s]
        body = m | low
        ink = np.clip((5.5 if locked else 8) - ndimage.distance_transform_edt(~wrap(body))[:, L:2 * L] / k + .5, 0, 1)
        rgb, al = over(np.broadcast_to(edge, m.shape + (3,)).astype(np.float32), ink, np.broadcast_to(np.array(side) / 255, m.shape + (3,)), ndimage.gaussian_filter(body.astype(np.float32), .5 * k, mode=("constant", "wrap")))
        rgb, al = over(rgb, al, np.clip(face, 0, 1), ndimage.gaussian_filter(m.astype(np.float32), .5 * k, mode=("constant", "wrap")))
        box = lambda q: q.reshape(128, k, 512, k, -1).mean((1, 3))
        cover = box(al[..., None])
        tone_ = box(rgb * al[..., None]) / np.maximum(cover, 1e-4)
        idx = ndimage.distance_transform_edt(cover[..., 0] < .02, return_distances=False, return_indices=True)
        out[i * 128:i * 128 + 128] = np.concatenate([tone_[tuple(idx)], cover], -1)
    save("tree_bough", out)


def heart():
    """the tree's middle, 3.96 units wide in its cell of 4.4, its dark edge and soft shadow as thick as the levels'"""
    tree_icons.run(["tree_heart"])
    pic = Image.fromarray((np.clip(tree_icons.art("tree_heart", .018), 0, 1) * 255 + .5).astype("uint8"), "RGBA")
    pic = pic.resize((396, round(396 * pic.height / pic.width)), Image.LANCZOS)
    out = Image.new("RGBA", (440, 440), tuple(INK) + (0,))
    out.paste(pic, (22, 244 - pic.height // 2))
    out = np.asarray(out, np.float32) / 255
    a = out[..., 3:]
    dark = ndimage.gaussian_filter(np.roll(a, 7, 0), (5, 5, 0)) * .5 * (1 - a) * np.clip((440 - np.arange(440)) / 6, 0, 1)[:, None, None]
    return np.concatenate([(out[..., :3] * a + np.array(INK) / 255 * dark) / np.maximum(a + dark, 1e-4), a + dark], -1)


def parts():
    sheet = np.zeros((444, 640, 4), np.float32)
    sheet[:440, :440] = heart()
    _, _, x, y = stage(1.92, 1.92)
    sheet[:192, 444:636] = shrink(np.ones(x.shape + (3,)), np.clip(1 - np.hypot(x, y) / .96, 0, 1) ** 2.2)
    save("tree_parts", sheet)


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
    for want in sys.argv[1:] or ["nodes", "bough", "parts", "sky"]:
        globals()[want]()
