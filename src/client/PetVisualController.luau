--!strict
-- PetVisualController (S4, Wave 1; API frozen in docs/CONTRACTS.md section 8).
--   BuildPetModel(speciesId, scale, mutMod, noAura?) -> Model   clone of Assets.Pets.<Id> or Pets/Fallback; Root at the
--       bottom centre, faces -Z, Model:ScaleTo(scale), mutation tint + aura (<= 8 particles/s; noAura for ViewportFrames)
--   BuildWingModel(tier) -> Model                               clone of Assets.Wings.<WingId> or fallback; attribute
--       AttachCFrame (relative to UpperTorso/Torso); parts anchored (unanchor before welding to a character)
--   SpawnRevealPets(rolledPets, landingCFrame) -> {Model}       arc on the camera side, pop-in 0 -> 1.15 -> 1, then each
--       pet's PlayRarityVFX. Cleared on Signals.RevealFinished, on FlightState "Hub", or after 50 s.
--   PlayRarityVFX(model, rarity, view?), PlayRevealBurst(position, rarity), MoveRevealPet(model, cf, raw?) -> old base
--   CreateViewportPreview(vf, speciesId, scale?, mutMod?) / CreateWingPreview(vf, tier) -> cleanup()
-- Runtime: a follower for every player with EquippedPetSpecies (local every frame, others <= 30 Hz within 150 studs;
-- flying species hover, ground species hop; the local pet trails the player during flight) and pedestal pets from
-- workspace.Plots.Plot_<i>.Pedestal_<k> attributes (idle turn + bob within 120 studs, rarity glow ring).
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

-- moving: index -> hinge (pivot space), the part's offset from that hinge, kind and side (v3 voxel pets carry WingL /
-- WingR / Tail as their own parts; poseRig flutters the wings in short bursts and sways the tail)
type Moving = { hinge: CFrame, rel: CFrame, tail: boolean, side: number }
-- Day 3 stud-blocky pets: every part names a Motion and a JointParent and carries a "Joint" attachment at its hinge
-- (tools/stud_pets_swap.py); joints are posed parent-first so a head nod carries its face, glow and jaw with it
type Joint = { i: number, parent: number?, p: Vector3, motion: string, side: number, k: number, role: number, legs: boolean }
type Rig = {
	model: Model,
	parts: { BasePart },
	offsets: { CFrame },
	moving: { [number]: Moving },
	phase: number,
	joints: { Joint },
	deltas: { [number]: CFrame },
	h: number,
	legSwing: number?, -- Day 9: radians the Legs / Feet part swings while a reveal pet walks in
	style: any, -- Day 8: a PetStyles handle (nil for viewports; reveal pets only after M.PlayPetTrick); poseRig adds its accents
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
	phase: number,
	acc: number,
	snap: boolean,
	wasFlight: boolean,
	token: number,
	conns: { RBXScriptConnection },
}
type Display = { rig: Rig, base: CFrame, phase: number, ring: BasePart?, flying: boolean, scale: number }
type Pop = { model: Model, final: number, t: number, rarity: string, vfx: boolean, rig: Rig?, base: CFrame, phase: number, hold: number?, view: Vector3?, dur: number, swoop: boolean, grow: boolean, ridden: boolean,
	-- Day 9: a pet that walks in over the ground (opts.Walk): its gait, the studs it has walked, how far the gait is blended
	-- in (0 standing .. 1 walking), whether it walks now, and its shadow blob on the ground
	walk: Gait?, dist: number, gaitW: number, moving: boolean, blob: BasePart?, groundY: number }
type Gait = { kind: string, stride: number }
type Preview = { vf: ViewportFrame, cam: Camera, centre: Vector3, dist: number, yaw: number, stop: () -> () }

local M = {}

