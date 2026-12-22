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
-- Runtime: a follower for every player with EquippedPetSpecies (local every frame, others <= 30 Hz within 150 studs;
-- flying species hover, ground species walk and run; the local pet trails the player during flight) and the pen pets from
-- workspace.Plots.Plot_<i>.Pedestal_<k> attributes (Day 10: they walk round the plot, see Pets/PenWalk).
-- Day 10: legs, gaits, sitting, flying and the wake-up poses are Pets/PetGait; every rig has an Actor (rig.gait).
-- All pet parts are anchored and moved with one workspace:BulkMoveTo per frame inside a PerfStats-wrapped Heartbeat.
-- Day 7: StepReveal(dt) lets CutsceneClient step the reveal pets from its render step while a reveal plays (same frame
-- as the rider and the camera); SpawnAerialPet opts Grow = false and Ridden = true serve the hero mount.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript)
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript)
local PetsDir = script.Parent:WaitForChild("Pets", 10) :: Instance
local Fallback = require(PetsDir:WaitForChild("Fallback", 10) :: ModuleScript)
local PetVFX = require(PetsDir:WaitForChild("PetVFX", 10) :: ModuleScript)
-- Day 8: per-species personality (idle layer, tricks, aura) for followers and pedestal pets; see Pets/PetStyles
local PetStyles = require(PetsDir:WaitForChild("PetStyles", 10) :: ModuleScript)
local PetGait = require(PetsDir:WaitForChild("PetGait", 10) :: ModuleScript)
local PenWalk = require(PetsDir:WaitForChild("PenWalk", 10) :: ModuleScript)
-- Day 21 (qa/canvas/15-pet-animations): the life layer (lids, springs, family verbs) and its menu and pen directors
local PetLife = require(PetsDir:WaitForChild("PetLife", 10) :: ModuleScript)
local PetMenuLife = require(PetsDir:WaitForChild("PetMenuLife", 10) :: ModuleScript)
local PetPenLife = require(PetsDir:WaitForChild("PetPenLife", 10) :: ModuleScript)
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript)

-- moving: index -> hinge (pivot space), the part's offset from that hinge, kind and side (v3 voxel pets carry WingL /
-- WingR / Tail as their own parts; poseRig flutters the wings in short bursts and sways the tail)
type Moving = { hinge: CFrame, rel: CFrame, tail: boolean, side: number }
-- Day 3 stud-blocky pets: every part names a Motion and a JointParent and carries a "Joint" attachment at its hinge
-- (tools/stud_pets_swap.py); joints are posed parent-first so a head nod carries its face, glow and jaw with it
type Joint = { i: number, parent: number?, p: Vector3, q: CFrame?, motion: string, side: number, k: number, role: number } -- q = back from p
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
	root: number, -- index of the Root part: it keeps the pet's place on the ground and takes no body offset
	sizes: { Vector3 }?, -- a pet without legs: its parts' sizes, for the squash
	style: any, -- Day 8: a PetStyles handle (nil for viewports; reveal pets only after M.PlayPetTrick); poseRig adds its accents
	-- Day 21: PetLife.Map's joint entries, lids, family and board scale (filled on the first life pose); lidV / lidOn / scaled
	-- remember what poseLife last wrote, so sizes and transparency are only written when they change
	life: any, lids: any, fam: any, k: any, LH: any, bodyI: any, size0: any, lidV: any, lidOn: any, scaled: any, sv: any,
}
type Follower = {
	player: Player,
	rig: Rig?,
	flying: boolean,
	scale: number,
	hx: number, -- half width / half length of the built model, so Giant and Colossal pets stand clear of the player
	hz: number,
	pos: Vector3,
	vel: Vector3,
	rel: Vector3,
	relVel: Vector3,
	rot: CFrame,
	yaw: number,
	acc: number,
	snap: boolean,
	wasFlight: boolean,
	token: number,
	conns: { RBXScriptConnection },
}
type Display = {
	rig: Rig, plot: number, walk: PenWalk.Walk,
	frame: CFrame, -- plot-local to world, on the slab
	alt: number, -- flying height
	last: number, n: number, walked: number,
	x: number, z: number, -- where it is, the push included
	px: number, pz: number, -- the push that keeps pets apart
	yaw: number, dist: number, near: boolean, turnBy: number,
	ped: BasePart, ghost: boolean?, -- Day 16: hidden from its owner between the training camera and the pinwheel
	-- Day 21: the life layer (PetPenLife: d.life the actor, d.pl its pen state), made the first time the pet is near
	species: string, rarity: string, life: any, pl: any, place: CFrame?, seen: boolean?, lifeOn: boolean?, faded: boolean?,
}
type Pop = { model: Model, final: number, t: number, rarity: string, vfx: boolean, rig: Rig?, base: CFrame, phase: number, hold: number?, view: Vector3?, dur: number, swoop: boolean, grow: boolean, ridden: boolean,
	-- Day 9: a pet that stands on the ground (opts.Walk): the studs it has walked, whether it walks now, its shadow blob
	walk: boolean, dist: number, was: number, moving: boolean, blob: BasePart?, groundY: number,
	-- Day 10: a walk the pet does by itself (RevealWalkTo), the point its head follows
	go: { from: Vector3, to: Vector3, t: number, dur: number, d: number, face: Vector3?, keep: boolean }?, look: Vector3?, yaw: number, turn: boolean? }
type Preview = { vf: ViewportFrame, cam: Camera, centre: Vector3, dist: number, yaw: number, stop: () -> (),
	menu: any, rig: Rig?, actor: any, leaving: boolean? } -- Day 21: a pet preview's life (PetMenuLife) instead of the turntable

local M = {}

