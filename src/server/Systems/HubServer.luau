--!strict
-- HubServer (S1b, Wave 1): the HubAction dispatcher (docs/CONTRACTS.md section 4) except
-- ReturnToHub (FlightServer) and PromptPurchase (MonetizationServer);
-- plot ownership and pedestal attributes (section 5); a 1 Hz tick for plot income (banked every 5 s), the
-- Flap Training (Day 15: at each plot) and the Closest Upgrade toast; character wings; section breakthroughs.
-- Frozen API (section 7): RegisterAction, AwardBreakthroughs, GetPlotIndex, AttachWing; Wave 2: RefreshPedestals.
-- Equip actions need ActiveState "Hub"; BuyWing needs the station and Train the own TrainSpot within StationRadius.
-- Every Stardust move goes through ProfileManager.AddStardust/SpendStardust. Handlers never yield between a check and
-- its mutation: pass lookups run before the checks, badge awards and pet grants after the mutation.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GroupService = game:GetService("GroupService")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local SettingsConfig = require(Config:WaitForChild("SettingsConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig", 10) :: ModuleScript) :: any
local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
local PedestalPlan = require(Shared:WaitForChild("PedestalPlan", 10) :: ModuleScript) :: any
local Remotes = require(Shared:WaitForChild("Remotes", 10) :: ModuleScript) :: any
local CodesConfig = require(game:GetService("ServerScriptService"):WaitForChild("Core", 10):WaitForChild("CodesConfig", 10) :: ModuleScript) :: any

type Info = { [string]: any }
type Handler = (Player, any) -> (boolean, Info?)
type PlayerState = {
	plot: number?,
	closest: { [number]: boolean },
	training: boolean,
	trainAcc: number,
	trainStreak: number, -- flaps in a row (the Lift); 0 again after ShopConfig.Training.ComboGap seconds without one
	trainGust: number, -- flaps in the GUST gauge (0 .. GaugeFlaps - 1)
	trainMegas: number, -- Mega Gusts this visit (every JackpotEvery-th is a Jackpot Gust)
	flapNext: number, -- os.clock() the next paid flap is due (never reset: toggling Train cannot buy a flap)
	flapAt: number, -- os.clock() of the last paid flap
	flapAcc: number,
	trainStats: { [string]: number }, -- this training visit, for analytics
	lastEquip: number, -- os.clock() of the last equip change (EQUIP_COOLDOWN)
	lastPen: number, -- os.clock() of the last pen change (PEN_COOLDOWN, Day 17)
	lastTeleport: number, -- os.clock() of the last TeleportTo
	newWings: { boolean }?, -- the pair he has bought and does not wear yet (BuyWing); each purchase has a table of its own
	conns: { RBXScriptConnection }, -- character connections, disconnected on leave
	giftStart: number, -- server time this visit's playtime gifts count from (GiftStart attribute)
	gifts: { [number]: boolean }, -- playtime gifts claimed this visit
}

local HubServer = {}

local PEDESTALS: number = WorldConfig.PEDESTALS_PER_PLOT -- 10 per plot; MaxPedestals never exceeds it
local MAX_TICK_DT = 3 -- a server hitch never pays more than this many seconds at once
local CLOSEST_UPGRADE_FRACTION = 0.8
local FTUE_DONE_STEP = 5
local FTUE_POTION_MINUTES = 5 -- 2x Luck for finishing the tutorial
local FTUE_MAX_STEP = 50
local MAX_BATCH = 200 -- DeletePet uids per call (largest bag)
local FALLBACK_RATE = 12 -- HubAction calls per second when RemoteValidator is missing
local TELEPORT_COOLDOWN = 2 -- s between hub teleports per player
local CODE_TRIES, CODE_WAIT = 5, 60 -- wrong codes, and the seconds until he may try again
local ASK_AFTER, ASK_GAP = 600, 60 -- s of play before Roblox's own questions (actions.Ask), and between the two
local EQUIP_COOLDOWN = 0.5 -- s between equip changes per player (a wing rebuild replicates to every client)
local PEN_COOLDOWN = 0.3 -- s between pen changes per player (each one rebuilds a pen pet on every client nearby)
local VIP_PEDESTALS: number = ShopConfig.PassPerks.VIP.Pedestals
local WING_MODEL = "ConstellationWings" -- unique, so avatar accessories named "Wings" are never touched
local DEFAULT_ATTACH = CFrame.new(0, 0.25, 0.7)
local PEDESTAL_DEFAULTS: { [string]: any } = {
	Unlocked = false, PetSpecies = "", PetScale = 1, PetSize = "Normal", PetMut = "None", PetRarity = "", PetOneIn = 0, IncomePerSec = 0, Pending = 0,
}

local ctx: any = nil
local pm: any = nil -- ProfileManager (loads before HubServer)
local resultRemote: any = nil
local notifyRemote: any = nil
local actions: { [string]: Handler } = {}
local state: { [Player]: PlayerState } = {}
local plotOwner: { [number]: Player } = {}
local fallbackHits: { [Player]: any } = {}
local lastTickWarn = 0
local offline: any = nil -- OfflineServer

-- helpers ------------------------------------------------------------------------------------------------------------

local function fail(reason: string, extra: Info?): (boolean, Info)
	local info: Info = extra or {}
	info.reason = reason
	return false, info
end

-- Integer in [lo, hi], else nil (rejects NaN, inf, fractions and non-numbers).
local function int(v: any, lo: number, hi: number): number?
	if type(v) ~= "number" or v ~= v or v % 1 ~= 0 or v < lo or v > hi then
		return nil
	end
	return v
end

local function hasPass(player: Player, key: string): boolean
	local ms = ctx and ctx.Get("MonetizationServer")
	return ms ~= nil and type(ms.HasPass) == "function" and ms.HasPass(player, key) == true
end

local function stardustMult(player: Player): number
	return if hasPass(player, "DoubleStardust") then ShopConfig.PassPerks.DoubleStardust.StardustMult else 1
end

local function funnel(player: Player, step: string)
	local am = ctx and ctx.Get("AnalyticsManager")
	if am and type(am.LogFunnel) == "function" then
		am.LogFunnel(player, step)
	end
end

local function sectionStep(player: Player, z: number, name: string)
	local am = ctx and ctx.Get("AnalyticsManager")
	if am and type(am.LogStep) == "function" then
		am.LogStep(player, "Sections", z, name)
	end
end

local function custom(player: Player, name: string, value: number)
	local am = ctx and ctx.Get("AnalyticsManager")
	if am and type(am.LogCustom) == "function" then
		am.LogCustom(player, name, value)
	end
end

local function notify(player: Player, kind: string, data: Info)
	if notifyRemote and player.Parent then
		notifyRemote:FireClient(player, kind, data)
	end
end

local function setIf(inst: Instance, name: string, value: any)
	if inst:GetAttribute(name) ~= value then
		inst:SetAttribute(name, value)
	end
end

local function xzDist(a: Vector3, b: Vector3): number
	local dx, dz = a.X - b.X, a.Z - b.Z
	return math.sqrt(dx * dx + dz * dz)
end

local function rootPart(player: Player): BasePart?
	local char = player.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	return if hrp and hrp:IsA("BasePart") then hrp else nil
end

local function torsoOf(char: Model): BasePart?
	local t = char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	return if t and t:IsA("BasePart") then t else nil
end

-- Same XZ station check for every hub station (WorldConfig.Hub.*, built there by S3).
local function nearStation(player: Player, pos: Vector3): boolean
	local hrp = rootPart(player)
	return hrp ~= nil and xzDist(hrp.Position, pos) <= WorldConfig.Hub.StationRadius
end

-- Day 15: Flap Training happens at the player's own plot (WorldConfig.TrainSpot), within the same XZ radius as a hub
-- station. The plot comes from the server's own table, never from the client, so nobody trains at another plot.
local function atTrainSpot(player: Player, plot: number?): boolean
	return plot ~= nil and nearStation(player, WorldConfig.TrainSpot(plot).Position)
end

