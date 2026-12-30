--!strict
-- HubAmbience (client; started by FlightClient.M.Start, Day 4): client-local hub effects, no server parts and no
-- per-frame script (ParticleEmitters only).
--   motes     slow star motes drifting over the whole plaza, shifting gold -> pink -> cyan over their life
--   stations  rising sparkles at the Wing Shop and Daily Chest in each station's own colour
--   pad       a ring of light streaks and stars rising round the Launch Pad, so the way to fly reads from the spawn
--   displays  (Day 5) the next three wing tiers the player can buy stand over the Wing Shop's display plinths: real
--             wing models at 0.36 size, client-only, rebuilt when the player's wing tier changes
-- Everything is off while the local player is away on a run. Settings.ReducedMotion keeps the slow motes only.
-- Day 8 (Flight/FXKit; each layer only once its vfx_* texture is uploaded, so nothing changes before): looping
-- vfx_twinkle_fb sparkles over the plaza; per station a themed layer (feathers drifting down over the Wing Shop, gold
-- glitter rising off the Daily Chest; the Training Shrine's rune circle went with the shrine on Day 15); round the pad
-- a vfx_shock_fb ring pulse lying on the deck and soft wisps rising off the ring's edge.
-- All of them are "motion" layers (off under ReducedMotion), still emitters only, no per-frame script.
-- Day 17: the stations stand in marble shrines across the back court (Hub.luau): their sparkles rise inside the shrine
-- (over the plinths / the chest) and the feathers fall in front of the Wing Shop's pediment; flames lick over the
-- temple's two roof braziers (the BrazierFlame parts).
-- Day 19 (LOCK_GUIDE section 2: halve the cyan glow round the Launch Pad so the pad, its chevrons and its sign read):
-- the pad's streaks, deck pulse and wisps emit about half as much light as before. The stations are open pavilions
-- beside the runway now (Hub.luau): their sparkles rise under the awning and the feathers fall onto it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local M = {}
M.Moving = {} :: { any } -- the props' moving pieces: Cine/TakeoffFilm fans the pad's wings open during a launch, when the loop in Start rests
-- What a film adds to their own motion (Cine/OpeningFilm's look round the hub): degrees by prop name (HubWingStand, ...), and
-- Lid = 0..1, how far the gift's lid is thrown up. Empty = nothing.
M.Act = {} :: { [string]: number }

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local T = FXKit.T
local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared", 5):WaitForChild("UI", 5):WaitForChild("UIAssetIds", 5) :: ModuleScript)
end)
local function sprite(name: string, fallback: string): string
	local id = if okIds and type(UIAssetIds) == "table" then (UIAssetIds :: any)[name] else nil
	return if type(id) == "string" then id else fallback
end
local STAR = sprite("vfx_star4", "rbxasset://textures/particles/sparkles_main.dds")
local SPARK = sprite("vfx_spark", "rbxasset://textures/particles/sparkles_main.dds")
local STREAK = sprite("vfx_streak", "rbxasset://textures/particles/sparkles_main.dds")
local GOLD = Color3.fromRGB(255, 204, 70)
local PINK = Color3.fromRGB(255, 110, 205)
local CYAN = Color3.fromRGB(70, 215, 255)
local MINT = Color3.fromRGB(120, 235, 150)
local STATIONS = {
	{ Key = "WingShop", Color = CYAN },
	{ Key = "DailyChest", Color = GOLD },
	{ Key = "SkyTree", Color = MINT }, -- Day 23: the upgrade tree beside the Wing Shop
	{ Key = "FrostStall", Color = Color3.fromRGB(150, 220, 255) }, -- Frostfall's sleigh: only while it stands there
}
local PAD_RING, PAD_POSTS = 11, 8

local DISPLAY_X = { -5.5, 0, 5.5 } -- the HubWingShop plinths, in the shop's own frame (plinth tops 2.3 over the floor)
local DISPLAY_SCALE = 0.36

type Fx = { e: ParticleEmitter, rate: number, motion: boolean }
local fx: { Fx } = {}
local State: any = nil

local function holder(name: string, size: Vector3, at: Vector3, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = size
	p.Position = at
	p.Parent = parent
	return p
end

local function emitter(parent: Instance, rate: number, motion: boolean, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.LightEmission = 0.45 -- the plaza is bright: mostly opaque colour, so the sprites do not wash out against it
	e.LightInfluence = 0
	e.Brightness = 1.6
	e.Rate = rate
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = parent
	table.insert(fx, { e = e, rate = rate, motion = motion })
	return e
end

local stall = false -- Frostfall's stand is in the world: the server takes it out while no season runs (EventServer)
local quiet = false -- a film plays: the plaza's own stars, which drift past its lens as big pink ones, are away
local function refresh()
	local fs = State and State.FlightState or "Hub"
	local inHub = fs == "Hub" or fs == "Aiming" or fs == "Timing"
	local still = State ~= nil and State.Settings.ReducedMotion == true
	for _, f in fx do
		f.e.Enabled = inHub and not (f.motion and still) and not (quiet and f.e.Parent.Name == "Motes") and (stall or f.e.Parent.Name ~= "Station_FrostStall")
	end
end
function M.Quiet(on: boolean) -- Cine/FlightFilm
	quiet = on
	refresh()
	for _, f in fx do
		if on and f.e.Parent.Name == "Motes" then
			f.e:Clear()
		end
	end
end

function M.Start(state: any)
	State = state
	local hub = WorldConfig.Hub
	local top = hub.TopY :: number
	local folder = Instance.new("Folder")
	folder.Name = "HubAmbience"
	folder.Parent = workspace
	local fade = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.2), NumberSequenceKeypoint.new(0.75, 0.3), NumberSequenceKeypoint.new(1, 1) })
	-- motes over the plaza
	local box = holder("Motes", Vector3.new(hub.FloorSize.X - 10, 24, hub.FloorSize.Z - 10), Vector3.new(hub.FloorCenter.X, top + 14, hub.FloorCenter.Z), folder)
	emitter(box, 48, false, {
		Texture = STAR,
		Shape = Enum.ParticleEmitterShape.Box,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, GOLD), ColorSequenceKeypoint.new(0.5, PINK), ColorSequenceKeypoint.new(1, CYAN) }),
		Lifetime = NumberRange.new(6, 9),
		Speed = NumberRange.new(0.3, 1.1),
		SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, 0.2, 0),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-25, 25),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(0.3, 1.3), NumberSequenceKeypoint.new(1, 0.3) }),
		Transparency = fade,
	})
	local TW = T.twinkle
	local BOOK = Enum.ParticleFlipbookLayout.Grid4x4
	local LOOP = Enum.ParticleFlipbookMode.Loop
	if TW then -- Day 8: looping four-point sparkles through the same volume, sizes varied
		emitter(box, 16, true, {
			Texture = TW,
			FlipbookLayout = BOOK,
			FlipbookMode = LOOP,
			FlipbookFramerate = NumberRange.new(8, 14),
			FlipbookStartRandom = true,
			Shape = Enum.ParticleEmitterShape.Box,
			ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
			Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)), ColorSequenceKeypoint.new(0.5, GOLD), ColorSequenceKeypoint.new(1, CYAN) }),
			Lifetime = NumberRange.new(3, 5),
			Speed = NumberRange.new(0.2, 0.8),
			SpreadAngle = Vector2.new(180, 180),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-20, 20),
			Size = FXKit.seq({ 0, 1.8, 1.4, 0 }, 0.4),
			Transparency = fade,
		})
	end
	-- station sparkles over each stand (its frame: WorldConfig.StationCFrame, as Hub.luau builds it)
	for _, s in STATIONS do
		local at = hub[s.Key]
		if typeof(at) == "Vector3" then
			local frame = WorldConfig.StationCFrame(s.Key)
			local p = holder("Station_" .. s.Key, Vector3.new(14, 0.2, 7), (frame * CFrame.new(0, 1.2, 3.5)).Position, folder) -- world axes: 14 along the stand, 7 deep (the stands face south, give or take StationTurn)
			emitter(p, 11, true, {
				Texture = SPARK,
				Color = ColorSequence.new(Color3.new(1, 1, 1), s.Color),
				Lifetime = NumberRange.new(2, 3.2),
				Speed = NumberRange.new(3, 5.5),
				EmissionDirection = Enum.NormalId.Top,
				SpreadAngle = Vector2.new(14, 14),
				Rotation = NumberRange.new(0, 360),
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(0.25, 1.6), NumberSequenceKeypoint.new(1, 0) }),
				Transparency = fade,
			})
			-- Day 8: each station's own layer
			if s.Key == "WingShop" and T.feather then -- feathers drift down over the shop, tumbling
				local sky = holder("Feathers_" .. s.Key, Vector3.new(18, 1, 9), (frame * CFrame.new(0, 19, 3)).Position, folder) -- over the awning, clear of the launch lane
				emitter(sky, 3, true, {
					Texture = T.feather,
					Shape = Enum.ParticleEmitterShape.Box,
					ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
					Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(200, 245, 255)),
					LightEmission = 0.2,
					LightInfluence = 0.5,
					Lifetime = NumberRange.new(5, 7),
					Speed = NumberRange.new(0.5, 1.5),
					EmissionDirection = Enum.NormalId.Bottom,
					SpreadAngle = Vector2.new(30, 30),
					Acceleration = Vector3.new(0.4, -0.9, 0),
					Drag = 0.6,
					Rotation = NumberRange.new(0, 360),
					RotSpeed = NumberRange.new(-70, 70),
					Size = FXKit.seq({ 1.3, 1.3 }, 0.3),
					Transparency = fade,
				})
			elseif s.Key == "DailyChest" and TW then -- gold glitter rising off the chest
				emitter(p, 6, true, {
					Texture = TW,
					FlipbookLayout = BOOK,
					FlipbookMode = LOOP,
					FlipbookFramerate = NumberRange.new(14, 20),
					FlipbookStartRandom = true,
					Color = ColorSequence.new(Color3.new(1, 1, 1), GOLD),
					Lifetime = NumberRange.new(1.4, 2.2),
					Speed = NumberRange.new(2, 4),
					EmissionDirection = Enum.NormalId.Top,
					SpreadAngle = Vector2.new(25, 25),
					Rotation = NumberRange.new(0, 360),
					Size = FXKit.seq({ 0, 1.4, 0 }, 0.3),
					Transparency = fade,
				})
			elseif s.Key == "SkyTree" and T.feather then -- Day 23: feather leaves fall from the tree's crown, green to violet
				local crown = holder("Leaves_" .. s.Key, Vector3.new(13, 1, 4), (frame * CFrame.new(0, 12, 5.6)).Position, folder)
				emitter(crown, 2, true, {
					Texture = T.feather,
					Shape = Enum.ParticleEmitterShape.Box,
					ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
					Color = ColorSequence.new(MINT, Color3.fromRGB(200, 150, 255)),
					LightEmission = 0.2,
					LightInfluence = 0.5,
					Lifetime = NumberRange.new(4, 5.5),
					Speed = NumberRange.new(0.4, 1.2),
					EmissionDirection = Enum.NormalId.Bottom,
					SpreadAngle = Vector2.new(35, 35),
					Acceleration = Vector3.new(0.3, -0.9, 0),
					Drag = 0.6,
					Rotation = NumberRange.new(0, 360),
					RotSpeed = NumberRange.new(-80, 80),
					Size = FXKit.seq({ 0.9, 0.9 }, 0.3),
					Transparency = fade,
				})
			end
		end
	end
	-- launch pad: a ring of rising light
	local pad = hub.LaunchPad :: Vector3
	local ring = holder("PadRing", Vector3.new(1, 1, 1), Vector3.new(pad.X, top + 0.6, pad.Z), folder)
	for i = 1, PAD_POSTS do
		local a = (i / PAD_POSTS) * math.pi * 2
		local at = Instance.new("Attachment")
		at.Position = Vector3.new(math.cos(a) * PAD_RING, 0, math.sin(a) * PAD_RING)
		at.Parent = ring
		emitter(at, 1.1, true, { -- Day 19: 2.2 -> 1.1
			Texture = STREAK,
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Color = ColorSequence.new(GOLD, CYAN),
			Lifetime = NumberRange.new(1.4, 2.2),
			Speed = NumberRange.new(12, 20),
			EmissionDirection = Enum.NormalId.Top,
			SpreadAngle = Vector2.new(2, 2),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 3.2), NumberSequenceKeypoint.new(1, 0.6) }),
			Transparency = fade,
		})
		emitter(at, 1.6, true, {
			Texture = STAR,
			Color = ColorSequence.new(Color3.new(1, 1, 1), GOLD),
			Lifetime = NumberRange.new(1.6, 2.6),
			Speed = NumberRange.new(4, 8),
			EmissionDirection = Enum.NormalId.Top,
			SpreadAngle = Vector2.new(10, 10),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-90, 90),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.3, 1.5), NumberSequenceKeypoint.new(1, 0) }),
			Transparency = fade,
		})
	end
	-- Day 8: a shock-ring pulse lying on the deck every ~1.5 s, and soft wisps rising off the ring's edge (a Disc
	-- emitter, ShapePartial 1 = the rim only)
	if T.shock then
		local deck = Instance.new("Attachment")
		deck.Position = Vector3.new(0, 1.2, 0) -- the pad deck (LaunchFlash's blast sits at TopY + 1.7)
		deck.Parent = ring
		emitter(deck, 0.65, true, {
			Texture = T.shock,
			FlipbookLayout = BOOK,
			FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
			Color = ColorSequence.new(CYAN, GOLD),
			LightEmission = 0.4, -- Day 19: 0.8 -> 0.4, and fainter below: this 25-stud pulse was most of the wash over the deck
			Lifetime = NumberRange.new(1.4),
			Speed = NumberRange.new(0.01),
			EmissionDirection = Enum.NormalId.Top,
			SpreadAngle = Vector2.zero,
			Size = NumberSequence.new((PAD_RING + 1.5) * 2),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.6, 0.75), NumberSequenceKeypoint.new(1, 1) }),
		})
	end
	if T.wisp then
		local rim = holder("PadRim", Vector3.new(PAD_RING * 2, 1, PAD_RING * 2), Vector3.new(pad.X, top + 1.7, pad.Z), folder)
		emitter(rim, 3.5, true, { -- Day 19: 7 -> 3.5
			Texture = T.wisp,
			Shape = Enum.ParticleEmitterShape.Disc,
			ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
			ShapePartial = 1,
			Color = ColorSequence.new(GOLD, CYAN),
			Lifetime = NumberRange.new(1.2, 1.8),
			Speed = NumberRange.new(6, 10),
			EmissionDirection = Enum.NormalId.Top,
			SpreadAngle = Vector2.new(4, 4),
			Size = FXKit.seq({ 1.5, 3.4, 1 }, 0.3),
			Transparency = fade,
		})
	end
	-- Day 17: fire in the temple's roof braziers (the hub model is Persistent, so it arrives whole)
	task.spawn(function()
		local hubModel = workspace:WaitForChild("HubIsland", 30)
		if not hubModel then
			return
		end
		for _, d in hubModel:GetDescendants() do
			if d:IsA("BasePart") and d.Name == "BrazierFlame" then
				local f = holder("BrazierFire", Vector3.new(1.4, 0.2, 1.4), d.Position, folder)
				emitter(f, 14, true, {
					Texture = T.flame or SPARK,
					FlipbookLayout = if T.flame then BOOK else Enum.ParticleFlipbookLayout.None,
					FlipbookMode = LOOP,
					FlipbookFramerate = NumberRange.new(14, 20),
					FlipbookStartRandom = true,
					Shape = Enum.ParticleEmitterShape.Box,
					Color = ColorSequence.new(Color3.fromRGB(255, 235, 140), Color3.fromRGB(255, 120, 40)),
					LightEmission = 0.8,
					Lifetime = NumberRange.new(0.5, 0.8),
					Speed = NumberRange.new(2.5, 4),
					EmissionDirection = Enum.NormalId.Top,
					SpreadAngle = Vector2.new(10, 10),
					Rotation = NumberRange.new(-15, 15),
					Size = FXKit.seq({ 1.6, 2.2, 0.6 }, 0.3),
					Transparency = FXKit.fade(0.1),
				})
			end
		end
		refresh()
	end)
	refresh()
	-- Day 5: wing tiers on show at the Wing Shop (only when the HubWingShop prop is installed: it has the plinths)
	local Players = game:GetService("Players")
	local lp = Players.LocalPlayer
	local okW, WingsConfig = pcall(function()
		return require(Config:WaitForChild("WingsConfig", 5) :: ModuleScript) :: any
	end)
	local shown = Instance.new("Folder")
	shown.Name = "WingDisplays"
	shown.Parent = folder
	local shownFrom = -1
	local function displays()
		local hubModel = workspace:FindFirstChild("HubIsland")
		local shop = hubModel and hubModel:FindFirstChild("WingShop")
		local wings = ReplicatedStorage:FindFirstChild("Assets") and (ReplicatedStorage :: any).Assets:FindFirstChild("Wings")
		if not (shop and shop:GetAttribute("Displays") == true and wings and okW and type(WingsConfig) == "table" and lp) then
			return
		end
		local list = WingsConfig.List
		local tier = math.clamp(tonumber(lp:GetAttribute("WingTier")) or 1, 1, #list)
		local from = math.clamp(tier + 1, 2, math.max(2, #list - 2))
		if from == shownFrom then
			return
		end
		shownFrom = from
		shown:ClearAllChildren()
		local cf = WorldConfig.StationCFrame("WingShop") -- the shop's frame (Hub.luau)
		for k, x in DISPLAY_X do
			local def = list[from + k - 1]
			local src = def and wings:FindFirstChild(def.Id)
			if src and src:IsA("Model") then
				local m = src:Clone()
				for _, d in m:GetDescendants() do
					if d:IsA("BasePart") then
						d.Anchored = true
						d.CanCollide, d.CanTouch, d.CanQuery, d.CastShadow = false, false, false, false
					elseif d:IsA("ParticleEmitter") and d.Name == "Thrust" then
						d.Enabled = false
					end
				end
				pcall(function()
					m:ScaleTo(DISPLAY_SCALE)
				end)
				-- the wings' back (what a player sees on an avatar) faces the visitor coming from the runway
				m:PivotTo(cf * CFrame.new(x, 5.4, 5.5) * CFrame.Angles(0, math.pi, 0))
				m.Name = def.Id
				m.Parent = shown
			end
		end
	end
	task.defer(displays)
	if lp then
		lp:GetAttributeChangedSignal("WingTier"):Connect(displays)
	end
	task.delay(4, displays) -- the hub or the wing templates may still be streaming in at start

	-- Day 20 (owner on the canvas, about the pad and the two stands: "Add animations for each of theses, the models
	-- themselves should have a animation"): the launch pad's wings beat slowly (harder while a launch is being aimed),
	-- the Wing Shop's mantling wings breathe, the Sky Gift's little wings flutter and its lid floats (Day 23: and the Sky
	-- Tree's side boughs sway). The pieces are the props' own objects (tools/art/hub_pad.py, hub_shops.py: <Prop>WingL /
	-- WingR, + Glow on the pad and the tree, HubGiftStandLid),
	-- moved client-side only; still under ReducedMotion and while away on a run.
	-- Radial: the pad's wing turns about a line square to the pad's radius through the wing's inner foot; otherwise
	-- about the fore-aft line through its inner edge. HingeY = the hinge height, share of the wing's height from its
	-- middle. Bias / Amp in degrees (+ lifts the tip), Hz the beat.
	-- Frostfall's sleigh stands with its side to the visitor, so its wings open to its two sides, and its snowman waves for a while and
	-- rests. These are named by the part itself, with the hinge At and the axis Turn in the prop's own space (tools/art/frost_props.py).
	local RIGS: { [string]: { Radial: boolean?, HingeY: number?, At: Vector3?, Turn: Vector3?, Amp: number, Bias: number, Hz: number, Rests: boolean? } } = {
		HubLaunchPad = { Radial = true, HingeY = -0.5, Amp = 6, Bias = 3, Hz = 0.35 },
		HubWingStand = { Radial = false, HingeY = 0.45, Amp = 2.5, Bias = 0, Hz = 0.22 },
		HubGiftStand = { Radial = false, HingeY = 0, Amp = 14, Bias = 6, Hz = 1.6 },
		HubSkyTree = { Radial = false, HingeY = -0.5, Amp = 2.2, Bias = 0, Hz = 0.18 }, -- Day 23: the side boughs sway from where they leave the trunk
		HubFrostSleighWingL = { At = Vector3.new(2.75, 3.3, 1.85), Turn = -Vector3.xAxis, Amp = 5, Bias = 5, Hz = 0.45 },
		HubFrostSleighWingR = { At = Vector3.new(2.75, 3.3, 4.95), Turn = Vector3.xAxis, Amp = 5, Bias = 5, Hz = 0.45 },
		HubFrostSleighArm = { At = Vector3.new(-3.64, 6.25, 3.12), Turn = Vector3.zAxis, Amp = 17, Bias = 0, Hz = 1.5, Rests = true },
	}
	local moving: { { Part: BasePart, Rest: CFrame, Hinge: Vector3, Axis: Vector3, Rig: any, Lid: boolean, Prop: string, Phase: number } } = M.Moving
	local seen: { [BasePart]: boolean } = {}
	local function track(part: Instance)
		if not part:IsA("BasePart") or seen[part] then
			return
		end
		local prop, side, glow = string.match(part.Name, "^(Hub%a-)(Wing[LR])(G?l?o?w?)$")
		local lid = part.Name == "HubGiftStandLid"
		local own = RIGS[part.Name] -- only a rig with an At names a part; the others' names are their whole stand's, too
		local rig = own and own.At and own or prop and RIGS[prop]
		local model = part.Parent
		if not ((rig or lid) and model and model:IsA("Model")) then
			return
		end
		local wing = if glow ~= "" and prop then model:FindFirstChild(prop .. side) else part -- a glow strip turns with its wing
		if not (wing and wing:IsA("BasePart")) then
			return
		end
		seen[part] = true
		local pivot = model:GetPivot()
		local c, sz = pivot:PointToObjectSpace(wing.Position), wing.Size
		local r = if rig and rig.Radial then Vector3.new(c.X, 0, c.Z).Unit else Vector3.new(math.sign(c.X), 0, 0)
		local reach = math.abs(r.X) * sz.X / 2 + math.abs(r.Z) * sz.Z / 2
		local hinge = rig and rig.At or c - r * reach + Vector3.new(0, (rig and rig.HingeY or 0) * sz.Y, 0)
		table.insert(moving, {
			Part = part, Rest = part.CFrame, Hinge = pivot * hinge, Axis = pivot:VectorToWorldSpace(rig and rig.Turn or r:Cross(Vector3.yAxis)),
			Rig = rig, Lid = lid, Prop = prop or "", Phase = if c.X < 0 then 0.15 else 0,
		})
	end
	task.spawn(function()
		local island = workspace:WaitForChild("HubIsland", 60)
		if not island then
			return
		end
		for _, d in island:GetDescendants() do
			track(d)
		end
		stall = island:FindFirstChild("FrostStall", true) ~= nil
		refresh()
		island.DescendantAdded:Connect(function(d)
			task.defer(track, d) -- its siblings (the wing a glow strip follows) may land in the same frame
			if d.Name == "FrostStall" then
				stall = true
				refresh()
			end
		end)
		island.DescendantRemoving:Connect(function(d) -- a stand that leaves with its season: at rest again, should it come back
			if d.Name == "FrostStall" then
				stall = false
				refresh()
			end
			if d:IsA("BasePart") and seen[d] then
				seen[d] = nil
				for i = #moving, 1, -1 do
					if moving[i].Part == d then
						d.CFrame = moving[i].Rest
						table.remove(moving, i)
					end
				end
			end
		end)
	end)
	-- The pad's hoops of cloud turn slowly, each the other way round than the one before it; while he aims FlightClient turns them
	local hoops: { { Part: BasePart, Mid: CFrame, Off: CFrame, Way: number } } = {}
	task.spawn(function()
		local island = workspace:WaitForChild("HubIsland", 60)
		local padModel = island and island:WaitForChild("LaunchPad", 60)
		for i, ringModel in if padModel then padModel:GetChildren() else {} do
			local light = if ringModel.Name == "BoostRing" then ringModel:FindFirstChild("Light") else nil
			for _, p in if light then ringModel:GetChildren() else {} do
				if p:IsA("BasePart") and light and light:IsA("BasePart") then
					table.insert(hoops, { Part = p, Mid = light.CFrame, Off = light.CFrame:ToObjectSpace(p.CFrame), Way = if i % 2 == 0 then 1 else -1 })
				end
			end
		end
	end)
	-- rays of light out of the present, and dust of gold in them (tools/art/hub_shops.py HubGiftStand: its rim is 6.5 over the floor)
	local gift = WorldConfig.StationCFrame("DailyChest")
	for i, ray in { { -2.4, 2.4, 1.7, 0.45 }, { 0.2, 2.2, 2.3, 0.35 }, { 2.5, 2.6, 1.6, 0.5 }, { 3.5, 4.8, 1.5, 0.55 }, { -3.5, 4.6, 1.5, 0.55 } } do
		local spot = holder("GiftRay", Vector3.new(0.2, 0.2, 0.2), gift * Vector3.new(ray[1], 6.6, ray[2]), folder)
		local from, to = Instance.new("Attachment"), Instance.new("Attachment")
		to.Position = gift:VectorToWorldSpace(Vector3.new(ray[1] * 0.28, 2.3, -1.6 + 0.3 * ray[2]))
		from.Parent, to.Parent = spot, spot
		local b = Instance.new("Beam")
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = FXKit.T.beamSoft or "", Enum.TextureMode.Stretch, 1, 0.12 * (if i % 2 == 0 then 1 else -1)
		b.Color, b.LightEmission, b.LightInfluence, b.FaceCamera = ColorSequence.new(Color3.fromRGB(255, 246, 190), GOLD), 0.6, 0, true
		b.Width0, b.Width1, b.Segments = ray[3], ray[3] * 1.8, 1
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, ray[4]), NumberSequenceKeypoint.new(0.45, ray[4] + 0.2), NumberSequenceKeypoint.new(1, 1) })
		b.Attachment0, b.Attachment1, b.Parent = from, to, spot
	end
	-- The far end of what one sees over the balustrade (2026-12-30). The water under the rainbow gate runs: ribbons of light that slide down over it, spray at its foot.
	-- And behind the first rainbows of section 2 stands a sky with clouds, its edges in the walls beside them: on a phone's graphics level nothing farther than
	-- about 900 studs is drawn, so one saw a flat turquoise hole there with some dark storm clouds in it. Only while the camera is near the hub: a flight goes through it.
	local CM = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath")) :: any
	local zones = (require(Config:WaitForChild("ZonesConfig")) :: any).List
	local gate: CFrame = CM.frameAt(zones[1].EndS) -- +Z is toward the hub; the falls' places: tools/art/section_walls.py ValleyCliff through gate_walls.py's grid
	local water = holder("Falls", Vector3.new(110, 8, 24), Vector3.zero, folder)
	water.CFrame = gate * CFrame.new(0, -196, 64)
	for i, w in { { -46, 24 }, { -23, 25 }, { 0, 26 }, { 23, 25 }, { 46, 24 }, { -17, 26, true }, { 17, 26, true } } do
		local from, to = Instance.new("Attachment"), Instance.new("Attachment")
		from.Parent, to.Parent = water, water
		local high = w[3] == true -- the upper fall, over the gate
		from.WorldCFrame = gate * CFrame.new(w[1], if high then 286 else -88, if high then 25 else 20) * CFrame.Angles(0, if high then 0 else -math.pi / 2, if high then -math.pi / 2 else 0)
		to.WorldCFrame = gate * CFrame.new(w[1], if high then 92 else -200, if high then 25 else 51) * CFrame.Angles(0, 0, -math.pi / 2)
		local b = Instance.new("Beam")
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = sprite("aura_ribbon", ""), Enum.TextureMode.Wrap, 64 + 9 * (i % 3), 0.5 + 0.11 * (i % 3)
		b.Color, b.LightEmission, b.LightInfluence, b.FaceCamera = ColorSequence.new(Color3.fromRGB(236, 250, 255), Color3.fromRGB(190, 232, 255)), 0.35, 0, true
		b.Width0, b.Width1, b.Segments = w[2], w[2], if high then 1 else 8
		b.CurveSize0, b.CurveSize1 = if high then 0 else 20, if high then 0 else 60
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.35), NumberSequenceKeypoint.new(0.85, 0.3), NumberSequenceKeypoint.new(1, 1) })
		b.Attachment0, b.Attachment1, b.Parent = from, to, water
	end
	if T.smoke then
		emitter(water, 5, true, {
			Texture = T.smoke, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, LightEmission = 0.1, Brightness = 1,
			Color = ColorSequence.new(Color3.fromRGB(240, 250, 255)), Lifetime = NumberRange.new(3, 4.5), Speed = NumberRange.new(3, 7), SpreadAngle = Vector2.new(35, 35),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-12, 12),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 16), NumberSequenceKeypoint.new(1, 36) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.45), NumberSequenceKeypoint.new(1, 1) }),
		})
	end
	local sky = holder("SkyInTheGate", Vector3.new(500, 332, 0.2), Vector3.zero, folder)
	sky.CFrame = CM.frameAt(zones[2].StartS + 230) * CFrame.new(0, 10, 0)
	local picture = Instance.new("Decal")
	picture.Face, picture.Texture, picture.Parent = Enum.NormalId.Back, sprite("tree_sky", ""), sky
	task.spawn(function()
		local hid = 0
		while true do
			local cam = workspace.CurrentCamera
			local near = cam ~= nil and cam.CFrame.Position.Z > -260
			picture.Transparency = if near then 0 else 1
			-- the first storm clouds of the flights hang before it as dark lumps: they are there from the start of a flight on
			local want = if near and (State == nil or State.FlightState == "Hub") then 1 else 0
			local storms = workspace:FindFirstChild("SkyCorridor") and workspace.SkyCorridor:FindFirstChild("StormClouds")
			for i = 1, if storms and want ~= hid then 6 else 0 do
				for _, p in if storms:FindFirstChild("C" .. i) then storms["C" .. i]:GetDescendants() else {} do
					if p:IsA("BasePart") then
						p.LocalTransparencyModifier = want
					end
				end
			end
			hid = if storms and storms:FindFirstChild("C6") then want else hid
			task.wait(0.25)
		end
	end)
	local resting = true
	local parts, cfs = {}, {}
	game:GetService("RunService").RenderStepped:Connect(function()
		local fs = State and State.FlightState or "Hub"
		local aiming = fs == "Aiming" or fs == "Timing"
		local live = (fs == "Hub" or aiming) and not (State ~= nil and State.Settings.ReducedMotion == true)
		if #moving == 0 or (not live and resting) then
			return
		end
		table.clear(parts)
		table.clear(cfs)
		local t = os.clock()
		if live and not aiming then
			for _, h in hoops do
				table.insert(parts, h.Part)
				table.insert(cfs, h.Mid * CFrame.Angles(0, 0, h.Way * t * 0.22) * h.Off)
			end
		end
		for _, m in moving do
			local cf = m.Rest
			if live and m.Lid then
				local up = M.Act.Lid or 0
				cf = m.Rest * CFrame.new(0, 0.28 * math.sin(t * 2.4) + 3.4 * up, 0) * CFrame.Angles(math.rad(2.5 * math.sin(t * 1.9 + 0.6)), 1.1 * up, 0.28 * up)
			elseif live and m.Rig then
				local rig = m.Rig
				local amp = if aiming and rig.Radial then rig.Amp * 2.2 elseif rig.Rests then rig.Amp * math.clamp(2 * math.sin(t * 0.9), 0, 1) else rig.Amp
				local deg = rig.Bias + amp * math.sin((t * rig.Hz + m.Phase) * 2 * math.pi) + (M.Act[m.Prop] or 0)
				cf = CFrame.new(m.Hinge) * CFrame.fromAxisAngle(m.Axis, math.rad(deg)) * CFrame.new(-m.Hinge) * m.Rest
			end
			table.insert(parts, m.Part)
			table.insert(cfs, cf)
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		resting = not live
	end)
	if state and state.Signals then
		if state.Signals.FlightStateChanged then
			state.Signals.FlightStateChanged:Connect(refresh)
		end
		if state.Signals.SettingsChanged then
			state.Signals.SettingsChanged:Connect(refresh)
		end
	end
end

return M