local WHITE = Color3.new(1, 1, 1)
local PET_SIZE = 5 -- expected largest dimension (studs) of a pet mesh at scale 1; guards against unit mistakes
local WING_SIZE = 7
local OTHER_STEP = 1 / 30
local OTHER_RANGE = 150
local PEN = WorldConfig.Pen
local TOUCH = game:GetService("UserInputService").TouchEnabled
local PEN_RANGE, PEN_MID, PEN_NEAR, PEN_NEAR_MAX = 160, 90, 45, if TOUCH then 6 else 12 -- studs; the nearest pets go first (PEN_LIFE)
local PEN_PARTS = if TOUCH then 110 else 220 -- part writes a frame for the others
local PEN_LIFE = if TOUCH then 4 else 8 -- Day 21 (PERF board): the nearest this many get the full life layer, the rest of the near ones its cheap layer
local STYLE_NEAR = 60 -- Day 8: PetStyles LOD: full layer, tricks and aura nearer than this; half layer out to the range
local MUT_TINT = 0.28
local RAINBOW_STEP = 1 / 15
local rainbowNext = 0
local PREVIEW_PITCH = math.rad(-12)
local FLIGHT_STATES = { Launching = true, Flying = true, Diving = true }
local DEFAULT_ATTACH = CFrame.new(0, 0.25, 0.6)

local ctx: any = nil
local LocalPlayer: Player? = nil
local followFolder: Folder? = nil
local pedFolder: Folder? = nil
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
type Tile = { vf: ViewportFrame, hover: boolean, untilT: number, offT: number?, model: Model?, pivot: CFrame, rig: Rig?, actor: any, menu: any }
local tiles: { [ViewportFrame]: Tile } = {}
local tileOrder: { ViewportFrame } = {}
local rr = 0
local moveParts: { BasePart } = {}
local moveCFs: { CFrame } = {}

-- helpers ----------------------------------------------------------------------------------------------------------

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

