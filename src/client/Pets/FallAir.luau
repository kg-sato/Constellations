--!nocheck
-- FallAir (31 December 2026; owner: "since our pet reveal scene is now really cinematic. Make sure that same type of cinematography aswell as lighting is applied to the cutscenes before it,
-- starting from when you fall from the sky"): what lies between the lens and the fall film, and how each of its pictures is lit. One weather from the sky down to the pick: the pick's storm
-- (Pets/PickStage) stands there from the first picture on, gold in the evening light, and comes nearer with every cut. The pieces of air are the bosses' (Cine/BossStage).
--   New(space, calm, look, S) -> A     S = FallStage, look = FallLooks' row
--   A.Shot(o)          a new picture; what o does not name is not there
--      Storm           how far the storm has come: 0 = the evening it begins in .. 1 = the light and the colours of the pick
--      Eye, Sun        { right, up }: where the storm's bright eye stands and where its strong light comes from, degrees to the right of -Z and over the horizon. The light
--                      stands behind whoever is looked at: dark bodies with bright edges before a bright sky
--      Key             how strong that light is, 1 = as the evening or the storm has it
--      Shafts, Mist    up to MANY of { from, to, wide, k }: rays of light; low banks of mist (wide = how high). Stage space
--      Near            what flies close past the lens: "fall" = upward, they fall past it; "plain" = with the wind over the ground
--      Tint            the colour laid over all of it, instead of the evening's or the storm's (fire turns green under a blue one)
--   A.Strike(a, b)     a stroke of lightning far off, from a down to b
--   A.Step(dt), A.Destroy()
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Air = require(Client:WaitForChild("Cine"):WaitForChild("BossStage"))
local PickStage = require(script.Parent:WaitForChild("PickStage"))

local M = {}

local WHITE = Color3.new(1, 1, 1)
local MANY = 3

local function ghost(parent, name, size)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = name, size or Vector3.new(0.2, 0.2, 0.2), 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Parent = parent
	return p
end

function M.New(space, calm, look, S)
	local A = {}
	local folder = Instance.new("Folder")
	folder.Name = "FallAir"
	local hold = ghost(folder, "Streams")
	hold.CFrame = space
	local w = { Space = space, Folder = folder, Hold = hold, Calm = calm }
	function w.Emitter(cf, size, spec)
		local p = ghost(folder, "Emitter", size)
		p.CFrame = space * cf
		spec.shape, spec.style, spec.rate = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume, (spec.rate or 10) * FXKit.DeviceScale
		return FXKit.emitter(p, spec)
	end
	local few = FXKit.DeviceScale < 1 or UITheme.Motion.low
	local dusk = look.storm:Lerp(look.deep, 0.5)
	local mists, shafts = {}, {}
	for i = 1, MANY do
		mists[i] = Air.Mist(w, { High = 40, Color = dusk:Lerp(look.pale, 0.42), Speed = if i % 2 == 0 then -0.03 else 0.02, Tile = 220, Tex = if i == MANY then "vfx_fog" else nil })
		shafts[i] = Air.Shafts(w, { Color = look.rift })
	end
	local near, wind = { fall = Air.Near(w, { Wind = Vector3.new(4, 60, 0), Color = look.rift, Streaks = 26, Blobs = 4 }), plain = Air.Near(w, { Wind = Vector3.new(26, 3, 0), Color = look.rift, Streaks = 6, Blobs = 4 }) }, nil
	local stroke, clock, struck, a, b = Air.Strike(w, { Color = look.bolt }), 0, -9, Vector3.zero, Vector3.yAxis
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name, grade.Parent = "FallGrade", Lighting
	local night = PickStage.Grade(look)
	local dusky = { TintColor = WHITE:Lerp(look.calm, 0.8), Contrast = 0.22, Saturation = 0.14, Brightness = -0.02 }
	local shade = PickStage.Shade(look)
	shade.Name, shade.Parent = "FallShade", Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	folder.Parent = workspace

	local function lay(list, rows, put)
		for i, r in list do
			local q = rows and rows[i]
			if q then
				put(r, q)
			end
			r.Show(if q then q[4] else 0)
		end
	end
	function A.Shot(o)
		S.Light(o.Storm, o.Sun[1], o.Sun[2], o.Key)
		shade.Enabled = o.Storm > 0.1 -- (in the evening the canyon's own walls are the dark edges)
		S.Eye(o.Eye[1], o.Eye[2])
		for k, v in night do
			-- (the sky is the same grey storm in all sections: on the way down, before the fire, their own light colours it most)
			grade[k] = if typeof(v) == "Color3" then o.Tint or dusky[k]:Lerp(v, o.Storm):Lerp(look.rift, 0.4 * math.sin(math.pi * math.min(o.Storm / 0.75, 1))) else dusky[k] + (v - dusky[k]) * o.Storm
		end
		lay(mists, o.Mist, function(r, q)
			r.x.Width0, r.x.Width1 = q[3], q[3]
			r.At(q[1], q[2], 0)
		end)
		lay(shafts, o.Shafts, function(r, q)
			r.x.Width0, r.x.Width1 = 0.25 * q[3], q[3]
			r.At(q[1], q[2])
		end)
		wind = o.Near
		for name, on in near do
			on(name == wind and not few)
		end
	end
	function A.Strike(from, to)
		if not calm then
			struck, a, b = clock, from, to
			S.Flash(0.6)
		end
	end
	function A.Step(dt)
		clock += dt
		stroke.Play(clock, struck, a, b)
		if wind and not few then
			near[wind](true)
		end
	end
	function A.Destroy()
		folder:Destroy()
		grade:Destroy()
		shade:Destroy()
	end
	return A
end

return M
