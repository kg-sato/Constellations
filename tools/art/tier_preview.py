"""Draws the pet-tier worlds of src/client/UI/TierScene.luau without Studio: it runs the marked data block of that file in
the LuaJIT library that OBS Studio installs, and composes the packed textures the way the game does. For judging shapes,
timing and light while Studio is busy; the game is still what counts.
    python tools/art/tier_preview.py <out.png|out.mp4> [t=2.5] [px=260] [level=2] [aspect=1] [grey=1] [pets=<folder>]
                                     [tiers=Rare,Epic] [times=0,1,2] [secs=6 fps=20] [pet=1.02, about 2.1 as large as in the game]
                                     [focus=0.5,0.45] [scale=1] (as TierScene.Mount's Focus and Scale)
times: one row for each second given; an .mp4 shows the tiers side by side for secs seconds."""
import ctypes
import math
import pathlib
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
DLL = "C:/Program Files/obs-studio/bin/64bit/lua51.dll"
TIERS = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret", "Ascended", "Primordial",
         "Festive", "Enchanted", "Fabled", "Majestic", "Timeless", "Angelic"]
SHOWN = ["SkyChick", "WindBunny", "CloudPuppy", "GalaxyShark", "CosmicLion", "StormDragon", "PolarisBear", "ZeusEagle", "AriesRam", "EpochMammoth", "NebulaDragon", "SpectrumGlider", "VoidKitsune", "RelicPlesio", "SunScarab",
         "SnowOwlKnight", "KrampusRam", "FrozenHydra", "BlizzardTitan", "AuroraWyrm", "AngelCapybara"]
DUMP = """
function DUMP(name, t, level, tall)
	local out, w = {}, WORLDS[name]
	local function add(...)
		local p = { ... }
		for i = 1, select("#", ...) do p[i] = p[i] == nil and "" or tostring(p[i]) end
		out[#out + 1] = table.concat(p, "|", 1, select("#", ...))
	end
	add("sky", w.sky, w.lit[1], w.lit[2], w.lit[3], w.lit[4], w.still)
	for _, side in ipairs({ "back", "front" }) do
		for _, s in ipairs(w[side]) do
			local n = type(s.n) == "table" and s.n[level] or s.n or 1
			if level >= (s.lv or 1) and (tall or not s.foot) then
				for i = 0, n - 1 do
					local kind = s.strip and "strip" or s.sand and "sand" or s.tile and "tile" or s.fill and "fill" or s.cover and "cover" or "sprite"
					local a, b, c, d, e, f
					if s.move then a, b, c, d, e, f = s.move(t, i) end
					add(kind, side, s.strip or s.sand or s.tile or s.cover or s[1] or table.concat(s.fill, ","), a, b, c, d, e, f, s.w, s.x, s.y, s.r, s.a, s.fill and table.concat(s.mid or s.to, ",") .. ";" .. table.concat(s.to, ",") or s.c and table.concat(s.c, ","), s.tint, s.of, s.flip, s.pv and s.pv[1], s.pv and s.pv[2], s.p, s.edge, s.h, s.bob)
				end
			end
		end
	end
	return table.concat(out, "\\n")
end
"""


class Lua:
    def __init__(self, code):
        L = self.L = ctypes.CDLL(DLL)
        L.luaL_newstate.restype = ctypes.c_void_p
        L.lua_tolstring.restype = ctypes.c_char_p
        L.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
        for f, a in (("luaL_openlibs", []), ("luaL_loadstring", [ctypes.c_char_p]), ("lua_pcall", [ctypes.c_int] * 3), ("lua_settop", [ctypes.c_int])):
            getattr(L, f).argtypes = [ctypes.c_void_p] + a
        self.s = L.luaL_newstate()
        L.luaL_openlibs(self.s)
        self.run(code)

    def run(self, code):
        L, s = self.L, self.s
        if L.luaL_loadstring(s, code.encode()) or L.lua_pcall(s, 0, 1, 0):
            raise SystemExit("Lua: " + L.lua_tolstring(s, -1, None).decode())
        r = L.lua_tolstring(s, -1, None)
        L.lua_settop(s, 0)
        return r.decode() if r else None


