--!strict
-- EventSky (client, started by CorridorVFXClient): the Major Sky Event look (REF-022 Solar, REF-023 Zeus Storm,
-- REF-024 Eclipse). While WorldEventUpdate says an event is active, the client swaps the Sky to that event's skybox
-- (painted by tools/event_sky.py: golden-hour sun with soft rays and sunlit horizon clouds / layered violet storm
-- banks with a cyan-violet rim / a low black sun with a magenta halo over a glowing horizon nebula ring), hides the engine sun and moon and holds an afternoon clock and the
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
	Solar = { TintColor = Color3.fromRGB(255, 240, 216), Brightness = 0.03, Contrast = 0.05, Saturation = 0.08 },
	Storm = { TintColor = Color3.fromRGB(235, 222, 255), Brightness = -0.1, Contrast = 0.2, Saturation = 0.1 },
	Eclipse = { TintColor = Color3.fromRGB(210, 170, 255), Brightness = -0.16, Contrast = 0.18, Saturation = 0.1 },
}
-- haze colours matched to each skybox's horizon (tools/event_sky.py ramps); Eclipse also thins the haze so its
-- horizon nebula ring and the low black sun read from the hub floor
local ATMO: { [string]: { [string]: Color3 } } = {
	Solar = { AtmosphereColor = Color3.fromRGB(255, 232, 196), AtmosphereDecay = Color3.fromRGB(250, 210, 160) },
	Storm = { AtmosphereColor = Color3.fromRGB(120, 70, 190), AtmosphereDecay = Color3.fromRGB(80, 40, 150) },
	Eclipse = { AtmosphereColor = Color3.fromRGB(215, 110, 215), AtmosphereDecay = Color3.fromRGB(140, 60, 190), AtmosphereDensity = 0.12 },
}
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
-- v4 faces (Day 2 P6, tools/event_sky.py; Image ids logged in assets/uploads.json); order Bk Dn Ft Lf Rt Up
local SKYBOX: { [string]: { string } } = {
	Solar = { "94149388185330", "121199774779872", "107229341562580", "120749914763851", "75278471763641", "133378650538285" },
	Storm = { "100228987925045", "123419162981606", "109084876947922", "114979299451824", "133654555825456", "97490719205390" },
	Eclipse = { "133351897625496", "107980100849838", "135375991465999", "91716158120051", "94867739342897", "115765755289187" },
}
local DIP = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local RISE = TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
local BOLT = Color3.fromRGB(150, 236, 255)
local EVENT_CLOCK = 14 -- the engine darkens a custom skybox at night, so events hold an afternoon clock

-- one thin branched cyan bolt from high above to below the camera, somewhere ahead: a jagged trunk of short segments,
-- forks that fork again, a faint glow sleeve on the trunk; flickers twice and goes (Day 2 P6: was one thick zig-zag)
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
	local keep: { number } = {}
	local function segment(a: Vector3, b: Vector3, w: number, transparency: number)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material = Enum.Material.Neon
		p.Color = BOLT
		p.Transparency = transparency
		p.Size = Vector3.new(w, w, (b - a).Magnitude + w * 0.5)
		p.CFrame = CFrame.lookAt((a + b) / 2, b)
		p.Parent = folder
		table.insert(parts, p)
		table.insert(keep, transparency)
	end
	local function strike(from: Vector3, steps: number, len: number, w: number, forks: number, sleeve: boolean)
		local a = from
		for i = 1, steps do
			local b = a + Vector3.new((math.random() * 2 - 1) * len * 0.75, -len * (0.6 + 0.5 * math.random()), (math.random() * 2 - 1) * len * 0.75)
			segment(a, b, w, 0)
			if sleeve then
				segment(a, b, w * 2.6, 0.88)
			end
			if forks > 0 and i > 1 and i < steps - 1 and math.random() < 0.35 then
				strike(b, 4 + math.random(0, 3), len * 0.65, w * 0.6, forks - 2, false)
			end
			a = b
		end
	end
	strike(base + Vector3.new(0, 260, 0), 16, 17, 1.1, 4, true)
	task.spawn(function()
		task.wait(0.12)
		for _, p in parts do
			p.Transparency = 1
		end
		task.wait(0.06)
		for i, p in parts do
			p.Transparency = keep[i]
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
