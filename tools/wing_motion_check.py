"""Offline (no Studio): runs the real src/client/Flight/WingMotion.luau in Vendor/luau with stand-ins for Roblox, plays every tier
through standing, running, turning, jumping, a flight, the fall and the way home at 20, 60 and 240 frames a second and prints:
the largest turns of the arms and the hands, the largest speeds, whether any joint jumps between two frames, and how deep the wings
(their real corners, assets/models/VoxelWings) go into the other side, the body or the head. Then six players side by side: who gets
the small acts and the light, and what a film, Performance Mode and Reduced Motion take away.
Pairs with bones (VoxelWings/boned, tools/art/wing_bones.py) play their feathers too: how far the tips travel on their arm (degrees, the
middle feather / the liveliest one), whether a bone jumps, and how much of its skin lies in the next feather, more than at rest.
    python tools/wing_motion_check.py [--stiff] [--old other/WingMotion.luau] [tier ...]     --old: the same numbers of another version beside it; --stiff: the plates only"""
import pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import json
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "art"))
import wing_bones as wb  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
LUAU = ROOT.parents[1] / "Vendor" / "luau" / "luau.exe"
SRC = ROOT / "src" / "client" / "Flight" / "WingMotion.luau"
IDS = wb.IDS
CUT = 0.08  # share of a feather's skin that may lie in the next one, more than at rest
GROUND = {"stand", "run", "stop", "turn", "jump", "home"}  # his arms hang beside him
RATES = (20, 60, 240)
JUMP = 2.0, 1.4  # a jump: a step of more degrees than this at 240 frames a second, and faster than at 60 by this factor (a motion is not)

