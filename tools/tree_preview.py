"""The Sky Tree without Studio: the real layout (src/client/UI/SkyTreeLayout.luau, SkyTreeArt.luau) and the real pictures, painted as
SkyTreeScreen.luau draws them in its window (its order, sizes and states; the words are close, not exact).
    python tools/tree_preview.py [pc|phone ...] [n=0,5,11,20,33,48,49]      -> qa/tree_1231/<view>_<levels bought>.png and one sheet of them all
pc: a full 16:9 screen, phone: a 20:9 phone, both the whole tree as it opens. Remade 2026-12-31: bought, later and the one next level
(qa/detail/ideas/IDEAS.md)"""
import math
import pathlib
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "art"))
import tree_layout as T  # noqa: E402
from tree_layout import read  # noqa: E402

UI, OUT = ROOT / "assets" / "ui", ROOT / "qa" / "tree_1231"
FONT = str(next(pathlib.Path.home().glob("AppData/Local/Roblox/Versions/*/content/fonts/FredokaOne-Regular.ttf")))
SCREEN = (ROOT / "src/client/UI/SkyTreeScreen.luau").read_text(encoding="utf-8")
NODES = {k: [int(v) for v in r.split(",")] for k, r in re.findall(r"(\w+) = \{ (\d+, \d+, \d+, \d+) \}", SCREEN[SCREEN.index("local NODES = {"):SCREEN.index("local TILE, TOKEN")])}
CONFIG = (ROOT / "src/shared/Config/ShopConfig.luau").read_text(encoding="utf-8")
LADDER = {k: [float(c) for c in costs.split(",")] for k, costs in re.findall(r'\{ Key = "(\w+)".*?Costs = \{ (.*?) \}', CONFIG[CONFIG.index("ShopConfig.Ladders = {"):CONFIG.index("ShopConfig.LadderByKey")], re.S)}
VALUE = {k: [float(c) for c in v.split(",")] for k, v in re.findall(r'\{ Key = "(\w+)".*?Values = \{ (.*?) \}', CONFIG[CONFIG.index("ShopConfig.Ladders = {"):CONFIG.index("ShopConfig.LadderByKey")], re.S)}
ROWS = {"Space": ("teal", None, "Bigger Pen", "icon_pedestal"), "Income": ("green", "bill", "Pet Money", "icon_cash"), "Training": ("blue", "up", "Faster Training", "icon_wingpower"),
        "Luck": ("violet", "clover", "More Luck", "icon_luck"), "Bag": ("pink", "paw", "Bigger Bag", "icon_pets")}
TONE = {"green": (36, 184, 70), "teal": (10, 164, 158), "blue": (24, 146, 238), "violet": (152, 86, 250), "pink": (246, 62, 152)}
ROW = {"green": 0, "teal": 1, "blue": 2, "violet": 3, "pink": 4}
TILE, TOKEN = 2.8 / 2.16, 1.6 / 1.06
VIEWS = {"pc": (1246, 810, 1, "tall"), "phone": (583, 252, 2, "wide")}  # the tree's window (px), how big it is painted, its shape
LEAST = [int(v) for v in re.search(r"local NEXT_PX, MEDAL_PX, PILL_PX = (\d+), (\d+), (\d+)", SCREEN).groups()]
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


def value(key, v):  # the ladder's own number (the game writes what the player knows: Kit.Upgrade)
    shown = [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 20]
    return "x%d" % shown[VALUE[key].index(v)] if key == "Luck" else "%g" % (v + 4) if key == "Space" else "%g" % v if key == "Bag" else "x" + short(v)


def bought(n):
    """n levels, the cheapest first (as SkyTreeScreen's QASkyTreeTest)"""
    lv = {k: 0 for k in LADDER}
    for _ in range(n):
        k = min((k for k in lv if lv[k] < len(LADDER[k])), key=lambda k: LADDER[k][lv[k]])
        lv[k] += 1
    return lv


