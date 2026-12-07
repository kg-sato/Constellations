--!strict
-- RevealStage: the built set a Legendary+ reveal cuts to (References/E_Cutscenes_VFX). One set per reveal tier, built
-- client-side from blocks plus reused props (Assets.Props RomanColumn / VoxIsland), cached and shown far behind the
-- hub; PetVFX.Play still draws the tier's beam, rays, orbit or halo on top.
--   GoldBeam  (Legendary, REF-157/158): sky temple - cloud-block dais, two Roman columns with a gold pediment and a
--             blue crystal, crystal shards, floating islands behind.
--   DarkOrbit (Mythic, REF-159/160): rune arena - dark dais, a spinning magenta/cyan rune circle, six dark columns
--             with crystal tops, a big moon, pulsing triple shockwave spheres.
--   Blackout  (Secret, REF-161/162): crystal void - a prismatic crystal cocoon around the pet that cracks open at
--             55 % of the beat with a white-gold nova flash (no flash with ReducedMotion).
-- Show(tier, seconds, reduced) -> CFrame (the pet's floor spot, facing +Z = the cutscene camera side) or nil;
-- Hide() parks the set. Every part is anchored, non-colliding and not queryable.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local M = {}

local ORIGIN = Vector3.new(0, 600, 3200) -- behind the hub (+Z), away from the corridor (-Z) and the plots
local WHITE = Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 196, 40)

type Anim = (t: number, dt: number) -> ()
type Set = { model: Model, spot: CFrame, anim: Anim? }

local sets: { [string]: Set } = {}
local current: Set? = nil
local conn: RBXScriptConnection? = nil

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
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	if shape then
		p.Shape = shape
	end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- clone of a reused prop, scaled, bottom on `at`, multiplied by `tint` (vertex-coloured meshes only multiply)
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

-- stepped square dais (voxel look); returns the top height
local function dais(parent: Instance, o: CFrame, tiers: { { number } }, colors: { Color3 }): number
	local y = 0
	for i, t in tiers do
		local w, h = t[1], t[2]
		part(parent, Vector3.new(w, h, w), o * CFrame.new(0, y + h / 2, 0), colors[i])
		y += h
	end
	return y
end