STUBS = r"""
local NOW = 100
local os = { clock = function() return NOW end }
math.randomseed(7)
local V, C = {}, {}
local Vector3, CFrame = {}, {}
local function v3(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, V) end
V.__index = function(a, k)
	if k == "Magnitude" then return math.sqrt(a.X * a.X + a.Y * a.Y + a.Z * a.Z)
	elseif k == "Unit" then local m = a.Magnitude return v3(a.X / m, a.Y / m, a.Z / m)
	elseif k == "Dot" then return function(s, b) return s.X * b.X + s.Y * b.Y + s.Z * b.Z end
	elseif k == "Cross" then return function(s, b) return v3(s.Y * b.Z - s.Z * b.Y, s.Z * b.X - s.X * b.Z, s.X * b.Y - s.Y * b.X) end end
	return nil
end
V.__add = function(a, b) return v3(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
V.__sub = function(a, b) return v3(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
V.__unm = function(a) return v3(-a.X, -a.Y, -a.Z) end
V.__mul = function(a, b)
	if type(a) == "number" then return v3(a * b.X, a * b.Y, a * b.Z) elseif type(b) == "number" then return v3(a.X * b, a.Y * b, a.Z * b) end
	return v3(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
end
Vector3.new, Vector3.zero, Vector3.xAxis, Vector3.yAxis = v3, v3(0, 0, 0), v3(1, 0, 0), v3(0, 1, 0)
local Vector2 = { new = function() return 0 end }
local function cf(p, r) return setmetatable({ p = p, r = r }, C) end
local I = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }
local function mul(a, b)
	return { a[1] * b[1] + a[2] * b[4] + a[3] * b[7], a[1] * b[2] + a[2] * b[5] + a[3] * b[8], a[1] * b[3] + a[2] * b[6] + a[3] * b[9],
		a[4] * b[1] + a[5] * b[4] + a[6] * b[7], a[4] * b[2] + a[5] * b[5] + a[6] * b[8], a[4] * b[3] + a[5] * b[6] + a[6] * b[9],
		a[7] * b[1] + a[8] * b[4] + a[9] * b[7], a[7] * b[2] + a[8] * b[5] + a[9] * b[8], a[7] * b[3] + a[8] * b[6] + a[9] * b[9] }
end
local function app(r, v) return v3(r[1] * v.X + r[2] * v.Y + r[3] * v.Z, r[4] * v.X + r[5] * v.Y + r[6] * v.Z, r[7] * v.X + r[8] * v.Y + r[9] * v.Z) end
local function T3(r) return { r[1], r[4], r[7], r[2], r[5], r[8], r[3], r[6], r[9] } end
local function axisAngle(a, t)
	local c, s, k = math.cos(t), math.sin(t), 1 - math.cos(t)
	return { c + a.X * a.X * k, a.X * a.Y * k - a.Z * s, a.X * a.Z * k + a.Y * s, a.Y * a.X * k + a.Z * s, c + a.Y * a.Y * k, a.Y * a.Z * k - a.X * s,
		a.Z * a.X * k - a.Y * s, a.Z * a.Y * k + a.X * s, c + a.Z * a.Z * k }
end
C.__mul = function(a, b)
	if getmetatable(b) == V then return app(a.r, b) + a.p end
	return cf(app(a.r, b.p) + a.p, mul(a.r, b.r))
end
C.__add = function(a, v) return cf(a.p + v, a.r) end
local M4 = {}
C.__index = function(a, k)
	if k == "Rotation" then return cf(Vector3.zero, a.r) elseif k == "Position" then return a.p
	elseif k == "LookVector" then return v3(-a.r[3], -a.r[6], -a.r[9]) elseif k == "RightVector" then return v3(a.r[1], a.r[4], a.r[7])
	elseif k == "VectorToWorldSpace" then return function(_, v) local r = a.r return v3(r[1] * v.X + r[2] * v.Y + r[3] * v.Z, r[4] * v.X + r[5] * v.Y + r[6] * v.Z, r[7] * v.X + r[8] * v.Y + r[9] * v.Z) end end
	return M4[k]
end
function M4.Inverse(a) local r = T3(a.r) return cf(-app(r, a.p), r) end
function M4.ToObjectSpace(a, b) return a:Inverse() * b end
function M4.ToAxisAngle(a)
	local r = a.r
	local t = math.acos(math.clamp((r[1] + r[5] + r[9] - 1) / 2, -1, 1))
	if t < 1e-7 then return v3(1, 0, 0), 0 end
	local x = v3(r[8] - r[6], r[3] - r[7], r[4] - r[2])
	return x * (1 / math.max(x.Magnitude, 1e-12)), t
end
function M4.ToEulerAnglesYXZ(a) return math.asin(math.clamp(-a.r[6], -1, 1)), 0, 0 end
function M4.Lerp(a, b, u)
	local x, t = (a:Inverse() * b).Rotation:ToAxisAngle()
	return cf(a.p + (b.p - a.p) * u, mul(a.r, axisAngle(x, t * u)))
end
function CFrame.new(x, y, z) return cf(if type(x) == "table" then x else v3(x, y, z), I) end
CFrame.identity = CFrame.new()
function CFrame.fromAxisAngle(a, t) return cf(Vector3.zero, axisAngle(a, t)) end
function CFrame.Angles(x, y, z)
	return cf(Vector3.zero, mul(mul(axisAngle(v3(1, 0, 0), x), axisAngle(v3(0, 1, 0), y)), axisAngle(v3(0, 0, 1), z)))
end
function CFrame.fromEulerAngles(x, y, z) -- (ZXY)
	return cf(Vector3.zero, mul(mul(axisAngle(v3(0, 0, 1), z), axisAngle(v3(1, 0, 0), x)), axisAngle(v3(0, 1, 0), y)))
end
local c3 = {}
c3.__index = c3
local Color3 = { new = function(r, g, b) return setmetatable({ R = r, G = g, B = b }, c3) end }
Color3.fromRGB = function(r, g, b) return Color3.new(r / 255, g / 255, b / 255) end
function c3.Lerp(a, b, u) return Color3.new(a.R + (b.R - a.R) * u, a.G + (b.G - a.G) * u, a.B + (b.B - a.B) * u) end
local Any: any = {}
setmetatable(Any, { __index = function() return Any end, __call = function() return Any end })
local ColorSequence, ColorSequenceKeypoint, NumberSequence, NumberSequenceKeypoint, NumberRange, Enum = Any, Any, Any, Any, Any, Any

-- things ---------------------------------------------------------------------------------------------------------------
local Obj = {}
Obj.__index = Obj
local ISA = { MeshPart = { BasePart = true }, Part = { BasePart = true } }
local function obj(class, name, props) -- an Instance: its properties are fields, its attributes in At, its children in Kids
	local o = setmetatable({ ClassName = class, Name = name, At = {}, Kids = {} }, Obj)
	for k, v in props or {} do o[k] = v end
	return o
end
function Obj:IsA(c) return self.ClassName == c or (ISA[self.ClassName] or {})[c] == true end
function Obj:GetAttribute(k) return self.At[k] end
function Obj:SetAttribute(k, v) self.At[k] = v end
function Obj:FindFirstChild(n) for _, k in self.Kids do if k.Name == n then return k end end return nil end
function Obj:FindFirstChildOfClass(c) for _, k in self.Kids do if k.ClassName == c then return k end end return nil end
function Obj:GetDescendants() local out = {} local function add(o) for _, k in o.Kids do table.insert(out, k) add(k) end end add(self) return out end
function Obj:WaitForChild(n) return obj("ModuleScript", n) end
local Instance = { new = function(c) return obj(c, c) end }
local preStep
local me, other = obj("Player", "me", { UserId = 1 }), obj("Player", "other", { UserId = 5 })
local crowd = { me }
local workspace = { CurrentCamera = { CFrame = CFrame.identity } }
local services = {
	Players = { LocalPlayer = me, GetPlayers = function() return crowd end },
	RunService = { PreSimulation = { Connect = function(_, f) preStep = f end } },
	ReplicatedStorage = obj("Folder", "RS"),
}
local game = { GetService = function(_, n) return services[n] end }
local script = { Parent = obj("Folder", "Flight") }
local BODY = nil -- the joints of his body, set per frame
local modules = {
	AudioConfig = { Sounds = {} }, WingsConfig = {}, BodyPose = { Bind = function() return BODY end },
	FXKit = { T = {}, calm = function() return false end, tex = function() return nil end },
	WingRig = { Of = function() return nil end, Is = function() return false end }, -- (the folding pairs: tools/fold_check.py)
	WorkshopFx = { For = function() return {} end, Fly = function() end, Flap = function() end, Ring = function() return false end },
}
local function require(m) return modules[m.Name] end
"""

