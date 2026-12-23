"""Draws the worlds of src/client/UI/WindowScene.luau (windows and wing cards) without Studio, with the same helpers as
tier_preview.py: for judging shapes, places and motion while Studio is busy; the game is still what counts.
    python tools/art/scene_preview.py <out.png|out.mp4> <world>[:WxH] ... [times=3,7] [secs=6] [fps=15] [cols=2] [over=capture.png:x,y,w,h]
A world is Pets, Index, Wings, Workshop, AutoDelete, Solar, Storm, Eclipse, Luck (no sky of its own), Section1 .. Section12 or a notice's ToastSky,
ToastGreen, ToastGold, ToastRed (give those a size, such as 560x44). over= lays a real capture's window on the scene:
its own panel, a plain violet gradient, is taken out (one world, one still)."""
import math
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

import tier_preview as T

SIZE = {"Solar": (621, 153), "Storm": (621, 153), "Eclipse": (621, 153), "Luck": (621, 153), "Pets": (1037, 815), "Index": (1382, 923), "Wings": (1536, 670), "Workshop": (1229, 772), "AutoDelete": (1459, 713)}
block = (T.ROOT / "src/client/UI/WindowScene.luau").read_text(encoding="utf-8")
block = block[block.index("--[[scenes]]"):block.index("--[[/scenes]]")]
DUMP = """
function DUMP2(name, t)
	local out, w = {}, WORLDS[name]
	local function add(...)
		local p = { ... }
		for i = 1, select("#", ...) do p[i] = p[i] == nil and "" or tostring(p[i]) end
		out[#out + 1] = table.concat(p, "|", 1, select("#", ...))
	end
	local x, y, k = 0, 0, 1
	if w.cam then x, y, k = w.cam(t) end
	add("cam", x, y, k)
	for _, s in ipairs(w.back) do
		for i = 0, (type(s.n) == "table" and s.n[3] or s.n or 1) - 1 do
			local a, b, c, d, e, f
			if s.move then a, b, c, d, e, f = s.move(t, i) end
			add(s.cover and "cover" or s.pan and "pan" or s.tile and "tile" or "sprite", s.cover or s.pan or s.tile or s[1], a, b, c, d, e, f, s.w or s.p, s.x, s.y, s.r, s.a, s.c and table.concat(s.c, ","), s.on, s.at, s.spin, s.flip, s.pv and s.pv[1], s.pv and s.pv[2])
		end
	end
	return table.concat(out, "\\n")
end
"""
rows = re.findall(r'(\w+) = \{ "(\w+)", ([-\d., ]+) \}', (T.ROOT / "src/client/UI/SceneArt.luau").read_text(encoding="utf-8"))
T.art.update({m[0]: (m[1], *map(int, m[2].split(",")[:6])) for m in rows})
PLACES = "local PLACE = {" + "".join(f"{m[0]} = {{{','.join(q[6:])},{float(q[8]) * float(q[3]) / float(q[2])}}}," for m in rows if len(q := m[2].split(",")) > 8) + "}\n"
lua = T.Lua(T.block + "\n" + PLACES + block + "\n_G.WORLDS = WORLDS\n" + DUMP)
T.art["clover"] = ("icon_luck", 0, 0, 256, 256, 1, 1)