src = (ROOT / "src/client/UI/TierScene.luau").read_text(encoding="utf-8")
block = src[src.index("--[[worlds]]"):src.index("--[[/worlds]]")]
lua = Lua(block + "\n_G.WORLDS = WORLDS\n" + DUMP)
art = {m[0]: (m[1], *map(int, m[2].split(","))) for m in re.findall(r'(\w+) = \{ "(\w+)", ([\d, ]+) \}', (ROOT / "src/client/UI/TierArt.luau").read_text(encoding="utf-8")
       + re.sub(r"(, 1, 1), [\d., ]+ \}", r"\1 }", (ROOT / "src/client/UI/SceneArt.luau").read_text(encoding="utf-8")) + 'haloring = { "vfx_ring_hd", 0, 0, 512, 512, 1, 1 }')}  # (the windows' pieces too)
pets = (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")
sheets, mips = {}, {}


def colours(species):
    m = re.search(rf'Id = "{species}".*?Primary = c\(([\d, ]+)\), Secondary = c\(([\d, ]+)\), Accent = c\(([\d, ]+)\)', pets)
    return dict(zip(("Primary", "Secondary", "Accent"), ([int(v) for v in g.split(",")] for g in m.groups()))) if m else {}


def sheet(name):
    if name not in sheets:
        p = ROOT / f"assets/textures/vfx/{name}.png"
        sheets[name] = Image.open(p if p.exists() else ROOT / f"assets/ui/{name}.png").convert("RGBA")
    return sheets[name]


def picture(box, tex, col, scale, flip):
    """a cut of a texture, multiplied by a colour, halved until it is at most twice the size it is drawn at"""
    half = 0
    while scale * 2 ** (half + 1) <= 1 and half < 5:
        half += 1
    key = (tex, box, col, half, flip)
    if key not in mips:
        im = sheet(tex).crop(box)
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        a = np.asarray(im, np.float32) / 255
        a[..., :3] *= a[..., 3:]
        for _ in range(half):
            h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
            a = (a[:h:2, :w:2] + a[1:h:2, :w:2] + a[:h:2, 1:w:2] + a[1:h:2, 1:w:2]) / 4
        a[..., :3] = a[..., :3] / np.maximum(a[..., 3:], 1e-4) * (np.array(col, np.float32) / 255)
        mips[key] = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    return mips[key]


def stamp(dst, im, cx, cy, w, h, turn, alpha):
    if w < 1 or h < 1 or alpha <= .004:
        return
    q = math.radians(turn)
    c, s = math.cos(q), math.sin(q)
    bw, bh = abs(w * c) + abs(h * s), abs(w * s) + abs(h * c)
    x0, y0, x1, y1 = max(0, math.floor(cx - bw / 2)), max(0, math.floor(cy - bh / 2)), min(dst.width, math.ceil(cx + bw / 2)), min(dst.height, math.ceil(cy + bh / 2))
    if x1 <= x0 or y1 <= y0:
        return
    sx, sy = im.width / w, im.height / h
    a, b, d, e = c * sx, s * sx, -s * sy, c * sy
    ox, oy = x0 + .5 - cx, y0 + .5 - cy
    part = im.transform((x1 - x0, y1 - y0), Image.AFFINE, (a, b, a * (ox - .5) + b * (oy - .5) + im.width / 2 + (a + b) * 0, d, e, d * (ox - .5) + e * (oy - .5) + im.height / 2), Image.BILINEAR)
    if alpha < .996:
        part.putalpha(part.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(part, (x0, y0))


def num(v, d=0.0):
    return float(v) if v != "" else d


def tile(tier, t, w, h, level, species=None, petdir=None, focus=(.5, .45), money=True, big=1.02, scale=1):
    """one frame of a world: the back layers, the pet, the front layers"""
    U, fx, fy = (max(h, w * .8) if w > h else w) * scale, focus[0] * w, focus[1] * h
    rows = [r.split("|") for r in lua.run(f'return DUMP("{tier}", {t}, {level}, {str(h * (1 - focus[1]) > .75 * U).lower()})').split("\n")]
    cols = colours(species) if species and TIERS.index(tier) >= 4 else {}
    im = Image.new("RGBA", (w, h))
    sky = rows[0]

    def tint(c, share, of):
        c = [float(v) for v in c.split(",")] if c else [255, 255, 255]
        p = cols.get(of or "Primary")
        if share == "" or not p:
            return tuple(round(v) for v in c)
        m, k = max(p) or 1, float(share)
        p = [v * 255 / m for v in p]
        return tuple(round(a + (b - a) * k) for a, b in zip(c, p))
    tex, x, y, aw, ah, fw, fh = art[sky[1]]
    stamp(im, picture((x, y, x + aw, y + ah), tex, (255, 255, 255), w / aw, False), w / 2, h / 2, max(w, h) + 2, max(w, h) + 2, 0, 1)
    done = False

    def middle():
        g = art["glow"]
        stamp(im, picture((g[1], g[2], g[1] + g[3], g[2] + g[4]), g[0], tint(",".join(sky[2:5]), .5, "Accent"), 1, False), fx, fy + .05 * U, 1.25 * U, 1.25 * U, 0, float(sky[5]))
        if petdir and species:
            p = Image.open(pathlib.Path(petdir) / f"{species}.png").convert("RGBA")
            s = round(U * big)
            p = p.resize((s, s), Image.LANCZOS)
            ink = Image.new("RGBA", p.size, (0, 0, 0, 0))
            k = max(3, int(U * .022)) | 1
            ink.putalpha(p.getchannel("A").filter(ImageFilter.MaxFilter(k)))
            for q in (ink, p):
                im.alpha_composite(q.crop((max(0, -round(fx - s / 2)), max(0, -round(fy - s / 2 + .04 * U)), min(s, w - round(fx - s / 2)), min(s, h - round(fy - s / 2 + .04 * U)))), (max(0, round(fx - s / 2)), max(0, round(fy - s / 2 + .04 * U))))
    for r in rows[1:]:
        kind, side, name, a, b, c, d, e, f, sw, sx, sy, sr, sa, sc, st, of, flip, pvx, pvy, p, edge, sh, bob = r
        if side == "front" and not done:
            done = True
            middle()
        if kind == "fill":  # the ground of a tall card
            top = round(fy + float(sy) * U)
            if top < h * .98:
                c3 = np.array([[float(v) for v in c.split(",")] for c in (name, *sc.split(";"))])
                q = np.linspace(0, 1, h - top)
                g = np.repeat(np.stack([np.interp(q, (0, .3 if sc.split(";")[0] != sc.split(";")[1] else .999, 1), c3[:, i]) for i in range(3)], -1)[:, None], w, 1).astype(np.uint8)
                soft = Image.fromarray((np.clip(q / .14, 0, 1)[:, None] * 255).repeat(w, 1).astype(np.uint8))
                im.paste(Image.fromarray(g), (0, top), soft)
            continue
        tex, x, y, aw, ah, fw, fh = art[name]
        col, alpha = tint(sc, st, of), num(sa, 1)
        if kind in ("sprite", "cover"):
            fr = int(num(f))
            box = (x + fr % fw * aw, y + fr // fw * ah, x + fr % fw * aw + aw, y + fr // fw * ah + ah)
            W, turn = float(sw) if kind == "sprite" else max(w / U, h / U * aw / ah) * 1.02, num(c) + num(sr)
            ox, oy = (fx, fy) if kind == "sprite" else (w / 2, h / 2)
            X, Y = num(a, num(sx)), num(b, num(sy))
            if pvx != "":
                q = math.radians(turn)
                X, Y = X + float(pvx) * math.cos(q) - float(pvy) * math.sin(q), Y + float(pvx) * math.sin(q) + float(pvy) * math.cos(q)
            k = num(e, 1)
            stamp(im, picture(box, tex, col, W * k * U / aw, flip == "true"), ox + X * U, oy + Y * U, W * k * U, W * k * U * ah / aw, turn, num(d, 1) * alpha)
        elif kind == "strip":  # one repeat at most is shown, slid through the picture
            per = max(float(p), w / U)
            pxu = 512 / per
            top, dip = fy + float(sy) * U, num(bob)
            full = float(sh) if sh != "" else ah / pxu - 2 * dip
            pyu = ah / float(sh) if sh != "" else pxu
            hh = min(h - top, full * U)
            u, y0 = (num(a) % 1) * 512, y + (dip + num(b)) * pyu
            box = tuple(round(v) for v in (x + u, y0, x + u + w / U * pxu, y0 + hh / U * pyu))
            stamp(im, picture(box, tex, col, U / pxu, False), w / 2, top + hh / 2, w, hh, 0, alpha)
        elif kind == "sand":
            per = max(float(p), h / U)
            u = (num(a) % 1) * 512
            box = tuple(round(v) for v in (x, y + u, x + aw, y + u + h / U * 512 / per))
            W = float(sw) * U
            stamp(im, picture(box, tex, col, W / aw, False), W * .5 if edge == "-1" else w - W * .5, h / 2, W, h, 0, alpha)
        else:
            P = float(p) * U
            for i in range(-1, math.ceil(w / P) + 1):
                for j in range(-1, math.ceil(h / P) + 1):
                    stamp(im, picture((x, y, x + aw, y + ah), tex, col, P / aw, False), (i + .5 + num(a) % 1) * P, (j + .5 + num(b) % 1) * P, P + .6, P + .6, 0, alpha)
    if not done:
        middle()
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), min(w, h) * .24, fill=255)
    out = Image.new("RGBA", (w, h))
    out.paste(im, (0, 0), mask.resize((w, h), Image.LANCZOS))
    if money:
        d, s = ImageDraw.Draw(out), round(U * .19)
        d.text((w / 2, h * .86), "$1.3M/s", (92, 255, 60), ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", s), "mm", stroke_width=max(2, s // 8), stroke_fill=(8, 34, 26))
    return out


def main():
    out, o = sys.argv[1], dict(a.split("=", 1) for a in sys.argv[2:])
    px, level, asp = int(o.get("px", 260)), int(o.get("level", 2)), float(o.get("aspect", 1))
    tiers = o["tiers"].split(",") if "tiers" in o else TIERS
    w, h = (px, round(px / asp))
    focus = tuple(float(v) for v in o["focus"].split(",")) if "focus" in o else (.5, .45) if asp >= .9 else (.5, .31)
    gap, cols = max(6, px // 22), int(o.get("cols", 7 if len(tiers) > 7 else len(tiers)))

    def sheet_at(t):
        rows = math.ceil(len(tiers) / cols)
        S = Image.new("RGBA", (cols * (w + gap) + gap, rows * (h + gap) + gap), (58, 36, 104, 255))
        for i, tier in enumerate(tiers):
            sp = SHOWN[TIERS.index(tier)]
            S.alpha_composite(tile(tier, t + i * .37, w, h, level, sp, o.get("pets"), focus, .9 <= asp < 2, float(o.get("pet", 1.02)), float(o.get("scale", 1))), (gap + i % cols * (w + gap), gap + i // cols * (h + gap)))
        return S.convert("L" if o.get("grey") else "RGB").convert("RGB")
    if out.endswith(".mp4"):
        fps, n = int(o.get("fps", 20)), int(float(o.get("secs", 6)) * int(o.get("fps", 20)))
        pipe = None
        for i in range(n):
            f = sheet_at(i / fps)
            f = f.crop((0, 0, f.width // 2 * 2, f.height // 2 * 2))
            if not pipe:
                pipe = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{f.width}x{f.height}", "-r", str(fps), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", out], stdin=subprocess.PIPE)
            pipe.stdin.write(f.tobytes())
        pipe.stdin.close()
        pipe.wait()
    else:
        ims = [sheet_at(float(t)) for t in o.get("times", o.get("t", "2.5")).split(",")]
        S = Image.new("RGB", (ims[0].width, sum(i.height for i in ims)))
        for i, im in enumerate(ims):
            S.paste(im, (0, i * im.height))
        S.save(out, quality=92)
    print("wrote", out)


if __name__ == "__main__":
    main()