local WHITE = Color3.new(1, 1, 1)
local PET_SIZE = 5 -- expected largest dimension (studs) of a pet mesh at scale 1; guards against unit mistakes
local WING_SIZE = 7
local OTHER_STEP = 1 / 30
local OTHER_RANGE = 150
local PEDESTAL_RANGE = 120
local PEDESTAL_PER_FRAME = 16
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
type MutStyle = { fill: number, mul: number, fillColor: Color3?, tint: Color3?, outline: Color3?, material: Enum.Material?, rainbow: boolean? }
local MUT_STYLE: { [string]: MutStyle } = {
	Golden = { fill = 0.3, mul = 1, fillColor = Color3.fromRGB(255, 186, 20), tint = Color3.fromRGB(255, 226, 150), outline = Color3.fromRGB(255, 240, 160), material = Enum.Material.Foil },
	Rainbow = { fill = 0.4, mul = 0.8, outline = WHITE, rainbow = true },
	Cosmic = { fill = 0.45, mul = 1, fillColor = Color3.fromRGB(24, 14, 60), tint = Color3.fromRGB(70, 60, 150), outline = Color3.fromRGB(140, 225, 255) },
}
local MUT_DEFAULT: MutStyle = { fill = 0.6, mul = MUT_TINT }
-- shortcut: first-come cap under Roblox's 31 live Highlights per client (CorridorVFX uses some); a detached but not
-- destroyed pet keeps its slot. Upgrade to nearest-first if players see untinted modifier pets in busy servers.
local HIGHLIGHT_CAP = 24
local highlights: { Highlight } = {}
type Rainbow = { parts: { BasePart }, h: Highlight? }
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
				part.Parent = group
			end
			group.Parent = model
			hl.Adornee = group
		end
		hl.Parent = model
		table.insert(highlights, hl)
		h = hl
	end
	if st.rainbow and #tinted > 0 then
		table.insert(rainbows, { parts = tinted, h = h })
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
	local c = Color3.fromHSV((now * 0.2) % 1, 0.7, 1)
	local tint = WHITE:Lerp(c, (MUT_STYLE.Rainbow :: MutStyle).mul)
	for i = #rainbows, 1, -1 do
		local r = rainbows[i]
		if r.parts[1].Parent == nil then
			table.remove(rainbows, i)
		else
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
				jointOf[#parts] = { i = #parts, parent = nil, p = p, motion = motion, side = if p.X >= 0 then 1 else -1, k = #parts, role = PetStyles.RoleOf(nm, motion), legs = nm == "Legs" or nm == "Feet" }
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
	return { model = model, parts = parts, offsets = offsets, moving = moving, phase = math.random() * 8, joints = joints, deltas = {}, h = size.Y, style = nil }
end

-- one joint's local pose for its Motion (pivot space, about its hinge); t = rig clock, h = model height
local IDENT = CFrame.new()
local function motionCF(motion: string, t: number, side: number, k: number, h: number): CFrame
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

local function poseRig(rig: Rig, cf: CFrame)
	local parts, offs, mv = rig.parts, rig.offsets, rig.moving
	local still = ctx ~= nil and ctx.State.Settings.ReducedMotion == true
	local t = os.clock() + rig.phase
	-- wings: a short flutter burst every 4 s over a slight idle lift; tail: a slow sway
	local cyc = t % 4
	local env = 0.1 + (if cyc < 0.9 then math.sin(math.pi * cyc / 0.9) else 0)
	local flap = math.rad(30) * env * (0.5 + 0.5 * math.sin(t * 14))
	local sway = math.rad(14) * math.sin(t * 2.2)
	local deltas = rig.deltas
	local st = rig.style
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
			if j.legs and rig.legSwing then
				r *= CFrame.Angles(rig.legSwing, 0, 0)
			end
			deltas[j.i] = if r == IDENT then base else base * CFrame.new(j.p) * r * CFrame.new(-j.p)
		end
	end
	for i = 1, #parts do
		local n = #moveParts + 1
		moveParts[n] = parts[i]
		local m = mv[i]
		local d = deltas[i]
		if m and not still then
			moveCFs[n] = cf * m.hinge * (if m.tail then CFrame.Angles(0, sway, 0) else CFrame.Angles(0, 0, m.side * flap)) * m.rel
		elseif d and not still then
			moveCFs[n] = cf * d * offs[i]
		else
			moveCFs[n] = cf * offs[i]
		end
	end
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

function M.PlayRarityVFX(model: Model, rarity: string, view: Vector3?, hold: number?)
	local r = PetsConfig.Rarities[rarity] or PetsConfig.Rarities.Common
	PetVFX.Play(model, r.Reveal, r.Color, view, hold, r.Tier)
end

function M.PlayRevealBurst(position: Vector3, rarity: string)
	local r = PetsConfig.Rarities[rarity] or PetsConfig.Rarities.Common
	PetVFX.Burst(position, r.Color, r.Tier >= 5)
end

-- ViewportFrame previews ------------------------------------------------------------------------------------------

local function placeCamera(p: Preview)
	p.cam.CFrame = CFrame.new(p.centre) * CFrame.Angles(0, p.yaw, 0) * CFrame.Angles(PREVIEW_PITCH, 0, 0) * CFrame.new(0, 0, p.dist)
end

local function attachPreview(vf: ViewportFrame, model: Model, yaw0: number): () -> ()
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
	conn = vf.Destroying:Connect(p.stop)
	table.insert(previews, p)
	placeCamera(p)
	return p.stop
end

function M.CreateViewportPreview(viewportFrame: ViewportFrame, speciesId: string, scale: number?, mutMod: string?): () -> ()
	return attachPreview(viewportFrame, M.BuildPetModel(speciesId, scale or 1, mutMod or "None", true), math.pi - 0.45)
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
				walk = nil, dist = 0, gaitW = 0, moving = false, blob = nil, groundY = 0 })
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
local GAITS: { [string]: Gait } = {}
for kind, g in {
	trot = { 3.2, "CloudPuppy", "SparkWolf", "MechaDog", "SkyUnicorn" },
	bound = { 5, "PrismFox", "LunarWolf", "CosmicLion" },
	hop = { 2.6, "WindBunny", "MoonRabbit", "SkyChick" },
	stomp = { 3.6, "CraterGolem" },
	slide = { 2.4, "CloudSlime" },
} :: { [string]: { any } } do
	for i = 2, #g do
		GAITS[g[i]] = { kind = kind, stride = g[1] }
	end
