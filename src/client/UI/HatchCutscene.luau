--!strict
-- HatchCutscene: the egg hatch played by EggScreen.OnHatch. A full-screen overlay on ScreenGui "Hatch" (DisplayOrder 45:
-- over the Screens modal, under the RevealUI card): the screen dims, the section's voxel egg (Assets.Eggs.Egg_<zone>)
-- pops in and rocks harder and harder (1.1 s, 2 s when a Legendary+ is inside), a white crack flash, then each pet
-- pops out over a spinning sunburst in its rarity colour while the caller shows its card. All motion is camera
-- distance and yaw inside one ViewportFrame, so the world camera is untouched. ReducedMotion: no rocking, flash or
-- spin; fades only. Scale-only UI.
--   Play(zoneId, pets, hooks { Crack: () -> (), Card: (pet, i, n) -> (), Seconds: number, Reduced: boolean })
--       yields until finished or superseded by a newer Play; returns false when superseded.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig")) :: any

local M = {}

local RAYS = 12
local PITCH = math.rad(-10)
local YAW0 = math.pi - 0.45 -- models face -Z; the camera looks at their front, a little from the side
local FOV = 30

type Hooks = { Crack: (() -> ())?, Card: ((pet: any, i: number, n: number) -> ())?, Seconds: number?, Reduced: boolean? }

local gui: ScreenGui? = nil
local el: { [string]: any } = {}
local token = 0

local function frame(parent: Instance, name: string, color: Color3, transparency: number): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.BackgroundColor3 = color
	f.BackgroundTransparency = transparency
	f.BorderSizePixel = 0
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = UDim2.fromScale(1, 1)
	f.Parent = parent
	return f
end

local function mount(): ScreenGui
	if gui and gui.Parent then
		return gui
	end
	local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
	local g = Instance.new("ScreenGui")
	g.Name = "Hatch"
	g.ResetOnSpawn = false
	g.IgnoreGuiInset = true
	g.DisplayOrder = 45
	g.Enabled = false
	el.Back = frame(g, "Backdrop", Color3.fromRGB(10, 8, 24), 1)
	local burst = frame(g, "Burst", Color3.new(1, 1, 1), 1)
	burst.Position = UDim2.fromScale(0.5, 0.4)
	burst.Size = UDim2.fromScale(1.25, 1.25)
	burst.SizeConstraint = Enum.SizeConstraint.RelativeYY
	el.Burst = burst
	el.Rays = {}
	for i = 1, RAYS do
		local r = frame(burst, "Ray" .. i, Color3.new(1, 1, 1), 0.15)
		r.Size = UDim2.fromScale(0.07, 1)
		r.Rotation = (i - 1) * 180 / RAYS
		local grad = Instance.new("UIGradient")
		grad.Rotation = 90
		grad.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.3, 0.75),
			NumberSequenceKeypoint.new(0.5, 0.2),
			NumberSequenceKeypoint.new(0.7, 0.75),
			NumberSequenceKeypoint.new(1, 1),
		})
		grad.Parent = r
		el.Rays[i] = r
	end
	local glow = frame(burst, "Glow", Color3.new(1, 1, 1), 0.35)
	glow.Size = UDim2.fromScale(0.36, 0.36)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = glow
	el.Glow = glow
	local vf = Instance.new("ViewportFrame")
	vf.Name = "View"
	vf.AnchorPoint = Vector2.new(0.5, 0.5)
	vf.Position = UDim2.fromScale(0.5, 0.4)
	vf.Size = UDim2.fromScale(0.56, 0.56)
	vf.SizeConstraint = Enum.SizeConstraint.RelativeYY
	vf.BackgroundTransparency = 1
	vf.Ambient = Color3.fromRGB(200, 200, 215)
	vf.LightColor = Color3.new(1, 1, 1)
	vf.LightDirection = Vector3.new(-0.4, -1, -0.6)
	vf.Parent = g
	local cam = Instance.new("Camera")
	cam.FieldOfView = FOV
	cam.Parent = vf
	vf.CurrentCamera = cam
	el.View, el.Cam = vf, cam
	el.Flash = frame(g, "Flash", Color3.new(1, 1, 1), 1)
	g.Parent = pg
	gui = g
	return g
end

-- model at the origin; returns the camera aim point and the distance that fits it at scale 1
local function fit(model: Model): (Vector3, number)
	model:PivotTo(CFrame.new())
	local cf, size = model:GetBoundingBox()
	local radius = math.max(0.5, size.Magnitude * 0.5)
	return cf.Position, radius / math.sin(math.rad(FOV / 2)) * 1.02
end

local function aim(centre: Vector3, dist: number, yaw: number)
	(el.Cam :: Camera).CFrame = CFrame.new(centre) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(PITCH, 0, 0) * CFrame.new(0, 0, dist)
end

-- 0 -> 1.15 -> 1 overshoot pop over u in [0, 1]
local function pop(u: number): number
	if u >= 1 then
		return 1
	end
	return if u < 0.6 then 1.15 * (u / 0.6) ^ 0.7 else 1.15 - 0.15 * ((u - 0.6) / 0.4)
end

local function setBurst(color: Color3, visible: number)
	for _, r in el.Rays do
		r.BackgroundColor3 = color
		r.BackgroundTransparency = 0.15 + 0.85 * (1 - visible)
	end
	el.Glow.BackgroundColor3 = color:Lerp(Color3.new(1, 1, 1), 0.5)
	el.Glow.BackgroundTransparency = 0.35 + 0.65 * (1 - visible)
