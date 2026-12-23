"""Draws the figures of src/client/UI/Figures.luau without Studio, each on a plain tile, with tier_preview.py's helpers, and
checks them: every piece is in a sheet, at most 17 of them, every place is a number, and a screen uses the figure.
    python tools/art/figure_preview.py <out.png> [names, default all] [times=1.3,3] [px=300] [cols=6]"""
import math
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

import tier_preview as T

UI = T.ROOT / "src/client/UI"
src = (UI / "Figures.luau").read_text(encoding="utf-8")
T.art.update({m[0]: (m[1], *map(int, m[2].split(","))) for m in re.findall(r'(\w+) = \{ "(\w+)", ([\d, ]+) \}', src)})
T.art["heart"] = ("vfx_heart", 0, 0, 256, 256, 1, 1)
lua = T.Lua(T.block + "\n" + src[src.index("--[[figures]]"):src.index("--[[/figures]]")] + """
function FIGURE(name, t)
	local out = {}
	for _, s in ipairs(WORLDS[name].back) do
		for i = 0, (s.n or 1) - 1 do
			local a, b, c, d, e, f = s.move(t, i)
			local p = { s[1], a or s.x or 0, b or s.y or 0, c or s.r or 0, (d or 1) * (s.a or 1), s.w * (e or 1), f or 0, s.c and table.concat(s.c, ",") or "255,255,255", s.flip }
			for k = 1, 9 do p[k] = tostring(p[k]) end
			out[#out + 1] = table.concat(p, "|", 1, 9)
		end
	end
	return table.concat(out, "\\n")
end
function NAMES()
	local n = {}
	for k in pairs(WORLDS) do n[#n + 1] = k:match("^Fig(.+)") end
	table.sort(n)
	return table.concat(n, ",")
end""")
WIDE = {"Tune", "Waves", "Gust", "Tracks", "Sizes", "Fireworks", "Reel", "Shake", "Phases", "Steer", "Plait", "Blink", "Sparks"}  # they lie along a row: its height is their unit


def pieces(name, t):
    return [r.split("|") for r in lua.run(f'return FIGURE("Fig{name}", {t})').split("\n")]


def tile(name, t, px):
    w, h, u = (px, round(px / 9.6), px / 9.6) if name in WIDE else (px, px, px * .4)
    k = np.linspace(0, 1, h)[:, None, None]
    im = Image.fromarray(np.repeat(np.array((92, 128, 226)) * (1 - k) + np.array((66, 34, 150)) * k, w, 1).astype(np.uint8), "RGB").convert("RGBA")
    for n, x, y, turn, alpha, size, frame, col, flip in pieces(name, t):
        sheet, x0, y0, aw, ah, across, _ = T.art[n]
        f, W = int(float(frame)), float(size) * u
        box = (x0 + f % across * aw, y0 + f // across * ah, x0 + f % across * aw + aw, y0 + f // across * ah + ah)
        T.stamp(im, T.picture(box, sheet, tuple(int(v) for v in col.split(",")), W / aw, flip == "true"), w / 2 + float(x) * u, h / 2 + float(y) * u, W, W * ah / aw, float(turn), float(alpha))
    ImageDraw.Draw(im).text((6, h - 14), name, "white")
    return im


def main():
    o = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
    names = [a for a in sys.argv[2:] if "=" not in a] or lua.run("return NAMES()").split(",")
    used = "".join(p.read_text(encoding="utf-8") for p in UI.glob("*.luau") if p.name != "Figures.luau") + src[src.index("--[[/figures]]"):]
    for n in names:
        for t in [k * .37 for k in range(60)]:
            q = pieces(n, t)
            assert len(q) <= 17 and all(math.isfinite(float(v)) for r in q for v in r[1:7]) and all(r[0] in T.art for r in q), (n, t, len(q))
        assert f'"{n}"' in used, f"{n}: no screen uses it"
    print("PASS", len(names), "figures")
    px, cols, times = int(o.get("px", 300)), int(o.get("cols", 6)), [float(v) for v in o.get("times", "1.3").split(",")]
    ims = [tile(n, t, px) for n in names for t in times]
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    out = Image.new("RGB", (cols * (px + 8), sum(max(i.height for i in r) + 8 for r in rows)), (30, 34, 44))
    y = 0
    for r in rows:
        for i, im in enumerate(r):
            out.paste(im.convert("RGB"), (i * (px + 8), y))
        y += max(i.height for i in r) + 8
    out.save(sys.argv[1])


if __name__ == "__main__":
    main()