end
local GLIDE: Gait = { kind = "glide", stride = 6 }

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
	local walk: Gait? = nil
	if opts and opts.Walk then
		local g = if model:GetAttribute("Flying") == true then GLIDE else GAITS[rp.SpeciesId] or GAITS.CloudPuppy
		walk = { kind = g.kind, stride = g.stride * math.sqrt(sizeScale) }
	else
		scaleModel(model, final * (if swoop then (if grow then 0.32 else 1) else 0.05))
	end
	model:PivotTo(cf)
	model.Parent = revealFolder
	table.insert(revealModels, model)
	local rarity = if type(rp.Rarity) == "string" then rp.Rarity else "Common"
	table.insert(pops, { model = model, final = final, t = -(delay or 0), rarity = rarity, vfx = false, rig = nil, base = cf, phase = #pops + 1,
		hold = if opts then opts.Hold else nil, view = if opts then opts.View else nil, dur = swoop or 0.42, swoop = swoop ~= nil,
		grow = grow, ridden = opts ~= nil and opts.Ridden == true,
		walk = walk, dist = 0, gaitW = 0, moving = false, blob = nil, groundY = cf.Position.Y })
	if walk then
		local p = pops[#pops]
		p.rig = makeRig(model)
		p.vfx = true -- RevealArrive plays it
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
	if not p or not p.walk then
		return 4, false
	end
	p.dist, p.moving = dist, moving
	return p.walk.stride, p.walk.kind ~= "glide"
end

-- its rarity effect, when it has arrived (view, hold: see SpawnAerialPet's View and Hold)
function M.RevealArrive(model: Model, view: Vector3?, hold: number?)
	local p = popOf(model)
	if p and model.Parent then
		M.PlayRarityVFX(model, p.rarity, view, hold)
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

-- a walking pet's pose over its place on the ground: ph = 2 pi per stride, w = the gait's blend, H = the model's height
local function gaitCF(p: Pop, rig: Rig, now: number, dt: number, reduced: boolean): CFrame
	local g = p.walk :: Gait
	local k = dt / 0.15
	p.gaitW = math.clamp(p.gaitW + (if p.moving then k else -k), 0, 1)
	local w = if reduced then 0 else p.gaitW * p.gaitW * (3 - 2 * p.gaitW)
	rig.legSwing = nil
	if g.kind == "glide" then
		local t = now + p.phase
		if reduced then
			return CFrame.new(0, 1.2, 0)
		end
		return CFrame.new(0, 1.2 + 0.3 * math.sin(3 * t), 0) * CFrame.Angles(math.rad(-6) * w, 0, math.rad(8) * math.sin(2 * t) * w)
	end
	if w <= 0 then
		return IDENT
	end
	local ph, H = 2 * math.pi * p.dist / g.stride, rig.h
	local s = math.sin(ph)
	if g.kind == "trot" then
		rig.legSwing = math.rad(22) * s * w
		return CFrame.new(0, 0.1 * H * math.abs(s) * w, 0) * CFrame.Angles(math.rad(4) * math.sin(2 * ph) * w, 0, 0)
	elseif g.kind == "bound" then
		local air = math.max(0, s)
		return CFrame.new(0, 0.22 * H * air * w, 0) * CFrame.Angles(if s > 0 then math.rad(10) * math.cos(ph) * w else 0, 0, 0)
	elseif g.kind == "hop" then
		rig.legSwing = math.rad(15) * s * w
		return CFrame.new(0, 0.34 * H * math.abs(math.sin(ph / 2)) * w, 0) * CFrame.Angles(math.rad(6) * s * w, 0, 0)
	elseif g.kind == "stomp" then
		return CFrame.new(0, 0.05 * H * math.abs(s) * w, 0) * CFrame.Angles(0, 0, math.rad(5) * s * w)
	end
	return CFrame.new(0, 0.08 * H * math.abs(s) * w, 0) * CFrame.Angles(0, 0, math.rad(3) * s * w) -- slide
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
					local st = popStyles[p.model]
					poseRig(p.rig, p.base * gaitCF(p, p.rig, now, dt, reduced) * (if st then st:Step(now, 0, true, false) else IDENT))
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
	if #revealModels > 0 and now - revealStarted > 50 then -- Day 4: the longest reveal (Secret + 3 pets + a section card) runs about 20 s before the summary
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

-- Day 8: play a pet's signature trick now (PetStyles): an equipped follower, a pedestal pet, or a reveal pet once it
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
		if type(species) ~= "string" or species == "" then
			return
		end
		local scale = tonumber(f.player:GetAttribute("EquippedPetScale")) or 1
		if scale <= 0 then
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
		phase = math.random() * 6.28,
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
	local bob: number
	if inFlight then
		bob = math.sin(now * 3 + f.phase) * 0.3
	elseif f.flying then
		bob = math.sin(now * 2.2 + f.phase) * 0.35 * s
	elseif speed > 1.5 then
		bob = math.abs(math.sin(now * 9 + f.phase)) * 0.9 * math.sqrt(s)
	else
		bob = (math.sin(now * 2 + f.phase) + 1) * 0.04 * s
	end
	if not rig.model.Parent then
		rig.model.Parent = followFolder
	end
	-- Day 8: species personality; tricks only while the pet stands still on foot, a light layer and aura in flight
	local off = IDENT
	if rig.style then
		local dist = if camPos then (hrp.Position - camPos).Magnitude else 0
		local lod = if dist < STYLE_NEAR then 0 elseif dist <= OTHER_RANGE then 1 else 2
		off = rig.style:Step(now, lod, not inFlight and speed <= 1.5, inFlight)
	end
	poseRig(rig, CFrame.new(f.pos + Vector3.new(0, bob, 0)) * f.rot * off)
end

-- pedestals -------------------------------------------------------------------------------------------------------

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
	if d.rig.style then
		d.rig.style:Destroy()
	end
	d.rig.model:Destroy()
	if d.ring then
		d.ring:Destroy()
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
	local socket = ped:FindFirstChild("PetSocket")
	local pos = if socket and socket:IsA("Attachment") then socket.WorldPosition else (ped.CFrame * CFrame.new(0, ped.Size.Y / 2, 0)).Position
	local dir = (if socket and socket:IsA("Attachment") then socket.WorldCFrame else ped.CFrame).LookVector -- the plot's open front
	-- a pet wider than its bay is drawn smaller, but a Giant never under 1.3x and a Colossal never under 1.6x, so the size
	-- still reads; the sign always shows the true size (Day 9)
	local bay = tonumber(ped:GetAttribute("Bay")) or 8
	local fit = bay * 1.25 / (PetsConfig.Footprint[species] or 5)
	scale = math.min(scale, math.max(fit, if scale >= 2.5 then 1.6 elseif scale >= 1.75 then 1.3 else 1))
	local model = M.BuildPetModel(species, scale, if type(mut) == "string" then mut else "None")
	local flying = model:GetAttribute("Flying") == true
	local base = CFrame.lookAt(pos, pos + dir) + Vector3.new(0, if flying then 0.8 * scale else 0.05, 0)
	model:PivotTo(base)
	model.Parent = pedFolder
	local boxCF, boxSize = model:GetBoundingBox()
	ped:SetAttribute("ShownTop", boxCF.Y + boxSize.Y / 2 - pos.Y) -- client-local: WorldBillboards lifts the sign over it
	local ringD = math.max(ped.Size.X, ped.Size.Z) * 1.15 + 0.5 -- glow plate hugging the pedestal top
	local ring = Instance.new("Part")
	ring.Name = "RarityRing"
	ring.Shape = Enum.PartType.Cylinder
	ring.Size = Vector3.new(0.12, ringD, ringD)
	ring.CFrame = CFrame.new(pos + Vector3.new(0, 0.07, 0)) * CFrame.Angles(0, 0, math.pi / 2)
	ring.Material = Enum.Material.Neon
	ring.Color = PetsConfig.Rarities[rarity].Color
	ring.Transparency = 0.45
	ring.Anchored = true
	ring.CanCollide = false
	ring.CanQuery = false
	ring.CanTouch = false
	ring.CastShadow = false
	ring.Parent = pedFolder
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
		sp.EmissionDirection = Enum.NormalId.Right -- the ring is a cylinder on its side: its +X is world up
		sp.SpreadAngle = Vector2.new(25, 25)
		sp.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45 * math.sqrt(scale)), NumberSequenceKeypoint.new(1, 0) })
		sp.Transparency = NumberSequence.new(0.1, 1)
		sp.Parent = ring
	end
	local rig = makeRig(model)
	rig.style = PetStyles.Attach(model, species, "Pedestal", scale)
	local d: Display = { rig = rig, base = base, phase = math.random() * 6.28, ring = ring, flying = flying, scale = scale }
	displays[ped] = d
	table.insert(displayList, d)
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