DRIVE = r"""
-- the play ---------------------------------------------------------------------------------------------------------------
local function signal() local s = { f = {} } function s:Connect(f) table.insert(self.f, f) end function s:Fire(...) for _, f in self.f do f(...) end end return s end
local rad = math.rad
local function dress(plr, tier, joints) -- a player in his wings, with a lit part on every joint
	local hum = obj("Humanoid", "Humanoid", { St = "Running" })
	Enum = { HumanoidStateType = { Jumping = "Jumping", Freefall = "Freefall" }, RotationOrder = {} }
	function hum:GetState() return self.St end
	local hrp = obj("Part", "HumanoidRootPart", { CFrame = CFrame.identity, AssemblyLinearVelocity = Vector3.zero, AssemblyAngularVelocity = Vector3.zero })
	local wings = obj("Model", "ConstellationWings", { PrimaryPart = obj("Part", "Root", { Position = Vector3.zero }), Parent = true })
	local list, lit, bones = {}, {}, {}
	for _, d in joints do
		local p = obj("MeshPart", d[1], { Size = v3(1, 1, 1), CFrame = CFrame.identity, Color = Color3.new(1, 1, 1) })
		p.At = { Kind = "segment", Layer = d[2], Seg = d[3], Side = d[4] }
		local m = obj("Motor6D", "Seg", { Part1 = p, C0 = CFrame.new(d[5], d[6], d[7]), C1 = CFrame.new(1, 1, 1), Transform = CFrame.identity })
		p.Kids = { m }
		if d[10][1] then -- its feathers: every bone with its rest place in its parent's space
			p.At.Feathers, p.At.JointParent = if d[8] ~= "" then d[8] else nil, d[9]
			local by = {}
			for _, b in d[10] do
				local o = obj("Bone", b[1], { CFrame = cf(v3(b[3], b[4], b[5]), { table.unpack(b, 6, 14) }), Transform = CFrame.identity })
				by[b[1]] = o
				table.insert((by[b[2]] or p).Kids, o)
				table.insert(bones, o)
			end
		end
		local g = obj("MeshPart", d[1] .. "Glow", { Size = v3(1, 1, 1), Color = Color3.new(1, 1, 1) })
		g.At = { Kind = "glow", JointParent = d[1] }
		table.insert(wings.Kids, p)
		table.insert(wings.Kids, g)
		table.insert(list, m)
		table.insert(lit, g)
	end
	local char = obj("Model", "char")
	char.Kids = { hum, hrp, wings }
	wings.Parent = char
	plr.Character = char
	plr.At = { EquippedWingTier = tier }
	return list, hum, hrp, lit, bones
end
-- five others stand round him: who gets the small things, and what the settings and a film switch off
local function company(tier, joints)
	NOW = 100
	math.randomseed(tier)
	local S: any = { FlightState = "Hub", Settings = { ReducedMotion = false, LowEffects = false }, Signals = { FlightStateChanged = signal(), PickupCollected = signal() } }
	BODY = nil
	crowd = { me }
	for i = 1, 5 do table.insert(crowd, obj("Player", "other" .. i, { UserId = 10 * i + i })) end
	local list, lit, bones = {}, {}, {}
	for i, p in crowd do list[i], _, _, lit[i], bones[i] = dress(p, tier, joints) end
	Module().Start(S)
	local function run(name, secs, skip) -- per player: the darkest his lit parts get (1 = full), the most any joint turns, the most the two sides differ
		local dark, most, apart, bend = {}, {}, {}, {}
		for i in crowd do dark[i], most[i], apart[i], bend[i] = 1, 0, 0, 0 end
		for n = 1, secs * 60 do
			NOW += 1 / 60
			preStep(1 / 60)
			for i in if n > skip * 60 then crowd else {} do
				for _, g in lit[i] do dark[i] = math.min(dark[i], g.Color.R) end
				for _, b in bones[i] do
					local _, a = b.Transform:ToAxisAngle()
					bend[i] = math.max(bend[i], math.deg(a))
				end
				local flap = {}
				for k, m in list[i] do
					local _, a = m.Transform:ToAxisAngle()
					most[i] = math.max(most[i], math.deg(a))
					local d = joints[k]
					flap[d[2] .. d[3]] = (flap[d[2] .. d[3]] or 0) + math.deg(math.asin(math.clamp(m.Transform.r[4], -1, 1)))
				end
				for _, f in flap do apart[i] = math.max(apart[i], math.abs(f)) end
			end
		end
		for i in crowd do print(string.format("C %s %d %.3f %.3f %.2f %.2f", name, i, dark[i], most[i], apart[i], bend[i])) end
	end
	run("stand", 40, 3)
	S.CineBusy = true
	run("film", 3, 0.5)
	S.CineBusy = nil
	S.Settings.LowEffects = true
	run("plain", 20, 3)
	S.Settings.ReducedMotion = true
	run("reduced", 5, 0.2)
	S.Signals.PickupCollected:Fire({ Kind = "Ring" })
	run("reduced", 2, 0)
end
local function play(tier, fps, joints, whole)
	NOW = 100
	math.randomseed(tier)
	local S: any = { FlightState = "Hub", Settings = { ReducedMotion = false, LowEffects = false }, Signals = { FlightStateChanged = signal(), PickupCollected = signal() } }
	local function state(n) local old = S.FlightState S.FlightState = n S.Signals.FlightStateChanged:Fire(n, old) end
	local list, hum, hrp, _, bones = dress(me, tier, joints)
	crowd = { me }
	local function motor() return { Transform = CFrame.identity } end
	BODY = { kinds = { "Root", "Waist", "RLeg", "LLeg" }, motors = { motor(), motor(), motor(), motor() }, c0 = {}, c1 = {}, q = {}, qi = {} }
	for i = 1, 4 do BODY.c0[i], BODY.c1[i], BODY.q[i], BODY.qi[i] = CFrame.identity, CFrame.identity, CFrame.identity, CFrame.identity end
	local WM = Module()
	WM.Start(S)
	local dt = 1 / fps
	local yaw, vy, stride, going, t0 = 0, 0, 0, 0, NOW
	local last, seen, blast = {}, 0, {}
	local out = {}
	-- one stretch of the play: name, seconds, { go, turn (rad/s), roll, climb } by its own seconds
	local function run(name, secs, f)
		local at = NOW
		local far = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 } -- lo / hi of arm flap, arm sweep, hand flap, hand sweep; speeds of the arm and the hand; the longest step
		local fast, long, where = 0, 0, "-" -- the bones: their top speed, their longest step
		far.where = ""
		while NOW < at + secs - 1e-6 do
			NOW += dt
			local x = NOW - at
			local a = if f then f(x, S) or {} else {}
			going += math.clamp((a.go or 0) - going, -220 * dt, 220 * dt)
			yaw += (a.turn or 0) * dt
			vy = a.vy or 0
			hum.St = if a.up then "Freefall" else "Running"
			stride += 2 * math.pi * 2.4 * dt * math.min(math.abs(going) / 16, 1.1)
			local k = math.min(math.abs(going) / 28, 1)
			local leg = CFrame.Angles(0.7 * k * math.sin(stride), 0, 0)
			BODY.motors[3].Transform, BODY.motors[4].Transform = leg, leg:Inverse()
			BODY.motors[1].Transform = CFrame.new(0, 0.18 * k * math.sin(2 * stride), 0) * CFrame.Angles(-0.12 * k, 0.1 * k * math.sin(stride), 0)
			BODY.motors[2].Transform = CFrame.Angles(-0.06 * k, -0.2 * k * math.sin(stride), 0)
			hrp.CFrame = CFrame.Angles(0, yaw, 0)
			local look = hrp.CFrame.LookVector
			hrp.AssemblyLinearVelocity = v3(look.X * going, vy, look.Z * going)
			if S.Run then
				S.Run.S += (a.speed or 200) * dt
				S.Run.Oy += 40 * (a.climb or 0) * dt
				S.Tilt = { Roll = rad(-18) * (a.bank or 0) }
			end
			preStep(dt)
			local step, show = {}, whole and seen % whole == 0
			for i, m in list do
				local r = m.Transform.r
				local sd = joints[i][4]
				local flap, sweep = math.deg(math.asin(math.clamp(sd * r[4], -1, 1))), math.deg(math.atan2(sd * r[7], r[1]))
				local o = if joints[i][3] == "Outer" then 4 else 0
				far[o + 1], far[o + 2], far[o + 3], far[o + 4] = math.min(far[o + 1], flap), math.max(far[o + 2], flap), math.min(far[o + 3], sweep), math.max(far[o + 4], sweep)
				if last[i] then
					local _, d = (last[i]:Inverse() * m.Transform):ToAxisAngle()
					d = math.deg(d)
					far[9 + o / 4] = math.max(far[9 + o / 4], d * fps)
					if d > far[11] then far[11], far.where = d, string.format("%s@%.2f", joints[i][1], x) end
				end
				last[i] = m.Transform
				if show then for n = 1, 9 do table.insert(step, string.format("%.4g", r[n])) end end
			end
			for i, b in bones do
				if blast[i] then
					local _, d = (blast[i]:Inverse() * b.Transform):ToAxisAngle()
					d = math.deg(d)
					fast = math.max(fast, d * fps)
					if d > long then long, where = d, string.format("%s@%.2f", b.Name, x) end
				end
				blast[i] = b.Transform
				if show then
					local r = b.Transform.r
					local p = b.Transform.p
					for n = 1, 9 do table.insert(step, string.format("%.3f", r[n])) end
					table.insert(step, string.format("%.3f", p.Z))
				end
			end
			seen += 1
			if show then print("P " .. name .. " " .. string.format("%.2f ", x) .. table.concat(step, " ")) end
		end
		local s = {}
		for n = 1, 11 do s[n] = string.format("%.2f", far[n]) end
		print("R " .. name .. " " .. table.concat(s, " ") .. " " .. far.where)
		print(string.format("B %s %.1f %.2f %s", name, fast, long, where))
	end
	local function ring() S.Boost = NOW S.Signals.PickupCollected:Fire({ Kind = "Ring" }) end
	local function every(gap, f) local n = -1 return function(x) local k = math.floor(x / gap) if k > n then n = k f(k) end end end
	run("stand", 60)
	run("run", 4, function(x) return { go = if x < 2.4 then 28 else -28 } end) -- and turns back at once
	run("stop", 2.5)
	run("run", 3, function(x) return { go = if x < 1.5 then 12 else 28 } end) -- a stroll first
	run("turn", 1.5, function(x) return { go = 28, turn = if x < 0.35 then 7 else 0 } end)
	run("stop", 1.2)
	run("turn", 3, function(x) return { turn = if x < 0.4 then 9 elseif x > 1.2 and x < 1.9 then -9 else 0 } end)
	local function hop(go, late) return function(x) local y = x - late return { go = go, up = y > 0 and y < 0.52, vy = if y > 0 and y < 0.52 then 51 - 196 * y else 0 } end end
	run("jump", 2.2, hop(0, 0.2))
	run("jump", 1.8, hop(28, 0.4))
	run("jump", 1.0, hop(28, 0.05))
	run("stand", 9)
	state("Aiming")
	run("charge", 1.5, function(x) S.LaunchPower = math.min(1.6, x) end)
	state("Launching")
	run("charge", 0.3)
	S.Run = { S = 0, Oy = 0 }
	state("Flying")
	run("launch", 0.25)
	run("fly", 6)
	run("bank", 6, function(x) return { bank = math.sin(x * 2.2) * 1.3 } end)
	run("bank", 3, function(x) return { bank = if x < 1.5 then 1 else -1 } end)
	run("climb", 6, function(x) return { climb = math.sin(x * 1.3), speed = 300 } end)
	local rings = every(1.15, ring)
	run("ring", 6, function(x) rings(x) return { bank = math.sin(x * 1.7), climb = 0.8 * math.sin(x) } end)
	local quick = every(0.37, ring)
	run("ring", 3, function(x) quick(x) return { speed = 450 } end)
	state("Diving")
	run("fall", 3)
	state("Revealing")
	S.FallCaught = true
	run("ride", 2)
	S.FallHover = true
	run("hover", 1.5)
	S.FallHover, S.WakePose = nil, "lie"
	run("lie", 1.5)
	S.WakePose = "shake"
	run("lie", 0.6)
	S.WakePose, S.Run, S.FallCaught = nil, nil, nil
	state("Hub")
	run("home", 5)
	for _, m in { "idle", "hop", "flare", "train", "ride" } do
		S.CineWings, S.TrainFlapAt, S.TrainAmp = m, NOW, 1.2
		run("films", 1.3)
	end
	S.CineWings = nil
	run("home", 1.0, function() return { go = 28 } end)
	me.At.EquippedWingTier = tier -- (his own again)
	run("home", 2.5)
	S.Settings.LowEffects = true
	run("stand", 6)
	S.Settings.LowEffects = false
end
"""


