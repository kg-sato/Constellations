--!strict
-- RevealStage: the built set a Legendary+ reveal cuts to (References/E_Cutscenes_VFX). One set per reveal tier, built
-- client-side from smooth parts (no voxel blocks), cached and shown far behind the hub; PetVFX.Play still draws the
-- tier's beam, rays, orbit or halo on top.
--   GoldBeam  (Legendary 3.0 s, REF-157): golden sky cathedral - round marble dais, a gold arch on marble pillars
--             crowned with a glowing star emblem, translucent cyan crystal spires behind, a fan of rainbow / gold sky
--             rays far behind (never in front of the pet, so bloom cannot wash its face out), sculpted cumulus clouds.
--   DarkOrbit (Mythic 5.0 s, REF-159): moonlit rune sanctuary - dark round dais, counter-spinning magenta / cyan rune
--             rings, six dark columns with crystal tops, glowing crystal lanterns lining the approach, a big moon,
--             pulsing triple shockwave spheres.
--   Blackout  (Secret 7.5 s, REF-161/162): crystal void - a faceted crystal orb around the pet between two prismatic
--             crystal clusters and cloud banks. Three beats: (a) the orb breathes, its facets part and electric-cyan
--             light leaks through the widening seams; (b) at CrackTime it shatters in a gold / prismatic shockwave;
--             (c) the cloud banks part and rainbow sky beams rise behind the lit pet. ReducedMotion: no shake, no flash.
-- Show(tier, seconds, reduced) -> CFrame (the pet's floor spot, facing +Z = the cutscene camera side) or nil.
-- Fit(model) after the pet stands on the spot: builds the 3-point light rig from the pet's real (final-scale) bounding
-- box - key from the camera side above, coloured rim behind, fill up from the dais - and, for Blackout, sizes the orb
-- around it and starts the three beats. CrackTime(seconds) -> when the orb shatters. Hide() parks the set.
-- Every part is anchored, non-colliding and not queryable.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local okVfx, PetVFX = pcall(require, (script.Parent :: Instance):WaitForChild("PetVFX", 5) :: ModuleScript)
local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript)
end)

local M = {}

local ORIGIN = Vector3.new(0, 600, 3200) -- behind the hub (+Z), away from the corridor (-Z) and the plots
local WHITE = Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 196, 40)
local MARBLE = Color3.fromRGB(246, 242, 252)
local CYAN = Color3.fromRGB(80, 230, 255)
local MAG = Color3.fromRGB(255, 64, 200)
local CRACK_AT = 0.45 -- share of the Secret beat before the orb shatters

-- per tier: key, rim, fill light colours of the 3-point rig
local RIG: { [string]: { Color3 } } = {
	GoldBeam = { Color3.fromRGB(255, 246, 226), Color3.fromRGB(255, 200, 90), Color3.fromRGB(200, 226, 255) },
	DarkOrbit = { Color3.fromRGB(240, 232, 255), MAG, Color3.fromRGB(120, 210, 255) },
	Blackout = { Color3.fromRGB(255, 248, 236), CYAN, Color3.fromRGB(255, 210, 150) },
}
-- rig brightness per tier: the Secret pet's cream armour bloomed to white under the full rig in the bright void
local RIG_POWER: { [string]: number } = { Blackout = 0.65 }

type Anim = (t: number, dt: number) -> ()
type Set = { model: Model, spot: CFrame, anim: Anim? }

local sets: { [string]: Set } = {}
local current: Set? = nil
local currentTier = ""
local conn: RBXScriptConnection? = nil
local clock = 0
local showSeconds = 3
local showReduced = false
local fitAnim: Anim? = nil

local function asset(name: string): string?
	return if okIds and type(UIAssetIds) == "table" then UIAssetIds[name] else nil
end

-- pets face their LookVector (-Z of the mesh), so the spot looks toward +Z, the cutscene camera's side
local function facing(cf: CFrame): CFrame
	return CFrame.lookAt(cf.Position, cf.Position + Vector3.zAxis)
end

