"""Offline (no Studio): runs the real src/client/PerformanceMode.luau in Vendor/luau with stand-ins for Roblox and flies past a stretch of
scenery at the speed of the slowest, a middle and the fastest wings. Checks: what makes a section (Beat, SectionWalls, a landmark) never goes;
a small thing is away from afar and there from near by, both parts of it at once; nothing pops, it fades; what fast wings would only
see flash by stays away; switched off, everything is as it was.
    python tools/performance_scenery.py"""
import pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
STUBS = r"""
local V = {}
V.__index = function(a, k) if k == "Magnitude" then return math.sqrt(a.X ^ 2 + a.Y ^ 2 + a.Z ^ 2) end return nil end
V.__sub = function(a, b) return setmetatable({ X = a.X - b.X, Y = a.Y - b.Y, Z = a.Z - b.Z }, V) end
local Vector3 = { new = function(x, y, z) return setmetatable({ X = x, Y = y, Z = z }, V) end }
Vector3.zero = Vector3.new(0, 0, 0)
local function signal()
	local s = { f = {} }
	function s:Connect(f) self.f[f] = true return { Disconnect = function() self.f[f] = nil end } end
	function s:Fire(...) for f in table.clone(self.f) do f(...) end end
	return s
end
local task = { spawn = function(f) f() end, wait = function() end }
local I = {}
I.__index = I
local function new(class, name, parent, more)
	local o = setmetatable(more or {}, I)
	o.Class, o.Name, o.Parent, o.Kids = class, name, parent, {}
	if parent then table.insert(parent.Kids, o) end
	return o
end
function I:IsA(c) return self.Class == c end
function I:GetAttribute(k) return self[k] end
function I:FindFirstChild(n) for _, k in self.Kids do if k.Name == n then return k end end return nil end
function I:WaitForChild(n) return n end
function I:FindFirstAncestor(n) local a = self.Parent while a and a.Name ~= n do a = a.Parent end return a end
function I:IsDescendantOf() return true end
function I:GetDescendants(out) out = out or {} for _, k in self.Kids do table.insert(out, k) k:GetDescendants(out) end return out end
function I:GetPropertyChangedSignal() return signal() end
local workspace = new("Workspace", "Workspace")
workspace.DescendantAdded, workspace.DescendantRemoving = signal(), signal()
workspace.CurrentCamera = { CFrame = { Position = Vector3.new(0, 0, 0) } }
local beat = signal()
local services = { Lighting = new("Lighting", "Lighting"), Players = { LocalPlayer = new("Player", "me") }, RunService = { Heartbeat = beat, IsStudio = function() return true end } }
local game = { GetService = function(_, n) return services[n] or { WaitForChild = function(s) return s end } end }
local nothing = setmetatable({}, { __index = function() return function() end end })
local require = function() return nothing end
local script = { Parent = { WaitForChild = function(s) return s end } }
"""
PLAY = r"""
local decor = new("Folder", "Zone_1", new("Folder", "FloatingDecor", workspace))
local function part(model, name, long, z) return new("BasePart", name, model, { Size = Vector3.new(long, 1, 1), Position = Vector3.new(120, 0, z), LocalTransparencyModifier = 0 }) end
local all, kinds = {}, { Beat = 12, SectionWalls = 260, Landmark = 60, Thing = 24, Speck = 5 }
for kind, long in kinds do
	for i = 0, 40 do
		local m = new("Model", kind, decor)
		table.insert(all, { kind = kind, long = long, body = part(m, "Body", long, 150 * i), glow = part(m, "Glow", long / 4, 150 * i) })
	end
end
local S: any = { FlightState = "Flying", Settings = { LowEffects = true }, Signals = { SettingsChanged = signal() }, Profile = {} }
local PM = Module()
PM.Init({ State = S, PerfStats = { Wrap = function(_, f) return f end } })
local bad = 0
local function check(ok, ...) if not ok then bad += 1 if bad < 9 then print("FAIL", ...) end end end
for _, speed in { 60, 250, 610 } do
	S.Run = { MaxSpeed = speed }
	local z, was, shown = -3000, {}, 0
	for frame = 1, 6000 do
		z += speed / 60
		if z > 7000 then break end
		workspace.CurrentCamera.CFrame.Position = Vector3.new(0, 0, z)
		beat:Fire(1 / 60)
		for _, a in all do
			local u, far = a.body.LocalTransparencyModifier, (a.body.Position - workspace.CurrentCamera.CFrame.Position).Magnitude
			check(frame == 1 or math.abs(u - was[a]) <= 1 / 30 + 1e-6, "a jump", speed, a.kind, u, was[a])
			was[a] = u
			if a.kind ~= "Thing" and a.kind ~= "Speck" then
				check(u == 0, "a part of the section is gone", speed, a.kind, far)
			elseif frame > 60 then
				if 14 * a.long < 0.6 * speed or far > 15.4 * a.long + speed then
					check(u == 1, "drawn from afar", speed, a.kind, far, u)
				elseif far < 14 * a.long - 0.7 * speed then -- a look every 1/6 s, then half a second
					shown += 1
					check(u == 0, "missing near by", speed, a.kind, far, u)
				end
				check(math.abs(u - a.glow.LocalTransparencyModifier) < 0.4, "half a thing", speed, a.kind, u, a.glow.LocalTransparencyModifier)
			end
		end
	end
	print(speed .. " studs/s: seen near by in " .. shown .. " pictures")
end
S.Settings.LowEffects = false
S.Signals.SettingsChanged:Fire(S.Settings)
for _, a in all do check(a.body.LocalTransparencyModifier == 0 and a.glow.LocalTransparencyModifier == 0, "not given back", a.kind) end
print(if bad == 0 then "PASS" else "FAIL " .. bad)
"""

src = (ROOT / "src/client/PerformanceMode.luau").read_text(encoding="utf-8").replace("--!strict", "", 1)
with tempfile.TemporaryDirectory() as d:
    f = pathlib.Path(d) / "play.luau"
    f.write_text(STUBS + "local function Module()\n" + src + "\nend\n" + PLAY, encoding="utf-8")
    r = subprocess.run([str(ROOT.parents[1] / "Vendor/luau/luau.exe"), str(f)], capture_output=True, text=True)
print(r.stdout + r.stderr)
sys.exit(0 if "PASS" in r.stdout else 1)