def wing(tid, stiff=False):
    """the wing in the Root's frame (x right, y up, z back): joints [(name, layer, seg, side, pivot in its parent)], corners per body, and its bones"""
    boned = not stiff and (wb.OUT / f"{tid}.json").exists()
    d = wb.OUT if boned else wb.DIR
    whole = json.loads((d / f"{tid}.json").read_text(encoding="utf-8"))
    info = whole["parts"]
    mesh, _ = wb.read(d / f"{tid}.glb")
    by = {p["name"]: p for p in info}
    out, piv = [], {p["name"]: np.array(p["pivot_torso"]) for p in info}
    for p in info:
        if p["kind"] == "segment":
            seg, side = "Outer" if "Outer" in p["name"] else "Inner", 1 if p["side"] == "R" else -1
            own = [p["name"]] + [q["name"] for q in info if q["kind"] != "segment" and (q["parent"] == p["name"] or by.get(q["parent"], {}).get("parent") == p["name"] and by[q["parent"]]["kind"] != "segment")]
            V = np.concatenate([mesh[o]["V"] for o in own])
            w = dict(name=p["name"], layer=p["layer"], seg=seg, side=side, parent=p["parent"], piv=piv[p["name"]], mid=np.array(p["bbox_center_torso"]), feathers="", bones=[])
            if boned:
                w["bones"] = [b for b in whole["bones"] if b["piece"] == p["name"]]
                w["feathers"] = wb.rows(whole, p["name"])
                num = {b["name"]: i for i, b in enumerate(w["bones"])}
                w["J"] = np.concatenate([np.vectorize(num.get)(mesh[o]["J"]) if "J" in mesh[o] else np.zeros((len(mesh[o]["V"]), 4), int) for o in own])
                w["W"] = np.concatenate([mesh[o]["W"] if "J" in mesh[o] else np.tile([1.0, 0, 0, 0], (len(mesh[o]["V"]), 1)) for o in own])
                n = np.cumsum([0] + [len(mesh[o]["V"]) for o in own])
                w["own"] = own
                w["F"] = np.concatenate([mesh[o]["F"] + k for o, k in zip(own, n)])
                w["all"] = V
                keep = np.unique(np.round(V / 0.25), axis=0, return_index=True)[1]
                w["J"], w["W"], w["allJ"], w["allW"] = w["J"][keep], w["W"][keep], w["J"], w["W"]
                V = V[keep]
            else:
                V = np.unique(np.round(V, 1), axis=0)
            out.append(dict(w, V=V))
    return out