def scene(world, t, w, h, corner):
    world += "Tall" if world.startswith("Section") and w < h else ""
    rows = [r.split("|") for r in lua.run(f'return DUMP2("{world}", {t})').split("\n")]
    cx, cy, ck = [float(v) for v in rows[0][1:]]
    im = Image.new("RGBA", (w, h))
    U = 3.2 * h if world.startswith("Toast") else max(h, .8 * w) if w > h else w
    paint = None

    def put(pic, x, y, pw, ph, turn, alpha):
        T.stamp(im, pic, w * (.5 + cx) + (x - w / 2) * ck, h * (.5 + cy) + (y - h / 2) * ck, pw * ck, ph * ck, turn, alpha)
    for kind, name, a, b, c, d, e, f, sw, sx, sy, sr, sa, sc, on, at, spin, flip, px, py in rows[1:]:
        tex, x, y, aw, ah, across, high = T.art[name]
        col = tuple(int(float(v)) for v in sc.split(",")) if sc else (255, 255, 255)
        if kind == "pan":
            rh = min(ah - 2, (aw - 2) * h / w)
            rw = rh * w / h
            x0, y0 = x + 1 + T.num(a) * (aw - 2 - rw), y + 1 + T.num(b, .5) * (ah - 2 - rh)
            im.alpha_composite(T.sheet(tex).resize((w, h), Image.BILINEAR, (x0, y0, x0 + rw, y0 + rh)))
            continue
        if kind == "tile":
            p = float(sw) * U
            one = T.picture((x, y, x + aw, y + ah), tex, col, p / aw, False)
            for i in range(-1, int(w / p) + 2):
                for j in range(-1, int(h / p) + 2):
                    put(one, (i + T.num(a) % 1 + .5) * p, (j + T.num(b) % 1 + .5) * p, p, p, 0, T.num(sa, 1))
            continue
        fr, turn, ratio = int(T.num(f)), T.num(c) + T.num(sr), ah / aw
        box = (x + fr % across * aw, y + fr // across * ah, x + fr % across * aw + aw, y + fr // across * ah + ah)
        u, ox, oy = U, w / 2, h / 2
        if kind == "cover":
            W = math.hypot(w, h) / min(1, ratio) if spin else max(w, h / ratio) * 1.02
            oy = h / 2 + (.5 - T.num(at, .5)) * (W * ratio - h)
            paint, u = (W, w / 2 - W / 2, oy - W * ratio / 2), 1
        else:
            if on:
                u, ox, oy = paint
            W = float(sw) * u
        W *= T.num(e, 1)
        q, px, py = math.radians(turn), T.num(px), T.num(py)
        mx, my = T.num(a, T.num(sx)) + px * math.cos(q) - py * math.sin(q), T.num(b, T.num(sy)) + px * math.sin(q) + py * math.cos(q)
        put(T.picture(box, tex, col, W / aw, flip == "true"), ox + mx * u, oy + my * u, W, W * ratio, turn, T.num(d, 1) * T.num(sa, 1))
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), corner * min(w, h) * 2, fill=255)
    out = Image.new("RGBA", (w, h))
    out.paste(im, (0, 0), mask.resize((w, h), Image.LANCZOS))
    return out


def lay(im, spec):
    """the capture's window over the scene, without its violet panel: that is one colour a row, darker at the foot"""
    path, box = spec.rsplit(":", 1)
    x, y, w, h = map(int, box.split(","))
    cap = np.asarray(Image.open(path).convert("RGB").crop((x, y, x + w, y + h)).resize(im.size, Image.LANCZOS), np.float32)
    row = np.median(cap[:, int(cap.shape[1] * .3):], axis=1)
    violet = (row[:, 2] > row[:, 1] + 60) & (row[:, 0] > row[:, 1] + 20)
    ys = np.arange(len(row))
    row = np.stack([np.interp(ys, ys[violet], row[violet, i]) for i in range(3)], -1)
    far = np.abs(cap - row[:, None]).max(-1)
    a = np.clip((far - 8) / 22, 0, 1)
    top = Image.fromarray(np.dstack([cap, a * 255]).astype(np.uint8), "RGBA")
    im.alpha_composite(top)
    return im


def main():
    out, worlds, o = sys.argv[1], [], {}
    for a in sys.argv[2:]:
        if "=" in a:
            k, v = a.split("=", 1)
            o[k] = v
        else:
            name, _, size = a.partition(":")
            wing = name.startswith(("Section", "Toast"))
            w, h = map(int, size.split("x")) if size else (466, 619) if wing else SIZE[name]
            worlds.append((name if wing else "Window" + name, w, h, .07 if wing else .04))
    cols = int(o.get("cols", min(len(worlds), 6 if worlds[0][0].startswith("Section") else 2)))
    k = float(o.get("scale", 1))
    worlds = [(n, round(w * k), round(h * k), c) for n, w, h, c in worlds]

    def sheet(t):
        cw, ch, gap = max(w[1] for w in worlds), max(w[2] for w in worlds), 14
        S = Image.new("RGBA", (cols * (cw + gap) + gap, math.ceil(len(worlds) / cols) * (ch + gap) + gap), (24, 26, 40, 255))
        for i, (n, w, h, c) in enumerate(worlds):
            im = scene(n, t, w, h, c)
            if "over" in o:
                im = lay(im, o["over"])
            S.alpha_composite(im, (gap + i % cols * (cw + gap), gap + i // cols * (ch + gap)))
        return S.convert("RGB")
    if out.endswith(".mp4"):
        fps, pipe = int(o.get("fps", 15)), None
        for i in range(int(float(o.get("secs", 6)) * fps)):
            f = sheet(float(o.get("t", 3)) + i / fps)
            f = f.crop((0, 0, f.width // 2 * 2, f.height // 2 * 2))
            pipe = pipe or subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{f.width}x{f.height}", "-r", str(fps), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "20", out], stdin=subprocess.PIPE)
            pipe.stdin.write(f.tobytes())
        pipe.stdin.close()
        pipe.wait()
    else:
        ims = [sheet(float(t)) for t in o.get("times", "3").split(",")]
        S = Image.new("RGB", (ims[0].width, sum(i.height for i in ims)))
        for i, im in enumerate(ims):
            S.paste(im, (0, i * im.height))
        S.save(out, quality=92)
    print("wrote", out)


if __name__ == "__main__":
    main()