local function cloudBlocks(parent: Instance, o: CFrame, rng: Random, n: number, r0: number, r1: number, y0: number, y1: number)
	local tones = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(255, 222, 240), Color3.fromRGB(222, 236, 255), Color3.fromRGB(255, 236, 214) }
	for i = 1, n do
		local a = (i / n) * math.pi * 2 + rng:NextNumber(-0.15, 0.15)
		local r = rng:NextNumber(r0, r1)
		local s = rng:NextNumber(3, 7)
		part(parent, Vector3.new(s, s * rng:NextNumber(0.6, 1), s), o * CFrame.new(math.cos(a) * r, rng:NextNumber(y0, y1), math.sin(a) * r), tones[rng:NextInteger(1, #tones)])
	end
end

local function crystal(parent: Instance, cf: CFrame, w: number, h: number, color: Color3, neon: boolean): Part
	local p = part(parent, Vector3.new(w, h, w), cf * CFrame.Angles(0, math.rad(45), 0), color, if neon then Enum.Material.Neon else Enum.Material.Glass)
	if not neon then
		p.Transparency = 0.25
	end
	return p
end

-- the dark sets run at night lighting: a key spot from the camera side (+Z, above) and a coloured rim light behind
-- keep the pet lit instead of a black silhouette (REF-159 shows the pet lit against the dark)
local function keyLights(parent: Instance, o: CFrame, key: Color3, rim: Color3)
	local k = part(parent, Vector3.one, CFrame.lookAt((o * CFrame.new(0, 9, 10)).Position, (o * CFrame.new(0, 2.5, 0)).Position), WHITE)
	k.Transparency = 1
	local spot = Instance.new("SpotLight")
	spot.Color = key
	spot.Brightness = 6
	spot.Range = 26
	spot.Angle = 70
	spot.Shadows = false
	spot.Face = Enum.NormalId.Front
	spot.Parent = k
	local r = part(parent, Vector3.one, o * CFrame.new(0, 5, -4), WHITE)
	r.Transparency = 1
	local rimL = Instance.new("PointLight")
	rimL.Color = rim
	rimL.Brightness = 4
	rimL.Range = 14
	rimL.Shadows = false
	rimL.Parent = r
end

local function buildGold(): Set
	local model = Instance.new("Model")
	model.Name = "RevealStage_GoldBeam"
	local o = CFrame.new(ORIGIN)
	local rng = Random.new(157)
	local top = dais(model, o, { { 26, 1.2 }, { 18, 1 }, { 10, 0.6 } }, { Color3.fromRGB(246, 240, 252), Color3.fromRGB(226, 220, 238), Color3.fromRGB(222, 176, 74) })
	-- a wide gold light shaft behind the gate so the set reads as a beam temple from the establishing shot (REF-157)
	local shaft = part(model, Vector3.new(220, 14, 14), o * CFrame.new(0, 110, -16) * CFrame.Angles(0, 0, math.rad(90)), Color3.fromRGB(255, 214, 90), Enum.Material.Neon, Enum.PartType.Cylinder)
	shaft.Transparency = 0.55
	local core = part(model, Vector3.new(220, 6, 6), shaft.CFrame, Color3.fromRGB(255, 250, 220), Enum.Material.Neon, Enum.PartType.Cylinder)
	core.Transparency = 0.35
	cloudBlocks(model, o, rng, 30, 15, 26, -3, 1.5)
	cloudBlocks(model, o * CFrame.new(0, -6, 0), rng, 18, 8, 18, -2, 2)
	-- gate behind the pet: two columns, a gold lintel and pediment, a blue crystal in its middle (REF-157)
	local gz = -9
	for _, x in { -7.5, 7.5 } do
		prop(model, "RomanColumn", o * CFrame.new(x, 1.2, gz), 0.42)
		crystal(model, o * CFrame.new(x * 1.45, 1.2 + 2.5, gz + 1.5) * CFrame.Angles(0, 0, math.rad(x > 0 and -14 or 14)), 1.6, 5, Color3.fromRGB(150, 225, 255), false)
		crystal(model, o * CFrame.new(x * 1.3, 1.2 + 1.6, gz + 3.5), 1.1, 3.2, Color3.fromRGB(190, 240, 255), false)
	end
	local ly = 1.2 + 64.1 * 0.42
	part(model, Vector3.new(20, 1.6, 4), o * CFrame.new(0, ly + 0.8, gz), GOLD)
	part(model, Vector3.new(21, 0.6, 4.4), o * CFrame.new(0, ly + 1.9, gz), Color3.fromRGB(255, 226, 120))
	for i = 0, 3 do -- stepped pediment
		local w = 18 - i * 4.5
		part(model, Vector3.new(w, 1.1, 3.6), o * CFrame.new(0, ly + 2.75 + i * 1.1, gz), if i % 2 == 0 then Color3.fromRGB(250, 248, 255) else GOLD)
	end
	crystal(model, o * CFrame.new(0, ly + 4.2, gz + 2) * CFrame.Angles(0, 0, math.rad(45)), 2.2, 2.2, Color3.fromRGB(90, 200, 255), true)
	-- floating islands behind
	prop(model, "VoxIsland", o * CFrame.new(-38, 4, -70), 0.8)
	prop(model, "VoxIsland", o * CFrame.new(44, 14, -95), 1.0)
	prop(model, "VoxIsland", o * CFrame.new(6, 30, -140), 1.3)
	return { model = model, spot = facing(o * CFrame.new(0, top, 0)) }
end

local function ringBlocks(parent: Instance, centre: CFrame, radius: number, n: number, size: Vector3, color: Color3)
	for i = 1, n do
		local a = (i / n) * math.pi * 2
		part(parent, size, centre * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -radius), color, Enum.Material.Neon)
	end
end

local function buildDark(): Set
	local model = Instance.new("Model")
	model.Name = "RevealStage_DarkOrbit"
	local o = CFrame.new(ORIGIN)
	local rng = Random.new(159)
	local top = dais(model, o, { { 34, 1 }, { 24, 1 } }, { Color3.fromRGB(30, 24, 46), Color3.fromRGB(48, 38, 72) })
	-- rune circle (REF-159): outer magenta ring, inner cyan ring, spokes and rune marks; outer and inner spin opposite
	local outer = Instance.new("Model")
	outer.Name = "RuneOuter"
	outer.Parent = model
	local inner = Instance.new("Model")
	inner.Name = "RuneInner"
	inner.Parent = model
	local c0 = o * CFrame.new(0, top + 0.06, 0)
	local MAG, CYAN = Color3.fromRGB(255, 64, 200), Color3.fromRGB(80, 230, 255)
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
	-- six dark columns with crystal tops, a moon behind, crystal clusters on the ground
	for i = 1, 6 do
		local a = (i / 6) * math.pi * 2 + math.pi / 6
		local at = o * CFrame.new(math.sin(a) * 15.5, 2, math.cos(a) * 15.5)
		prop(model, "RomanColumn", at, 0.34, Color3.fromRGB(90, 70, 140))
		crystal(model, at * CFrame.new(0, 64.1 * 0.34 + 2.2, 0), 1.8, 4, Color3.fromRGB(200, 90, 255), true)
	end
	for i = 1, 7 do
		local a = rng:NextNumber(0, math.pi * 2)
		local r = rng:NextNumber(19, 26)
		local at = o * CFrame.new(math.sin(a) * r, 0, math.cos(a) * r)
		for k = 1, 3 do
			local h = rng:NextNumber(2.5, 6)
			crystal(model, at * CFrame.new(rng:NextNumber(-1.5, 1.5), h / 2 - 0.5, rng:NextNumber(-1.5, 1.5)) * CFrame.Angles(rng:NextNumber(-0.35, 0.35), 0, rng:NextNumber(-0.35, 0.35)), rng:NextNumber(0.9, 1.5), h, if k == 2 then CYAN else Color3.fromRGB(160, 70, 255), true)
		end
	end
	part(model, Vector3.new(90, 90, 90), o * CFrame.new(-30, 75, -190), Color3.fromRGB(205, 185, 255), Enum.Material.Neon, Enum.PartType.Ball)
	keyLights(model, o * CFrame.new(0, top, 0), Color3.fromRGB(232, 218, 255), MAG)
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

local PRISM = {
	Color3.fromRGB(255, 90, 110), Color3.fromRGB(255, 170, 60), Color3.fromRGB(255, 240, 90), Color3.fromRGB(90, 255, 150),
	Color3.fromRGB(70, 220, 255), Color3.fromRGB(90, 120, 255), Color3.fromRGB(200, 90, 255),
}

local function buildVoid(): Set
	local model = Instance.new("Model")
	model.Name = "RevealStage_Blackout"
	local o = CFrame.new(ORIGIN)
	local rng = Random.new(161)
	part(model, Vector3.new(60, 0.6, 60), o * CFrame.new(0, -0.3, 0), Color3.fromRGB(6, 6, 12))
	-- distant floating shards for depth
	for _ = 1, 16 do
		local a = rng:NextNumber(0, math.pi * 2)
		local r = rng:NextNumber(24, 48)
		crystal(model, o * CFrame.new(math.sin(a) * r, rng:NextNumber(2, 22), math.cos(a) * r) * CFrame.Angles(rng:NextNumber(-0.6, 0.6), 0, rng:NextNumber(-0.6, 0.6)), rng:NextNumber(0.8, 1.8), rng:NextNumber(2, 5), PRISM[rng:NextInteger(1, #PRISM)], true)
	end
	-- the cocoon (REF-161): long prismatic crystals leaning in around the pet; voidAnim finds them by distance
	for i = 1, 16 do
		local a = (i / 16) * math.pi * 2 + rng:NextNumber(-0.12, 0.12)
		local r = rng:NextNumber(2.2, 3.4)
		local h = rng:NextNumber(5, 8.5)
		local lean = rng:NextNumber(0.25, 0.5)
		local rest = o * CFrame.new(math.sin(a) * r, h / 2 - 0.8, math.cos(a) * r) * CFrame.Angles(0, a, 0) * CFrame.Angles(-lean, 0, 0)
		local c = crystal(model, rest, rng:NextNumber(1.1, 1.8), h, PRISM[(i - 1) % #PRISM + 1], true)
		c.Transparency = 0.12
		c:SetAttribute("Rest", c.CFrame) -- the set is reused: every Show flies the shards out from here again
	end
	keyLights(model, o, Color3.fromRGB(255, 244, 228), Color3.fromRGB(120, 220, 255))
	local flash = part(model, Vector3.one, o * CFrame.new(0, 2.6, 0), Color3.fromRGB(255, 244, 214), Enum.Material.Neon, Enum.PartType.Ball)
	flash.Transparency = 1
	return { model = model, spot = facing(o), anim = nil }
end

-- the void's crack depends on the beat length, so its anim is made per Show
local function voidAnim(set: Set, seconds: number, reduced: boolean): Anim
	local shards: { { p: Part, rest: CFrame, dir: Vector3, spin: Vector3 } } = {}
	local flash: Part? = nil
	local rng = Random.new(162)
	for _, d in set.model:GetChildren() do
		if d:IsA("Part") and d.Material == Enum.Material.Neon then
			local rest = d:GetAttribute("Rest")
			if d.Shape == Enum.PartType.Ball then
				flash = d
			elseif typeof(rest) == "CFrame" then
				local flat = Vector3.new(rest.Position.X - ORIGIN.X, 0, rest.Position.Z - ORIGIN.Z)
				local dir = (if flat.Magnitude > 0.01 then flat.Unit else Vector3.xAxis) + Vector3.new(0, 0.45, 0)
				table.insert(shards, { p = d, rest = rest, dir = dir.Unit, spin = Vector3.new(rng:NextNumber(-4, 4), rng:NextNumber(-4, 4), rng:NextNumber(-4, 4)) })
			end
		end
	end
	local crack = math.max(0.25, seconds * 0.55)
	local centre = CFrame.new(ORIGIN + Vector3.new(0, 2.6, 0))
	return function(t: number, _dt: number)
		for _, s in shards do
			if t < crack then
				-- build-up: the cocoon breathes and shivers harder toward the crack
				local k = t / crack
				local shake = if reduced then 0 else 0.06 * k * math.sin(t * 40 + s.spin.X)
				s.p.CFrame = s.rest * CFrame.new(shake, 0, shake)
				s.p.Transparency = 0.12
			else
				local u = t - crack
				s.p.CFrame = CFrame.new(s.rest.Position + s.dir * (u * 26 + u * u * 10)) * s.rest.Rotation * CFrame.Angles(s.spin.X * u, s.spin.Y * u, s.spin.Z * u)
				s.p.Transparency = math.min(1, 0.12 + u * 1.1)
			end
		end
		if flash then
			local u = t - crack
			if reduced or u < 0 or u > 0.6 then
				flash.Transparency = 1
			else
				local s = 2 + 70 * (u / 0.6) ^ 0.5
				flash.Size = Vector3.new(s, s, s)
				flash.CFrame = centre
				flash.Transparency = 0.25 + 0.75 * (u / 0.6)
			end
		end
	end
end

local BUILD: { [string]: () -> Set } = { GoldBeam = buildGold, DarkOrbit = buildDark, Blackout = buildVoid }

function M.Hide()
	if conn then
		conn:Disconnect()
		conn = nil
	end
	if current then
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
	local anim = if tier == "Blackout" then voidAnim(s, seconds, reduced) else s.anim
	s.model.Parent = workspace
	current = s
	if anim then
		local t = 0
		anim(0, 0)
		conn = RunService.RenderStepped:Connect(function(dt: number)
			t += if reduced and tier ~= "Blackout" then dt * 0.25 else dt
			anim(t, dt)
		end)
	end
	return s.spot
end

return M