def rests(w):
    """per bone: its axes as columns and its place in the Root's frame, and its parent's number (-1: none)"""
    num = {b["name"]: i for i, b in enumerate(w["bones"])}
    R = []
    for b in w["bones"]:
        x, y = np.array(b["lift_axis"]), np.array(b["tail"]) - b["head"]
        y /= np.linalg.norm(y)
        R.append(np.stack([x, y, np.cross(x, y)], 1))
    return np.array(R), np.array([b["head"] for b in w["bones"]]), [num.get(b["parent"], -1) for b in w["bones"]]


def bent(w, T, V=None, J=None, W=None):
    """corners of a piece in its own space with its bones turned by T (frames, bones, 10: the turn's rows and the way along Z)"""
    V, J, W = (w["V"], w["J"], w["W"]) if V is None else (V, J, W)
    R, at, up = rests(w)
    G, t = np.zeros((len(T), len(R), 3, 3)), np.zeros((len(T), len(R), 3))
    for i in range(len(R)):
        g, o = (np.eye(3)[None], np.zeros((1, 3))) if up[i] < 0 else (G[:, up[i]], t[:, up[i]])
        turn = R[i] @ T[:, i, :9].reshape(-1, 3, 3) @ R[i].T
        G[:, i] = g @ turn
        head = np.einsum("fij,j->fi", g, at[i]) + o + np.einsum("fij,j,f->fi", g, R[i][:, 2], T[:, i, 9]) if up[i] >= 0 else at[i][None]
        t[:, i] = head - np.einsum("fij,j->fi", G[:, i], at[i])
    out = np.zeros((len(T), len(V), 3))
    for c in range(4):
        on = W[:, c] > 0
        out[:, on] += W[on, c][None, :, None] * (np.einsum("fvij,vj->fvi", G[:, J[on, c]], V[on]) + t[:, J[on, c]])
    return out


