--!strict
-- Fallback (S4, Wave 1): procedural Part-only pets and wings used by PetVisualController until the Blender meshes sit in
-- ReplicatedStorage.Assets. Every one of the 24 species gets its own silhouette (ears, wings, horns, tails, fins) in its
-- PetsConfig colours, chunky rounded cartoon body + big glossy eyes like the REF-104..151 sheet. Pure builders: no side
-- effects on require. Local frame: Root at the bottom centre (0, 0, 0), +Y up, the pet looks down -Z, about 4.5 studs tall.
-- Parts whose attribute Role = "Accent" take the mutation tint (PetVisualController).

export type Colors = { Primary: Color3, Secondary: Color3, Accent: Color3 }

local Fallback = {}

local EYE = Color3.fromRGB(30, 26, 40)
local WHITE = Color3.fromRGB(255, 255, 255)
local BLUSH = Color3.fromRGB(255, 160, 185)
local RAD = math.rad

local function cfAt(x: number, y: number, z: number, rx: number?, ry: number?, rz: number?): CFrame
	return CFrame.new(x, y, z) * CFrame.fromEulerAnglesYXZ(RAD(rx or 0), RAD(ry or 0), RAD(rz or 0))
end

-- kind: "Ball" (ellipsoid: Part + Sphere SpecialMesh, Scale stays 1), "Block", "Cyl" (axis = X), "Wedge", "Corner"
local function add(m: Model, name: string, kind: string, size: Vector3, cf: CFrame, color: Color3, role: string?): BasePart
	local p: BasePart
	if kind == "Wedge" then
		p = Instance.new("WedgePart")
	elseif kind == "Corner" then
		p = Instance.new("CornerWedgePart")
	else
		local q = Instance.new("Part")
		if kind == "Cyl" then
			q.Shape = Enum.PartType.Cylinder
		elseif kind == "Ball" then
			local mesh = Instance.new("SpecialMesh")
			mesh.MeshType = Enum.MeshType.Sphere
			mesh.Parent = q
		end
		p = q
	end
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	p.CastShadow = name == "Body"
	if role then
		p:SetAttribute("Role", role)
	end
	p.Parent = m
	return p
end

local function ell(m: Model, name: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, color: Color3, role: string?, rx: number?, ry: number?, rz: number?): BasePart
	return add(m, name, "Ball", Vector3.new(sx, sy, sz), cfAt(x, y, z, rx, ry, rz), color, role)
end

local function box(m: Model, name: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, color: Color3, role: string?, rx: number?, ry: number?, rz: number?): BasePart
	return add(m, name, "Block", Vector3.new(sx, sy, sz), cfAt(x, y, z, rx, ry, rz), color, role)
end

local function wedge(m: Model, name: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, color: Color3, role: string?, rx: number?, ry: number?, rz: number?): BasePart
	return add(m, name, "Wedge", Vector3.new(sx, sy, sz), cfAt(x, y, z, rx, ry, rz), color, role)
end

-- vertical disc / cylinder: length = height along Y
local function disc(m: Model, name: string, height: number, diameter: number, x: number, y: number, z: number, color: Color3, role: string?): BasePart
	return add(m, name, "Cyl", Vector3.new(height, diameter, diameter), CFrame.new(x, y, z) * CFrame.Angles(0, 0, math.pi / 2), color, role)
end

local function both(fn: (s: number) -> ())
	fn(-1)
	fn(1)
end

-- front surface z of an ellipsoid centred (hx, hy, hz) with radii (a, b, c) at offset (dx, dy)
local function frontZ(hz: number, a: number, b: number, c: number, dx: number, dy: number): number
	local k = 1 - (dx / a) ^ 2 - (dy / b) ^ 2
	return hz - c * math.sqrt(math.max(0.05, k))
end

-- big glossy eyes (black with a white highlight) on an ellipsoid head; optional coloured ring and blush
local function eyes(m: Model, hy: number, hz: number, a: number, b: number, c: number, dx: number, dy: number, r: number, ring: Color3?, blush: boolean?)
	both(function(s)
		local z = frontZ(hz, a, b, c, dx, dy)
		if ring then
			ell(m, "EyeRing", r * 2.9, r * 2.9, r * 0.7, s * dx, hy + dy, z + r * 0.15, ring)
		end
		ell(m, "Eye", r * 2, r * 2.25, r * 1.1, s * dx, hy + dy, z + r * 0.25, EYE)
		ell(m, "Shine", r * 0.75, r * 0.75, r * 0.45, s * dx + r * 0.32, hy + dy + r * 0.45, z - r * 0.2, WHITE)
		if blush then
			ell(m, "Blush", r * 1.3, r * 0.7, r * 0.4, s * (dx + r * 1.25), hy + dy - r * 1.35, frontZ(hz, a, b, c, dx + r * 1.25, dy - r * 1.35), BLUSH)
		end
	end)
end

-- shared archetypes ------------------------------------------------------------------------------------------------

-- round egg bird (chick, robin, phoenix). Head = top of the body.
local function bird(m: Model, c: Colors, wingColor: Color3, bigWings: boolean)
	ell(m, "Body", 3.0, 3.4, 2.9, 0, 1.8, 0, c.Primary)
	ell(m, "Belly", 2.2, 2.2, 1.5, 0, 1.4, -0.78, c.Secondary)
	eyes(m, 1.8, 0, 1.5, 1.7, 1.45, 0.6, 0.6, 0.3, nil, false)
	ell(m, "Beak", 0.6, 0.42, 0.75, 0, 2.05, -1.42, c.Accent, "Accent")
	both(function(s)
		if bigWings then
			ell(m, "Wing", 0.45, 2.2, 2.6, s * 1.75, 2.6, 0.5, wingColor, nil, -25, 0, s * -35)
		else
			ell(m, "Wing", 0.5, 1.5, 1.2, s * 1.48, 1.75, 0.1, wingColor, nil, 0, 0, s * 18)
		end
		ell(m, "Foot", 0.62, 0.26, 0.85, s * 0.55, 0.13, -0.35, c.Accent, "Accent")
	end)
