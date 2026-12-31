--!strict
-- SkyMotion (client, Day 9; started by EventSky with its Sky): what makes the painted skies move.
--   sway      the skybox swings at most 18 degrees either way, about 2 degrees a second, instead of turning right round,
--             so each sky's painted hero stays near the flight axis
--   clouds    ten voxel clouds far round the camera (the corridor's own cloud meshes, 1,200 to 1,700 studs out, behind all
--             scenery), drifting slowly one way: the day skies (sections 7 and 11)
--   twinkles  soft flashing stars on a dome round the camera: the night skies (sections 4 to 6, 8, 9, Eclipse)
-- EventSky calls SetLook(name) at every sky swap. Reduced Motion: no sway, no drift, a third of the twinkles. Performance
-- Mode: every other cloud (client/PerformanceMode reads Extra). Still = true
-- eases the sway to nothing (Flight/EventArrival: its sun must stand where the next sky has it painted).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local PerfStats = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PerfStats") :: ModuleScript) :: any

local M = { Still = false }

-- cloud colour per look (multiplies the meshes' near-white tones); a look without one gets the twinkles, false = neither (its
-- painting is full of clouds)
local CLOUDS: { [string]: any } = {
	BreezeValley = false,
	RainbowCloudlands = false,
	ThunderSpire = false,
	MarsMagmaCore = Color3.fromRGB(226, 118, 86), -- Day 16: ash clouds
	MountOlympus = Color3.fromRGB(255, 232, 190), -- Day 17: golden cumulus
	ChronoSanctum = false, -- 2026-12-25: its sky has painted block clouds of its own
	StarseaLagoon = false,
	-- no FirstLight row on purpose (twinkles, as WorldTree): pearl clouds would cover the lavender halo that gives
	-- that sky its contrast
	Solar = false,
	Storm = false,
}
local MESHES = { "FlatCumulus", "LayeredDeck", "WispyRibbon" }
local COUNT = 10
local DOME = 2000 -- studs across the twinkle dome

type Cloud = { part: BasePart, a: number, w: number, r: number, y: number }
local clouds: { Cloud } = {}
local parts: { BasePart } = {}
local cfs: { CFrame } = {}
local dome: Part? = nil
local stars: ParticleEmitter? = nil
local look = ""

local function ghost(p: BasePart)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
end

local function build(folder: Folder)
	local assets = ReplicatedStorage:WaitForChild("Assets", 10)
	local props = assets and assets:WaitForChild("CorridorProps", 10)
	local rng = Random.new(9)
	for i = 1, COUNT do
		local src = props and props:FindFirstChild(MESHES[(i - 1) % #MESHES + 1])
		local mesh = src and src:FindFirstChildWhichIsA("MeshPart", true)
		if mesh then
			local p = mesh:Clone()
			p:ClearAllChildren()
			ghost(p)
			p.Name = "SkyCloud"
			p:SetAttribute("Extra", i % 2 == 0)
			p.Transparency = 0
			p.Size = mesh.Size * (rng:NextNumber(420, 820) / mesh.Size.X)
			local elev = math.rad(rng:NextNumber(9, 30))
			local dist = rng:NextNumber(1200, 1700)
			table.insert(clouds, { part = p, a = (i + rng:NextNumber(-0.3, 0.3)) / COUNT * 2 * math.pi, w = math.rad(rng:NextNumber(0.5, 1)), r = dist * math.cos(elev), y = dist * math.sin(elev) })
			table.insert(parts, p)
			table.insert(cfs, CFrame.identity)
		end
	end
	local tw = FXKit.T.twinkle
	if tw then
		local d = Instance.new("Part")
		ghost(d)
		d.Name = "SkyStars"
		d.Transparency = 1
		d.Size = Vector3.one * DOME
		stars = FXKit.emitter(d, {
			tex = tw, life = NumberRange.new(1.6, 2.8), size = FXKit.seq({ 0, 15, 0 }, 0.4), alpha = FXKit.fade(0.1, 0.3, 0.6), rate = 10,
			book = "loop", fps = NumberRange.new(8, 14), rot = NumberRange.new(0), locked = true, name = "Twinkle",
			shape = Enum.ParticleEmitterShape.Sphere, style = Enum.ParticleEmitterShapeStyle.Surface,
		})
		dome = d
		d.Parent = folder
	end
end

function M.SetLook(name: string)
	look = name
	local c = CLOUDS[name]
	for _, p in parts do
		p.Parent = if c then workspace:FindFirstChild("SkyMotion") else nil
		if c then
			p.Color = c
		end
	end
	if stars then
		stars.Enabled = c == nil
		if c then
			stars:Clear()
		end
	end
end

function M.Start(State: any, sky: Sky)
	local folder = Instance.new("Folder")
	folder.Name = "SkyMotion"
	folder.Parent = workspace
	task.spawn(function()
		build(folder)
		if look ~= "" then
			M.SetLook(look)
		end
	end)
	local swayIn, drift, swing, rate = 0, 0, 1, 0
	-- after the camera: the clouds and the dome ride with it, so a fast flight never jitters them
	RunService:BindToRenderStep("ConstellationSkyMotion", Enum.RenderPriority.Camera.Value + 3, PerfStats.Wrap("SkyMotion", function(dt: number)
		local calm = State.Settings.ReducedMotion == true
		swayIn += dt
		if swayIn >= 0.05 then
			swayIn = 0
			local t = os.clock() * 2 * math.pi
			swing = math.clamp(swing + (if M.Still then -0.03 else 0.01), 0, 1) -- 1.7 s to hang straight, 5 s to swing again
			local k = if calm then 0 else swing * swing * (3 - 2 * swing)
			sky.SkyboxOrientation = Vector3.new(1.5 * math.sin(t / 41), 14 * math.sin(t / 70) + 4 * math.sin(t / 23), 0) * k
			local want = if calm then 5 else 10 -- (26 until 2026-12-31)
			if stars and rate ~= want then -- only when it changes: Performance Mode holds it lower
				rate, stars.Rate = want, want
			end
		end
		local cam = workspace.CurrentCamera
		if not cam then
			return
		end
		local at = cam.CFrame.Position
		if CLOUDS[look] then
			if not calm then
				drift += dt
			end
			for i, c in clouds do
				local a = c.a + c.w * drift
				local dir = Vector3.new(math.cos(a), 0, math.sin(a))
				cfs[i] = CFrame.lookAlong(at + dir * c.r + Vector3.new(0, c.y, 0), dir) -- broadside to the camera
			end
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		elseif dome then
			dome.CFrame = CFrame.new(at)
		end
	end))
end

return M