def bone_rows(w):
    R, at, up = rests(w) if w["bones"] else ([], [], [])
    out = []
    for i, b in enumerate(w["bones"]):
        r, p = (R[i], at[i] - w["mid"]) if up[i] < 0 else (R[up[i]].T @ R[i], R[up[i]].T @ (at[i] - at[up[i]]))
        out.append('{ "%s", "%s", %s }' % (b["name"], b["parent"] or "", ", ".join("%.6f" % v for v in (*p, *r.ravel()))))
    return "{ %s }" % ", ".join(out)


def play(src, tier, fps, W, whole=0):
    """whole: every so many frames the turns of all joints and bones are kept"""
    js = ", ".join('{ "%s", "%s", "%s", %d, %f, %f, %f, "%s", "%s", %s }' % (w["name"], w["layer"], w["seg"], w["side"], *w["piv"], w["feathers"], w["parent"] or "", bone_rows(w)) for w in W)
    code = STUBS + "local function Module()\n" + pathlib.Path(src).read_text(encoding="utf-8").replace("--!strict", "", 1) + "\nend\n" + DRIVE + \
        ("\nplay(%d, %d, { %s }, %s)\n" % (tier, fps, js, whole or "nil") if fps else "\ncompany(%d, { %s })\n" % (tier, js))
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "play.luau"
        f.write_text(code, encoding="utf-8")
        r = subprocess.run([str(LUAU), "-O2", "--codegen", str(f)], capture_output=True, text=True)
    if r.returncode or r.stderr.strip():
        sys.exit("tier %d: %s" % (tier, (r.stderr or r.stdout)[-1500:]))
    if not fps:
        return [v.split(" ")[1:] for v in r.stdout.splitlines() if v.startswith("C ")]
    rows, poses, bones, step = {}, {}, {}, {}
    nb = sum(len(w["bones"]) for w in W)
    for line in r.stdout.splitlines():
        k, name, *v = line.split(" ")
        if k == "P":
            x = np.array(v[1:], float)
            poses.setdefault(name, []).append(x[:9 * len(W)].reshape(-1, 3, 3))
            if nb:
                bones.setdefault(name, []).append(x[9 * len(W):].reshape(nb, 10))
        elif k == "B":
            a = step.setdefault(name, [0.0, 0.0, "-"])
            if float(v[1]) > a[1]:
                a[1:] = float(v[1]), v[2]
            a[0] = max(a[0], float(v[0]))
        elif k == "R":
            a = rows.setdefault(name, [np.zeros(11), ""])
            x = np.array(v[:11], float)
            if x[10] > a[0][10]:
                a[1] = v[11]
            lo = [0, 2, 4, 6]
            a[0] = np.where(np.isin(np.arange(11), lo), np.minimum(a[0], x), np.maximum(a[0], x))
    return rows, poses, {n: np.array(b) for n, b in bones.items()}, step


