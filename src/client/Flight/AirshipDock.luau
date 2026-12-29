--!strict
-- AirshipDock (2026-12-25, plan docs/superpowers/plans/2026-12-25-warp-safe-airship.md): the player's own pet airship at its pier in the
-- hub, seen only by him. WorldBuilder/Hub builds the pier with two invisible parts: AirshipBerth (the middle of the ship's deck, LookVector
-- = the way out) and AirshipCrates (the middle of the crate pile's foot). The models: ReplicatedStorage.Assets.Props.Airship1 to 3 and
-- AirshipCrate (tools/art/airship.py). It reads attributes of the LocalPlayer that AirshipServer sets:
--   ShipLook      1 to 3 = the model; 0 or none = no ship. BestZone under UnlockZone = no ship either
--   ShipCrew      the pets on its deck, "Species:Mutation,Species:Mutation"
--   ShipCrates    the pile on the pier. When it rises, the ship comes in and throws the new ones over; opened ones go at once
--   ShipSailing   true = the ship is away
-- Home -> Out -> Away -> In -> Drop -> Home; Next() is the whole rule, tools/airship_dock_test.py plays it without Studio. What changes
-- while nobody looks (farther than FAR, before the first look) is simply there. Performance Mode: fewer steps a second at rest.
-- Reduced Motion: no bob, no flap, and the ship fades instead of flying.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local AirshipConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("AirshipConfig") :: ModuleScript) :: any
local PetVisualController = require(script.Parent.Parent:WaitForChild("PetVisualController") :: ModuleScript) :: any

local M = {}

type Act = "Home" | "Out" | "Away" | "In" | "Drop"
type Ship = { Model: Model, Hull: BasePart, Parts: { BasePart }, At: { CFrame }, Hinge: { CFrame }, Side: { number }, Now: { CFrame } }

local FAR = 250 -- studs from the player to the berth
local OUT, IN, CALM = 4, 3.2, 0.8 -- seconds of a flight away, of one back, of either with Reduced Motion
local REST = 0.8 -- seconds the ship lies at the pier before it leaves
local HOP, NEXT_HOP, THROWN = 0.7, 0.25, 3 -- a crate's way to the pile, the time to the next one, how many are thrown at most
local PET = 0.4 -- a pet on the deck, of its own size
local PILE = { -- where the crates lie on the pier (the ones over nine do not show): x, y, z, turned
	{ -1.72, 0, -1.72, 2 }, { 1.72, 0, -1.72, -3 }, { -1.72, 0, 1.72, -2 }, { 1.72, 0, 1.72, 3 },
	{ -1.72, 2.95, -1.72, -3 }, { 1.72, 2.95, -1.72, 2 }, { -1.72, 2.95, 1.72, 3 }, { 1.72, 2.95, 1.72, -2 },
	{ 0, 5.9, 0, 12 },
}

local lp = Players.LocalPlayer
local ctx: any = nil
local berth: CFrame, foot: CFrame = CFrame.identity, CFrame.identity
local props: Instance? = nil
local folder: Folder? = nil

local ship: Ship? = nil
local look, crew = 0, "" -- the look and the crew `ship` has
local act: Act = "Away"
local t = 0 -- seconds in this act
local clock, beat = 0, 0 -- seconds of the bob, radians of the flap
local held = 0 -- time not yet stepped (Performance Mode)
local pile: { Model } = {}
local lying = 0 -- crates that lie on the pier
local thrown = 0 -- of the crates on their way in this Drop
local wanted, sailing = 0, false
local conn: RBXScriptConnection? = nil
local faded = 0