end

local function clearView()
	for _, c in (el.View :: ViewportFrame):GetChildren() do
		if c:IsA("Model") or c:IsA("BasePart") then
			c:Destroy()
		end
	end
end

-- runs fn(t, dt) every frame for `seconds`; false when superseded
local function run(tok: number, seconds: number, fn: (t: number, dt: number) -> ()): boolean
	local t = 0
	while t < seconds do
		if token ~= tok then
			return false
		end
		local dt = RunService.RenderStepped:Wait()
		t += dt
		fn(math.min(t, seconds), dt)
	end
	return token == tok
end

local function flash(tok: number, reduced: boolean, peak: number)
	if reduced then
		return
	end
	task.spawn(function()
		run(tok, 0.35, function(t: number)
			el.Flash.BackgroundTransparency = peak + (1 - peak) * (t / 0.35)
		end)
		el.Flash.BackgroundTransparency = 1
	end)
end

local function petModel(pet: any): Model?
	local pvc = Players.LocalPlayer:FindFirstChild("PlayerScripts")
	pvc = pvc and pvc:FindFirstChild("PetVisualController")
	if not pvc or not pvc:IsA("ModuleScript") then
		return nil
	end
	local ok, mod = pcall(require, pvc)
	if not ok or type(mod) ~= "table" or type((mod :: any).BuildPetModel) ~= "function" then
		return nil
	end
	local ok2, m = pcall((mod :: any).BuildPetModel, tostring(pet.SpeciesId), 1, if type(pet.MutMod) == "string" then pet.MutMod else "None", true)
	return if ok2 and typeof(m) == "Instance" and m:IsA("Model") then m else nil
end

function M.Stop()
	token += 1
	if gui then
		gui.Enabled = false
		clearView()
	end
end

function M.Play(zoneId: number, pets: { any }, hooks: Hooks): boolean
	token += 1
	local tok = token
	local g = mount()
	clearView()
	g.Enabled = true
	local reduced = hooks.Reduced == true
	local seconds = hooks.Seconds or 2.4
	local topTier = 1
	for _, p in pets do
		local r = PetsConfig.Rarities[p.Rarity]
		topTier = math.max(topTier, if r then r.Tier else 1)
	end
	local big = topTier >= 5
	el.Back.BackgroundTransparency = 1
	el.Flash.BackgroundTransparency = 1
	setBurst(Color3.new(1, 1, 1), 0)

	-- the egg: pop in, then rock harder and faster until it cracks
	local eggs = ReplicatedStorage:FindFirstChild("Assets")
	eggs = eggs and eggs:FindFirstChild("Eggs")
	local src = eggs and eggs:FindFirstChild("Egg_" .. tostring(zoneId))
	local shakeT = if big then 2.0 else 1.1
	local dim = if big then 0.2 else 0.4
	if src and src:IsA("Model") then
		local egg = src:Clone()
		local centre, dist = fit(egg)
		egg.Parent = el.View
		if not run(tok, shakeT, function(t: number)
			el.Back.BackgroundTransparency = 1 - (1 - dim) * math.min(1, t / 0.25)
			local k = t / shakeT
			local rock = if reduced then 0 else (0.05 + 0.3 * k * k) * math.sin(t * (14 + 16 * k))
			local hop = if reduced then 0 else math.max(0, math.sin(t * 9)) * 0.15 * k
			egg:PivotTo(CFrame.new(0, hop, 0) * CFrame.Angles(0, 0, rock))
			aim(centre, dist / math.max(0.05, pop(math.min(1, t / 0.3))), YAW0)
		end) then
			return false
		end
		egg:Destroy()
	elseif not run(tok, 0.4, function(t: number)
		el.Back.BackgroundTransparency = 1 - (1 - dim) * math.min(1, t / 0.25)
	end) then
		return false
	end
	if hooks.Crack then
		task.spawn(hooks.Crack)
	end
	flash(tok, reduced, 0)

	-- each pet pops out over its rarity sunburst
	local n = #pets
	local last = Color3.new(1, 1, 1)
	for i, pet in pets do
		local r = PetsConfig.Rarities[pet.Rarity] or PetsConfig.Rarities.Common
		last = r.Color
		local model = petModel(pet)
		local centre, dist = Vector3.zero, 10
		if model then
			centre, dist = fit(model)
			model.Parent = el.View
		end
		if i > 1 then
			flash(tok, reduced, 0.5)
		end
		if hooks.Card then
			task.spawn(hooks.Card, pet, i, n)
		end
		local spin = if r.Tier >= 5 then 50 else 25
		local hold = seconds + (if r.Tier >= 5 then 1 else 0)
		if not run(tok, hold, function(t: number)
			local u = math.min(1, t / 0.42)
			setBurst(r.Color, math.min(1, t / 0.25))
			if not reduced then
				for k, ray in el.Rays do
					ray.Rotation = (k - 1) * 180 / RAYS + t * spin
				end
			end
			aim(centre, dist / math.max(0.05, pop(u)), YAW0 + (if reduced then 0 else t * 0.5))
		end) then
			return false
		end
		if model then
			model:Destroy()
		end
	end

	-- fade out
	if not run(tok, 0.25, function(t: number)
		local k = t / 0.25
		el.Back.BackgroundTransparency = 1 - (1 - dim) * (1 - k)
		setBurst(last, 1 - k)
	end) then
		return false
	end
	g.Enabled = false
	clearView()
	return true
end

return M