# his body in the Root's frame (the torso's middle is 0.45 lower and 0.62 in front): torso, legs, head, and the hanging arms
AT = np.array([0, -0.45, -0.62])
BODY = {"body": [((0, -0.1, 0), (1, 0.9, 0.5)), ((0, -2.2, 0), (0.99, 1, 0.5))], "head": [((0, 1.4, 0), (0.6, 0.6, 0.6))], "arms": [((1.5, -0.2, 0), (0.5, 1, 0.5)), ((-1.5, -0.2, 0), (0.5, 1, 0.5))]}


def part_of(W, T):
    """the bones' turns piece by piece"""
    n, out = 0, []
    for w in W:
        out.append(T[:, n:n + len(w["bones"])])
        n += len(w["bones"])
    return out


def depth(W, poses, name, T=None):
    """how far the corners go, in studs, past the middle between the two wings and into the body, more than a stud from the shoulder"""
    T = part_of(W, T) if T is not None else None
    P = np.stack(poses)
    at = {w["name"]: i for i, w in enumerate(W)}
    worst = dict(middle=0.0, body=0.0, head=0.0, arms=0.0)
    for i, w in enumerate(W):
        X = np.einsum("fij,fvj->fvi", P[:, i], bent(w, T[i]) - w["piv"]) + w["piv"] if T is not None else np.einsum("fij,vj->fvi", P[:, i], w["V"] - w["piv"]) + w["piv"]
        root = w["piv"]
        if w["parent"]:
            k = at[w["parent"]]
            root = W[k]["piv"]
            X = np.einsum("fij,fvj->fvi", P[:, k], X - root) + root
        far = np.linalg.norm(X - root, axis=2) > 1
        worst["middle"] = max(worst["middle"], float(np.max(np.where(far, -X[..., 0] * w["side"], 0))))
        for b, boxes in BODY.items():
            if b != "arms" or name in GROUND:
                for c, h in boxes:
                    q = np.min(np.array(h) - np.abs(X - AT - np.array(c)), axis=2)
                    worst[b] = max(worst[b], float(np.max(np.where(far, q, 0))))
    return worst


def feathers(W, T):
    """the right wing's feathers in one stretch of the play: the travel of the middle one and of the liveliest (degrees round its root), and how
    much more of its skin than at rest lies in the next one at the worst of the moments looked at"""
    far, cut = [], (0.0, "")
    for w, t in zip(W, part_of(W, T)):
        if w["side"] < 0 or len(w["bones"]) < 2:
            continue
        num = {b["name"]: i for i, b in enumerate(w["bones"])}
        last = [b for b in w["bones"] if b["feather"] and b["link"] == b["links"]]
        tips, J = np.array([b["tail"] for b in last]), np.zeros((len(last), 4), int)
        J[:, 0] = [num[b["name"]] for b in last]
        root = np.array([next(q["head"] for q in w["bones"] if q["feather"] == b["feather"] and q["link"] == 1) for b in last])
        X = bent(w, t, tips, J, np.tile([1.0, 0, 0, 0], (len(last), 1))) - root
        X /= np.linalg.norm(X, axis=2)[..., None]
        m = X.mean(0)
        off = np.degrees(np.arccos(np.clip(np.einsum("fvi,vi->fv", X, m / np.linalg.norm(m, axis=1)[:, None]), -1, 1)))
        far += (2 * np.quantile(off, 0.98, axis=0)).tolist()
        # the moments when two neighbours stand furthest apart, up and in the wing
        who = np.array([b["feather"] for b in w["bones"]])
        F = [f for f in w["bones"] if f["feather"] and f["link"] == 1]
        if len(F) < 2:
            continue
        share = np.zeros((len(w["all"]), len(F) + 1))
        np.add.at(share, (np.arange(len(share))[:, None], who[w["allJ"]]), w["allW"])
        face = share[w["F"]].min(1)
        for a, b in zip(F, F[1:]):
            ka, kb = a["feather"], b["feather"]
            fa, fb = w["F"][face[:, ka] > 0.85], w["F"][face[:, kb] > 0.85]
            if not len(fa) or not len(fb):
                continue
            d = X[:, kb - 1] - X[:, ka - 1]
            z = np.cross(b["lift_axis"], np.array(b["tail"]) - b["head"])
            z, x = z / np.linalg.norm(z), np.array(b["lift_axis"])
            when = sorted({int(q) for v in (d @ z, d @ x) for q in (v.argmin(), v.argmax())})
            use = np.unique(np.r_[fa, fb])
            back = np.full(len(share), -1)
            back[use] = np.arange(len(use))
            Y = np.concatenate([w["all"][use][None], bent(w, t[when], w["all"][use], w["allJ"][use], w["allW"][use])])
            deep = [wb.crossed(P[back[fa]], P[back[fb]]) for P in Y]
            size = [np.linalg.norm(np.cross(D[:, 1] - D[:, 0], D[:, 2] - D[:, 0]), axis=1).sum() / 2 for D in (Y[0][back[fa]], Y[0][back[fb]])]
            more = (max(deep[1:]) - deep[0]) / min(size)
            if more > cut[0]:
                cut = more, b["name"]
    return (float(np.median(far)), max(far), *cut) if far else None