-- Per-modifier look. Pet meshes carry vertex colours and Part.Color only multiplies them (a blue pet times gold is
-- olive), so world pets also get a Highlight fill that recolours any base. Highlights do not draw in ViewportFrames
-- (checked 2026-12-07), so previews get the multiply only. fill = Highlight FillTransparency, fillColor = Highlight
-- colour (nil = modifier colour), mul = how far Part.Color moves from white to the modifier colour, tint = Part.Color
-- used instead of mul when a Highlight is on, outline = Highlight edge (nil = modifier colour).
-- rainbow = saturation of a hue that cycles over body and fill (Rainbow; Day 13: Diamond's faint fire).
type MutStyle = { fill: number, mul: number, fillColor: Color3?, tint: Color3?, outline: Color3?, material: Enum.Material?, rainbow: number? }
local MUT_STYLE: { [string]: MutStyle } = {
	Golden = { fill = 0.3, mul = 1, fillColor = Color3.fromRGB(255, 186, 20), tint = Color3.fromRGB(255, 226, 150), outline = Color3.fromRGB(255, 240, 160), material = Enum.Material.Foil },
	-- Day 13 gems: Glass for the shine (the Highlight covers most of it in the world, previews show it)
	Emerald = { fill = 0.35, mul = 0.85, fillColor = Color3.fromRGB(10, 190, 90), tint = Color3.fromRGB(190, 255, 215), outline = Color3.fromRGB(150, 255, 190), material = Enum.Material.Glass },
	Ruby = { fill = 0.3, mul = 0.85, fillColor = Color3.fromRGB(190, 10, 45), tint = Color3.fromRGB(255, 185, 195), outline = Color3.fromRGB(255, 110, 130), material = Enum.Material.Glass },
	Diamond = { fill = 0.35, mul = 0.5, outline = Color3.fromRGB(215, 248, 255), material = Enum.Material.Glass, rainbow = 0.2 },
	Rainbow = { fill = 0.4, mul = 0.8, outline = WHITE, rainbow = 0.7 },
	Cosmic = { fill = 0.45, mul = 1, fillColor = Color3.fromRGB(24, 14, 60), tint = Color3.fromRGB(70, 60, 150), outline = Color3.fromRGB(140, 225, 255) },
}
local MUT_DEFAULT: MutStyle = { fill = 0.6, mul = MUT_TINT }
-- shortcut: first-come cap under Roblox's 31 live Highlights per client (CorridorVFX uses some); a detached but not
-- destroyed pet keeps its slot. Upgrade to nearest-first if players see untinted modifier pets in busy servers.
local HIGHLIGHT_CAP = 24
local highlights: { Highlight } = {}
type Rainbow = { parts: { BasePart }, h: Highlight?, sat: number, mul: number }
local rainbows: { Rainbow } = {}

local function takeHighlight(): boolean
	for i = #highlights, 1, -1 do
		if highlights[i].Parent == nil then
			table.remove(highlights, i)
		end
	end
	return #highlights < HIGHLIGHT_CAP
end

local function applyMutation(model: Model, mut: string, isAsset: boolean, scale: number, aura: boolean)
	local def = PetsConfig.Mutations[mut]
	if mut == "None" or not def then
		return
	end
	local st = MUT_STYLE[mut] or MUT_DEFAULT
	local useHighlight = aura and takeHighlight() -- world pets only: Highlights do not draw inside ViewportFrames
	local tint = if useHighlight and st.tint then st.tint else WHITE:Lerp(def.Color, st.mul)
	local tinted: { BasePart } = {}
	for _, d in model:GetDescendants() do
		local kind = d:GetAttribute("Kind")
		if d:IsA("BasePart") and d.Name ~= "Root" and kind ~= "face" and kind ~= "glow" then -- eyes and Neon trims stay legible
			if isAsset and d:IsA("MeshPart") then
				-- Day 4: the stud tile is a TextureID, and a TextureID hides Part.Color: a mutated pet drops the tile so the
				-- tint multiplies its vertex colours as before (it reads as the polished variant)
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
	if useHighlight then
		local hl = Instance.new("Highlight")
		hl.FillColor = st.fillColor or def.Color
		hl.FillTransparency = st.fill
		hl.OutlineColor = st.outline or def.Color
		hl.OutlineTransparency = 0.3
		hl.DepthMode = Enum.HighlightDepthMode.Occluded
		if isAsset and model:FindFirstChild("HeadFace", true) then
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
		hl.Parent = model
		table.insert(highlights, hl)
		h = hl
	end
	if st.rainbow and #tinted > 0 then
		table.insert(rainbows, { parts = tinted, h = h, sat = st.rainbow, mul = st.mul })
	end
	if aura then
		local body = model:FindFirstChild("Body", true)
		local part = if body and body:IsA("BasePart") then body else largestPart(model)
		if part then
			PetVFX.Aura(part, mut, def.Color, scale)
		end
	end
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
	for i = #rainbows, 1, -1 do
		local r = rainbows[i]
		if r.parts[1].Parent == nil then
			table.remove(rainbows, i)
		else
			local c = Color3.fromHSV(hue, r.sat, 1)
			local tint = WHITE:Lerp(c, r.mul)
			for _, part in r.parts do
				part.Color = tint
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
				jointOf[#parts] = { i = #parts, parent = nil, p = p, motion = motion, side = if p.X >= 0 then 1 else -1, k = #parts, role = PetStyles.RoleOf(nm, motion) }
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
	return { model = model, parts = parts, offsets = offsets, moving = moving, phase = math.random() * 8, joints = joints, deltas = {}, h = size.Y, style = nil,
		gait = gait, root = if model.PrimaryPart then table.find(parts, model.PrimaryPart) or 0 else 0, sizes = sizes }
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
	elseif motion == "swish" or motion == "sway" or motion == "stream" or motion == "swim" or motion == "flop" then
		return CFrame.Angles(0, math.rad(14) * math.sin(t * 2.2 + k * 0.3), 0)
	elseif motion == "wag" then
		return CFrame.Angles(0, math.rad(18) * math.sin(t * 7), 0)
	elseif motion == "twitch" then
		return CFrame.Angles(0, 0, side * math.rad(12) * math.max(0, math.sin(t * 2.6 + k)) ^ 8)
	elseif motion == "snap" then
		return CFrame.Angles(-math.rad(16) * math.max(0, math.sin(t * 1.3)) ^ 4, 0, 0) -- jaw drops open, snaps shut
	elseif motion == "wave" then
		return CFrame.Angles(math.rad(12) * math.sin(t * 2.5 + k * 0.9), 0, math.rad(8) * math.sin(t * 1.9 + k))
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
	local gait = rig.gait
	local still = ctx ~= nil and ctx.State.Settings.ReducedMotion == true
	local t = os.clock() + rig.phase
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
		for _, j in rig.joints do
			local base = if j.parent then deltas[j.parent] or IDENT else IDENT
			local r = motionCF(j.motion, t, j.side, j.k, rig.h)
			if st and j.role ~= 0 then
				-- Day 8: the species' personality accent, about the same hinge after the Motion
				local acc = PetStyles.Accent(st, j.role, j.side, j.k)
				if acc then
					r = if r == IDENT then acc else r * acc
				end
			end
			if j.role == 4 and gait.air > 0.5 and j.motion == "flap" then
				r = if st then PetStyles.Accent(st, 4, j.side, j.k) or IDENT else CFrame.Angles(0, 0, j.side * gait.wing) -- the beat alone, no idle flutter
			end
			local up = gait.up[j.i]
			if up then
				PetGait.Solve(up, body * base)
				local turn = CFrame.Angles(up.turnUp, 0, 0) + up.move
				r = if r == IDENT then turn else turn * r
			else
				local lo = gait.lo[j.i]
				if lo then
					r = CFrame.Angles(lo.turnLo, 0, 0)
				end
			end
			deltas[j.i] = if r == IDENT then base else base * (r * j.q + j.p)
		end
	end
	local sizes, q = rig.sizes, gait.squash
	for i = 1, #parts do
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
				parts[i].Size = sizes[i] * Vector3.new(k, q, k)
			end
			moveCFs[n] = at * o
		else
			moveCFs[n] = at * offs[i]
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
	local root = body * PetLife.RootCF(a)
	local at = cf * root
	local bodyD = PetLife.BodyDelta(a, rig)
	local own = direct or PetLife.OwnsLegs(a)
	local airWings = not direct and gait.air > 0.5 -- flying in the pen: the walk's wing beat
	local t = os.clock() + rig.phase
	for _, j in rig.joints do
		local e = life[j.i]
		local base = if j.parent then deltas[j.parent] or IDENT else IDENT
		local kind = if e then e.kind else ""
		if kind == "body" then
			deltas[j.i] = base * bodyD
		elseif kind ~= "" and kind ~= "lid" and (own or (kind ~= "leg" and kind ~= "shin")) and not (airWings and kind == "wing") then
			local r = PetLife.JointCF(a, rig, e)
			deltas[j.i] = if r then base * (r * j.q + j.p) else base -- about its joint
		else
			local r = IDENT
			local up = if own then nil else gait.up[j.i]
			local lo = if own then nil else gait.lo[j.i]
			if up then
				PetGait.Solve(up, root * base)
				r = CFrame.Angles(up.turnUp, 0, 0) + up.move
			elseif lo then
				r = CFrame.Angles(lo.turnLo, 0, 0)
			elseif kind ~= "lid" then
				r = if airWings and j.role == 4 and j.motion == "flap" then CFrame.Angles(0, 0, j.side * gait.wing) else motionCF(j.motion, t, j.side, j.k, rig.h)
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
	local size0 = rig.size0
	local lidV, lidOn = rig.lidV or {}, rig.lidOn or {}
	rig.lidV, rig.lidOn = lidV, lidOn
	local cyc = t % 4
	local flap = math.rad(30) * (0.1 + (if cyc < 0.9 then math.sin(math.pi * cyc / 0.9) else 0)) * (0.5 + 0.5 * math.sin(t * 14))
	local sway = math.rad(14) * math.sin(t * 2.2)
	for i = 1, #parts do
		local part = parts[i]
		local out: CFrame
		if lidOn[i] == false and not direct and not a.eyesLit and (if life[i].side < 0 then a.lidL else a.lidR) < 0.03 then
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
				local v = if e.side < 0 then a.lidL else a.lidR
				local vy = math.max(v, 0.03)
				o = o * CFrame.new(0, s0.Y / 2 * (1 - vy), 0)
				local on = v >= 0.03
				if on ~= lidOn[i] then
					lidOn[i], lidV[i] = on, nil -- its size may be from an earlier squash
					part.Transparency = if on then 0 else 1
				end
				if on and (resize or not lidV[i] or math.abs(vy - lidV[i]) > 0.01) then
					lidV[i] = vy
					part.Size = Vector3.new(s0.X, s0.Y * vy, s0.Z) * sv
				end
			elseif resize then
				part.Size = s0 * sv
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
	local size0, lidOn = rig.size0, rig.lidOn or {}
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

function M.BuildPetModel(speciesId: string, scale: number?, mutMod: string?, noAura: boolean?): Model
	local def = PetsConfig.Get(speciesId)
	local model: Model? = nil
	local isAsset = false
	local norm = 1
	local src = asset("Pets", speciesId)
	if src then
		local ok, res = pcall(prepAsset, src, true)
		if ok then
			model = res
			isAsset = true
			norm = unitFix(res, PET_SIZE)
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
	scaleModel(m, s * norm)
	if speciesId == "VoidKitsune" then -- its orb and gold ring sat in the flame tips of its tails: further forward, and they move with the tails
		local at, ahead = m:GetPivot(), CFrame.new(0, 0, -0.12 * m:GetExtentsSize().Y)
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") and (d.Name == "Core" or d:GetAttribute("JointParent") == "Core") then
				d.CFrame = at * ahead * at:ToObjectSpace(d.CFrame)
				if d.Name == "Core" then
					d:SetAttribute("JointParent", "Tail")
				end
			end
		end
	end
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

local function attachPreview(vf: ViewportFrame, model: Model, yaw0: number, life: { species: string, rarity: string }?): () -> ()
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
			p.rig, p.actor = rig, actor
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
		{ species = speciesId, rarity = if def then def.Rarity else "Common" })
end

-- Day 21 (qa/canvas/15-pet-animations v1-03): what a screen tells a live preview: "place" (Place in Pen), "lock", "press",
-- "cower" / "uncower" (the Delete button is hovered), "select" (it takes over from another pet); a grid tile's "press" too.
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
	local t = tiles[vf]
	if t and t.menu then
		t.menu:React(kind)
	end
end

-- the pick (react board): the old pet hops out of its card, over the new one. host = a box where the old card's face was;
-- it and the preview are gone 0.3 s later. False when there is no live pet to send off.
function M.PreviewLeave(vf: ViewportFrame?, host: GuiObject): boolean
	for _, p in previews do
		if p.vf == vf and p.menu and not p.leaving and not (ctx and ctx.State.Settings.ReducedMotion == true) then
			p.leaving = true
			p.vf.Parent = host
			p.menu:React("leave")
			task.delay(0.3, host.Destroy, host)
			return true
		end
	end
	return false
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
		p.vfx = true -- RevealArrive plays it
		local a = (p.rig :: Rig).gait
		a.air = if model:GetAttribute("Flying") == true then 1 else 0
		a.fast = true
		p.yaw = yawOf(cf.LookVector)
		local _, ext = model:GetBoundingBox()
		local d = 0.8 * math.max(ext.X, ext.Z)
		local blob = Instance.new("Part")
		blob.Name = "Blob"
		blob.Shape = Enum.PartType.Cylinder
		blob.Anchored, blob.CanCollide, blob.CanQuery, blob.CanTouch, blob.CastShadow = true, false, false, false, false
		blob.Material = Enum.Material.SmoothPlastic
		blob.Color = Color3.new(0, 0, 0)
		blob.Transparency = 0.6
		blob.Size = Vector3.new(0.05, d, d)
		blob.Parent = revealFolder
		table.insert(revealModels, blob :: any) -- cleared with the pets
		p.blob = blob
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
-- gallop gait, no shadow blob under it) or back on the ground
function M.SetRevealAir(model: Model, on: boolean)
	local p = popOf(model)
	if p and p.rig then
		p.rig.gait.air = if on then 1 else 0
		local blob = p.blob
		if blob then
			blob.Transparency = if on then 1 else 0.6
		end
	end
