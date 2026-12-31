"""The Sky Tree's real layout (src/client/UI/SkyTreeLayout.luau) read through the Luau command line, for the scripts that carve its wood
(tree_wood.py) and paint its window (tools/tree_preview.py). read("wide" | "tall") -> the module's table, a Vector2 as [x, y]."""
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
LUAU = ROOT.parents[1] / "Vendor" / "luau" / "luau.exe"
PRE = """
local M = {}
local function new(x, y) return setmetatable({ X = x, Y = y }, M) end
M.__index = function(a, k)
	if k == "Magnitude" then return math.sqrt(a.X * a.X + a.Y * a.Y) end
	if k == "Unit" then local m = math.max(math.sqrt(a.X * a.X + a.Y * a.Y), 1e-9) return new(a.X / m, a.Y / m) end
end
M.__add = function(a, b) return new(a.X + b.X, a.Y + b.Y) end
M.__sub = function(a, b) return new(a.X - b.X, a.Y - b.Y) end
M.__mul = function(a, b) if type(a) == "number" then a, b = b, a end return new(a.X * b, a.Y * b) end
M.__unm = function(a) return new(-a.X, -a.Y) end
local Vector2 = { new = new }
local Layout = (function()
"""
POST = """
end)()
local function put(v)
	if type(v) == "table" then
		if getmetatable(v) == M then return string.format("[%.5f,%.5f]", v.X, v.Y) end
		local out = {}
		if #v > 0 or next(v) == nil then
			for i, x in ipairs(v) do out[i] = put(x) end
			return "[" .. table.concat(out, ",") .. "]"
		end
		for k, x in pairs(v) do table.insert(out, '"' .. tostring(k) .. '":' .. put(x)) end
		return "{" .. table.concat(out, ",") .. "}"
	elseif type(v) == "string" then return '"' .. v .. '"' end
	return tostring(v)
end
local function ladder(n) return { Costs = table.create(n, 1) } end
local L = Layout.Layout({ { Key = "Space", Label = "Bigger Pen", Ladder = ladder(1) }, { Key = "Income", Label = "Pet Money", Ladder = ladder(15) },
	{ Key = "Training", Label = "Faster Training", Ladder = ladder(15) }, { Key = "Luck", Label = "More Luck", Ladder = ladder(13) }, { Key = "Bag", Label = "Bigger Bag", Ladder = ladder(5) } }, SHAPE)
L.U = Layout.U
L.Crown = {}
for key in L.Nodes do
	L.Crown[key] = Layout.Crown(L, key)
end
print(put(L))
"""


def read(shape):
    code = (ROOT / "src/client/UI/SkyTreeLayout.luau").read_text(encoding="utf-8").replace("--!nocheck", "")
    f = ROOT / "qa" / "tree_1226" / ("layout_%s.luau" % shape)
    f.parent.mkdir(exist_ok=True)
    f.write_text(PRE + code + POST.replace("SHAPE", '"%s"' % shape), encoding="utf-8")
    r = subprocess.run([str(LUAU), str(f)], capture_output=True, text=True)
    f.unlink()
    if r.returncode or not r.stdout.startswith("{"):
        raise SystemExit((r.stdout + r.stderr)[-900:])
    return json.loads(r.stdout)