-- Server ActiveState is Hub -> Flying -> Landing -> Hub (nil = not set yet = Hub).
-- Studio only: ServerStorage TestSessionSeconds (EventServer's seam) moves every visit that far forward
local function studioSessionOffset(): number
	if game:GetService("RunService"):IsStudio() then
		return tonumber(game:GetService("ServerStorage"):GetAttribute("TestSessionSeconds")) or 0
	end
	return 0
end

local function inHub(player: Player): boolean
	return (player:GetAttribute("ActiveState") or "Hub") == "Hub"
end

-- At most one equip change per EQUIP_COOLDOWN; true starts the cooldown. Called after the no-op checks.
local function equipReady(player: Player): boolean
	local st = state[player]
	local now = os.clock()
	if not st or now - st.lastEquip < EQUIP_COOLDOWN then
		return false
	end
	st.lastEquip = now
	return true
end

-- Day 17: the same for a pen change (SetPedestals), on its own clock so an equip right before it is not refused.
local function penReady(player: Player): boolean
	local st = state[player]
	local now = os.clock()
	if not st or now - st.lastPen < PEN_COOLDOWN then
		return false
	end
	st.lastPen = now
	return true
end

-- pets ---------------------------------------------------------------------------------------------------------------

-- Unlocked pedestals: saved MaxPedestals + the VIP pedestal (ProfileManager.MaxPedestals), never above the plot's 10.
local function maxPed(player: Player): number
	return math.min(pm.MaxPedestals(player), PEDESTALS)
end

local function scaleOf(pet: any): number
	return (PetsConfig.Sizes[pet.SizeTier] or PetsConfig.Sizes.Normal).Scale
end

-- The owned pet with this uid when PetsConfig knows its species (unknown species stay saved but unusable).
local function ownedPet(data: any, uid: any): any
	local pet = if type(uid) == "string" then data.OwnedPets[uid] else nil
	return if type(pet) == "table" and PetsConfig.ById[pet.SpeciesId] then pet else nil
end

local function equippedPet(data: any): any
	return ownedPet(data, data.EquippedPets[1])
end

local function slotOf(data: any, uid: string): number?
	for k, rec in data.PlotSlots do
		if rec.PetUid == uid then
			return k
		end
	end
	return nil
end

-- a pet aboard the airship (AirshipServer): not for the pen, the merge or the bin until its owner takes it off
local function aboard(data: any, uid: any): boolean
	return table.find(data.Airship.Crew, uid) ~= nil
end

local function inUse(data: any, uid: string): boolean
	return data.EquippedPets[1] == uid or slotOf(data, uid) ~= nil or aboard(data, uid)
end

local function slotPet(data: any, k: number): any
	return ownedPet(data, data.PlotSlots[k].PetUid)
end

-- Uid "p<n>": skips taken ids and leaves the counter past the id used, so it never collides with PetGachaServer
-- whether that bumps PetUidCounter before or after using it.
local function newUid(data: any): string
	local n = math.max(0, math.floor(tonumber(data.PetUidCounter) or 0))
	while data.OwnedPets["p" .. n] do
		n += 1
	end
	data.PetUidCounter = n + 1
	return "p" .. n
end

-- LuckMath.PedestalIncome inputs shared by every slot: equipped pet StardustPct, unique pets in the index, and the
-- Income ladder x the DoubleStardust pass; and for the pets that are only sold: what the best other pet earns, how much more all
-- others earn beside a friend of everyone, and whether an event is on.
local function incomeContext(player: Player, data: any): (number, number, number, { Best: number, Friend: number, Event: boolean })
	local eq = equippedPet(data)
	local pct = if eq then PetsConfig.EquipStatsFor(eq.SpeciesId, eq.SizeTier, eq.MutMod).StardustPct else 0
	local indexCount = 0
	for _ in data.UnlockedIndexIds do
		indexCount += 1
	end
	local friend = 0
	for k = 1, maxPed(player) do
		local pet = slotPet(data, k)
		friend = math.max(friend, pet and PetsConfig.ById[pet.SpeciesId].Friend or 0)
	end
	local more = { Best = LuckMath.BestIncome(data.OwnedPets, data.BestZone), Friend = friend, Event = ctx.Get("EventServer").ActiveMajor() ~= nil }
	return pct, indexCount, stardustMult(player) * (ShopConfig.LadderValue("Income", data.Levels)), more
end

local function slotRate(data: any, k: number, pct: number, indexCount: number, mult: number, more: { Best: number, Friend: number, Event: boolean }): number
	local pet = slotPet(data, k)
	if not pet then
		return 0
	end
	local def = PetsConfig.ById[pet.SpeciesId]
	return LuckMath.PedestalIncome(pet, pct, indexCount, mult, more.Best)
		* (if def.Friend then 1 else 1 + more.Friend)
		* (if more.Event then def.Party or 1 else 1)
end

-- Moves the whole Stardust out of a slot (the fraction stays banked) and returns it.
local function takeWhole(rec: any): number
	local whole = math.floor(rec.PendingStardust)
	if whole < 1 then
		return 0
	end
	rec.PendingStardust -= whole
	return whole
end

-- plots --------------------------------------------------------------------------------------------------------------

local function plotModel(index: number?): Instance?
	if not index then
		return nil
	end
	local plots = workspace:FindFirstChild("Plots")
	return if plots then plots:FindFirstChild("Plot_" .. index) else nil
end

-- Pedestal attributes of the owner's plot (CONTRACTS 5). setIf skips unchanged values, so the 1 Hz tick only
-- replicates Pending and IncomePerSec as they move.
local function syncPlot(player: Player, data: any, st: PlayerState)
	local plot = plotModel(st.plot)
	if not plot then
		return
	end
	local pct, indexCount, mult, more = incomeContext(player, data)
	local unlocked = maxPed(player)
	setIf(plot, "PenLevel", select(2, ShopConfig.LadderValue("Income", data.Levels))) -- the fence's look (Flight/PenStations)
	for k = 1, PEDESTALS do
		local ped = plot:FindFirstChild("Pedestal_" .. k)
		if ped then
			local pet = if k <= unlocked then slotPet(data, k) else nil -- a VIP space shows empty until the pass is known
			setIf(ped, "Unlocked", k <= unlocked)
			setIf(ped, "PetSpecies", if pet then pet.SpeciesId else "")
			setIf(ped, "PetScale", if pet then scaleOf(pet) else 1)
			setIf(ped, "PetSize", if pet then pet.SizeTier or "Normal" else "Normal")
			setIf(ped, "PetMut", if pet then pet.MutMod or "None" else "None")
			setIf(ped, "PetRarity", if pet then pet.Rarity or "" else "")
			setIf(ped, "PetOneIn", if pet then tonumber(pet.OneIn) or 0 else 0)
			setIf(ped, "IncomePerSec", math.floor((if pet then slotRate(data, k, pct, indexCount, mult, more) else 0) * 100 + 0.5) / 100)
			setIf(ped, "Pending", math.floor(data.PlotSlots[k].PendingStardust))
		end
	end
end

local function clearPlot(index: number)
	local plot = plotModel(index)
	if not plot then
		return
	end
	plot:SetAttribute("OwnerUserId", 0)
	plot:SetAttribute("OwnerName", "")
	plot:SetAttribute("PenLevel", 0)
	for k = 1, PEDESTALS do
		local ped = plot:FindFirstChild("Pedestal_" .. k)
		if ped then
			for name, v in PEDESTAL_DEFAULTS do
				ped:SetAttribute(name, v)
			end
		end
	end
end

-- Lowest free plot 1..8 (a plot whose owner already left counts as free).
local function assignPlot(player: Player): number?
	for i = 1, #WorldConfig.Plots do
		local owner = plotOwner[i]
		if not owner or not owner.Parent then
			plotOwner[i] = player
			local plot = plotModel(i)
			if plot then
				plot:SetAttribute("OwnerUserId", player.UserId)
				plot:SetAttribute("OwnerName", player.DisplayName)
			end
			player:SetAttribute("AssignedPlotIndex", i)
			return i
		end
	end
	warn("[HubServer] no free plot for " .. player.Name)
	return nil
end

-- Day 17 (owner: "Pets shouldnt automatically go into the pen, players should add it themselves"): the pen no longer
-- fills itself (Day 9's PedestalPlan.Plan is gone); players place pets with SetPedestals. After a change, a pen space
-- whose pet was merged, deleted or equipped goes empty; its banked Stardust stays. True when a space changed.
local function prune(data: any): boolean
	local stale = PedestalPlan.Stale(data.PlotSlots, data.OwnedPets, data.EquippedPets[1])
	for _, k in stale do
		data.PlotSlots[k].PetUid = ""
	end
	return #stale > 0
end

-- After every successful data change: the pen spaces when pets or the equip slot moved, Player attributes
-- (SyncAttributes also writes PetCount, EquippedPet* and EffectiveLuck), pedestal attributes, then the changed
-- snapshot keys.
local PLACE_KEYS = { "OwnedPets", "EquippedPets" }
local function commit(player: Player, data: any, keys: { string })
	for _, key in PLACE_KEYS do
		if table.find(keys, key) then
			if prune(data) and not table.find(keys, "PlotSlots") then
				table.insert(keys, "PlotSlots")
			end
			break
		end
	end
	pm.SyncAttributes(player)
	local st = state[player]
	if st then
		syncPlot(player, data, st)
	end
	pm.PushSnapshot(player, keys)
end

-- Repairs the parts of the profile HubServer owns. PlotSlots becomes a dense array 1..10 with numeric keys (a valid
-- DataStore JSON array; string keys are accepted on read). No offline plot accrual (PlotOfflineCapSeconds = 0):
-- every LastTickUnix restarts now. One equipped pet; placed pets are owned, unique, inside MaxPedestals (+ the VIP
-- pedestal, whose pass check may still be running: RefreshPedestals trims it once ownership is known), not equipped.
local function normalize(data: any)
	local now = os.time()
	local src = if type(data.PlotSlots) == "table" then data.PlotSlots else {}
	local slots = table.create(PEDESTALS)
	for k = 1, PEDESTALS do
		local r = src[k] or src[tostring(k)]
		if type(r) ~= "table" then
			r = {}
		end
		local pending = tonumber(r.PendingStardust) or 0
		if pending ~= pending or pending < 0 or pending == math.huge then
			pending = 0
		end
		slots[k] = { PetUid = if type(r.PetUid) == "string" then r.PetUid else "", PendingStardust = pending, LastTickUnix = now }
	end
	data.PlotSlots = slots
	-- Day 20 (owner: "remove pet equipping entirely, pets are placed in the pen"): the slot is read once more and emptied
	local eq = if type(data.EquippedPets) == "table" then data.EquippedPets[1] else nil
	data.EquippedPets = {}
	local seen: { [string]: boolean } = {}
	local unlocked = math.min(data.MaxPedestals + VIP_PEDESTALS, PEDESTALS)
	for k, rec in slots do
		local uid = rec.PetUid
		if uid ~= "" and (k > unlocked or seen[uid] or not data.OwnedPets[uid]) then
			rec.PetUid = ""
		elseif uid ~= "" then
			seen[uid] = true
		end
	end
	-- the pet that flew with the player takes the first free space of the saved ones (no VIP space: its pass check may
	-- still be running), else it stays in the bag; no pet is lost
	if type(eq) == "string" and data.OwnedPets[eq] and not seen[eq] then
		for k = 1, math.min(data.MaxPedestals, PEDESTALS) do
			if slots[k].PetUid == "" then
				slots[k].PetUid = eq
				break
			end
		end
	end
end

-- wings --------------------------------------------------------------------------------------------------------------

-- Placeholder pair until Assets.Wings.<Id> is inserted: 2 thin SmoothPlastic wedges per side in the tier colours,
-- a little larger each tier, around an invisible Root at the origin.
local function placeholderWings(def: any): Model
	local model = Instance.new("Model")
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(0.2, 0.2, 0.2)
	root.Transparency = 1
	root.Parent = model
	model.PrimaryPart = root
	local s = 1 + (def.Tier - 1) * 0.08
	local specs: { { any } } = {
		-- name, size (thickness, height, span), centre (x on the right side, y, z behind the back), colour
		{ "Upper", Vector3.new(0.15, 2.2 * s, 2.6 * s), Vector3.new(1.3 * s, 0.75 * s, 0.45), def.Colors.Primary },
		{ "Lower", Vector3.new(0.15, 1.3 * s, 1.9 * s), Vector3.new(1.0 * s, -0.45 * s, 0.4), def.Colors.Secondary },
	}
	for _, side in { 1, -1 } do
		-- A WedgePart's triangle lies in its local YZ plane. Turning it ~70 degrees about Y lays the span outward and
		-- swept back; the half turn about X puts the right angle at the inner top (flat leading edge, sloped trailing edge).
		local turn = CFrame.Angles(0, side * (math.pi / 2 - 0.35), 0) * CFrame.Angles(math.pi, 0, 0)
		for _, spec in specs do
			local centre: Vector3 = spec[3]
			local w = Instance.new("WedgePart")
			w.Name = spec[1] .. (if side > 0 then "R" else "L")
			w.Size = spec[2]
			w.CFrame = CFrame.new(centre.X * side, centre.Y, centre.Z) * turn
			w.Color = spec[4]
			w.Material = Enum.Material.SmoothPlastic
			w.Parent = model
		end
	end
	return model
end

-- parts AttachWing drives with a Motor6D instead of a weld (see the comment in AttachWing)
local function movingWingPart(d: Instance): boolean
	return d:IsA("BasePart") and (typeof(d:GetAttribute("Hinge")) == "Vector3" or typeof(d:GetAttribute("Spin")) == "number"
		or d:GetAttribute("Kind") == "segment" or (d:IsA("MeshPart") and (d.Name == "WingL" or d.Name == "WingR")))
end

-- Day 3 voxel wings: a glow rides on the segment named by its JointParent attribute
local function glowPart(d: Instance): boolean
	return d:IsA("BasePart") and d:GetAttribute("Kind") == "glow" and type(d:GetAttribute("JointParent")) == "string"
end

-- Puts the EquippedWingTier wings on the character: a clone of Assets.Wings.<Id> (attribute AttachCFrame, else
-- DEFAULT_ATTACH) or the placeholder. Never yields; a missing character or torso is a no-op (CharacterAdded retries).
function HubServer.AttachWing(player: Player)
	local st = state[player]
	if st then
		st.newWings = nil
	end
	local char = player.Character
	local torso = if char then torsoOf(char) else nil
	if not char or not torso then
		return
	end
	local data = pm and pm.GetData(player)
	local tier = math.clamp(if data then data.EquippedWingTier else 1, 1, #WingsConfig.List)
	local def = WingsConfig.List[tier]
	local old = char:FindFirstChild(WING_MODEL)
	if old then
		old:Destroy()
	end
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("Wings")
	local template = folder and folder:FindFirstChild(def.Id)
	local model: Model
	local attach = DEFAULT_ATTACH
	if template and template:IsA("Model") and (template.PrimaryPart or template:FindFirstChild("Root")) then
		model = template:Clone()
		local a = template:GetAttribute("AttachCFrame")
		if typeof(a) == "CFrame" then
			attach = a
		end
	else
		model = placeholderWings(def)
	end
	local found = model.PrimaryPart or model:FindFirstChild("Root")
	if not (found and found:IsA("BasePart")) then
		model:Destroy()
		return
	end
	local root = found :: BasePart
	model.PrimaryPart = root
	model.Name = WING_MODEL
	model:SetAttribute("Tier", tier) -- which pair this is: a bought one is on his back a moment later than EquippedWingTier says (BuyWing)
	-- Wing Workshop: Wing Size grows the wings about the Root before they are placed and jointed. Model:ScaleTo sizes and
	-- moves every part; the Pivot / Hinge attributes read below are Root-space positions, so they take the same factor.
	local ws = data and data.Workshop
	local scale = WorkshopConfig.Value("WingSize", if ws then ws.WingSize else 0).Scale or 1
	if scale ~= 1 then
		model:ScaleTo(model:GetScale() * scale) -- relative, as tools/art/wingspike/stage.luau: a template may not sit at 1
	end
	-- move the model rigidly so Root sits at torso * attach, then weld (position first, weld second)
	local delta = torso.CFrame * attach * root.CFrame:Inverse()
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.CFrame = delta * d.CFrame
			d.Anchored = false
			d.Massless = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			if d ~= root and not movingWingPart(d) and not glowPart(d) then
				local w = Instance.new("WeldConstraint")
				w.Part0 = root
				w.Part1 = d
				w.Parent = d
			end
		end
	end
	-- Moving parts join the Root with a Motor6D the client (Flight/WingMotion) drives; the template's WeldConstraints on
	-- them would fight the motor, so they go. Day 2 X rig: TopL/TopR/BottomL/BottomR (+ MidL/MidR) carry a Vector3
	-- attribute "Hinge" (Root space) -> Motor6D "Flap" there; a part with a number attribute "Spin" (rad/s: a fan, a ring)
	-- -> Motor6D "Spin" on the segment it names in JointParent, else on the Root, turning about SpinAxis through Pivot (no
	-- SpinAxis: about its own Z). Older v3 halves (WingL / WingR) hinge at their inner edge.
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and movingWingPart(d) then
			for _, w in model:GetDescendants() do
				if w:IsA("WeldConstraint") and (w.Part0 == d or w.Part1 == d) then
					w:Destroy()
				end
			end
			local rel = root.CFrame:ToObjectSpace(d.CFrame)
			local m6 = Instance.new("Motor6D")
			m6.Part0 = root
			m6.Part1 = d
			local pivot = d:GetAttribute("Pivot")
			if d:GetAttribute("Kind") == "segment" and typeof(pivot) == "Vector3" then
				-- Day 3 Inner / Outer rig: Inner hinges on the Root at the shoulder, Outer on its Inner at the wrist
				local parentName = d:GetAttribute("JointParent")
				local p0 = if type(parentName) == "string" then model:FindFirstChild(parentName, true) else nil
				if p0 and p0:IsA("BasePart") then
					m6.Part0 = p0
				end
				local at = root.CFrame * CFrame.new(pivot * scale)
				m6.Name = "Seg"
				m6.C0 = (m6.Part0 :: BasePart).CFrame:ToObjectSpace(at)
				m6.C1 = d.CFrame:ToObjectSpace(at)
			elseif typeof(d:GetAttribute("Spin")) == "number" then
				local parentName, axis = d:GetAttribute("JointParent"), d:GetAttribute("SpinAxis")
				local p0 = if type(parentName) == "string" then model:FindFirstChild(parentName, true) else nil
				if p0 and p0:IsA("BasePart") then
					m6.Part0 = p0
				end
				local at = if typeof(axis) == "Vector3" and typeof(pivot) == "Vector3" then root.CFrame * CFrame.lookAlong(pivot * scale, -axis) else d.CFrame
				m6.Name = "Spin"
				m6.C0 = (m6.Part0 :: BasePart).CFrame:ToObjectSpace(at)
				m6.C1 = d.CFrame:ToObjectSpace(at)
			else
				local h = d:GetAttribute("Hinge")
				local p = rel.Position
				local side = if p.X >= 0 then 1 else -1
				local hinge = if typeof(h) == "Vector3" then CFrame.new(h * scale) else CFrame.new(p.X - side * d.Size.X / 2, p.Y + 0.2 * d.Size.Y, p.Z)
				m6.Name = "Flap"
				m6.C0 = hinge
				m6.C1 = rel:Inverse() * hinge
			end
			m6.Parent = d
		end
	end
	for _, d in model:GetDescendants() do
		if glowPart(d) then
			local seg = model:FindFirstChild(d:GetAttribute("JointParent") :: string, true)
			local w = Instance.new("WeldConstraint")
			w.Part0 = if seg and seg:IsA("BasePart") then seg else root
			w.Part1 = d :: BasePart
			w.Parent = d
		end
	end
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = torso
	weld.Part1 = root
	weld.Parent = root
	model.Parent = char
end

-- the pair he has just bought, now instead of in a moment (BuyWing): he takes off, or no film shows it
function HubServer.WearBought(player: Player)
	local st = state[player]
	if st and st.newWings then
		HubServer.AttachWing(player)
	end
end

-- breakthroughs ------------------------------------------------------------------------------------------------------

-- N minutes more of the Shop's luck potion (2x Luck), pushed on as a second bought one is; commit works out the luck
local function addPotion(data: any, minutes: number): string
	return ShopConfig.AddBoost(data, "PotionLuckExpiresUnix", minutes * 60, os.time())
end

-- Claims every unclaimed ClaimedMilestones zone <= reachedZoneId, applies ZonesConfig.Breakthrough, notifies,
-- and returns the highest new zone's reward (with ZoneId, Name) or nil.
function HubServer.AwardBreakthroughs(player: Player, reachedZoneId: number): Info?
	local data = pm and pm.GetData(player)
	if not data or type(reachedZoneId) ~= "number" or reachedZoneId ~= reachedZoneId then
		return nil
	end
	local top = math.clamp(math.floor(reachedZoneId), 0, #ZonesConfig.List)
	local changed = top > data.BestZone
	if changed then
		data.BestZone = top
	end
	local best: Info? = nil
	for z = 1, top do
		local key = tostring(z)
		if not data.ClaimedMilestones[key] then
			data.ClaimedMilestones[key] = true
			changed = true
			local zone = ZonesConfig.List[z]
			local b = zone.Breakthrough
			local reward: Info = { ZoneId = z, Name = zone.Name }
			for k, v in b do
				reward[k] = v
			end
			if b.Pedestals then
				data.MaxPedestals = math.min(PEDESTALS, data.MaxPedestals + b.Pedestals)
			end
			if b.PotionMinutes then
				addPotion(data, b.PotionMinutes)
			end
			if b.GuaranteedRarityMin then
				local r = PetsConfig.Rarities[b.GuaranteedRarityMin]
				if r then
					data.GuaranteedMinTier = math.max(data.GuaranteedMinTier, r.Tier)
				end
			end
			if b.UnlockAutoDelete then
				data.AutoDeleteUnlocked = true
			end
			if b.SpeedPct then
				data.SpeedPctBonus += b.SpeedPct
			end
			if b.MultiPetTier then
				data.MultiPetTier = math.max(data.MultiPetTier, b.MultiPetTier)
			end
			if b.LuckAdd then
				data.LuckAddBonus += b.LuckAdd
			end
			if b.Trail then
				data.Trails[b.Trail] = true
			end
			sectionStep(player, z, zone.Name)
			if z == 2 or z == 3 then
				funnel(player, "Section" .. z)
			end
			best = reward
		end
	end
	if changed then
		commit(player, data, { "ClaimedMilestones", "BestZone", "MaxPedestals", "PotionLuckExpiresUnix", "PausedBoosts", "AutoDeleteUnlocked", "MultiPetTier", "Trails" })
	end
	return best
end

-- actions (each runs with loaded data; the dispatcher replies HubActionResult) ------------------------------------

local lastSnapshot: { [Player]: number } = setmetatable({}, { __mode = "k" }) :: any
actions.RequestSnapshot = function(player: Player, _p: any): (boolean, Info?)
	-- a full snapshot is the heaviest reply (100 pets, 50 rolls): at most one per 3 s, not one per HubAction rate slot
	local now = os.clock()
	if now - (lastSnapshot[player] or -math.huge) < 3 then
		return false, { reason = "Cooldown" }
	end
	lastSnapshot[player] = now
	pm.PushSnapshot(player, nil)
	return true, nil
end

-- The new pair counts from the payment on, but it is on his back HAND_OVER seconds later (owner, 2026-12-28: "you could see the upgraded
-- wings before the cutscene begins"): by then his film has begun and hides it (Cine/Sets, the actor's `late`), and he has left for it with
-- the old pair on. Without a film he has it within two seconds, whatever went wrong. Worn = the pair he had on, for the film.
local HAND_OVER = 1.8
actions.BuyWing = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local tier = int(p and p.Tier, 1, #WingsConfig.List)
	if not tier then
		return fail("Bad request")
	end
	if tier <= data.WingTier then -- any later one may be bought, at its own price; those he skips count as owned (owner, 2026-12-24)
		return fail("You already own these wings")
	end
	if not nearStation(player, WorldConfig.Hub.WingShop) then
		return fail("Walk to the Wing Shop first")
	end
	local def = WingsConfig.List[tier]
	if pm.SpendStardust(player, def.Cost, "Shop", "Wing" .. tier) ~= true then
		return fail("Not enough money", { Cost = def.Cost })
	end
	local worn = data.EquippedWingTier
	data.WingTier = tier
	data.EquippedWingTier = tier
	funnel(player, "FirstUpgrade")
	commit(player, data, { "WingTier", "EquippedWingTier" })
	local st, due = state[player], { true }
	st.newWings = due
	task.delay(HAND_OVER, function()
		if st.newWings == due then
			HubServer.AttachWing(player)
		end
	end)
	return true, { Tier = tier, Name = def.Name, Worn = worn }
end

-- Day 9: the offer card's TELEPORT button: to the open side of the Wing Shop, facing it, or (Day 15) into the player's own
-- training ring. Only from the hub, and only to these two points, so it moves nobody out of a run.
actions.TeleportTo = function(player: Player, p: any): (boolean, Info?)
	local key = p and p.Station
	if key ~= "WingShop" and key ~= "SkyTree" and key ~= "Train" and key ~= "Pen" then
		return fail("Bad request")
	end
	if not inHub(player) then
		return fail("Land first")
	end
	local st, root = state[player], rootPart(player)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not st or not root or not char or not hum or hum.Health <= 0 then
		return fail("Not right now")
	end
	if os.clock() - st.lastTeleport < TELEPORT_COOLDOWN then
		return fail("Slow down a little")
	end
	if (key == "Train" or key == "Pen") and not st.plot then
		return fail("Not right now")
	end
	st.lastTeleport = os.clock()
	hum.Sit = false
	if key == "Train" then
		char:PivotTo(WorldConfig.TrainSpot(st.plot :: number) + Vector3.new(0, 3.4, 0)) -- in the ring, under the Workshop's bar
	elseif key == "Pen" then -- before the way in, beside its sign: the pen is built anew before his eyes
		local pen = WorldConfig.PlotCFrame(st.plot :: number)
		local at = pen * Vector3.new(2.5, WorldConfig.PLOT_TOP_Y + 3, -29)
		char:PivotTo(CFrame.lookAt(at, Vector3.new(pen.X, at.Y, pen.Z)))
	else
		local cf = WorldConfig.StationCFrame(key)
		local at = cf * Vector3.new(0, 3, -9) -- 9 studs in front of the stand, facing it
		char:PivotTo(CFrame.lookAt(at, Vector3.new(cf.X, at.Y, cf.Z)))
	end
	root.AssemblyLinearVelocity = Vector3.zero
	return true, { Station = key }
end

-- Equip actions (wings and pets) only in the hub: a run reads the pet speed bonus at launch but Wing Power and luck at
-- landing, so a mid-flight swap would stack two pets. A no-op returns at once; real changes have EQUIP_COOLDOWN.
actions.EquipWing = function(player: Player, p: any): (boolean, Info?)
	if not inHub(player) then
		return fail("Land first")
	end
	local data = pm.GetData(player)
	local tier = int(p and p.Tier, 1, data.WingTier)
	if not tier then
		return fail("You don't own those wings")
	end
	if tier == data.EquippedWingTier then
		HubServer.WearBought(player)
		return true, { Tier = tier }
	end
	if not equipReady(player) then
		return fail("Slow down a little")
	end
	data.EquippedWingTier = tier
	commit(player, data, { "EquippedWingTier" })
	HubServer.AttachWing(player)
	return true, { Tier = tier }
end

-- Day 20 (owner: "Replace Equip Best with Place Best in Pen"; equipping is gone): the unlocked pen spaces hold the best
-- earners (LuckMath.PedestalIncome, a tie to the lower uid). A best pet already in the pen keeps its space; spaces with
-- other pets or none take the rest, best first. Banked money stays with its space, as with SetPedestals.
actions.PlaceBest = function(player: Player, _p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local n = maxPed(player)
	local list: { { uid: string, income: number } } = {}
	local most = LuckMath.BestIncome(data.OwnedPets, data.BestZone)
	for uid, pet in data.OwnedPets do
		if ownedPet(data, uid) and not aboard(data, uid) then
			table.insert(list, { uid = uid, income = LuckMath.PedestalIncome(pet, 0, 0, 1, most) })
		end
	end
	if #list == 0 then
		return fail("You have no pets yet")
	end
	table.sort(list, function(x, y)
		if x.income ~= y.income then
			return x.income > y.income
		end
		return x.uid < y.uid
	end)
	local best: { [string]: boolean } = {}
	local todo: { string } = {}
	for k = 1, math.min(n, #list) do
		best[list[k].uid] = true
		if not slotOf(data, list[k].uid) then
			table.insert(todo, list[k].uid)
		end
	end
	if #todo > 0 then
		if not penReady(player) then
			return fail("Slow down a little")
		end
		for k = 1, n do
			local rec = data.PlotSlots[k]
			if #todo > 0 and (rec.PetUid == "" or not best[rec.PetUid]) then
				rec.PetUid = table.remove(todo, 1) :: string
			end
		end
		funnel(player, "FirstPedestalEquip")
		commit(player, data, { "PlotSlots" })
	end
	return true, { Placed = math.min(n, #list) }
end

-- 2027-01-01 (owner: "add a button whenever you gain a new pet to immediately equip it and make sure that when its maxed it just says oen is full
-- instead of swapping the pets"): { Uids } puts pets into free spaces, in their order, as many as there is room for. It never takes one out; with no
-- space free it is refused
actions.PutInPen = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local uids = p and p.Uids
	if type(uids) ~= "table" then
		return fail("Bad request")
	end
	local placed, changed, why = 0, false, nil :: string?
	for _, uid in uids do
		local slot: number?, no: string? = nil, "That pet is on your airship"
		if not aboard(data, uid) then
			slot, no = PedestalPlan.Place(data.PlotSlots, data.OwnedPets, data.EquippedPets[1], maxPed(player), uid, nil)
		end
		if not slot then
			why = why or no
			continue
		end
		if data.PlotSlots[slot].PetUid ~= uid then
			if not changed and not penReady(player) then
				return fail("Slow down a little")
			end
			data.PlotSlots[slot].PetUid = uid
			changed = true
		end
		placed += 1
	end
	if placed == 0 then
		return fail(why or "Bad request")
	end
	if changed then
		funnel(player, "FirstPedestalEquip")
		commit(player, data, { "PlotSlots" })
	end
	return true, { Placed = placed }
end

-- Day 17 (owner: "Pets shouldnt automatically go into the pen, players should add it themselves"): { Uid, Slot? } puts
-- an owned, unequipped pet in the pen (on Slot, else the first free space; a pet already on Slot goes back to the bag),
-- { Slot, Uid = "" } takes one out. Rules in shared/PedestalPlan.Place; banked Stardust stays with its space. Allowed
-- in flight too (the pen never touches a run); PEN_COOLDOWN between real changes, a no-op answers at once.
actions.SetPedestals = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local uid = p and p.Uid
	if aboard(data, uid) then
		return fail("That pet is on your airship")
	end
	local slot, why = PedestalPlan.Place(data.PlotSlots, data.OwnedPets, data.EquippedPets[1], maxPed(player), uid, p and p.Slot)
	if not slot then
		return fail(why or "Bad request")
	end
	if data.PlotSlots[slot].PetUid == uid then
		return true, { Slot = slot, Uid = uid }
	end
	if not penReady(player) then
		return fail("Slow down a little")
	end
	local from = if uid ~= "" then slotOf(data, uid) else nil
	if from then
		data.PlotSlots[from].PetUid = ""
	end
	data.PlotSlots[slot].PetUid = uid
	if uid ~= "" then
		funnel(player, "FirstPedestalEquip")
	end
	commit(player, data, { "PlotSlots" })
	return true, { Slot = slot, Uid = uid }
end

local function collect(player: Player, data: any, from: number, to: number): number
	local total = 0
	for k = from, to do
		total += takeWhole(data.PlotSlots[k])
	end
	if total > 0 then
		pm.AddStardust(player, total, "Gameplay", "PedestalIncome")
	end
	return total
end

actions.CollectSlot = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local slot = int(p and p.Slot, 1, PEDESTALS)
	if not slot then
		return fail("Bad request")
	end
	local n = collect(player, data, slot, slot)
	commit(player, data, { "PlotSlots" })
	return true, { Slot = slot, Collected = n }
end

actions.CollectAll = function(player: Player, _p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local n = collect(player, data, 1, PEDESTALS)
	commit(player, data, { "PlotSlots" })
	return true, { Collected = n }
end

-- 3 owned, unlocked pets (a merged pen pet leaves its space, commit) of the same species + SizeTier + MutMod -> 1 pet of
-- the next SizeTier, which goes to the bag.
actions.MergePets = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local uids = p and p.Uids
	if type(uids) ~= "table" or #uids ~= 3 then
		return fail("Pick 3 matching pets")
	end
	local a, b, c = uids[1], uids[2], uids[3]
	if a == b or b == c or a == c then
		return fail("Pick 3 different pets")
	end
	local first: any = nil
	for i = 1, 3 do
		local uid = uids[i]
		local pet = ownedPet(data, uid)
		if not pet then
			return fail("You don't own those pets")
		end
		if pet.Locked then
			return fail("Unlock those pets first")
		end
		if data.EquippedPets[1] == uid then
			return fail("Take that pet out first")
		end
		if aboard(data, uid) then
			return fail("That pet is on your airship")
		end
		if first and (pet.SpeciesId ~= first.SpeciesId or pet.SizeTier ~= first.SizeTier or (pet.MutMod or "None") ~= (first.MutMod or "None")) then
			return fail("Pick 3 of the same pet, same size and same effect")
		end
		first = first or pet
	end
	local nextSize = PetsConfig.MergeSize(first.SizeTier or "Normal")
	if not nextSize then
		return fail("Colossal pets can't grow any bigger")
	end
	for i = 1, 3 do
		data.OwnedPets[uids[i]] = nil
	end
	local uid = newUid(data)
	data.OwnedPets[uid] = {
		SpeciesId = first.SpeciesId,
		Rarity = first.Rarity,
		SizeTier = nextSize,
		SizeMult = PetsConfig.Sizes[nextSize].Scale,
		MutMod = first.MutMod or "None",
		Level = 1,
		AcquiredUnix = os.time(),
		Locked = false,
	}
	commit(player, data, { "OwnedPets" })
	return true, { Uid = uid, SpeciesId = first.SpeciesId, SizeTier = nextSize, From = first.SizeTier or "Normal" }
end

-- Deletes every listed pet that is owned, unlocked and not equipped/placed; the rest are skipped. A numbered pet (the Release
-- Bundle's, bought with Robux and never to be had again) is never deleted, not even unlocked.
actions.DeletePet = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local uids = p and p.Uids
	if type(uids) ~= "table" or #uids == 0 or #uids > MAX_BATCH then
		return fail("Bad request")
	end
	local deleted = 0
	for _, uid in uids do
		local pet = ownedPet(data, uid)
		if pet and not pet.Locked and not pet.Serial and not inUse(data, uid) then
			data.OwnedPets[uid] = nil
			deleted += 1
		end
	end
	if deleted == 0 then
		return fail("Locked, placed and limited pets can't be deleted")
	end
	commit(player, data, { "OwnedPets" })
	return true, { Deleted = deleted, Skipped = #uids - deleted }
end

actions.LockPet = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local uid = p and p.Uid
	local locked = p and p.Locked
	local pet = ownedPet(data, uid)
	if not pet or type(locked) ~= "boolean" then
		return fail("Bad request")
	end
	pet.Locked = locked
	commit(player, data, { "OwnedPets" })
	return true, { Uid = uid, Locked = locked }
end

actions.ToggleAutoDelete = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	if not data.AutoDeleteUnlocked then
		return fail("Auto-Delete unlocks at Thunder Spire")
	end
	local rarity = p and p.Rarity
	local on = p and p.On
	local def = if type(rarity) == "string" then PetsConfig.Rarities[rarity] else nil
	if not def or type(on) ~= "boolean" then
		return fail("Bad request")
	end
	if def.Tier > PetsConfig.MaxAutoDeleteTier() then -- each section still keeps its two rarest
		return fail("These pets are never auto-deleted")
	end
	data.AutoDeleteRarities[rarity] = if on then true else nil
	commit(player, data, { "AutoDeleteRarities" })
	return true, { Rarity = rarity, On = on }
end

-- the money of a daily or playtime gift. The pen rate is computed now (the PenPerSec attribute is up to 1 s old and nil
-- before the first tick) and without the x2 Stardust pass, which the claim applies once to the whole gift.
local function gift(player: Player, data: any, def: any, last: number): number
	local pen = 0
	if last > 0 then
		local pct, indexCount, mult, more = incomeContext(player, data)
		for k = 1, maxPed(player) do
			pen += slotRate(data, k, pct, indexCount, mult, more)
		end
	end
	return EventsConfig.Gift(def, data.BestZone, pen / stardustMult(player))
end

-- Opens the gifts of a playtime gift, a chest or a day (EventsConfig: what a gift can hold). last = as for `gift`; source names
-- the money in the economy events. Returns what each one gave: { Kind, Minutes | Stardust | Pet }.
local function openGifts(player: Player, data: any, defs: { any }, last: number, source: string): { Info }
	local opened, keys = {}, {}
	local alwaysSaves = ctx.Get("MonetizationServer").OwnsPass(player, "MultiPet")
	for _, d in defs do
		local def = EventsConfig.GiftFor(d, alwaysSaves)
		local got: Info = { Kind = def.Kind }
		-- Day 25: a 2x Money gift to an owner of the 2x Money pass pays money, also while a boost runs (somebody's Party Boost)
		local field = if def.Kind == "Potion" then "PotionLuckExpiresUnix" elseif def.Kind == "Train" then "TrainBoostExpiresUnix"
			elseif def.Kind == "Money" and not ctx.Get("MonetizationServer").OwnsPass(player, ShopConfig.MoneyBoost.Pass) then "MoneyBoostExpiresUnix"
			else nil
		if field then -- a timed boost: pushed Minutes on, as a second bought one is
			table.insert(keys, ShopConfig.AddBoost(data, field, def.Minutes * 60, os.time()))
			got.Minutes = def.Minutes
		elseif def.Kind == "SaveAll" then
			table.insert(keys, ShopConfig.AddBoost(data, "SaveAllCredits", def.Count, os.time()))
			got.Count = def.Count
		elseif def.Kind == "Snow" then -- only from a code (Core/CodesConfig)
			data.Snowflakes += def.Count
			table.insert(keys, "Snowflakes")
			got.Count = def.Count
			ctx.Get("AnalyticsManager").LogSource(player, "Snowflakes", def.Count, data.Snowflakes, "TimedReward", source)
		elseif def.Kind == "Pet" then
			local gacha = ctx.Get("PetGachaServer")
			local ok, pet = pcall(gacha.GrantPet, player, EventsConfig.GiftPet(def, data.BestZone), def.Size, def.Mut, true) -- true: also into a full bag
			got.Pet = if ok then pet else nil
			if not ok then
				warn("[HubServer] gift pet failed: " .. tostring(pet))
			end
		else -- Stardust, or Money to a pass owner
			got.Kind = "Stardust"
			got.Stardust = math.floor(gift(player, data, def, last) * stardustMult(player))
			pm.AddStardust(player, got.Stardust, "TimedReward", source)
		end
		table.insert(opened, got)
	end
	if #keys > 0 then
		commit(player, data, keys)
	end
	return opened
end

-- 7-day streak: CooldownHours between claims, back to day 1 after GraceHours, wraps after day 7. Luck starts at CLAIM.
actions.ClaimDaily = function(player: Player, _p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local daily = EventsConfig.Daily
	local now = os.time()
	local last = data.LastDailyClaimUnix
	local cooldown = daily.CooldownHours * 3600
	if last > 0 and now - last < cooldown then
		return fail("Daily reward not ready yet", { NextUnix = last + cooldown })
	end
	local day = if last > 0 and now - last <= daily.GraceHours * 3600 then data.DailyStreak % #daily.Rewards + 1 else 1
	local r = daily.Rewards[day]
	last = if data.DailyStreak == 0 then 0 else last -- the very first one pays no minutes of the pen (gift)
	data.DailyStreak = day
	data.LastDailyClaimUnix = now
	data.DailyLuckAdd = r.LuckAdd
	data.DailyLuckExpiresUnix = now + r.LuckMinutes * 60
	local amount = math.floor(gift(player, data, r, last) * stardustMult(player))
	pm.AddStardust(player, amount, "TimedReward", "Daily" .. day)
	commit(player, data, { "DailyStreak", "LastDailyClaimUnix", "DailyLuckExpiresUnix", "DailyLuckAdd" })
	local opened = openGifts(player, data, r.Gifts, last, "Daily" .. day)
	return true, { Day = day, Stardust = amount, LuckX = r.LuckX, LuckMinutes = r.LuckMinutes, Opened = opened, NextUnix = now + cooldown }
end

actions.ClaimChest = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local key = p and p.Chest
	local def = if type(key) == "string" then EventsConfig.Chests[key] else nil
	if not def then
		return fail("Bad request")
	end
	local now = os.time()
	local last = data.IslandChestClaims[key] or 0
	if now - last < def.CooldownSeconds then
		return fail("Chest not ready yet", { NextUnix = last + def.CooldownSeconds })
	end
	if not inHub(player) then
		return fail("Land first, then claim")
	end
	data.IslandChestClaims[key] = now
	commit(player, data, { "IslandChestClaims" })
	local opened = openGifts(player, data, EventsConfig.Chests[key].Gifts, last, "Chest" .. key)
	return true, { Chest = key, Opened = opened, NextUnix = now + def.CooldownSeconds }
end

-- 2026-12-23: ClaimRestedBonus lives in OfflineServer (money, training and the Sky Tree for the time away)

-- Every pet of a section but its rarest (PetsConfig.NeededForIndexClear) in the index: the first section cleared gives
-- +1 pedestal, every later one +10% speed.
actions.ClaimIndexReward = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local zoneId = int(p and p.ZoneId, 1, #ZonesConfig.List)
	if not zoneId then
		return fail("Bad request")
	end
	local key = tostring(zoneId)
	if data.ClaimedIndexRewards[key] then
		return fail("Already claimed")
	end
	for _, def in PetsConfig.List do
		if def.Section == zoneId and PetsConfig.NeededForIndexClear(def) and not data.UnlockedIndexIds[def.Id] then
			return fail("Find every pet of this section first")
		end
	end
	local amount = math.floor((EventsConfig.IndexReward.Stardust[zoneId] or 0) * stardustMult(player)) -- read before any write
	local first = next(data.ClaimedIndexRewards) == nil
	data.ClaimedIndexRewards[key] = true
	local reward
	if first then
		data.MaxPedestals = math.min(PEDESTALS, data.MaxPedestals + 1)
		reward = "Pedestal"
	else
		data.SpeedPctBonus += EventsConfig.IndexReward.SpeedPct
		reward = "Speed"
	end
	pm.AddStardust(player, amount, "TimedReward", "Index" .. zoneId)
	commit(player, data, { "ClaimedIndexRewards", "MaxPedestals" })
	return true, { ZoneId = zoneId, Reward = reward, Stardust = amount }
end

-- The row of playtime gifts goes on when he comes back within the hour (2026-12-27: it began again at every join, so leaving
-- every five minutes gave a pet each time). Saved: when the row began, how long he played in it, which gifts are open.
local GIFT_ROW_SECONDS = 3600
local function showGifts(player: Player, st: PlayerState)
	local claimed = {}
	for i in st.gifts do
		table.insert(claimed, i)
	end
	table.sort(claimed)
	player:SetAttribute("GiftsClaimed", table.concat(claimed, ","))
	return claimed
end

local function keepGifts(player: Player, data: any)
	local st = state[player]
	if st then
		data.GiftRow.Played, data.GiftRow.Opened = workspace:GetServerTimeNow() - st.giftStart, showGifts(player, st)
	end
end

local function takeGifts(data: any, st: PlayerState)
	local row = data.GiftRow
	local began = tonumber(row.Start) or 0
	if type(row.Opened) ~= "table" or os.time() - began >= GIFT_ROW_SECONDS or began > os.time() then
		data.GiftRow = { Start = os.time(), Played = 0, Opened = {} }
		return
	end
	st.giftStart -= math.clamp(tonumber(row.Played) or 0, 0, GIFT_ROW_SECONDS)
	for _, i in row.Opened do
		st.gifts[i] = true
	end
end

-- The playtime gifts open for who likes the game and is in the owner's group (owner, 2026-12-30; UI/GiftGate shows both). The like is
-- his word, saved; the group is asked of Roblox at every visit. Attributes LikedGame and InGroup; FirstGiftOut = his first one, which needs neither, is out.
-- Studio only: ServerStorage attribute TestNoGroup = true: nobody is in it.
local function inGroup(player: Player, joined: boolean): boolean
	if game:GetService("RunService"):IsStudio() and game:GetService("ServerStorage"):GetAttribute("TestNoGroup") then
		return false
	end
	-- a server remembers the answer it got: IsInGroupAsync is asked only after the prompt, so no "no" from before he joined comes back
	local ok, yes = pcall(function()
		if joined and player:IsInGroupAsync(EventsConfig.Group.Id) then
			return true
		end
		for _, g in GroupService:GetGroupsAsync(player.UserId) do
			if g.Id == EventsConfig.Group.Id then
				return true
			end
		end
		return false
	end)
	return ok and yes
end

local groupAsked: { [Player]: boolean } = setmetatable({}, { __mode = "k" }) :: any
local function checkGroup(player: Player, joined: boolean)
	if groupAsked[player] or player:GetAttribute("InGroup") then
		return
	end
	groupAsked[player] = true
	for _, pause in if joined then { 2, 3, 5, 10, 20, 20, 0 } else { 0 } do -- after the prompt for a minute: so long an old answer may live
		if inGroup(player, joined) then
			player:SetAttribute("InGroup", true)
			break
		end
		task.wait(pause)
	end
	groupAsked[player] = nil
end

-- { Liked = true }: he says that he liked the game; { Joined = true }: the group's prompt is through, ask Roblox again
actions.GiftGate = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	if type(p) ~= "table" or not data then
		return fail("Bad request")
	end
	if p.Liked == true then
		data.LikedGame = true
		player:SetAttribute("LikedGame", true)
	end
	if p.Joined == true then
		task.spawn(checkGroup, player, true)
	end
	return true, nil
end

-- { Code = what he typed }: a code of the game's description (owner, 2027-01-02; Core/CodesConfig), each once a save. Wrong ones are limited.
local wrongCodes: { [Player]: { At: number, N: number } } = setmetatable({}, { __mode = "k" }) :: any
actions.UseCode = function(player: Player, p: any): (boolean, Info?)
	local data, w = pm.GetData(player), wrongCodes[player]
	if not w or os.clock() - w.At >= CODE_WAIT then
		w = { At = os.clock(), N = 0 }
		wrongCodes[player] = w
	end
	if w.N >= CODE_TRIES then
		return fail("Too many tries. Wait a minute!")
	end
	local typed = if type(p) == "table" and type(p.Code) == "string" then string.upper(p.Code) else ""
	for _, def in CodesConfig do
		if def.Code == typed then
			local switch = ctx.Get("OffSwitch")
			if switch and switch.Is("Code" .. def.Code) then
				return fail(switch.WORDS)
			elseif data.Codes[def.Code] then
				return fail("Already used")
			elseif (def.Ends and os.time() >= def.Ends) or (def.Frost and not EventsConfig.FrostState(os.time()).Live) then
				return fail("This code is over")
			end
			data.Codes[def.Code] = os.time() -- marked before anything that could yield
			ctx.Get("AnalyticsManager").LogCustom(player, "CodeUsed", 1, def.Code)
			return true, { Opened = openGifts(player, data, def.Gifts, 1, "Code" .. def.Code) }
		end
	end
	w.N += 1
	return fail("Not a code")
end

-- { Notify = Roblox would show him the question about notifications }: may one of Roblox's own windows come now (UI/AskOnce), and which? The favorite
-- first, the notifications with a later pet: once in his life each, whatever he answers, never in his first ten minutes, never both in a minute.
actions.Ask = function(player: Player, p: any): (boolean, Info?)
	local data, now = pm.GetData(player), os.time()
	local asked = data.Asked
	local what = if not asked.Favorite then "Favorite" elseif not asked.Notify and type(p) == "table" and p.Notify == true then "Notify" else nil
	if not what or not inHub(player) or data.PlaytimeSeconds < ASK_AFTER or now - (asked.Favorite or 0) < ASK_GAP then
		return true, nil
	end
	asked[what] = now
	return true, { What = what }
end

-- Day 12 playtime gifts: { Index = n } opens that one, {} every ready one. Opened once a row, from anywhere.
actions.ClaimPlaytime = function(player: Player, p: any): (boolean, Info?)
	local data, st = pm.GetData(player), state[player]
	if not (data and st) then
		return fail("Still loading")
	end
	-- the first gift of his life opens without the like and the group (owner, 2027-01-02): one, the first that is ready
	local free = not (data.LikedGame and player:GetAttribute("InGroup"))
	if free and data.FirstGiftOut then
		return fail("Like the game and join our group first!")
	end
	local list = EventsConfig.Playtime
	local only = if type(p) == "table" and p.Index ~= nil then int(p.Index, 1, #list) else nil
	if type(p) == "table" and p.Index ~= nil and not only then
		return fail("Bad request")
	end
	local played = workspace:GetServerTimeNow() - st.giftStart + studioSessionOffset()
	local opened = {}
	for i, def in list do
		if (only == nil or only == i) and not st.gifts[i] and played >= def.At * 60 then
			st.gifts[i] = true -- marked before anything that could yield
			local got = openGifts(player, data, { def }, 1, "Playtime" .. i)[1]
			got.Index = i
			table.insert(opened, got)
			data.FirstGiftOut = true
			if free then
				break
			end
		end
	end
	if #opened == 0 then
		return fail(if only and st.gifts[only] then "Already opened" else "Not ready yet")
	end
	player:SetAttribute("FirstGiftOut", true)
	keepGifts(player, data)
	return true, { Opened = opened }
end

-- Wing Power a second of standing in the training: the wings x the wind of his best section (2027-01-01, WorkshopConfig.Winds). Time away and
-- the airship's crates pay by this too.
local function trainRate(data: any): number
	local wing = WingsConfig.List[math.clamp(data.EquippedWingTier, 1, #WingsConfig.List)]
	return wing.WingPowerMult * WorkshopConfig.WindOf(data.BestZone).Mult
end
-- The multiplier of the training itself (owner, 2027-01-01: "2x training shouldnt be 2x wing power but 2x multiplier in the training minigame"):
-- the best training pass x the timed 2x Training boost. Only what the tick and the flaps pay is multiplied. Player attribute TrainX.
local function trainX(player: Player, data: any): number
	return ShopConfig.TrainTimes(function(key: string): boolean
		return hasPass(player, key)
	end) * (if data.TrainBoostExpiresUnix > os.time() then ShopConfig.TrainBoost.Mult else 1)
end

-- One level more of a ShopConfig.Ladders upgrade that has a next one, and all that follows from a level: for a bought one
-- (BuyLevel) and one the tree grew while the player was away (OfflineServer, 2026-12-23). Returns the level and its value.
function HubServer.RaiseLevel(player: Player, key: string): (number, number)
	local data = pm.GetData(player)
	local _, level, _, nextValue = ShopConfig.LadderValue(key, data.Levels)
	data.Levels[key] = level + 1
	if key == "Income" then -- a better pen brings a bigger bag, and once a space more
		data.BagCapacity = math.max(data.BagCapacity, ShopConfig.PenBag(level + 1))
		data.MaxPedestals = math.min(PEDESTALS, data.MaxPedestals + (if level + 1 == ShopConfig.PenSpaceAt then 1 else 0))
	end
	commit(player, data, { "Levels", "BagCapacity", "MaxPedestals" })
	return level + 1, nextValue
end

-- The pen's next level (Key = "Income", bought at the pen) or the Sky Tree's ("Luck", bought at the tree), from anywhere (Day 11: no walk to
-- a station for an upgrade). 2027-01-01: two upgrades of their own (owner: "a way to differentiate them so that theyre both unique").
-- Level = the one the player saw: another one is refused, so two quick presses never buy something he has not read yet.
actions.BuyLevel = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local key = p and p.Key
	local def = if type(key) == "string" then ShopConfig.LadderByKey[key] else nil
	if not def then
		return fail("Bad request")
	end
	local _, level, cost = ShopConfig.LadderValue(key, data.Levels)
	if not cost then
		return fail("Already at the highest level")
	end
	if p.Level ~= nil and p.Level ~= level + 1 then
		return fail("Already bought")
	end
	if pm.SpendStardust(player, cost, "Shop", key) ~= true then -- without the level: past 100 names the dashboard says "Other"
		return fail("Not enough money", { Cost = cost })
	end
	local now, value = HubServer.RaiseLevel(player, key)
	funnel(player, "FirstUpgrade")
	return true, { Key = key, Level = now, Value = value }
end

-- The training's next level, all three stats at once, as soon as its Wing Power is there (2027-01-01, owner: "The purchasing thing for the training
-- doesnt make sense at all"): nobody buys it, the tick below gives it in the hub, whatever his wings are. The client hears
-- HubActionResult "WorkshopUp" { Level, WingPower }; other clients read the Workshop attribute (ProfileManager.SyncAttributes).
local function levelUp(player: Player, data: any): boolean
	local w = data.Workshop
	local level = math.min(w.WingSize, w.TopSpeed, w.Glide) + 1
	if level > WorkshopConfig.MaxLevel or not inHub(player) then -- never on a flying character: a level re-attaches the wings
		return false
	end
	if pm.SpendWingPower(player, WorkshopConfig.Cost(level), "WorkshopWings") ~= true then
		return false
	end
	for _, s in WorkshopConfig.Stats do
		w[s] = math.max(w[s], level)
	end
	funnel(player, "FirstUpgrade")
	commit(player, data, { "Workshop" })
	HubServer.AttachWing(player) -- the wings on the back grow at once
	return true
end

-- Switches an unlocked Workshop effect off or on again (saved in WorkshopFxOff, which other clients read as an attribute).
actions.WorkshopFx = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local id, on = p and p.Id, p and p.On
	if type(on) ~= "boolean" or not table.find(WorkshopConfig.Unlocked(WorkshopConfig.Total(data.Workshop)), id) then
		return fail("Bad request")
	end
	data.WorkshopFxOff[id] = if on then nil else true
	commit(player, data, { "WorkshopFxOff" })
	return true, { Id = id, On = on }
end

-- one training visit, for analytics; under 5 s nothing is logged, so toggling cannot burn the call budget
local function logTrainEnd(player: Player, st: PlayerState)
	local s = st.trainStats
	local seconds = if s and s.Start then os.clock() - s.Start else 0
	if seconds < 5 then
		return
	end
	custom(player, "TrainSeconds", math.floor(seconds + 0.5))
	if s.Flaps > 0 then
		custom(player, "TrainFlaps", s.Flaps)
		custom(player, "TrainBestStreak", s.Best)
		custom(player, "TrainMegas", s.Megas)
	end
end

-- Day 14: idempotent ("on" while on changes nothing); every real change resets the row, the GUST gauge, the Mega Gust
-- count and the visit's stats (never flapNext: the flap rate holds across visits)
local function setTraining(player: Player, st: PlayerState, on: boolean)
	if st.training == on then
		return
	end
	if on then
		funnel(player, "FirstTraining")
	else
		logTrainEnd(player, st)
	end
	st.training = on
	st.trainAcc, st.flapAcc, st.trainStreak, st.trainGust, st.trainMegas = 0, 0, 0, 0, 0
	st.trainStats = { Start = os.clock(), Flaps = 0, Megas = 0, Best = 0, Gain = 0 }
	local data = pm.GetData(player)
	player:SetAttribute("TrainRate", if on and data then trainRate(data) * trainX(player, data) else 0)
	player:SetAttribute("Training", on)
end

-- Flap Training toggle (Day 15: at the pinwheel in the own pen, the client sends it when its owner steps into the ring); the tick pays Wing Power every second and switches it off when
-- the player walks away.
actions.Train = function(player: Player, p: any): (boolean, Info?)
	local on = p and p.On
	local st = state[player]
	if type(on) ~= "boolean" or not st then
		return fail("Bad request")
	end
	if on then
		if not inHub(player) then
			return fail("You can't train right now")
		end
		if not atTrainSpot(player, st.plot) then
			return fail("Go to the training in front of your pen")
		end
	end
	setTraining(player, st, on)
	return true, { On = on }
end

-- Day 19 ("Gust Rush", owner: "more rewarding instead of a skill bar"): one wing beat while Flap Training. Nothing the
-- client sends counts (the payload is not read): the server's own clock spaces the paid flaps (ShopConfig.Training:
-- FlapRate a second; flapNext is when the next one is due, FlapSlack forgives network jitter, and flapNext is never
-- reset, so neither a burst nor toggling Train buys a flap) and its own counters hold the row (Lift), the GUST gauge
-- and the Mega and Jackpot Gusts. Pay is in seconds of trainRate x trainX; the ceiling is proved beside ShopConfig.Training.
-- Answer: Gain = whole Wing Power banked now, Pay = this flap's exact worth (fractions carry over in flapAcc), Streak,
-- Lift, Mult (Lift x trainX: the multiplier the training shows), Gauge (flaps in the gauge after this one), Mega, Jackpot, Stars (Mega Gusts toward the next Jackpot).
actions.Flap = function(player: Player, _p: any): (boolean, Info?)
	local st = state[player]
	if not st then
		return fail("Bad request")
	end
	local data = pm.GetData(player)
	if not data or not st.training or not inHub(player) or not atTrainSpot(player, st.plot) then
		return fail("Not training")
	end
	local T = ShopConfig.Training
	local now = os.clock()
	if now < st.flapNext - T.FlapSlack then
		return fail("Too fast") -- over the rate: nothing is paid, nothing changes
	end
	st.flapNext = math.max(st.flapNext, now) + 1 / T.FlapRate
	if now - st.flapAt > T.ComboGap then
		st.trainStreak = 0 -- the row ended quietly
	end
	st.flapAt = now
	st.trainStreak += 1
	local stats = st.trainStats
	stats.Flaps += 1
	stats.Best = math.max(stats.Best, st.trainStreak)
	local lift = ShopConfig.TrainLift(st.trainStreak)
	local pay = T.FlapPay
	local mega, jackpot = false, false
	st.trainGust += 1
	if st.trainGust >= T.GaugeFlaps then
		st.trainGust = 0
		st.trainMegas += 1
		stats.Megas += 1
		mega = true
		pay += T.MegaPay
		if st.trainMegas % T.JackpotEvery == 0 then
			jackpot = true
			pay += T.JackpotPay
		end
	end
	local mult = lift * trainX(player, data)
	local worth = trainRate(data) * pay * mult
	st.flapAcc += worth
	local gain = math.floor(st.flapAcc)
	if gain >= 1 then
		st.flapAcc -= gain
		stats.Gain += gain
		pm.AddWingPower(player, gain, "TrainFlap")
	end
	return true, { Gain = gain, Pay = worth, Streak = st.trainStreak, Lift = lift, Mult = mult, Gauge = st.trainGust, Mega = mega, Jackpot = jackpot, Stars = st.trainMegas % T.JackpotEvery }
end

-- Monotonic, at most +1 per call (repeats are harmless). Reaching step 5 the first time ends the tutorial with some 2x Luck.
actions.SetFtueStep = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	local step = int(p and p.Step, 0, FTUE_MAX_STEP)
	if not step then
		return fail("Bad request")
	end
	if step > data.FtueStep + 1 then
		return fail("Tutorial step out of order")
	end
	if step <= data.FtueStep then
		return true, { Step = data.FtueStep }
	end
	data.FtueStep = step
	local keys = { "FtueStep" }
	if step >= FTUE_DONE_STEP and not data.TutorialDone then
		data.TutorialDone = true
		table.insert(keys, "TutorialDone")
		table.insert(keys, addPotion(data, FTUE_POTION_MINUTES))
	end
	commit(player, data, keys)
	return true, { Step = step }
end

-- Keys and values of SettingsConfig only; anything else in the payload is ignored.
actions.SetSettings = function(player: Player, p: any): (boolean, Info?)
	local data = pm.GetData(player)
	if type(p) ~= "table" then
		return fail("Bad request")
	end
	local settings = data.Settings
	local n = 0
	for _, d in SettingsConfig.List do
		local v = SettingsConfig.Clean(d.Key, p[d.Key])
		if v ~= nil then
			settings[d.Key] = v
			n += 1
		end
	end
	settings.MusicOn = settings.MusicVolume > 0
	if n == 0 then
		return fail("Bad request")
	end
	commit(player, data, { "Settings" })
	return true, nil
end

-- lifecycle + dispatch -----------------------------------------------------------------------------------------------

-- Day 4 first 30 seconds: a player who has never flown starts on the Launch Pad, inside its radius, so the client opens
-- the Launchpad scene at once and the first tap launches (the walk from the plaza spawn cost a new player about 5 s
-- before the first launch: docs/DAY4_BUILD_LOG.md). Once per character; returning players keep the plaza spawn.
local firstPlaced: { [Model]: boolean } = setmetatable({}, { __mode = "k" }) :: any
local function placeFirstRun(player: Player, char: Model)
	if firstPlaced[char] then
		return
	end
	firstPlaced[char] = true
	local data = pm.GetData(player)
	if type(data) ~= "table" or (tonumber(data.TotalFlights) or 0) > 0 or data.TutorialDone == true then
		return
	end
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) or player:GetAttribute("ActiveState") ~= "Hub" then
		return
	end
	local pad: Vector3 = WorldConfig.Hub.LaunchPad
	local at = pad + Vector3.new(0, 4, 0)
	char:PivotTo(CFrame.lookAt(at, at - Vector3.zAxis)) -- facing up the corridor
end

local function onCharacter(player: Player, char: Model)
	task.spawn(function()
		-- first-run placement must not wait for the avatar's torso: the pop from the plaza should stay under a frame or two
		if char:WaitForChild("HumanoidRootPart", 5) and player.Character == char then
			local t0 = os.clock()
			while player.Character == char and not char:IsDescendantOf(workspace) and os.clock() - t0 < 5 do
				task.wait()
			end
			task.wait() -- the engine moves a new character to its SpawnLocation right after CharacterAdded
			if player.Character == char and char:IsDescendantOf(workspace) then
				placeFirstRun(player, char)
			end
		end
	end)
	task.spawn(function()
		-- CharacterAdded fires before the character is parented to Workspace: wait for the parent and the torso (5 s)
		for _ = 1, 25 do
			if player.Character ~= char or (torsoOf(char) and char:IsDescendantOf(workspace)) then
				break
			end
			task.wait(0.2)
		end
		if player.Character == char and char.Parent then
			HubServer.AttachWing(player)
		end
	end)
end

local function onLoaded(player: Player, data: any)
	if state[player] or not player.Parent or type(data) ~= "table" then
		return
	end
	normalize(data)
	if data.TotalFlights == 0 and data.LastDailyClaimUnix == 0 and next(data.IslandChestClaims) == nil then -- his first join: day 1 of the calendar waits (EventsConfig.Daily.FirstMinutes), no chest yet
		local now = os.time()
		for key in EventsConfig.Chests do
			data.IslandChestClaims[key] = now
		end
		data.LastDailyClaimUnix = now - EventsConfig.Daily.CooldownHours * 3600 + EventsConfig.Daily.FirstMinutes * 60
	end
	local st: PlayerState = { plot = nil, closest = {}, training = false, trainAcc = 0, trainStreak = 0, trainGust = 0, trainMegas = 0, flapNext = 0, flapAt = 0, flapAcc = 0, trainStats = {}, lastEquip = -math.huge, lastPen = -math.huge, lastTeleport = -math.huge, conns = {}, giftStart = workspace:GetServerTimeNow(), gifts = {} }
	state[player] = st
	takeGifts(data, st)
	player:SetAttribute("GiftStart", st.giftStart - studioSessionOffset())
	showGifts(player, st)
	player:SetAttribute("LikedGame", data.LikedGame == true)
	player:SetAttribute("FirstGiftOut", data.FirstGiftOut)
	task.spawn(checkGroup, player, false)
	st.plot = assignPlot(player)
	player:SetAttribute("Training", false)
	pm.SyncAttributes(player) -- Day 17: the pets stay where the save has them; nothing refills the pen on join
	syncPlot(player, data, st)
	table.insert(st.conns, player.CharacterAdded:Connect(function(char)
		onCharacter(player, char)
	end))
	-- a late avatar load can swap body parts (and the welded torso), so attach once more when it finishes
	table.insert(st.conns, player.CharacterAppearanceLoaded:Connect(function(char)
		onCharacter(player, char)
	end))
	if player.Character then
		onCharacter(player, player.Character)
	end
	pm.PushSnapshot(player, { "PlotSlots", "EquippedPets" }) -- merges into the join snapshot when that is still queued
end

local function onLeave(player: Player)
	local am = ctx and ctx.Get("AnalyticsManager")
	if am and type(am.Leave) == "function" then
		am.Leave(player)
	end
	local st = state[player]
	local data = pm.GetData(player)
	if data then
		keepGifts(player, data)
	end
	if st and st.training then
		setTraining(player, st, false) -- logs the visit
	end
	local index = st and st.plot
	if index and plotOwner[index] == player then
		plotOwner[index] = nil
		clearPlot(index)
	end
	if st then
		for _, c in st.conns do
			c:Disconnect()
		end
	end
	state[player] = nil
	fallbackHits[player] = nil
	lastSnapshot[player] = nil
end

local function reply(player: Player, action: string, ok: boolean, info: Info?)
	if resultRemote and player.Parent then
		resultRemote:FireClient(player, action, ok, info)
	end
end

local function dispatch(player: Player, action: any, payload: any)
	if type(action) ~= "string" or not Remotes.HubActions[action] then
		local rv = ctx and ctx.Get("RemoteValidator")
		if rv and type(rv.Reject) == "function" then
			rv.Reject(player, "HubAction", "UnknownAction")
		end
		return
	end
	if payload ~= nil and type(payload) ~= "table" then
		reply(player, action, false, { reason = "Bad request" })
		return
	end
	if action == "RequestSnapshot" and player:GetAttribute("ClientReady") ~= true then
		-- ClientBootstrap sends this once every client controller is loaded and started: the server's "client ready"
		-- signal (the soak test waits for it before the first AutoTest flight)
		player:SetAttribute("ClientReady", true)
	end
	local data = pm and pm.GetData(player)
	if not data then
		-- ProfileManager sends the full snapshot when the profile loads, so an early RequestSnapshot needs no error toast
		if action ~= "RequestSnapshot" then
			reply(player, action, false, { reason = "Your data is still loading" })
		end
		return
	end
	if not state[player] then
		onLoaded(player, data) -- the profile loaded before HubServer was listening
	end
	local handler = actions[action]
	if not handler then
		reply(player, action, false, { reason = "Coming soon" })
		return
	end
	local switch = ctx and ctx.Get("OffSwitch")
	if switch and switch.Is(action) then
		reply(player, action, false, { reason = switch.WORDS })
		return
	end
	local okCall, ok, info = pcall(handler, player, payload)
	if not okCall then
		warn("[HubServer] " .. action .. " failed for " .. player.Name .. ": " .. tostring(ok))
		reply(player, action, false, { reason = "Something went wrong, try again" })
		return
	end
	if ok ~= true and (type(info) ~= "table" or info.reason == nil) then
		info = { reason = "Not allowed" }
	end
	reply(player, action, ok == true, info)
end

-- Only used when RemoteValidator is missing: own rate limit + type checks, then the normal dispatch.
local function fallbackHandler(player: Player, action: any, payload: any)
	local now = os.clock()
	local w = fallbackHits[player]
	if not w or now - w.t >= 1 then
		w = { t = now, n = 0 }
		fallbackHits[player] = w
	end
	w.n += 1
	if w.n > FALLBACK_RATE or type(action) ~= "string" or #action > 32 then
		return
	end
	dispatch(player, action, payload)
end

-- 1 Hz tick ----------------------------------------------------------------------------------------------------------

local function tickPlayer(player: Player, st: PlayerState, dt: number, nowUnix: number)
	local data = pm.GetData(player)
	if not data or not player.Parent then
		return
	end
	-- plot income: accrues all the time, banked every second in the hub (owner, 2027-01-01: "our money is to be incremented per second"); a
	-- run pays out on return. UI/Currency runs the number on between two of these
	local pct, indexCount, mult, more = incomeContext(player, data)
	local penPerSec = 0
	for k = 1, maxPed(player) do
		local rec = data.PlotSlots[k]
		local rate = slotRate(data, k, pct, indexCount, mult, more)
		penPerSec += rate
		if rate > 0 then
			rec.PendingStardust += rate * dt
			rec.LastTickUnix = nowUnix
		end
	end
	setIf(player, "PenPerSec", math.floor(penPerSec * 10 + 0.5) / 10)
	setIf(player, "GiftMult", stardustMult(player)) -- DailyScreen shows the gifts as the claim pays them
	if inHub(player) then
		collect(player, data, 1, PEDESTALS)
		-- a newcomer's way from his first pet to his first own launch (AnalyticsManager.FunnelSteps): he is home, he has found the pad
		if data.FunnelSteps.FirstPet and not data.FunnelSteps.FirstOwnLaunch then
			funnel(player, "FirstHub")
			local root = rootPart(player)
			if root and xzDist(root.Position, WorldConfig.Hub.LaunchPad) <= WorldConfig.Hub.LaunchPadRadius then
				funnel(player, "AtPad")
			end
		end
	end
	-- Flap Training: trainRate x trainX per second, and the next level as soon as it is paid
	setIf(player, "TrainX", trainX(player, data))
	if levelUp(player, data) then
		reply(player, "WorkshopUp", true, { Level = math.min(data.Workshop.WingSize, data.Workshop.TopSpeed, data.Workshop.Glide), WingPower = data.WingPower })
	end
	if st.training then
		if not atTrainSpot(player, st.plot) or not inHub(player) then
			setTraining(player, st, false)
		else
			local rate = trainRate(data) * trainX(player, data)
			setIf(player, "TrainRate", rate)
			st.trainAcc += rate * dt
			local whole = math.floor(st.trainAcc)
			if whole >= 1 then
				st.trainAcc -= whole
				pm.AddWingPower(player, whole, "TrainAfk")
			end
		end
	end
	-- Closest Upgrade toast: once per wing tier per session at 80% of its cost
	local nextWing = WingsConfig.List[data.WingTier + 1]
	if nextWing and not st.closest[nextWing.Tier] and data.Stardust >= nextWing.Cost * CLOSEST_UPGRADE_FRACTION then
		st.closest[nextWing.Tier] = true
		notify(player, "ClosestUpgrade", { Kind = "Wing", Tier = nextWing.Tier, Cost = nextWing.Cost, Name = nextWing.Name, Affordable = data.Stardust >= nextWing.Cost })
	end
	syncPlot(player, data, st)
	if offline then
		offline.Tick(player, st.training or not inHub(player))
	end
end

local function tickAll(dt: number)
	if not pm then
		return
	end
	local nowUnix = os.time()
	for player, st in table.clone(state) do
		local ok, err = pcall(tickPlayer, player, st, dt, nowUnix)
		if not ok and os.clock() - lastTickWarn > 30 then
			lastTickWarn = os.clock()
			warn("[HubServer] tick failed for " .. player.Name .. ": " .. tostring(err))
		end
	end
end

-- API + module lifecycle ---------------------------------------------------------------------------------------------

function HubServer.RegisterAction(name: string, handler: Handler)
	assert(type(name) == "string" and type(handler) == "function", "RegisterAction(name, handler)")
	if not Remotes.HubActions[name] then
		warn("[HubServer] RegisterAction: " .. name .. " is not in Remotes.HubActions, it will never be dispatched")
	end
	actions[name] = handler
end

-- server-only seam for Tests/ServerSoakTest: runs a registered action as if the client had sent it (no remote involved)
function HubServer.RunAction(player: Player, action: string, payload: any): (boolean, Info?)
	local data = pm and pm.GetData(player)
	local handler = actions[action]
	if not data or not handler then
		return false, { reason = if handler then "Your data is still loading" else "Unknown action" }
	end
	if not state[player] then
		onLoaded(player, data)
	end
	local okCall, ok, info = pcall(handler, player, payload)
	if not okCall then
		return false, { reason = tostring(ok) }
	end
	reply(player, action, ok == true, info)
	return ok == true, info
end

-- What the player makes a second right now: Stardust in the pen without the timed boosts, Wing Power standing in the training without its
-- passes and boosts (OfflineServer pays a share of both for time away).
function HubServer.Rates(player: Player): (number, number)
	local data = pm.GetData(player)
	local pct, indexCount, mult, more = incomeContext(player, data)
	if hasPass(player, "DoubleStardust") and not ctx.Get("MonetizationServer").OwnsPass(player, "DoubleStardust") then
		mult /= ShopConfig.PassPerks.DoubleStardust.StardustMult -- lent by 15 minutes of 2x Money
	end
	more.Event = false -- time away has no events
	local pen = 0
	for k = 1, maxPed(player) do
		pen += slotRate(data, k, pct, indexCount, mult, more)
	end
	return pen, trainRate(data)
end

function HubServer.InPen(data: any, uid: string): boolean
	return slotOf(data, uid) ~= nil
end

function HubServer.GetPlotIndex(player: Player): number?
	local st = state[player]
	return if st then st.plot else nil
end

-- PetGachaServer calls it after a landing or a granted pet. Day 17: new pets go to the bag only; this just empties a
-- pen space whose pet is gone (the name stays for that caller).
function HubServer.AutoPlace(player: Player)
	local data = pm and pm.GetData(player)
	local st = state[player]
	if data and st and prune(data) then
		syncPlot(player, data, st)
		pm.PushSnapshot(player, { "PlotSlots" })
	end
end

-- Wave 2 (MonetizationServer calls it once pass ownership is known: join check, purchase, Studio test toggle):
-- a pet on a pen space the player no longer has (the VIP one) goes back to the bag, its Stardust stays banked there;
-- then attributes and snapshot refresh.
function HubServer.RefreshPedestals(player: Player)
	local data = pm and pm.GetData(player)
	if not data or not state[player] then
		return
	end
	for k = maxPed(player) + 1, PEDESTALS do
		data.PlotSlots[k].PetUid = ""
	end
	commit(player, data, { "PlotSlots", "MaxPedestals" })
end

-- AdminServer: the playtime gifts count so many seconds more
function HubServer.SkipGiftTime(player: Player, seconds: number)
	local st = state[player]
	if st then
		st.giftStart -= seconds
		player:SetAttribute("GiftStart", st.giftStart - studioSessionOffset())
	end
end

function HubServer.Init(c: any)
	ctx = c
	-- new characters are born with this speed, so no later server write can undo FlightClient's launch-pad lock
	game:GetService("StarterPlayer").CharacterWalkSpeed = WorldConfig.Hub.WalkSpeed
	for _, player in Players:GetPlayers() do
		local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if hum then
			hum.WalkSpeed = WorldConfig.Hub.WalkSpeed
		end
	end
	pm = c.Get("ProfileManager")
	resultRemote = c.Remotes.Get("HubActionResult")
	notifyRemote = c.Remotes.Get("Notify")
	if pm then
		pm.Loaded:Connect(onLoaded)
		pm.Releasing:Connect(keepGifts)
	else
		warn("[HubServer] ProfileManager missing: every hub action will answer 'still loading'")
	end
	Players.PlayerRemoving:Connect(onLeave)
	-- the bonus for time away (2026-12-23) works on this module's rates, levels and tick, Frostfall (2026-12-24) and the airship (2026-12-25)
	-- on its actions, and ServerBootstrap's frozen ORDER lists none of them: loaded here, and the hub goes on without one that fails
	for _, name in { "OfflineServer", "FrostServer", "AirshipServer" } do
		local okLoad, err = pcall(function()
			local m = require(script.Parent:FindFirstChild(name) :: ModuleScript) :: any
			c.Modules[name] = m
			m.Init(c)
		end)
		if not okLoad then
			c.Modules[name] = nil
			warn("[HubServer] " .. name .. " failed to load: " .. tostring(err))
		end
	end
	offline = c.Modules.OfflineServer
	-- Studio-only QA hook (IsStudio is false on live servers): ServerStorage attribute TestWing = "<tier>:<wingPower>[:<stardust>]"
	-- gives the first player those wings and that Wing Power, so the coordinator can test and film Sections 3-6.
	if game:GetService("RunService"):IsStudio() and pm then
		local ServerStorage = game:GetService("ServerStorage")
		ServerStorage:GetAttributeChangedSignal("TestWing"):Connect(function()
			local tier, power, dust = string.match(tostring(ServerStorage:GetAttribute("TestWing")), "^(%d+):(%d+):?(%d*)$")
			local t, player = tonumber(tier), Players:GetPlayers()[1]
			local data = if player then pm.GetData(player) else nil
			if not (data and t and WingsConfig.List[t]) then
				return
			end
			data.WingTier, data.EquippedWingTier, data.WingPower = t, t, math.clamp(tonumber(power) or 0, 0, 1e12)
			data.Stardust = tonumber(dust) or data.Stardust
			commit(player, data, { "WingTier", "EquippedWingTier", "WingPower", "Stardust" })
			HubServer.AttachWing(player)
		end)
		-- TestSessionSeconds (EventServer's seam) also moves the playtime gift clock the client shows
		ServerStorage:GetAttributeChangedSignal("TestSessionSeconds"):Connect(function()
			for p, st in state do
				p:SetAttribute("GiftStart", st.giftStart - studioSessionOffset())
			end
		end)
		-- TestPet = "<SpeciesId>:<SizeTier>[:<MutMod>]" grants that pet to the first player and puts it in the first free
		-- pen space (pet render and Pets screen checks).
		ServerStorage:GetAttributeChangedSignal("TestPet"):Connect(function()
			local id, size, mut = string.match(tostring(ServerStorage:GetAttribute("TestPet")), "^(%w+):(%w+):?(%w*)$")
			local player, gacha = Players:GetPlayers()[1], c.Get("PetGachaServer")
			local data = if player then pm.GetData(player) else nil
			local pet = if data and gacha and id then gacha.GrantPet(player, id, size, if mut ~= "" then mut else nil) else nil
			if pet and pet.Uid ~= "" then
				local k = PedestalPlan.Place(data.PlotSlots, data.OwnedPets, nil, maxPed(player), pet.Uid)
				if k then
					data.PlotSlots[k].PetUid = pet.Uid
				end
				commit(player, data, { "OwnedPets", "PlotSlots" })
			end
		end)
	end
	local rv = c.Get("RemoteValidator")
	if rv and type(rv.Bind) == "function" then
		rv.Bind("HubAction", dispatch)
	else
		warn("[HubServer] RemoteValidator missing: HubAction bound directly with fallback checks")
		c.Remotes.Get("HubAction").OnServerEvent:Connect(fallbackHandler)
	end
end

function HubServer.Start(c: any)
	for _, player in Players:GetPlayers() do
		local data = pm and pm.GetData(player)
		if data then
			onLoaded(player, data)
		end
	end
	local tickFn = c.PerfStats.Wrap("HubServer", tickAll)
	while true do
		local dt = task.wait(EventsConfig.PlotTickSeconds)
		tickFn(math.min(dt, MAX_TICK_DT))
	end
end

return HubServer
