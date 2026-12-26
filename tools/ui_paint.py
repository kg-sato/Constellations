"""A picture of a screen of the game without Studio: runs the game's own client modules under luau.exe with a stand-in engine
(tools/ui_engine.luau: instances, layout, tweens, the clock) and paints what they lay out, with the game's own pictures. The words are the
game's letters. 3D views stay empty unless the caller hands over a picture for them (views). Used by tools/shop_preview.py and
tools/loading_preview.py; or for one screen of ScreenManager:
    python tools/ui_paint.py Shop out.png [size=1920x1080] [touch=0] [scroll=0] [args={ Section = "Boosts" }] [t=2]"""
import functools
import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
LUAU = ROOT.parents[1] / "Vendor" / "luau" / "luau.exe"
UI = ROOT / "assets" / "ui"
FONTS = next((pathlib.Path.home() / "AppData/Local/Roblox/Versions").glob("*/content/fonts/FredokaOne-Regular.ttf")).parent


# ---------------------------------------------------------------------------------------------------- run
@functools.lru_cache
def font(name, size):
    file = {"FredokaOne": "FredokaOne-Regular.ttf"}.get(name, "Montserrat-Bold.ttf")
    return ImageFont.truetype(str(FONTS / file if (FONTS / file).exists() else FONTS / "FredokaOne-Regular.ttf"), size)


def run(script, size=(1920, 1080), touch=False, calm=False, extra=(), files=None, top=58, safe=0):
    """runs script (luau, after the engine and the modules) and gives { name: tree } of its DUMP(name) calls and its other lines"""
    files = files or [p for d in ("src/shared", "src/client") for p in sorted((ROOT / d).rglob("*.luau"))]
    names = [p.relative_to(ROOT).as_posix() for p in files]
    wide = {chr(c): round(font("FredokaOne", 100).getlength(chr(c)) / 100, 4) for c in range(32, 127)}
    pre = [f"SCREEN, TOP, SAFE, TOUCH, CALM = {{ X = {size[0]}, Y = {size[1]} }}, {top}, {safe}, {str(touch).lower()}, {str(calm).lower()}", "REMOTES = true", *extra,
           "local W = {" + ",".join(f"[{json.dumps(k)}]={v}" for k, v in wide.items()) + "}",
           "function WIDTH(s) local n = 0 for ch in string.gmatch(s, '.') do n += W[ch] or 0.6 end return n end",
           (ROOT / "tools/ui_engine.luau").read_text(encoding="utf-8"), "MODULES = {}"]
    files = [p for p in files if not p.name.endswith(".client.luau")]
    names = [n for n in names if not n.endswith(".client.luau")]
    for p, n in zip(files, names):
        src = re.sub(r"(?m)^export type", "type", p.read_text(encoding="utf-8"))
        if p.name == "UIAssetIds.luau":
            src = src.replace("= {\n", "= {\n" + "".join(f'["{k}"] = "rbxassetid://{i}",' for k, i in NEW), 1)
        pre.append(f"MODULES[{json.dumps(n)}] = function(script) return function()\n{src}\nend end")  # script outside: some are at the limit of 200 locals
    pre.append("PLANT({" + ",".join(json.dumps(n) for n in names) + "})")
    pre.append(script)
    starts, at = [], 1  # each part's first line in the run, to name the real file in an error
    for part, n in zip(pre, [None] * (len(pre) - len(names) - 2) + names + [None, "script"]):
        starts.append((at, n))
        at += part.count("\n") + 1

    def real(m):
        a, n = max(s for s in starts if s[0] <= int(m[1]))
        return f"{n or 'tools/ui_engine.luau'}:{int(m[1]) - a + (n in (None, 'script'))}"

    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "run.luau"
        f.write_text("\n".join(pre), encoding="utf-8")
        q = subprocess.run([str(LUAU), str(f)], capture_output=True, text=True, encoding="utf-8", timeout=600)
    dumps, rest = {}, []
    for line in (q.stdout + q.stderr).splitlines():
        if line.startswith("DUMP "):
            name, tree = line[5:].split(" ", 1)
            dumps[name] = json.loads(tree)
        else:
            line = re.sub(r"\S*run\.luau:(\d+)", real, line)
            if line.strip() and line not in rest:
                rest.append(line)
    return dumps, rest