end

-- 2026-12-20 (the storm clouds' wild sky pets, WakeReveal): one reveal pet gone before the rest, with its blob and style
function M.RemoveRevealPet(model: Model)
	for i, p in pops do
		if p.model == model then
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
	a.look = p.look ~= nil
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
	local reduced = ctx ~= nil and ctx.State.Settings.ReducedMotion == true
	for _, p in pops do
		if p.model.Parent then
			p.t += dt
			if p.rig then
				if p.ridden then
					poseRig(p.rig, p.base) -- CutsceneClient moves the mount with its rider
				elseif p.walk then
					local off = stepGround(p, p.rig, dt, now, reduced)
					poseRig(p.rig, p.base, off)
					local blob = p.blob
					if blob then
						local at = p.base.Position
						table.insert(moveParts, blob)
						table.insert(moveCFs, CFrame.new(at.X, p.groundY + 0.06 + 0.004 * p.phase, at.Z) * CFrame.Angles(0, 0, math.rad(90)))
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
				end
			end
		end
	end
	if #revealModels > 0 and now - revealStarted > 120 then -- a net only: Secret's film runs 26 s, the pets after it and the summary (30 s at most) follow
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
-- rider). Skips the near-camera cap; false under ReducedMotion or while it already plays one.
function M.PlayPetTrick(model: Model): boolean
	for _, f in followers do
		if f.rig and f.rig.model == model then
			return f.rig.style ~= nil and f.rig.style:Trick(true)
		end
	end
	for _, d in displayList do
		if d.rig.model == model then
			return d.rig.style ~= nil and d.rig.style:Trick(true)
		end
	end
	for _, p in pops do
		if p.model == model then
			if p.ridden or not p.rig then
				return false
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
		local mut = f.player:GetAttribute("EquippedPetMut")
		local model = M.BuildPetModel(species, scale, if type(mut) == "string" then mut else "None")
		f.flying = model:GetAttribute("Flying") == true
		f.scale = scale
		local _, ext = model:GetBoundingBox()
		f.hx, f.hz = ext.X / 2, ext.Z / 2
		f.snap = true
		local rig = makeRig(model) -- parented on its first pose
		rig.style = PetStyles.Attach(model, species, if f.player == LocalPlayer then "Local" else "Follower", scale)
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
		pos = Vector3.zero,
		vel = Vector3.zero,
		rel = Vector3.zero,
		relVel = Vector3.zero,
		rot = CFrame.identity,
		yaw = 0,
		acc = 0,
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
		f.rig.model:Destroy()
		f.rig = nil
	end
