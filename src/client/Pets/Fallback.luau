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

-- Section 1, Day 17 wave 1: primitive fallbacks for src/client/Pets/Fallback.luau (paste after the existing BUILD entries).
-- Only the file's own helpers (ell, box, wedge, disc, both, frontZ, eyes, quad, snout, featherWings) and EYE / WHITE / BLUSH.

BUILD.CloverLadybug = function(m, c)
	ell(m, "Body", 2.9, 1.9, 3.1, 0, 1.25, 0.3, c.Secondary)
	both(function(s)
		ell(m, "Shell", 1.6, 1.9, 3.2, s * 0.72, 1.65, 0.35, c.Primary, nil, 0, 0, s * -8) -- the two wing cases, split down the back
		for _, p in { { 0.75, 2.15, -0.4 }, { 0.95, 1.9, 0.8 }, { 0.42, 2.45, 0.55 } } do
			ell(m, "Spot", 0.55, 0.3, 0.55, s * p[1], p[2], p[3], c.Secondary)
		end
		ell(m, "Wing", 2.0, 0.12, 1.3, s * 1.7, 2.1, 0.7, Color3.fromRGB(225, 242, 255), nil, 0, s * 20, s * 15).Transparency = 0.4
		ell(m, "Antenna", 0.12, 0.9, 0.12, s * 0.32, 2.35, -1.5, c.Secondary, nil, -20, 0, s * -15)
		ell(m, "AntennaTip", 0.32, 0.32, 0.32, s * 0.45, 2.8, -1.68, c.Primary)
		for _, z in { -0.5, 0.2, 0.9 } do
			ell(m, "Leg", 0.3, 0.55, 0.3, s * 0.85, 0.28, z, c.Secondary)
		end
	end)
	ell(m, "Head", 2.0, 1.6, 1.5, 0, 1.4, -1.35, c.Secondary)
	eyes(m, 1.4, -1.35, 1.0, 0.8, 0.75, 0.42, 0.1, 0.24, WHITE, true)
	ell(m, "Stalk", 0.15, 1.1, 0.15, 0, 2.85, 0.6, c.Accent:Lerp(EYE, 0.3))
	for i = 0, 3 do -- the four-leaf clover
		local a = i / 4 * math.pi * 2 + math.pi / 4
		ell(m, "Leaf", 0.75, 0.15, 0.75, math.cos(a) * 0.38, 3.4, 0.6 + math.sin(a) * 0.38, c.Accent, "Accent")
	end
end

BUILD.BalloonPiglet = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	ell(m, "Head", 2.5, 2.3, 2.2, 0, hy, -1.0, c.Primary)
	snout(m, hy, c.Primary:Lerp(BLUSH, 0.4), c.Primary:Lerp(EYE, 0.35))
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.55, 0.3, 0.26, nil, true)
	both(function(s)
		ell(m, "Ear", 0.8, 0.9, 0.3, s * 0.85, hy + 1.0, -1.1, c.Primary, nil, -35, 0, s * -40)
		ell(m, "Trotter", 0.8, 0.3, 0.8, s * 0.75, 0.15, -0.6, c.Secondary)
		ell(m, "Trotter", 0.8, 0.3, 0.8, s * 0.75, 0.15, 1.15, c.Secondary)
	end)
	featherWings(m, 2.6, 0.3, c.Secondary, WHITE, 1.1)
	ell(m, "Ribbon", 2.6, 0.4, 3.2, 0, 1.6, 0.3, c.Accent, "Accent")
	ell(m, "Tail", 0.4, 0.4, 0.4, 0, 2.0, 1.95, c.Primary)
	ell(m, "Tail", 0.3, 0.3, 0.3, 0, 2.3, 2.05, c.Primary)
	-- the bunch of three balloons on strings from a knot on its back
	local knot = Vector3.new(0, 2.6, 0.3)
	local tints = { c.Accent, Color3.fromRGB(200, 170, 255), Color3.fromRGB(150, 240, 200) }
	for i, b in { { 0, 6.3, 0.4 }, { -1.0, 5.7, 0.0 }, { 1.0, 5.85, 0.7 } } do
		local top = Vector3.new(b[1], b[2] - 0.85, b[3])
		local mid = (knot + top) / 2
		local d = top - knot
		local cord = box(m, "String", 0.05, d.Magnitude, 0.05, 0, 0, 0, WHITE)
		cord.CFrame = CFrame.lookAt(mid, mid + d) * CFrame.Angles(math.pi / 2, 0, 0)
		ell(m, "Balloon", 1.5, 1.75, 1.5, b[1], b[2], b[3], tints[i], if i == 1 then "Accent" else nil)
		ell(m, "BalloonShine", 0.35, 0.5, 0.2, b[1] + 0.35, b[2] + 0.35, b[3] - 0.68, WHITE)
	end
end

