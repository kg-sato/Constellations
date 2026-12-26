"""The opened Sky Tree window without Studio: the real layout (src/client/UI/SkyTreeLayout.luau, SkyTreeArt.luau) and the real pictures, painted into
a capture of the window as SkyTreeScreen.luau draws them (its order, sizes and states; the words are close, not exact).
    python tools/tree_preview.py [low|pc|phone|whole ...] [n=0,12,30,49]      -> qa/tree_1226/<view>_<levels bought>.png
low: a low window (2.6 to 1), pc: a full 16:9 screen, phone: 20:9 as it opens, whole: the same zoomed all the way out"""
import math
import pathlib
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "art"))
from tree_layout import read  # noqa: E402

UI, OUT = ROOT / "assets" / "ui", ROOT / "qa" / "tree_1226"
FONT = str(next(pathlib.Path.home().glob("AppData/Local/Roblox/Versions/*/content/fonts/FredokaOne-Regular.ttf")))
SCREEN = (ROOT / "src/client/UI/SkyTreeScreen.luau").read_text(encoding="utf-8")
NODES = {k: [int(v) for v in r.split(",")] for k, r in re.findall(r"(\w+) = \{ (\d+, \d+, \d+, \d+) \}", SCREEN[SCREEN.index("local NODES = {"):SCREEN.index("local TILE, TOKEN")])}
CONFIG = (ROOT / "src/shared/Config/ShopConfig.luau").read_text(encoding="utf-8")
LADDER = {k: [float(c) for c in costs.split(",")] for k, costs in re.findall(r'\{ Key = "(\w+)".*?Costs = \{ (.*?) \}', CONFIG[CONFIG.index("ShopConfig.Ladders = {"):CONFIG.index("ShopConfig.LadderByKey")], re.S)}
VALUE = {k: [float(c) for c in v.split(",")] for k, v in re.findall(r'\{ Key = "(\w+)".*?Values = \{ (.*?) \}', CONFIG[CONFIG.index("ShopConfig.Ladders = {"):CONFIG.index("ShopConfig.LadderByKey")], re.S)}
ROWS = {"Space": ("teal", None, "Space", "icon_pedestal"), "Income": ("green", "bill", "Income", "icon_cash"), "Training": ("blue", "up", "Tailwind", "icon_wingpower"),
        "Luck": ("violet", "clover", "Luck", "icon_luck"), "Bag": ("pink", "paw", "Bag", "icon_pets")}
TONE = {"green": (36, 184, 70), "teal": (10, 164, 158), "blue": (24, 146, 238), "violet": (152, 86, 250), "pink": (246, 62, 152)}
ROW = {"green": 0, "teal": 1, "blue": 2, "violet": 3, "pink": 4}
TILE, TOKEN = 2.8 / 2.16, 1.6 / 1.06
NUMBER = {"bill": .46, "up": .52, "clover": .41, "paw": .63}
VIEWS = {  # the capture, the tree's part of it (px of the picture), how big it is painted, the shape's window
    "low": ("qa/now1226/pc_16x9_01_SkyTree.png", (38, 158, 1462, 708), 1), "pc": ("qa/sky_tree/look_00.png", (41, 204, 1287, 1014), 1),
    "phone": ("qa/sky_tree/tree_phone.png", (56, 108, 634, 291), 2.7), "whole": ("qa/sky_tree/tree_phone.png", (56, 108, 634, 291), 2.7)}
ISLES = [[float(v) for v in m] for m in re.findall(r"\{ (-?[\d.]+), (-?[\d.]+), ([\d.]+) \}", re.search(r"local ISLES = (.*)", SCREEN).group(1))]
HIGH, LOW = (float(v) for v in re.search(r"local HIGH, LOW = ([\d.]+), ([\d.]+)", SCREEN).groups())
art = {}


def sheet(name):
    if name not in art:
        art[name] = Image.open(UI / (name + ".png")).convert("RGBA")
    return art[name]