end

-- four-legged body + head; boxy = blocky simulator look (puppy, mecha dog, golem)
local function quad(m: Model, c: Colors, boxy: boolean, legColor: Color3, tall: boolean?, noHead: boolean?)
	local legH = if tall then 1.6 else 1.0
	local by = legH + 0.6
	if boxy then
		box(m, "Body", 2.4, 1.7, 2.9, 0, by, 0.3, c.Primary)
	else
		ell(m, "Body", 2.5, 2.0, 3.1, 0, by, 0.3, c.Primary)
	end
	if not noHead then
		if boxy then
			box(m, "Head", 2.4, 2.2, 2.2, 0, by + 1.45, -1.0, c.Primary)
		else
			ell(m, "Head", 2.5, 2.3, 2.2, 0, by + 1.45, -1.0, c.Primary)
		end
	end
	both(function(s)
		for _, z in { -0.6, 1.15 } do
			if boxy then
				box(m, "Leg", 0.7, legH, 0.7, s * 0.75, legH / 2, z, legColor)
			else
				ell(m, "Leg", 0.75, legH + 0.3, 0.75, s * 0.75, (legH + 0.3) / 2, z, legColor)
			end
		end
	end)
	return by + 1.45 -- head centre y
end

local function snout(m: Model, hy: number, color: Color3, nose: Color3)
	ell(m, "Snout", 1.25, 0.85, 0.8, 0, hy - 0.35, -2.05, color)
	ell(m, "Nose", 0.38, 0.28, 0.28, 0, hy - 0.15, -2.45, nose)
end

local function pointyEars(m: Model, hy: number, color: Color3, tip: Color3, h: number?)
	local eh = h or 1.1
	both(function(s)
		wedge(m, "Ear", 0.25, eh, 0.8, s * 0.75, hy + 1.15 + eh * 0.25, -0.95, color, nil, 12, s * 90, 0)
		wedge(m, "EarTip", 0.27, eh * 0.4, 0.34, s * (0.82 + eh * 0.12), hy + 1.2 + eh * 0.6, -0.97, tip, "Accent", 12, s * 90, 0)
	end)
end

local function longEars(m: Model, hy: number, color: Color3, inner: Color3, len: number, droop: number)
	both(function(s)
		ell(m, "Ear", 0.72, len, 0.36, s * 0.6, hy + 0.85 + len * 0.42, -0.6, color, nil, -8, 0, s * -droop)
		ell(m, "EarIn", 0.42, len * 0.75, 0.2, s * 0.6, hy + 0.85 + len * 0.42, -0.78, inner, "Accent", -8, 0, s * -droop)
	end)
end

local function featherWings(m: Model, y: number, z: number, color: Color3, tip: Color3, span: number)
	both(function(s)
		ell(m, "Wing", 0.35, span * 0.55, span, s * 1.3, y, z, color, nil, -30, s * 18, s * -55)
		ell(m, "WingTip", 0.3, span * 0.38, span * 0.6, s * (1.3 + span * 0.42), y + span * 0.28, z + span * 0.25, tip, "Accent", -30, s * 18, s * -55)
	end)
end

local function tailChain(m: Model, y: number, z: number, color: Color3, tip: Color3, n: number)
	for i = 1, n do
		local t = i / n
		ell(m, "Tail", 0.9 - t * 0.5, 0.9 - t * 0.5, 1.2, 0, y - t * 0.6, z + i * 0.85, if i == n then tip else color, if i == n then "Accent" else nil)
	end
end

local function horse(m: Model, c: Colors, mane: Color3)
	local hy = quad(m, c, false, c.Primary, true, true)
	-- neck + long head
	ell(m, "Neck", 1.2, 1.9, 1.3, 0, hy - 0.2, -1.1, c.Primary, nil, -25)
	ell(m, "Head", 1.7, 1.8, 2.4, 0, hy + 0.55, -1.75, c.Primary, nil, 15)
	ell(m, "Muzzle", 1.3, 1.0, 1.0, 0, hy + 0.15, -2.75, c.Secondary)
	eyes(m, hy + 0.55, -1.75, 0.85, 0.9, 1.2, 0.48, 0.25, 0.24, nil, false)
	both(function(s)
		wedge(m, "Ear", 0.2, 0.7, 0.45, s * 0.45, hy + 1.6, -1.4, c.Primary, nil, 10, s * 90, 0)
	end)
	for i = 0, 3 do
		ell(m, "Mane", 0.6, 0.9, 0.8, 0, hy + 1.3 - i * 0.55, -1.25 + i * 0.45, mane)
	end
	ell(m, "Tail", 0.7, 1.9, 0.8, 0, 2.2, 1.95, mane, nil, 35)
end

-- species ----------------------------------------------------------------------------------------------------------

local BUILD: { [string]: (m: Model, c: Colors) -> () } = {}

BUILD.SkyChick = function(m, c)
	bird(m, c, c.Primary, false)
	for i = -1, 1 do
		ell(m, "Tuft", 0.32, 0.85, 0.3, i * 0.22, 3.65, 0.05, c.Primary, nil, 0, 0, i * -28)
	end
end

BUILD.GoldenRobin = function(m, c)
	bird(m, c, c.Secondary, false)
	ell(m, "Crest", 0.55, 1.2, 0.55, 0, 3.85, 0.05, c.Secondary, "Accent")
	ell(m, "CrestCore", 0.3, 0.7, 0.3, 0, 3.75, -0.12, WHITE)
	for i = -1, 1 do
		ell(m, "TailFeather", 0.5, 1.3, 0.25, i * 0.42, 1.55, 1.55, c.Secondary, nil, -55, 0, i * -25)
	end
end