end

local function hideFollower(f: Follower)
	if f.rig and f.rig.model.Parent then
		f.rig.model.Parent = nil
	end
	if f.rig and f.rig.style then
		f.rig.style:Sleep()
	end
	f.snap = true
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
	if camPos and (hrp.Position - camPos).Magnitude > OTHER_RANGE then
		hideFollower(f)
		return
	end
	local hum = char:FindFirstChildOfClass("Humanoid")
	local hcf = hrp.CFrame
	local s = f.scale
	local side = 1.5 + f.hx
	local pull = (f.hz - 1.7) * 0.6 -- big pets walk level with the player so the follow camera still sees them
	if inFlight then
		-- trail behind the flyer: spring the offset relative to the body so the lag never grows with speed
		local want = hcf:VectorToWorldSpace(Vector3.new(0.5 + f.hx, 1.0, math.max(1, 5.5 - pull))) -- big pets go wide, never back into the chase cam
		if not f.wasFlight or f.snap then
			f.rel = if f.snap then want else f.pos - hrp.Position
			f.relVel = Vector3.zero
			f.rot = hcf.Rotation
			f.wasFlight = true
			f.snap = false
		end
		local accel = (want - f.rel) * 90 - f.relVel * 16
		f.relVel += accel * dt
		f.rel += f.relVel * dt
		f.pos = hrp.Position + f.rel
		f.vel = Vector3.zero
		f.rot = f.rot:Lerp(hcf.Rotation, 1 - math.exp(-10 * dt))
	else
		local back = math.max(0, 3.4 - pull)
		local p = (hcf * CFrame.new(side, 0, back)).Position
		local gy = feetY(hrp, hum)
		local target = Vector3.new(p.X, if f.flying then gy + 1.6 + 0.5 * s else gy, p.Z)
		if f.snap or (f.pos - target).Magnitude > 60 then
			f.pos = target
			f.vel = Vector3.zero
			f.rot = CFrame.Angles(0, yawOf(hcf.LookVector), 0)
			f.snap = false
		end
		f.wasFlight = false
		local accel = (target - f.pos) * 60 - f.vel * 13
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
	a.air = if inFlight or f.flying then 1 else math.max(0, a.air - dt * 4)
	a.fast = speed > (if a.fast then 1.1 else 1.35) * PetGait.Speed(a, false)
	a.calm = ctx ~= nil and ctx.State.Settings.ReducedMotion == true
	if not rig.model.Parent then
		rig.model.Parent = followFolder
	end
	-- Day 8: species personality; tricks only while the pet stands still on foot, a light layer and aura in flight
	local off = IDENT
	if rig.style then
		local dist = if camPos then (hrp.Position - camPos).Magnitude else 0
		local lod = if dist < STYLE_NEAR then 0 elseif dist <= OTHER_RANGE then 1 else 2
		off = rig.style:Step(now, lod, not inFlight and speed <= 1.5, inFlight)
		a.loose = rig.style.trickT ~= nil
	end
	local body = PetGait.Step(a, dt, now, rig.style)
	poseRig(rig, CFrame.new(f.pos) * f.rot, body * off)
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
	if d.rig.style then
		d.rig.style:Destroy()
	end
	d.rig.model:Destroy()
	local sign = ped:FindFirstChild("Sign")
	if sign and sign:IsA("BillboardGui") then
		sign.Adornee = nil
		sign.Size = UDim2.fromScale(7, 3)
	end
end

