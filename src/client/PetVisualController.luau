--!strict
-- PetVisualController (S4, Wave 1; API frozen in docs/CONTRACTS.md section 8).
--   BuildPetModel(speciesId, scale, mutMod, noAura?) -> Model   clone of Assets.Pets.<Id> or Pets/Fallback; Root at the
--       bottom centre, faces -Z, Model:ScaleTo(scale), mutation tint + aura (<= 8 particles/s; noAura for ViewportFrames)
--   BuildWingModel(tier) -> Model                               clone of Assets.Wings.<WingId> or fallback; attribute
--       AttachCFrame (relative to UpperTorso/Torso); parts anchored (unanchor before welding to a character)
--   SpawnRevealPets(rolledPets, landingCFrame) -> {Model}       arc on the camera side, pop-in 0 -> 1.15 -> 1, then each
--       pet's PlayRarityVFX. Cleared on Signals.RevealFinished, on FlightState "Hub", or after 70 s.
--   PlayRarityVFX(model, rarity, view?), PlayRevealBurst(position, rarity), MoveRevealPet(model, cf, raw?) -> old base
--   CreateViewportPreview(vf, speciesId, scale?, mutMod?) / CreateWingPreview(vf, tier) -> cleanup()
--   PetPicture(vf, id, mutMod?, dark?, foot?) -> boolean   the pet as a picture in place of its model (Pets/PetPicture); false = there is none
--   Fetch(speciesId)                          its meshes, for a pet that may be picked in a moment
--   SwapPet(old?, new)                        the pet in the viewport new takes the place of the one in old, with no empty moment between them
--   RegisterTile(vf, alive?)                  a still pet in a grid that comes alive now and then; alive = always ("hello": it drops in and greets)
--   CardPet(vf, every, paint?) -> cleanup()   the pet that stands in vf already lives there as in the world (no window uses it since UI/EggCard has pictures)
-- Runtime: a follower for every player with EquippedPetSpecies (local every frame, others <= 30 Hz within 150 studs;
-- flying species hover, ground species walk and run; the local pet trails the player during flight) and the pen pets from
-- workspace.Plots.Plot_<i>.Pedestal_<k> attributes (Day 10: they walk round the plot, see Pets/PenWalk).
-- Day 10: legs, gaits, sitting, flying and the wake-up poses are Pets/PetGait; every rig has an Actor (rig.gait).
-- 2026-12-27: a creature's signature move (rig.move, Pets/CreatureMoves) plays now and then, when it is tapped and at its reveal.
-- All pet parts are anchored and moved with one workspace:BulkMoveTo per frame inside a PerfStats-wrapped Heartbeat.
-- Day 7: StepReveal(dt) lets CutsceneClient step the reveal pets from its render step while a reveal plays (same frame
-- as the rider and the camera); SpawnAerialPet opts Grow = false and Ridden = true serve the hero mount.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local UserInputService = game:GetService("UserInputService")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript)
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript)
local PetsDir = script.Parent:WaitForChild("Pets", 10) :: Instance
local Fallback = require(PetsDir:WaitForChild("Fallback", 10) :: ModuleScript)
local PetVFX = require(PetsDir:WaitForChild("PetVFX", 10) :: ModuleScript)
local TierAura = require(PetsDir:WaitForChild("TierAura", 10) :: ModuleScript)
-- Day 8: per-species personality (idle layer, tricks, aura) for followers and pedestal pets; see Pets/PetStyles
local PetStyles = require(PetsDir:WaitForChild("PetStyles", 10) :: ModuleScript)
local PetGait = require(PetsDir:WaitForChild("PetGait", 10) :: ModuleScript)
local PetBody = require(PetsDir:WaitForChild("PetBody", 10) :: ModuleScript)
local CreatureMoves = require(PetsDir:WaitForChild("CreatureMoves", 10) :: ModuleScript) -- each creature's signature move and effect
local PenWalk = require(PetsDir:WaitForChild("PenWalk", 10) :: ModuleScript)
-- Day 21 (qa/canvas/15-pet-animations): the life layer (lids, springs, family verbs) and its menu and pen directors
local PetLife = require(PetsDir:WaitForChild("PetLife", 10) :: ModuleScript)
local PetMenuLife = require(PetsDir:WaitForChild("PetMenuLife", 10) :: ModuleScript)
local PetPicture = require(PetsDir:WaitForChild("PetPicture", 10) :: ModuleScript) :: any
local PetPenLife = require(PetsDir:WaitForChild("PetPenLife", 10) :: ModuleScript)
local PetEyes = require(PetsDir:WaitForChild("PetEyes", 10) :: ModuleScript)
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript)
local FXKit = require((script.Parent :: Instance):WaitForChild("Flight", 10):WaitForChild("FXKit", 10) :: ModuleScript) :: any