BUILD.StarlightPhoenix = function(m, c)
	bird(m, c, c.Secondary, true)
	for i = -1, 1 do
		ell(m, "Crest", 0.32, 1.1, 0.3, i * 0.25, 3.7, 0.1, c.Accent, "Accent", -15, 0, i * -25)
		ell(m, "TailFeather", 0.5, 2.6, 0.3, i * 0.45, 1.4, 2.0, if i == 0 then c.Accent else c.Secondary, "Accent", -70, 0, i * -18)
	end
end

BUILD.ThunderOwl = function(m, c)
	ell(m, "Body", 3.2, 3.7, 3.0, 0, 1.95, 0, c.Primary)
	ell(m, "Face", 2.5, 1.9, 0.9, 0, 2.55, -1.15, c.Primary:Lerp(WHITE, 0.25))
	eyes(m, 2.55, -1.15, 1.25, 0.95, 0.45, 0.62, 0.02, 0.34, c.Secondary, false)
	wedge(m, "Beak", 0.4, 0.5, 0.45, 0, 2.2, -1.62, c.Secondary, nil, 180)
	both(function(s)
		wedge(m, "Tuft", 0.3, 1.0, 0.8, s * 1.0, 3.95, -0.2, c.Primary, nil, 15, s * 90, 0)
		ell(m, "Wing", 0.5, 2.2, 1.8, s * 1.6, 1.9, 0.2, c.Primary:Lerp(EYE, 0.2), nil, 0, 0, s * 12)
		ell(m, "Foot", 0.6, 0.3, 0.8, s * 0.6, 0.15, -0.4, c.Secondary)
	end)
	wedge(m, "Bolt", 0.2, 1.0, 0.5, 0, 1.2, -1.45, c.Accent, "Accent", 20, 90, 0)
end

BUILD.WindBunny = function(m, c)
	ell(m, "Body", 2.4, 2.3, 2.4, 0, 1.2, 0.25, c.Primary)
	ell(m, "Belly", 1.5, 1.6, 1.0, 0, 1.15, -0.75, c.Secondary)
	ell(m, "Head", 2.5, 2.2, 2.2, 0, 2.85, -0.35, c.Primary)
	ell(m, "Muzzle", 1.0, 0.7, 0.6, 0, 2.5, -1.35, c.Secondary)
	ell(m, "Nose", 0.28, 0.2, 0.2, 0, 2.7, -1.6, BLUSH)
	eyes(m, 2.85, -0.35, 1.25, 1.1, 1.1, 0.55, 0.12, 0.28, nil, true)
	longEars(m, 2.85, c.Primary, c.Accent, 2.6, 14)
	ell(m, "Tail", 1.0, 1.0, 1.0, 0, 0.95, 1.45, c.Secondary)
	both(function(s)
		ell(m, "Foot", 0.8, 0.45, 1.2, s * 0.62, 0.22, -0.55, c.Secondary)
	end)
end

BUILD.MoonRabbit = function(m, c)
	BUILD.WindBunny(m, { Primary = c.Primary, Secondary = c.Primary:Lerp(WHITE, 0.6), Accent = c.Secondary })
	ell(m, "Moon", 0.7, 0.7, 0.25, 0, 3.6, -1.35, c.Accent, "Accent")
	ell(m, "MoonCut", 0.55, 0.55, 0.27, 0.22, 3.68, -1.38, c.Primary)
end

BUILD.CloudPuppy = function(m, c)
	local hy = quad(m, c, true, c.Primary)
	snout(m, hy, c.Primary:Lerp(c.Secondary, 0.25), c.Accent)
	eyes(m, hy, -1.0, 10, 10, 1.1, 0.55, 0.2, 0.28, nil, true)
	both(function(s)
		ell(m, "Ear", 0.55, 1.7, 1.0, s * 1.35, hy + 0.2, -0.95, c.Secondary, "Accent", 0, 0, s * 8)
	end)
	for i = 0, 5 do -- cloud-puff collar
		local a = i / 6 * math.pi * 2
		ell(m, "Collar", 0.9, 0.75, 0.9, math.cos(a) * 1.25, hy - 1.05, -1.0 + math.sin(a) * 0.95, if i % 2 == 0 then c.Secondary else WHITE)
	end
	ell(m, "Tail", 1.0, 1.0, 1.0, 0, 2.6, 1.95, c.Secondary)
end

BUILD.MechaDog = function(m, c)
	local hy = quad(m, c, true, c.Secondary)
	box(m, "Panel", 2.5, 0.5, 2.0, 0, 2.55, 0.3, c.Secondary)
	box(m, "Visor", 1.9, 0.55, 0.3, 0, hy + 0.15, -2.1, c.Accent, "Accent")
	box(m, "Snout", 1.2, 0.7, 0.6, 0, hy - 0.5, -2.2, c.Primary)
	both(function(s)
		box(m, "Ear", 0.4, 0.9, 0.6, s * 0.85, hy + 1.45, -0.9, c.Secondary, nil, 0, 0, s * -10)
	end)
	disc(m, "Antenna", 0.9, 0.18, 0.55, hy + 1.6, -0.6, c.Secondary)
	ell(m, "AntennaTip", 0.4, 0.4, 0.4, 0.55, hy + 2.1, -0.6, c.Accent, "Accent")
	box(m, "Tail", 0.4, 0.4, 1.2, 0, 2.6, 2.05, c.Secondary, nil, -35)
end

BUILD.PrismFox = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	snout(m, hy, c.Accent, EYE)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.55, 0.2, 0.28, nil, false)
	pointyEars(m, hy, c.Primary, c.Secondary)
	ell(m, "Tail", 1.3, 1.3, 2.8, 0, 2.6, 2.3, c.Primary, nil, -35)
	ell(m, "TailTip", 1.0, 1.0, 1.1, 0, 3.35, 3.3, c.Secondary, "Accent", -35)
end