def stand(shape, W, H, key, lvl):
    """where that level stands as the next one in a window of W x H px: SkyTreeLayout's own Next, asked as the screen asks it. Returns its
    place, its price's, the price's side and how many times their size close by the tile, a medallion and the price are"""
    ask = """
local L, U = Layout.Layout(BRANCHES, SHAPE), Layout.U
local B, W, H = L.Box, %d, %d
local u = math.min(W / (B[3] - B[1]), H / (B[4] - B[2]))
local kn, km, kp = math.max(1, %d / (U.Next * u)), math.max(1, %d / (U.Medal * u)), math.max(1, %d / (U.PillH * u))
local px = math.clamp(0.12 * H, 26, 44)
local w, h = 1.42 * px + 4.2 * px + 0.22 * px, 1.2 * px
local keep = if W < 700 then { X = B[1] + (8 + w / 2) / u, Y = B[4] - (6 + h / 2) / u, W = w / u, H = h / u } else nil
local r = Layout.Next(L, L.Nodes.%s[%d], { Half = U.Frame / 2 * kn, Medal = U.Medal / 2 * km, W = U.PillW * kp, H = U.PillH * kp, Gap = 0.42 * U.PillH * kp, Plates = u >= 24.9, Top = H / u - (B[4] - B[2]), Keep = keep })
print(string.format("%%f %%f %%f %%f %%d %%f %%f %%f", r.P.X, r.P.Y, r.Pill.X, r.Pill.Y, r.Side, kn, km, kp))
""" % (W, H, *LEAST, key, lvl)
    code = (T.ROOT / "src/client/UI/SkyTreeLayout.luau").read_text(encoding="utf-8").replace("--!nocheck", "")
    head = T.POST[:T.POST.index("local L = Layout.Layout(")]
    f = OUT / "ask.luau"
    f.write_text(T.PRE + code + head + ask.replace("BRANCHES", T.POST[T.POST.index("local L = Layout.Layout(") + 24:T.POST.index(", SHAPE)")]).replace("SHAPE", '"%s"' % shape), encoding="utf-8")
    out = subprocess.run([str(T.LUAU), str(f)], capture_output=True, text=True)
    f.unlink()
    v = [float(x) for x in out.stdout.split()]
    return (v[0], v[1]), (v[2], v[3]), int(v[4]), v[5], v[6], v[7]