local function smooth(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

local function calm(): boolean
	return ctx.State.Settings.ReducedMotion == true
end

-- what the ship does after `at` seconds of `now`; more = it has crates that do not lie on the pier yet, throw = seconds they fly
function M.Next(now: Act, at: number, more: boolean, away: boolean, still: boolean, throw: number): Act
	if now == "Home" then
		return if more then "Drop" elseif away and at >= REST then "Out" else now
	elseif now == "Out" then
		return if at >= (if still then CALM else OUT) then "Away" else now
	elseif now == "Away" then
		return if more or not away then "In" else now
	elseif now == "In" then
		return if at < (if still then CALM else IN) then now elseif more then "Drop" else "Home"
	end
	return if at >= throw then "Home" else now
end

-- the way of a flight, u 0 to 1, from the berth in its own frame (x right, y up, -z ahead): up over the balustrade, then out over the
-- valley, 20 studs or more off the trees and off section 1's temple, which stands to the left of it; and back down from the left behind it, over the gangway, so that it always
-- arrives with its bow to the way out
function M.Way(now: Act, u: number): (number, number, number)
	if now == "In" then
		local v = 1 - u
		return -120 * v ^ 3, 95 * v ^ 1.6, 70 * v ^ 1.5
	end
	return 0, 10 * smooth(u / 0.3) + 150 * u ^ 1.7, -300 * u ^ 2.4
end

local function flying(now: Act, u: number): CFrame
	local x, y, z = M.Way(now, u)
	local x0, _, z0 = M.Way(now, math.max(u - 0.02, 0))
	local x1, _, z1 = M.Way(now, math.min(u + 0.02, 1))
	local turn = math.atan2(x0 - x1, z0 - z1) -- the bow along the way
	return CFrame.new(x, y, z) * CFrame.Angles(0, turn, 0) * CFrame.Angles((if now == "In" then -0.1 else 0.2) * math.sin(math.pi * u), 0, 0.3 * math.abs(turn)) -- it turns to the left
end

local function fade(k: number)
	if ship and k ~= faded then
		faded = k
		for _, p in ship.Parts do
			p.LocalTransparencyModifier = k
		end
	end
end

-- every part of the ship at its place: the whole ship at `at`, the wings turned up by `up` radians round their hinges
local function put(at: CFrame, up: number)
	local s = ship :: Ship
	for i, own in s.At do
		s.Now[i] = if s.Side[i] == 0 then at * own else at * s.Hinge[i] * CFrame.Angles(0, 0, s.Side[i] * up) * own
	end
	workspace:BulkMoveTo(s.Parts, s.Now, Enum.BulkMoveMode.FireCFrameChanged)
end

-- the pets of `list` (ShipCrew) at the ship's places, their feet on the deck, looking ahead; put in `parent`. AirshipScreen uses it too
function M.Crew(hull: BasePart, list: string, parent: Instance): { Model }
	local out: { Model } = {}
	for i, one in string.split(list, ",") do
		local place = hull:FindFirstChild("Crew" .. i)
		local id, mutation = string.match(one, "^(.-):(.*)$")
		if id and place and place:IsA("Attachment") then
			local ok, pet = pcall(PetVisualController.BuildPetModel, id, PET, mutation, true)
			if ok and typeof(pet) == "Instance" and pet:IsA("Model") then
				pet:PivotTo(CFrame.identity)
				local box, size = pet:GetBoundingBox()
				pet:PivotTo(place.WorldCFrame * CFrame.new(-box.X, size.Y / 2 - box.Y, -box.Z))
				pet.Parent = parent
				table.insert(out, pet)
			end
		end
	end
	return out
end

local function build(n: number)
	if ship then
		ship.Model:Destroy()
		ship = nil
	end
	look = n
	local from = props and props:FindFirstChild("Airship" .. n)
	if not (from and from:IsA("Model")) then
		return
	end
	task.spawn(function() -- a picture that is not loaded yet leaves the model grey: this look's, the next one's and the crate's
		pcall(ContentProvider.PreloadAsync, ContentProvider, { from, (props :: Instance):FindFirstChild("Airship" .. n + 1) or from, (props :: Instance):FindFirstChild("AirshipCrate") or from })
	end)
	local model = from:Clone()
	local s: Ship = { Model = model, Hull = nil :: any, Parts = {}, At = {}, Hinge = {}, Side = {}, Now = {} }
	model:PivotTo(CFrame.identity)
	for _, p in model:GetChildren() do
		if p:IsA("BasePart") then
			local side = if p.Name == "WingR" then 1 elseif p.Name == "WingL" then -1 else 0
			local h = if side ~= 0 then p:FindFirstChild("Hinge") else nil
			local hinge = CFrame.new(if h and h:IsA("Attachment") then h.WorldPosition else Vector3.zero)
			p.CanCollide, p.CanQuery, p.CanTouch, p.Anchored = false, false, false, true
			table.insert(s.Parts, p)
			table.insert(s.Side, side)
			table.insert(s.Hinge, hinge)
			table.insert(s.At, hinge:Inverse() * p.CFrame)
			table.insert(s.Now, p.CFrame)
			if p.Name == "Hull" then
				s.Hull = p
			end
		end
	end
	if not s.Hull then
		warn("[AirshipDock] " .. from.Name .. " has no Hull")
		return
	end
	for _, pet in M.Crew(s.Hull, crew, model) do
		for _, p in pet:GetDescendants() do
			if p:IsA("BasePart") then
				p.CanCollide, p.CanQuery, p.CanTouch, p.Anchored = false, false, false, true
				table.insert(s.Parts, p)
				table.insert(s.Side, 0)
				table.insert(s.Hinge, CFrame.identity)
				table.insert(s.At, p.CFrame)
				table.insert(s.Now, p.CFrame)
			end
		end
	end
	ship, faded = s, 0
end

local function spot(i: number): CFrame
	local p = PILE[i]
	return foot * CFrame.new(p[1], p[2], p[3]) * CFrame.Angles(0, math.rad(p[4]), 0)
end

local function crate(i: number): Model?
	local from = props and props:FindFirstChild("AirshipCrate")
	if not pile[i] and from and from:IsA("Model") then
		pile[i] = from:Clone()
	end
	return pile[i]
end

-- n crates on the pier
local function heap(n: number)
	lying = n
	for i = 1, #PILE do
		local c = if i <= n then crate(i) else pile[i]
		if c then
			c:PivotTo(spot(i))
			c.Parent = if i <= n then folder else nil
		end
	end
end

local function throwTime(): number
	return if calm() then 0 else HOP + (thrown - 1) * NEXT_HOP
end

-- 2026-12-28 (owner: "see how adding a sound looks"): it leaves with strong wing beats and the wind under it, comes home the same way, lower at the end, and each crate lands
-- on the pier with a soft knock. Heard from the ship itself, so it is quiet from afar
local SOUND: { [string]: { { any } } } = { -- after so many seconds: key, volume, pitch
	Out = { { 0, "WingFlapBig", 0.38, 0.8 }, { 0.15, "WhooshLow", 0.45, 1 }, { 0.75, "WingFlapBig", 0.34, 0.84 }, { 1.5, "WingFlapBig", 0.28, 0.88 }, { 2.25, "WingFlapBig", 0.2, 0.92 } },
	In = { { 0.7, "WingFlapBig", 0.2, 0.92 }, { 1.4, "WingFlapBig", 0.28, 0.86 }, { 1.7, "WhooshLow", 0.4, 0.9 }, { 2.2, "WingFlapBig", 0.34, 0.8 }, { 2.95, "WingFlapBig", 0.3, 0.74 } },
}
local function sound(new: Act)
	local hull = ship and ship.Hull
	local cues = if new == "Drop" then {} else SOUND[new] or {}
	if new == "Drop" and not calm() then
		cues = {}
		for k = 1, thrown do
			table.insert(cues, { (k - 1) * NEXT_HOP + HOP, "BodyThud", 0.3, 1 + 0.08 * k })
		end
	end
	for _, c in cues do
		task.delay(c[1], function()
			if hull and hull.Parent and hull:IsDescendantOf(workspace) and act == new then
				ctx.State.PlaySfx(c[2], { At = hull, Volume = c[3], Pitch = c[4] })
			end
		end)
	end
end

local function begin(new: Act)
	if act == "Drop" then
		heap(wanted)
	end
	act, t = new, 0
	if new == "Drop" then
		thrown = math.min(wanted - lying, THROWN)
		heap(wanted - thrown)
	end
	if ship then
		ship.Model.Parent = if new == "Away" then nil else folder
	end
	sound(new)
end

-- the crates in the air: each from the ship's deck in a bow to its place; the last of them land on top
local function throwing()
	local spotOnDeck = ship and ship.Hull:FindFirstChild("Crates")
	if calm() or not (spotOnDeck and spotOnDeck:IsA("Attachment")) then
		return
	end
	for k = 1, thrown do
		local u = math.min((t - (k - 1) * NEXT_HOP) / HOP, 1)
		local c = if u > 0 and lying + k <= #PILE then crate(lying + k) else nil
		if c then
			local to = spot(lying + k)
			local at = spotOnDeck.WorldPosition:Lerp(to.Position, u) + Vector3.new(0, 24 * u * (1 - u), 0)
			c:PivotTo(CFrame.new(at) * to.Rotation * CFrame.Angles(2 * math.pi * smooth(u), 0, 0))
			c.Parent = folder
		end
	end
end

local function step(dt: number)
	if not ship then
		return
	end
	held += dt
	if ctx.State.Settings.LowEffects == true and act == "Home" and held < 0.05 then
		return
	end
	dt = held
	held = 0
	t += dt
	local still = calm()
	local new = M.Next(act, t, wanted > lying, sailing, still, throwTime())
	if new ~= act then
		begin(new)
	end
	if act == "Away" then
		return
	end
	local go = act == "Out" or act == "In"
	local u = if go then math.min(t / (if still then CALM elseif act == "Out" then OUT else IN), 1) else 0
	if still then
		put(berth, 0)
		fade(if act == "Out" then u elseif act == "In" then 1 - u else 0)
	else
		-- strong strokes on the way, a slow one at the pier; the bob fades while it flies
		local strong = if act == "Out" then math.min(t / 0.5, 1) elseif act == "In" then 1 - smooth((u - 0.7) / 0.3) else 0
		clock += dt
		beat = (beat + dt * (2 + 7 * strong)) % (2 * math.pi)
		local sway = 1 - strong
		local at = berth * CFrame.new(0, 0.35 * sway * math.sin(clock * 1.3), 0) * CFrame.Angles(0.012 * sway * math.sin(clock * 0.9), 0, 0.02 * sway * math.sin(clock * 1.1))
		put(if go then at * flying(act, u) else at, math.sin(beat) * (0.12 + 0.43 * strong) - 0.28 * strong)
		fade(if act == "Out" then smooth((t - OUT + 0.7) / 0.7) elseif act == "In" then 1 - smooth(t / 0.7) else 0)
	end
	if act == "Drop" then
		throwing()
	end
end

-- as things are now, without a flight
local function snap()
	act, t, held = if sailing then "Away" else "Home", 0, 0
	heap(wanted)
	if ship then
		put(berth, 0)
		fade(0)
		ship.Model.Parent = if sailing then nil else folder
	end
end

local function read()
	local n = tonumber(lp:GetAttribute("ShipLook")) or 0
	local on = n >= 1 and (tonumber(lp:GetAttribute("BestZone")) or 0) >= AirshipConfig.UnlockZone
	wanted = if on then math.max(0, math.floor(tonumber(lp:GetAttribute("ShipCrates")) or 0)) else 0
	sailing = lp:GetAttribute("ShipSailing") == true
	n = if on then n else 0
	local pets = lp:GetAttribute("ShipCrew") or ""
	if n ~= look or pets ~= crew then
		local first = look == 0 or n == 0
		crew = pets
		build(n)
		if first then
			snap()
		elseif ship then
			ship.Model.Parent = if act == "Away" then nil else folder
		end
	end
	if wanted < lying and act ~= "Drop" then
		heap(wanted) -- opened
	end
end

local function near(): boolean
	local ch = lp.Character
	local root = ch and ch:FindFirstChild("HumanoidRootPart")
	return root ~= nil and root:IsA("BasePart") and (root.Position - berth.Position).Magnitude <= FAR
end

function M.Init(c: any)
	ctx = c
end

function M.Start(c: any)
	ctx = c
	local pier = workspace:WaitForChild("HubIsland"):WaitForChild("Airship", 60)
	local at, crates = pier and pier:WaitForChild("AirshipBerth", 20), pier and pier:WaitForChild("AirshipCrates", 20)
	props = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("Props", 60)
	if not (at and at:IsA("BasePart") and crates and crates:IsA("BasePart") and props) then
		warn("[AirshipDock] the pier or its models are missing")
		return
	end
	berth, foot = at.CFrame, crates.CFrame
	local f = Instance.new("Folder")
	f.Name = "OwnAirship"
	folder = f
	for _, name in { "ShipLook", "ShipCrew", "ShipCrates", "ShipSailing", "BestZone" } do
		lp:GetAttributeChangedSignal(name):Connect(read)
	end
	read()
	local onStep = ctx.PerfStats.Wrap("AirshipDock", step)
	while true do
		local on = look > 0 and near()
		if on and not conn then
			snap()
			f.Parent = workspace
			conn = RunService.Heartbeat:Connect(onStep)
		elseif not on and conn then
			conn:Disconnect()
			conn = nil
			f.Parent = nil
		end
		task.wait(0.5)
	end
end

return M