local function wolf(m: Model, c: Colors, maneColor: Color3?)
	local hy = quad(m, c, false, c.Primary)
	snout(m, hy, c.Secondary, EYE)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.55, 0.25, 0.26, nil, false)
	pointyEars(m, hy, c.Primary, maneColor or c.Secondary, 1.3)
	if maneColor then
		for i = 0, 4 do
			local a = (i / 4 - 0.5) * math.pi
			ell(m, "Mane", 1.0, 1.0, 0.9, math.sin(a) * 1.15, hy - 0.6 + math.cos(a) * 0.25, -0.2, maneColor)
		end
	end
	ell(m, "Tail", 0.9, 0.9, 2.3, 0, 2.3, 2.2, c.Primary, nil, -25)
	return hy
end

BUILD.SparkWolf = function(m, c)
	wolf(m, c)
	both(function(s)
		wedge(m, "Bolt", 0.15, 1.1, 0.6, s * 1.27, 1.7, 0.3, c.Accent, "Accent", 0, 0, 25)
	end)
	ell(m, "TailTip", 0.8, 0.8, 0.9, 0, 2.75, 3.25, c.Accent, "Accent")
end

BUILD.LunarWolf = function(m, c)
	local hy = wolf(m, c, c.Secondary)
	ell(m, "Moon", 0.7, 0.7, 0.25, 0, hy + 0.7, -2.0, c.Accent, "Accent")
	ell(m, "MoonCut", 0.55, 0.55, 0.27, 0.22, hy + 0.78, -2.03, c.Primary)
end

BUILD.CosmicLion = function(m, c)
	local hy = quad(m, c, false, c.Primary, false, true)
	for i = 0, 9 do -- mane ring around the face
		local a = i / 10 * math.pi * 2
		ell(m, "Mane", 1.1, 1.1, 0.9, math.cos(a) * 1.35, hy + math.sin(a) * 1.3, -0.65, c.Secondary)
	end
	ell(m, "Head", 2.3, 2.1, 2.1, 0, hy, -1.1, c.Primary)
	snout(m, hy, c.Primary:Lerp(WHITE, 0.45), EYE)
	eyes(m, hy, -1.1, 1.15, 1.05, 1.05, 0.5, 0.22, 0.27, nil, false)
	ell(m, "Star", 0.5, 0.5, 0.25, 0, hy + 0.7, -2.08, c.Accent, "Accent")
	ell(m, "Tail", 0.4, 0.4, 2.0, 0, 2.3, 2.3, c.Primary, nil, -30)
	ell(m, "TailTuft", 0.8, 0.8, 0.8, 0, 2.85, 3.2, c.Secondary, "Accent")
end

BUILD.SkyUnicorn = function(m, c)
	horse(m, c, c.Secondary)
	ell(m, "Horn", 0.36, 1.6, 0.36, 0, 4.85, -2.35, c.Accent, "Accent", -35)
end

BUILD.RainbowPegasus = function(m, c)
	horse(m, c, c.Accent)
	featherWings(m, 3.0, 0.3, c.Secondary, c.Accent, 2.6)
end

BUILD.AstroCat = function(m, c)
	ell(m, "Body", 2.4, 2.1, 2.6, 0, 1.35, 0.3, c.Primary)
	ell(m, "Suit", 2.5, 1.0, 2.7, 0, 1.0, 0.3, c.Secondary)
	ell(m, "Head", 2.5, 2.3, 2.2, 0, 3.0, -0.5, c.Primary)
	eyes(m, 3.0, -0.5, 1.25, 1.15, 1.1, 0.55, 0.05, 0.3, c.Accent, false)
	pointyEars(m, 2.55, c.Primary, c.Accent)
	ell(m, "Helmet", 3.2, 3.0, 3.0, 0, 3.05, -0.45, c.Secondary:Lerp(c.Accent, 0.4)).Transparency = 0.7
	ell(m, "Tail", 0.45, 0.45, 2.2, 0.4, 1.6, 1.9, c.Primary, nil, -40, 20)
	both(function(s)
		ell(m, "Paw", 0.8, 0.6, 1.0, s * 0.6, 0.35, -0.6, c.Secondary)
	end)
end

BUILD.StarHamster = function(m, c)
	ell(m, "Body", 3.0, 2.9, 2.8, 0, 1.5, 0, c.Primary)
	ell(m, "Belly", 2.0, 1.9, 1.2, 0, 1.25, -0.95, c.Secondary)
	eyes(m, 1.5, 0, 1.5, 1.45, 1.4, 0.6, 0.55, 0.28, nil, false)
	both(function(s)
		ell(m, "Cheek", 1.0, 0.85, 0.8, s * 0.95, 1.7, -0.9, c.Secondary)
		ell(m, "Ear", 0.75, 0.75, 0.3, s * 0.85, 2.95, -0.1, c.Primary:Lerp(BLUSH, 0.4))
		ell(m, "Paw", 0.5, 0.4, 0.5, s * 0.45, 1.25, -1.35, c.Secondary)
	end)
	ell(m, "Nose", 0.25, 0.2, 0.2, 0, 1.92, -1.42, BLUSH)
	ell(m, "Helmet", 3.6, 3.5, 3.4, 0, 1.65, 0, c.Accent, "Accent").Transparency = 0.72
	ell(m, "Star", 0.55, 0.55, 0.55, 0, 3.5, 0, c.Accent:Lerp(WHITE, 0.5), "Accent")
end

BUILD.CloudSlime = function(m, c)
	ell(m, "Body", 3.4, 2.4, 3.2, 0, 1.2, 0, c.Primary)
	ell(m, "Top", 1.9, 1.4, 1.8, 0, 2.45, 0.1, c.Primary)
	ell(m, "Drip", 1.1, 1.3, 1.0, 1.25, 1.0, -0.6, c.Secondary)
	eyes(m, 1.2, 0, 1.7, 1.2, 1.6, 0.62, 0.15, 0.3, nil, true)
	for i = -1, 1 do
		ell(m, "Puff", 0.85, 0.7, 0.85, i * 0.55, 3.1, 0.15 + math.abs(i) * 0.1, c.Accent, "Accent")
	end
end