local function refreshPedestal(ped: BasePart)
	clearDisplay(ped)
	if not ped:IsDescendantOf(workspace) then
		return
	end
	local species = ped:GetAttribute("PetSpecies")
	if type(species) ~= "string" or species == "" then
		return
	end
	local scale = tonumber(ped:GetAttribute("PetScale")) or 1
	if scale <= 0 then
		scale = 1
	end
	local mut = ped:GetAttribute("PetMut")
	local def = PetsConfig.Get(species)
	local rarity = ped:GetAttribute("PetRarity")
	if type(rarity) ~= "string" or not PetsConfig.Rarities[rarity] then
		rarity = if def then def.Rarity else "Common"
	end
	local plot, slot = tonumber(ped:GetAttribute("PlotIndex")), tonumber(ped:GetAttribute("Slot"))
	if not (plot and slot and WorldConfig.Plots[plot] and WorldConfig.PedestalLayout[slot]) then
		return
	end
	-- a pet longer than the pen allows is drawn smaller, but a Giant never under 1.3x and a Colossal never under 1.6x, so the
	-- size still reads; the sign always shows the true size (Day 9)
	local fit = PEN.Fit / (PetsConfig.Footprint[species] or 5)
	scale = math.min(scale, math.max(fit, if scale >= 2.5 then 1.6 elseif scale >= 1.75 then 1.3 else 1))
	local model = M.BuildPetModel(species, scale, if type(mut) == "string" then mut else "None")
	local frame = WorldConfig.PlotCFrame(plot) + Vector3.new(0, ped.Position.Y - ped.Size.Y / 2 + 0.05, 0) -- the slab's top
	local pos = (frame * CFrame.new(WorldConfig.PedestalLayout[slot].U, 0, WorldConfig.PedestalLayout[slot].V)).Position
	model:PivotTo(CFrame.new(pos))
	model.Parent = pedFolder
	local boxCF, ext = model:GetBoundingBox()
	ped:SetAttribute("ShownTop", boxCF.Y + ext.Y / 2 - pos.Y) -- client-local: WorldBillboards lifts the sign over it
	local rank = tonumber(PetsConfig.Rarities[rarity].Tier) or 1
	if rank >= 3 then -- Day 4: Rare and up shed rising sparkles in the rarity colour, more with each rank
		local sp = Instance.new("ParticleEmitter")
		sp.Name = "RaritySparkle"
		sp.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		sp.Color = ColorSequence.new(Color3.new(1, 1, 1), PetsConfig.Rarities[rarity].Color)
		sp.LightEmission = 1
		sp.LightInfluence = 0
		sp.Rate = (rank - 2) * 2.5
		sp.Lifetime = NumberRange.new(1.2, 2)
		sp.Speed = NumberRange.new(1.5, 3)
		sp.SpreadAngle = Vector2.new(25, 25)
		sp.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45 * math.sqrt(scale)), NumberSequenceKeypoint.new(1, 0) })
		sp.Transparency = NumberSequence.new(0.1, 1)
		sp.Parent = model.PrimaryPart
	end
	local rig = makeRig(model)
	rig.style = PetStyles.Attach(model, species, "Pedestal", scale)
	if rig.style then
		rig.style.auto = false -- Day 21: a pen pet's tricks are its tier's acts now (PetPenLife); the style keeps its aura
	end
	local a = rig.gait
	local airborne = a.home == "air" or a.home == "hover"
	a.air = if airborne then 1 else 0
	local pause = if rarity == "Rare" or rarity == "Epic" then 0.7 else 0 -- the Show-offs' shake halfway (PetPenLife)
	local walk = PenWalk.New(plot, slot, species, math.max(ext.X, ext.Z) / 2, PetGait.Speed(a, false), PetGait.Speed(a, true), pause)
	PenWalk.At(walk, workspace:GetServerTimeNow())
	local d: Display = {
		rig = rig, plot = plot, walk = walk, frame = frame,
		alt = (2.2 + 2.3 * PenWalk.Rnd(walk.seed, 0, 8)) * math.sqrt(scale),
		last = os.clock(), n = walk.n, walked = walk.walked, x = walk.x, z = walk.z, px = 0, pz = 0, yaw = walk.face or 0,
		dist = math.huge, near = false, turnBy = 0, ped = ped, species = species, rarity = rarity, life = nil, pl = nil,
	}
	displays[ped] = d
	table.insert(displayList, d)
	if rarity == "Legendary" or rarity == "Mythic" then
		PetPenLife.Attach(d, species, rarity) -- at once: the pen's rock comes with it
	end
	local sign = ped:FindFirstChild("Sign")
	if sign and sign:IsA("BillboardGui") then
		sign.Adornee = model.PrimaryPart -- the label goes where the pet goes
		sign.Size = UDim2.fromScale(4.8, 2.06) -- ten of them move about: smaller than a nest's own sign
	end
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
	local queued = false
	local function queue()
		if queued then
			return
		end
		queued = true
		task.defer(function()
			queued = false
			if pedestalConns[ped] == conns then
				refreshPedestal(ped)
			end
		end)
	end
	for _, a in { "PetSpecies", "PetScale", "PetMut", "PetRarity" } do
		table.insert(conns, ped:GetAttributeChangedSignal(a):Connect(queue))
	end
	table.insert(conns, ped:GetAttributeChangedSignal("Unlocked"):Connect(function()
		styleNest(ped, true)
	end))
	if LocalPlayer then
		table.insert(conns, LocalPlayer:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(function()
			styleNest(ped, false)
		end))
	end
	task.defer(styleNest, ped, false)
	queue()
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

