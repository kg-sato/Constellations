"""Runs a Luau snippet of tools/gates (econ_sim.luau) on this PC without Studio: src/shared and its Config are put into one file with
small stand-ins for what they use of Roblox, and ../../Vendor/luau/luau.exe plays it. Used by tools/pace.py.
    econ_local.run(source) -> what the snippet returns, as text        econ_local.many([source, ...]) -> a list, six at a time"""
import concurrent.futures as cf, functools, pathlib, re, subprocess, tempfile, os  # noqa: E401

ROOT = pathlib.Path(__file__).resolve().parents[1]
LUAU = ROOT.parents[1] / "Vendor" / "luau" / "luau.exe"
SHARED = ("LuckMath", "SpawnPlan", "CorridorMath", "FrostTrade")
SHIM = r"""
local function values(names)
	local mt = {}
	mt.__index = mt
	for op, f in { __add = function(a, b) return a + b end, __sub = function(a, b) return a - b end } do
		mt[op] = function(a, b)
			local r = setmetatable({}, mt)
			for _, k in names do r[k] = f(a[k], b[k]) end
			return r
		end
	end
	local function scaled(a, b)
		local v, k = a, b
		if type(a) == "number" then v, k = b, a end
		local r = setmetatable({}, mt)
		for _, n in names do r[n] = v[n] * (if type(k) == "number" then k else k[n]) end
		return r
	end
	mt.__mul = scaled
	mt.__div = function(a, b) return scaled(a, 1 / b) end
	mt.__unm = function(a) return scaled(a, -1) end
	return mt
end
local V3 = values({ "X", "Y", "Z" })
function V3.__index(v, k)
	if k == "Magnitude" then return math.sqrt(v.X ^ 2 + v.Y ^ 2 + v.Z ^ 2) elseif k == "Unit" then return v / v.Magnitude end
	return rawget(V3, k)
end
function V3.Dot(a, b) return a.X * b.X + a.Y * b.Y + a.Z * b.Z end
function V3.Cross(a, b) return setmetatable({ X = a.Y * b.Z - a.Z * b.Y, Y = a.Z * b.X - a.X * b.Z, Z = a.X * b.Y - a.Y * b.X }, V3) end
local Vector3 = { new = function(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, V3) end }
Vector3.zero, Vector3.one = Vector3.new(), Vector3.new(1, 1, 1)
local TURN = {}
TURN.__index = TURN
function TURN.__mul(a, v) -- a turn about X, all that CorridorMath asks for
	return Vector3.new(v.X, v.Y * math.cos(a.A) - v.Z * math.sin(a.A), v.Y * math.sin(a.A) + v.Z * math.cos(a.A))
end
local CFrame = { Angles = function(a) return setmetatable({ A = a }, TURN) end, new = function() return setmetatable({ A = 0 }, TURN) end, lookAt = function() return setmetatable({ A = 0 }, TURN) end }
local Color3 = { fromRGB = function(r, g, b) return { R = r / 255, G = g / 255, B = b / 255 } end, new = function(r, g, b) return { R = r, G = g, B = b } end, fromHex = function() return {} end }
local Vector2 = { new = function(x, y) return { X = x, Y = y } end }
local Random = {}
Random.__index = Random
function Random.new(seed)
	local s = bit32.bxor(math.floor((seed or 1) % 4294967296), 0x9E3779B9)
	local r = setmetatable({ S = if s == 0 then 1 else s }, Random)
	for _ = 1, 8 do r:NextNumber() end
	return r
end
function Random:NextNumber(a, b)
	local s = self.S
	s = bit32.bxor(s, bit32.lshift(s, 13))
	s = bit32.bxor(s, bit32.rshift(s, 17))
	s = bit32.bxor(s, bit32.lshift(s, 5))
	self.S = s
	local u = s / 4294967296
	return if a then a + (b - a) * u else u
end
function Random:NextInteger(a, b) return a + math.floor(self:NextNumber() * (b - a + 1)) end
local task = { wait = function() end }
local JSON
function JSON(v)
	if type(v) == "table" then
		local out = {}
		if #v > 0 or next(v) == nil then
			for _, x in ipairs(v) do table.insert(out, JSON(x)) end
			return "[" .. table.concat(out, ",") .. "]"
		end
		for k, x in v do table.insert(out, string.format("%q", tostring(k)) .. ":" .. JSON(x)) end
		return "{" .. table.concat(out, ",") .. "}"
	elseif type(v) == "string" then
		return '"' .. string.gsub(string.gsub(v, "\\", "\\\\"), '"', '\\"') .. '"'
	elseif type(v) == "number" then
		return if v ~= v or math.abs(v) == math.huge then "null" else string.format("%.10g", v)
	end
	return tostring(v)
end
local MODULES, loaded = {}, {}
local folder
local function node(name, parent)
	return setmetatable({ Name = name, Parent = parent }, { __index = function(self, k)
		if k == "WaitForChild" or k == "FindFirstChild" then return function(_, n) return self[n] end
		elseif k == "Clone" then return function() return self end
		elseif k == "Destroy" then return function() end end
		local c = node(k, self)
		rawset(self, k, c)
		return c
	end })
end
local RS = node("ReplicatedStorage")
rawset(RS.Shared, "Parent", RS) rawset(RS.Config, "Parent", RS)
rawset(RS, "FindFirstChild", function(_, n) return nil end)
local game = { GetService = function(_, n)
	if n == "ReplicatedStorage" then return RS
	elseif n == "HttpService" then return { JSONEncode = function(_, v) return JSON(v) end }
	elseif n == "RunService" then return { IsStudio = function() return true end, IsServer = function() return true end, IsClient = function() return false end } end
	return {}
end }
local workspace = { GetAttribute = function() return nil end, GetServerTimeNow = function() return os.time() end }
local Instance = { new = function() return RS end }
local function require(m)
	local n = m.Name
	if loaded[n] == nil then
		assert(MODULES[n], "no module " .. tostring(n))
		loaded[n] = MODULES[n](m)
	end
	return loaded[n]
end
"""


@functools.cache
def modules():  # read once: a long fit must not see half of somebody's edit
    out = [SHIM]
    for p in sorted((ROOT / "src/shared/Config").glob("*.luau")) + [ROOT / "src/shared" / f"{n}.luau" for n in SHARED]:
        s = re.sub(r"(?m)^export type ", "type ", p.read_text(encoding="utf-8"))
        out.append(f"MODULES.{p.stem} = function(script)\n{s}\nend\n")
    return "".join(out)


def bundle(source):
    # the snippet makes a folder of clones and requires out of it: here that folder is ReplicatedStorage itself
    s = source.replace("box.Name = ", "local _ = ").replace("RS[n]:Clone().Parent = box", "local _ = n").replace("box.Parent = RS", "")
    return modules() + "print((function()\n" + s + "\nend)())\n"


def run(source, timeout=900):
    f = tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8", newline="\n")
    f.write(bundle(source))
    f.close()
    try:
        r = subprocess.run([str(LUAU), "-O2", f.name], capture_output=True, text=True, encoding="utf-8", timeout=timeout, creationflags=0x4000)  # below normal: the PC stays usable
    finally:
        os.unlink(f.name)
    if r.returncode or "SIM" not in r.stdout:
        raise RuntimeError((r.stderr + r.stdout)[-1500:])
    return r.stdout


def many(sources, at_once=6):
    with cf.ThreadPoolExecutor(at_once) as ex:
        return list(ex.map(run, sources))