def one(src, tier, stiff=False):
    W = wing(IDS[tier - 1], stiff)
    runs = {f: play(src, tier, f, W, 4 if f == 60 else 0) for f in RATES}
    T = runs[60][2]
    return {f: r[0] for f, r in runs.items()}, {n: depth(W, p, n, T.get(n)) for n, p in runs[60][1].items()}, {n: feathers(W, t) for n, t in T.items()}, {f: r[3] for f, r in runs.items()}


def crowd(tier):
    """what is wrong with who gets the small things: his own wings and three others act and shimmer, a film takes his light away,
    Performance Mode leaves one other player the small things, Reduced Motion nobody a movement"""
    lit, bad = tier not in (1, 3), []  # Paper Wings have no lit parts, Thunderbolt gets no more effects
    W = wing(IDS[tier - 1])
    for name, who, dark, most, apart, bend in play(SRC, tier, None, W):
        who, dark, most, apart, bend = int(who), float(dark), float(most), float(apart), float(bend)
        full = name in ("stand", "film") and who <= 4 or name == "plain" and who <= 2
        if (dark < 0.99) != (lit and full and not (name == "film" and who == 1)):
            bad.append(f"{name} {who} light {dark}")
        if name in ("stand", "plain") and (apart > 3) != full or name == "plain" and not full and apart > 1:
            bad.append(f"{name} {who} acts {apart}")
        if W[0]["bones"] and (bend > 0) != full:
            bad.append(f"{name} {who} feathers {bend}")
        if name == "reduced" and most > 0:
            bad.append(f"{name} {who} moves {most}")
    return bad


def main():
    args, old, stiff = [a for a in sys.argv[1:] if a != "--stiff"], None, "--stiff" in sys.argv
    if "--old" in args:
        i = args.index("--old")
        old = args[i + 1]
        del args[i:i + 2]
    tiers = [t for t in [int(a) for a in args] or range(1, len(IDS) + 1) if json.loads((wb.DIR / f"{IDS[t - 1]}.json").read_text(encoding="utf-8")).get("rig") != "Fold"]     # those: tools/fold_check.py
    srcs = [("new", SRC)] + ([("old", old)] if old else [])
    with ThreadPoolExecutor(6) as ex:
        got = {(k, t): ex.submit(one, s, t, stiff or k == "old") for k, s in srcs for t in tiers}
        who = {t: ex.submit(crowd, t) for t in tiers}
        got, who = ({k: v.result() for k, v in d.items()} for d in (got, who))
    bad = 0
    for t in tiers:
        print(f"\n{t} {IDS[t - 1]}   (arm flap, arm sweep, hand flap, hand sweep in degrees | arm / hand in degrees a second at 20, 60, 240 | longest step at 240 | studs past the middle, into body, head, arms)")
        for name in got[("new", t)][0][60]:
            for k, _ in srcs:
                rows, deep, plume, step2 = got[(k, t)]
                a = rows[60][name][0]
                step, where = rows[240][name][0][10], rows[240][name][1]
                jump = step > JUMP[0] and max(rows[240][name][0][8:10]) > JUMP[1] * max(rows[60][name][0][8:10])
                bad += jump and k == "new"
                d = deep[name]
                print("  %-7s %s  %4d..%-3d %4d..%-3d %4d..%-3d %4d..%-3d | %s | %5.2f%s | %.2f %.2f %.2f %.2f" % (name, k, *a[:8],
                      "  ".join("%4d/%-4d" % tuple(rows[f][name][0][8:10]) for f in RATES), step, " JUMP " + where if jump else "", d["middle"], d["body"], d["head"], d["arms"]))
                if plume.get(name):
                    mid, most, cut, at = plume[name]
                    fast, step, where = step2[240][name]
                    jump = step > JUMP[0] and fast > JUMP[1] * step2[60][name][0]
                    bad += jump or cut > CUT
                    print("            feathers travel %3.0f / %-3.0f degrees | bones %4d/%-4d degrees a second at 60, 240, longest step %.2f%s | %2.0f%% in the next%s" % (
                        mid, most, step2[60][name][0], fast, step, " JUMP " + where if jump else "", 100 * cut, " CUTS " + at if cut > CUT else ""))
    print("\nwing_motion_check:", "%d FAULTS" % bad if bad else "no joint and no bone jumps, no feather cuts through the next")
    for t in tiers:
        bad += len(who[t])
        print("others, films, Performance Mode, Reduced Motion:", t, "; ".join(who[t]) or "as they should be")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