BUILD.AlienJelly = function(m, c)
	ell(m, "Body", 3.0, 2.4, 3.0, 0, 2.7, 0, c.Primary)
	ell(m, "Rim", 3.2, 0.6, 3.2, 0, 1.75, 0, c.Primary:Lerp(c.Secondary, 0.4))
	eyes(m, 2.7, 0, 1.5, 1.2, 1.5, 0.55, -0.15, 0.28, nil, true)
	for i = 0, 4 do
		local a = i / 5 * math.pi * 2 + 0.3
		ell(m, "Tentacle", 0.38, 1.7, 0.38, math.cos(a) * 0.95, 0.95, math.sin(a) * 0.95, c.Secondary, nil, 0, 0, math.cos(a) * 10)
	end
	for i = 0, 2 do
		ell(m, "Spot", 0.45, 0.45, 0.2, -0.7 + i * 0.7, 3.55 - math.abs(i - 1) * 0.2, -0.9, c.Accent, "Accent")
	end
end

BUILD.OrbitDrone = function(m, c)
	ell(m, "Body", 2.8, 2.8, 2.8, 0, 2.0, 0, c.Primary)
	ell(m, "Lens", 1.4, 1.4, 0.6, 0, 2.15, -1.25, c.Secondary, "Accent")
	ell(m, "Pupil", 0.6, 0.6, 0.3, 0, 2.15, -1.52, EYE)
	ell(m, "Shine", 0.25, 0.25, 0.15, 0.2, 2.35, -1.66, WHITE)
	disc(m, "OrbitRing", 0.2, 4.4, 0, 2.0, 0, c.Accent)
	disc(m, "Antenna", 0.9, 0.18, 0, 3.75, 0, c.Accent)
	ell(m, "AntennaTip", 0.45, 0.45, 0.45, 0, 4.25, 0, c.Secondary, "Accent")
end

BUILD.CraterGolem = function(m, c)
	box(m, "Body", 3.2, 2.6, 2.2, 0, 2.1, 0, c.Primary)
	box(m, "Head", 1.9, 1.5, 1.7, 0, 4.1, -0.25, c.Primary)
	both(function(s)
		box(m, "Arm", 1.0, 2.3, 1.1, s * 2.15, 1.75, -0.1, c.Primary:Lerp(EYE, 0.15), nil, 0, 0, s * -6)
		box(m, "Leg", 1.0, 0.9, 1.1, s * 0.8, 0.45, 0, c.Primary:Lerp(EYE, 0.15))
		box(m, "Eye", 0.42, 0.3, 0.2, s * 0.45, 4.2, -1.12, c.Accent, "Accent").Material = Enum.Material.Neon
		wedge(m, "Crystal", 0.5, 1.2, 0.6, s * 1.25, 3.7, 0.3, c.Secondary, "Accent", 0, 0, s * -20)
	end)
	wedge(m, "Crystal", 0.6, 1.5, 0.7, 0, 3.6, 0.95, c.Secondary, "Accent")
end

BUILD.GalaxyShark = function(m, c)
	ell(m, "Body", 2.3, 2.1, 4.6, 0, 2.2, 0.2, c.Primary)
	ell(m, "Belly", 1.7, 1.2, 3.6, 0, 1.75, -0.05, c.Secondary)
	eyes(m, 2.2, 0.2, 1.15, 1.05, 2.3, 0.62, 0.25, 0.26, nil, false)
	wedge(m, "Fin", 0.3, 1.4, 1.5, 0, 3.6, 0.6, c.Primary)
	wedge(m, "TailFin", 0.3, 1.6, 1.0, 0, 2.95, 2.8, c.Primary)
	wedge(m, "TailFin", 0.3, 1.3, 1.0, 0, 1.55, 2.8, c.Primary, nil, 180, 180)
	both(function(s)
		ell(m, "SideFin", 1.1, 0.22, 0.9, s * 1.35, 1.65, 0.1, c.Primary, nil, 0, s * 20, s * -30)
	end)
	box(m, "Teeth", 0.9, 0.12, 0.12, 0, 1.75, -2.05, c.Accent, "Accent")
	for i = 0, 2 do
		ell(m, "Star", 0.3, 0.3, 0.2, -0.4 + i * 0.45, 2.7 + (i % 2) * 0.25, -1.0 + i * 0.8, c.Accent, "Accent")
	end
end

local function dragon(m: Model, c: Colors, wingColor: Color3, horns: number)
	ell(m, "Body", 2.5, 2.4, 3.1, 0, 1.9, 0.3, c.Primary)
	ell(m, "Belly", 1.7, 1.7, 1.6, 0, 1.6, -0.75, c.Secondary)
	ell(m, "Head", 2.1, 1.9, 2.2, 0, 3.55, -1.3, c.Primary)
	ell(m, "Snout", 1.3, 0.9, 1.1, 0, 3.25, -2.3, c.Primary)
	eyes(m, 3.55, -1.3, 1.05, 0.95, 1.1, 0.48, 0.15, 0.25, nil, false)
	both(function(s)
		for i = 1, horns do
			ell(m, "Horn", 0.3, 1.1 - i * 0.15, 0.3, s * (0.45 + i * 0.25), 4.35 + i * 0.1, -0.95 + i * 0.35, c.Secondary, nil, 35, 0, s * -25)
		end
		ell(m, "Wing", 0.3, 2.0, 2.8, s * 1.7, 3.0, 0.7, wingColor, "Accent", -20, s * 15, s * -50)
		ell(m, "Leg", 0.8, 1.2, 0.9, s * 0.8, 0.55, -0.3, c.Primary)
	end)
	for i = 0, 2 do
		wedge(m, "Spike", 0.25, 0.6, 0.7, 0, 3.05 - i * 0.15, 0.1 + i * 0.75, c.Accent, "Accent")
	end
	tailChain(m, 1.5, 1.4, c.Primary, c.Secondary, 3)
end

BUILD.StormDragon = function(m, c)
	dragon(m, c, c.Secondary, 1)