def paint(view, n, t=0.0):
    W, H, k, shape = VIEWS[view]
    W, H = W * k, H * k
    L, P = read(shape), pieces()
    B, lv, U = L["Box"], bought(n), L["U"]
    u = min(W / (B[2] - B[0]), H / (B[3] - B[1]))
    w = Window(W, H, L, u, ((B[0] + B[2]) / 2, B[3] - H / u / 2))  # (it stands on the window's foot)
    sky = sheet("tree_sky")
    s = max(W * 1.08 / sky.width, H * 1.08 / sky.height)
    big = sky.resize((round(sky.width * s), round(sky.height * s)), Image.LANCZOS)
    w.im.paste(big, (round((W - big.width) / 2), round((H - big.height) / 2)))
    leaves = sheet("tree_leaves")

    def heaps(z):
        for key, h in sorted(((q, h) for q, hs in L["Crown"].items() for h in hs if h["Z"] == z), key=lambda h: -h[1]["At"]):
            tone = ROW[ROWS[key][0]]
            own = lv[key] >= h["At"]
            size = h["W"] * (1 if own else h["Small"])
            sx = int(h["Shape"]) * 340
            sway = math.sin(t * 1.3 - h["X"] * .35)
            w.put(leaves.crop((sx, tone * 204, sx + 340, tone * 204 + 204)), h["X"] + .09 * sway, h["Y"], size, size * .6, h["Turn"] + sway, tint=(226, 222, 242) if z == 1 else None, alpha=1 if own else .5, flip=h["Flip"])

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
    w.put(sheet("icon_star"), 0, -.06 * U["Hub"], U["Hub"] * .46)
    left = [q for q in lv if lv[q] < len(LADDER[q])]
    goal = min(left, key=lambda q: LADDER[q][lv[q]]) if left else None
    at = stand(shape, W // k, H // k, goal, lv[goal] + 1) if goal else None
    words, km = u / k >= 24.9, at[4] if at else max(1, LEAST[1] / (U["Medal"] * u / k))
    cell = lambda name: sheet("tree_nodes").crop((NODES[name][0], NODES[name][1], NODES[name][0] + NODES[name][2], NODES[name][1] + NODES[name][3]))
    for key, (tone, _, label, icon) in ROWS.items():
        x, y = L["Tiles"][key]
        s = U["Medal"] * km
        w.put(cell("tile_" + ("gold" if key not in left else tone)), x, y, s * TILE)
        w.put(sheet(icon), x, y - .06 * s, s * (.66 if words else .74))
        if words:
            w.word(value(key, VALUE[key][lv[key]]), x, y + .36 * s, s * 1.3, s * .32)
            q, c = L["Plates"][key], TONE[tone]
            w.pill(q["X"], q["Y"], q["W"], q["H"], [min(255, v + 40) for v in c], c, text=label)
    for key, nodes in L["Nodes"].items():
        for nd in nodes:
            l = nd["Level"]
            if key != goal or l != lv[key] + 1:
                node(w, cell, key, nd, "crown" if l == len(nodes) and l <= lv[key] else "owned" if l <= lv[key] else "later")
    if goal:
        (x, y), pill, side, kn, _, kp = at
        a, f = (196, 255, 60), (120, 236, 0)
        w.pill(*pill, U["PillW"] * kp, U["PillH"] * kp, a, f)
        s, out = .95 * U["PillH"] * kp, .36 * .95 * U["PillH"] * kp
        px = pill[0] - side * (U["PillW"] * kp / 2 + out) if abs(side) == 1 else pill[0]
        py = pill[1] + side / 2 * (U["PillH"] * kp / 2 + out) if abs(side) == 2 else pill[1]
        turn = 90 * side if abs(side) == 1 else 0 if side == 2 else 180
        w.put(cell("tail"), px, py, s, turn=turn, tint=f)
        w.put(cell("tail_ink"), px, py, s, turn=turn)
        w.word("$" + short(LADDER[goal][lv[goal]]), *pill, U["PillW"] * kp * .86, U["PillH"] * kp * .72)
        px, py = w.at(x, y)
        r = U["Frame"] * kn * u / 2
        ring = Image.new("RGBA", w.im.size)
        d = ImageDraw.Draw(ring)
        d.rounded_rectangle((px - r - 2 * k, py - r - 2 * k, px + r + 2 * k, py + r + 2 * k), radius=.56 * r, fill=(17, 28, 94, 255))
        d.rounded_rectangle((px - r, py - r, px + r, py + r), radius=.54 * r, fill=(255, 255, 255, 255))
        w.im = Image.alpha_composite(w.im, ring)
        w.put(cell("tile_" + ROWS[goal][0]), x, y, U["Next"] * kn * TILE)
        w.put(sheet(ROWS[goal][3]), x, y - .05 * U["Next"] * kn, U["Next"] * kn * .68)
    return w.im.convert("RGB")


def node(w, cell, key, nd, state):
    U = w.L["U"]
    tone, token, _, icon = ROWS[key]
    big, lit = nd.get("Big"), state != "later"
    tile = big or not token
    size = nd["S"] * (1 if lit else U["LaterBig"] if big else U["LaterSmall"])
    name = ("tile_" + ("gold" if state == "crown" else tone if lit else "locked")) if tile else token + ("" if lit else "_locked")
    x, y = nd["P"]
    w.put(cell(name), x, y, size * (TILE if tile else TOKEN), alpha=1 if lit else .62)
    if tile:
        w.put(sheet("icon_star" if state == "crown" else icon), x, y - .05 * size, size * .72, alpha=1 if lit else .5)


if __name__ == "__main__":
    opts = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    views = [a for a in sys.argv[1:] if "=" not in a] or list(VIEWS)
    OUT.mkdir(exist_ok=True)
    rows = []
    for v in views:
        rows.append([])
        for n in (int(q) for q in opts.get("n", "0,5,11,20,33,48,49").split(",")):
            rows[-1].append(paint(v, n))
            rows[-1][-1].save(OUT / ("%s_%02d.png" % (v, n)))
            print("ok", v, n, flush=True)
    small = [[im.resize((620, round(620 * im.height / im.width)), Image.LANCZOS) for im in row] for row in rows]
    out = Image.new("RGB", (630 * max(map(len, small)), sum(row[0].height + 10 for row in small)))
    y = 0
    for row in small:
        for i, im in enumerate(row):
            out.paste(im, (630 * i, y))
        y += row[0].height + 10
    out.save(OUT / "sheet.jpg", quality=88)