# ---------------------------------------------------------------------------------------------------- paint
def _files():
    """the id of each picture -> its file here"""
    at = {f.stem: f for d in ("assets/textures", "assets/ui") for f in sorted((ROOT / d).rglob("*.png"))}
    at |= {m["name"]: UI / m["file"] for m in json.loads((UI / "manifest.json").read_text(encoding="utf-8"))}
    rows = re.findall(r'"?(\w+)"?\]? = "rbxassetid://(\d+)"', (ROOT / "src/shared/UI/UIAssetIds.luau").read_text(encoding="utf-8"))
    return {i: at[name] for name, i in rows + NEW if name in at}


# pictures of the manifest that have no id yet, as if they had one
NEW = [(m["name"], str(10 ** 9 + k)) for k, m in enumerate(json.loads((UI / "manifest.json").read_text(encoding="utf-8")))
       if f'"{m["name"]}"' not in (ROOT / "src/shared/UI/UIAssetIds.luau").read_text(encoding="utf-8")]


class Painter:
    def __init__(s, size, views=None, more=None):
        s.w, s.h = size
        s.views = views or {}  # the name of a ViewportFrame -> a picture, or a function(node) -> picture
        s.files = {**_files(), **(more or {})}
        s.missing = set()
        s.c = np.zeros((s.h, s.w, 4), np.float32)  # premultiplied

    @functools.lru_cache(maxsize=600)
    def pic(s, i, r):
        f = s.files.get(i)
        if not f or not pathlib.Path(f).exists():
            s.missing.add(i)
            return None
        im = Image.open(f).convert("RGBA")
        x, y, w, h = r
        flipx, flipy = w < 0, h < 0
        if w or h:
            im = im.crop((round(min(x, x + w)), round(min(y, y + h)), round(max(x, x + w)), round(max(y, y + h))))
        if flipx:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if flipy:
            im = im.transpose(Image.FLIP_TOP_BOTTOM)
        a = np.asarray(im, np.float32) / 255
        return np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]])

    def spot(s, q, m=2):
        """the pixels that a turned box covers, and their places in its own axes from its middle"""
        c, si = math.cos(math.radians(q["a"])), math.sin(math.radians(q["a"]))
        hw, hh = abs(q["w"] * c) / 2 + abs(q["h"] * si) / 2 + m, abs(q["w"] * si) / 2 + abs(q["h"] * c) / 2 + m
        k = q["clip"]
        x0, y0 = max(0, math.floor(q["x"] - hw), math.floor(k[0])), max(0, math.floor(q["y"] - hh), math.floor(k[1]))
        x1, y1 = min(s.w, math.ceil(q["x"] + hw), math.ceil(k[2])), min(s.h, math.ceil(q["y"] + hh), math.ceil(k[3]))
        if x1 <= x0 or y1 <= y0:
            return None
        y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32) + .5
        dx, dy = x - q["x"], y - q["y"]
        return (slice(y0, y1), slice(x0, x1)), dx * c + dy * si, dy * c - dx * si

    def over(s, at, rgb, a):
        d = s.c[at]
        a = a[..., None]
        s.c[at] = d * (1 - a) + np.dstack([np.broadcast_to(rgb, a.shape[:2] + (3,)) * a, a])

    @staticmethod
    def sdf(u, v, w, h, r):
        qx, qy = np.abs(u) - w / 2 + r, np.abs(v) - h / 2 + r
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

    @staticmethod
    def ramp(g, u, v, w, h):
        """a UIGradient's colour and opacity at each place"""
        c, si = math.cos(math.radians(g["r"])), math.sin(math.radians(g["r"]))
        half = abs(w * c) / 2 + abs(h * si) / 2
        t = ((u - g["o"][0] * w) * c + (v - g["o"][1] * h) * si) / max(half, 1e-3) / 2 + .5
        k = g["c"]
        col = np.dstack([np.interp(t, [q[0] for q in k], [q[i] for q in k]) for i in (1, 2, 3)])
        return col, 1 - np.interp(t, [q[0] for q in g["a"]], [q[1] for q in g["a"]])

    def box(s, q, rgb, a, r, g, grow=0, hole=None):
        sp = s.spot({**q, "w": q["w"] + 2 * grow, "h": q["h"] + 2 * grow})
        if not sp:
            return
        at, u, v = sp
        d = s.sdf(u, v, q["w"], q["h"], r)
        m = np.clip(.5 - (d - grow), 0, 1)
        if hole is not None:
            m = m * np.clip(.5 + (d - hole), 0, 1)
        col = np.array(rgb, np.float32)
        if g:
            c, k = s.ramp(g, u, v, q["w"], q["h"])
            col, m = c * col, m * k
        s.over(at, col, m * a)

    def image(s, q, n, r):
        src = s.pic(re.search(r"\d+", n["img"])[0], tuple(n["ir"])) if "img" in n else n["src"]
        if src is None or q["w"] < .5 or q["h"] < .5:
            return
        st, w, h = n.get("st", "Stretch"), q["w"], q["h"]
        ih, iw = src.shape[:2]
        sp = s.spot(q)
        if not sp:
            return
        at, u, v = sp
        x, y = u + w / 2, v + h / 2
        if st == "Tile":
            tw, th = n["tile"]
            px, py, kx, ky = (x % tw) / tw * iw, (y % th) / th * ih, tw / iw, th / ih
        elif st in ("Fit", "Crop"):
            k = (min if st == "Fit" else max)(w / iw, h / ih)
            px, py, kx, ky = (x - w / 2) / k + iw / 2, (y - h / 2) / k + ih / 2, k, k
        elif st == "Slice":
            l, t, rr, b = n["sl"]
            z = n["ss"]
            px = np.where(x < l * z, x / z, np.where(x > w - (iw - rr) * z, iw - (w - x) / z, l + (x - l * z) / max(w - (l + iw - rr) * z, 1) * (rr - l)))
            py = np.where(y < t * z, y / z, np.where(y > h - (ih - b) * z, ih - (h - y) / z, t + (y - t * z) / max(h - (t + ih - b) * z, 1) * (b - t)))
            kx = ky = 1
        else:
            px, py, kx, ky = x / w * iw, y / h * ih, w / iw, h / ih
        k = min(kx, ky)
        if k < .75:  # as a mipmap: the picture made smaller first
            f = max(1, round(1 / k))
            key = (id(src), f)
            if key not in s.mips:
                pad = np.pad(src, ((0, -ih % f), (0, -iw % f), (0, 0)), mode="wrap" if st == "Tile" else "edge")
                s.mips[key] = (pad.reshape(pad.shape[0] // f, f, pad.shape[1] // f, f, 4).mean((1, 3)), src)
            src = s.mips[key][0]
            px, py = px / f, py / f
            ih, iw = ih / f, iw / f
        inside = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) + .5, 0, 1)
        fx, fy = px - .5, py - .5
        x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
        fx, fy = (fx - x0)[..., None], (fy - y0)[..., None]
        H, W = src.shape[:2]
        if st == "Tile":
            take = lambda yy, xx: src[yy % H, xx % W]
        else:
            take = lambda yy, xx: src[np.clip(yy, 0, H - 1), np.clip(xx, 0, W - 1)]
            if st == "Fit":
                inside = inside * np.clip(np.minimum(np.minimum(px, iw - px), np.minimum(py, ih - py)) + .5, 0, 1)
        t = (take(y0, x0) * (1 - fx) + take(y0, x0 + 1) * fx) * (1 - fy) + (take(y0 + 1, x0) * (1 - fx) + take(y0 + 1, x0 + 1) * fx) * fy
        a = inside * n.get("ia", 1)
        if r:
            a = a * np.clip(.5 - s.sdf(u, v, w, h, r), 0, 1)
        tint = np.array(n.get("ic", (1, 1, 1)), np.float32)
        if n.get("grad"):
            c, k = s.ramp(n["grad"], u, v, w, h)
            tint, a = tint * c, a * k
        t = t * a[..., None]
        s.c[at] = s.c[at] * (1 - t[..., 3:]) + np.dstack([t[..., :3] * tint, t[..., 3]])

    def words(s, q, n, strokes):
        name, text = n["font"], re.sub(r"<[^>]+>", "", n["text"])
        per = font(name, 100).getlength(text) / 100
        size = n["ts"] or min(q["h"] * .86, q["w"] / max(per, .1))
        rows = [text]
        if not n["ts"] and n.get("wrap") and per * q["h"] * .4 > q["w"]:
            cut = min((i for i, ch in enumerate(text) if ch == " "), key=lambda i: abs(i - len(text) / 2), default=0)
            rows = [text[:cut], text[cut + 1:]]
            size = min(q["h"] * .43, q["w"] / max(font(name, 100).getlength(r) / 100 for r in rows))
        t = max(k["t"] for k in strokes) if strokes else 0
        W, H = math.ceil(q["w"] + 2 * t + 8), math.ceil(max(q["h"], size * 1.3) + 2 * t + 8)
        f = font(name, max(6, round(size)))
        for width, col, a, g in [(k["t"], k["c"], k["a"], k.get("grad")) for k in strokes] + [(0, n["tc"], n["ta"], n.get("grad"))]:
            im = Image.new("L", (W, H))
            for i, r in enumerate(rows):
                x = {"Left": t + 4, "Right": W - t - 4}.get(n["xa"], W / 2)
                ImageDraw.Draw(im).text((x, H / 2 + (i - (len(rows) - 1) / 2) * size), r, 255, f, {"Left": "lm", "Right": "rm"}.get(n["xa"], "mm"), stroke_width=round(width))
            m = np.asarray(im, np.float32) / 255 * a
            s.image({**q, "w": W, "h": H}, {"src": np.dstack([np.broadcast_to(m[..., None], (H, W, 3)), m]), "ic": col, "grad": g}, 0)

    def node(s, n, up):
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        # the turn of everything above it: about each one's own middle
        mx, my = x + w / 2, y + h / 2
        for cx, cy, a in up["turns"]:
            c, si = math.cos(math.radians(a)), math.sin(math.radians(a))
            mx, my = cx + (mx - cx) * c - (my - cy) * si, cy + (mx - cx) * si + (my - cy) * c
        q = {"x": mx, "y": my, "w": w, "h": h, "a": up["a"] + n.get("rot", 0), "clip": up["clip"]}
        r = min(n["cr"][0] * min(w, h) + n["cr"][1], min(w, h) / 2) if "cr" in n else 0
        strokes = n.get("strokes", [])
        group = n["k"] == "CanvasGroup"
        if group:
            keep, s.c = s.c, np.zeros_like(s.c)
        if "shadow" in n:
            for i in range(6):
                s.box({**q, "y": q["y"] + h * .06}, n["shadow"][:3], n["shadow"][3] / 6, r, None, grow=i * h * .03)
        if "ba" in n and w > .3 and h > .3:
            s.box(q, n["bg"], n["ba"], r, n.get("grad"))
        if "img" in n:
            s.image(q, n, r)
        if n.get("view"):
            v = s.views.get(n["n"])
            v = v(n) if callable(v) else v
            if v is not None:
                a = np.asarray(v.convert("RGBA"), np.float32) / 255
                s.image(q, {"src": np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]]), "ia": n["ia"], "st": "Fit"}, 0)
        if "text" in n:
            s.words(q, n, [k for k in strokes if k["m"] != "Border"])
        for k in strokes:
            if k["m"] == "Border" or not n["k"].startswith("Text"):
                t = k["t"]
                o = {"Outer": (t, 0), "Center": (t / 2, -t / 2), "Inner": (0, -t)}[k["p"]]
                s.box(q, k["c"], k["a"], r, k.get("grad"), grow=o[0], hole=o[1])
        turns = ([(x + w / 2, y + h / 2, n["rot"])] if n.get("rot") else []) + up["turns"]
        clip = up["clip"]
        if n.get("clip") and not q["a"]:
            clip = (max(clip[0], x), max(clip[1], y), min(clip[2], x + w), min(clip[3], y + h))
        for k in n["kids"]:
            s.node(k, {"turns": turns, "a": q["a"], "clip": clip})
        if group:
            layer, s.c = s.c, keep
            sp = s.spot(q)
            if sp:
                at, u, v = sp
                a = np.clip(.5 - s.sdf(u, v, w, h, r), 0, 1) * n["ga"]
                if n.get("grad"):
                    a = a * s.ramp(n["grad"], u, v, w, h)[1]
                t = layer[at] * a[..., None]
                s.c[at] = s.c[at] * (1 - t[..., 3:]) + np.dstack([t[..., :3] * np.array(n["gc"], np.float32), t[..., 3]])

    mips = {}

    def paint(s, tree, ground=(60, 110, 90), under=None):
        s.c = np.zeros((s.h, s.w, 4), np.float32)
        s.c[..., :3], s.c[..., 3] = np.array(ground, np.float32) / 255, 1
        if under is not None:
            s.c[..., :3] = np.asarray(under.convert("RGB").resize((s.w, s.h)), np.float32) / 255
        for g in tree:
            s.node(g, {"turns": [], "a": 0, "clip": (0, 0, s.w, s.h)})
        return Image.fromarray((s.c[..., :3] * 255).clip(0, 255).astype(np.uint8))


