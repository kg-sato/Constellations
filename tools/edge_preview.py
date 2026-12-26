"""One picture of a rare world's moving edge (src/client/Pets/RevealWorlds/RareEdges.luau) without Studio: runs the real module under luau with
stand-in parts and paints what it lays out.
    python tools/edge_preview.py <World ...> [u=1] [t=3,3.6,4.2] [wide=1.778]      -> qa/reveal_edges/live_<World>.jpg, one picture per second in t"""
import pathlib, re, subprocess, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
LUAU = ROOT.parents[1] / "Vendor" / "luau" / "luau.exe"
SRC = ROOT / "src/client/Pets/RevealWorlds"
opts = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
U, WIDE = opts.get("u", "1"), float(opts.get("wide", 16 / 9))
TIMES = opts.get("t", "3,3.6,4.2").split(",")
H = 720
W = round(H * WIDE)
PRE = """
local CLOCK = 0
local os = { clock = function() return CLOCK end }
local pair = function(a, b) return { X = a, Y = b } end
local Vector2, UDim2, Color3 = { new = pair }, { fromScale = pair }, { new = function(r, g, b) return { R = r, G = g, B = b } end }
local Enum = {}
local LIST = {}
local Instance = { new = function() local o = { SetAttribute = function() end } table.insert(LIST, o) return o end }
"""
POST = """
local gui = { AbsoluteSize = pair(%d, %d), FindFirstChild = function(_, n) return { Name = n } end }
local rim = Edges.New(gui, "%s", "x", false, false)
for _, t in { %s } do
	CLOCK = t
	rim.Grow(%s, 0.05 * math.sin(t * 0.8))
	print("T")
	for _, o in LIST do
		if o.Image and o.Visible then
			local c = o.ImageColor3
			print(o.Parent.Parent.Name, o.ZIndex, o.ImageRectOffset.X, o.ImageRectOffset.Y, o.ImageRectSize.X, o.ImageRectSize.Y, o.Position.X, o.Position.Y, o.Size.X, o.Size.Y, o.Rotation, o.ImageTransparency, c.R, c.G, c.B)
		end
	end
end
"""
art = (SRC / "RareEdgeArt.luau").read_text(encoding="utf-8").replace("--!strict", "")
code = (SRC / "RareEdges.luau").read_text(encoding="utf-8").replace("--!nocheck", "")
code = re.sub(r"local Art = require\(.*", lambda _: "local Art = (function()\n" + art + "\nend)() :: any", code, count=1)
code = code[: code.rindex("return Edges")]
OUT = ROOT / "qa" / "reveal_edges"
for world in [a for a in sys.argv[1:] if "=" not in a]:
    f = OUT / "live.luau"
    f.write_text(PRE + code + POST % (W, H, world, ", ".join(TIMES), U), encoding="utf-8")
    r = subprocess.run([str(LUAU), str(f)], capture_output=True, text=True)
    if r.returncode or "T" not in r.stdout:
        sys.exit(r.stdout[-600:] + r.stderr[-600:])
    atlas = Image.open(ROOT / "assets/reveal_worlds" / f"Rim{world}.png").convert("RGBA")
    shots = []
    for part in r.stdout.split("T\n")[1:]:
        im = Image.new("RGBA", (W, H), (120, 120, 170, 255))
        bar = round(H * .09)
        for side in ("Top", "Bottom"):
            hold = Image.new("RGBA", (W, H // 2))
            rows = [l.split("\t") if "\t" in l else l.split() for l in part.splitlines() if l.startswith(side)]
            for q in sorted(([float(v) for v in l[1:]] for l in rows), key=lambda q: q[0]):
                _, ox, oy, sw, sh, px, py, w, h, turn, clear, cr, cg, cb = q
                p = atlas.crop((int(min(ox, ox + sw)), int(oy), int(max(ox, ox + sw)), int(oy + sh)))
                p = (p.transpose(Image.FLIP_LEFT_RIGHT) if sw < 0 else p).resize((max(1, round(w * W)), max(1, round(h * H / 2))), Image.LANCZOS)
                R, G, B, A = p.split()
                p = Image.merge("RGBA", (R.point(lambda v: v * cr), G.point(lambda v: v * cg), B.point(lambda v: v * cb), A.point(lambda v: v * (1 - clear))))
                p = p.rotate(-turn, expand=True, resample=Image.BICUBIC)
                layer = Image.new("RGBA", hold.size)
                layer.paste(p, (round(px * W - p.width / 2), round(py * H / 2 - p.height / 2)))
                hold = Image.alpha_composite(hold, layer)
            im.alpha_composite(hold, (0, bar if side == "Top" else H - bar - H // 2))
        im.paste((0, 0, 0, 255), (0, 0, W, bar))
        im.paste((0, 0, 0, 255), (0, H - bar, W, H))
        shots.append(im.convert("RGB"))
    S = Image.new("RGB", (W, H * len(shots)))
    for k, s in enumerate(shots):
        S.paste(s, (0, k * H))
    S.save(OUT / f"live_{world}.jpg", quality=88)
    print("ok", world, len(shots))
    f.unlink()