end

BUILD.NebulaDragon = function(m, c)
	dragon(m, c, c.Accent, 2)
	for i = 0, 4 do
		local a = i / 5 * math.pi * 2
		ell(m, "Crown", 0.3, 0.3, 0.3, math.cos(a) * 0.55, 4.95, -1.2 + math.sin(a) * 0.55, c.Secondary, "Accent")
	end
end

BUILD.LightningGriffin = function(m, c)
	ell(m, "Body", 2.5, 2.2, 3.1, 0, 1.9, 0.4, c.Primary)
	ell(m, "Chest", 2.0, 2.0, 1.4, 0, 2.3, -0.75, c.Accent)
	ell(m, "Head", 1.9, 1.9, 1.9, 0, 3.6, -1.1, c.Accent)
	wedge(m, "Beak", 0.55, 0.65, 0.8, 0, 3.4, -2.25, c.Secondary, nil, 180, 180)
	eyes(m, 3.6, -1.1, 0.95, 0.95, 0.95, 0.45, 0.15, 0.24, nil, false)
	featherWings(m, 3.0, 0.5, c.Primary, c.Secondary, 2.8)
	both(function(s)
		ell(m, "Leg", 0.7, 1.2, 0.8, s * 0.75, 0.55, -0.5, c.Secondary)
		ell(m, "Leg", 0.75, 1.2, 0.8, s * 0.75, 0.55, 1.2, c.Primary)
		wedge(m, "EarTuft", 0.2, 0.7, 0.5, s * 0.5, 4.5, -0.8, c.Accent, nil, -20)
	end)
	ell(m, "Tail", 0.35, 0.35, 1.8, 0, 2.1, 2.5, c.Primary, nil, -30)
	ell(m, "TailTuft", 0.7, 0.7, 0.7, 0, 2.55, 3.35, c.Secondary, "Accent")
end

-- Day 16: sections 7 to 9 ----------------------------------------------------------------------------------------

