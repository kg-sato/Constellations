--!strict
-- StormClouds (2026-12-20, storyboards v3: qa/canvas/10-motion-storyboards/v3-01 to v3-11; it replaces WindJars): the
-- three little storm clouds the storm makes round the three stolen pets, one per rescue slot. They form round the
-- pets in the sky, fall with the player, thud down round the crash and hover a stud up, and are the pick: in each one's
-- lit hollow sits a pet's black silhouette, and its lightning and glow show that pet's rarity colour, faint at rest and
-- bright under the hover. In the pick colours and shapes go slowly from cloud to cloud (owner, 2026-12-27: "so all of them
-- have the color at a certain point"); which one he gets is the server's draw. The rarer ones wear a light of their own round the
-- cage (AURA), which goes with their colour. The pick's timer is the wind: the clouds
-- strain, wind hisses round them (15 s the hiss, 25 s they hop). A tap picks a cloud, a second tap within DOUBLE seconds
-- picks it and clears it at once. Then the swipes: each tap or swipe anywhere is one hit (OnHit); the last one blows the
-- cloud apart and frees the pet. The others never open: the wind takes them.
-- Set space as WakeSets: origin = the pile the player lands in, -Z away from the camera, +X camera right (the clouds' side).
--   New(set, slots, places, calm, sfx, pvc?, pick?) -> C   places[i] = cloud i's spot on the ground (set space); pick = { Size =
--                       times the model's, Eye = the camera they turn their hollows to (set space) }
--   C.Place[i], C.Tall[i], C.Mid[i]              where each hovers and how tall it is (studs)
--   C.Air(i, cf?)       holds cloud i at a world CFrame (the theft, the fall, the wind); nil puts it back on its place
--   C.Form(i, k)        how much of cloud i is there, 0..1 (the storm gathers it round the pet; 0 = none)
--   C.Bounce(i)         the landing: a squash, one bounce, then it settles hovering a stud up;  C.Settle(i) at once
--   C.Wander(on)        the three colours and shapes go round the clouds, one place every STEP seconds; off: they go out
--   C.Awake(on)         input for the pick (a cloud answers once it has landed);  C.OnHover(i?), C.OnTap(i),
--                       C.OnDouble(i);  C.ForceHover(i?) (QA)
--   C.Swipes(on)        input for the clear: every tap or swipe calls C.OnHit()
--   C.Pressure(p)       0..1 over the pick's fuse;  C.SetPicked(i, on);  C.Hop(i)
--   C.Strain(i, k)      how hard cloud i shakes;  C.Show(i, color?, bright?) its lightning's and glow's colour, 0..1
--                       brightness (-1: the pick's own, 0.25 at rest and 1 under the hover)
--   C.Lift(i, studs)    the fake-out's swell and rise;  C.Dent(i, dir) one swipe's hit (dir +1 / -1: its way)
--   C.Shape(i, k)       how much of the pet's black shape shows in the hollow, 0..1 (1 at the start)
--   C.Knock(i, k, s)    a knock from inside (k = the dent, 0..1) and a shake (s: 0.2 a rattle, 3.4 coming apart), set
--                       every frame;  C.Bolts(i) every bolt flashes, a crackle
--   C.Leak(i, n, reach, alpha) n beams of light (LEAKS at most) out of its middle, reach studs long, in Show's colour
--   C.Pop(i, power)     the clear: the puffs fly apart (1 a puff, 2 a purple burst, 3 the big one) and the pet is freed
--   C.Spout(i)          a small puff of cloud at its foot (setting a pet down);  C.CoreAt(i), C.TopAt(i) world points
--   C.Step(dt), C.Clear(eye, points, dt), C.Destroy()
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local Shine = require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight"):WaitForChild("Shine") :: ModuleScript) :: any
local RevealBolt = require((script.Parent :: Instance):WaitForChild("RevealBolt", 10) :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local VIOLET = RGB(200, 164, 255) -- the storm cloud's own colour, laid over its grey blocks
local HOLE = RGB(72, 50, 128) -- the air in the hollow, the board's dark violet: paler, the cloud was an eye
local MIST = RGB(47, 42, 66) -- the dark banks in the hollow
local FULL = 0.8 -- how much of the hollow's mouth the pet's shape fills
local PLAIN = RGB(206, 216, 236) -- a cloud that tells nothing: RevealRamp's first light, from which the reveal climbs
local TRAY = RGB(140, 102, 230) -- slab Tray: the cloud's smoke
local GOLD = RGB(255, 205, 90)
local DOUBLE = 0.38 -- seconds between two taps on one cloud that pick and clear it at once (Day 22's double click)
local HOVER = 1 -- studs a landed cloud hovers over the ground
local ELECTRIC = Color3.fromRGB(96, 184, 255)
-- its stones from the front, once round: the middle of each one's face, studs at size 1 (tools/art/storm_blocks.py). The small lightning runs from one to the next
local STONES = { Vector3.new(0.1, 2.46, -0.82), Vector3.new(1.16, 1.97, -0.74), Vector3.new(1.43, 0.96, -0.76), Vector3.new(0.82, 0.38, -1.26), Vector3.new(0, 0.3, -1.32), Vector3.new(-0.8, 0.36, -1.24), Vector3.new(-1.42, 1.04, -0.76), Vector3.new(-1.08, 2.06, -0.73) }
local NEXT = { { 1, 2 }, { 2, 3 }, { 4, 5 }, { 5, 6 }, { 7, 8 }, { 8, 1 } } -- neighbours that lie equally far forward: between others a stroke went through a stone
local BOLTS = 6 -- lightning slots per cloud (the board shows 2 + 4 x brightness of them)
-- a colour stays with a cloud, then fades over to the next one: slow, a third of the pace at which light counts as flashing even
-- without the fade (WCAG 2.3.1: three times a second); slower still under Reduced Motion
local STEP, FADE, STEP_CALM, FADE_CALM = 1.5, 0.7, 2.8, 1.3
local LEAKS = 14 -- light beams out of an opening cloud (v4-02/03: 2 a knock, 14 as it shakes apart)
local sin, cos, clamp, PI = math.sin, math.cos, math.clamp, math.pi

local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- a repeatable random 0..1 (the board's rnd)
local function rnd(n: number): number
	local x = sin(n * 127.1 + 311.7) * 43758.5453
	return x - math.floor(x)
end

-- what a rarity from Epic on wears round its cage in the pick (owner, 2026-12-27: "Make the higher level / rarity pets have a special glow or
-- vfx surrounding the pet cloud / cage"): the light behind it, its rays, the solid things that circle over it (Assets.RevealWorlds.TierBits, the
-- ones it has in the world, or glowing cubes) and how many, how many cubes circle under it. Every rarity has more than the one below.
local AURA: { [number]: { any } } = {
	[4] = { 0.5, 0, {}, 0, 0 }, [5] = { 0.6, 0.4, { "Cube" }, 4, 0 }, [6] = { 0.65, 0.5, { "Cube" }, 6, 0 },
	[7] = { 0.7, 0.55, { "TileA", "TileB", "TileC" }, 6, 0 }, [8] = { 0.75, 0.6, { "Sun", "Cube" }, 6, 0 }, [9] = { 0.75, 0.65, { "Moon", "Crescent" }, 6, 4 },
	[10] = { 0.8, 0.7, { "CogA", "CogB" }, 6, 5 }, [11] = { 0.8, 0.75, { "StoneA", "Cube", "StoneB", "Cube" }, 8, 6 },
	[12] = { 0.85, 0.8, { "ShardA", "ShardB", "ShardC" }, 6, 6 }, [13] = { 0.9, 0.85, { "SliverA", "SliverB" }, 6, 7 },
	[14] = { 0.95, 0.9, { "Cube" }, 8, 8 }, [15] = { 1, 1, { "CoalA", "CoalB", "CoalC" }, 6, 8 },
}

-- the rarity a tier stands for (its colour)
local byTier: { [number]: any } = {}
for _, r in PetsConfig.Rarities do
	byTier[r.Tier] = r
end
function M.Color(tier: number): Color3
	local r = byTier[math.floor(tier)] or byTier[1]
	return if r then r.Color else WHITE
end

local function still(p: BasePart)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
end

local function emitter(parent: Instance, image: string?, o: any): ParticleEmitter?
	if not image then
		return nil
	end
	local e = Instance.new("ParticleEmitter")
	e.Texture = image
	e.LightEmission, e.LightInfluence = o.Light or 0.6, 0
	e.Color = ColorSequence.new(o.Color or WHITE)
	e.Size = o.Size
	e.Transparency = o.Alpha
	e.Lifetime, e.Speed = o.Life, o.Speed
	e.Rotation, e.RotSpeed = o.Rot or NumberRange.new(0, 360), o.RotSpeed or NumberRange.new(-90, 90)
	e.SpreadAngle = o.Spread or Vector2.new(180, 180)
	e.Acceleration = o.Accel or Vector3.zero
	e.Drag = o.Drag or 0
	e.EmissionDirection = Enum.NormalId.Top
	if o.Flipbook then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	end
	e.Rate = 0
	e.Parent = parent
	return e
end

-- the pet's black shape for the hollow, fitted to its mouth, sideways and turned to the front
local function silhouette(pvc: any, slot: any, art: any, rim: Color3): (Model?, CFrame)
	if not (pvc and type(pvc.BuildPetModel) == "function" and type(slot.SpeciesId) == "string") then
		return nil, CFrame.new()
	end
	local ok, m = pcall(pvc.BuildPetModel, slot.SpeciesId, 1, "None", true)
	if not ok or typeof(m) ~= "Instance" or not (m :: Instance):IsA("Model") then
		return nil, CFrame.new()
	end
	local model = m :: Model
	-- black through and through, not under the Highlight alone: as that faded with the shape, the real pet showed in its colours (owner, 2026-12-27)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			still(d)
			d.CastShadow = false
			d.Color, d.Material, d.Reflectance = Color3.new(), Enum.Material.SmoothPlastic, 0
			if d:IsA("MeshPart") then
				d.TextureID = "" -- a texture hides the colour
			end
		elseif d:IsA("SpecialMesh") then
			d.TextureId = ""
		elseif d:IsA("SurfaceAppearance") or d:IsA("Decal") or d:IsA("SurfaceGui") or d:IsA("Beam") or d:IsA("Trail") or d:IsA("ParticleEmitter") or d:IsA("Light") then
			d:Destroy()
		end
	end
	for _, name in { "Body", "Head" } do -- a ball inside each: through the hairline cracks between its cubes the rim's light made specks
		local p = model:FindFirstChild(name, true)
		if p and p:IsA("BasePart") then
			local ball, mesh = Instance.new("Part"), Instance.new("SpecialMesh")
			ball.Size, ball.CFrame, ball.CastShadow = p.Size * 0.88, p.CFrame, false
			still(ball)
			mesh.MeshType, mesh.Parent = Enum.MeshType.Sphere, ball
			ball.Color = Color3.new()
			ball.Parent = p.Parent
		end
	end
	local _, size = model:GetBoundingBox()
	local fit = FULL * math.min(art.window.Y / math.max(size.Y, 0.1), art.window.X / math.max(size.Z, size.X, 0.1))
	model:ScaleTo(model:GetScale() * fit)
	local cf, sz = model:GetBoundingBox()
	-- from the model's pivot to its bottom centre, so the feet stand on the Socket
	local foot = model:GetPivot():ToObjectSpace(cf * CFrame.new(0, -sz.Y / 2, 0))
	pcall(pvc.SetRevealSilhouette, model, true, WHITE:Lerp(rim, 0.5))
	-- sideways in the hollow (a profile reads the species), turned 35 degrees toward the camera
	return model, CFrame.Angles(0, math.rad(90 - 35), 0) * foot:Inverse()
end

-- Frostfall's Olympus Potion (docs/FROSTFALL.md): the storm cloud with the pet it rolled (slot.God) is a golden one with a warm light of
-- its own; its lightning keeps the colour of the pet's rarity, as every cloud's. The storm's violet is painted into its pieces, and
-- gold over violet is brown: they take the shape of the white block clouds, and a gold sheen over those covers their blue shade
local function gild(cloud: Model, light: PointLight)
	local n, gold = 0, Instance.new("Model") -- the cloud's own pieces alone: the pet's shape in it stays black
	gold.Name, gold.Parent = "Gold", cloud
	for _, d in cloud:GetChildren() do
		if d:IsA("MeshPart") and d.Name ~= "Core" then
			n += 1
			local white, size = CutsceneArt.FilmCloud(string.format("W%02d", (n - 1) % 12 + 1)), d.Size
			if white then
				d:ApplyMesh(white)
				d.Size, d.Color, d.Parent = size, Color3.fromRGB(255, 178, 96), gold
			end
		end
	end
	local sheen = Instance.new("Highlight")
	sheen.FillColor, sheen.FillTransparency, sheen.OutlineTransparency = Color3.fromRGB(255, 204, 88), 1, 1
	sheen.DepthMode, sheen.Adornee, sheen.Parent = Enum.HighlightDepthMode.Occluded, gold, gold
	local warm = light:Clone() -- both come and go with the cloud's own light
	warm.Color, warm.Range, warm.Parent = Color3.fromRGB(255, 196, 92), 13, light.Parent
	light:GetPropertyChangedSignal("Brightness"):Connect(function()
		warm.Brightness = 1.6 * light.Brightness
		sheen.FillTransparency = 1 - 0.55 * math.min(light.Brightness / 0.3, 1)
	end)
end

function M.New(set: CFrame, slots: { any }, places: { Vector3 }, calm: boolean, sfx: (string, any?) -> (), pvc: any?, pick: { Size: number, Eye: Vector3 }?): any
	local C: any = { Place = {}, Tall = {}, Mid = {} }
	local folder = Instance.new("Folder")
	folder.Name = "RescueStormClouds" -- workspace.SkyCorridor has the flight's own StormClouds
	local clouds: { any } = {}
	local clock = 0
	local awake, swiping = false, false
	local hovered: number? = nil
	local forced: number? = nil
	local pressure = 0
	local hissOn = false
	local wander: number?, turned = nil, 0 -- the seconds it has gone on, how many places round the shapes are
	local quiet, out = false, 0 -- the colours and shapes go out: how far they are
	local tinted = 0 -- how far the clouds wear them
	local big = if pick then pick.Size else 1

	for i, slot in slots do
		local tier = math.max(1, math.floor(tonumber(slot.Tier) or 1))
		local art = CutsceneArt.StormCloud(big)
		local model = art.model :: Model
		model.Name = "Cloud" .. i
		local place = places[i] or Vector3.new(6 + 2 * i, 0, -4 + 4 * i)
		local color = M.Color(tier)
		-- the hit box for taps and the hover (the art's parts take no queries)
		local hit = Instance.new("Part")
		hit.Name = "Hit"
		hit.Transparency = 1
		hit.Size = Vector3.new(art.wide + 0.6, art.tall + 0.8, art.wide * 0.7 + 0.6)
		still(hit)
		hit.CastShadow = false
		hit.CanQuery = true
		hit:SetAttribute("Slot", i)
		hit.Parent = model
		-- the hollow's light, the cloud's smoke for the clear and the spout
		local core = Instance.new("Part")
		core.Name = "Glow"
		core.Transparency, core.Size = 1, Vector3.new(0.2, 0.2, 0.2)
		still(core)
		core.CastShadow = false
		core.Parent = model
		local light = Instance.new("PointLight")
		light.Brightness, light.Range, light.Shadows = 0, 7, false
		light.Parent = core
		-- the hollow's backdrop, behind the pet's black shape, is a small storm of its own (never one flat colour: owner,
		-- 2026-12-22): lit air, dark mist under its roof, a bolt now and then, a far bank of cloud in the rarity's colour and
		-- a near one in the storm's, sliding past each other. It stands before the model's own bowl, whose pale wall round it
		-- made the cloud an eye, as a turning spiral did.
		local board = Instance.new("Part")
		board.Name, board.Transparency, board.CastShadow = "Backdrop", 1, false
		still(board)
		board.Parent = model
		local halo = Instance.new("SurfaceGui") -- on the board's front, the cloud's own
		halo.SizingMode, halo.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(300, 250)
		halo.LightInfluence, halo.ClipsDescendants, halo.Active = 0, true, false
		local sky = Instance.new("Frame")
		sky.Size, sky.BackgroundColor3, sky.BorderSizePixel, sky.Parent = UDim2.fromScale(1, 1), HOLE, 0, halo
		if art.core then
			local wall: BasePart = art.core.p
			wall.Transparency = 1
			wall:GetPropertyChangedSignal("Color"):Connect(function() -- the air has the bowl's colour: RevealFilm paints that by its own ramp
				sky.BackgroundColor3 = wall.Color
			end)
		end
		local function layer(z: number, image: string, w: number?, h: number?): ImageLabel
			local l = Instance.new("ImageLabel")
			l.BackgroundTransparency, l.ImageTransparency = 1, 1
			l.Image = UITheme.asset(image) or ""
			l.AnchorPoint, l.Position, l.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(w or 1, h or 1)
			l.SizeConstraint = if w then Enum.SizeConstraint.RelativeYY else Enum.SizeConstraint.RelativeXY
			l.ZIndex, l.Parent = z, halo
			return l
		end
		local glow, mist = layer(1, "vfx_glow"), { layer(2, "vfx_nebula", 1.2, 1.2), layer(3, "vfx_nebula", 1.25, 1.25) }
		local spark, banks = layer(4, "tier_storm", 0.36, 0.72), { layer(5, "ui_cloud_bank", 2.2, 0.55), layer(6, "ui_cloud_bank", 3.1, 0.775) }
		spark.ImageRectOffset, spark.ImageRectSize = Vector2.new(5 + 256 * ((i - 1) % 3), 10), Vector2.new(246, 492) -- one of the sheet's bolts
		halo.Parent = board
		local smoke = emitter(core, UITheme.asset("vfx_smoke_fb") or UITheme.asset("vfx_wisp"), { Color = TRAY, Light = 0.15,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 2.6) }),
			Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(0.6, 0.45), NumberSequenceKeypoint.new(1, 1) }),
			Life = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(5, 10), Drag = 4, Flipbook = true })
		local sparks = emitter(core, UITheme.asset("vfx_spark") or UITheme.asset("vfx_ember"), { Color = color, Light = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) }),
			Alpha = NumberSequence.new(0), Life = NumberRange.new(0.25, 0.5), Speed = NumberRange.new(6, 14), Drag = 3 })
		-- the lightning: BOLTS small strokes out of the cloud's edge, on one holder at the cloud, so that they go where it goes
		local holder = Instance.new("Part")
		holder.Name = "Bolts"
		holder.Transparency, holder.Size = 1, Vector3.new(0.2, 0.2, 0.2)
		still(holder)
		holder.CastShadow = false
		holder.Parent = model
		local bolts = {}
		for b = 1, BOLTS do
			bolts[b] = { s = RevealBolt.New(holder, { Links = 5, Forks = 1, Sheath = 6 }), cycle = -1 }
		end
		-- the hover ring on the ground under the cloud
		local ring = Instance.new("Part")
		ring.Name = "Ring"
		ring.Transparency = 1
		ring.Size = Vector3.new(art.wide * 1.3, 0.05, art.wide * 1.3)
		still(ring)
		ring.CastShadow = false
		local decal: Decal? = nil
		local ringId = UITheme.asset("vfx_ring_hd") or UITheme.asset("vfx_ring")
		if ringId then
			local d = Instance.new("Decal")
			d.Face = Enum.NormalId.Top
			d.Texture = ringId
			d.Transparency = 1
			d.Parent = ring
			decal = d
		end
		ring.Parent = folder
		local sil, silOff = silhouette(pvc, slot, art, color)
		if sil then
			sil.Parent = model
		end
		model.Parent = folder
		if slot.God == true then
			gild(model, light)
		end
		C.Place[i], C.Tall[i], C.Mid[i] = place, art.tall, art.tall * 0.5
		-- the front (the hollow) turns to the pick's camera; without one, to the camera's side of the pile
		local face = set:VectorToWorldSpace(if pick then pick.Eye - place else Vector3.new(-0.3, 0, 1))
		clouds[i] = {
			art = art, model = model, tier = tier, color = color, shown = color, bright = -1, place = place, air = nil :: CFrame?,
			face = Vector3.new(face.X, 0, face.Z), board = board, sky = sky, glow = glow, mist = mist, spark = spark, banks = banks, turn = 9 * i,
			hit = hit, core = core, light = light, smoke = smoke, sparks = sparks, holder = holder, bolts = bolts, ring = ring, decal = decal,
			sil = sil, silOff = silOff, form = 1, bounceAt = -10, hopAt = -10, tapAt = -10, strain = 0, lift = 0, liftNow = 0,
			shape = 1, knock = 0, rattle = 0, boltAt = -10, leaks = nil :: any,
			picked = false, popAt = -1, popPower = 1, dentAt = -10, dentDir = 1, phase = (i - 1) * 2.1, crackleAt = 0.5 * i,
			paint = nil :: Color3?, golden = slot.God == true, hoverK = 0, fade = 0, landed = false, pitch = ({ 1, 1, 1.2, 1.2, 1.4, 1.4 })[math.min(tier, 6)] or 1.4,
		}
	end
	-- the lights and things of the rarer ones (AURA), one set a pet: each goes from cage to cage with its colour
	local auras: { [number]: any } = {}
	local bits: any = ReplicatedStorage:FindFirstChild("Assets")
	bits = bits and bits:FindFirstChild("RevealWorlds")
	bits = bits and bits:FindFirstChild("TierBits")
	local function piece(name: string, size: number, color: Color3): any -- `size` studs at its longest
		-- 2026-12-29: "Cube" = a small gold star with a light and a dark side (it was a blank glowing cube, and this picture stands still)
		local star = name == "Cube"
		local src: any = if star then (CutsceneArt.FilmCloud("Star")) elseif bits then bits:FindFirstChild(name) else nil
		local p: BasePart = if src then src:Clone() else Instance.new("Part")
		if star and src then
			p.Material, p.Color = Enum.Material.SmoothPlastic, WHITE:Lerp(color, 0.2)
			size *= 1.5
		elseif not src then
			p.Size, p.Material, p.Color = Vector3.one, Enum.Material.Neon, color:Lerp(WHITE, 0.15)
		elseif name == "Sun" then
			p.Material, p.Color = Enum.Material.SmoothPlastic, Color3.fromRGB(255, 196, 96) -- (as Neon it burns out to a white ball)
			size *= 0.85
		end
		still(p)
		p.CastShadow, p.Transparency, p.LocalTransparencyModifier = false, 0, 1
		p.Parent = folder
		return { p = p, size = p.Size * size / math.max(p.Size.X, p.Size.Y, p.Size.Z), k = 0 }
	end
	for i, j in if #clouds > 1 then clouds else {} do
		local q = AURA[j.tier]
		if not q then
			continue
		end
		local host, gui = Instance.new("Part"), Instance.new("BillboardGui")
		host.Name, host.Transparency, host.Size, host.CastShadow = "Aura", 1, Vector3.new(0.2, 0.2, 0.2), false
		still(host)
		gui.Size, gui.LightInfluence = UDim2.fromScale(2.2 * j.art.wide, 2.2 * j.art.wide), 0
		local function light(image: string, k: number): ImageLabel
			local l = Instance.new("ImageLabel")
			l.BackgroundTransparency, l.ImageTransparency, l.Image = 1, 1, UITheme.asset(image) or ""
			l.AnchorPoint, l.Position, l.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(k, k)
			l.Parent = gui
			return l
		end
		-- it fades out before the ground: the picture hangs behind the cage, and the floor cut it off in a straight line (2026-12-29). What falls on the floor
		-- is a pool of the same light
		local rays, glow = light("ui_rays", 1), light("vfx_glow", 1)
		rays.ImageColor3, glow.ImageColor3 = j.color:Lerp(WHITE, 0.3), j.color
		local fades: { UIGradient } = {}
		for n, im in { rays, glow } do
			local fade = Instance.new("UIGradient")
			fade.Rotation, fade.Transparency = 90, NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.4, 0), NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 1) })
			fade.Parent = im
			fades[n] = fade
		end
		local floor, pool = Instance.new("Part"), Instance.new("SurfaceGui")
		floor.Name, floor.Transparency, floor.CastShadow, floor.Size = "Pool", 1, false, Vector3.new(2 * j.art.wide, 0.05, 1.7 * j.art.wide)
		still(floor)
		pool.Face, pool.SizingMode, pool.CanvasSize, pool.LightInfluence = Enum.NormalId.Top, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(128, 128), 0
		local lit = light("vfx_glow", 1)
		lit.ImageColor3, lit.Parent = j.color:Lerp(WHITE, 0.15), pool
		pool.Parent, floor.Parent = floor, folder
		gui.Parent = host
		host.Parent = folder
		local over, under = {}, {}
		for m = 1, q[4] do
			over[m] = piece(q[3][(m - 1) % #q[3] + 1], (if q[3][(m - 1) % #q[3] + 1] == "Cube" then 0.3 else 0.62) * big, j.color)
		end
		for m = 1, if UITheme.Motion.low then 0 else q[5] do
			under[m] = piece("Cube", 0.24 * big, j.color)
		end
		auras[i] = { host = host, rays = rays, glow = glow, fade = fades[1], floor = floor, lit = lit, over = over, under = under, q = q }
	end
	local auraK, mix = 0, 1 -- how far they are there, and how much of them the change from cage to cage leaves
	local auraParts: { BasePart }, auraAt: { CFrame } = {}, {}
	local function stepAuras(dt: number, over: number, cam: Camera?)
		if not cam or not next(auras) then
			return
		end
		auraK += ((if (wander or awake) and not quiet then 1 else 0) - auraK) * math.min(1, dt * 5)
		if wander then
			mix = smooth(math.abs(2 * over - 1))
		end
		local turn = clock * (if calm then 0.12 else 0.8)
		table.clear(auraParts)
		table.clear(auraAt)
		for i, a in auras do
			local j = clouds[(i - 1 + turned) % #clouds + 1] -- the cage its colour is with
			local s = if j.air or not j.landed or j.popAt >= 0 or not j.model.Parent then 0 else auraK * mix * (1 - (j.camFade or 0))
			local pv = j.model:GetPivot()
			local mid = (pv * CFrame.new(0, 0.55 * j.art.tall, 0)).Position
			a.host.CFrame = CFrame.new(mid + (mid - cam.CFrame.Position).Unit * 1.6 * big)
			a.glow.ImageTransparency = 1 - 0.9 * a.q[1] * s
			a.rays.ImageTransparency = 1 - 0.75 * a.q[2] * s
			a.rays.Rotation = 9 * turn
			a.fade.Rotation = 90 - a.rays.Rotation -- the rays turn, what fades is always their lower half
			a.floor.CFrame = set * CFrame.new(j.place + Vector3.new(0, 0.1, 0)) -- on the ground: the cage hovers
			a.lit.ImageTransparency = 1 - 0.7 * a.q[1] * s
			local k = math.floor(12 * s + 0.5) / 12
			for ring, list in { a.over, a.under } do
				local way, r = if ring == 1 then 1 else -1, (if ring == 1 then 0.3 else 0.36) * j.art.wide
				local y = if ring == 1 then j.art.tall + 0.4 * big else -0.45
				for m, b in list do
					if b.k ~= k then
						b.k = k
						b.p.Size, b.p.LocalTransparencyModifier = b.size * math.max(k, 0.05), if k > 0 then 0 else 1
					end
					if k > 0 then
						local at = 2 * PI * (m - 1) / #list + way * turn
						table.insert(auraParts, b.p)
						table.insert(auraAt, pv * CFrame.new(r * cos(at), y + 0.1 * big * sin(2 * at + 1.5 * turn), r * sin(at)) * CFrame.Angles(0.3, 1.6 * turn + m, 0.25))
					end
				end
			end
		end
		workspace:BulkMoveTo(auraParts, auraAt, Enum.BulkMoveMode.FireCFrameChanged)
	end
	folder.Parent = workspace

	local function slotAt(ray: Ray): number?
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { folder }
		local r = workspace:Raycast(ray.Origin, ray.Direction * 500, params)
		local inst: Instance? = if r then r.Instance else nil
		while inst and inst ~= folder do
			local s = inst:GetAttribute("Slot")
			if type(s) == "number" then
				return s
			end
			inst = inst.Parent
		end
		return nil
	end

	local function crackle(j: any, vol: number)
		sfx("CloudCrackle", { Volume = vol, Pitch = j.pitch * (0.96 + 0.08 * rnd(clock * 7 + j.phase)), At = j.hit })
	end

	function C.Air(i: number, cf: CFrame?)
		local j = clouds[i]
		if j then
			j.air = cf
		end
	end

	function C.Form(i: number, k: number)
		local j = clouds[i]
		if j then
			j.form = clamp(k, 0, 1)
		end
	end

	function C.Bounce(i: number)
		local j = clouds[i]
		if j then
			j.air = nil
			j.landed = true
			j.bounceAt = clock
		end
	end

	-- on its place at once, hovering (a skipped storm)
	function C.Settle(i: number)
		local j = clouds[i]
		if j then
			j.air, j.landed, j.form = nil, true, 1
		end
	end

	function C.Wander(on: boolean)
		wander = if on and #clouds > 1 then 0 else nil
		quiet = not on
	end

	function C.Awake(on: boolean)
		awake = on
		if not on then
			forced = nil
		elseif not forced and string.find(UserInputService:GetLastInputType().Name, "Gamepad") then
			forced = math.ceil(#clouds / 2) -- a gamepad has no pointer: it begins on the middle one
		end
	end

	-- a gamepad: left and right go from cloud to cloud (they stand in that order before the lens), A takes the one it is on
	local PAD: { [Enum.KeyCode]: number } = { [Enum.KeyCode.DPadLeft] = -1, [Enum.KeyCode.ButtonL1] = -1, [Enum.KeyCode.DPadRight] = 1, [Enum.KeyCode.ButtonR1] = 1 }
	local function padPress(key: Enum.KeyCode)
		if key == Enum.KeyCode.ButtonA then
			local j = if forced then clouds[forced] else nil
			if swiping then
				if C.OnHit then
					C.OnHit()
				end
			elseif awake and j and j.landed and j.popAt < 0 and C.OnTap then
				C.OnTap(forced)
			end
		elseif awake and PAD[key] then
			forced = math.clamp((forced or math.ceil(#clouds / 2)) + PAD[key], 1, #clouds)
		end
	end

	function C.Swipes(on: boolean)
		swiping = on
	end

	function C.ForceHover(i: number?)
		forced = i
	end

	function C.Pressure(p: number)
		pressure = clamp(p, 0, 1)
	end

	function C.SetPicked(i: number, on: boolean)
		local j = clouds[i]
		if j then
			j.picked = on
			if on then
				j.hopAt = clock
			end
		end
	end

	function C.Hop(i: number)
		local j = clouds[i]
		if j then
			j.hopAt = clock
		end
	end

	function C.Strain(i: number, k: number)
		local j = clouds[i]
		if j then
			j.strain = k
		end
	end

	-- the lightning's and glow's colour (the fake-out climbs it to the next tiers' and settles) and brightness 0..1
	function C.Show(i: number, color: Color3?, bright: number?)
		local j = clouds[i]
		if j then
			j.shown = color or (if wander or quiet then j.shown else j.color)
			j.bright = bright or -1
		end
	end

	function C.Lift(i: number, studs: number)
		local j = clouds[i]
		if j then
			j.lift = studs
		end
	end

	-- one swipe's hit: the cloud dents away from the hand, every bolt flashes, a crackle
	function C.Dent(i: number, dir: number)
		local j = clouds[i]
		if j and j.popAt < 0 then
			j.dentAt, j.dentDir = clock, if dir < 0 then -1 else 1
			for _, b in j.bolts do
				b.cycle = -1
			end
			local s = j.sparks :: ParticleEmitter?
			if s and not calm then
				s:Emit(8)
			end
			crackle(j, 0.55)
		end
	end

	function C.Shape(i: number, k: number)
		local j = clouds[i]
		if j then
			j.shape = clamp(k, 0, 1)
		end
	end

	function C.Knock(i: number, k: number, rattle: number)
		local j = clouds[i]
		if j then
			j.knock, j.rattle = clamp(k, 0, 1), if calm then 0 else rattle
		end
	end

	-- a knock lands: every bolt flashes, sparks, a crackle
	function C.Bolts(i: number)
		local j = clouds[i]
		if j and j.popAt < 0 then
			j.boltAt = clock
			for _, b in j.bolts do
				b.cycle = -1
			end
			local e = j.sparks :: ParticleEmitter?
			if e and not calm then
				e:Emit(8)
			end
			crackle(j, 0.55)
		end
	end

	-- the light out of an opening cloud: beams from its middle, turned to the camera every frame, so the puffs hide their
	-- roots and they break out all round it
	function C.Leak(i: number, n: number, reach: number, alpha: number, shy: Vector3?)
		local j = clouds[i]
		if not j then
			return
		end
		local L = j.leaks
		if not L then
			if alpha <= 0 then
				return
			end
			local host = Instance.new("Part")
			host.Name = "Leaks"
			host.Transparency, host.Size = 1, Vector3.new(0.2, 0.2, 0.2)
			still(host)
			host.CastShadow = false
			host.Parent = j.model
			local root = Instance.new("Attachment")
			root.Parent = host
			L = { host = host, list = {} }
			for k = 1, LEAKS do
				local tip = Instance.new("Attachment")
				tip.Parent = host
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = root, tip
				beam.LightEmission, beam.LightInfluence = 1, 0
				beam.FaceCamera, beam.Segments = true, 1
				beam.Texture, beam.TextureMode, beam.TextureSpeed = UITheme.asset("vfx_beam_long") or "", Enum.TextureMode.Stretch, 0.1 -- soft on both sides
				beam.Width0 = 0.14 * j.art.wide
				beam.Enabled = false
				beam.Parent = host
				L.list[k] = { tip = tip, beam = beam, a = rnd(k * 7 + 3) * 2 * PI, w = math.tan(0.05 + 0.09 * rnd(k + 11)) }
			end
			L.halo = Shine.Halo(host, { Size = 1.3 * j.art.wide, Alpha = 0.7 }) -- the light stands in the window itself
			j.leaks = L
		end
		L.n, L.reach, L.alpha, L.shy = n, reach, alpha, shy
	end

	-- the clear: the puffs fly apart from the middle and fade, smoke bursts, the silhouette goes (the pet is freed)
	function C.Pop(i: number, power: number)
		local j = clouds[i]
		if not j or j.popAt >= 0 then
			return
		end
		j.popAt, j.popPower = clock, power
		j.strain = 0
		local s = j.smoke :: ParticleEmitter?
		if s then
			s:Emit(if calm then 3 else math.floor(6 + 6 * power))
		end
		local sp = j.sparks :: ParticleEmitter?
		if sp and not calm then
			sp:Emit(math.floor(10 * power))
		end
		if j.sil then
			j.sil:Destroy()
			j.sil = nil
		end
	end

	function C.Spout(i: number)
		local j = clouds[i]
		local s = if j then j.smoke :: ParticleEmitter? else nil
		if s then
			s:Emit(if calm then 2 else 6)
		end
	end

	local function frameOf(j: any): CFrame
		return j.model:GetPivot()
	end

	function C.CoreAt(i: number): Vector3
		local j = clouds[i]
		return if j then (frameOf(j) * j.art.anchors.Core) else set.Position
	end

	function C.TopAt(i: number): Vector3
		local j = clouds[i]
		return if j then (frameOf(j) * j.art.anchors.Top) else set.Position
	end

	-- a cloud's whole picture: its pivot this frame (place or air, bounce, hop, bob, strain, lift)
	local function pose(j: any): CFrame
		if j.air then
			return j.air
		end
		local y = if j.landed then HOVER else 0
		local b = clock - j.bounceAt
		if b >= 0 and b < 0.12 then -- the thud: down on the grass, squashed
			y = 0
		elseif b >= 0.12 and b < 0.55 then -- one bounce, up past its hover and back
			y = HOVER * smooth((b - 0.12) / 0.2) + 0.55 * sin(PI * (b - 0.12) / 0.43)
		end
		local h = clock - j.hopAt
		if h >= 0 and h < 0.3 then
			y += 0.7 * sin(PI * h / 0.3)
		end
		-- the last seconds of the fuse: the wind lifts them in little hops
		if pressure > 0.83 and not calm and j.popAt < 0 then
			y += 0.35 * math.max(0, sin(clock * 9 + j.phase))
		end
		if not calm and j.landed then
			y += 0.08 * sin(clock * 2.2 + j.phase) -- the board's bob
		end
		y += j.liftNow
		local shake = (0.02 + 0.08 * pressure + 0.04 * j.hoverK + 0.12 * j.strain) * (if j.popAt >= 0 then 0 else 1)
		if calm then
			shake = 0
		end
		local rx = shake * sin(clock * 31 + j.phase)
		-- the reveal boards' shake: 4 degrees and a ninth of a stud sideways a unit
		local rattle = if j.popAt >= 0 then 0 else j.rattle
		local rz = shake * sin(clock * 37 + 1.7 * j.phase) + rattle * math.rad(4) * sin(clock * 39 + j.phase)
		local side = rattle * 0.11 * sin(clock * 47 + j.phase)
		local at = set * (j.place + Vector3.new(0, y, 0))
		return CFrame.lookAt(at, at + j.face) * CFrame.new(side, 0, 0) * CFrame.Angles(rx, 0, rz)
	end

	local function setHover(now: number?)
		if now == hovered then
			return
		end
		hovered = now
		if now and clouds[now] then
			sfx("UIClick", { Volume = 0.25, Pitch = 1.3 })
			crackle(clouds[now], 0.4)
		end
		if C.OnHover then
			C.OnHover(now)
		end
	end

	local conn = UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.Gamepad1 then -- "processed" or not: other parts of the game listen to these buttons too
			padPress(input.KeyCode)
			return
		end
		if processed or (kind ~= Enum.UserInputType.MouseButton1 and kind ~= Enum.UserInputType.Touch) then
			return
		end
		if swiping then -- the clear: any tap or swipe is one hit
			if C.OnHit then
				C.OnHit()
			end
			return
		end
		if not awake then
			return
		end
		local cam = workspace.CurrentCamera
		if not cam then
			return
		end
		local i = slotAt(cam:ScreenPointToRay(input.Position.X, input.Position.Y))
		local j = if i then clouds[i] else nil
		if not (i and j) or j.popAt >= 0 or not j.landed then
			return
		end
		-- a second tap on the same cloud within DOUBLE seconds clears it at once (OnDouble); the first one picked it
		if os.clock() - j.tapAt < DOUBLE and C.OnDouble then
			j.tapAt = -10
			C.OnDouble(i)
			return
		end
		j.tapAt = os.clock()
		if kind == Enum.UserInputType.Touch then -- touch has no hover: the tap leans in too
			setHover(i)
		end
		if C.OnTap then
			C.OnTap(i)
		end
	end)

	-- one bolt: the board's flicker (rate and how long it shows grow with the brightness), a new zigzag each flash
	local function stepBolt(j: any, b: any, k: number, g: number, col: Color3, cf: CFrame, s: number, sy: number)
		local shown = j.bright >= 0 -- the reveal crackles; a cloud that waits for the pick throws a small bolt now and then
		local rate, vis = (if shown then 1.3 else 0.6) + 4 * g, 0.2 + 0.55 * g
		local count = if shown then 2 + math.floor(4 * g + 0.5) else 1 + math.floor(3 * g)
		local seed = rnd(k + 5 + 10 * j.phase) * 9
		local u = clock * rate + seed
		local ph = u - math.floor(u)
		local cycle = math.floor(u)
		local struck = math.max(j.dentAt, j.boltAt) -- a swipe's hit or a knock from inside
		local dent = clock - struck < 0.25
		local show = (k <= count and ph < vis) or (dent and k <= 4)
		local alpha = 0
		if show and j.form > 0.6 and j.popAt < 0 and not calm then
			alpha = (0.8 + 0.2 * g) * (1 - 0.5 * ph / vis) * (1 - j.fade)
			if dent then
				alpha = math.max(alpha, 1 - (clock - struck) / 0.25)
			end
		end
		if alpha > 0.02 and (cycle ~= b.cycle or b.cycle < 0) then
			b.cycle = cycle
			local pair = NEXT[math.floor(rnd(cycle * 17 + k * 3.7 + j.phase) * #NEXT) + 1] -- from stone to stone: from the edge into the air it hung there like a loose thread
			local wide = big * Vector3.new(s, sy, s)
			b.s.Color(ELECTRIC:Lerp(col, 0.25)) -- (in the cage's own colour it was lost on its stones)
			b.s.At(STONES[pair[1]] * wide, STONES[pair[2]] * wide, 0.07 * big)
		end
		b.s.Show(alpha)
	end

	function C.Step(dt: number)
		clock += dt
		local cam = workspace.CurrentCamera
		-- the hover: the mouse's ray each frame (a touch hovers what it tapped), or the QA seam's
		if awake then
			local now: number? = forced
			if not now and cam and UserInputService.MouseEnabled and Players.LocalPlayer:GetAttribute("UIModalOpen") ~= true then
				local m = UserInputService:GetMouseLocation()
				now = slotAt(cam:ViewportPointToRay(m.X, m.Y))
			elseif not now and UserInputService.TouchEnabled and not UserInputService.MouseEnabled then
				now = hovered
			end
			if now and not (clouds[now] and clouds[now].landed) then
				now = nil
			end
			setHover(now)
		elseif hovered then
			setHover(nil)
		end
		-- the wind's hiss: from half the fuse on, louder to the end
		local hiss = if awake then smooth((pressure - 0.5) / 0.5) else 0
		if hiss > 0.01 then
			hissOn = true
			sfx("WindHiss", { Volume = 0.12 + 0.4 * hiss, Pitch = 0.9 + 0.3 * hiss })
		elseif hissOn then
			hissOn = false
			sfx("WindHiss", { Stop = true })
		end
		out = clamp(out + (if quiet then dt else -dt) / 0.3, 0, 1)
		local over, n = 0, #clouds -- how far the colours are over to the next cloud
		if wander then
			local step, fade = if calm then STEP_CALM else STEP, if calm then FADE_CALM else FADE
			wander += dt
			local at = (wander :: number) / step
			over = smooth((at % 1 * step - (step - fade)) / fade)
			local places = math.floor(at) + (if over >= 0.5 then 1 else 0)
			while turned < places do -- the shapes move on while they are out: the one of cloud i to cloud i + 1
				turned += 1
				local last = clouds[n]
				local sil, off, pitch = last.sil, last.silOff, last.pitch
				for i = n, 2, -1 do
					clouds[i].sil, clouds[i].silOff, clouds[i].pitch = clouds[i - 1].sil, clouds[i - 1].silOff, clouds[i - 1].pitch
				end
				clouds[1].sil, clouds[1].silOff, clouds[1].pitch = sil, off, pitch
				for _, j in clouds do
					j.silShown = nil
				end
			end
			local base = math.floor(at)
			for i, j in clouds do
				j.shown = clouds[(i - 1 - base) % n + 1].color:Lerp(clouds[(i - 2 - base) % n + 1].color, over)
			end
		end
		local seen = smooth((math.abs(2 * over - 1) - 0.4) / 0.6) * (1 - out) -- of the shapes: gone well before the colours have changed places
		tinted = clamp(tinted + (if wander then dt else -dt) / 0.4, 0, 1)
		for i, j in clouds do
			if not j.model.Parent then
				continue
			end
			j.hoverK += ((if hovered == i or j.picked then 1 else 0) - j.hoverK) * math.min(1, dt * 8)
			j.liftNow += (j.lift - j.liftNow) * math.min(1, dt * 7)
			local cf = pose(j)
			j.model.WorldPivot = cf
			-- the shape: formed (the storm gathers it), swollen (the fake-out), dented (a swipe), squashed (the thud),
			-- blown apart (the clear)
			local form = smooth(j.form)
			local swell = 1 + 0.07 * j.liftNow
			local d = clock - j.dentAt
			local swiped = if d >= 0 and d < 0.3 then sin(PI * d / 0.3) * (1 - d / 0.3 * 0.4) else 0
			local dent = math.max(swiped, j.knock) -- a swipe's, or a knock from inside
			local b = clock - j.bounceAt
			local squash = if b >= 0 and b < 0.12 then 1 - b / 0.12 * 0.3 elseif b >= 0.12 and b < 0.3 then 0.7 + 0.3 * smooth((b - 0.12) / 0.18) else 1
			squash = 1 - (1 - squash) * 0.9 -- 0.73 at the thud's deepest
			local sx = form * swell * (1 + 0.18 * dent) * (2 - squash)
			local sy = form * swell * (1 - 0.3 * dent) * squash
			local skew = CFrame.new(j.dentDir * 0.35 * swiped, 0, 0) * CFrame.Angles(0, 0, -j.dentDir * math.rad(8) * swiped)
			local clear = if j.popAt >= 0 then smooth((clock - j.popAt) / (0.3 + 0.08 * j.popPower)) else 0
			j.fade = clear
			local mid = j.art.tall * 0.5
			local pv = cf * skew
			-- sizes only when the shape changes (a MeshPart resize is not free); the moves in one bulk call
			local key = string.format("%.3f %.3f %.3f", sx, sy, clear)
			local resize = key ~= j.shapeKey
			j.shapeKey = key
			local parts, cfs = j.parts or {}, j.cfs or {}
			j.parts, j.cfs = parts, cfs
			local fadeTo = math.max(clear, j.camFade or 0, 1 - smooth(j.form * 3))
			for k, e in j.art.puffs do
				local rp = e.rest.Position
				local local3 = Vector3.new(rp.X * sx, rp.Y * sy, rp.Z * sx)
				local out = e.joint - Vector3.new(0, mid, 0)
				out = if out.Magnitude > 0.05 then out.Unit else Vector3.new(0, 1, 0)
				local away = out * (clear * 2.6 * big * (0.8 + 0.4 * j.popPower) + (1 - form) * 2.2)
				local spin = CFrame.Angles(clear * (1.5 + k % 3), clear * (k % 2 * 2 - 1) * 2, 0)
				parts[k], cfs[k] = e.p, pv * CFrame.new(local3 + away) * e.rest.Rotation * spin
				if resize then
					e.p.Size = e.size * Vector3.new(sx, sy, sx) * (1 - 0.45 * clear)
				end
				if e.p.LocalTransparencyModifier ~= fadeTo then
					e.p.LocalTransparencyModifier = fadeTo
				end
			end
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
			-- the hollow's glow: honest colour, dim at rest, bright under the hover; gone with the clear
			local g = if j.bright >= 0 then j.bright else (0.25 + 0.75 * j.hoverK)
			g = clamp(g + 0.4 * j.strain, 0, 1)
			local col = if out > 0 then j.shown:Lerp(PLAIN, out) else j.shown
			local corePos = pv * Vector3.new(j.art.anchors.Core.X * sx, j.art.anchors.Core.Y * sy, j.art.anchors.Core.Z * sx)
			j.board.CFrame = pv.Rotation + corePos
			if resize then
				j.board.Size = Vector3.new(j.art.window.X * 1.25 * sx, j.art.window.Y * 1.35 * sy, 0.05)
			end
			local gone = math.max(smooth(clear * 2.5), j.camFade or 0, 1 - smooth(j.form * 2 - 0.5))
			if j.art.core then
				j.art.core.p.Color = HOLE:Lerp(col, 0.05 + 0.5 * g)
			end
			j.sky.BackgroundTransparency = gone
			local lit = math.min(1, 4 * g) -- 1 at the pick; under it, between RevealRamp's knocks, the storm in it goes dark
			j.glow.ImageColor3 = col:Lerp(WHITE, 0.3)
			j.glow.ImageTransparency = 1 - (0.35 * lit + 0.5 * g) * (1 - gone)
			-- the storm in it moves, quicker the brighter it is
			j.turn += if calm then 0 else dt * (1 + 3 * g)
			for k, l in j.mist do
				local a = 0.35 * j.turn + PI * k
				l.Position = UDim2.fromScale(0.5 + 0.27 * (2 * k - 3) + 0.1 * cos(a), 0.12 + 0.06 * sin(a))
				l.Rotation, l.ImageColor3 = 90 * k + 6 * j.turn, MIST:Lerp(col, 0.2)
				l.ImageTransparency = 1 - 0.85 * (1 - gone)
			end
			for k, l in j.banks do
				l.Position = UDim2.fromScale(0.5 + (0.06 + 0.27 * k) * sin((0.04 + 0.08 * k) * j.turn + j.phase + k), 0.48 + 0.2 * k)
				l.ImageColor3 = MIST:Lerp(if k == 1 then col:Lerp(WHITE, 0.25) else TRAY, 0.3 + 0.7 * lit)
				l.ImageTransparency = gone
			end
			local f = (0.4 * clock + 0.37 * i) % 2 -- a bolt every 2.5 s, left and right by turns: a hit, a gap, a second hit
			local hit = (f % 1) * 2.5
			j.spark.Position = UDim2.fromScale(if f < 1 then 0.25 else 0.77, 0.4)
			j.spark.ImageTransparency = if calm or hit > 0.24 or (hit > 0.08 and hit < 0.13) then 1 else gone
			j.core.CFrame = CFrame.new(corePos)
			j.hit.CFrame = pv * CFrame.new(0, mid * sy, 0) -- the tap box rides with its cloud (it stayed at the origin: no real tap ever hit)
			local paint = VIOLET:Lerp(col, tinted * (1 - gone)) -- the blocks are grey: the storm's violet, or the colour that is with them
			if paint ~= j.paint and not j.golden then
				j.paint = paint
				for _, e in j.art.puffs do
					e.p.Color = paint
				end
			end
			j.light.Color = col
			j.light.Brightness = (0.3 + 1.8 * g) * (1 - clear) * form
			j.light.Range = (5 + 4 * j.hoverK + 3 * j.strain) * big
			-- the pet in the hollow: its black shape with a light rim, wriggling a little
			if j.sil then
				local s = j.art.anchors.Socket
				local wig = if calm then 0 else 0.06
				local seat = pv * CFrame.new(s.X * sx + sin(clock * 3.1 + j.phase) * wig, s.Y * sy + math.abs(sin(clock * 4.3 + j.phase)) * wig, s.Z * sx)
				j.sil:PivotTo(seat * j.silOff)
				local show = if form > 0.7 and (j.camFade or 0) < 0.5 then math.floor(j.shape * seen * 20 + 0.5) / 20 else 0
				if j.silShown ~= show then
					j.silShown = show
					for _, dd in j.sil:GetDescendants() do
						if dd:IsA("BasePart") then
							dd.LocalTransparencyModifier = 1 - show
						elseif dd:IsA("Highlight") then
							dd.Enabled = show > 0
							dd.FillTransparency, dd.OutlineTransparency = 1 - show, 1 - show
						end
					end
				end
			end
			-- the lightning
			j.holder.CFrame = pv
			for k, bo in j.bolts do
				stepBolt(j, bo, k, g, col, pv, math.max(sx, 0.3), sy)
			end
			local L = j.leaks
			if L and cam then
				L.host.CFrame = cam.CFrame.Rotation + corePos
				L.halo.Color(WHITE:Lerp(col, 0.6))
				L.halo.Show(if j.popAt < 0 and L.n > 0 then L.alpha else 0)
				local face = if L.shy then L.host.CFrame:PointToObjectSpace(L.shy) else nil -- no ray lies over a face that is behind it
				for k, e in L.list do
					local on = k <= L.n and L.alpha > 0.02 and j.popAt < 0
					e.beam.Enabled = on
					if on then
						local a = e.a + (if calm then 0 else sin(0.7 * clock + k) * 0.1)
						local len = L.reach * (0.75 + (if calm then 0 else 0.25 * sin(9 * clock + 2 * k)))
						e.tip.Position = Vector3.new(cos(a), sin(a), 0) * len
						e.beam.Width1 = 3.6 * len * e.w
						local bright = L.alpha
						if face and face.Z < 1 then
							local off = math.abs((a - math.atan2(face.Y, face.X) + PI) % (2 * PI) - PI)
							bright *= smooth((off - 0.2) / 0.35)
						end
						e.beam.Color = ColorSequence.new(WHITE:Lerp(col, 0.6), col)
						e.beam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 - 0.95 * bright), NumberSequenceKeypoint.new(0.4, 1 - 0.5 * bright), NumberSequenceKeypoint.new(1, 1) })
					end
				end
			end
			local sp = j.sparks :: ParticleEmitter?
			if sp then
				sp.Color = ColorSequence.new(WHITE:Lerp(col, 0.4), col)
			end
			-- the ring under a hovered or picked cloud: white and pulsing, gold and tight once picked
			local ring = j.ring :: BasePart
			ring.CFrame = set * CFrame.new(j.place + Vector3.new(0, 0.06, 0))
			local dc = j.decal :: Decal?
			if dc then
				local show = if j.air == nil and j.landed and j.popAt < 0 then math.max(j.hoverK, if j.picked then 1 else 0) else 0
				dc.Color3 = if j.picked then GOLD else WHITE
				dc.Transparency = 1 - show * (if j.picked then 0.95 else 0.55 + 0.25 * sin(clock * 6))
				local w = j.art.wide * (if j.picked then 1.05 else 1.3)
				ring.Size = Vector3.new(w, 0.05, w)
			end
			-- a soft crackle now and then while they wait; quicker under the wind
			if awake and not calm and j.popAt < 0 and clock >= j.crackleAt then
				j.crackleAt = clock + 2.8 - 1.8 * pressure + 0.6 * ((i * 0.61 + clock) % 1)
				crackle(j, 0.14 + 0.22 * pressure + 0.2 * j.hoverK)
			end
		end
		stepAuras(dt, over, cam)
	end

	-- a cloud between the camera and whoever it looks at fades out of the way (WakeSets.Clear does the props)
	function C.Clear(eye: Vector3, points: { Vector3 }, dt: number)
		for _, j in clouds do
			if not j.model.Parent or j.air then
				continue
			end
			local centre = (j.model:GetPivot() * CFrame.new(0, j.art.tall * 0.5, 0)).Position
			local r = 0.5 * math.max(j.art.tall, j.art.wide)
			local hit = (eye - centre).Magnitude < r + 1.5
			for _, q in points do
				if hit then
					break
				end
				if (q - centre).Magnitude > r + 0.5 then
					local d = q - eye
					local u = math.clamp((centre - eye):Dot(d) / math.max(d:Dot(d), 1e-6), 0, 0.92)
					hit = (eye + d * u - centre).Magnitude < r
				end
			end
			j.camFade = clamp((j.camFade or 0) + (if hit then dt else -dt) * 6, 0, 0.8)
		end
	end

	function C.Destroy()
		conn:Disconnect()
		if hissOn then
			sfx("WindHiss", { Stop = true })
		end
		folder:Destroy()
	end

	return C
end

return M
