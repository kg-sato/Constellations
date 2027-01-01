--!strict
-- FallStage: the sky and the light of the fall film (Pets/FallFilm), its loose clouds and the thunderhead on the crash plain's horizon. Client-local, anchored, no
-- collision, no shadow, gone with the film. The storm canyon the long openings flew through went with them (1 January 2027, owner: "remove the middle cutscenes").
-- Space: x across, y up, -Z ahead; its origin is HIGH studs over the crash plain (WakeSets).
--   Prepare()                  during the flight: loads the storm's sky
--   New(space, look) -> S      the section's colours (Pets/FallLooks). The sky is the pick's (Pets/PickStage) from that moment on
--   S.Eye(right, up)           where the bright eye of the storm stands in the sky, degrees to the right of -Z and over the horizon
--   S.Light(storm, right, up, key?)   how far the storm has come, 0 = the evening .. 1 = the pick's own light, and where the one strong light comes from;
--                              key = how many times as strong as usual
--   S.Horizon(z)               the thunderhead stands on the plain's horizon, at z
--   S.Heat(k)                  the fire's light over the whole plain, on top of the section's own, 0..1
--   S.Shock(seconds)           the frame of a blow: no colour, light against dark, for this many real seconds
--   S.Flash(k)                 lightning, 0..1: the light and the thunderhead, gone in a third of a second
--   S.Wad(i, cf, size, color)  loose cloud i (1..S.Wads) at a stage CFrame, `size` studs wide;  S.Puff the long flat ones (1..S.Puffs);  S.Clouds0() hides them all
--   S.Step(dt)                 every frame
--   S.Destroy()                the set gone, the section's sky and light back
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Client = (script.Parent :: Instance).Parent :: Instance
local LightingFx = require(Client:WaitForChild("Flight"):WaitForChild("LightingFx") :: ModuleScript) :: any
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local Toward = (require(Client:WaitForChild("Cine"):WaitForChild("BossStage") :: ModuleScript) :: any).Toward
local PickStage = require((script.Parent :: Instance):WaitForChild("PickStage", 10) :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local PI = math.pi
local function mul(c: Color3, k: number): Color3
	return Color3.new(math.min(c.R * k, 1), math.min(c.G * k, 1), math.min(c.B * k, 1))
end
-- the evening the storm comes into: one low strong light out of the section's calm colour, everything that it does not reach in deep shade
local WARM_SHADE, HEAT = RGB(112, 80, 138), RGB(255, 132, 56)
local function evening(look: { [string]: any }): { [string]: any }
	local c, s = look.calm, look.storm
	local shade = mul(c, 0.54):Lerp(WARM_SHADE, 0.45)
	return { Brightness = 3, ExposureCompensation = 0, Ambient = shade, OutdoorAmbient = shade, AtmosphereDensity = 0.3, AtmosphereColor = c:Lerp(s, 0.25), AtmosphereDecay = mul(c, 0.7):Lerp(s, 0.4) }
end
local HAZE = 1.8
local WADS, PUFFS = 20, 6
M.HIGH = 700

local loaded = false
function M.Prepare()
	if loaded then
		return
	end
	loaded = true
	task.spawn(function()
		local sky = PickStage.NewSky()
		FXKit.load({ sky })
		sky:Destroy()
		FXKit.load({ UITheme.asset("vfx_nebula"), UITheme.asset("ui_cloud_bank"), UITheme.asset("tier_storm") }) -- the storm in the pick's clouds
	end)
end

function M.New(space: CFrame, look: { [string]: any }): any
	M.Prepare()
	local STORM = look.storm :: Color3
	local HEAD, HEAD_FLASH = (look.deep :: Color3):Lerp(STORM, 0.15), (look.bolt :: Color3):Lerp(look.rift, 0.35)
	local AWAY = CFrame.new(0, 4000, 4000) -- high up behind the lens: no shot of the film looks there
	local folder = Instance.new("Folder")
	folder.Name = "FallStage"
	local S: any = { Space = space, Wads = WADS, Puffs = PUFFS }
	-- the storm's sky instead of the flight's; that one comes back with S.Destroy
	local storm = PickStage.NewSky()
	storm.Name = "StormSky"
	local homes: { Instance } = {}
	for _, s in Lighting:GetChildren() do
		if s:IsA("Sky") then
			s.Parent = nil
			table.insert(homes, s)
		end
	end
	storm.Parent = Lighting

	local function still(p: BasePart)
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.CFrame = space * AWAY
		p.Parent = folder
	end
	local src, headOff = CutsceneArt.FilmCloud("Head1") -- the thunderhead without the faces no lens sees (tools/art/film_props.py)
	local head: BasePart? = if src then src:Clone() else nil
	if head then
		head.Color = HEAD
		still(head)
	end
	local function pool(names: { string }, n: number): { { p: BasePart, w: number, size: Vector3, off: Vector3, k: number } }
		local out = {}
		for i = 1, n do
			local src, off = CutsceneArt.FilmCloud(names[(i - 1) % #names + 1])
			if src then
				local p = src:Clone()
				still(p)
				table.insert(out, { p = p, w = src.Size.X, size = src.Size, off = off, k = 1 })
			end
		end
		return out
	end
	local wads, puffs = pool({ "Wad1", "Wad2" }, WADS), pool({ "Puff1", "Puff2" }, PUFFS)
	local function loose(list: any, i: number, cf: CFrame, size: number, color: Color3?)
		local w = list[i]
		if not w then
			return
		end
		local k = size / w.w
		if math.abs(k - w.k) > 0.02 * w.k then
			w.k = k
			w.p.Size = w.size * k
		end
		if color and w.p.Color ~= color then
			w.p.Color = color
		end
		w.p.CFrame = space * cf * CFrame.new(w.off * w.k)
	end
	function S.Wad(i: number, cf: CFrame, size: number, color: Color3?)
		loose(wads, i, cf, size, color)
	end
	function S.Puff(i: number, cf: CFrame, size: number, color: Color3?)
		loose(puffs, i, cf, size, color)
	end
	function S.Clouds0()
		for _, list in { wads, puffs } do
			for _, w in list do
				w.p.CFrame = space * AWAY
			end
		end
	end
	function S.Horizon(z: number)
		if head then
			head.CFrame = space * CFrame.new(0.7 * z, -M.HIGH - 60, z) * CFrame.new(headOff)
		end
	end
	folder.Parent = workspace

	-- light and sky -------------------------------------------------------------------------------------------------------------
	local shock: ColorCorrectionEffect?, shockLeft, flash = nil, 0, 0
	function S.Eye(right: number, up: number)
		PickStage.TurnSky(storm, space, right, up)
	end
	local air = Lighting:FindFirstChildOfClass("Atmosphere") :: any
	local L: any = Lighting
	local snap = LightingFx.Capture()
	local lat, diffuse = L.GeographicLatitude, L.EnvironmentDiffuseScale -- LightingFx does not know them
	local EVENING, NIGHT = evening(look), PickStage.Light(look)
	-- the storm's sky is the same grey one in all sections: haze in the section's own colour lies before it. In the last picture, which is the pick's, it clears up
	local haze, OWN, own = if air then air.Haze else 0, STORM:Lerp(look.rift, 0.4), 0
	local base: { [string]: any }? = nil
	local heat, held, stale = 0, false, false
	local fresh = 0 -- the haze takes its colour from the sky, and a new sky needs 1.3 s to reach it: until then there is none
	function S.Light(k: number, right: number, up: number, key: number?)
		if not held then
			held = true
			LightingFx.Cancel()
			LightingFx.SuspendClockHold(true, 0)
			L.EnvironmentDiffuseScale = PickStage.DIFFUSE
		end
		local now: { [string]: any } = {}
		for n, v in EVENING do
			local w = NIGHT[n]
			now[n] = if typeof(v) == "Color3" then v:Lerp(w, k) else v + (w - v) * k
		end
		-- the hour and the latitude at which the sun stands there
		local d = space:VectorToWorldSpace(Toward(right, up))
		L.ClockTime, L.GeographicLatitude = 12 - 12 * math.asin(d.X) / PI, math.deg(math.atan2(d.Z, d.Y)) + 23.5
		now.Brightness *= key or 1
		now.Own = if k < 1 then 1 else 0
		now.OwnColor = now.AtmosphereColor:Lerp(OWN, 0.7 * math.min(k / 0.3, 1))
		base, stale = now, true
	end
	function S.Flash(k: number)
		if not FXKit.calm() then
			flash = math.max(flash, k)
		end
	end
	function S.Heat(k: number) -- the crash: warm light on everything, not only within a lamp's 60 studs
		if k ~= heat then
			heat, stale = k, true
		end
	end
	local function light(dt: number)
		local b = base
		if not b then
			return
		end
		fresh += dt
		local clear = math.clamp((fresh - 1.3) / 0.4, 0, 1)
		local f = if shock then 0 else flash -- lightning waits for the blow's own frame: both at once left nothing but white (2026-12-23)
		if not shock then
			flash = if flash < 0.02 then 0 else flash * math.exp(-dt * 8.5)
		end
		local was = own
		own = math.max(b.Own, own - dt / 1.2)
		if not stale and f <= 0 and clear == b.Clear and own == was then
			return
		end
		b.Clear, stale = clear, f > 0 -- once more when it has gone
		local function lit(c: Color3): Color3
			return c:Lerp(HEAT, 0.3 * heat):Lerp(look.bolt, 0.3 * f)
		end
		for n, v in LightingFx.Fit({ Ambient = lit(b.Ambient), OutdoorAmbient = lit(b.OutdoorAmbient) }) do
			L[n] = v
		end
		L.Brightness, L.ExposureCompensation = b.Brightness + 2 * f, b.ExposureCompensation + 0.2 * f -- (it comes from behind them as the storm's light does: their edges flare up)
		if air then
			air.Density, air.Color, air.Decay, air.Haze = b.AtmosphereDensity * clear, b.AtmosphereColor:Lerp(b.OwnColor, own), b.AtmosphereDecay, haze + HAZE * own
		end
		if head then
			head.Color = HEAD:Lerp(HEAD_FLASH, 0.85 * math.min(1, flash))
		end
	end
	function S.Shock(seconds: number)
		if FXKit.calm() then
			return
		end
		if not shock then
			local e = Instance.new("ColorCorrectionEffect")
			e.Name, e.Saturation, e.Contrast = "FallShock", -1, 0.9
			e.Parent = Lighting
			shock = e
		end
		shockLeft = seconds
	end

	function S.Step(dt: number)
		light(dt)
		if shock then
			shockLeft -= dt
			if shockLeft <= 0 then
				shock:Destroy()
				shock = nil
			end
		end
	end
	local gone = false
	function S.Destroy()
		if gone then
			return
		end
		gone = true
		if storm.Name == "StormSky" then -- else the pick has taken it over (PickStage.Sky)
			storm:Destroy()
		end
		for _, s in homes do
			s.Parent = Lighting
		end
		if held then
			LightingFx.SuspendClockHold(false, 0)
			LightingFx.TweenTo(snap, 0)
			L.GeographicLatitude, L.EnvironmentDiffuseScale = lat, diffuse
			if air then
				air.Haze = haze
			end
		end
		if shock then
			shock:Destroy()
		end
		folder:Destroy()
	end
	return S
end

return M