-- pets of a pen whose ways cross (and a player among them) push each other aside, at most 2.5 studs. Local and cosmetic:
-- the schedule itself is the same on every client.
local function push(d: Display, dt: number)
	local w = d.walk
	local x, z = w.x + d.px, w.z + d.pz
	local wantX, wantZ = 0, 0
	local up = d.rig.gait.air > 0.5
	for _, o in plotPets[d.plot] do
		if o ~= d and (o.rig.gait.air > 0.5) == up then
			local dx, dz = x - o.x, z - o.z
			local need, m = 0.9 * (w.half + o.walk.half) * 0.8, math.sqrt(dx * dx + dz * dz)
			if m < need then
				if m < 0.05 then
					dx, dz, m = if w.seed > o.walk.seed then 1 else -1, 0, 1
				end
				wantX += dx / m * (need - m) / 2
				wantZ += dz / m * (need - m) / 2
			end
		end
	end
	local cam = workspace.CurrentCamera
	if d.near and not up and cam then
		local hrp = nearPlayer(d.frame * Vector3.new(x, 2, z), w.half + 3)
		if hrp then
			local rel = d.frame:PointToObjectSpace(hrp.Position)
			local dx, dz = x - rel.X, z - rel.Z
			local m = math.max(0.1, math.sqrt(dx * dx + dz * dz))
			wantX += dx / m * math.max(0, w.half + 2 - m)
			wantZ += dz / m * math.max(0, w.half + 2 - m)
		end
	end
	if wantX ~= 0 or wantZ ~= 0 then
		local k = math.min(1, dt * 5)
		d.px += wantX * k
		d.pz += wantZ * k
	else
		local k = 1 - math.min(1, dt * 1.5)
		d.px *= k
		d.pz *= k
	end
	local m = math.sqrt(d.px * d.px + d.pz * d.pz)
	if m > 2.5 then
		d.px, d.pz = d.px / m * 2.5, d.pz / m * 2.5
	end
	local lim = math.max(0, w.half - 3)
	if not w.home then
		d.px = math.clamp(w.x + d.px, -PEN.HalfX + lim, PEN.HalfX - lim) - w.x
		d.pz = math.clamp(w.z + d.pz, PEN.FrontZ + lim, PEN.BackZ - lim) - w.z
	end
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
	restLife(d.rig, CFrame.new(), false)
	PetPenLife.Rest(d)
	if d.faded and not d.ghost then
		for _, part in d.rig.parts do
			part.LocalTransparencyModifier = 0
		end
	end
	d.faded = false
end

-- one pen pet this frame; lod 0 near (legs, personality), 1 middle (legs, half the personality), 2 far (one piece)
-- Day 21 (PERF board v1-06): life 1 = the full life layer (PetPenLife), 2 = its cheap layer, nil = none (as before)
local function posePen(d: Display, now: number, server: number, lod: number, reduced: boolean, life: number?)
	local dt = math.clamp(now - d.last, 1 / 240, 0.35)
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
	local act, ds = "sit", 0
	local face = w.face or 0
	if reduced then -- no wandering: everybody sits at home
		w.x, w.z, w.home, d.px, d.pz = w.homeX, w.homeZ, true, 0, 0
		face = 0
	else
		PenWalk.At(w, server)
		act = w.act
		face = w.face or 0
		ds = if w.n == d.n then w.walked - d.walked else 0
		d.n, d.walked = w.n, w.walked
		if not (live and d.pl.travel > 0) then
			push(d, dt)
		end
	end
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
	d.x, d.z = w.x + d.px * (1 - away) + lx, w.z + d.pz * (1 - away) + lz
	local off0 = away > 0 or (live and d.pl.side)
	if off0 then -- its feet follow the way it really goes (a blink-step is no way)
		local m = math.sqrt((d.x - ox) ^ 2 + (d.z - oz) ^ 2)
		ds = if m > 0.2 * dt and m < 45 * dt then m else 0
		d.pl.sp += (ds / dt - d.pl.sp) * math.min(1, dt * 8)
	elseif ds <= 0 then -- pushed while it rests: it steps aside
		local m = math.sqrt((d.x - ox) ^ 2 + (d.z - oz) ^ 2)
		ds = if m > 0.4 * dt and m < 6 * dt then m else 0
	end
	-- in the air or on the ground
	local want = 0
	if a.home == "hover" then
		want = 1
	elseif a.home == "air" then
		want = if reduced or (act == "sit" and w.home) then 0 else 1
	elseif a.home == "both" and not reduced then
		want = if PenWalk.Rnd(w.seed, math.floor(w.n / 4), 7) < 0.5 then 0 else 1
	end
	a.air += math.clamp(want - a.air, -dt / 0.8, dt / 0.8)
	local sitting = act == "sit" and (reduced or (w.u > 0.4 and w.u < PenWalk.SLOT - 0.7))
	a.sit = if sitting and not live then (if PenWalk.Rnd(w.seed, w.n, 6) < 0.33 and not w.home then 2 else 1) else 0
	a.fast, a.calm = if away > 0 then d.pl.sp > 1.35 * w.speed else w.fast, reduced
	a.stride = if off0 then nil elseif w.moving then w.dist / math.max(1, math.floor(w.dist / PetGait.Stride(a, w.fast) + 0.5)) else nil
	local air = a.air * a.air * (3 - 2 * a.air)
	local nest = math.clamp((PEN.Nest / 2 + 0.3 - math.sqrt((d.x - w.homeX) ^ 2 + (d.z - w.homeZ) ^ 2)) / 0.6, 0, 1)
	local y = (if w.half <= PEN.Nest / 2 + 0.6 then 0.5 * nest else 0) * (1 - air) + d.alt * (if a.home == "hover" and sitting then 0.6 else 1) * air
	-- it turns at its own pace
	local dy = (face - d.yaw + math.pi) % (2 * math.pi) - math.pi
	local turn, most = if away > 0 then 12 else 7, if away > 0 then 9 else 5
	dy = math.clamp(dy * (1 - math.exp(-dt * turn)), -most * dt, most * dt)
	d.yaw += dy
	a.ds, a.dyaw = ds, dy
	a.loose = false
	if st and live then
		st:Glow(now)
	elseif st and st.last ~= nil then -- Day 21 (PERF board): the middle and far pets keep their breath and their walk
		st:Sleep()
	end
	local cf = d.frame * CFrame.new(d.x, y, d.z) * CFrame.Angles(0, d.yaw, 0)
	d.place = cf
	if live then -- the style keeps its aura; the life layer poses the rest
		poseLife(rig, cf, PetGait.Step(a, dt, now, nil), d.life, false)
		local al = d.life.d.alpha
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
	local reduced = ctx ~= nil and ctx.State.Settings.ReducedMotion == true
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
	local mid = 0 -- parts of the pets in the middle ring
	for _, d in displayList do
		local list = plotPets[d.plot]
		if not list then
			list = {}
			plotPets[d.plot] = list
		end
		table.insert(list, d)
		local at = d.frame * Vector3.new(d.x, 0, d.z)
		d.dist = (at - camPos).Magnitude
		d.seen = not cam or inView(eye, tx, ty, at + Vector3.new(0, d.rig.h * 0.5, 0), (d.walk.half or 1) + d.rig.h * 0.5 + 1)
		d.near = false
		if d.seen and d.dist <= PEN_MID then
			mid += #d.rig.parts
		end
		if d.lifeOn and not d.seen then
			handBack(d)
		end
		if d.seen and (d.dist < PEN_NEAR or (d.rarity == "Secret" and d.dist < PEN_MID)) then -- a Secret notices you from afar
			table.insert(nearList, d)
		elseif d.dist > PEN_RANGE and d.rig.style and d.rig.style.last ~= nil then
			d.rig.style:Sleep() -- Day 8: out of range: aura off and its share of the budget back
		end
	end
	table.sort(nearList, function(x, y)
		return x.dist < y.dist
	end)
	local far = if TOUCH then 1 else 2 -- Secrets posed beyond the nearest ones
	penTick = 1 - penTick
	for i, d in nearList do
		if i > PEN_NEAR_MAX then
			if d.rarity ~= "Secret" or far <= 0 then
				continue
			end
			far -= 1
		end
		d.near = true
		mid -= #d.rig.parts
		if i > PEN_LIFE and i % 2 == penTick and dt < 1 / 45 then
			continue -- the cheap layer runs at 30 Hz: every other frame, every frame on a slow device
		end
		posePen(d, now, server, 0, reduced, if i <= PEN_LIFE then 1 else 2)
		ghostPen(d)
	end
	-- the rest takes turns, each ring of distance with its own share of the part writes
	local budget = math.min(PEN_PARTS * 0.7, mid * math.min(1, dt * 30)) -- 30 Hz at most
	for _ = 1, n do
		if budget <= 0 then
			break
		end
		rr = rr % n + 1
		local d = displayList[rr]
		if not d.near and d.seen and d.dist <= PEN_MID then
			budget -= #d.rig.parts
			posePen(d, now, server, 1, reduced)
		end
	end
	budget = PEN_PARTS * 0.3
	for _ = 1, n do
		if budget <= 0 then
			break
		end
		rrFar = rrFar % n + 1
		local d = displayList[rrFar]
		if not d.near and d.seen and d.dist > PEN_MID and d.dist <= PEN_RANGE then
			budget -= #d.rig.parts
			posePen(d, now, server, 2, reduced)
		end
	end