local function stepDisplays(now: number, camPos: Vector3)
	local n = #displayList
	local budget = PEDESTAL_PER_FRAME
	for _ = 1, n do
		if budget <= 0 then
			break
		end
		rr = rr % n + 1
		local d = displayList[rr]
		local dist = (d.base.Position - camPos).Magnitude
		local st = d.rig.style
		if dist <= PEDESTAL_RANGE then
			budget -= 1
			local t = now + d.phase
			local bob = (math.sin(t * 1.6) * 0.5 + 0.5) * (if d.flying then 0.45 else 0.15) * d.scale
			local off = if st then st:Step(now, if dist < STYLE_NEAR then 0 else 1, true, false) else IDENT
			poseRig(d.rig, d.base * CFrame.new(0, bob, 0) * CFrame.Angles(0, math.sin(t * 0.45) * math.rad(28), 0) * off)
		elseif st and st.last ~= nil then
			st:Sleep() -- Day 8: out of range: aura off and its share of the budget back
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
	stepDisplays(now, camPos)
	if now >= revealDrivenUntil then
		stepPops(dt, now)
	end
	for _, p in previews do
		if onScreen(p.vf) then
			p.yaw += dt * 0.5
			placeCamera(p)
		end
	end
	stepRainbows(now)
	if now >= revealDrivenUntil then
		PetVFX.Step(dt)
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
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
