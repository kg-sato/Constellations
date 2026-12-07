--!strict
-- EventSky (client, started by CorridorVFXClient): the Major Sky Event look (REF-022 Solar, REF-023 Zeus Storm,
-- REF-024 Eclipse). While WorldEventUpdate says an event is active, the client swaps the Sky to that event's skybox
-- (painted by tools/event_sky.py: blazing sun with rays / violet storm clouds with cyan glows / black sun with a
-- magenta halo, the hero up the flight path), hides the engine sun and moon and holds an afternoon clock and the
-- event's own haze colours through LightingFx (night zones would black the skybox out, and a zone's tinted haze
-- washed it out near the horizon), behind a short exposure dip; a client-local ColorCorrectionEffect "EventTint"
-- grades the world to match. All of it goes back when the event ends. Zeus Storm adds a sky flash with a cyan
-- lightning bolt ahead every 3-8 s (both off with ReducedMotion). Apart from those two holds it never touches the
-- Lighting / Atmosphere values LightingFx tweens per zone.
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local LightingFx = require(script.Parent:WaitForChild("LightingFx"))

local EventSky = {}

local NEUTRAL = { TintColor = Color3.new(1, 1, 1), Brightness = 0, Contrast = 0, Saturation = 0 }
local LOOKS: { [string]: { [string]: any } } = {
	Solar = { TintColor = Color3.fromRGB(255, 232, 196), Brightness = 0.04, Contrast = 0.06, Saturation = 0.18 },
	Storm = { TintColor = Color3.fromRGB(235, 222, 255), Brightness = -0.1, Contrast = 0.2, Saturation = 0.1 },
	Eclipse = { TintColor = Color3.fromRGB(210, 170, 255), Brightness = -0.16, Contrast = 0.18, Saturation = 0.1 },
}
-- haze colours matched to each skybox's horizon (tools/event_sky.py ramps)
local ATMO: { [string]: { [string]: Color3 } } = {
	Solar = { AtmosphereColor = Color3.fromRGB(255, 214, 150), AtmosphereDecay = Color3.fromRGB(255, 170, 90) },
	Storm = { AtmosphereColor = Color3.fromRGB(120, 70, 190), AtmosphereDecay = Color3.fromRGB(80, 40, 150) },
	Eclipse = { AtmosphereColor = Color3.fromRGB(220, 100, 210), AtmosphereDecay = Color3.fromRGB(150, 50, 190) },
}
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
-- uploaded 2026-12-07 (Image ids, logged in docs/OVERNIGHT_BUILD_LOG.md); order Bk Dn Ft Lf Rt Up
local SKYBOX: { [string]: { string } } = {
	Solar = { "131150643605330", "84071705730915", "109976346389450", "74441642516818", "138308241147035", "122971469614446" },
	Storm = { "108504019457503", "106810568576776", "70636106294864", "72583730545875", "134591947438375", "136558372701847" },
	Eclipse = { "115669587964554", "90527184439426", "84250311844622", "115072716388701", "114268427574682", "75065248574760" },
}
local DIP = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local RISE = TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
local BOLT = Color3.fromRGB(150, 236, 255)
local EVENT_CLOCK = 14 -- the engine darkens a custom skybox at night, so events hold an afternoon clock

-- one zig-zag cyan bolt from high above to below the camera, somewhere ahead; flickers twice and goes
local function bolt(folder: Instance)
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local look = cam.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 0.1 then flat.Unit else Vector3.new(0, 0, -1)
	local right = flat:Cross(Vector3.yAxis)
	local base = cam.CFrame.Position + flat * (260 + math.random() * 180) + right * (math.random() * 2 - 1) * 200
	local parts: { BasePart } = {}
	local function segment(a: Vector3, b: Vector3, w: number)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material = Enum.Material.Neon
		p.Color = BOLT
		p.Size = Vector3.new(w, w, (b - a).Magnitude + w * 0.5)
		p.CFrame = CFrame.lookAt((a + b) / 2, b)
		p.Parent = folder
		table.insert(parts, p)
	end
	local function strike(from: Vector3, steps: number, len: number, w: number, branches: number)
		local a = from
		for i = 1, steps do
			local b = a + Vector3.new((math.random() * 2 - 1) * len * 0.6, -len, (math.random() * 2 - 1) * len * 0.6)
			segment(a, b, w)
			if branches > 0 and i > 1 and math.random() < 0.3 then
				branches -= 1
				strike(b, 4, len * 0.6, w * 0.55, 0)
			end
			a = b
		end
	end
	strike(base + Vector3.new(0, 260, 0), 10, 30, 3.2, 2)
	task.spawn(function()
		task.wait(0.12)
		for _, p in parts do
			p.Transparency = 1
		end
		task.wait(0.06)
		for _, p in parts do
			p.Transparency = 0
		end
		task.wait(0.1)
		for _, p in parts do
			p:Destroy()
		end
	end)
end

function EventSky.Start(State: any)
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "EventTint"
	for k, v in NEUTRAL do
		(cc :: any)[k] = v
	end
	cc.Parent = Lighting

	-- the place's own sky, restored when an event ends
	local sky = Lighting:FindFirstChildOfClass("Sky")
	local home: { [string]: any } = {}
	if sky then
		for _, f in FACES do
			home[f] = (sky :: any)["Skybox" .. f]
		end
		home.CelestialBodiesShown = sky.CelestialBodiesShown
	end
	local function setSky(name: string?)
		if not sky then
			return
		end
		local ids = if name then SKYBOX[name] else nil
		for i, f in FACES do
			(sky :: any)["Skybox" .. f] = if ids then "rbxassetid://" .. ids[i] else home[f]
		end
		sky.CelestialBodiesShown = if ids then false else home.CelestialBodiesShown
	end

	local current: string? = nil
	local token = 0
	local bolts = Instance.new("Folder")
	bolts.Name = "EventSkyBolts"
	local function flashes(myToken: number)
		while token == myToken do
			task.wait(3 + math.random() * 5)
			if token ~= myToken then
				break
			end
			if State.Settings.ReducedMotion ~= true then
				local base = LOOKS.Storm.Brightness
				cc.Brightness = base + 0.22
				TweenService:Create(cc, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = base }):Play()
				local cam = workspace.CurrentCamera
				if cam then
					bolts.Parent = cam
					bolt(bolts)
					if math.random() < 0.45 then -- a second strike now and then, like REF-023
						task.delay(0.08, bolt, bolts)
					end
				end
			end
		end
	end

	State.Signals.WorldEvent:Connect(function(ev: any)
		local active = if type(ev) == "table" and type(ev.activeEvent) == "string" and LOOKS[ev.activeEvent] then ev.activeEvent else nil
		if active == current then
			return
		end
		current = active
		token += 1
		local myToken = token
		-- dip the exposure, swap the sky while it is dark, then rise into the new grade
		local dip = TweenService:Create(cc, DIP, { Brightness = -0.45 })
		dip.Completed:Connect(function()
			if token ~= myToken then
				return
			end
			setSky(active)
			LightingFx.HoldClock(if active then EVENT_CLOCK else nil, 0)
			LightingFx.HoldAtmosphere(if active then ATMO[active] else nil, 0)
			TweenService:Create(cc, RISE, if active then LOOKS[active] else NEUTRAL):Play()
			if active == "Storm" then
				task.delay(RISE.Time, flashes, myToken)
			end
		end)
		dip:Play()
	end)
end

return EventSky