end

-- frame loop ------------------------------------------------------------------------------------------------------

-- a preview spins only while it can be seen: every GuiObject up to its ScreenGui visible and that gui enabled
local function onScreen(vf: ViewportFrame): boolean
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
local function tileSeen(vf: ViewportFrame): boolean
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
function M.RegisterTile(vf: ViewportFrame)
	if tiles[vf] then
		return
	end
	tiles[vf] = { vf = vf, hover = false, untilT = 0, pivot = CFrame.new() }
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
			if t and not t.hover and tileSeen(t.vf) and tileModel(t.vf) then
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
		local want = (t.hover or (now < t.untilT and not touched)) and tileSeen(vf)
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
	PetStyles.Frame(ctx ~= nil and ctx.State.Settings.ReducedMotion == true)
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
			if f.acc >= OTHER_STEP then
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
	local reduced = ctx ~= nil and ctx.State.Settings.ReducedMotion == true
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
	stepRainbows(now)
	if now >= revealDrivenUntil then
		PetVFX.Step(dt)
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- Studio only (tools/pet_gait_probe.py): a pet walked by hand. Returns its rig and walk(ds, dt, fast), which moves it ds
-- studs forward from `cf` and poses it.
function M.QAGait(model: Model, cf: CFrame): (any, ((number, number, boolean) -> CFrame)?)
	if not RunService:IsStudio() then
		return nil, nil
	end
	local rig, now = makeRig(model), 0
	return rig, function(ds: number, dt: number, fast: boolean): CFrame
		now += dt
		cf *= CFrame.new(0, 0, -ds)
		local a = rig.gait
		a.ds, a.dyaw, a.fast = ds, 0, fast
		table.clear(moveParts)
		table.clear(moveCFs)
		poseRig(rig, cf, PetGait.Step(a, dt, now, nil))
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
		return cf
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
	revealFolder = folder("Reveal", rootF)
	PetVFX.SetFolder(folder("VFX", rootF))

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
		end
	end)
	signals.FlightStateChanged:Connect(function(newState: string)
		if newState == "Hub" and #revealModels > 0 then
			clearReveal()
		end
	end)
	RunService.Heartbeat:Connect(c.PerfStats.Wrap("PetVisualController", onHeartbeat))
end

function M.Start(_c: any)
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