BUILD.MagmaHound = function(m, c)
	wolf(m, c, c.Secondary)
	both(function(s)
		wedge(m, "Crack", 0.15, 1.0, 0.6, s * 1.27, 1.7, 0.3, c.Secondary, "Accent", 0, 0, -20).Material = Enum.Material.Neon
	end)
	ell(m, "TailFlame", 0.8, 1.0, 0.8, 0, 2.75, 3.25, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.LavaTortoise = function(m, c)
	local skin = c.Primary:Lerp(WHITE, 0.25)
	ell(m, "Shell", 3.4, 2.0, 3.4, 0, 1.6, 0.2, c.Primary)
	ell(m, "Volcano", 2.0, 1.6, 2.0, 0, 2.6, 0.2, c.Primary:Lerp(EYE, 0.2))
	disc(m, "Crater", 0.2, 1.0, 0, 3.4, 0.2, c.Secondary, "Accent").Material = Enum.Material.Neon
	box(m, "Lava", 0.3, 1.2, 0.15, 0, 2.4, -0.7, c.Secondary, "Accent", -30).Material = Enum.Material.Neon
	ell(m, "Head", 1.5, 1.4, 1.5, 0, 1.5, -2.0, skin)
	eyes(m, 1.6, -2.0, 0.75, 0.7, 0.75, 0.35, 0.1, 0.2, nil, true)
	both(function(s)
		for _, z in { -0.9, 1.2 } do
			ell(m, "Leg", 0.8, 1.0, 0.8, s * 1.1, 0.5, z, skin)
		end
	end)
end

BUILD.PlasmaRex = function(m, c)
	ell(m, "Body", 2.6, 2.4, 3.0, 0, 2.0, 0.4, c.Primary)
	ell(m, "Belly", 1.8, 1.8, 1.4, 0, 1.8, -0.65, c.Secondary)
	ell(m, "Head", 2.4, 2.0, 2.4, 0, 3.8, -1.0, c.Primary)
	eyes(m, 3.9, -1.0, 1.2, 1.0, 1.2, 0.5, 0.2, 0.26, nil, true)
	box(m, "Teeth", 1.0, 0.14, 0.14, 0, 3.2, -2.15, WHITE)
	both(function(s)
		ell(m, "Leg", 1.0, 1.4, 1.1, s * 0.8, 0.7, 0.5, c.Primary)
		ell(m, "Arm", 0.4, 0.7, 0.4, s * 0.95, 2.2, -0.75, c.Primary)
	end)
	for i = 0, 2 do
		wedge(m, "Plate", 0.3, 0.8 - i * 0.1, 0.8, 0, 3.2 - i * 0.2, 0.4 + i * 0.8, c.Accent, "Accent").Material = Enum.Material.Neon
	end
	tailChain(m, 1.8, 1.6, c.Primary, c.Primary, 3)
end

BUILD.EmberWyrm = function(m, c)
	dragon(m, c, c.Secondary, 2)
	ell(m, "Heart", 0.6, 0.6, 0.3, 0, 1.7, -1.5, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.SnowPenguin = function(m, c)
	local scarf = Color3.fromRGB(84, 196, 255)
	bird(m, c, c.Primary, false)
	disc(m, "Scarf", 0.35, 2.95, 0, 1.45, 0, scarf)
	box(m, "ScarfEnd", 0.4, 1.0, 0.15, 0.55, 0.95, -1.35, scarf)
end

BUILD.FrostYeti = function(m, c)
	local ice = c.Secondary:Lerp(WHITE, 0.3)
	ell(m, "Body", 3.0, 2.8, 2.4, 0, 2.0, 0, c.Primary)
	ell(m, "Head", 2.4, 2.1, 2.1, 0, 3.9, -0.3, c.Primary)
	ell(m, "Face", 1.6, 1.3, 0.6, 0, 3.8, -1.2, c.Secondary)
	eyes(m, 3.8, -1.2, 0.8, 0.65, 0.3, 0.38, 0.05, 0.2, nil, true)
	both(function(s)
		ell(m, "Arm", 1.0, 2.4, 1.1, s * 1.75, 1.5, -0.1, c.Primary, nil, 0, 0, s * -8)
		ell(m, "Hand", 0.9, 0.6, 1.0, s * 1.9, 0.35, -0.2, c.Secondary)
		ell(m, "Leg", 1.0, 1.0, 1.1, s * 0.7, 0.5, 0.1, c.Primary)
		ell(m, "Foot", 1.0, 0.4, 1.2, s * 0.7, 0.2, -0.1, c.Secondary)
		wedge(m, "Horn", 0.3, 0.7, 0.4, s * 0.85, 5.0, -0.3, c.Accent)
		wedge(m, "Crystal", 0.4, 0.9, 0.5, s * 1.6, 3.3, 0.3, ice, "Accent", 0, 0, s * -20).Material = Enum.Material.Neon
	end)
end

BUILD.CrystalWhale = function(m, c)
	ell(m, "Body", 3.0, 2.4, 4.2, 0, 2.2, 0.2, c.Primary)
	ell(m, "Belly", 2.4, 1.2, 3.2, 0, 1.5, 0, c.Secondary)
	eyes(m, 2.2, 0.2, 1.5, 1.2, 2.1, 0.7, 0.2, 0.28, nil, true)
	ell(m, "Tail", 1.2, 1.1, 1.8, 0, 2.5, 2.0, c.Primary, nil, -20)
	for i = -1, 1 do
		wedge(m, "Crystal", 0.4, 1.2 - math.abs(i) * 0.3, 0.6, i * 0.6, 3.7, -0.2 + math.abs(i) * 0.3, c.Secondary, "Accent").Material = Enum.Material.Neon
	end
	both(function(s)
		ell(m, "Fin", 1.2, 0.22, 0.8, s * 1.55, 1.9, -0.6, c.Primary, nil, 0, 0, s * -20)
		ell(m, "Fluke", 1.5, 0.25, 0.8, s * 0.75, 2.9, 2.6, c.Accent, "Accent", 0, 0, s * -15)
	end)
	disc(m, "Ring", 0.2, 4.6, 0, 1.6, 0.2, c.Accent, "Accent")
end

BUILD.AuroraStag = function(m, c)
	horse(m, c, WHITE)
	both(function(s)
		ell(m, "Antler", 0.3, 1.6, 0.3, s * 0.6, 5.5, -1.3, c.Secondary, "Accent", 0, 0, s * -25).Material = Enum.Material.Neon
		ell(m, "Tine", 0.25, 0.9, 0.25, s * 1.05, 6.0, -1.4, c.Accent, "Accent", 0, 0, s * -55).Material = Enum.Material.Neon
		ell(m, "AntlerTip", 0.25, 0.8, 0.25, s * 0.85, 6.5, -1.2, c.Accent, "Accent", 0, 0, s * -10).Material = Enum.Material.Neon
		ell(m, "Spot", 0.15, 0.4, 0.4, s * 1.25, 2.5, 0.4, c.Secondary, "Accent").Material = Enum.Material.Neon
	end)
end

BUILD.HoverBot = function(m, c)
	ell(m, "Body", 3.0, 3.0, 3.0, 0, 2.3, 0, c.Primary)
	ell(m, "Visor", 2.4, 1.1, 1.0, 0, 2.5, -1.1, EYE)
	both(function(s)
		ell(m, "Eye", 0.5, 0.55, 0.2, s * 0.5, 2.55, -1.62, c.Secondary, "Accent").Material = Enum.Material.Neon
		add(m, "Ear", "Cyl", Vector3.new(0.35, 1.1, 1.1), CFrame.new(s * 1.55, 2.4, 0), c.Accent)
	end)
	disc(m, "HoverRing", 0.25, 3.0, 0, 0.6, 0, Color3.fromRGB(176, 186, 210))
	disc(m, "Antenna", 0.6, 0.15, 0, 4.0, 0, Color3.fromRGB(176, 186, 210))
	ell(m, "AntennaTip", 0.45, 0.45, 0.45, 0, 4.35, 0, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.CyberAlien = function(m, c)
	ell(m, "Body", 1.8, 2.0, 1.6, 0, 1.5, 0, c.Secondary)
	ell(m, "Badge", 0.5, 0.5, 0.2, 0, 1.6, -0.8, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "Head", 3.2, 2.6, 2.6, 0, 3.7, -0.2, c.Primary)
	eyes(m, 3.7, -0.2, 1.6, 1.3, 1.3, 0.65, -0.05, 0.4, nil, true)
	ell(m, "Band", 3.0, 0.35, 2.4, 0, 4.55, -0.2, c.Secondary)
	ell(m, "Lens", 0.9, 0.25, 0.2, 0, 4.55, -1.35, c.Accent, "Accent").Material = Enum.Material.Neon
	both(function(s)
		ell(m, "Leg", 0.6, 0.9, 0.6, s * 0.4, 0.45, 0, c.Secondary)
		ell(m, "Arm", 0.4, 1.0, 0.4, s * 1.0, 1.5, -0.1, c.Secondary, nil, 0, 0, s * -25)
		ell(m, "Hand", 0.45, 0.45, 0.45, s * 1.2, 1.0, -0.2, c.Primary)
		ell(m, "Antenna", 0.15, 1.2, 0.15, s * 0.7, 5.3, -0.2, c.Secondary, nil, 0, 0, s * -20)
		ell(m, "AntennaTip", 0.5, 0.5, 0.5, s * 0.95, 5.9, -0.2, c.Accent, "Accent").Material = Enum.Material.Neon
	end)
end

BUILD.LaserPanther = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.55, 0.2, 0.26, c.Accent, false)
	pointyEars(m, hy, c.Primary, c.Secondary, 1.0)
	box(m, "Spine", 0.25, 0.12, 2.0, 0, 2.62, 0.3, c.Accent, "Accent").Material = Enum.Material.Neon
	both(function(s)
		for i = 0, 2 do
			wedge(m, "Stripe", 0.12, 0.9, 0.25, s * 1.26, 1.65, -0.3 + i * 0.6, c.Secondary, "Accent", 0, 0, s * 20).Material = Enum.Material.Neon
		end
	end)
	ell(m, "Tail", 0.6, 0.6, 2.4, 0, 2.6, 2.2, c.Primary, nil, -40)
	ell(m, "TailTip", 0.7, 0.7, 0.7, 0, 3.4, 3.1, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.SaucerSquid = function(m, c)
	ell(m, "Body", 2.4, 3.0, 2.4, 0, 2.6, 0, c.Primary)
	eyes(m, 2.4, 0, 1.2, 1.5, 1.2, 0.5, 0, 0.28, nil, true)
	disc(m, "Saucer", 0.35, 4.4, 0, 4.0, 0, Color3.fromRGB(204, 212, 232))
	ell(m, "Dome", 1.4, 1.0, 1.4, 0, 4.4, 0, Color3.fromRGB(176, 255, 226))
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		ell(m, "Light", 0.3, 0.2, 0.3, math.cos(a) * 2.05, 3.9, math.sin(a) * 2.05, c.Secondary, "Accent").Material = Enum.Material.Neon
	end
	for i = 0, 5 do
		local a = (i + 0.5) / 6 * math.pi * 2
		ell(m, "Tentacle", 0.4, 1.6, 0.4, math.cos(a) * 0.75, 0.9, math.sin(a) * 0.75, c.Primary, nil, 0, 0, math.cos(a) * 15)
		ell(m, "TentacleTip", 0.45, 0.45, 0.45, math.cos(a) * 0.95, 0.2, math.sin(a) * 0.95, c.Secondary, "Accent").Material = Enum.Material.Neon
	end
	both(function(s)
		ell(m, "Fin", 0.25, 0.9, 1.0, s * 1.3, 3.3, 0, c.Primary, nil, 0, 0, s * -30)
	end)
end

local function generic(m: Model, c: Colors)
	ell(m, "Body", 3.2, 2.6, 3.0, 0, 1.3, 0, c.Primary)
	eyes(m, 1.3, 0, 1.6, 1.3, 1.5, 0.6, 0.2, 0.3, nil, true)
end

-- Builds the procedural pet for a species def ({ Id, Colors, ... }); unknown ids get a plain blob.
function Fallback.Pet(def: { Id: string, Colors: Colors }?): Model
	local m = Instance.new("Model")
	local c: Colors = if def then def.Colors else { Primary = Color3.fromRGB(200, 200, 210), Secondary = WHITE, Accent = BLUSH }
	m.Name = if def then def.Id else "UnknownPet"
	local fn = if def then BUILD[def.Id] else nil
	if fn then
		fn(m, c)
	else
		generic(m, c)
	end
	local root = add(m, "Root", "Block", Vector3.new(0.2, 0.2, 0.2), CFrame.new(0, 0, 0), WHITE)
	root.Transparency = 1
	root.CastShadow = false
	m.PrimaryPart = root
	return m
end

-- Wing fallback: two layered feather / shard planes per side in WingsConfig colours. Root = the back attach point
-- (between the wing roots); the wings spread on +-X, sweep up and sit a little behind (+Z). AttachCFrame attribute is
-- relative to UpperTorso (R15) / Torso (R6).
function Fallback.Wing(def: { Tier: number, Id: string, Colors: { Primary: Color3, Secondary: Color3, Trail: Color3 } }): Model
	local m = Instance.new("Model")
	m.Name = def.Id
	local p, s2 = def.Colors.Primary, def.Colors.Secondary
	local tier = def.Tier
	both(function(s)
		for layer = 1, 2 do
			local len = if layer == 1 then 3.6 else 2.5
			for i = 0, 2 do -- three feathers / shards fanned per layer
				local ang = 18 + i * 24 + (layer - 1) * 8
				local cf = CFrame.new(s * 0.35, 0.2, 0.25 + layer * 0.12) * CFrame.Angles(0, 0, RAD(s * ang)) * CFrame.new(s * len * 0.5, 0, 0)
				local col = if layer == 1 then p else s2
				local w = len * (0.36 - i * 0.04)
				if tier == 3 or tier == 5 then -- thunder / lunar crystal shards
					add(m, "Shard", "Wedge", Vector3.new(0.22, w, len), cf * CFrame.Angles(0, s * RAD(90), 0), col)
				elseif tier == 4 then -- aero jet plates
					add(m, "Plate", "Block", Vector3.new(len, w * 0.7, 0.25), cf, col)
				else -- feathers (starter, prism, galaxy)
					add(m, "Feather", "Ball", Vector3.new(len, w, 0.22), cf, col)
				end
			end
		end
		if tier == 4 then
			add(m, "Thruster", "Cyl", Vector3.new(1.0, 0.7, 0.7), CFrame.new(s * 0.9, -0.2, 0.55) * CFrame.Angles(0, math.pi / 2, 0), s2)
		elseif tier == 6 then
			add(m, "Trim", "Ball", Vector3.new(3.8, 0.35, 0.3), CFrame.new(s * 0.35, 0.2, 0.2) * CFrame.Angles(0, 0, RAD(s * 32)) * CFrame.new(s * 1.9, 0.55, 0), s2)
		end
	end)
	add(m, "Spine", "Ball", Vector3.new(0.8, 1.0, 0.45), CFrame.new(0, 0.2, 0.25), s2)
	local root = add(m, "Root", "Block", Vector3.new(0.2, 0.2, 0.2), CFrame.new(0, 0, 0), WHITE)
	root.Transparency = 1
	root.CastShadow = false
	m.PrimaryPart = root
	m:SetAttribute("AttachCFrame", CFrame.new(0, 0.25, 0.6))
	return m
end

Fallback.Species = BUILD -- exposed for tests: every PetsConfig id should have an entry

return Fallback