-- moving: index -> hinge (pivot space), the part's offset from that hinge, kind and side (v3 voxel pets carry WingL /
-- WingR / Tail as their own parts; poseRig flutters the wings in short bursts and sways the tail)
type Moving = { hinge: CFrame, rel: CFrame, tail: boolean, side: number }
-- Day 3 stud-blocky pets: every part names a Motion and a JointParent and carries a "Joint" attachment at its hinge
-- (tools/beasts_install.py); joints are posed parent-first so a head nod carries its face, glow and jaw with it
type Joint = { i: number, parent: number?, p: Vector3, q: CFrame?, motion: string, side: number, k: number, role: number, lag: number, flat: boolean?, on: number? } -- on = which bone of its parent carries it; flat = the first piece of a body on the ground; q = back from p; lag = seconds behind its parent (the pieces of a neck or a tail sway one after the other)
type Rig = {
	model: Model,
	parts: { BasePart },
	offsets: { CFrame },
	moving: { [number]: Moving },
	phase: number,
	joints: { Joint },
	deltas: { [number]: CFrame },
	h: number,
	gait: PetGait.Actor,
	bones: { [number]: any }, -- the joints inside its wings and tail, part by part (PetBody.Bones)
	body: any, bodyAt: number, open: boolean?, every: number?, -- its Pets/PetBody and when that was last asked; open = shown with its wings spread; every = seconds between two askings
	eyes: any, blind: boolean?, -- its Pets/PetEyes; blind = they rest: another player's in Performance Mode
	root: number, -- index of the Root part: it keeps the pet's place on the ground and takes no body offset
	sizes: { Vector3 }?, -- a pet without legs: its parts' sizes, for the squash
	move: any, -- its signature move (a CreatureMoves handle), nil for a pet without one
	show: any, -- the two rarest in a pen: a longer and larger one of their own (PetPenLife's act "glory")
	style: any, -- Day 8: a PetStyles handle (nil for viewports; reveal pets only after M.PlayPetTrick); poseRig adds its accents
	-- Day 21: PetLife.Map's joint entries, lids, family and board scale (filled on the first life pose); lidV / lidOn / scaled
	-- remember what poseLife last wrote, so sizes and transparency are only written when they change
	life: any, lids: any, fam: any, k: any, LH: any, bodyI: any, tail2: any, size0: any, lidV: any, lidOn: any, scaled: any, sv: any,
}
type Follower = {
	player: Player,
	rig: Rig?,
	flying: boolean, still: number?, was: Vector3?, head: number?, -- how long its player has been standing; where he was a frame ago in the air, and his way there
	scale: number,
	hx: number, -- half width / half length of the built model, so Giant and Colossal pets stand clear of the player
	hz: number,
	big: number, side: number, lift: number, -- 0..1 for a tall one; how far beside its player it goes; how high it flies there
	hand: number, -- 1: at his right hand, -1: at his left (tall ones only)
	clear: number, glass: boolean?, faded: boolean?, -- as in Display
	pos: Vector3,
	vel: Vector3,
	rel: Vector3,
	relVel: Vector3,
	rot: CFrame,
	yaw: number,
	acc: number,
	every: number, -- seconds between two steps
	snap: boolean,
	wasFlight: boolean,
	token: number,
	conns: { RBXScriptConnection },
}
-- 2026-12-27: a creature is 20 to 60 parts, and each is a draw call. Where they can no longer be told apart its far twin stands in: one
-- mesh of 2,500 triangles and one for what glows (Assets.PetsFar, tools/art/beast_far.py)
type Twin = { model: Model, parts: { BasePart }, offs: { CFrame }, bones: { any }, shut: Twin? } -- bones = its legs, wings and tail; shut = its other set of parts: wings closed, or open
type Display = {
	rig: Rig, plot: number, walk: PenWalk.Walk,
	frame: CFrame, -- plot-local to world, on the slab
	alt: number, -- flying height
	last: number, n: number, walked: number,
	x: number, z: number, -- where it is, the push included
	gx: number, gz: number, -- half the ground it covers across and along the pen, as it is turned
	px: number, pz: number, -- the push that keeps pets apart
	over: number, -- until then it walks over to a new place and may turn as it likes
	key: string, -- what it was built from
	up: number, top: number, -- how high its feet are now; its height with its name sign, from the grass
	sp: number, away: number, -- how fast it really goes; how far its act has taken it off its walk (0..1)
	clear: number, glass: boolean?, -- how much of it is drawn; whether it stands before its player's own camera
	yaw: number, dist: number, near: boolean, turnBy: number,
	ped: BasePart, ghost: boolean?, -- Day 16: hidden from its owner between the training camera and the pinwheel
	-- Day 21: the life layer (PetPenLife: d.life the actor, d.pl its pen state), made the first time the pet is near
	species: string, rarity: string, life: any, pl: any, place: CFrame?, seen: boolean?, lifeOn: boolean?, faded: boolean?,
	thin: number, -- 0..1: how far it is faded out, in a crowded far pen in Performance Mode (low)
	scale: number, mut: string,
	legs: boolean, twin: Twin?, far: number, -- 0..1: how far its far twin has taken its place
}
type Pop = { model: Model, final: number, t: number, rarity: string, vfx: boolean, rig: Rig?, base: CFrame, phase: number, hold: number?, view: Vector3?, dur: number, swoop: boolean, grow: boolean, ridden: boolean,
	-- Day 9: a pet that stands on the ground (opts.Walk): the studs it has walked, whether it walks now, its shadow blob
	walk: boolean, dist: number, was: number, moving: boolean, blob: BasePart?, groundY: number,
	shade: Decal?, wide: number?, drawn: number?, unseen: boolean?, -- the blob's soft picture, its width in studs, how much of it shows; SetRevealAir: none at all
	-- Day 10: a walk the pet does by itself (RevealWalkTo), the point its head follows
	go: { from: Vector3, to: Vector3, t: number, dur: number, d: number, face: Vector3?, keep: boolean }?, look: Vector3?, yaw: number, turn: boolean? }
type Preview = { vf: ViewportFrame, cam: Camera, centre: Vector3, dist: number, yaw: number, stop: () -> (),
	menu: any, rig: Rig?, actor: any, mut: string?, leaving: boolean? } -- Day 21: a pet preview's life (PetMenuLife) instead of the turntable; leaving: another takes its place (SwapPet)

local M = {}

local WHITE = Color3.new(1, 1, 1)
local WING_SIZE = 7 -- expected largest dimension (studs) of a pair of wings at scale 1; guards against unit mistakes
local OTHER_STEP, FAR_STEP, FAR = 1 / 30, 1 / 15, 75 -- FAR_STEP: farther than FAR in Performance Mode
local OTHER_RANGE = 150
local PEN = WorldConfig.Pen
local TOUCH = game:GetService("UserInputService").TouchEnabled
local KEEN = PetsConfig.Likened({ Secret = true, Ascended = true, Primordial = true }) -- aware of the player: posed out to PEN_MID
local PEN_RANGE, PEN_MID, PEN_NEAR, PEN_NEAR_MAX = 160, 90, 45, if TOUCH then 6 else 12 -- studs; the nearest pets go first (PEN_LIFE)
local PEN_PARTS = if TOUCH then 110 else 220 -- part writes a frame for the others
local PEN_LIFE = if TOUCH then 3 else 6 -- (4 and 8 until the walk of 2026-12-27, which costs a little more a pet) Day 21 (PERF board): the nearest this many get the full life layer, the rest of the near ones its cheap layer
local THIN, FIRST = 100, 4 -- Performance Mode: farther than THIN studs only the FIRST pets of another player's pen are drawn
local STYLE_NEAR = 60 -- Day 8: PetStyles LOD: full layer, tricks and aura nearer than this; half layer out to the range
local RAINBOW_STEP = 1 / 15
local rainbowNext = 0
local PREVIEW_PITCH = math.rad(-12)
local FLIGHT_STATES = { Launching = true, Flying = true, Diving = true }
local DEFAULT_ATTACH = CFrame.new(0, 0.25, 0.6)

local ctx: any = nil
local LocalPlayer: Player? = nil
local followFolder: Folder? = nil
local pedFolder: Folder? = nil
local farFolder: Folder? = nil
local revealFolder: Folder? = nil

local followers: { [Player]: Follower } = {}
local displays: { [BasePart]: Display } = {}
local displayList: { Display } = {}
local pedestalConns: { [BasePart]: { RBXScriptConnection } } = {}
local pops: { Pop } = {}
local revealModels: { Model } = {}
local revealToken = 0
local revealStarted = 0
-- Day 7: while a reveal plays, CutsceneClient steps the reveal pets from its own render step (StepReveal), in the same
-- frame as the rider and the camera; Heartbeat leaves them alone until this time has passed
local revealDrivenUntil = 0
-- Day 8: a reveal pet gets a PetStyles handle only when something asks it for a trick (M.PlayPetTrick), opt-in
local popStyles: { [Model]: any } = {}
local previews: { Preview } = {}
-- Day 21 (PERF board v1-06): grid tiles that may come alive (the hovered one, and two in turn for 3 s each; one on a phone)
type Tile = { vf: ViewportFrame, hover: boolean, alive: string?, greets: number?, untilT: number, offT: number?, model: Model?, pivot: CFrame, rig: Rig?, actor: any, menu: any }
local tiles: { [ViewportFrame]: Tile } = {}
local tileOrder: { ViewportFrame } = {}
local rr = 0
local moveParts: { BasePart } = {}
local moveCFs: { CFrame } = {}

-- helpers ----------------------------------------------------------------------------------------------------------

-- Performance Mode: all pets keep their look and their acts; what is far moves in fewer steps, and fewer wear a mutation's outline
local function low(): boolean
	return ctx ~= nil and ctx.State.Settings.LowEffects == true
end

local function asset(kind: string, name: string): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = if assets then assets:FindFirstChild(kind) else nil
	return if folder then folder:FindFirstChild(name) else nil
end

-- Model:ScaleTo, then put primitive SpecialMeshes back to Scale 1 (they already follow Part.Size; harmless if ScaleTo
-- left them alone).
local function scaleModel(model: Model, s: number)
	s = math.max(0.01, s)
	if math.abs(model:GetScale() - s) < 1e-4 then
		return
	end
	model:ScaleTo(s)
	for _, d in model:GetDescendants() do
		if d:IsA("SpecialMesh") and d.MeshType ~= Enum.MeshType.FileMesh then
			d.Scale = Vector3.one
		end
	end
end

-- Clone an inserted asset into a display Model: anchored, no collision/query/touch, MeshParts white SmoothPlastic
-- (the Blender meshes carry vertex colours, which multiply with Color), joints removed, PrimaryPart "Root" at the
-- bottom centre (grounded) or the box centre (mid-air).
local function prepAsset(src: Instance, grounded: boolean): Model
	local model: Model
	local keepLook = src:GetAttribute("KeepLook") == true -- Day 2 wings / sculpted pets: own materials and tints
	if src:IsA("Model") then
		model = src:Clone()
	else
		model = Instance.new("Model")
		model.Name = src.Name
		src:Clone().Parent = model
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.Massless = true
			if d:IsA("MeshPart") and not keepLook and d:GetAttribute("Kind") ~= "glow" then
				d.Color = WHITE
				d.Material = Enum.Material.SmoothPlastic
			end
		elseif d:IsA("JointInstance") or d:IsA("WeldConstraint") then
			d:Destroy()
		end
	end
	local root = model:FindFirstChild("Root")
	if not (root and root:IsA("BasePart")) then
		local cf, size = model:GetBoundingBox()
		local p = Instance.new("Part")
		p.Name = "Root"
		p.Size = Vector3.new(0.2, 0.2, 0.2)
		p.Transparency = 1
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.CFrame = if grounded then cf * CFrame.new(0, -size.Y / 2, 0) else cf
		p.Parent = model
		root = p
	end
	model.PrimaryPart = root :: BasePart
	return model
end

-- factor that brings an asset's largest dimension near `expected` when it is off by more than 3x (wrong units)
local function unitFix(model: Model, expected: number): number
	local _, size = model:GetBoundingBox()
	local m = math.max(size.X, size.Y, size.Z)
	if m <= 0 or (m < expected * 3 and m > expected / 3) then
		return 1
	end
	return expected / m
end

local function largestPart(model: Model): BasePart?
	local best: BasePart? = nil
	local bestV = -1
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "Root" then
			local v = d.Size.X * d.Size.Y * d.Size.Z
			if v > bestV then
				best, bestV = d, v
			end
		end
	end
	return best
end

-- Per-modifier look (2026-12-27, owner: "its all the same color / shade so the 3D look and the facial structure is hard to
-- view"): a pet with a modifier wears the grey copy of its meshes (Assets.PetsGrey, tools/art/petlight.py), whose greys hold the
-- light and shade of every form, and Part.Color colours them: any pet becomes clean gold or ruby with its shape kept, in the
-- world and in ViewportFrames. A thin Highlight fill adds a glow and its line the edge (world only: it does not draw in previews).
-- tint = Part.Color (nil = the modifier's colour, mul of the way from white), fill = the Highlight's FillTransparency, fillColor
-- and outline its colours (nil = the modifier's), own = it keeps the pet's own colours.
-- rainbow = saturation of a hue that cycles over body and fill (Rainbow; Day 13: Diamond's faint fire). hues = that hue
-- goes to and fro between these two instead, and in the world only over the fill: the body keeps its tint (Borealis).
type MutStyle = { fill: number, mul: number, fillColor: Color3?, tint: Color3?, outline: Color3?, material: Enum.Material?, rainbow: number?, hues: NumberRange?, own: boolean? }
local MUT_STYLE: { [string]: MutStyle } = {
	Golden = { fill = 0.8, mul = 1, fillColor = Color3.fromRGB(255, 206, 60), tint = Color3.fromRGB(255, 182, 28), outline = Color3.fromRGB(255, 240, 160), material = Enum.Material.Foil },
	-- Day 13 gems. Glass shines only on the pale Diamond: on the large planes of the creatures it washed red and green out
	Emerald = { fill = 0.84, mul = 1, fillColor = Color3.fromRGB(130, 255, 140), tint = Color3.fromRGB(28, 214, 92), outline = Color3.fromRGB(150, 255, 190) },
	Ruby = { fill = 0.84, mul = 1, fillColor = Color3.fromRGB(255, 110, 90), tint = Color3.fromRGB(244, 26, 52), outline = Color3.fromRGB(255, 110, 130) },
	Diamond = { fill = 0.82, mul = 0.5, outline = Color3.fromRGB(215, 248, 255), material = Enum.Material.Glass, rainbow = 0.2 },
	Rainbow = { fill = 0.8, mul = 0.8, outline = WHITE, rainbow = 0.7 },
	Cosmic = { fill = 0.86, mul = 1, fillColor = Color3.fromRGB(150, 120, 255), tint = Color3.fromRGB(92, 76, 206), outline = Color3.fromRGB(140, 225, 255) },
	Solar = { fill = 0.8, mul = 1, fillColor = Color3.fromRGB(255, 200, 80), tint = Color3.fromRGB(255, 140, 36), outline = Color3.fromRGB(255, 214, 120) },
	Storm = { fill = 0.82, mul = 1, fillColor = Color3.fromRGB(190, 250, 255), tint = Color3.fromRGB(62, 200, 255) },
	Eclipse = { fill = 0.84, mul = 1, fillColor = Color3.fromRGB(200, 90, 255), tint = Color3.fromRGB(142, 72, 226) },
	-- Frostfall's three (2026-12-24): powdered with snow, clear blue ice, the northern lights
	Flurry = { fill = 0.6, mul = 0, fillColor = Color3.fromRGB(214, 229, 255), outline = Color3.fromRGB(150, 188, 255), material = Enum.Material.Snow, own = true },
	Blizzard = { fill = 0.82, mul = 1, fillColor = Color3.fromRGB(170, 220, 255), tint = Color3.fromRGB(92, 172, 255), outline = Color3.fromRGB(206, 240, 255), material = Enum.Material.Ice },
	Borealis = { fill = 0.7, mul = 0.6, tint = Color3.fromRGB(130, 255, 205), outline = Color3.fromRGB(150, 255, 214), rainbow = 0.68, hues = NumberRange.new(0.4, 0.78) },
}
local MUT_DEFAULT: MutStyle = { fill = 0.8, mul = 0.8 }
-- Roblox shows 31 Highlights at a time, the switched-off ones counted (CorridorVFX uses some). With the mutation odds of
-- 2026-12-23 a full server has more mutated pets than that: the nearest to the camera wear theirs, the others the colour alone
local function glowCap(): number
	return if low() then 8 else 24
end
type Glow = { h: Highlight, model: Model, at: BasePart, on: boolean, far: number }
local glows: { Glow } = {}
local glowNext = 0
type Rainbow = { parts: { BasePart }, h: Highlight?, pic: any, sat: number, mul: number, hues: NumberRange? }
local rainbows: { Rainbow } = {}

local function stepGlows(now: number, eye: Vector3)
	if now < glowNext then
		return
	end
	glowNext = now + 0.5
	for i = #glows, 1, -1 do
		local g = glows[i]
		if g.at.Parent == nil then -- the pet is gone
			g.h:Destroy()
			table.remove(glows, i)
		else
			g.far = (g.at.Position - eye).Magnitude * (if g.on then 0.8 else 1) -- two pets side by side do not take turns
		end
	end
	local cap = glowCap()
	if #glows > cap then
		table.sort(glows, function(a, b)
			return a.far < b.far
		end)
	end
	for i, g in glows do
		local on = i <= cap
		if on ~= g.on then
			g.on, g.h.Parent = on, if on then g.model else nil
		end
	end
end

local function applyMutation(model: Model, mut: string, isAsset: boolean, scale: number, aura: boolean)
	local def = PetsConfig.Mutations[mut]
	if mut == "None" or not def then
		return
	end
	local st = MUT_STYLE[mut] or MUT_DEFAULT
	-- a Highlight for world pets only: it does not draw inside ViewportFrames
	local tint, on = st.tint or WHITE:Lerp(def.Color, st.mul), aura and #glows < glowCap()
	local tinted: { BasePart } = {}
	local grey = if st.own then nil else asset("PetsGrey", model.Name)
	-- the mottling of a blocky pet is its TextureID, which has to go as well: it comes back as a skin that lets Color through. A skin hides a material, so not on glass and snow
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local skin = if st.material == Enum.Material.Glass or st.material == Enum.Material.Snow then nil else assets and assets:FindFirstChild("PetsSkin")
	for _, d in model:GetDescendants() do
		local kind = d:GetAttribute("Kind")
		if d:IsA("BasePart") and d.Name ~= "Root" and kind ~= "face" and kind ~= "glow" then -- eyes and Neon trims stay legible
			if isAsset and d:IsA("MeshPart") then
				-- Day 4: the stud tile is a TextureID, and a TextureID hides Part.Color: a mutated pet drops the tile so the
				-- tint multiplies its vertex colours as before (it reads as the polished variant)
				if skin and d.TextureID == skin:GetAttribute("For") then
					skin:Clone().Parent = d
				end
				local shape = grey and grey:FindFirstChild(d.Name)
				if shape then
					d:ApplyMesh(shape :: MeshPart)
				end
				d.TextureID = ""
				d.Color = tint
				if st.material then
					d.Material = st.material
				end
				table.insert(tinted, d)
			elseif d:GetAttribute("Role") == "Accent" then
				d.Color = def.Color
			end
		end
	end
	local h: Highlight? = nil
	if aura then
		local hl = Instance.new("Highlight")
		hl.FillColor = st.fillColor or def.Color
		hl.FillTransparency = st.fill
		hl.OutlineColor = st.outline or def.Color
		hl.OutlineTransparency = 0.3
		hl.DepthMode = Enum.HighlightDepthMode.Occluded
		if isAsset and (grey or model:FindFirstChild("HeadFace", true)) then
			-- stud pets: the fill covers the body parts only, so the face and glows keep their own colours
			local group = Instance.new("Model")
			group.Name = "TintGroup"
			for _, part in tinted do
				-- Day 21: the hidden eyelids stay out of the group. Studio skips Transparency 1 parts in a Highlight, but
				-- DevForum reports the client filling them, which would paint the fill over the open eyes; lids keep the tint
				if part:GetAttribute("Kind") ~= "lid" then
					part.Parent = group
				end
			end
			group.Parent = model
			hl.Adornee = group
		end
		hl.Parent = if on then model else nil
		local at = tinted[1] or largestPart(model)
		if at then
			table.insert(glows, { h = hl, model = model, at = at, on = on, far = 0 })
		end
		h = hl
	end
	if st.rainbow and #tinted > 0 then
		table.insert(rainbows, { parts = tinted, h = h, sat = st.rainbow, mul = st.mul, hues = st.hues })
	end
	if aura then
		local body = model:FindFirstChild("Body", true)
		local part = if body and body:IsA("BasePart") then body else largestPart(model)
		if part then
			PetVFX.Aura(part, mut, def.Color, scale)
		end
	end
end

-- a pet as a picture (Kit.petPicture), in the colours applyMutation gives its model: they lie over a grey picture of it. A snowy pet keeps its own
local function greyStyle(mut: string?): MutStyle?
	local st = if mut and mut ~= "None" and PetsConfig.Mutations[mut] then MUT_STYLE[mut] or MUT_DEFAULT else nil
	return if st and not st.own then st else nil
end
-- the Part.Color that gives a model of its own (a boss's film) a rare colour; nil for a pet without one, and for one that keeps its own colours
function M.MutTint(mut: string?): Color3?
	local st = greyStyle(mut)
	return st and (st.tint or WHITE:Lerp(PetsConfig.Mutations[mut :: string].Color, st.mul))
end
function M.PetPicture(vf: ViewportFrame, id: string, mut: string?, dark: boolean?, foot: number?): boolean
	local st, pet = if dark then nil else greyStyle(mut), PetsConfig.Get(id)
	local pic = PetPicture.Show(vf, id, { Grey = st ~= nil, Dark = dark, Fly = pet ~= nil and pet.Flying, Foot = foot })
	if pic and st then
		pic:Paint(st.tint or WHITE:Lerp(PetsConfig.Mutations[mut :: string].Color, st.mul))
		if st.rainbow then
			table.insert(rainbows, { parts = {}, pic = pic, sat = st.rainbow, mul = st.mul, hues = st.hues })
		end
	end
	return pic ~= nil
end

-- Rainbow pets cycle hue; entries drop out once their parts are destroyed.
local function stepRainbows(now: number)
	-- 15 Hz: the hue takes 5 s per turn, so the steps do not show, and a full server of Rainbow pedestal pets cost about
	-- 0.16 ms a frame in colour writes at 60 Hz
	if #rainbows == 0 or now < rainbowNext then
		return
	end
	rainbowNext = now + RAINBOW_STEP
	local hue = (now * 0.2) % 1
	local tide = 0.5 - 0.5 * math.cos(now * 0.6)
	for i = #rainbows, 1, -1 do
		local r = rainbows[i]
		if r.pic and r.pic.Frame.Parent == nil or not r.pic and r.parts[1].Parent == nil then
			table.remove(rainbows, i)
		else
			local c = Color3.fromHSV(if r.hues then r.hues.Min + (r.hues.Max - r.hues.Min) * tide else hue, r.sat, 1)
			if not (r.hues and r.h) then
				local tint = WHITE:Lerp(c, r.mul)
				if r.pic then
					r.pic:Paint(tint)
				end
				for _, part in r.parts do
					part.Color = tint
				end
			end
			if r.h then
				r.h.FillColor = c
			end
		end
	end
end

local function makeRig(model: Model): Rig
	local pivot = model:GetPivot()
	local parts: { BasePart } = {}
	local offsets: { CFrame } = {}
	local moving: { [number]: Moving } = {}
	local byName: { [string]: number } = {}
	local jointOf: { [number]: Joint } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			local off = pivot:ToObjectSpace(d.CFrame)
			table.insert(parts, d)
			table.insert(offsets, off)
			local nm = d.Name
			byName[nm] = #parts
			local motion = d:GetAttribute("Motion")
			if type(motion) == "string" then
				local att = d:FindFirstChild("Joint")
				local p = if att and att:IsA("Attachment") then pivot:PointToObjectSpace(att.WorldPosition) else off.Position
				jointOf[#parts] = { i = #parts, parent = nil, p = p, motion = motion, side = if p.X >= 0 then 1 else -1, k = #parts, role = PetStyles.RoleOf(nm, motion), lag = 0 }
			elseif nm == "WingL" or nm == "WingR" or nm == "Tail" then
				local p, sz = off.Position, d.Size
				local side = if p.X >= 0 then 1 else -1
				-- wings hinge at their inner edge a little above the middle; the tail at its front (bodies face -Z)
				local hinge = if nm == "Tail"
					then CFrame.new(p.X, p.Y - sz.Y * 0.3, p.Z - sz.Z / 2)
					else CFrame.new(p.X - side * sz.X / 2, p.Y + sz.Y * 0.25, p.Z)
				moving[#parts] = { hinge = hinge, rel = hinge:Inverse() * off, tail = nm == "Tail", side = side }
			end
		end
	end
	-- parent-first order: depth along the JointParent chain
	local bones: { [number]: any } = {}
	local joints: { Joint } = {}
	local depth: { [Joint]: number } = {}
	for i, j in jointOf do
		local pn = parts[i]:GetAttribute("JointParent")
		local pi = if type(pn) == "string" then byName[pn] else nil
		j.parent = if pi and jointOf[pi] then pi else nil
		j.q = CFrame.new(-j.p)
		table.insert(joints, j)
	end
	for _, j in joints do
		local n, cur = 0, j
		while cur.parent and n < 16 do
			n += 1
			cur = jointOf[cur.parent]
		end
		depth[j] = n
		j.lag = 0.35 * math.max(0, n - 1)
		j.flat = j.motion == "slither" and (not j.parent or jointOf[j.parent].motion ~= "slither")
		if parts[j.i]:GetAttribute("Kind") == "part" then
			local lit = {}
			for _, p in parts do
				if p:GetAttribute("JointParent") == parts[j.i].Name and p:GetAttribute("Kind") ~= "part" then
					table.insert(lit, p)
				end
			end
			bones[j.i] = PetBody.Bones(parts[j.i], pivot, lit)
		end
	end
	for _, j in joints do
		for k, q in j.parent and bones[j.parent] or {} do
			if q.b.Name == parts[j.i]:GetAttribute("JointBone") then
				j.on = k
			end
		end
	end
	table.sort(joints, function(a, b)
		return depth[a] < depth[b]
	end)
	local _, size = model:GetBoundingBox()
	local species = model:GetAttribute("SpeciesId")
	local gait = PetGait.New(if type(species) == "string" then species else "", size.Y, jointOf, parts, offsets)
	local sizes: { Vector3 }? = nil
	if gait.legs == 0 and gait.home == "ground" then
		sizes = {}
		for i, p in parts do
			(sizes :: { Vector3 })[i] = p.Size
		end
	end
	local rig = { model = model, parts = parts, offsets = offsets, moving = moving, phase = math.random() * 8, joints = joints, deltas = {}, h = size.Y, style = nil,
		gait = gait, root = if model.PrimaryPart then table.find(parts, model.PrimaryPart) or 0 else 0, sizes = sizes, body = nil :: any, bodyAt = 0, bones = bones, eyes = nil :: any, lidV = {}, lidOn = {} }
	rig.body = PetBody.New(gait.species, rig, math.random(1, 1e6))
	rig.eyes = PetEyes.New(rig, math.random(1, 1e6))
	return rig
end

local function playMove(rig: Rig): boolean
	return rig.move ~= nil and rig.move:Play(true)
end
local function stopMove(rig: Rig?)
	if rig and rig.move then
		rig.move:Stop()
	end
end

-- one joint's local pose for its Motion (pivot space, about its hinge); t = rig clock, h = model height
local IDENT = CFrame.new()
local function motionCF(motion: string, t: number, side: number, k: number, h: number): CFrame
	if motion == "glow" or motion == "follow" or motion == "leg" or motion == "shin" then
		return IDENT -- two parts in three: they go with their parent, the walk turns the legs
	end
	if motion == "flap" or motion == "fan" or motion == "hover_fin" or motion == "ruffle" or motion == "tuck" then
		-- a short flutter burst every 4 s over a slight idle lift
		local cyc = t % 4
		local env = 0.1 + (if cyc < 0.9 then math.sin(math.pi * cyc / 0.9) else 0)
		return CFrame.Angles(0, 0, side * math.rad(30) * env * (0.5 + 0.5 * math.sin(t * 14)))
	elseif motion == "nod" then
		return CFrame.Angles(math.rad(5) * math.sin(t * 1.6), math.rad(9) * math.sin(t * 0.7), 0)
	elseif motion == "breathe" or motion == "squish" or motion == "pulse" or motion == "glow_pulse" then
		return CFrame.new(0, h * 0.012 * math.sin(t * 2.4), 0)
	elseif motion == "bob" or motion == "float" or motion == "hover" then
		return CFrame.new(0, h * 0.025 * math.sin(t * 1.8 + k), 0)
	elseif motion == "reign" then -- a crown that hovers over its head: it rises and sinks slowly, tips a little and turns to both sides
		return CFrame.new(0, h * (0.012 + 0.016 * math.sin(t * 1.5)), 0) * CFrame.Angles(math.rad(3) * math.sin(t * 1.1), math.rad(16) * math.sin(t * 0.75), math.rad(3) * math.sin(t * 0.9 + 1))
	elseif motion == "swish" or motion == "sway" or motion == "stream" or motion == "swim" or motion == "flop" then
		return CFrame.Angles(0, math.rad(14) * math.sin(t * 2.2 + k * 0.3), 0)
	elseif motion == "slither" then -- a body in pieces on the ground: each piece turns a third of a wave after the one before it (j.lag)
		return CFrame.Angles(0, math.rad(9) * math.sin(t * 2.6), 0)
	elseif motion == "wag" then
		return CFrame.Angles(0, math.rad(18) * math.sin(t * 7), 0)
	elseif motion == "twitch" then
		return CFrame.Angles(0, 0, side * math.rad(12) * math.max(0, math.sin(t * 2.6 + k)) ^ 8)
	elseif motion == "snap" then
		return CFrame.Angles(-math.rad(16) * math.max(0, math.sin(t * 1.3)) ^ 4, 0, 0) -- jaw drops open, snaps shut
	elseif motion == "wave" then
		return CFrame.Angles(math.rad(12) * math.sin(t * 2.5 + k * 0.9), 0, math.rad(8) * math.sin(t * 1.9 + k))
	elseif motion == "trunk" then -- piece by piece (k): it swings, and now and then curls up
		return CFrame.Angles(math.rad(4) * math.sin(t * 1.3 - k * 0.7) + math.rad(20) * math.max(0, math.sin(t * 0.7)) ^ 8, 0, math.rad(6) * math.sin(t * 0.9 - k * 0.6))
	elseif motion == "trot" or motion == "pound" then
		return CFrame.Angles(math.rad(6) * math.sin(t * 3 + side), 0, 0)
	elseif motion == "hop" then
		return CFrame.new(0, h * 0.03 * math.abs(math.sin(t * 2.2)), 0)
	elseif motion == "spin" or motion == "orbit" or motion == "radar" then
		return CFrame.Angles(0, t * 1.4, 0)
	elseif motion == "swivel" then
		return CFrame.Angles(0, math.rad(20) * math.sin(t * 0.9), 0)
	elseif motion == "thrust" then
		return CFrame.new(0, h * 0.006 * math.sin(t * 31), 0)
	end
	return IDENT -- part follows its parent (face, glow and unknown motions)
end

-- how much of a leg's step or stance is left while the pet makes its signature move
local function grounded(mv: any, i: number): number
	return if mv then 1 - math.max(mv.loose, mv.own[i] or 0) else 1
end

local function legTurn(up: PetGait.Limb, k: number): CFrame
	return if k >= 1 then up.turn else IDENT:Lerp(up.turn, k)
end

-- how its head, wings, tail and all that is loose go with its walk and its flight (Pets/PetBody); open = its wings are wanted, tame = its head
-- and tail belong to a move or to the life layer
local how = { open = false, tame = false, far = false }
local function bodyTurns(rig: Rig, open: boolean, tame: boolean, far: boolean): { [number]: CFrame }
	local now = os.clock()
	if now - rig.bodyAt < (if far then 1 / 18 else rig.every or 0) then
		return rig.body.turn -- its legs and body go on, the rest keeps the turns it had
	end
	how.open, how.tame, how.far = open or rig.open == true, tame, far
	local turns = PetBody.Step(rig.body, now - rig.bodyAt, now, how)
	rig.bodyAt = now
	return turns
end

-- one lid, v = how far it is shut (0..1): it comes down from its upper edge, and is as wide there as a round eye. A size and a transparency are costly writes:
-- only what changed. o = where it lies when it is shut, sv = the size of its creature (a squash)
local NONE, ONE = {}, Vector3.one
local function drawLid(rig: Rig, i: number, v: number, o: CFrame, s0: Vector3, sv: Vector3, resize: boolean): CFrame
	local on, vy = v >= 0.03, math.max(v, 0.03)
	if on ~= rig.lidOn[i] then
		rig.lidOn[i], rig.lidV[i] = on, nil -- its size may be from an earlier squash
		rig.parts[i].Transparency = if on then 0 else 1
	end
	if on and (resize or not rig.lidV[i] or math.abs(vy - rig.lidV[i]) > 0.01) then
		rig.lidV[i] = vy
		local wide = math.sqrt(vy * (2 - vy))
		rig.parts[i].Size = Vector3.new(s0.X * (if s0.X >= s0.Z then wide else 1), s0.Y * vy, s0.Z * (if s0.X >= s0.Z then 1 else wide)) * sv
	end
	return o * CFrame.new(0, s0.Y / 2 * (1 - vy), 0)
end

-- cf = the pet's place, off = its body over that place (PetGait.Step); rigid = far away: one piece, no joints; plain =
-- without its Day 8 style (the pens' middle pets: breath and walk)
local function poseRig(rig: Rig, cf: CFrame, off: CFrame?, rigid: boolean?, plain: boolean?)
	local parts, offs, mv = rig.parts, rig.offsets, rig.moving
	local body = off or IDENT
	local at = cf * body
	if rigid then
		for i, p in parts do
			local n = #moveParts + 1
			moveParts[n] = p
			moveCFs[n] = (if i == rig.root then cf else at) * offs[i]
		end
		return
	end
	local sig = rig.move
	sig = if sig and sig.on then sig else nil
	if sig then
		sig:Step(os.clock())
		body *= sig.body
		at = cf * body
	end
	local gait = rig.gait
	local still = false -- Reduce Shakes stills no pet (2027-01-01)
	local t = os.clock() + rig.phase
	local eyes = rig.eyes
	if eyes then
		if plain or still or rig.blind then
			PetEyes.Rest(eyes)
		else
			local b = rig.body
			PetEyes.Step(eyes, os.clock(), b.toY - b.headY, b.toP - b.headX, sig ~= nil, not rig.open and gait.w < 0.02 and gait.v < 0.05 and gait.flown ~= 1, false)
		end
	end
	local look = if eyes then eyes.turn else NONE
	-- wings: a short flutter burst every 4 s over a slight idle lift; tail: a slow sway
	local cyc = t % 4
	local env = 0.1 + (if cyc < 0.9 then math.sin(math.pi * cyc / 0.9) else 0)
	local flap = math.rad(30) * env * (0.5 + 0.5 * math.sin(t * 14))
	local sway = math.rad(14) * math.sin(t * 2.2)
	local deltas = rig.deltas
	local st = if plain then nil else rig.style
	if st then -- Day 8: the species' wing / tail accents also reach the v3 voxel pets' WingL / WingR / Tail parts
		flap += st.wingR
		sway += st.tailY
	end
	if not still then
		local turns = bodyTurns(rig, sig ~= nil or (st ~= nil and st.trickT ~= nil), sig ~= nil, plain == true)
		for _, j in rig.joints do
			local base = if j.parent then deltas[j.parent] or IDENT else IDENT
			if j.on then
				base *= PetBody.Carry(rig.bones[j.parent :: number], j.on)
			end
			local r = turns[j.i] or look[j.i] or motionCF(j.motion, t - j.lag, j.side, j.k, rig.h)
			if st and st.trickT and (j.motion == "trunk" or j.motion == st.style.aims) then -- a trick aims these parts: their idle swing fades out and back in
				r = r:Lerp(IDENT, math.clamp(math.min(st.trickT, st.style.dur - st.trickT) * 3, 0, 1))
			end
			if st and j.role ~= 0 then
				-- Day 8: the species' personality accent, about the same hinge after the Motion
				local acc = PetStyles.Accent(st, j.role, j.side, j.k)
				if acc then
					r = if r == IDENT then acc else r * acc
				end
			end
			local up = gait.up[j.i]
			if up then
				PetGait.Solve(up, body * base)
				local turn = legTurn(up, grounded(sig, j.i))
				r = if r == IDENT then turn else turn * r
			else
				local lo = gait.lo[j.i]
				if lo then
					r = CFrame.Angles(lo.turnLo * grounded(sig, j.i), 0, 0)
				end
			end
			if sig and sig.turn[j.i] then
				r *= sig.turn[j.i]
			end
			if sig and j.flat then -- the body rears up, what lies on the ground stays level
				r = sig.body.Rotation:Inverse() * r
			end
			deltas[j.i] = if r == IDENT then base else base * (r * j.q + j.p)
		end
	end
	local sizes, q = rig.sizes, gait.squash
	local lids, shut = if eyes then eyes.lids else NONE, if eyes then math.max(eyes.lid, if st then st.shut or 0 else 0) else 0
	for i = 1, #parts do
		local lid = lids[i]
		if lid and rig.lidOn[i] == false and shut < 0.03 then
			continue -- a hidden lid waits for the next blink
		end
		local n = #moveParts + 1
		moveParts[n] = parts[i]
		local m = mv[i]
		local d = deltas[i]
		if i == rig.root then
			moveCFs[n] = cf * offs[i]
		elseif m and not still then
			moveCFs[n] = at * m.hinge * (if m.tail then CFrame.Angles(0, sway, 0) else CFrame.Angles(0, 0, m.side * flap)) * m.rel
		elseif d and not still then
			local o = d * offs[i]
			if sizes then -- keeps its volume: lower is wider
				local k = 1 / math.sqrt(q)
				o = o.Rotation + o.Position * Vector3.new(k, q, k)
				if not lid then
					parts[i].Size = sizes[i] * Vector3.new(k, q, k) * (if eyes then eyes.big[i] or 1 else 1)
				end
			end
			if lid then
				o = drawLid(rig, i, shut, o, lid, ONE, false)
			end
			moveCFs[n] = at * o
		else
			moveCFs[n] = at * (if lid then drawLid(rig, i, 0, offs[i], lid, ONE, false) else offs[i])
		end
	end
end

-- Day 21 (qa/canvas/15-pet-animations): the life layer's pose. cf = the pet's place, body = PetGait's body offset (IDENT in
-- a viewport), a = its PetLife actor. Life joints (body, head, ears, tail, wings, accessories) take PetLife's pose; legs
-- keep the walk's IK unless the life owns them (sit, lie, rear, hops, floating); other joints keep their Motion. The lids
-- close by height from their top edge; the squash scales the pet about its feet. direct = a viewport (no walk, no
-- BulkMoveTo: the parts are written here).
local function poseLife(rig: Rig, cf: CFrame, body: CFrame, a: any, direct: boolean)
	local parts, offs, deltas, life, mv = rig.parts, rig.offsets, rig.deltas, rig.life, rig.moving
	local gait = rig.gait
	local sig = rig.move
	sig = if sig and sig.on then sig else nil
	if sig then
		sig:Step(os.clock())
		body *= sig.body
	end
	local root = body * PetLife.RootCF(a)
	local at = cf * root
	local bodyD = PetLife.BodyDelta(a, rig)
	local own = direct or PetLife.OwnsLegs(a)
	local t = os.clock() + rig.phase
	local turns: { [number]: CFrame }? = nil
	if not direct then
		local d = a.d
		turns = bodyTurns(rig, sig ~= nil or math.abs(d.wing) + math.abs(d.wl) + math.abs(d.wr) + d.flap > 14, true, false)
	end
	local eyes = rig.eyes
	if eyes then
		if rig.blind then
			PetEyes.Rest(eyes)
		else
			local sp, b = a.sp, rig.body
			local toY, toP = sp.hy.t - sp.hy.x, sp.hp.t - sp.hp.x
			if not direct then
				toY, toP = toY + b.toY - b.headY, toP + b.toP - b.headX
			end
			PetEyes.Step(eyes, os.clock(), toY, toP, sig ~= nil, not direct and gait.w < 0.02 and gait.v < 0.05, not direct and a.d.sit + a.d.lie > 0.5)
		end
	end
	local look = if eyes then eyes.turn else NONE
	for _, j in rig.joints do
		local e = life[j.i]
		local base = if j.parent then deltas[j.parent] or IDENT else IDENT
		if j.on and turns then
			base *= PetBody.Carry(rig.bones[j.parent :: number], j.on)
		end
		local kind = if e then e.kind else ""
		local add = sig and sig.turn[j.i]
		if kind == "body" then
			deltas[j.i] = base * bodyD
		elseif kind ~= "" and kind ~= "lid" and (own or (kind ~= "leg" and kind ~= "shin")) then
			local walks = turns and turns[j.i]
			local r = if walks and kind == "acc" then nil else PetLife.JointCF(a, rig, e)
			if walks and not (rig.birds and kind == "wing") then -- the Angel Capybara folds its own
				r = if r then walks * r else walks
			end
			if add then
				r = if r then r * add else add
			end
			deltas[j.i] = if r then base * (r * j.q + j.p) else base -- about its joint
		else
			local r = IDENT
			local up = if own then nil else gait.up[j.i]
			local lo = if own then nil else gait.lo[j.i]
			if up then
				PetGait.Solve(up, root * base)
				r = legTurn(up, grounded(sig, j.i))
			elseif lo then
				r = CFrame.Angles(lo.turnLo * grounded(sig, j.i), 0, 0)
			elseif kind ~= "lid" then
				r = turns and turns[j.i] or look[j.i] or motionCF(j.motion, t - j.lag, j.side, j.k, rig.h)
			end
			if add then
				r *= add
			end
			if sig and j.flat then
				r = sig.body.Rotation:Inverse() * r
			end
			deltas[j.i] = if r == IDENT then base else base * (r * j.q + j.p)
		end
	end
	local w, q = PetLife.Scale(a)
	if not direct then -- a size is a costly write: in the pen the squash goes in steps of 1/80, a card shows every one
		q = math.round(q * 80) / 80
		w = 1 / math.sqrt(q)
	end
	local sv = Vector3.new(w * a.d.sx, q, w)
	local scaled = math.abs(sv.X - 1) > 0.004 or math.abs(q - 1) > 0.004
	if not scaled then
		sv = Vector3.one
	end
	local resize = sv ~= (rig.sv or Vector3.one)
	rig.scaled, rig.sv = scaled, sv
	local size0, lidOn = rig.size0, rig.lidOn
	local lidL, lidR, sunk = a.lidL, a.lidR, if eyes and not direct then eyes.low else 0 -- the life layer has its own blinks
	if rig.blind then
		lidL, lidR = 0, 0
	else
		lidL, lidR = math.max(lidL, sunk), math.max(lidR, sunk)
	end
	local cyc = t % 4
	local flap = math.rad(30) * (0.1 + (if cyc < 0.9 then math.sin(math.pi * cyc / 0.9) else 0)) * (0.5 + 0.5 * math.sin(t * 14))
	local sway = math.rad(14) * math.sin(t * 2.2)
	for i = 1, #parts do
		local part = parts[i]
		local out: CFrame
		if lidOn[i] == false and not direct and not a.eyesLit and (if life[i].side < 0 then lidL else lidR) < 0.03 then
			continue -- a hidden lid waits for the next blink
		end
		if i == rig.root then
			out = cf * offs[i]
		else
			local m = mv[i]
			local o = if m then m.hinge * (if m.tail then CFrame.Angles(0, sway, 0) else CFrame.Angles(0, 0, m.side * flap)) * m.rel else (deltas[i] or IDENT) * offs[i]
			local e = life[i]
			local s0 = size0[i]
			if e and e.kind == "lid" then
				o = drawLid(rig, i, if e.side < 0 then lidL else lidR, o, s0, sv, resize)
			elseif resize then
				part.Size = s0 * sv * (if eyes then eyes.big[i] or 1 else 1)
			end
			if scaled then
				o = o.Rotation + o.Position * sv
			end
			out = at * o
		end
		if direct then
			part.CFrame = out
		else
			local n = #moveParts + 1
			moveParts[n] = part
			moveCFs[n] = out
		end
	end
end

-- the rest pose: every part where it was built, lids hidden, sizes back (a life rig handed back to poseRig or left)
local function restLife(rig: Rig, cf: CFrame, direct: boolean)
	local size0, lidOn = rig.size0, rig.lidOn
	if rig.eyes then
		PetEyes.Rest(rig.eyes)
	end
	for i, part in rig.parts do
		local e = rig.life and rig.life[i]
		if e and e.kind == "lid" and lidOn[i] ~= false then
			lidOn[i] = false
			part.Transparency = 1
		end
		if size0 and (rig.scaled or (e and e.kind == "lid")) then
			part.Size = size0[i]
		end
		if direct then
			part.CFrame = cf * rig.offsets[i]
		end
	end
	rig.scaled, rig.sv, rig.lidV = false, nil, {}
end

local function yawOf(v: Vector3): number
	return math.atan2(-v.X, -v.Z)
end

-- public builders --------------------------------------------------------------------------------------------------

-- A face and a light lie on the block they belong to, here and there in one plane with it, and on a giant that flickered (2027-01-01). So they are
-- a little larger than drawn: size x (1 + lift) + 3 lift. These need another lift than the rest, or they come to lie in the next plane.
local LIFT: { [string]: number } = {
	AshVulture = 0.014, AuroraWyrm = 0.034, BeamCow = 0.034, BlazePanda = 0.018, BlizzardTitan = 0.008, CinderSalamander = 0.018,
	CrownQuetzal = 0.004, DipperPelican = 0.004, EmberWyrm = 0.016, FrozenHydra = 0.008, FruitbeakToucan = 0.004, GoldenRobin = 0.03,
	GumdropFrog = 0.03, HoverBot = 0.004, LanceSwordfish = 0.034, LanternFirefly = 0.034, MeteorManta = 0.034,
	MillenniumCrane = 0.03, OracleDolphin = 0.03, OrbitDrone = 0.01, ParadoxPtero = 0.034, QuasarPangolin = 0.008, RadarBat = 0.004,
	RadiantLlama = 0.023, RimeWolf = 0.004, SingularitySerpent = 0.004, SirenManatee = 0.004, StarclawCrab = 0.004,
	SunScarab = 0.004, TaurusBull = 0.004, ThunderOwl = 0.03, VoidKitsune = 0.05, VoyagerAlbatross = 0.01, ZephyrDragonfly = 0.01,
	DeepjawCroc = 0.05, PrismFox = 0.05,
}

function M.BuildPetModel(speciesId: string, scale: number?, mutMod: string?, noAura: boolean?): Model
	local def = PetsConfig.Get(speciesId)
	local model: Model? = nil
	local isAsset = false
	local src = asset("Pets", speciesId)
	if src then
		local ok, res = pcall(prepAsset, src, true)
		if ok then
			model = res
			isAsset = true
		else
			warn("[PetVisualController] asset " .. speciesId .. " failed: " .. tostring(res))
		end
	end
	local m = model or Fallback.Pet(def)
	m.Name = speciesId
	local s = tonumber(scale) or 1
	if s <= 0 then
		s = 1
	end
	local lift = LIFT[speciesId] or 0.02
	for _, d in m:GetChildren() do
		if d:IsA("MeshPart") and string.find(d.Name, "%a+Face$") or d:IsA("MeshPart") and string.find(d.Name, "Glow%d?$") then
			d.Size = d.Size * (1 + lift) + 3 * lift * Vector3.one
		end
	end
	scaleModel(m, s)
	applyMutation(m, if type(mutMod) == "string" then mutMod else "None", isAsset, s, not noAura)
	m:SetAttribute("SpeciesId", speciesId)
	m:SetAttribute("Flying", if def then def.Flying else false)
	return m
end

function M.BuildWingModel(tier: number): Model
	local def = WingsConfig.Get(tier) or WingsConfig.List[1]
	local src = asset("Wings", def.Id)
	if src then
		local ok, res = pcall(prepAsset, src, false)
		if ok then
			local fix = unitFix(res, WING_SIZE)
			if fix ~= 1 then
				scaleModel(res, fix)
			end
			res.Name = def.Id
			if typeof(res:GetAttribute("AttachCFrame")) ~= "CFrame" then
				res:SetAttribute("AttachCFrame", DEFAULT_ATTACH)
			end
			return res
		end
		warn("[PetVisualController] wing asset " .. def.Id .. " failed: " .. tostring(res))
	end
	return Fallback.Wing(def)
end

-- cover: the most of the frame's height its bursts may fill (PetVFX; nil = their full size)
function M.PlayRarityVFX(model: Model, rarity: string, view: Vector3?, hold: number?, cover: number?)
	local r = PetsConfig.Rarities[rarity] or PetsConfig.Rarities.Common
	PetVFX.Play(model, r.Reveal, r.Color, view, hold, r.Tier, cover)
end

function M.PlayRevealBurst(position: Vector3, rarity: string, cover: number?)
	local r = PetsConfig.Rarities[rarity] or PetsConfig.Rarities.Common
	PetVFX.Burst(position, r.Color, r.Tier >= 5, nil, cover)
end

-- ViewportFrame previews ------------------------------------------------------------------------------------------

local function placeCamera(p: Preview)
	p.cam.CFrame = CFrame.new(p.centre) * CFrame.Angles(0, p.yaw, 0) * CFrame.Angles(PREVIEW_PITCH, 0, 0) * CFrame.new(0, 0, p.dist)
end

-- sounds of the pets in menus (2D) and pens (At = a part: 3D)
local function petSfx(key: string, opts: any?)
	if ctx and ctx.State and type(ctx.State.PlaySfx) == "function" then
		ctx.State.PlaySfx(key, opts)
	end
end

local function attachPreview(vf: ViewportFrame, model: Model, yaw0: number, life: { species: string, rarity: string, mut: string? }?): () -> ()
	for _, old in table.clone(previews) do
		if old.vf == vf then
			old.stop()
		end
	end
	vf.Ambient = Color3.fromRGB(220, 220, 230)
	vf.LightColor = Color3.fromRGB(255, 255, 255)
	vf.LightDirection = Vector3.new(-0.5, -1, -0.7)
	model:PivotTo(CFrame.new())
	model.Parent = vf
	local cf, size = model:GetBoundingBox()
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vf
	vf.CurrentCamera = cam
	-- Day 6: fit the turning model as an upright cylinder, not a sphere, and let the box corners (empty air round a
	-- creature) come to the frame's edge, so the preview is about a quarter bigger than before
	local t = math.tan(math.rad(cam.FieldOfView * 0.5))
	local rxz = math.max(size.X, size.Z) * 0.5 * 1.15
	local abs = vf.AbsoluteSize
	local aspect = if abs.X > 0 and abs.Y > 0 then math.clamp(abs.X / abs.Y, 0.4, 2.5) else 1
	local p: Preview = {
		vf = vf,
		cam = cam,
		centre = cf.Position,
		dist = math.max(1.5, (math.max(rxz / (t * aspect), size.Y * 0.5 / t) + rxz) * 1.05),
		yaw = yaw0,
		stop = function() end,
	}
	local conn: RBXScriptConnection? = nil
	local stopped = false
	p.stop = function()
		if stopped then
			return
		end
		stopped = true
		local i = table.find(previews, p)
		if i then
			table.remove(previews, i)
		end
		if conn then
			conn:Disconnect()
		end
		model:Destroy()
		cam:Destroy()
	end
	conn = vf.Destroying:Connect(function()
		p.stop()
	end)
	table.insert(previews, p)
	placeCamera(p)
	if life then -- Day 21: a pet preview lives (PetMenuLife: the tier's idles and reactions, a fixed 3/4 camera)
		local ok, err = pcall(function()
			local rig = makeRig(model)
			local actor = PetLife.New(rig, life.species, life.rarity, math.random(1, 1000000))
			p.rig, p.actor, p.mut = rig, actor, life.mut
			p.menu = PetMenuLife.New({ vf = vf, model = model, rig = rig, cam = cam, actor = actor, species = life.species, rarity = life.rarity, sfx = petSfx })
		end)
		if not ok then
			warn("[PetVisualController] preview life " .. life.species .. ": " .. tostring(err))
			p.menu = nil
		end
		local stop0 = p.stop
		p.stop = function()
			if p.menu then
				p.menu:Destroy()
				p.menu = nil
			end
			stop0()
		end
	end
	return p.stop
end

function M.CreateViewportPreview(viewportFrame: ViewportFrame, speciesId: string, scale: number?, mutMod: string?): () -> ()
	local def = PetsConfig.Get(speciesId)
	return attachPreview(viewportFrame, M.BuildPetModel(speciesId, scale or 1, mutMod or "None", true), math.pi - 0.45,
		{ species = speciesId, rarity = if def then def.Rarity else "Common", mut = mutMod })
end

-- Day 21 (qa/canvas/15-pet-animations v1-03): what a screen tells a live preview: "place" (Place in Pen), "lock", "press",
-- "cower" / "uncower" (the Delete button is hovered); a grid tile's "press" too.
-- at = the button pressed, to = the pen counter the paw flies to
function M.PreviewReact(vf: ViewportFrame?, kind: string, at: GuiObject?, to: GuiObject?)
	if not vf then
		return
	end
	for _, p in previews do
		if p.vf == vf and p.menu then
			p.menu:React(kind, at, to)
			return
		end
	end
	local t, pic = tiles[vf], PetPicture.Of(vf)
	if pic then
		pic:Hop()
	elseif t and t.menu then
		t.menu:React(kind)
	end
end

-- Is everything a model is made of in memory? What was never asked for is fetched.
local function inMemory(model: Instance): boolean
	local all, ask = true, false
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			for _, id in { d.MeshId, d.TextureID } do
				local status = if id ~= "" then ContentProvider:GetAssetFetchStatus(id) else Enum.AssetFetchStatus.Success
				if status == Enum.AssetFetchStatus.None or status == Enum.AssetFetchStatus.Loading then
					all, ask = false, ask or status == Enum.AssetFetchStatus.None
				end
			end
		end
	end
	if ask then
		task.spawn(pcall, ContentProvider.PreloadAsync, ContentProvider, { model })
	end
	return all
end

function M.Fetch(speciesId: string) -- a pet he may pick in a moment
	local src = asset("Pets", speciesId)
	if src then
		inMemory(src)
	end
end

-- One pet takes another's place on a card (owner, 2027-01-01: "you can see the previous one dissapear before your new one drops in"). The old one stays until
-- the new one is in memory and drawn; then both change in the same frame, and the new one lands. When he picks the next one before that, the one that is
-- still to be seen stays on and the one in between never comes. A model that has to be fetched first is its picture until then (the tiles have it already).
-- old may stand in a card that is about to go: it moves over to the new one's. No old: the first pet on the card, which would come together piece by piece.
local DRAWN = 3 -- frames until the engine has drawn a new ViewportFrame (at low graphics levels one a frame: the old one, then this one)
local PATIENCE = 2 -- seconds; then the new one comes as it is
local BRIDGE, BRIDGE_SIZE = 0.2, 0.74 -- seconds until the picture comes; its size in a viewport in which the model fills 0.62 of the height
type Swap = { old: ViewportFrame?, mid: ViewportFrame?, bridged: boolean?, pet: Preview?, n: number, t: number } -- mid = the picture, until it is in memory itself and takes old's place
local swaps: { [ViewportFrame]: Swap } = {}
function M.SwapPet(old: ViewportFrame?, new: ViewportFrame)
	local still = old and swaps[old]
	if old and still then
		swaps[old] = nil
		old:Destroy()
		if still.mid then
			still.mid:Destroy()
		end
		old = still.old
	end
	local to = new.Parent :: Instance
	if old then
		local shadow, pic = (old.Parent :: Instance):FindFirstChild(old.Name .. "Shadow"), PetPicture.Of(old)
		old.Name = "Old"
		if shadow then
			shadow.Name, shadow.Parent = "OldShadow", to
		end
		if pic then
			pic.Frame.Parent = to
		end
	end
	local pet: Preview? = nil
	for _, p in previews do
		if p.vf == old and p.menu then
			p.leaving = true
			p.menu:Move(to)
		elseif p.vf == new and p.menu then
			pet = p
			p.menu:React("wait")
		end
	end
	if old then
		old.Parent = to
	end
	new.ImageTransparency = 1 - PetMenuLife.HIDDEN
	swaps[new] = { old = old, pet = pet, n = 0, t = if old then 0 else BRIDGE }
	new.Destroying:Connect(function()
		swaps[new] = nil
	end)
	local t = tiles[new]
	if t and t.greets then
		t.greets = 0.3 -- it does not fall: no thud
	end
end

local function bridge(pet: Preview): ViewportFrame?
	local menu, mid = pet.menu, Instance.new("ViewportFrame")
	mid.Position, mid.Size, mid.AnchorPoint = menu:Rect()
	mid.Name, mid.BackgroundTransparency, mid.ZIndex, mid.ImageTransparency, mid.Parent = "Bridge", 1, pet.vf.ZIndex, 1 - PetMenuLife.HIDDEN, pet.vf.Parent
	if not M.PetPicture(mid, menu.species, pet.mut) then
		mid:Destroy()
		return nil
	end
	local frame: Frame = PetPicture.Of(mid).Frame
	frame.Size = UDim2.fromScale(frame.Size.X.Scale * BRIDGE_SIZE, frame.Size.Y.Scale * BRIDGE_SIZE)
	return mid
end

local function stepSwaps(dt: number)
	for new, s in swaps do
		local pic, mid = PetPicture.Of(new), s.mid
		s.t += dt
		s.n = if pic then (if pic.label.IsLoaded then DRAWN else 0) elseif not s.pet or inMemory(s.pet.menu.model) then s.n + 1 else 0
		if s.n >= DRAWN or s.t > PATIENCE then
			swaps[new] = nil
			if s.old then
				s.old:Destroy()
			end
			if mid then
				mid:Destroy()
			end
			new.ImageTransparency = 0
			if pic then
				if tiles[new] then
					pic:Land()
				end
			elseif s.old then
				M.PreviewReact(new, "select")
			elseif s.pet then
				s.pet.menu:Queue({ "enter", "hello" })
			end
		elseif mid and PetPicture.Of(mid).label.IsLoaded then
			if s.old then
				s.old:Destroy()
			end
			mid.ImageTransparency = 0
			mid.Name, s.old, s.mid = "Old", mid, nil
		elseif s.pet and s.n == 0 and s.t > BRIDGE and not s.bridged then
			s.mid, s.bridged = bridge(s.pet), true
		end
	end
end

function M.CreateWingPreview(viewportFrame: ViewportFrame, tier: number): () -> ()
	return attachPreview(viewportFrame, M.BuildWingModel(tier), 0.4)
end

-- reveal ----------------------------------------------------------------------------------------------------------

local function clearReveal()
	revealToken += 1
	for _, st in popStyles do
		st:Destroy()
	end
	table.clear(popStyles)
	for _, p in pops do
		stopMove(p.rig)
	end
	for _, m in revealModels do
		m:Destroy()
	end
	table.clear(revealModels)
	table.clear(pops)
	PetVFX.Clear()
end

-- Moves a popped reveal pet (CutsceneClient's staged Legendary+ beats); returns its previous base to move it back.
-- `cf` is the floor spot unless `raw` (a base from an earlier call, which already has the flying lift).
function M.MoveRevealPet(model: Model, cf: CFrame, raw: boolean?): CFrame?
	for _, p in pops do
		if p.model == model then
			local old = p.base
			p.turn = nil
			p.base = if not raw and model:GetAttribute("Flying") == true then cf + Vector3.new(0, 1.2, 0) else cf
			if not p.go then -- it faces the way it was set down: it went on turning back to where it had looked before, marching on the spot with its body tilted
				p.yaw = yawOf(cf.LookVector)
			end
			model:PivotTo(p.base) -- now, not next frame: the caller frames its camera shot from the model's box
			return old
		end
	end
	return nil
end

function M.SpawnRevealPets(rolledPets: { any }, landingCFrame: CFrame): { Model }
	clearReveal()
	revealStarted = os.clock()
	local origin = landingCFrame.Position
	local cam = workspace.CurrentCamera
	local toCam = if cam then cam.CFrame.Position - origin else -landingCFrame.LookVector
	toCam = Vector3.new(toCam.X, 0, toCam.Z)
	if toCam.Magnitude < 0.01 then
		toCam = Vector3.new(0, 0, 1)
	end
	toCam = toCam.Unit
	local list = if type(rolledPets) == "table" then rolledPets else {}
	-- built first so the row in front of the player is spaced by each pet's real size: a Colossal is ~20 studs wide
	-- and on a fixed arc it swallowed its neighbours and blocked their close-ups
	local built: { { rp: any, model: Model, w: number } } = {}
	local row, deep = 0, 0
	for _, rp in list do
		if type(rp) == "table" and type(rp.SpeciesId) == "string" then
			local model = M.BuildPetModel(rp.SpeciesId, tonumber(rp.Scale) or 1, if type(rp.MutMod) == "string" then rp.MutMod else "None")
			local _, ext = model:GetBoundingBox()
			local w = math.max(ext.X, ext.Z)
			table.insert(built, { rp = rp, model = model, w = w })
			row += w
			deep = math.max(deep, w)
		end
	end
	local GAP = 1.5
	local n = #built
	row += GAP * math.max(0, n - 1)
	local ahead = math.max(4 + n, 2 + deep / 2) -- the biggest pet's back stays clear of the player
	local side = toCam:Cross(Vector3.yAxis)
	local x = -row / 2
	local out: { Model } = {}
	for i, b in built do
		local rp, model = b.rp, b.model
		do
			local pos = origin + toCam * ahead + side * (x + b.w / 2)
			x += b.w + GAP
			local base = CFrame.lookAt(pos, pos + toCam)
			local final = model:GetScale()
			model:SetAttribute("RevealScale", final) -- CutsceneClient frames the pet at this size while it still pops
			scaleModel(model, final * 0.05) -- pop start (not 0.01: tiny parts would clamp at the 0.001 size floor)
			local flying = model:GetAttribute("Flying") == true
			if flying then
				base += Vector3.new(0, 1.2, 0)
			end
			model:PivotTo(base)
			model.Parent = revealFolder
			table.insert(revealModels, model)
			table.insert(out, model)
			local rarity = if type(rp.Rarity) == "string" then rp.Rarity else "Common"
			table.insert(pops, { model = model, final = final, t = -0.15 * (#out - 1), rarity = rarity, vfx = false, rig = nil, base = base, phase = i, dur = 0.42, swoop = false, grow = true, ridden = false,
				walk = false, dist = 0, was = 0, moving = false, blob = nil, groundY = 0, go = nil, look = nil, yaw = 0 })
		end
	end
	return out
end

-- Day 3 aerial rescue (CutsceneClient): one reveal pet at `cf`, added to the current reveal (SpawnRevealPets({}) clears
-- and restarts it). It pops from 5% after `delay` seconds; the cutscene moves it every frame with MoveRevealPet(raw).
-- Day 4 opts (the hero mount): Hold = seconds the hero moment lasts (PetVFX keeps its backdrop up that long), View = the
-- direction from the pet to the hero camera, MinSpan = the least footprint in studs for a Normal-size mount (a small
-- species is scaled up to it, at most 1.5x, so it does not look tiny under the rider; size tiers keep their ratio).
-- Day 6: MinSeat = the least height of a Normal-size mount's back (its SeatY) in studs; a lower mount is scaled up to
-- it, at most 2x, so the rider standing on a slim real animal does not cover it.
-- Day 5 swoop: a ribbon in the rarity colour behind a pet that flies in (CutsceneClient moves it along its path). The
-- trail and its attachments leave by themselves a moment after the pet has arrived.
local function swoopTrail(model: Model, color: Color3, seconds: number)
	local root = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart", true)
	if not root then
		return
	end
	local _, ext = model:GetBoundingBox()
	local half = math.max(ext.X, ext.Y) * 0.2
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Name, a1.Name = "SwoopA", "SwoopB"
	a0.Position, a1.Position = Vector3.new(0, half, 0), Vector3.new(0, -half, 0)
	a0.Parent, a1.Parent = root, root
	local tr = Instance.new("Trail")
	tr.Name = "SwoopTrail"
	tr.Attachment0, tr.Attachment1 = a0, a1
	tr.Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.35), color)
	tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) })
	tr.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.1) })
	tr.Lifetime = 0.26
	tr.MinLength = 0.2
	tr.LightEmission = 0.7
	tr.FaceCamera = true
	tr.Parent = root
	task.delay(seconds + 0.15, function()
		tr.Enabled = false
		task.delay(0.5, function()
			tr:Destroy()
			a0:Destroy()
			a1:Destroy()
		end)
	end)
end

-- opts.Swoop (seconds): the pet flies in instead of popping in place: it starts at a third of its size and grows over
-- the flight, its rarity effect waits for the arrival, and a ribbon trails behind it.
-- Day 7 (the hero mount): opts.Grow = false flies it in at its full reveal size (the catch is seen, not a growing blob)
-- and fires its rarity effect at the arrival itself (the moment of contact); opts.Ridden = true drops the idle bob and
-- sway, because CutsceneClient moves rider and mount together and a mount bobbing alone slid under the rider's seat.
-- Day 9 (the ground reveal): opts.Walk = true puts the pet on the ground at `cf` at its full size, ready to walk: no pop, no
-- ribbon, its rarity effect waits for RevealArrive; opts.GroundY = the ground's height, for its shadow blob.
function M.SpawnAerialPet(rp: any, cf: CFrame, delay: number?, opts: { Hold: number?, View: Vector3?, MinSpan: number?, MinSeat: number?, Swoop: number?, Grow: boolean?, Ridden: boolean?, Walk: boolean?, GroundY: number? }?): Model?
	if type(rp) ~= "table" or type(rp.SpeciesId) ~= "string" or not revealFolder then
		return nil
	end
	if rp.IsNew ~= nil then -- a pet just won: the card at the end of its film shows its picture (UI/PetCard)
		PetPicture.Fetch(rp.SpeciesId, greyStyle(rp.MutMod) ~= nil)
	end
	local sizeScale = tonumber(rp.Scale) or 1
	local model = M.BuildPetModel(rp.SpeciesId, sizeScale, if type(rp.MutMod) == "string" then rp.MutMod else "None")
	local final = model:GetScale()
	if opts and (opts.MinSpan or opts.MinSeat) then
		local _, ext = model:GetBoundingBox()
		local span = math.max(ext.X, ext.Z)
		local k = 1
		if opts.MinSpan and span > 0.1 and span < opts.MinSpan * sizeScale then
			k = math.min(1.5, opts.MinSpan * sizeScale / span)
		end
		local seat = tonumber(model:GetAttribute("SeatY")) -- studs at Normal size
		if opts.MinSeat and seat and seat > 0.1 then
			k = math.max(k, math.min(2, opts.MinSeat / seat))
		end
		if k > 1 then
			final *= k
			scaleModel(model, final)
		end
	end
	model:SetAttribute("RevealScale", final)
	local swoop = if opts then opts.Swoop else nil
	local grow = not (opts and opts.Grow == false)
	local walk = opts ~= nil and opts.Walk == true
	if not walk then
		scaleModel(model, final * (if swoop then (if grow then 0.32 else 1) else 0.05))
	end
	model:PivotTo(cf)
	model.Parent = revealFolder
	table.insert(revealModels, model)
	local rarity = if type(rp.Rarity) == "string" then rp.Rarity else "Common"
	table.insert(pops, { model = model, final = final, t = -(delay or 0), rarity = rarity, vfx = false, rig = nil, base = cf, phase = #pops + 1,
		hold = if opts then opts.Hold else nil, view = if opts then opts.View else nil, dur = swoop or 0.42, swoop = swoop ~= nil,
		grow = grow, ridden = opts ~= nil and opts.Ridden == true,
		walk = walk, dist = 0, was = 0, moving = false, blob = nil, groundY = cf.Position.Y, go = nil, look = nil, yaw = 0 })
	if walk then
		local p = pops[#pops]
		p.rig = makeRig(model)
		p.rig.open = true -- shown with its wings spread
		p.vfx = true -- RevealArrive plays it
		local a = (p.rig :: Rig).gait
		a.air = if model:GetAttribute("Flying") == true then 1 else 0
		a.fast = true
		p.yaw = yawOf(cf.LookVector)
		local _, ext = model:GetBoundingBox()
		-- 2026-12-29: a soft picture that fades out at its edge, as wide as the body and not as its wings (it was a hard disc, "like a rug")
		local d = math.min(1.15 * math.max(ext.X, ext.Z), 1.7 * math.min(ext.X, ext.Z))
		local blob, shade = Instance.new("Part"), Instance.new("Decal")
		blob.Name = "Blob"
		blob.Anchored, blob.CanCollide, blob.CanQuery, blob.CanTouch, blob.CastShadow = true, false, false, false, false
		blob.Transparency = 1
		blob.Size = Vector3.new(d, 0.05, d)
		shade.Texture, shade.Color3, shade.Face, shade.Transparency = FXKit.T.glow or "", Color3.new(0, 0, 0), Enum.NormalId.Top, 1
		shade.Parent = blob
		blob.Parent = revealFolder
		table.insert(revealModels, blob :: any) -- cleared with the pets
		p.blob, p.shade, p.wide = blob, shade, d
		p.groundY = if opts and opts.GroundY then opts.GroundY else cf.Position.Y
	end
	if swoop then
		swoopTrail(model, (PetsConfig.Rarities[rarity] or PetsConfig.Rarities.Common).Color, swoop)
	end
	return model
end

local function popOf(model: Model): Pop?
	for _, p in pops do
		if p.model == model then
			return p
		end
	end
	return nil
end

-- Day 9: how far a walking reveal pet has come this frame (studs along its path) and whether it is still on its way.
-- Returns its stride, and true for a pet that touches the ground (CutsceneClient times the footfalls from them).
function M.SetRevealGait(model: Model, dist: number, moving: boolean): (number, boolean)
	local p = popOf(model)
	if not p or not p.walk or not p.rig then
		return 4, false
	end
	p.dist, p.moving = dist, moving
	return PetGait.Stride(p.rig.gait, true), p.rig.gait.air <= 0
end

-- its rarity effect, when it has arrived (view, hold: see SpawnAerialPet's View and Hold)
function M.RevealArrive(model: Model, view: Vector3?, hold: number?, cover: number?)
	local p = popOf(model)
	if p and model.Parent then
		M.PlayRarityVFX(model, p.rarity, view, hold, cover)
	end
end

-- Day 9: a black shape with a coloured rim until the reveal. off fades the cover in 0.25 s. On a device that draws no
-- Highlights the pet is simply visible.
function M.SetRevealSilhouette(model: Model, on: boolean, outline: Color3?)
	local h = model:FindFirstChild("Silhouette") :: Highlight?
	if on then
		if not h then
			local n = Instance.new("Highlight")
			n.Name = "Silhouette"
			n.FillColor = Color3.fromRGB(8, 8, 14)
			n.FillTransparency = 0
			n.OutlineTransparency = 0
			n.DepthMode = Enum.HighlightDepthMode.Occluded
			n.Adornee = model
			n.Parent = model
			h = n
			for _, d in model:GetDescendants() do -- the Rainbow mutation's own Highlight, auras and lights wait too
				if d ~= n and (d:IsA("Highlight") or d:IsA("ParticleEmitter") or d:IsA("Light")) and (d :: any).Enabled then
					(d :: any).Enabled = false
					d:SetAttribute("Veiled", true)
				end
			end
		end
		(h :: Highlight).OutlineColor = outline or Color3.new(1, 1, 1)
	elseif h then
		h.Name = "SilhouetteOut"
		TweenService:Create(h, TweenInfo.new(0.25), { FillTransparency = 1, OutlineTransparency = 1 }):Play()
		task.delay(0.26, function()
			h:Destroy()
			for _, d in model:GetDescendants() do
				if d:GetAttribute("Veiled") then
					d:SetAttribute("Veiled", nil);
					(d :: any).Enabled = true
				end
			end
		end)
	end
end

-- Day 10, the wake-up: a ground pet's pose ("stand", "lean", "perk", "hop", "nuzzle", "sit"; see PetGait), the world point
-- its head follows (nil = none), and a walk by itself. RevealWalkTo returns the seconds it takes; the pet ends facing
-- `face`, or keeps its front all the way (keep: a step back).
function M.SetRevealPose(model: Model, pose: string, seconds: number?, leanDeg: number?)
	local p = popOf(model)
	if p and p.rig then
		if leanDeg then
			p.rig.gait.leanDeg = leanDeg
		end
		PetGait.Pose(p.rig.gait, pose, seconds)
	end
end

-- 2026-12-20 (the storm clouds' wild sky pets, WakeReveal): a walking reveal pet up in the air (its fly, float or
-- gallop gait, no shadow blob under it) or back on the ground. shade = true: it comes down onto its own ground, its shadow comes with it
function M.SetRevealAir(model: Model, on: boolean, shade: boolean?)
	local p = popOf(model)
	if p and p.rig then
		p.rig.gait.air = if on then 1 else 0
		p.unseen = on and not shade
	end
end

-- 2026-12-20 (the storm clouds' wild sky pets, WakeReveal): one reveal pet gone before the rest, with its blob and style
function M.KeepRevealYaw(model: Model) -- one that looks at something (SetRevealLook) stays turned as it was last moved, and does not steer back to how it was spawned
	local p = popOf(model)
	if p then
		p.yaw = yawOf(p.base.LookVector)
	end
end
function M.SetRevealWings(model: Model, open: boolean) -- a reveal pet stands there with its wings spread; or folded, as in its pen
	local p = popOf(model)
	if p and p.rig then
		p.rig.open = open
	end
end
function M.RemoveRevealPet(model: Model)
	for i, p in pops do
		if p.model == model then
			stopMove(p.rig)
			table.remove(pops, i)
			local blob = p.blob
			if blob then
				local k = table.find(revealModels, blob :: any)
				if k then
					table.remove(revealModels, k)
				end
				blob:Destroy()
			end
			break
		end
	end
	local st = popStyles[model]
	if st then
		st:Destroy()
		popStyles[model] = nil
	end
	local k = table.find(revealModels, model)
	if k then
		table.remove(revealModels, k)
	end
	model:Destroy()
end

function M.SetRevealLook(model: Model, target: Vector3?)
	local p = popOf(model)
	if p then
		p.look = target
	end
end

function M.RevealWalkTo(model: Model, to: Vector3, speedMul: number?, face: Vector3?, keep: boolean?): number
	local p = popOf(model)
	if not p or not p.rig then
		return 0
	end
	local from = p.base.Position
	local d = ((to - from) * Vector3.new(1, 0, 1)).Magnitude
	local a = p.rig.gait
	a.fast = not keep and d > 5
	local dur = math.max(0.25, d / (PetGait.Speed(a, a.fast) * (speedMul or 1)))
	p.go = { from = from, to = Vector3.new(to.X, from.Y, to.Z), t = 0, dur = dur, d = d, face = face, keep = keep == true }
	return dur
end

function M.RevealFloor(model: Model, y: number) -- the ground under it is that high from here on (a step up into a pen)
	local p = popOf(model)
	if p then
		local up = Vector3.new(0, y - p.base.Y, 0)
		p.base += up
		if p.go then
			p.go.from += up
			p.go.to += up
		end
	end
end

-- a reveal pet on the ground: its walk, its turn, its body this frame
local function stepGround(p: Pop, rig: Rig, dt: number, now: number, reduced: boolean): CFrame
	local a = rig.gait
	local go = p.go
	if go then
		go.t += dt
		local u = math.min(1, go.t / go.dur)
		local s = u * u * (3 - 2 * u)
		if go.d > 0.05 and not go.keep then
			p.yaw = yawOf(go.to - go.from)
		end
		p.base = CFrame.new(go.from:Lerp(go.to, s)) * p.base.Rotation
		p.dist, p.moving = go.d * s, u < 1
		if u >= 1 then
			p.go, p.dist, p.was = nil, 0, 0
			if go.face then
				p.yaw = yawOf(go.face - go.to)
				p.turn = true
			end
		end
	elseif not p.moving then
		p.dist, p.was = 0, 0
	end
	local yaw0 = yawOf(p.base.LookVector)
	local dy = 0
	if p.go or p.look or go or p.turn then -- it steers itself; CutsceneClient's own moves carry their yaw in the base
		dy = (p.yaw - yaw0 + math.pi) % (2 * math.pi) - math.pi
		p.turn = p.turn and math.abs(dy) > 0.02 -- after its walk, until it faces the way it was told
		dy *= 1 - math.exp(-dt * 8)
		p.base *= CFrame.Angles(0, dy, 0)
	end
	a.ds, a.dyaw, a.calm = math.max(0, p.dist - p.was), dy, reduced
	p.was = p.dist
	a.look, a.film = p.look ~= nil, true
	if p.look then
		local to = p.base:PointToObjectSpace(p.look) - Vector3.new(0, 0.8 * rig.h + (if a.air > 0.5 then 1.2 else 0), 0)
		a.lookY = math.atan2(-to.X, -to.Z)
		a.lookP = math.atan2(to.Y, math.sqrt(to.X * to.X + to.Z * to.Z))
	end
	local st = popStyles[p.model]
	local idle = if st then st:Step(now, 0, true, false) else IDENT
	a.loose = st ~= nil and st.trickT ~= nil
	local body = PetGait.Step(a, dt, now, st)
	if a.air > 0.5 then
		body = CFrame.new(0, 1.2, 0) * body
	end
	return body * idle
end

local function popScale(u: number, reduced: boolean): number
	if reduced then
		return 1 - (1 - u) ^ 2
	end
	if u < 0.6 then
		local k = u / 0.6
		return 1.15 * (1 - (1 - k) ^ 2)
	end
	local k = (u - 0.6) / 0.4
	return 1.15 - 0.15 * (k * k * (3 - 2 * k))
end

local function stepPops(dt: number, now: number)
	local reduced = false -- Reduce Shakes stills no pet (2027-01-01)
	for _, p in pops do
		if p.model.Parent then
			p.t += dt
			if p.rig then
				if p.ridden then
					poseRig(p.rig, p.base) -- CutsceneClient moves the mount with its rider
				elseif p.walk then
					local off = stepGround(p, p.rig, dt, now, reduced)
					poseRig(p.rig, p.base, off)
					local blob, shade = p.blob, p.shade
					if blob and shade then
						local at = p.base.Position
						local k = if p.unseen then 0 else math.clamp(1 - (at.Y + off.Position.Y - p.groundY) / 14, 0, 1) -- the higher, the smaller and lighter
						local see = math.floor(20 * k + 0.5) / 20 -- (in steps: a property set only when it changes)
						if p.drawn ~= see then
							p.drawn, shade.Transparency = see, 1 - 0.72 * see
							local d = (p.wide or 4) * (0.5 + 0.5 * see)
							blob.Size = Vector3.new(d, 0.05, d)
						end
						table.insert(moveParts, blob)
						table.insert(moveCFs, CFrame.new(at.X, p.groundY + 0.06 + 0.004 * p.phase, at.Z))
					end
				else
					local bob = math.sin(now * 2 + p.phase) * 0.18
					local st = popStyles[p.model]
					local off = if st then st:Step(now, 0, true, false) else IDENT
					poseRig(p.rig, p.base * CFrame.new(0, bob, 0) * CFrame.Angles(0, math.sin(now * 0.8 + p.phase) * 0.12, 0) * off)
				end
			elseif p.t >= 0 then
				local u = math.min(1, p.t / p.dur)
				-- a swooping pet is already a third of its size when it enters and reaches full size as it arrives (Day 7:
				-- the hero mount, grow = false, flies at its full size and its effect fires on contact, u = 1)
				if not (p.swoop and not p.grow) then
					scaleModel(p.model, p.final * (if p.swoop then 0.32 + 0.68 * popScale(u, reduced) else popScale(u, reduced)))
				end
				p.model:PivotTo(p.base)
				if not p.vfx and u >= (if p.swoop then (if p.grow then 0.9 else 1) else 0.35) then
					p.vfx = true
					M.PlayRarityVFX(p.model, p.rarity, p.view, p.hold)
				end
				if u >= 1 then
					p.rig = makeRig(p.model)
					p.rig.open = true -- shown with its wings spread
				end
			end
		end
	end
	if #revealModels > 0 and now - revealStarted > 120 then -- a net only: Secret's film runs 47 s, the size beat, the other clouds and the way home 13 s more
		clearReveal()
	end
end

-- Day 7: CutsceneClient's render step calls this every frame of a reveal, after it has placed the rider and moved the
-- reveal pets (MoveRevealPet), so pets, rider and camera are all set in the same step before the frame is drawn. On
-- Heartbeat the pets were posed after the frame the rider had moved in, and the mount juddered a frame against its
-- rider. Heartbeat takes the pets back by itself a moment after the calls stop.
function M.StepReveal(dt: number)
	local now = os.clock()
	revealDrivenUntil = now + 0.25
	table.clear(moveParts)
	table.clear(moveCFs)
	stepPops(math.min(dt, 0.1), now)
	-- the hero backdrop and bursts follow the pets they sit on, so they step in the same frame as those pets
	PetVFX.Step(dt)
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	table.clear(moveParts)
	table.clear(moveCFs)
end

-- Day 8: play a pet's signature trick now (PetStyles): an equipped follower, a pen pet, or a reveal pet once it
-- has popped in (its handle is made here, opt-in: no aura, no automatic tricks). Not a ridden mount (it carries the
-- rider). Skips the near-camera cap; false while it already plays one.
function M.PlayPetMove(model: Model, on: boolean): boolean -- a creature's signature move alone: nothing for a pet without one
	if on then
		return CreatureMoves.Has(model.Name) and M.PlayPetTrick(model)
	end
	local p = popOf(model)
	stopMove(if p then p.rig else nil)
	return false
end

function M.PlayPetTrick(model: Model): boolean
	for _, f in followers do
		if f.rig and f.rig.model == model then
			return playMove(f.rig) or f.rig.style ~= nil and f.rig.style:Trick(true)
		end
	end
	for _, d in displayList do
		if d.rig.model == model then
			return playMove(d.rig) or d.rig.style ~= nil and d.rig.style:Trick(true)
		end
	end
	for _, p in pops do
		if p.model == model then
			if p.ridden or not p.rig then
				return false
			elseif CreatureMoves.Has(model.Name) then
				p.rig.move = p.rig.move or CreatureMoves.New(p.rig, model, model.Name)
				return playMove(p.rig)
			end
			local st = popStyles[model]
			if not st then
				local species = model:GetAttribute("SpeciesId")
				local scale = tonumber(model:GetAttribute("RevealScale")) or 1
				st = if type(species) == "string" then PetStyles.Attach(model, species, "Reveal", scale) else nil
				if not st then
					return false
				end
				popStyles[model] = st
				p.rig.style = st
			end
			return st:Trick(true)
		end
	end
	return false
end

-- followers -------------------------------------------------------------------------------------------------------

local function feetY(hrp: BasePart, hum: Humanoid?): number
	if hum and hum.RigType == Enum.HumanoidRigType.R15 then
		return hrp.Position.Y - hrp.Size.Y * 0.5 - hum.HipHeight
	end
	return hrp.Position.Y - 3
end

-- a giant between a player's own camera and his character turns to glass until it has gone by (2026-12-23, with the sizes
-- up to 7x: in his pen he saw nothing but its back). foot = where it stands, half = half its length. Returns how much of
-- it is drawn; dt 0 gives it back whole
local function glass(d: { clear: number, glass: boolean? }, rig: Rig, foot: Vector3, half: number, dt: number): number
	local on, cam = false, workspace.CurrentCamera
	if dt > 0 and rig.h > 6 and cam and cam.CameraType == Enum.CameraType.Custom then
		local char = LocalPlayer and LocalPlayer.Character
		local hrp = char and char:FindFirstChild("HumanoidRootPart")
		if hrp and hrp:IsA("BasePart") then
			local c, v = cam.CFrame.Position - foot, hrp.Position - cam.CFrame.Position
			local t = math.clamp(-(c.X * v.X + c.Z * v.Z) / math.max(0.01, v.X * v.X + v.Z * v.Z), 0, 1)
			local q = c + v * t -- where his sight passes nearest to it
			on = q.X * q.X + q.Z * q.Z < ((if t < 1 then 0.8 else 0.5) * half) ^ 2 and q.Y > -4 and q.Y < rig.h -- (1: it stands beyond him, and hides him only from within; 4: his wings reach over his middle, a flying giant's legs hid them)
		end
	end
	if on ~= (d.glass == true) then
		d.glass = on
		local hl = rig.model:FindFirstChildOfClass("Highlight") -- a mutation's colour would cover the glass
		if hl then
			hl.Enabled = not on
		end
	end
	-- (a sculpt of small cubes has many skins one behind the other: at 0.2 a skin it was still a wall)
	d.clear = if dt > 0 then d.clear + math.clamp((if on then 0.05 else 1) - d.clear, -5 * dt, 5 * dt) else 1
	return d.clear
end

local function rebuildFollower(f: Follower)
	f.token += 1
	local token = f.token
	task.defer(function()
		if token ~= f.token or followers[f.player] ~= f then
			return
		end
		if f.rig then
			if f.rig.style then
				f.rig.style:Destroy()
			end
			stopMove(f.rig)
			f.rig.model:Destroy()
			f.rig = nil
		end
		local species = f.player:GetAttribute("EquippedPetSpecies")
		local show = if ctx == nil then true elseif f.player == LocalPlayer then ctx.State.Settings.ShowMyPet else ctx.State.Settings.ShowOtherPets
		if type(species) ~= "string" or species == "" or show == false then
			return
		end
		local scale = tonumber(f.player:GetAttribute("EquippedPetScale")) or 1
		if scale <= 0 or (ctx and ctx.State.Settings.NormalSizePets) then
			scale = 1
		end
		scale = PetsConfig.BesideScale(species, scale)
		local mut = f.player:GetAttribute("EquippedPetMut")
		local model = M.BuildPetModel(species, scale, if type(mut) == "string" then mut else "None")
		f.flying = model:GetAttribute("Flying") == true
		f.scale = scale
		local _, ext = model:GetBoundingBox()
		f.hx, f.hz = ext.X / 2, ext.Z / 2
		-- a tall one goes out by his wing tip and flies lower, so he and the way ahead of him stay in sight
		f.big = math.clamp((ext.Y - 6) / 5, 0, 1)
		f.side = math.max(1.5 + f.hx, math.min(1.5 + 3.5 * f.big + f.hx, 10.5))
		f.lift = math.min(1, 3.5 - ext.Y / 2)
		f.snap, f.glass = true, nil
		local rig = makeRig(model) -- parented on its first pose
		rig.style = PetStyles.Attach(model, species, if f.player == LocalPlayer then "Local" else "Follower", scale)
		if rig.style then
			rig.style.quiet = true -- Pets/PetBody moves it; the style keeps its tricks and its aura
		end
		rig.move = CreatureMoves.New(rig, model, species)
		if rig.move then
			rig.move.mine = function()
				return f.player == LocalPlayer
			end
		end
		if rig.style and rig.move then
			rig.style.auto = false -- its move is its trick now; the style keeps its idles and its aura
		end
		f.rig = rig
	end)
end

local function addFollower(player: Player)
	if followers[player] then
		return
	end
	local f: Follower = {
		player = player,
		rig = nil,
		flying = false,
		scale = 1,
		hx = 1.85,
		hz = 1.7,
		big = 0,
		side = 3.35,
		lift = 1,
		hand = 1,
		clear = 1,
		pos = Vector3.zero,
		vel = Vector3.zero,
		rel = Vector3.zero,
		relVel = Vector3.zero,
		rot = CFrame.identity,
		yaw = 0,
		acc = 0,
		every = OTHER_STEP,
		snap = true,
		wasFlight = false,
		token = 0,
		conns = {},
	}
	followers[player] = f
	for _, a in { "EquippedPetSpecies", "EquippedPetScale", "EquippedPetMut" } do
		table.insert(f.conns, player:GetAttributeChangedSignal(a):Connect(function()
			rebuildFollower(f)
		end))
	end
	rebuildFollower(f)
end

local function removeFollower(player: Player)
	local f = followers[player]
	if not f then
		return
	end
	followers[player] = nil
	f.token += 1
	for _, c in f.conns do
		c:Disconnect()
	end
	if f.rig then
		if f.rig.style then
			f.rig.style:Destroy()
		end
		stopMove(f.rig)
		f.rig.model:Destroy()
		f.rig = nil
	end
end

local function hideFollower(f: Follower)
	stopMove(f.rig)
	if f.rig and f.rig.model.Parent then
		f.rig.model.Parent = nil
	end
	if f.rig and f.rig.style then
		f.rig.style:Sleep()
	end
	f.snap = true
end

-- a flyer with legs comes down beside its player when he stands, and takes off again as he goes
local function aloft(f: Follower, rig: Rig): boolean
	return f.flying and (rig.gait.home == "hover" or #rig.gait.limbs == 0 or (f.still or 0) < 1)
end

local function stepFollower(f: Follower, dt: number, now: number, inFlight: boolean, camPos: Vector3?)
	local rig = f.rig
	if not rig then
		return
	end
	local char = f.player.Character
	local found = if char then char:FindFirstChild("HumanoidRootPart") else nil
	if not (char and found and found:IsA("BasePart")) then
		hideFollower(f)
		return
	end
	local hrp = found :: BasePart
	local gap = if camPos then (hrp.Position - camPos).Magnitude else 0
	if gap > OTHER_RANGE then
		hideFollower(f)
		return
	end
	f.every = if gap > FAR and low() then FAR_STEP else OTHER_STEP
	rig.blind = low() and f.player ~= LocalPlayer
	local hum = char:FindFirstChildOfClass("Humanoid")
	local hcf = hrp.CFrame
	local s = f.scale
	if inFlight then
		-- trail behind the flyer: spring the offset relative to the body so the lag never grows with speed
		-- a big one keeps its place while a hit rolls its player over: turning with him it swung round before him and hid him
		local frame = if f.big > 0 then CFrame.lookAlong(Vector3.zero, hcf.LookVector) else hcf
		local want = frame:VectorToWorldSpace(Vector3.new(f.side - 1, f.lift, 7.2 - f.hz)) -- a long pet is ahead, never back into the chase cam
		if not f.wasFlight or f.snap then
			f.rel = if f.snap then want else f.pos - hrp.Position
			f.relVel = Vector3.zero
			f.rot = hcf.Rotation
			f.wasFlight = true
			f.snap = false
		end
		for _ = 1, 2 do -- (in two halves: at ten frames a second a whole one threw it farther every time)
			f.relVel += ((want - f.rel) * 90 - f.relVel * 16) * dt / 2
			f.rel += f.relVel * dt / 2
		end
		f.pos = hrp.Position + f.rel
		f.vel = Vector3.zero
		-- he lies forward in the air (his own front looks at the ground), a creature does not: its nose follows the way they really go
		local way = hrp.Position - (f.was or hrp.Position)
		local flat = math.sqrt(way.X * way.X + way.Z * way.Z)
		f.was = hrp.Position
		if flat > 4 * dt then
			local yaw = yawOf(way)
			local head = f.head or yaw -- the way of the last seconds: from it the nose turns 20 degrees at most, or a long one would fly athwart when he darts aside
			local off = (yaw - head + math.pi) % (2 * math.pi) - math.pi
			f.head = head + off * math.min(1, 0.8 * dt)
			f.rot = f.rot:Lerp(CFrame.fromEulerAnglesYXZ(0.8 * math.clamp(math.atan2(way.Y, flat), -0.6, 0.6), head + math.clamp(off, -0.35, 0.35), 0), 1 - math.exp(-7 * dt))
		end
	else
		-- big pets walk level with the player so the follow camera still sees them; the launch pad's camera is low and close, so
		-- there a tall one stands ten studs ahead
		local mine, cam = f.player == LocalPlayer, workspace.CurrentCamera
		local aiming = mine and ctx ~= nil and ctx.State.FlightState == "Aiming"
		local back = 5.1 - f.hz - (if aiming then 10 else 3) * f.big
		if aiming or f.snap or f.big == 0 then
			f.hand = 1
		elseif mine and cam then -- a tall one takes his other side when this one points at his camera: it swung through the picture at every turn
			local eye, at = hcf:PointToObjectSpace(cam.CFrame.Position), hcf:PointToObjectSpace(f.pos)
			local toward = f.hand * eye.X / math.max(1, math.sqrt(eye.X * eye.X + eye.Z * eye.Z)) -- 1: the camera is on its side
			local here = Vector3.new(at.X - f.hand * f.side, 0, at.Z - back).Magnitude + 1.2 * f.side * math.max(0, toward)
			local there = Vector3.new(at.X + f.hand * f.side, 0, at.Z - back).Magnitude + 1.2 * f.side * math.max(0, -toward)
			if there < here - 1 then
				f.hand = -f.hand
			end
		end
		local p = (hcf * CFrame.new(f.hand * f.side, 0, back)).Position
		local gy = feetY(hrp, hum)
		local run = hrp.AssemblyLinearVelocity
		f.still = if run.X * run.X + run.Z * run.Z < 4 then (f.still or 0) + dt else 0
		local target = Vector3.new(p.X, if aloft(f, rig) then gy + 1.6 + 0.5 * s else gy, p.Z)
		if f.snap or (f.pos - target).Magnitude > 60 then
			f.pos = target
			f.vel = Vector3.zero
			f.rot = CFrame.Angles(0, yawOf(hcf.LookVector), 0)
			f.snap = false
		end
		f.wasFlight, f.was, f.head = false, nil, nil
		-- it takes nearly all of the player's own speed along: else a run left it six studs behind its place, right before the camera
		local own = hrp.AssemblyLinearVelocity
		local accel = (target - f.pos) * 60 - (f.vel - Vector3.new(own.X, 0, own.Z) * 0.85) * 13
		f.vel += accel * dt
		f.pos += f.vel * dt
		local horiz = Vector3.new(f.vel.X, 0, f.vel.Z)
		local yaw = if horiz.Magnitude > 2 then yawOf(horiz) else yawOf(hcf.LookVector)
		f.rot = f.rot:Lerp(CFrame.Angles(0, yaw, 0), 1 - math.exp(-8 * dt))
	end
	local speed = Vector3.new(f.vel.X, 0, f.vel.Z).Magnitude
	-- Day 10: legs and wings. The ground it covers drives its steps; carried along in a flight it gallops on the air
	local a = rig.gait
	local yawNow = yawOf(f.rot.LookVector)
	a.ds = if speed > 0.8 then speed * dt else 0
	a.dyaw = (yawNow - f.yaw + math.pi) % (2 * math.pi) - math.pi
	f.yaw = yawNow
	a.air = if inFlight or aloft(f, rig) then math.min(1, a.air + dt * 2.5) else math.max(0, a.air - dt * 2)
	a.flown = if inFlight then 1 else 0
	a.fast = speed > (if a.fast then 1.1 else 1.35) * PetGait.Speed(a, false)
	a.calm = false
	if not rig.model.Parent then
		rig.model.Parent = followFolder
	end
	-- Day 8: species personality; tricks only while the pet stands still on foot, a light layer and aura in flight
	local off = IDENT
	if rig.style then
		local dist = if camPos then (hrp.Position - camPos).Magnitude else 0
		local lod = if dist < STYLE_NEAR then 0 elseif dist <= OTHER_RANGE then 1 else 2
		rig.style.busy = rig.move ~= nil and rig.move.on
		off = rig.style:Step(now, lod, not inFlight and speed <= 1.5, inFlight)
		a.loose = rig.style.trickT ~= nil
	end
	if rig.move then
		if inFlight then
			rig.move:Stop()
		else
			rig.move:Idle(now, speed <= 1.5 and gap < STYLE_NEAR)
		end
	end
	local body = PetGait.Step(a, dt, now, rig.style)
	poseRig(rig, CFrame.new(f.pos) * f.rot, body * off)
	local al = glass(f, rig, f.pos, math.max(f.hx, f.hz), dt)
	if al < 1 or f.faded then
		f.faded = al < 1
		for _, part in rig.parts do
			part.LocalTransparencyModifier = 1 - al
		end
	end
end

-- pens -------------------------------------------------------------------------------------------------------

local function clearDisplay(ped: BasePart)
	local d = displays[ped]
	if not d then
		return
	end
	displays[ped] = nil
	local i = table.find(displayList, d)
	if i then
		table.remove(displayList, i)
	end
	PetPenLife.Detach(d)
	stopMove(d.rig)
	if d.rig.style then
		d.rig.style:Destroy()
	end
	d.rig.model:Destroy()
	if d.twin then
		d.twin.model:Destroy()
	end
	local sign = ped:FindFirstChild("Sign")
	if sign and sign:IsA("BillboardGui") then
		sign.Adornee = nil
		sign.Size = UDim2.fromScale(7, 3)
	end
end

-- a pen space's pet as its pedestal says; scale = the size its pen has room for. True when a model was built
local function refreshPedestal(ped: BasePart, scale: number, seat: (d: Display) -> ()): boolean
	local was, species = displays[ped], ped:GetAttribute("PetSpecies")
	if not ped:IsDescendantOf(workspace) or type(species) ~= "string" or species == "" then
		clearDisplay(ped)
		return false
	end
	local mut = ped:GetAttribute("PetMut")
	local def = PetsConfig.Get(species)
	local rarity = ped:GetAttribute("PetRarity")
	if type(rarity) ~= "string" or not PetsConfig.Rarities[rarity] then
		rarity = if def then def.Rarity else "Common"
	end
	local plot, slot = tonumber(ped:GetAttribute("PlotIndex")), tonumber(ped:GetAttribute("Slot"))
	local key = string.format("%s %.3f %s %s", species, scale, tostring(mut), rarity)
	if was and was.key == key then
		seat(was)
		return false
	end
	clearDisplay(ped)
	if not (plot and slot and WorldConfig.Plots[plot] and WorldConfig.PedestalLayout[slot]) then
		return false
	end
	local model = M.BuildPetModel(species, scale, if type(mut) == "string" then mut else "None")
	local frame = WorldConfig.PlotCFrame(plot) + Vector3.new(0, ped.Position.Y - ped.Size.Y / 2 + 0.05, 0) -- the slab's top
	local pos = (frame * CFrame.new(WorldConfig.PedestalLayout[slot].U, 0, WorldConfig.PedestalLayout[slot].V)).Position
	model:PivotTo(CFrame.new(pos))
	model:SetAttribute("TierAura", rarity) -- Pets/TierAura reads it: what this rarity does to the pen round the pet
	model.Parent = pedFolder
	local boxCF, ext = model:GetBoundingBox()
	local top = boxCF.Y + ext.Y / 2
	-- client-local: WorldBillboards lifts the sign this far over the part it hangs on
	ped:SetAttribute("ShownTop", top - (if model.PrimaryPart then model.PrimaryPart.Position.Y else pos.Y))
	local signK = math.clamp((top - pos.Y) / 8, 1, 2) -- a giant's name is read from farther away
	local rig = makeRig(model)
	rig.move = CreatureMoves.New(rig, model, species) -- PetPenLife plays it: in a rest, or when somebody taps the pet
	if rig.move then
		rig.move.mine = function()
			return LocalPlayer ~= nil and LocalPlayer:GetAttribute("AssignedPlotIndex") == ped:GetAttribute("PlotIndex")
		end
	end
	rig.style = PetStyles.Attach(model, species, "Pedestal", scale)
	if rig.style then
		rig.style.auto = false -- Day 21: a pen pet's tricks are its tier's acts now (PetPenLife); the style keeps its aura
	end
	local a = rig.gait
	local airborne = a.home == "air" or a.home == "hover"
	a.air = if airborne then 1 else 0
	local kind = PetsConfig.Like(rarity)
	rig.show = CreatureMoves.New(rig, model, kind) -- the two rarest have a show of their own in the pen
	local pause = if kind == "Rare" or kind == "Epic" then 0.7 else 0 -- the Show-offs' shake halfway (PetPenLife)
	local walk = PenWalk.New(plot, slot, species, math.max(ext.X, ext.Z) / 2, PetGait.Speed(a, false), PetGait.Speed(a, true), pause)
	walk.top = if rig.show then 0 else nil
	local d: Display = {
		rig = rig, plot = plot, walk = walk, frame = frame,
		alt = (2.2 + 2.3 * PenWalk.Rnd(walk.seed, 0, 8)) * math.sqrt(scale),
		last = os.clock(), n = walk.n, walked = walk.walked, x = walk.x, z = walk.z, gx = 0, gz = 0, px = 0, pz = 0, over = 0, yaw = walk.face or 0,
		dist = math.huge, near = false, turnBy = 0, ped = ped, species = species, rarity = rarity, life = nil, pl = nil,
		key = key, up = 0, top = top - pos.Y + 1.4 + 2.06 * signK, sp = 0, away = 0, clear = 1, thin = 0,
		scale = scale, mut = if type(mut) == "string" then mut else "None", legs = (asset("PetsFar", species) or model):FindFirstChildWhichIsA("Bone", true) ~= nil, twin = nil, far = 0,
	}
	if was and was.species == species then -- its pen has less or more room now: it goes on from where it stood
		d.x, d.z, d.yaw, d.up = was.x, was.z, was.yaw, was.up
		walk.x, walk.z, walk.yaw, walk.begun = was.x, was.z, was.yaw, true
		a.air = was.rig.gait.air
		seat(d)
	else
		seat(d)
		d.x, d.z, d.px, d.pz, d.yaw = walk.x, walk.z, 0, 0, walk.face or 0
	end
	displays[ped] = d
	table.insert(displayList, d)
	if kind == "Legendary" or kind == "Mythic" then
		PetPenLife.Attach(d, species, rarity) -- at once: the pen's rock comes with it
	end
	local sign = ped:FindFirstChild("Sign")
	if sign and sign:IsA("BillboardGui") then
		sign.Adornee = model.PrimaryPart -- the label goes where the pet goes
		sign.Size = UDim2.fromScale(4.8 * signK, 2.06 * signK) -- ten of them move about: smaller than a nest's own sign
	end
	return true
end

-- how wide, long and high a creature is at size Normal; nil for a pet of the old kind
local boxes: { [string]: Vector3 } = {}
local function boxOf(species: string): Vector3?
	if not boxes[species] then
		local pets = ReplicatedStorage:FindFirstChild("Assets") and ReplicatedStorage.Assets:FindFirstChild("Pets")
		local m = pets and pets:FindFirstChild(species)
		if not (m and m:IsA("Model") and m:GetAttribute("GameHeight")) then
			return nil
		end
		local _, size = m:GetBoundingBox()
		boxes[species] = size / m:GetScale()
	end
	return boxes[species]
end

-- free grass for the Legends' rock, as far back as there is any
local function rockSpot(places: { [any]: PetsConfig.PenPlace }): Vector3?
	for z = 12, -12, -2 do
		for _, x in { -4, 4, 0, -8, 8, -12, 12 } do
			local ok = true
			for _, p in places do
				local dx, dz = math.max(0, math.abs(x - p.X) - p.W / 2 - p.JX), math.max(0, math.abs(z - p.Z) - p.L / 2 - p.JZ)
				ok = ok and dx * dx + dz * dz > 4.4 * 4.4
			end
			if ok then
				return Vector3.new(x, 0, z)
			end
		end
	end
	return nil
end

-- The pets of a pen share its room (PetsConfig.PenScales), so whenever one of them changes the whole pen is worked out
-- again; a pet whose size stays is not touched. One model a frame. PenTop (client-local, on the plot): how high its pets
-- reach with their name signs; WorldBillboards hangs the owner's face and name over it.
local penTurn: { [number]: number } = {}
local pens: { [number]: PenWalk.Pen } = {} -- plot -> how its pets go about
local function queuePen(ped: BasePart)
	local plot, plotModel = tonumber(ped:GetAttribute("PlotIndex")), ped.Parent
	if not plot then
		return
	end
	local turn = (penTurn[plot] or 0) + 1
	penTurn[plot] = turn
	task.defer(function()
		if penTurn[plot] ~= turn then
			return
		end
		local peds: { BasePart }, pets = {}, {}
		local small = ctx ~= nil and ctx.State.Settings.NormalSizePets == true -- the setting "Pets Normal Size"
		for p in pedestalConns do
			if p:GetAttribute("PlotIndex") == plot then
				table.insert(peds, p)
				local species = p:GetAttribute("PetSpecies")
				if type(species) == "string" and species ~= "" then
					local box = boxOf(species)
					pets[p] = { Species = species, Scale = if small then 1 else tonumber(p:GetAttribute("PetScale")) or 1,
						Slot = tonumber(p:GetAttribute("Slot")) or 0, W = box and box.X, L = box and box.Z, H = box and box.Y }
				end
			end
		end
		table.sort(peds, function(x, y)
			return (tonumber(x:GetAttribute("Slot")) or 0) < (tonumber(y:GetAttribute("Slot")) or 0)
		end)
		local drawn, places = PetsConfig.PenScales(pets)
		local sky, legend = 0, false
		for p, k in drawn do
			sky = math.max(sky, (pets[p].H or 5) * k + 1)
			local rarity = p:GetAttribute("PetRarity")
			local kind = PetsConfig.Like(rarity)
			legend = legend or kind == "Legendary" or kind == "Mythic"
		end
		local rock = if legend then rockSpot(places) else nil
		PetPenLife.Rock(plot, rock)
		local key = {}
		for _, p in peds do
			local at = places[p]
			table.insert(key, if at then string.format("%s %.2f %.2f %.2f", pets[p].Species, drawn[p], at.X, at.Z) else "-")
		end
		local packed = table.concat(key, " ")
		local function seat(d: Display)
			local w, place = d.walk, places[d.ped]
			if place then
				PenWalk.Seat(w, place, if d.rig.gait.home == "ground" then 0 else sky, packed, rock)
				PenWalk.At(w, workspace:GetServerTimeNow())
				d.n, d.walked, d.px, d.pz, d.over = w.n, w.walked, d.x - w.x, d.z - w.z, os.clock() + 4
			end
		end
		for _, p in peds do
			if penTurn[plot] ~= turn then
				return -- it changed again meanwhile: that turn does the rest
			end
			-- another pet on its place (2027-01-01): the one that stands there stays until the new one's meshes are in memory
			local was, species = displays[p], p:GetAttribute("PetSpecies")
			local src = if was and type(species) == "string" and species ~= was.species then asset("Pets", species) else nil
			local t0 = os.clock()
			while src and not inMemory(src) and os.clock() - t0 < PATIENCE do
				task.wait(0.1)
				if penTurn[plot] ~= turn then
					return
				end
			end
			if pedestalConns[p] and refreshPedestal(p, drawn[p] or 1, seat) then
				RunService.Heartbeat:Wait()
			end
		end
		local walks = {}
		for _, p in peds do
			local d = displays[p]
			if d and places[p] then
				table.insert(walks, d.walk)
			end
		end
		pens[plot] = PenWalk.Pen(plot, walks)
		local top = 0
		for _, d in displayList do
			if d.plot == plot then
				top = math.max(top, d.top + (if d.rig.gait.home == "ground" then 0 else d.alt))
			end
		end
		if plotModel then
			plotModel:SetAttribute("PenTop", top)
		end
	end)
end

-- a nest: solid when its space is unlocked, a ghost for the owner while it is not, hidden from everyone else. A space
-- that opens while somebody is near pops its nest in.
local function styleNest(ped: BasePart, pop: boolean)
	local parent, k = ped.Parent, string.match(ped.Name, "%d+$")
	local nest = if parent and k then parent:FindFirstChild("PedestalVisual_" .. k) else nil
	if not nest then
		return
	end
	local open = ped:GetAttribute("Unlocked") ~= false
	local mine = LocalPlayer ~= nil and LocalPlayer:GetAttribute("AssignedPlotIndex") == ped:GetAttribute("PlotIndex")
	local see = if open then 0 elseif mine then 0.6 else 1
	for _, d in nest:GetDescendants() do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = see
		end
	end
	if nest:IsA("BasePart") then
		nest.LocalTransparencyModifier = see
	end
	local cam = workspace.CurrentCamera
	if pop and open and nest:IsA("Model") and cam and (cam.CFrame.Position - ped.Position).Magnitude < 60 then
		local full = nest:GetScale()
		M.PlayRevealBurst(ped.Position + Vector3.new(0, 1, 0), "Common")
		local t0 = os.clock()
		while nest.Parent do
			local u = math.min(1, (os.clock() - t0) / 0.35)
			local v = u - 1
			nest:ScaleTo(full * math.max(0.2, 0.2 + 0.8 * (1 + 2.7 * v * v * v + 1.7 * v * v))) -- overshoots a little, settles
			if u >= 1 then
				break
			end
			RunService.Heartbeat:Wait()
		end
	end
end

local function hookPedestal(ped: BasePart)
	if pedestalConns[ped] then
		return
	end
	local conns: { RBXScriptConnection } = {}
	pedestalConns[ped] = conns
	for _, a in { "PetSpecies", "PetScale", "PetMut", "PetRarity", "PlotIndex" } do
		table.insert(conns, ped:GetAttributeChangedSignal(a):Connect(function()
			queuePen(ped)
		end))
	end
	table.insert(conns, ped:GetAttributeChangedSignal("Unlocked"):Connect(function()
		styleNest(ped, true)
	end))
	if LocalPlayer then
		table.insert(conns, LocalPlayer:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(function()
			queuePen(ped)
			styleNest(ped, false)
		end))
	end
	task.defer(styleNest, ped, false)
	queuePen(ped)
end

local function unhookPedestal(ped: BasePart)
	local conns = pedestalConns[ped]
	if conns then
		for _, c in conns do
			c:Disconnect()
		end
		pedestalConns[ped] = nil
	end
	clearDisplay(ped)
end

local function isPedestal(d: Instance): boolean
	return d:IsA("BasePart") and string.match(d.Name, "^Pedestal_%d+$") ~= nil
end

local function watchPlots(plots: Instance)
	for _, d in plots:GetDescendants() do
		if isPedestal(d) then
			hookPedestal(d :: BasePart)
		end
	end
	plots.DescendantAdded:Connect(function(d)
		if isPedestal(d) then
			hookPedestal(d :: BasePart)
		end
	end)
	plots.DescendantRemoving:Connect(function(d)
		if d:IsA("BasePart") and pedestalConns[d] then
			unhookPedestal(d)
		end
	end)
end

local function nearPlayer(at: Vector3, range: number): BasePart?
	local best, bestD = nil, range
	for _, p in Players:GetPlayers() do
		local hrp = if p.Character then p.Character:FindFirstChild("HumanoidRootPart") else nil
		if hrp and hrp:IsA("BasePart") then
			local m = (hrp.Position - at).Magnitude
			if m < bestD then
				best, bestD = hrp, m
			end
		end
	end
	return best
end

local plotPets: { [number]: { Display } } = {} -- this frame's pets by plot (stepPens fills it)

-- One crowd (owner, 2026-12-23: sizes up to 7x): a pet in another one's way goes aside, by the other one's weight: a small
-- pet walks round a giant, a giant hardly moves for a small one, and everybody makes room for a player. Nobody passes the
-- fence. Local and cosmetic: the schedule itself is the same on every client. tx, tz = where its walk and its act want it
-- 2026-12-27: measured by the ground each really covers as it stands (a long narrow creature is not a circle), turned as it is
local CROWD, EDGE, BIG = PenWalk.TIGHT, 17, 6 -- how near two may come (share of their sizes); the fence stands 17 studs out; a giant's half length
local function ground(d: Display)
	local c, s, w = math.abs(math.cos(d.yaw)), math.abs(math.sin(d.yaw)), d.walk
	d.gx, d.gz = w.hw * c + w.hl * s, w.hl * c + w.hw * s
end
local function reach(d: Display, ax: number, az: number): number -- half of it along the way ax, az
	local c, s = math.cos(d.yaw), math.sin(d.yaw)
	return d.walk.hw * math.abs(ax * c - az * s) + d.walk.hl * math.abs(ax * s + az * c)
end
local function crowd(d: Display, dt: number, tx: number, tz: number)
	local w = d.walk
	local L = if d.lifeOn then d.pl else nil
	local m = math.sqrt(d.px * d.px + d.pz * d.pz)
	if m > 0 then -- back to its own way, no faster than it runs
		local k = math.max(0, 1 - math.min(1.5 * dt, 1.2 * w.runSpeed * dt / m))
		d.px, d.pz = d.px * k, d.pz * k
	end
	if L and L.held then
		return -- on the rock or in its leap: the others get out of its way
	end
	local x, z = tx + d.px, tz + d.pz
	local x0, z0 = x, z
	local busy = L ~= nil and L.travel > 0 and w.free -- off its walk for an act: only a giant or a much bigger one is in its way
	local g = math.min(1, dt * 16)
	local wide, long = d.gx, d.gz
	for _, o in plotPets[d.plot] do
		local half = o.walk.half
		if o ~= d and (not busy or half > math.min(BIG, 1.5 * w.half)) and d.up < o.up + 0.9 * o.rig.h and o.up < d.up + 0.9 * d.rig.h
			and not (L and L.play and o.pl and o.pl.play == L.play) then
			local dx, dz = x - o.x, z - o.z
			local inX, inZ = CROWD * (wide + o.gx) - math.abs(dx), CROWD * (long + o.gz) - math.abs(dz)
			if inX > 0 and inZ > 0 then -- out by the shortest way: across or along one of the two
				local least, ux, uz = math.huge, 0, 0
				for _, yaw in { d.yaw, o.yaw } do
					local c, s = math.cos(yaw), math.sin(yaw)
					for n = 1, 2 do
						local ax, az = if n == 1 then c else s, if n == 1 then -s else c
						local side = (tx - o.x + o.px) * ax + (tz - o.z + o.pz) * az -- where the two belong: pushed past each other they find round again
						local to = if side == 0 then (if w.seed > o.walk.seed then 1 else -1) else math.sign(side)
						local deep = CROWD * (reach(d, ax, az) + reach(o, ax, az)) - to * (dx * ax + dz * az)
						if deep < least then
							least, ux, uz = deep, ax * to, az * to
						end
					end
				end
				if least > 0 then
					local k = g * half * half / (half * half + w.half * w.half)
					x += k * least * ux
					z += k * least * uz
				end
			end
		end
	end
	if d.near and d.rig.gait.air <= 0.5 then
		local hrp = nearPlayer(d.frame * Vector3.new(x, 2, z), w.half + 3)
		if hrp then
			local rel = d.frame:PointToObjectSpace(hrp.Position)
			local dx, dz = x - rel.X, z - rel.Z
			local far = math.max(0.1, math.sqrt(dx * dx + dz * dz))
			local k = math.max(0, w.half + 2 - far) / far * math.min(1, dt * 5)
			x += dx * k
			z += dz * k
		end
	end
	local sx, sz = x - x0, z - z0
	local step, most = math.sqrt(sx * sx + sz * sz), 2 * w.runSpeed * dt
	if step > most then
		x, z = x0 + sx / step * most, z0 + sz / step * most
	end
	local limX, limZ = math.max(0, EDGE - wide), math.max(0, EDGE - long)
	d.px, d.pz = math.clamp(x, -limX, limX) - tx, math.clamp(z, -limZ, limZ) - tz
end

-- what PetPenLife.Step reads about the world (filled once a frame by stepPens, place and mates per pet)
local penCtx = { hrp = nil :: BasePart?, place = CFrame.new(), mates = {} :: { Display }, inView = true, sfx = petSfx,
	shake = function(m: number, s: number)
		if ctx then
			ctx.State.Signals.CameraShake:Fire(m, s)
		end
	end, camPos = Vector3.zero, reduced = false }

-- a pet leaves the life layer: lids hidden, sizes back, its act and its effects end
local function handBack(d: Display)
	d.lifeOn = false
	glass(d, d.rig, Vector3.zero, 0, 0)
	restLife(d.rig, CFrame.new(), false)
	PetPenLife.Rest(d)
	stopMove(d.rig)
	if d.faded and not d.ghost then
		for _, part in d.rig.parts do
			part.LocalTransparencyModifier = 0
		end
	end
	d.faded = false
end

-- the far twin's legs walk, its wings beat, its tail sways: one turn each, about the bones inside its one mesh
local TWIN_BONES = 80 -- studs (d.dist): farther away nobody sees it
local function swing(d: Display, twin: Twin, air: number, moving: boolean, t: number)
	local a = d.rig.gait
	local W = a.plan.Wing
	local beat = math.rad(0.4 * (W.up + W.down)) * math.sin(math.pi * 2 * W.hz * t / math.sqrt(math.max(0.5, a.h / 8)))
	for _, k in twin.bones do
		local q = IDENT
		if k.limb then
			q = if moving and air < 0.5 then PetGait.Afar(a, k.limb, d.walk.walked) else IDENT
		elseif k.side then
			q = if air > 0.5 then CFrame.Angles(0, 0, k.side * beat) else IDENT
		else
			q = CFrame.Angles(0, 0.16 * math.sin(1.9 * t), 0)
		end
		if q ~= k.q then
			q = k.q:Lerp(q, 0.6)
			k.q = q
			k.b.Transform = k.inv * q * k.r
		end
	end
end

-- one pen pet this frame; lod 0 near (legs, personality), 1 middle (legs, half the personality), 2 far (one piece)
-- Day 21 (PERF board v1-06): life 1 = the full life layer (PetPenLife), 2 = its cheap layer, nil = none (as before)
local function posePen(d: Display, now: number, server: number, lod: number, reduced: boolean, life: number?)
	local dt = math.clamp(now - d.last, 1 / 240, 0.35)
	local seen = now - d.last < 0.5
	d.last = now
	local rig, w = d.rig, d.walk
	local a, st = rig.gait, rig.style
	local live = (life or 0) > 0
	if live and not d.life then
		PetPenLife.Attach(d, d.species, d.rarity)
	end
	if d.life then
		if live then
			d.life.cheap = life == 2
		elseif d.lifeOn then
			handBack(d)
		end
	end
	d.lifeOn = live
	local ox, oz = d.x, d.z
	local wx, wz = w.x, w.z
	PenWalk.At(w, server)
	local act = if reduced and not w.moving then "sit" else w.act
	local face = w.face or 0
	local ds = if w.n == d.n then w.walked - d.walked else 0
	d.n, d.walked = w.n, w.walked
	if seen and (wx - w.x) ^ 2 + (wz - w.z) ^ 2 > (2 * w.runSpeed * dt + 0.5) ^ 2 then -- the pen's plan began anew: it walks over to where it is wanted now
		d.px, d.pz, d.over = d.px + wx - w.x, d.pz + wz - w.z, now + 4
	end
	local flies = w.moving and w.lift > 0 -- on its round over the others; when that is over it comes down as it will stand
	local lx, lz = 0, 0
	if live then -- the tier's acts in the rests, its detours (to the fence, a leap, a blink-step) and its turns
		penCtx.place = d.place or (d.frame * CFrame.new(w.x + d.px, 0, w.z + d.pz) * CFrame.Angles(0, d.yaw, 0))
		penCtx.reduced = reduced
		local mates = penCtx.mates
		table.clear(mates)
		for _, o in plotPets[d.plot] do
			if o ~= d and o.pl then
				table.insert(mates, o)
			end
		end
		local fy: number?
		lx, lz, fy = PetPenLife.Step(d, dt, now, penCtx)
		if fy then
			face = fy
		end
	end
	local away = if live then d.pl.travel else 0 -- 1: off its walk, at the act's own spot
	if away > d.away then -- the act's spot was taken where it really stands, so what had pushed it there is in it
		local k = (1 - away) / (1 - d.away)
		d.px, d.pz = d.px * k, d.pz * k
	end
	d.away = away
	crowd(d, dt, w.x + lx, w.z + lz)
	d.x, d.z = w.x + lx + d.px, w.z + lz + d.pz
	local shoved = d.px * d.px + d.pz * d.pz > 0.04
	local off0 = away > 0 or shoved or (live and d.pl.side)
	if off0 then -- its feet follow the way it really goes (a blink-step is no way), and so does its nose
		local mx, mz = d.x - ox, d.z - oz
		local m = math.sqrt(mx * mx + mz * mz)
		ds = if m > 0.2 * dt and m < 45 * dt then m else 0
		if shoved and away <= 0 and ds > 1.2 * dt and not w.back and not flies then
			face = math.atan2(-mx, -mz)
		end
	end
	d.sp += (ds / dt - d.sp) * math.min(1, dt * 8)
	-- it turns no farther than the room beside it allows, or it would push the others about; also while it is pushed: turned aside a large one reaches over the
	-- fence, which pushes it, and two of them stayed in each other for a minute
	if not flies and (away <= 0 or not w.free) and (d.px * d.px + d.pz * d.pz < 2 or now > d.over) then
		local base, room = w.base, w.turn
		if away > 0 and d.pl.base then -- it was stopped on its way
			base, room = d.pl.base, d.pl.room
		end
		face = base + math.clamp((face - base + math.pi) % (2 * math.pi) - math.pi, -room, room)
	end
	-- in the air or on the ground
	local want = 0
	if w.lift > 0 then
		want = 1 -- its round over the others
	elseif a.home == "hover" then
		want = 1
	elseif a.home == "air" then
		want = if reduced or (act == "sit" and w.home) then 0 else 1
	elseif a.home == "both" and not reduced then
		want = if (act == "sit" and w.home) or PenWalk.Rnd(w.seed, math.floor(w.n / 4), 7) < 0.5 then 0 else 1
	end
	a.air += math.clamp(want - a.air, -dt / 0.8, dt / 0.8)
	local sitting = act == "sit" and (reduced or (w.u > 0.4 and w.u < PenWalk.SLOT - 0.7))
	if live then
		local L = d.life
		a.sit = if not L.planted then 0 elseif L.d.lie > 0.5 then 2 elseif L.d.sit > 0.5 then 1 else 0
	else
		a.sit = if sitting then (if PenWalk.Rnd(w.seed, w.n, 6) < 0.33 and not w.home then 2 else 1) else 0
	end
	a.fast, a.calm = off0 and d.sp > 1.35 * w.speed, reduced and not w.moving
	a.stride = if off0 then nil elseif w.moving then w.dist / math.max(1, math.floor(w.dist / PetGait.Stride(a, false) + 0.5)) else nil
	local air = a.air * a.air * (3 - 2 * a.air)
	local y = d.alt * (if a.home == "hover" and sitting then 0.6 else 1) * air + w.lift + (if reduced then 0 else PetPenLife.Hop(d))
	d.up = y + (if live then d.life.d.y * d.life.k else 0)
	-- it turns at its own pace, a giant slower
	local dy = (face - d.yaw + math.pi) % (2 * math.pi) - math.pi
	local slow = if w.walked > 0 and w.moving then 1 else math.sqrt(math.max(1, rig.h / 8)) -- on its way it keeps to the way
	local turn, most = (if away > 0 then 12 else 7) / slow, (if away > 0 then 9 else 5) / slow
	dy = math.clamp(dy * (1 - math.exp(-dt * turn)), -most * dt, most * dt)
	d.yaw += dy
	ground(d)
	a.ds, a.dyaw = if w.back and not off0 then -ds else ds, dy
	a.loose = false
	if st and live then
		st.busy = rig.move ~= nil and rig.move.on
		st:Glow(now)
	elseif st and st.last ~= nil then -- Day 21 (PERF board): the middle and far pets keep their breath and their walk
		st:Sleep()
	end
	local cf = d.frame * CFrame.new(d.x, y, d.z) * CFrame.Angles(0, d.yaw, 0)
	d.place = cf
	local twin = d.twin
	if twin and twin.shut and d.far > 0 and (air > 0.5) == (string.find(twin.parts[1].Name, "Shut") ~= nil) then -- it rises, or it has landed: the one with the other wings
		local new = twin.shut
		for _, p in twin.parts do
			p.Parent = nil
		end
		for _, p in new.parts do
			p.LocalTransparencyModifier, p.Parent = twin.parts[1].LocalTransparencyModifier, new.model
		end
		d.twin, twin = new, new
	end
	if twin and d.far > 0 then -- all it does out there: it bobs as it walks, and sways as it hovers
		local h, t = rig.h, now + w.seed
		local stepped = math.pi * w.walked / PetGait.Stride(a, false)
		local bob = if reduced then IDENT elseif air > 0.5 then CFrame.new(0, 0.02 * h * math.sin(1.7 * t), 0) elseif ds > 0
			then CFrame.new(0, 0.03 * h * math.abs(math.sin(stepped)), 0) * CFrame.Angles(0, 0, 0.04 * math.sin(stepped)) else IDENT
		for i, p in twin.parts do
			local n = #moveParts + 1
			moveParts[n], moveCFs[n] = p, cf * bob * twin.offs[i]
		end
		if d.dist < TWIN_BONES and not reduced then
			swing(d, twin, air, ds > 0, t)
		end
		if d.far >= 1 then
			if rig.root > 0 then -- its rarity's mark lies where the root is
				local n = #moveParts + 1
				moveParts[n], moveCFs[n] = rig.parts[rig.root], cf * rig.offsets[rig.root]
			end
			return
		end
	end
	if live then -- the style keeps its aura; the life layer poses the rest
		poseLife(rig, cf, PetGait.Step(a, dt, now, nil), d.life, false)
		local al = d.life.d.alpha * glass(d, rig, d.frame * Vector3.new(d.x, d.up, d.z), w.half, dt)
		if not d.ghost and (al < 0.999 or d.faded) then -- the Secret's blink-step fades it (as ghostPen does)
			d.faded = al < 0.999
			for _, part in rig.parts do
				part.LocalTransparencyModifier = 1 - al
			end
		end
		return
	end
	poseRig(rig, cf, PetGait.Step(a, dt, now, nil), lod >= 2, true)
end

-- Day 16: while its owner trains, a pen pet standing between the low training camera and the pinwheel (WorldConfig.Train)
-- turns invisible to them, with its name sign (the attribute Ghost, read by WorldBillboards); it comes back as it walks out
local trainingPlot: number? = nil
local function ghostPen(d: Display)
	local on = false
	if trainingPlot == d.plot then
		local T, h = WorldConfig.Train, d.walk.half or 1
		on = d.x > T.Rig.X - 2.5 - h and d.x < T.Spot.X + T.Cam.X + 2.4 + h and d.z < T.Spot.Z + T.Cam.Z + 2.7 + h
	end
	if on ~= (d.ghost == true) then
		d.ghost = on
		local alpha = if on then 1 else 0
		for _, p in d.rig.parts do
			p.LocalTransparencyModifier = alpha
		end
		d.ped:SetAttribute("Ghost", on)
	end
end

-- Day 21 (PERF board v1-06): a pet is posed only while the camera can see it (r = its radius); out of view it stands
-- still and its walk keeps to the server clock
local function inView(eye: CFrame, tx: number, ty: number, p: Vector3, r: number): boolean -- tx, ty: tan of half the view
	local q = eye:PointToObjectSpace(p)
	if q.Z > r then
		return false
	end
	local depth = math.max(-q.Z, 0)
	return math.abs(q.X) <= depth * tx + r and math.abs(q.Y) <= depth * ty + r
end

-- how much of a pet far away is drawn: thin = a crowded far pen fades it out (farther away than the life layer, the glass and the training
-- camera reach), far = its twin comes in over it, then it goes itself
local function fade(d: Display, thin: number, far: number)
	local own = d.far > 0 or far > 0 or d.thin ~= thin
	d.thin, d.far = thin, far
	if own then
		local u = math.max(thin, math.clamp(2 * far - 1, 0, 1))
		for i, p in d.rig.parts do
			p.LocalTransparencyModifier = if i == d.rig.root then thin else u -- the root is invisible anyway: its rarity's mark goes by it (TierAura)
		end
	end
	local twin = d.twin
	if twin then
		local u = math.max(thin, math.clamp(1 - 2 * far, 0, 1))
		for _, p in twin.parts do
			p.LocalTransparencyModifier = u
		end
		local parent = if far > 0 then farFolder else nil
		if twin.model.Parent ~= parent then
			twin.model.Parent = parent
		end
	end
end

local function makeTwin(d: Display): boolean
	local src = asset("PetsFar", d.species)
	if not src then
		return false -- a pet of the old kind
	end
	local m = src:Clone() :: Model
	m.Name = d.species .. "Far" -- its greys go by this name
	scaleModel(m, d.scale)
	applyMutation(m, d.mut, true, d.scale, false)
	local at, twin = m:GetPivot(), { model = m, parts = {}, offs = {}, bones = {}, shut = nil } :: Twin
	local closed: Twin = { model = m, parts = {}, offs = {}, bones = {}, shut = twin } -- the same with its wings folded, for the ground
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") and p ~= m.PrimaryPart then
			if p:GetAttribute("Kind") == "glow" then -- as its own lamps shine in the hub (TierAura dims them)
				for _, q in d.rig.parts do
					if q:GetAttribute("Kind") == "glow" then
						p.Color = q.Color
						break
					end
				end
			end
			local q = if string.find(p.Name, "Shut") then closed else twin
			table.insert(q.parts, p)
			table.insert(q.offs, at:ToObjectSpace(p.CFrame))
			for _, b in p:GetDescendants() do
				local key = string.match(b.Name, "_(%a+)$") -- (the first one, _0, stays)
				if key and b:IsA("Bone") then
					local r, limb = at:ToObjectSpace(b.WorldCFrame).Rotation, nil
					for _, l in d.rig.gait.limbs do
						limb = if d.rig.parts[l.up].Name == key then l else limb
					end
					table.insert(q.bones, { b = b, r = r, inv = r:Inverse(), q = IDENT, limb = limb, side = if key == "WingL" or key == "WingR" then (if b.WorldPosition.X >= at.X then 1 else -1) else nil })
				end
			end
		end
	end
	if #closed.parts > 0 then
		twin.shut = closed
		for _, p in closed.parts do
			p.Parent = nil
		end
	end
	if d.place then
		for i, p in twin.parts do
			p.CFrame = d.place * twin.offs[i]
		end
	end
	d.twin = twin
	return true
end
-- from how many studs on (d.dist), and on a phone and in Performance Mode; in the other players' pens at three quarters of that. One with bones walks (swing):
-- it may stand in sooner
local FAR_TWIN: { [boolean]: { number } } = { [true] = { 50, 38 }, [false] = { 70, 45 } }

-- how many parts it takes to pose it now
local function cost(d: Display): number
	return if d.far >= 1 and d.twin then #d.twin.parts else #d.rig.parts
end

local rrFar = 0
local penTick = 0
local nearList: { Display } = {}
local function stepPens(now: number, camPos: Vector3, dt: number)
	PetPenLife.Frame(math.min(dt, 0.1)) -- effects already out end also while the pens pause
	local n = #displayList
	if n == 0 then
		return
	end
	if LocalPlayer and LocalPlayer:GetAttribute("UIModalOpen") == true then
		return -- Day 21 (PERF board): a menu over the hub pauses the pens
	end
	local server = workspace:GetServerTimeNow()
	local reduced = false -- Reduce Shakes stills no pet (2027-01-01)
	trainingPlot = if LocalPlayer and LocalPlayer:GetAttribute("Training") == true then tonumber(LocalPlayer:GetAttribute("AssignedPlotIndex")) else nil
	local cam = workspace.CurrentCamera
	local char = LocalPlayer and LocalPlayer.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	penCtx.hrp = if hrp and hrp:IsA("BasePart") then hrp else nil
	penCtx.camPos = camPos
	-- the nearest in view get the life layer: the first PEN_LIFE in full, the next ones its cheap layer
	table.clear(nearList)
	for _, list in plotPets do
		table.clear(list)
	end
	local eye, tx, ty = CFrame.identity, 0, 0
	if cam then
		local vp = cam.ViewportSize
		eye, ty = cam.CFrame, math.tan(math.rad(cam.FieldOfView / 2))
		tx = ty * (if vp.Y > 0 then vp.X / vp.Y else 1.78)
	end
	local light, home = low(), LocalPlayer and LocalPlayer:GetAttribute("AssignedPlotIndex")
	local mid = 0 -- parts of the pets in the middle ring
	local made = false
	for plot, pen in pens do
		pen.still = light and plot ~= home -- Performance Mode: only his own go about
		pen.calm = reduced
	end
	for _, d in displayList do
		local list = plotPets[d.plot]
		if not list then
			list = {}
			plotPets[d.plot] = list
		end
		table.insert(list, d)
		local at = d.frame * Vector3.new(d.x, 0, d.z)
		d.dist = (at - camPos).Magnitude / math.clamp(d.rig.h / 8, 1, 3) -- a giant is seen, and posed, from farther away
		d.seen = not cam or inView(eye, tx, ty, at + Vector3.new(0, d.rig.h * 0.5, 0), (d.walk.half or 1) + d.rig.h * 0.5 + 1)
		d.near = false
		local out = if light and #list > FIRST and d.plot ~= home and d.dist > (if d.thin > 0 then THIN else THIN + 10) then 1 else 0
		local from = FAR_TWIN[d.legs][if light or TOUCH then 2 else 1] * (if d.plot == home then 1 else 0.75)
		local far = if d.dist > (if d.far > 0 then from - 6 else from) then 1 else 0
		if far == 1 and not d.twin and (made or not d.seen or not makeTwin(d)) then
			far = 0
		elseif far == 1 and d.far == 0 then
			made = true -- one new one a frame
			if d.lifeOn then
				handBack(d)
			end
		end
		if d.thin ~= out or d.far ~= far then
			fade(d, d.thin + math.clamp(out - d.thin, -2 * dt, 2 * dt), if d.seen then d.far + math.clamp(far - d.far, -4 * dt, 4 * dt) else far)
		end
		d.seen = d.seen and d.thin < 1
		if d.seen and d.dist <= PEN_MID then
			mid += cost(d)
		end
		if d.lifeOn and not d.seen then
			handBack(d)
		end
		if d.seen and d.far == 0 and (d.dist < PEN_NEAR or (KEEN[d.rarity] and d.dist < PEN_MID)) then -- they notice you from afar
			table.insert(nearList, d)
		elseif d.dist > PEN_RANGE and d.rig.style and d.rig.style.last ~= nil then
			d.rig.style:Sleep() -- Day 8: out of range: aura off and its share of the budget back
		end
	end
	table.sort(nearList, function(x, y)
		return x.dist < y.dist
	end)
	local far = if TOUCH then 1 else 2 -- KEEN ones posed beyond the nearest ones
	local lives, share = if light then PEN_LIFE // 2 else PEN_LIFE, if light then 0.5 else 1
	penTick = 1 - penTick
	for i, d in nearList do
		if i > PEN_NEAR_MAX then
			if not KEEN[d.rarity] or far <= 0 then
				continue
			end
			far -= 1
		end
		d.near = true
		mid -= #d.rig.parts
		if i > lives and i % 2 == penTick and dt < 1 / 45 then
			continue -- the cheap layer runs at 30 Hz: every other frame, every frame on a slow device
		end
		d.rig.blind = light and d.plot ~= home
		d.rig.every = if i <= 2 then 0 elseif i <= lives then 1 / 45 else 1 / 25
		posePen(d, now, server, 0, reduced, if i <= lives then 1 else 2)
		ghostPen(d)
	end
	-- the rest takes turns, each ring of distance with its own share of the part writes
	local budget = share * math.min(PEN_PARTS * 0.62, mid * math.min(1, dt * 30)) -- 30 Hz at most, 15 in Performance Mode
	for _ = 1, n do
		if budget <= 0 then
			break
		end
		rr = rr % n + 1
		local d = displayList[rr]
		if not d.near and d.seen and d.dist <= PEN_MID then
			budget -= cost(d)
			posePen(d, now, server, 1, reduced)
		end
	end
	budget = share * PEN_PARTS * 0.3
	for _ = 1, n do
		if budget <= 0 then
			break
		end
		rrFar = rrFar % n + 1
		local d = displayList[rrFar]
		if not d.near and d.seen and d.dist > PEN_MID and d.dist <= PEN_RANGE then
			budget -= cost(d)
			posePen(d, now, server, 2, reduced)
		end
	end
end

-- frame loop ------------------------------------------------------------------------------------------------------

-- a preview spins only while it can be seen: every GuiObject up to its ScreenGui visible and that gui enabled
local function onScreen(vf: GuiObject): boolean
	local node: Instance? = vf
	while node and not node:IsA("LayerCollector") do
		if node:IsA("GuiObject") and not node.Visible then
			return false
		end
		node = node.Parent
	end
	return node ~= nil and (node :: LayerCollector).Enabled
end

-- a tile can be seen: on screen and inside the scrolling list that holds it
local function tileSeen(vf: GuiObject): boolean
	if not onScreen(vf) then
		return false
	end
	local node = vf.Parent
	while node and not node:IsA("LayerCollector") do
		if node:IsA("GuiObject") and node.ClipsDescendants then
			local p, s = vf.AbsolutePosition, vf.AbsoluteSize
			local cp, cs = node.AbsolutePosition, node.AbsoluteSize
			return p.X + s.X > cp.X and p.X < cp.X + cs.X and p.Y + s.Y > cp.Y and p.Y < cp.Y + cs.Y
		end
		node = node.Parent
	end
	return true
end

local function tileModel(vf: ViewportFrame): Model?
	for _, c in vf:GetChildren() do
		if c:IsA("Model") and c:GetAttribute("SpeciesId") ~= nil then
			return c
		end
	end
	return nil
end

local function tileStop(t: Tile)
	if t.menu then
		if t.rig and t.model and t.model.Parent then
			restLife(t.rig, t.pivot, true)
			pcall(t.menu.After, t.menu, 0) -- the outline copy takes the rest pose too
		end
		t.menu:Destroy()
	end
	t.menu, t.rig, t.actor, t.model, t.offT = nil, nil, nil, nil, nil
end

-- Day 21 (PERF board v1-06, react board v1-03): a grid tile registered by a screen; LiveTile(vf, true) while it is hovered
-- alive (2026-12-29) = all the time, a card's own pet: "quiet", or "hello": it drops in and greets, as the live previews do
function M.RegisterTile(vf: ViewportFrame, alive: string?)
	if tiles[vf] then
		return
	end
	tiles[vf] = { vf = vf, hover = false, alive = alive, untilT = 0, pivot = CFrame.new() }
	local pic = PetPicture.Of(vf)
	if alive == "hello" and pic then
		pic:Drop()
		pic:Pose()
		tiles[vf].greets = 0
	end
	table.insert(tileOrder, vf)
	vf.Destroying:Connect(function()
		local t = tiles[vf]
		if t then
			tileStop(t)
		end
		tiles[vf] = nil
		local i = table.find(tileOrder, vf)
		if i then
			table.remove(tileOrder, i)
		end
	end)
end

function M.LiveTile(vf: ViewportFrame, on: boolean)
	M.RegisterTile(vf)
	local t = tiles[vf]
	t.hover = on
	if on and PetPicture.Of(vf) then
		PetPicture.Of(vf):Hop()
	end
	if t.menu then
		t.menu.hover = on
		if on then
			t.actor:Blink() -- the react board: it blinks as the pointer arrives
		end
	end
end

local TILE_TURN = 3
local TILE_RR = if TOUCH then 1 else 2
local tileNext, tileRR = 0, 0
local function stepTiles(dt: number, now: number, reduced: boolean)
	local n = #tileOrder
	if n == 0 then
		return
	end
	if now >= tileNext then -- two tiles in turn (one on a phone), 3 s each, the hovered one besides
		tileNext = now + TILE_TURN
		local picked = 0
		for _ = 1, n do
			if picked >= TILE_RR then
				break
			end
			tileRR = tileRR % n + 1
			local t = tiles[tileOrder[tileRR]]
			local pic = t and PetPicture.Of(t.vf)
			if t and not t.hover and not t.alive and tileSeen(if pic then pic.Frame else t.vf) and (pic or tileModel(t.vf)) then
				t.untilT = now + TILE_TURN
				picked += 1
			end
		end
	end
	local touched = false -- a phone has two live viewports: the card and one tile
	for _, t in tiles do
		touched = touched or (TOUCH and t.hover)
	end
	for vf, t in tiles do
		local pic = PetPicture.Of(vf)
		local want = (t.hover or t.alive or (now < t.untilT and not touched)) and tileSeen(if pic then pic.Frame else vf)
		if pic then
			local was = t.greets
			if was and want then -- the sounds of PetMenuLife's "enter" and "hello"
				t.greets = was + dt
				if was < 0.3 and was + dt >= 0.3 then
					petSfx("BodyThud", { Volume = 0.3 })
				elseif was + dt >= 1.1 then
					t.greets = nil
					pic:Hop()
					petSfx("PetGreet", { Volume = 0.35 })
				end
			end
			pic:Step(dt, want, reduced)
			continue
		end
		if not want and not t.menu then
			continue
		end
		local model = tileModel(vf)
		if t.menu and model ~= t.model then
			tileStop(t)
		end
		if want and model and not t.menu then
			local species = tostring(model:GetAttribute("SpeciesId"))
			local def = PetsConfig.Get(species)
			local ok, err = pcall(function()
				t.model, t.pivot = model, model:GetPivot()
				local rig = makeRig(model)
				local actor = PetLife.New(rig, species, if def then def.Rarity else "Common", math.random(1, 1000000))
				t.rig, t.actor = rig, actor
				t.menu = PetMenuLife.New({ vf = vf, model = model, rig = rig, cam = vf.CurrentCamera, actor = actor, species = species, rarity = if def then def.Rarity else "Common", sfx = petSfx, tile = true })
				t.menu.hover = t.hover
				if t.hover then
					actor:Blink()
				end
			end)
			if not ok then
				warn("[PetVisualController] tile life " .. species .. ": " .. tostring(err))
				t.menu = nil
				t.untilT = 0
				t.hover = false
			end
		end
		if t.menu then
			t.offT = if want then nil else (t.offT or now)
			if t.offT and now - t.offT > 0.6 then -- settled back after its turn: the static picture again
				tileStop(t)
			else
				t.menu.reduced = reduced
				local ok, err = pcall(function()
					t.menu:Step(dt, true)
					poseLife(t.rig :: Rig, t.pivot, IDENT, t.actor, true)
					t.menu:After(dt)
				end)
				if not ok then
					warn("[PetVisualController] tile life: " .. tostring(err))
					tileStop(t)
					t.untilT, t.hover = 0, false
				end
			end
		end
	end
end

-- creatures on a card that all live at once (UI/EggCard): moved as in the world, breath, wings, mane and eyes, before the camera and in the place
-- the card gave them. every = seconds between two poses; paint: now and then it makes its own move, whose effects the card paints
-- (CreatureMoves, Handle.paint). While a card is out of sight they rest.
-- stage = one ViewportFrame for several of them. Measured 2026-12-29: at the lowest graphics levels (1 to 3, many a phone) Roblox draws one of the
-- ViewportFrames in sight a frame, still ones too, at 4 two, from 7 on all of them; the egg card's 13 got 5 pictures a second each. So the
-- creature is fitted into its own vf first, and moves over to the stage at the same place and size once it has its outline. turn = radians a second: not a creature but
-- a thing that turns (the egg).
local cards: { [ViewportFrame]: any } = {}
function M.CardPet(vf: ViewportFrame, every: number, paint: any?, stage: ViewportFrame?, turn: number?): () -> ()
	local model = if turn then vf:FindFirstChildOfClass("Model") else tileModel(vf)
	if not model then
		return function() end
	end
	if turn then
		cards[vf] = { turn = turn, stage = stage, at = model:GetPivot(), every = every, owed = every, ink = { vf = vf, model = model, rig = {}, cam = vf.CurrentCamera, size0 = {}, v = { rim = 0 } } }
		return function()
			cards[vf] = nil
		end
	end
	local rig = makeRig(model)
	rig.open, rig.every = true, every -- its wings spread
	if paint then
		rig.move = CreatureMoves.New(rig, model, model.Name)
		if rig.move then
			rig.move.paint = paint
		end
	end
	cards[vf] = { rig = rig, stage = stage, at = model:GetPivot(), every = every, owed = math.random() * every, next = os.clock() + 2.5, fly = rig.gait.home == "hover" or rig.gait.home == "air",
		ink = { vf = vf, model = model, rig = rig, cam = vf.CurrentCamera, size0 = {}, v = { rim = 0 } } } -- what PetMenuLife.Outline asks of a menu
	return function()
		stopMove(rig)
		cards[vf] = nil
	end
end

-- from its own vf to the stage: as far away as gives it the same size there, turned to the camera as it was
local function joinStage(vf: ViewportFrame, c: any)
	local stage: ViewportFrame, ink = c.stage, c.ink
	c.stage = nil
	local own, cam = vf.CurrentCamera :: Camera, stage.CurrentCamera :: Camera
	local function focal(f: ViewportFrame, camera: Camera): number
		return f.AbsoluteSize.Y / (2 * math.tan(math.rad(camera.FieldOfView / 2)))
	end
	local far = focal(stage, cam)
	local mid = vf.AbsolutePosition + vf.AbsoluteSize / 2 - stage.AbsolutePosition - stage.AbsoluteSize / 2
	local dir = Vector3.new(mid.X, -mid.Y, -far)
	local away = -own.CFrame:PointToObjectSpace(ink.model:GetBoundingBox().Position).Z
	local back = away * far / focal(vf, own) * dir.Magnitude / far - away
	c.at = cam.CFrame * CFrame.lookAt(Vector3.zero, dir) * CFrame.new(0, 0, -back) * own.CFrame:Inverse() * c.at
	local world = PetMenuLife.World(stage)
	ink.model.Parent, ink.mirror.model.Parent = world, world
	ink.vf, ink.cam = stage, cam
	vf.Visible = false -- an empty one takes its turn all the same
end

local function stepCard(vf: ViewportFrame, c: any, now: number)
	if c.stage and c.ink.mirror and c.stage.AbsoluteSize.Y > 0 then
		joinStage(vf, c)
	end
	if c.turn then
		c.ink.model:PivotTo(c.at * CFrame.Angles(0, c.turn * now, 0))
		PetMenuLife.Outline(c.ink, vf.Parent)
		return
	end
	local rig: Rig, a, move = c.rig, c.rig.gait, c.rig.move
	if move and not move.on and now >= c.next then
		c.next = now + 10 + math.random() * 4
		move:Play(true)
	end
	a.ds, a.dyaw, a.fast, a.air = 0, 0, false, if c.fly then 1 else 0
	local body = PetGait.Step(a, math.min(c.owed, 0.1), now, nil)
	local up = (if c.fly then 0.02 * rig.h * math.sin(1.7 * now + rig.phase) else 0) - (if move and move.on then 0.9 * move.body.Position.Y else 0) -- it climbs in its move: not out of its frame
	local n = #moveParts
	poseRig(rig, c.at * CFrame.new(0, up, 0), body)
	for i = n + 1, #moveParts do
		moveParts[i].CFrame = moveCFs[i]
		moveParts[i], moveCFs[i] = nil :: any, nil :: any
	end
	local had = c.ink.mirror
	PetMenuLife.Outline(c.ink, vf.Parent)
	local ink = c.ink.mirror
	if ink ~= had then -- the dark copy has no bones: behind a wing that bends it stood out as a black second wing
		for i, p in ink.src do
			if p:FindFirstChildWhichIsA("Bone", true) then
				ink.dst[i].Transparency = 1
			end
		end
	end
end

local function stepCards(dt: number, now: number)
	for vf, c in cards do
		c.owed += dt
		if c.owed >= c.every and tileSeen(c.ink.vf) then
			local ok, err = pcall(stepCard, vf, c, now)
			c.owed = 0
			if not ok then -- it stands still from now on; the others live on
				warn("[PetVisualController] card pet: " .. tostring(err))
				cards[vf] = nil
			end
		end
	end
end

-- a pet preview's frame: the director, the pose, then its outline, shadow and effects
local function stepPreview(p: Preview, dt: number, reduced: boolean)
	local m = p.menu
	m.reduced = reduced
	local ok, err = pcall(function()
		m:Step(dt, true)
		poseLife(p.rig :: Rig, m.place, IDENT, p.actor, true)
		m:After(dt)
	end)
	if not ok then -- the life fails: back to the turntable, once
		warn("[PetVisualController] preview life: " .. tostring(err))
		pcall(m.Destroy, m)
		p.menu = nil
		if p.rig then
			restLife(p.rig, CFrame.new(), true)
		end
	end
end

local function onHeartbeat(dt: number)
	local now = os.clock()
	PetStyles.Frame(false)
	local cam = workspace.CurrentCamera
	local camPos = if cam then cam.CFrame.Position else Vector3.zero
	table.clear(moveParts)
	table.clear(moveCFs)
	local inFlight = ctx ~= nil and FLIGHT_STATES[ctx.State.FlightState] == true
	for player, f in followers do
		if player == LocalPlayer then
			stepFollower(f, math.min(dt, 0.1), now, inFlight, nil)
		else
			f.acc += dt
			if f.acc >= f.every then
				local step = math.min(f.acc, 0.1)
				f.acc = 0
				stepFollower(f, step, now, false, camPos)
			end
		end
	end
	stepPens(now, camPos, dt)
	if now >= revealDrivenUntil then
		stepPops(dt, now)
	end
	local reduced = false -- Reduce Shakes stills no pet (2027-01-01)
	stepSwaps(dt)
	local live = 0
	for _, p in previews do
		if onScreen(p.vf) then
			if p.menu and (p.leaving or live < (if TOUCH then 1 else 2)) then -- Day 21: a pet preview lives (PERF board: a card or two)
				live += if p.leaving then 0 else 1
				stepPreview(p, math.min(dt, 0.1), reduced)
			elseif not p.menu then
				p.yaw += dt * 0.5
				placeCamera(p)
			end
		end
	end
	stepTiles(math.min(dt, 0.1), now, reduced)
	stepCards(dt, now)
	stepRainbows(now)
	stepGlows(now, camPos)
	if now >= revealDrivenUntil then
		PetVFX.Step(dt)
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- Studio only (tools/pet_gait_probe.py, tools/beasts_look.py): a pet walked by hand. Returns its rig and walk(ds, dt, fast, turn?, air?),
-- which moves it ds studs forward from `cf`, turns it (radians, + = left), says how much it flies (0..1) and poses it.
function M.QAGait(model: Model, cf: CFrame): (any, ((number, number, boolean, number?, number?) -> CFrame)?)
	if not RunService:IsStudio() then
		return nil, nil
	end
	local rig, now = makeRig(model), 0
	return rig, function(ds: number, dt: number, fast: boolean, turn: number?, air: number?): CFrame
		now += dt
		cf *= CFrame.Angles(0, turn or 0, 0) * CFrame.new(0, 0, -ds)
		local a = rig.gait
		a.ds, a.dyaw, a.fast, a.air = ds, turn or 0, fast, air or a.air
		table.clear(moveParts)
		table.clear(moveCFs)
		poseRig(rig, cf, PetGait.Step(a, dt, now, nil))
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
		return cf
	end
end

-- a tap on a pet: it makes its signature move ------------------------------------------------------------------------
-- pets take no raycasts, so the ray is held against a ball round each of them
local TAP = 70 -- studs
local function tapAt(x: number, y: number)
	local cam = workspace.CurrentCamera
	if not cam or cam.CameraType == Enum.CameraType.Scriptable or not LocalPlayer or LocalPlayer:GetAttribute("UIModalOpen") == true then
		return
	end
	local ray = cam:ScreenPointToRay(x, y)
	local best, act = TAP, nil :: (() -> ())?
	local function try(rig: Rig, feet: Vector3, half: number, fn: () -> ())
		local r = math.max(0.5 * rig.h, 0.6 * half)
		local to = feet + Vector3.new(0, 0.5 * rig.h, 0) - ray.Origin
		local along = to:Dot(ray.Direction)
		if rig.move and along > 0 and along - r < best and (to - ray.Direction * along).Magnitude < r then
			best, act = along - r, fn
		end
	end
	for _, d in displayList do
		if d.seen and d.lifeOn and d.place then
			try(d.rig, d.place.Position, d.walk.half or 1, function()
				PetPenLife.Tap(d, os.clock())
			end)
		end
	end
	for _, f in followers do
		if f.rig and f.rig.model.Parent then
			try(f.rig, f.pos, math.max(f.hx, f.hz), function()
				playMove(f.rig :: Rig)
			end)
		end
	end
	local rays = RaycastParams.new() -- his own body and wings stand between the camera and the pen: they do not count, only what is solid does
	rays.FilterDescendantsInstances, rays.RespectCanCollide = { LocalPlayer.Character :: any }, true
	local hit = if act then workspace:Raycast(ray.Origin, ray.Direction * math.max(best, 0.1), rays) else nil
	if act and not (hit and hit.Instance.Transparency < 0.5) then -- not through a wall
		act()
	end
end

-- lifecycle -------------------------------------------------------------------------------------------------------

local function folder(name: string, parent: Instance): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

function M.Init(c: any)
	ctx = c
	LocalPlayer = Players.LocalPlayer
	local old = workspace:FindFirstChild("PetVisuals")
	if old then
		old:Destroy()
	end
	local rootF = folder("PetVisuals", workspace)
	followFolder = folder("Followers", rootF)
	pedFolder = folder("Pedestals", rootF)
	farFolder = folder("PedestalsFar", rootF)
	revealFolder = folder("Reveal", rootF)
	PetVFX.SetFolder(folder("VFX", rootF))
	TierAura.SetState(c.State)
	TierAura.Watch(pedFolder, true)
	TierAura.Watch(followFolder)

	Players.PlayerAdded:Connect(addFollower)
	Players.PlayerRemoving:Connect(removeFollower)
	for _, p in Players:GetPlayers() do
		addFollower(p)
	end

	local signals = c.State.Signals
	signals.RevealFinished:Connect(clearReveal)
	local function petSettings(s: any): string
		return `{s.ShowMyPet} {s.ShowOtherPets} {s.NormalSizePets}`
	end
	local petsNow = petSettings(c.State.Settings)
	signals.SettingsChanged:Connect(function(s: any)
		if petSettings(s) ~= petsNow then
			petsNow = petSettings(s)
			for _, f in followers do
				rebuildFollower(f)
			end
			for ped in pedestalConns do
				queuePen(ped)
			end
		end
	end)
	signals.FlightStateChanged:Connect(function(newState: string)
		if newState == "Hub" and #revealModels > 0 then
			clearReveal()
		end
	end)
	RunService.Heartbeat:Connect(c.PerfStats.Wrap("PetVisualController", onHeartbeat))
	CreatureMoves.Setup({ Low = low, Sfx = petSfx, Calm = function(): boolean
		return false
	end, Shake = function(strength: number, seconds: number)
		signals.CameraShake:Fire(strength, seconds)
	end })
	UserInputService.InputBegan:Connect(function(input: InputObject, used: boolean)
		if input.UserInputType == Enum.UserInputType.MouseButton1 and not used then
			tapAt(input.Position.X, input.Position.Y)
		end
	end)
	UserInputService.TouchTap:Connect(function(at: { Vector2 }, used: boolean)
		if at[1] and not used then
			tapAt(at[1].X, at[1].Y)
		end
	end)
end

function M.Start(_c: any)
	require(script.Parent:WaitForChild("UI"):WaitForChild("TierMoments")).Start(_c)
	local plots = workspace:WaitForChild("Plots", 30)
	if plots then
		watchPlots(plots)
		return
	end
	local conn: RBXScriptConnection? = nil
	conn = workspace.ChildAdded:Connect(function(child)
		if child.Name == "Plots" then
			if conn then
				conn:Disconnect()
			end
			watchPlots(child)
		end
	end)
end

return M