def pieces():
    t = (ROOT / "src/client/UI/SkyTreeArt.luau").read_text(encoding="utf-8")
    out, shape = {}, None
    for line in t.splitlines():
        m = re.match(r"\t(wide|tall) = \{$", line)
        shape = m.group(1) if m else None if line == "\t}," else shape
        m = re.match(r'\t+(\w+) = \{ Sheet = "(\w+)", Rect = \{ (.*?) \}, Box = \{ (.*?) \} \}', line)
        if m:
            out[(shape, m.group(1))] = (m.group(2), [int(v) for v in m.group(3).split(",")], [float(v) for v in m.group(4).split(",")])
    return out


class Window:
    def __init__(self, w, h, L, u, centre):
        self.im, self.L, self.u = Image.new("RGBA", (w, h)), L, u
        self.x0, self.y0 = w / 2 - centre[0] * u, h / 2 - centre[1] * u

    def at(self, x, y):
        return self.x0 + x * self.u, self.y0 + y * self.u

    def put(self, src, x, y, w, h=None, turn=0, tint=None, alpha=1.0, flip=False):
        """a picture w x h units big with its middle at x, y"""
        h = h or w
        im = src.transpose(Image.FLIP_LEFT_RIGHT) if flip else src
        im = im.resize((max(1, round(w * self.u)), max(1, round(h * self.u))), Image.LANCZOS)
        if tint or alpha < 1:
            t = tint or (255, 255, 255)
            im = Image.merge("RGBA", [c.point(lambda v, k=k: int(v * k)) for c, k in zip(im.split(), (*[q / 255 for q in t], alpha))])
        if turn:
            im = im.rotate(-turn, expand=True, resample=Image.BICUBIC)
        px, py = self.at(x, y)
        layer = Image.new("RGBA", self.im.size)
        layer.paste(im, (round(px - im.width / 2), round(py - im.height / 2)))
        self.im = Image.alpha_composite(self.im, layer)

    def word(self, s, x, y, w, h, fill=(255, 255, 255), dark=(17, 28, 94)):
        px, py = self.at(x, y)
        k = 4
        f = ImageFont.truetype(FONT, max(4, round(h * self.u * k)))
        b = f.getbbox(s)
        size = min(1, w * self.u * k / max(b[2] - b[0], 1))
        f = ImageFont.truetype(FONT, max(4, round(h * self.u * k * size)))
        W, H = round(w * self.u + 30), round(h * self.u + 24)
        t = Image.new("RGBA", (W * k, H * k))
        ImageDraw.Draw(t).text((W * k / 2, H * k / 2), s, font=f, fill=fill, anchor="mm", stroke_width=round(h * self.u * k * size * .13), stroke_fill=dark)
        t = t.resize((W, H), Image.LANCZOS)
        layer = Image.new("RGBA", self.im.size)
        layer.paste(t, (round(px - W / 2), round(py - H / 2)))
        self.im = Image.alpha_composite(self.im, layer)

    def pill(self, x, y, w, h, top, foot, edge=(17, 28, 94), text=None, tail=None):
        k = 4
        W, H = round(w * self.u * k), round(h * self.u * k)
        e = max(2, round(.075 * self.u * k))
        t = Image.new("RGBA", (W + 4 * e, H + 4 * e))
        d = ImageDraw.Draw(t)
        d.rounded_rectangle((e, e, W + 3 * e, H + 3 * e), radius=.42 * H + e, fill=edge)
        a = np.linspace(0, 1, H)[:, None, None]
        g = Image.fromarray(np.broadcast_to((np.array(top) * (1 - a) + np.array(foot) * a).astype(np.uint8), (H, W, 3)).copy())
        m = Image.new("L", (W, H))
        ImageDraw.Draw(m).rounded_rectangle((0, 0, W, H), radius=.42 * H, fill=255)
        t.paste(g, (2 * e, 2 * e), m)
        t = t.resize((t.width // k, t.height // k), Image.LANCZOS)
        px, py = self.at(x, y)
        layer = Image.new("RGBA", self.im.size)
        layer.paste(t, (round(px - t.width / 2), round(py - t.height / 2)))
        self.im = Image.alpha_composite(self.im, layer)
        if text:
            self.word(text, x, y, w * .86, h * .8)

    def glow(self, x, y, r, color, a):
        px, py = self.at(x, y)
        yy, xx = np.mgrid[0:self.im.height, 0:self.im.width]
        q = np.clip(1 - np.hypot(xx - px, yy - py) / (r * self.u), 0, 1) ** 2 * a * 255
        self.im = Image.alpha_composite(self.im, Image.merge("RGBA", [Image.new("L", self.im.size, c) for c in color] + [Image.fromarray(q.astype(np.uint8))]))


def short(n):
    for k, s in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= k:
            return "%g%s" % (round(n / k, 1), s)
    return "%g" % n


def value(key, v):
    return "+%d%%" % round(v * 100) if key == "Luck" else ("+%g" % v if key == "Space" else "%g" % v if key == "Bag" else "x" + short(v))


def bought(n):
    """n levels, the cheapest first (as SkyTreeScreen's QASkyTreeTest)"""
    lv = {k: 0 for k in LADDER}
    for _ in range(n):
        k = min((k for k in lv if lv[k] < len(LADDER[k])), key=lambda k: LADDER[k][lv[k]])
        lv[k] += 1
    return lv


def paint(view, n, t=0.0):
    src, (x0, y0, x1, y1), k = VIEWS[view]
    chrome = Image.open(ROOT / src).convert("RGBA")
    if k != 1:
        chrome = chrome.resize((round(chrome.width * k), round(chrome.height * k)), Image.LANCZOS)
        x0, y0, x1, y1 = (round(v * k) for v in (x0, y0, x1, y1))
    W, H = x1 - x0, y1 - y0
    shape = "tall" if view == "pc" else "wide"
    L, P = read(shape), pieces()
    B, lv, U = L["Box"], bought(n), L["U"]
    fit = min(W / (B[2] - B[0]), H / (B[3] - B[1]))
    centre, u = ((B[0] + B[2]) / 2, (B[1] + B[3]) / 2), fit
    if view == "phone":                                         # it opens on the next levels, 36 px a unit on its 932 px screen
        u = 36 * chrome.width / 932
        nxt = [L["Nodes"][q][lv[q]]["P"] for q in lv if lv[q] < len(LADDER[q])] or [L["Nodes"]["Training"][-1]["P"]]
        nodes = [nd["P"] for q in L["Nodes"].values() for nd in q]
        seen = lambda c: sum(abs(p[0] - c[0]) < W / 2 / u - .5 and abs(p[1] - c[1]) < H / 2 / u - .5 for p in nodes) + 20 * (max(abs(nxt[0][0] - c[0]) * u / W, abs(nxt[0][1] - c[1]) * u / H) < .3)
        centre = max(nodes + list(L["Tiles"].values()), key=seen)
    else:
        centre = (centre[0], B[3] - H / u / 2)                  # (it stands on the window's foot)
    w = Window(W, H, L, u, centre)
    sky = sheet("tree_sky")
    s = max(W * 1.08 / sky.width, H * 1.08 / sky.height)
    big = sky.resize((round(sky.width * s), round(sky.height * s)), Image.LANCZOS)
    w.im.paste(big, (round((W - big.width) / 2), round((H - big.height) / 2)))
    leaves = sheet("tree_leaves")

    def heaps(z):
        for key, h in sorted(((q, h) for q, hs in L["Crown"].items() for h in hs if h["Z"] == z), key=lambda h: -h[1]["At"]):
            tone = ROW[ROWS[key][0]]
            size = h["W"] * (1 if lv[key] >= h["At"] else h["Small"])
            sx = int(h["Shape"]) * 340
            sway = math.sin(t * 1.3 - h["X"] * .35)
            w.put(leaves.crop((sx, tone * 204, sx + 340, tone * 204 + 204)), h["X"] + .09 * sway, h["Y"], size, size * .6, h["Turn"] + sway, tint=(226, 222, 242) if z == 1 else None, flip=h["Flip"])

    def piece(key):
        s, (rx, ry, rw, rh), b = P[(None, "trunk") if key == "trunk" else (shape, key)]
        w.put(sheet(s).crop((rx, ry, rx + rw, ry + rh)), (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[2] - b[0], b[3] - b[1])

    s, (rx, ry, rw, rh), b = P[(None, "isle")]
    for x, y, q in ISLES:
        w.put(sheet(s).crop((rx, ry, rx + rw, ry + rh)), x, y + (b[1] + b[3]) / 2 * q, (b[2] - b[0]) * q, (b[3] - b[1]) * q, flip=x > 0)
    heaps(1)
    heaps(2)
    for key in ("Space", "Income", "Bag", "Luck", "Training"):
        piece(key)
    piece("trunk")
    heaps(3)
    bank = sheet("ui_cloud_bank")
    for i in range(-3, 4):
        w.put(bank, i * HIGH * 4 + 3, B[3] + LOW, HIGH * 4, HIGH)
    # the heart
    w.glow(0, 0, 4, (255, 226, 110), .3)
    parts = sheet("tree_parts")
    w.put(parts.crop((0, 0, 440, 440)), 0, 0, 4.4)
    w.put(sheet("icon_star"), 0, -.585, U["Hub"] * .33)
    small = u * (932 / chrome.width if k != 1 else 1) >= 24.9
    if small:
        w.word("%d/49" % n, 0, .43, U["Hub"] * .68, .8)
    cell = lambda name: sheet("tree_nodes").crop((NODES[name][0], NODES[name][1], NODES[name][0] + NODES[name][2], NODES[name][1] + NODES[name][3]))
    for key, (tone, token, label, icon) in ROWS.items():
        x, y = L["Tiles"][key]
        w.put(cell("tile_" + tone), x, y, U["Tile"] * TILE * .94)
        w.put(sheet(icon), x, y - .13 * U["Tile"], U["Tile"] * .62)
        top = len(LADDER[key])
        if small:
            w.word("Max" if lv[key] >= top else "%d/%d" % (lv[key], top), x, y + .285 * U["Tile"], U["Tile"] * .8, .62)
            q = L["Plates"][key]
            c = TONE[tone]
            w.pill(q["X"], q["Y"], q["W"], q["H"], [min(255, v + 40) for v in c], c, text=label)
    nexts = []
    for key, nodes in L["Nodes"].items():
        tone, token, _, icon = ROWS[key]
        for nd in nodes:
            l, big = nd["Level"], nd.get("Big")
            state = ("crown" if l == len(nodes) else "owned") if l <= lv[key] else "next" if l == lv[key] + 1 else "fog" if l > lv[key] + 5 else "locked"
            if state == "next":
                nexts.append((key, nd, l))
            else:
                node(w, cell, key, nd, l, state, small)
    for key, nd, l in nexts:
        c = TONE[ROWS[key][0]]
        w.glow(*nd["P"], nd["S"] * 1.6, c, .5)
        node(w, cell, key, nd, l, "next", small)
    if small:
        for key, nodes in L["Nodes"].items():
            nd = nodes[min(lv[key], len(nodes) - 1)]
            top = lv[key] >= len(nodes)
            a, b = ((255, 214, 80), (255, 160, 10)) if top else ((196, 255, 60), (120, 236, 0))
            vx, vy = nd["P"][0] - nd["Pill"][0], nd["P"][1] - nd["Pill"][1]
            if abs(vy) / U["PillH"] >= abs(vx) / U["PillW"]:
                sy, tx = (1 if vy > 0 else -1), max(.5 - U["PillW"] / 2, min(vx, U["PillW"] / 2 - .5))
                tail = (nd["Pill"][0] + tx, nd["Pill"][1] + sy * (U["PillH"] / 2 + .33), 0 if sy > 0 else 180)
            else:
                sx = 1 if vx > 0 else -1
                tail = (nd["Pill"][0] + sx * (U["PillW"] / 2 + .33), nd["Pill"][1], -90 * sx)
            w.pill(*nd["Pill"], U["PillW"], U["PillH"], a, b)
            w.put(cell("tail"), tail[0], tail[1], .8, turn=tail[2], tint=b)
            w.put(cell("tail_ink"), tail[0], tail[1], .8, turn=tail[2])
            w.word("Max" if top else "$" + short(LADDER[key][lv[key]]), *nd["Pill"], U["PillW"] * .86, U["PillH"] * .8)
    else:
        h = min(36, max(20, H * 932 / chrome.width * .07)) * chrome.width / 932 / u
        for key, (tone, _, label, _) in ROWS.items():
            (x, y), wide = L["Names"][key]["P"], (len(label) * .56 + 1) * h
            x += L["Names"][key]["A"][0] * wide / 2
            c = TONE[tone]
            w.pill(x, y, wide, h, [min(255, v + 40) for v in c], c, text=label)
    keep = chrome.crop((x0, y0, x1, y1))
    mask = Image.new("L", (W, H))                               # the window's round corners, and the title that hangs into it
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), radius=12 * k, fill=255)
    if view in ("low", "pc"):
        a = np.asarray(keep).astype(int)
        tw, th = (298, 18) if view == "low" else (440, 24)
        d = a[:th, :tw]
        ink = ((d[..., 2] < 150) | (d.min(-1) > 150)) & (d[..., 2] > d[..., 0] - 20)
        m = np.asarray(mask).copy()
        m[:th, :tw][ink] = 0
        q = (100, 0, 132, 17) if view == "low" else (112, 0, 150, 23)
        ImageDraw.Draw(tail := Image.new("L", (W, H))).ellipse((q[0], q[1] - 20, q[2], q[3]), fill=255)
        m[np.asarray(tail) > 0] = 0
        mask = Image.fromarray(m)
    out = chrome.copy()
    out.paste(w.im.convert("RGB"), (x0, y0), mask)
    return out.convert("RGB")


def node(w, cell, key, nd, l, state, small):
    U = w.L["U"]
    tone, token, _, icon = ROWS[key]
    big, lit, far = nd.get("Big"), state in ("owned", "next"), state == "fog"
    tile = big or not token
    size = nd["S"] * ((U["NextBig"] if big else U["NextSmall"]) if state == "next" else U["Locked"] if state in ("locked", "fog") else 1)
    name = ("tile_" + ("gold" if state == "crown" else tone if lit else "locked")) if tile else token + ("" if lit else "_locked")
    x, y = nd["P"]
    tint = (204, 224, 255) if far else None
    w.put(cell(name), x, y, size * (TILE if tile else TOKEN), tint=tint, alpha=.92 if far else 1)
    if tile:
        w.put(sheet("icon_star" if state == "crown" else icon), x, y - .14 * size, size * .66, alpha=1 if lit or state == "crown" else .5 if far else .65)
        if small:
            if state != "crown":
                w.word(str(l), x + size * ((.14 if l < 10 else .27) - .5), y - .37 * size, size * .62, size * .4)
            w.word(value(key, VALUE[key][l]), x, y + .29 * size, size * .86, size * .3)
    elif small:
        w.word(str(l), x, y + (NUMBER[token] - .5) * size, size * .8, size * .5)
        if state == "next":
            w.word(value(key, VALUE[key][l]), x, y + .5 * size, size * 1.3, size * .33)


if __name__ == "__main__":
    opts = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    views = [a for a in sys.argv[1:] if "=" not in a] or list(VIEWS)
    OUT.mkdir(exist_ok=True)
    for v in views:
        for n in (int(q) for q in opts.get("n", "0,12,30,49").split(",")):
            paint(v, n).save(OUT / ("%s_%02d.png" % (v, n)))
            print("ok", v, n, flush=True)