BUILD.ZephyrDragonfly = function(m, c)
	ell(m, "Body", 1.9, 1.7, 2.0, 0, 1.6, 0.1, c.Primary)
	ell(m, "Belly", 1.4, 1.0, 1.4, 0, 1.2, -0.2, c.Secondary)
	ell(m, "Head", 2.3, 1.9, 1.7, 0, 2.1, -1.3, c.Primary)
	both(function(s)
		ell(m, "EyeBall", 1.2, 1.2, 1.2, s * 0.68, 2.65, -1.45, c.Primary:Lerp(EYE, 0.25)) -- the big bubble eyes
		for _, w in { { -0.5, 18 }, { 0.6, -14 } } do -- fore and hind wing: an X seen from the front
			local wing = ell(m, "Wing", 3.2, 0.12, 0.95, s * 2.2, 2.3 + w[2] / 40, w[1], c.Secondary, nil, 0, s * -w[2], s * w[2])
			wing.Transparency = 0.35
			box(m, "Vein", 2.8, 0.06, 0.08, s * 2.2, 2.32 + w[2] / 40, w[1], c.Accent, "Accent", 0, s * -w[2], s * w[2]).Material = Enum.Material.Neon
		end
		for _, z in { -0.4, 0.1, 0.55 } do
			ell(m, "Leg", 0.28, 0.75, 0.28, s * 0.55, 0.4, z, c.Primary:Lerp(EYE, 0.3))
		end
	end)
	eyes(m, 2.1, -1.3, 1.15, 0.95, 0.85, 0.5, 0.1, 0.26, nil, true)
	for i = 1, 7 do -- the bead tail curling up over the back
		local a = (i - 1) / 6 * math.pi * 0.8
		local y, z = 1.6 + math.sin(a) * 2.2, 1.1 + math.cos(a) * 1.4 - 0.2 * i / 7
		ell(m, "Bead", 0.75 - i * 0.04, 0.75 - i * 0.04, 0.75 - i * 0.04, 0, y, z, c.Primary)
		if i < 7 then
			ell(m, "TailRing", 0.6, 0.2, 0.6, 0, y + 0.3, z - 0.1, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end
	disc(m, "Hub", 0.3, 0.45, 0, 4.25, 0.1, c.Accent, "Accent").Material = Enum.Material.Neon
	for i = 0, 3 do -- the wind pinwheel
		local a = i / 4 * math.pi * 2
		ell(m, "Blade", 1.2, 0.12, 0.45, math.cos(a) * 0.6, 4.3, 0.1 + math.sin(a) * 0.6, c.Secondary, nil, 25, -math.deg(a), 0)
	end
end

BUILD.SunrisePeacock = function(m, c)
	-- the sunrise fan behind it: gold feathers in a half circle, each with a glowing cyan eye-spot
	local base = Vector3.new(0, 2.0, 1.4)
	ell(m, "Sun", 3.4, 3.4, 0.3, base.X, base.Y + 0.3, base.Z + 0.1, c.Primary:Lerp(WHITE, 0.35))
	for i = 0, 10 do
		local th = math.rad(-85 + i * 17)
		local dir = Vector3.new(-math.sin(th), math.cos(th), 0)
		local p = base + dir * 1.9
		ell(m, "Feather", 1.0, 3.6, 0.25, p.X, p.Y, p.Z, c.Primary, nil, 0, 0, math.deg(th))
		local e = base + dir * 3.2
		ell(m, "EyeSpot", 0.75, 0.75, 0.2, e.X, e.Y, e.Z - 0.12, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "EyeSpotCore", 0.3, 0.3, 0.12, e.X, e.Y, e.Z - 0.22, EYE)
	end
	ell(m, "Body", 2.4, 2.7, 2.3, 0, 1.75, 0, c.Secondary)
	ell(m, "Collar", 2.0, 0.4, 1.9, 0, 2.9, -0.05, c.Primary, "Accent")
	ell(m, "Head", 2.0, 1.9, 1.8, 0, 3.75, -0.45, c.Secondary)
	eyes(m, 3.75, -0.45, 1.0, 0.95, 0.9, 0.42, 0.12, 0.24, nil, true)
	wedge(m, "Beak", 0.4, 0.35, 0.55, 0, 3.55, -1.4, c.Primary, nil, 180)
	for i = -2, 2 do -- the gold crest
		ell(m, "CrestStalk", 0.08, 0.7, 0.08, i * 0.18, 4.9, -0.4, c.Primary, nil, 0, 0, i * -12)
		ell(m, "CrestBall", 0.25, 0.25, 0.25, i * 0.26, 5.25, -0.4, c.Primary, "Accent")
	end
	both(function(s)
		ell(m, "Wing", 0.5, 1.8, 1.6, s * 1.15, 1.9, 0.1, c.Secondary:Lerp(c.Primary, 0.15), nil, 0, 0, s * 12)
		ell(m, "Leg", 0.22, 0.7, 0.22, s * 0.5, 0.45, -0.1, Color3.fromRGB(150, 150, 160))
		ell(m, "Foot", 0.6, 0.2, 0.8, s * 0.5, 0.1, -0.3, Color3.fromRGB(150, 150, 160))
	end)
end

-- Section 2, Day 17 wave 1: primitive fallbacks for src/client/Pets/Fallback.luau (paste after the existing BUILD entries).
-- Only the file's own helpers (ell, box, disc, both, frontZ, eyes, quad) and EYE / WHITE / BLUSH.

BUILD.GumdropFrog = function(m, c)
	ell(m, "Body", 3.2, 2.2, 3.0, 0, 1.2, 0.3, c.Primary)
	ell(m, "Belly", 2.3, 1.5, 1.3, 0, 1.0, -0.85, c.Secondary)
	ell(m, "Head", 3.0, 1.6, 2.2, 0, 2.3, -0.4, c.Primary)
	ell(m, "Mouth", 2.6, 0.1, 1.9, 0, 1.95, -0.55, EYE) -- the smile as wide as the body, a slab that follows the head's curve
	ell(m, "Tongue", 0.5, 0.1, 0.3, 0, 1.92, -1.42, BLUSH)
	both(function(s)
		ell(m, "EyeBump", 1.05, 1.05, 1.0, s * 0.8, 3.1, -0.7, c.Primary) -- the eyes sit on top of the head
		ell(m, "Haunch", 1.2, 1.2, 1.6, s * 1.25, 0.85, 0.75, c.Primary)
		ell(m, "BackFoot", 1.1, 0.3, 1.6, s * 1.35, 0.15, 0.45, c.Primary)
		ell(m, "FrontLeg", 0.55, 1.0, 0.55, s * 0.85, 0.5, -0.9, c.Primary)
		ell(m, "FrontFoot", 0.8, 0.25, 0.8, s * 0.9, 0.12, -1.15, c.Primary)
		ell(m, "Nostril", 0.12, 0.1, 0.1, s * 0.25, 2.55, -1.42, EYE)
	end)
	eyes(m, 3.1, -0.7, 3.0, 0.5, 0.5, 0.8, 0, 0.27, nil, false)
	both(function(s)
		ell(m, "Blush", 0.4, 0.22, 0.12, s * 1.05, 2.3, frontZ(-0.4, 1.5, 0.8, 1.1, 1.05, 0), BLUSH)
	end)
	for _, p in { { 0, 2.14, 1.0 }, { 0.65, 2.07, 0.9 }, { -0.6, 2.0, 1.1 }, { 0.3, 1.74, 1.55 }, { -0.45, 1.62, 1.6 } } do
		ell(m, "Sugar", 0.32, 0.2, 0.32, p[1], p[2], p[3], c.Accent, "Accent") -- the lemon sugar spots
	end
end

BUILD.SherbetMacaw = function(m, c)
	ell(m, "Body", 2.8, 3.3, 2.7, 0, 1.95, 0, c.Primary)
	both(function(s)
		ell(m, "FacePatch", 0.95, 0.85, 0.3, s * 0.6, 2.5, frontZ(0, 1.4, 1.65, 1.35, 0.6, 0.55) + 0.12, WHITE)
		ell(m, "Wing", 0.5, 2.0, 1.8, s * 1.45, 1.75, 0.25, c.Secondary, nil, 0, 0, s * 12)
		ell(m, "WingTip", 0.45, 1.3, 1.2, s * 1.5, 1.25, 0.6, c.Accent, "Accent", 0, 0, s * 12)
		ell(m, "Foot", 0.6, 0.26, 0.8, s * 0.55, 0.13, -0.3, Color3.fromRGB(70, 70, 80))
	end)
	eyes(m, 1.95, 0, 1.4, 1.65, 1.35, 0.6, 0.55, 0.26, nil, false)
	ell(m, "Beak", 0.8, 1.0, 0.9, 0, 2.15, -1.45, Color3.fromRGB(245, 235, 215)) -- the big hooked beak
	ell(m, "BeakHook", 0.4, 0.55, 0.4, 0, 1.75, -1.8, Color3.fromRGB(245, 235, 215))
	ell(m, "LowerBeak", 0.6, 0.4, 0.55, 0, 1.75, -1.35, EYE)
	for i = -1, 1 do -- three tail feathers longer than the body
		ell(m, "TailFeather", 0.5, 0.18, 3.6 + (if i == 0 then 0.6 else 0), i * 0.35, 1.0, 2.9, if i == 0 then c.Primary else c.Accent, if i == 0 then nil else "Accent", -12, i * 12, 0)
	end
	ell(m, "Scoop", 1.5, 1.05, 1.5, 0, 3.95, -0.05, Color3.fromRGB(255, 180, 210)) -- the ice-cream-scoop crest
	for i = 0, 5 do
		local a = i / 6 * math.pi * 2
		ell(m, "Drip", 0.3, 0.45, 0.3, math.cos(a) * 0.66, 3.55, -0.05 + math.sin(a) * 0.66, Color3.fromRGB(255, 180, 210))
		box(m, "Sprinkle", 0.08, 0.08, 0.22, math.cos(a + 0.5) * 0.35, 4.45, -0.05 + math.sin(a + 0.5) * 0.35, if i % 2 == 0 then c.Accent else c.Secondary, nil, 0, math.deg(a), 0)
	end
end

BUILD.KaleidoChameleon = function(m, c)
	ell(m, "Body", 2.4, 2.3, 3.4, 0, 1.9, 0.3, c.Primary)
	for i, z in { -0.7, 0.0, 0.7, 1.4 } do -- cyan / yellow bands, sized to the body's cross section there
		local w = math.sqrt(math.max(0, 1 - ((z - 0.3) / 1.7) ^ 2))
		ell(m, "Band", 2.4 * w + 0.06, 2.3 * w + 0.06, 0.35, 0, 1.9, z, if i % 2 == 1 then c.Secondary else c.Accent, "Accent")
	end
	for i, z in { -0.7, -0.2, 0.3, 0.8, 1.3 } do -- prism-crystal spines
		local w = math.sqrt(math.max(0, 1 - ((z - 0.3) / 1.7) ^ 2))
		box(m, "Crystal", 0.32, 0.75, 0.32, 0, 1.9 + 1.15 * w + 0.25, z, if i % 2 == 1 then c.Secondary else c.Accent, "Accent", 0, 45, 0).Material = Enum.Material.Neon
	end
	ell(m, "Head", 2.2, 2.0, 2.0, 0, 2.55, -1.65, c.Primary)
	ell(m, "Casque", 0.35, 1.5, 1.5, 0, 3.55, -1.25, c.Primary, nil, -35)
	ell(m, "CasqueTip", 0.38, 0.6, 0.7, 0, 4.05, -0.95, c.Accent, "Accent", -35)
	ell(m, "Mouth", 1.2, 0.1, 0.2, 0, 2.05, frontZ(-1.65, 1.1, 1.0, 1.0, 0, -0.5), EYE)
	both(function(s)
		ell(m, "Turret", 0.95, 0.95, 0.95, s * 1.0, 2.75, -1.75, c.Primary)
		for _, z in { -0.6, 1.2 } do
			ell(m, "Leg", 0.6, 1.3, 0.6, s * 0.85, 0.65, z, c.Primary)
			ell(m, "Foot", 0.75, 0.25, 0.75, s * 0.85, 0.12, z - 0.1, c.Primary:Lerp(EYE, 0.15))
		end
	end)
	-- one turret eye looks ahead, the other one off to the side
	ell(m, "Eye", 0.5, 0.56, 0.25, -1.0, 2.78, -2.2, EYE)
	ell(m, "Shine", 0.18, 0.18, 0.1, -0.88, 2.9, -2.3, WHITE)
	ell(m, "Eye", 0.25, 0.56, 0.5, 1.46, 2.78, -1.7, EYE)
	ell(m, "Shine", 0.1, 0.18, 0.18, 1.56, 2.9, -1.8, WHITE)
	for i = 0, 9 do -- the spiral tail
		local a = -0.6 + i * 0.65
		local r = 0.95 - i * 0.07
		ell(m, "Tail", 0.62 - i * 0.03, 0.62 - i * 0.03, 0.62 - i * 0.03, 0, 1.2 + r * math.cos(a), 2.55 + r * math.sin(a), if i % 3 == 0 then c.Secondary elseif i % 3 == 1 then c.Primary else c.Accent)
	end
end

BUILD.SpectrumGlider = function(m, c)
	local hy = quad(m, c, false, c.Primary, false, true)
	ell(m, "Belly", 1.8, 1.3, 2.4, 0, 1.3, 0.2, c.Primary:Lerp(WHITE, 0.55))
	ell(m, "Stripe", 0.6, 0.3, 3.0, 0, 2.55, 0.3, c.Primary:Lerp(EYE, 0.35)) -- the dark back stripe
	ell(m, "Head", 2.6, 2.3, 2.2, 0, hy, -1.0, c.Primary)
	eyes(m, hy, -1.0, 1.3, 1.15, 1.1, 0.55, 0.15, 0.36, nil, true)
	ell(m, "Nose", 0.28, 0.2, 0.2, 0, hy - 0.35, frontZ(-1.0, 1.3, 1.15, 1.1, 0, -0.35) + 0.05, Color3.fromRGB(255, 130, 170))
	both(function(s)
		ell(m, "Ear", 0.9, 0.9, 0.3, s * 0.9, hy + 1.1, -0.95, c.Primary)
		ell(m, "EarIn", 0.55, 0.55, 0.2, s * 0.9, hy + 1.1, -1.08, c.Secondary, "Accent")
		-- the stained-glass glide membrane between front and back legs, pink to cyan, with dark leading
		for k, z in { -0.3, 0.9 } do
			local pane = box(m, "Membrane", 1.5, 0.08, 1.1, s * 1.85, 1.75, z, if k == 1 then c.Secondary else c.Accent, "Accent", 0, 0, s * 20)
			pane.Material = Enum.Material.Neon
			pane.Transparency = 0.25
		end
		box(m, "Lead", 1.55, 0.1, 0.1, s * 1.85, 1.76, 0.3, c.Primary:Lerp(EYE, 0.6), nil, 0, 0, s * 20)
		box(m, "Lead", 0.1, 0.1, 2.3, s * 1.85, 1.76, 0.3, c.Primary:Lerp(EYE, 0.6), nil, 0, 0, s * 20)
	end)
	for i = 0, 5 do -- the ribbon tail of light
		local u = i / 5
		local ribbon = box(m, "Ribbon", 0.1, 0.4, 0.8, 0, 1.9 + u * 1.4 + 0.25 * math.sin(i * 1.6), 1.95 + i * 0.7, c.Secondary:Lerp(c.Accent, u), "Accent", -20)
		ribbon.Material = Enum.Material.Neon
	end
	local halo = disc(m, "Halo", 0.12, 1.5, 0, hy + 1.85, -1.0, Color3.fromRGB(255, 220, 110), "Accent")
	halo.Material = Enum.Material.Neon
	for i = 0, 4 do
		local a = i / 5 * math.pi * 2
		box(m, "HaloStar", 0.22, 0.22, 0.22, math.cos(a) * 0.75, hy + 1.85, -1.0 + math.sin(a) * 0.75, WHITE, nil, 45, 0, 45).Material = Enum.Material.Neon
	end
end

-- Section 3, Day 17 wave 1: Fallback builders for StaticHedgehog, CoilSnail, TempestRhino, TeslaEel.
-- Paste into src/client/Pets/Fallback.luau before `local function generic`. Only the file's own helpers are used.

BUILD.StaticHedgehog = function(m, c)
	ell(m, "Body", 3.0, 2.4, 3.2, 0, 1.7, 0.2, c.Primary)
	ell(m, "Quills", 3.4, 3.0, 3.4, 0, 2.4, 0.5, c.Secondary)
	for i = 0, 7 do
		local a = i / 8 * math.pi * 2
		ell(m, "Quill", 0.45, 1.3, 0.45, math.cos(a) * 1.25, 3.5, 0.5 + math.sin(a) * 1.25, c.Secondary, nil, math.sin(a) * 35, 0, -math.cos(a) * 35)
		ell(m, "QuillTip", 0.35, 0.4, 0.35, math.cos(a) * 1.62, 4.03, 0.5 + math.sin(a) * 1.62, c.Accent, "Accent")
	end
	ell(m, "Quill", 0.45, 1.3, 0.45, 0, 4.0, 0.5, c.Secondary)
	ell(m, "QuillTip", 0.35, 0.4, 0.35, 0, 4.65, 0.5, c.Accent, "Accent")
	ell(m, "Head", 2.3, 2.0, 2.0, 0, 2.0, -1.5, c.Primary)
	eyes(m, 2.0, -1.5, 1.15, 1.0, 1.0, 0.45, 0.2, 0.22, nil, true)
	ell(m, "Snout", 0.9, 0.7, 0.8, 0, 1.75, -2.4, c.Primary)
	ell(m, "Nose", 0.35, 0.28, 0.28, 0, 1.85, -2.8, BLUSH)
	both(function(s)
		ell(m, "Ear", 0.55, 0.55, 0.25, s * 0.8, 2.9, -1.3, c.Primary)
		for _, z in { -0.7, 1.0 } do
			ell(m, "Leg", 0.6, 0.8, 0.6, s * 0.8, 0.4, z, c.Primary:Lerp(EYE, 0.15))
		end
	end)
end

BUILD.CoilSnail = function(m, c)
	ell(m, "Body", 2.0, 0.9, 4.2, 0, 0.45, 0.2, c.Primary)
	ell(m, "Head", 2.0, 2.0, 1.9, 0, 1.6, -1.3, c.Primary)
	eyes(m, 1.6, -1.3, 1.0, 1.0, 0.95, 0.42, 0.05, 0.24, nil, true)
	both(function(s)
		ell(m, "Stalk", 0.22, 1.2, 0.22, s * 0.45, 3.0, -1.4, c.Primary, nil, 0, 0, s * -15)
		ell(m, "StalkBall", 0.5, 0.5, 0.5, s * 0.62, 3.6, -1.4, c.Primary)
	end)
	for i = 0, 4 do
		disc(m, "Coil", 0.45, 2.8 - i * 0.45, 0, 1.1 + i * 0.5, 0.8, if i % 2 == 0 then c.Secondary else c.Secondary:Lerp(WHITE, 0.3))
	end
	disc(m, "Rod", 0.4, 0.25, 0, 3.55, 0.8, c.Secondary)
	ell(m, "CoilBall", 0.8, 0.8, 0.8, 0, 3.95, 0.8, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.TempestRhino = function(m, c)
	local hy = quad(m, c, false, c.Primary:Lerp(EYE, 0.15))
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.55, 0.2, 0.26, nil, false)
	snout(m, hy, c.Secondary, c.Primary:Lerp(EYE, 0.4))
	disc(m, "Horn", 1.4, 0.22, 0, hy + 0.7, -2.0, Color3.fromRGB(214, 220, 236))
	ell(m, "HornTip", 0.4, 0.4, 0.4, 0, hy + 1.5, -2.0, c.Accent, "Accent").Material = Enum.Material.Neon
	both(function(s)
		ell(m, "Ear", 0.45, 0.7, 0.3, s * 0.8, hy + 1.15, -0.7, c.Primary, nil, 0, 0, s * -20)
		for i = 0, 2 do
			box(m, "Rain", 0.1, 0.5, 0.1, s * 1.3, 2.0 - (i % 2) * 0.25, 0.0 + i * 0.6, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	for i = -1, 1 do
		ell(m, "Cloud", 1.5, 1.1, 1.5, i * 0.75, 2.85, 0.5 + math.abs(i) * 0.1, Color3.fromRGB(178, 186, 214))
	end
	ell(m, "Cloud", 1.3, 1.0, 1.3, 0, 3.4, 0.4, Color3.fromRGB(178, 186, 214))
	ell(m, "CloudBase", 2.6, 0.5, 2.2, 0, 2.5, 0.5, Color3.fromRGB(70, 74, 102))
	ell(m, "Tail", 0.3, 0.9, 0.3, 0, 1.9, 1.9, c.Primary, nil, -30)
end

BUILD.TeslaEel = function(m, c)
	for i = 0, 4 do
		local d = 2.2 - i * 0.35
		local y = 2.0 + math.sin(i * 1.1) * 0.5
		local z = -0.4 + i * 1.3
		ell(m, if i == 0 then "Body" else "Tail", d, d, 1.9, 0, y, z, c.Primary)
		ell(m, "Back", d * 0.8, d * 0.45, 1.8, 0, y + d * 0.3, z, c.Secondary)
		wedge(m, "Crest", 0.2, 0.6, 1.2, 0, y + d * 0.55, z, c.Secondary)
		if i <= 2 then
			add(m, "Ring", "Cyl", Vector3.new(0.12, d + 0.35, d + 0.35), CFrame.new(0, y, z + 0.3) * CFrame.Angles(0, math.pi / 2, 0), c.Accent, "Accent").Material = Enum.Material.Neon
		end
		both(function(s)
			ell(m, "Spot", 0.15, 0.3, 0.3, s * d * 0.48, y - 0.1, z - 0.3, c.Accent, "Accent").Material = Enum.Material.Neon
		end)
	end
	wedge(m, "TailFin", 0.2, 1.6, 1.2, 0, 2.1, 5.6, c.Secondary)
	ell(m, "Head", 2.5, 2.2, 2.2, 0, 2.2, -1.8, c.Primary)
	ell(m, "Cap", 2.2, 0.9, 1.9, 0, 2.95, -1.7, c.Secondary)
	eyes(m, 2.2, -1.8, 1.25, 1.1, 1.1, 0.5, 0.15, 0.26, nil, true)
	for k = 0, 7 do
		local a = k / 8 * math.pi * 2
		ell(m, "Cloud", 1.0, 1.0, 1.0, math.cos(a) * 1.45, 2.1 + math.sin(a) * 1.45, -0.7, Color3.fromRGB(150, 158, 188))
	end
	both(function(s)
		ell(m, "Barbel", 0.15, 0.15, 1.0, s * 0.95, 1.8, -2.6, c.Secondary, nil, 0, s * -40, 0)
		ell(m, "BarbelTip", 0.25, 0.25, 0.25, s * 1.3, 1.8, -2.9, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "Fin", 1.2, 0.2, 0.8, s * 1.4, 1.6, -0.2, c.Secondary, nil, 0, s * 20, s * -25)
	end)
end

-- Section 4, Day 17 wave 1: Fallback builders for RadarBat, CometTadpole, PlanetOtter, VoyagerAlbatross.
-- Paste into src/client/Pets/Fallback.luau before `local function generic`. Only the file's own helpers are used.

BUILD.RadarBat = function(m, c)
	ell(m, "Body", 2.0, 2.0, 1.8, 0, 1.5, 0, c.Primary)
	ell(m, "Belly", 1.4, 1.4, 0.8, 0, 1.4, -0.65, c.Primary:Lerp(WHITE, 0.4))
	ell(m, "Head", 2.6, 2.2, 2.2, 0, 3.2, -0.1, c.Primary)
	eyes(m, 3.2, -0.1, 1.3, 1.1, 1.1, 0.5, 0.1, 0.26, nil, true)
	box(m, "Mouth", 0.6, 0.12, 0.1, 0, 2.75, -1.08, EYE)
	disc(m, "Antenna", 0.6, 0.12, 0, 4.55, -0.1, Color3.fromRGB(150, 156, 190))
	ell(m, "AntennaTip", 0.35, 0.35, 0.35, 0, 4.95, -0.1, c.Accent, "Accent").Material = Enum.Material.Neon
	both(function(s)
		ell(m, "Fang", 0.12, 0.25, 0.1, s * 0.2, 2.65, -1.04, WHITE)
		ell(m, "Stalk", 0.2, 0.8, 0.2, s * 0.8, 4.3, -0.1, c.Secondary, nil, 0, 0, s * -25)
		add(m, "Dish", "Cyl", Vector3.new(0.25, 1.8, 1.8), CFrame.new(s * 1.15, 4.9, -0.2) * CFrame.Angles(0, math.rad(s * 45), 0), c.Secondary)
		ell(m, "DishFeed", 0.3, 0.3, 0.3, s * 1.25, 4.9, -0.32, c.Primary:Lerp(EYE, 0.3))
		ell(m, "Wing", 1.8, 1.2, 0.2, s * 1.6, 2.0, 0.2, c.Primary:Lerp(EYE, 0.2), nil, 0, 0, s * -20)
		ell(m, "Leg", 0.5, 0.7, 0.5, s * 0.45, 0.35, 0, c.Primary:Lerp(EYE, 0.2))
	end)
end

BUILD.CometTadpole = function(m, c)
	ell(m, "Body", 3.0, 2.7, 2.8, 0, 1.5, 0, c.Primary)
	ell(m, "Belly", 2.4, 1.2, 2.2, 0, 0.75, -0.3, c.Secondary)
	eyes(m, 1.6, 0, 1.5, 1.35, 1.4, 0.6, 0.2, 0.32, nil, true)
	for i = 1, 4 do
		ell(m, "Tail", 0.5, 1.2 - i * 0.15, 1.1, 0, 1.5 + math.sin(i * 1.3) * 0.25, 1.1 + i * 0.8, c.Primary:Lerp(WHITE, 0.3))
	end
	ell(m, "Spark", 0.7, 0.7, 0.7, 0, 1.7, 4.6, c.Accent, "Accent").Material = Enum.Material.Neon
	box(m, "SparkRay", 0.15, 1.1, 0.15, 0, 1.7, 4.6, c.Accent, "Accent", 0, 0, 45).Material = Enum.Material.Neon
	box(m, "SparkRay", 0.15, 1.1, 0.15, 0, 1.7, 4.6, c.Accent, "Accent", 0, 0, -45).Material = Enum.Material.Neon
end

BUILD.PlanetOtter = function(m, c)
	ell(m, "Body", 2.4, 1.8, 4.2, 0, 1.3, 0.4, c.Primary)
	ell(m, "Tummy", 1.8, 0.6, 3.2, 0, 2.05, 0.4, c.Secondary)
	ell(m, "Head", 2.4, 2.1, 2.0, 0, 2.0, -1.9, c.Primary)
	ell(m, "Face", 1.8, 1.4, 0.9, 0, 1.85, -2.6, c.Secondary)
	eyes(m, 2.15, -1.9, 1.2, 1.05, 1.0, 0.48, 0.15, 0.24, nil, true)
	ell(m, "Nose", 0.35, 0.25, 0.25, 0, 1.95, -3.05, EYE)
	ell(m, "Tail", 0.9, 0.3, 1.6, 0, 1.1, 3.0, c.Primary)
	both(function(s)
		ell(m, "Ear", 0.4, 0.4, 0.25, s * 0.95, 2.95, -1.7, c.Primary)
		ell(m, "Arm", 0.55, 0.55, 1.3, s * 0.75, 2.3, -0.6, c.Primary, nil, -30, 0, 0)
		ell(m, "Foot", 0.6, 0.9, 0.5, s * 0.6, 2.3, 2.3, c.Primary:Lerp(EYE, 0.25), nil, -20)
	end)
	ell(m, "Planet", 1.4, 1.4, 1.4, 0, 2.9, 0.2, c.Accent, "Accent")
	disc(m, "PlanetRing", 0.12, 2.4, 0, 2.9, 0.2, Color3.fromRGB(255, 214, 120)).Material = Enum.Material.Neon
end

BUILD.VoyagerAlbatross = function(m, c)
	local steel = Color3.fromRGB(140, 150, 178)
	ell(m, "Body", 2.6, 2.6, 3.0, 0, 2.0, 0.2, c.Primary)
	add(m, "Record", "Cyl", Vector3.new(0.1, 1.0, 1.0), CFrame.new(0, 2.0, -1.3) * CFrame.Angles(0, math.pi / 2, 0), Color3.fromRGB(176, 112, 44))
	ell(m, "Head", 2.4, 2.2, 2.2, 0, 3.7, -0.8, c.Secondary)
	eyes(m, 3.7, -0.8, 1.2, 1.1, 1.1, 0.48, 0.1, 0.24, nil, true)
	ell(m, "Beak", 0.6, 0.5, 1.0, 0, 3.4, -2.1, Color3.fromRGB(255, 210, 164))
	ell(m, "BeakHook", 0.4, 0.35, 0.35, 0, 3.25, -2.55, Color3.fromRGB(226, 150, 110))
	disc(m, "DishStem", 0.4, 0.15, 0, 4.95, -0.8, steel)
	disc(m, "Dish", 0.15, 1.4, 0, 5.2, -0.8, c.Secondary)
	ell(m, "DishFeed", 0.3, 0.3, 0.3, 0, 5.4, -0.8, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "Tail", 1.0, 0.3, 1.0, 0, 2.1, 1.5, c.Secondary)
	add(m, "Boom", "Cyl", Vector3.new(3.0, 0.15, 0.15), CFrame.new(0, 2.2, 2.9) * CFrame.Angles(0, math.pi / 2, 0), steel)
	ell(m, "BoomTip", 0.3, 0.3, 0.3, 0, 2.2, 4.4, c.Accent, "Accent").Material = Enum.Material.Neon
	both(function(s)
		box(m, "WingArm", 3.8, 0.25, 0.3, s * 3.1, 2.6, 0, c.Secondary)
		box(m, "Panel", 3.6, 0.12, 1.2, s * 3.1, 2.6, 0.6, Color3.fromRGB(34, 62, 150))
		for k = 0, 3 do
			box(m, "Cell", 0.7, 0.14, 0.45, s * (1.75 + k * 0.9), 2.6, 0.6, c.Accent, "Accent").Material = Enum.Material.Neon
		end
		ell(m, "Leg", 0.35, 0.9, 0.35, s * 0.5, 0.45, 0.2, Color3.fromRGB(236, 196, 206))
		ell(m, "Foot", 0.6, 0.2, 0.8, s * 0.5, 0.1, 0, Color3.fromRGB(236, 196, 206))
	end)
end

BUILD.DustArmadillo = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	local band = c.Secondary:Lerp(EYE, 0.25)
	ell(m, "Shell", 2.9, 2.0, 3.4, 0, 2.1, 0.3, c.Secondary)
	for i = -1, 1 do
		ell(m, "Band", 3.0, 2.05, 0.3, 0, 2.1, 0.3 + i * 0.8, band)
	end
	snout(m, hy, c.Primary, EYE)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.55, 0.15, 0.27, nil, true)
	longEars(m, hy, c.Primary, c.Primary:Lerp(BLUSH, 0.5), 1.3, 16)
	ell(m, "Gem", 0.45, 0.45, 0.25, 0, hy + 0.85, -1.8, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "Tail", 0.6, 0.6, 1.6, 0, 1.3, 2.1, c.Secondary, nil, 30)
end

BUILD.SlumberKoala = function(m, c)
	ell(m, "Body", 2.8, 2.6, 2.4, 0, 1.4, 0.2, c.Primary)
	ell(m, "Belly", 1.8, 1.8, 1.0, 0, 1.3, -0.8, c.Secondary)
	ell(m, "Head", 3.0, 2.5, 2.4, 0, 3.3, -0.2, c.Primary)
	eyes(m, 3.3, -0.2, 1.5, 1.25, 1.2, 0.62, 0.05, 0.26, nil, true)
	ell(m, "Nose", 0.75, 0.95, 0.5, 0, 3.0, -1.35, EYE)
	ell(m, "Moon", 0.9, 0.9, 0.25, 0, 1.9, -1.3, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "MoonCut", 0.7, 0.7, 0.27, 0.25, 2.0, -1.33, c.Secondary)
	both(function(s)
		ell(m, "Ear", 1.5, 1.5, 0.6, s * 1.45, 4.2, -0.1, c.Primary)
		ell(m, "EarFluff", 1.0, 1.0, 0.4, s * 1.45, 4.2, -0.35, c.Secondary)
		ell(m, "Arm", 0.8, 1.3, 0.8, s * 0.95, 1.6, -0.9, c.Primary, nil, -30, 0, s * 10)
		ell(m, "Foot", 0.9, 0.5, 1.1, s * 0.7, 0.25, -0.5, c.Primary)
	end)
end

BUILD.LunaMoth = function(m, c)
	local spot = Color3.fromRGB(255, 236, 150)
	ell(m, "Body", 1.6, 2.0, 2.2, 0, 2.2, 0.3, c.Secondary)
	ell(m, "Abdomen", 1.2, 1.2, 1.8, 0, 1.9, 1.5, c.Secondary, nil, 20)
	ell(m, "Collar", 1.9, 0.7, 1.7, 0, 2.6, -0.4, WHITE)
	ell(m, "Head", 2.0, 1.8, 1.8, 0, 3.0, -0.9, c.Secondary)
	eyes(m, 3.0, -0.9, 1.0, 0.9, 0.9, 0.45, 0.05, 0.22, nil, true)
	both(function(s)
		ell(m, "Wing", 2.6, 2.2, 0.25, s * 1.6, 3.0, 0.1, c.Primary, nil, 0, 0, s * -20)
		ell(m, "Spot", 0.6, 0.6, 0.15, s * 1.8, 3.1, -0.05, spot, "Accent").Material = Enum.Material.Neon
		ell(m, "HindWing", 2.0, 1.8, 0.25, s * 1.3, 1.9, 0.4, c.Primary, nil, 0, 0, s * 30)
		ell(m, "WingTail", 0.4, 1.6, 0.3, s * 1.2, 0.9, 0.6, c.Accent, "Accent", 0, 0, s * 15)
		ell(m, "Antenna", 0.5, 1.2, 0.15, s * 0.45, 4.1, -1.0, c.Secondary, nil, 0, 0, s * -25)
	end)
end

BUILD.SeleneSwan = function(m, c)
	disc(m, "Ring", 0.5, 5.2, 0, 0.3, 0.2, c.Secondary, "Accent")
	ell(m, "Body", 2.6, 1.9, 3.4, 0, 1.3, 0.4, c.Primary)
	ell(m, "Neck", 0.7, 2.2, 0.7, 0, 2.7, -0.95, c.Primary, nil, -18)
	ell(m, "Head", 1.4, 1.3, 1.4, 0, 3.8, -1.25, c.Primary)
	eyes(m, 3.8, -1.25, 0.7, 0.65, 0.7, 0.32, 0.05, 0.2, nil, true)
	ell(m, "Beak", 0.45, 0.3, 0.8, 0, 3.6, -2.05, Color3.fromRGB(255, 170, 70))
	ell(m, "Crown", 0.5, 0.5, 0.2, 0, 4.5, -1.25, c.Accent, "Accent").Material = Enum.Material.Neon
	both(function(s)
		ell(m, "Wing", 0.4, 2.6, 2.4, s * 1.35, 2.5, 0.5, c.Secondary, nil, -20, 0, s * -30)
		ell(m, "WingTip", 0.3, 1.2, 1.2, s * 1.9, 3.5, 0.7, c.Secondary:Lerp(WHITE, 0.6), "Accent", -20, 0, s * -30).Material = Enum.Material.Neon
	end)
	ell(m, "Tail", 0.9, 0.6, 1.0, 0, 1.7, 2.1, c.Primary, nil, -25)
end

BUILD.TwinkleSeahorse = function(m, c)
	ell(m, "Body", 2.0, 2.4, 1.9, 0, 2.3, 0.1, c.Primary)
	ell(m, "Belly", 1.5, 1.9, 1.0, 0, 2.2, -0.55, c.Primary:Lerp(WHITE, 0.45))
	ell(m, "Head", 2.0, 1.8, 1.8, 0, 3.9, -0.1, c.Primary)
	eyes(m, 3.9, -0.1, 1.0, 0.9, 0.9, 0.42, 0.1, 0.22, nil, true)
	ell(m, "Snout", 0.5, 0.5, 1.3, 0, 3.6, -1.3, c.Primary)
	ell(m, "SnoutTip", 0.6, 0.6, 0.3, 0, 3.6, -1.95, c.Primary:Lerp(EYE, 0.15))
	for i = -1, 1 do
		ell(m, "Coronet", 0.3, 0.7, 0.3, i * 0.4, 4.9, -0.1 + math.abs(i) * 0.15, c.Secondary)
		ell(m, "Freckle", 0.25, 0.25, 0.12, i * 0.3, 2.2 + i * 0.35, frontZ(-0.55, 0.75, 0.95, 0.5, i * 0.3, i * 0.35) - 0.02, c.Accent, "Accent")
	end
	ell(m, "Star", 0.4, 0.4, 0.4, 0, 5.35, -0.1, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "BackFin", 0.25, 1.2, 0.8, 0, 2.5, 1.1, c.Secondary)
	both(function(s)
		ell(m, "Fin", 0.2, 0.6, 0.6, s * 1.05, 3.1, 0.1, c.Secondary, nil, 0, 0, s * -20)
	end)
	ell(m, "Tail", 0.9, 1.0, 0.9, 0, 0.95, 0.35, c.Primary)
	ell(m, "Tail", 0.6, 0.6, 0.6, 0, 0.35, -0.1, c.Primary)
	ell(m, "TailTip", 0.45, 0.45, 0.45, 0, 0.5, -0.55, c.Primary)
end

BUILD.DipperPelican = function(m, c)
	bird(m, { Primary = c.Primary, Secondary = c.Primary:Lerp(BLUSH, 0.15), Accent = c.Secondary }, c.Primary, false)
	ell(m, "Crest", 0.3, 0.6, 0.5, 0, 3.55, 0.1, c.Primary)
	ell(m, "Pouch", 1.6, 1.3, 1.7, 0, 1.45, -2.0, c.Secondary)
	box(m, "Bill", 0.55, 0.2, 2.0, 0, 2.05, -2.2, c.Secondary:Lerp(WHITE, 0.3))
	for _, p in { Vector3.new(-0.45, 2.1, -1.8), Vector3.new(0.45, 2.1, -2.2), Vector3.new(-0.3, 2.05, -2.55) } do
		ell(m, "Star", 0.35, 0.35, 0.35, p.X, p.Y, p.Z, Color3.fromRGB(255, 240, 160), "Accent").Material = Enum.Material.Neon
	end
	both(function(s)
		ell(m, "WingTip", 0.45, 0.7, 0.6, s * 1.6, 1.2, 0.5, c.Accent, "Accent")
	end)
	ell(m, "Tail", 1.0, 0.3, 0.9, 0, 1.3, 1.6, c.Accent, "Accent", -30)
end

BUILD.NovaCaterpillar = function(m, c)
	local ys = { 0.8, 1.2, 1.3, 0.9 }
	for i, y in ys do
		local z = -0.2 + (i - 1) * 0.95
		ell(m, if i == 2 then "Body" else "Segment", 1.6, 1.6, 1.4, 0, y, z, c.Primary)
		ell(m, "Star", 0.35, 0.15, 0.35, 0, y + 0.8, z, c.Accent, "Accent")
		both(function(s)
			ell(m, "Swirl", 0.15, 0.5, 0.5, s * 0.78, y, z, c.Secondary, "Accent")
		end)
	end
	ell(m, "Head", 2.2, 2.0, 1.9, 0, 1.3, -1.4, c.Primary)
	eyes(m, 1.3, -1.4, 1.1, 1.0, 0.95, 0.45, 0.1, 0.25, nil, true)
	ell(m, "Leaf", 1.1, 1.0, 0.15, 0, 0.6, -2.45, Color3.fromRGB(110, 210, 90))
	both(function(s)
		ell(m, "Antenna", 0.15, 1.0, 0.15, s * 0.45, 2.6, -1.5, c.Primary:Lerp(EYE, 0.2), nil, 0, 0, s * -20)
		ell(m, "AntennaTip", 0.45, 0.45, 0.45, s * 0.62, 3.15, -1.55, c.Secondary, "Accent").Material = Enum.Material.Neon
	end)
end

BUILD.MeteorManta = function(m, c)
	ell(m, "Body", 2.6, 1.3, 3.0, 0, 1.6, 0, c.Primary)
	ell(m, "Belly", 2.2, 0.7, 2.6, 0, 1.25, -0.05, c.Secondary)
	eyes(m, 1.6, 0, 1.3, 0.65, 1.5, 0.55, 0.1, 0.22, nil, true)
	both(function(s)
		ell(m, "Fin", 3.0, 0.25, 2.2, s * 2.3, 1.7, 0.1, c.Primary, nil, 0, 0, s * 10)
		ell(m, "Star", 0.3, 0.1, 0.3, s * 2.2, 1.85, 0.1, WHITE)
		ell(m, "Horn", 0.35, 0.35, 0.8, s * 0.7, 1.6, -1.5, c.Primary:Lerp(EYE, 0.15), nil, 30)
	end)
	ell(m, "Tail", 0.25, 0.25, 2.0, 0, 1.7, 2.3, c.Primary)
	ell(m, "Meteor", 0.7, 0.7, 1.2, 0, 1.8, 3.6, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "MeteorCore", 0.45, 0.45, 0.45, 0, 1.75, 3.15, Color3.fromRGB(255, 226, 120), "Accent").Material = Enum.Material.Neon
end

-- Section 7, Day 17 wave 1: primitive fallbacks for src/client/Pets/Fallback.luau (paste after the existing BUILD entries).
-- Only the file's own helpers (ell, box, wedge, disc, both, frontZ, eyes, quad, snout, pointyEars, horse) and EYE / WHITE.

BUILD.CinderSalamander = function(m, c)
	ell(m, "Body", 2.6, 1.6, 3.8, 0, 1.1, 0.3, c.Primary)
	ell(m, "Belly", 2.0, 0.9, 3.0, 0, 0.75, 0.3, c.Primary:Lerp(WHITE, 0.45))
	ell(m, "Head", 2.8, 1.7, 2.1, 0, 1.55, -1.9, c.Primary)
	eyes(m, 1.55, -1.9, 1.4, 0.85, 1.05, 0.62, 0.25, 0.27, nil, true)
	ell(m, "SpotTop", 1.0, 0.25, 0.9, 0, 1.88, 0.4, c.Secondary)
	both(function(s)
		ell(m, "Spot", 0.2, 0.75, 0.95, s * 1.22, 1.2, -0.1, c.Secondary)
		ell(m, "Spot", 0.2, 0.6, 0.75, s * 1.1, 1.1, 1.3, c.Secondary)
		for _, z in { -0.8, 1.4 } do
			ell(m, "Leg", 0.75, 0.85, 0.75, s * 1.1, 0.42, z, c.Primary:Lerp(EYE, 0.1))
		end
	end)
	ell(m, "Tail", 0.9, 0.8, 1.4, 0, 0.95, 2.45, c.Primary)
	ell(m, "Tail", 0.65, 0.65, 1.1, 0, 1.2, 3.25, c.Primary)
	ell(m, "Tail", 0.5, 0.55, 0.8, 0, 1.6, 3.85, c.Primary)
	ell(m, "TailFlame", 0.7, 1.2, 0.7, 0, 2.3, 3.95, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.AshVulture = function(m, c)
	local skin = c.Accent:Lerp(WHITE, 0.15)
	ell(m, "Body", 3.0, 3.0, 2.8, 0, 1.7, 0.1, c.Primary)
	ell(m, "Belly", 2.0, 1.8, 1.2, 0, 1.4, -0.85, c.Primary:Lerp(WHITE, 0.2))
	for i = 0, 7 do -- the fluffy ruff the bald head sits in
		local a = i / 8 * math.pi * 2
		ell(m, "Ruff", 1.0, 0.8, 1.0, math.cos(a) * 1.15, 3.05, 0.1 + math.sin(a) * 1.0, Color3.fromRGB(250, 246, 240))
	end
	ell(m, "Head", 1.9, 1.7, 1.7, 0, 3.75, -0.25, skin)
	eyes(m, 3.75, -0.25, 0.95, 0.85, 0.85, 0.42, 0.1, 0.22, nil, true)
	ell(m, "Beak", 0.5, 0.45, 0.8, 0, 3.45, -1.15, Color3.fromRGB(240, 228, 204))
	ell(m, "BeakTip", 0.3, 0.35, 0.3, 0, 3.3, -1.45, c.Secondary)
	both(function(s)
		ell(m, "Wing", 0.6, 2.3, 1.9, s * 1.6, 2.1, 0.35, c.Secondary, nil, 0, 0, s * 12)
		ell(m, "WingTip", 0.5, 0.8, 0.9, s * 1.72, 1.1, 0.7, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "Foot", 0.62, 0.26, 0.85, s * 0.55, 0.13, -0.35, Color3.fromRGB(170, 156, 152))
	end)
	ell(m, "Tail", 1.0, 0.4, 1.2, 0, 1.0, 1.5, c.Secondary, nil, -30)
end

BUILD.BlazePanda = function(m, c)
	local dark = Color3.fromRGB(70, 36, 38)
	local hy = quad(m, c, false, dark)
	snout(m, hy, c.Secondary, EYE)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.55, 0.2, 0.28, nil, true)
	pointyEars(m, hy, c.Primary, c.Secondary, 1.0)
	both(function(s)
		ell(m, "Cheek", 0.9, 0.7, 0.5, s * 0.65, hy - 0.45, frontZ(-1.0, 1.25, 1.15, 1.1, 0.65, -0.45) + 0.15, c.Secondary)
		ell(m, "Brow", 0.4, 0.3, 0.2, s * 0.45, hy + 0.65, frontZ(-1.0, 1.25, 1.15, 1.1, 0.45, 0.65) + 0.05, c.Secondary)
	end)
	for i = 0, 4 do -- the bushy tail: rust and ember rings
		local ring = i % 2 == 1
		local p = ell(m, "Tail", 1.3, 1.3, 1.0, 0, 1.9 + i * 0.35, 1.95 + i * 0.75, if ring then c.Accent else c.Primary, if ring then "Accent" else nil)
		if ring then
			p.Material = Enum.Material.Neon
		end
	end
	ell(m, "TailTip", 1.1, 1.1, 0.9, 0, 3.65, 5.7, dark)
end

BUILD.DuneCamel = function(m, c)
	local hy = 3.65 -- horse(): head centre of quad(tall)
	horse(m, c, c.Primary:Lerp(c.Secondary, 0.3))
	for _, z in { -0.2, 1.0 } do -- the two red-rock humps, smoking at the top
		ell(m, "Hump", 1.5, 1.4, 1.2, 0, 3.4, z, c.Secondary)
		ell(m, "HumpGlow", 0.7, 0.35, 0.6, 0, 4.05, z, c.Accent, "Accent").Material = Enum.Material.Neon
	end
	both(function(s)
		box(m, "Lash", 0.4, 0.08, 0.08, s * 0.5, hy + 0.83, -2.72, EYE, nil, 0, 0, s * -15)
	end)
end

-- Section 8, Day 17 wave 1: primitive fallbacks for src/client/Pets/Fallback.luau (paste after the existing BUILD entries).
-- Only the file's own helpers (ell, wedge, disc, both, eyes, quad, snout) and EYE / WHITE.

BUILD.RingletSeal = function(m, c)
	local pale = c.Primary:Lerp(WHITE, 0.5)
	ell(m, "Body", 2.8, 2.0, 4.0, 0, 1.0, 0.6, c.Primary)
	ell(m, "Belly", 2.2, 1.2, 2.6, 0, 0.75, 0.2, pale)
	ell(m, "Head", 2.5, 2.3, 2.2, 0, 2.3, -0.9, c.Primary)
	eyes(m, 2.3, -0.9, 1.25, 1.15, 1.1, 0.5, 0.3, 0.32, nil, true)
	ell(m, "Muzzle", 1.0, 0.6, 0.6, 0, 1.95, -1.95, pale)
	ell(m, "Nose", 0.3, 0.22, 0.2, 0, 2.1, -2.25, EYE)
	ell(m, "Spot", 0.7, 0.2, 0.6, 0.4, 1.95, 0.9, c.Secondary)
	ell(m, "Spot", 0.6, 0.2, 0.5, -0.35, 1.9, 1.7, c.Secondary)
	-- the tiny Saturn balanced on the nose tip
	ell(m, "Planet", 0.6, 0.6, 0.6, 0, 2.62, -2.3, c.Accent:Lerp(Color3.fromRGB(232, 132, 60), 0.5), "Accent")
	disc(m, "Ring", 0.08, 1.15, 0, 2.62, -2.3, c.Accent, "Accent")
	both(function(s)
		ell(m, "Flipper", 0.55, 0.25, 1.0, s * 1.4, 0.2, -0.4, c.Secondary, nil, 0, s * -30, 0)
		ell(m, "HindFlipper", 0.9, 0.22, 0.6, s * 0.45, 0.25, 2.75, c.Secondary, nil, 0, s * 25, 0)
	end)
end

BUILD.HollyCardinal = function(m, c)
	local wing = c.Primary:Lerp(EYE, 0.15)
	local ice = Color3.fromRGB(176, 226, 255)
	ell(m, "Body", 3.0, 3.4, 2.9, 0, 1.8, 0, c.Primary)
	ell(m, "Belly", 2.2, 2.2, 1.5, 0, 1.4, -0.78, c.Primary:Lerp(WHITE, 0.25))
	ell(m, "Mask", 1.4, 0.9, 0.5, 0, 2.0, -1.3, c.Secondary) -- the black face mask round the beak
	eyes(m, 1.8, 0, 1.5, 1.7, 1.45, 0.6, 0.6, 0.3, nil, false)
	ell(m, "Beak", 0.7, 0.55, 0.85, 0, 2.05, -1.5, Color3.fromRGB(255, 142, 40))
	ell(m, "Crest", 0.6, 1.5, 0.9, 0, 3.8, 0.2, c.Primary, nil, -20)
	ell(m, "Snow", 0.55, 0.35, 0.6, 0, 4.5, 0.38, c.Accent, "Accent")
	both(function(s)
		ell(m, "Wing", 0.5, 1.5, 1.2, s * 1.48, 1.75, 0.1, wing, nil, 0, 0, s * 18)
		ell(m, "Foot", 0.62, 0.26, 0.85, s * 0.55, 0.13, -0.35, Color3.fromRGB(150, 100, 80))
	end)
	for i = -1, 1 do
		ell(m, "TailFeather", 0.5, 1.3, 0.25, i * 0.42, 1.55, 1.55, wing, nil, -55, 0, i * -25)
		ell(m, "Icicle", 0.18, 0.55, 0.18, i * 0.42, 0.95, 2.08, ice, "Accent")
	end
end

BUILD.GlacierOx = function(m, c)
	local hair = c.Primary:Lerp(EYE, 0.2)
	local hy = quad(m, c, false, Color3.fromRGB(86, 54, 38))
	ell(m, "Coat", 3.0, 1.6, 3.5, 0, 1.0, 0.3, hair) -- shaggy hair hanging nearly to the ground
	ell(m, "Saddle", 1.8, 0.5, 2.0, 0, 2.55, 0.4, c.Secondary)
	snout(m, hy, c.Primary:Lerp(WHITE, 0.4), EYE)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.2, 0.26, nil, true)
	ell(m, "Snow", 1.1, 0.45, 1.0, 0, hy + 1.2, -0.9, WHITE)
	both(function(s)
		ell(m, "HornBoss", 1.0, 0.45, 0.8, s * 0.5, hy + 1.0, -0.9, c.Secondary)
		ell(m, "Horn", 0.45, 1.3, 0.45, s * 1.35, hy + 0.35, -0.9, c.Secondary, nil, 0, 0, s * 35)
		for _, z in { -0.6, 0.4, 1.4 } do
			ell(m, "Icicle", 0.18, 0.6, 0.18, s * 1.45, 0.75, z, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	ell(m, "Tail", 0.4, 0.8, 0.4, 0, 2.0, 1.9, hair)
end

BUILD.IcefallKoi = function(m, c)
	local ice = Color3.fromRGB(120, 214, 255)
	ell(m, "Body", 2.6, 2.2, 3.6, 0, 2.2, 0, c.Primary)
	ell(m, "Belly", 2.2, 1.2, 3.0, 0, 1.6, -0.1, c.Secondary)
	ell(m, "Patch", 1.6, 0.6, 1.2, 0, 3.15, 0.5, c.Secondary)
	eyes(m, 2.2, 0, 1.3, 1.1, 1.8, 0.65, 0.2, 0.28, nil, true)
	ell(m, "Mouth", 0.5, 0.4, 0.3, 0, 1.85, -1.75, Color3.fromRGB(255, 160, 120))
	both(function(s)
		ell(m, "Scale", 0.2, 0.4, 0.4, s * 1.27, 2.45, 0.2, c.Accent, "Accent")
		ell(m, "Scale", 0.2, 0.4, 0.4, s * 1.2, 2.5, 0.8, c.Accent, "Accent")
		ell(m, "Fin", 1.4, 0.2, 1.0, s * 1.5, 1.8, -0.4, c.Secondary, nil, 0, 0, s * -20)
		ell(m, "Barbel", 0.12, 0.12, 0.6, s * 0.35, 1.75, -1.95, c.Primary)
	end)
	for i = -1, 1 do -- the ice-crystal back fin
		wedge(m, "Crystal", 0.3, 1.1 - math.abs(i) * 0.3, 0.6, 0, 3.7 - math.abs(i) * 0.15, i * 0.6, ice, "Accent").Material = Enum.Material.Neon
	end
	ell(m, "TailBase", 0.8, 0.9, 1.0, 0, 2.3, 1.95, c.Primary)
	ell(m, "Tail", 0.25, 2.4, 1.6, 0, 2.95, 2.9, c.Secondary, nil, 35) -- the long veil
	ell(m, "Tail", 0.25, 2.4, 1.6, 0, 1.65, 2.9, c.Secondary, nil, -35)
end

-- Section 9, Day 17 wave 1: paste into src/client/Pets/Fallback.luau after BUILD.SaucerSquid.
-- Colours: c.Primary / c.Secondary / c.Accent are the SPEC colours (NeonAxolotl pink / green / white, CircuitCobra
-- indigo / green / violet, PhotonMantis lime / chrome / cyan, BeamCow white / ink / green). Halos are 8 neon dashes.

BUILD.NeonAxolotl = function(m, c)
	ell(m, "Body", 2.4, 1.6, 3.2, 0, 1.3, 0.4, c.Primary)
	ell(m, "Belly", 1.9, 0.7, 2.4, 0, 0.85, 0.3, c.Primary:Lerp(WHITE, 0.4))
	ell(m, "Head", 3.0, 2.2, 2.3, 0, 2.4, -1.2, c.Primary)
	eyes(m, 2.4, -1.2, 1.5, 1.1, 1.15, 0.75, 0.1, 0.28, nil, true)
	ell(m, "Smile", 1.4, 0.16, 0.2, 0, 2.0, frontZ(-1.2, 1.5, 1.1, 1.15, 0, -0.4), EYE)
	both(function(s)
		for i = -1, 1 do -- three gill stalks a side, from level to upright
			local a = RAD(s * (-60 + 30 * i))
			local dx, dy = -math.sin(a), math.cos(a)
			local x, y = s * 1.35, 2.5 + 0.35 * i
			ell(m, "Gill", 0.22, 1.1, 0.22, x + dx * 0.55, y + dy * 0.55, -1.0, c.Secondary, "Accent", 0, 0, s * (-60 + 30 * i)).Material = Enum.Material.Neon
			ell(m, "GillTip", 0.36, 0.36, 0.36, x + dx * 1.1, y + dy * 1.1, -1.0, c.Secondary, "Accent").Material = Enum.Material.Neon
		end
		for _, z in { -0.6, 1.3 } do
			ell(m, "Leg", 0.7, 1.0, 0.7, s * 0.85, 0.5, z, c.Primary)
			ell(m, "Toe", 0.75, 0.25, 0.8, s * 0.85, 0.12, z - 0.1, c.Accent, "Accent")
		end
	end)
	ell(m, "Tail", 0.7, 1.0, 2.2, 0, 1.4, 2.4, c.Primary, nil, -10)
	ell(m, "TailFin", 0.2, 1.5, 2.3, 0, 1.55, 2.6, c.Accent, "Accent").Transparency = 0.4
end

BUILD.CircuitCobra = function(m, c)
	disc(m, "Coil", 0.9, 3.6, 0, 0.45, 0.3, c.Primary)
	disc(m, "Coil2", 0.8, 2.8, 0, 1.25, 0.3, c.Primary)
	disc(m, "Circuit", 0.12, 3.66, 0, 0.55, 0.3, c.Secondary, "Accent").Material = Enum.Material.Neon
	disc(m, "Circuit2", 0.12, 2.86, 0, 1.3, 0.3, c.Secondary, "Accent").Material = Enum.Material.Neon
	ell(m, "Neck", 0.9, 2.4, 0.8, 0, 2.4, -0.3, c.Primary, nil, -10)
	ell(m, "Hood", 2.8, 2.8, 0.4, 0, 3.4, -0.2, c.Primary)
	ell(m, "HoodScreen", 2.3, 2.3, 0.2, 0, 3.45, -0.42, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "Head", 1.5, 1.1, 1.5, 0, 3.5, -0.9, c.Primary)
	eyes(m, 3.5, -0.9, 0.75, 0.55, 0.75, 0.35, 0.1, 0.17, c.Secondary, false)
	box(m, "Tongue", 0.15, 0.06, 0.4, 0, 3.15, -1.75, Color3.fromRGB(255, 110, 140))
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.7, 4.6, -0.7 + math.sin(a) * 0.7, c.Secondary, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.PhotonMantis = function(m, c)
	quad(m, c, false, c.Primary, false, true)
	ell(m, "Abdomen", 1.8, 1.5, 2.0, 0, 1.9, 1.9, c.Primary, nil, -15)
	ell(m, "Band", 1.9, 1.3, 0.25, 0, 1.85, 1.3, c.Secondary, nil, -15)
	ell(m, "Neck", 0.7, 1.8, 0.7, 0, 2.9, -1.1, c.Primary, nil, -20)
	ell(m, "Head", 2.0, 1.2, 1.2, 0, 4.1, -1.5, c.Primary)
	ell(m, "Chin", 0.9, 0.9, 0.9, 0, 3.5, -1.6, c.Primary)
	eyes(m, 4.1, -1.5, 1.0, 0.6, 0.6, 0.62, 0.1, 0.26, nil, true)
	both(function(s)
		ell(m, "Feeler", 0.1, 1.0, 0.1, s * 0.35, 4.95, -1.75, c.Secondary, nil, -30, 0, s * -20)
		ell(m, "FeelerTip", 0.22, 0.22, 0.22, s * 0.52, 5.4, -2.0, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "Arm", 0.4, 1.3, 0.4, s * 0.75, 2.8, -1.6, c.Primary, nil, 40)
		box(m, "Hilt", 0.35, 0.3, 0.35, s * 0.75, 2.4, -2.1, c.Secondary)
		box(m, "Blade", 0.18, 1.8, 0.3, s * 0.75, 3.3, -2.15, c.Accent, "Accent").Material = Enum.Material.Neon
	end)
	featherWings(m, 3.0, 0.9, Color3.fromRGB(196, 250, 255), c.Accent, 2.0)
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.38, 0.12, 0.15, math.cos(a) * 0.65, 5.2, -1.5 + math.sin(a) * 0.65, c.Accent, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.BeamCow = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	local star = Color3.fromRGB(255, 236, 160)
	both(function(s)
		for _, z in { -0.6, 1.15 } do
			box(m, "Hoof", 0.8, 0.3, 0.8, s * 0.75, 0.15, z, c.Secondary)
		end
		ell(m, "Patch", 0.35, 1.2, 1.4, s * 1.12, 1.7, 0.4, c.Secondary)
		for i, p in { { 2.0, 0.0 }, { 1.65, 0.45 }, { 1.85, 0.85 } } do
			ell(m, "Star", 0.12, if i == 2 then 0.26 else 0.16, if i == 2 then 0.26 else 0.16, s * 1.3, p[1], p[2], star, "Accent").Material = Enum.Material.Neon
		end
		ell(m, "Ear", 0.9, 0.35, 0.5, s * 1.45, hy + 0.55, -0.9, if s > 0 then c.Secondary else c.Primary)
		ell(m, "Horn", 0.3, 0.7, 0.3, s * 0.75, hy + 1.15, -0.9, Color3.fromRGB(240, 220, 170), nil, 0, 0, s * -30)
		ell(m, "Antenna", 0.1, 0.8, 0.1, s * 0.4, hy + 1.45, -0.9, Color3.fromRGB(176, 186, 210))
		ell(m, "AntennaTip", 0.3, 0.3, 0.3, s * 0.4, hy + 1.9, -0.9, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "Nostril", 0.18, 0.18, 0.1, s * 0.35, hy - 0.45, -2.4, Color3.fromRGB(200, 90, 120))
	end)
	ell(m, "Muzzle", 1.7, 1.0, 0.8, 0, hy - 0.55, -2.0, Color3.fromRGB(255, 170, 190))
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.25, 0.26, nil, false)
	box(m, "Band", 2.3, 0.2, 0.3, 0, hy + 1.0, -0.9, Color3.fromRGB(176, 186, 210))
	ell(m, "Collar", 1.6, 0.25, 1.4, 0, hy - 1.0, -1.0, Color3.fromRGB(200, 40, 50))
	ell(m, "Bell", 0.45, 0.5, 0.45, 0, hy - 1.25, -1.6, Color3.fromRGB(255, 206, 84))
	ell(m, "Tail", 0.2, 1.4, 0.2, 0, 1.9, 1.85, c.Primary, nil, 20)
	ell(m, "TailTuft", 0.4, 0.5, 0.4, 0, 1.25, 2.05, c.Secondary)
	disc(m, "Saucer", 0.3, 2.2, 0, 5.0, 0.7, Color3.fromRGB(204, 212, 232))
	ell(m, "Dome", 0.9, 0.6, 0.9, 0, 5.25, 0.7, Color3.fromRGB(176, 255, 226))
	for i = 0, 5 do
		local a = (i + 0.5) / 6 * math.pi * 2
		ell(m, "Light", 0.22, 0.16, 0.22, math.cos(a) * 1.0, 4.9, 0.7 + math.sin(a) * 1.0, c.Accent, "Accent").Material = Enum.Material.Neon
	end
	local beam = disc(m, "Beam", 2.2, 1.6, 0, 3.8, 0.7, c.Accent, "Accent")
	beam.Material = Enum.Material.Neon
	beam.Transparency = 0.7
	ell(m, "OrbitStar", 0.4, 0.4, 0.4, 1.4, 5.3, 0.7, star, "Accent").Material = Enum.Material.Neon
end

-- Section 10, Day 17 wave 2: paste into src/client/Pets/Fallback.luau after BUILD.BeamCow.
-- Colours: c.Primary / c.Secondary / c.Accent are the SPEC colours (LureAngler orange / plum / gold, GravitonHippo
-- moon-grey / pink / gold, VortexOctopus violet / pink / star-yellow, SingularitySerpent pale gold / void / ultraviolet,
-- UmbraRaven blue-black / ultraviolet / gold, QuasarPangolin cobalt / ice / white-gold, SpiralNautilus orange / pearl /
-- gold, VoidKitsune white / ultraviolet / gold). Halos and rings are neon dashes.

BUILD.LureAngler = function(m, c)
	ell(m, "Body", 3.4, 2.8, 3.4, 0, 2.2, 0.2, c.Primary)
	ell(m, "Belly", 2.8, 1.2, 2.8, 0, 1.35, 0.1, c.Primary:Lerp(WHITE, 0.35))
	box(m, "Jaw", 3.2, 0.9, 1.4, 0, 1.15, -1.05, c.Primary)
	box(m, "Mouth", 2.8, 0.25, 0.3, 0, 1.62, -1.62, c.Secondary)
	for i = -2, 2 do -- the underbite fangs
		box(m, "Tooth", 0.22, 0.4, 0.2, i * 0.6, 1.85, -1.66, WHITE)
	end
	eyes(m, 2.2, 0.2, 1.7, 1.4, 1.7, 0.7, 0.45, 0.3, nil, true)
	for i = 0, 2 do
		ell(m, "Spot", 0.5, 0.35, 0.5, (i - 1) * 0.7, 3.55, 0.5 + (i % 2) * 0.4, c.Secondary)
	end
	both(function(s)
		ell(m, "Fin", 0.25, 1.0, 1.3, s * 1.75, 1.9, 0.5, c.Primary:Lerp(c.Secondary, 0.3), nil, 0, 0, s * -30)
	end)
	ell(m, "Tail", 0.3, 1.8, 1.4, 0, 2.3, 2.3, c.Primary:Lerp(c.Secondary, 0.2))
	ell(m, "Rod", 0.18, 1.5, 0.18, 0, 4.2, -0.1, c.Secondary, nil, -20)
	ell(m, "Rod", 0.18, 1.2, 0.18, 0, 4.8, -0.9, c.Secondary, nil, -80)
	ell(m, "Rod", 0.15, 0.6, 0.15, 0, 4.55, -1.5, c.Secondary)
	ell(m, "Lure", 0.45, 0.45, 0.45, 0, 4.15, -1.5, c.Accent, "Accent").Material = Enum.Material.Neon
	box(m, "LureStar", 0.55, 0.55, 0.12, 0, 4.15, -1.5, c.Accent, "Accent", 0, 0, 45).Material = Enum.Material.Neon
end

BUILD.GravitonHippo = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	both(function(s)
		for _, z in { -0.6, 1.15 } do
			box(m, "Toe", 0.8, 0.25, 0.8, s * 0.75, 0.12, z, c.Primary:Lerp(WHITE, 0.25))
		end
		ell(m, "Ear", 0.45, 0.4, 0.3, s * 0.85, hy + 1.1, -0.8, c.Primary)
		ell(m, "EarIn", 0.28, 0.26, 0.12, s * 0.85, hy + 1.1, -0.95, c.Secondary)
		ell(m, "Nostril", 0.22, 0.15, 0.1, s * 0.4, hy - 0.3, -2.5, c.Primary:Lerp(EYE, 0.4))
		box(m, "Tooth", 0.22, 0.3, 0.15, s * 0.55, hy - 0.85, -2.52, WHITE)
	end)
	ell(m, "Muzzle", 2.4, 1.3, 1.3, 0, hy - 0.7, -1.9, c.Primary:Lerp(WHITE, 0.15))
	ell(m, "Mouth", 1.9, 0.35, 0.5, 0, hy - 1.05, -2.3, c.Secondary)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.3, 0.26, nil, true)
	ell(m, "Tail", 0.25, 0.6, 0.25, 0, 1.8, 1.85, c.Primary, nil, 30)
	for i = 0, 11 do -- the gold ring round its belly
		local a = (i + 0.5) / 12 * math.pi * 2
		box(m, "Ring", 0.9, 0.15, 0.2, math.cos(a) * 2.0, 1.55, 0.3 + math.sin(a) * 2.0, c.Accent, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
	for _, d in { 25, 205 } do -- two little moons riding the ring
		local a = RAD(d)
		local x, z = math.cos(a) * 2.0, 0.3 + math.sin(a) * 2.0
		ell(m, "Moon", 0.75, 0.75, 0.75, x, 1.55, z, Color3.fromRGB(244, 246, 255))
		ell(m, "Crater", 0.25, 0.25, 0.25, x + 0.15, 1.75, z - 0.3, Color3.fromRGB(168, 174, 200))
	end
end

BUILD.VortexOctopus = function(m, c)
	ell(m, "Body", 3.0, 3.0, 3.0, 0, 2.4, 0, c.Primary)
	eyes(m, 2.4, 0, 1.5, 1.5, 1.5, 0.6, 0.0, 0.3, nil, true)
	ell(m, "Smile", 0.9, 0.14, 0.2, 0, 1.85, frontZ(0, 1.5, 1.5, 1.5, 0, -0.55), EYE)
	disc(m, "Suckers", 0.12, 4.4, 0, 0.12, 0, c.Secondary)
	for i = 0, 7 do -- eight arms curling out in one spiral, a star on each tip
		for k = 1, 3 do
			local a = RAD(i * 45 + k * 35)
			local r = 0.9 + k * 0.55
			ell(m, "Arm", 0.75 - k * 0.12, 0.42, 1.0, math.cos(a) * r, 0.38, math.sin(a) * r, c.Primary, nil, 0, -math.deg(a), 0)
		end
		local b = RAD(i * 45 + 105)
		ell(m, "ArmStar", 0.2, 0.2, 0.2, math.cos(b) * 2.55, 0.62, math.sin(b) * 2.55, c.Accent, "Accent").Material = Enum.Material.Neon
	end
	for i = 0, 2 do
		local a = RAD(i * 120 + 30)
		ell(m, "HeadStar", 0.25, 0.25, 0.25, math.cos(a) * 0.6, 3.85, math.sin(a) * 0.6, c.Accent, "Accent").Material = Enum.Material.Neon
	end
end

BUILD.SingularitySerpent = function(m, c)
	ell(m, "Body", 2.0, 2.0, 2.0, 0, 1.6, 0.2, c.Secondary) -- the black hole
	disc(m, "HoleRing", 0.12, 3.8, 0, 1.6, 0.2, c.Accent, "Accent").Material = Enum.Material.Neon
	for i = 0, 19 do -- two turns of coil round it, ending at the front
		local a = RAD(-90 - (19 - i) * 36)
		ell(m, "Coil", 0.9, 0.8, 0.9, math.cos(a) * 1.35, 0.55 + i * 0.08, 0.2 + math.sin(a) * 1.35, c.Primary)
	end
	ell(m, "Neck", 0.8, 1.4, 0.8, 0, 2.75, -1.15, c.Primary)
	ell(m, "Head", 1.8, 1.3, 1.6, 0, 3.6, -1.3, c.Primary)
	eyes(m, 3.6, -1.3, 0.9, 0.65, 0.8, 0.42, 0.1, 0.2, c.Accent, false)
	ell(m, "Smile", 0.6, 0.1, 0.15, 0, 3.2, frontZ(-1.3, 0.9, 0.65, 0.8, 0, -0.4), EYE)
	box(m, "Crown", 1.2, 0.15, 1.0, 0, 4.25, -1.3, c.Secondary)
	for i = -1, 1 do
		box(m, "CrownPoint", 0.18, 0.4 - math.abs(i) * 0.1, 0.18, i * 0.4, 4.5, -1.3, c.Accent, "Accent").Material = Enum.Material.Neon
	end
	ell(m, "Tail", 0.5, 0.5, 1.4, 0.6, 0.35, 1.7, c.Primary, nil, 0, -30, 0)
	ell(m, "TailTip", 0.3, 0.3, 0.5, 0.95, 0.35, 2.3, c.Accent, "Accent", 0, -30, 0).Material = Enum.Material.Neon
end

BUILD.UmbraRaven = function(m, c)
	local beak = c.Primary:Lerp(WHITE, 0.2)
	ell(m, "Body", 2.6, 2.8, 2.6, 0, 1.9, 0.2, c.Primary)
	ell(m, "Head", 2.4, 2.2, 2.2, 0, 3.6, -0.3, c.Primary)
	ell(m, "Sheen", 1.8, 0.6, 1.6, 0, 4.5, -0.2, c.Secondary)
	eyes(m, 3.6, -0.3, 1.2, 1.1, 1.1, 0.5, 0.15, 0.24, c.Accent, false)
	box(m, "Beak", 0.7, 0.5, 0.9, 0, 3.3, -1.7, beak)
	ell(m, "BeakTip", 0.5, 0.4, 0.5, 0, 3.15, -2.1, beak)
	featherWings(m, 2.6, 0.5, c.Primary, c.Secondary, 2.2)
	both(function(s)
		for i = 1, 3 do -- the wing tips crumbling into loose cubes
			box(m, "Cube", 0.28, 0.28, 0.28, s * (2.5 + i * 0.35), 3.3 + i * 0.3, 1.1, c.Secondary, "Accent", 20 * i, 30 * i, 0).Material = Enum.Material.Neon
		end
		ell(m, "Leg", 0.3, 0.7, 0.3, s * 0.5, 0.45, 0.1, beak)
		box(m, "Foot", 0.5, 0.2, 0.7, s * 0.5, 0.1, -0.1, beak)
	end)
	ell(m, "Tail", 1.0, 0.3, 1.6, 0, 1.3, 1.6, c.Primary, nil, -25)
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.7, 5.05, -0.3 + math.sin(a) * 0.7, c.Accent, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.QuasarPangolin = function(m, c)
	quad(m, c, false, c.Primary, false, true)
	for i = 0, 4 do -- overlapping scale plates; the glowing rim peeks out behind each one
		local z = -0.75 + i * 0.55
		local h = 2.0 - math.abs(i - 2) * 0.2
		ell(m, "ScaleEdge", 2.75, h + 0.12, 0.35, 0, 1.75, z + 0.3, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "Scale", 2.65, h, 0.7, 0, 1.75, z, c.Primary)
	end
	ell(m, "Head", 1.8, 1.6, 1.8, 0, 1.9, -1.7, c.Secondary)
	eyes(m, 1.9, -1.7, 0.9, 0.8, 0.9, 0.4, 0.15, 0.22, nil, true)
	ell(m, "Snout", 0.9, 0.7, 1.0, 0, 1.65, -2.6, c.Secondary)
	ell(m, "Nose", 0.3, 0.25, 0.25, 0, 1.75, -3.1, EYE)
	ell(m, "HeadScale", 1.4, 0.4, 1.2, 0, 2.6, -1.6, c.Primary)
	for _, p in { { 1.2, 1.6, 2.0 }, { 1.0, 2.1, 2.6 }, { 0.85, 2.9, 2.8 }, { 0.7, 3.6, 2.5 } } do -- the thick tail curling up
		ell(m, "Tail", p[1], p[1], p[1], 0, p[2], p[3], c.Primary)
	end
	local beam = ell(m, "Beam", 0.3, 1.4, 0.3, 0, 4.5, 2.4, c.Accent, "Accent")
	beam.Material = Enum.Material.Neon
	beam.Transparency = 0.3
	featherWings(m, 3.0, 0.3, Color3.fromRGB(214, 232, 255), WHITE, 1.6)
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.38, 0.12, 0.15, math.cos(a) * 0.55, 3.25, -1.6 + math.sin(a) * 0.55, c.Accent, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.SpiralNautilus = function(m, c)
	ell(m, "Body", 2.4, 4.2, 4.2, 0, 2.6, 0.6, c.Secondary) -- the pearl shell, seen side-on
	for _, a in { 0, 60, 120 } do -- orange stripes as spokes across the shell
		ell(m, "Stripe", 2.45, 4.25, 0.45, 0, 2.6, 0.6, c.Primary, nil, a)
	end
	both(function(s)
		for k = 0, 9 do -- a two-turn galaxy spiral of glowing dots on each flank
			local a = RAD(k * 70)
			local r = 0.25 + k * 0.17
			local x = 1.2 * math.sqrt(math.max(0.05, 1 - (r / 2.1) ^ 2))
			ell(m, "Galaxy", 0.15, 0.25, 0.25, s * x, 2.6 + math.sin(a) * r, 0.6 + math.cos(a) * r, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	ell(m, "Head", 1.8, 1.6, 1.4, 0, 1.3, -1.4, c.Secondary)
	ell(m, "Hood", 2.0, 0.7, 1.5, 0, 2.1, -1.3, c.Primary)
	eyes(m, 1.3, -1.4, 0.9, 0.8, 0.7, 0.42, 0.1, 0.22, nil, true)
	for i = 0, 5 do -- a face of short tentacles
		local x = (i - 2.5) * 0.3
		ell(m, "Tentacle", 0.28, 0.8, 0.28, x, 0.4, -1.5, c.Secondary:Lerp(BLUSH, 0.4))
		ell(m, "TentacleTip", 0.3, 0.2, 0.35, x, 0.1, -1.6, c.Primary)
	end
	ell(m, "OrbitStar", 0.5, 0.5, 0.5, 1.4, 5.2, 0.6, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.VoidKitsune = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	snout(m, hy, c.Primary, c.Secondary)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.25, 0.26, nil, true)
	pointyEars(m, hy, c.Primary, c.Secondary)
	ell(m, "Mark", 0.4, 0.25, 0.15, 0, hy + 0.75, frontZ(-1.0, 1.25, 1.15, 1.1, 0, 0.75), c.Secondary, "Accent").Material = Enum.Material.Neon
	both(function(s)
		for _, z in { -0.6, 1.15 } do
			box(m, "Paw", 0.8, 0.3, 0.8, s * 0.75, 0.15, z, c.Secondary)
		end
	end)
	for i = 0, 8 do -- nine tails in a fan, each with an ultraviolet flame tip and a gold star
		local a = RAD(-80 + i * 20)
		local dx, dy = math.sin(a), math.cos(a)
		ell(m, "Tail", 0.6, 2.2, 0.6, dx * 1.3, 2.2 + dy * 1.3, 2.1, c.Primary, nil, 0, 0, -math.deg(a))
		ell(m, "TailTip", 0.7, 0.9, 0.7, dx * 2.5, 2.2 + dy * 2.5, 2.1, c.Secondary, "Accent", 0, 0, -math.deg(a)).Material = Enum.Material.Neon
		ell(m, "TailStar", 0.25, 0.25, 0.25, dx * 2.5, 2.2 + dy * 2.5, 1.7, c.Accent, "Accent").Material = Enum.Material.Neon
	end
	ell(m, "Orb", 0.6, 0.6, 0.6, 0, 5.1, 1.6, EYE) -- the void orb between the tails
	disc(m, "OrbRing", 0.08, 1.1, 0, 5.1, 1.6, c.Accent, "Accent").Material = Enum.Material.Neon
end

-- Section 11 (Mount Olympus), Day 17 wave 2: paste into src/client/Pets/Fallback.luau after the section 10 entries.
-- Colours: c.Primary / c.Secondary / c.Accent are the SPEC colours (AmbrosiaBee gold / brown / cream, HeraldRooster
-- terracotta / gold / white, HalcyonKingfisher turquoise / orange / white, HerculesBeetle olive / black / cream,
-- HopliteBoar black / terracotta / azure, ZeusEagle storm blue / white / gold, OracleDolphin rose / pearl / gold,
-- MarbleCerberus marble / azure / gold). Halos are 8 neon dashes, like section 9.

BUILD.AmbrosiaBee = function(m, c)
	local amph = Color3.fromRGB(206, 136, 30)
	ell(m, "Body", 2.8, 2.6, 2.9, 0, 2.9, 0.4, c.Primary)
	for _, z in { 0.1, 0.9 } do
		ell(m, "Stripe", 2.85, 2.5, 0.35, 0, 2.9, z, c.Secondary)
	end
	ell(m, "Stinger", 0.3, 0.3, 0.6, 0, 2.8, 1.95, c.Secondary, nil, -10)
	ell(m, "Collar", 2.6, 2.4, 0.8, 0, 3.0, -0.9, c.Accent, "Accent")
	ell(m, "Head", 2.4, 2.2, 2.0, 0, 3.1, -1.5, c.Primary)
	eyes(m, 3.1, -1.5, 1.2, 1.1, 1.0, 0.5, 0.1, 0.25, nil, true)
	ell(m, "Smile", 0.8, 0.14, 0.2, 0, 2.7, frontZ(-1.5, 1.2, 1.1, 1.0, 0, -0.4), c.Secondary)
	both(function(s)
		box(m, "Antenna", 0.12, 1.0, 0.12, s * 0.5, 4.5, -1.6, c.Secondary, nil, 0, 0, s * -25)
		ell(m, "AntennaTip", 0.3, 0.3, 0.3, s * 0.72, 5.0, -1.6, c.Secondary)
		ell(m, "Wing", 0.15, 1.3, 1.6, s * 1.0, 4.4, 0.5, WHITE, nil, -20, 0, s * -30).Transparency = 0.35
	end)
	ell(m, "Amphora", 1.1, 1.0, 1.1, 0, 0.9, -0.2, amph) -- the little gold amphora carried below
	disc(m, "AmphoraNeck", 0.5, 0.45, 0, 1.55, -0.2, amph)
	disc(m, "AmphoraLip", 0.15, 0.7, 0, 1.82, -0.2, c.Primary)
	disc(m, "AmphoraFoot", 0.25, 0.55, 0, 0.2, -0.2, c.Primary)
	ell(m, "AmphoraBand", 1.12, 0.15, 1.12, 0, 1.0, -0.2, c.Accent)
	both(function(s)
		ell(m, "Handle", 0.15, 0.7, 0.15, s * 0.65, 1.3, -0.2, c.Primary, nil, 0, 0, s * 25)
	end)
	ell(m, "Nectar", 0.25, 0.6, 0.25, 0.25, 1.4, -0.75, Color3.fromRGB(255, 226, 110), "Accent").Material = Enum.Material.Neon
	ell(m, "Drop", 0.3, 0.35, 0.3, 0.25, 0.95, -0.8, Color3.fromRGB(255, 226, 110), "Accent").Material = Enum.Material.Neon
end

BUILD.HeraldRooster = function(m, c)
	bird(m, c, c.Primary:Lerp(EYE, 0.15), false)
	ell(m, "Hackle", 2.6, 1.0, 2.4, 0, 2.2, -0.2, c.Secondary) -- the gold cape round the neck
	ell(m, "Wattle", 0.35, 0.55, 0.3, 0, 1.6, -1.45, Color3.fromRGB(230, 40, 50))
	for i = -1, 1 do
		ell(m, "Comb", 0.3, 0.9 - math.abs(i) * 0.25, 0.45, 0, 3.75 - math.abs(i) * 0.12, -0.3 + i * 0.4, c.Secondary, "Accent")
	end
	for i = 0, 2 do -- the sickle plume, sweeping up and back
		ell(m, "Plume", 0.3, 2.2 - i * 0.3, 0.7, (i - 1) * 0.3, 3.0 - i * 0.2, 1.7 + i * 0.15, c.Secondary, "Accent", 35 + i * 12, 0, (i - 1) * -15)
	end
	both(function(s)
		box(m, "Sandal", 0.7, 0.12, 0.95, s * 0.55, 0.06, -0.35, Color3.fromRGB(150, 96, 50))
		ell(m, "SandalWing", 0.12, 0.5, 0.7, s * 0.95, 0.4, -0.2, c.Accent, "Accent", 0, 0, s * -40)
	end)
end

BUILD.HalcyonKingfisher = function(m, c)
	bird(m, c, c.Primary:Lerp(Color3.fromRGB(20, 80, 160), 0.3), false)
	ell(m, "Cap", 2.4, 0.9, 2.2, 0, 3.15, 0.1, c.Primary:Lerp(Color3.fromRGB(20, 80, 160), 0.4))
	ell(m, "Breast", 2.3, 2.1, 1.4, 0, 1.3, -0.82, c.Secondary)
	ell(m, "Collar", 2.0, 0.35, 1.0, 0, 2.15, -0.95, c.Accent, "Accent")
	ell(m, "Beak", 0.35, 0.35, 2.2, 0, 2.0, -2.3, EYE) -- the dagger beak, half the body long
	for i = -2, 2 do
		wedge(m, "Crest", 0.2, 0.7 - math.abs(i) * 0.1, 0.4, i * 0.2, 3.75, 0.3 + math.abs(i) * 0.1, c.Primary, nil, -20, 0, i * -18)
	end
	both(function(s)
		ell(m, "Wave", 0.12, 0.25, 0.9, s * 1.62, 1.9, 0.2, WHITE, "Accent").Material = Enum.Material.Neon
	end)
	ell(m, "Tail", 0.4, 1.2, 1.2, 0, 1.9, 1.75, c.Primary:Lerp(Color3.fromRGB(20, 80, 160), 0.5), nil, -40)
	ell(m, "Foam", 0.42, 0.45, 0.45, 0, 2.45, 2.0, WHITE, "Accent")
end

-- Mythic

BUILD.HerculesBeetle = function(m, c)
	ell(m, "Body", 2.8, 2.0, 3.4, 0, 1.6, 0.4, c.Primary)
	box(m, "Seam", 0.1, 0.4, 3.2, 0, 2.55, 0.4, c.Primary:Lerp(EYE, 0.4))
	ell(m, "Head", 2.0, 1.6, 1.4, 0, 1.6, -1.5, c.Secondary)
	ell(m, "Face", 1.6, 1.1, 0.4, 0, 1.55, -2.1, c.Primary)
	eyes(m, 1.6, -1.5, 1.0, 0.8, 0.7, 0.4, 0.05, 0.2, nil, true)
	ell(m, "Horn", 0.45, 0.45, 2.4, 0, 2.4, -2.6, c.Secondary, nil, -25) -- the great upper horn
	ell(m, "HornTip", 0.35, 0.8, 0.35, 0, 2.6, -3.75, c.Secondary, nil, 30)
	ell(m, "Jaw", 0.4, 0.4, 1.6, 0, 1.15, -2.5, c.Secondary, nil, 20) -- the lower horn
	disc(m, "Laurel", 0.18, 1.6, 0, 2.45, -1.4, Color3.fromRGB(255, 206, 70), "Accent")
	-- the broken marble column on its back, lying lengthwise (Cyl axis X turned onto Z)
	disc(m, "Column", 2.4, 0.9, 0, 3.0, 0.5, c.Accent).CFrame = CFrame.new(0, 3.0, 0.5) * CFrame.Angles(0, math.pi / 2, 0)
	disc(m, "Capital", 0.25, 1.1, 0, 3.0, 1.7, Color3.fromRGB(255, 206, 70), "Accent").CFrame = CFrame.new(0, 3.0, 1.7) * CFrame.Angles(0, math.pi / 2, 0)
	both(function(s)
		for _, z in { -0.6, 0.4, 1.4 } do
			box(m, "Leg", 0.3, 1.0, 0.3, s * 1.35, 0.5, z, c.Secondary, nil, 0, 0, s * -15)
		end
	end)
end

-- Sacred

BUILD.HopliteBoar = function(m, c)
	local bronze = Color3.fromRGB(232, 180, 84)
	local gold = Color3.fromRGB(255, 214, 90)
	local hy = quad(m, c, true, c.Primary)
	box(m, "Band", 2.5, 0.5, 3.0, 0, 1.55, 0.3, c.Secondary) -- the terracotta vase band
	box(m, "Stripe", 2.5, 0.3, 3.0, 0, 2.15, 0.3, c.Secondary)
	box(m, "EyeBand", 2.45, 0.5, 0.2, 0, hy + 0.15, -2.05, c.Secondary)
	eyes(m, hy, -1.0, 1.2, 1.1, 1.1, 0.5, 0.15, 0.24, nil, true)
	box(m, "Snout", 1.2, 0.8, 0.5, 0, hy - 0.5, -2.25, Color3.fromRGB(170, 120, 128))
	both(function(s)
		box(m, "Nostril", 0.18, 0.25, 0.1, s * 0.22, hy - 0.45, -2.52, EYE)
		ell(m, "Tusk", 0.22, 0.6, 0.22, s * 0.7, hy - 0.5, -2.2, WHITE, nil, 0, 0, s * -20)
		wedge(m, "Ear", 0.25, 0.7, 0.6, s * 1.25, hy + 1.1, -0.9, c.Primary, nil, 0, s * 90, s * -30)
	end)
	box(m, "Helmet", 2.6, 0.7, 2.4, 0, hy + 1.25, -1.0, bronze) -- the bronze hoplite helmet
	box(m, "NoseGuard", 0.25, 0.7, 0.2, 0, hy + 0.6, -2.15, bronze)
	for i = -2, 2 do -- the azure crest, a mohawk front to back
		box(m, "Crest", 0.45, 1.3 - math.abs(i) * 0.25, 0.45, 0, hy + 2.15 - math.abs(i) * 0.12, -1.0 + i * 0.45, c.Accent, "Accent")
	end
	for i = 0, 7 do
		local a = i * math.pi / 4
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.7, hy + 3.3, -1.0 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
	ell(m, "Tail", 0.25, 0.8, 0.25, 0, 2.0, 1.85, c.Primary, nil, 30)
end

-- Divine

BUILD.ZeusEagle = function(m, c)
	ell(m, "Body", 2.8, 3.2, 2.7, 0, 1.9, 0.1, c.Primary)
	ell(m, "Head", 2.4, 2.1, 2.1, 0, 3.6, -0.4, c.Secondary)
	eyes(m, 3.6, -0.4, 1.2, 1.05, 1.05, 0.48, 0.1, 0.24, nil, true)
	ell(m, "Beak", 0.55, 0.5, 0.8, 0, 3.2, -1.55, c.Accent, "Accent", -20)
	ell(m, "Ruff", 2.6, 0.6, 2.4, 0, 2.7, -0.3, c.Secondary)
	featherWings(m, 3.0, 0.4, c.Primary, Color3.fromRGB(214, 236, 255), 3.2)
	for i = -2, 2 do
		ell(m, "Tail", 0.4, 0.2, 1.4, i * 0.3, 1.0, 1.55, c.Secondary, nil, -20, i * 12, 0)
	end
	for i = 0, 11 do -- the collar of rays
		local a = i * math.pi / 6
		box(m, "Ray", 0.12, 0.12, 0.55, math.cos(a) * 1.25, 2.6, -0.3 + math.sin(a) * 1.1, Color3.fromRGB(255, 232, 150), "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
	both(function(s)
		box(m, "Leg", 0.4, 0.6, 0.4, s * 0.55, 0.35, -0.2, c.Primary)
		ell(m, "Foot", 0.6, 0.25, 0.75, s * 0.55, 0.12, -0.45, c.Accent, "Accent")
	end)
	for i = 0, 2 do -- the bolt held in the talons
		box(m, "Bolt", 0.8, 0.22, 0.22, -0.9 + i * 0.9, 0.35 + (i % 2) * 0.25, -0.75, c.Accent, "Accent", 0, 0, if i % 2 == 0 then -25 else 25).Material = Enum.Material.Neon
	end
	for i = 0, 7 do
		local a = i * math.pi / 4
		box(m, "Halo", 0.38, 0.12, 0.15, math.cos(a) * 0.65, 5.0, -0.4 + math.sin(a) * 0.65, c.Accent, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

-- Celestial

BUILD.OracleDolphin = function(m, c)
	local back = Color3.fromRGB(206, 120, 160)
	local gold = Color3.fromRGB(255, 214, 90)
	ell(m, "Body", 2.2, 2.2, 3.4, 0, 2.6, 0.2, c.Primary, nil, -15) -- the leaping arc
	ell(m, "Back", 1.6, 0.8, 2.8, 0, 3.55, 0.3, back, nil, -15)
	ell(m, "Belly", 1.7, 1.0, 2.6, 0, 1.95, 0.0, c.Secondary, nil, -15)
	ell(m, "Head", 2.2, 2.0, 2.0, 0, 2.6, -1.5, c.Primary)
	eyes(m, 2.6, -1.5, 1.1, 1.0, 1.0, 0.45, 0.15, 0.24, nil, true)
	ell(m, "Beak", 0.8, 0.5, 0.8, 0, 2.05, -2.45, c.Secondary)
	disc(m, "Laurel", 0.25, 1.9, 0, 3.55, -1.5, c.Accent, "Accent")
	wedge(m, "Dorsal", 0.25, 1.0, 0.9, 0, 4.2, 0.5, back)
	for i = -1, 2 do -- star dots along the back
		ell(m, "Star", 0.3, 0.3, 0.3, 0, 3.95 - math.abs(i - 0.5) * 0.15, i * 0.55, gold, "Accent").Material = Enum.Material.Neon
	end
	both(function(s)
		ell(m, "Fin", 1.2, 0.2, 0.7, s * 1.2, 2.0, -0.6, c.Primary, nil, 0, 0, s * -30)
		ell(m, "Fluke", 1.1, 0.2, 0.6, s * 0.5, 1.2, 2.3, c.Primary, nil, 20, s * -25, 0)
	end)
	ell(m, "Tail", 0.8, 1.2, 1.2, 0, 1.6, 1.8, c.Primary, nil, 40)
	ell(m, "OrbitStar", 0.45, 0.45, 0.45, 1.2, 5.0, 0.0, WHITE, "Accent").Material = Enum.Material.Neon
end

-- Secret

BUILD.MarbleCerberus = function(m, c)
	local gold = Color3.fromRGB(255, 206, 70)
	local muz = Color3.fromRGB(214, 216, 226)
	local hy = quad(m, c, false, c.Primary, false, true)
	for _, x in { -1.45, 0, 1.45 } do -- three puppy heads side by side
		local y = if x == 0 then hy + 0.2 else hy - 0.1
		local r = if x == 0 then 1.0 else 0.9
		ell(m, "Head", 2.0 * r, 1.9 * r, 1.8 * r, x, y, -1.2, c.Primary)
		eyes(m, y, -1.2, 1.0 * r, 0.95 * r, 0.9 * r, 0.4 * r, 0.1, 0.22 * r, nil, true)
		ell(m, "Muzzle", 0.9 * r, 0.6 * r, 0.6 * r, x, y - 0.45 * r, -1.2 - 0.85 * r, muz)
		ell(m, "Nose", 0.3, 0.22, 0.2, x, y - 0.3 * r, -1.2 - 1.12 * r, EYE)
		disc(m, "Collar", 0.25, 1.5 * r, x, y - 0.95 * r, -1.0, gold, "Accent")
		ell(m, "Gem", 0.3, 0.3, 0.2, x, y - 0.95 * r, -1.0 - 0.75 * r, c.Secondary, "Accent").Material = Enum.Material.Neon
		for i = -1, 1 do -- azure lightning mane
			wedge(m, "Mane", 0.2, 0.7, 0.4, x + i * 0.35 * r, y + 1.0 * r, -0.9, c.Secondary, "Accent", 0, 0, i * -20).Material = Enum.Material.Neon
		end
		both(function(s)
			ell(m, "Ear", 0.35, 0.8, 0.5, x + s * 0.85 * r, y + 0.1, -1.1, Color3.fromRGB(236, 200, 206), nil, 0, 0, s * 20)
		end)
	end
	for i = 0, 2 do -- the bolt-shaped tail
		box(m, "Tail", 0.25, 0.6, 0.25, (i % 2) * 0.25, 2.2 + i * 0.5, 1.9 + i * 0.1, c.Secondary, "Accent", 0, 0, if i % 2 == 0 then 30 else -30).Material = Enum.Material.Neon
	end
end

-- Section 12, Day 17 wave 2: paste into src/client/Pets/Fallback.luau after the section 11 builders (or after
-- BUILD.BeamCow). Colours: c.Primary / c.Secondary / c.Accent are the SPEC colours (PiscesTwins aqua / pink / pale gold,
-- StarclawCrab coral / cream / cyan, ScorpioScorpion indigo / navy / red, TaurusBull white / midnight blue / gold,
-- PolarisBear navy / sky blue / pale gold, CapricornSeagoat teal / white / violet, AriesRam gold / cream / rose,
-- ZenithGiraffe peach / white / cyan). Halos are 8 neon dashes, as in wave 1.

BUILD.PiscesTwins = function(m, c)
	local fin = c.Primary:Lerp(WHITE, 0.45)
	ell(m, "Body", 2.2, 2.0, 3.0, 0, 2.4, 0, c.Primary)
	ell(m, "Belly", 1.7, 0.8, 2.4, 0, 1.75, -0.1, c.Primary:Lerp(WHITE, 0.6))
	eyes(m, 2.4, 0, 1.1, 1.0, 1.5, 0.48, 0.15, 0.25, nil, true)
	ell(m, "Mouth", 0.35, 0.3, 0.2, 0, 1.95, frontZ(0, 1.1, 1.0, 1.5, 0, -0.45), Color3.fromRGB(60, 110, 120))
	ell(m, "Dorsal", 0.2, 0.8, 1.3, 0, 3.4, 0.2, fin)
	both(function(s)
		ell(m, "Fin", 0.9, 0.2, 0.7, s * 1.15, 2.0, -0.2, fin, nil, 0, 0, s * -20)
		ell(m, "Tail", 0.2, 1.3, 0.9, 0, 2.4 + s * 0.5, 1.85, fin, nil, s * 35)
	end)
	-- the pink twin swims the other way on the pet's left: its face looks back (+Z)
	local x, y = -2.5, 2.75
	local fin2 = c.Secondary:Lerp(WHITE, 0.3)
	ell(m, "Twin", 2.0, 1.8, 2.8, x, y, 0.3, c.Secondary)
	ell(m, "TwinBelly", 1.5, 0.7, 2.2, x, y - 0.6, 0.4, c.Secondary:Lerp(WHITE, 0.5))
	ell(m, "TwinDorsal", 0.2, 0.8, 1.2, x, y + 0.95, 0.2, fin2)
	both(function(s)
		ell(m, "TwinTail", 0.2, 1.2, 0.85, x, y + s * 0.45, -1.4, fin2, nil, s * -35)
		ell(m, "TwinEye", 0.5, 0.55, 0.3, x + s * 0.45, y + 0.15, 1.6, EYE)
		ell(m, "TwinShine", 0.18, 0.18, 0.12, x + s * 0.45 + 0.12, y + 0.3, 1.74, WHITE)
	end)
	-- the ribbon of light from each tail to a star knot under the aqua fish
	local knot = Vector3.new(-0.4, 1.0, 0.4)
	for _, a in { Vector3.new(x, y - 0.3, -1.0), Vector3.new(0, 1.9, 1.3) } do
		for i = 1, 4 do
			local p = a:Lerp(knot, i / 5)
			ell(m, "Ribbon", 0.26, 0.26, 0.26, p.X, p.Y, p.Z, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end
	ell(m, "Knot", 0.55, 0.55, 0.55, knot.X, knot.Y, knot.Z, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.StarclawCrab = function(m, c)
	ell(m, "Body", 3.8, 1.5, 2.7, 0, 1.55, 0, c.Primary)
	ell(m, "Belly", 3.1, 0.5, 2.2, 0, 0.95, 0, c.Secondary)
	box(m, "Smile", 0.7, 0.1, 0.1, 0, 1.4, frontZ(0, 1.9, 0.75, 1.35, 0, -0.15), EYE)
	both(function(s)
		ell(m, "Blush", 0.5, 0.25, 0.2, s * 1.0, 1.55, frontZ(0, 1.9, 0.75, 1.35, 1.0, 0), BLUSH)
		ell(m, "Stalk", 0.25, 0.9, 0.25, s * 0.55, 2.5, -0.75, c.Primary)
		ell(m, "EyeBall", 0.8, 0.8, 0.65, s * 0.6, 3.05, -0.8, c.Secondary)
		ell(m, "Eye", 0.6, 0.65, 0.3, s * 0.6, 3.05, -1.05, EYE)
		ell(m, "Shine", 0.22, 0.22, 0.12, s * 0.6 + 0.12, 3.2, -1.18, WHITE)
		for i = 0, 3 do -- four legs a side, splayed out to the ground
			ell(m, "Leg", 1.5, 0.32, 0.32, s * 1.95, 0.75, -0.75 + i * 0.5, c.Primary, nil, 0, 0, s * -50)
		end
		ell(m, "Arm", 0.45, 1.3, 0.45, s * 1.55, 2.0, -0.95, c.Primary, nil, 20, 0, s * -30)
		ell(m, "Claw", 1.1, 1.4, 0.9, s * 1.95, 3.0, -1.2, c.Primary)
		for _, dx in { -0.25, 0.25 } do -- the two glowing claw tips, raised high
			ell(m, "ClawTip", 0.35, 0.6, 0.35, s * 1.95 + dx, 3.85, -1.2, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	for _, p in { { 0, 2.28, 0.6 }, { 0, 2.3, 0 }, { -0.55, 2.22, -0.5 }, { 0.55, 2.22, -0.5 } } do -- the Cancer stars
		ell(m, "Star", 0.28, 0.12, 0.28, p[1], p[2], p[3], c.Accent, "Accent").Material = Enum.Material.Neon
	end
end

BUILD.ScorpioScorpion = function(m, c)
	ell(m, "Body", 2.3, 1.3, 3.0, 0, 1.3, 0.3, c.Primary)
	ell(m, "Head", 2.3, 1.6, 1.7, 0, 1.45, -1.3, c.Primary)
	eyes(m, 1.45, -1.3, 1.15, 0.8, 0.85, 0.5, 0.05, 0.24, nil, true)
	for i = 0, 2 do
		ell(m, "Band", 2.4, 1.4, 0.2, 0, 1.3, -0.3 + i * 0.6, c.Secondary)
	end
	-- the bead tail arched over the back ({ y, z, size }), ending in one glowing star
	for i, p in { { 1.6, 1.7, 1.0 }, { 2.4, 2.2, 0.95 }, { 3.3, 2.2, 0.9 }, { 4.0, 1.7, 0.85 }, { 4.4, 0.9, 0.8 }, { 4.4, 0.1, 0.75 } } do
		ell(m, "Tail", p[3], p[3], p[3], 0, p[1], p[2], if i % 2 == 0 then c.Primary:Lerp(WHITE, 0.15) else c.Primary)
	end
	ell(m, "Star", 0.55, 0.55, 0.3, 0, 4.35, -0.55, c.Accent, "Accent").Material = Enum.Material.Neon
	for i = 0, 4 do -- its five points
		local a = RAD(90 + 72 * i)
		ell(m, "StarPoint", 0.25, 0.6, 0.2, math.cos(a) * 0.4, 4.35 + math.sin(a) * 0.4, -0.55, c.Accent, "Accent", 0, 0, 72 * i).Material = Enum.Material.Neon
	end
	both(function(s)
		for i = 0, 3 do
			ell(m, "Leg", 1.3, 0.28, 0.28, s * 1.3, 0.65, -0.6 + i * 0.45, c.Primary, nil, 0, 0, s * -50)
		end
		ell(m, "Arm", 0.4, 0.4, 1.3, s * 1.0, 1.0, -1.95, c.Primary, nil, 0, s * -25, 0)
		ell(m, "Pincer", 1.0, 0.8, 1.1, s * 1.35, 1.0, -2.6, c.Primary)
		ell(m, "Finger", 0.3, 0.3, 0.8, s * 1.15, 1.05, -3.2, c.Secondary)
		ell(m, "Finger", 0.35, 0.3, 0.8, s * 1.55, 1.0, -3.2, c.Secondary)
	end)
end

BUILD.TaurusBull = function(m, c)
	local gold = Color3.fromRGB(255, 206, 80)
	local star = Color3.fromRGB(255, 244, 196)
	local hy = quad(m, c, false, c.Primary)
	ell(m, "Hump", 2.2, 1.1, 1.6, 0, 2.75, -0.1, c.Primary)
	ell(m, "Hem", 2.8, 0.5, 2.1, 0, 2.3, 0.9, gold)
	ell(m, "Blanket", 2.7, 0.7, 2.0, 0, 2.5, 0.9, c.Secondary)
	snout(m, hy, Color3.fromRGB(255, 200, 208), Color3.fromRGB(214, 120, 140))
	ell(m, "NoseRing", 0.6, 0.6, 0.15, 0, hy - 0.75, -2.45, gold, "Accent")
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.25, 0.26, nil, true)
	both(function(s)
		for _, z in { -0.6, 1.15 } do
			box(m, "Hoof", 0.8, 0.3, 0.8, s * 0.75, 0.15, z, c.Secondary)
		end
		ell(m, "Horn", 1.4, 0.4, 0.4, s * 1.25, hy + 0.85, -1.0, gold, "Accent", 0, 0, s * 20)
		ell(m, "HornTip", 0.35, 0.8, 0.35, s * 1.95, hy + 1.25, -1.0, gold, "Accent", 0, 0, s * -15)
		ell(m, "Ear", 0.9, 0.35, 0.5, s * 1.4, hy + 0.3, -0.9, c.Primary)
		for _, p in { { 1.28, 2.5, 0.55 }, { 1.25, 2.5, 1.3 } } do -- stars on the blanket
			ell(m, "Star", 0.12, 0.25, 0.25, s * p[1], p[2], p[3], star, "Accent").Material = Enum.Material.Neon
		end
	end)
	disc(m, "CrownRing", 0.15, 1.4, 0, 3.45, 0.75, gold, "Accent")
	for i = 0, 6 do -- the crown of seven stars over the back
		local a = i / 7 * math.pi * 2
		ell(m, "CrownStar", 0.3, 0.3, 0.3, math.cos(a) * 0.7, 3.65, 0.75 + math.sin(a) * 0.7, star, "Accent").Material = Enum.Material.Neon
	end
	ell(m, "Tail", 0.2, 1.4, 0.2, 0, 1.9, 1.85, c.Primary, nil, 20)
	ell(m, "TailTuft", 0.4, 0.5, 0.4, 0, 1.25, 2.05, c.Secondary)
end

BUILD.PolarisBear = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	ell(m, "Body", 2.4, 2.5, 2.0, 0, 2.0, 0.1, c.Primary)
	ell(m, "Belly", 1.6, 1.8, 0.8, 0, 1.9, -0.7, c.Primary:Lerp(c.Secondary, 0.2))
	ell(m, "Head", 2.6, 2.2, 2.2, 0, 4.0, -0.1, c.Primary)
	eyes(m, 4.0, -0.1, 1.3, 1.1, 1.1, 0.55, 0.15, 0.26, c.Primary:Lerp(c.Secondary, 0.3), true)
	ell(m, "Muzzle", 1.0, 0.7, 0.6, 0, 3.5, -1.1, c.Secondary)
	ell(m, "Nose", 0.38, 0.25, 0.25, 0, 3.7, -1.38, Color3.fromRGB(22, 28, 66))
	both(function(s)
		ell(m, "Ear", 0.8, 0.8, 0.45, s * 1.0, 5.0, -0.1, c.Primary)
		ell(m, "EarIn", 0.45, 0.45, 0.2, s * 1.0, 5.0, -0.32, c.Secondary)
		ell(m, "Arm", 0.75, 1.6, 0.75, s * 1.3, 2.2, -0.2, c.Primary, nil, 0, 0, s * 15)
		ell(m, "Paw", 0.8, 0.7, 0.8, s * 1.45, 1.4, -0.3, c.Secondary)
		ell(m, "Leg", 0.95, 1.0, 1.0, s * 0.6, 0.55, 0.1, c.Primary)
		ell(m, "Foot", 1.0, 0.4, 1.2, s * 0.6, 0.2, -0.1, c.Secondary)
		ell(m, "BackStar", 0.3, 0.3, 0.15, s * 0.45, 2.6, 0.92, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "BackStar", 0.3, 0.3, 0.15, s * 0.5, 1.9, 1.0, c.Accent, "Accent").Material = Enum.Material.Neon
		for _, p in { { 1.35, 2.2 }, { 2.1, 2.6 } } do -- tail stars on both sides of the beads
			ell(m, "TailStar", 0.25, 0.25, 0.25, s * 0.2, p[1], p[2], c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	-- the long tail curls up behind ({ y, z }); the tip star (Polaris) is the brightest
	for _, p in { { 1.2, 1.05 }, { 1.05, 1.45 }, { 1.1, 1.85 }, { 1.35, 2.2 }, { 1.7, 2.45 }, { 2.1, 2.6 }, { 2.55, 2.65 }, { 2.95, 2.65 } } do
		ell(m, "Tail", 0.55, 0.55, 0.55, 0, p[1], p[2], c.Primary)
	end
	ell(m, "Polaris", 0.75, 0.75, 0.75, 0, 3.45, 2.65, WHITE, "Accent").Material = Enum.Material.Neon
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.75, 5.75, -0.1 + math.sin(a) * 0.75, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.CapricornSeagoat = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	ell(m, "Body", 2.3, 2.0, 2.4, 0, 2.6, 0.6, c.Primary)
	ell(m, "Fleece", 2.7, 2.4, 1.9, 0, 2.8, -0.5, c.Secondary)
	ell(m, "Head", 2.2, 2.0, 1.9, 0, 4.25, -1.0, c.Secondary)
	eyes(m, 4.25, -1.0, 1.1, 1.0, 0.95, 0.5, 0.1, 0.22, nil, true)
	ell(m, "Muzzle", 1.1, 0.7, 0.6, 0, 3.75, -1.85, Color3.fromRGB(236, 228, 236))
	ell(m, "Nose", 0.35, 0.2, 0.2, 0, 3.9, -2.12, Color3.fromRGB(120, 96, 120))
	ell(m, "Beard", 0.4, 0.8, 0.35, 0, 3.15, -1.75, Color3.fromRGB(214, 226, 228))
	both(function(s)
		ell(m, "Horn", 0.3, 1.2, 0.3, s * 0.45, 5.4, -0.75, c.Accent, nil, 40, 0, 0)
		ell(m, "HornTip", 0.25, 0.8, 0.25, s * 0.5, 5.75, -0.1, c.Accent, nil, 80, 0, 0)
		ell(m, "Ear", 0.9, 0.3, 0.45, s * 1.3, 4.3, -0.9, c.Secondary, nil, 0, 0, s * -15)
		ell(m, "FrontLeg", 0.6, 1.4, 0.6, s * 0.6, 1.7, -0.9, c.Secondary, nil, -20, 0, 0)
		box(m, "Hoof", 0.6, 0.35, 0.6, s * 0.6, 1.0, -1.15, Color3.fromRGB(96, 66, 150))
	end)
	featherWings(m, 3.3, 0.5, Color3.fromRGB(196, 170, 255), c.Accent, 1.8) -- the fins of light
	for i = 0, 9 do -- the coiled fish tail
		local t = i / 9
		local a = RAD(-30 + 380 * t)
		local r = 1.2 - 0.8 * t
		local sz = 1.2 - 0.7 * t
		ell(m, "Tail", sz, sz, sz, 0, 1.6 + r * math.cos(a), 1.8 + r * math.sin(a), c.Primary)
	end
	ell(m, "Fluke", 1.6, 0.2, 0.6, 0, 1.99, 1.73, c.Primary:Lerp(WHITE, 0.4))
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.38, 0.12, 0.15, math.cos(a) * 0.7, 6.15, -1.0 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.AriesRam = function(m, c)
	local star = Color3.fromRGB(255, 255, 240)
	quad(m, c, false, c.Secondary, false, true)
	for i = 0, 7 do -- the ball of golden fleece
		local a = i / 8 * math.pi * 2
		ell(m, "Fleece", 1.1, 1.1, 1.1, math.cos(a) * 1.2, 1.6, 0.3 + math.sin(a) * 1.5, c.Primary)
		ell(m, "Fleece", 1.0, 1.0, 1.0, math.cos(a) * 0.75, 2.4, 0.3 + math.sin(a) * 0.95, c.Primary)
	end
	ell(m, "Head", 2.1, 2.0, 1.9, 0, 2.9, -1.4, c.Secondary)
	ell(m, "Cap", 1.8, 0.8, 1.4, 0, 3.8, -1.3, c.Primary)
	eyes(m, 2.9, -1.4, 1.05, 1.0, 0.95, 0.45, 0.05, 0.24, nil, true)
	ell(m, "Muzzle", 1.1, 0.7, 0.5, 0, 2.4, -2.2, Color3.fromRGB(242, 222, 192))
	ell(m, "Nose", 0.35, 0.22, 0.2, 0, 2.6, -2.42, Color3.fromRGB(170, 104, 110))
	both(function(s)
		for i = 0, 11 do -- a rose spiral horn beside the head
			local t = i / 11
			local a = RAD(-20 + 330 * t)
			local r = 0.7 - 0.4 * t
			local sz = 0.55 - 0.25 * t
			ell(m, "Horn", sz, sz, sz, s * (0.9 + 0.35 * t), 3.0 + r * math.cos(a), -1.2 + r * math.sin(a), if i % 2 == 0 then c.Accent else c.Accent:Lerp(EYE, 0.15))
		end
		for _, z in { -0.6, 1.15 } do
			box(m, "Hoof", 0.8, 0.3, 0.8, s * 0.75, 0.15, z, Color3.fromRGB(120, 70, 84))
		end
		-- the four Aries stars on the fleece puffs, the second one the brightest
		for i, p in { { 1.37, 1.75, -0.8 }, { 1.72, 1.85, 0.1 }, { 1.73, 1.6, 0.55 }, { 1.37, 1.45, 1.4 } } do
			local r = if i == 2 then 0.38 else 0.26
			ell(m, "Star", 0.15, r, r, s * p[1], p[2], p[3], star, "Accent").Material = Enum.Material.Neon
		end
	end)
	ell(m, "Tail", 0.6, 0.6, 0.6, 0, 2.1, 2.3, c.Primary)
	ell(m, "OrbitStar", 0.45, 0.45, 0.45, 1.1, 3.9, 0.9, star, "Accent").Material = Enum.Material.Neon
end

BUILD.ZenithGiraffe = function(m, c)
	local star = Color3.fromRGB(255, 255, 255)
	local mane = Color3.fromRGB(206, 110, 66)
	quad(m, c, false, c.Primary, false, true)
	-- the neck leans 10 degrees forward: its centre line runs z = -0.85 - (y - 3.9) * 0.176
	ell(m, "Neck", 1.1, 3.4, 1.1, 0, 3.9, -0.85, c.Primary, nil, -10)
	ell(m, "Mane", 0.25, 3.0, 0.35, 0, 4.0, -0.35, mane, nil, -10)
	ell(m, "Head", 1.7, 1.5, 2.0, 0, 5.9, -1.6, c.Primary)
	eyes(m, 5.9, -1.6, 0.85, 0.75, 1.0, 0.42, 0.12, 0.22, nil, true)
	ell(m, "Muzzle", 1.1, 0.8, 0.8, 0, 5.5, -2.5, c.Primary:Lerp(WHITE, 0.45))
	ell(m, "Nose", 0.3, 0.2, 0.2, 0, 5.7, -2.88, Color3.fromRGB(150, 90, 70))
	-- a point just outside the body ellipsoid (quad's Body: 2.5 x 2.0 x 3.1 at y 1.6, z 0.3) on the +x flank
	local function flank(y: number, z: number): number
		return 1.25 * math.sqrt(math.max(0, 1 - (y - 1.6) ^ 2 - ((z - 0.3) / 1.55) ^ 2)) + 0.02
	end
	both(function(s)
		ell(m, "Ossicone", 0.25, 0.7, 0.25, s * 0.35, 6.8, -1.45, Color3.fromRGB(255, 206, 160))
		ell(m, "HornStar", 0.35, 0.35, 0.35, s * 0.35, 7.2, -1.45, c.Accent, "Accent").Material = Enum.Material.Neon
		ell(m, "Ear", 0.8, 0.25, 0.4, s * 1.0, 6.0, -1.45, c.Primary, nil, 0, 0, s * -20)
		for _, y in { 3.2, 3.9, 4.6 } do -- star spots up the neck
			ell(m, "Star", 0.12, 0.26, 0.26, s * 0.55, y, -0.85 - (y - 3.9) * 0.176, star, "Accent").Material = Enum.Material.Neon
		end
		for _, p in { { 1.9, 0.0 }, { 2.2, 0.7 }, { 1.8, 1.3 } } do -- and on the flank
			ell(m, "Star", 0.12, 0.26, 0.26, s * flank(p[1], p[2]), p[1], p[2], star, "Accent").Material = Enum.Material.Neon
		end
		for _, z in { -0.6, 1.15 } do
			box(m, "Hoof", 0.8, 0.3, 0.8, s * 0.75, 0.15, z, Color3.fromRGB(110, 72, 64))
		end
	end)
	for i = 0, 6 do -- the ring of stars round its head
		local a = i / 7 * math.pi * 2
		ell(m, "RingStar", 0.32, 0.32, 0.32, math.cos(a) * 1.1, 7.0, -1.45 + math.sin(a) * 1.1, star, "Accent").Material = Enum.Material.Neon
	end
	ell(m, "Tail", 0.2, 1.2, 0.2, 0, 1.9, 1.85, c.Primary, nil, 20)
	ell(m, "TailTuft", 0.35, 0.45, 0.35, 0, 1.3, 2.05, mane)
end

-- Section 13 (Chrono Sanctum), Day 18 wave 3: the primitive fallbacks of ClockworkCuckoo, BygoneDodo, PendulumAnkylo,
-- DialTriceratops, SabreCub, MillenniumCrane, ParadoxPtero, EpochMammoth, RelicPlesio (Fallback.luau's helpers only).

BUILD.ClockworkCuckoo = function(m, c)
	local wood = Color3.fromRGB(166, 108, 64)
	local brass = Color3.fromRGB(206, 150, 60)
	bird(m, c, c.Primary:Lerp(EYE, 0.2), false)
	-- the cuckoo-clock house on its back: walls, a gable roof (a block on its edge) and the clock face on the back wall
	box(m, "House", 1.5, 1.4, 1.3, 0, 3.4, 1.3, wood)
	box(m, "Roof", 1.35, 1.35, 1.7, 0, 4.1, 1.3, Color3.fromRGB(206, 84, 66), nil, 0, 0, 45)
	ell(m, "Clock", 0.95, 0.95, 0.12, 0, 3.45, 1.98, c.Accent, "Accent").Material = Enum.Material.Neon
	box(m, "Hand", 0.1, 0.4, 0.06, 0, 3.6, 2.05, wood:Lerp(EYE, 0.4))
	box(m, "Hand", 0.3, 0.1, 0.06, -0.12, 3.45, 2.05, wood:Lerp(EYE, 0.4))
	-- the pendulum tail: a rod reaching back and down to a round bob
	box(m, "Rod", 0.12, 1.9, 0.12, 0, 2.0, 2.45, brass, nil, 40)
	ell(m, "Bob", 0.85, 0.85, 0.35, 0, 1.25, 3.05, brass, "Accent")
end

BUILD.BygoneDodo = function(m, c)
	local brass = Color3.fromRGB(206, 150, 60)
	local sand = Color3.fromRGB(255, 214, 110)
	ell(m, "Body", 3.2, 3.0, 3.2, 0, 2.0, 0.2, c.Primary)
	ell(m, "Belly", 2.2, 2.0, 1.2, 0, 1.8, -0.95, c.Secondary)
	ell(m, "Head", 2.3, 2.1, 2.1, 0, 4.0, -0.7, c.Primary)
	ell(m, "Face", 1.6, 1.3, 0.6, 0, 3.85, -1.55, c.Secondary)
	eyes(m, 4.0, -0.7, 1.15, 1.05, 1.05, 0.52, 0.2, 0.24, nil, true)
	ell(m, "Beak", 0.9, 0.75, 1.3, 0, 3.7, -2.1, Color3.fromRGB(238, 226, 186))
	ell(m, "BeakTip", 0.95, 0.95, 0.75, 0, 3.6, -2.75, c.Accent, "Accent")
	ell(m, "Hook", 0.4, 0.5, 0.35, 0, 3.15, -2.9, c.Accent, "Accent")
	both(function(s)
		ell(m, "Wing", 0.45, 0.9, 1.1, s * 1.6, 2.3, 0.2, c.Primary:Lerp(EYE, 0.18))
		ell(m, "Leg", 0.7, 1.0, 0.7, s * 0.65, 0.5, 0.1, c.Accent, "Accent")
		ell(m, "Foot", 0.85, 0.28, 1.1, s * 0.65, 0.14, -0.3, c.Accent, "Accent")
	end)
	-- the gear crown: a level disc with eight teeth
	disc(m, "Gear", 0.22, 1.1, 0, 5.2, -0.7, c.Accent, "Accent")
	for i = 0, 7 do
		local a = i / 8 * math.pi * 2
		box(m, "GearTooth", 0.3, 0.22, 0.26, math.cos(a) * 0.62, 5.2, -0.7 + math.sin(a) * 0.62, c.Accent, "Accent", 0, -math.deg(a), 0)
	end
	-- the pocket watch on its chest
	ell(m, "Watch", 1.0, 1.0, 0.3, 0, 2.2, -1.5, brass)
	ell(m, "WatchFace", 0.72, 0.72, 0.12, 0, 2.2, -1.64, WHITE)
	-- the curly tail tuft of glowing sand ({ y, z })
	for i, p in { { 2.6, 1.75 }, { 3.0, 2.1 }, { 3.5, 2.15 }, { 3.9, 1.85 }, { 3.75, 1.5 } } do
		local d = 0.62 - i * 0.07
		ell(m, "TailTuft", d, d, d, 0, p[1], p[2], sand, "Accent").Material = Enum.Material.Neon
	end
end

BUILD.PendulumAnkylo = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local horn = Color3.fromRGB(244, 232, 200)
	ell(m, "Body", 3.4, 1.9, 4.0, 0, 1.6, 0.3, c.Primary)
	ell(m, "Dome", 3.5, 1.7, 3.9, 0, 2.1, 0.4, c.Primary:Lerp(EYE, 0.3))
	for ix = -1, 1 do -- brass studs on the armour
		for iz = 0, 3 do
			ell(m, "Stud", 0.32, 0.25, 0.32, ix * 0.8, 2.9 - math.abs(ix) * 0.18 - math.abs(iz - 1.5) * 0.08, -0.8 + iz * 0.8, c.Secondary)
		end
	end
	ell(m, "Head", 2.0, 1.5, 1.6, 0, 1.6, -2.2, c.Primary)
	eyes(m, 1.6, -2.2, 1.0, 0.75, 0.8, 0.45, 0.15, 0.2, c.Primary:Lerp(WHITE, 0.3), true)
	ell(m, "Beak", 1.0, 0.5, 0.5, 0, 1.2, -2.95, c.Secondary)
	both(function(s)
		for _, z in { -0.9, 1.5 } do
			ell(m, "Leg", 0.95, 1.2, 0.95, s * 1.0, 0.6, z, c.Primary)
		end
		for i = 0, 3 do
			ell(m, "Spike", 0.6, 0.25, 0.3, s * 1.85, 1.75, -0.9 + i * 0.85, horn)
		end
	end)
	-- the tail and its pendulum club
	ell(m, "Tail", 0.9, 0.8, 1.6, 0, 1.6, 2.7, c.Primary)
	box(m, "Rod", 0.25, 0.25, 0.9, 0, 1.6, 3.6, c.Secondary)
	ell(m, "Bob", 1.3, 1.3, 1.0, 0, 1.6, 4.3, c.Secondary)
	ell(m, "BobGem", 0.5, 0.5, 1.1, 0, 1.6, 4.3, c.Accent, "Accent").Material = Enum.Material.Neon
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.38, 0.12, 0.15, math.cos(a) * 0.7, 3.2, -2.2 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.DialTriceratops = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local horn = Color3.fromRGB(255, 250, 236)
	local light = Color3.fromRGB(255, 244, 190)
	local hy = quad(m, c, false, c.Primary)
	-- the frill: an upright disc behind the head (a cylinder with its axis fore and aft), its dial a step proud
	local fy, fz = hy + 0.7, -0.3
	add(m, "Frill", "Cyl", Vector3.new(0.4, 4.2, 4.2), CFrame.new(0, fy, fz) * CFrame.Angles(0, math.pi / 2, 0), c.Primary)
	add(m, "Dial", "Cyl", Vector3.new(0.5, 3.5, 3.5), CFrame.new(0, fy, fz) * CFrame.Angles(0, math.pi / 2, 0), c.Secondary)
	for i = 0, 11 do
		local a = i / 12 * math.pi * 2
		ell(m, "Gem", 0.3, 0.3, 0.62, math.sin(a) * 1.5, fy + math.cos(a) * 1.5, fz, c.Accent, "Accent").Material = Enum.Material.Neon
		local b = (i + 0.5) / 12 * math.pi * 2
		if fy + math.cos(b) * 2.4 > 2.9 then -- rays of light round the rim, not inside the shoulders
			box(m, "Ray", 0.2, 0.7, 0.2, math.sin(b) * 2.4, fy + math.cos(b) * 2.4, fz, light, "Accent", 0, 0, -math.deg(b)).Material = Enum.Material.Neon
		end
	end
	for _, z in { fz - 0.28, fz + 0.28 } do -- the two hands, on both faces
		box(m, "Hand", 0.16, 1.3, 0.08, 0, fy + 0.65, z, Color3.fromRGB(206, 150, 60))
		box(m, "Hand", 0.16, 0.9, 0.08, 0.38, fy + 0.22, z, Color3.fromRGB(206, 150, 60), nil, 0, 0, -60)
	end
	ell(m, "Beak", 1.1, 0.8, 0.7, 0, hy - 0.4, -2.05, c.Secondary)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.25, 0.26, nil, true)
	ell(m, "NoseHorn", 0.3, 0.7, 0.3, 0, hy + 0.15, -2.15, horn, nil, -20)
	both(function(s)
		ell(m, "BrowHorn", 0.3, 1.4, 0.3, s * 0.6, hy + 1.2, -1.9, horn, nil, -50)
	end)
	ell(m, "Tail", 0.9, 0.8, 1.6, 0, 1.6, 2.2, c.Primary, nil, -15)
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.38, 0.12, 0.15, math.cos(a) * 0.7, hy + 1.75, -1.3 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.SabreCub = function(m, c)
	local star = Color3.fromRGB(255, 255, 236)
	local hy = quad(m, c, false, c.Primary)
	snout(m, hy, c.Secondary, Color3.fromRGB(130, 74, 74))
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.25, 0.26, nil, true)
	-- a point just outside the body ellipsoid (quad's Body: 2.5 x 2.0 x 3.1 at y 1.6, z 0.3) on the +x flank
	local function flank(y: number, z: number): number
		return 1.25 * math.sqrt(math.max(0, 1 - (y - 1.6) ^ 2 - ((z - 0.3) / 1.55) ^ 2)) + 0.02
	end
	both(function(s)
		ell(m, "Ear", 0.8, 0.8, 0.45, s * 0.8, hy + 1.1, -0.9, c.Primary)
		ell(m, "EarIn", 0.45, 0.45, 0.2, s * 0.8, hy + 1.1, -1.12, Color3.fromRGB(255, 190, 170))
		ell(m, "Cheek", 0.9, 0.6, 0.5, s * 1.25, hy - 0.4, -1.1, c.Secondary, nil, 0, 0, s * 20)
		ell(m, "Fang", 0.22, 1.1, 0.22, s * 0.4, hy - 1.05, -2.2, WHITE) -- the long sabre fangs
		for _, z in { -0.6, 1.15 } do
			box(m, "Paw", 0.8, 0.3, 0.85, s * 0.75, 0.15, z, c.Secondary)
		end
		for _, p in { { 2.0, 0.3 }, { 1.45, -0.5 }, { 1.45, 1.1 } } do -- the hourglass marks on the flank
			ell(m, "Mark", 0.12, 0.42, 0.3, s * flank(p[1], p[2]), p[1], p[2], c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	ell(m, "BrowMark", 0.3, 0.42, 0.12, 0, hy + 0.65, -2.02, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "Tail", 0.6, 0.6, 0.6, 0, 2.1, 1.95, c.Primary)
	ell(m, "OrbitStar", 0.45, 0.45, 0.45, 1.1, 3.9, 0.9, star, "Accent").Material = Enum.Material.Neon
end

BUILD.MillenniumCrane = function(m, c)
	local leg = Color3.fromRGB(74, 72, 94)
	ell(m, "Body", 2.0, 1.7, 2.6, 0, 3.0, 0.2, c.Primary)
	both(function(s)
		box(m, "Leg", 0.22, 2.3, 0.22, s * 0.42, 1.15, 0.2, leg)
		ell(m, "Foot", 0.55, 0.2, 0.95, s * 0.42, 0.1, -0.1, leg)
		ell(m, "Wing", 0.35, 1.2, 2.2, s * 0.95, 3.1, 0.45, c.Primary, nil, -10)
		ell(m, "WingTip", 0.3, 0.8, 1.0, s * 0.95, 2.85, 1.45, c.Secondary, nil, -25)
	end)
	ell(m, "Bustle", 0.9, 1.3, 1.2, 0, 3.0, 1.75, c.Secondary, nil, 30)
	-- the S-curved neck ({ y, z }), its middle black
	for _, p in { { 3.6, -0.9 }, { 4.1, -1.3 }, { 4.7, -1.35 }, { 5.3, -1.15 }, { 5.8, -1.1 } } do
		ell(m, "Neck", 0.75, 0.8, 0.75, 0, p[1], p[2], if p[1] > 4 and p[1] < 5.5 then c.Secondary else c.Primary)
	end
	ell(m, "Head", 1.5, 1.3, 1.6, 0, 6.3, -1.3, c.Primary)
	eyes(m, 6.3, -1.3, 0.75, 0.65, 0.8, 0.36, 0.1, 0.2, nil, true)
	ell(m, "Beak", 0.3, 0.3, 1.5, 0, 6.15, -2.6, Color3.fromRGB(240, 200, 110))
	disc(m, "Crown", 0.25, 0.8, 0, 7.05, -1.3, c.Accent, "Accent")
	-- the endless ribbon of sand round its legs: it rises and falls twice a turn
	for i = 0, 15 do
		local a = i / 16 * math.pi * 2
		box(m, "Sand", 0.85, 0.35, 0.18, math.cos(a) * 2.1, 1.3 + 0.35 * math.sin(2 * a), 0.2 + math.sin(a) * 2.1, c.Accent, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.ParadoxPtero = function(m, c)
	local space = Color3.fromRGB(14, 12, 40)
	ell(m, "Body", 2.6, 2.6, 2.6, 0, 2.0, 0.1, c.Primary)
	ell(m, "Belly", 1.8, 1.8, 1.0, 0, 1.8, -0.85, c.Secondary)
	ell(m, "Head", 2.3, 2.0, 2.1, 0, 3.9, -0.6, c.Primary)
	eyes(m, 3.9, -0.6, 1.15, 1.0, 1.05, 0.5, 0.15, 0.24, nil, true)
	ell(m, "Beak", 0.7, 0.6, 2.2, 0, 3.6, -2.2, c.Secondary, nil, 8)
	ell(m, "Crest", 0.4, 0.8, 2.4, 0, 5.2, 0.5, c.Primary, nil, 38)
	ell(m, "CrestTip", 0.35, 0.6, 0.9, 0, 5.8, 1.25, c.Accent, "Accent", 38)
	both(function(s)
		ell(m, "Leg", 0.7, 1.0, 0.7, s * 0.6, 0.5, 0.1, c.Primary)
		ell(m, "WingArm", 2.8, 0.45, 0.45, s * 2.3, 4.2, 0.5, c.Primary, nil, 0, 0, s * 30)
		box(m, "WingSkin", 2.6, 2.0, 0.15, s * 2.6, 3.1, 0.55, space, nil, 0, 0, s * 12) -- the window to space
		for _, p in { { 1.9, 3.6 }, { 2.8, 2.9 }, { 3.4, 3.7 }, { 2.3, 2.5 } } do
			ell(m, "Star", 0.2, 0.2, 0.3, s * p[1], p[2], 0.55, WHITE, "Accent").Material = Enum.Material.Neon
		end
	end)
	ell(m, "Tail", 0.5, 0.45, 1.0, 0, 1.9, 1.6, c.Primary)
	-- two small planets, one ringed
	ell(m, "Planet", 0.8, 0.8, 0.8, 2.3, 1.1, 0.1, c.Accent, "Accent")
	disc(m, "PlanetRing", 0.08, 1.5, 2.3, 1.1, 0.1, Color3.fromRGB(255, 244, 200), "Accent")
	ell(m, "Planet2", 0.55, 0.55, 0.55, -2.3, 1.1, 0.1, Color3.fromRGB(255, 120, 170))
end

BUILD.EpochMammoth = function(m, c)
	local gold = c.Secondary
	local rainbow = { Color3.fromRGB(255, 70, 70), Color3.fromRGB(255, 200, 40), Color3.fromRGB(80, 230, 90), Color3.fromRGB(40, 200, 255), Color3.fromRGB(150, 90, 255), Color3.fromRGB(255, 80, 220) }
	local hy = quad(m, c, false, c.Primary)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.25, 0.26, c.Accent, false)
	for i, p in { { 2.4, -2.0 }, { 1.7, -2.3 }, { 1.0, -2.45 }, { 0.6, -2.85 } } do -- the trunk ({ y, z })
		local d = 0.95 - i * 0.1
		ell(m, "Trunk", d, 0.9, d, 0, p[1], p[2], c.Primary)
	end
	both(function(s)
		for i, p in { { 2.2, -2.2 }, { 1.9, -2.9 }, { 2.3, -3.4 }, { 2.9, -3.5 } } do -- a curled gold tusk
			local d = 0.5 - i * 0.06
			ell(m, "Tusk", d, d, d + 0.3, s * (0.75 + 0.12 * i), p[1], p[2], gold, "Accent")
		end
		ell(m, "Ear", 1.0, 1.2, 0.3, s * 1.6, hy + 0.3, -0.9, c.Primary)
		for _, z in { -0.6, 1.15 } do
			box(m, "Foot", 0.85, 0.3, 0.85, s * 0.75, 0.15, z, gold)
		end
		for i = 1, 6 do -- thin rainbow lines: the hem of its coat
			box(m, "Edge", 0.08, 0.1, 0.5, s * 1.2, 1.0, -1.45 + i * 0.5, rainbow[i], "Accent").Material = Enum.Material.Neon
		end
		ell(m, "Clock", 0.1, 0.8, 0.8, s * 0.62, 3.7, 0.9, WHITE)
	end)
	-- the clock tower on its back: gold blanket, black tower, clock faces, a gold roof and two hands on the spire
	box(m, "Blanket", 1.9, 0.2, 1.9, 0, 2.65, 0.9, gold)
	box(m, "Tower", 1.2, 1.7, 1.2, 0, 3.6, 0.9, c.Primary)
	for i, x in { -0.6, 0.6 } do -- its corners carry the rainbow too
		for j, z in { 0.3, 1.5 } do
			box(m, "Edge", 0.1, 1.7, 0.1, x, 3.6, z, rainbow[i * 2 + j - 2], "Accent").Material = Enum.Material.Neon
		end
	end
	ell(m, "Clock", 0.8, 0.8, 0.1, 0, 3.7, 0.28, WHITE)
	ell(m, "Clock", 0.8, 0.8, 0.1, 0, 3.7, 1.52, WHITE)
	ell(m, "Roof", 1.5, 0.9, 1.5, 0, 4.75, 0.9, gold)
	box(m, "Hand", 0.2, 0.1, 1.0, 0, 5.3, 0.55, gold, "Accent")
	box(m, "Hand", 0.7, 0.1, 0.2, 0.3, 5.3, 0.9, gold, "Accent")
	-- the Supreme mark: a crown and two halos over the head
	disc(m, "Crown", 0.5, 1.1, 0, hy + 1.35, -1.0, gold, "Accent")
	for _, ring in { { hy + 2.0, 0.8 }, { hy + 2.5, 0.55 } } do
		for i = 0, 7 do
			local a = (i + 0.5) / 8 * math.pi * 2
			box(m, "Halo", ring[2] * 0.6, 0.12, 0.15, math.cos(a) * ring[2], ring[1], -1.0 + math.sin(a) * ring[2], gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
		end
	end
	ell(m, "Tail", 0.2, 1.2, 0.2, 0, 1.9, 1.85, c.Primary, nil, 20)
end

BUILD.RelicPlesio = function(m, c)
	local brass = Color3.fromRGB(206, 150, 60)
	local sand = Color3.fromRGB(255, 214, 110)
	ell(m, "Body", 3.0, 2.2, 3.8, 0, 2.0, 0.4, c.Primary)
	ell(m, "Belly", 2.6, 1.2, 3.4, 0, 1.45, 0.4, c.Secondary)
	ell(m, "Hump", 1.6, 1.0, 1.2, 0, 3.1, -0.9, c.Primary)
	ell(m, "Hump", 1.5, 0.9, 1.1, 0, 3.0, 1.7, c.Primary)
	for _, p in { { 3.0, -1.6 }, { 3.7, -2.2 }, { 4.5, -2.5 }, { 5.3, -2.5 }, { 6.0, -2.4 } } do -- the long neck ({ y, z })
		ell(m, "Neck", 1.0, 1.0, 1.0, 0, p[1], p[2], c.Primary)
	end
	ell(m, "Head", 1.7, 1.4, 1.9, 0, 6.6, -2.7, c.Primary)
	eyes(m, 6.6, -2.7, 0.85, 0.7, 0.95, 0.4, 0.1, 0.22, nil, true)
	ell(m, "Snout", 1.1, 0.6, 0.6, 0, 6.3, -3.6, c.Secondary)
	both(function(s)
		ell(m, "Flipper", 1.8, 0.3, 1.0, s * 2.0, 1.2, -0.6, c.Secondary, nil, 0, 0, s * -25)
		ell(m, "Flipper", 1.5, 0.3, 0.85, s * 1.9, 1.2, 1.5, c.Secondary, nil, 0, 0, s * -25)
		for _, z in { 0.0, 0.9 } do
			box(m, "Post", 0.12, 2.5, 0.12, s * 0.55, 4.6, z, brass)
		end
	end)
	ell(m, "Tail", 1.1, 0.9, 2.0, 0, 2.0, 2.9, c.Primary)
	-- the hourglass on its back: the sand sits under the top of each bulb, because it falls upward
	disc(m, "GlassBase", 0.2, 1.4, 0, 3.35, 0.45, brass)
	disc(m, "GlassTop", 0.2, 1.4, 0, 5.85, 0.45, brass)
	ell(m, "BulbLow", 1.0, 1.3, 1.0, 0, 3.95, 0.45, c.Accent)
	ell(m, "BulbHigh", 1.0, 1.3, 1.0, 0, 5.25, 0.45, c.Accent)
	ell(m, "Sand", 0.85, 0.6, 0.85, 0, 5.5, 0.45, sand, "Accent").Material = Enum.Material.Neon
	ell(m, "Sand", 0.45, 0.5, 0.45, 0, 4.4, 0.45, sand, "Accent").Material = Enum.Material.Neon
end

-- Section 14, World Tree (Day 18 wave 3): paste into src/client/Pets/Fallback.luau after the section 13 builders.
-- Colours: c.Primary / c.Secondary / c.Accent are the SPEC colours (SapdropGecko blue / cream / amber, DewdropCapybara
-- tan / cream / dew cyan, FruitbeakToucan blue-black / orange / green, BlossomSloth moss green / cream / pink,
-- SunfurMonkey gold / sky blue / pale gold, LanternFirefly lime / slate / pale gold, LeafsailAnt red / lime / pale gold,
-- CrownQuetzal pearl / emerald / gold, RunetailSquirrel orange / cream / comet green). Halos are 8 neon dashes, as in
-- wave 1; the Eternal ring is 12 neon dashes, the Cosmic window a dark neon patch with star dots, the Supreme rainbow
-- lines six neon strips in the card colours.

BUILD.SapdropGecko = function(m, c)
	local spot = c.Primary:Lerp(Color3.new(0, 0, 0), 0.3)
	ell(m, "Body", 2.4, 1.3, 3.2, 0, 1.0, 0.2, c.Primary)
	ell(m, "Belly", 1.9, 0.5, 2.6, 0, 0.6, 0.2, c.Secondary)
	ell(m, "Head", 2.7, 1.5, 2.0, 0, 1.5, -1.6, c.Primary)
	box(m, "Smile", 1.2, 0.1, 0.1, 0, 1.15, -2.55, EYE)
	both(function(s)
		ell(m, "EyeMound", 1.0, 1.0, 1.0, s * 0.75, 2.1, -1.9, c.Primary)
		ell(m, "Eye", 0.75, 0.8, 0.4, s * 0.8, 2.15, -2.3, EYE)
		ell(m, "Shine", 0.25, 0.25, 0.15, s * 0.8 + 0.15, 2.3, -2.48, WHITE)
		ell(m, "Blush", 0.45, 0.22, 0.2, s * 0.95, 1.5, -2.45, BLUSH)
		ell(m, "Spot", 0.4, 0.12, 0.4, s * 0.55, 1.62, 0.5, spot)
		for _, z in { -0.8, 1.2 } do -- splayed legs on round cream toe pads
			ell(m, "Leg", 1.3, 0.45, 0.45, s * 1.3, 0.55, z, c.Primary, nil, 0, 0, s * -35)
			disc(m, "Pad", 0.15, 0.7, s * 1.85, 0.08, z - 0.2, c.Secondary)
		end
	end)
	for _, p in { { 1.0, 1.9, 0.8 }, { 1.4, 2.6, 0.7 }, { 2.1, 3.0, 0.6 }, { 2.9, 3.1, 0.5 } } do -- the fat tail rises
		ell(m, "Tail", p[3], p[3], p[3], 0, p[1], p[2], c.Primary)
	end
	ell(m, "Sap", 1.2, 1.3, 1.2, 0, 3.7, 3.1, c.Accent, "Accent").Material = Enum.Material.Neon -- the drop of amber sap
	ell(m, "SapTip", 0.55, 0.9, 0.55, 0, 4.35, 3.1, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "SapLeaf", 0.15, 0.5, 0.3, 0.55, 3.7, 3.1, Color3.fromRGB(60, 170, 60), nil, 30)
end

BUILD.DewdropCapybara = function(m, c)
	local dark = c.Primary:Lerp(Color3.new(0, 0, 0), 0.25)
	local leaf = Color3.fromRGB(96, 196, 84)
	local y = quad(m, c, true, c.Primary)
	box(m, "Belly", 2.0, 0.9, 1.6, 0, 1.35, -0.2, c.Secondary)
	box(m, "Muzzle", 1.9, 1.2, 1.0, 0, y - 0.35, -2.4, dark)
	both(function(s)
		box(m, "Nostril", 0.25, 0.15, 0.1, s * 0.45, y - 0.05, -2.92, EYE)
		box(m, "Eye", 0.55, 0.3, 0.12, s * 0.62, y + 0.4, -2.12, EYE) -- calm, half-closed eyes
		box(m, "Ear", 0.45, 0.4, 0.25, s * 0.95, y + 1.15, -0.6, dark)
	end)
	box(m, "Moss", 2.0, 0.2, 2.2, 0, 2.5, 0.5, Color3.fromRGB(112, 178, 72))
	for _, p in { { 0.6, 1.1 }, { -0.5, 0.7 }, { 0.1, 1.4 } } do -- three glowing mushrooms in the moss
		ell(m, "Stalk", 0.2, 0.5, 0.2, p[1], 2.8, p[2], Color3.fromRGB(250, 240, 214))
		ell(m, "Cap", 0.55, 0.28, 0.55, p[1], 3.1, p[2], Color3.fromRGB(170, 255, 130), "Accent").Material = Enum.Material.Neon
	end
	for i, col in { Color3.fromRGB(110, 176, 250), Color3.fromRGB(255, 214, 96) } do -- two tiny birds ride it
		local x = if i == 1 then 0.6 else -0.6
		ell(m, "Bird", 0.45, 0.4, 0.55, x, 2.75, -0.1, col)
		ell(m, "BirdHead", 0.32, 0.32, 0.32, x, 3.05, -0.3, col)
		ell(m, "Beak", 0.12, 0.1, 0.18, x, 3.02, -0.5, Color3.fromRGB(255, 150, 60))
	end
	for i = 0, 7 do -- the leaf crown and its dewdrop
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Leaf", 0.55, 0.1, 0.25, math.cos(a) * 0.65, y + 1.2, -1.0 + math.sin(a) * 0.65, leaf, nil, 0, -math.deg(a), 25)
	end
	ell(m, "Dew", 0.95, 0.95, 0.95, 0, y + 1.65, -1.0, c.Accent, "Accent").Material = Enum.Material.Neon
end

BUILD.FruitbeakToucan = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	ell(m, "Body", 3.0, 3.2, 2.8, 0, 1.9, 0, c.Primary)
	ell(m, "Bib", 2.0, 1.5, 1.2, 0, 2.6, -0.95, WHITE)
	eyes(m, 2.9, 0, 1.5, 1.6, 1.4, 0.65, 0.1, 0.26, c.Accent, false)
	ell(m, "Beak", 0.9, 1.0, 2.4, 0, 2.55, -2.2, c.Secondary, "Accent") -- the huge beak
	box(m, "BeakStripe", 0.95, 1.05, 0.25, 0, 2.55, -1.9, c.Accent)
	box(m, "BeakStripe", 0.8, 0.85, 0.2, 0, 2.5, -2.6, c.Accent)
	ell(m, "BeakTip", 0.5, 0.5, 0.5, 0, 2.35, -3.3, c.Secondary)
	both(function(s)
		ell(m, "Wing", 0.5, 1.6, 1.4, s * 1.45, 1.9, 0.2, c.Primary:Lerp(Color3.fromRGB(80, 100, 200), 0.3), nil, 0, 0, s * 15)
		ell(m, "Foot", 0.6, 0.26, 0.8, s * 0.55, 0.13, -0.3, Color3.fromRGB(92, 132, 230))
	end)
	box(m, "Tail", 1.0, 0.3, 1.2, 0, 1.0, 1.6, c.Primary, nil, -30)
	box(m, "Under", 0.8, 0.2, 0.5, 0, 0.75, 1.3, Color3.fromRGB(240, 92, 50))
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.75, 4.1, math.sin(a) * 0.75, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.BlossomSloth = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local bark = Color3.fromRGB(124, 84, 54)
	box(m, "Branch", 0.5, 0.5, 4.2, 0, 4.2, 0.2, bark) -- its own floating branch, along the pet
	for _, z in { -1.4, -0.3, 0.8, 1.8 } do
		ell(m, "Blossom", 0.6, 0.3, 0.6, 0, 4.55, z, c.Accent)
		ell(m, "Heart", 0.22, 0.15, 0.22, 0, 4.7, z, Color3.fromRGB(255, 226, 120))
		box(m, "BranchLeaf", 0.5, 0.08, 0.25, 0.4, 4.3, z + 0.4, Color3.fromRGB(80, 172, 70), nil, 0, 30, 0)
	end
	ell(m, "Body", 2.0, 1.4, 2.6, 0, 2.6, 0.4, c.Primary) -- hanging under it, back down
	both(function(s)
		for _, z in { -0.4, 1.2 } do -- four long arms up to the branch, cream claws over the bark
			ell(m, "Arm", 0.45, 1.5, 0.45, s * 0.55, 3.45, z, c.Primary, nil, 0, 0, s * 10)
			box(m, "Claw", 0.5, 0.18, 0.3, s * 0.2, 4.5, z, c.Secondary)
		end
	end)
	ell(m, "Head", 1.8, 1.6, 1.6, 0, 2.5, -1.2, c.Primary)
	ell(m, "Face", 1.4, 1.1, 0.6, 0, 2.45, -1.82, c.Secondary)
	both(function(s)
		ell(m, "Patch", 0.55, 0.35, 0.2, s * 0.35, 2.6, -2.05, Color3.fromRGB(92, 110, 74), nil, 0, 0, s * -15)
	end)
	eyes(m, 2.5, -1.2, 0.9, 0.8, 0.8, 0.35, 0.1, 0.15, nil, true)
	ell(m, "Nose", 0.22, 0.15, 0.12, 0, 2.3, -2.1, Color3.fromRGB(60, 44, 40))
	for i = 0, 7 do -- the collar of glowing petals round its neck
		local a = (i + 0.5) / 8 * math.pi * 2
		ell(m, "Petal", 0.3, 0.65, 0.15, math.cos(a) * 1.0, 2.5 + math.sin(a) * 1.0, -0.6, c.Accent, "Accent", 0, 0, math.deg(a) - 90).Material = Enum.Material.Neon
	end
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.36, 0.1, 0.14, math.cos(a) * 0.6, 3.55, -1.2 + math.sin(a) * 0.6, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.SunfurMonkey = function(m, c)
	local fruit = Color3.fromRGB(214, 236, 90)
	ell(m, "Body", 2.2, 2.3, 1.9, 0, 1.9, 0.1, c.Primary)
	ell(m, "Belly", 1.5, 1.6, 0.7, 0, 1.8, -0.65, c.Primary:Lerp(WHITE, 0.45))
	ell(m, "Head", 2.4, 2.1, 2.0, 0, 3.8, -0.1, c.Primary)
	ell(m, "Face", 1.6, 1.3, 0.6, 0, 3.7, -0.85, c.Secondary)
	eyes(m, 3.8, -0.1, 1.2, 1.05, 1.0, 0.42, 0.1, 0.24, nil, true)
	ell(m, "Nose", 0.2, 0.14, 0.12, 0, 3.55, -1.15, Color3.fromRGB(206, 232, 255))
	both(function(s)
		ell(m, "Ear", 0.25, 0.95, 0.95, s * 1.35, 3.9, -0.1, c.Primary)
		ell(m, "EarIn", 0.12, 0.6, 0.6, s * 1.42, 3.9, -0.15, Color3.fromRGB(255, 214, 150))
		ell(m, "Arm", 0.6, 1.6, 0.6, s * 1.0, 2.1, -0.55, c.Primary, nil, -40, 0, s * 20)
		ell(m, "Leg", 0.85, 1.0, 0.9, s * 0.55, 0.55, 0.1, c.Primary)
		ell(m, "Foot", 0.9, 0.35, 1.1, s * 0.55, 0.18, -0.1, c.Primary:Lerp(Color3.new(0, 0, 0), 0.15))
	end)
	ell(m, "StarFruit", 0.7, 0.7, 0.45, 0, 1.75, -1.2, fruit) -- the star-fruit it holds
	for i = 0, 4 do
		local a = RAD(90 + 72 * i)
		ell(m, "StarPoint", 0.25, 0.55, 0.4, math.cos(a) * 0.38, 1.75 + math.sin(a) * 0.38, -1.2, fruit, nil, 0, 0, 72 * i)
	end
	-- the long tail curls up behind ({ y, z }); star dots glow along it
	for i, p in { { 0.9, 1.0 }, { 0.8, 1.5 }, { 1.0, 2.0 }, { 1.5, 2.3 }, { 2.1, 2.4 }, { 2.7, 2.2 }, { 3.0, 1.8 }, { 2.8, 1.45 } } do
		ell(m, "Tail", 0.45, 0.45, 0.45, 0, p[1], p[2], c.Primary)
		if i % 2 == 0 then
			ell(m, "TailStar", 0.5, 0.18, 0.18, 0, p[1] + 0.1, p[2], c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end
	ell(m, "Star", 0.45, 0.45, 0.2, 1.1, 5.3, -0.1, c.Accent, "Accent").Material = Enum.Material.Neon -- the orbiting star
end

BUILD.LanternFirefly = function(m, c)
	ell(m, "Body", 1.7, 1.5, 1.8, 0, 2.5, 0.3, c.Primary)
	ell(m, "Head", 2.0, 1.8, 1.8, 0, 2.6, -1.1, c.Primary)
	eyes(m, 2.6, -1.1, 1.0, 0.9, 0.9, 0.42, 0.1, 0.22, nil, true)
	both(function(s)
		ell(m, "WingCase", 0.9, 0.7, 1.9, s * 0.42, 3.05, 0.45, c.Secondary)
		ell(m, "Wing", 0.1, 1.0, 1.6, s * 1.1, 3.4, 0.6, WHITE:Lerp(c.Primary, 0.15), nil, 0, 0, s * -50)
		ell(m, "Antenna", 0.15, 1.1, 0.15, s * 0.4, 3.85, -1.5, c.Secondary, nil, -25, 0, s * -15)
		ell(m, "AntennaTip", 0.3, 0.3, 0.3, s * 0.55, 4.4, -1.75, c.Primary)
		for _, z in { -0.1, 0.3, 0.7 } do
			ell(m, "Leg", 0.15, 0.7, 0.15, s * 0.55, 1.6, z, c.Secondary, nil, 0, 0, s * 20)
		end
	end)
	ell(m, "Lantern", 2.2, 2.2, 2.3, 0, 2.2, 2.0, c.Primary:Lerp(WHITE, 0.25), "Accent").Material = Enum.Material.Neon -- the lantern tail
	for _, z in { 1.6, 2.4 } do
		ell(m, "Band", 2.3, 2.3, 0.2, 0, 2.2, z, c.Secondary)
	end
	for i = 0, 11 do -- the ring of light that never stops turning
		local a = (i + 0.5) / 12 * math.pi * 2
		box(m, "Ring", 0.9, 0.18, 0.22, math.cos(a) * 2.6, 1.9 + 0.3 * math.sin(2 * a), 0.4 + math.sin(a) * 2.6, c.Accent, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.LeafsailAnt = function(m, c)
	local dark = c.Primary:Lerp(Color3.new(0, 0, 0), 0.25)
	ell(m, "Head", 2.0, 1.8, 1.8, 0, 2.2, -1.4, c.Primary)
	eyes(m, 2.2, -1.4, 1.0, 0.9, 0.9, 0.42, 0.05, 0.22, nil, true)
	ell(m, "Thorax", 1.2, 1.1, 1.3, 0, 1.6, -0.2, c.Primary)
	ell(m, "Waist", 0.6, 0.6, 0.6, 0, 1.5, 0.5, c.Primary)
	ell(m, "Rear", 2.0, 1.8, 2.2, 0, 1.7, 1.6, c.Primary)
	for _, z in { 1.2, 1.7, 2.2 } do
		ell(m, "Band", 2.05, 1.85, 0.15, 0, 1.7, z, dark)
	end
	both(function(s)
		for _, z in { -0.6, -0.15, 0.3 } do -- six legs
			ell(m, "Leg", 1.6, 0.25, 0.25, s * 1.0, 0.8, z, dark, nil, 0, 0, s * -50)
		end
		ell(m, "Antenna", 0.15, 1.0, 0.15, s * 0.45, 3.2, -1.9, dark, nil, -30, 0, s * -20)
		ell(m, "Pincer", 0.3, 0.2, 0.45, s * 0.2, 1.55, -2.3, dark, nil, 0, s * 30, 0)
	end)
	box(m, "Stem", 0.15, 1.8, 0.15, 0, 2.6, -2.4, Color3.fromRGB(110, 190, 70)) -- held up in its pincers
	ell(m, "Leaf", 0.2, 3.0, 1.8, 0, 4.4, -1.4, c.Secondary, nil, 35) -- the leaf sail
	ell(m, "Window", 0.26, 2.2, 1.2, 0, 4.4, -1.4, Color3.fromRGB(14, 12, 40), nil, 35).Material = Enum.Material.Neon -- a window to space
	for _, p in { { 4.9, -1.1 }, { 4.3, -1.6 }, { 3.9, -1.2 }, { 4.6, -1.5 }, { 5.2, -0.8 } } do
		both(function(s)
			ell(m, "WindowStar", 0.1, 0.14, 0.14, s * 0.13, p[1], p[2], WHITE, "Accent").Material = Enum.Material.Neon
		end)
	end
	ell(m, "Planet", 0.6, 0.6, 0.6, 2.4, 4.4, -1.4, Color3.fromRGB(176, 124, 64)) -- the seed-planet circling it
	disc(m, "PlanetRing", 0.08, 1.1, 2.4, 4.4, -1.4, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "Sprout", 0.3, 0.2, 0.12, 2.4, 4.8, -1.4, Color3.fromRGB(110, 190, 70))
end

BUILD.CrownQuetzal = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local rainbow = { Color3.fromRGB(255, 70, 70), Color3.fromRGB(255, 200, 40), Color3.fromRGB(80, 230, 90), Color3.fromRGB(40, 200, 255), Color3.fromRGB(150, 90, 255), Color3.fromRGB(255, 80, 220) }
	ell(m, "Body", 2.8, 2.8, 2.6, 0, 1.9, 0.1, c.Primary)
	ell(m, "Head", 2.3, 2.0, 2.0, 0, 3.6, -0.6, c.Primary)
	eyes(m, 3.6, -0.6, 1.15, 1.0, 1.0, 0.5, 0.1, 0.24, nil, true)
	ell(m, "Beak", 0.5, 0.4, 0.6, 0, 3.3, -1.7, c.Accent, "Accent")
	ell(m, "Crest", 0.3, 0.9, 1.3, 0, 4.3, 0.35, c.Secondary, nil, 30)
	both(function(s)
		ell(m, "Wing", 0.5, 1.8, 2.0, s * 1.45, 2.0, 0.4, c.Secondary, nil, 0, 0, s * 12)
		for k = 1, 6 do -- thin rainbow lines on the feather edges
			box(m, "Rainbow", 0.12, 0.28, 0.3, s * 1.62, 1.15 + k * 0.24, 1.3 - k * 0.04, rainbow[k], "Accent").Material = Enum.Material.Neon
		end
		ell(m, "Foot", 0.6, 0.26, 0.8, s * 0.55, 0.13, -0.3, c.Accent, "Accent")
		for i = 0, 13 do -- two emerald streamers that curl into spirals behind it
			local a = RAD(-90 + i * 40)
			local r = 1.1 - i * 0.06
			ell(m, "Streamer", 0.3, 0.45, 0.45, s * 0.35, 1.9 + r * math.sin(a), 2.9 + r * math.cos(a), c.Secondary)
		end
	end)
	box(m, "Crown", 1.1, 0.35, 1.1, 0, 4.75, -0.6, gold, "Accent") -- the gold crown and its two halos
	for i = 0, 4 do
		local a = RAD(90 + 72 * i)
		wedge(m, "CrownPoint", 0.25, 0.4, 0.25, math.cos(a) * 0.4, 5.1, -0.6 - math.sin(a) * 0.4, gold, "Accent")
		ell(m, "Jewel", 0.16, 0.16, 0.16, math.cos(a) * 0.4, 5.35, -0.6 - math.sin(a) * 0.4, WHITE).Material = Enum.Material.Neon
	end
	for _, ring in { { 5.6, 0.8 }, { 5.95, 0.55 } } do
		for i = 0, 7 do
			local a = (i + 0.5) / 8 * math.pi * 2
			box(m, "Halo", 0.38, 0.1, 0.14, math.cos(a) * ring[2], ring[1], -0.6 + math.sin(a) * ring[2], gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
		end
	end
end

BUILD.RunetailSquirrel = function(m, c)
	local comet = Color3.fromRGB(84, 214, 130)
	local twig = Color3.fromRGB(124, 84, 54)
	local y = quad(m, c, false, c.Primary)
	ell(m, "Belly", 1.8, 1.4, 2.2, 0, 1.4, 0.1, c.Secondary)
	eyes(m, y, -1.0, 1.25, 1.15, 1.1, 0.5, 0.15, 0.26, nil, true)
	ell(m, "Muzzle", 1.2, 0.8, 0.7, 0, y - 0.45, -1.95, c.Secondary)
	ell(m, "Nose", 0.3, 0.22, 0.2, 0, y - 0.25, -2.28, Color3.fromRGB(150, 70, 60))
	pointyEars(m, y, c.Primary, c.Primary:Lerp(Color3.new(0, 0, 0), 0.2))
	both(function(s)
		ell(m, "Twig", 0.18, 1.0, 0.18, s * 0.45, y + 1.5, -1.2, twig, nil, 0, 0, s * -20) -- leaf-twig horns
		ell(m, "TwigLeaf", 0.4, 0.12, 0.25, s * 0.7, y + 2.0, -1.2, Color3.fromRGB(110, 200, 80))
	end)
	ell(m, "Acorn", 0.9, 1.0, 0.9, 0, y - 1.15, -2.35, Color3.fromRGB(60, 140, 230)) -- the acorn world in its teeth
	ell(m, "Land", 0.5, 0.45, 0.3, 0.2, y - 1.1, -2.75, Color3.fromRGB(90, 196, 90))
	ell(m, "AcornCap", 1.0, 0.4, 1.0, 0, y - 0.7, -2.35, Color3.fromRGB(150, 100, 60))
	-- the comet tail, bigger than the body, curls up over the back ({ y, z, size })
	for _, p in { { 1.9, 1.9, 1.2 }, { 2.9, 2.4, 1.4 }, { 4.0, 2.4, 1.5 }, { 4.8, 1.8, 1.4 }, { 5.1, 1.0, 1.2 }, { 4.9, 0.3, 0.9 } } do
		ell(m, "Tail", p[3], p[3], p[3], 0, p[1], p[2], comet)
	end
	ell(m, "Comet", 1.0, 1.0, 1.0, 0, 4.7, -0.1, c.Accent, "Accent").Material = Enum.Material.Neon
	for _, p in { { 2.9, 2.4 }, { 4.0, 2.5 }, { 4.8, 1.8 } } do -- flames off its edge and runes on its flanks
		ell(m, "Flame", 0.4, 0.8, 0.4, 0, p[1] + 0.3, p[2] + 0.75, c.Accent, "Accent", -40).Material = Enum.Material.Neon
		both(function(s)
			box(m, "Rune", 0.08, 0.45, 0.2, s * 0.72, p[1], p[2], Color3.fromRGB(255, 252, 214), "Accent").Material = Enum.Material.Neon
		end)
	end
end

-- Section 15 (Starsea Lagoon), Day 18 wave 3: paste into src/client/Pets/Fallback.luau after the section 14 builders (or
-- after the last section's builders). Colours: c.Primary / c.Secondary / c.Accent are the SPEC colours (BubblePuffer aqua
-- / white / violet, TidepoolPlatypus teal blue / orange / pale gold, DeepjawCroc dark emerald / pale green / cyan,
-- LanceSwordfish cobalt / silver / pale gold, CoralFlamingo pink / blush white / gold, WishingStarfish pale gold / white /
-- cyan, HarlequinShrimp lime / orange / white, SunrayLionfish pearl / gold / coral, SirenManatee pale aqua / pink / pale
-- gold). Halos are 8 neon dashes, as in wave 1; the Supreme fins use the six card colours.

BUILD.BubblePuffer = function(m, c)
	local cy = 2.9
	local bubble = Color3.fromRGB(206, 244, 250)
	ell(m, "Body", 2.9, 2.8, 2.8, 0, cy, 0, c.Primary)
	ell(m, "Belly", 2.3, 1.5, 2.1, 0, cy - 0.75, -0.15, c.Secondary)
	eyes(m, cy, 0, 1.45, 1.4, 1.4, 0.6, 0.25, 0.3, nil, true)
	ell(m, "Mouth", 0.42, 0.42, 0.2, 0, cy - 0.5, frontZ(0, 1.45, 1.4, 1.4, 0, -0.5), Color3.fromRGB(60, 110, 130))
	for _, e in { -0.45, 0.1, 0.65 } do -- short spikes all over with violet tips; the face stays clear
		for i = 0, 11 do
			local a = (i + (if e > 0 then 0.5 else 0)) / 12 * math.pi * 2
			local d = Vector3.new(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))
			if d.Z > -0.5 or math.abs(d.X) > 0.75 then
				local p = Vector3.new(0, cy, 0) + d * 1.6
				ell(m, "Spike", 0.3, 0.3, 0.3, p.X, p.Y, p.Z, c.Accent, "Accent")
			end
		end
	end
	both(function(s)
		ell(m, "Fin", 0.25, 0.8, 0.6, s * 1.55, cy - 0.1, 0.1, c.Primary:Lerp(WHITE, 0.4), nil, 0, 0, s * -25)
	end)
	ell(m, "Tail", 0.25, 1.2, 0.9, 0, cy, 1.85, c.Primary:Lerp(WHITE, 0.4))
	ell(m, "TailTip", 0.27, 1.1, 0.3, 0, cy, 2.25, c.Accent, "Accent")
	-- the bubble it rides in: a hoop facing the front and a side hoop open where the face looks out, a white shine
	for i = 0, 15 do
		local a = (i + 0.5) / 16 * math.pi * 2
		local shine = a > math.rad(105) and a < math.rad(160)
		local dash = box(m, "Bubble", 0.2, 1.0, 0.2, math.cos(a) * 2.6, cy + math.sin(a) * 2.6, 0.3, if shine then WHITE else bubble, if shine then "Accent" else nil, 0, 0, math.deg(a))
		if shine then
			dash.Material = Enum.Material.Neon
		end
		if math.cos(a) > -0.45 then
			box(m, "Bubble", 0.2, 1.0, 0.2, 0, cy + math.sin(a) * 2.6, math.cos(a) * 2.6, bubble, nil, -math.deg(a), 0, 0)
		end
	end
end

BUILD.TidepoolPlatypus = function(m, c)
	local hy = quad(m, c, false, c.Primary)
	local coral = Color3.fromRGB(255, 116, 104)
	local pearl = Color3.fromRGB(255, 248, 238)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.2, 0.26, nil, true)
	box(m, "Bill", 1.5, 0.35, 1.2, 0, hy - 0.35, -2.45, c.Secondary)
	both(function(s)
		box(m, "Nostril", 0.16, 0.06, 0.16, s * 0.25, hy - 0.15, -2.75, Color3.fromRGB(120, 66, 30))
		for _, z in { -0.6, 1.15 } do -- orange webbed feet
			box(m, "Foot", 0.95, 0.2, 1.15, s * 0.75, 0.1, z - 0.3, c.Secondary)
		end
		for i = 0, 3 do -- the glowing tide lines, a zigzag on each flank
			box(m, "Tide", 0.1, 0.16, 0.55, s * 1.22, 1.7 + (i % 2) * 0.22, -0.45 + i * 0.45, c.Accent, "Accent", if i % 2 == 0 then 28 else -28, 0, 0).Material = Enum.Material.Neon
		end
	end)
	box(m, "Tail", 1.5, 0.35, 1.8, 0, 1.15, 2.6, c.Primary) -- the flat paddle tail and the pearl it holds
	ell(m, "Pearl", 0.6, 0.6, 0.6, 0, 1.6, 2.95, pearl, "Accent").Material = Enum.Material.Neon
	box(m, "Crown", 1.2, 0.22, 0.5, 0, hy + 1.1, -1.0, coral) -- the coral crown round a pearl
	for _, x in { -0.45, 0, 0.45 } do
		box(m, "Coral", 0.24, if x == 0 then 0.8 else 0.6, 0.24, x, hy + 1.5, -1.0, coral, "Accent")
	end
	ell(m, "CrownPearl", 0.35, 0.35, 0.35, 0, hy + 1.15, -1.3, pearl, "Accent").Material = Enum.Material.Neon
end

BUILD.DeepjawCroc = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	ell(m, "Body", 2.6, 1.6, 3.6, 0, 1.25, 0.3, c.Primary)
	ell(m, "Belly", 2.1, 0.7, 3.0, 0, 0.75, 0.3, c.Secondary)
	ell(m, "Head", 2.2, 1.6, 1.8, 0, 1.5, -1.9, c.Primary)
	eyes(m, 1.75, -1.9, 1.1, 0.8, 0.9, 0.5, 0.15, 0.24, nil, true)
	box(m, "Snout", 1.35, 0.5, 2.0, 0, 1.2, -3.3, c.Primary)
	box(m, "Jaw", 1.15, 0.3, 1.8, 0, 0.82, -3.2, c.Secondary)
	both(function(s)
		ell(m, "Brow", 0.7, 0.45, 0.7, s * 0.5, 2.3, -1.8, c.Primary)
		box(m, "Nostril", 0.15, 0.1, 0.15, s * 0.25, 1.48, -4.15, Color3.fromRGB(8, 48, 36))
		for i = 0, 3 do -- white teeth along the jaw
			wedge(m, "Tooth", 0.14, 0.2, 0.18, s * 0.62, 0.98, -2.6 - i * 0.42, WHITE, nil, 180, 0, 0)
		end
		for _, z in { -0.9, 1.5 } do -- four splayed stumpy legs
			ell(m, "Leg", 0.75, 0.9, 0.75, s * 1.25, 0.45, z, c.Primary, nil, 0, 0, s * 20)
		end
		for i = 0, 4 do -- two rows of glowing cyan dots down the back
			ell(m, "Dot", 0.25, 0.18, 0.25, s * 0.45, 2.02, -0.9 + i * 0.55, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	-- the ridged tail curls to one side ({ x, y, z, size })
	for i, p in { { 0, 1.0, 2.2, 1.1 }, { 0.3, 0.85, 3.0, 0.9 }, { 0.8, 0.7, 3.65, 0.75 }, { 1.45, 0.6, 4.05, 0.6 } } do
		ell(m, "Tail", p[4], p[4] * 0.8, p[4] * 1.1, p[1], p[2], p[3], c.Primary)
		ell(m, "TailDot", 0.2, 0.15, 0.2, p[1], p[2] + p[4] * 0.42, p[3], c.Accent, "Accent").Material = Enum.Material.Neon
	end
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.7, 3.2, -1.9 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.LanceSwordfish = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	ell(m, "Body", 2.3, 2.3, 3.6, 0, 2.4, 0.3, c.Primary)
	ell(m, "Belly", 1.9, 1.0, 3.0, 0, 1.75, 0.2, c.Secondary)
	eyes(m, 2.55, 0.3, 1.15, 1.15, 1.8, 0.48, 0.15, 0.26, nil, true)
	box(m, "Bill", 0.28, 0.28, 3.0, 0, 2.45, -2.9, Color3.fromRGB(48, 64, 140))
	box(m, "Sail", 0.15, 2.0, 2.2, 0, 4.4, 0.4, c.Accent, "Accent").Material = Enum.Material.Neon
	for i = 0, 3 do -- the dark rays across the glowing sail
		box(m, "Ray", 0.2, 2.0, 0.12, 0, 4.4, -0.5 + i * 0.6, c.Primary:Lerp(Color3.new(0, 0, 0), 0.3))
	end
	both(function(s)
		ell(m, "Fin", 0.2, 0.6, 1.6, s * 1.45, 1.8, 0.5, c.Accent, "Accent", -30, 0, s * -40).Material = Enum.Material.Neon
		ell(m, "Tail", 0.25, 1.6, 0.7, 0, 2.4 + s * 0.9, 2.45, c.Primary, nil, s * -35, 0, 0)
	end)
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.7, 4.0, -0.9 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.CoralFlamingo = function(m, c)
	local coral = Color3.fromRGB(255, 116, 104)
	local leg = c.Primary:Lerp(WHITE, 0.1)
	ell(m, "Body", 2.4, 2.0, 2.8, 0, 3.6, 0.3, c.Primary)
	both(function(s)
		box(m, "Leg", 0.32, 2.7, 0.32, s * 0.45, 1.35, 0.3, leg)
		ell(m, "Knee", 0.5, 0.5, 0.5, s * 0.45, 1.4, 0.3, leg)
		box(m, "Foot", 0.8, 0.15, 0.9, s * 0.45, 0.08, 0.1, leg)
		ell(m, "Wing", 0.5, 1.4, 2.2, s * 1.2, 3.75, 0.45, c.Primary:Lerp(c.Accent, 0.1))
		for i, p in { { 3.9, -0.2 }, { 4.15, 0.4 }, { 3.6, 0.8 }, { 3.85, 1.25 } } do -- star dots on the wings
			ell(m, "WingStar", 0.12, if i == 2 then 0.35 else 0.22, if i == 2 then 0.35 else 0.22, s * 1.47, p[1], p[2], c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end)
	-- the S neck ({ y, z }) up to the head
	for _, p in { { 4.3, -0.8 }, { 4.9, -1.15 }, { 5.5, -0.95 }, { 6.05, -0.6 }, { 6.5, -0.75 } } do
		ell(m, "Neck", 0.75, 0.75, 0.75, 0, p[1], p[2], c.Primary)
	end
	ell(m, "Head", 1.5, 1.35, 1.4, 0, 7.0, -0.9, c.Primary)
	eyes(m, 7.05, -0.9, 0.75, 0.68, 0.7, 0.36, 0.1, 0.2, nil, true)
	ell(m, "Beak", 0.45, 0.45, 0.9, 0, 6.8, -1.85, c.Secondary, nil, 25, 0, 0)
	ell(m, "BeakTip", 0.36, 0.5, 0.36, 0, 6.45, -2.2, Color3.fromRGB(40, 30, 44))
	for _, x in { -0.35, 0, 0.35 } do -- the coral crest and the coral tail
		box(m, "Crest", 0.2, 0.7, 0.2, x, 7.95, -0.85, coral, "Accent", 0, 0, x * -40)
		box(m, "CoralTail", 0.22, 1.1, 0.22, x, 4.3, 1.9, coral, "Accent", -35, 0, x * -40)
	end
	ell(m, "Star", 0.55, 0.55, 0.3, 1.6, 5.4, 0.6, c.Accent, "Accent").Material = Enum.Material.Neon -- the orbiting star
	for i = 0, 4 do
		local a = math.rad(90 + 72 * i)
		ell(m, "StarPoint", 0.22, 0.5, 0.18, 1.6 + math.cos(a) * 0.35, 5.4 + math.sin(a) * 0.35, 0.6, c.Accent, "Accent", 0, 0, 72 * i).Material = Enum.Material.Neon
	end
end

BUILD.WishingStarfish = function(m, c)
	local cy = 2.3
	local water = Color3.fromRGB(96, 226, 246)
	ell(m, "Body", 2.6, 2.6, 1.7, 0, cy, 0, c.Primary)
	for i = 0, 4 do -- five chubby arms, white tips and cyan dots
		local th = math.rad(72 * i)
		local d = Vector3.new(math.sin(th), math.cos(th), 0)
		local p = Vector3.new(0, cy, 0) + d * 1.4
		ell(m, "Arm", 1.4, 2.4, 1.1, p.X, p.Y, p.Z, c.Primary, nil, 0, 0, -72 * i)
		local tip = Vector3.new(0, cy, 0) + d * 2.35
		ell(m, "ArmTip", 0.95, 0.95, 0.9, tip.X, tip.Y, tip.Z, c.Secondary)
		for _, k in { 1.15, 1.75 } do
			local q = Vector3.new(0, cy, 0) + d * k
			ell(m, "Dot", 0.3, 0.3, 0.2, q.X, q.Y, -0.5, c.Accent, "Accent").Material = Enum.Material.Neon
		end
	end
	eyes(m, cy + 0.3, 0, 1.3, 1.3, 0.85, 0.5, 0.0, 0.28, nil, true)
	box(m, "Smile", 0.95, 0.35, 0.12, 0, cy - 0.4, frontZ(0, 1.3, 1.3, 0.85, 0, -0.4), Color3.fromRGB(150, 70, 60))
	box(m, "Tongue", 0.55, 0.15, 0.1, 0, cy - 0.5, frontZ(0, 1.3, 1.3, 0.85, 0, -0.5) - 0.04, Color3.fromRGB(255, 130, 140))
	-- the ribbon of water round its feet that never stops turning, a foam drop over every other dash
	for i = 0, 17 do
		local a = (i + 0.5) / 18 * math.pi * 2
		local y = 0.6 + 0.15 * math.sin(2 * a)
		box(m, "Ring", 1.0, 0.3, 0.25, math.cos(a) * 2.9, y, math.sin(a) * 2.9, water, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
		if i % 2 == 0 then
			ell(m, "Drop", 0.35, 0.35, 0.35, math.cos(a) * 2.9, y + 0.3, math.sin(a) * 2.9, Color3.fromRGB(220, 255, 248))
		end
	end
end

BUILD.HarlequinShrimp = function(m, c)
	local space = Color3.fromRGB(14, 12, 40)
	local band = c.Primary:Lerp(Color3.new(0, 0, 0), 0.2)
	ell(m, "Body", 2.3, 1.5, 3.8, 0, 1.5, 0.4, c.Primary)
	for i = 0, 3 do
		ell(m, "Band", 2.35, 1.55, 0.2, 0, 1.5, -0.8 + i * 0.75, band)
	end
	ell(m, "Head", 2.0, 1.5, 1.6, 0, 1.6, -1.7, c.Primary)
	box(m, "Smile", 0.6, 0.1, 0.1, 0, 1.3, frontZ(-1.7, 1.0, 0.75, 0.8, 0, -0.3), EYE)
	both(function(s)
		ell(m, "Stalk", 0.25, 0.9, 0.25, s * 0.45, 2.55, -1.9, c.Primary)
		ell(m, "EyeBall", 0.8, 0.8, 0.65, s * 0.5, 3.1, -1.95, c.Primary)
		ell(m, "Eye", 0.6, 0.65, 0.3, s * 0.5, 3.1, -2.2, EYE)
		ell(m, "Shine", 0.22, 0.22, 0.12, s * 0.5 + 0.12, 3.25, -2.33, WHITE)
		ell(m, "Arm", 0.4, 0.9, 0.4, s * 0.65, 1.2, -2.4, c.Secondary, nil, -40, 0, 0)
		ell(m, "Club", 0.9, 0.9, 0.9, s * 0.7, 1.7, -2.8, c.Secondary)
		ell(m, "ClubShine", 0.25, 0.25, 0.15, s * 0.7, 1.8, -3.22, c.Accent, "Accent").Material = Enum.Material.Neon
		for i = 0, 2 do -- three orange legs a side
			ell(m, "Leg", 1.4, 0.28, 0.28, s * 1.5, 0.7, -0.6 + i * 0.8, c.Secondary, nil, 0, 0, s * -50)
		end
	end)
	for i = -2, 2 do -- the fanned tail, orange tipped
		local a = math.rad(i * 25)
		ell(m, "Tail", 0.6, 0.25, 1.1, math.sin(a) * 0.8, 1.3, 2.6 + math.cos(a) * 0.4, c.Primary, nil, 0, i * 25, 0)
		ell(m, "TailTip", 0.4, 0.27, 0.35, math.sin(a) * 1.25, 1.3, 2.6 + math.cos(a) * 0.85, c.Secondary)
	end
	-- the window to space on its back, and the two pearl planets over it
	ell(m, "Space", 1.4, 0.2, 2.0, 0, 2.2, 0.5, space)
	for _, p in { { -0.35, 0.0 }, { 0.3, 0.45 }, { -0.1, 0.95 }, { 0.35, -0.2 } } do
		ell(m, "SkyStar", 0.15, 0.1, 0.15, p[1], 2.3, p[2], c.Accent, "Accent").Material = Enum.Material.Neon
	end
	ell(m, "Planet", 0.85, 0.85, 0.85, 1.8, 4.0, 0.4, Color3.fromRGB(250, 246, 238))
	ell(m, "PlanetRing", 1.5, 0.1, 1.5, 1.8, 4.0, 0.4, WHITE, "Accent", 20, 0, 15).Material = Enum.Material.Neon
	ell(m, "Planet", 0.6, 0.6, 0.6, -1.8, 4.0, 0.4, Color3.fromRGB(255, 214, 226))
end

BUILD.SunrayLionfish = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local rainbow = { Color3.fromRGB(255, 70, 70), Color3.fromRGB(255, 200, 40), Color3.fromRGB(80, 230, 90), Color3.fromRGB(40, 200, 255), Color3.fromRGB(150, 90, 255), Color3.fromRGB(255, 80, 220) }
	ell(m, "Body", 2.4, 2.8, 3.2, 0, 3.0, 0.3, c.Primary)
	for _, z in { -0.6, 0.2, 1.0 } do -- gold stripes round it
		ell(m, "Stripe", 2.45, 2.85, 0.3, 0, 3.0, z, c.Secondary)
	end
	eyes(m, 3.2, 0.3, 1.2, 1.4, 1.6, 0.5, 0.1, 0.28, nil, true)
	box(m, "Smile", 0.6, 0.1, 0.1, 0, 2.6, frontZ(0.3, 1.2, 1.4, 1.6, 0, -0.4), Color3.fromRGB(170, 90, 70))
	for i = 0, 6 do -- the fan of long spines on its back, coral tipped
		local a = math.rad(6 + 9 * i)
		local z = -0.3 + i * 0.3
		local len = 2.3 - 0.12 * i
		box(m, "Spine", 0.14, len, 0.14, 0, 4.3 + math.cos(a) * len / 2, z + math.sin(a) * len / 2, c.Primary, nil, math.deg(a), 0, 0)
		ell(m, "SpineTip", 0.3, 0.3, 0.3, 0, 4.3 + math.cos(a) * len, z + math.sin(a) * len, c.Accent, "Accent")
	end
	both(function(s)
		for i = 0, 5 do -- the fans at its sides: rays in the six card colours, coral tipped
			local a = math.rad(8 + 21 * i)
			local len = 2.4 - 0.15 * i
			local dir = Vector3.new(s * math.cos(a) * 0.9, -0.36, math.sin(a) * 0.9).Unit
			local p = Vector3.new(s * 1.1, 2.6, -0.2) + dir * len / 2
			local ray = box(m, "Ray", 0.14, 0.14, len, p.X, p.Y, p.Z, rainbow[i + 1], "Accent")
			ray.CFrame = CFrame.lookAt(p, p + dir)
			ray.Material = Enum.Material.Neon
			local q = Vector3.new(s * 1.1, 2.6, -0.2) + dir * len
			ell(m, "RayTip", 0.3, 0.3, 0.3, q.X, q.Y, q.Z, c.Accent, "Accent")
		end
	end)
	ell(m, "Tail", 0.2, 2.0, 1.4, 0, 3.0, 2.4, c.Primary)
	ell(m, "TailRim", 0.22, 2.1, 0.3, 0, 3.0, 3.0, rainbow[4], "Accent").Material = Enum.Material.Neon
	disc(m, "Crown", 0.5, 1.3, 0, 4.65, -0.3, gold) -- the gold crown and two halos
	for i = 0, 4 do
		local a = math.rad(90 + 72 * i)
		wedge(m, "CrownPoint", 0.25, 0.5, 0.25, math.cos(a) * 0.5, 5.1, -0.3 + math.sin(a) * 0.5, gold)
	end
	for _, h in { { 5.55, 0.95 }, { 6.05, 0.62 } } do
		for i = 0, 7 do
			local a = (i + 0.5) / 8 * math.pi * 2
			box(m, "Halo", 0.42 * h[2] / 0.75, 0.12, 0.16, math.cos(a) * h[2], h[1], -0.3 + math.sin(a) * h[2], gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
		end
	end
end

BUILD.SirenManatee = function(m, c)
	local gold = Color3.fromRGB(255, 214, 110)
	local pearl = Color3.fromRGB(255, 250, 240)
	ell(m, "Body", 3.0, 3.2, 2.8, 0, 2.4, 0.3, c.Primary)
	ell(m, "Belly", 2.2, 2.4, 1.2, 0, 2.3, -0.7, c.Primary:Lerp(WHITE, 0.45))
	ell(m, "Head", 2.6, 2.2, 2.2, 0, 4.7, 0, c.Primary)
	eyes(m, 4.95, 0, 1.3, 1.1, 1.1, 0.55, 0.1, 0.26, nil, true)
	ell(m, "Muzzle", 1.7, 1.0, 0.8, 0, 4.2, -1.0, c.Primary:Lerp(WHITE, 0.45))
	both(function(s)
		box(m, "Nostril", 0.14, 0.14, 0.1, s * 0.3, 4.45, -1.4, Color3.fromRGB(90, 130, 150))
		ell(m, "Flipper", 0.6, 1.3, 0.7, s * 1.5, 2.6, -0.6, c.Primary, nil, -30, 0, s * 25)
		for i = 0, 2 do -- the long pink veil off the paddle tail
			ell(m, "Veil", 0.3, 0.4, 1.6, s * (0.35 + i * 0.3), 1.6 + i * 0.35, 3.6 + i * 0.2, c.Secondary, nil, -20 - i * 15, s * 20, 0)
		end
	end)
	box(m, "Crown", 2.0, 0.2, 1.6, 0, 5.85, 0, gold) -- the shell crown with pearls
	for _, x in { -0.6, 0, 0.6 } do
		ell(m, "Shell", if x == 0 then 0.9 else 0.65, if x == 0 then 0.8 else 0.6, 0.25, x, 6.25, -0.55, c.Secondary)
		ell(m, "CrownPearl", 0.22, 0.22, 0.22, x, 6.05, -0.72, pearl, "Accent").Material = Enum.Material.Neon
	end
	for i = 0, 11 do -- the pearl necklace and its glowing pendant
		local a = (i + 0.5) / 12 * math.pi * 2
		ell(m, "Necklace", 0.3, 0.3, 0.3, math.cos(a) * 1.35, 3.75, 0.2 + math.sin(a) * 1.2, pearl)
	end
	ell(m, "Pendant", 0.45, 0.45, 0.3, 0, 3.45, -1.15, c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "Tail", 1.6, 1.3, 1.8, 0, 1.2, 1.9, c.Primary) -- the tail curls back into a round paddle
	ell(m, "Paddle", 2.0, 0.3, 1.8, 0, 1.6, 3.1, c.Primary, nil, -30, 0, 0)
	-- the set piece: an open gold-rimmed clam in its lap holding the great glowing pearl
	ell(m, "Clam", 2.2, 0.5, 1.8, 0, 1.55, -1.75, Color3.fromRGB(250, 236, 226))
	disc(m, "ClamRim", 0.12, 2.3, 0, 1.75, -1.75, gold)
	ell(m, "ClamLid", 2.1, 1.6, 0.35, 0, 2.35, -1.05, Color3.fromRGB(236, 196, 200), nil, -15, 0, 0)
	ell(m, "GreatPearl", 0.9, 0.9, 0.9, 0, 2.05, -1.85, pearl, "Accent").Material = Enum.Material.Neon
end

-- Section 16 (First Light), Day 18 wave 3: paste into src/client/Pets/Fallback.luau after the section 15 builders.
-- Colours: c.Primary / c.Secondary / c.Accent are the SPEC colours (DaybreakSunfish silver blue / white / periwinkle,
-- EarthdiverBeaver brown / cream / leaf green, LoomSpider indigo / violet / gold, NectarHummingbird emerald / white /
-- violet, DawnFalcon coral / white / sun gold, StarhopKangaroo mint / cream / gold, SunbaskIguana lime / orange / pale
-- sun, RadiantLlama pearl / gold / pink, SunScarab gold / dark violet / pale sun). Halos and the kangaroo's endless ring
-- are 8 neon dashes, as in wave 1; the Supreme llama's rainbow lines are six neon stripes over its wool.

BUILD.DaybreakSunfish = function(m, c)
	local dawn = Color3.fromRGB(255, 236, 186)
	local fin = c.Primary:Lerp(c.Accent, 0.3)
	-- the coin: a fat disc standing on edge (radii 0.8 x 1.65 x 1.65 round y 2.4), its face on the front edge
	ell(m, "Body", 1.6, 3.3, 3.3, 0, 2.4, 0, c.Primary)
	ell(m, "Belly", 1.4, 1.2, 2.6, 0, 1.25, 0, c.Secondary)
	eyes(m, 2.4, 0, 0.8, 1.65, 1.65, 0.36, 0.2, 0.24, nil, true)
	both(function(s) -- heavy sleepy lids over the top of each eye
		box(m, "Lid", 0.55, 0.22, 0.2, s * 0.36, 2.82, frontZ(0, 0.8, 1.65, 1.65, 0.36, 0.42) - 0.1, c.Primary:Lerp(c.Accent, 0.2))
		ell(m, "Fin", 0.2, 0.5, 0.9, s * 0.85, 2.1, -0.2, c.Accent, "Accent", 0, s * 20, 0)
	end)
	ell(m, "Mouth", 0.5, 0.12, 0.12, 0, 2.1, frontZ(0, 0.8, 1.65, 1.65, 0, -0.3) + 0.02, Color3.fromRGB(70, 84, 140))
	-- one tall fin up and one down at the back, periwinkle tips, and the scalloped rudder between them
	ell(m, "Dorsal", 0.25, 1.5, 0.9, 0, 4.3, 0.9, fin, nil, -20)
	ell(m, "DorsalTip", 0.27, 0.6, 0.6, 0, 4.95, 1.15, c.Accent, "Accent", -20)
	ell(m, "Anal", 0.25, 1.2, 0.9, 0, 0.6, 0.9, fin, nil, 20)
	ell(m, "AnalTip", 0.27, 0.5, 0.6, 0, 0.15, 1.1, c.Accent, "Accent", 20)
	ell(m, "Rudder", 0.3, 1.8, 0.6, 0, 2.4, 1.65, fin)
	-- the rim of morning light on the top and bottom of the front edge, with short rays
	for _, e in { 25, 45, 65, -25, -45, -65 } do
		local a = RAD(e)
		ell(m, "Rim", 0.5, 0.3, 0.3, 0, 2.4 + 1.66 * math.sin(a), -1.66 * math.cos(a), dawn, "Accent").Material = Enum.Material.Neon
		ell(m, "Ray", 0.18, 0.55, 0.18, 0, 2.4 + 1.95 * math.sin(a), -1.95 * math.cos(a), dawn, "Accent", e - 90).Material = Enum.Material.Neon
	end
end

BUILD.EarthdiverBeaver = function(m, c)
	local dark = c.Primary:Lerp(EYE, 0.35)
	local twig = Color3.fromRGB(130, 88, 52)
	local hy = quad(m, c, false, dark)
	ell(m, "Belly", 1.9, 1.5, 1.0, 0, 1.5, -1.1, c.Secondary)
	eyes(m, hy, -1.0, 1.25, 1.15, 1.1, 0.5, 0.15, 0.26, nil, true)
	snout(m, hy, c.Secondary, Color3.fromRGB(60, 38, 34))
	both(function(s)
		box(m, "Tooth", 0.22, 0.42, 0.12, s * 0.12, hy - 0.85, -2.3, Color3.fromRGB(255, 250, 236))
		ell(m, "Ear", 0.55, 0.55, 0.35, s * 0.95, hy + 1.0, -0.9, c.Primary)
	end)
	for i = 0, 4 do -- the crown of sprouts on a twig circlet
		local a = i / 5 * math.pi * 2
		local x, z = math.cos(a) * 0.6, -1.0 + math.sin(a) * 0.6
		ell(m, "Twig", 0.35, 0.2, 0.35, x, hy + 1.08, z, twig)
		ell(m, "Sprout", 0.14, 0.5, 0.14, x, hy + 1.35, z, c.Accent)
		ell(m, "Leaf", 0.45, 0.14, 0.25, x, hy + 1.6, z, c.Accent, "Accent", 0, -math.deg(a), 0)
	end
	-- the flat scaly paddle tail carrying a clump of earth with a glowing seedling
	box(m, "Tail", 1.3, 0.3, 1.8, 0, 0.7, 2.5, Color3.fromRGB(96, 78, 74), nil, -10)
	ell(m, "Soil", 0.9, 0.5, 0.9, 0, 1.05, 2.6, Color3.fromRGB(112, 76, 50))
	ell(m, "Seedling", 0.12, 0.7, 0.12, 0, 1.55, 2.6, c.Accent, "Accent").Material = Enum.Material.Neon
	both(function(s)
		ell(m, "SeedLeaf", 0.4, 0.12, 0.22, s * 0.2, 1.9, 2.6, c.Accent, "Accent", 0, 0, s * -25).Material = Enum.Material.Neon
	end)
end

BUILD.LoomSpider = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	-- the round striped abdomen (radii 1.4 x 1.3 x 1.4 round y 2.2, z 0.9) with violet bands
	ell(m, "Body", 2.8, 2.6, 2.8, 0, 2.2, 0.9, c.Primary)
	for _, d in { -0.55, 0.15, 0.85 } do
		local k = math.sqrt(1 - (d / 1.4) ^ 2)
		ell(m, "Band", 2.85 * k, 2.65 * k, 0.3, 0, 2.2, 0.9 + d, c.Secondary)
	end
	ell(m, "Head", 2.2, 1.8, 1.8, 0, 1.7, -1.1, c.Primary)
	eyes(m, 1.7, -1.1, 1.1, 0.9, 0.9, 0.42, 0.1, 0.26, c.Secondary, true)
	both(function(s)
		ell(m, "SmallEye", 0.25, 0.25, 0.15, s * 0.25, 2.3, frontZ(-1.1, 1.1, 0.9, 0.9, 0.25, 0.6), EYE)
		for _, z in { -1.3, -0.5, 0.3, 1.1 } do -- eight thick jointed legs with violet feet
			ell(m, "Leg", 0.35, 1.4, 0.35, s * 1.45, 2.05, z, c.Primary, nil, 0, 0, s * -55)
			ell(m, "Leg", 0.35, 2.3, 0.35, s * 2.15, 1.2, z, c.Primary, nil, 0, 0, s * 15)
			ell(m, "Foot", 0.4, 0.3, 0.4, s * 2.4, 0.15, z, c.Secondary)
		end
	end)
	-- the round web of gold thread held in front, under its face
	for i = 0, 11 do
		local a = i / 12 * math.pi * 2
		box(m, "Web", 0.1, 0.42, 0.1, math.cos(a) * 0.75, 0.85 + math.sin(a) * 0.75, -2.15, c.Accent, "Accent", 0, 0, math.deg(a)).Material = Enum.Material.Neon
	end
	for _, r in { 0, 45, 90, 135 } do
		box(m, "Web", 0.07, 1.5, 0.07, 0, 0.85, -2.15, c.Accent, "Accent", 0, 0, r).Material = Enum.Material.Neon
	end
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.42, 0.12, 0.16, math.cos(a) * 0.75, 3.25, -1.1 + math.sin(a) * 0.75, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.NectarHummingbird = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local light = Color3.fromRGB(214, 255, 242)
	ell(m, "Body", 2.6, 2.8, 2.4, 0, 2.6, 0.2, c.Primary, nil, -15)
	ell(m, "Belly", 2.0, 1.8, 1.2, 0, 2.1, -0.7, c.Secondary)
	ell(m, "Head", 2.3, 2.1, 2.1, 0, 4.1, -0.3, c.Primary)
	ell(m, "Throat", 1.6, 0.8, 0.9, 0, 3.3, -1.0, c.Accent)
	eyes(m, 4.1, -0.3, 1.15, 1.05, 1.05, 0.45, 0.15, 0.25, nil, true)
	ell(m, "Beak", 0.18, 0.18, 2.0, 0, 3.95, -2.2, Color3.fromRGB(44, 40, 56))
	ell(m, "Tail", 0.9, 0.25, 1.2, 0, 1.3, 1.3, c.Primary:Lerp(EYE, 0.2), nil, 40)
	both(function(s)
		ell(m, "TailTip", 0.3, 0.2, 0.4, s * 0.3, 0.95, 1.75, c.Secondary)
		box(m, "Foot", 0.25, 0.2, 0.35, s * 0.35, 1.25, -0.1, Color3.fromRGB(70, 60, 74))
		ell(m, "Wing", 0.2, 2.4, 1.2, s * 1.5, 4.2, 0.6, light, "Accent", -20, 0, s * -30).Material = Enum.Material.Neon -- wings of light
	end)
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Halo", 0.38, 0.12, 0.15, math.cos(a) * 0.7, 5.55, -0.3 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.DawnFalcon = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local slate = Color3.fromRGB(86, 90, 116)
	ell(m, "Body", 2.6, 2.6, 2.4, 0, 2.2, 0.2, c.Primary)
	ell(m, "Breast", 1.9, 1.9, 1.0, 0, 2.0, -0.75, c.Secondary)
	ell(m, "Head", 2.4, 2.1, 2.1, 0, 4.0, -0.2, c.Primary)
	ell(m, "Cheek", 2.0, 1.0, 1.0, 0, 3.55, -0.85, c.Secondary)
	eyes(m, 4.0, -0.2, 1.2, 1.05, 1.05, 0.48, 0.1, 0.25, nil, false)
	ell(m, "Beak", 0.55, 0.5, 0.6, 0, 3.75, -1.35, slate)
	ell(m, "BeakTip", 0.3, 0.4, 0.3, 0, 3.5, -1.55, slate)
	ell(m, "Cere", 0.5, 0.2, 0.3, 0, 4.0, -1.25, Color3.fromRGB(255, 214, 90))
	both(function(s)
		box(m, "Stripe", 0.25, 0.7, 0.2, s * 0.48, 3.45, frontZ(-0.2, 1.2, 1.05, 1.05, 0.48, -0.55), Color3.fromRGB(70, 48, 62))
		ell(m, "Leg", 0.6, 0.9, 0.6, s * 0.5, 0.75, 0.1, c.Secondary)
		box(m, "Foot", 0.6, 0.25, 0.8, s * 0.5, 0.12, -0.1, gold)
	end)
	featherWings(m, 3.4, 0.5, c.Primary, c.Primary:Lerp(EYE, 0.12), 2.2)
	ell(m, "Tail", 1.0, 0.3, 1.4, 0, 1.5, 1.5, c.Primary, nil, -30)
	-- the sun disc on its head (a cylinder turned to face the front) and the star circling it
	box(m, "SunStem", 0.2, 0.4, 0.2, 0, 5.15, -0.2, gold)
	add(m, "Sun", "Cyl", Vector3.new(0.25, 1.5, 1.5), cfAt(0, 5.75, -0.2, 0, 90, 0), gold, "Accent")
	add(m, "SunCore", "Cyl", Vector3.new(0.32, 1.0, 1.0), cfAt(0, 5.75, -0.2, 0, 90, 0), c.Accent, "Accent").Material = Enum.Material.Neon
	ell(m, "OrbitStar", 0.4, 0.4, 0.4, 1.2, 5.95, -0.2, WHITE, "Accent").Material = Enum.Material.Neon
end

BUILD.StarhopKangaroo = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local star = Color3.fromRGB(255, 236, 150)
	ell(m, "Body", 2.5, 3.0, 2.3, 0, 2.1, 0.2, c.Primary)
	ell(m, "Belly", 1.8, 2.2, 1.0, 0, 1.9, -0.75, c.Secondary)
	ell(m, "Pouch", 1.5, 1.0, 0.8, 0, 1.4, -1.0, c.Secondary:Lerp(EYE, 0.1))
	-- the joey looking out of the pouch, holding a star
	ell(m, "Joey", 0.8, 0.7, 0.7, 0, 2.0, -1.2, c.Primary)
	ell(m, "JoeyStar", 0.35, 0.35, 0.15, 0.45, 1.85, -1.6, star, "Accent").Material = Enum.Material.Neon
	ell(m, "Head", 2.2, 2.0, 2.0, 0, 4.1, -0.2, c.Primary)
	eyes(m, 4.1, -0.2, 1.1, 1.0, 1.0, 0.45, 0.15, 0.25, nil, true)
	ell(m, "Muzzle", 1.0, 0.6, 0.6, 0, 3.7, -1.1, c.Secondary)
	ell(m, "Nose", 0.35, 0.22, 0.2, 0, 3.85, -1.38, Color3.fromRGB(60, 96, 88))
	longEars(m, 4.1, c.Primary, Color3.fromRGB(255, 186, 200), 1.3, 0)
	-- a point just outside the body ellipsoid (radii 1.25 x 1.5 x 1.15 round y 2.1, z 0.2) on the +x flank
	local function flank(y: number, z: number): number
		return 1.25 * math.sqrt(math.max(0, 1 - ((y - 2.1) / 1.5) ^ 2 - ((z - 0.2) / 1.15) ^ 2)) + 0.02
	end
	both(function(s)
		ell(m, "JoeyEye", 0.15, 0.18, 0.1, s * 0.17, 2.05, -1.55, EYE)
		ell(m, "EarTip", 0.5, 0.45, 0.3, s * 0.6, 5.9, -0.6, c.Accent, "Accent")
		ell(m, "Arm", 0.5, 1.0, 0.5, s * 0.9, 2.9, -0.9, c.Primary, nil, 40, 0, 0)
		ell(m, "Thigh", 1.0, 1.4, 1.6, s * 0.95, 1.2, 0.4, c.Primary)
		box(m, "Foot", 0.7, 0.35, 2.0, s * 0.95, 0.18, -0.2, c.Primary:Lerp(WHITE, 0.15))
		for _, p in { { 2.7, 0.1 }, { 2.2, 0.7 }, { 1.9, -0.2 } } do -- star dots on the flanks
			ell(m, "Star", 0.12, 0.26, 0.26, s * flank(p[1], p[2]), p[1], p[2], star, "Accent").Material = Enum.Material.Neon
		end
	end)
	-- the thick tail rests on the ground and curls up; its gold tip wears the endless ring of light
	for _, p in { { 1.2, 1.35, 1.0 }, { 0.8, 2.05, 0.85 }, { 0.6, 2.75, 0.7 }, { 0.85, 3.35, 0.6 } } do
		ell(m, "Tail", p[3], p[3], p[3], 0, p[1], p[2], c.Primary)
	end
	ell(m, "TailTip", 0.5, 0.7, 0.5, 0, 1.4, 3.6, c.Accent, "Accent")
	for i = 0, 7 do
		local a = (i + 0.5) / 8 * math.pi * 2
		box(m, "Ring", 0.38, 0.12, 0.15, math.cos(a) * 0.7, 1.35, 3.6 + math.sin(a) * 0.7, gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
	end
end

BUILD.SunbaskIguana = function(m, c)
	local space = Color3.fromRGB(14, 12, 40)
	quad(m, c, false, c.Primary:Lerp(EYE, 0.15), false, true)
	ell(m, "Head", 2.2, 1.7, 2.0, 0, 2.2, -1.9, c.Primary)
	eyes(m, 2.2, -1.9, 1.1, 0.85, 1.0, 0.45, 0.15, 0.24, nil, true)
	-- the throat flap is a little sun: an orange disc (a cylinder along x) with a glowing heart
	add(m, "Dewlap", "Cyl", Vector3.new(0.2, 1.0, 1.0), cfAt(0, 1.2, -2.1), c.Secondary)
	add(m, "Sun", "Cyl", Vector3.new(0.26, 0.6, 0.6), cfAt(0, 1.2, -2.1), c.Accent, "Accent").Material = Enum.Material.Neon
	for _, p in { { 3.05, -2.0 }, { 2.95, -1.55 }, { 2.7, -0.9 }, { 2.5, 1.55 }, { 2.15, 2.1 } } do -- the orange crest
		ell(m, "Spine", 0.18, 0.55, 0.35, 0, p[1], p[2], c.Secondary)
	end
	-- the window to a starry sky on its back
	ell(m, "Window", 1.4, 0.3, 1.6, 0, 2.5, 0.3, space)
	for _, p in { { -0.3, -0.1 }, { 0.25, 0.3 }, { -0.15, 0.7 }, { 0.35, -0.25 } } do
		ell(m, "SkyStar", 0.14, 0.12, 0.14, p[1], 2.64, p[2], WHITE, "Accent").Material = Enum.Material.Neon
	end
	tailChain(m, 1.4, 1.7, c.Primary, c.Primary:Lerp(EYE, 0.2), 4)
	-- two planets circling over its back, the bigger one ringed
	ell(m, "Planet", 0.8, 0.8, 0.8, 1.3, 3.7, 0.3, Color3.fromRGB(255, 150, 60))
	ell(m, "PlanetRing", 1.5, 0.1, 1.5, 1.3, 3.7, 0.3, c.Accent, "Accent", 20, 0, 15).Material = Enum.Material.Neon
	ell(m, "Planet", 0.55, 0.55, 0.55, -1.2, 3.45, 0.6, Color3.fromRGB(120, 180, 255))
end

BUILD.RadiantLlama = function(m, c)
	local gold = Color3.fromRGB(255, 206, 84)
	local rainbow = { Color3.fromRGB(255, 70, 70), Color3.fromRGB(255, 200, 40), Color3.fromRGB(80, 230, 90), Color3.fromRGB(40, 200, 255), Color3.fromRGB(150, 90, 255), Color3.fromRGB(255, 80, 220) }
	quad(m, c, false, c.Primary, true, true)
	for i = 0, 7 do -- the cloud of wool
		local a = i / 8 * math.pi * 2
		ell(m, "Wool", 1.1, 1.1, 1.1, math.cos(a) * 1.15, 2.4, 0.3 + math.sin(a) * 1.45, c.Primary)
	end
	for _, z in { -0.6, 0.3, 1.2 } do
		ell(m, "Wool", 1.2, 1.2, 1.2, 0, 3.0, z, c.Primary)
	end
	for i, col in rainbow do -- six rainbow lines over the wool
		ell(m, "Rainbow", 1.3, 0.12, 0.2, 0, 3.55, -0.85 + i * 0.3, col, "Accent").Material = Enum.Material.Neon
	end
	both(function(s)
		for _, z in { -0.6, 1.15 } do
			box(m, "Hoof", 0.8, 0.3, 0.8, s * 0.75, 0.15, z, c.Secondary)
		end
		ell(m, "Ear", 0.35, 1.1, 0.3, s * 0.55, 6.45, -1.3, c.Primary, nil, 0, 0, s * -12)
		for k, col in rainbow do -- the rainbow ear tassels
			ell(m, "Tassel", 0.25, 0.2, 0.25, s * 0.85, 6.1 - 0.18 * k, -1.3, col)
		end
	end)
	ell(m, "Neck", 1.1, 3.0, 1.1, 0, 3.9, -1.0, c.Primary, nil, -8)
	ell(m, "Collar", 1.25, 0.25, 1.25, 0, 4.3, -1.2, c.Accent, nil, -8)
	ell(m, "Bell", 0.5, 0.55, 0.5, 0, 4.0, -1.85, c.Secondary, "Accent")
	ell(m, "Head", 1.6, 1.5, 1.8, 0, 5.5, -1.4, c.Primary)
	eyes(m, 5.5, -1.4, 0.8, 0.75, 0.9, 0.36, 0.1, 0.2, nil, true)
	ell(m, "Muzzle", 1.0, 0.8, 0.8, 0, 5.1, -2.2, Color3.fromRGB(246, 236, 222))
	ell(m, "Nose", 0.3, 0.18, 0.18, 0, 5.25, -2.58, Color3.fromRGB(150, 116, 128))
	ell(m, "Tail", 0.6, 0.6, 0.6, 0, 2.6, 1.95, c.Primary)
	-- the crown and its two halos
	disc(m, "CrownBand", 0.25, 1.1, 0, 6.3, -1.4, gold)
	for i = 0, 4 do
		local a = i / 5 * math.pi * 2
		box(m, "Crown", 0.22, 0.4, 0.22, math.cos(a) * 0.45, 6.55, -1.4 + math.sin(a) * 0.45, gold, "Accent")
	end
	for _, h in { { 7.0, 0.75 }, { 7.35, 0.5 } } do
		for i = 0, 7 do
			local a = (i + 0.5) / 8 * math.pi * 2
			box(m, "Halo", 0.36, 0.1, 0.14, math.cos(a) * h[2], h[1], -1.4 + math.sin(a) * h[2], gold, "Accent", 0, -math.deg(a) - 90, 0).Material = Enum.Material.Neon
		end
	end
end

BUILD.SunScarab = function(m, c)
	local sun = Color3.fromRGB(255, 214, 110)
	ell(m, "Body", 2.4, 1.6, 2.6, 0, 1.3, 1.0, c.Primary)
	box(m, "Seam", 0.08, 0.2, 2.2, 0, 2.05, 1.0, c.Primary:Lerp(EYE, 0.25))
	ell(m, "Shield", 2.0, 1.2, 1.2, 0, 1.2, -0.3, c.Primary:Lerp(WHITE, 0.15))
	ell(m, "Head", 1.5, 1.0, 0.9, 0, 1.0, -1.0, c.Primary)
	eyes(m, 1.0, -1.0, 0.75, 0.5, 0.45, 0.3, 0.05, 0.17, nil, true)
	both(function(s)
		ell(m, "Antenna", 0.12, 0.7, 0.12, s * 0.35, 1.75, -1.3, c.Secondary, nil, -30, 0, s * -20)
		ell(m, "Club", 0.25, 0.3, 0.25, s * 0.5, 2.05, -1.5, c.Secondary)
		for _, z in { -0.4, 0.6, 1.6 } do
			ell(m, "Leg", 0.25, 1.0, 0.25, s * 1.25, 0.55, z, c.Secondary, nil, 0, 0, s * 30)
		end
	end)
	-- the newborn sun it rolls, twice its height and a little to its right so its face shows, with rays on top
	local x, y, z = 1.7, 1.6, -2.4
	ell(m, "Arm", 0.22, 1.2, 0.22, 0.75, 1.2, -1.5, c.Secondary, nil, 60, 0, -40)
	ell(m, "Sun", 3.2, 3.2, 3.2, x, y, z, sun, "Accent").Material = Enum.Material.Neon
	for i = 0, 7 do
		local a = i / 8 * 360
		local e = 40
		local d = Vector3.new(math.cos(RAD(e)) * math.cos(RAD(a)), math.sin(RAD(e)), math.cos(RAD(e)) * math.sin(RAD(a)))
		ell(m, "Ray", 0.3, 0.9, 0.3, x + d.X * 1.75, y + d.Y * 1.75, z + d.Z * 1.75, c.Accent, "Accent", 90 - e, 90 - a, 0).Material = Enum.Material.Neon
	end
	ell(m, "Ray", 0.3, 0.9, 0.3, x, y + 1.75, z, c.Accent, "Accent").Material = Enum.Material.Neon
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