STATE = """
LP:SetAttribute("DataLoaded", true) LP:SetAttribute("RandomItemsRestricted", false) LP:SetAttribute("BestZone", 1) LP:SetAttribute("WingTier", 3) LP:SetAttribute("PassesOwned", "")
"""

if __name__ == "__main__":
    o = dict(a.split("=", 1) for a in sys.argv[3:])
    size = tuple(map(int, o.get("size", "1920x1080").split("x")))
    dumps, rest = run(STATE + f"""
local SM = require(LP.PlayerScripts.UI.ScreenManager)
task.spawn(function()
	SM.Mount(PLAYERGUI)
	{o.get("setup", "")}
	local mod = require(LP.PlayerScripts.UI.{o.get("module", sys.argv[1] + "Screen")})
	local def = table.clone(mod.Window or {{}})
	def.Title, def.Build = "{o.get("title", sys.argv[1])}", mod.Build
	SM.Register("{sys.argv[1]}", def)
	SM.Open("{sys.argv[1]}", {o.get("args", "nil")})
end)
RUN({o.get("t", 2)})
local list = PLAYERGUI:FindFirstChildWhichIsA("ScrollingFrame", true)
if list and {o.get("scroll", 0)} > 0 then list.CanvasPosition = Vector2.new(0, {o.get("scroll", 0)}) RUN(1.5) end
DUMP("a")""", size, o.get("touch") == "1")
    print("\n".join(rest[:30]))
    p = Painter(size)
    p.paint(dumps["a"]).save(sys.argv[2])
    if p.missing:
        print("no picture on this PC for", sorted(p.missing))