local function part(parent: Instance, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- ellipsoid (SpecialMesh sphere follows the part size)
local function puff(parent: Instance, cf: CFrame, size: Vector3, color: Color3): Part
	local p = part(parent, size, cf, color)
	local m = Instance.new("SpecialMesh")
	m.MeshType = Enum.MeshType.Sphere
	m.Parent = p
	return p
end

-- sculpted cumulus: a flat base of wide puffs and a few domes on top
local function cloud(parent: Instance, o: CFrame, w: number, rng: Random)
	for i = 1, 6 do
		local a = (i / 6) * math.pi * 2 + rng:NextNumber(-0.3, 0.3)
		local r = w * rng:NextNumber(0.15, 0.38)
		local s = w * rng:NextNumber(0.38, 0.55)
		local tone = WHITE:Lerp(Color3.fromRGB(212, 224, 255), rng:NextNumber(0.05, 0.4))
		puff(parent, o * CFrame.new(math.cos(a) * r, s * 0.1, math.sin(a) * r * 0.55), Vector3.new(s, s * 0.55, s * 0.8), tone)
	end
	for _ = 1, 3 do
		local s = w * rng:NextNumber(0.42, 0.62)
		puff(parent, o * CFrame.new(rng:NextNumber(-0.25, 0.25) * w, s * 0.32, rng:NextNumber(-0.1, 0.1) * w), Vector3.new(s, s * 0.82, s * 0.78), WHITE)
	end
end

-- round stepped dais (cylinders standing up); returns the top height
local function dais(parent: Instance, o: CFrame, tiers: { { number } }, colors: { Color3 }, material: Enum.Material?): number
	local y = 0
	for i, t in tiers do
		local w, h = t[1], t[2]
		part(parent, Vector3.new(h, w, w), o * CFrame.new(0, y + h / 2, 0) * CFrame.Angles(0, 0, math.pi / 2), colors[i], material, Enum.PartType.Cylinder)
		y += h
	end
	return y
end

-- pointed crystal: a diamond-section prism with a vertex-up cube tip; base = the foot (may lean)
local function spire(parent: Instance, base: CFrame, w: number, h: number, color: Color3, glass: boolean): Part
	local mat = if glass then Enum.Material.Glass else Enum.Material.Neon
	local body = part(parent, Vector3.new(w, h, w), base * CFrame.new(0, h / 2, 0) * CFrame.Angles(0, math.rad(45), 0), color, mat)
	local t = w * 0.72
	local tip = part(parent, Vector3.new(t, t, t), base * CFrame.new(0, h - t * 0.12, 0) * CFrame.Angles(0, math.rad(45), 0) * CFrame.Angles(math.rad(35.264), 0, math.rad(45)), color, mat)
	if glass then
		body.Transparency = 0.3
		tip.Transparency = 0.3
		-- a thin bright core so the glass glows instead of reading as grey plastic
		part(parent, Vector3.new(w * 0.25, h * 0.85, w * 0.25), base * CFrame.new(0, h * 0.45, 0), color:Lerp(WHITE, 0.5), Enum.Material.Neon).Transparency = 0.35
	end
	return body
end

local function lamp(parent: Instance, pos: Vector3, look: Vector3, color: Color3, brightness: number, range: number, angle: number)
	local p = part(parent, Vector3.new(0.2, 0.2, 0.2), CFrame.lookAt(pos, look), WHITE)
	p.Transparency = 1
	local l = Instance.new("SpotLight")
	l.Face = Enum.NormalId.Front
	l.Color = color
	l.Brightness = brightness
	l.Range = math.min(60, range)
	l.Angle = angle
	l.Shadows = false
	l.Parent = p
end

local function glowBillboard(parent: BasePart, image: string?, color: Color3, size: number)
	if not image then
		return
	end
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromScale(size, size)
	bb.LightInfluence = 0
	bb.AlwaysOnTop = false
	bb.Parent = parent
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromScale(1, 1)
	img.Image = image
	img.ImageColor3 = color
	img.Parent = bb
end

------------------------------------------------------------------------------------------------ Legendary: sky cathedral
local function buildGold(): Set
	local model = Instance.new("Model")
	model.Name = "RevealStage_GoldBeam"
	local o = CFrame.new(ORIGIN)
	local rng = Random.new(157)
	local top = dais(model, o, { { 30, 1.2 }, { 21, 1 }, { 12, 0.6 } }, { MARBLE, Color3.fromRGB(230, 224, 242), Color3.fromRGB(232, 186, 80) })
	-- gold rims on the dais steps
	for _, t in { { 30.4, 0.3, 1.05 }, { 21.4, 0.3, 2.05 } } do
		part(model, Vector3.new(t[2], t[1], t[1]), o * CFrame.new(0, t[3], 0) * CFrame.Angles(0, 0, math.pi / 2), GOLD, Enum.Material.SmoothPlastic, Enum.PartType.Cylinder)
	end
	-- the arch behind the pet: marble pillars with gold bands and capitals, a gold semicircle, a star emblem on top
	local gz, r, h = -8, 9, 13
	for _, x in { -r, r } do
		part(model, Vector3.new(3.4, 1.2, 3.4), o * CFrame.new(x, 0.6, gz), MARBLE)
		part(model, Vector3.new(h, 2.3, 2.3), o * CFrame.new(x, 1.2 + h / 2, gz) * CFrame.Angles(0, 0, math.pi / 2), MARBLE, nil, Enum.PartType.Cylinder)
		for _, y in { 1.6, 1.2 + h * 0.5, 1.2 + h - 0.4 } do
			part(model, Vector3.new(0.5, 2.7, 2.7), o * CFrame.new(x, y, gz) * CFrame.Angles(0, 0, math.pi / 2), GOLD, nil, Enum.PartType.Cylinder)
		end
		part(model, Vector3.new(3.4, 1, 3.4), o * CFrame.new(x, 1.2 + h + 0.5, gz), GOLD)
	end
	local cy = 1.2 + h + 1
	local n = 14
	for i = 0, n - 1 do
		local mid = math.pi * (i + 0.5) / n
		local function seg(rad: number, thick: number, depth: number, color: Color3)
			local len = 2 * rad * math.sin(math.pi / (2 * n)) * 1.12
			part(model, Vector3.new(len, thick, depth), o * CFrame.new(math.cos(mid) * rad, cy + math.sin(mid) * rad, gz) * CFrame.Angles(0, 0, mid - math.pi / 2), color)
		end
		seg(r + 0.3, 1.5, 2.6, GOLD)
		seg(r - 0.9, 0.9, 2.2, MARBLE)
	end
	-- star emblem: two crossed squares (8-point star) in gold neon, a white core, a gold ring, a star glow sprite
	local sc = o * CFrame.new(0, cy + r + 2.2, gz + 0.6)
	for _, a in { 0, 45 } do
		part(model, Vector3.new(2.6, 2.6, 0.5), sc * CFrame.Angles(0, 0, math.rad(a)), Color3.fromRGB(255, 214, 90), Enum.Material.Neon)
	end
	local core = part(model, Vector3.new(1.2, 1.2, 1.2), sc * CFrame.new(0, 0, 0.3), WHITE, Enum.Material.Neon, Enum.PartType.Ball)
	glowBillboard(core, asset("vfx_star4"), Color3.fromRGB(255, 226, 140), 14)
	for i = 1, 16 do
		local a = (i / 16) * math.pi * 2
		part(model, Vector3.new(0.9, 0.3, 0.3), sc * CFrame.Angles(0, 0, a) * CFrame.new(0, 2.6, 0), GOLD)
	end
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 220, 140)
	light.Brightness = 2
	light.Range = 18
	light.Parent = core
	-- translucent cyan crystal spires erupting behind the arch
	for _, c in { { -15, -16, 2.6, 22, 0.2 }, { -9.5, -22, 2.2, 28, 0.08 }, { 10, -21, 2.4, 30, -0.1 }, { 16, -15, 2.8, 20, -0.22 }, { -22, -20, 2, 15, 0.3 }, { 23, -19, 2, 16, -0.3 }, { 3, -27, 1.8, 24, -0.05 } } do
		spire(model, o * CFrame.new(c[1], -2, c[2]) * CFrame.Angles(0, 0, c[5]), c[3], c[4], Color3.fromRGB(130, 220, 255), true)
	end
	-- sky rays far behind: a fan of long thin rays alternating gold and pastel rainbow (behind the pet, never on it)
	local rays = Instance.new("Model")
	rays.Name = "SkyRays"
	rays.Parent = model
	local rc = o * CFrame.new(0, cy + r, -44)
	local tones = { GOLD, Color3.fromRGB(255, 150, 210), Color3.fromRGB(255, 236, 140), Color3.fromRGB(130, 220, 255), Color3.fromRGB(200, 160, 255) }
	for i = 0, 12 do
		local a = math.rad(8 + i * 13.6)
		local p = part(rays, Vector3.new(110, 2.4 + (i % 2) * 2.4, 0.3), rc * CFrame.Angles(0, 0, a) * CFrame.new(55, 0, 0), tones[i % #tones + 1], Enum.Material.Neon)
		p.Transparency = 0.72
	end
	-- sculpted cumulus around the dais and below the set
	for i = 1, 9 do
		local a = (i / 9) * math.pi * 2 + rng:NextNumber(-0.2, 0.2)
		local rr = rng:NextNumber(17, 24)
		cloud(model, o * CFrame.new(math.cos(a) * rr, rng:NextNumber(-3, 0), math.sin(a) * rr), rng:NextNumber(7, 11), rng)
	end
	for _ = 1, 6 do
		cloud(model, o * CFrame.new(rng:NextNumber(-60, 60), rng:NextNumber(-18, -8), rng:NextNumber(-70, -20)), rng:NextNumber(14, 22), rng)
	end
	local raysPivot = rays:GetPivot()
	local anim: Anim = function(t: number, _dt: number)
		rays:PivotTo(rc * CFrame.Angles(0, 0, math.sin(t * 0.5) * 0.04) * rc:ToObjectSpace(raysPivot))
	end
	return { model = model, spot = facing(o * CFrame.new(0, top, 0)), anim = anim }
end

------------------------------------------------------------------------------------------------ Mythic: rune sanctuary
local function ringBlocks(parent: Instance, centre: CFrame, radius: number, n: number, size: Vector3, color: Color3)
	for i = 1, n do
		local a = (i / n) * math.pi * 2
		part(parent, size, centre * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -radius), color, Enum.Material.Neon)
	end
end

local function prop(parent: Instance, name: string, at: CFrame, scale: number, tint: Color3?): Model?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	local src = props and props:FindFirstChild(name)
	if not src or not src:IsA("Model") then
		return nil
	end
	local m = src:Clone()
	m:ScaleTo(m:GetScale() * scale)
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = false
			if tint and d:IsA("MeshPart") then
				d.Color = tint
			end
		end
	end
	local cf, size = m:GetBoundingBox()
	local bottom = cf.Position - Vector3.new(0, size.Y / 2, 0)
	m:PivotTo(at * CFrame.new(m:GetPivot().Position - bottom))
	m.Parent = parent
	return m
end

local function buildDark(): Set
	local model = Instance.new("Model")
	model.Name = "RevealStage_DarkOrbit"
	local o = CFrame.new(ORIGIN)
	local rng = Random.new(159)
	local top = dais(model, o, { { 36, 1 }, { 25, 1 } }, { Color3.fromRGB(34, 28, 52), Color3.fromRGB(52, 42, 78) })
	-- rune circle (REF-159): outer magenta ring, inner cyan ring, spokes and rune marks; outer and inner spin opposite
	local outer = Instance.new("Model")
	outer.Name = "RuneOuter"
	outer.Parent = model
	local inner = Instance.new("Model")
	inner.Name = "RuneInner"
	inner.Parent = model
	local c0 = o * CFrame.new(0, top + 0.06, 0)
	ringBlocks(outer, c0, 10.5, 40, Vector3.new(1.7, 0.12, 0.35), MAG)
	ringBlocks(outer, c0, 9.2, 36, Vector3.new(1.5, 0.12, 0.2), MAG)
	for i = 1, 8 do
		local a = (i / 8) * math.pi * 2
		part(outer, Vector3.new(0.9, 0.14, 0.9), c0 * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -9.85) * CFrame.Angles(0, math.rad(45), 0), WHITE, Enum.Material.Neon)
	end
	ringBlocks(inner, c0, 6.2, 28, Vector3.new(1.3, 0.12, 0.3), CYAN)
	for i = 1, 6 do
		local a = (i / 6) * math.pi * 2
		part(inner, Vector3.new(0.25, 0.12, 3.4), c0 * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -4.2), CYAN, Enum.Material.Neon)
	end
	part(inner, Vector3.new(3.4, 0.12, 3.4), c0 * CFrame.Angles(0, math.rad(45), 0), Color3.fromRGB(120, 60, 200), Enum.Material.Neon)
	-- six dark columns with crystal tops in a half ring behind and beside the pet (the camera side stays open)
	for i = 1, 6 do
		local a = math.pi / 2 + (i - 0.5) / 6 * math.pi
		local at = o * CFrame.new(math.sin(a) * 15.5, 2, math.cos(a) * 15.5)
		prop(model, "RomanColumn", at, 0.34, Color3.fromRGB(90, 70, 140))
		spire(model, at * CFrame.new(0, 64.1 * 0.34 + 1.4, 0), 1.6, 4.5, Color3.fromRGB(200, 90, 255), false)
	end
	-- glowing crystal lanterns lining the approach toward the camera
	for k = 1, 4 do
		for _, x in { -6.5, 6.5 } do
			local at = o * CFrame.new(x, 0, 11 + k * 5.5)
			part(model, Vector3.new(3.2, 0.5, 0.5), at * CFrame.new(0, 1.6, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(40, 32, 62), nil, Enum.PartType.Cylinder)
			part(model, Vector3.new(1.2, 0.3, 1.2), at * CFrame.new(0, 3.25, 0), GOLD)
			local gem = spire(model, at * CFrame.new(0, 3.4, 0), 0.75, 1.3, if k % 2 == 0 then CYAN else Color3.fromRGB(200, 120, 255), false)
			local pl = Instance.new("PointLight")
			pl.Color = gem.Color
			pl.Brightness = 1.6
			pl.Range = 9
			pl.Parent = gem
		end
		-- the approach path between them
		part(model, Vector3.new(7, 0.2, 5.3), o * CFrame.new(0, 0.1, 11 + k * 5.5), Color3.fromRGB(44, 36, 70))
	end
	for _ = 1, 7 do
		local a = rng:NextNumber(math.pi * 0.55, math.pi * 1.45)
		local rr = rng:NextNumber(19, 26)
		local at = o * CFrame.new(math.sin(a) * rr, 0, math.cos(a) * rr)
		for k = 1, 3 do
			local hh = rng:NextNumber(2.5, 6)
			spire(model, at * CFrame.new(rng:NextNumber(-1.5, 1.5), -0.5, rng:NextNumber(-1.5, 1.5)) * CFrame.Angles(rng:NextNumber(-0.35, 0.35), 0, rng:NextNumber(-0.35, 0.35)), rng:NextNumber(0.9, 1.5), hh, if k == 2 then CYAN else Color3.fromRGB(160, 70, 255), false)
		end
	end
	part(model, Vector3.new(90, 90, 90), o * CFrame.new(-30, 75, -190), Color3.fromRGB(205, 185, 255), Enum.Material.Neon, Enum.PartType.Ball)
	-- triple shockwave spheres (REF-160), pulsed by the anim
	local waves: { Part } = {}
	for i, c in { CYAN, MAG, Color3.fromRGB(160, 90, 255) } do
		local w = part(model, Vector3.one, o * CFrame.new(0, top + 2.5, 0), c, Enum.Material.ForceField, Enum.PartType.Ball)
		w.Transparency = 1
		waves[i] = w
	end
	local centre = o * CFrame.new(0, top + 2.5, 0)
	local outerPivot, innerPivot = outer:GetPivot(), inner:GetPivot()
	local anim: Anim = function(t: number, _dt: number)
		outer:PivotTo(c0 * CFrame.Angles(0, t * 0.6, 0) * c0:ToObjectSpace(outerPivot))
		inner:PivotTo(c0 * CFrame.Angles(0, -t * 1.1, 0) * c0:ToObjectSpace(innerPivot))
		for i, w in waves do
			local u = ((t - 0.35 * (i - 1)) % 1.6) / 1.6
			local s = 2 + 34 * u
			w.Size = Vector3.new(s, s, s)
			w.CFrame = centre
			w.Transparency = if t < 0.35 * (i - 1) then 1 else 0.15 + 0.85 * u
		end
	end
	return { model = model, spot = facing(o * CFrame.new(0, top, 0)), anim = anim }
end

------------------------------------------------------------------------------------------------ Secret: crystal void
local PRISM = {
	Color3.fromRGB(255, 90, 110), Color3.fromRGB(255, 170, 60), Color3.fromRGB(255, 240, 90), Color3.fromRGB(90, 255, 150),
	Color3.fromRGB(70, 220, 255), Color3.fromRGB(90, 120, 255), Color3.fromRGB(200, 90, 255),
}

-- icosahedron face normals: the orb is 20 diamond facets laid on them
local ICO: { Vector3 } = (function()
	local g = (1 + math.sqrt(5)) / 2
	local v = {
		Vector3.new(-1, g, 0), Vector3.new(1, g, 0), Vector3.new(-1, -g, 0), Vector3.new(1, -g, 0),
		Vector3.new(0, -1, g), Vector3.new(0, 1, g), Vector3.new(0, -1, -g), Vector3.new(0, 1, -g),
		Vector3.new(g, 0, -1), Vector3.new(g, 0, 1), Vector3.new(-g, 0, -1), Vector3.new(-g, 0, 1),
	}
	local f = {
		{ 1, 12, 6 }, { 1, 6, 2 }, { 1, 2, 8 }, { 1, 8, 11 }, { 1, 11, 12 }, { 2, 6, 10 }, { 6, 12, 5 }, { 12, 11, 3 }, { 11, 8, 7 }, { 8, 2, 9 },
		{ 4, 10, 5 }, { 4, 5, 3 }, { 4, 3, 7 }, { 4, 7, 9 }, { 4, 9, 10 }, { 5, 10, 6 }, { 3, 5, 12 }, { 7, 3, 11 }, { 9, 7, 8 }, { 10, 9, 2 },
	}
	local out = {}
	for _, t in f do
		table.insert(out, ((v[t[1]] + v[t[2]] + v[t[3]]) / 3).Unit)
	end
	return out
end)()

local function buildVoid(): Set
	local model = Instance.new("Model")
	model.Name = "RevealStage_Blackout"
	local o = CFrame.new(ORIGIN)
	local rng = Random.new(161)
	-- dark glassy floor disc with a neon rim
	part(model, Vector3.new(0.6, 64, 64), o * CFrame.new(0, -0.3, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(10, 10, 22), Enum.Material.Glass, Enum.PartType.Cylinder)
	for i = 1, 48 do
		local a = (i / 48) * math.pi * 2
		part(model, Vector3.new(4.3, 0.15, 0.3), o * CFrame.Angles(0, a, 0) * CFrame.new(0, 0.02, -31.6), Color3.fromRGB(150, 120, 255), Enum.Material.Neon)
	end
	-- distant floating shards for depth
	for _ = 1, 14 do
		local a = rng:NextNumber(0.7, math.pi * 2 - 0.7) -- none on the camera's +Z side: one filled the establishing shot
		local rr = rng:NextNumber(30, 52)
		spire(model, o * CFrame.new(math.sin(a) * rr, rng:NextNumber(4, 24), math.cos(a) * rr) * CFrame.Angles(rng:NextNumber(-0.6, 0.6), 0, rng:NextNumber(-0.6, 0.6)), rng:NextNumber(0.8, 1.6), rng:NextNumber(2, 4.5), PRISM[rng:NextInteger(1, #PRISM)], false)
	end
	-- large multi-coloured crystal clusters flanking the orb
	for _, side in { -1, 1 } do
		local at = o * CFrame.new(side * 19, 0, -4)
		for k = 1, 6 do
			local hh = rng:NextNumber(6, 16)
			spire(model, at * CFrame.new(rng:NextNumber(-3, 3), -0.6, rng:NextNumber(-2.5, 2.5)) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), 0, side * rng:NextNumber(0.05, 0.4)), rng:NextNumber(1.4, 2.8), hh, PRISM[(k + (if side > 0 then 3 else 0)) % #PRISM + 1], k % 3 == 0)
		end
	end
	-- cloud banks either side (they part in beat c) and rainbow sky beams behind (they rise in beat c)
	for _, side in { -1, 1 } do
		local bank = Instance.new("Model")
		bank.Name = if side < 0 then "BankL" else "BankR"
		bank.Parent = model
		for k = 1, 4 do
			cloud(bank, o * CFrame.new(side * (8 + k * 3.5), rng:NextNumber(-1, 6), -10 - k * 2.5), rng:NextNumber(8, 12), rng)
		end
		bank:SetAttribute("Home", bank:GetPivot())
		bank:SetAttribute("Side", side)
	end
	local beams = Instance.new("Model")
	beams.Name = "SkyBeams"
	beams.Parent = model
	-- fanned wide and far back, thin and faint: close together they bloomed into one white wall behind the pet
	for i, c in PRISM do
		local a = math.rad((i - 4) * 16)
		local p = part(beams, Vector3.new(1.6, 150, 0.4), o * CFrame.new(0, -6, -60) * CFrame.Angles(0, 0, a) * CFrame.new(0, 75, 0), c, Enum.Material.Neon)
		p.Transparency = 1
	end
	local flash = part(model, Vector3.one, o * CFrame.new(0, 2.6, 0), Color3.fromRGB(255, 244, 214), Enum.Material.Neon, Enum.PartType.Ball)
	flash.Name = "Flash"
	flash.Transparency = 1
	return { model = model, spot = facing(o), anim = nil }
end

-- the orb is made per Fit (it wraps the revealed pet), so the Secret anim is made there too
local function orbAnim(set: Set, centre: Vector3, radius: number, seconds: number, reduced: boolean): Anim
	local old = set.model:FindFirstChild("Orb")
	if old then
		old:Destroy()
	end
	local orb = Instance.new("Model")
	orb.Name = "Orb"
	orb.Parent = set.model
	local rng = Random.new(162)
	local facet = radius * 0.78
	local facets: { { p: Part, n: Vector3, spin: Vector3 } } = {}
	for i, nrm in ICO do
		local cf = CFrame.lookAt(centre + nrm * radius, centre + nrm * (radius * 2)) * CFrame.Angles(0, 0, math.rad(45))
		local p = part(orb, Vector3.new(facet, facet, radius * 0.08), cf, Color3.fromRGB(196, 186, 255):Lerp(PRISM[(i - 1) % #PRISM + 1], 0.25), Enum.Material.Glass)
		p.Transparency = 0.18
		table.insert(facets, { p = p, n = nrm, spin = Vector3.new(rng:NextNumber(-5, 5), rng:NextNumber(-5, 5), rng:NextNumber(-5, 5)) })
	end
	-- the light inside: shows through the seams as the facets part
	local glow = part(orb, Vector3.one * radius * 1.9, CFrame.new(centre), Color3.fromRGB(140, 240, 255), Enum.Material.Neon, Enum.PartType.Ball)
	glow.Transparency = 1
	local pl = Instance.new("PointLight")
	pl.Color = CYAN
	pl.Brightness = 0
	pl.Range = math.min(60, radius * 6)
	pl.Parent = glow
	local banks: { Model } = {}
	for _, n in { "BankL", "BankR" } do
		local b = set.model:FindFirstChild(n)
		if b and b:IsA("Model") then
			b:PivotTo(b:GetAttribute("Home") :: CFrame)
			table.insert(banks, b)
		end
	end
	local beamParts: { BasePart } = {}
	local beamFolder = set.model:FindFirstChild("SkyBeams")
	if beamFolder then
		for _, d in beamFolder:GetChildren() do
			if d:IsA("BasePart") then
				d.Transparency = 1
				table.insert(beamParts, d)
			end
		end
	end
	local flash = set.model:FindFirstChild("Flash") :: Part?
	local crack = math.max(0.25, seconds * CRACK_AT)
	local burst = false
	return function(t: number, _dt: number)
		if t < crack then
			-- (a) the orb breathes faster and faster; facets part and the seams fill with light
			local k = t / crack
			local breathe = 1 + (0.015 + 0.04 * k) * math.sin(t * (5 + 10 * k))
			local shrink = 1 - 0.16 * k ^ 1.4
			for _, f in facets do
				local jit = if reduced then Vector3.zero else Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)) * (radius * 0.012 * k)
				local pos = centre + f.n * radius * breathe + jit
				f.p.CFrame = CFrame.lookAt(pos, pos + f.n) * CFrame.Angles(0, 0, math.rad(45))
				f.p.Size = Vector3.new(facet * shrink, facet * shrink, radius * 0.08)
				f.p.Transparency = 0.18
			end
			glow.Transparency = 1 - 0.8 * k ^ 1.2
			pl.Brightness = 6 * k
		else
			-- (b) shatter: facets fly out spinning, a flash nova and gold / prismatic shockwaves
			local u = t - crack
			if not burst then
				burst = true
				if okVfx and PetVFX and PetVFX.Burst then
					PetVFX.Burst(centre, GOLD, true)
					PetVFX.Burst(centre, Color3.fromRGB(200, 120, 255), true)
					PetVFX.Burst(centre - Vector3.new(0, radius * 0.9, 0), CYAN, true)
				end
			end
			for _, f in facets do
				local pos = centre + f.n * (radius + u * 30 + u * u * 12)
				f.p.CFrame = CFrame.lookAt(pos, pos + f.n) * CFrame.Angles(f.spin.X * u, f.spin.Y * u, f.spin.Z * u)
				f.p.Transparency = math.min(1, 0.18 + u * 1.2)
			end
			glow.Transparency = math.min(1, 0.2 + u * 2.5)
			glow.Size = Vector3.one * radius * (1.9 + u * 4)
			pl.Brightness = math.max(0, 6 - u * 8)
			if flash then
				if reduced or u > 0.6 then
					flash.Transparency = 1
				else
					-- capped at 6 radii and half see-through: a bigger, denser nova swallowed the camera on a Colossal
					local s = radius * (0.8 + 5.2 * (u / 0.6) ^ 0.5)
					flash.Size = Vector3.new(s, s, s)
					flash.CFrame = CFrame.new(centre)
					flash.Transparency = 0.55 + 0.45 * (u / 0.6)
				end
			end
			-- (c) the cloud banks part and the rainbow beams rise behind the pet
			local c = math.clamp((u - 0.15) / 1.2, 0, 1)
			local e = 1 - (1 - c) ^ 3
			for _, b in banks do
				local home = b:GetAttribute("Home") :: CFrame
				b:PivotTo(home + Vector3.new((b:GetAttribute("Side") :: number) * 26 * e, 0, 0))
			end
			for _, bp in beamParts do
				bp.Transparency = 1 - 0.3 * e
			end
		end
	end
end

------------------------------------------------------------------------------------------------ shared
local BUILD: { [string]: () -> Set } = { GoldBeam = buildGold, DarkOrbit = buildDark, Blackout = buildVoid }

function M.CrackTime(seconds: number): number
	return math.max(0.25, seconds * CRACK_AT)
end

function M.Hide()
	if conn then
		conn:Disconnect()
		conn = nil
	end
	fitAnim = nil
	if current then
		local rig = current.model:FindFirstChild("LightRig")
		if rig then
			rig:Destroy()
		end
		local orb = current.model:FindFirstChild("Orb")
		if orb then
			orb:Destroy()
		end
		current.model.Parent = nil
		current = nil
	end
end

function M.Show(tier: string, seconds: number, reduced: boolean): CFrame?
	M.Hide()
	local build = BUILD[tier]
	if not build then
		return nil
	end
	local set = sets[tier]
	if not set then
		set = build()
		sets[tier] = set
	end
	local s = set :: Set
	s.model.Parent = workspace
	current, currentTier = s, tier
	clock, showSeconds, showReduced = 0, seconds, reduced
	if s.anim then
		s.anim(0, 0)
	end
	conn = RunService.RenderStepped:Connect(function(dt: number)
		clock += if reduced and tier ~= "Blackout" then dt * 0.25 else dt
		local a = fitAnim or s.anim
		if a then
			a(clock, dt)
		end
	end)
	return s.spot
end

-- 3-point light rig (and the Secret orb) sized from the revealed pet; call after it stands on the Show spot
-- (key / rim / fill were 9 / 8 / 4: with Lighting bloom the Mythic and Secret pets read white at the climax)
function M.Fit(model: Model)
	local s = current
	if not s or not model.Parent then
		return
	end
	local cf, size = model:GetBoundingBox()
	local pivot = model:GetPivot().Position
	local final, cur = tonumber(model:GetAttribute("RevealScale")), model:GetScale()
	local k = if final and cur > 0 then final / cur else 1 -- the pet may still be popping to its final size
	local c = pivot + (cf.Position - pivot) * k
	size *= k
	local R = math.max(size.X, size.Y, size.Z)
	local old = s.model:FindFirstChild("LightRig")
	if old then
		old:Destroy()
	end
	local rig = Instance.new("Folder")
	rig.Name = "LightRig"
	rig.Parent = s.model
	local col = RIG[currentTier] or RIG.GoldBeam
	local pw = RIG_POWER[currentTier] or 1
	local aim = c + Vector3.new(0, size.Y * 0.12, 0)
	lamp(rig, c + Vector3.new(0.55 * R, 0.95 * R + 2, 1.7 * R + 4), aim, col[1], 5 * pw, R * 3.4 + 10, 60) -- key: camera side, above
	lamp(rig, c + Vector3.new(-0.2 * R, 0.7 * R + 1, -1.3 * R - 3), c, col[2], 5 * pw, R * 3 + 8, 75) -- rim: behind, coloured
	lamp(rig, c + Vector3.new(0, -size.Y * 0.5 - 0.6, 1.1 * R + 2), aim, col[3], 2.5 * pw, R * 2.6 + 8, 80) -- fill: up from the dais
	if currentTier == "Blackout" then
		local radius = math.max(3, 0.5 * size.Magnitude * 1.08)
		fitAnim = orbAnim(s, c, radius, showSeconds, showReduced)
		fitAnim(clock, 0)
	end
end

return M
